#!/usr/bin/env python3
"""Pages d'annuaire pour le référencement : par ville, par catégorie, et catégorie par ville.
Relancer après modification : python3 scripts/build_seo.py (depuis la racine du site)."""
import html, json, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'fournisseurs-restaurants')
SITE = 'https://soorder.ch'
TODAY = datetime.date.today().isoformat()

CITIES = [
  # slug, nom, « à … », NPA (préfixes), texte propre à la ville
  ('geneve', 'Genève', 'à Genève', ['12'], 'Entre les livraisons du matin en Vieille-Ville, les restaurants des Pâquis et les brasseries de Plainpalais, les créneaux sont serrés et le stationnement difficile. Un fournisseur qui annonce son heure d’arrivée et livre par la bonne entrée fait gagner un temps précieux en cuisine.'),
  ('lausanne', 'Lausanne', 'à Lausanne', ['100', '101'], 'Lausanne compte une forte densité de restaurants entre le Flon, Ouchy et la Cité, avec des rues en pente et des accès livraison limités. Regrouper ses achats chez des fournisseurs qui livrent tôt évite de bloquer le service.'),
  ('carouge', 'Carouge', 'à Carouge', ['1227'], 'À Carouge, beaucoup d’établissements sont de petites cuisines avec peu de stockage. Des livraisons plus fréquentes et en plus petites quantités, commandées la veille au soir, limitent les pertes.'),
  ('nyon', 'Nyon', 'à Nyon', ['126'], 'Sur la Côte, entre Nyon, Gland et Rolle, les fournisseurs genevois et vaudois se croisent. Comparer leurs minimums de commande et leurs jours de passage aide à choisir qui livre quoi.'),
  ('montreux-vevey', 'Montreux et Vevey', 'à Montreux et Vevey', ['180', '181', '182'], 'Sur la Riviera, l’activité varie beaucoup avec les saisons et les festivals. Des fournisseurs capables d’ajuster les volumes d’une semaine à l’autre sont un atout.'),
  ('fribourg', 'Fribourg', 'à Fribourg', ['17'], 'Ville bilingue, Fribourg mêle fournisseurs romands et alémaniques. Un catalogue clair, avec les prix et les conditions écrits noir sur blanc, évite les malentendus.'),
  ('neuchatel', 'Neuchâtel', 'à Neuchâtel', ['20'], 'Autour du lac de Neuchâtel, les distances entre fournisseurs et restaurants sont plus grandes. Les jours de livraison fixes comptent autant que les prix.'),
  ('sion', 'Sion', 'à Sion', ['19'], 'En Valais, les producteurs locaux sont proches : fruits, vins, fromages et viande séchée. Les combiner avec un grossiste pour le reste est courant.'),
  ('yverdon', 'Yverdon-les-Bains', 'à Yverdon-les-Bains', ['140'], 'Au carrefour du Nord vaudois, Yverdon est livrée aussi bien depuis Lausanne que depuis Neuchâtel. Comparer les jours de passage et les minimums de commande de chaque fournisseur évite d’attendre une livraison qui ne vient que deux fois par semaine.'),
  ('morges', 'Morges', 'à Morges', ['1110'], 'Entre Lausanne et la Côte, Morges vit au rythme des terrasses en été et des caveaux viticoles alentour. Des fournisseurs qui livrent les vins de la région et les produits frais sur la même tournée simplifient la semaine.'),
  ('la-chaux-de-fonds', 'La Chaux-de-Fonds', 'à La Chaux-de-Fonds', ['230'], 'À mille mètres d’altitude, les hivers sont longs et la route peut retarder les camions. Des livraisons annoncées à l’avance et des fournisseurs qui préviennent en cas de retard comptent autant que les prix.'),
  ('bienne', 'Bienne', 'à Bienne', ['250'], 'Ville bilingue au pied du Jura, Bienne travaille avec des fournisseurs romands comme alémaniques. Un catalogue et des factures lisibles dans les deux langues facilitent le travail de toute l’équipe.'),
  ('delemont', 'Delémont', 'à Delémont', ['280'], 'Dans le Jura, les restaurants sont plus dispersés et les tournées plus longues. Regrouper ses achats chez moins de fournisseurs, avec des jours de livraison fixes, réduit les frais de livraison.'),
  ('martigny', 'Martigny', 'à Martigny', ['192'], 'Porte d’entrée vers les stations, Martigny voit son activité changer entre l’hiver et l’été. Des fournisseurs qui suivent les pics de la saison, et des commandes habituelles faciles à ajuster, évitent les ruptures.'),
  ('bulle', 'Bulle', 'à Bulle', ['163'], 'En Gruyère, fromages, crème et viande viennent souvent de producteurs tout proches. Les commander au même endroit que le reste de ses achats garde une vue claire sur les dépenses du mois.'),
]
CATS = [
  # slug, nom, « de … », mots-clés (catégorie du fournisseur), conseils, FAQ
  ('fruits-et-legumes', 'Fruits et légumes', 'de fruits et légumes', ['fruit', 'legume', 'primeur', 'maraich'],
   ['Le calibre et la catégorie indiqués sur le catalogue, pour comparer à prix égal.', 'L’origine et la saison : un produit suisse de saison coûte souvent moins cher et tient mieux.', 'La possibilité de remplacer un article en rupture par un équivalent, plutôt que de recevoir une ligne vide.', 'La reprise des produits abîmés à la livraison, avec avoir immédiat.'],
   [('À quelle heure commander pour être livré le lendemain ?', 'La plupart des primeurs prennent les commandes jusqu’en fin d’après-midi pour une livraison le lendemain matin. L’heure limite de chaque fournisseur est affichée dans SoOrder.'),
    ('Comment éviter les pertes sur les produits frais ?', 'Commander plus souvent en plus petites quantités, en s’aidant de ses habitudes de commande : SoOrder propose les quantités que vous prenez d’habitude ce jour de la semaine.')]),
  ('boucherie', 'Boucherie et charcuterie', 'de viande et charcuterie', ['bouch', 'viande', 'charcut', 'volaille'],
   ['La traçabilité : origine des animaux et numéro de lot sur chaque livraison.', 'La température à la livraison, notée par le livreur.', 'Les découpes et conditionnements proposés, sous vide ou non.', 'Un rappel de produit rapide et ciblé si un lot pose problème.'],
   [('Comment suivre la traçabilité de la viande reçue ?', 'Avec SoOrder, le fournisseur peut noter le lot de chaque article livré. En cas de rappel, seuls les restaurants livrés avec ce lot sont prévenus, et vous confirmez le retrait dans l’app.'),
    ('Peut-on négocier des prix par client ?', 'Oui : chaque fournisseur peut fixer vos propres prix ou une remise. Ils s’appliquent automatiquement à vos commandes.')]),
  ('poissonnerie', 'Poissonnerie', 'de poisson et fruits de mer', ['poisson', 'maree', 'fruits de mer', 'crustac'],
   ['La fraîcheur annoncée : date de pêche ou d’arrivage.', 'La chaîne du froid jusqu’à votre porte.', 'Les arrivages du jour, souvent publiés le matin même.', 'Des quantités au kilo précises, avec ajustement du prix au poids réel.'],
   [('Comment être prévenu des arrivages ?', 'Suivez le fournisseur dans SoOrder : ses promotions et arrivages vous sont notifiés.'),
    ('Que faire si un produit livré ne convient pas ?', 'Signalez-le depuis l’app avec une photo, ou rendez-le au livreur : l’avoir est déduit de votre prochaine commande.')]),
  ('boulangerie', 'Boulangerie et pâtisserie', 'de pain et pâtisserie', ['boulang', 'patiss', 'pain', 'viennois'],
   ['Les heures de livraison très matinales.', 'La reprise des invendus, et à quel pourcentage.', 'Les commandes récurrentes qui se répètent toutes seules.', 'Les produits surgelés à cuire sur place, en complément.'],
   [('Les invendus de pain sont-ils repris ?', 'Certains boulangers reprennent une partie des invendus. Dans SoOrder, le livreur les note à son passage et l’avoir se crée tout seul.'),
    ('Peut-on commander la même chose chaque jour sans y penser ?', 'Oui : une commande habituelle peut partir automatiquement les jours choisis, modifiable jusqu’à l’heure limite.')]),
  ('boissons', 'Boissons', 'de boissons', ['boisson', 'vin', 'biere', 'spiritu', 'cave', 'eau', 'cafe'],
   ['Les consignes des bouteilles et des fûts, et leur suivi.', 'Les remises par volume, par palier de quantité.', 'Les vins locaux et les accords avec votre carte.', 'Le délai de livraison des références moins courantes.'],
   [('Comment suivre les consignes de bouteilles et de fûts ?', 'SoOrder garde le compte des consignes livrées et rendues pour chaque fournisseur.'),
    ('Les prix baissent-ils avec la quantité ?', 'Beaucoup de fournisseurs ont des prix par palier : le bon prix s’applique automatiquement selon la quantité commandée.')]),
  ('produits-laitiers', 'Produits laitiers et fromages', 'de produits laitiers et fromages', ['lait', 'fromag', 'cremer', 'laitier'],
   ['Les dates limites des produits livrés.', 'Les fromages suisses AOP et leur affinage.', 'Les formats adaptés à la restauration.', 'La température à la livraison.'],
   [('Comment être sûr des dates limites ?', 'Le fournisseur peut noter le lot et la date limite de chaque article. Vous les retrouvez dans le détail de la commande.'),
    ('Peut-on commander chez plusieurs crémiers ?', 'Oui : un seul panier, et chaque fournisseur reçoit sa propre commande.')]),
  ('epicerie', 'Épicerie et produits secs', 'd’épicerie', ['epicer', 'sec', 'grossiste', 'condiment', 'huile'],
   ['Les grands conditionnements et leur prix au kilo.', 'Le minimum de commande et la livraison offerte.', 'Les produits sans gluten ou bio, et les allergènes indiqués.', 'La facture mensuelle unique plutôt qu’une facture par livraison.'],
   [('Comment réduire le nombre de factures ?', 'Un relevé mensuel regroupe vos livraisons, avec un seul paiement par QR-facture.'),
    ('Les allergènes sont-ils indiqués ?', 'Oui : chaque article peut porter ses allergènes, visibles avant de commander.')]),
]
PAIRS = [(c, k) for c in ('geneve', 'lausanne') for k in [x[0] for x in CATS]]

