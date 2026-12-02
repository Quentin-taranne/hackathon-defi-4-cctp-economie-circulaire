"""Matching engine: flux -> clause (P1).

Contract: docs/CONTRACTS.md §8 (Proposition), §8 bis (prefill, no text generation),
§10 (filter order, statuses, standard reasons), §13 (project, offer/demand, location).

Every sentence produced here comes from a fixed template: no text is generated.
"""
from __future__ import annotations

from core.labels import normalize
from core.project import SIDES, accepted_interventions, radius_for, resolve_project

__all__ = ["normalize", "nearby_actors", "prefill", "propose_clauses", "resolve_pem"]

# Contract enum values (data): they stay as defined in CONTRACTS.md.
STRATEGIES = ("reemploi", "reconditionnement", "gestion_dechets")
STATUSES = ("proposee", "validee", "ecartee", "en_attente")
WORK_TYPES = ("depose", "preparation", "fourniture_pose", "transversal")
DEFAULT_SIDE = "offre"

ALL_PEM = "Tous PEM"

# Work types of each side (CONTRACTS §13.2): the offer side handles outgoing materials,
# the demand side integrates reused / recycled materials into new works.
SIDE_WORK_TYPES = {
    "offre": ("depose", "preparation"),
    "demande": ("fourniture_pose",),
}

# Labels used in French template sentences.
STRATEGY_LABELS = {
    "reemploi": "réemploi",
    "reconditionnement": "reconditionnement",
    "gestion_dechets": "gestion des déchets",
}
WORK_TYPE_LABELS = {
    "depose": "la dépose",
    "preparation": "la préparation",
    "fourniture_pose": "la fourniture et pose",
    "transversal": "le suivi transversal",
}

# Standard reasons (CONTRACTS §8, §13.2): reuse them word for word.
REASON_MISSING_LOT = "Lot non précisé par le rédacteur — voir ligne {row} de l'export"
REASON_MISSING_STRATEGY = "Stratégie non précisée par le rédacteur — voir ligne {row} de l'export"
REASON_SIDE_NOT_IN_PROJECT = (
    "Côté « {side} » non prévu pour un projet de type « {intervention} » — voir ligne {row} de l'export"
)
REASON_NO_PASSAGE = (
    "Aucun passage Ekopolis applicable pour « {flux} » / {strategy} / {lot} — voir ligne {row} de l'export"
)
REASON_SEPARATOR = " ; "

MISSING_CHECKS = {
    "le lot": "Préciser le lot de travaux concerné.",
    "la stratégie": "Préciser la stratégie (réemploi, reconditionnement ou gestion des déchets).",
}


def resolve_pem(flux: str, pem_table: dict) -> tuple[str, str | None, dict | None]:
    """Return (PEM label, sorting category, matching table row) for a flux label."""
    key = normalize(flux)
    for row in pem_table.get("correspondances", []):
        if normalize(row["flux"]) == key:
            return row["pem"], row.get("categorie_tri"), row
    return pem_table.get("defaut", ALL_PEM), None, None


def prefill(source_text: str, placeholders: list[dict], parameters: dict) -> tuple[str, list[str]]:
    """Replace each placeholder marker literally with its entered value.

    Return (prefilled_text, remaining_placeholders). No text generation.
    """
    text = source_text
    for placeholder in placeholders:
        value = parameters.get(placeholder["parametre"])
        if isinstance(value, str):
            value = value.strip()
        if value:
            text = text.replace(placeholder["marqueur"], str(value))
    remaining: list[str] = []
    for placeholder in placeholders:
        marker = placeholder["marqueur"]
        if marker in text and marker not in remaining:
            remaining.append(marker)
    return text, remaining


def nearby_actors(flux: str, entries: list[dict], radius_km: float) -> list[dict]:
    """Collectors of the export accepting this flux, nearest first (unknown distance last)."""
    key = normalize(flux)
    actors = []
    for e in entries:
        if normalize(e["flux"]) != key:
            continue
        distance = e.get("collecteur_infos", {}).get("distance_km")
        actors.append({
            "ligne_excel": e["ligne_excel"],
            "collecteur": e["collecteur"],
            "distance_km": distance,
            "dans_rayon": distance is not None and distance <= radius_km,
        })
    return sorted(actors, key=lambda a: (a["distance_km"] is None, a["distance_km"] or 0.0, a["ligne_excel"]))


