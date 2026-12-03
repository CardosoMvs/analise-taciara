// Teste mínimo e visível: o mapa aceita setCenter/setZoom e os widgets
// recebem clique/seleção?
// Rode e veja o rótulo no topo do mapa e o console.
var lab = ui.Label('iniciando...', {
  position: 'top-center', fontWeight: 'bold',
  backgroundColor: 'white', padding: '4px'
});
Map.add(lab);

print('zoom antes do setCenter', Map.getZoom());
Map.setCenter(-53.644562, -15.075982, 10);
print('zoom depois do setCenter(10)', Map.getZoom());
lab.setValue('setCenter(10) → zoom ' + Map.getZoom());

var PTS = ee.FeatureCollection(
  'projects/cardosomvs/assets/pontos_aleatorios_3000_analise2');
Map.addLayer(PTS.style({color: '#888888', pointSize: 2}),
             {}, '3.000 pontos (asset)');

var PID = 'S1202';
var f = PTS.filter(ee.Filter.eq('pid', PID)).first();

function ir() {
  Map.setCenter(-53.644562, -15.075982, 17);
  Map.setZoom(17);
  print('zoom no ir()', Map.getZoom());
  lab.setValue('ir() → zoom ' + Map.getZoom());
}

var sel = ui.Select({
  items: [{label: 'Ir para ' + PID + ' (select)', value: 'go'}],
  placeholder: 'Escolha para testar o select',
  onChange: function(v) {
    if (v) {
      print('select disparou');
      ir();
    }
  }
});

var btn = ui.Button('Ir para ' + PID + ' (botão)', function() {
  print('botão disparou');
  ir();
}, {width: '240px'});

var painel = ui.Panel([
  ui.Label('Teste de zoom', {fontWeight: 'bold'}),
  sel,
  btn
], ui.Panel.Layout.flow('vertical'), {
  position: 'top-center', padding: '8px', backgroundColor: 'white'
});
Map.add(painel);
print('painel adicionado');
