# Reproducing the Dispersion Monitor

## Snapshot and command

From the repository root, use the current code with the project requirements installed.
The [feature table](../feature-sector-dispersion.md) uses a frozen input from
[3c98210](https://github.com/tradermonty/uptrend-dashboard/commit/3c98210122468da73d526beb5e42958198b47a70).
With that commit available locally, this runs offline and leaves the working database alone.

```bash
work=$(mktemp -d)
git show 3c98210122468da73d526beb5e42958198b47a70:data/uptrend.db > "$work/snapshot.db"
python -m scripts.dispersion_research --db "$work/snapshot.db" --out "$work/report"
cat "$work/report/snapshot.json"
```

Check the SHA-256 against `fa2ebf2094fa1fd37697336c84442f5e5aa752ccc311bd88ff5c607f5eb84fab`.
The snapshot has 572 complete sector observations. Record the code revision alongside
the output. For newer data use a closed, standalone SQLite backup and a new output directory.
Never point this immutable reader at an active database. Missing worksheets, journal files,
no completed outcomes or an existing output directory stop the run.

## Reading the output

- `snapshot.json` identifies the DB bytes, sector dates, coverage, method settings and runtime.
- `observations.csv` records eligible starts, matching end dates, worksheet, metric, confirmed
  state, event flag, horizon and change in percentage points. Use it to inspect overlapping windows.
- `summary.csv` groups completed events by worksheet, composite state and horizon.
  `all_starts` pools all eligible starts for the same worksheet and horizon, including events.
  For the feature table, filter to `worksheet=all` and compare this baseline to
  `sample=events, regime=converged, level_regime=low`. Round `mean_change_pp` to two
  decimals and `positive_share_pct` to one.

## Measurement and limits

The market series is the raw uptrend ratio. Sector outcomes use each sector's trailing
10-observation moving average. A move from 0.20 to 0.25 equals +5 percentage points.
The positive share counts strictly positive changes divided by all completed outcomes,
including ties. These measures describe breadth and contain no security prices.

The script recomputes the dashboard's expanding thresholds and confirmed states from raw rows.
The first complete state starts an event. Later events require a change in the confirmed
dispersion regime or its current level versus the prior complete observation.
Dispersion switches on confirmation after three consecutive valid observations.
Level changes take effect immediately. The sampling rule runs before outcomes are examined.

Horizons count subsequent rows of the measured worksheet. Missing dates can make calendar
spans differ between sectors. A start requires complete sector coverage and finite start and
end values for the measured series. Interior rows still count toward the horizon.
Unfinished outcomes drop out. The date picker changes charts only.

The displayed event counts can include overlapping windows. The all-starts baseline also
overlaps and includes the event sample. These are descriptive in-sample comparisons.
They do not measure independent trials, out-of-sample predictability or trading profits.
Five completed events per sector is a display safeguard, not a significance test.
If any sector lacks that support or a finite mean, the full ranking uses current ratio.
Normal regimes always use current ratio.
