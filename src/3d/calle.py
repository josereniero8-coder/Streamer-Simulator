# uso: python calle.py salida ver|hornea|arma  -> la calle de la ventana, en 3D y a escala real (metros): calle.glb, calle-l<0,1>.webp (luz) y calle.json
# Ejes de Blender: x igual al juego, y = -z del juego, z = altura. El piso del departamento es z=0 y la vereda está en SU.
# EX = carpeta con lo bajado (Poly Haven, CC0, por el espejo de GitHub zuujis-cc0) y ARB = árboles de arboles.mjs (ez-tree, MIT)
# La luz se hornea separada: cielo, sol de mañana, de tarde y de atardecer, y faroles. El juego las mezcla según la hora y el clima.
import bpy,bmesh,json,math,random,os,sys,glob
import numpy as np
from mathutils import Vector,Matrix
OUT,MODO=sys.argv[1:3];EX=os.environ['EX']+'/ph/';ARB=os.environ['ARB']+'/';RA=os.path.dirname(os.path.abspath(__file__))+'/../..'
SPP=int(os.environ.get('SPP','96'));RES=int(os.environ.get('RES','2048'))
SU=-6.6;R=random.Random(7);pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
# posiciones: nuestra fachada x=-2.25; calle de x -15.75 a -5.75; la avenida sale hacia -x, entre y -12.5 y 5.5 (calzada de -8.5 a 1.5)
XF=-19.25;AY0,AY1=-12.5,5.5
def mt(n,c=(.45,.45,.45)):
    m=bpy.data.materials.get(n)
    if not m:m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.8
    return m
def img(m,f):
    t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f);t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);return i
T=lambda n,k='diff':glob.glob(EX+f'polyhaven-textures-*/{n}/1k/{n}_{k}_1k.jpg')[0]
FA=EX+'polyhaven-models-architecture/modular_urban_apartments_facade/1k/';TF=lambda n:[f for f in glob.glob(FA+'textures/*') if n in f and 'diff' in f][0]
# ---- acumuladores: planos (mapa de luz) y piezas (luz por vértice)
class Malla:
    def __init__(s):s.v=[];s.f=[];s.u=[];s.c=[];s.l=[];s.m=[]
    def cara(s,P,U,m,c,L=None):
        b=len(s.v);s.v+=[tuple(p) for p in P];s.f.append(tuple(range(b,b+len(P))));s.u+=list(U);s.c+=[c]*len(P);s.l+=list(L or [(0,0)]*len(P));s.m.append(m)
    def obj(s,n):
        me=bpy.data.meshes.new(n);me.from_pydata(s.v,[],s.f);N=sorted(set(s.m));[me.materials.append(mt(q)) for q in N];ix={q:i for i,q in enumerate(N)}
        me.polygons.foreach_set('material_index',[ix[q] for q in s.m]);a=me.uv_layers.new(name='UVMap');b=me.uv_layers.new(name='LUZ');k=[i for f in s.f for i in f]
        a.data.foreach_set('uv',np.array(s.u,np.float32)[k].ravel());b.data.foreach_set('uv',np.array(s.l,np.float32)[k].ravel());t=me.color_attributes.new('Color','FLOAT_COLOR','POINT');t.data.foreach_set('color',np.array(s.c,np.float32).ravel());o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);return o
PL,PZ=Malla(),Malla()
class Rec: # rectángulos del mapa de luz, acomodados por estantes
    L=[]
    def __init__(s,w,h,d):s.w,s.h=max(3,math.ceil(w*d)),max(3,math.ceil(h*d));s.W,s.H=w,h;Rec.L.append(s);s.p=(0,0)
    def uv(s,a,b):return(s,a,b)
def acomoda():
    q=1.
    while 1:
        x=y=al=2;ok=1
        for r in sorted(Rec.L,key=lambda r:-r.h):
            w,h=math.ceil(r.w*q)+4,math.ceil(r.h*q)+4
            if x+w>2046:x=2;y+=al;al=0
            r.p=(x+2,y+2);r.q=(w-4,h-4);x+=w;al=max(al,h)
            if y+al>2046:ok=0;break
        if ok:break
        q*=.97
    print('mapa de luz, escala',round(q,3),'alto usado',y+al)
    PL.l=[((r.p[0]+.5+a*(r.q[0]-1))/2048,(r.p[1]+.5+b*(r.q[1]-1))/2048) for r,a,b in PL.l]
def plano(o,U,V,w,h,m,c,d,esc=1.,hue=(),uo=0):
    """rectángulo w x h desde o, con huecos [u0,u1,v0,v1]"""
    o,U,V=Vector(o),Vector(U),Vector(V);r=Rec(w,h,d);us=sorted({0,w,*[x for q in hue for x in q[:2]]});vs=sorted({0,h,*[x for q in hue for x in q[2:4]]})
    for a,b in zip(us,us[1:]):
        for e,f in zip(vs,vs[1:]):
            mu,mv=(a+b)/2,(e+f)/2
            if any(q[0]<mu<q[1] and q[2]<mv<q[3] for q in hue):continue
            Q=((a,e),(b,e),(b,f),(a,f));PL.cara([o+U*x+V*y for x,y in Q],[((x+uo)/esc,y/esc) for x,y in Q],m,c,[(r,x/w,y/h) for x,y in Q])
# ---- piezas sueltas, con su textura o pintadas
CAT={}
def lee(f,pinta=None):
    A=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);N=[o for o in bpy.data.objects if o not in A];bpy.context.view_layer.update()
    for o in N:
        if o.type=='MESH':CAT[o.name]=pieza(o)
    for o in N:bpy.data.objects.remove(o)
def pieza(o,dec=1.,nombre=None,muestrea=None):
    """guarda una malla como listas; dec: cuántos triángulos quedan; muestrea: color de la textura en cada vértice"""
    me=o.data.copy();me.transform(o.matrix_world);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    if dec<1:
        q=bpy.data.objects.new('q',me);sc.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=dec;d.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(q.evaluated_get(dg));bpy.data.objects.remove(q)
    ul=me.uv_layers[0].data if me.uv_layers else None;V={};P=[];U=[];F=[];M=[]
    for f in me.polygons:
        a=[]
        for l in f.loop_indices:
            i=me.loops[l].vertex_index;u=tuple(round(x,4) for x in ul[l].uv) if ul else (0,0);k=(i,u,f.material_index,0 if f.use_smooth else tuple(round(x*1.3) for x in f.normal))
            if k not in V:V[k]=len(P);P.append(tuple(me.vertices[i].co));U.append(u)
            a.append(V[k])
        F.append(a);M.append(o.material_slots[f.material_index].material.name if o.material_slots else '')
    return dict(p=np.array(P),u=U,f=F,m=M)
