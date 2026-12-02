"""UI test: the demo journey of docs/DEMO.md, driven through Streamlit's AppTest (no server)."""
from __future__ import annotations

from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

APP = str(Path(__file__).resolve().parent.parent / "ui" / "app.py")


def run_app(demo=False):
    at = AppTest.from_file(APP, default_timeout=30)
    if demo:
        at.query_params["demo"] = "1"  # the hidden demo switch only exists with ?demo in the URL
    at.run()
    assert not at.exception
    return at


def start_demo(at):
    """Tick the hidden "Mode démo" switch, then load the fictitious export (lands on step 1)."""
    at.checkbox(key="demo|on").check().run()
    at.button(key="load_example").click().run()
    assert not at.exception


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
    at = run_app(demo=True)
    start_demo(at)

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
    at = run_app(demo=True)
    start_demo(at)
    prescribe(at, "Brique")
    at.button(key="w|2|Brique|discard").click().run()
    assert any("motif est obligatoire" in e.value for e in at.error)

    at.text_input(key="w|2|Brique|reason").input("Repose prévue au lot Maçonnerie").run()
    at.button(key="w|2|Brique|discard").click().run()
    assert statuses(at)[2] == "Écartée"


def test_changing_a_parameter_updates_text_and_resets_decision():
    at = run_app(demo=True)
    start_demo(at)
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
    at = run_app(demo=True)
    start_demo(at)
    prescribe(at, "Béton")
    dossier(at)
    at.button(key="step|prescription").click().run()
    assert at.button(key="w|3|Béton|validate").disabled  # back on the same row
    at.button(key="back_home").click().run()
    assert at.button(key="load_example")  # landing page again



# --- v0.2: project context, offer / demand, proximity ----------------------------------------

def test_guided_demo_loads_example_project_and_shows_nearby_actors():
    at = run_app(demo=True)
    start_demo(at)
    assert any("Saint-Pierre (974)" in c.value and "rayon 20 km" in c.value for c in at.sidebar.caption)

    prescribe(at, "Brique")
    assert at.radio(key="s|side").options == ["Offre — gisement sortant (déconstruction)",
                                             "Demande — intégration de réemploi (construction)"]
    assert any("✅ **Réemploi Matériaux Fictifs SCOP** — 6,8 km · *cette ligne*" in m.value for m in at.markdown)


def test_prescription_page_explains_what_the_clause_is_for():
    at = run_app(demo=True)
    start_demo(at)
    prescribe(at, "Brique")
    texts = [m.value for m in at.markdown]
    assert "#### À quoi sert cette clause ?" in texts
    assert any("elle impose à l'entreprise les travaux de dépose du flux « Brique » en vue du réemploi" in t
               for t in texts)
    assert any(t.startswith("**Prestations demandées à l'entreprise**") and "Coltinage" in t for t in texts)


def test_demand_side_uses_construction_lots_and_is_tracked_separately():
    at = run_app(demo=True)
    start_demo(at)
    prescribe(at, "Brique")
    at.button(key="w|2|Brique|validate").click().run()  # offer side validated

    at.radio(key="s|side").set_value("demande").run()
    assert not at.exception
    lots = at.selectbox(key="w|2|Brique|demande|lot").options
    assert "Lot 1 Maçonnerie" in lots and "Déconstruction" not in lots

    table = dossier(at)
    sides = {(row["Ligne"], row["Côté"]): row["Statut"] for _, row in table.iterrows()}
    assert sides[(2, "Offre")] == "Validée"
    assert sides[(2, "Demande")] == "En attente"  # no lot yet


def test_no_collector_in_radius_is_flagged():
    at = run_app(demo=True)
    start_demo(at)  # example project: 20 km
    prescribe(at, "Plâtre")                    # its only collector is 22.7 km away
    assert any("Aucun collecteur à moins de 20 km n'accepte « Plâtre »" in m.value for m in at.markdown)


def test_project_form_drives_sides_and_radius():
    at = run_app(demo=True)  # demo switch left off: only the fictitious export button is used
    at.selectbox(key="p|type").select("Construction").run()
    at.number_input(key="p|radius").set_value(5.0).run()
    at.button(key="load_example").click().run()
    assert not at.exception

    table = at.dataframe[0].value  # step 1: collectors of the first flux
    assert "Dans le rayon (5 km)" in table.columns

    prescribe(at, "Brique")
    assert not [r for r in at.radio if r.key == "s|side"]  # a single side: no choice offered
    assert at.selectbox(key="w|2|Brique|demande|lot")


# --- hidden demo mode -------------------------------------------------------------------------

def test_no_demo_controls_without_query_param():
    at = run_app()
    assert not [c for c in at.checkbox if c.key == "demo|on"]
    assert not [b for b in at.button if b.key in {"load_example", "load_demo"}]


def test_demo_mode_prefills_fields_without_skipping_steps():
    at = run_app(demo=True)
    at.checkbox(key="demo|on").check().run()
    assert at.text_input(key="p|commune").value == "Saint-Pierre"  # project form pre-filled, still on the home page
    assert at.selectbox(key="p|type").value == "Réhabilitation"

    at.button(key="load_example").click().run()
    assert any(h.value == "Choisissez un flux et un collecteur" for h in at.header)  # step 1, not step 2

    prescribe(at, "Brique")
    assert at.selectbox(key="w|2|Brique|lot").value == "Déconstruction"
    assert at.radio(key="w|2|Brique|strategy").value == "reemploi"
    assert at.text_input(key="w|2|Brique|param|amo_economie_circulaire").value
    assert statuses(at)[2] == "Proposée"  # pre-filled, not validated


def test_demo_mode_switched_on_after_import_prefills_existing_session():
    at = run_app(demo=True)
    at.button(key="load_example").click().run()  # imported without the demo mode
    assert not [c for c in at.checkbox if c.key == "demo|on"]  # the switch only lives on the landing page
    at.button(key="back_home").click().run()
    at.checkbox(key="demo|on").check().run()
    at.button(key="resume").click().run()
    prescribe(at, "Brique")
    assert at.selectbox(key="w|2|Brique|lot").value == "Déconstruction"
