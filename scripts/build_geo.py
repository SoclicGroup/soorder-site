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
text = lambda s: re.sub(r' (?=[,.)…])', '', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)))).strip()
norm = lambda s: unicodedata.normalize('NFD', str(s or '').lower()).encode('ascii', 'ignore').decode()
def lang_of(f):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
  return rel.split('/')[0] if rel.split('/')[0] in ('de', 'it', 'en', 'pt', 'es') else 'fr'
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
       'it': ('Verificato', 'Fornitore verificato', 'Azienda iscritta al registro di commercio: '), 'en': ('Verified', 'Verified supplier', 'Company in the commercial register: '),
       'pt': ('Verificado', 'Fornecedor verificado', 'Empresa inscrita no registo comercial: '), 'es': ('Verificado', 'Proveedor verificado', 'Empresa inscrita en el registro mercantil: ')}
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
RESERVED = {'de', 'it', 'en', 'pt', 'es', 'assets', 'scripts', 'modeles', 'metiers', 'reponses', 'conseils', 'type-restaurant', 'fournisseurs-restaurants', 'prix-fournisseurs', 'vitrine', 'index', 'sitemap', 'robots', 'llms', 'glossaire', 'institutions', 'lettre', 'avant-apres', 'aide'}
def vit_ok(slug):
  if not re.match(r'^[a-z0-9][a-z0-9-]{1,79}$', slug) or slug in RESERVED: return False
  f = os.path.join(ROOT, slug + '.html')
  return not os.path.exists(f) or MARK in rd(f)
GEN_VIT = {slug for slug in vit if vit_ok(slug)}
# Pages des fournisseurs qui ne sont plus publics : retirées
VLANGS = ('fr', 'de', 'it', 'en', 'pt', 'es')
for l in VLANGS:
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
for l in VLANGS:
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
    alts = ''.join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{"" if k == "fr" else "/" + k}/{slug}">\n' for k in VLANGS)
    h = h.replace('</head>', f'<link rel="canonical" href="{url}">\n{alts}<link rel="alternate" hreflang="x-default" href="{SITE}/{slug}">\n' + vit_ld(v, l, url) + '</head>', 1)
    h = re.sub(r'(<div class="(?:lang-menu|burger-langs)">.*?</div>)', lambda m: re.sub(r'href="((?:/(?:de|it|en|pt|es))?)/vitrine"', rf'href="\1/{slug}"', m.group(1)), h, flags=re.S)
    h = re.sub(r'<div id="v" aria-live="polite">.*?</div>\n', f'<div id="v" aria-live="polite" data-slug="{slug}">{vit_html(v, l)}</div>\n', h, count=1, flags=re.S)
    os.makedirs(os.path.dirname(os.path.join(ROOT, pre.strip('/'), slug + '.html')), exist_ok=True)
    wr(os.path.join(ROOT, pre.strip('/'), slug + '.html'), h)
print('vitrines :', len(GEN_VIT), 'fournisseurs, 6 langues')
PAGES = [f for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) if '/scripts/' not in f.replace(os.sep, '/')]

L = {'fr': {'zones': 'Livre : ', 'min': 'Minimum ', 'ht': ' HT', 'free': 'Livraison offerte dès ', 'cat': 'Voir le catalogue'},
     'de': {'zones': 'Liefert: ', 'min': 'Mindestbestellwert ', 'ht': ' exkl. MWST', 'free': 'Gratislieferung ab ', 'cat': 'Katalog ansehen'},
     'it': {'zones': 'Consegna: ', 'min': 'Minimo ', 'ht': ' IVA escl.', 'free': 'Consegna gratuita da ', 'cat': 'Vedere il catalogo'},
     'en': {'zones': 'Delivers: ', 'min': 'Minimum ', 'ht': ' excl. VAT', 'free': 'Free delivery from ', 'cat': 'See the catalogue'},
     'pt': {'zones': 'Entrega: ', 'min': 'Mínimo ', 'ht': ' sem IVA', 'free': 'Entrega grátis a partir de ', 'cat': 'Ver o catálogo'},
     'es': {'zones': 'Entrega: ', 'min': 'Mínimo ', 'ht': ' sin IVA', 'free': 'Entrega gratuita desde ', 'cat': 'Ver el catálogo'}}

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
    s = re.sub(r'<section class="gd-dir" hidden data-h="([^"]*)">', r'<section class="gd-dir"><h2>\1</h2>', s, count=1)  # guides : la partie devient visible
  is_local = '/fournisseurs-restaurants/' in f.replace(os.sep, '/') and zone
  if is_local:
    if found: s = set_robots(s, 'index, follow')
    else: s = set_robots(s, 'noindex, follow'); hidden += 1
  if s != o: wr(f, s)
