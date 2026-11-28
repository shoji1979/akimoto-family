import base64, io, sys, urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image, ImageOps
s=BeautifulSoup(Path('index-source.html').read_text(), 'html.parser')
cache={}; failed=[]; ok=set()
for img in s.find_all('img'):
    src=img.get('data-source',img.get('src',''))
    if not src.startswith('https://'): continue
    if src not in cache:
        cache[src]=None
        for u in (src,img.get('data-alternate')):
            if not u: continue
            try:
                req=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
                with urllib.request.urlopen(req,timeout=20) as r: b=r.read(15000001)
                if len(b)>15000000: raise ValueError('oversize')
                im=ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert('RGB')
                im.thumbnail((1500,1500)); buf=io.BytesIO(); im.save(buf,'JPEG',quality=86,optimize=True)
                cache[src]='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode(); break
            except Exception as e: print(u, type(e).__name__, str(e)[:160])
    if cache[src]:
        img['src']=cache[src]; img.attrs.pop('data-alternate',None); ok.add(src)
    else:
        failed.append(img.get('alt',src))
Path('output').mkdir(exist_ok=True)
Path('output/index.html').write_text(str(s),encoding='utf-8')
Path('output/image-report.txt').write_text(f'Embedded remote images: {len(ok)} / {len(cache)}\nFailed: {len(set(failed))}\n'+'\n'.join(sorted(set(failed))),encoding='utf-8')
print(Path('output/image-report.txt').read_text())
