# uso: python obra.py salida obra|cabana|loft|playa|mansion ...   -> maquetas de la app Real Estate
# obra: animación de una casa que se construye sola (se repite sin corte) y casa.webp, el último cuadro. Las demás son fotos de las casas que vendrán.
import sys,json
from kit import *
import numpy as np
from PIL import Image
OUT=sys.argv[1];SPP=int(os.environ.get('SPP','40'));FR=int(os.environ.get('FR','72'));SOLO=[int(x) for x in os.environ.get('SOLO','').split(',') if x]
C_=lambda c,r=.7,**k:mat(c,r,**k)
PASTO='#6fae4a';CREMA='#f3e6cf';CORAL='#e0563f';PIZ='#4a5468';VERDE='#168a80'
grupos=[]
class G:
    """lo que se crea adentro aparece junto en el momento t"""
    def __init__(s,t,modo='cae',base=(0,0,0),d=5):s.t,s.m,s.b,s.d=t,modo,Vector(base),d
    def __enter__(s):s.a=set(bpy.context.scene.objects);return s
    def __exit__(s,*e):
        bpy.context.view_layer.update();e_=bpy.data.objects.new('g',None);bpy.context.scene.collection.objects.link(e_);e_.location=s.b;bpy.context.view_layer.update()
        for o in list(bpy.context.scene.objects):
            if o not in s.a and o!=e_ and o.parent is None:o.parent=e_;o.matrix_parent_inverse=e_.matrix_world.inverted()
        s.e=e_;grupos.append(s)
def reb(u): # rebote al llegar
    if u<=0:return 0
    if u>=1:return 1
    u-=1;return 1+2.2*u*u*u+1.2*u*u
def base(c=PASTO,s=(13,10),borde='#8a6547'):
    box((0,0,-.55),(s[0],s[1],.7),C_(borde,.9,bump=.5,bs=6),.35,seg=5);box((0,0,-.12),(s[0]-.02,s[1]-.02,.3),C_(c,.95,bump=.7,bs=22,sheen=.4),.14,seg=4)
def pasto(n,evita,s=(12.2,9.2),c=('#5f9e3e','#83c258')):
    q=random.Random(4)
    for _ in range(n):
        x,y=q.uniform(-s[0]/2,s[0]/2),q.uniform(-s[1]/2,s[1]/2)
        if any(a<x<b and c_<y<d for a,b,c_,d in evita):continue
        for k in range(3):a=q.uniform(0,6.28);cyl((x+math.cos(a)*.05,y+math.sin(a)*.05,0),(x+math.cos(a)*.13,y+math.sin(a)*.13,q.uniform(.13,.26)),.022,C_(c[k%2]),0,5,.002)
def copa(x,y,z,r,c,n=7,sm=3):
    q=random.Random(sm);M=C_(c,.9,bump=1,bs=7)
    for i in range(n):a=i*2.4;d=r*.55*math.sqrt(i/n);ball((x+math.cos(a)*d,y+math.sin(a)*d,z+q.uniform(-.3,.35)*r),r*q.uniform(.5,.68),M,n=24)
def arb(x,y,h=2.6,r=1.05,c='#4f9a45',sm=3):cyl((x,y,0),(x,y,h*.65),.16,C_('#7a5236',.9,bump=.5,bs=9),.02,14,.09);copa(x,y,h*.85,r,c,9,sm)
def pin(x,y,h=3.2,c='#2f7a55'):
    cyl((x,y,0),(x,y,h*.3),.13,C_('#6d4a30',.9),0,12)
    for i in range(4):cyl((x,y,h*(.18+i*.19)),(x,y,h*(.48+i*.175)),h*(.27-i*.05),C_(c,.95,bump=.8,bs=9),.03,22,.02)
def arbu(x,y,r=.45,c='#5aa84c',sm=1):copa(x,y,r*.55,r,c,5,sm)
def vent(x,y,z,w,h,eje='y',luz=1,m='#ffffff',cruz=1):
    """ventana sobre una pared que mira a -y (eje y) o a +x (eje x)"""
    def b(u,v,a,c,ma,p,g=.03):box((x+u,y-p,z+v) if eje=='y' else (x+p,y+u,z+v),(a,.1,c) if eje=='y' else (.1,a,c),ma,g)
    M=C_(m,.4);b(0,0,w+.24,h+.24,M,.03);b(0,0,w,h,mat('#ffd98a' if luz else '#8fc4e0',.08,e=2.4 if luz else 0,coat=1),.06,.01)
    if cruz:b(0,0,.07,h,M,.10);b(0,0,w,.07,M,.10)
    b(0,-h/2-.16,w+.42,.1,M,.12)
