"""End-to-end test: fictitious export -> core (real clause index) -> drafter decision -> CSV exports.

Runs the demo scenario of docs/DEMO.md on the real index built by the clausier team.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone

from conftest import EXAMPLES_DIR

from clausier.index import INDEX_PATH, PEM_TABLE_PATH, load_index
from core.decisions import apply_decision
from core.fake_export import build_fake_xlsx
from core.pipeline import process
from exports.__main__ import export_all

NOW = datetime(2026, 12, 2, 11, 40, tzinfo=timezone.utc)


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_demo_scenario_end_to_end_with_real_index(tmp_path):
    export = build_fake_xlsx(EXAMPLES_DIR / "export_fictif.csv", tmp_path / "export.xlsx")
    result = process(export, EXAMPLES_DIR / "redacteur_inputs.example.json", INDEX_PATH, PEM_TABLE_PATH)
    by_row = {p["ligne_excel"]: p for p in result["propositions"]}

    # Row 2 · Brique: careful removal from the deconstruction CCTP fiche, every hole filled.
    brick = by_row[2]
    assert brick["statut"] == "proposee"
    assert brick["clause_id"] == "eko-cctp-deconstruction-depose-soignee"
    assert brick["trous_restants"] == []
    assert "[" not in brick["texte_prerempli"]
    assert brick["alertes_territoriales"]  # Plaine Commune reference to adapt

    # Row 3 · Béton: strategy left open -> pending, with candidates to help the drafter.
    concrete = by_row[3]
    assert concrete["statut"] == "en_attente"
    assert concrete["motif"] == "Stratégie non précisée par le rédacteur — voir ligne 3 de l'export"
    assert any(c.startswith("eko-beton-") for c in concrete["candidats_alternatifs"])

    # The drafter validates row 2 without editing the text.
    propositions = [apply_decision(brick, "validee", now=NOW), concrete]
    paths = {p.name: p for p in export_all(propositions, tmp_path / "out")}
    assert set(paths) == {"CCTP_Deconstruction.csv", "suivi.csv", "matrice.csv"}

    [cctp] = read_rows(paths["CCTP_Deconstruction.csv"])
    clause = next(c for c in load_index() if c["id"] == brick["clause_id"])
    assert cctp["texte"] == brick["texte_prerempli"]
    assert cctp["url"] == clause["url"]
    assert cctp["lignes_excel"] == "2"

    tracking = {int(r["ligne_excel"]): r for r in read_rows(paths["suivi.csv"])}
    assert tracking[2]["statut"] == "validee" and tracking[2]["url"] == clause["url"]
    assert tracking[3]["statut"] == "en_attente" and tracking[3]["motif"] == concrete["motif"]

    matrix = {r["lot"]: r for r in read_rows(paths["matrice.csv"])}
    assert matrix["Déconstruction"]["fraction_minerale"] == "1"


def test_every_fictitious_flux_gets_a_proposition_with_real_index():
    """No crash and a valid status for every flux of the fictitious export."""
    from core.engine import propose_clauses
    from core.export_reader import read_export

    from clausier.index import load_pem_table

    index, table = load_index(), load_pem_table()
    for entry in read_export(EXAMPLES_DIR / "export_fictif.csv"):
        for strategy in ("reemploi", "reconditionnement", "gestion_dechets"):
            p = propose_clauses(entry, {"lot": "Déconstruction", "strategie": strategy}, index, table)
            assert p["statut"] in {"proposee", "en_attente"}
            assert (p["clause_id"] is None) == (p["statut"] == "en_attente")
