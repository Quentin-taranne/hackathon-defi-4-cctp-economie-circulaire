"""Demo user interface (P3): the drafter's journey.

Run: streamlit run ui/app.py

Import the export -> pick a flux and a collector -> enter lot, strategy and site parameters ->
read the clause next to its Ekopolis source -> validate / discard / put on hold -> export.

The UI calls core/ (reading, engine, decisions), clausier/ and exports/; it holds no business rule.
User-facing text stays in French (end users are French-speaking).
"""
from __future__ import annotations

import html
import json
import os
import sys
import tempfile
import zlib
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.decisions import apply_decision, can_validate, final_text  # noqa: E402
from core.engine import (  # noqa: E402
    STRATEGIES, STRATEGY_LABELS, WORK_TYPE_LABELS, nearby_actors, propose_clauses, resolve_pem,
)
from core.export_reader import ExportFormatError, read_export  # noqa: E402
from core.pipeline import CONTRACT_VERSION  # noqa: E402
from core.project import DEFAULT_RADIUS_KM, INTERVENTIONS, radius_for, resolve_project  # noqa: E402
from exports.cctp_csv import ExportError, cctp_csv, lot_filename, lots  # noqa: E402
from exports.matrix import matrix_csv  # noqa: E402
from exports.tracking import tracking_csv  # noqa: E402

EXAMPLES_DIR = ROOT / "examples"

# Lot vocabulary (CONTRACTS §5, §13.2): deconstruction lots for the offer side, construction lots for the demand.
DECONSTRUCTION_LOTS = ["Déconstruction", "Curage", "Désamiantage", "Démolition"]
CONSTRUCTION_LOTS = [
    "Lot 1 Maçonnerie", "Lot 2 Charpente couverture", "Lot 3 Étanchéité", "Lot 4 Menuiseries",
    "Lot 5 Plâtrerie", "Lot 6 Plomberie sanitaire chauffage gaz", "Lot 7 Électricité & ventilation",
    "Lot 8 Chape liquide", "Lot 9 Carrelage & faïence", "Lot 10 Revêtement sol souple", "Lot 11 Peinture",
]
LOTS = DECONSTRUCTION_LOTS + CONSTRUCTION_LOTS
LOTS_BY_SIDE = {"offre": DECONSTRUCTION_LOTS, "demande": CONSTRUCTION_LOTS}
SIDE_LABELS = {
    "offre": "Offre — gisement sortant (déconstruction)",
    "demande": "Demande — intégration de réemploi (construction)",
}
SIDE_SHORT = {"offre": "Offre", "demande": "Demande"}
DEFAULT_PROJECT = {"type_intervention": "Déconstruction", "localisation": {}, "rayon_proximite_km": DEFAULT_RADIUS_KM,
                   "rayons_specifiques": []}
NOT_SET = "— non précisé —"
STATUS_BADGES = {
    "proposee": ("Proposée", "blue"),
    "validee": ("Validée", "green"),
    "ecartee": ("Écartée", "gray"),
    "en_attente": ("En attente", "orange"),
}
WIDGET_PREFIX = "w|"


# --- data loading ------------------------------------------------------------------------------

@st.cache_data
def load_reference_data() -> tuple[list[dict], dict, str]:
    """Clause index and flux -> PEM table from clausier/; falls back to the examples if missing."""
    try:
        from clausier.index import INDEX_PATH, load_index, load_pem_table

        return load_index(), load_pem_table(), INDEX_PATH.name
    except (NotImplementedError, FileNotFoundError):
        index = json.loads((EXAMPLES_DIR / "clauses_index.example.json").read_text(encoding="utf-8"))
        table = json.loads((EXAMPLES_DIR / "flux_to_pem.example.json").read_text(encoding="utf-8"))
        return index["clauses"], table, "clauses_index.example.json (exemple)"


def read_uploaded_export(uploaded) -> list[dict]:
    """Read an uploaded file through a temporary copy that is deleted right away."""
    suffix = Path(uploaded.name).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(uploaded.getvalue())
        tmp_path = tmp.name
    try:
        return read_export(tmp_path)
    finally:
        os.unlink(tmp_path)


def start_session(entries: list[dict], source_name: str) -> None:
    """Reset the working session on a new export (demo inputs pre-filled if the demo mode is on)."""
    for key in [k for k in st.session_state if str(k).startswith(WIDGET_PREFIX)]:
        del st.session_state[key]
    st.session_state.entries = entries
    st.session_state.source_name = source_name
    st.session_state.records = {}
    st.session_state.pop("selection", None)
    if demo_on():
        apply_demo_inputs()


# --- hidden demo mode --------------------------------------------------------------------------
# Only exists when the page is opened with `?demo` in the URL (e.g. http://localhost:8501/?demo).
# It pre-fills fields with the scenario of docs/DEMO.md; it never skips a step nor decides.

DEMO_QUERY_PARAM = "demo"


def demo_available() -> bool:
    return DEMO_QUERY_PARAM in st.query_params


def demo_on() -> bool:
    return demo_available() and bool(st.session_state.get("demo"))


def demo_project() -> dict:
    return json.loads((EXAMPLES_DIR / "projet.example.json").read_text(encoding="utf-8"))["projet"]


