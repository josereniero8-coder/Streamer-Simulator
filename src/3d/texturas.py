# t-piso, t-lad y t-mad del juego ahora salen de foto.py (fotos reales); de aquí se usan t-yeso-n y t-det
# uso: python texturas.py salida  -> texturas repetibles (color y relieve) de piso y paredes, y los cuatro cielos de la ventana
import sys,numpy as np
from PIL import Image,ImageFilter
O=sys.argv[1];rg=np.random.default_rng(7)
def ruido(h,w,fy,fx,oct=5,p=.5,s=0):
    """ruido suave que se repite en los bordes"""
    g=np.random.default_rng(s);a=np.zeros((h,w),np.float32);t=0;k=1
    for o in range(oct):
        ny,nx=max(1,int(fy*2**o)),max(1,int(fx*2**o))
        if ny>h or nx>w:break
        v=g.random((ny,nx),np.float32);y=np.arange(h)/h*ny;x=np.arange(w)/w*nx;y0=y.astype(int);x0=x.astype(int);u=y-y0;q=x-x0;u=(u*u*(3-2*u))[:,None];q=(q*q*(3-2*q))[None];y1=(y0+1)%ny;x1=(x0+1)%nx;y0%=ny;x0%=nx
        a+=k*((v[y0][:,x0]*(1-q)+v[y0][:,x1]*q)*(1-u)+(v[y1][:,x0]*(1-q)+v[y1][:,x1]*q)*u);t+=k;k*=p
    return a/t
def normal(h,f):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*f;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return n*.5+.5
def guarda(n,a,q=86):Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{O}/{n}.webp',quality=q,method=6)
hx=lambda c:np.array([int(c[i:i+2],16)/255 for i in(1,3,5)],np.float32)
mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
def tablas(N,filas,largos,pal,sep,sg,nu=.34):
    """tablas de madera a lo largo de x"""
    col=np.zeros((N,N,3),np.float32);H=np.zeros((N,N),np.float32);A=N//filas;g=np.random.default_rng(sg)
    gr=ruido(N,N,64,3,5,.6,sg+1);fi=ruido(N,N,256,6,3,.6,sg+2);on=ruido(N,N,8,4,3,.5,sg+3);po=ruido(N,N,200,24,2,.5,sg+9)
    for j in range(filas):
        cor=sorted((g.random(largos)*.16+np.arange(largos)/largos+(j*.37)%1)%1*N);cor=[int(c) for c in cor]
        for i,c in enumerate(cor):
            f=cor[(i+1)%largos];L=(f-c)%N or N;ix=(c+np.arange(L))%N;iy=np.arange(j*A,(j+1)*A);oy,ox=g.integers(0,N,2);ys=(iy+oy)%N;xs=(ix+ox)%N
            G=gr[np.ix_(ys,xs)];F=fi[np.ix_(ys,xs)];W=on[np.ix_(ys,xs)];P=po[np.ix_(ys,xs)];an=.5+.5*np.sin((np.linspace(-1,1,A)[:,None]*g.uniform(3,7)+W*g.uniform(9,15)+G*4)*2.2)
            t=np.clip(.12+G*.55+an*.32+(F-.5)*.45,0,1);b=pal[g.integers(len(pal))];c0,c1=hx(b[0]),hx(b[1]);C=mix(c0,c1,t)*g.uniform(.88,1.1);C*=(1-nu*np.clip((P-.66)*6,0,1))[...,None]
            v=np.minimum(np.arange(A),np.arange(A)[::-1])[:,None]/sep;h=np.minimum(np.arange(L),np.arange(L)[::-1])[None]/sep;e=np.clip(np.minimum(v,h),0,1);e=e*e*(3-2*e);C*=(.30+.70*e)[...,None]
            col[np.ix_(iy,ix)]=C;H[np.ix_(iy,ix)]=e*1.0+(F-.5)*.16-np.clip((P-.66)*6,0,1)*.10+g.uniform(-.06,.06)
    return col,H
