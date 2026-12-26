# uso: python logopack.py logo.png   -> iconos de la app, logo de la carga y pantallas de inicio de iPhone
import sys,os
import numpy as np
from PIL import Image,ImageFilter
L=Image.open(sys.argv[1]).convert('RGBA');L=L.crop(L.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox());O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
def fondo(w,h,c0,c1,c2,cy=.42,r=.75):
    y,x=np.mgrid[0:h,0:w];d=np.sqrt(((x-w/2)/w)**2+((y-h*cy)/max(w,h))**2)/r;d=d.clip(0,1)[...,None];a,b,c=(np.array([int(q[i:i+2],16) for i in(1,3,5)],float) for q in(c0,c1,c2));t=np.where(d<.5,a+(b-a)*d*2,b+(c-b)*(d*2-1));t+=np.random.default_rng(1).uniform(-.6,.6,(h,w,1));return Image.fromarray(t.clip(0,255).astype('uint8')).convert('RGBA')
def pon(bg,k,cy=.5,sh=.4):
    w,h=bg.size;W=round(w*k);l=L.resize((W,round(W*L.height/L.width)),Image.LANCZOS);p=((w-W)//2,round(h*cy-l.height/2));a=Image.new('L',bg.size,0);a.paste(l.getchannel('A'),(p[0],p[1]+round(W*.05)));a=a.filter(ImageFilter.GaussianBlur(W*.045)).point(lambda v:int(v*sh));bg.paste(Image.new('RGBA',bg.size,'#05123a'),(0,0),a);bg.alpha_composite(l,p);return bg
I=pon(fondo(1024,1024,'#4f8dff','#2458e0','#122f9c'),.8).convert('RGB')
for s in(180,192,512):I.resize((s,s),Image.LANCZOS).save(f'{O}/icon-{s}.png',optimize=True)
I.save('/tmp/claude-0/s/098993578531/scratchpad/pp/icon1024.png') if os.path.isdir('/tmp/claude-0/s/098993578531/scratchpad/pp') else 0
W=480;L.resize((W,round(W*L.height/L.width)),Image.LANCZOS).save(f'{O}/img/logo.webp',quality=90,alpha_quality=92,method=6);print(L.size,os.path.getsize(f'{O}/img/logo.webp')//1024,'KB')
# pantalla de inicio que iOS muestra antes de abrir la página: mismo fondo y logo en el mismo lugar que #carga
os.makedirs(O+'/inicio',exist_ok=True);T=[(402,874,3),(440,956,3),(420,912,3),(393,852,3),(430,932,3),(390,844,3),(428,926,3),(375,812,3),(414,896,3),(414,896,2),(375,667,2)];q=[np.array([int(c[i:i+2],16) for i in(1,3,5)],float) for c in('#16339a','#2a63ea','#16339a')];n=0
for w,h,d in T:
    y=np.linspace(0,1,h*d)[:,None];g=np.where(y<.4,q[0]+(q[1]-q[0])*y/.4,q[1]+(q[2]-q[1])*(y-.4)/.6);b=Image.fromarray(np.repeat(g[:,None].round().astype('uint8'),w*d,1)).convert('RGBA');b=pon(b,min(.6,280/w),.36).convert('RGB');f=f'{O}/inicio/{w}x{h}@{d}.png';b.save(f,optimize=True);n+=os.path.getsize(f)
print('inicio',n//1024,'KB')
