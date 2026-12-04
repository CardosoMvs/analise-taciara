/*  
 * MAPBIOMAS SOIL
 * @contact: contato@mapbiomas.org
 * @date: November 30, 2026
 */  

// SCRIPT 2: PREDICTING AND MAPPING SOIL ORGANIC CARBON STOCK (COL3 vs C4a vs C4b)


var version_in = 'Taciara-MBSolo-c04_2026_11_29_soildata_carbon_modeling_trep' 
var seed = 2021;  // Semente para reprodutibilidade do modelo
var year_vis = 2024; // Ano de referência para visualização

// -------------------------
// 1. CARREGAR MATRIZ
// -------------------------
var matriz_path = 'projects/mapbiomas-brazil/assets/SOIL/MATRIX/collection4/carbon/Taciara-MBSolo-c04_2026_11_29_soildata_carbon_modeling_trep';
var t_ha = 'SOC_t_ha'; 
var kg_m2 = 'SOC_kg_m2'; 

var datatraining_all = ee.FeatureCollection(matriz_path);
print('Matriz completa (todas as profundidades):', datatraining_all.limit(10));
print('Numero de amostras', datatraining_all.size());

///////////////////////////////////////////////////////////////////////////////////////////////
var conditionToRemoveRock = ee.Filter.and(
  ee.Filter.eq('PSEUDOROCK_FLAG', 1),
  ee.Filter.eq('afloramento', 0)
);
var datatraining_filter_rock = datatraining_all.filter(conditionToRemoveRock.not());

var conditionToRemoveSand = ee.Filter.and(
  ee.Filter.eq('PSEUDOSAND_FLAG', 1),
  ee.Filter.eq('areia', 0)
);
var datatraining_filter_sand = datatraining_filter_rock.filter(conditionToRemoveSand.not());

var conditionToRemoveNDVI = ee.Filter.and(
  ee.Filter.eq('PSEUDOROCK_FLAG', 1),
  ee.Filter.gt('mb_ndvi_median_decay', 147)
);
var datatraining_filter_ndvi = datatraining_filter_sand.filter(conditionToRemoveNDVI.not());

var conditionToRemoveBlack = ee.Filter.and(
  ee.Filter.eq('PSEUDOROCK_FLAG', 1),
  ee.Filter.gt('Blacksoil_Prob_Corrigida', 10)
);
var datatraining_filter_black = datatraining_filter_ndvi.filter(conditionToRemoveBlack.not());

var conditionToRemoveClay = ee.Filter.and(
  ee.Filter.eq('PSEUDOROCK_FLAG', 1),
  ee.Filter.gt('clay_000_030cm', 0)
);
var datatraining_filter_clay = datatraining_filter_black.filter(conditionToRemoveClay.not());

var conditionToRemoveClaySand = ee.Filter.and(
  ee.Filter.eq('PSEUDOSAND_FLAG', 1),
  ee.Filter.gt('clay_000_030cm', 0)
);
var datatraining_filter_claysand = datatraining_filter_clay.filter(conditionToRemoveClaySand.not());

var conditionToRemoveSandBlack = ee.Filter.and(
  ee.Filter.eq('PSEUDOSAND_FLAG', 1),
  ee.Filter.gt('Blacksoil_Prob_Corrigida', 10)
);
var datatraining_filter_sandblack = datatraining_filter_claysand.filter(conditionToRemoveSandBlack.not());

var conditionToRemoveSandWet = ee.Filter.and(
  ee.Filter.eq('PSEUDOSAND_FLAG', 1),
  ee.Filter.gt('Wetsols', 10)
);
var datatraining_filter_sandwet = datatraining_filter_sandblack.filter(conditionToRemoveSandWet.not());

var conditionToRemoveIFNrestinga = ee.Filter.and(
  ee.Filter.eq('IFN_FLAG', 1),
  ee.Filter.gt('restingas', 0)
);
var datatraining_filter_ifnrestinga = datatraining_filter_sandwet.filter(conditionToRemoveIFNrestinga.not());
print('Removed Count:', datatraining_filter_sandwet.size().subtract(datatraining_filter_ifnrestinga.size()));

var conditionToRemoveYEARrestinga = ee.Filter.and(
  ee.Filter.eq('YEAR_OFFSET', -26),
  ee.Filter.gt('restingas', 0)
);
var datatraining_filter_yearrestinga = datatraining_filter_ifnrestinga.filter(conditionToRemoveYEARrestinga.not());
print('Removed Count:', datatraining_filter_ifnrestinga.size().subtract(datatraining_filter_yearrestinga.size()));

var conditionToRemoveBlackSand = ee.Filter.and(
  ee.Filter.gt('Blacksoil_Prob_Corrigida', 10),
  ee.Filter.gt('areia', 0)
);
var datatraining_filter_blacksand = datatraining_filter_yearrestinga.filter(conditionToRemoveBlackSand.not());
print('Removed Count:', datatraining_filter_yearrestinga.size().subtract(datatraining_filter_blacksand.size()));

///////////////////////////////////////////////////////////////////////////////////////////////
var datatraining = datatraining_filter_blacksand;
print('Matriz final', datatraining.limit(10));
///////////////////////////////////////////////////////////////////////////////////////////////
// -------------------------
// 2. DEFINIR TARGETS
// -------------------------
var targets = [
  'carbono_gm2',
  'carbono_gm2_qmap',
  'id',
  'ano'
];

// -------------------------
// 3. DEFINIR AS COVARIÁVEIS DE TREINO
// -------------------------
var allProps = ee.Feature(datatraining.first()).propertyNames();

