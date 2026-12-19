# Upgrade a SQLite database offline

Use a private working copy. Stop the dashboard and collectors for that copy and close all other connections. Keep the original source and the backup outside publication. The procedure requires space for the backup, the rebuilt table, SQLite's temporary copy and its rollback journal.

## Rehearse and verify

From the repository root, the following POSIX example reads the checked-out database and works only in a fresh temporary directory. The SQLite backup API copies a consistent snapshot, including any committed WAL contents.

```bash
set -e
work=$(mktemp -d)
python - "$work/copy.db" <<'PY'
import sqlite3, sys
from contextlib import closing
with closing(sqlite3.connect("file:data/uptrend.db?mode=ro", uri=True)) as src:
    with closing(sqlite3.connect(sys.argv[1])) as dst:
        src.backup(dst)
PY
python migrate_db.py --db "$work/copy.db"
python migrate_db.py --db "$work/copy.db" --apply --backup "$work/before.db"
python migrate_db.py --db "$work/copy.db"
```

Expect `Verified version=0 rows=N` before the upgrade and `Verified version=1 rows=N` afterward. If already at version 1, the apply command verifies the database without creating a backup. Exit code 1 indicates an inspection, backup or migration failure. Invalid CLI options exit 2. A missing source is never created.

Version 0 covers the original four-column table with the date/worksheet primary key and the later unversioned form with numeric range checks. Version 1 also checks integer storage and requires the worksheet/date index. The default check opens the database in read-only mode and verifies table and index definitions, row compatibility, integrity and foreign keys. Unknown versions, custom raw schemas, indexes and triggers require separate review.

## Apply to an approved offline copy

Use the same commands with the approved database path and a fresh backup path in a private directory. The apply command reserves the writer lock, reruns preflight, saves and verifies the whole database with SQLite's backup API, then rebuilds the raw table and index in one transaction. It preserves raw row IDs, keys and values and leaves the constituent table in place. Existing backups are never overwritten. Normal dashboard and collection starts perform no upgrade.

If preflight reports incompatible rows, inspect the first reported row ID on the copy. Check storage classes with `SELECT rowid, date, worksheet, typeof(count), typeof(total), count, total FROM uptrend_raw WHERE rowid = ?` using a bound row ID. Missing or non-text keys, non-integer counts or totals, negative values and counts above totals block migration. Verify anomalies against original sources in a separately reviewed correction. Calendar validity and worksheet membership are outside this schema check. See [date audit](collection-sessions.md).

## Interrupted upgrade or restore

Keep all files together, including any journal, and keep services paused. SQLite rolls back failed transactions. After a process crash, reopen the offline copy with SQLite in read/write mode to allow journal recovery, then run the read-only check. A verified version 0 can be retried with a new backup path. A verified version 1 is complete. If inspection fails, preserve the failed copy and its sidecars for diagnosis.

To rehearse a restore after an upgrade from version 0, run the following against the verified backup and a fresh directory. Never copy a backup over a live DB or reuse a directory containing stale journals.

```bash
python migrate_db.py --db "$work/before.db"
restore=$(mktemp -d)
cp "$work/before.db" "$restore/restored.db"
python migrate_db.py --db "$restore/restored.db"
```

Confirm the original version, row count and representative keys before pointing a service at a restored store. The commands above do not publish a database or change the deployment.
