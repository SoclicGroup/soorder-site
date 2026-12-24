#!/usr/bin/env python3
"""Pages de vente : accueil, restaurateurs, fournisseurs (23.12.2026).
Écrit les blocs entre <!-- v:nom --> et <!-- /v:nom --> dans les versions fr, de, it et en ; le portugais et l'espagnol suivent la version
française (build_ptes.py), leurs lignes sont ajoutées à i18n_ptes.txt. Textes : vente_textes.py. Style : assets/vente.css, gestes : assets/vente.js.
Écrans : assets/vente/<écran>_<langue>.webp, pris dans l'espace Pro avec des données de démonstration.
À lancer AVANT la chaîne de construction :  python3 scripts/build_vente.py && python3 scripts/build_seo.py && …"""
import html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vente_textes import T
L4 = ('fr', 'de', 'it', 'en')
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)
esc = lambda s: html.escape(s, quote=False)
USED = set()
fine = lambda s: re.sub(r' ([?!:;»])', '\u00a0\\1', s).replace('« ', '«\u00a0')  # espace insécable à la française

ICON = {
  'bell': '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/><path d="M3.3 15.3A1 1 0 0 0 4 17h16a1 1 0 0 0 .7-1.7C19.4 13.9 18 12.5 18 8A6 6 0 0 0 6 8c0 4.5-1.4 5.9-2.7 7.3"/></svg>',
  'ok': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#00a866" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
}
SIGN = 'https://pro.soorder.ch/#/inscription'
# QR code de https://soorder.ch, dessiné une fois pour toutes
QR = '<svg viewBox="0 0 25 25" width="84" height="84" aria-hidden="true"><path stroke="#000" d="M0 0.5h7m1 0h2m1 0h1m1 0h3m2 0h7m-25 1h1m5 0h1m1 0h1m1 0h2m1 0h1m1 0h2m1 0h1m5 0h1m-25 1h1m1 0h3m1 0h1m1 0h1m2 0h2m1 0h3m1 0h1m1 0h3m1 0h1m-25 1h1m1 0h3m1 0h1m1 0h2m1 0h1m1 0h1m1 0h1m2 0h1m1 0h3m1 0h1m-25 1h1m1 0h3m1 0h1m1 0h3m1 0h1m1 0h2m2 0h1m1 0h3m1 0h1m-25 1h1m5 0h1m3 0h2m1 0h1m1 0h1m2 0h1m5 0h1m-25 1h7m1 0h1m1 0h1m1 0h1m1 0h1m1 0h1m1 0h7m-17 1h1m1 0h4m2 0h1m-16 1h2m1 0h1m1 0h2m1 0h1m4 0h3m1 0h1m1 0h5m-24 1h2m1 0h1m2 0h1m1 0h2m1 0h1m4 0h2m5 0h1m-23 1h1m2 0h2m1 0h2m2 0h2m2 0h2m1 0h1m2 0h3m-25 1h2m2 0h1m2 0h2m1 0h3m5 0h2m3 0h1m-23 1h4m1 0h1m1 0h2m2 0h1m4 0h3m1 0h1m1 0h2m-24 1h4m2 0h1m1 0h1m2 0h2m2 0h3m2 0h1m2 0h1m-25 1h1m1 0h1m3 0h3m1 0h5m2 0h1m1 0h1m2 0h3m-24 1h3m4 0h1m2 0h2m2 0h2m1 0h1m1 0h1m2 0h1m-24 1h1m1 0h1m2 0h6m1 0h1m3 0h6m-14 1h9m3 0h2m1 0h2m-25 1h7m1 0h2m2 0h1m1 0h3m1 0h1m1 0h2m1 0h2m-25 1h1m5 0h1m2 0h3m1 0h2m1 0h1m3 0h2m1 0h2m-25 1h1m1 0h3m1 0h1m1 0h3m1 0h2m2 0h6m2 0h1m-25 1h1m1 0h3m1 0h1m2 0h2m4 0h1m3 0h4m-23 1h1m1 0h3m1 0h1m1 0h1m1 0h1m1 0h1m1 0h4m2 0h1m3 0h1m-25 1h1m5 0h1m1 0h1m2 0h1m1 0h5m2 0h2m1 0h1m-24 1h7m4 0h3m1 0h2m2 0h1m3 0h2"/></svg>'
CHECK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

SAC = '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4zM3 6h18M16 10a4 4 0 0 1-8 0"/></svg>'
OK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
# L'e-mail reçu par un fournisseur qui n'est pas sur SoOrder : mêmes phrases que la fonction ext-order-send (aussi dans vente.js, pour changer de langue)
MAIL = {'fr': ('Commande de Café Ondeline', 'Bonjour,', 'Café Ondeline vous passe la commande suivante.', 'Quantité', 'Article', 'Confirmer la réception'),
        'de': ('Bestellung von Café Ondeline', 'Guten Tag,', 'Café Ondeline gibt Ihnen folgende Bestellung auf.', 'Menge', 'Artikel', 'Empfang bestätigen'),
        'it': ('Ordine di Café Ondeline', 'Buongiorno,', 'Café Ondeline vi trasmette il seguente ordine.', 'Quantità', 'Articolo', 'Confermare la ricezione'),
        'en': ('Order from Café Ondeline', 'Hello,', 'Café Ondeline is placing the following order with you.', 'Quantity', 'Item', 'Confirm receipt')}
