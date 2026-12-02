"""Build a fake AGYRE .xlsx export from a fictitious CSV (P1).

Usage:
    python -m core.fake_export examples/export_fictif.csv out/export_fictif.xlsx

The .xlsx is written to a git-ignored location: version the CSV, not the generated file.
Numbers are stored as numbers and codes (postal code, phone) as text, like a real export.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from core.export_reader import EXPORT_COLUMNS, SHEET_NAME

TEXT_COLUMNS = {"Collecteur", "Adresse", "Ville", "Code postal", "Téléphone", "Flux concernés", "Favori"}


def build_fake_xlsx(csv_path: str | Path, xlsx_path: str | Path) -> Path:
    from openpyxl import Workbook

    with open(csv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = SHEET_NAME
    sheet.append(EXPORT_COLUMNS)
    for row in rows:
        sheet.append([row[name] if name in TEXT_COLUMNS else _number(row[name]) for name in EXPORT_COLUMNS])

    xlsx_path = Path(xlsx_path)
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(xlsx_path)
    return xlsx_path


def _number(text: str) -> float | int | None:
    if not text.strip():
        return None
    value = float(text)
    return int(value) if value.is_integer() and "." not in text else value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m core.fake_export", description=__doc__.splitlines()[0])
    parser.add_argument("csv", nargs="?", default="examples/export_fictif.csv")
    parser.add_argument("xlsx", nargs="?", default="out/export_fictif.xlsx")
    args = parser.parse_args(argv)
    print(f"Fake export written to {build_fake_xlsx(args.csv, args.xlsx)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