def pon(q,M,mp,col,uvf=None,cf=None):
    """copia una pieza con la matriz M; mp: material de origen -> del juego; cf(material)->color"""
    W=np.array(M);p=q['p']@W[:3,:3].T+W[:3,3];b=len(PZ.v);PZ.v+=[tuple(x) for x in p];PZ.u+=uvf(q) if uvf else q['u'];PZ.l+=[(0,0)]*len(p);C=[col]*len(p)
    if 'c' in q:C=[tuple(np.array(q['c'][i])*col[:3])+(col[3],) for i in range(len(p))]
    us=np.zeros(len(p),bool);n0=len(PZ.f)
    for f,m in zip(q['f'],q['m']):
        n=next(v for k,v in mp.items() if k in m)
        if n is None:continue
        PZ.f.append(tuple(i+b for i in f));PZ.m.append(n);us[list(f)]=1
        if cf:
            for i in f:C[i]=cf(m,C[i])
    PZ.c+=C
    # se tiran los vértices sin uso
    k=np.cumsum(us)-1
    for i in range(n0,len(PZ.f)):PZ.f[i]=tuple(int(k[j-b])+b for j in PZ.f[i])
    I=np.nonzero(us)[0]
    for L in(PZ.v,PZ.u,PZ.l,PZ.c):L[b:]=[L[b+i] for i in I]
lee(FA+'modular_urban_apartments_facade_1k.gltf')
def corta(n,x0,z0,dec):
    """una pieza del kit en medidas de su panel: x 0..3, y hacia adentro, z desde el piso"""
    q=CAT[n];me=bpy.data.meshes.new('c');me.from_pydata(q['p'].tolist(),[],q['f']);u=me.uv_layers.new();[setattr(u.data[l.index],'uv',q['u'][l.vertex_index]) for l in me.loops];N=sorted(set(q['m']));[me.materials.append(mt('k_'+k)) for k in N];me.polygons.foreach_set('material_index',[N.index(k) for k in q['m']]);me.transform(Matrix.Translation((-x0,0,-z0)));o=bpy.data.objects.new('c',me);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=False
    # lo que mira hacia adentro del edificio no se ve nunca
    r=pieza(o,dec);k=[i for i,f in enumerate(r['f']) if np.cross(r['p'][f[1]]-r['p'][f[0]],r['p'][f[2]]-r['p'][f[0]])[1]<=1e-7];r['f']=[r['f'][i] for i in k];r['m']=[r['m'][i] for i in k];return r
VEN={};HUE={}
for k,(w,x0,z0) in dict(gr=('window_centered_large_02',8,8),ch=('window_centered_small_02',12,8),do=('window_centered_double_02',16,8),pg=('door_centered_large_01',8,0),pc=('door_centered_small_01',12,0)).items():
    q=CAT[('' if k[0]!='p' else '')+w];VEN[k]=corta(w,x0,z0,.32);VEN[k+'L']=corta(w,x0,z0,.09)
    p=CAT['wall_'+w]['p']-[x0,0,z0];i=(p[:,0]>.02)&(p[:,0]<2.98)&(p[:,2]>.02)&(p[:,2]<2.98) if k[0]!='p' else (p[:,0]>.02)&(p[:,0]<2.98)
    # el hueco es donde la pared no tiene vértices: se busca desde el centro de la ventana
    cx=1.5 if k!='do' else None;f=np.array(CAT['wall_'+w]['f']);
    def libre(x,z):
        t=p[f][:,:,[0,2]];a,b,c=t[:,0],t[:,1],t[:,2];s=lambda a,b:(b[:,0]-a[:,0])*(z-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]);A,B,C=s(a,b),s(b,c),s(c,a);return not (((A>=-1e-7)&(B>=-1e-7)&(C>=-1e-7))|((A<=1e-7)&(B<=1e-7)&(C<=1e-7))).any()
    G=[(x,z) for x in np.arange(.05,3,.05) for z in np.arange(.05,3,.05) if libre(x,z)];xs=[g[0] for g in G];zs=[g[1] for g in G]
    if k=='do':H=[[min(x for x in xs if x<1.5)-.03,max(x for x in xs if x<1.5)+.03,min(zs)-.03,max(zs)+.03],[min(x for x in xs if x>1.5)-.03,max(x for x in xs if x>1.5)+.03,min(zs)-.03,max(zs)+.03]]
    else:H=[[min(xs)-.03,max(xs)+.03,(min(zs)-.03) if k[0]!='p' else 0,max(zs)+.03]]
    HUE[k]=H;print(k,np.round(H,2).tolist(),len(VEN[k]['f']),len(VEN[k+'L']['f']))
CR=corta('crown_standard_standard_01',-3,4,.5);CRL=corta('crown_standard_standard_01',-3,4,.12);CO_=corta('cornice_standard_standard_01',-3,3.4,1);BA=corta('base_standard_01',-3,-2,1)
MK={'glass':'vid','objects':'obj','trim_01':'tr1','trim_02':'tr2','plaster':'yeso'}
BLA=(1,1,1,0)
def caja(p,s,m,c,rz=0,uv=1.):
    x,y,z=[a/2 for a in s];M=Matrix.Translation(p)@Matrix.Rotation(rz,4,'Z')
    for n,a,b,w,h,d in(((1,0,0),(0,1,0),(0,0,1),y,z,x),((-1,0,0),(0,-1,0),(0,0,1),y,z,x),((0,1,0),(-1,0,0),(0,0,1),x,z,y),((0,-1,0),(1,0,0),(0,0,1),x,z,y),((0,0,1),(1,0,0),(0,1,0),x,y,z),((0,0,-1),(-1,0,0),(0,1,0),x,y,z)):
        n,a,b=map(Vector,(n,a,b));PZ.cara([M@(n*d+a*i*w+b*j*h) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],[(i*w/uv,j*h/uv) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],m,c)
LUCES=[];NV=[0]
def vidrio(M,x0,x1,z0,z1,hp,y=.12,tienda=0):
    """un vidrio: color = (azar, se enciende, es local), uv = lugar dentro de la habitación (en paneles de 3 m y pisos)"""
    a=R.random();c=(a,R.random(),tienda,0);PZ.cara([M@Vector((x,y,z)) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))],[((x%3.0001)/3,z/hp) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))],'vid',c)
def ventana(k,M,lej,ct):
    q=VEN[k+('L' if lej else '')];r=(R.random(),R.random(),0,0)
    if lej>1:
        # muy lejos alcanza con el marco
        c=tuple(.075*x for x in ct[:3])+(0,)
        for a,b,e,f in HUE[k]:
            for p,d in(((a+b)/2,-.03,f+.07),(b-a+.3,.18,.2)),(((a+b)/2,-.03,e-.06),(b-a+.24,.18,.12)),((a,.0,(e+f)/2),(.1,.1,f-e)),((b,.0,(e+f)/2),(.1,.1,f-e)),(((a+b)/2,.09,(e+f)/2),(b-a,.04,.07)):
                x,y,z=[q/2 for q in d]
                for P in(((-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z)),((-x,y,-z),(-x,-y,-z),(-x,-y,z),(-x,y,z)),((x,-y,-z),(x,y,-z),(x,y,z),(x,-y,z)),((-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z))):PZ.cara([M@Vector((p[0]+u,p[1]+v,p[2]+w)) for u,v,w in P],[(0,0)]*4,'liso',c)
            vidrio(M,a-.03,b+.03,(e if k[0]!='p' else 2.2),f+.03,3.1,.1)
        return
    if 1:
        # los vidrios del kit se cambian por uno liso: menos triángulos y la habitación simulada detrás
        pon(q,M,{**MK,'glass':None},ct)
        for h in HUE[k]:
            z0=h[2]+(0 if k[0]!='p' else 2.2);vidrio(M,h[0]-.03,h[1]+.03,z0-.03,h[3]+.03,3.1,.135);a,b,e,f=h[0]-.02,h[1]+.02,z0-.02,h[3]+.02;c=tuple(.08*x for x in ct[:3])+(0,)
            for P in(((a,0,e),(a,.14,e),(a,.14,f),(a,0,f)),((b,.14,e),(b,0,e),(b,0,f),(b,.14,f)),((a,0,f),(a,.14,f),(b,.14,f),(b,0,f)),((a,.14,e),(a,0,e),(b,0,e),(b,.14,e))):PZ.cara([M@Vector(p) for p in P],[(0,0)]*4,'liso',c)
