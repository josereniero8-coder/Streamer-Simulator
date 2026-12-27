# uso: python pasillo.py salida ver|hornea   (necesita bpy, numpy, pillow y scipy)   -> pasillo con cocina y baño (pas.glb) y el cuarto con la puerta abierta (c0.glb)
# Se hornea todo junto para que la luz pase por las puertas. BASE = c0.glb anterior: de ahí salen los muebles movibles, que no cambian.
# pas.glb: w paredes, s techo, q piso de la cocina, r piso del baño, z azulejo (comparten la luz pas-l), k muebles ya iluminados (pas-k), c metal, g vidrio, e espejo
from cuartos import *
import cuartos as C
MODO=ARG[1];EDIA,ENOCHE=.5922,.7441 # escala de luz del cuarto, para que los muebles movibles sigan iguales
H=25;X0,X1,Y0,Y1=-21,5,-41.4,-91.4;B0,B1,BY=6.4,27,-65;EX=-5;VC=(-65.5,12,11.5,9);PB=-50.5
LAMP=[(-6,-54,H),(-6,-79,H),(16.5,-53,H)]
_soft=soft
def soft(p,s,ma,sq=.5,rot=(0,0,0),sub=3,f=None):
    o=_soft(p,s,ma,sq,rot,sub,f)
    for m in o.modifiers:
        if m.type=='SUBSURF':m.levels=m.render_levels=1
    return o
def esp(n,c,r=.3):
    if n not in kit._m:
        M,t,b=nodes(n);b.inputs['Base Color'].default_value=hx(c);b.inputs['Roughness'].default_value=r;kit._m[n]=M
    return kit._m[n]
MT=lambda:esp('cromo','#b9bdc2');NG=lambda:mat('#1c1d20',.4)
def quad(eje,f,u0,u1,z0,z1,ma,s):
    P=[(u0,z0),(u1,z0),(u1,z1),(u0,z1)];bm=bmesh.new();fa=bm.faces.new([bm.verts.new((u,f,z) if eje=='x' else (f,u,z)) for u,z in P]);bm.normal_update();n=Vector((0,-s,0)) if eje=='x' else Vector((-s,0,0))
    if fa.normal.dot(n)<0:fa.normal_flip()
    return bm_obj(bm,ma,smooth=0)
def moldura(a,b,n,fr,techo=True,zoc=True):
    a,b=Vector((*a,0)),Vector((*b,0));d=b-a;c=(a+b)/2;n=Vector((*n,0));ex=lambda t,h:(abs(d.x)+abs(n.x)*t,abs(d.y)+abs(n.y)*t,h)
    for t,h,z in ([(.16,1.15,.58),(.26,.3,.15),(.2,.1,1.12)] if zoc else [])+([(.75,.22,24.89),(.5,.3,24.66),(.24,.4,24.35)] if techo else []):box(c+n*t/2+Vector((0,0,z)),ex(t,h),fr,.02)
def marco(cx,w,fr,al=21):
    """marco de puerta sobre una pared: local x a lo largo, el cuarto hacia -y"""
    for s in(-1,1):box((cx+s*(w/2+.45),-.12,al/2),(.95,.28,al-.05),fr,.05);box((cx+s*(w/2-.06),.7,al/2),(.12,1.42,al),fr,0)
    box((cx,-.12,al+.45),(w+1.9,.3,.95),fr,.07);box((cx,.7,al-.06),(w-.2,1.42,.12),fr,0);box((cx,-.2,al+1),(w+2.2,.5,.2),fr,.05)
def hoja(w,al,d):
    """hoja de puerta de cinco tableros, de x=0 (bisagra) a x=w, gruesa .5 centrada en y=0"""
    box((w/2,0,al/2),(w,.44,al),d,.03)
    for s in(-1,1):
        for xs in(w*.27,w*.73):
            for zc,h in((16.4,6.4),(10.8,3.2),(4.9,6.8)):
                for q in(-1,1):box((xs+q*1.62,s*.25,zc),(.2,.12,h),d,.05);box((xs,s*.25,zc+q*(h/2-.1)),(3.1,.11,.2),d,.04)
                box((xs,s*.23,zc),(2.5,.08,h-.95),d,.05)
        m=MT();cyl((w-.7,0,10),(w-.7,s*.62,10),.13,m);tube([(w-.7,s*.62,10),(w-1.2,s*.68,10),(w-1.95,s*.64,9.97)],.12,m,smooth=True);cyl((w-.7,s*.2,10),(w-.7,s*.3,10),.34,m)
def tapaz(u,w,z0,z1,v,c,tir=None):
    """puerta de mueble con marco y tablero hundido"""
    h=z1-z0;box((u,v,(z0+z1)/2),(w-.14,.2,h-.14),c,.02);b=.62
    for s in(-1,1):box((u+s*(w/2-.07-b/2),v-.14,(z0+z1)/2),(b,.12,h-.14),c,.035);box((u,v-.14,(z0+z1)/2+s*(h/2-.07-b/2)),(w-.14-b*2,.12,b),c,.035)
    if tir:
        q,x,z,l=tir;m=NG()
        if q=='h':cyl((x-l/2,v-.52,z),(x+l/2,v-.52,z),.09,m);[cyl((x+s*l*.36,v-.15,z),(x+s*l*.36,v-.5,z),.07,m) for s in(-1,1)]
        else:cyl((x,v-.52,z-l/2),(x,v-.52,z+l/2),.09,m);[cyl((x,v-.15,z+s*l*.36),(x,v-.5,z+s*l*.36),.07,m) for s in(-1,1)]
def frasco(x,y,z,r,h,c,t='#b98d5a'):cyl((x,y,z),(x,y,z+h),r,mat(c,.5),.05);cyl((x,y,z+h),(x,y,z+h+.3),r*.92,mat(t,.6),.05)
def planta(x,y,z,k=1,c='#c9704a',se=3):
    lathe([(0,0),(.62*k,0),(.8*k,1.15*k),(.86*k,1.15*k),(.86*k,1.35*k),(.74*k,1.35*k),(.7*k,1.1*k),(0,1.1*k)],mat(c,.8),(x,y,z));g=random.Random(se)
    for i in range(16):
        a=g.uniform(0,6.28);l=g.uniform(1.3,2.5)*k;t=g.uniform(.25,.95);p=Vector((x,y,z+1.1*k));q=p+Vector((math.cos(a)*l*t,math.sin(a)*l*t,l*(1.15-t*.55)));tube([p,(p+q)/2+Vector((0,0,.2*k)),q],.035*k,mat('#4f7a3c',.8),res=1);ball(q,.42*k,mat(g.choice(['#4c8a43','#5f9d4d','#3c7539']),.8),s=(1,.75,.22),rot=(g.uniform(-30,30),g.uniform(-30,30),math.degrees(a)),n=6)
