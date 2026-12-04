"""
Prepara o JSON do explorador HTML a partir da série de pontos.

Uso:
  python preparar_dados_html.py [SERIES_CSV] [ANOMALIAS_CSV] [OUT_JSON]

Padrão: 3000 pontos da análise 2.
Para os 10.000, rode depois de baixar o CSV do GEE:
  python preparar_dados_html.py pontos_aleatorios_10000_series.csv \
      anomalias_10000.csv data/pontos.json
O CSV de anomalias é opcional; sem ele, as flags são calculadas da série.
"""
import json
import sys
import numpy as np
import pandas as pd
import geopandas as gpd

SERIES = sys.argv[1] if len(sys.argv) > 1 else \
    "data/pontos_aleatorios_10000_series.csv"
ANOM = sys.argv[2] if len(sys.argv) > 2 else \
    "data/anomalias_10000.csv"
OUT = sys.argv[3] if len(sys.argv) > 3 else "data/pontos.json"

YEARS = list(range(1985, 2026))

COLECOES = [
    ("Col1", "Col1", "#8e44ad"),
    ("Col2", "Col2", "#257de0"),
    ("Col21", "Col2.1", "#00a65a"),
    ("Col3", "Col3", "#e67e22"),
    ("C4a", "C4a", "#f47230"),
    ("C4b", "C4b", "#e91e63"),
]
CATS = [
    ("sus", "Suspeitos", "#d03535"),
    ("div", "Divergências", "#257de0"),
    ("jump", "Saltos ≥20", "#f47230"),
    ("zero", "Zeros", "#6a4ce2"),
    ("uso", "Uso mascarado", "#ee7fac"),
    ("l11", "LULC 11", "#00b894"),
    ("n11sus", "Suspeitos fora LULC11", "#b03060"),
    ("n11div", "Divergências fora LULC11", "#6a3d9a"),
    ("n11jump", "Saltos fora LULC11", "#e07b00"),
    ("n11l11", "LULC11 pontual fora", "#1f8d49"),
]
LULC_COLECOES = [
    ("LULC71", "LULC Col1 (7.1)", 1985, 2021),
    ("LULC9", "LULC Col2/2.1 (9)", 1985, 2023),
    ("LULC101", "LULC Col3 (10.1)", 1985, 2024),
    ("LULC11", "LULC C4b (11)", 1985, 2025),
]

COV = [
    ("sand_000_030cm", "Areia 0–30 (%)"),
    ("silt_000_030cm", "Silte 0–30 (%)"),
    ("clay_000_030cm", "Argila 0–30 (%)"),
    ("textural_group_000_030cm", "Grupo textural"),
    ("elevation", "Elevação (m)"),
    ("slope", "Declive (%)"),
    ("cti", "CTI"),
    ("spi", "SPI"),
    ("roughness", "Rugosidade"),
    ("elev_stdev", "Desvio da elevação"),
    ("Blacksoil_Prob_Corrigida", "Blacksoil"),
    ("Distance_to_sand", "Dist. areia (km)"),
    ("Distance_to_rock", "Dist. rocha (km)"),
    ("Distance_to_water", "Dist. água (km)"),
    ("Distance_to_wetlands", "Dist. áreas úmidas (km)"),
]

d = pd.read_csv(SERIES, encoding="utf-8-sig")
if ANOM:
    try:
        a = pd.read_csv(ANOM, encoding="utf-8-sig")
        keep = [c for c in ["pid", "uf", "bioma", "flags", "score", "max_div",
                            "max_jump", "div_year", "jump_year", "jump_col",
                            "n_zero", "n_mask", "LULC_2024", "LULC_anom",
                            "LULC_div_year", "LULC_jump_year"] if c in a.columns]
        d = d.merge(a[keep], on="pid", how="left", suffixes=("", "_a"))
    except Exception as e:
        print("Sem CSV de anomalias:", e)

# UF/bioma faltantes (caso dos 10 mil): junta pela coordenada
if "uf" not in d.columns:
    d["uf"] = np.nan
if "bioma" not in d.columns:
    d["bioma"] = np.nan


def spatial_field(shp, field):
    gdf = gpd.GeoDataFrame(
        d[["pid"]].copy(),
        geometry=gpd.points_from_xy(d["lon"], d["lat"]),
        crs=4326)
    layer = gpd.read_file(shp).to_crs(4326)[[field, "geometry"]]
    j = gpd.sjoin(gdf, layer, how="left", predicate="intersects")
    j = j.drop_duplicates("pid")
    return j.set_index("pid")[field]


try:
    if d["uf"].isna().any() or (d["uf"].fillna("").astype(str).str.strip() == "").any():
        d["uf"] = d["uf"].fillna(d["pid"].map(spatial_field(
            "../comum/BR_Municipios_2025/BR_Municipios_2025.shp", "SIGLA_UF")))
except Exception as e:
    print("Aviso UF:", e)

try:
    if d["bioma"].isna().any() or (d["bioma"].fillna("").astype(str).str.strip() == "").any():
        d["bioma"] = d["bioma"].fillna(d["pid"].map(spatial_field(
            "../comum/2025_Biomas-e-Sistema-Costeiro-Marinho-do-Brasil-1-250000_shp/"
            "lml_bioma_e250k_v20250911_A.shp", "NM_BIOMA")))
except Exception as e:
    print("Aviso bioma:", e)

