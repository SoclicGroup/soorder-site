#!/usr/bin/env python3
"""Versions allemande, italienne et anglaise des pages annuaire, vitrine, statut, paiement, 404 et des pages d'annuaire par ville.
Le français reste la source : relancer après toute modification (depuis la racine du site) :
  python3 scripts/build_seo.py && python3 scripts/build_i18n.py
Les textes d'en-tête et de pied de page sont repris des pages d'accueil déjà traduites (de/index.html, it/index.html)."""
import os, re, glob, html
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://soorder.ch'
LANGS = {'de': 'de-CH', 'it': 'it-CH', 'en': 'en'}
PAGES = ['marques', 'suppression-compte', 'aide', 'avant-apres', 'lettre', 'questions-restaurateurs', 'institutions', 'livreurs', 'merci', 'application', 'calendrier-saison', 'calendrier-restauration', 'guide-excel', 'integrations', 'reponses', 'ia', 'hors-ligne', 'outils-fournisseurs', 'apercu-catalogue', 'fiduciaires', 'annuaire', 'paiement', 'statut', 'vitrine', '404', 'calculateur', 'comparatif', 'types-de-restaurant', 'glossaire', 'securite', 'devenir-fournisseur', 'questions-fournisseurs', 'modeles-gratuits', 'comment-ca-marche', 'fournisseurs-bio', 'fournisseurs-halal', 'fournisseurs-locaux', 'fournisseurs-sans-gluten', 'chaines-et-cuisines-centrales', 'conseils-achats', 'metiers', 'demo', 'crm-fournisseurs', 'inviter-mon-fournisseur', 'ambassadeur', 'nouveautes']
# Pages qui existent dans les deux langues (chemins sans extension)
TRANSLATED = {'/marques', '/suppression-compte', '/aide', '/avant-apres', '/lettre', '/questions-restaurateurs', '/institutions', '/livreurs', '/merci', '/application', '/calendrier-saison', '/calendrier-restauration', '/guide-excel', '/integrations', '/reponses', '/ia', '/hors-ligne', '/outils-fournisseurs', '/apercu-catalogue', '/fiduciaires', '/', '/restaurateurs', '/fournisseurs', '/parrainage', '/cgu', '/confidentialite', '/mentions-legales', '/annuaire', '/statut', '/paiement', '/vitrine', '/calculateur', '/comparatif', '/types-de-restaurant', '/glossaire', '/securite', '/devenir-fournisseur', '/questions-fournisseurs', '/modeles-gratuits', '/comment-ca-marche', '/fournisseurs-bio', '/fournisseurs-halal', '/fournisseurs-locaux', '/fournisseurs-sans-gluten', '/chaines-et-cuisines-centrales', '/conseils-achats', '/metiers', '/demo', '/crm-fournisseurs', '/inviter-mon-fournisseur', '/ambassadeur', '/nouveautes'}
EN = {'/marques', '/suppression-compte', '/aide', '/avant-apres', '/lettre', '/questions-restaurateurs', '/institutions', '/livreurs', '/merci', '/application', '/calendrier-saison', '/calendrier-restauration', '/guide-excel', '/integrations', '/reponses', '/ia', '/hors-ligne', '/outils-fournisseurs', '/apercu-catalogue', '/fiduciaires', '/', '/restaurateurs', '/fournisseurs', '/parrainage', '/cgu', '/confidentialite', '/mentions-legales', '/annuaire', '/statut', '/paiement', '/vitrine', '/calculateur', '/comparatif', '/types-de-restaurant', '/glossaire', '/securite', '/devenir-fournisseur', '/questions-fournisseurs', '/modeles-gratuits', '/comment-ca-marche', '/fournisseurs-bio', '/fournisseurs-halal', '/fournisseurs-locaux', '/fournisseurs-sans-gluten', '/chaines-et-cuisines-centrales', '/conseils-achats', '/metiers', '/demo', '/crm-fournisseurs', '/inviter-mon-fournisseur', '/ambassadeur', '/nouveautes'}
has_en = lambda p: p in EN or p.startswith(('/fournisseurs-restaurants/', '/prix-fournisseurs', '/type-restaurant/', '/conseils/', '/metiers/', '/reponses/', '/institutions/', '/glossaire/', '/aide/'))
norm = lambda s: ' '.join(s.split())


class Texts(HTMLParser):
  SKIP = {'script', 'style', 'svg'}
  def __init__(self):
    super().__init__(convert_charrefs=True); self.stack = []; self.out = []
  def handle_starttag(self, t, a):
    if t not in ('br', 'img', 'meta', 'link', 'input', 'source', 'hr', 'path', 'circle', 'rect'): self.stack.append(t)
    for k, v in a:
      if k in ('placeholder', 'title', 'aria-label', 'alt') and v: self.out.append(norm(v))
  def handle_endtag(self, t):
    while self.stack and self.stack[-1] != t: self.stack.pop()
    if self.stack: self.stack.pop()
  def handle_data(self, d):
    if not any(x in self.SKIP for x in self.stack) and norm(d): self.out.append(norm(d))