def escena(az=-34,el=27,lens=70,cen=(0,0,1.9),D=33):
    a,e=R(az),R(el);d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));c=Vector(cen);cam(c+d*D,c,lens)
def luces(k=1):
    world(.75,'#dfeaff','#c9b8a6');s=bpy.data.lights.new('s','SUN');s.energy=3.6*k;s.angle=R(4);s.color=hx('#fff0d6')[:3];o=bpy.data.objects.new('s',s);bpy.context.scene.collection.objects.link(o);o.rotation_euler=(R(48),R(6),R(38));area((9,-9,8),(0,0,2),9,330,'#cfe0ff')
def grua(x,y):
    M=C_('#f6b01e',.45,coat=.4);H=7.6;box((x,y,.12),(1.5,1.5,.3),C_('#9aa1ad',.85),.05)
    def cel(a,b,w,n): # tramo de celosía
        a,b=Vector(a),Vector(b);d=(b-a);z=d.normalized();u=z.orthogonal().normalized() if abs(z.z)<.9 else Vector((1,0,0));v=z.cross(u);P=[(u*i+v*j)*w for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        for p in P:cyl(a+p,b+p,.05,M,0,8)
        for i in range(n):
            for k in range(4):cyl(a+d*(i/n)+P[k],a+d*((i+1)/n)+P[(k+1)%4],.028,M,0,6);cyl(a+d*((i+1)/n)+P[k],a+d*((i+1)/n)+P[(k+1)%4],.028,M,0,6)
    cel((x,y,.2),(x,y,H),.24,9);A=set(bpy.context.scene.objects)
    cel((x-2.4,y,H+.35),(x+7.2,y,H+.35),.17,14);box((x,y,H),(.75,.75,.5),M,.05);box((x+.42,y-.42,H-.5),(.62,.6,.8),C_('#2c3a55',.15,coat=1),.08);box((x-2.1,y,H+.05),(1.0,.7,.75),C_('#8b919c',.85),.06)
    cyl((x,y,H+.3),(x,y,H+1.7),.07,M,0,8)
    for e in(-2.2,5.4):cyl((x,y,H+1.65),(x+e,y,H+.5),.022,C_('#333944',.5),0,6)
    e=bpy.data.objects.new('grua',None);bpy.context.scene.collection.objects.link(e);e.location=(x,y,0);bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects):
        if o not in A and o!=e:o.parent=e;o.matrix_parent_inverse=e.matrix_world.inverted()
    A=set(bpy.context.scene.objects);cyl((x+5,y,H+.2),(x+5,y,4.95),.02,C_('#333944'),0,6);ring((x+5,y,4.85),.1,.035,C_('#c23b2e',.4),rot=(90,0,0),n=20,m=8)
    for s_ in(-1,1):cyl((x+5,y,4.75),(x+5+s_*.55,y,4.3),.015,C_('#333944'),0,6)
    box((x+5,y,4.2),(1.5,.45,.16),wood('#c08a4a','#dba765','#e9bd80'),.02);box((x+5,y,4.36),(1.5,.45,.12),wood('#b57f40','#d49c59','#e4b475'),.02)
    h=bpy.data.objects.new('gancho',None);bpy.context.scene.collection.objects.link(h);h.location=(x+5,y,H+.2);bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects):
        if o not in A and o!=h:o.parent=h;o.matrix_parent_inverse=h.matrix_world.inverted()
    h.parent=e;h.matrix_parent_inverse=e.matrix_world.inverted();return e,h
def cono(x,y):
    box((x,y,.05),(.5,.5,.07),C_('#e8602c',.6),.03)
    for a,b,r,r2,c in((.08,.3,.19,.14,'#f0692f'),(.3,.42,.14,.115,'#ffffff'),(.42,.7,.115,.04,'#f0692f')):cyl((x,y,a),(x,y,b),r,C_(c,.5),0,24,r2)
