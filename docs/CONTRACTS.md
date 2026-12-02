# Contrats de données — source de vérité

> Version **0.1** (brouillon, à valider ensemble au jalon 1).
> Toute modification d'un format passe par une PR qui met à jour **ce fichier ET les fichiers `examples/` concernés**, relue par les deux autres rôles.

## Sommaire

1. [Conventions](#1-conventions)
2. [Flux des données](#2-flux-des-données)
3. [Correspondance colonnes Excel → champs](#3-correspondance-colonnes-excel--champs)
4. [FluxEntry](#4-fluxentry--sortie-de-limport-p1)
5. [Clause](#5-clause--passage-dindex-p2)
6. [Table flux → PEM et catégorie de tri](#6-table-flux--pem-et-catégorie-de-tri-p2)
7. [RedacteurInput](#7-redacteurinput--saisie-du-rédacteur-p3--p1)
8. [Proposition](#8-proposition--sortie-du-moteur-p1)
   - 8 bis. [Du passage source au texte du CCTP](#8-bis-du-passage-source-au-texte-du-cctp)
9. [Ligne de suivi](#9-ligne-de-suivi-p2)
10. [Interface du moteur et règles de correspondance](#10-interface-du-moteur-et-règles-de-correspondance)
11. [Points à confirmer](#11-points-à-confirmer)
12. [Extension : matrice lots × 9 flux](#12-extension--matrice-lots--9-flux)
13. [Évolutions v0.2 (réponses AGYRE) — à implémenter](#13-évolutions-v02-réponses-agyre--à-implémenter)

---

## 1. Conventions

| Sujet | Règle |
|---|---|
| Encodage | UTF-8 partout (JSON, CSV, DOCX). |
| Clés | `snake_case`, sans accents. |
| Valeurs d'énumération | minuscules, sans accents : `reemploi`, `gestion_dechets`, `en_attente`… |
| Libellés métier | conservés tels quels avec accents (`"Déconstruction"`, `"Béton"`). Comparaison **insensible à la casse et aux accents**. |
| Dates | ISO 8601 : `"2026-12-02"` (date) ou `"2026-12-02T11:40:00+04:00"` (horodatage). |
| Absence de valeur | `null` (jamais `""` en JSON). En CSV : cellule vide. |
| Fichiers JSON | enveloppe `{ "contract_version": "0.1", ..., "<liste>": [...] }`. |
| CSV | séparateur `,`, guillemets `"` si nécessaire, en-tête en 1re ligne. |
| Données d'exemple | **fictives uniquement**. Aucun export réel dans `examples/` ni dans un commit. |
| Génération de texte | **Aucune** (ni modèle de langage, ni reformulation automatique). Le texte d'une clause = passage source + **substitution mécanique** des trous par les saisies du rédacteur. Justifications, « à vérifier » et motifs viennent de **gabarits fixes**. Voir [§8 bis](#8-bis-du-passage-source-au-texte-du-cctp). |

## 2. Flux des données

```
 XLSX feuille « Export »                     Fiches Ekopolis (web public)
          │                                            │
     [P1 import]                                 [P2 indexation]
          ▼                                            ▼
   FluxEntry[]  ──────────►  [P3 UI]  ◄──────  Clause[]  +  table flux→PEM
                               │
                    RedacteurInput (lot, stratégie, paramètres)
                               ▼
                 [P1 moteur propose_clauses]
                               ▼
                        Proposition[]  ◄── décision du rédacteur (P3)
                               ▼
                  [P2 exports] DOCX par lot  +  suivi.csv
```

| Format | Produit par | Consommé par | Exemple |
|---|---|---|---|
| FluxEntry | P1 | P3, P1 (moteur) | [`examples/flux_entries.example.json`](../examples/flux_entries.example.json) |
| Clause | P2 | P1 (moteur), P3 (affichage source) | [`examples/clause.example.json`](../examples/clause.example.json), [`examples/clauses_index.example.json`](../examples/clauses_index.example.json) |
| Table flux → PEM et catégorie de tri | P2 | P1 | [`examples/flux_to_pem.example.json`](../examples/flux_to_pem.example.json) |
| Matrice lots × 9 flux (extension) | P2 | P3, AGYRE | [`examples/matrice.example.csv`](../examples/matrice.example.csv) |
| RedacteurInput | P3 (UI) ou fichier (CLI) | P1 | [`examples/redacteur_inputs.example.json`](../examples/redacteur_inputs.example.json) |
| Proposition | P1, mise à jour par P3 | P2 (exports), P3 | [`examples/propositions.example.json`](../examples/propositions.example.json) |
| Ligne de suivi | P2 | AGYRE, jury | [`examples/suivi.example.csv`](../examples/suivi.example.csv) |
| Export source | (AGYRE) | P1 | [`examples/export_fictif.csv`](../examples/export_fictif.csv) |

## 3. Correspondance colonnes Excel → champs

Feuille **« Export »**, 12 colonnes, ligne 1 = en-tête, une ligne par **collecteur** (7 lignes de données dans le fichier fourni).
Noms de colonnes **vérifiés** le 2026-12-02 sur la ligne d'en-tête du fichier réel (seule ligne lue).

| Col. | En-tête Excel (exact) | Champ du module | Type | Statut | Remarque |
|---|---|---|---|---|---|
| A | `Collecteur` | `collecteur` | string | vérifié | Nom du collecteur. **Ne suffit pas** à établir le traitement prévu. |
| B | `Adresse` | `collecteur_infos.coordonnees.adresse` | string | vérifié | |
| C | `Ville` | `collecteur_infos.coordonnees.ville` | string | vérifié | |
| D | `Code postal` | `collecteur_infos.coordonnees.code_postal` | string | vérifié | Garder en **chaîne** (zéros initiaux, codes DOM 974xx). |
| E | `Téléphone` | `collecteur_infos.coordonnees.telephone` | string | vérifié | |
| F | `Flux concernés` | `flux` (1 FluxEntry par valeur) | string multivaluée | vérifié | Séparateur **à confirmer** (supposé `", "` dans l'exemple). Découper, `trim`, ignorer les vides. |
| G | `Nombre de lignes` | `collecteur_infos.nb_lignes` | integer | vérifié | Signification exacte **à confirmer** (lignes du diagnostic rattachées au collecteur ?). |
| H | `Tonnage` | `collecteur_infos.tonnage` | number | vérifié | Unité **à confirmer** (t supposé). Agrégé par collecteur. |
| I | `Volume` | `collecteur_infos.volume` | number | vérifié | Unité **à confirmer** (m³ supposé). Agrégé par collecteur. |
| J | `% du total` | `collecteur_infos.pourcentage_total` | number | vérifié | Base du pourcentage **à confirmer** (part du tonnage ?). Format Excel (0,096 ou 9,6) **à confirmer**. |
| K | `Distance (km)` | `collecteur_infos.distance_km` | number | vérifié | Distance chantier → collecteur. |
| L | `Favori` | `collecteur_infos.favori` | boolean | vérifié | Format des valeurs **à confirmer** (`Oui`/`Non` supposé). **Ne vaut pas validation.** |

> Le sujet parle de « coordonnées » : dans le fichier réel, ce sont les colonnes Adresse, Ville, Code postal et Téléphone. Il n'y a **pas** de latitude/longitude.
> P1 : vérifier le séparateur de la colonne F et les formats des colonnes G à L **localement**, sans copier de valeurs réelles dans le repo, les issues ou les messages.

## 4. FluxEntry — sortie de l'import (P1)

Une entrée **par flux et par ligne Excel**. Une ligne avec `"Brique, Tuile, Pierre"` donne 3 FluxEntry qui partagent `ligne_excel`, `collecteur` et `collecteur_infos`.

| Champ | Type | Oblig. | Description |
|---|---|---|---|
| `ligne_excel` | integer | oui | Numéro de ligne **réel** dans Excel (en-tête = 1, 1re donnée = 2). |
| `collecteur` | string | oui | Colonne A. |
| `flux` | string | oui | Une valeur de « Flux concernés », après découpage et `trim`. Libellé conservé tel quel. |
| `collecteur_infos` | object | oui | Infos **du collecteur** (pas du flux). |
| `collecteur_infos.tonnage` | number \| null | oui | Agrégé par collecteur. |
| `collecteur_infos.volume` | number \| null | oui | Agrégé par collecteur. |
| `collecteur_infos.nb_lignes` | integer \| null | oui | Agrégé par collecteur. |
| `collecteur_infos.pourcentage_total` | number \| null | non | Colonne J. |
| `collecteur_infos.distance_km` | number \| null | oui | |
| `collecteur_infos.coordonnees` | object | oui | `{ adresse, ville, code_postal, telephone }`, chaque champ string \| null. |
| `collecteur_infos.favori` | boolean | oui | |

**Règles impératives**

- Tonnage, volume et nombre de lignes sont agrégés **par collecteur** : ne jamais les attribuer, les diviser ni les sommer **par flux**. L'UI les affiche dans un bloc « collecteur », jamais à côté d'un flux.
- `favori: true` ne vaut **pas** validation d'une stratégie ni d'un traitement.

```json
{
  "ligne_excel": 2,
  "collecteur": "Réemploi Matériaux Fictifs SCOP",
  "flux": "Brique",
  "collecteur_infos": {
    "tonnage": 18.4, "volume": 12.2, "nb_lignes": 5, "pourcentage_total": 9.6, "distance_km": 6.8,
    "coordonnees": { "adresse": "12 rue de l'Exemple", "ville": "Villefictive", "code_postal": "99001", "telephone": "00 00 00 00 01" },
    "favori": true
  }
}
```

## 5. Clause — passage d'index (P2)

Un **passage** = une rubrique (ou sous-rubrique) d'une fiche Ekopolis. Une fiche donne donc plusieurs entrées.

| Champ | Type | Oblig. | Description |
|---|---|---|---|
| `id` | string | oui | Stable, lisible : `eko-<fiche-courte>-<rubrique-courte>`. Ne change jamais une fois publié. |
| `fiche_titre` | string | oui | Titre exact de la fiche. |
| `rubrique` | string | oui | Intitulé exact ; sous-rubrique notée `Parent > Enfant`. |
| `url` | string | oui | URL de la fiche (ancre de rubrique si disponible). |
| `date_consultation` | string (date) | oui | Date de lecture de la fiche. |
| `intervention` | string[] | oui | Étiquettes Ekopolis : `Construction`, `Déconstruction`, `Réhabilitation`, `Espace extérieur`, `Projet urbain`. |
| `marche` | string[] | oui | Étiquettes Ekopolis : `Travaux`, `MOE/AMO`, `Diagnostic`, `Conception réalisation`… |
| `document` | string | oui | Étiquette Ekopolis : `CCTP`, `CCAP`, `DPGF/BPU`… |
| `pem` | string[] | oui | Étiquettes Ekopolis : `Tous PEM`, `Béton`, `Briques`, `Substrats fertiles`, `Enrobés`, `Pavés et bordures pierre`. |
| `type_travaux` | enum | oui | `depose` \| `preparation` \| `fourniture_pose` \| `transversal`. **Non fourni par Ekopolis** : tag posé par P2 à la lecture de la rubrique. |
| `strategies` | enum[] | oui | Sous-ensemble de `reemploi`, `reconditionnement`, `gestion_dechets`. Tag P2. |
| `lots` | string[] | oui | Lots auxquels le passage s'applique (vocabulaire ci-dessous). `[]` = tout lot. Tag P2. |
| `texte` | string | oui | Texte du passage source. Chaque élément **surligné** sur la fiche y est remplacé par un **marqueur unique entre crochets** `[libellé]` (ex. `X briques` → `[nombre de briques] briques`). C'est la seule modification autorisée du texte Ekopolis. |
| `a_completer` | object[] | oui | Un objet par trou : `{ marqueur, parametre, aide }`. `marqueur` = sous-chaîne **exacte** présente dans `texte` ; `parametre` = clé attendue dans `parametres_chantier` ; `aide` = libellé du champ de saisie. `[]` si rien à compléter. |
| `mentions_territoriales` | object[] | oui | `{ acteur, objet, portee, a_adapter }`. `portee` : `rubrique` (cité dans le texte du passage) ou `fiche` (contexte ou crédits de la fiche). `[]` si aucune. Une mention de portée `rubrique` est **aussi déclarée comme trou** (`parametre: "reference_territoriale"`) : le rédacteur remplace la référence par celle de son territoire en remplissant un champ, sans réécrire la phrase. |

**Vocabulaire des lots** (le rédacteur peut saisir un libellé libre ; le moteur compare après normalisation) :

| Famille | Lots | Côté | Source |
|---|---|---|---|
| Déconstruction | `Déconstruction`, `Curage`, `Désamiantage`, `Démolition` | **Offre** de ressources (gisements) — c'est le CCTP visé par le sujet | Sujet, Ekopolis |
| Construction | `Lot 1 Maçonnerie`, `Lot 2 Charpente couverture`, `Lot 3 Étanchéité`, `Lot 4 Menuiseries`, `Lot 5 Plâtrerie`, `Lot 6 Plomberie sanitaire chauffage gaz`, `Lot 7 Électricité & ventilation`, `Lot 8 Chape liquide`, `Lot 9 Carrelage & faïence`, `Lot 10 Revêtement sol souple`, `Lot 11 Peinture` | **Demande** de ressources (repose, `fourniture_pose`) | Note des organisateurs + `CCTP.pdf` (liste indicative) |

La démo du palier 1 n'utilise que `Déconstruction`. Les lots de construction servent au palier 2 (dépose et repose dans des lots différents) et à la matrice ([§12](#12-extension--matrice-lots--9-flux)).

| Champ optionnel | Type | Description |
|---|---|---|
| `source` | `"ekopolis"` \| `"cstb"` | Défaut `"ekopolis"`. `"cstb"` = clause type du guide CSTB (extension, voir [RESOURCES](RESOURCES.md)) ; `url` pointe alors vers la page de téléchargement du guide et `rubrique` reprend la numérotation (`X.0.5.4.1 - Produits de réemploi`). |

**Type de travaux** : `depose` = dépose soignée, dépose sélective, curage, démolition. `preparation` = tri, nettoyage, conditionnement, stockage, préparation de granulats. `fourniture_pose` = repose ou mise en œuvre de matériaux de réemploi. `transversal` = suivi, traçabilité, bilan, objectifs (hors filtre de geste, voir §10).

Exemple : [`examples/clause.example.json`](../examples/clause.example.json).

## 6. Table flux → PEM et catégorie de tri (P2)

Relie le libellé « Flux concernés » de l'export :
- aux **étiquettes PEM d'Ekopolis** (pour trouver les clauses) ;
- à la **typologie à 9 flux** donnée par les organisateurs (pour classer et pour la matrice du §12).

| Champ | Type | Oblig. | Description |
|---|---|---|---|
| `defaut` | string | oui | `"Tous PEM"`. |
| `categories_tri` | string[] | oui | Les 9 valeurs admises (ci-dessous). |
| `correspondances[]` | object[] | oui | `{ flux, pem, categorie_tri, a_confirmer?, note? }`. `categorie_tri` vaut `null` si le flux est mixte ou hors des 9 flux. |

**Catégories de tri** (`categorie_tri`) : `papier_carton`, `metal`, `plastique`, `verre`, `bois`, `fraction_minerale` (béton, briques, tuiles, céramiques, pierres), `platre`, `textiles`, `biodechets`.

Règle : normaliser le libellé (minuscules, sans accents, singulier) avant la recherche. Si le flux est absent, `pem = "Tous PEM"` et `categorie_tri = null`. Une clause s'applique à un flux si `clause.pem` contient le PEM du flux **ou** `"Tous PEM"`. La catégorie de tri **ne filtre pas** les clauses : elle sert au classement et à la matrice.

Exemple : [`examples/flux_to_pem.example.json`](../examples/flux_to_pem.example.json).

## 7. RedacteurInput — saisie du rédacteur (P3 → P1)

| Champ | Type | Oblig. | Description |
|---|---|---|---|
| `ligne_excel` | integer | oui | Renvoie à la FluxEntry. |
| `flux` | string | oui | Libellé exact du flux choisi. |
| `lot` | string \| null | oui (peut être null) | `null` → proposition `en_attente`. |
| `strategie` | enum \| null | oui (peut être null) | `reemploi` \| `reconditionnement` \| `gestion_dechets`. `null` → `en_attente`. |
| `parametres_chantier` | object | oui | Clé → valeur (string). Les clés sont les `a_completer[].parametre`. Une même clé (`localisation`, `zone_stockage`…) sert à **toutes** les clauses qui l'utilisent : on la saisit une fois. `{}` accepté. |

Exemple : [`examples/redacteur_inputs.example.json`](../examples/redacteur_inputs.example.json).

## 8. Proposition — sortie du moteur (P1)

| Champ | Type | Oblig. | Description |
|---|---|---|---|
| `ligne_excel` | integer | oui | Traçabilité vers l'export. |
| `collecteur` | string | oui | |
| `flux` | string | oui | |
| `lot` | string \| null | oui | Copie de la saisie. |
| `strategie` | enum \| null | oui | Copie de la saisie. |
| `clause_id` | string \| null | oui | `null` si aucun passage retenu. |
| `fiche_titre` | string \| null | oui | Copié de la clause (le sujet demande de garder titre, rubrique et URL avec la proposition). |
| `rubrique` | string \| null | oui | Idem. |
| `url` | string \| null | oui | Idem. |
| `date_consultation` | string \| null | oui | Idem. |
| `justification` | string | oui | **Une phrase** expliquant le choix (ou l'absence de choix), construite par **gabarit** à partir des filtres appliqués. |
| `a_verifier` | string[] | oui | Ce qui demande vérification (éléments à compléter, statut du collecteur, alternative plus spécifique…). |
| `alertes_territoriales` | string[] | oui | Construites depuis `clause.mentions_territoriales`. `[]` si aucune. |
| `statut` | enum | oui | `proposee` \| `validee` \| `ecartee` \| `en_attente`. |
| `motif` | string \| null | oui | **Obligatoire** si `en_attente` ou `ecartee`. |
| `texte_source` | string \| null | oui | `clause.texte`, avec ses marqueurs. `null` si `clause_id` est null. |
| `texte_prerempli` | string \| null | oui | `texte_source` où chaque marqueur est remplacé par `parametres_chantier[parametre]`. **Calculé par le moteur**, sans génération. `null` si `clause_id` est null. |
| `trous_restants` | string[] | oui | Marqueurs encore présents dans `texte_prerempli` (paramètre non saisi). `[]` si tout est rempli. |
| `texte_adapte` | string \| null | oui | Retouche **facultative** du rédacteur. `null` s'il n'a rien retouché, ce qui est le cas normal. |
| `decision_redacteur` | object \| null | oui | `{ decision: "validee"\|"ecartee"\|"en_attente", motif: string\|null, date }`. `null` tant qu'il n'a pas décidé. |
| `candidats_alternatifs` | string[] | non | Autres `clause_id` compatibles (sert au palier 2 « comparer »). |
| `categorie_tri` | enum \| null | non | Catégorie à 9 flux du flux ([§6](#6-table-flux--pem-et-catégorie-de-tri-p2)). Sert à la matrice. |

**Statuts**

| Statut | Posé par | Quand |
|---|---|---|
| `proposee` | moteur | Lot et stratégie renseignés, au moins un passage trouvé. |
| `en_attente` | moteur ou rédacteur | Lot, stratégie ou source manquant (moteur), ou mise en attente par le rédacteur. |
| `validee` | rédacteur | Texte accepté. Possible seulement si `trous_restants` est vide (ou si une retouche les a traités). Seuls ces textes vont dans le DOCX. |
| `ecartee` | rédacteur | Proposition refusée, avec motif. |

**Motifs standard (moteur)** — à reprendre mot pour mot, joints par ` ; ` s'il y en a plusieurs :

- `Lot non précisé par le rédacteur — voir ligne {n} de l'export`
- `Stratégie non précisée par le rédacteur — voir ligne {n} de l'export`
- `Aucun passage Ekopolis applicable pour « {flux} » / {strategie} / {lot} — voir ligne {n} de l'export`

Exemple : [`examples/propositions.example.json`](../examples/propositions.example.json).

## 8 bis. Du passage source au texte du CCTP

Le rédacteur **ne rédige pas** : il choisit et remplit des champs. Le texte final est obtenu mécaniquement, sans modèle de langage.

| Étape | Qui | Résultat | Exemple (ligne 2) |
|---|---|---|---|
| 1. Indexation | P2, une fois | `clause.texte` : passage Ekopolis, éléments surlignés → `[marqueurs]` | `…dépose soignée des éléments suivants : [PEM à déposer], situés [localisation]…` |
| 2. Saisie | rédacteur, formulaire | `parametres_chantier` : un champ par `a_completer[].parametre` | `pem_a_deposer = "environ 4 000 briques pleines"` |
| 3. Pré-remplissage | moteur (P1), remplacement littéral | `texte_prerempli` + `trous_restants` | `…dépose soignée des éléments suivants : environ 4 000 briques pleines, situés dans les murs de refend…` |
| 4. Retouche (facultative) | rédacteur | `texte_adapte` | `null` dans la démo |
| 5. Validation | rédacteur, un clic | `statut = validee` | — |
| 6. Export | P2 | Le DOCX reprend `texte_adapte` s'il existe, **sinon `texte_prerempli`** | — |

Règles :
- le remplacement est **littéral** : pas d'accord grammatical automatique. P2 formule donc les marqueurs pour qu'une valeur brute s'insère correctement (« des repérages suivants : [référence…] » plutôt que « de [référence…] ») ;
- un paramètre vide laisse le marqueur visible et l'ajoute à `trous_restants` ;
- aucune donnée de l'opération n'est envoyée à un service externe.


## 9. Ligne de suivi (P2)

Un fichier CSV, **une ligne par proposition** (toutes, quel que soit le statut).

| Colonne | Type | Oblig. | Source |
|---|---|---|---|
| `ligne_excel` | integer | oui | Proposition |
| `collecteur` | string | oui | Proposition |
| `flux` | string | oui | Proposition |
| `lot` | string | non | Proposition |
| `strategie` | enum | non | Proposition |
| `clause_id` | string | non | Proposition |
| `fiche_titre` | string | non | Proposition |
| `rubrique` | string | non | Proposition |
| `url` | string | non | Proposition |
| `date_consultation` | date | non | Proposition |
| `statut` | enum | oui | Proposition |
| `motif` | string | si `en_attente` / `ecartee` | `proposition.motif`, sinon `decision_redacteur.motif` |

Exemple : [`examples/suivi.example.csv`](../examples/suivi.example.csv).

## 10. Interface du moteur et règles de correspondance

### Appels (sans UI)

```text
core.engine.propose_clauses(entry, drafter_input, index, pem_table) -> Proposition (statut proposee | en_attente)
    entry         : FluxEntry      → materiau = entry.flux, filiere = entry.collecteur
                                   (le collecteur sert à la traçabilité : il ne détermine pas la stratégie)
    drafter_input : RedacteurInput → lot, strategie, parametres_chantier
    index         : Clause[]
    pem_table     : table flux → PEM et catégorie de tri

core.pipeline.process(export, drafter_inputs, index, pem_table) -> enveloppe « propositions »
    (une Proposition par RedacteurInput ; CLI : python -m core.cli, voir core/README.md)
```

Le sujet nomme la fonction `proposer_clauses(materiau, filiere, lot)` : ces trois informations sont portées par `entry` et `drafter_input`. Le palier 3 exige que `process` fonctionne sur un **second fichier fictif** et produise les mêmes champs.

### Ordre des filtres

1. `document == "CCTP"` **et** `"Travaux" ∈ marche` (et `"Déconstruction" ∈ intervention`).
2. **Type de travaux** compatible avec la stratégie, ou `transversal` :

   | Stratégie | `type_travaux` admis |
   |---|---|
   | `reemploi` | `depose`, `preparation` (et `fourniture_pose` si le lot de repose est visé) |
   | `reconditionnement` | `depose`, `preparation` |
   | `gestion_dechets` | `depose`, `preparation` |

3. **Matériau** : `pem(flux) ∈ clause.pem` ou `"Tous PEM" ∈ clause.pem`.
4. **Stratégie** : `strategie ∈ clause.strategies`.
5. **Lot** : `clause.lots` vide ou contient `lot` (après normalisation).
6. **Classement**, puis choix d'**un** passage principal ; les autres vont dans `candidats_alternatifs`. Ordre :
   1. type de travaux : `depose`, puis `preparation`, puis `fourniture_pose` (le geste prescrit d'abord) ;
   2. fiche générale « Tous PEM » (la fiche de départ du sujet : CCTP de déconstruction) avant les fiches spécifiques à un matériau ;
   3. ordre de l'index.

   Quand le passage retenu est générique et qu'un passage spécifique du **même type de travaux** existe, « à vérifier » le signale (« Un passage plus spécifique existe… : à comparer »). Les passages `transversal` ne sont jamais proposés par le moteur.

### En attente

Avant tout filtrage : si `lot` ou `strategie` est `null` → `en_attente` + motif standard, `clause_id: null`. Les candidats compatibles avec le matériau peuvent être listés dans `candidats_alternatifs` pour aider le rédacteur.
Si aucun passage ne passe les filtres → `en_attente` + motif « Aucun passage… ».
Le nom du collecteur ou `favori` ne doivent **jamais** lever une attente.

## 11. Points à confirmer

| # | Point | Qui | Comment |
|---|---|---|---|
| 1 | Séparateur de « Flux concernés » | P1 | Lecture locale du fichier réel, sans recopier de valeurs. |
| 2 | Formats des colonnes G à L (unités, % en fraction ou en pourcentage, valeurs de Favori) | P1 | Idem, ou question au référent AGYRE. |
| 3 | Sens de « Nombre de lignes » et base du « % du total » | P3 | Question au référent AGYRE (Baptiste OLLIVIER). |
| 4 | Vocabulaire des lots | Tous | Jalon 1. |
| 5 | ~~Règle de classement (§10, étape 6)~~ | P1 | **Fait** : voir §10, étape 6. |
| 6 | Ancres d'URL par rubrique sur Ekopolis | P2 | À la lecture des fiches. |
| 7 | Typologie des flux : la note parle de « tri 7 flux » mais en liste 9 ; la fiche Ekopolis parle de « Tri 8 flux » | Tous | On retient les **9 catégories** de la note ; question au référent AGYRE. |
| 8 | `categorie_tri` des flux mixtes (Menuiserie, Câble, Déchets non dangereux, Enrobé, Terre) | P2 | `null` + `a_confirmer` en attendant. |

## 12. Extension : matrice lots × 9 flux

> À faire **après** le palier 1 (« une fois que vous aurez déjà bien avancé », note des organisateurs).

Vue de synthèse : en lignes les lots (§5), en colonnes les 9 catégories de tri (§6), et dans chaque case le **nombre de propositions validées**. Un `0` signifie « aucune recommandation pour ce flux dans ce lot » : c'est normal, la matrice est creuse.

- Calculée **à partir des Propositions** (aucune nouvelle saisie) : seules les propositions `validee` dont `categorie_tri` n'est pas null comptent.
- Les lots de déconstruction portent l'**offre** (dépose des gisements) ; les lots de construction portent la **demande** (repose ou fourniture de matériaux de réemploi). Une même ressource peut donc apparaître sur deux lignes : dépose de briques en `Déconstruction`, repose en `Lot 1 Maçonnerie`.
- Format CSV : colonne `lot`, puis une colonne par catégorie, dans l'ordre du §6.

Exemple (démo : seule la brique de la ligne 2 est validée) : [`examples/matrice.example.csv`](../examples/matrice.example.csv).

## 13. Évolutions v0.2 (réponses AGYRE) — à implémenter

> **État** : le **core** implémente §13.1 à §13.3 (`core/project.py`, `core/engine.py`, `process(..., project)`, CLI `--projet`). Restent : l'index (départements des mentions, clauses côté demande), l'export texte §13.4, l'UI.

> Source : réponses du référent AGYRE, 2026-12-02 ([RESOURCES](RESOURCES.md)). Cette section décrit la **cible** ; les sections 1 à 12 restent valides. Tous les nouveaux champs sont **optionnels** et leur valeur par défaut reproduit le comportement v0.1.

| # | Décision AGYRE | Conséquence |
|---|---|---|
| 1 | Sortie en **texte** : recommandations CCTP lot par lot | Export `recommandations_<lot>.md` (§13.4). Les CSV (suivi, matrice) restent. |
| 2 | Version **générique** | Le contexte du projet entre dans le moteur (§13.1) ; plus de valeur figée sur l'opération de démo. |
| 3 | On livre le **mécanisme** ; l'intégration dans l'app AGYRE viendra ensuite | Le livrable principal est `core` (API + CLI) ; l'UI est une démonstration. |
| 4 | **Éléments de prescription** d'abord ; rédaction en V2 | V1 = la recommandation (§13.4). V2 = le texte pré-rempli (§8 bis, déjà implémenté). |
| 5 | **Offre et demande**, distinguées dans le code | Champ `cote` (§13.2). |
| 6 | **Localisation** intégrée | Rayon de proximité, acteurs proches, alertes selon le lieu du chantier (§13.3). |

### 13.1 ContexteProjet — nouvelle entrée

Saisi une fois par opération (formulaire de l'UI, ou fichier JSON pour la CLI). Exemple : [`examples/projet.example.json`](../examples/projet.example.json).

| Champ | Type | Oblig. | Description |
|---|---|---|---|
| `nom` | string | non | Libellé de l'opération (fictif dans les exemples). |
| `type_intervention` | enum | oui | Étiquette Ekopolis : `Construction`, `Déconstruction`, `Réhabilitation`, `Espace extérieur`, `Projet urbain`. Remplace le filtre figé « Déconstruction » (§10, étape 1). |
| `cotes` | enum[] | non | `offre` et / ou `demande`. Par défaut, déduit du type (tableau ci-dessous). |
| `localisation` | object | oui | `{ commune, code_postal, departement }` du **chantier** (string). |
| `rayon_proximite_km` | number | non | Rayon par défaut au-delà duquel un collecteur n'est plus « à proximité ». Défaut : **50 km** (AGYRE, 2026-12-02 : « mettons 50 pour le moment »). |
| `rayons_specifiques` | object[] | non | Règles qui modifient le rayon **selon plusieurs paramètres** (demande AGYRE) : `{ rayon_km, flux?, categorie_tri?, strategie?, cote? }`. La règle qui correspond au **plus grand nombre de critères** l'emporte ; à égalité, la première listée. Ex. `{ "categorie_tri": "fraction_minerale", "strategie": "reemploi", "rayon_km": 15 }`. |

| `type_intervention` | `cotes` par défaut |
|---|---|
| `Déconstruction` | `offre` |
| `Réhabilitation` | `offre`, `demande` |
| `Construction`, `Espace extérieur`, `Projet urbain` | `demande` |

Sans ContexteProjet : `type_intervention = "Déconstruction"`, `cotes = ["offre"]`, pas de calcul de proximité (comportement v0.1).

### 13.2 Offre et demande

| Côté | Ce qu'on prescrit | `type_travaux` | Lots | Sources de clauses |
|---|---|---|---|---|
| `offre` | Le devenir des **gisements sortants** du projet : dépose soignée, tri, conditionnement, valorisation | `depose`, `preparation` | Déconstruction, Curage, Désamiantage, Démolition | Ekopolis (fiches « Déconstruction ») |
| `demande` | L'**intégration** de matériaux de réemploi ou recyclés dans les ouvrages neufs | `fourniture_pose` | Lot 1 Maçonnerie … Lot 11 Peinture | Guide CSTB (`X.0.5.4.1` à `.3`), fiches Ekopolis « Construction » (à indexer) |

- **Clause** : champ `cote` (`offre` \| `demande`). S'il est absent, il est déduit : `fourniture_pose` → `demande`, sinon `offre`. Les passages `transversal` valent pour les deux côtés.
- **RedacteurInput** : champ `cote`, défaut `offre`. Un même flux peut faire l'objet de deux saisies : « déposer les briques » (offre, lot Déconstruction) et « reposer des briques de réemploi » (demande, Lot 1 Maçonnerie).
- **Proposition** et **ligne de suivi** : champ `cote` (colonne ajoutée **en fin** du suivi pour ne pas décaler les colonnes existantes).
- **Moteur** (§10) : l'étape 1 accepte une clause si son `intervention` contient le type du projet **ou** la nature du côté (`Déconstruction` pour l'offre, `Construction` pour la demande) — une réhabilitation utilise ainsi les fiches de déconstruction pour ses gisements sortants. L'étape 2 ne garde que les clauses du côté demandé (`offre` : `depose`, `preparation` ; `demande` : `fourniture_pose`).
- **Entrée** : le côté demande utilise **le même format d'export AGYRE** (AGYRE, 2026-12-02) : les collecteurs et plateformes de l'export sont les acteurs auprès desquels s'approvisionner.
- **Motif standard** si le côté n'est pas prévu pour le projet : `Côté « {cote} » non prévu pour un projet de type « {type_intervention} » — voir ligne {n} de l'export`.

### 13.3 Localisation

L'export AGYRE fournit déjà la **distance chantier → collecteur** (`collecteur_infos.distance_km`), calculée par AGYRE. On ne géocode pas : on s'appuie sur cette distance et sur la localisation du chantier.

Nouveaux champs de la **Proposition** :

| Champ | Type | Description |
|---|---|---|
| `acteurs_proches` | object[] | Tous les collecteurs de l'export qui acceptent ce flux, triés par distance (inconnue en dernier) : `{ ligne_excel, collecteur, distance_km, dans_rayon }`. |
| `rayon_proximite_km` | number | Rayon appliqué à cette proposition (après règles spécifiques). |
| `cote` | enum | Voir §13.2. |

Règles (gabarits fixes, aucune décision automatique) :
- **aucun collecteur dans le rayon** pour ce flux → « à vérifier » : « Aucun collecteur à moins de {rayon} km n'accepte « {flux} » : vérifier la faisabilité de la stratégie {stratégie}. » ;
- **le collecteur de la ligne est hors rayon** mais d'autres sont dans le rayon → « à vérifier » : « Le collecteur de la ligne {n} est à {d} km, au-delà du rayon de {rayon} km ; {k} collecteur(s) dans le rayon accepte(nt) ce flux. » ;
- la distance **ne décide jamais** de la stratégie à la place du rédacteur ;
- **alertes territoriales selon le lieu du chantier** : chaque mention territoriale porte le territoire qu'elle vise (`mentions_territoriales[].departements`, ex. `["93"]` pour Plaine Commune). Si le département du chantier n'en fait pas partie → alerte « à adapter » ; s'il en fait partie → simple rappel.

### 13.4 Export texte : recommandations lot par lot

Un fichier **Markdown** par lot (`recommandations_<lot>.md`), lisible tel quel et modifiable. Exemple : [`examples/recommandations_Deconstruction.example.md`](../examples/recommandations_Deconstruction.example.md).

Contenu, pour chaque lot :
1. **En-tête** : opération, type d'intervention, lieu du chantier, rayon de proximité, fichier source, index utilisé, date.
2. **Côté offre**, puis **côté demande** : une recommandation par proposition `validee` (puis `proposee`, marquée « à valider ») :
   - gisement : flux, ligne Excel, stratégie, type de travaux ;
   - prescription : passage de référence (fiche, rubrique, URL, date de consultation) et justification ;
   - acteurs à proximité (avec la distance, et la mention « candidat, à confirmer ») ;
   - éléments à préciser dans le CCTP (les trous), points à vérifier, alertes territoriales ;
   - autres passages possibles.
3. **En attente / écartées** : flux, ligne Excel, motif.
4. **(V2, optionnel)** : le texte pré-rempli de chaque clause validée, sous la recommandation.

Les CSV (`CCTP_<lot>.csv`, `suivi.csv`, `matrice.csv`) restent produits.
