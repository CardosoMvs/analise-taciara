"""
Extrai a LULC da coleção 11 (1985-2025) para os 10.000 pontos e grava
dados_brutos/pontos_aleatorios_10000_lulc_col11.csv.
"""
import time
import pandas as pd
import ee

ASSET = "projects/cardosomvs/assets/pontos_10000_lulc11"
OUT = "dados_brutos/pontos_aleatorios_10000_lulc_col11.csv"

ee.Initialize(project="cardosomvs")
pontos = ee.FeatureCollection(
    "projects/cardosomvs/assets/pontos_aleatorios_10000")
lulc = ee.Image(
    "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
    "mapbiomas_brazil_collection11_coverage_v3")

anos = list(range(1985, 2026))
bandas = [lulc.select(f"classification_{y}").rename(f"LULC11_{y}")
          for y in anos]
amostras = ee.Image.cat(bandas).reduceRegions(
    collection=pontos, reducer=ee.Reducer.first(), scale=30, tileScale=8)

task = ee.batch.Export.table.toAsset(
    collection=amostras,
    description="pontos_10000_lulc11",
    assetId=ASSET,
)
task.start()
print("task:", task.id, "| asset:", ASSET)
for i in range(90):
    st = task.status()
    print(i, st.get("state"))
    if st.get("state") in ("COMPLETED", "FAILED", "CANCELLED"):
        print(st)
        break
    time.sleep(10)

if task.status().get("state") != "COMPLETED":
    raise SystemExit("export não concluiu")

fc = ee.FeatureCollection(ASSET)
feats = fc.getInfo()["features"]
rows = []
for f in feats:
    p = f["properties"]
    row = {"pid": p.get("pid"), "lon": p.get("lon"), "lat": p.get("lat")}
    for y in anos:
        row[f"LULC11_{y}"] = p.get(f"LULC11_{y}")
    rows.append(row)
df = pd.DataFrame(rows)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print("gerado:", OUT, "| linhas:", len(df), "| colunas:", len(df.columns))
