"""Project context: intervention type, offer/demand sides, location, proximity radius (P1).

Contract: docs/CONTRACTS.md §13.1 (ContexteProjet) and §13.3 (location).
Without a project context, the defaults reproduce the v0.1 behaviour
(deconstruction, offer side only) with the default proximity radius.
"""
from __future__ import annotations

from core.labels import normalize

# Contract values (data): they stay as defined in CONTRACTS.md.
INTERVENTIONS = ("Construction", "Déconstruction", "Réhabilitation", "Espace extérieur", "Projet urbain")
SIDES = ("offre", "demande")
DEFAULT_INTERVENTION = "Déconstruction"
DEFAULT_RADIUS_KM = 50.0

DEFAULT_SIDES = {
    "Déconstruction": ["offre"],
    "Réhabilitation": ["offre", "demande"],
    "Construction": ["demande"],
    "Espace extérieur": ["demande"],
    "Projet urbain": ["demande"],
}

# The works of each side are, by nature, deconstruction (offer) or construction (demand) works;
# the project's own intervention type is accepted too (e.g. "Réhabilitation" fiches).
SIDE_INTERVENTION = {"offre": "Déconstruction", "demande": "Construction"}

# Criteria a specific radius rule can use (CONTRACTS §13.1, `rayons_specifiques`).
RADIUS_CRITERIA = ("flux", "categorie_tri", "strategie", "cote")


def resolve_project(project: dict | None) -> dict:
    """Return a complete project context (defaults filled in, values checked).

    Accepts the bare object or the `{"projet": {...}}` envelope; idempotent.
    """
    if project and "projet" in project and isinstance(project["projet"], dict):
        project = project["projet"]
    project = dict(project or {})

    intervention = project.get("type_intervention") or DEFAULT_INTERVENTION
    if intervention not in INTERVENTIONS:
        raise ValueError(f"Unknown intervention type {intervention!r} (expected one of {', '.join(INTERVENTIONS)})")

    sides = list(project.get("cotes") or DEFAULT_SIDES[intervention])
    unknown = [s for s in sides if s not in SIDES]
    if unknown:
        raise ValueError(f"Unknown side(s) {unknown} (expected {', '.join(SIDES)})")

    location = dict(project.get("localisation") or {})
    location.setdefault("commune", None)
    location.setdefault("code_postal", None)
    if not location.get("departement"):
        location["departement"] = department_from_postal_code(location.get("code_postal"))

    radius = project.get("rayon_proximite_km")
    rules = list(project.get("rayons_specifiques") or [])
    for rule in rules:
        if "rayon_km" not in rule:
            raise ValueError(f"Radius rule without 'rayon_km': {rule}")

    return {
        "nom": project.get("nom"),
        "type_intervention": intervention,
        "cotes": sides,
        "localisation": location,
        "rayon_proximite_km": float(radius) if radius is not None else DEFAULT_RADIUS_KM,
        "rayons_specifiques": rules,
    }


def department_from_postal_code(postal_code: str | None) -> str | None:
    """French department code from a postal code: "97410" -> "974", "93200" -> "93"."""
    if not postal_code:
        return None
    code = str(postal_code).strip()
    if len(code) < 2 or not code[:2].isdigit():
        return None
    return code[:3] if code[:2] in {"97", "98"} else code[:2]


def accepted_interventions(project: dict, side: str) -> set[str]:
    """Ekopolis intervention labels a clause may carry to apply to this side of the project."""
    return {SIDE_INTERVENTION[side], project["type_intervention"]}


def radius_for(project: dict, **criteria: str | None) -> float:
    """Proximity radius for a flux, given its criteria (flux, categorie_tri, strategie, cote).

    The most specific matching rule of `rayons_specifiques` wins (most criteria matched);
    on a tie, the first rule listed wins. Otherwise: the project's default radius.
    """
    best: tuple[int, float] | None = None
    for rule in project["rayons_specifiques"]:
        keys = [k for k in RADIUS_CRITERIA if k in rule]
        if not all(_same(rule[k], criteria.get(k)) for k in keys):
            continue
        if best is None or len(keys) > best[0]:
            best = (len(keys), float(rule["rayon_km"]))
    return best[1] if best else project["rayon_proximite_km"]


def _same(rule_value, value) -> bool:
    if value is None:
        return False
    return normalize(str(rule_value)) == normalize(str(value))
