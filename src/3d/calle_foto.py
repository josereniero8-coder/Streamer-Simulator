# La vista de la ventana: una calle real en 360° (Poly Haven, CC0) con la profundidad que estimó hondura.py, pasada a malla para que tenga paralaje.
# uso: python calle_foto.py salida   -> calle.bin/json (malla), calle-<0..3>.webp (día, tarde, atardecer, noche; alfa = cielo), cielo<0..3>.webp, coche.webp
import numpy as np,math,sys,os,json
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf,binary_dilation as dil,binary_erosion as ero,zoom
S=os.environ['TR']+'/';O=sys.argv[1]+'/';C0=.70;HC=1.6;AZ=89;E0,E1=-72,52;TW,TH=3072,2112
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
srgb=lambda a:(lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055))(np.clip(a,0,1))
P=np.asarray(Image.open(S+'ph/h/urban_street_03.jpg').convert('RGB'));H,W=P.shape[:2]
# ---- distancia: cada vista se ajusta con el suelo (1/Z = -Y/altura de la cámara) y se mezclan
D=np.load(S+'dep/d.npy');N=D.shape[1];f=N/2/math.tan(math.radians(50));A0=[-70,-35,0,35,70]
y,x=np.mgrid[0:N,0:N];X=(x-N/2+.5)/f;Y=-(y-N/2+.5)/f;AB=[]
for d in D:
    m=(Y<-.16)&(np.abs(X)<.9);t=-Y[m]/HC;v=d[m];w=np.ones_like(t,bool)
    for _ in range(12):
        a,b=np.polyfit(v[w],t[w],1);r=a*v+b-t;w=np.abs(r)<max(.012,np.std(r[w])*1.2)
    AB.append((a,b));print('ajuste',round(a,4),round(b,4),w.mean().round(2),np.abs(r[w]).mean().round(4))
def inv(az,el):
    """1/distancia horizontal en cada dirección"""
    s=0;q=0
    for d,(a,b),a0 in zip(D,AB,A0):
        t=az-math.radians(a0);k=np.abs(t)<math.radians(46);X=np.tan(np.clip(t,-1,1));Y=np.tan(el)/np.cos(np.clip(t,-1,1));u=X*f+N/2-.5;v=-Y*f+N/2-.5;k&=(v>=0)&(v<=N-1)&(u>=0)&(u<=N-1)
        z=mc(d,[np.clip(v,0,N-1),np.clip(u,0,N-1)],order=1);z=np.maximum(a*z+b,1/160)*np.cos(t);p=k*np.maximum(0,1-np.abs(t)/math.radians(48))**2+1e-9*k;s=s+z*p;q=q+p
    g=np.tan(np.maximum(-el,1e-3))/HC;bajo=el<math.radians(-34) # muy abajo todo es suelo, salvo lo que está cerca
    r=np.where(q>0,s/np.maximum(q,1e-12),g);r=np.where(bajo&(r<g*1.25),g,r);return np.maximum(r,np.where(el<0,g*.97,0)) # nada queda debajo del suelo
# ---- textura
u=(np.arange(TW)+.5)/TW;v=(np.arange(TH)+.5)/TH;az=np.radians(-AZ+2*AZ*u);el=np.radians(E1+(E0-E1)*v);AZM,ELM=np.meshgrid(az,el)
im=np.stack([mc(P[...,k],[(.5-ELM/np.pi)*H,((C0+AZM/2/np.pi)%1)*W],order=1,mode='wrap') for k in range(3)],-1).astype(np.float32)/255
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
R=inv(AZM,ELM).astype(np.float32);cielo=R<1/90;cielo&=ELM>.004;mn=im.min(-1);sat=im.max(-1)-mn
zona=dil(cielo,iterations=16)&(ELM>.002);firme=ero(~cielo,iterations=5);blan=sm(.50,.68,mn)*(sat<.13);verde=gf((im[...,1]-im[...,2]>.03).astype(np.float32),9)>.35
al=np.where(zona&(~firme|dil(verde,iterations=4)&zona),1-blan,1.);al=np.where(cielo,1-blan,al);al=np.clip(gf(al,.5),0,1).astype(np.float32)
# el borde claro que deja el cielo se cambia por el color de adentro
L=lin(im).astype(np.float32);w=(al>.96).astype(np.float32);Q=L*w[...,None];n_=0
for s in(2,5,12):
    g=gf(w,s)[...,None]+1e-6;q=np.stack([gf(Q[...,k],s) for k in range(3)],-1)/g;k=(g[...,0]>.02)&(w<.5);L[k]=np.where((al[k]<.97)[:,None],q[k],L[k]);
