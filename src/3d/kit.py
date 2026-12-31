# Herramientas para modelar y renderizar. 1 unidad = 10 cm. x derecha, y hacia el fondo, z arriba.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler
pi=math.pi; R=math.radians
FONT=os.environ.get('RUBIK','')
_m={}; PAR=[None]
def hx(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)+(1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); PAR[0]=None
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes['Principled BSDF']
def mat(c,r=.45,m=0,e=0,tr=0,coat=0,bump=0,bs=60,sheen=0,sss=0,alpha=1,spec=.5,var=0,ior=1.45,aniso=0):
    """color, rugosidad, metal, emisión, transparencia, barniz, relieve"""
    k=(c,r,m,e,tr,coat,bump,bs,sheen,sss,alpha,spec,var,ior)
    if k in _m:return _m[k]
    M,t,b=nodes('m'); C=hx(c); I=b.inputs
    I['Base Color'].default_value=C;I['Roughness'].default_value=r;I['Metallic'].default_value=m;I['Transmission Weight'].default_value=tr;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.08
    I['Sheen Weight'].default_value=sheen;I['Subsurface Weight'].default_value=sss;I['Alpha'].default_value=alpha;I['Specular IOR Level'].default_value=spec;I['IOR'].default_value=ior
    if sss:I['Subsurface Radius'].default_value=(.1,.05,.03)
    if e:I['Emission Color'].default_value=C;I['Emission Strength'].default_value=e*.42
    if bump or var:
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bs;n.inputs['Detail'].default_value=6;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector'])
        if bump:
            u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
        if var:
            x=t.nodes.new('ShaderNodeMapRange');x.inputs['From Min'].default_value=.3;x.inputs['From Max'].default_value=.7;x.inputs['To Min'].default_value=max(.02,r-var);x.inputs['To Max'].default_value=min(1,r+var);t.links.new(n.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],b.inputs['Roughness'])
    _m[k]=M;return M
def ramp(t,stops):
    r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for i,(p,c) in enumerate(stops):e[i].position=p;e[i].color=hx(c)
    return r
