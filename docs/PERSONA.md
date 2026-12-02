# Persona : Camille Durand, architecte maître d'œuvre

> Persona **fictif**, construit à partir du sujet, des ressources fournies par AGYRE et des organisateurs, et de l'index Ekopolis. Les chiffres sont **mesurés** sur ces documents ou **sourcés** ; voir [`PITCH.md`](PITCH.md) §3.

> « Je sais qu'il faut faire du réemploi. Mais je n'ai pas le temps de lire trente fiches pour écrire trois articles, et je ne signerai pas une clause que je ne peux pas justifier. »

| | |
|---|---|
| **Métier** | Architecte associée, agence de maîtrise d'œuvre de 6 personnes, Saint-Pierre (La Réunion) |
| **Opération** | Réhabilitation lourde d'une résidence de logements sociaux pour un bailleur : curage complet, démolition d'une aile, puis reconstruction de cette aile. Elle est donc **des deux côtés** : l'**offre** (les matériaux qui sortent) et la **demande** (les matériaux de réemploi à intégrer) |
| **Rôle dans l'appli** | La **rédactrice** : elle décide, l'appli propose et trace |
| **Échéance** | Dossier de consultation des entreprises (DCE) à remettre dans 3 semaines |

---

## 1. Les ressources qu'elle a au départ

### Ce qu'elle a en main

| Ressource | Ce qu'elle contient | Ce qu'elle **ne dit pas** |
|---|---|---|
| **L'export AGYRE** (XLSX, feuille « Export ») — *l'entrée de l'appli* | 7 collecteurs locaux ; pour chacun, les flux acceptés (« Brique, Tuile, Pierre »…), la **distance au chantier** (calculée par AGYRE : la base de la localisation), les coordonnées, un tonnage et un volume **agrégés par collecteur**, un marqueur « Favori ». | Quoi **prescrire** pour chaque gisement, dans quel **lot**, avec quelle **stratégie** (réemploi, reconditionnement, gestion des déchets). Aucun texte de clause. |
| **Le diagnostic PEMD** (grille Démoclès), réalisé par un prestataire | Les gisements : nature, quantités, localisation dans le bâtiment. C'est la source de l'export AGYRE. | Comment écrire la prescription. *Dans l'appli, elle y puise les valeurs à saisir : quantités, localisation.* |
| **Les repérages amiante et plomb** avant travaux | Les éléments pollués à ne pas manipuler. | — *Les clauses de dépose y renvoient : elle en cite la référence.* |
| **Son dernier CCTP** | Le modèle qu'elle recopie d'habitude. Comme le CCTP « classique » fourni : **145 pages, 0 occurrence** de « réemploi », « recyclage » ou « économie circulaire », et des déchets renvoyés à un guide ADEME de **1998**. | Rien sur l'économie circulaire. |
| **Le clausier Ekopolis** (web public) | Des clauses d'économie circulaire de référence. Les 3 fiches utiles à son chantier font **29 passages et 4 400 mots**, avec **34 éléments à compléter**. | Lequel de ces passages s'applique à *son* gisement. Et le fait qu'elles sont écrites pour **Plaine Commune** (Seine-Saint-Denis), pas pour La Réunion. |
| **La demande du bailleur** | « Des objectifs de réemploi dans les marchés, et un bilan à la fin. » | Comment le prouver ligne par ligne. |

### Ce qui lui manque
- **Du temps** : le CCTP de déconstruction n'est pas commencé, et le DCE part dans 3 semaines.
- **Un AMO économie circulaire** : il n'est pas budgété sur l'opération.
- **Le lien entre l'export et le clausier** : aucune de ses ressources ne relie « Brique, ligne 2, tel collecteur » à « tel passage de telle fiche Ekopolis ».

---

## 2. Sa mission (dans le périmètre de l'appli)

