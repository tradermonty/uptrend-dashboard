"""Issue #31: test actual Excel date cell types before any SQLite writes."""

import sqlite3
from contextlib import closing
from datetime import date, datetime

import pytest
from openpyxl import Workbook, load_workbook
from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900

from import_excel import import_excel
from src.db_client import DBClient


def make_book(tmp_path, days, epoch=CALENDAR_WINDOWS_1900):
    book = Workbook()
    book.epoch = epoch
    sheet = book.active
    sheet.title = "all"
    sheet.append(["Date", "Count", "Total"])
    for index, day in enumerate(days):
        sheet.append([day, 100 + 10 * index, 500])
    path = tmp_path / "source.xlsx"
    book.save(path)
    return path


def test_unformatted_dates_cannot_create_a_1970_record(tmp_path, mocker):
    source = make_book(tmp_path, [45292, 45293, 45294])
    db = tmp_path / "must-not-exist.db"
    client = mocker.patch("import_excel.DBClient", side_effect=AssertionError("DB opened"))
    for preview in (True, False):
        with pytest.raises(ValueError, match="Sheet all, row 2: invalid Date"):
            import_excel(source, str(db), dry_run=preview)
    client.assert_not_called()
    assert not db.exists()


@pytest.mark.parametrize("epoch", [CALENDAR_WINDOWS_1900, CALENDAR_MAC_1904])
@pytest.mark.parametrize("bad", [45292, 43830, 45292.5, True, False, "45292"])
def test_mixed_date_sheet_fails_before_any_upsert(tmp_path, epoch, bad):
    source = make_book(tmp_path, ["2024-01-01", None, bad], epoch)
    db = tmp_path / "existing.db"
    DBClient(str(db)).upsert_raw_data("2024-01-01", "all", 7, 13)
    before = db.read_bytes()
    for preview in (True, False):
        with pytest.raises(ValueError, match="Sheet all, row 4: invalid Date.*date-formatted"):
            import_excel(source, str(db), dry_run=preview)
        assert db.read_bytes() == before


@pytest.mark.parametrize("epoch", [CALENDAR_WINDOWS_1900, CALENDAR_MAC_1904])
def test_supported_calendar_dates_and_duplicate_warning(tmp_path, caplog, epoch):
    source = make_book(tmp_path, [
        date(2024, 1, 1), datetime(2024, 1, 2, 18, 30),
        "2024-01-03", "1/4/2024", "2024-01-02T21:00:00",
    ], epoch)
    db = tmp_path / "calendar.db"
    for preview in (True, False):
        caplog.clear()
        import_excel(source, str(db), dry_run=preview)
        assert "row 6: duplicate Date 2024-01-02 (first row 3)" in caplog.text
        if preview:
            assert not db.exists()
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("SELECT date,count FROM uptrend_raw ORDER BY date").fetchall() == [
            ("2024-01-01", 100), ("2024-01-02", 140),
            ("2024-01-03", 120), ("2024-01-04", 130),
        ]


def test_invalid_text_is_skipped_with_source_row(tmp_path, caplog):
    source = make_book(tmp_path, ["2/30/2024", "2024-02-29"])
    assert import_excel(source, str(tmp_path / "calendar.db"), dry_run=True) == {"all": 1}
    assert "Sheet all, row 2: skipping invalid Date text" in caplog.text


@pytest.mark.parametrize("cell", ["B3", "C3"])
@pytest.mark.parametrize("preview", [True, False])
def test_excel_error_cannot_hide_raw_date(tmp_path, cell, preview):
    source = make_book(tmp_path, ["2024-01-01", 45292])
    book = load_workbook(source)
    book.active[cell] = "#DIV/0!"
    assert book.active[cell].data_type == "e"
    book.save(source)
    db = tmp_path / "existing.db"
    DBClient(str(db)).upsert_raw_data("2024-01-01", "all", 7, 13)
    before = db.read_bytes()
    with pytest.raises(ValueError, match="Sheet all, row 3: invalid Date"):
        import_excel(source, str(db), dry_run=preview)
    assert db.read_bytes() == before
