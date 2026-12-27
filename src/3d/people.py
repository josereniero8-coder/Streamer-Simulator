# uso: python people.py carpeta trabajo...   (MH, W, SPP)   piezas de los personajes para el juego
from person import *
from kit import _m
from PIL import Image
OUT=sys.argv[1];W=int(os.environ.get('W','500'));SPP=int(os.environ.get('SPP','40'))
EB,MB,BB=(26,31,74,55),(27,47,73,84),(26,28,74,48)
u=lambda n,k:{X+n:k}
EY={'0':{},'1':lr('eye-*-closure',.5),'2':lr('eye-*-closure',1),'3':{**lr('eye-*-opened-up',.95)},'4':{**lr('eye-*-closure',.28),**lr('eye-*-slit',.35)},'5':{**lr('eye-*-closure',.3),**lr('eyebrows-*-inner-up',.5)}}
CP,DR=X+'mouth-corner-puller',X+'mouth-depression'
MO={'n':{},'s':{CP:.85},'t':{CP:0,DR:.75},'a':{**u('mouth-open',.22),CP:.25},'b':{**u('mouth-open',.45),CP:.25},'c':{**u('mouth-open',.68),CP:.2,**u('mouth-elevation',.25)},'h':{**u('mouth-open',.3),CP:.85,**u('mouth-part-later',.4),**u('mouth-elevation',.35)},'j':{**u('mouth-open',.62),CP:1,**u('mouth-part-later',.3),**u('mouth-elevation',.45)},'o':{**u('mouth-open',.75),CP:0,**u('mouth-pursing',.45)}}
def tag(o,t):o['t']=t;return o
def objs():return[o for o in bpy.context.scene.objects if o.type in('MESH','CURVE','CURVES','FONT')]
def hold(L):
    for o in L:o.is_holdout=True
def go(name,crop=None):
    s=bpy.context.scene
    if crop:
        x0,y0,x1,y1=crop;s.render.use_border=True;s.render.use_crop_to_border=False;s.render.border_min_x,s.render.border_max_x=x0/100,x1/100;s.render.border_min_y,s.render.border_max_y=1-(y1+10)/120,1-(y0+10)/120
    p=f'{OUT}/{name}.png';shoot(p);s.render.use_border=False;return p
def flat(v):
    k=('flat',v)
    if k in _m:return _m[k]
    M=bpy.data.materials.new('f');M.use_nodes=True;t=M.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(v,v,v,1);t.links.new(e.outputs[0],o.inputs[0]);_m[k]=M;return M
def tinted(name,own):
    """separa lo que cambia de color (material con 'tint') de lo fijo"""
    p=go(name);s=bpy.context.scene
    for o in own:
        for sl in o.material_slots:
            m=sl.material
            if m.get('dec'):continue
            sl.material=flat(1 if m.get('tint') else 0)
    for m in bpy.data.materials:
        if m.get('dec'):dec_mask(m)
    s.cycles.use_denoising=False;s.cycles.samples=12;s.view_settings.exposure=0;q=go(name+'_m');A=np.array(Image.open(p).convert('RGBA')).astype(float);M=np.array(Image.open(q).convert('RGBA')).astype(float)[...,0]/255
    T=A.copy();T[...,3]*=M;Image.fromarray(T.round().astype('uint8')).save(f'{OUT}/{name}_t.png');Y=A.copy();Y[...,3]*=np.clip((1-M)*8,0,1);Image.fromarray(Y.round().astype('uint8')).save(f'{OUT}/{name}_x.png');os.remove(p);os.remove(q)
# ---- telas
def cloth(c='#cfcfcf',tint=1,r=.85,sheen=.35,weave=130,b=.25,dec=None,rib=0):
    M,t,B=nodes('tela');I=B.inputs;I['Roughness'].default_value=r;I['Sheen Weight'].default_value=sheen;I['Base Color'].default_value=hx(c);L=t.links.new;co=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=weave;L(co.outputs['Object'],n.inputs['Vector']);n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=2.2;n2.inputs['Detail'].default_value=3;n2.inputs['Distortion'].default_value=1.2;L(co.outputs['Object'],n2.inputs['Vector'])
    a=t.nodes.new('ShaderNodeBump');a.inputs['Strength'].default_value=b;a.inputs['Distance'].default_value=.01;L(n.outputs[0],a.inputs['Height']);d=t.nodes.new('ShaderNodeBump');d.inputs['Strength'].default_value=.55;d.inputs['Distance'].default_value=.12;L(n2.outputs[0],d.inputs['Height']);L(a.outputs[0],d.inputs['Normal']);L(d.outputs[0],I['Normal'])
    if tint:M['tint']=1
    if dec:
        im=bpy.data.images.load(dec);x=t.nodes.new('ShaderNodeTexImage');x.image=im;x.extension=EXT;mp=t.nodes.new('ShaderNodeMapping');mp.vector_type='POINT';s=t.nodes.new('ShaderNodeSeparateXYZ');cb=t.nodes.new('ShaderNodeCombineXYZ');L(co.outputs['Object'],s.inputs[0]);L(s.outputs[0],cb.inputs[0]);L(s.outputs[2],cb.inputs[1]);L(cb.outputs[0],mp.inputs[0]);mp.inputs['Scale'].default_value=(1/4,1/4,1);mp.inputs['Location'].default_value=(.5,-(EZ-3.8)/4,0);L(mp.outputs[0],x.inputs[0])
        m=t.nodes.new('ShaderNodeMix');m.data_type='RGBA';m.inputs[6].default_value=hx(c);L(x.outputs[1],m.inputs[0]);L(x.outputs[0],m.inputs[7]);L(m.outputs[2],I['Base Color']);M['dec']=1;M['img']=x.name
    return M
