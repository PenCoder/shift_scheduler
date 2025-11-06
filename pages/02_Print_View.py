import streamlit as st
from src.ui import render_sidebar
from src.html_print import build_print_html
from src.data import make_blank_df

st.set_page_config(page_title="Dienstplan — Druckansicht", layout="wide")

state = render_sidebar()

st.title("🖨️ Druckansicht")
st.caption("Jede Mitarbeiter:in ist ein Abschnitt mit **4 Zeilen** (Name, Rolle/FK, +2 Leerzeilen).")

# Get DF (fallback)
df = st.session_state.get("df")
if df is None:
    df = make_blank_df(state["employees"], state["year"], state["month"])

df = df.fillna("")

LAYOUT = {
    "rows_per_employee": 4,  # still 4 rows per person
    "target_rows": 32,       # 8 sections × 4 rows each = 32 total printed rows
    "name_col_px": 260,
    "font_px": 13,
    "cell_pad_px": 6,
}

subtitle = f"{state['month_name']} {state['year']}"
html = build_print_html(
    df=df,
    shift_colors=state["shift_colors"],
    title=f"DIENSTPLAN – {subtitle}",
    year=state["year"],
    month=state["month"],
    legend_labels=state["legend_labels"],
    layout_opts=LAYOUT,
)
st.components.v1.html(html, height=760, scrolling=True)
