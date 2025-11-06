import streamlit as st
from datetime import date
from .colors import default_shift_colors
from .calendar_utils import month_name
from .data import load_csv, ensure_month_columns

DEFAULT_CODES = ["F", "S", "N", "C", ""]
DEFAULT_LEGEND = {"F": "Frühdienst", "S": "Spätdienst", "N": "Nachtdienst", "C": "Team/Coaching"}

def _parse_employees(multiline: str):
    """Parse lines in format 'Name; Rolle; FK'."""
    emps = []
    for line in multiline.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(";")]
        obj = {"name": parts[0] if parts else ""}
        if len(parts) > 1:
            obj["role"] = parts[1]
        if len(parts) > 2:
            obj["fk"] = parts[2]
        emps.append(obj)
    return emps

def render_sidebar():
    with st.sidebar:
        st.header("Einstellungen")
        today = date.today()
        year = st.number_input("Jahr", min_value=2000, max_value=2100, value=today.year, step=1)
        month = st.number_input("Monat", min_value=1, max_value=12, value=today.month, step=1)

        st.markdown("**Schichtcodes** (kommagetrennt, kurz wie F,S,N,C)")
        # codes_text = st.text_input("", value=",".join(DEFAULT_CODES[:-1]))
        shift_codes = [c.strip() for c in DEFAULT_CODES if c.strip()] or DEFAULT_CODES[:-1]

        st.markdown("**Legende** (Code → Bezeichnung)")
        legend_labels = {}
        for c in shift_codes:
            legend_labels[c] = st.text_input(f"{c}", value=DEFAULT_LEGEND.get(c, ""), key=f"legend_{c}")

        st.markdown("**Farben pro Code**")
        if "shift_colors" not in st.session_state or set(st.session_state["shift_colors"].keys()) != set(shift_codes):
            st.session_state["shift_colors"] = default_shift_colors(shift_codes)
        
        color_map = {}
        color_columns = st.columns(len(shift_codes))
        for i, c in enumerate(shift_codes):
            with color_columns[i]:
                color_map[c] = st.color_picker(f"{c}", value=st.session_state["shift_colors"].get(c, "#ffffff"))
                
        st.session_state["shift_colors"] = color_map

        st.divider()
        st.markdown("**Mitarbeitende** – eine pro Zeile (`Name; Rolle; FK`)")
        # emp_text = st.text_area(
        #     "",
        #     value=(
        #         "Hausotter, Petra; Erzieherin; FK-20\n"
        #         "Betz, Florian; Heilerziehungspfleger/in; FK-25\n"
        #         "Lubrich, Patrick; ; FK-0\n"
        #         "Scholz, Benjamin; Heilerziehungspfleger/in; FK-27"
        #     ),
        #     height=160,
        # )
        emp_text = (
                "Hausotter, Petra; Erzieherin; FK-20"
                "Betz, Florian; Heilerziehungspfleger/in; FK-25"
                "Lubrich, Patrick; ; FK-0"
                "Scholz, Benjamin; Heilerziehungspfleger/in; FK-27"
        )
        employees = _parse_employees(emp_text)

        st.divider()
        uploaded = st.file_uploader("CSV laden (optional)", type=["csv"])
        if uploaded is not None:
            try:
                df_loaded = load_csv(uploaded)
                df_loaded = ensure_month_columns(df_loaded, int(year), int(month))
                st.session_state.df = df_loaded
                st.success("CSV geladen.")
            except Exception as e:
                st.error(f"CSV konnte nicht gelesen werden: {e}")
    
    return {
        "year": int(year),
        "month": int(month),
        "month_name": month_name(int(month)),
        "shift_codes": shift_codes,
        "legend_labels": legend_labels,
        "shift_colors": st.session_state["shift_colors"],
        "employees": employees,
    }