print('annuaire :', len(sup), 'fournisseurs publics,', hidden, 'pages de ville sans fournisseur hors de Google')

# --- 1 bis. Pages « prix de gros » : hors de Google tant qu'aucun fournisseur public n'affiche de prix pour le produit ---
# (une page « Aucun prix publié pour ce produit » n'a rien à faire dans les résultats ; elle y revient seule dès qu'un prix existe)
priced = [norm(p.get('name')) for v in (vit or {}).values() for p in (v.get('products') or []) if p.get('price') is not None]
pr_hidden = pr_total = 0
for f in PAGES:
  if '/prix-fournisseurs/' not in f.replace(os.sep, '/'): continue
  s = o = rd(f); pr_total += 1
  m = re.search(r'<div id="prices" data-terms="([^"]*)"', s)
  ok = any(norm(html.unescape(t)) in n for t in m.group(1).split('|') if t for n in priced) if m else bool(priced)
  s = set_robots(s, 'index, follow' if ok else 'noindex, follow')
  if not ok: pr_hidden += 1
  if s != o: wr(f, s)
print('prix de gros :', pr_total - pr_hidden, 'pages avec des prix,', pr_hidden, 'sans prix hors de Google')

# --- 2. Réponses courtes : données structurées ---
HOME = {'fr': 'Accueil', 'de': 'Startseite', 'it': 'Home', 'en': 'Home', 'pt': 'Início', 'es': 'Inicio'}
for f in PAGES:
  p = f.replace(os.sep, '/')
  if '/reponses/' not in p: continue
  s = rd(f)
  if '<!-- soorder-guide -->' in s[:400]: continue  # guides : données écrites par build_guides.py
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
  '@type': 'Organization', '@id': SITE + '/#organization', 'name': 'SoOrder', 'alternateName': ['So Order', 'Sorder'], 'legalName': 'Soclic Group Sàrl', 'url': SITE + '/',
  'logo': {'@type': 'ImageObject', 'url': SITE + '/assets/logo-carre.png', 'width': 512, 'height': 512}, 'image': SITE + '/assets/og-soorder.jpg',
  'description': 'Application suisse de commande B2B : les restaurants commandent chez tous leurs fournisseurs dans une seule application, les fournisseurs reçoivent, préparent, livrent et facturent ces commandes.',
  'taxID': 'CHE-430.016.769', 'identifier': {'@type': 'PropertyValue', 'propertyID': 'CH-UID', 'value': 'CHE-430.016.769'},
  'email': 'contact@soorder.ch', 'foundingLocation': {'@type': 'Place', 'name': 'Genève'},
  'address': {'@type': 'PostalAddress', 'streetAddress': 'Rue de la Navigation 1', 'postalCode': '1201', 'addressLocality': 'Genève', 'addressRegion': 'GE', 'addressCountry': 'CH'},
  'areaServed': {'@type': 'Country', 'name': 'Suisse'}, 'knowsLanguage': ['fr', 'de', 'it', 'en', 'pt', 'es'],
  'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'customer support', 'email': 'contact@soorder.ch', 'areaServed': 'CH', 'availableLanguage': ['French', 'German', 'Italian', 'English', 'Portuguese', 'Spanish']}],
  'sameAs': [u for u in ORGCFG.get('sameAs', []) if u.startswith('https://')],
}
# L'application : mêmes faits dans les six langues (liens des magasins, prix, langues, fonctions)
APPL = json.loads(rd(os.path.join(DATA, 'app_links.json'))) if os.path.exists(os.path.join(DATA, 'app_links.json')) else {}
TOUTES = ['fr-CH', 'de-CH', 'it-CH', 'en', 'pt', 'es']
FONCTIONS = {
  'fr': ['Commander chez tous ses fournisseurs dans une seule application', 'Commander par e-mail chez un fournisseur qui n’utilise pas SoOrder', 'Prix négociés, heure limite et minimum de commande affichés', 'Suivi des livraisons, factures et avoirs', 'Bon de préparation, application livreur et QR-facture pour les fournisseurs', 'Export comptable, API et webhook'],
  'de': ['Bei allen Lieferanten in einer einzigen App bestellen', 'Per E-Mail bei Lieferanten ohne SoOrder bestellen', 'Verhandelte Preise, Bestellschluss und Mindestbestellwert sichtbar', 'Lieferungen, Rechnungen und Gutschriften verfolgen', 'Rüstschein, Fahrer-App und QR-Rechnung für Lieferanten', 'Buchhaltungsexport, API und Webhook'],
  'it': ['Ordinare da tutti i fornitori con un’unica app', 'Ordinare per e-mail da un fornitore che non usa SoOrder', 'Prezzi negoziati, orario limite e ordine minimo in vista', 'Consegne, fatture e note di credito seguite', 'Lista di preparazione, app autista e fattura QR per i fornitori', 'Esportazione contabile, API e webhook'],
  'en': ['Order from all your suppliers in one app', 'Order by e-mail from a supplier that does not use SoOrder', 'Negotiated prices, cut-off times and minimum orders shown', 'Track deliveries, invoices and credit notes', 'Picking list, driver app and QR-bill for suppliers', 'Accounting export, API and webhook'],
  'pt': ['Encomendar a todos os fornecedores numa só app', 'Encomendar por e-mail a um fornecedor que não usa a SoOrder', 'Preços negociados, hora limite e encomenda mínima visíveis', 'Entregas, faturas e notas de crédito acompanhadas', 'Lista de preparação, app do estafeta e fatura QR para fornecedores', 'Exportação contabilística, API e webhook'],
  'es': ['Pedir a todos los proveedores en una sola app', 'Pedir por e-mail a un proveedor que no usa SoOrder', 'Precios negociados, hora límite y pedido mínimo a la vista', 'Entregas, facturas y abonos con seguimiento', 'Hoja de preparación, app del repartidor y factura QR para proveedores', 'Exportación contable, API y webhook'],
}
OFFRES = {'fr': ('Restaurants', 'Fournisseurs'), 'de': ('Restaurants', 'Lieferanten'), 'it': ('Ristoranti', 'Fornitori'), 'en': ('Restaurants', 'Suppliers'), 'pt': ('Restaurantes', 'Fornecedores'), 'es': ('Restaurantes', 'Proveedores')}
def fiche_app(l, d):
  R, F = OFFRES[l]; magasins = [APPL[k] for k in ('ios', 'android') if APPL.get(k)]
  offre = lambda n, x: {'@type': 'Offer', 'name': n, 'price': str(x), 'priceCurrency': 'CHF', 'url': SITE + ('/' if l == 'fr' else f'/{l}/') + '#tarifs', 'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': str(x), 'priceCurrency': 'CHF', 'unitText': 'MONTH', 'valueAddedTaxIncluded': False}}
  return {'@type': 'SoftwareApplication', '@id': SITE + '/#app', 'name': 'SoOrder', 'url': SITE + '/', 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'iOS, Android, Web', 'description': d, 'inLanguage': TOUTES,
          'featureList': FONCTIONS[l], 'image': SITE + '/assets/og-soorder.jpg', **({'installUrl': magasins, 'sameAs': magasins} if magasins else {}), 'publisher': {'@id': SITE + '/#organization'}, 'countriesSupported': 'CH',
          'offers': [offre(R, 29), offre(F + ', Essentiel', 119), offre(F + ', Pro', 275), offre(F + ', Entreprise', 719)]}
