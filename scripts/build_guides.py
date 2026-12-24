#!/usr/bin/env python3
"""Guides : pages de fond écrites directement dans chaque langue (fournisseurs par catégorie, conseils, réponses, termes du glossaire).
Un fichier par page : scripts/guides/<langue>/<nom>.md (ou plusieurs pages séparées par une ligne =====). Ajouter une page = ajouter un fichier, puis relancer scripts/chaine.sh.

En-tête du fichier (jusqu'à la ligne ---) :
  path   adresse sans la langue, par exemple fournisseurs-restaurants/boucherie
  title, desc, h1, lead   titre Google, description, grand titre, phrase d'ouverture
  img, fond   produit détouré (assets/vente/rayon-<img>.webp ou assets/<img>.webp) et couleur du panneau (g vert, f forêt, m menthe, n noir) ; facultatif
  type   categorie, guide, reponse, terme ou page (fil d'Ariane et données pour Google)
  cat, spec   catégorie ou spécialité de l'annuaire (la liste des fournisseurs s'affiche dès qu'il y en a)
  cta    resto ou fourn
Corps : !! réponse courte, ## et ### titres, - et 1. listes, | tableaux |, > encadré, ?? question puis réponse, [[calcul:nom]], [[voir: ...liens]],
  **gras**, [texte](/adresse) : les adresses s'écrivent sans la langue, elle est ajoutée quand la page existe.
Aucun nom de grossiste ni de concurrent dans ces textes (décision du 24 décembre 2026).
À lancer après build_ptes.py et avant selfhost_fonts.py."""
import glob, html, json, os, re
from datetime import date
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'scripts', 'guides'); SITE = 'https://soorder.ch'
LANGS = ('fr', 'de', 'it', 'en', 'pt', 'es')
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s):
  os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
q = lambda s: html.escape(s, quote=True)
esc = lambda s: html.escape(s, quote=False)
base = lambda l: '' if l == 'fr' else '/' + l
fich = lambda l, p: os.path.join(ROOT, '' if l == 'fr' else l, (p.strip('/') or 'index') + '.html')

