/* Pages de vente : essai d'une commande en 3 clics, soirée, écrans du produit, calcul du temps retrouvé, barre d'essai sur téléphone.
   Tout reste dans le navigateur, aucune requête. Les textes viennent de la page, déjà dans sa langue. */
(function () {
  var d = document, root = d.documentElement; root.classList.add('v-js');
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var all = function (s, b) { return [].slice.call((b || d).querySelectorAll(s)); };
  var seen = function (el, cb, o) { if (!('IntersectionObserver' in window)) return cb(true); new IntersectionObserver(function (e) { cb(e[e.length - 1].isIntersecting); }, o || {}).observe(el); };

  /* 1. L'essai : deux articles, un envoi, le bon sort chez le fournisseur */
  var stage = d.querySelector('.v-stage');
  if (stage) (function () {
    var items = all('.v-items li', stage), qty = items.map(function () { return 0; }), clicks = 0, sent = false, auto = !still, visible = false, timer = null;
    var send = stage.querySelector('.v-send'), finger = stage.querySelector('.v-finger'), dots = all('.v-clics li', stage);
    var ok = stage.querySelector('.v-ok'), hint = stage.querySelector('.v-hint'), again = stage.querySelector('.v-again');
    var money = function (n) { return n.toFixed(2); };
    function render() {
      var total = 0, lines = stage.querySelector('.v-lines'); lines.textContent = '';
      items.forEach(function (li, i) {
        var n = Number(li.getAttribute('data-n')), p = Number(li.getAttribute('data-p')), add = li.querySelector('.v-add'), sub = qty[i] * n * p;
        li.classList.toggle('on', qty[i] > 0); total += sub;
        var u = li.querySelector('.v-q').textContent.replace(/^\d+/, String(qty[i] * n));
        add.textContent = qty[i] ? u : '+';
        if (!qty[i]) return;
        var row = d.createElement('li'), a = d.createElement('span'), b = d.createElement('span');
        a.textContent = u + ' ' + li.querySelector('.v-nom').textContent; b.textContent = money(sub); row.appendChild(a); row.appendChild(b); lines.appendChild(row);
      });
      all('.v-chf', stage).forEach(function (x) { x.textContent = 'CHF ' + money(total); });
      send.disabled = !total || sent;
      dots.forEach(function (x, i) { x.classList.toggle('ok', i < clicks); if (i === 2) x.textContent = clicks > 3 ? clicks : 3; });
      stage.classList.toggle('v-sent', sent);
      ok.hidden = !sent; hint.hidden = sent; again.hidden = !sent;
      ok.querySelector('b').textContent = clicks;
    }
    function press(el) { el.classList.add('tap'); setTimeout(function () { el.classList.remove('tap'); }, 180); }
    function add(i) { if (sent) reset(); qty[i] = Math.min(9, qty[i] + 1); clicks++; press(items[i].querySelector('.v-add')); render(); }
    function go() { if (sent || send.disabled) return; sent = true; clicks++; press(send); var n = new Date(); stage.querySelector('time').textContent = ('0' + n.getHours()).slice(-2) + ':' + ('0' + n.getMinutes()).slice(-2); render(); }
    function reset() { qty = qty.map(function () { return 0; }); clicks = 0; sent = false; render(); }
    function stop() { auto = false; clearTimeout(timer); finger.classList.remove('in'); }
    items.forEach(function (li, i) { li.querySelector('.v-add').addEventListener('click', function () { if (auto) { stop(); reset(); } add(i); }); });
    send.addEventListener('click', function () { stop(); go(); });
    again.addEventListener('click', function () { stop(); reset(); });
    // Sans geste du visiteur, l'essai se joue tout seul, tant qu'il est à l'écran
    function to(el) { var a = stage.getBoundingClientRect(), b = el.getBoundingClientRect(); finger.style.transform = 'translate(' + (b.left - a.left + b.width / 2) + 'px,' + (b.top - a.top + b.height / 2) + 'px)'; }
    var script = [
      [700, function () { reset(); finger.classList.add('in'); to(items[0].querySelector('.v-add')); }],
      [950, function () { finger.classList.add('tap'); add(0); }], [260, function () { finger.classList.remove('tap'); to(items[1].querySelector('.v-add')); }],
      [900, function () { finger.classList.add('tap'); add(1); }], [260, function () { finger.classList.remove('tap'); to(send); }],
      [950, function () { finger.classList.add('tap'); go(); }], [300, function () { finger.classList.remove('in', 'tap'); }], [6200, function () {}]
    ], step = 0;
    function play() {
      clearTimeout(timer);
      if (!auto || !visible) return;
      timer = setTimeout(function () { script[step][1](); step = (step + 1) % script.length; play(); }, script[step][0]);
    }
    render();
    if (still) { qty[0] = 1; qty[1] = 1; clicks = 2; sent = false; render(); go(); }
    seen(stage, function (v) { visible = v; if (v) play(); else clearTimeout(timer); }, { threshold: 0.35 });
  })();

  /* 2. La soirée : chaque corvée se raye quand on arrive dessus */
  all('.v-rows li').forEach(function (li) { seen(li, function (v) { if (v) li.classList.add('on'); }, { rootMargin: '0px 0px -22% 0px' }); });

  /* 3. Les écrans : un côté, une étape */
  all('.v-tour').forEach(function (box) {
    var tabs = all('.v-seg button', box), sides = all('.v-cote', box);
    tabs.forEach(function (t, k) {
      t.addEventListener('click', function () { tabs.forEach(function (x, j) { x.setAttribute('aria-selected', String(j === k)); x.tabIndex = j === k ? 0 : -1; sides[j].hidden = j !== k; }); });
      t.addEventListener('keydown', function (e) { if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return; var n = tabs[(k + 1) % tabs.length]; n.focus(); n.click(); });
    });
    sides.forEach(function (s) {
      var its = all('.v-item', s);
      its.forEach(function (it) { it.querySelector('button').addEventListener('click', function () { its.forEach(function (x) { x.classList.toggle('on', x === it); x.querySelector('button').setAttribute('aria-expanded', String(x === it)); }); }); });
    });
  });

  /* 4. Le calcul : mêmes hypothèses que la page « Calculateur » */
  var calc = d.getElementById('v-calc');
  if (calc) (function () {
    var lang = (root.lang || 'fr').slice(0, 2), loc = { en: 'en-CH', es: 'es-ES', pt: 'pt-PT' }[lang] || lang + '-CH';
    var f = function (x, n) { return x.toLocaleString(loc, { maximumFractionDigits: n, minimumFractionDigits: n }); }, rec = d.querySelector('.v-rec');
    function run() {
      var v = all('input', calc).map(function (i) { i.style.setProperty('--p', (i.value - i.min) / (i.max - i.min) * 100 + '%'); i.parentNode.querySelector('output').textContent = i.value; return Number(i.value); });
      var n = v[0] * v[1] * 52 / 12, now = n * v[2] / 60, gain = now * 0.7;
      rec.querySelector('.c-n').textContent = f(n, 0); rec.querySelector('.c-a').textContent = f(now, 1) + ' h'; rec.querySelector('.c-b').textContent = f(now - gain, 1) + ' h';
      rec.querySelector('.c-g').textContent = f(gain, gain < 2 ? 1 : 0);
    }
    calc.addEventListener('input', run); calc.addEventListener('submit', function (e) { e.preventDefault(); }); run();
  })();

  /* 5. Téléphone : le bouton d'essai reste sous le pouce une fois le premier passé, et s'efface devant l'essai, le formulaire et le pied de page */
  var bar = d.querySelector('.v-bar'), first = d.querySelector('.v-ctas');
  if (bar && first) (function () {
    var past = false, end = false;
    var show = function () { var on = past && !end; bar.classList.toggle('in', on); d.body.classList.toggle('v-barre', on); };
    seen(first, function (v) { past = !v && first.getBoundingClientRect().top < 0; show(); });
    var zones = all('.v-stage, #contact, .cta-band, .foot');
    zones.forEach(function (x) { x._v = false; seen(x, function (v) { x._v = v; end = zones.some(function (y) { return y._v; }); show(); }); });
  })();
})();
