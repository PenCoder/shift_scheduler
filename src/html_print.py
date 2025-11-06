import pandas as pd
from .calendar_utils import weekend_mask, month_days

LEGEND_DEFAULT = {
    "F": "Frühdienst",
    "S": "Spätdienst",
    "N": "Nachtdienst",
    "C": "Team/Coaching",
}

def build_print_html(
    df: pd.DataFrame,
    shift_colors: dict,
    title: str,
    year: int,
    month: int,
    legend_labels=None,
    layout_opts: dict | None = None,
):
    """
    Layout options (rows-based):
      - rows_per_employee : int  -> total table rows per employee section (default 4)
                                   Row 1: Name (with codes), Row 2: Role/FK, Rows 3..N: blank
      - target_rows       : int  -> total rows to render for page fill (rounded up to multiple of rows_per_employee)
      - name_col_px       : int  -> name column width (px)
      - font_px           : int  -> base font size (px)
      - cell_pad_px       : int  -> cell padding (px)
    """
    legend_labels = legend_labels or LEGEND_DEFAULT
    layout_opts = layout_opts or {}

    rows_per_employee = max(3, int(layout_opts.get("rows_per_employee", 4)))  # at least 3 (name+role+blank)
    name_col_px = int(layout_opts.get("name_col_px", 260))
    font_px = int(layout_opts.get("font_px", 13))
    cell_pad_px = int(layout_opts.get("cell_pad_px", 6))

    days = month_days(year, month)
    weekend = weekend_mask(year, month)

    # Build employee sections
    sections = []
    for _, r in df.iterrows():
        sections.append({
            "employee": "" if pd.isna(r.get("Employee")) else str(r.get("Employee")).strip(),
            "role": "" if pd.isna(r.get("Role")) else str(r.get("Role")).strip(),
            "fk": "" if pd.isna(r.get("FK")) else str(r.get("FK")).strip(),
            "values": [
                "" if pd.isna(r.get(f"{year}-{month:02d}-{d:02d}")) else str(r.get(f"{year}-{month:02d}-{d:02d}")).strip()
                for d in days
            ],
        })

    # Page fill: pad with empty sections so total rows hit target_rows (multiple of rows_per_employee)
    existing_rows = len(sections) * rows_per_employee
    target_rows = int(layout_opts.get("target_rows", max(existing_rows, 48)))
    if target_rows % rows_per_employee != 0:
        target_rows += rows_per_employee - (target_rows % rows_per_employee)
    needed_sections = max(0, (target_rows // rows_per_employee) - len(sections))
    for _ in range(needed_sections):
        sections.append({"employee": "", "role": "", "fk": "", "values": ["" for _ in days]})

    css = f"""
        <style>
        @page {{ size: landscape; margin: 10mm; }}

        @media print {{
            .no-print {{ display: none !important; }}   /* hide screen-only elements */
            .only-print {{ display: flex !important; }} /* show print-only header */
            body {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
        }}
        @media screen {{ .only-print {{ display: none; }} }}

        body {{ font-family: Arial, sans-serif; }}

        /* Header styles */
        .print-header {{ display:flex; justify-content: space-between; align-items:center; gap:12px; margin: 0 0 6px 0; }}
        .print-title  {{ font-size: 18px; font-weight: 700; letter-spacing: .3px; }}

        table {{ border-collapse: collapse; width: 100%; table-layout: fixed; }}

        th, td {{
            border: 1px solid #555;
            padding: {cell_pad_px}px {cell_pad_px}px;
            font-size: {font_px}px;
            text-align: center;
            vertical-align: middle;
            white-space: nowrap;
            overflow: hidden;
        }}

        th.name, td.name {{
            position: sticky; left: 0; background: #fff; z-index: 2;
            width: {name_col_px}px; min-width: {name_col_px}px; max-width: {name_col_px}px;
            text-align: left;
        }}
        td.name-sub {{ white-space: normal; font-size: {max(10, font_px-2)}px; color: #555; }}

        th.we {{ background:#e9ecef; }}
        td.we {{ background:#f3f3f3; }}

        tr.section-start td, tr.section-start th {{ border-top-width: 3px; }}

        .legend {{ display:flex; gap:12px; flex-wrap:wrap; margin: 8px 0 10px 0; }}
        .legend-item {{ display:flex; align-items:center; gap:6px; font-size:{max(10, font_px-2)}px; }}
        .dot {{ width:14px; height:14px; border-radius:3px; border:1px solid #555; display:inline-block; }}
    </style>
    """

    # Legend
    legend_html = "".join(
        f'<span class="legend-item"><span class="dot" style="background:{shift_colors.get(code, "#fff")}"></span>{code} – {legend_labels.get(code, "")}</span>'
        for code in legend_labels.keys()
    )

    # Headers
    weekday_row = ["<th class='name'>Name</th>"]
    date_row = ["<th class='name'>Rolle / FK</th>"]
    import calendar
    wk_de = ["Mo","Di","Mi","Do","Fr","Sa","So"]
    for i, d in enumerate(days):
        we_cls = " we" if weekend[i] else ""
        weekday_row.append(f"<th class='{we_cls}'>{wk_de[calendar.weekday(year, month, d)]}</th>")
        date_row.append(f"<th class='{we_cls}'>{d:02d}</th>")

    # Body: for each section, render exactly rows_per_employee rows
    body_html = []
    extra_blank_count = max(0, rows_per_employee - 2)  # rows after Role/FK
    for sec in sections:
        # Row 1: Name + day codes  (section-start = bold top border)
        tds_top = [f"<td class='name'><strong>{sec['employee']}</strong></td>"]
        for i, val in enumerate(sec["values"]):
            bg = shift_colors.get(val, "#ffffff") if val else ("#f3f3f3" if weekend[i] else "#ffffff")
            tds_top.append(f"<td class='{'we' if weekend[i] else ''}' style='background:{bg}'>{val}</td>")
        body_html.append("<tr class='section-start'>" + "".join(tds_top) + "</tr>")

        # Row 2: Role / FK
        role_fk = sec["role"] + (f" · FK: {sec['fk']}" if sec["fk"] else "")
        tds_role = [f"<td class='name name-sub'>{role_fk}</td>"] + [
            f"<td class='{'we' if weekend[i] else ''}'></td>" for i in range(len(days))
        ]
        body_html.append("<tr>" + "".join(tds_role) + "</tr>")

        # Rows 3..N: blank rows (keep weekend shading)
        for _ in range(extra_blank_count):
            blanks = ["<td class='name'></td>"] + [f"<td class='{'we' if weekend[i] else ''}'></td>" for i in range(len(days))]
            body_html.append("<tr>" + "".join(blanks) + "</tr>")

    header_html = f"""
        <!-- Screen header: title + print button -->
        <div class='print-header no-print'>
            <div class='print-title'>{title}</div>
            <button onclick='window.print()'>Drucken</button>
        </div>

       
    """

    html = f"""
    {css}
    <div>
      {header_html}
      <div class='legend'>{legend_html}</div>
      <div style='overflow:auto; max-height:80vh; border:1px solid #ddd;'>
        <table>
          <thead>
            <tr>{''.join(weekday_row)}</tr>
            <tr>{''.join(date_row)}</tr>
          </thead>
          <tbody>
            {''.join(body_html)}
          </tbody>
        </table>
      </div>
    </div>
    """
    return html