def cocina():
    ba=mat('#7d9488',.55);al=mat('#eeeee9',.5);cn=mat('#3a4640',.8);en=mat('#e4e0d8',.4,bump=.1,bs=9);md=lambda s=1:wood(*dt.OAK,scale=s,axis='Y');ac=mat('#aab0b6',.45);ng=mat('#17181b',.3)
    with at((X0,0,0),(0,0,90)): # x local = y del mundo, el frente mira hacia -y local
        box((-60,-2.75,4.75),(31.9,5.3,7.7),ba,0);box((-60,-2.5,.45),(31.9,4.9,.9),cn,0)
        # cajones, fregadero, lavaplatos, horno, puerta
        for z0,z1 in((.9,3.7),(3.7,6.4),(6.4,8.6)):tapaz(-73,6,z0,z1,-5.5,ba,('h',-73,(z0+z1)/2+.0,2.4))
        for s in(-1,1):tapaz(-65.5+s*2.25,4.5,.9,8.6,-5.5,ba,('v',-65.5+s*.55,6.6,2))
        box((-58,-5.55,4.4),(5.8,.3,6.9),ac,.05);box((-58,-5.6,8.05),(5.8,.34,.95),ng,.04);[cyl((-60+i*.5,-5.75,8.1),(-60+i*.5,-5.82,8.1),.09,mat('#c9ccd0',.5),0) for i in range(4)];box((-56.6,-5.78,8.1),(1.3,.03,.45),mat('#5fd0a0',.5,e=1.2),0);cyl((-60.2,-6.05,7.1),(-55.8,-6.05,7.1),.13,MT());[cyl((-58+s*2,-5.7,7.1),(-58+s*2,-6.0,7.1),.08,MT()) for s in(-1,1)]
        box((-52,-5.55,4.0),(5.8,.3,5.9),ng,.05);box((-52,-5.72,4.1),(4.5,.05,3.5),mat('#2c2623',.3),0);box((-52,-5.55,7.9),(5.8,.34,1.3),ac,.05);cyl((-54.2,-6.05,6.5),(-49.8,-6.05,6.5),.13,MT());[cyl((-52+s*2,-5.7,6.5),(-52+s*2,-6.0,6.5),.08,MT()) for s in(-1,1)]
        for i in range(5):u=-54.2+i*1.1;cyl((u,-5.7,7.9),(u,-6.02,7.9),.27,ng,.03);box((u,-6.05,8.05),(.05,.03,.2),mat('#ffffff'),0)
        box((-52,-5.5,1.0),(5.8,.2,.9),ac,.03);tapaz(-46.5,5,.9,8.6,-5.5,ba,('v',-48.2,6.6,2))
        # encimera en cuatro partes alrededor de la pileta
        box((-72.15,-3.1,8.85),(7.9,6.2,.44),en,0);box((-53.35,-3.1,8.85),(18.9,6.2,.44),en,0);box((-65.5,-.75,8.85),(5.42,1.5,.44),en,0);box((-65.5,-5.65,8.85),(5.42,1.1,.44),en,0)
        for s in(-1,1):box((-65.5+s*2.66,-3.3,7.95),(.12,3.7,1.9),ac,0);box((-65.5,-3.3+s*1.8,7.95),(5.4,.12,1.9),ac,0)
        box((-65.5,-3.3,7.02),(5.4,3.7,.1),ac,0);cyl((-65.5,-3.2,7.07),(-65.5,-3.2,7.13),.42,mat('#6d7278'),.02)
        m=MT();cyl((-65.5,-.8,9.05),(-65.5,-.8,9.4),.3,m);tube([(-65.5,-.8,9.3),(-65.5,-.8,11.2),(-65.5,-1.15,12),(-65.5,-1.9,12.2),(-65.5,-2.6,11.9),(-65.5,-2.75,11.2)],.15,m,smooth=True);tube([(-65.2,-.8,9.7),(-64.3,-.9,10.1)],.09,m)
        # hornalla
        box((-52,-3.1,9.12),(5.6,4.7,.12),mat('#121316',.25),.03)
        for a,b,r in((-53.4,-2.0,.75),(-50.6,-2.0,.6),(-53.4,-4.2,.6),(-50.6,-4.2,.8)):
            cyl((a,b,9.18),(a,b,9.36),r*.6,mat('#2a2b2f',.6),.03);[box((a,b,9.5),(r*2.3,.13,.14),ng,0,rot=(0,0,g)) for g in(0,90)];ring((a,b,9.44),r,.07,ng,rot=(0,0,0))
        # olla con tapa, y una sartén
        cyl((-50.6,-4.2,9.58),(-50.6,-4.2,11.1),1.05,mat('#b2422f',.4),.08);cyl((-50.6,-4.2,11.1),(-50.6,-4.2,11.28),1.1,mat('#9c3727',.4),.06);ball((-50.6,-4.2,11.5),.2,ng,n=8);[ring((-50.6+s*1.15,-4.2,10.6),.26,.08,mat('#9c3727',.4),rot=(0,0,0)) for s in(-1,1)]
        lathe([(0,0),(.8,0),(1.0,.4),(.95,.4),(.76,.06),(0,.06)],ng,(-53.4,-2.0,9.58));box((-54.9,-2.7,9.95),(1.7,.24,.12),ng,.04,rot=(0,0,25))
        # campana
        box((-52,-2.35,16.1),(5.9,4.6,.5),ac,.05);poly([(-2.9,0),(2.9,0),(1.3,1.9),(-1.3,1.9)],3.6,ac,(-52,-1.9,16.35),bev=.04);box((-52,-1.35,21.3),(2.5,2.6,6.3),ac,.04);box((-52,-2.4,15.83),(3,1.2,.05),mat('#fff0d4',e=5),0)
        # alacenas
        for u,w,t in((-46.5,5,-48.2),(-57,3.9,-55.7)):box((u,-1.6,18.9),(w,3.1,8),al,0);tapaz(u,w,14.9,22.9,-3.25,al,('v',t,16.3,1.6));box((u,-1.6,14.8),(w,3.0,.12),md(),0)
        box((-46.5,-1.75,22.98),(5.1,3.4,.18),al,.04);box((-57,-1.75,22.98),(4.0,3.4,.18),al,.04)
        # repisas abiertas junto a la heladera
        for z in(14.6,18.2):
            box((-74.2,-1.3,z),(3.6,2.5,.28),md(1.3),.04);[box((-74.2+s*1.3,-1.1,z-.5),(.16,1.9,.16),NG(),0) for s in(-1,1)]
        for i,(c,h) in enumerate((('#d8a24a',1.7),('#8c4a32',1.4),('#dcd2bd',1.9),('#5d7a4a',1.3))):frasco(-75.5+i*.88,-1.25,14.75,.36,h,c)
        for i in range(3):lathe([(0,0),(.4,0),(.44,.9),(.38,.9),(.35,.08),(0,.08)],mat(['#e8e4da','#7fa0b8','#d98a5a'][i],.5),(-75.4+i*1.1,-1.3,18.35));ring((-75.4+i*1.1+.05,-1.75,18.8),.22,.05,mat(['#e8e4da','#7fa0b8','#d98a5a'][i],.5),rot=(0,90,0))
        # sobre la encimera
        lathe([(0,0),(.85,0),(.95,.2),(.8,1.6),(.55,1.95),(0,2.05)],MT(),(-46.2,-2.4,9.1));tube([(-47,-2.4,9.6),(-47.6,-2.4,10.2),(-47.4,-2.4,10.9),(-46.7,-2.4,11)],.1,ng,smooth=True);cyl((-46.2,-2.4,11.1),(-46.2,-2.4,11.35),.18,ng)
        soft((-57.2,-2.3,10.05),(2.9,1.7,1.9),mat('#d9d4c8',.4),.2);[box((-57.2,-2.3+s*.32,11.0),(2.1,.3,.05),mat('#26221f'),0) for s in(-1,1)];box((-55.68,-2.3,10.3),(.12,.4,.25),ng,.03)
        box((-60.4,-.9,11.0),(2.2,.22,3.2),wood(*dt.OAK2,axis='Z'),.12,rot=(-9,0,0));box((-61.6,-.7,10.6),(1.8,.2,2.6),wood('#6f4526','#8f5f39','#a8754a',axis='Z'),.12,rot=(-7,0,0))
        with at((-71.6,-2.2,9.1),(0,0,-8)): # tostada, cuchillos
            box((0,0,1.0),(1.3,1.5,2),wood(*dt.OAK2,axis='Z'),.1,rot=(-12,0,0));[box((-.4+i*.27,-.1,2.4),(.14,.3,1.0),ng,.03,rot=(-12,0,0)) for i in range(4)]
        lathe([(0,0),(.7,0),(1.35,.75),(1.3,.8),(.65,.1),(0,.1)],wood(*dt.OAK),(-74.2,-3.6,9.1));[ball((-74.2+a,-3.6+b,9.75),.45,mat(c,.6),n=10) for a,b,c in((-.45,.2,'#d4452f'),(.45,.25,'#e8a02c'),(.05,-.45,'#7fae3a'),(0,.1,'#e8a02c'))]
        [cyl((-62.2+.0,-.9-i*0,9.1),(-62.2,-.9,10.6),.28,mat('#8fc5a4',.3),.06) for i in range(1)];cyl((-62.2,-.9,10.6),(-62.2,-.9,11.0),.1,mat('#ffffff'));box((-68.8,-2.4,9.18),(1.0,.6,.24),mat('#f2c12e',.9),.06);box((-68.8,-2.4,9.34),(1.0,.6,.1),mat('#3f7a4a',.95),.03)
        # colgados: barra con utensilios
        cyl((-58.6,-.35,14.2),(-55.4,-.35,14.2),.08,NG())
        for i,(c,h) in enumerate((('#8f5f39',2.0),('#1d1e21',2.2),('#b98d5a',1.9),('#1d1e21',2.1))):
            u=-58.4+i*.85;cyl((u,-.45,14.15),(u,-.45,14.15-h),.075,mat(c,.5));z=14.15-h
            if i==0:soft((u,-.45,z-.35),(.55,.16,.9),mat(c,.6),.5)
            elif i==1:ball((u,-.62,z-.2),.36,mat(c,.4),s=(1,.8,.8),n=8)
            elif i==2:box((u,-.45,z-.45),(.62,.09,1.1),mat(c,.6),.04)
            else:[tube([(u,-.45,z+.05),(u+k*.3,-.45,z-.5),(u,-.45,z-1.0)],.03,mat('#9aa0a6',.4),smooth=True,res=1) for k in(-1,-.4,.4,1)]
        # ventana: alféizar con macetas
        planta(-69.4,.35,11.75,.72,'#c9704a',3);planta(-61.9,.35,11.75,.66,'#e4e0d6',8)
        # heladera
        g=mat('#cfd3d7',.4);g2=mat('#d9dce0',.4);n_=mat('#43474d',.6)
        box((-79.7,-3.0,9.3),(6.7,5.6,17.9),g,.12);box((-79.7,-3,.3),(6.4,5.4,.6),n_,0);box((-79.7,-5.98,13.1),(6.6,.42,10.2),g2,.14);box((-79.7,-5.98,4.2),(6.6,.42,7.3),g2,.14);[cyl((-77.2,-6.5,z-l/2),(-77.2,-6.5,z+l/2),.13,MT()) for z,l in((11.6,4.2),(5.6,3.2))];[cyl((-77.2,-6.1,z),(-77.2,-6.5,z),.09,MT()) for z in(9.9,13.3,4.4,6.8)]
        for a,z,w,h,c,r in((-80.8,14.6,1.5,1.9,'#fff2b0',4),(-79,15.4,1.3,1.3,'#ff9d8a',-6),(-80.4,12.2,1.9,1.4,'#a9d4ee',2)):box((a,-6.21,z),(w,.03,h),mat(c,.9),0,rot=(0,r,0));ball((a,-6.24,z+h/2-.18),.17,mat('#d8232f',.5),n=8);[box((a,-6.23,z+.1-i*.3),(w*.65,.01,.05),mat('#5a5a5a'),0,rot=(0,r,0)) for i in range(3)]
        box((-81.2,-3,19.5),(2.6,3.4,2.4),wood('#a87a48','#c49a66','#d6b07c'),.05);box((-78.4,-2.6,19.2),(1.9,.7,1.9+.0),mat('#d8502f',.7),.02);box((-78.3,-3.5,19.45),(1.9,.7,2.4),mat('#3b6fb0',.7),.02)
