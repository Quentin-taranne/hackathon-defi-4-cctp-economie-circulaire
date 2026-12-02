import json
import runpy
import sys

import pytest

from clausier.validate import CATEGORIES_TRI, main, valider_index, valider_table


def doc(*clauses):
    return {"contract_version": "0.1", "clauses": list(clauses)}


def test_clause_minimale_conforme(clause):
    assert valider_index(doc(clause)) == []


@pytest.mark.parametrize("enveloppe", [None, [], {}, {"clauses": "x"}])
def test_enveloppe_invalide(enveloppe):
    assert valider_index(enveloppe) == ["index : enveloppe invalide (liste « clauses » attendue)"]


def test_enveloppe_sans_version_ni_clause():
    assert valider_index({"clauses": []}) == ["index : contract_version manquant", "index : aucune clause"]


def test_clause_non_objet(clause):
    assert valider_index(doc(clause, "texte")) == ["clause n°1 : objet attendu"]


def test_id_en_double(clause):
    assert valider_index(doc(clause, dict(clause))) == ["eko-test-rubrique : id en double"]


def test_champs_manquants(clause):
    del clause["texte"]
    clause["pem"] = "Briques"
    clause["id"] = ""
    assert valider_index(doc(clause)) == ["clause n°0 : champs manquants ou mal typés : id, texte, pem"]


def erreurs_apres(clause, **modifs):
    clause.update(modifs)
    return valider_index(doc(clause))


@pytest.mark.parametrize(
    "modifs, attendu",
    [
        ({"id": "Eko_test"}, "Eko_test : id non conforme (eko-<fiche>-<rubrique>)"),
        ({"url": "https://example.org/x"}, "eko-test-rubrique : url hors du clausier Ekopolis"),
        ({"date_consultation": "02/12/2026"}, "eko-test-rubrique : date_consultation non ISO 8601"),
        ({"document": "Devis"}, "eko-test-rubrique : document inconnu : 'Devis'"),
        ({"type_travaux": "pose"}, "eko-test-rubrique : type_travaux inconnu : 'pose'"),
        ({"marche": []}, "eko-test-rubrique : marche vide"),
        ({"intervention": ["Démolition"]}, "eko-test-rubrique : valeur inconnue dans intervention : 'Démolition'"),
        ({"pem": ["Brique"]}, "eko-test-rubrique : valeur inconnue dans pem : 'Brique'"),
        ({"strategies": ["recyclage"]}, "eko-test-rubrique : valeur inconnue dans strategies : 'recyclage'"),
        ({"lots": ["Lot 99"]}, "eko-test-rubrique : valeur inconnue dans lots : 'Lot 99'"),
    ],
)
def test_champs_invalides(clause, modifs, attendu):
    assert erreurs_apres(clause, **modifs) == [attendu]


def test_lots_vide_autorise(clause):
    assert erreurs_apres(clause, lots=[]) == []


def test_texte_exemple_et_balises(clause):
    clause["texte"] = "[EXEMPLE – à remplacer] {{HL:x}} " + clause["texte"]
    assert valider_index(doc(clause)) == [
        "eko-test-rubrique : texte d'exemple non remplacé",
        "eko-test-rubrique : balise d'extraction restée dans le texte",
        "eko-test-rubrique : crochets non déclarés dans a_completer : '[EXEMPLE – à remplacer]'",
    ]


def test_trous_invalides(clause):
    clause["a_completer"] = [
        {"marqueur": "[nombre de briques]", "parametre": "Quantité", "aide": ""},
        {"marqueur": "localisation", "parametre": "localisation", "aide": "x"},
        {"marqueur": "[nombre de briques]", "parametre": "quantite", "aide": "x"},
        {"marqueur": "[absent]", "parametre": "absent", "aide": "x"},
    ]
    assert valider_index(doc(clause)) == [
        "eko-test-rubrique : trou '[nombre de briques]' sans aide",
        "eko-test-rubrique : parametre non conforme pour '[nombre de briques]'",
        "eko-test-rubrique : marqueur non conforme : 'localisation'",
        "eko-test-rubrique : marqueur en double : '[nombre de briques]'",
        "eko-test-rubrique : marqueur absent du texte : '[absent]'",
        "eko-test-rubrique : crochets non déclarés dans a_completer : '[localisation]'",
    ]