**Préparer les éléments de prescription d'économie circulaire du CCTP, lot par lot**, à partir de l'export AGYRE et du contexte de son projet (type d'intervention, lieu du chantier) :
- côté **offre** : le devenir des gisements sortants (lots de déconstruction) ;
- côté **demande** : l'intégration de matériaux de réemploi dans les lots de construction.

La rédaction finale reste la sienne ; l'appli peut lui fournir en option un texte pré-rempli (V2).

Pour chaque flux de l'export qu'elle retient, elle doit :
1. **décider** la stratégie (réemploi, reconditionnement ou gestion des déchets) et le lot de travaux concerné ;
2. **prescrire** un texte de CCTP adapté au chantier, issu d'une source reconnue (Ekopolis) ;
3. **justifier** ce choix et le **tracer** : quelle ligne de l'export, quel flux, quelle source, quelle décision ;
4. **signaler** ce qui reste ouvert, avec la raison.

**Ce qu'elle doit livrer**
- des **recommandations CCTP lot par lot, en texte**, modifiables : prescription, passage de référence, acteurs à proximité, éléments à préciser ;
- un **fichier de suivi** pour le bailleur : chaque proposition, sa source et sa décision, y compris les lignes en attente et leur motif.

**Hors périmètre de l'appli** : choisir ou contractualiser un collecteur, chiffrer les travaux (DPGF), recalculer les quantités du diagnostic, l'intégration dans l'application AGYRE (faite plus tard par un développeur).

---

## 3. Pourquoi l'appli lui est indispensable

### Sans l'appli, elle a trois options, toutes mauvaises

| Option | Conséquence |
|---|---|
| **Recopier son ancien CCTP** | Le statu quo : 0 clause de réemploi. Au niveau national, le taux de réemploi-réutilisation plafonne à **0,1 %** (REP PMCB / ADEME, via AGYRE). Le bailleur n'aura ni objectifs ni bilan. |
| **Copier-coller depuis Ekopolis** | Des heures de lecture (4 400 mots pour 3 fiches), des « X » et « [à personnaliser] » oubliés dans le texte, une référence à Plaine Commune qui part dans un CCTP réunionnais, et aucune trace de l'origine des textes. |
| **Écrire elle-même** | Du texte non sourcé, qu'elle devra défendre seule face au bailleur et aux entreprises. Le risque : un avenant ou un litige. |

### Avec l'appli : chaque besoin a sa réponse

| Son besoin | Ce que fait l'appli | Preuve |
|---|---|---|
| **Relier l'export au clausier** | De « ligne 2 · Brique » à **un** passage Ekopolis, avec la phrase qui explique le choix. | Le chaînon manquant entre ses deux ressources principales |
| **Lire moins** | Elle relit 1 passage, au lieu de chercher dans 3 fiches. | **15 fois moins à lire** pour la brique (288 mots contre 4 400) |
| **Ne rien oublier** | Un champ par élément à compléter ; impossible de valider tant qu'il en reste un. | 34 éléments à compléter dans l'index, tous contrôlés |
| **Éviter le piège territorial** | Une alerte « Ancrage territorial » quand la clause vise un autre territoire que celui du chantier. | Les fiches sont écrites pour la Seine-Saint-Denis (93) ; son chantier est en 974 |
| **Savoir qui est vraiment à proximité** | Pour chaque flux, les collecteurs triés par distance, et un signal quand aucun n'est dans le rayon du projet. | La distance de l'export AGYRE, rapportée au rayon choisi pour l'opération |
| **Traiter les deux côtés de son projet** | Offre (lots de déconstruction) et demande (lots de construction) distinguées, avec des sources adaptées (Ekopolis, guide CSTB). | Un même flux, la brique, peut être déposé en lot Déconstruction et reposé en Lot 1 Maçonnerie |
| **Pouvoir justifier** | Le texte vient mot pour mot d'Ekopolis, et seuls les trous sont remplis, par ses propres saisies. | **0 mot généré** par une IA ; **100 %** des clauses validées sourcées (fiche, rubrique, URL, date) |
| **Garder la main** | Sans lot ou sans stratégie, l'appli ne propose rien, et dit pourquoi. « Favori » ne vaut jamais décision. | Béton, ligne 3 : « Stratégie non précisée par le rédacteur — voir ligne 3 de l'export » |
| **Répondre au bailleur** | `suivi.csv` : de chaque ligne de l'export jusqu'à la source et à la décision. `matrice.csv` : lots × 9 flux. | Le bilan demandé, produit au fil de l'eau |
| **Tenir l'échéance** | Le travail de lecture, de recherche et de traçabilité est fait par l'appli. | Temps gagné : **à mesurer** (chrono duel, [`PITCH.md`](PITCH.md) §3) |

### En une phrase
**L'appli transforme l'export AGYRE, qui dit *qui peut collecter quoi et à quelle distance*, en recommandations de CCTP lot par lot qui disent *ce que l'entreprise doit faire*, côté déconstruction comme côté construction. Chaque texte est sourcé et chaque décision tracée, sans que Camille ait à rédiger ni à renoncer à décider.**

---

## 4. Son parcours dans l'appli

| Étape (écran) | Ce qu'elle fait | Ce qu'elle voit |
|---|---|---|
| 1. Flux et collecteurs | Importe l'export, choisit « Brique », puis la ligne 2 | Les collecteurs associés, leur distance ; « Favori » signalé comme non décisif |
| 2. Prescription | Lot « Déconstruction », stratégie « réemploi », puis les champs du chantier | La clause de dépose soignée, sa justification, le lien Ekopolis, l'alerte Plaine Commune, le texte qui se complète |
| 2. Décision | Valide | Statut « Validée », décision horodatée |
| 1 → 2. Béton | Choisit « Béton », ligne 3, laisse la stratégie ouverte | « En attente », avec le motif et le renvoi à la ligne 3 |
| 3. Dossier et export | Télécharge le CCTP du lot et le suivi | `CCTP_Deconstruction.csv`, `suivi.csv`, `matrice.csv` |

## 5. Ce qui la ferait abandonner l'appli
- Une clause sans source, ou un texte « inventé ».
- Une décision prise à sa place (validation automatique, « Favori » pris pour un choix).
- Un tonnage attribué à un flux alors qu'il concerne tout le collecteur.
- Devoir ressaisir dans l'appli ce qui est déjà dans l'export.
