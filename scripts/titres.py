#!/usr/bin/env python3
"""Titres et descriptions des pages principales, avec les mots que les gens tapent dans Google (données Search Console, décembre 2026).
Une ligne par page et par langue : chemin -> langue -> (titre, description). Les guides ont les leurs dans scripts/guides/.
Règles : le mot cherché d'abord, « | SoOrder » à la fin, titre de 65 signes au plus, description de 155 au plus.
À lancer avant build_geo.py (llms.txt reprend ces titres) et avant fix_meta.py (qui les recopie dans les aperçus de partage)."""
import html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {
 '': {
  'fr': ('Commande fournisseurs pour restaurants en Suisse | SoOrder', 'Commandez chez tous vos fournisseurs depuis une seule app : viande, légumes, pain, boissons. Vos prix, vos livraisons, vos factures. 14 jours gratuits.'),
  'de': ('Lieferanten-Bestellung für die Gastronomie Schweiz | SoOrder', 'Bei allen Gastro-Lieferanten in einer App bestellen: Fleisch, Gemüse, Brot, Getränke. Ihre Preise, Lieferungen und Rechnungen. 14 Tage gratis testen.'),
  'it': ('Ordini ai fornitori per ristoranti in Svizzera | SoOrder', 'Ordinate da tutti i vostri fornitori con un’unica app: carne, verdura, pane, bevande. I vostri prezzi, consegne e fatture. 14 giorni gratuiti.'),
  'en': ('Restaurant supplier ordering in Switzerland | SoOrder', 'Order from all your suppliers in one app: meat, vegetables, bread, drinks. Your prices, your deliveries, your invoices. 14 days free.'),
  'pt': ('Encomendas a fornecedores para restaurantes na Suíça | SoOrder', 'Encomende a todos os seus fornecedores numa só app: carne, legumes, pão, bebidas. Os seus preços, entregas e faturas. 14 dias grátis.'),
  'es': ('Pedidos a proveedores para restaurantes en Suiza | SoOrder', 'Pida a todos sus proveedores desde una sola app: carne, verdura, pan, bebidas. Sus precios, entregas y facturas. 14 días gratis.')},
 'restaurateurs': {
  'fr': ('Application pour commander chez ses fournisseurs | SoOrder', 'L’app des restaurants pour commander chez tous leurs fournisseurs, même ceux qui ne l’utilisent pas. CHF 29 par mois, 14 jours gratuits, sans engagement.'),
  'de': ('App für Restaurants: bei allen Lieferanten bestellen | SoOrder', 'Eine App für alle Lieferanten Ihres Restaurants, auch für jene ohne Konto. CHF 29 pro Monat, 14 Tage gratis, ohne Bindung.'),
  'it': ('App per ristoranti: ordinare da tutti i fornitori | SoOrder', 'Un’unica app per tutti i fornitori del vostro ristorante, anche quelli senza account. CHF 29 al mese, 14 giorni gratuiti, senza impegno.'),
  'en': ('App for restaurants: order from every supplier | SoOrder', 'One app for all your restaurant’s suppliers, even those without an account. CHF 29 per month, 14 days free, no commitment.'),
  'pt': ('App para restaurantes: encomendar a todos os fornecedores | SoOrder', 'Uma só app para todos os fornecedores do seu restaurante, mesmo os que não têm conta. CHF 29 por mês, 14 dias grátis, sem compromisso.'),
  'es': ('App para restaurantes: pedir a todos los proveedores | SoOrder', 'Una sola app para todos los proveedores de su restaurante, incluso los que no tienen cuenta. CHF 29 al mes, 14 días gratis, sin permanencia.')},
 'fournisseurs': {
  'fr': ('Logiciel de commande pour grossistes et fournisseurs | SoOrder', 'Recevez les commandes des restaurants déjà écrites : catalogue en ligne, prix par client, préparation, livraison, QR-facture. Dès CHF 99, sans commission.'),
  'de': ('Für Lieferanten: Restaurant-Bestellungen online | SoOrder', 'Bestellungen Ihrer Restaurants fertig geschrieben erhalten: Online-Katalog, Kundenpreise, Rüsten, Lieferung, QR-Rechnung. Ab CHF 99, ohne Kommission.'),
  'it': ('Software ordini per grossisti e fornitori | SoOrder', 'Ricevete gli ordini dei ristoranti già scritti: catalogo online, prezzi per cliente, preparazione, consegna, fattura QR. Da CHF 99, senza commissioni.'),
  'en': ('Order software for food wholesalers and suppliers | SoOrder', 'Receive restaurant orders already written: online catalogue, customer prices, picking, delivery, QR-bill. From CHF 99, no commission.'),
  'pt': ('Software de encomendas para grossistas e fornecedores | SoOrder', 'Receba as encomendas dos restaurantes já escritas: catálogo online, preços por cliente, preparação, entrega, fatura QR. Desde CHF 99, sem comissão.'),
  'es': ('Software de pedidos para mayoristas y proveedores | SoOrder', 'Reciba los pedidos de los restaurantes ya escritos: catálogo en línea, precios por cliente, preparación, entrega, factura QR. Desde CHF 99, sin comisión.')},
 'application': {
  'fr': ('Télécharger SoOrder sur iPhone et Android : app de commande', None), 'de': ('SoOrder für iPhone und Android herunterladen: Bestell-App', None),
  'it': ('Scaricare SoOrder per iPhone e Android: app per ordinare', None), 'en': ('Download SoOrder for iPhone and Android: ordering app', None),
  'pt': ('Descarregar a SoOrder para iPhone e Android: app de encomendas', None), 'es': ('Descargar SoOrder para iPhone y Android: app de pedidos', None)},
 'comment-ca-marche': {
  'fr': ('Comment commander chez ses fournisseurs avec SoOrder', None), 'de': ('So bestellen Sie bei Ihren Lieferanten mit SoOrder', None), 'it': ('Come ordinare dai propri fornitori con SoOrder', None),
  'en': ('How to order from your suppliers with SoOrder', None), 'pt': ('Como encomendar aos seus fornecedores com a SoOrder', None), 'es': ('Cómo pedir a sus proveedores con SoOrder', None)},
 'demo': {
  'fr': ('Démo : passer une commande fournisseur en 30 secondes | SoOrder', None), 'de': ('Demo: Lieferantenbestellung in 30 Sekunden | SoOrder', None), 'it': ('Demo: un ordine al fornitore in 30 secondi | SoOrder', None),
  'en': ('Demo: place a supplier order in 30 seconds | SoOrder', None), 'pt': ('Demonstração: uma encomenda em 30 segundos | SoOrder', None), 'es': ('Demo: un pedido a proveedores en 30 segundos | SoOrder', None)},
 'comparatif': {
  'fr': ('Commander par WhatsApp ou avec une app : le comparatif | SoOrder', None), 'de': ('Bestellen per WhatsApp oder mit einer App: Vergleich | SoOrder', None), 'it': ('Ordinare con WhatsApp o con un’app: il confronto | SoOrder', None), 'en': ('Ordering by WhatsApp or with an app: comparison | SoOrder', None)},
 'integrations': {
  'fr': ('Intégration Bexio, API et webhook pour vos commandes | SoOrder', None), 'de': ('Bexio-Integration, API und Webhook für Bestellungen | SoOrder', None), 'it': ('Integrazione Bexio, API e webhook per gli ordini | SoOrder', None), 'en': ('Bexio integration, API and webhook for your orders | SoOrder', None)},
 'calculateur': {
  'fr': ('Calculateur : le temps perdu à saisir les commandes | SoOrder', None), 'de': ('Rechner: Zeit bei der Bestellannahme sparen | SoOrder', None), 'it': ('Calcolatore: il tempo perso a ricopiare gli ordini | SoOrder', None), 'en': ('Calculator: time lost retyping orders | SoOrder', None)},
 'crm-fournisseurs': {
  'fr': ('CRM pour grossistes alimentaires et commerciaux | SoOrder', None), 'de': ('CRM für Lebensmittel-Grosshandel und Aussendienst | SoOrder', None), 'it': ('CRM per grossisti alimentari e venditori | SoOrder', None), 'en': ('CRM for food wholesalers and sales reps | SoOrder', None)},
 'chaines-et-cuisines-centrales': {
  'fr': ('Commandes pour chaînes de restaurants et cuisines centrales | SoOrder', None), 'de': ('Bestellungen für Restaurantketten und Zentralküchen | SoOrder', None), 'it': ('Ordini per catene di ristoranti e cucine centrali | SoOrder', None), 'en': ('Ordering for restaurant groups and central kitchens | SoOrder', None)},
 'calendrier-saison': {
  'fr': ('Fruits et légumes de saison en Suisse : calendrier par mois | SoOrder', 'Calendrier des fruits et légumes de saison en Suisse, mois par mois : ce qui se récolte, ce qui vient du stock. Un tableau clair pour composer sa carte.'),
  'de': ('Saisonkalender Schweiz: Gemüse und Früchte nach Monat | SoOrder', 'Saisonkalender für Schweizer Gemüse und Früchte, von Januar bis Dezember: was geerntet wird und was aus dem Lager kommt. Übersichtliche Saisontabelle.'),
  'it': ('Frutta e verdura di stagione in Svizzera: calendario | SoOrder', 'Calendario di frutta e verdura di stagione in Svizzera, mese per mese: cosa si raccoglie e cosa viene dalle scorte. Una tabella chiara.'),
  'en': ('Seasonal fruit and vegetables in Switzerland: calendar | SoOrder', 'Swiss seasonal fruit and vegetable calendar, month by month: what is harvested and what comes from storage, in one clear table.')},
 'calendrier-restauration': {
  'fr': ('Jours fériés et fêtes 2027 en Suisse pour restaurants | SoOrder', None), 'de': ('Feiertage und Feste 2027 für Restaurants in der Schweiz | SoOrder', None), 'it': ('Feste e giorni festivi 2027 per ristoranti in Svizzera | SoOrder', None), 'en': ('Swiss holidays 2027 for restaurants: what to order | SoOrder', None)},
 'modeles-gratuits': {
  'fr': ('Modèles gratuits restaurant : bon de commande, HACCP, Excel | SoOrder', 'À télécharger gratuitement : bon de commande (PDF, Excel), contrôle à la réception, registre des températures HACCP, liste de prix. Sans inscription.'),
  'de': ('Vorlagen Gastronomie gratis: Bestellliste, HACCP, Excel | SoOrder', 'Gratis herunterladen: Bestellliste (PDF, Excel), Wareneingangskontrolle, Temperaturblatt für HACCP und Preisliste. Ohne Anmeldung.'),
  'it': ('Modelli gratuiti per ristoranti: ordini, HACCP, Excel | SoOrder', 'Da scaricare gratis: buono d’ordine (PDF, Excel), controllo al ricevimento, registro delle temperature HACCP, listino prezzi. Senza registrazione.'),
  'en': ('Free restaurant templates: order form, HACCP, Excel | SoOrder', 'Free downloads: order form (PDF, Excel), goods receiving check, HACCP temperature log, price list. No sign-up.')},
 'glossaire': {
  'fr': ('Glossaire des achats en restauration : 32 mots expliqués | SoOrder', None), 'de': ('Glossar Gastronomie-Einkauf: 32 Begriffe erklärt | SoOrder', None), 'it': ('Glossario degli acquisti nella ristorazione | SoOrder', None)},
 'institutions': {
  'fr': ('Commandes de denrées pour EMS, hôpitaux et cantines | SoOrder', None), 'de': ('Lebensmittel bestellen für Heime, Spitäler, Kantinen | SoOrder', None), 'it': ('Ordini alimentari per case anziani, ospedali e mense | SoOrder', None), 'en': ('Food ordering for care homes, hospitals and canteens | SoOrder', None)},
 'institutions/ems': {'fr': ('Commandes pour EMS : budgets, régimes et validation | SoOrder', None), 'de': ('Bestellsystem für Alters- und Pflegeheime | SoOrder', None), 'it': ('Ordini per case per anziani: budget, diete, approvazione | SoOrder', None)},
 'institutions/hopitaux': {'fr': ('Commandes pour cuisines d’hôpital et cliniques | SoOrder', None), 'de': ('Bestellsystem für Spitalküchen und Kliniken | SoOrder', None), 'it': ('Ordini per cucine di ospedali e cliniche | SoOrder', None)},
 'institutions/cantines-scolaires': {'fr': ('Commandes pour cantines scolaires en Suisse | SoOrder', None), 'de': ('Bestellsystem für Schulkantinen und Mensen | SoOrder', None), 'it': ('Ordini per mense scolastiche | SoOrder', None)},
 'institutions/creches': {'fr': ('Commander les denrées d’une crèche simplement | SoOrder', None), 'de': ('Lebensmittel bestellen für Kitas und Krippen | SoOrder', None), 'it': ('Ordini alimentari per asili nido | SoOrder', None)},
 'institutions/restaurants-entreprise': {'fr': ('Commandes pour restaurants d’entreprise | SoOrder', None), 'de': ('Bestellsystem für Personalrestaurants und Kantinen | SoOrder', None), 'it': ('Ordini per mense aziendali | SoOrder', None)},
 'metiers': {'fr': ('Logiciel de commande par métier : boucher, primeur… | SoOrder', None), 'de': ('Bestellsystem nach Branche: Metzger, Gemüse, Getränke | SoOrder', None), 'it': ('Software ordini per mestiere: carne, verdura, bevande | SoOrder', None)},
 'metiers/boucherie': {'fr': ('Logiciel de commande pour boucherie en gros | SoOrder', None), 'de': ('Bestellsystem für Metzgereien und Fleischhandel | SoOrder', None), 'it': ('Software ordini per macellerie e grossisti di carne | SoOrder', None)},
 'metiers/primeur': {'fr': ('Logiciel de commande pour primeur et grossiste en légumes | SoOrder', None), 'de': ('Bestellsystem für Gemüse- und Früchtehändler | SoOrder', None), 'it': ('Software ordini per grossisti di frutta e verdura | SoOrder', None)},
 'metiers/boissons': {'fr': ('Logiciel de commande pour distributeur de boissons | SoOrder', None), 'de': ('Bestellsystem für Getränkehändler und Getränkegrosshandel | SoOrder', None), 'it': ('Software ordini per distributori di bevande | SoOrder', None)},
 'metiers/boulangerie': {'fr': ('Logiciel de commande pour boulangerie en gros | SoOrder', None), 'de': ('Bestellsystem für Bäckereien und Konditoreien | SoOrder', None), 'it': ('Software ordini per panetterie e pasticcerie | SoOrder', None)},
 'metiers/poissonnerie': {'fr': ('Logiciel de commande pour poissonnerie et mareyeur | SoOrder', None), 'de': ('Bestellsystem für Fischhändler und Comestibles | SoOrder', None), 'it': ('Software ordini per pescherie e grossisti di pesce | SoOrder', None)},
 'metiers/produits-laitiers': {'fr': ('Logiciel de commande pour laiterie et fromager | SoOrder', None), 'de': ('Bestellsystem für Molkereien und Käsehändler | SoOrder', None), 'it': ('Software ordini per latterie e caseifici | SoOrder', None)},
 'metiers/epicerie': {'fr': ('Logiciel de commande pour grossiste alimentaire | SoOrder', None), 'de': ('Bestellsystem für Lebensmittel-Grosshändler | SoOrder', None), 'it': ('Software ordini per grossisti alimentari | SoOrder', None)},
 'metiers/emballages': {'fr': ('Logiciel de commande pour emballages et hygiène | SoOrder', None), 'de': ('Bestellsystem für Verpackungs- und Hygienehändler | SoOrder', None), 'it': ('Software ordini per imballaggi e prodotti d’igiene | SoOrder', None)},
 'devenir-fournisseur': {'fr': ('Vendre aux restaurants en Suisse : devenir fournisseur | SoOrder', None), 'de': ('An Restaurants verkaufen: Lieferant auf SoOrder werden', None), 'it': ('Vendere ai ristoranti in Svizzera: diventare fornitore | SoOrder', None), 'en': ('Sell to restaurants in Switzerland: become a supplier | SoOrder', None)},
 'questions-restaurateurs': {'fr': ('Questions des restaurants sur la commande fournisseurs | SoOrder', None), 'de': ('Fragen der Restaurants zur Lieferantenbestellung | SoOrder', None)},
 'livreurs': {'fr': ('Application livreur : tournées et preuve de livraison | SoOrder', None), 'de': ('Fahrer-App: Touren und Liefernachweis für Lieferanten | SoOrder', None), 'it': ('App autisti: giri e prova di consegna | SoOrder', None), 'en': ('Driver app: delivery rounds and proof of delivery | SoOrder', None)},
 'fiduciaires': {'fr': ('Fiduciaires : factures et écritures des clients restaurants | SoOrder', None), 'de': ('Treuhänder: Rechnungen und Buchungen der Gastro-Kunden | SoOrder', None)},
 'guide-excel': {'fr': ('Importer sa liste de prix Excel et vendre en ligne | SoOrder', 'Transformez votre liste de prix Excel en catalogue en ligne pour vos restaurants : les colonnes utiles, les six étapes et un modèle à télécharger.'),
  'de': ('Preisliste aus Excel importieren und online verkaufen | SoOrder', 'Machen Sie aus Ihrer Excel-Preisliste einen Online-Katalog für Restaurants: nötige Spalten, sechs Schritte und eine Vorlage zum Herunterladen.')},
 'reponses/arreter-commandes-whatsapp': {
  'fr': ('Ne plus prendre les commandes par WhatsApp : la méthode | SoOrder', 'Fournisseur : faites passer vos restaurants de WhatsApp à un catalogue en ligne, un client après l’autre, sans perdre de commande. La méthode, pas à pas.'),
  'de': ('Keine Bestellungen mehr per WhatsApp: so geht es | SoOrder', 'Für Lieferanten: Restaurants von WhatsApp auf einen Online-Katalog umstellen, Kunde für Kunde, ohne eine Bestellung zu verlieren. Schritt für Schritt.'),
  'it': ('Basta ordini via WhatsApp: il metodo per i fornitori | SoOrder', 'Per i fornitori: come passare i ristoranti da WhatsApp a un catalogo online, un cliente alla volta, senza perdere un ordine.')},
 'reponses/commander-plusieurs-fournisseurs': {
  'fr': ('Commander chez plusieurs fournisseurs avec une seule app | SoOrder', 'Un seul panier pour tous vos fournisseurs, avec vos prix, l’heure limite et le minimum de chacun. Même ceux qui n’utilisent pas l’application.'),
  'de': ('Bei mehreren Lieferanten mit einer App bestellen | SoOrder', 'Ein Warenkorb für alle Lieferanten, mit Ihren Preisen, Bestellschluss und Mindestbestellwert. Auch für Lieferanten, die keine App nutzen.'),
  'it': ('Ordinare da più fornitori con una sola app | SoOrder', 'Un unico carrello per tutti i fornitori, con i vostri prezzi, l’orario limite e l’ordine minimo. Anche per chi non usa l’app.')},
 'reponses/commandes-dans-bexio': {
  'fr': ('Envoyer les commandes de ses clients dans Bexio | SoOrder', 'Chaque commande confirmée crée une commande client dans Bexio, avec vos prix, la TVA et la référence. La marche à suivre pour les fournisseurs.'),
  'de': ('Kundenbestellungen automatisch in Bexio übernehmen | SoOrder', 'Jede bestätigte Bestellung erstellt einen Auftrag in Bexio, mit Ihren Preisen, MWST und Referenz. So richten Lieferanten die Verbindung ein.'),
  'it': ('Trasferire gli ordini dei clienti in Bexio | SoOrder', 'Ogni ordine confermato crea un ordine cliente in Bexio, con i vostri prezzi, l’IVA e il riferimento. Come attivare il collegamento.')},
 'reponses/eviter-erreurs-preparation': {
  'fr': ('Éviter les erreurs de préparation au dépôt alimentaire | SoOrder', 'Bon unique trié par emplacement, scan de chaque article, pesée avant le départ : comment un dépôt alimentaire réduit ses erreurs de préparation.'),
  'de': ('Rüstfehler im Lebensmittellager vermeiden | SoOrder', 'Rüstschein nach Lagerplatz sortiert, jeder Artikel gescannt, Gewicht vor der Abfahrt geprüft: So sinken die Fehler beim Rüsten im Lebensmittellager.'),
  'it': ('Evitare errori di preparazione in magazzino | SoOrder', 'Lista unica ordinata per posizione, ogni articolo scansionato, peso controllato prima della partenza: meno errori nel magazzino alimentare.')},
 'reponses/logiciel-commande-grossiste': {
  'fr': ('Logiciel de prise de commande pour grossiste alimentaire | SoOrder', 'Les critères pour choisir un logiciel de commande quand on est grossiste alimentaire en Suisse : prix par client, heure limite, dépôt, livraison, Bexio.'),
  'de': ('Bestellsoftware für den Lebensmittel-Grosshandel | SoOrder', 'Worauf Lebensmittel-Grosshändler in der Schweiz bei einer Bestellsoftware achten sollten: Kundenpreise, Bestellschluss, Lager, Lieferung und Bexio.'),
  'it': ('Software ordini per grossisti alimentari in Svizzera | SoOrder', 'Come scegliere un software per gli ordini per un grossista alimentare in Svizzera: prezzi per cliente, orario limite, magazzino, consegna, Bexio.')},
 'reponses/prix-par-client': {
  'fr': ('Donner un prix différent à chaque restaurant client | SoOrder', 'Prix négociés par restaurant, remises par quantité et dates de fin : chaque client voit ses prix dans le catalogue, jamais ceux des autres.'),
  'de': ('Unterschiedliche Preise für jeden Restaurantkunden | SoOrder', 'Ausgehandelte Preise pro Restaurant, Mengenrabatte und Ablaufdaten: Jeder Kunde sieht im Katalog nur seine Preise, nie die der anderen.'),
  'it': ('Prezzi diversi per ogni ristorante cliente | SoOrder', 'Prezzi negoziati per ristorante, sconti per quantità e date di scadenza: ogni cliente vede solo i propri prezzi nel catalogo.')},
 'reponses/relancer-factures-impayees': {
  'fr': ('Relancer un restaurant qui ne paie pas ses factures | SoOrder', 'Premier rappel poli juste après l’échéance, second plus ferme, lien de paiement : comment relancer un restaurant sans abîmer la relation.'),
  'de': ('Restaurants mahnen, die ihre Rechnung nicht zahlen | SoOrder', 'Freundliche erste Erinnerung nach dem Fälligkeitsdatum, zweite Mahnung bestimmter, mit Zahlungslink: So mahnen Lieferanten richtig.'),
  'it': ('Sollecitare un ristorante che non paga le fatture | SoOrder', 'Primo sollecito cortese dopo la scadenza, secondo più deciso, link di pagamento: come sollecitare senza rovinare il rapporto.')},
 'reponses/trouver-fournisseur-restaurant-geneve': {
  'fr': ('Trouver un fournisseur pour son restaurant à Genève | SoOrder', 'Grossiste ou spécialiste, jours de livraison dans votre quartier, minimum de commande, heure limite : comment choisir ses fournisseurs à Genève.'),
  'de': ('Lieferanten für ein Restaurant in Genf finden | SoOrder', 'Grosshändler oder Spezialist, Liefertage im Quartier, Mindestbestellwert, Bestellschluss: So wählen Sie Lieferanten für Ihr Restaurant in Genf.'),
  'it': ('Trovare un fornitore per un ristorante a Ginevra | SoOrder', 'Grossista o specialista, giorni di consegna nel quartiere, ordine minimo, orario limite: come scegliere i fornitori a Ginevra.')},
}
# Descriptions trop longues, sans toucher au titre
D = {
 'aide': {'fr': 'Centre d’aide SoOrder : créer un compte, passer une commande, inviter ses clients, importer un catalogue, préparer et livrer. Pas à pas, avec captures.', 'de': 'SoOrder Hilfe-Center: Konto eröffnen, bestellen, Kunden einladen, Katalog importieren, rüsten und liefern. Schritt für Schritt, mit Bildern.'},
 'ia': {'de': 'Bestellungen aus Nachrichten oder Fotos lesen, Offerten vorbereiten, Produktdaten ergänzen, übersetzen: wo SoOrder KI nutzt und was normal gerechnet wird.'},
 'integrations': {'fr': 'Bexio, API, webhook signé, Make et Zapier, paiement par carte, commandes par SMS ou WhatsApp : SoOrder se branche sur les outils d’un fournisseur.', 'de': 'Bexio, API, signierter Webhook, Make und Zapier, Kartenzahlung, Bestellungen per SMS oder WhatsApp: So verbindet sich SoOrder mit Ihren Programmen.'},
 'livreurs': {'fr': 'L’application SoOrder pour les livreurs : tournée dans le bon ordre, colis scannés, photo ou signature à la livraison, consignes et retours.', 'de': 'Die SoOrder-App für Fahrer: Tour in der richtigen Reihenfolge, gescannte Pakete, Foto oder Unterschrift bei der Lieferung, Depot und Retouren.'},
 'devenir-fournisseur': {'de': 'Grosshändler, Produzenten, Bäcker, Metzger: Erhalten Sie die Bestellungen Ihrer Restaurants online. Hinterlassen Sie Ihre Angaben, wir melden uns.'},
}
H1M = {
 'metiers/boucherie': ('Logiciel de commande pour boucheries et charcuteries', 'Bestellsystem für Metzgereien und Fleischhändler', 'Software per gli ordini di macellerie e salumerie'),
 'metiers/primeur': ('Logiciel de commande pour primeurs et grossistes en fruits et légumes', 'Bestellsystem für Früchte- und Gemüsehändler', 'Software per gli ordini di grossisti di frutta e verdura'),
 'metiers/boissons': ('Logiciel de commande pour distributeurs de boissons', 'Bestellsystem für Getränkehändler', 'Software per gli ordini di distributori di bevande'),
 'metiers/boulangerie': ('Logiciel de commande pour boulangeries et pâtisseries', 'Bestellsystem für Bäckereien und Konditoreien', 'Software per gli ordini di panetterie e pasticcerie'),
 'metiers/poissonnerie': ('Logiciel de commande pour poissonneries et mareyeurs', 'Bestellsystem für Fischhändler und Comestibles', 'Software per gli ordini di pescherie e grossisti di pesce'),
 'metiers/produits-laitiers': ('Logiciel de commande pour crèmeries et grossistes en produits laitiers', 'Bestellsystem für Molkereien und Käsehändler', 'Software per gli ordini di latterie e grossisti di latticini'),
 'metiers/epicerie': ('Logiciel de commande pour grossistes alimentaires et produits secs', 'Bestellsystem für Lebensmittel-Grosshändler', 'Software per gli ordini di grossisti alimentari'),
 'metiers/emballages': ('Logiciel de commande pour fournisseurs d’emballages et d’hygiène', 'Bestellsystem für Verpackungs- und Hygienehändler', 'Software per gli ordini di imballaggi e prodotti d’igiene'),
 'metiers': ('Logiciel de commande pour votre métier', 'Bestellsystem für Ihre Branche', 'Software per gli ordini del vostro mestiere'),
 'institutions/ems': ('Commandes fournisseurs pour EMS et maisons de retraite', 'Bestellsystem für Alters- und Pflegeheime', 'Ordini ai fornitori per case per anziani'),
 'institutions/hopitaux': ('Commandes fournisseurs pour hôpitaux et cliniques', 'Bestellsystem für Spitäler und Kliniken', 'Ordini ai fornitori per ospedali e cliniche'),
 'institutions/cantines-scolaires': ('Commandes fournisseurs pour cantines scolaires', 'Bestellsystem für Schulkantinen und Mensen', 'Ordini ai fornitori per mense scolastiche'),
 'institutions/creches': ('Commandes fournisseurs pour crèches et accueil de jour', 'Lebensmittel bestellen für Kitas und Krippen', 'Ordini ai fornitori per asili nido'),
 'institutions/restaurants-entreprise': ('Commandes fournisseurs pour restaurants d’entreprise', 'Bestellsystem für Personalrestaurants', 'Ordini ai fornitori per mense aziendali'),
}
H1 = {**{(p, l): v[i] for p, v in H1M.items() for i, l in enumerate(('fr', 'de', 'it'))}, ('calendrier-saison', 'de'): 'Saisonkalender Schweiz: Gemüse und Früchte, Monat für Monat', ('calendrier-saison', 'fr'): 'Fruits et légumes de saison en Suisse, mois par mois',
      ('calendrier-saison', 'it'): 'Frutta e verdura di stagione in Svizzera, mese per mese', ('calendrier-saison', 'en'): 'Seasonal fruit and vegetables in Switzerland, month by month'}
