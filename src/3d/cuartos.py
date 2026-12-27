# uso: python cuartos.py salida c0 c1 c2 c3 c4 tienda   -> viviendas y tienda recorribles
# Cada lugar: <n>.glb (m muebles, w paredes, f piso, t techo, a ventana) + <n>-m-dia/noche.webp (muebles ya iluminados) + <n>-l-dia/noche.webp (luz de paredes, piso y techo) + <n>.json (choques y medidas)
import sys;ARG=sys.argv[1:];sys.argv=['x',ARG[0]]
import glb;from glb import *
import room,detalle as dt
from room import libros,cajas,repisa,OAK,NOG,fabric
for k_ in('cyl','box','ring','lathe'):setattr(room,k_,getattr(glb,k_+'2'))
box,cyl,ring,lathe=box2,cyl2,ring2,lathe2
OUT=ARG[0];SOLO=os.environ.get('SOLO');SPP=int(os.environ.get('SPP','96'));TM=int(os.environ.get('TM','2048'));TL=int(os.environ.get('TL','1024'))
_mat=kit.mat
def mat(c,r=.45,m=0,**k):return _mat(c,r,0,**{q:v for q,v in k.items() if q in('e','bump','bs','var')})  # sin metal ni brillo: la luz queda fija en la textura
for M_ in(room,sys.modules[__name__]):M_.mat=mat
room.fabric=lambda c,s=.5:mat(c,.95,bump=.45,bs=70)
fabric=room.fabric
COL=[] # choques: x0,x1,y0,y1 en unidades
def tope(x0,x1,y0,y1):COL.append([x0,x1,y0,y1])
def armario(x,y,rot,c=OAK,w=11):
    with at((x,y,0),(0,0,rot)):
        m=wood(*c,axis='Z');k=mat('#2a2d33');box((0,0,10.2),(w,5.6,20.4),m,.1);[box((s*w/4,-2.9,10.3),(w/2-.25,.25,19.4),wood(*c,axis='Z',scale=1.2),.05) for s in(-1,1)];[box((s*.55,-3.12,10.5),(.18,.2,2.6),k,.04) for s in(-1,1)]
def trofeos(x,y,rot,c=OAK):
    with at((x,y,0),(0,0,rot)):
        w=wood(*c);[box((s*4.6,0,8),(.3,2.6,16),w,.04) for s in(-1,1)];[box((0,0,.4+i*3.85),(9.2,2.6,.3),w,.04) for i in range(5)];box((0,1.25,8),(9.2,.1,16),w,0);libros(-4.2,-.6,.1,.6,1.8);libros(.6,4.0,.1,8.2,1.8)
def cama(x,y,rot,c1,c2,w=OAK,g=1):
    with at((x,y,0),(0,0,rot),(g,1,1)):room.cama(0,0,c1,c2)
def sofa(x,y,c,rot=0,w=16):
    with at((x,y,0),(0,0,rot)):room.sofa(0,0,c,0,w)
def mesita(x,y,c=OAK,r=5):poly(circ(r),.35,wood(*c),(x,y,3.9),rot=(0,0,0),bev=.05);[tube([(x+math.cos(a)*r*.75,y+math.sin(a)*r*.75,.1),(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5,3.8)],.16,mat('#2a2d33')) for a in(.5,2.6,4.7)]
def tele(x,y,rot):
    with at((x,y,0),(0,0,rot)):box((0,0,2.4),(16,3.6,3.2),wood(*NOG),.08);[box((s*3.9,-1.85,2.4),(7.5,.1,2.7),wood(*NOG,scale=1.3),.03) for s in(-1,1)];box((0,.6,9.6),(13,.35,7.4),mat('#0c0d10',.3),.05);box((0,.4,9.6),(12.6,.05,7),mat('#16203a',.3,e=.25),0);box((0,.6,4.8),(5,2,.3),mat('#15161a'),.03)
def cocina(x,y,rot,c='#e9ece9',L=18,isla=False):
    with at((x,y,0),(0,0,rot)):
        q=mat(c,.5);t=mat('#d8d4cb',.4,var=.1);n=int(L/6);box((0,0,4.2),(L,5.8,8),q,.05);[box((-L/2+(i+.5)*L/n,-2.98,4.4),(L/n-.25,.15,7),mat(c,.45),.05) for i in range(n)];[box((-L/2+(i+.5)*L/n,-3.12,7.4),(1.8,.14,.14),mat('#5a5f68'),0) for i in range(n)];box((0,-.1,8.45),(L+.4,6.3,.5),t,.05)
        if not isla:
            box((0,1.6,17),(L,2.8,6),q,.05);[box((-L/2+(i+.5)*L/n,.15,17),(L/n-.25,.12,5.6),mat(c,.45),.04) for i in range(n)];box((0,2.9,11.6),(L,.1,5.6),mat('#cfe0dc',.4),0);box((-L/4,0,8.72),(4.6,3.6,.08),mat('#15161a',.2),.02);box((L/4,.2,8.7),(4.4,3.4,.06),mat('#9aa0a8'),.02);tube([(L/4,1.9,8.7),(L/4,1.9,10.6),(L/4,.6,10.9),(L/4,.5,10.2)],.14,mat('#8a9098'),smooth=True)
            box((L/2+3.6,0,9),(6.6,6,18),mat('#c9cdd3',.4),.2);box((L/2+3.6,-3.05,12.4),(6.4,.2,10.8),mat('#d5d9de',.4),.08);box((L/2+3.6,-3.05,3.7),(6.4,.2,6.2),mat('#d5d9de',.4),.08);box((L/2+1.2,-3.3,11),(.25,.3,5),mat('#6a7078'),.05)
        else:[(cyl((s*L/4,-5.4,.2),(s*L/4,-5.4,6.2),.25,mat('#2a2d33')),cyl((s*L/4,-5.4,6.2),(s*L/4,-5.4,6.8),1.7,wood(*NOG)),cyl((s*L/4,-5.4,0),(s*L/4,-5.4,.25),1.6,mat('#2a2d33'))) for s in(-1,1)]
