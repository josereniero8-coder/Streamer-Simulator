# uso: python calle_arma.py salida  (después de calle.py salida hornea) -> salida/m/calle.glb, y calle-l, calle-<textura>, cielo-<nombre>.webp y calle.json en ../../3d
# Mapa de luz en grises, 2 x 3 cuadros: cielo, sol de mañana, de tarde, de atardecer y faroles (raíz cuadrada, tope LT).
import sys,os,json,struct,math,glob
import numpy as np
from PIL import Image,ImageFilter
OUT=sys.argv[1];EX=os.environ['EX']+'/ph/';D=os.path.dirname(os.path.abspath(__file__))+'/../../3d/';QUE=sys.argv[2] if len(sys.argv)>2 else 'mlts'
LT=[1.2,3.6,3.6,3.6,6.] # tope de cada luz
cod=lambda a,i:np.clip(np.sqrt(np.maximum(a,0)/LT[i]),0,1)
if 'l' in QUE:
    L=[np.load(f'{OUT}/l{k}.npy') for k in range(5)];H=1024;W=2048;A=np.zeros((H*3,W*2),np.uint8)
    for i,a in enumerate(L):print('luz',i,[round(float(np.percentile(a[:980],p)),3) for p in(5,50,95,99.5)]);A[(i//2)*H:(i//2+1)*H,(i%2)*W:(i%2+1)*W]=(cod(a[:H],i)*255+.5).astype(np.uint8)
    q=Image.fromarray(A[H*2:,:W]);[q:=q.filter(ImageFilter.MedianFilter(5)) for _ in(0,1)];A[H*2:,:W]=np.array(q) # fuera los puntitos sueltos de la luz de los faroles
    im=Image.fromarray(A);im.save(D+'calle-l.webp',quality=82,method=6);im.resize((W,H*3//2),Image.LANCZOS).save(D+'calle-lb.webp',quality=80,method=6)
if 'm' in QUE:
    blob=bytearray();V=[];AC=[];MS=[];MT=[]
    def acc(a,ct,ty,mm=0,tg=34962,norm=0):
        while len(blob)%4:blob.append(0)
        V.append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes,target=tg));blob.extend(a.tobytes());d=dict(bufferView=len(V)-1,componentType=ct,count=len(a),type=ty)
        if mm:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if norm:d['normalized']=True
        AC.append(d);return len(AC)-1
    def malla(n,p,nr,f,uv=None,lm=None,c=None,la=None):
        u=np.unique(f);r=np.zeros(len(p),np.int64);r[u]=np.arange(len(u));g=lambda a:a[u];p=g(p)
        at=dict(POSITION=acc(np.stack([p[:,0],p[:,2],-p[:,1]],1).astype(np.float32),5126,'VEC3',1))
        if nr is not None:q=g(nr);at['NORMAL']=acc(np.stack([q[:,0],q[:,2],-q[:,1]],1).astype(np.float32),5126,'VEC3')
        if uv is not None:
            uv=np.array(uv,np.float32)
            if n not in('z_vid','z_lejos'):uv[:,1]=1-uv[:,1] # glTF cuenta desde arriba
            at['TEXCOORD_0']=acc(g(uv).astype(np.float32),5126,'VEC2')
        if lm is not None:at['TEXCOORD_1']=acc(np.clip(g(lm),0,1).astype(np.float32),5126,'VEC2')
        for k,a in(('COLOR_0',c),('COLOR_1',la)):
            if a is not None:at[k]=acc((g(a)*255+.5).astype(np.uint8),5121,'VEC4',norm=1)
        MT.append(dict(name=n));MS.append(dict(name=n,primitives=[dict(attributes=at,indices=acc(r[f].astype(np.uint32).ravel(),5125,'SCALAR',tg=34963),material=len(MT)-1)]));print(n,len(f),len(u))
    kc=lambda c:np.clip(np.sqrt(np.maximum(c,0)/10),0,1)
    q=np.load(OUT+'/p.npz');N=list(q['N']);F=q['f'];fn=np.cross(q['p'][F[:,1]]-q['p'][F[:,0]],q['p'][F[:,2]]-q['p'][F[:,0]]);nr=np.zeros_like(q['p'])
    for i in range(3):nr[F[:,i]]=fn/np.maximum(1e-9,np.linalg.norm(fn,axis=1,keepdims=True))
    c=kc(q['c']);c[:,3]=0
    for i,n in enumerate(N):malla('p_'+n,q['p'],None,F[q['m']==i],q['u'],q['l'],c)
    z=np.load(OUT+'/z.npz');N=list(z['N']);F=z['f'];v=[np.load(f'{OUT}/v{k}.npy') for k in range(5)];iv=np.unique(F[(z['m']==N.index('ver'))&(z['n'][F[:,0],2]>.9)][:,0])
    # arriba del cordón: el borde que queda bajo la vereda toma la luz del borde de afuera
    for q in v:
        for b in iv:q[b:b+4]=q[b:b+4].max()
    la=np.stack([cod(v[i],i) for i in(0,1,2,3)],1);nr=z['n'];c=z['c'];cc=kc(c);cc[:,3]=np.where(c[:,3]>.5,1,cod(v[4],4)*.94)
    tr={'tr1':'tr1','tr2':'tr2','obj':'obj','ver':'ver','vid':'vid','lejos':'lejos','auto':'auto'};G={}
    for i,n in enumerate(N):G.setdefault(tr.get(n,'liso'),[]).append(F[z['m']==i])
    for n,f in G.items():
        k=np.vstack(f);C=cc
        if n=='vid':C=np.clip(c,0,1).copy();C[:,3]=cc[:,3]
        if n=='lejos':C=np.clip(c,0,1)
        # por zonas, para no dibujar lo que la ventana no deja ver: esquina, los dos lados de la calle y tres tramos de avenida
        m=z['p'][k].mean(1);zo=np.where(m[:,0]>-19.7,np.where(m[:,1]>9.5,1,np.where(m[:,1]<-16.5,2,0)),np.where(m[:,0]>-46,3,np.where(m[:,0]>-85,4,5))) if n!='lejos' else np.zeros(len(k),int)
        for i in np.unique(zo):malla(f'z_{n}{i or ""}',z['p'],nr if n in('auto','vid','lejos') else None,k[zo==i],None if n in('liso','auto') else z['u'],None,C,None if n=='lejos' else la)
    # árboles: tronco y hojas, con normales de copa redonda para que la luz sea pareja
    for t in('t0','l0','t1','l1'):
        d=json.load(open(os.environ['ARB']+f'/{t}.json'));H=max(d['l']['p'][1::3])
        for k in'bl':
            p=np.array(d[k]['p']).reshape(-1,3)/H;p=np.stack([p[:,0],-p[:,2],p[:,1]],1);n=np.array(d[k]['n']).reshape(-1,3);n=np.stack([n[:,0],-n[:,2],n[:,1]],1)
            if k=='l':m=p-[0,0,.6];m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-6;n=n*.45*np.sign((n*m).sum(1,keepdims=True)+1e-6)+m;n/=np.linalg.norm(n,axis=1,keepdims=True)
            malla(f'a_{t}{k}',p,n,np.array(d[k]['i']).reshape(-1,3),np.array(d[k]['u']).reshape(-1,2))
    j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(MS))))],nodes=[dict(mesh=i,name=m['name']) for i,m in enumerate(MS)],meshes=MS,materials=MT,accessors=AC,bufferViews=V,buffers=[dict(byteLength=len(blob))])).encode();j+=b' '*(-len(j)%4);blob+=b'\0'*(-len(blob)%4)
    os.makedirs(OUT+'/m',exist_ok=True);open(OUT+'/m/calle.glb','wb').write(struct.pack('<III',0x46546C67,2,20+len(j)+8+len(blob))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(blob),0x004E4942)+blob)
    o=json.load(open(OUT+'/calle0.json'));json.dump(o,open(D+'calle.json','w'),separators=(',',':'))
