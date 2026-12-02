# Persona, pitch et effet « waouh »

> Document de travail de l'équipe. Les personas sont **fictifs**. Chaque chiffre porte son statut : **mesuré** (calculé par nous sur les documents fournis), **sourcé** (repris d'une source citée) ou **à mesurer** (protocole ci-dessous). On ne montre au jury aucun chiffre qui n'a pas l'un de ces statuts.

## 1. Persona principal : Camille, architecte maître d'œuvre

> Version détaillée (ressources de départ, mission, pourquoi l'appli est indispensable) : [`PERSONA.md`](PERSONA.md).

| | |
|---|---|
| **Qui** | Camille Durand, 38 ans, architecte associée d'une agence de maîtrise d'œuvre de 6 personnes à Saint-Pierre (La Réunion). |
| **Mission** | Réhabilitation lourde d'une résidence de logements sociaux pour un bailleur : curage complet, démolition d'une aile. |
| **Ce qu'elle a en main** | Le diagnostic PEMD (grille Démoclès) du prestataire, et l'export AGYRE : 7 collecteurs locaux et les flux qu'ils acceptent. |
| **Échéance** | Le DCE part dans 3 semaines. Le CCTP de déconstruction n'est pas commencé. |
| **Demande du bailleur** | « Des objectifs de réemploi dans les marchés, et un bilan à la fin. » Pas d'AMO économie circulaire budgété. |
| **Habitude** | Repartir du CCTP de la dernière opération : « Démolition et évacuation à la décharge publique… ». |
| **Ce qu'elle connaît** | Ekopolis, de nom. Elle l'a ouvert une fois : des fiches longues, écrites pour Plaine Commune (Seine-Saint-Denis). |

> « Je sais qu'il faut faire du réemploi. Mais je n'ai pas le temps de lire trente fiches pour écrire trois articles, et je ne signerai pas une clause que je ne peux pas justifier. »

**Ses peurs**
- Une clause inadaptée au chantier, qui se paie en avenant ou en litige.
- Laisser passer une référence à la charte de Plaine Commune dans un CCTP réunionnais.
- Ne pas savoir répondre au bailleur : « D'où vient cette clause ? Pourquoi pas le béton ? »

**Pour elle, c'est réussi si**
- les articles d'économie circulaire sont prêts pour le lot déconstruction ;
- chaque texte a sa source ;
- ce qui reste à décider est listé, avec la raison.

### Personas secondaires

| Persona | Besoin | Ce que le module lui donne |
|---|---|---|
| **Intégrateur AGYRE** (développeur) | Appeler le traitement depuis l'application AGYRE, sans écran. | `python -m core.cli` / `core.pipeline.process`, entrées-sorties JSON documentées (`CONTRACTS.md`). |
| **Chargé d'opération du bailleur** (maîtrise d'ouvrage) | Contrôler et suivre la démarche de réemploi. | `suivi.csv` : chaque ligne de l'export → décision, source, motif. `matrice.csv` : lots × 9 flux. |

## 2. Avant / après : la journée de Camille

| Moment | **Avant** (sans le module) | **Avec le module** (écran) |
|---|---|---|
| Ouvrir l'export AGYRE | Un tableau de 7 collecteurs. Que faire de « Brique, Tuile, Pierre » ? | **Écran 1** : choix du flux « Brique », collecteurs associés, distance. « Favori » est signalé comme non décisif. |
| Trouver la bonne clause | Ouvrir Ekopolis, parcourir les fiches : rien que les 3 fiches utiles font **4 400 mots** (mesuré). | **Écran 2** : lot « Déconstruction » + stratégie « réemploi » → **1 passage** proposé, avec la phrase qui explique pourquoi et 5 alternatives. |
| Adapter au chantier | Copier-coller, chercher les « X », « XX % », « [à personnaliser] » dans le texte. | Un champ par trou ; le texte se complète en direct ; il reste surligné tant qu'un trou n'est pas rempli. |
| Éviter le piège territorial | La référence à Plaine Commune passe inaperçue. | **Alerte** « Ancrage territorial » sur la proposition. |
| Le béton : pas encore décidé | Soit on écrit une clause au hasard, soit on oublie. | Statut **En attente**, avec le motif « Stratégie non précisée par le rédacteur — voir ligne 3 de l'export ». Le module refuse de décider à sa place. |
| Livrer | Un Word, sans trace de l'origine des textes. | **Écran 3** : `CCTP_Deconstruction.csv` (texte + source), `suivi.csv`, `matrice.csv`. |

