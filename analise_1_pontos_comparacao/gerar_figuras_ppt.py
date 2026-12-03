"""
Versões das figuras otimizadas para o PowerPoint (fontes maiores,
figuras menores para não encolher no slide).
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

INK = "#191919"; INK2 = "#666666"; GRID = "#e7e7e7"; BASE = "#c2c2c2"; SURFACE = "#ffffff"
PRED_COLORS = {"Col3": "#257de0", "C4a": "#f47230", "C4b": "#00b894"}
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
CMAP_SEQ = LinearSegmentedColormap.from_list("blue_seq", SEQ)
CMAP_DIV = LinearSegmentedColormap.from_list(
    "blue_gray_red", ["#1757ac", "#338ced", "#9dc8f7", "#efefef", "#f0a3a4", "#ec4647", "#a51f20"])

plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 9,
    "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": BASE,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
})

OBS = ["libbs", "nc", "wb"]; LAB = {"libbs": "Libbs", "nc": "NC", "wb": "WB"}
PRED = ["Col3", "C4a", "C4b"]
PAIRS = [(p, o) for p in PRED for o in OBS]
PAIR_LABEL = {f"{p}_{o}": f"{p}\n{LAB[o]}" for p in PRED for o in OBS}

d = pd.read_csv("comparacao_por_ponto.csv", encoding="utf-8-sig")
for c in OBS:
    d[c] = d[c].mask(d[c] <= -9999)
d = d[~d["excluir_metrica"]].copy()

def metricas(df, grupo):
    rows = []
    for gv, sub in df.groupby(grupo, sort=False):
        for p in PRED:
            for o in OBS:
                s = sub[[o, p]].dropna()
                if len(s) < 3:
                    continue
                e = s[p] - s[o]; r = np.corrcoef(s[o], s[p])[0, 1]
                rows.append({"grupo": gv, "n": len(s), "par": f"{p}_{o}",
                             "rmse": np.sqrt((e ** 2).mean()), "vies": e.mean(), "r": r})
    return pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# dispersão 3x4
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(3, 4, figsize=(9.6, 6.6), sharex=True, sharey=True)
xmax = 160
ymax = 160
for i, o in enumerate(OBS):
    for j, p in enumerate(PRED):
        ax = axes[i, j]
        s = d[[o, p]].dropna(); e = s[p] - s[o]
        r = np.corrcoef(s[o], s[p])[0, 1]; rmse = np.sqrt((e ** 2).mean())
        ax.scatter(s[p], s[o], s=7, c=PRED_COLORS[p], alpha=0.55, linewidths=0, rasterized=True)
        ax.plot([0, xmax], [0, xmax], ls="--", lw=1.0, color=BASE, zorder=0)
        ax.set_xlim(0, xmax); ax.set_ylim(0, ymax)
        ax.set_xticks([0, 40, 80, 120, 160]); ax.set_yticks([0, 40, 80, 120, 160])
        ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=7.5)
        ax.text(0.035, 0.96,
                f"n={len(s)}\nRMSE={rmse:.1f}\nr={r:.2f}\nviés={e.mean():+.1f}",
                transform=ax.transAxes, va="top", ha="left",
                fontsize=8.2, color=INK2, linespacing=1.3)
        if i == 0:
            ax.set_title(p, fontsize=10, fontweight="bold", pad=5)
        if j == 0:
            ax.set_ylabel(f"{LAB[o]}\nObservado (t/ha)", fontsize=8.2, labelpad=2)
        if i == 2:
            ax.set_xlabel("Predito (t/ha)", fontsize=8.2, labelpad=2)

    # quarta coluna: três predições sobrepostas
    ax = axes[i, 3]
    handles = []
    for p in PRED:
        s = d[[o, p]].dropna(); e = s[p] - s[o]
        r = np.corrcoef(s[o], s[p])[0, 1]; rmse = np.sqrt((e ** 2).mean())
        ax.scatter(s[p], s[o], s=5, c=PRED_COLORS[p], alpha=0.40,
                   linewidths=0, rasterized=True)
        handles.append(Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor=PRED_COLORS[p], markeredgecolor="none",
            markersize=5, label=p))
    ax.plot([0, xmax], [0, xmax], ls="--", lw=1.0, color=BASE, zorder=0)
    ax.set_xlim(0, xmax); ax.set_ylim(0, ymax)
    ax.set_xticks([0, 40, 80, 120, 160]); ax.set_yticks([0, 40, 80, 120, 160])
    ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5)
    ax.legend(handles=handles, loc="upper right", fontsize=7.0, frameon=True,
              framealpha=0.9, edgecolor="none", handletextpad=0.25,
              labelspacing=0.3, borderpad=0.35)
    if i == 0:
        ax.set_title("Todos", fontsize=10, fontweight="bold", pad=5)
    if i == 2:
        ax.set_xlabel("Predito (t/ha)", fontsize=8.2, labelpad=2)

fig.tight_layout()
fig.savefig("scatter_ppt.png", dpi=230, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# heatmaps
# ---------------------------------------------------------------------------
def matriz(t, grupos, col):
    m = t.pivot(index="grupo", columns="par", values=col)
    return m.reindex(index=grupos, columns=[f"{p}_{o}" for p in PRED for o in OBS])

def anota(ax, mat, vmin, vmax, div=False):
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.iat[i, j]
            if pd.isna(v):
                continue
            inten = abs(v) / max(abs(vmin), abs(vmax)) if div else (v - vmin) / (vmax - vmin)
            ax.text(j, i, f"{v:.1f}".replace(".", ","), ha="center", va="center",
                    fontsize=8.0, color="#ffffff" if inten > 0.55 else INK)

def painel(ax, mat, titulo, cmap, vmin, vmax, grupo_col, div=False):
    ax.imshow(mat.values.astype(float), cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto")
    ax.set_xticks(range(mat.shape[1]))
    ax.set_xticklabels([PAIR_LABEL[c] for c in mat.columns], fontsize=7.8)
    ax.set_yticks(range(mat.shape[0]))
    ax.set_yticklabels([f"{g} (n={d[d[grupo_col]==g].shape[0]})" for g in mat.index], fontsize=8.2)
    ax.set_title(titulo, fontsize=9.5, fontweight="bold", loc="left", pad=4)
    ax.set_xticks(np.arange(-0.5, mat.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, mat.shape[0], 1), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=1.6)
    ax.tick_params(which="minor", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    anota(ax, mat, vmin, vmax, div=div)

ufs = d.groupby("uf").size().sort_values(ascending=False).index.tolist()
bios = d.groupby("bioma").size().sort_values(ascending=False).index.tolist()
usos = ["Agricultura", "Mata"]
t_uf, t_bio, t_uso = metricas(d, "uf"), metricas(d, "bioma"), metricas(d, "uso")
m_uf, m_bio, m_uso = matriz(t_uf, ufs, "rmse"), matriz(t_bio, bios, "rmse"), matriz(t_uso, usos, "rmse")
b_uf, b_bio, b_uso = matriz(t_uf, ufs, "vies"), matriz(t_bio, bios, "vies"), matriz(t_uso, usos, "vies")

def figura_heat(mats, vmin, vmax, div, cmap, out, cbar_label):
    fig = plt.figure(figsize=(7.6, 5.9))
    gs = fig.add_gridspec(3, 1, height_ratios=[len(mats[0][0]), len(mats[1][0]), len(mats[2][0])], hspace=0.95)
    titulos = ["Por estado (UF)", "Por bioma", "Por uso do solo"]
    cols = ["uf", "bioma", "uso"]
    for k, (mat, titulo) in enumerate(zip([m[0] for m in mats], titulos)):
        ax = fig.add_subplot(gs[k])
        painel(ax, mat, titulo, cmap, vmin, vmax, cols[k], div=div)
    sm = plt.cm.ScalarMappable(norm=plt.Normalize(vmin, vmax), cmap=cmap); sm.set_array([])
    cb = fig.colorbar(sm, ax=fig.axes, orientation="horizontal", pad=0.14, aspect=40, shrink=0.85)
    cb.set_label(cbar_label, fontsize=8, color=INK2)
    cb.ax.tick_params(labelsize=7, colors=INK2); cb.outline.set_visible(False)
    fig.savefig(out, dpi=230, bbox_inches="tight")
    plt.close(fig)

figura_heat([(m_uf,), (m_bio,), (m_uso,)], 0, np.nanmax([m_uf.values.max(), m_bio.values.max(), m_uso.values.max()]),
            False, CMAP_SEQ, "rmse_ppt.png", "RMSE (t/ha) — menor é melhor")
vb = np.nanmax([np.abs(b_uf.values).max(), np.abs(b_bio.values).max(), np.abs(b_uso.values).max()])
figura_heat([(b_uf,), (b_bio,), (b_uso,)], -vb, vb, True, CMAP_DIV, "vies_ppt.png",
            "Viés = predito − observado (t/ha)")
# ---------------------------------------------------------------------------
# boxplot descritivo para o slide
# ---------------------------------------------------------------------------
cols = ["libbs", "nc", "wb", "Col3", "C4a", "C4b"]
colors = ["#8c8c8c", "#666666", "#4d4d4d",
          PRED_COLORS["Col3"], PRED_COLORS["C4a"], PRED_COLORS["C4b"]]
data = [d[c].dropna() for c in cols]
fig, ax = plt.subplots(figsize=(6.0, 4.0))
bp = ax.boxplot(data, whis=(5, 95), showfliers=False, patch_artist=True, widths=0.55)
for patch, color in zip(bp["boxes"], colors):
    patch.set_facecolor(color); patch.set_alpha(0.75); patch.set_edgecolor(SURFACE)
for med in bp["medians"]:
    med.set_color(INK); med.set_linewidth(1.3)
for whisk in bp["whiskers"] + bp["caps"]:
    whisk.set_color(INK2); whisk.set_linewidth(0.9)
rng = np.random.default_rng(1)
for i, s in enumerate(data, start=1):
    ax.scatter(rng.normal(i, 0.06, len(s)), s, s=2, c=INK, alpha=0.16,
               linewidths=0, zorder=0)
ax.set_xticks(range(1, 7))
ax.set_xticklabels(["Libbs", "NC", "WB", "Col3", "C4a", "C4b"], fontsize=9.5)
ax.set_ylim(0, 160); ax.set_yticks([0, 40, 80, 120, 160])
ax.set_ylabel("Estoque 0–30 cm (t/ha)", fontsize=9)
ax.tick_params(axis="y", labelsize=8.5)
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
for i, s in enumerate(data, start=1):
    p5, p95 = s.quantile(0.05), s.quantile(0.95)
    ax.text(i, p95 + 3, f"P95 {p95:.0f}", ha="center", va="bottom", fontsize=7.5, color=INK2)
    ax.text(i, p5 - 4, f"P5 {p5:.0f}", ha="center", va="top", fontsize=7.5, color=INK2)
ax.set_title("Distribuição dos estoques 0–30 cm", fontsize=11, fontweight="bold", loc="left", pad=6)
fig.text(0.01, 0.01,
         "Caixas: P25–P75 · bigodes: P5–P95 · linha: mediana · pontos: amostras.",
         fontsize=7.2, color=INK2, ha="left")
fig.tight_layout(rect=[0, 0.03, 1, 1])
fig.savefig("distribuicao_estoques_ppt.png", dpi=230, bbox_inches="tight")
plt.close(fig)

print("figuras ppt geradas")
