# US Market Uptrend Stock Ratio Dashboard Design Document

| Item | Details |
|------|---------|
| Document Type | Software Design Document |
| Project Name | uptrend-dashboard |
| Created | 2026-02-08 |
| Revised | 2026-11-22 |
| Status | v6.4 Collection Manifest and Coverage (Issue #6) |

---

## Revision History

| Date | Version | Changes |
|------|---------|---------|
| 2026-12-04 | v6.8 | Uptrend Ratio page: the explainer link below "Last updated" becomes a filled blue button like the Market Breadth page's ("Today's Uptrend Ratio, Explained Simply →", `class="explainer-btn"`, background #2f66d0, white text, new tab, `rel=noopener`, → `latest/en.html`) with a grey caption "A plain-English read of today's chart, updated daily". It is inline-block, not full width, at 0.9em with 6px x 14px padding, so it stays smaller than the KPI cards above (`explainer_link_html()` in `src/page_footer.py`) |
| 2026-11-26 | v6.7.1 | Oversold sessions get only the deep band: the pale downtrend band now skips them (`_add_downtrend_bands` masks out `_oversold_mask(df)`), so the two bands never overlap and the deep pink is one shade inside and outside downtrends. The About page example chart now matches its lines: pale pink while the 10MA falls until the line drops below 9.7%, deep pink exactly while the line is below it |
| 2026-11-26 | v6.7 | Uptrend Ratio market chart: each run of sessions whose ratio is below the Oversold level (`ratio < lower`, the Status card's rule; blank `lower` uses `LOWER_THRESHOLD`, blank ratio is not oversold) is shaded a deeper pink (`OVERSOLD_BAND_NAME` = "ratio-oversold", `COLOR_OVERSOLD_BAND` = rgba(233, 30, 99, 0.28)) in each panel, whatever the 10MA does. From v6.7.1 the pale downtrend band skips Oversold sessions, so the bands do not overlap. Both band kinds share `_add_bands(fig, dates, mask, name, color)` (one rect per run per panel, from the first session to the next; a run of only the last session gets one session's width so it is visible). The About page legend and example chart show the deeper pink |
| 2026-11-26 | v6.6 | New page "About Uptrend Ratio" (`views/7_About_Uptrend_Ratio.py`, last in `PAGE_SPECS`, `navigation.ABOUT_PAGE`): a plain-language definition for first-time visitors. Sections: 100 dots with the latest whole-market share in green, the 3 universe checks (denominator), the 5 uptrend checks (numerator, with a picture of price above its averages; the legend says price must be above the 20-day and 200-day, and the 50-day above the 200-day), the formula with the latest count/total (`about_page.latest_example(df)` = last row with total > 0; without data the numbers and the dots section are left out), how to read the chart (line colors from `chart_builder` COLOR_TREND_UP/DOWN, COLOR_MA, COLOR_UPPER/LOWER, pink downtrend shading, threshold lines worded as context, not signals), buttons to the public Finviz screen (`kpi_cards.uptrend_screener_url()`, same 8 filters) and the Uptrend Analyzer skill, and a not-investment-advice line. `about_page.about_page_html(example)` returns one HTML block rendered with `st.html`; st.html sanitizes inline `<svg>` away, so each picture is a standalone SVG in a `data:image/svg+xml;base64` `<img>` with alt text and its own white background, so it stays legible on any Streamlit theme. Green dots = ratio x 100 rounded half up; the big number shows the ratio to 0.1%. CSS is scoped to `.about-ur`. The Uptrend Ratio page links to it below the explainer link (`navigation.about_page_link()`, `st.page_link`; skipped when a page script runs without `st.navigation`, e.g. AppTest) |
| 2026-11-26 | v6.5 | Uptrend Ratio page: S&P 500 panel above the market ratio, like the Market Breadth page. `build_market_chart(df, prices, title)` draws two rows on one shared time axis (`make_subplots`, `shared_xaxes`): S&P 500 (SPY close, log scale, label "S&P 500 (SPY) <last close> (<m/d>, log)") in the top 35% (`MARKET_PRICE_PANEL_SHARE`) and the existing ratio traces (segments, 10MA, peaks/troughs, Upper/Lower) below; one unified hover (`hoversubplots="axis"`). Each run of sessions whose 10MA slope is down is shaded pale pink in each panel (`DOWNTREND_BAND_NAME` rect shapes per panel, `yref` = `y domain` / `y2 domain`, from the first down session to the next session), leaving the gap between the panels white; a thin grey line (`PANEL_DIVIDER_NAME`) runs across that gap so the panels read as two charts, like the Market Breadth page. Height `CHART_HEIGHT_MARKET` = 650, phones `CHART_HEIGHT_MARKET_MOBILE` = 560 so both panels fit one screen. Prices come from `data_loader.load_sp500_prices()` / `cached_load_sp500_prices()`: the `Date` and `S&P500_Price` columns of the Market Breadth project's public CSV (`SP500_PRICE_CSV_URL`; env `SP500_PRICE_CSV` overrides with a URL or path, empty disables), cut to the ratio's date range. Any fetch or parse failure, or no prices in range, gives the plain `build_ratio_chart` (no error; phones then use the old 420 px height). The fetch uses a (3, 5) s timeout, and a failed fetch is not cached (`_cached_sp500_prices` raises, `cached_load_sp500_prices` returns an empty frame), so the next run retries. `has_price_panel(fig)` tells the page which mobile height to use. Ratio chart helpers take an optional subplot `row`. Tests set `SP500_PRICE_CSV` empty (autouse fixture) so pages never fetch the CSV |
| 2026-11-24 | v6.4.1 | Explainer pages link to the Uptrend Analyzer skill, like the Market Breadth reports do: `site.SKILL_URLS` = en https://tradermonty.github.io/claude-trading-skills/en/skills/uptrend-analyzer/, ja https://tradermonty.github.io/claude-trading-skills/ja/skills/uptrend-analyzer/ (the skill's intro and how-to page in each language; `SKILL_URL` is the English one). Every page ends with a fixed `<p id="explainer-skill">` note before `</body>` (en "Want to analyze uptrend ratio data with AI? Try the Uptrend Analyzer skill for Claude →"; ja "Claude 向け Uptrend Analyzer スキルの紹介と使い方 →"), opening in a new tab; each page links the skill page in its own language; placed before the last `</html>` when a page has no `</body>`; the index adds the English note under its buttons. The note is added by `site.py`, not written by Claude, and `--refresh-nav` now also adds or re-renders it on already-published pages |
| 2026-11-22 | v6.4 | Collection manifest (Issue #6, part 2): each live `collect.py` run writes `data/collection_manifest.json` (next to `--db`, or `--manifest`) giving every expected worksheet one outcome (persisted / empty / failed / missing) and reconciled coverage counters; dry runs write nothing. The collect workflow commits it. Industry Heatmap and Sector Detail (that sector's industries only) show a coverage caption from it. A failed, crashed or cancelled run publishes only its manifest, marked `data_published: false`, so the caption says the data was not published |
| 2026-11-22 | v6.3.2 | Explainer pages link back to the dashboard: the nav bar on every page starts with a back link "← Dashboard" / "← ダッシュボード" (`site.DASHBOARD_URL` = https://uptrend-dashboard.streamlit.app/) and the index adds an "Open the dashboard" button. `site.refresh_nav(site)` re-renders only the `<nav id="explainer-nav">` block of already-published pages and the index (page bodies untouched); `run_explainer.py --refresh-nav` runs it without any Claude call or analysis |
| 2026-11-22 | v6.3.1 | Uptrend Ratio page: the Current Ratio KPI card opens Finviz's public stock screener with the dashboard's uptrend filters in a new tab (`kpi_cards.uptrend_screener_url()` = `https://finviz.com/screener/stocks?v=111&f=<UPTREND_FILTERS>&ft=4`, no API key; `KpiCard(new_tab=True)` renders `target="_blank" rel="noopener"`). On 2026-11-22 it listed 181 stocks (stocks only; the card value comes from the stocks+ETF `all` row, 183 that day). If the filter policy cannot be loaded, the card renders without a link. The explainer link below the KPIs now links the English page only (the "日本語で読む" link was removed from the app; the GitHub Pages index is unchanged) |
| 2026-11-22 | v6.3 | Summary freshness (Issue #6, part 1): sector and industry summaries carry `As Of` (latest observation date) and `Stale` (latest row is `STALE_AFTER_SESSIONS`=1 or more sessions behind the median worksheet's latest date). Stale rows are left out of the heatmap, its KPI cards and the sector/industry ranking charts with a caption naming them; tables list them with the date highlighted. `sector_summary.csv` / `industry_summary.csv` gain the two columns at the end. Collection outcome manifest and coverage counters remain open |
| 2026-11-22 | v6.2 | Explainer GitHub Pages index is English first ("Read today's explainer" → `latest/en.html`, "日本語で読む" → `latest/ja.html`). The Uptrend Ratio page links to the explainer below "Last updated" (`render_explainer_link()` in `src/page_footer.py`, `EXPLAINER_URL` = https://tradermonty.github.io/uptrend-dashboard/) |
| 2026-11-22 | v6.1 | Explainer cost fix: the first live run (container + skills + code execution) used 4,982,664 input tokens (about $20.4). Python now does all analysis (`explainer.brief`) and Claude only writes each page in one plain Messages request with the eli5 skill text in the system prompt; no container, Skills API, CSV upload or registry. Cost budget $3 per run across all requests |
| 2026-11-22 | v6.0 | Daily ELI5 explainer pages: after each collection, `run_explainer.py` asks Claude (Opus 5.5, Skills API with vendored `uptrend-analyzer` + `eli5`, code execution) to write Japanese and English pages; `explainer.verify` checks the embedded facts block and visible numbers against the analyzer run locally, then `explainer.site` publishes to the `gh-pages` branch with a dated archive, `latest/`, `manifest.json` and an index page (`.github/workflows/publish-explainer.yml`) |
| 2026-11-22 | v5.9 | Industry stock list: a separate daily details export (2 extra Finviz requests) stores each industry's constituent snapshot (`industry_constituents`); Industry Detail shows a "Stocks in this Industry" table; the heatmap gains a stock level (size = market cap, color = daily change, tap → Finviz chart); KPI metrics become color-coded cards without emoji |
| 2026-11-22 | v5.8 | Mobile-friendly layout across all pages (`src/mobile_ui.py`), explicit `st.navigation` so the main page is labeled "Uptrend Ratio" instead of "app", horizontal chart legends, date filter moved out of the sidebar on main/Dispersion pages |
| 2026-11-17 | v5.7 | Issue #35: evidence-gated stock/ETF Finviz routing, read-only matched ticker comparisons, preserved market/Financial fund denominators and historical raw data; see docs/finviz-migration.md. |
| 2026-11-14 | v5.6 | Issue #5: require finite observations from all 11 configured sectors before dispersion statistics/regimes; retain diagnostic dates and export coverage; suppress current signals/advice on incomplete latest observations; preserve chart gaps. Published data is not regenerated in this change. |
| 2026-11-14 | Issue #13 | Comparison date bounds use the union of all selected dated series; shared comparison filter reports per-series coverage, missing/disjoint data and empty/incomplete ranges. Stable page-specific date state resets on selected-set/bounds changes; no stored data changes. |
| 2026-11-14 | Issue #9 | Collection and Excel dry-run never initialize or open the target DB; strict preview exit statuses expose any worksheet failure; normal persistence and live industry tolerance remain unchanged. |
| 2026-11-13 | v5.5 | Finviz CSV response contract (Issue #2): `parse_finviz_export()` validates every 200 body before rows are counted; `InvalidFinvizResponse` (a ValueError) makes malformed, HTML/error, empty, ragged, duplicate-ticker and missing-ticker bodies a worksheet failure, so they can no longer be stored as counts. Header-only bodies remain valid zero-result exports. Parsed with the `csv` module so tickers such as `NA` stay strings. No published data changes. |
| 2026-11-14 | v5.5.1 | Issue #3: New York/XNYS after-close session assertions, fatal per-GET/retry/session-boundary validation, workflow origin evidence and publication gates, read-only date audit and historical-source recovery runbook. No published data changes. |
| 2026-11-06 | v5.4 | `RedactingFilter` no longer raises into the caller on a malformed log call: `_render_log_message()` falls back to a redacted location and template, and drops the arguments. Malformed `exc_info` is replaced by a fixed placeholder through `_render_exception_text()`. `collect.py` configures logging before the missing-key check so that error keeps its format. |
| 2026-11-06 | v5.3 | Sector Dispersion regime stabilization made causal: `_stabilize_regime` replaced by `_confirm_regime` sequential state machine (no lookahead, prefix-invariant labels, transition emitted only on confirmation date). Interior all-sector NaN rows are preserved to reset candidates; leading and trailing all-NaN rows are trimmed before the final partial-day exclusion. Absent dates are not observations. One-time regime relabel covered by docs/corrections/2026-11-regime-relabel.md. |
| 2026-10-14 | v5.2 | Logging boundary renders messages before redaction, sanitizes chained/cached tracebacks and stack text, and excludes the API credential from CollectorConfig repr. Boundary regressions cover numeric/mapping interpolation and nested objects. |
| 2026-10-03 | v5.1 | P1 secret-leak fix: prevent Finviz API key leaking from HTTP debug logs and chained exceptions. Added `redact()`, `RedactingFilter` (handler-level), `configure_logging()`; `_raise_request_error()` raises sanitized `RequestException` with `from None`; `_make_request` uses `from None` on HTTPError paths; `collect.py` wires `configure_logging` with the API key |
| 2026-02-08 | v1 | Initial version (Google Sheets based) |
| 2026-02-08 | v2 | Migrated data store from Google Sheets to SQLite. Ported derived data calculations to Python. Added Excel import functionality |
| 2026-02-08 | v2.1 | Removed signal logic (Long/Short Entry/Exit). Changed chart trend display to green/red/gray color coding |
| 2026-02-08 | v2.2 | Code review fixes. Improved DB connection management, centralized constants, empty data handling, added logging, test improvements |
| 2026-02-08 | v2.3 | Sector Comparison chart improvements. 10MA display, threshold lines, custom palette, latest value annotations, Y-axis % format, legend sorting |
| 2026-04-11 | v5.0 | Sector Dispersion Analysis: cross-sectional dispersion indicator, regime classification, signal detection, forward return stats, new Dispersion Monitor page, CSV export |
| 2026-04-11 | v4.4 | Code quality fixes: extracted `data_loader.py` (DIP fix), unified threshold constants, date validation, exit code gaps, CI concurrency guard |
| 2026-02-18 | v4.3 | Default display period limit: date_input defaults to max 2 years via `default_start_date()`, `python-dateutil` dependency |
| 2026-02-16 | v4.2 | Industry Heatmap: Treemap page for all 149 industries, grouped by sector with RdYlGn colorscale |
| 2026-02-16 | v4.1 | Sector Detail: added Industry Summary CSV download button (2-column layout) |
| 2026-02-16 | v4.0 | Industry-level uptrend analysis: 149 industries, Industry Detail/Comparison pages, data collection scope, CSV export |
| 2026-02-14 | v3.5 | Automated CSV export via GitHub Actions for LLM data access via raw URL |
| 2026-02-14 | v3.4 | CSV download buttons on main page for LLM data analysis |
| 2026-02-11 | v3.3 | Sector summary bar chart click → Sector Detail page navigation |
| 2026-02-11 | v3.2 | Data validation hardening, secret masking, CI test workflow. DB CHECK constraints, Python-level count/total validation, import_excel row filtering, mask_secrets/safe_http_error, GitHub Actions pytest |

### v6.4 Key Changes (Collection Manifest, Issue #6)

**Problem**: the collector logged "161 collected" while only 158 rows were stored: industries with `total=0` are skipped on purpose (`collect_worksheet`), and nothing told them apart from API failures.

- `src/collection_manifest.py`:
  - `build_manifest(result, expected, session_date, scope, dry_run, stored, last_stored, generated_at, aborted=None) -> dict`
  - `write_manifest(manifest, path) -> bool` (atomic temp file + rename; returns False and leaves the file untouched when only `generated_at` would change, so a repeat run does not create a data commit)
  - `load_manifest(path=None) -> dict | None` (None when absent or unreadable); `default_manifest_path()` = the directory of `DB_PATH` (default `data/uptrend.db`) + `collection_manifest.json`, matching where `collect.py` writes it
  - `coverage_caption(manifest, worksheets=None, label=None) -> str`, e.g. `Collection 2026-11-20: 158 of 161 stored · 3 empty (no stocks match the base filters)`; adds `(sectors only)` / `(industries only)` for a scoped run and `run aborted (<error>)` for an aborted one. `worksheets` recounts over a subset from the per-worksheet entries and `label` names it (`Collection D (Technology industries): 12 of 12 stored`); a listed worksheet absent from the manifest counts as not attempted. A manifest with `data_published: false` never claims stored rows: `Collection D: run failed, data not published · 1 failed`, or `Collection D: run did not finish, data not published` when it has no coverage. Empty string without a manifest; a malformed one also gives an empty string instead of raising
  - `mark_unpublished(path, session_date, generated_at, reason="IncompleteRun") -> dict` sets `data_published: false`. When the file is missing, unreadable or from an earlier session (the run crashed or timed out before writing one), it is replaced by a minimal manifest for `session_date` with `coverage: null` and `aborted: "IncompleteRun"`. With `run_manifest=P` (CLI `--run-manifest P`), the run's manifest is read from P and `path` is the published (main's) copy, which is left unchanged (returns None) when it describes a later session, or this session already published by a successful run. `mark_published(path, session_date) -> bool` drops that marker again for the same session only. CLI: `python -m src.collection_manifest {mark-unpublished|mark-published} --session YYYY-MM-DD [--path P]`
- Outcomes, one per expected worksheet: `persisted` (total > 0, written), `fetched` (total > 0 in a dry run), `empty` (total = 0, deliberately not written, not a failure), `failed` (request or validation error), `missing` (never attempted). Non-stored outcomes carry `last_stored` (the worksheet's latest stored date, or null). Every worksheet carries `stored` (whether the DB has its row for the session), so a failure on the second same-day run next to a row stored by the first run is visible. `aborted` is null for a completed run, or the fatal error's name. `data_published` is absent for a run whose data was committed and `false` after the workflow's failure step.
- Coverage: `expected`, `fetched` (= persisted + dry-run fetched + empty), `persisted`, `empty`, `failed`, `missing`, `stored` (expected worksheets with a DB row for the session after the run) and `reconciled` (expected = fetched + failed + missing, and every persisted worksheet has a stored row).
- `scope_worksheets(scope)` in `src/data_collector.py` gives the expected list (shared with `collect_all`).
- `DBClient.worksheets_on(date)` and `DBClient.last_dates()` are read-only queries.
- `collect.py`: after a live `collect_all`, `_write_manifest_safely` writes the manifest and logs the counters (error level when not reconciled). `collect_all(..., result=CollectResult())` fills the caller's result in place, so when `SessionPolicyError` / `MigrationEvidenceError` stops the run, the manifest is still written with `aborted` set and the unreached worksheets as `missing` (exit status stays 1). Any other exception (e.g. `sqlite3.OperationalError`) also writes the manifest with `aborted=<ExcName>` and is then re-raised. Manifest failures are logged and never change the exit status. `--worksheet` runs and dry runs write no manifest.
- Workflow: `collect-data.yml` adds `data/collection_manifest.json` to the data commit when the file exists. When a step after the session preflight fails, or the job is cancelled or times out, the data is still not committed, as before. A separate `if: (failure() || cancelled())` step saves the manifest, aborts any half-finished rebase, resets the checkout to `origin/main` (dropping an unpushed data commit), runs `mark-unpublished --run-manifest <saved run copy>` for the session and commits the manifest alone. A stale re-run (an old session refused by the session policy) or a failure after the same session was already published keeps main's manifest. The runner's `stored` counts stay in the JSON, but the caption never shows them for an unpublished run. Both steps push with `git push origin HEAD:main` and do nothing unless `GITHUB_REF` is `refs/heads/main`, so a manual run dispatched on another branch never replays that branch's code onto main.
- Re-run: "Re-run failed jobs" checks out the original SHA, so its data commit conflicts with the manifest-only commit the failure step pushed. The commit step resolves a conflict in `data/collection_manifest.json` alone with the re-run's copy (`git checkout --theirs` during the rebase) and still fails on any other conflict. After the rebase it runs `mark-published` for the session, because a re-run whose outcome matches the checked-out manifest leaves the file unchanged and would otherwise keep the failed run's marker; it pushes only when HEAD is ahead of `origin/main`.
- Known limits: if `collect.py` fails to write its manifest in a re-run, the first attempt's runner-measured counts are shown as published. A cancellation right after the data push keeps the pushed manifest (same session, published). Whether `cancelled()` steps run after `timeout-minutes` is GitHub's behavior and is not covered by tests.
- `--worksheet` repair runs do not update the manifest, so a caption keeps showing the failure until the next full run.
- Pages: Industry Heatmap (above the KPI cards) shows `coverage_caption(cached_load_manifest())`; Sector Detail (industry section) shows it counted over the selected sector's industries. `data_loader.cached_load_manifest()` is an `st.cache_data` (1 hour) entry like the data loaders, so the sidebar Refresh clears both together; each entry has its own TTL, so they can briefly disagree after a deploy until Refresh or expiry.

### v6.3 Key Changes (Summary Freshness, Issue #6)

**Problem**: an industry whose latest row is old (e.g. `ind_infrastructureoperations`, last observed 2026-03-27) appeared in the heatmap, KPI shares and ranking charts as if it were today's value, and the summary CSVs had no date.

**Staleness policy**: the session calendar is the set of distinct dates observed across all loaded worksheets. The reference session is the median worksheet's latest date (upper median), not the overall max, so a single worksheet with an extra or future-dated row, or the market and sector rows landing before the industries during a collection run, cannot turn every other row stale. A row is stale when its latest observation is `STALE_AFTER_SESSIONS` (= 1, `src/constants.py`) or more sessions behind the reference. One missing session already means the value shown is not the latest session's.

- `build_sector_summary` / `build_industry_summary` / `build_industry_summary_with_sector` append `As Of` (`YYYY-MM-DD`) and `Stale` (bool) after the existing columns. On the Sector Detail page the reference is still computed from every loaded worksheet, not only the selected sector's industries.
- `split_stale_rows(summary) -> (fresh, stale)`; rows without a `Stale` column count as fresh.
- `stale_rows_caption(stale, name_column) -> str` names each stale row with its as-of date; empty string when none.
- `style_status_row` highlights `As Of` / `Stale` in orange bold (`STALE_STYLE`) on stale rows.
- `order_stale_last(summary)` moves stale rows to the end of a table, keeping the order within each group.
- Industry Heatmap: KPI cards and treemap use fresh rows only. A caption lists the stale industries, and the table appends them at the end. A KPI filter applies to the stale rows as well.
- Phones: `Stale` is added to `MOBILE_TABLE_COLUMNS`, so the marker stays visible on compact tables.
- Uptrend Ratio and Sector Detail: the ranking bar charts use fresh rows only, with the same caption. Tables list every row, stale rows last.
- CSV export: `sector_summary.csv` and `industry_summary.csv` become `..., Status, As Of, Stale`. Columns are only appended, so positional readers of the first six columns keep working (the vendored uptrend-analyzer was run against the new file).
- Historical data is not modified.
- The collection manifest and coverage counters followed in v6.4.

### v6.0 / v6.1 Key Changes (Daily Explainer Pages)

**Purpose**: publish a one-minute, picture-first explanation of the latest uptrend ratio every trading day, in Japanese and English, with every past day kept and browsable.

**Flow** (`.github/workflows/publish-explainer.yml`, runs on `workflow_run` of "Collect Finviz Data" and on manual dispatch):

1. `run_explainer.py` runs the vendored `claude_skills/uptrend-analyzer` script locally on `data/uptrend_ratio_timeseries.csv` + `data/sector_summary.csv` and builds `Facts` (date, ratio_pct, count, total, score, zone, exposure). If `manifest.json` already lists that date, it stops without calling the API (`--force` overrides).
2. `explainer.brief.build_brief` (v6.1) precomputes everything a page shows: facts; the score with its 5 components (name, score, weight, signal); thresholds 37 / 9.7 %; the last 30 trading days (ratio, count, 10MA, trend); the 11 sectors sorted by ratio with status; history stats (first date, days, min with date, max, median, days lower than today, the analyzer's percentile); a 5-day-step history series; and past oversold episodes (runs below 9.7 % merged when within 10 trading days, excluding the one still open) with the ratio 20 trading days after each low.
3. `explainer.generate.generate_pages` makes one `client.beta.messages.stream` request per language (`claude-opus-5-5`, effort `high`, max_tokens 48000, `fallbacks="default"`). The system prompt holds the hard rules, the page requirements and the text of `claude_skills/eli5/SKILL.md` (cached with `cache_control`); the user message holds the brief as JSON. The answer is cut from the first `<!doctype` (or `<html`) to the last `</html>`, so a fence, preamble or trailing note is dropped. There is no container, code execution, Skills API or file upload. A refusal or `max_tokens` stop fails the run, and `run_explainer` also turns `anthropic.APIError` into exit 1 with the usage logged. `COST_BUDGET_USD = 3.0` is a hard cap: a request is sent only if the cost so far plus its worst case (max_tokens at the output price) fits. A response served by a fallback model is logged. The brief's `score.composite` is the rounded `facts.score`, and sectors without a row for the latest market date are left out.
4. `explainer.verify.verify_html` rejects a page unless it starts with `<!doctype html`, ends at `</html>` with nothing after it, and: the primary `<html lang>` subtag matches, `<body>` and `<title>` exist, the `<script type="application/json" id="uptrend-facts">` object equals the local facts, every element marked `data-fact="ratio_pct" | "count" | "score"` shows the right value (at least one each; `％` accepted; a score of x.5 may be shown rounded either way), nothing loads from outside (including protocol-relative `//` URLs), and it is under 1 MB. Other numbers on the page are not machine-checked. Problems are sent back for up to 2 fix rounds; if they remain, the run exits 1 and the site is not touched.
5. `explainer.site.publish` writes into the `gh-pages` checkout.

**Site layout** (`gh-pages` branch, served by GitHub Pages):

| Path | Content |
|------|---------|
| `index.html` | English landing and archive (`lang="en"`; Japanese text and links marked `lang="ja"`): "Read today's explainer" → `latest/en.html` with "日本語で読む" → `latest/ja.html`, ratio history sparkline, then every day newest first, grouped by month, with ratio, score chip (zone color) and English / 日本語 links (v6.2: English first) |
| `manifest.json` | One entry per date (facts + page paths), newest first; upserted |
| `latest/{ja,en}.html` | Copy of the newest date (a backfilled older date does not replace it) |
| `YYYY/MM/YYYY-MM-DD-{ja,en}.html` | One page per date, written once and not changed by later days |
| `.nojekyll` | Serve files as-is |

Each page gets a `<nav id="explainer-nav">` right after `<body>` with relative links (index, latest, previous day, other language), so the site works under the project path. Each page also ends with a `<p id="explainer-skill">` note before the last `</body>`, linking to the Uptrend Analyzer skill page in the page's language (`site.SKILL_URLS`). `refresh_nav` replaces both blocks and nothing else. Archived pages are not rewritten, so after a backfill or `--force` of an older date the next day's "previous day" link still points to the date it had; the index is always complete. The gh-pages commit message uses the date just published (`published_date` step output).

**Offline analyzer**: added for v6.0's container (no internet) and still used by `run_explainer.run_analyzer`: the vendored `data_fetcher.UptrendDataFetcher(timeseries_path=, sector_summary_path=)` and CLI flags `--timeseries-csv` / `--sector-summary-csv` read local files; `requests` is imported only for the GitHub download path.

**Secrets / cost**: `ANTHROPIC_API_KEY` repository secret. v6.0's first run (2026-11-22, run 45050627938) cost about $20.4, almost all input tokens from the code execution loop. v6.1 sends about 10K input tokens per page; output (page plus thinking) dominates. The run logs requests, tokens and an approximate dollar cost. The workflow was disabled after the v6.0 run and is re-enabled only after a measured v6.1 run.

---

## v5.9 Key Changes (Industry Stock List)

- **Purpose**: drill down from an industry (Heatmap table / Sector Detail → Industry Detail) to the stocks it contains, and see which of them meet the uptrend screen
- **Per-stock chart**: no in-app chart. The Ticker column is a `st.column_config.LinkColumn` holding `finviz_chart_url(ticker)` = `https://finviz.com/quote.ashx?t={ticker}&p=w` (weekly chart), labelled with the bare ticker via `display_text=TICKER_LINK_PATTERN` (`r"t=([^&]+)"`). Tapping opens Finviz in a new tab (on phones Finviz redirects to its mobile `/stock?t=...&p=w` page). Chosen over fetching prices (yfinance/FMP) to avoid a new data dependency
- **Data source (`src/constituent_collector.py`)**: the count collection is pinned to ticker-only exports (`c=1`, migration evidence fingerprint, v5.7), so it cannot carry details. `ConstituentCollector.collect(date)` makes 2 market-wide stock requests instead: details with base filters and `c=1,2,3,4,6,42,47,66` (Ticker, Company, Sector, Industry, Market Cap $M, Perf Week, Perf YTD, Change; ids verified against the live export on 2026-11-22) and uptrend tickers with uptrend filters (`c=1`). Both reuse `DataCollector._make_request` (session policy, retries, response contract, redaction). The count policy and its fingerprint are unchanged
- **Grouping**: `build_constituent_snapshots(details, uptrend_tickers)` maps the Industry column to worksheet keys with `industry_key_for()` (lowercase, non-alphanumerics removed, must be in `INDUSTRIES`), parses percent strings to fractions (`-` → NaN) and returns one frame per stock industry (ETF/closed-end fund industries are skipped; empty frames clear stale lists). Unknown industry names are logged and ignored
- **Storage**: latest snapshot only — `DBClient.replace_constituents(worksheet, date, df)` deletes and re-inserts one industry's rows in one transaction, so the git-committed DB does not grow daily (~3,000–4,000 rows in total). Industry worksheets only
- **Write rules**: nothing is written unless both exports parse, details has at least one stock, uptrend ⊆ details, and at most 5% of stocks fall in unknown industries (`MAX_UNKNOWN_INDUSTRY_SHARE`; guards against renamed Finviz labels wiping every list). All industries are replaced in ONE transaction (`DBClient.replace_all_constituents(date, snapshots)`), so a storage error leaves every industry on its previous snapshot. `collect.py` calls `collect_constituents_safely()` after `collect_all()` for scopes `all`/`industries`, never on dry run (tested in `tests/test_dry_run_filesystem.py`). Any failure is logged and never changes the exit status; a `SessionPolicyError`/`MigrationEvidenceError` is logged at ERROR and still blocks the write, but is not re-raised because the day's validated count rows would otherwise not be committed. The route is documented in docs/finviz-migration.md as separately governed (not in the policy fingerprint). Local 2026-11-20 check: 2,581 stocks / 181 uptrend across 145 industries, matching the stored `all` row (183/2,661 including ETFs)
- **UI**: Industry Detail adds "Stocks in this Industry" below the ratio chart: caption "N of M stocks in uptrend · as of DATE", table sorted uptrend-first then market cap desc, uptrend tickers bold green, Change/Perf columns green/red by sign. Phones show Ticker/Uptrend/Change/Perf YTD (`MOBILE_CONSTITUENT_COLUMNS`). Before the first collect after deploy, an info message is shown instead. Heatmap table caption now says a row click opens the industry with its stock list
- **Loader**: `load_constituents(worksheet)` / `cached_load_constituents()`, plus `DBClient.fetch_all_constituents()` and `load_all_constituents()` / `cached_load_all_constituents()` (with a `worksheet` column) for the heatmap
- **Heatmap stock level**: `build_industry_heatmap(..., constituents=None)`. When given, `_heatmap_with_stocks()` adds `TICKER|ind_key` nodes under each industry with `branchvalues="total"`: industries keep their uniform/count size and stocks split it by market cap. Stock colors follow the daily change (red–grey–green, saturating at ±3%), sectors/industries keep ratio/status colors as explicit colors (no colorbar). Each stock's `customdata` is its Finviz weekly-chart URL and the tile text is the plain ticker; uptrend stocks are bold with a 3px outline. `maxdepth=2` so the first view stops at industries (desktop) or sectors (phone drilldown)
- **Stock tap opens Finviz (no dead-end zoom)**: Plotly zooms into a tapped leaf and then shows no pathbar, leaving no way back. `mobile_ui.show_treemap(fig, mobile_height)` renders the heatmap via `components.html(treemap_html(fig, height))` (st.plotly_chart cannot attach Plotly events). A `plotly_treemapclick` handler opens `customdata` URLs starting with `https://finviz.com/` in a new tab and returns false to cancel the zoom; sector/industry taps still zoom and the pathbar returns
- **Menu order and page directory**: `PAGE_SPECS` is ordered by use — Uptrend Ratio, Sector Detail, Industry Heatmap, then the rest. Page scripts moved from `pages/` to `views/`: with a `pages/` directory Streamlit could still show its auto-discovered menu (with "app" and file-order entries) before `st.navigation` ran. `tests/test_navigation.py` asserts no `pages/` directory exists. URL paths (derived from file names) are unchanged
- **KPI cards (`src/kpi_cards.py`)**: `KpiCard(label, value, tone)`, `trend_card()`, `status_card()`, `regime_card()`, `kpi_cards_html()` / `render_kpi_cards()` replace `st.columns` + `st.metric` with emoji on the Uptrend Ratio, Sector Detail, Industry Detail, Heatmap and Dispersion pages. Tone colors: up `#0a8f5a`, down `#d63a2f`, overbought `#d62728`, oversold `#2ca02c`, normal `#1f77b4`; a responsive grid gives 2 cards per row on phones. Page tests read cards via `tests/kpi_helpers.py`
- **Heatmap KPI filters**: the five Industry Heatmap cards are same-tab links (`KpiCard(href=..., active=...)`) to `?filter=oversold|normal|overbought|trend_up|trend_down`. `parse_heatmap_filter()` validates the query value (unknown → no filter) and `filter_industry_summary(summary, key)` (`HEATMAP_FILTERS` in data_processor) restricts both the treemap and the Industry Summary table. KPI percentages stay market-wide. The active card gets a ring; tapping it again (or "Show all") clears the filter. A status line shows "Filter: X — N of M industries" with "Jump to table" (`#industry-summary`). A filter link reloads the page (new session)
- **AI skill link (`src/page_footer.py`)**: below Data Download on the Uptrend Ratio page, `render_ai_skill_note()` shows "Want to analyze this uptrend data with AI? Try the Uptrend Analyzer skill for Claude →", linking (new tab, `rel=noopener`) to `UPTREND_ANALYZER_SKILL_URL` = https://tradermonty.github.io/claude-trading-skills/en/skills/uptrend-analyzer/ (same wording/style as the Market Breadth Analysis page)
- **Review fixes before merge (PR #39)**: (1) the `industry_constituents` DDL runs only on the write path (`DBClient._ensure_constituents_table`, called by `replace_all_constituents`); reads on a DB that predates the table return empty frames and leave the file byte-identical, and work on a read-only DB. (2) `show_treemap` uses `st.iframe` (`st.components.v1.html` is deprecated). (3) With a KPI filter on desktop the heatmap keeps the full-market color range (`color_range`), so an oversold industry is never drawn green. (4) Company names are HTML-escaped in stock hover text

### v5.8 Key Changes (Mobile Layout & Navigation)

- **Explicit navigation**: `app.py` is now a router that registers pages via `st.navigation()` from `src/navigation.py` (`PageSpec(path, title, icon, default)`, `PAGE_SPECS`). The former main page moved to `views/0_Uptrend_Ratio.py` and appears as "Uptrend Ratio" in the sidebar menu. Page URLs are unchanged; `st.switch_page()` targets moved from `pages/...` to `views/...` with the directory rename
- **Responsive page CSS**: `inject_mobile_css()` (called after `set_page_config` on every page) applies a `@media (max-width: 640px)` block: smaller headings and padding, metric rows kept as a 2-column card grid instead of one tall stack
- **Mobile chart layout**: `show_chart(fig, mobile_height=None, mobile_hide_annotations=False, **kwargs)` wraps `st.plotly_chart`. When the User-Agent is a phone (`is_mobile_user_agent()` / `is_mobile_client()`), `apply_mobile_layout()` sets `dragmode=False` (finger drag scrolls the page; tap still shows hover), tight margins with axis `automargin`, horizontal x tick labels (`nticks=5`), horizontal legend, smaller fonts, and a horizontal treemap colorbar. Comparison charts hide end-of-line annotations on phones (the legend carries the names)
- **Plotly toolbar (phones only)**: `PLOTLY_CONFIG` hides the Plotly logo and removes lasso/select/zoom-in/zoom-out/autoscale/download buttons; desktop keeps the full toolbar
- **Width API**: `use_container_width=True` (deprecated in Streamlit 1.56) replaced with `width="stretch"` for charts and tables; `requirements.txt` floor raised to `streamlit>=1.56.0` (`st.navigation`, `st.context`, `width=`, `st.iframe`)
- **Compact tables on phones**: `mobile_columns(columns, is_mobile)` → `st.dataframe(column_order=...)` keeps only Sector/Industry/Ratio/Current Ratio/Trend/Status/Regime on phones; all columns on desktop
- **Chart changes (all devices)**: ratio and comparison charts use a horizontal legend below the plot (`HORIZONTAL_LEGEND`) instead of a right-side column, drop the redundant "Date" x-axis title, and the ratio chart Y axis uses `.0%`
- **Shorter default range on phones**: `default_start_date(min_date, max_date, years=None)` gained a `years` override; pages pass `display_years(is_mobile_client())` → `MOBILE_DISPLAY_YEARS = 1` on phones, `DEFAULT_DISPLAY_YEARS = 2` on desktop. Users can still widen the range with the Date Range input
- **No axis titles on phones**: `apply_mobile_layout()` removes x/y axis titles ("Ratio", "Date") to give the plot area the width; tick formats (%, dates) are self-explanatory
- **Heatmap on phones (drilldown)**: `build_industry_heatmap(..., drilldown=True)` adds an "All Sectors" root and sets treemap `maxdepth=2`, so a phone first sees 11 readable sector tiles. Each sector tile shows its stock-weighted ratio (`_weighted_sector_ratio()`, weights = `Total`) and is colored by it (status mode: `_ratio_status()` with Upper/Lower thresholds). Tapping a sector zooms into its industries; the Plotly pathbar returns to the overview. Drilldown uses a fixed 0-60% color scale (`HEATMAP_DRILLDOWN_CMAX`) because sector ratios cluster at 20-45%. Treemap text is 12px on phones. `color_range=(cmin, cmax)` can override the scale. Desktop is unchanged (all 149 tiles, data-range scale)
- **Date filter placement**: main page and Dispersion Monitor show the Date Range input in the main area (was sidebar, hidden on phones), matching the other pages
### v5.7 Key Changes (Finviz Universe Continuity, Issue #35)

- `src/finviz_universe.py` owns the original base/uptrend filters, a whitelist of worksheet routes, new export URL/parameter construction, canonical ticker identity and a versioned policy fingerprint. Market/Financial combine disjoint stock + ETF legs; ETF/closed-end fund industries use ETF; other worksheets use stocks. Every production request pins `c=1`, `type`, `v=151`, and `ft=4`.
- `comparison_report(samples, started_at, completed_at)` records matched numerator/denominator sets, per-route counts, hashes, missing/extra identities, ratios, UTC retrieval window, New York date and latest closed exchange session. Only a complete matching representative matrix is ready. Invalid responses and failed requests remain failures, never zero observations.
- `validate_evidence(report)` / `load_evidence(path)` reject missing, failed, incomplete or mismatched reviewed evidence. `CollectorConfig.migration_evidence_path` defaults to `docs/finviz-migration-evidence.json`. `collect.py` validates before DB initialization; `DataCollector` also validates library construction. Migration policy failures are fatal rather than tolerated industry failures.
- `DataCollector._build_url(uptrend, sector=None, universe=None)` uses `/export/screener`. `_fetch_stock_count()` fetches both halves for every intended route, rejects overlap and numerator identities outside the denominator, and returns counts only after the complete pair is validated. Request pacing is between requests as before; mixed worksheets require four rather than two GETs. Total full-scope traffic increases from 322 to 326 GETs before retries.
- `compare_finviz_exports.py --output NEW.json` is a separate read-only sampler using the unchanged legacy export as baseline. It does not open a DB or publish CSVs and never overwrites a report or the approved evidence. Missing/failed/changed samples cannot authorize collection. See `docs/finviz-migration.md` for the sampled counts, limitations and cutover/revalidation procedure.
- The 2026-11-16 completed-session comparison retained market 508/2730, Financial 105/581 and fund denominators 47/35/3. Stocks-only routing would drop 85 denominator identities. ETF 0/0 remains a no-write industry observation. Raw schema, historical rows and published CSVs are not changed by this implementation.
- Regression suite: `tests/test_finviz_migration.py`; the existing URL/fetch fixtures in `tests/test_data_collector.py`, `tests/test_collection_session.py` and `tests/test_dry_run_filesystem.py` now model explicit empty ETF legs for stock-only samples while preserving retry, secrecy, persistence, tolerance and dry-run assertions.

### v5.6 Key Changes (Complete Sector Coverage)

- `calculate_sector_dispersion(sector_data)` uses exactly `SECTORS`, never the number of supplied frames; unknown `sec_*` keys cannot replace a configured sector. Observed dates come from all recognized frames with a `date` column, including frames without `ma_10`. Values are normalized numerically before finite filtering; object/nullable `pd.NA` and `None` remain missing, and nonnumeric values cannot count toward coverage. No missing session dates are invented.
- All observed dates, including leading warmup, interior gaps and consecutive incomplete tails, remain in the output. New columns: `sector_count` (finite expected-sector values), `expected_sector_count` (11), `coverage_complete` (boolean). No recognized observed dates yields an empty frame with the full schema.
- An incomplete row has NaN for every metric, threshold and regime. Masking occurs before cross-sectional statistics, MA10, velocity or expanding percentiles. MA10 needs 10 contiguous complete observations; 3-observation velocity needs all four observations complete. Expanding thresholds retain earlier valid history, but incomplete values never enter them. Missing regime observations reset pending confirmation; the confirmed regime is retained internally. Complete uninterrupted data retains its numerical calculations.
- `detect_dispersion_signals()` evaluates the final observed row only. Missing/incomplete coverage metadata, missing labels or non-finite primary metrics returns no signals. It never falls back to an earlier date. Its input is the current calculation schema, not a legacy hand-built frame without coverage.
- Dispersion Monitor and the Sector Comparison sidebar display latest observed date/coverage and last complete as-of date. Incomplete latest data withholds current signal banners, metrics, gauge, current regime ranking and action-guide highlights. Historical charts/statistics remain accessible if any complete history exists; otherwise the page explains insufficient coverage. This does not establish wall-clock/session freshness (Issue #3/#6).
- Charts end valid regime bands/timeline runs before missing observations rather than bridging the gap.
- `prepare_dispersion_csv()` retains the original six columns in order (`date`, `dispersion`, `mean_ratio`, `range`, `regime`, `level_regime`) and appends `sector_count`, `expected_sector_count`, `coverage_complete`. Sparse exports include diagnostic rows with blank metrics; exports without recognized dates contain headers only. All export paths use this schema.
- Historical derived values can differ on future deliberate recalculation because previously accepted partial-sector observations no longer contribute. This PR does not regenerate or commit the tracked SQLite DB or published CSVs; review any publication/correction separately.
- Regression coverage: `tests/test_dispersion_coverage.py` covers sparse/missing/unrecognized sectors, malformed later-date frames, non-finite histories, interior/tail gaps, gap-independent statistics, full-data references, causal confirmation/prefix invariance, signal withholding, chart gaps, CSV metadata and real temporary-DB export. `tests/test_dispersion_pages.py` registers both real pages with Streamlit navigation and synthetic loaders to verify complete, partial, never-complete and all-missing states.

### v5.5 Key Changes (Finviz Response Contract)

- **Defect fixed (Issue #2)**: `_make_request` returned any pandas-readable body and `_fetch_stock_count` counted its rows, so an HTTP 200 body `error\nsubscription expired\n` was stored as count=1, total=1.
- **`parse_finviz_export(content: bytes) -> DataFrame`**: enforces the contract in section 10.4 "Finviz CSV response contract (v5.5)". Uses `csv.reader(strict=True)` instead of `pd.read_csv`, because `read_csv` turns real tickers `NA`/`NULL`/`None` into NaN, silently shifts columns when the first data row has an extra field, and fills short rows. All values are kept as strings.
- **`InvalidFinvizResponse(ValueError)`**: raised for any contract violation; `_fetch_export()` (called by `_fetch_stock_count`) re-raises it as `uptrend response: ...` / `total response: ...` with `from None`. Messages carry reasons, row numbers and sizes only, never body text, header names or the URL.
- **Not retried**: an invalid body is a content error. None has been observed in production. A scheduled run that fails because of one can be recovered the same day with a `workflow_dispatch` re-run; earlier days cannot be refetched because `--date` only labels the current snapshot (Issue #3).
- **Classification change**: a 200 empty body used to become an empty DataFrame (`(0, 0)`, skipped as success for `ind_*`). It is now a failure and counts toward `INDUSTRY_FAIL_TOLERANCE`. A real zero-result export is header-only (333 bytes), never empty.
- **Evidence**: collection logs 2026-11-11..13 show 0 empty bodies and 38-42 zero-result responses of exactly 333 bytes per run. A read-only probe on 2026-11-13 found 18 columns, one `Ticker` column, consistent field counts, unique tickers and only `-` as a non-alphanumeric ticker character in the `all` total export (2756 rows).
- **Exception scope**: `collect_all()` catches `RequestException` and `ValueError` (which includes `InvalidFinvizResponse`); the separate `EmptyDataError` entry was removed with the `read_csv` call that raised it.
- **No published data changes**: existing DB rows and CSVs are untouched.

### Revision 2026-12-18 — Dispersion Monitor breadth outcomes (Issue #11)

- `breadth_observations(dispersion_df, values, windows)` aligns confirmed composite states with a date-indexed worksheet. `summarize_breadth(samples, baseline=False)` selects transition events or, with baseline enabled, all eligible starts. Endpoints must be finite. Sampling fewer starts still allows overlapping outcomes.
- `calculate_market_breadth_changes(dispersion_df, market_df, windows=(5, 10, 20))` returns `regime, level_regime, window, mean_change, win_rate, count`. The compatibility wrapper `calculate_forward_returns()` preserves the legacy `mean_return` name. Values are decimal raw market breadth differences. `calculate_sector_edge(..., window=10)` measures changes in each sector's 10MA breadth. Windows count subsequent worksheet observations.
- The Dispersion Monitor shows mean changes in percentage points, completed events, positive share and support for each bucket. `build_sector_ranking_table()` retains decimal `Historical Edge` internally and adds `Events`, `Positive share`, `Support`. `can_rank_by_history(ranking, regime)` requires converged/diverged and at least five events with finite means for every displayed sector. Otherwise the whole table uses current ratio. Chart filters leave both historical tables on full history.
- [Offline reproduction and baseline](operations/dispersion-research.md) use `python -m scripts.dispersion_research` and the same calculation path. No dependency changes. Tests in `tests/test_breadth_history.py`, `tests/test_data_processor.py` and `tests/test_dispersion_pages.py` cover eligible endpoints, date alignment, baseline parity, single-event fallback and rendered units.

### v5.3 Key Changes (Causal Regime Confirmation)

- **Causal regime stabilization**: `_stabilize_regime()` (whole-run re-labelling with lookahead) replaced by `_confirm_regime()` — a left-to-right sequential confirmation state machine. A regime change is confirmed only on the `min_days`-th consecutive valid day; before that, rows keep the previous confirmed regime (absorbing short blips as noise reduction).
- **No lookahead / prefix-invariant labels**: each row's regime depends only on observations up to that row, so appending future history never relabels an earlier row. This is the core defect fix for Issue #4.
- **Missing observations**: a NaN day resets the in-progress candidate run (a missing day provides no evidence), is emitted as NaN, and does not extend a run; it delays confirmation by requiring `min_days` consecutive valid days. (Old behavior counted a NaN-interrupted run as contiguous because it operated on `dropna()`; this is an intentional, conservative change.) A date with no row at all is not an observation and does not reset a run, because it cannot be told apart from a market holiday without a trading calendar.
- **Initial regime**: the first non-NaN classification establishes the baseline immediately; it is never relabeled.
- **Breadth change events**: composite `(regime, level_regime)` transition events now occur at the confirmation date rather than the run start, removing backdating in `calculate_forward_returns()` / `calculate_sector_edge()`.
- **One-time history change**: regime labels in `data/sector_dispersion.csv` change once; see `docs/corrections/2026-11-regime-relabel.md`.
- **New tests**: `TestConfirmRegime`, `TestDispersionRegimePrefixInvariance`, `TestForwardReturnsConfirmationDate`.

### v5.1 Key Changes (Secret Leak Prevention)

- **`redact(text, secrets, mask="***")`**: Replaces `mask_secrets()`. Sanitizes literal secrets passed explicitly plus the `auth=` query param pattern. Type-safe: non-`str` input (e.g. `int`, `None`) is returned unchanged.
- **`RedactingFilter(logging.Filter)`**: Handler-level redaction filter that interpolates `record.getMessage()` before redaction, clears args, sanitizes cached or freshly formatted chained exception text and stack text, and clears raw exc_info before emitting. Applied to HANDLERS (not the root logger) because a filter on the root LOGGER does not see records raised by child loggers such as urllib3.
- **`configure_logging(verbose, secrets)`**: Replaces the inline `logging.basicConfig` in `collect.py`. Keeps the same format/level, and attaches a `RedactingFilter(secrets)` to every handler on the root logger.
- **`DataCollector._raise_request_error(exc)`**: Re-raises a sanitized copy of the original `RequestException` subclass (`exc.__class__(redact(...))`) using `from None`, so the secret-bearing original is not chained into the printed traceback.
- **`_make_request`**: `ConnectionError`/`Timeout` exhaustion and the `except requests.RequestException` fallback now go through `_raise_request_error`; retryable-exhausted and non-retryable `HTTPError` paths use `raise self._safe_http_error(exc) from None`. `_safe_http_error` became an instance method using `redact`.
- **`collect.py`**: Reads `FINVIZ_API_KEY` before calling `configure_logging(args.verbose, secrets=[api_key])`; the except-branch error log uses `redact(str(exc), [api_key])`.
- **Acceptance**: the Finviz API key never appears in any log record or formatted traceback under verbose success, timeout, connection error, HTTP 401, and exhausted 5xx; status/retry/worksheet diagnostics are preserved (redaction masks secrets, not context).

### v5.0 Key Changes (Sector Dispersion Analysis)

- **Cross-sectional dispersion indicator**: `calculate_sector_dispersion()` computes std dev across 11 sectors' 10MA values per day, with expanding-window adaptive thresholds (p25/p75/p90/median)
- **Regime classification**: `converged` (σ < expanding p25), `normal`, `diverged` (σ > expanding p75), with `level_regime` based on mean ratio (`low`/`mid`/`high`)
- **Signal detection**: `detect_dispersion_signals()` with 3 signals: CAPITULATION (converged+low), DIVERGENCE_WARNING (diverged), BREAKOUT_VELOCITY (velocity > p90 & dispersion < median)
- **Breadth changes**: `calculate_forward_returns()` samples composite state transitions. Outcome windows may overlap
- **Sector edge**: `calculate_sector_edge()` computes the change in sector 10MA breadth after regime transitions, keyed by (regime, level_regime) for CAPITULATION-specific ranking
- **New page**: `views/6_Dispersion_Monitor.py` — Signal banner, dual-axis dispersion chart, regime timeline, regime-aware sector ranking, historical stats
- **Sector Comparison integration**: Sidebar dispersion gauge with regime badge and link to Dispersion Monitor
- **New data processor functions**: `build_sector_ranking_table()` (regime-aware sort), `prepare_dispersion_csv()`
- **New chart functions**: `build_dispersion_chart()` (dual-axis with time-series p25/p75 traces), `build_regime_timeline_chart()` (horizontal bar regime visualization)
- **CSV export**: `data/sector_dispersion.csv` always regenerated (stale-file prevention); v5.6 exports incomplete dates with coverage and blank metrics, or headers only if no recognized dates
- **New constants**: `DISPERSION_CONVERGED_FALLBACK`, `DISPERSION_DIVERGED_FALLBACK`, `MEAN_RATIO_LOW/HIGH`, `DISPERSION_VELOCITY_WINDOW`, `DISPERSION_MIN_HISTORY`, `CHART_HEIGHT_DISPERSION/REGIME_TIMELINE`
- **Data guard**: All pages handle insufficient dispersion data gracefully (st.warning + st.stop or N/A display)

### v4.0 Key Changes (Industry-Level Analysis)

- **149 industries added**: `ind_advertisingagencies` through `ind_wastemanagement`, each mapped to one of 11 sectors via `SECTOR_INDUSTRIES` / `INDUSTRY_TO_SECTOR`
- **VALID_WORKSHEETS**: 12 → 161 (1 `all` + 11 sectors + 149 industries)
- **New constants**: `INDUSTRIES`, `INDUSTRY_DISPLAY_NAMES`, `SECTOR_INDUSTRIES`, `INDUSTRY_TO_SECTOR`, `MAX_INDUSTRY_COMPARISON`, `is_sector()`, `is_industry()`
- **Data collection scope**: `CollectScope` enum (`SECTORS`/`INDUSTRIES`/`ALL`), `CollectResult` dataclass with sector/industry split properties. `collect.py --scope all|sectors|industries`. Exit code: sector failures determine exit code, industry failures are warnings only
- **New pages**: `3_Industry_Detail.py` (2-stage selector, parent sector display, status metrics), `4_Industry_Comparison.py` (Within Sector / Cross-Sector modes)
- **Sector Detail drilldown**: Industry summary chart + table with click-to-navigate to Industry Detail
- **Chart functions**: `build_industry_summary_chart()`, `build_industry_comparison_chart()`, shared `_build_comparison_chart()` extracted from sector comparison
- **Data processor**: `get_industry_display_name()`, `build_industry_summary()`, `get_sector_for_industry()`, `style_status_row()` shared across pages
- **Data loader**: `load_sector_data()`, `load_industry_data()`, `cached_load_sector_data()` / `cached_load_all_data()` cross-page cache (moved to `data_loader.py` in v4.4). DB client: `fetch_all_raw_data(worksheets=)` filter
- **CSV export**: Added `industry_summary.csv` as 3rd export file
- **Tests**: 132 → 187 tests (→ 204 after v4.2, → 210 after v4.3)

### v3.5 Key Changes (Automated CSV Export)

- **Automated CSV export**: `export_csv.py` CLI generates 2 CSV files after data collection, committed to git for raw URL access
  - **Timeseries**: `data/uptrend_ratio_timeseries.csv` — all 12 worksheets combined with `worksheet` column, sorted by `sorted(keys())` (`all` first, then `sec_*` alphabetical)
  - **Sector Summary**: `data/sector_summary.csv` — `build_sector_summary()` output minus internal `_key` column
- **New function in `data_processor.py`**: `prepare_all_timeseries_csv(all_data: Dict[str, DataFrame]) -> DataFrame` — combines all worksheets via `prepare_timeseries_csv()`, adds `worksheet` column, formats dates as `YYYY-MM-DD` strings
- **New CLI**: `export_csv.py` — `--db`, `--output-dir`, `--verbose` options. Exit code 1 on DB not found, output dir not found, or empty DB
- **GitHub Actions**: Added "Export CSV files" step after data collection; `git add` includes `data/*.csv`
- **CSV format**: UTF-8, header row, no index, raw decimals (0.29 not 29%), NaN as empty string, dates as `YYYY-MM-DD`
- **Error handling**: `export_csv.py` failure stops workflow before commit step, preventing DB/CSV inconsistency
- **Tests**: 117 → 132 tests (+7 `prepare_all_timeseries_csv`, +8 `export_csv`)

### v3.4 Key Changes (CSV Download)

- **CSV download buttons**: Added 2 download buttons at the bottom of the main page for LLM-friendly data export
  - **Ratio Time Series**: `date, count, total, ratio, ma_10, slope, trend` — date-filtered `calculate_indicators()` output with string trend column ("up"/"down"), excluding chart-only columns
  - **Sector Summary**: `Sector, Ratio, 10MA, Trend, Slope, Status` — `build_sector_summary()` output minus internal `_key` column (v6.3 appends `As Of, Stale`)
- **New function in `data_processor.py`**: `prepare_timeseries_csv()`
- **Values exported as raw decimals** (e.g., 0.29 not 29%) for machine readability
- **Tests**: 114 → 117 tests (added 3 CSV export tests)

### v3.3 Key Changes (Sector Summary Click Navigation)

- **Click-to-navigate**: Clicking a bar in the Sector Summary horizontal bar chart **or a row in the summary table** navigates to the Sector Detail page with that sector pre-selected
- **`_key` column**: Added internal worksheet key column to `build_sector_summary()` output for chart `customdata` mapping (hidden from `st.dataframe` display)
- **`customdata` on bar trace**: `build_sector_summary_chart()` passes `_key` values as `customdata` on the `go.Bar` trace
- **`on_select` event**: `app.py` uses `st.plotly_chart(on_select="rerun")` and `st.dataframe(on_select="rerun", selection_mode="single-row")` to capture click events, sets `st.session_state["selected_sector"]`, and calls `st.switch_page()`
- **Sector Detail pre-selection**: `views/1_Sector_Detail.py` applies a validated `selected_sector` intent to canonical widget state before creating the selector and consumes it only after the requested sector is selected (Issue #12).
- **Streamlit version**: Bumped minimum to `>=1.35.0` for `on_select` parameter support
- **Tests**: 114 tests (added `test_sector_summary_chart_customdata`)

### v3.2 Key Changes (Data Validation, Secret Masking, CI)

- **DB CHECK constraints**: Added `CHECK (count >= 0)`, `CHECK (total >= 0)`, `CHECK (count <= total)` to `uptrend_raw` table definition
- **Python-level validation**: Added `_coerce_whole_number()` (type coercion with bool rejection), `_validate_counts()` (non-negative, count <= total) to `DBClient`
- **Bulk validation**: `upsert_bulk()` now validates missing columns, non-numeric, non-integer, negative, and count > total before DB write
- **Import validation (revised in #30)**: `import_excel.py` rejects the sheet on invalid Count or Total values in dated rows. See §4.5.
- **Secret masking**: Added `mask_secrets()` function to sanitize `auth=` query params from logs/exceptions. Added `_safe_http_error()` to create sanitized HTTPError without URL leakage
- **10MA display fix**: Changed `if status["ratio_10ma"]` to `if status["ratio_10ma"] is not None` to correctly display 0.0% instead of "N/A"
- **External link security**: Added `rel="noopener noreferrer"` to Finviz link
- **CI**: Added `.github/workflows/test.yml` for automated pytest on push/PR
- **Tests**: 105 → 113 tests (secret masking edge cases, bool rejection, float coercion, bulk validation)

### v2.3 Key Changes (Sector Comparison Chart Improvements)

- **MA line as primary display**: Added `use_ma` parameter to `build_sector_comparison_chart()`. Defaults to displaying `ma_10` (10-day moving average), significantly reducing noise
- **Threshold lines**: Upper (37%) / Lower (9.7%) displayed as dashed lines, adding context to the chart
- **11-color custom palette**: Defined `SECTOR_PALETTE`, solving Plotly's default similar-color problem
- **Latest value annotations**: Labels showing sector name and current value (%) at the right end of each line
- **Y-axis percentage format**: `tickformat=".0%"` converts 0.37 to 37%
- **Legend sorting**: Legend automatically sorted by latest value in descending order for at-a-glance ranking
- **Display toggle**: Added "Smoothed (10MA)" / "Raw Ratio" radio buttons to the Sector Comparison page

### v2.2 Key Changes (Code Review Fixes)

- **DB connection management**: Introduced `_connection()` context manager. All methods use `with` pattern. Changed `upsert_bulk()` to `executemany()` + single transaction. Guaranteed rollback on exception
- **Centralized constants**: Created `src/constants.py`. Consolidated `SECTORS`, `VALID_WORKSHEETS`, `SECTOR_DISPLAY_NAMES`. Eliminated 4 duplicate definitions
- **Logging**: Set `logging.getLogger(__name__)` in all source modules
- **Empty data handling**: Added empty DataFrame guards to `get_current_status()`, `build_sector_summary()`, `calculate_indicators()`
- **Worksheet validation**: Added `VALID_WORKSHEETS` check in `upsert_raw_data()`, `upsert_bulk()`
- **NaN handling**: `_calc_ratio()` handles NaN in count/total with `fillna(0)`
- **MarketStatus dataclass**: Changed `get_current_status()` return value from dict to `MarketStatus` dataclass (maintaining dict compatibility)
- **Date filter helper**: Extracted `filter_by_date_range()` shared by `app.py` / `views/*.py`
- **Chart function decomposition**: Split `build_ratio_chart()` into 5 smaller functions
- **Magic number constants**: Consolidated chart heights, thresholds, etc. into `src/constants.py`
- **Public API cleanup**: Renamed `_sector_display_name` to `get_sector_display_name`
- **Test improvements**: Eliminated private function dependencies, added integration tests (Excel → DB → calculation → chart)

### v2 Key Changes

- **Data store**: Google Sheets → SQLite (`data/uptrend.db`)
- **Data access layer**: `sheets_client.py` → `db_client.py`
- **Derived data calculation**: Google Sheets formulas → `indicator_calculator.py` (Python/pandas calculation)
- **Data migration**: Added bulk import tool `import_excel.py` for importing from Excel files
- **Dependencies**: Removed `gspread`, `oauth2client`. Added `openpyxl`
- **stocktrading changes**: Change write destination from Google Sheets to SQLite (future work)

---

## 1. Overview

### 1.1 Purpose

Provide an interactive web dashboard for visualizing Uptrend Stock Ratio data in the US market.

Data is read from raw data (Count, Total) stored in SQLite, derived indicators (Ratio, 10MA, Slope, Trend) are calculated in Python, and trend states are visualized with green (up) / red (down) / gray (insufficient data) color coding.

### 1.2 Scope

- Read raw data (Count, Total) from SQLite
- Python calculation of derived indicators (Ratio, 10MA, Slope, Trend)
- Time series visualization of Ratio for the full market (all), 11 sectors, and 149 industries
- Green/red/gray color-coded trend state display
- Cross-sector and cross-industry comparison charts
- Sector → Industry drilldown navigation
- Historical data import from Excel files

### 1.3 Out of Scope

- Direct access to Finviz / Alpaca APIs
- Trade execution / position management
- User authentication / access control
- Changes to stocktrading write logic (listed as future work only)

---

## 2. System Architecture

### 2.1 Overall Structure

```
┌───────────────────────────────────────────────────────────────┐
│                      Streamlit App                             │
│                                                               │
│  ┌──────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐│
│  │ app.py   │ │1_Sector_    │ │2_Sector_    │ │3_Industry_  │ │4_Industry_  │ │5_Industry_  ││
│  │ (Main)   │ │ Detail.py   │ │ Comparison  │ │ Detail.py   │ │ Comparison  │ │ Heatmap.py  ││
│  └────┬─────┘ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘│
│       │              │               │               │               │       │
│       └──────────────┼───────────────┼───────────────┼───────────────┘       │
│                        │                                      │
│              ┌─────────▼────────────┐                         │
│              │  chart_builder.py    │  ← Plotly Figure gen    │
│              └─────────┬────────────┘                         │
│                        │                                      │
│              ┌─────────▼────────────┐                         │
│              │  data_processor.py   │  ← Status aggregation   │
│              └─────────┬────────────┘                         │
│                        │                                      │
│              ┌─────────▼────────────┐                         │
│              │indicator_calculator  │  ← Derived indicator    │
│              │         .py         │     (Ratio, 10MA, etc.) │
│              └─────────┬────────────┘                         │
│                        │                                      │
│              ┌─────────▼────────────┐                         │
│              │  data_loader.py      │  ← Load + cache +       │
│              │                      │     CSV→DB bootstrap    │
│              └─────────┬────────────┘                         │
│                        │                                      │
│              ┌─────────▼────────────┐                         │
│              │  db_client.py        │  ← SQLite read/write    │
│              └─────────┬────────────┘                         │
│                        │                                      │
└────────────────────────┼──────────────────────────────────────┘
                         │ sqlite3
                         ▼
              ┌────────────────────────┐
              │  data/uptrend.db       │
              │  (SQLite)              │
              └────────────────────────┘

┌──────────────────────┐
│  import_excel.py     │ ← Excel → SQLite bulk import
│  (CLI tool)          │
└──────┬───────────────┘
       │ openpyxl.load_workbook() + INSERT
       ▼
  data/uptrend.db
```

### 2.2 Layer Structure

| Layer | File | Responsibility |
|-------|------|----------------|
| Presentation | `app.py`, `views/*.py` | Streamlit UI, user interaction |
| Chart | `src/chart_builder.py` | Plotly Figure object generation |
| Processing | `src/data_processor.py` | Status aggregation, sector summary building |
| Calculation | `src/indicator_calculator.py` | Derived indicator calculation (Ratio, 10MA, Slope, Trend) |
| Data Access | `src/db_client.py` | SQLite read/write, table initialization |
| CLI Tools | `import_excel.py` | Historical data import from Excel |
| CLI Tools | `export_csv.py` | CSV export for LLM access (v3.5, +industry_summary v4.0) |

### 2.3 Data Flow

```
[Dashboard Display]

SQLite (uptrend_raw: date, worksheet, count, total)
  │
  │ db_client.fetch_raw_data(worksheet)
  ▼
pd.DataFrame (date, count, total)          ← Raw data only
  │
  │ indicator_calculator.calculate_indicators(df)
  ▼
pd.DataFrame (+ ratio, ma_10, slope,       ← Derived indicators added
               trend_up, trend_down,
               upper, lower)
  │
  │ data_processor / chart_builder
  ▼
st.plotly_chart()                           ← Browser rendering


[Excel Import]

Excel file (past Google Sheets export)
  │
  │ import_excel.py → openpyxl.load_workbook()
  ▼
Extract date, worksheet (=sheet name), count, total
  │
  │ db_client.upsert_bulk()
  ▼
SQLite uptrend_raw table
```

---

## 3. Data Design

### 3.1 Data Source

| Attribute | Value |
|-----------|-------|
| Storage | SQLite |
| File path | `data/uptrend.db` |
| Access mode | Read-only from the dashboard |
| Stored data | Raw data (Count, Total) only |
| Derived data | Calculated in Python at read time (not stored in DB) |

### 3.2 Design Policy: Store Raw Data Only

**Rationale:**

1. **Single Source of Truth** — Count/Total is the only true data. Ratio and other values are always derived from it
2. **Immediate reflection of calculation logic changes** — When changing MA period or thresholds, only code changes are needed (no DB recalculation)
3. **Minimal DB size** — Only 4 columns. Under ~1 MB even after 10 years of operation
4. **Data consistency** — No inconsistency of derived data (stale data remaining after calculation logic changes)

### 3.3 SQLite Table Definition

```sql
CREATE TABLE uptrend_raw (
    date      TEXT    NOT NULL,   -- 'YYYY-MM-DD' (ISO 8601)
    worksheet TEXT    NOT NULL,   -- 'all', 'sec_technology', etc.
    count     INTEGER NOT NULL CHECK (typeof(count) = 'integer' AND count >= 0),
    total     INTEGER NOT NULL CHECK (typeof(total) = 'integer' AND total >= 0),
    CHECK (count <= total),
    PRIMARY KEY (date, worksheet)
);

CREATE INDEX idx_uptrend_raw_worksheet ON uptrend_raw (worksheet, date);
PRAGMA user_version = 1;
```

**Table: `uptrend_raw`**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| date | TEXT | NOT NULL, PK | Date (YYYY-MM-DD) |
| worksheet | TEXT | NOT NULL, PK | Category name |
| count | INTEGER | NOT NULL, CHECK >= 0 | Uptrend stock count |
| total | INTEGER | NOT NULL, CHECK >= 0 | Total stock count |

**Table-level CHECK constraint:** `count <= total`

**Schema version 1 (Issue #8).** The count checks apply after SQLite affinity conversion. Both fields must be stored as INTEGER. Legacy databases (user_version 0) can still be read and receive validated DBClient writes. Opening an existing schema never upgrades it or adds an index. See the [offline upgrade and recovery procedure](operations/sqlite-migration.md) before changing any existing store.

**Composite primary key:** `(date, worksheet)` — Prevents duplicates for the same date and category
**Index:** `(worksheet, date)` — Optimizes time-series queries by category

**Table: `industry_constituents` (v5.9)** — latest stock list per industry, not historical. Replaced per industry on each collect.

```sql
CREATE TABLE IF NOT EXISTS industry_constituents (
    worksheet  TEXT    NOT NULL,   -- 'ind_*' only
    ticker     TEXT    NOT NULL,
    date       TEXT    NOT NULL,   -- snapshot date (YYYY-MM-DD)
    company    TEXT,
    market_cap REAL,               -- $M, as exported by Finviz
    change     REAL,               -- daily change, fraction (0.05 = 5%)
    perf_week  REAL,               -- fraction
    perf_ytd   REAL,               -- fraction
    is_uptrend INTEGER NOT NULL CHECK (is_uptrend IN (0, 1)),
    PRIMARY KEY (worksheet, ticker)
);
```

This table is an exception to "store raw data only" (3.2): it is a snapshot of the screen's input, not a derived indicator.

### 3.4 Worksheet Values

| Value | Description | Data Start Date | Approx. Rows |
|-------|-------------|-----------------|--------------|
| `all` | Full market aggregate | 2023-08-11 | ~650 |
| `sec_basicmaterials` | Basic Materials | 2024-07-21 | ~370 |
| `sec_communicationservices` | Communication Services | 2024-07-21 | ~370 |
| `sec_consumercyclical` | Consumer Cyclical | 2024-07-21 | ~370 |
| `sec_consumerdefensive` | Consumer Defensive | 2024-07-21 | ~370 |
| `sec_energy` | Energy | 2024-07-21 | ~370 |
| `sec_financial` | Financial | 2024-07-21 | ~370 |
| `sec_healthcare` | Healthcare | 2024-07-21 | ~370 |
| `sec_industrials` | Industrials | 2024-07-21 | ~370 |
| `sec_realestate` | Real Estate | 2024-07-21 | ~370 |
| `sec_technology` | Technology | 2024-07-21 | ~370 |
| `sec_utilities` | Utilities | 2024-07-21 | ~370 |
| `ind_*` (149 entries) | Industries (e.g., `ind_semiconductors`, `ind_banksregional`, etc.) | v4.0+ | — |

> **v4.0:** 149 industry worksheets added. Full list defined in `src/constants.py` `INDUSTRIES`. Each industry belongs to exactly one sector via `SECTOR_INDUSTRIES` mapping. Total: 161 worksheets (1 `all` + 11 `sec_*` + 149 `ind_*`).

### 3.5 Data Volume Estimate

| Item | Before v4.0 | After v4.0 |
|------|-------------|------------|
| Worksheets | 12 | 161 |
| Daily row increase | 12 | 161 |
| Annual row increase | ~3,024 | ~40,572 |
| Total rows after 10 years | ~35,000 | ~408,000 |
| DB size after 10 years | ~1 MB | ~13 MB |

### 3.6 Derived Data Definitions

The following data is not stored in the DB; `indicator_calculator.py` calculates it at read time.

| Column | Formula | Description |
|--------|---------|-------------|
| ratio | `count / total` | Uptrend stock ratio (0.0–1.0) |
| ma_10 | `ratio.rolling(10).mean()` | 10-day simple moving average of Ratio |
| slope | `ma_10.diff()` | 1-day change of 10MA |
| trend_up | `ratio` (when slope > 0) / NaN | Ratio value during uptrend |
| trend_down | `ratio` (when slope <= 0) / NaN | Ratio value during downtrend |
| upper | constant `0.37` | Overbought threshold |
| lower | constant `0.097` | Oversold threshold |

### 3.7 Status Determination Logic

```
Trend:
  slope > 0 → "up" (green)
  slope <= 0 → "down" (red)
  slope is NaN (insufficient data) → "neutral" (gray)

Status:
  ratio > upper (0.37) → "Overbought"
  ratio < lower (0.097) → "Oversold"
  otherwise → "Normal"
```

### 3.8 Chart Color Coding

The Ratio time series line is color-coded segment by segment according to trend state.

| Trend State | Condition | Color | Color Code |
|-------------|-----------|-------|------------|
| Uptrend | slope > 0 | Green | `#00cc96` |
| Downtrend | slope <= 0 | Red | `#ef553b` |
| Insufficient data | slope is NaN (below MA calculation period) | Gray | `#636efa` |

Implementation: Plotly `Scatter` traces are split into segments of consecutive identical trend states, with the corresponding color assigned to each segment. Boundary points between adjacent segments are duplicated to prevent gaps.

---

## 4. Module Design

### 4.0 constants.py — Constants Module (new in v2.2, extended v4.0)

Centrally manages constants used across all modules.

| Constant | Description |
|----------|-------------|
| `SECTORS` | List of 11 sector worksheet names |
| `INDUSTRIES` | List of 149 industry worksheet names (v4.0) |
| `VALID_WORKSHEETS` | `["all"] + SECTORS + INDUSTRIES` (161 entries, v4.0) |
| `SECTOR_DISPLAY_NAMES` | Sector suffix → display name mapping |
| `INDUSTRY_DISPLAY_NAMES` | Industry suffix → display name mapping (v4.0) |
| `SECTOR_INDUSTRIES` | Sector key → list of industry keys mapping (v4.0) |
| `INDUSTRY_TO_SECTOR` | Industry key → sector key reverse lookup (v4.0) |
| `MAX_INDUSTRY_COMPARISON` | Max industries in comparison chart (15, v4.0) |
| `UPPER_THRESHOLD` | Overbought threshold (0.37) |
| `LOWER_THRESHOLD` | Oversold threshold (0.097) |
| `MA_PERIOD` | Moving average period (10) |
| `CHART_HEIGHT_*` | Chart height constants (`CHART_HEIGHT_HEATMAP = 700` added v4.2) |
| `DEFAULT_DISPLAY_YEARS` | Default display period limit in years (2, v4.3) |

**Helper functions (v4.0):**

| Function | Signature | Description |
|----------|-----------|-------------|
| `is_sector` | `(ws: str) -> bool` | Check if worksheet is a sector |
| `is_industry` | `(ws: str) -> bool` | Check if worksheet is an industry |

### 4.1 db_client.py — Data Access Layer

**Class: `DBClient`**

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(db_path: str = "data/uptrend.db")` | DB connection, automatic table creation |
| `_connection` | `() -> ContextManager` | DB connection context manager (auto commit/rollback/close) |
| `_init_tables` | `() -> None` | Call `src.db_schema.initialize_empty(conn)` to create schema v1 only in an empty unversioned store |
| `_coerce_whole_number` | `(value, field_name) -> int` | Static. Exact native signed-64-bit int from typed Python/NumPy integer or finite whole float; reject bool/missing/unsupported/out-of-range input (Issue #7) |
| `_validate_counts` | `(count, total) -> Tuple[int, int]` | Coerce + validate non-negative, count <= total (v3.2) |
| `upsert_raw_data` | `(date, worksheet, count, total) -> None` | Single row UPSERT with worksheet + count/total validation |
| `upsert_bulk` | `(df: DataFrame) -> None` | DataFrame bulk UPSERT with comprehensive validation (v3.2) |
| `fetch_raw_data` | `(worksheet: str) -> DataFrame` | Fetch all data for specified category |
| `fetch_all_raw_data` | `(worksheets=None) -> Dict[str, DataFrame]` | Fetch categories (all if None, filtered subset if specified, v4.0) |
| `get_worksheets` | `() -> List[str]` | List of registered category names |
| `get_date_range` | `(worksheet: str) -> Tuple[str, str]` | Date range for specified category |
| `replace_constituents` | `(worksheet: str, date: str, df: DataFrame) -> None` | Atomically replace one industry's stock list (v5.9). Rejects non-`ind_*` worksheets, bad dates, missing `CONSTITUENT_COLUMNS`. Empty df clears. NaN → NULL |
| `fetch_constituents` | `(worksheet: str) -> DataFrame` | Columns `date` + `CONSTITUENT_COLUMNS`, `is_uptrend` as bool; empty frame with columns when none (v5.9) |

**data_processor.py additions (v5.9):** `prepare_constituents_table(df) -> DataFrame` (display columns Ticker / Company / Uptrend / Market Cap ($M) / Change / Perf Week / Perf YTD; uptrend first, then market cap desc; Ticker values are Finviz URLs), `finviz_chart_url(ticker) -> str`, `TICKER_LINK_PATTERN`, `style_constituent_row(row) -> List[str]`, `summarize_constituents(df) -> {"total", "uptrend", "as_of"}`. **constants.py:** `CONSTITUENT_COLUMNS`. **mobile_ui.py:** `mobile_columns(columns, is_mobile, keep=MOBILE_TABLE_COLUMNS)`, `MOBILE_CONSTITUENT_COLUMNS`.

**Offline database upgrades.** `migrate_db.py --db PATH` calls `src.db_schema.preflight(path)`. Adding `--apply --backup NEW_PATH` calls `migrate(path, backup)`. Both return version and raw row count. The upgrade runs under BEGIN IMMEDIATE, verifies a SQLite backup, rebuilds only the known v0 raw table and index, checks integrity and schema, then commits. Repeating the command on v1 only verifies the store. `tests/test_db_migration.py` covers direct SQL constraints, legacy reads, rollback, backups, schema drift and a disposable copy of the checked-out database.

**DB validation revision history:**

| Date | Change |
|------|--------|
| 2026-12-18 | Issue #8: versioned SQLite schema and explicit offline migration. Published data stays unchanged. |
| 2026-11-14 | Issue #7: shared scalar/bulk native-integer validation, exact signed-64-bit bounds, positional binding, duplicate required-column rejection, and atomicity regressions. No historical data/schema rewrite. |

**Count/Total Validation (Issue #7):**

Both `upsert_raw_data()` and `upsert_bulk()` apply `_validate_counts()` / `_coerce_whole_number()` before writing. Integral Python/NumPy scalars become native Python `int`; finite whole-valued Python/NumPy floats are converted only after checking that they have no fractional part. Normalized integers must fit SQLite's signed 64-bit range, then satisfy `0 <= count <= total`. There is no blanket `pd.to_numeric` or float conversion.

| Check | `upsert_raw_data` | `upsert_bulk` |
|-------|-------------------|---------------|
| Missing/duplicate required columns | N/A | Reject missing or duplicated `date`, `worksheet`, `count`, `total` names |
| Bool rejection | Python/NumPy bool -> ValueError | Same scalar validator, preserving original scalar types |
| Unsupported/missing values | Reject strings (including numeric strings), Decimal/Fraction/complex/duration, None/NA/NaN/infinities | Same scalar validator; no automatic text-to-number conversion |
| Whole numeric values | Typed integer or finite whole float -> native Python int | Same scalar validator; preserve exact large integers |
| SQLite bounds | Reject outside `[-2**63, 2**63-1]` before binding | Same scalar validator before the transaction |
| Negative/count > total | ValueError | Same business rules, with zero-based row position in diagnostics |
| Row binding | Single native tuple | `itertuples(index=False, name=None)` over required columns; independent of row labels |
| Batch safety | Existing UPSERT transaction | Validate every tuple first, then one transactional `executemany`; rollback SQL failures |

Duplicate/non-default/MultiIndex row labels are supported without mutating the caller's frame. Duplicate primary keys retain ordered last-row-wins UPSERT behavior. SQLite INTEGER type/exactness, nullable inputs, invalid final-row preflight and trigger-induced SQL rollback are verified in `tests/test_db_integer_binding.py`; importer/exporter/integration suites cover existing producers. See [typed inputs and operational boundaries](operations/sqlite-integer-inputs.md) for the intentional bulk numeric-string compatibility change, caller-side precision precautions and the exclusion of historical BLOB repair/schema migration.

**DB Connection Management Pattern (v2.2):**

```python
@contextmanager
def _connection(self):
    conn = sqlite3.connect(self.db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
```

All DB operation methods use the `with self._connection() as conn:` pattern, ensuring connection leak prevention and transaction safety.

**UPSERT Statement:**

```sql
INSERT OR REPLACE INTO uptrend_raw (date, worksheet, count, total)
VALUES (?, ?, ?, ?)
```

**fetch_raw_data Query:**

```sql
SELECT date, count, total
FROM uptrend_raw
WHERE worksheet = ?
ORDER BY date ASC
```

**Caching:**

| Function | Module | TTL | Description |
|----------|--------|-----|-------------|
| `load_all_data()` | `data_loader.py` | — | Loads all 161 worksheets + `calculate_indicators()`. Auto-bootstraps DB from CSV if needed |
| `load_sector_data()` | `data_loader.py` | — | Loads `["all"] + SECTORS` (12 worksheets) + `calculate_indicators()` |
| `load_industry_data()` | `data_loader.py` | — | Loads industries (optional sector filter) + `calculate_indicators()` |
| `cached_load_all_data()` | `data_loader.py` | 3600 sec | `@st.cache_data` wrapper for `load_all_data()`, cross-page shared |
| `cached_load_sector_data()` | `data_loader.py` | 3600 sec | `@st.cache_data` wrapper for `load_sector_data()`, cross-page shared |

### 4.2 indicator_calculator.py — Derived Indicator Calculation Layer (new)

| Function | Signature | Description |
|----------|-----------|-------------|
| `calculate_indicators` | `(df: DataFrame, config: IndicatorConfig = None) -> DataFrame` | Adds all derived indicator columns to the raw data DataFrame |
| `_calc_ratio` | `(df) -> Series` | count / total (NaN handled with `fillna(0)`) |
| `_calc_ma` | `(ratio, period) -> Series` | Moving average |
| `_calc_slope` | `(ma) -> Series` | 1-day change of MA |
| `_calc_trend` | `(ratio, slope) -> (Series, Series)` | trend_up, trend_down |

**IndicatorConfig:**

```python
@dataclass
class IndicatorConfig:
    ma_period: int = 10           # Moving average period
    upper_threshold: float = 0.37 # Overbought threshold
    lower_threshold: float = 0.097 # Oversold threshold
```

Consolidating settings into a class enables managing threshold and MA period changes in a single place.

**Input DataFrame (from db_client):**

| Column | Type |
|--------|------|
| date | datetime64 |
| count | int |
| total | int |

**Output DataFrame (after calculate_indicators):**

| Column | Type | Calculated From |
|--------|------|-----------------|
| date | datetime64 | Unchanged |
| count | int | Unchanged |
| total | int | Unchanged |
| ratio | float | count / total |
| ma_10 | float | ratio.rolling(10).mean() |
| slope | float | ma_10.diff() |
| trend_up | float or NaN | ratio if slope > 0 |
| trend_down | float or NaN | ratio if slope <= 0 |
| upper | float | constant 0.37 |
| lower | float | constant 0.097 |

### 4.3 data_processor.py — Status Aggregation Layer

Responsibility changes from v1:

| v1 Responsibility | v2 Change |
|-------------------|-----------|
| Type conversion/cleaning (`process_worksheet_data`) | **Removed** — Types are determined at DB fetch time |
| `_clean_numeric` helper | **Removed** — No longer needed |
| `get_current_status` | **Retained** — Extract status from latest row |
| `build_sector_summary` | **Retained** — Build sector summary |
| `_sector_display_name` | **Retained** — Category name to display name conversion |

**v2.2 Functions:**

| Function | Signature | Description |
|----------|-----------|-------------|
| `get_current_status` | `(df: DataFrame) -> MarketStatus` | Extract status from latest row (empty DF handling) |
| `build_sector_summary` | `(all_data: Dict) -> DataFrame` | Build all-sector summary (empty data handling) |
| `get_sector_display_name` | `(name: str) -> str` | Category name → display name conversion (public API) |
| `filter_by_date_range` | `(df, start, end) -> DataFrame` | Date range filter |
| `prepare_timeseries_csv` | `(df: DataFrame) -> DataFrame` | Select/format columns for time series CSV export (v3.4) |
| `prepare_all_timeseries_csv` | `(all_data: Dict[str, DataFrame]) -> DataFrame` | Combine all worksheets into single timeseries CSV with `worksheet` column (v3.5) |
| `get_industry_display_name` | `(name: str) -> str` | Industry key → display name conversion (v4.0) |
| `build_industry_summary` | `(all_data: Dict, sector_key=None) -> DataFrame` | Industry summary (all or filtered by sector, v4.0) |
| `get_sector_for_industry` | `(industry_key: str) -> Optional[str]` | Reverse lookup: industry → parent sector (v4.0) |
| `style_status_row` | `(row) -> list` | Row styling for Trend/Status columns, shared across pages (v4.0); As Of/Stale highlighted on stale rows (v6.3) |
| `split_stale_rows` | `(summary: DataFrame) -> tuple[DataFrame, DataFrame]` | Split a summary into fresh and stale rows by the `Stale` column (v6.3) |
| `order_stale_last` | `(summary: DataFrame) -> DataFrame` | Stale rows moved to the end, order otherwise kept (v6.3) |
| `stale_rows_caption` | `(stale: DataFrame, name_column: str) -> str` | Caption naming stale rows and their as-of dates (v6.3) |
| `build_industry_summary_with_sector` | `(all_data: Dict) -> DataFrame` | Industry summary with Sector and Total columns for heatmap (v4.2) |
| `default_start_date` | `(min_date: date, max_date: date) -> date` | Default start date clamped to at most DEFAULT_DISPLAY_YEARS years before max_date (v4.3) |

**MarketStatus dataclass (new in v2.2):**

```python
@dataclass
class MarketStatus:
    date: str
    ratio: float
    ratio_10ma: Optional[float]
    trend: str
    slope: float
    is_overbought: bool
    is_oversold: bool
```

Provides dict-compatible `__getitem__`, `__contains__`, `keys()` methods. Improves type safety without breaking existing code.

**get_current_status Return Value (unchanged from v1):**

```python
{
    "date": str,           # "2024-01-08"
    "ratio": float,        # 0.29
    "ratio_10ma": float,   # 0.288
    "trend": str,          # "up" | "down"
    "slope": float,        # 0.001
    "is_overbought": bool, # False
    "is_oversold": bool,   # False
}
```

> **Note:** Column names referenced by `get_current_status` changed in v2. `"10MA ratio"` → `"ma_10"`, `"Trend Up ratio"` → `"trend_up"`, etc. Aligned with indicator_calculator output column names.

**build_sector_summary Output Columns (unchanged from v1):**

| Column | Type | Description |
|--------|------|-------------|
| Sector | str | Display name |
| Ratio | float | Latest ratio |
| 10MA | float | Latest ma_10 |
| Trend | str | "Up" / "Down" |
| Slope | float | Latest slope |
| Status | str | "Overbought" / "Oversold" / "Normal" |
| _key | str | Internal worksheet key (e.g., "sec_technology"). Used for chart `customdata`; excluded from `st.dataframe` display (v3.3) |

### 4.4 chart_builder.py — Chart Generation Layer

v2.1 removed signal markers and switched to Ratio line color coding. v2.2 split `build_ratio_chart` into 5 helper functions.

**Public Functions:**

| Function | Signature | Description |
|----------|-----------|-------------|
| `build_ratio_chart` | `(df, title) -> go.Figure` | Ratio time series chart (calls helpers below) |
| `build_market_chart` | `(df, prices, title) -> go.Figure` | S&P 500 (log) panel above the ratio on a shared time axis; falls back to `build_ratio_chart` without prices in range (v6.5) |
| `build_sector_summary_chart` | `(summary_df) -> go.Figure` | Sector horizontal bar chart (with `customdata` for click navigation, v3.3) |
| `build_sector_comparison_chart` | `(all_data, selected, use_ma=True) -> go.Figure` | Sector comparison overlay (v2.3, refactored v4.0) |
| `build_industry_summary_chart` | `(summary_df, sector_name="") -> go.Figure` | Industry horizontal bar chart with click navigation (v4.0) |
| `build_industry_comparison_chart` | `(all_data, selected_industries=None, use_ma=True) -> go.Figure` | Industry comparison overlay (v4.0) |
| `build_industry_heatmap` | `(summary_df, color_mode="ratio", size_mode="uniform") -> go.Figure` | Industry treemap grouped by sector (v4.2) |

**build_ratio_chart Internal Helpers (v2.2 decomposition):**

| Function | Description |
|----------|-------------|
| `_add_ratio_segments(fig, df)` | Add color-coded Ratio segments by trend state |
| `_add_moving_average(fig, df)` | Add 10MA line |
| `_add_peaks_and_troughs(fig, df)` | Add peak/trough markers on 10MA |
| `_add_threshold_lines(fig, df)` | Add Upper/Lower threshold lines |
| `_apply_chart_layout(fig, df, title)` | Apply layout settings (title, axes, height, etc.) |

**Column Name Mapping (v1 → v2):**

| v1 (from Google Sheets) | v2 (indicator_calculator output) |
|--------------------------|-------------------------------|
| Ratio | ratio |
| 10MA ratio | ma_10 |
| Trend Up ratio | trend_up |
| Trend Down ratio | trend_down |
| Upper ratio | upper |
| Lower ratio | lower |
| Slope | slope |
**build_ratio_chart Trace Structure (v2.1: signal markers removed, color segmentation):**

| # | Trace | Type | Color | Style |
|---|-------|------|-------|-------|
| 1~N | Ratio (segments) | Scatter line | Green `#00cc96` / Red `#ef553b` / Gray `#636efa` | Solid width=2, color-coded by trend state |
| N+1 | 10MA | Scatter line | `#ff7f0e` (orange) | Dashed width=1.5 |
| N+2 | Upper | Scatter line | `#d62728` (red) | Dotted width=1 |
| N+3 | Lower | Scatter line | `#2ca02c` (green) | Dotted width=1 |

> Ratio line is split into segments where the same trend state persists. Each segment's color represents the trend direction (up=green, down=red, insufficient data=gray). Legend shows only "Ratio (Up)" / "Ratio (Down)" rather than per-segment entries, with `showlegend=False` suppressing duplicate legend items.

**build_sector_comparison_chart Trace Structure (v2.3 revision):**

| # | Trace | Type | Color | Style |
|---|-------|------|-------|-------|
| 1~11 | Sector lines (ma_10 or ratio) | Scatter line | 11 colors from `SECTOR_PALETTE` | Solid width=2, legend sorted by latest value descending |
| 12 | Upper (0.37) | hline + legend trace | `#d62728` (red) | Dashed width=1 |
| 13 | Lower (0.097) | hline + legend trace | `#2ca02c` (green) | Dashed width=1 |

`SECTOR_PALETTE` (defined in chart_builder.py):

| Index | Color | Color Code |
|-------|-------|------------|
| 0 | Blue | `#1f77b4` |
| 1 | Orange | `#ff7f0e` |
| 2 | Green | `#2ca02c` |
| 3 | Red | `#d62728` |
| 4 | Purple | `#9467bd` |
| 5 | Brown | `#8c564b` |
| 6 | Pink | `#e377c2` |
| 7 | Gray | `#7f7f7f` |
| 8 | Olive | `#bcbd22` |
| 9 | Cyan | `#17becf` |
| 10 | Dark Orange | `#ff6600` |

> With `use_ma=True` (default), the `ma_10` column is plotted, reducing noise with smooth lines. With `use_ma=False`, the raw `ratio` is displayed. Each sector line has a `Sector Name XX%` annotation at its right end. Y-axis uses `tickformat=".0%"` for percentage display.

### 4.5 import_excel.py — Excel Import Tool (new)

**Purpose:** Import historical data from Google Sheets-exported Excel files into SQLite.

**CLI Interface:**

```bash
# Single file (reads all sheets)
python import_excel.py data/export.xlsx

# Specific sheets only
python import_excel.py data/export.xlsx --sheet all --sheet sec_technology

# Specify DB path
python import_excel.py data/export.xlsx --db data/uptrend.db

# Dry run (shows counts without opening or creating the target DB)
python import_excel.py data/export.xlsx --dry-run
```

**Processing Flow:**

```
1. Read all sheets from Excel file with openpyxl.load_workbook(read_only=True, data_only=True)
   → Get Dict[str, DataFrame]

2. For each sheet:
   a. Validate that sheet name is a valid worksheet value
   b. Extract Date, Count, Total columns
   c. Convert Date to YYYY-MM-DD format
   d. Skip missing/unparseable dates
   e. Validate Count and Total on every remaining row, including duplicates
   f. Retain the final accepted row for each normalized date

3. Write one batch per nonempty sheet with DBClient.upsert_bulk(df)
   → INSERT OR REPLACE overwrites existing keys
   → Dry-run never constructs DBClient and reports the same projected keys

4. Log processed and accepted source rows, skipped dates, distinct keys
   and overwritten duplicates. Return a dict of distinct key counts by sheet.
```

**Revision 2026-12-18 (#30).** Read original cell values directly with openpyxl and build object columns
to keep booleans distinct from integers and preserve numeric text. `src.excel_counts.validated_counts(count, total, sheet, row)`
returns exact native integers after validation. Signed decimal digit strings with
optional surrounding whitespace and an optional all-zero fractional part use
exact decimal parsing. A missing, non-finite, boolean, fractional, unsupported
or out-of-range value, or violation of `0 <= Count <= Total`, rejects the sheet
before its batch starts. Earlier completed sheets remain committed. See the
[operating procedure](operations/dry-run.md#excel-validation-and-counts).

**Expected Excel File Format:**

`.xlsx` file downloaded from Google Sheets. Each sheet contains the following columns:

| Column | Required | Description |
|--------|----------|-------------|
| Date | Yes | Excel calendar date/datetime or ISO / M/D/YYYY text (see §11.1) |
| Count | Yes | Uptrend stock count |
| Total | Yes | Total stock count |
| Other | No | Ignored (pre-calculated columns like Ratio, 10MA, etc.) |

---

## 5. Screen Design

Screen layout is unchanged from v1. Only the data source changes; UI remains the same.

### 5.0 Mobile Layout (v5.8)

On phones (viewport ≤ 640px / phone User-Agent), every page stacks vertically with these rules:

```
┌───────────────────────────┐
│ » (menu: Uptrend Ratio …) │
│ Page Title (1.6rem)       │
│ ┌──────────┐┌──────────┐  │  metric cards: 2 per row
│ │ Ratio    ││ 10MA     │  │
│ └──────────┘└──────────┘  │
│ Date Range [..........]   │
│ ┌───────────────────────┐ │  chart: near full width,
│ │ [Chart, 380–560px]    │ │  drag scrolls the page,
│ │ legend ─ ─ ─ (below)  │ │  tap shows hover
│ └───────────────────────┘ │
│ [Table: compact columns]  │
└───────────────────────────┘
```

### 5.1 Main Page (views/0_Uptrend_Ratio.py, menu label "Uptrend Ratio")

Since v5.8 the Date Range input is in the main area below "Last updated" (not in the sidebar).

```
┌─────────────────────────────────────────────────────────────┐
│ Sidebar                │ US Market Uptrend Stock Ratio       │
│ ┌───────────────────┐  │                                     │
│ │ [Settings]        │  │ ┌──────┐┌──────┐┌──────┐┌────────┐│
│ │                   │  │ │Ratio ││ 10MA ││Trend ││ Status ││
│ │ [Refresh Data]    │  │ │29.0% ││28.8% ││ Up   ││ Normal ││
│ │                   │  │ └──────┘└──────┘└──────┘└────────┘│
│ │                   │  │ Last updated: 2024-01-08            │
│ │                   │  │ Date Range [2023-08-11 – 2024-01-08]│
│ │                   │  │                                     │
│ │                   │  │ Full Market Ratio                   │
│ │                   │  │ ┌─────────────────────────────────┐ │
│ └───────────────────┘  │ │ [S&P 500 (SPY), log]  top 35%   │ │
│                        │ │ [Ratio Chart]  shared time axis │ │
│                        │ └─────────────────────────────────┘ │
│                        │                                     │
│                        │ Sector Summary                      │
│                        │ ┌───────────────────┐┌────────────┐│
│                        │ │ [Horizontal Bar]  ││ [Table]    ││
│                        │ │  Chart            ││ Sector ... ││
│                        │ │ (clickable→Detail)││(click→Detail)│
│                        │ └───────────────────┘└────────────┘│
│                        │                                     │
│                        │ ─────────────────────────────────── │
│                        │ Data Download                       │
│                        │ ┌────────────────┐┌────────────────┐│
│                        │ │ Download Ratio ││ Download       ││
│                        │ │ Time Series    ││ Sector Summary ││
│                        │ └────────────────┘└────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### 5.2 Sector Detail Page (views/1_Sector_Detail.py)

**Detail navigation revision history:**

| Date | Change |
|------|--------|
| 2026-11-14 | Issue #12: resolve drilldown intent before canonical detail selectors; preserve manual choices on ordinary reruns; consume only applied valid targets; warn explicitly for invalid targets. No data changes. |

`selected_sector` remains the overview chart/table intent payload. The destination validates it against `SECTORS`, assigns the canonical key to page-specific `sector_detail_sector`, then constructs `Select Sector` with `format_func=get_sector_display_name`. Only an applied target is removed. A valid target without data is selected and named by the existing no-data warning. Invalid payloads are discarded with a warning and do not replace a valid manual choice; stale widget values recover before construction.

```
┌─────────────────────────────────────────────────────────────┐
│ Sector Detail                                               │
│                                                             │
│ Select Sector: [Technology ▼]                               │
│                                                             │
│ ┌──────┐┌──────┐┌──────┐┌──────┐┌────────┐                │
│ │Ratio ││ 10MA ││Trend ││Slope ││ Status │                │
│ └──────┘└──────┘└──────┘└──────┘└────────┘                │
│                                                             │
│ Date Range: [start] ~ [end]                                 │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │    [Ratio Chart — green/red/gray trend colors]          │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ─────────────────────────────────────────────────────────── │
│ Industries in {Sector}                              (v4.0)  │
│ ┌─────────────────────┐ ┌───────────────────────────────┐  │
│ │ [Horizontal Bar     │ │ [Table: Industry, Ratio,      │  │
│ │  Chart]             │ │  10MA, Trend, Slope, Status]  │  │
│ │ (click→Ind Detail)  │ │ (click row→Industry Detail)   │  │
│ └─────────────────────┘ └───────────────────────────────┘  │
│                                                             │
│ ─────────────────────────────────────────────────────────── │
│ Data Download                                               │
│ ┌────────────────────────┐┌─────────────────────────────┐  │
│ │ Download {Sector}      ││ Download {Sector}            │  │
│ │ Time Series            ││ Industry Summary             │  │
│ └────────────────────────┘└─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 5.3 Sector Comparison Page (views/2_Sector_Comparison.py)

Issue #13: the date selector uses union bounds across all selected series. Below it, an observed-coverage table lists each series with row count and first/last observed date; unavailable series and absent common dates are explicit. Empty or incomplete ranges pause chart rendering. See the shared filter contract below.


```
┌─────────────────────────────────────────────────────────────┐
│ Sector Comparison                                           │
│                                                             │
│ Select Sectors: [x] Basic Materials  [x] Technology  ...    │
│                                                             │
│ Date Range: [start] ~ [end]                                 │
│                                                             │
│ Display Mode: (●) Smoothed (10MA)  ( ) Raw Ratio            │
│                                                             │
│ ┌─────────────────────────────────────────────────────┬───┐ │
│ │                                          Upper 37%  │   │ │
│ │    [Multi-line Overlay Chart]            ─ ─ ─ ─ ─  │ L │ │
│ │    - 11-color custom palette                        │ e │ │
│ │    - MA10 or Raw Ratio toggle                       │ g │ │
│ │    - Y-axis: 0% ~ 60%                 Lower 10%    │ e │ │
│ │                                          ─ ─ ─ ─ ─  │ n │ │
│ │                              Tech 42% ←(latest val) │ d │ │
│ │                          Financial 38%              │   │ │
│ └─────────────────────────────────────────────────────┴───┘ │
└─────────────────────────────────────────────────────────────┘
```

v2.3 revision: Display mode radio buttons, 10MA/Raw toggle, threshold dashed lines, latest value annotations, Y-axis % format, legend sorting (latest value descending).

### 5.4 Industry Detail Page (views/3_Industry_Detail.py, v4.0)

Issue #12: the destination inspects `selected_industry` **before either selector exists**. A valid configured target sets `industry_detail_sector_filter` to its configured parent (or `None` for All Sectors if no parent exists) and `industry_detail_industry` to the canonical industry key. Both widgets use canonical option values with display-name formatting. `None` is the explicit All Sectors value. The pending target is consumed only after industry and parent context have applied. Thus a previous Healthcare filter cannot hide Semiconductors or consume its intent while displaying Biotechnology.

Without a target, valid manual filter/industry state persists; changing to a filter excluding the prior industry selects the first industry in display-name sort order. Invalid pending targets warn and are discarded while keeping valid manual state. Configured targets without data remain selected and produce a warning naming that exact target. Caption, metrics, chart and download all use the same canonical selection. Overview, Sector Detail and Heatmap producers retain their existing intent keys; no speculative source-event changes are required.

`tests/test_detail_navigation.py` uses real registered page navigation and synthetic loaders. It covers pending intents over existing widgets, repeated cross-sector and same-target requests, manual filters/All Sectors, invalid/stale state, missing/empty data, and overview/sector/heatmap chart/table routes to previously visited pages. Event-only source simulation is used where AppTest cannot send Plotly/dataframe selections; destination selectors remain real. See [the navigation operating note](operations/detail-navigation.md).

```
┌─────────────────────────────────────────────────────────────┐
│ Industry Detail                                             │
│                                                             │
│ Filter by Sector: [All Sectors ▼]                           │
│ Select Industry: [Semiconductors ▼]                         │
│ Parent Sector: Technology                                   │
│                                                             │
│ ┌──────┐┌──────┐┌──────┐┌──────┐┌────────┐                │
│ │Ratio ││ 10MA ││Trend ││Slope ││ Status │                │
│ └──────┘└──────┘└──────┘└──────┘└────────┘                │
│                                                             │
│ Date Range: [start] ~ [end]                                 │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │    [Ratio Chart — green/red/gray trend colors]          │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ─────────────────────────────────────────────────────────── │
│ Stocks in this Industry                          (v5.9)     │
│ 4 of 9 stocks in uptrend · as of 2026-11-20                 │
│ ┌──────┬──────────┬───────┬────────┬──────┬──────┬───────┐ │
│ │Ticker│ Company  │Uptrend│Mkt Cap │Change│PerfWk│PerfYTD│ │
│ │COST  │ Costco…  │  ☑    │488,395 │+0.76%│-0.37%│+27.81%│ │
│ │WMT   │ Walmart… │  ☐    │1,015,…│+1.52%│-0.11%│+14.85%│ │
│ └──────┴──────────┴───────┴────────┴──────┴──────┴───────┘ │
│                                                             │
│ ─────────────────────────────────────────────────────────── │
│ Data Download                                               │
│ ┌───────────────────────────────────┐                       │
│ │ Download {Industry} Time Series   │                       │
│ └───────────────────────────────────┘                       │
└─────────────────────────────────────────────────────────────┘
```

### 5.5 Industry Comparison Page (views/4_Industry_Comparison.py, v4.0)

Issue #13: the date selector uses union bounds across all selected series. Below it, an observed-coverage table lists each series with row count and first/last observed date; unavailable series and absent common dates are explicit. Empty or incomplete ranges pause chart rendering. See the shared filter contract below.


```
┌─────────────────────────────────────────────────────────────┐
│ Industry Comparison                                         │
│                                                             │
│ Compare Mode: (●) Within Sector  ( ) Cross-Sector           │
│                                                             │
│ [Within Sector mode:]                                       │
│ Select Sector: [Technology ▼]                               │
│ Select Industries: [x] Semiconductors [x] Software App ...  │
│                                                             │
│ [Cross-Sector mode:]                                        │
│ Select Industries (max 15): [ ] Tech / Semiconductors ...   │
│                                                             │
│ Date Range: [start] ~ [end]                                 │
│ Display Mode: (●) Smoothed (10MA)  ( ) Raw Ratio            │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │    [Multi-line Industry Comparison Chart]                │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### 5.6 Industry Heatmap Page (views/5_Industry_Heatmap.py, v4.2)

```
┌─────────────────────────────────────────────────────────────┐
│ Industry Heatmap                                             │
│                                                             │
│ Color Mode: (●) Ratio  ( ) Trend Status     [horizontal]    │
│ Size Mode:  (●) Uniform  ( ) Stock Count    [horizontal]    │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │  [Treemap: 149 cells grouped by 11 sectors]             │ │
│ │  Sector→Industry hierarchy, RdYlGn colorscale           │ │
│ │  Display only (no click navigation)                     │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ─────────────────────────────────────────────────────────── │
│ Industry Summary                                            │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Sector | Industry | Ratio | 10MA | Trend | Slope | Stat │ │
│ │ (sorted by Sector, then Industry)                       │ │
│ │ (row click → Industry Detail page)                      │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. Non-Functional Requirements

### 6.1 Performance

| Item | v1 (Google Sheets) | v2 (SQLite) |
|------|-------------------|-------------|
| Initial load | 20–30 sec | < 1 sec (local DB) |
| Cache TTL | 1 hour | 1 hour (same) |
| Cache hit | Near-instant | Near-instant |
| API rate limit | 1 sec/worksheet | Not needed |
| Derived indicator calc | Not needed (sheet formulas) | ~few ms (even for 35,000 rows) |

### 6.2 Reliability

| Item | Specification |
|------|---------------|
| DB file corruption protection | Consider SQLite WAL mode (improved concurrent reads) |
| No data available | Display with `st.error` / `st.warning` |
| Idempotency via UPSERT | Re-inserting the same (date, worksheet) overwrites |

### 6.3 Deployment

| Environment | DB Path | Configuration |
|-------------|---------|---------------|
| Local | `data/uptrend.db` | `DB_PATH` configurable via `.env` |
| Streamlit Cloud | `/mount/data/uptrend.db` etc. | Persistent storage requires consideration |

> **Note:** Streamlit Cloud has a volatile file system, so persisting the SQLite file requires additional measures (include DB in git, external storage integration, etc.). Local operation is the primary use case.

### 6.4 UI Theme (unchanged from v1)

| Property | Value |
|----------|-------|
| primaryColor | `#1f77b4` |
| backgroundColor | `#0e1117` |
| secondaryBackgroundColor | `#262730` |
| textColor | `#fafafa` |
| font | sans serif |
| Chart template | `plotly_dark` |

---

## 7. File Structure

```
uptrend-dashboard/
├── .github/
│   └── workflows/
│       ├── collect-data.yml           # Daily data collection (cron)
│       ├── publish-explainer.yml      # Daily explainer pages → gh-pages (v6.0)
│       └── test.yml                   # CI: pytest on push/PR (v3.2)
├── .streamlit/
│   └── config.toml                    # Streamlit theme settings
├── data/
│   ├── uptrend.db                     # SQLite DB
│   ├── uptrend_ratio_timeseries.csv   # All worksheets timeseries (v3.5, auto-generated)
│   ├── sector_summary.csv            # Sector summary snapshot (v3.5, auto-generated)
│   └── industry_summary.csv          # Industry summary snapshot (v4.0, auto-generated)
├── docs/
│   └── design.md                      # This design document
├── src/
│   ├── __init__.py
│   ├── constants.py                   # Constants (new in v2.2)
│   ├── db_client.py                   # SQLite read/write (formerly sheets_client.py)
│   ├── indicator_calculator.py        # Derived indicator calculation (new)
│   ├── data_processor.py             # Status aggregation
│   ├── chart_builder.py              # Plotly chart generation
│   ├── mobile_ui.py                  # Mobile CSS, phone chart layout, show_chart (v5.8)
│   ├── navigation.py                 # Sidebar page definitions for st.navigation (v5.8)
│   ├── about_page.py                 # About Uptrend Ratio page HTML and live example (v6.6)
│   └── data_collector.py             # Finviz data collection (Phase 3)
├── tests/
│   ├── __init__.py
│   ├── conftest.py                    # Shared test fixtures
│   ├── test_db_client.py             # db_client tests
│   ├── test_indicator_calculator.py  # Derived indicator calculation tests
│   ├── test_data_processor.py        # data_processor tests
│   ├── test_export_csv.py            # export_csv tests (v3.5)
│   ├── test_chart_builder.py         # chart_builder tests
│   ├── test_mobile_ui.py             # mobile_ui tests (v5.8)
│   ├── test_navigation.py            # navigation tests (v5.8)
│   ├── test_constituents.py          # industry stock list tests (v5.9)
│   ├── test_integration.py          # Integration tests (new in v2.2)
│   └── test_data_collector.py        # data_collector tests (Phase 3)
├── views/
│   ├── 0_Uptrend_Ratio.py            # Main page, menu "Uptrend Ratio" (moved from app.py in v5.8)
│   ├── 1_Sector_Detail.py            # Sector detail page (+ industry drilldown v4.0)
│   ├── 2_Sector_Comparison.py        # Sector comparison page
│   ├── 3_Industry_Detail.py          # Industry detail page (v4.0)
│   ├── 4_Industry_Comparison.py      # Industry comparison page (v4.0)
│   ├── 5_Industry_Heatmap.py        # Industry treemap heatmap page (v4.2)
│   ├── 6_Dispersion_Monitor.py      # Sector dispersion monitor (v5.0)
│   └── 7_About_Uptrend_Ratio.py     # Plain-language explainer of the ratio (v6.6)
├── app.py                            # Entrypoint: st.navigation router (v5.8)
├── import_excel.py                   # Excel import CLI tool (Phase 1)
├── collect.py                        # Finviz data collection CLI tool (Phase 3)
├── export_csv.py                     # CSV export CLI tool (v3.5)
├── requirements.txt
├── .env.sample
├── .gitignore
└── README.md
```

### v1 → v2 File Change Summary

| Change Type | File | Description |
|-------------|------|-------------|
| Deleted | `src/sheets_client.py` | Removed Google Sheets dependency |
| New | `src/db_client.py` | SQLite data access |
| New | `src/indicator_calculator.py` | Derived indicator calculation logic |
| New | `import_excel.py` | Excel → SQLite import tool (Phase 1) |
| New | `src/data_collector.py` | Finviz data collection → SQLite write (Phase 3) |
| New | `collect.py` | Finviz data collection CLI entry point (Phase 3) |
| New | `tests/test_data_collector.py` | data_collector tests (Phase 3) |
| New | `data/` directory | SQLite DB storage location |
| Modified | `src/data_processor.py` | Removed type conversion logic, updated column names |
| Modified | `src/chart_builder.py` | Updated column names to v2 |
| Modified | `app.py`, `views/*.py` | Changed data source to db_client |
| Deleted | `tests/test_sheets_client.py` | Removed with sheets_client |
| New | `tests/test_db_client.py` | db_client tests |
| New | `tests/test_indicator_calculator.py` | Derived indicator calculation tests |
| Modified | `tests/conftest.py` | Updated fixtures to v2 column names |
| New | `src/constants.py` | Centralized constants (v2.2) |
| New | `tests/test_integration.py` | Integration tests (v2.2) |

---

## 8. Dependencies

| Package | Version | Purpose | v1→v2 |
|---------|---------|---------|-------|
| streamlit | >= 1.56.0 | Web framework (`on_select` >=1.35; `st.navigation`, `st.context`, `width="stretch"` since v5.8; `st.iframe` needs 1.56) | Retained |
| plotly | >= 5.18.0 | Interactive charts | Retained |
| pandas | >= 2.0.0 | Data manipulation | Retained |
| openpyxl | >= 3.1.0 | Excel file reading | **New** |
| requests | >= 2.31.0 | Finviz API HTTP requests (Phase 3) | **New** |
| python-dateutil | >= 2.8.0 | Accurate year arithmetic via `relativedelta` (v4.3) | **New** |
| python-dotenv | >= 1.0.0 | Environment variable loading | Retained |
| anthropic | == 2.12.0 | Claude API for daily explainer pages (Messages API only since v6.1); `requirements-explainer.txt` only, not installed by the Streamlit app (v6.0) | **New** |
| pytest | >= 8.0.0 | Test framework | Retained |
| pytest-mock | >= 3.12.0 | Mock library | Retained |
| ~~gspread~~ | — | — | **Removed** |
| ~~oauth2client~~ | — | — | **Removed** |

> `sqlite3` is not listed as a dependency since it is part of the Python standard library.

---

## 9. Test Design

### 9.1 Test Strategy

Implemented with TDD. Tests are written first, and implementation is written to pass the tests.

### 9.2 Test List

**test_db_client.py:**

| Test | Description |
|------|-------------|
| test_init_creates_table | Automatic table creation |
| test_upsert_inserts_new_row | Insert new row |
| test_upsert_replaces_existing | Overwrite with same key |
| test_upsert_bulk | DataFrame bulk insert |
| test_fetch_raw_data | Fetch single category |
| test_fetch_raw_data_empty | Category with no data |
| test_fetch_all_raw_data | Fetch all categories at once |
| test_get_worksheets | List of registered categories |
| test_get_date_range | Get date range |
| test_context_manager_closes_connection | Context manager closes connection |
| test_context_manager_commits_on_success | Commit on success |
| test_context_manager_rollbacks_on_error | Rollback on exception |
| test_bulk_upsert_executemany | Bulk insert via executemany |
| test_bulk_upsert_atomicity | Transaction atomicity (rollback on invalid row) |
| test_upsert_rejects_invalid_worksheet | Reject invalid worksheet |
| test_upsert_accepts_valid_worksheet | Accept valid worksheet |
| test_bulk_upsert_rejects_invalid_worksheet | Reject invalid worksheet in bulk insert |
| test_upsert_rejects_negative_count | Negative count → ValueError (v3.2) |
| test_upsert_rejects_count_exceeding_total | count > total → ValueError (v3.2) |
| test_bulk_upsert_rejects_non_integer_values | Non-integer float → ValueError (v3.2) |
| test_upsert_rejects_bool_value | bool → ValueError (v3.2) |
| test_upsert_accepts_float_whole_number | 150.0 coerced to int 150 (v3.2) |
| test_bulk_upsert_rejects_missing_columns | Missing required columns → ValueError (v3.2) |
| test_bulk_upsert_rejects_negative_values | Negative values in bulk → ValueError (v3.2) |
| test_bulk_upsert_rejects_count_exceeding_total | count > total in bulk → ValueError (v3.2) |
| test_upsert_accepts_industry_worksheet | `ind_semiconductors` accepted (v4.0) |
| test_bulk_upsert_accepts_industry_worksheets | Bulk insert with `ind_*` (v4.0) |
| test_fetch_all_raw_data_with_worksheets_filter | Worksheets subset filter (v4.0) |
| test_fetch_all_raw_data_none_returns_all | worksheets=None returns all (v4.0) |
| test_load_sector_data | Loads 12 sector worksheets (v4.0) |
| test_load_industry_data_all | Loads all industries (v4.0) |
| test_load_industry_data_sector_filter | Loads industries for specific sector (v4.0) |

**test_indicator_calculator.py:**

| Test | Description |
|------|-------------|
| test_ratio_values | count/total calculation (via public API) |
| test_ratio_zero_total | Division by zero handling when total=0 |
| test_ma_10_leading_nans | Leading NaN in 10MA |
| test_ma_10_value | 10MA calculation value |
| test_ma_insufficient_data | Data with fewer than 10 rows (NaN period) |
| test_slope_is_ma_diff | Slope is MA diff |
| test_trend_up_matches_positive_slope | slope > 0 → value in trend_up |
| test_trend_down_matches_nonpositive_slope | slope <= 0 → value in trend_down |
| test_calculate_indicators_full | Full indicator integration test |
| test_custom_config | Parameter change via IndicatorConfig |
| test_peaks_detected_in_sine_wave | Peak detection on sine wave data |
| test_troughs_detected_in_sine_wave | Trough detection on sine wave data |
| test_peaks_troughs_boolean_columns | is_peak/is_trough boolean columns |
| test_strict_config_fewer_detections | Fewer detections with strict settings |
| test_calculate_indicators_empty_df | Empty DataFrame handling |
| test_ratio_with_nan_count | NaN count fillna(0) handling |
| test_ratio_with_nan_total | NaN total fillna(0) handling |
| test_short_blip_absorbed | Short regime run absorbed (v5.3) |
| test_confirmation_only_on_min_days | Transition emitted on min_days-th day (v5.3) |
| test_two_day_candidate_not_confirmed_then_revert | 2-day candidate reverts without confirming (v5.3) |
| test_blip_then_revert_to_previous | Candidate returns to confirmed regime (v5.3) |
| test_retransition_to_previously_seen_regime | Same regime re-confirmed later (v5.3) |
| test_initial_baseline_is_first_observation | First observation is the baseline (v5.3) |
| test_missing_observation_resets_candidate | NaN resets candidate run (v5.3) |
| test_min_days_le_one_passthrough | min_days<=1 passthrough (v5.3) |
| test_empty_series_passthrough | Empty series passthrough (v5.3) |
| test_all_nan_passthrough | All-NaN series passthrough (v5.3) |
| test_prefix_invariance | Deterministic prefix-invariance (v5.3) |
| test_prefix_invariance_randomized | Randomized prefix-invariance (v5.3) |
| test_prefix_invariance_with_nan_randomized | Randomized prefix-invariance incl. NaN (v5.3) |
| test_leading_nan_then_baseline | Leading NaN then baseline (v5.3) |
| test_regime_prefix_invariant_across_truncation | calculate_sector_dispersion regime prefix-invariance (v5.3) |
| test_no_event_on_blip_start | Short blip yields no forward-stat event (v5.3) |
| test_event_date_is_confirmation_date | Forward-stat event date = confirmation date (v5.3) |
| test_trailing_all_nan_rows_retain_diagnostic_coverage | Trailing all-NaN dates retain zero coverage and missing metrics (v5.6) |
| test_partial_row_before_trailing_gap_is_retained_as_invalid | Partial dates before a trailing gap remain diagnostic, without metrics (v5.6) |
| test_absent_date_is_not_an_observation | A date with no row does not reset a candidate run (v5.3) |

**test_data_processor.py:**

| Test | Description |
|------|-------------|
| test_get_current_status_uptrend | Status during uptrend |
| test_get_current_status_downtrend | Status during downtrend |
| test_get_current_status_overbought | Overbought determination |
| test_get_current_status_oversold | Oversold determination |
| test_build_sector_summary | Sector summary generation |
| test_build_sector_summary_excludes_all | Excludes "all" |
| test_sector_display_name | Category name conversion |
| test_get_current_status_empty_df | Default value return for empty DataFrame |
| test_build_sector_summary_empty | Empty DF with columns for empty data |
| test_filter_by_date_range | Date range filter |
| test_prepare_timeseries_csv_columns | Output columns: date, count, total, ratio, ma_10, slope, trend (v3.4) |
| test_prepare_timeseries_csv_trend_column | slope > 0 → "up", <= 0 → "down" (v3.4) |
| test_prepare_timeseries_csv_excludes_chart_columns | Excludes trend_up/trend_down/upper/lower/is_peak/is_trough (v3.4) |
| test_columns | Output columns: worksheet, date, count, total, ratio, ma_10, slope, trend (v3.5) |
| test_includes_all_worksheets | All 12 worksheets from input dict appear in output (v3.5) |
| test_sorted_by_worksheet | "all" first, then sec_* alphabetical (v3.5) |
| test_row_count | Total rows = sum of rows in each worksheet (v3.5) |
| test_empty_data | Empty dict → 0-row DataFrame with correct columns (v3.5) |
| test_skips_empty_dataframes | Empty DataFrame worksheets are skipped (v3.5) |
| test_date_format | date column is YYYY-MM-DD string (v3.5) |
| test_get_industry_display_name | Industry key → display name (v4.0) |
| test_get_industry_display_name_unknown | Unknown key fallback (v4.0) |
| test_build_industry_summary | Industry summary generation (v4.0) |
| test_build_industry_summary_sector_filter | Filter by sector_key (v4.0) |
| test_build_industry_summary_no_filter | All industries when sector_key=None (v4.0) |
| test_build_industry_summary_empty | Empty data handling (v4.0) |
| test_get_sector_for_industry | Industry → sector lookup (v4.0) |
| test_get_sector_for_industry_unknown | Unknown key → None (v4.0) |
| test_build_sector_summary_excludes_industries | ind_* excluded from sector summary (v4.0) |
| test_style_status_row_overbought | Overbought row styling (v4.0) |
| test_style_status_row_normal_up | Normal/Up row styling (v4.0) |
| test_build_industry_summary_with_sector_columns | Output columns include Sector, Total (v4.2) |
| test_build_industry_summary_with_sector_sector_values | Sector matches parent sector display name (v4.2) |
| test_build_industry_summary_with_sector_all_industries | All ind_* keys in output (v4.2) |
| test_build_industry_summary_with_sector_empty | Empty data → correct columns (v4.2) |
| test_build_industry_summary_with_sector_total_values | Total = latest total, 0 → 1 (v4.2) |
| test_data_less_than_2_years | Data < 2 years → returns min_date (v4.3) |
| test_data_exactly_2_years | Data exactly 2 years → returns min_date (v4.3) |
| test_data_more_than_2_years | Data > 2 years → returns max_date - 2 years (v4.3) |
| test_leap_year | Leap year handling: 2028-02-29 - 2y = 2026-02-28 (v4.3) |
| test_same_date | min == max → returns that date (v4.3) |

**test_export_csv.py (v3.5, extended v4.0):**

| Test | Description |
|------|-------------|
| test_creates_timeseries_file | CSV timeseries file is created (v3.5) |
| test_creates_summary_file | CSV summary file is created (v3.5) |
| test_timeseries_has_worksheet_column | Generated CSV has worksheet column (v3.5) |
| test_summary_excludes_key_column | Generated CSV excludes _key column (v3.5) |
| test_returns_results | Return value has timeseries/summary with path and rows (v3.5) |
| test_empty_db | Empty DB returns empty dict (v3.5) |
| test_cli_db_not_found | Non-existent DB → exit code 1 (v3.5) |
| test_creates_industry_summary_file | Industry summary CSV is created (v4.0) |
| test_industry_summary_excludes_key_column | Industry summary excludes _key column (v4.0) |
| test_cli_output_dir_not_found | Non-existent output dir → exit code 1 (v3.5) |

**test_chart_builder.py (continued from v1, extended v4.0):**

| Test | Description |
|------|-------------|
| test_ratio_chart_returns_figure | Verify Figure type |
| test_ratio_chart_title | Title setting |
| test_ratio_chart_traces | Trace structure |
| test_ratio_chart_color_segments | Trend color segments (green/red/gray) |
| test_sector_summary_chart | Summary chart |
| test_sector_summary_chart_customdata | Bar trace has customdata with sector keys (v3.3) |
| test_sector_comparison_chart | Comparison chart (11 sectors + 2 thresholds = 13 traces) |
| test_sector_comparison_selected | Filtered comparison (selected sectors + 2 thresholds) |
| test_sector_comparison_uses_ma_by_default | Default 10MA display |
| test_sector_comparison_raw_ratio_mode | Raw Ratio mode toggle |
| test_sector_comparison_has_threshold_traces | Upper/Lower threshold legend display |
| test_sector_comparison_y_axis_percent | Y-axis percentage format |
| test_sector_comparison_annotations | Latest value annotations (one per sector) |
| test_sector_comparison_legend_sorted_by_latest_value | Legend sorted by latest value descending |
| test_sector_comparison_custom_colors | Custom palette usage verification |
| test_industry_summary_chart | Industry summary chart returns go.Figure (v4.0) |
| test_industry_summary_chart_customdata | customdata has ind_* keys (v4.0) |
| test_industry_summary_chart_dynamic_height | Dynamic height based on bar count (v4.0) |
| test_industry_summary_chart_title_with_sector | Title includes sector name (v4.0) |
| test_industry_summary_chart_title_without_sector | Title without sector name (v4.0) |
| test_industry_comparison_chart | Industry comparison trace count (v4.0) |
| test_industry_comparison_selected | Selection filter (v4.0) |
| test_industry_comparison_palette | Industry palette used (v4.0) |
| test_industry_comparison_title | Chart title (v4.0) |
| test_sector_comparison_excludes_industries | ind_* excluded from sector comparison (v4.0) |
| test_industry_heatmap_returns_figure | Returns go.Figure (v4.2) |
| test_industry_heatmap_has_treemap_trace | Contains go.Treemap trace (v4.2) |
| test_industry_heatmap_sector_parents | Sector display names in labels (v4.2) |
| test_industry_heatmap_color_ratio_mode | RdYlGn colorscale in ratio mode (v4.2) |
| test_industry_heatmap_color_status_mode | Categorical STATUS_COLORS in status mode (v4.2) |
| test_industry_heatmap_uniform_size | All values = 1 in uniform mode (v4.2) |
| test_industry_heatmap_customdata | customdata contains _key (v4.2) |
| test_industry_heatmap_empty_data | Empty data no error (v4.2) |

**test_import_excel.py (extended v4.0):**

| Test | Description |
|------|-------------|
| test_import_single_sheet | Import a single specified sheet |
| test_import_all_sheets | Import all valid sheets |
| test_skip_unknown_sheet | Skip sheets with unrecognized names |
| test_skip_empty_date_rows | Skip rows where Date is empty |
| test_date_format_conversion | Dates stored as YYYY-MM-DD |
| test_dry_run | Dry run does not write to DB |
| test_invalid_count_total_rejects_whole_sheet | Fail before writing on an invalid count |
| tests/test_excel_counts.py | Real workbooks, integer limits, diagnostics, sheet rollback boundary and preview/duplicate counts |
| test_import_industry_sheet | ind_semiconductors sheet accepted (v4.0) |

**test_integration.py (new in v2.2):**

| Test | Description |
|------|-------------|
| test_full_pipeline | End-to-end: Excel → DB → calculation → status → chart |
| test_multi_sector_pipeline | Multiple sectors → DB → calculation → summary → summary chart |
| test_empty_db_pipeline | Graceful handling of full pipeline with empty DB |

**test_constituents.py (v5.9):**

| Test | Description |
|------|-------------|
| test_constituent_collector.py (21) | `industry_key_for` mapping; details/uptrend URLs (filters, `c`, `type=stocks`); snapshot grouping, percent parsing, ticker `NA`, empty industries, fund industries skipped, unknown industries ignored; collector writes all stock industries with exactly 2 requests, clears empty industries, rejects uptrend ⊄ details and invalid bodies without writing; safe wrapper never raises |
| TestConstituentStorage (9) | Round trip; replace drops previous snapshot; other industries untouched; empty clears; NaN → NULL; empty fetch keeps columns; rejects sector worksheet, bad date, missing columns |
| TestBuildIndustryHeatmapStocks (8), test_kpi_cards.py (12) | Stock nodes under industries, market-cap sizing within the industry, uniform industries, Finviz URL in customdata with plain ticker text, uptrend outline, change colors, maxdepth; KPI tones, no emoji, HTML escaping, responsive grid |
| TestPrepareConstituentsTable (13) | Sort order; Ticker holds the Finviz weekly chart URL; `finviz_chart_url`; `TICKER_LINK_PATTERN` recovers AAPL / BRK-B / NA / BF.B; display columns; empty input; summary counts/date; empty summary; row styling for uptrend ticker and signed returns |

Also: `test_data_loader.py` `test_load_constituents` / `test_load_constituents_empty`; `test_mobile_ui.py` `test_custom_keep_set_for_constituent_table`. `test_validate_counts_negative` / `test_validate_counts_count_exceeds_total` now call `_validate_counts()` directly, since counts come from `len()` of the fetched frames.

**test_data_collector.py (Phase 3 + v3.1 code review fixes + v3.2 secret masking + v5.5 response contract):**

| Test | Description |
|------|-------------|
| test_mask_secrets_hides_auth_query_value | auth= param masked in URL (v3.2) |
| test_mask_secrets_empty_string | Empty string passthrough (v3.2) |
| test_mask_secrets_none | None passthrough (v3.2) |
| test_mask_secrets_no_auth | String without auth unchanged (v3.2) |
| test_build_uptrend_url | Uptrend screener URL construction |
| test_build_uptrend_url_with_sector | URL construction with sector filter |
| test_build_total_url | Total screener URL construction |
| test_fetch_stock_count_success | Stock count from successful response |
| test_fetch_stock_count_retry | Retry logic |
| test_fetch_stock_count_zero | Zero-count response |
| test_make_request_empty_csv_body_rejected | 200 + empty body → InvalidFinvizResponse (v3.1, changed in v5.5) |
| TestFinvizResponseContract | `InvalidFinvizResponse` is a ValueError. Invalid: plain error text, HTML/BOM markup, markup with a Ticker header, empty/whitespace, non-UTF-8, strict-quoting failure, extra/short/whitespace-only rows, two Ticker columns, missing Ticker, blank/whitespace/control-char tickers, duplicate tickers. Valid: header-only (0 rows, with or without trailing newline), quoted header, BOM before `No.` and before `Ticker`, header names stripped, `NA`/`NULL`/`None`/`BRK-B` tickers kept as strings, CRLF, leading and interior empty lines, quoted comma/quote/newline, other duplicate columns. `_make_request` applies the contract; an invalid body is not retried (1 GET, no sleep); no message echoes body text or key for any violation path (v5.5) |
| TestInvalidResponseCollection | Issue body for `all` writes nothing; invalid total (second) response writes nothing and names `total`; invalid uptrend response names `uptrend`; one invalid industry fails only that worksheet; key and body text absent from exception, traceback and unfiltered log records for markup, duplicate-ticker and ragged-row bodies (v5.5) |
| test_cli_invalid_sector_body_exits_2 | Invalid body for `sec_technology` under `--scope all` → exit 2, other sectors persisted (v5.5) |
| test_make_request_retries_on_500 | Retry on 5xx error (v3.1) |
| test_make_request_jitter_applied | Jitter included in retry delay (v3.1) |
| test_session_closed | close() calls Session.close() (v3.1) |
| test_collect_worksheet | Single category fetch → DB write |
| test_collect_all | All 12 categories bulk fetch |
| test_collect_skip_zero_total | Skip UPSERT when total=0 |
| test_validate_counts_negative | Negative value → ValueError (v3.1) |
| test_validate_counts_count_exceeds_total | count > total → ValueError (v3.1) |
| test_collect_worksheet_dry_run | dry_run=True skips DB write (v3.1) |
| test_collect_all_dry_run | collect_all dry_run=True (v3.1) |
| test_cli_exit_code_complete_failure | All failures → exit 1 (v3.1) |
| test_cli_exit_code_partial_failure | Partial failure → exit 2 (v3.1) |
| test_cli_worksheet_error_exit_code | --worksheet failure → exit 1 (v3.1) |
| test_cli_invalid_date_format | Invalid date → exit 1 (v3.1) |
| test_collect_worksheet_industry | ind_semiconductors collection (v4.0) |
| test_collect_all_scope_sectors | scope=SECTORS collects 12 worksheets (v4.0) |
| test_collect_all_scope_industries | scope=INDUSTRIES collects 149 worksheets (v4.0) |
| test_collect_all_returns_collect_result | Return type is CollectResult (v4.0) |
| test_collect_result_sector_industry_split | Sector/industry property split (v4.0) |
| test_build_url_with_industry | ind_semiconductors in URL (v4.0) |
| test_cli_scope_argument | --scope sectors passes CollectScope.SECTORS (v4.0) |
| test_cli_scope_worksheet_simultaneous_error | --worksheet + --scope (any value) → exit 1 (v4.0) |
| test_cli_scope_all_sector_partial_fail_exit2 | Sector partial fail → exit 2 (v4.0) |
| test_cli_scope_all_industry_partial_fail_exit0 | Industry fail + sectors OK → exit 0 (v4.0) |
| test_cli_scope_all_industry_all_fail_exit2 | All sectors OK + all industries failed → exit 2 (v4.0) |
| test_redact_literal_secret | redact() masks explicit secret (v5.1) |
| test_redact_auth_token | redact() masks auth= query value (v5.1) |
| test_redact_keeps_plain_text | redact() leaves secret-free text unchanged (v5.1) |
| test_redact_type_safe_for_non_string | redact() returns non-str input unchanged (v5.1) |
| test_filter_scrubs_msg_and_args_tuple | RedactingFilter scrubs tuple-args record (v5.1) |
| test_filter_scrubs_dict_args | RedactingFilter scrubs Mapping-args record (v5.1) |
| test_filter_on_handler_catches_child_logger | Handler filter catches urllib3 child logger (v5.1) |
| test_attaches_filter_to_existing_root_handlers | configure_logging wires filter to root handlers (v5.1) |
| test_connection_error_leak | No key in logs/traceback on ConnectionError (v5.1) |
| test_timeout_leak | No key in logs/traceback on Timeout (v5.1) |
| test_401_leak | No key in logs/traceback on HTTP 401 (v5.1) |
| test_exhausted_5xx_leak | No key in logs/traceback on exhausted 5xx (v5.1) |
| test_uncaught_request_exception_leak | No key in traceback for uncaught RequestException (v5.1) |
| test_successful_verbose_run_has_no_key | No key in verbose success logs (v5.1) |
| test_diagnostics_retained | Status/retry diagnostics kept while key masked (v5.1) |
| test_malformed_log_call_does_not_raise_or_leak | Malformed log call neither raises nor leaks (v5.4) |
| test_malformed_exc_info_does_not_raise | Malformed exc_info neither raises nor drops the message (v5.4) |
| test_unformattable_message_object_does_not_raise | Message object with a raising `__str__` does not raise (v5.4) |
| test_missing_api_key_error_uses_configured_format | Missing-key error keeps the configured log format (v5.4) |

**test_constants.py (v4.0):**

| Test | Description |
|------|-------------|
| test_industries_count | INDUSTRIES has 149 entries |
| test_valid_worksheets_count | VALID_WORKSHEETS has 161 entries |
| test_all_industries_have_display_names | All INDUSTRIES have INDUSTRY_DISPLAY_NAMES |
| test_all_industries_in_exactly_one_sector | Each industry belongs to exactly one sector |
| test_industry_to_sector_matches_industries | INDUSTRY_TO_SECTOR keys match INDUSTRIES |
| test_no_duplicate_industries | No duplicates in INDUSTRIES |
| test_sector_industries_keys_are_valid_sectors | SECTOR_INDUSTRIES keys are valid SECTORS |
| test_is_sector | is_sector() helper function |
| test_is_industry | is_industry() helper function |
| test_default_display_years | DEFAULT_DISPLAY_YEARS == 2 (v4.3) |

**test_collection_manifest.py (v6.4):** outcomes per worksheet, reconciled coverage counters, atomic write and unchanged-timestamp skip, captions (scope label, aborted, subset via `worksheets`/`label`, `data_published: false`, malformed manifest gives ""), `mark_unpublished` and its CLI, `collect.py` writing the manifest (live, `--manifest`, dry run writes nothing, `SessionPolicyError` abort, unexpected-exception abort re-raised), and the failure step's trigger and order.

**test_manifest_pages.py (v6.4):** Sector Detail caption counts only the selected sector's industries; Industry Heatmap caption for an unpublished run.

**test_collect_workflow_git.py (v6.4):** runs the workflow's commit and failure step scripts verbatim (bash -eo pipefail) against a local bare remote: a failed run publishes only a marked manifest; a crash without a manifest replaces the previous session's; a re-run after the failure step publishes its data (manifest-only conflict resolved); a real data conflict still fails; a re-run with an unchanged manifest clears the marker; a branch dispatch pushes nothing to main; a run with no changes pushes nothing; a stale re-run's failure keeps a later session's manifest; a failure after the same session was published keeps it; a repeated failure replaces the earlier marker. Global and system git config are disabled in the sandbox.

### 9.3 Test Fixtures (conftest.py)

| Fixture | Type | Description |
|---------|------|-------------|
| `tmp_db` | `str` | Temporary DB path using `tmp_path` |
| `synthetic_app` | guard | Clear Streamlit data caches before and after each synthetic AppTest and fail on DB access, including caught exceptions |
| `overview_data` | `Dict[str, DataFrame]` | Synthetic market and sectors for landing-page links and S&P 500 overlay tests |
| `sample_raw_df` | `DataFrame` | 20-row sample with date, count, total |
| `sample_calculated_df` | `DataFrame` | DataFrame with calculate_indicators applied (no signals) |
| `sample_all_data` | `Dict[str, DataFrame]` | Data for all 12 categories |
| `sample_industry_data` | `Dict[str, DataFrame]` | Data for 3 industry worksheets (v4.0) |
| `sample_all_data_with_industries` | `Dict[str, DataFrame]` | sample_all_data + 3 industry entries (v4.0) |

Issue #33: detail navigation starts at the registered overview and verifies that it renders without warnings or exceptions before changing pages. Its fixtures supply market, sector, industry, constituent and manifest data independently of `DB_PATH`. The same navigation must leave missing, empty and legacy database targets unchanged. DB integration tests, including the About page example backed by an explicit temporary DB, run outside the synthetic guard.

### 9.4 Mock Targets

| Mock Target | Reason |
|-------------|--------|
| `DBClient.__init__`, `sqlite3.connect` | Block access in synthetic AppTests. DB integration tests use `tmp_path` temporary databases. |
| `streamlit` (st) | Testing `st.cache_data` |
| `requests.Session.get` | Mocking Finviz API responses (Phase 3: data_collector tests) |

---

### v6.0 Explainer tests

| File | Covers |
|------|--------|
| tests/test_explainer_analyzer.py | Vendored analyzer reads local CSVs without network; CLI writes a JSON report offline |
| tests/test_explainer_verify.py | `build_facts`; `verify_html` passes good JA/EN pages (also `ja-JP`, `％`) and rejects wrong lang, missing/mismatched/non-object facts block, missing or wrong `data-fact` numbers, numbers outside labelled elements, external (incl. `//`) resources, missing title or body |
| tests/test_explainer_site.py | Archive + latest, backfill keeps latest, manifest upsert/sort, index links, relative nav, nav not duplicated, missing language rejected, skill link on every page and the index (once, at the end of the body, new tab, label per language), refresh-nav adds it to old pages |
| tests/test_about_page.py | About page HTML: all 8 checks listed, Finviz screen and skill links, example numbers and date, green dots match the ratio, page without data, no scripts and CSS scoped to `.about-ur`, pictures as data-URI SVG images with titles, alt text and a white background (no inline `<svg>`), the 8 checks mapped to `UPTREND_FILTERS`, thresholds from constants, half-up dot rounding, deeper oversold shading in the legend and picture (v6.7), example chart shading matches its lines, not-advice line; `latest_example` (latest date even if unsorted, none without a usable row); registered last in the menu, page renders a seeded temporary DB's latest numbers, the landing page links to it through `app.py`, and a page run on its own skips the link |
| tests/test_oversold_band.py | Deeper pink oversold bands: one per run in each panel, from the first oversold session to the next, at-the-level not oversold, shaded while the 10MA rises, deeper than the downtrend band, the two bands never overlap, blank lower (one row or all) uses the default, blank ratio not oversold and splits a run, run at the end, a single oversold last day still has width |
| tests/test_sp500_overlay.py | S&P 500 CSV load (sorted, blanks dropped, missing file/column/blank source/network failure -> empty, env override), market chart (price on top in log scale, ratio below, shared x, taller ratio panel, prices cut to range, label with last close and date, fallback without prices), downtrend bands (one per down run in each panel, gap left white, edges, none without down slopes), divider line in the gap and none on the fallback chart, HTTP error/HTML body/short timeout, failed fetch not cached, `has_price_panel`, named price hover, Uptrend Ratio page with and without the price source |
| tests/test_explainer_brief.py | Brief from a small CSV: facts and score components, thresholds, 30-day window, sectors sorted with industries excluded, history stats (analyzer percentile), downsampled history keeps both ends, past episodes exclude the open one, nearby dips merge into one episode |
| tests/test_explainer_generate.py | Fake client: one request per language with no container/tools, skill text and cache_control in system, brief and lang in the request; fix round on failed checks, give-up, refusal, max_tokens, cost budget stops further requests, usage log; HTML extraction from fenced or prefixed answers; cost arithmetic |
| tests/test_explainer_cli.py | Analyzer on repo data, skip when already published (no API call), publish on success with `published_date` in `GITHUB_OUTPUT`, exit 1 with site untouched on failure |

## 10. Relationship with Existing Systems

### 10.1 Final System Architecture (after Phase 4 completion)

```
uptrend-dashboard (self-contained)
┌──────────────────────────────────────────────┐
│                                              │
│  [Finviz Elite API]                          │
│        │                                     │
│        │ Scrape (collect.py / cron)           │
│        ▼                                     │
│  ┌──────────────────────┐                    │
│  │  data/uptrend.db     │  ← SQLite          │
│  │  (local file)        │                    │
│  └─────────┬────────────┘                    │
│            │ Read                             │
│            ▼                                  │
│  ┌──────────────────────┐                    │
│  │  app.py              │  ← Streamlit App    │
│  │  (dashboard display) │                    │
│  └──────────────────────┘                    │
└──────────────────────────────────────────────┘

stocktrading (existing, no changes)
┌──────────────────────────┐
│ uptrend_stocks.py        │  ← Only stop scheduled execution
│ uptrend_count_sector.py  │    Code remains as-is
└──────────────────────────┘
```

### 10.2 Migration Roadmap

| Phase | Description | Target | Priority |
|-------|-------------|--------|----------|
| Phase 1 | Import historical data from Excel to SQLite | uptrend-dashboard | **Implemented** |
| Phase 2 | Switch dashboard to SQLite reads | uptrend-dashboard | **Implemented** |
| Phase 3 | Change stocktrading write destination to SQLite | stocktrading | Next |
| Phase 4 | Fully remove Google Sheets dependency | Both projects | After Phase 3 |

### 10.3 Phase 1–2 (Current Scope)

**Phase 1: Excel Import**
- Implement `import_excel.py`
- Google Sheets → Excel download → SQLite bulk import
- Migrate historical data (all: from 2023-08-11, sectors: from 2024-07-21)

**Phase 2: Dashboard SQLite Migration**
- Implement `db_client.py`, `indicator_calculator.py`
- Delete `sheets_client.py` and switch all pages' data source to SQLite
- Remove `gspread`, `oauth2client` dependencies

**Operations during Phase 1–2:**

Until Phase 3 is complete, stocktrading continues writing to Google Sheets.
Dashboard data is updated in SQLite by one of the following methods:

1. **Manual**: Periodically export Google Sheets → Excel → `import_excel.py`
2. **Automated (optional)**: Add SQLite writes to stocktrading side (early start on Phase 3)

### 10.4 Phase 3: Add Data Collection to uptrend-dashboard

**Purpose:** Implement functionality for uptrend-dashboard to fetch data from Finviz and write to SQLite. Eliminates manual Excel import and makes uptrend-dashboard a self-contained application.

**Approach:** No changes to stocktrading code. Stop scheduled execution (cron, etc.) of stocktrading's `uptrend_stocks.py` / `uptrend_count_sector.py`, transferring data collection responsibility to uptrend-dashboard.

**New Modules:**

| File | Description |
|------|-------------|
| `src/data_collector.py` | Fetch Count/Total from Finviz + write to SQLite |
| `collect.py` | CLI entry point (called from cron) |

#### data_collector.py Design

```python
def redact(text: typing.Any, secrets=(), mask="***") -> typing.Any:
    """Sanitize literal secrets and auth= query params from text.
    Non-str input is returned unchanged (type-safe). (v5.1)"""
    ...

def mask_secrets(text: str) -> str:
    """Backcompat wrapper around redact(text) (v3.2, now delegates to redact)."""
    ...

class RedactingFilter(logging.Filter):
    """Handler-level filter that scrubs record.getMessage() and
    str(record.args) before emission. (v5.1) A malformed log call is rendered as a
    redacted location and template rather than raising. (v5.4)"""
    def __init__(self, secrets): ...
    def filter(self, record) -> bool: ...

def configure_logging(verbose: bool, secrets=()) -> None:
    """Configure root logging (DEBUG if verbose else INFO) and attach a
    RedactingFilter(secrets) to every root handler. (v5.1)"""
    ...

class DataCollector:
    """Fetches uptrend stock counts from Finviz screener and saves to SQLite"""

    def __init__(self, db_client: DBClient, config: CollectorConfig):
        ...

    @property
    def _redaction_secrets(self) -> tuple:
        """Tuple of secrets (e.g. API key) to redact when logging/raising."""
        ...

    def collect_all(self, date=None, dry_run=False) -> Dict[str, Tuple[int, int]]:
        """Fetch data for full market + all 11 sectors and save to DB
        dry_run=True skips DB writes (validation still runs)
        (logs failures via redact(str(exc), self._redaction_secrets))"""
        ...

    def collect_worksheet(self, worksheet, date=None, dry_run=False) -> Tuple[int, int]:
        """Fetch Count/Total for a single category and UPSERT to DB
        dry_run=True skips DB writes (validation still runs)"""
        ...

    def close(self) -> None:
        """Close the HTTP Session"""
        ...

    def _safe_http_error(self, exc) -> requests.HTTPError:
        """Create HTTPError with sanitized message (no URL leakage) via redact.
        Instance method (v3.2 static, v5.1 instance)."""
        ...

    def _raise_request_error(self, exc) -> None:
        """Re-raise a sanitized copy of a RequestException subclass.
        Raises exc.__class__(redact(...)) using 'from None' so the
        secret-bearing original is never chained. (v5.1)"""
        ...

    def _validate_counts(self, worksheet, count, total) -> None:
        """Validate count/total integrity (negative values, count > total)"""
        ...

    def _fetch_stock_count(self, sector: str = None) -> Tuple[int, int]:
        """Fetch (uptrend_count, total_count) from Finviz API"""
        ...

    def _make_request(self, url: str, *, session_date=None) -> pd.DataFrame:
        """GET url with retry/backoff; ConnectionError/Timeout exhaustion and
        non-HTTPError RequestException go through _raise_request_error;
        HTTPError paths raise sanitized errors via 'from None'. (v5.1)
        A 200 body is validated by parse_finviz_export(); an invalid body
        raises InvalidFinvizResponse and is not retried. (v5.5)"""
        ...

    def _fetch_export(self, label: str, url: str, *, session_date=None) -> pd.DataFrame:
        """_make_request() that prefixes InvalidFinvizResponse with
        'uptrend response:' or 'total response:'. (v5.5)"""
        ...

    def _build_uptrend_url(self, sector: str = None) -> str:
        """Build uptrend screener URL"""
        ...

    def _build_total_url(self, sector: str = None) -> str:
        """Build total screener URL"""
        ...


# Module level (v5.5)
class InvalidFinvizResponse(ValueError):
    """Finviz export body that violates the CSV response contract"""
    ...

def parse_finviz_export(content: bytes) -> pd.DataFrame:
    """Validate and parse a Finviz export body (all values as str)"""
    ...
```

**Logging & secret-leak policy (v5.1):**

- All collection logs (progress, retries, HTTP status, failures) keep their diagnostics. Only secret material (the Finviz API key, or `auth=` query values) is scrubbed.
- Redaction is enforced at two layers: (1) sanitized exception messages and (2) a handler-level `RedactingFilter` that also scrubs child-logger (urllib3) records.
- A filter attached to the root LOGGER does **not** observe records from child loggers, so the filter is attached to HANDLERS on the root, which do see propagated child records.
- `raise ... from None` suppresses the secret-bearing `__context__`/`__cause__` chain so the printed traceback never contains the key.
- `collect.py` calls `configure_logging(args.verbose, secrets=[api_key])` after reading `FINVIZ_API_KEY`.

**CollectorConfig:**

```python
@dataclass
class CollectorConfig:
    finviz_api_key: str           # From FINVIZ_API_KEY environment variable
    base_url: str = "https://elite.finviz.com"
    max_retries: int = 5          # Maximum retry count
    retry_delay: float = 2.0      # Initial retry delay (sec), exponential backoff with jitter
    request_interval: float = 2.0 # API request interval (sec, for rate limiting)
    http_timeout: float = 30.0    # HTTP timeout (sec)
```

**Finviz Screener Filters (ported from stocktrading's existing logic):**

Uptrend criteria:
```
cap=microover, sh_avgvol=o100, sh_price=o10,
ta_highlow52w=a30h, ta_perf2=4wup, ta_sma20=pa,
ta_sma200=pa, ta_sma50=sa200
```

Total criteria:
```
cap=microover, sh_avgvol=o100, sh_price=o10
```

Sector filter: Each worksheet name is added directly as a filter key (e.g., `sec_technology`).

**Fetch Flow:**

```
collect.py (CLI)
  │
  │ DataCollector.collect_all()
  │
  ├── _fetch_stock_count(sector=None)        → all count, total
  │     ├── GET uptrend URL → rows of validated export = uptrend_count (v5.5)
  │     └── GET total URL   → rows of validated export = total_count
  │
  ├── _fetch_stock_count(sector="sec_basicmaterials") → count, total
  │     :  (API calls at 1-sec intervals)
  ├── _fetch_stock_count(sector="sec_utilities")      → count, total
  │
  └── db_client.upsert_raw_data(date, worksheet, count, total) × 12
```

#### collect.py CLI Design

```bash
# Fetch all categories (default: --scope all = 161 worksheets)
python collect.py

# Scope: sectors only (12 worksheets)
python collect.py --scope sectors

# Scope: industries only (149 worksheets)
python collect.py --scope industries

# Specific category only
python collect.py --worksheet ind_semiconductors

# Assert the current New York session after its actual close (not a backfill)
python collect.py --date SESSION_DATE

# Dry run (runs collect_all/collect_worksheet with dry_run=True)
python collect.py --dry-run

# With debug logging
python collect.py --verbose
```

**`--worksheet` and `--scope` are mutually exclusive.** Specifying both causes exit 1.

**CollectScope enum (v4.0):**

| Value | Worksheets |
|-------|-----------|
| `SECTORS` | `["all"] + SECTORS` (12) |
| `INDUSTRIES` | `INDUSTRIES` (149) |
| `ALL` | `VALID_WORKSHEETS` (161) |

**CollectResult dataclass (v4.0):** Return value of `collect_all()`. Contains `succeeded` dict and `failed` list, with properties for sector/industry split (`sector_succeeded`, `industry_succeeded`, `sector_failed`, `industry_failed`).

**Exit codes (v4.0, corrected in v5.5 to match `collect.py`):**

| Scope | Code 0 | Code 1 | Code 2 |
|-------|--------|--------|--------|
| `--scope all` | All sectors succeeded and industry failure ratio < `INDUSTRY_FAIL_TOLERANCE` (5%; failures logged as warning) | All sectors failed | Partial sector failure, all industries failed, or industry failure ratio ≥ 5% |
| `--scope sectors` | All 12 succeeded | All failed | Partial failure |
| `--scope industries` | Any succeeded and failure ratio < 5% | All failed | Failure ratio ≥ 5% |
| `--worksheet` | Success | Failure | — |

Issue #9: the table above applies to live collection. Bulk `--dry-run` is strict: 0 when every attempted worksheet succeeds, 1 when all fail, and 2 on any partial failure, including industry failures below the live 5% tolerance. Setup and single-worksheet failures return 1. HTTP resources close through the existing `finally` block.

Collection preview supplies a private fail-closed `_DryRunDB` stand-in instead of constructing DBClient; its `upsert_raw_data()` raises if persistence is accidentally attempted. Excel preview skips DBClient construction. Neither preview opens, validates, initializes, migrates or writes its target DB, including absent nested paths and existing legacy databases. Collection still fetches/validates Finviz data, and Excel still reads and filters its workbook. A successful preview does not prove that a later database write will succeed. See [dry-run.md](operations/dry-run.md).

**Scheduled execution (cron example):**

```bash
# Run every business day at 16:05 ET (after market close)
# XNYS holiday/actual-close validation is handled offline by the collector
5 16 * * 1-5 cd /path/to/uptrend-dashboard && /path/to/python collect.py >> logs/collect.log 2>&1
```

> Log format: `%(asctime)s %(levelname)s: %(message)s`. RotatingFileHandler is not needed (cron's redirection is sufficient).

**Session-date policy (Issue #3, v5.5.1):**

`src/collection_session.py` uses `exchange_calendars==4.13.2` (requires Python 3.10+) (XNYS) and `zoneinfo` to validate the current New York date at/after its actual close. `resolve_collection_date(requested=None, now=None) -> str` rejects malformed, historical/future, non-session and before-close requests. `utc_now()` is the testable aware-clock boundary. `SessionPolicyError(ValueError)` is fatal and must be re-raised before `collect_all()`'s ordinary worksheet tolerance; `NonSessionDay` is its deliberate holiday/weekend subclass.

The CLI validates before DB/session initialization; each GET/retry, response classification, request-exception handler and pre-persistence boundary revalidate the same session. Policy errors suppress exception chaining so a prior secret-bearing transport exception cannot leak in formatted tracebacks. Both `collect_worksheet()` and `collect_all()` resolve default dates using New York, not the host date. Existing content/retry rules and industry tolerance remain for ordinary collection failures. Private `_make_request`, `_fetch_export` and `_fetch_stock_count` accept keyword-only `session_date=None` and pin/forward the resolved session.

`resolve_run_session(created_at, now=None)` asserts the New York date from the original GitHub workflow run creation timestamp; `scripts/session_preflight.sh` obtains that evidence using `actions: read`. Missing evidence, cross-date delays/reruns and policy failures cannot proceed. A same-date non-session is skipped with `eligible=false`; collection, export and commit require `eligible=true` and prior success. The module CLI exits 0 (eligible; prints date), 3 (non-session), or 1 (policy failure). Cron-only payloads cannot diagnose delay before run creation.

`audit_collection_dates.py --db PATH` opens existing SQLite in read-only mode and reports invalid/non-session/calendar-unknown labels without repair. Non-string labels include SQLite storage type; BLOB labels are represented as hex plus a null `date` so JSON diagnosis cannot crash. Tests cover exact formats, session boundaries, DST/early closes, HTTP retry/midnight drift, final-industry fatality, CLI no-request/no-DB refusal, scheduler gating, read-only audit and provenance-aware temporary historical import. See [the operating runbook](operations/collection-sessions.md) for copied-DB audit evidence and the separate `import_excel.py` source/backup/receipt/review procedure. No original DB/CSV was rewritten.

**Retry/Error Handling Specification (v3.1):**

| Specification | Details |
|---------------|---------|
| Retry targets | 429, 500, 502, 503, 504, ConnectionError, Timeout |
| Backoff | Exponential backoff (2s → 4s → 8s …) + jitter (`delay * 0~25%`) |
| Response contract | 200 body must satisfy the Finviz CSV response contract (below); otherwise `InvalidFinvizResponse`, not retried (v5.5; replaces the v3.1 empty-body → empty DataFrame rule) |
| Data validation | `_validate_counts()`: validates negative values, count > total |
| Exception scope | `collect_all()` re-raises fatal `SessionPolicyError` first; catches ordinary `RequestException` and `ValueError` (including `InvalidFinvizResponse`) per worksheet (v5.5.1) |
| Secret masking | `mask_secrets()` sanitizes `auth=` params in all logged exceptions (v3.2) |
| HTTP error sanitization | `_safe_http_error()` replaces HTTPError with URL-free message (v3.2) |
| Session management | `close()` method ensures `requests.Session` is properly closed |

**Finviz CSV response contract (v5.5):**

A 200 body is a valid Finviz screener export only if all of these hold, checked in order by `parse_finviz_export()`:

| # | Rule | Violation |
|---|------|-----------|
| 1 | Decodes as `utf-8-sig` (a BOM is accepted) | Not UTF-8 |
| 2 | Non-empty after stripping whitespace | Empty body |
| 3 | First non-whitespace character is not `<` | HTML login/error page |
| 4 | `csv.reader(strict=True)` parses it; fields over the default 131072-character limit fail here | CSV parse error |
| 5 | The header is the first non-empty row and has exactly one column named `Ticker` (stripped, case-insensitive). Other duplicate column names are allowed | Missing or ambiguous ticker column |
| 6 | Empty lines are ignored anywhere; every other row has the header's field count | Extra, missing or whitespace-only row |
| 7 | Every ticker is non-empty and contains no whitespace or non-printable characters (`str.isspace()` / `str.isprintable()`, which also covers control, format and zero-width characters) | Blank or malformed ticker |
| 8 | Tickers are unique | Repeated ticker |

A header-only body that satisfies rules 1-5 is a valid zero-result export (0 rows). Error messages name the rule, the 1-based data-row number and sizes, never body text, header names or the URL.

Known limitation: a body that has a `Ticker` header and ticker-like rows (for example `Ticker\nerror\n`) cannot be told apart from a real export without a symbol list. No ticker pattern is enforced, because a wrong pattern would fail `all` every day. Requiring the `No.` column to run 1..N would narrow this but has not been verified on real data.

**Test Plan (36 tests: Phase 3 initial 20 + v3.1 additional 12 + v3.2 additional 4; v5.5 contract tests are listed in section 9.2):**

See test_data_collector.py section in "9.2 Test List" above.

### 10.5 Phase 4: Stop stocktrading Scheduled Execution / Archive Google Sheets

**Purpose:** Confirm that data collection responsibility has been fully transferred to uptrend-dashboard, and stop Uptrend-related scheduled execution on the stocktrading side.

**Prerequisites:** After Phase 3 completion, verify that uptrend-dashboard's `collect.py` has been running stably for a sufficient period (minimum 2 weeks recommended). Specifically:

- Daily trading day data is correctly recorded in SQLite
- stocktrading's Google Sheets data and uptrend-dashboard's SQLite data match on the same days

**Tasks:**

| # | Task | Target |
|---|------|--------|
| 1 | Stop scheduled execution (cron) of stocktrading's `uptrend_stocks.py` / `uptrend_count_sector.py` | stocktrading scheduler config |
| 2 | Change Google Sheets "US Market - Uptrend Stocks" to read-only (archive) | Google Sheets |
| 3 | **Leave stocktrading code as-is** (for future reference / fallback) | — |

> **Note:** stocktrading's `uptrend_stocks.py` functions `is_uptrend()` / `is_downtrend()` / `is_overbought()` are called from other trading scripts (e.g., `orb.py:187`). The Google Sheets dependency of these functions will be addressed separately as needed. Phase 4 scope is limited to stopping scheduled execution only; no modifications to existing trading logic.

**Architecture After Phase 4 Completion:**

```
                    ┌─────────────────────────────┐
                    │     uptrend-dashboard        │
                    │                              │
[Finviz] ─Scrape─→ │  collect.py (cron)           │
                    │     │                        │
                    │     ▼ Write                   │
                    │  data/uptrend.db (SQLite)    │
                    │     │                        │
                    │     ▼ Read                    │
                    │  app.py (Streamlit)          │
                    └─────────────────────────────┘

stocktrading: Uptrend scheduled execution stopped (code remains)
Google Sheets: Read-only archive
```

uptrend-dashboard becomes a self-contained application that handles "data collection → storage → visualization" independently.

---

## 11. Excel Import Specification

### 11.1 Supported Format

| Item | Specification |
|------|---------------|
| File format | `.xlsx` (downloaded from Google Sheets) |
| Sheet structure | Same as Google Sheets (sheet names correspond to category names) |
| Required columns | Date, Count, Total |
| Date format | Excel date-formatted cells, datetimes, `M/D/YYYY` and ISO `YYYY-MM-DD` text with optional time |
| Character encoding | UTF-8 |

**Date validation revision 2026-12-18 (#31).** `_calendar_dates(values, sheet)`
checks raw types before conversion. Unformatted numbers, numeric serial text
and booleans fail the sheet. Calendar dates retain their source day, including
the local date of timestamps with an offset. Empty dates and invalid calendar
text are skipped. Duplicate dates generate a warning identifying both source
rows. Last accepted row wins. `tests/test_excel_dates.py` covers both Excel
epochs, mixed cell types, duplicate dates, preservation of existing keys and
dry runs. See [Excel date handling](operations/excel-dates.md).

### 11.2 Sheet Name Mapping

Conversion from Excel sheet names to worksheet values:

| Excel Sheet Name | worksheet Value |
|-----------------|----------------|
| `all` | `all` |
| `sec_basicmaterials` | `sec_basicmaterials` |
| ... | ... |

Sheets whose names don't match a worksheet value are skipped (warning logged).

### 11.3 Error Handling

| Case | Behavior |
|------|----------|
| Row with empty Date | Skip (warning logged) |
| Invalid or missing Count/Total on a dated row | Reject sheet with sheet name, Excel row and reason. Stop processing. |
| Repeated worksheet/date key | Validate each row, count overwritten duplicates and write the last one. |
| Unknown sheet name | Skip (warning logged) |
| File not found | Exit with error |
| DB write failure | Transaction ROLLBACK, display error |

---

## 12. Startup and Operations Guide

### 12.1 Initial Setup

```bash
cd uptrend-dashboard
pip install -r requirements.txt

# Import historical data
# 1. Download Excel from Google Sheets
# 2. Load into SQLite with import_excel.py
python import_excel.py path/to/export.xlsx
```

### 12.2 Start Dashboard

**Development-preview revision (2026-11-14, Issue #17):** `.devcontainer/devcontainer.json` explicitly starts `streamlit run app.py --server.enableCORS true --server.enableXsrfProtection true`. The app entrypoint, port 8501 and `openPreview` forwarding are unchanged. Both protection flags remain explicitly enabled; the repository supplies no disabling override. Per-user reverse-proxy host configuration must use an exact verified address and does not alter shared defaults or forwarded-port visibility.

`tests/test_devcontainer_security.py` validates the actual command and starts a loopback-only synthetic app. It verifies effective flags, HTML/WebSocket execution, exact forwarded Host/Origin compatibility, unrelated-Origin rejection and differential missing/valid-XSRF upload behavior. The tests use no real DB, user credentials, external API or additional client package. Process/socket cleanup and waits are bounded. Local proxy simulation is distinct from actual hosted Codespaces acceptance; see [protected preview operations](operations/protected-preview.md) for private forwarding, hostname diagnosis, hosted verification steps and evidence limits. Existing DB/CSV/application behavior is untouched.

```bash
streamlit run app.py
```

### 12.3 Run Tests

```bash
pytest tests/ -v
```

### 12.4 Add Data (Manual)

```bash
# Import new Excel file (existing data is overwritten via UPSERT)
python import_excel.py path/to/new_export.xlsx
```

### v5.3 missing-observation integration

The v5.3 missing-observation behavior is superseded by v5.6: all observed dates remain diagnostic, and every incomplete date resets pending confirmation. TestDispersionMissingDateBoundary still covers the public pipeline and statistical consumers with nonlinear values. After an incomplete row, MA10 requires ten complete observations and velocity requires four. Dates with no row are not observations and do not reset a run.

### v5.2 logging boundary regression coverage

`test_config_repr_excludes_credential`, `test_configured_logging_renders_objects_and_templates`, and `test_configured_logging_sanitizes_chained_traceback` exercise the actual configure_logging wiring with synthetic credentials. CollectorConfig.finviz_api_key uses field(repr=False). Sanitized tracebacks retain diagnostic frames.


### Issue #13: shared comparison filter

`src/comparison_filters.py` exposes `comparison_date_bounds(all_data, selected_keys) -> Optional[Tuple[date, date]]` and `comparison_date_filter(all_data, selected_keys, display_name, widget_key) -> Dict[str, DataFrame]`. Loaders provide datetime `date` columns; missing/empty frames and NaT observations contribute no bounds. Union bounds are independent of selection order and include staggered or disjoint histories. The filter uses inclusive dates and never fills missing observations.

Page keys are `sector_comparison_dates` and `industry_comparison_dates`; each has a companion `_context` state containing the sorted selected set and union bounds. A changed context or absent widget state initializes the existing configured two-year `default_start_date()` window. Ordinary reruns and reordered selections retain manual dates. No dated observations, incomplete input, or an empty filtered range produces a meaningful message and stops chart construction. The observed-coverage table has `Series`, `Observations`, `First observed`, and `Last observed` columns, including zero-count unavailable selections; endpoints do not imply continuous coverage. Series lacking range observations are omitted from chart input, and absence of a date shared by all selections is reported. Existing smoothed/raw display behavior remains unchanged.

Regression coverage: `tests/test_comparison_filters.py` covers union/order invariance, missing/empty/NaT datasets, disjoint histories, real sector and both industry comparison modes, latest chart input, manual/partial/empty ranges, reordered selections, changed selection/bounds and coverage messages. Operational policy: [comparison-date-ranges.md](operations/comparison-date-ranges.md).
### Issue #9 dry-run regression coverage

`tests/test_dry_run_filesystem.py` verifies absent, nested, legacy and non-SQLite targets remain unchanged in preview, using byte and directory snapshots. Existing SQLite bytes include schema, rows and index metadata. Mocked HTTP exercises actual single/bulk collection in all scopes on success, partial failure and total failure; mocked Excel input exercises valid filtered counts and parse errors. Tests assert DBClient is never constructed in previews, accidental writes fail closed, setup failures leave targets alone, HTTP sessions close, real collection/import still persist, and live industry tolerance differs intentionally from strict preview failure reporting. No API access or published data is used.
