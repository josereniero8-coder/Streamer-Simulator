# uso: python entrada.py salida ver|hornea|limpia   -> pasillo del edificio para la llegada (ent.glb + ent.webp): e pasillo, h hoja de la puerta 3B
# Mismo sistema que pasillo.py: 1 unidad = 10 cm, y del mundo = -z del juego. Todo lleva la luz horneada en una sola imagen por malla.
import sys;ARG=sys.argv[1:];sys.argv=['x',ARG[0]]
from kit import *
import kit
import numpy as np
from PIL import Image
# pocos lados, como en glb.py
_c,_b,_l,_r=kit.cyl,kit.box,kit.lathe,kit.ring
def cyl(a,b,r,ma,bev=.02,n=48,r2=None):return _c(a,b,r,ma,bev if r>.3 else 0,max(8,min(n,int(10+r*12))),r2)
def box(p,s,ma,bev=.03,rot=(0,0,0),seg=3,taper=None,sub=0):return _b(p,s,ma,bev if min(s)>.12 else 0,rot,1,taper,sub)
def ring(p,r,w,ma,rot=(90,0,0),n=72,m=20,s=(1,1,1),arc=(0,360)):return _r(p,r,w,ma,rot,max(12,min(n,int(14+r*10))),6,s,arc)
def lathe(prof,ma,p=(0,0,0),rot=(0,0,0),n=64,sub=0):return _l(prof,ma,p,rot,24,sub)
OUT=ARG[0];MODO=ARG[1];SPP=int(os.environ.get('SPP','128'));H=25;Y0,Y1=-92.8,-114;X0,X1=-38,36;DX0,DX1=-10,0
reset();sc=bpy.context.scene
def guarda(nm,q):
    """quita el ruido del horneado (se fotografía un plano con la imagen) y la guarda lista para el juego"""
    A=np.load(f'{OUT}/{nm}.npy');m=A.max(-1)<1e-3
    for _ in range(12): # rellena lo que quedó vacío entre piezas
        c=np.zeros(m.shape,np.float32);t=np.zeros_like(A)
        for d in((1,0),(-1,0),(0,1),(0,-1)):w=np.roll(~m,d,(0,1)).astype(np.float32);t+=np.roll(A,d,(0,1))*w[...,None];c+=w
        k=m&(c>0);A[k]=t[k]/c[k][:,None];m=m&~k
    v=A.max(-1);A=np.where((v>.8)[...,None],A*((.8+.2*np.tanh((v-.8)/.6))/np.maximum(v,1e-5))[...,None],A);R_=len(A);im=bpy.data.images.new('l',R_,R_,float_buffer=True,alpha=False);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([A[::-1],np.ones((R_,R_,1),np.float32)],-1).astype(np.float32).ravel());im.update()
    ig=bpy.data.scenes.new('d');bpy.context.window.scene=ig;me=bpy.data.meshes.new('p');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);u=me.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=c
    M=bpy.data.materials.new('d');M.use_nodes=True;t=M.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeTexImage');i.image=im;i.interpolation='Closest';o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);me.materials.append(M);ig.collection.objects.link(bpy.data.objects.new('p',me))
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2;co=bpy.data.objects.new('c',c);co.location=(0,0,2);ig.collection.objects.link(co);ig.camera=co;r=ig.render;r.engine='CYCLES';ig.cycles.samples=1;ig.cycles.use_denoising=True;ig.cycles.pixel_filter_type='BOX';ig.cycles.filter_width=.01;r.resolution_x=r.resolution_y=R_;ig.view_settings.view_transform='Standard';r.image_settings.color_mode='RGB';r.filepath=f'{OUT}/l.png';bpy.ops.render.render(write_still=True,scene='d');Image.open(f'{OUT}/l.png').save(f'{OUT}/ent-{nm}.webp',quality=q,method=6);bpy.context.window.scene=sc;bpy.data.scenes.remove(ig)
if MODO=='limpia':guarda('e',84);guarda('h',86);sys.exit()
MT=lambda:mat('#b9bdc2',.35);MA='#5b2a14'
def granito():
    M,t,b=nodes('gra');co=t.nodes.new('ShaderNodeTexCoord');br=t.nodes.new('ShaderNodeTexBrick');br.offset=0;br.squash=1
    for k,v in dict(Scale=1,**{'Mortar Size':.045,'Brick Width':6,'Row Height':6,'Mortar Smooth':.1}).items():br.inputs[k].default_value=v
    br.inputs['Color1'].default_value=hx('#b9b1a4');br.inputs['Color2'].default_value=hx('#aaa294');br.inputs['Mortar'].default_value=hx('#6f695f');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3.2;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.8
    r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[0].color=hx('#5d574e');r.color_ramp.elements[1].position=.56;r.color_ramp.elements[1].color=hx('#ffffff');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.75
    t.links.new(co.outputs['Object'],br.inputs['Vector']);t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],r.inputs[0]);t.links.new(br.outputs['Color'],mx.inputs[6]);t.links.new(r.outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.5;return M
def yeso(c):return mat(c,.9,var=.10,bump=.12,bs=18)
CR=yeso('#e6d9bd');VE=mat('#5d7a6a',.55,var=.08);BL=mat('#efece4',.5)
def pared(y,s,huecos):
    """pared a lo largo de x con huecos (x0,x1,alto); s: hacia dónde mira"""
    xs=sorted({X0,X1,*[q for h in huecos for q in h[:2]]})
    for a,b in zip(xs,xs[1:]):
        h=next((h[2] for h in huecos if h[0]<=a and b<=h[1]),0)
        for z0,z1,m in((0,11,VE),(11,H,CR)):
            z0=max(z0,h)
            if z1>z0:box(((a+b)/2,y-s*.35,(z0+z1)/2),(b-a,.7,z1-z0),m,0)
        if not h:box(((a+b)/2,y+s*.12,.7),(b-a,.26,1.4),BL,.04);box(((a+b)/2,y+s*.1,11),(b-a,.22,.5),wood('#6b4327','#84553a','#4b2c19'),.05)
    box(((X0+X1)/2,y+s*.3,H-.35),(X1-X0,.6,.7),BL,.1)
def marco(cx,y,s,w=10,al=21,c=BL):
    for q in(-1,1):box((cx+q*(w/2+.45),y+s*.2,al/2),(1,.45,al),c,.06)
    box((cx,y+s*.2,al+.5),(w+2,.5,1),c,.07)
def hoja(cx,y,s,w=9.9,al=20.95,c=MA,dos=0):
    M=wood(c,'#74381c','#42200f',axis='Z',scale=.8,rough=.45);box((cx,y,al/2),(w,.45,al),M,.03)
    for q in((1,-1) if dos else (s,)):
        for zc,h in((15.3,8.4),(5.6,7.6)):
            for e in(-1,1):box((cx+e*(w/2-1.55),y+q*.26,zc),(.28,.16,h),M,.06);box((cx,y+q*.26,zc+e*(h/2-.14)),(w-3.1,.16,.28),M,.05)
            box((cx,y+q*.24,zc),(w-4.2,.12,h-1.4),M,.06)
    return M
def numero(cx,y,s,t):
    box((cx,y+s*.33,17.6),(2.3,.14,1.5),mat('#c9a24b',.35),.05);text(t,1.05,(cx,y+s*.42,17.22),mat('#2a1c0c',.5),rot=(90,0,0 if s<0 else 180),d=.03)
def tirador(x,y,s,d=1):
    m=MT();cyl((x,y+s*.22,10),(x,y+s*.95,10),.14,m);tube([(x,y+s*.9,10),(x+d*.6,y+s*.98,10),(x+d*1.6,y+s*.94,9.95)],.14,m,smooth=True);box((x,y+s*.26,9.3),(.75,.12,3.6),m,.05);cyl((x,y+s*.3,8.3),(x,y+s*.36,8.3),.18,mat('#17181b',.4))
def planta(x,y,k=1.5,se=2):
    lathe([(0,0),(1.3*k,0),(1.6*k,2.6*k),(1.7*k,2.6*k),(1.7*k,2.9*k),(1.45*k,2.9*k),(1.4*k,2.4*k),(0,2.4*k)],mat('#b9603f',.7,var=.1),(x,y,0));g=random.Random(se)
    for i in range(26):
        a=g.uniform(0,6.28);l=g.uniform(3,6.2)*k;t=g.uniform(.15,.8);P=[Vector((x,y,2.4*k))+Vector((math.cos(a)*l*t*u,math.sin(a)*l*t*u,l*(u-.42*t*u*u*u))) for u in(0,.3,.6,.85,1)];w=.42*k;n=Vector((-math.sin(a),math.cos(a),0));bm=bmesh.new();V=[[bm.verts.new(p+n*w*q*e) for e in(-1,1)] for p,q in zip(P,(.25,.8,1,.6,.05))]
        for i0 in range(4):bm.faces.new((V[i0][0],V[i0][1],V[i0+1][1],V[i0+1][0]))
        o=bm_obj(bm,mat(g.choice(['#3f7a3a','#4f8f43','#356b35']),.55))
# ---- piso, techo y paredes
box(((X0+X1)/2,(Y0+Y1)/2,-.25),(X1-X0+1.4,Y0-Y1,.5),granito(),0);box(((X0+X1)/2,(Y0+Y1)/2,H+.25),(X1-X0+1.4,Y0-Y1+1.4,.5),yeso('#f2efe6'),0)
pared(Y0,-1,[(DX0,DX1,21)]);pared(Y1,1,[]);marco(-5,Y0,-1)
for s in(-1,1):box((-5+s*5.06,Y0+.6,10.5),(.12,1.6,21),BL,0)
box((-5,Y0+.6,21.05),(10,1.6,.1),BL,0);box((-5,Y0+.9,.05),(10,2.2,.12),mat('#8a8273',.5),0)
# vecinos
for cx,y,s,t in((20,Y0,-1,'3C'),(-14,Y1,1,'3A'),(14,Y1,1,'3D')):marco(cx,y,s);hoja(cx,y+s*.12,s);numero(cx,y+s*.1,s,t);tirador(cx-4*(1 if s<0 else -1),y+s*.12,s,1 if s<0 else -1);cyl((cx,y+s*.3,15),(cx,y+s*.42,15),.2,MT())
# fondo izquierdo: ventana con luz de la calle; fondo derecho: ascensor
yc=(Y0+Y1)/2
for z0,z1,m in((0,9,VE),(21,H,CR)):box((X0-.35,yc,(z0+z1)/2),(.7,Y0-Y1,z1-z0),m,0)
for a,b in((Y1,yc-5),(yc+5,Y0)):box((X0-.35,(a+b)/2,15),(.7,b-a,12),CR,0)
E_=mat('#dff0ff',.5,e=5.5);box((X0-.9,yc,15),(.1,10,12),E_,0)
for s in(-1,0,1):box((X0-.2,yc+s*4.8,15),(.7,.5,12),BL,.05)
for z in(9.2,15,20.8):box((X0-.2,yc,z),(.7,10,.5),BL,.05)
box((X0+.3,yc,8.9),(1.6,11.4,.4),BL,.06)
for z0,z1,m in((0,11,VE),(11,H,CR)):box((X1+.35,yc,(z0+z1)/2),(.7,Y0-Y1,z1-z0),m,0)
ac=mat('#a9aeb4',.4,var=.06);box((X1-.05,yc,11),(.5,13,22),mat('#6d7278',.4),.08);[box((X1-.3,yc+s*2.75,10.6),(.4,5.4,20.6),ac,.06) for s in(-1,1)];box((X1-.35,yc-7.9,11.4),(.2,1.3,2.6),mat('#d5d9de',.4),.05);cyl((X1-.45,yc-7.9,11.9),(X1-.55,yc-7.9,11.9),.3,mat('#ffb84a',.4,e=2.5));cyl((X1-.45,yc-7.9,10.9),(X1-.55,yc-7.9,10.9),.3,mat('#e8e8e8',.4));box((X1-.4,yc,22.9),(.2,3,1.2),mat('#17181b',.4),.05);text('3',.95,(X1-.52,yc,22.55),mat('#ff7a3a',.5,e=4),rot=(90,0,-90),d=.02)
# lámparas del techo
for x in(-24,-5,16):lathe([(0,-1.0),(1.4,-.9),(2.2,-.35),(2.3,0),(0,0)],mat('#fff3dc',.5,e=3.4),(x,yc,H-.05));ring((x,yc,H-.12),2.35,.16,mat('#8d6b3a',.4),rot=(0,0,0))
# cosas del pasillo
box((-5,Y0-3.4,.12),(8.4,4.6,.22),mat('#7a4a2b',.95,var=.25,bump=.4,bs=60),.04);box((-5,Y0-3.4,.2),(7.4,3.6,.12),mat('#8f5a35',.95,var=.25,bump=.4,bs=60),.02);text('HOLA',1.5,(-5,Y0-3.9,.27),mat('#2b1a10',.9),rot=(0,0,0),d=.01)
planta(-32,Y0-3.2);planta(30.5,Y1+3.2,1.35,5)
cyl((6.6,Y0-1.0,7.4),(6.6,Y0-1.0,11.6),.72,mat('#c9241d',.35));cyl((6.6,Y0-1,11.6),(6.6,Y0-1,12.3),.25,mat('#17181b',.4));tube([(6.6,Y0-1,12.1),(7.5,Y0-1.1,11.8),(7.5,Y0-1.2,8.6)],.13,mat('#17181b',.5),smooth=True);box((6.6,Y0-.16,14.4),(2,.12,2),mat('#c9241d',.5),.04);text('EXT',.62,(6.6,Y0-.25,14.2),mat('#ffffff',.5),d=.01)
box((2.1,Y0-.2,12.2),(1.1,.22,1.8),mat('#e8e4da',.4),.08);cyl((2.1,Y0-.3,12.4),(2.1,Y0-.42,12.4),.26,mat('#c9a24b',.3))
with at((0,Y1+.2,16.5)):box((0,0,0),(10,.3,6.6),wood('#6b4327','#84553a','#4b2c19'),.06);box((0,.18,0),(8.8,.1,5.4),mat('#f1ece0',.7),0);[cyl((x,.2,z),(x,.2+d,z),r,mat(c,.8),0) for x,z,r,d,c in((-1.6,.3,1.7,.03,'#d9704a'),(.7,-.5,1.35,.05,'#e8b04a'),(2.3,.8,.9,.07,'#3f6f8f'))];box((0,.24,-1.7),(6.8,.04,.35),mat('#4f8f83',.8),0)
fij=[o for o in bpy.data.objects if o.type in('MESH','FONT','CURVE')]
# hoja de la 3B (cerrada), por separado
hoja(-5,Y0+.55,-1,dos=1);numero(-5,Y0+.55,-1,'3B');tirador(-9,Y0+.55,-1,1);tirador(-9,Y0+.55,1,1);cyl((-5,Y0+.26,15),(-5,Y0+.12,15),.22,MT())
puer=[o for o in bpy.data.objects if o.type in('MESH','FONT','CURVE') and o not in fij]
area((-5,Y0+22,17),(-5,Y0,10),12,900,'#ffe2b8');DEN=[o for o in bpy.data.objects if o.type=='LIGHT'][-1]
area((X0+1,yc,15),(X0+30,yc,6),9,2600,'#dcecff')
for x in(-24,-5,16):area((x,yc,H-1.6),(x,yc,0),4,620,'#ffdfae')
w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.93,.84,1);w.node_tree.nodes['Background'].inputs[1].default_value=.25
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=0;sc.cycles.max_bounces=8;sc.render.threads_mode='AUTO'
K=float(os.environ.get('K','.06'))
for l in bpy.data.lights:l.energy*=K*10
if MODO=='ver':
    sc.render.resolution_x,sc.render.resolution_y=874,402;sc.cycles.samples=24
    for i,(p,t) in enumerate((((26,yc,16),(-12,yc+3,12)),((-3,Y1+1.5,16),(-6,Y0,12)),((-26,yc,16),(20,yc,11)))):
        c=cam(p,t,20);sc.camera=bpy.context.object if bpy.context.object and bpy.context.object.type=='CAMERA' else [o for o in bpy.data.objects if o.type=='CAMERA'][-1];sc.camera.data.dof.use_dof=False;sc.camera.data.type='PERSP';sc.camera.data.sensor_width=36;sc.camera.data.lens=17;shoot(f'{OUT}/ver{i}.png')
    sys.exit()