TARIFS = json.load(open(os.path.join(ROOT, 'scripts', 'vente_tarifs.json'), encoding='utf-8'))

class Page:
  def __init__(self, l): self.l, self.i, self.base = l, L4.index(l), '' if l == 'fr' else '/' + l
  def raw(self, k): USED.add(k); return fine(T[k][self.i]) if self.l == 'fr' else T[k][self.i]
  def t(self, k): return esc(self.raw(k))
  def a(self, k): return html.escape(self.raw(k), quote=True)
  def url(self, p): return (self.base + p) if p != '/' else (self.base + '/' if self.base else '/')
  def img(self, n, alt, cls=''):
    w, h = (640, 1313) if n[0] == 'r' or n == 'f4' else (1440, 960)
    return f'<img width="{w}" height="{h}" loading="lazy" decoding="async"{cls} src="/assets/vente/{n}_{self.l}.webp" alt="{self.a(alt) if alt else ""}">'

  def ctas(self, kind='', demo=True):
    q = f'?type={kind}' if kind else ''
    return (f'<div class="v-ctas"><a href="{SIGN}{q}" class="v-go">{self.t("essai")}</a>'
            + (f'<a href="{self.url("/demo")}" class="btn-line v-large">{self.t("demo")}</a>' if demo else '') + f'</div>\n<p class="v-small">{self.t("petit")}</p>')

  # --- Essai : commander en 3 clics chez plusieurs fournisseurs, un bon sort chez chacun ---
  def essai(self):
    it = [('a1', 'tomate', 4.2, 6, 'CHF 4.20 / kg', '6 kg', 'PV', 'Primeurs Valdor', '#1f6b45'), ('b2', 'steak', 42, 4, 'CHF 42.00 / kg', '4 kg', 'BF', 'Boucherie Ferlan', '#7a1f1f'),
          ('b3', 'saumon', 29, 3, 'CHF 29.00 / kg', '3 kg', 'PO', 'Poissonnerie Ondevaux', '#1d4e6b'), ('b4', 'baguette', 2.1, 12, None, None, 'BF', 'Boulangerie Fournelle', '#8a5a2b')]
    rows = ''.join(f'<li data-p="{p}" data-n="{n}"><span class="v-photo p-{im}"><img width="300" height="300" decoding="async" src="/assets/vente/etal/{im}-300.webp" alt=""></span>'
                   f'<b class="v-nom" id="vn{j}">{self.t(k)}</b><small>{f}</small><small class="v-px1">{esc(pr) if pr else self.t("pb4")}</small><span class="v-q" hidden>{esc(q) if q else self.t("q3")}</span>'
                   f'<button type="button" class="v-add" aria-labelledby="v-aj vn{j}">+</button></li>' for j, (k, im, p, n, pr, q, a, f, c) in enumerate(it))
    bons = ''.join(f'<li hidden><p class="v-qui"><i style="background:{c}">{a}</i>{f}</p><div class="v-fente"></div><div class="v-rouleau"><div class="v-feuille"><b class="v-l"></b><span>{self.t("recue")} <time>22:43</time></span></div></div></li>' for (k, im, p, n, pr, q, a, f, c) in it)
    return f'''<div class="v-stage">
<div class="hero-disc" aria-hidden="true"></div>
<img class="v-f v-f2" width="240" height="272" decoding="async" src="/assets/citron-240.webp" alt="" aria-hidden="true">
<div class="v-phone"><div class="v-scr"><span id="v-aj" hidden>{self.t("ajouter")}</span>
<div class="v-top"><span><b>Café Ondeline</b><small>{self.t("liv")}</small></span><i class="v-sac" aria-hidden="true">{SAC}<em hidden>0</em></i></div>
<ul class="v-items">{rows}</ul>
<div class="v-sum"><span>{self.t("total")}</span><b class="v-chf">CHF 0.00</b></div>
<button type="button" class="v-send" disabled>{self.t("envoyer")}</button><span class="v-un" hidden>{self.t("envoyer")}</span><span class="v-plus" hidden>{self.t("env_n")}</span><span class="v-fait1" hidden>{self.t("envoyee")}</span><span class="v-faitn" hidden>{self.t("env_ok")}</span>
</div></div>
<div class="v-print"><p class="v-print-t"><i>{ICON["bell"]}</i><span>{self.t("chez_n")}</span></p><ol class="v-bons" aria-live="polite">{bons}</ol></div>
<div class="v-clics"><div class="v-pts"><ol aria-hidden="true"><li>1</li><li>2</li><li>3</li></ol><button type="button" class="v-again" hidden>{self.t("encore")}</button></div><p class="v-hint">{self.t("avous")}</p><p class="v-ok" hidden><b>3</b> <span>{self.t("clics")}</span></p></div>
<img class="v-f v-f1" width="560" height="519" decoding="async" src="/assets/salade-340.webp" srcset="/assets/salade-340.webp 340w, /assets/salade.webp 560w" sizes="(max-width:760px) 112px, 270px" alt="" aria-hidden="true">
<span class="v-finger" aria-hidden="true"></span>
</div>'''

  def hero(self):
    return f'''<div class="hero-grid">
<div class="v-hero-txt">
<h1 id="contenu" tabindex="-1" class="h1 v-h1 rise" style="--d: .1s">{self.t("h1a")}<span class="light">{self.t("h1b")}</span><span class="light"><span class="mark">{self.t("h1c")}</span></span></h1>
<p class="lead rise" style="--d: .25s"><span>{self.t("lead_a")}</span> <span class="v-large">{self.t("lead_b")}</span></p>
<div class="v-act rise" style="--d: .4s"><div class="v-ctas"><a href="{SIGN}" class="v-go">{self.t("essai")}</a><a href="{self.url("/demo")}" class="btn-line v-large">{self.t("demo")}</a></div>
<p class="v-small"><span>{self.t("petit")}</span> <a href="{self.url("/fournisseurs")}">{self.t("vous_f")}</a></p></div>
</div>
{self.essai()}
</div>'''

  def facts(self):
    return '<section class="v-facts"><div class="wrap"><ul>' + ''.join(f'<li><b>{self.t(k)}</b><span>{self.t(k + "s")}</span></li>' for k in ('f1', 'f2', 'f3', 'f4')) + '</ul></div></section>'

  # --- Une nuit : la même commande, de la fin du service à la livraison ---
  def nuit(self):
    H = ('22:40', '22:43', '04:10', '06:20', '07:10')
    li = ''.join(f'<li{" class=on" if j == 0 else ""}><time>{h}</time><{"h2" if j == 0 else "h3"} class="h2">{self.t(f"n{j+1}a")}<br><span>{self.t(f"n{j+1}b")}</span></{"h2" if j == 0 else "h3"}><p>{self.t(f"n{j+1}p")}</p>'
                 + (f'<a href="{SIGN}" class="v-go">{self.t("essai")}</a>' if j == 4 else '') + '</li>' for j, h in enumerate(H))
    dos = ''.join(f'<div class="n-dos do{j}"><p><i style="background:{c}">{a}</i><b>{f}</b></p><p class="n-l"><b>{q}</b> {self.t(k)}</p><p class="n-etat">{self.t("st2")}</p></div>' for j, (a, f, c, q, k) in enumerate((('BF', 'Boucherie Ferlan', '#7a1f1f', '4 kg', 'b2'), ('PO', 'Poissonnerie Ondevaux', '#1d4e6b', '3 kg', 'b3'), ('BF', 'Boulangerie Fournelle', '#8a5a2b', '12', 'b4'))))
    lg = ''.join(f'<li><i>{CHECK}</i><b>{q}</b>{self.t(k)}</li>' for q, k in (('6 kg', 'a1'), ('5 kg', 'a2'), ('12', 'a3'), ('10 kg', 'a4')))
    st = ''.join(f'<span class="e{n}">{self.t(f"st{n}")}</span>' for n in (2, 3))
    return f'''<section class="v-nuit"><div class="v-nuit-c"><div class="v-soleil" aria-hidden="true"></div>
<div class="v-nuit-g"><p class="v-heure" aria-hidden="true"><i>2</i><i>2</i><s>:</s><i>4</i><i>0</i></p>
<ol class="v-etapes">{li}</ol>
<div class="v-scene" aria-hidden="true">
<div class="n-note"><b>{self.t("nt")}</b><ul>{"".join(f'<li><span>{self.t(f"nt{n}")}</span></li>' for n in range(1, 5))}</ul></div>
{dos}
<div class="n-bon"><p class="n-de"><i style="background:#1f6b45">PV</i><span><b>Primeurs Valdor</b><small>Café Ondeline</small></span></p><ul>{lg}</ul><p class="n-etat">{st}</p></div>
<div class="n-route"><i></i><span>{self.t("depot")}</span><span>Café Ondeline</span></div>
<div class="n-camion"><img class="n-caisse" width="1200" height="1070" loading="lazy" decoding="async" src="/assets/vente/caisse-1200.webp" srcset="/assets/vente/caisse-720.webp 720w, /assets/vente/caisse-1200.webp 1200w" sizes="(max-width:760px) 240px, 620px" alt="">
<div class="n-etiq"><b>Café Ondeline</b><span class="e4">{self.t("st4")}</span><span class="e5">{self.t("st5")}</span><svg viewBox="0 0 150 46" width="150" height="46" fill="none" stroke="#000" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path pathLength="100" d="M6 33c9-20 17-29 21-25 5 5-12 26-8 29 5 3 13-19 19-18 5 1-3 14 2 14 6 0 8-13 13-12 4 1-1 11 4 11 6 0 9-21 16-27 5-4 7 1 3 9-4 9-11 17-7 19 5 2 11-14 17-13 5 1-2 12 3 12 7 0 16-7 25-12 9-5 18-6 30-5"/></svg></div></div>
<div class="n-avis"><i>{ICON["bell"]}</i><span><strong>{self.t("av1")}</strong><small>{self.t("av2")}</small></span></div>
</div>
<ol class="v-frise" aria-hidden="true">{"".join(f"<li>{h}</li>" for h in H)}</ol>
</div></div></section>'''

  # --- Le marché : six rayons, un produit détouré par carte (même style que la caisse) ---
  # Chaque carte mène au guide de sa catégorie quand il existe dans la langue (scripts/guides/<langue>/).
  AUSSI = {'fr': (('boissons', 'boissons'), ('produits laitiers', 'produits-laitiers'), ('emballages', 'emballages')), 'de': (('Getränke', 'boissons'), ('Milchprodukte', 'produits-laitiers'), ('Verpackungen', 'emballages'))}
  def guide(self, n):
    import glob
    if not hasattr(self, '_g'): self._g = {m for f in glob.glob(os.path.join(ROOT, 'scripts', 'guides', self.l, '*.md')) for m in re.findall(r'^path: (.+)$', open(f, encoding='utf-8').read(), re.M)}
    p = 'fournisseurs-restaurants/' + n
    return ('' if self.l == 'fr' else '/' + self.l) + '/' + p if p in self._g else ''
  def etal(self):
    from PIL import Image
    li = ''
    for n, k, c, cat in (('salade', 'ra1', 'g', 'fruits-et-legumes'), ('citron', 'ra2', 'f', 'fruits-et-legumes'), ('steak', 'ra3', 'm', 'boucherie'), ('saumon', 'ra4', 'n', 'poissonnerie'), ('pain', 'ra5', 'g', 'boulangerie'), ('piments', 'ra6', 'm', 'epicerie')):
      w, h = Image.open(os.path.join(ROOT, 'assets', 'vente', f'rayon-{n}.webp')).size
      p = round(w * 0.62)  # copie pour téléphone : rayon-<nom>-<largeur>.webp ; « sizes » vise deux points par pixel, pas trois
      g = self.guide(cat); a, z = (f'<a href="{g}">', '</a>') if g else ('', '')
      li += (f'<li class="r-{n} fd-{c}">{a}<img width="{w}" height="{h}" loading="lazy" decoding="async" src="/assets/vente/rayon-{n}-{p}.webp" srcset="/assets/vente/rayon-{n}-{p}.webp {p}w, /assets/vente/rayon-{n}.webp {w}w" '
             f'sizes="(max-width:760px) {p // 3}px, {w // 2}px" alt=""><b>{self.t(k)}</b>{z}</li>')
    aussi = self.t("ra7")
    for mot, cat in self.AUSSI.get(self.l, ()):
      if self.guide(cat): aussi = aussi.replace(mot, f'<a href="{self.guide(cat)}">{mot}</a>', 1)
    return f'''<section class="v-etal"><div class="wrap"><div class="v-etal-h"><h2 class="h2">{self.t("mk1")}<br><span class="light">{self.t("mk2")}</span></h2><p>{self.t("mkp")}</p></div>
<ul class="v-rayons">{li}</ul><p class="v-aussi">{aussi}</p></div></section>'''

  # --- Le fournisseur sans SoOrder : l'e-mail réel (fonction ext-order-send), dans sa langue ---
  def courriel(self):
    l = self.l; M = MAIL[l]
    return f'''<section class="v-mail"><div class="wrap v-mail-g">
<div class="v-mail-t"><h2 class="h2">{self.t("x1")}<br><span class="light">{self.t("x2")}</span></h2><p>{self.t("xp")}</p>
<p class="v-mail-l" id="v-mail-l">{self.t("xl")}</p><div class="v-langs" role="group" aria-labelledby="v-mail-l">{"".join(f'<button type="button" lang="{x}" data-l="{x}" aria-pressed="{"true" if x == l else "false"}">{n}</button>' for x, n in (("fr", "Français"), ("de", "Deutsch"), ("it", "Italiano"), ("en", "English")))}</div></div>
<div class="v-mail-v"><div class="v-lettre" lang="{l}"><p class="v-lettre-h"><i>CO</i><span><b class="m-s">{M[0]}</b><small>Café Ondeline, commandes@soorder.ch</small></span></p>
<div class="v-lettre-c"><p class="m-h">{M[1]}</p><p class="m-i">{M[2]}</p><table><thead><tr><th scope="col" class="m-q">{M[3]}</th><th scope="col" class="m-a">{M[4]}</th></tr></thead><tbody><tr><td>4 kg</td><td>{self.t("b2")}</td></tr><tr><td>3 kg</td><td>{self.t("y1")}</td></tr><tr><td>2 kg</td><td>{self.t("y2")}</td></tr></tbody></table><span class="v-lettre-b m-b">{M[5]}</span></div></div>
<div class="v-avis"><i>{OK}</i><span><strong>{self.t("xok")}</strong><small>{self.t("liv")}</small></span></div></div>
</div></section>'''

  def tel(self, n, alt, cls=''): return f'<div class="v-tel{cls}">{self.img(n, alt)}</div>'
  def fen(self, n, alt): return f'<div class="v-fen">{self.img(n, alt)}</div>'
  def avis(self, name='Hôtel Belvane'): return f'<div class="v-avis"><i>{ICON["bell"]}</i><span><strong>{self.t("nouv")}</strong><small>{name}, SO-2612-1047</small></span></div>'
  def papier(self): return f'<div class="v-bon"><b>{self.t("bon")}</b><i></i><i></i><i></i><div>{QR}<span>{self.t("meme")}</span></div></div>'
  def vue(self, n):
    k = {'r': 'r', 'f': 'v'}[n[0]] + n[1]
    if n == 'r1':  # un panier, trois fournisseurs servis
      return f'<div class="v-duo">{self.tel(n, k)}<ul class="v-chips">' + ''.join(f'<li><i style="background:{c}">{a}</i><span><b>{nom}</b><small>{CHECK}<span>{chf}</span></small></span></li>' for a, nom, c, chf in (('PV', 'Primeurs Valdor', '#1f6b45', 'CHF 127.60'), ('BF', 'Boucherie Ferlan', '#7a1f1f', 'CHF 214.00'), ('BF', 'Boulangerie Fournelle', '#8a5a2b', 'CHF 48.50'))) + '</ul></div>'
    if n == 'r2': return f'<div class="v-duo">{self.tel(n, k)}<p class="v-bulle"><b>WhatsApp</b><span>{self.t("m1")}</span></p></div>'
    if n == 'f4': return f'<div class="v-duo">{self.tel(n, k)}{self.papier()}</div>'
    if n[0] == 'r': return self.tel(n, k)
    return f'<div class="v-rel">{self.fen(n, k)}{self.avis() if n == "f1" else ""}</div>'

  def tour(self):
    def side(kind, keys, hidden, link, href):
      its = ''.join(f'<div class="v-item{" on" if j == 0 else ""}"><button type="button" aria-expanded="{"true" if j == 0 else "false"}"><b>{self.t(k)}</b><span><span>{self.t(k + "d")}</span></span></button><figure>{self.vue(n)}</figure></div>' for j, (k, n) in enumerate(keys))
      return (f'<div class="v-cote" role="tabpanel" aria-label="{self.a("t_" + kind)}"{" hidden" if hidden else ""}>{its}</div>', f'<a href="{self.url(href)}">{self.t(link)}</a>')
    r, lr = side('r', [('r1', 'r1'), ('r2', 'r2'), ('r3', 'r3'), ('r4', 'r4')], False, 'tout_r', '/restaurateurs')
    f, lf = side('f', [('v1', 'f1'), ('v2', 'f2'), ('v3', 'f3'), ('v4', 'f4')], True, 'tout_f', '/fournisseurs')
    return f'''<section class="v-tour" id="voir"><div class="wrap">
<div class="v-tour-h"><h2 class="h2">{self.t("t_h1")}<br><span class="light">{self.t("t_h2")}</span></h2>
<div class="v-seg" role="tablist" aria-label="{self.a("t_h2")}"><button type="button" role="tab" aria-selected="true">{self.t("t_r")}</button><button type="button" role="tab" aria-selected="false" tabindex="-1">{self.t("t_f")}</button></div></div>
{r}
{f}
<div class="v-pied"><a href="{SIGN}" class="v-go">{self.t("essai")}</a>{lr}{lf}</div>
</div></section>'''

  def calc(self):
    s = lambda k, a, b, v: f'<label><span>{self.t(k)}</span><output>{v}</output><input type="range" min="{a}" max="{b}" value="{v}"></label>'
    return f'''<section class="v-calc"><div class="wrap v-calc-g">
<div><h2 class="h2">{self.t("c_h1")}<br><span class="light">{self.t("c_h2")}</span></h2>
<form class="v-sl" id="v-calc">{s("c_l1", 1, 15, 5)}{s("c_l2", 1, 7, 3)}{s("c_l3", 2, 20, 8)}</form></div>
<div class="v-rec"><div class="v-cadran"><p><b class="c-g">6</b><span>{self.t("c_g")}</span></p></div>
<dl><div><dt>{self.t("c_r1")}</dt><dd class="c-n">65</dd></div><div><dt>{self.t("c_r2")}</dt><dd class="c-a">8.7 h</dd></div><div><dt>{self.t("s_b")}</dt><dd class="c-b">2.6 h</dd></div></dl>
<p class="v-prix">{self.t("c_p")}</p></div>
<p class="v-note"><span>{self.t("c_n")}</span> <a href="{self.url("/calculateur")}">{self.t("c_a")}</a></p>
</div></section>'''

  # --- Les prix : un ticket, avec tout ce qui coûte zéro ---
  def ticket(self, lignes, prix, essai, sous, kind, extra=''):
    P = TARIFS[self.l]
    return (f'<div class="v-tk"><div class="v-tk-p"><dl>' + ''.join(f'<div{c}><dt>{t}</dt><dd>{v}</dd></div>' for t, v, c in lignes) + '</dl>'
            f'<p class="v-tk-n"><small>CHF</small><b>{prix}</b><span>{P["r"]["mois"]}</span></p>{extra}<p class="v-tk-e">{essai}</p>'
            f'<a href="{SIGN}?type={kind}" class="v-go">{self.t("essai")}</a><p class="v-tk-s">{sous}</p></div></div>')
  def prix_r(self):
    P = TARIFS[self.l]['r']; z = [(self.t(k), '0.00', '') for k in ('k_c', 'k_f', 'k_i')]
    tk = self.ticket(z + [(self.t('k_a'), '29.00', ' class="t"')], '29', P['essai'], P['notes'][0], 'restaurant')
    return (f'<div class="v-px" id="restaurateurs"><div class="v-px-a"><h3>{P["h3"]}</h3><p class="v-px-q">' + ''.join(f'<span>{x}</span>' for x in P['pour']) + '</p></div><ul class="v-px-l">' + ''.join(f'<li>{OK}<span>{x}</span></li>' for x in P['liste']) + '</ul>'
            f'{tk}<details class="v-px-d"><summary>{self.t("k_o")}</summary>' + ''.join(f'<p>{x}</p>' for x in P['notes'][1:]) + '</details></div>')
  def prix_f(self):
    P = TARIFS[self.l]['f']; F = P['formules']; z = [(self.t(k), '0.00', '') for k in ('k_v', 'k_r', 'k_i')]
    an, mois = P['tete'][1], P['tete'][2]
    tk = self.ticket(z + [(f'{self.t("k_a")} <span class="f-nom">{F[0][0]}</span>', '<span class="f-l">99.00</span>', ' class="t"')], '<span class="f-n">99</span>', P['essai'], P['notes'][0], 'fournisseur')
    zones = ''.join(f'<li data-a="{a[4:]}" data-m="{m[4:]}"{" class=on" if j == 0 else ""}><b>{n}</b><span>CHF <i>{a[4:]}</i></span></li>' for j, (n, d, a, m) in enumerate(F))
    table = f'<table class="pr-tiers"><thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in P['tete']) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row"><b>{n}</b><span>{d}</span></th><td>{a}</td><td>{m}</td></tr>' for n, d, a, m in F) + '</tbody></table>'
    return (f'<div class="v-px v-px-f" id="fournisseurs"><div class="v-px-a"><h3>{P["h3"]}</h3><p class="v-px-q">' + ''.join(f'<span>{x}</span>' for x in P['pour']) + '</p>'
            f'<div class="v-regle"><label><span>{self.t("k_q")}</span><output>20</output><input type="range" min="0" max="15" value="3" aria-valuetext="20"></label><ol>{zones}</ol>'
            f'<div class="v-per" role="group"><button type="button" aria-pressed="true">{an}</button><button type="button" aria-pressed="false">{mois}</button></div></div></div>'
            '<ul class="v-px-l">' + ''.join(f'<li>{OK}<span>{x}</span></li>' for x in P['liste']) + '</ul>'
            f'{tk}<details class="v-px-d"><summary>{self.t("k_o")}</summary>{table}' + ''.join(f'<p>{x}</p>' for x in P['notes_page'][1:]) + '</details></div>')
  def tarifs(self, cote=''):
    P = TARIFS[self.l]; seg = ''; h = P["tete"]["h"]
    if cote: h, seg = P[cote]['solo'][0], f'<p>{P[cote]["solo"][1]}</p>'
    if not cote: seg = f'<div class="v-seg" role="tablist" aria-label="{self.a("t_h2")}"><button type="button" role="tab" aria-selected="true">{self.t("t_r")}</button><button type="button" role="tab" aria-selected="false" tabindex="-1">{self.t("t_f")}</button></div>'
    return f'''<div class="wrap">
<div class="v-px-h"><h2 class="h2">{h}</h2>{seg}</div>
{self.prix_r() if cote != "f" else ""}{self.prix_f() if cote != "r" else ""}
</div>'''

  def fin(self, cote=''):
    caisse = '<img width="1200" height="1070" loading="lazy" decoding="async" src="/assets/vente/caisse-1200.webp" srcset="/assets/vente/caisse-720.webp 720w, /assets/vente/caisse-1200.webp 1200w" sizes="(max-width:760px) 240px, 620px" alt="">'
    if cote:
      F = TARIFS[self.l][cote]['fin']; h, t = F[0], F[1]; liens = f'<a href="{F[2][0]}" class="btn-black">{F[2][1]}</a><a href="{F[3][0]}" class="btn-line">{F[3][1]}</a>'
    else:
      h, t = f'{self.t("e_h1")}<br><span class="light">{self.t("e_h2")}</span>', self.t('e_p')
      liens = f'<a href="{SIGN}" class="btn-black">{self.t("essai")}</a><a href="{self.url("/demo")}" class="btn-line">{self.t("demo")}</a>'
    return (f'<section class="v-final"><div class="wrap v-final-g">\n<div><h2 class="h2">{h}</h2><p>{t}</p>\n<div class="v-ctas">{liens}</div></div>\n'
            + caisse + '\n</div></section>')

  # --- Haut de la page restaurateurs : l'app dans la caisse ---
  def affiche(self):
    return f'''<div class="v-aff rise" style="--d: .3s"><div class="v-aff-d" aria-hidden="true"></div>{self.tel("r1", "r1")}
<img class="v-aff-c" width="1200" height="1070" decoding="async" src="/assets/vente/caisse-1200.webp" srcset="/assets/vente/caisse-720.webp 720w, /assets/vente/caisse-1200.webp 1200w" sizes="(max-width:760px) 240px, 560px" alt="">
<div class="v-avis"><i>{OK}</i><span><strong>{self.t("envoyee")}</strong><small>Primeurs Valdor, SO-2612-1047</small></span></div></div>'''

  # --- Haut de la page fournisseurs : le rouleau de la nuit ---
  def rouleau(self):
    R = (('04:36', 'Café Solenne', 9), ('00:12', 'Auberge Ferlune', 6), ('23:40', 'Pizzeria Nardello', 8), ('23:18', 'Hôtel Belvane', 23), ('22:51', 'Brasserie Orvane', 11), ('22:43', 'Café Ondeline', 4))
    li = ''.join(f'<li><time>{h}</time><b>{n}</b><span>{q} <em>{self.t("f_art")}</em></span></li>' for h, n, q in R)
    return f'''<div class="v-rl rise" style="--d: .3s"><p class="v-rl-h"><b>{len(R)}</b><span>{self.t("f_nuit")}</span></p>
<div class="v-fente" aria-hidden="true"></div><div class="v-rl-r"><ol>{li}</ol></div><p class="v-rl-x">{self.t("exemple")}</p></div>'''

  def bar(self, kind=''):
    q = f'?type={kind}' if kind else ''
    return f'<div class="v-bar"><a href="{SIGN}{q}" class="v-go">{self.t("essai")}</a></div>'

  def lignes(self, keys):
    return '<div class="v-lignes">' + ''.join(f'<div class="v-ligne"><div><h3>{self.t(k)}</h3><p>{self.t(k + "d")}</p></div><div class="v-vue n-{n}">{self.vue(n)}</div></div>' for k, n in keys) + '</div>'