def ventanac(fr):
    c,wd,z,h=VC;X=21
    dt.ventana0(X,c,wd,z,h,fr)
    # visillo corto
    cu=dt.tela('#f1ece0','#e6dfd0',60,.5);cyl((-X+.7,c-wd/2-.9,z+h+.9),(-X+.7,c+wd/2+.9,z+h+.9),.11,mat('#3d4148',.4))
    def f(a,b):u=a*pi*2*17;return Vector((-X+.7+math.sin(u+fb2(a,b))*.16,c-wd/2-.6+(wd+1.2)*a,z+h+.8-2.6*b+(.08*math.sin(a*pi*20) if b>.95 else 0)))
    dt.malla(130,6,f,cu,.05)
fb2=lambda a,b:dt.fb((a*6,b,2),2)*1.2
def derecha(fr):
    """lado de enfrente: mesa angosta, percheros, zapatos"""
    ng=mat('#1d1e21',.5);w=wood(*dt.OAK,axis='Y');w2=wood(*dt.OAK2,axis='Z')
    with at((X1,0,0),(0,0,-90)): # x local = -y del mundo
        u=68;box((u,-2.05,10.3),(11,4.0,.45),wood(*dt.OAK,scale=.9,axis='Y'),.08);[tube([(u+s*4.7,-3.6,.05),(u+s*4.7,-3.6,10.1),(u+s*4.7,-.4,10.1),(u+s*4.7,-.4,.05)],.16,NG(),res=2) for s in(-1,1)];tube([(u-4.7,-.4,2.6),(u+4.7,-.4,2.6)],.12,NG(),res=2)
        for s in(-1,1): # taburetes, metidos bajo la mesa
            x=u+s*2.5;y=-3.6;cyl((x,y,6.7),(x,y,7.1),1.55,w,.12)
            for a in range(4):t=pi/4+a*pi/2;tube([(x+math.cos(t)*1.0,y+math.sin(t)*1.0,6.7),(x+math.cos(t)*1.55,y+math.sin(t)*1.55,.05)],.13,NG(),res=2)
            ring((x,y,2.4),1.32,.08,NG(),rot=(0,0,0))
        # sobre la mesa: taza, revista, florero
        lathe([(0,0),(.36,0),(.42,.85),(.36,.85),(.32,.08),(0,.08)],mat('#d98a5a',.5),(u-2.6,-2.6,10.53));box((u+2.4,-2.3,10.6),(2.2,1.6,.12),mat('#4d86b8',.6),0,rot=(0,0,12));box((u+2.4,-2.3,10.68),(1.4,.35,.01),mat('#ffffff'),0,rot=(0,0,12))
        planta(u-.2,-1.1,10.53,.85,'#e8e4da',11)
        # cuadros y reloj
        for a,z,c1,c2,wd,hh in((u-2.9,17.2,'#e8b98a','#c9583f',3.6,4.8),(u+2.9,17.6,'#b9d0c4','#3f6f62',3.6,4.8)):
            box((a,-.14,z),(wd,.26,hh),ng,.04);box((a,-.29,z),(wd-.45,.04,hh-.45),mat('#f4f1ea',.8),0);box((a,-.32,z-.2),(wd-1.2,.02,hh-1.5),mat(c1,.8),0);cyl((a-.1,-.33,z+.35),(a-.1,-.35,z+.35),.75,mat('#f7e3b0',.8),0);poly([(-1.15,-1.6),(1.15,-1.6),(1.15,-.4),(.4,.15),(-.3,-.6),(-1.15,-.1)],.02,mat(c2,.8),(a,-.36,z-.2),bev=0)
        # llaves de luz, portero eléctrico
        for a in(59.6,87.6):box((a,-.06,11.2),(.82,.12,1.2),mat('#f6f5f1',.4),.04);box((a,-.14,11.2),(.4,.06,.62),mat('#ffffff',.4),.03,rot=(5,0,0))
        box((89.2,-.25,14.4),(1.1,.5,2.3),mat('#f2f2ef',.4),.1);box((89.2,-.52,15),(.75,.04,.7),mat('#22303c',.3),0);[cyl((89.0+i*.22,-.5,13.9),(89.0+i*.22,-.54,13.9),.07,mat('#9aa0a6'),0) for i in range(3)]
        # perchero con abrigo y mochila, banco para zapatos
        box((81,-.2,17.5),(9,.4,1.2),w,.06);[ (cyl((77.6+i*1.7,-.4,17.4),(77.6+i*1.7,-1.0,17.55),.1,NG()),ball((77.6+i*1.7,-1.05,17.58),.17,NG(),n=8)) for i in range(5)]
        ab=dt.tela('#4a5a72','#3d4c62',50,.6)
        def ropa(a,b):
            t=a*2*pi;r=.62+.75*min(1,b*2.4)+.25*b;return Vector((77.8+math.cos(t)*r*1.25+dt.fb((a*3,b*2,1),2)*.16,-1.0-.62*(math.sin(t)*.72*min(1.0,r))+math.cos(t*7)*.07*b,17.3-9.3*b+(-.5*abs(math.cos(t)) if b<.2 else 0)))
        dt.malla(44,16,ropa,ab,.12);[tube([(77.8+s*1.15,-1.0,16.2),(77.8+s*1.75,-1.05,13.5),(77.8+s*1.6,-1.15,10.4)],.42,ab,smooth=True,res=3) for s in(-1,1)]
        soft((82.7,-1.05,13.6),(2.7,1.4,3.7),mat('#b5532e',.9,bump=.3,bs=40),.3);soft((82.7,-1.75,12.8),(1.9,.6,1.7),mat('#a24927',.9,bump=.3,bs=40),.3);tube([(82.1,-.9,15.3),(82.7,-1.0,17.1),(83.3,-.9,15.3)],.12,mat('#7a3318',.9),smooth=True,res=2);box((82.7,-2.03,13.1),(1.5,.05,.07),ng,0)
        box((81,-1.6,4.2),(9.4,3.0,.45),w,.06);[box((81+s*4.4,-1.6,2.1),(.4,2.9,4.1),w2,.04) for s in(-1,1)];box((81,-1.6,1.7),(8.4,2.8,.25),w,.02)
        for i,(c,s_) in enumerate((('#e9e9e6','#c9c9c4'),('#2b2d33','#f2f2ef'),('#a03a2c','#efe9dd'))): # pares de zapatos
            for q in(-.5,.5):
                x=78.3+i*2.6+q*1.0;soft((x,-1.75,2.35),(.8,2.2,.75),mat(c,.8),.35,f=lambda a,b,z_:(a,b,z_*(1 if b>-.1 else .62)+(0 if b>-.1 else -.1)));box((x,-1.75,2.0),(.84,2.3,.2),mat(s_,.7),.05)
        soft((81,-1.6,4.75),(8.8,2.7,.7),dt.tela('#c9b48e','#b9a27a',50,.5),.15)
        # tacho
        lathe([(0,0),(1.15,0),(1.35,4.2),(1.25,4.25),(0,4.3)],mat('#8b9096',.4),(59.6,-1.7,0));cyl((59.6,-1.7,4.2),(59.6,-1.7,4.55),1.4,mat('#2b2d31',.5),.1)
    # alfombra larga y felpudo
    a=mat('#b4573f',.95,bump=.4,bs=60);b=mat('#e6d9bf',.95,bump=.4,bs=60);n=mat('#3d5560',.95,bump=.4,bs=60)
    box((-8.6,-65,.06),(6.4,25,.12),b,.03);box((-8.6,-65,.075),(5.6,24.2,.12),a,0)
    for i in range(11):y=-75.5+i*2.1;poly([(-1.9,0),(0,.8),(1.9,0),(0,-.8)],.02,b,(-8.6,y,.145),rot=(0,0,0),bev=0);poly([(-1.1,0),(0,.42),(1.1,0),(0,-.42)],.02,n,(-8.6,y,.16),rot=(0,0,0),bev=0)
    for s in(-1,1):[tube([(-11.7+i*.42,-65+s*12.5,.05),(-11.7+i*.42+.05,-65+s*13.05,.04)],.05,b,res=1) for i in range(16)]
    box((EX,-87.9,.1),(8,4.6,.2),mat('#5a4a38',.98,bump=.8,bs=90),.05);box((EX,-87.9,.12),(7.2,3.8,.2),mat('#6d5b45',.98,bump=.8,bs=90),0)
