# uso: python nevera.py salida ver|hornea|limpia  -> interior de la heladera (nev.glb: n adentro, d arriba, e congelador + nev-n.webp y nev-p.webp)
# 1 unidad = 10 cm; x igual al juego, y = -z del juego, z = altura. La luz va horneada en la imagen, como en entrada.py.
# ESC = json de saca.mjs con lo escaneado de la cocina (node saca.mjs 3d/pas.glb esc.json); AVO = Avocado.glb de glTF-Sample-Assets (Microsoft, CC0)
import sys;ARG=sys.argv[1:];sys.argv=['x',ARG[0]]
from kit import *
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
OUT,MODO=ARG[:2];SPP=int(os.environ.get('SPP','160'));RA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
reset();sc=bpy.context.scene;sc.render.engine='CYCLES'
X0,X1=-20.4,-15.2;Y0,Y1=-82.6,-76.8;YC=-79.7;UP,LO=(8.45,17.85),(.95,7.55)
BL=mat('#eef1f2',.42);GR=mat('#c9ced1',.35);LUZ=mat('#fff6e6',.5,e=9)
# ---- lo escaneado: el atlas de la casa y los pedazos que hacen falta
Image.open(RA+'/3d/f-esc.webp').convert('RGB').save(OUT+'/esc.png');Image.open(RA+'/3d/f-esc-n.webp').convert('RGB').save(OUT+'/escn.png')
def esc_mat():
    M,t,b=nodes('esc');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(OUT+'/esc.png');t.links.new(i.outputs[0],b.inputs['Base Color']);n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(OUT+'/escn.png');n.image.colorspace_settings.name='Non-Color';s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(n.outputs[0],s.inputs[0]);t.links.new(s.outputs[2],b.inputs['Roughness']);c=t.nodes.new('ShaderNodeCombineColor');t.links.new(s.outputs[0],c.inputs[0]);t.links.new(s.outputs[1],c.inputs[1]);c.inputs[2].default_value=.95;u=t.nodes.new('ShaderNodeNormalMap');t.links.new(c.outputs[0],u.inputs['Color']);t.links.new(u.outputs[0],b.inputs['Normal']);return M
EM=esc_mat();D=json.load(open(os.environ['ESC']));EP=np.array(D['p']);EU=np.array(D['u']);EI=np.array(D['i']).reshape(-1,3);EC=EP[EI].mean(1)
# pedazos sueltos: cada uno con su caja
_k={};_i=[_k.setdefault(tuple(q),len(_k)) for q in np.round(EP,4).tolist()];_p=list(range(len(_k)))
def _r(i):
    while _p[i]!=i:_p[i]=_p[_p[i]];i=_p[i]
    return i
for t in EI:
    a=_r(_i[t[0]])
    for q in t[1:]:_p[_r(_i[q])]=a
_c=np.array([_r(_i[t[0]]) for t in EI]);_o=np.argsort(_c,kind='stable');PZS=[(EP[EI[g]].reshape(-1,3).min(0),EP[EI[g]].reshape(-1,3).max(0),g) for g in np.split(_o,np.flatnonzero(np.diff(_c[_o]))+1)]
def scan(caja,p,rz=0,s=1,rot=None):
    """copia lo escaneado que hay en esa caja del juego [x0,x1,y0,y1,z0,z1] y lo apoya en p"""
    a=np.array(caja).reshape(3,2);f=EI[np.concatenate([g for m,M,g in PZS if (m>=a[:,0]-.002).all() and (M<=a[:,1]+.002).all()])];ix,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3);v=EP[ix][:,[0,2,1]]*[10,-10,10];me=bpy.data.meshes.new('s');me.from_pydata(v.tolist(),[],f.tolist());u=me.uv_layers.new(name='UVMap');uv=EU[ix]
    for l in me.loops:u.data[l.index].uv=(uv[l.vertex_index][0],1-uv[l.vertex_index][1])
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0015);bm.to_mesh(me);bm.free()
    me.transform(Euler([R(q) for q in(rot or(0,0,rz))]).to_matrix().to_4x4()@Matrix.Scale(s,4));V=np.array([q.co for q in me.vertices]);c=(V.min(0)+V.max(0))/2;me.transform(Matrix.Translation((p[0]-c[0],p[1]-c[1],p[2]-V[:,2].min())));me.materials.append(EM);o=bpy.data.objects.new('s',me);sc.collection.objects.link(o)
    for q in me.polygons:q.use_smooth=True
    me.set_sharp_from_angle(angle=R(50))
    if PAR[0]:o.parent=PAR[0]
    print('scan',len(f),(V.max(0)-V.min(0)).round(2));return o
