# uso: python calle.py salida [prueba]   -> calle.glb (n cerca, l lejos, k coche que pasa) y calle-n/l-0..3.webp: la calle de la ventana, ya iluminada para cada momento del día
# Se modela en metros: x a los lados, y alejándose de la ventana, z arriba (0 = piso del cuarto, que está en un primer piso).
import sys;ARG=sys.argv[1:];sys.argv=['x',ARG[0]]
import glb,kit;from glb import *
from mathutils import noise as NZ
import numpy as np
box,cyl,lathe,ring=box2,cyl2,lathe2,ring2
OUT=ARG[0];PR=len(ARG)>1;SPP=int(os.environ.get('SPP','48'));TX=int(os.environ.get('TX','2048'));G=-2.9;rs=random.Random(4)
VEN=[] # materiales de ventana que se prenden de noche
def mm(nm,c1,c2=None,s=3,s2=None,br=None,r=.9,det=8):
    """color con manchas; br=(ancho,alto,junta) agrega hiladas (ladrillo, tejas, tablas)"""
    k=('mm',nm,c1,c2,s,br)
    if k in kit._m:return kit._m[k]
    M,t,B=nodes('hoja' if nm=='hoja' else 'mm');L=t.links.new;co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=.65;L(co.outputs['Object'],n.inputs['Vector']);rp=ramp(t,[(.3,c2 or c1),(.68,c1)]);L(n.outputs[0],rp.inputs[0]);o=rp.outputs[0]
    if br:
        w,h,cj=br[:3];b=t.nodes.new('ShaderNodeTexBrick');b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=w;b.inputs['Row Height'].default_value=h;b.inputs['Mortar Size'].default_value=br[3] if len(br)>3 else h*.07;b.inputs['Mortar Smooth'].default_value=.3;b.inputs['Color1'].default_value=(1,1,1,1);b.inputs['Color2'].default_value=(.72,.72,.72,1);b.inputs['Mortar'].default_value=hx(cj);b.offset=.5;uo=t.nodes.new('ShaderNodeUVMap');uo.uv_map='orig';L(uo.outputs[0],b.inputs['Vector']);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(o,x.inputs[6]);L(b.outputs[0],x.inputs[7]);o=x.outputs[2]
    L(o,B.inputs['Base Color']);B.inputs['Roughness'].default_value=r;B.inputs['Specular IOR Level'].default_value=.1;kit._m[k]=M;return M
