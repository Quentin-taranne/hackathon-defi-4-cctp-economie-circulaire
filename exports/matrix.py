"""Lots × 9 sorting categories matrix (CONTRACTS §12, extension).

Each cell = number of `validee` propositions for that lot and `categorie_tri`.
Propositions without `categorie_tri` are not counted. A lot outside the standard
vocabulary is added after the standard lots.
"""
from __future__ import annotations

from pathlib import Path

from clausier.validate import CATEGORIES_TRI, LOTS
from exports._csv import to_csv, write_csv
from exports.cctp_csv import lot_key

MATRIX_COLUMNS = ["lot", *CATEGORIES_TRI]


def matrix_rows(propositions: list[dict]) -> list[dict]:
    rows: dict[str, dict] = {lot_key(lot): {"lot": lot, **dict.fromkeys(CATEGORIES_TRI, 0)} for lot in LOTS}
    for p in propositions:
        category = p.get("categorie_tri")
        if p.get("statut") != "validee" or not p.get("lot") or category not in CATEGORIES_TRI:
            continue
        row = rows.setdefault(lot_key(p["lot"]), {"lot": p["lot"], **dict.fromkeys(CATEGORIES_TRI, 0)})
        row[category] += 1
    return list(rows.values())


def matrix_csv(propositions: list[dict], excel: bool = False) -> str:
    return to_csv(MATRIX_COLUMNS, matrix_rows(propositions), excel)


def export_matrix(propositions: list[dict], path: str | Path, excel: bool = False) -> Path:
    return write_csv(path, MATRIX_COLUMNS, matrix_rows(propositions), excel)