def apply_demo_inputs() -> None:
    """Pre-fill the scenario's drafter inputs on the rows of the loaded export that match them.

    Existing records are never overwritten, nothing is validated: the values just show in the fields.
    """
    entries = st.session_state.get("entries") or []
    present = {(e["ligne_excel"], e["flux"]) for e in entries}
    scenario = json.loads((EXAMPLES_DIR / "redacteur_inputs.example.json").read_text(encoding="utf-8"))
    for item in scenario["redacteur_inputs"]:
        if (item["ligne_excel"], item["flux"]) not in present:
            continue
        side = item.get("cote") or "offre"
        key = record_key(item["ligne_excel"], item["flux"], side)
        if key in st.session_state.records:
            continue
        record = new_record(item["ligne_excel"], item["flux"], side)
        record.update(lot=item.get("lot"), strategie=item.get("strategie"),
                      params=dict(item.get("parametres_chantier") or {}))
        st.session_state.records[key] = record


def toggle_demo() -> None:
    st.session_state.demo = bool(st.session_state.get("demo|on"))
    if st.session_state.demo:
        st.session_state.project = demo_project()
        set_project_widgets(st.session_state.project)  # the form fields show the demo project at once
        if "entries" in st.session_state:
            apply_demo_inputs()


def load_fictitious_export() -> None:
    start_session(read_export(EXAMPLES_DIR / "export_fictif.csv"), "export_fictif.csv")
    st.session_state.page = "flux"


def demo_panel() -> None:
    """Sidebar switch, only on the landing page and only with `?demo` in the URL.

    The mode stays on while moving through the steps (kept in `st.session_state.demo`).
    """
    with st.sidebar:
        st.divider()
        st.checkbox("Mode démo", key="demo|on", value=bool(st.session_state.get("demo")), on_change=toggle_demo,
                    help="Pré-remplit le projet d'exemple et les saisies du scénario (lignes 2 et 3). "
                         "On passe quand même par chaque étape, et rien n'est validé automatiquement.")
        st.button("Charger l'export fictif", key="load_example", on_click=load_fictitious_export, width="stretch",
                  help="Export fictif de 7 collecteurs inventés (examples/export_fictif.csv).")


# --- working records (one per Excel row + flux the drafter worked on) ----------------------------

def record_key(row: int, flux: str, side: str = "offre") -> str:
    """One record per Excel row, flux and side; the offer side keeps the short key."""
    return f"{row}|{flux}" if side == "offre" else f"{row}|{flux}|{side}"


def new_record(row: int, flux: str, side: str = "offre") -> dict:
    return {"ligne_excel": row, "flux": flux, "cote": side, "lot": None, "strategie": None,
            "params": {}, "adapted": None, "decision": None}


def drafter_input(record: dict) -> dict:
    return {"ligne_excel": record["ligne_excel"], "flux": record["flux"], "lot": record["lot"],
            "strategie": record["strategie"], "cote": record.get("cote", "offre"),
            "parametres_chantier": record["params"]}


def current_project() -> dict:
    """The project context (CONTRACTS §13.1), complete with defaults; kept outside widgets."""
    return resolve_project(st.session_state.get("project") or DEFAULT_PROJECT)


def project_summary(project: dict) -> str:
    place = project["localisation"]
    where = " ".join(v for v in (place.get("commune"), f"({place['departement']})" if place.get("departement") else None) if v)
    sides = " + ".join(SIDE_SHORT[s] for s in project["cotes"])
    return (f"{project['type_intervention']} · {where or 'lieu non précisé'} · {sides} · "
            f"rayon {project['rayon_proximite_km']:g} km"
            + (f" (+ {len(project['rayons_specifiques'])} règle(s))" if project["rayons_specifiques"] else ""))


def find_entry(record: dict) -> dict:
    return next(e for e in st.session_state.entries
                if e["ligne_excel"] == record["ligne_excel"] and e["flux"] == record["flux"])


def current_proposition(record: dict, index: list[dict], table: dict) -> dict:
    """Engine proposition + the drafter's decision, if it still applies to the same text."""
    proposition = propose_clauses(find_entry(record), drafter_input(record), index, table,
                                  current_project(), st.session_state.entries)
    decision = record["decision"]
    if decision is None:
        return proposition
    snapshot = (proposition["clause_id"], proposition["texte_prerempli"], record["adapted"])
    if snapshot != decision["snapshot"]:
        record["decision"] = None  # the proposition changed since the decision: ask again
        return proposition
    try:
        return apply_decision(proposition, decision["decision"], decision["reason"], record["adapted"],
                              now=datetime.fromisoformat(decision["date"]))
    except ValueError:
        record["decision"] = None
        return proposition


def decide(record: dict, proposition: dict, decision: str, reason: str | None) -> None:
    try:
        apply_decision(proposition, decision, reason, record["adapted"])  # checks the rules
    except ValueError as error:
        st.session_state.flash = ("error", str(error))
        return
    record["decision"] = {
        "decision": decision,
        "reason": reason,
        "date": datetime.now().astimezone().isoformat(timespec="seconds"),
        "snapshot": (proposition["clause_id"], proposition["texte_prerempli"], record["adapted"]),
    }


# --- display helpers ---------------------------------------------------------------------------

def show_text(text: str | None, markers: list[str]) -> None:
    """Display a clause text with its remaining placeholders highlighted."""
    if not text:
        st.caption("Aucun texte.")
        return
    escaped = html.escape(text)
    for marker in markers:
        escaped = escaped.replace(html.escape(marker), f"<mark>{html.escape(marker)}</mark>")
    escaped = escaped.replace("\n", "<br>")  # keep the paragraphs and lists of the source text
    st.markdown(
        f"<div style='padding:0.75rem 1rem;border:1px solid rgba(128,128,128,.35);border-radius:.5rem;"
        f"line-height:1.55'>{escaped}</div>",
        unsafe_allow_html=True,
    )


