"""Tests for drafter decisions (core/decisions.py)."""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from core.decisions import apply_decision, can_validate, final_text

NOW = datetime(2026, 12, 2, 11, 40, tzinfo=timezone.utc)


def proposition(**overrides):
    base = {
        "clause_id": "eko-x",
        "statut": "proposee",
        "motif": None,
        "texte_prerempli": "Déposer au RDC, stocker dans [zone de stockage].",
        "trous_restants": ["[zone de stockage]"],
        "texte_adapte": None,
        "decision_redacteur": None,
    }
    base.update(overrides)
    return base


def test_cannot_validate_with_remaining_hole():
    allowed, reason = can_validate(proposition())
    assert not allowed and "[zone de stockage]" in reason
    with pytest.raises(ValueError):
        apply_decision(proposition(), "validee")


def test_edit_filling_the_hole_allows_validation():
    p = apply_decision(proposition(), "validee", adapted_text="Déposer au RDC, stocker dans le local B.", now=NOW)
    assert p["statut"] == "validee"
    assert final_text(p) == "Déposer au RDC, stocker dans le local B."
    assert p["decision_redacteur"] == {"decision": "validee", "motif": None, "date": "2026-12-02T11:40:00+00:00"}


def test_validation_without_edit_keeps_prefilled_text():
    p = apply_decision(proposition(trous_restants=[], texte_prerempli="Texte complet."), "validee",
                       adapted_text="  Texte complet. ")
    assert p["texte_adapte"] is None
    assert final_text(p) == "Texte complet."


def test_no_clause_cannot_be_validated():
    allowed, _ = can_validate(proposition(clause_id=None, texte_prerempli=None, trous_restants=[]))
    assert not allowed


@pytest.mark.parametrize("decision", ["ecartee", "en_attente"])
def test_discard_or_hold_requires_reason(decision):
    with pytest.raises(ValueError):
        apply_decision(proposition(), decision, reason="  ")
    p = apply_decision(proposition(), decision, reason="Repose prévue au lot Maçonnerie")
    assert p["statut"] == decision
    assert p["motif"] == "Repose prévue au lot Maçonnerie"


def test_input_proposition_is_not_modified():
    original = proposition(trous_restants=[])
    apply_decision(original, "validee")
    assert original["statut"] == "proposee"
