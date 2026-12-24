#!/usr/bin/env python3
"""Passe de cohérence sur toutes les pages, dans les six langues.
- Pied de page unique : quatre colonnes équilibrées au lieu de deux variantes et d'une colonne « Aide » de vingt liens.
  Tarifs, FAQ et Contact mènent aux sections de l'accueil (ils menaient en haut de la page d'accueil).
  En portugais et en espagnol, un lien vers une page qui n'existe qu'en français le signale (hreflang="fr").
- Menu de l'en-tête sur tablette et téléphone (il n'y en avait pas : aucune page ni la connexion n'étaient accessibles d'en haut).
  Il reprend les liens du menu de la page, « Connexion » et, sur téléphone, les langues. « Connexion » s'affiche dès 1201 px.
- Pages destinées aux fournisseurs : le bouton d'inscription ouvre l'inscription « fournisseur » déjà choisie.
- Pages en portugais et en espagnol : un lien du contenu vers une page restée en français porte hreflang="fr".
- Typographie : espace insécable avant ? ! ; : et dans les guillemets en français, entre un nombre et % (français, allemand,
  italien), entre CHF et le montant (toutes les langues). Un signe de ponctuation ou un montant ne commence plus une ligne.
  L'espace est le caractère U+00A0 lui-même : les scripts de traduction l'assimilent à une espace ordinaire (norm, \\s+).
  Les pages légales (CGU, confidentialité, mentions légales) ne sont pas concernées.
- Titre de l'onglet : si le titre contient déjà « SoOrder », le suffixe « | SoOrder » est retiré.
Pour ajouter un lien au pied de page : une ligne dans COLS ci-dessous, puis relancer la chaîne (voir README).
À lancer après build_a11y.py, avant fix_meta.py."""
import datetime, glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ('fr', 'de', 'it', 'en', 'pt', 'es')
IX = {l: i for i, l in enumerate(LANGS)}
YEAR = datetime.date.today().year

TAGLINE = ('La plateforme qui connecte les restaurateurs à leurs fournisseurs.', 'Die Plattform, die Gastronomen mit ihren Lieferanten verbindet.',
           'La piattaforma che collega i ristoratori ai loro fornitori.', 'The platform that connects restaurants with their suppliers.',
           'A plataforma que liga os restaurantes aos seus fornecedores.', 'La plataforma que conecta a los restaurantes con sus proveedores.')
CITY = ('Genève', 'Genf', 'Ginevra', 'Geneva', 'Genebra', 'Ginebra')