# Fixed phrases used to say, in plain French, what a clause asks the contractor to do (no generation).
WORK_PHRASES = {
    "depose": "les travaux de dépose",
    "preparation": "la préparation (tri, nettoyage, conditionnement, stockage)",
    "fourniture_pose": "la fourniture et la pose",
    "transversal": "le suivi",
}
OFFER_GOALS = {
    "reemploi": "en vue du réemploi",
    "reconditionnement": "en vue du reconditionnement",
    "gestion_dechets": "en vue de leur valorisation (gestion des déchets)",
}
DEMAND_ORIGINS = {
    "reemploi": "issus du réemploi",
    "reconditionnement": "reconditionnés",
    "gestion_dechets": "à contenu recyclé",
}
SOURCE_LABELS = {"ekopolis": "Ekopolis", "cstb": "CSTB"}


def clause_by_id(index: list[dict], clause_id: str | None) -> dict | None:
    return next((c for c in index if c["id"] == clause_id), None) if clause_id else None


def short_rubric(clause: dict) -> str:
    return clause["rubrique"].split(" > ")[-1]


def format_km(distance: float) -> str:
    return f"{distance:g} km".replace(".", ",")


def actor_line(actor: dict, current_row: int) -> str:
    mark = "✅" if actor["dans_rayon"] else "⚪"
    distance = "distance inconnue" if actor["distance_km"] is None else format_km(actor["distance_km"])
    where = "*cette ligne*" if actor["ligne_excel"] == current_row else f"ligne {actor['ligne_excel']}"
    return f"{mark} **{actor['collecteur']}** — {distance} · {where}"


def listed_services(text: str) -> list[str]:
    """Items the source text itself lists as bullets ("- Dépose soignée"), taken as they are."""
    items = []
    for line in text.splitlines():
        line = line.strip()
        if line[:2] in {"- ", "• "} and len(line) > 2:
            items.append(line[2:].strip())
    return items


def clause_purpose(proposition: dict, clause: dict, flux: str, side: str) -> str:
    work = WORK_PHRASES[clause["type_travaux"]]
    strategy = proposition["strategie"]
    if side == "demande":
        return (f"Insérée dans le CCTP du lot **{proposition['lot']}**, elle impose à l'entreprise {work} "
                f"de matériaux « {flux} » {DEMAND_ORIGINS[strategy]}.")
    return (f"Insérée dans le CCTP du lot **{proposition['lot']}**, elle impose à l'entreprise {work} "
            f"du flux « {flux} » {OFFER_GOALS[strategy]}.")


def purpose_card(proposition: dict, clause: dict | None, flux: str, side: str) -> None:
    """Top card of step 2: what the clause is for, why it was picked, and where it comes from."""
    with st.container(border=True):
        title_col, badge_col = st.columns([5, 1], vertical_alignment="center")
        with badge_col:
            status_badge(proposition["statut"])
        if clause is None:
            title_col.markdown("#### Pas encore de clause pour cette ligne")
            if proposition["motif"]:
                st.warning(f"Motif : {proposition['motif']}")
            st.write(proposition["justification"])
            if proposition["candidats_alternatifs"]:
                st.caption(f"{len(proposition['candidats_alternatifs'])} passage(s) pourraient convenir une fois "
                           "vos choix faits : voir « Autres passages possibles » ci-dessous.")
            return

        title_col.markdown("#### À quoi sert cette clause ?")
        st.markdown(f"**{short_rubric(clause)}**")
        st.markdown(clause_purpose(proposition, clause, flux, side))
        tags = [f"Lot · {proposition['lot']}", f"Travaux · {WORK_TYPE_LABELS[clause['type_travaux']]}",
                f"Stratégie · {STRATEGY_LABELS[proposition['strategie']]}", f"Côté · {SIDE_SHORT[side]}"]
        st.markdown(" ".join(f":blue-badge[{tag}]" for tag in tags))

        what_col, source_col = st.columns([3, 2], gap="large")
        with what_col:
            services = listed_services(clause["texte"])
            if services:
                st.markdown("**Prestations demandées à l'entreprise** (reprises du texte)\n"
                            + "\n".join(f"- {item}" for item in services))
            lots = ", ".join(clause["lots"]) if clause.get("lots") else "tous lots"
            st.markdown(
                "**Pourquoi cette clause ?**  \n"
                f"✅ Matériau : « {flux} » couvert ({', '.join(clause['pem'])})  \n"
                f"✅ Stratégie : {STRATEGY_LABELS[proposition['strategie']]}  \n"
                f"✅ Lot : {proposition['lot']} (clause prévue pour : {lots})  \n"
                f"✅ Type de travaux : {WORK_TYPE_LABELS[clause['type_travaux']]}"
            )
            st.caption(proposition["justification"])
        with source_col:
            source = SOURCE_LABELS.get(clause.get("source", "ekopolis"), "Ekopolis")
            st.markdown(f"**Source · {source}**  \n{clause['fiche_titre']}  \n"
                        f"Consultée le {clause['date_consultation']}")
            st.link_button(f"Ouvrir la fiche {source}", clause["url"], width="stretch")
            st.caption(f"Référence interne : `{clause['id']}`")


def status_badge(status: str) -> None:
    label, color = STATUS_BADGES[status]
    st.badge(label, color=color)


def propositions_envelope(propositions: list[dict], index_source: str) -> dict:
    return {
        "contract_version": CONTRACT_VERSION,
        "source": {"fichier": st.session_state.source_name, "feuille": "Export"},
        "index_clauses": index_source,
        "genere_le": datetime.now().astimezone().isoformat(timespec="seconds"),
        "projet": current_project(),
        "propositions": propositions,
    }