def dec_mask(M):
    t=M.node_tree;x=t.nodes[M['img']];o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;t.links.new(x.outputs[1],i.inputs[1]);t.links.new(i.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
def decal(name,fn):
    """dibujo de 4x4 dm; (0,0) = 2 a la izquierda y a la altura de los ojos"""
    from PIL import ImageDraw,ImageFont
    im=Image.new('RGBA',(1600,1600),(0,0,0,0));d=ImageDraw.Draw(im);q=lambda x,z:((x+2)*400,(EZ+.2-z)*400);fn(d,q,lambda s:ImageFont.truetype(FONT,s));p=f'/tmp/dec_{name}_{os.getpid()}.png';im.save(p);return p
BAJO,CORTE,EXT=4.2,None,'CLIP' # el cuerpo entero (cuerpo.py) los cambia
class Cuerpo:
    def __init__(s,P):
        V=P['V0'];s.V=V;s.P=P;e=P['eye'];s.e=e+np.array([0,0,.2]);b=V[(abs(V[:,2]-(e[2]-1.1))<.05)&(abs(V[:,0])<.9)&(V[:,1]>e[1]+.35)&(np.arange(len(V))<13380)];s.cy=(b[:,1].min()+b[:,1].max())/2+.05;s.rx=abs(b[:,0]).max();s.ry=(b[:,1].max()-b[:,1].min())/2
    def ring(s,g=.06,zf=-1.72,zb=-1.18,n=72,v=0):
        """borde del cuello de la ropa; v>0 lo hace en V"""
        A=np.linspace(0,2*pi,n,endpoint=False);h=(1-np.cos(A))/2;z=zf+(zb-zf)*h**.75;f=np.clip(np.cos(A),0,1)
        if v:z=z-v*np.maximum(0,1-np.abs(np.where(A>pi,A-2*pi,A))/.75)
        return np.stack([(s.rx+g+.05)*np.sin(A),s.cy-(s.ry+g)*np.cos(A)-.12*f,s.e[2]+z],1)
    def fit(s,R_,off):
        """apoya la curva sobre el cuerpo"""
        from mathutils.bvhtree import BVHTree
        if not hasattr(s,'b'):s.b=BVHTree.FromPolygons([tuple(v) for v in s.V],[q for q in base()[1]['body'] if s.V[q][:,2].max()<s.e[2]-.9 and s.V[q][:,2].min()>s.e[2]-4])
        o=[]
        for p in R_:q,n,_,_=s.b.find_nearest(Vector(p));o.append(q+n*off)
        o=np.array(o)
        for _ in range(8):o=(np.roll(o,1,0)+np.roll(o,-1,0)+2*o)/4
        return o
    def tela(s,ma,off,ring,wr=.05,cut=None,sleeve=None,th=.03):
        V=s.V;e=s.e;F=[q for q in base()[1]['helper-tights'] if V[q][:,2].min()>e[2]-BAJO and not(CORTE and CORTE(q))];A=np.unwrap(np.arctan2(ring[:,0],-(ring[:,1]-s.cy)));Z=ring[:,2];kz=lambda a:np.interp(a%(2*pi),np.append(A,2*pi),np.append(Z,Z[0]))
        K=[]
        for q in F:
            c=V[q].mean(0);a=math.atan2(c[0],-(c[1]-s.cy))
            if c[2]>kz(a) and math.hypot(c[0],c[1]-s.cy)<1.1:continue
            if cut and cut(c):continue
            K.append(q)
        o=mk(V,K,ma,0,'tela');d=o.modifiers;w=d.new('w','WELD');w.merge_threshold=.001;x=d.new('o','DISPLACE');x.strength=off;x.mid_level=0;sm=d.new('sm','SMOOTH');sm.factor=.5;sm.iterations=6;u_=d.new('u','SUBSURF');u_.levels=u_.render_levels=3
        for sz,st in((.75,wr),(.28,wr*.35)):
            T=bpy.data.textures.new('t','CLOUDS');T.noise_scale=sz;T.noise_depth=1;q=d.new('q','DISPLACE');q.texture=T;q.strength=st;q.texture_coords='LOCAL'
        z=d.new('so','SOLIDIFY');z.thickness=th;z.offset=1;return o
def band(pts,r,ma,flat_=1,cyc=True):
    o=tube([tuple(p) for p in pts],r,ma,cyc=cyc,smooth=True,res=8);return o
def torso(k,P):
    B=Cuerpo(P);e=B.e;g=[];T=cloth();D=cloth('#8c8c8c');wh=cloth('#eef0f4',0,.8,.2);E_=lambda x,z:(x,e[2]+z);a=lambda *o:g.extend(o)
    mt=mat('#c9cdd4',.25,1)
    if k==0:
        R0=B.ring(.02,-1.8,-1.12);a(B.tela(T,.13,R0,.09,th=.05))
        # capucha: rollos de tela alrededor del cuello, más altos atrás
        for g_,zf,zb,r0,r1 in((.2,-1.86,-1.04,.13,.27),(.1,-1.74,-.9,.1,.2)):
            R1=B.ring(g_,zf,zb,48);c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=8;c.resolution_u=10;s=c.splines.new('BEZIER');s.bezier_points.add(47);s.use_cyclic_u=True;h=(1-np.cos(np.linspace(0,2*pi,48,endpoint=False)))/2
            for b_,p,q in zip(s.bezier_points,R1,h):b_.co=p;b_.handle_left_type=b_.handle_right_type='AUTO';b_.radius=r0+(r1-r0)*q
            o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);c.materials.append(T if g_>.15 else D);a(o)
        for sx in(-1,1):
            p=[np.array([sx*x,B.cy-2,e[2]+z]) for x,z in((.2,-1.82),(.235,-2.05),(.22,-2.3),(.25,-2.52-.05*sx))];q=[]
            for v in p:
                h=[o_.evaluated_get(bpy.context.evaluated_depsgraph_get()) for o_ in g[:1]][0].ray_cast(Vector(v),Vector((0,1,0)));q.append(tuple((h[1] if h[0] else Vector(v)+Vector((0,.5,0)))+Vector((0,-.035,0))))
            a(tube(q,.024,cloth('#f0f2f6',0,.7),smooth=True));a(cyl(q[-1],tuple(Vector(q[-1])+Vector((0,0,-.12))),.03,mt,.008))
    elif k==1:
        def f(d,q,F_):
            c=q(*E_(0,-2.42));d.ellipse((c[0]-120,c[1]-120,c[0]+120,c[1]+120),fill=(245,247,250,255));d.polygon([(c[0]-38,c[1]-62),(c[0]+72,c[1]),(c[0]-38,c[1]+62)],fill=(30,34,46,255))
        R0=B.ring(.04,-1.72,-1.2);a(B.tela(cloth(dec=decal('t1',f)),.05,R0,.05));a(band(B.fit(R0,.055),.045,D))
    elif k==2:
        def f(d,q,F_):
            for sx in(-1,1):d.polygon([q(*E_(sx*x,z)) for x,z in((1.12,-1.2),(1.06,-2),(1.13,-4),(2,-4),(2,-1.2))],fill=(238,240,244,255))
            d.polygon([q(*E_(x,z)) for x,z in((-.42,-1.4),(-.16,-2.5),(-.1,-4),(.1,-4),(.16,-2.5),(.42,-1.4))],fill=(232,234,238,255));c=q(*E_(.62,-2.25));d.text(c,'S',font=F_(190),fill=(255,205,60,255),anchor='mm')
        R0=B.ring(.04,-1.72,-1.16);a(B.tela(cloth(dec=decal('t2',f)),.12,R0,.08));a(band(B.fit(B.ring(.02,-1.7,-1.24),.06),.04,wh))
        L=B.ring(.13,-1.8,-1.06,60);L=np.concatenate([L[4:-3]]);a(band(L,.085,D,cyc=False));a(band(L+np.array([0,-.03,.05]),.05,wh,cyc=False))
        for sx in(-1,1):
            p=[]
            for x,z in((.36,-1.82),(.24,-2.1),(.17,-2.5),(.13,-3)):
                h=g[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).ray_cast(Vector((sx*x,B.cy-2.5,e[2]+z)),Vector((0,1,0)));p.append(tuple(h[1]+Vector((0,-.02,0))) if h[0] else (sx*x,B.cy-.9,e[2]+z))
            a(tube(p,.045,D,smooth=True))
            for z_ in(1,2):a(ball(tuple(Vector(p[z_])+Vector((sx*.09,-.03,-.1))),.035,mt,s=(1,.5,1)))
    elif k==3:
        def f(d,q,F_):
            for i in range(-9,10):
                x=q(i*.24,0)[0];d.rectangle((x-26,0,x+26,1600),fill=(20,22,34,105) if i%2 else (0,0,0,0));d.line((x,0,x,1600),fill=(255,255,255,120),width=5)
            im=Image.new('RGBA',d._image.size,(0,0,0,0));from_=__import__('PIL.ImageDraw',fromlist=['x']);d2=from_.Draw(im)
            for j in range(20):
                y=j*96;d2.rectangle((0,y-26,1600,y+26),fill=(20,22,34,105) if j%2 else (0,0,0,0));d2.line((0,y,1600,y),fill=(255,255,255,120),width=5)
            d._image.alpha_composite(im);d.rectangle((q(-.012,0)[0],0,q(.012,0)[0],1600),fill=(14,16,26,170))
        dc=decal('t3',f);M=cloth(dec=dc);R0=B.ring(.05,-1.72,-1.16);a(B.tela(M,.08,R0,.07))
        for z_ in(-2.02,-2.45):
            h=g[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).ray_cast(Vector((.0,B.cy-2.5,e[2]+z_)),Vector((0,1,0)))
            if h[0]:a(cyl(tuple(h[1]+Vector((0,-.012,0))),tuple(h[1]+Vector((0,.01,0))),.035,mat('#f4f4f0',.3,coat=.5),.006,n=24))
        a(*cuello(B,e,T))
    elif k==4:
        def f(d,q,F_):
            for sx in(-1,1):
                d.polygon([q(*E_(sx*x,z)) for x,z in((.86,-1.1),(1.1,-2),(1.12,-4),(2,-4),(2,-1.1))],fill=(18,20,30,190));d.line([q(*E_(sx*x,z)) for x,z in((.86,-1.1),(1.1,-2),(1.12,-4))],fill=(255,255,255,255),width=18)
            d.text(q(*E_(0,-2.62)),'07',font=F_(330),fill=(250,250,252,255),anchor='mm',stroke_width=12,stroke_fill=(20,22,34,255));d.text(q(*E_(.42,-2.12)),'VÓRTICE',font=F_(44),fill=(250,250,252,255),anchor='mm')
        R0=B.ring(.04,-1.66,-1.2,v=.28);a(B.tela(cloth(dec=decal('t4',f),r=.5,sheen=.1,weave=60),.06,R0,.05));a(band(B.fit(R0,.065),.045,wh))
    elif k==5:
        def f(d,q,F_):d.polygon([q(*E_(x,z)) for x,z in((-.5,-1.2),(-.4,-1.75),(-.06,-3.1),(.06,-3.1),(.4,-1.75),(.5,-1.2))],fill=(244,246,250,255))
        R0=B.ring(.04,-1.7,-1.16);a(B.tela(cloth(dec=decal('t5',f),r=.75,sheen=.15,weave=90),.1,R0,.04));dg=lambda:g[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
        def on(x,z,o=.02):
            h=dg().ray_cast(Vector((x,B.cy-2.5,e[2]+z)),Vector((0,1,0)));return Vector((x,(h[1].y if h[0] else B.cy-.8)-o,e[2]+z))
        for sx in(-1,1):
            P_=[(.44,-1.52),(.78,-1.86),(.66,-1.98),(.74,-2.04),(.07,-3.12),(.05,-3.05),(.36,-1.8)];bm=bmesh.new();v=[bm.verts.new(on(sx*x,z,.045)) for x,z in P_];bm.faces.new(v);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3)
            for q in bm.verts:q.co=on(q.co.x,q.co.z-e[2],.05)
            o=bm_obj(bm,cloth('#b4b4b4',weave=90,sheen=.1));z=o.modifiers.new('s','SOLIDIFY');z.thickness=.04;z.offset=0;a(o)
        a(*cuello(B,e,wh,.9));red=cloth('#b0202e',0,.4,.1,200)
        bm=bmesh.new();w=[(-.1,-1.62),(.1,-1.62),(.075,-1.82),(-.075,-1.82)];v=[bm.verts.new(on(x,z,.1)) for x,z in w];bm.faces.new(v);o=bm_obj(bm,red);o.modifiers.new('s','SOLIDIFY').thickness=.09;o.modifiers.new('b','BEVEL').width=.03;a(o)
        bm=bmesh.new();w=[(-.07,-1.8),(.07,-1.8),(.17,-2.9),(0,-3.1),(-.17,-2.9)];v=[bm.verts.new(on(x,z,.06)) for x,z in w];bm.faces.new(v);o=bm_obj(bm,red);o.modifiers.new('s','SOLIDIFY').thickness=.04;a(o)
    return g