P=lambda c,r=.7:mat(c,r,spec=.1)
def cristal(i):
    """vidrio que refleja el cielo; de noche unas cuantas ventanas quedan prendidas"""
    M,t,B=nodes('cristal');c=['#9fc0da','#7fa5c4','#b7cfe0'][i%3];co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.1;n.inputs['Detail'].default_value=2;rp=ramp(t,[(.42,'#34495c'),(.56,c)]);t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],rp.inputs[0]);t.links.new(rp.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.6;B.inputs['Emission Color'].default_value=hx(['#ffd08a','#ffe0ae','#ffc274'][i%3]);B.inputs['Emission Strength'].default_value=0;VEN.append((B,rs.random()));return M
def prisma(pf,x0,x1,ma,eje='x'):
    """extruye un perfil (y,z) a lo largo de x"""
    bm=bmesh.new();uv=bm.loops.layers.uv.new();q=(lambda x,y,z:(x,y,z)) if eje=='x' else (lambda x,y,z:(y,x,z));A=[bm.verts.new(q(x0,*p)) for p in pf];B=[bm.verts.new(q(x1,*p)) for p in pf];bm.faces.new(A);bm.faces.new(B[::-1]);n=len(pf)
    for i in range(n):bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    for f in bm.faces:
        N=f.normal;t=Vector((0,0,1)) if abs(N.z)<.95 else Vector((0,1,0));u=t.cross(N).normalized();v=N.cross(u)
        for l in f.loops:l[uv].uv=(l.vert.co.dot(u),l.vert.co.dot(v))
    return bm_obj(bm,ma,smooth=0)
def ventana(x,y,z,w,h,fr,i,pers=None,ejey=False):
    with at((x,y,z),(0,0,90 if ejey else 0)):
        box((0,.02,0),(w,.06,h),cristal(i),0)
        for s in(-1,1):box((s*w/2,-.03,0),(.11,.12,h+.11),fr,.02);box((0,-.03,s*h/2),(w+.11,.12,.11),fr,.02)
        box((0,-.03,0),(.06,.09,h),fr,0);box((0,-.03,h*.12),(w,.09,.05),fr,0);box((0,-.09,-h/2-.09),(w+.35,.26,.08),fr,.02)
        if pers:
            for s in(-1,1):box((s*(w/2+.28),-.03,0),(.40,.07,h+.1),pers,.02);[box((s*(w/2+.28),-.075,-h/2+.12+j*(h-.2)/8),(.32,.04,.06),pers,0) for j in range(9)]
def casa(x,y,w,f,pisos,mu,te,fr,pers=None,puerta='#7a2f2a',frontal=True,garaje=0,porche=True,lejos=False,rot=0):
    H=2.75*pisos+.35;al=.62*(w if frontal else f)/2;ov=.45
    with at((x,y,G),(0,0,rot)):
        base=P('#8d8a84');box((0,f/2,.2),(w+.1,f+.1,.4),base,0)
        if frontal:prisma([(-w/2,.4),(w/2,.4),(w/2,H),(0,H+al),(-w/2,H)],0,f,mu,'y')
        else:prisma([(0,.4),(f,.4),(f,H),(f/2,H+al),(0,H)],-w/2,w/2,mu)
        a=w/2 if frontal else f/2;L=math.hypot(a,al);k=al/a
        for s in(-1,1): # faldones con grosor
            q=[(0,al+.16),(s*(a+ov),-ov*k+.16),(s*(a+ov),-ov*k),(0,al)]
            if frontal:prisma([(u,H+v) for u,v in q],-ov,f+ov,te,'y')
            else:prisma([(u+f/2,H+v) for u,v in q],-w/2-ov,w/2+ov,te)
        if frontal:
            for s in(-1,1):
                d=math.degrees(math.atan2(al,a));box((s*(a+ov)/2,-ov-.03,H+al/2-ov*k/2+.03),(L+ov*1.15,.07,.24),fr,.02,rot=(0,s*d,0));cyl((s*(a+ov+.04),-ov,H-ov*k+.03),(s*(a+ov+.04),f+ov,H-ov*k+.03),.075,fr,0);cyl((s*(w/2-.06),-.08,.4),(s*(w/2-.06),-.08,H-.1),.05,fr,0)
        else:box((0,-ov-.03,H-ov*k+.05),(w+2*ov,.08,.22),fr,.02);cyl((-w/2-ov,-ov-.1,H-ov*k+.08),(w/2+ov,-ov-.1,H-ov*k+.08),.075,fr,0);cyl((w/2-.1,-.08,.4),(w/2-.1,-.08,H-.1),.05,fr,0)
        ch=mm('lad','#9a5a48','#7d4436',4,br=(.24,.08,'#b9ada0'));cx=w*.24;box((cx,f*.5,H+al*.75+.5),(.75,.6,1.9),ch,0);box((cx,f*.5,H+al*.75+1.48),(.9,.75,.12),P('#a7a39c'),.02);[cyl((cx+s*.17,f*.5,H+al*.75+1.5),(cx+s*.17,f*.5,H+al*.75+1.82),.11,P('#a5573f'),0) for s in(-1,1)]
        n=0;px=-w*.18 if garaje else 0;gx=w*.27
        for p in range(pisos):
            z=.4+2.75*p+1.45;xs=[-w*.31,w*.31] if w<9.5 else [-w*.36,-w*.12,w*.12,w*.36]
            for xx in xs:
                if p==0 and (abs(xx-px)<1.3 or garaje and xx>w*.05):continue
                ventana(xx,0,z,1.35 if w<9.5 else 1.15,1.35,fr,rs.randrange(9),pers)
            if p and w<9.5:ventana(0,0,z,.9,1.2,fr,rs.randrange(9),None)
            for s in(-1,1):[ventana(s*(w/2+.01),f*q,z,1.0,1.25,fr,rs.randrange(9),None,True) for q in(.28,.7)] if not lejos else 0
        if frontal and al>1.6:ventana(0,0,H+al*.36,.85,.85,fr,rs.randrange(9))
        if lejos:return
        d=P(puerta,.5);box((px,-.02,1.5),(1.05,.12,2.15),d,.02);[box((px+s*.24,-.09,z),(.32,.03,.75),d,.02) for s in(-1,1) for z in(1.05,2.0)];[box((px+s*.6,-.04,1.52),(.13,.16,2.25),fr,.02) for s in(-1,1)];box((px,-.04,2.68),(1.35,.16,.16),fr,.02);ball((px+.4,-.12,1.45),.05,P('#c9a24a'),n=6)
        lu=mat('#ffdf9e',e=1);lu.name='farol';box((px+.95,-.12,2.2),(.16,.16,.26),lu,.02)
        if porche:
            box((px,-.95,.22),(3.4,1.9,.44),mm('tab','#a58a6c','#8b7257',5,br=(4,.14,'#5a4a3a')),0);prisma([(-2.15,2.75),(-2.15,2.9),(.0,3.5),(0,3.3)],px-1.95,px+1.95,te);box((px,-1.98,2.72),(3.6,.12,.18),fr,.02)
            for s in(-1,1):
                box((px+s*1.55,-1.8,1.6),(.15,.15,2.3),fr,.02)
                for i in range(6):box((px+s*(.72+i*.14),-1.8,.86),(.045,.045,.8),fr,0)
                box((px+s*1.12,-1.8,1.28),(.9,.08,.07),fr,0)
            [box((px,-2.05-i*.3,.33-i*.12),(1.3,.32,.13),base,0) for i in range(3)]
        if garaje:
            box((gx,-.04,1.4),(2.75,.1,2.1),P('#e6e3dc'),.02);[box((gx,-.10,.55+i*.5),(2.6,.03,.42),P('#dcd8cf'),.015) for i in range(4)];box((gx,-.05,2.53),(3.0,.14,.16),fr,.02)
def hoja(c1,c2):return mm('hoja',c1,c2,7,det=10)
def follaje(p,r,ma,s=(1,1,1),n=4,sem=0,am=.34):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1)
    for v in bm.verts:
        d=v.co.normalized();a=NZ.fractal(d*1.7+Vector((sem,0,0)),1,2,2)*.35+NZ.cell(d*7+Vector((sem,3,0)))*am*.35+NZ.noise(d*9+Vector((0,sem,0)))*am*.55;v.co=Vector((d.x*s[0],d.y*s[1],d.z*s[2]))*r*(1+a)
    o=bm_obj(bm,ma,smooth=0);o.location=p;return o
def arbol(x,y,h,ma,sem,anch=1.0,z=None):
    z=G if z is None else z;co=mm('corteza','#6d5644','#4a382b',9);q=random.Random(sem);k=h/6;B=[]
    def rama(p,d,L,r,n):
        a=Vector(p);m=a+d*L*.5+Vector((q.uniform(-.06,.06),q.uniform(-.06,.06),0))*L;b=a+d*L;tube([tuple(a),tuple(m),tuple(b)],r,co,smooth=True)
        if n==0:B.append(b);return
        g=q.uniform(0,6.28);c=3 if n>1 else 2+(q.random()<.55)
        for i in range(c):
            t=g+i/c*2*pi+q.uniform(-.35,.35);ab=q.uniform(.55,.95);v=(d*math.cos(ab)+Vector((math.cos(t)*anch,math.sin(t)*anch,.12))*math.sin(ab)).normalized();v.z=max(v.z,.08);v.normalize();rama(b-d*L*q.uniform(0,.18),v,L*q.uniform(.60,.78),r*.62,n-1)
    rama((x,y,z-.1),Vector((q.uniform(-.05,.05),q.uniform(-.05,.05),1)).normalized(),h*.36,.15*k,3)
    for i,b in enumerate(B):follaje(tuple(b),h*q.uniform(.085,.125),ma,(1.12,1.12,.86),2,sem+i*1.7,.2)
    follaje((x,y,z+h*.70),h*.16*anch,ma,(1,1,1.1),2,sem,.2)
