"""Tests for the v0.2 core: project context, offer/demand sides, location (CONTRACTS §13)."""
from __future__ import annotations

import json

import pytest
from conftest import EXAMPLES_DIR, load_example

from core.cli import main as cli_main
from core.engine import nearby_actors, propose_clauses
from core.export_reader import read_export
from core.pipeline import process
from core.project import department_from_postal_code, radius_for, resolve_project

ENTRIES = read_export(EXAMPLES_DIR / "export_fictif.csv")
PROJECT = load_example("projet.example.json")  # Réhabilitation, Saint-Pierre (974), 20 km


def entry_for(flux, row=None):
    return next(e for e in ENTRIES if e["flux"] == flux and (row is None or e["ligne_excel"] == row))


def offer(lot="Déconstruction", strategy="reemploi", **extra):
    return {"lot": lot, "strategie": strategy, "cote": "offre", **extra}


# --- project context --------------------------------------------------------------------------

def test_defaults_reproduce_v01_behaviour():
    project = resolve_project(None)
    assert project["type_intervention"] == "Déconstruction"
    assert project["cotes"] == ["offre"]
    assert project["rayon_proximite_km"] == 50.0


def test_envelope_and_department_from_postal_code():
    project = resolve_project(PROJECT)
    assert project["type_intervention"] == "Réhabilitation"
    assert project["cotes"] == ["offre", "demande"]
    assert project["localisation"]["departement"] == "974"
    assert resolve_project({"localisation": {"code_postal": "93200"}})["localisation"]["departement"] == "93"


@pytest.mark.parametrize("postal_code, department", [("97410", "974"), ("93200", "93"), ("06000", "06"), ("", None)])
def test_department_from_postal_code(postal_code, department):
    assert department_from_postal_code(postal_code) == department


def test_default_sides_follow_intervention_type():
    assert resolve_project({"type_intervention": "Construction"})["cotes"] == ["demande"]


def test_unknown_intervention_is_rejected():
    with pytest.raises(ValueError):
        resolve_project({"type_intervention": "Rénovation"})


# --- proximity radius -------------------------------------------------------------------------

def test_most_specific_radius_rule_wins():
    project = resolve_project({
        "rayon_proximite_km": 50,
        "rayons_specifiques": [
            {"categorie_tri": "fraction_minerale", "rayon_km": 30},
            {"categorie_tri": "fraction_minerale", "strategie": "reemploi", "rayon_km": 15},
            {"flux": "Briques", "rayon_km": 80},
        ],
    })
    assert radius_for(project, flux="Béton", categorie_tri="fraction_minerale", strategie="gestion_dechets") == 30
    assert radius_for(project, flux="Béton", categorie_tri="fraction_minerale", strategie="reemploi") == 15
    assert radius_for(project, flux="Brique", categorie_tri="bois") == 80  # plural-insensitive
    assert radius_for(project, flux="Plâtre", categorie_tri="platre") == 50


def test_nearby_actors_sorted_with_radius_flag():
    entries = [
        {"ligne_excel": 4, "collecteur": "Loin", "flux": "Bois", "collecteur_infos": {"distance_km": 30.0}},
        {"ligne_excel": 5, "collecteur": "Inconnu", "flux": "Bois", "collecteur_infos": {"distance_km": None}},
        {"ligne_excel": 6, "collecteur": "Près", "flux": "bois", "collecteur_infos": {"distance_km": 5.0}},
    ]
    actors = nearby_actors("Bois", entries, 20)
    assert [a["collecteur"] for a in actors] == ["Près", "Loin", "Inconnu"]
    assert [a["dans_rayon"] for a in actors] == [True, False, False]


def test_no_collector_in_radius_is_flagged(example_index, example_pem_table):
    p = propose_clauses(entry_for("Plâtre"), offer(strategy="gestion_dechets"), example_index, example_pem_table,
                        PROJECT, ENTRIES)
    assert p["rayon_proximite_km"] == 20
    assert p["acteurs_proches"][0]["distance_km"] == 22.7 and not p["acteurs_proches"][0]["dans_rayon"]
    assert "Aucun collecteur à moins de 20 km n'accepte « Plâtre » : vérifier la faisabilité de la stratégie " \
           "gestion des déchets." in p["a_verifier"]


def test_own_collector_beyond_radius_while_another_is_closer(example_index, example_pem_table):
    entries = [
        {"ligne_excel": 2, "collecteur": "Loin", "flux": "Brique", "collecteur_infos": {"distance_km": 35.0}},
        {"ligne_excel": 9, "collecteur": "Près", "flux": "Brique", "collecteur_infos": {"distance_km": 4.0}},
    ]
    p = propose_clauses(entries[0], offer(), example_index, example_pem_table, PROJECT, entries)
    assert any("ligne 2 est à 35 km, au-delà du rayon de 20 km ; 1 collecteur(s)" in c for c in p["a_verifier"])
    assert p["statut"] == "proposee"  # distance informs, never decides


