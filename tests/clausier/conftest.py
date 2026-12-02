import copy

import pytest

from clausier import charger_index, charger_table


@pytest.fixture(scope="session")
def _index():
    return charger_index()


@pytest.fixture(scope="session")
def _table():
    return charger_table()


@pytest.fixture
def index(_index):
    return copy.deepcopy(_index)


@pytest.fixture
def table(_table):
    return copy.deepcopy(_table)


@pytest.fixture
def clause():
    """Clause minimale conforme, à altérer dans les tests."""
    return {
        "id": "eko-test-rubrique",
        "fiche_titre": "Fiche de test",
        "rubrique": "Rubrique de test",
        "url": "https://www.ekopolis.fr/clausier/test",
        "date_consultation": "2026-12-02",
        "intervention": ["Déconstruction"],
        "marche": ["Travaux"],
        "document": "CCTP",
        "pem": ["Briques"],
        "type_travaux": "depose",
        "strategies": ["reemploi"],
        "lots": ["Déconstruction"],
        "texte": "Déposer [nombre de briques] briques situées [localisation].",
        "a_completer": [
            {"marqueur": "[nombre de briques]", "parametre": "quantite", "aide": "Nombre"},
            {"marqueur": "[localisation]", "parametre": "localisation", "aide": "Lieu"},
        ],
        "mentions_territoriales": [],
    }