def wood(a,b,c,scale=1,rough=.42,axis='X',coat=.15):
    k=('w',a,b,c,scale,rough,axis)
    if k in _m:return _m[k]
    M,t,B=nodes('wood');co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');s=(.12,1.6,1.6) if axis=='X' else (1.6,1.6,.12) if axis=='Z' else (1.6,.12,1.6)
    mp.inputs['Scale'].default_value=[v*scale for v in s];n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3;n.inputs['Detail'].default_value=12;n.inputs['Distortion'].default_value=1.4
    n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=26;n2.inputs['Detail'].default_value=4
    r=ramp(t,[(.3,a),(.5,b),(.68,c)]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.35
    L=t.links.new;L(co.outputs['Object'],mp.inputs[0]);L(mp.outputs[0],n.inputs['Vector']);L(mp.outputs[0],n2.inputs['Vector']);L(n.outputs[0],r.inputs[0]);L(r.outputs[0],mx.inputs[6]);L(n2.outputs[0],mx.inputs[7]);L(mx.outputs[2],B.inputs['Base Color'])
    u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.12;u.inputs['Distance'].default_value=.02;L(n2.outputs[0],u.inputs['Height']);L(u.outputs[0],B.inputs['Normal']);B.inputs['Roughness'].default_value=rough;B.inputs['Coat Weight'].default_value=coat;B.inputs['Coat Roughness'].default_value=.25
    _m[k]=M;return M
def mesh_mat(c='#15171c',scale=9,hole=.36,r=.5,m=.6,inv=0):
    """chapa perforada: agujeros reales con transparencia"""
    k=('p',c,scale,hole,m)
    if k in _m:return _m[k]
    M,t,B=nodes('perf');B.inputs['Base Color'].default_value=hx(c);B.inputs['Roughness'].default_value=r;B.inputs['Metallic'].default_value=m
    co=t.nodes.new('ShaderNodeTexCoord');v=t.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=scale;v.inputs['Randomness'].default_value=0;g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=hole
    L=t.links.new;L(co.outputs['UV'],v.inputs['Vector']);L(v.outputs['Distance'],g.inputs[0]);L(g.outputs[0],B.inputs['Alpha']);_m[k]=M;return M
def glass(c='#ffffff',r=0,a=.12):
    k=('g',c,r,a)
    if k in _m:return _m[k]
    M=bpy.data.materials.new('glass');M.use_nodes=True;t=M.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeMixShader');T=t.nodes.new('ShaderNodeBsdfTransparent');T.inputs[0].default_value=hx(c);G=t.nodes.new('ShaderNodeBsdfGlossy');G.inputs['Roughness'].default_value=.03+r;f=t.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.45;ad=t.nodes.new('ShaderNodeMath');ad.inputs[1].default_value=a*.3
    L=t.links.new;L(f.outputs[0],ad.inputs[0]);L(ad.outputs[0],x.inputs[0]);L(T.outputs[0],x.inputs[1]);L(G.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);_m[k]=M;return M
def _add(o,ma,smooth=1,bev=0,seg=3,sub=0):
    if o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
    if ma:o.data.materials.append(ma)
    if PAR[0]:o.parent=PAR[0]
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=R(40);b.harden_normals=False
    if sub:
        s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    if smooth and o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
        if not sub:
            try:
                a=o.modifiers.new('n','WEIGHTED_NORMAL');a.keep_sharp=True
            except Exception:pass
            o.data.set_sharp_from_angle(angle=R(38))
    return o
def grp(loc=(0,0,0),rot=(0,0,0),sc=1,par=None):
    e=bpy.data.objects.new('g',None);bpy.context.scene.collection.objects.link(e);e.location=loc;e.rotation_euler=[R(a) for a in rot];e.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc;e.parent=par if par else PAR[0];return e
class at:
    """with at(pos,rot): todo lo de adentro queda en ese sistema"""
    def __init__(s,loc=(0,0,0),rot=(0,0,0),sc=1):s.a=(loc,rot,sc)
    def __enter__(s):s.o=PAR[0];PAR[0]=grp(*s.a);return PAR[0]
    def __exit__(s,*a):PAR[0]=s.o
def bm_obj(bm,ma,**k):
    me=bpy.data.meshes.new('x');bm.normal_update();bm.to_mesh(me);bm.free();return _add(bpy.data.objects.new('x',me),ma,**k)
def box(p,s,ma,bev=.03,rot=(0,0,0),seg=3,taper=None,sub=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);uv=bm.loops.layers.uv.new()
    for v in bm.verts:
        if taper and v.co.z>0:v.co.x*=taper[0];v.co.y*=taper[1]
        v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    bm.normal_update()
    for f in bm.faces:
        n=[abs(q) for q in f.normal];i=n.index(max(n))
        for l in f.loops:c=l.vert.co;l[uv].uv=(c.y,c.z) if i==0 else (c.x,c.z) if i==1 else (c.x,c.y)
    o=bm_obj(bm,ma,bev=min(bev,min(s)*.49),seg=seg,sub=sub);o.location=p;o.rotation_euler=[R(a) for a in rot];return o
def _dir(o,a,b):
    d=Vector(b)-Vector(a);o.location=(Vector(a)+Vector(b))/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y')
def cyl(a,b,r,ma,bev=.02,n=48,r2=None):
    L=(Vector(b)-Vector(a)).length;bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=L);uv=bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            c=l.vert.co
            if abs(f.normal.z)>.7:l[uv].uv=(c.x,c.y)
            else:
                an=math.atan2(c.y,c.x);fa=math.atan2(f.calc_center_median().y,f.calc_center_median().x)
                if an-fa>pi:an-=2*pi
                if fa-an>pi:an+=2*pi
                l[uv].uv=(an*r,c.z)
    o=bm_obj(bm,ma,bev=min(bev,r*.45,L*.45) if bev else 0);_dir(o,a,b);return o