UI = {
  'fr': {'home': 'Accueil', 'bref': 'En bref', 'page': 'Sur cette page', 'faq': 'Questions fréquentes', 'voir': 'Pour aller plus loin', 'maj': 'Mis à jour le {d}', 'dir': 'Ils livrent déjà avec SoOrder', 'load': 'Chargement des fournisseurs…',
         'cat': 'Fournisseurs', 'cats': 'Autres catégories', 'guides': 'Conseils achats', 'rep': 'Réponses courtes', 'glo': 'Glossaire', 'termes': 'Termes liés',
         'resto': ('Commandez chez tous vos fournisseurs depuis une seule app.', 'Essai gratuit', '14 jours gratuits, puis CHF 29 par mois. Sans engagement.', 'Voir la démo', '?type=restaurant'),
         'fourn': ('Recevez les commandes de vos restaurants, déjà écrites.', 'Essai gratuit', '14 jours gratuits, puis dès CHF 99 par mois. Sans commission.', 'Voir la démo', '?type=fournisseur')},
  'de': {'home': 'Startseite', 'bref': 'Kurz gesagt', 'page': 'Auf dieser Seite', 'faq': 'Häufige Fragen', 'voir': 'Mehr dazu', 'maj': 'Aktualisiert am {d}', 'dir': 'Diese Lieferanten sind schon auf SoOrder', 'load': 'Lieferanten werden geladen…',
         'cat': 'Lieferanten', 'cats': 'Weitere Kategorien', 'guides': 'Einkaufstipps', 'rep': 'Kurze Antworten', 'glo': 'Glossar', 'termes': 'Verwandte Begriffe',
         'resto': ('Bestellen Sie bei allen Lieferanten in einer einzigen App.', 'Gratis testen', '14 Tage gratis, danach CHF 29 pro Monat. Ohne Bindung.', 'Demo ansehen', '?type=restaurant'),
         'fourn': ('Erhalten Sie die Bestellungen Ihrer Restaurants fertig geschrieben.', 'Gratis testen', '14 Tage gratis, danach ab CHF 99 pro Monat. Ohne Kommission.', 'Demo ansehen', '?type=fournisseur')},
  'it': {'home': 'Home', 'bref': 'In breve', 'page': 'In questa pagina', 'faq': 'Domande frequenti', 'voir': 'Per saperne di più', 'maj': 'Aggiornato il {d}', 'dir': 'Consegnano già con SoOrder', 'load': 'Caricamento dei fornitori…',
         'cat': 'Fornitori', 'cats': 'Altre categorie', 'guides': 'Consigli per gli acquisti', 'rep': 'Risposte brevi', 'glo': 'Glossario', 'termes': 'Termini collegati',
         'resto': ('Ordinate da tutti i vostri fornitori con un’unica app.', 'Prova gratuita', '14 giorni gratuiti, poi CHF 29 al mese. Senza impegno.', 'Vedere la demo', '?type=restaurant'),
         'fourn': ('Ricevete gli ordini dei vostri ristoranti già scritti.', 'Prova gratuita', '14 giorni gratuiti, poi da CHF 99 al mese. Senza commissioni.', 'Vedere la demo', '?type=fournisseur')},
  'en': {'home': 'Home', 'bref': 'In short', 'page': 'On this page', 'faq': 'Frequently asked questions', 'voir': 'Read more', 'maj': 'Updated on {d}', 'dir': 'Already delivering with SoOrder', 'load': 'Loading suppliers…',
         'cat': 'Suppliers', 'cats': 'Other categories', 'guides': 'Buying advice', 'rep': 'Short answers', 'glo': 'Glossary', 'termes': 'Related terms',
         'resto': ('Order from all your suppliers in a single app.', 'Free trial', '14 days free, then CHF 29 per month. No commitment.', 'See the demo', '?type=restaurant'),
         'fourn': ('Receive your restaurants’ orders, already written.', 'Free trial', '14 days free, then from CHF 99 per month. No commission.', 'See the demo', '?type=fournisseur')},
}
MOIS = {'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(), 'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split(),
        'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split(), 'en': 'January February March April May June July August September October November December'.split()}
jour = lambda d, l: (lambda y, m, j: f'{int(j)}{"." if l == "de" else ""} {MOIS[l][int(m) - 1]} {y}')(*d.split('-'))
PARENT = {'categorie': ('annuaire', 'cat'), 'guide': ('conseils-achats', 'guides'), 'reponse': ('reponses', 'rep'), 'terme': ('glossaire', 'glo')}

# --- Lecture des fichiers ---
def lire(f, t):
  tete, corps = t.split('\n---\n', 1); d = {}
  for li in tete.strip().split('\n'):
    k, v = li.split(':', 1); d[k.strip()] = v.strip()
  d['corps'] = corps.strip(); d['lang'] = os.path.basename(os.path.dirname(f)); d.setdefault('type', 'page'); d.setdefault('cta', 'resto'); d.setdefault('maj', '2026-12-24')
  if len(d['title']) > 65: d['title'] = d['title'].replace(' | SoOrder', '')  # Google affiche déjà le nom du site : la place va aux mots utiles
  return d
G = [lire(f, t.strip('\n')) for f in sorted(glob.glob(os.path.join(SRC, '*', '*.md'))) for t in re.split(r'\n=====\n', rd(f))]  # plusieurs pages dans un fichier : séparées par =====
PAR = {(g['lang'], g['path']): g for g in G}

def lien(u, l):
  if not u.startswith('/') or u.startswith(('/assets', '/modeles')): return u
  p, a = (u.split('#', 1) + [''])[:2]; a = '#' + a if a else ''
  if p == '/': return (base(l) + '/') + a
  if (l, p.strip('/')) in PAR or os.path.exists(fich(l, p)): return base(l) + p + a
  raise SystemExit(f'lien vers une page absente : {u} ({l})')
def inline(s, l):
  s = esc(s)
  s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{q(lien(html.unescape(m.group(2)), l))}"' + (' rel="noopener" target="_blank"' if m.group(2).startswith('http') and 'soorder.ch' not in m.group(2) else '') + f'>{m.group(1)}</a>', s)
  return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
def ancre(t): 
  import unicodedata
  return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', t.lower().replace('ß', 'ss')).encode('ascii', 'ignore').decode()).strip('-')[:60]
texte = lambda h: re.sub(r' (?=[,.)…])', '', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))).strip()

COUL = ['g', 'm', 'f', 'n']
def cartes(l):
  """Une carte par catégorie de fournisseurs, avec le produit détouré quand il existe (même style que les rayons de l'accueil)."""
  L = sorted((g for g in G if g['lang'] == l and g['type'] == 'categorie'), key=lambda g: int(g.get('ordre', 50))); h = ''; mots = ''
  for g in L:
    if g.get('img') and int(g.get('ordre', 50)) <= 7:
      src, w, hh = image(g['img']); h += f'<li class="gd-{g["fond"]}"><a href="{base(l)}/{g["path"]}"><img width="{w}" height="{hh}" loading="lazy" decoding="async" src="/{src}" alt="" style="--r:{PIC.get(g["img"], 0)}deg"><b>{esc(g["fil"])}</b></a></li>'
    else: mots += f'<a href="{base(l)}/{g["path"]}">{esc(g["fil"])}</a>'
  return f'<ul class="gd-cartes">{h}</ul><div class="ty-links gd-mots">{mots}</div>'
