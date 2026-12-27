# ropa, zapatos y piel de foto para las personas: prendas y texturas de MakeHuman (CC0). MA = carpeta con el pack "system assets" abierto
from person import *
import person as PE,kit
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
MA=os.environ['MA'];TMP=os.environ.get('TMP_ROPA','/tmp/ropa');os.makedirs(TMP,exist_ok=True)
SRGB=lambda c:tuple(int(c[i:i+2],16) for i in(1,3,5))
def lee(n):return np.asarray(Image.open(f'{MA}/{n}').convert('RGB')).astype('f')
@functools.lru_cache(None)
def prenda(n):
    """(posiciones en reposo sobre el cuerpo 0, caras, uv, caras uv)"""
    d=glob_(f'{MA}/clothes/{n}/*.mhclo') if not n.startswith('eyes/') else f'{MA}/{n}/high-poly.mhclo';V=base()[0];B=_body0();S={};R_=[];L=open(d,errors='ignore').read().split('\n');k=0;of=''
    for i,l in enumerate(L):
        p=l.split()
        if not p or l[0]=='#':continue
        if p[0]=='obj_file':of=p[1]
        elif p[0] in('x_scale','y_scale','z_scale'):S[p[0][0]]=(int(p[1]),int(p[2]),float(p[3]))
        elif p[0]=='verts':k=1
        elif p[0]=='material':continue
        elif k:
            if not p[0].lstrip('-').isdigit():
                if R_:break
                continue
            R_.append([float(x) for x in p])
    M=np.stack([B[:,0],B[:,2],-B[:,1]],1);sc=np.array([abs(M[S[a][0]][i]-M[S[a][1]][i])/S[a][2] for i,a in enumerate('xyz')]);P=[]
    for r in R_:P.append(M[int(r[0])] if len(r)==1 else sum(M[int(r[j])]*r[3+j] for j in range(3))+np.array(r[6:9])*sc)
    F=[];U=[];UV=[];n_=0
    for l in open(os.path.dirname(d)+'/'+of):
        p=l.split()
        if not p:continue
        if p[0]=='v':n_+=1
        elif p[0]=='vt':UV.append((float(p[1]),float(p[2])))
        elif p[0]=='f':F.append([int(q.split('/')[0])-1 for q in p[1:]]);U.append([int(q.split('/')[1])-1 for q in p[1:]])
    assert n_==len(P),(n,n_,len(P));return CV(np.array(P)),F,UV,U
def glob_(p):
    import glob;return sorted(glob.glob(p))[0]
def _body0():return PE._body(0)
def grupos(n):
    P,F,_,_=prenda(n);pa=list(range(len(P)))
    def r(x):
        while pa[x]!=x:pa[x]=pa[pa[x]];x=pa[x]
        return x
    for q in F:
        for a in q[1:]:pa[r(a)]=r(q[0])
    return np.array([r(i) for i in range(len(P))])
def pon(n,ma,elige,infla=0,sub=1,ajusta=None):
    """prenda n con el material ma; elige(centro de cada pieza, alto) dice qué piezas van"""
    P,F,UV,U=prenda(n);g=grupos(n);ok={k:elige(P[g==k]) for k in set(g)};N=P.copy();V=PE.arregla(P.copy(),N)
    if ajusta:V=ajusta(V,N)
    K=[i for i,q in enumerate(F) if ok[g[q[0]]]];me=bpy.data.meshes.new('ropa');ids=sorted({a for i in K for a in F[i]});ix={a:b for b,a in enumerate(ids)};me.from_pydata([tuple(V[i]) for i in ids],[],[[ix[a] for a in F[i]] for i in K]);me.update();l=me.uv_layers.new(name='esc');j=0
    for i in K:
        for a in U[i]:l.data[j].uv=UV[a];j+=1
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('ropa',me);bpy.context.scene.collection.objects.link(o);me.materials.append(ma)
    if infla:d=o.modifiers.new('d','DISPLACE');d.strength=infla;d.mid_level=0
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
ARRIBA=lambda P:P[:,2].max()>4;ABAJO=lambda P:P[:,2].min()<-5
# ---- texturas de tela (en gris lo que se tiñe; alfa 255 = no se tiñe)
def alto(L,s=14):return L/np.maximum(4,nd.gaussian_filter(L,s))
def tela_(n):
    d=lee(f'clothes/{n}/{n}_diffuse.png');h=d.shape[0];a=f'{MA}/clothes/{n}/{n}_ao.png';A=np.asarray(Image.open(a).convert('L').resize((h,h))).astype('f')/255 if os.path.exists(a) else np.ones((h,h),'f');return d,A
