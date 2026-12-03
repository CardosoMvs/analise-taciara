"""
Cria o asset de tabela com os 3.000 pontos, sem precisar de GCS:
monta a FeatureCollection no Python e exporta com Export.table.toAsset.

Asset:
  projects/cardosomvs/assets/pontos_aleatorios_3000_analise2
"""
import time
import pandas as pd
import ee

ASSET = "projects/cardosomvs/assets/pontos_aleatorios_3000_analise2"
CSV = "anomalias_3000_enriquecido.csv"

ee.Initialize(project="cardosomvs")
df = pd.read_csv(CSV, encoding="utf-8-sig")


def q(s):
    return "" if pd.isna(s) else str(s)


def num(x):
    return -1.0 if pd.isna(x) else float(x)


def intv(x):
    return -1 if pd.isna(x) else int(x)


feats = []
for _, r in df.iterrows():
    fl = str(r["flags"]) if pd.notna(r["flags"]) else ""
    lulc = r.get("LULC_anom")
    if pd.isna(lulc):
        lulc = r.get("LULC_2024")
    feats.append(ee.Feature(
        ee.Geometry.Point([float(r["lon"]), float(r["lat"])]),
        {
            "pid": q(r["pid"]),
            "origem": q(r.get("origem", "")),
            "uf": q(r.get("uf", "")),
            "bioma": q(r.get("bioma", "")),
            "score": float(r["score"]),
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
        }))

fc = ee.FeatureCollection(feats)
task = ee.batch.Export.table.toAsset(
    collection=fc,
    description="pontos_aleatorios_3000_analise2",
    assetId=ASSET,
)
task.start()
print("task:", task.id)
print("asset:", ASSET)

for i in range(60):
    st = task.status()
    state = st.get("state")
    print(i, state)
    if state in ("COMPLETED", "FAILED", "CANCELLED"):
        print(st)
        break
    time.sleep(10)
