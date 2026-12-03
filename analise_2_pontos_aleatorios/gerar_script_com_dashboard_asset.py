"""
Gera script_dashboard_analise2_asset.js a partir do script embutido:
troca o array DASH_PONTOS pelo asset de tabela e centraliza pelo
feature do asset.

Antes de rodar, o asset precisa existir:
  projects/cardosomvs/assets/pontos_aleatorios_3000_analise2
"""
import io

SRC = "script_dashboard_analise2.js"
OUT = "script_dashboard_analise2_asset.js"
ASSET = "projects/cardosomvs/assets/pontos_aleatorios_3000_analise2"

s = io.open(SRC, encoding="utf-8").read()

start = s.index("var DASH_PONTOS = [")
dash_pts = s.index("var dashPts = ee.FeatureCollection(DASH_PONTOS.map", start)
end = s.index("}));", dash_pts) + len("}));")

loader = """var DASH_ASSET = '%s';
var dashPts = ee.FeatureCollection(DASH_ASSET);
var dashFeats = dashPts.toList(3000).getInfo();
var DASH_PONTOS = dashFeats.map(function(f) {
  var qp = f.properties;
  var c = f.geometry.coordinates;
  return [c[0], c[1], qp.pid, qp.origem, qp.uf, qp.bioma, qp.score,
          qp.max_div, qp.max_jump, qp.div_year, qp.jump_year, qp.jump_col,
          qp.lulc, qp.sus, qp.div, qp.jump, qp.zero, qp.uso, qp.l11];
});""" % ASSET

s = s[:start] + loader + s[end:]

antigo = """  // 1) centraliza e aplica o zoom antes de qualquer inspeção
  Map.setCenter(p[0], p[1], 17);
  Map.setZoom(17);"""
novo = """  // 1) centraliza e aplica o zoom antes de qualquer inspeção
  var f = dashPts.filter(ee.Filter.eq('pid', pid)).first();
  try { Map.centerObject(f, 17); } catch (e) {}
  Map.setCenter(p[0], p[1], 17);
  Map.setZoom(17);"""
if antigo not in s:
    raise SystemExit("Trecho de centralização não encontrado.")
s = s.replace(antigo, novo)

io.open(OUT, "w", encoding="utf-8").write(s)
print("gerado:", OUT, "| asset:", ASSET)