for l in ('fr', 'de', 'it', 'en', 'pt', 'es'):
  f = os.path.join(ROOT, 'index.html') if l == 'fr' else os.path.join(ROOT, l, 'index.html')
  if not os.path.exists(f): continue
  s = o = rd(f)
  titre = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)); desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1)); app = False
  done = False
  def upd(m):
    global done, app
    try: d = json.loads(m.group(2))
    except Exception: return m.group(0)
    g = d.get('@graph', [d])
    for i, x in enumerate(g):
      if x.get('@type') == 'Organization':
        g[i] = {**x, **ORG_FULL}; done = True
      if x.get('@type') == 'WebSite': g[i] = {**x, 'inLanguage': TOUTES, 'alternateName': ['So Order', 'Sorder', 'soorder.ch']}
      if x.get('@type') == 'WebPage': g[i] = {**x, 'name': titre, 'description': desc, 'about': {'@id': SITE + '/#app'}}
      if x.get('@type') == 'SoftwareApplication': g[i] = fiche_app(l, desc); app = True
    if '@graph' in d: d['@graph'] = g
    elif g: d = g[0] | ({'@context': 'https://schema.org'} if '@context' not in g[0] else {})
    return m.group(1) + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'
  s = re.sub(r'(<script type="application/ld\+json"(?: data-gen="(?:org|ld)")?>)(.*?)</script>', upd, s, flags=re.S)
  if not done or not app:
    s = re.sub(r'<script type="application/ld\+json" data-gen="org">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', '<script type="application/ld+json" data-gen="org">' + json.dumps({'@context': 'https://schema.org', '@graph': ([] if done and 'data-gen="org"' not in o else [ORG_FULL, {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'SoOrder', 'alternateName': ['So Order', 'Sorder', 'soorder.ch'], 'inLanguage': TOUTES, 'publisher': {'@id': SITE + '/#organization'}}]) + ([] if app else [fiche_app(l, desc)])}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n</head>', 1)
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
    priv = f'/{pre}/confidentialite' if pre in ('de', 'it', 'en', 'pt', 'es') else '/confidentialite'
    blk = NLM[0] + f'<section class="nl-sec">{nl_box(l, src, priv, "nlh")}</section><script src="/assets/lettre.js" defer></script>' + NLM[1]
    if NLM[0] in s: s = re.sub(re.escape(NLM[0]) + '.*?' + re.escape(NLM[1]), lambda m: blk, s, count=1, flags=re.S)
    else: s = s.replace('<footer class="foot"', blk + '\n<footer class="foot"', 1)
    css = '/*nl*/' + NL_CSS + '/*/nl*/'
    if '/*nl*/' in s: s = re.sub(r'/\*nl\*/.*?/\*/nl\*/', lambda m: css, s, count=1, flags=re.S)
    else: s = s.replace('</style>', css + '</style>', 1)
    if s != o: wr(f, s); k += 1
print('lettre mensuelle :', k, 'pages')

# --- 3. Pied de page : construit en entier par scripts/build_coherence.py (liens, colonnes, six langues) ---

# --- 4. Plan du site ---
# Quelles pages Google doit garder : règle dans indexation.py (robots, versions de langue)
import indexation
indexation.appliquer()
PAGES = [f for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) if '/scripts/' not in f.replace(os.sep, '/')]
sm_path = os.path.join(ROOT, 'sitemap.xml'); sm = rd(sm_path)
old = dict(re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>', sm))
SKIP = re.compile(r'(/404|/google[0-9a-f]+|/hors-ligne|/merci|/vitrine|/[0-9a-f]{32})\.html$')
# Date de chaque page : celle du dernier vrai changement de texte (empreintes dans scripts/data/pages.json), pour que Google puisse s'y fier
import hashlib
def empreinte(s):
  t = ' '.join(re.findall(r'<title>(.*?)</title>', s, re.S)[:1] + re.findall(r'<meta name="description" content="([^"]*)"', s)[:1])
  a = s.find('</header>'); b = s.find('<footer class="foot"'); c = s[a if a > 0 else 0: b if b > 0 else len(s)]
  c = re.sub(r'<(script|style|svg)\b.*?</\1>|<!--.*?-->', ' ', c, flags=re.S)
  return hashlib.sha256(re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', t + ' ' + c)).replace('\u00a0', '')).encode()).hexdigest()[:12]
PJ = os.path.join(DATA, 'pages.json'); connu = json.loads(rd(PJ)) if os.path.exists(PJ) else {}
urls = {}; pages = {}
for f in sorted(PAGES):
  if SKIP.search(f.replace(os.sep, '/')): continue
  s = rd(f)
  if re.search(r'<meta name="robots" content="[^"]*noindex', s[:6000]) or 'location.replace(' in s[:1200]: continue  # hors de Google, ou ancienne adresse redirigée
  u = url_of(f); e = empreinte(s); h, d = connu.get(u, ('', ''))
  urls[u] = d if h == e else TODAY; pages[u] = [e, urls[u]]
wr(PJ, json.dumps(pages, ensure_ascii=False, indent=0, sort_keys=True))
out = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls.items()) + '</urlset>\n'
wr(sm_path, out)
print('plan du site :', len(urls), 'pages (', len([u for u in urls if u not in old]), 'nouvelles,', len([u for u in old if u not in urls]), 'retirées )')

# --- 5. llms.txt et llms-full.txt ---
def meta(f):
  s = rd(f)
  t = re.search(r'<title>(.*?)</title>', s, re.S); d = re.search(r'<meta name="description" content="([^"]*)"', s)
  return html.unescape(t.group(1)).replace(' | SoOrder', '').strip() if t else '', html.unescape(d.group(1)).strip() if d else ''
def fr(path): return os.path.join(ROOT, path.strip('/') + ('/index.html' if path.endswith('/') and path != '/' else '.html')) if path != '/' else os.path.join(ROOT, 'index.html')
def line(path):
  f = fr(path)
  if not os.path.exists(f) or SITE + (path if path != '/' else '/') not in urls: return ''
  t, d = meta(f)
  return f'- [{t}]({SITE}{path}): {d}\n'
GROUPS = [
  ('Pages principales', ['/', '/a-propos', '/restaurateurs', '/fournisseurs', '/questions-restaurateurs', '/comment-ca-marche', '/calculateur', '/comparatif', '/avant-apres', '/nouveautes', '/statut']),
  ('Réponses courtes', ['/reponses'] + sorted('/reponses/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'reponses', '*.html')))),
  ('Pour les fournisseurs', ['/devenir-fournisseur', '/questions-fournisseurs', '/crm-fournisseurs', '/integrations', '/ia', '/outils-fournisseurs', '/apercu-catalogue', '/fiduciaires', '/chaines-et-cuisines-centrales', '/metiers'] + sorted('/metiers/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'metiers', '*.html')))),
  ('Institutions et application', ['/institutions'] + sorted('/institutions/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'institutions', '*.html'))) + ['/livreurs', '/application']),
  ('Trouver des fournisseurs en Suisse, par catégorie', ['/annuaire'] + sorted('/fournisseurs-restaurants/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'fournisseurs-restaurants', '*.html'))) + ['/fournisseurs-bio', '/fournisseurs-halal', '/fournisseurs-locaux', '/fournisseurs-sans-gluten', '/types-de-restaurant', '/inviter-mon-fournisseur']),
  ('Guides achats', ['/conseils-achats'] + sorted('/conseils/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'conseils', '*.html')))),
  ('Deutsch', ['/de/', '/de/a-propos', '/de/restaurateurs', '/de/fournisseurs', '/de/bestell-app-gastronomie', '/de/bestellsystem-gastro-lieferanten', '/de/annuaire', '/de/conseils/application-commande-fournisseurs', '/de/conseils/reduire-couts-achats-restaurant', '/de/conseils/controle-reception-marchandises', '/de/calendrier-saison', '/de/glossaire/escompte', '/de/glossaire/food-cost', '/de/glossaire']),
  ('Italiano', ['/it/', '/it/a-propos', '/it/annuaire', '/it/app-ordini-ristorante', '/it/sistema-ordini-fornitori-ristorazione', '/it/calendrier-saison']),
  ('English', ['/en/', '/en/a-propos', '/en/restaurateurs', '/en/fournisseurs', '/en/annuaire', '/en/conseils/application-commande-fournisseurs', '/en/calendrier-saison']),
  ('Ressources', ['/guide-excel', '/calendrier-saison', '/calendrier-restauration', '/modeles-gratuits', '/lettre', '/blog', '/securite']),
  ('Centre d’aide', ['/aide'] + sorted('/aide/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'aide', '*.html')))),
  ('Glossaire', ['/glossaire'] + sorted('/glossaire/' + os.path.basename(x)[:-5] for x in glob.glob(os.path.join(ROOT, 'glossaire', '*.html')))),
  ('Pour les marques', ['/marques']),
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
  s = re.sub(r'<(script|style|svg|form|video|aside)[^>]*>.*?</\1>', ' ', s, flags=re.S)
  s = re.sub(r'<nav class="crumbs".*?</nav>|<div class="gd-voir">.*?</div></div>|<div class="gd-fin">.*?</div></div>|<div class="calc gd-calc".*?</div></div></div>|<ul class="gd-cartes">.*?</ul>', ' ', s, flags=re.S)
  s = re.sub(r'<tr[^>]*>(.*?)</tr>', lambda m: '<p>' + ' | '.join(text(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', m.group(1), re.S)) + '</p>', s, flags=re.S)
  a = s.find('</header>'); b = s.rfind('<footer')
  s = s[a + 9 if a >= 0 else 0: b if b > 0 else len(s)]
  s = re.sub(r'<h1[^>]*>(.*?)</h1>', lambda m: '\n# ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<h2[^>]*>(.*?)</h2>', lambda m: '\n## ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<h3[^>]*>(.*?)</h3>', lambda m: '\n### ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<(summary|dt)[^>]*>(.*?)</\1>', lambda m: '\n### ' + text(m.group(2)) + '\n', s, flags=re.S)
  s = re.sub(r'<li[^>]*>(.*?)</li>', lambda m: '\n- ' + text(m.group(1)) + '\n', s, flags=re.S)
  s = re.sub(r'<(p|dd|td|th)[^>]*>(.*?)</\1>', lambda m: '\n' + text(m.group(2)) + '\n', s, flags=re.S)
  s = html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\u00a0', ' ')  # texte brut pour les IA : espaces ordinaires
  s = '\n'.join(re.sub(r'[ \t]+', ' ', x).strip() for x in s.split('\n'))
  return re.sub(r'\n{3,}', '\n\n', s).strip()
FULL = ['/a-propos', '/restaurateurs', '/questions-restaurateurs', '/fournisseurs', '/comment-ca-marche', '/questions-fournisseurs', '/integrations', '/ia', '/securite', '/crm-fournisseurs', '/chaines-et-cuisines-centrales', '/fiduciaires', '/marques', '/glossaire', '/avant-apres'] + GROUPS[1][1][1:] + [p for g, L in GROUPS if g in ('Trouver des fournisseurs en Suisse, par catégorie', 'Guides achats') for p in L if SITE + p in urls]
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
