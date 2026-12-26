# uso: python shop.py salida.png sección(0-4) | python shop.py zonas   -> local de la tienda, visto por dentro
import json,sys
from kit import *
EL=R(10);V0=-.85;VH=11.0
SEC=[('CAJA',7,'#ffb02e'),('PIEZAS',12,'#35a2ff'),('PERIFÉRICOS',12.6,'#ff4d9a'),('CUARTO',15,'#46d977'),('JUEGOS',8.4,'#a05bff')]
X0=[sum(s[1] for s in SEC[:i]) for i in range(6)]
A,B,PL=7.45,4.7,1.25 # altura de cada repisa y de la tarima
# sección, pieza, centro x, ancho, dónde (A/B repisas, P tarima, F piso, W pared), productos, alto máximo
Z=[(1,'cpu',2.15,3.7,'A',3,1.6),(1,'ram',6,3.6,'A',2,1.5),(1,'ssd',9.85,3.7,'A',3,1.7),(1,'gpu',2.15,3.8,'B',2,1.75),(1,'mobo',6,3.3,'B',2,2.0),(1,'psu',9.85,3.7,'B',2,1.6),(1,'case',3.7,6.6,'P',3,2.65),(1,'cool',9.5,4.4,'P',3,2.0),
 (2,'head',2.2,3.8,'A',3,1.75),(2,'mic',6.3,3.8,'A',3,1.8),(2,'cam',10.4,3.8,'A',3,1.45),(2,'kb',2.3,4.0,'B',2,1.4),(2,'mouse',5.8,2.6,'B',2,1.4),(2,'deck',8.6,2.7,'B',2,1.3),(2,'net',11.2,2.4,'B',2,1.5),(2,'mon',4.5,8.2,'P',3,2.6),(2,'light',10.8,3.2,'F',2,4.0),
 (3,'dec',2,3.2,'A',3,1.45),(3,'led',5.6,3.3,'A',2,1.5),(3,'plant',9.3,3.3,'A',2,1.95),(3,'home',13,3.5,'A',3,1.7),(3,'wall',2.1,3.8,'W',2,1.9),(3,'neon',6,3.4,'W',2,1.7),(3,'rug',9.6,3.2,'W',2,1.4),(3,'pet',13,3.4,'B',2,2.0),(3,'chair',3.4,6,'F',3,3.7),(3,'desk',10.6,8.2,'F',3,2.9)]
v=lambda z,y:z*math.cos(EL)+y*math.sin(EL)-V0
if sys.argv[1]=='zonas':
    W=X0[5];P={'A':(A,-.8),'B':(B,-.8),'P':(PL,-1.7),'F':(0,-2.6),'W':(4.95,-.1)};pc=lambda q,t:round(q/t*100,2)
    print('// Generado por src/3d/shop.py: dónde está cada sección del local, en % del ancho y del alto\nconst SHOP='+json.dumps({'asp':round(W/VH,4),'x':[pc(x,W) for x in X0],'z':[[s,k,pc(X0[s]+x-w/2,W),pc(w,W),pc(v(*P[t]),VH),pc(h,VH),t,n] for s,k,x,w,t,n,h in Z],'pc':[pc(4.75,W),pc(2.0,W),pc(v(2.95,-3.1),VH),pc(2.0,VH)],'who':[pc(1.75,W),pc(2.9,W),pc(v(2.95,-2.55),VH),pc(2.9,VH)],'g':[[pc(X0[4]+1.5+i%4*1.8 if i>2 else X0[4]+2.1+i*2.1,W),pc(1.6,W),pc(v(A if i<3 else B,-.7),VH),pc(1.9,VH)] for i in range(7)]},separators=(',',':'))+';');sys.exit()