def arcade(x,y,rot):
    with at((x,y,0),(0,0,rot)):
        k=mat('#20242e');[poly([(-3,0),(2.6,0),(2.6,17.5),(-2,17.5),(-2.6,15),(-1.2,13.4),(-1.6,9.6),(-3.2,8.8)],.35,mat('#d8232f'),(s*3,0,0),rot=(90,0,90),bev=.02) for s in(-1,1)];box((0,.8,8.7),(5.8,3.4,17),k,0);box((0,-.95,11.6),(5.4,.2,4),mat('#2f7bff',.3,e=1.2),0,rot=(-8,0,0));box((0,-2.0,9.1),(5.8,2.4,.3),k,0,rot=(10,0,0));cyl((-1.5,-2.2,9.2),(-1.5,-2.2,10.4),.13,k);ball((-1.5,-2.2,10.5),.35,mat('#ffd42a'),n=12);[cyl((.3+i*.75,-2.2,9.2),(.3+i*.75,-2.2,9.45),.27,mat(['#35d6ff','#ffd42a','#ff3d9a'][i],.4,e=.5)) for i in range(3)];box((0,-2.25,16.2),(5.7,.3,1.9),mat('#ffd9a0',.4,e=1.5),0);text('ARCADE',1.05,(0,-2.42,15.85),mat('#d8232f'),d=.02)
# medidas: ancho, fondo, alto (10 cm), ventanas (pared, centro, ancho, bajo, alto), puerta (x), color de marco
CU=[dict(W=42,D=40,H=25,v=[('i',-12,13,8.5,11)],p=-9,m='#f1f1ee',luz=1),dict(W=54,D=46,H=26,v=[('i',-13,18,7,14)],p=-12,m='#f4f4f2',luz=1),dict(W=66,D=54,H=27,v=[('i',-14,20,5,18),('i',-40,14,5,18)],p=-10,m='#f4f4f2',luz=2),dict(W=84,D=66,H=36,v=[('i',-15,24,3,28),('i',-46,26,3,28)],p=-8,m='#22252b',luz=3),dict(W=96,D=74,H=36,v=[('i',-16,26,1,29),('i',-50,30,1,29)],p=-6,m='#f4f1ea',luz=4)]
def pared(eje,a0,a1,H,fijo,huecos,ma,g=1.4,s=1):
    """pared con huecos, de una sola malla: eje 'x' o 'y'; huecos=(centro,ancho,bajo,alto)"""
    P=lambda u,z,o=0:(u,fijo+s*o,z) if eje=='x' else (fijo+s*o,u,z)
    U=sorted({a0,a1,*[c+k*w/2 for c,w,_,_ in huecos for k in(-1,1)]});Z=sorted({0,H,*[z for _,_,z,_ in huecos],*[z+h for _,_,z,h in huecos]});bm=bmesh.new();V={}
    def v(u,z,o=0):
        k=(round(u,3),round(z,3),o)
        if k not in V:V[k]=bm.verts.new(P(u,z,o))
        return V[k]
    en=lambda u,z:any(abs(u-c)<w/2 and z0<z<z0+h for c,w,z0,h in huecos)
    for u0,u1 in zip(U,U[1:]):
        for z0,z1 in zip(Z,Z[1:]):
            if not en((u0+u1)/2,(z0+z1)/2):bm.faces.new((v(u0,z0),v(u1,z0),v(u1,z1),v(u0,z1)))
    for c,w,z0,h in huecos:
        q=[(c-w/2,z0),(c+w/2,z0),(c+w/2,z0+h),(c-w/2,z0+h)]
        for (u0,y0),(u1,y1) in zip(q,q[1:]+q[:1]):bm.faces.new([bm.verts.new(P(*k)) for k in((u0,y0),(u1,y1),(u1,y1,g),(u0,y0,g))])
    # todas las caras miran hacia adentro del cuarto
    bm.normal_update();n=Vector((0,-s,0)) if eje=='x' else Vector((-s,0,0))
    for f in bm.faces:
        if abs(f.normal.dot(n))>.5:
            if f.normal.dot(n)<0:f.normal_flip()
        else:
            c=f.calc_center_median();h=min(huecos,key=lambda q:abs((c.x if eje=='x' else c.y)-q[0]));m=Vector(P(h[0],h[2]+h[3]/2,g/2))
            if f.normal.dot(m-c)<0:f.normal_flip()
    return bm_obj(bm,ma,smooth=0)
