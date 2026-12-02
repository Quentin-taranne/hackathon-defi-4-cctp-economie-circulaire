"""Shared CSV writing rules (CONTRACTS §1).

Default: UTF-8, `,` separator, `"` quoting when needed, `\\n` line endings, header first.
`excel=True`: UTF-8 with BOM and `;` separator, so the file opens directly in French Excel.
"""
from __future__ import annotations

import csv
import io
from pathlib import Path


def cell(value) -> str:
    """None -> empty cell (CONTRACTS §1); everything else as text."""
    return "" if value is None else str(value)


def to_csv(columns: list[str], rows: list[dict], excel: bool = False) -> str:
    """Render rows (dicts keyed by column) as CSV text."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";" if excel else ",", lineterminator="\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([cell(row.get(c)) for c in columns])
    return buffer.getvalue()


def write_csv(path: str | Path, columns: list[str], rows: list[dict], excel: bool = False) -> Path:
    """Write the CSV file (creating parent folders); return its path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_csv(columns, rows, excel), encoding="utf-8-sig" if excel else "utf-8", newline="")
    return path
