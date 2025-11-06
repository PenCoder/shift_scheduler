import calendar

def month_days(year: int, month: int):
    _, num_days = calendar.monthrange(year, month)
    return list(range(1, num_days + 1))

def weekday_abbr(year: int, month: int, day: int) -> str:
    import calendar as cal
    return cal.day_abbr[cal.weekday(year, month, day)]

def month_name(month: int) -> str:
    import calendar as cal
    return cal.month_name[month]

def weekend_mask(year: int, month: int):
    days = month_days(year, month)
    mask = []
    for d in days:
        w = calendar.weekday(year, month, d)  # 0=Mon .. 6=Sun
        mask.append(w >= 5)
    return mask
