"""
Exporta os 3.000 pontos para GeoJSON, pronto para subir como asset
de tabela no Earth Engine.

Saida:
  pontos_aleatorios_3000_asset.geojson
"""
import json
import pandas as pd

CSV = "anomalias_3000_enriquecido.csv"
OUT = "pontos_aleatorios_3000_asset.geojson"

df = pd.read_csv(CSV, encoding="utf-8-sig")


def q(s):
    return "" if pd.isna(s) else str(s)


def num(x):
    return None if pd.isna(x) else float(x)


def intv(x):
    return -1 if pd.isna(x) else int(x)


feats = []
for _, r in df.iterrows():
    fl = str(r["flags"]) if pd.notna(r["flags"]) else ""
    lulc = r.get("LULC_anom")
    if pd.isna(lulc):
        lulc = r.get("LULC_2024")
    props = {
        "pid": q(r["pid"]),
        "origem": q(r.get("origem", "")),
        "uf": q(r.get("uf", "")),
        "bioma": q(r.get("bioma", "")),
        "score": num(r["score"]),
        "max_div": num(r["max_div"]),
        "max_jump": num(r["max_jump"]),
        "div_year": intv(r.get("div_year")),
        "jump_year": intv(r.get("jump_year")),
        "jump_col": q(r.get("jump_col", "")),
        "lulc": intv(lulc),
        "sus": 1 if any(k in fl for k in
                        ["divergência", "salto", "zero", "uso mascarado"]) else 0,
        "div": 1 if "divergência" in fl else 0,
        "jump": 1 if "salto" in fl else 0,
        "zero": 1 if (not pd.isna(r["n_zero"]) and r["n_zero"] > 0) else 0,
        "uso": 1 if (not pd.isna(r["n_mask"]) and r["n_mask"] > 0) else 0,
        "l11": 1 if (r.get("LULC_div_year") == 11 or
                     r.get("LULC_jump_year") == 11) else 0,
    }
    feats.append({
        "type": "Feature",
        "geometry": {"type": "Point",
                     "coordinates": [round(float(r["lon"]), 6),
                                     round(float(r["lat"]), 6)]},
        "properties": props,
    })

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": feats}, f,
              ensure_ascii=False)
print("gerado:", OUT, "| pontos:", len(feats))
