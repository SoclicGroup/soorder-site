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
.sup-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:44px;align-items:start}
.sup-form{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:26px;border:1px solid #e7e9e8;border-radius:20px}
.sup-form .full{grid-column:1/-1}
.sup-form label{display:block;font-size:14px;font-weight:600;margin:0 0 6px}
.sup-form input,.sup-form select,.sup-form textarea{box-sizing:border-box;width:100%;min-height:46px;border:1.5px solid #e7e9e8;border-radius:12px;padding:10px 12px;font:inherit;font-size:16px;background:#fff}
.sup-form textarea{min-height:90px;resize:vertical}
.sup-form input:focus,.sup-form select:focus,.sup-form textarea:focus{outline:none;border-color:#000}
.sup-form button{justify-self:start}
.sup-form .fine{font-size:13px;color:#5f6661;margin:0}
.sup-side h2{margin:0 0 12px;font-size:20px;font-weight:800}
.sup-side ul{margin:0 0 28px;padding-left:18px;font-size:16px;line-height:1.7;color:#3d4440}
.sup-side ol{margin:0;padding-left:20px;font-size:16px;line-height:1.7;color:#3d4440}
.qa{max-width:760px}
.qa details{border-top:1px solid #e7e9e8;padding:18px 0}
.qa summary{cursor:pointer;font-size:18px;font-weight:700;list-style-position:outside}
.qa details p{margin:10px 0 0;font-size:16px;line-height:1.7;color:#3d4440}
.tpl{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
.tpl-card{padding:26px;border:1px solid #e7e9e8;border-radius:18px;display:flex;flex-direction:column;gap:10px}
.tpl-card h2{margin:0;font-size:21px;font-weight:800}
.tpl-card p{margin:0;font-size:15px;line-height:1.65;color:#3d4440}
.tpl-card .btn-black{align-self:flex-start;margin-top:6px}
.hiw h2.hiw-h{margin:44px 0 18px;font-size:26px;font-weight:800}
.hiw-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:36px;align-items:center;margin-bottom:28px}
.hiw-steps{margin:0;padding:0;list-style:none;counter-reset:s}
.hiw-steps li{counter-increment:s;position:relative;padding:0 0 20px 46px}
.hiw-steps li::before{content:counter(s);position:absolute;left:0;top:0;width:30px;height:30px;border-radius:50%;background:#000;color:#fff;font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center}
.hiw-steps h3{margin:2px 0 6px;font-size:18px;font-weight:800}
.hiw-steps p{margin:0;font-size:15.5px;line-height:1.65;color:#3d4440}
.hiw-shots{display:flex;gap:14px;justify-content:center}
.hiw-shots figure{margin:0;flex:1;max-width:260px}
.hiw-shots.wide figure{max-width:none}
.hiw-shots img{width:100%;height:auto;border-radius:18px;border:1px solid #e7e9e8;display:block}
.hiw-shots figcaption{font-size:12.5px;color:#5f6661;margin-top:6px;text-align:center}
.chain{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:26px 34px;max-width:960px}
.chain h2{margin:0 0 6px;font-size:19px;font-weight:800}
.chain p{margin:0;font-size:15.5px;line-height:1.65;color:#3d4440}
.adv-list{display:grid;gap:16px;max-width:760px}
.adv-card{display:block;padding:24px;border:1px solid #e7e9e8;border-radius:18px;color:inherit;text-decoration:none}
.adv-card:hover{border-color:#000}
.adv-card h2{margin:0 0 8px;font-size:21px;font-weight:800}
.adv-card p{margin:0;font-size:15.5px;line-height:1.65;color:#3d4440}
.adv-card time,.art time{font-size:13px;color:#5f6661}
.art{max-width:720px}
.art h2{margin:34px 0 10px;font-size:22px;font-weight:800}
.art p{margin:0 0 12px;font-size:17px;line-height:1.75;color:#2b302d}
@media (max-width:860px){.hiw-row{grid-template-columns:minmax(0,1fr)}.hiw-shots{flex-wrap:wrap}}
@media (max-width:860px){.sup-grid{grid-template-columns:minmax(0,1fr)}.sup-form{grid-template-columns:1fr;padding:18px}}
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
from pages_content import UI, TYPES, CAT_NAMES, GLOSSARY, SECURITY, UI2, CLIENT_RANGES, CLIENT_RANGES_TR, SUP_FAQ, TEMPLATES, UI3, SPECIALTIES, ARTICLES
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
# --- Devenir fournisseur ---
u2 = lambda k: tr(lambda l: UI2[l][k])
opts = ''.join(f'<option>{tr(lambda l, i=i: (CLIENT_RANGES if l == "fr" else CLIENT_RANGES_TR[l])[i])}</option>' for i in range(len(CLIENT_RANGES)))
inp = lambda i, k, typ='text', req=True, extra='': f'<div><label for="{i}">{u2(k)}</label><input id="{i}" name="{i}" type="{typ}"{" required" if req else ""}{extra}></div>'
form = (f'<form class="sup-form" action="https://formspree.io/f/mdavkvna" method="POST">'
  '<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">'
  '<input type="hidden" name="_subject" value="Demande fournisseur depuis soorder.ch">'
  + inp('entreprise', 'f_company', extra=' autocomplete="organization"') + inp('nom', 'f_name', extra=' autocomplete="name"')
  + inp('telephone', 'f_phone', 'tel', extra=' autocomplete="tel"') + inp('email', 'f_email', 'email', extra=' autocomplete="email"')
  + inp('ville', 'f_city', extra=' autocomplete="address-level2"')
  + f'<div><label for="clients">{u2("f_clients")}</label><select id="clients" name="clients"><option value="">{u2("f_choose")}</option>{opts}</select></div>'
  + f'<div class="full"><label for="produits">{u2("f_products")}</label><input id="produits" name="produits" type="text" required placeholder="{u2("f_products_ph")}"></div>'
  + f'<div class="full"><label for="message">{u2("f_msg")}</label><textarea id="message" name="message" maxlength="1000"></textarea></div>'
  + f'<button type="submit" class="btn-black full">{u2("f_send")}</button>'
  + f'<p class="fine full"><a href="/confidentialite" style="text-decoration:underline">{u2("f_privacy")}</a></p>'
  + f'<p data-msg="ok" hidden>{u2("f_ok")}</p><p data-msg="err" hidden>{u2("f_err")}</p><p data-msg="sending" hidden>{u2("f_sending")}</p>'
  + '</form>')
why = ''.join(f'<li>{tr(lambda l, i=i: UI2[l]["why"][i])}</li>' for i in range(len(UI2['fr']['why'])))
steps = ''.join(f'<li>{tr(lambda l, i=i: UI2[l]["steps"][i])}</li>' for i in range(len(UI2['fr']['steps'])))
page('/devenir-fournisseur', u2('sup_title') + ' | Soorder', u2('sup_desc'),
     f'<div class="pg-head"><h1>{u2("sup_h1")}</h1><p>{u2("sup_intro")}</p></div>\n<div class="sup-grid"><div class="sup-side"><h2>{u2("sup_why")}</h2><ul>{why}</ul><h2>{u2("sup_steps")}</h2><ol>{steps}</ol></div>{form}</div>',
     '\n<script src="/assets/form.js" defer></script>')

# --- Questions des fournisseurs ---
qa = ''.join(f'<details><summary>{tr(lambda l, i=i: SUP_FAQ[l][i][0])}</summary><p>{tr(lambda l, i=i: SUP_FAQ[l][i][1])}</p></details>' for i in range(len(SUP_FAQ['fr'])))
page('/questions-fournisseurs', u2('faq_title') + ' | Soorder', u2('faq_desc'),
     f'<div class="pg-head"><h1>{u2("faq_h1")}</h1><p>{u2("faq_intro")}</p></div>\n<div class="qa">{qa}</div>\n'
     f'<div class="pg-cta"><a href="/devenir-fournisseur" class="btn-black">{u2("faq_cta")}</a><a href="/fournisseurs" class="btn-line">{tr(lambda l: {"fr": "Page Fournisseurs", "de": "Seite Lieferanten", "it": "Pagina Fornitori", "en": "Suppliers page"}[l])}</a></div>')

# --- Modèles gratuits ---
cards = ''.join(f'<div class="tpl-card"><h2>{tr(lambda l, c=c: c[l][0])}</h2><p>{tr(lambda l, c=c: c[l][1])}</p><p><b>{u2("tpl_soorder")}</b> {tr(lambda l, c=c: c[l][2])}</p><a class="btn-black" href="/modeles/{tid}-fr.pdf" download>{u2("tpl_dl")}</a></div>' for tid, c in TEMPLATES)
page('/modeles-gratuits', u2('tpl_title') + ' | Soorder', u2('tpl_desc'),
     f'<div class="pg-head"><h1>{u2("tpl_h1")}</h1><p>{u2("tpl_intro")}</p></div>\n<div class="tpl">{cards}</div>\n' + CTA2())

# --- Comment ça marche ---
u3 = lambda k: tr(lambda l: UI3[l][k])
def steps3(key):
  return '<ol class="hiw-steps">' + ''.join(f'<li><h3>{tr(lambda l, i=i: UI3[l][key][i][0])}</h3><p>{tr(lambda l, i=i: UI3[l][key][i][1])}</p></li>' for i in range(3)) + '</ol>'
fig = lambda src, alt: f'<figure><img src="/assets/ecrans/{src}.webp" alt="{u3(alt)}" loading="lazy" width="780" height="1560"><figcaption>{u3("example")}</figcaption></figure>'
figw = lambda src, alt: f'<figure><img src="/assets/ecrans/{src}.webp" alt="{u3(alt)}" loading="lazy" width="2560" height="1600"><figcaption>{u3("example")}</figcaption></figure>'
page('/comment-ca-marche', u3('how_title') + ' | Soorder', u3('how_desc'),
     f'<div class="pg-head"><h1>{u3("how_h1")}</h1><p>{u3("how_intro")}</p></div>\n<div class="hiw">'
     f'<h2 class="hiw-h">{u3("resto")}</h2><div class="hiw-row">{steps3("r_steps")}<div class="hiw-shots">{fig("app-catalogue", "alt_cat")}{fig("app-panier", "alt_cart")}</div></div>'
     f'<h2 class="hiw-h">{u3("sup")}</h2><div class="hiw-row">{steps3("s_steps")}<div class="hiw-shots wide">{figw("pro-commandes", "alt_orders")}</div></div></div>\n' + CTA2())

# --- Annuaire par spécialité ---
spec_links = lambda cur: ''.join(f'<a href="/{sl}">{tr(lambda l, c=c: c[l][0])}</a>' for sl, _, c in SPECIALTIES if sl != cur) + f'<a href="/annuaire">{u3("all_dir")}</a>'
for sl, key, c in SPECIALTIES:
  name = tr(lambda l, c=c: c[l][0]); intro = tr(lambda l, c=c: c[l][1])
  page('/' + sl, name + ' | Soorder', intro,
       f'<div class="pg-head"><h1>{name}</h1><p>{intro}</p></div>\n<div id="dir" class="dir" aria-live="polite" data-spec="{key}"><p class="dir-empty">Chargement des fournisseurs…</p></div>\n'
       f'<h2 class="ty-sub">{u3("spec_see")}</h2><div class="ty-links">{spec_links(sl)}</div>\n' + CTA2(),
       '\n<script src="/assets/annuaire.js" defer></script>')

# --- Chaînes et cuisines centrales ---
items = ''.join(f'<div><h2>{tr(lambda l, i=i: UI3[l]["chain_items"][i][0])}</h2><p>{tr(lambda l, i=i: UI3[l]["chain_items"][i][1])}</p></div>' for i in range(len(UI3['fr']['chain_items'])))
page('/chaines-et-cuisines-centrales', u3('chain_title') + ' | Soorder', u3('chain_desc'),
     f'<div class="pg-head"><h1>{u3("chain_h1")}</h1><p>{u3("chain_intro")}</p></div>\n<div class="chain">{items}</div>\n'
     f'<div class="pg-cta"><a href="mailto:contact@soorder.ch?subject=Groupe%20de%20restaurants" class="btn-black">{u3("chain_cta")}</a></div>')

# --- Conseils ---
os.makedirs(os.path.join(ROOT, 'conseils'), exist_ok=True)
def fdate(d, l):
  y, m, dd = d.split('-'); return f'{int(dd)}.{m}.{y}'
cards = ''
for slug, date, c in ARTICLES:
  title = tr(lambda l, c=c: c[l][0]); lead = tr(lambda l, c=c: c[l][1])
  secs = ''.join(f'<h2>{tr(lambda l, c=c, i=i: c[l][2][i][0])}</h2>' + ''.join(f'<p>{tr(lambda l, c=c, i=i, j=j: c[l][2][i][1][j])}</p>' for j in range(len(c['fr'][2][i][1]))) for i in range(len(c['fr'][2])))
  page(f'/conseils/{slug}', title + ' | Soorder', lead,
       f'<article class="art"><div class="pg-head"><time datetime="{date}">{fdate(date, "fr")}</time><h1>{title}</h1><p>{lead}</p></div>{secs}'
       f'<p style="margin-top:30px"><a href="/conseils-achats" style="text-decoration:underline">{u3("back")}</a></p></article>\n' + CTA2())
  cards += f'<a class="adv-card" href="/conseils/{slug}"><time datetime="{date}">{fdate(date, "fr")}</time><h2>{title}</h2><p>{lead}</p></a>'
page('/conseils-achats', u3('adv_title') + ' | Soorder', u3('adv_desc'),
     f'<div class="pg-head"><h1>{u3("adv_h1")}</h1><p>{u3("adv_intro")}</p></div>\n<div class="adv-list">{cards}</div>\n' + CTA2())

seen = set(); out = []
for g in gen:
  k = g.split('|')[0]
  if k not in seen: seen.add(k); out.append(g)
open(os.path.join(ROOT, 'scripts', 'i18n_gen.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok', len(out), 'traductions')
