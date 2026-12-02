import copy
import json
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
_PROPOSITIONS = json.loads((EXAMPLES / "propositions.example.json").read_text(encoding="utf-8"))["propositions"]


@pytest.fixture
def propositions():
    """The two demo propositions: line 2 validated (Brique), line 3 pending (Béton)."""
    return copy.deepcopy(_PROPOSITIONS)


def make(ligne, **fields):
    """A validated proposition with sensible defaults, overridable field by field."""
    base = {
        "ligne_excel": ligne,
        "collecteur": f"Collecteur {ligne}",
        "flux": "Brique",
        "lot": "Déconstruction",
        "strategie": "reemploi",
        "clause_id": "eko-briques-depose-selective",
        "fiche_titre": "Fiche briques",
        "rubrique": "La dépose sélective",
        "url": "https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1",
        "date_consultation": "2026-12-02",
        "statut": "validee",
        "motif": None,
        "texte_prerempli": "Texte pré-rempli.",
        "trous_restants": [],
        "texte_adapte": None,
        "decision_redacteur": None,
        "categorie_tri": "fraction_minerale",
    }
    base.update(fields)
    return base
