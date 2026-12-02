"""Tracking CSV file, "suivi" (P2).

Contract: docs/CONTRACTS.md §9. One row per proposition, whatever its status.
Expected example: examples/suivi.example.csv
"""
from __future__ import annotations

from pathlib import Path

# Contract column names (data): they stay as defined in CONTRACTS.md.
TRACKING_COLUMNS = [
    "ligne_excel",
    "collecteur",
    "flux",
    "lot",
    "strategie",
    "clause_id",
    "fiche_titre",
    "rubrique",
    "url",
    "date_consultation",
    "statut",
    "motif",
]


def export_tracking(propositions: list[dict], path: str | Path) -> Path:
    """Write the tracking CSV (UTF-8, `,` separator, `\\n` line endings); return its path."""
    raise NotImplementedError("P2: to implement (CONTRACTS §9)")