def puertas(fr):
    d=mat('#ece6d8',.5)
    with at((0,Y0,0),(0,0,0)):marco(-9,9,fr)
    with at((-9+4.42,Y0-.42,0),(0,0,0)):hoja(8.75,20.85,d) # cuarto, abierta contra la pared
    with at((X1,0,0),(0,0,-90)):marco(-PB,9,fr)
    with at((B0+.42,PB-4.42,0),(0,0,-90)):hoja(8.75,20.85,d) # baño
    with at((B0,0,0),(0,0,90)):box((PB,-.12,21.45),(10.9,.3,.95),fr,.07);[box((PB+s*4.95,-.12,10.45),(.95,.28,20.9),fr,.05) for s in(-1,1)]
    # umbrales de madera
    u=wood('#6f4c2c','#8a6238','#a2794a');box((-9,-40.7,.03),(8.9,1.42,.1),u,0);u2=wood('#6f4c2c','#8a6238','#a2794a',axis='Y');box((5.7,PB,.03),(1.42,8.9,.1),u2,0)
    # puerta de salida: maciza, con cerradura y mirilla
    r=mat('#7c3b2a',.45);y=Y1
    for s in(-1,1):box((EX+s*4.75,y+.1,10.45),(.95,.30,20.9),fr,.05);box((EX+s*4.45,y+.2,10.6),(.25,.36,21),fr,.05)
    box((EX,y+.1,21.4),(10.5,.32,.95),fr,.07);box((EX,y+.14,21.95),(10.9,.5,.2),fr,.05);box((EX,y-.32,10.45),(8.75,.5,20.9),r,.03)
    for zc,h in((15.9,8),(5.6,8.4)):
        for q in(-1,1):box((EX+q*3.1,y-.03,zc),(.26,.16,h),r,.05);box((EX,y-.03,zc+q*(h/2-.13)),(6.4,.16,.26),r,.05)
        box((EX,y-.05,zc),(5.2,.1,h-1.2),r,.05)
    m=MT();x=EX-3.7;box((x,y-.02,10),(.7,.1,2.6),m,.05);cyl((x,y,10.4),(x,y+.45,10.4),.16,m);tube([(x,y+.45,10.4),(x+.5,y+.5,10.4),(x+1.35,y+.46,10.36)],.13,m,smooth=True);cyl((x,y,12.6),(x,y+.16,12.6),.42,m);cyl((x,y+.1,9.2),(x,y+.12,9.2),.1,mat('#15120f'),0);cyl((EX,y-.02,15.6),(EX,y+.08,15.6),.2,m);tube([(x-.1,y+.1,13.8),(x+.8,y+.16,13.7),(x+1.5,y+.12,13.8)],.05,m,res=1)
    for z in(2.6,10.4,18.4):cyl((EX+4.42,y+.02,z-.45),(EX+4.42,y+.02,z+.45),.12,m)
