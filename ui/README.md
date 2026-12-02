# ui/ — Interface de démonstration (P3)

Parcours du rédacteur : importer → choisir un flux → voir les collecteurs associés → saisir le lot et la stratégie → lire la clause à côté du passage source → éditer → valider / écarter / mettre en attente → exporter le lot.

- Appelle `core/` et `exports/` ; aucune règle métier ici.
- Peut démarrer sur les fichiers `examples/` avant que `core/` soit prêt.
- Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md). Scénario : [`docs/DEMO.md`](../docs/DEMO.md). Tâches : [`docs/TASKS.md`](../docs/TASKS.md#p3--interface--démo-ui-readme-docsdemomd).

## Code

- `app.py` : `streamlit run ui/app.py`.
  0. **Accueil** : présentation de l'outil ; **« Votre projet »** (type d'intervention, commune, code postal → département, rayon de proximité, 50 km par défaut, et règles de rayon spécifiques par flux, catégorie de tri, stratégie ou côté) ; explication de l'exemple fictif (ligne 2 Brique validée, ligne 3 Béton en attente) ; import (.xlsx / .csv, lu localement via un fichier temporaire supprimé aussitôt) ou chargement de l'exemple.

  Ensuite, un assistant en 3 étapes : barre de progression en haut, boutons Précédent / Suivant en bas, et dans la barre latérale les étapes (accès direct), les compteurs du dossier et « ← Retour à l'accueil ». La ligne choisie est gardée quand on change d'étape.
  1. **Flux et collecteurs** : choix du flux puis de la ligne de l'export ; colonne « Dans le rayon » ; statut de chaque ligne déjà traitée, par côté.
  2. **Prescription** :
     - en tête, la carte **« À quoi sert cette clause ? »** : rubrique, phrase « elle impose à l'entreprise… » (gabarit fixe), étiquettes lot / travaux / stratégie / côté, **prestations listées dans le texte source**, « Pourquoi cette clause ? » (critères cochés + justification), source et lien Ekopolis ; si aucune clause : « Pas encore de clause », motif et marche à suivre ;
     - à gauche : 1. Vos choix (côté offre / demande si le projet couvre les deux, lot filtré par côté, stratégie) ; 2. Compléter la clause (un champ par trou, compteur) ; « Qui peut reprendre ce flux ? » (collecteurs triés par distance, ✅ dans le rayon) ; 3. Votre décision ;
     - à droite : le texte qui ira dans le CCTP (paragraphes et listes du texte source conservés, trous surlignés), le passage original et la retouche repliés, les points d'attention regroupés, les autres passages possibles par leur titre.
  3. **Dossier et export** : tableau de toutes les lignes traitées (avec le côté) ; téléchargement `CCTP_<lot>.csv`, `suivi.csv`, `matrice.csv`, `propositions.json` (générés en mémoire).
- Aucune règle métier : moteur et décisions dans `core/` (`engine.py`, `decisions.py`), index dans `clausier/`, CSV dans `exports/`.
- Une décision est annulée si la proposition change ensuite (autre clause, autre paramètre, autre retouche).
- Le projet est gardé hors des widgets (`st.session_state.project`) : il survit aux changements de page ; il est résumé dans la barre latérale et joint à `propositions.json`.
- Une ligne × flux a un dossier par côté (offre et demande sont suivis séparément).
- **Mode démo caché** : n'existe que si l'URL contient `?demo` (ex. `http://localhost:8501/?demo`), et ne s'affiche que sur l'accueil, en bas de la barre latérale.
  - Case **« Mode démo »** : pré-remplit le projet (`examples/projet.example.json` : réhabilitation à Saint-Pierre, 974, 20 km) et les saisies du scénario (`examples/redacteur_inputs.example.json`, lignes 2 et 3) sur les lignes présentes dans l'export chargé. Aucun saut d'étape, aucune validation automatique, aucune saisie existante écrasée : les valeurs apparaissent dans les champs.
  - Bouton « Charger l'export fictif » : `examples/export_fictif.csv`, en secours si le vrai fichier ne peut pas être projeté.
- Bouton « Reprendre le dossier → » sur l'accueil quand un export est déjà chargé.
- Tests : `tests/test_ui.py` (parcours de démo piloté par `streamlit.testing`).
