"""Read the "Export" sheet produced by the AGYRE app (P1).

Contract: docs/CONTRACTS.md §3 (columns) and §4 (FluxEntry).
Expected output example: examples/flux_entries.example.json

Rules:
- one FluxEntry per flux and per Excel row; `ligne_excel` is the actual row number (header = 1);
- tonnage, volume and row count belong to the collector, never to a flux;
- "Favori" is kept as information only: it never validates a strategy.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Iterator

# Exact headers of the "Export" sheet (checked against the header row of the real file).
# These are data labels from the source file: they stay in French.
EXPORT_COLUMNS = [
    "Collecteur",
    "Adresse",
    "Ville",
    "Code postal",
    "Téléphone",
    "Flux concernés",
    "Nombre de lignes",
    "Tonnage",
    "Volume",
    "% du total",
    "Distance (km)",
    "Favori",
]

SHEET_NAME = "Export"

# The separator of "Flux concernés" in the real export is still to be confirmed (CONTRACTS §11):
# accept the usual list separators. "/" is excluded on purpose: it can appear inside a label.
FLUX_SEPARATOR = re.compile(r"\s*[,;\n|]\s*")

TRUE_VALUES = {"oui", "yes", "true", "vrai", "1", "x", "✓", "✔", "★", "*"}


class ExportFormatError(ValueError):
    """The file does not look like an AGYRE "Export" sheet."""


def read_export(path: str | Path) -> list[dict]:
    """Read an AGYRE export (.xlsx, sheet "Export", or the example .csv).

    Return a list of FluxEntry (one entry per flux and per Excel row),
    with `ligne_excel` = actual Excel row number (header = 1).
    """
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        rows = _iter_csv_rows(path)
    elif suffix in {".xlsx", ".xlsm"}:
        rows = _iter_xlsx_rows(path)
    else:
        raise ExportFormatError(f"Unsupported file type: {path.name} (expected .xlsx or .csv)")

    entries: list[dict] = []
    header: list[str] | None = None
    for row_number, values in rows:
        if header is None:
            header = [_clean_text(v) or "" for v in values]
            column_index = _map_columns(header)
            continue
        if all(_clean_text(v) is None for v in values):
            continue  # empty row: skip it but keep the numbering of the following rows
        record = {name: (values[i] if i < len(values) else None) for name, i in column_index.items()}
        entries.extend(_to_flux_entries(row_number, record))

    if header is None:
        raise ExportFormatError(f"{path.name} is empty")
    return entries


def split_flux(raw: Any) -> list[str]:
    """Split the multi-valued "Flux concernés" cell into trimmed, non-empty labels."""
    text = _clean_text(raw)
    if text is None:
        return []
    return [label for label in (part.strip() for part in FLUX_SEPARATOR.split(text)) if label]


# --- readers -----------------------------------------------------------------------------------

def _iter_csv_rows(path: Path) -> Iterator[tuple[int, list[Any]]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row_number, values in enumerate(csv.reader(f), start=1):
            yield row_number, values


def _iter_xlsx_rows(path: Path) -> Iterator[tuple[int, list[Any]]]:
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if SHEET_NAME not in workbook.sheetnames:
            raise ExportFormatError(
                f'Sheet "{SHEET_NAME}" not found in {path.name} (sheets: {", ".join(workbook.sheetnames)})'
            )
        sheet = workbook[SHEET_NAME]
        for row_number, values in enumerate(sheet.iter_rows(values_only=True), start=1):
            yield row_number, list(values)
    finally:
        workbook.close()


def _map_columns(header: list[str]) -> dict[str, int]:
    missing = [name for name in EXPORT_COLUMNS if name not in header]
    if missing:
        raise ExportFormatError(
            "Missing column(s) in the Export sheet: " + ", ".join(f'"{name}"' for name in missing)
        )
    return {name: header.index(name) for name in EXPORT_COLUMNS}


# --- conversion --------------------------------------------------------------------------------

def _to_flux_entries(row_number: int, record: dict[str, Any]) -> list[dict]:
    collector = _clean_text(record["Collecteur"]) or ""
    collector_info = {
        "tonnage": _to_float(record["Tonnage"]),
        "volume": _to_float(record["Volume"]),
        "nb_lignes": _to_int(record["Nombre de lignes"]),
        "pourcentage_total": _to_float(record["% du total"]),
        "distance_km": _to_float(record["Distance (km)"]),
        "coordonnees": {
            "adresse": _clean_text(record["Adresse"]),
            "ville": _clean_text(record["Ville"]),
            "code_postal": _to_code(record["Code postal"]),
            "telephone": _to_code(record["Téléphone"]),
        },
        "favori": _to_bool(record["Favori"]),
    }
    return [
        {
            "ligne_excel": row_number,
            "collecteur": collector,
            "flux": flux,
            # Shared by all flux of the row: aggregated per collector, never per flux.
            "collecteur_infos": collector_info,
        }
        for flux in split_flux(record["Flux concernés"])
    ]


def _clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _to_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = _clean_text(value)
    if text is None:
        return None
    text = text.replace(" ", "").replace(" ", "").replace("%", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def _to_int(value: Any) -> int | None:
    number = _to_float(value)
    return None if number is None else int(round(number))


def _to_code(value: Any) -> str | None:
    """Postal codes and phone numbers are identifiers: keep them as strings."""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return _clean_text(value)


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    text = _clean_text(value)
    return text is not None and text.lower() in TRUE_VALUES
