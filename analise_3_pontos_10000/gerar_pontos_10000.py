"""
Sorteia 10.000 pontos dentro do território brasileiro.

Saída:
  pontos_aleatorios_10000.csv  (pid, lon, lat)
"""
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

N = 10000
SEED = 2026
SHP = "../comum/BR_Municipios_2025/BR_Municipios_2025.shp"
OUT = "data/pontos_aleatorios_10000.csv"

gdf = gpd.read_file(SHP)
brasil = gdf.geometry.union_all()
minx, miny, maxx, maxy = brasil.bounds

rng = np.random.default_rng(SEED)
xs, ys = [], []
tent = 0
while len(xs) < N:
    need = N - len(xs)
    bx = rng.uniform(minx, maxx, size=max(need * 2, 5000))
    by = rng.uniform(miny, maxy, size=max(need * 2, 5000))
    ok = shapely.contains_xy(brasil, bx, by)
    xs.extend(bx[ok].tolist())
    ys.extend(by[ok].tolist())
    tent += len(bx)

xs = np.array(xs[:N])
ys = np.array(ys[:N])
pids = ["P%05d" % (i + 1) for i in range(N)]

out = pd.DataFrame({"pid": pids,
                    "lon": np.round(xs, 6),
                    "lat": np.round(ys, 6)})
out.to_csv(OUT, index=False, encoding="utf-8-sig")
print("gerado:", OUT, "| pontos:", len(out), "| tentativas:", tent)
print(out.head().to_string(index=False))
