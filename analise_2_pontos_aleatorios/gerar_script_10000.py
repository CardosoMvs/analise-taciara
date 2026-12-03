"""
Gera script_aleatorios_10000.js:
- base: script_pontos_0_30.js (mesmo pipeline C4a/C4b)
- 10.000 pontos aleatórios embutidos
- extrai:
  Col1 1985-2021 (prediction_)
  Col2 1985-2023 (prediction_)
  Col2.1 1985-2023 (carbon_, se o asset estiver acessível)
  Col3 1985-2024 (carbon_)
  C4a/C4b 1985-2025 (prediction_)
  LULC 1985-2025
  NDVI/EVI2 1985-2025 (covariáveis dinâmicas)
  covariáveis estáticas
- exporta CSV largo para o Drive e asset de pontos
"""
import io
import sys
import pandas as pd

BASE = "../analise_1_pontos_comparacao/script_pontos_0_30.js"
PTS = sys.argv[1] if len(sys.argv) > 1 else "pontos_aleatorios_10000.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "script_aleatorios_10000.js"
PREFIX = sys.argv[3] if len(sys.argv) > 3 else "pontos_aleatorios_10000"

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
    f.write("// 10.000 PONTOS ALEATÓRIOS NO BRASIL (embutidos)\n")
    f.write("// [longitude, latitude, pid]\n")
    f.write("// ===========================================================================\n")
    f.write("var PONTOS = [\n")
    for i, (lon, lat, pid) in enumerate(arr):
        f.write(f'[{lon:.6f},{lat:.6f},"{pid}"]')
        f.write(",\n" if i < len(arr) - 1 else "\n")
    f.write("];\n")
    f.write(r"""
// ===========================================================================
// AMOSTRAGEM DAS SÉRIES 1985–2025 NOS 10.000 PONTOS
// ===========================================================================
var pontos = ee.FeatureCollection(PONTOS.map(function(p) {
  return ee.Feature(ee.Geometry.Point([p[0], p[1]]), {
    pid: p[2], lon: p[0], lat: p[1]
  });
}));

var years_col3 = [];
for (var yy = 1985; yy <= 2024; yy++) { years_col3.push(yy); }

// Coleções antigas
var col1 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/soil/collection1/' +
  'mapbiomas_soil_collection1_soil_organic_carbon_0_30cm_t_ha_v1');
var col2 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/soil/collection2/' +
  'mapbiomas_soil_collection2_soc_t_ha_000_030cm');

var COL21_ID =
  'projects/mapbiomas-public/assets/brazil/soil/collection2_1/' +
  'mapbiomas_brazil_collection21_soil_carbon_v3';
var USAR_COL21 = true;
try {
  ee.Image(COL21_ID).bandNames().getInfo();
} catch (e) {
  USAR_COL21 = false;
  print('AVISO: Col2.1 indisponível — ' + e);
}
var col21 = USAR_COL21 ? ee.Image(COL21_ID) : null;

var col1Bands = [];
for (var y1 = 1985; y1 <= 2021; y1++) {
  col1Bands.push(col1.select('prediction_' + y1).rename('Col1_' + y1));
}

var col2Bands = [];
for (var y2 = 1985; y2 <= 2023; y2++) {
  col2Bands.push(col2.select('prediction_' + y2).rename('Col2_' + y2));
}

var col21Bands = [];
if (USAR_COL21) {
  for (var y21 = 1985; y21 <= 2023; y21++) {
    col21Bands.push(col21.select('carbon_' + y21).rename('Col21_' + y21));
  }
}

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

// Covariáveis dinâmicas: NDVI e EVI2 por ano
var dynYears = [];
for (var yd = 1985; yd <= 2025; yd++) { dynYears.push(yd); }
var dynBands = dynYears.map(function(y) {
  var im = dynamic_images.filter(ee.Filter.eq('year', y)).first();
  return im.select('mb_ndvi_median_decay').rename('NDVI_' + y)
    .addBands(im.select('mb_evi2_median_decay').rename('EVI2_' + y));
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
  col1Bands.concat(col2Bands).concat(col21Bands)
    .concat(col3Bands).concat(c4aBands).concat(c4bBands)
    .concat(lulcBands).concat(dynBands).concat([extras])
);

var amostras = stack.reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 8
});

print('Pontos:', pontos.size());
print('Amostras:', amostras.size());
print('Col2.1 ativa?', USAR_COL21);
print('Exemplo:', amostras.limit(2));

var selectors = ['pid', 'lon', 'lat'];
for (var a = 1985; a <= 2021; a++) { selectors.push('Col1_' + a); }
for (var b = 1985; b <= 2023; b++) {
  selectors.push('Col2_' + b);
  if (USAR_COL21) { selectors.push('Col21_' + b); }
}
for (var c = 1985; c <= 2024; c++) { selectors.push('Col3_' + c); }
years.forEach(function(y) {
  selectors.push('C4a_' + y);
  selectors.push('C4b_' + y);
  selectors.push('LULC_' + y);
});
dynYears.forEach(function(y) {
  selectors.push('NDVI_' + y);
  selectors.push('EVI2_' + y);
});
['sand_000_030cm', 'silt_000_030cm', 'clay_000_030cm',
 'textural_group_000_030cm', 'textural_class_000_030cm',
 'textural_subgroup_000_030cm'].forEach(function(b) {
  if (selectors.indexOf(b) < 0) { selectors.push(b); }
});
sel.forEach(function(b) {
  if (selectors.indexOf(b) < 0) { selectors.push(b); }
});

// ---------------------------------------------------------------------------
// Export separado com TODAS as covariáveis dinâmicas (16 bandas x anos)
// ---------------------------------------------------------------------------
var dispDyn = dynamic_images.first().bandNames().getInfo();
var dynSel = covariates_names_dynamic.filter(function(b) {
  return dispDyn.indexOf(b) >= 0;
});
print('Dinâmicas encontradas:', dynSel);
print('Dinâmicas ausentes:',
      covariates_names_dynamic.filter(function(b) {
        return dispDyn.indexOf(b) < 0;
      }));

var dynAllBands = [];
dynYears.forEach(function(y) {
  var im = dynamic_images.filter(ee.Filter.eq('year', y)).first();
  dynSel.forEach(function(b) {
    dynAllBands.push(im.select(b).rename(b + '_' + y));
  });
});
var dynStack = ee.Image.cat(dynAllBands);
var amostrasDyn = dynStack.reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 16
});
var selectorsDyn = ['pid', 'lon', 'lat'];
dynYears.forEach(function(y) {
  dynSel.forEach(function(b) {
    selectorsDyn.push(b + '_' + y);
  });
});

Export.table.toDrive({
  collection: amostrasDyn,
  description: 'pontos_aleatorios_10000_dinamicas',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_10000_dinamicas',
  fileFormat: 'CSV',
  selectors: selectorsDyn
});

Export.table.toDrive({
  collection: amostras,
  description: 'pontos_aleatorios_10000_series',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_10000_series',
  fileFormat: 'CSV',
  selectors: selectors
});

""")

with io.open(OUT, "r", encoding="utf-8") as f:
    conteudo = f.read()
conteudo = conteudo.replace("pontos_aleatorios_1500", PREFIX)
with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(conteudo)

print("gerado:", OUT, "| pontos:", len(arr))
