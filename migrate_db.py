"""Inspect an existing SQLite store or explicitly upgrade it after backup."""

import argparse
import sqlite3
import sys

from src.db_schema import migrate, preflight


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, help="Existing offline database")
    parser.add_argument("--apply", action="store_true", help="Apply the upgrade (default is read-only)")
    parser.add_argument("--backup", help="New backup file required with --apply")
    args = parser.parse_args(argv)
    if args.apply != bool(args.backup):
        parser.error("--apply and --backup PATH must be used together")
    try:
        result = migrate(args.db, args.backup) if args.apply else preflight(args.db)
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"SQLite schema check failed: {exc}", file=sys.stderr)
        return 1
    print(f"Verified version={result['version']} rows={result['rows']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