// Lista de covariáveis C4a (base C3)
var covariates_names_static = [
  'profundidade',
  'IFN_FLAG',
  'YEAR_OFFSET',
  'PSEUDOROCK_FLAG',
  'PSEUDOSAND_FLAG',
  'sand_000_030cm',
  'silt_000_030cm',
  'clay_000_030cm',
  'Ferralsols', 'Histosols', 'Nitisols', 'Vertisols', 'Plinthosols',
  // 'Argisols',
  'Humisols', 'Sandysols', 'Thinsols', 'Wetsols',
  'Planossolo', 'Chernossolo', 'Latossolo', 'Plintossolo',
  'Gleissolo',
  // 'Vertissolo',
  'Luvissolo', 'Nitossolo',
  'Espodossolo', 'Argissolo', 'Organossolo', 'Cambissolo',
  'Neossolo_Fluvico', 'Neossolo_Quartzarenico',
  // 'Neossolo_Regolitico',
  'Neossolo_Litolico',
  'sibcs_rasos',
  'sibcs_btextural',
  'sibcs_esqueleto',
  'sibcs_homogeneo',
  'sibcs_argiloso',
  'Blacksoil_Prob_Corrigida',
  'slope',
  'convergence',
  'cti',
  'eastness',
  'northness',
  // 'roughness',
  'spi',
  // 'elev_stdev',
  'dev_magnitude',
  'dev_scale',
  'cross_sectional',
  'longitudinal_curvature',
  'elevation',
  'koppen_l1_A',
  'koppen_l2_Af',
  'koppen_l2_Am',
  'koppen_l2_As',
  'koppen_l2_Aw',
  // 'koppen_l1_B',
  // 'koppen_l2_Bs',
  'koppen_l3_Bsh',
  'koppen_l1_C',
  'koppen_l2_Cf',
  'koppen_l3_Cfa',
  'koppen_l3_Cfb',
  'koppen_l2_Cw',
  'koppen_l3_Cwa',
  'koppen_l3_Cwb',
  'Tocantins_Provincia',
  'Distance_to_sand',
  'Distance_to_rock',
];

