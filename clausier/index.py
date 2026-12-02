"""Load the clause index and the flux -> PEM table (P2).

Contract: docs/CONTRACTS.md §5 (Clause) and §6 (flux -> PEM and sorting category table).
Real index expected in clausier/data/; falls back to the files in examples/.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX = ROOT / "clausier" / "data" / "clauses_index.json"
DEFAULT_PEM_TABLE = ROOT / "clausier" / "data" / "flux_to_pem.json"
EXAMPLE_INDEX = ROOT / "examples" / "clauses_index.example.json"
EXAMPLE_PEM_TABLE = ROOT / "examples" / "flux_to_pem.example.json"


def load_index(path: str | Path | None = None) -> list[dict]:
    """Return the list of Clause in the index."""
    raise NotImplementedError("P2: to implement (CONTRACTS §5)")


def load_pem_table(path: str | Path | None = None) -> dict:
    """Return the flux -> PEM and sorting category table."""
    raise NotImplementedError("P2: to implement (CONTRACTS §6)")
