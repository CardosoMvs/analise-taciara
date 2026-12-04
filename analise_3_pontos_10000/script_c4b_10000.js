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

// ===========================================================================
// C4b — 10.000 PONTOS
// ===========================================================================
var pontos = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_10000');

var c4bBands = years.map(function(y) {
  return soc_qmap_t_ha_c4b_masked.select('prediction_' + y)
    .rename('C4b_' + y).toFloat();
});
var amostras = ee.Image.cat(c4bBands).reduceRegions({
  collection: pontos,
  reducer: ee.Reducer.first(),
  scale: 30,
  tileScale: 8
});
var selectors = ['pid', 'lon', 'lat'];
years.forEach(function(y) { selectors.push('C4b_' + y); });

Export.table.toDrive({
  collection: amostras,
  description: 'pontos_10000_c4b',
  folder: 'mapbiomas_solo',
  fileNamePrefix: 'pontos_aleatorios_10000_c4b',
  fileFormat: 'CSV',
  selectors: selectors
});
print('Export C4b | anos:', years.length);
