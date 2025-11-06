import streamlit as st

st.set_page_config(page_title="Shift Scheduler", layout="wide")

st.title("📅 Dienstplan — Home")
st.write(
    "Nutze **Planner** zum Eintragen und **Druckansicht** für den Ausdruck wie im Musterblatt."
)

st.markdown(
    """
    **Hinweise**
    - Jahr/Monat, Schichtcodes, Farben und Mitarbeitende über die Sidebar steuern.
    - Bearbeitungen bleiben in `st.session_state`, solange die App läuft.
    - **CSV herunterladen** im Planner; **Druckansicht** zeigt Wochenend-Schattierung & Zählzeilen.
    """
)

st.info("Links in der Sidebar navigieren: Home · Planner · Druckansicht")