def ball(p,r,ma,s=(1,1,1),rot=(0,0,0),n=32):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n*2,v_segments=n,radius=r,calc_uvs=True);o=bm_obj(bm,ma);o.location=p;o.scale=s;o.rotation_euler=[R(a) for a in rot];return o
def ring(p,r,w,ma,rot=(90,0,0),n=72,m=20,s=(1,1,1),arc=(0,360)):
    """toro o arco; por defecto mira al frente"""
    pts=[(math.cos(R(a))*r,math.sin(R(a))*r,0) for a in[arc[0]+(arc[1]-arc[0])*i/n for i in range(n+(arc[1]-arc[0]<360))]];o=tube(pts,w,ma,cyc=arc[1]-arc[0]>=360);o.location=p;o.rotation_euler=[R(a) for a in rot];o.scale=s;return o
def tube(pts,r,ma,cyc=False,smooth=False,res=6,prof=None):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True;c.resolution_u=14
    if smooth:
        s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
        for b,p in zip(s.bezier_points,pts):b.co=p;b.handle_left_type=b.handle_right_type='AUTO'
    else:
        s=c.splines.new('POLY');s.points.add(len(pts)-1)
        for b,p in zip(s.points,pts):b.co=(*p,1)
        s.use_smooth=True
    s.use_cyclic_u=cyc
    o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);c.materials.append(ma)
    if PAR[0]:o.parent=PAR[0]
    return o
def poly(pts,d,ma,p=(0,0,0),rot=(90,0,0),bev=.03,seg=3,holes=(),smooth=1):
    """figura plana extruida; pts en (x,z) mirando al frente"""
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=d/2
    for q in[pts,*holes]:
        s=c.splines.new('POLY');s.points.add(len(q)-1);s.use_cyclic_u=True
        for b,v in zip(s.points,q):b.co=(v[0],v[1],0,1)
    o=bpy.data.objects.new('p',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.dissolve_limit(bm,angle_limit=R(1),verts=bm.verts,edges=bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    uv=bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:l[uv].uv=(l.vert.co.x,l.vert.co.y)
    me.materials.clear();o=bm_obj(bm,ma,bev=min(bev,d*.45),seg=seg);o.location=p;o.rotation_euler=[R(a) for a in rot];return o
def rr(w,h,r,n=8,x=0,z=0):
    P=[]
    for cx,cz,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):t=R(a+90*i/n);P.append((x+cx+math.cos(t)*r,z+cz+math.sin(t)*r))
    return P
def circ(r,n=40,x=0,z=0,a0=0):return[(x+math.cos(a0+i/n*2*pi)*r,z+math.sin(a0+i/n*2*pi)*r) for i in range(n)]
def lathe(prof,ma,p=(0,0,0),rot=(0,0,0),n=64,sub=0):
    """perfil (radio, altura) girado sobre z"""
    bm=bmesh.new();vs=[bm.verts.new((r,0,z)) for r,z in prof]
    for a,b in zip(vs,vs[1:]):bm.edges.new((a,b))
    bmesh.ops.spin(bm,geom=bm.verts[:]+bm.edges[:],cent=(0,0,0),axis=(0,0,1),angle=2*pi,steps=n);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=bm_obj(bm,ma,sub=sub);o.location=p;o.rotation_euler=[R(a) for a in rot];return o
def text(s,size,p,ma,rot=(90,0,0),d=.004,al='CENTER'):
    c=bpy.data.curves.new('tx','FONT');c.body=s;c.size=size;c.align_x=al;c.align_y='CENTER';c.extrude=d
    if FONT:c.font=bpy.data.fonts.get('Rubik') or bpy.data.fonts.load(FONT,check_existing=True)
    o=bpy.data.objects.new('tx',c);bpy.context.scene.collection.objects.link(o);c.materials.append(ma);o.location=p;o.rotation_euler=[R(a) for a in rot];o.parent=PAR[0];return o
def soft(p,s,ma,sq=.5,rot=(0,0,0),sub=3,f=None):
    """caja muy redondeada; f deforma cada vértice"""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True)
    for v in bm.verts:
        c=v.co*2;q=Vector([math.copysign(abs(x)**1,x) for x in c]);n=q.normalized()*max(abs(x) for x in q);w=q.lerp(n,sq);v.co=Vector((w.x*s[0]/2,w.y*s[1]/2,w.z*s[2]/2))
        if f:v.co=Vector(f(*v.co))
    o=bm_obj(bm,ma,sub=2);o.location=p;o.rotation_euler=[R(a) for a in rot];return o