def propose_clauses(
    entry: dict,
    drafter_input: dict,
    index: list[dict],
    pem_table: dict,
    project: dict | None = None,
    entries: list[dict] | None = None,
) -> dict:
    """Build the Proposition for one FluxEntry from the drafter's input.

    - entry         : a FluxEntry (ligne_excel, collecteur, flux, collecteur_infos)
    - drafter_input : a RedacteurInput (lot, strategie, cote, parametres_chantier)
    - index         : list of Clause
    - pem_table     : flux -> PEM and sorting category table
    - project       : ContexteProjet (optional; defaults: deconstruction, offer side, 50 km)
    - entries       : every FluxEntry of the export, to list the nearby collectors of this flux

    Status `proposee` when a passage is selected, otherwise `en_attente` with a standard reason.
    The collector name, `favori` and the distance never lift a pending status nor pick a strategy.
    This is the brief's `proposer_clauses(materiau, filiere, lot)`:
    materiau = entry["flux"], filiere = entry["collecteur"], lot = drafter_input["lot"].
    """
    project = resolve_project(project)
    row = entry["ligne_excel"]
    flux = entry["flux"]
    lot = _blank_to_none(drafter_input.get("lot"))
    strategy = _blank_to_none(drafter_input.get("strategie"))
    side = _blank_to_none(drafter_input.get("cote")) or DEFAULT_SIDE
    parameters = drafter_input.get("parametres_chantier") or {}
    if strategy is not None and strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy {strategy!r} (expected one of {', '.join(STRATEGIES)})")
    if side not in SIDES:
        raise ValueError(f"Unknown side {side!r} (expected one of {', '.join(SIDES)})")

    pem, sorting_category, pem_row = resolve_pem(flux, pem_table)
    radius = radius_for(project, flux=flux, categorie_tri=sorting_category, strategie=strategy, cote=side)
    nearby = nearby_actors(flux, entries or [entry], radius)
    interventions = accepted_interventions(project, side)
    material_candidates = [
        c for c in index
        if _is_cctp_works(c, interventions) and _matches_side(c, side) and _matches_material(c, pem)
    ]

    proposition = _empty_proposition(entry, lot, strategy, side, sorting_category, radius, nearby)
    checks = _base_checks(entry, pem, pem_row) + _proximity_checks(entry, flux, strategy, radius, nearby)

    # 1. Missing drafter decisions, or a side the project does not cover: do not select anything.
    reasons = []
    if side not in project["cotes"]:
        reasons.append(REASON_SIDE_NOT_IN_PROJECT.format(
            side=side, intervention=project["type_intervention"], row=row))
    if lot is None:
        reasons.append(REASON_MISSING_LOT.format(row=row))
    if strategy is None:
        reasons.append(REASON_MISSING_STRATEGY.format(row=row))
    if reasons:
        missing = [label for label, value in (("le lot", lot), ("la stratégie", strategy)) if value is None]
        if missing:
            verb = "restent" if len(missing) > 1 else "reste"
            justification = (f"Aucun passage retenu : {' et '.join(missing)} {verb} à préciser par le rédacteur "
                             f"pour choisir la clause applicable à « {flux} ».")
        else:
            justification = (f"Aucun passage retenu : le côté « {side} » ne s'applique pas à un projet de type "
                             f"« {project['type_intervention']} ».")
        alternatives = _rank([c for c in material_candidates if c["type_travaux"] != "transversal"])
        proposition.update(
            justification=justification,
            a_verifier=[MISSING_CHECKS[label] for label in missing] + checks,
            statut="en_attente",
            motif=REASON_SEPARATOR.join(reasons),
            candidats_alternatifs=[c["id"] for c in alternatives],
        )
        return proposition

    # 2. Filters: work type of the side, strategy, lot (CCTP/works, side and material already applied).
    #    `transversal` passages (follow-up, traceability) are never the main passage.
    main_candidates = _rank([
        c
        for c in material_candidates
        if c["type_travaux"] in SIDE_WORK_TYPES[side]
        and strategy in c.get("strategies", [])
        and _matches_lot(c, lot)
    ])

    if not main_candidates:
        proposition.update(
            justification=f"Aucun passage de l'index ne correspond à « {flux} » ({pem}) pour la stratégie "
            f"{STRATEGY_LABELS[strategy]}, le lot {lot} et le côté {side}.",
            a_verifier=checks,
            statut="en_attente",
            motif=REASON_NO_PASSAGE.format(flux=flux, strategy=strategy, lot=lot, row=row),
        )
        return proposition

    # 3. Selected passage + template-based explanation.
    clause, alternatives = main_candidates[0], main_candidates[1:]
    prefilled, remaining = prefill(clause["texte"], clause.get("a_completer", []), parameters)

    checks = [f"Élément à compléter : {marker}" for marker in remaining] + checks
    more_specific = (
        [c for c in alternatives if ALL_PEM not in c["pem"] and c["type_travaux"] == clause["type_travaux"]]
        if ALL_PEM in clause["pem"]
        else []
    )
    checks += [
        f"Un passage plus spécifique existe ({c['id']}, fiche « {c['fiche_titre']} ») : à comparer."
        for c in more_specific
    ]

    department = project["localisation"].get("departement")
    proposition.update(
        clause_id=clause["id"],
        fiche_titre=clause["fiche_titre"],
        rubrique=clause["rubrique"],
        url=clause["url"],
        date_consultation=clause["date_consultation"],
        justification=_justification(flux, pem, strategy, lot, clause),
        a_verifier=checks,
        alertes_territoriales=[_territorial_alert(m, department) for m in clause.get("mentions_territoriales", [])],
        statut="proposee",
        texte_source=clause["texte"],
        texte_prerempli=prefilled,
        trous_restants=remaining,
        candidats_alternatifs=[c["id"] for c in alternatives],
    )
    return proposition