def pino(x,y,h,ma,sem):
    cyl((x,y,G),(x,y,G+h*.3),.13,mm('corteza','#6d5644','#4a382b',9),0)
    for i in range(6):
        t=i/6;bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=22,radius1=h*.21*(1-t*.8),radius2=h*.02,depth=h*.27)
        for v in bm.verts:a=math.atan2(v.co.y,v.co.x);k=1+(.22*math.sin(a*7+i+sem) if v.co.z<0 else 0);v.co=Vector((v.co.x*k,v.co.y*k,v.co.z-(.12*abs(math.sin(a*7+i+sem)) if v.co.z<0 else 0)))
        o=bm_obj(bm,ma,smooth=0);o.location=(x,y,G+h*(.24+t*.74))
def seto(x0,x1,y,h,ma,an=.55):
    n=max(6,int((x1-x0)*7));bm=bmesh.new();V=[];pf=[(-an/2,0),(-an/2,h*.5),(-an*.42,h*.93),(0,h),(an*.42,h*.93),(an/2,h*.5),(an/2,0)]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;V.append([bm.verts.new((x,y+a+NZ.noise(Vector((x*3.1,a*4,b*4)))*.11,G+b+(NZ.noise(Vector((x*4.3,a*5,9)))*.09 if b>0 else 0))) for a,b in pf])
    for a,b in zip(V,V[1:]):[bm.faces.new((a[j],b[j],b[j+1],a[j+1])) for j in range(len(pf)-1)]
    bm.faces.new(V[0]);bm.faces.new(V[-1][::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm_obj(bm,ma,smooth=0)
def valla(x0,x1,y,c,hueco=None):
    m=P(c)
    for z in(.28,.72):
        for a,b in([(x0,x1)] if not hueco else [(x0,hueco[0]),(hueco[1],x1)]):box(((a+b)/2,y+.04,G+z),(b-a,.05,.09),m,0)
    n=int((x1-x0)/.19)
    for i in range(n+1):
        x=x0+i*.19
        if hueco and hueco[0]<x<hueco[1]:continue
        prisma([(x-.055,G+.06),(x+.055,G+.06),(x+.055,G+.92),(x,G+1.0),(x-.055,G+.92)],y-.02,y+.02,m,'y')
def coche(x,y,c,rot=0,z=None,luz=0):
    """carrocería de una pieza: secciones a lo largo del auto, suavizadas; los vidrios son caras del techo"""
    with at((x,y,G if z is None else z),(0,0,rot)):
        b=P(c,.35);k=P('#121418',.6);g=mat('#2c3b49',.2,spec=.3);cr=P('#c3c8ce',.35)
        # x, medio ancho, piso, cintura, techo, medio ancho del techo
        E=[(-2.20,.62,.42,.80,.84,.55),(-2.12,.80,.34,.90,.95,.66),(-1.72,.86,.30,.95,1.02,.68),(-1.18,.88,.28,.95,1.38,.60),(-.55,.88,.28,.94,1.46,.60),(-.02,.88,.28,.93,1.45,.60),(.45,.88,.28,.92,1.36,.61),(1.02,.88,.28,.90,.96,.70),(1.50,.87,.30,.84,.89,.68),(2.02,.82,.34,.70,.76,.62),(2.20,.60,.40,.60,.64,.50)]
        bm=bmesh.new();F=[]
        for u,w,p0,ci,te,wt in E:F.append([bm.verts.new((u,a,h)) for a,h in((w*.80,p0),(w*.985,p0+.10),(w,(p0+ci)/2),(w*.965,ci),(wt,te-.035),(wt*.55,te),(-wt*.55,te),(-wt,te-.035),(-w*.965,ci),(-w,(p0+ci)/2),(-w*.985,p0+.10),(-w*.80,p0))])
        for q,(A,B) in enumerate(zip(F,F[1:])):
            for h in range(11):
                f=bm.faces.new((A[h],B[h],B[h+1],A[h+1]));lado=h in(3,7);arr=h in(4,5,6);f.material_index=1 if (lado and 2<=q<=6) or (arr and q in(2,6)) else 0
        bm.faces.new(F[0]);bm.faces.new(F[-1][::-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);cl=bm.edges.layers.float.new('crease_edge')
        for e in bm.edges:
            if len({f.material_index for f in e.link_faces})>1:e[cl]=.75
        o=bm_obj(bm,b,sub=2);o.data.materials.append(g)
        for s in(-1,1):
            for u,r in((-1.38,0),(-.42,0),(.52,0)):box((u if u>-1 else -1.30,s*.775,1.17),(.075,.05,.46),b,.01,rot=(-s*22,0,0)) # parantes
            for u in(-1.36,1.40):cyl((u,s*.80,.36),(u,s*.895,.36),.405,k,0);cyl((u,s*.70,.33),(u,s*.915,.33),.33,k,.03);cyl((u,s*.90,.33),(u,s*.925,.33),.215,cr,0);[box((u+math.cos(t)*.11,s*.928,.33+math.sin(t)*.11),(.17,.012,.045),P('#8d9299',.4),0,rot=(0,-math.degrees(t),0)) for t in[v*2*pi/5+.3 for v in range(5)]];cyl((u,s*.92,.33),(u,s*.94,.33),.05,k,0)
            box((0,s*.882,.40),(2.05,.03,.10),k,.01);box((-.45,s*.888,.62),(.012,.012,.55),k,0);box((.62,s*.888,.60),(.012,.012,.52),k,0);[box((v,s*.89,.80),(.17,.03,.032),cr,0) for v in(-.70,.30)];box((.70,s*.97,.98),(.13,.19,.12),b,.04)
            f=mat('#fff4d8',e=1.0);f.name='faro';t=mat('#d8262c',e=1.0);t.name='faro';box((2.09,s*.60,.63),(.14,.36,.11),f,.04,rot=(0,0,-s*16));box((-2.13,s*.62,.76),(.10,.34,.13),t,.04,rot=(0,0,s*14))
        box((2.17,0,.50),(.08,1.0,.13),k,.03);box((-2.17,0,.40),(.10,1.1,.12),k,.03);box((-2.2,0,.62),(.03,.46,.12),P('#f2f2ee'),0);box((2.22,0,.40),(.03,.46,.11),P('#f2f2ee'),0)
def poste(x,y):
    m=P('#3a3f47',.5);cyl((x,y,G),(x,y,G+.5),.12,m,.02);cyl((x,y,G),(x,y,G+5.4),.065,m,0,r2=.05);s=-1 if y>11 else 1;tube([(x,y,G+5.3),(x,y+s*.25,G+5.75),(x,y+s*1.1,G+5.85)],.045,m,smooth=True);box((x,y+s*1.35,G+5.83),(.26,.62,.12),m,.03);l=mat('#ffe2ac',e=1.0);l.name='farola';box((x,y+s*1.35,G+5.755),(.2,.5,.04),l,0);FA.append((x,y+s*1.35,G+5.6))
FA=[]
def cerca():
    FA.clear();ac=mm('acera','#b9b6ae','#a19e96',3,br=(1.2,1.2,'#77746d',.02));as_=mm('asfalto','#5b5e63','#4a4d52',6,det=12);bo=P('#c4c1b9')
    fr=P('#f2f0ea');X=34
    box((0,7.1,G-.03),(2*X,1.9,.14),ac,0);box((0,8.12,G-.02),(2*X,.18,.18),bo,.02);box((0,11,G-.09),(2*X,5.8,.1),as_,0);box((0,13.88,G-.02),(2*X,.18,.18),bo,.02);box((0,14.9,G-.03),(2*X,1.9,.14),ac,0)
    [box((-X+2+i*4,11,G-.035),(2,.13,.012),P('#d9d5c4'),0) for i in range(17)];[box((0,y,G-.035),(2*X,.09,.012),P('#c9c6ba'),0) for y in(8.45,13.55)];cyl((3.2,10.2,G-.04),(3.2,10.2,G-.028),.34,P('#3c3f43'),0)
    # las cinco casas de enfrente
    te=lambda a,b:mm('teja',a,b,3,br=(.34,.22,'#4c4c50',.02));tb=lambda a,b:mm('tabla',a,b,2,br=(9,.17,'#8b8b8b',.012));est=lambda a,b:mm('estuco',a,b,1.5)
    casa(-26,20.5,9,9,2,est('#e9d9b8','#d9c69f'),te('#8b4f3c','#6e3b2d'),fr,P('#5f7a55'),'#5f7a55',True)
    casa(-13.2,19.4,8.6,8.5,2,tb('#c9d8e2','#b4c6d3'),te('#5b626c','#454b54'),fr,P('#33475b'),'#a33d33',True)
    casa(.4,20.2,11,8,1,mm('lad','#b06a50','#91503b',4,br=(.24,.08,'#cfc4b6')),te('#5e5049','#463a34'),fr,None,'#2f5d50',False,garaje=1)
    casa(14.2,19.6,8.4,8.5,2,tb('#f1ece0','#e0d9c9'),te('#7c4a3a','#5f362a'),fr,P('#7a3530'),'#2f4d6b',True)
    casa(27,20.4,10.4,8.5,2,est('#cfd3c4','#bcc1b0'),te('#565c66','#40454d'),fr,P('#4d5560'),'#8a5a2f',False,garaje=1)
    # senderos y entradas
    for x,w in((-26,1.2),(-13.2,1.2),(-1.6,1.2),(14.2,1.2),(25.1,1.2)):box((x,17.2,G+.0),(w,3.4,.05),ac,0)
    for x in(3.4,29.8):box((x,18,G+.005),(3.0,4.5,.05),mm('entrada','#aaa79f','#918e86',3),0);box((x,14.9,G+.05),(3.2,1.8,.02),P('#a9a69e'),0)
    V1,V2,V3,V4=hoja('#7fae45','#3c6b26'),hoja('#93b04a','#54772a'),hoja('#5f8f45','#2f5a2a'),hoja('#4f7a48','#264a2c')
    valla(-19.2,-7.6,16.1,'#f4f2ec',(-14,-12.4));valla(8.6,19.6,16.1,'#efe9da',(13.4,15.0));seto(-33,-27,16.2,.9,V3);seto(-25,-20.2,16.2,.9,V3);seto(-6.8,-2.6,16.2,.75,V1);seto(5.6,8,16.2,.75,V1);seto(20.6,24.2,16.2,1.0,V4)
    # nuestro jardín: seto y arbolitos justo abajo
    seto(-12,-1.6,5.7,1.05,V1,.7);seto(.6,12,5.7,1.05,V1,.7);arbol(-6.8,4.3,4.6,V2,3,.9);arbol(7.4,4.0,5.2,V1,7,.95)
    arbol(-19.8,17.4,7.2,V1,11);arbol(-6.6,18.2,6.2,V3,13,.95);arbol(8.0,18.6,6.8,V2,17);arbol(20.4,18.0,7.4,V1,19);arbol(-31.5,17.5,6.5,V3,23);arbol(32.6,17.5,6.6,V2,29)
    for i,(x,y,r) in enumerate(((-16.6,18.8,.55),(-9.9,18.8,.5),(-4.4,19.4,.5),(-3.4,19.3,.38),(1.0,19.4,.42),(11,18.9,.5),(17.3,18.9,.55),(22.6,19.6,.55),(-23,19.8,.55),(-29,19.8,.5))):
        follaje((x,y,G+r*.7),r,(V1,V3,V2)[i%3],(1.15,1,.85),3,i+40)
        if i%2:[ball((x+rs.uniform(-r,r)*.8,y-r*.75,G+r*rs.uniform(.6,1.3)),.055,P(rs.choice(['#e85a6e','#f4d24a','#f2f2f2','#c25ad0'])),n=5) for _ in range(14)]
    for x,y in((-9.4,14.45),(10.9,14.45),(-21.6,7.6),(23.2,7.6)):poste(x,y)
    coche(-4.2,12.9,'#b23a34',180,G-.04);coche(17.6,12.9,'#e4e4e0',180,G-.04);coche(3.4,17.6,'#3f6896',-90,G+.03);coche(-15,9.1,'#4a5058',0,G-.04)
    # buzón, cubos, boca de incendio
    for x,c in((-11.6,'#2f5a94'),(12.7,'#a33d33'),(-3.1,'#3b3f46')):cyl((x,15.95,G),(x,15.95,G+1.0),.045,P('#7a5c42'),0);box((x,15.95,G+1.12),(.22,.46,.26),P(c,.5),.06)
    for i,c in enumerate(('#2f6b45','#2f4d6b')):box((6.6+i*.75,19.3,G+.55),(.58,.62,1.0),P(c),.05,taper=(1.1,1.1));box((6.6+i*.75,19.3,G+1.1),(.66,.72,.1),P(c),.04)
    cyl((-7.4,14.35,G),(-7.4,14.35,G+.62),.12,P('#c4352c'),.03);ball((-7.4,14.35,G+.62),.13,P('#c4352c'),n=8);cyl((-7.62,14.35,G+.42),(-7.18,14.35,G+.42),.06,P('#d9b23a'),0)
# pasto: (y inicial, y final, v inicial, v final) de cada franja; el dibujo de luz es un plano visto desde arriba
FR_=[(-.1,6.12,.01,.33),(15.83,21.5,.35,.70),(21.5,34.2,.72,.94)]
def pasto():
    cs=mm('cesped','#86a94f','#5b7f38',.55,det=12)
    for a,b,_,_2 in FR_:
        bm=bmesh.new();N=68;M_=max(3,int(b-a));V=[[bm.verts.new((-34+i,a+(b-a)*j/M_,G)) for i in range(N+1)] for j in range(M_+1)];uv=bm.loops.layers.uv.new();[bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i])) for j in range(M_) for i in range(N)];bm_obj(bm,cs,smooth=0)
    bm=bmesh.new();bm.loops.layers.uv.new();bm.faces.new([bm.verts.new((x,11+y,G+7)) for x,y in((-.4,-.4),(.4,-.4),(.4,.4),(-.4,.4))]);bm_obj(bm,P('#ececec'),smooth=0) # muestra blanca: de ahí sacan la luz las flores
