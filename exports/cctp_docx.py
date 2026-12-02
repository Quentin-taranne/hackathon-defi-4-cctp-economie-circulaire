"""DOCX export, one file per lot (P2).

Contract: docs/CONTRACTS.md §8 and §8 bis.
Only `validee` propositions are exported; text = `texte_adapte` if present,
otherwise `texte_prerempli`; each clause carries its reference (fiche, rubrique, URL, date)
and its Excel rows / flux.
"""
from __future__ import annotations

from pathlib import Path


def export_docx_by_lot(propositions: list[dict], output_dir: str | Path) -> list[Path]:
    """Write one `CCTP_<lot>.docx` per lot; return the created paths."""
    raise NotImplementedError("P2: to implement")
