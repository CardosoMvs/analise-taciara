"""Gera data/brasil.geojson (FeatureCollection) para o mapa do explorador."""
import json
import geopandas as gpd
from shapely.geometry import mapping

SHP = "../comum/BR_Municipios_2025/BR_Municipios_2025.shp"
OUT = "data/brasil.geojson"

gdf = gpd.read_file(SHP)
brasil = gdf.geometry.union_all().simplify(0.03, preserve_topology=True)
fc = {
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "properties": {"name": "Brasil"},
        "geometry": mapping(brasil),
    }],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(fc, f, ensure_ascii=False, separators=(",", ":"))
print("gerado:", OUT)