## 3. Chiffres « waouh »

| # | Chiffre | Statut | Source / calcul | Comment le montrer |
|---|---|---|---|---|
| 1 | Un CCTP « classique » de **145 pages** (≈ 60 000 mots) : **0** occurrence de « réemploi », « recyclage », « valorisation », « économie circulaire » ou « dépose soignée ». Ses déchets renvoient à un guide ADEME de **1998**. | **Mesuré** | `CCTP.pdf` fourni par les organisateurs (recherche plein texte) | Slide d'ouverture : la page de garde du CCTP, puis le compteur « réemploi : 0 ». |
| 2 | Taux national de réemploi-réutilisation : **0,1 %**. | **Sourcé** | Présentation APP AGYRE, d'après les chiffres REP PMCB / ADEME | Juste après le n° 1 : « voilà pourquoi ». |
| 3 | Le BTP produit **70 %** du tonnage de déchets (France hexagonale) ; **56 %** de l'impact carbone d'un bâtiment vient de ses matériaux. | **Sourcé** | Présentation APP AGYRE (ADEME, Circle Economy, GNI, Cerema, Irstea) | Contexte, une phrase. |
| 4 | Pour une brique, **1 passage de 288 mots** à relire au lieu de **4 400 mots** répartis sur 3 fiches, soit **15 fois moins** à lire. | **Mesuré** | Index réel du clausier : 3 fiches, 29 passages, 4 417 mots ; proposition « Brique / réemploi » | Pendant la démo, à l'écran 2. |
| 5 | **100 %** des clauses validées portent leur source (fiche, rubrique, URL, date) et leur ligne Excel. **0 mot** généré par une IA. | **Mesuré** (garanti par les tests) | `tests/test_integration.py`, `CONTRACTS.md` §8 bis | Ouvrir `suivi.csv` à l'écran 3. |
| 6 | **Temps gagné par clause** (le « ça sauve 3 jours »). | **À mesurer** | Chrono duel, protocole ci-dessous | Chiffre clé du pitch, une fois mesuré. |

### Protocole du chrono duel (à faire aujourd'hui, 20 min)

- **Tâche** : pour la ligne 2 (Brique, lot Déconstruction, réemploi), produire un texte de CCTP adapté au chantier, avec sa source notée dans un tableau de suivi.
- **Manuel** : une personne de l'équipe qui n'a pas codé l'index part de <https://www.ekopolis.fr/clausier>, trouve le passage, le copie, remplit les trous et note la source dans un tableur.
- **Module** : la même tâche dans l'UI, en partant de l'import.
- Chronométrer les deux. Refaire le module sur la ligne 3 (Béton, gestion des déchets).
- **Extrapolation honnête** : temps gagné par clause × nombre de couples collecteur × flux de l'opération (16 dans l'export fictif ; à compter en local sur le vrai fichier, sans diffuser les données). Annoncer le chiffre comme « estimé sur notre chrono ».

Exemple de formule pour la slide : « *N* min gagnées par clause × 16 gisements = *X* heures, soit *Y* jours de rédaction par opération ».

## 4. Effets « waouh » pour la démo

1. **Le CCTP fantôme.** Ouvrir sur la page de garde du CCTP de 145 pages, puis le compteur « réemploi : 0 ». Enchaîner sur l'import de l'export AGYRE.
2. **L'alerte réunionnaise.** Le passage proposé vient d'une fiche écrite pour Plaine Commune. Le module le signale : « Ancrage territorial — remplacer par les objectifs, acteurs et outils applicables au territoire réel du chantier ». Pour un jury à Saint-Pierre, ça parle tout de suite.
3. **Le refus de décider.** Béton, stratégie laissée ouverte : le module ne propose rien, et dit pourquoi en renvoyant à la ligne 3. Message : « on ne signe pas à votre place ».
4. **Le fil d'Ariane.** Ouvrir `suivi.csv` : de la ligne Excel jusqu'à l'URL Ekopolis, en un coup d'œil.
5. **La matrice creuse.** Lots × 9 flux, presque que des 0 : « chaque 0 est une opportunité de réemploi non prescrite ».