def liste(l, t):
  L = sorted((g for g in G if g['lang'] == l and g['type'] == t), key=lambda g: g['path'])
  return '<div class="gd-liste">' + ''.join(f'<a href="{base(l)}/{g["path"]}"><b>{esc(g["h1"])}</b><span>{esc(g["desc"])}</span></a>' for g in L) + '</div>'
def villes(l):
  """Liens par ville : seulement quand des fournisseurs publics existent (sinon ces pages sont vides et hors de Google)."""
  p = os.path.join(ROOT, 'scripts', 'data', 'annuaire.json')
  if not os.path.exists(p) or not json.loads(rd(p)): return ''
  import sys; sys.path.insert(0, os.path.join(ROOT, 'scripts'))
  import seo_i18n as I
  noms_v = {k: v[0] for k, v in (I.CITY.get(l) or I.CITY['de']).items()}
  t = {'fr': 'Par ville', 'de': 'Nach Stadt', 'it': 'Per città', 'en': 'By city'}[l]
  return f'<h2 id="villes">{t}</h2><div class="ty-links">' + ''.join(f'<a href="{base(l)}/fournisseurs-restaurants/{k}">{esc(v)}</a>' for k, v in noms_v.items()) + '</div>'

CALC = json.loads(rd(os.path.join(SRC, 'calculs.json'))) if os.path.exists(os.path.join(SRC, 'calculs.json')) else {}
def calcul(nom, l):
  c = CALC[nom][l]
  ch = ''.join(f'<label for="gc-{i}">{esc(t)}</label><input id="gc-{i}" type="number" inputmode="decimal" min="0" step="{p}" value="{v}">' for i, t, v, p in c['champs'])
  so = ''.join(f'<div class="calc-row"><span>{esc(t)}</span><b data-r="{i}">{v}</b></div>' for i, t, v in c['sorties'][1:])
  i, t, v = c['sorties'][0]
  return f'<div class="calc gd-calc" id="calcul" data-calcul="{nom}"><div>{ch}</div><div class="calc-out"><p class="gd-ct">{esc(t)}</p><div class="calc-big" data-r="{i}">{v}</div>{so}</div></div>'

def rendre(g):
  """Corps du guide : (réponse courte, contenu, questions, liens, sommaire)"""
  l = g['lang']; out = []; faq = []; voir = []; som = []; bref = ''
  blocs = re.split(r'\n\s*\n', g['corps']); i = 0; en_faq = False
  while i < len(blocs):
    b = blocs[i].strip(); i += 1
    if not b: continue
    if b.startswith('!! '): bref = inline(b[3:], l); continue
    if b.startswith('?? '):
      t, *r = b.split('\n', 1); rep = r[0] if r else ''
      while i < len(blocs) and not re.match(r'(\?\?|##|\[\[)', blocs[i].strip()): rep += '\n\n' + blocs[i].strip(); i += 1
      faq.append((inline(t[3:], l), ''.join(f'<p>{inline(x.strip(), l)}</p>' for x in rep.split('\n\n') if x.strip()))); continue
    m = re.match(r'\[\[calcul:(\w+)\]\]$', b)
    if m: out.append(calcul(m.group(1), l)); continue
    m = re.match(r'\[\[(cartes|guides|villes)\]\]$', b)
    if m: out.append({'cartes': lambda: cartes(l), 'guides': lambda: liste(l, 'guide'), 'villes': lambda: villes(l)}[m.group(1)]()); continue
    if b.startswith('[[voir:'): voir = re.findall(r'\[([^\]\[]+)\]\(([^)]+)\)', b[7:]); continue
    if b.startswith('## '):
      t, *r = b.split('\n', 1); a = ancre(t[3:]); som.append((a, inline(t[3:], l))); out.append(f'<h2 id="{a}">{inline(t[3:], l)}</h2>')
      if r: blocs.insert(i, r[0])
      continue
    if b.startswith('### '):
      t, *r = b.split('\n', 1); out.append(f'<h3>{inline(t[4:], l)}</h3>')
      if r: blocs.insert(i, r[0])
      continue
    L = b.split('\n')
    if all(x.startswith('- ') for x in L): out.append('<ul>' + ''.join(f'<li>{inline(x[2:], l)}</li>' for x in L) + '</ul>'); continue
    if all(re.match(r'\d+\. ', x) for x in L): out.append('<ol>' + ''.join(f'<li>{inline(re.sub(r"^[0-9]+[.] ", "", x), l)}</li>' for x in L) + '</ol>'); continue
    if L[0].startswith('|'):
      R = [[c.strip() for c in x.strip().strip('|').split('|')] for x in L]
      out.append('<div class="gd-tw"><table class="gd-t"><thead><tr>' + ''.join(f'<th scope="col">{inline(c, l)}</th>' for c in R[0]) + '</tr></thead><tbody>'
                 + ''.join('<tr>' + ''.join((f'<th scope="row">{inline(c, l)}</th>' if k == 0 else f'<td data-l="{q(texte(inline(R[0][k], l)))}">{inline(c, l)}</td>') for k, c in enumerate(r)) + '</tr>' for r in R[1:]) + '</tbody></table></div>'); continue
    if b.startswith('> '): out.append('<div class="gd-note">' + ''.join(f'<p>{inline(x, l)}</p>' for x in '\n'.join(re.sub(r'^> ?', '', x) for x in L).split('\n') if x.strip()) + '</div>'); continue
    out.append(f'<p>{inline(" ".join(L), l)}</p>')
  return bref, ''.join(out), faq, voir, som

