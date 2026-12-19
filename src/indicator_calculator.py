"""Derived indicator calculations for uptrend dashboard."""

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

from src.constants import (
    DISPERSION_CONVERGED_FALLBACK,
    DISPERSION_DIVERGED_FALLBACK,
    DISPERSION_MIN_HISTORY,
    DISPERSION_MIN_REGIME_DAYS,
    DISPERSION_VELOCITY_WINDOW,
    LOWER_THRESHOLD,
    MA_PERIOD,
    MEAN_RATIO_HIGH,
    MEAN_RATIO_LOW,
    PEAK_DISTANCE,
    PEAK_PROMINENCE,
    SECTORS,
    UPPER_THRESHOLD,
)

logger = logging.getLogger(__name__)


@dataclass
class IndicatorConfig:
    """Configuration for indicator calculations."""

    ma_period: int = MA_PERIOD
    upper_threshold: float = UPPER_THRESHOLD
    lower_threshold: float = LOWER_THRESHOLD
    peak_distance: int = PEAK_DISTANCE
    peak_prominence: float = PEAK_PROMINENCE


@dataclass
class DispersionSignal:
    """A dispersion-based market signal."""

    signal_id: str
    name: str
    active: bool
    dispersion: float
    mean_ratio: float


def _calc_ratio(df: pd.DataFrame) -> pd.Series:
    """Calculate ratio = count / total, handling zero total and NaN values."""
    count = df["count"].fillna(0)
    total = df["total"].fillna(0)
    return pd.Series(
        np.where(total == 0, 0.0, count / total),
        index=df.index,
    )


def _calc_ma(ratio: pd.Series, period: int = 10) -> pd.Series:
    """Calculate simple moving average of ratio."""
    return ratio.rolling(window=period).mean()


def _calc_slope(ma: pd.Series) -> pd.Series:
    """Calculate slope as 1-day difference of MA."""
    return ma.diff()


