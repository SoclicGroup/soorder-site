/* Envoi du formulaire de contact sans quitter la page. */
(function () {
  var G = window.SO_FORM || {};
  // Après l'envoi : la demande est aussi enregistrée chez SoOrder, qui envoie un e-mail de confirmation (et une relance pour les fournisseurs).
  // Sans effet sur l'envoi si Supabase ne répond pas.
  function lead(fd, kind, lg) {
    try {
      var v = function (k) { var x = fd.get(k); return x == null ? null : String(x).slice(0, 1000) || null; };
      if (v('_gotcha') || !v('email')) return;
      var src = (location.search.match(/[?&](?:utm_source|ref)=([a-z0-9._-]{1,60})/i) || [])[1] || null;
      fetch('https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/site_lead', {
        method: 'POST', keepalive: true,
        headers: { apikey: 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk', 'content-type': 'application/json' },
        body: JSON.stringify({ p_kind: kind, p_lang: lg, p_email: v('email'), p_name: v('nom'), p_company: v('entreprise') || v('etablissement') || v('restaurant'),
          p_phone: v('telephone'), p_city: v('ville'), p_message: [v('produits'), v('fournisseur') && 'Fournisseur : ' + v('fournisseur'), v('message')].filter(Boolean).join('\n') || null,
          p_source: src || location.pathname.slice(0, 80) })
      }).catch(function () { /* sans effet */ });
    } catch (e) { /* sans effet */ }
  }
  document.querySelectorAll('form[action*="formspree"]').forEach(function (form) {
    // Messages traduits posés dans le formulaire (data-msg), sinon ceux de la page
    var M = {};
    ['ok', 'err', 'sending'].forEach(function (k) { var el = form.querySelector('[data-msg="' + k + '"]'); M[k] = el ? el.textContent : G[k]; });
    var btn = form.querySelector('[type=submit]');
    var note = document.createElement('p');
    note.className = 'full'; note.setAttribute('role', 'status');
    note.style.cssText = 'margin:0;font-weight:600;font-size:16px;line-height:1.5';
    form.appendChild(note);
    form.addEventListener('submit', function (e) {
      if (!window.fetch) return;
      e.preventDefault();
      var label = btn.innerHTML;
      btn.disabled = true; btn.textContent = M.sending || '…'; note.textContent = '';
      var fd = new FormData(form);
      fetch(form.action, { method: 'POST', body: fd, headers: { Accept: 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset(); note.style.color = '#00a865'; note.textContent = M.ok || 'OK';
          // Page de remerciement avec la suite, selon le formulaire
          var subj = (form.querySelector('[name=_subject]') || {}).value || '';
          var kind = form.getAttribute('data-merci') || (/invitation/i.test(subj) ? 'invitation' : /parrainage/i.test(subj) ? 'parrainage' : /fournisseur/i.test(subj) ? 'fournisseur' : 'contact');
          var lg = (document.documentElement.lang || 'fr').slice(0, 2);
          lead(fd, kind, lg);
          setTimeout(function () { location.href = (lg === 'fr' ? '' : '/' + lg) + '/merci?d=' + kind; }, 600);
        })
        .catch(function () { note.style.color = '#c0392b'; note.textContent = M.err || 'Erreur'; })
        .then(function () { btn.disabled = false; btn.innerHTML = label; });
    });
  });
})();