var covariates_names_dynamic = [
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

// Lista de covariáveis C4b
var covariates_names_static_c4b = [
  'profundidade',
  'IFN_FLAG',
  'YEAR_OFFSET',
  'PSEUDOROCK_FLAG',
  'PSEUDOSAND_FLAG',
  'sand_000_030cm',
  'silt_000_030cm',
  'clay_000_030cm',
  'Ferralsols',
  'Histosols',
  'Nitisols',
  'Vertisols',
  'Plinthosols',
  'Argisols',
  'Humisols',
  'Sandysols',
  'Thinsols',
  'Wetsols',
  'Planossolo',
  'Chernossolo',
  'Latossolo',
  'Plintossolo',
  'Gleissolo',
  'Vertissolo',
  'Luvissolo',
  'Nitossolo',
  'Espodossolo',
  'Argissolo',
  'Organossolo',
  'Cambissolo',
  'Neossolo_Fluvico',
  'Neossolo_Quartzarenico',
  'Neossolo_Regolitico',
  'Neossolo_Litolico',
  'sibcs_rasos',
  'sibcs_btextural',
  'sibcs_esqueleto',
  'sibcs_homogeneo',
  'sibcs_argiloso',
  'Blacksoil_Prob_Corrigida',
  'slope',
  'convergence',
  'cti',
  'eastness',
  'northness',
  'roughness',
  'spi',
  'elev_stdev',
  'dev_magnitude',
  'dev_scale',
  'cross_sectional',
  'longitudinal_curvature',
  'merit_hand',
  'elevation',
  'Amazonia',
  'Caatinga',
  'Cerrado',
  'Mata_Atlantica',
  'Pampa',
  'Pantanal',
  'Zona_Costeira',
  'Campinarana',
  'Estepe',
  'Floresta_Estacional_Decidual',
  'Floresta_Estacional_Semidecidual',
  'Floresta_Estacional_Sempre_Verde',
  'Floresta_Ombrofila_Aberta',
  'Floresta_Ombrofila_Densa',
  'Floresta_Ombrofila_Mista',
  'Formacao_Pioneira',
  'Savana',
  'Savana_Estepica',
  'Amazonas_Solimoes_Provincia',
  'Amazonia_Provincia',
  'Borborema_Provincia',
  'Cobertura_Cenozoica_Provincia',
  'Costeira_Margem_Continental_Provincia',
  'Gurupi_Provincia',
  'Mantiqueira_Provincia',
  'Parana_Provincia',
  'Parecis_Provincia',
  'Parnaiba_Provincia',
  'Reconcavo_Tucano_Jatoba_Provincia',
  'Sao_Francisco_Provincia',
  'Sao_Luis_Provincia',
  'Tocantins_Provincia',
  'sedimentos',
  'sedimentares',
  'vulcanicas',
  'plutonicas',
  'metamorficas',
  'pantanal_plintossolo',
  'pantanal_neossolo_quartzarenico',
  'pantanal_gleissolo',
  'pantanal_planossolo',
  'caatinga_latossolo',
  'latossolo_vulcanicas',
  'latossolo_sedimentares',
  'latossolo_sedimentos',
  'latossolo_metamorficas',
  'latossolo_plutonicas',
  'argissolo_metamorficas',
  'argissolo_sedimentares',
  'argissolo_sedimentos',
  'raso_vulcanica',
  'raso_sedimentares',
  'raso_plutonica',
  'pantanal_sedimentos',
  'amazonia_sedimentos',
  'cerrado_sedimentos',
  'pampa_sedimentos',
  'caatinga_sedimentos',
  'mata_atlantica_sedimentos',
  'Distance_to_sand',
  'Distance_to_rock',
  'Distance_to_water',
  'Distance_to_wetlands',
  'Genosoil_Candidate',
  'koppen_l1_A',
  'koppen_l2_Af',
  'koppen_l2_Am',
  'koppen_l2_As',
  'koppen_l2_Aw',
  'koppen_l3_Bsh',
  'koppen_l1_C',
  'koppen_l2_Cf',
  'koppen_l3_Cfa',
  'koppen_l3_Cfb',
  'koppen_l2_Cw',
  'koppen_l3_Cwa',
  'koppen_l3_Cwb',
  'agriculture-mask',
  'forest-mask',
];

var covariates_names_dynamic_c4b = [
  'mb_ndvi_median_decay',
  'mb_evi2_median_decay',
  'carry_agropecuario_v1_agropecuario',
  'carry_formacaoCampestre_v1_formacaoCampestre',
  'carry_formacaoFlorestal_v1_formacaoFlorestal',
  'carry_formacaoSavanica_v1_formacaoSavanica',
  'carry_lavouras_v1_lavouras',
  'carry_mosaicoDeUsos_v1_mosaicoDeUsos',
  'carry_natural_v1_natural',
  'carry_pastagem_v1_pastagem'
];

// ======================================================
// 1) ACESSAR O SCRIPT 0_covariate_source
// ======================================================
var covariatesModule = require('users/taciaraz/mapbiomas_solo:collection4/carbon/0_covariate_source');

var static_image   = covariatesModule.static_covariates();
var dynamic_images = covariatesModule.dynamic_covariates();

var profundidade_img    = ee.Image.constant(30).int16().rename('profundidade');
var IFN_FLAG_img        = ee.Image.constant(0).int16().rename('IFN_FLAG');
var YEAR_OFFSET_img     = ee.Image.constant(0).int16().rename('YEAR_OFFSET');
var PSEUDOROCK_FLAG_img = ee.Image.constant(0).int16().rename('PSEUDOROCK_FLAG');
var PSEUDOSAND_FLAG_img = ee.Image.constant(0).int16().rename('PSEUDOSAND_FLAG');

var constant_indices = ee.Image.cat([
  profundidade_img,
  IFN_FLAG_img,
  YEAR_OFFSET_img,
  PSEUDOROCK_FLAG_img,
  PSEUDOSAND_FLAG_img
]);

var staticCovariates = static_image.addBands(constant_indices);

var staticNames  = staticCovariates.bandNames();
var dynamicNames = dynamic_images.first().bandNames();

// ======================================================
// INTERSEÇÃO MATRIZ X LISTAS DESEJADAS
// ======================================================
var cols = datatraining.first().propertyNames();

var selectedStatic  = staticNames
  .filter(ee.Filter.inList('item', covariates_names_static))
  .filter(ee.Filter.inList('item', cols));

var selectedDynamic = dynamicNames
  .filter(ee.Filter.inList('item', covariates_names_dynamic))
  .filter(ee.Filter.inList('item', cols));

var selectedCovariates = selectedStatic.cat(selectedDynamic);

var selectedStatic_c4b  = staticNames
  .filter(ee.Filter.inList('item', covariates_names_static_c4b))
  .filter(ee.Filter.inList('item', cols));

var selectedDynamic_c4b = dynamicNames
  .filter(ee.Filter.inList('item', covariates_names_dynamic_c4b))
  .filter(ee.Filter.inList('item', cols));

var selectedCovariates_c4b = selectedStatic_c4b.cat(selectedDynamic_c4b);

print('COVARIÁVEIS USADAS (C4a):', selectedCovariates.sort());
print('COVARIÁVEIS USADAS (C4b):', selectedCovariates_c4b.sort());

// ======================================================
// IMPORTAR DADOS PARA MÁSCARA E COLEÇÃO 3 (ESCOPO GLOBAL)
// ======================================================
var col3_carbon = ee.Image('projects/mapbiomas-public/assets/brazil/soil/collection3/mapbiomas_brazil_collection3_soil_carbon_v1');
var lulc = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3');
var col3_texture = ee.ImageCollection('projects/mapbiomas-brazil/assets/SOIL/RESULTS/collection4/psd/final/mapbiomas_soil_collection4_textural_group_final').mosaic();
var sand_mask = ee.Image('projects/mapbiomas-brazil/assets/SOIL/COVARIATES/MB_2026_SANDMASK_C11');
// ======================================================

// ---------------------------------------------------------------------------
// RANDOM FOREST MODEL TRAINING
// ---------------------------------------------------------------------------
var rf_params = {
  ntree: 300,
  mtry: 24,
  nodesize: 2,
  sampsize: 0.632,
  maxNodes: 40,
  seed: 2021
};

// Modelo final – carbono_gm2_qmap (C4a)
var rf_carbono_gm2_qmap = ee.Classifier
  .smileRandomForest({
    numberOfTrees: rf_params.ntree,
    variablesPerSplit: rf_params.mtry,
    minLeafPopulation: rf_params.nodesize,
    bagFraction: rf_params.sampsize,
    maxNodes: rf_params.maxNodes,
    seed: rf_params.seed
  })
  .setOutputMode('REGRESSION')
  .train({
    features: datatraining,
    classProperty: 'carbono_gm2_qmap',
    inputProperties: selectedCovariates
  });

// Segundo modelo Random Forest – carbono_gm2_qmap (C4b)
var rf_carbono_gm2_qmap_c4b = ee.Classifier
  .smileRandomForest({
    numberOfTrees: rf_params.ntree,
    variablesPerSplit: rf_params.mtry,
    minLeafPopulation: rf_params.nodesize,
    bagFraction: rf_params.sampsize,
    maxNodes: rf_params.maxNodes,
    seed: rf_params.seed
  })
  .setOutputMode('REGRESSION')
  .train({
    features: datatraining,
    classProperty: 'carbono_gm2_qmap',
    inputProperties: selectedCovariates_c4b
  });

// ---------------------------------------------------------------------------
// SPATIO TEMPORAL PREDICTION (1985–2025)
// ---------------------------------------------------------------------------
var years = [
  1985, 1986, 1987, 1988, 1989,
  1990, 1991, 1992, 1993, 1994,
  1995, 1996, 1997, 1998, 1999,
  2000, 2001, 2002, 2003, 2004,
  2005, 2006, 2007, 2008, 2009,
  2010, 2011, 2012, 2013, 2014,
  2015, 2016, 2017, 2018, 2019,
  2020, 2021, 2022, 2023, 2024, 2025
];

var prev_recipe_qmap     = ee.Image().select([]); // carbono_gm2_qmap (C4a)
var prev_recipe_qmap_c4b = ee.Image().select([]); // carbono_gm2_qmap (C4b)

years.forEach(function(year) {
  var dynamic_covariates_year = dynamic_images
    .filter(ee.Filter.eq('year', year))
    .first();

  var covariates = ee.Image().select([])
    .addBands(staticCovariates)
    .addBands(dynamic_covariates_year)
    .addBands(ee.Image(year).int16().rename('year'));

  var bandname = 'prediction_' + year;
  var lulc_year = lulc.select('classification_' + year);
  var texture = col3_texture.select('textural_group_000_030cm');

  var sand_hist_raw = sand_mask
    .selfMask()
    .multiply(1000)
    .rename(bandname);

  var blend = ee.Image()
    .blend(lulc_year.eq(23).selfMask())
    .blend(lulc_year.eq(24).selfMask())
    .blend(lulc_year.eq(30).selfMask())
    .blend(texture.eq(1).selfMask())
    .multiply(0);

  var pred_recipe_qmape = covariates
    .classify(rf_carbono_gm2_qmap)
    .rename(bandname)
    .blend(sand_hist_raw)
    .blend(blend)
    .divide(100)
    .round()
    .int16();

  prev_recipe_qmap = prev_recipe_qmap.addBands(pred_recipe_qmape);

  var pred_recipe_qmape_c4b = covariates
    .classify(rf_carbono_gm2_qmap_c4b)
    .rename(bandname)
    .blend(sand_hist_raw)
    .blend(blend)
    .divide(100)
    .round()
    .int16();

  prev_recipe_qmap_c4b = prev_recipe_qmap_c4b.addBands(pred_recipe_qmape_c4b);
});

// -----------------------------------------------------------
// FILTRO DE LULC ESTÁVEL (1985–1989) + MEDIANA DO CARBONO
// -----------------------------------------------------------
var first5 = [1985, 1986, 1987, 1988, 1989];
var first3 = [1985, 1986, 1987];

var lulc5 = ee.Image.cat(
  first5.map(function(y) {
    return lulc.select('classification_' + y);
  })
);

var lulcStable = lulc5
  .reduce(ee.Reducer.stdDev())
  .eq(0)
  .selfMask()
  .round()
  .int16();

// --- C4a ---
var soc5 = ee.Image.cat(
  first5.map(function(y) {
    return prev_recipe_qmap.select('prediction_' + y);
  })
);
var socMedian = soc5.reduce(ee.Reducer.median()).round();
var correctedBands = first3.map(function(y) {
  var original = prev_recipe_qmap.select('prediction_' + y);
  return original.where(lulcStable, socMedian).rename('prediction_' + y);
});
var correctedNames = correctedBands.map(function(img) {
  return ee.Image(img).bandNames().get(0);
});
var untouched = prev_recipe_qmap.select(
  prev_recipe_qmap.bandNames().filter(ee.Filter.inList('item', correctedNames).not())
);
var recipe_qmap = ee.Image.cat(correctedBands).addBands(untouched);
recipe_qmap = recipe_qmap.select(recipe_qmap.bandNames().sort());

// --- C4b ---
var soc5_c4b = ee.Image.cat(
  first5.map(function(y) {
    return prev_recipe_qmap_c4b.select('prediction_' + y);
  })
);
var socMedian_c4b = soc5_c4b.reduce(ee.Reducer.median()).round();
var correctedBands_c4b = first3.map(function(y) {
  var original = prev_recipe_qmap_c4b.select('prediction_' + y);
  return original.where(lulcStable, socMedian_c4b).rename('prediction_' + y);
});
var correctedNames_c4b = correctedBands_c4b.map(function(img) {
  return ee.Image(img).bandNames().get(0);
});
var untouched_c4b = prev_recipe_qmap_c4b.select(
  prev_recipe_qmap_c4b.bandNames().filter(ee.Filter.inList('item', correctedNames_c4b).not())
);
var recipe_qmap_c4b = ee.Image.cat(correctedBands_c4b).addBands(untouched_c4b);
recipe_qmap_c4b = recipe_qmap_c4b.select(recipe_qmap_c4b.bandNames().sort());

// ---------------------------------------------------------------------------
// SÉRIES MASCARADAS (COL3 vs C4a vs C4b)
// ---------------------------------------------------------------------------
var biomas = ee.FeatureCollection('projects/mapbiomas-workspace/AUXILIAR/biomas_IBGE_250mil_old');
var aoi_mask = ee.Image().paint(biomas, 1).selfMask();

var soc_qmap_t_ha_masked     = recipe_qmap.multiply(1).updateMask(aoi_mask);
var soc_qmap_t_ha_c4b_masked = recipe_qmap_c4b.multiply(1).updateMask(aoi_mask);
var col3_carbon_masked       = col3_carbon.updateMask(aoi_mask);

// ---------------------------------------------------------------------------
// VISUALIZAÇÃO NO MAPA
// ---------------------------------------------------------------------------
var visual_params = {
  min: 0,
  max: 100,
  palette: require(
    'users/wallacesilva/mapbiomas-solos:COLECAO_01/tools/module_palettes.js'
  ).get('stock_cos')
};

Map.addLayer(col3_carbon_masked.select('carbon_' + year_vis), visual_params, 'Col3 SOC ' + year_vis, false);
Map.addLayer(soc_qmap_t_ha_masked.select('prediction_' + year_vis), visual_params, 'C4a SOC ' + year_vis + ' (qmap)', true);
Map.addLayer(soc_qmap_t_ha_c4b_masked.select('prediction_' + year_vis), visual_params, 'C4b SOC ' + year_vis + ' (qmap)', false);

Map.addLayer(lulc.select('classification_' + year_vis), {}, 'LULC ' + year_vis, false);
Map.addLayer(soc_qmap_t_ha_masked, {}, 'COS soc_qmap_t_ha C4a - full stack [insp]', false);
Map.addLayer(soc_qmap_t_ha_c4b_masked, {}, 'COS soc_qmap_t_ha C4b - full stack [insp]', false);
Map.addLayer(col3_carbon_masked, {}, 'COS Col3 - full stack [insp]', false);

// ---------------------------------------------------------------------------
// PAINEL COM GRÁFICO: CARBONO (COL3, C4a, C4b) E USO DA TERRA
// ---------------------------------------------------------------------------
var chartPanel = ui.Panel({
  style: {
    position: 'bottom-left',
    padding: '8px',
    width: '420px',
    maxHeight: '460px'
  }
});

chartPanel.add(ui.Label({
  value: 'Série Temporal: Carbono e Uso da Terra',
  style: {fontWeight: 'bold', fontSize: '13px', margin: '0 0 6px 0'}
}));

var statusLabel = ui.Label({
  value: 'Clique em um ponto no mapa para gerar os gráficos.',
  style: {fontSize: '12px', color: '#555555'}
});
chartPanel.add(statusLabel);

var carbonChartBox = ui.Panel();
var lulcChartBox   = ui.Panel();
chartPanel.add(carbonChartBox);
chartPanel.add(lulcChartBox);
Map.add(chartPanel);

var years_col3 = [
  1985, 1986, 1987, 1988, 1989,
  1990, 1991, 1992, 1993, 1994,
  1995, 1996, 1997, 1998, 1999,
  2000, 2001, 2002, 2003, 2004,
  2005, 2006, 2007, 2008, 2009,
  2010, 2011, 2012, 2013, 2014,
  2015, 2016, 2017, 2018, 2019,
  2020, 2021, 2022, 2023, 2024
];

var annualCollection = ee.ImageCollection(years.map(function(y) {
  var hasCol3 = years_col3.indexOf(y) !== -1;
  var bCol3 = hasCol3
    ? col3_carbon_masked.select('carbon_' + y).toFloat().rename('Col3')
    : ee.Image().rename('Col3').toFloat();

  var bC4a  = soc_qmap_t_ha_masked.select('prediction_' + y).toFloat().rename('C4a');
  var bC4b  = soc_qmap_t_ha_c4b_masked.select('prediction_' + y).toFloat().rename('C4b');
  var bLulc = lulc.select('classification_' + y).toFloat().rename('LULC');

  return ee.Image.cat([bCol3, bC4a, bC4b, bLulc])
    .set('year', y)
    .set('system:time_start', ee.Date.fromYMD(y, 1, 1).millis());
}));

function scriptCliqueOriginal(coords) {
  carbonChartBox.clear();
  lulcChartBox.clear();
  statusLabel.setValue('Lon: ' + coords.lon.toFixed(4) + ' | Lat: ' + coords.lat.toFixed(4));

  var point = ee.Geometry.Point([coords.lon, coords.lat]);

  var socChart = ui.Chart.image.series({
    imageCollection: annualCollection.select(['Col3', 'C4a', 'C4b']),
    region: point,
    reducer: ee.Reducer.first(),
    scale: 30,
    xProperty: 'system:time_start'
  }).setOptions({
    title: 'Carbono no Solo (t/ha) - Col3 vs C4a vs C4b',
    hAxis: {title: 'Ano', format: 'yyyy'},
    vAxis: {title: 'SOC (t/ha)'},
    lineWidth: 2,
    pointSize: 3,
    height: 190
  });

  var lulcChart = ui.Chart.image.series({
    imageCollection: annualCollection.select(['LULC']),
    region: point,
    reducer: ee.Reducer.first(),
    scale: 30,
    xProperty: 'system:time_start'
  }).setOptions({
    title: 'Uso e Cobertura da Terra (Classe MapBiomas)',
    hAxis: {title: 'Ano', format: 'yyyy'},
    vAxis: {title: 'Classe LULC'},
    lineWidth: 2,
    pointSize: 3,
    height: 150
  });

  carbonChartBox.add(socChart);
  lulcChartBox.add(lulcChart);
  dashClique(coords);
}
Map.onClick(scriptCliqueOriginal);

// ===========================================================================
// DASHBOARD — ANÁLISE 2 · 3.000 PONTOS (A+B)
// Adicionado ao script.js original; não remove treino, predições nem o
// gráfico original de carbono/LULC.
// ===========================================================================
var DASH_ASSET = 'projects/cardosomvs/assets/pontos_aleatorios_3000_analise2';
var dashPts = ee.FeatureCollection(DASH_ASSET);
var dashFeats = dashPts.toList(3000).getInfo();
var DASH_PONTOS = dashFeats.map(function(f) {
  var qp = f.properties;
  var c = f.geometry.coordinates;
  return [c[0], c[1], qp.pid, qp.origem, qp.uf, qp.bioma, qp.score,
          qp.max_div, qp.max_jump, qp.div_year, qp.jump_year, qp.jump_col,
          qp.lulc, qp.sus, qp.div, qp.jump, qp.zero, qp.uso, qp.l11];
});

var DASH_N11_SUS = ["S1416","R0451","S0620","R0018","R1215","S0283","R0887","R0199","R1034","R1073","R1110","S1331","R0124","S1401","R0158","S0853","R1192","R0895","R0470","S0292"];
var DASH_N11_DIV = ["S0620","R1034","S1416","R0018","R0451","R1215","R0887","S0292","R0470","R0233","R1110","S1401","S0283","S1331","R0680","R1073","R0124","R0895","R0199","R1192"];
var DASH_N11_JUMP = ["S1416","R0451","R0018","S0620","R0199","R1215","R0887","S0283","R0124","S1331","R1110","R1192","R1149","R0895","R0408","S1275","R1073","R0158","S1314","S1048"];
var DASH_N11_L11 = ["R0451","R0470","R0233","R0343","R0734","S0602","S0628","R0827","S1280","R0160","S0977","R0547","R0839","S0792","R0668","S1037","S0760","S0659","R1253","S0880"];

DASH_PONTOS.forEach(function(p) {
  p.push(DASH_N11_SUS.indexOf(p[2]) >= 0 ? 1 : 0);
  p.push(DASH_N11_DIV.indexOf(p[2]) >= 0 ? 1 : 0);
  p.push(DASH_N11_JUMP.indexOf(p[2]) >= 0 ? 1 : 0);
  p.push(DASH_N11_L11.indexOf(p[2]) >= 0 ? 1 : 0);
});

// coleções antigas para o gráfico de carbono
var dashCol1 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/soil/collection1/' +
  'mapbiomas_soil_collection1_soil_organic_carbon_0_30cm_t_ha_v1');