def bano(fr):
    bl=mat('#f2f3f2',.3);gr=mat('#c9cdd0',.4);w=wood(*dt.OAK,axis='Y');w2=wood(*dt.OAK2,axis='Z');m=MT();ng=mat('#1d1e21',.5)
    # mueble con lavabo, frente a la puerta
    with at((B1,-50.2,0),(0,0,-90)):
        box((0,-2.4,5.7),(9,4.6,5.2),w,.05);[box((s*2.2,-4.78,5.7),(4.2,.2,4.9),wood(*dt.OAK2,scale=1.3,axis='Y'),.05) for s in(-1,1)];[cyl((s*.5,-5.15,5.2),(s*.5,-5.15,7.2),.09,NG()) for s in(-1,1)];[cyl((s*.5,-4.85,z),(s*.5,-5.15,z),.06,NG()) for s in(-1,1) for z in(5.5,6.9)]
        box((0,-2.5,8.5),(9.4,5,.4),mat('#e9e6df',.4),.06)
        lathe([(0,.18),(1.0,.2),(1.6,.75),(1.78,1.25),(1.9,1.25),(1.75,.6),(1.1,0),(0,0)],bl,(0,-2.7,8.7));cyl((0,-2.7,8.9),(0,-2.7,8.94),.25,m)
        cyl((0,-.55,8.7),(0,-.55,11),.2,m);tube([(0,-.55,10.9),(0,-1.2,11.1),(0,-2.0,10.75)],.14,m,smooth=True);tube([(0,-.55,11),(0,-.45,11.5)],.08,m)
        cyl((-3.3,-1.4,8.7),(-3.3,-1.4,9.8),.4,mat('#8fb6c4',.4),.05);[tube([(-3.35+s*.1,-1.4,9),(-3.35+s*.45,-1.35,11)],.07,mat(c,.5),res=1) for s,c in((-1,'#e8604a'),(1,'#3f8fd0'))]
        cyl((3.1,-1.5,8.7),(3.1,-1.5,10),.36,mat('#d9b98c',.4),.05);cyl((3.1,-1.5,10),(3.1,-1.5,10.5),.09,ng);tube([(3.1,-1.5,10.5),(3.1,-2,10.5)],.08,ng,res=1);planta(4.0,-3.3,8.7,.5,'#e4e0d6',5)
        # espejo con borde de luz
        box((0,-.12,15.6),(8.4,.2,8.0),mat('#fff4de',e=2.2),.05);box((0,-.25,15.6),(8,.16,7.6),mat('#9fb0b8',.3),0);quad('x',-.36,-3.95,3.95,11.85,19.35,esp('espejo','#aab6bc'),1)
    # inodoro, contra la pared del fondo
    with at((12.6,BY,0),(0,0,180)):
        soft((0,-1.0,5.9),(3.9,1.9,3.9),bl,.12);box((0,-1.02,7.95),(4.1,2.1,.3),bl,.1);cyl((0,-1.0,8.1),(0,-1.0,8.2),.38,m)
        with at((0,-3.9,0),(0,0,0),(1,1.32,1)):
            lathe([(0,0),(1.15,0),(1.2,.3),(1.0,1.2),(1.15,2.4),(1.75,3.5),(1.85,3.95),(1.45,3.95),(1.2,3.2),(.5,2.5),(0,2.45)],bl);ring((0,0,4.08),1.6,.24,bl,rot=(0,0,0),s=(1,1,.55))
        with at((0,-2.05,4.25),(-80,0,0)):poly([(math.cos(a)*1.8,2.3+math.sin(a)*2.3) for a in[i/28*2*pi for i in range(28)]],.22,bl,bev=.06)
        cyl((-3.9,-1.0,0),(-3.9,-1.0,1.3),.5,bl,.08);cyl((-3.9,-1.0,1.3),(-3.9,-1.0,3.9),.09,m)
        box((3.4,-.2,7.4),(1.5,.3,.3),m,.05);cyl((2.8,-.7,7.2),(4.0,-.7,7.2),.55,mat('#fbfaf6',.95),.05);cyl((2.6,-.7,7.2),(4.2,-.7,7.2),.08,m)
        box((0,-.6,14.5),(6,1.5,.28),wood(*dt.OAK),.04);[soft((-1.6,-.65,14.95+i*.62),(2.3,1.3,.62),dt.tela(c,None,60,.5),.25) for i,c in enumerate(('#d98a5a','#f1ece0','#7d9488'))];planta(1.6,-.65,14.65,.62,'#c9704a',7)
    # ducha en la esquina
    x0,x1,y0,y1=17.6,27,BY,-56.2;cx,cy=(x0+x1)/2,(y0+y1)/2
    box((cx,cy,.3),(x1-x0,y1-y0,.6),bl,.08);box((cx,cy,.58),(x1-x0-1,y1-y0-1,.1),mat('#e4e6e6',.5),.03);cyl((cx,cy,.62),(cx,cy,.68),.5,m)
    for a,b in(((x0+.1,y0+.1),(x0+.1,y1-.1)),((x0+.1,y1-.1),(x1-.1,y1-.1))):
        for z in(.72,20):box(((a[0]+b[0])/2,(a[1]+b[1])/2,z),(abs(a[0]-b[0])+.24,abs(a[1]-b[1])+.24,.22),m,0)
    for p in((x0+.1,y1-.1),(x0+.1,y0+.15),(x1-.15,y1-.1),(x0+4.7,y1-.1)):box((*p,10.4),(.2,.2,19.4),m,0)
    vd=esp('vidrio','#ffffff');box((x0+.1,cy,10.4),(.08,y1-y0-.4,19.2),vd,0);box((cx,y1-.1,10.4),(x1-x0-.4,.08,19.2),vd,0);cyl((x0+5.3,y1+.25,8.6),(x0+5.3,y1+.25,11.6),.12,m);[cyl((x0+5.3,y1-.1,z),(x0+5.3,y1+.25,z),.08,m) for z in(9,11.2)]
    tube([(x1-.3,cy,8.5),(x1-.3,cy,20.6),(x1-.9,cy,21.3),(x1-3.2,cy,21.3)],.16,m,smooth=False);cyl((x1-3.2,cy,20.7),(x1-3.2,cy,21.1),1.35,m,.05);cyl((x1-.45,cy-1.3,10.4),(x1-.45,cy+1.3,10.4),.28,m);tube([(x1-.6,cy+.8,10.2),(x1-1.2,cy+1.6,7),(x1-1.0,cy+1.8,10),(x1-.8,cy+1.4,14.6)],.08,m,smooth=True,res=2)
    for z in(10.6,13.4):box((x1-1.0,y0+1.0,z),(1.9,1.9,.12),m,.03)
    for i,(c,z,h) in enumerate((('#3f7fa8',10.7,1.9),('#e8a03c',10.7,1.5),('#7fae6a',13.5,1.8))):cyl((x1-1.4+i%2*.75,y0+.8+i%2*.4,z),(x1-1.4+i%2*.75,y0+.8+i%2*.4,z+h),.32,mat(c,.4),.06)
    # lavarropas, canasto y toallero junto a la pared del cuarto
    with at((14.8,Y0,0),(0,0,0)):
        box((0,-3.05,4.4),(6,5.8,8.5),bl,.12);box((0,-5.98,7.75),(5.8,.08,1.4),gr,.02);box((-1.7,-6.04,7.75),(1.9,.05,.8),bl,.02);cyl((.4,-6.0,7.75),(.4,-6.3,7.75),.42,gr,.05);box((1.95,-6.04,7.8),(1.2,.04,.5),mat('#1c3a4a',.3,e=.4),0)
        ring((0,-6.02,3.9),2.0,.26,gr);cyl((0,-5.9,3.9),(0,-6.02,3.9),1.8,mat('#2a3238',.3),0);lathe([(0,.5),(1.1,.42),(1.75,0)],mat('#46525a',.3),(0,-6.02,3.9),rot=(90,0,0))
        lathe([(0,0),(1.6,0),(1.9,2.6),(1.75,2.6),(1.5,.2),(0,.2)],mat('#c9a676',.95,bump=.8,bs=30),(-.9,-3,8.65));soft((-.9,-3,10.9),(2.9,2.7,1.3),dt.tela('#f1ece0','#d9e2e6',40,.6),.5);cyl((2,-2.6,8.65),(2,-2.6,10.9),.55,mat('#4d8fd0',.5),.12);cyl((2,-2.6,10.9),(2,-2.6,11.3),.34,mat('#f2f2ef',.5),.05)
    with at((22.6,Y0,0),(0,0,0)):
        for i in range(8):cyl((-2.4,-.7,3.4+i*1.6),(2.4,-.7,3.4+i*1.6),.13,m)
        for s in(-1,1):cyl((s*2.4,-.7,2.6),(s*2.4,-.7,15.6),.17,m);[cyl((s*2.4,-.02,z),(s*2.4,-.7,z),.1,m) for z in(3.4,14.6)]
        tt=dt.tela('#d98a5a','#c97a4a',60,.7)
        def to(a,b):
            t=b*2-1;y=-.7-(.24 if t>0 else -.22)*min(1,abs(t)*9);return Vector((-1.9+3.8*a,y+dt.fb((a*3,b*4,3),2)*.07,14.8+.14-abs(t)*(6.4 if t>0 else 5.2)))
        dt.malla(16,40,to,tt,.1)
    # alfombra de baño, canasta de ropa, rejilla
    box((21.2,-50.2,.14),(4.4,7,.28),dt.tela('#7d9488','#6f867a',45,.9),.12);box((16.5,BY+.06,22.3),(2.2,.12,1.6),bl,.03);[box((16.5,BY+.14,21.8+i*.25),(1.8,.05,.09),gr,0) for i in range(5)]
