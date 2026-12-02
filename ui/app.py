"""Demo user interface (P3) — skeleton.

Run: streamlit run ui/app.py
The UI calls core/ and exports/; it holds no business rule.
User-facing text stays in French (end users are French-speaking).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

EXAMPLES_DIR = ROOT / "examples"
SUMMARY_FIELDS = ("ligne_excel", "collecteur", "flux", "lot", "strategie", "clause_id", "statut", "motif")

st.set_page_config(page_title="Du PEMD au CCTP", layout="wide")
st.title("Du PEMD au CCTP — clauses d'économie circulaire")
st.caption("Squelette : le parcours du rédacteur sera branché sur core/ (voir docs/TASKS.md, P3).")

propositions = json.loads((EXAMPLES_DIR / "propositions.example.json").read_text(encoding="utf-8"))
st.subheader("Aperçu des propositions d'exemple (données fictives)")
st.dataframe(
    [{field: p[field] for field in SUMMARY_FIELDS} for p in propositions["propositions"]],
    width="stretch",
)
