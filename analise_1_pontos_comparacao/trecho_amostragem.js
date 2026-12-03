
// ===========================================================================
// EXTRAÇÃO NOS PONTOS (0-30 cm) — Col3 vs C4a vs C4b
// Os 920 pontos já estão embutidos na variável PONTOS (logo acima).
// Formato de cada linha: [longitude, latitude, pid, Libbs, NC, WB]
// Estoque observado em t/ha, 0-30 cm.
// ===========================================================================
var pontos = ee.FeatureCollection(PONTOS.map(function(p) {
  return ee.Feature(ee.Geometry.Point([p[0], p[1]]), {
    pid: p[2],
    libbs: p[3],
    nc: p[4],
    wb: p[5]
  });
}));

var predStack = ee.Image.cat([
  col3_carbon_masked.select('carbon_' + year_vis).rename('Col3'),
  soc_qmap_t_ha_masked.select('prediction_' + year_vis).rename('C4a'),
  soc_qmap_t_ha_c4b_masked.select('prediction_' + year_vis).rename('C4b')
]);

var amostras = predStack.reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 4
});

print('Ano de referência:', year_vis);
print('Primeiras amostras:', amostras.limit(10));
print('N pontos:', amostras.size());
print('N com Col3:', amostras.filter(ee.Filter.notNull(['Col3'])).size());
print('N com C4a:', amostras.filter(ee.Filter.notNull(['C4a'])).size());
print('N com C4b:', amostras.filter(ee.Filter.notNull(['C4b'])).size());

// ---------------------------------------------------------------------------
// COMPARAÇÃO: viés, MAE, RMSE, r e r² para cada método observado x predito
// ---------------------------------------------------------------------------
function compara(fc, obs, pred) {
  var sub = fc
    .filter(ee.Filter.notNull([obs, pred]))
    .filter(ee.Filter.gte(obs, 0))
    .filter(ee.Filter.gte(pred, 0));

  var comp = sub.map(function(f) {
    var o = ee.Number(f.get(obs));
    var p = ee.Number(f.get(pred));
    var d = p.subtract(o);
    return f.set('_d', d, '_ad', d.abs(), '_sq', d.pow(2));
  });

  var n     = comp.size();
  var meanO = ee.Number(comp.reduceColumns(ee.Reducer.mean(), [obs]).get('mean'));
  var meanP = ee.Number(comp.reduceColumns(ee.Reducer.mean(), [pred]).get('mean'));
  var bias  = ee.Number(comp.reduceColumns(ee.Reducer.mean(), ['_d']).get('mean'));
  var mae   = ee.Number(comp.reduceColumns(ee.Reducer.mean(), ['_ad']).get('mean'));
  var rmse  = ee.Number(comp.reduceColumns(ee.Reducer.mean(), ['_sq']).get('mean')).sqrt();
  var r     = ee.Number(comp.reduceColumns(
    ee.Reducer.pearsonsCorrelation(), [obs, pred]
  ).get('correlation'));

  return ee.Dictionary({
    comparacao: pred + '_vs_' + obs,
    n: n,
    obs_media: meanO,
    pred_media: meanP,
    vies: bias,
    mae: mae,
    rmse: rmse,
    r: r,
    r2: r.pow(2)
  });
}

var obsList  = [['Libbs', 'libbs'], ['NC', 'nc'], ['WB', 'wb']];
var predList = [['Col3', 'Col3'], ['C4a', 'C4a'], ['C4b', 'C4b']];
var comparacoes = [];

obsList.forEach(function(o) {
  predList.forEach(function(p) {
    var d = compara(amostras, o[1], p[1]);
    comparacoes.push(d);
    print(d);
  });
});

var metricas = ee.FeatureCollection(comparacoes.map(function(d) {
  return ee.Feature(null, d);
}));

// ---------------------------------------------------------------------------
// EXPORTAÇÃO
// ---------------------------------------------------------------------------
Export.table.toDrive({
  collection: amostras,
  description: 'soc_0_30_Col3_C4a_C4b_' + year_vis,
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'soc_0_30_Col3_C4a_C4b_' + year_vis,
  fileFormat: 'CSV',
  selectors: ['pid', 'libbs', 'nc', 'wb', 'Col3', 'C4a', 'C4b']
});

Export.table.toDrive({
  collection: metricas,
  description: 'metricas_0_30_Col3_C4a_C4b_' + year_vis,
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'metricas_0_30_Col3_C4a_C4b_' + year_vis,
  fileFormat: 'CSV'
});