reset();i=int(sys.argv[2]);W=X0[5]
wd=wood('#6f4526','#8f5f39','#b07c4c',rough=.4,coat=.25);dk=mat('#20242c',.45,.3);wh=mat('#ece8df',.75,bump=.04,bs=30);mt=mat('#2b2f37',.35,.8)
# paredes, piso y techo
box((W/2,.2,6),(W+10,.2,13),mat('#e4dfd4',.85,bump=.05,bs=20),0);box((W/2,-6,-.1),(W+10,13,.2),mat('#8e8a86',.16,var=.1,bs=3,coat=.35),0)
for x in range(-2,int(W/2)+3):box((x*2,-6,.0),(.03,13,.004),mat('#6d6966',.5),0)
for y in(-2.2,-4.4):box((W/2,y,.0),(W+10,.03,.004),mat('#6d6966',.5),0)
box((W/2,.05,.25),(W+10,.1,.5),dk,.02)
for s,(name,w,col) in enumerate(SEC):
    x0=X0[s];cx=x0+w/2;ac=mat(col,.35,coat=.3);gl=mat(col,.3,e=9)
    box((cx,.02,9.85),(w,.35,1.25),mat('#1b2333',.4,coat=.2),.02);box((cx,-.17,9.2),(w-.1,.06,.07),gl,.02);text(name,.82,(cx,-.24,9.83),mat('#ffffff',.4,e=3),d=.05)
    if s:box((x0,-.85,4.7),(.2,1.7,9.4),wd,.03)
    # panel perforado
    if s:
        box((cx,.07,5.4),(w-.3,.08,7.4),mat(['','#a9bbd4','#dcb4c6','#b3cdb6','#bfb2e2'][s],.75,bump=.04,bs=30),.01)
        for gx in range(int((w-.6)/.6)):
            for gz in range(12):cyl((x0+.5+gx*.6,.035,2.2+gz*.6),(x0+.5+gx*.6,.02,2.2+gz*.6),.045,mat('#6f7280',.9),0,n=10)
        for zc,on in((A,1),(B,1)):
            xa,xb=x0+.12,x0+w-.12
            if s==3 and zc==B:xa=x0+11.1
            box(((xa+xb)/2,-.75,zc-.08),(xb-xa,1.5,.16),wd,.02);box(((xa+xb)/2,-1.53,zc-.21),(xb-xa,.07,.46),mat('#16315c' if s<3 else '#16315c',.32,coat=.4),.02);box(((xa+xb)/2,-1.3,zc-.19),(xb-xa-.1,.1,.04),mat('#fff3dc',.5,e=10),0);area(((xa+xb)/2,-1.2,zc-.25),((xa+xb)/2,-.3,zc-2.4),xb-xa,16*(xb-xa),'#ffe9cc',sy=.25)
    # tarimas
    P=[(.3,7.1),(7.3,11.8)] if s==1 else [(.3,8.8)] if s==2 else []
    for a,b in P:box((x0+(a+b)/2,-1.6,.62),(b-a,2.9,1.24),mat('#c9ccd2',.35,coat=.3),.05);box((x0+(a+b)/2,-3.07,.08),(b-a-.1,.03,.08),gl,.01);box((x0+(a+b)/2,-3.07,.72),(b-a,.04,.46),mat('#16315c',.32,coat=.4),.01)
    if s==3:
        cyl((x0+3.4,-2.3,.0),(x0+3.4,-2.3,.06),3.1,mat('#d8cdbb',.9,bump=.5,bs=20),.02,n=90);box((x0+10.6,-2.2,.03),(8.4,3.4,.06),mat('#cfd8d2',.9,bump=.5,bs=20),.02)
    if s==4: # cajas y máquina
        box((x0+4.3,-1.5,.6),(7.6,2.7,1.2),wd,.04);random.seed(3)
        for j in range(9):c=['#d8232f','#2f7bff','#f2bd3a','#2f9f58','#7c5cff'][j%5];box((x0+1.1+j*.78,-1.9+(j%3)*.35,1.2+.62),(.7,.5,1.2),mat(c,.35,coat=.4),.02,rot=(0,0,(j*37)%16-8))
    for q in range(max(2,int(w/3.4))): # focos
        lx=x0+(q+.5)*w/max(2,int(w/3.4));l=area((lx,-4.4,10.4),(lx,-.6,5),.6,170,'#fff1dc')
# mostrador
c0=X0[0];box((3.9,-2.6,1.4),(5.4,1.4,2.8),mat('#1d2a44',.4,coat=.2),.05);box((3.9,-2.6,2.87),(5.7,1.7,.14),wd,.04);[box((1.55+j*.42,-3.33,1.35),(.22,.06,2.3),wood('#8f5f39','#a8754a','#c08d5e',axis='Z'),.02) for j in range(12)];box((3.9,-3.36,.12),(5.3,.03,.08),mat('#ffb02e',.3,e=9),.01)
box((.62,-.0,3.6),(1.5,.12,6.9),mat('#9fc3d8',.05,coat=1,e=.35),.02);[box((x,-.08,3.6),(.1,.12,7.1),mt,.02) for x in(-.1,1.35)];box((.62,-.08,7.1),(1.5,.12,.12),mt,.02);cyl((1.15,-.3,2.9),(1.15,-.3,4.3),.05,mat('#c9cdd4',.25,1),.02);text('ABIERTO',.28,(.62,-.12,6.2),mat('#46d977',.3,e=7),d=.02)
box((4.3,.05,5.6),(4.6,.1,5.2),wood('#5a3a26','#7a5236','#946a49',axis='Z'),.02)
for zz in(6.9,5.2):
    box((5.6,-.35,zz),(1.9,.7,.1),wd,.02);[box((5.0+j*.42,-.35,zz+.4),(.34,.4,.7),mat(q,.5),.02) for j,q in enumerate(('#d8232f','#e9ebee','#2f7bff','#f2bd3a'))]
box((1.95,-2.7,3.25),(1.0,.8,.55),mat('#2b2f37',.4),.05);box((1.95,-2.75,3.75),(.95,.1,.6),dk,.03,rot=(-14,0,0));box((1.95,-2.83,3.75),(.82,.03,.46),mat('#9fd0ff',.3,e=1.5),.01,rot=(-14,0,0))
world(.55,'#fff6ea','#8d8f96');area((W/2,-13,9),(W/2,0,4),W,2600*W/50,'#ffffff',sy=5)
w=SEC[i][1];o=Vector((X0[i]+w/2,0,0))+Vector((0,math.sin(EL),math.cos(EL)))*(V0+VH/2);c=cam(o+Vector((0,-math.cos(EL),math.sin(EL)))*30,o,50);c.data.type='ORTHO'
K=float(os.environ.get('K','100'));rw,rh=round(w*K),round(VH*K);c.data.ortho_scale=max(w,w*rh/rw);setup(rw,rh,int(os.environ.get('SPP','44')),alpha=False,exp=-.12);shoot(sys.argv[1]);print('OK',i,rw,rh)
