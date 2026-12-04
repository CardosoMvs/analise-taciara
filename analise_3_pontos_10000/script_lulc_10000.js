// ===========================================================================
// LULC DAS COLEÇÕES DE CARBONO — 10.000 PONTOS
// Col1  -> MapBiomas LULC collection 7.1  (1985-2021)
// Col2/2.1 -> MapBiomas LULC collection 9 (1985-2023)
// Col3  -> MapBiomas LULC collection 10.1 (1985-2024)
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

var lulc71 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/lulc/collection7_1/' +
  'mapbiomas_collection71_integration_v1');
var lulc9 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/lulc/collection9/' +
  'mapbiomas_collection90_integration_v1');
var lulc101 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/lulc/collection10_1/' +
  'mapbiomas_brazil_collection10_1_coverage_v1');
var lulc11 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/lulc/collection11/' +
  'mapbiomas_brazil_collection11_coverage_v3');

function exportaLulc(img, prefixo, anoIni, anoFim, sufixo) {
  var anos = [];
  var bandas = [];
  for (var y = anoIni; y <= anoFim; y++) {
    anos.push(y);
    bandas.push(img.select('classification_' + y)
      .rename(prefixo + '_' + y));
  }
  var amostras = ee.Image.cat(bandas).reduceRegions({
    collection: pontos,
    reducer: ee.Reducer.first(),
    scale: 30,
    tileScale: 8
  });
  var selectors = ['pid', 'lon', 'lat'];
  anos.forEach(function (y) { selectors.push(prefixo + '_' + y); });
  Export.table.toDrive({
    collection: amostras,
    description: 'pontos_10000_lulc_' + sufixo,
    folder: 'mapbiomas_solo',
    fileNamePrefix: 'pontos_aleatorios_10000_lulc_' + sufixo,
    fileFormat: 'CSV',
    selectors: selectors
  });
  print('LULC', sufixo, '| anos:', anos.length, '| bandas:', prefixo);
}

exportaLulc(lulc71, 'LULC71', 1985, 2021, 'col1');
exportaLulc(lulc9, 'LULC9', 1985, 2023, 'col2_21');
exportaLulc(lulc101, 'LULC101', 1985, 2024, 'col3');
exportaLulc(lulc11, 'LULC11', 1985, 2025, 'col11');
