"""Validate Excel Count/Total cells before any pandas numeric conversion."""

import re
from decimal import Decimal

from src.db_client import DBClient


def _count_cell(value, field: str) -> int:
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValueError(f"{field} is missing")
        if not re.fullmatch(r"[+-]?[0-9]+(?:\.0+)?", text):
            raise ValueError(f"{field} must be integer text or a whole number")
        # Bypass floats, including for text larger than 2**53 or ending in .0.
        number = Decimal(text)
        if not -(2**63) <= number <= 2**63 - 1:
            raise ValueError(f"{field} is outside SQLite's signed 64-bit integer range")
        return int(number)
    return DBClient._coerce_whole_number(value, field)


def validated_counts(count, total, sheet: str, row: int) -> tuple[int, int]:
    """Validate source types and bounds with the original Excel row number."""
    try:
        count = _count_cell(count, "Count")
        total = _count_cell(total, "Total")
        if not 0 <= count <= total:
            raise ValueError("expected 0 <= Count <= Total")
    except ValueError as exc:
        raise ValueError(f"Sheet {sheet}, row {row}: {exc}") from None
    return count, total