def test_trou_sans_parametre(clause):
    del clause["a_completer"][1]["parametre"]
    assert valider_index(doc(clause)) == ["eko-test-rubrique : parametre non conforme pour '[localisation]'"]


def test_mentions(clause):
    clause["mentions_territoriales"] = [
        {"acteur": "Plaine Commune", "objet": "x", "portee": "commune"},
        {"acteur": "", "objet": "x", "portee": "fiche"},
        {"acteur": "Plaine Commune", "objet": "x", "portee": "rubrique"},
    ]
    assert valider_index(doc(clause)) == [
        "eko-test-rubrique : portee de mention inconnue : 'commune'",
        "eko-test-rubrique : mention sans acteur ou objet",
        "eko-test-rubrique : mention de portée rubrique sans trou reference_territoriale",
    ]


def test_mention_rubrique_avec_trou(clause):
    clause["texte"] += " Voir [référence territoriale]."
    clause["a_completer"].append({"marqueur": "[référence territoriale]", "parametre": "reference_territoriale", "aide": "x"})
    clause["mentions_territoriales"] = [{"acteur": "Plaine Commune", "objet": "x", "portee": "rubrique"}]
    assert valider_index(doc(clause)) == []


def table_ok(**modifs):
    t = {
        "defaut": "Tous PEM",
        "categories_tri": list(CATEGORIES_TRI),
        "correspondances": [{"flux": "Brique", "pem": "Briques", "categorie_tri": "fraction_minerale"}],
    }
    t.update(modifs)
    return t


def test_table_conforme():
    assert valider_table(table_ok()) == []


@pytest.mark.parametrize("enveloppe", [None, {}, {"correspondances": {}}])
def test_table_enveloppe_invalide(enveloppe):
    assert valider_table(enveloppe) == ["table : enveloppe invalide (liste « correspondances » attendue)"]


def test_table_erreurs():
    t = table_ok(
        defaut="Béton",
        categories_tri=["bois"],
        correspondances=[
            {"flux": "Brique", "pem": "Briques", "categorie_tri": "fraction_minerale"},
            {"flux": " briques", "pem": "Briques", "categorie_tri": None},
            {"flux": "", "pem": "Briques"},
            {"flux": "Tôle", "pem": "Acier", "categorie_tri": "ferraille"},
        ],
    )
    assert valider_table(t) == [
        "table : defaut doit valoir « Tous PEM »",
        "table : categories_tri doit lister les 9 catégories dans l'ordre",
        "table : flux en double après normalisation : ' briques'",
        "table : correspondance sans flux",
        "table : PEM inconnu pour 'Tôle' : 'Acier'",
        "table : categorie_tri inconnue pour 'Tôle' : 'ferraille'",
    ]


def test_main_ok_sur_les_fichiers_du_depot(capsys):
    assert main([]) == 0
    assert capsys.readouterr().out.startswith("OK : ")


def test_main_erreur_sur_l_index_d_exemple(capsys):
    assert main(["examples/clauses_index.example.json", "examples/flux_to_pem.example.json"]) == 1
    sortie = capsys.readouterr().out
    assert "texte d'exemple non remplacé" in sortie and sortie.rstrip().endswith("erreur(s).")


def test_main_lit_argv_et_module_executable(monkeypatch, tmp_path, capsys):
    index = tmp_path / "index.json"
    index.write_text(json.dumps({"clauses": []}), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["validate", str(index)])
    assert main() == 1
    monkeypatch.setattr(sys, "argv", ["validate"])
    sys.modules.pop("clausier.validate", None)
    with pytest.raises(SystemExit) as fin:
        runpy.run_module("clausier.validate", run_name="__main__")
    assert fin.value.code == 0