def uvp(x,y):
    for a,b,c,d in FR_:
        if a<=y<=b:return((x+34)/68*.98+.01,c+(d-c)*(y-a)/(b-a))
def hierba(n,l,s_,ojos):
    """briznas, matas y flores; toman la luz ya pintada del suelo en el punto donde nacen"""
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get();T_=[BVHTree.FromObject(o,dg) for o in(n,l)];q=random.Random(12);AB=Vector((0,0,-1));FA_,CO=[],[]
    def libre(x,y):
        h=T_[0].ray_cast(Vector((x,y,G+.62)),AB,.62);return h[0] is None
    def seve(p):
        for e in ojos:
            d=p-e;L=d.length
            if all(t.ray_cast(e,d/L,L-.08)[0] is None for t in T_):return True
        return False
    def mata(x,y,k,alto,ancho,rad,tono):
        u=uvp(x,y)
        if not u or abs(x)>33.8 or not libre(x,y) or not seve(Vector((x,y,G+alto*.8))):return 0
        for i in range(k):
            a=q.uniform(0,2*pi);r=rad*math.sqrt(q.random());bx,by=x+math.cos(a)*r,y+math.sin(a)*r;h=alto*q.uniform(.6,1.15);w=ancho*q.uniform(.7,1.2);t=q.uniform(-.6,.6);c=(math.cos(t)*w/2,math.sin(t)*w/2);le=h*q.uniform(.15,.6);dx,dy=math.cos(a)*le,math.sin(a)*le
            FA_.append(((bx-c[0],by-c[1],G-.02),(bx+c[0],by+c[1],G-.02),(bx+dx,by+dy,G+h)));g=q.uniform(.82,1.18)*tono[0];am=q.uniform(-.06,.12)+tono[1];tip=(g*(.80+am),g*.80,g*(.62-am));CO.append(((.30,.32,.27),(.30,.32,.27),tip,u))
        return 1
    TN=[(1,0),(.92,.03),(1.1,.10),(.8,-.03),(1.05,.05)];n_=[0,0,0]
    for _ in range(9000):n_[0]+=mata(q.uniform(-16,16),q.uniform(.2,6.0),4,q.uniform(.12,.24),.032,.09,q.choice(TN))
    for _ in range(17000):n_[1]+=mata(q.uniform(-33,33),15.9+5.4*q.random()**1.25,4,q.uniform(.12,.24),.045,.13,q.choice(TN))
    for _ in range(1500):n_[1]+=mata(q.uniform(-33,33),q.uniform(21,34),4,q.uniform(.2,.35),.08,.2,q.choice(TN))
    # yerbas más altas, en grupos, y crecidas al pie de cercas y senderos
    for _ in range(150):
        x,y=(q.uniform(-14,14),q.uniform(.6,5.6)) if q.random()<.35 else(q.uniform(-32,32),q.uniform(16,20))
        for _ in range(q.randint(2,5)):n_[2]+=mata(x+q.gauss(0,.28),y+q.gauss(0,.22),7,q.uniform(.26,.46),.05,.10,q.choice([(1.12,.12),(.85,-.02),(1.05,.16)]))
    for _ in range(170): # nuestro jardín, que se ve de cerca
        x,y=q.uniform(-13,13),q.uniform(.5,5.5);t=q.choice([(1.25,.16),(1.15,.05),(.8,-.04),(1.2,.22)])
        for _ in range(q.randint(2,6)):n_[2]+=mata(x+q.gauss(0,.2),y+q.gauss(0,.16),8,q.uniform(.30,.55),.042,.09,t)
    for x0,x1 in((-12,-1.6),(.6,12)): # al pie del seto
        for _ in range(int((x1-x0)*9)):mata(q.uniform(x0,x1),5.7-.42+q.uniform(-.1,.05),5,q.uniform(.2,.42),.036,.07,q.choice(TN))
    for x0,x1,y in((-19.2,-7.6,16.02),(-19.2,-7.6,16.24),(8.6,19.6,16.02),(8.6,19.6,16.24)):
        for _ in range(int((x1-x0)*7)):mata(q.uniform(x0,x1),y+q.uniform(-.05,.05),4,q.uniform(.16,.34),.045,.08,q.choice(TN))
    for x,w in((-26,1.2),(-13.2,1.2),(-1.6,1.2),(14.2,1.2),(25.1,1.2),(3.4,3.0)):
        for s in(-1,1):
            for _ in range(60):mata(x+s*(w/2+q.uniform(.03,.14)),q.uniform(15.9,19.4),4,q.uniform(.12,.28),.045,.07,q.choice(TN))
    BL=((0+34)/68,.975);fl=0
    for _ in range(250):
        x,y=(q.uniform(-13,13),q.uniform(.6,5.4)) if q.random()<.55 else(q.uniform(-31,31),q.uniform(16.3,20));c=q.choice([(.5,.5,.48),(.5,.38,.05),(.5,.42,.08),(.48,.22,.34),(.36,.26,.5)])
        for _ in range(q.randint(2,6)):
            a,b=x+q.gauss(0,.35),y+q.gauss(0,.25);h=q.uniform(.16,.3);z=.045 if y<8 else .06
            if not uvp(a,b) or not libre(a,b) or not seve(Vector((a,b,G+h))):continue
            fl+=1;P0=[(a+z*math.cos(k*pi/2+.4),b-z*.5*math.sin(k*pi/2+.4),G+h+z*.8*math.sin(k*pi/2+.4)) for k in range(4)]
            for tr in((0,1,2),(0,2,3)):FA_.append(tuple(P0[k] for k in tr));CO.append((c,c,c,BL))
    me=bpy.data.meshes.new('h');me.from_pydata([p for f in FA_ for p in f],[],[(i*3,i*3+1,i*3+2) for i in range(len(FA_))]);u=me.uv_layers.new(name='UVMap').data;ca=me.color_attributes.new('Color','FLOAT_COLOR','CORNER').data
    for i,c in enumerate(CO):
        for j in range(3):u[i*3+j].uv=c[3];ca[i*3+j].color=(*[max(0,min(1,v)) for v in c[j]],1)
    me.color_attributes.active_color_index=0;o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);print('hierba',n_,'flores',fl,'tri',len(FA_),flush=True);return o
