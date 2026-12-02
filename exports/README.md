# exports/ — CCTP par lot & suivi en CSV (P2)

À partir des `Proposition[]` ([`docs/CONTRACTS.md`](../docs/CONTRACTS.md) §8, §8 bis, §9, §12). Sorties dans `out/` (ignoré par git).

| Fichier produit | Contenu |
|---|---|
| `CCTP_<lot>.csv` | Une ligne par clause **validée** du lot : `lot, ordre, clause_id, fiche_titre, rubrique, url, date_consultation, lignes_excel, flux, collecteurs, texte`. Texte = `texte_adapte` sinon `texte_prerempli`. Une même clause validée pour plusieurs gisements du lot n'apparaît qu'une fois, avec toutes ses lignes (`2 ; 5`). |
| `suivi.csv` | Une ligne par proposition, **tous statuts** (CONTRACTS §9). Explique pourquoi une ligne est en attente. Identique à `examples/suivi.example.csv` sur la démo. |
| `matrice.csv` | Lots × 9 catégories de tri, nombre de clauses validées (CONTRACTS §12). Identique à `examples/matrice.example.csv` sur la démo. |

Format : UTF-8, séparateur `,`, `\n` (CONTRACTS §1). Option `excel=True` / `--excel` : UTF-8 avec BOM et `;`, pour ouvrir directement dans Excel en français.

Une proposition `validee` qui a encore des `trous_restants` (sans `texte_adapte`) est **refusée** (`ExportError`) : on n'exporte jamais un texte avec des `[marqueurs]`.

## Code

| Module | Fonctions |
|---|---|
| `tracking.py` | `export_tracking(propositions, path)`, `tracking_csv(propositions)` (texte), `tracking_rows` |
| `cctp_csv.py` | `export_csv_by_lot(propositions, output_dir)`, `cctp_csv(propositions, lot)` (texte), `cctp_rows`, `lots`, `lot_filename` |
| `matrix.py` | `export_matrix(propositions, path)`, `matrix_csv(propositions)` (texte) |
| `__main__.py` | `export_all(propositions, output_dir)` + la commande ci-dessous |
| `cctp_docx.py` | Squelette DOCX (non implémenté : l'équipe a choisi le CSV) |

## Lancer

```bash
.venv/bin/python -m exports examples/propositions.example.json --output out/
# out/CCTP_Deconstruction.csv
# out/suivi.csv
# out/matrice.csv
```

Depuis Streamlit (P3) :

```python
from exports.cctp_csv import cctp_csv, lot_filename, lots
from exports.tracking import tracking_csv

for lot in lots(propositions):
    st.download_button(f"CCTP {lot}", cctp_csv(propositions, lot), file_name=lot_filename(lot), mime="text/csv")
st.download_button("Suivi", tracking_csv(propositions), file_name="suivi.csv", mime="text/csv")
```

Depuis `core.pipeline` (P1) : `export_all(result["propositions"], "out")`.

## Tester

```bash
.venv/bin/pytest tests/exports --cov=exports --cov-branch --cov-report=term-missing
```
