# Le clausier : explication

> Partie P2. Code dans [`clausier/`](../clausier/), tests dans [`tests/clausier/`](../tests/clausier/).
> Formats de référence : [`CONTRACTS.md`](CONTRACTS.md) §5 (Clause) et §6 (table flux → PEM).

## 1. À quoi il sert

Le clausier est la **réserve de clauses** dans laquelle le moteur va piocher. Il ne décide rien et ne produit pas le CCTP : il garde, pour chaque passage Ekopolis, le texte exact, sa source et les champs à remplir.

```
Export AGYRE (XLSX)          Fiches Ekopolis (web)
        │                            │
        ▼                            ▼
   core/ import (P1)        clausier/ (P2) ── clauses_index.json + flux_to_pem.json
        │                            │
        └──────────► core/ moteur (P1) : choisit la clause
                             │
                             ▼
                     ui/ Streamlit (P3) : le rédacteur remplit les champs et valide
                             │
                             ▼
                     exports/ (P2) : CSV du lot + suivi.csv
```

Exemple pour la démo : la ligne 2 de l'export dit « Brique ».
1. La table `flux_to_pem.json` traduit « Brique » en matériau Ekopolis « Briques ».
2. Le clausier renvoie les passages « Briques », puis les passages « Tous PEM ».
3. Le moteur garde ceux qui correspondent à la stratégie (réemploi) et au lot (Déconstruction), puis choisit la dépose soignée.
4. Le rédacteur remplit `[AMO économie circulaire]`, et le texte final est prêt pour l'export.

## 2. Les fichiers

| Fichier | Contenu |
|---|---|
| `clausier/clauses_index.json` | Les **29 passages** Ekopolis, une entrée par rubrique. |
| `clausier/flux_to_pem.json` | Le lien entre libellé de flux (« Brique », « Plâtre »…) et étiquette PEM Ekopolis, avec la catégorie de tri (9 flux). |
| `clausier/index.py` | Les fonctions à appeler depuis `core/` et `ui/`. |
| `clausier/validate.py` | Le contrôle de conformité des deux fichiers JSON. |
| `tests/clausier/` | 76 tests, 100 % de couverture. |

### Fiches indexées (consultées le 2026-12-02)

