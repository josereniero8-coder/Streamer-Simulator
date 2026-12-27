# uso: MH=.../makehuman/data python cuerpo.py salida [trabajo...]   -> cu*.glb: la persona de cuerpo entero que se ve en el espejo (y su sombra)
# trabajos: piel  t0..t5 ropa  p0..p7 pelo  c gorra  g1..g4 lentes  n1..n3 cuello  v1 v2 barba.  Malla base: MakeHuman (CC0)
# Medidas en dm con los pies en z=0 y mirando a -y. Lo que se tiñe en el juego va en gris claro; en la ropa el alfa dice cuánto se tiñe (255 = todo).
import sys;ARG=sys.argv[1:];sys.argv=['x',ARG[0]]
import glb;from glb import *
import kit as K_;_L=(K_.cyl,K_.box,K_.lathe,K_.ring)
import person as PE,people as PP
from person import *
from person import _body,BASE_
from PIL import Image
OUT=ARG[0];os.makedirs(OUT,exist_ok=True);N0=_body(0);FB=base()[1];CINT=.95;pi=math.pi
OJ=eyec(N0)[0]
def cuerpo(f,ex=()):
    """como person.body pero con los brazos bajados solos (las piernas se quedan) y la proporción completa"""
    ex=tuple(dict(ex).items());V=_body(0,ex).copy();N=N0;e,d=eyec(N)
    if f:
        V1,N1=_body(1,ex),_body(1);e1,d1=eyec(N1);k=d/d1;V1=(V1-e1)*k+e;z=N[:,2]-e[2];front=1-smooth(N[:,1]-e[1],.45,.95);low=1-smooth(z,-.75,-.35);m=np.maximum(front*(1-smooth(z,.35,.8)),low)*smooth(z,-1.75,-1.35);V=V+(V1-V)*m[:,None]
    for sg,q in((1,'l'),(-1,'r')):
        a,b=jnt(N,f'joint-{q}-shoulder'),jnt(N,f'joint-{q}-elbow');t=math.atan2(abs(b[0]-a[0]),a[2]-b[2])-R(9);w=smooth(sg*N[:,0],sg*a[0]-.45,sg*a[0]+.25)*(N[:,2]<e[2]-1.2)*brazo(N);x,zz=V[:,0]-a[0],V[:,2]-a[2];c,sn=np.cos(t*w),np.sin(t*w)*sg
        V[:,0],V[:,2]=a[0]+x*c+zz*sn,a[2]-x*sn+zz*c
    z=V[:,2]-e[2];w=(1-smooth(z,-1.75,-1.25));V[:,0]*=1-.13*w;V[:,2]+=.24*(1-smooth(z,-1.75,-1.02));return V
def brazo(N):return((N[:,2]>1.6)|((abs(N[:,0])>2.7)&(N[:,2]>-2))).astype(float)
PE.body=cuerpo;PP.body=cuerpo
ARM=lambda q:abs(N0[q][:,0]).min()>1.62 and (N0[q][:,2].min()>1.5 or abs(N0[q][:,0]).min()>2.7 and N0[q][:,2].min()>-2)
LARGO=jnt(N0,'joint-l-elbow')[0];HOMB=jnt(N0,'joint-l-shoulder')[0];MANO=jnt(N0,'joint-l-hand')[0]
CORTA=lambda q:abs(N0[q][:,0]).max()>HOMB+(LARGO-HOMB)*.72
def junta(L,nm,meta,Rz,sua=1):
    o=unir(L,nm);[bpy.data.objects.remove(q) for q in L]
    if meta:reducir(o,meta)
    return o