def tomar(f,nm):
    A=set(bpy.context.scene.objects);f();bpy.context.view_layer.update();L=[o for o in set(bpy.context.scene.objects)-A if o.type in('MESH','CURVE','FONT')];o=unir(L,nm);[bpy.data.objects.remove(q) for q in L];return o
def casa(n):
    q=CU[n];W,D,H=q['W'],q['D'],q['H'];X=W/2;px=q['p'];fr=mat(q['m'],.5);wh=mat('#d2d2d2',.9)
    w=tomar(lambda:(pared('x',-X,X,H,0,[],wh),pared('x',-X,X,H,-D,[(px,9,0,21)],wh,s=-1),pared('y',-D,0,H,-X,[(c,a,z,h) for p,c,a,z,h in q['v']],wh,s=-1),pared('y',-D,0,H,X,[],wh)),'w')
    f=tomar(lambda:box((0,-D/2,-.1),(W,D,.2),mat('#a08a70',.6),0),'f');t=tomar(lambda:box((0,-D/2,H+.1),(W,D,.2),wh,0),'t')
    a=tomar(lambda:[box((-X-4,c,z+h/2),(.1,wd*1.9,h*1.7),mat('#ffffff',e=1),0) for p,c,wd,z,h in q['v']],'a')
    LA=[]
    def sueltos(): # lo que se puede mover va aparte, con su propia textura
        dt.cama(X-5.6,-9.2,'#7f93b5','#dfa564');dt.armario(-X+3.2,-31,90);dt.repisa(X-1.6,-27,-90);dt.cajas(X-6,-D+4.5);dt.mesita(X-13,-2.0)
    def muebles0():
        dt.zocalos(X,D,px,fr);dt.puerta(px,D,fr);cu=dt.tela('#6f86ad','#5d739a',60,.7)
        for p,c,wd,z,h in q['v']:
            dt.ventana0(X,c,wd,z,h,fr);dt.radiador(X,c);cyl((-X+.95,c-wd/2-3.4,z+h+1.35),(-X+.95,c+wd/2+3.4,z+h+1.35),.15,mat('#3d4148',.4))
            for s in(-1,1):dt.cortina(X,c,wd,z,h,cu,s);ball((-X+.95,c+s*(wd/2+3.5),z+h+1.35),.3,mat('#3d4148',.4),n=10);box((-X+.4,c+s*(wd/2+2.6),z+h+1.35),(.9,.2,.2),mat('#3d4148',.4),.03)
        dt.enchufe((-14,-.02,3),'y',2);dt.enchufe((6.6,-.02,3),'y',2);dt.enchufe((px+6.6,-D,11),'-y',1);dt.enchufe((X,-20,3),'x',1)
        dt.lampara(0,-D*.5,H);LA.append((0,-D*.5,H-4));tope(X-10.6,X,-17.6,0);tope(-X,-X+6,-36.2,-25.8);tope(X-3,X,-32,-22);tope(X-9,X,-D,-D+7);tope(X-15,X-11,-4,0)
    def muebles():
        if n==0:return muebles0()
        for x0,x1,y0,y1 in((-X,X,-.12,0),(-X,px-4.8,-D,-D+.12),(px+4.8,X,-D,-D+.12)):box(((x0+x1)/2,(y0+y1)/2,.55),(x1-x0,y1-y0,1.1),fr,0)
        for s in(-1,1):box((s*(X-.06),-D/2,.55),(.12,D,1.1),fr,0)
        for s in(-1,1):box((px+s*4.65,-D+.05,10.6),(.5,.5,21.2),fr,.04)
        box((px,-D+.05,21.2),(9.8,.5,.5),fr,.04);dc={0:'#efe9dc',1:'#e9ede9',2:'#d9c7a8',3:'#2b2d33',4:'#6f4226'}[n];box((px,-D-.35,10.45),(8.8,.5,20.9),mat(dc),.03);[box((px,-D-.08,z),(6.6,.12,h),mat(dc,.4),.05) for z,h in((15.3,8),(5.6,8))];ball((px+3.6,-D+.35,9.8),.42,mat('#c9a24a'),n=14);cyl((px+3.6,-D-.1,9.8),(px+3.6,-D+.3,9.8),.16,mat('#c9a24a'))
        for p,c,wd,z,h in q['v']:
            for s in(-1,1):box((-X-.5,c+s*wd/2,z+h/2),(1.2,.45,h+.4),fr,.03);box((-X-.5,c,z+h/2+s*h/2),(1.2,wd+.4,.45),fr,.03)
            k=2 if n<3 else 4
            for i in range(1,k):box((-X-.7,c-wd/2+i*wd/k,z+h/2),(.35,.3,h),fr,0)
            if n==3:[box((-X-.7,c,z+i*h/4),(.35,wd,.3),fr,0) for i in(1,2,3)]
            if n in(0,1,2,4):
                cu=fabric(['#7c8fae','#e8e2d2','#dfe6ea',0,'#d8cbb2'][n]);tube([(-X+.7,c-wd/2-3,z+h+1.2),(-X+.7,c+wd/2+3,z+h+1.2)],.16,mat('#5a5f68'))
                for s in(-1,1):[tube([(-X+.75+math.sin(i*2)*.2,c+s*(wd/2+2.6-i*.55),max(.6,z-2.5)),(-X+.75+math.sin(i*2)*.2,c+s*(wd/2+2.6-i*.55),z+h+1)],.33,cu) for i in range(6)]
        M=OAK if n<3 else NOG
        # lámparas
        LP=[(0,-D*.5)] if n<2 else [(-X*.45,-D*.35),(X*.35,-D*.7)] if n==2 else [(-X*.5,-D*.3),(X*.1,-D*.62),(X*.5,-D*.3)]
        for lx,ly in LP:
            zl=H-(2 if n<2 else 6 if n==2 else 11);cyl((lx,ly,zl+1),(lx,ly,H),.08,mat('#2a2d33'));lathe([(2.6,0),(2.2,1.3),(.7,2),(0,2)],mat(['#f0e6d0','#ffffff','#3f5f6f','#17181c','#c9a24a'][n]),(lx,ly,zl));ball((lx,ly,zl+.3),1.0,mat('#fff0d0',e=6),n=14);LA.append((lx,ly,zl-1))
        if n==0:tope(X-10.6,X,-17.6,0);tope(-X,-X+6,-36.2,-25.8);tope(X-3,X,-32,-22);tope(X-9,X,-D,-D+7);tope(X-15,X-11,-4,0)
        if n==1:
            cama(X-5.8,-9.4,0,'#5f8f82','#f2efe6');tope(X-11,X,-17.8,0);armario(-X+3.2,-37,90);tope(-X,-X+6,-43,-31);trofeos(X-1.6,-23,-90);tope(X-3,X,-28,-18.6);cocina(X-3.2,-37,-90,L=12);tope(X-6.4,X,-D,-27.6);mesita(-2,-33,r=4.2);tope(-5.6,1.6,-36.6,-29.4)
            [soft((-2+s*6.2,-33,2.6),(3.6,3.6,5),fabric('#d98a5a'),.35) for s in(-1,1)];tope(-10,-6.2,-35,-31);tope(2.2,6,-35,-31)
        if n==2:
            cama(X-6.4,-9.4,0,'#4f7f8f','#f0e2c8',g=1.15);tope(X-12.4,X,-17.8,0);armario(X-3.4,-26,-90,OAK,12);tope(X-6.4,X,-32.4,-19.6);sofa(-X+4.6,-29,'#7f8f9f',90,16);tope(-X,-X+8.6,-37.4,-20.6);mesita(-X+15,-29);tope(-X+10.6,-X+19.4,-33.4,-24.6);trofeos(X-1.6,-39,-90);tope(X-3,X,-44,-34);cocina(12,-D+3.2,180,'#3f5f6f',18);tope(-4.6,21.6,-D,-D+6.6)
        if n==3:
            cama(X-7,-9.4,0,'#8a4a2f','#e9e2d4',NOG,1.25);tope(X-13.6,X,-17.8,0);armario(X-3.4,-28,-90,NOG,14);tope(X-6.4,X,-35.4,-20.6);sofa(-X+17,-42,'#7a4a2a',180,18);tope(-X+7.6,-X+26.4,-46.2,-37.8);sofa(-X+4.8,-32,'#8a5a3a',90,10);tope(-X+.8,-X+9,-37.4,-26.6);mesita(-X+17,-32,NOG);tope(-X+12.6,-X+21.4,-36.4,-27.6);trofeos(X-1.6,-43,-90,NOG);tope(X-3,X,-48,-38)
            cocina(20,-D+3.2,180,'#2f333a',24);tope(.6,32.4,-D,-D+6.6);cocina(18,-46,180,'#7a4a2f',18,True);tope(8.6,27.4,-49.4,-38.8);[cyl((-X,y,H-3),(X,y,H-3),.5,mat('#4a4d54')) for y in(-20,-44)]
        if n==4:
            cama(X-8,-9.4,0,'#2f4f6f','#f4efe2',NOG,1.45);tope(X-15.6,X,-17.8,0);armario(X-3.4,-29,-90,NOG,16);tope(X-6.4,X,-37.4,-20.6);sofa(-X+22,-50,'#e9e2d4',180,22);tope(-X+10.6,-X+33.4,-54.2,-45.8);sofa(-X+6,-40,'#e9e2d4',90,14);tope(-X+2,-X+10.2,-47.4,-32.6);mesita(-X+20,-39,NOG,5.6);tope(-X+15,-X+25,-44,-34);trofeos(X-1.6,-45,-90,NOG);tope(X-3,X,-50,-40);trofeos(X-1.6,-55,-90,NOG);tope(X-3,X,-60,-50)
            arcade(X-4,-66,-90);tope(X-8,X,-70,-62);arcade(X-13,-D+4,180);tope(X-17,X-9,-D,-D+8);cocina(16,-D+3.2,180,'#f1ede4',18);tope(.6,25.6+7,-D,-D+6.6)
            [(cyl((x,-24,0),(x,-24,H),1.3,mat('#f1ede4')),cyl((x,-24,0),(x,-24,1.2),1.8,mat('#e2ddd0')),cyl((x,-24,H-1.4),(x,-24,H),1.8,mat('#e2ddd0'))) for x in(-19,19)];[tope(x-1.8,x+1.8,-25.8,-22.2) for x in(-19,19)]
    m=tomar(muebles,'m');b=dict(b=tomar(sueltos,'b')) if n==0 else {};return dict(W=W,D=D,H=H,v=q['v'],p=px,o=dict(m=m,w=w,f=f,t=t,a=a,**b),lamp=LA)
