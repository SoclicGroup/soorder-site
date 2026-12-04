/* Page de remerciement : montre la suite qui correspond au formulaire envoyé (?d=fournisseur, invitation, parrainage, contact). */
(function () {
  var d = new URLSearchParams(location.search).get('d') || 'contact';
  var box = document.querySelector('.mc-kind[data-kind="' + d + '"]');
  if (!box) return;
  document.querySelectorAll('.mc-kind').forEach(function (el) { el.hidden = el !== box; });
})();