def trama(h,k='punto',seed=1):
    """hilo visible de cerca: punto de camiseta, sarga, canalé"""
    y,x=np.mgrid[0:h,0:h].astype('f');rg=np.random.default_rng(seed);r=nd.gaussian_filter(rg.normal(0,1,(h,h)),1.1)*2.2
    if k=='punto':t=np.sin(x*2*pi/6)*.5+np.sin(y*2*pi/5+np.sin(x*2*pi/6)*1.4)*.5
    elif k=='sarga':t=np.sin((x+y)*2*pi/7)
    elif k=='malla':t=np.where((np.sin(x*2*pi/12)*np.sin(y*2*pi/12+pi*(np.floor(x/6)%2)))>.55,-1.6,.2)
    else:t=np.sin(x*2*pi/14)
    return 1+.03*t+.025*r+.05*nd.gaussian_filter(rg.normal(0,1,(h,h)),30)*30
def guarda(nm,C,noT):
    a=np.dstack([np.clip(C,0,255),np.clip(noT,0,1)*255]).round().astype('uint8');p=f'{TMP}/{nm}_{os.getpid()}.png';Image.fromarray(a,'RGBA').save(p);return p
def dibuja(h,fn):
    im=Image.new('RGBA',(h,h),(0,0,0,0));fn(ImageDraw.Draw(im),lambda s:ImageFont.truetype(os.environ.get('RUBIK',kit.FONT),s));a=np.asarray(im).astype('f');return a[...,:3],a[...,3]/255
def mezcla(C,T,capa):
    c,a=capa;return C*(1-a[...,None])+c*a[...,None],np.maximum(T,a)