head_src = open(os.path.join(ROOT, 'annuaire.html'), encoding='utf-8').read()
def _style_end(h):
  """Où ajouter les styles propres à la page : après les styles communs (ils doivent pouvoir les préciser),
  avant le bloc des petits écrans qui garde le dernier mot. Le premier <style> de la page ne contient que la police."""
  i = h.find('/* petits ecrans */')
  return i if i >= 0 else h.rindex('</style>', 0, h.index('</head>'))
HEAD_END = _style_end(head_src)
STYLE_ADD = """
.seo-intro{max-width:760px;font-size:17px;line-height:1.75;color:#3d4440;margin:0 0 30px}
.seo-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;margin-top:56px;padding-top:40px;border-top:1px solid #e7e9e8}
.seo-grid h2{margin:0 0 16px;font-size:26px;font-weight:800;letter-spacing:-.02em}
.seo-list{margin:0;padding:0 0 0 20px;font-size:16px;line-height:1.7;color:#3d4440}
.seo-list li+li{margin-top:8px}
.seo-faq h3{margin:0 0 6px;font-size:17px;font-weight:700}
.seo-faq p{margin:0 0 20px;font-size:16px;line-height:1.7;color:#3d4440}
.seo-links{margin-top:48px;padding-top:32px;border-top:1px solid #e7e9e8}
.seo-links h2{margin:0 0 14px;font-size:20px;font-weight:800}
.seo-links ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.seo-links a{display:inline-block;padding:8px 14px;border:1px solid #e7e9e8;border-radius:999px;font-size:14px;font-weight:600;color:#3d4440}
.seo-links a:hover{border-color:#000;color:#000}
.crumbs{font-size:14px;color:#5f6661;margin-top:24px}.crumbs a{color:#5f6661;text-decoration:underline}
@media (max-width:860px){.seo-grid{grid-template-columns:minmax(0,1fr)}}
"""
body_src = head_src[head_src.index('<body>'):]
NAV = body_src[body_src.index('<header class="nav light">'):body_src.index('</header>') + len('</header>')]
FOOT = body_src[body_src.index('<footer class="foot">'):body_src.index('</footer>') + len('</footer>')]

