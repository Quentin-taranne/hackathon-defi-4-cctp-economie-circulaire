# ui/ — Interface de démonstration (P3)

Parcours du rédacteur : importer → choisir un flux → voir les collecteurs associés → saisir le lot et la stratégie → lire la clause à côté du passage source → éditer → valider / écarter / mettre en attente → exporter le lot.

- Appelle `core/` et `exports/` ; aucune règle métier ici.
- Peut démarrer sur les fichiers `examples/` avant que `core/` soit prêt.
- Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md). Scénario : [`docs/DEMO.md`](../docs/DEMO.md). Tâches : [`docs/TASKS.md`](../docs/TASKS.md#p3--interface--démo-ui-readme-docsdemomd).

## Code

- `app.py` : `streamlit run ui/app.py`.
  1. **Flux et collecteurs** : import (.xlsx / .csv, lu localement via un fichier temporaire supprimé aussitôt) ou exemple fictif, choix du flux puis de la ligne de l'export.
  2. **Prescription** : lot, stratégie, un champ par trou de la clause ; proposition avec justification, source Ekopolis, alertes, « à vérifier » ; texte pré-rempli (trous surlignés) à côté du passage source ; retouche facultative ; Valider / Écarter / Mettre en attente.
  3. **Dossier et export** : tableau de toutes les lignes traitées ; téléchargement `CCTP_<lot>.csv`, `suivi.csv`, `matrice.csv`, `propositions.json` (générés en mémoire).
- Aucune règle métier : moteur et décisions dans `core/` (`engine.py`, `decisions.py`), index dans `clausier/`, CSV dans `exports/`.
- Une décision est annulée si la proposition change ensuite (autre clause, autre paramètre, autre retouche).
- Bouton « Exemple fictif + saisies de démo » : rejoue le scénario de `docs/DEMO.md` (démo de secours).
- Tests : `tests/test_ui.py` (parcours de démo piloté par `streamlit.testing`).
