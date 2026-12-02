import json

import pytest

from clausier import (
    CHEMIN_INDEX,
    CHEMIN_TABLE,
    charger_index,
    charger_table,
    clause_par_id,
    clauses_pour_flux,
    completer_texte,
    normaliser,
    pem_du_flux,
)


@pytest.mark.parametrize(
    "brut, attendu",
    [
        ("Brique", "brique"),
        ("  Briques ", "brique"),
        ("BÉTON", "beton"),
        ("Métaux", "metaux"),
        ("Verre   plat", "verre plat"),
        ("Déchets non dangereux", "dechet non dangereux"),
        ("Bus", "bus"),  # mots de 3 lettres ou moins : inchangés
    ],
)
def test_normaliser(brut, attendu):
    assert normaliser(brut) == attendu


def test_normaliser_rend_le_pluriel_et_le_singulier_egaux():
    assert normaliser("Métal") != normaliser("Métaux")  # pluriel irrégulier : à déclarer dans la table
    assert normaliser("Pavés") == normaliser("pave")


def test_chemins_par_defaut_existent():
    assert CHEMIN_INDEX.is_file() and CHEMIN_TABLE.is_file()


def test_charger_depuis_un_chemin(tmp_path):
    f = tmp_path / "i.json"
    f.write_text(json.dumps({"clauses": [{"id": "x"}]}), encoding="utf-8")
    assert charger_index(f) == {"clauses": [{"id": "x"}]}
    assert charger_table(str(f)) == {"clauses": [{"id": "x"}]}


def test_clause_par_id(index):
    c = clause_par_id(index, "eko-cctp-deconstruction-depose-soignee")
    assert c["rubrique"].endswith("matériaux réemployés")
    assert clause_par_id(index, "eko-inexistant") is None


@pytest.mark.parametrize(
    "flux, pem, categorie",
    [
        ("Brique", "Briques", "fraction_minerale"),
        ("briques", "Briques", "fraction_minerale"),
        ("Béton", "Béton", "fraction_minerale"),
        ("BETON", "Béton", "fraction_minerale"),
        ("Plâtre", "Tous PEM", "platre"),
        ("Déchets non dangereux", "Tous PEM", None),
    ],
)
def test_pem_du_flux_connu(table, flux, pem, categorie):
    r = pem_du_flux(flux, table)
    assert (r["flux"], r["pem"], r["categorie_tri"]) == (flux, pem, categorie)


def test_pem_du_flux_garde_a_confirmer_et_note(table):
    r = pem_du_flux("Câble", table)
    assert r["a_confirmer"] is True and "plastique" in r["note"]
    r = pem_du_flux("Bois", table)
    assert r["a_confirmer"] is False and r["note"] is None


def test_pem_du_flux_inconnu_prend_le_defaut(table):
    r = pem_du_flux("Flux inventé", table)
    assert r == {
        "flux": "Flux inventé",
        "pem": "Tous PEM",
        "categorie_tri": None,
        "a_confirmer": True,
        "note": "Flux absent de la table : PEM par défaut",
    }


def test_clauses_pour_flux_brique(index, table):
    ids = [c["id"] for c in clauses_pour_flux("Brique", index, table)]
    assert ids[0].startswith("eko-briques-")  # spécifiques d'abord
    assert "eko-cctp-deconstruction-depose-soignee" in ids
    assert not any(i.startswith("eko-beton-") for i in ids)
    premiere_generale = next(i for i, x in enumerate(ids) if x.startswith("eko-cctp-"))
    assert all(x.startswith("eko-briques-") for x in ids[:premiere_generale])


def test_clauses_pour_flux_sans_fiche_ne_donne_que_tous_pem(index, table):
    clauses = clauses_pour_flux("Plâtre", index, table)
    assert clauses and all("Tous PEM" in c["pem"] for c in clauses)


def test_completer_texte_remplit_tout(clause):
    texte, manquants = completer_texte(clause, {"quantite": " 1200 ", "localisation": "le mur pignon"})
    assert texte == "Déposer 1200 briques situées le mur pignon."
    assert manquants == []


@pytest.mark.parametrize("vide", [None, "", "   "])
def test_completer_texte_signale_les_manquants(clause, vide):
    texte, manquants = completer_texte(clause, {"quantite": 1200, "localisation": vide})
    assert texte == "Déposer 1200 briques situées [localisation]."
    assert manquants == ["localisation"]


def test_completer_texte_marqueur_repete_et_parametre_partage(index):
    c = clause_par_id(index, "eko-cctp-deconstruction-depose-soignee")
    assert c["texte"].count("[AMO économie circulaire]") == 2
    texte, manquants = completer_texte(c, {"amo_economie_circulaire": "le bureau d'études X"})
    assert "[" not in texte and texte.count("le bureau d'études X") == 2 and manquants == []


def test_completer_texte_parametre_manquant_liste_une_fois(clause):
    clause["a_completer"].append({"marqueur": "[autre]", "parametre": "quantite", "aide": "x"})
    clause["texte"] += " [autre]"
    _, manquants = completer_texte(clause, {})
    assert manquants == ["quantite", "localisation"]


def test_english_api_reads_real_and_example_files():
    from clausier.index import (
        EXAMPLE_INDEX,
        EXAMPLE_PEM_TABLE,
        INDEX_PATH,
        PEM_TABLE_PATH,
        load_index,
        load_pem_table,
    )

    assert load_index() == charger_index(INDEX_PATH)["clauses"]
    assert load_pem_table() == charger_table(PEM_TABLE_PATH)
    assert load_index(EXAMPLE_INDEX)[0]["id"] == "eko-cctp-deconstruction-depose-soignee"
    assert load_pem_table(EXAMPLE_PEM_TABLE)["defaut"] == "Tous PEM"
