#!/usr/bin/env python3
"""Référencement Google et assistants IA (ChatGPT, Perplexity, Claude, Gemini). À lancer en dernier :
  python3 scripts/build_seo.py && python3 scripts/build_pages.py && python3 scripts/build_i18n.py && python3 scripts/selfhost_fonts.py && python3 scripts/build_ld.py && python3 scripts/build_geo.py

1. Annuaire : les fournisseurs publics sont écrits dans la page (lisibles sans JavaScript, comme le font les robots des IA).
   Une page de ville ou de ville et catégorie sans aucun fournisseur reste hors de Google (noindex) jusqu'à l'arrivée du premier.
   Source : la fonction public-directory, ou à défaut la copie scripts/data/annuaire.json.
2. Réponses courtes : données structurées question-réponse.
3. Pied de page : liens Intégrations et Réponses courtes.
4. Plan du site : toutes les pages indexables, aucune page noindex.
5. llms.txt (sommaire pour les IA) et llms-full.txt (texte des pages clés).
6. IndexNow : fichier de clé à la racine (la notification part de GitHub après chaque publication).
"""
import glob, html, json, os, re, secrets, unicodedata, urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://soorder.ch'
TODAY = date.today().isoformat()
DATA = os.path.join(ROOT, 'scripts', 'data')
os.makedirs(DATA, exist_ok=True)
rd = lambda f: open(f, encoding='utf-8').read()
def wr(f, s): open(f, 'w', encoding='utf-8').write(s)
text = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
norm = lambda s: unicodedata.normalize('NFD', str(s or '').lower()).encode('ascii', 'ignore').decode()
def lang_of(f):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
  return rel.split('/')[0] if rel.split('/')[0] in ('de', 'it', 'en') else 'fr'
def url_of(f):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')[:-5]
  if rel == 'index': return SITE + '/'
  if rel.endswith('/index'): return SITE + '/' + rel[:-5]
  return SITE + '/' + rel
PAGES = [f for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) if '/scripts/' not in f.replace(os.sep, '/')]

# --- 1. Annuaire ---
sup = None; sup_live = False
try:
  with urllib.request.urlopen('https://roamxurdzxeokuglmiji.supabase.co/functions/v1/public-directory', timeout=15) as r:
    sup = json.loads(r.read().decode())
  wr(os.path.join(DATA, 'annuaire.json'), json.dumps(sup, ensure_ascii=False, indent=1))
  sup_live = True
except Exception:
  p = os.path.join(DATA, 'annuaire.json')
  sup = json.loads(rd(p)) if os.path.exists(p) else []
  print('annuaire : copie locale utilisée (' + str(len(sup)) + ' fournisseurs)')

VER = {'fr': ('Vérifié', 'Fournisseur vérifié', 'Entreprise inscrite au registre du commerce : '), 'de': ('Verifiziert', 'Verifizierter Lieferant', 'Im Handelsregister eingetragenes Unternehmen: '),
       'it': ('Verificato', 'Fornitore verificato', 'Azienda iscritta al registro di commercio: '), 'en': ('Verified', 'Verified supplier', 'Company in the commercial register: ')}
VSVG = '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#00a866"/><path d="M7 12.5l3.2 3.2L17 9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# --- 0. Vitrines des fournisseurs : une page indexable par fournisseur, soorder.ch/nom-du-fournisseur ---
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages_content5 import VITRINE
MARK = '<!-- soorder-vitrine -->'
vp = os.path.join(DATA, 'vitrines.json')
vit = None
if os.environ.get('VITRINES_FIXTURE'):
  vit = json.loads(rd(os.environ['VITRINES_FIXTURE']))
else:
  try:
    if not sup_live: raise RuntimeError('hors ligne')
    vit = {}
    for x in sup:
      if x.get('showcase') and x.get('slug'):
        with urllib.request.urlopen('https://roamxurdzxeokuglmiji.supabase.co/functions/v1/public-supplier?f=' + x['slug'], timeout=15) as r:
          vit[x['slug']] = json.loads(r.read().decode())
    wr(vp, json.dumps(vit, ensure_ascii=False, indent=1))
  except Exception:
    vit = json.loads(rd(vp)) if os.path.exists(vp) else {}
