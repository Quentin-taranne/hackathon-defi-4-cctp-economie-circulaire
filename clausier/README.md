# clausier/ — Index Ekopolis (P2)

Index local des passages du [clausier Ekopolis](https://www.ekopolis.fr/clausier) : une entrée par rubrique, avec URL, date de consultation, étiquettes, éléments à compléter et mentions territoriales. S'y ajoute la table de correspondance flux → PEM.

- Fiches de départ : CCTP déconstruction (tous PEM), dépose de briques (réemploi), valorisation du béton. Voir [`docs/RESOURCES.md`](../docs/RESOURCES.md#clausier-ekopolis-consulté-le-2026-12-02).
- Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md) §5 et §6. Exemples : `examples/clauses_index.example.json`, `examples/flux_to_pem.example.json`.
- Tâches : [`docs/TASKS.md`](../docs/TASKS.md#p2--clausier--exports-clausier-exports).

> Consulter uniquement les pages publiques ; ne jamais transmettre de données de l'opération.

## Code

- `index.py` : `load_index()`, `load_pem_table()` ; données réelles dans `data/`.
- « Fini » : `tests/test_clausier_exports.py::test_load_example_index_and_pem_table` passe.