def cuello(B,e,ma,k=1):
    """cuello de camisa: banda que sube y cae en dos puntas"""
    out=[]
    for sx in(-1,1):
        bm=bmesh.new();n=22;rows=[]
        for i in range(n+1):
            t=i/n;a=pi*(1-t)+.12*t;h=(1-math.cos(a))/2;x=sx*(B.rx+.09)*math.sin(a)+sx*.035;y=B.cy-(B.ry+.09)*math.cos(a)-.14*max(0,math.cos(a));z=e[2]-1.66+.52*h**.8;tip=max(0,(t-.72)/.28);o=np.array([x,y+B.ry*0,0]);d=np.array([math.sin(a)*sx,-math.cos(a),0]);dr=.24+.3*tip*k
            rows.append([bm.verts.new((x,y,z-.05)),bm.verts.new((x+d[0]*.02,y+d[1]*.02,z+.06)),bm.verts.new((x+d[0]*(.09),y+d[1]*(.09),z+.03)),bm.verts.new((x+d[0]*.13+sx*.16*tip,y+d[1]*.13-.02*tip,z-dr*.55)),bm.verts.new((x+d[0]*.16+sx*.3*tip,y+d[1]*.16-.05*tip,z-dr))])
        for a_,b_ in zip(rows,rows[1:]):
            for j in range(4):bm.faces.new((a_[j],b_[j],b_[j+1],a_[j+1]))
        o=bm_obj(bm,ma);z=o.modifiers.new('s','SOLIDIFY');z.thickness=.03;s=o.modifiers.new('u','SUBSURF');s.levels=s.render_levels=2;out.append(o)
    return out