def techo2(x0,x1,y,z,w,alt,c,vuelo=.45,g=.16):
    """dos aguas con la cumbrera a lo largo de x"""
    an=math.atan2(alt,w/2);L=math.hypot(alt,w/2)+vuelo
    for s in(-1,1):
        my,mz=y+s*(math.cos(an)*L/2),z+alt-math.sin(an)*L/2;box(((x0+x1)/2,my,mz+.1),(x1-x0,L,g),C_(c,.75),.03,rot=(-s*math.degrees(an),0,0))
        for i in range(1,int(L/.3)):k=i*.3;box(((x0+x1)/2,y+s*math.cos(an)*k,z+alt-math.sin(an)*k+.21),(x1-x0+.02,.05,.05),C_(c,.85),.01,rot=(-s*math.degrees(an),0,0))
def frontal(x,y,z,w,alt,c,g=.2):poly([(-w/2,0),(w/2,0),(0,alt)],g,C_(c,.85),(x,y,z),rot=(90,0,90),bev=.01)
def casa_obra():
    base();box((-.9,-4.1,.05),(1.5,1.9,.08),C_('#cfc8bb',.9,bump=.3),.04);box((3.6,-3.3,.05),(2.5,3.6,.08),C_('#b9bcc4',.9,bump=.3),.04)
    pasto(150,[(-3.9,5.2,-2.4,2.9),(-1.8,0,-5,-2),(2.2,5,-5.2,-1)])
    X0,X1,Y0,Y1=-3.6,2.0,-2,2.4;W=C_(CREMA,.85,bump=.25,bs=30);w=.2
    with G(3,'cae',(-.8,.2,0)):box((.0,.2,.14),(8.2,5.0,.24),C_('#b4b8c0',.9,bump=.4),.04)
    with G(8,'crece',(-.8,Y1,.25)):box(((X0+X1)/2,Y1,1.45),(X1-X0,w,2.4),W,.02)
    with G(10,'crece',(X0,.2,.25)):box((X0,.2,1.45),(w,Y1-Y0,2.4),W,.02)
    with G(12,'crece',(X1,.2,.25)):box((X1,.2,1.45),(w,Y1-Y0,2.4),W,.02)
    with G(14,'crece',(-.8,Y0,.25)):box(((X0+X1)/2,Y0,1.45),(X1-X0,w,2.4),W,.02)
    with G(17,'crece',(3.4,.6,.25)):box((3.35,.5,1.2),(2.6,3.6,1.9),C_('#e9d5b6',.85,bump=.25,bs=30),.03)
    with G(20,'cae',(-.8,.2,2.65)):box(((X0+X1)/2,.2,2.74),(X1-X0+.5,Y1-Y0+.5,.2),wood('#b57f40','#d49c59','#e4b475'),.03)
    with G(23,'cae',(3.4,.5,2.2)):box((3.42,.5,2.25),(3.0,4.1,.2),C_(PIZ,.7),.04);box((3.42,.5,2.38),(2.7,3.8,.08),C_('#5b667c',.8),.02)
    with G(25,'crece',(-.8,.2,2.84)):box(((X0+X1)/2,.35,3.85),(X1-X0-.1,Y1-Y0-.3,2.0),W,.03)
    with G(29,'cae',(-.8,.35,4.85),6):
        frontal(X0+.15,.35,4.83,4.1,1.5,CREMA);frontal(X1-.15,.35,4.83,4.1,1.5,CREMA);techo2(X0-.35,X1+.35,.35,4.83,4.1,1.5,CORAL)
    with G(33,'cae',(-2.4,1.2,5.4)):box((-2.4,1.25,6.1),(.62,.62,1.7),C_('#a9553f',.9,bump=.6,bs=14),.03);box((-2.4,1.25,7.0),(.8,.8,.16),C_('#d9d3c8',.8),.03)
    f=Y0-.1
    with G(36,'sale',(-.9,f,.3)):
        box((-.9,f-.02,1.32),(1.18,.12,2.1),C_('#ffffff',.4),.02);box((-.9,f-.09,1.27),(.95,.1,1.95),C_(VERDE,.35,coat=.5),.03);[box((-.9,f-.15,z),(.65,.05,.62),C_('#1fa598',.35,coat=.5),.03) for z in(.85,1.72)];ball((-.55,f-.19,1.25),.06,mat('#e8b84a',.2,1));box((-.9,f-.45,.24),(1.7,.8,.16),C_('#c9ccd3',.9),.03)
    with G(38,'sale',(-2.6,f,1.5)):vent(-2.6,f,1.55,.95,1.05);vent(.95,f,1.55,1.05,1.05)
    with G(40,'sale',(-.8,Y0+.3,3.9)):[vent(x,-1.6,3.85,.95,1.0) for x in(-2.5,-.8,.9)]
    with G(41,'sale',(X1,.3,3.9)):vent(X1+.02,.35,3.85,1.1,1.0,'x')
    with G(42,'sale',(3.4,-1.3,1)):box((3.4,-1.36,1.05),(2.05,.1,1.6),C_('#ffffff',.45),.02);[box((3.4,-1.42,.45+i*.38),(1.9,.06,.33),C_('#eef0f4',.45),.02) for i in range(4)]
    with G(44,'cae',(-.9,-2.7,2.3)):box((-.9,-2.65,2.42),(2.0,1.25,.13),C_(CORAL,.75),.03,rot=(9,0,0));[cyl((-.9+s*.85,-3.1,.1),(-.9+s*.85,-3.1,2.3),.06,C_('#ffffff',.5),.01,14) for s in(-1,1)]
    with G(46,'crece',(-5,-1.6,0)):arb(-5.1,-1.4,2.9,1.05,'#4f9a45',3)
    with G(47,'crece',(-5,2.9,0)):pin(-5.1,2.8,3.4)
    with G(48,'crece',(-3,-2.9,0)):arbu(-2.9,-2.75,.42,'#5aa84c',1);arbu(-2.1,-2.75,.34,'#74bd55',2);arbu(.55,-2.75,.38,'#5aa84c',5);arbu(1.4,-2.75,.33,'#74bd55',7);[ball((x,-3.0,.35+(i%2)*.12),.07,C_(c,.6),n=12) for i,(x,c) in enumerate(((-3.0,'#ff5f8a'),(-2.5,'#ffd23f'),(-2.1,'#ff5f8a'),(.4,'#ffd23f'),(.8,'#ff5f8a'),(1.4,'#ffffff')))]
    with G(50,'crece',(0,-4.6,0)):
        for x in[*np.arange(-6,-1.9,.42),*np.arange(.15,2.1,.42)]:box((x,-4.6,.38),(.2,.07,.72),C_('#ffffff',.6),.03)
        for a,b in((-6.1,-1.95),(.05,2.1)):[box(((a+b)/2,-4.56,z),(b-a,.05,.09),C_('#ffffff',.6),.01) for z in(.25,.55)]
    # obra: conos, tablones y arena, que se van al terminar
    with G(-1,'obra',(4.6,-4,0)) as o1:cono(5.4,-4.1);cono(1.7,-4.0)
    with G(-1,'obra',(-5,.8,0)) as o2:[box((-5.0,.7,.1+i*.13),(1.5-i*.1,.7,.11),wood('#c08a4a','#dba765','#e9bd80'),.01,rot=(0,0,8+i*3)) for i in range(4)]
    return grua(4.9,3.5)
