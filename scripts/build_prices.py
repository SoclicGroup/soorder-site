#!/usr/bin/env python3
"""Pages publiques « prix de gros » par produit (référencement) : les prix viennent en direct des vitrines publiques
des fournisseurs (assets/prix.js). Relancer après modification, puis toute la chaîne du README (build_geo.py garde ces pages
hors de Google tant qu'aucun fournisseur public n'affiche de prix pour le produit) :
  python3 scripts/build_prices.py && python3 scripts/build_seo.py && …"""
import html, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://soorder.ch'
TODAY = datetime.date.today().isoformat()

# slug, termes de recherche (noms d'articles), nom FR, DE, IT, EN
PRODUCTS = [
  ('tomates', ['tomate'], 'Tomates', 'Tomaten', 'Pomodori', 'Tomatoes'),
  ('salade', ['salade', 'laitue', 'batavia', 'lollo'], 'Salade', 'Salat', 'Insalata', 'Lettuce'),
  ('pommes-de-terre', ['pomme de terre', 'pommes de terre'], 'Pommes de terre', 'Kartoffeln', 'Patate', 'Potatoes'),
  ('oignons', ['oignon'], 'Oignons', 'Zwiebeln', 'Cipolle', 'Onions'),
  ('citrons', ['citron'], 'Citrons', 'Zitronen', 'Limoni', 'Lemons'),
  ('poulet', ['poulet'], 'Poulet', 'Poulet', 'Pollo', 'Chicken'),
  ('boeuf-hache', ['haché', 'hache'], 'Bœuf haché', 'Rinderhackfleisch', 'Carne macinata di manzo', 'Minced beef'),
  ('saumon', ['saumon'], 'Saumon', 'Lachs', 'Salmone', 'Salmon'),
  ('mozzarella', ['mozzarella'], 'Mozzarella', 'Mozzarella', 'Mozzarella', 'Mozzarella'),
  ('creme', ['crème', 'creme'], 'Crème', 'Rahm', 'Panna', 'Cream'),
  ('beurre', ['beurre'], 'Beurre', 'Butter', 'Burro', 'Butter'),
  ('oeufs', ['oeuf', 'œuf'], 'Œufs', 'Eier', 'Uova', 'Eggs'),
  ('farine', ['farine'], 'Farine', 'Mehl', 'Farina', 'Flour'),
  ('huile-olive', ['huile d’olive', "huile d'olive"], 'Huile d’olive', 'Olivenöl', 'Olio d’oliva', 'Olive oil'),
  ('biere', ['bière', 'biere'], 'Bière', 'Bier', 'Birra', 'Beer'),
]
T = {
  'fr': {'title': 'Prix de gros : {n} pour restaurants | SoOrder', 'h1': 'Prix de gros : {n}', 'idx_title': 'Prix de gros pour restaurants | SoOrder', 'idx_h1': 'Prix de gros pour restaurants',
         'desc': 'Prix HT des fournisseurs qui livrent les restaurants avec SoOrder à Genève et en Suisse romande, à jour en direct depuis leurs catalogues.',
         'pdesc': '{n} : prix HT des fournisseurs qui livrent les restaurants avec SoOrder à Genève et en Suisse romande, à jour en direct depuis leurs catalogues.',
         'intro': 'Ces prix viennent directement des catalogues publics des fournisseurs sur SoOrder. Ils sont hors TVA, par unité de vente, et changent dès qu’un fournisseur modifie son prix. Les prix négociés propres à chaque restaurant n’apparaissent pas ici.',
         'loading': 'Chargement des prix…', 'others': 'Autres produits', 'home': 'Accueil', 'prices': 'Prix de gros',
         'cta': 'Commandez à ces prix chez tous vos fournisseurs, depuis une seule application.', 'start': 'Commencer'},
  'de': {'title': 'Grosshandelspreise: {n} für Restaurants | SoOrder', 'h1': 'Grosshandelspreise: {n}', 'idx_title': 'Grosshandelspreise für Restaurants | SoOrder', 'idx_h1': 'Grosshandelspreise für Restaurants',
         'desc': 'Preise exkl. MWST der Lieferanten, die Restaurants in Genf und der Westschweiz mit SoOrder beliefern, live aus ihren Katalogen.',
         'pdesc': '{n}: Preise exkl. MWST der Lieferanten, die Restaurants in Genf und der Westschweiz mit SoOrder beliefern, live aus ihren Katalogen.',
         'intro': 'Diese Preise stammen direkt aus den öffentlichen Katalogen der Lieferanten auf SoOrder. Sie verstehen sich exkl. MWST pro Verkaufseinheit und ändern sich, sobald ein Lieferant seinen Preis anpasst. Ausgehandelte Preise einzelner Restaurants erscheinen hier nicht.',
         'loading': 'Preise werden geladen…', 'others': 'Weitere Produkte', 'home': 'Startseite', 'prices': 'Grosshandelspreise',
         'cta': 'Bestellen Sie zu diesen Preisen bei all Ihren Lieferanten, in einer einzigen App.', 'start': 'Loslegen'},
  'it': {'title': 'Prezzi all’ingrosso: {n} per ristoranti | SoOrder', 'h1': 'Prezzi all’ingrosso: {n}', 'idx_title': 'Prezzi all’ingrosso per ristoranti | SoOrder', 'idx_h1': 'Prezzi all’ingrosso per ristoranti',
         'desc': 'Prezzi IVA esclusa dei fornitori che riforniscono i ristoranti con SoOrder a Ginevra e nella Svizzera romanda, aggiornati in diretta dai loro cataloghi.',
         'pdesc': '{n}: prezzi IVA esclusa dei fornitori che riforniscono i ristoranti con SoOrder a Ginevra e nella Svizzera romanda, aggiornati in diretta dai loro cataloghi.',
         'intro': 'Questi prezzi vengono direttamente dai cataloghi pubblici dei fornitori su SoOrder. Sono IVA esclusa, per unità di vendita, e cambiano appena un fornitore modifica il suo prezzo. I prezzi negoziati propri di ogni ristorante non appaiono qui.',
         'loading': 'Caricamento dei prezzi…', 'others': 'Altri prodotti', 'home': 'Home', 'prices': 'Prezzi all’ingrosso',
         'cta': 'Ordinate a questi prezzi da tutti i vostri fornitori, da un’unica app.', 'start': 'Iniziare'},
  'en': {'title': 'Wholesale prices: {n} for restaurants | SoOrder', 'h1': 'Wholesale prices: {n}', 'idx_title': 'Wholesale prices for restaurants | SoOrder', 'idx_h1': 'Wholesale prices for restaurants',
         'desc': 'Prices excluding VAT from suppliers delivering to restaurants with SoOrder in Geneva and French-speaking Switzerland, live from their catalogues.',
         'pdesc': '{n}: prices excluding VAT from suppliers delivering to restaurants with SoOrder in Geneva and French-speaking Switzerland, live from their catalogues.',
         'intro': 'These prices come straight from the suppliers’ public catalogues on SoOrder. They exclude VAT, are per sales unit, and change as soon as a supplier updates a price. Prices negotiated by individual restaurants are not shown here.',
         'loading': 'Loading prices…', 'others': 'Other products', 'home': 'Home', 'prices': 'Wholesale prices',
         'cta': 'Order at these prices from all your suppliers, in a single app.', 'start': 'Get started'},
}