# ---- tienda: los estantes de la imagen anterior, a tamaño real y con piso para caminar
SEC=[('CAJA',7,'#ffb02e'),('PIEZAS',12,'#35a2ff'),('PERIFÉRICOS',12.6,'#ff4d9a'),('CUARTO',15,'#46d977'),('JUEGOS',8.4,'#a05bff')]
def tienda():
    W,D,H=112,64,38;X=W/2;wh=mat('#d2d2d2',.9);fr=mat('#20242c')
    w=tomar(lambda:(pared('x',-X,X,H,0,[],wh),pared('x',-X,X,H,-D,[(0,60,1,27)],wh,s=-1),pared('y',-D,0,H,-X,[],wh,s=-1),pared('y',-D,0,H,X,[],wh)),'w');f=tomar(lambda:box((0,-D/2,-.1),(W,D,.2),mat('#a08a70',.6),0),'f');t=tomar(lambda:box((0,-D/2,H+.1),(W,D,.2),wh,0),'t');a=tomar(lambda:box((0,-D-5,15),(80,.1,40),mat('#ffffff',e=1),0),'a');LA=[];SL=[]
    wd=lambda:wood('#6f4526','#8f5f39','#b07c4c');nv=mat('#16315c');G=lambda c:mat(c,e=4)
    def estante(x,y,rot,L,col,nombre,prods,pro=0):
        """mueble de pared: 3 repisas y cartel. prods=[(repisa,u,ancho,cat,cuántos)]"""
        with at((x,y,0),(0,0,rot)) as g:
            box((0,-.3,13),(L,.5,26),mat('#dfe3ea'),0);[box((s*L/2,-2.6,13),(.5,5.2,26),wd(),.05) for s in(-1,1)];box((0,-1.6,28),(L+.5,3.6,3.6),mat('#1b2333'),.06);text(nombre,2.1,(0,-3.45,27.3),mat('#ffffff',e=2),d=.06);box((0,-3.2,26),(L,.3,.25),G(col),0)
            for z in ZS:box((0,-2.7,z-.2),(L-.5,5,.4),wd(),.03);box((0,-5.25,z-.35),(L-.5,.12,.9),nv,0);box((0,-4.6,z-.5),(L-1,.3,.12),mat('#fff3dc',e=3),0)
            box((0,-2.7,.9),(L-.5,5,1.8),mat('#2a2f3a'),.05)
            for r,u,an,c,k in prods:SL.append(dict(c=c,n=k,x=x+(u*math.cos(R(rot))-(-2.7)*math.sin(R(rot))),y=y+(u*math.sin(R(rot))+(-2.7)*math.cos(R(rot))),z=ZS[r],w=an,rot=rot))
    ZS=[2.0,8.6,14.6,20.4]
    def m_():
        for s,L in((1,X-30),):
            for q in(-1,1):box((q*(30+L/2),-D+.06,.6),(L,.12,1.2),fr,0)
        for x in(-30,-10,10,30):box((x,-D-.6,14.5),(.6,1.0,28),fr,.03)
        for z in(1,28):box((0,-D-.6,z),(60,1.0,.6),fr,.03)
        cyl((-1.4,-D+.3,9),(-1.4,-D+.3,14),.2,mat('#c9cdd4'));cyl((1.4,-D+.3,9),(1.4,-D+.3,14),.2,mat('#c9cdd4'));box((0,-D-.4,14),(.3,.4,27),fr,0)
        estante(-34,0,0,42,'#35a2ff','PIEZAS',[(3,-14,11,'cpu',5),(3,0,11,'ram',3),(3,14,11,'ssd',3),(2,-13,13,'gpu',4),(2,3,14,'mobo',2),(2,15,9,'psu',3),(1,-7,24,'cool',3),(1,13,13,'net',3)])
        estante(13,0,0,48,'#ff4d9a','PERIFÉRICOS',[(3,-17,12,'head',3),(3,-1,13,'mic',3),(3,16,13,'cam',3),(2,-13,20,'kb',3),(2,5,9,'mouse',3),(2,17,11,'deck',2),(1,0,45,'mon',4)])
        estante(X,-30,-90,40,'#a05bff','JUEGOS',[(3,0,36,'juego0',4),(2,0,36,'juego1',3)])
        # exhibición: tarimas
        def tar(x0,x1,y0,y1,col,nom,rot=0):box(((x0+x1)/2,(y0+y1)/2,.6),(x1-x0,y1-y0,1.2),mat('#d5d8de'),.08);box(((x0+x1)/2,y0-.02,.9),(x1-x0-.3,.06,.25),G(col),0);tope(x0,x1,y0,y1)
        tar(-44,-12,-34,-24,'#35a2ff','');SL.append(dict(c='case',n=4,x=-28,y=-29,z=1.2,w=30,rot=0))
        tar(-2,34,-36,-22,'#46d977','');SL.append(dict(c='desk',n=2,x=7,y=-29,z=1.2,w=0,rot=0,paso=0));SL.append(dict(c='chair',n=3,x=25,y=-29,z=1.2,w=20,rot=0))
        # rincón del cuarto, pared izquierda
        with at((-X,-22,0),(0,0,90)):box((0,-1.6,28),(28,3.6,3.6),mat('#1b2333'),.06);text('CUARTO',2.1,(0,-3.45,27.3),mat('#ffffff',e=2),d=.06);box((0,-3.2,26),(28,.3,.25),G('#46d977'),0);[(box((0,-2.4,z-.2),(27,4.4,.4),wd(),.03),box((0,-4.65,z-.35),(27,.12,.9),nv,0)) for z in(8.6,14.6)];box((0,-2.4,.9),(27,4.6,1.8),mat('#2a2f3a'),.05);[box((s*13.8,-2.4,13),(.5,4.8,26),wd(),.05) for s in(-1,1)]
        for u,z,an,c,k in((-8,14.6,10,'plant',2),(4,14.6,8,'led',2),(-8,8.6,10,'dec',3),(5,8.6,14,'pet',2),(0,20.4,24,'neon',2)):SL.append(dict(c=c,n=k,x=-X+2.4,y=-22+u,z=z,w=an,rot=90))
        SL.append(dict(c='wall',n=2,x=-X+2.4,y=-22,z=2,w=22,rot=90))
        box((-X+6,-43,.3),(11,10,.5),mat('#d5d8de'),.05);SL.append(dict(c='rug',n=1,x=-X+6,y=-43,z=.6,w=9,rot=90));tope(-X,-X+11.6,-48,-38)
        SL.append(dict(c='light',n=2,x=41,y=-27,z=0,w=9,rot=-30))
        # mostrador
        box((34,-52,4.6),(20,5,9.2),mat('#1d2a44'),.08);box((34,-52,9.5),(21,6,.5),wd(),.06);[box((25+i*2,-54.6,4.4),(1.2,.2,8),wood('#8f5f39','#a8754a','#c08d5e',axis='Z'),.03) for i in range(10)] if 0 else [box((25+i*2,-49.4,4.4),(1.2,.2,8),wood('#8f5f39','#a8754a','#c08d5e',axis='Z'),.03) for i in range(10)]
        box((28,-52,11),(3.2,2.6,2),mat('#2b2f37'),.1);box((28,-52.4,13.2),(3.4,.3,2.4),fr,.05);box((34,-61.6,14),(26,.3,12),wood('#5a3a26','#7a5236','#946a49',axis='Z'),.03);text('CAJA',2.6,(34,-61.2,20.5),mat('#ffd08a',e=3),rot=(90,0,180),d=.08)
        for lx in(-36,0,36):
            for ly in(-14,-40):box((lx,ly,H-1.2),(20,2.4,.5),mat('#ffffff',e=5),0);box((lx,ly,H-.9),(20.6,3,.4),fr,0);LA.append((lx,ly,H-2.5))
    m=tomar(m_,'m');tope(-55,-13,-5.4,0);tope(-11,37,-5.4,0);tope(X-5.4,X,-50,-10);tope(-X,-X+5,-36,-8);tope(23.6,44.4,-55,-49);tope(39,43,-29,-25)
    return dict(W=W,D=D,H=H,v=[('f',0,60,1,27)],p=0,o=dict(m=m,w=w,f=f,t=t,a=a),lamp=LA,slots=SL)