# piso: roble en tablas; 1.6 m por lado
c,h=tablas(2048,10,2,[('#8a6238','#c79c66'),('#94693d','#d0a66f'),('#7f5932','#bd915c'),('#9a7044','#d8b07a')],5,11,nu=.20);guarda('t-piso',c,86);guarda('t-piso-n',normal(h,3.4)[::2,::2],80)
# pared de madera (en grises para teñir)
c,h=tablas(1024,8,2,[('#8f8f8f','#e8e8e8'),('#858585','#dcdcdc'),('#9a9a9a','#f2f2f2')],4,23);g=c.mean(-1,keepdims=True).repeat(3,-1);guarda('t-mad',g,82);guarda('t-mad-n',normal(h,2.8),78)
# yeso con rodillo: relieve fino
h=ruido(512,512,90,90,3,.6,31)*.7+ruido(512,512,14,14,3,.5,32)*.5;guarda('t-yeso-n',normal(h,1.7),84)
# ladrillo pintado
N=1024;c=np.ones((N,N,3),np.float32)*.60;H=np.zeros((N,N),np.float32);A=64;g=np.random.default_rng(5);f1=ruido(N,N,70,70,4,.6,41);f2=ruido(N,N,10,10,4,.5,42)
Y,X=np.mgrid[0:N,0:N].astype(np.float32)
for j in range(16):
    for i in range(8):
        cx=(i*128+(j%2)*64+64)%N;cy=j*A+32;dx=np.abs((X-cx+N/2)%N-N/2);dy=np.abs(Y-cy);m=(dx<66)&(dy<34);d=np.minimum(58.5-dx,27.5-dy)+(f1-.5)*7;e=np.clip(d/5,0,1);e=e*e*(3-2*e);v=g.uniform(.78,.99);H=np.where(m,np.maximum(H,e*(1+g.uniform(-.12,.12))),H);c=np.where((m&(e>0))[...,None],c*(1-e[...,None])+(v*(.84+.28*f2+.12*(f1-.5)))[...,None]*e[...,None],c)
guarda('t-lad',c*(.9+.2*f1[...,None]),82);guarda('t-lad-n',normal(H+f1*.35,3.2),78)
# ---- cielos: 180 grados de ancho y de -6 a 54 de alto, con lomas lejanas
W,T=2048,683;y=np.linspace(54,-6,T)[:,None]*np.ones((1,W));x=np.linspace(0,1,W)[None]*np.ones((T,1))
def sm(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def nube(s,cob):
    q=ruido(T,W,5,7,7,.55,s);w=ruido(T,W,3,5,4,.5,s+1);yy=np.clip((np.arange(T)[:,None]+(w-.5)*90),0,T-1).astype(int);xx=(np.arange(W)[None]+(w-.5)*120).astype(int)%W;n=q[yy,xx]
    d=sm(cob,cob+.20,n)*sm(3,13,y);lu=np.clip((n-np.roll(n,-16,0))*5+.62,0,1);return d,lu
for k,(z,m,b,lo,cob,den,nl,nd,sol,sc,li,ld) in enumerate([
 ('#3f86d6','#86bdf0','#dcecf6',1,.50,.95,'#ffffff','#a9bccf',None,None,'#8fb0b8','#6f9a86'),
 ('#4b7fc0','#a9bfd8','#ffd8a0',1,.49,.9,'#ffe6bd','#c08f86',(.36,11),'#fff0c0','#b79a8c','#8c8060'),
 ('#1c2c5e','#6d5a92','#f0946a',1,.48,.85,'#f2a287','#4a4376',(.30,2),'#ffd0a0','#4a4670','#2f3350'),
 ('#040818','#0b1534','#1b2a55',0,.52,.6,'#2b3a63','#121c3c',None,None,'#101a36','#0a1226')]):
    a=mix(mix(hx(b),hx(m),sm(0,17,y)),hx(z),sm(12,52,y))
    if k==3:
        st=np.random.default_rng(9);
        for _ in range(700):yy,xx=st.integers(0,int(T*.86)),st.integers(1,W-1);a[yy,xx]+=st.uniform(.15,.85)
        r=np.hypot((x-.60)*W,(y-31)/60*T*1.0);mo=1-sm(17,19,r);cr=ruido(T,W,30,90,3,.5,77);a=mix(a+(np.exp(-r/60)*.22)[...,None]*hx('#9db4e6'),hx('#eef0e2')*1.0,mo*.97);a-=(mo*np.clip(cr-.5,0,1)*.5)[...,None]
    if sol:r=np.hypot((x-sol[0])*180,(y-sol[1]));a+=(np.exp(-r/9)*.75)[...,None]*hx(sc);a=np.where((r<1.5)[...,None],1.0,a)
    d,l=nube(50+k*3,cob);a=mix(a,mix(hx(nd),hx(nl),l),d*den)
    for i,(al,cc,s) in enumerate(((4.4,li,60),(2.3,ld,63))):
        p=ruido(8,W,1,5+i*4,5,.5,s)[0]*al+(-1.2 if i else .2)+ruido(8,W,1,300,2,.5,s+1)[0]*.35;mk=sm(-.10,.10,p[None]-y);tx=ruido(T,W,90,260,3,.6,s+2);a=mix(a,hx(cc)*(.88+.24*tx[...,None]),mk)
        if k==3 or k==2:
            q=np.random.default_rng(s);n=130 if k==3 else 70
            for _ in range(n):
                xx=q.integers(2,W-2);yy=int((54-(p[xx]-q.uniform(.15,1.5)))/60*T)
                if 0<yy<T-2:a[yy:yy+2,xx:xx+2]=hx('#ffcf80')*q.uniform(.6,1)
    g=rg.normal(0,.006,(T,W,1));Image.fromarray((np.clip(a+g,0,1)*255).astype(np.uint8)).save(f'{O}/cielo{k}.webp',quality=80,method=6)
