"""Acceptance and unit tests for core/ (P1)."""
from __future__ import annotations

import csv
import json

import pytest
from conftest import EXAMPLES_DIR, load_example

from core.cli import main as cli_main
from core.engine import normalize, prefill, propose_clauses, resolve_pem
from core.export_reader import EXPORT_COLUMNS, ExportFormatError, read_export, split_flux
from core.fake_export import build_fake_xlsx
from core.pipeline import process

DRAFTER_FIELDS = {"statut", "motif", "texte_adapte", "decision_redacteur"}


def run_demo():
    return process(
        EXAMPLES_DIR / "export_fictif.csv",
        EXAMPLES_DIR / "redacteur_inputs.example.json",
        EXAMPLES_DIR / "clauses_index.example.json",
        EXAMPLES_DIR / "flux_to_pem.example.json",
    )


def entry(flux="Brique", row=2, favori=False):
    return {"ligne_excel": row, "collecteur": "Collecteur Fictif", "flux": flux,
            "collecteur_infos": {"favori": favori}}


# --- acceptance: demo scenario ----------------------------------------------------------------

def test_reading_csv_gives_expected_flux_entries():
    expected = load_example("flux_entries.example.json")["flux_entries"]
    assert read_export(EXAMPLES_DIR / "export_fictif.csv") == expected


def test_reading_fake_xlsx_gives_same_entries_as_csv(tmp_path):
    xlsx = build_fake_xlsx(EXAMPLES_DIR / "export_fictif.csv", tmp_path / "export.xlsx")
    assert read_export(xlsx) == read_export(EXAMPLES_DIR / "export_fictif.csv")


def test_process_reproduces_demo_scenario():
    expected = {p["ligne_excel"]: p for p in load_example("propositions.example.json")["propositions"]}
    actual = {p["ligne_excel"]: p for p in run_demo()["propositions"]}

    # Every engine field matches the example; only the drafter's decisions differ.
    for row in (2, 3):
        for field, value in actual[row].items():
            if field not in DRAFTER_FIELDS:
                assert value == expected[row][field], (row, field)

    # Row 2 · Brique: careful-removal clause proposed, validation left to the drafter.
    assert actual[2]["statut"] == "proposee"
    assert actual[2]["clause_id"] == "eko-cctp-deconstruction-depose-soignee"
    assert actual[2]["trous_restants"] == []

    # Row 3 · Béton: no strategy -> pending with the standard reason.
    assert actual[3]["statut"] == "en_attente"
    assert actual[3]["clause_id"] is None
    assert actual[3]["motif"] == expected[3]["motif"]


def test_cli_writes_propositions_json(tmp_path):
    code = cli_main([
        "--export", str(EXAMPLES_DIR / "export_fictif.csv"),
        "--inputs", str(EXAMPLES_DIR / "redacteur_inputs.example.json"),
        "--output", str(tmp_path),
    ])
    assert code == 0
    written = json.loads((tmp_path / "propositions.json").read_text(encoding="utf-8"))
    assert [p["statut"] for p in written["propositions"]] == ["proposee", "en_attente"]


# --- export reader ----------------------------------------------------------------------------

@pytest.mark.parametrize("raw", ["Brique, Tuile", "Brique;Tuile", "Brique\nTuile", "Brique | Tuile", " Brique ,, Tuile "])
def test_split_flux_accepts_usual_separators(raw):
    assert split_flux(raw) == ["Brique", "Tuile"]


def test_collector_figures_are_shared_not_split_per_flux():
    entries = [e for e in read_export(EXAMPLES_DIR / "export_fictif.csv") if e["ligne_excel"] == 2]
    assert len(entries) == 3
    assert all(e["collecteur_infos"]["tonnage"] == 18.4 for e in entries)


def test_missing_column_is_reported(tmp_path):
    path = tmp_path / "bad.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow([c for c in EXPORT_COLUMNS if c != "Flux concernés"])
    with pytest.raises(ExportFormatError, match="Flux concernés"):
        read_export(path)


def test_empty_rows_keep_real_row_numbers(tmp_path):
    path = tmp_path / "gaps.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(EXPORT_COLUMNS)
        writer.writerow([""] * 12)
        writer.writerow(["C", "", "", "97410", "", "Béton", "1", "1,5", "2", "", "3", "Non"])
    [only] = read_export(path)
    assert only["ligne_excel"] == 3
    assert only["collecteur_infos"]["tonnage"] == 1.5  # French decimal comma
    assert only["collecteur_infos"]["coordonnees"]["code_postal"] == "97410"


# --- engine -----------------------------------------------------------------------------------

def test_prefill_replaces_markers_and_lists_remaining_ones():
    placeholders = [
        {"marqueur": "[localisation]", "parametre": "localisation", "aide": ""},
        {"marqueur": "[zone de stockage]", "parametre": "zone_stockage", "aide": ""},
    ]
    text, remaining = prefill(
        "Déposer [localisation], stocker dans [zone de stockage].",
        placeholders,
        {"localisation": "au RDC", "zone_stockage": "  "},
    )
    assert text == "Déposer au RDC, stocker dans [zone de stockage]."
    assert remaining == ["[zone de stockage]"]


def test_normalize_ignores_case_accents_and_plural():
    assert normalize("Briques") == normalize("brique")
    assert normalize("Déconstruction") == normalize("deconstruction")


def test_unknown_flux_falls_back_to_all_pem(example_pem_table):
    assert resolve_pem("Laine de roche", example_pem_table) == ("Tous PEM", None, None)


def test_missing_lot_and_strategy_combine_reasons(example_index, example_pem_table):
    p = propose_clauses(entry(row=5), {"lot": None, "strategie": ""}, example_index, example_pem_table)
    assert p["statut"] == "en_attente"
    assert p["motif"] == (
        "Lot non précisé par le rédacteur — voir ligne 5 de l'export ; "
        "Stratégie non précisée par le rédacteur — voir ligne 5 de l'export"
    )


def test_no_matching_passage_is_pending(example_index, example_pem_table):
    p = propose_clauses(entry("Béton", row=3), {"lot": "Lot 11 Peinture", "strategie": "gestion_dechets"},
                        example_index, example_pem_table)
    assert p["statut"] == "en_attente"
    assert p["motif"].startswith("Aucun passage Ekopolis applicable pour « Béton »")


def test_favori_never_lifts_a_pending_status(example_index, example_pem_table):
    p = propose_clauses(entry(favori=True), {"lot": "Déconstruction", "strategie": None},
                        example_index, example_pem_table)
    assert p["statut"] == "en_attente"
    assert any("Favori" in check for check in p["a_verifier"])


def test_concrete_waste_management_selects_concrete_passage(example_index, example_pem_table):
    p = propose_clauses(entry("Béton", row=3), {"lot": "Déconstruction", "strategie": "gestion_dechets"},
                        example_index, example_pem_table)
    assert p["statut"] == "proposee"
    assert p["clause_id"] == "eko-beton-granulats-type1"
    assert p["trous_restants"]  # nothing entered yet: the holes stay visible


def test_unknown_strategy_is_rejected(example_index, example_pem_table):
    with pytest.raises(ValueError):
        propose_clauses(entry(), {"lot": "Déconstruction", "strategie": "recyclage"}, example_index, example_pem_table)