def neck(k,P):
    B=Cuerpo(P);e=B.e
    if k==1:
        R_=B.ring(.03,-2.08,-1.2,90);R_=B.fit(R_,.16);R_[:,1]-=np.linspace(0,0,90);g=[];au=mat('#e2a92e',.2,1)
        L=np.array(R_)
        for i in range(0,90):
            a_,b_=Vector(L[i]),Vector(L[(i+1)%90]);o=ring((0,0,0),.052,.016,au,n=20,m=8,s=(1.25,.8,1));o.location=(a_+b_)/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=(b_-a_).to_track_quat('X','Y')@Euler((pi/2*(i%2),0,0)).to_quaternion();g.append(o)
        c=Vector(L[0])+Vector((0,-.03,-.16));o=cyl(tuple(c+Vector((0,-.03,0))),tuple(c+Vector((0,.03,0))),.14,au,.02);t=poly([(-.045,-.07),(.075,0),(-.045,.07)],.03,mat('#7a4f08',.4,.8),tuple(c+Vector((0,-.04,0))));return g+[o,t]
    c='#2f62c8' if k==2 else '#c8202e';M=cloth(c,0,.95 if k==2 else .7,.4,45 if k==2 else 140,.6 if k==2 else .2);g=[]
    if k==2:
        for g_,zf,zb,r in((.17,-1.5,-1.0,.17),(.21,-1.72,-1.2,.19)):g.append(band(B.ring(g_,zf,zb,40)+np.random.default_rng(3).normal(0,.012,(40,3)),r,M))
        g+=[tube([(.3,B.cy-1.05,e[2]-1.7),(.42,B.cy-1.22,e[2]-2.1),(.4,B.cy-1.3,e[2]-2.6),(.45,B.cy-1.35,e[2]-3.2)],.17,M,smooth=True)]
        g[-1].scale=(1,1,1);wh=cloth('#e8ecf4',0,.95,.4,45,.6);[g.append(tube([(.4-.18,B.cy-1.38,e[2]-z),(.41,B.cy-1.485,e[2]-z),(.4+.19,B.cy-1.4,e[2]-z)],.035,wh,smooth=True)) for z in(2.2,2.36)]
    else:
        g.append(band(B.ring(.1,-1.6,-1.12,40),.095,M));L=[(-.5,-1.42),(.5,-1.42),(.36,-1.8),(.12,-2.12),(0,-2.25),(-.12,-2.12),(-.36,-1.8)];bm=bmesh.new();v=[bm.verts.new((x,0,z)) for x,z in L];bm.faces.new(v);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=4)
        for q in bm.verts:q.co.y=B.cy-B.ry-.3-.1*(1-(q.co.x/.5)**2)+.12*math.sin(q.co.z*9+q.co.x*4)*.18+(-.12*min(1,(-1.42-q.co.z)));q.co.z+=e[2]
        o=bm_obj(bm,M);o.modifiers.new('s','SOLIDIFY').thickness=.03;g.append(o)
        for x,z in((-.2,-1.62),(.0,-1.72),(.2,-1.62),(-.1,-1.86),(.1,-1.86),(0,-2.02)):
            h=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).ray_cast(Vector((x,-9,e[2]+z)),Vector((0,1,0)))
            if h[0]:g.append(ball(tuple(h[1]),.035,mat('#f4f4f4',.7),s=(1,.25,1)))
    return g
