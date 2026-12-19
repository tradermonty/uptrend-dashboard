"""SQLite schema and explicit, offline upgrades of the raw observations."""

from contextlib import closing
from pathlib import Path
import re
import sqlite3


VERSION = 1
_TABLE = """CREATE TABLE uptrend_raw (
    date      TEXT    NOT NULL,
    worksheet TEXT    NOT NULL,
    count     INTEGER NOT NULL CHECK (typeof(count) = 'integer' AND count >= 0),
    total     INTEGER NOT NULL CHECK (typeof(total) = 'integer' AND total >= 0),
    CHECK (count <= total),
    PRIMARY KEY (date, worksheet)
)"""
_INDEX = "CREATE INDEX idx_uptrend_raw_worksheet ON uptrend_raw (worksheet, date)"

# Recognize only schemas this project has used. A generic rebuild could silently
# discard a local constraint, trigger, extra column, or index.
_ORIGINAL = """CREATE TABLE uptrend_raw (
    date TEXT NOT NULL, worksheet TEXT NOT NULL,
    count INTEGER NOT NULL, total INTEGER NOT NULL,
    PRIMARY KEY (date, worksheet)
)"""
_PRE_VERSIONED = """CREATE TABLE uptrend_raw (
    date TEXT NOT NULL, worksheet TEXT NOT NULL,
    count INTEGER NOT NULL CHECK (count >= 0),
    total INTEGER NOT NULL CHECK (total >= 0),
    CHECK (count <= total), PRIMARY KEY (date, worksheet)
)"""


def _create_v1(conn):
    conn.execute(_TABLE)
    conn.execute(_INDEX)
    conn.execute("PRAGMA user_version = 1")


def initialize_empty(conn):
    """Initialize a new store. Existing stores never enter the upgrade path."""
    if conn.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
        return
    conn.execute("BEGIN IMMEDIATE")
    # Another creator could have completed while we waited for the lock.
    if conn.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
        return
    if conn.execute("PRAGMA user_version").fetchone()[0] != 0:
        raise ValueError("Refusing to initialize a versioned database with no schema")
    _create_v1(conn)


def _tokens(sql):
    # Insensitive to whitespace and keyword case. Preserve string literals
    # because the typeof checks compare against a case-sensitive storage name.
    return [t if t.startswith("'") else t.lower() for t in re.findall(r"'[^']*'|\w+|\S", sql)]


def _inspect(conn):
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0, VERSION):
        raise ValueError(f"Unsupported SQLite user_version {version}")
    objects = conn.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE tbl_name = 'uptrend_raw' AND sql IS NOT NULL"
    )
    definitions = {}
    for kind, name, sql in objects:
        if kind == "trigger":
            raise ValueError("Unsupported trigger on uptrend_raw")
        definitions[name] = sql
    table = definitions.pop("uptrend_raw", "")
    index = definitions.pop("idx_uptrend_raw_worksheet", "")
    allowed = (_TABLE,) if version == VERSION else (
        _ORIGINAL, _ORIGINAL.replace(" NOT NULL", ""), _PRE_VERSIONED,
    )
    if definitions or not any(_tokens(table) == _tokens(expected) for expected in allowed):
        raise ValueError(f"Missing or unsupported uptrend_raw schema for version {version}")
    if (index or version == VERSION) and _tokens(index) != _tokens(_INDEX):
        raise ValueError("Missing or incompatible idx_uptrend_raw_worksheet")

    bad, first = conn.execute("""
        SELECT COUNT(*), MIN(rowid) FROM uptrend_raw
        WHERE typeof(date) <> 'text' OR typeof(worksheet) <> 'text'
           OR typeof(count) <> 'integer' OR typeof(total) <> 'integer'
           OR count < 0 OR total < 0 OR count > total
    """).fetchone()
    if bad:
        raise ValueError(f"{bad} incompatible uptrend_raw rows, first rowid {first}")
    if conn.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("SQLite integrity check failed")
    if conn.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("SQLite foreign key check failed")
    return {"version": version, "rows": conn.execute("SELECT COUNT(*) FROM uptrend_raw").fetchone()[0]}


def _open(path, mode):
    # Never silently create a missing source database.
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=" + mode, uri=True)


def preflight(path):
    """Check a consistent, read-only snapshot and report version and raw row count."""
    with closing(_open(path, "ro")) as conn, conn:
        conn.execute("BEGIN")
        return _inspect(conn)


def _backup(source, destination, expected):
    dest = Path(destination)
    sidecars = ("-journal", "-wal", "-shm")
    if str(dest.resolve()) in {str(Path(source).resolve()) + suffix for suffix in sidecars}:
        raise ValueError("Backup path is reserved for a SQLite sidecar")
    if any(Path(str(dest) + suffix).exists() for suffix in sidecars):
        raise ValueError("Backup path has existing SQLite sidecars")
    dest.touch(mode=0o600, exist_ok=False)
    try:
        # The migration connection holds a writer reservation. Use a second
        # reader for the backup API, which cannot copy from its own write txn.
        with closing(_open(source, "ro")) as reader, closing(_open(dest, "rw")) as target:
            reader.backup(target)
        if preflight(dest) != expected:
            raise ValueError("Backup verification failed")
    except BaseException:
        dest.unlink(missing_ok=True)
        raise


def migrate(path, backup):
    """Upgrade a known v0 store under one write lock, or verify an existing v1."""
    with closing(_open(path, "rw")) as conn, conn:
        # Avoid cascading changes to referencing tables during the rebuild.
        # Foreign keys are verified explicitly before and after the migration.
        conn.execute("PRAGMA foreign_keys = OFF")
        conn.execute("BEGIN IMMEDIATE")
        before = _inspect(conn)
        if before["version"] == VERSION:
            return before
        _backup(path, backup, before)

        # Individual statements keep all DDL inside the explicit transaction.
        conn.execute("CREATE TEMP TABLE saved_raw AS SELECT rowid AS id, * FROM uptrend_raw")
        conn.execute("DROP TABLE uptrend_raw")
        _create_v1(conn)
        conn.execute("""
            INSERT INTO uptrend_raw (rowid, date, worksheet, count, total)
            SELECT id, date, worksheet, count, total FROM saved_raw
        """)
        if conn.execute("""
            SELECT id, date, worksheet, count, total FROM saved_raw
            EXCEPT SELECT rowid, date, worksheet, count, total FROM uptrend_raw
            LIMIT 1
        """).fetchone():
            raise ValueError("Raw observations changed during migration")
        result = _inspect(conn)
        if result != {"version": VERSION, "rows": before["rows"]}:
            raise ValueError("Migration verification failed")
        return result