# local a la calle: pilares, zócalo, vidrieras, cartel y toldo
from PIL import Image
def letras(t,M,x,z,h,c):
    cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.font=FU;cu.size=h;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.025;cu.resolution_u=3;o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o);me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);me.transform(Matrix.Rotation(pi/2,4,'X'));q=bpy.data.objects.new('t',me);r=pieza(q);r['m']=['x']*len(r['f']);pon(r,M@Matrix.Translation((x,-.20,z)),{'x':'liso'},c)
from fontTools.ttLib import TTFont
_f=TTFont(RA+'/fredoka.woff2');_f.flavor=None;_f.save(OUT+'/fre.ttf');FU=bpy.data.fonts.load(OUT+'/fre.ttf')
def lin(h):h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))
def local(M,n,nom,c,toldo,H=3.8):
    """n paneles de 3 m"""
    w=3*n;c4=(*lin(c),0);os_=tuple(x*.45 for x in lin(c))+(0,);caja_=lambda x,y,z,a,b,d,k=c4,m='liso':cajaM(M,(x,y,z),(a,b,d),m,k)
    caja_(w/2,-.06,H-.42,w,.22,.62);caja_(w/2,-.12,H-.08,w+.1,.42,.1,os_);caja_(w/2,-.12,H-.76,w,.3,.07,os_)
    for i in range(n+1):caja_(min(max(i*3,.14),w-.14),-.05,(H-.75)/2,.28,.24,H-.75)
    pu=R.randrange(n)
    for i in range(n):
        a=i*3+(.28 if i==0 else .14);b=(i+1)*3-(.28 if i==n-1 else .14)
        if i==pu:
            caja_(a+.55,.05,1.25,.08,.1,2.5,os_);
            for x in(a+.04,a+1.12):caja_(x,.05,1.22,.09,.1,2.44,os_)
            caja_(a+.58,.05,.14,1.1,.1,.28,os_);caja_(a+.58,.05,2.46,1.16,.12,.09,os_);caja_((a+1.16+b)/2,.0,.28,b-a-1.16,.2,.56,os_)
        else:caja_((a+b)/2,.0,.28,b-a,.2,.56,os_)
        caja_((a+b)/2,.05,2.46,b-a,.1,.07,os_);vidrio(M,a-.12,b+.12,.02,H-.70,H,.115,1)
    letras(nom,M,w/2,H-.42,.56,(1.6,1.45,1.2,1))
    if toldo:
        t1,t2=(*lin(toldo),0),(.75,.72,.66,0);N=n*8;z0,z1=H-.95,H-1.55
        for i in range(N):
            x0,x1=.1+(w-.2)*i/N,.1+(w-.2)*(i+1)/N;k=t1 if i%2 else t2
            PZ.cara([M@Vector(p) for p in((x0,-1.25,z1),(x1,-1.25,z1),(x1,-.08,z0),(x0,-.08,z0))],[(0,0)]*4,'tela',k);PZ.cara([M@Vector(p) for p in((x0,-1.25,z1-.2),(x1,-1.25,z1-.2),(x1,-1.25,z1),(x0,-1.25,z1))],[(0,0)]*4,'tela',k)
    LUCES.append((M@Vector((w/2,-.9,2.6)),w,M))
def cajaM(M,p,s,m,c):
    x,y,z=[a/2 for a in s];P=Vector(p)
    for n,a,b,w,h,d in(((1,0,0),(0,1,0),(0,0,1),y,z,x),((-1,0,0),(0,-1,0),(0,0,1),y,z,x),((0,1,0),(-1,0,0),(0,0,1),x,z,y),((0,-1,0),(1,0,0),(0,0,1),x,z,y),((0,0,1),(1,0,0),(0,1,0),x,y,z),((0,0,-1),(-1,0,0),(0,1,0),x,y,z)):
        if m=='liso' and n==(0,1,0):continue # la cara de atrás no se ve
        n,a,b=map(Vector,(n,a,b));g=lambda l:sorted({-l,*[-l+2*l*i/max(1,round(2*l/1.1)) for i in range(1,max(1,round(2*l/1.1)))],*([-l*.6,l*.6] if .25<l else []),l}) if m=='liso' and max(w,h)>.29 else [-l,l];A,B=g(w),g(h)
        for i0,i1 in zip(A,A[1:]):
            for j0,j1 in zip(B,B[1:]):PZ.cara([M@(P+n*d+a*i+b*j) for i,j in((i0,j0),(i1,j0),(i1,j1),(i0,j1))],[(i,j) for i,j in((i0,j0),(i1,j0),(i1,j1),(i0,j1))],m,c)
HP=3.1;H0=3.8
def fachada(M,ps,pisos,mu,cm,ct,d,lej,loc=None,puerta=None,mez=.0):
    """M: panel 0 abajo a la izquierda, +x a lo largo, -y hacia la calle. ps: ventana de cada panel"""
    n=len(ps);w=3*n;h=H0+HP*pisos+.75;hu=[]
    esc={'lad':1.95,'cla':2.4,'yeso':3.}[mu]
    for f in range(pisos):
        z=H0+f*HP
        for i,k in enumerate(ps):
            if k:
                hu+=[[a+i*3,b+i*3,e+z,g+z] for a,b,e,g in HUE[k]];ventana(k,M@Matrix.Translation((i*3,0,z)),lej,ct)
                if not lej and R.random()<.13 and k!='gr':
                    A=M@Matrix.Translation((i*3+1.5,-.32,z+.62));pon(AIR,A,{'':'liso'},BLA)
    if loc:hu.append([0,w,0,H0-.05]);local(M,n,*loc)
    else:
        for i,k in enumerate(ps):
            q='pg' if puerta==i else k or 'ch';b=.42;m=M@Matrix.Translation((i*3,0,b));hu+=[[a+i*3,c+i*3,e+b,g+b] for a,c,e,g in HUE[q]];ventana(q,m,lej,ct)
            if q[0]=='p':
                for s in range(3):cajaM(M,(i*3+1.5,-.2-.3*(2-s)/1,.07+.14*s),(2.3,.6 if s<2 else .5,.14),'ver',(.8,.8,.8,0))
    U=M.to_3x3()@Vector((1,0,0));plano(M@Vector((0,0,0)),U,(0,0,1),w,h,mu,cm,d,esc,hu,R.random()*3)
    for i in range(n):
        m=M@Matrix.Translation((i*3,0,h-.05))
        if lej>1:cajaM(M,(i*3+1.5,-.2,h+.25),(3,.5,.5),'liso',tuple(.07*x for x in ct[:3])+(0,));continue
        pon(CRL if lej else CR,m,MK,ct)
        if not lej:pon(CO_,M@Matrix.Translation((i*3,0,H0-.03)),MK,(.8,.8,.8,0))
        if not loc:pon(BA,M@Matrix.Translation((i*3,0,-.33)),MK,(.9,.9,.9,0))
    return h
