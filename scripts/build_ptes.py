#!/usr/bin/env python3
"""Toutes les pages en portugais (/pt/) et en espagnol (/es/), pour les restaurateurs et cuisiniers lusophones et hispanophones de Suisse.
Textes : scripts/i18n_ptes.txt (français|portugais|espagnol). Les autres pages restent en français (ou en allemand, italien, anglais) :
leurs liens depuis /pt/ et /es/ mènent vers la version française. Le menu des langues de toutes les pages propose aussi PT et ES.
À lancer après build_native.py :  ... && python3 scripts/build_native.py && python3 scripts/build_ptes.py && python3 scripts/selfhost_fonts.py && ..."""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_i18n as B

SITE = 'https://soorder.ch'
# Toutes les pages qui existent en anglais (pages principales, guides, glossaire, pages par ville et par catégorie…)
def _paths():
  out = set()
  for f in glob.glob(os.path.join(ROOT, 'en', '**', '*.html'), recursive=True):
    rel = os.path.relpath(f, os.path.join(ROOT, 'en')).replace(os.sep, '/')[:-5]
    p = '/' if rel == 'index' else '/' + (rel[:-5] if rel.endswith('/index') else rel)  # index d'un dossier : « /prix-fournisseurs/ »
    tete = open(f, encoding='utf-8').read(1200)
    if os.path.exists(file_of(p)) and '<!-- soorder-guide -->' not in tete[:400] and 'location.replace(' not in tete: out.add(p)  # une ancienne adresse redirigée n'est pas traduite
  return sorted(out | {'/', '/restaurateurs', '/fournisseurs', '/comment-ca-marche', '/questions-restaurateurs', '/merci'})
PTES = None  # rempli après file_of
NAMES = {'fr': ('fr', 'Français'), 'de': ('de-CH', 'Deutsch'), 'it': ('it-CH', 'Italiano'), 'en': ('en', 'English'), 'pt': ('pt', 'Português'), 'es': ('es', 'Español')}
D = {'pt': {}, 'es': {}}
for line in open(os.path.join(ROOT, 'scripts', 'i18n_ptes.txt'), encoding='utf-8'):
  if line.startswith('#') or '|' not in line: continue
  fr, pt, es = line.rstrip('\n').split('|')
  D['pt'][B.norm(fr)] = pt; D['es'][B.norm(fr)] = es
B.LANGS['pt'] = 'pt'; B.LANGS['es'] = 'es'

def tr_path(href, l):
  m = re.match(r'^(/[^?#]*)([?#].*)?$', href)
  if not m: return href
  p, rest = m.group(1), m.group(2) or ''
  if re.match(r'^/(de|it|en|pt|es)(/|$)', p): return href
  base = p[:-5] if p.endswith('.html') else p
  if base == '/index': base = '/'
  return (('/' + l + '/') if base == '/' else '/' + l + base) + rest if base in PTES else href
B.tr_path = tr_path

def file_of(path, l='fr'):
  rel = 'index' if path == '/' else path.strip('/') + ('/index' if path.endswith('/') else '')
  return os.path.join(ROOT, (l + '/') if l != 'fr' else '', rel + '.html')
PTES = _paths()
def url_of(path, l):
  if l == 'fr': return SITE + path
  return SITE + '/' + l + ('/' if path == '/' else path)

def alternates(path):
  have = {'fr'} | {l for l in ('de', 'it', 'en') if os.path.exists(file_of(path, l))} | {'pt', 'es'}
  out = ''.join(f'<link rel="alternate" hreflang="{NAMES[l][0]}" href="{url_of(path, l)}">\n' for l in ('fr', 'de', 'it', 'en', 'pt', 'es') if l in have)
  return out + f'<link rel="alternate" hreflang="x-default" href="{url_of(path, "fr")}">\n'

def menu(path_for, cur):
  CUR = ' aria-current="true"'
  return '<div class="lang-menu">' + ''.join(f'<a href="{path_for(l)}" lang="{NAMES[l][0]}"{CUR if l == cur else ""}>{NAMES[l][1]}</a>' for l in NAMES) + '</div>'


