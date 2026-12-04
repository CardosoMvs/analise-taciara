"""
Gera script_dashboard_analise2.js:
  script.js original (completo) + dashboard da Análise 2.
Preserva o treino, as predições, os layers e o gráfico original do script.js.
"""
import io
import pandas as pd

ORIG = "../comum/script.js.txt"
CSV = "anomalias_3000_enriquecido.csv"
OUT = "script_dashboard_analise2.js"

df = pd.read_csv(CSV, encoding="utf-8-sig")


def pids(path):
    try:
        return pd.read_csv(path, encoding="utf-8-sig")["pid"].astype(str).tolist()
    except Exception:
        return []


N11 = {
    "SUS": pids("top20_suspeitos_nao11.csv"),
    "DIV": pids("top20_divergencias_nao11.csv"),
    "JUMP": pids("top20_saltos_nao11.csv"),
    "L11": pids("top20_lulc11_nao11.csv"),
}


def js_list(v):
    return "[" + ",".join(q(x) for x in v) + "]"


def q(s):
    return '"' + str(s).replace('"', "'") + '"'

def num(x, nd=0):
    if pd.isna(x):
        return -1
    return round(float(x), nd)

def intv(x):
    if pd.isna(x):
        return -1
    return int(x)

rows = []
for _, r in df.iterrows():
    fl = str(r["flags"]) if pd.notna(r["flags"]) else ""
    sus = 1 if any(k in fl for k in ["divergência", "salto", "zero", "uso mascarado"]) else 0
    div = 1 if "divergência" in fl else 0
    jump = 1 if "salto" in fl else 0
    zero = 1 if (not pd.isna(r["n_zero"]) and r["n_zero"] > 0) else 0
    uso = 1 if (not pd.isna(r["n_mask"]) and r["n_mask"] > 0) else 0
    l11 = 1 if (r.get("LULC_div_year") == 11 or r.get("LULC_jump_year") == 11) else 0
    lulc = r.get("LULC_anom")
    if pd.isna(lulc):
        lulc = r.get("LULC_2024")
    row = [round(float(r["lon"]), 6), round(float(r["lat"]), 6),
           q(r["pid"]), q(r.get("origem", "")), q(r.get("uf", "—")),
           q(r.get("bioma", "—")), num(r["score"], 1), num(r["max_div"]),
           num(r["max_jump"]), intv(r.get("div_year")), intv(r.get("jump_year")),
           q(r.get("jump_col", "")), intv(lulc),
           sus, div, jump, zero, uso, l11]
    rows.append("[" + ",".join(str(v) for v in row) + "]")

with io.open(ORIG, "r", encoding="utf-8") as f:
    base = f.read()

# asset de textura atualizado (o _image antigo não existe mais)
tex_antigo = ("var col3_texture = ee.Image('projects/mapbiomas-brazil/assets/"
              "SOIL/_PRODUCTS_C4/mapbiomas_soil_collection4_psd_textural_group_image');")
tex_novo = ("var col3_texture = ee.ImageCollection('projects/mapbiomas-brazil/assets/"
            "SOIL/RESULTS/collection4/psd/final/"
            "mapbiomas_soil_collection4_textural_group_final').mosaic();")
if tex_antigo in base:
    base = base.replace(tex_antigo, tex_novo)
else:
    print("AVISO: col3_texture antigo não encontrado no script.js")

abre = "Map.onClick(function(coords) {"
if abre not in base:
    raise SystemExit("Map.onClick original não encontrado no script.js original.")
base = base.replace(abre, "function scriptCliqueOriginal(coords) {")

alvo = """  carbonChartBox.add(socChart);
  lulcChartBox.add(lulcChart);
});"""
novo = """  carbonChartBox.add(socChart);
  lulcChartBox.add(lulcChart);
  dashClique(coords);
}
Map.onClick(scriptCliqueOriginal);"""
if alvo not in base:
    raise SystemExit("Trecho final do Map.onClick não encontrado no script.js original.")
base = base.replace(alvo, novo)

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(base)
    f.write("""

// ===========================================================================
// DASHBOARD — ANÁLISE 2 · 3.000 PONTOS (A+B)
// Adicionado ao script.js original; não remove treino, predições nem o
// gráfico original de carbono/LULC.
// ===========================================================================
var DASH_PONTOS = [
""")
    f.write(",\n".join(rows))
    f.write("""
];

var dashPts = ee.FeatureCollection(DASH_PONTOS.map(function(p) {
  return ee.Feature(ee.Geometry.Point([p[0], p[1]]), {
    pid: p[2], origem: p[3], uf: p[4], bioma: p[5],
    score: p[6], max_div: p[7], max_jump: p[8], div_year: p[9], jump_year: p[10],
    jump_col: p[11], lulc: p[12],
    sus: p[13], div: p[14], jump: p[15], zero: p[16], uso: p[17], l11: p[18]
  });
}));

var DASH_N11_SUS = JS_SUS;
var DASH_N11_DIV = JS_DIV;
var DASH_N11_JUMP = JS_JUMP;
var DASH_N11_L11 = JS_L11;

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
    'Ponto: ' + p[2] + ' (' + p[3] + ')\\n' +
    'UF: ' + p[4] + ' · ' + p[5] + '\\n' +
    'Coordenadas: ' + p[0] + ', ' + p[1] + '\\n' +
    'Score: ' + p[6] + ' · LULC: ' + p[12] + '\\n' +
    'Divergência: ' + p[7] + ' (' + dy + ')\\n' +
    'Salto: ' + p[8] + ' ' + jc + ' (' + jy + ')\\n' +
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
""")

s = io.open(OUT, encoding="utf-8").read()
for key in ("SUS", "DIV", "JUMP", "L11"):
    s = s.replace("JS_" + key, js_list(N11[key]))
io.open(OUT, "w", encoding="utf-8").write(s)

print("gerado:", OUT)
print("pontos:", len(rows))
