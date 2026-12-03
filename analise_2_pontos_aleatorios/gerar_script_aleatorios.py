"""
Gera script_aleatorios_1500.js:
- base: script_pontos_0_30.js (mesmo pipeline de treino C4a/C4b)
- 1.500 pontos aleatórios embutidos
- extrai Col3, C4a, C4b e LULC de 1985 a 2025
- exporta CSV largo + asset de pontos
"""
import io
import sys
import pandas as pd

BASE = "../analise_1_pontos_comparacao/script_pontos_0_30.js"
PTS = sys.argv[1] if len(sys.argv) > 1 else "pontos_aleatorios_1500.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "script_aleatorios_1500.js"
PREFIX = sys.argv[3] if len(sys.argv) > 3 else "pontos_aleatorios_1500"

with io.open(BASE, "r", encoding="utf-8") as f:
    linhas = f.readlines()

corte = None
for i, linha in enumerate(linhas):
    if "PONTOS DE CAMPO 0-30" in linha:
        corte = i - 1 if linhas[i - 1].strip().startswith("// =") else i
        break
if corte is None:
    raise SystemExit("marcador de pontos não encontrado")

base = "".join(linhas[:corte]).rstrip() + "\n"

df = pd.read_csv(PTS, encoding="utf-8-sig")
arr = df[["lon", "lat", "pid"]].values.tolist()

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(base)
    f.write("\n// ===========================================================================\n")
    f.write("// 1.500 PONTOS ALEATÓRIOS NO BRASIL (embutidos)\n")
    f.write("// [longitude, latitude, pid]\n")
    f.write("// ===========================================================================\n")
    f.write("var PONTOS = [\n")
    for i, (lon, lat, pid) in enumerate(arr):
        f.write(f'[{lon:.6f},{lat:.6f},"{pid}"]')
        f.write(",\n" if i < len(arr) - 1 else "\n")
    f.write("];\n")
    f.write(r"""
// ===========================================================================
// AMOSTRAGEM DAS SÉRIES 1985–2025 NOS 1500 PONTOS
// ===========================================================================
var pontos = ee.FeatureCollection(PONTOS.map(function(p) {
  return ee.Feature(ee.Geometry.Point([p[0], p[1]]), {
    pid: p[2],
    lon: p[0],
    lat: p[1]
  });
}));

var years_col3 = [];
for (var yy = 1985; yy <= 2024; yy++) { years_col3.push(yy); }

var col3Bands = years_col3.map(function(y) {
  return col3_carbon_masked.select('carbon_' + y).rename('Col3_' + y);
});
var c4aBands = years.map(function(y) {
  return soc_qmap_t_ha_masked.select('prediction_' + y).rename('C4a_' + y);
});
var c4bBands = years.map(function(y) {
  return soc_qmap_t_ha_c4b_masked.select('prediction_' + y).rename('C4b_' + y);
});
var lulcBands = years.map(function(y) {
  return lulc.select('classification_' + y).rename('LULC_' + y);
});
var textura = static_image.select([
  'sand_000_030cm', 'silt_000_030cm', 'clay_000_030cm'
]).addBands(col3_texture.select('textural_group_000_030cm'));

var txtClass = ee.Image(
  'projects/mapbiomas-brazil/assets/SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_class_image_final'
).select('textural_class_000_030cm');
var txtSub = ee.Image(
  'projects/mapbiomas-brazil/assets/SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_subgroup_image'
).select('textural_subgroup_000_030cm');

// outras covariáveis para contextualizar o carbono
var desejadas = [
  'elevation', 'slope', 'cti', 'spi', 'eastness', 'northness',
  'roughness', 'elev_stdev', 'convergence', 'dev_magnitude', 'dev_scale',
  'cross_sectional', 'longitudinal_curvature',
  'Blacksoil_Prob_Corrigida', 'PSEUDOROCK_FLAG', 'PSEUDOSAND_FLAG',
  'Distance_to_sand', 'Distance_to_rock', 'Distance_to_water', 'Distance_to_wetlands',
  'koppen_l1_A', 'koppen_l2_Af', 'koppen_l2_Am', 'koppen_l2_As', 'koppen_l2_Aw',
  'koppen_l3_Bsh', 'koppen_l1_C', 'koppen_l2_Cf', 'koppen_l3_Cfa', 'koppen_l3_Cfb',
  'koppen_l2_Cw', 'koppen_l3_Cwa', 'koppen_l3_Cwb',
  'Amazonia', 'Caatinga', 'Cerrado', 'Mata_Atlantica', 'Pampa', 'Pantanal',
  'Genosoil_Candidate', 'agriculture-mask', 'forest-mask'
];
var disp = static_image.bandNames().getInfo();
var sel = desejadas.filter(function(b) { return disp.indexOf(b) >= 0; });
print('Covariáveis encontradas:', sel);
print('Covariáveis ausentes:', desejadas.filter(function(b) { return disp.indexOf(b) < 0; }));
var covars = static_image.select(sel);

var extras = ee.Image.cat([textura, txtClass, txtSub, covars]);
var stack = ee.Image.cat(
  col3Bands.concat(c4aBands).concat(c4bBands).concat(lulcBands).concat([extras])
);

var amostras = stack.reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 4
});

print('Pontos:', pontos.size());
print('Amostras:', amostras.size());
print('Exemplo:', amostras.limit(3));

var selectors = ['pid', 'lon', 'lat'];
years_col3.forEach(function(y) { selectors.push('Col3_' + y); });
years.forEach(function(y) {
  selectors.push('C4a_' + y);
  selectors.push('C4b_' + y);
  selectors.push('LULC_' + y);
});
['sand_000_030cm', 'silt_000_030cm', 'clay_000_030cm',
 'textural_group_000_030cm', 'textural_class_000_030cm',
 'textural_subgroup_000_030cm'].forEach(function(b) {
  if (selectors.indexOf(b) < 0) { selectors.push(b); }
});
sel.forEach(function(b) {
  if (selectors.indexOf(b) < 0) { selectors.push(b); }
});

Export.table.toDrive({
  collection: amostras,
  description: 'pontos_aleatorios_1500_series',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_1500_series',
  fileFormat: 'CSV',
  selectors: selectors
});

Export.table.toAsset({
  collection: pontos,
  description: 'pontos_aleatorios_1500_asset',
  assetId: 'projects/cardosomvs/assets/pontos_aleatorios_1500'
});
""")

with io.open(OUT, "r", encoding="utf-8") as f:
    conteudo = f.read()
conteudo = conteudo.replace("pontos_aleatorios_1500", PREFIX)
with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(conteudo)

print("gerado:", OUT)