def block(name, body): return f'<!-- v:{name} -->\n{body}\n<!-- /v:{name} -->'
def put(h, name, body, first):
  """Remplace le bloc s'il existe, sinon la partie d'origine (first : fonction qui donne début et fin)."""
  new = block(name, body)
  if f'<!-- v:{name} -->' in h: return re.sub(rf'<!-- v:{name} -->.*?<!-- /v:{name} -->', lambda m: new, h, count=1, flags=re.S)
  a, b = first(h); return h[:a] + new + h[b:]
def head(h):
  if '/assets/vente.css' not in h: h = h.replace('</head>', '<link rel="stylesheet" href="/assets/vente.css">\n</head>', 1)
  if '/assets/vente.js' not in h: h = h.replace('<script src="/assets/menu.js" defer></script>', '<script src="/assets/vente.js" defer></script>\n<script src="/assets/menu.js" defer></script>', 1)
  assert '/assets/vente.js' in h
  return h
def endof(h, tag, a):
  """Fin de l'élément qui commence en a (balises du même nom comptées)."""
  n = 0
  for m in re.finditer(rf'<(/?){tag}\b[^>]*>', h[a:]):
    n += -1 if m.group(1) else 1
    if n == 0: return a + m.end()
  raise ValueError(tag)

def accueil(l):
  p = Page(l); f = 'index.html' if l == 'fr' else f'{l}/index.html'; h = rd(f)
  h = put(h, 'hero', p.hero(), lambda x: ((a := x.index('<div class="hero-grid">')), endof(x, 'div', a)))
  h = h.replace('<section class="hero">', '<section class="hero v-hero">', 1)
  h = put(h, 'corps', '\n'.join((p.facts(), p.nuit(), p.etal(), p.courriel(), p.tour(), p.calc())), lambda x: (x.index('<!-- TICKER -->'), x.index('<section class="section dark" id="tarifs">')))
  h = put(h, 'tarifs', p.tarifs(), lambda x: ((a := x.index('<div class="wrap">', x.index('id="tarifs"'))), endof(x, 'div', a)))
  # Questions : la commission, après l'engagement
  q = f'<details class="faq-item" data-v="c"><summary>{p.t("q_c")}<span class="faq-i" aria-hidden="true"></span></summary><div class="faq-a">{p.t("q_ca")}</div></details>'
  h = re.sub(r'<details class="faq-item" data-v="c">.*?</details>\n?', '', h, flags=re.S)
  a = h.index('<div class="faq-list">'); third = [m.end() for m in re.finditer('</details>', h[a:])][2] + a
  h = h[:third] + '\n' + q + h[third:]
  h = put(h, 'fin', p.fin(), lambda x: ((a := x.index('<!-- CONTACT -->')), a))
  h = put(h, 'barre', p.bar(), lambda x: ((a := x.index('<footer class="foot">')), a))
  # L'ancienne animation du téléphone n'est plus sur la page : son script et ses styles non plus
  h = re.sub(r'<script src="/assets/dc\.js"></script>\n?', '', h); h = re.sub(r'<script>(?:(?!</script>).)*?DC\.mount\(Component\);\s*</script>\n?', '', h, flags=re.S)
  h = re.sub(r'/\* -{5,} how it works.*?(?=/\* -{5,} pricing)', '', h, flags=re.S); h = re.sub(r'/\* ticker \*/.*?(?=/\* hovers \*/)', '', h, flags=re.S)
  wr(f, head(h)); return f

