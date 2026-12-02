# Défi 4 — Des clauses CCTP d'économie circulaire

> Hackathon Alvéoles × Epitech × AGYRE — mercredi 2 décembre, TechSud (Saint-Pierre)

## Le contexte

AGYRE dispose d'une application en ligne qui fait du **match-making** entre :

- les données d'un **diagnostic PEMD** (grille démoclés) : les déchets et gisements de matériaux d'une opération ;
- une **base de filières de gestion des déchets**.

Aujourd'hui, l'application sort la liste des **filières locales** capables de traiter chaque déchet ou gisement, selon sa typologie et la localisation de l'opération.

## Le défi

Construire une **brique complémentaire** qui poursuit l'accompagnement en économie circulaire : à partir des données de sortie de l'application, proposer à l'utilisateur des **clauses techniques de type CCTP**, issues d'une base de clauses (aujourd'hui externe à l'application), pour l'aider à rédiger son **CCTP déconstruction** et ses clauses d'économie circulaire. Exemple : la dépose soignée des matériaux les plus qualitatifs.

Les clauses retenues doivent pouvoir être intégrées ensuite au dossier de conception.

## Livrable attendu

- Une brique qui tourne : données de sortie → clauses CCTP proposées
- Une démo live
- Un README qui explique comment lancer le projet

## Ressources

Dans `starter-pack/` :

- `Base de donnée-clausier source.docx` : la source de la base de clauses, le [clausier Ekopolis](https://www.ekopolis.fr/clausier).

> ⚠️ **Données sensibles : le fichier d'entrée n'est pas dans ce repo.**
> `261126_165527_3F-La-Boliere_collecteurs-associes.xlsx` est un export réel de l'application d'AGYRE (opération 3F La Bolière) : pour chaque collecteur, les flux concernés, le tonnage, le volume et la distance. **Demande-le à l'équipe organisatrice** : il t'est envoyé par Smash ou par email.
> Place-le dans `starter-pack/` (il est ignoré par git) et ne le pousse jamais, ni dans ton repo ni ailleurs.

Le sujet complet : [`sujet/SUJET.md`](sujet/SUJET.md) ([PDF](sujet/SUJET.pdf)).

## Démarrer

1. Cliquer sur **Use this template** pour créer le repo de votre équipe
2. Travailler en branches + Pull Requests, rien en direct sur `main`

## Organisation de l'équipe

Toute la documentation de travail est dans [`docs/`](docs/) :

- [`docs/TASKS.md`](docs/TASKS.md) : répartition P1 / P2 / P3, tâches, jalons, définition de « fini »
- [`docs/CONTRACTS.md`](docs/CONTRACTS.md) : formats de données partagés (**source de vérité**) et correspondance colonnes Excel → champs
- [`docs/DEMO.md`](docs/DEMO.md) : scénario de démo pas à pas et critère de réussite
- [`docs/RESOURCES.md`](docs/RESOURCES.md) : inventaire des ressources reçues
- [`docs/PERSONA.md`](docs/PERSONA.md) : persona (ressources de départ, mission, pourquoi l'appli est indispensable)
- [`docs/PITCH.md`](docs/PITCH.md) : persona, avant / après, chiffres « waouh », revue des fonctionnalités, trame du pitch
- [`docs/CLAUSIER.md`](docs/CLAUSIER.md) : explication du clausier (P2), lancement et tests

Exemples **fictifs** cohérents entre eux : [`examples/`](examples/). Code : [`core/`](core/) (données & moteur), [`clausier/`](clausier/) (index Ekopolis), [`exports/`](exports/) (DOCX & suivi), [`ui/`](ui/) (interface).

## Lancer le projet

Prérequis : Python 3.10 ou plus.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

pytest                             # tests de contrat + tests d'acceptation (xfail tant que non implémenté)
streamlit run ui/app.py            # interface de démonstration
python -m core.cli --help          # appel sans interface (pour AGYRE)
```

Appel sans interface sur les exemples fictifs :

```bash
python -m core.cli \
  --export examples/export_fictif.csv \
  --inputs examples/redacteur_inputs.example.json \
  --index examples/clauses_index.example.json \
  --pem-table examples/flux_to_pem.example.json \
  --output out/
```

Le vrai export AGYRE se place dans `starter-pack/` (ignoré par git) : `--export starter-pack/<fichier>.xlsx`.

| Dossier | Rôle | Responsable |
|---|---|---|
| [`core/`](core/) | Import de l'export (`export_reader.py`), moteur `propose_clauses` (`engine.py`), `process` (`pipeline.py`), CLI | P1 |
| [`clausier/`](clausier/) | Index des passages Ekopolis, table flux → PEM (`clausier/data/`) | P2 |
| [`exports/`](exports/) | CCTP par lot, suivi et matrice en CSV | P2 |
| [`ui/`](ui/) | Interface Streamlit (aucune règle métier) | P3 |
| [`tests/`](tests/) | Tests de contrat (`examples/`) et d'acceptation par rôle | Tous |
