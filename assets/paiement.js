/* Retour de paiement Stripe. */
(function () {
  var T = window.SO_T || function (s) { return s; }, P = window.SO_P || function (p) { return p; };
  var st = new URLSearchParams(location.search).get('statut');
  var t = document.getElementById('pay-title'), p = document.getElementById('pay-text');
  if (st === 'ok') { t.textContent = T('Paiement reçu, merci.'); p.textContent = T('Votre fournisseur est prévenu. La commande apparaît comme payée dans l’application d’ici quelques instants.'); }
  else if (st === 'annule') { t.textContent = T('Paiement annulé'); p.textContent = T('Aucun montant n’a été débité. Vous pouvez réessayer depuis la commande dans l’application.'); }
})();
