"""
Seleciona 20 pontos em quatro recortes (A+B, sem zerados):
  - top 20 suspeitos (maior score)
  - top 20 divergências (maior max_div)
  - top 20 saltos (maior max_jump)
  - 20 pontos em LULC 11 (maior score)

Saídas:
  anomalias_3000_enriquecido.csv
  top20_suspeitos.csv
  top20_divergencias.csv
  top20_saltos.csv
  top20_lulc11.csv
  top20_resumo.csv
  top20_suspeitos_3000.png / top20_suspeitos_2_3000.png
  top20_suspeitos_2.csv, top20_divergencias_2.csv,
  top20_saltos_2.csv, top20_lulc11_2.csv
  lulc11_taxa_AB.png
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lulc_faixas import faixas_lulc, legenda_lulc

INK = "#191919"; INK2 = "#666666"; GRID = "#e7e7e7"; SURFACE = "#ffffff"
COLORS = {"Col3": "#257de0", "C4a": "#f47230", "C4b": "#00b894"}
BLUE = COLORS["Col3"]; ORANGE = COLORS["C4a"]

an = pd.read_csv("pontos_aleatorios_anomalias_3000.csv", encoding="utf-8-sig")
ser = pd.read_csv("pontos_aleatorios_3000_series.csv", encoding="utf-8-sig")
pts = pd.read_csv("pontos_aleatorios_3000.csv", encoding="utf-8-sig")

bios = ["Amazonia", "Caatinga", "Cerrado", "Mata_Atlantica", "Pampa", "Pantanal"]
covs = ["elevation", "slope", "sand_000_030cm", "silt_000_030cm",
        "clay_000_030cm", "Distance_to_water", "Distance_to_wetlands"]

# UF por ponto
mun = gpd.read_file("../comum/BR_Municipios_2025/BR_Municipios_2025.shp")
ufs = mun.dissolve(by="SIGLA_UF", as_index=False)[["SIGLA_UF", "geometry"]]
g = gpd.GeoDataFrame(pts, geometry=[Point(x, y) for x, y in zip(pts.lon, pts.lat)],
                     crs="EPSG:4674")
j = gpd.sjoin(g, ufs, how="left", predicate="intersects")
uf = j[["pid", "SIGLA_UF"]].rename(columns={"SIGLA_UF": "uf"})
uf = uf.drop_duplicates("pid")

d = an.merge(pts[["pid", "origem"]], on="pid", how="left").merge(uf, on="pid", how="left")
d = d.merge(ser[["pid"] + bios + covs], on="pid", how="left", suffixes=("", "_ser"))
d["bioma"] = d[bios].idxmax(axis=1).map({
    "Amazonia": "Amazônia", "Caatinga": "Caatinga", "Cerrado": "Cerrado",
    "Mata_Atlantica": "Mata Atlântica", "Pampa": "Pampa", "Pantanal": "Pantanal"
})
d["LULC_anom"] = d["LULC_div_year"].fillna(d["LULC_jump_year"])
d["dist_agua_km"] = d["Distance_to_water"] / 1000
d["dist_umida_km"] = d["Distance_to_wetlands"] / 1000
lulc_cols = [c for c in ser.columns
             if c.startswith("LULC_") and c.split("_")[1].isdigit()]
pct11 = ser.set_index("pid")[lulc_cols].apply(
    lambda r: (r.dropna() == 11).mean(), axis=1)
d["pct_lulc11"] = d["pid"].map(pct11)
d.to_csv("anomalias_3000_enriquecido.csv", index=False, encoding="utf-8-sig")

base = d[d["n_zero"] == 0].copy()
sus_rank = base.sort_values("score", ascending=False).reset_index(drop=True)
top_sus = sus_rank.head(20).copy()
top_sus2 = sus_rank.iloc[20:40].copy()
div_rank = base.sort_values("max_div", ascending=False).reset_index(drop=True)
jump_rank = base.sort_values("max_jump", ascending=False).reset_index(drop=True)
l11_rank = base[base["LULC_div_year"] == 11].sort_values(
    "score", ascending=False).reset_index(drop=True)
top_div = div_rank.head(20).copy()
top_div2 = div_rank.iloc[20:40].copy()
top_jump = jump_rank.head(20).copy()
top_jump2 = jump_rank.iloc[20:40].copy()
top_l11 = l11_rank.head(20).copy()
top_l11_2 = l11_rank.iloc[20:40].copy()

for df, name in [(top_sus, "top20_suspeitos.csv"),
                 (top_div, "top20_divergencias.csv"),
                 (top_jump, "top20_saltos.csv"),
                 (top_l11, "top20_lulc11.csv")]:
    df.insert(0, "rank", range(1, len(df) + 1))
    df.to_csv(name, index=False, encoding="utf-8-sig")

for df, name in [(top_sus2, "top20_suspeitos_2.csv"),
                 (top_div2, "top20_divergencias_2.csv"),
                 (top_jump2, "top20_saltos_2.csv"),
                 (top_l11_2, "top20_lulc11_2.csv")]:
    df.insert(0, "rank", range(21, 41))
    df.to_csv(name, index=False, encoding="utf-8-sig")

# 20 de cada recorte em que LULC 11 NÃO é a classe predominante (<50% dos anos)
base_nao11 = d[(d["n_zero"] == 0) & (d["pct_lulc11"] < 0.5)].copy()
top_sus_nao = base_nao11.sort_values("score", ascending=False).head(20).copy()
top_div_nao = base_nao11.sort_values("max_div", ascending=False).head(20).copy()
top_jump_nao = base_nao11.sort_values("max_jump", ascending=False).head(20).copy()
l11_pontual = base_nao11[
    (base_nao11["LULC_div_year"] == 11) |
    (base_nao11["LULC_jump_year"] == 11)]
top_l11_nao = l11_pontual.sort_values("score", ascending=False).head(20).copy()

for df, name in [(top_sus_nao, "top20_suspeitos_nao11.csv"),
                 (top_div_nao, "top20_divergencias_nao11.csv"),
                 (top_jump_nao, "top20_saltos_nao11.csv"),
                 (top_l11_nao, "top20_lulc11_nao11.csv")]:
    df.insert(0, "rank", range(1, len(df) + 1))
    df.to_csv(name, index=False, encoding="utf-8-sig")

# resumo dos conjuntos e sobreposição
sets = {"suspeitos": set(top_sus.pid), "divergências": set(top_div.pid),
        "saltos": set(top_jump.pid), "LULC 11": set(top_l11.pid)}
rows = []
for nome, s in sets.items():
    sub = d[d.pid.isin(s)]
    rows.append({
        "conjunto": nome, "n": len(s),
        "A": int((sub.origem == "A").sum()), "B": int((sub.origem == "B").sum()),
        "score_medio": sub.score.mean(), "div_media": sub.max_div.mean(),
        "salto_medio": sub.max_jump.mean(), "elev_media": sub.elevation.mean(),
        "dist_umida_media_km": sub.dist_umida_km.mean(),
        "sand_media": sub.sand_000_030cm.mean(), "silt_media": sub.silt_000_030cm.mean(),
        "clay_media": sub.clay_000_030cm.mean(),
    })
resumo = pd.DataFrame(rows)
resumo.to_csv("top20_resumo.csv", index=False, encoding="utf-8-sig")

# quantos aparecem em 1..4 conjuntos
from collections import Counter
cnt = Counter()
for p in set().union(*sets.values()):
    cnt[sum(p in s for s in sets.values())] += 1
print("Sobreposição (nº de conjuntos):", dict(sorted(cnt.items())))
print(resumo.round(2).to_string(index=False))

# figuras dos suspeitos (4x5): ranks 1–20 e 21–40
dser = ser.set_index("pid")


def plot_suspeitos(sub, out, title):
    fig, axes = plt.subplots(4, 5, figsize=(18.0, 9.4), sharex=True, sharey=True)
    usados = set()
    for ax, (_, r) in zip(axes.flat, sub.iterrows()):
        rr = dser.loc[r.pid]
        usados |= faixas_lulc(ax, rr)
        for p in ["Col3", "C4a", "C4b"]:
            ys = range(1985, 2025) if p == "Col3" else range(1985, 2026)
            vals = [pd.to_numeric(rr.get(f"{p}_{y}"), errors="coerce") for y in ys]
            ax.plot(list(ys), vals, lw=1.2, color=COLORS[p], label=p)
        ax.set_ylim(0, 250); ax.set_yticks([0, 50, 100, 150, 200])
        ax.set_xlim(1985, 2025); ax.set_xticks([1985, 2005, 2025])
        ax.set_title(f"{r.pid} · {r.uf} · {r.score:.1f}", fontsize=7.5, loc="left")
        ax.grid(color=GRID, lw=0.5); ax.set_axisbelow(True)
        ax.tick_params(labelsize=5.8)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        ax.text(0.02, 0.97, str(r["flags"]), transform=ax.transAxes, va="top",
                fontsize=4.8, color=INK2)
        if ax is axes[0, 0]:
            ax.legend(fontsize=6, frameon=False, loc="lower right")
    fig.suptitle(title, fontsize=12, fontweight="bold", x=0.01, ha="left", y=0.995)
    legenda_lulc(fig, usados)
    fig.tight_layout(rect=[0, 0.15, 1, 0.96])
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)


plot_suspeitos(top_sus, "top20_suspeitos_3000.png",
               "Top 20 suspeitos entre os 3.000 pontos (sem zerados) · 1985–2025")
plot_suspeitos(top_sus2, "top20_suspeitos_2_3000.png",
               "Suspeitos 21–40 entre os 3.000 pontos (sem zerados) · 1985–2025")

# LULC 11: taxa de suspeitos A/B
fig, ax = plt.subplots(figsize=(5.2, 3.6))
l11 = d[d["LULC_div_year"] == 11].copy()
l11["sus"] = l11["flags"].fillna("").str.contains(
    "divergência|salto|zero|uso mascarado", regex=True)
vals = []
for orig in ["A", "B"]:
    sub = l11[l11.origem == orig]
    vals.append(100 * sub.sus.mean() if len(sub) else 0)
ax.bar(["A (1.500)", "B (1.500)"], vals, color=[BLUE, ORANGE], width=0.55)
for i, v in enumerate(vals):
    ax.text(i, v + 2, f"{v:.1f}%", ha="center", fontsize=9, color=INK)
ax.set_ylim(0, 100); ax.set_ylabel("% de suspeitos em LULC 11", fontsize=8.5)
ax.set_title("LULC 11: taxa de suspeitos", fontsize=10, fontweight="bold", loc="left")
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
fig.tight_layout()
fig.savefig("lulc11_taxa_AB.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print("gerados: top20_*.csv, top20_resumo.csv, top20_suspeitos_3000.png, "
      "top20_suspeitos_2_3000.png, lulc11_taxa_AB.png")
