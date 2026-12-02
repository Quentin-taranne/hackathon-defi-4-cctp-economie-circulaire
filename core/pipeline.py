"""End-to-end processing, callable without the UI (P1).

This is the entry point for AGYRE (tier 1) and for a second fictitious file (tier 3).
Contract: docs/CONTRACTS.md §10.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from core.engine import normalize, propose_clauses
from core.export_reader import SHEET_NAME, read_export
from core.project import resolve_project

CONTRACT_VERSION = "0.2"


def process(
    export: str | Path,
    drafter_inputs: str | Path | dict | list,
    index: str | Path | dict | list,
    pem_table: str | Path | dict,
    project: str | Path | dict | None = None,
) -> dict:
    """AGYRE export + drafter inputs -> "propositions" document.

    Return the JSON envelope shown in examples/propositions.example.json
    (`contract_version`, `source`, `index_clauses`, `genere_le`, `propositions`).
    Propositions come out as `proposee` or `en_attente`: validation belongs to the drafter.

    `drafter_inputs`, `index`, `pem_table` and `project` accept a path or an already loaded object
    (envelope or bare list), so the UI can call this without writing files.
    `project` is the ContexteProjet (CONTRACTS §13.1); without it, the v0.1 defaults apply.
    """
    entries = read_export(export)
    inputs = _unwrap(_load(drafter_inputs), "redacteur_inputs")
    clauses = _unwrap(_load(index), "clauses")
    table = _load(pem_table)
    context = resolve_project(_load(project))

    propositions = [
        propose_clauses(_find_entry(entries, item), item, clauses, table, context, entries) for item in inputs
    ]

    return {
        "contract_version": CONTRACT_VERSION,
        "source": {"fichier": Path(export).name, "feuille": SHEET_NAME},
        "index_clauses": Path(index).name if isinstance(index, (str, Path)) else None,
        "genere_le": datetime.now().astimezone().isoformat(timespec="seconds"),
        "projet": context,
        "propositions": propositions,
    }


def _find_entry(entries: list[dict], drafter_input: dict) -> dict:
    """Find the FluxEntry the drafter's input refers to (same Excel row, same flux label)."""
    row, flux = drafter_input["ligne_excel"], drafter_input["flux"]
    for entry in entries:
        if entry["ligne_excel"] == row and normalize(entry["flux"]) == normalize(flux):
            return entry
    raise ValueError(f"No flux « {flux} » at row {row} of the export")


def _load(source: Any) -> Any:
    if isinstance(source, (str, Path)):
        return json.loads(Path(source).read_text(encoding="utf-8"))
    return source


def _unwrap(data: Any, key: str) -> list:
    return data[key] if isinstance(data, dict) else data
