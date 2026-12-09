/* Menus de l'en-tête (langue, menu sur tablette et téléphone) : un seul ouvert à la fois,
   fermés par un clic ailleurs, par la touche Échap et après le choix d'un lien. Sans ce script, ils s'ouvrent et se ferment quand même. */
(function () {
  var SEL = 'details.lang, details.burger';
  function each(fn) { [].forEach.call(document.querySelectorAll(SEL), fn); }
  document.addEventListener('click', function (e) {
    var inside = e.target.closest ? e.target.closest(SEL) : null;
    each(function (d) { if (d !== inside) d.open = false; });
    if (inside && e.target.closest('a')) inside.open = false;
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    each(function (d) { if (d.open) { d.open = false; var s = d.querySelector('summary'); if (s) s.focus(); } });
  });
})();
