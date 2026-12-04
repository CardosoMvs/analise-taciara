// ===========================================================================
// COLEÇÃO 3 — 10.000 PONTOS (sem treinar modelo)
// 1985-2024, bandas carbon_
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

var col3 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/soil/collection3/' +
  'mapbiomas_brazil_collection3_soil_carbon_v1');

var anos = [];
var bandas = [];
for (var y = 1985; y <= 2024; y++) {
  anos.push(y);
  bandas.push(col3.select('carbon_' + y).rename('Col3_' + y).toFloat());
}

var amostras = ee.Image.cat(bandas).reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 8
});

var selectors = ['pid', 'lon', 'lat'];
anos.forEach(function (y) { selectors.push('Col3_' + y); });

Export.table.toDrive({
  collection: amostras,
  description: 'pontos_10000_col3',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_10000_col3',
  fileFormat: 'CSV',
  selectors: selectors
});
print('Export Col3 | anos:', anos.length);
