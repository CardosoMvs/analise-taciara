"""Cria o asset de pontos dos 10.000 (pid, lon, lat)."""
import time
import pandas as pd
import ee

ASSET = "projects/cardosomvs/assets/pontos_aleatorios_10000"
CSV = "data/pontos_aleatorios_10000.csv"

ee.Initialize(project="cardosomvs")
df = pd.read_csv(CSV, encoding="utf-8-sig")
feats = [
    ee.Feature(ee.Geometry.Point([float(r["lon"]), float(r["lat"])]),
               {"pid": str(r["pid"]), "lon": float(r["lon"]),
                "lat": float(r["lat"])})
    for _, r in df.iterrows()
]
fc = ee.FeatureCollection(feats)
task = ee.batch.Export.table.toAsset(
    collection=fc,
    description="pontos_aleatorios_10000_asset",
    assetId=ASSET,
)
task.start()
print("task:", task.id, "| asset:", ASSET)

for i in range(60):
    st = task.status()
    print(i, st.get("state"))
    if st.get("state") in ("COMPLETED", "FAILED", "CANCELLED"):
        print(st)
        break
    time.sleep(10)
