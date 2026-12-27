# Personas en 3D. Malla y gestos base: MakeHuman (CC0, dominio público). MH = carpeta makehuman/data
from kit import *
import numpy as np,functools
MH=os.environ['MH']
CV=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1)
@functools.lru_cache(None)
def base():
    V=[];F={};g='';UV=[];U={}
    for l in open(MH+'/3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':UV.append((float(p[1]),float(p[2])))
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':F.setdefault(g,[]).append([int(q.split('/')[0])-1 for q in p[1:]]);U.setdefault(g,[]).append([int(q.split('/')[1])-1 for q in p[1:]])
    return np.array(V),F,np.array(UV),U
@functools.lru_cache(None)
def tgt(n):
    D=np.zeros((len(base()[0]),3))
    for l in open(f'{MH}/targets/{n}.target'):
        if l[0]=='#' or not l.strip():continue
        p=l.split();D[int(p[0])]=[float(x) for x in p[1:4]]
    return D
X='expression/units/caucasian/'
def both(n,k):return{n.replace('*','l'):k,n.replace('*','r'):k}
def lr(n,k):return{X+n.replace('*','left'):k,X+n.replace('*','right'):k}
FACE={0:{'chin/chin-jaw-drop-incr':.25,'head/head-square':.2,'nose/nose-point-width-decr':.25,**both('eyes/*-eye-scale-incr',.22),**both('eyes/*-eye-height2-incr',.08),'chin/chin-prominent-incr':.12,'head/head-oval':.25,'nose/nose-scale-horiz-decr':.12,'mouth/mouth-scale-horiz-incr':.1,'neck/neck-scale-horiz-decr':.1,**both('ears/*-ear-wing-decr',.3),**both('ears/*-ear-scale-decr',.2)},
 1:{**both('eyes/*-eye-scale-incr',.42),**both('eyes/*-eye-height2-incr',.12),'chin/chin-width-decr':.15,'head/head-oval':.3,'nose/nose-scale-horiz-decr':.3,'nose/nose-scale-vert-decr':.15,'mouth/mouth-upperlip-volume-incr':.3,'mouth/mouth-lowerlip-volume-incr':.3,**both('ears/*-ear-scale-decr',.3)}}
@functools.lru_cache(None)
def _body(f,ex=()):
    """posición de todos los vértices para el rostro f con el gesto ex={objetivo:peso}"""
    V=base()[0].copy();s=('male','female')[f]
    for e,w in(('caucasian',.5),('african',.22),('asian',.28)):V+=tgt(f'macrodetails/{e}-{s}-young')*w
    V+=tgt(f'macrodetails/universal-{s}-young-averagemuscle-averageweight')
    for n,k in{**FACE[f],**dict(ex)}.items():V+=tgt(n)*k
    return CV(V)
def eyec(V):
    F=base()[1];g=lambda n:V[sorted({i for q in F[n] for i in q})].mean(0);l,r_=g('helper-l-eye'),g('helper-r-eye');return (l+r_)/2,l[0]-r_[0]
def smooth(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def jnt(V,n):return V[sorted({i for q in base()[1][n] for i in q})].mean(0)
def body(f,ex=()):
    """los dos rostros comparten cráneo y hombros: así pelo, gorras y audífonos calzan en ambos"""
    ex=tuple(dict(ex).items());V=_body(0,ex).copy();N=_body(0);e,d=eyec(N)
    if f:
        V1,N1=_body(1,ex),_body(1);e1,d1=eyec(N1);k=d/d1;V1=(V1-e1)*k+e;z=N[:,2]-e[2];front=1-smooth(N[:,1]-e[1],.45,.95);low=1-smooth(z,-.75,-.35);m=np.maximum(front*(1-smooth(z,.35,.8)),low)*smooth(z,-1.75,-1.35);V=V+(V1-V)*m[:,None]
    return arregla(V,N)
def arregla(V,N):
    """hombros más angostos y brazos abajo; N = posición en reposo (sirve también para la ropa)"""
    B0=_body(0);e=eyec(B0)[0]
    for sg,q in((1,'l'),(-1,'r')):
        a,b=jnt(B0,f'joint-{q}-shoulder'),jnt(B0,f'joint-{q}-elbow');t=math.atan2(abs(b[0]-a[0]),a[2]-b[2])-R(9);w=smooth(sg*N[:,0],sg*a[0]-.45,sg*a[0]+.25)*(N[:,2]<e[2]-1.2);x,zz=V[:,0]-a[0],V[:,2]-a[2];c,sn=np.cos(t*w),np.sin(t*w)*sg
        V[:,0],V[:,2]=a[0]+x*c+zz*sn,a[2]-x*sn+zz*c
    w=1-smooth(V[:,2]-e[2],-1.75,-1.25);V[:,0]*=1-.17*w;V[:,2]+=.24*(1-smooth(V[:,2]-e[2],-1.75,-1.02));return V
def mk(V,faces,ma,sub=2,name='p',uv=None):
    ids=sorted({i for q in faces for i in q});ix={a:b for b,a in enumerate(ids)};me=bpy.data.meshes.new(name);me.from_pydata([tuple(V[i]) for i in ids],[],[[ix[i] for i in q] for q in faces]);me.update()
    if uv is not None:
        l=me.uv_layers.new(name='esc');UV=base()[2];k=0
        for q in uv:
            for i in q:l.data[k].uv=UV[i];k+=1
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.data.materials.append(ma)
    for p in me.polygons:p.use_smooth=True
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    o['ids']=ids;return o
def weight(*names):
    w=sum(np.linalg.norm(tgt(n),axis=1) for n in names);return np.clip(w/np.percentile(w[w>0],80),0,1)
def paint(o,name,w):
    a=o.data.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',w[np.array(o['ids'])].astype('f'))
def skin(ref='#f6cdb0'):
    M,t,b=nodes('skin');L=t.links.new;N=t.nodes.new;I=b.inputs
    def at_(n):a=N('ShaderNodeAttribute');a.attribute_name=n;return a.outputs['Fac']
    def mixc(f,a,c,mode='MIX'):
        m=N('ShaderNodeMix');m.data_type='RGBA';m.blend_type=mode
        if hasattr(f,'links'):L(f,m.inputs[0])
        else:m.inputs[0].default_value=f
        for s,v in((6,a),(7,c)):
            if hasattr(v,'links'):L(v,m.inputs[s])
            else:m.inputs[s].default_value=hx(v)
        return m.outputs[2]
    def math_(op,a,k):
        m=N('ShaderNodeMath');m.operation=op;m.use_clamp=True;L(a,m.inputs[0])
        if hasattr(k,'links'):L(k,m.inputs[1])
        else:m.inputs[1].default_value=k
        return m.outputs[0]
    co=N('ShaderNodeTexCoord');n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=3.5;n1.inputs['Detail'].default_value=8;L(co.outputs['Object'],n1.inputs['Vector'])
    n2=N('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=26;n2.inputs['Detail'].default_value=3;L(co.outputs['Object'],n2.inputs['Vector'])
    c=mixc(math_('MULTIPLY',n1.outputs[0],.3),ref,'#e8a88c');c=mixc(math_('MULTIPLY',at_('red'),.42),c,'#e07a68');c=mixc(math_('MULTIPLY',n2.outputs[0],.12),c,'#d89880');c=mixc(math_('MULTIPLY',at_('lip'),.75),c,'#c8686a')
    c=mixc(at_('in'),c,'#4a1016');L(c,I['Base Color']);I['Subsurface Weight'].default_value=.35;I['Subsurface Radius'].default_value=(1,.35,.2);I['Subsurface Scale'].default_value=.09
    r=N('ShaderNodeMapRange');r.inputs['To Min'].default_value=.5;r.inputs['To Max'].default_value=.3;L(at_('lip'),r.inputs[0]);L(r.outputs[0],I['Roughness']);I['Specular IOR Level'].default_value=.45
    v=N('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=48;L(co.outputs['Object'],v.inputs['Vector']);u=N('ShaderNodeBump');u.inputs['Strength'].default_value=.1;u.inputs['Distance'].default_value=.006;L(v.outputs[0],u.inputs['Height']);L(u.outputs[0],I['Normal']);return M
def face_masks(V):
    lip=weight('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr');n=lambda p,r:np.exp(-((np.linalg.norm(V-np.array(p),axis=1)/r)**2))
    return lip
def head(f,ex=(),iris=True,lash=True):
    """cabeza, cuello y torso; devuelve objetos y puntos útiles"""
    V=body(f,ex);V0=body(f);_,F,_,U=base();c0=lambda g:V0[sorted({i for q in F[g] for i in q})]
    el,er=c0('helper-l-eye'),c0('helper-r-eye');ec=(el.mean(0)+er.mean(0))/2;P=dict(eye=ec,l=el.mean(0),r=er.mean(0),er=(el.max(0)-el.min(0)).max()/2)
    keep=[(q,u) for q,u in zip(F['body'],U['body']) if V0[q][:,2].min()>ec[2]-5.2 and abs(V0[q][:,0]).max()<.98 and V0[q][:,2].min()>ec[2]-2.15]
    o=mk(V,[q for q,_ in keep],__import__('ropa').piel(f),2,'piel',[u for _,u in keep]);P['V']=V;P['V0']=V0
    lip=weight('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr');mc=V0[lip>.6].mean(0);P['mouth']=mc
    nose=V0[weight('nose/nose-point-up')>.6].mean(0);P['nose']=nose
    g=lambda p,r:np.exp(-(np.linalg.norm((V0-p)*np.array([1,.6,1]),axis=1)/r)**2)
    ch=np.array([.52,nose[1]+.35,nose[2]-.02]);red=g(nose,.2)*.7+g(ch,.32)*.6+g(ch*[-1,1,1],.32)*.6+np.clip((np.abs(V0[:,0])-.72)/.12,0,1)*(V0[:,2]>mc[2])*.7
    paint(o,'lip',np.clip((lip-.25)*1.7,0,1));paint(o,'red',np.clip(red,0,1));dm=V0-mc;paint(o,'in',np.clip((dm[:,1]-.1-1.2*dm[:,0]**2)/.06,0,1)*(np.abs(dm[:,0])<.26)*(dm[:,2]>-.2)*(dm[:,2]<.25));paint(o,'sc',__import__('ropa').cuero_cabelludo(V0,ec));P['skin']=o
    ey=mat('#f3eeec',.12,coat=1,spec=.5,sss=.1)
    for s in'lr':
        q=mk(V,F[f'helper-{s}-eye'],ey,2,'ojo');P['o'+s]=q
        if iris:pass
    if 'helper-upper-teeth' in F:
        for g_,dz in(('helper-upper-teeth',-.045),('helper-lower-teeth',-.02)):mk(V+np.array([0,-.03 if dz<-.03 else 0,dz if len(dict(ex))>len(BASE_) or dict(ex).get(X+'mouth-open') else 0]),F[g_],mat('#f6f1e8',.2,coat=.5,e=.75),1,'diente')
        mk(V,F['helper-tongue'],mat('#c4545c',.35,sss=.2),1,'lengua')
    if lash:
        for s in'lr':
            for k in'12':lashes(V,F[f'helper-{s}-eyelashes-{k}'],P[s],k=='2')
    return P
def lights(P,rim=1):
    c=P['eye'];q=lambda x,y,z:(c[0]+x,c[1]+y,c[2]+z)
    world(.32,'#eef1f8','#7f8799');area(q(-4.4,-5.4,3.4),c,2.6,400,'#ffeedd');area(q(5.5,-4,.6),c,3.5,48,'#cfdcff');area(q(4.5,4,4),c,2.5,190*rim,'#ffffff');area(q(-4.5,4,3),c,2.5,110*rim,'#ffffff');area(q(0,-7,-3),c,3,22,'#ffe6d8')
BASE_={**lr('eye-*-opened-up',.2),X+'mouth-corner-puller':.28}
# ---- pelo por hebras
def strands(P_,ma,r0=.006,r1=.0015):
    """P_: (hebras, puntos, 3)"""
    n,m,_=P_.shape;h=bpy.data.hair_curves.new('h');h.add_curves([m]*n);h.attributes['position'].data.foreach_set('vector',P_.reshape(-1).astype('f'));a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')
    t=np.linspace(0,1,m);a.data.foreach_set('value',np.tile(np.where(t<.7,r0,r0+(r1-r0)*(t-.7)/.3),n).astype('f'));h.materials.append(ma);o=bpy.data.objects.new('h',h);bpy.context.scene.collection.objects.link(o);return o
def hairmat(c='#c4b8ae',rough=.32):
    M=bpy.data.materials.new('pelo');M.use_nodes=True;t=M.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfHairPrincipled');b.parametrization='COLOR';b.inputs['Color'].default_value=hx(c);b.inputs['Roughness'].default_value=rough;b.inputs['Radial Roughness'].default_value=.45;b.inputs['Random Roughness'].default_value=.2
    i=t.nodes.new('ShaderNodeHairInfo');m=t.nodes.new('ShaderNodeMapRange');m.inputs['To Min'].default_value=.72;m.inputs['To Max'].default_value=1.12;t.links.new(i.outputs['Random'],m.inputs[0]);x=t.nodes.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=hx(c)[:3];t.links.new(m.outputs[0],x.inputs['Scale']);t.links.new(x.outputs[0],b.inputs['Color']);t.links.new(b.outputs[0],o.inputs[0]);return M
def lashes(V,faces,c,low):
    # cada tira va del párpado (cerca del ojo) hacia afuera
    rg=np.random.default_rng(5);A=[]
    for q in faces:
        p=V[q];d=np.linalg.norm(p-c,axis=1);i=int(np.argmin(d));a,b=p[i],None
        nb=[(i+1)%4,(i+3)%4];j=min(nb,key=lambda z:d[z]);k=nb[0] if nb[1]==j else nb[1];o=({0,1,2,3}-{i,j,k}).pop();A.append((p[i],p[j],p[k],p[o]))
    S=[]
    for a,b,a2,b2 in A:
        for u in rg.random(5):
            r=a+(b-a)*u;e=a2+(b2-a2)*u;d=e-r;L=.5*(.8+.4*rg.random());S.append([r+d*t*L+np.array([0,0,(-1 if low else 1)*.018*t*t]) for t in np.linspace(0,1,5)])
    strands(np.array(S),mat('#17100e',.5),.0035,.0008)
class Skull:
    def __init__(s,P):
        from mathutils.bvhtree import BVHTree
        V=P['V0'];F=base()[1]['body'];e=P['eye'];s.P=P;s.e=e;s.c=np.array([0,e[1]+.92,e[2]+.3]);s.F=[q for q in F if V[q][:,2].min()>e[2]-1.5 and abs(V[q][:,0]).max()<1];s.V=V;s.b=BVHTree.FromPolygons([tuple(v) for v in V],s.F)
    def az(s,p):return np.arctan2(np.abs(p[:,0]),-(p[:,1]-s.c[1]))
    def line(s,a):  # altura de la línea del pelo según el ángulo (0 frente, pi nuca)
        return s.e[2]+np.interp(np.degrees(a),[0,18,34,46,58,68,76,84,92,104,118,135,180],[.63,.65,.64,.55,.42,.3,-.05,-.12,.2,.26,-.1,-.5,-.62])
    def roots(s,n,test,seed=1):
        rg=np.random.default_rng(seed);V=s.V;T=[]
        for q in s.F:
            for t in((q[0],q[1],q[2]),(q[0],q[2],q[3])) if len(q)==4 else ((q[0],q[1],q[2]),):T.append(t)
        T=np.array(T);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1);cen=(a+b+c)/3;ok=test(cen);ar=ar*ok;i=rg.choice(len(T),n*3,p=ar/ar.sum());u=rg.random((len(i),2));f=u.sum(1)>1;u[f]=1-u[f]
        p=a[i]+(b[i]-a[i])*u[:,:1]+(c[i]-a[i])*u[:,1:];N=cr[i]/np.maximum(1e-9,np.linalg.norm(cr[i],axis=1))[:,None];k=test(p)
        return p[k][:n],N[k][:n]
    def scalp(s,jit=.03):
        rg=np.random.default_rng(3);return lambda p:(p[:,2]>s.line(s.az(p))+0*rg.random(len(p))*jit)&(p[:,1]>s.e[1]-.6)&(np.abs(p[:,0])<.86)
    def push(s,p,off):
        q,n,_,_=s.b.find_nearest(Vector(p))
        if q is None:return p
        d=(Vector(p)-q).dot(n)
        return p if d>=off else np.array(q+n*off)
def grow(sk,roots,nor,fn,steps=14,nG=700,seed=2,clump=.55,rough=.012,spread=1):
    """fn(p,n,rg)->(largo, función de dirección (pos,t)->vector, separación); hijas interpoladas desde guías"""
    rg=np.random.default_rng(seed);nG=min(nG,len(roots));gi=rg.choice(len(roots),nG,replace=False);G=np.zeros((nG,steps,3))
    for j,i in enumerate(gi):
        p=roots[i].copy();n=nor[i];L,fd,off=fn(p,n,rg);st=L/(steps-1);v=n.copy();G[j,0]=p
        for t in range(1,steps):
            u=t/(steps-1);w=np.array(fd(p,u,n));v=v*.45+w/max(1e-6,np.linalg.norm(w))*.55;v/=np.linalg.norm(v);p=sk.push(p+v*st,off*min(1,u*3));G[j,t]=p
    from mathutils.kdtree import KDTree
    kd=KDTree(nG)
    for j,i in enumerate(gi):kd.insert(roots[i],j)
    kd.balance();O=np.zeros((len(roots),steps,3));T=np.linspace(0,1,steps)[:,None]
    for i,r in enumerate(roots):
        nn=kd.find_n(r,3);w=np.array([1/(d+.01) for _,_,d in nn])**1.5;w/=w.sum();g=sum(G[j]*k for (_,j,_),k in zip(nn,w));near=G[nn[0][1]];m=T**1.3*clump
        path=(r-g[0])*(1-T*.35*0)*spread+g;path=path*(1-m)+(near+(r-near[0])*.18)*m;L=1-.22*rg.random();path=np.array([np.interp(np.linspace(0,L,steps),T[:,0],path[:,k]) for k in range(3)]).T;O[i]=path
    w=rg.normal(0,rough,(len(roots),steps,3));w=np.cumsum(w,1)*T;return O+w*.5
def brows(P,n=300,f=0):
    rg=np.random.default_rng(8);sk=Skull(P);S=[]
    for sx in(-1,1):
        for _ in range(n):
            u=rg.random();w=np.interp(u,[0,.12,.55,1],[.6,1,.8,.12])*(.062-.02*f);v=rg.random()*2-1;x=P['l'][0]*(.44+u*1.16);z=P['eye'][2]+.19+.012*f+np.interp(u,[0,.62,1],[0,.055+.015*f,-.015])+v*w*.5;q,nn,_,_=sk.b.ray_cast(Vector((sx*x,P['eye'][1]-2,z)),Vector((0,1,0)))
            if q is None:continue
            a=np.interp(u,[0,.15,.6,1],[1.25,.6,.12,-.25])-(v>.1)*.35*min(1,u*4);d=np.array([sx*math.cos(a),0,math.sin(a)]);L=(.075+.045*rg.random())*np.interp(u,[0,.7,1],[.8,1,.6]);S.append([np.array(q+nn*(.002+.008*math.sin(t*pi*.8)))+d*L*t+np.array([0,0,-.012*t*t]) for t in np.linspace(0,1,5)])
    return np.array(S)
# estilos: 0 corto 1 largo 2 moño 4 rizado 5 coleta 6 rapado 7 flequillo (3 = gorra, usa los lados cortos)
def hair(P,st,ma,N=16000):
    sk=Skull(P);e=sk.e;top=e[2]+1.05;p,n=sk.roots(N if st!=6 else 26000,sk.scalp());out=[];z=np.array
    side=lambda q:np.clip((np.abs(q[0])-.42)/.25,0,1)*np.clip((e[2]+.72-q[2])/.35+.4,0,1)
    if st==6:
        rg=np.random.default_rng(1);L=.05;d=n*.7+z([0,-.2,-.5]);d/=np.linalg.norm(d,axis=1)[:,None];return[strands(np.stack([p+d*L*t for t in(0,.5,1)],1),ma,.0045,.003)]
    if st in(0,3):
        def f(q,nn,rg):
            s=min(1,side(q)+max(0,(q[1]-sk.c[1]-.2)/.7)) if st==0 else 1;fr=np.clip((sk.c[1]-.15-q[1])/.6,0,1);L=(.16+.07*rg.random()) if s>.75 else (.4+.26*fr)*(1-s*.6)*(.85+.3*rg.random());a=rg.normal(0,.16)
            return L,(lambda c,u,m:m*(.75-u*.6)+z([.55+a,.3,.32-u*1.15])) if s<.75 else (lambda c,u,m:m*.25+z([0,.45,-1])),.02+.05*(1-s)
        o=grow(sk,p,n,f,12,900,clump=.62,rough=.006)
    elif st==7:
        def f(q,nn,rg):
            fr=q[1]<sk.c[1]-.25 and abs(q[0])<.62;a=rg.normal(0,.12);t=(q[2]-e[2]-.7)/.4;L=(.62+max(0,t)*.5+.12*rg.random()) if fr or q[1]<sk.c[1]+.1 else .8
            return L,(lambda c,u,m:m*(1-u)*.35+z([(.12+a)+c[0]*.3*(abs(c[0])<.8),-.5 if q[1]<sk.c[1]+.1 else .4,.1-u*1.9])),.05
        o=grow(sk,p,n,f,14,900,clump=.7,rough=.005)
    elif st==4:
        def f(q,nn,rg):
            L=.42+.2*rg.random();s=side(q)
            return L*(1-.35*s),(lambda c,u,m:m*(1.2-.6*u)+z([0,-.12,.25-u*.9])),.06
        o=grow(sk,p,n,f,40,650,clump=.93,rough=.003);rg=np.random.default_rng(4);T=np.linspace(0,1,40)
        from mathutils.kdtree import KDTree
        K=330;ci=rg.choice(len(p),K,replace=False);kd=KDTree(K);[kd.insert(p[i],j) for j,i in enumerate(ci)];kd.balance();ph=rg.random(K)*6.28;sg=rg.choice([-1,1],K);tw=rg.uniform(2.2,3.4,K);rad=rg.uniform(.05,.08,K);id_=np.array([kd.find(r)[1] for r in p]);cl=o[ci][id_];m=np.clip(T*3,0,.86)[None,:,None];o=o*(1-m)+cl*m;a=ph[id_][:,None]+T[None]*tw[id_][:,None]*6.28*sg[id_][:,None];R_=(rad[id_]*rg.uniform(.75,1.15,len(p)))[:,None]*np.clip(T*4,0,1)[None];o=o+np.stack([np.cos(a)*R_,np.sin(a)*R_*.9,np.sin(a+.8)*R_*.55],2)
    elif st==1:
        def f(q,nn,rg):
            sx=1 if q[0]>-.16 else -1;b=np.clip((q[1]-sk.c[1]+.3)/.8,0,1);L=2.35+.3*rg.random()-.15*b;w=rg.normal(0,.05)
            def d(c,u,m):
                k=np.clip((.84-abs(c[0]))/.8,0,1);low=c[2]<e[2]-.35;return z([sx*(1.2*k**.7)+(-.1*sx if low and abs(c[0])>.8 else 0)+w+.1*math.sin(u*10+q[0]*2)*sx*u,(.25 if c[1]<sk.c[1]-.25 else 0)+(.3 if low and c[1]<e[1]+1. else 0),-.12-1.3*(1-k)])+m*.2*(1-min(1,u*4))
            return L,d,.05+.05*rg.random()
        p,n=sk.roots(int(N*1.25),sk.scalp());o=grow(sk,p,n,f,30,900,clump=.6,rough=.006)
    else: # recogidos: todo hacia un punto
        K=z([0,sk.c[1]+.25,top+.02]) if st==2 else z([.0,sk.c[1]+.92,e[2]+.62])
        def f(q,nn,rg):
            L=np.linalg.norm(K-q)*1.22;return L,(lambda c,u,m:(K-c)/max(.05,np.linalg.norm(K-c))+m*.12*(1-u)),.03+.02*rg.random()
        o=grow(sk,p,n,f,16,900,clump=.25,rough=.002);rg=np.random.default_rng(6);M=9000;T=np.linspace(0,1,26)
        if st==2:
            a=rg.random(M)*6.28;b=rg.random(M)*6.28;R1=.2;r2=.17*np.sqrt(rg.random(M)*.4+.6);c=K+z([0,0,.16]);sw=rg.uniform(1.6,3,M);A=a[:,None]+T*sw[:,None];B=b[:,None]+T*2.1;x=(R1+r2[:,None]*np.cos(B));out.append(np.stack([c[0]+np.cos(A)*x,c[1]+np.sin(A)*x,c[2]+np.sin(B)*r2[:,None]*.95],2))
        else:
            a=rg.random(M)*6.28;r=np.sqrt(rg.random(M));side_=1.02;path=np.stack([np.interp(T,[0,.18,.45,1],[0,.55,.98,.86]),np.interp(T,[0,.2,1],[K[1],K[1]+.25,K[1]-.35]),np.interp(T,[0,.15,.35,1],[K[2],K[2]+.22,K[2]-.05,K[2]-2.5])],1)
            for _ in range(3):path[1:-1]=(path[:-2]+path[2:]+path[1:-1]*2)/4
            w=np.interp(T,[0,.12,.5,.85,1],[.06,.16,.24,.15,.03]);out.append(path[None]+np.stack([np.cos(a)[:,None]*(r[:,None]*w),np.sin(a)[:,None]*(r[:,None]*w),np.zeros((M,26))],2)+np.sin(T*7+a[:,None]*.3)[:,:,None]*z([.03,0,0]))
    rg=np.random.default_rng(1);d=n*.5+z([0,-.2,-.5]);d/=np.linalg.norm(d,axis=1)[:,None];out.append(np.stack([p+d*.06*t for t in(0,.5,1)],1))
    if st in(1,7):
        x,y,h=np.abs(o[...,0]),o[...,1],o[...,2]-e[2];bad=((x<.55)&(y<sk.c[1]+.1)&(h<-.8))|((x<(.6 if st==1 else .55))&(y<sk.c[1]-.3)&(h<(.2 if st==1 else .22))&(h>-1.2));o=o[~bad.any(1)]
    return[strands(q,ma,.0068 if st!=4 else .0055,.002) for q in[o,*out]]
# encuadre fijo: 100x120 unidades del juego; los ojos quedan en (50,50.5) y la distancia entre ellos marca la escala
SC=16.6;EYEY=43
def view(P,w=500,spp=48,exp=.1):
    d=(P['l'][0]-P['r'][0]);k=d/SC;P['k']=k;print('ojo',round(P['er']/k,2)) if 'er' in P else 0;c=Vector((0,P['eye'][1],P['eye'][2]))+Vector((0,0,(EYEY-50)*k));D=26;o=cam(c+Vector((0,-D,0)),c,36*D/(100*k));o.data.sensor_width=36
    setup(w,round(w*1.2),spp,alpha=True,exp=exp);bpy.context.scene.view_settings.view_transform='Standard';bpy.context.scene.view_settings.look='None';bpy.context.scene.render.film_transparent=True;o.data.sensor_fit='HORIZONTAL';return o