# Colonnes du pied de page. Chaque colonne : un ou deux groupes (titre, liens). Lien : (chemin ou #section de l'accueil, textes fr, de, it, en, pt, es).
# \u00ad : césure possible dans un long mot allemand, utilisée seulement si la colonne est trop étroite (téléphone).
COLS = [
  [(('PLATEFORME', 'PLATTFORM', 'PIATTAFORMA', 'PLATFORM', 'PLATAFORMA', 'PLATAFORMA'), [
    ('/restaurateurs', ('Restaurateurs', 'Restaurants', 'Ristoratori', 'Restaurants', 'Restaurantes', 'Restaurantes')),
    ('/fournisseurs', ('Fournisseurs', 'Lieferanten', 'Fornitori', 'Suppliers', 'Fornecedores', 'Proveedores')),
    ('#tarifs', ('Tarifs', 'Preise', 'Prezzi', 'Pricing', 'Preços', 'Precios')),
    ('/comment-ca-marche', ('Comment ça marche', 'So funktioniert es', 'Come funziona', 'How it works', 'Como funciona', 'Cómo funciona')),
    ('/demo', ('Démo', 'Demo', 'Demo', 'Demo', 'Demonstração', 'Demo')),
    ('/application', ('Application', 'App', 'App', 'App', 'Aplicação', 'Aplicación')),
    ('/livreurs', ('App livreur', 'Fahrer-App', 'App autisti', 'Driver app', 'App do estafeta', 'App de reparto')),
    ('/nouveautes', ('Nouveautés', 'Neuigkeiten', 'Novità', 'What’s new', 'Novidades', 'Novedades')),
  ])],
  [(('SOLUTIONS', 'LÖSUNGEN', 'SOLUZIONI', 'SOLUTIONS', 'SOLUÇÕES', 'SOLUCIONES'), [
    ('/metiers', ('Par métier', 'Nach Branche', 'Per mestiere', 'By trade', 'Por profissão', 'Por oficio')),
    ('/institutions', ('Institutions', 'Institutionen', 'Istituzioni', 'Institutions', 'Instituições', 'Instituciones')),
    ('/fiduciaires', ('Fiduciaires', 'Treuhänder', 'Fiduciarie', 'Accountants', 'Contabilistas', 'Gestorías')),
    ('/marques', ('Marques', 'Marken', 'Marchi', 'Brands', 'Marcas', 'Marcas')),
    ('/crm-fournisseurs', ('CRM', 'CRM', 'CRM', 'CRM', 'CRM', 'CRM')),
    ('/outils-fournisseurs', ('Outils fournisseurs', 'Werkzeuge für Lieferanten', 'Strumenti per fornitori', 'Supplier tools', 'Ferramentas para fornecedores', 'Herramientas para proveedores')),
    ('/apercu-catalogue', ('Aperçu du catalogue', 'Katalog-Vorschau', 'Anteprima del catalogo', 'Catalogue preview', 'Pré-visualização do catálogo', 'Vista previa del catálogo')),
    ('/ia', ('L’IA dans SoOrder', 'KI in SoOrder', 'L’IA in SoOrder', 'AI in SoOrder', 'A IA na SoOrder', 'La IA en SoOrder')),
    ('/integrations', ('Intégrations et API', 'Integrationen und API', 'Integrazioni e API', 'Integrations and API', 'Integrações e API', 'Integraciones y API')),
  ])],
  [(('RESSOURCES', 'RESSOURCEN', 'RISORSE', 'RESOURCES', 'RECURSOS', 'RECURSOS'), [
    ('/annuaire', ('Trouver un fournisseur', 'Gastronomie-Lieferanten', 'Trovare un fornitore', 'Find a supplier', 'Encontrar um fornecedor', 'Encontrar un proveedor'), 'g'),
    ('/conseils-achats', ('Conseils achats', 'Einkaufstipps', 'Consigli per gli acquisti', 'Buying advice', 'Conselhos de compras', 'Consejos de compras'), 'g'),
    ('/modeles-gratuits', ('Modèles gratuits', 'Kostenlose Vorlagen', 'Modelli gratuiti', 'Free templates', 'Modelos gratuitos', 'Plantillas gratuitas')),
    ('/guide-excel', ('Guide Excel', 'Excel-Leitfaden', 'Guida Excel', 'Excel guide', 'Guia Excel', 'Guía Excel')),
    ('/calendrier-saison', ('Calendrier de saison', 'Saisonkalender', 'Calendario di stagione', 'Seasonal calendar', 'Calendário da época', 'Calendario de temporada')),
    ('/calendrier-restauration', ('Calendrier des fêtes', 'Kalender der Feiertage', 'Calendario delle feste', 'Holiday calendar', 'Calendário de festas', 'Calendario de fiestas')),
    ('/avant-apres', ('Avant et après', 'Vorher und nachher', 'Prima e dopo', 'Before and after', 'Antes e depois', 'Antes y después')),
    ('/lettre', ('Lettre mensuelle', 'Monatsbrief', 'Lettera mensile', 'Monthly letter', 'Carta mensal', 'Carta mensual')),
  ]), (('PROGRAMMES', 'PROGRAMME', 'PROGRAMMI', 'PROGRAMMES', 'PROGRAMAS', 'PROGRAMAS'), [
    ('/parrainage', ('Parrainage', 'Empfehlungs\u00adprogramm', 'Programma di referral', 'Referral programme', 'Recomendação', 'Recomendación')),
    ('/ambassadeur', ('Ambassadeur', 'Botschafter', 'Ambasciatore', 'Ambassador', 'Embaixador', 'Embajador')),
    ('/inviter-mon-fournisseur', ('Inviter mon fournisseur', 'Meinen Lieferanten einladen', 'Invitare il mio fornitore', 'Invite my supplier', 'Convidar o meu fornecedor', 'Invitar a mi proveedor')),
  ])],
  [(('AIDE', 'HILFE', 'AIUTO', 'HELP', 'AJUDA', 'AYUDA'), [
    ('/aide', ('Centre d’aide', 'Hilfe-Center', 'Centro assistenza', 'Help centre', 'Centro de ajuda', 'Centro de ayuda')),
    ('#faq', ('FAQ', 'FAQ', 'FAQ', 'FAQ', 'Perguntas', 'Preguntas')),
    ('/reponses', ('Réponses courtes', 'Kurze Antworten', 'Risposte brevi', 'Short answers', 'Respostas curtas', 'Respuestas breves')),
    ('/questions-restaurateurs', ('Questions des restaurateurs', 'Fragen der Restaurants', 'Domande dei ristoratori', 'Questions from restaurants', 'Perguntas dos restaurantes', 'Preguntas de los restaurantes')),
    ('#contact', ('Contact', 'Kontakt', 'Contatto', 'Contact', 'Contacto', 'Contacto')),
    ('/a-propos', ('À propos', 'Über uns', 'Chi siamo', 'About', 'Sobre nós', 'Sobre nosotros'), 'g'),
  ]), (('LÉGAL', 'RECHTLICHES', 'LEGALE', 'LEGAL', 'LEGAL', 'LEGAL'), [
    ('/mentions-legales', ('Mentions légales', 'Impressum', 'Note legali', 'Legal notice', 'Informação legal', 'Aviso legal')),
    ('/confidentialite', ('Politique de confidentialité', 'Datenschutz\u00aderklärung', 'Informativa sulla privacy', 'Privacy policy', 'Política de privacidade', 'Política de privacidad')),
    ('/cgu', ('CGU', 'AGB', 'Condizioni generali', 'Terms of use', 'Condições gerais', 'Condiciones generales')),
    ('/suppression-compte', ('Supprimer mon compte', 'Mein Konto löschen', 'Eliminare il mio account', 'Delete my account', 'Eliminar a minha conta', 'Eliminar mi cuenta')),
  ])],
]

