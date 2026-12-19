"""Observed breadth differences and the read-only research workflow."""

import hashlib
import json
import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd
import pytest

from scripts.dispersion_research import write_report
from src.constants import SECTORS
from src.indicator_calculator import (
    breadth_observations,
    calculate_forward_returns,
    calculate_market_breadth_changes,
    calculate_sector_dispersion,
    calculate_sector_edge,
    calculate_indicators,
)


def test_change_is_five_points_and_excludes_nonfinite_endpoints():
    dates = pd.bdate_range("2024-01-01", periods=6)
    disp = pd.DataFrame({
        "date": dates,
        "regime": ["normal"] * 6,
        "level_regime": ["low", "mid", "low", "mid", "low", "low"],
    })
    market = pd.DataFrame({"date": dates, "ratio": [0.20, 0.25, np.nan, 0.22, np.inf, 0.23]})
    changes = calculate_market_breadth_changes(disp, market, windows=(1,))
    assert len(changes) == 1
    row = changes.iloc[0]
    assert row.mean_change * 100 == pytest.approx(5.0)
    assert row["count"] == 1
    assert row.win_rate == 1.0
    legacy = calculate_forward_returns(disp, market, windows=(1,))
    assert legacy.iloc[0].mean_return == pytest.approx(0.05)


def test_no_confirmed_state_cannot_supply_baseline_or_event_samples():
    dates = pd.bdate_range("2024-01-01", periods=6)
    disp = pd.DataFrame({"date": dates, "regime": None, "level_regime": None})
    ratio = pd.Series([0.2] * 6, index=dates)
    assert breadth_observations(disp, ratio, (2,)).empty


def test_horizon_uses_observations_and_transition_precedes_outcome_filter():
    dates = pd.bdate_range("2024-01-01", periods=6)
    disp = pd.DataFrame({
        "date": dates, "regime": ["normal"] * 6,
        "level_regime": ["low", "mid", "mid", "high", "low", "low"],
    })
    # Missing the first mid observation must not manufacture a mid event a row later.
    ratio = pd.Series([0.2, 0.3, 0.4, 0.5, 0.6], index=dates.delete(1))
    sample = breadth_observations(disp, ratio, (2,))
    assert list(sample["date"]) == [dates[0], dates[2], dates[3]]
    assert list(sample["is_event"]) == [True, False, True]
    assert list(sample["end_date"]) == [dates[3], dates[4], dates[5]]
    assert sample["change"].tolist() == pytest.approx([0.2] * 3)


def test_offline_snapshot_matches_monitor_and_includes_baseline(tmp_path):
    dates = pd.bdate_range("2025-01-02", periods=40)
    raw = pd.DataFrame({"date": dates, "count": range(10, 50), "total": 100})
    data = {key: calculate_indicators(raw) for key in ["all", *SECTORS]}
    db = tmp_path / "snapshot.db"
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("CREATE TABLE uptrend_raw(date TEXT, worksheet TEXT, count INTEGER, total INTEGER)")
        conn.executemany("INSERT INTO uptrend_raw VALUES (?, ?, ?, ?)", [
            (day.date().isoformat(), key, count, total)
            for key in data for day, count, total in raw.itertuples(index=False, name=None)
        ])
        conn.commit()
    before = db.read_bytes()
    out = tmp_path / "report"
    write_report(db, out)
    assert db.read_bytes() == before
    meta = json.loads((out / "snapshot.json").read_text())
    assert meta["sha256"] == hashlib.sha256(before).hexdigest()
    summary = pd.read_csv(out / "summary.csv")
    market = summary[(summary.worksheet == "all") & (summary.window == 10)]
    baseline = market[market["sample"] == "all_starts"].iloc[0]
    assert baseline["count"] == 21  # 40 minus MA warm-up (9) minus horizon (10)
    assert baseline.mean_change_pp == pytest.approx(10.0)
    disp = calculate_sector_dispersion(data)
    events = market[market["sample"] == "events"].sort_values("level_regime")
    expected = calculate_market_breadth_changes(disp, data["all"], (10,)).sort_values("level_regime")
    assert events["count"].tolist() == expected["count"].tolist()
    assert events["mean_change_pp"].tolist() == pytest.approx((expected["mean_change"] * 100).tolist())
    sectors = summary[(summary.worksheet != "all") & (summary["sample"] == "events")]
    expected = calculate_sector_edge(disp, data)
    assert len(sectors) == len(expected)
    assert sectors["mean_change_pp"].tolist() == pytest.approx((expected["mean_change"] * 100).tolist())
    observations = pd.read_csv(out / "observations.csv")
    assert len(observations[observations.is_event]) == summary[summary["sample"] == "events"]["count"].sum()
    with pytest.raises(FileExistsError):
        write_report(db, out)
