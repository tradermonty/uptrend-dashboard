"""Excel to SQLite import tool for uptrend dashboard."""

import argparse
from contextlib import closing
import logging
import re
from datetime import date, datetime
from typing import Dict, List, Optional

import pandas as pd
from openpyxl import load_workbook

from src.constants import VALID_WORKSHEETS
from src.db_client import DBClient
from src.excel_counts import validated_counts

logger = logging.getLogger(__name__)


def _read_sheets(filepath):
    """Avoid pandas Excel parsing that can coalesce True/False with 1/0."""
    frames = {}
    with closing(load_workbook(filepath, read_only=True, data_only=True, keep_links=False)) as book:
        for sheet in book.worksheets:
            sheet.reset_dimensions()
            rows = sheet.iter_rows(values_only=True)
            header = next(rows, ())
            # Keep the first occurrence of each field, including on ragged rows.
            positions = {
                name: header.index(name)
                for name in ("Date", "Count", "Total") if name in header
            }
            columns = {name: [] for name in positions}
            for row in rows:
                for name, index in positions.items():
                    columns[name].append(row[index] if index < len(row) else None)
            frames[sheet.title] = pd.DataFrame(columns, dtype=object)
    return frames


def import_excel(
    filepath: str,
    db_path: str = "data/uptrend.db",
    sheets: Optional[List[str]] = None,
    dry_run: bool = False,
) -> Dict[str, int]:
    """Import Excel file into SQLite database.

    Args:
        filepath: Path to the Excel file.
        db_path: Path to the SQLite database.
        sheets: List of sheet names to import. If None, imports all valid sheets.
        dry_run: If True, count rows but don't write to DB.

    Returns:
        Distinct worksheet/date keys written (or projected) per sheet.
        Validation errors stop the import before writing that sheet. Earlier
        successful sheets remain committed.
    """
    all_sheets = _read_sheets(filepath)
    client = None
    result = {}

    for sheet_name, df in all_sheets.items():
        if sheet_name not in VALID_WORKSHEETS:
            logger.warning("Skipping unknown sheet: %s", sheet_name)
            continue

        if sheets is not None and sheet_name not in sheets:
            continue

        # Extract required columns
        if "Date" not in df.columns or "Count" not in df.columns or "Total" not in df.columns:
            logger.warning("Sheet %s missing required columns, skipping", sheet_name)
            continue

        processed = len(df)
        df = df[["Date", "Count", "Total"]].copy()

        # Count/Total errors must not hide an unsupported date.
        df = df.dropna(subset=["Date"])
        df = df[df["Date"].astype(str).str.strip() != ""]

        # Validate the original cells before timestamp conversion.
        df["Date"] = _calendar_dates(df["Date"], sheet_name)
        df = df.dropna(subset=["Date"])

        # Validate every dated row (even one superseded by a later duplicate)
        # before opening the database or converting to a fixed-width dtype.
        rows = {}
        for index, day, count, total in df.itertuples(name=None):
            count, total = validated_counts(count, total, sheet_name, index + 2)
            rows[day.strftime("%Y-%m-%d")] = (count, total)

        result[sheet_name] = len(rows)
        if not dry_run and rows:
            bulk_df = pd.DataFrame({
                "date": list(rows),
                "worksheet": sheet_name,
                "count": [pair[0] for pair in rows.values()],
                "total": [pair[1] for pair in rows.values()],
            })
            if client is None:
                client = DBClient(db_path)
            client.upsert_bulk(bulk_df)

        logger.info(
            "Sheet %s (%s): processed=%d accepted=%d skipped_dates=%d "
            "distinct_keys=%d overwritten_duplicates=%d",
            sheet_name, "preview" if dry_run else "import",
            processed, len(df), processed - len(df), len(rows), len(df) - len(rows),
        )

    return result


def _calendar_dates(values: pd.Series, sheet: str) -> pd.Series:
    """Normalize calendar dates without interpreting a raw number as a timestamp."""
    days = []
    first_row = {}
    for index, value in values.items():
        row = index + 2
        if isinstance(value, date):
            # Includes datetimes decoded from genuine Excel date cells by openpyxl.
            day = value.date() if isinstance(value, datetime) else value
        elif not isinstance(value, str) or re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value.strip()):
            raise ValueError(
                f"Sheet {sheet}, row {row}: invalid Date. Use a date-formatted Excel cell "
                "or YYYY-MM-DD / M/D/YYYY text. Raw serial numbers and booleans are unsupported."
            )
        else:
            text = value.strip()
            try:
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:[T ].+)?", text):
                    day = datetime.fromisoformat(text).date()
                else:
                    day = datetime.strptime(text, "%m/%d/%Y").date()
            except ValueError:
                logger.warning("Sheet %s, row %d: skipping invalid Date text", sheet, row)
                days.append(None)
                continue
        if day in first_row:
            logger.warning(
                "Sheet %s, row %d: duplicate Date %s (first row %d). Last accepted row wins.",
                sheet, row, day, first_row[day],
            )
        else:
            first_row[day] = row
        days.append(day)
    return pd.to_datetime(pd.Series(days, index=values.index, dtype=object))


def main():
    parser = argparse.ArgumentParser(description="Import Excel data into SQLite")
    parser.add_argument("filepath", help="Path to Excel file")
    parser.add_argument("--db", default="data/uptrend.db", help="Database path")
    parser.add_argument("--sheet", action="append", dest="sheets", help="Sheet name to import (repeatable)")
    parser.add_argument("--dry-run", action="store_true", help="Validate and count distinct keys without writing")

    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    try:
        result = import_excel(args.filepath, db_path=args.db, sheets=args.sheets, dry_run=args.dry_run)
    except ValueError as exc:
        parser.exit(1, f"Import failed: {exc}\n")

    print("\nImport Summary:")
    total = 0
    for sheet, count in result.items():
        print(f"  {sheet}: {count} distinct keys")
        total += count
    print(f"  Total: {total} distinct keys")
    if args.dry_run:
        print("  (Dry run - no data written)")


if __name__ == "__main__":
    main()
