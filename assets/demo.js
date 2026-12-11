/* Démo interactive de la page /demo : tout se passe dans le navigateur, avec des données fictives, sans aucune requête.
   ?auto=1 joue la démo toute seule (utilisé pour enregistrer la vidéo). */
(function () {
  var box = document.getElementById('demo');
  if (!box) return;
  var L = (document.documentElement.lang || 'fr').slice(0, 2);
  var prods = [].slice.call(box.querySelectorAll('.dp'));
  var qty = prods.map(function () { return 0; });
  var day = 1;
  var $ = function (s) { return box.querySelector(s); };
  var money = function (n) { return n.toFixed(2); };
  var esc = function (s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; };

  function render() {
    var total = 0, lines = '';
    prods.forEach(function (li, i) {
      li.querySelector('b').textContent = qty[i];
      if (!qty[i]) return;
      var p = Number(li.getAttribute('data-price')), sub = p * qty[i];
      total += sub;
      lines += '<li><span>' + qty[i] + ' ' + esc(li.querySelector('.dp-u').textContent) + ' ' + esc(li.querySelector('.dp-n').textContent) + '</span><span>CHF ' + money(sub) + '</span></li>';
    });
    $('.dc-lines').innerHTML = lines;
    $('.dc-empty').hidden = !!lines;
    $('.dc-total').textContent = money(total);
    $('.dc-send').disabled = !lines;
    return total;
  }

  prods.forEach(function (li, i) {
    li.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      qty[i] = Math.max(0, Math.min(99, qty[i] + (b.getAttribute('data-act') === '+' ? 1 : -1)));
      render();
    });
  });
  [].forEach.call(box.querySelectorAll('.chip-d'), function (b) {
    b.addEventListener('click', function () {
      day = Number(b.getAttribute('data-d'));
      [].forEach.call(box.querySelectorAll('.chip-d'), function (x) { x.classList.toggle('on', x === b); });
    });
  });

  function send() {
    var total = render();
    var label = box.querySelector('.chip-d.on').textContent;
    var d = new Date(); d.setDate(d.getDate() + day);
    var loc = { fr: 'fr-CH', de: 'de-CH', it: 'it-CH', en: 'en-GB', es: 'es-ES', pt: 'pt-PT' }[L] || 'fr-CH';
    $('.ds-date').textContent = label + ', ' + d.toLocaleDateString(loc, { weekday: 'long', day: 'numeric', month: 'long' });
    var lines = '';
    prods.forEach(function (li, i) {
      if (!qty[i]) return;
      lines += '<li><label><input type="checkbox"> <span>' + qty[i] + ' ' + esc(li.querySelector('.dp-u').textContent) + ' ' + esc(li.querySelector('.dp-n').textContent) + '</span></label></li>';
    });
    $('.ds-lines').innerHTML = lines;
    $('.ds-total').textContent = 'CHF ' + money(total);
    $('.ds-wait').hidden = true;
    $('.ds-order').hidden = false;
    $('.ds-ok').hidden = true; $('.ds-restart').hidden = true; $('.ds-confirm').hidden = false;
    $('.dc-send').disabled = true;
  }
  $('.dc-send').addEventListener('click', send);
  $('.ds-confirm').addEventListener('click', function () {
    $('.ds-confirm').hidden = true; $('.ds-ok').hidden = false; $('.ds-restart').hidden = false;
  });
  $('.ds-restart').addEventListener('click', function () {
    qty = qty.map(function () { return 0; }); render();
    $('.ds-order').hidden = true; $('.ds-wait').hidden = false;
  });
  render();

  // Vidéo de la démo dans la langue de la page (français si absente)
  var v = document.querySelector('.demo-video');
  if (v) {
    var base = v.getAttribute('data-base');
    var src = document.createElement('source'); src.src = base + '-' + L + '.mp4'; src.type = 'video/mp4';
    var fb = document.createElement('source'); fb.src = base + (L === 'es' || L === 'pt' ? '-en' : '-fr') + '.mp4'; fb.type = 'video/mp4';
    v.appendChild(src); if (L !== 'fr') v.appendChild(fb);
  }

  // Lecture automatique (enregistrement de la vidéo)
  if (!/[?&]auto=1/.test(location.search)) return;
  document.documentElement.classList.add('demo-auto');
  var caps = [].slice.call(box.querySelectorAll('[data-cap]'));
  var cap = function (n) { caps.forEach(function (c) { c.hidden = c.getAttribute('data-cap') !== String(n); }); };
  var click = function (el) { el.classList.add('demo-press'); el.click(); setTimeout(function () { el.classList.remove('demo-press'); }, 250); };
  var plus = function (i) { return prods[i].querySelector('[data-act="+"]'); };
  var steps = [
    [600, function () { cap(0); }],
    [1800, function () { click(plus(0)); }], [700, function () { click(plus(0)); }], [700, function () { click(plus(0)); }],
    [900, function () { click(plus(1)); }], [700, function () { click(plus(1)); }],
    [900, function () { click(plus(2)); }],
    [900, function () { click(plus(4)); }], [700, function () { click(plus(4)); }],
    [1400, function () { cap(1); }],
    [1600, function () { click(box.querySelector('.chip-d[data-d="1"]')); }],
    [1600, function () { click($('.dc-send')); }],
    [1200, function () { cap(2); }],
    [1600, function () { var c = box.querySelectorAll('.ds-lines input'); [].forEach.call(c, function (x, i) { setTimeout(function () { x.checked = true; }, i * 600); }); }],
    [3200, function () { click($('.ds-confirm')); cap(3); }],
    [4000, function () { cap(-1); document.documentElement.setAttribute('data-demo-done', '1'); }],
  ];
  var t = 0;
  steps.forEach(function (s) { t += s[0] * 2; setTimeout(s[1], t); });
})();