def quitar_ruido(im,R_,path,q):
    """pasa la textura horneada por el quitador de ruido de Cycles: se fotografía un plano con la imagen"""
    ig=bpy.data.scenes.new('d');bpy.context.window.scene=ig;me=bpy.data.meshes.new('p');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=c
    M=bpy.data.materials.new('d');M.use_nodes=True;t=M.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeTexImage');i.image=im;i.interpolation='Closest';o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);me.materials.append(M);ob=bpy.data.objects.new('p',me);ig.collection.objects.link(ob)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2;co=bpy.data.objects.new('c',c);co.location=(0,0,2);ig.collection.objects.link(co);ig.camera=co;ig.render.engine='CYCLES';ig.cycles.samples=1;ig.cycles.use_denoising=True;ig.cycles.denoiser='OPENIMAGEDENOISE';ig.cycles.pixel_filter_type='BOX';ig.cycles.filter_width=.01;ig.render.resolution_x=ig.render.resolution_y=R_;ig.view_settings.view_transform='Standard';ig.view_settings.look='None';ig.render.image_settings.file_format='PNG';ig.render.image_settings.color_mode='RGB';ig.render.image_settings.compression=30;ig.render.filepath=path+'.png';ig.view_settings.exposure=-1;bpy.ops.render.render(write_still=True,scene='d')
    from PIL import Image;Image.open(path+'.png').save(path+'.webp',quality=q,method=6);os.remove(path+'.png');bpy.context.window.scene=bpy.data.scenes[0];bpy.data.scenes.remove(ig)