def baja(o):o.data.transform(Matrix.Translation((0,-OJ[1],-PISO)),shape_keys=True);return o
PISO=float(cuerpo(0)[:13378,2].min())-.12
def textura(o,Rz,nm,fondo=.35,fuera=()):
    """color x sombra en un webp aparte (con el tinte en el alfa si la ropa lo usa)"""
    for x in fuera:x.hide_render=True
    desplegar(o);TI=[(s.material.get('tint'),s.material.get('dec'),s.material.get('img')) for s in o.material_slots];A,Ro,Me,E,O=hornear(o,Rz,24,1.4);O=desenfoque(O,1);C=srgb((A if E is None else A+E)*(fondo+(1-fondo)*O));T=None
    if any(t for t,_,_ in TI):
        im=bpy.data.images.new('T',Rz,Rz,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color'
        for s,(t,d,i) in zip(o.material_slots,TI):
            n=s.material.node_tree;out=next(x for x in n.nodes if x.type=='OUTPUT_MATERIAL');e=n.nodes.new('ShaderNodeEmission');h=n.nodes.new('ShaderNodeTexImage');h.image=im;n.nodes.active=h;e.inputs[0].default_value=(1,1,1,1) if t else (0,0,0,1);n.links.new(e.outputs[0],out.inputs[0])
            if d:m=n.nodes.new('ShaderNodeMath');m.operation='SUBTRACT';m.inputs[0].default_value=1;n.links.new(n.nodes[i].outputs[1],m.inputs[1]);n.links.new(m.outputs[0],e.inputs[0])
        bpy.context.scene.cycles.samples=1;bpy.ops.object.bake(type='EMIT',margin=6,use_clear=True);T=pix(im)[...,0]
    a=np.ones((Rz,Rz,4));a[...,:3]=C;a[...,3]=1 if T is None else (128+127*np.clip(T,0,1))/255;Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8')[::-1],'RGBA' ).convert('RGB' if T is None else 'RGBA').save(f'{OUT}/{nm}.webp',quality=86,method=6,exact=True);M,t,b=nodes(o.name);o.data.materials.clear();o.data.materials.append(M)
    for p in o.data.polygons:p.material_index=0
def cintas(P_,w,rng=5,cab=None,osc=.55):
    """hebras -> cintas planas con la normal hacia afuera de la cabeza y el tono en el color"""
    P_=np.asarray(P_,float);n,m,_=P_.shape;c=np.array(cab if cab is not None else [0,OJ[1]+.92,OJ[2]+.1]);T=np.gradient(P_,axis=1);T/=np.maximum(1e-9,np.linalg.norm(T,axis=2))[...,None];U=P_-c;U/=np.linalg.norm(U,axis=2)[...,None];S=np.cross(T,U);S/=np.maximum(1e-6,np.linalg.norm(S,axis=2))[...,None];rg=np.random.default_rng(rng);tw=rg.normal(0,.35,(n,1,1));S=S*np.cos(tw)+U*np.sin(tw);t=np.linspace(0,1,m);an=w*np.where(t<.6,1,1-(t-.6)/.4*.85)[None,:,None]*rg.uniform(.7,1.25,(n,1,1));A,B=P_-S*an/2,P_+S*an/2;V=np.stack([A,B],2).reshape(-1,3);i=(np.arange(n)[:,None]*m+np.arange(m-1)[None]).ravel()*2;F=np.stack([i,i+1,i+3,i+2],1)
    me=bpy.data.meshes.new('h');me.from_pydata(V.tolist(),[],F.tolist());N=np.repeat((U+T*.25*rg.normal(0,1,(n,1,1))).reshape(-1,3),2,0);N/=np.linalg.norm(N,axis=1)[:,None];g=rg.uniform(.72,1.15,(n,1))*(osc+(1-osc)*np.clip(t*2.2,0,1)[None])*(.94+.2*t[None]);col=np.repeat(g.ravel(),2);ca=me.color_attributes.new('Color','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.stack([col,col,col,np.ones_like(col)],1).ravel().astype('f'))
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set_from_vertices(N.tolist());o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);return o
CAP_=[]
def atrapa(P_,ma,*a,**k):CAP_.append(np.asarray(P_));return None
def tono(o,v):
    ca=o.data.color_attributes.new('Color','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.tile([v,v,v,1],len(o.data.vertices)).astype('f'));o.data.color_attributes.active_color_index=0;return o
def simple(o,nm):
    M,t,b=nodes(nm);o.data.materials.clear();o.data.materials.append(M);o.name=nm
    for p in o.data.polygons:p.material_index=0
    return o
def sale(L,nm,morph=False):
    for o in L:baja(o) if not o.get('b') else 0
    if morph:
        S=Matrix.Scale(.1,4);bpy.ops.object.select_all(action='DESELECT')
        for o in L:o.data.transform(S,shape_keys=True);o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/{nm}.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_skins=False,export_morph=True,export_morph_normal=False,export_vertex_color='ACTIVE',export_apply=False)
    else:exportar(L,f'{OUT}/{nm}.glb')
    print('OK',nm,[(o.name,tris(o)) for o in L],os.path.getsize(f'{OUT}/{nm}.glb')//1024,'KB',flush=True)
def piel():
    sal=[]
    for f in(0,1):
        V0=cuerpo(f);P0=np.array(OJ);V=cuerpo(f,BASE_);C=cuerpo(f,{**BASE_,**lr('eye-*-closure',1),X+'eye-left-opened-up':0,X+'eye-right-opened-up':0});c0=lambda g:V0[sorted({i for q in FB[g] for i in q})];el,er=c0('helper-l-eye'),c0('helper-r-eye');ec=(el.mean(0)+er.mean(0))/2
        ref=N0;keep=[q for q in FB['body'] if ref[q][:,2].min()>OJ[2]-2.3 and abs(ref[q][:,0]).max()<1.3];sk=PE.skin();o=mk(V,keep,sk,1,'piel');lip=weight('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr');mc=V0[lip>.6].mean(0);nose=V0[weight('nose/nose-point-up')>.6].mean(0)
        g=lambda p,r:np.exp(-(np.linalg.norm((V0-p)*np.array([1,.6,1]),axis=1)/r)**2);ch=np.array([.52,nose[1]+.35,nose[2]-.02]);red=g(nose,.2)*.7+g(ch,.32)*.6+g(ch*[-1,1,1],.32)*.6;paint(o,'lip',np.clip((lip-.25)*1.7,0,1));paint(o,'red',np.clip(red,0,1));dm=V0-mc;paint(o,'in',np.clip((dm[:,1]-.1-1.2*dm[:,0]**2)/.06,0,1)*(dm[:,1]<.75)*(np.abs(dm[:,0])<.26)*(dm[:,2]>-.2)*(dm[:,2]<.25))
        ids=o['ids'];o.shape_key_add(name='b');k=o.shape_key_add(name='cierra');[setattr(k.data[j],'co',V[i]+(C[i]-V[i])) for j,i in enumerate(ids)]
        # subdivide abierto y cerrado por separado para guardar el parpadeo
        dg=bpy.context.evaluated_depsgraph_get();k.value=0;dg.update();A=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);k.value=1;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();B=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);bpy.data.objects.remove(o);o=bpy.data.objects.new('ab'[f],A);bpy.context.scene.collection.objects.link(o);o.data.materials.clear();o.data.materials.append(sk)
        for s in'lr':mk(V,FB[f'helper-{s}-eye'],mat('#f3eeec',.12),1,'tapa')
        textura(o,1024,f'cu-{"ab"[f]}',.45,sal);[bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name.startswith('tapa')];b_=np.empty(len(B.vertices)*3,'f');B.vertices.foreach_get('co',b_);o.shape_key_add(name='b');k=o.shape_key_add(name='cierra');k.data.foreach_set('co',b_);sal.append(o)
        # ojos con iris, pestañas y cejas
        L=[]
        for s,cc in(('l',el),('r',er)):
            c=cc.mean(0);r=(cc.max(0)-cc.min(0)).max()/2;L.append(mk(V,FB[f'helper-{s}-eye'],mat('#ece6e2',.12),1,'o'));fy=V0[sorted({i for q in FB[f'helper-{s}-eye'] for i in q})][:,1].min()
            for rr_,co,dy in((.47,'#2a1a12',.006),(.43,'#6a4326',.012),(.2,'#0a0706',.018),(.09,'#ffffff',.024)):
                off=np.array([-.12*r,0,.16*r]) if rr_<.1 else 0;q=ball(tuple(np.array([c[0],fy+r*rr_*rr_*.35-dy,c[2]])+off),r*rr_,mat(co,.1,e=1 if rr_<.1 else 0),s=(1,.18,1),n=20);L.append(q)
        for q in FB['helper-upper-teeth'][:0]:pass
        e=junta(L,'o'+'ab'[f],2600,0);textura(e,256,f'cu-o{"ab"[f]}',.8,sal);sal.append(e)
        CAP_.clear();PE.strands=atrapa;P=dict(eye=ec,l=el.mean(0),r=er.mean(0),V0=V0);[PE.lashes(V,FB[f'helper-{s}-eyelashes-{k}'],P[s],k=='2') for s in'lr' for k in'12'];q=cintas(np.concatenate(CAP_),.011,cab=[0,99,OJ[2]],osc=1);simple(q,'s'+'ab'[f]);sal.append(q)
        q=cintas(PE.brows(P,170,f),.02,cab=[0,OJ[1]+3,OJ[2]],osc=1);simple(q,'c'+'ab'[f]);sal.append(q)
    V=cuerpo(0);sk=PE.skin();Z=N0
    def parte(nm,F,s,meta,Rz,ma=sk):
        o=mk(V,F,ma,s,nm)
        for a in('lip','red','in'):paint(o,a,np.zeros(len(V)))
        o=junta([o],nm,meta,0);textura(o,Rz,'cu-'+nm,.4,sal);sal.append(o)
    mu=MANO-.35;parte('m',[q for q in FB['body'] if ARM(q) and abs(Z[q][:,0]).min()>mu],1,7000,512);parte('r',[q for q in FB['body'] if ARM(q) and abs(Z[q][:,0]).min()>HOMB+.1 and abs(Z[q][:,0]).max()<mu+.5],0,1800,256)
    # pantalón y zapatillas
    for nm,F,off,c,sua,meta in(('j',[q for q in FB['helper-tights'] if Z[q][:,2].min()<CINT+1.0 and Z[q][:,2].max()>-7.0 and not ARM(q) and Z[q][:,2].max()<CINT+1.3],.09,'#2b3a55',5,6000),('z',[q for q in FB['helper-tights'] if Z[q][:,2].max()<-6.75],.13,'#e9e9ec',9,1800)):
        M=PP.cloth(c,0,.9,.2,80);o=mk(V,F,M,0,nm);d=o.modifiers;d.new('w','WELD').merge_threshold=.001;x=d.new('o','DISPLACE');x.strength=off;x.mid_level=0;s=d.new('s','SMOOTH');s.factor=.5;s.iterations=sua;u=d.new('u','SUBSURF');u.levels=u.render_levels=2
        if nm=='j':
            for sz,st in((.8,.09),(.3,.04)):T=bpy.data.textures.new('t','CLOUDS');T.noise_scale=sz;q=d.new('q','DISPLACE');q.texture=T;q.strength=st;q.texture_coords='LOCAL'
        o=junta([o],nm,meta,0);textura(o,512 if nm=='j' else 256,'cu-'+nm,.35,sal);sal.append(o)
    sale(sal,'cu',True)
