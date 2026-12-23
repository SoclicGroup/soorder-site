#!/usr/bin/env python3
"""Pages de vente : accueil, restaurateurs, fournisseurs (23.12.2026).
Écrit les blocs entre <!-- v:nom --> et <!-- /v:nom --> dans les versions fr, de, it et en ; le portugais et l'espagnol suivent la version
française (build_ptes.py), leurs lignes sont ajoutées à i18n_ptes.txt. Textes : vente_textes.py. Style : assets/vente.css, gestes : assets/vente.js.
Écrans : assets/vente/<écran>_<langue>.webp, pris dans l'espace Pro avec des données de démonstration.
À lancer AVANT la chaîne de construction :  python3 scripts/build_vente.py && python3 scripts/build_seo.py && …"""
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vente_textes import T
L4 = ('fr', 'de', 'it', 'en')
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)
esc = lambda s: html.escape(s, quote=False)
USED = set()

ICON = {
  'bell': '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 21a1.9 1.9 0 0 0 3.4 0"/><path d="M3.3 15.3A1 1 0 0 0 4 17h16a1 1 0 0 0 .7-1.7C19.4 13.9 18 12.5 18 8A6 6 0 0 0 6 8c0 4.5-1.4 5.9-2.7 7.3"/></svg>',
  'ok': '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#00a866" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
}
SIGN = 'https://pro.soorder.ch/#/inscription'
# QR code de https://soorder.ch, dessiné une fois pour toutes
QR = '<svg viewBox="0 0 25 25" width="84" height="84" aria-hidden="true"><path stroke="#000" d="M0 0.5h7m1 0h2m1 0h1m1 0h3m2 0h7m-25 1h1m5 0h1m1 0h1m1 0h2m1 0h1m1 0h2m1 0h1m5 0h1m-25 1h1m1 0h3m1 0h1m1 0h1m2 0h2m1 0h3m1 0h1m1 0h3m1 0h1m-25 1h1m1 0h3m1 0h1m1 0h2m1 0h1m1 0h1m1 0h1m2 0h1m1 0h3m1 0h1m-25 1h1m1 0h3m1 0h1m1 0h3m1 0h1m1 0h2m2 0h1m1 0h3m1 0h1m-25 1h1m5 0h1m3 0h2m1 0h1m1 0h1m2 0h1m5 0h1m-25 1h7m1 0h1m1 0h1m1 0h1m1 0h1m1 0h1m1 0h7m-17 1h1m1 0h4m2 0h1m-16 1h2m1 0h1m1 0h2m1 0h1m4 0h3m1 0h1m1 0h5m-24 1h2m1 0h1m2 0h1m1 0h2m1 0h1m4 0h2m5 0h1m-23 1h1m2 0h2m1 0h2m2 0h2m2 0h2m1 0h1m2 0h3m-25 1h2m2 0h1m2 0h2m1 0h3m5 0h2m3 0h1m-23 1h4m1 0h1m1 0h2m2 0h1m4 0h3m1 0h1m1 0h2m-24 1h4m2 0h1m1 0h1m2 0h2m2 0h3m2 0h1m2 0h1m-25 1h1m1 0h1m3 0h3m1 0h5m2 0h1m1 0h1m2 0h3m-24 1h3m4 0h1m2 0h2m2 0h2m1 0h1m1 0h1m2 0h1m-24 1h1m1 0h1m2 0h6m1 0h1m3 0h6m-14 1h9m3 0h2m1 0h2m-25 1h7m1 0h2m2 0h1m1 0h3m1 0h1m1 0h2m1 0h2m-25 1h1m5 0h1m2 0h3m1 0h2m1 0h1m3 0h2m1 0h2m-25 1h1m1 0h3m1 0h1m1 0h3m1 0h2m2 0h6m2 0h1m-25 1h1m1 0h3m1 0h1m2 0h2m4 0h1m3 0h4m-23 1h1m1 0h3m1 0h1m1 0h1m1 0h1m1 0h1m1 0h4m2 0h1m3 0h1m-25 1h1m5 0h1m1 0h1m2 0h1m1 0h5m2 0h2m1 0h1m-24 1h7m4 0h3m1 0h2m2 0h1m3 0h2"/></svg>'
CHECK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

