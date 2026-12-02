# core/ — Données & moteur (P1)

Module **indépendant de l'interface** : c'est lui qu'AGYRE appellera depuis son outil.

- **Import** de la feuille « Export » (XLSX ou CSV d'exemple) → `FluxEntry[]`, une entrée par flux, avec la ligne Excel et le collecteur.
- **Moteur** `propose_clauses(entry, drafter_input, …)` (le `proposer_clauses(materiau, filiere, lot)` du sujet) → `Proposition`, avec un statut `proposee` ou `en_attente` et un motif.
- **Appel sans UI** `process(...)` (CLI ou API) → `out/propositions.json`, puis les exports (via `exports/`).

Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md) §3, 4, 7, 8, 10. Tâches : [`docs/TASKS.md`](../docs/TASKS.md#p1--données--moteur-core).

## Exemple d'appel

```bash
python -m core.cli \
  --export examples/export_fictif.csv \
  --inputs examples/redacteur_inputs.example.json \
  --index examples/clauses_index.example.json \
  --pem-table examples/flux_to_pem.example.json \
  --projet examples/projet.example.json \
  --output out/
```

| Fichier | Contenu | Contrat |
|---|---|---|
| `export_reader.py` | `read_export(path)` → FluxEntry[] | §3, §4 |
| `engine.py` | `propose_clauses(entry, drafter_input, index, pem_table, project=None, entries=None)` → Proposition (côté offre / demande, acteurs proches, alertes selon le lieu) ; `prefill(...)` | §8, §8 bis, §10, §13 |
| `pipeline.py` | `process(export, drafter_inputs, index, pem_table, project=None)` → enveloppe « propositions » (avec le contexte projet) | §10, §13 |
| `cli.py` | Appel en ligne de commande de `process` | — |
| `project.py` | `resolve_project(projet)` (valeurs par défaut, département déduit du code postal), `radius_for(...)` (rayon 50 km + règles spécifiques) | §13.1, §13.3 |
| `decisions.py` | Règles de décision du rédacteur : `can_validate`, `apply_decision` | §8 |
| `labels.py` | `normalize` (casse, accents, pluriel) | — |
| `fake_export.py` | Génère un faux XLSX depuis un CSV fictif : `python -m core.fake_export` → `out/export_fictif.xlsx` | — |

Définition de « fini » : les tests de `tests/test_core.py` passent.

Sur le vrai export (en local uniquement, jamais commité) :

```bash
python -m core.cli --export starter-pack/<export>.xlsx --inputs <saisies>.json --output out/
```

Le séparateur de « Flux concernés » n'est pas encore confirmé : `split_flux` accepte `,` `;` `|` et le retour à la ligne.

Convention : code en **anglais** (fichiers, fonctions, variables, commentaires) ; les clés JSON/CSV et les valeurs d'énumération restent celles de `CONTRACTS.md`.

> Ne jamais versionner de fichier réel ni de sortie générée sur des données réelles : `out/` est ignoré par git.
