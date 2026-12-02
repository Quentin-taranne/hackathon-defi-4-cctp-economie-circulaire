from exports.tracking import TRACKING_COLUMNS, export_tracking, tracking_csv, tracking_rows

from .conftest import EXAMPLES, make


def test_file_identical_to_example(tmp_path, propositions):
    path = export_tracking(propositions, tmp_path / "sub" / "suivi.csv")
    assert path.read_bytes() == (EXAMPLES / "suivi.example.csv").read_bytes()


def test_text_for_download_identical_to_example(propositions):
    assert tracking_csv(propositions) == (EXAMPLES / "suivi.example.csv").read_text(encoding="utf-8")


def test_one_row_per_proposition_whatever_the_status():
    props = [make(2), make(3, statut="ecartee", motif="Hors budget"), make(4, statut="proposee")]
    rows = tracking_rows(props)
    assert [r["ligne_excel"] for r in rows] == [2, 3, 4]
    assert list(rows[0]) == TRACKING_COLUMNS


def test_reason_engine_first_then_drafter_then_empty():
    props = [
        make(2, motif="Motif moteur", decision_redacteur={"motif": "Motif rédacteur"}),
        make(3, motif=None, decision_redacteur={"motif": "Motif rédacteur"}),
        make(4, motif=None, decision_redacteur=None),
    ]
    assert [r["motif"] for r in tracking_rows(props)] == ["Motif moteur", "Motif rédacteur", None]


def test_none_becomes_empty_cell_and_excel_mode(tmp_path):
    p = make(3, lot=None, strategie=None, clause_id=None)
    texte = tracking_csv([p])
    assert texte.splitlines()[1].startswith("3,Collecteur 3,Brique,,,,")
    excel = tracking_csv([p], excel=True)
    assert excel.splitlines()[0] == ";".join(TRACKING_COLUMNS)
    path = export_tracking([p], tmp_path / "suivi.csv", excel=True)
    assert path.read_bytes().startswith("﻿".encode("utf-8"))