def glasses(k,P):
    e=P['eye'];y=e[1]-.33;g=[];x0=P['l'][0]+.012;z0=e[2]-.045;al=lambda c,r,m=0:mat(c,r,m,coat=.6)
    fr={1:mat('#d9a33a',.18,1),2:al('#14151a',.25),3:al('#0c0d12',.2),4:al('#20232c',.3,.4)}[k]
    if k<4:
        for sx in(-1,1):
            c=(sx*x0,y,z0)
            if k==1:P_=circ(.225,48);w=.014
            elif k==2:P_=rr(.47,.33,.1);w=.034
            else:P_=[(math.copysign(abs(math.cos(t))**.75,math.cos(t))*.27,math.copysign(abs(math.sin(t))**.8,math.sin(t))*.2-.05*(math.sin(t)<0)*abs(math.sin(t))+.03*sx*math.cos(t)) for t in np.linspace(0,2*pi,48,endpoint=False)];w=.024
            o=tube([(px,0,pz) for px,pz in P_],w,fr,cyc=True);o.location=c;o.rotation_euler=(R(-6),0,R(sx*7));g.append(o)
            l=poly(P_,.012,glass('#ffffff',0,.05) if k<3 else mat('#0b0d14',.04,.2,coat=1,alpha=.94),c,rot=(84,0,sx*7),bev=.003);g.append(l)
            xt=x0+(.225 if k==1 else .235);g.append(tube([(sx*xt,y+.02,z0+.06),(sx*(xt+.12),y+.12,z0+.07),(sx*.86,y+.75,z0+.05),(sx*.88,y+1.2,z0+.02)],.02 if k>1 else .012,fr,smooth=True))
        b=x0-(.215 if k==1 else .235);g.append(tube([(-b,y-.01,z0+.05),(0,y-.05,z0+.1),(b,y-.01,z0+.05)],.014 if k==1 else .026,fr,smooth=True))
    else:
        bm=bmesh.new();n=40;V=[]
        for i in range(n+1):
            t=i/n*2-1;a=t*1.05;x=math.sin(a)*.95/math.sin(1.05)*.82;yy=y-.12+(1-math.cos(a))*1.05;V.append([bm.verts.new((x,yy+.02,z0+.19-.03*t*t)),bm.verts.new((x,yy,z0)),bm.verts.new((x,yy+.03,z0-.17+.05*abs(t)-(.0 if abs(t)>.14 else -.07)))])
        for a_,b_ in zip(V,V[1:]):
            for j in(0,1):bm.faces.new((a_[j],b_[j],b_[j+1],a_[j+1]))
        top=[tuple(v[0].co) for v in V];bot=[tuple(v[2].co) for v in V];g.append(bm_obj(bm,mat('#1fc6e0',.06,.5,e=1.1,coat=1,alpha=.72)));g.append(tube(top,.03,fr));g.append(tube([(x,yy-.03,z-.035) for x,yy,z in top],.012,mat('#ff4f9e',.3,e=9)));g.append(tube(bot,.012,fr))
        for sx in(-1,1):g.append(tube([(sx*.82,top[0][1],z0+.08),(sx*.9,y+1.2,z0+.05)],.05,fr))
    return g
