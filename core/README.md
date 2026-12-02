# core/ — Données & moteur (P1)

Module **indépendant de l'interface** : c'est lui qu'AGYRE appellera depuis son outil.

- **Import** de la feuille « Export » (XLSX ou CSV d'exemple) → `FluxEntry[]`, une entrée par flux, avec la ligne Excel et le collecteur.
- **Moteur** `proposer_clauses(materiau, filiere, lot, strategie, …)` → `Proposition`, avec un statut `proposee` ou `en_attente` et un motif.
- **Appel sans UI** `traiter(...)` (CLI ou API) → `out/propositions.json`, puis les exports (via `exports/`).

Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md) §3, 4, 7, 8, 10. Tâches : [`docs/TASKS.md`](../docs/TASKS.md#p1--données--moteur-core).

## Exemple d'appel

_À compléter par P1 dès que la commande existe (commande copiable, entrée `examples/`, sortie `out/`)._

> Ne jamais versionner de fichier réel ni de sortie générée sur des données réelles : `out/` est ignoré par git.