# Textes dans les scripts de l'accueil (animation « comment ça marche »)
SCRIPT = {
 'Créez votre compte': ('Crie a sua conta', 'Cree su cuenta'), 'Nom de l’établissement': ('Nome do estabelecimento', 'Nombre del establecimiento'),
 'Type d’activité': ('Tipo de atividade', 'Tipo de actividad'), 'Adresse e-mail': ('Endereço de e-mail', 'Dirección de e-mail'), 'Compte créé': ('Conta criada', 'Cuenta creada'),
 'Retrouvez vos fournisseurs': ('Encontre os seus fornecedores', 'Encuentre a sus proveedores'), 'Parcourez les catalogues': ('Percorra os catálogos', 'Recorra los catálogos'),
 'Filtrez par catégorie': ('Filtre por categoria', 'Filtre por categoría'), 'Ajoutez un fournisseur': ('Adicione um fornecedor', 'Añada un proveedor'),
 'Commandez et suivez': ('Encomende e acompanhe', 'Pida y siga'), 'Préparez votre panier': ('Prepare o seu carrinho', 'Prepare su carrito'),
 'Commande envoyée': ('Encomenda enviada', 'Pedido enviado'), 'Confirmée par le fournisseur': ('Confirmada pelo fornecedor', 'Confirmado por el proveedor'), 'En livraison': ('Em entrega', 'En reparto'),
}
def tr_scripts(h, l):
  i = 0 if l == 'pt' else 1
  def blk(m):
    t = m.group(0)
    if 'application/ld+json' in t[:80]: return t
    return re.sub(r"'([^'\\\n]+)'", lambda q: "'" + SCRIPT[q.group(1)][i] + "'" if q.group(1) in SCRIPT else q.group(0), t)
  return re.sub(r'<script(?![^>]*\bsrc=)[^>]*>.*?</script>', blk, h, flags=re.S)

# Assistant « Une question ? » : questions des restaurateurs traduites, et textes de l'interface
import json
AIDE_UI = {
 'pt': {'help_btn': 'Uma pergunta?', 'help_h': 'Como podemos ajudar?', 'help_ph': 'A sua pergunta, por exemplo: entrega', 'help_none': 'Não há resposta pronta. Escreva-nos, respondemos no mesmo dia.', 'help_all': 'Todas as perguntas', 'help_mail': 'Escrever para contact@soorder.ch', 'help_close': 'Fechar', 'help_ask': 'Fazer a pergunta', 'help_ai': 'Resposta redigida automaticamente a partir das nossas perguntas frequentes. Em caso de dúvida, escreva-nos.', 'help_wait': 'A procurar a resposta…', 'help_err': 'O assistente não responde de momento. Escreva-nos para contact@soorder.ch.', 'help_limit': 'Fez muitas perguntas. Tente de novo dentro de uma hora ou escreva-nos.'},
 'es': {'help_btn': '¿Una pregunta?', 'help_h': '¿Cómo podemos ayudarle?', 'help_ph': 'Su pregunta, por ejemplo: entrega', 'help_none': 'No hay respuesta preparada. Escríbanos, respondemos en el día.', 'help_all': 'Todas las preguntas', 'help_mail': 'Escribir a contact@soorder.ch', 'help_close': 'Cerrar', 'help_ask': 'Hacer la pregunta', 'help_ai': 'Respuesta redactada automáticamente a partir de nuestras preguntas frecuentes. En caso de duda, escríbanos.', 'help_wait': 'Buscando la respuesta…', 'help_err': 'El asistente no responde en este momento. Escríbanos a contact@soorder.ch.', 'help_limit': 'Ha hecho muchas preguntas. Inténtelo de nuevo dentro de una hora o escríbanos.'},
}