def headset(k,P):
    e=P['eye'];sk=Skull(P);cy=sk.c[1]-.05;zt=e[2]+1.17;g=[];c0,c1,ac={1:('#23262e','#d8303c','#d8303c'),2:('#f3b6cf','#f7f0f4','#ff6fb0'),3:('#c9ccd2','#16181d','#caa14a')}[k];M,N_,A=mat(c0,.4,coat=.3),mat(c1,.45,coat=.2),mat(ac,.3,.4 if k==3 else 0,e=0 if k==3 else 3);pad=mat('#16171b' if k!=2 else '#fbe4ee',.75,bump=.2);xe=.98;ze=e[2]-.1
    arc=lambda r,dz=0:[(math.sin(t)*r,cy,ze+dz+(zt+.1-ze)*max(0,math.cos(t))**.62*(1 if abs(t)<pi/2 else 0)) for t in np.linspace(-pi/2,pi/2,41)]
    for d in(-.09,0,.09):g.append(tube([(x,y+d,z) for x,y,z in arc(xe+.05)],.055,M))
    for d in(-.08,0,.08):g.append(tube([(x*.95,y+d,z-.09) for x,y,z in arc(xe+.05)][9:-9],.06,pad))
    for sx in(-1,1):
        def cup(r,w,x,ma,b=.05):
            o=poly([(u_*.8,v_*1.02) for u_,v_ in circ(r,48)],w,ma,(sx*x,cy-.05,ze-.05),rot=(90,0,90+sx*14),bev=b,seg=5);g.append(o);return o
        cup(.38,.2,xe-.02,pad,.09);cup(.39,.16,xe+.14,M,.06);cup(.27,.06,xe+.235,N_,.03);g.append(ring((sx*(xe+.25),cy-.05,ze-.05),.29,.016,A,rot=(90,0,90+sx*14),s=(.8,1.02,1)))
        if k==2:g.append(poly([(-.2,0),(.02,.36),(.2,-.06)] if sx>0 else [(-.2,-.06),(-.02,.36),(.2,0)],.12,M,(sx*.5,cy,zt+.05),bev=.04));g.append(poly([(-.1,.05),(.01,.24),(.1,.02)] if sx>0 else [(-.1,.02),(-.01,.24),(.1,.05)],.04,A,(sx*.5,cy-.07,zt+.05),bev=.01))
    if k<3:
        m=P['mouth'];g.append(tube([(-xe-.1,cy-.2,ze-.25),(-xe+.02,cy-.75,ze-.6),(-.62,m[1]-.02,m[2]-.12),(-.42,m[1]-.14,m[2]-.14)],.02,mat('#1b1d23',.5),smooth=True));g.append(ball((-.4,m[1]-.15,m[2]-.14),.07,mat('#101114',.95,bump=.4),s=(1.3,.9,.9)))
    return g
