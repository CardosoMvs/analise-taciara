"""
Analisa a série 1985–2025 dos 1.500 pontos aleatórios e procura
comportamentos estranhos entre Col3, C4a e C4b.

Entrada:
  pontos_aleatorios_1500_series.csv  (exportado pelo script GEE)

Saídas:
  pontos_aleatorios_anomalias.csv
  anomalias_top12.png
"""
import os
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sys
CSV = sys.argv[1] if len(sys.argv) > 1 else "pontos_aleatorios_1500_series.csv"
TAG = sys.argv[2] if len(sys.argv) > 2 else ""
SUF = ("_" + TAG) if TAG else ""
if not os.path.exists(CSV):
    raise SystemExit(
        "Arquivo não encontrado: " + CSV + "\n"
        "Rode o script_aleatorios_1500.js no Code Editor, exporte o CSV e coloque nesta pasta."
    )

INK = "#191919"; INK2 = "#666666"; GRID = "#e7e7e7"; SURFACE = "#ffffff"
COLORS = {"Col3": "#257de0", "C4a": "#f47230", "C4b": "#00b894"}

df = pd.read_csv(CSV, encoding="utf-8-sig")
df.columns = [c.strip() for c in df.columns]
if "pid" not in df.columns:
    df["pid"] = ["R%04d" % (i + 1) for i in range(len(df))]

col3_cols = sorted([c for c in df.columns if re.fullmatch(r"Col3_\d{4}", c)])
c4a_cols = sorted([c for c in df.columns if re.fullmatch(r"C4a_\d{4}", c)])
c4b_cols = sorted([c for c in df.columns if re.fullmatch(r"C4b_\d{4}", c)])
lulc_cols = sorted([c for c in df.columns if re.fullmatch(r"LULC_\d{4}", c)])
years = sorted(int(c.split("_")[1]) for c in col3_cols)
years_c4 = sorted(int(c.split("_")[1]) for c in c4a_cols)

extra_cols = [c for c in [
    "sand_000_030cm", "silt_000_030cm", "clay_000_030cm",
    "textural_group_000_030cm", "textural_class_000_030cm",
    "textural_subgroup_000_030cm",
    "elevation", "slope", "Blacksoil_Prob_Corrigida",
    "Amazonia", "Cerrado", "Mata_Atlantica", "LULC_2024",
] if c in df.columns]


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


rows = []
for _, r in df.iterrows():
    divs = []
    n_zero = n_missing = 0
    max_div = 0.0
    div_year = div_hi = div_lo = None
    nomes = ["Col3", "C4a", "C4b"]
    for y in years:
        vals = [num(r.get(f"Col3_{y}")), num(r.get(f"C4a_{y}")), num(r.get(f"C4b_{y}"))]
        if any(np.isnan(v) for v in vals):
            n_missing += 1
        else:
            if any(v == 0 for v in vals):
                n_zero += 1
            if all(v > 0 for v in vals):
                dd = max(vals) - min(vals)
                divs.append(dd)
                if dd > max_div:
                    max_div = dd
                    div_year = y
                    div_hi = nomes[int(np.argmax(vals))]
                    div_lo = nomes[int(np.argmin(vals))]

    max_jump = 0.0
    jump_year = None
    jump_col = None
    for pref in ("Col3", "C4a", "C4b"):
        ys = years if pref == "Col3" else years_c4
        s = [num(r.get(f"{pref}_{y}")) for y in ys]
        for i in range(1, len(s)):
            if not np.isnan(s[i]) and not np.isnan(s[i - 1]):
                d = abs(s[i] - s[i - 1])
                if d > max_jump:
                    max_jump = d
                    jump_year = ys[i]
                    jump_col = pref

    lulc = [num(r.get(f"LULC_{y}")) for y in years]
    lulc_changes = sum(
        1 for i in range(1, len(lulc))
        if not np.isnan(lulc[i]) and not np.isnan(lulc[i - 1]) and lulc[i] != lulc[i - 1]
    )
    n_mask = sum(1 for v in lulc if v in (23, 24, 30))
    n_urban = sum(1 for v in lulc if v == 24)
    lulc_div = r.get(f"LULC_{int(div_year)}") if div_year else None
    lulc_jump = r.get(f"LULC_{int(jump_year)}") if jump_year else None

    # correlação mínima entre as coleções ao longo do tempo
    min_corr = np.nan
    for a, b in (("Col3", "C4a"), ("Col3", "C4b"), ("C4a", "C4b")):
        pa = [num(r.get(f"{a}_{y}")) for y in years]
        pb = [num(r.get(f"{b}_{y}")) for y in years]
        ok = [(x, z) for x, z in zip(pa, pb) if not np.isnan(x) and not np.isnan(z)]
        if len(ok) >= 3:
            c = np.corrcoef([x for x, _ in ok], [z for _, z in ok])[0, 1]
            if np.isnan(min_corr) or c < min_corr:
                min_corr = c

    max_div = max_div if divs else np.nan
    n_div20 = sum(d >= 20 for d in divs)
    n_div30 = sum(d >= 30 for d in divs)

    flags = []
    if n_div30 > 0:
        flags.append("divergência")
    if max_jump >= 20:
        flags.append("salto")
    if n_zero > 0:
        flags.append("zero")
    if n_mask > 0:
        flags.append("uso mascarado")
    if not np.isnan(min_corr) and min_corr < -0.3:
        flags.append("tendência oposta")

    score = 0.0
    if not np.isnan(max_div):
        score += max_div / 30.0
    score += max_jump / 20.0
    score += 1.0 if n_zero > 0 else 0.0
    score += 1.0 if n_mask > 0 else 0.0
    score += 1.0 if (not np.isnan(min_corr) and min_corr < -0.3) else 0.0

    rec = {
        "pid": r["pid"], "lon": r.get("lon"), "lat": r.get("lat"),
        "score": round(score, 2),
        "max_div": round(max_div, 2) if not np.isnan(max_div) else np.nan,
        "div_year": div_year, "div_hi": div_hi, "div_lo": div_lo,
        "n_div20": n_div20, "n_div30": n_div30,
        "max_jump": round(max_jump, 2), "jump_year": jump_year,
        "jump_col": jump_col,
        "n_zero": n_zero, "n_missing": n_missing,
        "n_mask": n_mask, "n_urban": n_urban, "lulc_changes": lulc_changes,
        "LULC_div_year": lulc_div, "LULC_jump_year": lulc_jump,
        "min_corr": round(min_corr, 2) if not np.isnan(min_corr) else np.nan,
        "flags": "; ".join(flags),
    }
    for c in extra_cols:
        rec[c] = r.get(c)
    rows.append(rec)

