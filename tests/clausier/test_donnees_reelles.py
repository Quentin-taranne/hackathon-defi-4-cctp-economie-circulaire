"""Contrôles sur l'index réel et la table livrés dans clausier/."""

import json
from pathlib import Path

import pytest

from clausier import clause_par_id, clauses_pour_flux, completer_texte, pem_du_flux
from clausier.validate import valider_index, valider_table

RACINE = Path(__file__).resolve().parents[2]
EXEMPLE = json.loads((RACINE / "examples/clauses_index.example.json").read_text(encoding="utf-8"))
PROPOSITIONS = json.loads((RACINE / "examples/propositions.example.json").read_text(encoding="utf-8"))
FICHES = {
    "https://www.ekopolis.fr/clausier/elements-destination-du-cctp-1",
    "https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1",
    "https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortants-2",
}


def test_index_reel_conforme(index):
    assert valider_index(index) == []


def test_table_reelle_conforme(table):
    assert valider_table(table) == []


def test_index_couvre_les_trois_fiches(index):
    assert {c["url"] for c in index["clauses"]} == FICHES
    assert len(index["clauses"]) >= 25


@pytest.mark.parametrize("exemple", EXEMPLE["clauses"], ids=lambda c: c["id"])
def test_passages_de_l_exemple_presents_avec_les_memes_etiquettes(index, exemple):
    reel = clause_par_id(index, exemple["id"])
    assert reel is not None
    for champ in ("fiche_titre", "url", "document", "pem", "type_travaux", "strategies"):
        assert reel[champ] == exemple[champ], champ
    assert "[EXEMPLE" not in reel["texte"]


def ids_cites_dans_les_propositions():
    ids = set()
    for p in PROPOSITIONS["propositions"]:
        if p.get("clause_id"):
            ids.add(p["clause_id"])
        ids.update(p.get("candidats_alternatifs") or [])
    return sorted(ids)


@pytest.mark.parametrize("clause_id", ids_cites_dans_les_propositions())
def test_ids_utilises_par_le_moteur_existent(index, clause_id):
    assert clause_par_id(index, clause_id) is not None


def test_demo_ligne_2_brique_reemploi(index, table):
    """Brique / réemploi / Déconstruction : la dépose soignée CCTP est candidate et se remplit."""
    assert pem_du_flux("Brique", table)["pem"] == "Briques"
    candidates = [
        c for c in clauses_pour_flux("Brique", index, table)
        if "reemploi" in c["strategies"] and "Déconstruction" in c["lots"] and c["type_travaux"] == "depose"
    ]
    ids = [c["id"] for c in candidates]
    assert "eko-cctp-deconstruction-depose-soignee" in ids and "eko-briques-depose-selective" in ids
    texte, manquants = completer_texte(
        clause_par_id(index, "eko-cctp-deconstruction-depose-soignee"),
        {"amo_economie_circulaire": "l'AMO économie circulaire"},
    )
    assert manquants == [] and texte.startswith("En accord avec la MOA, la MOE et l'AMO économie circulaire")


def test_demo_ligne_3_beton_deux_voies(index, table):
    """Béton sans stratégie : la fiche propose deux voies (type 1 et VRD), on ne peut pas trancher."""
    ids = {c["id"] for c in clauses_pour_flux("Béton", index, table)}
    assert {"eko-beton-granulats-type1", "eko-beton-granulats-vrd"} <= ids


def test_textes_sans_conseils_ni_consignes(index):
    for c in index["clauses"]:
        assert "{{" not in c["texte"]
        assert "[à personnaliser" not in c["texte"]
        assert "Il est possible ici de préciser" not in c["texte"], c["id"]


def test_mentions_rubrique_plaine_commune_deviennent_des_trous(index):
    for c in index["clauses"]:
        if "Plaine Commune" in c["texte"]:
            pytest.fail(f"{c['id']} cite Plaine Commune sans marqueur")