if 't' in QUE:
    T=lambda n:glob.glob(EX+f'polyhaven-textures-*/{n}/1k/{n}_diff_1k.jpg')[0];FA=EX+'polyhaven-models-architecture/modular_urban_apartments_facade/1k/textures/*'
    TF=lambda n:[f for f in glob.glob(FA) if n in f and 'diff' in f][0];LE=EX+'../a/dgreenheck-ez-tree-1.1.0/package/src/lib/assets/'
    for k,(f,s,q) in dict(lad=(T('red_brick'),1024,88),cla=(T('brick_wall_09'),1024,88),yeso=(T('plastered_wall'),512,88),asf=(T('asphalt_04'),1024,68),ver=(T('concrete_pavement'),1024,72),bit=(T('bitumen'),512,80),tr1=(TF('trim_01'),1024,86),tr2=(TF('trim_02'),1024,86),obj=(TF('objects'),1024,86),tro=(LE+'bark/oak_color_1k.jpg',512,66)).items():Image.open(f).convert('RGB').resize((s,s),Image.LANCZOS).save(D+f'calle-{k}.webp',quality=q,method=6)
    for k,n in((0,'ash'),(1,'oak')):
        im=Image.open(LE+f'leaves/{n}_color.png').convert('RGBA').resize((512,512),Image.LANCZOS);a=np.array(im).astype(np.float32);b=a.copy();w=a[...,3:]/255
        # el color de la hoja se extiende fuera del borde, para que no salga un filo claro
        c=a[...,:3]*w;
        for r in(2,6,18,60):
            B=lambda x:np.array(Image.fromarray(np.uint8(np.clip(x,0,255))).filter(ImageFilter.BoxBlur(r))).astype(np.float32)
            cb,wb=B(c),B(np.repeat(w*255,3,2))[...,:1]/255;m=(w<.5)&(wb>.02)&(b[...,3:]<128)&(b[...,3:]!=-1);b[...,:3]=np.where(m&(b[...,3:]>=0),cb/np.maximum(wb,.02),b[...,:3]);b[...,3:]=np.where(m,-1,b[...,3:])
        b[...,3]=a[...,3];Image.fromarray(np.uint8(np.clip(b,0,255))).save(D+f'calle-ho{k}.webp',quality=78,method=6,exact=True)
