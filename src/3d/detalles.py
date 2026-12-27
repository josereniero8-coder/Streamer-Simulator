# uso: python detalles.py salida  -> t-det.webp: detalle fino que se repite (rojo = veta de madera, verde = tela, azul = grano); su promedio es gris medio y solo multiplica
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
N=1024;g=np.random.default_rng(4);b=lambda a,s:gaussian_filter(a,s,mode='wrap')
nz=lambda s:(lambda x:(x-x.mean())/x.std())(b(g.normal(0,1,(N,N)),s))
# madera: fibras largas en x, poros cortos oscuros y ondas suaves
w=nz((9,150))*.5+nz((2.2,90))*.9+nz((.8,40))*.8;yy,xx=np.mgrid[0:N,0:N];w=map_coordinates(w,[(yy+nz((60,120))*5)%N,xx],order=1,mode='wrap');p=np.zeros((N,N))
for _ in range(5200):
    y,x=g.integers(0,N,2);L=g.integers(14,70);p[y,(np.arange(L)+x)%N]=np.maximum(p[y,(np.arange(L)+x)%N],g.uniform(.4,1)*np.sin(np.linspace(0,np.pi,L)))
p=b(p,(.75,1));w=.5+w*.045-p/p.max()*.30
# tela: trama en diagonal suave con hilos irregulares
f=2*np.pi*64/N;o=nz(6)*.35;u,v=xx*f+o,yy*f+nz(6)*.35;s=np.where(((np.floor(xx*64/N)+np.floor(yy*64/N))%2)>0,np.abs(np.sin(u/2))*(.75+.25*np.abs(np.sin(v*2))),np.abs(np.sin(v/2))*(.75+.25*np.abs(np.sin(u*2))));t=.5+(s-s.mean())*.42+nz(1)*.035+nz(18)*.03
# grano: rugosidad fina, motas y rayitas
r=nz(.8)*.038+nz(2.2)*.022;m=np.zeros((N,N))
for _ in range(500):
    y,x=g.integers(0,N,2);a=g.uniform(0,6.28);L=int(g.integers(12,70));i=np.arange(L);m[(y+i*np.sin(a)).astype(int)%N,(x+i*np.cos(a)).astype(int)%N]=g.choice([-1,1])*g.uniform(.2,.6)
r=.5+r+b(m,.7)*.12
A=np.stack([w,t,r],-1);A=A-A.mean((0,1))+.5;print(A.std((0,1)));Image.fromarray((np.clip(A,0,1)*255).astype('uint8')).save(sys.argv[1]+'/t-det.webp',quality=88,method=6)
