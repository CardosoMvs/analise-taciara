"""
Gera dashboard_analise2.js para o Code Editor:
- 3.000 pontos embutidos
- categoria -> lista de pontos
- escolher ponto + botão "Ir ao ponto"
- inspeção + gráfico opcional de covariáveis dinâmicas (NDVI/EVI2)
"""
import io
import pandas as pd

CSV = "anomalias_3000_enriquecido.csv"
OUT = "dashboard_analise2.js"
df = pd.read_csv(CSV, encoding="utf-8-sig")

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

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write("""// ===========================================================================
// DASHBOARD — ANÁLISE 2 · 3.000 PONTOS ALEATÓRIOS (A+B)
// Categoria -> lista de pontos -> escolher -> "Ir ao ponto".
// Não treina modelo; usa o módulo de covariáveis só para o gráfico dinâmico.
// ===========================================================================

var PONTOS = [
""")
    f.write(",\n".join(rows))
    f.write("""
];

var pts = ee.FeatureCollection(PONTOS.map(function(p) {
  return ee.Feature(ee.Geometry.Point([p[0], p[1]]), {
    pid: p[2], origem: p[3], uf: p[4], bioma: p[5],
    score: p[6], max_div: p[7], max_jump: p[8], div_year: p[9], jump_year: p[10],
    jump_col: p[11], lulc: p[12],
    sus: p[13], div: p[14], jump: p[15], zero: p[16], uso: p[17], l11: p[18]
  });
}));

var covModule = require('users/taciaraz/mapbiomas_solo:collection4/carbon/0_covariate_source');
var dyn = covModule.dynamic_covariates();

var CATS = {
  sus:  {idx: 13, prop: 'sus',  cor: '#d03535', nome: 'Suspeitos'},
  div:  {idx: 14, prop: 'div',  cor: '#257de0', nome: 'Divergências'},
  jump: {idx: 15, prop: 'jump', cor: '#f47230', nome: 'Saltos ≥20'},
  zero: {idx: 16, prop: 'zero', cor: '#6a4ce2', nome: 'Zeros'},
  uso:  {idx: 17, prop: 'uso',  cor: '#ee7fac', nome: 'Uso mascarado'},
  l11:  {idx: 18, prop: 'l11',  cor: '#00b894', nome: 'LULC 11'}
};

var excluirZerados = ui.Checkbox(
  'Excluir zerados das categorias (exceto Zeros/Uso)', true, alternarZerados);

function filtrados(cat) {
  var i = CATS[cat].idx;
  var rows = PONTOS.filter(function(p) { return p[i] === 1; });
  if (excluirZerados.getValue() && ['sus', 'div', 'jump', 'l11'].indexOf(cat) >= 0) {
    rows = rows.filter(function(p) { return p[16] === 0; });
  }
  return rows;
}

function conta(cat) {
  return filtrados(cat).length;
}

function itensPontos(cat) {
  return filtrados(cat).map(function(p) {
    return {label: p[2] + ' · ' + p[4] + ' · score ' + p[6], value: p[2]};
  });
}

function opcoes() {
  return [
    {label: 'Suspeitos (' + conta('sus') + ')', value: 'sus'},
    {label: 'Divergências (' + conta('div') + ')', value: 'div'},
    {label: 'Saltos ≥20 (' + conta('jump') + ')', value: 'jump'},
    {label: 'Zeros (' + conta('zero') + ')', value: 'zero'},
    {label: 'Uso mascarado (' + conta('uso') + ')', value: 'uso'},
    {label: 'LULC 11 (' + conta('l11') + ')', value: 'l11'}
  ];
}

function alternarZerados() {
  var cat = seletor.getValue();
  seletor.items().reset(opcoes());
  if (cat) seletor.setValue(cat);
  atualizarCategoria();
}

var seletor = ui.Select({
  items: opcoes(),
  value: 'sus',
  style: {width: '250px'},
  onChange: atualizarCategoria
});

var pontoSelect = ui.Select({
  items: [],
  placeholder: 'Escolha um ponto da lista',
  style: {width: '250px'},
  onChange: function(pid) {
    if (pid) status.setValue('Ponto selecionado: ' + pid + '. Clique em Ir ao ponto.');
  }
});

var irButton = ui.Button(
  'Ir ao ponto', irAoPonto, {width: '250px', margin: '4px 0 0 0'});

var mostrarGrafico = ui.Checkbox(
  'Gráfico de covariáveis dinâmicas (NDVI/EVI2) no ponto', false);

var status = ui.Label({
  value: '',
  style: {fontSize: '11px', color: '#333333', margin: '6px 0 0 0'}
});
var inspetor = ui.Label({
  value: 'Escolha categoria, ponto e clique em Ir ao ponto.',
  style: {fontSize: '11px', color: '#333333', whiteSpace: 'pre', margin: '6px 0 0 0'}
});

var painel = ui.Panel({
  widgets: [
    ui.Label({value: 'Dashboard — Análise 2', style: {fontWeight: 'bold', fontSize: '13px'}}),
    ui.Label({value: '3.000 pontos · A+B · 1985–2025', style: {fontSize: '10px', color: '#666'}}),
    seletor, pontoSelect, irButton, excluirZerados, mostrarGrafico, status, inspetor
  ],
  style: {position: 'top-right', padding: '8px', width: '340px',
          backgroundColor: 'rgba(255,255,255,0.95)'}
});
Map.add(painel);

var graficoPanel = ui.Panel({
  style: {position: 'bottom-left', padding: '6px', width: '440px',
          maxHeight: '260px', backgroundColor: 'rgba(255,255,255,0.95)'}
});
Map.add(graficoPanel);

function desenharMapa(cat) {
  Map.layers().reset();
  Map.addLayer(pts.style({color: '#c9c9c9', pointSize: 2, width: 1}), {}, '3.000 pontos');
  var filt = pts.filter(ee.Filter.eq(CATS[cat].prop, 1));
  Map.addLayer(filt.style({color: CATS[cat].cor, pointSize: 3, width: 1}), {}, CATS[cat].nome);
}

function atualizarCategoria() {
  var cat = seletor.getValue();
  if (!cat || !CATS[cat]) return;
  var itens = itensPontos(cat);
  pontoSelect.items().reset(itens);
  pontoSelect.setValue(null);
  var linhas = filtrados(cat);
  var n = linhas.length;
  var a = linhas.filter(function(p) { return p[3] === 'A'; }).length;
  status.setValue(CATS[cat].nome + ': ' + n + ' pontos (A ' + a + ' / B ' + (n - a) + '). Escolha um.');
  inspetor.setValue('Escolha um ponto na lista e clique em Ir ao ponto.');
  graficoPanel.clear();
  desenharMapa(cat);
}

function graficoDinamico(ponto, pid) {
  var serie = dyn.map(function(img) {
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
    title: 'Covariáveis dinâmicas — ' + pid,
    hAxis: {title: 'Ano', format: 'yyyy'},
    vAxis: {title: 'NDVI / EVI2'},
    lineWidth: 2, pointSize: 2, height: 180,
    legend: {position: 'bottom'}
  });
  graficoPanel.clear();
  graficoPanel.add(chart);
}

function irAoPonto() {
  var pid = pontoSelect.getValue();
  if (!pid) {
    status.setValue('Escolha um ponto na lista.');
    return;
  }
  var p = PONTOS.filter(function(x) { return x[2] === pid; })[0];
  var cat = seletor.getValue();
  var geom = ee.Geometry.Point([p[0], p[1]]);
  Map.centerObject(geom, 17);
  Map.setCenter(p[0], p[1], 17);
  Map.setZoom(17);

  desenharMapa(cat);
  Map.addLayer(
    ee.FeatureCollection([ee.Feature(geom)]).style(
      {color: '#d03535', pointSize: 10, width: 2}),
    {}, 'Ponto selecionado');

  var cats = [];
  if (p[13]) cats.push('suspeito');
  if (p[14]) cats.push('divergência');
  if (p[15]) cats.push('salto');
  if (p[16]) cats.push('zero');
  if (p[17]) cats.push('uso mascarado');
  if (p[18]) cats.push('LULC 11');
  var dy = (p[9] >= 0) ? p[9] : '—';
  var jy = (p[10] >= 0) ? p[10] : '—';
  var jc = (p[11] !== '') ? p[11] : '—';

  inspetor.setValue(
    'Ponto: ' + p[2] + ' (' + p[3] + ')\\n' +
    'UF: ' + p[4] + ' · ' + p[5] + '\\n' +
    'Coordenadas: ' + p[0] + ', ' + p[1] + '\\n' +
    'Score: ' + p[6] + ' · LULC: ' + p[12] + '\\n' +
    'Divergência: ' + p[7] + ' (' + dy + ')\\n' +
    'Salto: ' + p[8] + ' ' + jc + ' (' + jy + ')\\n' +
    'Categorias: ' + (cats.length ? cats.join(', ') : 'nenhuma')
  );
  status.setValue('Ponto ' + pid + ' — mapa centralizado (zoom 17).');
  if (mostrarGrafico.getValue()) graficoDinamico(geom, pid);
}

atualizarCategoria();
""")

print("gerado:", OUT)
print("pontos:", len(rows))