def lejos():
    fr=P('#e9e7e0');te=lambda a,b:mm('teja',a,b,3,br=(.5,.3,'#4c4c50',.02));E=[('#e4d2b4','#d2bd9b'),('#c5d0d8','#aebcc6'),('#d9b9a0','#c39f84'),('#eeeae0','#d9d3c5'),('#cdd3be','#b8bfa8')];T=[('#8b4f3c','#6e3b2d'),('#5b626c','#454b54'),('#6e5a4f','#54433a')];V=[hoja('#7fae45','#3c6b26'),hoja('#5f8f45','#2f5a2a'),hoja('#4f7a48','#264a2c')]
    box((0,75,G-.06),(170,82,.1),mm('cesped2','#7a9c50','#4f7436',.5,det=12),0);q=random.Random(8)
    for fila,(y,n,d) in enumerate(((39,8,14.5),(54,9,15),(70,11,15))):
        for i in range(n):x=(i-(n-1)/2)*d+q.uniform(-1.5,1.5)+fila*4;casa(x,y+q.uniform(-1.5,1.5),q.uniform(8,10.5),8,q.choice([1,2,2]),mm('est',*q.choice(E),1.5),te(*q.choice(T)),fr,None,'#7a2f2a',q.random()<.6,lejos=True)
        for i in range(n+3):
            x=(i-(n+2)/2)*d*.85+q.uniform(-3,3);h=q.uniform(7,10.5);m=q.choice(V)
            if q.random()<.25:pino(x,y-4.5,h*1.2,V[2],i)
            else:
                yy=y-4.5+q.uniform(-1,1);cyl((x,yy,G),(x,yy,G+h*.5),.18,mm('corteza','#6d5644','#4a382b',9),0);follaje((x,yy,G+h*.66),h*.30,m,(1,1,1.05),3,i+fila*20)
                for k in range(3):a=q.uniform(0,6.3);follaje((x+math.cos(a)*h*.2,yy+math.sin(a)*h*.2,G+h*q.uniform(.5,.72)),h*.18,m,(1,1,.9),3,i*7+k)
    for i in range(34):x=(i-17)*4.6+q.uniform(-1.5,1.5);h=q.uniform(7,12);follaje((x,88+q.uniform(-2,2),G+h*.45),h*.5,q.choice(V),(1,1,1.05),2,i+90)