src = open(os.path.join(ROOT, 'scripts', 'modeles', 'annuaire.html'), encoding='utf-8').read()
HEAD = src[:src.index('<body>')]
body = src[src.index('<body>'):]
NAV = body[body.index('<header class="nav light">'):body.index('</header>') + len('</header>')]
FOOT = body[body.index('<footer class="foot">'):body.index('</footer>') + len('</footer>')]
STYLE = """
.pr-sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:8px 0 24px;max-width:640px}
.pr-sum div{border:1px solid #e7e9e8;border-radius:16px;padding:14px 16px}.pr-sum b{display:block;font-size:24px;font-weight:800}.pr-sum span{font-size:13px;color:#5f6661}
.pr-table{width:100%;border-collapse:collapse;font-size:15px}.pr-table th{text-align:left;font-size:13px;color:#5f6661;font-weight:600;padding:10px 8px;border-bottom:1px solid #e7e9e8}
.pr-table td{padding:12px 8px;border-bottom:1px solid #f0f2f1;vertical-align:top}.pr-table td.num{text-align:right;white-space:nowrap;font-weight:700}
.pr-table a{text-decoration:underline}.pr-note{font-size:13px;line-height:1.6;color:#5f6661;margin-top:12px;max-width:760px}
.seo-links{margin-top:48px;padding-top:32px;border-top:1px solid #e7e9e8}.seo-links h2{margin:0 0 14px;font-size:20px;font-weight:800}
.seo-links ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}.seo-links a{display:inline-block;padding:8px 14px;border:1px solid #e7e9e8;border-radius:999px;font-size:14px;font-weight:600;color:#3d4440}
.crumbs{font-size:14px;color:#5f6661;margin-top:24px}.crumbs a{color:#5f6661;text-decoration:underline}
@media (max-width:640px){.pr-sum{grid-template-columns:1fr}.pr-table .hide-s{display:none}}
"""
e = lambda s: html.escape(s, quote=True)

