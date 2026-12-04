// ===========================================================================
// COVARIÁVEIS ESTÁTICAS — 10.000 PONTOS (direto do módulo, sem treinar modelo)
// Exporta em grupos temáticos para cada tarefa ficar leve.
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

var covModule = require(
  'users/taciaraz/mapbiomas_solo:collection4/carbon/0_covariate_source');
var static_image = covModule.static_covariates();

var disp = static_image.bandNames().getInfo();

var GRUPOS = {
  textura: [
    'profundidade', 'sand_000_030cm', 'silt_000_030cm', 'clay_000_030cm',
    'sibcs_argiloso', 'sibcs_btextural', 'sibcs_esqueleto',
    'sibcs_homogeneo', 'sibcs_rasos',
    'Ferralsols', 'Histosols', 'Nitisols', 'Vertisols', 'Plinthosols',
    'Argisols', 'Humisols', 'Sandysols', 'Thinsols', 'Wetsols',
    'Planossolo', 'Chernossolo', 'Latossolo', 'Plintossolo', 'Gleissolo',
    'Vertissolo', 'Luvissolo', 'Nitossolo', 'Espodossolo', 'Argissolo',
    'Organossolo', 'Cambissolo',
    'Neossolo_Fluvico', 'Neossolo_Quartzarenico',
    'Neossolo_Regolitico', 'Neossolo_Litolico',
    'Blacksoil_Prob_Corrigida', 'Genosoil_Candidate'
  ],
  relevo: [
    'slope', 'convergence', 'cti', 'eastness', 'northness', 'roughness',
    'spi', 'elev_stdev', 'dev_magnitude', 'dev_scale',
    'cross_sectional', 'longitudinal_curvature', 'merit_hand', 'elevation'
  ],
  clima: [
    'koppen_l1_A', 'koppen_l2_Af', 'koppen_l2_Am', 'koppen_l2_As',
    'koppen_l2_Aw', 'koppen_l3_Bsh', 'koppen_l1_C', 'koppen_l2_Cf',
    'koppen_l3_Cfa', 'koppen_l3_Cfb', 'koppen_l2_Cw', 'koppen_l3_Cwa',
    'koppen_l3_Cwb',
    'Amazonia', 'Caatinga', 'Cerrado', 'Mata_Atlantica', 'Pampa', 'Pantanal',
    'Zona_Costeira', 'Campinarana', 'Estepe',
    'Floresta_Estacional_Decidual', 'Floresta_Estacional_Semidecidual',
    'Floresta_Estacional_Sempre_Verde', 'Floresta_Ombrofila_Aberta',
    'Floresta_Ombrofila_Densa', 'Floresta_Ombrofila_Mista',
    'Formacao_Pioneira', 'Savana', 'Savana_Estepica',
    'Amazonas_Solimoes_Provincia', 'Amazonia_Provincia',
    'Borborema_Provincia', 'Cobertura_Cenozoica_Provincia',
    'Costeira_Margem_Continental_Provincia', 'Gurupi_Provincia',
    'Mantiqueira_Provincia', 'Parana_Provincia', 'Parecis_Provincia',
    'Parnaiba_Provincia', 'Reconcavo_Tucano_Jatoba_Provincia',
    'Sao_Francisco_Provincia', 'Sao_Luis_Provincia', 'Tocantins_Provincia'
  ],
  litologia: [
    'sedimentos', 'sedimentares', 'vulcanicas', 'plutonicas', 'metamorficas',
    'pantanal_plintossolo', 'pantanal_neossolo_quartzarenico',
    'pantanal_gleissolo', 'pantanal_planossolo',
    'caatinga_latossolo', 'latossolo_vulcanicas', 'latossolo_sedimentares',
    'latossolo_sedimentos', 'latossolo_metamorficas', 'latossolo_plutonicas',
    'argissolo_metamorficas', 'argissolo_sedimentares', 'argissolo_sedimentos',
    'raso_vulcanica', 'raso_sedimentares', 'raso_plutonica',
    'pantanal_sedimentos', 'amazonia_sedimentos', 'cerrado_sedimentos',
    'pampa_sedimentos', 'caatinga_sedimentos', 'mata_atlantica_sedimentos'
  ],
  distancia: [
    'Distance_to_sand', 'Distance_to_rock', 'Distance_to_water',
    'Distance_to_wetlands', 'agriculture-mask', 'forest-mask',
    'IFN_FLAG', 'YEAR_OFFSET', 'PSEUDOROCK_FLAG', 'PSEUDOSAND_FLAG'
  ]
};

Object.keys(GRUPOS).forEach(function (nome) {
  var sel = GRUPOS[nome].filter(function (b) {
    return disp.indexOf(b) >= 0;
  });
  if (!sel.length) {
    print('Sem bandas para', nome);
    return;
  }
  var ausentes = GRUPOS[nome].filter(function (b) {
    return disp.indexOf(b) < 0;
  });
  print(nome, '| bandas:', sel.length, '| ausentes:', ausentes);

  var amostras = static_image.select(sel).reduceRegions({
    collection: pontos,
    reducer: ee.Reducer.first(),
    scale: 30,
    tileScale: 8
  });

  Export.table.toDrive({
    collection: amostras,
    description: 'pontos_10000_estaticas_' + nome,
    folder: 'mapbiomas_solo',
    fileNamePrefix: 'pontos_aleatorios_10000_estaticas_' + nome,
    fileFormat: 'CSV',
    selectors: ['pid', 'lon', 'lat'].concat(sel)
  });
});