class Page:
  def __init__(self, l): self.l, self.i, self.base = l, L4.index(l), '' if l == 'fr' else '/' + l
  def raw(self, k): USED.add(k); return T[k][self.i]
  def t(self, k): return esc(self.raw(k))
  def a(self, k): return html.escape(self.raw(k), quote=True)
  def url(self, p): return (self.base + p) if p != '/' else (self.base + '/' if self.base else '/')
  def img(self, n, alt, cls=''):
    w, h = (640, 1313) if n[0] == 'r' or n == 'f4' else (1440, 960)
    return f'<img width="{w}" height="{h}" loading="lazy" decoding="async"{cls} src="/assets/vente/{n}_{self.l}.webp" alt="{self.a(alt) if alt else ""}">'

  def ctas(self, kind='', demo=True):
    q = f'?type={kind}' if kind else ''
    return (f'<div class="v-ctas"><a href="{SIGN}{q}" class="v-go">{self.t("essai")}</a>'
            + (f'<a href="{self.url("/demo")}" class="btn-line">{self.t("demo")}</a>' if demo else '') + f'</div>\n<p class="v-small">{self.t("petit")}</p>')

  # --- Essai : commander en 3 clics, le bon sort chez le fournisseur ---
  def essai(self):
    it = [('a1', 'tomate', 'bg-r', 4.2, 6, 'CHF 4.20 / kg', '6 kg', (556, 560)), ('a2', 'citron', 'bg-y', 3.8, 5, 'CHF 3.80 / kg', '5 kg', (495, 560)),
          ('a3', 'salade', 'bg-g', 1.8, 12, None, None, (560, 519)), ('a4', 'orange', 'bg-o', 3.1, 10, 'CHF 3.10 / kg', '10 kg', (560, 502))]
    rows = ''.join(f'<li data-p="{p}" data-n="{n}"><span class="v-ph {bg}"><img width="{s[0]}" height="{s[1]}" decoding="async" src="/assets/{im}.webp" alt=""></span>'
                   f'<span><b class="v-nom" id="vn{j}">{self.t(k)}</b><small>{esc(pr) if pr else self.t("p3")}</small></span><span class="v-q" hidden>{esc(q) if q else self.t("q3")}</span>'
                   f'<button type="button" class="v-add" aria-labelledby="v-aj vn{j}">+</button></li>' for j, (k, im, bg, p, n, pr, q, s) in enumerate(it))
    return f'''<div class="v-stage">
<div class="hero-disc" aria-hidden="true"></div>
<img class="v-f v-f2" width="495" height="560" decoding="async" src="/assets/citron.webp" alt="" aria-hidden="true">
<div class="v-phone"><div class="v-scr"><span id="v-aj" hidden>{self.t("ajouter")}</span>
<div class="v-sup"><span class="v-av" aria-hidden="true">PV</span><span><b>Primeurs Valdor</b><small>{self.t("liv")}</small></span></div>
<ul class="v-items">{rows}</ul>
<div class="v-sum"><span>{self.t("total")}</span><b class="v-chf">CHF 0.00</b></div>
<button type="button" class="v-send" disabled>{self.t("envoyer")}</button>
</div></div>
<div class="v-print" aria-live="polite"><p class="v-print-t"><i>{ICON["bell"]}</i><span>{self.t("chez")}</span></p><div class="v-slot" aria-hidden="true"></div>
<div class="v-roll"><div class="v-paper"><h3>{self.t("nouv")}</h3><p>Café Ondeline</p><ul class="v-lines"></ul><div class="v-tot"><span>{self.t("total")}</span><span class="v-chf">CHF 0.00</span></div><p class="v-when">{self.t("recue")} <time>22:41</time></p><p>{self.t("zero")}</p></div></div></div>
<div class="v-clics"><div class="v-pts"><ol aria-hidden="true"><li>1</li><li>2</li><li>3</li></ol><button type="button" class="v-again" hidden>{self.t("encore")}</button></div><p class="v-hint">{self.t("avous")}</p><p class="v-ok" hidden><b>3</b> <span>{self.t("clics")}</span></p></div>
<img class="v-f v-f1" width="560" height="519" decoding="async" src="/assets/salade.webp" alt="" aria-hidden="true">
<span class="v-finger" aria-hidden="true"></span>
</div>'''

  def hero(self):
    return f'''<div class="hero-grid">
<div class="v-hero-txt">
<h1 id="contenu" tabindex="-1" class="h1 v-h1 rise" style="--d: .1s">{self.t("h1a")}<span class="light">{self.t("h1b")}</span><span class="light"><span class="mark">{self.t("h1c")}</span></span></h1>
<p class="lead rise" style="--d: .25s">{self.t("lead")}</p>
<div class="rise" style="--d: .4s">{self.ctas().replace('</div>', '</div><div style="height: 16px"></div>', 1)}</div>
<p class="v-side-links rise" style="--d: .55s"><a href="{self.url("/restaurateurs")}">{self.t("je_r")}</a><a href="{self.url("/fournisseurs")}">{self.t("je_f")}</a></p>
</div>
{self.essai()}
</div>'''

  def facts(self):
    return '<section class="v-facts"><div class="wrap"><ul>' + ''.join(f'<li><b>{self.t(k)}</b><span>{self.t(k + "s")}</span></li>' for k in ('f1', 'f2', 'f3', 'f4')) + '</ul></div></section>'

  def soiree(self):
    rows = ''.join(f'<li><s><span>{self.t(f"s{n}a")}</span></s><b>{self.t(f"s{n}b")}</b></li>' for n in range(1, 6))
    return f'''<section class="v-soir"><div class="wrap">
<h2 class="h2">{self.t("s_h1")}<br><span class="light">{self.t("s_h2")}</span></h2>
<ul class="v-rows"><li class="v-lab"><span>{self.t("s_a")}</span><span>{self.t("s_b")}</span></li>{rows}</ul>
<p class="v-fin"><span class="mark">{self.t("s_fin")}</span></p>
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
<div class="v-rec"><div class="v-rec-p"><h3>{self.t("c_t")}</h3>
<dl><div><dt>{self.t("c_r1")}</dt><dd class="c-n">65</dd></div><div><dt>{self.t("c_r2")}</dt><dd class="c-a">8.7 h</dd></div><div><dt>{self.t("s_b")}</dt><dd class="c-b">2.6 h</dd></div></dl>
<p class="v-big"><b class="c-g">6.1</b><span>{self.t("c_g")}</span></p><p class="v-prix">{self.t("c_p")}</p>
<p class="v-note"><span>{self.t("c_n")}</span> <a href="{self.url("/calculateur")}">{self.t("c_a")}</a></p></div></div>
</div></section>'''

  def fin(self, kind=''):
    q = f'?type={kind}' if kind else ''
    return f'''<section class="section" style="padding: 40px 0 0"><div class="wrap"><div class="cta-band v-fin-b">
<div><h2 class="h2">{self.t("e_h1")}<br><span class="light">{self.t("e_h2")}</span></h2><p>{self.t("e_p")}</p>
<div class="v-ctas"><a href="{SIGN}{q}" class="btn-black">{self.t("essai")}</a><a href="{self.url("/demo")}" class="btn-line">{self.t("demo")}</a></div></div>
{self.panier()}
</div></div></section>'''

  def panier(self):
    im = (('salade', 560, 519, 'a'), ('orange', 560, 502, 'b'), ('tomate', 556, 560, 'c'), ('citron', 495, 560, 'd'), ('herbe', 290, 560, 'e'))
    return '<div class="v-fruits" aria-hidden="true">' + ''.join(f'<img class="{c}" width="{w}" height="{h}" loading="lazy" decoding="async" src="/assets/{n}.webp" alt="">' for n, w, h, c in im) + '</div>'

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
  h = put(h, 'corps', '\n'.join((p.facts(), p.soiree(), p.tour(), p.calc())), lambda x: (x.index('<!-- TICKER -->'), x.index('<section class="section dark" id="tarifs">')))
  # Tarifs : phrase d'introduction, et la carte restaurant complétée
  h = re.sub(r'(<div class="pr-head reveal">.*?</h2>\s*<p>).*?(</p>)', lambda m: m.group(1) + p.t('p_h') + m.group(2), h, count=1, flags=re.S)
  h = tarif_restaurant(h, p)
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

