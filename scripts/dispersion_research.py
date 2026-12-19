"""Reproduce the Dispersion Monitor tables and a matched all-starts baseline offline.

Run from the repository root with python -m scripts.dispersion_research --help.
"""

import argparse
import hashlib
import json
import platform
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

from src.constants import DISPERSION_MIN_REGIME_DAYS, MA_PERIOD, SECTORS
from src.data_processor import MIN_EDGE_EVENTS
from src.indicator_calculator import (
    MARKET_WINDOWS,
    SECTOR_WINDOW,
    breadth_observations,
    calculate_indicators,
    calculate_sector_dispersion,
    summarize_breadth,
)


def _load_snapshot(db: Path):
    """Require a standalone offline SQLite copy. No DBClient initialization or writes."""
    if any(Path(str(db) + suffix).exists() for suffix in ("-wal", "-journal")):
        raise ValueError("Use a standalone SQLite backup without WAL or journal files")
    digest = hashlib.sha256(db.read_bytes()).hexdigest()
    keys = ["all", *SECTORS]
    query = (
        "SELECT worksheet, date, count, total FROM uptrend_raw "
        f"WHERE worksheet IN ({','.join('?' for _ in keys)}) ORDER BY worksheet, date"
    )
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as conn:
        raw = pd.read_sql_query(query, conn, params=keys, parse_dates=["date"])
    if hashlib.sha256(db.read_bytes()).hexdigest() != digest:
        raise ValueError("Snapshot changed while reading")
    missing = set(keys) - set(raw["worksheet"])
    if missing:
        raise ValueError(f"Missing worksheets: {sorted(missing)}")
    data = {key: calculate_indicators(df) for key, df in raw.groupby("worksheet")}
    return digest, data


def write_report(db: Path, out: Path) -> None:
    digest, data = _load_snapshot(db)
    dispersion = calculate_sector_dispersion(data)
    tables = []
    observations = []
    for key, frame in data.items():
        metric = "ratio" if key == "all" else "ma_10"
        windows = MARKET_WINDOWS if key == "all" else (SECTOR_WINDOW,)
        sample = breadth_observations(dispersion, frame.set_index("date")[metric], windows)
        if sample.empty:
            continue
        observations.append(sample.assign(worksheet=key, metric=metric))
        for baseline in (False, True):
            summary = summarize_breadth(sample, baseline=baseline)
            if not summary.empty:
                tables.append(summary.assign(
                    worksheet=key, metric=metric, sample="all_starts" if baseline else "events",
                ))
    if not observations:
        raise ValueError("No completed breadth outcomes")

    rows = pd.concat(observations, ignore_index=True)
    rows["change_pp"] = 100 * rows.pop("change")
    stats = pd.concat(tables, ignore_index=True)
    stats["mean_change_pp"] = 100 * stats.pop("mean_change")
    stats["positive_share_pct"] = 100 * stats.pop("win_rate")
    metadata = {
        "sha256": digest,
        "first_sector_observation": dispersion.date.min().date().isoformat(),
        "last_sector_observation": dispersion.date.max().date().isoformat(),
        "complete_observations": int(dispersion.coverage_complete.sum()),
        "market_horizons": MARKET_WINDOWS, "sector_horizon": SECTOR_WINDOW,
        "sector_ma_period": MA_PERIOD, "confirmation_observations": DISPERSION_MIN_REGIME_DAYS,
        "minimum_events_per_sector": MIN_EDGE_EVENTS,
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
    }
    out.mkdir(parents=True, exist_ok=False)
    rows.to_csv(out / "observations.csv", index=False)
    stats.to_csv(out / "summary.csv", index=False)
    (out / "snapshot.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="Standalone offline SQLite snapshot")
    parser.add_argument("--out", required=True, type=Path, help="New output directory")
    args = parser.parse_args()
    write_report(args.db, args.out)