def texts(h):
  p = Texts(); p.feed(h); return p.out

def chrome_dict():
  """Aligne l'en-tête et le pied de page français avec ceux des pages d'accueil traduites."""
  d = {l: {} for l in LANGS}
  fr = open(f'{ROOT}/index.html', encoding='utf-8').read()
  for l in LANGS:
    tl = open(f'{ROOT}/{l}/index.html', encoding='utf-8').read()
    for tag in ('header', 'footer'):
      a = texts(fr[fr.find('<' + tag):fr.find('</' + tag + '>')])
      b = texts(tl[tl.find('<' + tag):tl.find('</' + tag + '>')])
      if len(a) == len(b): d[l].update({x: y for x, y in zip(a, b) if x != y})
  for line in list(open(f'{ROOT}/scripts/i18n_pages.txt', encoding='utf-8')) + list(open(f'{ROOT}/scripts/i18n_gen.txt', encoding='utf-8')):
    p = line.rstrip('\n').split('|')
    if len(p) >= 3: d['de'][p[0]] = p[1]; d['it'][p[0]] = p[2]
    if len(p) == 4: d['en'][p[0]] = p[3]
  return d

def path_of(fr_file):
  rel = os.path.relpath(fr_file, ROOT).replace(os.sep, '/')
  rel = rel[:-5] if rel.endswith('.html') else rel
  if rel == 'index': return '/'
  return '/' + (rel[:-5] if rel.endswith('/index') else rel)

def tr_path(href, l):
  m = re.match(r'^(/[^?#]*)([?#].*)?$', href)
  if not m: return href
  p, rest = m.group(1), m.group(2) or ''
  if re.match(r'^/(de|it|en)(/|$)', p): return href
  base = p[:-5] if p.endswith('.html') else p
  if base == '/index': base = '/'
  if base in TRANSLATED or base.startswith(('/fournisseurs-restaurants/', '/prix-fournisseurs', '/type-restaurant/', '/conseils/', '/metiers/', '/reponses/', '/institutions/', '/glossaire/', '/aide/')):
    return ('/' + l + '/' if base == '/' else '/' + l + base) + rest
  return href

def lang_menu(h, p, cur):
  alt = {'fr': p, 'de': '/de/' if p == '/' else '/de' + p, 'it': '/it/' if p == '/' else '/it' + p, 'en': ('/en/' if p == '/' else '/en' + p) if has_en(p) else p}
  names = {'fr': ('fr', 'Français'), 'de': ('de-CH', 'Deutsch'), 'it': ('it-CH', 'Italiano'), 'en': ('en', 'English')}
  cur_attr = ' aria-current="true"'
  menu = '<div class="lang-menu">' + ''.join(f'<a href="{alt[k]}" lang="{v[0]}"{cur_attr if k == cur else ""}>{v[1]}</a>' for k, v in names.items()) + '</div>'
  h = re.sub(r'<div class="lang-menu">.*?</div>', menu, h, count=1, flags=re.S)
  h = re.sub(r'(<details class="lang"><summary[^>]*>.*?<span>)[A-Z]{2}(</span>)', lambda m: m.group(1) + cur.upper() + m.group(2), h, count=1, flags=re.S)
  links = ''.join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{alt[k]}">\n' for k in ('fr', 'de', 'it') ) + (f'<link rel="alternate" hreflang="en" href="{SITE}{alt["en"]}">\n' if has_en(p) else '') + f'<link rel="alternate" hreflang="x-default" href="{SITE}{p}">\n'
  h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', '', h)
  self_url = SITE + alt[cur]
  if '<link rel="canonical"' in h: h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{self_url}">', h, count=1)
  elif 'noindex' not in h[:h.find('</head>')]: h = h.replace('</head>', f'<link rel="canonical" href="{self_url}">\n</head>', 1)
  if 'noindex' not in h[:h.find('</head>')]: h = h.replace('</head>', links + '</head>', 1)
  return h

def add_i18n_js(h):
  if '/assets/i18n.js' in h or not re.search(r'<script src="/assets/(annuaire|paiement|statut|vitrine|prix)\.js"', h): return h
  return re.sub(r'(<script src="/assets/(?:annuaire|paiement|statut|vitrine)\.js")', r'<script src="/assets/i18n.js" defer></script>\n\1', h, count=1)

