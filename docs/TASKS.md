# Répartition des tâches — équipe de 3

> Formats : [`CONTRACTS.md`](CONTRACTS.md) fait foi. Scénario : [`DEMO.md`](DEMO.md). Ressources : [`RESOURCES.md`](RESOURCES.md).
> Cochez les cases dans vos PR. Une branche par tâche (`p1/import`, `p2/index`, `p3/parcours`…), PR vers `main`, relue par un autre rôle.

## Règles communes

- **Données réelles** : le XLSX de l'opération reste dans `starter-pack/` (ignoré par git). On ne le copie pas, on ne le colle dans aucun outil externe (IA en ligne, issue, chat), on ne recopie aucune de ses valeurs. Les tests, les captures et la démo de secours utilisent [`examples/`](../examples/).
- **Contrats** : chacun code contre les fichiers `examples/` sans attendre les autres. Pour changer un format, faire une PR sur `CONTRACTS.md` + `examples/`, relue par les deux autres.
- **Séparation** : `core/` ne dépend ni de `ui/` ni d'un framework web. `ui/` appelle `core/` et `exports/`.
- **Sorties générées** dans `out/` (ignoré par git).

## Jalons

| # | Moment | Objectif | Sortie |
|---|---|---|---|
| 1 | Début (≈ 20 min) | Relire et valider ensemble `CONTRACTS.md` + `examples/`, choisir la stack | Contrats v0.1 figés, points à confirmer répartis |
| 2 | Fin de matinée | **Palier 1 de bout en bout** sur `examples/` puis sur le vrai fichier (lignes 2 et 3) | Démo interne, même maquette si une brique est simulée |
| 3 | Après-midi | **Un seul** palier en plus : 2 (comparer deux candidats + différences entre texte source et texte final) **ou** 3 (second fichier fictif via l'appel sans UI) **ou** l'extension « matrice lots × 9 flux » (voir plus bas) | Choix fait au jalon 2 |
| 4 | Dernière heure | Gel du code, README, répétition de la démo × 2 | Tag `demo` |

---

## P1 — Données & moteur (`core/`)

**Consomme** : la feuille « Export » du XLSX ([`examples/export_fictif.csv`](../examples/export_fictif.csv) en attendant), [`clauses_index.example.json`](../examples/clauses_index.example.json), [`flux_to_pem.example.json`](../examples/flux_to_pem.example.json), [`redacteur_inputs.example.json`](../examples/redacteur_inputs.example.json).
**Produit** : FluxEntry[] ([`flux_entries.example.json`](../examples/flux_entries.example.json)), Proposition[] ([`propositions.example.json`](../examples/propositions.example.json)), l'appel sans UI.

### Import
- [x] Lire la feuille « Export » (par son nom, pas par sa position) du XLSX ; accepter aussi le CSV d'exemple.
- [x] Contrôler les 12 en-têtes attendus ([CONTRACTS §3](CONTRACTS.md#3-correspondance-colonnes-excel--champs)) ; erreur claire si une colonne manque.
- [x] Conserver le **numéro de ligne Excel réel** (en-tête = 1).
- [x] Découper « Flux concernés » en une FluxEntry par flux (`trim`, ignorer les vides).
- [x] Ranger tonnage, volume, nb de lignes, distance, coordonnées et favori dans `collecteur_infos` (**jamais par flux**).
- [ ] Vérifier **localement** le séparateur et les formats des colonnes G à L du vrai fichier ([CONTRACTS §11](CONTRACTS.md#11-points-à-confirmer)) ; mettre à jour la colonne « Statut » de CONTRACTS §3 sans recopier de valeurs.
- [x] Script qui génère un **faux XLSX** (`python -m core.fake_export` → `out/export_fictif.xlsx`) depuis `examples/export_fictif.csv`, feuille « Export ». Les `.xlsx` restent ignorés par git : on versionne le script, pas le fichier.

### Moteur
- [x] `propose_clauses(entry, drafter_input, …)` (le `proposer_clauses` du sujet) selon [CONTRACTS §10](CONTRACTS.md#10-interface-du-moteur-et-règles-de-correspondance) : filtre CCTP + marché Travaux + type de travaux, puis matériau, stratégie et lot.
- [x] Résolution flux → PEM via la table (repli `Tous PEM`).
- [x] Justification en **1 phrase** par gabarit ; `a_verifier` construit à partir des trous restants, du collecteur (« candidat, ne prouve pas le traitement ») et des alternatives plus spécifiques. **Aucune génération de texte** ([CONTRACTS §8 bis](CONTRACTS.md#8-bis-du-passage-source-au-texte-du-cctp)).
- [x] Pré-remplissage : `texte_prerempli` = `texte_source` avec chaque marqueur remplacé littéralement par `parametres_chantier[parametre]` ; `trous_restants` = marqueurs non remplis.
- [x] `alertes_territoriales` construites depuis `mentions_territoriales`.
- [x] `en_attente` + **motif standard** si le lot, la stratégie ou la source manque (y compris plusieurs motifs combinés).
- [x] Règle de classement documentée (la démo attend la dépose soignée CCTP en tête pour Brique / reemploi / Déconstruction).
- [x] Tests : les deux cas de démo redonnent les statuts, `clause_id` et motifs de `propositions.example.json`.

### Appel sans UI
- [x] Fonction `process(...)` + commande CLI (ou endpoint) : export + saisies → `out/propositions.json` (+ appel des exports P2).
- [x] Exemple d'appel copiable dans [`core/README.md`](../core/README.md).
- [ ] (Palier 3) `examples/export_fictif_2.csv` : seconde opération fictive, mêmes champs en sortie.

**Fini quand** : `process` sur `examples/` redonne `propositions.example.json` (hors horodatage) ; les lignes 2 et 3 du vrai fichier donnent les mêmes statuts ; tests verts ; `core/README.md` donne une commande qui marche du premier coup.

---

## P2 — Clausier & exports (`clausier/`, `exports/`)

**Consomme** : les fiches publiques Ekopolis, Proposition[] ([`propositions.example.json`](../examples/propositions.example.json)).
**Produit** : l'index Clause[] ([`clauses_index.example.json`](../examples/clauses_index.example.json)), la table flux → PEM ([`flux_to_pem.example.json`](../examples/flux_to_pem.example.json)), le DOCX par lot, le suivi CSV ([`suivi.example.csv`](../examples/suivi.example.csv)).

### Index des passages
- [ ] Fiche **CCTP déconstruction**, tous PEM : <https://www.ekopolis.fr/clausier/elements-destination-du-cctp-1> → une entrée par (sous-)rubrique utile, dont « Réalisation des travaux de dépose soignée / conditionnement / stockage… », « Réalisation des travaux de curage et de déconstruction sélective », « Mise en place d'une démarche rigoureuse de suivi et de traçabilité… », « Identification de repreneurs… », « Objectifs d'économie circulaire ».
- [ ] Fiche **dépose de briques (réemploi)** : <https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1> → « La dépose sélective », « Le tri », « Le nettoyage », « Le conditionnement et le stockage », « La traçabilité »…
- [ ] Fiche **valorisation du béton** : <https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortants-2> → « Travaux de curage », « Travaux de démolition », « Moyen de préparation des granulats… type 1 », « …granulats VRD », « Traçabilité des matériaux ».
- [ ] Pour chaque entrée : URL, `date_consultation`, étiquettes Ekopolis (intervention, marché, document, PEM), puis nos tags `type_travaux`, `strategies`, `lots`.
- [ ] Trous : remplacer dans `texte` chaque élément **surligné** de la fiche (`X`, `XX%`, `[à personnaliser]`, `[préciser …]`) par un marqueur unique `[libellé]`, formulé pour accepter une valeur brute ; le déclarer dans `a_completer` avec une clé `parametre` (réutiliser les clés existantes : `localisation`, `zone_stockage`…). Les mentions territoriales citées dans le passage deviennent aussi des trous (`reference_territoriale`).
- [ ] `mentions_territoriales` : Plaine Commune (« Charte économie circulaire », Métabolisme urbain 2, transfert.plainecommune.fr), Métropole du Grand Paris, avec la `portee` `rubrique` ou `fiche`.
- [ ] Remplacer les textes `[EXEMPLE – …]` par les passages réels (citer la source, ne pas reformuler).
- [ ] Ne jamais envoyer de données de l'opération à Ekopolis (consultation simple des pages publiques).

### Table flux → PEM et catégorie de tri
- [ ] Étiquettes Ekopolis : Béton, Briques, Substrats fertiles, Enrobés, Pavés et bordures pierre ; sinon « Tous PEM ».
- [ ] `categorie_tri` selon les 9 flux de la note des organisateurs ([CONTRACTS §6](CONTRACTS.md#6-table-flux--pem-et-catégorie-de-tri-p2)) ; `null` pour les flux mixtes.
- [ ] Couvrir les libellés de flux du vrai fichier (vérifiés par P1, sans recopier les données hors du poste) et lever les `a_confirmer`.

### Exports
- [x] ~~DOCX~~ CSV **par lot** (choix de l'équipe, voir `exports/README.md`) : uniquement les propositions `validee`, `texte_adapte` s'il existe, sinon `texte_prerempli`, avec pour chaque clause une référence (fiche, rubrique, URL, date) et les lignes / flux concernés. Repli : export Markdown ou texte si le DOCX bloque.
- [ ] Section « En attente » en fin de document, ou renvoi au suivi.
- [ ] `suivi.csv` : une ligne par proposition, colonnes de [CONTRACTS §9](CONTRACTS.md#9-ligne-de-suivi-p2).
- [ ] Appelable depuis `process` (P1) et depuis l'UI (P3).
- [ ] (Bonus) Regrouper une clause validée commune à plusieurs gisements d'un même lot, en gardant toutes les références lignes / flux.

**Fini quand** : l'index réel contient au moins les 5 passages de l'exemple, sans texte `[EXEMPLE]`, et passe la validation du format ; à partir de `propositions.example.json`, on obtient `out/CCTP_Deconstruction.docx` qui contient la clause de la ligne 2 avec sa source, et un `out/suivi.csv` identique à `suivi.example.csv`.

---

## P3 — Interface & démo (`ui/`, README, `docs/DEMO.md`)

**Consomme** : FluxEntry[] ([`flux_entries.example.json`](../examples/flux_entries.example.json)), Clause[] ([`clauses_index.example.json`](../examples/clauses_index.example.json)), Proposition[] ([`propositions.example.json`](../examples/propositions.example.json)).
**Produit** : RedacteurInput ([`redacteur_inputs.example.json`](../examples/redacteur_inputs.example.json)), décisions du rédacteur (champs `statut`, `decision_redacteur`, et `texte_adapte` en cas de retouche), README de lancement, démo.

### Parcours rédacteur (palier 1)
- [x] Import du fichier (sélecteur local, traitement **local**).
- [x] Liste des flux → choix d'un flux → **collecteurs associés** (ligne Excel, coordonnées, distance, tonnage / volume / nb de lignes affichés comme données **du collecteur**, mention « Favori ≠ validation »).
- [x] Saisie du **lot** et de la **stratégie** (3 choix + « non précisée »), et des paramètres de chantier : **un champ par trou**, généré depuis `a_completer` (libellé = `aide`), chaque clé saisie une seule fois.
- [x] Affichage de la **clause à côté du passage source** : fiche, rubrique, lien Ekopolis cliquable, date de consultation, justification, `a_verifier`, alertes territoriales.
- [x] Aperçu du **texte pré-rempli**, mis à jour à chaque saisie, avec les trous restants surlignés. Retouche libre **facultative** (`texte_adapte`), repliée par défaut.
- [x] **Valider** (bloqué tant qu'il reste des trous) / **Écarter** (motif obligatoire) / **Mettre en attente**.
- [x] Ligne en attente : motif visible avec le renvoi à la ligne Excel.
- [x] Bouton d'export du lot (appelle P2).
- [x] Brancher d'abord sur les fichiers `examples/`, puis sur `core/` réel.

### Palier choisi (un seul)
- [ ] Palier 2 : comparer deux candidats côte à côte (`candidats_alternatifs`) + motif de décision ; vue de différences entre le texte source et le texte final (pré-rempli ou retouché).
- [ ] *ou* Palier 3 : démontrer `process` en CLI sur `examples/export_fictif_2.csv` (avec P1).

### Doc & restitution
- [ ] README racine : prérequis, installation, commande de lancement UI, commande sans UI, où placer le XLSX.
- [ ] Tenir [`DEMO.md`](DEMO.md) à jour et chronométrer.
- [x] Préparer une démo de secours sur `examples/` (au cas où le vrai fichier ne peut pas être projeté).
- [ ] Support de restitution court : problème, parcours, traçabilité, limites, suite pour AGYRE.

**Fini quand** : une personne extérieure suit le README et rejoue `DEMO.md` sans aide ; le parcours ligne 2 → validée et ligne 3 → en attente fonctionne sur le vrai fichier ; aucune valeur réelle n'apparaît dans les captures versionnées.

---

## v0.2 — réponses AGYRE (priorité de l'après-midi)

Cible : [CONTRACTS §13](CONTRACTS.md#13-évolutions-v02-réponses-agyre--à-implémenter). Ordre conseillé : 1 → 4 ; chaque étape garde les tests verts et la démo du palier 1 intacte (nouveaux champs optionnels).

**1. Sortie texte lot par lot** (exigée par AGYRE)
- [ ] P2 — `exports/recommendations.py` : `recommendations_md(propositions, lot, projet)` et `export_recommendations_by_lot(...)` → `recommandations_<lot>.md`, au format de [`examples/recommandations_Deconstruction.example.md`](../examples/recommandations_Deconstruction.example.md) ; test « démo = exemple ».
- [ ] P3 — bouton de téléchargement par lot dans l'UI, **en premier** dans la section export.

**2. Contexte projet et localisation**
- [x] P1 — `process(..., project=None)` et `propose_clauses(..., project=None, entries=None)` ; CLI `--projet examples/projet.example.json` ; rayon 50 km par défaut + `rayons_specifiques`.
- [x] P1 — `acteurs_proches` (collecteurs du flux triés par distance, `dans_rayon`) ; « à vérifier » si aucun collecteur dans le rayon, ou si celui de la ligne est hors rayon.
- [ ] P2 — `mentions_territoriales[].departements` dans l'index (Plaine Commune → `["93"]`, Métropole du Grand Paris → départements concernés).
- [x] P1 — alertes territoriales selon le département du chantier (« à adapter » ou simple rappel) — actif dès que l'index renseigne `departements`.
- [x] P3 — formulaire « Projet » (type d'intervention, commune, code postal, rayon, règles de rayon spécifiques) ; acteurs proches avec distance et « dans le rayon ».

**3. Offre et demande**
- [x] P1 — champ `cote` dans RedacteurInput / Proposition ; filtre d'intervention pris dans le projet (plus de « Déconstruction » en dur) ; filtre par côté ; motif si le côté n'est pas prévu pour le projet.
- [ ] P2 — indexer le côté **demande** : guide CSTB `X.0.5.4.1` (produits de réemploi), `.2` (produits neufs circulaires), `.3` (formations), en `fourniture_pose`, lots 1 à 11 ; puis les fiches Ekopolis « Construction » utiles.
- [ ] P2 — colonne `cote` en fin de `suivi.csv` ; sections offre / demande dans l'export texte.
- [x] P3 — choix offre / demande par flux dans l'UI (un flux peut avoir les deux) ; lots filtrés par côté ; colonne « Côté » dans le dossier.

**4. Générique**
- [ ] P2 — compléter l'index au-delà des 3 fiches de démo (Substrats fertiles, Enrobés, Pavés et bordures pierre).
- [ ] P1 — second export fictif (`examples/export_fictif_2.csv`, autre territoire, autre type d'intervention) traité par la CLI : c'est aussi le palier 3.

## Extensions (après le palier 1 uniquement)

D'après la note des organisateurs et les documents reçus ([RESOURCES](RESOURCES.md)). À ne lancer que si le palier 1 tourne de bout en bout.

- [ ] **Matrice lots × 9 flux** ([CONTRACTS §12](CONTRACTS.md#12-extension--matrice-lots--9-flux)) : P1 propage `categorie_tri` dans les propositions ; P2 génère `out/matrice.csv` à côté du suivi ; P3 l'affiche (cases à 0 grisées, clic sur une case → propositions concernées).
- [ ] ~~**Côté construction (demande)**~~ → **remonté dans la v0.2** (étape 3). Ancien texte : P2 indexe les clauses types du guide CSTB `X.0.5.4.1 Produits de réemploi`, `X.0.5.4.2 Produits neufs circulaires` et `X.0.5.4.3 Formations` (`source: "cstb"`, `type_travaux: "fourniture_pose"`, `lots` = lots de construction) ; P1 les propose quand le lot choisi est un lot de construction. Cela couvre le palier 2 « dépose et repose dans des lots différents » (ex. dépose de briques en Déconstruction, repose en Lot 1 Maçonnerie).
- [ ] **Restitution** (P3) : montrer l'avant / après avec `CCTP.pdf` (CCTP classique, aucune clause d'économie circulaire) et l'endroit où insérer les clauses : la partie « A. Généralités » de chaque lot, comme le prévoit la structure `X.0.5.4` du guide CSTB.

## Décisions à prendre au jalon 1

- [x] Stack : **Python 3.10+** ; `core/` et `exports/` en Python pur (`openpyxl`, `python-docx`, CLI `argparse`) ; `ui/` en **Streamlit** (appelle `core/` et `exports/`, aucune règle métier) ; tests `pytest` sur `examples/`. Code en **anglais** (fichiers, fonctions, variables, commentaires) ; clés JSON/CSV et énumérations restent celles des contrats.
- [ ] Vocabulaire des lots.
- [ ] Palier visé l'après-midi (2, 3 ou matrice).
- [ ] Qui pose les questions au référent AGYRE ([CONTRACTS §11](CONTRACTS.md#11-points-à-confirmer)).
