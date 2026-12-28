#!/usr/bin/env python3
"""Pages calculateur et comparatif, construites avec l'en-tête et le pied de page de l'annuaire.
Relancer après modification, puis la traduction : python3 scripts/build_pages.py && python3 scripts/build_i18n.py"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'scripts', 'modeles', 'annuaire.html'), encoding='utf-8').read()  # modèle : en-tête, styles et pied de page
def _style_end(h):
  """Où ajouter les styles propres à la page : après les styles communs (ils doivent pouvoir les préciser),
  avant le bloc des petits écrans qui garde le dernier mot. Le premier <style> de la page ne contient que la police."""
  i = h.find('/* petits ecrans */')
  return i if i >= 0 else h.rindex('</style>', 0, h.index('</head>'))
HEAD_END = _style_end(src)
body = src[src.index('<body>'):]
NAV = body[body.index('<header class="nav light">'):body.index('</header>') + len('</header>')]
FOOT = body[body.index('<footer class="foot">'):body.index('</footer>') + len('</footer>')]
TAIL = body[body.index('</footer>') + len('</footer>'):]
TAIL = re.sub(r'<script src="/assets/(?:annuaire|i18n)\.js"[^>]*></script>\n?', '', TAIL)

STYLE = """
.calc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;margin-top:10px}
.calc label{display:block;font-size:15px;font-weight:600;margin:0 0 6px}
.calc .hint{display:block;font-size:13px;color:#5f6661;font-weight:400;margin-top:2px}
.calc input{box-sizing:border-box;width:100%;height:48px;border:1.5px solid #e7e9e8;border-radius:12px;padding:0 14px;font:inherit;font-size:17px;margin-bottom:18px}
.calc input:focus{outline:none;border-color:#000}
.calc-out{background:#0b0f0d;color:#fff;border-radius:20px;padding:30px;align-self:start;position:sticky;top:100px}
.calc-out h2{margin:0 0 18px;font-size:20px;font-weight:800}
.calc-big{font-size:48px;font-weight:800;letter-spacing:-.03em;line-height:1;color:#00d782}
.calc-row{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-top:1px solid rgba(255,255,255,.15);font-size:16px}
.calc-row b{font-variant-numeric:tabular-nums}
.calc-note{font-size:13px;line-height:1.6;color:#b9c2bd;margin:18px 0 0}
.vs-table{width:100%;border-collapse:collapse;margin-top:10px;font-size:16px}
.vs-table th,.vs-table td{text-align:left;vertical-align:top;padding:14px 12px;border-bottom:1px solid #e7e9e8;line-height:1.55}
.vs-table thead th{font-size:14px;color:#5f6661;font-weight:700;border-bottom:2px solid #000}
.vs-table td:first-child{font-weight:700;width:24%}
.vs-table td:last-child{background:#f3fbf7}
.vs-good{margin-top:40px;padding:26px 28px;border:1px solid #e7e9e8;border-radius:18px}
.vs-good h2{margin:0 0 10px;font-size:22px;font-weight:800}
.vs-good p{margin:0;max-width:760px;font-size:16px;line-height:1.7;color:#3d4440}
.pg-cta{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:44px;padding-top:30px;border-top:1px solid #e7e9e8}
.pg-cta p{margin:0 12px 0 0;font-size:18px;font-weight:700}
.ty-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin-top:10px}
.ty-card{display:block;padding:24px 24px 22px;border:1px solid #e7e9e8;border-radius:18px;color:inherit;text-decoration:none;transition:border-color .15s}
.ty-card:hover,.ty-card:focus-visible{border-color:#000}
.ty-card h2{margin:0 0 8px;font-size:21px;font-weight:800}
.ty-card p{margin:0;font-size:15px;line-height:1.6;color:#5f6661}
.ty-cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px;margin-top:8px}
.ty-cols h2{margin:0 0 12px;font-size:19px;font-weight:800}
.ty-cols ul{margin:0;padding-left:18px;font-size:16px;line-height:1.7;color:#3d4440}
.ty-cols .ty-us{background:#f3fbf7;border-radius:16px;padding:20px 22px}
.ty-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.ty-links a{padding:9px 14px;border:1px solid #e7e9e8;border-radius:999px;font-size:15px;color:inherit;text-decoration:none}
.ty-links a:hover{border-color:#000}
.ty-sub{margin:46px 0 0;font-size:22px;font-weight:800}
.gl-list{margin:0;max-width:760px}
.gl-item{padding:22px 0;border-top:1px solid #e7e9e8;scroll-margin-top:100px}
.gl-item dt{font-size:21px;font-weight:800;margin:0 0 8px}
.gl-item dd{margin:0;font-size:16px;line-height:1.7;color:#3d4440}
.gl-item dd p{margin:0}
.gl-item dd p+p{margin-top:8px;color:#5f6661}
.gl-toc{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 30px;max-width:760px}
.gl-toc a{font-size:14px;padding:6px 11px;border-radius:999px;background:#f3f5f4;color:inherit;text-decoration:none}
.gl-toc a:hover{background:#e7e9e8}
.sec-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 40px;max-width:900px}
.sec-list h2{margin:0 0 8px;font-size:20px;font-weight:800}
.sec-list p{margin:0;font-size:16px;line-height:1.7;color:#3d4440}
.who{width:100%;border-collapse:collapse;margin-top:8px;font-size:15px}
.who th,.who td{text-align:left;vertical-align:top;padding:13px 12px;border-bottom:1px solid #e7e9e8;line-height:1.55}
.who thead th{font-size:14px;color:#5f6661;font-weight:700;border-bottom:2px solid #000}
.who td:first-child{font-weight:700;width:18%}
.sup-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:44px;align-items:start}
.sup-form{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:26px;border:1px solid #e7e9e8;border-radius:20px}
.sup-form .full{grid-column:1/-1}
.sup-form label{display:block;font-size:14px;font-weight:600;margin:0 0 6px}
.sup-form input,.sup-form select,.sup-form textarea{box-sizing:border-box;width:100%;min-height:46px;border:1.5px solid #e7e9e8;border-radius:12px;padding:10px 12px;font:inherit;font-size:16px;background:#fff}
.sup-form textarea{min-height:90px;resize:vertical}
.sup-form input:focus,.sup-form select:focus,.sup-form textarea:focus{outline:none;border-color:#000}
.sup-form button{justify-self:start}
.sup-form .fine{font-size:13px;color:#5f6661;margin:0}
.sup-form-in{display:grid;grid-template-columns:1fr 1fr;gap:14px}.fs-next{margin-top:14px}.fs-count{margin:0;font-size:14px;font-weight:700;color:#0a6b43}.fs-step[hidden]{display:none}
@media (max-width:860px){.sup-form-in{grid-template-columns:1fr}}
.sup-side h2{margin:0 0 12px;font-size:20px;font-weight:800}
.sup-side ul{margin:0 0 28px;padding-left:18px;font-size:16px;line-height:1.7;color:#3d4440}
.sup-side ol{margin:0;padding-left:20px;font-size:16px;line-height:1.7;color:#3d4440}
.qa{max-width:760px}
.qa details{border-top:1px solid #e7e9e8;padding:18px 0}
.qa summary{cursor:pointer;font-size:18px;font-weight:700;list-style-position:outside}
.qa details p{margin:10px 0 0;font-size:16px;line-height:1.7;color:#3d4440}
.tpl{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
.tpl-card{padding:26px;border:1px solid #e7e9e8;border-radius:18px;display:flex;flex-direction:column;gap:10px}
.tpl-card h2{margin:0;font-size:21px;font-weight:800}
.tpl-card p{margin:0;font-size:15px;line-height:1.65;color:#3d4440}
.tpl-card .btn-black{align-self:flex-start;margin-top:6px}
.hiw h2.hiw-h{margin:44px 0 18px;font-size:26px;font-weight:800}
.hiw-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:36px;align-items:center;margin-bottom:28px}
.hiw-steps{margin:0;padding:0;list-style:none;counter-reset:s}
.hiw-steps li{counter-increment:s;position:relative;padding:0 0 20px 46px}
.hiw-steps li::before{content:counter(s);position:absolute;left:0;top:0;width:30px;height:30px;border-radius:50%;background:#000;color:#fff;font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center}
.hiw-steps h3{margin:2px 0 6px;font-size:18px;font-weight:800}
.hiw-steps p{margin:0;font-size:15.5px;line-height:1.65;color:#3d4440}
.hiw-shots{display:flex;gap:14px;justify-content:center}
.hiw-shots figure{margin:0;flex:1;max-width:260px}
.hiw-shots.wide figure{max-width:none}
.hiw-shots img{width:100%;height:auto;border-radius:18px;border:1px solid #e7e9e8;display:block}
.hiw-shots figcaption{font-size:12.5px;color:#5f6661;margin-top:6px;text-align:center}
.chain{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:26px 34px;max-width:960px}
.chain h2{margin:0 0 6px;font-size:19px;font-weight:800}
.chain p{margin:0;font-size:15.5px;line-height:1.65;color:#3d4440}
.adv-list{display:grid;gap:16px;max-width:760px}
.adv-card{display:block;padding:24px;border:1px solid #e7e9e8;border-radius:18px;color:inherit;text-decoration:none}
.adv-card:hover{border-color:#000}
.adv-card h2{margin:0 0 8px;font-size:21px;font-weight:800}
.adv-card p{margin:0;font-size:15.5px;line-height:1.65;color:#3d4440}
.adv-card time,.art time{font-size:13px;color:#5f6661}
.art{max-width:720px}
.art h2{margin:34px 0 10px;font-size:22px;font-weight:800}
.art>p{margin:0 0 12px;font-size:17px;line-height:1.75;color:#2b302d}
.tr-h{margin:0 0 14px;font-size:22px;font-weight:800}
.tr-pains{margin:0 0 20px;padding-left:18px;font-size:17px;line-height:1.75;color:#3d4440}
.tr-note{font-size:17px;line-height:1.7;color:#3d4440;margin:0}
.amb-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.amb-card{padding:26px;border:1px solid #e7e9e8;border-radius:18px}
.amb-card h2{margin:0 0 8px;font-size:21px;font-weight:800}
.amb-card p{margin:0;font-size:16px;line-height:1.65;color:#3d4440}
.news-m{margin:0 0 40px;max-width:820px}
.news-m h2{margin:0 0 14px;font-size:24px;font-weight:800}
.news-list{display:grid;gap:0}
.news-list div{padding:16px 0;border-top:1px solid #e7e9e8}
.news-list h3{margin:0 0 6px;font-size:18px;font-weight:800}
.news-list p{margin:0;font-size:16px;line-height:1.65;color:#3d4440}
.fine-check{display:flex;gap:10px;align-items:flex-start;font-size:14px;font-weight:400!important;line-height:1.5}
.fine-check input{width:auto!important;min-height:0!important;margin-top:3px}
.demo-steps{margin:0 0 26px;max-width:760px}
.demo button{font-family:inherit}
.demo{position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start}
.demo-col{border:1px solid #e7e9e8;border-radius:20px;padding:22px}
.demo-col h2{margin:0 0 2px;font-size:20px;font-weight:800}
.demo-who{margin:0 0 14px;font-size:14px;color:#5f6661}
.demo-dark{background:#0b0f0d;color:#fff;border-color:#0b0f0d;min-height:100%}
.demo-dark .demo-who{color:#b9c2bd}
.demo-prods{list-style:none;margin:0;padding:0}
.dp{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:10px 0;border-top:1px solid #eef0ef}
.dp-n{font-weight:700;font-size:15px}
.dp-p{grid-row:2;font-size:13px;color:#5f6661}
.dp-q{grid-row:1/3;grid-column:2;display:flex;align-items:center;gap:10px}
.dp-q button{width:34px;height:34px;border-radius:50%;border:1.5px solid #e7e9e8;background:#fff;font-size:18px;cursor:pointer;line-height:1}
.dp-q button:hover{border-color:#000}
.dp-q b{min-width:18px;text-align:center;font-variant-numeric:tabular-nums}
.demo-cart{margin-top:16px;padding-top:14px;border-top:2px solid #000}
.demo-cart h3{margin:0 0 8px;font-size:16px;font-weight:800}
.dc-empty{margin:0 0 8px;font-size:14px;color:#5f6661}
.dc-lines,.ds-lines{list-style:none;margin:0 0 8px;padding:0;font-size:14px}
.dc-lines li,.ds-lines li{display:flex;justify-content:space-between;gap:10px;padding:4px 0}
.dc-row{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:8px 0;font-size:15px}
.dc-dates{display:flex;gap:6px}
.chip-d{border:1.5px solid #e7e9e8;background:#fff;border-radius:999px;padding:6px 12px;font:inherit;font-size:14px;cursor:pointer}
.chip-d.on{background:#000;color:#fff;border-color:#000}
.dc-send{width:100%;margin-top:8px}
.dc-send:disabled{opacity:.4;cursor:default}
.ds-wait{font-size:15px;color:#b9c2bd;margin:24px 0}
.ds-order h3{margin:10px 0 2px;font-size:18px;font-weight:800;color:#00d782}
.ds-order h4{margin:14px 0 6px;font-size:14px;font-weight:700;color:#b9c2bd}
.ds-date{margin:0;font-size:15px}
.ds-lines li{border-top:1px solid rgba(255,255,255,.15);padding:8px 0}
.ds-lines label{display:flex;gap:10px;align-items:center;cursor:pointer}
.ds-total{font-weight:800;margin:6px 0 14px}
.demo-press{transform:scale(.88);transition:transform .15s}
.ds-confirm{border:0;font-family:inherit;cursor:pointer}
.ds-ok{color:#00d782;font-weight:700;margin:14px 0}
.ds-restart{margin-top:6px;background:transparent!important;color:#fff!important;border:1.5px solid rgba(255,255,255,.45)!important}
.demo-cap{position:absolute;left:50%;bottom:18px;transform:translateX(-50%);z-index:3;pointer-events:none;max-width:calc(100% - 24px)}
.demo-cap span[hidden],.demo [hidden]{display:none!important}
.demo-auto .demo-cap{position:fixed;bottom:26px}
.demo-cap span{display:block;background:#00d782;color:#000;font-weight:800;font-size:17px;padding:10px 18px;border-radius:999px;box-shadow:0 6px 24px rgba(0,0,0,.18);white-space:nowrap}
.demo-video{display:block;width:100%;max-width:960px;height:auto;border-radius:18px;border:1px solid #e7e9e8;background:#0b0f0d;margin-top:14px}
.demo-vh{margin-top:48px}
.tools-badge{margin-top:44px}
.sbd-row{display:flex;flex-wrap:wrap;gap:14px;margin-top:14px}
.sbd{display:inline-flex;flex-wrap:nowrap;white-space:nowrap;width:auto;height:auto;align-items:baseline;gap:8px;padding:12px 18px;border-radius:12px;font-size:15px;font-weight:500;border:1px solid}
.sbd b{font-weight:700}
.sbd-dark{background:#0f1a14;color:#fff;border-color:#0f1a14}.sbd-green{background:#00d884;color:#000;border-color:#00d884}.sbd-light{background:#fff;color:#0f1a14;border-color:#d7dbd8}
.ap{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:28px;align-items:start}
.ap-in label{display:block;font-weight:700;margin-bottom:8px}
.ap-in textarea{width:100%;min-height:340px;border:1.5px solid #e7e9e8;border-radius:14px;padding:14px;font:inherit;font-size:15px;line-height:1.6;resize:vertical;box-sizing:border-box}
.ap-in textarea:focus{outline:none;border-color:#000}
.ap-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.ap-btns button{font:inherit;cursor:pointer}
.ap-note{margin:10px 0 0;font-size:14px;color:#5f6661}
.ap-cap{margin:0 0 8px;font-weight:700}
.ap-phone{border:10px solid #0f1a14;border-radius:34px;background:#f6f7f6;overflow:hidden;max-width:360px}
.ap-bar{height:22px;background:#0f1a14}
.ap-list{height:520px;overflow:auto;padding:12px}
.ap-empty{color:#5f6661;font-size:14px;padding:16px 6px}
.ap-cat{font-weight:800;font-size:14px;margin:14px 4px 6px}
.ap-item{display:flex;align-items:center;gap:10px;background:#fff;border-radius:12px;padding:10px 12px;margin-bottom:8px}
.ap-item div{flex:1;min-width:0}.ap-item b{display:block;font-size:14px;overflow-wrap:anywhere}.ap-item span{font-size:13px;color:#5f6661}
.ap-plus{width:30px;height:30px;border-radius:50%;background:#00d782;color:#000;display:flex;align-items:center;justify-content:center;font-weight:800;flex:none}
@media (max-width:860px){.ap{grid-template-columns:minmax(0,1fr)}.ap-phone{max-width:none}.ap-list{height:440px}}
.ba{margin:8px 0 48px}.ba-note{margin:4px 0 16px;color:#5f6661;font-size:14px}
.ba-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;align-items:start}
.ba-cap{margin:0 0 8px;font-weight:700}
.ba-chat{background:#efeae2;border-radius:20px;padding:14px;display:flex;flex-direction:column;gap:8px}
.ba-msg{align-self:flex-start;max-width:85%;background:#fff;border-radius:14px 14px 14px 4px;padding:8px 12px 6px;font-size:15px;line-height:1.45;box-shadow:0 1px 0 rgba(0,0,0,.06)}
.ba-msg time{display:block;text-align:right;font-size:11px;color:#7a807c;margin-top:2px}
.ba-media span{font-style:italic;color:#5f6661}
.ba-order{border:1px solid #e7e9e8;border-radius:20px;padding:18px;background:#fff}
.ba-oh{display:flex;justify-content:space-between;gap:10px;align-items:flex-start;flex-wrap:wrap}
.ba-st{background:#e6f9f0;color:#0a6b43;font-weight:700;font-size:13px;border-radius:999px;padding:4px 10px}
.ba-day{margin:6px 0 10px;color:#5f6661;font-size:14px}
.ba-lines{list-style:none;margin:0;padding:0}.ba-lines li{display:grid;grid-template-columns:80px minmax(0,1fr) auto;gap:10px;padding:8px 0;border-top:1px solid #eef0ef;font-size:15px}
.ba-lines li span:first-child{color:#5f6661}
.ba-tot{display:flex;justify-content:space-between;border-top:2px solid #000;padding-top:10px;margin-top:4px}
.ba-pts{margin:14px 0 0;padding-left:20px;line-height:1.7}
@media (max-width:860px){.ba-grid{grid-template-columns:minmax(0,1fr)}}
@media (max-width:860px){.demo,.amb-grid{grid-template-columns:minmax(0,1fr)}.demo-dark{min-height:200px}.demo-cap span{white-space:normal;font-size:15px}}
@media (max-width:860px){.hiw-row{grid-template-columns:minmax(0,1fr)}.hiw-shots{flex-wrap:wrap}}
@media (max-width:860px){.sup-grid{grid-template-columns:minmax(0,1fr)}.sup-form{grid-template-columns:1fr;padding:18px}}
@media (max-width:860px){.ty-cols,.sec-list{grid-template-columns:minmax(0,1fr)}.who thead{display:none}.who tr{display:block;border-bottom:1px solid #e7e9e8;padding:8px 0}.who td{display:block;border:0;padding:4px 0;width:auto}.who td:first-child{width:auto}}
@media (max-width:860px){.calc{grid-template-columns:minmax(0,1fr)}.calc-out{position:static}.vs-table td:first-child{width:auto}.vs-table thead{display:none}.vs-table tr{display:block;border-bottom:1px solid #e7e9e8;padding:8px 0}.vs-table td{display:block;border:0;padding:6px 0}.vs-table td:last-child{padding:8px 10px;border-radius:10px}}
"""

def head(title, desc, path):
  h = src[:HEAD_END] + STYLE + src[HEAD_END:src.index('<body>')]
  h = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', h, count=1, flags=re.S)
  h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc, quote=True)}">', h, count=1)
  h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title, quote=True)}">', h, count=1)
  h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc, quote=True)}">', h, count=1)
  h = re.sub(r'(<meta property="og:url" content=")[^"]*"', rf'\1https://soorder.ch{path}"', h, count=1)
  h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://soorder.ch{path}">', h, count=1)
  h = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', h, flags=re.S)
  return h

def page(path, title, desc, main, scripts=''):
  out = head(title, desc, path) + '<body>\n<div class="s">\n<div class="wrap">\n' + NAV + '\n</div>\n<section class="pg"><div class="wrap pg-wrap">\n' + main + '\n</div>\n</section>\n' + FOOT + scripts + '\n<script src="/assets/aide.js" defer></script>' + TAIL
  open(os.path.join(ROOT, path.strip('/') + '.html'), 'w', encoding='utf-8').write(out)

CTA = '<div class="pg-cta"><p>Prêt à essayer ?</p><a href="/fournisseurs" class="btn-line">Découvrir SoOrder</a><a href="https://pro.soorder.ch/#/inscription" class="btn-black">Créer mon compte</a></div>'

def field(i, label, hint, value, step='1'):
  return f'<label for="{i}">{label}<span class="hint">{hint}</span></label><input id="{i}" type="number" inputmode="decimal" min="0" step="{step}" value="{value}">'

calc = f"""<div class="pg-head">
<h1>Combien de temps gagneriez-vous ?</h1>
<p>Calculateur pour fournisseurs et grossistes. Entrez vos propres chiffres : le calcul reste dans votre navigateur, rien n’est envoyé.</p>
</div>
<div class="calc">
<form id="calc">
{field('c-orders', 'Commandes reçues par jour', 'Par téléphone, WhatsApp, e-mail ou papier', 25)}
{field('c-min', 'Minutes de saisie par commande', 'Écouter, recopier, vérifier les prix, préparer le bon', 4, '0.5')}
{field('c-days', 'Jours de livraison par mois', 'En général entre 20 et 26', 22)}
{field('c-errors', 'Erreurs de commande par mois', 'Mauvais article, mauvaise quantité, commande oubliée', 6)}
{field('c-errcost', 'Coût moyen d’une erreur (CHF)', 'Livraison en plus, marchandise perdue, avoir', 40)}
{field('c-remind', 'Heures de relance des factures par mois', 'Appels et e-mails aux clients en retard', 4, '0.5')}
{field('c-rate', 'Coût horaire de la personne qui saisit (CHF)', 'Salaire et charges', 40)}
</form>
<div class="calc-out" aria-live="polite">
<h2>Votre estimation par mois</h2>
<div class="calc-big"><span id="r-hours">0</span> h</div>
<p style="margin:6px 0 18px;color:#b9c2bd">de travail administratif en moins</p>
<div class="calc-row"><span>Saisie des commandes</span><b><span id="r-entry">0</span> h</b></div>
<div class="calc-row"><span>Relances de factures</span><b><span id="r-remind">0</span> h</b></div>
<div class="calc-row"><span>Valeur du temps gagné</span><b>CHF <span id="r-time">0</span></b></div>
<div class="calc-row"><span>Erreurs évitées</span><b>CHF <span id="r-err">0</span></b></div>
<div class="calc-row"><span>Total estimé par mois</span><b>CHF <span id="r-total">0</span></b></div>
<p class="calc-note">Hypothèses prudentes : 80 % du temps de saisie disparaît (le client commande lui-même dans son catalogue), les relances automatiques remplacent 75 % des relances à la main, et la moitié des erreurs est évitée. C’est une estimation à partir de vos chiffres, pas une promesse.</p>
</div>
</div>
{CTA}"""
page('/calculateur', 'Calculateur de temps gagné pour fournisseurs | SoOrder', 'Estimez les heures et l’argent que votre entreprise de distribution gagne chaque mois avec la commande en ligne de SoOrder, à partir de vos propres chiffres.', calc, '\n<script src="/assets/calculateur.js" defer></script>')

ROWS = [
  ('Prise de commande', 'Messages, appels et photos de listes à relire et recopier, souvent le soir.', 'Le client commande lui-même dans votre catalogue, à ses prix. La commande arrive prête à préparer.'),
  ('Erreurs', 'Un mot mal lu, une quantité oubliée, une commande perdue dans une conversation.', 'Les articles, unités et quantités sont choisis dans le catalogue. Rien à recopier.'),
  ('Prix et disponibilité', 'Le client ne voit pas vos prix ni les ruptures. Il faut répondre aux questions une à une.', 'Prix par client, promotions, ruptures et heures limites visibles avant de commander.'),
  ('Heure limite', 'Les commandes tardives arrivent quand même, et il faut rappeler.', 'L’heure limite est affichée, par fournisseur et par article, et la date de livraison suit.'),
  ('Préparation', 'Le bon est réécrit à la main ou imprimé depuis le téléphone.', 'Liste de préparation par emplacement, contrôle au scan, étiquettes colis.'),
  ('Livraison', 'Le client appelle pour savoir quand le livreur arrive.', 'Heure d’arrivée annoncée, preuve de livraison avec photo ou signature, retard annoncé aux clients suivants.'),
  ('Réclamations', 'Discussion au téléphone, avoir noté sur un papier.', 'Signalement avec photo depuis l’app, avoir créé et déduit de la commande suivante.'),
  ('Factures et paiements', 'Factures faites à part, relances à la main.', 'Facture QR suisse créée à la livraison, relances automatiques, rapprochement bancaire.'),
  ('Consignes', 'Caisses et fûts comptés de mémoire, litiges en fin d’année.', 'Consignes comptées à chaque livraison et facturées automatiquement.'),
  ('Traçabilité et froid', 'Lots et températures notés sur un cahier, quand ils le sont.', 'Lot noté sur chaque livraison, relevés de température, rappel de produit ciblé.'),
  ('Coût', 'Gratuit, mais le temps passé ne se voit pas.', 'Un abonnement mensuel, sans engagement. Le temps gagné se mesure avec notre calculateur.'),
]
cmp = """<div class="pg-head">
<h1>SoOrder ou WhatsApp et papier ?</h1>
<p>Beaucoup de fournisseurs et de restaurants travaillent très bien par téléphone et WhatsApp. Voici, concrètement, ce qui change au quotidien avec SoOrder.</p>
</div>
<table class="vs-table">
<thead><tr><th>Au quotidien</th><th>WhatsApp, téléphone et papier</th><th>Avec SoOrder</th></tr></thead>
<tbody>
""" + '\n'.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in ROWS) + """
</tbody>
</table>
<div class="vs-good">
<h2>Ce que WhatsApp fait bien</h2>
<p>C’est gratuit, tout le monde l’a déjà, et c’est rapide pour une question ou un imprévu. SoOrder garde ce côté direct : la messagerie avec vos clients est intégrée, et un client qui préfère écrire par WhatsApp ou SMS peut continuer, sa commande est reprise dans SoOrder.</p>
</div>
<p style="margin:26px 0 0;font-size:16px"><a href="/calculateur" style="text-decoration:underline">Calculez le temps que vous gagneriez</a></p>
""" + CTA
page('/comparatif', 'SoOrder ou WhatsApp et papier : ce qui change | SoOrder', 'Comparatif honnête entre la prise de commande par WhatsApp, téléphone et papier et la commande en ligne avec SoOrder, pour les fournisseurs et les restaurants.', cmp)

# --- Types de restaurant, glossaire, sécurité (contenu dans pages_content.py, quatre langues) ---
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pages_content import UI, TYPES, CAT_NAMES, GLOSSARY, SECURITY, UI2, CLIENT_RANGES, CLIENT_RANGES_TR, SUP_FAQ, TEMPLATES, UI3, SPECIALTIES, ARTICLES
from pages_content4 import ANSWERS, ANS_UI, INTEG, NEW_TRADES, NEW_TEMPLATES, TPL_UI, CALC_R, NEWS_DEC, SEC_MORE
from pages_content6 import BROCH
for _l in ('fr', 'de', 'it', 'en'):
  SECURITY[_l]['sections'] = list(SECURITY[_l]['sections']) + [(h, [t]) for h, t in SEC_MORE[_l]]
  UI2[_l]['tpl_intro'] = TPL_UI[_l]['intro']; UI2[_l]['tpl_desc'] = TPL_UI[_l]['desc']
TPL_EXT = {tid: ext for tid, ext, _ in NEW_TEMPLATES}
TEMPLATES = list(TEMPLATES) + [(tid, c) for tid, _, c in NEW_TEMPLATES]
gen = []  # lignes fr|de|it|en pour build_i18n.py
def tr(key_fn):
  vals = [key_fn(l) for l in ('fr', 'de', 'it', 'en')]
  if vals[0] != vals[1] or vals[0] != vals[3]: gen.append('|'.join(vals))
  return vals[0]
u = lambda k: tr(lambda l: UI[l][k])
CTA2 = lambda: f'<div class="pg-cta"><p>{u("cta")}</p><a href="https://pro.soorder.ch/#/inscription" class="btn-black">{u("start")}</a></div>'
os.makedirs(os.path.join(ROOT, 'type-restaurant'), exist_ok=True)
cards = []
for slug, cats, c in TYPES:
  name = tr(lambda l: c[l][0]); intro = tr(lambda l: c[l][1])
  cards.append(f'<a class="ty-card" href="/type-restaurant/{slug}"><h2>{name}</h2><p>{intro}</p></a>')
  col = lambda k, cls='': f'<div{cls}><h2>{u(k)}</h2><ul>' + ''.join(f'<li>{tr(lambda l, i=i: c[l][{"buy": 2, "watch": 3, "help": 4}[k]][i])}</li>' for i in range(len(c["fr"][{"buy": 2, "watch": 3, "help": 4}[k]]))) + '</ul></div>'
  links = ''.join(f'<a href="/fournisseurs-restaurants/{k}">{tr(lambda l, k=k: CAT_NAMES[l][k])}</a>' for k in cats)
  others = ''.join(f'<a href="/type-restaurant/{s2}">{tr(lambda l, c2=c2: c2[l][0])}</a>' for s2, _, c2 in TYPES if s2 != slug)
  main = (f'<div class="pg-head"><h1>{name}</h1><p>{intro}</p></div>\n<div class="ty-cols">{col("buy")}{col("watch")}{col("help", " class=\"ty-us\"")}</div>\n'
          f'<h2 class="ty-sub">{u("see")}</h2><div class="ty-links">{links}</div>\n<h2 class="ty-sub">{u("others")}</h2><div class="ty-links">{others}<a href="/types-de-restaurant">{u("types_h1")}</a></div>\n' + CTA2())
  page(f'/type-restaurant/{slug}', name + ' : ' + tr(lambda l: {'fr': 'fournisseurs et commandes', 'de': 'Lieferanten und Bestellungen', 'it': 'fornitori e ordini', 'en': 'suppliers and ordering'}[l]) + ' | SoOrder', intro, main)
  gen.append(name + ' : fournisseurs et commandes|' + c['de'][0] + ': Lieferanten und Bestellungen|' + c['it'][0] + ': fornitori e ordini|' + c['en'][0] + ': suppliers and ordering')
page('/types-de-restaurant', u('types_title') + ' | SoOrder', u('types_desc'),
     f'<div class="pg-head"><h1>{u("types_h1")}</h1><p>{u("types_intro")}</p></div>\n<div class="ty-grid">' + ''.join(cards) + '</div>\n' + CTA2())

# Glossaire : index (avec ancres, gardées pour les anciens liens) et une page par terme (/glossaire/terme)
from pages_content7 import GL_NEW, GL_REL, GL_PAGES, GL_UI
import unicodedata
_ak = lambda t: unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()
GLOSS = sorted(list(GLOSSARY) + list(GL_NEW), key=lambda g: _ak(g[1]['fr'][0]))
GDICT = dict(GLOSS)
gu = lambda k: tr(lambda l: GL_UI[l][k])
toc = ''.join(f'<a href="#{gid}">{tr(lambda l, g=g: g[l][0])}</a>' for gid, g in GLOSS)
items = ''.join(f'<div class="gl-item" id="{gid}"><dt><a href="/glossaire/{gid}">{tr(lambda l, g=g: g[l][0])}</a></dt><dd><p>{tr(lambda l, g=g: g[l][1])}</p><p><b>{u("in_soorder")}</b> {tr(lambda l, g=g: g[l][2])}</p></dd></div>' for gid, g in GLOSS)
page('/glossaire', u('gl_title') + ' | SoOrder', u('gl_desc'),
     f'<div class="pg-head"><h1>{u("gl_h1")}</h1><p>{u("gl_intro")}</p></div>\n<nav class="gl-toc" aria-label="{u("gl_h1")}">{toc}</nav>\n<dl class="gl-list">{items}</dl>\n' + CTA2())
os.makedirs(os.path.join(ROOT, 'glossaire'), exist_ok=True)
for gid, g in GLOSS:
  term = tr(lambda l, g=g: g[l][0]); dfn = tr(lambda l, g=g: g[l][1]); ins = tr(lambda l, g=g: g[l][2])
  rel, see = GL_REL[gid]
  rl = ''.join(f'<a href="/glossaire/{r}">{tr(lambda l, r=r: GDICT[r][l][0])}</a>' for r in rel)
  sl = tr(lambda l, see=see: GL_PAGES[see][{'fr': 0, 'de': 1, 'it': 2, 'en': 3}[l]])
  page(f'/glossaire/{gid}', term + ' : ' + GL_UI['fr']['def'] + ' | SoOrder', dfn,
       f'<article class="gl-term"><div class="pg-head"><h1>{term}</h1><p class="gl-def">{dfn}</p></div>\n'
       f'<h2 class="ty-sub" style="margin-top:10px">{u("in_soorder").rstrip(" :").rstrip(":")}</h2><p style="max-width:760px;font-size:17px;line-height:1.7;margin:8px 0 0">{ins[:1].upper() + ins[1:]}</p></article>\n'
       f'<h2 class="ty-sub">{gu("rel")}</h2><div class="ty-links">{rl}<a href="/glossaire">{gu("all")}</a></div>\n'
       f'<h2 class="ty-sub">{gu("see")}</h2><div class="ty-links"><a href="{see}">{sl}</a></div>\n' + CTA2())
  gen.append('|'.join(f'{g[l][0]}{" : " if l == "fr" else ": "}{GL_UI[l]["def"]}' for l in ('fr', 'de', 'it', 'en')))
  gen.append('|'.join(g[l][2][:1].upper() + g[l][2][1:] for l in ('fr', 'de', 'it', 'en')))
gen.append('Dans SoOrder|In SoOrder|In SoOrder|In SoOrder')

secs = ''.join(f'<div><h2>{tr(lambda l, i=i: SECURITY[l]["sections"][i][0])}</h2>' + ''.join(f'<p>{tr(lambda l, i=i, j=j: SECURITY[l]["sections"][i][1][j])}</p>' for j in range(len(SECURITY["fr"]["sections"][i][1]))) + '</div>' for i in range(len(SECURITY['fr']['sections'])))
rows = ''.join('<tr>' + ''.join(f'<td>{tr(lambda l, i=i, j=j: SECURITY[l]["rows"][i][j])}</td>' for j in range(3)) + '</tr>' for i in range(len(SECURITY['fr']['rows'])))
page('/securite', u('sec_title') + ' | SoOrder', u('sec_desc'),
     f'<div class="pg-head"><h1>{u("sec_h1")}</h1><p>{u("sec_intro")}</p></div>\n<div class="sec-list">{secs}</div>\n'
     f'<h2 class="ty-sub">{u("who")}</h2><table class="who"><thead><tr><th>{u("col_who")}</th><th>{u("col_sees")}</th><th>{u("col_not")}</th></tr></thead><tbody>{rows}</tbody></table>\n'
     f'<p style="margin:26px 0 0;font-size:16px"><a href="/confidentialite" style="text-decoration:underline">{u("policy")}</a></p>\n' + CTA2())
# --- Devenir fournisseur ---
u2 = lambda k: tr(lambda l: UI2[l][k])
opts = ''.join(f'<option>{tr(lambda l, i=i: (CLIENT_RANGES if l == "fr" else CLIENT_RANGES_TR[l])[i])}</option>' for i in range(len(CLIENT_RANGES)))
inp = lambda i, k, typ='text', req=True, extra='': f'<div><label for="{i}">{u2(k)}</label><input id="{i}" name="{i}" type="{typ}"{" required" if req else ""}{extra}></div>'
form = (f'<form class="sup-form" action="https://formspree.io/f/mdavkvna" method="POST" data-merci="fournisseur">'
  '<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">'
  '<input type="hidden" name="_subject" value="Demande fournisseur depuis soorder.ch">'
  # Formulaire en deux temps : l'entreprise et le téléphone d'abord, le reste facultatif ensuite (assets/form-steps.js ; sans JavaScript tout est visible)
  + f'<p class="full fs-count" data-fs="1" hidden>{tr(lambda l: {"fr": "Étape 1 sur 2", "de": "Schritt 1 von 2", "it": "Passo 1 di 2", "en": "Step 1 of 2"}[l])}</p>'
  + f'<p class="full fs-count" data-fs="2" hidden>{tr(lambda l: {"fr": "Étape 2 sur 2 : facultatif, mais cela nous aide à préparer l’appel", "de": "Schritt 2 von 2: freiwillig, hilft uns aber, das Gespräch vorzubereiten", "it": "Passo 2 di 2: facoltativo, ma ci aiuta a preparare la chiamata", "en": "Step 2 of 2: optional, but it helps us prepare the call"}[l])}</p>'
  + '<div class="full fs-step" data-step="1"><div class="sup-form-in">' + inp('entreprise', 'f_company', extra=' autocomplete="organization"') + inp('telephone', 'f_phone', 'tel', extra=' autocomplete="tel"') + '</div>'
  + f'<button type="button" class="btn-black fs-next" hidden>{tr(lambda l: {"fr": "Continuer", "de": "Weiter", "it": "Continua", "en": "Continue"}[l])}</button></div>'
  + '<div class="full fs-step" data-step="2"><div class="sup-form-in">'
  + inp('nom', 'f_name', req=False, extra=' autocomplete="name"') + inp('email', 'f_email', 'email', req=False, extra=' autocomplete="email"')
  + inp('ville', 'f_city', req=False, extra=' autocomplete="address-level2"')
  + f'<div><label for="clients">{u2("f_clients")}</label><select id="clients" name="clients"><option value="">{u2("f_choose")}</option>{opts}</select></div>'
  + f'<div class="full"><label for="produits">{u2("f_products")}</label><input id="produits" name="produits" type="text" placeholder="{u2("f_products_ph")}"></div>'
  + f'<div class="full"><label for="message">{u2("f_msg")}</label><textarea id="message" name="message" maxlength="1000"></textarea></div></div></div>'
  + f'<button type="submit" class="btn-black full">{u2("f_send")}</button>'
  + f'<p class="fine full"><a href="/confidentialite" style="text-decoration:underline">{u2("f_privacy")}</a></p>'
  + f'<p data-msg="ok" hidden>{u2("f_ok")}</p><p data-msg="err" hidden>{u2("f_err")}</p><p data-msg="sending" hidden>{u2("f_sending")}</p>'
  + '</form>')
why = ''.join(f'<li>{tr(lambda l, i=i: UI2[l]["why"][i])}</li>' for i in range(len(UI2['fr']['why'])))
steps = ''.join(f'<li>{tr(lambda l, i=i: UI2[l]["steps"][i])}</li>' for i in range(len(UI2['fr']['steps'])))
page('/devenir-fournisseur', u2('sup_title') + ' | SoOrder', u2('sup_desc'),
     f'<div class="pg-head"><h1>{u2("sup_h1")}</h1><p>{u2("sup_intro")}</p></div>\n<div class="sup-grid"><div class="sup-side"><h2>{u2("sup_why")}</h2><ul>{why}</ul><h2>{u2("sup_steps")}</h2><ol>{steps}</ol><p style="margin:22px 0 0"><a class="btn-line" href="/modeles/brochure-soorder-fr.pdf" download>{tr(lambda l: BROCH[l]["dl"])}</a></p></div>{form}</div>',
     '\n<script src="/assets/form-steps.js" defer></script>\n<script src="/assets/form.js" defer></script>')

# --- Questions des fournisseurs ---
qa = ''.join(f'<details><summary>{tr(lambda l, i=i: SUP_FAQ[l][i][0])}</summary><p>{tr(lambda l, i=i: SUP_FAQ[l][i][1])}</p></details>' for i in range(len(SUP_FAQ['fr'])))
page('/questions-fournisseurs', u2('faq_title') + ' | SoOrder', u2('faq_desc'),
     f'<div class="pg-head"><h1>{u2("faq_h1")}</h1><p>{u2("faq_intro")}</p></div>\n<div class="qa">{qa}</div>\n'
     f'<div class="pg-cta"><a href="/devenir-fournisseur" class="btn-black">{u2("faq_cta")}</a><a href="/fournisseurs" class="btn-line">{tr(lambda l: {"fr": "Page Fournisseurs", "de": "Seite Lieferanten", "it": "Pagina Fornitori", "en": "Suppliers page"}[l])}</a></div>')

# --- Modèles gratuits ---
cards = ''.join(f'<div class="tpl-card"><h2>{tr(lambda l, c=c: c[l][0])}</h2><p>{tr(lambda l, c=c: c[l][1])}</p><p><b>{u2("tpl_soorder")}</b> {tr(lambda l, c=c: c[l][2])}</p><a class="btn-black" href="/modeles/{tid}-fr.{TPL_EXT.get(tid, 'pdf')}" download>{u2("tpl_dl") if TPL_EXT.get(tid, 'pdf') == 'pdf' else tr(lambda l: TPL_UI[l]['xlsx'])}</a></div>' for tid, c in TEMPLATES)
page('/modeles-gratuits', u2('tpl_title') + ' | SoOrder', u2('tpl_desc'),
     f'<div class="pg-head"><h1>{u2("tpl_h1")}</h1><p>{u2("tpl_intro")}</p></div>\n<div class="tpl">{cards}</div>\n' + CTA2())

# --- Comment ça marche ---
u3 = lambda k: tr(lambda l: UI3[l][k])
def steps3(key):
  return '<ol class="hiw-steps">' + ''.join(f'<li><h3>{tr(lambda l, i=i: UI3[l][key][i][0])}</h3><p>{tr(lambda l, i=i: UI3[l][key][i][1])}</p></li>' for i in range(3)) + '</ol>'
fig = lambda src, alt: f'<figure><img src="/assets/ecrans/{src}_fr.webp" alt="{u3(alt)}" loading="lazy" width="780" height="1560"><figcaption>{u3("example")}</figcaption></figure>'
figw = lambda src, alt: f'<figure><img src="/assets/ecrans/{src}_fr.webp" alt="{u3(alt)}" loading="lazy" width="1600" height="1000"><figcaption>{u3("example")}</figcaption></figure>'
page('/comment-ca-marche', u3('how_title') + ' | SoOrder', u3('how_desc'),
     f'<div class="pg-head"><h1>{u3("how_h1")}</h1><p>{u3("how_intro")}</p></div>\n<div class="hiw">'
     f'<h2 class="hiw-h">{u3("resto")}</h2><div class="hiw-row">{steps3("r_steps")}<div class="hiw-shots">{fig("app-catalogue", "alt_cat")}{fig("app-panier", "alt_cart")}</div></div>'
     f'<h2 class="hiw-h">{u3("sup")}</h2><div class="hiw-row">{steps3("s_steps")}<div class="hiw-shots wide">{figw("pro-commandes", "alt_orders")}</div></div></div>\n' + CTA2())

# --- Annuaire par spécialité ---
spec_links = lambda cur: ''.join(f'<a href="/{sl}">{tr(lambda l, c=c: c[l][0])}</a>' for sl, _, c in SPECIALTIES if sl != cur) + f'<a href="/annuaire">{u3("all_dir")}</a>'
for sl, key, c in SPECIALTIES:
  name = tr(lambda l, c=c: c[l][0]); intro = tr(lambda l, c=c: c[l][1])
  page('/' + sl, name + ' | SoOrder', intro,
       f'<div class="pg-head"><h1>{name}</h1><p>{intro}</p></div>\n<div id="dir" class="dir" aria-live="polite" data-spec="{key}"><p class="dir-empty">Chargement des fournisseurs…</p></div>\n'
       f'<h2 class="ty-sub">{u3("spec_see")}</h2><div class="ty-links">{spec_links(sl)}</div>\n' + CTA2(),
       '\n<script src="/assets/annuaire.js" defer></script>')

# --- Chaînes et cuisines centrales ---
items = ''.join(f'<div><h2>{tr(lambda l, i=i: UI3[l]["chain_items"][i][0])}</h2><p>{tr(lambda l, i=i: UI3[l]["chain_items"][i][1])}</p></div>' for i in range(len(UI3['fr']['chain_items'])))
page('/chaines-et-cuisines-centrales', u3('chain_title') + ' | SoOrder', u3('chain_desc'),
     f'<div class="pg-head"><h1>{u3("chain_h1")}</h1><p>{u3("chain_intro")}</p></div>\n<div class="chain">{items}</div>\n'
     f'<div class="pg-cta"><a href="mailto:contact@soorder.ch?subject=Groupe%20de%20restaurants" class="btn-black">{u3("chain_cta")}</a></div>')

# --- Conseils ---
os.makedirs(os.path.join(ROOT, 'conseils'), exist_ok=True)
def fdate(d, l):
  y, m, dd = d.split('-'); return f'{int(dd)}.{m}.{y}'
cards = ''
for slug, date, c in ARTICLES:
  title = tr(lambda l, c=c: c[l][0]); lead = tr(lambda l, c=c: c[l][1])
  secs = ''.join(f'<h2>{tr(lambda l, c=c, i=i: c[l][2][i][0])}</h2>' + ''.join(f'<p>{tr(lambda l, c=c, i=i, j=j: c[l][2][i][1][j])}</p>' for j in range(len(c['fr'][2][i][1]))) for i in range(len(c['fr'][2])))
  page(f'/conseils/{slug}', title + ' | SoOrder', lead,
       f'<article class="art"><div class="pg-head"><time datetime="{date}">{fdate(date, "fr")}</time><h1>{title}</h1><p>{lead}</p></div>{secs}'
       f'<p style="margin-top:30px"><a href="/conseils-achats" style="text-decoration:underline">{u3("back")}</a></p></article>\n' + CTA2())
  cards += f'<a class="adv-card" href="/conseils/{slug}"><time datetime="{date}">{fdate(date, "fr")}</time><h2>{title}</h2><p>{lead}</p></a>'
page('/conseils-achats', u3('adv_title') + ' | SoOrder', u3('adv_desc'),
     f'<div class="pg-head"><h1>{u3("adv_h1")}</h1><p>{u3("adv_intro")}</p></div>\n<div class="adv-list">{cards}</div>\n' + CTA2())


# --- Pages métiers, démo, CRM, inviter mon fournisseur, ambassadeur, nouveautés, aide (pages_content2.py) ---
import json
from pages_content2 import TRADES, U
TRADES = list(TRADES) + NEW_TRADES
for _l in U:
  _m, _items = U[_l]['news'][0]
  U[_l]['news'][0] = (_m, NEWS_DEC[_l] + [x for x in _items if x[0] not in {n[0] for n in NEWS_DEC[_l]}])
v = lambda k: tr(lambda l: U[l][k])
LP = lambda l, path: path if l == 'fr' else '/' + l + ('/' if path == '/' else path)
# Captures dans assets/ecrans, une par langue (« _fr » devient « _de » etc. dans build_i18n.py) : pro-… en paysage, app-… en portrait
def shot(name, alt):
  wide = name.startswith('pro-'); w, h = (1600, 1000) if wide else (780, 1560)
  cls = ' wide' if wide else ''
  return f'<div class="hiw-shots{cls}"><figure><img src="/assets/ecrans/{name}_fr.webp" alt="{alt}" loading="lazy" width="{w}" height="{h}"><figcaption>{v("shot")}</figcaption></figure></div>'
SUPCTA = lambda: f'<div class="pg-cta"><p>{v("sup_cta")}</p><a href="/devenir-fournisseur" class="btn-black">{v("sup_btn")}</a><a href="/demo" class="btn-line">{v("demo_btn")}</a></div>'

os.makedirs(os.path.join(ROOT, 'metiers'), exist_ok=True)
tcards = ''
for slug, img, c in TRADES:
  title = tr(lambda l, c=c: c[l][0]); intro = tr(lambda l, c=c: c[l][1])
  pains = ''.join(f'<li>{tr(lambda l, c=c, i=i: c[l][2][i])}</li>' for i in range(3))
  feats = ''.join(f'<div><h2>{tr(lambda l, c=c, i=i: c[l][3][i][0])}</h2><p>{tr(lambda l, c=c, i=i: c[l][3][i][1])}</p></div>' for i in range(len(c['fr'][3])))
  others = ''.join(f'<a href="/metiers/{s2}">{tr(lambda l, c2=c2: c2[l][0])}</a>' for s2, _, c2 in TRADES if s2 != slug)
  page(f'/metiers/{slug}', title + ' | SoOrder', intro,
       f'<div class="pg-head"><h1>{title}</h1><p>{intro}</p></div>\n'
       f'<div class="hiw-row"><div><h2 class="tr-h">{v("pains")}</h2><ul class="tr-pains">{pains}</ul></div>{shot(img, title)}</div>\n'
       f'<h2 class="tr-h">{v("feats")}</h2><div class="sec-list">{feats}</div>\n'
       f'<h2 class="ty-sub">{v("other_trades")}</h2><div class="ty-links">{others}<a href="/metiers">{v("trades_h1")}</a></div>\n' + SUPCTA())
  tcards += f'<a class="ty-card" href="/metiers/{slug}"><h2>{title}</h2><p>{intro}</p></a>'
page('/metiers', v('trades_title') + ' | SoOrder', v('trades_desc'),
     f'<div class="pg-head"><h1>{v("trades_h1")}</h1><p>{v("trades_intro")}</p></div>\n<div class="ty-grid">{tcards}</div>\n' + SUPCTA())

# Démo interactive (données fictives, aucune requête)
prods = ''.join(f'<li class="dp" data-price="{c[2]}"><span class="dp-n">{tr(lambda l, i=i: U[l]["demo_products"][i][0])}</span>'
                f'<span class="dp-p">CHF {c[2]:.2f} / <span class="dp-u">{tr(lambda l, i=i: U[l]["demo_products"][i][1])}</span></span>'
                f'<span class="dp-q"><button type="button" data-act="-" aria-label="{v("demo_remove")}">−</button><b>0</b><button type="button" data-act="+" aria-label="{v("demo_add")}">+</button></span></li>'
                for i, c in enumerate(U['fr']['demo_products']))
dsteps = ''.join(f'<li><p>{tr(lambda l, i=i: U[l]["demo_steps"][i])}</p></li>' for i in range(3))
caps = ''.join(f'<span data-cap="{i}" hidden>{tr(lambda l, i=i: U[l]["demo_steps"][i])}</span>' for i in range(3)) + f'<span data-cap="3" hidden>{v("demo_confirmed")}</span>'
demo = (f'<div class="pg-head"><h1>{v("demo_h1")}</h1><p>{v("demo_intro")}</p></div>\n'
  f'<ol class="hiw-steps demo-steps">{dsteps}</ol>\n'
  f'<div class="demo" id="demo"><div class="demo-cap" aria-live="polite">{caps}</div>'
  f'<section class="demo-col" aria-label="{v("demo_resto")}"><h2>{v("demo_resto")}</h2><p class="demo-who">{v("demo_supplier")}</p><ul class="demo-prods">{prods}</ul>'
  f'<div class="demo-cart"><h3>{v("demo_cart")}</h3><p class="dc-empty">{v("demo_empty")}</p><ul class="dc-lines"></ul>'
  f'<div class="dc-row"><span>{v("demo_total")}</span><b>CHF <span class="dc-total">0.00</span></b></div>'
  f'<div class="dc-row"><span>{v("demo_date")}</span><span class="dc-dates"><button type="button" class="chip-d on" data-d="1">{v("demo_tomorrow")}</button><button type="button" class="chip-d" data-d="2">{v("demo_after")}</button></span></div>'
  f'<button type="button" class="btn-black dc-send" disabled>{v("demo_send")}</button></div></section>'
  f'<section class="demo-col demo-dark" aria-label="{v("demo_sup")}"><h2>{v("demo_sup")}</h2><p class="ds-wait">{v("demo_wait")}</p>'
  f'<div class="ds-order" hidden><h3>{v("demo_new")}</h3><p class="demo-who">{v("demo_from")}</p><p class="ds-date"></p><h4>{v("demo_prep")}</h4><ul class="ds-lines"></ul>'
  f'<div class="ds-total"></div><button type="button" class="btn-green ds-confirm">{v("demo_confirm")}</button><p class="ds-ok" hidden>{v("demo_confirmed")}</p>'
  f'<button type="button" class="btn-line ds-restart" hidden>{v("demo_restart")}</button></div></section></div>\n'
  f'<h2 class="ty-sub demo-vh">{v("demo_video")}</h2><video class="demo-video" controls muted playsinline preload="none" data-base="/assets/video/demo" width="1280" height="720" poster="/assets/video/demo-poster.webp"></video>\n'
  + SUPCTA())
page('/demo', v('demo_title') + ' | SoOrder', v('demo_desc'), demo, '\n<script src="/assets/demo.js" defer></script>')

# CRM pour fournisseurs
cf = ''.join(f'<div><h2>{tr(lambda l, i=i: U[l]["crm_feats"][i][0])}</h2><p>{tr(lambda l, i=i: U[l]["crm_feats"][i][1])}</p></div>' for i in range(len(U['fr']['crm_feats'])))
page('/crm-fournisseurs', v('crm_title') + ' | SoOrder', v('crm_desc'),
     f'<div class="pg-head"><h1>{v("crm_h1")}</h1><p>{v("crm_intro")}</p></div>\n{shot("pro-crm", v("crm_title"))}\n<div class="sec-list" style="margin-top:40px">{cf}</div>\n'
     f'<div class="hiw-row" style="margin-top:40px">{shot("pro-crm-equipe", v("crm_title"))}<p class="tr-note">{v("crm_note")}</p></div>\n' + SUPCTA())

# Inviter mon fournisseur (restaurants)
iw = lambda i, k, typ='text', req=True, extra='': f'<div><label for="{i}">{v(k)}</label><input id="{i}" name="{i}" type="{typ}"{" required" if req else ""}{extra}></div>'
iform = ('<form class="sup-form" action="https://formspree.io/f/mdavkvna" method="POST" data-merci="invitation">'
  '<input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">'
  '<input type="hidden" name="_subject" value="Invitation d’un fournisseur depuis soorder.ch">'
  + iw('nom', 'f_you', extra=' autocomplete="name"') + iw('restaurant', 'f_resto', extra=' autocomplete="organization"')
  + iw('email', 'f_mail', 'email', extra=' autocomplete="email"') + iw('telephone', 'f_tel', 'tel', False, ' autocomplete="tel"')
  + iw('fournisseur', 'f_sup') + iw('contact_fournisseur', 'f_supc')
  + f'<div class="full"><label for="produits">{v("f_supk")}</label><input id="produits" name="produits" type="text" placeholder="{v("f_supk_ph")}"></div>'
  + f'<div class="full"><label for="message">{v("f_note")}</label><textarea id="message" name="message" maxlength="1000"></textarea></div>'
  + f'<label class="full fine-check"><input type="checkbox" name="accord" value="oui" required> {v("f_agree")}</label>'
  + f'<button type="submit" class="btn-black full">{v("f_go")}</button>'
  + f'<p class="fine full"><a href="/confidentialite" style="text-decoration:underline">{u2("f_privacy")}</a></p>'
  + f'<p data-msg="ok" hidden>{v("f_okmsg")}</p><p data-msg="err" hidden>{u2("f_err")}</p><p data-msg="sending" hidden>{u2("f_sending")}</p>'
  + '</form>')
iwhy = ''.join(f'<li>{tr(lambda l, i=i: U[l]["inv_why"][i])}</li>' for i in range(3))
isteps = ''.join(f'<li>{tr(lambda l, i=i: U[l]["inv_steps"][i])}</li>' for i in range(3))
page('/inviter-mon-fournisseur', v('inv_title') + ' | SoOrder', v('inv_desc'),
     f'<div class="pg-head"><h1>{v("inv_h1")}</h1><p>{v("inv_intro")}</p></div>\n<div class="sup-grid"><div class="sup-side"><h2>{v("f_why")}</h2><ul>{iwhy}</ul><h2>{v("f_how")}</h2><ol>{isteps}</ol></div>{iform}</div>',
     '\n<script src="/assets/form.js" defer></script>')

# Ambassadeur (fournisseurs)
lv = ''.join(f'<div class="amb-card"><h2>{tr(lambda l, i=i: U[l]["amb_levels"][i][0])}</h2><p>{tr(lambda l, i=i: U[l]["amb_levels"][i][1])}</p></div>' for i in range(3))
ast = ''.join(f'<li><p>{tr(lambda l, i=i: U[l]["amb_steps"][i])}</p></li>' for i in range(3))
page('/ambassadeur', v('amb_title') + ' | SoOrder', v('amb_desc'),
     f'<div class="pg-head"><h1>{v("amb_h1")}</h1><p>{v("amb_intro")}</p></div>\n<div class="amb-grid">{lv}</div>\n'
     f'<h2 class="ty-sub">{v("amb_steps_h")}</h2><ol class="hiw-steps" style="margin-top:16px">{ast}</ol>\n'
     f'<p style="margin:10px 0 0;font-size:16px"><a href="/parrainage" style="text-decoration:underline">{v("amb_resto")}</a></p>\n'
     f'<div class="pg-cta"><a href="https://pro.soorder.ch/#/inviter" class="btn-black">{v("amb_btn")}</a><a href="/devenir-fournisseur" class="btn-line">{v("sup_btn")}</a></div>')

# Nouveautés
nw = ''
for mi in range(len(U['fr']['news'])):
  month = tr(lambda l, mi=mi: U[l]['news'][mi][0])
  items = ''.join(f'<div><h3>{tr(lambda l, mi=mi, i=i: U[l]["news"][mi][1][i][0])}</h3><p>{tr(lambda l, mi=mi, i=i: U[l]["news"][mi][1][i][1])}</p></div>' for i in range(len(U['fr']['news'][mi][1])))
  nw += f'<section class="news-m"><h2>{month}</h2><div class="news-list">{items}</div></section>'
page('/nouveautes', v('news_title') + ' | SoOrder', v('news_desc'),
     f'<div class="pg-head"><h1>{v("news_h1")}</h1><p>{v("news_intro")}</p></div>\n{nw}\n' + CTA2())


# --- Outils pour fournisseurs, aperçu de catalogue, fiduciaires (pages_content3.py) ---
from pages_content3 import U3
w = lambda k: tr(lambda l: U3[l][k])
tl = ''.join(f'<div><h2>{tr(lambda l, i=i: U3[l]["tools"][i][0])}</h2><p>{tr(lambda l, i=i: U3[l]["tools"][i][1])}</p></div>' for i in range(len(U3['fr']['tools'])))
badge = (f'<div class="tools-badge"><h2 class="ty-sub" style="margin-top:0">{w("tools_badge_h")}</h2><div class="sbd-row" translate="no">'
         f'<span class="sbd sbd-dark"><b>{w("tools_badge")}</b> {w("tools_badge2")}</span><span class="sbd sbd-green"><b>{w("tools_badge")}</b> {w("tools_badge2")}</span>'
         f'<span class="sbd sbd-light"><b>{w("tools_badge")}</b> {w("tools_badge2")}</span></div></div>')
page('/outils-fournisseurs', w('tools_title') + ' | SoOrder', w('tools_desc'),
     f'<div class="pg-head"><h1>{w("tools_h1")}</h1><p>{w("tools_intro")}</p></div>\n<div class="sec-list">{tl}</div>\n{badge}\n'
     f'<div class="pg-cta"><a href="https://pro.soorder.ch/#/inviter" class="btn-black">{w("tools_btn")}</a><a href="/ambassadeur" class="btn-line">{v("foot_amb")}</a></div>')

apt = ''.join(f'<span data-t="{k}" hidden>{w("ap_" + k)}</span>' for k in ('count', 'empty', 'other', 'unit', 'skipped'))
apex = ''.join(f'<span data-ex hidden>{tr(lambda l, i=i: U3[l]["ap_ex"].split(chr(10))[i])}</span>' for i in range(len(U3['fr']['ap_ex'].split(chr(10)))))
page('/apercu-catalogue', w('ap_title') + ' | SoOrder', w('ap_desc'),
     f'<div class="pg-head"><h1>{w("ap_h1")}</h1><p>{w("ap_intro")}</p></div>\n'
     f'<div class="ap" id="ap">{apt}{apex}'
     f'<div class="ap-in"><label for="ap-text">{w("ap_label")}</label><textarea id="ap-text" spellcheck="false" maxlength="40000"></textarea>'
     f'<div class="ap-btns"><button type="button" class="btn-line" id="ap-fill">{w("ap_example")}</button><button type="button" class="btn-line" id="ap-clear">{w("ap_clear")}</button></div>'
     f'<p class="ap-note" id="ap-note" aria-live="polite"></p></div>'
     f'<div class="ap-out"><p class="ap-cap">{w("ap_phone")}</p><div class="ap-phone"><div class="ap-bar"></div><div class="ap-list" id="ap-list"></div></div></div></div>\n'
     f'<p style="margin:28px 0 0;font-size:16px">{w("ap_next")}</p>\n' + SUPCTA(), '\n<script src="/assets/apercu.js" defer></script>')

ff = ''.join(f'<div><h2>{tr(lambda l, i=i: U3[l]["fidu_feats"][i][0])}</h2><p>{tr(lambda l, i=i: U3[l]["fidu_feats"][i][1])}</p></div>' for i in range(len(U3['fr']['fidu_feats'])))
fs = ''.join(f'<li><p>{tr(lambda l, i=i: U3[l]["fidu_steps"][i])}</p></li>' for i in range(len(U3['fr']['fidu_steps'])))
page('/fiduciaires', w('fidu_title') + ' | SoOrder', w('fidu_desc'),
     f'<div class="pg-head"><h1>{w("fidu_h1")}</h1><p>{w("fidu_intro")}</p></div>\n<div class="sec-list">{ff}</div>\n'
     f'<h2 class="ty-sub">{w("fidu_steps_h")}</h2><ol class="hiw-steps" style="margin-top:16px">{fs}</ol>\n'
     f'<div class="pg-cta"><p>{w("fidu_cta")}</p><a href="mailto:contact@soorder.ch" class="btn-black">{w("fidu_mail")}</a><a href="/securite" class="btn-line">{u("sec_h1")}</a></div>')


# Comparatif : comment passer de WhatsApp à SoOrder en douceur (ajouté après coup, la page est régénérée)
ms = ''.join(f'<li><p>{tr(lambda l, i=i: U3[l]["move_steps"][i])}</p></li>' for i in range(len(U3['fr']['move_steps'])))
MOVE = f'<h2 class="ty-sub">{w("move_h")}</h2><ol class="hiw-steps" style="margin-top:16px">{ms}</ol>\n'
assert cmp.endswith(CTA)
page('/comparatif', 'SoOrder ou WhatsApp et papier : ce qui change | SoOrder', 'Comparatif honnête entre la prise de commande par WhatsApp, téléphone et papier et la commande en ligne avec SoOrder, pour les fournisseurs et les restaurants.', cmp[:-len(CTA)] + MOVE + CTA)


# Avant / après : la même commande par WhatsApp et dans SoOrder (exemple fictif), en tête du comparatif
msgs = ''.join(f'<div class="ba-msg{" ba-media" if i in (3, 4) else ""}"><span>{tr(lambda l, i=i: U3[l]["ba_msgs"][i])}</span><time>{U3["fr"]["ba_time"][i]}</time></div>' for i in range(len(U3['fr']['ba_msgs'])))
lines = ''.join(f'<li><span>{tr(lambda l, i=i: U3[l]["ba_lines"][i][0])}</span><b>{tr(lambda l, i=i: U3[l]["ba_lines"][i][1])}</b><span>CHF {U3["fr"]["ba_lines"][i][2]}</span></li>' for i in range(len(U3['fr']['ba_lines'])))
pts = ''.join(f'<li>{tr(lambda l, i=i: U3[l]["ba_points"][i])}</li>' for i in range(3))
BA = (f'<section class="ba" aria-label="{w("ba_h")}"><h2 class="ty-sub" style="margin-top:0">{w("ba_h")}</h2><p class="ba-note">{w("ba_note")}</p><div class="ba-grid">'
      f'<div><p class="ba-cap">{w("ba_before")}</p><div class="ba-chat">{msgs}</div></div>'
      f'<div><p class="ba-cap">{w("ba_after")}</p><div class="ba-order"><div class="ba-oh"><b>{w("ba_order")}</b><span class="ba-st">{w("ba_status")}</span></div>'
      f'<p class="ba-day">{w("ba_day")}</p><ul class="ba-lines">{lines}</ul><div class="ba-tot"><span>{w("ba_total")}</span><b>CHF 75.00</b></div></div>'
      f'<ul class="ba-pts">{pts}</ul></div></div></section>\n')
assert '<table class="vs-table">' in cmp
page('/comparatif', 'SoOrder ou WhatsApp et papier : ce qui change | SoOrder', 'Comparatif honnête entre la prise de commande par WhatsApp, téléphone et papier et la commande en ligne avec SoOrder, pour les fournisseurs et les restaurants.',
     cmp[:-len(CTA)].replace('<table class="vs-table">', BA + '<table class="vs-table">', 1) + MOVE + CTA)

# Page hors ligne (montrée par le service worker quand une page n'a jamais été ouverte)
page('/hors-ligne', w('off_title') + ' | SoOrder', w('off_p'),
     f'<div class="pg-head"><h1>{w("off_h1")}</h1><p>{w("off_p")}</p></div>\n<div class="pg-cta"><a href="/annuaire" class="btn-black">{w("off_btn")}</a></div>')


# Ce que fait l'IA dans SoOrder
aw = ''.join(f'<div><h2>{tr(lambda l, i=i: U3[l]["ai_with"][i][0])}</h2><p>{tr(lambda l, i=i: U3[l]["ai_with"][i][1])}</p></div>' for i in range(len(U3['fr']['ai_with'])))
ac = ''.join(f'<div><h2>{tr(lambda l, i=i: U3[l]["ai_calc"][i][0])}</h2><p>{tr(lambda l, i=i: U3[l]["ai_calc"][i][1])}</p></div>' for i in range(len(U3['fr']['ai_calc'])))
page('/ia', w('ai_title') + ' | SoOrder', w('ai_desc'),
     f'<div class="pg-head"><h1>{w("ai_h1")}</h1><p>{w("ai_intro")}</p></div>\n<h2 class="ty-sub" style="margin-top:0">{w("ai_with_h")}</h2><div class="sec-list" style="margin-top:16px">{aw}</div>\n'
     f'<h2 class="ty-sub">{w("ai_calc_h")}</h2><div class="sec-list" style="margin-top:16px">{ac}</div>\n'
     f'<h2 class="ty-sub">{w("ai_data_h")}</h2><p style="max-width:760px;font-size:16px;line-height:1.7">{w("ai_data")}</p>\n' + SUPCTA())
gen.append('|'.join(U3[l]['foot_ai'] for l in ('fr', 'de', 'it', 'en')))

# Aide : questions et réponses pour le bouton « Une question ? » (une fichier par langue)
os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
for l in ('fr', 'de', 'it', 'en'):
  ui = {k: U[l][k] for k in ('help_btn', 'help_h', 'help_ph', 'help_none', 'help_all', 'help_mail', 'help_close')}
  ui.update({k: U3[l][k] for k in ('help_ask', 'help_ai', 'help_wait', 'help_err', 'help_limit')})
  qa = [list(x) for x in U[l]['resto_faq']]; qa += [list(x) for x in SUP_FAQ[l] if x[0] not in {y[0] for y in qa}]
  links = [[a, LP(l, b)] for a, b in U[l]['help_links']] + [[U3[l]['help_status'], LP(l, '/statut')]]
  json.dump({'ui': ui, 'qa': qa, 'links': links, 'all': LP(l, '/questions-fournisseurs')}, open(os.path.join(ROOT, 'assets', f'aide-{l}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
gen.append('|'.join(U[l]['foot_trades'] for l in ('fr', 'de', 'it', 'en')))
gen.append('|'.join(U[l]['foot_news'] for l in ('fr', 'de', 'it', 'en')))
gen.append('|'.join(U[l]['foot_invite'] for l in ('fr', 'de', 'it', 'en')))
gen.append('|'.join(U[l]['foot_amb'] for l in ('fr', 'de', 'it', 'en')))
gen.append('|'.join(U[l]['foot_demo'] for l in ('fr', 'de', 'it', 'en')))
gen.append('Outils fournisseurs|Werkzeuge für Lieferanten|Strumenti per fornitori|Supplier tools')
gen.append('Fiduciaires|Treuhänder|Fiduciarie|Accountants')
gen.append('Aperçu du catalogue|Katalog-Vorschau|Anteprima del catalogo|Catalogue preview')


# --- Décembre 2026 : réponses courtes, intégrations et API, calculateur côté restaurant (pages_content4.py) ---
STYLE += """
.ans-short{max-width:760px;margin:0 0 34px;padding:22px 24px;border-radius:18px;background:#f3fbf7;border:1px solid #d5f3e5}
.ans-short p{margin:0;font-size:18px;line-height:1.65;color:#111}
.ans-short .ans-k{font-size:14px;font-weight:700;color:#0a6b43;margin-bottom:6px}
.api-box{max-width:860px;margin-top:14px;padding:24px;border:1px solid #e7e9e8;border-radius:18px}
.api-box p{margin:0 0 12px;font-size:16px;line-height:1.7;color:#3d4440}
.api-box h3{margin:18px 0 8px;font-size:17px;font-weight:800}
.api-box pre{margin:0;padding:14px 16px;border-radius:12px;background:#0b0f0d;color:#e9f7f0;font-size:13px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
.api-box code{font-size:14px;overflow-wrap:anywhere}
.calc-r{margin-top:60px;padding-top:40px;border-top:1px solid #e7e9e8}
.calc-r h2.ty-sub{margin-top:0}
"""
a4 = lambda k: tr(lambda l: ANS_UI[l][k])
os.makedirs(os.path.join(ROOT, 'reponses'), exist_ok=True)
acards = ''
for slug, c in ANSWERS:
  q = tr(lambda l, c=c: c[l][0]); short = tr(lambda l, c=c: c[l][1])
  secs = ''.join(f'<h2>{tr(lambda l, c=c, i=i: c[l][2][i][0])}</h2><p>{tr(lambda l, c=c, i=i: c[l][2][i][1])}</p>' for i in range(len(c['fr'][2])))
  more = ''.join(f'<a href="{c["fr"][3][i][1]}">{tr(lambda l, c=c, i=i: c[l][3][i][0])}</a>' for i in range(len(c['fr'][3])))
  others = ''.join(f'<a href="/reponses/{s2}">{tr(lambda l, c2=c2: c2[l][0])}</a>' for s2, c2 in ANSWERS if s2 != slug)
  page(f'/reponses/{slug}', q + ' | SoOrder', short,
       f'<div class="pg-head"><h1>{q}</h1></div>\n<div class="ans-short"><p class="ans-k">{a4("short")}</p><p>{short}</p></div>\n'
       f'<div class="art">{secs}</div>\n<h2 class="ty-sub">{a4("more")}</h2><div class="ty-links">{more}</div>\n'
       f'<h2 class="ty-sub">{a4("others")}</h2><div class="ty-links">{others}<a href="/reponses">{a4("all")}</a></div>\n' + CTA2())
  acards += f'<a class="adv-card" href="/reponses/{slug}"><h2>{q}</h2><p>{short}</p></a>'
page('/reponses', a4('title') + ' | SoOrder', a4('desc'),
     f'<div class="pg-head"><h1>{a4("h1")}</h1><p>{a4("intro")}</p></div>\n<div class="adv-list">{acards}</div>\n' + CTA2())
gen.append('|'.join(ANS_UI[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

ig = lambda k: tr(lambda l: INTEG[l][k])
EP = 'https://roamxurdzxeokuglmiji.supabase.co/functions/v1/erp-sync'
items = ''.join(f'<div><h2>{tr(lambda l, i=i: INTEG[l]["items"][i][0])}</h2><p>{tr(lambda l, i=i: INTEG[l]["items"][i][1])}</p></div>' for i in range(len(INTEG['fr']['items'])))
api = (f'<div class="api-box"><p>{ig("api_p")}</p><p><code translate="no">{EP}</code></p>'
       f'<h3>{ig("api_prod")}</h3><pre translate="no">{{ "action": "products", "items": [\n  {{ "ref": "MOZ-1", "price_ht": 10.50, "stock": 40, "active": true }},\n  {{ "ean": "7610000000000", "stock": 0 }},\n  {{ "ref": "BUR-2", "name": "Burrata 125 g", "unit": "pce", "price_ht": 2.90, "vat_rate": 2.6 }} ] }}</pre>'
       f'<h3>{ig("api_ord")}</h3><pre translate="no">{{ "action": "orders", "since": "2026-12-01T00:00:00Z" }}</pre>'
       f'<p style="margin:14px 0 0">{ig("api_hook")}</p></div>')
page('/integrations', ig('title') + ' | SoOrder', ig('desc'),
     f'<div class="pg-head"><h1>{ig("h1")}</h1><p>{ig("intro")}</p></div>\n<div class="sec-list">{items}</div>\n'
     f'<h2 class="ty-sub">{ig("api_h")}</h2>{api}\n'
     f'<h2 class="ty-sub">{ig("missing_h")}</h2><p style="max-width:760px;font-size:16px;line-height:1.7">{ig("missing_p")}</p>\n'
     f'<div class="pg-cta"><a href="mailto:contact@soorder.ch" class="btn-black">{ig("mail")}</a><a href="/fiduciaires" class="btn-line">{w("foot_fidu") if "foot_fidu" in U3["fr"] else "Fiduciaires"}</a><a href="/demo" class="btn-line">{v("demo_btn")}</a></div>')
gen.append('|'.join(INTEG[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# Calculateur : ajout du côté restaurant (la page est régénérée)
cr = lambda k: tr(lambda l: CALC_R[l][k])
crf = lambda i, k, val, step='1': field(i, tr(lambda l: CALC_R[l][k][0]), tr(lambda l: CALC_R[l][k][1]), val, step)
RESTO = (f'<section class="calc-r"><h2 class="ty-sub">{cr("h")}</h2><p style="margin:0 0 18px;font-size:16px;color:#3d4440">{cr("p")}</p><div class="calc">'
  f'<form id="calc-r">{crf("cr-sup", "sup", 5)}{crf("cr-per", "per", 3, "0.5")}{crf("cr-min", "min", 6, "0.5")}{crf("cr-inv", "inv", 3, "0.5")}{crf("cr-rate", "rate", 35)}</form>'
  f'<div class="calc-out" aria-live="polite"><h2>{cr("out")}</h2><div class="calc-big"><span id="rr-hours">0</span> h</div><p style="margin:6px 0 18px;color:#b9c2bd">{cr("less")}</p>'
  f'<div class="calc-row"><span>{cr("r1")}</span><b><span id="rr-orders">0</span> h</b></div><div class="calc-row"><span>{cr("r2")}</span><b><span id="rr-inv">0</span> h</b></div>'
  f'<div class="calc-row"><span>{cr("r3")}</span><b>CHF <span id="rr-value">0</span></b></div><p class="calc-note">{cr("note")}</p></div></div></section>\n')
assert calc.endswith(CTA)
page('/calculateur', 'Calculateur de temps gagné pour fournisseurs | SoOrder', 'Estimez les heures et l’argent que votre entreprise de distribution gagne chaque mois avec la commande en ligne de SoOrder, à partir de vos propres chiffres.', calc[:-len(CTA)] + RESTO + CTA, '\n<script src="/assets/calculateur.js" defer></script>')


# --- Calendrier de saison, calendrier des fêtes, guide Excel (pages_content5.py) ---
from pages_content5 import VEG, FRUIT, MONTHS, SEASON, EVENTS, EVENTS_UI, GUIDE
from datetime import date as _date, timedelta as _td
STYLE += """
.sz-wrap{overflow-x:auto;margin:10px 0 8px;border:1px solid #e7e9e8;border-radius:16px}
.sz{border-collapse:collapse;width:100%;min-width:760px;font-size:14px}
.sz th,.sz td{padding:8px 6px;border-bottom:1px solid #eef0ef;text-align:center}
.sz th:first-child,.sz td:first-child{text-align:left;padding-left:14px;font-weight:700;white-space:nowrap;position:sticky;left:0;background:#fff}
.sz thead th{font-size:12.5px;color:#5f6661;font-weight:700}
.sz thead th.now{color:#000;text-decoration:underline}
.sz td.f span,.sz td.s span{display:block;height:14px;border-radius:7px}
.sz td.f span{background:#00d782}.sz td.s span{background:#bfeedb}
@media (min-width:700px) and (max-width:900px){.sz{min-width:0}.sz th,.sz td{padding:8px 2px}.sz th:first-child,.sz td:first-child{padding-left:12px;padding-right:8px}.sz th:last-child,.sz td:last-child{padding-right:10px}}
.sz-key{display:flex;flex-wrap:wrap;gap:18px;font-size:14px;color:#3d4440;margin:8px 0 0}
.sz-key i{display:inline-block;width:26px;height:12px;border-radius:6px;vertical-align:middle;margin-right:6px}
.sz-months{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;margin-top:14px}
.sz-m{padding:18px 20px;border:1px solid #e7e9e8;border-radius:16px;scroll-margin-top:100px}
.sz-m.now{border-color:#000}
.sz-m h3{margin:0 0 8px;font-size:18px;font-weight:800}
.sz-m p{margin:0 0 6px;font-size:14.5px;line-height:1.6;color:#3d4440}
.ev{max-width:860px;display:grid;gap:0}
.ev div{padding:20px 0;border-top:1px solid #e7e9e8;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:8px 28px}
.ev h2{margin:0;font-size:20px;font-weight:800}
.ev .when{margin:6px 0 0;font-size:14px;color:#5f6661}
.ev .when b{color:#0a6b43}
.ev p.what{margin:0;font-size:16px;line-height:1.7;color:#3d4440}
@media (max-width:860px){.ev div{grid-template-columns:minmax(0,1fr)}}
.gd-min{font-size:13px;font-weight:700;color:#0a6b43;margin-left:6px}
"""
ABBR = {'fr': ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'], 'de': ['Jan.', 'Feb.', 'März', 'Apr.', 'Mai', 'Juni', 'Juli', 'Aug.', 'Sept.', 'Okt.', 'Nov.', 'Dez.'],
        'it': ['gen.', 'feb.', 'mar.', 'apr.', 'mag.', 'giu.', 'lug.', 'ago.', 'set.', 'ott.', 'nov.', 'dic.'], 'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']}
sz = lambda k: tr(lambda l: SEASON[l][k])
LI = {'fr': 0, 'de': 1, 'it': 2, 'en': 3}
def sz_table(rows, head):
  th = ''.join(f'<th scope="col" data-m="{m + 1}">{tr(lambda l, m=m: ABBR[l][m])}</th>' for m in range(12))
  body = ''
  for names, fresh, stock in rows:
    cells = ''.join(f'<td class="{"f" if m in fresh else "s" if m in stock else ""}">' + ('<span></span>' if m in fresh or m in stock else '') + '</td>' for m in range(1, 13))
    body += f'<tr><td>{tr(lambda l, names=names: names[LI[l]])}</td>{cells}</tr>'
  return f'<h2 class="ty-sub">{sz(head)}</h2><div class="sz-wrap"><table class="sz"><thead><tr><th scope="col">{sz("product")}</th>{th}</tr></thead><tbody>{body}</tbody></table></div>'
key = f'<p class="sz-key"><span><i style="background:#00d782"></i>{sz("fresh")}</span><span><i style="background:#bfeedb"></i>{sz("stock")}</span></p>'
months = ''
for m in range(1, 13):
  fr_ = lambda l, m=m: ', '.join(n[LI[l]] for n, f, s in VEG + FRUIT if m in f)
  st_ = lambda l, m=m: ', '.join(n[LI[l]] for n, f, s in VEG + FRUIT if m in s)
  months += (f'<div class="sz-m" id="mois-{m}" data-m="{m}"><h3>{tr(lambda l, m=m: SEASON[l]["in"] + " " + MONTHS[l][m - 1])}</h3>'
             f'<p><b>{tr(lambda l: SEASON[l]["fresh_l"] + (" :" if l == "fr" else ":"))}</b> {tr(fr_)}</p>' + (f'<p><b>{tr(lambda l: SEASON[l]["stock_l"] + (" :" if l == "fr" else ":"))}</b> {tr(st_)}</p>' if any(m in s for _, _, s in VEG + FRUIT) else '') + '</div>')
page('/calendrier-saison', sz('title') + ' | SoOrder', sz('desc'),
     f'<div class="pg-head"><h1>{sz("h1")}</h1><p>{sz("intro")}</p></div>\n{key}\n{sz_table(VEG, "veg")}\n{sz_table(FRUIT, "fruit")}\n'
     f'<p style="max-width:760px;font-size:14px;line-height:1.6;color:#5f6661;margin:10px 0 0">{sz("note")}</p>\n'
     f'<h2 class="ty-sub">{sz("by_month")}</h2><div class="sz-months">{months}</div>\n'
     f'<p style="max-width:760px;font-size:16px;line-height:1.7;margin:30px 0 0">{sz("sup")} <a href="/metiers/primeur" style="text-decoration:underline">{tr(lambda l: TRADES[1][2][l][0])}</a></p>\n' + CTA2(),
     '\n<script src="/assets/saison.js" defer></script>')
gen.append('|'.join(SEASON[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# Calendrier des fêtes : prochaines dates calculées à la construction
def _easter(y):
  a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
  i = c // 4; k = c % 4; l2 = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l2) // 451; mo = (h + l2 - 7 * m + 114) // 31; dy = (h + l2 - 7 * m + 114) % 31 + 1
  return _date(y, mo, dy)
def _nth_sunday(y, mo, n):
  d = _date(y, mo, 1); d += _td(days=(6 - d.weekday()) % 7); return d + _td(weeks=n - 1)
def _ev_date(k, y):
  return {'jan1': _date(y, 1, 1), 'feb14': _date(y, 2, 14), 'carnaval': _easter(y) - _td(days=41), 'easter': _easter(y), 'mothers': _nth_sunday(y, 5, 2),
          'ascension': _easter(y) + _td(days=39), 'aug1': _date(y, 8, 1), 'jeune_ge': _nth_sunday(y, 9, 1) + _td(days=4), 'jeune': _nth_sunday(y, 9, 3),
          'dec6': _date(y, 12, 6), 'dec25': _date(y, 12, 25)}.get(k)
TODAY_D = _date.today()
DAYS = {'fr': ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'], 'de': ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'],
        'it': ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'], 'en': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']}
def _fmt(d, l):
  if l == 'en': return f'{DAYS[l][d.weekday()]} {d.day} {MONTHS[l][d.month - 1]} {d.year}'
  if l == 'de': return f'{DAYS[l][d.weekday()]}, {d.day}. {MONTHS[l][d.month - 1]} {d.year}'
  return f'{DAYS[l][d.weekday()]} {d.day}{"er" if l == "fr" and d.day == 1 else ""} {MONTHS[l][d.month - 1]} {d.year}'
CARN = {'fr': ' (Bâle)', 'de': ' (Basel)', 'it': ' (Basilea)', 'en': ' (Basel)'}
ev = lambda k: tr(lambda l: EVENTS_UI[l][k])
evs = ''
for k, c in EVENTS:
  nd = None
  if _ev_date(k, TODAY_D.year):
    nd = _ev_date(k, TODAY_D.year)
    if nd < TODAY_D: nd = _ev_date(k, TODAY_D.year + 1)
  nxt = f'<br>{tr(lambda l: EVENTS_UI[l]["next"] + (" :" if l == "fr" else ":"))} <b>{tr(lambda l, nd=nd, k=k: _fmt(nd, l) + (CARN[l] if k == "carnaval" else ""))}</b>' if nd else ''
  evs += (f'<div><section><h2>{tr(lambda l, c=c: c[l][0])}</h2><p class="when">{tr(lambda l, c=c: c[l][1])}{nxt}</p></section>'
          f'<p class="what">{tr(lambda l, c=c: c[l][2])}</p></div>')
page('/calendrier-restauration', ev('title') + ' | SoOrder', ev('desc'),
     f'<div class="pg-head"><h1>{ev("h1")}</h1><p>{ev("intro")}</p></div>\n<div class="ev">{evs}</div>\n'
     f'<p style="max-width:760px;font-size:14px;line-height:1.6;color:#5f6661;margin:16px 0 0">{ev("note")}</p>\n'
     f'<p style="max-width:760px;font-size:16px;line-height:1.7;margin:24px 0 0">{ev("sup")}</p>\n<div class="ty-links" style="margin-top:20px"><a href="/calendrier-saison">{sz("foot")}</a></div>\n' + CTA2())
gen.append('|'.join(EVENTS_UI[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# Guide : passer d'Excel à SoOrder
gd = lambda k: tr(lambda l: GUIDE[l][k])
steps = ''.join(f'<li><h3>{tr(lambda l, i=i: GUIDE[l]["steps"][i][0])}<span class="gd-min">{GUIDE["fr"]["steps"][i][1]} {gd("min")}</span></h3><p>{tr(lambda l, i=i: GUIDE[l]["steps"][i][2])}</p></li>' for i in range(len(GUIDE['fr']['steps'])))
tips = ''.join(f'<details><summary>{tr(lambda l, i=i: GUIDE[l]["tips"][i][0])}</summary><p>{tr(lambda l, i=i: GUIDE[l]["tips"][i][1])}</p></details>' for i in range(len(GUIDE['fr']['tips'])))
page('/guide-excel', gd('title') + ' | SoOrder', gd('desc'),
     f'<div class="pg-head"><h1>{gd("h1")}</h1><p>{gd("intro")}</p></div>\n'
     f'<div class="pg-cta" style="margin-top:0;padding-top:0;border-top:0"><a class="btn-black" href="/modeles/liste-de-prix-fr.xlsx" download>{gd("dl")}</a><a class="btn-line" href="/apercu-catalogue">{gd("preview")}</a></div>\n'
     f'<h2 class="ty-sub">{gd("steps_h")}</h2><ol class="hiw-steps" style="margin-top:16px;max-width:760px">{steps}</ol>\n'
     f'<h2 class="ty-sub">{gd("tips_h")}</h2><div class="qa">{tips}</div>\n'
     f'<div class="ty-links" style="margin-top:26px"><a href="/integrations">{ig("title")}</a><a href="/modeles-gratuits">{u2("tpl_title")}</a><a href="/outils-fournisseurs">Outils fournisseurs</a></div>\n' + SUPCTA())
gen.append('|'.join(GUIDE[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# --- Institutions, livreurs, page de remerciement, application (pages_content6.py) ---
from pages_content6 import INSTIT, INST_UI, DRIVERS, THANKS, APP
STYLE += """
.mc-kind[hidden]{display:none!important}
.app-dl{display:flex;flex-wrap:wrap;gap:12px;margin:14px 0 0}
.app-cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px;margin-top:8px}
.app-cols h2{margin:0 0 10px;font-size:19px;font-weight:800}
.app-cols ul{margin:0;padding-left:18px;font-size:16px;line-height:1.7;color:#3d4440}
@media (max-width:860px){.app-cols{grid-template-columns:minmax(0,1fr)}}
"""
iu = lambda k: tr(lambda l: INST_UI[l][k])
os.makedirs(os.path.join(ROOT, 'institutions'), exist_ok=True)
icards = ''
for slug, c in INSTIT:
  title = tr(lambda l, c=c: c[l][0]); intro = tr(lambda l, c=c: c[l][1])
  needs = ''.join(f'<li>{tr(lambda l, c=c, i=i: c[l][2][i])}</li>' for i in range(len(c['fr'][2])))
  feats = ''.join(f'<div><h3 style="margin:0 0 8px;font-size:20px;font-weight:800">{tr(lambda l, c=c, i=i: c[l][3][i][0])}</h3><p>{tr(lambda l, c=c, i=i: c[l][3][i][1])}</p></div>' for i in range(len(c['fr'][3])))
  others = ''.join(f'<a href="/institutions/{s2}">{tr(lambda l, c2=c2: c2[l][0])}</a>' for s2, c2 in INSTIT if s2 != slug)
  page(f'/institutions/{slug}', title + ' | SoOrder', intro,
       f'<div class="pg-head"><h1>{title}</h1><p>{intro}</p></div>\n<h2 class="tr-h">{iu("needs")}</h2><ul class="tr-pains">{needs}</ul>\n'
       f'<h2 class="tr-h">{iu("feats")}</h2><div class="sec-list">{feats}</div>\n'
       f'<h2 class="ty-sub">{iu("others")}</h2><div class="ty-links">{others}<a href="/institutions">{iu("h1")}</a><a href="/chaines-et-cuisines-centrales">{iu("chains")}</a></div>\n' + CTA2())
  icards += f'<a class="ty-card" href="/institutions/{slug}"><h2>{title}</h2><p>{intro}</p></a>'
page('/institutions', iu('title') + ' | SoOrder', iu('desc'),
     f'<div class="pg-head"><h1>{iu("h1")}</h1><p>{iu("intro")}</p></div>\n<div class="ty-grid">{icards}</div>\n'
     f'<div class="ty-links" style="margin-top:26px"><a href="/chaines-et-cuisines-centrales">{iu("chains")}</a><a href="/types-de-restaurant">{u("types_h1") if "types_h1" in UI["fr"] else "Types de restaurant"}</a></div>\n' + CTA2())
gen.append('|'.join(INST_UI[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

dv = lambda k: tr(lambda l: DRIVERS[l][k])
ditems = ''.join(f'<div><h2>{tr(lambda l, i=i: DRIVERS[l]["items"][i][0])}</h2><p>{tr(lambda l, i=i: DRIVERS[l]["items"][i][1])}</p></div>' for i in range(len(DRIVERS['fr']['items'])))
page('/livreurs', dv('title') + ' | SoOrder', dv('desc'),
     f'<div class="pg-head"><h1>{dv("h1")}</h1><p>{dv("intro")}</p></div>\n<div class="sec-list">{ditems}</div>\n'
     f'<h2 class="ty-sub">{dv("privacy_h")}</h2><p style="max-width:760px;font-size:16px;line-height:1.7">{dv("privacy")} <a href="/securite" style="text-decoration:underline">{u("sec_h1")}</a></p>\n'
     f'<h2 class="ty-sub">{dv("start")}</h2><p style="max-width:760px;font-size:16px;line-height:1.7">{dv("start_p")}</p>\n' + SUPCTA())
gen.append('|'.join(DRIVERS[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# Merci : une section par formulaire, montrée selon ?d=… (contact par défaut)
th = lambda k: tr(lambda l: THANKS[l][k])
kinds = ''
for k in ('contact', 'fournisseur', 'invitation', 'parrainage'):
  steps = THANKS['fr']['kinds'][k][1]
  ol = ('<h2 class="ty-sub">' + th('next') + '</h2><ol class="hiw-steps" style="margin-top:16px;max-width:760px">' + ''.join(f'<li><p>{tr(lambda l, k=k, i=i: THANKS[l]["kinds"][k][1][i])}</p></li>' for i in range(len(steps))) + '</ol>') if steps else ''
  links = ''.join(f'<a href="{p}">{tr(lambda l, k=k, i=i: THANKS[l]["links"][k][i][0])}</a>' for i, (_, p) in enumerate(THANKS['fr']['links'][k]))
  kinds += (f'<section class="mc-kind" data-kind="{k}"{"" if k == "contact" else " hidden"}><p style="max-width:760px;font-size:19px;line-height:1.6;margin:0 0 10px">{tr(lambda l, k=k: THANKS[l]["kinds"][k][0])}</p>{ol}'
            f'<h2 class="ty-sub">{th("wait")}</h2><div class="ty-links">{links}</div></section>')
page('/merci', th('title') + ' | SoOrder', th('desc'),
     f'<div class="pg-head"><h1>{th("h1")}</h1></div>\n{kinds}\n<div class="pg-cta"><a href="/" class="btn-line">{th("home")}</a></div>', '\n<script src="/assets/merci.js" defer></script>')
_mf = os.path.join(ROOT, 'merci.html'); _ms = open(_mf, encoding='utf-8').read()
open(_mf, 'w', encoding='utf-8').write(re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex">', _ms, count=1))

# Application mobile : liens des stores dans scripts/data/app_links.json (vides tant que l'app n'est pas publiée)
ap = lambda k: tr(lambda l: APP[l][k])
_al = os.path.join(ROOT, 'scripts', 'data', 'app_links.json')
LINKS = json.load(open(_al)) if os.path.exists(_al) else {'ios': '', 'android': ''}
dl = ''
if LINKS.get('ios'): dl += f'<a class="btn-black" href="{html.escape(LINKS["ios"])}" rel="noopener">{ap("ios")}</a>'
if LINKS.get('android'): dl += f'<a class="btn-black" href="{html.escape(LINKS["android"])}" rel="noopener">{ap("android")}</a>'
_note = f'<p style="max-width:760px;font-size:16px;line-height:1.7;margin:8px 0 0">{ap("ios_soon")}</p>' if LINKS.get('android') and not LINKS.get('ios') else ''
dl = (f'<div class="app-dl">{dl}</div>' + _note) if dl else f'<p style="max-width:760px;font-size:16px;line-height:1.7;margin:8px 0 0">{ap("soon")}</p>'
col = lambda h, k: f'<div><h2>{ap(h)}</h2><ul>' + ''.join(f'<li>{tr(lambda l, i=i: APP[l][k][i])}</li>' for i in range(len(APP["fr"][k]))) + '</ul></div>'
appld = {'@context': 'https://schema.org', '@type': 'MobileApplication', 'name': 'SoOrder', 'operatingSystem': 'iOS, Android', 'applicationCategory': 'BusinessApplication',
         'publisher': {'@type': 'Organization', 'name': 'Soclic Group Sàrl', 'url': 'https://soorder.ch/'}}
if LINKS.get('ios') or LINKS.get('android'): appld['downloadUrl'] = [x for x in (LINKS.get('ios'), LINKS.get('android')) if x]
page('/application', ap('title') + ' | SoOrder', ap('desc'),
     f'<div class="pg-head"><h1>{ap("h1")}</h1><p>{ap("intro")}</p></div>\n'
     f'<div class="app-cols">{col("resto_h", "resto")}{col("drv_h", "drv")}{col("sup_h", "sup")}</div>\n'
     f'<div class="hiw-shots" style="margin-top:30px"><figure><img src="/assets/ecrans/app-catalogue_fr.webp" alt="" loading="lazy" width="780" height="1560"></figure><figure><img src="/assets/ecrans/app-panier_fr.webp" alt="" loading="lazy" width="780" height="1560"></figure></div>\n'
     f'<h2 class="ty-sub">{ap("dl_h")}</h2>{dl}\n'
     f'<div class="pg-cta"><a href="https://pro.soorder.ch/#/inscription" class="btn-black">{ap("web")}</a><a href="/livreurs" class="btn-line">{ap("drivers")}</a></div>\n'
     f'<script type="application/ld+json">{json.dumps(appld, ensure_ascii=False)}</script>')
gen.append('|'.join(APP[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# --- Questions des restaurateurs ---
from pages_content6 import RESTO_QA_MORE, RQ_UI
rq = lambda k: tr(lambda l: RQ_UI[l][k])
_qa = lambda l: list(U[l]['resto_faq']) + list(RESTO_QA_MORE[l])
items = ''.join(f'<details><summary>{tr(lambda l, i=i: _qa(l)[i][0])}</summary><p>{tr(lambda l, i=i: _qa(l)[i][1])}</p></details>' for i in range(len(_qa('fr'))))
page('/questions-restaurateurs', rq('title') + ' | SoOrder', rq('desc'),
     f'<div class="pg-head"><h1>{rq("h1")}</h1><p>{rq("intro")}</p></div>\n<div class="qa">{items}</div>\n'
     f'<div class="ty-links" style="margin-top:26px"><a href="/questions-fournisseurs">{rq("sup")}</a><a href="/reponses">{tr(lambda l: ANS_UI[l]["title"])}</a></div>\n' + CTA2())
gen.append('|'.join(RQ_UI[l]['foot'] for l in ('fr', 'de', 'it', 'en')))
# --- Avant et après, lettre mensuelle (pages_content7.py) ---
from pages_content7 import AA, NL, NL_PAGE, NL_CSS, nl_box
STYLE += """
.gl-term .gl-def{font-size:19px;line-height:1.65;max-width:760px}
.gl-item dt a{color:inherit;text-decoration:none}.gl-item dt a:hover{text-decoration:underline}
.aa-steps{list-style:none;margin:10px 0 0;padding:0;counter-reset:aa}
.aa-step{counter-increment:aa;padding:28px 0;border-top:1px solid #e7e9e8}
.aa-step h2{margin:0 0 14px;font-size:21px;font-weight:800}
.aa-step h2::before{content:counter(aa) ". ";color:#0a6b43}
.aa-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;align-items:stretch}
.aa-old,.aa-new{border-radius:16px;padding:16px 20px}
.aa-old{background:#f5f6f5}.aa-new{background:#f3fbf7}
.aa-cap{margin:0 0 8px;font-size:14px;font-weight:700;color:#5f6661}.aa-new .aa-cap{color:#0a6b43}
.aa-old dl{margin:0}.aa-old dt{font-size:14px;font-weight:700;margin:10px 0 0}.aa-old dt:first-child{margin-top:0}
.aa-old dd{margin:2px 0 0;font-size:15px;line-height:1.55;color:#3d4440}
.aa-new p.aa-txt{margin:0;font-size:16px;line-height:1.65}
@media (max-width:860px){.aa-grid{grid-template-columns:minmax(0,1fr)}}
""" + NL_CSS + '\n'
aa = lambda k: tr(lambda l: AA[l][k])
ch = [tr(lambda l, i=i: AA[l]['ch'][i]) for i in range(3)]
steps = ''
for i in range(len(AA['fr']['steps'])):
  st = lambda j, i=i: tr(lambda l: AA[l]['steps'][i][j])
  steps += (f'<li class="aa-step"><h2>{st(0)}</h2><div class="aa-grid">'
            f'<div class="aa-old"><p class="aa-cap">{aa("old")}</p><dl><dt>{ch[0]}</dt><dd>{st(1)}</dd><dt>{ch[1]}</dt><dd>{st(2)}</dd><dt>{ch[2]}</dt><dd>{st(3)}</dd></dl></div>'
            f'<div class="aa-new"><p class="aa-cap">{aa("new")}</p><p class="aa-txt">{st(4)}</p></div></div></li>')
page('/avant-apres', aa('title') + ' | SoOrder', aa('desc'),
     f'<div class="pg-head"><h1>{aa("h1")}</h1><p>{aa("intro")}</p></div>\n<ol class="aa-steps">{steps}</ol>\n'
     f'<div class="vs-good"><h2>{aa("good_h")}</h2><p>{aa("good")}</p></div>\n'
     f'<h2 class="ty-sub">{aa("more")}</h2><div class="ty-links"><a href="/comparatif">{aa("l_cmp")}</a><a href="/calculateur">{aa("l_calc")}</a><a href="/restaurateurs">{aa("l_resto")}</a><a href="/fournisseurs">{aa("l_sup")}</a><a href="/glossaire">{u("gl_h1")}</a></div>\n' + CTA2())
gen.append('|'.join(AA[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# Lettre mensuelle : page de présentation, et réponse aux liens reçus par e-mail (?c=jeton pour confirmer, ?d=jeton pour se désinscrire)
np_ = lambda k: tr(lambda l: NL_PAGE[l][k])
for k in ('h', 'p', 'email', 'lang', 'btn', 'ok', 'invalide', 'erreur', 'small', 'priv'):
  gen.append('|'.join(NL[l][k] for l in ('fr', 'de', 'it', 'en')))
box = nl_box('fr', 'lettre', '/confidentialite', 'nlp')
ins = ''.join(f'<li>{tr(lambda l, i=i: NL_PAGE[l]["in"][i])}</li>' for i in range(len(NL_PAGE['fr']['in'])))
status = ''.join(f'<p data-k="{k}" hidden>{np_(k2)}</p>' for k, k2 in (('attente', 'wait'), ('confirme', 'confirme'), ('desinscrit', 'desinscrit'), ('inconnu', 'inconnu'), ('erreur', 'err')))
page('/lettre', np_('title') + ' | SoOrder', np_('desc'),
     f'<div class="pg-head"><h1>{np_("h1")}</h1><p>{np_("intro")}</p></div>\n<div class="nl-status" role="status" hidden>{status}</div>\n'
     f'<h2 class="ty-sub" style="margin-top:0">{np_("in_h")}</h2><ul class="tr-pains" style="margin-bottom:34px">{ins}</ul>\n{box}\n',
     '\n<script src="/assets/lettre.js" defer></script>')
gen.append('|'.join(NL_PAGE[l]['foot'] for l in ('fr', 'de', 'it', 'en')))

# --- Centre d'aide : index avec recherche, et une page pas à pas par fonction (captures dans assets/aide, une par langue) ---
from pages_content7 import AIDE, AIDE_UI
STYLE += """
.aide-where{display:inline-block;margin:0 0 6px;padding:7px 14px;border-radius:999px;background:#f3f5f4;font-size:14px;font-weight:600}
.aide-figs{display:grid;gap:22px;margin:34px 0 0}.aide-figs.aide-pro{grid-template-columns:minmax(0,1fr);max-width:900px}.aide-figs.aide-app{grid-template-columns:repeat(auto-fill,minmax(200px,290px))}
.aide-figs figure{margin:0}.aide-figs img{display:block;width:100%;height:auto;border:1px solid #e7e9e8;border-radius:14px}
.aide-figs figcaption{font-size:14px;color:#5f6661;margin-top:8px;line-height:1.5}.aide-note{font-size:13px;color:#5f6661;margin:12px 0 0}
.aide-search{max-width:560px;margin:0 0 10px}.aide-search label{display:block;font-size:15px;font-weight:600;margin:0 0 6px}
.aide-search input{box-sizing:border-box;width:100%;height:50px;border:1.5px solid #b9c2bd;border-radius:12px;padding:0 14px;font:inherit;font-size:17px}
.aide-group[hidden],.ty-card[hidden],.ca-none[hidden]{display:none}.ca-none{font-size:16px;margin:18px 0 0}
"""
au = lambda k: tr(lambda l: AIDE_UI[l][k])
os.makedirs(os.path.join(ROOT, 'aide'), exist_ok=True)
cards = {'sup': '', 'resto': ''}
for slug, side, shots, c in AIDE:
  T = lambda j, c=c: tr(lambda l: c[l][j])
  title, intro = T(0), T(1)
  steps = ''.join(f'<li><p>{tr(lambda l, c=c, i=i: c[l][2][i])}</p></li>' for i in range(len(c['fr'][2])))
  figs = ''.join(f'<figure><img src="/assets/aide/{sh}_fr.webp" alt="{tr(lambda l, c=c, i=i: c[l][3][i])}" loading="lazy"><figcaption>{tr(lambda l, c=c, i=i: c[l][3][i])}</figcaption></figure>' for i, sh in enumerate(shots))
  others = ''.join(f'<a href="/aide/{s2}">{tr(lambda l, c2=c2: c2[l][0])}</a>' for s2, sd2, _, c2 in AIDE if s2 != slug and (s2 in ('demarrer-fournisseur', 'recevoir-commandes', 'passer-commande', 'commander-ordinateur') if side == 'tous' else sd2 in (side, 'tous')))
  page(f'/aide/{slug}', title + ' | ' + au('h1') + ' | SoOrder', intro,
       f'<div class="pg-head"><h1>{title}</h1><p>{intro}</p></div>\n<p class="aide-where">{au("where_web" if side == "tous" or side == "resto" and shots[0].startswith("pro_") else "where_" + side)}</p>\n'
       f'<h2 class="ty-sub" style="margin-top:22px">{au("steps")}</h2><ol class="hiw-steps aide-steps" style="margin-top:16px;max-width:760px">{steps}</ol>\n'
       f'<div class="aide-figs {"aide-app" if shots[0].startswith(("app_", "pro_qr")) else "aide-pro"}">{figs}</div><p class="aide-note">{au("note")}</p>\n'
       f'<h2 class="ty-sub">{au("others")}</h2><div class="ty-links">{others}<a href="/aide">{au("all")}</a></div>\n' + (SUPCTA() if side == 'sup' else CTA2()))
  kw = ''.join(f'<span>{tr(lambda l, c=c, i=i: c[l][2][i])}</span>' for i in range(len(c['fr'][2])))
  for g in (('sup', 'resto') if side == 'tous' else (side,)): cards[g] += f'<a class="ty-card aide-card" href="/aide/{slug}"><h3 style="margin:0 0 8px;font-size:21px;font-weight:800">{title}</h3><p>{intro}</p><span hidden>{kw}</span></a>'
page('/aide', au('title') + ' | SoOrder', au('desc'),
     f'<div class="pg-head"><h1>{au("h1")}</h1><p>{au("intro")}</p></div>\n'
     f'<div class="aide-search" role="search"><label for="guide-q">{au("search")}</label><input id="guide-q" type="search" placeholder="{au("ph")}" autocomplete="off"></div>\n'
     f'<section class="aide-group"><h2 class="ty-sub">{au("sup")}</h2><div class="ty-grid">{cards["sup"]}</div></section>\n'
     f'<section class="aide-group"><h2 class="ty-sub">{au("resto")}</h2><div class="ty-grid">{cards["resto"]}</div></section>\n'
     f'<p class="ca-none" aria-live="polite" hidden>{au("none")}</p>\n'
     f'<div class="ty-links" style="margin-top:30px"><a href="/questions-restaurateurs">{tr(lambda l: RQ_UI[l]["h1"])}</a><a href="/questions-fournisseurs">{au("q")}</a><a href="/glossaire">{u("gl_h1")}</a></div>\n' + CTA2(),
     '\n<script src="/assets/centre-aide.js" defer></script>')
gen.append('|'.join(AIDE_UI[l]['foot'] for l in ('fr', 'de', 'it', 'en')))
# Bouton « Une question ? » : lien vers le centre d'aide en tête des liens
for l in ('fr', 'de', 'it', 'en'):
  _af = os.path.join(ROOT, 'assets', f'aide-{l}.json'); _ad = json.load(open(_af, encoding='utf-8'))
  _ad['links'] = [[AIDE_UI[l]['foot'], LP(l, '/aide')]] + [x for x in _ad['links'] if not x[1].endswith('/aide')]
  json.dump(_ad, open(_af, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# --- Supprimer mon compte : lien demandé par Google Play (suppression du compte et des données), procédure réelle de l'application ---
from pages_content8 import ACCOUNT_DEL, ACCOUNT_DEL_PTES
ad = lambda k: tr(lambda l: ACCOUNT_DEL[l][k])
adl = lambda k: [tr(lambda l, i=i: ACCOUNT_DEL[l][k][i]) for i in range(len(ACCOUNT_DEL['fr'][k]))]
_li = 'margin:0 0 6px;font-size:16px;line-height:1.7;color:#3d4440'
_lst = lambda k: ''.join(f'<li style="{_li}">{t}</li>' for t in adl(k))
_ul = 'margin:0;padding-left:22px'
page('/suppression-compte', ad('title') + ' | SoOrder', ad('desc'),
     f'<div class="pg-head"><h1>{ad("h1")}</h1><p>{ad("intro")}</p></div>\n<div class="sec-list">'
     f'<div><h2>{ad("app_h")}</h2><ol style="{_ul}">{_lst("app_steps")}</ol><p style="margin-top:10px">{ad("app_note")}</p></div>'
     f'<div><h2>{ad("mail_h")}</h2><p>{ad("mail_p")}</p><p style="margin-top:14px"><a href="mailto:contact@soorder.ch?subject=Suppression%20de%20compte" class="btn-line">{ad("mail_btn")}</a></p></div>'
     f'<div><h2>{ad("gone_h")}</h2><ul style="{_ul}">{_lst("gone")}</ul></div>'
     f'<div><h2>{ad("kept_h")}</h2><ul style="{_ul}">{_lst("kept")}</ul></div>'
     f'<div><h2>{ad("part_h")}</h2><p>{ad("part_p")}</p></div>'
     f'<div><h2>{ad("contact_h")}</h2><p>{ad("contact_p")}</p><p style="margin-top:10px"><a href="/confidentialite" style="text-decoration:underline">{ad("policy")}</a></p></div>'
     '</div>\n')
# Portugais et espagnol : les lignes de cette page sont ajoutées à i18n_ptes.txt si elles manquent
_pf = os.path.join(ROOT, 'scripts', 'i18n_ptes.txt'); _pt = open(_pf, encoding='utf-8').read()
_have = {x.split('|')[0] for x in _pt.split('\n')}
_add = ['|'.join(x) for x in ACCOUNT_DEL_PTES if x[0] not in _have]
if _add: open(_pf, 'w', encoding='utf-8').write(_pt.rstrip('\n') + '\n' + '\n'.join(_add) + '\n')

# --- Marques : l'espace marque en libre-service, campagnes, rapport, crédits, recharge automatique (pages_content9.py, v318) ---
from pages_content9 import MARQUES, MARQUES_PTES
mq = lambda k: tr(lambda l: MARQUES[l][k])
mf = ''.join(f'<div><h2>{tr(lambda l, i=i: MARQUES[l]["feats"][i][0])}</h2><p>{tr(lambda l, i=i: MARQUES[l]["feats"][i][1])}</p></div>' for i in range(len(MARQUES['fr']['feats'])))
ms = ''.join(f'<li><p>{tr(lambda l, i=i: MARQUES[l]["steps"][i])}</p></li>' for i in range(len(MARQUES['fr']['steps'])))
mqa = ''.join(f'<details><summary>{tr(lambda l, i=i: MARQUES[l]["faq"][i][0])}</summary><p>{tr(lambda l, i=i: MARQUES[l]["faq"][i][1])}</p></details>' for i in range(len(MARQUES['fr']['faq'])))
page('/marques', mq('title') + ' | SoOrder', mq('desc'),
     f'<div class="pg-head"><h1>{mq("h1")}</h1><p>{mq("intro")}</p></div>\n<div class="sec-list">{mf}</div>\n'
     f'<h2 class="ty-sub">{mq("steps_h")}</h2><ol class="hiw-steps" style="margin-top:16px">{ms}</ol>\n'
     f'<h2 class="ty-sub">{mq("faq_h")}</h2><div class="qa" style="margin-top:16px">{mqa}</div>\n'
     f'<div class="pg-cta"><p>{mq("cta")}</p><a href="https://pro.soorder.ch/#/inscription?type=marque" class="btn-black">{mq("btn")}</a><a href="mailto:contact@soorder.ch?subject=Espace%20marque" class="btn-line">{mq("mail")}</a></div>')
_pt = open(_pf, encoding='utf-8').read()
_have = {x.split('|')[0] for x in _pt.split('\n')}
_add = ['|'.join(x) for x in MARQUES_PTES if x[0] not in _have]
if _add: open(_pf, 'w', encoding='utf-8').write(_pt.rstrip('\n') + '\n' + '\n'.join(_add) + '\n')

seen = set(); out = []
for g in gen:
  k = g.split('|')[0]
  if k not in seen: seen.add(k); out.append(g)
open(os.path.join(ROOT, 'scripts', 'i18n_gen.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok', len(out), 'traductions')