var dashCol21 = ee.Image(
  'projects/mapbiomas-public/assets/brazil/soil/collection2/' +
  'mapbiomas_soil_collection2_soc_t_ha_000_030cm');

var DASH_CATS = {
  sus:  {idx: 13, prop: 'sus',  cor: '#d03535', nome: 'Suspeitos'},
  div:  {idx: 14, prop: 'div',  cor: '#257de0', nome: 'Divergências'},
  jump: {idx: 15, prop: 'jump', cor: '#f47230', nome: 'Saltos ≥20'},
  zero: {idx: 16, prop: 'zero', cor: '#6a4ce2', nome: 'Zeros'},
  uso:  {idx: 17, prop: 'uso',  cor: '#ee7fac', nome: 'Uso mascarado'},
  l11:  {idx: 18, prop: 'l11',  cor: '#00b894', nome: 'LULC 11'},
  n11sus:  {idx: 19, prop: 'n11sus',  cor: '#b03060',
            nome: 'Suspeitos fora LULC11', pids: DASH_N11_SUS},
  n11div:  {idx: 20, prop: 'n11div',  cor: '#6a3d9a',
            nome: 'Divergências fora LULC11', pids: DASH_N11_DIV},
  n11jump: {idx: 21, prop: 'n11jump', cor: '#e07b00',
            nome: 'Saltos fora LULC11', pids: DASH_N11_JUMP},
  n11l11:  {idx: 22, prop: 'n11l11',  cor: '#1f8d49',
            nome: 'LULC11 pontual fora', pids: DASH_N11_L11}
};

