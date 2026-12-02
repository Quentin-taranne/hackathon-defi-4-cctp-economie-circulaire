"""Index local du clausier Ekopolis et table flux → PEM (rôle P2).

Formats : docs/CONTRACTS.md §5 (Clause) et §6 (table flux → PEM).
Validation : `python -m clausier.validate` (module clausier.validate).
"""

from clausier.index import (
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

__all__ = [
    "CHEMIN_INDEX",
    "CHEMIN_TABLE",
    "charger_index",
    "charger_table",
    "clause_par_id",
    "clauses_pour_flux",
    "completer_texte",
    "normaliser",
    "pem_du_flux",
]
