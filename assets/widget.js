/* Bouton « Commander chez nous » à coller sur le site d'un fournisseur.
   <script src="https://soorder.ch/assets/widget.js" data-s="ID_FOURNISSEUR" data-url="LIEN" data-lang="fr" data-style="dark" async></script>
   Aucune donnée sur le visiteur : seul le nombre de clics du jour est compté. */
(function () {
  var me = document.currentScript;
  if (!me) return;
  var sid = me.getAttribute('data-s') || '';
  var url = me.getAttribute('data-url') || '';
  if (!/^[0-9a-f-]{36}$/.test(sid) || !/^https:\/\/(soorder\.ch|pro\.soorder\.ch)\//.test(url)) return;
  var lang = (me.getAttribute('data-lang') || 'fr').slice(0, 2);
  var style = me.getAttribute('data-style') || 'dark';
  var TXT = { fr: ['Commander chez nous', 'sur SoOrder'], de: ['Bei uns bestellen', 'auf SoOrder'], it: ['Ordinate da noi', 'su SoOrder'], en: ['Order from us', 'on SoOrder'], es: ['Pida con nosotros', 'en SoOrder'], pt: ['Encomende connosco', 'na SoOrder'] }[lang] || ['Commander chez nous', 'sur SoOrder'];
  var C = { dark: ['#0f1a14', '#ffffff', '#0f1a14'], green: ['#00d884', '#000000', '#00d884'], light: ['#ffffff', '#0f1a14', '#d7dbd8'] }[style] || ['#0f1a14', '#ffffff', '#0f1a14'];
  var a = document.createElement('a');
  a.href = url; a.target = '_blank'; a.rel = 'noopener';
  a.setAttribute('aria-label', TXT[0] + ' ' + TXT[1]);
  a.style.cssText = 'display:inline-flex;align-items:center;gap:10px;padding:12px 18px;border-radius:12px;text-decoration:none;font:600 15px/1.2 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;' +
    'background:' + C[0] + ';color:' + C[1] + ';border:1px solid ' + C[2] + ';box-sizing:border-box';
  var b = document.createElement('span'); b.textContent = TXT[0];
  var s = document.createElement('span'); s.textContent = TXT[1]; s.style.cssText = 'font-weight:500;opacity:.75;font-size:13px';
  a.appendChild(b); a.appendChild(s);
  a.addEventListener('click', function () {
    try {
      fetch('https://roamxurdzxeokuglmiji.supabase.co/rest/v1/rpc/widget_click', {
        method: 'POST', keepalive: true,
        headers: { apikey: 'sb_publishable_jsdRts5CXY09WUZvNksKCw_jOQ0-5nk', 'Content-Type': 'application/json' },
        body: JSON.stringify({ p_supplier: sid })
      });
    } catch (e) { /* le lien s'ouvre quand même */ }
  });
  me.parentNode.insertBefore(a, me);
})();
