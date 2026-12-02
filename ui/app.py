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

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.decisions import apply_decision, can_validate, final_text  # noqa: E402
from core.engine import STRATEGIES, STRATEGY_LABELS, propose_clauses  # noqa: E402
from core.export_reader import ExportFormatError, read_export  # noqa: E402
from core.pipeline import CONTRACT_VERSION  # noqa: E402
from exports.cctp_csv import ExportError, cctp_csv, lot_filename, lots  # noqa: E402
from exports.matrix import matrix_csv  # noqa: E402
from exports.tracking import tracking_csv  # noqa: E402

EXAMPLES_DIR = ROOT / "examples"

# Lot vocabulary (CONTRACTS §5): deconstruction lots first (the brief's CCTP), then construction lots.
LOTS = [
    "Déconstruction", "Curage", "Désamiantage", "Démolition",
    "Lot 1 Maçonnerie", "Lot 2 Charpente couverture", "Lot 3 Étanchéité", "Lot 4 Menuiseries",
    "Lot 5 Plâtrerie", "Lot 6 Plomberie sanitaire chauffage gaz", "Lot 7 Électricité & ventilation",
    "Lot 8 Chape liquide", "Lot 9 Carrelage & faïence", "Lot 10 Revêtement sol souple", "Lot 11 Peinture",
]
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


def start_session(entries: list[dict], source_name: str, preset_inputs: list[dict] | None = None) -> None:
    """Reset the working session on a new export."""
    for key in [k for k in st.session_state if str(k).startswith(WIDGET_PREFIX)]:
        del st.session_state[key]
    st.session_state.entries = entries
    st.session_state.source_name = source_name
    st.session_state.records = {}
    for item in preset_inputs or []:
        record = new_record(item["ligne_excel"], item["flux"])
        record.update(lot=item.get("lot"), strategie=item.get("strategie"),
                      params=dict(item.get("parametres_chantier") or {}))
        st.session_state.records[record_key(item["ligne_excel"], item["flux"])] = record


def load_example(with_demo_inputs: bool) -> None:
    entries = read_export(EXAMPLES_DIR / "export_fictif.csv")
    preset = None
    if with_demo_inputs:
        preset = json.loads((EXAMPLES_DIR / "redacteur_inputs.example.json").read_text(encoding="utf-8"))
        preset = preset["redacteur_inputs"]
    start_session(entries, "export_fictif.csv", preset)


# --- working records (one per Excel row + flux the drafter worked on) ----------------------------

def record_key(row: int, flux: str) -> str:
    return f"{row}|{flux}"


def new_record(row: int, flux: str) -> dict:
    return {"ligne_excel": row, "flux": flux, "lot": None, "strategie": None,
            "params": {}, "adapted": None, "decision": None}


def drafter_input(record: dict) -> dict:
    return {"ligne_excel": record["ligne_excel"], "flux": record["flux"], "lot": record["lot"],
            "strategie": record["strategie"], "parametres_chantier": record["params"]}


def find_entry(record: dict) -> dict:
    return next(e for e in st.session_state.entries
                if e["ligne_excel"] == record["ligne_excel"] and e["flux"] == record["flux"])