| Fiche | PEM | Nb de passages |
|---|---|---|
| [Éléments à destination du CCTP - Déconstruction](https://www.ekopolis.fr/clausier/elements-destination-du-cctp-1) | Tous PEM | 11 |
| [Dépose de briques (réemploi)](https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1) | Briques | 8 |
| [Valorisation du béton](https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortants-2) | Béton | 10 |

Un flux sans fiche propre (plâtre, bois, métaux…) ne reçoit que les passages « Tous PEM ». C'est au moteur de décider s'il met alors la proposition en attente.

## 3. Une clause, champ par champ

```json
{
  "id": "eko-briques-depose-selective",
  "fiche_titre": "Clauses techniques pour la dépose de briques (réemploi) - Marché de travaux",
  "rubrique": "La dépose sélective",
  "url": "https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1",
  "date_consultation": "2026-12-02",
  "intervention": ["Déconstruction", "Réhabilitation", "Espace extérieur"],
  "marche": ["Travaux"],
  "document": "CCTP",
  "pem": ["Briques"],
  "type_travaux": "depose",
  "strategies": ["reemploi"],
  "lots": ["Déconstruction"],
  "texte": "Il sera demandé à l’entreprise de déconstruire le gisement de [nombre de briques] briques présenté plus haut, …",
  "a_completer": [
    { "marqueur": "[nombre de briques]", "parametre": "quantite", "aide": "Nombre de briques du gisement (fiche : « X briques »)" }
  ],
  "mentions_territoriales": [ { "acteur": "Plaine Commune", "portee": "fiche", "…": "…" } ]
}
```

| Champ | Qui le fournit | À quoi il sert |
|---|---|---|
| `id` | nous | Identifiant stable, utilisé dans `propositions.json` et `suivi.csv`. **Ne jamais le changer.** |
| `fiche_titre`, `rubrique`, `url`, `date_consultation` | Ekopolis | Traçabilité : retrouver la source du texte validé. |
| `intervention`, `marche`, `document`, `pem` | Ekopolis (étiquettes de la fiche) | Premiers filtres du moteur (CCTP, Travaux, matériau). |
| `type_travaux`, `strategies`, `lots` | **nous** (tags P2) | Filtres du moteur (geste, stratégie, lot). Ekopolis ne les donne pas. |
| `texte` | Ekopolis | Le passage exact, avec des marqueurs `[…]` à la place des éléments surlignés. |
| `a_completer` | nous | Un champ de saisie par marqueur : `parametre` = nom du champ, `aide` = libellé affiché. |
| `mentions_territoriales` | nous | Alertes « à adapter au territoire » (Plaine Commune, Métropole du Grand Paris). |

**`type_travaux`** : `depose` (dépose, curage, démolition), `preparation` (tri, nettoyage, stockage, granulats) ou `transversal` (objectifs, suivi, traçabilité, bilan). Un passage `transversal` n'est jamais la clause principale (CONTRACTS §10).

## 4. Ce qu'on a changé dans le texte Ekopolis

Le texte est **cité, pas réécrit**. Les seules modifications :

1. **Éléments surlignés → marqueurs.** Sur les fiches, ce qui est à compléter est surligné. Chaque élément devient un marqueur `[libellé]` déclaré dans `a_completer`. Exemple : « déposer **X briques, localisées à l’endroit Y et ayant eu pour usage Z** » devient « déposer [nombre de briques] briques, localisées à [localisation des briques] et ayant eu pour usage [usage d’origine] ».
2. **Conseils retirés.** Les passages en italique sont des conseils au rédacteur, pas des clauses ; ils ne vont pas dans le CCTP.
3. **Consignes `[à personnaliser]` retirées**, car la valeur est déjà portée par le marqueur voisin.
4. **Plaine Commune → champ à remplir.** Quand le texte cite un outil ou un acteur de Plaine Commune, il devient un marqueur (`reference_territoriale`, `outils_territoriaux`) ; l'`aide` rappelle la mention d'origine.
5. **Écart assumé** : « valorisées en X » (fiche briques, rubrique *Le tri*) n'est pas surligné sur la fiche, mais on le traite comme un champ (`filiere_non_conformes`).

Un même marqueur peut apparaître plusieurs fois dans un texte (ex. `[AMO économie circulaire]` dans la dépose soignée) : une seule saisie remplit toutes les occurrences.

## 5. Les fonctions

```python
from clausier import (
    charger_index, charger_table,   # lire les deux JSON
    normaliser,                     # "Briques " -> "brique"
    pem_du_flux,                    # flux -> matériau Ekopolis + catégorie de tri
    clauses_pour_flux,              # flux -> passages compatibles (filtre matériau seul)
    clause_par_id,                  # id -> passage
    completer_texte,                # passage + saisies -> texte final + champs manquants
)

index, table = charger_index(), charger_table()

pem_du_flux("Briques", table)
# {'flux': 'Briques', 'pem': 'Briques', 'categorie_tri': 'fraction_minerale', 'a_confirmer': False, 'note': None}

pem_du_flux("Flux inconnu", table)
# {'pem': 'Tous PEM', 'categorie_tri': None, 'a_confirmer': True, ...}   -> défaut prévu par CONTRACTS §6

[c["id"] for c in clauses_pour_flux("Brique", index, table)][:3]
# ['eko-briques-presentation', 'eko-briques-test-depose', 'eko-briques-recherche-repreneurs']
# passages « Briques » d'abord, puis « Tous PEM »

clause = clause_par_id(index, "eko-briques-depose-selective")
texte, manquants = completer_texte(clause, {"quantite": "1 200"})
# manquants == []  -> le texte ne contient plus de marqueur

texte, manquants = completer_texte(clause, {})
# manquants == ['quantite']  -> le marqueur reste dans le texte, le rédacteur doit le remplir
```

**Ce que le clausier ne fait pas** (c'est le moteur, `core/`) : filtrer par stratégie, lot et type de travaux, classer, choisir la clause principale, mettre en attente.

## 6. Lancer et tester

Une seule fois :

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

Ensuite :

```bash
# Contrôler les fichiers JSON du clausier
.venv/bin/python -m clausier.validate
# -> OK : 29 clauses, 29 correspondances flux → PEM.

# Contrôler un autre index (ici celui d'exemple : échoue exprès, il contient des textes [EXEMPLE])
.venv/bin/python -m clausier.validate examples/clauses_index.example.json examples/flux_to_pem.example.json

# Lancer les tests avec la couverture (échoue si elle descend sous 100 %)
.venv/bin/pytest tests/clausier --cov=clausier --cov-branch --cov-report=term-missing --cov-fail-under=100
```

| Fichier de test | Ce qu'il vérifie |
|---|---|
| `test_index.py` | Normalisation, flux → PEM (connu, inconnu, à confirmer), ordre des clauses, remplissage des marqueurs. |
| `test_validate.py` | Chaque règle de validation, une erreur à la fois, et la commande `python -m clausier.validate`. |
| `test_donnees_reelles.py` | Le vrai index et la vraie table sont conformes, couvrent les 3 fiches, gardent les 5 `id` de l'exemple et ceux cités dans `propositions.example.json`, et les deux cas de la démo (Brique ligne 2, Béton ligne 3). |

## 7. Ce que vérifie `validate.py`

- Tous les champs obligatoires sont présents et bien typés ; `id` unique au format `eko-…`.
- `url` pointe vers `https://www.ekopolis.fr/clausier/` ; date au format `AAAA-MM-JJ`.
- Les étiquettes (`intervention`, `pem`, `document`, `type_travaux`, `strategies`, `lots`) appartiennent aux listes de CONTRACTS §5.
- Le texte ne contient ni `[EXEMPLE`, ni reste d'extraction `{{…}}`.
- Chaque marqueur déclaré est présent dans le texte, et chaque `[…]` du texte est déclaré.
- Une mention territoriale de portée `rubrique` a bien un champ `reference_territoriale`.
- Table : `defaut = "Tous PEM"`, les 9 catégories dans l'ordre, pas de flux en double, PEM et catégories connus.

## 8. Mettre à jour le clausier

1. Relire la fiche sur Ekopolis (pages publiques uniquement, sans données de l'opération).
2. Modifier l'entrée dans `clauses_index.json` **sans changer son `id`** ; mettre à jour `date_consultation`.
3. Pour un nouveau flux : ajouter une ligne dans `flux_to_pem.json` (`a_confirmer: true` en cas de doute).
4. Relancer `python -m clausier.validate` puis les tests.

## 9. Limites connues

- Ekopolis n'expose pas d'ancre par rubrique : `url` pointe vers la fiche entière.
- La fiche béton renvoie à des tableaux (seuils VRD, essais) qui ne sont pas dans le texte de la page.
- Les libellés de flux du vrai fichier restent à vérifier en local (P1) pour lever les `a_confirmer` de la table.
- Les tags `type_travaux`, `strategies` et `lots` sont nos choix de lecture : à relire en équipe.