OLLA=[-1.80,-1.56,.95,1.14,4.92,5.2];JARRA=[-2.04,-1.89,1.473,1.656,7.39,7.63];AZUC=[-2.06,-1.94,1.83,1.89,7.25,7.34];TABLA=[-1.89,-1.65,.905,.937,5.59,5.93];MZ=([-1.819,-1.74,.99,1.059,7.314,7.395],[-1.76,-1.68,.94,1.009,7.321,7.4],[-1.839,-1.76,.94,1.009,7.275,7.355],[-1.834,-1.756,.94,1.009,7.369,7.451]);LIM=([-1.815,-1.746,.937,1.031,5.674,5.744],[-1.833,-1.767,.935,1.026,5.748,5.813])
# ---- etiquetas
def etiq(n,w,h,f):
    im=Image.new('RGB',(w,h));f(ImageDraw.Draw(im),im);im.save(f'{OUT}/{n}.png');M,t,b=nodes('et');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{OUT}/{n}.png');t.links.new(i.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;return M
from fontTools.ttLib import TTFont
_f=TTFont(RA+'/fredoka.woff2');_f.flavor=None;_f.save(OUT+'/fre.ttf');_f=TTFont(RA+'/caveat.woff2');_f.flavor=None;_f.save(OUT+'/cav.ttf');FU=lambda s,k='fre':ImageFont.truetype(f'{OUT}/{k}.ttf',s)
def leche(d,im):
    d.rectangle((0,0,1024,512),fill='#f7f5ee');d.rectangle((0,372,1024,512),fill='#2f6f9f');d.rectangle((0,356,1024,366),fill='#2f6f9f')
    for c in(256,768):
        d.text((c,150),'Nube',font=FU(150),fill='#22567e',anchor='mm');d.ellipse((c-70,250,c+10,320),fill='#cfe3f0');d.ellipse((c-30,232,c+60,320),fill='#cfe3f0');d.ellipse((c+20,258,c+90,320),fill='#cfe3f0');d.text((c,440),'1 L',font=FU(64),fill='#f7f5ee',anchor='mm')
def jugo(d,im):
    d.rectangle((0,0,1024,512),fill='#fbf3df')
    for c in(256,768):
        d.ellipse((c-150,60,c+150,360),fill='#f08a1c');d.ellipse((c-132,78,c+132,342),fill='#ffd08a')
        for i in range(10):a=i*.628;d.polygon([(c+20*math.cos(a+.3),210+20*math.sin(a+.3)),(c+122*math.cos(a+.07),210+122*math.sin(a+.07)),(c+122*math.cos(a+.55),210+122*math.sin(a+.55))],fill='#f59a2a')
        d.text((c,430),'Solara',font=FU(110),fill='#a8430d',anchor='mm')
def merme(d,im):
    d.rectangle((0,0,1024,512),fill='#f4ead2');d.rectangle((0,24,1024,34),fill='#8c2a2a');d.rectangle((0,478,1024,488),fill='#8c2a2a')
    for c in(256,768):d.text((c,235),'Abuela',font=FU(200,'cav'),fill='#5a1c1c',anchor='mm');d.text((c,390),'100 %',font=FU(80,'cav'),fill='#8c2a2a',anchor='mm')
ET=[etiq('le',1024,512,leche),etiq('ju',1024,512,jugo),etiq('me',1024,512,merme)]
def faja(p,r,z0,z1,M,giro=0,n=64):
    """etiqueta de papel alrededor de un frasco"""
    bm=bmesh.new();uv=bm.loops.layers.uv.new();V=[[bm.verts.new((math.cos(2*pi*i/n)*r,math.sin(2*pi*i/n)*r,z)) for z in(z0,z1)] for i in range(n)]
    for i in range(n):
        f=bm.faces.new((V[i][0],V[(i+1)%n][0],V[(i+1)%n][1],V[i][1]))
        for l,(a,b) in zip(f.loops,((i,0),(i+1,0),(i+1,1),(i,1))):l[uv].uv=(a/n+giro,b)
    o=bm_obj(bm,M);o.location=p;return o