def pliegues(o,n):
    """arrugas que cruzan el codo, la axila y la cintura"""
    e=OJ[2];q=o.modifiers;T=bpy.data.textures.new('w','WOOD');T.wood_type='RINGNOISE' if 0 else 'BANDNOISE';T.noise_scale=.55;T.turbulence=7;T.noise_basis_2='SIN';v=bpy.data.objects.new('v',None);bpy.context.scene.collection.objects.link(v);v.rotation_euler=(R(18),R(70),R(12));v.scale=(1.1,1.1,1.1);g=o.vertex_groups.new(name='p');co=[x.co.copy() for x in o.data.vertices];EL=jnt(cuerpo(0),'joint-l-elbow');SH=jnt(cuerpo(0),'joint-l-shoulder')
    for i,c in enumerate(co):
        x=abs(c.x);w=.25+.75*math.exp(-((c.z-EL[2])/.8)**2)*(x>1.5)+.6*math.exp(-((x-1.35)**2+(c.z-SH[2]+.7)**2)/.35)+.7*max(0,min(1,(2.3-c.z)/1.1))*(x<1.7)+.5*(x>1.6)*max(0,min(1,(3.0-c.z)/.8));g.add([i],min(1,w),'REPLACE')
    d=q.new('pl','DISPLACE');d.texture=T;d.texture_coords='OBJECT';d.texture_coords_object=v;d.vertex_group='p';d.strength={0:.17,1:.11,2:.15,3:.13,4:.10,5:.08}[n];d.mid_level=.5;k=len(q)-1;bpy.context.view_layer.objects.active=o
    while k>0 and q[k-1].type!='SUBSURF':bpy.ops.object.modifier_move_up(modifier='pl');k-=1
