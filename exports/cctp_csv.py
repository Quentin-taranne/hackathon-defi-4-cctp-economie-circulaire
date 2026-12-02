"""CCTP export as CSV, one file per lot (P2).

Contract: docs/CONTRACTS.md §8 and §8 bis.
- Only `validee` propositions are exported (pending or rejected ones are explained in the tracking file).
- Text = `texte_adapte` if present, otherwise `texte_prerempli`.
- Each clause keeps its reference (fiche, rubrique, URL, date) and its Excel rows / flux / collectors.
- A clause validated for several deposits of the same lot is written once, with all its rows (bonus).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from exports._csv import to_csv, write_csv

CCTP_COLUMNS = [
    "lot",
    "ordre",
    "clause_id",
    "fiche_titre",
    "rubrique",
    "url",
    "date_consultation",
    "lignes_excel",
    "flux",
    "collecteurs",
    "texte",
]
SEPARATOR = " ; "


class ExportError(ValueError):
    """A proposition cannot be exported as is."""


def _strip_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def lot_key(lot: str) -> str:
    """Comparison key for lots: case, accents and spaces ignored."""
    return " ".join(_strip_accents(lot).lower().split())


def lot_filename(lot: str) -> str:
    """`Déconstruction` -> `CCTP_Deconstruction.csv`; `Lot 1 Maçonnerie` -> `CCTP_Lot_1_Maconnerie.csv`."""
    slug = re.sub(r"[^A-Za-z0-9]+", "_", _strip_accents(lot)).strip("_")
    return f"CCTP_{slug or 'sans_lot'}.csv"


def final_text(proposition: dict) -> str:
    """Text that goes into the CCTP (CONTRACTS §8 bis, step 6)."""
    if proposition.get("texte_adapte"):
        return proposition["texte_adapte"]
    if proposition.get("trous_restants"):
        raise ExportError(
            f"Ligne {proposition.get('ligne_excel')} : clause validée avec des champs non remplis "
            f"({', '.join(proposition['trous_restants'])})"
        )
    if not proposition.get("texte_prerempli"):
        raise ExportError(f"Ligne {proposition.get('ligne_excel')} : clause validée sans texte")
    return proposition["texte_prerempli"]


def lots(propositions: list[dict]) -> list[str]:
    """Lots that have at least one validated clause, in order of first appearance."""
    seen: dict[str, str] = {}
    for p in propositions:
        if p.get("statut") == "validee" and p.get("lot"):
            seen.setdefault(lot_key(p["lot"]), p["lot"])
    return list(seen.values())


def _join(values: list) -> str:
    unique = list(dict.fromkeys(str(v) for v in values if v is not None and str(v) != ""))
    return SEPARATOR.join(unique)


def cctp_rows(propositions: list[dict], lot: str) -> list[dict]:
    """Rows of the lot's CCTP: one per validated clause (grouped by text), in Excel row order."""
    key = lot_key(lot)
    groups: dict[tuple, list[dict]] = {}
    for p in propositions:
        if p.get("statut") != "validee" or not p.get("lot") or lot_key(p["lot"]) != key:
            continue
        groups.setdefault((p.get("clause_id"), final_text(p)), []).append(p)

    rows = []
    for (clause_id, text), members in groups.items():
        first = members[0]
        rows.append({
            "lot": lot,
            "clause_id": clause_id,
            "fiche_titre": first.get("fiche_titre"),
            "rubrique": first.get("rubrique"),
            "url": first.get("url"),
            "date_consultation": first.get("date_consultation"),
            "lignes_excel": _join([m.get("ligne_excel") for m in members]),
            "flux": _join([m.get("flux") for m in members]),
            "collecteurs": _join([m.get("collecteur") for m in members]),
            "texte": text,
            "_tri": min(m.get("ligne_excel") or 0 for m in members),
        })
    rows.sort(key=lambda r: r.pop("_tri"))
    for i, row in enumerate(rows, start=1):
        row["ordre"] = i
    return rows


def cctp_csv(propositions: list[dict], lot: str, excel: bool = False) -> str:
    """The lot's CCTP as CSV text (for Streamlit's download button)."""
    return to_csv(CCTP_COLUMNS, cctp_rows(propositions, lot), excel)


def export_csv_by_lot(propositions: list[dict], output_dir: str | Path, excel: bool = False) -> list[Path]:
    """Write one `CCTP_<lot>.csv` per lot with validated clauses; return the created paths."""
    output_dir = Path(output_dir)
    return [
        write_csv(output_dir / lot_filename(lot), CCTP_COLUMNS, cctp_rows(propositions, lot), excel)
        for lot in lots(propositions)
    ]