def vid(c,**k):return mat(c,.10,coat=1,**k)
def frasco(p,r,h,c,cuello=.55,hc=.2,M=None,z=(.12,.55),tapa='#d8dbdd',giro=0,ht=.45):
    """botella de vidrio llena: cuerpo con hombros suaves, boca, tapa de rosca y etiqueta"""
    P=[(0,.04*r),(r*.72,0),(r*.93,.04*h),(r,.09*h)]+[(r,h*q) for q in(.25,.4,.55)]
    for i in range(9):u=i/8;P.append((r+(r*cuello-r)*(3*u*u-2*u**3),h*(.58+(1-hc-.58)*u)))
    P+=[(r*cuello,h*.95),(r*cuello*1.12,h*.955),(r*cuello*1.12,h*.985),(0,h*.985)];lathe(P,vid(c,sss=.25),p,n=56)
    t=mat(tapa,.35);zc=p[2]+h*.93;cyl((p[0],p[1],zc),(p[0],p[1],zc+ht),r*cuello*1.22,t,.05,48)
    for i in range(30):a=i/30*2*pi;box((p[0]+math.cos(a)*r*cuello*1.22,p[1]+math.sin(a)*r*cuello*1.22,zc+ht*.45),(.03,.03,ht*.7),t,0,(0,0,math.degrees(a)))
    if M:faja(p,r*1.006,h*z[0],h*z[1],M,giro)
def tarro(p,r,h,c,M,tapa,giro=0):
    lathe([(0,.03),(r*.8,0),(r*.97,.05),(r,.14),(r,h*.80),(r*.96,h*.87),(r*.84,h*.92),(r*.84,h*.96),(0,h*.96)],vid(c),p,n=56);cyl((p[0],p[1],p[2]+h*.9),(p[0],p[1],p[2]+h*1.09),r*.93,mat(tapa,.3),.05,56);faja(p,r*1.006,h*.18,h*.72,M,giro)
def huevo(p,g):
    M,t,b=nodes('h');co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=8;r=ramp(t,[(.35,g.choice(['#c98f68','#d6a27b','#c28760'])),(.62,'#e3b996')]);t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55
    lathe([(0,0)]+[(.215*math.sin(a)*(1+.10*math.cos(a)),.285*(1-math.cos(a))) for a in[pi*i/18 for i in range(1,18)]]+[(0,.57)],M,p,rot=(g.uniform(-6,6),g.uniform(-6,6),0),n=36)
# ---- el hueco
def hueco(z0,z1):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Vector((X0 if v.co.x<0 else X1+.02,Y0 if v.co.y<0 else Y1,z0 if v.co.z<0 else z1))
    e=[q for q in bm.edges if not all(v.co.x>X1 for v in q.verts)];bmesh.ops.bevel(bm,geom=e,offset=.32,segments=5,affect='EDGES',profile=.5)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(v.co.x>X1 for v in f.verts)],context='FACES');bmesh.ops.reverse_faces(bm,faces=bm.faces);return bm_obj(bm,BL)
hueco(*UP);hueco(*LO)
def rect(a,b,c,d,r=.3):return rr(b-a,d-c,r,5,(a+b)/2,(c+d)/2)
# marco de adelante (mira a +x): se dibuja en (y,z)
poly(rect(-82.93,-76.47,.6,18.13,.1),.05,BL,p=(X1-.005,0,0),rot=(90,0,90),bev=0,holes=[rect(Y0,Y1,*UP),rect(Y0,Y1,*LO)])
for q in(UP,LO):tube([(X1-.05,y,z) for y,z in rect(Y0,Y1,*q)],.075,BL,cyc=True,res=2)
# luz de adentro y salida de aire
box((-17.6,YC,17.74),(1.6,2.4,.16),LUZ,.06);poly(rr(2.1,2.9,.25),.12,GR,p=(-17.6,YC,17.80),rot=(0,0,0),bev=.03)
for i in range(7):box((X0+.05,YC-1.05+i*.35,16.6),(.08,.16,1.1),mat('#aeb5b9',.5),.03)
box((X0+.05,YC,16.6),(.05,2.9,1.5),BL,.06)
# estantes de vidrio satinado con perfil, y sus apoyos
VS=mat('#dcebea',.18,coat=1)
EST=(10.75,13.35,15.75)
for z in EST[:2]:
    box((-18.0,YC,z),(4.1,5.62,.09),VS,.02);box((-15.92,YC,z-.01),(.16,5.7,.24),GR,.05);box((-20.0,YC,z-.01),(.14,5.7,.2),GR,.04)
    for s in(-1,1):box((-18.2,YC+s*2.83,z-.15),(4.2,.14,.14),BL,.04)
