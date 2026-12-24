/* Calculateurs des guides (escompte, coût matière) : tout se calcule dans la page, rien n'est envoyé. */
(function () {
  var chf = function (x) { return isFinite(x) ? 'CHF ' + x.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, '’') : '–'; };
  var pct = function (x) { return isFinite(x) ? x.toFixed(1) + ' %' : '–'; };
  var C = {
    escompte: function (v) { var g = v.montant * v.taux / 100; return { payer: chf(v.montant - g), gain: chf(g), an: v.long > v.court && v.taux < 100 ? pct(v.taux / (100 - v.taux) * 365 / (v.long - v.court) * 100) : '–' }; },
    foodcost: function (v) { var ht = v.prix / (1 + v.tva / 100); return { pct: pct(v.cout / ht * 100), ht: chf(ht), marge: chf(ht - v.cout), conseil: chf(Math.ceil(v.cout / (v.cible / 100) * (1 + v.tva / 100) * 20 - 1e-6) / 20) }; }
  };
  [].forEach.call(document.querySelectorAll('[data-calcul]'), function (box) {
    var f = C[box.getAttribute('data-calcul')]; if (!f) return;
    function run() {
      var v = {}; [].forEach.call(box.querySelectorAll('input'), function (i) { v[i.id.slice(3)] = parseFloat(String(i.value).replace(',', '.')) || 0; });
      var r = f(v); [].forEach.call(box.querySelectorAll('[data-r]'), function (e) { e.textContent = r[e.getAttribute('data-r')]; });
    }
    box.addEventListener('input', run); run();
  });
})();