# aire acondicionado y cosas chicas: el color de su textura queda en los vértices
def suelta(f,dec,nom,filtro=None,esc=1.,tex=None):
    A=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);bpy.context.view_layer.update();N=[o for o in bpy.data.objects if o not in A];Q=None
    for o in N:
        if o.type!='MESH' or (filtro and filtro not in o.name):continue
        q=pieza(o,dec);I={}
        for s in o.material_slots:
            im=[n.image for n in s.material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and ('diff' in n.image.name or 'col' in n.image.name.lower())]
            if im:im=im[0];I[s.material.name]=(np.array(im.pixels[:],np.float32).reshape(im.size[1],im.size[0],-1))
        c=np.full((len(q['p']),3),.5)
        for fa,m in zip(q['f'],q['m']):
            if m in I:
                a=I[m];
                for i in fa:u,v=q['u'][i];x=a[int((v%1)*(a.shape[0]-1)),int((u%1)*(a.shape[1]-1)),:3];c[i]=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
        q['c']=c
        if Q:b=len(Q['p']);Q=dict(p=np.vstack([Q['p'],q['p']]),u=Q['u']+q['u'],f=Q['f']+[[i+b for i in f] for f in q['f']],m=Q['m']+q['m'],c=np.vstack([Q['c'],q['c']]))
        else:Q=q
    for o in N:bpy.data.objects.remove(o)
    Q['p']=Q['p']*esc;print(nom,len(Q['f']));return Q
GX=lambda r,n:glob.glob(EX+f'{r}/{n}/1k/*.gltf')[0]
AIR=suelta(GX('polyhaven-models-industrial-and-infrastructure','exterior_aircon_unit'),.055,'aire','exterior_aircon_unit_rusted');AIR['p']=(AIR['p']-[(AIR['p'][:,0].min()+AIR['p'][:,0].max())/2,0,AIR['p'][:,2].min()])*.8
AIR['c']=AIR['c']*.2+np.array([.36,.36,.34])
HID=suelta(GX('polyhaven-models-industrial-and-infrastructure','fire_hydrant'),.05,'hidrante');_c=HID['p'][:,0].mean();_k=[i for i,f in enumerate(HID['f']) if HID['p'][f[0]][0]<_c];HID['f']=[HID['f'][i] for i in _k];HID['m']=[HID['m'][i] for i in _k] # vienen dos
CJ=suelta(GX('polyhaven-models-industrial-and-infrastructure','utility_box_01'),.12,'caja')
FAR=suelta(GX('polyhaven-models-lighting','street_lamp_01'),.06,'farol',esc=1.22);FAR2=suelta(GX('polyhaven-models-lighting','street_lamp_01'),.02,'farol',esc=1.22)
for q in(FAR,FAR2):q['m']=['luz' if ('glass' in m or 'bulb' in m) else 'x' for m in q['m']]
TAP=suelta(GX('polyhaven-models-vehicles-and-transport','covered_car'),.2,'auto tapado')
# ---- el suelo
VE=SU+.14;G=(1,1,1,0)
def suelo(x0,x1,y0,y1,z,m,d,esc,c=G):plano((x0,y0,z),(1,0,0),(0,1,0),x1-x0,y1-y0,m,c,d,esc)
for a,b,d in((-75,-34,3),(-34,26,13),(26,75,3)):suelo(-15.9,-5.6,a,b,SU,'asf',d,4.)
for a,b,d in((-34,-15.9,13),(-62,-34,8),(-135,-62,3)):suelo(a,b,-8.6,1.6,SU,'asf',d,4.)
for a,b,d in((-75,-34,3),(-34,26,10),(26,75,3)):suelo(-5.75,-2.2,a,b,VE,'ver',d,3.)
RC=2.6
for y in(1.6,-11.2):suelo(-18.6,-15.9,y,y+2.6,SU,'asf',13,4.)
def esquina(cx,cy,sx,sy):
    """vereda redondeada de la esquina: el cuadrado entre las dos fachadas y las dos calles"""
    x0,x1=sorted((XF-1,-15.75));y0,y1=sorted((cy,cy+sy*4.0));w,h=x1-x0,y1-y0;r=Rec(w,h,14);P=[(XF-1,cy),(XF-1,cy+sy*4.0)];c=(-15.75-RC,cy+sy*(4.0-RC));P+=[(c[0]+RC*math.cos(a*pi/16)*1,c[1]+sy*RC*math.sin(a*pi/16)) for a in range(8,-1,-1)]+[(-15.75,cy)]
    if sy>0:P=P[::-1]
    PL.cara([(x,y,VE) for x,y in P],[(x/3,y/3) for x,y in P],'ver',G,[(r,(x-x0)/w,(y-y0)/h) for x,y in P]);return [(c[0]+RC*math.cos(a*pi/16),c[1]+sy*RC*math.sin(a*pi/16)) for a in range(8,-1,-1)]
def cordon(L,ci=False):
    """borde de granito a lo largo de una línea; la calle queda a la izquierda"""
    for a,b in zip(L,L[1:]):
        a,b=Vector((*a,0)),Vector((*b,0));t=(b-a).normalized();n=Vector((-t.y,t.x,0));l=(b-a).length;k=(.62,.6,.57,0);h=.145;m=max(1,int(l/8))
        for i in range(m):
            p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m
            for A,B,z0,z1 in((n*0,n*.02,VE+.005,SU),(n*-.16,n*0,VE+.005,VE+.005)):PZ.cara([p+B+Vector((0,0,z1)),q+B+Vector((0,0,z1)),q+A+Vector((0,0,z0)),p+A+Vector((0,0,z0))][::1 if z0<z1 else -1],[(0,0),(l/m,0),(l/m,.16),(0,.16)],'ver',k)
A1=esquina(XF,AY1,1,-1);A2=esquina(XF,AY0,1,1)
for a,b,d in((AY1,26,11),(26,75,3)):suelo(XF,-15.75,a,b,VE,'ver',d,3.)
for a,b,d in((-34,AY0,11),(-75,-34,3)):suelo(XF,-15.75,a,b,VE,'ver',d,3.)
for y0,y1 in((1.5,AY1),(AY0,-8.5)):
    for a,b,d in((-40,XF-1,10),(-135,-40,3)):suelo(a,b,y0,y1,VE,'ver',d,3.)