def junta(L,nm,R_):
    dg=bpy.context.evaluated_depsgraph_get();N=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);me.transform(o.matrix_world);q=bpy.data.objects.new(nm,me);sc.collection.objects.link(q);N.append(q)
    for o in L:o.hide_render=True;o.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT')
    for q in N:q.select_set(True)
    bpy.context.view_layer.objects.active=N[0];bpy.ops.object.join();o=bpy.context.object;o.name=nm
    for u in list(o.data.uv_layers):o.data.uv_layers.remove(u)
    o.data.uv_layers.new(name='UVMap');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0025,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');print(nm,'tris',sum(len(p.vertices)-2 for p in o.data.polygons));return o
a=junta(fij,'e',0);h=junta(puer,'h',0)
for o,R_,q in((a,2048,82),(h,1024,84)):
    h.hide_render=o is a;DEN.hide_render=o is a # el marco se hornea con la puerta abierta, si no queda negro
    im=bpy.data.images.new('b'+o.name,R_,R_,float_buffer=True)
    for m in {s.material for s in o.material_slots if s.material}:
        n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;n.name='BK';m.node_tree.nodes.active=n
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;sc.render.bake.margin=6;sc.render.bake.use_pass_glossy=False if hasattr(sc.render.bake,'use_pass_glossy') else False
    bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','EMIT'});A=np.array(im.pixels[:],np.float32).reshape(R_,R_,4)[::-1,:,:3];np.save(f'{OUT}/{o.name}.npy',A)
# a metros, con la bisagra de la hoja en su origen
for o in(a,h):o.data.transform(Matrix.Scale(.1,4)@(Matrix.Translation((0,-(Y0+.55),0)) if o is h else Matrix()));o.data.materials.clear();m=bpy.data.materials.new(o.name);o.data.materials.append(m);[p.__setattr__('material_index',0) for p in o.data.polygons]
bpy.ops.object.select_all(action='DESELECT')
for o in(a,h):o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/ent.glb',export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_normals=False,export_materials='EXPORT',export_image_format='NONE');guarda('e',84);guarda('h',86);print('listo')