def tomar(f,nm):
    A=set(bpy.context.scene.objects);f();bpy.context.view_layer.update();L=[o for o in bpy.context.scene.objects if o not in A and o.type in('MESH','CURVE','FONT')] # siempre en el mismo orden: de él depende el acomodo de la textura
    for q in L:
        if q.type=='MESH' and len(q.data.uv_layers):q.data.uv_layers[0].name='orig'
    o=unir(L,nm);bpy.data.batch_remove(L);u=o.data.uv_layers;[u.remove(u[n]) for n in[v.name for v in u if v.name!='orig']];return o
def recortar(o,ojos):
    """quita las caras que nunca se ven desde la ventana"""
    bm=bmesh.new();bm.from_mesh(o.data);D=[f for f in bm.faces if all(f.normal.dot(e-f.calc_center_median())<=0 for e in ojos) or f.calc_center_median().z<G-.08];n=len(bm.faces);bmesh.ops.delete(bm,geom=D,context='FACES');bm.to_mesh(o.data);bm.free();print(o.name,'caras',n,'->',n-len(D),flush=True)
# sol (dirección, fuerza, color, tamaño), cielo (fuerza, arriba, horizonte), farolas, ventanas prendidas, exposición
FASE=[((-.55,.72,-.62),4.2,(1,.95,.86),.01,1.0,'#a9ccff','#e4eef8',0,0,.80),((.86,.34,-.36),5.2,(1,.70,.38),.02,.75,'#9db6e0','#ffd9a8',0,.06,.80),((.12,-.97,-.21),2.6,(1,.52,.28),.06,.62,'#8a80c4','#f7a680',1,.45,1.15),((-.2,-.95,-.26),.22,(.6,.72,1),.03,.085,'#4a66b0','#54689f',1,.55,1.05)]
def fase(k):
    s=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(s.objects) if o.type=='LIGHT'];d,e,c,an,wk,c0,c1,fa,ve,ex=FASE[k]
    kit.world(wk,c1,c0) if 0 else None
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];co=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');r=ramp(t,[(0,c1),(.45,c0)]);t.links.new(co.outputs['Generated'],sp.inputs[0]);t.links.new(sp.outputs[2],r.inputs[0]);t.links.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=wk
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=an;l.color=c;o=bpy.data.objects.new('s',l);s.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(d).to_track_quat('-Z','Y')
    if fa:
        for p in FA:l=bpy.data.lights.new('f','SPOT');l.energy=420 if k==3 else 240;l.color=(1,.74,.42);l.spot_size=2.5;l.spot_blend=.8;l.shadow_soft_size=.25;o=bpy.data.objects.new('f',l);s.collection.objects.link(o);o.location=p
    for B,u in VEN:B.inputs['Emission Strength'].default_value=(.55+u*1.1 if k==3 else .5+u*.8) if u<ve else 0
    for m in bpy.data.materials:
        if m.name.split('.')[0] in('farol','farola','faro') and m.use_nodes:m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(0 if not fa else 3 if m.name.startswith('farola') else 1.6 if m.name.startswith('farol') else .0)
    return ex
