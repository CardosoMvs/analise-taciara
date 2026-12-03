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
var col3_texture = ee.Image('projects/mapbiomas-brazil/assets/SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_group_image');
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

// ===========================================================================
// PONTOS DE CAMPO 0-30 cm (embutidos)
// [longitude, latitude, pid, Estoque Libbs, Estoque NC, Estoque WB]
// ===========================================================================
var PONTOS = [
[-52.181739,-25.993312,"ID01_1_Agricola",98.860335,135.010801,112.466937],
[-52.180548,-25.989655,"ID01_1_Mata",107.448209,141.966532,101.734485],
[-52.186507,-25.989468,"ID01_2_Agricola",97.467121,119.676051,93.05283],
[-52.181332,-25.991461,"ID01_3_Agricola",77.28197,102.981329,76.503701],
[-52.182004,-25.986366,"ID01_4_Agricola",90.333722,115.854134,84.578806],
[-52.186191,-25.98669,"ID01_5_Agricola",81.54839,105.522158,78.571897],
[-52.185577,-25.991554,"ID01_6_Agricola",82.177121,106.053216,83.763791],
[-52.179306,-25.990312,"ID01_7_Agricola",124.981183,137.841146,94.102049],
[-52.19084,-25.995539,"ID01_8_Agricola",99.196047,134.249209,104.221058],
[-52.19032,-25.993162,"ID01_9_Agricola",68.939196,80.462648,60.213179],
[-52.183317,-25.990182,"ID01_10_Agricola",74.675878,99.028942,77.365579],
[-52.184203,-25.992837,"ID01_11_Agricola",89.671804,124.357288,94.561228],
[-52.187444,-25.992955,"ID01_12_Agricola",85.195585,105.038352,82.157775],
[-52.181917,-25.995873,"ID01_13_Agricola",103.589547,134.833578,91.335578],
[-52.182517,-25.987856,"ID01_14_Agricola",73.340201,97.437435,73.545719],
[-52.188305,-25.989051,"ID01_15_Agricola",95.498098,127.317159,91.546934],
[-52.179251,-25.992061,"ID01_16_Agricola",95.785391,135.290923,94.927015],
[-52.180862,-25.994677,"ID01_17_Agricola",85.564651,109.650101,72.703854],
[-52.188708,-25.991098,"ID01_18_Agricola",112.170417,151.004635,108.203075],
[-52.184678,-25.987825,"ID01_19_Agricola",77.154946,108.138367,77.62163],
[-52.188133,-25.995094,"ID01_20_Agricola",117.745108,202.738287,147.011388],
[-53.704619,-27.926391,"ID02_1_Agricola",61.8526,77.9803,62.1233],
[-53.710986,-27.915398,"ID02_1_Mata",67.6946,70.6118,55.9977],
[-53.706694,-27.916485,"ID02_2_Agricola",51.5605,64.856,48.322],
[-53.705444,-27.917957,"ID02_3_Agricola",61.163,70.0588,55.1828],
[-53.705021,-27.91981,"ID02_4_Agricola",68.585,74.8146,56.7304],
[-53.708048,-27.919082,"ID02_5_Agricola",58.0046,70.7349,56.8809],
[-53.708816,-27.926793,"ID02_6_Agricola",53.4586,60.5916,47.4552],
[-53.704439,-27.928326,"ID02_7_Agricola",63.5406,73.9874,57.1712],
[-53.702348,-27.919407,"ID02_8_Agricola",63.8814,68.4506,54.9467],
[-53.70972,-27.923797,"ID02_9_Agricola",53.08,62.1984,49.452],
[-53.710559,-27.919313,"ID02_10_Agricola",63.2451,71.3036,54.322],
[-53.70757,-27.912577,"ID02_11_Agricola",58.9825,83.8545,64.8025],
[-53.705206,-27.923617,"ID02_12_Agricola",65.0179,74.7524,60.8386],
[-53.708873,-27.921639,"ID02_13_Agricola",65.6065,70.08,53.4348],
[-53.705869,-27.921766,"ID02_14_Agricola",64.8685,78.6275,63.2243],
[-53.707398,-27.924142,"ID02_15_Agricola",67.839,79.975,59.5163],
[-53.706113,-27.914431,"ID02_16_Agricola",61.4043,76.5107,60.9721],
[-53.706588,-27.9282,"ID02_17_Agricola",58.8878,73.3934,61.1148],
[-53.705894,-27.930688,"ID02_18_Agricola",46.1901,57.5426,45.3384],
[-53.709253,-27.915678,"ID02_19_Agricola",75.6099,86.4521,67.4145],
[-53.710725,-27.917261,"ID02_20_Agricola",72.0619,80.7416,64.0481],
[-52.371678,-24.224428,"ID03_1_Agricola",67.0838,88.4804,69.78],
[-52.361575,-24.220888,"ID03_1_Mata",64.196,88.1389,71.3532],
[-52.362758,-24.223812,"ID03_2_Agricola",60.7113,71.9004,56.9084],
[-52.362366,-24.221438,"ID03_3_Agricola",73.6357,94.9542,76.1681],
[-52.363603,-24.222529,"ID03_4_Agricola",73.3367,95.4371,74.8391],
[-52.369086,-24.221519,"ID03_5_Agricola",70.7824,97.712,80.4976],
[-52.36858,-24.222583,"ID03_6_Agricola",68.316,72.5614,58.4886],
[-52.362581,-24.218249,"ID03_7_Agricola",67.9343,69.7673,57.9999],
[-52.37146,-24.222711,"ID03_8_Agricola",67.1297,80.149,63.0894],
[-52.364346,-24.224666,"ID03_9_Agricola",48.7219,55.6618,45.8894],
[-52.365161,-24.223275,"ID03_10_Agricola",59.1044,78.4161,64.5712],
[-52.367067,-24.223454,"ID03_11_Agricola",53.8392,72.6275,59.5413],
[-52.363596,-24.21912,"ID03_12_Agricola",71.3925,92.3493,79.0357],
[-52.361613,-24.223418,"ID03_13_Agricola",64.8498,86.6188,72.1029],
[-52.367331,-24.224748,"ID03_14_Agricola",65.3653,94.9272,79.6806],
[-52.363778,-24.220909,"ID03_15_Agricola",64.4995,84.2149,75.2367],
[-52.365866,-24.225743,"ID03_16_Agricola",54.4632,70.717,60.4842],
[-52.366191,-24.221695,"ID03_17_Agricola",67.4144,89.1776,76.2188],
[-52.36489,-24.219164,"ID03_18_Agricola",67.3553,84.2472,70.297],
[-52.366254,-24.220233,"ID03_19_Agricola",60.3584,84.7738,72.9886],
[-52.368866,-24.224393,"ID03_20_Agricola",61.8088,80.0135,68.6317],
[-52.663483,-24.069348,"ID04_1_Agricola",37.8836,17.4376,14.59],
[-52.673087,-24.07344,"ID04_1_Mata",56.2926,83.206,56.8298],
[-52.666119,-24.073804,"ID04_2_Agricola",51.2948,28.4248,22.0088],
[-52.662504,-24.074935,"ID04_3_Agricola",50.9446,41.3432,36.0279],
[-52.667867,-24.077225,"ID04_4_Agricola",48.6199,31.3202,26.7192],
[-52.666145,-24.077686,"ID04_5_Agricola",43.2755,26.4882,22.4104],
[-52.670565,-24.07425,"ID04_6_Agricola",55.9863,60.6778,46.893],
[-52.667648,-24.069027,"ID04_7_Agricola",54.2671,34.7621,29.4231],
[-52.668138,-24.071889,"ID04_8_Agricola",58.6399,34.4129,30.2042],
[-52.665073,-24.067649,"ID04_9_Agricola",49.2397,45.8525,34.5013],
[-52.672073,-24.073396,"ID04_10_Agricola",41.445,45.5183,34.7803],
[-52.660751,-24.075981,"ID04_11_Agricola",53.8176,44.8776,36.66],
[-52.665385,-24.070595,"ID04_12_Agricola",51.478,25.316,18.3926],
[-52.660385,-24.074863,"ID04_13_Agricola",43.9444,42.2365,30.287],
[-52.665632,-24.075522,"ID04_14_Agricola",63.9022,38.2679,30.1283],
[-52.671218,-24.07044,"ID04_15_Agricola",54.2492,44.9684,37.1128],
[-52.663744,-24.076412,"ID04_16_Agricola",56.4371,32.9016,28.9086],
[-52.67039,-24.068189,"ID04_17_Agricola",46.5912,44.836,33.3536],
[-52.661973,-24.070562,"ID04_18_Agricola",52.3709,33.4331,25.866],
[-52.661719,-24.073544,"ID04_19_Agricola",65.0092,42.5831,37.7514],
[-52.66839,-24.075161,"ID04_20_Agricola",53.4312,45.4491,37.9617],
[-52.632366,-24.17633,"ID05_1_Agricola",51.643011,59.708059,47.256625],
[-52.636475,-24.182502,"ID05_1_Mata",46.57347,58.737,41.075714],
[-52.625652,-24.176704,"ID05_2_Agricola",52.034426,58.786587,44.460077],
[-52.630693,-24.175242,"ID05_3_Agricola",58.217672,58.903105,45.901045],
[-52.628729,-24.177826,"ID05_4_Agricola",61.152529,59.909742,45.200268],
[-52.635178,-24.17645,"ID05_5_Agricola",63.912609,69.882664,52.168566],
[-52.629341,-24.176415,"ID05_6_Agricola",66.650952,65.019031,52.018138],
[-52.627751,-24.175098,"ID05_7_Agricola",50.890535,44.204416,35.678743],
[-52.626815,-24.178163,"ID05_8_Agricola",74.243312,64.855705,54.937096],
[-52.626906,-24.176778,"ID05_9_Agricola",53.778196,56.385123,43.525875],
[-52.634184,-24.18117,"ID05_10_Agricola",51.14414,58.315678,41.451618],
[-52.633084,-24.181914,"ID05_11_Agricola",58.115718,66.64745,48.884599],
[-52.632973,-24.178058,"ID05_12_Agricola",35.635605,32.924778,26.187515],
[-52.630306,-24.178064,"ID05_13_Agricola",50.44303,59.115518,46.591426],
[-52.636435,-24.185121,"ID05_14_Agricola",65.792076,62.07061,48.204836],
[-52.637635,-24.18485,"ID05_15_Agricola",71.112109,75.519731,56.616492],
[-52.631771,-24.177336,"ID05_16_Agricola",57.264457,57.216038,46.520103],
[-52.635516,-24.183856,"ID05_17_Agricola",45.224061,57.326719,43.735341],
[-52.629768,-24.180109,"ID05_18_Agricola",54.57848,62.025136,47.908204],
[-52.633423,-24.183701,"ID05_19_Agricola",60.830825,66.870147,49.84404],
[-52.634394,-24.182565,"ID05_20_Agricola",62.246054,72.285962,54.504378],
[-52.566798,-24.078361,"ID06_1_Agricola",51.377315,68.746519,49.744727],
[-52.565478,-24.086594,"ID06_1_Mata",41.372179,77.926643,59.170274],
[-52.560781,-24.082046,"ID06_2_Agricola",66.138259,45.862106,35.351683],
[-52.56294,-24.084469,"ID06_3_Agricola",56.329613,53.286022,39.853641],
[-52.567236,-24.079707,"ID06_4_Agricola",73.021166,65.206114,48.873621],
[-52.56584,-24.082526,"ID06_5_Agricola",47.842469,44.873203,31.879544],
[-52.560955,-24.087745,"ID06_6_Agricola",68.340262,74.142708,57.438147],
[-52.557989,-24.084666,"ID06_7_Agricola",69.056882,60.140633,46.821379],
[-52.559029,-24.089736,"ID06_8_Agricola",59.952348,45.42672,28.45032],
[-52.561434,-24.085557,"ID06_9_Agricola",37.11402,53.975347,38.733099],
[-52.568089,-24.081835,"ID06_10_Agricola",42.845977,62.362427,46.781465],
[-52.565483,-24.086041,"ID06_11_Agricola",40.438399,53.929929,42.013062],
[-52.5649,-24.084406,"ID06_12_Agricola",49.740781,57.768967,45.029802],
[-52.560183,-24.084003,"ID06_13_Agricola",41.367987,65.973599,48.251061],
[-52.564852,-24.080238,"ID06_14_Agricola",44.930851,50.895177,39.106446],
[-52.559348,-24.086242,"ID06_15_Agricola",44.565064,41.175143,30.060449],
[-52.559075,-24.088157,"ID06_16_Agricola",46.204878,58.225478,44.863753],
[-52.556426,-24.085609,"ID06_17_Agricola",54.629649,46.124105,36.307343],
[-52.563556,-24.08267,"ID06_18_Agricola",39.097218,38.325397,30.972915],
[-52.557368,-24.086926,"ID06_19_Agricola",50.724402,51.630976,40.615122],
[-52.562207,-24.081463,"ID06_20_Agricola",56.496274,69.429617,53.138818],
[-52.500619,-24.407602,"ID07_1_Agricola",64.3446,71.9639,56.3437],
[-52.501348,-24.405556,"ID07_1_Mata",64.1387,104.6563,73.0472],
[-52.490975,-24.401409,"ID07_2_Agricola",49.5313,53.4826,47.5717],
[-52.492286,-24.405722,"ID07_3_Agricola",59.6218,65.4488,54.1267],
[-52.493167,-24.401872,"ID07_4_Agricola",71.3673,87.1437,69.3535],
[-52.494682,-24.405905,"ID07_5_Agricola",67.4271,84.9893,67.0454],
[-52.495103,-24.403545,"ID07_6_Agricola",65.612,74.9483,58.4316],
[-52.491921,-24.403028,"ID07_7_Agricola",54.4069,65.745,52.7334],
[-52.48892,-24.406233,"ID07_8_Agricola",60.9723,68.8477,60.9948],
[-52.499705,-24.405725,"ID07_9_Agricola",58.9153,68.7948,57.274],
[-52.492709,-24.408838,"ID07_10_Agricola",64.7738,74.6449,60.8789],
[-52.48783,-24.403714,"ID07_11_Agricola",55.1338,67.8661,58.2534],
[-52.487843,-24.408292,"ID07_12_Agricola",57.8599,68.8306,56.0256],
[-52.491511,-24.40724,"ID07_13_Agricola",50.1689,67.7561,59.7891],
[-52.485466,-24.405371,"ID07_14_Agricola",62.4812,80.5386,66.8648],
[-52.495144,-24.400647,"ID07_15_Agricola",52.3955,62.2931,51.7906],
[-52.497872,-24.402585,"ID07_16_Agricola",58.7564,69.5197,58.8953],
[-52.485525,-24.406697,"ID07_17_Agricola",62.1834,88.8686,76.1808],
[-52.490144,-24.409255,"ID07_18_Agricola",59.5331,72.4755,64.4354],
[-52.496426,-24.408716,"ID07_19_Agricola",51.2863,69.7873,61.2184],
[-52.497101,-24.407145,"ID07_20_Agricola",57.2859,64.8722,53.1949],
[-52.173861,-23.306916,"ID08_1_Agricola",70.34062,29.620965,28.648906],
[-52.173806,-23.302518,"ID08_1_Mata",57.806467,32.688073,38.028619],
[-52.173941,-23.309682,"ID08_2_Agricola",70.179741,25.550834,22.899379],
[-52.17345,-23.311871,"ID08_3_Agricola",82.126856,36.111739,35.572287],
[-52.170133,-23.310757,"ID08_4_Agricola",80.160612,30.715769,31.381079],
[-52.171792,-23.309707,"ID08_5_Agricola",66.680415,27.552101,30.593914],
[-52.17206,-23.307379,"ID08_6_Agricola",71.415968,31.437337,36.763819],
[-52.17294,-23.304548,"ID08_7_Agricola",74.420758,25.657457,29.899809],
[-52.171165,-23.305561,"ID08_8_Agricola",73.915327,32.170801,31.765545],
[-52.169782,-23.307675,"ID08_9_Agricola",59.874887,29.017917,30.825172],
[-52.167749,-23.307812,"ID08_10_Agricola",53.930348,23.014229,25.638668],
[-52.173239,-23.303177,"ID08_11_Agricola",60.859844,24.28003,27.155072],
[-52.170103,-23.30446,"ID08_12_Agricola",52.071171,24.992259,25.123008],
[-52.167836,-23.304843,"ID08_13_Agricola",64.19173,33.369226,34.221766],
[-52.166398,-23.303034,"ID08_14_Agricola",78.143447,50.397001,39.729362],
[-52.170936,-23.302288,"ID08_15_Agricola",56.429596,25.928073,29.311881],
[-52.167082,-23.306688,"ID08_16_Agricola",64.711836,36.404035,38.389514],
[-52.172663,-23.300548,"ID08_17_Agricola",54.168721,27.725766,36.093617],
[-52.169699,-23.300526,"ID08_18_Agricola",60.454809,33.81851,33.155647],
[-52.16576,-23.30069,"ID08_19_Agricola",61.92852,35.773192,42.453975],
[-52.167856,-23.301786,"ID08_20_Agricola",63.382217,40.599579,36.703002],
[-53.186267,-23.52092,"ID09_1_Agricola",27.344803,15.675197,13.748422],
[-53.182415,-23.512818,"ID09_1_Mata",32.872356,17.398176,13.148209],
[-53.191136,-23.517769,"ID09_2_Agricola",36.274453,20.898502,16.869063],
[-53.190831,-23.520858,"ID09_3_Agricola",30.380001,10.479687,10.040687],
[-53.187801,-23.520826,"ID09_4_Agricola",24.431626,13.763987,12.680635],
[-53.187025,-23.521817,"ID09_5_Agricola",33.300238,18.184785,15.537109],
[-53.190263,-23.521873,"ID09_6_Agricola",19.954627,10.531775,8.394812],
[-53.19209,-23.520736,"ID09_7_Agricola",28.746078,15.497862,12.935519],
[-53.187331,-23.523544,"ID09_8_Agricola",27.872693,17.17131,15.63178],
[-53.188716,-23.522445,"ID09_9_Agricola",30.28155,14.013923,11.437793],
[-53.187767,-23.522628,"ID09_10_Agricola",32.866464,16.981523,12.803268],
[-53.187605,-23.51965,"ID09_11_Agricola",28.781657,14.565216,11.123817],
[-53.190561,-23.518767,"ID09_12_Agricola",32.381657,13.347501,10.474294],
[-53.188621,-23.521442,"ID09_13_Agricola",27.024656,16.004127,11.744598],
[-53.188894,-23.519864,"ID09_14_Agricola",28.022621,14.092473,9.633874],
[-53.189458,-23.518706,"ID09_15_Agricola",27.461933,18.078662,12.467667],
[-53.185826,-23.520181,"ID09_16_Agricola",24.070898,15.061086,8.731303],
[-53.190193,-23.519754,"ID09_17_Agricola",26.885012,14.213549,10.152869],
[-53.191409,-23.519375,"ID09_18_Agricola",35.423915,15.391239,10.899341],
[-53.186897,-23.520365,"ID09_19_Agricola",23.543564,12.455215,8.411322],
[-53.189329,-23.520801,"ID09_20_Agricola",29.908036,12.222734,9.799256],
[-53.588321,-23.812319,"ID10_1_Agricola",45.260695,23.259996,24.191474],
[-53.582901,-23.814625,"ID10_1_Mata",32.412287,11.694789,20.458723],
[-53.587949,-23.809075,"ID10_2_Agricola",36.979511,13.097288,12.93424],
[-53.589664,-23.801893,"ID10_3_Agricola",41.661862,13.027799,12.592746],
[-53.590467,-23.804683,"ID10_4_Agricola",41.807288,16.703625,17.061073],
[-53.584405,-23.815015,"ID10_5_Agricola",41.68988,18.275175,17.928233],
[-53.587699,-23.807037,"ID10_6_Agricola",49.914918,15.445885,14.83183],
[-53.589096,-23.805891,"ID10_7_Agricola",50.123717,14.910991,14.312834],
[-53.589124,-23.810645,"ID10_8_Agricola",53.576401,25.721442,22.7037],
[-53.585617,-23.81247,"ID10_9_Agricola",45.537148,17.76891,16.745374],
[-53.590419,-23.811653,"ID10_10_Agricola",48.854858,19.772623,19.768731],
[-53.59104,-23.802949,"ID10_11_Agricola",49.144319,16.976353,16.108137],
[-53.587142,-23.813868,"ID10_12_Agricola",39.152886,12.167199,12.128174],
[-53.591735,-23.800745,"ID10_13_Agricola",35.851741,12.424362,12.626768],
[-53.58377,-23.81237,"ID10_14_Agricola",42.607461,15.718168,14.618361],
[-53.58275,-23.816119,"ID10_15_Agricola",47.487827,21.868616,21.621626],
[-53.58592,-23.808826,"ID10_16_Agricola",39.287582,12.564228,13.003784],
[-53.588618,-23.803433,"ID10_17_Agricola",42.800194,15.65813,14.79703],
[-53.589143,-23.800303,"ID10_18_Agricola",37.209656,16.056215,15.89528],
[-53.586555,-23.810525,"ID10_19_Agricola",38.166539,15.450499,15.536109],
[-53.589671,-23.807796,"ID10_20_Agricola",44.258227,16.694564,17.781918],
[-51.396616,-23.442261,"ID11_1_Agricola",58.018903,60.841521,44.022443],
[-51.395618,-23.447316,"ID11_1_Mata",-9999,74.541682,57.071582],
[-51.398319,-23.44336,"ID11_2_Agricola",62.58807,71.346273,50.643518],
[-51.39832,-23.441178,"ID11_3_Agricola",64.867288,61.916423,42.619445],
[-51.395185,-23.446654,"ID11_4_Agricola",52.462112,60.251314,45.509383],
[-51.396589,-23.445102,"ID11_5_Agricola",46.943901,48.35357,35.152891],
[-51.398125,-23.440069,"ID11_6_Agricola",52.908617,59.388825,42.111124],
[-51.395585,-23.443943,"ID11_7_Agricola",54.497288,59.504954,42.836527],
[-51.396035,-23.443017,"ID11_8_Agricola",52.463947,56.957732,40.692115],
[-51.396488,-23.44406,"ID11_9_Agricola",57.857746,68.126182,48.334781],
[-51.397698,-23.442744,"ID11_10_Agricola",61.829646,66.729299,46.180974],
[-51.397198,-23.44327,"ID11_11_Agricola",53.184347,63.944038,45.224592],
[-51.395539,-23.441183,"ID11_12_Agricola",56.692787,63.15793,47.715945],
[-51.396713,-23.446437,"ID11_13_Agricola",60.270438,71.700608,54.116603],
[-51.395685,-23.445784,"ID11_14_Agricola",46.655274,55.301018,42.851703],
[-51.398203,-23.444333,"ID11_15_Agricola",72.206706,74.510774,53.29992],
[-51.397613,-23.44591,"ID11_16_Agricola",51.679228,59.167796,44.690365],
[-51.397282,-23.444469,"ID11_17_Agricola",48.396153,61.178401,42.121463],
[-51.395547,-23.441998,"ID11_18_Agricola",54.147122,40.720411,29.28696],
[-51.39661,-23.440733,"ID11_19_Agricola",55.706163,70.979819,49.632101],
[-51.3973,-23.44139,"ID11_20_Agricola",60.641394,71.170273,49.480783],
[-51.587749,-23.551576,"ID12_1_Agricola",50.807927,52.320607,38.858644],
[-51.594705,-23.558991,"ID12_1_Mata",49.176562,76.940356,57.273241],
[-51.589501,-23.556415,"ID12_2_Agricola",43.937802,56.191556,38.698487],
[-51.586003,-23.5615,"ID12_3_Agricola",54.468799,77.490478,44.768884],
[-51.593503,-23.549977,"ID12_4_Agricola",42.880634,61.111002,42.447471],
[-51.588625,-23.564707,"ID12_5_Agricola",66.216733,55.014033,56.483296],
[-51.591434,-23.552354,"ID12_6_Agricola",45.684908,89.126619,38.637171],
[-51.590214,-23.54984,"ID12_7_Agricola",43.53577,53.806102,36.130362],
[-51.588675,-23.567388,"ID12_8_Agricola",63.195433,47.437906,54.851041],
[-51.595446,-23.548577,"ID12_9_Agricola",41.115127,56.56079,37.189199],
[-51.588079,-23.56087,"ID12_10_Agricola",35.695865,51.016115,33.841414],
[-51.581292,-23.566319,"ID12_11_Agricola",20.621993,25.816614,15.718001],
[-51.575863,-23.568277,"ID12_12_Agricola",45.890316,63.223728,39.328497],
[-51.587468,-23.553782,"ID12_13_Agricola",37.374538,56.4008,36.076773],
[-51.575552,-23.563943,"ID12_14_Agricola",57.441514,66.763412,45.882033],
[-51.59467,-23.554445,"ID12_15_Agricola",59.201461,62.128368,41.701832],
[-51.584928,-23.564658,"ID12_16_Agricola",48.707543,63.942127,43.284167],
[-51.584983,-23.567386,"ID12_17_Agricola",47.646483,61.201449,39.977408],
[-51.578043,-23.566936,"ID12_18_Agricola",44.683886,65.773453,46.401806],
[-51.579407,-23.563472,"ID12_19_Agricola",49.963893,63.770685,41.838474],
[-51.587115,-23.556835,"ID12_20_Agricola",47.366917,62.658704,43.830901],
[-52.284419,-23.52655,"ID13_1_Agricola",51.348658,49.523059,36.109905],
[-52.283298,-23.526352,"ID13_1_Mata",34.556644,36.940764,25.510309],
[-52.280628,-23.529507,"ID13_2_Agricola",50.794752,54.929758,42.379983],
[-52.277613,-23.531216,"ID13_3_Agricola",49.113744,46.731237,34.816253],
[-52.283863,-23.528202,"ID13_4_Agricola",42.095192,39.120921,29.668773],
[-52.279152,-23.528363,"ID13_5_Agricola",48.456439,42.691681,32.984983],
[-52.276681,-23.534447,"ID13_6_Agricola",51.786936,53.471001,39.844601],
[-52.278472,-23.52967,"ID13_7_Agricola",44.708512,44.7064,32.864573],
[-52.275653,-23.53379,"ID13_8_Agricola",46.98751,44.600778,32.281538],
[-52.278537,-23.52708,"ID13_9_Agricola",40.135174,33.806447,25.954701],
[-52.274184,-23.534247,"ID13_10_Agricola",38.266325,43.524597,33.652461],
[-52.280291,-23.531042,"ID13_11_Agricola",42.129603,41.14031,30.795598],
[-52.276989,-23.529192,"ID13_12_Agricola",41.687378,40.299167,30.19872],
[-52.282049,-23.527698,"ID13_13_Agricola",37.12199,44.81647,31.975566],
[-52.276679,-23.53306,"ID13_14_Agricola",47.501947,54.296802,39.945165],
[-52.275241,-23.535241,"ID13_15_Agricola",43.674247,48.778365,37.561156],
[-52.280351,-23.527466,"ID13_16_Agricola",54.715678,52.020083,40.952858],
[-52.276195,-23.531918,"ID13_17_Agricola",44.781614,51.414144,36.613835],
[-52.282232,-23.529141,"ID13_18_Agricola",38.631278,33.193115,25.080592],
[-52.278358,-23.532528,"ID13_19_Agricola",32.709698,35.706038,26.162777],
[-52.285301,-23.52671,"ID13_20_Agricola",41.613554,43.231133,34.01936],
[-51.310432,-23.231025,"ID14_1_Agricola",69.783101,66.356155,44.821139],
[-51.30669,-23.230779,"ID14_1_Mata",49.9739,90.754204,69.246539],
[-51.306296,-23.227811,"ID14_2_Agricola",58.255418,59.919415,44.821417],
[-51.308683,-23.228453,"ID14_3_Agricola",58.219506,58.859355,44.951221],
[-51.305385,-23.225512,"ID14_4_Agricola",63.669399,56.404469,42.6163],
[-51.304536,-23.225936,"ID14_5_Agricola",55.44236,49.248274,36.490368],
[-51.311518,-23.230416,"ID14_6_Agricola",49.626068,47.79919,36.36401],
[-51.308866,-23.23063,"ID14_7_Agricola",61.995673,54.512716,43.428814],
[-51.305197,-23.226708,"ID14_8_Agricola",55.457091,57.120144,43.053799],
[-51.306797,-23.228277,"ID14_9_Agricola",67.543406,61.256539,47.127487],
[-51.305466,-23.2296,"ID14_10_Agricola",43.607983,56.619605,43.812723],
[-51.306094,-23.226512,"ID14_11_Agricola",52.173403,59.922306,46.302132],
[-51.30993,-23.230164,"ID14_12_Agricola",55.651548,60.450195,48.016161],
[-51.307545,-23.230092,"ID14_13_Agricola",58.160191,59.69544,45.795923],
[-51.307373,-23.229119,"ID14_14_Agricola",65.357245,54.757927,40.759569],
[-51.308311,-23.231157,"ID14_15_Agricola",62.023969,58.082753,44.253558],
[-51.307558,-23.227576,"ID14_16_Agricola",59.844368,58.906886,45.684296],
[-51.305654,-23.228712,"ID14_17_Agricola",49.990799,69.095444,56.297457],
[-51.310393,-23.228874,"ID14_18_Agricola",58.323683,74.028788,53.180373],
[-51.30879,-23.22948,"ID14_19_Agricola",49.953164,59.70578,44.630852],
[-51.311261,-23.229776,"ID14_20_Agricola",56.634559,68.653831,53.16692],
[-51.013565,-23.679579,"ID15_1_Agricola",75.698233,76.078974,61.308961],
[-51.010922,-23.677016,"ID15_1_Mata",74.235807,83.911152,70.62897],
[-51.021429,-23.677154,"ID15_2_Agricola",66.475397,72.26545,57.00168],
[-51.019433,-23.677507,"ID15_3_Agricola",62.893519,57.88346,40.899157],
[-51.012171,-23.68111,"ID15_4_Agricola",73.140114,60.42618,48.135681],
[-51.018602,-23.6808,"ID15_5_Agricola",75.452133,77.931201,59.583814],
[-51.016882,-23.685108,"ID15_6_Agricola",59.899069,50.659278,38.230358],
[-51.018888,-23.679104,"ID15_7_Agricola",77.25355,72.664202,55.943344],
[-51.017743,-23.683002,"ID15_8_Agricola",57.113195,53.025998,38.097273],
[-51.015714,-23.683392,"ID15_9_Agricola",76.150463,72.597826,55.353248],
[-51.014624,-23.679334,"ID15_10_Agricola",50.910103,41.650911,30.760909],
[-51.017655,-23.67624,"ID15_11_Agricola",75.926544,71.004763,55.283204],
[-51.014473,-23.677521,"ID15_12_Agricola",63.647941,68.091253,48.054518],
[-51.016386,-23.677962,"ID15_13_Agricola",67.01824,62.158499,45.428412],
[-51.016941,-23.679787,"ID15_14_Agricola",72.359453,83.975137,65.765058],
[-51.020167,-23.675159,"ID15_15_Agricola",78.74088,86.238347,65.239115],
[-51.012576,-23.678089,"ID15_16_Agricola",67.385639,72.717902,57.415775],
[-51.017312,-23.681333,"ID15_17_Agricola",63.232289,63.151905,46.801003],
[-51.014843,-23.680545,"ID15_18_Agricola",66.320465,62.38592,51.422038],
[-51.018333,-23.684925,"ID15_19_Agricola",54.019404,47.900977,36.011454],
[-51.015497,-23.681553,"ID15_20_Agricola",64.620001,60.068231,41.548958],
[-51.140176,-22.960634,"ID16_1_Agricola",25.65679,37.75628,21.99981],
[-51.14292,-22.957636,"ID16_1_Mata",62.113415,79.206119,57.554363],
[-51.143849,-22.955571,"ID16_2_Agricola",52.413832,54.698723,39.091514],
[-51.138924,-22.960799,"ID16_3_Agricola",64.179778,92.636618,60.969413],
[-51.144888,-22.959159,"ID16_4_Agricola",62.488207,72.156436,50.711755],
[-51.146548,-22.951019,"ID16_5_Agricola",55.393607,56.670971,40.784029],
[-51.144603,-22.957659,"ID16_6_Agricola",48.056742,58.572841,39.354291],
[-51.145435,-22.952373,"ID16_7_Agricola",44.952945,52.832431,37.53653],
[-51.141509,-22.958543,"ID16_8_Agricola",61.06603,61.660628,41.027739],
[-51.141696,-22.957158,"ID16_9_Agricola",46.622724,77.922418,49.917531],
[-51.146929,-22.955256,"ID16_10_Agricola",52.822536,50.255356,39.344952],
[-51.146697,-22.957397,"ID16_11_Agricola",46.22197,53.334915,38.107558],
[-51.147724,-22.954209,"ID16_12_Agricola",62.347007,53.940354,40.88576],
[-51.143508,-22.959341,"ID16_13_Agricola",41.151873,50.741107,35.217229],
[-51.147751,-22.950389,"ID16_14_Agricola",36.617837,38.009329,24.210486],
[-51.145766,-22.957269,"ID16_15_Agricola",48.491184,44.180678,31.681603],
[-51.145456,-22.955635,"ID16_16_Agricola",53.744285,56.025618,39.497771],
[-51.14616,-22.959659,"ID16_17_Agricola",56.334869,69.813509,48.632662],
[-51.143623,-22.952217,"ID16_18_Agricola",48.348927,50.651717,36.381465],
[-51.141901,-22.960371,"ID16_19_Agricola",36.564637,34.549918,21.291528],
[-51.147501,-22.952367,"ID16_20_Agricola",45.822106,44.400762,30.27588],
[-55.648668,-22.384485,"ID17_1_Agricola",54.105792,93.118256,70.929104],
[-55.639829,-22.3901,"ID17_1_Mata",53.848407,72.684882,67.424219],
[-55.650911,-22.386294,"ID17_2_Agricola",62.933378,104.132114,84.440098],
[-55.64553,-22.396031,"ID17_3_Agricola",63.846678,84.131791,76.249359],
[-55.648962,-22.38962,"ID17_4_Agricola",66.236968,94.652893,81.532925],
[-55.640916,-22.390887,"ID17_5_Agricola",68.565275,66.474841,62.721577],
[-55.647631,-22.387062,"ID17_6_Agricola",67.745589,77.93576,78.074514],
[-55.64238,-22.388633,"ID17_7_Agricola",46.141586,60.794246,58.33658],
[-55.652657,-22.38944,"ID17_8_Agricola",66.371665,80.573762,79.573796],
[-55.64691,-22.393807,"ID17_9_Agricola",60.464315,81.898601,74.287229],
[-55.644293,-22.389033,"ID17_10_Agricola",64.317754,77.258998,68.746834],
[-55.651514,-22.391468,"ID17_11_Agricola",70.436014,102.668299,79.395128],
[-55.650032,-22.396932,"ID17_12_Agricola",53.62282,78.776403,65.051607],
[-55.644842,-22.386441,"ID17_13_Agricola",67.091398,93.039873,73.180306],
[-55.650615,-22.394077,"ID17_14_Agricola",65.928495,100.858153,79.193778],
[-55.642752,-22.391226,"ID17_15_Agricola",67.045091,99.508521,87.650796],
[-55.648489,-22.395147,"ID17_16_Agricola",67.972678,74.098887,69.905901],
[-55.64887,-22.39237,"ID17_17_Agricola",54.828527,76.483507,69.828185],
[-55.64643,-22.388579,"ID17_18_Agricola",64.592261,75.965068,69.056363],
[-55.64658,-22.39092,"ID17_19_Agricola",59.074714,75.644199,79.584358],
[-55.650647,-22.388364,"ID17_20_Agricola",63.434028,75.70268,79.207453],
[-54.603623,-19.377914,"ID18_1_Agricola",58.505576,68.696525,54.451955],
[-54.610207,-19.381772,"ID18_1_Mata",37.898314,63.68741,53.984271],
[-54.609295,-19.375057,"ID18_2_Agricola",41.405478,29.869178,28.132468],
[-54.611276,-19.375052,"ID18_3_Agricola",51.982949,49.946827,43.863311],
[-54.610678,-19.376827,"ID18_4_Agricola",47.859506,36.47786,32.025709],
[-54.606264,-19.377665,"ID18_5_Agricola",52.944001,41.996352,45.271646],
[-54.610899,-19.375578,"ID18_6_Agricola",50.415179,44.309482,39.925875],
[-54.60864,-19.378098,"ID18_7_Agricola",50.928059,47.215988,40.941184],
[-54.606469,-19.379129,"ID18_8_Agricola",56.034846,58.352702,48.014549],
[-54.604491,-19.377486,"ID18_9_Agricola",54.073994,51.715001,44.325492],
[-54.6082,-19.377268,"ID18_10_Agricola",53.790982,55.354304,47.066282],
[-54.609628,-19.376146,"ID18_11_Agricola",50.456983,41.430271,42.13872],
[-54.610133,-19.378665,"ID18_12_Agricola",52.684671,43.277329,36.847427],
[-54.603122,-19.379034,"ID18_13_Agricola",56.17688,59.819741,48.637109],
[-54.609266,-19.376924,"ID18_14_Agricola",49.366682,42.102141,33.994455],
[-54.605717,-19.375798,"ID18_15_Agricola",55.675897,52.099689,42.894865],
[-54.607094,-19.378373,"ID18_16_Agricola",52.58444,45.481724,38.363275],
[-54.605731,-19.37478,"ID18_17_Agricola",56.067367,52.244948,43.776701],
[-54.605929,-19.376658,"ID18_18_Agricola",52.849108,46.365783,38.37973],
[-54.607561,-19.37498,"ID18_19_Agricola",57.450631,56.866094,45.066961],
[-54.602971,-19.378338,"ID18_20_Agricola",62.954113,72.907856,60.535027],
[-54.40382,-20.009591,"ID19_1_Agricola",34.763886,5.724233,9.875138],
[-54.40034,-20.009183,"ID19_1_Mata",33.744519,16.373694,18.609442],
[-54.405101,-20.008146,"ID19_2_Agricola",40.365431,12.454714,17.681021],
[-54.406613,-20.007243,"ID19_3_Agricola",41.60138,12.621153,15.402635],
[-54.403463,-20.005924,"ID19_4_Agricola",42.968244,9.041777,13.358731],
[-54.406197,-20.006548,"ID19_5_Agricola",39.321103,11.226993,14.509403],
[-54.402812,-20.009723,"ID19_6_Agricola",44.178177,10.839414,11.960235],
[-54.404616,-20.005133,"ID19_7_Agricola",38.458224,10.0791,11.033426],
[-54.40066,-20.008431,"ID19_8_Agricola",68.487503,32.687628,34.193192],
[-54.404829,-20.006869,"ID19_9_Agricola",38.312576,13.005452,14.696021],
[-54.401808,-20.008371,"ID19_10_Agricola",41.988625,10.398024,13.856879],
[-54.405144,-20.0059,"ID19_11_Agricola",38.840799,11.209537,12.74373],
[-54.404198,-20.008588,"ID19_12_Agricola",41.956716,13.918974,18.355948],
[-54.402824,-20.006779,"ID19_13_Agricola",37.235061,10.178218,13.808015],
[-54.40307,-20.008751,"ID19_14_Agricola",41.48475,13.039195,17.696531],
[-54.402457,-20.007606,"ID19_15_Agricola",33.812562,9.019318,12.321574],
[-54.40346,-20.007839,"ID19_16_Agricola",39.251337,12.224402,15.267105],
[-54.404017,-20.006417,"ID19_17_Agricola",27.25419,7.339867,10.425764],
[-54.404175,-20.007396,"ID19_18_Agricola",36.564581,10.601041,12.526815],
[-54.401349,-20.007492,"ID19_19_Agricola",26.315985,10.411255,11.694845],
[-54.405643,-20.007372,"ID19_20_Agricola",30.787315,9.634986,13.129975],
[-51.601352,-17.497111,"ID20_1_Agricola",70.397768,90.032803,75.212759],
[-51.594292,-17.518766,"ID20_1_Mata",48.971599,63.050285,60.785797],
[-51.605781,-17.505221,"ID20_2_Agricola",71.962202,86.102316,69.862707],
[-51.602008,-17.503148,"ID20_3_Agricola",69.195229,81.575841,67.670097],
[-51.598283,-17.502768,"ID20_4_Agricola",79.927131,92.286285,79.739123],
[-51.598679,-17.505104,"ID20_5_Agricola",76.292387,89.13518,77.464461],
[-51.603862,-17.510543,"ID20_6_Agricola",72.606832,69.961714,66.107219],
[-51.601863,-17.51457,"ID20_7_Agricola",59.347776,62.090066,56.015],
[-51.599744,-17.511734,"ID20_8_Agricola",68.795476,69.713501,57.407214],
[-51.601304,-17.499768,"ID20_9_Agricola",77.946322,79.320302,72.680879],
[-51.607709,-17.499212,"ID20_10_Agricola",75.807302,93.069336,76.773802],
[-51.596902,-17.509985,"ID20_11_Agricola",78.303326,91.110985,79.813503],
[-51.593821,-17.513649,"ID20_12_Agricola",78.504508,88.252065,77.08978],
[-51.602527,-17.508219,"ID20_13_Agricola",70.142273,83.628139,69.699215],
[-51.60509,-17.500983,"ID20_14_Agricola",87.570523,98.3514,83.058056],
[-51.596598,-17.506228,"ID20_15_Agricola",63.3189,84.113724,71.840625],
[-51.60092,-17.51835,"ID20_16_Agricola",77.26289,73.530305,64.800337],
[-51.591651,-17.519616,"ID20_17_Agricola",66.758076,81.209609,71.566229],
[-51.592482,-17.51672,"ID20_18_Agricola",84.513644,86.012037,76.583404],
[-51.598336,-17.514582,"ID20_19_Agricola",70.640366,80.038979,73.353082],
[-51.596406,-17.517354,"ID20_20_Agricola",80.523953,81.819717,73.010087],
[-48.39833,-16.420031,"ID21_1_Agricola",60.401442,59.695662,52.336561],
[-49.094585,-16.975611,"ID21_1_Mata",62.772331,51.392742,37.829048],
[-48.384155,-16.423938,"ID21_2_Agricola",72.87528,50.674843,46.1646],
[-48.381979,-16.423674,"ID21_3_Agricola",102.526487,75.72714,78.526745],
[-48.396168,-16.417546,"ID21_4_Agricola",56.311076,42.754387,38.570962],
[-48.392167,-16.423085,"ID21_5_Agricola",64.54134,51.718114,41.305748],
[-48.388549,-16.422671,"ID21_6_Agricola",68.62509,49.04509,46.284565],
[-48.388202,-16.424252,"ID21_7_Agricola",55.379709,59.15949,50.386939],
[-48.394736,-16.416557,"ID21_8_Agricola",50.503791,52.573156,45.261974],
[-48.390816,-16.425038,"ID21_9_Agricola",91.523802,73.773848,66.463222],
[-48.396798,-16.420442,"ID21_10_Agricola",71.914172,57.307985,47.729869],
[-48.393458,-16.42437,"ID21_11_Agricola",61.57991,52.846106,47.193085],
[-48.386372,-16.424737,"ID21_12_Agricola",99.168251,72.745142,63.838117],
[-48.394636,-16.422009,"ID21_13_Agricola",69.558514,52.117812,44.247665],
[-48.395526,-16.423122,"ID21_14_Agricola",67.511163,51.94498,43.172874],
[-48.398708,-16.418297,"ID21_15_Agricola",72.551019,54.04581,43.235692],
[-48.385624,-16.423608,"ID21_16_Agricola",73.752668,55.067623,48.082647],
[-48.394128,-16.420489,"ID21_17_Agricola",57.177791,66.859084,53.69342],
[-48.394533,-16.418659,"ID21_18_Agricola",71.648559,54.22042,47.997316],
[-48.389996,-16.42332,"ID21_19_Agricola",61.006992,51.818122,42.273027],
[-48.391898,-16.420768,"ID21_20_Agricola",59.014843,63.304946,55.802199],
[-49.099376,-16.982525,"ID22_1_Agricola",55.787578,72.216919,56.775982],
[-48.391577,-16.425825,"ID22_1_Mata",46.539893,97.775703,76.65923],
[-49.090385,-16.979067,"ID22_2_Agricola",75.775949,102.3551,82.985844],
[-49.091711,-16.980201,"ID22_3_Agricola",63.333186,91.145285,76.413185],
[-49.093238,-16.973641,"ID22_4_Agricola",57.306039,77.658473,62.718186],
[-49.095895,-16.974352,"ID22_5_Agricola",59.273062,82.35072,67.201857],
[-49.099797,-16.973743,"ID22_6_Agricola",64.759978,90.727743,73.991264],
[-49.092179,-16.975426,"ID22_7_Agricola",54.592711,73.951572,64.112513],
[-49.091662,-16.976921,"ID22_8_Agricola",61.783206,81.684687,68.073519],
[-49.093269,-16.978302,"ID22_9_Agricola",51.197952,77.179059,63.404065],
[-49.095975,-16.981953,"ID22_10_Agricola",53.14335,77.310253,62.707068],
[-49.095609,-16.972771,"ID22_11_Agricola",54.276845,80.688446,69.311803],
[-49.096598,-16.976184,"ID22_12_Agricola",51.038518,75.48393,58.482506],
[-49.098597,-16.979565,"ID22_13_Agricola",56.375673,89.540214,74.32542],
[-49.093884,-16.976471,"ID22_14_Agricola",61.281444,90.280071,74.380232],
[-49.097578,-16.974737,"ID22_15_Agricola",49.258391,77.710506,64.306191],
[-49.094119,-16.98256,"ID22_16_Agricola",60.330731,99.92523,83.829044],
[-49.099981,-16.980682,"ID22_17_Agricola",42.762781,82.509821,70.259847],
[-49.097514,-16.9836,"ID22_18_Agricola",50.151901,83.410835,63.189873],
[-49.093821,-16.979878,"ID22_19_Agricola",44.215534,79.985334,63.773854],
[-49.098464,-16.977125,"ID22_20_Agricola",50.878972,85.90836,71.312235],
[-48.857915,-18.517308,"ID23_1_Agricola",52.581161,62.130258,57.14099],
[-48.856648,-18.523295,"ID23_1_Mata",41.137364,38.55523,37.972361],
[-48.867051,-18.523131,"ID23_2_Agricola",60.5457,61.049519,55.566661],
[-48.866208,-18.518395,"ID23_3_Agricola",62.409713,78.642763,62.97218],
[-48.860445,-18.524964,"ID23_4_Agricola",58.007094,46.636566,51.62639],
[-48.867669,-18.515952,"ID23_5_Agricola",75.222543,58.000868,66.373666],
[-48.865595,-18.524738,"ID23_6_Agricola",62.544076,44.066662,56.407637],
[-48.859709,-18.519253,"ID23_7_Agricola",54.470856,60.931333,69.126574],
[-48.863705,-18.514536,"ID23_8_Agricola",68.026156,46.515989,61.119897],
[-48.8574,-18.520571,"ID23_9_Agricola",67.929039,66.716494,74.851975],
[-48.863111,-18.521569,"ID23_10_Agricola",69.40425,64.794055,77.848315],
[-48.863473,-18.517721,"ID23_11_Agricola",73.280425,85.605891,85.988911],
[-48.867488,-18.520949,"ID23_12_Agricola",58.159802,60.780071,43.023891],
[-48.85944,-18.521848,"ID23_13_Agricola",62.651032,66.396736,55.920607],
[-48.865135,-18.521349,"ID23_14_Agricola",67.136426,72.760874,60.90754],
[-48.861503,-18.521289,"ID23_15_Agricola",65.250233,67.617953,57.582992],
[-48.862998,-18.519672,"ID23_16_Agricola",65.065171,73.323452,59.51049],
[-48.868845,-18.518791,"ID23_17_Agricola",62.705233,63.841119,50.41618],
[-48.860835,-18.515993,"ID23_18_Agricola",57.462749,42.612797,42.677005],
[-48.862648,-18.524482,"ID23_19_Agricola",60.030374,41.579532,39.630799],
[-48.860682,-18.514377,"ID23_20_Agricola",66.78337,31.029523,34.352459],
[-52.159736,-13.039572,"ID24_1_Agricola",30.850855,26.261618,29.22705],
[-52.156363,-13.043705,"ID24_1_Mata",34.542246,34.295479,36.911245],
[-52.164205,-13.038228,"ID24_2_Agricola",29.840604,25.970322,24.944117],
[-52.158561,-13.040983,"ID24_3_Agricola",41.539396,36.664089,37.943676],
[-52.161585,-13.042939,"ID24_4_Agricola",40.116774,41.668255,35.467776],
[-52.163538,-13.041223,"ID24_5_Agricola",43.0389,40.988158,43.768251],
[-52.168145,-13.044755,"ID24_6_Agricola",22.694082,26.980962,28.921189],
[-52.164429,-13.043855,"ID24_7_Agricola",32.709698,30.486624,31.208414],
[-52.166675,-13.037838,"ID24_8_Agricola",35.700201,39.101854,40.098818],
[-52.166386,-13.047636,"ID24_9_Agricola",42.75939,41.893731,45.286434],
[-52.168591,-13.048618,"ID24_10_Agricola",38.119399,38.435988,39.438289],
[-52.164745,-13.050903,"ID24_11_Agricola",38.617547,36.927255,35.224622],
[-52.157828,-13.044294,"ID24_12_Agricola",45.649219,41.458456,42.946286],
[-52.157816,-13.048187,"ID24_13_Agricola",35.304228,37.231114,38.078984],
[-52.167648,-13.040498,"ID24_14_Agricola",26.857773,26.176341,26.633186],
[-52.167411,-13.042507,"ID24_15_Agricola",39.723803,44.326493,50.460152],
[-52.16494,-13.048988,"ID24_16_Agricola",30.410576,31.278903,31.162608],
[-52.159404,-13.043022,"ID24_17_Agricola",39.673215,38.741848,38.220852],
[-52.161091,-13.047837,"ID24_18_Agricola",29.788905,37.033656,34.447909],
[-52.163158,-13.0461,"ID24_19_Agricola",33.867097,36.410373,38.976886],
[-52.162889,-13.04883,"ID24_20_Agricola",28.852312,29.042266,32.458428],
[-55.820188,-13.903922,"ID25_1_Agricola",43.547722,47.924547,44.992303],
[-55.825897,-13.914246,"ID25_1_Mata",35.908666,40.201939,38.0344],
[-55.823687,-13.910575,"ID25_2_Agricola",39.587272,44.430781,44.146157],
[-55.817366,-13.904734,"ID25_3_Agricola",43.313074,46.533556,46.775654],
[-55.817857,-13.906923,"ID25_4_Agricola",47.160564,46.996238,45.360981],
[-55.82002,-13.909052,"ID25_5_Agricola",48.612094,53.533096,46.886112],
[-55.818486,-13.911447,"ID25_6_Agricola",43.003267,44.387698,44.454852],
[-55.822134,-13.906766,"ID25_7_Agricola",56.295344,61.168316,50.767791],
[-55.818503,-13.91409,"ID25_8_Agricola",52.588221,51.661745,46.401083],
[-55.826652,-13.909219,"ID25_9_Agricola",41.775712,41.549013,40.984156],
[-55.823199,-13.916811,"ID25_10_Agricola",53.98655,46.475575,45.928729],
[-55.825658,-13.906898,"ID25_11_Agricola",40.434641,45.316063,41.225419],
[-55.820593,-13.912211,"ID25_12_Agricola",42.783628,51.896616,48.539436],
[-55.823703,-13.904801,"ID25_13_Agricola",47.493719,52.769558,48.71338],
[-55.821892,-13.914145,"ID25_14_Agricola",48.521703,47.76339,44.194131],
[-55.824886,-13.902674,"ID25_15_Agricola",56.093828,66.33075,61.971769],
[-55.827483,-13.901068,"ID25_16_Agricola",37.781963,52.423005,47.632418],
[-55.82924,-13.906955,"ID25_17_Agricola",52.275967,50.212884,45.869747],
[-55.824663,-13.913865,"ID25_18_Agricola",40.541098,42.894309,41.326706],
[-55.828742,-13.904401,"ID25_19_Agricola",38.334368,47.917154,46.897286],
[-55.819746,-13.917135,"ID25_20_Agricola",37.462427,42.29971,38.3854],
[-55.531709,-13.667315,"ID26_1_Agricola",41.986568,49.607501,38.585193],
[-55.54214,-13.665497,"ID26_1_Mata",25.689144,23.393247,23.35539],
[-55.529538,-13.666296,"ID26_2_Agricola",32.318672,50.9051,38.391849],
[-55.529923,-13.671799,"ID26_3_Agricola",39.661597,56.537386,41.914022],
[-55.524637,-13.671039,"ID26_4_Agricola",42.750551,48.474618,43.214178],
[-55.527704,-13.6759,"ID26_5_Agricola",35.182151,43.814613,36.653082],
[-55.534884,-13.667244,"ID26_6_Agricola",41.183337,51.601485,45.210052],
[-55.528408,-13.668594,"ID26_7_Agricola",55.706916,59.352223,49.886733],
[-55.5332,-13.674333,"ID26_8_Agricola",43.218069,52.185466,43.645117],
[-55.530969,-13.674243,"ID26_9_Agricola",38.363998,46.953989,40.626485],
[-55.525376,-13.673141,"ID26_10_Agricola",37.618526,49.521169,44.406377],
[-55.533839,-13.669854,"ID26_11_Agricola",43.660071,71.809105,60.391936],
[-55.525382,-13.677697,"ID26_12_Agricola",49.892793,37.726205,31.634573],
[-55.529809,-13.675969,"ID26_13_Agricola",49.698837,52.694121,40.355091],
[-55.52451,-13.675183,"ID26_14_Agricola",53.985883,59.197514,52.567986],
[-55.527995,-13.673188,"ID26_15_Agricola",59.881725,62.754098,46.967331],
[-55.522428,-13.676046,"ID26_16_Agricola",59.678485,73.114542,61.148026],
[-55.526971,-13.6707,"ID26_17_Agricola",45.857851,57.270239,48.770694],
[-55.525754,-13.668269,"ID26_18_Agricola",40.451319,47.927049,40.917558],
[-55.526193,-13.665833,"ID26_19_Agricola",37.523688,46.946484,37.919105],
[-55.531212,-13.670282,"ID26_20_Agricola",45.104763,52.507836,44.70879],
[-57.474762,-13.615837,"ID27_1_Agricola",64.670588,65.391767,59.11574],
[-57.433521,-13.660915,"ID27_1_Mata",68.647605,-9999,37.253628],
[-57.47327,-13.611483,"ID27_2_Agricola",64.126077,66.244195,62.768273],
[-57.476177,-13.620221,"ID27_3_Agricola",67.1123,64.582032,54.461017],
[-57.477699,-13.623997,"ID27_4_Agricola",69.547007,64.84581,58.637159],
[-57.473631,-13.621105,"ID27_5_Agricola",79.432707,70.17118,62.466082],
[-57.474331,-13.624265,"ID27_6_Agricola",62.289526,58.506577,53.4158],
[-57.457711,-13.627625,"ID27_7_Agricola",62.058602,64.677259,62.145324],
[-57.4708,-13.622705,"ID27_8_Agricola",53.82467,64.317531,54.743306],
[-57.468659,-13.620525,"ID27_9_Agricola",78.614245,71.71877,62.195244],
[-57.472241,-13.617926,"ID27_10_Agricola",74.285005,72.096843,62.957004],
[-57.471204,-13.614148,"ID27_11_Agricola",67.209973,69.502145,55.409895],
[-57.46905,-13.616448,"ID27_12_Agricola",45.477888,56.973162,51.34549],
[-57.459954,-13.624591,"ID27_13_Agricola",63.240739,63.496845,59.879056],
[-57.461169,-13.627229,"ID27_14_Agricola",66.308402,65.036542,56.459893],
[-57.462469,-13.62474,"ID27_15_Agricola",54.976343,57.809247,50.734436],
[-57.465138,-13.626239,"ID27_16_Agricola",84.117727,81.377215,70.098134],
[-57.463094,-13.621912,"ID27_17_Agricola",60.872685,69.372174,59.976006],
[-57.466331,-13.622992,"ID27_18_Agricola",59.482472,68.656722,53.378999],
[-57.469393,-13.624948,"ID27_19_Agricola",73.175525,75.360352,64.19273],
[-57.466014,-13.619476,"ID27_20_Agricola",64.481024,73.084635,62.767439],
[-53.897104,-15.143077,"ID28_1_Agricola",63.559552,70.342177,59.765484],
[-53.895914,-15.127077,"ID28_1_Mata",55.476326,108.529285,83.462034],
[-53.89155,-15.140633,"ID28_2_Agricola",53.118779,67.441397,56.80828],
[-53.886563,-15.140536,"ID28_3_Agricola",48.547275,65.997817,57.265458],
[-53.89061,-15.137601,"ID28_4_Agricola",51.970886,65.186192,53.541268],
[-53.893836,-15.14726,"ID28_5_Agricola",55.190145,66.464056,58.879646],
[-53.887477,-15.12905,"ID28_6_Agricola",59.608274,78.832772,57.499662],
[-53.886826,-15.131295,"ID28_7_Agricola",51.609101,67.920756,53.077197],
[-53.890051,-15.130733,"ID28_8_Agricola",60.737377,80.480703,59.413706],
[-53.892518,-15.132665,"ID28_9_Agricola",52.408718,71.375775,56.985058],
[-53.894276,-15.138808,"ID28_10_Agricola",40.22612,57.639306,47.218767],
[-53.886736,-15.134512,"ID28_11_Agricola",48.819669,73.337072,57.306206],
[-53.886865,-15.137602,"ID28_12_Agricola",47.274414,66.792876,47.199644],
[-53.894057,-15.144653,"ID28_13_Agricola",59.872886,73.062954,54.029132],
[-53.890067,-15.133855,"ID28_14_Agricola",51.103392,68.685684,49.860773],
[-53.887104,-15.142672,"ID28_15_Agricola",42.041936,58.189598,48.766914],
[-53.890213,-15.144593,"ID28_16_Agricola",55.169298,72.351282,53.812051],
[-53.888664,-15.139174,"ID28_17_Agricola",45.205771,62.027916,50.804481],
[-53.894153,-15.141519,"ID28_18_Agricola",47.208094,63.618812,53.250529],
[-53.893022,-15.135937,"ID28_19_Agricola",50.708364,69.770649,53.820056],
[-53.890271,-15.142564,"ID28_20_Agricola",53.78192,74.407638,64.012727],
[-54.138143,-14.997128,"ID29_1_Agricola",39.371524,23.210298,26.198744],
[-54.150624,-15.013515,"ID29_1_Mata",46.425043,18.629288,22.184482],
[-54.133839,-15.004412,"ID29_2_Agricola",40.798427,38.669858,43.367831],
[-54.141264,-15.00274,"ID29_3_Agricola",42.882857,21.529512,20.33559],
[-54.147153,-15.002354,"ID29_4_Agricola",50.038496,34.968127,37.732042],
[-54.144239,-14.998167,"ID29_5_Agricola",44.381528,30.68714,29.724197],
[-54.137151,-15.00091,"ID29_6_Agricola",45.996383,27.057677,30.170313],
[-54.135291,-15.007117,"ID29_7_Agricola",28.216744,31.674876,30.331582],
[-54.141671,-14.997078,"ID29_8_Agricola",45.972312,25.970322,27.061679],
[-54.145589,-15.000189,"ID29_9_Agricola",31.59149,23.881278,23.807954],
[-54.146879,-15.005122,"ID29_10_Agricola",30.543938,19.205708,17.978209],
[-54.144743,-15.008434,"ID29_11_Agricola",51.171991,20.656348,25.481958],
[-54.140726,-14.999638,"ID29_12_Agricola",45.546598,26.56959,26.248331],
[-54.143658,-15.003294,"ID29_13_Agricola",38.661908,26.81708,22.560387],
[-54.137603,-15.004203,"ID29_14_Agricola",33.062921,21.738756,18.990405],
[-54.139707,-15.005996,"ID29_15_Agricola",54.736969,29.649928,29.349905],
[-54.135559,-15.002073,"ID29_16_Agricola",45.61731,45.644382,41.755199],
[-54.142762,-15.006361,"ID29_17_Agricola",29.59506,18.226867,17.543879],
[-54.140715,-15.00962,"ID29_18_Agricola",36.401701,20.055357,19.48255],
[-54.137552,-15.008856,"ID29_19_Agricola",39.436121,25.81817,29.114756],
[-54.134974,-14.99957,"ID29_20_Agricola",44.477978,34.756993,37.18653],
[-55.091495,-16.353946,"ID30_1_Agricola",48.299229,43.387343,45.49968],
[-55.084823,-16.351721,"ID30_1_Mata",60.922105,35.720158,41.700331],
[-55.092262,-16.354486,"ID30_2_Agricola",51.256656,46.948874,50.643101],
[-55.087688,-16.354998,"ID30_3_Agricola",44.831924,33.285784,41.243876],
[-55.085079,-16.355181,"ID30_4_Agricola",45.86958,47.369307,53.360209],
[-55.089045,-16.356603,"ID30_5_Agricola",46.536558,40.081029,39.246723],
[-55.092733,-16.352194,"ID30_6_Agricola",56.95137,57.642363,56.951482],
[-55.088473,-16.353885,"ID30_7_Agricola",62.279853,28.123685,25.706322],
[-55.089468,-16.353042,"ID30_8_Agricola",79.630054,51.65791,49.790617],
[-55.083991,-16.35427,"ID30_9_Agricola",47.466702,58.804432,47.102638],
[-55.090271,-16.35711,"ID30_10_Agricola",54.003894,49.38625,40.040114],
[-55.089449,-16.354778,"ID30_11_Agricola",58.790312,36.874055,27.333852],
[-55.086484,-16.354252,"ID30_12_Agricola",54.947825,41.652745,35.655117],
[-55.085381,-16.354279,"ID30_13_Agricola",42.285146,45.989156,33.861538],
[-55.089926,-16.355868,"ID30_14_Agricola",52.891579,41.164381,28.819514],
[-55.091179,-16.356108,"ID30_15_Agricola",48.538936,48.721663,41.815571],
[-55.087034,-16.355759,"ID30_16_Agricola",45.753007,49.802458,40.572062],
[-55.092544,-16.353281,"ID30_17_Agricola",51.717281,44.109856,40.649388],
[-55.090521,-16.354193,"ID30_18_Agricola",52.793573,27.77691,27.603911],
[-55.093565,-16.351993,"ID30_19_Agricola",54.970061,45.084695,43.102218],
[-55.09138,-16.352836,"ID30_20_Agricola",56.50242,43.134628,38.967991],
[-54.092276,-16.841016,"ID31_1_Agricola",40.229289,61.066141,49.462298],
[-54.103601,-16.837174,"ID31_1_Mata",35.977877,57.972961,48.532821],
[-54.092631,-16.838549,"ID31_2_Agricola",39.469586,58.093426,47.543139],
[-54.093105,-16.831453,"ID31_3_Agricola",33.690096,48.363325,41.475967],
[-54.095345,-16.838591,"ID31_4_Agricola",52.300149,70.315382,62.030584],
[-54.089897,-16.836037,"ID31_5_Agricola",37.723037,61.964209,47.791408],
[-54.091605,-16.835517,"ID31_6_Agricola",40.041782,56.760805,43.115115],
[-54.096349,-16.837575,"ID31_7_Agricola",43.369276,61.849581,48.99528],
[-54.096308,-16.835614,"ID31_8_Agricola",46.724733,69.975334,55.209046],
[-54.093658,-16.834769,"ID31_9_Agricola",36.644966,52.579604,41.768041],
[-54.089766,-16.840063,"ID31_10_Agricola",34.77973,50.787581,39.393983],
[-54.090483,-16.8388,"ID31_11_Agricola",45.528364,66.913563,50.751225],
[-54.090908,-16.841091,"ID31_12_Agricola",43.692536,61.396461,49.919421],
[-54.097757,-16.834572,"ID31_13_Agricola",35.665012,60.175911,47.834435],
[-54.092473,-16.833532,"ID31_14_Agricola",44.749649,59.348387,48.898719],
[-54.093812,-16.839342,"ID31_15_Agricola",47.209595,71.572344,57.797461],
[-54.09366,-16.840869,"ID31_16_Agricola",51.189335,60.480492,49.157327],
[-54.094776,-16.833275,"ID31_17_Agricola",45.72977,59.732741,46.442387],
[-54.088767,-16.838282,"ID31_18_Agricola",39.303537,59.413929,47.016084],
[-54.093054,-16.836854,"ID31_19_Agricola",44.220648,65.653488,51.976667],
[-54.094894,-16.836445,"ID31_20_Agricola",37.112706,56.117287,47.224326],
[-55.930664,-13.074187,"ID32_1_Agricola",33.230138,19.745939,20.579911],
[-58.770991,-13.626362,"ID32_1_Mata",42.58698,47.169599,25.295937],
[-55.930669,-13.074176,"ID32_2_Agricola",42.576552,28.185613,25.686976],
[-55.930699,-13.074194,"ID32_3_Agricola",45.319121,28.036852,29.147999],
[-55.930672,-13.074198,"ID32_4_Agricola",53.920897,32.783522,35.823223],
[-55.930674,-13.074197,"ID32_5_Agricola",48.307456,31.35812,32.443752],
[-55.930707,-13.074224,"ID32_6_Agricola",44.707067,22.823998,36.014178],
[-55.930687,-13.07422,"ID32_7_Agricola",46.514044,30.979436,38.63995],
[-55.930682,-13.074181,"ID32_8_Agricola",51.583085,35.769745,36.629067],
[-55.930697,-13.074229,"ID32_9_Agricola",46.941258,32.758784,28.277004],
[-55.930683,-13.07419,"ID32_10_Agricola",56.980166,67.780167,45.704309],
[-55.930682,-13.074207,"ID32_11_Agricola",33.984727,24.769451,20.907007],
[-55.930699,-13.074189,"ID32_12_Agricola",47.97469,25.181434,26.261673],
[-55.930685,-13.074218,"ID32_13_Agricola",50.443641,28.087495,32.08647],
[-55.930673,-13.074198,"ID32_14_Agricola",43.111446,26.420329,26.513332],
[-55.930676,-13.074176,"ID32_15_Agricola",50.521024,34.209202,33.428319],
[-55.930676,-13.074176,"ID32_16_Agricola",48.24147,44.855327,39.450129],
[-55.930674,-13.074184,"ID32_17_Agricola",54.589209,36.526446,40.979708],
[-55.930685,-13.074188,"ID32_18_Agricola",47.171182,30.896106,27.928617],
[-55.930708,-13.074215,"ID32_19_Agricola",45.606803,28.886056,18.812293],
[-55.930712,-13.074234,"ID32_20_Agricola",38.394239,23.01006,24.685009],
[-56.132356,-12.310446,"ID33_1_Agricola",56.109807,55.337541,48.237497],
[-56.128509,-12.305284,"ID33_1_Mata",43.035375,50.293519,48.7342],
[-56.134102,-12.30771,"ID33_2_Agricola",52.522873,47.808337,40.091013],
[-56.127707,-12.311341,"ID33_3_Agricola",65.184433,64.491995,55.512596],
[-56.130451,-12.312551,"ID33_4_Agricola",67.342353,59.146227,45.403761],
[-56.128466,-12.307097,"ID33_5_Agricola",51.572828,45.326545,37.610945],
[-56.130811,-12.317981,"ID33_6_Agricola",58.783887,58.209746,47.872044],
[-56.125649,-12.307946,"ID33_7_Agricola",61.957615,56.114421,54.37182],
[-56.123761,-12.307556,"ID33_8_Agricola",55.195952,48.568539,44.599419],
[-56.12723,-12.313155,"ID33_9_Agricola",63.904902,64.218045,51.545144],
[-56.133764,-12.313784,"ID33_10_Agricola",59.614189,60.222407,46.923166],
[-56.124461,-12.310725,"ID33_11_Agricola",72.982752,71.347107,58.969226],
[-56.129327,-12.31469,"ID33_12_Agricola",66.308811,61.972069,49.56995],
[-56.1295,-12.310338,"ID33_13_Agricola",60.373225,58.147985,52.480957],
[-56.132672,-12.317837,"ID33_14_Agricola",51.674503,56.946503,52.756354],
[-56.134704,-12.309402,"ID33_15_Agricola",58.915525,53.570591,47.32164],
[-56.123775,-12.308985,"ID33_16_Agricola",49.767853,46.27987,39.790045],
[-56.127069,-12.309284,"ID33_17_Agricola",62.917389,67.980201,51.425457],
[-56.125807,-12.305925,"ID33_18_Agricola",47.561625,48.521676,40.948555],
[-56.130929,-12.307446,"ID33_19_Agricola",56.183243,56.459973,46.809983],
[-56.1318,-12.314849,"ID33_20_Agricola",61.757044,63.526051,53.618955],
[-55.362157,-13.676407,"ID34_1_Agricola",51.755888,42.466626,40.769776],
[-55.364286,-13.672406,"ID34_1_Mata",46.56644,32.167337,32.570258],
[-55.37414,-13.691835,"ID34_2_Agricola",37.182563,39.946978,42.280898],
[-55.35965,-13.682459,"ID34_3_Agricola",40.724525,36.264538,37.922309],
[-55.37451,-13.681303,"ID34_4_Agricola",36.684193,36.393008,37.587319],
[-55.364785,-13.696784,"ID34_5_Agricola",36.199053,37.948714,41.674347],
[-55.365909,-13.689276,"ID34_6_Agricola",45.511218,43.191696,47.40447],
[-55.362745,-13.682634,"ID34_7_Agricola",37.984181,40.671547,38.542034],
[-55.369878,-13.685309,"ID34_8_Agricola",36.279993,40.051377,38.871631],
[-55.361668,-13.697644,"ID34_9_Agricola",47.276778,40.017689,39.589307],
[-55.356138,-13.69634,"ID34_10_Agricola",42.313251,37.347834,36.431811],
[-55.368608,-13.678617,"ID34_11_Agricola",40.86289,35.769892,35.275357],
[-55.358747,-13.693821,"ID34_12_Agricola",42.802505,33.256803,31.551614],
[-55.36446,-13.692886,"ID34_13_Agricola",48.305818,45.068049,44.368273],
[-55.368519,-13.694671,"ID34_14_Agricola",47.424372,49.928455,48.66549],
[-55.376029,-13.687999,"ID34_15_Agricola",41.161801,41.397561,42.016842],
[-55.36799,-13.699056,"ID34_16_Agricola",44.519535,48.473035,53.815079],
[-55.358151,-13.688619,"ID34_17_Agricola",52.286835,45.481143,44.800546],
[-55.3668,-13.681584,"ID34_18_Agricola",41.502239,43.075122,44.317796],
[-55.362568,-13.688032,"ID34_19_Agricola",48.487321,50.822464,44.944748],
[-55.372825,-13.697587,"ID34_20_Agricola",43.444467,42.519715,45.598995],
[-55.30753,-14.184527,"ID35_1_Agricola",56.367192,37.171334,33.80276],
[-55.296573,-14.19248,"ID35_1_Mata",52.25487,30.838163,31.993894],
[-55.301584,-14.188703,"ID35_2_Agricola",56.784734,37.800843,35.704184],
[-55.298297,-14.182762,"ID35_3_Agricola",63.214577,29.655415,34.038965],
[-55.31579,-14.189728,"ID35_4_Agricola",54.727878,36.443262,37.105125],
[-55.311372,-14.189524,"ID35_5_Agricola",55.258602,36.708375,36.651783],
[-55.305947,-14.176753,"ID35_6_Agricola",60.494413,35.119537,39.478793],
[-55.315098,-14.192963,"ID35_7_Agricola",50.0527,36.482343,32.513389],
[-55.304993,-14.186437,"ID35_8_Agricola",58.228424,35.819535,40.120754],
[-55.303837,-14.194195,"ID35_9_Agricola",53.161999,38.308998,36.448822],
[-55.299392,-14.191523,"ID35_10_Agricola",60.762527,36.063912,36.613815],
[-55.303391,-14.198676,"ID35_11_Agricola",55.126741,44.93502,38.185253],
[-55.301075,-14.183865,"ID35_12_Agricola",55.599485,36.393787,36.144296],
[-55.308798,-14.180627,"ID35_13_Agricola",61.251947,32.121308,35.996202],
[-55.307924,-14.196781,"ID35_14_Agricola",57.522423,30.004358,34.020509],
[-55.300199,-14.197338,"ID35_15_Agricola",50.4753,36.269319,30.550259],
[-55.311664,-14.194053,"ID35_16_Agricola",62.891706,38.94968,37.982124],
[-55.308459,-14.188375,"ID35_17_Agricola",54.136393,42.60299,38.018481],
[-55.307548,-14.192849,"ID35_18_Agricola",56.918374,37.151099,37.275288],
[-55.311288,-14.198102,"ID35_19_Agricola",63.381682,38.847616,43.38832],
[-55.296444,-14.187261,"ID35_20_Agricola",55.216187,30.401165,33.410845],
[-57.790653,-13.252026,"ID36_1_Agricola",43.927828,47.551341,42.436496],
[-57.845231,-13.260405,"ID36_1_Mata",35.647537,26.651739,24.937433],
[-57.802336,-13.260863,"ID36_2_Agricola",54.739274,64.979192,51.420843],
[-57.791474,-13.254552,"ID36_3_Agricola",53.651308,57.166197,49.922673],
[-57.793946,-13.263726,"ID36_4_Agricola",52.488407,50.800951,44.856693],
[-57.789782,-13.25634,"ID36_5_Agricola",49.350645,52.698317,45.772827],
[-57.796035,-13.259297,"ID36_6_Agricola",55.413645,63.965941,51.695906],
[-57.80351,-13.247426,"ID36_7_Agricola",49.570228,49.481339,46.062789],
[-57.800223,-13.247705,"ID36_8_Agricola",48.149163,53.576039,46.845394],
[-57.79486,-13.252324,"ID36_9_Agricola",57.882094,66.314259,54.01048],
[-57.79963,-13.265208,"ID36_10_Agricola",47.310855,53.566866,48.814862],
[-57.798849,-13.260566,"ID36_11_Agricola",56.211538,64.572157,51.153118],
[-57.79887,-13.252282,"ID36_12_Agricola",47.449165,45.142207,41.076303],
[-57.788758,-13.264624,"ID36_13_Agricola",45.191404,48.452021,44.901054],
[-57.800026,-13.256714,"ID36_14_Agricola",52.027059,63.12313,51.752997],
[-57.79094,-13.248065,"ID36_15_Agricola",52.636167,56.243503,49.698532],
[-57.791863,-13.259976,"ID36_16_Agricola",50.17739,48.665656,42.075268],
[-57.788993,-13.262345,"ID36_17_Agricola",57.301894,63.593983,51.428514],
[-57.794051,-13.256737,"ID36_18_Agricola",57.315736,67.617082,56.628413],
[-57.795975,-13.248117,"ID36_19_Agricola",47.194893,50.331487,41.577675],
[-57.802191,-13.253658,"ID36_20_Agricola",53.925593,65.55489,51.987423],
[-48.086732,-8.020956,"ID37_1_Agricola",44.114637,26.534735,20.533493],
[-48.074649,-8.021545,"ID37_1_Mata",30.719438,14.90243,10.545506],
[-48.076878,-8.015661,"ID37_2_Agricola",41.377238,36.401534,26.859718],
[-48.082452,-8.019372,"ID37_3_Agricola",47.093688,26.354398,26.369519],
[-48.086322,-8.016851,"ID37_4_Agricola",49.955555,27.019152,20.994173],
[-48.087087,-8.014018,"ID37_5_Agricola",46.235034,26.537792,23.523107],
[-48.080436,-8.011633,"ID37_6_Agricola",50.85996,27.860518,24.161511],
[-48.079821,-8.018011,"ID37_7_Agricola",49.702339,32.762954,28.458452],
[-48.080206,-8.013601,"ID37_8_Agricola",35.764297,21.074613,18.180337],
[-48.076743,-8.020878,"ID37_9_Agricola",44.924983,27.421907,25.076479],
[-48.084823,-8.019939,"ID37_10_Agricola",45.744946,29.916041,26.903468],
[-48.078093,-8.013587,"ID37_11_Agricola",39.074725,26.705899,22.655002],
[-48.075567,-8.013,"ID37_12_Agricola",36.135199,21.586826,16.121979],
[-48.077609,-8.018309,"ID37_13_Agricola",46.736963,28.218578,22.949855],
[-48.079419,-8.021659,"ID37_14_Agricola",45.815268,29.054941,24.116816],
[-48.081837,-8.021469,"ID37_15_Agricola",35.975042,23.85932,18.186619],
[-48.084124,-8.016552,"ID37_16_Agricola",36.978899,30.193105,25.365828],
[-48.081306,-8.016204,"ID37_17_Agricola",45.691746,33.169377,28.033016],
[-48.085876,-8.012173,"ID37_18_Agricola",51.204956,29.000295,21.578265],
[-48.083135,-8.013337,"ID37_19_Agricola",44.656146,35.122169,30.214619],
[-48.079609,-8.0201,"ID37_20_Agricola",39.409604,33.324754,20.772366],
[-44.83326,-9.329938,"ID38_1_Agricola",74.235752,33.331313,33.551119],
[-44.792601,-9.350299,"ID38_1_Mata",58.591408,37.08741,31.05415],
[-44.828661,-9.320457,"ID38_2_Agricola",67.546241,37.749553,30.90639],
[-44.821793,-9.326315,"ID38_3_Agricola",70.463698,28.650852,28.374343],
[-44.824613,-9.326072,"ID38_4_Agricola",82.371956,45.418128,40.024826],
[-44.827398,-9.322468,"ID38_5_Agricola",77.72974,37.037325,35.864916],
[-44.831438,-9.321295,"ID38_6_Agricola",72.584651,35.342697,32.034604],
[-44.829181,-9.326453,"ID38_7_Agricola",79.987836,42.033875,40.348031],
[-44.822597,-9.329224,"ID38_8_Agricola",66.589636,38.837798,33.043131],
[-44.834448,-9.327656,"ID38_9_Agricola",68.564385,39.775391,35.197383],
[-44.832953,-9.324749,"ID38_10_Agricola",77.606663,42.989647,42.363028],
[-44.819785,-9.323344,"ID38_11_Agricola",64.68254,38.07059,35.242634],
[-44.830647,-9.323052,"ID38_12_Agricola",69.917464,38.830682,38.012108],
[-44.823591,-9.322291,"ID38_13_Agricola",70.059498,38.536718,36.1382],
[-44.826538,-9.324788,"ID38_14_Agricola",72.472358,45.072965,38.257486],
[-44.826507,-9.327972,"ID38_15_Agricola",72.441505,41.620614,35.339306],
[-44.831768,-9.327714,"ID38_16_Agricola",73.386826,45.855294,39.727194],
[-44.825446,-9.330581,"ID38_17_Agricola",61.404521,32.37582,31.439449],
[-44.828998,-9.329658,"ID38_18_Agricola",58.077527,30.728666,29.804637],
[-44.823746,-9.327795,"ID38_19_Agricola",59.066709,36.075939,33.376008],
[-44.822197,-9.324463,"ID38_20_Agricola",62.989524,44.373689,38.505976],
[-44.565911,-8.679168,"ID39_1_Agricola",43.782593,33.967271,27.736162],
[-44.596349,-8.665492,"ID39_1_Mata",52.404215,25.588247,25.708934],
[-44.561899,-8.687818,"ID39_2_Agricola",59.377239,39.011797,37.243233],
[-44.572705,-8.688191,"ID39_3_Agricola",49.915752,30.34131,27.795866],
[-44.574479,-8.683573,"ID39_4_Agricola",51.962769,30.832065,32.224502],
[-44.5723,-8.69423,"ID39_5_Agricola",46.438663,30.45983,31.892792],
[-44.574785,-8.678379,"ID39_6_Agricola",53.784922,36.990962,34.79196],
[-44.57025,-8.684505,"ID39_7_Agricola",52.612013,37.200817,35.195826],
[-44.57904,-8.68319,"ID39_8_Agricola",40.450707,25.81817,25.93152],
[-44.578715,-8.680823,"ID39_9_Agricola",42.326783,36.619116,32.185755],
[-44.563942,-8.690283,"ID39_10_Agricola",57.68111,31.898017,35.692196],
[-44.569283,-8.692161,"ID39_11_Agricola",46.082326,31.221534,26.590492],
[-44.573335,-8.691681,"ID39_12_Agricola",38.773757,24.298653,27.603911],
[-44.5667,-8.685546,"ID39_13_Agricola",50.824827,28.880163,30.658344],
[-44.576408,-8.68673,"ID39_14_Agricola",46.214021,30.126785,32.286652],
[-44.571214,-8.680457,"ID39_15_Agricola",44.640858,27.280929,26.399594],
[-44.558371,-8.688426,"ID39_16_Agricola",45.662783,32.849897,28.464567],
[-44.563023,-8.682792,"ID39_17_Agricola",49.31704,29.386484,31.20897],
[-44.567385,-8.689423,"ID39_18_Agricola",47.63164,36.978843,31.646581],
[-44.567712,-8.677188,"ID39_19_Agricola",48.921289,22.317789,25.758299],
[-44.568053,-8.682586,"ID39_20_Agricola",45.022544,34.016747,33.406972],
[-44.379585,-8.450625,"ID40_1_Agricola",43.436152,23.850759,26.192018],
[-44.379591,-8.450632,"ID40_1_Mata",56.935471,36.447563,40.084531],
[-44.376719,-8.451045,"ID40_2_Agricola",43.568624,30.346369,29.636531],
[-44.366462,-8.452673,"ID40_3_Agricola",55.132108,29.435737,31.541792],
[-44.376966,-8.447668,"ID40_4_Agricola",43.595197,25.014439,26.939324],
[-44.367215,-8.448536,"ID40_5_Agricola",54.29758,30.950251,32.265139],
[-44.374345,-8.44761,"ID40_6_Agricola",44.599443,30.01566,27.675957],
[-44.373947,-8.457144,"ID40_7_Agricola",68.809429,27.916609,29.972188],
[-44.377226,-8.453114,"ID40_8_Agricola",66.796489,27.482334,26.128756],
[-44.369742,-8.451766,"ID40_9_Agricola",52.526181,36.523111,32.634817],
[-44.373062,-8.459019,"ID40_10_Agricola",62.836316,39.326218,32.953741],
[-44.371674,-8.455451,"ID40_11_Agricola",50.809873,30.629659,26.289357],
[-44.371623,-8.444345,"ID40_12_Agricola",49.092731,32.740773,30.037729],
[-44.379449,-8.454195,"ID40_13_Agricola",50.867799,26.789952,27.606858],
[-44.376635,-8.456101,"ID40_14_Agricola",46.577695,21.481982,21.086565],
[-44.375923,-8.459246,"ID40_15_Agricola",51.426319,23.339213,25.217568],
[-44.365336,-8.451022,"ID40_16_Agricola",50.966806,37.662609,29.472205],
[-44.373802,-8.453217,"ID40_17_Agricola",54.293689,39.309374,35.356595],
[-44.36957,-8.447407,"ID40_18_Agricola",56.537553,31.06688,31.360455],
[-44.369338,-8.455322,"ID40_19_Agricola",51.257545,28.928249,27.192262],
[-44.371959,-8.450107,"ID40_20_Agricola",61.296286,41.317478,39.144603],
[-45.027973,-7.708131,"ID41_1_Agricola",87.165378,57.819253,62.495545],
[-45.030014,-7.728625,"ID41_2_Agricola",66.874538,58.612644,55.829994],
[-45.023389,-7.726862,"ID41_3_Agricola",70.801468,56.622496,59.721123],
[-45.024599,-7.719426,"ID41_4_Agricola",63.423466,44.903747,43.310405],
[-45.021561,-7.716895,"ID41_5_Agricola",59.468074,73.802255,56.771256],
[-45.02045,-7.712503,"ID41_6_Agricola",64.240649,54.31259,70.060332],
[-45.029758,-7.717975,"ID41_7_Agricola",57.67127,56.84497,64.134249],
[-45.02609,-7.714331,"ID41_8_Agricola",69.567131,44.634688,52.776284],
[-45.025903,-7.723708,"ID41_9_Agricola",59.065597,42.834994,47.663604],
[-45.035178,-7.727788,"ID41_10_Agricola",82.541118,45.878141,49.31754],
[-45.021022,-7.735506,"ID41_11_Agricola",69.519434,71.745176,74.423648],
[-45.019439,-7.72125,"ID41_12_Agricola",70.16551,36.753812,42.682564],
[-45.035438,-7.731737,"ID41_13_Agricola",74.46045,50.782356,52.287864],
[-45.035109,-7.718402,"ID41_14_Agricola",64.412536,42.767284,41.37885],
[-45.019931,-7.723734,"ID41_15_Agricola",49.167445,56.498751,57.254229],
[-45.026187,-7.73263,"ID41_16_Agricola",71.615316,68.694468,69.369895],
[-45.03211,-7.72396,"ID41_17_Agricola",56.52877,56.371337,71.525037],
[-45.028473,-7.733045,"ID41_18_Agricola",55.557266,58.985102,58.649556],
[-45.029958,-7.711919,"ID41_19_Agricola",50.46182,24.298486,24.834603],
[-45.021422,-7.730177,"ID41_20_Agricola",46.385462,42.485995,42.854561],
[-42.943256,-3.693946,"ID42_1_Agricola",102.296897,58.748007,55.292487],
[-42.944944,-3.694952,"ID42_2_Agricola",84.237414,50.512629,51.495918],
[-42.946786,-3.695365,"ID42_3_Agricola",92.48819,47.059778,47.170181],
[-42.950317,-3.69784,"ID42_4_Agricola",82.674202,40.780471,39.19469],
[-42.952442,-3.697774,"ID42_5_Agricola",76.262645,30.793596,31.28046],
[-42.956659,-3.699575,"ID42_6_Agricola",82.175498,47.784959,38.381175],
[-42.953358,-3.699345,"ID42_7_Agricola",74.573188,34.939887,33.490303],
[-42.950238,-3.696954,"ID42_8_Agricola",83.764114,44.32716,40.603137],
[-42.958047,-3.700579,"ID42_9_Agricola",70.263572,32.786079,28.414647],
[-42.942129,-3.694844,"ID42_10_Agricola",99.831615,57.81714,50.609802],
[-42.943479,-3.69484,"ID42_11_Agricola",85.529954,47.724587,46.154149],
[-42.942514,-3.693348,"ID42_12_Agricola",84.982997,51.943813,43.483737],
[-42.949082,-3.696305,"ID42_13_Agricola",91.64688,42.936613,43.341981],
[-42.945766,-3.696032,"ID42_14_Agricola",85.567811,47.106252,42.538361],
[-42.948091,-3.696426,"ID42_15_Agricola",69.45556,42.920047,40.147182],
[-42.9473,-3.697123,"ID42_16_Agricola",81.911831,47.570268,46.619333],
[-42.954774,-3.698752,"ID42_17_Agricola",65.995816,30.240024,29.501557],
[-42.955547,-3.700139,"ID42_18_Agricola",69.025622,35.799097,26.567255],
[-42.951724,-3.698453,"ID42_19_Agricola",64.321923,33.132632,29.593837],
[-42.95642,-3.70097,"ID42_20_Agricola",64.869937,50.168634,41.290127],
[-43.351626,-5.546537,"ID43_1_Agricola",76.044118,71.841904,59.463849],
[-43.365828,-5.551437,"ID43_2_Agricola",81.620091,58.333578,56.220463],
[-43.36126,-5.548026,"ID43_3_Agricola",83.412781,60.571661,49.091063],
[-43.345301,-5.545004,"ID43_4_Agricola",115.971049,70.198086,59.054368],
[-43.355187,-5.550155,"ID43_5_Agricola",91.269753,70.819257,60.547868],
[-43.374381,-5.550913,"ID43_6_Agricola",83.708746,59.858988,51.503701],
[-43.33982,-5.543848,"ID43_7_Agricola",68.102649,50.067459,45.256192],
[-43.344576,-5.547914,"ID43_8_Agricola",94.787756,72.383802,56.465507],
[-43.348933,-5.546885,"ID43_9_Agricola",117.475335,83.112813,64.050307],
[-43.341613,-5.546915,"ID43_10_Agricola",79.22969,61.888161,56.404691],
[-43.357098,-5.547832,"ID43_11_Agricola",84.230743,65.239726,53.905888],
[-43.381533,-5.551271,"ID43_12_Agricola",150.61586,83.439465,74.542168],
[-43.334136,-5.543008,"ID43_13_Agricola",110.138025,108.164109,79.551338],
[-43.335649,-5.545605,"ID43_14_Agricola",134.969404,112.000871,77.6478],
[-43.377442,-5.551579,"ID43_15_Agricola",92.918796,71.48023,70.330836],
[-43.378807,-5.554205,"ID43_16_Agricola",88.046713,61.891163,61.41286],
[-43.36881,-5.549241,"ID43_17_Agricola",79.906785,60.748996,51.150033],
[-43.370874,-5.551526,"ID43_18_Agricola",82.370344,63.456487,51.666582],
[-43.359791,-5.550078,"ID43_19_Agricola",64.983342,62.883457,49.930261],
[-43.337208,-5.544841,"ID43_20_Agricola",100.537283,84.562508,63.550768],
[-42.31751,-3.347725,"ID44_1_Agricola",58.421523,37.285816,40.83773],
[-42.314885,-3.358508,"ID44_2_Agricola",54.403814,37.333846,36.451899],
[-42.310444,-3.359308,"ID44_3_Agricola",55.891144,37.126993,44.22126],
[-42.309351,-3.347842,"ID44_4_Agricola",52.222156,28.768315,32.928725],
[-42.316812,-3.355538,"ID44_5_Agricola",53.0469,30.720661,38.016556],
[-42.308503,-3.352698,"ID44_6_Agricola",40.810991,25.293005,25.085985],
[-42.316653,-3.352196,"ID44_7_Agricola",61.200948,41.065985,39.100853],
[-42.313707,-3.349751,"ID44_8_Agricola",44.752485,29.259459,31.357675],
[-42.309353,-3.356579,"ID44_9_Agricola",42.978362,30.595304,33.251207],
[-42.317328,-3.350313,"ID44_10_Agricola",55.319338,34.712298,36.758037],
[-42.312627,-3.34683,"ID44_11_Agricola",46.213909,31.386861,36.691551],
[-42.320747,-3.349562,"ID44_12_Agricola",57.826146,28.352385,26.089953],
[-42.30664,-3.356271,"ID44_13_Agricola",44.289859,23.865768,19.737823],
[-42.309475,-3.354183,"ID44_14_Agricola",42.817204,24.816092,22.974982],
[-42.317337,-3.358569,"ID44_15_Agricola",38.774424,30.202889,23.355223],
[-42.310662,-3.350882,"ID44_16_Agricola",51.120347,27.46549,28.936699],
[-42.312563,-3.353505,"ID44_17_Agricola",37.316724,18.721291,19.618025],
[-42.319603,-3.353801,"ID44_18_Agricola",60.126379,35.334859,33.605098],
[-42.315241,-3.347987,"ID44_19_Agricola",41.787108,21.77211,25.560507],
[-42.31284,-3.357068,"ID44_20_Agricola",53.702203,31.728243,36.541622]
];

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