# Pages écrites directement en allemand et en italien (sans équivalent français) : un lien dans le pied de page de leur langue,
# sinon aucune page n'y mène. Indice de la colonne -> liens ajoutés à son premier groupe.
EXTRA = {
  'de': {0: [('/de/bestell-app-gastronomie', 'Bestell-App für die Gastronomie')], 1: [('/de/bestellsystem-gastro-lieferanten', 'Bestellsystem für Lieferanten')]},
  'it': {0: [('/it/app-ordini-ristorante', 'App per ordinare dai fornitori')], 1: [('/it/sistema-ordini-fornitori-ristorazione', 'Sistema di ordini per fornitori')]},
}

MARK, END = '/* pied */', '/* fin pied */'
CSS = (MARK
  + '.foot-grid{grid-template-columns:minmax(0,1.2fr) repeat(4,minmax(0,1fr));gap:40px 32px}'
  + '.foot-g+.foot-g{margin-top:36px}.foot ul{gap:10px}.foot li a{display:inline-block;font-size:15px;line-height:1.4;overflow-wrap:break-word}'
  + '.foot-legal a{color:inherit}.foot-legal a:hover{color:#fff}'
  + '@media (max-width:1100px){.foot-grid{grid-template-columns:repeat(4,minmax(0,1fr))}.foot-brand{grid-column:1/-1}}'
  + '@media (max-width:860px){.foot-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:36px 24px}.foot li a{-webkit-hyphens:auto;hyphens:auto}}'
  # en-tête : « Connexion » visible dès qu'il y a la place dans les six langues, menu déroulant en dessous
  + '.nav-login{white-space:nowrap}@media (min-width:1201px){.nav-login{display:inline}}'
  + '.burger{display:none;position:relative}.burger summary{list-style:none;display:grid;place-items:center;width:40px;height:40px;border-radius:999px;background:#fff;border:1px solid #e7e9e8;color:#000;cursor:pointer}'
  + '.burger summary::-webkit-details-marker{display:none}'
  + '.burger-menu{position:absolute;right:0;top:calc(100% + 8px);z-index:30;display:flex;flex-direction:column;min-width:232px;padding:8px;background:#fff;border:1px solid #e7e9e8;border-radius:18px;box-shadow:0 20px 40px rgba(0,0,0,.14)}'
  + '.burger-menu>a{padding:12px 14px;border-radius:12px;font-size:16px;font-weight:600;line-height:1.3;color:#000}.burger-menu>a:hover,.burger-menu>a[aria-current]{background:#f2f4f3;color:#000}'
  + '.burger-menu hr{height:0;border:0;border-top:1px solid #e7e9e8;margin:6px 8px}.burger-menu hr.bl,.burger-langs{display:none}'
  + '.burger-langs{gap:5px;padding:4px 6px 6px}.burger-langs a{flex:1 1 0;min-width:0;padding:8px 0;border:1px solid #e7e9e8;border-radius:999px;text-align:center;font-size:13px;font-weight:700;color:#3d4440}'
  + '.burger-langs a[aria-current]{background:#000;border-color:#000;color:#00d782}'
  + '@media (max-width:1200px){.nav-links{display:none}.burger{display:block}}'
  + '@media (max-width:640px){.nav .lang{display:none}.burger-menu{min-width:276px}.burger-menu hr.bl{display:block}.burger-langs{display:flex}}'
  # même en-tête partout : sur les pages écrites à la main il était 40 px plus bas, et les marges de côté différaient de 4 px sur téléphone
  + '.ph{padding-top:0}@media (max-width:640px){.wrap{padding:0 16px}}'
  + END)
