def default_shift_colors(shifts):
    base = {
        "F": "#a5d6a7",   # Frühdienst
        "S": "#90caf9",   # Spätdienst
        "N": "#ce93d8",   # Nachtdienst
        "C": "#ffcc80",   # Team/Coaching (Beispiel)
        "": "#ffffff",
    }
    palette = [
        "#80cbc4", "#f48fb1", "#b39ddb", "#c5e1a5",
        "#ffe082", "#bcaaa4", "#80deea", "#ffab91",
    ]
    out, i = {}, 0
    for s in shifts:
        out[s] = base.get(s, palette[i % len(palette)])
        if s not in base:
            i += 1
    return out
