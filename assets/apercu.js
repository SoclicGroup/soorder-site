/* Aperçu de catalogue : la liste collée est lue dans le navigateur et affichée comme dans l'app. Rien n'est envoyé. */
(function () {
  var box = document.getElementById('ap');
  if (!box) return;
  var ta = document.getElementById('ap-text'), list = document.getElementById('ap-list'), note = document.getElementById('ap-note');
  var t = function (k) { var el = box.querySelector('[data-t="' + k + '"]'); return el ? el.textContent : k; };
  var esc = function (s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; };
  var L = (document.documentElement.lang || 'fr').slice(0, 2);
  var loc = { fr: 'fr-CH', de: 'de-CH', it: 'it-CH', en: 'en-GB', es: 'es-ES', pt: 'pt-PT' }[L] || 'fr-CH';
  var price = function (s) {
    var c = s.replace(/chf|fr\.?|sfr|\s|'|’/gi, '');
    if (!/^\d+([.,]\d{1,3})?$/.test(c)) return null;
    var n = Number(c.replace(',', '.'));
    return n > 0 && n < 100000 ? n : null;
  };
  function split(line) {
    if (line.indexOf('\t') >= 0) return line.split('\t');
    if (line.indexOf(';') >= 0) return line.split(';');
    // Virgules : on garde les décimales (4,20) collées au nombre
    return line.split(/,(?!\d{1,3}(?:\D|$))/);
  }
  function render() {
    var lines = ta.value.split(/\r?\n/).slice(0, 500), cats = [], cur = null, n = 0, skipped = 0;
    lines.forEach(function (raw) {
      var line = raw.trim();
      if (!line) return;
      var cells = split(line).map(function (c) { return c.trim(); }).filter(Boolean);
      var pi = -1;
      for (var i = 1; i < cells.length; i++) if (price(cells[i]) != null) { pi = i; break; }
      if (pi < 0) {
        if (cells.length === 1 && line.length <= 60) { cur = { name: line, items: [] }; cats.push(cur); } else skipped++;
        return;
      }
      if (!cur) { cur = { name: t('other'), items: [] }; cats.push(cur); }
      var unit = cells[pi + 1] && price(cells[pi + 1]) == null ? cells[pi + 1] : t('unit');
      cur.items.push({ name: cells.slice(0, pi).join(' ').slice(0, 80), price: price(cells[pi]), unit: unit.slice(0, 20) });
      n++;
    });
    var html = '';
    cats.forEach(function (c) {
      if (!c.items.length) return;
      html += '<div class="ap-cat">' + esc(c.name) + '</div>';
      c.items.forEach(function (it) {
        html += '<div class="ap-item"><div><b>' + esc(it.name) + '</b><span>CHF ' + it.price.toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' / ' + esc(it.unit) + '</span></div><span class="ap-plus" aria-hidden="true">+</span></div>';
      });
    });
    list.innerHTML = html || '<p class="ap-empty">' + esc(t('empty')) + '</p>';
    note.textContent = n ? n + ' ' + t('count') + (skipped ? ', ' + skipped + ' ' + t('skipped') : '') : '';
  }
  var timer;
  ta.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(render, 120); });
  document.getElementById('ap-fill').addEventListener('click', function () {
    ta.value = [].map.call(box.querySelectorAll('[data-ex]'), function (e) { return e.textContent; }).join('\n'); render(); ta.focus();
  });
  document.getElementById('ap-clear').addEventListener('click', function () { ta.value = ''; render(); ta.focus(); });
  render();
})();
