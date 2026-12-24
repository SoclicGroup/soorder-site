#!/usr/bin/env python3
"""Quelles pages Google garde, langue par langue. Moins de pages, mais de vraies pages :
- français et allemand : tout, sauf les définitions de quelques lignes et les pages vides ;
- italien : pages principales, métiers, institutions, réponses et guides ;
- anglais : pages principales ; portugais et espagnol : pages de vente, application, questions.
Les autres pages restent en ligne pour les visiteurs, avec « noindex, follow ». Une page « guide » (scripts/guides/) est toujours gardée.
Les versions de langue (hreflang) ne citent que des pages gardées. Appelé par build_geo.py avant le plan du site."""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ('de', 'it', 'en', 'pt', 'es')
VENTE = {'', 'restaurateurs', 'fournisseurs', 'application', 'comment-ca-marche', 'demo', 'questions-restaurateurs', 'questions-fournisseurs', 'inviter-mon-fournisseur', 'devenir-fournisseur', 'mentions-legales', 'confidentialite', 'cgu'}
EN = VENTE | {'integrations', 'comparatif', 'calendrier-saison', 'calendrier-restauration', 'modeles-gratuits', 'institutions', 'metiers', 'ia', 'securite', 'livreurs', 'glossaire', 'reponses', 'parrainage', 'chaines-et-cuisines-centrales', 'calculateur', 'crm-fournisseurs', 'nouveautes'}
# Pages trop courtes ou sans intérêt dans une recherche, dans toutes les langues (sauf si un guide les remplace)
COURTES = {'suppression-compte', 'annuaire', 'fournisseurs-bio', 'fournisseurs-halal', 'fournisseurs-locaux', 'fournisseurs-sans-gluten', 'conseils-achats', 'lettre'}
def garde(l, p, guide):
  if guide: return True
  if p in COURTES or p.startswith(('glossaire/', 'type-restaurant/', 'conseils/', 'fournisseurs-restaurants/')): return False
  if l in ('fr', 'de'): return True
  if l == 'it': return not p.startswith('aide/')
  if l == 'en': return p in EN
  return p in VENTE
def lang_path(f):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')[:-5]
  l, p = (rel.split('/', 1) + [''])[:2] if rel.split('/')[0] in LANGS else ('fr', rel)
  return l, ('' if p == 'index' else p[:-5] if p.endswith('/index') else p)
def appliquer():
  P = {}
  for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
    if '/scripts/' in f.replace(os.sep, '/') or '/node_modules/' in f: continue
    s = open(f, encoding='utf-8').read()
    if '</head>' not in s or 'location.replace(' in s[:1200]: continue  # ancienne adresse redirigée : rien à indexer
    P[f] = (s, *lang_path(f))
  idx = set(); n = 0
  for f, (s, l, p) in P.items():
    guide = '<!-- soorder-guide -->' in s[:400]; vit = '<!-- soorder-vitrine -->' in s[:400]
    m = re.search(r'<meta name="robots" content="([^"]*)"', s); deja = bool(m and 'noindex' in m.group(1))
    # Une page déjà retirée pour une autre raison (ville sans fournisseur, page technique) le reste, sauf celles que cette règle gère
    auto = 'data-idx="1"' in s[:9000]
    ok = guide or vit or (garde(l, p, False) and (not deja or auto))
    if ok: idx.add((l, p))
    if not ok and not deja: P[f] = (re.sub(r'<meta name="robots" content="[^"]*"[^>]*>', '<meta name="robots" content="noindex, follow" data-idx="1">', s, count=1) if m else s.replace('</title>', '</title><meta name="robots" content="noindex, follow" data-idx="1">', 1), l, p)
    elif ok and auto: P[f] = (re.sub(r'<meta name="robots" content="[^"]*"[^>]*>', '<meta name="robots" content="index, follow, max-image-preview:large">', s, count=1), l, p)
  for f, (s, l, p) in P.items():
    def alt(m):
      u = re.sub(r'^https://soorder\.ch/?', '', m.group(1)); a = u.split('/', 1); k = (a[0], a[1] if len(a) > 1 else '') if a[0] in LANGS else ('fr', u)
      return m.group(0) if (l, p) in idx and k in idx else ''
    t = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="([^"]*)">\n?', alt, s)
    if t != open(f, encoding='utf-8').read(): open(f, 'w', encoding='utf-8').write(t); n += 1
  par = {x: sum(1 for l, _ in idx if l == x) for x in ('fr',) + LANGS}
  print('indexation :', len(idx), 'pages gardées', par, '-', n, 'pages modifiées')
if __name__ == '__main__': appliquer()
