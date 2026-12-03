"""
Explora relações entre as anomalias (68 suspeitos / max_div / max_jump)
e as covariáveis dos 1.500 pontos.

Saídas:
  relacoes_covariaveis.csv
  importancia_covariaveis.csv
  top10_perfil.csv
  relacoes_anomalias.png
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score

INK = "#191919"; INK2 = "#666666"; GRID = "#e7e7e7"
BLUE = "#257de0"; ORANGE = "#f47230"; SURFACE = "#ffffff"

d = pd.read_csv("pontos_aleatorios_1500_series.csv", encoding="utf-8-sig")
a = pd.read_csv("pontos_aleatorios_anomalias.csv", encoding="utf-8-sig")
d = d.merge(a[["pid", "flags", "score", "max_div", "max_jump", "LULC_div_year"]],
            on="pid", how="left")
d["sus"] = d["flags"].fillna("").str.contains(
    "divergência|salto|zero|uso mascarado", regex=True)

cont = ["sand_000_030cm", "silt_000_030cm", "clay_000_030cm",
        "elevation", "slope", "cti", "spi", "roughness", "elev_stdev",
        "Blacksoil_Prob_Corrigida", "Distance_to_sand", "Distance_to_rock",
        "Distance_to_water", "Distance_to_wetlands"]
labels = {
    "sand_000_030cm": "Areia (%)", "silt_000_030cm": "Silte (%)",
    "clay_000_030cm": "Argila (%)", "elevation": "Elevação (m)",
    "slope": "Declive (%)", "cti": "CTI", "spi": "SPI",
    "roughness": "Rugosidade", "elev_stdev": "Desvio da elevação",
    "Blacksoil_Prob_Corrigida": "Blacksoil",
    "Distance_to_sand": "Dist. areia (m)", "Distance_to_rock": "Dist. rocha (m)",
    "Distance_to_water": "Dist. água (m)",
    "Distance_to_wetlands": "Dist. áreas úmidas (m)",
}

rows = []
for c in cont:
    s = d[[c, "sus"]].dropna()
    x1, x0 = s.loc[s.sus, c], s.loc[~s.sus, c]
    sd = np.sqrt((x1.var() + x0.var()) / 2)
    smd = (x1.mean() - x0.mean()) / sd if sd > 0 else np.nan
    p = mannwhitneyu(x1, x0, alternative="two-sided").pvalue
    rows.append({"covariavel": c, "rotulo": labels.get(c, c),
                 "media_suspeitos": x1.mean(), "media_nao": x0.mean(),
                 "smd": smd, "p": p})
rel = pd.DataFrame(rows)
rel["abs_smd"] = rel.smd.abs()
rel.sort_values("abs_smd", ascending=False).to_csv(
    "relacoes_covariaveis.csv", index=False, encoding="utf-8-sig")

# modelo exploratório
bios = ["Amazonia", "Caatinga", "Cerrado", "Mata_Atlantica", "Pampa", "Pantanal"]
koppen = [c for c in d.columns if c.startswith("koppen_")]
X = d[cont + bios + koppen + ["textural_group_000_030cm"]].copy()
X["lulc11"] = (d["LULC_div_year"] == 11).astype(int)
X["lulc24"] = (d["LULC_div_year"] == 24).astype(int)
X["lulc30"] = (d["LULC_div_year"] == 30).astype(int)
X = X.fillna(X.median(numeric_only=True))
X = X.rename(columns={**labels, "lulc11": "LULC 11"})
y = d.sus.astype(int)

rf = RandomForestClassifier(n_estimators=500, min_samples_leaf=5,
                            class_weight="balanced", random_state=42, n_jobs=-1)
cv = StratifiedKFold(5, shuffle=True, random_state=42)
pred = cross_val_predict(rf, X, y, cv=cv, method="predict_proba")[:, 1]
auc = roc_auc_score(y, pred)
rf.fit(X, y)
imp = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)
imp.rename("importancia").to_csv("importancia_covariaveis.csv",
                                 encoding="utf-8-sig")
print("AUC CV:", round(auc, 3))
print(imp.head(12).round(3).to_string())

# perfil dos 10 mais estranhos
top = pd.read_csv("top10_estranhos.csv", encoding="utf-8-sig")
top = top.merge(d[["pid", "Distance_to_water", "Distance_to_wetlands"]],
                on="pid", how="left")
bio_map = d[["pid"] + bios].copy()
bio_map["bioma"] = bio_map[bios].idxmax(axis=1)
top = top.merge(bio_map[["pid", "bioma"]], on="pid", how="left")
top["LULC"] = top["LULC_div_year"].fillna(top["LULC_jump_year"])
top["dist_agua_km"] = top["Distance_to_water"] / 1000
top["dist_umida_km"] = top["Distance_to_wetlands"] / 1000
top.to_csv("top10_perfil.csv", index=False, encoding="utf-8-sig")

# figura: SMD + importância RF
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.7))
ax = axes[0]
t = rel.sort_values("abs_smd", ascending=True).tail(10)
curto = {
    "Distance_to_wetlands": "Dist. áreas úmidas",
    "Distance_to_sand": "Dist. areia",
    "silt_000_030cm": "Silte",
    "elevation": "Elevação",
    "Distance_to_water": "Dist. água",
    "elev_stdev": "Desvio elevação",
    "roughness": "Rugosidade",
    "slope": "Declive",
    "Distance_to_rock": "Dist. rocha",
    "cti": "CTI",
}
t["curto"] = t.covariavel.map(curto).fillna(t.rotulo)
colors = [BLUE if v > 0 else ORANGE for v in t.smd]
ax.barh(t["curto"], t.smd, color=colors, height=0.62)
ax.axvline(0, color="#999999", lw=0.8)
ax.set_xlim(-0.85, 0.55)
ax.set_xlabel("SMD (suspeitos − não suspeitos)", fontsize=8.5)
ax.set_title("Diferença padronizada", fontsize=10.5, fontweight="bold", loc="left")
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.tick_params(labelsize=7.6)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)
for i, v in enumerate(t.smd):
    ax.text(v + (0.03 if v >= 0 else -0.03), i, f"{v:+.2f}",
            va="center", ha="left" if v >= 0 else "right",
            fontsize=7, color=INK2)

ax = axes[1]
ti = imp.head(10).sort_values()
ax.barh(ti.index, ti.values, color=BLUE, height=0.62)
ax.set_xlabel("Importância (Random Forest)", fontsize=8.5)
ax.set_title("Sinais mais importantes", fontsize=10.5, fontweight="bold", loc="left")
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.tick_params(labelsize=7.6)
for sp in ["top", "right"]:
    ax.spines[sp].set_visible(False)

fig.text(0.01, 0.01, "Modelo exploratório (RF, AUC CV = %.2f). Não implica causalidade." % auc,
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=[0, 0.03, 1, 1])
fig.savefig("relacoes_anomalias.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print("gerados: relacoes_covariaveis.csv, importancia_covariaveis.csv, top10_perfil.csv, relacoes_anomalias.png")
