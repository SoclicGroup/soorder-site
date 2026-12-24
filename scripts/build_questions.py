#!/usr/bin/env python3
"""Ajoute les questions fréquentes de scripts/guides/questions.txt aux pages courtes (métiers, institutions, application…).
build_ld.py les transforme ensuite en données FAQPage pour Google. vitesse.py debut les enlève avant la construction suivante.
À lancer après build_guides.py et avant build_ld.py."""
import html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {'fr': 'Questions fréquentes', 'de': 'Häufige Fragen', 'it': 'Domande frequenti', 'en': 'Frequently asked questions', 'pt': 'Perguntas frequentes', 'es': 'Preguntas frecuentes'}
CSS = ('/*qr*/.qr{max-width:760px;margin:18px 0 0}.qr details{border-top:1px solid #e2e6e3}.qr details:last-child{border-bottom:1px solid #e2e6e3}'
       '.qr summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:20px;padding:18px 0;font-size:18px;font-weight:700;line-height:1.4;color:#000}.qr summary::-webkit-details-marker{display:none}'
       '.qr summary::after{content:"+";font-size:26px;font-weight:400;line-height:1;color:#00a866;flex:none}.qr details[open] summary::after{content:"\\2013"}.qr p{margin:0 40px 18px 0;font-size:17px;line-height:1.65;color:#3d4440}.qr a{color:#000;text-decoration:underline;text-underline-offset:3px}/*/qr*/')
def base(l): return '' if l == 'fr' else '/' + l
def fich(l, p): return os.path.join(ROOT, '' if l == 'fr' else l, p.strip('/') + '.html')
def inline(s, l):
  def a(m):
    if not os.path.exists(fich(l, m.group(2))): raise SystemExit(f'lien vers une page absente : {m.group(2)} ({l})')
    return f'<a href="{base(l)}{m.group(2)}">{m.group(1)}</a>'
  return re.sub(r'\[([^\]]+)\]\((/[^)\s]+)\)', a, html.escape(s, quote=False))
def lire():
  Q = {}; page = None; L = open(os.path.join(ROOT, 'scripts', 'guides', 'questions.txt'), encoding='utf-8').read().split('\n'); i = 0
  while i < len(L):
    li = L[i].strip()
    if li.startswith('== '): page = li[3:].strip()
    else:
      m = re.match(r'(fr|de|it|en|pt|es) \?\? (.+)$', li)
      if m: Q.setdefault((page, m.group(1)), []).append((m.group(2), L[i + 1].strip())); i += 1
    i += 1
  return Q
def main():
  n = 0
  for (p, l), qa in lire().items():
    f = fich(l, p)
    if not os.path.exists(f): raise SystemExit(f'page absente : {f}')
    s = open(f, encoding='utf-8').read()
    b = '<!-- soorder-qr --><h2 class="ty-sub">' + T[l] + '</h2><div class="qr">' + ''.join(f'<details><summary>{html.escape(q, quote=False)}</summary><p>{inline(a, l)}</p></details>' for q, a in qa) + '</div><!-- /soorder-qr -->\n'
    i = s.find('<h2 class="ty-sub">') if p.startswith(('metiers/', 'institutions/')) else -1
    if i < 0: i = s.find('<div class="pg-cta"')
    if i < 0: raise SystemExit(f'emplacement introuvable : {f}')
    s = s[:i] + b + s[i:]
    s = s.replace('</style>', CSS + '</style>', 1)
    open(f, 'w', encoding='utf-8').write(s); n += 1
  print('questions ajoutées :', n, 'pages')
if __name__ == '__main__': main()
