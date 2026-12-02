# Scénario de démonstration

> Déroulé du sujet ([`sujet/SUJET.md`](../sujet/SUJET.md), « Déroulé de la démonstration »). Durée cible : **5 min**, plus les questions.
> Les choix « lot Déconstruction » et « réemploi » pour la ligne 2 sont des **hypothèses de démonstration**, pas des données de l'export.

## Avant la démo

- [ ] Le vrai XLSX est dans `starter-pack/` sur le poste de démo, **et nulle part ailleurs**.
- [ ] `out/` vidé.
- [ ] Commande de lancement testée depuis un clone propre (README).
- [ ] Onglet Ekopolis prêt : <https://www.ekopolis.fr/clausier/elements-destination-du-cctp-1>.
- [ ] Ouvrir l'application avec **`?demo`** dans l'URL (`http://localhost:8501/?demo`), cocher **« Mode démo »** en bas de la barre latérale de l'accueil : le projet et les saisies des lignes 2 et 3 sont pré-remplis, rien n'est validé. Le public ne voit pas l'option (elle n'existe pas sans `?demo`, et disparaît une fois sorti de l'accueil).
- [ ] Fichier de démo à importer (7 collecteurs fictifs dans des communes de La Réunion, autour de Saint-Pierre) : `python -m core.fake_export examples/export_fictif.csv out/export_demo_reunion.xlsx` (ignoré par git, à régénérer sur le poste de démo).
- [ ] Démo de secours : bouton « Charger l'export fictif » du même panneau (`examples/export_fictif.csv`, mêmes lignes 2 et 3), si le vrai fichier ne peut pas être projeté.
- [ ] Ne pas montrer à l'écran plus que nécessaire des données réelles (pas de zoom sur les contacts des collecteurs).

## Déroulé

| # | Action du rédacteur | Résultat attendu | Contrôle |
|---|---|---|---|
| 1 | Lancer l'interface (commande du README). | Écran d'accueil avec import. | Aucune erreur dans la console. |
| 2 | Importer `starter-pack/261126_165527_3F-La-Boliere_collecteurs-associes.xlsx`. | 7 collecteurs lus depuis la feuille « Export », liste des flux distincts. | Le nombre de lignes correspond ; chaque flux affiche sa ligne Excel. |
| 3 | Sélectionner le flux **« Brique »**. | Les collecteurs associés s'affichent, dont la **ligne 2** ; tonnage / volume / nb de lignes affichés comme données du collecteur. | Mention « agrégé par collecteur » et « Favori ≠ validation » visibles. |
| 4 | Pour la ligne 2 : lot **Déconstruction**, stratégie **réemploi**. | Proposition `proposee` : passage « Réalisation des travaux de dépose soignée / conditionnement / stockage… » de la fiche « Éléments à destination du CCTP - Marché de travaux - Déconstruction ». | Justification en 1 phrase ; liste « à vérifier » ; alerte Plaine Commune ; alternative fiche briques listée. |
| 5 | Cliquer le lien de la source. | La fiche Ekopolis s'ouvre ; la rubrique correspond au texte affiché. | URL et date de consultation affichées à côté du texte. |
| 6 | **Remplir les champs** proposés (PEM à déposer, localisation, zone de stockage, repérages), sans rédiger, puis **Valider**. | Le texte pré-rempli se complète à chaque saisie ; quand plus aucun trou ne reste, statut `validee` et décision horodatée. | Aucun texte généré : le texte final = passage source + valeurs saisies. Le texte source reste consultable à côté. |
| 7 | Sélectionner **« Béton »**, **ligne 3** ; laisser la stratégie **non précisée**. | Statut `en_attente`, motif : « Stratégie non précisée par le rédacteur — voir ligne 3 de l'export ». | Aucune clause n'est choisie automatiquement ; les candidats possibles peuvent être montrés. |
| 8 | **Exporter le lot Déconstruction** (section « Dossier et export »). | Boutons « CCTP — Déconstruction » (`CCTP_Deconstruction.csv`), `suivi.csv`, `matrice.csv`. | Option « Format Excel français » pour ouvrir directement dans Excel. |
| 9 | Ouvrir `CCTP_Deconstruction.csv`. | La clause pré-remplie de la ligne 2 y figure avec sa référence (fiche, rubrique, URL, date), `lignes_excel = 2` et le flux « Brique ». | Le texte est modifiable (Excel, LibreOffice, éditeur). |
| 10 | Ouvrir `suivi.csv`. | Ligne 2 `validee` avec la source Ekopolis ; ligne 3 `en_attente` avec le motif. | Mêmes colonnes que [`examples/suivi.example.csv`](../examples/suivi.example.csv). |
| 11 | (Appel sans UI) lancer la commande CLI du README sur `examples/`. | `out/propositions.json` aux mêmes champs que [`examples/propositions.example.json`](../examples/propositions.example.json). | Montre l'intégration possible dans l'outil AGYRE. |
| 12 | (Palier choisi) Palier 2 : comparer dépose soignée CCTP ↔ dépose sélective briques, puis afficher les différences entre le texte source et le texte final. **ou** Palier 3 : CLI sur `examples/export_fictif_2.csv`. | Selon le palier. | — |

## Critère de réussite (sujet)

Une **autre équipe** peut :

1. **Relancer** le prototype avec les exemples remis, en suivant seulement le README (étapes 1, 2 et 11 avec `examples/`).
2. **Retrouver la source** de chaque texte validé : fiche, rubrique, URL et date dans `CCTP_<lot>.csv` et dans `suivi.csv` (étapes 9 et 10).
3. **Comprendre pourquoi une ligne est en attente** : motif explicite avec renvoi à la ligne Excel (étapes 7 et 10).

## Messages clés pour la restitution

- La donnée reste locale ; Ekopolis est seulement consulté.
- Chaque texte proposé est relié à sa ligne Excel, son flux et son passage source.
- Le module ne décide pas à la place du rédacteur : sans lot ou sans stratégie, il ne propose pas de clause. Le nom du collecteur et le champ Favori ne valent pas décision.
- Le même traitement s'appelle sans l'interface : c'est le point de raccordement avec l'application d'AGYRE.
