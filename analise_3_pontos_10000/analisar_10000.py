"""
Anomalias dos 10.000 pontos usando as coleções disponíveis.
Por padrão compara Col3 e C4b; inclui C4a se existir.

Saída:
  anomalias_10000.csv
"""
import numpy as np
import pandas as pd

CSV = "data/pontos_aleatorios_10000_series.csv"
OUT = "data/anomalias_10000.csv"
YEARS = list(range(1985, 2026))
YCOL = [y for y in range(1985, 2025)]

d = pd.read_csv(CSV, encoding="utf-8-sig")

COLS = [c for c in ["Col3", "C4a", "C4b"] if any(f"{c}_{y}" in d.columns for y in YEARS)]
print("coleções para anomalia:", COLS)
LULC_PREF = "LULC101" if "LULC101_2024" in d.columns else (
    "LULC9" if "LULC9_2023" in d.columns else "LULC71")


def num(x):
    try:
        v = float(x)
        return np.nan if np.isnan(v) else v
    except Exception:
        return np.nan


rows = []
for _, r in d.iterrows():
    divs = []
    n_zero = n_missing = 0
    max_div = 0.0
    div_year = div_hi = div_lo = None
    for y in YCOL:
        vals = [num(r.get(f"{c}_{y}")) for c in COLS]
        if any(np.isnan(v) for v in vals):
            n_missing += 1
            continue
        if any(v == 0 for v in vals):
            n_zero += 1
            continue
        dd = max(vals) - min(vals)
        divs.append(dd)
        if dd > max_div:
            max_div = dd
            div_year = y
            div_hi = COLS[int(np.argmax(vals))]
            div_lo = COLS[int(np.argmin(vals))]

    max_jump = 0.0
    jump_year = jump_col = None
    for c in COLS:
        s = [num(r.get(f"{c}_{y}")) for y in YEARS]
        for i in range(1, len(s)):
            if not np.isnan(s[i]) and not np.isnan(s[i - 1]):
                dj = abs(s[i] - s[i - 1])
                if dj > max_jump:
                    max_jump, jump_year, jump_col = dj, YEARS[i], c

    lulc = [num(r.get(f"{LULC_PREF}_{y}")) for y in YEARS]
    n_mask = sum(1 for v in lulc if v in (23, 24, 30))
    lulc_div = r.get(f"{LULC_PREF}_{int(div_year)}") if div_year else None
    lulc_jump = r.get(f"{LULC_PREF}_{int(jump_year)}") if jump_year else None

    flags = []
    n_div30 = sum(x >= 30 for x in divs)
    n_div20 = sum(x >= 20 for x in divs)
    if n_div30 > 0:
        flags.append("divergência")
    if max_jump >= 20:
        flags.append("salto")
    if n_zero > 0:
        flags.append("zero")
    if n_mask > 0:
        flags.append("uso mascarado")

    score = 0.0
    if divs:
        score += max_div / 30.0
    score += max_jump / 20.0
    if n_zero > 0:
        score += 1.0
    if n_mask > 0:
        score += 1.0

    rows.append({
        "pid": r["pid"],
        "score": round(score, 2),
        "max_div": round(max_div, 2) if divs else np.nan,
        "div_year": div_year, "div_hi": div_hi, "div_lo": div_lo,
        "n_div20": n_div20, "n_div30": n_div30,
        "max_jump": round(max_jump, 2), "jump_year": jump_year,
        "jump_col": jump_col,
        "n_zero": n_zero, "n_missing": n_missing, "n_mask": n_mask,
        "LULC_div_year": lulc_div, "LULC_jump_year": lulc_jump,
        "LULC_2024": r.get(f"{LULC_PREF}_2024"),
        "LULC_anom": lulc_div if lulc_div is not None else lulc_jump,
        "flags": "; ".join(flags),
    })

out = pd.DataFrame(rows).sort_values("score", ascending=False)
out.to_csv(OUT, index=False, encoding="utf-8-sig")
print(out["flags"].value_counts().to_string())
print("gerado:", OUT, "| pontos:", len(out))