def ajusta(w,h,spp=SPP):
    s=setup(w,h,spp,True,.6,'AgX - Punchy');s.cycles.max_bounces=5;s.cycles.adaptive_threshold=.05;return s
def cuadro(f,gr,ga):
    n=FR;t=f*60/n # la línea de tiempo dura 60
    for g in grupos:
        if g.m=='obra':k=1-reb((t-49)/3) if t<56 else reb((t-56)/3.4)
        else:k=reb((t-g.t)/g.d)*(1-max(0,min(1,(t-56-(1-g.t/52)*1.2)/2.4))**1.5)
        k=max(k,.0001);v=k>.001;e=g.e;e.location=g.b
        if g.m=='cae' and t<56:e.location=g.b+Vector((0,0,2.6*(1-min(1,max(0,(t-g.t)/g.d)))**2));e.scale=(min(1,.55+.45*k),)*3 if v else (.0001,)*3
        elif g.m=='crece':e.scale=(1,1,k) if t<56 else (k,k,k)
        else:e.scale=(k,k,k)
        for o in e.children_recursive:o.hide_render=not v
    a=f/n*2*pi;gr.rotation_euler=(0,0,R(208)+math.sin(a*2)*.42);ga.rotation_euler=(math.cos(a*2)*-.10,math.sin(a*4)*.03,0);ga.location.z=ga['z']-1.0+math.sin(a*4)*.55