# listas fora LULC11
def pidset(path):
    try:
        return set(pd.read_csv(path, encoding="utf-8-sig")["pid"].astype(str))
    except Exception:
        return set()

N11 = {
    "n11sus": pidset("../analise_2_pontos_aleatorios/top20_suspeitos_nao11.csv"),
    "n11div": pidset("../analise_2_pontos_aleatorios/top20_divergencias_nao11.csv"),
    "n11jump": pidset("../analise_2_pontos_aleatorios/top20_saltos_nao11.csv"),
    "n11l11": pidset("../analise_2_pontos_aleatorios/top20_lulc11_nao11.csv"),
}

# coleções presentes
colecoes = []
for pref, label, cor in COLECOES:
    if any(("%s_%d" % (pref, y)) in d.columns for y in YEARS):
        colecoes.append({"id": pref, "label": label, "cor": cor})

# se não houver CSV de anomalias, calcula o básico
def fnum(x):
    try:
        return float(x)
    except Exception:
        return np.nan

if "flags" not in d.columns:
    d["flags"] = ""

pontos = []
for _, r in d.iterrows():
    flags = "" if pd.isna(r.get("flags")) else str(r.get("flags"))
    n_zero = 0 if pd.isna(r.get("n_zero")) else int(r.get("n_zero"))
    n_mask = 0 if pd.isna(r.get("n_mask")) else int(r.get("n_mask"))
    lulc_div = r.get("LULC_div_year")
    lulc_jump = r.get("LULC_jump_year")
    l11 = (lulc_div == 11) or (lulc_jump == 11)

    cats = []
    if any(k in flags for k in ["divergência", "salto", "zero", "uso mascarado"]):
        cats.append("sus")
    if "divergência" in flags:
        cats.append("div")
    if "salto" in flags or (not pd.isna(r.get("max_jump")) and r.get("max_jump") >= 20):
        cats.append("jump")
    if n_zero > 0:
        cats.append("zero")
    if n_mask > 0:
        cats.append("uso")
    if l11:
        cats.append("l11")
    pid = str(r["pid"])
    for k, s in N11.items():
        if pid in s:
            cats.append(k)

    lulc_series = {}
    for lid, _, _, _ in LULC_COLECOES:
        if any(("%s_%d" % (lid, y)) in d.columns for y in YEARS):
            vals = []
            for y in YEARS:
                v = r.get("%s_%d" % (lid, y))
                vals.append(None if pd.isna(v) else int(v))
            lulc_series[lid] = vals

    series = {}
    for c in colecoes:
        pref = c["id"]
        vals = []
        for y in YEARS:
            col = "%s_%d" % (pref, y)
            v = r.get(col) if col in d.columns else np.nan
            vals.append(None if pd.isna(v) else round(float(v), 1))
        series[pref] = vals

    cov = {}
    for key, _ in COV:
        v = r.get(key) if key in d.columns else np.nan
        if pd.isna(v):
            continue
        v = float(v)
        if key.startswith("Distance_to_"):
            v = round(v / 1000.0, 2)
        else:
            v = round(v, 2)
        cov[key] = v

    pontos.append({
        "pid": pid,
        "lon": round(float(r["lon"]), 6),
        "lat": round(float(r["lat"]), 6),
        "uf": "" if pd.isna(r.get("uf")) else str(r.get("uf")),
        "bioma": "" if pd.isna(r.get("bioma")) else str(r.get("bioma")),
        "origem": "" if pd.isna(r.get("origem")) else str(r.get("origem")),
        "score": None if pd.isna(r.get("score")) else round(float(r.get("score")), 2),
        "max_div": None if pd.isna(r.get("max_div")) else round(float(r.get("max_div")), 1),
        "max_jump": None if pd.isna(r.get("max_jump")) else round(float(r.get("max_jump")), 1),
        "div_year": None if pd.isna(r.get("div_year")) else int(r.get("div_year")),
        "jump_year": None if pd.isna(r.get("jump_year")) else int(r.get("jump_year")),
        "jump_col": "" if pd.isna(r.get("jump_col")) else str(r.get("jump_col")),
        "lulc": None if pd.isna(
            r.get("LULC_anom") if not pd.isna(r.get("LULC_anom")) else r.get("LULC_2024")
        ) else int(
            r.get("LULC_anom") if not pd.isna(r.get("LULC_anom")) else r.get("LULC_2024")
        ),
        "cats": cats,
        "cov": cov,
        "series": series,
        "lulc_series": lulc_series,
    })

presentes = {c for p in pontos for c in p["cats"]}
CORE = {"sus", "div", "jump", "zero", "uso", "l11"}
cats_meta = [c for c in CATS if c[0] in presentes or c[0] in CORE]

meta = {
    "n": len(pontos),
    "anos": YEARS,
    "colecoes": colecoes,
    "categorias": [{"id": i, "label": l, "cor": c} for i, l, c in cats_meta],
    "covariaveis": [{"id": k, "label": l} for k, l in COV],
    "lulc_colecoes": [{"id": i, "label": l} for i, l, a, b in LULC_COLECOES],
    "fonte": SERIES.split("/")[-1],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"meta": meta, "pontos": pontos}, f, ensure_ascii=False,
              separators=(",", ":"))
print("gerado:", OUT, "| pontos:", len(pontos),
      "| coleções:", [c["id"] for c in colecoes])