def main():
    s=None;reset();random.seed(3);s=bpy.context.scene;n=tomar(cerca,'n');l=tomar(lejos,'l');g=tomar(pasto,'s');k=tomar(lambda:coche(0,0,'#d9a22f',0,0),'k');k.hide_render=True
    ojos=[Vector((x,y,z)) for x in(-2.5,0,2.5) for y,z in((-.2,1.0),(-.2,1.8),(-3.5,1.6))]
    for o in(n,l):recortar(o,ojos)
    reducir(n,95000);reducir(l,52000);u=g.data.uv_layers['orig'];u.name='UVMap'
    for p in g.data.polygons:
        ar=p.center.z>G+1
        for i in p.loop_indices:
            v=g.data.vertices[g.data.loops[i].vertex_index].co
            if ar:u.data[i].uv=(.5+v.x*.05,.975+(v.y-11)*.03)
            else:
                f=next(f for f in FR_ if f[0]<=p.center.y<=f[1]);u.data[i].uv=((v.x+34)/68*.98+.01,f[2]+(f[3]-f[2])*(v.y-f[0])/(f[1]-f[0]))
    print('tri',tris(n),tris(l),tris(k),flush=True);s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','4'));s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.use_denoising=PR;s.view_settings.view_transform='Standard'
    if PR:
        c=bpy.data.cameras.new('c');c.lens=20;co=bpy.data.objects.new('c',c);co.location=(0,-.3,1.5);co.rotation_euler=(R(84),0,R(float(os.environ.get('GIRO','0'))));s.collection.objects.link(co);s.camera=co;n.name='n';HO.update({v.name:[p.index for p in v.data.polygons if v.material_slots[p.material_index].material.name.startswith('hoja')] for v in(n,l)});F_=[hojas(n,int(os.environ.get('NH','11000')),.62,'f'),hojas(l,4500,1.0,'f2')];h=hierba(n,l,g,ojos);[v.data.materials.append(previa()) for v in F_];M,t,B=nodes('h');at_=t.nodes.new('ShaderNodeVertexColor');mx=t.nodes.new('ShaderNodeVectorMath');mx.operation='MULTIPLY';mx.inputs[1].default_value=(.42,.68,.17);t.links.new(at_.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],B.inputs['Base Color']);h.data.materials.append(M);s.render.resolution_x=600;s.render.resolution_y=373;s.cycles.samples=8
        for q in ARG[1]:s.view_settings.exposure=math.log2(fase(int(q)));s.render.filepath=f'{OUT}/p{q}.png';bpy.ops.render.render(write_still=True)
        return
    if os.environ.get('BASE'): # cambia solo la hierba de una calle ya horneada
        h=hierba(n,l,g,ojos);M,t,b=nodes('h');h.data.materials.append(M);h.data.transform(Matrix.Scale(10,4));[bpy.data.objects.remove(v) for v in list(bpy.data.objects) if v!=h];h.name='nueva';bpy.ops.import_scene.gltf(filepath=os.environ['BASE']);N=[v for v in bpy.data.objects if v.type=='MESH' and v!=h];bpy.data.objects.remove(next(v for v in N if v.name=='h'));h.name='h';N=[v for v in bpy.data.objects if v.type=='MESH' and v!=h]
        for v in N:v.data.transform(v.matrix_world);v.matrix_world=Matrix();v.data.transform(Matrix.Scale(10,4))
        print('piezas',[v.name for v in N]);exportar([*N,h],f'{OUT}/calle.glb');print('OK calle',flush=True);return
    import cuartos
    for o in(n,l,k): # el dibujo de ladrillos y tejas usa las coordenadas de origen; la luz se hornea en otras nuevas
        u=o.data.uv_layers;v=u.new(name='UVMap');u.active=v;v.active_render=True;assert[k.name for k in u]==['orig','UVMap'];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=R(66),island_margin=.0008,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
    for o in(n,l):
        hj={i for i,sl in enumerate(o.material_slots) if sl.material.name.startswith('hoja')};HO[o.name]=[p.index for p in o.data.polygons if p.material_index in hj]
    # lo que está cerca ocupa más lugar en la textura
    for o,tam in((n,TX),(l,TX//2)):
        me=o.data;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;escala_uv(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,margin=.0012,scale=True);bpy.ops.object.mode_set(mode='OBJECT')
    for q in(int(c) for c in os.environ.get('FASES','0123')):
        ex=fase(q)
        for o,nm,tam in((n,'n',TX),(l,'l',TX//2),(g,'s',TX//2),(k,'k',256)):
            t0=time.time();n.hide_render=l.hide_render=g.hide_render=o==k;k.hide_render=o!=k;k.location.z=G if 0 else 0
            im=bpy.data.images.new('h',tam,tam,alpha=False,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
            for sl in o.material_slots:t=sl.material.node_tree;h=t.nodes.get('HORNO') or t.nodes.new('ShaderNodeTexImage');h.name='HORNO';h.image=im;t.nodes.active=h
            s.cycles.samples=SPP;s.cycles.use_denoising=False;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='COMBINED',pass_filter={'EMIT','DIRECT','INDIRECT','DIFFUSE'},margin=6,use_clear=True)
            A=pix(im);x=A[...,:3]*ex;A[...,:3]=np.where(x>.8,.8+(x-.8)/(1+(x-.8)/.5),x)*2;im.pixels.foreach_set(A.ravel());im.update();cuartos.quitar_ruido(im,tam,f'{OUT}/calle-{nm}-{q}',80);bpy.data.images.remove(im);print(nm,q,round(time.time()-t0),flush=True)
    for o in(n,l,k):o.data.uv_layers.remove(o.data.uv_layers['orig'])
    h=hierba(n,l,g,ojos);f=hojas(n,11000,.62,'f');f2=hojas(l,4500,1.0,'f2');apaga(n);apaga(l)
    bm=bmesh.new();bm.from_mesh(g.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>G+1],context='FACES');bm.to_mesh(g.data);bm.free()
    for nm,o in(('n',n),('l',l),('s',g),('h',h),('k',k),('f',f),('f2',f2)):
        M,t,b=nodes(nm);o.data.materials.clear();o.data.materials.append(M)
        x=bpy.data.objects.get(nm)
        if x and x!=o:x.name='_'+nm # el juego busca las piezas por su nombre exacto
        o.name=nm;assert o.name==nm
        for p in o.data.polygons:p.material_index=0
        o.data.transform(Matrix.Scale(10,4)) # exportar() divide entre 10
        o.hide_render=False
    if '0' not in os.environ.get('FASES','0123'):return
    exportar([n,l,g,h,k,f,f2],f'{OUT}/calle.glb');print('OK calle',flush=True)
def hojas(o,meta,tam,nm):
    """ramitas sobre copas y setos: UVMap toma la luz ya pintada de la copa y 'hoja' el dibujo; vienen mezcladas para poder dibujar solo una parte"""
    me=o.data;ho={i for i,sl in enumerate(o.material_slots) if sl.material and getattr(sl.material,'name','').startswith('hoja')};ho=HO[o.name] if o.name in HO else [p.index for p in me.polygons if p.material_index in ho];oj=Vector((0,0,1.5));q=random.Random(5);ui=me.uv_layers['UVMap'].data if 'UVMap' in me.uv_layers else me.uv_layers[0].data
    W_=[me.polygons[i].area*(2.2 if me.polygons[i].center.z<G+1.25 else 1)/max(5,(me.polygons[i].center-oj).length)**1.6 for i in ho];S=q.choices(ho,W_,k=meta);V,U,H,C=[],[],[],[]
    for i in S:
        f=me.polygons[i];n=f.normal;c=f.center;d=(c-oj).length;bajo=c.z<G+1.25;z=tam*(.5 if bajo else 1)*q.uniform(.75,1.3)*(1+max(0,d-22)*.012);vis=(oj-c).normalized();m=(n*.55+vis*.65+Vector((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-.7,1)))*.62).normalized();t=m.cross(Vector((0,0,1)));t=t.normalized() if t.length>.05 else Vector((1,0,0));b=t.cross(m);g=q.uniform(-1.1,1.1);t,b=t*math.cos(g)+b*math.sin(g),b*math.cos(g)-t*math.sin(g)
        if b.z<0:b=-b
        p=c+n*z*q.uniform(-.1,.42);k,l=q.randrange(2),q.randrange(2);ou=sum((ui[x].uv for x in f.loop_indices),Vector((0,0)))/len(f.loop_indices);v=q.uniform(.78,1.22)*(1.0+.18*max(0,n.z));am=q.uniform(-.07,.07)
        for a,e in((-.5,-.35),(.5,-.35),(.5,.65),(-.5,.65)):V.append(p+t*a*z+b*e*z);U.append(ou);H.append(((a+.5+k)/2,(e+.35+l)/2));w=v*(.80 if e<0 else 1.12);C.append((w*(1+am),w,w*(1-am*1.5),1))
    r=bpy.data.meshes.new(nm);r.from_pydata(V,[],[(i,i+1,i+2,i+3) for i in range(0,len(V),4)]);a=r.uv_layers.new(name='UVMap');b=r.uv_layers.new(name='hoja');a.data.foreach_set('uv',[x for u in U for x in u]);b.data.foreach_set('uv',[x for u in H for x in u]);c=r.color_attributes.new('Color','FLOAT_COLOR','CORNER');c.data.foreach_set('color',[max(0,min(1,x*.7)) if j_<3 else 1 for k in C for j_,x in enumerate(k)]);r.color_attributes.active_color_index=0
    o=bpy.data.objects.new(nm,r);bpy.context.scene.collection.objects.link(o);return o
def apaga(o):
    """la copa de adentro queda en sombra para que las hojas de afuera resalten"""
    me=o.data;c=me.color_attributes.new('Color','FLOAT_COLOR','CORNER');A=np.ones(len(me.loops)*4,'f').reshape(-1,4)
    for i in HO[o.name]:
        for l in me.polygons[i].loop_indices:A[l,:3]=.42
    c.data.foreach_set('color',A.ravel());me.color_attributes.active_color_index=0
HO={}
def previa():
    M,t,B=nodes('previa');L=t.links.new;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(OUT+'/t-hojas.webp'));u=t.nodes.new('ShaderNodeUVMap');u.uv_map='hoja';L(u.outputs[0],i.inputs[0]);v=t.nodes.new('ShaderNodeVertexColor');x=t.nodes.new('ShaderNodeVectorMath');x.operation='MULTIPLY';L(i.outputs[0],x.inputs[0]);L(v.outputs[0],x.inputs[1]);y=t.nodes.new('ShaderNodeVectorMath');y.operation='MULTIPLY';y.inputs[1].default_value=(.9,1.05,.32);L(x.outputs[0],y.inputs[0]);L(y.outputs[0],B.inputs['Base Color']);m=t.nodes.new('ShaderNodeMath');m.operation='GREATER_THAN';m.inputs[1].default_value=.5;L(i.outputs[1],m.inputs[0]);L(m.outputs[0],B.inputs['Alpha']);return M
def escala_uv(o):
    """agranda cada isla según qué tan cerca está de la ventana"""
    me=o.data;u=me.uv_layers['UVMap'].data;n=len(me.polygons);pa=list(range(n));
    def f(a):
        while pa[a]!=a:pa[a]=pa[pa[a]];a=pa[a]
        return a
    E={}
    for p in me.polygons:
        li=list(p.loop_indices)
        for a,b in zip(li,li[1:]+li[:1]):
            k=tuple(sorted(((me.loops[a].vertex_index,round(u[a].uv.x,5),round(u[a].uv.y,5)),(me.loops[b].vertex_index,round(u[b].uv.x,5),round(u[b].uv.y,5)))))
            if k in E:pa[f(p.index)]=f(E[k])
            else:E[k]=p.index
    I={}
    for p in me.polygons:I.setdefault(f(p.index),[]).append(p)
    oj=Vector((0,-1,1.5))
    for L in I.values():
        d=min((p.center-oj).length for p in L);k=1/max(6,d);k*=max(.35,min(1,max(abs((oj-p.center).normalized().dot(p.normal)) for p in L)*1.6))
        for p in L:
            for i in p.loop_indices:u[i].uv=u[i].uv*k*10
if __name__=='__main__':main()
