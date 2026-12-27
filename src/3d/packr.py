# pone retratos nuevos de la tienda (icons.py) en img/i-*.webp y actualiza su recorte en ../minis.js : python packr.py carpeta
import sys,re,os,json,glob
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));O=os.path.join(D,'../../img');T=264;M=os.path.join(D,'../minis.js');s=open(M).read();m=re.search(r'const ICN=(\{.*?\})(;|\n)',s);J=json.loads(m.group(1));W={}
for f in sorted(glob.glob(sys.argv[1]+'/*.png')):
    k,n,b=re.match(r'([a-z]+)(\d)(b?)',os.path.basename(f)).groups();n=int(n);t,a=J[k][:2]
    if k not in W:W[k]=Image.open(f'{O}/i-{k}.webp').convert('RGBA')
    c=t+n-a if b else n;im=Image.open(f).convert('RGBA').resize((T,T),Image.LANCZOS)
    if (c+1)*T>W[k].width:print('sin lugar',f);continue
    W[k].paste((0,0,0,0),(c*T,0,c*T+T,T));W[k].paste(im,(c*T,0));q=im.getchannel('A').point(lambda v:255 if v>215 else 0).getbbox()
    if c<len(J[k][2]):J[k][2][c]=list(q)
for k,im in W.items():im.save(f'{O}/i-{k}.webp',quality=84,alpha_quality=80,method=6)
s=s[:m.start(1)]+json.dumps(J,separators=(',',':'))+s[m.end(1):];open(M,'w').write(s);print({k:im.width//T for k,im in W.items()})
