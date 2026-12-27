# uso: python telas.py salida.blend   -> ropa de cama con tela simulada (metros; origen en el centro de la cama, piso z=0)
import bpy,sys,math,bmesh,random
from mathutils import Vector,noise
OUT=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.frame_end=200;col=S.collection
def ob(n,bm):
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);col.objects.link(o);return o
def act(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def caja(n,c,s,bev=.03):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))+Vector(c)) for v in bm.verts];o=ob(n,bm)
    m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=4;act(o);bpy.ops.object.modifier_apply(modifier='b');return o
def choque(o,gr=.004,fr=8):
    o.modifiers.new('c','COLLISION');c=o.collision;c.thickness_outer=gr;c.cloth_friction=fr;c.damping=.6
def rejilla(n,x0,x1,y0,y1,z,nx,ny,fz=lambda x,y:0):
    bm=bmesh.new();u=bm.loops.layers.uv.new('UVMap');V=[[bm.verts.new((x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,z+fz(i/nx,j/ny))) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny):
            f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
            for l,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):l[u].uv=((x1-x0)*a/nx,(y1-y0)*b/ny)
    return ob(n,bm)
def tela(o,masa=.3,ten=12,flex=.4,pres=None,enc=0,gr=.006,auto=True,q=8):
    m=o.modifiers.new('t','CLOTH');s=m.settings;s.quality=q;s.mass=masa;s.tension_stiffness=s.compression_stiffness=ten;s.shear_stiffness=ten*.5;s.bending_stiffness=flex;s.air_damping=2;s.shrink_min=enc
    if pres is not None:s.use_pressure=True;s.uniform_pressure_force=pres
    k=m.collision_settings;k.distance_min=gr;k.collision_quality=4;k.use_self_collision=auto;k.self_distance_min=gr;m.point_cache.frame_end=200
def corre(o,n):
    for f in range(1,n+1):S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;S.frame_set(1);print('listo',o.name,len(me.polygons),flush=True)
piso=caja('piso',(0,0,-.05),(6,6,.1));choque(piso)
col_=caja('colchon',(0,-.01,.285),(.89,1.57,.20),.05);choque(col_)
marco=caja('marco',(0,-.01,.13),(.95,1.64,.14),.01);choque(marco)
cab=caja('cabecera',(0,.81,.3),(.97,.04,.6),.01);choque(cab)
# almohadas: dos telas cosidas e infladas
def almohada(n,c,w,h,rx,rz,pres,seed):
    N=34;M=22;bm=bmesh.new();u=bm.loops.layers.uv.new('UVMap');L=[]
    for s in(1,-1):
        V=[[bm.verts.new(((i/N-.5)*w,(j/M-.5)*h,s*.012*(1-abs(i/N*2-1)**6)*(1-abs(j/M*2-1)**6)+s*.002+noise.noise((i*.4,j*.4,seed+s))*.004)) for j in range(M+1)] for i in range(N+1)]
        for i in range(N):
            for j in range(M):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];q=q if s>0 else q[::-1];f=bm.faces.new([V[a][b] for a,b in q])
                for l,(a,b) in zip(f.loops,q):l[u].uv=(a/N*w+(s<0)*w,b/M*h)
        L.append(V)
    bor=[v for V in L for i,r in enumerate(V) for j,v in enumerate(r) if i in(0,N) or j in(0,M)];bmesh.ops.remove_doubles(bm,verts=bor,dist=.006);o=ob(n,bm);from mathutils import Euler,Matrix
    tela(o,.25,18,.35,pres,-.03,.003,False,6);o.modifiers['t'].settings.effector_weights.gravity=0;corre(o,45);h0=max(v.co.z for v in o.data.vertices);[setattr(v.co,'z',v.co.z*.068/h0*(.8 if v.co.z<0 else 1)) for v in o.data.vertices] # alto real de una almohada
    o.data.transform(Matrix.Translation(c)@Euler((math.radians(rx),0,math.radians(rz))).to_matrix().to_4x4());return o
A=almohada('alm1',(-.215,.605,.462),.45,.33,17,4,1.2,1);B=almohada('alm2',(.215,.605,.462),.45,.33,17,-3,1.2,5)
# edredón: tela gruesa, cae por los lados y a los pies; el borde de arriba queda quieto
def fija(o,y):
    g=o.vertex_groups.new(name='p');g.add([v.index for v in o.data.vertices if v.co.y>y and abs(v.co.x)<.36],1,'ADD');o.modifiers['t'].settings.vertex_group_mass='p'
f=lambda x,y:noise.noise((x*3,y*4,2))*.02+noise.noise((x*8,y*9,5))*.012
E=rejilla('edredon',-.69,.69,-1.03,.40,.44,66,70,f);tela(E,.3,12,.8,None,-.055,.006,True,5);fija(E,.33);corre(E,60);choque(E,.006,20)
Mn=rejilla('manta',-.66,.66,-.60,-.14,.475,60,22,lambda x,y:noise.noise((x*3,y*3,7))*.015);tela(Mn,.4,14,1.2,None,0,.006,False,6);corre(Mn,60)
for o in(piso,):bpy.data.objects.remove(o)
for o in(A,B,E,Mn,col_):
    o.modifiers.clear();act(o);bpy.ops.object.shade_smooth()
for o in(marco,cab):bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
# foto de control
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.35
l=bpy.data.lights.new('a','AREA');l.energy=60;l.size=1;lo=bpy.data.objects.new('a',l);col.objects.link(lo);lo.location=(-2,-1,1.6);lo.rotation_mode='QUATERNION';lo.rotation_quaternion=(Vector((0,0,.4))-lo.location).to_track_quat('-Z','Y')
c=bpy.data.cameras.new('c');c.lens=30;co=bpy.data.objects.new('c',c);col.objects.link(co);co.location=(-1.5,-1.9,1.5);co.rotation_mode='QUATERNION';co.rotation_quaternion=(Vector((0,-.1,.35))-co.location).to_track_quat('-Z','Y');S.camera=co
S.render.engine='CYCLES';S.cycles.samples=8;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=640,460;S.render.image_settings.file_format='JPEG';S.render.filepath=OUT+'.jpg';bpy.ops.render.render(write_still=True)
