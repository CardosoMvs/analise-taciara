"""
Compara Col3/C4a/C4b (0-30 cm, 2024) com os estoques Libbs/NC/WB,
no geral e por UF, bioma e uso (Agricultura/Mata).

Entradas:
  soc_0_30_Col3_C4a_C4b_2024.csv
  pontos_0_30.csv
  pontos_uf_bioma.csv

Saídas:
  comparacao_por_ponto.csv
  metricas_geral.csv
  metricas_por_uf.csv / _bioma.csv / _uso.csv
  resumo_por_uf.csv / _bioma.csv / _uso.csv
  comparacao_scatter_3x3.png
  comparacao_rmse_heatmaps.png
  comparacao_vies_heatmaps.png
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

# ---------------------------------------------------------------------------
# paleta / chrome (dataviz reference)
# ---------------------------------------------------------------------------
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
BASE = "#c2c2c2"
SURFACE = "#ffffff"
PRED_COLORS = {"Col3": "#257de0", "C4a": "#f47230", "C4b": "#00b894"}
SEQ_STEPS = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
CMAP_SEQ = LinearSegmentedColormap.from_list("blue_seq", SEQ_STEPS)
CMAP_DIV = LinearSegmentedColormap.from_list(
    "blue_gray_red", ["#1757ac", "#338ced", "#9dc8f7", "#efefef", "#f0a3a4", "#ec4647", "#a51f20"]
)

plt.rcParams.update({
    "font.family": "Segoe UI",
    "font.size": 9,
    "text.color": INK,
    "axes.labelcolor": INK2,
    "axes.edgecolor": BASE,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.titlecolor": INK,
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
})

OBS = ["libbs", "nc", "wb"]
OBS_LABEL = {"libbs": "Libbs", "nc": "NC", "wb": "WB"}
PRED = ["Col3", "C4a", "C4b"]
PAIRS = [(p, o) for p in PRED for o in OBS]
PAIR_LABEL = {f"{p}_{o}": f"{p}\n{OBS_LABEL[o]}" for p in PRED for o in OBS}

# ---------------------------------------------------------------------------
# dados
# ---------------------------------------------------------------------------
pred = pd.read_csv("soc_0_30_Col3_C4a_C4b_2024.csv")
base = pd.read_csv("pontos_0_30.csv", encoding="utf-8-sig")
geo = pd.read_csv("pontos_uf_bioma.csv", encoding="utf-8-sig")

d = (pred
     .merge(base[["pid", "codigo_fazenda", "fazenda", "ponto", "amostra",
                  "regra_0_30", "flag_estoque", "flag_coord"]], on="pid", how="left")
     .merge(geo[["pid", "uf", "bioma"]], on="pid", how="left"))
for c in OBS:
    d[c] = d[c].mask(d[c] <= -9999)
d["uso"] = d["amostra"].map({"Agricola": "Agricultura", "Mata": "Mata"}).fillna(d["amostra"])

# 22 pontos fora das métricas: 21 com predição 0 em pixel urbano + 1 NC > 200 t/ha
excl = pd.read_csv("pontos_excluidos_metricas.csv", encoding="utf-8-sig")
d["excluir_metrica"] = d["pid"].isin(set(excl["pid"]))
d.to_csv("comparacao_por_ponto.csv", index=False, encoding="utf-8-sig")
d_met = d[~d["excluir_metrica"]].copy()

# ---------------------------------------------------------------------------
# métricas
# ---------------------------------------------------------------------------
def metricas(df, grupo="geral"):
    rows = []
    groups = [("geral", df)] if grupo == "geral" else list(df.groupby(grupo, sort=False))
    for gv, sub in groups:
        for p in PRED:
            for o in OBS:
                s = sub[[o, p]].dropna()
                if len(s) < 3:
                    continue
                e = s[p] - s[o]
                r = np.corrcoef(s[o], s[p])[0, 1]
                rows.append({
                    "grupo": gv, "n": len(s), "pred": p, "obs": o,
                    "par": f"{p}_{o}",
                    "obs_media": s[o].mean(), "pred_media": s[p].mean(),
                    "vies": e.mean(), "mae": e.abs().mean(),
                    "rmse": np.sqrt((e ** 2).mean()),
                    "p5_erro": e.quantile(0.05), "p95_erro": e.quantile(0.95),
                    "r": r, "r2": r * r,
                })
    return pd.DataFrame(rows)

def resumo(t):
    idx = t.groupby("grupo")["rmse"].idxmin()
    out = t.loc[idx, ["grupo", "n", "pred", "obs", "obs_media", "pred_media",
                      "vies", "mae", "rmse", "r", "r2"]].copy()
    return out.sort_values("n", ascending=False)

geral = metricas(d_met)
por_uf = metricas(d_met, "uf")
por_bioma = metricas(d_met, "bioma")
por_uso = metricas(d_met, "uso")

geral.to_csv("metricas_geral.csv", index=False, encoding="utf-8-sig")
por_uf.to_csv("metricas_por_uf.csv", index=False, encoding="utf-8-sig")
por_bioma.to_csv("metricas_por_bioma.csv", index=False, encoding="utf-8-sig")
por_uso.to_csv("metricas_por_uso.csv", index=False, encoding="utf-8-sig")
resumo(por_uf).to_csv("resumo_por_uf.csv", index=False, encoding="utf-8-sig")
resumo(por_bioma).to_csv("resumo_por_bioma.csv", index=False, encoding="utf-8-sig")
resumo(por_uso).to_csv("resumo_por_uso.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# estatísticas descritivas do conjunto (para slide próprio)
# ---------------------------------------------------------------------------
desc_rows = []
for c in ["libbs", "nc", "wb", "Col3", "C4a", "C4b"]:
    s = d_met[c].dropna()
    desc_rows.append({
        "variavel": c, "n": len(s), "min": s.min(), "p5": s.quantile(0.05),
        "p50": s.median(), "media": s.mean(), "p95": s.quantile(0.95),
        "max": s.max(), "dp": s.std(),
    })
pd.DataFrame(desc_rows).to_csv("estatisticas_descritivas.csv", index=False, encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(7.4, 4.9))
cols = ["libbs", "nc", "wb", "Col3", "C4a", "C4b"]
colors = ["#8c8c8c", "#666666", "#4d4d4d",
          PRED_COLORS["Col3"], PRED_COLORS["C4a"], PRED_COLORS["C4b"]]
data = [d_met[c].dropna() for c in cols]
bp = ax.boxplot(data, whis=(5, 95), showfliers=False, patch_artist=True, widths=0.55)
for patch, color in zip(bp["boxes"], colors):
    patch.set_facecolor(color); patch.set_alpha(0.75); patch.set_edgecolor(SURFACE)
for med in bp["medians"]:
    med.set_color(INK); med.set_linewidth(1.4)
for whisk in bp["whiskers"] + bp["caps"]:
    whisk.set_color(INK2); whisk.set_linewidth(0.9)

rng = np.random.default_rng(1)
for i, s in enumerate(data, start=1):
    x = rng.normal(i, 0.06, len(s))
    ax.scatter(x, s, s=3, c=INK, alpha=0.18, linewidths=0, zorder=0)

ax.set_xticks(range(1, 7))
ax.set_xticklabels(["Libbs", "NC", "WB", "Col3", "C4a", "C4b"], fontsize=9)
ax.set_ylim(0, 160); ax.set_yticks([0, 40, 80, 120, 160])
ax.set_ylabel("Estoque 0–30 cm (t/ha)", fontsize=9)
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
for i, s in enumerate(data, start=1):
    p5, p95 = s.quantile(0.05), s.quantile(0.95)
    ax.text(i, p95 + 3, f"P95 {p95:.0f}", ha="center", va="bottom", fontsize=7, color=INK2)
    ax.text(i, p5 - 4, f"P5 {p5:.0f}", ha="center", va="top", fontsize=7, color=INK2)
ax.set_title("Distribuição dos estoques 0–30 cm", fontsize=11, fontweight="bold", loc="left", pad=8)
fig.text(0.01, 0.01,
         "Caixas: P25–P75 · bigodes: P5–P95 · linha: mediana · pontos: amostras.",
         fontsize=7.5, color=INK2, ha="left")
fig.tight_layout(rect=[0, 0.03, 1, 1])
fig.savefig("distribuicao_estoques.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# figura 1: 3x4 dispersão predito x observado
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(3, 4, figsize=(14.8, 10.2), sharex=True, sharey=True)
xmax = 160
ymax = 160
for i, o in enumerate(OBS):
    for j, p in enumerate(PRED):
        ax = axes[i, j]
        s = d_met[[o, p]].dropna()
        e = s[p] - s[o]
        r = np.corrcoef(s[o], s[p])[0, 1]
        rmse = np.sqrt((e ** 2).mean())
        ax.scatter(s[p], s[o], s=11, c=PRED_COLORS[p], alpha=0.55,
                   linewidths=0, rasterized=True)
        ax.plot([0, xmax], [0, xmax], ls="--", lw=1.1, color=BASE, zorder=0)
        ax.set_xlim(0, xmax)
        ax.set_ylim(0, ymax)
        ax.set_xticks([0, 40, 80, 120, 160])
        ax.set_yticks([0, 40, 80, 120, 160])
        ax.grid(color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        ax.text(0.035, 0.96,
                f"n={len(s)}\nRMSE={rmse:.1f}\nr={r:.2f}\nviés={e.mean():+.1f}",
                transform=ax.transAxes, va="top", ha="left",
                fontsize=8, color=INK2, linespacing=1.35)
        if i == 0:
            ax.set_title(p, fontsize=11, fontweight="bold", pad=7)
        if j == 0:
            ax.set_ylabel(f"{OBS_LABEL[o]}\nObservado (t/ha)", fontsize=9)
        if i == 2:
            ax.set_xlabel("Predito (t/ha)", fontsize=9)

    # quarta coluna: as três predições sobrepostas para o mesmo método
    ax = axes[i, 3]
    handles = []
    for p in PRED:
        s = d_met[[o, p]].dropna()
        e = s[p] - s[o]
        r = np.corrcoef(s[o], s[p])[0, 1]
        rmse = np.sqrt((e ** 2).mean())
        ax.scatter(s[p], s[o], s=9, c=PRED_COLORS[p], alpha=0.42,
                   linewidths=0, rasterized=True)
        handles.append(Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor=PRED_COLORS[p], markeredgecolor="none",
            markersize=5, label=f"{p}  RMSE {rmse:.1f} · r {r:.2f}"))
    ax.plot([0, xmax], [0, xmax], ls="--", lw=1.1, color=BASE, zorder=0)
    ax.set_xlim(0, xmax); ax.set_ylim(0, ymax)
    ax.set_xticks([0, 40, 80, 120, 160])
    ax.set_yticks([0, 40, 80, 120, 160])
    ax.grid(color=GRID, lw=0.7); ax.set_axisbelow(True)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.legend(handles=handles, loc="upper right", fontsize=6.8, frameon=True,
              framealpha=0.9, edgecolor="none", handletextpad=0.25, labelspacing=0.25)
    if i == 0:
        ax.set_title("Todos", fontsize=11, fontweight="bold", pad=7)
    if i == 2:
        ax.set_xlabel("Predito (t/ha)", fontsize=9)

fig.suptitle("Carbono no solo 0–30 cm (2024): predito × observado (t/ha)",
             fontsize=13, fontweight="bold", x=0.02, ha="left", y=0.995)
fig.text(0.02, 0.965,
         "Colunas 1–3: uma predição contra um método (linha). Coluna 4: Col3, C4a e C4b sobrepostas no mesmo método. "
         "Linha tracejada = 1:1. 22 pontos excluídos (21 predição 0 em pixel urbano + 1 NC > 200 t/ha).",
         fontsize=9, color=INK2, ha="left")
fig.tight_layout(rect=[0, 0, 1, 0.955])
fig.savefig("comparacao_scatter_3x3.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# heatmaps
# ---------------------------------------------------------------------------
def ordem(df, col):
    return df.groupby(col).size().sort_values(ascending=False).index.tolist()

def matriz(t, grupos, coluna="rmse"):
    m = t.pivot(index="grupo", columns="par", values=coluna)
    return m.reindex(index=grupos, columns=[f"{p}_{o}" for p in PRED for o in OBS])

def anota(ax, mat, vmin, vmax, div=False, fmt="{:.1f}"):
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.iat[i, j]
            if pd.isna(v):
                continue
            if div:
                intens = abs(v) / max(abs(vmin), abs(vmax))
            else:
                intens = (v - vmin) / (vmax - vmin)
            color = "#ffffff" if intens > 0.55 else INK
            ax.text(j, i, fmt.format(v), ha="center", va="center",
                    fontsize=7.5, color=color)

def painel(ax, mat, titulo, cmap, vmin, vmax, grupo_col, div=False):
    ax.imshow(mat.values.astype(float), cmap=cmap, vmin=vmin, vmax=vmax,
              aspect="auto")
    ax.set_xticks(range(mat.shape[1]))
    ax.set_xticklabels([PAIR_LABEL[c] for c in mat.columns], fontsize=7.2)
    ax.set_yticks(range(mat.shape[0]))
    ax.set_yticklabels([f"{g}  (n={d_met[d_met[grupo_col]==g].shape[0]})" for g in mat.index],
                       fontsize=8)
    ax.set_title(titulo, fontsize=10, fontweight="bold", loc="left", pad=6)
    ax.set_xticks(np.arange(-0.5, mat.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, mat.shape[0], 1), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=2)
    ax.tick_params(which="minor", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    anota(ax, mat, vmin, vmax, div=div)

ufs = ordem(d_met, "uf"); bios = ordem(d_met, "bioma"); usos = ["Agricultura", "Mata"]
m_uf = matriz(por_uf, ufs); m_bio = matriz(por_bioma, bios); m_uso = matriz(por_uso, usos)
b_uf = matriz(por_uf, ufs, "vies"); b_bio = matriz(por_bioma, bios, "vies"); b_uso = matriz(por_uso, usos, "vies")

# RMSE
vmax_rmse = np.nanmax([m_uf.values.max(), m_bio.values.max(), m_uso.values.max()])
fig = plt.figure(figsize=(12.4, 9.6))
gs = fig.add_gridspec(3, 1, height_ratios=[len(ufs), len(bios), len(usos)], hspace=0.8)
for k, (mat, titulo) in enumerate([
    (m_uf, "RMSE por estado (UF)"),
    (m_bio, "RMSE por bioma"),
    (m_uso, "RMSE por uso do solo"),
]):
    ax = fig.add_subplot(gs[k])
    painel(ax, mat, titulo, CMAP_SEQ, 0, vmax_rmse,
           grupo_col=["uf", "bioma", "uso"][k])
sm = plt.cm.ScalarMappable(norm=plt.Normalize(0, vmax_rmse), cmap=CMAP_SEQ)
sm.set_array([])
cb = fig.colorbar(sm, ax=fig.axes, orientation="horizontal", pad=0.05,
                  aspect=45, shrink=0.85)
cb.set_label("RMSE (t/ha) — menor é melhor", fontsize=8, color=INK2)
cb.ax.tick_params(labelsize=7, colors=INK2)
cb.outline.set_visible(False)
fig.suptitle("Erro (RMSE) da predição de carbono 0–30 cm por grupo — sem 21 pontos com predição 0",
             fontsize=13, fontweight="bold", x=0.02, ha="left", y=0.995)
fig.savefig("comparacao_rmse_heatmaps.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# viés
vmax_bias = np.nanmax([np.abs(b_uf.values).max(), np.abs(b_bio.values).max(), np.abs(b_uso.values).max()])
fig = plt.figure(figsize=(12.4, 9.6))
gs = fig.add_gridspec(3, 1, height_ratios=[len(ufs), len(bios), len(usos)], hspace=0.8)
for k, (mat, titulo) in enumerate([
    (b_uf, "Viés por estado (UF)"),
    (b_bio, "Viés por bioma"),
    (b_uso, "Viés por uso do solo"),
]):
    ax = fig.add_subplot(gs[k])
    painel(ax, mat, titulo, CMAP_DIV, -vmax_bias, vmax_bias,
           grupo_col=["uf", "bioma", "uso"][k], div=True)
sm = plt.cm.ScalarMappable(norm=plt.Normalize(-vmax_bias, vmax_bias), cmap=CMAP_DIV)
sm.set_array([])
cb = fig.colorbar(sm, ax=fig.axes, orientation="horizontal", pad=0.05,
                  aspect=45, shrink=0.85)
cb.set_label("Viés = predito − observado (t/ha)", fontsize=8, color=INK2)
cb.ax.tick_params(labelsize=7, colors=INK2)
cb.outline.set_visible(False)
fig.suptitle("Viés da predição de carbono 0–30 cm por grupo — sem 21 pontos com predição 0",
             fontsize=13, fontweight="bold", x=0.02, ha="left", y=0.995)
fig.savefig("comparacao_vies_heatmaps.png", dpi=170, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# console
# ---------------------------------------------------------------------------
pd.set_option("display.width", 200)
print("=== GERAL ===")
print(geral.round(3).to_string(index=False))
for nome, t, col in [("UF", por_uf, "uf"), ("BIOMA", por_bioma, "bioma"), ("USO", por_uso, "uso")]:
    print(f"\n=== MELHOR RMSE POR {nome} ===")
    print(resumo(t).round(3).to_string(index=False))
print("\nfiguras e CSVs gravados.")
