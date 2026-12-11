// Calculateur de temps gagné : tout reste dans le navigateur.
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var n = function (id) { var v = parseFloat(String($(id).value).replace(',', '.')); return isFinite(v) && v > 0 ? v : 0; };
  var lang = (document.documentElement.lang || 'fr').slice(0, 2);
  var fmt = function (x, d) { return x.toLocaleString({ en: 'en-CH', es: 'es-ES', pt: 'pt-PT' }[lang] || lang + '-CH', { maximumFractionDigits: d, minimumFractionDigits: d }); };
  function run() {
    var entry = n('c-orders') * n('c-min') * n('c-days') / 60 * 0.8;
    var remind = n('c-remind') * 0.75;
    var hours = entry + remind;
    var time = hours * n('c-rate');
    var err = n('c-errors') * n('c-errcost') * 0.5;
    $('r-hours').textContent = fmt(hours, 0);
    $('r-entry').textContent = fmt(entry, 1);
    $('r-remind').textContent = fmt(remind, 1);
    $('r-time').textContent = fmt(time, 0);
    $('r-err').textContent = fmt(err, 0);
    $('r-total').textContent = fmt(time + err, 0);
  }
  // Côté restaurant : temps passé à commander et à classer les factures
  function runR() {
    var orders = n('cr-sup') * n('cr-per') * 52 / 12 * n('cr-min') / 60 * 0.7;
    var inv = n('cr-inv') * 0.5, hours = orders + inv;
    $('rr-hours').textContent = fmt(hours, 0);
    $('rr-orders').textContent = fmt(orders, 1);
    $('rr-inv').textContent = fmt(inv, 1);
    $('rr-value').textContent = fmt(hours * n('cr-rate'), 0);
  }
  document.addEventListener('DOMContentLoaded', function () {
    var f = $('calc'); if (f) { f.addEventListener('input', run); f.addEventListener('submit', function (e) { e.preventDefault(); }); run(); }
    var r = $('calc-r'); if (r) { r.addEventListener('input', runR); r.addEventListener('submit', function (e) { e.preventDefault(); }); runR(); }
  });
})();
