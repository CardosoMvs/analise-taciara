"""
Exploração geral do dataset de 1.500 pontos aleatórios:
- cobertura/missingness e estabilidade das séries
- uso do solo em 2024
- saltos da C4a e sua relação com mudanças de LULC

Saídas:
  exploracao_estatisticas.csv
  exploracao_series.png
  exploracao_saltos.png
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#191919"; INK2 = "#666666"; GRID = "#e7e7e7"
BLUE = "#257de0"; ORANGE = "#f47230"; AQUA = "#00b894"
RED = "#d03535"; SURFACE = "#ffffff"; WHITE = "#ffffff"
COLORS = {"Col3": BLUE, "C4a": ORANGE, "C4b": AQUA}

d = pd.read_csv("pontos_aleatorios_1500_series.csv", encoding="utf-8-sig")
an = pd.read_csv("pontos_aleatorios_anomalias.csv", encoding="utf-8-sig")
an["sus"] = an["flags"].fillna("").str.contains(
    "divergência|salto|zero|uso mascarado", regex=True)

series = {
    "Col3": [f"Col3_{y}" for y in range(1985, 2025)],
    "C4a": [f"C4a_{y}" for y in range(1985, 2026)],
    "C4b": [f"C4b_{y}" for y in range(1985, 2026)],
}

# ---------------------------------------------------------------------------
# estatísticas
# ---------------------------------------------------------------------------
stats = []
for nome, cols in series.items():
    x = d[cols].astype(float)
    diff = x.diff(axis=1).abs()
    stats.append({
        "coleção": nome,
        "n_pontos_com_dado": int(x.notna().any(axis=1).sum()),
        "n_100_nulos": int(x.isna().all(axis=1).sum()),
        "n_constante": int((x.nunique(axis=1) == 1).sum()),
        "range_mediana": (x.max(axis=1) - x.min(axis=1)).median(),
        "range_p95": (x.max(axis=1) - x.min(axis=1)).quantile(0.95),
        "mean_abs_diff_mediana": diff.mean(axis=1).median(),
        "n_pontos_salto_20": int((diff >= 20).any(axis=1).sum()),
        "max_range": (x.max(axis=1) - x.min(axis=1)).max(),
    })
stats_df = pd.DataFrame(stats)

# LULC 2024
lulc2024 = d["LULC_2024"].value_counts().head(10)
lulc_pct = 100 * lulc2024 / len(d)

# C4a: ano do maior salto e coincidência com mudança de LULC
lulc_cols = [f"LULC_{y}" for y in range(1985, 2026)]
jump_rows = []
for _, r in d.iterrows():
    s = [pd.to_numeric(r.get(f"C4a_{y}"), errors="coerce") for y in range(1985, 2026)]
    mx = 0.0; jy = None
    for i in range(1, len(s)):
        if not np.isnan(s[i]) and not np.isnan(s[i - 1]):
            v = abs(s[i] - s[i - 1])
            if v > mx:
                mx = v; jy = 1985 + i
    if jy and mx >= 20:
        a = r.get(f"LULC_{jy - 1}")
        b = r.get(f"LULC_{jy}")
        changed = pd.notna(a) and pd.notna(b) and a != b
        jump_rows.append({"pid": r["pid"], "ano": jy, "salto": mx,
                          "lulc_antes": a, "lulc_depois": b,
                          "lulc_mudou": changed})
jump = pd.DataFrame(jump_rows)
n_jump = len(jump)
n_jump_lulc = int(jump.lulc_mudou.sum()) if n_jump else 0

stats_df.to_csv("exploracao_estatisticas.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# figura 1: comportamento geral
# ---------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 9, "text.color": INK,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
})
fig, axes = plt.subplots(2, 2, figsize=(10.4, 5.9))

ax = axes[0, 0]
data = [(d[series[c]].astype(float).max(axis=1) -
         d[series[c]].astype(float).min(axis=1)).dropna() for c in series]
bp = ax.boxplot(data, showfliers=False, patch_artist=True, widths=0.55)
for patch, nome in zip(bp["boxes"], series):
    patch.set_facecolor(COLORS[nome]); patch.set_alpha(0.75)
for med in bp["medians"]:
    med.set_color(INK); med.set_linewidth(1.3)
ax.set_xticklabels(list(series), fontsize=9)
ax.set_ylabel("Faixa (máx − mín, t/ha)", fontsize=9)
ax.set_title("Amplitude da série", fontsize=10, fontweight="bold", loc="left")
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)

ax = axes[0, 1]
data = [d[series[c]].astype(float).diff(axis=1).abs().mean(axis=1).dropna() for c in series]
bp = ax.boxplot(data, showfliers=False, patch_artist=True, widths=0.55)
for patch, nome in zip(bp["boxes"], series):
    patch.set_facecolor(COLORS[nome]); patch.set_alpha(0.75)
for med in bp["medians"]:
    med.set_color(INK); med.set_linewidth(1.3)
ax.set_xticklabels(list(series), fontsize=9)
ax.set_ylabel("Variação anual média (t/ha)", fontsize=9)
ax.set_title("Estabilidade ano a ano", fontsize=10, fontweight="bold", loc="left")
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)

ax = axes[1, 0]
x = np.arange(3); w = 0.24
for i, (rot, cor) in enumerate([("100% nulos", "#bdbdbd"),
                                ("Série constante", AQUA),
                                ("Salto ≥ 20", RED)]):
    vals = [stats_df.loc[j, "n_100_nulos"] if i == 0 else
            stats_df.loc[j, "n_constante"] if i == 1 else
            stats_df.loc[j, "n_pontos_salto_20"] for j in range(3)]
    ax.bar(x + (i - 1) * w, vals, width=w, color=cor, label=rot)
ax.set_xticks(x); ax.set_xticklabels(list(series), fontsize=9)
ax.set_ylabel("Nº de pontos", fontsize=9)
ax.set_title("Cobertura e saltos", fontsize=10, fontweight="bold", loc="left")
ax.legend(fontsize=8, frameon=False)
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)

ax = axes[1, 1]
labels = [str(int(c)) for c in lulc2024.index]
ax.barh(labels, lulc2024.values, color=BLUE, height=0.62)
ax.set_xlabel("Nº de pontos", fontsize=9)
ax.set_title("Uso do solo em 2024 (classes MapBiomas)", fontsize=10,
             fontweight="bold", loc="left")
ax.invert_yaxis()
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)

for ax in axes.flat:
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
fig.tight_layout()
fig.savefig("exploracao_series.png", dpi=210, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# figura 2: saltos da C4a
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(10.4, 4.5))

ax = axes[0]
ax.hist(jump.ano, bins=np.arange(1985.5, 2026.5, 1), color=ORANGE, edgecolor=WHITE)
ax.set_xlabel("Ano do salto", fontsize=9)
ax.set_ylabel("Nº de pontos", fontsize=9)
ax.set_title("Quando a C4a salta", fontsize=10, fontweight="bold", loc="left")
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)

ax = axes[1]
ax.bar(["Sem mudança de LULC", "Com mudança de LULC"],
       [n_jump - n_jump_lulc, n_jump_lulc], color=["#bdbdbd", RED])
ax.set_ylabel("Nº de pontos", fontsize=9)
ax.set_title("Salto × mudança de uso", fontsize=10, fontweight="bold", loc="left")
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)

ax = axes[2]
lc = jump.lulc_depois.value_counts()
ax.barh([str(int(c)) for c in lc.index], lc.values, color=BLUE, height=0.62)
ax.set_xlabel("Nº de pontos", fontsize=9)
ax.set_title("LULC no ano do salto", fontsize=10, fontweight="bold", loc="left")
ax.invert_yaxis()
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)

for ax in axes:
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
fig.tight_layout()
fig.savefig("exploracao_saltos.png", dpi=210, bbox_inches="tight")
plt.close(fig)

print(stats_df.round(2).to_string(index=False))
print("\nLULC 2024:")
print(pd.DataFrame({"classe": lulc2024.index, "n": lulc2024.values,
                    "pct": lulc_pct.values.round(1)}).to_string(index=False))
print("\nC4a saltos >=20:", n_jump, "| com mudança de LULC:", n_jump_lulc,
      "| sem mudança:", n_jump - n_jump_lulc,
      f"({100 * (n_jump - n_jump_lulc) / n_jump:.0f}% sem mudança)")
print("\nLULC no ano do salto:")
print(jump.lulc_depois.value_counts().to_string())
