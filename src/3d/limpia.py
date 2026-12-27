# uso: python limpia.py entrada salida  -> repasa las texturas horneadas de c0: rellena lo que quedó negro por estar dentro de otra pieza y quita puntos de luz sueltos
import sys,numpy as np
from PIL import Image,ImageFilter
I,O=sys.argv[1:3];U=int(sys.argv[3]) if len(sys.argv)>3 else 16
def rellena(a,m,n):
    a=a.astype(np.float32)
    for _ in range(n):
        if not m.any():break
        v=(~m).astype(np.float32);s=np.zeros_like(a);c=np.zeros(m.shape,np.float32)
        for d,e in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):vv=np.roll(v,(d,e),(0,1));s+=np.roll(a,(d,e),(0,1))*vv[...,None];c+=vv
        k=m&(c>0);a[k]=s[k]/c[k][:,None];m=m&~k
    return a
for g in(sys.argv[4] if len(sys.argv)>4 else 'mb'):
    for f in('dia','noche'):
        im=Image.open(f'{I}/c0-{g}-{f}.webp').convert('RGB');a=np.asarray(im);m=a.max(-1)<U;x=m.copy()
        for d,e in((1,0),(-1,0),(0,1),(0,-1)):x|=np.roll(m,(d,e),(0,1))
        b=np.clip(rellena(a,x,40),0,255).astype(np.uint8);q=Image.fromarray(b);md=np.asarray(q.filter(ImageFilter.MedianFilter(5))).astype(int);L=lambda z:z.astype(int).max(-1);k=L(b)>L(md)*1.10+3
        if f=='noche' or g=='m':b=np.where(k[...,None],md,b).astype(np.uint8)
        print(g,f,im.size,'negros %.3f'%m.mean(),'puntos %.3f'%k.mean());Image.fromarray(b).save(f'{O}/c0-{g}-{f}.webp',quality=84,method=5)