var dashExcluir = ui.Checkbox(
  'Excluir zerados das categorias (exceto Zeros/Uso)', true, dashAlternarZerados);

function dashFiltrados(cat) {
  var i = DASH_CATS[cat].idx;
  var rows = DASH_PONTOS.filter(function(p) { return p[i] === 1; });
  if (dashExcluir.getValue() &&
      ['sus', 'div', 'jump', 'l11', 'n11sus', 'n11div',
       'n11jump', 'n11l11'].indexOf(cat) >= 0) {
    rows = rows.filter(function(p) { return p[16] === 0; });
  }
  return rows;
}

function dashConta(cat) {
  return dashFiltrados(cat).length;
}

function dashItens(cat) {
  return dashFiltrados(cat).map(function(p) {
    return {label: p[2] + ' · ' + p[4] + ' · score ' + p[6], value: p[2]};
  });
}

function dashOpcoes() {
  return [
    {label: 'Suspeitos (' + dashConta('sus') + ')', value: 'sus'},
    {label: 'Divergências (' + dashConta('div') + ')', value: 'div'},
    {label: 'Saltos ≥20 (' + dashConta('jump') + ')', value: 'jump'},
    {label: 'Zeros (' + dashConta('zero') + ')', value: 'zero'},
    {label: 'Uso mascarado (' + dashConta('uso') + ')', value: 'uso'},
    {label: 'LULC 11 (' + dashConta('l11') + ')', value: 'l11'},
    {label: 'Suspeitos fora LULC11 (' + dashConta('n11sus') + ')', value: 'n11sus'},
    {label: 'Divergências fora LULC11 (' + dashConta('n11div') + ')', value: 'n11div'},
    {label: 'Saltos fora LULC11 (' + dashConta('n11jump') + ')', value: 'n11jump'},
    {label: 'LULC11 pontual fora (' + dashConta('n11l11') + ')', value: 'n11l11'}
  ];
}

