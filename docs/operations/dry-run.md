# Dry-run collection and Excel import

`python collect.py --dry-run --scope all` fetches and validates Finviz responses without opening the target database. `--worksheet` and other scopes follow the same boundary. A Finviz API credential and network connection are still required outside tests; dry-run is not an offline mode. Existing collection date rules still apply.

`python import_excel.py export.xlsx --dry-run --db preview.db` applies the same input validation as a write without opening the target database. It reports projected distinct keys by worksheet. Unknown sheets and sheets lacking required columns are skipped with a warning.

Both previews leave absent targets absent, create no parent directories, and do not initialize, migrate, inspect or change existing target bytes/schema/indexes. They also work when the specified target is not a readable SQLite database because the target is unused. Neither command validates target permissions, schema, disk capacity, or readiness for a later real write.

## Collection exit statuses

| Mode | 0 | 1 | 2 |
|---|---|---|---|
| Bulk dry-run, any scope | Every attempted worksheet succeeded | All attempted worksheets failed, or setup failed | Some succeeded and some failed |
| Single worksheet dry-run | Succeeded | Failed, or setup failed | Unused |

Dry-run treats any industry failure as a failure, even below the live collection tolerance. Inspect both the status and summary/logs. Actual collection retains its existing 5% industry-failure tolerance and scope-dependent exit policy. HTTP sessions close on successful collection and failure exits. Excel parsing failures propagate; no database initialization occurs in dry-run.

No historical database or published CSV correction is performed by these changes.

## Excel validation and counts

Preview the entire selected workbook before importing into a backed-up working copy.
On a dated row, both Count and Total must be finite whole numbers in the signed
64-bit range, with `0 <= Count <= Total`. Booleans, missing cells, fractions,
grouping separators, exponent **text** and other unsupported text fail validation.
Numeric text accepts ASCII digits with an optional sign, outer whitespace and an
optional decimal point followed only by zeros. Use Excel **text** cells for long
integers such as `9223372036854775807`. Numeric cells may already have lost
precision in Excel. The importer cannot recover digits lost before reading.

A validation error identifies the sheet, row (header is row 1) and reason.
The CLI exits nonzero. Correct the source and preview again. The failing
sheet has no writes and later sheets are not attempted. Each successful
nonempty sheet has its own transaction, so earlier sheets remain committed.

For a successful sheet, `processed` counts input rows, `accepted` counts dated
rows passing validation and `skipped_dates` counts dropped dates. For repeated
normalized dates, the final accepted row wins. Two accepted rows with the same
date yield `distinct_keys=1 overwritten_duplicates=1`. The CLI summary and
Python return value count distinct upsert keys, independent of existing DB rows.
The preview does not estimate inserts versus replacements.
