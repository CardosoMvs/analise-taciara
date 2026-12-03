"""
Gera script_textura_aleatorios.js:
- usa o mesmo módulo de covariáveis do script.js
- amostra sand/silt/clay 0-30 cm + grupo/classe/subgrupo textural
- nos 1.500 pontos aleatórios
- exporta pontos_aleatorios_1500_textura.csv
"""
import io
import pandas as pd

PTS = "pontos_aleatorios_1500.csv"
OUT = "script_textura_aleatorios.js"

df = pd.read_csv(PTS, encoding="utf-8-sig")
arr = df[["lon", "lat", "pid"]].values.tolist()

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write("""// ===========================================================================
// GRANULOMETRIA NOS 1.500 PONTOS ALEATÓRIOS
// Usa o mesmo módulo de covariáveis do script.js.
// ===========================================================================

var PONTOS = [
""")
    for i, (lon, lat, pid) in enumerate(arr):
        f.write(f'[{lon:.6f},{lat:.6f},"{pid}"]')
        f.write(",\n" if i < len(arr) - 1 else "\n")
    f.write("""];

var pontos = ee.FeatureCollection(PONTOS.map(function(p) {
  return ee.Feature(ee.Geometry.Point([p[0], p[1]]), {
    pid: p[2], lon: p[0], lat: p[1]
  });
}));

var covariatesModule = require(
  'users/taciaraz/mapbiomas_solo:collection4/carbon/0_covariate_source'
);
var static_image = covariatesModule.static_covariates();
print('Bandas disponíveis no módulo:', static_image.bandNames());

// granulometria 0-30 cm vinda do módulo
var textura = static_image.select([
  'sand_000_030cm',
  'silt_000_030cm',
  'clay_000_030cm'
]);

// classes texturais 0-30 cm
var grupo = ee.Image(
  'projects/mapbiomas-brazil/assets/SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_group_image'
).select('textural_group_000_030cm');
var classe = ee.Image(
  'projects/mapbiomas-brazil/assets/SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_class_image_final'
).select('textural_class_000_030cm');
var subgrupo = ee.Image(
  'projects/mapbiomas-brazil/assets/SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_subgroup_image'
).select('textural_subgroup_000_030cm');

var stack = ee.Image.cat([textura, grupo, classe, subgrupo]);
print('Bandas de saída:', stack.bandNames());

var amostras = stack.reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 4
});

print('Pontos:', pontos.size());
print('Amostras:', amostras.size());
print('Exemplo:', amostras.limit(5));

Export.table.toDrive({
  collection: amostras,
  description: 'pontos_aleatorios_1500_textura',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_1500_textura',
  fileFormat: 'CSV',
  selectors: [
    'pid', 'lon', 'lat',
    'sand_000_030cm', 'silt_000_030cm', 'clay_000_030cm',
    'textural_group_000_030cm',
    'textural_class_000_030cm',
    'textural_subgroup_000_030cm'
  ]
});
""")

print("gerado:", OUT)
