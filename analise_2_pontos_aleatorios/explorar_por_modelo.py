"""
Anomalias por modelo: C4a x Col3 e C4b x Col3 (3.000 pontos, 0-30 cm).

Para cada ponto e ano (1985-2024), compara C4a e C4b com a Col3.
Um ponto entra no grupo de um modelo quando |C4x - Col3| >= 20 t/ha
em pelo menos um ano e essa e a maior das duas diferencas (modelo
"dominante"). Pontos com zero ou uso mascarado ficam fora.

Saidas:
  anomalias_por_modelo_3000.csv   (por ponto)
  relacoes_por_modelo_3000.csv    (SMD por covariavel e modelo)
  importancia_por_modelo_3000.csv (Random Forest por modelo)
  resumo_por_modelo_3000.csv      (n, vies, ano, LULC 11, AUC)
  relacoes_anomalias_por_modelo_3000.png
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

THR = 20.0
INK = "#191919"; INK2 = "#666666"; GRID = "#e7e7e7"
C4A = "#f47230"; C4B = "#00b894"; SURFACE = "#ffffff"

d = pd.read_csv("pontos_aleatorios_3000_series.csv", encoding="utf-8-sig")
a = pd.read_csv("anomalias_3000_enriquecido.csv", encoding="utf-8-sig")
years = sorted(int(c.split("_")[1]) for c in d.columns
               if c.startswith("Col3_"))


def maxdiff(row, pref):
    best, yr, signed = 0.0, None, 0.0
    for y in years:
        try:
            c = float(row[f"Col3_{y}"])
            p = float(row[f"{pref}_{y}"])
        except (KeyError, TypeError, ValueError):
            continue
        if np.isnan(c) or np.isnan(p) or c <= 0 or p <= 0:
            continue
        dd = abs(p - c)
        if dd > best:
            best, yr, signed = dd, y, p - c
    return best, yr, signed


rows = []
for _, r in d.iterrows():
    ba, ya, sa = maxdiff(r, "C4a")
    bb, yb, sb = maxdiff(r, "C4b")
    rows.append([r["pid"], ba, ya, sa, bb, yb, sb])
m = pd.DataFrame(rows, columns=["pid", "max_abs_c4a", "ano_c4a",
                                "dif_c4a", "max_abs_c4b", "ano_c4b",
                                "dif_c4b"])
d = d.merge(m, on="pid").merge(a[["pid", "n_zero", "n_mask"]], on="pid")
d["ano_c4a"] = d["ano_c4a"].astype("Int64")
d["ano_c4b"] = d["ano_c4b"].astype("Int64")

valid = d[(d["n_zero"] == 0) & (d["n_mask"] == 0)].copy()
valid["grupo"] = "estavel"
valid.loc[(valid["max_abs_c4a"] >= THR) &
          (valid["max_abs_c4a"] >= valid["max_abs_c4b"]), "grupo"] = "C4a"
valid.loc[(valid["max_abs_c4b"] >= THR) &
          (valid["max_abs_c4b"] > valid["max_abs_c4a"]), "grupo"] = "C4b"

valid["LULC_ano_c4a"] = [
    valid.loc[i, f"LULC_{int(y)}"] if pd.notna(y) else np.nan
    for i, y in valid["ano_c4a"].items()
]
valid["LULC_ano_c4b"] = [
    valid.loc[i, f"LULC_{int(y)}"] if pd.notna(y) else np.nan
    for i, y in valid["ano_c4b"].items()
]
valid[["pid", "lon", "lat", "max_abs_c4a", "ano_c4a", "dif_c4a",
       "max_abs_c4b", "ano_c4b", "dif_c4b", "grupo",
       "LULC_ano_c4a", "LULC_ano_c4b"]].to_csv(
    "anomalias_por_modelo_3000.csv", index=False, encoding="utf-8-sig")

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
    "Distance_to_sand": "Dist. areia (m)",
    "Distance_to_rock": "Dist. rocha (m)",
    "Distance_to_water": "Dist. água (m)",
    "Distance_to_wetlands": "Dist. áreas úmidas (m)",
}

est = valid[valid["grupo"] == "estavel"]
rel_rows = []
for g in ("C4a", "C4b"):
    grp = valid[valid["grupo"] == g]
    for c in cont:
        x1 = grp[c].dropna()
        x0 = est[c].dropna()
        sd = np.sqrt((x1.var() + x0.var()) / 2)
        smd = (x1.mean() - x0.mean()) / sd if sd > 0 else np.nan
        try:
            p = mannwhitneyu(x1, x0, alternative="two-sided").pvalue
        except ValueError:
            p = np.nan
        rel_rows.append({
            "modelo": g, "covariavel": c, "rotulo": labels.get(c, c),
            "media_grupo": x1.mean(), "media_estavel": x0.mean(),
            "smd": smd, "p": p, "n_grupo": len(x1), "n_estavel": len(x0),
        })
rel = pd.DataFrame(rel_rows)
rel["abs_smd"] = rel["smd"].abs()
rel.sort_values(["modelo", "abs_smd"], ascending=[True, False]).to_csv(
    "relacoes_por_modelo_3000.csv", index=False, encoding="utf-8-sig")

# LULC 11 no ano do pico (grupo) e em qualquer ano (todos, para o RF)
valid["lulc11_algum"] = [
    int(any(valid.loc[i, f"LULC_{y}"] == 11 for y in years))
    for i in valid.index
]
valid["lulc24_algum"] = [
    int(any(valid.loc[i, f"LULC_{y}"] == 24 for y in years))
    for i in valid.index
]
valid["lulc30_algum"] = [
    int(any(valid.loc[i, f"LULC_{y}"] == 30 for y in years))
    for i in valid.index
]

bios = ["Amazonia", "Caatinga", "Cerrado", "Mata_Atlantica", "Pampa", "Pantanal"]
koppen = [c for c in valid.columns if c.startswith("koppen_")]
imp_rows, resumo = [], []
for g in ("C4a", "C4b"):
    vv = valid[valid["grupo"].isin([g, "estavel"])].copy()
    X = vv[cont + bios + koppen + ["textural_group_000_030cm"]].copy()
    X["LULC 11"] = vv["lulc11_algum"]
    X["LULC 24"] = vv["lulc24_algum"]
    X["LULC 30"] = vv["lulc30_algum"]
    X = X.fillna(X.median(numeric_only=True))
    y = (vv["grupo"] == g).astype(int)
    rf = RandomForestClassifier(n_estimators=500, min_samples_leaf=5,
                                class_weight="balanced", random_state=42,
                                n_jobs=-1)
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    pred = cross_val_predict(rf, X, y, cv=cv, method="predict_proba")[:, 1]
    auc = roc_auc_score(y, pred)
    rf.fit(X, y)
    imp = pd.Series(rf.feature_importances_, index=X.columns).sort_values(
        ascending=False)
    for feat, val in imp.items():
        imp_rows.append({"modelo": g, "variavel": feat, "importancia": val})
    grp = valid[valid["grupo"] == g]
    ano = int(grp["ano_c4a" if g == "C4a" else "ano_c4b"].median())
    lulc_col = "LULC_ano_c4a" if g == "C4a" else "LULC_ano_c4b"
    l11 = int((grp[lulc_col] == 11).sum())
    resumo.append({
        "modelo": g, "n": len(grp),
        "pct_validos": 100 * len(grp) / len(valid),
        "vies_medio": grp["dif_c4a" if g == "C4a" else "dif_c4b"].mean(),
        "ano_mediano": ano,
        "lulc11_pico_n": l11,
        "lulc11_pico_pct": 100 * l11 / len(grp),
        "auc": auc,
        "top1": imp.index[0], "top2": imp.index[1], "top3": imp.index[2],
    })

pd.DataFrame(imp_rows).to_csv("importancia_por_modelo_3000.csv",
                              index=False, encoding="utf-8-sig")
res = pd.DataFrame(resumo)
res.to_csv("resumo_por_modelo_3000.csv", index=False, encoding="utf-8-sig")

# contagens de qualquer desvio >= 20, para o subtítulo do slide
any_a = int((valid["max_abs_c4a"] >= THR).sum())
any_b = int((valid["max_abs_c4b"] >= THR).sum())
both = int(((valid["max_abs_c4a"] >= THR) &
            (valid["max_abs_c4b"] >= THR)).sum())
print("validos:", len(valid), "| C4a>=20:", any_a, "| C4b>=20:", any_b,
      "| ambos:", both, "| só C4b:", any_b - both)
print(res.round(2).to_string(index=False))

# figura: SMD por modelo
short = {
    "Distance_to_wetlands": "Dist. áreas úmidas",
    "Distance_to_sand": "Dist. areia",
    "Distance_to_water": "Dist. água",
    "silt_000_030cm": "Silte",
    "elevation": "Elevação",
    "elev_stdev": "Desvio elevação",
    "roughness": "Rugosidade",
    "slope": "Declive",
    "cti": "CTI",
    "clay_000_030cm": "Argila",
    "sand_000_030cm": "Areia",
    "spi": "SPI",
    "Blacksoil_Prob_Corrigida": "Blacksoil",
    "Distance_to_rock": "Dist. rocha",
}
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.2), sharex=True)
for ax, g, cor in zip(axes, ("C4a", "C4b"), (C4A, C4B)):
    t = rel[rel["modelo"] == g].sort_values("abs_smd", ascending=True).tail(8)
    nomes = [short.get(c, c) for c in t["covariavel"]]
    ax.barh(nomes, t["smd"], color=cor, height=0.62)
    ax.axvline(0, color="#999999", lw=0.8)
    ax.set_xlim(-1.2, 0.7)
    ax.set_title("%s × Col3 · n = %d" % (g, int((valid["grupo"] == g).sum())),
                 fontsize=11.5, fontweight="bold", loc="left")
    ax.set_xlabel("SMD (%s − estáveis)" % g, fontsize=9.2)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.tick_params(labelsize=9.0)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    for i, v in enumerate(t["smd"]):
        ax.text(v + (0.025 if v >= 0 else -0.025), i, "%+.2f" % v,
                va="center", ha="left" if v >= 0 else "right",
                fontsize=8.0, color=INK2)
fig.text(0.01, 0.01,
         "Limiar |C4x − Col3| ≥ 20 t/ha em ao menos um ano · "
         "referência = pontos estáveis (n = %d) · sem zerados/mascarados."
         % len(est), fontsize=8.0, color=INK2)
fig.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig("relacoes_anomalias_por_modelo_3000.png", dpi=220,
            bbox_inches="tight")
plt.close(fig)
print("figura: relacoes_anomalias_por_modelo_3000.png")