# cajón de verduras: tapa de vidrio, cuerpo y tirador
box((-18.0,YC,10.62),(4.2,5.6,.06),VS,.02)
box((-18.05,YC,8.62),(4.1,5.74,.08),BL,.03);box((-20.05,YC,9.5),(.08,5.74,1.7),BL,.03);[box((-18.05,YC+s*2.84,9.5),(4.1,.07,1.7),BL,.03) for s in(-1,1)]
box((-15.98,YC,10.3),(.2,5.76,.26),BL,.07);box((-15.98,YC,8.68),(.12,5.76,.16),BL,.04);box((-15.86,YC,10.24),(.14,1.9,.2),GR,.06)
# ---- pocas cosas y bien hechas
scan(OLLA,(-18.0,-81.05,10.80),25)
scan(JARRA,(-17.6,-78.0,13.40),75,1.0);scan(AZUC,(-17.4,-80.0,13.40),30,1.25)
scan(TABLA,(-17.75,-78.15,10.80),90,.72)
A0=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=os.environ['AVO']);AV=[o for o in bpy.data.objects if o not in A0 and o.type=='MESH'][0];am=AV.data.copy();am.transform(AV.matrix_world);[bpy.data.objects.remove(o) for o in set(bpy.data.objects)-A0]
V=np.array([v.co for v in am.vertices]);am.transform(Matrix.Translation(-Vector(((V.min(0)+V.max(0))/2).tolist())));print('palta',(V.max(0)-V.min(0)))
def palta(p,e,k=1.0):
    me=am.copy();s=1.05*k/(V.max(0)-V.min(0)).max();me.transform(Euler([R(q) for q in e]).to_matrix().to_4x4()@Matrix.Scale(s,4));z=min(v.co.z for v in me.vertices);me.transform(Matrix.Translation((p[0],p[1],p[2]-z)));o=bpy.data.objects.new('pa',me);sc.collection.objects.link(o);return o
PZ=10.955
palta((-17.15,-78.2,PZ),(-90,0,75));palta((-18.15,-78.1,PZ),(-90,0,20),.96)
for i,(y,x,g_) in enumerate(((-77.6,-16.9,20),(-78.5,-16.75,140),(-77.9,-17.8,250),(-78.85,-17.65,80))):scan(MZ[i],(x,y,8.68),g_,1.05)
for i,(y,x,g_) in enumerate(((-81.0,-16.9,20),(-81.75,-17.3,120))):scan(LIM[i],(x,y,8.68),0,1.05,rot=(90,0,g_))
g=random.Random(4)
# ---- congelador: tres cajones
CJ=mat('#dfe8ec',.3,coat=.4)
for i,z in enumerate((1.05,3.25,5.45)):
    box((-18.0,YC,z+.95),(4.4,5.6,1.95),CJ,.12);box((-15.72,YC,z+1.0),(.18,5.7,2.05),BL,.08);box((-15.60,YC,z+1.55),(.10,2.3,.42),mat('#b9c2c7',.5),.05);box((-15.60,YC,z+1.72),(.26,2.4,.12),GR,.05)
