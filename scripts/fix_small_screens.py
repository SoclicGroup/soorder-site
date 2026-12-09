#!/usr/bin/env python3
"""Petits écrans (320 à 420 px de large) : l'en-tête, les grands titres et les rangées de boutons tiennent dans la largeur.
Ajoute un court bloc de style à la fin de la feuille de style de chaque page, entre deux commentaires repères ;
relancé, il remplace le bloc existant. À lancer en fin de génération :  python3 scripts/fix_small_screens.py"""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK, END = '/* petits ecrans */', '/* fin petits ecrans */'
# Césure des titres : seulement pour les très longs mots (composés allemands), jamais « com-mander » ni « Soor-der ».
LIMIT = 'hyphenate-limit-chars:16 6 6;-webkit-hyphenate-limit-before:6;-webkit-hyphenate-limit-after:6'
CSS = (MARK
  # toutes largeurs : le texte des cartes de prime ne passe plus sous l'image, un long mot allemand ne déborde plus sur la colonne voisine
  + '.amt-card p{padding-right:120px}.faq-side .h2{overflow-wrap:break-word;-webkit-hyphens:auto;hyphens:auto;' + LIMIT + '}'
  # carte « application » : le texte du haut ne passe plus sur le citron
  + '@media (max-width:1100px){.app .eyebrow{padding-right:70px}}'
  # tuiles de produits sur téléphone : le nom ne passe plus sur la photo
  + '@media (max-width:640px){.tile{aspect-ratio:auto;padding:16px 16px 18px}.tile img{width:100%;aspect-ratio:1/1;flex-shrink:0;margin-top:0}'
  + '.tile b{margin-top:12px;font-size:20px}.tile span{font-size:14px}}'
  + '@media (max-width:420px){.amt-card img{width:96px;height:96px}.amt-card p{padding-right:84px}li{overflow-wrap:break-word}.nav{gap:12px}.nav .btn-green{padding:0 13px;font-size:13px}.h1{font-size:clamp(34px,12.4vw,52px)}.h2{font-size:clamp(27px,9.6vw,38px)}'
  + 'h1,h2,h3,.how-sub{overflow-wrap:break-word;-webkit-hyphens:auto;hyphens:auto;' + LIMIT + '}.dc-row,.dc-dates{flex-wrap:wrap}}'
  # très petits écrans (320 px) : les mots de 12 lettres et plus peuvent être coupés avec un trait d'union, le titre des cartes de prix rétrécit
  + '@media (max-width:345px){.nav{gap:8px}.nav-logo img{height:17px}.nav .btn-green{padding:0 10px;font-size:12.5px}.lang summary{padding:0 9px}'
  + 'h1,h2,h3,.how-sub,li{-webkit-hyphens:auto;hyphens:auto;hyphenate-limit-chars:12 5 5;-webkit-hyphenate-limit-before:5;-webkit-hyphenate-limit-after:5}.pr-card h3{font-size:24px;max-width:74%}.tile{padding:14px 12px 16px}.tile b{font-size:18px}}'
  # cartes de prix sur les plus petits téléphones : le fruit rétrécit pour laisser le titre et l'étiquette dégagés
  + '@media (max-width:359px){.pr-fruit{width:96px;height:96px}.pr-b .pr-fruit{width:84px!important;height:130px!important;right:4px!important;top:-12px!important}}'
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
