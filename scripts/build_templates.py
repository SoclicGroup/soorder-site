#!/usr/bin/env python3
"""Modèles PDF gratuits (bon de commande, registre des températures) en quatre langues, dans /modeles/.
Relancer après modification : python3 scripts/build_templates.py"""
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'modeles')
FONT_DIR = '/usr/share/fonts/truetype/dejavu'
pdfmetrics.registerFont(TTFont('S', os.path.join(FONT_DIR, 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('SB', os.path.join(FONT_DIR, 'DejaVuSans-Bold.ttf')))
GREEN = (0, 0.66, 0.4)

T = {
  'fr': {'order': 'Bon de commande', 'supplier': 'Fournisseur', 'client': 'Restaurant', 'date': 'Date de la commande', 'delivery': 'Livraison souhaitée le', 'slot': 'Créneau',
         'cols': ['Réf.', 'Article', 'Unité', 'Quantité', 'Prix HT', 'Total HT'], 'notes': 'Remarques', 'sign': 'Commandé par',
         'temps': 'Registre des températures', 'month': 'Mois', 'place': 'Établissement', 'day': 'Jour', 'fridge': 'Frigo', 'freezer': 'Congélateur', 'am': 'Matin', 'pm': 'Soir',
         'init': 'Initiales', 'action': 'Action si écart', 'limits': 'Repères : frigo de 0 à 5 °C, congélateur -18 °C ou moins. En cas d’écart, notez la mesure prise.',
         'foot': 'Modèle gratuit offert par SoOrder. Commandez sur soorder.ch'},
  'de': {'order': 'Bestellschein', 'supplier': 'Lieferant', 'client': 'Restaurant', 'date': 'Bestelldatum', 'delivery': 'Gewünschte Lieferung am', 'slot': 'Zeitfenster',
         'cols': ['Ref.', 'Artikel', 'Einheit', 'Menge', 'Preis exkl.', 'Total exkl.'], 'notes': 'Bemerkungen', 'sign': 'Bestellt von',
         'temps': 'Temperaturregister', 'month': 'Monat', 'place': 'Betrieb', 'day': 'Tag', 'fridge': 'Kühlschrank', 'freezer': 'Tiefkühler', 'am': 'Morgen', 'pm': 'Abend',
         'init': 'Kürzel', 'action': 'Massnahme bei Abweichung', 'limits': 'Richtwerte: Kühlschrank 0 bis 5 °C, Tiefkühler -18 °C oder kälter. Bei Abweichung die Massnahme notieren.',
         'foot': 'Kostenlose Vorlage von SoOrder. Bestellen auf soorder.ch'},
  'it': {'order': 'Buono d’ordine', 'supplier': 'Fornitore', 'client': 'Ristorante', 'date': 'Data dell’ordine', 'delivery': 'Consegna desiderata il', 'slot': 'Fascia',
         'cols': ['Rif.', 'Articolo', 'Unità', 'Quantità', 'Prezzo IVA escl.', 'Totale IVA escl.'], 'notes': 'Osservazioni', 'sign': 'Ordinato da',
         'temps': 'Registro delle temperature', 'month': 'Mese', 'place': 'Locale', 'day': 'Giorno', 'fridge': 'Frigo', 'freezer': 'Congelatore', 'am': 'Mattina', 'pm': 'Sera',
         'init': 'Iniziali', 'action': 'Azione se fuori valore', 'limits': 'Riferimenti: frigo da 0 a 5 °C, congelatore -18 °C o meno. In caso di scostamento, annotate l’azione.',
         'foot': 'Modello gratuito offerto da SoOrder. Ordinate su soorder.ch'},
  'en': {'order': 'Order form', 'supplier': 'Supplier', 'client': 'Restaurant', 'date': 'Order date', 'delivery': 'Requested delivery on', 'slot': 'Slot',
         'cols': ['Ref.', 'Item', 'Unit', 'Quantity', 'Price excl.', 'Total excl.'], 'notes': 'Notes', 'sign': 'Ordered by',
         'temps': 'Temperature log', 'month': 'Month', 'place': 'Venue', 'day': 'Day', 'fridge': 'Fridge', 'freezer': 'Freezer', 'am': 'Morning', 'pm': 'Evening',
         'init': 'Initials', 'action': 'Action if out of range', 'limits': 'Guide: fridge 0 to 5 °C, freezer -18 °C or colder. If out of range, write down the action taken.',
         'foot': 'Free template from SoOrder. Order on soorder.ch'},
}

def footer(c, w, t):
  c.setFillColorRGB(*GREEN); c.setFont('SB', 9); c.drawCentredString(w / 2, 22, t['foot']); c.setFillColorRGB(0, 0, 0)

def field(c, x, y, w, label):
  c.setFont('S', 8.5); c.setFillColorRGB(0.35, 0.38, 0.37); c.drawString(x, y + 4, label); c.setFillColorRGB(0, 0, 0)
  c.line(x, y - 12, x + w, y - 12)

def order_form(lang):
  t = T[lang]; w, h = A4; c = canvas.Canvas(os.path.join(OUT, f'bon-de-commande-{lang}.pdf'), pagesize=A4)
  c.setTitle(t['order']); c.setAuthor('SoOrder')
  c.setFont('SB', 20); c.drawString(40, h - 60, t['order'])
  y = h - 100
  for (x, wid, lab) in [(40, 250, t['supplier']), (310, 245, t['client'])]: field(c, x, y, wid, lab)
  y -= 40
  for (x, wid, lab) in [(40, 160, t['date']), (220, 190, t['delivery']), (430, 125, t['slot'])]: field(c, x, y, wid, lab)
  y -= 40
  cols = [40, 95, 305, 370, 430, 495, 555]
  c.setFillColorRGB(0.95, 0.97, 0.96); c.rect(40, y - 18, 515, 20, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
  c.setFont('SB', 8.5)
  for i, lab in enumerate(t['cols']): c.drawString(cols[i] + 4, y - 12, lab)
  c.setLineWidth(0.5); c.setStrokeColorRGB(0.8, 0.82, 0.81)
  rows = 24; rh = 19
  for r in range(rows + 1): c.line(40, y - 18 - r * rh, 555, y - 18 - r * rh)
  for x in cols: c.line(x, y + 2, x, y - 18 - rows * rh)
  c.line(40, y + 2, 555, y + 2)
  y = y - 18 - rows * rh - 26
  c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.8)
  field(c, 40, y, 515, t['notes']); field(c, 40, y - 28, 515, '')
  field(c, 40, y - 64, 250, t['sign'])
  footer(c, w, t); c.showPage(); c.save()

def temp_log(lang):
  t = T[lang]; w, h = landscape(A4); c = canvas.Canvas(os.path.join(OUT, f'registre-temperatures-{lang}.pdf'), pagesize=(w, h))
  c.setTitle(t['temps']); c.setAuthor('SoOrder')
  c.setFont('SB', 18); c.drawString(30, h - 45, t['temps'])
  field(c, 330, h - 50, 180, t['month']); field(c, 530, h - 50, 280, t['place'])
  heads = [t['day'], f"{t['fridge']} 1", f"{t['fridge']} 2", t['freezer'], t['init'], t['action']]
  # Jour | 3 appareils x (matin, soir) | initiales | action
  x0 = 30; widths = [34] + [52] * 6 + [58, 438 - 52 * 6 + 312 - 58 - 254 + 0]
  widths[-1] = (w - 30) - x0 - sum(widths[:-1])
  xs = [x0]
  for wd in widths: xs.append(xs[-1] + wd)
  top = h - 78
  c.setFillColorRGB(0.95, 0.97, 0.96); c.rect(x0, top - 30, xs[-1] - x0, 30, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
  c.setFont('SB', 8)
  c.drawString(xs[0] + 4, top - 19, heads[0])
  for k in range(3):
    c.drawCentredString((xs[1 + 2 * k] + xs[3 + 2 * k]) / 2, top - 11, heads[1 + k])
    c.setFont('S', 7.5); c.drawCentredString((xs[1 + 2 * k] + xs[2 + 2 * k]) / 2, top - 25, t['am']); c.drawCentredString((xs[2 + 2 * k] + xs[3 + 2 * k]) / 2, top - 25, t['pm']); c.setFont('SB', 8)
  c.drawString(xs[7] + 4, top - 19, heads[4]); c.drawString(xs[8] + 4, top - 19, heads[5])
  rh = 14.2; rows = 31
  c.setLineWidth(0.5); c.setStrokeColorRGB(0.8, 0.82, 0.81)
  c.setFont('S', 8)
  for r in range(rows):
    yy = top - 30 - (r + 1) * rh
    c.drawString(xs[0] + 8, yy + 4, str(r + 1))
  for r in range(rows + 1): c.line(x0, top - 30 - r * rh, xs[-1], top - 30 - r * rh)
  c.line(x0, top, xs[-1], top)
  for i, x in enumerate(xs):
    c.line(x, top if i in (0, 1, 3, 5, 7, 8, 9) else top - 15, x, top - 30 - rows * rh)
  c.line(xs[1], top - 15, xs[7], top - 15)
  c.setFont('S', 8); c.setFillColorRGB(0.35, 0.38, 0.37); c.drawString(x0, top - 30 - rows * rh - 14, t['limits']); c.setFillColorRGB(0, 0, 0)
  footer(c, w, t); c.showPage(); c.save()

# --- Ajouts décembre 2026 : liste de prix et bon de commande Excel, contrôle à la réception (PDF) ---
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

T2 = {
  'fr': {'pl': 'Liste de prix', 'pl_cols': ['reference', 'code-barres', 'nom', 'categorie', 'unite', 'conditionnement', 'prix', 'tva', 'stock', 'origine', 'description'],
         'pl_ex': [['LG-1001', '7610000000017', 'Tomate grappe', 'Légumes', 'kg', 'Cagette 6 kg', 4.2, 2.6, 120, 'Suisse', ''], ['BO-2001', '', 'Eau minérale 50 cl', 'Boissons', 'carton', '24 bouteilles', 9.6, 2.6, 40, 'Suisse', 'Consigne en sus']],
         'pl_note': 'Prix hors TVA. TVA : 2.6 pour l’alimentation et les boissons sans alcool, 8.1 pour l’alcool et le non alimentaire. Importez ce fichier dans SoOrder, Catalogue, Importer Excel / CSV.',
         'ob': 'Bon de commande', 'ob_head': ['Fournisseur', 'Restaurant', 'Date de la commande', 'Livraison souhaitée le'],
         'ob_cols': ['Réf.', 'Article', 'Unité', 'Quantité', 'Prix HT', 'TVA %', 'Total HT'], 'ob_tot': ['Total HT', 'TVA', 'Total TTC'],
         'rc': 'Contrôle à la réception', 'rc_head': ['Fournisseur', 'Date et heure', 'Bon de livraison n°', 'Reçu par'],
         'rc_checks': ['Véhicule propre et réfrigéré pour les produits frais', 'Emballages intacts, sans trace d’humidité ni de choc', 'Étiquettes lisibles : dénomination, lot, date limite', 'Quantités conformes au bon de livraison', 'Pas de produit à date limite trop courte'],
         'rc_yes': 'Oui', 'rc_no': 'Non', 'rc_temp': 'Températures relevées', 'rc_tcols': ['Article', 'Relevé °C', 'Repère', 'Conforme'],
         'rc_ref': ['Frais 0 à 5 °C', 'Viande hachée 0 à 2 °C', 'Poisson frais 0 à 2 °C', 'Surgelé -18 °C ou moins'],
         'rc_ref_title': 'Repères (selon vos procédures)', 'rc_ref_cell': 'voir repères',
         'rc_refused': 'Articles refusés ou manquants', 'rc_rcols': ['Article', 'Quantité', 'Motif'], 'rc_sign': ['Signature du livreur', 'Signature du restaurant']},
  'de': {'pl': 'Preisliste', 'pl_cols': ['referenz', 'barcode', 'artikel', 'kategorie', 'einheit', 'gebinde', 'preis', 'mwst', 'bestand', 'herkunft', 'beschreibung'],
         'pl_ex': [['LG-1001', '7610000000017', 'Rispentomate', 'Gemüse', 'kg', 'Harass 6 kg', 4.2, 2.6, 120, 'Schweiz', ''], ['BO-2001', '', 'Mineralwasser 50 cl', 'Getränke', 'Karton', '24 Flaschen', 9.6, 2.6, 40, 'Schweiz', 'Depot zusätzlich']],
         'pl_note': 'Preise exkl. MWST. MWST: 2.6 für Lebensmittel und alkoholfreie Getränke, 8.1 für Alkohol und Non-Food. Importieren Sie diese Datei in SoOrder, Katalog, Excel / CSV importieren.',
         'ob': 'Bestellschein', 'ob_head': ['Lieferant', 'Restaurant', 'Bestelldatum', 'Gewünschte Lieferung am'],
         'ob_cols': ['Ref.', 'Artikel', 'Einheit', 'Menge', 'Preis exkl.', 'MWST %', 'Total exkl.'], 'ob_tot': ['Total exkl. MWST', 'MWST', 'Total inkl. MWST'],
         'rc': 'Kontrolle beim Wareneingang', 'rc_head': ['Lieferant', 'Datum und Uhrzeit', 'Lieferschein Nr.', 'Empfangen von'],
         'rc_checks': ['Fahrzeug sauber und gekühlt für Frischprodukte', 'Verpackung intakt, ohne Feuchtigkeit oder Stossspuren', 'Etiketten lesbar: Bezeichnung, Charge, Verfallsdatum', 'Mengen gemäss Lieferschein', 'Kein Produkt mit zu kurzem Verfallsdatum'],
         'rc_yes': 'Ja', 'rc_no': 'Nein', 'rc_temp': 'Gemessene Temperaturen', 'rc_tcols': ['Artikel', 'Messung °C', 'Richtwert', 'In Ordnung'],
         'rc_ref': ['Frischware 0 bis 5 °C', 'Hackfleisch 0 bis 2 °C', 'Frischer Fisch 0 bis 2 °C', 'Tiefkühlware -18 °C oder kälter'],
         'rc_ref_title': 'Richtwerte (gemäss Ihren Abläufen)', 'rc_ref_cell': 'siehe Richtwerte',
         'rc_refused': 'Abgelehnte oder fehlende Artikel', 'rc_rcols': ['Artikel', 'Menge', 'Grund'], 'rc_sign': ['Unterschrift Fahrer', 'Unterschrift Restaurant']},
  'it': {'pl': 'Listino prezzi', 'pl_cols': ['riferimento', 'codice a barre', 'articolo', 'categoria', 'unita', 'confezione', 'prezzo', 'iva', 'scorta', 'origine', 'descrizione'],
         'pl_ex': [['LG-1001', '7610000000017', 'Pomodoro a grappolo', 'Verdura', 'kg', 'Cassetta 6 kg', 4.2, 2.6, 120, 'Svizzera', ''], ['BO-2001', '', 'Acqua minerale 50 cl', 'Bevande', 'cartone', '24 bottiglie', 9.6, 2.6, 40, 'Svizzera', 'Deposito in più']],
         'pl_note': 'Prezzi IVA esclusa. IVA: 2.6 per alimenti e bevande analcoliche, 8.1 per alcolici e non alimentari. Importate questo file in SoOrder, Catalogo, Importa Excel / CSV.',
         'ob': 'Buono d’ordine', 'ob_head': ['Fornitore', 'Ristorante', 'Data dell’ordine', 'Consegna desiderata il'],
         'ob_cols': ['Rif.', 'Articolo', 'Unità', 'Quantità', 'Prezzo IVA escl.', 'IVA %', 'Totale IVA escl.'], 'ob_tot': ['Totale IVA esclusa', 'IVA', 'Totale IVA inclusa'],
         'rc': 'Controllo al ricevimento', 'rc_head': ['Fornitore', 'Data e ora', 'Bolla di consegna n.', 'Ricevuto da'],
         'rc_checks': ['Veicolo pulito e refrigerato per i prodotti freschi', 'Imballaggi intatti, senza tracce di umidità o urti', 'Etichette leggibili: denominazione, lotto, data di scadenza', 'Quantità conformi alla bolla di consegna', 'Nessun prodotto con scadenza troppo vicina'],
         'rc_yes': 'Sì', 'rc_no': 'No', 'rc_temp': 'Temperature rilevate', 'rc_tcols': ['Articolo', 'Rilevazione °C', 'Riferimento', 'Conforme'],
         'rc_ref': ['Freschi da 0 a 5 °C', 'Carne macinata da 0 a 2 °C', 'Pesce fresco da 0 a 2 °C', 'Surgelati -18 °C o meno'],
         'rc_ref_title': 'Riferimenti (secondo le vostre procedure)', 'rc_ref_cell': 'vedi riferimenti',
         'rc_refused': 'Articoli rifiutati o mancanti', 'rc_rcols': ['Articolo', 'Quantità', 'Motivo'], 'rc_sign': ['Firma dell’autista', 'Firma del ristorante']},
  'en': {'pl': 'Price list', 'pl_cols': ['reference', 'barcode', 'name', 'category', 'unit', 'pack', 'price', 'vat', 'stock', 'origin', 'description'],
         'pl_ex': [['LG-1001', '7610000000017', 'Vine tomatoes', 'Vegetables', 'kg', 'Crate 6 kg', 4.2, 2.6, 120, 'Switzerland', ''], ['BO-2001', '', 'Mineral water 50 cl', 'Drinks', 'carton', '24 bottles', 9.6, 2.6, 40, 'Switzerland', 'Deposit extra']],
         'pl_note': 'Prices excl. VAT. VAT: 2.6 for food and soft drinks, 8.1 for alcohol and non-food. Import this file in SoOrder, Catalogue, Import Excel / CSV.',
         'ob': 'Order form', 'ob_head': ['Supplier', 'Restaurant', 'Order date', 'Requested delivery on'],
         'ob_cols': ['Ref.', 'Item', 'Unit', 'Quantity', 'Price excl.', 'VAT %', 'Total excl.'], 'ob_tot': ['Total excl. VAT', 'VAT', 'Total incl. VAT'],
         'rc': 'Goods receiving check', 'rc_head': ['Supplier', 'Date and time', 'Delivery note no.', 'Received by'],
         'rc_checks': ['Vehicle clean and chilled for fresh products', 'Packaging intact, no sign of damp or impact', 'Labels legible: name, batch, use-by date', 'Quantities match the delivery note', 'No product with too short a use-by date'],
         'rc_yes': 'Yes', 'rc_no': 'No', 'rc_temp': 'Temperatures taken', 'rc_tcols': ['Item', 'Reading °C', 'Guide', 'OK'],
         'rc_ref': ['Fresh 0 to 5 °C', 'Minced meat 0 to 2 °C', 'Fresh fish 0 to 2 °C', 'Frozen -18 °C or colder'],
         'rc_ref_title': 'Guide values (per your procedures)', 'rc_ref_cell': 'see guide',
         'rc_refused': 'Refused or missing items', 'rc_rcols': ['Item', 'Quantity', 'Reason'], 'rc_sign': ['Driver signature', 'Restaurant signature']},
}
BOLD = Font(bold=True); HEAD = PatternFill('solid', fgColor='EAF7F0'); GREEN_F = Font(bold=True, color='00A866')

def price_list(lang):
  t = T2[lang]; wb = Workbook(); ws = wb.active; ws.title = t['pl'][:31]
  ws.append(t['pl_cols'])
  for c in ws[1]: c.font = BOLD; c.fill = HEAD
  for r in t['pl_ex']: ws.append(r)
  for col, wd in zip('ABCDEFGHIJK', [12, 16, 30, 16, 10, 18, 10, 8, 10, 14, 30]): ws.column_dimensions[col].width = wd
  ws['B2'].number_format = '@'
  ws.freeze_panes = 'A2'
  info = wb.create_sheet('SoOrder')
  info['A1'] = t['pl_note']; info['A1'].alignment = Alignment(wrap_text=True, vertical='top'); info.column_dimensions['A'].width = 100; info.row_dimensions[1].height = 60
  info['A3'] = T[lang]['foot']; info['A3'].font = GREEN_F
  wb.properties.creator = 'SoOrder'; wb.properties.title = t['pl']
  wb.save(os.path.join(OUT, f'liste-de-prix-{lang}.xlsx'))

def order_xlsx(lang):
  t = T2[lang]; wb = Workbook(); ws = wb.active; ws.title = t['ob'][:31]
  ws['A1'] = t['ob']; ws['A1'].font = Font(bold=True, size=16)
  for i, lab in enumerate(t['ob_head']):
    ws.cell(row=3 + i, column=1, value=lab).font = BOLD
    ws.merge_cells(start_row=3 + i, start_column=2, end_row=3 + i, end_column=4)
  hr = 8
  for j, lab in enumerate(t['ob_cols']):
    c = ws.cell(row=hr, column=j + 1, value=lab); c.font = BOLD; c.fill = HEAD
  first, last = hr + 1, hr + 30
  dv = DataValidation(type='list', formula1='"2.6,8.1,0"', allow_blank=True); ws.add_data_validation(dv)
  for r in range(first, last + 1):
    ws.cell(row=r, column=6, value=2.6); dv.add(ws.cell(row=r, column=6))
    ws.cell(row=r, column=7, value=f'=IF(OR(D{r}="",E{r}=""),"",ROUND(D{r}*E{r},2))').number_format = '0.00'
    ws.cell(row=r, column=5).number_format = '0.00'
  tr0 = last + 2
  ws.cell(row=tr0, column=6, value=t['ob_tot'][0]).font = BOLD
  ws.cell(row=tr0, column=7, value=f'=SUM(G{first}:G{last})').number_format = '0.00'
  ws.cell(row=tr0 + 1, column=6, value=t['ob_tot'][1]).font = BOLD
  ws.cell(row=tr0 + 1, column=7, value=f'=ROUND(SUMPRODUCT(D{first}:D{last},E{first}:E{last},F{first}:F{last})/100*20,0)/20').number_format = '0.00'
  ws.cell(row=tr0 + 2, column=6, value=t['ob_tot'][2]).font = BOLD
  ws.cell(row=tr0 + 2, column=7, value=f'=G{tr0}+G{tr0 + 1}').number_format = '0.00'
  ws.cell(row=tr0 + 4, column=1, value=T[lang]['foot']).font = GREEN_F
  for col, wd in zip('ABCDEFG', [10, 34, 10, 10, 12, 8, 14]): ws.column_dimensions[col].width = wd
  wb.properties.creator = 'SoOrder'; wb.properties.title = t['ob']
  wb.save(os.path.join(OUT, f'bon-de-commande-excel-{lang}.xlsx'))

def receiving(lang):
  t = T2[lang]; w, h = A4; c = canvas.Canvas(os.path.join(OUT, f'controle-reception-{lang}.pdf'), pagesize=A4)
  c.setTitle(t['rc']); c.setAuthor('SoOrder')
  c.setFont('SB', 20); c.drawString(40, h - 60, t['rc'])
  y = h - 100
  for (x, wid, lab) in [(40, 250, t['rc_head'][0]), (310, 245, t['rc_head'][1])]: field(c, x, y, wid, lab)
  y -= 40
  for (x, wid, lab) in [(40, 250, t['rc_head'][2]), (310, 245, t['rc_head'][3])]: field(c, x, y, wid, lab)
  y -= 34
  c.setStrokeColorRGB(0.8, 0.82, 0.81); c.setLineWidth(0.5)
  for line in t['rc_checks']:
    c.setFont('S', 10); c.drawString(40, y, line)
    for k, lab in enumerate((t['rc_yes'], t['rc_no'])):
      bx = 455 + k * 52; c.rect(bx, y - 2, 10, 10); c.setFont('S', 9); c.drawString(bx + 14, y, lab)
    y -= 22
  y -= 10
  def table(title, cols, widths, rows, y):
    c.setFont('SB', 12); c.drawString(40, y, title); y -= 10
    xs = [40]
    for wd in widths: xs.append(xs[-1] + wd)
    c.setFillColorRGB(0.95, 0.97, 0.96); c.rect(40, y - 18, xs[-1] - 40, 18, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
    c.setFont('SB', 8.5)
    for i, lab in enumerate(cols): c.drawString(xs[i] + 4, y - 12, lab)
    rh = 19
    for r in range(rows + 1): c.line(40, y - 18 - r * rh, xs[-1], y - 18 - r * rh)
    c.line(40, y, xs[-1], y)
    for x in xs: c.line(x, y, x, y - 18 - rows * rh)
    return y - 18 - rows * rh - 24
  y = table(t['rc_temp'], t['rc_tcols'], [235, 80, 130, 70], 6, y)
  c.setFont('S', 8); c.setFillColorRGB(0.35, 0.38, 0.37)
  c.drawString(40, y + 10, t['rc_ref_title'] + ' : ' + ', '.join(t['rc_ref']) + '.'); c.setFillColorRGB(0, 0, 0)
  y -= 6
  y = table(t['rc_refused'], t['rc_rcols'], [255, 80, 180], 5, y)
  c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.8)
  field(c, 40, y, 250, t['rc_sign'][0]); field(c, 310, y, 245, t['rc_sign'][1])
  footer(c, w, t | {'foot': T[lang]['foot']}); c.showPage(); c.save()

# --- Brochure pour les fournisseurs (4 pages, quatre langues), textes dans pages_content6.py et les pages du site ---
def brochure(lang):
  import sys, tempfile
  sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
  from pages_content6 import BROCH
  from pages_content5 import GUIDE
  from pages_content4 import INTEG
  from pages_content import SECURITY
  from PIL import Image as PImage
  from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
  from reportlab.lib.styles import ParagraphStyle
  from reportlab.lib import colors
  from reportlab.lib.units import mm
  b = BROCH[lang]
  INK, MUTED, GRN, DGRN = colors.HexColor('#0f1a14'), colors.HexColor('#5f6661'), colors.HexColor('#00d782'), colors.HexColor('#0a6b43')
  st = {
    'h1': ParagraphStyle('h1', fontName='SB', fontSize=30, leading=35, textColor=INK, spaceAfter=10),
    'sub': ParagraphStyle('sub', fontName='S', fontSize=14, leading=20, textColor=MUTED, spaceAfter=18),
    'h2': ParagraphStyle('h2', fontName='SB', fontSize=17, leading=22, textColor=INK, spaceBefore=12, spaceAfter=8),
    'h3': ParagraphStyle('h3', fontName='SB', fontSize=11.5, leading=15, textColor=DGRN, spaceAfter=2),
    'p': ParagraphStyle('p', fontName='S', fontSize=10.5, leading=15, textColor=INK, spaceAfter=7),
    'li': ParagraphStyle('li', fontName='S', fontSize=10.5, leading=15, textColor=INK, leftIndent=12, bulletIndent=0, spaceAfter=4),
  }
  esc = lambda x: x.replace('&', '&amp;').replace('<', '&lt;')
  tmp = tempfile.mkdtemp()
  def shot(name, w):
    src = os.path.join(ROOT, 'assets', 'ecrans', name + '.webp'); dst = os.path.join(tmp, name + '.jpg')
    im = PImage.open(src).convert('RGB'); im.save(dst, 'JPEG', quality=82, optimize=True)
    r = im.size[1] / im.size[0]
    return Image(dst, width=w, height=w * r)
  story = []
  story.append(Image(os.path.join(ROOT, 'scripts', 'data', 'logo-noir.png'), width=55 * mm, height=55 * mm * 160 / 1110, hAlign='LEFT'))
  story.append(Spacer(1, 26 * mm))
  story.append(Paragraph(esc(b['h1']), st['h1']))
  story.append(Paragraph(esc(b['sub']), st['sub']))
  story.append(Paragraph(esc(b['pains_h']), st['h2']))
  for x in b['pains']: story.append(Paragraph(esc(x), st['li'], bulletText='–'))
  story.append(Paragraph(esc(b['what_h']), st['h2']))
  cells = [[Paragraph(f'<font name="SB" color="#0a6b43">{esc(h)}</font><br/>{esc(t)}', st['p']) for h, t in b['what'][i:i + 2]] for i in (0, 2)]
  tbl = Table(cells, colWidths=[85 * mm, 85 * mm]); tbl.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 10), ('BOTTOMPADDING', (0, 0), (-1, -1), 8)]))
  story.append(tbl)
  story.append(Paragraph(esc(b['lang']), st['p']))
  story.append(PageBreak())
  story.append(Table([[shot(f'pro-commandes_{lang}', 112 * mm), shot(f'app-catalogue_{lang}', 50 * mm)]], colWidths=[118 * mm, 54 * mm], style=[('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
  story.append(Paragraph(esc(b['start_h']), st['h2']))
  for i, (h, m, t) in enumerate(GUIDE[lang]['steps']):
    story.append(KeepTogether([Paragraph(f'{i + 1}. {esc(h)} <font name="S" size="9" color="#0a6b43">({m} {GUIDE[lang]["min"]})</font>', st['h3']), Paragraph(esc(t), st['p'])]))
  story.append(PageBreak())
  story.append(Paragraph(esc(b['integ_h']), st['h2']))
  for h, t in INTEG[lang]['items'][:6]: story.append(KeepTogether([Paragraph(esc(h), st['h3']), Paragraph(esc(t), st['p'])]))
  story.append(Paragraph(esc(b['sec_h']), st['h2']))
  for h, ts in SECURITY[lang]['sections'][:5]: story.append(KeepTogether([Paragraph(esc(h), st['h3']), Paragraph(esc(' '.join(ts)), st['p'])]))
  story.append(Spacer(1, 6 * mm))
  box = Table([[Paragraph(f'<font name="SB" size="14">{esc(b["cta_h"])}</font><br/><br/>{esc(b["cta"])}', ParagraphStyle('c', parent=st['p'], textColor=colors.white, fontSize=11, leading=16))]], colWidths=[170 * mm])
  box.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), INK), ('LEFTPADDING', (0, 0), (-1, -1), 14), ('RIGHTPADDING', (0, 0), (-1, -1), 14), ('TOPPADDING', (0, 0), (-1, -1), 12), ('BOTTOMPADDING', (0, 0), (-1, -1), 14)]))
  story.append(KeepTogether([box]))
  def deco(c, d):
    c.saveState(); c.setFillColor(GRN); c.rect(0, A4[1] - 6, A4[0], 6, stroke=0, fill=1)
    c.setFont('S', 8.5); c.setFillColor(MUTED); c.drawString(20 * mm, 12 * mm, b['foot']); c.drawRightString(A4[0] - 20 * mm, 12 * mm, str(d.page)); c.restoreState()
  doc = SimpleDocTemplate(os.path.join(OUT, f'brochure-soorder-{lang}.pdf'), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=22 * mm,
                          title=b['file'], author='SoOrder')
  doc.build(story, onFirstPage=deco, onLaterPages=deco)

if __name__ == '__main__':
  os.makedirs(OUT, exist_ok=True)
  for l in T: order_form(l); temp_log(l); price_list(l); order_xlsx(l); receiving(l); brochure(l)
  print('ok', len(os.listdir(OUT)), 'fichiers')
