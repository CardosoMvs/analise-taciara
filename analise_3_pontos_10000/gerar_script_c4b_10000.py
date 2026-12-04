"""Gera script_c4b_10000.js: exporta somente C4b (1985-2025) nos 10 mil."""
import io

BASE = "../analise_1_pontos_comparacao/script_pontos_0_30.js"
OUT = "script_c4b_10000.js"

linhas = io.open(BASE, encoding="utf-8").readlines()
corte = None
for i, linha in enumerate(linhas):
    if "PONTOS DE CAMPO 0-30" in linha:
        corte = i - 1 if linhas[i - 1].strip().startswith("// =") else i
        break
if corte is None:
    raise SystemExit("marcador não encontrado")

base = "".join(linhas[:corte]).rstrip() + "\n"
base = base.replace(
    "var col3_texture = ee.Image('projects/mapbiomas-brazil/assets/"
    "SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_group_image');",
    "var col3_texture = ee.ImageCollection('projects/mapbiomas-brazil/assets/"
    "SOIL/RESULTS/collection4/psd/final/"
    "mapbiomas_soil_collection4_textural_group_final').mosaic();")

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(base)
    f.write(r"""
// ===========================================================================
// C4b — 10.000 PONTOS
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

var c4bBands = years.map(function(y) {
  return soc_qmap_t_ha_c4b_masked.select('prediction_' + y)
    .rename('C4b_' + y).toFloat();
});
var amostras = ee.Image.cat(c4bBands).reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 8
});
var selectors = ['pid', 'lon', 'lat'];
years.forEach(function(y) { selectors.push('C4b_' + y); });

Export.table.toDrive({
  collection: amostras,
  description: 'pontos_10000_c4b',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_10000_c4b',
  fileFormat: 'CSV',
  selectors: selectors
});
print('Export C4b | anos:', years.length);
""")

print("gerado:", OUT)
