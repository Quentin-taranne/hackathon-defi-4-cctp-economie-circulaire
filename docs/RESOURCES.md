# Inventaire des ressources

> Mis à jour le 2026-12-02. Par défaut, une nouvelle ressource va dans `ressources/` (ignoré par git) ; on ne la versionne qu'après accord explicite. Ajoutez-la ensuite à ce tableau.
> `README.md` et `sujet/` (SUJET.md, SUJET.pdf) font foi et ne sont pas repris ici.

## Synthèse

| Fichier | Type | Versionné ? | Contenu | Usage pour le défi | Rôle |
|---|---|---|---|---|---|
| `261126_165527_3F-La-Boliere_collecteurs-associes.xlsx` (racine du repo) | XLSX, **donnée sensible** | Non (ignoré par `*.xlsx`) | Export réel de l'application d'AGYRE, opération 3F La Bolière. Une feuille « Export », zone A1:L8 (en-tête + 7 collecteurs). **Seule la ligne d'en-tête a été lue.** | Fichier d'entrée de la démo. Confirme les 12 colonnes ([CONTRACTS §3](CONTRACTS.md#3-correspondance-colonnes-excel--champs)). | P1 (import), P3 (démo) |
| `Cahier_des_charges_AGYRE.pptx` (racine) | PPTX, 6 diapositives | Oui (commit `63d0df2`) | Le sujet v3 en diapositives, identique à `sujet/SUJET.md`. Les notes de présentateur citent les sources : dossier de candidature AGYRE SAS du 20/11/2026, diapositives 2, 3, 5 et 7 de la présentation APP AGYRE, fiches Ekopolis `clausier` et `elements-destination-du-cctp-1`. | Aucun nouveau format ni nouvelle tâche. Confirme que la fiche de départ est `elements-destination-du-cctp-1`. | Tous (lecture) |
| `Presentation_APP Agyre.pptx` (racine) | PPTX, 8 diapositives, 52 images | Oui (commit `63d0df2`) — **à confirmer** : document commercial, peut-être non destiné à être publié | Présentation commerciale de l'APP AGYRE : contexte (impact des matériaux, déchets du BTP), cartographie des acteurs, liens gisements ↔ exutoires, « Clausier économie circulaire par corps d'état, sélection par marché », cadres REP PMCB / RE2020 / CSRD, cibles. | Contexte métier pour la restitution. Conforte le filtrage **par marché** et **par lot (corps d'état)**. Aucune donnée d'opération. | P3 (restitution) |
| `starter-pack/Base de donnée-clausier source.docx` | DOCX (versionné) | Oui | Contient uniquement le lien <https://www.ekopolis.fr/clausier> (non ouvert, d'après la consigne). | Pointeur vers la base de clauses. | P2 |
| Note des organisateurs « logiques réglementaires de la construction » (message, 2026-12-02) | Texte | — (résumé ici) | Construction (= **demande** de ressources) et déconstruction (= **offre**) ; le but est de les mettre en relation. Liste indicative de 11 lots de CCTP (Maçonnerie → Peinture). Typologie à **9 flux** : papier/carton, métal, plastique, verre, bois, fraction minérale (béton, briques, tuiles, céramiques, pierres), plâtre, textiles, biodéchets. Logique **matricielle** lots × flux, avec beaucoup de 0, ce qui est normal. À utiliser « une fois que vous aurez déjà bien avancé ». | Vocabulaire des lots, `categorie_tri`, extension matrice. Ne change pas le palier 1. | Tous ; P2 (table) |
| `CCTP.pdf` (racine) | PDF, 145 p. | Non (non suivi, **non ignoré**) | CCTP **classique** de construction (extension d'une école en ossature bois, 2012). Contient les noms du maître d'ouvrage, l'adresse et l'auteur. Structure : maître d'ouvrage, **décomposition en 11 lots** (identiques à la note), puis pour chaque lot « A. Généralités » + « B. Description particulière ». **Aucune** occurrence de réemploi, recyclage, valorisation ou économie circulaire ; les déchets se limitent à « tri sélectif… dans le respect de la législation en vigueur » et au guide ADEME de 1998. | Montre ce qu'on veut changer et **où insérer** les clauses (A. Généralités de chaque lot). Source de la liste des lots. | P3 (restitution), P2 (structure DOCX) |
| `Extrait CCTP_ AMO EC et réemploi, EE.pdf` (racine) | PDF, 3 p. (dont 1 blanche) | Oui (commit `06f0268`) | Lot n°6 « Impact carbone et réemploi des matériaux » d'un marché d'**AMO**. Volet 1 : visite, diagnostic ressources, ACV (ISO 14040/14044). Volet 2 : **rédaction d'articles à intégrer dans les DCE de déconstruction et de construction**, suivi de chantier, traçabilité, interface avec les repreneurs. Volet 3 : conseil (PLUi, charte), expertise carbone, économique et sociale. | Contexte : notre module outille exactement la prestation « rédaction d'articles pour les DCE ». Pas un CCTP travaux : rien à indexer. | P3 (restitution) |
| `CSTB-Document-Aide-Prescription-Produits-Issus-Economie-Circulaire.pdf` (racine) | PDF, 12 p., V2 du 07/07/2026 | Oui (commit `06f0268`) | Guide du CSTB, extrait de Bati CCTP. Clauses types de **CCTP travaux**, valables pour n'importe quel lot : `X.0 GÉNÉRALITÉS – Lot X > X.0.5.4 PEM issus de l'économie circulaire` avec `.1 Produits de réemploi` (référentiel ReQPR, double sous-détail de prix réemploi / neuf, VISA de la MOE, DOE), `.2 Produits neufs circulaires` (démontabilité, matière recyclée, FDES/PEP, Ecoscale), `.3 Formations` (référent EC, formation à la dépose soignée). Plus des exigences pour le **règlement de consultation** et des annexes. Clauses indicatives, à adapter. | Seconde source de clauses, **côté construction** (`fourniture_pose`), pour les lots 1 à 11. Confirme le placement dans les Généralités de chaque lot. | P2 (extension), P3 |
| Réponses du référent AGYRE (questions / réponses, transmises le 2026-12-02) | Texte | — (résumé ici) | 1. Sortie attendue : **texte**, recommandations CCTP **lot par lot**. 2. Partir d'une version **générique** (type de projet, localisation, gisements). 3. L'équipe construit le **mécanisme d'automatisation** ; l'intégration dans l'app AGYRE sera faite plus tard par un développeur. 4. Fournir des **éléments de prescription**, pas rédiger le CCTP ; un fichier de rédaction en V2 si le temps le permet. 5. Traiter l'**offre et la demande** (déconstruction et construction), distinguées dans le code. 6. **Intégrer la localisation** : la prescription dépend de la distance projet ↔ acteurs. | **Change le périmètre** : voir [CONTRACTS §13](CONTRACTS.md#13-évolutions-v02-réponses-agyre--à-implémenter) et TASKS « v0.2 ». | Tous |
| `ressources/` | dossier | — | **Absent** pour l'instant. | Destination des prochaines ressources. | — |

## Clausier Ekopolis (consulté le 2026-12-02)

Pages publiques, toutes accessibles (HTTP 200). Aucune donnée d'opération n'a été transmise.

### Facettes de recherche — <https://www.ekopolis.fr/clausier>

- **Type d'intervention** : Construction, Déconstruction, Réhabilitation, Espace extérieur, Projet urbain.
- **Type de marché** : MOE/AMO, Travaux, Diagnostic, Conception réalisation, Contrôleur technique, Assurance, MOEU/AMOU, OPCU/OPCIC.
- **Document concerné** : CCTP, CCAP, DPGF/BPU, Règlement de consultation, Acte d'engagement, Documents assurantiels, Documents d'urbanisme.
- **Produits, équipements et matériaux** : Tous PEM, Béton, Briques, Substrats fertiles, Enrobés, Pavés et bordures pierre.
- **Pas de facette « type de travaux »** : la distinction dépose / préparation / fourniture-pose est un **tag à poser nous-mêmes** par rubrique (P2).
- Clauses issues du projet « Métabolisme urbain 2 » de Plaine Commune, publiées avec le soutien de la Métropole du Grand Paris.

### Fiche 1 — « Éléments à destination du CCTP - Marché de travaux - Déconstruction »
<https://www.ekopolis.fr/clausier/elements-destination-du-cctp-1> · Étiquettes : Déconstruction, Travaux, CCTP, Tous PEM.
Légende de la fiche : éléments à compléter **surlignés**, clause en noir, conseils en italique.
Rubriques : Contexte… · Objectifs d'économie circulaire · Installations de chantier (Plans d'installation, Base-vie) · Prestations à la charge de l'entreprise : Étude des diagnostics ; Identification de repreneurs… ; **Réalisation des travaux de dépose soignée / conditionnement / stockage…** ; Reprise des PEM pour réemploi ; Curage et déconstruction sélective ; Tri 8 flux ; Filières de valorisation ; **Suivi et traçabilité** ; Bilan de la démarche.
À compléter : taux de réemploi `X%`, taux de valorisation `XX%`, `tests de dépose XXX…`, `[à personnaliser…]`.
**Mentions territoriales dans le corps du texte** : « Charte économie circulaire » de Plaine Commune (Contexte, Objectifs, Base-vie) ; outils de Plaine Commune sur transfert.plainecommune.fr (Identification de repreneurs).

### Fiche 2 — « Clauses techniques pour la dépose de briques (réemploi) - Marché de travaux »
<https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1> · Étiquettes : Déconstruction, Réhabilitation, Espace extérieur, Travaux, CCTP, Briques.
Rubriques : Présentation de la démarche · Le test de dépose complémentaire · Recherche d'exutoires / repreneurs · **La dépose sélective** · Le tri · Le nettoyage · **Le conditionnement et le stockage** · La traçabilité.
À compléter : `X briques, localisées à l'endroit Y et ayant eu pour usage Z`, `valorisées en X`, `l'espace couvert X`.
Mentions territoriales : seulement dans les crédits (Plaine Commune, Métropole du Grand Paris), pas dans le corps du texte.

### Fiche 3 — « Clauses techniques pour la valorisation du béton - Marché de travaux »
<https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortants-2> · Étiquettes : Déconstruction, Réhabilitation, Travaux, CCTP, Béton.
Rubriques : Travaux de curage · Travaux de démolition · Évacuation et valorisation du béton · **Moyen de préparation des granulats… type 1** · …granulats VRD · Traçabilité des matériaux.
À compléter : `[préciser les matériaux indésirables…]`, `[préciser la liste des matériaux spécifiques à l'opération…]`, `[matériau 1] [localisation]`, `[préciser l'usage]`.
Mentions territoriales : seulement dans les crédits.

## Écarts relevés par rapport au cadrage initial

| # | Écart | Conséquence |
|---|---|---|
| 1 | Les ressources sont à la **racine du repo**, pas dans `starter-pack/` ni dans `ressources/`. | Le XLSX est bien ignoré (`*.xlsx`) partout. Les deux `.pptx` ont été versionnés à la racine (commit `63d0df2`). Le README prévoit que le XLSX soit dans `starter-pack/`. |
| 2 | Les « coordonnées » sont **Adresse, Ville, Code postal, Téléphone** (pas de lat/long) ; une colonne **« % du total »** existe. | `collecteur_infos.coordonnees{…}` et `pourcentage_total` ajoutés au contrat FluxEntry. |
| 3 | Séparateur de « Flux concernés », unités et formats des colonnes G à L : **non vérifiables** en lisant seulement l'en-tête. | Marqués « à confirmer » (P1, en local). |
| 4 | Ekopolis n'a **pas de facette « type de travaux »**. | `type_travaux` est un tag interne posé par P2 ; ajout de la valeur `transversal` pour les rubriques de suivi / traçabilité. |
| 5 | La charte de Plaine Commune n'est citée **dans le corps du texte** que dans la fiche CCTP déconstruction. | `mentions_territoriales[].portee` = `rubrique` ou `fiche`. |
| 6 | `.gitignore` contenait `*.csv` : les exemples CSV auraient été ignorés. | Exception `!examples/*.csv` ajoutée. |
| 7 | Les lots de la note (construction, 1 à 11) ne sont pas ceux de la démo (lot « Déconstruction »). | Deux familles de lots dans [CONTRACTS §5](CONTRACTS.md#5-clause--passage-dindex-p2) : déconstruction (offre) et construction (demande). |
| 8 | « Tri 7 flux » annoncé, mais 9 flux listés ; Ekopolis parle de « Tri 8 flux ». | 9 catégories retenues (`categorie_tri`) ; question au référent ([CONTRACTS §11](CONTRACTS.md#11-points-à-confirmer)). |
| 9 | Nouvelle logique matricielle lots × flux. | Extension documentée ([CONTRACTS §12](CONTRACTS.md#12-extension--matrice-lots--9-flux), `examples/matrice.example.csv`), après le palier 1. |
| 10 | Le guide CSTB est une seconde source de clauses (construction), en plus d'Ekopolis. | Champ optionnel `source` sur Clause ; indexation en extension seulement. **Dépassé par l'écart 14** : le côté construction entre dans le périmètre. |
| 11 | Sortie attendue en **texte** lot par lot ; l'équipe exporte du CSV. | Nouvel export `recommandations_<lot>.md` ([CONTRACTS §13.4](CONTRACTS.md#134-export-texte--recommandations-lot-par-lot)) ; les CSV restent pour le suivi et la matrice. |
| 12 | V1 = **éléments de prescription** ; nous produisons déjà un texte pré-rempli. | Le texte pré-rempli devient la **V2** (« fichier de rédaction ») ; le livrable principal est la recommandation. |
| 13 | Version **générique** demandée ; le moteur filtre en dur sur l'intervention « Déconstruction ». | Contexte projet en entrée (type d'intervention, localisation) : [CONTRACTS §13.1](CONTRACTS.md#131-contexteprojet--nouvelle-entrée). |
| 14 | **Offre et demande** à traiter ; seule l'offre (déconstruction) est implémentée. | Champ `cote` (`offre` / `demande`) sur Clause, saisie et Proposition ; clauses de construction à indexer (Ekopolis « Construction », guide CSTB) : [CONTRACTS §13.2](CONTRACTS.md#132-offre-et-demande). |
| 15 | **Localisation** à intégrer ; seule la distance de l'export est affichée. | Rayon de proximité, acteurs proches par flux, alertes territoriales selon le lieu du chantier : [CONTRACTS §13.3](CONTRACTS.md#133-localisation). |