OLD = re.compile(re.escape(MARK) + r'.*?' + re.escape(END), re.S)

def guide(l, path):
  """La page existe-t-elle dans cette langue sous forme de guide (scripts/guides/) ?"""
  p = os.path.join(ROOT, '' if l == 'fr' else l, path.strip('/') + '.html')
  return os.path.exists(p) and '<!-- soorder-guide -->' in open(p, encoding='utf-8').read(400)
def exists(l, path):
  return os.path.exists(os.path.join(ROOT, '' if l == 'fr' else l, path.strip('/') + '.html'))

def footer(l, is_home):
  i = IX[l]; home = '/' if l == 'fr' else f'/{l}/'
  def link(path, labels):
    if path.startswith('#'): return f'<li><a href="{path if is_home else home + path}">{labels[i]}</a></li>'
    if l == 'fr': return f'<li><a href="{path}">{labels[i]}</a></li>'
    if exists(l, path): return f'<li><a href="/{l}{path}">{labels[i]}</a></li>'
    return f'<li><a href="{path}" hreflang="fr">{labels[i]}</a></li>'  # page seulement en français
  cols = ''
  for c, groups in enumerate(COLS):
    more = ''.join(f'<li><a href="{p}">{t}</a></li>' for p, t in EXTRA.get(l, {}).get(c, []) if os.path.exists(os.path.join(ROOT, p.strip('/') + '.html')))
    cols += '<div>' + ''.join(f'<div class="foot-g"><h2 class="foot-h">{title[i]}</h2><ul>' + ''.join(link(x[0], x[1]) for x in links if len(x) < 3 or guide(l, x[0])) + (more if g == 0 else '') + '</ul></div>' for g, (title, links) in enumerate(groups)) + '</div>\n'
  return ('<footer class="foot">\n<div class="wrap">\n<div class="foot-grid">\n<div class="foot-brand">\n'
          '<img width="1110" height="160" loading="lazy" decoding="async" src="/assets/logo-blanc.svg" alt="SoOrder">\n'
          f'<p>{TAGLINE[i]}</p>\n</div>\n' + cols + '</div>\n'
          f'<div class="foot-legal"><span>© {YEAR} SoOrder — Soclic Group Sàrl, {CITY[i]}</span><a href="mailto:contact@soorder.ch">contact@soorder.ch</a></div>\n</div>\n</footer>')

MENU = ('Menu', 'Menü', 'Menu', 'Menu', 'Menu', 'Menú')
BURGER = re.compile(r'\s*<details class="burger">.*?</details>', re.S)
def burger(s, l):
  """Ajoute le menu déroulant à la fin des boutons de l'en-tête, à partir des liens de la page (refait à chaque génération)."""
  a = s.find('<header class="nav'); b = s.find('</header>', a)
  if a < 0 or b < 0: return s
  h = BURGER.sub('', s[a:b])
  nav = re.search(r'<nav class="nav-links"[^>]*>(.*?)</nav>', h, re.S)
  end = h.rfind('</div>')  # fin du bloc des boutons
  if not nav or end < 0 or 'class="nav-actions"' not in h: return s
  items = ''.join(f'<a href="{href}"{cur}>{txt}</a>' for href, cur, txt in re.findall(r'<a href="([^"]*)"( aria-current="[^"]*")?[^>]*>([^<]*)</a>', nav.group(1)))
  login = re.search(r'<a href="([^"]*)" class="nav-login">([^<]*)</a>', h)
  if login: items += f'<hr><a href="{login.group(1)}">{login.group(2)}</a>'
  langs = re.search(r'<div class="lang-menu">(.*?)</div>', h, re.S)
  if langs:
    chips = ''.join(f'<a href="{href}" lang="{lg}"{cur}>{lg[:2].upper()}</a>' for href, lg, cur in re.findall(r'<a href="([^"]*)" lang="([A-Za-z-]+)"( aria-current="[^"]*")?', langs.group(1)))
    items += f'<hr class="bl"><div class="burger-langs">{chips}</div>'
  menu = (f' <details class="burger"><summary aria-label="{MENU[IX[l]]}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></summary>'
          f'<div class="burger-menu">{items}</div></details> ')
  return s[:a] + h[:end].rstrip() + menu + h[end:] + s[b:]