def e(s): return html.escape(s, quote=True)
def head(title, desc, url):
  h = head_src[:HEAD_END] + STYLE_ADD + head_src[HEAD_END:head_src.index('<body>')]
  old_t = re.search(r'<title>.*?</title>', h).group(0)
  h = h.replace(old_t, f'<title>{e(title)}</title>')
  h = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*"', lambda m: m.group(1) + e(desc) + '"', h)
  h = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*"', lambda m: m.group(1) + e(title) + '"', h)
  h = h.replace('content="https://soorder.ch/annuaire.html"', f'content="{url}"')
  h = h.replace('<meta name="referrer"', f'<link rel="canonical" href="{url}">\n<meta name="referrer"', 1)
  return h.replace('</head>', '').rstrip() + '\n'

def page(slug, title, h1, desc, intro, cat, city, advice, faq, crumbs, links, L='fr', T=None):
  pre = '' if L == 'fr' else '/' + L
  url = f'{SITE}{pre}/fournisseurs-restaurants/{slug}'
  ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(crumbs)]}]
  if faq: ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
  data = ''
  if cat: data += f' data-cat="{e(",".join(cat[3]))}" data-cat-name="{e(cat[1].lower())}"'
  if city: data += f' data-zone="{e(city[1])}" data-npa="{e(",".join(city[3]))}"'
  crumb_html = ' / '.join(f'<a href="{u}">{e(n)}</a>' if i < len(crumbs) - 1 else e(n) for i, (n, u) in enumerate(crumbs))
  t = T or {'loading': 'Chargement des fournisseurs…', 'are_sup': 'Vous êtes fournisseur ?', 'join': 'Rejoindre SoOrder', 'create': 'Créer mon compte', 'look': 'Ce qu’il faut regarder', 'faq': 'Questions fréquentes'}
  out = head(title, desc, url)
  out += ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
  out += '</head>\n<body>\n<div class="s">\n<section class="pg">\n<div class="wrap">\n' + NAV + '\n'
  out += f'<div class="crumbs">{crumb_html}</div>\n<div class="pg-head">\n<h1>{e(h1)}</h1>\n<p>{e(desc)}</p>\n</div>\n'
  out += f'<p class="seo-intro">{e(intro)}</p>\n'
  out += f'<div id="dir" class="dir" aria-live="polite"{data}><p class="dir-empty">{t["loading"]}</p></div>\n'
  out += f'<div class="dir-cta"><p>{t["are_sup"]}</p><a href="{pre}/fournisseurs" class="btn-line">{t["join"]}</a><a href="https://pro.soorder.ch/#/inscription?type=fournisseur" class="btn-black">{t["create"]}</a></div>\n'
  out += f'<div class="seo-grid">\n<div>\n<h2>{t["look"]}</h2>\n<ul class="seo-list">' + ''.join(f'<li>{e(a)}</li>' for a in advice) + '</ul>\n</div>\n'
  out += f'<div class="seo-faq">\n<h2>{t["faq"]}</h2>\n' + ''.join(f'<h3>{e(q)}</h3>\n<p>{e(a)}</p>\n' for q, a in faq) + '</div>\n</div>\n'
  for tt, ls in links:
    out += f'<div class="seo-links"><h2>{e(tt)}</h2><ul>' + ''.join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in ls) + '</ul></div>\n'
  out += '</div>\n</section>\n' + FOOT + '\n</div>\n<script src="/assets/annuaire.js" defer></script>\n</body>\n</html>\n'
  d = os.path.join(ROOT, L, 'fournisseurs-restaurants') if L != 'fr' else OUT
  os.makedirs(d, exist_ok=True)
  open(os.path.join(d, slug + '.html'), 'w', encoding='utf-8').write(out)
  return pre + '/fournisseurs-restaurants/' + slug

