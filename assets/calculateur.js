// Calculateur de temps gagné : tout reste dans le navigateur.
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var n = function (id) { var v = parseFloat(String($(id).value).replace(',', '.')); return isFinite(v) && v > 0 ? v : 0; };
  var lang = (document.documentElement.lang || 'fr').slice(0, 2);
  var fmt = function (x, d) { return x.toLocaleString(lang === 'en' ? 'en-CH' : lang + '-CH', { maximumFractionDigits: d, minimumFractionDigits: d }); };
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
  document.addEventListener('DOMContentLoaded', function () {
    var f = $('calc'); if (!f) return;
    f.addEventListener('input', run); f.addEventListener('submit', function (e) { e.preventDefault(); }); run();
  });
})();
