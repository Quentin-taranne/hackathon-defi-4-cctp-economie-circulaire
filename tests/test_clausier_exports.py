"""Acceptance tests for clausier/ and exports/ (P2).

Marked xfail while the function raises NotImplementedError; remove the marker once implemented.
"""
from __future__ import annotations

import pytest
from conftest import EXAMPLES_DIR, load_example

from clausier.index import EXAMPLE_INDEX, EXAMPLE_PEM_TABLE, load_index, load_pem_table
from exports.cctp_docx import export_docx_by_lot
from exports.tracking import export_tracking

todo = pytest.mark.xfail(raises=NotImplementedError, reason="P2: to implement")


@todo
def test_load_example_index_and_pem_table():
    assert load_index(EXAMPLE_INDEX) == load_example("clauses_index.example.json")["clauses"]
    assert load_pem_table(EXAMPLE_PEM_TABLE) == load_example("flux_to_pem.example.json")


@todo
def test_tracking_matches_example(tmp_path, example_propositions):
    path = export_tracking(example_propositions, tmp_path / "suivi.csv")
    expected = (EXAMPLES_DIR / "suivi.example.csv").read_text(encoding="utf-8")
    assert path.read_text(encoding="utf-8") == expected


@todo
def test_lot_docx_contains_validated_clause_and_its_source(tmp_path, example_propositions):
    from docx import Document

    paths = export_docx_by_lot(example_propositions, tmp_path)
    assert [p.name for p in paths] == ["CCTP_Deconstruction.docx"]

    text = "\n".join(paragraph.text for paragraph in Document(paths[0]).paragraphs)
    validated = next(p for p in example_propositions if p["statut"] == "validee")
    assert validated["url"] in text
    assert text.count(validated["texte_prerempli"]) == 1
