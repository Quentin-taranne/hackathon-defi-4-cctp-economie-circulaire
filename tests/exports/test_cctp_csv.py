import csv
import io

import pytest

from exports.cctp_csv import (
    CCTP_COLUMNS,
    ExportError,
    cctp_csv,
    cctp_rows,
    export_csv_by_lot,
    final_text,
    lot_filename,
    lot_key,
    lots,
)

from .conftest import make


def read(text):
    return list(csv.DictReader(io.StringIO(text)))


@pytest.mark.parametrize(
    "lot, name",
    [
        ("Déconstruction", "CCTP_Deconstruction.csv"),
        ("Lot 1 Maçonnerie", "CCTP_Lot_1_Maconnerie.csv"),
        ("Lot 7 Électricité & ventilation", "CCTP_Lot_7_Electricite_ventilation.csv"),
        ("???", "CCTP_sans_lot.csv"),
    ],
)
def test_lot_filename(lot, name):
    assert lot_filename(lot) == name


def test_lot_key_ignores_case_accents_spaces():
    assert lot_key("  DÉCONSTRUCTION ") == lot_key("deconstruction") == "deconstruction"


def test_demo_lot_contains_line_2_with_its_source(tmp_path, propositions):
    paths = export_csv_by_lot(propositions, tmp_path)
    assert [p.name for p in paths] == ["CCTP_Deconstruction.csv"]
    rows = read(paths[0].read_text(encoding="utf-8"))
    assert len(rows) == 1  # line 3 (Béton) is pending: not in the CCTP
    validated = propositions[0]
    row = rows[0]
    assert list(row) == CCTP_COLUMNS
    assert row["ordre"] == "1" and row["lignes_excel"] == "2" and row["flux"] == "Brique"
    assert (row["clause_id"], row["url"], row["date_consultation"]) == (
        validated["clause_id"], validated["url"], validated["date_consultation"])
    assert row["rubrique"] == validated["rubrique"] and row["fiche_titre"] == validated["fiche_titre"]
    assert row["texte"] == validated["texte_prerempli"]


def test_final_text_prefers_adapted_text():
    assert final_text(make(2, texte_adapte="Retouché", trous_restants=["[x]"])) == "Retouché"
    assert final_text(make(2)) == "Texte pré-rempli."


def test_final_text_refuses_unfilled_or_empty():
    with pytest.raises(ExportError, match=r"Ligne 2 : clause validée avec des champs non remplis \(\[x\], \[y\]\)"):
        final_text(make(2, trous_restants=["[x]", "[y]"]))
    with pytest.raises(ExportError, match="Ligne 5 : clause validée sans texte"):
        final_text(make(5, texte_prerempli=None))


def test_only_validated_and_lots_in_order():
    props = [
        make(2, lot="Curage"),
        make(3, statut="en_attente"),
        make(4, statut="ecartee", lot="Démolition"),
        make(5, lot=None),
        make(6, lot="déconstruction"),
        make(7, lot="Lot 1 Maçonnerie"),
    ]
    assert lots(props) == ["Curage", "déconstruction", "Lot 1 Maçonnerie"]
    assert [r["lignes_excel"] for r in cctp_rows(props, "Déconstruction")] == ["6"]


def test_same_clause_for_several_deposits_is_grouped_sorted_and_numbered():
    props = [
        make(9, clause_id="eko-b", texte_prerempli="Texte B"),
        make(4, flux="Brique", collecteur="A", clause_id="eko-a", texte_prerempli="Texte A"),
        make(2, flux="Briques", collecteur="B", clause_id="eko-a", texte_prerempli="Texte A"),
        make(7, flux="Brique", collecteur="A", clause_id="eko-a", texte_prerempli="Texte A"),
        make(3, clause_id="eko-a", texte_prerempli="Texte A modifié"),
    ]
    rows = cctp_rows(props, "Déconstruction")
    assert [(r["ordre"], r["clause_id"], r["lignes_excel"]) for r in rows] == [
        (1, "eko-a", "4 ; 2 ; 7"),
        (2, "eko-a", "3"),
        (3, "eko-b", "9"),
    ]
    assert rows[0]["flux"] == "Brique ; Briques" and rows[0]["collecteurs"] == "A ; B"


def test_missing_excel_row_sorts_first_and_is_left_empty():
    rows = cctp_rows([make(5), make(None, clause_id="eko-z", texte_prerempli="Z")], "Déconstruction")
    assert [r["lignes_excel"] for r in rows] == ["", "5"]


def test_excel_mode_and_text_for_download(tmp_path):
    texte = cctp_csv([make(2)], "Déconstruction", excel=True)
    assert texte.splitlines()[0] == ";".join(CCTP_COLUMNS)
    assert read(cctp_csv([make(2)], "Déconstruction"))[0]["texte"] == "Texte pré-rempli."
    (path,) = export_csv_by_lot([make(2)], tmp_path, excel=True)
    assert path.read_bytes().startswith("﻿".encode("utf-8"))


def test_multiline_text_survives_csv_round_trip(tmp_path):
    texte = "Ligne 1, avec virgule\n- puce « guillemets »\n\"cité\""
    (path,) = export_csv_by_lot([make(2, texte_prerempli=texte)], tmp_path)
    assert read(path.read_text(encoding="utf-8"))[0]["texte"] == texte


def test_nothing_validated_writes_no_file(tmp_path):
    assert export_csv_by_lot([make(2, statut="en_attente")], tmp_path) == []