# --- territorial alerts by site location -------------------------------------------------------

def test_territorial_alert_when_site_is_elsewhere(example_index, example_pem_table):
    p = propose_clauses(entry_for("Brique"), offer(), example_index, example_pem_table, PROJECT, ENTRIES)
    assert p["alertes_territoriales"][0].startswith(
        "Plaine Commune (contexte de la fiche) : la clause vise le département 93, le chantier est en 974 — ")


def test_territorial_reminder_when_site_is_in_territory(example_index, example_pem_table):
    project = {**PROJECT["projet"], "localisation": {"code_postal": "93200"}}
    p = propose_clauses(entry_for("Brique"), offer(), example_index, example_pem_table, project, ENTRIES)
    assert "le chantier (93) est dans le territoire visé" in p["alertes_territoriales"][0]


# --- offer and demand -------------------------------------------------------------------------

DEMAND_CLAUSE = {
    "id": "cstb-produits-reemploi",
    "fiche_titre": "Document d'aide à la prescription de produits issus de l'économie circulaire (CSTB)",
    "rubrique": "X.0.5.4.1 - Produits de réemploi",
    "url": "https://www.cstb.fr/",
    "date_consultation": "2026-12-02",
    "intervention": ["Construction", "Réhabilitation"],
    "marche": ["Travaux"],
    "document": "CCTP",
    "pem": ["Tous PEM"],
    "type_travaux": "fourniture_pose",
    "strategies": ["reemploi"],
    "lots": ["Lot 1 Maçonnerie"],
    "texte": "L'Entrepreneur du présent lot privilégie la fourniture de [produits de réemploi].",
    "a_completer": [{"marqueur": "[produits de réemploi]", "parametre": "produits_reemploi", "aide": ""}],
    "mentions_territoriales": [],
    "source": "cstb",
}


def test_demand_side_selects_supply_and_installation_clause(example_index, example_pem_table):
    index = example_index + [DEMAND_CLAUSE]
    demand = {"lot": "Lot 1 Maçonnerie", "strategie": "reemploi", "cote": "demande",
              "parametres_chantier": {"produits_reemploi": "briques pleines de réemploi"}}
    p = propose_clauses(entry_for("Brique"), demand, index, example_pem_table, PROJECT, ENTRIES)
    assert p["cote"] == "demande"
    assert p["statut"] == "proposee" and p["clause_id"] == "cstb-produits-reemploi"
    assert p["texte_prerempli"].endswith("briques pleines de réemploi.")

    # The offer side of the same flux still gets the careful-removal clause, never the demand one.
    o = propose_clauses(entry_for("Brique"), offer(), index, example_pem_table, PROJECT, ENTRIES)
    assert o["clause_id"] == "eko-cctp-deconstruction-depose-soignee"
    assert "cstb-produits-reemploi" not in o["candidats_alternatifs"]


def test_demand_side_not_planned_for_deconstruction_project(example_index, example_pem_table):
    demand = {"lot": "Lot 1 Maçonnerie", "strategie": "reemploi", "cote": "demande"}
    p = propose_clauses(entry_for("Brique"), demand, example_index + [DEMAND_CLAUSE], example_pem_table)
    assert p["statut"] == "en_attente"
    assert p["motif"] == ("Côté « demande » non prévu pour un projet de type « Déconstruction » "
                          "— voir ligne 2 de l'export")


def test_unknown_side_is_rejected(example_index, example_pem_table):
    with pytest.raises(ValueError):
        propose_clauses(entry_for("Brique"), offer(cote="achat"), example_index, example_pem_table)


# --- pipeline and CLI -------------------------------------------------------------------------

def test_process_with_project_context():
    result = process(EXAMPLES_DIR / "export_fictif.csv", EXAMPLES_DIR / "redacteur_inputs.example.json",
                     EXAMPLES_DIR / "clauses_index.example.json", EXAMPLES_DIR / "flux_to_pem.example.json",
                     EXAMPLES_DIR / "projet.example.json")
    assert result["contract_version"] == "0.2"
    assert result["projet"]["localisation"]["departement"] == "974"
    brick = next(p for p in result["propositions"] if p["ligne_excel"] == 2)
    assert brick["rayon_proximite_km"] == 20 and brick["acteurs_proches"][0]["dans_rayon"]


def test_cli_accepts_project(tmp_path):
    code = cli_main(["--export", str(EXAMPLES_DIR / "export_fictif.csv"),
                     "--inputs", str(EXAMPLES_DIR / "redacteur_inputs.example.json"),
                     "--projet", str(EXAMPLES_DIR / "projet.example.json"),
                     "--output", str(tmp_path)])
    assert code == 0
    written = json.loads((tmp_path / "propositions.json").read_text(encoding="utf-8"))
    assert written["projet"]["type_intervention"] == "Réhabilitation"
