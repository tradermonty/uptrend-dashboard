# Check Excel dates before importing

Preview with `python import_excel.py export.xlsx --sheet all --dry-run --db preview.db`.
The preview validates selected sheets without opening SQLite. Use an actual
date-formatted Excel cell, a datetime, or text such as `2024-01-02`, `1/2/2024`
or `2024-01-02T15:30:00`. A timestamp uses its written calendar day.

Raw numbers (including fractions), booleans and decimal serial text stop the
import with the worksheet name and Excel row number. Check the original source
and the workbook date system before correcting the cell. Excel's 1900 and 1904
systems have different origins. The importer uses the workbook reader for
genuine date cells and never guesses an epoch for unformatted numbers.

An invalid sheet writes nothing. Earlier completed sheets stay committed.
Empty dates are skipped, and unrecognized calendar text is skipped with a warning.
A duplicate normalized date warning names the first and repeated rows.
Only the last accepted observation for a worksheet/day is retained. Resolve
unintended duplicates in the source, preview again and verify a temporary
import before replacing any approved data.

Do not automatically relabel or delete existing January 1970 rows. Check
the source and backup history and review any data correction separately.