def cap(P):
    e=P['eye'];sk=Skull(P);T=cloth('#d2d2d2',weave=150,sheen=.2);D=cloth('#9a9a9a',weave=150);g=[];c=sk.c;zb=e[2]+.44;rx,ry,h=.98,1.17,.82;bm=bmesh.new();n,m=72,16;V=[]
    f=lambda a,t:(math.sin(a)*rx*math.cos(t)**.62,c[1]-math.cos(a)*ry*math.cos(t)**.62,zb+.02-.12*math.cos(a)*0+h*math.sin(t)**.92*(1+.06*math.cos(a)))
    for j in range(m):V.append([bm.verts.new(f(i/n*2*pi,j/m*pi/2)) for i in range(n)])
    top=bm.verts.new(f(0,pi/2))
    for a_,b_ in zip(V,V[1:]):
        for i in range(n):bm.faces.new((a_[i],a_[(i+1)%n],b_[(i+1)%n],b_[i]))
    for i in range(n):bm.faces.new((V[-1][i],V[-1][(i+1)%n],top))
    o=bm_obj(bm,T);z=o.modifiers.new('s','SOLIDIFY');z.thickness=.04;x=o.modifiers.new('d','DISPLACE');t=bpy.data.textures.new('t','CLOUDS');t.noise_scale=.5;x.texture=t;x.strength=.04;u_=o.modifiers.new('u','SUBSURF');u_.levels=u_.render_levels=1;g.append(o)
    for i in range(6):g.append(tube([tuple(Vector(f(i/6*2*pi+pi/6,t))*1+Vector((math.sin(i/6*2*pi+pi/6)*.012,-math.cos(i/6*2*pi+pi/6)*.012,.01))) for t in np.linspace(0,pi/2-.05,16)],.014,D))
    g.append(ball((0,c[1],zb+h+.03),.06,D,s=(1,1,.5)))
    bm=bmesh.new();V=[]
    for i in range(33):
        a=(i/32*2-1)*1.12;x,y,z=f(a,0);L=.92*math.cos(a/1.12*pi/2)**.55;V.append([bm.verts.new((x*(1+.04*q),y-L*q,z+.03-.12*q-.26*q*q-.17*(x/rx)**2*(.4+q*.6)+.05*q)) for q in np.linspace(0,1,8)])
    for a_,b_ in zip(V,V[1:]):
        for j in range(7):bm.faces.new((a_[j],b_[j],b_[j+1],a_[j+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=bm_obj(bm,T);z=o.modifiers.new('s','SOLIDIFY');z.thickness=.05;z.offset=0;u_=o.modifiers.new('u','SUBSURF');u_.levels=u_.render_levels=1;g.append(o)
    p=Vector(f(0,.42));p.y-=.05;g.append(cyl(tuple(p),tuple(p+Vector((0,-.03,.012))),.2,mat('#f2f4f8',.6),.012));g.append(poly([(-.055,-.09),(.1,0),(-.055,.09)],.02,mat('#23262f',.5),tuple(p+Vector((0,-.045,.016))),rot=(72,0,0),bev=.004));return g
def beard(k,P,ma):
    sk=Skull(P);V=P['V0'];m=P['mouth'];n_=P['nose'];e=P['eye'];hw=.27
    def ok(p):
        x,z=np.abs(p[:,0]),p[:,2]-m[2];fr=p[:,1]<sk.c[1]-.1;mus=(z>.075)&(z<.2-x*.12)&(x<hw+.06)&(p[:,1]<m[1]+.35)
        if k==2:return mus
        jaw=(z<np.interp(x,[0,.3,.5,.68,.85],[-.17,-.1,.12,.4,.62]))&(z>np.interp(x,[0,.4,.8],[-.66,-.62,-.35]))&(~((x<hw)&(z>-.17)));side=(x>hw+.02)&(x<hw+.12)&(z>-.2)&(z<.12);return(jaw|side|mus)&fr
    p,n=sk.roots(9000 if k==1 else 1500,ok);rg=np.random.default_rng(2);d=n*.55+np.array([0,-.05,-.75]);d[:,0]+=np.sign(p[:,0])*(.7 if k==2 else .15)*(p[:,2]>m[2]);d/=np.linalg.norm(d,axis=1)[:,None];L=(.075 if k==1 else .11)*(.7+.6*rg.random(len(p)))[:,None];d+=rg.normal(0,.12,d.shape);strands(np.stack([p,p+d*L*.5,p+d*L+np.array([0,.0,-.01])],1),ma,.0045,.0015)
def job(j):
    global EZ
    reset();_m.clear();a=j.split('.');k=a[0];ex=dict(BASE_)
    if k in'EM' and len(k)==1:ex.update((EY if k=='E' else MO)[a[2]])
    f=int(a[1]) if k in('B','E','M','O','R','V') else 0
    if k=='O':ex.update(EY[a[2]])
    P=head(f,ex,lash=k!='O');EZ=P['eye'][2];lights(P);view(P,W,SPP);own=objs()
    if k=='B':go(f'h{f}')
    elif k=='E':go(f'e{f}{a[2]}',EB)
    elif k=='M':go(f'm{f}{a[2]}',MB)
    elif k=='O': # solo la parte visible del ojo
        eye=[P['ol'],P['or']];hold([o for o in own if o not in eye]);go(f'o{f}{a[2]}',EB)
    elif k=='R':hold(own);strands(brows(P,f=f),hairmat(),.0045,.0015);go(f'b{f}',BB)
    elif k=='V':hold(own);beard(int(a[2]),P,hairmat());go(f'v{f}{a[2]}')
    elif k in'HS' :
        st=int(a[1]);hs=hair(P,st,hairmat());c=cap(P) if st==3 else []
        if k=='H':
            hold(own+c)
            go(f'p{st}')
        else:
            for o in hs+c:o.visible_camera=False
            for o in own:
                if o is not P['skin']:o.hide_render=True
            bpy.context.scene.cycles.samples=24;q=go(f'_s{st}');[setattr(o,'hide_render',True) for o in hs+c];w=go(f'_z{st}');A,B_=[np.array(Image.open(x).convert('RGBA')).astype(float) for x in(q,w)];r_=np.clip((A[...,:3].mean(2)+4)/(B_[...,:3].mean(2)+4),0,1);O=np.zeros(A.shape,'uint8');O[...,0]=40;O[...,1]=14;O[...,2]=10;O[...,3]=((1-r_)*A[...,3]*.9).round();Image.fromarray(O).resize((W//2,round(W*.6))).save(f'{OUT}/s{st}.png');os.remove(q);os.remove(w)
    elif k=='K': # silla detrás de la persona
        import m2
        n=int(a[1]);[setattr(o,'hide_render',True) for o in own]
        with at((0,P['V0'][:,1].max()+1.6,EZ+[-.95,-1.0,.35,-.15][n]-[8.5,8.3,11.7,10.5][n]*.66),(0,0,0),.66):m2.chair(n)
        go(f'k{n}')
    else:
        n=int(a[1]) if len(a)>1 else 0
        if k in'TN':
            for v in P['skin'].data.vertices:
                if v.co.z<EZ-1.1:v.co.x*=.97
        g={'T':lambda:torso(n,P),'N':lambda:neck(n,P),'G':lambda:glasses(n,P),'A':lambda:headset(n,P),'C':lambda:cap(P)}[k]();hold(own)
        tinted(f't{n}',g) if k=='T' else tinted('c3',g) if k=='C' else go({'N':'n','G':'g','A':'a'}[k]+str(n))
if __name__=='__main__':
    for j in sys.argv[2:]:
        try:job(j)
        except Exception as x:
            import traceback;print('FALLO',j,traceback.format_exc()[-260:])