def ben(h, start, keep, name, before, cls):
  """Grille de cartes : les cartes gardées restent sous les grandes lignes avec les écrans."""
  if f'<!-- v:{name} -->' in h:
    a = h.index(f'<!-- v:{name} -->'); b = h.index(f'<!-- /v:{name} -->'); cards = h[h.index('<div class="ben ', a) if '<div class="ben ' in h[a:b] else a:b]
    cards = re.findall(r'<div class="ben-card reveal">.*?</p>(?:<span class="ben-tag">.*?</span>)?</div>', cards, flags=re.S)
  else:
    a = h.index('<div class="ben">', h.index(start)); cards = re.findall(r'<div class="ben-card reveal">.*?</p>(?:(?!<div class="ben-card).)*?</div>', h[a:endof(h, 'div', a)], flags=re.S); cards = [cards[i] for i in keep]
  body = before + f'<div class="ben v-suite {cls}">' + ''.join(cards) + '</div>'
  return put(h, name, body, lambda x: ((k := x.index('<div class="ben">', x.index(start))), endof(x, 'div', k)))

def section(h, marque):
  """Début et fin de la section qui contient le texte donné."""
  i = h.index(marque); a = h.rindex('<section', 0, i); return a, h.index('</section>', i) + len('</section>')

def interieure(l, nom, kind, cote, haut, apres):
  p = Page(l); f = f'{nom}.html' if l == 'fr' else f'{l}/{nom}.html'; h = rd(f)
  h = put(h, 'panneau', haut(p), lambda x: ((a := x.index('<div class="ph-panel rise"')), endof(x, 'div', a)))
  h = put(h, 'boutons', '<div class="rise" style="--d: .5s">' + p.ctas(kind).replace('</div>', '</div><div class="v-esp"></div>', 1) + '</div>',
          lambda x: ((a := x.index('<div class="rise" style="display: flex; gap: 12px; flex-wrap: wrap')), endof(x, 'div', a)))
  h = put(h, 'promesses', p.facts(), lambda x: ((a := x.index('</section>', x.index('<section class="ph">')) + len('</section>')), a))
  h = apres(p, h)
  h = put(h, 'tarif', p.tarifs(cote), lambda x: ((a := x.index('<div class="wrap">', x.index('id="tarifs"'))), endof(x, 'div', a)))
  h = re.sub(r'<section class="section" id="tarifs"[^>]*>', '<section class="section dark" id="tarifs">', h)
  h = put(h, 'fin', p.fin(cote), lambda x: section(x, 'class="cta-band'))
  h = put(h, 'barre', p.bar(kind), lambda x: ((a := x.index('<footer class="foot">')), a))
  wr(f, head(h)); return f