cordon([(-5.75,-75),(-5.75,75)][::1]);cordon([(-15.75,75),(-15.75,AY1)]+A1[::-1]+[(-135,1.5)]);cordon([(-135,-8.5)]+A2+[(-15.75,AY0),(-15.75,-75)])
# ---- los edificios. frente(x,y,hacia): matriz del panel; hacia '+x' mira a nuestra ventana, '-y' y '+y' miran a la avenida
def M_(x,y,h):
    r={'+x':pi/2,'-x':-pi/2,'-y':0,'+y':pi}[h];return Matrix.Translation((x,y,VE))@Matrix.Rotation(r,4,'Z')
NEG,CRE,MAR,VER_,GRI,AZU=(.95,.95,.95,0),(9,8.4,7.2,0),(2.6,1.7,1.2,0),(1.2,2.2,1.7,0),(4,4.1,4.2,0),(1.3,1.9,2.6,0)
def edif(x0,x1,y0,y1,pisos,mu,cm,ct,este=None,sur=None,norte=None,d=20,dl=14,lej=0,loc=(None,None),pu=None):
    """volumen con frentes hacia la calle (este) y la avenida (sur o norte), paredes ciegas y techo"""
    h=H0+HP*pisos+.75
    if este:
        n=round((y1-y0)/3);fachada(M_(x1,y0,'+x'),este*(n//len(este)) if len(este)<n else este,pisos,mu,cm,ct,d,lej,loc[0],pu if not loc[0] else None)
    if sur:n=round((x1-x0)/3);fachada(M_(x0,y0,'-y'),(sur*n)[:n],pisos,mu,cm,ct,dl,lej,loc[1],pu if not loc[1] else None)
    if norte:n=round((x1-x0)/3);fachada(M_(x1,y1,'+y'),(norte*n)[:n],pisos,mu,cm,ct,dl,lej,loc[1],pu if not loc[1] else None)
    z=VE+h
    plano((x0,y0,z-.4),(1,0,0),(0,1,0),x1-x0,y1-y0,'bit',G,1.2,3.)
    ci=lambda o,U,w:plano((o[0],o[1],VE+7),U,(0,0,1),w,h-7,mu if mu!='yeso' else 'cla',tuple(c*.8 for c in cm[:3])+(0,),2.5,2.4)
    if not sur:ci((x0,y0),(1,0,0),x1-x0)
    if not norte:ci((x1,y1),(-1,0,0),x1-x0)
    if not este:ci((x1,y0),(0,1,0),y1-y0)
g,c_,o_='gr','ch','do'
LR,LC,YB=(1,1,1,0),(1.05,1.02,1,0),(1.25,1.2,1.1,0)
# esquina norte (a la derecha de la ventana) y sur
edif(XF-15,XF,AY1,AY1+12,3,'lad',LR,CRE,este=[c_,g,g,c_],sur=[c_,o_,g,o_,c_],loc=(('Nube','#1d5a4c','#2b7a63'),('Nube','#1d5a4c',None)))
edif(XF-15,XF,AY0-12,AY0,3,'cla',LC,NEG,este=[g,o_,o_,g],norte=[g,c_,o_,c_,g],loc=(('Trébol','#8c2f22','#a83a2a'),('Trébol','#8c2f22','#a83a2a')))
edif(XF-13,XF,AY1+12,AY1+24,4,'yeso',(1.25,1.12,.88,0),MAR,este=[o_,c_,c_,o_],pu=1,d=12)
edif(XF-14,XF,AY1+24,AY1+36,3,'cla',(.85,.62,.5,0),CRE,este=[g,c_,c_,g],d=8,loc=(('Pixel','#24406b',None),None))
edif(XF-14,XF,AY1+36,AY1+51,5,'lad',(.75,.7,.72,0),GRI,este=[o_],d=4,lej=2,pu=2)
edif(XF-13,XF,AY0-24,AY0-12,4,'lad',(.82,.72,.7,0),CRE,este=[o_,g,g,o_],pu=3,d=12)
edif(XF-14,XF,AY0-36,AY0-24,3,'yeso',(.95,1.1,1.2,0),NEG,este=[g,c_,c_,g],d=8,loc=(('Luna','#4a3566','#6d4d94'),None))
edif(XF-14,XF,AY0-51,AY0-36,5,'cla',LC,VER_,este=[o_],d=4,lej=2,pu=1)
X=XF-15
for i,(w,p,mu,cm,ct,lo) in enumerate(((12,4,'yeso',(1.05,.78,.6,0),CRE,None),(12,3,'lad',(.9,.8,.78,0),NEG,('Milo','#b5762a','#c98a35')),(15,5,'cla',LC,MAR,None),(12,4,'lad',LR,CRE,('Rubí','#6b1f33',None)),(15,4,'yeso',YB,VER_,None),(15,6,'cla',(.8,.7,.65,0),NEG,None),(18,5,'lad',(.8,.75,.75,0),CRE,None))):
    edif(X-w,X,AY1,AY1+13,p,mu,cm,ct,sur=[[g,c_,c_,g],[o_,o_,g],[c_,g]][i%3],dl=max(3,10-i*2),lej=min(2,i),loc=(None,lo),pu=1);X-=w
X=XF-15
for i,(w,p,mu,cm,ct,lo) in enumerate(((12,3,'lad',(.78,.66,.66,0),CRE,('Sol','#c2571f','#d8792e')),(15,4,'yeso',(.92,1.05,.92,0),NEG,None),(12,5,'cla',LC,VER_,None),(15,4,'yeso',(1.3,1.05,.75,0),MAR,('Bosque','#2f4a2a',None)),(12,5,'lad',LR,GRI,None),(18,4,'cla',(.9,.8,.75,0),CRE,None),(15,6,'lad',(.8,.7,.7,0),NEG,None))):
    edif(X-w,X,AY0-13,AY0,p,mu,cm,ct,norte=[[c_,g,g,c_],[g,o_,o_],[o_,c_]][i%3],dl=max(3,10-i*2),lej=min(2,i),loc=(None,lo),pu=1);X-=w
# remate de la cornisa en las dos esquinas
_p=CR['p'];print('cornisa',_p.min(0).round(2),_p.max(0).round(2))
for y,sg,c in((AY1,-1,(.30,.28,.24,0)),(AY0,1,(.035,.035,.037,0))):
    z=VE+H0+HP*3+.70;_a=-_p[:,1].min()
    for w,z0,z1 in((_a,.62,.75),(_a*.72,.4,.62),(_a*.38,.0,.4)):cajaM(Matrix.Translation((0,0,0)),(XF+w/2-.02,y+sg*(w/2-.02),z+(z0+z1)/2),(w+.04,w+.04,z1-z0),'tela',c)
# cierres al final de cada calle
edif(-152,-140,-24.5,17.5,6,'cla',LC,CRE,este=[g,o_],d=3,lej=2,pu=6);suelo(-141,-134.9,-24,17,VE,'ver',2,3.)
edif(-39,3,75,87,6,'lad',(.85,.75,.7,0),CRE,sur=[g,o_],dl=3,lej=2,pu=6);edif(-39,3,-87,-75,5,'yeso',YB,MAR,norte=[g,o_],dl=3,lej=2,pu=6)
# nuestro edificio: no se ve desde adentro, pero hace sombra y devuelve luz. Queda aparte y se exporta para cuando se pueda salir
NOS=Malla()
for y0,y1 in((-40,-6.95),(-6.15,-1.6),(-.8,40)):NOS.cara([(-2.24,y0,SU),(-2.24,y1,SU),(-2.24,y1,9),(-2.24,y0,9)],[(0,0)]*4,'x',G)
NOS.cara([(-2.24,-40,9),(-2.24,40,9),(8,40,9),(8,-40,9)],[(0,0)]*4,'x',G)
# torres al fondo
for i in range(34):
    a=R.uniform(-.62,.62);d=R.uniform(190,330);x,y=-d*math.cos(a),-3.5+d*math.sin(a);w,h=R.uniform(14,26),R.uniform(16,46)*(1.25 if abs(a)<.3 else 1);k=R.uniform(.35,.8);M=Matrix.Translation((x,y,SU))
    for U,V_,ww in(((0,1),(1,0),w),((1,0),(0,-1),w)):
        n=Vector((V_[0],V_[1],0));u=Vector((U[0],U[1],0));P=[Vector((x,y,SU))+n*w/2+u*s*w/2+Vector((0,0,z)) for s,z in((-1,0),(1,0),(1,h),(-1,h))]
        if U==(1,0) and y<-3.5:P=[Vector((p.x,2*y-p.y,p.z)) for p in P][::-1]
        PZ.cara(P,[(i*7+0,0),(i*7+w/3,0),(i*7+w/3,h/3.2),(i*7,h/3.2)] if not(U==(1,0) and y<-3.5) else [(0,h/3.2),(w/3,h/3.2),(w/3,0),(0,0)],'lejos',(k,k*.97,k*.92,R.random()))
# ---- autos: perfil redondeado, con vidrios, ruedas y luces
def auto(L=4.2,W=1.78,H=1.46,cap=.98,cola=.35,lar=0,dec=.42):
    """hatch o sedán. x a lo largo (frente en +x)"""
    me=bmesh.new();S=[] # secciones de adelante hacia atrás: (x, piso, cintura, techo, ancho, ancho del techo)
    X=[L/2,L/2-.10,L/2-.45,L/2-cap,L/2-cap-.62,0-.15,-L/2+cola+.62,-L/2+cola,-L/2+.10,-L/2];
    Z=[.62,.74,.86,.94,H-.06,H,H-.05,.98+(0 if lar else .08),.94,.70];Wd=[.80,.92,.98,1,1,1,1,.99,.95,.86]
    N=[(0,0),(.55,0),(.93,.05),(1,.22),(1,.42),(.985,.56),(.95,.62)];V=[]
    cin=[.60,.70,.80,.86,.90,.92,.93,.93,.90,.68];pis=[.34,.24,.2,.2,.2,.2,.2,.2,.26,.36]
    for i in range(10):
        a=[];w=W/2*Wd[i];b,c,z=pis[i],cin[i],Z[i];te=.74 if 3<i<7 else .9
        for j,(y,k) in enumerate(((0,0),(.8,0),(.97,.18),(1,.45),(1,.75),(.975,1))):a.append((X[i],w*y,b+(c-b)*k))
        a+=[(X[i],w*(te+(.965-te)*.12),z-(z-c)*.10),(X[i],w*te*.80,z),(X[i],0,z+.015)]
        V.append(a)
    v=[[me.verts.new(p) for p in a] for a in V];ma={}
    for i in range(9):
        for j in range(8):
            f=me.faces.new((v[i][j],v[i][j+1],v[i+1][j+1],v[i+1][j]));k=0
            if j==5 and 3<=i<=6:k=1
            if j>=6 and i==3:k=1
            if j>=6 and i==6:k=1
            f.material_index=k;f.smooth=True
    for a,s in((v[0],1),(v[9],-1)):
        f=me.faces.new(a if s<0 else a[::-1])
    cr=me.edges.layers.float.new('crease_edge')
    for e in me.edges:
        if len(e.link_faces)==2 and e.link_faces[0].material_index!=e.link_faces[1].material_index:e[cr]=.75
        if all(abs(q.co.y)<1e-6 for q in e.verts):e[cr]=0
        if len({round(q.co.x,3) for q in e.verts})==1 and abs(abs(e.verts[0].co.x)-L/2)<1e-3:e[cr]=.35
    m=bpy.data.meshes.new('a');me.to_mesh(m);o=bpy.data.objects.new('a',m);sc.collection.objects.link(o)
    for n in('pint','cris'):m.materials.append(mt('a_'+n))
    q=o.modifiers.new('m','MIRROR');q.use_axis=(False,True,False);q.use_clip=True;q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2
    rx=(L/2-.80,-L/2+.74);rr=.325
    for x in rx:
        bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=rr+.065,depth=W*2,location=(x,0,rr),rotation=(pi/2,0,0));k=bpy.context.object;k.data.materials.append(mt('a_negro'));k.hide_render=True;q=o.modifiers.new('b','BOOLEAN');q.object=k;q.operation='DIFFERENCE';q.solver='EXACT';q.material_mode='TRANSFER'
    r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));P=bpy.data.objects.new('p',r)
    for f in r.polygons:f.use_smooth=True
    r.set_sharp_from_angle(angle=.6);A=[pieza(P,dec)]
    def mas(fn,mm):
        fn();k=bpy.context.object;k.data.materials.clear();k.data.materials.append(mt('a_'+mm));bpy.context.view_layer.update();A.append(pieza(k));bpy.data.objects.remove(k)
    for x in rx:
        for s in(-1,1):
            y=s*(W/2-.12);C=lambda r_,d,yy,n=18 if dec>.2 else 8:(lambda:bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r_,depth=d,location=(x,yy,rr),rotation=(pi/2,0,0)));mas(C(rr,.21,y),'goma');mas(C(rr*.66,.02,y+s*.108),'llanta');mas(C(rr*.2,.02,y+s*.118,10),'goma')
            for t in range(5 if dec>.2 else 0):mas(lambda:bpy.ops.mesh.primitive_cube_add(size=1,location=(x+math.cos(t*1.257)*rr*.42,y+s*.119,rr+math.sin(t*1.257)*rr*.42),scale=(rr*.36,.004,.03),rotation=(0,-t*1.257+pi/2,0)),'negro')
    B=lambda p,s_,mm,rz=0:mas(lambda:bpy.ops.mesh.primitive_cube_add(size=1,location=p,scale=s_,rotation=(0,0,rz)),mm)
    for s in(-1,1):
        B((L/2-.13,s*W*.345,.655),(.16,.34,.12),'faro',s*-.35);B((-L/2+.08,s*W*.36,.80),(.12,.26,.17),'roja',s*.3);B((L/2-cap-.42,s*(W/2+.07),.98),(.14,.17,.11),'pint')
        for x in(L/2-cap-.38,-.32):B((x,s*(W/2-.012),.62),(.012,.03,.62),'negro')
        for x in(-.05,-1.0):B((x,s*(W/2-.004),.80),(.16,.03,.025),'llanta')
        B((-.28,s*(W/2-.05),.24),(L*.42,.09,.07),'negro')
    B((L/2-.03,0,.47),(.08,W*.62,.13),'negro');B((L/2+.0,0,.33),(.1,W*.8,.06),'negro');B((L/2+.005,0,.60),(.03,.42,.10),'placa');B((-L/2+.0,0,.58),(.04,.42,.10),'placa');B((-L/2+.02,0,.36),(.1,W*.8,.10),'negro')
    Q=dict(p=np.vstack([a['p'] for a in A]),u=[(0,0)]*sum(len(a['p']) for a in A),f=[],m=[]);b=0
    for a in A:Q['f']+=[[i+b for i in f] for f in a['f']];Q['m']+=a['m'];b+=len(a['p'])
    for k in list(bpy.data.objects):
        if k.hide_render or k is o:bpy.data.objects.remove(k)
    print('auto',len(Q['f']));return Q
