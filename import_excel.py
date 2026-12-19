"""Excel to SQLite import tool for uptrend dashboard."""

import argparse
import logging
from typing import Dict, List, Optional

import pandas as pd

from src.constants import VALID_WORKSHEETS
from src.db_client import DBClient
from src.excel_counts import validated_counts

logger = logging.getLogger(__name__)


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
    # Keep Excel cell types and numeric text intact until field-specific validation.
    all_sheets = pd.read_excel(
        filepath, sheet_name=None, engine="openpyxl", dtype=object, keep_default_na=False,
    )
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

        df = df[["Date", "Count", "Total"]].copy()

        processed = len(df)
        # Missing counts on a dated observation must reach strict validation.
        df = df.dropna(subset=["Date"])
        df = df[df["Date"].astype(str).str.strip() != ""]

        # Convert dates to YYYY-MM-DD
        df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=False, errors="coerce")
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