def fan(p,r,frame,blade,hub,rot=(90,0,0),n=9,led=None,d=.25,round_=False,spin=True,noblade=False):
    with at(p,rot):
        F=grp()
        o=PAR[0];PAR[0]=F
        if round_:
            poly(circ(r*1.08),d,frame,rot=(0,0,0),holes=[circ(r)],bev=.02)
        else:
            poly(rr(r*2.12,r*2.12,r*.2),d,frame,rot=(0,0,0),holes=[circ(r)],bev=.02)
            for x in(-1,1):
                for y in(-1,1):cyl((x*r*.93,y*r*.93,d/2),(x*r*.93,y*r*.93,d/2+.01),r*.06,mat('#888c94',.3,1),bev=0,n=16)
        if led:ring((0,0,d/2-.01),r*1.0,r*.035,led,rot=(0,0,0))
        if not noblade:
            cyl((0,0,-d*.3),(0,0,d*.42),r*.33,hub,bev=.02);cyl((0,0,d*.42),(0,0,d*.43),r*.2,mat('#c8ccd4',.35,.6),bev=0)
            for i in range(n):
                bm=bmesh.new();K=6;V=[]
                for j in range(K+1):
                    u=j/K;q=r*(.3+.66*u);sw=.32*u*u;wd=(.62-.1*u)*(9/n)**.7*.92
                    V.append([bm.verts.new((math.cos(sw+s*wd/2)*q,math.sin(sw+s*wd/2)*q,s*d*.33*(1-.35*u))) for s in(-1,-.33,.33,1)])
                for j in range(K):
                    for m in range(3):bm.faces.new((V[j][m],V[j+1][m],V[j+1][m+1],V[j][m+1]))
                o2=bm_obj(bm,blade);so=o2.modifiers.new('so','SOLIDIFY');so.thickness=.012;o2.rotation_euler=(0,0,i/n*2*pi)
        PAR[0]=o
    return F
# ---- render
def world(k=1,c0='#e9eef7',c1='#6d7687'):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;b=t.nodes['Background'];co=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=ramp(t,[(0,'#3a3f4a'),(.48,c1),(.75,c0)]);a=t.nodes.new('ShaderNodeMapRange');a.inputs['From Min'].default_value=-1
    L=t.links.new;L(co.outputs['Generated'],s.inputs[0]);L(s.outputs['Z'],a.inputs[0]);L(a.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Color']);b.inputs['Strength'].default_value=k
def area(p,to,size,pw,c='#ffffff',cam=False,shape='RECTANGLE',sy=None):
    l=bpy.data.lights.new('a','AREA');l.shape=shape;l.size=size;l.size_y=sy or size;l.energy=pw;l.color=hx(c)[:3];o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(to)-Vector(p)).to_track_quat('-Z','Y');o.visible_camera=cam;return o
def cam(p,to,lens=85):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=500;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(to)-Vector(p)).to_track_quat('-Z','Y');bpy.context.scene.camera=o;return o
def catcher(z=0,s=60,ma=None):
    o=box((0,0,z-.05),(s,s,.1),ma or mat('#cfd3da',.6),bev=0);o.is_shadow_catcher=True;return o
def setup(w,h,spp=64,alpha=True,exp=.42,look='AgX - Medium High Contrast'):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.03;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=16;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.film_transparent=alpha;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if alpha else 'RGB';s.view_settings.view_transform='AgX';s.view_settings.exposure=exp
    try:s.view_settings.look=look
    except Exception:pass
    s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','4'));return s
