"""Validation de l'index des clauses et de la table flux → PEM.

Usage : python -m clausier.validate [chemin_index] [chemin_table]
Code de sortie 0 si tout est conforme à CONTRACTS §5 et §6, 1 sinon.
"""

from __future__ import annotations

import re
import sys
from datetime import date

from clausier.index import CHEMIN_INDEX, CHEMIN_TABLE, charger_index, charger_table, normaliser

INTERVENTIONS = {"Construction", "Déconstruction", "Réhabilitation", "Espace extérieur", "Projet urbain"}
DOCUMENTS = {"CCTP", "CCAP", "DPGF/BPU", "Règlement de consultation", "Acte d'engagement"}
PEMS = {"Tous PEM", "Béton", "Briques", "Substrats fertiles", "Enrobés", "Pavés et bordures pierre"}
TYPES_TRAVAUX = {"depose", "preparation", "fourniture_pose", "transversal"}
STRATEGIES = {"reemploi", "reconditionnement", "gestion_dechets"}
LOTS = (
    "Déconstruction", "Curage", "Désamiantage", "Démolition",
    "Lot 1 Maçonnerie", "Lot 2 Charpente couverture", "Lot 3 Étanchéité", "Lot 4 Menuiseries",
    "Lot 5 Plâtrerie", "Lot 6 Plomberie sanitaire chauffage gaz", "Lot 7 Électricité & ventilation",
    "Lot 8 Chape liquide", "Lot 9 Carrelage & faïence", "Lot 10 Revêtement sol souple", "Lot 11 Peinture",
)
CATEGORIES_TRI = [
    "papier_carton", "metal", "plastique", "verre", "bois",
    "fraction_minerale", "platre", "textiles", "biodechets",
]
CHAMPS_LISTE = ["intervention", "marche", "pem", "strategies", "lots", "a_completer", "mentions_territoriales"]
CHAMPS_TEXTE = ["id", "fiche_titre", "rubrique", "url", "date_consultation", "document", "type_travaux", "texte"]
URL_EKOPOLIS = "https://www.ekopolis.fr/clausier/"
RE_ID = re.compile(r"^eko-[a-z0-9]+(-[a-z0-9]+)*$")
RE_PARAMETRE = re.compile(r"^[a-z][a-z0-9_]*$")
RE_MARQUEUR = re.compile(r"\[[^\[\]]+\]")


def _sous_ensemble(erreurs, ref, champ, valeurs, admis):
    for v in valeurs:
        if v not in admis:
            erreurs.append(f"{ref} : valeur inconnue dans {champ} : {v!r}")


def _valider_clause(c: dict, ref: str) -> list[str]:
    erreurs: list[str] = []
    manquants = [k for k in CHAMPS_TEXTE if not isinstance(c.get(k), str) or not c[k].strip()]
    manquants += [k for k in CHAMPS_LISTE if not isinstance(c.get(k), list)]
    if manquants:
        return [f"{ref} : champs manquants ou mal typés : {', '.join(manquants)}"]

    if not RE_ID.match(c["id"]):
        erreurs.append(f"{ref} : id non conforme (eko-<fiche>-<rubrique>)")
    if not c["url"].startswith(URL_EKOPOLIS):
        erreurs.append(f"{ref} : url hors du clausier Ekopolis")
    try:
        date.fromisoformat(c["date_consultation"])
    except ValueError:
        erreurs.append(f"{ref} : date_consultation non ISO 8601")
    if c["document"] not in DOCUMENTS:
        erreurs.append(f"{ref} : document inconnu : {c['document']!r}")
    if c["type_travaux"] not in TYPES_TRAVAUX:
        erreurs.append(f"{ref} : type_travaux inconnu : {c['type_travaux']!r}")
    for champ in ("intervention", "marche", "pem", "strategies"):
        if not c[champ]:
            erreurs.append(f"{ref} : {champ} vide")
    _sous_ensemble(erreurs, ref, "intervention", c["intervention"], INTERVENTIONS)
    _sous_ensemble(erreurs, ref, "pem", c["pem"], PEMS)
    _sous_ensemble(erreurs, ref, "strategies", c["strategies"], STRATEGIES)
    _sous_ensemble(erreurs, ref, "lots", c["lots"], LOTS)

    texte = c["texte"]
    if "[EXEMPLE" in texte:
        erreurs.append(f"{ref} : texte d'exemple non remplacé")
    if "{{" in texte or "}}" in texte:
        erreurs.append(f"{ref} : balise d'extraction restée dans le texte")

    marqueurs: list[str] = []
    parametres: set[str] = set()
    for trou in c["a_completer"]:
        m, p = trou.get("marqueur"), trou.get("parametre")
        if not trou.get("aide"):
            erreurs.append(f"{ref} : trou {m!r} sans aide")
        if not isinstance(p, str) or not RE_PARAMETRE.match(p):
            erreurs.append(f"{ref} : parametre non conforme pour {m!r}")
        else:
            parametres.add(p)
        if not isinstance(m, str) or not RE_MARQUEUR.fullmatch(m):
            erreurs.append(f"{ref} : marqueur non conforme : {m!r}")
        elif m in marqueurs:
            erreurs.append(f"{ref} : marqueur en double : {m!r}")
        elif m not in texte:
            erreurs.append(f"{ref} : marqueur absent du texte : {m!r}")
        else:
            marqueurs.append(m)
    for m in RE_MARQUEUR.findall(texte):
        if m not in marqueurs:
            erreurs.append(f"{ref} : crochets non déclarés dans a_completer : {m!r}")

    for mention in c["mentions_territoriales"]:
        if mention.get("portee") not in ("rubrique", "fiche"):
            erreurs.append(f"{ref} : portee de mention inconnue : {mention.get('portee')!r}")
        if not mention.get("acteur") or not mention.get("objet"):
            erreurs.append(f"{ref} : mention sans acteur ou objet")
        if mention.get("portee") == "rubrique" and "reference_territoriale" not in parametres:
            erreurs.append(f"{ref} : mention de portée rubrique sans trou reference_territoriale")
    return erreurs


