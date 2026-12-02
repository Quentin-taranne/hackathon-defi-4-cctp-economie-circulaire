"""Drafter decisions on a Proposition (P1, used by the UI).

Contract: docs/CONTRACTS.md §8 (statuses, `decision_redacteur`) and §8 bis (final text).
Business rules live here so the UI holds none:
- a proposition can be validated only if it has a clause and its final text has no hole left;
- discarding or putting on hold requires a reason.
"""
from __future__ import annotations

from datetime import datetime

DECISIONS = ("validee", "ecartee", "en_attente")


def final_text(proposition: dict) -> str | None:
    """Text that goes to the CCTP: the drafter's edit if any, otherwise the prefilled text."""
    return proposition.get("texte_adapte") or proposition.get("texte_prerempli")


def remaining_holes(proposition: dict, text: str | None = None) -> list[str]:
    """Placeholder markers still present in the final text (or in `text` if given)."""
    text = final_text(proposition) if text is None else text
    if not text:
        return []
    return [marker for marker in proposition.get("trous_restants", []) if marker in text]


def can_validate(proposition: dict, adapted_text: str | None = None) -> tuple[bool, str | None]:
    """Return (allowed, reason_if_not)."""
    if proposition.get("clause_id") is None:
        return False, "Aucune clause proposée : précisez d'abord le lot et la stratégie."
    text = _effective_adapted_text(proposition, adapted_text) or proposition.get("texte_prerempli")
    holes = remaining_holes(proposition, text)
    if holes:
        return False, "Éléments encore à compléter : " + ", ".join(holes)
    return True, None


def apply_decision(
    proposition: dict,
    decision: str,
    reason: str | None = None,
    adapted_text: str | None = None,
    now: datetime | None = None,
) -> dict:
    """Return a copy of the proposition with the drafter's decision applied."""
    if decision not in DECISIONS:
        raise ValueError(f"Unknown decision {decision!r} (expected one of {', '.join(DECISIONS)})")
    reason = (reason or "").strip() or None
    adapted = _effective_adapted_text(proposition, adapted_text)

    if decision == "validee":
        allowed, why_not = can_validate(proposition, adapted)
        if not allowed:
            raise ValueError(why_not)
    elif reason is None:
        raise ValueError("Un motif est obligatoire pour écarter ou mettre en attente une proposition.")

    result = dict(proposition)
    result["texte_adapte"] = adapted
    result["statut"] = decision
    if decision != "validee":
        result["motif"] = reason
    result["decision_redacteur"] = {
        "decision": decision,
        "motif": reason,
        "date": (now or datetime.now().astimezone()).isoformat(timespec="seconds"),
    }
    return result


def _effective_adapted_text(proposition: dict, adapted_text: str | None) -> str | None:
    """An edit identical to the prefilled text is not an edit."""
    if adapted_text is None:
        return proposition.get("texte_adapte")
    adapted_text = adapted_text.strip()
    if not adapted_text or adapted_text == (proposition.get("texte_prerempli") or "").strip():
        return None
    return adapted_text
