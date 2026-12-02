# ui/ — Interface de démonstration (P3)

Parcours du rédacteur : importer → choisir un flux → voir les collecteurs associés → saisir le lot et la stratégie → lire la clause à côté du passage source → éditer → valider / écarter / mettre en attente → exporter le lot.

- Appelle `core/` et `exports/` ; aucune règle métier ici.
- Peut démarrer sur les fichiers `examples/` avant que `core/` soit prêt.
- Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md). Scénario : [`docs/DEMO.md`](../docs/DEMO.md). Tâches : [`docs/TASKS.md`](../docs/TASKS.md#p3--interface--démo-ui-readme-docsdemomd).

## Code

- `app.py` : squelette Streamlit (`streamlit run ui/app.py`) qui affiche les propositions d'exemple. À brancher sur `core.pipeline` et `exports/`.
