"""Offline upgrade of the original and pre-versioned SQLite schemas (Issue #8)."""

from contextlib import closing
from pathlib import Path
import shutil
import sqlite3

import pytest

import migrate_db
from src import db_schema
from src.data_loader import load_sector_data
from src.db_client import DBClient


@pytest.fixture
def legacy(tmp_path):
    path = tmp_path / "old ?#.db"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("CREATE TABLE uptrend_raw (date TEXT NOT NULL, worksheet TEXT NOT NULL, "
                     "count INTEGER NOT NULL, total INTEGER NOT NULL, PRIMARY KEY (date, worksheet))")
        conn.execute("INSERT INTO uptrend_raw VALUES ('2024-01-02', 'all', 2, 10)")
        conn.execute("CREATE TABLE industry_constituents (ticker TEXT)")
        conn.execute("INSERT INTO industry_constituents VALUES ('AAA')")
    return path


def snapshot(path):
    with closing(sqlite3.connect(path)) as conn:
        return (conn.execute("SELECT rowid, * FROM uptrend_raw ORDER BY rowid").fetchall(),
                conn.execute("SELECT * FROM industry_constituents ORDER BY rowid").fetchall())


def test_legacy_preflight_and_dashboard_read_are_non_mutating(legacy):
    before = legacy.read_bytes()
    assert db_schema.preflight(legacy) == {"version": 0, "rows": 1}
    assert load_sector_data(str(legacy))["all"]["count"].tolist() == [2]
    assert legacy.read_bytes() == before


def test_apply_preserves_every_row_and_backup_then_becomes_noop(legacy, tmp_path):
    before = snapshot(legacy)
    backup = tmp_path / "old-backup.db"
    assert db_schema.migrate(legacy, backup) == {"version": 1, "rows": 1}
    assert db_schema.preflight(backup) == {"version": 0, "rows": 1}
    assert snapshot(legacy) == snapshot(backup) == before
    original = legacy.read_bytes(), backup.read_bytes()
    assert db_schema.migrate(legacy, backup) == {"version": 1, "rows": 1}
    assert (legacy.read_bytes(), backup.read_bytes()) == original
    with closing(sqlite3.connect(legacy)) as conn:
        assert [row[2] for row in conn.execute("PRAGMA index_info(idx_uptrend_raw_worksheet)")] == [
            "worksheet", "date",
        ]


@pytest.mark.parametrize("upgrade", [False, True])
def test_version_one_rejects_invalid_direct_sql(legacy, tmp_path, upgrade):
    if upgrade:
        path = legacy
        db_schema.migrate(path, tmp_path / "backup.db")
    else:
        path = tmp_path / "new.db"
        DBClient(str(path))
    assert db_schema.preflight(path)["version"] == 1
    with closing(sqlite3.connect(path)) as conn:
        for pair in [(-1, 3), (0, -1), (4, 2), (None, 1), (1.2, 2), (1, 2.5),
                     (b"a", b"b"), (2, "oops"), (2, b"b")]:
            with pytest.raises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO uptrend_raw VALUES ('2024-01-03','all',?,?)", pair)
        conn.execute("INSERT INTO uptrend_raw VALUES ('2024-01-03','all',0,0)")


@pytest.mark.parametrize("pair", [(-1, 4), (10, 1), (1.5, 4), (2, b"b"), (2, "oops")])
def test_invalid_data_stops_before_backup_or_ddl(legacy, tmp_path, pair):
    with closing(sqlite3.connect(legacy)) as conn, conn:
        conn.execute("INSERT INTO uptrend_raw VALUES ('2024-01-03','all',?,?)", pair)
    before = legacy.read_bytes()
    backup = tmp_path / "old-backup.db"
    with pytest.raises(ValueError, match="1 incompatible.*rowid 2"):
        db_schema.preflight(legacy)
    with pytest.raises(ValueError, match="incompatible"):
        db_schema.migrate(legacy, backup)
    assert legacy.read_bytes() == before
    assert not backup.exists()