CSS = """/* guides */
.gd{padding-top:0}.crumbs{font-size:14px;color:#5f6661;margin:18px 0 0;line-height:1.6}.crumbs a{color:#5f6661;text-decoration:underline;text-underline-offset:3px}.crumbs span{margin:0 7px;color:#aab2ad}
.gd-top{position:relative;display:grid;grid-template-columns:minmax(0,1fr) 400px;align-items:center;gap:30px;margin:18px 0 56px;border-radius:32px;padding:56px 60px;min-height:300px;box-sizing:border-box}
.gd-top h1{margin:0;font-size:clamp(36px,4.3vw,60px);line-height:1.04;letter-spacing:-.035em;font-weight:800;text-wrap:balance}
.gd-top .gd-lead{margin:18px 0 0;font-size:19px;line-height:1.6;max-width:600px}
.gd-top img{position:absolute;right:64px;top:50%;width:330px;height:auto;max-height:118%;object-fit:contain;transform:translateY(-50%) rotate(var(--r,0deg));filter:drop-shadow(0 26px 24px rgba(0,20,10,.36))}
.gd-m{background:#dcf7ea}.gd-g{background:#00d782}.gd-f{background:#243f2f;color:#fff}.gd-n{background:#000;color:#fff}
.gd-seul{grid-template-columns:minmax(0,1fr)}.gd-seul h1{max-width:900px}.gd-seul .gd-lead{max-width:720px}
.gd-plat{margin:26px 0 34px;max-width:820px}.gd-plat h1{margin:0;font-size:clamp(34px,4vw,54px);font-weight:800;letter-spacing:-.03em;line-height:1.08;text-wrap:balance}.gd-plat .gd-lead{margin:16px 0 0;font-size:19px;line-height:1.65;color:#4d5651}
.gd-cols{display:grid;grid-template-columns:minmax(0,740px) 300px;justify-content:space-between;gap:60px;align-items:start}
.gd-bref{margin:0 0 40px;padding:26px 28px;border-radius:22px;background:#000;color:#fff}.gd-art .gd-bref p{margin:0}.gd-bref p{font-size:19px;line-height:1.6;font-weight:500}.gd-art .gd-bref .gd-k{font-size:15px;font-weight:800;color:#00d782;margin:0 0 8px}.gd-art .gd-bref b{font-weight:800;color:#00d782}.gd-art .gd-bref a{color:#fff;text-decoration:underline;text-underline-offset:3px}
.gd-art{font-size:17px;line-height:1.75;color:#2b302d}.gd-art h2{margin:52px 0 14px;font-size:clamp(25px,2.4vw,31px);line-height:1.18;font-weight:800;letter-spacing:-.022em;color:#000;scroll-margin-top:28px;text-wrap:balance}.gd-art h3{margin:30px 0 8px;font-size:19px;font-weight:800;color:#000}
.gd-art>h2:first-child{margin-top:0}.gd-art p{margin:0 0 16px}.gd-art a{text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1.5px;text-decoration-color:#00a866}.gd-art a:hover{color:#0a6b43}.gd-art b{color:#000}
.gd-art ul,.gd-art ol{margin:0 0 20px;padding:0 0 0 22px}.gd-art li{margin:0 0 9px;padding-left:4px}.gd-art ul li::marker{color:#00a866}.gd-art ol li::marker{font-weight:800;color:#000}
.gd-tw{margin:8px 0 26px;overflow-x:auto}.gd-t{width:100%;border-collapse:collapse;font-size:16px;line-height:1.5}.gd-t th,.gd-t td{text-align:left;vertical-align:top;padding:14px 16px 14px 0;border-bottom:1px solid #e2e6e3}.gd-t thead th{font-size:14px;color:#5f6661;font-weight:700;border-bottom:2px solid #000;padding-top:0}.gd-t tbody th{font-weight:800;color:#000;min-width:130px}
.gd-note{margin:6px 0 26px;padding:20px 24px;border-radius:18px;background:#dcf7ea;color:#0d2a1c}.gd-note p{margin:0}.gd-note p+p{margin-top:8px}

.gd-qa details{border-top:1px solid #e2e6e3}.gd-qa details:last-child{border-bottom:1px solid #e2e6e3}.gd-qa summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:20px;padding:18px 0;font-size:18px;font-weight:700;line-height:1.4;color:#000}.gd-qa summary::-webkit-details-marker{display:none}.gd-qa summary::after{content:"+";font-size:26px;font-weight:400;line-height:1;color:#00a866;flex:none}.gd-qa details[open] summary::after{content:"\\2013"}.gd-qa details p{margin:0 40px 16px 0}
.gd-maj{margin:34px 0 0!important;font-size:14px;color:#5f6661}
.gd-side{position:sticky;top:28px;display:grid;gap:30px}.gd-som p{margin:0 0 10px;font-size:15px;font-weight:800}.gd-som ol{list-style:none;margin:0;padding:0}.gd-som a{display:block;padding:8px 0;border-top:1px solid #e2e6e3;font-size:15px;line-height:1.45;color:#4d5651}.gd-som a:hover{color:#000}
.gd-act{border-radius:24px;background:#00d782;padding:26px 24px 24px;color:#000}.gd-act p{margin:0}.gd-act .gd-t1{font-size:20px;line-height:1.25;font-weight:800;letter-spacing:-.02em}.gd-act a{display:flex;align-items:center;justify-content:center;min-height:52px;margin:18px 0 14px;border-radius:999px;background:#000;color:#fff;font-weight:700;font-size:16px}.gd-act a:hover{color:#00d782}.gd-act .gd-t2{font-size:14px;line-height:1.5}
.gd-fin{margin-top:64px;border-radius:32px;background:#dcf7ea;padding:46px 50px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:24px 40px}.gd-fin p{margin:0;font-size:clamp(23px,2.5vw,32px);line-height:1.18;font-weight:800;letter-spacing:-.025em;max-width:560px;text-wrap:balance}.gd-fin small{display:block;margin-top:10px;font-size:15px;font-weight:500;letter-spacing:0;line-height:1.5}.gd-fin div{display:flex;flex-wrap:wrap;gap:12px}
.gd-voir{margin-top:56px}.gd-voir h2{margin:0 0 6px;font-size:22px;font-weight:800}.gd-voir+.gd-voir{margin-top:34px}
.gd-cartes{list-style:none!important;margin:96px 0 26px!important;padding:0!important;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:84px 16px}.gd-cartes li{position:relative;margin:0!important;height:190px;border-radius:26px;padding:18px 18px 17px!important;box-sizing:border-box;display:flex;align-items:flex-end}
.gd-cartes img{position:absolute;left:50%;bottom:68px;width:min(76%,176px);height:178px;object-fit:contain;object-position:50% 100%;transform:translateX(-50%) rotate(var(--r,0deg));filter:drop-shadow(0 16px 14px rgba(0,20,10,.34));transition:transform .45s cubic-bezier(.2,.7,.2,1)}.gd-cartes li:hover img{transform:translate(-50%,-8px) rotate(var(--r,0deg))}
.gd-art .gd-cartes a{position:absolute;inset:0;display:flex;align-items:flex-end;padding:inherit;border-radius:inherit;color:inherit;text-decoration:none!important}.gd-art .gd-cartes b{position:relative;font-size:19px;font-weight:800;letter-spacing:-.02em;line-height:1.18;color:inherit}.gd-cartes a:hover{color:inherit}.gd-art .gd-mots{margin:0 0 30px}.gd-art .gd-mots a{text-decoration:none;font-weight:600;color:#000}.gd-cartes .gd-g,.gd-cartes .gd-m{color:#000}
.gd-liste{display:grid;gap:14px}.gd-liste a{display:block;padding:24px 26px;border-radius:22px;background:#f3f5f2;text-decoration:none!important;transition:background-color .2s}.gd-liste a:hover{background:#dcf7ea}.gd-liste b{display:block;font-size:21px;line-height:1.25;letter-spacing:-.02em}.gd-liste span{display:block;margin-top:8px;font-size:16px;line-height:1.55;color:#4d5651}
.gd-dir{margin:0 0 50px}.gd-dir h2{margin:0 0 18px;font-size:26px;font-weight:800;letter-spacing:-.02em}
.gd-calc{margin:10px 0 30px;gap:30px}.gd-calc .calc-out{position:static;background:#243f2f}.gd-art .gd-calc .calc-out b,.gd-art .gd-calc .calc-out strong{color:#fff;white-space:nowrap}.gd-calc .calc-big{padding-bottom:14px}.gd-art .gd-calc .calc-out .gd-ct{margin:0 0 12px;font-size:17px;font-weight:800;color:#fff}.gd-calc label{color:#000}
@media (max-width:1100px){.gd-cols{grid-template-columns:minmax(0,1fr)}.gd-side{display:none}.gd-top{grid-template-columns:minmax(0,1fr) 260px;padding:44px 40px}.gd-top img{width:250px;right:30px}}
@media (max-width:760px){.gd-cartes{grid-template-columns:repeat(2,minmax(0,1fr));gap:64px 12px;margin-top:72px!important}.gd-cartes li{height:158px;border-radius:22px;padding:14px!important}.gd-cartes img{bottom:64px;height:134px;width:min(76%,134px)}.gd-art .gd-cartes b{font-size:17px}.gd-top{display:flex;flex-direction:column;align-items:stretch;gap:0;margin:14px 0 34px;padding:28px 22px 28px;border-radius:26px;min-height:0}.gd-top h1{font-size:clamp(31px,8.6vw,40px)}.gd-top .gd-lead{font-size:17.5px;margin-top:12px}
.gd-top img{position:static;order:-1;transform:rotate(var(--r,0deg));width:158px;height:142px;margin:-84px -4px 12px auto;object-position:100% 50%}.gd-top.gd-im{margin-top:70px}
.gd-plat{margin:18px 0 26px}.gd-plat .gd-lead{font-size:17.5px}.gd-bref{padding:22px 20px;margin-bottom:32px}.gd-bref p{font-size:17.5px}.gd-art h2{margin-top:42px}
.gd-t thead{display:none}.gd-t,.gd-t tbody,.gd-t tr,.gd-t th,.gd-t td{display:block}.gd-t tr{padding:14px 0;border-bottom:1px solid #e2e6e3}.gd-t tr:first-child{border-top:2px solid #000}.gd-t tbody th,.gd-t td{border:0;padding:0}.gd-t tbody th{font-size:17.5px;margin-bottom:4px}.gd-t td+td{margin-top:6px}.gd-t td::before{content:attr(data-l);display:block;font-size:13.5px;font-weight:700;color:#5f6661}
.gd-qa summary{font-size:17px}.gd-fin{padding:32px 24px;border-radius:26px}.gd-fin a{width:100%}}
/* fin guides */"""

