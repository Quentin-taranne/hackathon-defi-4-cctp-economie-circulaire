"""Matching engine: flux -> clause (P1).

Contract: docs/CONTRACTS.md §8 (Proposition), §8 bis (prefill, no text generation),
§10 (filter order, statuses, standard reasons).
"""
from __future__ import annotations

# Contract enum values (data): they stay as defined in CONTRACTS.md.
STRATEGIES = ("reemploi", "reconditionnement", "gestion_dechets")
STATUSES = ("proposee", "validee", "ecartee", "en_attente")


def propose_clauses(
    entry: dict,
    drafter_input: dict,
    index: list[dict],
    pem_table: dict,
) -> dict:
    """Build the Proposition for one FluxEntry from the drafter's input.

    - entry         : a FluxEntry (ligne_excel, collecteur, flux, collecteur_infos)
    - drafter_input : a RedacteurInput (lot, strategie, parametres_chantier)
    - index         : list of Clause
    - pem_table     : flux -> PEM and sorting category table

    Status `proposee` when a passage is selected, otherwise `en_attente` with a standard reason.
    The collector name and `favori` never lift a pending status.
    This is the brief's `proposer_clauses(materiau, filiere, lot)`:
    materiau = entry["flux"], filiere = entry["collecteur"], lot = drafter_input["lot"].
    """
    raise NotImplementedError("P1: to implement (CONTRACTS §10)")


def prefill(source_text: str, placeholders: list[dict], parameters: dict) -> tuple[str, list[str]]:
    """Replace each placeholder marker literally with its entered value.

    Return (prefilled_text, remaining_placeholders). No text generation.
    """
    raise NotImplementedError("P1: to implement (CONTRACTS §8 bis)")