if 's' in QUE:
    import bpy
    S=[('0','kloofendal_38d_partly_cloudy',(-1,.62,.10),1),('1','kloppenheim_06',(-1,.42,-.42),1),('2','belfast_sunset',(-1,.215,.12),1),('3','qwantani_night',None,1),('n','kloofendal_overcast',None,1),('t','overcast_soil',None,1)];ho=[]
    for k,n,d,_ in S:
        f=glob.glob(EX+f'polyhaven-hdris-*/{n}_puresky/*2k.hdr')[0];i=bpy.data.images.load(f);w,h=i.size;a=np.array(i.pixels[:],np.float32).reshape(h,w,4)[...,:3];Y=a@[.21,.72,.07]
        # dónde está el sol en la foto
        b=np.array(Image.fromarray(np.minimum(Y,Y.max()*.9).astype(np.float32)).resize((512,256),Image.BOX));b[:128]=0;v,u=np.unravel_index(b.argmax(),b.shape);es=((v+.5)/256-.5)*180;us=(u+.5)/512
        W,H=2048,560;uu=(np.arange(W)+.5)/W;el=-3+93*((np.arange(H)+.5)/H)**1.25 # más detalle cerca del horizonte
        if d:e1=math.degrees(math.atan2(d[1],math.hypot(d[0],d[2])));az=math.atan2(d[2],d[0])/2/math.pi+.0;e=np.interp(el,[-3,0,e1,90],[-3,0,max(.6*e1,es),90]);u0=us
        else:e=el;az=.5;u0=us+(.31 if k!='3' else .4)
        # u del juego = atan2(z,x)/2pi; en la foto el azimut crece igual
        su=((uu-az+u0)%1)*w-.5;sv=(e/180+.5)*h-.5;x0=np.floor(su).astype(int);y0=np.clip(np.floor(sv).astype(int),h//2,h-2);fx=(su-x0)[None,:,None];fy=np.clip(sv-y0,0,1)[:,None,None]
        g=lambda y,x:a[y][:,x%w];c=(g(y0,x0)*(1-fx)+g(y0,x0+1)*fx)*(1-fy)+(g(y0+1,x0)*(1-fx)+g(y0+1,x0+1)*fx)*fy
        lo=c[40:260,:];m=np.median(lo@[.21,.72,.07]);c=c/m*.5;c=np.where(c<.6,c,.6+(1-np.exp(-(c-.6)*.9))*.5);c=np.clip(c/1.1,0,1);print(k,n,'sol en la foto',round(es,1),round(us,3),'medio',c.mean((0,1)).round(3))
        s=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055);im=Image.fromarray(np.uint8(s[::-1]*255+.5));im.save(D+f'cielo-{k}.webp',quality=84,method=6);ho.append(im)
    o=Image.new('RGB',(2048,560*3));[o.paste(m.resize((1024,280)),((i%2)*1024,i//2*560)) for i,m in enumerate(ho)];o.save(OUT+'/cielos.png')
