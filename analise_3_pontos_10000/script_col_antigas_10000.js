// ===========================================================================
// COLEÇÕES ANTIGAS — 10.000 PONTOS (sem treinar modelo)
// Col1  : 1985-2021 (prediction_)
// Col2  : 1985-2023 (prediction_)
// Col2.1: 1985-2023 (carbon_, se o asset estiver acessível)
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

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

function exporta(img, prefixo, anoIni, anoFim, nome, sufixo) {
  var anos = [];
  var bandas = [];
  for (var y = anoIni; y <= anoFim; y++) {
    anos.push(y);
    bandas.push(img.select(prefixo + '_' + y).rename(nome + '_' + y)
      .toFloat());
  }
  var amostras = ee.Image.cat(bandas).reduceRegions({
    collection: pontos,
    reducer: ee.Reducer.first(),
    scale: 30,
    tileScale: 8
  });
  var selectors = ['pid', 'lon', 'lat'];
  anos.forEach(function (y) { selectors.push(nome + '_' + y); });
  Export.table.toDrive({
    collection: amostras,
    description: 'pontos_10000_' + sufixo,
    folder: 'mapbiomas_solo',
    fileNamePrefix: 'pontos_aleatorios_10000_' + sufixo,
    fileFormat: 'CSV',
    selectors: selectors
  });
  print('Export:', sufixo, '| anos:', anos.length);
}

exporta(col1, 'prediction', 1985, 2021, 'Col1', 'col1');
exporta(col2, 'prediction', 1985, 2023, 'Col2', 'col2');

if (USAR_COL21) {
  var col21 = ee.Image(COL21_ID);
  exporta(col21, 'carbon', 1985, 2023, 'Col21', 'col21');
}
