// ===========================================================================
// COVARIÁVEIS DINÂMICAS — 10.000 PONTOS (em 3 blocos de anos)
// Usa o asset de pontos já criado. Não treina modelo.
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

var dynModule = require(
  'users/taciaraz/mapbiomas_solo:collection4/carbon/0_covariate_source');
var dynamic_images = dynModule.dynamic_covariates();

var BANDS = [
  'mb_ndvi_median_decay',
  'mb_evi2_median_decay',
  'formacaoFlorestal',
  'outrasFormacoesFlorestais',
  'formacaoCampestre',
  'formacaoSavanica',
  'campoAlagadoAreaPantanosa',
  'restingas',
  'afloramento',
  'vegNatural',
  'lavouras',
  'pastagem',
  'silvicultura',
  'mosaicoDeUsos',
  'agropecuaria',
  'areia'
];

var disp = dynamic_images.first().bandNames().getInfo();
var sel = BANDS.filter(function (b) { return disp.indexOf(b) >= 0; });
print('Bandas dinâmicas usadas:', sel);
print('Ausentes:', BANDS.filter(function (b) { return disp.indexOf(b) < 0; }));

var BLOCOS = [[1985, 1999], [2000, 2012], [2013, 2025]];

BLOCOS.forEach(function (bloco) {
  var anos = [];
  for (var y = bloco[0]; y <= bloco[1]; y++) { anos.push(y); }

  var bandas = [];
  anos.forEach(function (ano) {
    var im = dynamic_images.filter(ee.Filter.eq('year', ano)).first();
    sel.forEach(function (b) {
      bandas.push(im.select(b).rename(b + '_' + ano));
    });
  });

  var stack = ee.Image.cat(bandas);
  var amostras = stack.reduceRegions({
    collection: pontos,
    reducer: ee.Reducer.first(),
    scale: 30,
    tileScale: 8
  });

  var selectors = ['pid', 'lon', 'lat'];
  anos.forEach(function (ano) {
    sel.forEach(function (b) { selectors.push(b + '_' + ano); });
  });

  Export.table.toDrive({
    collection: amostras,
    description: 'pontos_10000_din_' + bloco[0] + '_' + bloco[1],
    folder: 'mapbiomas_solo',
    fileNamePrefix: 'pontos_aleatorios_10000_dinamicas_' +
                    bloco[0] + '_' + bloco[1],
    fileFormat: 'CSV',
    selectors: selectors
  });
  print('Export agendado:', bloco[0], 'a', bloco[1], '| bandas:', bandas.length);
});