def restaurateurs(l):
  def apres(p, h):
    h = ben(h, 'Pensé pour' if l == 'fr' else '<div class="cmp reveal">', (2, 3, 5), 'ecrans', p.lignes([('r1', 'r1'), ('r2', 'r2'), ('r3', 'r3'), ('r4', 'r4')]), '')
    h = re.sub(r'<!-- v:calcul -->.*?<!-- /v:calcul -->', '', h, flags=re.S) if '<!-- v:courriel -->' not in h else h
    h = put(h, 'courriel', p.courriel(), lambda x: ((a := x.index('<section class="section dark" id="comment">')), a))
    return put(h, 'calcul', p.calc(), lambda x: ((a := x.index('<section class="section dark" id="comment">')), a))
  return interieure(l, 'restaurateurs', 'restaurant', 'r', lambda p: p.affiche(), apres)

def fournisseurs(l):
  def apres(p, h):
    # Titre et phrase d'ouverture : la nuit, côté dépôt
    h = re.sub(r'<h1 id="contenu"[^>]*>.*?</h1>', f'<h1 id="contenu" tabindex="-1" class="h1 v-h1 rise" style="--d: .2s">{p.t("f_h1")}<span class="light">{p.t("f_h2")}</span><span class="light"><span class="mark">{p.t("f_h3")}</span></span></h1>', h, count=1, flags=re.S)
    h = re.sub(r'(<p class="lead rise"[^>]*>).*?(</p>)', lambda m: m.group(1) + p.t('f_lead') + m.group(2), h, count=1, flags=re.S)
    zero = f'<div class="v-zero"><h2 class="h2">{p.t("z1")}<br><span class="light">{p.t("z2")}</span></h2><p>{p.t("z3")}</p></div>'
    h = ben(h, 'id="avantages"', (1, 2, 3, 4, 5), 'ecrans', p.lignes([('v1', 'f1'), ('v2', 'f2'), ('v3', 'f3'), ('v4', 'f4')]), 'cinq')
    return put(h, 'zero', '<section class="section" style="padding-top: 0"><div class="wrap">' + zero + '</div></section>', lambda x: ((a := x.index('<section class="section" id="vos-clients"')), a))
  return interieure(l, 'fournisseurs', 'fournisseur', 'f', lambda p: p.rouleau(), apres)

if __name__ == '__main__':
  for l in L4: print(accueil(l), restaurateurs(l), fournisseurs(l))
  t = rd('scripts/i18n_ptes.txt').rstrip('\n'); have = {x.split('|')[0] for x in t.split('\n') if x.count('|') == 2}
  norm = lambda s: ' '.join(s.split()); have |= {norm(x) for x in have}
  new = [f'{T[k][0]}|{T[k][4]}|{T[k][5]}' for k in sorted(USED) if norm(T[k][0]) not in have]
  new = list(dict.fromkeys(new))
  if new: wr('scripts/i18n_ptes.txt', t + '\n' + '\n'.join(new) + '\n')
  print('ok', len(new), 'lignes pt/es')