RESERVED = {'de', 'it', 'en', 'assets', 'scripts', 'modeles', 'metiers', 'reponses', 'conseils', 'type-restaurant', 'fournisseurs-restaurants', 'prix-fournisseurs', 'vitrine', 'index', 'sitemap', 'robots', 'llms', 'glossaire', 'institutions', 'lettre', 'avant-apres', 'aide'}
def vit_ok(slug):
  if not re.match(r'^[a-z0-9][a-z0-9-]{1,79}$', slug) or slug in RESERVED: return False
  f = os.path.join(ROOT, slug + '.html')
  return not os.path.exists(f) or MARK in rd(f)
GEN_VIT = {slug for slug in vit if vit_ok(slug)}
# Pages des fournisseurs qui ne sont plus publics : retirées
for l in ('fr', 'de', 'it', 'en'):
  d = ROOT if l == 'fr' else os.path.join(ROOT, l)
  for f in glob.glob(os.path.join(d, '*.html')):
    if os.path.basename(f)[:-5] not in GEN_VIT and MARK in rd(f)[:400]: os.remove(f)
safe_img = lambda u: u if re.match(r'^https://roamxurdzxeokuglmiji\.supabase\.co/', u or '') else None
def vit_html(v, l):
  e = lambda x: html.escape(str(x or ''), quote=True); t = VITRINE[l]
  chf = lambda n: f'CHF {float(n):.2f}'
  meta = ', '.join(x for x in [v.get('category'), t['based'] + v['city'] if v.get('city') else None, t['delivers'] + ', '.join(v['zones']) if v.get('zones') else None] if x)
  info = ', '.join(x for x in [t['cutoff'].format(t=v['cutoff'][:5]) if v.get('cutoff') else None, t['min'] + chf(v['minOrder']) + t['ht'] if v.get('minOrder') else None, t['free'] + chf(v['freeFrom']) + t['ht'] if v.get('freeFrom') else None] if x)
  web = v.get('website') or ''
  if web and not re.match(r'^https?://', web): web = 'https://' + web
  h = (f'<div class="v-cover" style="background-image:url(\'{e(safe_img(v.get("cover")))}\')"></div>' if safe_img(v.get('cover')) else '')
  h += '<div class="v-head">' + (f'<img src="{e(safe_img(v.get("logo")))}" alt="">' if safe_img(v.get('logo')) else '') + f'<h1>{e(v["name"])}</h1></div>'
  if v.get('verified'): h += f'<p class="v-ver"><span class="vbadge">{VSVG}{VER[l][1]}</span>{VER[l][2]}{e(", ".join(x for x in [v.get("legalName"), v.get("uid")] if x))}</p>'
  h += f'<p class="v-meta">{e(meta)}' + (f'<br>{e(info)}.' if info else '') + '</p>'
  h += f'<div class="v-cta"><a class="btn-black" href="https://pro.soorder.ch/#/inscription?f={e(v.get("id"))}">{t["order"]}</a>' + (f'<a class="btn-line" href="{e(web)}" rel="noopener nofollow" target="_blank">{t["site"]}</a>' if web else '') + '</div>'
  cats = {}
  for p in v.get('products') or []: cats.setdefault(p.get('category') or 'Autres', []).append(p)
  for c in sorted(cats):
    h += f'<h2 class="v-cat">{e(c)}</h2><div class="v-grid">'
    for p in cats[c]:
      img = safe_img(p.get('image'))
      price = (f'<div class="pr">{chf(p["price"])}{t["ht"]} / {e(p.get("unit"))}' + (f' <span class="sm">(−{p["promo"]} %)</span>' if p.get('promo') else '') + '</div>') if p.get('price') is not None else f'<div class="sm">{t["sold"]}{e(p.get("unit"))}</div>'
      h += (f'<div class="v-p" id="p-{e(p.get("id"))}"><div class="ph"' + (f' style="background-image:url(\'{e(img)}\')"' if img else '') + f'></div><div class="bd"><div class="nm">{e(p.get("name"))}</div>'
            f'<div class="sm">{e(", ".join(x for x in [p.get("pack"), p.get("origin")] if x))}</div>{price}</div></div>')
    h += '</div>'
  if not v.get('products'): h += f'<p class="dir-empty">{t["empty"]}</p>'
  return h