## 5. Revue des fonctionnalités

### Ce qui marche aujourd'hui

| Fonction | Palier |
|---|---|
| Import XLSX / CSV, flux et collecteurs, ligne Excel conservée | 1 |
| Lot + stratégie → 1 clause justifiée, alternatives, à vérifier, alertes territoriales | 1 |
| Trous remplis par formulaire, retouche facultative, sans génération | 1 |
| Valider / Écarter / Mettre en attente, avec motif | 1 |
| CCTP par lot, suivi, matrice en CSV ; appel sans UI (CLI) | 1 |
| Regroupement d'une clause commune à plusieurs gisements du même lot (export CCTP) | Bonus |

### Propositions pour l'après-midi (impact sur le pitch / effort)

| Priorité | Fonction | Pourquoi | Effort | Qui |
|---|---|---|---|---|
| **P0** | **Bandeau de synthèse** en haut du dossier : lignes traitées, validées, en attente, « 100 % sourcées » | Rend les chiffres n° 5 et n° 6 visibles à l'écran | 30 min | P3 |
| **P0** | **Matrice lots × 9 flux** affichée en carte de chaleur dans l'UI | Effet n° 5, données déjà calculées (`exports.matrix`) | 45 min | P3 |
| **P0** | **Recommandations texte lot par lot** (`recommandations_<lot>.md`) | **Exigé par AGYRE** (réponses du 2026-12-02) ; le sujet demande aussi « un extrait modifiable du CCTP » | 45 min | P2 |
| **P1** | **Palier 2** : comparer deux passages côte à côte, choisir l'alternative, garder le motif ; différences source / texte final | Palier officiel ; les alternatives existent déjà | 2 h | P1 + P3 |
| **P1** | **Palier 3** : second export fictif + appel CLI | Palier officiel, presque gratuit maintenant | 20 min | P1 |
| **P0** | **Localisation** : contexte projet, acteurs à proximité, alertes selon le lieu du chantier | **Exigé par AGYRE** ; renforce l'effet n° 2 | 1 h 30 | P1 + P3 |
| **P1** | **Offre et demande** : côté construction (guide CSTB), champ `cote` | **Exigé par AGYRE** | ½ journée | P1 + P2 |

**Recommandation** : suivre l'ordre de `TASKS.md` « v0.2 » (texte → localisation → offre / demande → générique). Le palier 3 tombe avec l'étape « générique ». Le palier 2 passe après.

### À ne pas faire ou dire
- Attribuer un tonnage à un flux, que ce soit à l'écran ou dans le pitch : il est agrégé par collecteur.
- Valider automatiquement, ou laisser entendre que « Favori » vaut décision.
- Ajouter de l'IA générative : notre argument, c'est justement « zéro mot inventé ».
- Montrer des valeurs du vrai export à l'écran au-delà de ce qu'exige la démo.

## 6. Trame du pitch (3 min)

| Temps | Contenu | Support |
|---|---|---|
| 0:00–0:30 | **Accroche** : « 145 pages de CCTP, 0 fois le mot réemploi. » Puis le taux national de 0,1 %. | Chiffres n° 1 et 2 |
| 0:30–0:50 | **Camille** : le DCE dans 3 semaines, l'export AGYRE en main, pas le temps de lire Ekopolis. | Persona |
| 0:50–2:10 | **Démo live** : import → Brique → clause sourcée, trous remplis, alerte réunionnaise → validation → Béton en attente → `suivi.csv`. | UI, effets n° 2 à 4 |
| 2:10–2:35 | **Preuve** : chrono duel, 15 fois moins à lire, 100 % sourcé, zéro mot inventé. | Chiffres n° 4 à 6 |
| 2:35–3:00 | **Suite pour AGYRE** : même traitement appelable sans écran, matrice lots × flux, côté construction (guide CSTB). | Matrice, CLI |