function dashAlternarZerados() {
  var cat = dashSeletor.getValue();
  dashSeletor.items().reset(dashOpcoes());
  if (cat) dashSeletor.setValue(cat);
  dashAtualizar();
}

var dashSeletor = ui.Select({
  items: dashOpcoes(),
  value: 'sus',
  style: {width: '250px'},
  onChange: dashAtualizar
});

var dashPontoSelect = ui.Select({
  items: [],
  placeholder: 'Escolha um ponto da lista',
  style: {width: '250px'},
  onChange: function(pid) {
    if (!pid) return;
    dashStatus.setValue('Ponto selecionado: ' + pid + ' — indo...');
    dashIrAoPonto();
  }
});

var dashIrButton = ui.Button(
  'Ir ao ponto', dashIrAoPonto, {width: '250px', margin: '4px 0 0 0'});

var dashMostrarGrafico = ui.Checkbox(
  'NDVI/EVI2 na caixa de gráficos (junto ao uso e cobertura)', true,
  function(v) {
    if (!v) {
      dashNdviBox.clear();
    } else if (dashUltimoGeom && dashUltimoP) {
      dashNdvi(dashUltimoGeom, dashUltimoP[2]);
    }
  });

var dashMostrarAntigas = ui.Checkbox(
  'Incluir Col1 e Col2.1 no gráfico de carbono', true,
  function(v) {
    if (dashUltimoGeom && dashUltimoP) {
      dashCombo(dashUltimoGeom, dashUltimoP[2]);
    }
  });

var dashUltimoGeom = null;
var dashUltimoP = null;
var dashIgnorarClique = false;
var dashMostrarTabela = ui.Checkbox(
  'Tabela de covariáveis do ponto', false, function(v) {
    dashTabela.style().set('shown', v);
    if (v && dashUltimoP) {
      dashMontarTabela(dashUltimoGeom, dashUltimoP);
    } else if (v) {
      dashTabela.clear();
      dashTabela.add(ui.Label('Escolha um ponto na lista.',
                              {fontSize: '10px', color: '#666666'}));
    }
  });

var dashNdviBox = ui.Panel();
chartPanel.add(dashNdviBox);

// tabela de covariáveis: mesma coluna da esquerda, abaixo do NDVI
var dashTabela = ui.Panel({style: {width: '400px', padding: '6px',
                                 backgroundColor: 'rgba(255,255,255,0.92)'}});
chartPanel.add(dashTabela);
dashTabela.style().set('shown', false);
try { chartPanel.style().set('maxHeight', '900px'); } catch (e) {}

var dashStatus = ui.Label({
  value: '',
  style: {fontSize: '11px', color: '#333333', margin: '6px 0 0 0'}
});
var dashInspetor = ui.Label({
  value: 'Escolha categoria, ponto e clique em Ir ao ponto.',
  style: {fontSize: '11px', color: '#333333', whiteSpace: 'pre', margin: '6px 0 0 0'}
});

var dashPainel = ui.Panel({
  widgets: [
    ui.Label({value: 'Dashboard — Análise 2', style: {fontWeight: 'bold', fontSize: '13px'}}),
    ui.Label({value: '3.000 pontos · A+B · 1985–2025', style: {fontSize: '10px', color: '#666'}}),
    dashSeletor, dashPontoSelect, dashIrButton, dashExcluir,
    dashMostrarGrafico, dashMostrarAntigas, dashMostrarTabela,
    dashStatus, dashInspetor
  ],
  style: {position: 'top-right', padding: '8px', width: '340px',
          backgroundColor: 'rgba(255,255,255,0.95)'}
});
Map.add(dashPainel);

// camadas do dashboard: adicionadas por cima, sem resetar as camadas originais
var dashAllLayer = ui.Map.Layer(
  dashPts.style({color: '#c9c9c9', pointSize: 2, width: 1}),
  {}, 'DASH · 3.000 pontos', true, 0.65);
Map.add(dashAllLayer);

var dashCatLayer = null;
var dashPointLayer = null;

function dashRemover(layer) {
  if (!layer) return;
  try { layer.setShown(false); } catch (e) {}
  try { Map.layers().remove(layer); } catch (e) {}
}

function dashDesenhar(cat) {
  dashRemover(dashCatLayer);
  dashRemover(dashPointLayer);
  dashCatLayer = null;
  dashPointLayer = null;
  var def = DASH_CATS[cat];
  var filt = def.pids
    ? dashPts.filter(ee.Filter.inList('pid', def.pids))
    : dashPts.filter(ee.Filter.eq(def.prop, 1));
  dashCatLayer = ui.Map.Layer(
    filt.style({color: def.cor, pointSize: 3, width: 1}),
    {}, 'DASH · ' + def.nome);
  Map.add(dashCatLayer);
}

