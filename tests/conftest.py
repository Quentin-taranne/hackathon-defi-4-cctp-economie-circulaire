from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = ROOT / "examples"


def load_example(name: str):
    return json.loads((EXAMPLES_DIR / name).read_text(encoding="utf-8"))


@pytest.fixture
def example_index() -> list[dict]:
    return load_example("clauses_index.example.json")["clauses"]


@pytest.fixture
def example_pem_table() -> dict:
    return load_example("flux_to_pem.example.json")


@pytest.fixture
def example_propositions() -> list[dict]:
    return load_example("propositions.example.json")["propositions"]