def luces():
    for x,y,z in LAMP:
        cyl((x,y,z-.35),(x,y,z),2.0,mat('#e9e7e1',.5),.06);lathe([(0,-.62),(1.1,-.55),(1.85,-.3),(2.05,.1)],mat('#fff3dc',e=5),(x,y,z-.45));ring((x,y,z-.38),2.1,.1,mat('#b08a45',.4),rot=(0,0,0))
def separa(f):
    """junta lo que crea f en mallas según su material: k con luz pintada, c metal, g vidrio, e espejo"""
    A=set(bpy.context.scene.objects);f();bpy.context.view_layer.update();G={}
    for o in set(bpy.context.scene.objects)-A:
        if o.type not in('MESH','CURVE','FONT'):continue
        n=o.data.materials[0].name if o.data.materials else '';G.setdefault('c' if n.startswith('cromo') else 'g' if n.startswith('vidrio') else 'e' if n.startswith('espejo') else 'k',[]).append(o)
    R_={k:unir(L,k) for k,L in G.items()}
    for L in G.values():[bpy.data.objects.remove(o) for o in L]
    return R_
def casco():
    wh=mat('#d8d3c6',.9);tj=mat('#e6e8e6',.5);O={}
    O['w']=tomar(lambda:(pared('x',X0,X1,H,Y0,[(-9,9,0,21)],wh,g=.01),pared('x',X0,X1,H,Y1,[(EX,9,0,21)],wh,s=-1),pared('y',Y1,Y0,H,X0,[VC],wh,s=-1),pared('y',Y1,Y0,H,X1,[(PB,9,0,21)],wh)),'w')
    O['z']=tomar(lambda:(pared('x',B0,B1,H,Y0,[],tj),pared('x',B0,B1,H,BY,[],tj,s=-1),pared('y',BY,Y0,H,B0,[(PB,9,0,21)],tj,s=-1,g=.01),pared('y',BY,Y0,H,B1,[],tj),quad('y',X0+.06,-76,-44,9.05,11.2,tj,-1),quad('y',X0+.06,-58.7,-44,11.2,14.8,tj,-1),quad('y',X0+.06,-54.95,-49.05,14.8,20.5,tj,-1),quad('y',X0+.06,-76,-72.4,11.2,20.5,tj,-1)),'z')
    O['s']=tomar(lambda:(box(((X0+X1)/2,(Y0+Y1)/2,H+.1),(X1-X0,Y0-Y1,.2),mat('#dcdcdc',.9),0),box(((B0+B1)/2,(Y0+BY)/2,H+.1),(B1-B0,Y0-BY,.2),mat('#dcdcdc',.9),0)),'s')
    O['q']=tomar(lambda:box(((X0+X1)/2,(Y0+Y1)/2,-.1),(X1-X0,Y0-Y1,.2),mat('#b9b2a6',.6),0),'q');O['r']=tomar(lambda:box(((B0+B1)/2,(Y0+BY)/2,-.1),(B1-B0,Y0-BY,.2),mat('#8f9ea2',.6),0),'r')
    return O