function dashMarcar(geom, nome) {
  dashRemover(dashPointLayer);
  dashPointLayer = ui.Map.Layer(
    ee.FeatureCollection([ee.Feature(geom)]).style(
      {color: '#d03535', pointSize: 10, width: 2}),
    {}, nome || 'DASH · ponto selecionado');
  Map.add(dashPointLayer);
}

function dashAtualizar() {
  var cat = dashSeletor.getValue();
  if (!cat || !DASH_CATS[cat]) return;
  var itens = dashItens(cat);
  dashPontoSelect.items().reset(itens);
  dashPontoSelect.setValue(null);
  var linhas = dashFiltrados(cat);
  var n = linhas.length;
  var a = linhas.filter(function(p) { return p[3] === 'A'; }).length;
  dashStatus.setValue(
    DASH_CATS[cat].nome + ': ' + n + ' pontos (A ' + a + ' / B ' + (n - a) + '). Escolha um.');
  dashInspetor.setValue('Escolha um ponto na lista e clique em Ir ao ponto.');
  dashNdviBox.clear();
  dashTabela.style().set('shown', false);
  dashUltimoGeom = null;
  dashUltimoP = null;
  dashDesenhar(cat);
}

function dashNdvi(ponto, pid) {
  dashNdviBox.clear();
  if (!dashMostrarGrafico.getValue()) return;
  var serie = dynamic_images.map(function(img) {
    return img.set('system:time_start',
      ee.Date.fromYMD(ee.Number(img.get('year')), 1, 1).millis());
  });
  var chart = ui.Chart.image.series({
    imageCollection: serie.select(['mb_ndvi_median_decay', 'mb_evi2_median_decay']),
    region: ponto,
    reducer: ee.Reducer.first(),
    scale: 30,
    xProperty: 'system:time_start'
  }).setOptions({
    title: 'NDVI / EVI2 — ' + pid,
    hAxis: {title: 'Ano', format: 'yyyy'},
    vAxis: {title: 'NDVI / EVI2'},
    lineWidth: 2, pointSize: 2, height: 140,
    legend: {position: 'bottom'}
  });
  dashNdviBox.add(chart);
}

function dashCombo(ponto, pid) {
  var imgs = [];
  var incluir = dashMostrarAntigas.getValue();
  for (var y = 1985; y <= 2024; y++) {
    var img = annualCollection.filter(ee.Filter.eq('year', y)).first()
      .select(['Col3', 'C4a', 'C4b']);
    if (incluir) {
      if (y <= 2021) {
        img = img.addBands(
          dashCol1.select('prediction_' + y).rename('Col1'));
      } else {
        img = img.addBands(
          ee.Image.constant(0).rename('Col1').updateMask(ee.Image(0)));
      }
      if (y <= 2023) {
        img = img.addBands(
          dashCol21.select('prediction_' + y).rename('Col2.1'));
      } else {
        img = img.addBands(
          ee.Image.constant(0).rename('Col2.1').updateMask(ee.Image(0)));
      }
    }
    img = img.set('system:time_start', ee.Date.fromYMD(y, 1, 1).millis());
    imgs.push(img);
  }
  var chart = ui.Chart.image.series({
    imageCollection: ee.ImageCollection(imgs),
    region: ponto,
    reducer: ee.Reducer.first(),
    scale: 30,
    xProperty: 'system:time_start'
  }).setOptions({
    title: 'Carbono no Solo (t/ha) — Col3, C4a, C4b' +
           (incluir ? ' + Col1/Col2.1' : ''),
    hAxis: {title: 'Ano', format: 'yyyy'},
    vAxis: {title: 'SOC (t/ha)'},
    lineWidth: 2, pointSize: 3, height: 190,
    legend: {position: 'bottom'},
    colors: ['#257de0', '#f47230', '#00b894', '#8e44ad', '#d35400']
  });
  carbonChartBox.clear();
  carbonChartBox.add(chart);
}

function dashLinha(nome, valor) {
  return ui.Panel([
    ui.Label(nome, {width: '215px', fontSize: '10px', color: '#444444'}),
    ui.Label(valor, {width: '125px', fontSize: '10px', textAlign: 'right'})
  ], ui.Panel.Layout.flow('horizontal'), {margin: '1px 0 0 0'});
}

function dashMontarTabela(geom, p) {
  if (!geom || !p) return;
  dashTabela.clear();
  dashTabela.add(ui.Label('Covariáveis — ' + p[2],
                          {fontWeight: 'bold', fontSize: '12px'}));
  dashTabela.add(ui.Label('Lendo no ponto...',
                          {fontSize: '10px', color: '#666666'}));
  var info = null;
  try {
    info = staticCovariates.reduceRegion({
      reducer: ee.Reducer.first(),
      geometry: geom,
      scale: 30,
      bestEffort: true,
      maxPixels: 1e6
    }).getInfo();
  } catch (e) {
    info = null;
  }
  var texInfo = null;
  try {
    texInfo = col3_texture.select('textural_group_000_030cm').reduceRegion({
      reducer: ee.Reducer.first(),
      geometry: geom,
      scale: 30,
      bestEffort: true,
      maxPixels: 1e6
    }).getInfo();
  } catch (e) {
    texInfo = null;
  }
  dashTabela.clear();
  dashTabela.add(ui.Label('Covariáveis — ' + p[2],
                          {fontWeight: 'bold', fontSize: '12px'}));
  if (!info) {
    dashTabela.add(ui.Label('Não foi possível ler as covariáveis neste ponto.',
                            {fontSize: '10px', color: '#d03535'}));
    return;
  }
  var spec = [
    ['Areia 0–30 (%)', 'sand_000_030cm', 1],
    ['Silte 0–30 (%)', 'silt_000_030cm', 1],
    ['Argila 0–30 (%)', 'clay_000_030cm', 1],
    ['Elevação (m)', 'elevation', 1],
    ['Declive (%)', 'slope', 1],
    ['CTI', 'cti', 1],
    ['SPI', 'spi', 1],
    ['Rugosidade', 'roughness', 1],
    ['Desvio da elevação', 'elev_stdev', 1],
    ['Blacksoil', 'Blacksoil_Prob_Corrigida', 1],
    ['Dist. areia (km)', 'Distance_to_sand', 1000],
    ['Dist. rocha (km)', 'Distance_to_rock', 1000],
    ['Dist. água (km)', 'Distance_to_water', 1000],
    ['Dist. áreas úmidas (km)', 'Distance_to_wetlands', 1000]
  ];
  spec.forEach(function(s) {
    var v = info[s[1]];
    if (v === null || v === undefined) return;
    var txt = (s[2] === 0) ? String(v)
                           : String(Math.round((v / s[2]) * 10) / 10);
    dashTabela.add(dashLinha(s[0], txt.replace('.', ',')));
  });
  var tg = texInfo ? texInfo['textural_group_000_030cm'] : null;
  if (tg !== null && tg !== undefined) {
    dashTabela.add(dashLinha('Grupo textural', String(tg)));
  }
  dashTabela.add(dashLinha('LULC no ano da anomalia', String(p[12])));
  dashTabela.add(dashLinha('Bioma', p[5]));
  dashTabela.add(ui.Label('Fonte: covariáveis estáticas do script.js (30 m).',
                          {fontSize: '8.5px', color: '#888888',
                           margin: '4px 0 0 0'}));
}