def _style_end(h):
  """Où ajouter les styles propres à la page : après les styles communs (ils doivent pouvoir les préciser),
  avant le bloc des petits écrans qui garde le dernier mot. Le premier <style> de la page ne contient que la police."""
  i = h.find('/* petits ecrans */')
  return i if i >= 0 else h.rindex('</style>', 0, h.index('</head>'))

def head(title, desc, url):
  i = _style_end(HEAD); h = HEAD[:i] + STYLE + HEAD[i:]
  h = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', h, count=1)
  h = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*"', lambda m: m.group(1) + e(desc) + '"', h)
  h = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*"', lambda m: m.group(1) + e(title) + '"', h)
  h = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="{url}"', h)
  h = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', h)
  return h.replace('</head>', f'<link rel="canonical" href="{url}">\n</head>')

def write(path, html_):
  os.makedirs(os.path.dirname(path), exist_ok=True)
  open(path, 'w', encoding='utf-8').write(html_)

urls = []
for L, i in (('fr', 2), ('de', 3), ('it', 4), ('en', 5)):
  t = T[L]; pre = '' if L == 'fr' else '/' + L
  base_dir = os.path.join(ROOT, 'prix-fournisseurs') if L == 'fr' else os.path.join(ROOT, L, 'prix-fournisseurs')
  links = ''.join(f'<li><a href="{pre}/prix-fournisseurs/{p[0]}">{e(p[i])}</a></li>' for p in PRODUCTS)
  for p in PRODUCTS:
    name = p[i]; url = f'{SITE}{pre}/prix-fournisseurs/{p[0]}'
    out = head(t['title'].format(n=name), t['pdesc'].format(n=name), url)
    out += '<body>\n<div class="s">\n<section class="pg">\n<div class="wrap">\n' + NAV + '\n'
    out += f'<div class="crumbs"><a href="{pre}/">{t["home"]}</a> / <a href="{pre}/prix-fournisseurs/">{t["prices"]}</a> / {e(name)}</div>\n'
    out += f'<div class="pg-head">\n<h1>{e(t["h1"].format(n=name))}</h1>\n<p>{e(t["desc"])}</p>\n</div>\n'
    out += f'<div id="prices" data-terms="{e("|".join(p[1]))}" aria-live="polite"><p class="dir-empty">{t["loading"]}</p></div>\n'
    out += f'<p class="pr-note">{e(t["intro"])}</p>\n'
    out += f'<div class="dir-cta"><p>{e(t["cta"])}</p><a href="https://pro.soorder.ch/#/inscription" class="btn-black">{t["start"]}</a></div>\n'
    out += f'<div class="seo-links"><h2>{t["others"]}</h2><ul>{links}</ul></div>\n'
    out += '</div>\n</section>\n' + FOOT + '\n</div>\n<script src="/assets/i18n.js" defer></script>\n<script src="/assets/prix.js" defer></script>\n</body>\n</html>\n'
    write(os.path.join(base_dir, p[0] + '.html'), out); urls.append(f'{pre}/prix-fournisseurs/{p[0]}')
  url = f'{SITE}{pre}/prix-fournisseurs/'
  out = head(t['idx_title'], t['desc'], url) + '<body>\n<div class="s">\n<section class="pg">\n<div class="wrap">\n' + NAV + '\n'
  out += f'<div class="pg-head">\n<h1>{e(t["idx_h1"])}</h1>\n<p>{e(t["desc"])}</p>\n</div>\n<p class="pr-note">{e(t["intro"])}</p>\n'
  out += f'<div class="seo-links" style="border-top:0;margin-top:20px;padding-top:0"><ul>{links}</ul></div>\n'
  out += '</div>\n</section>\n' + FOOT + '\n</div>\n</body>\n</html>\n'
  write(os.path.join(base_dir, 'index.html'), out); urls.append(f'{pre}/prix-fournisseurs/')

sm_path = os.path.join(ROOT, 'sitemap.xml'); sm = open(sm_path, encoding='utf-8').read()
old = dict(re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>', sm))
sm = re.sub(r'\s*<url><loc>https://soorder\.ch(/(de|it|en))?/prix-fournisseurs/[^<]*</loc><lastmod>[^<]+</lastmod></url>', '', sm)
sm = sm.replace('</urlset>', ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{old.get(SITE + u, TODAY)}</lastmod></url>\n' for u in urls) + '</urlset>')
open(sm_path, 'w', encoding='utf-8').write(sm)
print(len(urls), 'pages de prix')
