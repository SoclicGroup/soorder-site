/* Formulaire fournisseur en deux temps : entreprise et téléphone, puis les détails facultatifs. Sans JavaScript, tout est visible. */
(function () {
  var form = document.querySelector('.sup-form'); if (!form) return;
  var s1 = form.querySelector('[data-step="1"]'), s2 = form.querySelector('[data-step="2"]'), next = form.querySelector('.fs-next');
  var send = form.querySelector('[type=submit]'), c1 = form.querySelector('[data-fs="1"]'), c2 = form.querySelector('[data-fs="2"]');
  if (!s1 || !s2 || !next || !send) return;
  s2.hidden = true; send.hidden = true; next.hidden = false; if (c1) c1.hidden = false;
  next.addEventListener('click', function () {
    var bad = [].slice.call(s1.querySelectorAll('input')).filter(function (i) { return !i.checkValidity(); });
    if (bad.length) { bad[0].reportValidity(); return; }
    s2.hidden = false; send.hidden = false; next.hidden = true;
    if (c1) c1.hidden = true; if (c2) c2.hidden = false;
    var f = s2.querySelector('input'); if (f) f.focus();
  });
})();
