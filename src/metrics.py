from .calendar_utils import month_days

def daily_counts(df, year: int, month: int, codes):
    """Return dict code->list[int] of counts per day for given short codes."""
    days = month_days(year, month)
    result = {c: [0]*len(days) for c in codes if c}
    for i, d in enumerate(days):
        col = f"{year}-{month:02d}-{d:02d}"
        if col not in df.columns:
            continue
        vals = df[col].astype(str).str.strip()
        for c in result.keys():
            result[c][i] = int((vals == c).sum())
    return result