# --- page --------------------------------------------------------------------------------------

BRAND_CSS = """
<style>
.brand-hero {padding: 2rem 2.25rem; border-radius: 1rem; margin-bottom: 1.5rem; color: #fff;
  background: linear-gradient(135deg, #214faf 0%, #18397f 100%);}
.brand-hero .tag {display: inline-block; background: #7dd800; color: #142a00; font-weight: 600;
  font-size: .8rem; padding: .2rem .7rem; border-radius: 999px; margin-bottom: .8rem;}
.brand-hero .title {font-size: 2.4rem; font-weight: 700; line-height: 1.15; margin-bottom: .4rem;}
.brand-hero .subtitle {font-size: 1.15rem; opacity: .95; margin-bottom: 1rem; max-width: 52rem;}
.brand-hero .lead {line-height: 1.6; opacity: .9; max-width: 52rem; margin-bottom: 1rem;}
.brand-hero .pills span {display: inline-block; border: 1px solid rgba(255,255,255,.45); border-radius: 999px;
  padding: .2rem .75rem; margin: 0 .4rem .4rem 0; font-size: .85rem;}
.brand-hero .pills span::before {content: "✓ "; color: #7dd800; font-weight: 700;}
.brand-steps {display: grid; grid-template-columns: repeat(4, 1fr); gap: .75rem; margin: .25rem 0 1rem;}
.brand-step {border: 1px solid rgba(128,128,128,.3); border-top: 4px solid #7dd800; border-radius: .75rem;
  padding: .9rem 1rem;}
.brand-step .n {display: inline-flex; align-items: center; justify-content: center; width: 1.8rem;
  height: 1.8rem; border-radius: 50%; background: #214faf; color: #fff; font-weight: 700; margin-bottom: .5rem;}
.brand-step b {display: block; margin-bottom: .2rem;}
.brand-step span {font-size: .9rem; opacity: .8;}
.brand-stepper {display: flex; align-items: center; gap: .5rem; flex-wrap: wrap; margin: 0 0 1.25rem;}
.brand-stepper .s {display: flex; align-items: center; gap: .5rem; padding: .4rem .9rem; border-radius: 999px;
  border: 1px solid rgba(128,128,128,.35); font-weight: 500; opacity: .6;}
.brand-stepper .s .n {display: inline-flex; align-items: center; justify-content: center; width: 1.6rem;
  height: 1.6rem; border-radius: 50%; background: rgba(128,128,128,.25); font-weight: 700; font-size: .85rem;}
.brand-stepper .s.current {opacity: 1; border-color: #214faf; background: rgba(33,79,175,.1);}
.brand-stepper .s.current .n {background: #214faf; color: #fff;}
.brand-stepper .s.done {opacity: 1;}
.brand-stepper .s.done .n {background: #7dd800; color: #142a00;}
.brand-stepper .line {flex: 1; max-width: 4rem; height: 2px; background: rgba(128,128,128,.3);}
.brand-stepper .line.done {background: #7dd800;}
@media (max-width: 900px) {.brand-steps {grid-template-columns: 1fr 1fr;}}
</style>
"""

JOURNEY = [
    ("Importer", "l'export AGYRE des collecteurs associés (.xlsx ou .csv)."),
    ("Choisir", "un flux (brique, béton, bois…) et le collecteur concerné."),
    ("Prescrire", "préciser le lot et la stratégie, compléter la clause Ekopolis, la valider."),
    ("Exporter", "le CCTP par lot et le fichier de suivi, prêts pour Excel."),
]


def back_home() -> None:
    st.session_state.page = "accueil"


RULE_COLUMNS = ["flux", "categorie_tri", "strategie", "cote", "rayon_km"]
PROJECT_WIDGETS = ("p|type", "p|commune", "p|cp", "p|radius")


def project_widget_values(project: dict) -> dict:
    place = project.get("localisation") or {}
    return {
        "p|type": project.get("type_intervention") or DEFAULT_PROJECT["type_intervention"],
        "p|commune": place.get("commune") or "",
        "p|cp": place.get("code_postal") or "",
        "p|radius": float(project.get("rayon_proximite_km") or DEFAULT_RADIUS_KM),
    }


def set_project_widgets(project: dict) -> None:
    """Write the project into the form's widget state, so the browser shows the new values."""
    st.session_state.update(project_widget_values(project))
    st.session_state.pop("p|rules", None)  # the rules table restarts from the project's rules


