import streamlit as st
from io import StringIO

from src.ui import render_sidebar
from src.data import (
    make_blank_df,
    ensure_month_columns,
    coerce_plan_types,  # make sure this helper exists as added earlier
)
from src.components.grid import build_column_config
from src.storage import save_plan, load_plan_meta, list_plans

st.set_page_config(page_title="Dienstplan — Planner", layout="wide")

# Sidebar controls (shared)
state = render_sidebar()
period = (state["year"], state["month"])

st.title("📋 Planner")
st.caption("Monatsplan bearbeiten. Kurze Codes pro Tag (z. B. F, S, N, C).")

# ---------- Initialize once ----------
if "active_period" not in st.session_state:
    st.session_state.active_period = period

if "df" not in st.session_state or st.session_state.df is None:
    st.session_state.df = make_blank_df(
        employees=state["employees"], year=state["year"], month=state["month"]
    )

# ---------- Period change reshaping (safe) ----------
if st.session_state.active_period != period:
    st.session_state.active_period = period
    st.session_state.df = ensure_month_columns(st.session_state.df, state["year"], state["month"])
    
# ---------- Editor (keep value object stable) ----------
editor_key = f"editor_{state['year']}_{state['month']}"
col_config = build_column_config(state["year"], state["month"], state["shift_codes"])
column_order = list(st.session_state.df.columns) 

edited_df = st.data_editor(
    st.session_state.df,
    column_config=col_config,
    column_order=column_order,
    width="stretch",
    num_rows="dynamic",
    hide_index=True,
    key=editor_key,
)

# ---------- Persist edits (now coerce types & clean NaNs) ----------
st.session_state.df = coerce_plan_types(edited_df, state["year"], state["month"])

# ---------- Save / Load ----------
st.subheader("💾 Speichern & Laden")
c1, c2, c3 = st.columns([2, 1, 1], vertical_alignment="bottom")
with c1:
    plan_name = st.text_input("Plan-Name (optional)", value="")
with c2:
    if st.button("Plan speichern", type="primary", width="stretch"):
        key = save_plan(
            df=st.session_state.df,
            year=state["year"],
            month=state["month"],
            name=plan_name,
            settings={
                "shift_codes": state["shift_codes"],
                "legend_labels": state["legend_labels"],
                "shift_colors": state["shift_colors"],
                "employees": state["employees"],
            },
        )
        st.success(f"Gespeichert unter: {key}")
with c3:
    plans = list_plans()
    selected = st.selectbox("Gespeicherte Pläne", options=["—"] + plans)
    if st.button("Laden", width="stretch") and selected != "—":
        meta = load_plan_meta(selected)
        if meta.df is not None:
            st.session_state.df = ensure_month_columns(meta.df, state["year"], state["month"])
            st.session_state.df = coerce_plan_types(st.session_state.df, state["year"], state["month"])
            st.toast("Plan geladen.")
        if meta.settings is not None:
            st.session_state.shift_colors = meta.settings.get(
                "shift_colors", st.session_state.get("shift_colors", {})
            )
            st.session_state.loaded_settings = meta.settings
        st.rerun()

# ---------- CSV download ----------
buf = StringIO()
st.session_state.df.to_csv(buf, index=False)
st.download_button(
    "⬇️ CSV herunterladen",
    data=buf.getvalue(),
    file_name=f"dienstplan_{state['year']}_{state['month']:02d}.csv",
    mime="text/csv",
)

st.info("Tipp: Mitarbeitende im Sidebar-Feld pflegen. Format: `Name; Rolle; FK` – Felder nach Bedarf leer lassen.")
