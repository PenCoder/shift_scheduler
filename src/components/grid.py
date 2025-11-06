import streamlit as st
from ..calendar_utils import month_days, weekday_abbr

def build_column_config(year: int, month: int, codes: list):
    cfg = {
        "Employee": st.column_config.TextColumn("Name", required=True, width=180),
        "Role": st.column_config.TextColumn("Rolle", width=140),
        "FK": st.column_config.TextColumn("FK", width=80),
    }
    for d in month_days(year, month):
        label = f"{d} ({weekday_abbr(year, month, d)})"
        col = f"{year}-{month:02d}-{d:02d}"
        cfg[col] = st.column_config.SelectboxColumn(label=label, options=[""] + codes, required=False, width=70)
    return cfg

def render_editor(df, col_config):
    return st.data_editor(
        df,
        column_config=col_config,
        # use_container_width=True,
        width="stretch",
        num_rows="dynamic",
        hide_index=True,
        key="editor",
    )