d=1/np.maximum(R,1/160);pos=np.stack([np.sin(AZM)*d,np.tan(ELM)*d,np.cos(AZM)*d],-1) # derecha, arriba, adelante; cámara en 0
ps=np.stack([gf(pos[...,k],3) for k in range(3)],-1);n=np.cross(np.gradient(ps,axis=1),np.gradient(ps,axis=0));n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;s_=np.sign((n*-pos).sum(-1,keepdims=True));n*=np.where(s_==0,1,s_);n=n.astype(np.float32)
# ---- ventanas encendidas (en píxeles de la foto)
V=[(6131,1470,6273,1646,1),(6123,1837,6267,2035,.9),(5317,1561,5400,1723,.8),(5651,1299,5731,1414,.7),(6533,1290,6620,1403,.8),(6680,1526,6797,1699,1),(5033,1667,5080,1797,.8),(6947,1603,7003,1747,.6),(4807,1761,4837,1850,.8),(5700,1850,5745,1960,.35),(5822,1850,5890,1960,.5)]
px=((C0+AZM/2/np.pi)%1)*W;py=(.5-ELM/np.pi)*H;VE=np.zeros((TH,TW),np.float32)
for i,(a,b,c,e,k) in enumerate(V):VE=np.maximum(VE,k*sm(a-1,a+3,px)*sm(c+1,c-3,px)*sm(b-1,b+3,py)*sm(e+1,e-3,py))
hoja=gf((im[...,1]>im[...,0]+.012).astype(np.float32),2);VE*=np.where(py>1840,1-sm(.35,.6,hoja),1);lum=L.mean(-1,keepdims=True)
def luz(p,c,I):
    p=np.array(p,np.float32);e=p-pos;r2=(e**2).sum(-1);k=np.clip((e*n).sum(-1)/np.sqrt(r2),0,1)*.75+.25;return (I*k/(r2+1))[...,None]*np.array(c,np.float32)
def sol(d,c,k):d=np.array(d,np.float32);d/=np.linalg.norm(d);return (np.clip((n*d).sum(-1),0,1)*k)[...,None]*np.array(c,np.float32)
g=lambda s,k:lum+(s-lum)*k
F=[g(L,1.12)*(np.array([1.12,1.10,1.10])+sol((-.5,.8,-.6),(1.5,1.32,1.05),.75)),
   g(L,1.1)*(np.array([.92,.80,.74])+sol((.55,.45,-.7),(2.2,1.35,.62),.75)),
   g(L,.9)*(np.array([.33,.29,.38])+sol((-.1,.3,-1),(.75,.38,.24),.4))+(VE*.75)[...,None]*np.array([1,.52,.20])*(.16+1.2*lum),
   g(L,.75)*(np.array([.034,.045,.085])+luz((3.2,3.6,3.0),(1,.66,.34),3.2)+luz((-9,3.8,13),(1,.66,.34),7)+luz((15,3.8,5),(1,.66,.34),6))+(VE*1.0)[...,None]*np.array([1,.50,.18])*(.18+1.25*lum)]
# las luces de las casas también tiñen un poco lo que las rodea
hal=gf(VE,26)[...,None];F[2]+=hal*L*np.array([.5,.28,.12]);F[3]+=hal*L*np.array([.55,.30,.12])
for i,q in enumerate(F):
    q=np.where(q>.75,.75+(q-.75)/(1+(q-.75)/.3),q);Image.fromarray((np.concatenate([srgb(q),al[...,None]],-1)*255+.5).astype(np.uint8)).save(f'{O}calle-{i}.webp',quality=[84,84,84,88][i],method=4)
