import re,sys,hashlib,base64,glob,os
fix='--fix' in sys.argv; bad=0
for f in glob.glob('**/*.html',recursive=True):
    if f.startswith('node_modules'): continue
    h=open(f,encoding='utf-8').read()
    m=re.search(r'(Content-Security-Policy" content="[^"]*?script-src )([^;"]*)',h)
    if not m: continue
    need=[ "'sha256-"+base64.b64encode(hashlib.sha256(s.group(1).encode()).digest()).decode()+"'"
           for s in re.finditer(r'<script(?![^>]*\b(?:src=|type="application/ld\+json"))[^>]*>(.*?)</script>',h,re.S)]
    have=m.group(2).split()
    miss=[x for x in need if x not in have]
    if miss:
        bad+=1; print(f,len(miss))
        if fix:
            keep=[x for x in have if not x.startswith("'sha256-")]
            new=' '.join(keep+need)
            h=h[:m.start(2)]+new+h[m.end(2):]
            open(f,'w',encoding='utf-8').write(h)
print('pages a corriger',bad)