def vit_ld(v, l, url):
  org = {'@type': 'Organization', 'name': v['name'], 'url': url}
  if v.get('website'): org['sameAs'] = [v['website'] if re.match(r'^https?://', v['website']) else 'https://' + v['website']]
  if safe_img(v.get('logo')): org['logo'] = v['logo']
  if v.get('city'): org['address'] = {'@type': 'PostalAddress', 'addressLocality': v['city'], 'addressCountry': 'CH'}
  if v.get('zones'): org['areaServed'] = v['zones']
  if v.get('verified') and v.get('uid'):
    org['identifier'] = {'@type': 'PropertyValue', 'propertyID': 'CH-UID', 'value': v['uid']}
    if v.get('legalName'): org['legalName'] = v['legalName']
  items = []
  for i, p in enumerate((v.get('products') or [])[:100]):
    it = {'@type': 'Product', 'name': p.get('name'), 'category': p.get('category')}
    if safe_img(p.get('image')): it['image'] = p['image']
    if p.get('price') is not None: it['offers'] = {'@type': 'Offer', 'price': f'{float(p["price"]):.2f}', 'priceCurrency': 'CHF', 'seller': {'@type': 'Organization', 'name': v['name']}}
    items.append({'@type': 'ListItem', 'position': i + 1, 'item': it})
  graph = [org, {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': VITRINE[l]['dir'], 'item': SITE + ('' if l == 'fr' else '/' + l) + '/annuaire'}, {'@type': 'ListItem', 'position': 2, 'name': v['name'], 'item': url}]}]
  if items: graph.append({'@type': 'ItemList', 'name': v['name'], 'itemListElement': items})
  return '<script type="application/ld+json" data-gen="geo">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
for l in ('fr', 'de', 'it', 'en'):
  tf = os.path.join(ROOT, 'vitrine.html') if l == 'fr' else os.path.join(ROOT, l, 'vitrine.html')
  tpl = rd(tf)
  # La page vitrine?f=… reste hors de Google : chaque fournisseur a sa propre page
  if 'noindex' not in tpl[:3000]:
    tpl = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, follow">', tpl, count=1); wr(tf, tpl)
  pre = '' if l == 'fr' else '/' + l
  for slug in sorted(GEN_VIT):
    v = vit[slug]; t = VITRINE[l]; url = f'{SITE}{pre}/{slug}'
    title = t['title'].format(n=v['name']); desc = t['desc'].format(n=v['name'], c=t['from'].format(c=v['city']) if v.get('city') else '')
    q = lambda x: html.escape(x, quote=True)
    h = tpl.replace('<head>', '<head>\n' + MARK, 1)
    h = re.sub(r'<title>.*?</title>', f'<title>{q(title)}</title>', h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{q(desc)}">', h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{q(title)}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{q(desc)}">', h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*"', rf'\g<1>{url}"', h, count=1)
    h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow">', h, count=1)
    h = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>\n?', '', h)
    alts = ''.join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{"" if k == "fr" else "/" + k}/{slug}">\n' for k in ('fr', 'de', 'it', 'en'))
    h = h.replace('</head>', f'<link rel="canonical" href="{url}">\n{alts}<link rel="alternate" hreflang="x-default" href="{SITE}/{slug}">\n' + vit_ld(v, l, url) + '</head>', 1)
    h = re.sub(r'(<div class="lang-menu">.*?</div>)', lambda m: re.sub(r'href="((?:/(?:de|it|en))?)/vitrine"', rf'href="\1/{slug}"', m.group(1)), h, count=1, flags=re.S)
    h = re.sub(r'<div id="v" aria-live="polite">.*?</div>\n', f'<div id="v" aria-live="polite" data-slug="{slug}">{vit_html(v, l)}</div>\n', h, count=1, flags=re.S)
    os.makedirs(os.path.dirname(os.path.join(ROOT, pre.strip('/'), slug + '.html')), exist_ok=True)
    wr(os.path.join(ROOT, pre.strip('/'), slug + '.html'), h)
print('vitrines :', len(GEN_VIT), 'fournisseurs, 4 langues')
PAGES = [f for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) if '/scripts/' not in f.replace(os.sep, '/')]

L = {'fr': {'zones': 'Livre : ', 'min': 'Minimum ', 'ht': ' HT', 'free': 'Livraison offerte dès ', 'cat': 'Voir le catalogue'},
     'de': {'zones': 'Liefert: ', 'min': 'Mindestbestellwert ', 'ht': ' exkl. MWST', 'free': 'Gratislieferung ab ', 'cat': 'Katalog ansehen'},
     'it': {'zones': 'Consegna: ', 'min': 'Minimo ', 'ht': ' IVA escl.', 'free': 'Consegna gratuita da ', 'cat': 'Vedere il catalogo'},
     'en': {'zones': 'Delivers: ', 'min': 'Minimum ', 'ht': ' excl. VAT', 'free': 'Free delivery from ', 'cat': 'See the catalogue'}}

def matches(s, cats, zone, npas, spec):
  if spec and spec not in (s.get('specs') or []): return False
  if cats and not any(k in norm(s.get('category')) for k in cats): return False
  if zone:
    zs = [norm(z) for z in (s.get('zones') or [])]; city = norm(zone).split(' et ')
    if zs and not any(any(c in z for c in city) or re.search(r'suisse romande|romandie|toute la suisse', z)
                      or any(d.startswith(n) for n in npas for d in re.sub(r'[^0-9 ]', ' ', z).split() if d) for z in zs): return False
  return True

def card(s, l):
  e = lambda x: html.escape(str(x or ''), quote=True)
  t = L[l]; meta = []
  if s.get('zones'): meta.append(t['zones'] + e(', '.join(s['zones'])))
  if s.get('minOrder'): meta.append(t['min'] + f"CHF {float(s['minOrder']):.0f}" + t['ht'])
  if s.get('freeFrom'): meta.append(t['free'] + f"CHF {float(s['freeFrom']):.0f}" + t['ht'])
  pre = '' if l == 'fr' else '/' + l
  href = f"{pre}/{e(s['slug'])}" if s.get('showcase') and s.get('slug') else None
  vb = f' <span class="vbadge" title="{VER[l][2].rstrip(" :")}">{VSVG}{VER[l][0]}</span>' if s.get('verified') else ''
  body = (f'<article class="dsup"><div class="dsup-cover"></div><div class="dsup-body"><div class="dsup-name"><span>{e(s.get("name"))}</span>{vb}</div>'
          + (f'<div class="dsup-cat">{e(s.get("category"))}</div>' if s.get('category') else '')
          + (f'<div class="dsup-meta">{"<br>".join(meta)}</div>' if meta else '')
          + (f'<div class="dsup-cat" style="text-decoration:underline">{t["cat"]}</div>' if href else '') + '</div></article>')
  return f'<a href="{href}" style="display:contents">{body}</a>' if href else body

def set_robots(s, val):
  if re.search(r'<meta name="robots" content="[^"]*">', s): return re.sub(r'<meta name="robots" content="[^"]*">', f'<meta name="robots" content="{val}">', s, count=1)
  return s.replace('</title>', f'</title><meta name="robots" content="{val}">', 1)

hidden = 0
for f in PAGES:
  s = o = rd(f)
  m = re.search(r'<div id="dir" class="dir"([^>]*)>(.*?)</div>\n', s, re.S)
  if not m: continue
  attrs = dict(re.findall(r'data-([a-z-]+)="([^"]*)"', m.group(1)))
  cats = [c for c in attrs.get('cat', '').split(',') if c]; zone = html.unescape(attrs.get('zone', '')); npas = [n for n in attrs.get('npa', '').split(',') if n]
  found = [x for x in sup if matches(x, cats, zone, npas, attrs.get('spec', ''))]
  l = lang_of(f)
  if found:
    s = s[:m.start(2)] + ''.join(card(x, l) for x in found) + s[m.end(2):]
  is_local = '/fournisseurs-restaurants/' in f.replace(os.sep, '/') and zone
  if is_local:
    if found: s = set_robots(s, 'index, follow')
    else: s = set_robots(s, 'noindex, follow'); hidden += 1
  if s != o: wr(f, s)
print('annuaire :', len(sup), 'fournisseurs publics,', hidden, 'pages de ville sans fournisseur hors de Google')

# --- 2. Réponses courtes : données structurées ---
HOME = {'fr': 'Accueil', 'de': 'Startseite', 'it': 'Home', 'en': 'Home'}
for f in PAGES:
  p = f.replace(os.sep, '/')
  if '/reponses/' not in p: continue
  s = rd(f)
  s = re.sub(r'<script type="application/ld\+json" data-gen="(?:ld|geo)">.*?</script>\n?', '', s, flags=re.S)
  l = lang_of(f); h1 = text(re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1))
  short = re.search(r'<div class="ans-short"><p class="ans-k">.*?</p><p>(.*?)</p>', s, re.S)
  hub = re.search(r'<a href="([^"]*/reponses)">([^<]*)</a></div>', s)
  home = SITE + '/' + ('' if l == 'fr' else l + '/')
  graph = [{'@type': 'BreadcrumbList', 'itemListElement': [
             {'@type': 'ListItem', 'position': 1, 'name': HOME[l], 'item': home},
             {'@type': 'ListItem', 'position': 2, 'name': text(hub.group(2)) if hub else 'Réponses', 'item': SITE + (hub.group(1) if hub else '/reponses')},
             {'@type': 'ListItem', 'position': 3, 'name': h1, 'item': url_of(f)}]}]
  if short:
    full = text(short.group(1)) + ' ' + ' '.join(text(x) for x in re.findall(r'<div class="art">(.*?)</div>', s, re.S))
    graph.append({'@type': 'FAQPage', 'inLanguage': l, 'mainEntity': [{'@type': 'Question', 'name': h1, 'acceptedAnswer': {'@type': 'Answer', 'text': full.strip()}}]})
  ld = '<script type="application/ld+json" data-gen="geo">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
  wr(f, s.replace('</head>', ld + '</head>', 1))