GR=os.environ.get('GRUPO')
def relleno(A,n=28):
    """lo que queda dentro de otra pieza sale negro y mancha los bordes: se tapa con el color de al lado"""
    m=A[...,:3].max(-1)<2e-3;x=m.copy()
    for d in((1,0),(-1,0),(0,1),(0,-1)):x|=np.roll(m,d,(0,1))
    m=x
    for _ in range(n):
        v=(~m).astype(np.float32);s=np.zeros_like(A[...,:3]);c=np.zeros(m.shape,np.float32)
        for d in((1,0),(-1,0),(0,1),(0,-1)):w=np.roll(v,d,(0,1));s+=np.roll(A[...,:3],d,(0,1))*w[...,None];c+=w
        k=m&(c>0);A[k,:3]=s[k]/c[k][:,None];m=m&~k
def hornear_luz(nm,q,modo):
    s=bpy.data.scenes[0];O=q['o'];W,D,H=q['W'],q['D'],q['H'];dia=modo=='dia';T=nm=='tienda'
    for o in list(s.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
    O['a'].hide_render=True
    for p,c,wd,z,h in q['v']:
        if p=='i':
            area((-W/2-1.2,c,z+h/2),(0,c,z+h/2-(3 if dia else 0)),wd,(wd*h*(95 if dia else 5)),'#eaf1ff' if dia else '#6f86d8',sy=h)
            if dia and nm!='c0': # en c0 el sol lo pone el juego, con sombras de verdad
                l=bpy.data.lights.new('s','SUN');l.energy=5;l.angle=.03;l.color=(1,.88,.68);o=bpy.data.objects.new('s',l);s.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((1,.32,-.62)).to_track_quat('-Z','Y') if not any(k.name.startswith('s') and k!=o and k.type=='LIGHT' and k.data.type=='SUN' for k in s.objects) else Vector((1,.32,-.62)).to_track_quat('-Z','Y')
        else:area((0,-D-1,14),(0,0,8),60,60*27*(30 if dia else 3),'#eaf1ff' if dia else '#6f86d8',sy=26)
    suns=[o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'];[bpy.data.objects.remove(o) for o in suns[1:]]
    A=W*D
    for x,y,z in q['lamp']:
        if T:area((x,y,z),(x,y,0),20,9000,'#fff4e2',sy=3)
        else:
            l=bpy.data.lights.new('b','POINT');l.energy=A*(.55 if dia else 6.2)/len(q['lamp']);l.color=(1,.80,.56);l.shadow_soft_size=1.6;o=bpy.data.objects.new('b',l);s.collection.objects.link(o);o.location=(x,y,z)
    if not T:area((0,-D*.55,H-1),(0,-D*.55,0),min(W,D)*.6,A*(3.2 if dia else .9),'#fff6ea' if dia else '#ffd9a8') # relleno suave
    s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','1'));s.cycles.samples=SPP;s.cycles.use_denoising=False;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=5;s.cycles.sample_clamp_indirect=8
    esc=float(os.environ.get('ESC_'+modo,'1')) # con GRUPO se da la escala que imprimió el horneado completo
    for grupo,L,R_ in(('l',[O['w'],O['f'],O['t']],TL),('m',[O['m']],TM),*([('b',[O['b']],TM*3//2)] if 'b' in O else [])):
        if grupo!='l' and SOLO:continue
        if GR and grupo!=GR:continue
        if 'b' in O:O['b'].hide_render=grupo=='l' or grupo=='m'
        im=bpy.data.images.new(nm+grupo+modo,R_,R_,alpha=False,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
        for o in L:
            for sl in o.material_slots:
                t=sl.material.node_tree;n=t.nodes.get('HORNO') or t.nodes.new('ShaderNodeTexImage');n.name='HORNO';n.image=im;t.nodes.active=n
        bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in L];bpy.context.view_layer.objects.active=L[0];bpy.ops.object.bake(type='COMBINED' if grupo!='l' else 'DIFFUSE',pass_filter={'EMIT','DIRECT','INDIRECT','DIFFUSE'} if grupo!='l' else {'DIRECT','INDIRECT'},margin=3 if grupo=='l' else 16,use_clear=True)
        A_=pix(im);y=A_[...,:3].mean(-1)
        if grupo=='l':esc=(.60 if dia else .50)/max(1e-4,float(np.median(y[y>y.max()*.004])));print(nm,modo,'escala',round(esc,4))
        A_[...,:3]*=esc;x=A_[...,:3];A_[...,:3]=np.where(x>1.1,1.1+(x-1.1)/(1+(x-1.1)/.85),x);relleno(A_);im.pixels.foreach_set(A_.ravel());im.update()
        quitar_ruido(im,R_,f'{OUT}/{nm}-{grupo}-{modo}',84 if grupo!='l' else 88);bpy.data.images.remove(im)
def copiar_uv(L,ruta):
    """para rehacer solo la luz: usa el mismo acomodo de textura del modelo ya exportado"""
    antes=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ruta);bpy.context.view_layer.update();N=[o for o in bpy.data.objects if o not in antes];mal=0
    for o in L:
        g=next(q for q in N if q.type=='MESH' and q.name.split('.')[0]==o.name.split('.')[0]);T={};me=g.data;MW=g.matrix_world;mx=lambda q,M:max(max(abs(a) for a in M@v.co) for v in q.vertices);k=mx(o.data,o.matrix_world)/mx(me,MW);k=10 if abs(k-10)<1 else 1
        cl=lambda c,n:tuple(round(v*4) for v in c)+tuple(round(v) for v in n)
        for p in me.polygons:
            n=(MW.to_3x3()@p.normal).normalized()
            for l in p.loop_indices:T[cl((MW@me.vertices[me.loops[l].vertex_index].co)*k,n)]=tuple(me.uv_layers[0].data[l].uv)
        u=o.data.uv_layers[0]
        for p in o.data.polygons:
            n=(o.matrix_world.to_3x3()@p.normal).normalized()
            for l in p.loop_indices:
                q=T.get(cl(o.matrix_world@o.data.vertices[o.data.loops[l].vertex_index].co,n))
                if q:u.data[l].uv=q
                else:mal+=1
    for q in N:bpy.data.objects.remove(q)
    print('UV copiado, sin pareja:',mal,flush=True)
def main():
    for nm in ARG[1:]:
        t0=time.time();reset();random.seed(5);COL.clear();q=tienda() if nm=='tienda' else casa(int(nm[1]));O=q['o'];reducir(O['m'],45000 if nm=='tienda' else 34000 if nm=='c0' else 42000)
        desplegar(O['m'],marg=.0015)
        if 'b' in O:reducir(O['b'],62000);desplegar(O['b'],marg=.0015)
        # paredes, piso y techo comparten una textura de luz
        L=[O['w'],O['f'],O['t']];bpy.ops.object.select_all(action='DESELECT')
        for o in L:
            for u in list(o.data.uv_layers):o.data.uv_layers.remove(u)
            o.data.uv_layers.new(name='UVMap');o.select_set(True)
        bpy.context.view_layer.objects.active=L[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=R(60),island_margin=.006);bpy.ops.object.mode_set(mode='OBJECT')
        if SOLO:copiar_uv(L,f'{OUT}/{nm}.glb')
        for modo in('dia','noche'):hornear_luz(nm,q,modo);print(nm,modo,round(time.time()-t0),flush=True)
        if SOLO:print('LUZ',nm);continue
        if GR: # cambia solo esa pieza dentro del modelo que ya estaba
            o=O[GR];M,t,b=nodes(GR);o.data.materials.clear();o.data.materials.append(M)
            for p in o.data.polygons:p.material_index=0
            o.name='nueva';[bpy.data.objects.remove(v) for v in list(bpy.data.objects) if v!=o];bpy.ops.import_scene.gltf(filepath=os.environ['BASE']);N=[v for v in bpy.data.objects if v.type=='MESH' and v!=o];bpy.data.objects.remove(next(v for v in N if v.name==GR));o.name=GR;N=[v for v in bpy.data.objects if v.type=='MESH' and v!=o];print('piezas',[v.name for v in N])
            for v in N:v.data.transform(v.matrix_world);v.matrix_world=Matrix();v.data.transform(Matrix.Scale(10,4))
            exportar([o,*N],f'{OUT}/{nm}.glb');print('OK',GR);continue
        for k,o in O.items():
            M,t,b=nodes(k);o.data.materials.clear();o.data.materials.append(M)
            for p in o.data.polygons:p.material_index=0
        uvpant2(O['a'],q);[setattr(o,'hide_render',False) for o in O.values()];exportar(list(O.values()),f'{OUT}/{nm}.glb');K=lambda v:round(v/10,3)
        json.dump(dict(W=K(q['W']),D=K(q['D']),H=K(q['H']),p=K(q['p']),v=[[p,K(c),K(w),K(z),K(h)] for p,c,w,z,h in q['v']],c=[[K(a) for a in c] for c in COL],s=[{k:(K(v) if k in 'xyzw' else v) for k,v in d.items()} for d in q.get('slots',[])]),open(f'{OUT}/{nm}.json','w'));print('OK',nm,tris(O['m']),round(time.time()-t0),flush=True)
def uvpant2(o,q):
    me=o.data
    for u in list(me.uv_layers):me.uv_layers.remove(u)
    u=me.uv_layers.new(name='UVMap');P=[v.co for v in me.vertices];eje=1 if q['v'][0][0]=='i' else 0;isl={}
    for l in me.loops:
        c=me.vertices[l.vertex_index].co;w=min(q['v'],key=lambda v:abs(v[1]-c[eje]));k=1.9 if eje else 80/60;h=1.7 if eje else 40/27;z0=(w[3]+w[4]/2-w[4]*h/2) if eje else -5;u.data[l.index].uv=((c[eje]-w[1])/(w[2]*k)+.5,(c.z-z0)/(w[4]*h))
if __name__=='__main__':main()