def _calc_trend(ratio: pd.Series, slope: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """Split ratio into trend_up and trend_down based on slope.

    Returns:
        (trend_up, trend_down) where:
        - trend_up has ratio values where slope > 0, NaN otherwise
        - trend_down has ratio values where slope <= 0, NaN otherwise
        - Both are NaN where slope is NaN
    """
    trend_up = pd.Series(np.nan, index=ratio.index)
    trend_down = pd.Series(np.nan, index=ratio.index)

    up_mask = slope > 0
    down_mask = slope.notna() & (slope <= 0)

    trend_up[up_mask] = ratio[up_mask]
    trend_down[down_mask] = ratio[down_mask]

    return trend_up, trend_down


def _detect_peaks_troughs(
    ma: pd.Series, distance: int, prominence: float
) -> Tuple[np.ndarray, np.ndarray]:
    """Detect peaks (tops) and troughs (bottoms) in a moving average series.

    Args:
        ma: Moving average series (may contain leading NaNs).
        distance: Minimum distance between peaks in data points.
        prominence: Minimum prominence for peak detection.

    Returns:
        (peak_indices, trough_indices) mapped back to the original series index.
    """
    valid = ma.dropna()
    if len(valid) == 0:
        return np.array([], dtype=int), np.array([], dtype=int)

    offset = ma.index.get_loc(valid.index[0])
    if isinstance(offset, slice):
        offset = offset.start

    peaks, _ = find_peaks(valid.values, distance=distance, prominence=prominence)
    troughs, _ = find_peaks(-valid.values, distance=distance, prominence=prominence)

    return peaks + offset, troughs + offset


def calculate_indicators(
    df: pd.DataFrame, config: Optional[IndicatorConfig] = None
) -> pd.DataFrame:
    """Calculate all derived indicators from raw data.

    Args:
        df: DataFrame with columns (date, count, total).
        config: Optional configuration for MA period and thresholds.

    Returns:
        DataFrame with added columns: ratio, ma_10, slope, trend_up, trend_down,
        upper, lower, is_peak, is_trough.
    """
    if config is None:
        config = IndicatorConfig()

    result = df.reset_index(drop=True).copy()
    ratio = pd.Series(_calc_ratio(result), index=result.index)
    result["ratio"] = ratio
    result["ma_10"] = _calc_ma(ratio, period=config.ma_period)
    result["slope"] = _calc_slope(result["ma_10"])
    result["trend_up"], result["trend_down"] = _calc_trend(ratio, result["slope"])
    result["upper"] = config.upper_threshold
    result["lower"] = config.lower_threshold

    peak_idx, trough_idx = _detect_peaks_troughs(
        result["ma_10"], config.peak_distance, config.peak_prominence
    )
    result["is_peak"] = False
    result["is_trough"] = False
    if len(peak_idx) > 0:
        result.iloc[peak_idx, result.columns.get_loc("is_peak")] = True
    if len(trough_idx) > 0:
        result.iloc[trough_idx, result.columns.get_loc("is_trough")] = True

    return result


def _confirm_regime(regime: pd.Series, min_days: int) -> pd.Series:
    """Causally confirm regime transitions using a sequential state machine.

    Each row is classified based only on observations up to and including that
    row (no lookahead). A regime change is emitted only once the new regime has
    been observed for min_days consecutive valid days; before that the row keeps
    the previous confirmed regime, absorbing short blips (noise). Because the
    output at any row depends only on data up to that row, the labels are
    prefix-invariant: appending future history never relabels an earlier row.

    Missing (NaN) observations reset the in-progress candidate run (a missing
    day provides no evidence), are emitted as NaN, and do not extend a run;
    the current confirmed regime is retained. Rows are observed sessions: a date
    with no row at all is not an observation and does not reset a run, because it
    cannot be told apart from a market holiday without a trading calendar.

    Args:
        regime: Regime label series, indexed ascending by date.
        min_days: Minimum consecutive valid days to confirm a regime change.

    Returns:
        New regime series with the same index.
    """
    if regime.dropna().empty or min_days <= 1:
        return regime

    result = pd.Series(np.nan, index=regime.index, dtype=object)
    confirmed = None
    candidate = None
    candidate_count = 0

    for i, r in enumerate(regime.values):
        if pd.isna(r):
            result.iloc[i] = np.nan
            candidate = None
            candidate_count = 0
            continue

        if confirmed is None:
            confirmed = r
            result.iloc[i] = r
            continue

        if r == confirmed:
            candidate = None
            candidate_count = 0
            result.iloc[i] = confirmed
            continue

        if r == candidate:
            candidate_count += 1
        else:
            candidate = r
            candidate_count = 1

        if candidate_count >= min_days:
            confirmed = candidate
            candidate = None
            candidate_count = 0
            result.iloc[i] = confirmed
        else:
            result.iloc[i] = confirmed

    return result


def calculate_sector_dispersion(
    sector_data: Dict[str, pd.DataFrame],
) -> pd.DataFrame:
    """Calculate cross-sectional dispersion of sector uptrend ratios.

    Args:
        sector_data: Dict mapping worksheet keys to DataFrames with 'ma_10'.
            Only configured SECTORS are used; other keys are ignored.
            Observed dates survive missing ma_10 columns/values.

    Returns:
        DataFrame with columns: date, dispersion, mean_ratio, range,
        dispersion_ma10, dispersion_velocity, regime, level_regime,
        p25, p75, velocity_p90, dispersion_median.
        Adds sector_count, expected_sector_count, coverage_complete.
        Incomplete dates retain coverage but have no metrics or regime.
        Empty DataFrame only if no configured sector has observed dates.
    """
    output_cols = [
        "date", "dispersion", "mean_ratio", "range",
        "dispersion_ma10", "dispersion_velocity",
        "regime", "level_regime",
        "p25", "p75", "velocity_p90", "dispersion_median",
        "sector_count", "expected_sector_count", "coverage_complete",
    ]

    # Date coverage is independent of value availability. A malformed sector
    # frame with dates but no MA column still supplies observed (invalid) dates.
    aligned = {}
    for key in SECTORS:
        df = sector_data.get(key)
        if df is None or df.empty or "date" not in df.columns:
            continue
        dates = df.set_index("date")
        aligned[key] = (
            dates["ma_10"] if "ma_10" in dates.columns
            else pd.Series(np.nan, index=dates.index, dtype=float)
        )

    if not aligned:
        return pd.DataFrame(columns=output_cols)

    matrix = pd.DataFrame(aligned).reindex(columns=SECTORS).sort_index()
    # Object/nullable missing scalars (pd.NA/None) must become numeric NaNs
    # before np.isfinite; malformed values likewise cannot count as coverage.
    matrix = matrix.apply(pd.to_numeric, errors="coerce")
    matrix = matrix.where(np.isfinite(matrix))
    valid_count = matrix.count(axis=1)
    valid = valid_count.eq(len(SECTORS))
    # Gate BEFORE any statistic: partial rows must contribute neither values
    # nor false zero-dispersion observations to future thresholds/windows.
    complete_matrix = matrix.where(valid, axis=0)
    dispersion = complete_matrix.std(axis=1, ddof=0)
    mean_ratio = complete_matrix.mean(axis=1)
    range_val = complete_matrix.max(axis=1) - complete_matrix.min(axis=1)
    dispersion_ma10 = _calc_ma(dispersion, period=10)

    # A three-observation change requires a contiguous four-observation window,
    # including both endpoints; diff alone can bridge a missing interior date.
    velocity_valid = valid.rolling(DISPERSION_VELOCITY_WINDOW + 1).sum().eq(
        DISPERSION_VELOCITY_WINDOW + 1
    )
    dispersion_velocity = dispersion.diff(DISPERSION_VELOCITY_WINDOW).abs().where(velocity_valid)

    p25 = dispersion.expanding(min_periods=DISPERSION_MIN_HISTORY).quantile(0.25).where(valid)
    p75 = dispersion.expanding(min_periods=DISPERSION_MIN_HISTORY).quantile(0.75).where(valid)
    dispersion_median = dispersion.expanding(min_periods=DISPERSION_MIN_HISTORY).quantile(0.5).where(valid)
    velocity_p90 = dispersion_velocity.expanding(
        min_periods=DISPERSION_MIN_HISTORY
    ).quantile(0.90).where(valid)

    # Regime classification
    regime = pd.Series(np.nan, index=matrix.index, dtype=object)
    thresh_low = p25.where(p25.notna(), DISPERSION_CONVERGED_FALLBACK)
    thresh_high = p75.where(p75.notna(), DISPERSION_DIVERGED_FALLBACK)

    converged_mask = valid & (dispersion < thresh_low)
    diverged_mask = valid & (dispersion > thresh_high)
    normal_mask = valid & ~converged_mask & ~diverged_mask

    regime[converged_mask] = "converged"
    regime[diverged_mask] = "diverged"
    regime[normal_mask] = "normal"

    # Hysteresis: confirm regime transitions only after MIN_REGIME_DAYS
    # consecutive valid days, absorbing shorter blips into the previous
    # confirmed regime. Causal (no lookahead): labels are prefix-invariant.
    regime = _confirm_regime(regime, DISPERSION_MIN_REGIME_DAYS)

    # Level regime classification
    level_regime = pd.Series(np.nan, index=matrix.index, dtype=object)
    level_regime[valid & (mean_ratio < MEAN_RATIO_LOW)] = "low"
    level_regime[valid & (mean_ratio >= MEAN_RATIO_LOW) & (mean_ratio < MEAN_RATIO_HIGH)] = "mid"
    level_regime[valid & (mean_ratio >= MEAN_RATIO_HIGH)] = "high"

    result = pd.DataFrame({
        "date": matrix.index,
        "dispersion": dispersion.values,
        "mean_ratio": mean_ratio.values,
        "range": range_val.values,
        "dispersion_ma10": dispersion_ma10.values,
        "dispersion_velocity": dispersion_velocity.values,
        "regime": regime.values,
        "level_regime": level_regime.values,
        "p25": p25.values,
        "p75": p75.values,
        "velocity_p90": velocity_p90.values,
        "dispersion_median": dispersion_median.values,
        "sector_count": valid_count.values,
        "expected_sector_count": len(SECTORS),
        "coverage_complete": valid.values,
    })

    return result


def detect_dispersion_signals(
    dispersion_df: pd.DataFrame,
) -> List[DispersionSignal]:
    """Detect signals only from the latest observed, fully covered row.

    Args:
        dispersion_df: Output of calculate_sector_dispersion().

    Returns:
        List of DispersionSignal. Empty if no valid data.
    """
    if dispersion_df.empty:
        return []

    required = {"coverage_complete", "sector_count", "expected_sector_count",
                "regime", "level_regime", "dispersion", "mean_ratio"}
    if not required.issubset(dispersion_df.columns):
        return []
    latest = dispersion_df.iloc[-1]
    if latest[list(required)].isna().any():
        return []
    if (not latest["coverage_complete"]
            or latest["sector_count"] != len(SECTORS)
            or latest["expected_sector_count"] != len(SECTORS)
            or not np.isfinite([latest["dispersion"], latest["mean_ratio"]]).all()):
        return []
    regime = latest["regime"]
    level = latest["level_regime"]
    disp = float(latest["dispersion"])
    mean_r = float(latest["mean_ratio"])
    vel = latest.get("dispersion_velocity")
    vel_p90 = latest.get("velocity_p90")
    disp_med = latest.get("dispersion_median")

    signals = []

    # CAPITULATION: converged + low
    signals.append(DispersionSignal(
        signal_id="CAPITULATION",
        name="Capitulation",
        active=(regime == "converged" and level == "low"),
        dispersion=disp,
        mean_ratio=mean_r,
    ))

    # DIVERGENCE_WARNING: diverged
    signals.append(DispersionSignal(
        signal_id="DIVERGENCE_WARNING",
        name="Divergence Warning",
        active=(regime == "diverged"),
        dispersion=disp,
        mean_ratio=mean_r,
    ))

    # BREAKOUT_VELOCITY: velocity > p90 and dispersion < median
    breakout_active = False
    if pd.notna(vel) and pd.notna(vel_p90) and pd.notna(disp_med):
        breakout_active = (vel > vel_p90) and (disp < disp_med)
    signals.append(DispersionSignal(
        signal_id="BREAKOUT_VELOCITY",
        name="Breakout Velocity",
        active=breakout_active,
        dispersion=disp,
        mean_ratio=mean_r,
    ))

    return signals


MARKET_WINDOWS = (5, 10, 20)
SECTOR_WINDOW = 10


def breadth_observations(
    dispersion_df: pd.DataFrame,
    values: pd.Series,
    windows: Tuple[int, ...],
) -> pd.DataFrame:
    """Decimal breadth differences at every eligible start, including non-events.

    Input values are indexed by worksheet date. Each horizon counts subsequent
    observations of that worksheet, including rows with missing values. Only
    finite endpoints qualify. The first confirmed composite state and changes
    since the previous complete observation are events. Compute these BEFORE
    filtering outcomes so missing values cannot move an event to a later day.
    """
    columns = ["date", "end_date", "regime", "level_regime", "window", "is_event", "change"]
    if dispersion_df.empty or values.empty:
        return pd.DataFrame(columns=columns)
    states = ["regime", "level_regime"]
    valid = dispersion_df.dropna(subset=states).set_index("date")[states].sort_index()
    if valid.empty:
        return pd.DataFrame(columns=columns)
    valid["is_event"] = valid.ne(valid.shift(fill_value="")).any(axis=1)

    series = pd.to_numeric(values, errors="coerce").sort_index()
    samples = []
    for window in windows:
        if window < 1:
            raise ValueError("Breadth horizons must be positive")
        future = series.shift(-window)
        finite = np.isfinite(series) & np.isfinite(future)
        frame = valid.assign(
            change=(future - series).where(finite),
            end_date=series.index.to_series().shift(-window),
        ).dropna(subset=["change"])
        if not frame.empty:
            frame["window"] = window
            samples.append(frame.reset_index()[columns])
    return pd.concat(samples, ignore_index=True) if samples else pd.DataFrame(columns=columns)


def summarize_breadth(samples: pd.DataFrame, *, baseline: bool = False) -> pd.DataFrame:
    """Summarize transitions by composite state, or pool all eligible starts."""
    keys = ["window"] if baseline else ["regime", "level_regime", "window"]
    if not baseline and not samples.empty:
        samples = samples[samples["is_event"]]
    if samples.empty:
        return pd.DataFrame(columns=[*keys, "mean_change", "win_rate", "count"])
    return samples.groupby(keys).agg(
        mean_change=("change", "mean"),
        win_rate=("change", lambda x: (x > 0).mean()),
        count=("change", "size"),
    ).reset_index()


def calculate_market_breadth_changes(
    dispersion_df: pd.DataFrame,
    market_df: pd.DataFrame,
    windows: Tuple[int, ...] = MARKET_WINDOWS,
) -> pd.DataFrame:
    """Changes in the raw market uptrend ratio, in decimal units by event bucket."""
    market = market_df.set_index("date") if "date" in market_df else market_df
    values = market["ratio"] if not market.empty else pd.Series(dtype=float)
    return summarize_breadth(breadth_observations(dispersion_df, values, windows))


def calculate_forward_returns(
    dispersion_df: pd.DataFrame,
    market_df: pd.DataFrame,
    windows: Tuple[int, ...] = MARKET_WINDOWS,
) -> pd.DataFrame:
    """Compatibility API. mean_return is a decimal breadth difference, not a price return."""
    changes = calculate_market_breadth_changes(dispersion_df, market_df, windows)
    return changes.rename(columns={"mean_change": "mean_return"})


def calculate_sector_edge(
    dispersion_df: pd.DataFrame,
    sector_data: Dict[str, pd.DataFrame],
    window: int = SECTOR_WINDOW,
) -> pd.DataFrame:
    """Mean decimal change in sector 10MA breadth over the next window observations."""
    summaries = []
    for key, frame in sorted(sector_data.items()):
        if not key.startswith("sec_") or frame.empty or "ma_10" not in frame:
            continue
        sector = frame.set_index("date") if "date" in frame else frame
        samples = breadth_observations(dispersion_df, sector["ma_10"], (window,))
        summary = summarize_breadth(samples)
        if not summary.empty:
            summaries.append(summary.assign(sector_key=key))

    columns = ["sector_key", "regime", "level_regime", "mean_change", "win_rate", "count"]
    if not summaries:
        return pd.DataFrame(columns=columns)
    return pd.concat(summaries, ignore_index=True)[columns]
