# exports/ — CCTP par lot & suivi (P2)

À partir des `Proposition[]` :

- **DOCX par lot** (repli : Markdown ou texte) : seulement les clauses `validee`, avec leur référence Ekopolis (fiche, rubrique, URL, date) et les lignes Excel / flux concernés.
- **Fichier de suivi** CSV : une ligne par proposition, avec le statut et le motif.

Formats : [`docs/CONTRACTS.md`](../docs/CONTRACTS.md) §8 et §9. Exemple attendu : `examples/suivi.example.csv`. Sorties générées dans `out/` (ignoré par git).

## Code

- `cctp_docx.py` : `export_docx_by_lot(propositions, output_dir)` → `CCTP_<lot>.docx` (lot sans accents : `CCTP_Deconstruction.docx`).
- `tracking.py` : `export_tracking(propositions, path)` (le fichier « suivi »).
- « Fini » : les tests DOCX et suivi de `tests/test_clausier_exports.py` passent.
