# Police Montserrat servie par le site lui-même (plus de requête vers Google à chaque page).
# Remplace les liens Google Fonts de toutes les pages et met la politique de sécurité à jour. Relancer après chaque génération.
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = ('<link rel="preload" href="/assets/fonts/montserrat-latin.woff" as="font" type="font/woff" crossorigin>'
        "<style>@font-face{font-family:'Montserrat';font-style:normal;font-weight:300 800;font-display:swap;src:url(/assets/fonts/montserrat-latin.woff) format('woff')}</style>")
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  s = open(f, encoding='utf-8').read(); o = s
  s = re.sub(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*', '', s)
  s = re.sub(r'<link rel="preconnect" href="https://fonts\.gstatic\.com"[^>]*>\s*', '', s)
  s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', FONT, s)
  s = s.replace(" https://fonts.googleapis.com", "").replace(" https://fonts.gstatic.com", "")
  if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print(n, 'pages')

# Images : décodage en arrière-plan partout, chargement différé après les six premières de la page.
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  s = open(f, encoding='utf-8').read(); o = s; i = 0
  def fix(m):
    global i
    i += 1; t = m.group(0)
    if 'decoding=' not in t: t = t.replace('<img ', '<img decoding="async" ', 1)
    if i > 6 and 'loading=' not in t: t = t.replace('<img ', '<img loading="lazy" ', 1)
    return t
  s = re.sub(r'<img [^>]*>', fix, s)
  if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print(n, 'pages (images)')

# Lien de parrainage ?ref=CODE gardé et ajouté aux liens d'inscription, sur toutes les pages.
n = 0
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  s = open(f, encoding='utf-8').read()
  if '</body>' not in s: continue
  o = s
  for js in ('ref', 'banner', 'stats', 'menu'):
    if f'/assets/{js}.js' not in s: s = s.replace('</body>', f'<script src="/assets/{js}.js" defer></script>\n</body>', 1)
  if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print(n, 'pages (parrainage, bannière, menus)')

# Assistant du site (bouton « Une question ? ») : la page doit pouvoir appeler la fonction Supabase.
n = 0
SB = 'https://roamxurdzxeokuglmiji.supabase.co'
def csp(m):
  d = m.group(0)
  return d if SB in d else d + ' ' + SB
for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
  s = open(f, encoding='utf-8').read(); o = s
  s = re.sub(r"connect-src [^;\"]*", csp, s)
  if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1
print(n, 'pages (assistant)')

# Page hors ligne : jamais indexée
for f in glob.glob(os.path.join(ROOT, '**', 'hors-ligne.html'), recursive=True):
  s = open(f, encoding='utf-8').read()
  t = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', s)
  if 'name="robots"' not in t: t = t.replace('</title>', '</title><meta name="robots" content="noindex">', 1)
  if t != s: open(f, 'w', encoding='utf-8').write(t)

# Liens courts vers les vitrines : la page 404 vérifie si l'adresse est le nom d'un fournisseur
for f in glob.glob(os.path.join(ROOT, '**', '404.html'), recursive=True):
  s = open(f, encoding='utf-8').read()
  if '/assets/court.js' not in s:
    s = s.replace('<head>', '<head>\n<script src="/assets/court.js"></script>', 1); open(f, 'w', encoding='utf-8').write(s)
