/* Calendrier de saison : met en avant le mois en cours. */
(function () {
  var m = new Date().getMonth() + 1;
  document.querySelectorAll('.sz thead th[data-m="' + m + '"], .sz-m[data-m="' + m + '"]').forEach(function (el) { el.classList.add('now'); });
})();
