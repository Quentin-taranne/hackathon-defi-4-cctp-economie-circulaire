"""Tracking CSV file, "suivi" (P2).

Contract: docs/CONTRACTS.md §9. One row per proposition, whatever its status.
Expected example: examples/suivi.example.csv
"""
from __future__ import annotations

from pathlib import Path

from exports._csv import to_csv, write_csv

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


def tracking_rows(propositions: list[dict]) -> list[dict]:
    """One row per proposition, in input order.

    `motif` = the proposition's reason (engine) if any, otherwise the drafter's decision reason.
    """
    rows = []
    for p in propositions:
        row = {c: p.get(c) for c in TRACKING_COLUMNS}
        decision = p.get("decision_redacteur") or {}
        row["motif"] = p.get("motif") or decision.get("motif")
        rows.append(row)
    return rows


def tracking_csv(propositions: list[dict], excel: bool = False) -> str:
    """Tracking CSV as text (for Streamlit's download button)."""
    return to_csv(TRACKING_COLUMNS, tracking_rows(propositions), excel)


def export_tracking(propositions: list[dict], path: str | Path, excel: bool = False) -> Path:
    """Write the tracking CSV (UTF-8, `,` separator, `\\n` line endings); return its path."""
    return write_csv(path, TRACKING_COLUMNS, tracking_rows(propositions), excel)
