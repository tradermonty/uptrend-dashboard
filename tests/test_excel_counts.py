"""Exercise source-cell validation and the import receipt with real workbooks."""

import logging
import sqlite3
from contextlib import closing

import pytest
from openpyxl import Workbook

from import_excel import import_excel
from src.db_client import DBClient
from src.excel_counts import validated_counts

MAX = 2**63 - 1


def workbook(tmp_path, rows, first_sheet=False):
    book = Workbook()
    book.active.title = "all"
    book.active.append(["Date", "Count", "Total"])
    for row in rows:
        book.active.append(row)
    if first_sheet:
        sheet = book.create_sheet("sec_technology", 0)
        sheet.append(["Date", "Count", "Total"])
        sheet.append(["2024-01-02", 4, 7])
    path = tmp_path / "source.xlsx"
    book.save(path)
    return path


@pytest.mark.parametrize("count,total,reason", [
    (True, 500, "Count"), (0, False, "Total"), (1e25, 1e26, "Count"),
    (1e19, 1e20, "Count"), (1, 1e26, "Total"), (str(MAX + 1), str(MAX + 1), "Count"),
    (0, str(MAX + 1), "Total"), (None, 4, "Count"), (1, None, "Total"),
    ("inf", "inf", "Count"), ("NaN", 4, "Count"), (1, 2.5, "Total"),
    ("1.00000000000000001", 2, "Count"), ("1e2", 500, "Count"),
    (1, "1,000", "Total"), (-1, 1, "Count"), (4, 3, "Count"),
])
def test_invalid_cell_cannot_partially_overwrite(tmp_path, count, total, reason):
    path = workbook(tmp_path, [
        ["2024-01-02", 1, 5], [None, None, None],
        ["2024-01-03", count, total], ["2024-01-03", 1, 5],
    ])
    db = tmp_path / "existing.db"
    DBClient(str(db)).upsert_raw_data("2024-01-02", "all", 2, 9)
    before = db.read_bytes()
    for preview in (True, False):
        with pytest.raises(ValueError, match=f"Sheet all, row 4: .*{reason}"):
            import_excel(path, str(db), dry_run=preview)
        assert db.read_bytes() == before


def test_exact_integer_and_text_survive_without_float_round_trip(tmp_path):
    assert validated_counts(MAX, MAX, "all", 2) == (MAX, MAX)
    path = workbook(tmp_path, [
        ["2024-01-01", " +0002.00 ", 5],
        ["2024-01-02", "9007199254740993", str(MAX)],
        ["2024-01-03", str(MAX), f"{MAX}.0"],
    ])
    db = tmp_path / "exact.db"
    assert import_excel(path, str(db)) == {"all": 3}
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute(
            "SELECT count,total,typeof(count),typeof(total) FROM uptrend_raw ORDER BY date"
        ).fetchall() == [
            (2, 5, "integer", "integer"),
            (9007199254740993, MAX, "integer", "integer"),
            (MAX, MAX, "integer", "integer"),
        ]


@pytest.mark.parametrize("bad", [2**63, float(MAX), float("inf"), float("-inf"), float("nan")])
def test_bad_typed_values_fail_before_binding(bad):
    # float(MAX) has already rounded up. It is not the exact integer MAX.
    with pytest.raises(ValueError, match="Sheet all, row 2: Total"):
        validated_counts(1, bad, "all", 2)


def test_preview_and_import_distinguish_source_rows_and_keys(tmp_path, caplog):
    path = workbook(tmp_path, [
        ["2024-01-02", 3, 4], [None, 0, 0], ["1/2/2024", 1, 4],
    ])
    db = tmp_path / "out.db"
    caplog.set_level(logging.INFO, logger="import_excel")
    for preview in (True, False):
        caplog.clear()
        assert import_excel(path, str(db), dry_run=preview) == {"all": 1}
        assert "processed=3 accepted=2 skipped_dates=1 distinct_keys=1 overwritten_duplicates=1" in caplog.text
        if preview:
            assert not db.exists()
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("SELECT date, count FROM uptrend_raw").fetchall() == [("2024-01-02", 1)]


def test_earlier_successful_sheet_remains_committed(tmp_path):
    path = workbook(tmp_path, [["2024-01-02", True, 4]], first_sheet=True)
    db = tmp_path / "partial.db"
    with pytest.raises(ValueError, match="Sheet all, row 2: Count"):
        import_excel(path, str(db))
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("SELECT worksheet, count FROM uptrend_raw").fetchall() == [("sec_technology", 4)]


@pytest.mark.parametrize("field", ["Count", "Total"])
@pytest.mark.parametrize("number", [0, 1])
@pytest.mark.parametrize("preview", [True, False])
def test_boolean_after_equal_integer_is_rejected(tmp_path, field, number, preview):
    def pair(value):
        return (value, 5) if field == "Count" else (0, value)

    path = workbook(tmp_path, [
        ["2024-01-01", *pair(number)],
        ["2024-01-02", *pair(bool(number))],
    ])
    db = tmp_path / "existing.db"
    DBClient(str(db)).upsert_raw_data("2024-01-01", "all", 2, 9)
    before = db.read_bytes()
    with pytest.raises(ValueError, match=f"Sheet all, row 3: {field}"):
        import_excel(path, str(db), dry_run=preview)
    assert db.read_bytes() == before
