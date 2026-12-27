# uso: python hojas.py salida  -> t-hojas.webp: 4 ramitas con hojas (2x2) con transparencia; el color solo multiplica la luz de la copa (promedio cerca de blanco)
import sys,math,random,numpy as np
from scipy.ndimage import uniform_filter
from PIL import Image,ImageDraw,ImageFilter
q=random.Random(5);N=512;K=3;S=N*K;G=Image.new('RGBA',(S*2,S*2),(150,165,120,0))
def hoja(d,x,y,a,L,w,b):
    P=[];c,s=math.cos(a),math.sin(a);R=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    f=lambda t:math.sin(math.pi*t**.8)**.9*(1-.25*t)*w
    I=[i/12 for i in range(13)];A=[R(t*L,f(t)) for t in I];B=[R(t*L,-f(t)) for t in I];k=lambda m,g=1.0:(int(min(255,b*m*1.02)),int(min(255,b*m*1.06)),int(min(255,b*m*.80*g)),255)
    d.polygon(A+B[::-1],fill=k(.92));d.polygon(A+[R(t*L,0) for t in I[::-1]],fill=k(1.12));d.line([R(0,0),R(L*.95,0)],fill=k(1.28),width=max(2,int(w*.09)))
    for t in(.25,.42,.58,.74):
        for z in(-1,1):d.line([R(t*L,0),R(t*L+L*.12,z*f(t)*.8)],fill=k(1.12 if z<0 else 1.24),width=max(1,int(w*.05)))
for cel in range(4):
    im=Image.new('RGBA',(S,S),(150,165,120,0));d=ImageDraw.Draw(im);T=[]
    for r in range(6+cel%2):
        a=-math.pi/2+(r/(5+cel%2)-.5)*3.6+q.uniform(-.15,.15);L=S*q.uniform(.28,.42);x0,y0=S*.5,S*.62;x1,y1=x0+math.cos(a)*L,y0+math.sin(a)*L;d.line([(x0,y0),(x1,y1)],fill=(120,96,70,255),width=int(S*.010))
        for i in range(7):t=.25+i/6*.75;T.append((x0+(x1-x0)*t,y0+(y1-y0)*t,a+(1 if i%2 else -1)*q.uniform(.5,1.2)*(1 if i<6 else .1),S*q.uniform(.15,.21)))
    q.shuffle(T)
    for i,(x,y,a,L) in enumerate(T):hoja(d,x,y,a,L,L*q.uniform(.25,.32),128+88*(i/len(T))*q.uniform(.85,1.1))
    G.paste(im,((cel%2)*S,(cel//2)*S))
G=G.resize((N*2,N*2),Image.LANCZOS);A=np.asarray(G).astype(float).copy()
# el color se extiende fuera de la hoja para que el borde no quede oscuro
m=A[...,3:]/255;C=A[...,:3]*m;W=m.copy()
for r in(2,4,8,16,32):
    f=lambda z:uniform_filter(z,(2*r+1,2*r+1,1))
    c2,w2=f(C),f(W);v=W<.02;C=np.where(v,c2,C);W=np.where(v,w2,W)
A[...,:3]=C/np.maximum(W,1e-4);A[...,3]=np.maximum(A[...,3],2);im=Image.fromarray(np.clip(A,0,255).astype('uint8'),'RGBA').resize((512,512),Image.LANCZOS);im.save(sys.argv[1]+'/t-hojas.webp',quality=88,method=6,exact=True);im.convert('RGB').save('/tmp/h.png');a=np.asarray(im);print('cubre',(a[...,3]>128).mean(),'media',a[a[...,3]>128][:,:3].mean(0))
