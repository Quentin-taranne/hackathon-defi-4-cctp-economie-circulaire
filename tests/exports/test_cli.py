import json
import runpy
import sys

import pytest

from exports.__main__ import export_all, load_propositions, main

from .conftest import EXAMPLES, make

DEMO = str(EXAMPLES / "propositions.example.json")


def test_load_envelope_or_list(tmp_path):
    assert len(load_propositions(DEMO)) == 2
    f = tmp_path / "liste.json"
    f.write_text(json.dumps([make(2)]), encoding="utf-8")
    assert load_propositions(f)[0]["ligne_excel"] == 2


def test_export_all_writes_the_three_kinds(tmp_path):
    names = [p.name for p in export_all(load_propositions(DEMO), tmp_path)]
    assert names == ["CCTP_Deconstruction.csv", "suivi.csv", "matrice.csv"]


def test_main_prints_created_files(tmp_path, capsys):
    assert main([DEMO, "--output", str(tmp_path)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines == [str(tmp_path / n) for n in ("CCTP_Deconstruction.csv", "suivi.csv", "matrice.csv")]


def test_main_excel_option(tmp_path):
    assert main([DEMO, "--output", str(tmp_path), "--excel"]) == 0
    assert (tmp_path / "suivi.csv").read_text(encoding="utf-8-sig").startswith("ligne_excel;")


def test_main_refuses_validated_clause_with_unfilled_fields(tmp_path, capsys):
    f = tmp_path / "p.json"
    f.write_text(json.dumps([make(2, trous_restants=["[x]"])]), encoding="utf-8")
    assert main([str(f), "--output", str(tmp_path / "out")]) == 1
    assert "ERREUR Ligne 2" in capsys.readouterr().err
    assert not (tmp_path / "out" / "suivi.csv").exists()


def test_module_is_executable(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "argv", ["exports", DEMO, "--output", str(tmp_path)])
    sys.modules.pop("exports.__main__", None)
    with pytest.raises(SystemExit) as end:
        runpy.run_module("exports", run_name="__main__")
    assert end.value.code == 0
