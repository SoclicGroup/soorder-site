/* Centre d'aide : recherche dans les guides (titres, résumés et étapes), sans rien envoyer. */
(function () {
  var input = document.getElementById('aide-q');
  if (!input) return;
  var norm = function (s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
  var cards = [].slice.call(document.querySelectorAll('.aide-card'));
  var groups = [].slice.call(document.querySelectorAll('.aide-group'));
  var none = document.querySelector('.aide-none');
  cards.forEach(function (c) { c._t = norm(c.textContent); });
  input.addEventListener('input', function () {
    var words = norm(input.value).split(/\s+/).filter(Boolean), n = 0;
    cards.forEach(function (c) { var ok = words.every(function (w) { return c._t.indexOf(w) >= 0; }); c.hidden = !ok; if (ok) n++; });
    groups.forEach(function (g) { g.hidden = !g.querySelector('.aide-card:not([hidden])'); });
    if (none) none.hidden = n > 0;
  });
})();
