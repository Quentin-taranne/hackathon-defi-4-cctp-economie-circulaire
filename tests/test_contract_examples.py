"""Contract tests: the files in examples/ are consistent with each other.

Keep them green: any format change (CONTRACTS.md) must update the examples too.
"""
from __future__ import annotations

import csv

from conftest import EXAMPLES_DIR, load_example

from core.export_reader import EXPORT_COLUMNS
from exports.tracking import TRACKING_COLUMNS


def read_csv(name: str) -> list[list[str]]:
    with open(EXAMPLES_DIR / name, encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def test_fictitious_export_has_12_columns_and_7_collectors():
    rows = read_csv("export_fictif.csv")
    assert rows[0] == EXPORT_COLUMNS
    assert len(rows) == 8
    assert all(len(row) == 12 for row in rows)


def test_single_clause_example_is_in_index(example_index):
    assert load_example("clause.example.json") in example_index


def test_every_placeholder_appears_in_its_text(example_index):
    for clause in example_index:
        for placeholder in clause["a_completer"]:
            assert placeholder["marqueur"] in clause["texte"], (clause["id"], placeholder["marqueur"])


def test_pem_table_covers_every_fictitious_flux(example_pem_table):
    table_flux = {c["flux"] for c in example_pem_table["correspondances"]}
    export_flux = {e["flux"] for e in load_example("flux_entries.example.json")["flux_entries"]}
    assert export_flux <= table_flux
    categories = set(example_pem_table["categories_tri"]) | {None}
    assert all(c["categorie_tri"] in categories for c in example_pem_table["correspondances"])


def test_propositions_carry_their_clause_source(example_index, example_propositions):
    by_id = {c["id"]: c for c in example_index}
    for p in example_propositions:
        if p["clause_id"] is None:
            assert p["statut"] == "en_attente" and p["motif"]
            continue
        clause = by_id[p["clause_id"]]
        for field in ("fiche_titre", "rubrique", "url", "date_consultation"):
            assert p[field] == clause[field]
        assert p["texte_source"] == clause["texte"]
        for alternative in p.get("candidats_alternatifs", []):
            assert alternative in by_id


def test_tracking_matches_propositions(example_propositions):
    rows = read_csv("suivi.example.csv")
    assert rows[0] == TRACKING_COLUMNS
    for row, p in zip(rows[1:], example_propositions):
        assert int(row[0]) == p["ligne_excel"]
        assert row[10] == p["statut"]
        expected_reason = p["motif"] or (p["decision_redacteur"] or {}).get("motif") or ""
        assert row[11] == expected_reason