def current_proposition(record: dict, index: list[dict], table: dict) -> dict:
    """Engine proposition + the drafter's decision, if it still applies to the same text."""
    proposition = propose_clauses(find_entry(record), drafter_input(record), index, table)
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
    st.markdown(
        f"<div style='padding:0.75rem 1rem;border:1px solid rgba(128,128,128,.35);border-radius:.5rem;"
        f"line-height:1.55'>{escaped}</div>",
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> None:
    label, color = STATUS_BADGES[status]
    st.badge(label, color=color)


def propositions_envelope(propositions: list[dict], index_source: str) -> dict:
    return {
        "contract_version": CONTRACT_VERSION,
        "source": {"fichier": st.session_state.source_name, "feuille": "Export"},
        "index_clauses": index_source,
        "genere_le": datetime.now().astimezone().isoformat(timespec="seconds"),
        "propositions": propositions,
    }


# --- page --------------------------------------------------------------------------------------

st.set_page_config(page_title="Du PEMD au CCTP", layout="wide")
st.title("Du PEMD au CCTP")
st.caption("Clauses d'économie circulaire pour le CCTP de déconstruction, à partir de l'export AGYRE "
           "et du clausier Ekopolis.")

index, pem_table, index_source = load_reference_data()

with st.sidebar:
    st.header("Export AGYRE")
    uploaded = st.file_uploader("Fichier .xlsx (feuille « Export ») ou .csv", type=["xlsx", "csv"])
    if uploaded is not None and st.session_state.get("uploaded_id") != uploaded.file_id:
        try:
            start_session(read_uploaded_export(uploaded), uploaded.name)
            st.session_state.uploaded_id = uploaded.file_id
        except ExportFormatError as error:
            st.error(f"Fichier non reconnu : {error}")
    st.button("Charger l'exemple fictif", key="load_example", on_click=load_example, args=(False,),
              width="stretch")
    st.button("Exemple fictif + saisies de démo", key="load_demo", on_click=load_example, args=(True,),
              width="stretch")
    st.caption("Le fichier est lu sur ce poste et n'est envoyé nulle part. Les fiches Ekopolis sont "
               "consultées sans transmettre de données de l'opération.")
    st.divider()
    st.caption(f"Index des clauses : {index_source} · {len(index)} passages")

if "entries" not in st.session_state:
    st.info("Importez l'export AGYRE (barre latérale) ou chargez l'exemple fictif pour commencer.")
    st.stop()

entries: list[dict] = st.session_state.entries
records: dict[str, dict] = st.session_state.records
st.caption(f"Export : **{st.session_state.source_name}** · {len({e['ligne_excel'] for e in entries})} "
           f"collecteurs · {len(entries)} couples collecteur × flux")

if "flash" in st.session_state:
    kind, message = st.session_state.pop("flash")
    getattr(st, kind)(message)

# 1. Flux and associated collectors
st.header("1. Flux et collecteurs associés")
flux_options = list(dict.fromkeys(e["flux"] for e in entries))
flux = st.selectbox("Flux", flux_options, key=WIDGET_PREFIX + "flux")
candidates = [e for e in entries if e["flux"] == flux]

st.dataframe(
    [
        {
            "Ligne Excel": e["ligne_excel"],
            "Collecteur": e["collecteur"],
            "Ville": e["collecteur_infos"]["coordonnees"]["ville"],
            "Distance (km)": e["collecteur_infos"]["distance_km"],
            "Favori": "oui" if e["collecteur_infos"]["favori"] else "",
        }
        for e in candidates
    ],
    hide_index=True,
    width="stretch",
)
entry = st.selectbox(
    "Collecteur (ligne de l'export)",
    candidates,
    format_func=lambda e: f"Ligne {e['ligne_excel']} · {e['collecteur']}",
    key=WIDGET_PREFIX + "row|" + flux,
)
info = entry["collecteur_infos"]
with st.expander("Données du collecteur"):
    coordinates = info["coordonnees"]
    st.write(", ".join(v for v in (coordinates["adresse"], coordinates["code_postal"], coordinates["ville"]) if v)
             + (f" · {coordinates['telephone']}" if coordinates["telephone"] else ""))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tonnage", info["tonnage"])
    c2.metric("Volume", info["volume"])
    c3.metric("Nombre de lignes", info["nb_lignes"])
    c4.metric("% du total", info["pourcentage_total"])
    st.caption("Tonnage, volume et nombre de lignes sont agrégés **par collecteur**, tous flux confondus : "
               "ils ne décrivent pas ce flux. « Favori » ne vaut pas validation d'une stratégie. "
               "Le nom du collecteur ne suffit pas à établir le traitement prévu.")

key = record_key(entry["ligne_excel"], flux)
record = records.setdefault(key, new_record(entry["ligne_excel"], flux))
w = WIDGET_PREFIX + key + "|"

# 2. Drafter input and proposition
st.header("2. Prescription")
left, right = st.columns([2, 3], gap="large")

with left:
    st.subheader("Saisie du rédacteur")
    lot_options = [NOT_SET] + LOTS + ([record["lot"]] if record["lot"] and record["lot"] not in LOTS else [])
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
    clause = next((c for c in index if c["id"] == proposition["clause_id"]), None)
    if clause and clause.get("a_completer"):
        st.markdown("**Paramètres du chantier**")
        for placeholder in clause["a_completer"]:
            name = placeholder["parametre"]
            record["params"][name] = st.text_input(
                placeholder.get("aide") or name,
                value=record["params"].get(name, ""),
                help=f"Remplace {placeholder['marqueur']} dans le texte",
                key=w + "param|" + name,
            )
        proposition = current_proposition(record, index, pem_table)

with right:
    st.subheader("Proposition")
    status_badge(proposition["statut"])
    st.write(proposition["justification"])
    if proposition["motif"]:
        (st.warning if proposition["statut"] == "en_attente" else st.info)(f"Motif : {proposition['motif']}")

    if proposition["clause_id"]:
        source_col, link_col = st.columns([3, 1])
        source_col.markdown(f"**{proposition['fiche_titre']}**  \n{proposition['rubrique']}  \n"
                            f"Consulté le {proposition['date_consultation']} · `{proposition['clause_id']}`")
        link_col.link_button("Ouvrir la fiche Ekopolis", proposition["url"], width="stretch")

    for alert in proposition["alertes_territoriales"]:
        st.warning(f"Ancrage territorial — {alert}")
    if proposition["a_verifier"]:
        st.markdown("**À vérifier**\n" + "\n".join(f"- {check}" for check in proposition["a_verifier"]))
    if proposition["candidats_alternatifs"]:
        st.caption("Autres passages possibles : " + ", ".join(f"`{c}`" for c in proposition["candidats_alternatifs"]))

    if proposition["clause_id"]:
        cctp_tab, source_tab = st.tabs(["Texte pour le CCTP", "Passage source (Ekopolis)"])
        with cctp_tab:
            show_text(final_text(proposition), proposition["trous_restants"])
            with st.expander("Retoucher le texte (facultatif)"):
                prefilled = proposition["texte_prerempli"] or ""
                # A new widget whenever the prefilled text changes (parameters edited), so a stale
                # copy of the old text is never mistaken for an edit by the drafter.
                edit_key = f"{w}edit|{proposition['clause_id']}|{zlib.crc32(prefilled.encode())}"
                edited = st.text_area("Texte retouché", value=record["adapted"] or prefilled, height=180,
                                      key=edit_key)
                record["adapted"] = edited if edited.strip() != prefilled.strip() else None
                proposition = current_proposition(record, index, pem_table)
        with source_tab:
            show_text(proposition["texte_source"], [p["marqueur"] for p in clause.get("a_completer", [])])

    st.markdown("**Décision**")
    allowed, why_not = can_validate(proposition, record["adapted"])
    reason = st.text_input("Motif (obligatoire pour écarter ou mettre en attente)", key=w + "reason")
    b1, b2, b3 = st.columns(3)
    if b1.button("Valider", type="primary", disabled=not allowed, key=w + "validate", width="stretch"):
        decide(record, proposition, "validee", reason)
        st.rerun()
    if b2.button("Écarter", key=w + "discard", width="stretch"):
        decide(record, proposition, "ecartee", reason)
        st.rerun()
    if b3.button("Mettre en attente", key=w + "hold", width="stretch"):
        decide(record, proposition, "en_attente", reason)
        st.rerun()
    if not allowed and why_not:
        st.caption(why_not)
    if proposition["decision_redacteur"]:
        d = proposition["decision_redacteur"]
        st.caption(f"Décision enregistrée le {d['date']}" + (f" — {d['motif']}" if d["motif"] else ""))

# 3. File and exports (CSV, built in memory: nothing is written on disk)
st.header("3. Dossier et export")
propositions = sorted((current_proposition(r, index, pem_table) for r in records.values()),
                      key=lambda p: (p["ligne_excel"], p["flux"]))
st.dataframe(
    [
        {
            "Ligne": p["ligne_excel"], "Flux": p["flux"], "Collecteur": p["collecteur"], "Lot": p["lot"],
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

export_lots = lots(propositions)
excel = st.toggle("Format Excel français (séparateur « ; »)", key=WIDGET_PREFIX + "excel",
                  help="UTF-8 avec BOM et « ; » : s'ouvre directement dans Excel.")
cctp_col, tracking_col, other_col = st.columns(3)

with cctp_col:
    st.markdown("**CCTP par lot**")
    if not export_lots:
        st.caption("Aucune clause validée pour l'instant.")
    for lot in export_lots:
        try:
            content = cctp_csv(propositions, lot, excel)
        except ExportError as error:
            st.error(str(error))
            continue
        st.download_button(f"CCTP — {lot}", content, file_name=lot_filename(lot), mime="text/csv",
                           key=WIDGET_PREFIX + "dl|cctp|" + lot, width="stretch")

with tracking_col:
    st.markdown("**Suivi (toutes les lignes)**")
    st.download_button("suivi.csv", tracking_csv(propositions, excel), file_name="suivi.csv", mime="text/csv",
                       disabled=not propositions, key=WIDGET_PREFIX + "dl|tracking", width="stretch")
    st.caption("Relie chaque proposition à sa ligne Excel, son flux, sa source et la décision ; "
               "explique pourquoi une ligne est en attente.")

with other_col:
    st.markdown("**Synthèse et intégration**")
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