# --- 2 bis. Fiche entreprise pour Google et les assistants IA, sur l'accueil de chaque langue ---
ORGCFG = json.loads(rd(os.path.join(DATA, 'org.json'))) if os.path.exists(os.path.join(DATA, 'org.json')) else {}
ORG_FULL = {
  '@type': 'Organization', '@id': SITE + '/#organization', 'name': 'SoOrder', 'alternateName': 'Soorder', 'legalName': 'Soclic Group Sàrl', 'url': SITE + '/',
  'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/logo-carre.png', 'width': 512, 'height': 512}, 'image': SITE + '/assets/og-soorder.jpg',
  'description': 'Application suisse de commande B2B : les restaurants commandent chez tous leurs fournisseurs dans une seule application, les fournisseurs reçoivent, préparent, livrent et facturent ces commandes.',
  'taxID': 'CHE-430.016.769', 'identifier': {'@type': 'PropertyValue', 'propertyID': 'CH-UID', 'value': 'CHE-430.016.769'},
  'email': 'contact@soorder.ch', 'foundingLocation': {'@type': 'Place', 'name': 'Genève'},
  'address': {'@type': 'PostalAddress', 'streetAddress': 'Rue de la Navigation 1', 'postalCode': '1201', 'addressLocality': 'Genève', 'addressRegion': 'GE', 'addressCountry': 'CH'},
  'areaServed': {'@type': 'Country', 'name': 'Suisse'}, 'knowsLanguage': ['fr', 'de', 'it', 'en', 'pt', 'es'],
  'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'customer support', 'email': 'contact@soorder.ch', 'areaServed': 'CH', 'availableLanguage': ['French', 'German', 'Italian', 'English']}],
  'sameAs': [u for u in ORGCFG.get('sameAs', []) if u.startswith('https://')],
}
for l in ('fr', 'de', 'it', 'en', 'pt', 'es'):
  f = os.path.join(ROOT, 'index.html') if l == 'fr' else os.path.join(ROOT, l, 'index.html')
  if not os.path.exists(f): continue
  s = o = rd(f)
  done = False
  def upd(m):
    global done
    try: d = json.loads(m.group(2))
    except Exception: return m.group(0)
    g = d.get('@graph', [d])
    for i, x in enumerate(g):
      if x.get('@type') == 'Organization':
        g[i] = {**x, **ORG_FULL}; done = True
    if '@graph' in d: d['@graph'] = g
    elif g: d = g[0] | ({'@context': 'https://schema.org'} if '@context' not in g[0] else {})
    return m.group(1) + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'
  s = re.sub(r'(<script type="application/ld\+json"(?: data-gen="(?:org|ld)")?>)(.*?)</script>', upd, s, flags=re.S)
  if not done:
    s = re.sub(r'<script type="application/ld\+json" data-gen="org">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', '<script type="application/ld+json" data-gen="org">' + json.dumps({'@context': 'https://schema.org', '@graph': [ORG_FULL, {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'SoOrder', 'publisher': {'@id': SITE + '/#organization'}}]}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n</head>', 1)
  if s != o: wr(f, s)
print('fiche entreprise : accueil des 6 langues')

# --- 2 ter. Lettre mensuelle : formulaire d'inscription en bas de l'accueil et de la page restaurateurs, dans les 6 langues ---
from pages_content7 import NL_CSS, nl_box
NLM = ('<!-- soorder-lettre -->', '<!-- /soorder-lettre -->')
k = 0
for pre in ('', 'de', 'it', 'en', 'pt', 'es'):
  for name, src in (('index.html', 'accueil'), ('restaurateurs.html', 'restaurateurs')):
    f = os.path.join(ROOT, pre, name) if pre else os.path.join(ROOT, name)
    if not os.path.exists(f): continue
    s = o = rd(f); l = pre or 'fr'
    priv = f'/{pre}/confidentialite' if pre in ('de', 'it', 'en') else '/confidentialite'
    blk = NLM[0] + f'<section class="nl-sec">{nl_box(l, src, priv, "nlh")}</section><script src="/assets/lettre.js" defer></script>' + NLM[1]
    if NLM[0] in s: s = re.sub(re.escape(NLM[0]) + '.*?' + re.escape(NLM[1]), lambda m: blk, s, count=1, flags=re.S)
    else: s = s.replace('<footer class="foot"', blk + '\n<footer class="foot"', 1)
    css = '/*nl*/' + NL_CSS + '/*/nl*/'
    if '/*nl*/' in s: s = re.sub(r'/\*nl\*/.*?/\*/nl\*/', lambda m: css, s, count=1, flags=re.S)
    else: s = s.replace('</style>', css + '</style>', 1)
    if s != o: wr(f, s); k += 1
print('lettre mensuelle :', k, 'pages')

# --- 3. Pied de page : liens ajoutés à la colonne Aide ---
FOOTL = [('/questions-restaurateurs', ('Questions des restaurateurs', 'Fragen der Restaurants', 'Domande dei ristoratori', 'Restaurant questions')),
         ('/integrations', ('Intégrations et API', 'Integrationen und API', 'Integrazioni e API', 'Integrations and API')),
         ('/reponses', ('Réponses courtes', 'Kurze Antworten', 'Risposte brevi', 'Short answers')),
         ('/guide-excel', ('Guide Excel', 'Excel-Leitfaden', 'Guida Excel', 'Excel guide')),
         ('/calendrier-saison', ('Calendrier de saison', 'Saisonkalender', 'Calendario di stagione', 'Seasonal calendar')),
         ('/calendrier-restauration', ('Calendrier des fêtes', 'Kalender der Feiertage', 'Calendario delle feste', 'Holiday calendar')),
         ('/institutions', ('Institutions', 'Institutionen', 'Istituzioni', 'Institutions')),
         ('/livreurs', ('App livreur', 'Fahrer-App', 'App autisti', 'Driver app')),
         ('/application', ('Application', 'App', 'App', 'App')),
         ('/avant-apres', ('Avant et après', 'Vorher und nachher', 'Prima e dopo', 'Before and after')),
         ('/lettre', ('Lettre mensuelle', 'Monatsbrief', 'Lettera mensile', 'Monthly letter')),
         ('/aide', ('Centre d’aide', 'Hilfe-Center', 'Centro assistenza', 'Help centre'))]
LIX = {'fr': 0, 'de': 1, 'it': 2, 'en': 3}
n = 0
for f in PAGES:
  s = rd(f); l = lang_of(f)
  if re.search(r'<html lang="(pt|es)', s): continue  # pages portugaises et espagnoles : pied de page traduit par build_ptes.py
  m = re.search(r'<li><a href="(/(?:de|it|en)?/?ia)">[^<]*</a></li>', s)
  if not m: continue
  end = s.index('</ul>', m.end())
  p2 = '' if m.group(1) == '/ia' else m.group(1)[:-3]
  seg = s[m.start():end]
  add = ''.join(f'<li><a href="{p2}{path}">{labels[LIX[l]]}</a></li>' for path, labels in FOOTL if f'href="{p2}{path}"' not in seg)
  if add: wr(f, s[:end] + add + s[end:]); n += 1
print('pied de page :', n, 'pages')

# --- 4. Plan du site ---
PAGES = [f for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) if '/scripts/' not in f.replace(os.sep, '/')]
sm_path = os.path.join(ROOT, 'sitemap.xml'); sm = rd(sm_path)
old = dict(re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>', sm))
SKIP = re.compile(r'(/404|/google[0-9a-f]+|/hors-ligne|/merci|/vitrine|/[0-9a-f]{32})\.html$')
urls = {}
for f in sorted(PAGES):
  if SKIP.search(f.replace(os.sep, '/')): continue
  head = rd(f)[:6000]
  if re.search(r'<meta name="robots" content="[^"]*noindex', head): continue
  u = url_of(f); urls[u] = old.get(u, TODAY)
out = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls.items()) + '</urlset>\n'
wr(sm_path, out)
print('plan du site :', len(urls), 'pages (', len([u for u in urls if u not in old]), 'nouvelles,', len([u for u in old if u not in urls]), 'retirées )')

# --- 5. llms.txt et llms-full.txt ---
def meta(f):
  s = rd(f)
  t = re.search(r'<title>(.*?)</title>', s, re.S); d = re.search(r'<meta name="description" content="([^"]*)"', s)
  return html.unescape(t.group(1)).replace(' | Soorder', '').strip() if t else '', html.unescape(d.group(1)).strip() if d else ''
def fr(path): return os.path.join(ROOT, path.strip('/') + '.html') if path != '/' else os.path.join(ROOT, 'index.html')
def line(path):
  f = fr(path)
  if not os.path.exists(f) or SITE + (path if path != '/' else '/') not in urls: return ''
  t, d = meta(f)
  return f'- [{t}]({SITE}{path}): {d}\n'
GROUPS = [
  ('Pages principales', ['/', '/restaurateurs', '/fournisseurs', '/questions-restaurateurs', '/comment-ca-marche', '/demo', '/calculateur', '/comparatif', '/avant-apres', '/nouveautes', '/statut']),
  ('Réponses courtes', ['/reponses'] + sorted('/reponses/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'reponses', '*.html')))),
  ('Pour les fournisseurs', ['/devenir-fournisseur', '/questions-fournisseurs', '/crm-fournisseurs', '/integrations', '/ia', '/outils-fournisseurs', '/apercu-catalogue', '/fiduciaires', '/chaines-et-cuisines-centrales', '/metiers'] + sorted('/metiers/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'metiers', '*.html')))),
  ('Institutions et application', ['/institutions'] + sorted('/institutions/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'institutions', '*.html'))) + ['/livreurs', '/application']),
  ('Pages en allemand et en italien', ['/de/bestellsystem-gastro-lieferanten', '/de/bestell-app-gastronomie', '/it/sistema-ordini-fornitori-ristorazione', '/it/app-ordini-ristorante']),
  ('Trouver des fournisseurs', ['/annuaire', '/types-de-restaurant', '/fournisseurs-bio', '/fournisseurs-halal', '/fournisseurs-locaux', '/fournisseurs-sans-gluten', '/inviter-mon-fournisseur']),
  ('Ressources', ['/guide-excel', '/calendrier-saison', '/calendrier-restauration', '/modeles-gratuits', '/lettre', '/conseils-achats', '/blog', '/securite']),
  ('Centre d’aide', ['/aide'] + sorted('/aide/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'aide', '*.html')))),
  ('Glossaire', ['/glossaire'] + sorted('/glossaire/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'glossaire', '*.html')))),
  ('Programmes', ['/parrainage', '/ambassadeur']),
  ('Fournisseurs sur SoOrder', ['/' + x for x in sorted(GEN_VIT)]),
  ('Informations légales', ['/mentions-legales', '/confidentialite', '/cgu']),
]
llms = rd(os.path.join(ROOT, 'llms.txt'))
headpart = llms.split('\n## Pages')[0].rstrip() + '\n'
body = '\n## Pages\n'
for g, paths in GROUPS:
  ls = ''.join(line(p) for p in paths)
  if ls: body += f'\n### {g}\n\n' + ls
body += ('\n## Langues\n\nFrançais (par défaut), allemand (/de/), italien (/it/), anglais (/en/), et pour les pages principales portugais (/pt/) et espagnol (/es/). Les pages ont la même adresse précédée de la langue, par exemple https://soorder.ch/de/fournisseurs.\n'
         '\n## Texte complet\n\nLe texte des pages principales est réuni dans https://soorder.ch/llms-full.txt\n')
wr(os.path.join(ROOT, 'llms.txt'), headpart + body)

def md(f):
  s = rd(f)
  s = re.sub(r'<(script|style|svg|form|video)[^>]*>.*?</\1>', ' ', s, flags=re.S)
  a = s.find('</header>'); b = s.rfind('<footer')
  s = s[a + 9 if a >= 0 else 0: b if b > 0 else len(s)]
  s = re.sub(r'<h1[^>]*>(.*?)</h1>', lambda m: '\n# ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<h2[^>]*>(.*?)</h2>', lambda m: '\n## ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<h3[^>]*>(.*?)</h3>', lambda m: '\n### ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<(summary|dt)[^>]*>(.*?)</\1>', lambda m: '\n### ' + text(m.group(2)) + '\n', s, flags=re.S)
  s = re.sub(r'<li[^>]*>(.*?)</li>', lambda m: '\n- ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<(p|dd|td|th)[^>]*>(.*?)</\1>', lambda m: '\n' + text(m.group(2)) + '\n', s, flags=re.S)
  s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
  s = '\n'.join(re.sub(r'[ \t]+', ' ', x).strip() for x in s.split('\n'))
  return re.sub(r'\n{3,}', '\n\n', s).strip()
FULL = ['/restaurateurs', '/fournisseurs', '/comment-ca-marche', '/questions-fournisseurs', '/integrations', '/ia', '/securite', '/crm-fournisseurs', '/chaines-et-cuisines-centrales', '/fiduciaires', '/glossaire', '/avant-apres'] + GROUPS[1][1][1:]
full = '# SoOrder : texte complet des pages principales\n\n> ' + headpart.split('\n> ', 1)[1].split('\n', 1)[0] + '\n\nSource : https://soorder.ch, mis à jour le ' + TODAY + '.\n'
for p in FULL:
  f = fr(p)
  if os.path.exists(f): full += f'\n\n---\n\nAdresse : {SITE}{p}\n\n' + md(f)
wr(os.path.join(ROOT, 'llms-full.txt'), full + '\n')
print('llms.txt et llms-full.txt :', round(len(full) / 1024), 'Ko')

# --- 6. IndexNow ---
kp = os.path.join(DATA, 'indexnow_key.txt')
if not os.path.exists(kp): wr(kp, secrets.token_hex(16))
key = rd(kp).strip()
wr(os.path.join(ROOT, key + '.txt'), key)
print('IndexNow : clé', key)
