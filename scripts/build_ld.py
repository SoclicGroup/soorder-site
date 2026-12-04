# Données structurées (schema.org) pour Google, sur les pages qui n'en ont pas encore :
# fil d'Ariane sur toutes, questions-réponses (FAQPage) quand la page en contient, article pour les articles du blog.
# À lancer après build_pages.py et build_i18n.py.
import glob, html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = {'fr': 'Accueil', 'de': 'Startseite', 'it': 'Home', 'en': 'Home', 'pt': 'Início', 'es': 'Inicio'}
ORG = {'@id': 'https://soorder.ch/#organization'}
text = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  s = o = open(f, encoding='utf-8').read()
  # Nos blocs (data-gen) sont refaits à chaque fois : une page traduite ne garde pas ceux de la page française
  s = re.sub(r'<script type="application/ld\+json" data-gen="ld">.*?</script>\n?', '', s, flags=re.S)
  if 'application/ld+json' in s or 'noindex' in s or '<h1' not in s:
    if s != o: open(f, 'w', encoding='utf-8').write(s)
    continue
  can = re.search(r'<link rel="canonical" href="(https://soorder\.ch[^"]*)">', s)
  lang = (re.search(r'<html lang="([a-z]{2})', s) or [None, 'fr'])[1]
  if not can: continue
  url = can.group(1)
  h1 = text(re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1))
  if not h1: continue
  home = 'https://soorder.ch/' + ('' if lang == 'fr' else lang + '/')
  graph = [{'@type': 'BreadcrumbList', 'itemListElement': [
    {'@type': 'ListItem', 'position': 1, 'name': HOME.get(lang, 'Accueil'), 'item': home},
    {'@type': 'ListItem', 'position': 2, 'name': h1, 'item': url}]}]
  qa = [(text(q), text(a)) for q, a in re.findall(r'<details>\s*<summary>(.*?)</summary>\s*(.*?)</details>', s, re.S)]
  qa = [(q, a) for q, a in qa if q and a][:30]
  if len(qa) >= 2:
    graph.append({'@type': 'FAQPage', 'inLanguage': lang, 'mainEntity': [
      {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]})
  if re.search(r'/article-[^/]+\.html$', f) or '/conseils/' in f.replace(os.sep, '/'):
    graph.append({'@type': 'Article', 'headline': h1[:110], 'inLanguage': lang, 'mainEntityOfPage': url, 'publisher': ORG, 'author': ORG,
                  'image': 'https://soorder.ch/assets/og-soorder.jpg'})
  # Glossaire : l'index est un DefinedTermSet, chaque page de terme un DefinedTerm (avec le fil d'Ariane sur 3 niveaux)
  gset = home + 'glossaire'
  if '<dl class="gl-list">' in s:
    terms = re.findall(r'<div class="gl-item" id="([^"]+)"><dt>(.*?)</dt><dd><p>(.*?)</p>', s, re.S)
    graph.append({'@type': 'DefinedTermSet', '@id': gset, 'name': h1, 'inLanguage': lang, 'url': url, 'hasDefinedTerm': [
      {'@type': 'DefinedTerm', 'name': text(t), 'description': text(d), 'url': gset + '/' + i, 'inDefinedTermSet': gset} for i, t, d in terms]})
  m = re.search(r'<article class="gl-term">.*?<p class="gl-def">(.*?)</p>', s, re.S)
  if m:
    gname = {'de': 'Glossar', 'it': 'Glossario', 'en': 'Glossary'}.get(lang, 'Glossaire')
    graph[0]['itemListElement'] = [graph[0]['itemListElement'][0], {'@type': 'ListItem', 'position': 2, 'name': gname or 'Glossaire', 'item': gset},
                                   {'@type': 'ListItem', 'position': 3, 'name': h1, 'item': url}]
    graph.append({'@type': 'DefinedTerm', 'name': h1, 'description': text(m.group(1)), 'url': url, 'inLanguage': lang,
                  'inDefinedTermSet': {'@type': 'DefinedTermSet', '@id': gset, 'url': gset}})
  # Centre d'aide : chaque guide est un HowTo (étapes et capture)
  m = re.search(r'<ol class="hiw-steps aide-steps"[^>]*>(.*?)</ol>', s, re.S)
  if m:
    img = re.search(r'<div class="aide-figs[^"]*"><figure><img[^>]*src="(/assets/aide/[^"]+)"', s)
    how = {'@type': 'HowTo', 'name': h1, 'inLanguage': lang, 'url': url,
           'step': [{'@type': 'HowToStep', 'position': i + 1, 'text': text(x)} for i, x in enumerate(re.findall(r'<li>(.*?)</li>', m.group(1), re.S))]}
    if img: how['image'] = 'https://soorder.ch' + img.group(1)
    graph.append(how)
  ld = '<script type="application/ld+json" data-gen="ld">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'
  s = s.replace('</head>', ld + '</head>', 1)
  open(f, 'w', encoding='utf-8').write(s); n += 1
print(n, 'pages avec données structurées ajoutées')