# --- filters and ranking -----------------------------------------------------------------------

def _is_cctp_works(clause: dict, interventions: set[str]) -> bool:
    """Step 1: CCTP document, works contract, intervention compatible with the project's side."""
    return (
        clause.get("document") == "CCTP"
        and "Travaux" in clause.get("marche", [])
        and bool(interventions & set(clause.get("intervention", [])))
    )


def _clause_side(clause: dict) -> str | None:
    """`cote` of the clause; derived from its work type when absent. None = both sides."""
    if clause.get("cote"):
        return clause["cote"]
    if clause.get("type_travaux") == "transversal":
        return None
    return "demande" if clause.get("type_travaux") == "fourniture_pose" else "offre"


def _matches_side(clause: dict, side: str) -> bool:
    clause_side = _clause_side(clause)
    return clause_side is None or clause_side == side


def _matches_material(clause: dict, pem: str) -> bool:
    """Step 3: the clause covers the flux's PEM, or all PEM."""
    return ALL_PEM in clause.get("pem", []) or (pem != ALL_PEM and pem in clause.get("pem", []))


def _matches_lot(clause: dict, lot: str) -> bool:
    """Step 5: no lot restriction on the clause, or the lot matches."""
    lots = clause.get("lots", [])
    return not lots or normalize(lot) in {normalize(x) for x in lots}


def _rank(clauses: list[dict]) -> list[dict]:
    """Step 6 (CONTRACTS §10): removal first, then the general CCTP fiche, then index order.

    The general deconstruction CCTP fiche ("Tous PEM") is the brief's starting fiche; the
    material-specific fiches come next as alternatives to compare.
    """
    work_order = {work_type: i for i, work_type in enumerate(WORK_TYPES)}
    positions = {id(c): i for i, c in enumerate(clauses)}
    return sorted(
        clauses,
        key=lambda c: (
            work_order.get(c["type_travaux"], len(WORK_TYPES)),
            0 if ALL_PEM in c["pem"] else 1,
            positions[id(c)],
        ),
    )


# --- template sentences ------------------------------------------------------------------------

