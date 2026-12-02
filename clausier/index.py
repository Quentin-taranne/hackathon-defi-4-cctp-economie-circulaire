"""Lecture de l'index des passages Ekopolis et de la table flux → PEM.

Aucune génération de texte : `completer_texte` ne fait que substituer
les marqueurs `[libellé]` par les valeurs saisies (CONTRACTS §8 bis).
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
CHEMIN_INDEX = DOSSIER / "clauses_index.json"
CHEMIN_TABLE = DOSSIER / "flux_to_pem.json"
TOUS_PEM = "Tous PEM"


def normaliser(libelle: str) -> str:
    """Minuscules, sans accents, espaces réduits, « s » final retiré (pluriel).

    >>> normaliser("  Briques ")
    'brique'
    """
    sans_accents = "".join(
        c for c in unicodedata.normalize("NFKD", libelle) if not unicodedata.combining(c)
    )
    mots = re.split(r"\s+", sans_accents.lower().strip())
    return " ".join(m[:-1] if len(m) > 3 and m.endswith("s") else m for m in mots)


def _charger(chemin: str | Path) -> dict:
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def charger_index(chemin: str | Path | None = None) -> dict:
    """Charge l'index des clauses (enveloppe complète, liste dans `clauses`)."""
    return _charger(chemin or CHEMIN_INDEX)


def charger_table(chemin: str | Path | None = None) -> dict:
    """Charge la table flux → PEM."""
    return _charger(chemin or CHEMIN_TABLE)


def clause_par_id(index: dict, clause_id: str) -> dict | None:
    """Retourne la clause d'identifiant `clause_id`, ou None."""
    return next((c for c in index["clauses"] if c["id"] == clause_id), None)


def pem_du_flux(flux: str, table: dict) -> dict:
    """Correspondance d'un libellé de flux : {flux, pem, categorie_tri, a_confirmer, note}.

    Un flux absent prend le PEM par défaut et `categorie_tri = None` (CONTRACTS §6).
    """
    cle = normaliser(flux)
    for c in table["correspondances"]:
        if normaliser(c["flux"]) == cle:
            return {
                "flux": flux,
                "pem": c["pem"],
                "categorie_tri": c["categorie_tri"],
                "a_confirmer": c.get("a_confirmer", False),
                "note": c.get("note"),
            }
    return {
        "flux": flux,
        "pem": table["defaut"],
        "categorie_tri": None,
        "a_confirmer": True,
        "note": "Flux absent de la table : PEM par défaut",
    }


def clauses_pour_flux(flux: str, index: dict, table: dict) -> list[dict]:
    """Clauses dont `pem` contient le PEM du flux ou « Tous PEM ».

    Les clauses propres au matériau viennent avant les clauses « Tous PEM ».
    Seul le filtre matériau est appliqué ici ; stratégie, lot et classement
    relèvent du moteur (P1, CONTRACTS §10).
    """
    pem = pem_du_flux(flux, table)["pem"]
    specifiques = [c for c in index["clauses"] if pem != TOUS_PEM and pem in c["pem"]]
    generales = [c for c in index["clauses"] if TOUS_PEM in c["pem"]]
    return specifiques + generales


def completer_texte(clause: dict, parametres: dict) -> tuple[str, list[str]]:
    """Remplace chaque marqueur par la valeur saisie pour son paramètre.

    Retourne le texte et la liste des paramètres encore manquants
    (valeur absente, None ou vide) : leurs marqueurs restent dans le texte.
    """
    texte = clause["texte"]
    manquants: list[str] = []
    for trou in clause["a_completer"]:
        valeur = parametres.get(trou["parametre"])
        if valeur is None or str(valeur).strip() == "":
            if trou["parametre"] not in manquants:
                manquants.append(trou["parametre"])
            continue
        texte = texte.replace(trou["marqueur"], str(valeur).strip())
    return texte, manquants


# --- English API (team convention: code in English; see docs/TASKS.md) -------------

ROOT = DOSSIER.parent
EXAMPLE_INDEX = ROOT / "examples" / "clauses_index.example.json"
EXAMPLE_PEM_TABLE = ROOT / "examples" / "flux_to_pem.example.json"
INDEX_PATH = CHEMIN_INDEX
PEM_TABLE_PATH = CHEMIN_TABLE


def load_index(path: str | Path | None = None) -> list[dict]:
    """Return the list of Clause (CONTRACTS §5) from an index file (default: the real index)."""
    return charger_index(path)["clauses"]


def load_pem_table(path: str | Path | None = None) -> dict:
    """Return the flux → PEM table (CONTRACTS §6) (default: the real table)."""
    return charger_table(path)