# ---- malla: se afina cerca de los bordes de los objetos quitando las celdas que son solo cielo
NU,NV=300,200;ua=np.linspace(0,1,NU+1);va=np.linspace(0,1,NV+1);AU,EV=np.meshgrid(np.radians(-AZ+2*AZ*ua),np.radians(E1+(E0-E1)*va));r=inv(AU,EV)
# las celdas de cielo pegadas a un objeto toman su distancia, para que el recorte no se estire hacia el fondo
al2=np.asarray(Image.fromarray((al*255).astype(np.uint8)).resize((NU,NV),Image.BOX),np.float32)/255
ci=(r<1/90)&(EV>.004);q=np.where(ci,0,r)
for _ in range(5):
    m=np.zeros_like(q)
    for a,b in((0,1),(0,-1),(1,0),(-1,0)):m=np.maximum(m,np.roll(q,(a,b),(0,1)))
    q=np.where(ci&(q==0),m,q)
r=np.where(q>0,np.maximum(q,1/90),1/90);d=1/r;PO=np.stack([-np.cos(AU)*d,np.tan(EV)*d+HC,-np.sin(AU)*d],-1).astype(np.float32);print('distancias',np.percentile(d[~ci],[1,10,50,90]).round(1))
I=[];ix=lambda i,j:j*(NU+1)+i
for j in range(NV):
    for i in range(NU):
        if al2[j,i]<.01:continue
        a,b,c,e=ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1);I+=[a,b,c,a,c,e] # mira hacia la cámara
us=np.unique(I);re_=np.full((NU+1)*(NV+1),-1);re_[us]=np.arange(len(us));I=re_[np.array(I)].astype(np.uint32);PO=PO.reshape(-1,3)[us];UV=np.stack(np.meshgrid(ua,va),-1).reshape(-1,2)[us]
I=I.reshape(-1,3) # de cerca a lejos
o=np.argsort(np.linalg.norm(PO[I].mean(1),axis=-1));I=I[o].ravel()
with open(O+'calle.bin','wb') as h:h.write(np.array([len(us),len(I)],np.uint32).tobytes());h.write(np.round(PO*200).clip(-32767,32767).astype(np.int16).tobytes());h.write(np.round(UV*65535).astype(np.uint16).tobytes());h.write(b'\0'*((-(len(us)*10))%4));h.write(I.tobytes())
print('malla',len(us),len(I)//3,os.path.getsize(O+'calle.bin')//1024,'KB')
# ---- cielos: medio panorama centrado para que el sol caiga donde lo pone el juego (derecha = -z)
for i,(k,cx,ex,cu,sa) in enumerate((('kloofendal_48d_partly_cloudy_puresky',.17,1.35,(1,1,1),.8),('kloppenheim_06_puresky',.62-23/360,1.15,(1.05,.97,.9),1),('belfast_sunset_puresky',.56+7/360,.62,(1.1,.86,.86),1.15),('kloppenheim_07_puresky',.60-10/360,.085,(.62,.78,1.25),.7))):
    s=np.asarray(Image.open(S+f'ph/s/{k}.jpg').convert('RGB'));h,w=s.shape[:2];a,e=np.meshgrid(np.linspace(-.25,.25,2048),np.radians(np.linspace(54,-6,768)));q=np.stack([mc(s[...,c],[(.5-np.maximum(e,.004)/np.pi)*h,((cx+a)%1)*w],order=1,mode='wrap') for c in range(3)],-1).astype(np.float32)/255;q=lin(q);l=q.mean(-1,keepdims=True);q=(l+(q-l)*sa)*ex*np.array(cu);q=np.where(q>.8,.8+(q-.8)/(1+(q-.8)/.25),q);Image.fromarray((srgb(q)*255+.5).astype(np.uint8)).save(f'{O}cielo{i}.webp',quality=82,method=4)