PIC = {'salade': -4, 'steak': 6, 'saumon': -4, 'pain': -12, 'citron': -6, 'piments': 10}
def image(n):
  for p in (f'assets/vente/rayon-{n}.webp', f'assets/vente/{n}.webp', f'assets/{n}.webp'):
    if os.path.exists(os.path.join(ROOT, p)): w, h = Image.open(os.path.join(ROOT, p)).size; return p, w, h
  raise SystemExit('image absente : ' + n)

def modele(l):
  """En-tête, menu et pied de page de la langue : pris sur la page Intégrations, comme build_native.py."""
  return rd(fich(l, 'integrations'))
CATS = [g['path'] for g in sorted((x for x in G if x['type'] == 'categorie' and x['lang'] == 'fr'), key=lambda x: int(x.get('ordre', 50)))]

n = 0
for g in G:
  l = g['lang']; u = UI[l]; p = g['path']; url = f'{SITE}{base(l)}/{p}'
  bref, corps, faq, voir, som = rendre(g)
  h = modele(l)
  h = re.sub(r'<title>.*?</title>', lambda m: f'<title>{q(g["title"])}</title>', h, count=1, flags=re.S)
  for k, v in (('name="description"', g['desc']), ('property="og:title"', g['title']), ('property="og:description"', g['desc'])):
    h = re.sub(rf'(<meta {k} content=")[^"]*"', lambda m, v=v: m.group(1) + q(v) + '"', h, count=1)
  h = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', h, count=1)
  if g['type'] in ('guide', 'reponse', 'categorie'): h = re.sub(r'(<meta property="og:type" content=")[^"]*"', r'\1article"', h, count=1)
  h = re.sub(r'<link rel="(?:canonical|alternate)"(?![^>]*text/markdown)[^>]*>\n?', '', h)
  h = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>\n?', '', h, flags=re.S)
  h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large">', h, count=1)
  # Langues : la page dans chaque langue où elle existe, sinon l'accueil de la langue
  ou = {x: (f'{base(x)}/{p}' if (x, p) in PAR or os.path.exists(fich(x, p)) else base(x) + '/') for x in LANGS}
  h = re.sub(r'(<div class="(?:lang-menu|burger-langs)">)(.*?)(</div>)', lambda m: m.group(1) + re.sub(r'href="[^"]*" lang="([A-Za-z-]+)"', lambda a: f'href="{ou[a.group(1)[:2]]}" lang="{a.group(1)}"', m.group(2)) + m.group(3), h, flags=re.S)
  alt = ''.join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{ou[x]}">\n' for x in LANGS if ou[x].endswith(p))
  xd = SITE + (ou['fr'] if ou['fr'].endswith(p) else ou[l])
  # Fil d'Ariane
  fil = [(u['home'], base(l) + '/')]
  if g['type'] in PARENT: pp, k = PARENT[g['type']]; fil.append((u[k], lien('/' + pp, l)))
  court = g.get('fil') or g['h1']
  crumbs = '<nav class="crumbs" aria-label="' + {'fr': 'Fil d’Ariane', 'de': 'Navigationspfad', 'it': 'Percorso', 'en': 'Breadcrumb'}[l] + '">' + '<span aria-hidden="true">/</span>'.join(f'<a href="{b}">{esc(a)}</a>' for a, b in fil) + f'<span aria-hidden="true">/</span>{esc(court)}</nav>'
  # Haut de page
  lead = f'<p class="gd-lead">{inline(g["lead"], l)}</p>' if g.get('lead') else ''
  if g.get('fond'):
    im = ''
    if g.get('img'):
      src, w, hh = image(g['img']); im = f'<img width="{w}" height="{hh}" decoding="async" src="/{src}" alt="" style="--r:{PIC.get(g["img"], 0)}deg">'
    top = f'<div class="gd-top gd-{g["fond"]}{" gd-im" if im else " gd-seul"}"><div><h1>{inline(g["h1"], l)}</h1>{lead}</div>{im}</div>'
  else: top = f'<div class="gd-plat"><h1>{inline(g["h1"], l)}</h1>{lead}</div>'
  a = u[g['cta']]; ins = f'https://pro.soorder.ch/#/inscription{a[4]}'
  aside = f'<div class="gd-act"><p class="gd-t1">{a[0]}</p><a href="{ins}">{a[1]}</a><p class="gd-t2">{a[2]}</p></div>'
  if len(som) + bool(faq) > 2: aside += f'<nav class="gd-som" aria-label="{q(u["page"])}"><p>{u["page"]}</p><ol>' + ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in som) + (f'<li><a href="#faq">{u["faq"]}</a></li>' if faq else '') + '</ol></nav>'
  dirb = ''
  if g.get('cat') or g.get('spec') or g.get('annuaire'):
    at = (f' data-cat="{q(g["cat"])}"' if g.get('cat') else '') + (f' data-spec="{q(g["spec"])}"' if g.get('spec') else '')
    dirb = f'<section class="gd-dir" hidden data-h="{q(u["dir"])}">\n<div id="dir" class="dir" aria-live="polite"{at}></div>\n</section>\n'  # vide tant qu'aucun fournisseur public : le titre arrive avec la liste
  qa = f'<h2 id="faq">{u["faq"]}</h2><div class="gd-qa">' + ''.join(f'<details><summary>{a1}</summary>{b1}</details>' for a1, b1 in faq) + '</div>' if faq else ''
  main = (f'{crumbs}\n{top}\n{dirb}<div class="gd-cols"><article class="gd-art">'
          + (f'<div class="gd-bref"><p class="gd-k">{u["bref"]}</p><p>{bref}</p></div>' if bref else '') + corps + qa
          + f'<p class="gd-maj">{u["maj"].format(d=f"""<time datetime="{g["maj"]}">{jour(g["maj"], l)}</time>""")}, SoOrder</p></article>\n<aside class="gd-side">{aside}</aside></div>\n')
  if voir: main += f'<div class="gd-voir"><h2>{u["voir"]}</h2><div class="ty-links">' + ''.join(f'<a href="{lien(b1, l)}">{esc(a1)}</a>' for a1, b1 in voir) + '</div></div>\n'
  if g['type'] == 'categorie':
    autres = [(PAR[(l, c)]['fil'], base(l) + '/' + c) for c in CATS if c != p and (l, c) in PAR]
    if autres: main += f'<div class="gd-voir"><h2>{u["cats"]}</h2><div class="ty-links">' + ''.join(f'<a href="{b1}">{esc(a1)}</a>' for a1, b1 in autres) + '</div></div>\n'
  main += f'<div class="gd-fin"><p>{a[0]}<small>{a[2]}</small></p><div><a href="{ins}" class="btn-black">{a[1]}</a><a href="{lien("/demo", l)}" class="btn-line">{a[3]}</a></div></div>'
  i = h.index('<section class="pg"><div class="wrap pg-wrap">\n'); j = h.index('\n</div>\n</section>', i)
  h = h[:i] + '<section class="pg gd"><div class="wrap pg-wrap">\n' + main + h[j:]
  k = h.rfind('</style>', 0, h.find('</head>')); m = h.find('/* petits ecrans */'); k = m if 0 < m < k else k
  h = h[:k] + CSS + h[k:]
  # Scripts propres à la page
  js = ('<script src="/assets/annuaire.js" defer></script>\n' if dirb else '') + ('<script src="/assets/guides.js" defer></script>\n' if 'data-calcul=' in main else '')
  if js: h = h.replace('</body>', js + '</body>', 1)
  # Données pour Google et les assistants
  gr = [{'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k1 + 1, 'name': a1, 'item': SITE + b1} for k1, (a1, b1) in enumerate(fil + [(court, f'{base(l)}/{p}')])]}]
  org = {'@id': SITE + '/#organization'}
  if g['type'] in ('guide', 'categorie', 'reponse') or g.get('article'):
    gr.append({'@type': 'Article', 'headline': texte(g['h1'])[:110], 'description': g['desc'], 'inLanguage': l, 'mainEntityOfPage': url, 'datePublished': g.get('cree', g['maj']), 'dateModified': g['maj'], 'author': {'@type': 'Organization', 'name': 'SoOrder', 'url': SITE + '/'}, 'publisher': org, 'image': SITE + '/assets/og-soorder.jpg'})
  if g['type'] == 'terme':
    gs = SITE + lien('/glossaire', l); gr.append({'@type': 'DefinedTerm', 'name': g.get('fil') or g['h1'], 'description': texte(bref), 'url': url, 'inLanguage': l, 'inDefinedTermSet': {'@type': 'DefinedTermSet', '@id': gs, 'url': gs}})
  qs = [(texte(a1), texte(b1)) for a1, b1 in faq]
  if g['type'] == 'reponse': qs.insert(0, (texte(g['h1']), texte(bref)))
  if qs: gr.append({'@type': 'FAQPage', 'inLanguage': l, 'mainEntity': [{'@type': 'Question', 'name': a1, 'acceptedAnswer': {'@type': 'Answer', 'text': b1}} for a1, b1 in qs]})
  ld = '<script type="application/ld+json" data-gen="guide">' + json.dumps({'@context': 'https://schema.org', '@graph': gr}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
  h = h.replace('</head>', f'<link rel="canonical" href="{url}">\n{alt}<link rel="alternate" hreflang="x-default" href="{xd}">\n{ld}</head>', 1)
  h = h.replace('<head>', '<head>\n<!-- soorder-guide -->', 1)
  wr(fich(l, p), h); n += 1
for l in LANGS:
  f = fich(l, 'reponses'); R = [g for g in G if g['lang'] == l and g['type'] == 'reponse']
  if not R or not os.path.exists(f): continue
  h = rd(f); h = re.sub(r'<a class="adv-card" data-guide="1".*?</a>', '', h, flags=re.S)
  h = h.replace('<div class="adv-list">', '<div class="adv-list">' + ''.join(f'<a class="adv-card" data-guide="1" href="{base(l)}/{g["path"]}"><h2>{esc(g["h1"])}</h2><p>{texte(rendre(g)[0])}</p></a>' for g in R), 1); wr(f, h)
print('guides :', n, 'pages', {l: sum(1 for g in G if g['lang'] == l) for l in LANGS if any(g['lang'] == l for g in G)})