def obra():
    gr,ga=casa_obra();luces();escena(-33,25,70,(.1,0,3.1),44);ajusta(640,480);ga['z']=ga.location.z;D=f'{OUT}/obra';os.makedirs(D,exist_ok=True)
    for f in SOLO or range(FR):
        cuadro(f,gr,ga)
        if not os.path.exists(f'{D}/{f:03}.png') or SOLO:shoot(f'{D}/{f:03}.png');print('cuadro',f,flush=True)
def junta():
    F=[Image.open(f'{OUT}/obra/{f:03}.png').convert('RGBA') for f in range(FR)];B=[im.getchannel('A').point(lambda v:255*(v>8)).getbbox() for im in F];B=(min(b[0] for b in B)-4,max(0,min(b[1] for b in B)-4),max(b[2] for b in B)+4,min(480,max(b[3] for b in B)+4));F=[im.crop(B) for im in F];print('recorte',B);F[0].save(f'{OUT}/obra.webp',save_all=True,append_images=F[1:],duration=95,loop=0,quality=74,alpha_quality=80,method=5,minimize_size=False,disposal=1);F[int(FR*.9)].save(f'{OUT}/casa.webp',quality=86,method=6);print('OK obra',os.path.getsize(f'{OUT}/obra.webp')//1024,'KB')
# ---- las casas que vendrán
def cabana():
    base('#dfe8ee',borde='#7b6a5c');q=random.Random(2);L=wood('#7a4a28','#9c6538','#b57a46');[copa(q.uniform(-5.6,5.6),y,-.02,q.uniform(.3,.6),'#f4f8fb',3,i) for i,y in enumerate((-4.2,-4,3.9,4.1,-3.9,3.6,-4.3))]
    box((0,.3,.12),(6.4,4.8,.3),C_('#8e8f95',.95,bump=.8,bs=9),.06)
    for i in range(8):
        z=.42+i*.31
        for y in(-1.8,2.4):cyl((-3.3,y,z),(3.3,y,z),.17,L,.02,18)
        for x in(-3,3):cyl((x,-2.1,z+.15),(x,2.7,z+.15),.17,L,.02,18)
    for x in(-3,3):
        for i in range(6):
            h=(1-i/6)*2.25;cyl((x,.3-h,2.95+i*.31),(x,.3+h,2.95+i*.31),.17,L,.02,18)
    techo2(-3.8,3.8,.3,2.85,4.8,2.1,'#6b3a2a',.7);an=math.degrees(math.atan2(2.1,2.4));[soft((0,.3+s*1.75,4.0+.02),(7.5,3.5,.34),C_('#ffffff',.7,sss=.2),.12,rot=(-s*an,0,0)) for s in(-1,1)]
    box((1.9,1.2,4.7),(.9,.9,2.3),C_('#83807f',.95,bump=1,bs=6),.05);box((1.9,1.2,5.9),(1.1,1.1,.2),C_('#f4f8fb',.7),.08);[ball((1.9+.25*i,1.2,6.4+i*.55),.28+i*.1,C_('#ffffff',1,alpha=.55)) for i in range(3)]
    box((0,-2.02,1.35),(1.1,.14,2.0),C_('#8f2f26',.5),.03);ball((.36,-2.13,1.3),.06,mat('#e8b84a',.2,1));[vent(x,-1.95,1.65,.95,.95,m='#5a3520') for x in(-1.85,1.85)];vent(3.12,.3,1.6,1.1,.95,'x',m='#5a3520')
    box((0,-2.9,.2),(6.6,1.7,.16),wood('#8a5a34','#a8713f','#c08a54',axis='X'),.02);[cyl((x,-3.6,.2),(x,-3.6,2.7),.1,L,.02,14) for x in(-3.1,-1.1,1.1,3.1)];box((0,-2.95,2.85),(7.2,2.0,.14),C_('#ffffff',.7),.06,rot=(12,0,0))
    pin(-5.0,-2.4,3.8,'#2c6e58');pin(-5.2,2.3,4.8,'#255f4c');pin(4.9,2.9,4.4,'#2c6e58');pin(5.2,-2.6,3.0,'#357a62')
def loft():
    base('#8f96a3',borde='#565d6b');B=C_('#b5553c',.9,bump=.7,bs=10);N=mat('#23262e',.4,.6);box((0,.4,3.0),(5.6,4.4,5.9),B,.04)
    for z in(1.6,3.6,5.0):
        for x in(-1.8,0,1.8):
            if z==1.6 and x==0:continue
            vent(x,-1.8,z,1.25,1.3 if z<4.5 else .95,m='#23262e',luz=(x+z)%1.7>.5)
    for z in(1.6,3.6,5.0):[vent(2.8,y,z,1.2,1.3 if z<4.5 else .95,'x',m='#23262e',luz=y>0) for y in(-.6,1.4)]
    box((0,-1.86,1.1),(1.3,.14,2.2),N,.03);box((0,-1.95,1.1),(1.05,.06,1.95),mat('#ffd98a',.1,e=1.6),.02);box((0,-2.3,2.4),(1.9,1.0,.12),N,.03)
    box((0,.4,6.0),(5.9,4.7,.22),C_('#d8d2c6',.8),.04);box((-1.2,.9,6.8),(2.4,2.2,1.5),mat('#ffd98a',.1,e=.7,coat=1),.02);[box((-1.2+i*.8-.0,-.22,6.8),(.07,.07,1.5),N,0) for i in(-1.5,-.5,.5,1.5)];box((-1.2,.9,7.6),(2.7,2.5,.14),N,.03)
    cyl((1.7,1.4,6.1),(1.7,1.4,7.0),.05,N,0,8);cyl((1.7,1.4,7.0),(1.7,1.4,8.3),.62,wood('#8a5a34','#a8713f','#c08a54',axis='Z'),.03,24);cyl((1.7,1.4,8.3),(1.7,1.4,8.8),.7,N,.02,24,.05);[cyl((1.7+a*.45,1.4+b*.45,6.1),(1.7+a*.45,1.4+b*.45,7.1),.05,N,0,8) for a in(-1,1) for b in(-1,1)]
    for i in range(3):z=2.7+i*1.55;box((-3.2,-.4,z),(.9,2.4,.07),N,.01);[cyl((-3.6,y,z),(-3.6,y,z+.7),.025,N,0,6) for y in np.arange(-1.6,.9,.4)];cyl((-3.6,-1.6,z+.7),(-3.6,.8,z+.7),.035,N,0,6)
    box((0,-4.1,.04),(12.4,1.4,.1),C_('#c9ccd3',.9),.03);arb(-4.7,-3.2,2.6,.85,'#5aa84c',4);arb(4.6,-3.2,2.8,.9,'#4f9a45',8);cyl((3.2,-4.2,0),(3.2,-4.2,2.8),.05,N,0,10);ball((3.2,-4.2,2.95),.22,mat('#fff0c4',.2,e=5));[box((5.0,y,.5),(1.2,.7,.9),C_(c,.5),.06) for y,c in((1.8,'#2f7d4f'),(2.8,'#3a6fc4'))]
def palma(x,y,h,g=.6):
    P=[(x+g*(i/8)**2,y,h*i/8) for i in range(9)];tube(P,.13,C_('#9a7450',.95,bump=.8,bs=9));tx,ty,tz=P[-1];q=random.Random(int(h*10))
    for k in range(9):
        a=k*.698+q.uniform(-.1,.1);L=q.uniform(1.4,1.8);Q=[Vector((tx+math.cos(a)*L*u,ty+math.sin(a)*L*u,tz+.42*math.sin(u*2.6)-u*u*.75)) for u in np.linspace(0,1,8)];M=C_(('#4fa24a','#6bbb55')[k%2],.7)
        bm=bmesh.new();s=Vector((-math.sin(a),math.cos(a),0));V=[]
        for i,p in enumerate(Q):w=.30*math.sin(min(1,(i+.6)/4)*pi/2)*(1-(i/7.6)**2);V.append([bm.verts.new(p-s*w-Vector((0,0,w*.45))),bm.verts.new(p),bm.verts.new(p+s*w-Vector((0,0,w*.45)))])
        for A,B in zip(V,V[1:]):bm.faces.new((A[0],A[1],B[1],B[0]));bm.faces.new((A[1],A[2],B[2],B[1]))
        bm_obj(bm,M)
    for a in(0,2,4):ball((tx+math.cos(a)*.17,ty+math.sin(a)*.17,tz-.12),.14,C_('#7a5236',.6),n=14)
def playa():
    base('#f0d9a4',borde='#c9a56a');box((0,-4.2,.0),(12.9,1.7,.16),mat('#2fb6cf',.06,coat=1,bump=.5,bs=2.5),.07);box((0,-3.3,.03),(12.7,.22,.12),C_('#ffffff',.6),.05)
    T=wood('#b98a58','#d3a870','#e6c391');[cyl((x,y,-.1),(x,y,1.3),.13,T,.01,12) for x in(-3.2,-1,1.2,3.4) for y in(-1.9,0,2.5)];box((.1,.0,1.35),(7.6,5.6,.18),T,.03)
    W=C_('#ffffff',.75,bump=.2,bs=20);box((.1,.9,2.75),(6.0,3.5,2.6),W,.03);[box((.1,-.87,1.6+i*.32),(6.02,.04,.03),C_('#dfe7ea',.8),0) for i in range(8)]
    box((-1.0,-.93,2.55),(2.6,.08,2.1),C_('#2f9fb8',.4),.02);[box((-1.65+i*1.3,-.99,2.55),(1.1,.05,1.9),mat('#ffd98a',.08,e=1.8,coat=1),.01) for i in(0,1)];vent(1.9,-.9,2.85,1.2,1.1,m='#2f9fb8');vent(3.12,.9,2.85,1.4,1.1,'x',m='#2f9fb8')
    techo2(-3.5,3.7,.9,4.05,3.5,1.35,'#2f9fb8',.6);[frontal(x,.9,4.05,3.5,1.35,'#ffffff') for x in(-2.8,3.0)]
    for x in np.arange(-3.6,3.9,.5):
        if not -.9<x<.6:cyl((x,-2.65,1.45),(x,-2.65,2.15),.035,C_('#ffffff'),0,8)
    for a,b in((-3.7,-.95),(.6,3.9)):cyl((a,-2.65,2.18),(b,-2.65,2.18),.055,C_('#ffffff',.5),0,10)
    [box((-.15,-2.95-i*.3,1.2-i*.28),(1.4,.34,.1),T,.02) for i in range(4)]
    palma(-5.0,-1.6,4.6,.9);palma(5.2,1.2,5.2,-.8);palma(-5.2,2.9,3.8,.5)
    cyl((4.7,-2.4,0),(4.9,-2.4,2.3),.05,C_('#ffffff'),0,10);cyl((4.88,-2.4,2.0),(4.95,-2.4,2.55),1.15,C_('#ff6f5e',.7),.02,8,.05);box((4.3,-2.2,.22),(.7,1.6,.12),C_('#ffd23f',.7),.05,rot=(8,0,0));ball((3.4,-2.75,.3),.27,C_('#ff6f5e',.4,coat=.6));[box((-4.4,-2.3,.9),(.5,.12,2.0),C_('#ffd23f',.3,coat=1),.2,rot=(-14,8,0),seg=6)]
def mansion():
    base();pasto(120,[(-5.4,5.4,-3.0,4.5),(-1.6,1.6,-5,-2)],);W=C_('#fbf6ea',.7);T='#51607a';box((0,-3.6,.05),(2.6,2.6,.08),C_('#d9cfbd',.9),.03)
    box((0,1.3,.2),(10.6,4.4,.3),C_('#d4d0c8',.8),.04);box((0,1.3,2.5),(4.4,4.2,4.5),W,.03);[box((s*3.6,1.5,2.15),(3.2,3.4,3.8),W,.03) for s in(-1,1)]
    def pir(x,y,z,a,b,h,c):
        bm=bmesh.new();V=[bm.verts.new((x+i*a/2,y+j*b/2,z)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];k=max(0,a-b)/2;t=[bm.verts.new((x-k,y,z+h)),bm.verts.new((x+k+.001,y,z+h))];bm.faces.new(V);bm.faces.new((V[0],V[1],t[1],t[0]));bm.faces.new((V[2],V[3],t[0],t[1]));bm.faces.new((V[1],V[2],t[1]));bm.faces.new((V[3],V[0],t[0]));bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm_obj(bm,C_(c,.75,bump=.4,bs=16))
    pir(0,1.3,4.75,5.0,4.8,1.7,T);[pir(s*3.6,1.5,4.05,3.8,4.0,1.4,T) for s in(-1,1)];[box((s*4.3,2.4,5.1),(.55,.55,1.5),C_('#b9b2a5',.9),.03) for s in(-1,1)]
    [cyl((x,-1.75,.35),(x,-1.75,3.7),.17,C_('#ffffff',.5),.02,24) for x in(-1.7,-.7,.7,1.7)];[box((x,-1.75,z),(.46,.46,.14),C_('#ffffff',.5),.03) for x in(-1.7,-.7,.7,1.7) for z in(.42,3.7)];box((0,-1.3,3.9),(4.3,1.6,.3),C_('#ffffff',.5),.03);poly([(-2.2,0),(2.2,0),(0,.95)],.35,C_('#ffffff',.55),(0,-1.9,4.05),bev=.02);ring((0,-2.1,4.38),.2,.05,mat('#e8b84a',.25,1),n=30)
    box((0,-.86,1.4),(1.25,.12,2.2),C_('#7a3b22',.4,coat=.6),.03);[ball((s*.1,-.96,1.35),.05,mat('#e8b84a',.2,1)) for s in(-1,1)]
    for s in(-1,1):
        vent(s*1.5,-.8,1.6,.6,1.3);vent(s*1.35,-.8,3.1,.7,.8,cruz=0)
        for x in(2.8,4.35):vent(s*x,-.2,1.45,.75,1.3);vent(s*x,-.2,3.15,.75,.95)
    [vent(5.2,y,z,.9,1.1,'x') for y in(.7,2.3) for z in(1.45,3.15)]
    box((3.9,-3.35,.1),(3.4,1.7,.18),C_('#efe9dc',.8),.1);box((3.9,-3.35,.17),(3.0,1.3,.1),mat('#38bfe0',.05,coat=1,bump=.4,bs=3,e=.25),.12)
    cyl((-3.9,-3.2,0),(-3.9,-3.2,.35),1.05,C_('#d9d3c8',.8),.05,36);cyl((-3.9,-3.2,.3),(-3.9,-3.2,.38),.9,mat('#59cbe4',.05,coat=1),0,36);lathe([(0,.35),(.16,.35),(.1,.9),(.5,1.05),(.5,1.12),(.07,1.12),(.05,1.5),(0,1.55)],C_('#d9d3c8',.8),(-3.9,-3.2,0));[tube([(-3.9+math.cos(a)*u*.75,-3.2+math.sin(a)*u*.75,1.5+u*1.0-u*u*2.0) for u in np.linspace(0,1,8)],.022,mat('#d6f4ff',.05,e=.5)) for a in np.arange(0,6.2,.8)]
    for s in(-1,1):
        for k,x in enumerate((1.75,2.35)):cyl((s*x,-2.6-k*.0,0),(s*x,-2.6,1.5-k*.5),.27-k*.02,C_('#3f8a4c',.95,bump=.9,bs=9),.05,20,.05)
        pin(s*5.8,3.4,3.6,'#3f8a4c')
if __name__=='__main__':
    for n in sys.argv[2:]:
        t0=time.time() if 'time' in globals() else 0;reset();grupos.clear();random.seed(2)
        if n=='junta':junta();continue
        if n=='obra':obra();continue
        globals()[n]();luces();escena(-33,25,70,(0,0,3.0 if n=='loft' else 1.9),40 if n=='loft' else 37);ajusta(560,420,int(os.environ.get('SPP','90')));shoot(f'{OUT}/_{n}.png');Image.open(f'{OUT}/_{n}.png').save(f'{OUT}/{n}.webp',quality=88,method=6);os.remove(f'{OUT}/_{n}.png');print('OK',n,flush=True)
