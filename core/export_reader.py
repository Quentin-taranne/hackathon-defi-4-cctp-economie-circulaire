"""Read the "Export" sheet produced by the AGYRE app (P1).

Contract: docs/CONTRACTS.md §3 (columns) and §4 (FluxEntry).
Expected output example: examples/flux_entries.example.json
"""
from __future__ import annotations

from pathlib import Path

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


def read_export(path: str | Path) -> list[dict]:
    """Read an AGYRE export (.xlsx, sheet "Export", or the example .csv).

    Return a list of FluxEntry (one entry per flux and per Excel row),
    with `ligne_excel` = actual Excel row number (header = 1).
    """
    raise NotImplementedError("P1: to implement (CONTRACTS §3-4)")