def dentro():
    fr=mat('#f1f1ee',.5)
    for a,b,n,z in(((X0,Y1),(X0,-83.4),(1,0),1),((X0,-83.4),(X0,Y0),(1,0),0),((X1,Y0),(X1,-45.1),(-1,0),1),((X1,-55.9),(X1,Y1),(-1,0),1),((X0,Y0),(-14.5,Y0),(0,-1),1),((-3.5,Y0),(X1,Y0),(0,-1),1),((X0,Y1),(EX-5.4,Y1),(0,1),1),((EX+5.4,Y1),(X1,Y1),(0,1),1),((X1,-45.1),(X1,-55.9),(-1,0),2),((-14.5,Y0),(-3.5,Y0),(0,-1),2),((EX-5.4,Y1),(EX+5.4,Y1),(0,1),2)):moldura(a,b,n,fr,zoc=z==1)
    cocina();ventanac(fr);derecha(fr);puertas(fr);bano(fr);luces()
TOP_=[]
def topes():
    T=lambda x0,x1,y0,y1:TOP_.append([round(v/10,3) for v in(x0,x1,-y1,-y0)])
    T(X0,-14.9,-83.2,-44);T(.7,X1,-73.6,-62.4);T(1.2,5,-62,-57.6);T(1.9,5,-86,-76);T(22,27,-54.9,-45.5);T(17.5,27,-65,-56);T(10.4,14.8,-65,-58.8);T(11.7,17.9,-47.4,-41.4);T(20,25.2,-42.6,-41.4);T(8.2,9.4,-65,-63.5)