def tarif_restaurant(h, p):
  """Carte du restaurant : cinq points d'origine, cinq points de plus."""
  a = h.index('<ul class="pr-list">'); b = h.index('</ul>', a); keep = re.findall(r'<li>.*?</li>', h[a:b], flags=re.S)[:5]
  return h[:a] + '<ul class="pr-list">\n' + '\n'.join(keep + [f'<li>{ICON["ok"]}<span>{p.t(k)}</span></li>' for k in ('p1', 'p2', 'p4', 'p5', 'p6')]) + '\n' + h[b:]

def ben(h, start, keep, name, before, cls):
  """Grille de cartes : les cartes gardées restent sous les grandes lignes avec les écrans."""
  if f'<!-- v:{name} -->' in h:
    a = h.index(f'<!-- v:{name} -->'); b = h.index(f'<!-- /v:{name} -->'); cards = h[h.index('<div class="ben ', a) if '<div class="ben ' in h[a:b] else a:b]
    cards = re.findall(r'<div class="ben-card reveal">.*?</p>(?:<span class="ben-tag">.*?</span>)?</div>', cards, flags=re.S)
  else:
    a = h.index('<div class="ben">', h.index(start)); cards = re.findall(r'<div class="ben-card reveal">.*?</p>(?:(?!<div class="ben-card).)*?</div>', h[a:endof(h, 'div', a)], flags=re.S); cards = [cards[i] for i in keep]
  body = before + f'<div class="ben v-suite {cls}">' + ''.join(cards) + '</div>'
  return put(h, name, body, lambda x: ((k := x.index('<div class="ben">', x.index(start))), endof(x, 'div', k)))

