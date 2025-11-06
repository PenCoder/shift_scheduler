import pandas as pd
from .calendar_utils import month_days

DATE_FMT = "{y}-{m:02d}-{d:02d}"

def coerce_plan_types(df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
    """
    Ensure Employee/Role/FK and all day columns are string dtype (object/string),
    and replace missing with empty strings to avoid 'nan' and dtype coercion errors.
    """
    cols = ["Employee", "Role", "FK"] + [
        DATE_FMT.format(y=year, m=month, d=d) for d in month_days(year, month)
    ]
    for c in cols:
        if c not in df.columns:
            df[c] = ""
        # enforce string-like dtype and clean NaNs
        df[c] = df[c].astype("string").fillna("").astype(str)
    # keep column order
    df = df[[c for c in cols if c in df.columns]]
    return df

def make_blank_df(employees, year, month, default_value=""):
    days = month_days(year, month)
    cols = ["Employee", "Role", "FK"] + [DATE_FMT.format(y=year, m=month, d=d) for d in days]
    data = []
    for emp in employees:
        row = {c: default_value for c in cols}
        row["Employee"] = emp.get("name", "") if isinstance(emp, dict) else str(emp)
        if isinstance(emp, dict):
            row["Role"] = emp.get("role", "")
            row["FK"] = emp.get("fk", "")
        data.append(row)
    return pd.DataFrame(data, columns=cols)

def ensure_month_columns(df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
    days = month_days(year, month)
    needed = ["Employee", "Role", "FK"] + [DATE_FMT.format(y=year, m=month, d=d) for d in days]
    for c in needed:
        if c not in df.columns:
            df[c] = ""
    return coerce_plan_types(df, year, month)

def load_csv(file) -> pd.DataFrame:
    df = pd.read_csv(file, dtype=str, keep_default_na=True)
    return df