fijo=[o for o in bpy.data.objects if o.type in('MESH','FONT','CURVE')]
# ---- puertas, armadas cerradas alrededor de su bisagra y abiertas para hornear
BI=(-15.03,-83.0);AB=-1.78
def panel(z0,z1):
    box((-15.29,YC,(z0+z1)/2),(.10,6.3,z1-z0),BL,.05)
    P=[(y,z) for y,z in rect(-82.72,-76.68,z0+.13,z1-.13,.25)];o=tube([(-15.36,y,z) for y,z in P],.07,mat('#b7bcbf',.7),cyc=True,res=2)
    poly(rect(-82.3,-77.1,z0+.5,z1-.5,.4),.10,BL,p=(-15.37,0,0),rot=(90,0,90),bev=.05)
panel(8.14,18.1);panel(.7,7.78)
def balda(z,h):
    box((-15.95,YC,z+.05),(1.12,5.5,.10),BL,.04);poly(rr(5.5,h,min(.22,h*.4),5),.08,mat('#e4eef0',.15,coat=1),p=(-16.50,YC,z+h/2),rot=(90,0,90),bev=.03);box((-16.52,YC,z+h),(.14,5.56,.13),GR,.05)
    for s in(-1,1):box((-15.95,YC+s*2.72,z+h/2),(1.12,.08,h),BL,.03)
balda(8.75,.75);balda(12.35,.55);balda(15.6,.36)
frasco((-15.96,-78.15,8.86),.43,2.75,'#f3f0e6',.62,.2,ET[0],(.14,.56),'#2f6f9f',.35)
frasco((-15.96,-79.45,8.86),.42,2.55,'#e8860f',.52,.2,ET[1],(.14,.56),'#e8e6df',.35)
frasco((-15.96,-81.5,8.86),.38,2.9,'#1c3a1e',.36,.27,None,(.2,.5),'#b89443')
tarro((-15.96,-78.0,12.46),.40,.98,'#5a0f14',ET[2],'#8c2a2a',.35);tarro((-15.96,-79.05,12.46),.36,.86,'#c98a1f',ET[2],'#d9d4c6',.35)
box((-15.95,YC,15.98),(.92,4.7,.10),mat('#dfe5e7',.4),.03)
for i in range(6):ring((-15.95,-77.75-i*.76,16.05),.23,.035,GR,rot=(0,0,0),n=28,m=8);huevo((-15.95,-77.75-i*.76,15.86),g) if i!=4 else None
puer=[o for o in bpy.data.objects if o.type in('MESH','FONT','CURVE') and o not in fijo]
MR=Matrix.Translation((*BI,0))@Matrix.Rotation(AB,4,'Z')@Matrix.Translation((-BI[0],-BI[1],0))
for o in puer:
    if not o.parent:bpy.context.view_layer.update();o.matrix_world=MR@o.matrix_world
bpy.context.view_layer.update()
# ---- cuerpo y entorno, solo para que la luz rebote y haga sombra
OC=[];_n=set(bpy.data.objects);AC=mat('#d6d8d8',.5)
for z0,z1 in((8,18.25),(.5,7.85)):box((-14.98,YC,(z0+z1)/2),(.30,6.6,z1-z0),AC,.03)
for o in set(bpy.data.objects)-_n:o.matrix_world=MR@Matrix.Translation(o.location)
_n2=set(bpy.data.objects);box((-10,-80,-.1),(40,40,.2),mat('#9c958a',.6),0);box((-21.2,-60,12),(.3,30,24),mat('#cfc7b4',.8),0);box((-10,-93,12),(30,.3,24),mat('#d8ccb4',.8),0)
# focos: el de adentro alumbra cada parte; afuera, la claridad de la cocina
def foco(p,q,s,w,c='#fff4e2'):area(p,q,s,w,c)
foco((-16.4,YC,17.5),(-18.6,YC,12),2.2,60);foco((-15.7,YC,13.0),(-18.6,YC,11.5),2.6,16);foco((-17.3,YC,10.5),(-17.4,YC,8.8),2.2,12);foco((-13.2,YC,6.5),(-18,YC,4),4,60)
foco((-9,-74,22),(-15.5,-83,12),9,430,'#fffaf2');foco((-9,-74,12),(-14,-86,8),6,120,'#fffaf2')
w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.97,.93,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.cycles.max_bounces=10;sc.cycles.sample_clamp_indirect=4;sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False
cd=bpy.data.cameras.new('c');cd.sensor_width=36;co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co
def mira(p,q,l):co.location=p;co.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();cd.lens=l
if MODO=='limpia':guarda(OUT,'n','nev-n',84);guarda(OUT,'d','nev-p',84);sys.exit()
if MODO=='ver':
    sc.render.resolution_x,sc.render.resolution_y=1000,760;sc.cycles.samples=40
    for i,(p,q,l) in enumerate((((-6.2,-76.2,15.5),(-17,-80.3,12.6),22),((-11,-78.8,14.5),(-18,-79.6,11.6),24),((-10,-78,14),(-13.9,-85,12.2),24))):mira(p,q,l);sc.render.filepath=f'{OUT}/ver{i}.png';bpy.ops.render.render(write_still=True)
    sys.exit()
