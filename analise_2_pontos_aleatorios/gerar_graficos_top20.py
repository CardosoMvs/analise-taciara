"""
Gera os gráficos de séries dos 20 pontos de cada recorte:
  top20_divergencias_3000.png
  top20_saltos_3000.png
  top20_lulc11_3000.png

Marcações:
  - linha vertical no ano da anomalia
  - no LULC 11, faixas azuis nos anos em que o uso é 11
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lulc_faixas import faixas_lulc, legenda_lulc

COLORS = {"Col3": "#257de0", "C4a": "#f47230", "C4b": "#00b894"}
GRID = "#e7e7e7"
INK2 = "#666666"
SURFACE = "#ffffff"

d = pd.read_csv("pontos_aleatorios_3000_series.csv", encoding="utf-8-sig").set_index("pid")
lulc_cols = {y: f"LULC_{y}" for y in range(1985, 2026)}


def runs(years):
    out = []
    start = prev = years[0]
    for y in years[1:]:
        if y == prev + 1:
            prev = y
        else:
            out.append((start, prev))
            start = prev = y
    out.append((start, prev))
    return out


def plot(csv, out, kind, title):
    top = pd.read_csv(csv, encoding="utf-8-sig")
    fig, axes = plt.subplots(4, 5, figsize=(18.5, 9.6), sharex=True, sharey=True)
    usados = set()
    for ax, (_, r) in zip(axes.flat, top.iterrows()):
        rr = d.loc[r.pid]
        usados |= faixas_lulc(ax, rr)
        for p in ["Col3", "C4a", "C4b"]:
            ys = range(1985, 2025) if p == "Col3" else range(1985, 2026)
            vals = [pd.to_numeric(rr.get(f"{p}_{y}"), errors="coerce") for y in ys]
            ax.plot(list(ys), vals, lw=1.2, color=COLORS[p], label=p)
        year = r["div_year"] if kind != "jump" else r["jump_year"]
        if pd.notna(year):
            ax.axvline(int(year), color="#999999", ls=":", lw=1.0)
        ax.set_ylim(0, 250); ax.set_yticks([0, 50, 100, 150, 200])
        ax.set_xlim(1985, 2025); ax.set_xticks([1985, 2005, 2025])
        if kind == "div":
            t = f"{r.pid} · {r.uf} · div {r.max_div:.0f} · {int(r.div_year)}"
        elif kind == "jump":
            t = f"{r.pid} · {r.uf} · salto {r.max_jump:.0f} {r.jump_col} · {int(r.jump_year)}"
        else:
            t = f"{r.pid} · {r.uf} · LULC 11 · score {r.score:.1f}"
        ax.set_title(t, fontsize=7.3, loc="left")
        ax.grid(color=GRID, lw=0.5); ax.set_axisbelow(True)
        ax.tick_params(labelsize=5.8)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        ax.text(0.02, 0.97, str(r["flags"]), transform=ax.transAxes, va="top",
                fontsize=4.9, color=INK2)
        if ax is axes[0, 0]:
            ax.legend(fontsize=6, frameon=False, loc="lower right")
    fig.suptitle(title, fontsize=12, fontweight="bold", x=0.01, ha="left", y=0.995)
    legenda_lulc(fig, usados)
    fig.tight_layout(rect=[0, 0.15, 1, 0.96])
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("gerado:", out)


plot("top20_divergencias.csv", "top20_divergencias_3000.png", "div",
     "Top 20 divergências (sem zerados) · faixas = uso e cobertura no ano")
plot("top20_divergencias_2.csv", "top20_divergencias_2_3000.png", "div",
     "Top 21–40 divergências (sem zerados) · faixas = uso e cobertura no ano")
plot("top20_saltos.csv", "top20_saltos_3000.png", "jump",
     "Top 20 saltos (sem zerados) · faixas = uso e cobertura no ano")
plot("top20_saltos_2.csv", "top20_saltos_2_3000.png", "jump",
     "Top 21–40 saltos (sem zerados) · faixas = uso e cobertura no ano")
plot("top20_lulc11.csv", "top20_lulc11_3000.png", "lulc11",
     "20 pontos em LULC 11 · faixas = uso e cobertura no ano")
plot("top20_lulc11_2.csv", "top20_lulc11_2_3000.png", "lulc11",
     "Pontos 21–40 em LULC 11 · faixas = uso e cobertura no ano")

# recortes em que LULC 11 NÃO é predominante (<50% dos anos)
plot("top20_suspeitos_nao11.csv", "top20_suspeitos_nao11_3000.png", "div",
     "20 suspeitos fora do LULC 11 predominante · faixas = uso no ano")
plot("top20_divergencias_nao11.csv", "top20_divergencias_nao11_3000.png", "div",
     "20 divergências fora do LULC 11 predominante · faixas = uso no ano")
plot("top20_saltos_nao11.csv", "top20_saltos_nao11_3000.png", "jump",
     "20 saltos fora do LULC 11 predominante · faixas = uso no ano")
plot("top20_lulc11_nao11.csv", "top20_lulc11_nao11_3000.png", "lulc11",
     "LULC 11 pontual: 20 pontos não predominantes · faixas = uso no ano")
