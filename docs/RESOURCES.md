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