function dashInspecionar(p, geom) {
  var cats = [];
  if (p[13]) cats.push('suspeito');
  if (p[14]) cats.push('divergência');
  if (p[15]) cats.push('salto');
  if (p[16]) cats.push('zero');
  if (p[17]) cats.push('uso mascarado');
  if (p[18]) cats.push('LULC 11');
  if (p[19]) cats.push('suspeito fora LULC11');
  if (p[20]) cats.push('divergência fora LULC11');
  if (p[21]) cats.push('salto fora LULC11');
  if (p[22]) cats.push('LULC11 pontual fora');
  var dy = (p[9] >= 0) ? p[9] : '—';
  var jy = (p[10] >= 0) ? p[10] : '—';
  var jc = (p[11] !== '') ? p[11] : '—';
  dashInspetor.setValue(
    'Ponto: ' + p[2] + ' (' + p[3] + ')\n' +
    'UF: ' + p[4] + ' · ' + p[5] + '\n' +
    'Coordenadas: ' + p[0] + ', ' + p[1] + '\n' +
    'Score: ' + p[6] + ' · LULC: ' + p[12] + '\n' +
    'Divergência: ' + p[7] + ' (' + dy + ')\n' +
    'Salto: ' + p[8] + ' ' + jc + ' (' + jy + ')\n' +
    'Categorias: ' + (cats.length ? cats.join(', ') : 'nenhuma')
  );
}

function dashPidLimpo(v) {
  if (!v) return null;
  var s = String(v);
  var i = s.indexOf(' · ');
  return i > 0 ? s.slice(0, i) : s;
}

function dashIrAoPonto() {
  var pid = dashPidLimpo(dashPontoSelect.getValue());
  if (!pid) {
    dashStatus.setValue('Escolha um ponto na lista.');
    return;
  }
  var p = DASH_PONTOS.filter(function(x) { return x[2] === pid; })[0];
  if (!p) {
    dashStatus.setValue('Ponto não encontrado: ' + pid);
    return;
  }
  dashStatus.setValue('Indo para ' + pid + ' (' + p[0] + ', ' + p[1] + ')...');
  var geom = ee.Geometry.Point([p[0], p[1]]);
  dashUltimoGeom = geom;
  dashUltimoP = p;
  // 1) centraliza e aplica o zoom antes de qualquer inspeção
  var f = dashPts.filter(ee.Filter.eq('pid', pid)).first();
  try { Map.centerObject(f, 17); } catch (e) {}
  Map.setCenter(p[0], p[1], 17);
  Map.setZoom(17);
  // 2) inspeção original (gráficos de carbono/LULC e status)
  dashIgnorarClique = true;
  try {
    scriptCliqueOriginal({lon: p[0], lat: p[1]});
  } catch (e) {}
  dashIgnorarClique = false;
  // 3) gráfico de carbono com Col1 e Col2.1
  dashCombo(geom, pid);
  // 4) camadas e inspeção do dashboard
  dashDesenhar(dashSeletor.getValue());
  dashMarcar(geom);
  dashInspecionar(p, geom);
  dashNdvi(geom, pid);
  dashTabela.style().set('shown', dashMostrarTabela.getValue());
  if (dashMostrarTabela.getValue()) dashMontarTabela(geom, p);
  dashStatus.setValue('Ponto ' + pid + ' — centralizado (zoom 17).');
}

function dashClique(coords) {
  if (dashIgnorarClique) return;
  var p = ee.Geometry.Point([coords.lon, coords.lat]);
  var near = dashPts.filterBounds(p.buffer(5000)).first();
  var info = null;
  try {
    info = near.getInfo();
  } catch (e) {
    info = null;
  }
  if (!info || !info.properties) {
    dashInspetor.setValue('Nenhum ponto a menos de 5 km.');
    return;
  }
  var qp = info.properties;
  var pArr = [coords.lon, coords.lat, qp.pid, qp.origem, qp.uf, qp.bioma,
              qp.score, qp.max_div, qp.max_jump, qp.div_year, qp.jump_year,
              qp.jump_col, qp.lulc, qp.sus, qp.div, qp.jump, qp.zero,
              qp.uso, qp.l11];
  pArr.push(DASH_N11_SUS.indexOf(qp.pid) >= 0 ? 1 : 0);
  pArr.push(DASH_N11_DIV.indexOf(qp.pid) >= 0 ? 1 : 0);
  pArr.push(DASH_N11_JUMP.indexOf(qp.pid) >= 0 ? 1 : 0);
  pArr.push(DASH_N11_L11.indexOf(qp.pid) >= 0 ? 1 : 0);
  var ponto = ee.Geometry.Point([coords.lon, coords.lat]);
  dashDesenhar(dashSeletor.getValue());
  dashMarcar(ponto);
  // não recentraliza: o clique já está no local; só inspeciona
  dashInspecionar(pArr, ponto);
  dashUltimoGeom = ponto;
  dashUltimoP = pArr;
  dashCombo(ponto, qp.pid);
  dashNdvi(ponto, qp.pid);
  dashTabela.style().set('shown', dashMostrarTabela.getValue());
  if (dashMostrarTabela.getValue()) dashMontarTabela(ponto, pArr);
  dashStatus.setValue('Ponto ' + qp.pid + ' — inspecionado.');
}

dashAtualizar();