def shoot(path):bpy.context.scene.render.filepath=path;bpy.ops.render.render(write_still=True)
def bounds():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
    for o in bpy.context.scene.objects:
        if o.type in('MESH','CURVE','FONT') and not o.is_shadow_catcher:
            e=o.evaluated_get(dg);me=e.to_mesh();V=me.vertices;P+=[e.matrix_world@V[i].co for i in range(0,len(V),max(1,len(V)//400))]+([e.matrix_world@f(V,key=lambda v:v.co[i]).co for f in(min,max) for i in range(3)] if len(V) else []);e.to_mesh_clear()
    return P
def frame_cam(az=-28,el=16,lens=90,pad=1.1,asp=1):
    """encuadra lo que haya en la escena"""
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.scene.render.resolution_x=bpy.context.scene.render.resolution_y=600
    P=bounds();c=Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in range(3)]);d=Vector((math.sin(R(az))*math.cos(R(el)),-math.cos(R(az))*math.cos(R(el)),math.sin(R(el))));D=max((p-c).length for p in P)*2*lens/36
    for _ in range(6):
        o=cam(c+d*D,c,lens);bpy.context.view_layer.update();q=[wc(bpy.context.scene,o,p) for p in P];x0,x1=min(v.x for v in q),max(v.x for v in q);y0,y1=min(v.y for v in q),max(v.y for v in q);M=o.matrix_world.to_3x3();k=D*36/lens
        c=c+M@Vector((((x0+x1)/2-.5)*k,((y0+y1)/2-.5)*k,0));D*=max(x1-x0,y1-y0)*pad;bpy.data.objects.remove(o)
    return cam(c+d*D,c,lens)
def studio(sz=5):
    k=sz/5;world(.55);area((-6*k,-7*k,9*k),(0,0,2*k),6*k,900*k*k);area((8*k,-3*k,5*k),(0,0,2*k),4*k,330*k*k,'#dfe9ff');area((2*k,8*k,8*k),(0,0,2*k),5*k,620*k*k);area((0,-12*k,1.5*k),(0,0,2*k),4*k,90*k*k)
def guarda(OUT,nm,sal,q):
    """quita el ruido del horneado (se fotografía un plano con la imagen) y la guarda lista para el juego"""
    import numpy as np;from PIL import Image
    A=np.load(f'{OUT}/{nm}.npy');m=A.max(-1)<1e-3
    for _ in range(12): # rellena lo que quedó vacío entre piezas
        c=np.zeros(m.shape,np.float32);t=np.zeros_like(A)
        for d in((1,0),(-1,0),(0,1),(0,-1)):w=np.roll(~m,d,(0,1)).astype(np.float32);t+=np.roll(A,d,(0,1))*w[...,None];c+=w
        k=m&(c>0);A[k]=t[k]/c[k][:,None];m=m&~k
    v=A.max(-1);A=np.where((v>.8)[...,None],A*((.8+.2*np.tanh((v-.8)/.6))/np.maximum(v,1e-5))[...,None],A);R_=len(A);im=bpy.data.images.new('l',R_,R_,float_buffer=True,alpha=False);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([A[::-1],np.ones((R_,R_,1),np.float32)],-1).astype(np.float32).ravel());im.update()
    sc=bpy.context.scene;ig=bpy.data.scenes.new('d');bpy.context.window.scene=ig;me=bpy.data.meshes.new('p');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=c
    M=bpy.data.materials.new('d');M.use_nodes=True;t=M.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeTexImage');i.image=im;i.interpolation='Closest';o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);me.materials.append(M);ig.collection.objects.link(bpy.data.objects.new('p',me))
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2;co=bpy.data.objects.new('c',c);co.location=(0,0,2);ig.collection.objects.link(co);ig.camera=co;r=ig.render;r.engine='CYCLES';ig.cycles.samples=1;ig.cycles.use_denoising=True;ig.cycles.pixel_filter_type='BOX';ig.cycles.filter_width=.01;r.resolution_x=r.resolution_y=R_;ig.view_settings.view_transform='Standard';r.image_settings.color_mode='RGB';r.filepath=f'{OUT}/l.png';bpy.ops.render.render(write_still=True,scene='d');Image.open(f'{OUT}/l.png').save(f'{OUT}/{sal}.webp',quality=q,method=6);bpy.context.window.scene=sc;bpy.data.scenes.remove(ig)