AU=[auto(*a,dec=d) for d in(.42,.07) for a in((4.2,1.78,1.46,.98,.35),(4.55,1.8,1.42,1.12,.78,1),(4.45,1.86,1.68,1.0,.22))]
CAU={'negro':(.012,.012,.013,0),'goma':(.02,.02,.021,0),'llanta':(.42,.43,.45,0),'cris':(.012,.015,.018,0),'faro':(.75,.78,.8,0),'roja':(.28,.012,.01,0),'placa':(.7,.7,.66,0)}
def coche(k,x,y,rz,c):
    M=Matrix.Translation((x,y,SU))@Matrix.Rotation(rz,4,'Z');q=AU[k+3*(math.hypot(x+2,y+3)>27)];pin=(*lin(c),0)
    pon(q,M,{'a_':'auto'},pin,cf=lambda m,z:CAU.get(m[2:].split('.')[0],pin))
AZ=['#c9ccce','#2a2d31','#7c1d1d','#e6e4de','#27405e','#6f7478','#3d4a3c','#b8b2a4','#16181b','#8a2f1c']
q=0
for lado,y,rz in(('n',.42,pi),('s',-7.42,0)):
    for i in range(14):
        x=-27.5-i*5.7
        if R.random()<.24 or (lado=='s' and i==1):continue
        coche(R.choice((0,1,2)),x+R.uniform(-.3,.3),y+R.uniform(-.06,.06),rz+R.uniform(-.015,.015),AZ[q%len(AZ)]);q+=1