def valider_index(doc: dict) -> list[str]:
    """Liste des écarts de l'index à CONTRACTS §5 (vide si conforme)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("clauses"), list):
        return ["index : enveloppe invalide (liste « clauses » attendue)"]
    erreurs: list[str] = []
    if not doc.get("contract_version"):
        erreurs.append("index : contract_version manquant")
    if not doc["clauses"]:
        erreurs.append("index : aucune clause")
    vus: set[str] = set()
    for i, c in enumerate(doc["clauses"]):
        if not isinstance(c, dict):
            erreurs.append(f"clause n°{i} : objet attendu")
            continue
        ref = c.get("id") or f"clause n°{i}"
        if ref in vus:
            erreurs.append(f"{ref} : id en double")
        vus.add(ref)
        erreurs += _valider_clause(c, ref)
    return erreurs


def valider_table(doc: dict) -> list[str]:
    """Liste des écarts de la table flux → PEM à CONTRACTS §6 (vide si conforme)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("correspondances"), list):
        return ["table : enveloppe invalide (liste « correspondances » attendue)"]
    erreurs: list[str] = []
    if doc.get("defaut") != "Tous PEM":
        erreurs.append("table : defaut doit valoir « Tous PEM »")
    if doc.get("categories_tri") != CATEGORIES_TRI:
        erreurs.append("table : categories_tri doit lister les 9 catégories dans l'ordre")
    vus: set[str] = set()
    for c in doc["correspondances"]:
        flux = c.get("flux")
        if not isinstance(flux, str) or not flux.strip():
            erreurs.append("table : correspondance sans flux")
            continue
        cle = normaliser(flux)
        if cle in vus:
            erreurs.append(f"table : flux en double après normalisation : {flux!r}")
        vus.add(cle)
        if c.get("pem") not in PEMS:
            erreurs.append(f"table : PEM inconnu pour {flux!r} : {c.get('pem')!r}")
        if c.get("categorie_tri") is not None and c["categorie_tri"] not in CATEGORIES_TRI:
            erreurs.append(f"table : categorie_tri inconnue pour {flux!r} : {c['categorie_tri']!r}")
    return erreurs


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    chemin_index = args[0] if len(args) > 0 else CHEMIN_INDEX
    chemin_table = args[1] if len(args) > 1 else CHEMIN_TABLE
    index, table = charger_index(chemin_index), charger_table(chemin_table)
    erreurs = valider_index(index) + valider_table(table)
    for e in erreurs:
        print(f"ERREUR {e}")
    if erreurs:
        print(f"{len(erreurs)} erreur(s).")
        return 1
    print(f"OK : {len(index['clauses'])} clauses, {len(table['correspondances'])} correspondances flux → PEM.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