def test_interruption_after_schema_change_rolls_back(legacy, tmp_path, monkeypatch):
    before = legacy.read_bytes()
    backup = tmp_path / "backup.db"
    original = db_schema._inspect

    def interrupt(conn):
        if conn.execute("PRAGMA user_version").fetchone()[0] == 1:
            raise KeyboardInterrupt
        return original(conn)

    monkeypatch.setattr(db_schema, "_inspect", interrupt)
    with pytest.raises(KeyboardInterrupt):
        db_schema.migrate(legacy, backup)
    assert legacy.read_bytes() == before
    assert snapshot(legacy) == snapshot(backup)


@pytest.mark.parametrize("ddl", [
    "PRAGMA user_version=2",
    "PRAGMA user_version=1",  # a version stamp without its constraints/index
    "ALTER TABLE uptrend_raw ADD COLUMN note TEXT",
    "CREATE INDEX custom ON uptrend_raw(date)",
    "CREATE TRIGGER custom AFTER INSERT ON uptrend_raw BEGIN SELECT 1; END",
    "CREATE INDEX idx_uptrend_raw_worksheet ON uptrend_raw(date)",
])
def test_rejects_unknown_schema_or_drift_without_dropping_objects(legacy, tmp_path, ddl):
    with closing(sqlite3.connect(legacy)) as conn:
        conn.execute(ddl)
    before = legacy.read_bytes()
    with pytest.raises(ValueError):
        db_schema.migrate(legacy, tmp_path / "backup.db")
    assert legacy.read_bytes() == before


def test_previous_untagged_checks_can_upgrade(tmp_path):
    path = tmp_path / "pre-versioned.db"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("CREATE TABLE uptrend_raw (date TEXT NOT NULL, worksheet TEXT NOT NULL, "
                     "count INTEGER NOT NULL CHECK (count >= 0), total INTEGER NOT NULL CHECK (total >= 0), "
                     "CHECK (count <= total), PRIMARY KEY (date, worksheet))")
        conn.execute("CREATE INDEX idx_uptrend_raw_worksheet ON uptrend_raw (worksheet, date)")
        conn.execute("INSERT INTO uptrend_raw VALUES ('2024-01-02','all',?,?)", (2**53 + 1, 2**63 - 1))
    db_schema.migrate(path, tmp_path / "backup.db")
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("SELECT count, total FROM uptrend_raw").fetchone() == (2**53 + 1, 2**63 - 1)


def test_missing_source_or_unsafe_backup_fails_closed(legacy, tmp_path):
    missing = tmp_path / "missing.db"
    backup = tmp_path / "backup.db"
    with pytest.raises(sqlite3.Error):
        db_schema.preflight(missing)
    with pytest.raises(sqlite3.Error):
        db_schema.migrate(missing, backup)
    assert not missing.exists() and not backup.exists()
    backup.write_bytes(b"keep this backup")
    before = legacy.read_bytes()
    for target in [backup, legacy, Path(str(legacy) + "-journal")]:
        with pytest.raises((ValueError, FileExistsError)):
            db_schema.migrate(legacy, target)
    assert legacy.read_bytes() == before
    assert backup.read_bytes() == b"keep this backup"


def test_cli_is_read_only_by_default_and_requires_backup(legacy, tmp_path, capsys):
    args = ["--db", str(legacy)]
    before = legacy.read_bytes()
    assert migrate_db.main(args) == 0
    assert "version=0" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        migrate_db.main(args + ["--apply"])
    assert legacy.read_bytes() == before
    assert migrate_db.main(args + ["--apply", "--backup", str(tmp_path / "backup.db")]) == 0
    assert "version=1" in capsys.readouterr().out
    assert migrate_db.main(["--db", str(tmp_path / "absent.db")]) != 0


def test_upgrade_on_disposable_copy_of_published_database(tmp_path):
    source = Path(__file__).resolve().parents[1] / "data" / "uptrend.db"
    if not source.is_file():
        pytest.skip("checkout has no published database")
    target = tmp_path / "copy.db"
    shutil.copyfile(source, target)
    before = snapshot(target)
    assert db_schema.migrate(target, tmp_path / "backup.db") == {"version": 1, "rows": len(before[0])}
    assert snapshot(target) == before