for lado,x,rz,ys in(('o',-14.72,pi/2,(13.2,19.1,25.2,37,43,-19.4,-25.3,-37.5,-43.5)),('e',-6.80,-pi/2,(10.8,17.2,23.4,29.5,-14.6,-21.3,-27.4,-33.6))):
    for y in ys:coche(R.choice((0,1,2)),x+R.uniform(-.06,.06),y,rz+R.uniform(-.015,.015),AZ[q%len(AZ)]);q+=1
pon(TAP,Matrix.Translation((-14.72,31,SU))@Matrix.Rotation(pi,4,'Z'),{'':'liso'},BLA)
# ---- faroles, árboles y cosas de la vereda
FL=[(-16.35,8.6),(-16.35,-15.8),(-16.35,24),(-16.35,-31),(-5.2,14.6),(-5.2,-11.4)]+[(x,1.98) for x in(-30,-50,-70,-92,-114)]+[(x,-8.98) for x in(-24,-41,-60,-81,-103)]
for x,y in FL:pon(FAR if math.hypot(x+2,y+3)<34 else FAR2,Matrix.Translation((x,y,VE))@Matrix.Rotation(R.choice((0,pi/2)),4,'Z'),{'luz':'liso','x':'liso'},BLA,cf=lambda m,c:(1.5,1.35,1.05,1) if m=='luz' else (.02,.022,.024,0))
pon(HID,Matrix.Translation((-16.4,-10.9,VE)),{'':'liso'},BLA);pon(CJ,Matrix.Translation((-18.7,6.4,VE))@Matrix.Rotation(pi/2,4,'Z'),{'':'liso'},BLA);pon(CJ,Matrix.Translation((-33.5,AY0+.6,VE)),{'':'liso'},BLA)
TR=[(-16.75,13.6,1,.92),(-16.75,20.6,0,1.),(-16.75,29,1,1.),(-16.75,38,0,1.),(-16.75,-20.8,0,.95),(-16.75,-28.6,1,1.),(-16.75,-38,0,1.)]
TR+=[(x,2.35,i%2,.85+.2*R.random()) for i,x in enumerate((-25.5,-35,-44.5,-55,-65,-76,-87,-98,-109,-121))]+[(x,-9.35,(i+1)%2,.85+.2*R.random()) for i,x in enumerate((-31,-46,-54,-66,-75,-88,-97,-110,-120))]
ar=[]
for x,y,k,s in TR:
    ar.append([x,y,k,s*(9.2 if k==0 else 8.6),R.uniform(0,6.28)]);cajaM(Matrix.Translation((x,y,VE)),(0,0,.0),(1.15,1.15,.03),'tierra',(.10,.075,.05,0))
acomoda();op,oz=PL.obj('p'),PZ.obj('z');no=NOS.obj('nos');print('planos',sum(len(f)-2 for f in PL.f),'piezas',sum(len(f)-2 for f in PZ.f),'vert',len(PZ.v))
from collections import Counter
print(Counter({m:0 for m in PZ.m})+Counter(m for m,f in zip(PZ.m,PZ.f) for _ in range(len(f)-2)))
for o in(op,oz):
    bm=bmesh.new();bm.from_mesh(o.data)
    bm.to_mesh(o.data);bm.free()
# árboles para la sombra (en el juego se dibujan aparte, repetidos)
def arbol(f):
    d=json.load(open(ARB+f+'.json'));H=max(d['l']['p'][1::3]);ms=[]
    for q,m in(('b','tronco'),('l','hoja'+f[-1])):
        p=np.array(d[q]['p']).reshape(-1,3)/H;V=np.stack([p[:,0],-p[:,2],p[:,1]],1);I=np.array(d[q]['i']).reshape(-1,3);me=bpy.data.meshes.new(f+q);me.from_pydata(V.tolist(),[],I.tolist());u=me.uv_layers.new(name='UVMap');k=np.array([l.vertex_index for l in me.loops]);u.data.foreach_set('uv',np.array(d[q]['u'],np.float32).reshape(-1,2)[k].ravel());me.materials.append(mt(m));ms.append(me)
    return ms
