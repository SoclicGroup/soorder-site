#!/usr/bin/env python3
"""Dernière passe sur toutes les pages : aperçus de partage cohérents.
- twitter:title et twitter:description reprennent og:title et og:description (les pages générées gardaient ceux du modèle) ;
- og:locale suit la langue du dossier (fr_CH, de_CH, it_CH, en_GB, pt_PT, es_ES).
À lancer en fin de chaîne, avant check_csp.py :  ... && python3 scripts/build_a11y.py && python3 scripts/build_coherence.py && python3 scripts/fix_meta.py && python3 scripts/fix_small_screens.py && python3 scripts/check_csp.py --fix"""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALE = {'fr': 'fr_CH', 'de': 'de_CH', 'it': 'it_CH', 'en': 'en_GB', 'pt': 'pt_PT', 'es': 'es_ES'}
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
  if rel.startswith(('scripts/', 'node_modules/')): continue
  s = o = open(f, encoding='utf-8').read()
  top = rel.split('/')[0]
  lang = top if top in LOCALE and top != 'fr' else 'fr'
  def get(k):
    m = re.search(r'<meta (?:name|property)="' + re.escape(k) + r'" content="([^"]*)"', s)
    return m.group(1) if m else None
  for src, dst in (('og:title', 'twitter:title'), ('og:description', 'twitter:description')):
    v = get(src)
    if v is not None and get(dst) is not None and get(dst) != v:
      s = re.sub(r'(<meta (?:name|property)="' + re.escape(dst) + r'" content=")[^"]*"', lambda m: m.group(1) + v + '"', s, count=1)
  if get('og:locale') is not None and get('og:locale') != LOCALE[lang]:
    s = re.sub(r'(<meta property="og:locale" content=")[^"]*"', lambda m: m.group(1) + LOCALE[lang] + '"', s, count=1)
  if s != o:
    open(f, 'w', encoding='utf-8').write(s); n += 1
print('aperçus de partage :', n, 'pages corrigées')