def translate(h, d, l):
  # Le texte de la page peut contenir des entités (&#x27; pour l'apostrophe, &amp;) alors que le dictionnaire contient
  # les vrais caractères : on cherche aussi la version décodée, et la traduction est alors ré-encodée pour le HTML.
  def text(seg):
    k = norm(seg)
    if k and k not in d and html.unescape(k) in d:
      lead = seg[:len(seg) - len(seg.lstrip())]; trail = seg[len(seg.rstrip()):]
      return lead + html.escape(d[html.unescape(k)], quote=False) + trail
    if k and k not in d and ' | ' in k:  # titres « Page | SoOrder » : chaque partie traduite séparément
      parts = k.split(' | ')
      if any(x in d for x in parts):
        lead = seg[:len(seg) - len(seg.lstrip())]; trail = seg[len(seg.rstrip()):]
        return lead + ' | '.join(d.get(x, x) for x in parts) + trail
    if not k or k not in d: return seg
    lead = seg[:len(seg) - len(seg.lstrip())]; trail = seg[len(seg.rstrip()):]
    return lead + d[k] + trail
  def attr(m):
    k = norm(m.group(2))
    v = d.get(k)
    if v is None and html.unescape(k) in d: v = html.escape(d[html.unescape(k)], quote=False)
    if v is None and ' | ' in k and any(x in d for x in k.split(' | ')): v = ' | '.join(d.get(x, x) for x in k.split(' | '))
    return m.group(1) + ((v if v is not None else m.group(2)).replace('"', '&quot;')) + '"'
  out, skip = [], False
  for part in re.split(r'(<[^>]+>)', h):
    if part.startswith('<'):
      tag = part[1:].split()[0].lower().rstrip('>') if len(part) > 1 else ''
      if tag in ('script', 'style'): skip = True
      elif tag in ('/script', '/style'): skip = False
      part = re.sub(r'((?:placeholder|title|aria-label|alt|content)=")([^"]*)"', attr, part)
      part = re.sub(r'href="(/[^"]*)"', lambda m: f'href="{tr_path(m.group(1), l)}"', part)
      part = re.sub(r'(src="/assets/(?:aide|vente)/[a-z0-9_]+)_fr\.webp"', lambda m: f'{m.group(1)}_{l}.webp"', part)  # captures du centre d'aide dans la langue de la page
      part = re.sub(r'(href="/modeles/[a-z-]+)-fr\.(pdf|xlsx)"', lambda m: f'{m.group(1)}-{l}.{m.group(2)}"', part)  # modèles PDF dans la langue de la page
      out.append(part)
    else:
      out.append(part if skip else text(part))
  h = ''.join(out)
  h = re.sub(r'<html lang="[^"]*"', f'<html lang="{LANGS[l]}"', h, count=1)
  h = re.sub(r'(<meta property="og:url" content=")https://soorder\.ch(/[^"]*)"', lambda m: m.group(1) + SITE + tr_path(m.group(2), l) + '"', h)
  return h

def main():
  d = chrome_dict()
  frs = [f'{ROOT}/{p}.html' for p in PAGES] + sorted(glob.glob(f'{ROOT}/fournisseurs-restaurants/*.html')) + sorted(glob.glob(f'{ROOT}/prix-fournisseurs/*.html')) + sorted(glob.glob(f'{ROOT}/type-restaurant/*.html')) + sorted(glob.glob(f'{ROOT}/conseils/*.html')) + sorted(glob.glob(f'{ROOT}/metiers/*.html')) + sorted(glob.glob(f'{ROOT}/reponses/*.html')) + sorted(glob.glob(f'{ROOT}/institutions/*.html')) + sorted(glob.glob(f'{ROOT}/glossaire/*.html')) + sorted(glob.glob(f'{ROOT}/aide/*.html'))
  n = 0
  for f in frs:
    p = path_of(f)
    if '<!-- soorder-guide -->' in open(f, encoding='utf-8').read(400): continue  # guide rédigé langue par langue : voir scripts/guides/ et build_guides.py
    src = add_i18n_js(open(f, encoding='utf-8').read())
    open(f, 'w', encoding='utf-8').write(lang_menu(src, p, 'fr'))
    for l in LANGS:
      out = f'{ROOT}/{l}/' + os.path.relpath(f, ROOT).replace(os.sep, '/')
      seo = p.startswith(('/fournisseurs-restaurants/', '/prix-fournisseurs'))
      base = open(out, encoding='utf-8').read() if seo and os.path.exists(out) else src  # pages SEO : déjà écrites dans la langue par build_seo.py
      h = lang_menu(translate(add_i18n_js(base), d[l], l), p, l)
      os.makedirs(os.path.dirname(out), exist_ok=True)
      open(out, 'w', encoding='utf-8').write(h); n += 1
  print(n, 'pages traduites')

if __name__ == '__main__':
  main()
