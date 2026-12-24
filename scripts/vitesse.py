#!/usr/bin/env python3
"""Vitesse d'ouverture des pages. Deux moments, tous deux dans scripts/chaine.sh :
  python3 scripts/vitesse.py debut   avant la construction : remet les pages dans la forme que lisent les autres scripts
  python3 scripts/vitesse.py fin     après la construction, juste avant check_csp.py

Ce que fait « fin », sur toutes les pages :
- police en woff2, limitée aux graisses 300 à 800 (31 Ko au lieu de 39) ;
- pages de vente : assets/vente.css est écrit dans la page (une requête bloquante de moins) ;
- scripts et styles portent ?v=<empreinte> : après une publication, personne ne garde un ancien script avec une nouvelle page ;
- la page suivante est préparée d'avance (règles « speculationrules » pour Chrome, Edge et Android, assets/rapide.js pour Safari et Firefox) ;
- passage d'une page à l'autre en fondu court, plus d'en-tête qui réapparaît à chaque page, titres visibles tout de suite ;
- sw.js : nom de cache et liste de fichiers à jour."""
import glob, hashlib, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
PAGES = [f for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) if not os.path.relpath(f, ROOT).replace(os.sep, '/').startswith(('scripts/', 'node_modules/'))]
LINK = '<link rel="stylesheet" href="/assets/vente.css">'
INL = re.compile(r'<style data-fichier="/assets/vente\.css">.*?</style>', re.S)
VER = re.compile(r'((?:src|href)="/assets/[a-z0-9-]+\.(?:js|css))\?v=[0-9a-f]{8}"')
FONT = '<link rel="preload" href="/assets/fonts/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>'
HORS = ['/modeles/*', '/assets/*', '/merci*', '/*/merci*', '/paiement*', '/*/paiement*', '/statut*', '/*/statut*', '/*\\?(.+)']  # « ?(.+) » et non « ?* », qui correspond aussi à une adresse sans paramètre et bloque tout
REGLES = json.dumps({'prerender': [{'where': {'and': [{'href_matches': '/*'}] + [{'not': {'href_matches': x}} for x in HORS] + [{'not': {'selector_matches': '[download],[target=_blank]'}}]}, 'eagerness': 'moderate'}],
                     'prefetch': [{'where': {'href_matches': 'https://pro.soorder.ch/*'}, 'eagerness': 'moderate'}]}, separators=(',', ':'))
MARK, END = '/* vite */', '/* fin vite */'
CSS = (MARK + '@media (prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}'
       '::view-transition-old(root),::view-transition-new(root){animation-duration:.16s}'
       '.nav{animation:none}.rise{animation-duration:.55s;animation-delay:calc(var(--d,0s)*.4)}' + END)
def mini(css):
  css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
  css = re.sub(r'\s*\n\s*', '', css)
  return css.replace(';}', '}')

def debut():
  # L'annuaire est remplacé par un guide à la fin de la construction : la traduction repart de la page d'origine
  wr(os.path.join(ROOT, 'annuaire.html'), rd(os.path.join(ROOT, 'scripts', 'modeles', 'annuaire.html')))
  n = 0
  for f in PAGES:
    s = o = rd(f)
    s = VER.sub(r'\1"', INL.sub(LINK, s))
    s = re.sub(r'<!-- soorder-qr -->.*?<!-- /soorder-qr -->\n?|/\*qr\*/.*?/\*/qr\*/', '', s, flags=re.S)  # questions de build_questions.py
    s = s.replace('<main>', '').replace('</main>', '')
    if s != o: wr(f, s); n += 1
  print('vitesse, début :', n, 'pages remises en forme')

def fin():
  h8 = lambda b: hashlib.sha256(b).hexdigest()[:8]
  V = {os.path.basename(a): h8(open(a, 'rb').read()) for a in glob.glob(os.path.join(ROOT, 'assets', '*.js')) + glob.glob(os.path.join(ROOT, 'assets', '*.css'))}
  vente = '<style data-fichier="/assets/vente.css">' + mini(rd(os.path.join(ROOT, 'assets', 'vente.css'))) + '</style>'
  n = 0
  for f in PAGES:
    s = o = rd(f)
    if '</body>' not in s or 'location.replace(' in s[:1200]: continue
    s = re.sub(r'<link rel="preload" href="/assets/fonts/montserrat-latin\.woff2?" as="font" type="font/woff2?" crossorigin>', FONT, s)
    s = s.replace("url(/assets/fonts/montserrat-latin.woff) format('woff')", "url(/assets/fonts/montserrat-latin.woff2) format('woff2')")
    if INL.search(s): s = INL.sub(lambda m: vente, s, count=1)
    else: s = s.replace(LINK, vente, 1)
    s = s.replace('<script src="/assets/form.js"></script>', '<script src="/assets/form.js" defer></script>')
    # Styles : à la fin de la dernière feuille de la page
    if MARK in s: s = re.sub(re.escape(MARK) + '.*?' + re.escape(END), lambda m: CSS, s, count=1, flags=re.S)
    else:
      i = s.rfind('</style>', 0, s.find('</head>'))
      if i > 0 and '.nav{' in s: s = s[:i] + CSS + s[i:]
    # Préparation de la page suivante
    s = re.sub(r'<script type="speculationrules">.*?</script>\n?', '', s, flags=re.S)
    if '/assets/rapide.js' not in s: s = s.replace('</body>', '<script src="/assets/rapide.js" defer></script>\n</body>', 1)
    s = s.replace('</body>', f'<script type="speculationrules">{REGLES}</script>\n</body>', 1)
    # Contenu principal balisé : les robots et les lecteurs d'écran vont droit au texte
    i, j = s.find('<section class="pg'), s.find('<footer class="foot"')
    if i < 0:  # accueil, pages de vente, textes légaux : le menu fait partie du premier écran, il est donc compris
      m = re.search(r'<div class="s">\n(?:<div class="progress"[^>]*></div>\n)?', s); i = m.end() if m else -1
    if 0 < i < j and '<main' not in s: s = s[:i] + '<main>' + s[i:j] + '</main>' + s[j:]
    # Empreinte des fichiers
    s = VER.sub(r'\1"', s)
    s = re.sub(r'((?:src|href)="/assets/)([a-z0-9-]+\.(?:js|css))"', lambda m: f'{m.group(1)}{m.group(2)}?v={V[m.group(2)]}"' if m.group(2) in V else m.group(0), s)
    if s != o: wr(f, s); n += 1
  # Service worker : nom de cache lié aux fichiers, liste de départ avec les mêmes adresses que les pages
  p = os.path.join(ROOT, 'sw.js'); s = o = rd(p)
  s = re.sub(r"'/assets/([a-z0-9-]+\.js)(?:\?v=[0-9a-f]{8})?'", lambda m: f"'/assets/{m.group(1)}?v={V[m.group(1)]}'", s).replace("montserrat-latin.woff'", "montserrat-latin.woff2'")
  corps = re.sub(r"var V = '[^']*';", '', s)
  s = re.sub(r"var V = '[^']*';", f"var V = 'soorder-{h8((json.dumps(V, sort_keys=True) + corps).encode())}';", s, count=1)
  if s != o: wr(p, s)
  print('vitesse, fin :', n, 'pages,', len(V), 'fichiers avec empreinte')

if __name__ == '__main__': {'debut': debut, 'fin': fin}[sys.argv[1]]()
