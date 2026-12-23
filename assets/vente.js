/* Pages de vente : essai d'une commande en 3 clics, nuit d'une commande, marché, e-mail, écrans du produit, calcul du temps, prix, barre d'essai sur téléphone.
   Tout reste dans le navigateur, aucune requête. Les textes viennent de la page, déjà dans sa langue. */
(function () {
  var d = document, root = d.documentElement; root.classList.add('v-js');
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var all = function (s, b) { return [].slice.call((b || d).querySelectorAll(s)); };
  var seen = function (el, cb, o) { if (!('IntersectionObserver' in window)) return cb(true); new IntersectionObserver(function (e) { cb(e[e.length - 1].isIntersecting); }, o || {}).observe(el); };

  /* 1. L'essai : deux articles chez deux fournisseurs, un envoi, un bon sort chez chacun */
  var stage = d.querySelector('.v-stage');
  if (stage) (function () {
    var items = all('.v-items li', stage), bons = all('.v-bons li', stage), qty = items.map(function () { return 0; }), clicks = 0, sent = false, auto = !still, visible = false, timer = null;
    var send = stage.querySelector('.v-send'), finger = stage.querySelector('.v-finger'), dots = all('.v-clics li', stage), badge = stage.querySelector('.v-sac em');
    var ok = stage.querySelector('.v-ok'), hint = stage.querySelector('.v-hint'), again = stage.querySelector('.v-again');
    var mot = function (c) { return stage.querySelector(c).textContent; }, un = mot('.v-un'), plus = mot('.v-plus'), fait1 = mot('.v-fait1'), faitn = mot('.v-faitn');
    function render() {
      var total = 0, n = 0;
      items.forEach(function (li, i) {
        var q = Number(li.getAttribute('data-n')), add = li.querySelector('.v-add'), u = li.querySelector('.v-q').textContent.replace(/^\d+/, String(qty[i] * q));
        li.classList.toggle('on', qty[i] > 0); total += qty[i] * q * Number(li.getAttribute('data-p')); if (qty[i]) n++;
        add.textContent = qty[i] ? u : '+';
        bons[i].hidden = !qty[i]; bons[i].querySelector('.v-l').textContent = u + ' ' + li.querySelector('.v-nom').textContent;
      });
      stage.querySelector('.v-chf').textContent = 'CHF ' + total.toFixed(2);
      badge.textContent = n; badge.hidden = !n;
      send.disabled = !n || sent; send.textContent = (sent ? (n > 1 ? faitn : fait1) : (n > 1 ? plus : un)).replace('%n', n);
      dots.forEach(function (x, i) { x.classList.toggle('ok', i < clicks); if (i === 2) x.textContent = clicks > 3 ? clicks : 3; });
      ok.hidden = !sent; hint.hidden = sent; again.hidden = !sent; ok.querySelector('b').textContent = clicks;
      if (sent) { void stage.offsetWidth; } stage.classList.toggle('v-sent', sent);
    }
    function press(el) { el.classList.add('tap'); setTimeout(function () { el.classList.remove('tap'); }, 180); }
    function add(i) { if (sent) reset(); qty[i] = Math.min(9, qty[i] + 1); clicks++; press(items[i].querySelector('.v-add')); render(); }
    function go() { if (sent || send.disabled) return; sent = true; clicks++; press(send); var n = new Date(), h = ('0' + n.getHours()).slice(-2) + ':' + ('0' + n.getMinutes()).slice(-2); all('time', stage).forEach(function (t) { t.textContent = h; }); render(); }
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
    if (still) { qty[0] = 1; qty[1] = 1; clicks = 2; render(); go(); }
    seen(stage, function (v) { visible = v; if (v) play(); else clearTimeout(timer); }, { threshold: 0.3 });
  })();

  /* 2. La nuit : le défilement fait tourner l'heure, éclaircit le ciel et change la scène ; et le mur de photos glisse */
  var clamp = function (x) { return x < 0 ? 0 : x > 1 ? 1 : x; };
  var lerp = function (K, p) { for (var i = 1; i < K.length; i++) if (p <= K[i][0]) { var a = K[i - 1], b = K[i], t = (p - a[0]) / ((b[0] - a[0]) || 1); return a[1].map ? a[1].map(function (v, k) { return Math.round(v + (b[1][k] - v) * t); }) : a[1] + (b[1] - a[1]) * t; } return K[K.length - 1][1]; };
  var jobs = [], queued = false;
  function frame() { queued = false; jobs.forEach(function (j) { if (j.on) j.run(); }); }
  function ask() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
  function job(el, run, resize) { var j = { on: false, run: run }; jobs.push(j); seen(el, function (v) { j.on = v; if (v) { if (resize) resize(); run(); } }, { rootMargin: '20% 0px' }); addEventListener('resize', function () { if (resize) resize(); if (j.on) ask(); }); }
  addEventListener('scroll', ask, { passive: true });

  var nuit = d.querySelector('.v-nuit');
  if (nuit && !still && 'IntersectionObserver' in window) (function () {
    nuit.classList.add('anime');
    var box = nuit.querySelector('.v-nuit-c'), g = nuit.querySelector('.v-nuit-g'), sun = nuit.querySelector('.v-soleil'), dig = all('.v-heure i', nuit), steps = all('.v-etapes li', nuit), fr = all('.v-frise li', nuit), scene = nuit.querySelector('.v-scene'), bar = nuit.querySelector('.v-frise');
    var MIN = [[0, 1360], [0.13, 1360], [0.2, 1363], [0.35, 1363], [0.46, 1690], [0.56, 1690], [0.64, 1820], [0.68, 1820], [0.85, 1870], [1, 1870]];
    var SKY = [[0, [0, 0, 0]], [0.36, [0, 0, 0]], [0.5, [13, 28, 20]], [0.66, [36, 63, 47]], [0.78, [44, 84, 62]], [0.815, [62, 126, 94]], [0.85, [176, 238, 212]], [0.92, [255, 255, 255]], [1, [255, 255, 255]]];
    var etroit = matchMedia('(max-width:760px),(max-width:1100px) and (orientation:portrait)');
    var SUN = [[0, -0.3], [0.3, -0.24], [0.6, -0.02], [0.8, 0.3], [0.9, 0.96], [1, 1.02]]; // part du disque au-dessus de l'horizon
    var CUT = [0.165, 0.375, 0.585, 0.82], now = 0, txt = '', H = 0, D = 0, h1 = 0;
    function size() {
      H = box.offsetHeight; D = sun.offsetWidth; h1 = g.clientHeight - (etroit.matches ? 50 : 60); var w = g.clientWidth, h = g.clientHeight, small = etroit.matches, top = 0;
      if (small) { var ol = nuit.querySelector('.v-etapes'); steps.forEach(function (li) { top = Math.max(top, li.offsetHeight); }); top += ol.offsetTop; }
      var z = Math.max(0.3, Math.min(small ? (w - 14) / 560 : (w * 0.5 - 20) / 560, (h - (small ? top + 34 : 128)) / 600, 1.2)); scene.style.setProperty('--z', z.toFixed(3));
      sun.style.left = small ? '' : Math.round(g.offsetLeft + w - 40 - 280 * z) + 'px'; // le disque se lève derrière la caisse
    }
    function run() {
      var r = nuit.getBoundingClientRect(), p = clamp(-r.top / ((r.height - H) || 1)), s = 1; CUT.forEach(function (c) { if (p >= c) s++; });
      if (s !== now) {
        if (now) nuit.classList.remove('s' + now); nuit.classList.add('s' + s); now = s; nuit.classList.toggle('jour', s === 5);
        steps.forEach(function (li, i) { li.classList.toggle('on', i === s - 1); }); fr.forEach(function (li, i) { li.classList.toggle('on', i === s - 1); });
      }
      nuit.style.backgroundColor = 'rgb(' + lerp(SKY, p).join(',') + ')';
      var y = lerp(SUN, p); sun.style.transform = 'translate(-50%,' + (h1 - y * D).toFixed(1) + 'px)';
      var m = Math.round(lerp(MIN, p)) % 1440, t = ('0' + Math.floor(m / 60)).slice(-2) + ('0' + m % 60).slice(-2);
      if (t !== txt) { txt = t; dig.forEach(function (x, i) { x.textContent = t[i]; }); }
      scene.style.setProperty('--k', clamp((p - 0.6) / 0.21).toFixed(3)); bar.style.setProperty('--p', p.toFixed(3));
    }
    size(); run(); job(nuit, run, size); addEventListener('load', function () { size(); run(); });
  })();

  if (!still && 'IntersectionObserver' in window) all('.v-mur').forEach(function (mur) {
    var rows = [].slice.call(mur.children);
    job(mur, function () { var r = mur.getBoundingClientRect(), q = clamp((innerHeight - r.top) / (innerHeight + r.height)), x = q * innerWidth * 0.34; rows[0].style.transform = 'translate3d(' + (-x).toFixed(1) + 'px,0,0)'; rows[1].style.transform = 'translate3d(' + (x - innerWidth * 0.06).toFixed(1) + 'px,0,0)'; });
  });

  // Téléphone : le bouton « ? » s'efface devant la nuit et devant les derniers boutons
  var calme = all('.v-nuit.anime, .v-final'); calme.forEach(function (x) { x._c = false; seen(x, function (v) { x._c = v; d.body.classList.toggle('v-scene-on', calme.some(function (y) { return y._c; })); }, { rootMargin: '-45% 0px -45% 0px' }); });

  /* Fournisseurs : le rouleau de la nuit s'imprime une commande après l'autre, une seule fois */
  var rl = d.querySelector('.v-rl');
  if (rl && !still && 'IntersectionObserver' in window) (function () {
    var n = 0, tot = all('li', rl).length, nb = rl.querySelector('.v-rl-h b'), parti = false;
    rl.classList.add('va');
    function suite() { n++; rl.style.setProperty('--n', n); nb.textContent = n; if (n < tot) setTimeout(suite, 850); }
    n = 1; rl.style.setProperty('--n', 1); nb.textContent = '1'; // jamais « 0 commande », même avant le défilement
    seen(rl, function (v) { if (v && !parti) { parti = true; setTimeout(suite, 900); } }, { threshold: 0.1 });
  })();

  /* 3. L'e-mail au fournisseur sans SoOrder, dans sa langue (mêmes phrases que l'envoi réel) */
  var MAIL = {
    fr: ['Commande de Café Ondeline pour le ', 'Bonjour,', 'Café Ondeline vous passe la commande suivante.', 'Quantité', 'Article', 'Confirmer la réception', 'fr-CH'],
    de: ['Bestellung von Café Ondeline für den ', 'Guten Tag,', 'Café Ondeline gibt Ihnen folgende Bestellung auf.', 'Menge', 'Artikel', 'Empfang bestätigen', 'de-CH'],
    it: ['Ordine di Café Ondeline per il ', 'Buongiorno,', 'Café Ondeline vi trasmette il seguente ordine.', 'Quantità', 'Articolo', 'Confermare la ricezione', 'it-CH'],
    en: ['Order from Café Ondeline for ', 'Hello,', 'Café Ondeline is placing the following order with you.', 'Quantity', 'Item', 'Confirm receipt', 'en-GB']
  };
  var mail = d.querySelector('.v-mail');
  if (mail) (function () {
    var btns = all('.v-langs button', mail), card = mail.querySelector('.v-lettre'), c = mail.querySelector('.v-lettre-c');
    function put(l) {
      var M = MAIL[l], n = new Date(Date.now() + 864e5), day = ''; try { day = new Intl.DateTimeFormat(M[6], { weekday: 'long' }).format(n) + (l === 'de' ? ', ' : ' '); } catch (e) { /* ancien navigateur : la date seule */ }
      mail.querySelector('.m-s').textContent = M[0] + day + ('0' + n.getDate()).slice(-2) + '.' + ('0' + (n.getMonth() + 1)).slice(-2) + '.' + n.getFullYear();
      ['.m-h', '.m-i', '.m-q', '.m-a', '.m-b'].forEach(function (k, i) { mail.querySelector(k).textContent = M[i + 1]; }); card.lang = l;
      btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-l') === l)); });
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { c.style.opacity = 0; setTimeout(function () { put(b.getAttribute('data-l')); c.style.opacity = 1; }, still ? 0 : 160); }); });
    var l0 = (root.lang || 'fr').slice(0, 2); put(MAIL[l0] ? l0 : 'fr');
  })();

  /* 4. Les écrans : un côté, une étape */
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

  /* 5. Le calcul : mêmes hypothèses que la page « Calculateur ». Le cadran se remplit, un tour fait 12 heures */
  var lang = (root.lang || 'fr').slice(0, 2), loc = { en: 'en-CH', es: 'es-ES', pt: 'pt-PT' }[lang] || lang + '-CH';
  var calc = d.getElementById('v-calc');
  if (calc) (function () {
    var f = function (x, n) { return x.toLocaleString(loc, { maximumFractionDigits: n, minimumFractionDigits: n }); }, rec = d.querySelector('.v-rec'), dial = rec.querySelector('.v-cadran'), TOUR = ['#dfe7e2', '#00d782', '#00a866', '#0b7a4d', '#000'];
    function run() {
      var v = all('input', calc).map(function (i) { i.style.setProperty('--p', (i.value - i.min) / (i.max - i.min) * 100 + '%'); i.parentNode.querySelector('output').textContent = i.value; return Number(i.value); });
      var n = v[0] * v[1] * 52 / 12, now = n * v[2] / 60, gain = now * 0.7, aff = gain < 2 ? gain : Math.round(gain), lap = Math.min(3, Math.floor(aff / 12)), part = Math.min(1, aff / 12 - lap); if (lap && !part) { lap--; part = 1; }
      rec.querySelector('.c-n').textContent = f(n, 0); rec.querySelector('.c-a').textContent = f(now, 1) + ' h'; rec.querySelector('.c-b').textContent = f(now - gain, 1) + ' h';
      rec.querySelector('.c-g').textContent = f(gain, gain < 2 ? 1 : 0);
      dial.style.setProperty('--g', (part * 360).toFixed(1) + 'deg'); dial.style.setProperty('--c0', TOUR[lap]); dial.style.setProperty('--c1', TOUR[lap + 1]);
    }
    calc.addEventListener('input', run); calc.addEventListener('submit', function (e) { e.preventDefault(); }); run();
  })();

  /* 6. Les prix : un côté à la fois ; pour les fournisseurs, le nombre de clients choisit la formule */
  var px = all('#tarifs .v-px'), tabs = all('#tarifs .v-seg button');
  function side(k) { px.forEach(function (x, j) { x.hidden = j !== k; }); tabs.forEach(function (t, j) { t.setAttribute('aria-selected', String(j === k)); t.tabIndex = j === k ? 0 : -1; }); }
  if (tabs.length && px.length === 2) {
    tabs.forEach(function (t, k) { t.addEventListener('click', function () { side(k); }); t.addEventListener('keydown', function (e) { if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return; var n = tabs[1 - k]; n.focus(); n.click(); }); });
    var hash = function () { var k = { '#restaurateurs': 0, '#fournisseurs': 1 }[location.hash]; if (k === undefined) return; side(k); px[k].scrollIntoView(); };
    side(0); hash(); addEventListener('hashchange', hash);
  }
  var regle = d.querySelector('.v-regle');
  if (regle) (function () {
    var N = [5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 300], r = regle.querySelector('input'), out = regle.querySelector('output'), z = all('ol li', regle), per = all('.v-per button', regle), tk = regle.closest('.v-px'), an = true;
    function run() {
      var i = Number(r.value), k = i < 6 ? 0 : i < 12 ? 1 : 2, p = z[k].getAttribute(an ? 'data-a' : 'data-m');
      out.textContent = N[i] + (i === N.length - 1 ? '+' : ''); r.setAttribute('aria-valuetext', out.textContent); r.style.setProperty('--p', i / 15 * 100 + '%');
      z.forEach(function (x, j) { x.classList.toggle('on', j === k); x.querySelector('i').textContent = x.getAttribute(an ? 'data-a' : 'data-m'); });
      tk.querySelector('.f-nom').textContent = z[k].querySelector('b').textContent; tk.querySelector('.f-l').textContent = p + '.00'; tk.querySelector('.f-n').textContent = p;
    }
    per.forEach(function (b, j) { b.addEventListener('click', function () { an = j === 0; per.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); run(); }); });
    r.addEventListener('input', run); run();
  })();

  /* 7. Téléphone : le bouton d'essai reste sous le pouce une fois le premier passé, et s'efface devant l'essai, le formulaire et le pied de page */
  var bar = d.querySelector('.v-bar'), first = d.querySelector('.v-ctas');
  if (bar && first) (function () {
    var past = false, end = false;
    var show = function () { var on = past && !end; bar.classList.toggle('in', on); d.body.classList.toggle('v-barre', on); };
    seen(first, function (v) { past = !v && first.getBoundingClientRect().top < 0; show(); });
    var zones = all('.v-stage, .v-nuit, #contact, .v-final, .cta-band, .foot');
    zones.forEach(function (x) { x._v = false; seen(x, function (v) { x._v = v; end = zones.some(function (y) { return y._v; }); show(); }); });
  })();
})();
