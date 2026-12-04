#!/usr/bin/env python3
"""Pages écrites directement en allemand et en italien (mots-clés de Suisse alémanique et du Tessin), sans équivalent français.
Contenu dans pages_content6.py (NATIVE). À lancer après build_i18n.py :
  ... && python3 scripts/build_i18n.py && python3 scripts/build_native.py && python3 scripts/selfhost_fonts.py && ..."""
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages_content6 import NATIVE
SITE = 'https://soorder.ch'
q = lambda x: html.escape(x, quote=True)
ASK = {'de': ('Häufige Fragen', 'Mehr dazu', 'Jetzt starten'), 'it': ('Domande frequenti', 'Per saperne di più', 'Iniziare ora')}
for l, slug, title, desc, h1, intro, secs, faq, links in NATIVE:
  tpl = open(os.path.join(ROOT, l, 'integrations.html'), encoding='utf-8').read()
  url = f'{SITE}/{l}/{slug}'
  h = re.sub(r'<title>.*?</title>', f'<title>{q(title)}</title>', tpl, count=1, flags=re.S)
  h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{q(desc)}">', h, count=1)
  h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{q(title)}">', h, count=1)
  h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{q(desc)}">', h, count=1)
  h = re.sub(r'(<meta property="og:url" content=")[^"]*"', rf'\g<1>{url}"', h, count=1)
  h = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>\n?', '', h)
  h = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>\n?', '', h, flags=re.S)
  h = h.replace('</head>', f'<link rel="canonical" href="{url}">\n<link rel="alternate" hreflang="{"de-CH" if l == "de" else "it-CH"}" href="{url}">\n</head>', 1)
  # Menu des langues : cette page pour sa langue, l'accueil pour les autres
  h = re.sub(r'(<div class="lang-menu">)(.*?)(</div>)', lambda m: m.group(1) + re.sub(r'href="[^"]*" lang="([A-Za-z-]+)"', lambda a: f'href="{url[len(SITE):] if a.group(1).startswith(l) else ("/" if a.group(1) == "fr" else "/" + a.group(1)[:2] + "/")}" lang="{a.group(1)}"', m.group(2)) + m.group(3), h, count=1, flags=re.S)
  body = (f'<div class="pg-head"><h1>{q(h1)}</h1><p>{q(intro)}</p></div>\n<div class="sec-list">'
          + ''.join(f'<div><h2>{q(a)}</h2><p>{q(b)}</p></div>' for a, b in secs) + '</div>\n'
          + f'<h2 class="ty-sub">{ASK[l][0]}</h2><div class="qa">' + ''.join(f'<details><summary>{q(a)}</summary><p>{q(b)}</p></details>' for a, b in faq) + '</div>\n'
          + f'<h2 class="ty-sub">{ASK[l][1]}</h2><div class="ty-links">' + ''.join(f'<a href="{p}">{q(t)}</a>' for t, p in links) + '</div>\n'
          + f'<div class="pg-cta"><a href="https://pro.soorder.ch/#/inscription" class="btn-black">{ASK[l][2]}</a></div>')
  a = h.index('<section class="pg"><div class="wrap pg-wrap">\n') + len('<section class="pg"><div class="wrap pg-wrap">\n')
  b = h.index('\n</div>\n</section>', a)
  h = h[:a] + body + h[b:]
  # Le contenu vient d'une page déjà traduite : pas de script propre à la page d'origine
  open(os.path.join(ROOT, l, slug + '.html'), 'w', encoding='utf-8').write(h)
print('pages natives :', len(NATIVE))