MOIS = {'fr': ('Fruits et légumes de saison en ', 'En '), 'de': ('Saisonkalender ', 'Im '), 'it': ('Di stagione a ', 'A '), 'en': ('In season in ', 'In ')}
def main():
  n = 0
  for p, L in T.items():
    for l, (t, d) in L.items():
      f = os.path.join(ROOT, '' if l == 'fr' else l, (p or 'index') + '.html')
      if not os.path.exists(f): print('absente :', f); continue
      s = o = open(f, encoding='utf-8').read()
      if '<!-- soorder-guide -->' in s[:400]: continue
      q = lambda x: html.escape(x, quote=True)
      s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{q(t)}</title>', s, count=1, flags=re.S)
      s = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + q(t) + '"', s, count=1)
      if d:
        s = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + q(d) + '"', s, count=1)
        s = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + q(d) + '"', s, count=1)
      if (p, l) in H1: s = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + H1[(p, l)] + m.group(2), s, count=1, flags=re.S)
      if p == 'calendrier-saison':  # titres des mois : « Saisonkalender September » plutôt que « Im September »
        a, b = MOIS[l]; s = re.sub(r'(<div class="sz-m"[^>]*><h3>)' + b, lambda m: m.group(1) + a, s)
        if l == 'it': s = s.replace('<h3>Di stagione a a', '<h3>Di stagione ad a')  # ad aprile, ad agosto
      if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
  for p, L in D.items():
    for l, d in L.items():
      f = os.path.join(ROOT, '' if l == 'fr' else l, p + '.html'); s = o = open(f, encoding='utf-8').read(); q = html.escape(d, quote=True)
      for k in ('name="description"', 'property="og:description"'): s = re.sub(r'(<meta ' + k + r' content=")[^"]*"', lambda m: m.group(1) + q + '"', s, count=1)
      if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
  # Espace entre deux lignes d'un grand titre : sans lui, un robot lit « Commandezà tous »
  import glob
  k = 0
  for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    if '/scripts/' in f.replace(os.sep, '/'): continue
    s = open(f, encoding='utf-8').read()
    # Titre trop long : Google affiche déjà le nom du site, la place va aux mots utiles
    s2 = re.sub(r'<title>([^<]*) \| SoOrder</title>', lambda m: m.group(0) if len(html.unescape(m.group(1))) <= 58 else f'<title>{m.group(1)}</title>', s, count=1)
    if s2 != s: open(f, 'w', encoding='utf-8').write(s2); s = s2
    t = re.sub(r'<h([123])\b[^>]*>.*?</h\1>', lambda m: re.sub(r'(?<=[^\s>])(<br ?/?>|<span class="light">)', r' \1', re.sub(r'(</span>)(<span class="light">)', r'\1 \2', m.group(0))), s, flags=re.S)
    if t != s: open(f, 'w', encoding='utf-8').write(t); k += 1
  print('titres :', n, 'pages,', k, 'grands titres espacés')
if __name__ == '__main__': main()
