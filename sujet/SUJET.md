---
defi: 04
titre: DU PEMD AU CCTP
accroche: proposer_clauses(materiau, filiere, lot)
sous_titre: Des clauses techniques pour le marché de déconstruction
version: v3
---

## Introduction

Le diagnostic PEMD inventorie les produits, équipements, matériaux et déchets d'une opération. À partir de la grille Démoclès, l'outil d'AGYRE rapproche ces gisements des filières locales selon leur nature et la localisation du chantier.

Pour la maîtrise d'œuvre, il reste à traduire la stratégie retenue en prescriptions de travaux. Ta mission est de relier l'export d'AGYRE au clausier d'Ekopolis pour préparer le cahier des clauses techniques particulières (CCTP) de déconstruction.

> ℹ️ **Périmètre de la journée :** construis un module autonome à partir du classeur fourni. Il doit pouvoir être raccordé ultérieurement à l'application d'AGYRE.

### Le parcours du rédacteur

- Importer l'export, sélectionner un flux et examiner les collecteurs associés.
- Préciser la stratégie à prescrire, par exemple la dépose soignée en vue du réemploi, et le lot de travaux concerné.
- Vérifier le passage source sur Ekopolis, adapter la clause au chantier et valider le texte à intégrer au CCTP.

## Considérations techniques

Le prototype fonctionne de façon autonome. Sépare le traitement des données de l'interface de démonstration pour qu'AGYRE puisse appeler le même module depuis son propre outil.

> ℹ️ **Confidentialité :** traite le classeur localement et conserve-le dans l'espace privé du défi. Consulte les fiches publiques d'Ekopolis sans transmettre les données de l'opération.

### Entrée Excel et sortie attendue

Lis la feuille « Export » du fichier XLSX fourni. Ses 7 lignes décrivent des collecteurs. Pour chaque proposition, conserve le numéro de ligne, le collecteur et le libellé du flux afin de pouvoir remonter à la source.

Le rédacteur renseigne le lot et confirme la stratégie (réemploi, reconditionnement ou gestion des déchets). En sortie, associe au texte proposé sa référence Ekopolis, les points à compléter et la décision du rédacteur.

### Règles de correspondance

- Filtre d'abord sur le CCTP et le type de marché. Distingue les travaux de dépose, de préparation et de fourniture ou pose.
- Compare ensuite le matériau, la filière et le lot. Explique le choix en une phrase et indique ce qui demande vérification.
- Si le lot, la stratégie ou la source manque, affiche le motif et garde la proposition en attente. Le nom du collecteur ne suffit pas à établir le traitement prévu.

> ℹ️ **Ancrage territorial :** certaines clauses citent la charte de Plaine Commune. Signale les objectifs, acteurs ou lieux à adapter en fonction du lieu réel du chantier.

### Pistes de réalisation

Un petit index local de fiches Ekopolis et une table de correspondance suffisent pour démarrer. Conserve l'URL et la date de consultation. Le choix du langage et de l'interface revient à l'équipe.

## Starter Pack

### Fichier d'entrée fourni par AGYRE

`261126_165527_3F-La-Boliere_collecteurs-associes.xlsx`

> ℹ️ **Données sensibles :** ce fichier n'est pas dans le repo. Demande-le à l'équipe organisatrice, il t'est envoyé par Smash ou par email. Place-le dans `starter-pack/` (ignoré par git) et ne le pousse jamais.

La feuille « Export » compte 12 colonnes. « Collecteur » et « Flux concernés » permettent de retrouver les candidats pour un flux. Les coordonnées et la distance décrivent le collecteur associé.

> ℹ️ **Lecture des données :** le tonnage, le volume et le nombre de lignes sont agrégés par collecteur. Ne les attribue pas à un flux individuel. Le champ « Favori » ne vaut pas validation d'une stratégie.

### Deux essais à partir du classeur

- **Ligne 2** · Sélectionne « Brique » dans « Flux concernés ». Pour cet essai, le rédacteur précise le lot déconstruction et envisage une dépose soignée en vue du réemploi. Ces choix sont des hypothèses de démonstration.
- **Ligne 3** · Sélectionne « Béton » et laisse la stratégie ouverte. Le résultat attendu est une demande de précision, avec un renvoi à la ligne source.

### Base de clauses techniques

[https://www.ekopolis.fr/clausier](https://www.ekopolis.fr/clausier) (lien repris dans `starter-pack/Base de donnée-clausier source.docx`)

Fiche de départ · CCTP de déconstruction. Recherche un passage applicable au geste prescrit. Conserve le titre, la rubrique et l'URL de la fiche avec la proposition, pour que le rédacteur puisse vérifier et adapter le texte.

## Fonctionnalités

Le palier 1 constitue le minimum à démontrer. Une fois ce parcours opérationnel, choisis les améliorations qui aident le mieux le rédacteur à arbitrer entre plusieurs prescriptions.

### Palier 1 : de la stratégie à la clause validée

- Je veux importer le XLSX, retrouver les collecteurs associés à un flux et préciser la stratégie à prescrire. Si le choix reste ouvert, la ligne reste en attente.
- Je veux lire la clause candidate, sa justification et le passage Ekopolis associé pour vérifier la pertinence de la proposition.
- Je veux modifier la prescription et compléter les paramètres du chantier, puis valider ou écarter la proposition.
- Je veux exporter les clauses validées par lot. AGYRE doit pouvoir lancer ce même traitement par un appel documenté, indépendamment de l'écran de démo.

### Palier 2 : arbitrage et traçabilité

- Je veux comparer deux clauses candidates et conserver le motif de ma décision, notamment si la dépose et la repose relèvent de lots différents.
- Je veux revoir le texte source à côté de mon adaptation pour identifier les prescriptions que j'ai modifiées.

### Palier 3 : traitement de plusieurs opérations

- En tant qu'intégrateur, je veux appeler le traitement sur un second fichier fictif et retrouver les mêmes champs en sortie, sans passer par l'interface.

### Bonus

- Lorsqu'une clause validée concerne plusieurs gisements du même lot, regrouper le texte une seule fois en conservant les références aux lignes et aux flux associés.

## Livrables et démonstration

Présente le module et un extrait modifiable du CCTP de déconstruction. Baptiste OLLIVIER, référent AGYRE, présente le défi le matin, répond aux questions techniques dans la journée et participe à la restitution finale.

### Déroulé de la démonstration

- Importe le classeur fourni. Retrouve « Brique » en ligne 2, puis précise le lot déconstruction et l'hypothèse de réemploi.
- Ouvre le passage Ekopolis sur la dépose soignée, adapte le texte au cas étudié et valide-le. Pour « Béton » en ligne 3, laisse la stratégie en attente.
- Exporte le lot déconstruction. Vérifie que la clause validée figure dans le CCTP et que le suivi indique pourquoi « Béton » reste en attente.

### Éléments à remettre à AGYRE

- Le code du module et un README avec la commande de lancement, les dépendances et un exemple d'appel indépendant de l'interface.
- La correspondance entre les colonnes Excel et les champs du module, les compléments saisis par le rédacteur et un exemple de sortie.
- Un export éditable par lot (DOCX ou texte) et un fichier de suivi reliant chaque proposition à la ligne Excel, au flux, à la source Ekopolis et à la décision.

> ℹ️ **Critère de réussite :** une autre équipe peut relancer le prototype avec les exemples remis, retrouver la source de chaque texte validé et comprendre pourquoi une ligne est restée en attente.
