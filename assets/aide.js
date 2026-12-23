/* Bouton « Une question ? » : cherche dans les questions fréquentes de la langue de la page, sans rien envoyer. */
(function () {
  if (document.getElementById('aide-btn')) return;
  var L = (document.documentElement.lang || 'fr').slice(0, 2);
  if (['fr', 'de', 'it', 'en', 'pt', 'es'].indexOf(L) < 0) L = 'fr';
  var data = null, open = false, off = false;
  var API = 'https://roamxurdzxeokuglmiji.supabase.co/functions/v1/site-assistant';
  var css = '#aide-btn,#aide-panel{font-family:Montserrat,system-ui,sans-serif;-webkit-font-smoothing:antialiased}#aide-btn{position:fixed;right:18px;bottom:18px;z-index:60;background:#000;color:#fff;border:0;border-radius:999px;padding:13px 20px;font-weight:700;font-size:15px;cursor:pointer;box-shadow:0 8px 28px rgba(0,0,0,.25)}' +
    '@media (max-width:760px){#aide-btn{width:52px;height:52px;padding:0;font-size:0;right:14px;bottom:14px}#aide-btn::before{content:"?";font-size:23px;font-weight:800}}#aide-btn:focus-visible,#aide-panel button:focus-visible{outline:3px solid #00d782;outline-offset:2px}' +
    '#aide-panel{position:fixed;right:18px;bottom:76px;z-index:61;width:min(380px,calc(100vw - 36px));max-height:min(560px,calc(100vh - 110px));display:flex;flex-direction:column;background:#fff;border:1px solid #e7e9e8;border-radius:20px;box-shadow:0 16px 50px rgba(0,0,0,.2);overflow:hidden}' +
    '#aide-panel[hidden]{display:none}#aide-head{display:flex;align-items:center;justify-content:space-between;padding:16px 18px 6px}#aide-head h2{margin:0;font-size:17px;font-weight:800}' +
    '#aide-x{border:0;background:none;font-size:22px;line-height:1;cursor:pointer;padding:4px 8px}#aide-q{margin:6px 18px 10px;height:44px;border:1.5px solid #e7e9e8;border-radius:12px;padding:0 12px;font:inherit;font-size:15px}#aide-q:focus{outline:none;border-color:#000}' +
    '#aide-list{overflow:auto;padding:0 18px}#aide-list details{border-top:1px solid #eef0ef;padding:10px 0}#aide-list summary{cursor:pointer;font-weight:700;font-size:15px}#aide-list p{margin:8px 0 0;font-size:14.5px;line-height:1.6;color:#3d4440}' +
    '#aide-foot{padding:12px 18px 16px;border-top:1px solid #eef0ef;display:flex;flex-wrap:wrap;gap:8px 14px;font-size:14px}#aide-foot a{color:inherit}.aide-none{font-size:14.5px;color:#5f6661;margin:10px 0}' +
    '#aide-ask{margin:4px 18px 10px;align-self:flex-start;background:#000;color:#fff;border:0;border-radius:999px;padding:9px 16px;font:inherit;font-weight:700;font-size:14px;cursor:pointer}#aide-ask[hidden],#aide-ans[hidden]{display:none}' +
    '#aide-ans{margin:0 18px 10px;padding:12px 14px;border-radius:14px;background:#f3fbf7;font-size:14.5px;line-height:1.6}#aide-ans small{display:block;margin-top:8px;color:#5f6661;font-size:12.5px}' +
    '@media (prefers-reduced-motion:no-preference){#aide-panel{transition:opacity .15s}}@media print{#aide-btn,#aide-panel{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var btn = document.createElement('button'); btn.id = 'aide-btn'; btn.type = 'button'; btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'aide-panel');
  btn.textContent = { fr: 'Une question ?', de: 'Eine Frage?', it: 'Una domanda?', en: 'A question?', pt: 'Uma pergunta?', es: '¿Una pregunta?' }[L] || 'Une question ?';
  document.body.appendChild(btn);
  var panel = document.createElement('div'); panel.id = 'aide-panel'; panel.hidden = true; panel.setAttribute('role', 'dialog');
  document.body.appendChild(panel);
  var norm = function (s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' '); };
  var esc = function (s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; };

  function list(q) {
    var words = norm(q).split(/\s+/).filter(function (w) { return w.length > 2; });
    var rows = data.qa.map(function (x, i) {
      var t = norm(x[0] + ' ' + x[0] + ' ' + x[1]), s = 0;
      words.forEach(function (w) { if (t.indexOf(w) >= 0) s += norm(x[0]).indexOf(w) >= 0 ? 3 : 1; });
      return { x: x, s: words.length ? s : 100 - i };
    }).filter(function (r) { return r.s > 0; }).sort(function (a, b) { return b.s - a.s; }).slice(0, words.length ? 4 : 5);
    var el = document.getElementById('aide-list');
    el.innerHTML = rows.length ? rows.map(function (r, i) { return '<details' + (words.length && i === 0 ? ' open' : '') + '><summary>' + esc(r.x[0]) + '</summary><p>' + esc(r.x[1]) + '</p></details>'; }).join('')
      : '<p class="aide-none">' + esc(data.ui.help_none) + '</p>';
  }
  function build() {
    var u = data.ui;
    panel.setAttribute('aria-label', u.help_h);
    panel.innerHTML = '<div id="aide-head"><h2>' + esc(u.help_h) + '</h2><button id="aide-x" type="button" aria-label="' + esc(u.help_close) + '">×</button></div>' +
      '<input id="aide-q" type="search" placeholder="' + esc(u.help_ph) + '" aria-label="' + esc(u.help_h) + '" maxlength="300">' +
      (u.help_ask ? '<button id="aide-ask" type="button" hidden>' + esc(u.help_ask) + '</button><div id="aide-ans" aria-live="polite" hidden></div>' : '') + '<div id="aide-list"></div>' +
      '<div id="aide-foot"><a href="' + esc(data.all) + '">' + esc(u.help_all) + '</a>' + data.links.map(function (l) { return '<a href="' + esc(l[1]) + '">' + esc(l[0]) + '</a>'; }).join('') +
      '<a href="mailto:contact@soorder.ch">' + esc(u.help_mail) + '</a></div>';
    document.getElementById('aide-x').addEventListener('click', toggle);
    var q = document.getElementById('aide-q');
    var ask = document.getElementById('aide-ask'), ans = document.getElementById('aide-ans');
    q.addEventListener('input', function () { list(q.value); if (ask) { ask.hidden = q.value.trim().length < 8 || off; ans.hidden = true; } });
    q.addEventListener('keydown', function (e) { if (e.key === 'Enter' && ask && !ask.hidden) { e.preventDefault(); askIt(); } });
    if (ask) ask.addEventListener('click', askIt);
    function askIt() {
      var text = q.value.trim(); if (text.length < 3) return;
      ask.disabled = true; ans.hidden = false; ans.textContent = u.help_wait;
      fetch(API, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ q: text.slice(0, 300), lang: L }) })
        .then(function (r) { return r.json().then(function (j) { return { s: r.status, j: j }; }); })
        .then(function (r) {
          if (r.j && r.j.answer) { ans.innerHTML = esc(r.j.answer) + '<small>' + esc(u.help_ai) + '</small>'; return; }
          if (r.j && r.j.error === 'off') { off = true; ask.hidden = true; ans.hidden = true; return; }
          ans.textContent = r.s === 429 ? u.help_limit : u.help_err;
        })
        .catch(function () { ans.textContent = u.help_err; })
        .then(function () { ask.disabled = false; });
    }
    list('');
  }
  function toggle() {
    open = !open;
    btn.setAttribute('aria-expanded', String(open));
    if (open && !data) {
      fetch('/assets/aide-' + L + '.json').then(function (r) { return r.json(); }).then(function (d) { data = d; build(); panel.hidden = false; document.getElementById('aide-q').focus(); })
        .catch(function () { open = false; btn.setAttribute('aria-expanded', 'false'); location.href = 'mailto:contact@soorder.ch'; });
      return;
    }
    panel.hidden = !open;
    if (open) document.getElementById('aide-q').focus(); else btn.focus();
  }
  btn.addEventListener('click', toggle);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) toggle(); });
})();