def project_form() -> None:
    """Project context (CONTRACTS §13.1): intervention type, site location, proximity radius and rules.

    Kept in `st.session_state.project` (outside widgets) so it survives page changes.
    """
    project = st.session_state.get("project") or DEFAULT_PROJECT
    for key, value in project_widget_values(project).items():
        if key not in st.session_state:  # widgets are initialised from the project, then own their value
            st.session_state[key] = value
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2, 2, 1, 1])
        intervention = c1.selectbox(
            "Type d'intervention", INTERVENTIONS, key="p|type",
            help="Déconstruction : côté offre (gisements sortants). Construction, espace extérieur, projet urbain : "
                 "côté demande (intégration de réemploi). Réhabilitation : les deux.",
        )
        commune = c2.text_input("Commune du chantier", key="p|commune")
        postal_code = c3.text_input("Code postal", key="p|cp")
        radius = c4.number_input("Rayon (km)", min_value=1.0, max_value=2000.0, step=5.0, key="p|radius",
                                 help="Au-delà, un collecteur n'est plus considéré « à proximité ».")
        with st.expander("Rayons spécifiques (optionnel)"):
            st.caption("Le rayon peut dépendre du flux, de la catégorie de tri, de la stratégie ou du côté. "
                       "La règle qui correspond au plus de critères l'emporte.")
            rules = pd.DataFrame(project.get("rayons_specifiques") or [], columns=RULE_COLUMNS)
            edited = st.data_editor(
                rules, num_rows="dynamic", hide_index=True, width="stretch", key="p|rules",
                column_config={
                    "flux": st.column_config.TextColumn("Flux"),
                    "categorie_tri": st.column_config.SelectboxColumn(
                        "Catégorie de tri", options=pem_table.get("categories_tri", [])),
                    "strategie": st.column_config.SelectboxColumn("Stratégie", options=list(STRATEGIES)),
                    "cote": st.column_config.SelectboxColumn("Côté", options=["offre", "demande"]),
                    "rayon_km": st.column_config.NumberColumn("Rayon (km)", min_value=1.0),
                },
            )
    specific = [
        {k: v for k, v in row.items() if not pd.isna(v) and v != ""}
        for row in edited.to_dict("records")
        if not pd.isna(row.get("rayon_km"))
    ]
    st.session_state.project = {
        "type_intervention": intervention,
        "localisation": {"commune": commune.strip() or None, "code_postal": postal_code.strip() or None},
        "rayon_proximite_km": radius,
        "rayons_specifiques": specific,
    }
    st.caption("Projet : " + project_summary(current_project()))


