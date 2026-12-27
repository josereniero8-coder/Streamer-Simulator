# Muebles del cuarto con más detalle (los usa cuartos.py para c0). Unidades: 10 cm.
from kit import *
import kit,room
from mathutils import noise as NZ
import foto as F;from foto import esc,paño
OAK=('#a87a48','#c9995f','#dcb27c');OAK2=('#9c6f40','#bd8d55','#d2a66f')
def fb(p,o=4):return NZ.fractal(Vector(p),1.0,2.0,o)
def tela(c,c2=None,s=70,b=.5,fam='tel'):return paño(c,fam)
def tela_uv(o):o['tela_uv']=1;return o
def malla(nu,nv,f,ma,grosor=0,cerrar=0):
    bm=bmesh.new();V=[[bm.verts.new(f(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    # uv en metros a lo largo de la tela, para que la trama siga los pliegues
    u=bm.loops.layers.uv.new('UVMap');du=[0];dv=[0];n2=nv//2
    for i in range(nu):du.append(du[-1]+(V[i+1][n2].co-V[i][n2].co).length/10)
    for j in range(nv):dv.append(dv[-1]+(V[0][j+1].co-V[0][j].co).length/10)
    ix={V[i][j]:(du[i],dv[j]) for i in range(nu+1) for j in range(nv+1)}
    for f_ in bm.faces:
        for l in f_.loops:l[u].uv=ix[l.vert]
    o=tela_uv(bm_obj(bm,ma))
    if grosor:s=o.modifiers.new('g','SOLIDIFY');s.thickness=grosor;s.offset=-1
    return o
CAMA=os.environ.get('CAMA','')
def cama(x,y,c1,c2):
    """madera y ropa de cama simulada (telas.py)"""
    with at((x,y,0)):
        w=wood(*OAK2,scale=1.1);wy=wood(*OAK2,axis='Y')
        for s in(-1,1):box((s*4.62,-.1,1.75),(.3,16,1.5),wy,.05);box((s*4.4,-7.75,.5),(.55,.55,1),w,.04);box((s*4.4,7.7,.5),(.55,.55,1),w,.04)
        box((0,-8.05,1.75),(9.54,.3,1.5),w,.05);box((0,8.12,3.1),(9.7,.34,6.2),w,.05)
        for s in(-1,1):box((s*2.35,7.9,4.75),(4.5,.34,2.3),paño('#8a8378'),.14)
        with bpy.data.libraries.load(CAMA) as (a,b):b.objects=['alm1','alm2','edredon','manta','colchon']
        for o,(c,f,g) in zip(b.objects,(('#efece4','tel',0),('#efece4','tel',0),(c1,'tel',.24),('#ffffff','lan',.07),('#e9e6de','tel',0))):
            me=o.data;me.materials.clear();me.materials.append(paño(c,f));q=bpy.data.objects.new(o.name,me);bpy.context.scene.collection.objects.link(q);q.parent=PAR[0];q.scale=(10,10,10)
            if o.name!='colchon':tela_uv(q)
            if g:z=q.modifiers.new('g','SOLIDIFY');z.thickness=g/10;z.offset=1
            if o.name.startswith('edredon'):
                t=bpy.data.textures.new('a','CLOUDS');t.noise_scale=.16;t.noise_depth=2;d=q.modifiers.new('d','DISPLACE');d.texture=t;d.strength=.022;d.mid_level=.5
            if o.name.startswith('manta'):q.location=(0,0,.30);q.scale=(10.75,10,10)
        o=bpy.data.objects.new('cojin',next(v for v in b.objects if v.name.startswith('alm1')).data.copy());bpy.context.scene.collection.objects.link(o);o.parent=PAR[0];o.data.materials.clear();o.data.materials.append(paño(c2));tela_uv(o);o.data.transform(Matrix.Translation((.215,-.605,-.462)));o.matrix_local=Matrix.Translation((.1,4.55,5.15))@Euler((R(12),0,R(9))).to_matrix().to_4x4()@Matrix.Diagonal((7.4,9.4,11,1))
def tirador(p,h,eje='z'):
    k=mat('#25272c',.35);v=Vector((0,0,1)) if eje=='z' else Vector((1,0,0));p=Vector(p);cyl(p-v*h/2,p+v*h/2,.085,k);[cyl(p+v*s*h*.4,p+v*s*h*.4+Vector((0,.3,0)),.06,k,0) for s in(-1,1)]
def armario(x,y,rot,w=10):
    with at((x,y,0),(0,0,rot)):
        m=wood(*OAK2,axis='Z');h=wood(*OAK2);n=mat('#14110e',.9);k=mat('#1b1c1f',.38)
        box((0,.1,10.35),(w,5.1,19.3),m,.03);box((0,.1,.35),(w-.5,4.6,.7),n,0);box((0,0,20.1),(w+.1,5.5,.3),h,.03);box((0,-2.5,10.35),(w-.1,.12,19),n,0)
        for s in(-1,1):
            box((s*w/4,-2.66,10.33),(w/2-.09,.22,19.1),m,.025);cyl((s*.5,-3.0,8),(s*.5,-3.0,13),.07,k);[cyl((s*.5,-2.75,z),(s*.5,-3.0,z),.055,k,0) for z in(8.4,12.6)]
        esc('vintage_suitcase',(-1.9,.2,20.27),0,(.62,.62,.62),2500,'suitcase_02',rot=(90,0,8),centro=True)
        esc('cardboard_box_01',(2.7,.3,20.3),94,.62,900,centro=True)
def libro_fila(x0,x1,y,z,rs):
    C=['#a63d3d','#2f5a94','#d6a23c','#3f7a58','#ded8c8','#6a4d92','#273244','#c97a4a','#1f6f78','#8a2f55'];x=x0;rs=random.Random(rs)
    while x<x1-.22:
        w=rs.uniform(.15,.36);h=rs.uniform(1.35,2.15);d=rs.uniform(1.3,1.7);c=rs.choice(C);inc=rs.random()<.06
        with at((x+w/2,y-.9+d/2+.1,z),(0,-9 if inc else 0,0)):
            box((0,0,h/2),(w*.95,d,h),mat(c,.6),.03);box((0,.03,h/2),(w*.7,d-.02,h+.012),mat('#efe8d8',.9),0)
            if rs.random()<.6:[box((0,-d/2-.006,h*q),(w*.95,.02,.07),mat('#e8cf8a',.5),0) for q in(.2,.8)]
            elif rs.random()<.6:box((0,-d/2-.006,h*.62),(w*.6,.02,h*.3),mat('#f3efe4',.8),0)
        x+=w+(.12 if inc else .004)
def libros(x,y,z,q,s=1,col='#ffffff',rz=0,acostados=0):
    """grupo de libros escaneados: q = números de la colección"""
    p='book(%s)$'%'|'.join('%02d'%i for i in q)
    if acostados:esc('book_encyclopedia_set_01',(x,y,z),0,s,220*len(q),p,rot=(0,90,rz),col=col,centro=True)
    else:esc('book_encyclopedia_set_01',(x,y,z),rz,s,260*len(q),p,col=col,centro=True)
def repisa(x,y,rot):
    # libros, cesta, jarrón, foto y control solo dejan aquí su sombra de contacto: quita.mjs los saca de c0.glb y repi.py pone los buenos
    with at((x,y,0),(0,0,rot)):
        w=wood(*OAK2);k=mat('#1a1b1e',.45)
        for s in(-1,1):
            for q in(-1,1):box((s*4.62,q*1.18,8.1),(.22,.22,15.95),k,.02)
            for z in(.3,16.05):box((s*4.62,0,z),(.2,2.3,.2),k,.02)
        for i in range(5):box((0,0,.4+i*3.85),(9.1,2.62,.3),w,.03)
        for s in(-1,1):o=box((0,1.16,8.1),(.07,.07,17.8),k,0,rot=(0,s*30,0))
        libros(-2.6,.1,.55,range(1,10),.98);libros(3.2,.0,.55,(13,14),1.0,'#b9c6d8',90,1);esc('wicker_basket_01',(1.3,0,.55),0,.62,1500,centro=True)
        libros(2.6,.1,8.25,range(11,18),.98,'#cfd6c6');esc('boombox',(-2.4,.1,8.25),0,.52,2200,centro=True)
        esc('ceramic_vase_03',(3.6,0,15.95),0,.62,900,centro=True);esc('standing_picture_frame_01',(1.6,0,15.95),-80,1.1,500,centro=True);libros(-1.6,0,15.95,(6,7,8),.95,'#d8c4b0',90,1);esc('gamepad',(-1.6,-.1,16.6),20,.42,1500,centro=True)
def mesita(x,y):
    with at((x,y,0)):
        esc('side_table_01',(0,.05,0),0,(.70,.80,.80),2200,centro=True);z=4.38
        br=mat('#6f5a34',.35);cyl((-.55,.35,z),(-.55,.35,z+.16),.62,br,.04);cyl((-.55,.35,z+.1),(-.55,.35,z+2.5),.07,br,0);o=lathe([(1.25,0),(.95,1.75),(.92,1.75),(1.22,0)],paño('#efe2c8'),(-.55,.35,z+1.75),n=40);ball((-.55,.35,z+2.35),.3,mat('#ffe9c4',.9,e=3),n=8)
        esc('alarm_clock_01',(.95,.45,z),-14,.72,2200,centro=True);libros(.75,-.75,z,(3,),.72,'#c9b8a0',74,1)
def cajas(x,y):
    esc('cardboard_box_01',(x+.2,y+.3,0),8,.9,1800,centro=True);esc('cardboard_box_01',(x+3.6,y+.6,0),-78,.72,1300,centro=True);esc('cardboard_box_01',(x+.5,y+.4,3.05),24,.62,1300,centro=True)
def cortina(X,c,wd,z,h,cu,s):
    """media cortina con pliegues que se abren hacia abajo"""
    a0=c+s*(wd/2-.7);a1=c+s*(wd/2+3.0);zt=z+h+1.05;zb=z-3.4
    def f(a,b):
        u=a*pi*2*6.5;am=.17+.24*b;y=a0+(a1-a0)*a;x=-X+.95+math.sin(u+fb((a*3,b*1.2,s),2)*1.1)*am+fb((a*5,b*3,2+s),3)*.07;return Vector((x,y+math.sin(u*2)*.05,zt+(zb-zt)*b+(.06*math.sin(u) if b>.98 else 0)))
    malla(104,18,f,cu,.07);[ring((-X+.95,a0+(a1-a0)*(i+.5)/7,z+h+1.2),.26,.035,mat('#3d4148',.4),rot=(0,90,90) if 0 else (90,0,0)) for i in range(7)]
def ventana0(X,c,wd,z,h,fr):
    W=wd;xg=-X-.75
    box((-X-.62,c,z+.02),(1.7,W+.1,.3),fr,.04);box((-X+.3,c,z-.02),(1.1,W+1.6,.3),fr,.09);box((-X+.08,c,z-.42),(.25,W+1.1,.55),fr,.05)
    for s in(-1,1):box((-X-.65,c+s*(W/2-.06),z+h/2),(1.5,.2,h),fr,.02);box((-X+.07,c+s*(W/2+.42),z+h/2+.2),(.22,.85,h+1.2),fr,.05)
    box((-X-.65,c,z+h-.06),(1.5,W,.2),fr,.02);box((-X+.07,c,z+h+.5),(.24,W+1.7,.9),fr,.05);box((-X+.12,c,z+h+1.0),(.4,W+2.0,.18),fr,.04)
    # dos hojas con junquillo y manija
    for s in(-1,1):
        cy=c+s*(W/4-.04);w2=W/2-.12
        for q in(-1,1):box((xg,cy+q*(w2/2-.3),z+h/2+.03),(.5,.6,h-.35),fr,.06);box((xg,cy,z+h/2+.03+q*(h/2-.48)),(.46,w2-.9,.6),fr,.03)
        for q in(-1,1):box((xg,cy+q*(w2/2-.64),z+h/2),(.62,.08,h-1.5),mat('#9aa0a6',.6),0);box((xg,cy,z+h/2+q*(h/2-.82)),(.58,w2-1.36,.08),mat('#9aa0a6',.6),0)
    al=mat('#b9bec6',.35);box((xg+.3,c+.02,z+h*.46),(.14,.3,1.0),al,.04);box((xg+.48,c+.02,z+h*.46-.45),(.16,.2,1.3),al,.06)
def radiador(X,c,z0=1.1):
    b=mat('#eceae4',.45)
    for i in range(15):box((-X+.62,c-5.2+i*.74,z0+2.35),(.62,.62,4.4),b,.18)
    for z in(z0+.55,z0+4.1):cyl((-X+.62,c-5.4,z),(-X+.62,c+5.4,z),.2,b)
    cyl((-X+.62,c+5.4,z0+.55),(-X+.62,c+6.1,z0+.55),.12,mat('#c9ccd0',.35));cyl((-X+.62,c+6.1,0),(-X+.62,c+6.1,z0+.9),.12,mat('#c9ccd0',.35));cyl((-X+.62,c+6.1,z0+.9),(-X+.62,c+6.1,z0+1.8),.3,b)
def puerta(px,D,fr):
    d=mat('#ece6d8',.5);y=-D
    for s in(-1,1):box((px+s*4.75,y+.1,10.45),(.95,.30,20.9),fr,.05);box((px+s*4.45,y+.2,10.6),(.25,.36,21),fr,.05)
    box((px,y+.1,21.4),(10.5,.32,.95),fr,.07);box((px,y+.14,21.95),(10.9,.5,.2),fr,.05);box((px,y-.32,10.45),(8.75,.5,20.9),d,.03)
    for xs in(-2.05,2.05):
        for zc,h in((16.6,6.4),(10.9,3.2),(4.9,6.8)):
            for q in(-1,1):box((px+xs+q*1.62,y-.04,zc),(.2,.16,h),d,.05);box((px+xs,y-.045,zc+q*(h/2-.1)),(3.1,.15,.2),d,.04)
            box((px+xs,y-.06,zc),(2.5,.1,h-.95),d,.05)
    m=mat('#b08a45',.35);box((px+3.75,y-.03,9.9),(.62,.1,2.0),m,.06);cyl((px+3.75,y,10.2),(px+3.75,y+.42,10.2),.15,m);tube([(px+3.75,y+.42,10.2),(px+3.3,y+.46,10.2),(px+2.55,y+.44,10.16)],.12,m,smooth=True);cyl((px+3.75,y,9.35),(px+3.75,y+.06,9.35),.12,mat('#2a2118',.6),0)
    for z in(2.6,10.4,18.4):cyl((px-4.42,y+.02,z-.45),(px-4.42,y+.02,z+.45),.12,m)
def zocalos(X,D,px,fr):
    def tr(a,b,n): # zócalo y moldura del techo con perfil
        a,b=Vector(a),Vector(b);d=(b-a);L=d.length;c=(a+b)/2;n=Vector(n);ex=lambda t,h:(abs(d.x)+abs(n.x)*t,abs(d.y)+abs(n.y)*t,h)
        for t,h,z in((.16,1.15,.58),(.26,.3,.15),(.2,.1,1.12)):box(c+n*t/2+Vector((0,0,z)),ex(t,h),fr,.02)
        for t,h,z in((.75,.22,24.89),(.5,.3,24.66),(.24,.4,24.35)):box(c+n*t/2+Vector((0,0,z)),ex(t,h),fr,.05)
    tr((-X,0,0),(X,0,0),(0,-1,0));tr((-X,-D,0),(-X,0,0),(1,0,0));tr((X,-D,0),(X,0,0),(-1,0,0));tr((px+5.2,-D,0),(X,-D,0),(0,1,0));tr((-X,-D,0),(px-5.2,-D,0),(0,1,0))
    for t,h,z in((.75,.22,24.89),(.5,.3,24.66),(.24,.4,24.35)):box((px,-D+t/2,z),(10.6,t,h),fr,.05)
def enchufe(p,eje,n=1):
    b=mat('#f4f3ef',.4);k=mat('#4a4d52',.6);x,y,z=p
    for i in range(n):
        o=(i-(n-1)/2)*.9
        if eje=='y':box((x+o,y-.05,z),(.82,.1,.82),b,.05);[cyl((x+o+q*.13,y-.1,z),(x+o+q*.13,y-.11,z),.045,k,0) for q in(-1,1)]
        elif eje=='-y':box((x+o,y+.05,z),(.82,.1,.82),b,.05);box((x+o,y+.12,z),(.42,.08,.62),b,.03,rot=(6,0,0))
        else:box((x-.05,y+o,z),(.1,.82,.82),b,.05);[cyl((x-.1,y+o+q*.13,z),(x-.11,y+o+q*.13,z),.045,k,0) for q in(-1,1)]
def lampara(x,y,H):
    br=mat('#2a2a2c',.4);cyl((x,y,H-.25),(x,y,H),.62,br,.05);cyl((x,y,H-1.1),(x,y,H-.2),.07,br);te=paño('#efe6d2')
    lathe([(2.45,0),(2.45,1.45),(2.41,1.45),(2.41,0)],te,(x,y,H-2.35),n=56);cyl((x,y,H-2.3),(x,y,H-2.24),2.38,mat('#fff0d6',.9,e=4.5),0,n=48);[ring((x,y,H-2.35+z),2.45,.035,br,rot=(0,0,0)) for z in(0,1.45)]
