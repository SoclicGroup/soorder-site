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

if __name__ == '__main__':
  os.makedirs(OUT, exist_ok=True)
  for l in T: order_form(l); temp_log(l)
  print('ok', len(os.listdir(OUT)), 'fichiers')
