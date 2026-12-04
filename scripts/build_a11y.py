#!/usr/bin/env python3
"""Vitesse et accessibilité, sur toutes les pages. À lancer en tout dernier (après build_geo.py).
- Dimensions des images (largeur et hauteur) : la page ne saute plus pendant le chargement.
- Titres du pied de page en h2 (plus de saut de niveau h2 vers h4 pour les lecteurs d'écran).
- Gris trop clair remplacé par un gris lisible (contraste WCAG AA).
- Lien « Aller au contenu » pour le clavier, contour visible au clavier, logo cliquable sur 44 px de haut.
Le contrôle complet se fait avec l'audit (voir README)."""
import glob, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda f: open(f, encoding='utf-8').read()
SIZES = {}
def size(src):
  if src in SIZES: return SIZES[src]
  f = os.path.join(ROOT, src.lstrip('/'))
  wh = None
  if os.path.exists(f):
    if f.endswith('.svg'):
      m = re.search(r'viewBox="[\d.\s-]*?\s([\d.]+)\s+([\d.]+)"', rd(f))
      if m: wh = (round(float(m.group(1))), round(float(m.group(2))))
    else:
      try: wh = Image.open(f).size
      except Exception: wh = None
  SIZES[src] = wh
  return wh

CSS = (':where(img[width][height]){height:auto}'
       ':where(a,button,summary,[tabindex]):focus-visible{outline:2.5px solid #00a866;outline-offset:2px;border-radius:4px}'
       '.skip{position:absolute;left:12px;top:-60px;z-index:100;background:#000;color:#fff;padding:10px 16px;border-radius:10px;font-weight:700;text-decoration:none}.skip:focus{top:12px}'
       '.nav-logo{display:inline-flex;align-items:center;min-height:44px}'
       '.qa summary{min-height:28px}.foot h2.foot-h{margin:0 0 20px;font-size:14px;font-weight:700;letter-spacing:2px;color:#00d782}')
SKIP = {'fr': 'Aller au contenu', 'de': 'Zum Inhalt', 'it': 'Vai al contenuto', 'en': 'Skip to content', 'pt': 'Ir para o conteúdo', 'es': 'Ir al contenido'}
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  if '/scripts/' in f.replace(os.sep, '/'): continue
  s = o = rd(f)
  if '</style>' in s and 'focus-visible{outline:2.5px' not in s: s = s.replace('</style>', CSS + '</style>', 1)
  if '</style>' in s and '.qa summary{min-height:28px}' not in s: s = s.replace('</style>', '.qa summary{min-height:28px}</style>', 1)
  # Images locales sans dimensions
  def dims(m):
    t = m.group(0)
    if ' width=' in t or ' height=' in t: return t
    src = re.search(r'src="(/[^"?#]+)"', t)
    wh = size(src.group(1)) if src else None
    return t.replace('<img ', f'<img width="{wh[0]}" height="{wh[1]}" ', 1) if wh else t
  s = re.sub(r'<img [^>]*>', dims, s)
  # Pied de page : h4 vers h2
  a = s.find('<footer'); b = s.find('</footer>', a)
  if a >= 0 and b > a:
    seg = re.sub(r'<h4>(.*?)</h4>', r'<h2 class="foot-h">\1</h2>', s[a:b])
    s = s[:a] + seg + s[b:]
  # Gris trop clair
  s = s.replace('#8a918d', '#646b67').replace('#6b726e', '#5f6661')
  s = s.replace('.scr-kicker{', '.scr-kicker{color:#0a6b43!important;', 1) if '.scr-kicker{color:#0a6b43' not in s else s
  # Lien d'évitement vers le titre principal
  lang = (re.search(r'<html lang="([a-z]{2})', s) or [None, 'fr'])[1]
  if 'class="skip"' not in s and re.search(r'<h1[ >]', s) and '<body>' in s:
    h1 = re.search(r'<h1\b[^>]*>', s).group(0)
    hid = (re.search(r'\bid="([^"]+)"', h1) or [None, None])[1]
    if not hid: s = s.replace(h1, h1.replace('<h1', '<h1 id="contenu" tabindex="-1"', 1), 1); hid = 'contenu'
    s = s.replace('<body>', f'<body>\n<a class="skip" href="#{hid}">{SKIP.get(lang, SKIP["fr"])}</a>', 1)
  if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print('accessibilité :', n, 'pages mises à jour')