# Pages qui s'adressent aux fournisseurs : l'inscription s'ouvre avec « fournisseur » déjà choisi
SUPPLIER = {'/devenir-fournisseur', '/crm-fournisseurs', '/outils-fournisseurs', '/questions-fournisseurs', '/guide-excel', '/apercu-catalogue', '/metiers', '/livreurs', '/integrations'}
SIGNUP = 'href="https://pro.soorder.ch/#/inscription"'

# Typographie : espaces insécables dans le texte (jamais dans les balises, les scripts, les styles, le code ni le titre de l'onglet)
NB = '\u00a0'
T_SPLIT = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<pre\b.*?</pre>|<code\b.*?</code>|<textarea\b.*?</textarea>|<title\b.*?</title>|<!--.*?-->|<[^>]+>)', re.S | re.I)
T_PUNCT = re.compile(r'(?<=\S) (?=[?!;:](?:[\s)»”"’]|$))')
T_LEAD = re.compile(r'^ (?=[?!;:](?:\s|$))')
T_INLINE = re.compile(r'</(?:b|a|span|strong|em|i|u|small)>$', re.I)
T_PCT = re.compile(r'(?<=\d) (?=%)')
T_CHF = re.compile(r'\bCHF (?=\d)')
def typo(s, l):
  parts = T_SPLIT.split(s)
  for i in range(0, len(parts), 2):
    t = parts[i]
    if not t or t.isspace(): continue
    if l == 'fr':
      t = T_PUNCT.sub(NB, t)
      if i and T_INLINE.search(parts[i - 1]): t = T_LEAD.sub(NB, t)
      t = t.replace('« ', '«' + NB).replace(' »', NB + '»')
    if l in ('fr', 'de', 'it'): t = T_PCT.sub(NB, t)
    parts[i] = T_CHF.sub('CHF' + NB, t)
  return ''.join(parts)

# Les textes légaux ne sont pas retouchés, même pour une espace
LEGAL = {'/cgu', '/confidentialite', '/mentions-legales'}

nf = ns = nt = 0
for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
  rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
  if rel.startswith(('scripts/', 'node_modules/')): continue
  s = o = open(f, encoding='utf-8').read()
  top = rel.split('/')[0]
  l = top if top in LANGS and top != 'fr' else 'fr'
  path = '/' + (rel if l == 'fr' else rel[len(l) + 1:])[:-5]
  is_home = path == '/index'
  a = s.find('<footer class="foot">'); b = s.find('</footer>', a)
  if a >= 0 and b > a:
    s = s[:a] + footer(l, is_home) + s[b + len('</footer>'):]
    if MARK in s: s = OLD.sub(lambda m: CSS, s, count=1)
    else:
      i = s.rfind('</style>', 0, s.find('</head>'))
      if i >= 0: s = s[:i] + CSS + s[i:]
    s = burger(s, l)
    if s != o: nf += 1
  if l in ('pt', 'es'):
    def mark(m):
      t = m.group(0); href = m.group(1).split('#')[0].split('?')[0]
      if 'hreflang=' in t or re.match(r'^/(de|it|en|pt|es)(/|$)', href) or re.search(r'\.[a-z0-9]{2,5}$', href) or href.startswith('/assets/'): return t
      return t.replace('<a ', '<a hreflang="fr" ', 1)
    a = s.find('</header>'); b = s.find('<footer class="foot">')
    if 0 <= a < b: s = s[:a] + re.sub(r'<a\b[^>]*\bhref="(/[^"]*)"[^>]*>', mark, s[a:b]) + s[b:]
  if path in SUPPLIER or path.startswith('/metiers/'):
    t = s.replace(SIGNUP, SIGNUP[:-1] + '?type=fournisseur"')
    if t != s: s = t; ns += 1
  if path not in LEGAL:
    t = typo(s, l)
    if t != s: s = t; nt += 1
  # Titre de l'onglet : le nom une seule fois (« Démo de SoOrder | SoOrder » devient « Démo de SoOrder »)
  m = re.search(r'<title>([^<]*)</title>', s)
  if m and m.group(1).endswith(' | SoOrder') and 'SoOrder' in m.group(1)[:-len(' | SoOrder')]:
    s = s[:m.start(1)] + m.group(1)[:-len(' | SoOrder')] + s[m.end(1):]
  if s != o: open(f, 'w', encoding='utf-8').write(s)
print('pied de page et menu :', nf, 'pages mises à jour ; inscription fournisseur :', ns, 'pages ; typographie :', nt, 'pages')