LEA=EX+'../a/dgreenheck-ez-tree-1.1.0/package/src/lib/assets/'
AM=[arbol('t0'),arbol('t1')];ALE=[arbol('l0'),arbol('l1')];HO=[]
for k,n in((0,'ash'),(1,'oak')):
    m=mt('hoja%d'%k);i=img(m,LEA+f'leaves/{n}_color.png');m.node_tree.links.new(i.outputs[1],m.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
for x,y,k,s,r in ar:
    for me in AM[k]:o=bpy.data.objects.new('ar',me);o.matrix_world=Matrix.Translation((x,y,VE-.05))@Matrix.Rotation(r,4,'Z')@Matrix.Scale(s,4);sc.collection.objects.link(o);HO.append(o)
SOLES=[Vector((-1,-.10,.62)),Vector((-1,.42,.42)),Vector((-1,-.12,.215))]
def sol(v,e):
    s=bpy.data.objects.new('sol',bpy.data.lights.new('sol','SUN'));s.data.energy=e;s.data.angle=.03;s.rotation_euler=v.to_track_quat('Z','Y').to_euler();sc.collection.objects.link(s);return s
def faroles(k):
    L=[]
    def pun(p,e,c,r=.12):l=bpy.data.lights.new('f','POINT');l.energy=e*k;l.shadow_soft_size=r;l.color=c;o=bpy.data.objects.new('f',l);o.location=p;sc.collection.objects.link(o);L.append(o)
    for x,y in FL:
        dx,dy=((.3 if x<-10 else -.3),0) if x>-18 else (0,(-.3 if y>0 else .3));pun((x+dx,y+dy,VE+3.7),230,(1,1,1),.14) # apenas al costado del poste, para que la cabeza del farol no la tape
    for p,w,M in LUCES:
        l=bpy.data.lights.new('t','AREA');l.shape='RECTANGLE';l.size=w*.9;l.size_y=1.6;l.energy=26*w*k/3;o=bpy.data.objects.new('t',l);o.matrix_world=M@Matrix.Translation((w/2,-.16,1.9))@Matrix.Rotation(-1.25,4,'X')@Matrix.Rotation(pi,4,'X')
        o.matrix_world=M@Matrix.Translation((w/2,-.16,1.9))@Vector((0,-1,-.45)).to_track_quat('-Z','Y').to_matrix().to_4x4();sc.collection.objects.link(o);L.append(o)
    return L
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;BG=w.node_tree.nodes['Background'];sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=24;sc.cycles.max_bounces=5;sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False
from mathutils.bvhtree import BVHTree
_v=[Vector(v) for v in PL.v];_n=len(_v);_v+=[Vector(v) for v in NOS.v];BV=BVHTree.FromPolygons(_v,PL.f+[tuple(i+_n for i in f) for f in NOS.f])
def solar(x,y,z):return [round(sum(BV.ray_cast(Vector((x+dx,y+dy,z)),v.normalized())[0] is None for dx,dy in((0,0),(1.4,0),(-1.4,0),(0,1.4),(0,-1.4)))/5,2) for v in SOLES]
json.dump(dict(su=round(VE,3),ar=[[round(a[0],2),round(-a[1],2),a[2],round(a[3],2),round(a[4],2),*solar(a[0],a[1],VE+a[3]*.4),*solar(a[0],a[1],VE+a[3]*.85)] for a in ar],fa=[[x,-y] for x,y in FL]),open(OUT+'/calle0.json','w'))
if MODO=='ver':
    TX=dict(lad=T('red_brick'),cla=T('brick_wall_09'),yeso=T('plastered_wall'),asf=T('asphalt_04'),ver=T('concrete_pavement'),bit=T('bitumen'),tr1=TF('trim_01'),tr2=TF('trim_02'),obj=TF('objects'),tronco=LEA+'bark/oak_color_1k.jpg')
    for k in('lad','cla','yeso','asf','ver','bit','tr1','tr2','obj','liso','tela','auto','tierra','lejos','vid','tronco'):
        m=mt(k);t=m.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='Color'
        if k in('vid',):b.inputs['Base Color'].default_value=(.03,.035,.04,1);b.inputs['Roughness'].default_value=.05;continue
        if k in TX:
            i=img(m,TX[k])
            if k!='tronco':x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.clamp_result=False;x.inputs[0].default_value=1;t.links.new(i.outputs[0],x.inputs[6]);t.links.new(a.outputs[0],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color'])
        else:t.links.new(a.outputs[0],b.inputs['Base Color'])
        if k=='auto':b.inputs['Roughness'].default_value=.25;b.inputs['Coat Weight'].default_value=1
    BG.inputs[0].default_value=(.55,.72,1,1);BG.inputs[1].default_value=.9;sol(SOLES[int(os.environ.get('SO','0'))],5);sc.view_settings.view_transform='AgX';sc.cycles.samples=int(os.environ.get('SPP','20'))
    cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;sc.render.resolution_x=1100;sc.render.resolution_y=700;cd.clip_end=900
    V=[((-2.5,-1.2,1.55),(-20,-1.6,-.6),20),((-2.5,-6.5,1.5),(-20,-3,-1.5),20),((-2.5,-1.2,1.5),(-20,14,-3),24),((-12,-3.5,SU+1.65),(-40,-2.5,SU+3.4),22)]
    for i in[int(x) for x in os.environ.get('CAM','0123')]:p,q,l=V[i];co.location=p;co.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();cd.lens=l;sc.render.filepath=f'{OUT}/v{i}.png';bpy.ops.render.render(write_still=True)
    sys.exit()

# ---- hornear: cinco luces, cada una sola
mt('vid').node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.06,.06,.06,1);mt('asf').node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.2,.2,.2,1)
im=bpy.data.images.new('l',RES,RES,float_buffer=True)
for m in op.data.materials:q=m.node_tree.nodes.new('ShaderNodeTexImage');q.image=im;m.node_tree.nodes.active=q
oz.data.color_attributes.new('L','FLOAT_COLOR','POINT');oz.data.color_attributes.active_color=oz.data.color_attributes['L'];oz.data.color_attributes.render_color_index=0
op.data.uv_layers.active=op.data.uv_layers['LUZ'];b=sc.render.bake;b.margin=3;b.use_pass_color=False
def hornea(k):
    for o in(op,oz):
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;b.target='IMAGE_TEXTURES' if o is op else 'VERTEX_COLORS';sc.cycles.samples=SPP if o is op else SPP*2
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
        if o is op:a=np.empty(RES*RES*4,np.float32);im.pixels.foreach_get(a);np.save(f'{OUT}/l{k}.npy',a.reshape(RES,RES,4)[...,1])
        else:a=np.empty(len(oz.data.vertices)*4,np.float32);oz.data.color_attributes['L'].data.foreach_get('color',a);np.save(f'{OUT}/v{k}.npy',a.reshape(-1,4)[:,1])
    print('horneado',k,flush=True)
QUE=os.environ.get('QUE','01234')
BG.inputs[0].default_value=(1,1,1,1);BG.inputs[1].default_value=1
if '0' in QUE:hornea(0)
BG.inputs[1].default_value=0
for i,v in enumerate(SOLES):
    if str(i+1) in QUE:l=sol(v,pi);hornea(i+1);bpy.data.objects.remove(l)
if '4' in QUE:faroles(1);hornea(4)
# lo demás, para armar el modelo
def saca(M,n):
    f=[];m=[]
    for q,k in zip(M.f,M.m):
        for i in range(1,len(q)-1):f.append((q[0],q[i],q[i+1]));m.append(k)
    N=sorted(set(m));np.savez(f'{OUT}/{n}.npz',p=np.array(M.v,np.float32),u=np.array(M.u,np.float32),l=np.array(M.l,np.float32),c=np.array(M.c,np.float32),f=np.array(f,np.int32),m=np.array([N.index(k) for k in m],np.int32),N=np.array(N),n=np.array([q.normal[:] for q in (op if M is PL else oz).data.vertices],np.float32))
saca(PL,'p');saca(PZ,'z');print('listo')