def Pv(f=0):
    V0=cuerpo(f);V=cuerpo(f,BASE_);c0=lambda g:V0[sorted({i for q in FB[g] for i in q})];el,er=c0('helper-l-eye'),c0('helper-r-eye');lip=weight('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr');return dict(eye=(el.mean(0)+er.mean(0))/2,l=el.mean(0),r=er.mean(0),er=(el.max(0)-el.min(0)).max()/2,V=V,V0=V0,mouth=V0[lip>.6].mean(0),nose=V0[weight('nose/nose-point-up')>.6].mean(0))
def trabajo(j):
    reset();random.seed(3);K_._m.clear();PP.EZ=None
    if j=='piel':return piel()
    k,n=j[0],int(j[1:] or 0);P=Pv();PP.EZ=P['eye'][2];nm='cu-'+j
    if k=='t':
        co=n in(1,4);PP.BAJO=14;PP.EXT='REPEAT' if n==3 else 'EXTEND';PP.CORTE=lambda q:(N0[q][:,2].max()<CINT and not ARM(q)) or (N0[q][:,2].min()<CINT-.1 and not ARM(q)) or (co and CORTA(q)) or abs(N0[q][:,0]).max()>MANO-.1
        g=PP.torso(n,P);pliegues(g[0],n);bpy.context.view_layer.update();o=junta([q for q in bpy.context.scene.objects],'t',11000,0);textura(o,1024,nm,.35);sale([o],nm)
    elif k=='p':
        CAP_.clear();PE.strands=atrapa;PE.hair(P,n,None,{0:3600,1:2600,2:2600,3:2200,4:1300,5:2600,6:10,7:3200}[n]);L=[]
        for i,A in enumerate(CAP_[:-1] if n!=6 else []):
            if len(A)>4000:A=A[::9]
            m=A.shape[1];s=np.linspace(0,m-1,{0:7,3:6,7:8,1:12,4:22}.get(n,10)).round().astype(int);L.append(cintas(A[:,s],{4:.06}.get(n,.055),i+3))
        sk=PE.Skull(P);F=[q for q in FB['body'] if P['V0'][q][:,2].min()>P['eye'][2]-1.5 and abs(P['V0'][q][:,0]).max()<1];C=np.array([P['V0'][q].mean(0) for q in F]);ok=sk.scalp()(C);o=mk(P['V0'],[q for q,k_ in zip(F,ok) if k_],mat('#888888'),1,'h');d=o.modifiers.new('o','DISPLACE');d.strength=.035;d.mid_level=0;o=junta([o],'h',5000,0);tono(o,.42 if n!=6 else .62);L.append(o)
        for q in L[:-1]:q.data.attributes  # las cintas ya traen su tono
        o=L[0]
        if len(L)>1:bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in L];bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
        simple(o,'h');sale([o],nm)
    elif k=='v':CAP_.clear();PP.strands=atrapa;PP.beard(n,P,None);o=cintas(CAP_[0][::3 if n==1 else 1],.03,osc=.8);simple(o,'h');sale([o],nm)
    else:
        {'c':lambda:PP.cap(P),'g':lambda:PP.glasses(n,P),'n':lambda:PP.neck(n,P)}[k]();bpy.context.view_layer.update();[bpy.data.objects.remove(q) for q in list(bpy.context.scene.objects) if q.type in('MESH','CURVE') and q.material_slots and all(m.material and not any(n.type=='BSDF_PRINCIPLED' for n in m.material.node_tree.nodes) for m in q.material_slots)];o=junta([q for q in bpy.context.scene.objects],'t',5000,0);textura(o,512,nm,.4);sale([o],nm)
if __name__=='__main__':
    for j in ARG[1:] or ['piel',*[f't{i}' for i in range(6)],*[f'p{i}' for i in range(8)],'c','g1','g2','g3','g4','n1','n2','n3','v1','v2']:
        try:trabajo(j)
        except Exception:
            import traceback;print('FALLO',j,traceback.format_exc()[-900:],flush=True)
