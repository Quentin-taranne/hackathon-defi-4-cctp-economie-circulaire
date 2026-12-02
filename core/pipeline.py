"""End-to-end processing, callable without the UI (P1).

This is the entry point for AGYRE (tier 1) and for a second fictitious file (tier 3).
Contract: docs/CONTRACTS.md §10.
"""
from __future__ import annotations

from pathlib import Path


def process(
    export: str | Path,
    drafter_inputs: str | Path,
    index: str | Path,
    pem_table: str | Path,
) -> dict:
    """AGYRE export + drafter inputs -> "propositions" document.

    Return the JSON envelope shown in examples/propositions.example.json
    (`contract_version`, `source`, `index_clauses`, `genere_le`, `propositions`).
    Propositions come out as `proposee` or `en_attente`: validation belongs to the drafter.
    """
    raise NotImplementedError("P1: to implement")