GEN_ADVICE = ['Le minimum de commande et le seuil de livraison offerte.', 'L’heure limite pour être livré le lendemain, et les jours de passage.', 'Les prix affichés hors TVA, et vos éventuels prix négociés.', 'Le délai de paiement et la facture mensuelle unique.']
GEN_FAQ = [('Combien coûte SoOrder pour un restaurant ?', 'Les tarifs sont indiqués sur la page d’accueil de soorder.ch. Vous commandez ensuite chez tous vos fournisseurs depuis une seule application.'),
           ('Mon fournisseur actuel n’est pas sur SoOrder, que faire ?', 'Invitez-le depuis l’app : il reçoit un lien pour créer son compte et mettre en ligne son catalogue.')]
urls = []
FR_T = {
  'home': 'Accueil', 'dir': 'Annuaire', 'gen_advice': GEN_ADVICE, 'gen_faq': GEN_FAQ,
  'city_title': lambda c: f'Fournisseurs pour restaurants {c} | Soorder', 'city_h1': lambda c: f'Fournisseurs pour restaurants {c}',
  'city_desc': lambda c: f'Grossistes et producteurs qui livrent les restaurants {c} : fruits et légumes, viande, poisson, boulangerie, boissons. Comparez et commandez chez tous en une seule application.',
  'by_cat_in': lambda c: 'Par catégorie ' + c, 'by_cat': 'Par catégorie', 'other_cities': 'Autres villes', 'by_city': 'Par ville', 'other_cats': 'Autres catégories',
  'other_cats_in': lambda c: f'Autres catégories {c}',
  'cat_title': lambda k: f'Fournisseurs {k} pour restaurants | Soorder', 'cat_h1': lambda k: f'Fournisseurs {k} pour restaurants',
  'cat_desc': lambda k: f'Les fournisseurs {k} qui livrent les restaurants en Suisse romande. Catalogue, prix, minimum de commande et livraison, réunis au même endroit.',
  'cat_intro': lambda k: f'Pour un restaurant, bien choisir ses fournisseurs {k} joue sur la qualité de la carte comme sur la marge. Voici ceux qui livrent avec SoOrder, et les points à vérifier avant de passer commande.',
  'cat_in_city': lambda name, c: f'{name} {c}',
  'pair_title': lambda name, c: f'{name} pour restaurants {c} | Soorder', 'pair_h1': lambda k, c: f'Fournisseurs {k} {c}',
  'pair_desc': lambda k, c: f'Les fournisseurs {k} qui livrent les restaurants {c}, avec leurs conditions de livraison. Commandez en ligne, recevez vos factures au même endroit.',
  'pair_more': lambda name: f'Côté {name.lower()}, voici ce qui compte le plus.',
}

