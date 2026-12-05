#!/usr/bin/env python3
"""Petits écrans (320 à 420 px de large) : l'en-tête, les grands titres et les rangées de boutons tiennent dans la largeur.
Ajoute un court bloc de style à la fin de la feuille de style de chaque page, entre deux commentaires repères ;
relancé, il remplace le bloc existant. À lancer en fin de génération :  python3 scripts/fix_small_screens.py"""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK, END = '/* petits ecrans */', '/* fin petits ecrans */'
CSS = (MARK
  # toutes largeurs : le texte des cartes de prime ne passe plus sous l'image, un long mot allemand ne déborde plus sur la colonne voisine
  + '.amt-card p{padding-right:120px}.faq-side .h2{overflow-wrap:break-word;-webkit-hyphens:auto;hyphens:auto}'
  + '@media (max-width:420px){.amt-card img{width:96px;height:96px}.amt-card p{padding-right:84px}li{overflow-wrap:break-word}.nav{gap:12px}.nav .btn-green{padding:0 13px;font-size:13px}.h1{font-size:clamp(34px,12.4vw,52px)}.h2{font-size:clamp(27px,9.6vw,38px)}'
  + 'h1,h2,h3,.how-sub{overflow-wrap:break-word;-webkit-hyphens:auto;hyphens:auto}.dc-row,.dc-dates{flex-wrap:wrap}}'
  + '@media (max-width:345px){.nav{gap:8px}.nav-logo img{height:17px}.nav .btn-green{padding:0 10px;font-size:12.5px}.lang summary{padding:0 9px}}'
  + END)
OLD = re.compile(re.escape(MARK) + r'.*?(?:' + re.escape(END) + r'|hyphens:auto\}\})', re.S)
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
  if rel.startswith(('scripts/', 'node_modules/')): continue
  s = o = open(f, encoding='utf-8').read()
  if '</style>' not in s or '.nav{' not in s: continue
  if MARK in s: s = OLD.sub(lambda m: CSS, s, count=1)
  else:
    i = s.rfind('</style>', 0, s.find('</head>') if '</head>' in s else len(s))
    if i < 0: continue
    s = s[:i] + CSS + s[i:]
  if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print('petits écrans :', n, 'pages mises à jour')