def mat_foto(nm,p,r=.85,sheen=.25,nor=None,bn=.8,tint=1,fino=None):
    M,t,B=nodes(nm);L=t.links.new;N=t.nodes.new;uv=N('ShaderNodeUVMap');uv.uv_map='esc';x=N('ShaderNodeTexImage');x.image=bpy.data.images.load(p,check_existing=False);x.image.alpha_mode='CHANNEL_PACKED';L(uv.outputs[0],x.inputs[0]);L(x.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=r;B.inputs['Sheen Weight'].default_value=sheen;last=None
    if nor and os.path.exists(nor):
        y=N('ShaderNodeTexImage');y.image=bpy.data.images.load(nor);y.image.colorspace_settings.name='Non-Color';L(uv.outputs[0],y.inputs[0]);n=N('ShaderNodeNormalMap');n.uv_map='esc';n.inputs[0].default_value=bn;L(y.outputs[0],n.inputs[1]);last=n
    g=N('ShaderNodeRGBToBW');L(x.outputs[0],g.inputs[0]);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=fino or .25;b.inputs['Distance'].default_value=.012;L(g.outputs[0],b.inputs['Height'])
    if last:L(last.outputs[0],b.inputs['Normal'])
    L(b.outputs[0],B.inputs['Normal'])
    if tint:M['tint']=1;M['dec']=1;M['img']=x.name
    return M
NOR=lambda n:f'{MA}/clothes/{n}/{n}_normal.png'
def gris(d,A,base=214,k=1,tr='punto'):
    L=d.mean(2);return (base*alto(L)**k*(.35+.65*A)*trama(len(L),tr))[...,None]*np.ones(3,'f')
BLANCO=lambda S:np.array([244,243,240],'f')*(S/214)
def top(k):
    """la prenda de arriba k (0 sudadera ... 5 traje)"""
    if k in(0,1,4):
        n='male_casualsuit02' if k==0 else 'male_casualsuit04';d,A=tela_(n);h=len(d);azul=np.array([42,84,150],'f');di=np.abs(d-azul).max(2)
        # lo impreso y los vivos de color salen: queda la tela lisa con sus arrugas
        L=d.mean(2);imp=nd.binary_dilation((d[...,0]>d[...,2]*.75)&(di>45),iterations=5)|nd.binary_dilation((di>40),iterations=3);W=nd.gaussian_filter((~imp).astype('f'),20)+1e-3;Lm=nd.gaussian_filter(L*(~imp),20)/W;q=np.where(imp,1,L/np.maximum(4,Lm))**(1.3 if k else .9);S=214*q*(.35+.65*A)*trama(h,'malla' if k==4 else 'punto');C=S[...,None]*np.ones(3,'f');T=np.zeros((h,h),'f');vivo=nd.gaussian_filter((imp&~((np.hypot(np.arange(h)[None]-1140*h/2048,np.arange(h)[:,None]-340*h/2048))<150)&~((np.hypot(np.arange(h)[None]-(1141 if k==0 else 1141)*h/2048,np.arange(h)[:,None]-340*h/2048))<150)).astype('f'),1.2)
        if k==0:C*=(1-.16*vivo)[...,None]
        elif k==1:
            C*=(1-.1*vivo)[...,None];cx,cy=1141,330;C,T=mezcla(C,T,(lambda q:(q[0]*(S/214)[...,None],q[1]*.97))(dibuja(h,lambda D,F:(D.ellipse((cx-100,cy-100,cx+100,cy+100),fill=(242,243,246,255)),D.polygon([(cx-32,cy-52),(cx+60,cy),(cx-32,cy+52)],fill=(30,33,44,255))))))
        else:
            C,T=C*(1-vivo[...,None])+BLANCO(S[...,None])*vivo[...,None],vivo.copy()
            def f(D,F):
                D.text((1141,340),'07',font=F(190),fill=(248,248,250,255),anchor='mm',stroke_width=10,stroke_fill=(24,26,36,255));D.text((1141,232),'VÓRTICE',font=F(44),fill=(248,248,250,255),anchor='mm');D.text((350,330),'07',font=F(420),fill=(248,248,250,255),anchor='mm',stroke_width=12,stroke_fill=(24,26,36,255));D.text((350,95),'VÓRTICE',font=F(64),fill=(248,248,250,255),anchor='mm')
                for x0,x1 in((20,96),(604,680),(858,924),(1356,1424)):D.rectangle((x0,390,x1,770),fill=(26,28,38,215))
            C,T=mezcla(C,T,(lambda q:(q[0]*(S/214)[...,None],q[1]))(dibuja(h,f)))
        M=mat_foto('tela',guarda(f't{k}',C,T),.62 if k==4 else .9,.15 if k==4 else .4,NOR(n),1);g=[pon(n,M,ARRIBA,.05 if k==0 else .015,2,suelta if k==0 else None)]
        if k==0:g+=capucha(M)
        return g
    if k==3:
        n='male_casualsuit03';d,A=tela_(n);h=len(d);y,x=np.mgrid[0:h,0:h].astype('f');S=205*(.35+.65*A)*trama(h,'sarga');C=S[...,None]*np.ones(3,'f');b=lambda u,p,w,o=0:(((u+o)%p)<w).astype('f')
        # cuadros en el sentido del hilo: bandas oscuras y una raya clara
        s=1-.52*b(x,120,60)-.0;s2=1-.52*b(y,120,60);C*=(s*s2)[...,None];r=np.maximum(b(x,120,5,-88),b(y,120,5,-88));C=C*(1-.75*r[...,None])+246*(S/205)[...,None]*.75*r[...,None];bo=nd.binary_dilation((d.min(2)>165)&(nd.uniform_filter(d.min(2),25)<130),iterations=2);T=np.maximum(r*.75,nd.gaussian_filter(bo.astype('f'),1));C=np.where(bo[...,None],np.maximum(d,200),C)
        M=mat_foto('tela',guarda('t3',C,T),.9,.35,NOR(n),1);return[pon(n,M,ARRIBA,.012,2)]
    if k==2:
        n='male_casualsuit05';d,A=tela_(n);h=len(d);L=d.mean(2);col=np.maximum(0,d[...,0]-d[...,1]);ray=nd.binary_closing(np.pad(nd.binary_dilation(col>18,iterations=7),40),iterations=30)[40:-40,40:-40];m=max(1,np.median(L[(~ray)&(L>40)]));S=205*np.clip(L/m,.25,1.6)**.9*(.45+.55*A)*trama(h,'sarga');C=S[...,None]*np.ones(3,'f');T=np.zeros((h,h),'f');sh=nd.gaussian_filter(ray.astype('f'),1)
        # camiseta blanca debajo; toda la tela de afuera lleva el color elegido
        C=C*(1-sh[...,None])+(236*(.4+.6*A)*trama(h))[...,None]*sh[...,None];T=np.maximum(T,sh)
        M=mat_foto('tela',guarda('t2',C,T),.72,.25,NOR(n),1);return[pon(n,M,lambda P:ARRIBA(P) and P[:,2].max()<=99,.01,2)]
    n='male_elegantsuit01';d,A=tela_(n);h=len(d);L=d.mean(2);m=np.median(L[(L>25)&(L<60)]);cla=nd.binary_dilation((L>85),iterations=2)|nd.binary_dilation(d.max(2)-d.min(2)>16,iterations=3);S=175*np.clip(L/m,.3,1.5)**1.1*trama(h,'sarga');T=nd.gaussian_filter(cla.astype('f'),.8);C=S[...,None]*(1-T[...,None])+d*1.02*T[...,None]
    M=mat_foto('tela',guarda('t5',C,T),.8,.2,None);return[pon(n,M,lambda P:True if CUERPO else ARRIBA(P),.004,1)]
CUERPO=0
def suelta(V,N):
    """la sudadera cae más ancha en el torso"""
    e=PE.eyec(PE._body(0))[0];w=smooth(-(N[:,2]-e[2]),1.9,3)*(np.abs(N[:,0])<1.9);c=np.array([0,V[np.abs(N[:,0])<1.2][:,1].mean()]);V[:,0]*=1+.09*w;V[:,1]=c[1]+(V[:,1]-c[1])*(1+.12*w);return V
def capucha(M):
    """capucha caída: sube junto al cuello, se dobla hacia afuera y cuelga detrás"""
    from people import Cuerpo
    e=PE.eyec(PE._body(0))[0];V0=PE.body(0);B=Cuerpo(dict(V0=V0,eye=e));n=96;A=np.linspace(0,2*pi,n,endpoint=False);b=(1-np.cos(A))/2;rg=np.random.default_rng(4);R0=B.ring(.05,-1.62,-1.02,n);out=np.stack([np.sin(A),-np.cos(A),0*A],1);rows=[]
    # perfil: (hacia afuera, hacia arriba) adelante y atrás
    F_=[(-.02,-.34),(-.03,-.1),(.0,.06),(.07,.12),(.15,.08),(.2,-.06),(.21,-.2),(.17,-.32),(.08,-.4)];D_=[(-.02,-.3),(-.05,.0),(.02,.24),(.2,.34),(.42,.26),(.58,.0),(.6,-.42),(.46,-.8),(.2,-.92)]
    for i in range(len(F_)):
        f,d=np.array(F_[i]),np.array(D_[i]);q=b[:,None]**1.35;p=f*(1-q)+d*q;w=.035*np.sin(A*7+i*.9)*np.sin(i/8*pi)*b+.02*np.sin(A*13+i*1.7)*np.sin(i/8*pi);pt=R0+out*(p[:,:1]+w[:,None]);pt[:,2]+=p[:,1]-.05*np.exp(-(A-0)**2/.02)-.05*np.exp(-(A-2*pi)**2/.02);rows.append(pt)
    bm=bmesh.new();u=bm.loops.layers.uv.new('esc');V=[[bm.verts.new(tuple(p)) for p in r] for r in rows]
    for i in range(len(V)-1):
        for j in range(n):
            q=bm.faces.new((V[i][j],V[i][(j+1)%n],V[i+1][(j+1)%n],V[i+1][j]));q.smooth=True
            for l,(a,c) in zip(q.loops,((j,i),(j+1,i),(j+1,i+1),(j,i+1))):l[u].uv=(.06+.2*a/n,.72+.018*c)
    o=bm_obj(bm,M);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.045;s.offset=-1;q=o.modifiers.new('u','SUBSURF');q.levels=q.render_levels=2;T=bpy.data.textures.new('t','CLOUDS');T.noise_scale=.45;d=o.modifiers.new('d','DISPLACE');d.texture=T;d.strength=.07;d.texture_coords='LOCAL';G=[o];cb=mat('#e6e4df',.8,bump=.3,bs=200);me=mat('#b9bcc2',.3,1)
    torso=[x for x in bpy.context.scene.objects if x.name.startswith('ropa')][-1];bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();te=torso.evaluated_get(dg)
    for sx in(-1,1):
        q=[]
        for x,z in((.14,-1.72),(.2,-1.95),(.19,-2.2),(.215,-2.44-.05*sx)):
            h=te.ray_cast(Vector((sx*x,B.cy-2.5,e[2]+z)),Vector((0,1,0)));q.append(tuple((h[1] if h[0] else Vector((sx*x,B.cy-.7,e[2]+z)))+Vector((0,-.05 if z<-1.8 else -.16,0))))
        G.append(tube(q,.02,cb,smooth=True));G.append(cyl(q[-1],tuple(Vector(q[-1])+Vector((0,0,-.11))),.026,me,.006))
    return G
def jeans():
    n='male_casualsuit04';d,A=tela_(n);C=(d*np.array([.78,.8,.86],'f'))*(.45+.55*A)[...,None]*trama(len(d),'sarga')[...,None];M=mat_foto('jean',guarda('j',C,np.ones(A.shape,'f')),.9,.15,NOR(n),1,0);return pon(n,M,ABAJO,.0,2)
def zapatos():
    n='shoes02';d,_=tela_(n);L=d.mean(2);C=(255*np.clip(.42+.62*(L/255)**.75,0,1))[...,None]*np.array([.93,.93,.92],'f');osc=nd.gaussian_filter((L<45).astype('f'),2);C=C*(1-.8*osc[...,None]);M=mat_foto('zap',guarda('z',C,np.ones(L.shape,'f')),.6,.05,None,1,0);return pon(n,M,lambda P:True,.02,2)
# ---- piel
REF='#f6cdb0'
@functools.lru_cache(None)
def foto_piel(f):
    d=lee('skins/'+('young_caucasian_male2/young_lightskinned_male_diffuse2.png','young_caucasian_female2/young_lightskinned_female_diffuse2.png')[f]);h=len(d);UV=base()[2];U=base()[3]['body'];F=base()[1]['body'];V=PE._body(f);e=PE.eyec(V)[0]
    # color medio de mejillas y frente -> el tono de referencia que se tiñe en el juego
    c=np.array([V[q].mean(0) for q in F]);ok=(c[:,1]<e[1]+.35)&(np.abs(c[:,0])<.75)&(c[:,2]>e[2]-.75)&(c[:,2]<e[2]+.55);P=np.array([np.mean([UV[i] for i in U[j]],0) for j in np.where(ok)[0]]);S=d[np.clip(((1-P[:,1])*h).astype(int),0,h-1),np.clip((P[:,0]*h).astype(int),0,h-1)];S=S[S.sum(1)>np.median(S.sum(1))];S=S[(S[:,0]-S[:,1])<np.percentile(S[:,0]-S[:,1],60)];m=np.median(S,0);print('piel',f,m);l=lambda x:(x/255)**2.2;C=l(d)*(l(np.array(SRGB(REF),'f'))/l(m));g=C.mean(2,keepdims=True);C=g+(C-g)*.95;p=f'{TMP}/piel{f}_{os.getpid()}.png';Image.fromarray((np.clip(C,0,1)**(1/2.2)*255).round().astype('uint8')).save(p);return p
def piel(f=0,uv='esc'):
    M,t,B=nodes('skin');L=t.links.new;N=t.nodes.new;I=B.inputs
    def at_(n):a=N('ShaderNodeAttribute');a.attribute_name=n;return a.outputs['Fac']
    def mix_(k,a,b,mode='MIX'):
        m=N('ShaderNodeMix');m.data_type='RGBA';m.blend_type=mode;L(k,m.inputs[0]) if hasattr(k,'links') else setattr(m.inputs[0],'default_value',k)
        for s,v in((6,a),(7,b)):
            if hasattr(v,'links'):L(v,m.inputs[s])
            else:m.inputs[s].default_value=hx(v)
        return m.outputs[2]
    u=N('ShaderNodeUVMap');u.uv_map=uv;x=N('ShaderNodeTexImage');x.image=bpy.data.images.load(foto_piel(f),check_existing=True);L(u.outputs[0],x.inputs[0]);co=N('ShaderNodeTexCoord')
    n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=5;n.inputs['Detail'].default_value=8;L(co.outputs['Object'],n.inputs['Vector']);s=mix_(n.outputs[0],'#eec9b2','#e2b69c');c=mix_(at_('sc'),x.outputs[0],s);c=mix_(at_('in'),c,'#4a1016');L(c,I['Base Color']);I['Subsurface Weight'].default_value=.22;I['Subsurface Radius'].default_value=(1,.35,.2);I['Subsurface Scale'].default_value=.06;I['Specular IOR Level'].default_value=.42
    r=N('ShaderNodeMapRange');r.inputs['To Min'].default_value=.5;r.inputs['To Max'].default_value=.34;L(at_('lip'),r.inputs[0]);L(r.outputs[0],I['Roughness']);g=N('ShaderNodeRGBToBW');L(x.outputs[0],g.inputs[0]);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.3;b.inputs['Distance'].default_value=.012;L(g.outputs[0],b.inputs['Height']);v=N('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=60;L(co.outputs['Object'],v.inputs['Vector']);w=N('ShaderNodeBump');w.inputs['Strength'].default_value=.12;w.inputs['Distance'].default_value=.004;L(v.outputs[0],w.inputs['Height']);L(b.outputs[0],w.inputs['Normal']);L(w.outputs[0],I['Normal']);return M
def cuero_cabelludo(V0,e):
    """1 donde la foto trae pelo rapado pintado: ahí va piel lisa (el pelo lo pone cada peinado)"""
    P=dict(V0=V0,eye=e);s=Skull(P);return np.clip((V0[:,2]-s.line(s.az(V0))+.12)/.12,0,1)*(V0[:,2]>e[2]-.9)
def ojos(f,V,color='brown'):
    """globo con iris de foto, puesto en el lugar de los ojos del cuerpo f"""
    P,F,UV,U=prenda('eyes/high-poly');g=grupos('eyes/high-poly');O=[];M,t,B=nodes('ojo_');x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(f'{MA}/eyes/materials/{color}_eye.png');u=t.nodes.new('ShaderNodeUVMap');u.uv_map='esc';t.links.new(u.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.12;Q0=PE._body(0);BF=base()[1]
    for s in'lr':
        ids=sorted({i for q in BF[f'helper-{s}-eye'] for i in q});a,b=Q0[ids],V[ids];ca,cb=(a.max(0)+a.min(0))/2,(b.max(0)+b.min(0))/2;k=(b.max(0)-b.min(0)).max()/(a.max(0)-a.min(0)).max();L=[]
        for j in set(g):
            if (g==j).sum()>200 and (P[g==j][:,0].mean()>0)==(ca[0]>0):L.append((P[g==j][:,1].min(),j))
        j=max(L)[1];K=[i for i,q in enumerate(F) if g[q[0]]==j];ii=sorted({a_ for i in K for a_ in F[i]});ix={a_:b_ for b_,a_ in enumerate(ii)};W=cb+(P[ii]-ca)*k;me=bpy.data.meshes.new('ojo');me.from_pydata([tuple(p) for p in W],[],[[ix[a_] for a_ in F[i]] for i in K]);l=me.uv_layers.new(name='esc');z=0
        for i in K:
            for a_ in U[i]:l.data[z].uv=UV[a_];z+=1
        for p in me.polygons:p.use_smooth=True
        o=bpy.data.objects.new('ojo',me);bpy.context.scene.collection.objects.link(o);me.materials.append(M);O.append(o)
    return O
