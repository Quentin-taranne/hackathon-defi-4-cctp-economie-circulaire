# clausier/ — Index Ekopolis (P2)

Index local des passages du [clausier Ekopolis](https://www.ekopolis.fr/clausier) et table de correspondance flux → PEM. Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md) §5 et §6.

> Consulter uniquement les pages publiques ; ne jamais transmettre de données de l'opération.

## Contenu

| Fichier | Rôle |
|---|---|
| `clauses_index.json` | 29 passages réels (une entrée par rubrique), consultés le 2026-12-02. |
| `flux_to_pem.json` | Libellé de flux → étiquette PEM Ekopolis + catégorie de tri (9 flux). |
| `index.py` | Chargement, recherche par flux, remplissage des marqueurs. |
| `validate.py` | Contrôle de conformité de l'index et de la table. |

### Fiches indexées

| Fiche | PEM | Passages |
|---|---|---|
| [Éléments à destination du CCTP - Marché de travaux - Déconstruction](https://www.ekopolis.fr/clausier/elements-destination-du-cctp-1) | Tous PEM | objectifs, plans d'installation, étude des diagnostics, identification de repreneurs, **dépose soignée**, reprise, curage et déconstruction sélective, tri 8 flux, filières de valorisation, **suivi et traçabilité**, bilan |
| [Clauses techniques pour la dépose de briques (réemploi)](https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortant-1) | Briques | présentation, test de dépose, recherche de repreneurs, **dépose sélective**, tri, nettoyage, **conditionnement et stockage**, traçabilité |
| [Clauses techniques pour la valorisation du béton](https://www.ekopolis.fr/clausier/projet-de-deconstruction-flux-sortants-2) | Béton | tests de curage et de démolition, voies granulats **type 1** et **VRD** (curage, démolition, préparation, traçabilité) |

### Règles appliquées au texte source

- Texte cité **tel quel**. Seule modification : chaque élément **surligné** sur la fiche devient un marqueur `[libellé]`, déclaré dans `a_completer` avec son `parametre` (clé attendue dans `parametres_chantier`) et une `aide` qui rappelle la formulation d'origine.
- Les **conseils** (en italique sur la fiche) et les consignes `[à personnaliser]` sont retirés du texte.
- Les références à **Plaine Commune** citées dans le corps du texte deviennent des marqueurs (`reference_territoriale`, `outils_territoriaux`) ; les crédits de la fiche sont en `mentions_territoriales` de portée `fiche`.
- `type_travaux`, `strategies` et `lots` sont des **tags posés par l'équipe**, pas par Ekopolis.
- Écart assumé : sur la fiche briques, « valorisées en X » (rubrique *Le tri*) n'est pas surligné mais est traité comme un trou.

## Utilisation

```python
from clausier import charger_index, charger_table, pem_du_flux, clauses_pour_flux, clause_par_id, completer_texte

index, table = charger_index(), charger_table()
pem_du_flux("Briques", table)                 # {'pem': 'Briques', 'categorie_tri': 'fraction_minerale', ...}
clauses_pour_flux("Brique", index, table)     # passages « Briques » puis « Tous PEM » (filtre matériau seul)
clause = clause_par_id(index, "eko-briques-depose-selective")
texte, manquants = completer_texte(clause, {"quantite": "1 200"})
```

La sélection par stratégie, lot et type de travaux, et le classement, relèvent du moteur (`core/`, CONTRACTS §10).

## Vérifier

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m clausier.validate                                   # OK : 29 clauses, 29 correspondances
.venv/bin/pytest tests/clausier --cov=clausier --cov-branch --cov-fail-under=100
```

`python -m clausier.validate examples/clauses_index.example.json` échoue volontairement : l'index d'exemple contient encore des textes `[EXEMPLE]`.

## Mettre à jour l'index

Relire la fiche sur Ekopolis, modifier l'entrée dans `clauses_index.json` (sans changer son `id`), mettre à jour `date_consultation`, puis relancer la validation et les tests.

## Reste à faire

- Lever les `a_confirmer` de `flux_to_pem.json` avec les libellés réels du fichier (vérifiés en local par P1, sans recopier de valeurs).
- Ancres d'URL par rubrique : Ekopolis n'en expose pas, l'`url` pointe vers la fiche.
