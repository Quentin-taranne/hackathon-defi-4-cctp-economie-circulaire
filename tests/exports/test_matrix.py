from clausier.validate import CATEGORIES_TRI, LOTS
from exports.matrix import MATRIX_COLUMNS, export_matrix, matrix_csv, matrix_rows

from .conftest import EXAMPLES, make


def test_identical_to_example(tmp_path, propositions):
    path = export_matrix(propositions, tmp_path / "matrice.csv")
    assert path.read_bytes() == (EXAMPLES / "matrice.example.csv").read_bytes()
    assert matrix_csv(propositions) == path.read_text(encoding="utf-8")


def test_counts_only_validated_with_category():
    props = [
        make(2),
        make(3, lot="deconstruction"),
        make(4, categorie_tri="bois", lot="Lot 1 Maçonnerie"),
        make(5, statut="en_attente"),
        make(6, categorie_tri=None),
        make(7, categorie_tri="inconnue"),
        make(8, lot=None),
    ]
    rows = {r["lot"]: r for r in matrix_rows(props)}
    assert rows["Déconstruction"]["fraction_minerale"] == 2
    assert rows["Lot 1 Maçonnerie"]["bois"] == 1
    assert sum(r[c] for r in rows.values() for c in CATEGORIES_TRI) == 3


def test_standard_lots_first_then_unknown_lot():
    rows = matrix_rows([make(2, lot="Lot 12 Serrurerie")])
    assert [r["lot"] for r in rows] == [*LOTS, "Lot 12 Serrurerie"]
    assert rows[-1]["fraction_minerale"] == 1


def test_excel_mode():
    assert matrix_csv([], excel=True).splitlines()[0] == ";".join(MATRIX_COLUMNS)