def interieure(l, nom, kind, panneau, apres):
  p = Page(l); f = f'{nom}.html' if l == 'fr' else f'{l}/{nom}.html'; h = rd(f)
  h = put(h, 'panneau', panneau(p), lambda x: ((a := x.index('<div class="ph-panel rise"')), endof(x, 'div', a)))
  h = put(h, 'boutons', '<div class="rise" style="--d: .5s">' + p.ctas(kind).replace('</div>', '</div><div style="height: 16px"></div>', 1) + '</div>',
          lambda x: ((a := x.index('<div class="rise" style="display: flex; gap: 12px; flex-wrap: wrap')), endof(x, 'div', a)))
  h = put(h, 'promesses', p.facts(), lambda x: ((a := x.index('</section>', x.index('<section class="ph">')) + len('</section>')), a))
  h = apres(p, h)
  h = put(h, 'barre', p.bar(kind), lambda x: ((a := x.index('<footer class="foot">')), a))
  wr(f, head(h)); return f

def restaurateurs(l):
  def panneau(p):
    return (f'<div class="ph-panel v-pan rise" style="--d: .3s">{p.tel("r1", "r1", " t1")}{p.tel("r3", "r3", " t2")}<img class="v-f" width="556" height="560" decoding="async" src="/assets/tomate.webp" alt="" aria-hidden="true" style="width: 128px; height: 128px; right: 22px; top: 18px; z-index: 1">'
            f'<div class="v-avis"><i><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></i><span><strong>{p.t("envoyee")}</strong><small>Primeurs Valdor, SO-2612-1047</small></span></div></div>')
  def apres(p, h):
    h = ben(h, 'Pensé pour' if l == 'fr' else '<div class="cmp reveal">', (2, 3, 5), 'ecrans', p.lignes([('r1', 'r1'), ('r2', 'r2'), ('r3', 'r3'), ('r4', 'r4')]), '')
    h = put(h, 'calcul', p.calc().replace('class="v-calc"', 'class="v-calc" style="padding-top: 0"', 1), lambda x: ((a := x.index('<section class="section dark" id="comment">')), a))
    return tarif_restaurant(h, p)
  return interieure(l, 'restaurateurs', 'restaurant', panneau, apres)

def fournisseurs(l):
  def panneau(p): return f'<div class="ph-panel v-pan rise" style="--d: .3s">{p.fen("f1", "v1")}{p.tel("f4", "v4", " t3")}{p.avis()}</div>'
  def apres(p, h):
    zero = f'<div class="v-zero"><h2 class="h2">{p.t("z1")}<br><span class="light">{p.t("z2")}</span></h2><p>{p.t("z3")}</p></div>'
    h = ben(h, 'id="avantages"', (1, 2, 3, 4, 5), 'ecrans', p.lignes([('v1', 'f1'), ('v2', 'f2'), ('v3', 'f3'), ('v4', 'f4')]), 'cinq')
    return put(h, 'zero', '<section class="section" style="padding-top: 0"><div class="wrap">' + zero + '</div></section>', lambda x: ((a := x.index('<section class="section" id="vos-clients"')), a))
  return interieure(l, 'fournisseurs', 'fournisseur', panneau, apres)

if __name__ == '__main__':
  for l in L4: print(accueil(l), restaurateurs(l), fournisseurs(l))
  t = rd('scripts/i18n_ptes.txt').rstrip('\n'); have = {x.split('|')[0] for x in t.split('\n') if x.count('|') == 2}
  norm = lambda s: ' '.join(s.split()); have |= {norm(x) for x in have}
  new = [f'{T[k][0]}|{T[k][4]}|{T[k][5]}' for k in sorted(USED) if norm(T[k][0]) not in have]
  new = list(dict.fromkeys(new))
  if new: wr('scripts/i18n_ptes.txt', t + '\n' + '\n'.join(new) + '\n')
  print('ok', len(new), 'lignes pt/es')
