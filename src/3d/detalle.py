# Muebles del cuarto con más detalle (los usa cuartos.py para c0). Unidades: 10 cm.
from kit import *
import kit,room
from mathutils import noise as NZ
OAK=('#a87a48','#c9995f','#dcb27c');OAK2=('#9c6f40','#bd8d55','#d2a66f')
def fb(p,o=4):return NZ.fractal(Vector(p),1.0,2.0,o)
def tela(c,c2=None,s=70,b=.5):
    """tela con trama: dos tonos muy cercanos y relieve fino"""
    k=('tela',c,c2,s)
    if k in kit._m:return kit._m[k]
    M,t,B=nodes('tela');L=t.links.new;co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s*.08;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.7;L(co.outputs['Object'],n.inputs['Vector']);r=ramp(t,[(.3,c2 or c),(.62,c)]);L(n.outputs[0],r.inputs[0]);L(r.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.95
    w=t.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=s;w.inputs['Detail'].default_value=2;L(co.outputs['Object'],w.inputs['Vector']);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=b;u.inputs['Distance'].default_value=.03;L(w.outputs[0],u.inputs['Height']);L(u.outputs[0],B.inputs['Normal']);kit._m[k]=M;return M
def malla(nu,nv,f,ma,grosor=0,cerrar=0):
    bm=bmesh.new();V=[[bm.verts.new(f(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    o=bm_obj(bm,ma)
    if grosor:s=o.modifiers.new('g','SOLIDIFY');s.thickness=grosor;s.offset=-1
    return o
def manta(hw,y0,y1,top,cae,ma,arr=.16,sem=0,pie=True,r=.7,alto=0):
    """tela que cae por los lados y a los pies de la cama, con arrugas"""
    def perfil(u,m):  # recorre m de plano, una curva y la caída
        a=abs(u);s=1 if u>0 else -1;q=m-r
        if a<=q:return s*a,0,0
        t=a-q;L=r*pi/2
        if t<L:g=t/r;return s*(q+math.sin(g)*r),r*(1-math.cos(g)),g/(pi/2)
        return s*m,r+t-L,1
    tot=hw+cae
    def f(a,b):
        x,dx,kx=perfil((a*2-1)*tot,hw);v=b*(y1-y0+(cae if pie else 0));y=y1-v;dy=ky=0
        if pie and y<y0+r:
            t=y0+r-y;L=r*pi/2
            if t<L:g=t/r;y=y0+r-math.sin(g)*r;dy=r*(1-math.cos(g));ky=g/(pi/2)
            else:y=y0;dy=r+t-L;ky=1
        z=top-max(dx,dy);k=max(kx,ky);n=fb((x*.35+sem,y*.28,z*.3),4)*1.1+abs(fb((x*.9+sem*2,y*.5+4,1),3))*.7-.25;n*=arr*(1+k*.9);on=math.sin((y if kx>ky else x)*1.5+fb((x*.4,y*.4,sem),2)*2.6)*.16*k
        n+=on;return Vector((x+(1 if x>0 else -1)*kx*(n+.06),y-ky*(n+.06),z+(1-k)*n+alto))
    return malla(56,72,f,ma,.12)
def almohada(x,y,z,ma,rz=0,rx=0,s=(3.7,2.3,1.05)):
    with at((x,y,z),(rx,0,rz)):
        o=soft((0,0,0),s,ma,.62,sub=4)
        tx=bpy.data.textures.new('a','CLOUDS');tx.noise_scale=.9;tx.noise_depth=3;d=o.modifiers.new('d','DISPLACE');d.texture=tx;d.strength=.22;d.mid_level=.5;d.texture_coords='GLOBAL'
        tube([(s[0]/2*math.copysign(abs(math.cos(a))**.35,math.cos(a))*.985,s[1]/2*math.copysign(abs(math.sin(a))**.35,math.sin(a))*.985,0) for a in[i/40*2*pi for i in range(40)]],.045,ma,cyc=True)
def cama(x,y,c1,c2):
    with at((x,y,0)):
        w=wood(*OAK,scale=1.1);wz=wood(*OAK2,axis='Y',scale=1.1);sab=tela('#f3f2ee','#e6e4de',60,.3);cob=tela(c1,'#6c80a1',55,.6)
        for s in(-1,1):box((s*4.55,-.1,1.75),(.35,16,1.5),wz,.08);box((s*4.35,-7.8,.5),(.5,.5,1),w,.05);box((s*4.35,7.7,.5),(.5,.5,1),w,.05)
        box((0,-8.05,1.75),(9.45,.35,1.5),w,.08);box((0,8.1,2.9),(9.7,.38,5.8),w,.1);box((0,7.86,4.55),(8.7,.1,1.7),wood(*OAK2,scale=1.5),.04);box((0,7.86,2.55),(8.7,.1,1.7),wood(*OAK2,scale=1.4),.04);box((0,8.1,5.88),(9.9,.55,.2),w,.05)
        soft((0,-.1,2.85),(8.75,15.6,1.9),sab,.16);manta(4.55,-7.95,2.4,4.0,1.55,cob,.2,3);manta(4.6,1.35,3.1,4.12,1.35,sab,.1,8,pie=False,r=.75)
        for s in(-1,1):almohada(s*2.15,5.85,4.45,tela('#f6f5f1','#e9e7e1',60,.3),s*-4,16)
        almohada(.3,4.35,4.75,tela(c2,'#c98a4a',60,.5),7,34,(2.6,1.9,.95))
def tirador(p,h,eje='z'):
    k=mat('#25272c',.35);v=Vector((0,0,1)) if eje=='z' else Vector((1,0,0));p=Vector(p);cyl(p-v*h/2,p+v*h/2,.085,k);[cyl(p+v*s*h*.4,p+v*s*h*.4+Vector((0,.3,0)),.06,k,0) for s in(-1,1)]
def armario(x,y,rot,w=10):
    with at((x,y,0),(0,0,rot)):
        m=wood(*OAK,axis='Z');d=wood(*OAK2,axis='Z',scale=1.25);h=wood(*OAK,scale=1.3);n=mat('#2b2018',.9)
        box((0,.1,10.3),(w,5.2,19.4),m,.06);box((0,0,.45),(w-.3,5.2,.9),n,.03);box((0,-.05,20.2),(w+.4,5.8,.45),h,.08);box((0,0,20.5),(w+.1,5.5,.2),h,.04)
        for s in(-1,1):
            cx=s*w/4;aw=w/2-.16;box((cx,-2.72,10.35),(aw,.3,18.9),d,.05)
            for zc,hh in((15.2,8.2),(5.6,8.4)):
                for q in(-1,1):box((cx+q*(aw/2-.42),-2.95,zc),(.62,.18,hh),m,.05);box((cx,-2.95,zc+q*(hh/2-.31)),(aw-.24,.17,.62),h,.05)
                box((cx,-2.9,zc),(aw-2.1,.1,hh-1.9),d,.04)
            tirador((s*.42,-3.32,10.4),2.6)
        box((0,-2.6,10.35),(.1,.2,18.9),n,0)
        # encima: una maleta y una caja
        box((-2,.2,21.7),(4.6,3.4,2.1),mat('#3c4f5e',.6),.3);[box((-2+s*1.3,.2,21.7),(.3,3.46,2.16),mat('#7a4e2c',.6),.04) for s in(-1,1)];box((2.6,.3,21.35),(3,2.8,1.5),mat('#b98d5f',.9),.05);box((2.6,.3,22.12),(3.04,.35,.03),mat('#d9c39a',.6),0)
def libro_fila(x0,x1,y,z,rs):
    C=['#a63d3d','#2f5a94','#d6a23c','#3f7a58','#ded8c8','#6a4d92','#273244','#c97a4a','#1f6f78','#8a2f55'];x=x0;rs=random.Random(rs)
    while x<x1-.22:
        w=rs.uniform(.15,.36);h=rs.uniform(1.35,2.15);d=rs.uniform(1.3,1.7);c=rs.choice(C);inc=rs.random()<.06
        with at((x+w/2,y-.9+d/2+.1,z),(0,-9 if inc else 0,0)):
            box((0,0,h/2),(w*.95,d,h),mat(c,.6),.03);box((0,.03,h/2),(w*.7,d-.02,h+.012),mat('#efe8d8',.9),0)
            if rs.random()<.6:[box((0,-d/2-.006,h*q),(w*.95,.02,.07),mat('#e8cf8a',.5),0) for q in(.2,.8)]
            elif rs.random()<.6:box((0,-d/2-.006,h*.62),(w*.6,.02,h*.3),mat('#f3efe4',.8),0)
        x+=w+(.12 if inc else .004)
def repisa(x,y,rot):
    with at((x,y,0),(0,0,rot)):
        w=wood(*OAK);v=wood(*OAK,axis='Z');bk=wood('#8f673c','#a87c4b','#b98d5a',axis='Z',scale=.8)
        for s in(-1,1):box((s*4.6,0,8),(.32,2.7,16),v,.04)
        for i in range(5):box((0,.02,.4+i*3.85),(8.95,2.6,.3),w,.04)
        box((0,1.27,8),(9.2,.1,15.8),bk,0);box((0,0,16.1),(9.7,2.9,.25),w,.06);box((0,-1.1,.12),(8.9,.2,.3),w,0)
        libro_fila(-4.3,.3,.1,.56,1);libro_fila(1.5,3.2,.1,.56,2);[box((-1.2+4.6,.1,.75+i*.34),(1.7,1.5,.32),mat(c,.6),.03,rot=(0,0,r)) for i,(c,r) in enumerate((('#a63d3d',4),('#ded8c8',-6),('#2f5a94',9)))]
        libro_fila(.4,4.2,.1,8.26,3);box((-2.8,.2,8.95),(1.9,1.4,1.4),mat('#1d1f24',.6),.12);ring((-2.8,-.52,9.0),.42,.06,mat('#5b6068',.4));cyl((-2.8,-.5,9.0),(-2.8,-.54,9.0),.36,mat('#33363d',.7),0)
def mesita(x,y):
    with at((x,y,0)):
        w=wood(*OAK);d=wood(*OAK2,scale=1.4);box((0,0,2.35),(3.3,3.1,3.7),wood(*OAK,axis='Z'),.06);box((0,-.02,4.3),(3.6,3.4,.24),w,.07);[box((sx*1.4,sy*1.3,.25),(.3,.3,.5),w,.03) for sx in(-1,1) for sy in(-1,1)]
        for z in(3.25,1.5):box((0,-1.6,z),(2.95,.16,1.55),d,.05);cyl((0,-1.68,z),(0,-1.95,z),.13,mat('#25272c',.4));ball((0,-1.98,z),.17,mat('#25272c',.4),n=8)
        br=mat('#b08a45',.4);lathe([(0,0),(.75,0),(.72,.12),(.2,.25),(.13,.5),(.34,.85),(.38,1.15),(.13,1.6),(.1,2.0),(0,2.0)],br,(-.15,.35,4.42));lathe([(1.3,0),(.92,1.75),(.88,1.75),(1.26,0)],mat('#ffe9c4',.9,e=.75),(-.15,.35,6.1));box((1.05,-.7,4.56),(1.0,1.4,.24),mat('#2f5a94',.6),.03,rot=(0,0,14));box((1.05,-.7,4.76),(.95,1.3,.16),mat('#ded8c8',.6),.03,rot=(0,0,6))
def cajas(x,y):
    c=mat('#b48a5c',.9,bump=.3,bs=30);c2=mat('#a67c4f',.9,bump=.3,bs=30);ci=mat('#cdb48a',.5);et=mat('#eceae4',.7);tn=mat('#3a2f25',.8)
    for dx,dy,z,s,r in((0,0,1.3,2.6,8),(2.9,.6,1.1,2.2,-12),(.6,.2,3.5,1.9,20)):
        with at((x+dx,y+dy,z),(0,0,r)):
            box((0,0,0),(s*1.25,s,s),c,.05);[box((0,q*s*.252,s/2+.012),(s*1.25,s*.49,.03),c2,.012) for q in(-1,1)];box((0,0,s/2+.035),(s*1.262,.34,.02),ci,0);[box((q*(s*.627),0,s*.3),(.02,.34,s*.42),ci,0) for q in(-1,1)];box((-s*.3,s/2+.012,-.1*s),(s*.42,.02,s*.3),et,0)
            [box((-s*.3-s*.05+i*.02,s/2+.026,-.05*s-i*.13),(s*(.28-.05*(i%2)),.01,.045),tn,0) for i in range(3)];[box((s*.36+i*.2,s/2+.014,-s*.2),(.07,.012,.42),tn,0) for i in(0,1)]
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
    br=mat('#b08a45',.4);cyl((x,y,H-.25),(x,y,H),.7,br,.05);cyl((x,y,H-1.1),(x,y,H-.2),.09,br);lathe([(2.5,0),(2.45,.2),(2.1,.95),(1.2,1.3),(0,1.35)],mat('#f3ead6',.8),(x,y,H-2.3));lathe([(0,-.42),(1.3,-.3),(2.1,-.05),(2.4,.05)],mat('#fff0d0',e=5),(x,y,H-2.25));ring((x,y,H-2.25),2.46,.07,br,rot=(0,0,0))
