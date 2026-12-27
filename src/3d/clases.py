# uso: BASE=carpeta con c0.glb y pas.glb sin comprimir, python clases.py salida  -> los mismos modelos con la clase de material en el color de vértice
# rojo: 0 pintura o plástico, .5 tela, 1 madera; verde: hacia dónde va la veta (0 x, .5 y, 1 z). El juego lo usa para el detalle fino de cerca.
import sys,os;A_=sys.argv[1:];BA=os.environ['BASE'];src=open('pasillo.py').read();i=src.index("    reducir(O['m'],34000)");j=src.index("main2()\n",i);src=src[:i]+"    global RES_;RES_=(O,P)\n"+src[j:]
sys.argv=['x',A_[0],'hornea']
import glb,cuartos,detalle
from glb import *
from mathutils.bvhtree import BVHTree
_u=glb.unir;TG={}
def unir(L,nm):
    for o in L:
        for s in getattr(o,'material_slots',[]):
            m=s.material
            if not m or 'cl' in m:continue
            n=m.name.split('.')[0];cl=1 if n=='wood' else .5 if n in('tela','pelo') else 0;ax=0
            if cl==1:
                k=next((k for k,v in kit._m.items() if v==m and k[0]=='w'),None);e='XYZ'.index(k[6]) if k else 0;v=o.matrix_world.to_3x3()@Vector([1.0 if q==e else 0 for q in range(3)]);ax=max(range(3),key=lambda q:abs(v[q]))/2
            t=(m.name,cl,ax)
            if t not in TG:c=m.copy();c['cl']=cl;c['ax']=ax;c.name=m.name.split('.')[0];TG[t]=c
            s.material=TG[t]
    return _u(L,nm)
for M in(glb,cuartos,detalle):M.unir=unir
sys.argv=['x',A_[0],'hornea'];g_={'__name__':'pas'};src=src.replace("from cuartos import *","from cuartos import *");exec(compile(src,'pasillo.py','exec'),g_)
if g_.get('unir') is not unir and 'RES_' not in g_:print('sin hook')
O,P=g_['RES_'];B={}
for f,D in(('c0',O),('pas',P)):
    for k,o in D.items():
        if o.type!='MESH':continue
        me=o.data;V=[o.matrix_world@v.co for v in me.vertices];ms=[(s.material.get('cl',0),s.material.get('ax',0)) if s.material else (0,0) for s in o.material_slots] or [(0,0)];B[f,k]=(BVHTree.FromPolygons(V,[p.vertices[:] for p in me.polygons]),[ms[min(p.material_index,len(ms)-1)] for p in me.polygons]);print(f,k,len(me.polygons),{c:sum(1 for x in B[f,k][1] if x[0]==c) for c in(0,.5,1)},flush=True)
for f in('c0','pas'):
    reset();bpy.ops.import_scene.gltf(filepath=f'{BA}/{f}.glb');L=[o for o in bpy.data.objects if o.type=='MESH']
    for o in L:
        o.data.transform(o.matrix_world);o.parent=None;o.matrix_world=Matrix();o.data.transform(Matrix.Scale(10,4));k=o.name.split('.')[0]
        if (f,k) not in B or k not in('m','b','k','a'):continue
        t,ms=B[f,k];c=o.data.color_attributes.new('Color','FLOAT_COLOR','CORNER');n=0
        for p in o.data.polygons:
            q=t.find_nearest(p.center);v=(0,0)
            if q[0] is not None:
                R_=t.find_nearest_range(p.center,q[3]+.04);h=max(R_,key=lambda r:abs(r[1].dot(p.normal))-r[3]*3) if R_ else q;v=ms[h[2]]
            for l in p.loop_indices:c.data[l].color=(v[0],v[1],0,1)
        o.data.color_attributes.active_color_index=0
    os.makedirs(A_[0],exist_ok=True);exportar(L,f'{A_[0]}/{f}.glb');print('OK',f,os.path.getsize(f'{A_[0]}/{f}.glb')//1024,flush=True)