out = pd.DataFrame(rows).sort_values("score", ascending=False)
out.to_csv(f"pontos_aleatorios_anomalias{SUF}.csv", index=False, encoding="utf-8-sig")

suspeitos = out[out["flags"].str.contains(
    "divergência|salto|zero|uso mascarado", regex=True, na=False)].copy()
suspeitos.to_csv(f"pontos_aleatorios_suspeitos{SUF}.csv", index=False, encoding="utf-8-sig")
zerados = out[out["n_zero"] > 0].copy()
zerados.to_csv(f"pontos_zerados{SUF}.csv", index=False, encoding="utf-8-sig")

print("pontos analisados:", len(out))
print("suspeitos (divergência/salto/zero/uso):", len(suspeitos))
print("desses, com zero em alguma coleção:", len(zerados), "(fora do gráfico)")
for f in ["divergência", "salto", "zero", "uso mascarado", "tendência oposta"]:
    print(f"  {f}: {out['flags'].str.contains(f, regex=False).sum()}")
print("\nTop 20:")
cols = ["pid", "lon", "lat", "score", "max_div", "max_jump",
        "n_zero", "n_mask", "min_corr"]
for c in ["sand_000_030cm", "clay_000_030cm", "textural_group_000_030cm"]:
    if c in out.columns:
        cols.append(c)
cols.append("flags")
print(out.head(20)[cols].to_string(index=False))

if "textural_group_000_030cm" in out.columns:
    print("\nPor grupo textural:")
    print(out.groupby("textural_group_000_030cm").agg(
        n=("pid", "size"), score=("score", "mean"), max_div=("max_div", "mean")
    ).round(2).to_string())

# gráfico dos 12 mais suspeitos
top = out[out["n_zero"] == 0].head(12)
idx = df.set_index("pid")
fig, axes = plt.subplots(3, 4, figsize=(15, 9), sharex=True)
for ax, (_, row) in zip(axes.flat, top.iterrows()):
    pid = row["pid"]
    rr = idx.loc[pid]
    ys3 = [y for y in years]
    for pref, col in (("Col3", COLORS["Col3"]), ("C4a", COLORS["C4a"]), ("C4b", COLORS["C4b"])):
        ys = ys3 if pref == "Col3" else years_c4
        vals = [num(rr.get(f"{pref}_{y}")) for y in ys]
        ax.plot(ys, vals, lw=1.5, color=col, label=pref)
    ax.set_title(f"{pid} · score {row['score']:.1f}", fontsize=8.5, loc="left")
    ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.tick_params(labelsize=6.5)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.text(0.03, 0.95, row["flags"], transform=ax.transAxes, va="top",
            fontsize=6.2, color=INK2)
    if ax is axes[0, 0]:
        ax.legend(fontsize=7, frameon=False, loc="lower right")
fig.suptitle("Pontos com maior anomalia entre Col3, C4a e C4b (1985–2025)",
             fontsize=13, fontweight="bold", x=0.02, ha="left", y=0.995)
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(f"anomalias_top12{SUF}.png", dpi=190, bbox_inches="tight")
plt.close(fig)
print("\nGerados: pontos_aleatorios_anomalias.csv e anomalias_top12.png")
