"""Acceptance tests for core/ (P1).

Marked xfail while the function raises NotImplementedError: they turn into XPASS
once it is implemented correctly. Remove the marker at that point.
"""
from __future__ import annotations

import pytest
from conftest import EXAMPLES_DIR, load_example

from core.engine import prefill
from core.export_reader import read_export
from core.pipeline import process

todo = pytest.mark.xfail(raises=NotImplementedError, reason="P1: to implement")


@todo
def test_reading_csv_gives_expected_flux_entries():
    expected = load_example("flux_entries.example.json")["flux_entries"]
    assert read_export(EXAMPLES_DIR / "export_fictif.csv") == expected


@todo
def test_prefill_replaces_markers_and_lists_remaining_ones():
    placeholders = [
        {"marqueur": "[localisation]", "parametre": "localisation", "aide": ""},
        {"marqueur": "[zone de stockage]", "parametre": "zone_stockage", "aide": ""},
    ]
    text, remaining = prefill(
        "Déposer [localisation], stocker dans [zone de stockage].",
        placeholders,
        {"localisation": "au RDC"},
    )
    assert text == "Déposer au RDC, stocker dans [zone de stockage]."
    assert remaining == ["[zone de stockage]"]


@todo
def test_process_reproduces_demo_scenario():
    result = process(
        EXAMPLES_DIR / "export_fictif.csv",
        EXAMPLES_DIR / "redacteur_inputs.example.json",
        EXAMPLES_DIR / "clauses_index.example.json",
        EXAMPLES_DIR / "flux_to_pem.example.json",
    )
    expected = {p["ligne_excel"]: p for p in load_example("propositions.example.json")["propositions"]}
    actual = {p["ligne_excel"]: p for p in result["propositions"]}

    # Row 2 · Brique: careful-removal clause proposed, prefilled text with no remaining hole.
    row2 = actual[2]
    assert row2["statut"] == "proposee"  # validation belongs to the drafter
    for field in ("collecteur", "flux", "lot", "strategie", "clause_id", "url",
                  "texte_source", "texte_prerempli", "trous_restants", "categorie_tri"):
        assert row2[field] == expected[2][field], field

    # Row 3 · Béton: no strategy -> pending with the standard reason.
    row3 = actual[3]
    assert row3["statut"] == "en_attente"
    assert row3["clause_id"] is None
    assert row3["motif"] == expected[3]["motif"]