mira((-6.2,-76.2,16),(-17,-80,12),20)
def junta(L,nm):
    dg=bpy.context.evaluated_depsgraph_get();N=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);me.transform(o.matrix_world)
        if me.uv_layers:me.uv_layers[0].name='UVMap'
        while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[-1])
        if not me.uv_layers:me.uv_layers.new(name='UVMap')
        q=bpy.data.objects.new(nm,me);sc.collection.objects.link(q);N.append(q);o.hide_render=True;o.hide_set(True)
    bpy.ops.object.select_all(action='DESELECT')
    for q in N:q.select_set(True)
    bpy.context.view_layer.objects.active=N[0];bpy.ops.object.join();o=bpy.context.object;o.name=nm;u=o.data.uv_layers.new(name='BK');o.data.uv_layers.active=u
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002,area_weight=0,correct_aspect=True,scale_to_bounds=False)
    # las cosas llevan más detalle que las paredes: sus islas crecen antes de acomodarlas
    bpy.ops.object.mode_set(mode='OBJECT');gd={i for i,s in enumerate(o.material_slots) if s.material and (s.material.name.split('.')[0] in('esc','et','h') or 'vocado' in s.material.name)};d=o.data.uv_layers['BK'].data
    for p in o.data.polygons:
        k=2.3 if p.material_index in gd else .8
        for l in p.loop_indices:d[l].uv=d[l].uv*k
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,margin=.0022,scale=True);bpy.ops.object.mode_set(mode='OBJECT');print(nm,'tris',sum(len(p.vertices)-2 for p in o.data.polygons));return o
n=junta(fijo,'n');d=junta(puer,'d')
for o,R_ in((n,2048),(d,2048)):
    im=bpy.data.images.new('b'+o.name,R_,R_,float_buffer=True)
    for m in {s.material for s in o.material_slots if s.material}:q=m.node_tree.nodes.new('ShaderNodeTexImage');q.image=im;m.node_tree.nodes.active=q
    for uv in o.data.uv_layers:uv.active_render=uv.name=='UVMap'
    o.data.uv_layers.active=o.data.uv_layers['BK'];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;b=sc.render.bake;b.margin=8;b.view_from='ACTIVE_CAMERA'
    bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','EMIT','GLOSSY','TRANSMISSION'});np.save(f'{OUT}/{o.name}.npy',np.array(im.pixels[:],np.float32).reshape(R_,R_,4)[::-1,:,:3])
d.data.transform(MR.inverted());d.data.transform(Matrix.Translation((-BI[0],-BI[1],0)))
for o in(n,d):
    o.data.transform(Matrix.Scale(.1,4));o.data.uv_layers.remove(o.data.uv_layers['UVMap']);o.data.materials.clear();o.data.materials.append(bpy.data.materials.new(o.name))
    for p in o.data.polygons:p.material_index=0
# la puerta del congelador se separa por altura
e=d.copy();e.data=d.data.copy();e.name='e';sc.collection.objects.link(e)
for o,s in((d,1),(e,-1)):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.calc_center_median().z-.797)*s<0],context='FACES');bm.to_mesh(o.data);bm.free()
bpy.ops.object.select_all(action='DESELECT')
for o in(n,d,e):o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/nev.glb',export_format='GLB',use_selection=True,export_yup=True,export_normals=False,export_materials='EXPORT',export_image_format='NONE');guarda(OUT,'n','nev-n',84);guarda(OUT,'d','nev-p',84);print('listo')
