"""UI test: the demo journey of docs/DEMO.md, driven through Streamlit's AppTest (no server)."""
from __future__ import annotations

from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

APP = str(Path(__file__).resolve().parent.parent / "ui" / "app.py")


def run_app():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    return at


def dossier(at):
    """Open step 3 from the sidebar and return the drafter's file."""
    at.button(key="step|dossier").click().run()
    assert not at.exception
    return at.dataframe[-1].value


def statuses(at):
    table = dossier(at)
    return dict(zip(table["Ligne"], table["Statut"]))


def prescribe(at, flux):
    """Step 1: pick the flux (first collector), then go to step 2."""
    at.button(key="step|flux").click().run()
    at.selectbox(key="w|flux").select(flux).run()
    at.button(key="next|prescription").click().run()
    assert not at.exception


def test_empty_state_invites_to_import():
    at = run_app()
    assert any("Importez l'export" in i.value for i in at.info)


def test_demo_journey_validate_brick_and_keep_concrete_pending():
    at = run_app()
    at.button(key="load_demo").click().run()
    assert not at.exception

    # Row 2 · Brique: demo inputs give a complete text -> validate.
    prescribe(at, "Brique")
    validate = at.button(key="w|2|Brique|validate")
    assert not validate.disabled
    validate.click().run()
    assert not at.exception

    # Row 3 · Béton: strategy left open -> pending, with the standard reason.
    prescribe(at, "Béton")
    assert any("Stratégie non précisée par le rédacteur — voir ligne 3 de l'export" in w.value for w in at.warning)
    assert at.button(key="w|3|Béton|validate").disabled

    assert statuses(at) == {2: "Validée", 3: "En attente"}


def test_discard_requires_a_reason():
    at = run_app()
    at.button(key="load_demo").click().run()
    prescribe(at, "Brique")
    at.button(key="w|2|Brique|discard").click().run()
    assert any("motif est obligatoire" in e.value for e in at.error)

    at.text_input(key="w|2|Brique|reason").input("Repose prévue au lot Maçonnerie").run()
    at.button(key="w|2|Brique|discard").click().run()
    assert statuses(at)[2] == "Écartée"


def test_changing_a_parameter_updates_text_and_resets_decision():
    at = run_app()
    at.button(key="load_demo").click().run()
    prescribe(at, "Brique")
    at.button(key="w|2|Brique|validate").click().run()
    assert statuses(at)[2] == "Validée"

    # Editing a site parameter changes the text: the decision no longer applies.
    at.button(key="step|prescription").click().run()
    at.text_input(key="w|2|Brique|param|amo_economie_circulaire").input("le bureau d'études EC").run()
    assert not at.exception
    edit = next(t for t in at.text_area if t.key.startswith("w|2|Brique|edit|"))
    assert "le bureau d'études EC" in edit.value  # the edit box follows the new prefilled text
    assert statuses(at)[2] == "Proposée"


def test_selection_survives_navigation():
    at = run_app()
    at.button(key="load_demo").click().run()
    prescribe(at, "Béton")
    dossier(at)
    at.button(key="step|prescription").click().run()
    assert at.button(key="w|3|Béton|validate").disabled  # back on the same row
    at.button(key="back_home").click().run()
    assert at.button(key="load_example")  # landing page again