def build(L):
  import seo_i18n as I
  T = FR_T if L == 'fr' else I.TPL[L]
  pre = '' if L == 'fr' else '/' + L
  def cn(c): return (c[1], c[2], c[4]) if L == 'fr' else I.CITY[L][c[0]]
  def kn(k): return (k[1], k[2], k[4], k[5]) if L == 'fr' else I.CAT[L][k[0]]
  R = lambda s: f'{pre}/fournisseurs-restaurants/{s}'
  city_links = [(cn(c)[0], R(c[0])) for c in CITIES]
  cat_links = [(kn(k)[0], R(k[0])) for k in CATS]
  base = [(T['home'], pre + '/'), (T['dir'], pre + '/annuaire')]
  for c in CITIES:
    name, at, txt = cn(c)
    urls.append(page(c[0], T['city_title'](at), T['city_h1'](at), T['city_desc'](at), txt, None, c, T['gen_advice'], T['gen_faq'], base + [(name, R(c[0]))],
      [(T['by_cat_in'](at), [(kn(k)[0], R(f'{k[0]}-{c[0]}')) for k in CATS] if c[0] in ('geneve', 'lausanne') else cat_links), (T['other_cities'], [l for l in city_links if l[1] != R(c[0])])], L, T if L != 'fr' else None))
  for k in CATS:
    name, comp, adv, faq = kn(k)
    urls.append(page(k[0], T['cat_title'](comp), T['cat_h1'](comp), T['cat_desc'](comp), T['cat_intro'](comp), k, None, adv, faq, base + [(name, R(k[0]))],
      [(T['by_city'], [(T['cat_in_city'](name, cn(c)[1]), R(f'{k[0]}-{c[0]}')) if c[0] in ('geneve', 'lausanne') else (cn(c)[0], R(c[0])) for c in CITIES]), (T['other_cats'], [l for l in cat_links if l[1] != R(k[0])])], L, T if L != 'fr' else None))
  for cs, ks in PAIRS:
    c = next(x for x in CITIES if x[0] == cs); k = next(x for x in CATS if x[0] == ks)
    cname, at, txt = cn(c); kname, comp, adv, faq = kn(k)
    urls.append(page(f'{ks}-{cs}', T['pair_title'](kname, at), T['pair_h1'](comp, at), T['pair_desc'](comp, at), txt + ' ' + T['pair_more'](kname), k, c, adv, faq + T['gen_faq'][:1],
      base + [(cname, R(c[0])), (kname, R(f'{ks}-{cs}'))],
      [(T['other_cats_in'](at), [(kn(x)[0], R(f'{x[0]}-{cs}')) for x in CATS if x[0] != ks]), (T['other_cities'], [(cn(x)[0], R(x[0])) for x in CITIES if x[0] != cs])], L, T if L != 'fr' else None))

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for L in ('fr', 'de', 'it', 'en'): build(L)

# Page d'entrée de l'annuaire par ville et catégorie, et plan du site
sm_path = os.path.join(ROOT, 'sitemap.xml'); sm = open(sm_path, encoding='utf-8').read()
old = dict(re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>', sm))  # la date d'une page déjà listée ne change pas à chaque génération
sm = re.sub(r'\s*<url><loc>https://soorder\.ch(/(de|it|en))?/fournisseurs-restaurants/[^<]+</loc><lastmod>[^<]+</lastmod></url>', '', sm)
sm = sm.replace('</urlset>', ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{old.get(SITE + u, TODAY)}</lastmod></url>\n' for u in urls) + '</urlset>')
open(sm_path, 'w', encoding='utf-8').write(sm)
print(len(urls), 'pages (fr, de, it, en)')