def _justification(flux: str, pem: str, strategy: str, lot: str, clause: dict) -> str:
    coverage = f"PEM {pem}" if pem != ALL_PEM else "sans PEM spécifique"
    if ALL_PEM in clause["pem"] and pem != ALL_PEM:
        coverage += ", couvert par « Tous PEM »"
    rubric = clause["rubrique"].split(" > ")[-1]
    return (
        f"Flux « {flux} » ({coverage}), stratégie {STRATEGY_LABELS[strategy]} et lot {lot} : "
        f"passage « {rubric} » de la fiche « {clause['fiche_titre']} », "
        f"pour {WORK_TYPE_LABELS[clause['type_travaux']]}."
    )


def _base_checks(entry: dict, pem: str, pem_row: dict | None) -> list[str]:
    checks = [
        f"« {entry['collecteur']} » est un collecteur candidat : son nom ne suffit pas à établir "
        "le traitement prévu."
    ]
    if entry.get("collecteur_infos", {}).get("favori"):
        checks.append("Le collecteur est marqué « Favori » : cela ne vaut pas validation de la stratégie.")
    if pem_row is not None and pem_row.get("a_confirmer"):
        note = f" ({pem_row['note']})" if pem_row.get("note") else ""
        checks.append(f"Correspondance « {entry['flux']} » → « {pem} » à confirmer{note}.")
    return checks


def _proximity_checks(entry: dict, flux: str, strategy: str | None, radius: float, nearby: list[dict]) -> list[str]:
    """CONTRACTS §13.3: inform on proximity, never decide."""
    in_radius = [a for a in nearby if a["dans_rayon"]]
    if not in_radius:
        check = f"Aucun collecteur à moins de {_km(radius)} km n'accepte « {flux} »"
        if strategy:
            check += f" : vérifier la faisabilité de la stratégie {STRATEGY_LABELS[strategy]}"
        return [check + "."]
    own = entry.get("collecteur_infos", {}).get("distance_km")
    if own is not None and own > radius:
        return [f"Le collecteur de la ligne {entry['ligne_excel']} est à {_km(own)} km, au-delà du rayon de "
                f"{_km(radius)} km ; {len(in_radius)} collecteur(s) dans le rayon accepte(nt) ce flux."]
    return []


def _territorial_alert(mention: dict, project_department: str | None) -> str:
    """CONTRACTS §13.3: compare the territory the clause refers to with the site's department."""
    where = "cité dans le passage" if mention.get("portee") == "rubrique" else "contexte de la fiche"
    head = f"{mention['acteur']} ({where})"
    departments = mention.get("departements") or []
    if not departments or not project_department:
        return f"{head} : {mention['a_adapter']}"
    if project_department in departments:
        return (f"{head} : le chantier ({project_department}) est dans le territoire visé ; "
                "vérifier que la référence est à jour.")
    return (f"{head} : la clause vise le département {', '.join(departments)}, le chantier est en "
            f"{project_department} — {mention['a_adapter']}")


def _km(value: float) -> str:
    return f"{value:g}".replace(".", ",")


# --- helpers -----------------------------------------------------------------------------------

def _blank_to_none(value):
    if isinstance(value, str) and not value.strip():
        return None
    return value


def _empty_proposition(entry: dict, lot: str | None, strategy: str | None, side: str,
                       sorting_category: str | None, radius: float, nearby: list[dict]) -> dict:
    """All Proposition fields in contract order (CONTRACTS §8, §13)."""
    return {
        "ligne_excel": entry["ligne_excel"],
        "collecteur": entry["collecteur"],
        "flux": entry["flux"],
        "lot": lot,
        "strategie": strategy,
        "clause_id": None,
        "fiche_titre": None,
        "rubrique": None,
        "url": None,
        "date_consultation": None,
        "justification": "",
        "a_verifier": [],
        "alertes_territoriales": [],
        "statut": "en_attente",
        "motif": None,
        "texte_source": None,
        "texte_prerempli": None,
        "trous_restants": [],
        "texte_adapte": None,
        "decision_redacteur": None,
        "candidats_alternatifs": [],
        "categorie_tri": sorting_category,
        "cote": side,
        "rayon_proximite_km": radius,
        "acteurs_proches": nearby,
    }