def home_page(index_size: int, index_source: str) -> None:
    """Landing page: what the tool is, the project, and the import."""
    st.markdown(
        """
<div class="brand-hero">
  <div class="tag">Économie circulaire · Déconstruction et construction</div>
  <div class="title">Du PEMD au CCTP</div>
  <div class="subtitle">Éléments de prescription d'économie circulaire pour le CCTP, lot par lot, à partir
    de l'export AGYRE et du clausier Ekopolis.</div>
  <div class="lead">Le diagnostic PEMD recense les produits, équipements, matériaux et déchets d'un bâtiment
    à déconstruire. AGYRE en tire, pour chaque flux, les collecteurs capables de les reprendre. Cet outil fait
    le pont avec le CCTP : pour chaque flux, côté déconstruction (offre) comme côté construction (demande), il
    propose le passage adapté du clausier Ekopolis, pré-rempli avec les données du chantier, toujours relié à sa
    source, avec les collecteurs à proximité du chantier. Vous gardez la main : valider, écarter ou mettre en
    attente.</div>
  <div class="pills"><span>Aucune rédaction à partir de zéro</span><span>Chaque clause reliée à sa source
    Ekopolis</span><span>Le rédacteur décide</span><span>Collecteurs à proximité</span><span>Données lues sur ce poste</span></div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.subheader("Votre projet")
    project_form()

    st.subheader("Commencer")
    if "entries" in st.session_state:
        with st.container(border=True):
            info_col, resume_col = st.columns([3, 1], vertical_alignment="center")
            info_col.markdown(f"**Dossier en cours** : {st.session_state.source_name} · "
                              f"{len(st.session_state.records)} ligne(s) traitée(s)")
            resume_col.button("Reprendre le dossier →", key="resume", type="primary", on_click=go,
                              args=("flux",), width="stretch")
    with st.container(border=True):
        st.markdown("#### Importer votre export AGYRE")
        st.info("Importez l'export AGYRE : fichier .xlsx (feuille « Export ») ou .csv.")
        uploaded = st.file_uploader("Export AGYRE", type=["xlsx", "csv"], label_visibility="collapsed")
        if uploaded is not None and st.session_state.get("uploaded_id") != uploaded.file_id:
            try:
                start_session(read_uploaded_export(uploaded), uploaded.name)
                st.session_state.uploaded_id = uploaded.file_id
                st.session_state.page = "flux"
                st.rerun()
            except ExportFormatError as error:
                st.error(f"Fichier non reconnu : {error}")
        st.caption("🔒 Le fichier est lu sur ce poste et n'est envoyé nulle part. Les fiches Ekopolis sont "
                   "consultées sans transmettre de données de l'opération.")

    st.subheader("Comment ça marche")
    steps = "".join(f'<div class="brand-step"><div class="n">{n}</div><b>{html.escape(title)}</b>'
                    f'<span>{html.escape(text)}</span></div>'
                    for n, (title, text) in enumerate(JOURNEY, start=1))
    st.markdown(f'<div class="brand-steps">{steps}</div>', unsafe_allow_html=True)
    st.caption(f"Index des clauses : {index_source} · {index_size} passages")


STEPS = [("flux", "Flux et collecteur"), ("prescription", "Prescription"), ("dossier", "Dossier et export")]
STEP_NAMES = [name for name, _ in STEPS]


def go(page: str) -> None:
    st.session_state.page = page


def stepper(current: str) -> None:
    """Progress bar of the three working steps (done steps in green, current one in blue)."""
    position = STEP_NAMES.index(current)
    parts = []
    for i, (_, label) in enumerate(STEPS):
        state = "done" if i < position else "current" if i == position else ""
        if i:
            parts.append(f'<div class="line {"done" if i <= position else ""}"></div>')
        number = "✓" if state == "done" else str(i + 1)
        parts.append(f'<div class="s {state}"><span class="n">{number}</span>{html.escape(label)}</div>')
    st.markdown(f'<div class="brand-stepper">{"".join(parts)}</div>', unsafe_allow_html=True)


def selected_entry(entries: list[dict]) -> dict | None:
    """The (Excel row, flux) picked at step 1, kept outside widgets so it survives page changes."""
    selection = st.session_state.get("selection")
    if not selection:
        return None
    return next((e for e in entries if (e["ligne_excel"], e["flux"]) == tuple(selection)), None)


st.set_page_config(page_title="Du PEMD au CCTP", page_icon="♻️", layout="wide")
st.markdown(BRAND_CSS, unsafe_allow_html=True)
index, pem_table, index_source = load_reference_data()

page = st.session_state.get("page", "accueil")
if "entries" not in st.session_state or page not in STEP_NAMES:
    home_page(len(index), index_source)
    if demo_available():
        demo_panel()
    st.stop()

entries: list[dict] = st.session_state.entries
records: dict[str, dict] = st.session_state.records
project = current_project()
if st.session_state.get("side") not in project["cotes"]:
    st.session_state.side = project["cotes"][0]
entry = selected_entry(entries)
if entry is None:  # default: the first row of the first flux, as step 1 shows it
    entry = entries[0]
    st.session_state.selection = (entry["ligne_excel"], entry["flux"])

propositions = sorted((current_proposition(r, index, pem_table) for r in records.values()),
                      key=lambda p: (p["ligne_excel"], p["flux"]))
counts = {status: sum(p["statut"] == status for p in propositions) for status in STATUS_BADGES}

with st.sidebar:
    st.markdown("### ♻️ Du PEMD au CCTP")
    st.caption(f"Export : **{st.session_state.source_name}** · "
               f"{len({e['ligne_excel'] for e in entries})} collecteurs · {len(entries)} couples collecteur × flux")
    st.caption("Projet : " + project_summary(project))
    st.markdown("**Étapes**")
    for i, (name, label) in enumerate(STEPS, start=1):
        st.button(f"{i}. {label}", key="step|" + name, on_click=go, args=(name,), width="stretch",
                  type="primary" if name == page else "secondary")
    st.markdown("**Dossier**")
    c1, c2 = st.columns(2)
    c1.metric("Validées", counts["validee"])
    c2.metric("En attente", counts["en_attente"])
    c1.metric("Écartées", counts["ecartee"])
    c2.metric("À décider", counts["proposee"])
    st.divider()
    st.button("← Retour à l'accueil", key="back_home", on_click=back_home, width="stretch")
    st.caption(f"Index des clauses : {index_source} · {len(index)} passages")

stepper(page)

if "flash" in st.session_state:
    kind, message = st.session_state.pop("flash")
    getattr(st, kind)(message)


# Step 1. Flux and associated collectors ---------------------------------------------------------
if page == "flux":
    st.header("Choisissez un flux et un collecteur")
    st.caption("Chaque ligne de l'export associe un collecteur aux flux qu'il peut reprendre. "
               "Choisissez le flux à prescrire, puis la ligne (le collecteur) concernée.")

    flux_options = list(dict.fromkeys(e["flux"] for e in entries))
    flux_col, _ = st.columns([1, 2])
    flux = flux_col.selectbox(
        "Flux", flux_options, key=WIDGET_PREFIX + "flux",
        index=flux_options.index(entry["flux"]) if entry and entry["flux"] in flux_options else 0,
    )
    candidates = [e for e in entries if e["flux"] == flux]
    step_radius = radius_for(project, flux=flux, categorie_tri=resolve_pem(flux, pem_table)[1],
                             cote=st.session_state.side)
    in_radius = {a["ligne_excel"]: a["dans_rayon"] for a in nearby_actors(flux, entries, step_radius)}

    def row_status(e: dict) -> str:
        parts = []
        for side in project["cotes"]:
            record = records.get(record_key(e["ligne_excel"], flux, side))
            if record is not None:
                status = STATUS_BADGES[current_proposition(record, index, pem_table)["statut"]][0]
                parts.append(f"{SIDE_SHORT[side]} : {status}" if len(project["cotes"]) > 1 else status)
        return " · ".join(parts) or "Non traitée"

    st.dataframe(
        [
            {
                "Ligne Excel": e["ligne_excel"],
                "Collecteur": e["collecteur"],
                "Ville": e["collecteur_infos"]["coordonnees"]["ville"],
                "Distance (km)": e["collecteur_infos"]["distance_km"],
                f"Dans le rayon ({step_radius:g} km)": "✓" if in_radius.get(e["ligne_excel"]) else "—",
                "Favori": "oui" if e["collecteur_infos"]["favori"] else "",
                "Statut": row_status(e),
            }
            for e in candidates
        ],
        hide_index=True,
        width="stretch",
    )
    row_col, _ = st.columns([1, 2])
    chosen = row_col.selectbox(
        "Collecteur (ligne de l'export)", candidates,
        format_func=lambda e: f"Ligne {e['ligne_excel']} · {e['collecteur']}",
        index=candidates.index(entry) if entry in candidates else 0,
        key=WIDGET_PREFIX + "row|" + flux,
    )
    st.session_state.selection = (chosen["ligne_excel"], flux)

    info = chosen["collecteur_infos"]
    with st.expander("Données du collecteur"):
        coordinates = info["coordonnees"]
        st.write(", ".join(v for v in (coordinates["adresse"], coordinates["code_postal"], coordinates["ville"]) if v)
                 + (f" · {coordinates['telephone']}" if coordinates["telephone"] else ""))
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tonnage", info["tonnage"])
        m2.metric("Volume", info["volume"])
        m3.metric("Nombre de lignes", info["nb_lignes"])
        m4.metric("% du total", info["pourcentage_total"])
        st.caption("Tonnage, volume et nombre de lignes sont agrégés **par collecteur**, tous flux confondus : "
                   "ils ne décrivent pas ce flux. « Favori » ne vaut pas validation d'une stratégie. "
                   "Le nom du collecteur ne suffit pas à établir le traitement prévu.")

    st.divider()
    back_col, _, next_col = st.columns([1, 1, 1])
    if records:
        back_col.button(f"Voir le dossier ({len(records)})", key="goto|dossier", on_click=go, args=("dossier",),
                        width="stretch")
    next_col.button(f"Prescrire la ligne {chosen['ligne_excel']} · {flux} →", key="next|prescription",
                    type="primary", on_click=go, args=("prescription",), width="stretch")


# Step 2. Drafter input and proposition ----------------------------------------------------------
elif page == "prescription":
    flux = entry["flux"]

    with st.container(border=True):
        context_col, change_col = st.columns([4, 1], vertical_alignment="center")
        context_col.markdown(f"**Ligne {entry['ligne_excel']} · {flux}** — {entry['collecteur']}")
        change_col.button("Changer de ligne", key="back|flux", on_click=go, args=("flux",), width="stretch")
        sides = project["cotes"]
        if len(sides) > 1:
            side = st.radio("Côté", sides, index=sides.index(st.session_state.side), horizontal=True,
                            format_func=SIDE_LABELS.get, key="s|side",
                            help="Un même flux peut être prescrit des deux côtés : déposer les briques (offre), "
                                 "reposer des briques de réemploi (demande).")
            st.session_state.side = side
        else:
            side = sides[0]
            st.caption(f"Côté : {SIDE_LABELS[side]} (projet de type « {project['type_intervention']} »)")

    key = record_key(entry["ligne_excel"], flux, side)
    record = records.setdefault(key, new_record(entry["ligne_excel"], flux, side))
    w = WIDGET_PREFIX + key + "|"

    # The drafter's choices come first in the script (the card above them depends on them),
    # but are displayed in the left column below the card.
    card = st.container()
    left, right = st.columns([2, 3], gap="large")

    with left:
        st.subheader("1. Vos choix")
        side_lots = LOTS_BY_SIDE[side]
        lot_options = [NOT_SET] + side_lots + ([record["lot"]] if record["lot"] and record["lot"] not in side_lots else [])
        lot = st.selectbox("Lot de travaux", lot_options,
                           index=lot_options.index(record["lot"]) if record["lot"] else 0, key=w + "lot")
        record["lot"] = None if lot == NOT_SET else lot

        strategy_options = [None, *STRATEGIES]
        strategy = st.radio("Stratégie", strategy_options,
                            index=strategy_options.index(record["strategie"]),
                            format_func=lambda s: "Non précisée" if s is None else STRATEGY_LABELS[s].capitalize(),
                            key=w + "strategy")
        record["strategie"] = strategy

        proposition = current_proposition(record, index, pem_table)
        clause = clause_by_id(index, proposition["clause_id"])
        if clause and clause.get("a_completer"):
            placeholders = clause["a_completer"]
            st.subheader("2. Compléter la clause")
            for placeholder in placeholders:
                name = placeholder["parametre"]
                record["params"][name] = st.text_input(
                    placeholder.get("aide") or name,
                    value=record["params"].get(name, ""),
                    help=f"Remplace {placeholder['marqueur']} dans le texte",
                    key=w + "param|" + name,
                )
            proposition = current_proposition(record, index, pem_table)
            filled = len(placeholders) - len(proposition["trous_restants"])
            st.progress(filled / len(placeholders), text=f"{filled} / {len(placeholders)} élément(s) complété(s)")

        actors = proposition["acteurs_proches"]
        in_radius = sum(a["dans_rayon"] for a in actors)
        st.subheader("Qui peut reprendre ce flux ?")
        st.caption(f"{in_radius} collecteur(s) sur {len(actors)} dans un rayon de "
                   f"{proposition['rayon_proximite_km']:g} km. Ce sont des candidats : la distance informe le choix, "
                   "elle ne décide pas de la stratégie.")
        st.markdown("  \n".join(actor_line(a, entry["ligne_excel"]) for a in actors))
        decision_box = st.container()  # filled at the end, once the text (and any edit) is final

    with card:
        purpose_card(proposition, clause, flux, side)

    with right:
        if proposition["clause_id"]:
            st.subheader("Texte qui ira dans le CCTP")
            show_text(final_text(proposition), proposition["trous_restants"])
            with st.expander("Comparer avec le passage Ekopolis original"):
                show_text(proposition["texte_source"], [p["marqueur"] for p in clause.get("a_completer", [])])
            with st.expander("Retoucher le texte (facultatif)"):
                prefilled = proposition["texte_prerempli"] or ""
                # A new widget whenever the prefilled text changes (parameters edited), so a stale
                # copy of the old text is never mistaken for an edit by the drafter.
                edit_key = f"{w}edit|{proposition['clause_id']}|{zlib.crc32(prefilled.encode())}"
                edited = st.text_area("Texte retouché", value=record["adapted"] or prefilled, height=220,
                                      key=edit_key)
                record["adapted"] = edited if edited.strip() != prefilled.strip() else None
                proposition = current_proposition(record, index, pem_table)

        checks = proposition["a_verifier"]
        alerts = proposition["alertes_territoriales"]
        if checks or alerts:
            with st.expander(f"Points d'attention avant de valider ({len(checks) + len(alerts)})",
                             expanded=bool(alerts) or not proposition["clause_id"]):
                for alert in alerts:
                    st.warning(f"Ancrage territorial — {alert}")
                if checks:
                    st.markdown("\n".join(f"- {check}" for check in checks))
        alternatives = [c for c in (clause_by_id(index, i) for i in proposition["candidats_alternatifs"]) if c]
        if alternatives:
            with st.expander(f"Autres passages possibles ({len(alternatives)})"):
                st.markdown("\n".join(
                    f"- **{short_rubric(c)}** — [{c['fiche_titre']}]({c['url']})" for c in alternatives
                ))

    with decision_box:
        st.subheader("3. Votre décision")
        allowed, why_not = can_validate(proposition, record["adapted"])
        reason = st.text_input("Motif (obligatoire pour écarter ou mettre en attente)", key=w + "reason")
        b1, b2, b3 = st.columns(3)
        if b1.button("Valider", type="primary", disabled=not allowed, key=w + "validate", width="stretch"):
            decide(record, proposition, "validee", reason)
            st.rerun()
        if b2.button("Écarter", key=w + "discard", width="stretch"):
            decide(record, proposition, "ecartee", reason)
            st.rerun()
        if b3.button("En attente", key=w + "hold", help="Mettre la ligne en attente (motif obligatoire)", width="stretch"):
            decide(record, proposition, "en_attente", reason)
            st.rerun()
        if not allowed and why_not:
            st.caption(why_not)
        if proposition["decision_redacteur"]:
            d = proposition["decision_redacteur"]
            st.success(f"Décision enregistrée le {d['date']}" + (f" — {d['motif']}" if d["motif"] else "")
                       + ". Traitez une autre ligne ou passez à l'export.")

    st.divider()
    back_col, _, next_col = st.columns([1, 1, 1])
    back_col.button("← Traiter une autre ligne", key="prev|flux", on_click=go, args=("flux",), width="stretch")
    next_col.button("Dossier et export →", key="next|dossier", type="primary", on_click=go, args=("dossier",),
                    width="stretch")


# Step 3. File and exports (CSV, built in memory: nothing is written on disk) --------------------
else:
    st.header("Votre dossier")
    if not propositions:
        st.info("Aucune ligne traitée pour l'instant : commencez par choisir un flux et un collecteur.")
    st.dataframe(
        [
            {
                "Ligne": p["ligne_excel"], "Flux": p["flux"], "Côté": SIDE_SHORT.get(p.get("cote"), ""),
                "Collecteur": p["collecteur"], "Lot": p["lot"],
                "Stratégie": STRATEGY_LABELS.get(p["strategie"], "") if p["strategie"] else "",
                "Clause": p["clause_id"], "Statut": STATUS_BADGES[p["statut"]][0],
                "Motif": p["motif"] or (p["decision_redacteur"] or {}).get("motif"),
            }
            for p in propositions
        ],
        hide_index=True,
        width="stretch",
    )

    remove_col, _ = st.columns([2, 3])
    to_remove = remove_col.selectbox("Retirer une ligne du dossier", [None, *records],
                                     format_func=lambda k: "—" if k is None else f"Ligne {k.replace('|', ' · ')}",
                                     key=WIDGET_PREFIX + "remove")
    if to_remove and remove_col.button("Retirer", key=WIDGET_PREFIX + "remove_btn"):
        del records[to_remove]
        st.rerun()

    st.header("Exporter")
    export_lots = lots(propositions)
    excel = st.toggle("Format Excel français (séparateur « ; »)", key=WIDGET_PREFIX + "excel",
                      help="UTF-8 avec BOM et « ; » : s'ouvre directement dans Excel.")
    cctp_col, tracking_col, other_col = st.columns(3)

    with cctp_col, st.container(border=True, height="stretch"):
        st.markdown("**CCTP par lot**")
        st.caption("Les clauses validées, regroupées par lot, avec leur source Ekopolis.")
        if not export_lots:
            st.caption("Aucune clause validée pour l'instant.")
        for lot in export_lots:
            try:
                content = cctp_csv(propositions, lot, excel)
            except ExportError as error:
                st.error(str(error))
                continue
            st.download_button(f"CCTP — {lot}", content, file_name=lot_filename(lot), mime="text/csv",
                               type="primary", key=WIDGET_PREFIX + "dl|cctp|" + lot, width="stretch")

    with tracking_col, st.container(border=True, height="stretch"):
        st.markdown("**Suivi (toutes les lignes)**")
        st.caption("Relie chaque proposition à sa ligne Excel, son flux, sa source et la décision ; "
                   "explique pourquoi une ligne est en attente.")
        st.download_button("suivi.csv", tracking_csv(propositions, excel), file_name="suivi.csv", mime="text/csv",
                           disabled=not propositions, key=WIDGET_PREFIX + "dl|tracking", width="stretch")

    with other_col, st.container(border=True, height="stretch"):
        st.markdown("**Synthèse et intégration**")
        st.caption("Matrice lots × flux, et propositions au format JSON pour l'outil AGYRE.")
        st.download_button("matrice.csv (lots × 9 flux)", matrix_csv(propositions, excel), file_name="matrice.csv",
                           mime="text/csv", disabled=not propositions, key=WIDGET_PREFIX + "dl|matrix",
                           width="stretch")
        st.download_button(
            "propositions.json",
            json.dumps(propositions_envelope(propositions, index_source), ensure_ascii=False, indent=2),
            file_name="propositions.json",
            mime="application/json",
            disabled=not propositions,
            key=WIDGET_PREFIX + "dl|json",
            width="stretch",
        )

    st.divider()
    back_col, _, _ = st.columns([1, 1, 1])
    back_col.button("← Traiter une autre ligne", key="prev|flux", on_click=go, args=("flux",), width="stretch")