n = 0
for path in PTES:
  src = open(file_of(path), encoding='utf-8').read()
  if path == '/': src = re.sub(r'<a href="/fournisseurs-restaurants/[^"]*">(.*?)</a>', r'\1', src, flags=re.S)  # les guides par catégorie n'existent pas en portugais ni en espagnol
  for l in ('pt', 'es'):
    h = B.translate(src, D[l], l)
    h = tr_scripts(h, l)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', h, flags=re.S)  # données structurées en français : refaites par build_ld
    h = re.sub(r'(href="/modeles/[a-z-]+)-' + l + r'\.(pdf|xlsx)"', r'\1-fr.\2"', h)  # pas de modèle dans cette langue : version française
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', '', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url_of(path, l)}">', h, count=1)
    if 'rel="alternate" hreflang=' in src: h = h.replace('</head>', alternates(path) + '</head>', 1)  # la page « merci » n'en a pas
    h = re.sub(r'<div class="lang-menu">.*?</div>', lambda m: menu(lambda x: url_of(path, x)[len(SITE):] if (x in ('fr', 'pt', 'es') or os.path.exists(file_of(path, x))) else ('/' + x + '/'), l), h, count=1, flags=re.S)
    h = re.sub(r'(<details class="lang"><summary[^>]*>.*?<span>)[A-Z]{2}(</span>)', lambda m: m.group(1) + l.upper() + m.group(2), h, count=1, flags=re.S)
    os.makedirs(os.path.dirname(file_of(path, l)), exist_ok=True)
    open(file_of(path, l), 'w', encoding='utf-8').write(h); n += 1
print('portugais et espagnol :', n, 'pages')
fr = json.load(open(os.path.join(ROOT, 'assets', 'aide-fr.json'), encoding='utf-8'))
for l in ('pt', 'es'):
  qa = [[D[l][B.norm(q)], D[l][B.norm(a)]] for q, a in fr['qa'] if B.norm(q) in D[l] and B.norm(a) in D[l]]
  links = [[D[l].get(B.norm(t), t), tr_path(u, l)] for t, u in fr['links']]
  json.dump({'ui': AIDE_UI[l], 'qa': qa, 'links': links, 'all': '/' + l + '/questions-restaurateurs'}, open(os.path.join(ROOT, 'assets', f'aide-{l}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
  print('assistant', l, len(qa), 'questions')

# Menu des langues de tout le site : PT et ES ajoutés (page traduite si elle existe, sinon l'accueil dans la langue)
def path_of(f):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')[:-5]
  m = re.match(r'^(de|it|en|pt|es)/(.*)$', rel)
  rel = m.group(2) if m else rel
  return '/' if rel == 'index' else '/' + (rel[:-5] if rel.endswith('/index') else rel)
m2 = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  if '/scripts/' in f.replace(os.sep, '/'): continue
  s = o = open(f, encoding='utf-8').read()
  p = path_of(f)
  cur = os.path.relpath(f, ROOT).replace(os.sep, '/').split('/')[0]
  def add(m):
    blk = re.sub(r'<a href="[^"]*" lang="(?:pt|es)"[^>]*>[^<]*</a>', '', m.group(0))  # PT et ES refaits : page traduite si elle existe
    extra = ''.join(f'<a href="{url_of(p, x)[len(SITE):] if p in PTES else "/" + x + "/"}" lang="{x}"{' aria-current="true"' if cur == x else ''}>{NAMES[x][1]}</a>' for x in ('pt', 'es'))
    return blk[:-len('</div>')] + extra + '</div>'
  s = re.sub(r'<div class="lang-menu">.*?</div>', add, s, count=1, flags=re.S)
  if p in PTES and 'hreflang="pt"' not in s and 'hreflang="fr"' in s:
    s = re.sub(r'(<link rel="alternate" hreflang="x-default")', f'<link rel="alternate" hreflang="pt" href="{url_of(p, "pt")}">\n<link rel="alternate" hreflang="es" href="{url_of(p, "es")}">\n' + r'\1', s, count=1)
  if s != o: open(f, 'w', encoding='utf-8').write(s); m2 += 1
print('menu des langues :', m2, 'pages')