def lampara_(x,y,z,e,c=(1,.80,.56),r=1.6):
    l=bpy.data.lights.new('b','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('b',l);bpy.context.scene.collection.objects.link(o);o.location=(x,y,z)
def alumbra(q,modo,sol=False):
    s=bpy.context.scene;dia=modo=='dia'
    for o in list(s.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o)
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0;W,D=q['W'],q['D'];A=W*D
    for c,wd,z,h in(q['v'][0][1:],VC):area((-W/2-1.2,c,z+h/2),(0,c,z+h/2-(3 if dia else 0)),wd,wd*h*(95 if dia else 5),'#eaf1ff' if dia else '#6f86d8',sy=h)
    for x,y,z in q['lamp']:lampara_(x,y,z,A*(.55 if dia else 6.2))
    area((0,-D*.55,H-1),(0,-D*.55,0),min(W,D)*.6,A*(3.2 if dia else .9),'#fff6ea' if dia else '#ffd9a8')
    AC=(X1-X0)*(Y0-Y1);AB=(B1-B0)*(Y0-BY)
    for i,(x,y,z) in enumerate(LAMP):lampara_(x,y,z-2.6,(AC/2*(.9 if dia else 5.2)) if i<2 else AB*(4.6 if dia else 6.4),(1,.84,.64) if i<2 else (1,.93,.82))
    area(((X0+X1)/2+2,-66,H-1),((X0+X1)/2+2,-66,0),14,AC*(3.0 if dia else .8),'#fff6ea' if dia else '#ffd9a8',sy=40)
    area((16,-53,H-1),(16,-53,0),13,AB*(2.4 if dia else .9),'#fffaf2')
    if sol:
        l=bpy.data.lights.new('s','SUN');l.energy=9;l.angle=.02;l.color=(1,.87,.66);o=bpy.data.objects.new('s',l);s.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((1,.22,-.52)).to_track_quat('-Z','Y')
def ajusta(spp,th):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=th;s.cycles.samples=spp;s.cycles.use_denoising=False;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=5;s.cycles.sample_clamp_indirect=8
def pasada(L,R_,**k):
    im=bpy.data.images.new('p',R_,R_,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color'
    for o in L:
        for sl in o.material_slots:
            t=sl.material.node_tree;n=t.nodes.get('HORNO') or t.nodes.new('ShaderNodeTexImage');n.name='HORNO';n.image=im;t.nodes.active=n
    bpy.ops.object.bake(margin=0,use_clear=True,**k);a=pix(im)[...,:3].copy();bpy.data.images.remove(im);return a
def rellena(X,val,n):
    """extiende el color de cada isla hacia afuera"""
    m=~val
    for _ in range(n):
        v=(~m).astype(np.float32);q=np.zeros_like(X);c=np.zeros(m.shape,np.float32)
        for d in((1,0),(-1,0),(0,1),(0,-1)):w=np.roll(v,d,(0,1));q+=np.roll(X,d,(0,1))*w[...,None];c+=w
        k=m&(c>0);X[k]=q[k]/c[k][:,None];m=m&~k
    return X
def suaviza(X):
    """quitador de ruido de Cycles sobre la imagen: deja perfectas las superficies grandes"""
    n=X.shape[0];im=bpy.data.images.new('q',n,n,alpha=False,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';a=np.ones((n,n,4),np.float32);a[...,:3]=X;im.pixels.foreach_set(a.ravel());im.update()
    g=bpy.data.scenes.new('d');bpy.context.window.scene=g;me=bpy.data.meshes.new('p');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=c
    M=bpy.data.materials.new('d');M.use_nodes=True;t=M.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeTexImage');i.image=im;i.interpolation='Closest';o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);me.materials.append(M);g.collection.objects.link(bpy.data.objects.new('p',me))
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2;co=bpy.data.objects.new('c',c);co.location=(0,0,2);g.collection.objects.link(co);g.camera=co;g.render.engine='CYCLES';y=g.cycles;y.samples=1;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.pixel_filter_type='BOX';y.filter_width=.01;g.render.resolution_x=g.render.resolution_y=n;g.render.image_settings.file_format='OPEN_EXR';g.render.image_settings.color_depth='16';f=OUT+'/_q.exr';g.render.filepath=f;bpy.ops.render.render(write_still=True,scene='d')
    z=bpy.data.images.load(f);R=pix(z)[...,:3].copy();bpy.data.images.remove(z);bpy.data.images.remove(im);os.remove(f);bpy.context.window.scene=bpy.data.scenes[0];bpy.data.scenes.remove(g);return R
def vecinos(I,P,N,val,vis,k=48):
    """quita el ruido promediando cada punto con los más cercanos en el espacio que miran hacia el mismo lado, sin importar en qué parte de la textura estén"""
    from scipy.spatial import cKDTree
    f=np.concatenate([P[val],N[val]*1.2],-1);src=I[val];ok=vis[val];t=cKDTree(f[ok],balanced_tree=False,compact_nodes=False);S_=src[ok];out=np.empty_like(src)
    for a in range(0,len(f),200000):
        d,i=t.query(f[a:a+200000],k=k,eps=.3,workers=4);h=d[:,-1:]*.6+1e-6;w=np.exp(-(d/h)**2*.5).astype(np.float32);v=S_[i];m=np.median(v.max(-1),1)[:,None]*3+.02;w*=np.minimum(1,m/np.maximum(v.max(-1),1e-6));out[a:a+200000]=(v*w[...,None]).sum(1)/w.sum(1)[:,None]
    R=np.zeros_like(I);R[val]=out;return R
def hornea(nm,L,R_,modo,comb,marg):
    """hornea un grupo de mallas en una textura: luz sola (ruidosa, se limpia) por color propio, más lo que brilla"""
    from PIL import Image
    s=bpy.context.scene;esc=EDIA if modo=='dia' else ENOCHE;bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in L];bpy.context.view_layer.objects.active=L[0];spp=s.cycles.samples;t0=time.time()
    I=pasada(L,R_,type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});s.cycles.samples=1;P=pasada(L,R_,type='POSITION');N=pasada(L,R_,type='NORMAL',normal_space='OBJECT');val=N.max(-1)>1e-4;s.cycles.samples=4
    if comb:A=pasada(L,R_,type='DIFFUSE',pass_filter={'COLOR'});E=pasada(L,R_,type='EMIT')
    s.cycles.samples=spp;t1=time.time();vis=val&(I.max(-1)>2e-3);I=vecinos(suaviza(rellena(I,vis,20)),P,N*2-1,val,vis);X=I*A+E if comb else I
    y=X[val].mean(-1);print(nm,modo,'mediana',round(float(np.median(y))*esc,3),'hornea',round(t1-t0),'limpia',round(time.time()-t1));X=X*esc;X=np.where(X>1.1,1.1+(X-1.1)/(1+(X-1.1)/.85),X)
    rellena(X,val,marg+4)
    # el juego usa la textura a media exposición
    Image.fromarray((srgb(X[::-1]*.5)*255+.5).astype(np.uint8)).save(f'{OUT}/{nm}-{modo}.webp',quality=86 if comb else 90,method=6)
def luzuv(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        for u in list(o.data.uv_layers):o.data.uv_layers.remove(u)
        o.data.uv_layers.new(name='UVMap');o.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=R(60),island_margin=.006);bpy.ops.object.mode_set(mode='OBJECT')
def limpiamat(O):
    for k,o in O.items():
        M,t,b=nodes(k);o.data.materials.clear();o.data.materials.append(M)
        for p in o.data.polygons:p.material_index=0
def main2():
    t0=time.time();reset();random.seed(5);C.COL.clear()
    vieja=dt.puerta
    def marcosolo(px,D,fr): # el cuarto queda sin hoja: solo el marco de adentro
        y=-D
        for s in(-1,1):box((px+s*4.95,y+.1,10.45),(.95,.30,20.9),fr,.05)
        box((px,y+.1,21.45),(10.9,.32,.95),fr,.07);box((px,y+.14,22),(11.2,.5,.2),fr,.05)
    dt.puerta=marcosolo;q=C.casa(0);O=q['o'];dt.puerta=vieja;O['a'].hide_render=True;P=casco();P.update(separa(dentro));topes();print('caras',{k:tris(o) for k,o in P.items()},round(time.time()-t0),flush=True)
    if MODO=='ver':
        alumbra(q,os.environ.get('LUZ','dia'),os.environ.get('LUZ','dia')=='dia');ajusta(int(os.environ.get('SPP','24')),4);s=bpy.context.scene;s.cycles.use_denoising=True;s.render.resolution_x,s.render.resolution_y=(960,540);s.view_settings.view_transform='Standard';s.view_settings.exposure=-.6;s.render.image_settings.file_format='JPEG'
        if 'g' in P:P['g'].hide_render=True
        V={'a':((-9,-38,16),(-9,-80,8)),'b':((-6,-89,16),(-12,-50,9)),'c':((-3,-60,16),(-21,-58,9)),'d':((-14,-74,16),(5,-72,9)),'e':((8,-50,16),(27,-53,9)),'f':((20,-49,16),(12,-65,6)),'g':((-6,-60,16),(-5,-91,9)),'h':((24,-56,16),(8,-44,8))}
        for k in(ARG[2] if len(ARG)>2 else ''.join(V)):
            p,m_=V[k];c=bpy.data.cameras.new('c');c.lens=20;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(m_)-Vector(p)).to_track_quat('-Z','Y');s.camera=o;s.render.filepath=f'{OUT}/v{k}.jpg';bpy.ops.render.render(write_still=True)
        return
    reducir(O['m'],34000);desplegar(O['m'],marg=.0015);reducir(P['k'],int(os.environ.get('TRIK','60000')));desplegar(P['k'],marg=.0012);[reducir(P[k],n) for k,n in(('c',9000),)];luzuv([O['w'],O['f'],O['t']]);LP=[P[k] for k in 'wzsqr'];luzuv(LP)
    O['b'].hide_render=True;P['g'].hide_render=True;P['e'].hide_render=True;SPP_=int(os.environ.get('SPP','22'));TH=int(os.environ.get('TH','4'))
    tapa=box((-23,-12,14),(.1,40,30),mat('#202020'),0);tapa.hide_render=True
    for modo in('dia','noche'):
        if MODO=='hornea':
            tapa.hide_render=True;alumbra(q,modo);ajusta(SPP_,TH);hornea('c0-l',[O['w'],O['f'],O['t']],1024,modo,0,3);hornea('c0-m',[O['m']],2048,modo,1,16);print('cuarto',modo,round(time.time()-t0),flush=True)
        tapa.hide_render=False;alumbra(q,modo,modo=='dia');ajusta(SPP_,TH);hornea('pas-l',LP,1024,modo,0,3);hornea('pas-k',[P['k']],int(os.environ.get('TK','2560')),modo,1,14);print('pasillo',modo,round(time.time()-t0),flush=True)
    bpy.data.objects.remove(tapa);limpiamat({k:v for k,v in O.items() if k!='b'});limpiamat(P);[setattr(o,'hide_render',False) for o in(*O.values(),*P.values())]
    exportar(list(P.values()),f'{OUT}/pas.glb');json.dump(dict(s=TOP_),open(f'{OUT}/pas.json','w'))
    if MODO=='hornea':
        N0={k:O[k] for k in 'mwfta'}
        for v in list(bpy.data.objects):
            if v not in N0.values():bpy.data.objects.remove(v)
        for k,v in N0.items():v.name='n_'+k
        antes=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=os.environ['BASE']);b=next(v for v in bpy.data.objects if v not in antes and v.type=='MESH' and v.name.split('.')[0]=='b');b.data.transform(b.matrix_world);b.matrix_world=Matrix();b.data.transform(Matrix.Scale(10,4))
        for v in list(bpy.data.objects):
            if v not in antes and v!=b:bpy.data.objects.remove(v)
        for k,v in N0.items():v.name=k
        C_=[*N0.values(),b];b.name='b';exportar(C_,f'{OUT}/c0.glb')
    print('OK',round(time.time()-t0),flush=True)
main2()
