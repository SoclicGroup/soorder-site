#!/usr/bin/env python3
"""Pages calculateur et comparatif, construites avec l'en-tête et le pied de page de l'annuaire.
Relancer après modification, puis la traduction : python3 scripts/build_pages.py && python3 scripts/build_i18n.py"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'annuaire.html'), encoding='utf-8').read()
HEAD_END = src.index('</style>')
body = src[src.index('<body>'):]
NAV = body[body.index('<header class="nav light">'):body.index('</header>') + len('</header>')]
FOOT = body[body.index('<footer class="foot">'):body.index('</footer>') + len('</footer>')]
TAIL = body[body.index('</footer>') + len('</footer>'):]
TAIL = re.sub(r'<script src="/assets/(?:annuaire|i18n)\.js"[^>]*></script>\n?', '', TAIL)

STYLE = """
.pg-wrap{max-width:980px}
.calc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;margin-top:10px}
.calc label{display:block;font-size:15px;font-weight:600;margin:0 0 6px}
.calc .hint{display:block;font-size:13px;color:#5f6661;font-weight:400;margin-top:2px}
.calc input{box-sizing:border-box;width:100%;height:48px;border:1.5px solid #e7e9e8;border-radius:12px;padding:0 14px;font:inherit;font-size:17px;margin-bottom:18px}
.calc input:focus{outline:none;border-color:#000}
.calc-out{background:#0b0f0d;color:#fff;border-radius:20px;padding:30px;align-self:start;position:sticky;top:100px}
.calc-out h2{margin:0 0 18px;font-size:20px;font-weight:800}
.calc-big{font-size:48px;font-weight:800;letter-spacing:-.03em;line-height:1;color:#00d782}
.calc-row{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-top:1px solid rgba(255,255,255,.15);font-size:16px}
.calc-row b{font-variant-numeric:tabular-nums}
.calc-note{font-size:13px;line-height:1.6;color:#b9c2bd;margin:18px 0 0}
.vs-table{width:100%;border-collapse:collapse;margin-top:10px;font-size:16px}
.vs-table th,.vs-table td{text-align:left;vertical-align:top;padding:14px 12px;border-bottom:1px solid #e7e9e8;line-height:1.55}
.vs-table thead th{font-size:14px;color:#5f6661;font-weight:700;border-bottom:2px solid #000}
.vs-table td:first-child{font-weight:700;width:24%}
.vs-table td:last-child{background:#f3fbf7}
.vs-good{margin-top:40px;padding:26px 28px;border:1px solid #e7e9e8;border-radius:18px}
.vs-good h2{margin:0 0 10px;font-size:22px;font-weight:800}
.vs-good p{margin:0;font-size:16px;line-height:1.7;color:#3d4440}
.pg-cta{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:44px;padding-top:30px;border-top:1px solid #e7e9e8}
.pg-cta p{margin:0 12px 0 0;font-size:18px;font-weight:700}
.ty-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin-top:10px}
.ty-card{display:block;padding:24px 24px 22px;border:1px solid #e7e9e8;border-radius:18px;color:inherit;text-decoration:none;transition:border-color .15s}
.ty-card:hover,.ty-card:focus-visible{border-color:#000}
.ty-card h2{margin:0 0 8px;font-size:21px;font-weight:800}
.ty-card p{margin:0;font-size:15px;line-height:1.6;color:#5f6661}
.ty-cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px;margin-top:8px}
.ty-cols h2{margin:0 0 12px;font-size:19px;font-weight:800}
.ty-cols ul{margin:0;padding-left:18px;font-size:16px;line-height:1.7;color:#3d4440}
.ty-cols .ty-us{background:#f3fbf7;border-radius:16px;padding:20px 22px}
.ty-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.ty-links a{padding:9px 14px;border:1px solid #e7e9e8;border-radius:999px;font-size:15px;color:inherit;text-decoration:none}
.ty-links a:hover{border-color:#000}
.ty-sub{margin:46px 0 0;font-size:22px;font-weight:800}
.gl-list{margin:0;max-width:760px}
.gl-item{padding:22px 0;border-top:1px solid #e7e9e8;scroll-margin-top:100px}
.gl-item dt{font-size:21px;font-weight:800;margin:0 0 8px}
.gl-item dd{margin:0;font-size:16px;line-height:1.7;color:#3d4440}
.gl-item dd p{margin:0}
.gl-item dd p+p{margin-top:8px;color:#5f6661}
.gl-toc{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 30px;max-width:760px}
.gl-toc a{font-size:14px;padding:6px 11px;border-radius:999px;background:#f3f5f4;color:inherit;text-decoration:none}
.gl-toc a:hover{background:#e7e9e8}
.sec-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 40px;max-width:900px}
.sec-list h2{margin:0 0 8px;font-size:20px;font-weight:800}
.sec-list p{margin:0;font-size:16px;line-height:1.7;color:#3d4440}
.who{width:100%;border-collapse:collapse;margin-top:8px;font-size:15px}
.who th,.who td{text-align:left;vertical-align:top;padding:13px 12px;border-bottom:1px solid #e7e9e8;line-height:1.55}
.who thead th{font-size:14px;color:#5f6661;font-weight:700;border-bottom:2px solid #000}
.who td:first-child{font-weight:700;width:18%}
@media (max-width:860px){.ty-cols,.sec-list{grid-template-columns:minmax(0,1fr)}.who thead{display:none}.who tr{display:block;border-bottom:1px solid #e7e9e8;padding:8px 0}.who td{display:block;border:0;padding:4px 0;width:auto}.who td:first-child{width:auto}}
@media (max-width:860px){.calc{grid-template-columns:minmax(0,1fr)}.calc-out{position:static}.vs-table td:first-child{width:auto}.vs-table thead{display:none}.vs-table tr{display:block;border-bottom:1px solid #e7e9e8;padding:8px 0}.vs-table td{display:block;border:0;padding:6px 0}.vs-table td:last-child{padding:8px 10px;border-radius:10px}}
"""

def head(title, desc, path):
  h = src[:HEAD_END] + STYLE + src[HEAD_END:src.index('<body>')]
  h = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', h, count=1, flags=re.S)
  h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc, quote=True)}">', h, count=1)
  h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title, quote=True)}">', h, count=1)
  h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc, quote=True)}">', h, count=1)
  h = re.sub(r'(<meta property="og:url" content=")[^"]*"', rf'\1https://soorder.ch{path}"', h, count=1)
  h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://soorder.ch{path}">', h, count=1)
  h = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', h, flags=re.S)
  return h

def page(path, title, desc, main, scripts=''):
  out = head(title, desc, path) + '<body>\n' + NAV + '\n<section class="pg"><div class="wrap pg-wrap">\n' + main + '\n</div>\n</section>\n' + FOOT + scripts + TAIL
  open(os.path.join(ROOT, path.strip('/') + '.html'), 'w', encoding='utf-8').write(out)

CTA = '<div class="pg-cta"><p>Prêt à essayer ?</p><a href="/fournisseurs" class="btn-line">Découvrir SoOrder</a><a href="https://pro.soorder.ch/#/inscription" class="btn-black">Créer mon compte</a></div>'

def field(i, label, hint, value, step='1'):
  return f'<label for="{i}">{label}<span class="hint">{hint}</span></label><input id="{i}" type="number" inputmode="decimal" min="0" step="{step}" value="{value}">'

calc = f"""<div class="pg-head">
<h1>Combien de temps gagneriez-vous ?</h1>
<p>Calculateur pour fournisseurs et grossistes. Entrez vos propres chiffres : le calcul reste dans votre navigateur, rien n’est envoyé.</p>
</div>
<div class="calc">
<form id="calc">
{field('c-orders', 'Commandes reçues par jour', 'Par téléphone, WhatsApp, e-mail ou papier', 25)}
{field('c-min', 'Minutes de saisie par commande', 'Écouter, recopier, vérifier les prix, préparer le bon', 4, '0.5')}
{field('c-days', 'Jours de livraison par mois', 'En général entre 20 et 26', 22)}
{field('c-errors', 'Erreurs de commande par mois', 'Mauvais article, mauvaise quantité, commande oubliée', 6)}
{field('c-errcost', 'Coût moyen d’une erreur (CHF)', 'Livraison en plus, marchandise perdue, avoir', 40)}
{field('c-remind', 'Heures de relance des factures par mois', 'Appels et e-mails aux clients en retard', 4, '0.5')}
{field('c-rate', 'Coût horaire de la personne qui saisit (CHF)', 'Salaire et charges', 40)}
</form>
<div class="calc-out" aria-live="polite">
<h2>Votre estimation par mois</h2>
<div class="calc-big"><span id="r-hours">0</span> h</div>
<p style="margin:6px 0 18px;color:#b9c2bd">de travail administratif en moins</p>
<div class="calc-row"><span>Saisie des commandes</span><b><span id="r-entry">0</span> h</b></div>
<div class="calc-row"><span>Relances de factures</span><b><span id="r-remind">0</span> h</b></div>
<div class="calc-row"><span>Valeur du temps gagné</span><b>CHF <span id="r-time">0</span></b></div>
<div class="calc-row"><span>Erreurs évitées</span><b>CHF <span id="r-err">0</span></b></div>
<div class="calc-row"><span>Total estimé par mois</span><b>CHF <span id="r-total">0</span></b></div>
<p class="calc-note">Hypothèses prudentes : 80 % du temps de saisie disparaît (le client commande lui-même dans son catalogue), les relances automatiques remplacent 75 % des relances à la main, et la moitié des erreurs est évitée. C’est une estimation à partir de vos chiffres, pas une promesse.</p>
</div>
</div>
{CTA}"""
page('/calculateur', 'Calculateur de temps gagné pour fournisseurs | Soorder', 'Estimez les heures et l’argent que votre entreprise de distribution gagne chaque mois avec la commande en ligne de SoOrder, à partir de vos propres chiffres.', calc, '\n<script src="/assets/calculateur.js" defer></script>')

ROWS = [
  ('Prise de commande', 'Messages, appels et photos de listes à relire et recopier, souvent le soir.', 'Le client commande lui-même dans votre catalogue, à ses prix. La commande arrive prête à préparer.'),
  ('Erreurs', 'Un mot mal lu, une quantité oubliée, une commande perdue dans une conversation.', 'Les articles, unités et quantités sont choisis dans le catalogue. Rien à recopier.'),
  ('Prix et disponibilité', 'Le client ne voit pas vos prix ni les ruptures. Il faut répondre aux questions une à une.', 'Prix par client, promotions, ruptures et heures limites visibles avant de commander.'),
  ('Heure limite', 'Les commandes tardives arrivent quand même, et il faut rappeler.', 'L’heure limite est affichée, par fournisseur et par article, et la date de livraison suit.'),
  ('Préparation', 'Le bon est réécrit à la main ou imprimé depuis le téléphone.', 'Liste de préparation par emplacement, contrôle au scan, étiquettes colis.'),
  ('Livraison', 'Le client appelle pour savoir quand le livreur arrive.', 'Heure d’arrivée annoncée, preuve de livraison avec photo ou signature, retard annoncé aux clients suivants.'),
  ('Réclamations', 'Discussion au téléphone, avoir noté sur un papier.', 'Signalement avec photo depuis l’app, avoir créé et déduit de la commande suivante.'),
  ('Factures et paiements', 'Factures faites à part, relances à la main.', 'Facture QR suisse créée à la livraison, relances automatiques, rapprochement bancaire.'),
  ('Consignes', 'Caisses et fûts comptés de mémoire, litiges en fin d’année.', 'Consignes comptées à chaque livraison et facturées automatiquement.'),
  ('Traçabilité et froid', 'Lots et températures notés sur un cahier, quand ils le sont.', 'Lot noté sur chaque livraison, relevés de température, rappel de produit ciblé.'),
  ('Coût', 'Gratuit, mais le temps passé ne se voit pas.', 'Un abonnement mensuel, sans engagement. Le temps gagné se mesure avec notre calculateur.'),
]
cmp = """<div class="pg-head">
<h1>SoOrder ou WhatsApp et papier ?</h1>
<p>Beaucoup de fournisseurs et de restaurants travaillent très bien par téléphone et WhatsApp. Voici, concrètement, ce qui change au quotidien avec SoOrder.</p>
</div>
<table class="vs-table">
<thead><tr><th>Au quotidien</th><th>WhatsApp, téléphone et papier</th><th>Avec SoOrder</th></tr></thead>
<tbody>
""" + '\n'.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in ROWS) + """
</tbody>
</table>
<div class="vs-good">
<h2>Ce que WhatsApp fait bien</h2>
<p>C’est gratuit, tout le monde l’a déjà, et c’est rapide pour une question ou un imprévu. SoOrder garde ce côté direct : la messagerie avec vos clients est intégrée, et un client qui préfère écrire par WhatsApp ou SMS peut continuer, sa commande est reprise dans SoOrder.</p>
</div>
<p style="margin:26px 0 0;font-size:16px"><a href="/calculateur" style="text-decoration:underline">Calculez le temps que vous gagneriez</a></p>
""" + CTA
page('/comparatif', 'SoOrder ou WhatsApp et papier : ce qui change | Soorder', 'Comparatif honnête entre la prise de commande par WhatsApp, téléphone et papier et la commande en ligne avec SoOrder, pour les fournisseurs et les restaurants.', cmp)

# --- Types de restaurant, glossaire, sécurité (contenu dans pages_content.py, quatre langues) ---
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages_content import UI, TYPES, CAT_NAMES, GLOSSARY, SECURITY
gen = []  # lignes fr|de|it|en pour build_i18n.py
def tr(key_fn):
  vals = [key_fn(l) for l in ('fr', 'de', 'it', 'en')]
  if vals[0] != vals[1] or vals[0] != vals[3]: gen.append('|'.join(vals))
  return vals[0]
u = lambda k: tr(lambda l: UI[l][k])
CTA2 = lambda: f'<div class="pg-cta"><p>{u("cta")}</p><a href="https://pro.soorder.ch/#/inscription" class="btn-black">{u("start")}</a></div>'
os.makedirs(os.path.join(ROOT, 'type-restaurant'), exist_ok=True)
cards = []
for slug, cats, c in TYPES:
  name = tr(lambda l: c[l][0]); intro = tr(lambda l: c[l][1])
  cards.append(f'<a class="ty-card" href="/type-restaurant/{slug}"><h2>{name}</h2><p>{intro}</p></a>')
  col = lambda k, cls='': f'<div{cls}><h2>{u(k)}</h2><ul>' + ''.join(f'<li>{tr(lambda l, i=i: c[l][{"buy": 2, "watch": 3, "help": 4}[k]][i])}</li>' for i in range(len(c["fr"][{"buy": 2, "watch": 3, "help": 4}[k]]))) + '</ul></div>'
  links = ''.join(f'<a href="/fournisseurs-restaurants/{k}">{tr(lambda l, k=k: CAT_NAMES[l][k])}</a>' for k in cats)
  others = ''.join(f'<a href="/type-restaurant/{s2}">{tr(lambda l, c2=c2: c2[l][0])}</a>' for s2, _, c2 in TYPES if s2 != slug)
  main = (f'<div class="pg-head"><h1>{name}</h1><p>{intro}</p></div>\n<div class="ty-cols">{col("buy")}{col("watch")}{col("help", " class=\"ty-us\"")}</div>\n'
          f'<h2 class="ty-sub">{u("see")}</h2><div class="ty-links">{links}</div>\n<h2 class="ty-sub">{u("others")}</h2><div class="ty-links">{others}<a href="/types-de-restaurant">{u("types_h1")}</a></div>\n' + CTA2())
  page(f'/type-restaurant/{slug}', name + ' : ' + tr(lambda l: {'fr': 'fournisseurs et commandes', 'de': 'Lieferanten und Bestellungen', 'it': 'fornitori e ordini', 'en': 'suppliers and ordering'}[l]) + ' | Soorder', intro, main)
  gen.append(name + ' : fournisseurs et commandes|' + c['de'][0] + ': Lieferanten und Bestellungen|' + c['it'][0] + ': fornitori e ordini|' + c['en'][0] + ': suppliers and ordering')
page('/types-de-restaurant', u('types_title') + ' | Soorder', u('types_desc'),
     f'<div class="pg-head"><h1>{u("types_h1")}</h1><p>{u("types_intro")}</p></div>\n<div class="ty-grid">' + ''.join(cards) + '</div>\n' + CTA2())

toc = ''.join(f'<a href="#{gid}">{tr(lambda l, g=g: g[l][0])}</a>' for gid, g in GLOSSARY)
items = ''.join(f'<div class="gl-item" id="{gid}"><dt>{tr(lambda l, g=g: g[l][0])}</dt><dd><p>{tr(lambda l, g=g: g[l][1])}</p><p><b>{u("in_soorder")}</b> {tr(lambda l, g=g: g[l][2])}</p></dd></div>' for gid, g in GLOSSARY)
page('/glossaire', u('gl_title') + ' | Soorder', u('gl_desc'),
     f'<div class="pg-head"><h1>{u("gl_h1")}</h1><p>{u("gl_intro")}</p></div>\n<nav class="gl-toc" aria-label="{u("gl_h1")}">{toc}</nav>\n<dl class="gl-list">{items}</dl>\n' + CTA2())

secs = ''.join(f'<div><h2>{tr(lambda l, i=i: SECURITY[l]["sections"][i][0])}</h2>' + ''.join(f'<p>{tr(lambda l, i=i, j=j: SECURITY[l]["sections"][i][1][j])}</p>' for j in range(len(SECURITY["fr"]["sections"][i][1]))) + '</div>' for i in range(len(SECURITY['fr']['sections'])))
rows = ''.join('<tr>' + ''.join(f'<td>{tr(lambda l, i=i, j=j: SECURITY[l]["rows"][i][j])}</td>' for j in range(3)) + '</tr>' for i in range(len(SECURITY['fr']['rows'])))
page('/securite', u('sec_title') + ' | Soorder', u('sec_desc'),
     f'<div class="pg-head"><h1>{u("sec_h1")}</h1><p>{u("sec_intro")}</p></div>\n<div class="sec-list">{secs}</div>\n'
     f'<h2 class="ty-sub">{u("who")}</h2><table class="who"><thead><tr><th>{u("col_who")}</th><th>{u("col_sees")}</th><th>{u("col_not")}</th></tr></thead><tbody>{rows}</tbody></table>\n'
     f'<p style="margin:26px 0 0;font-size:16px"><a href="/confidentialite" style="text-decoration:underline">{u("policy")}</a></p>\n' + CTA2())
seen = set(); out = []
for g in gen:
  k = g.split('|')[0]
  if k not in seen: seen.add(k); out.append(g)
open(os.path.join(ROOT, 'scripts', 'i18n_gen.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok', len(out), 'traductions')
