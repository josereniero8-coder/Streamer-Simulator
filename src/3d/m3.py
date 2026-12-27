# Equipos rediseñados: gabinetes, teclados, mouse, audífonos, micrófonos, cámaras y sillas. Relieves finos con baldosas dibujadas que glb.py hornea como mapa de normales
from kit import *
import kit,m1
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
TMP=os.environ.get('TMP_EQ','/tmp/eq');os.makedirs(TMP,exist_ok=True)
FT=os.environ.get('LETRA','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf');RB=os.environ.get('RUBIK',FT)
fnt=lambda s,f=None:ImageFont.truetype(f or RB,int(s))
# ---- baldosas de relieve (se repiten cada 1 en la uv)
def _tile(k,N=256):
    p=f'{TMP}/b-{k}.png'
    if os.path.exists(p):return p
    y,x=np.mgrid[0:N,0:N]/N;s=np.sin;t=2*pi
    if k=='malla': # chapa perforada al tresbolillo
        d=np.minimum.reduce([np.hypot((x-a+.5)%1-.5,((y-b+.5)%1-.5)*1.73/1.73) for a,b in((.25,.25),(.75,.75),(.25+.5,.25-1),(.25,.75+.5))]);h=np.clip((d-.17)/.05,0,1)
    elif k=='tejido': # alambre tejido
        u,v=x*2,y*2;a=np.abs((u%1)-.5)*2;b=np.abs((v%1)-.5)*2;W=np.where((np.floor(u)+np.floor(v))%2==0,1,.72);h1=np.sqrt(np.clip(1-(a/.62)**2,0,1))*np.where((np.floor(u)+np.round(v))%2==0,1,.7);h2=np.sqrt(np.clip(1-(b/.62)**2,0,1))*np.where((np.round(u)+np.floor(v))%2==0,.7,1);h=np.maximum(h1,h2)
    elif k=='molet':h=np.clip(.5+.5*np.minimum(np.abs(((x+y)*4)%1-.5),np.abs(((x-y)*4)%1-.5))*4-.4,0,1)
    elif k=='ribs':h=np.clip((.5-np.abs(x*4%1-.5))*5-.4,0,1)
    else:
        r=np.random.default_rng(3);F=np.fft.fft2(r.normal(0,1,(N,N)));fx=np.fft.fftfreq(N)*N;q=np.hypot(*np.meshgrid(fx,fx))
        if k=='cuero':
            P=r.random((420,2));d=np.sort(np.stack([np.hypot((x-a+.5)%1-.5,(y-b+.5)%1-.5) for a,b in P]),0)[:2];h=np.clip((d[1]-d[0])*42,0,1)**.6
        elif k=='espuma':h=np.fft.ifft2(F*np.exp(-((q-34)/14)**2)).real;h=np.clip(.55+h/h.std()*.33,0,1)
        else:h=np.fft.ifft2(F*np.exp(-((q-70)/40)**2)).real;h=np.clip(.5+h/h.std()*.2,0,1)
    Image.fromarray((h*255).astype('uint8')).save(p);return p
def TI(k,c,r=.5,m=0,rep=1,osc=.75,rel=1,c2=None,obj=None):
    """material con baldosa: osc cuánto oscurece el hueco, rel relieve. obj: escala si va por posición y no por uv"""
    key=('ti',k,c,r,m,rep,osc,rel,c2,obj)
    if key in kit._m:return kit._m[key]
    M,t,B=nodes('ti');N=t.nodes.new;L=t.links.new;ti=N('ShaderNodeTexImage');ti.image=bpy.data.images.load(_tile(k),check_existing=True);ti.image.colorspace_settings.name='Non-Color';mp=N('ShaderNodeMapping')
    if obj:co=N('ShaderNodeTexCoord');L(co.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=[obj]*3;ti.projection='BOX';ti.projection_blend=.3
    else:u=N('ShaderNodeUVMap');u.uv_map='esc';L(u.outputs[0],mp.inputs[0]);mp.inputs['Scale'].default_value=[rep]*3
    L(mp.outputs[0],ti.inputs[0]);x=N('ShaderNodeMix');x.data_type='RGBA';C=hx(c);D=hx(c2) if c2 else [v*(1-osc) for v in C[:3]]+[1];x.inputs[6].default_value=D;x.inputs[7].default_value=C;L(ti.outputs[0],x.inputs[0]);L(x.outputs[2],B.inputs['Base Color']);B.inputs['Roughness'].default_value=r;B.inputs['Metallic'].default_value=m
    b=N('ShaderNodeBump');b.inputs['Strength'].default_value=min(1,rel);b.inputs['Distance'].default_value=.012*rel;L(ti.outputs[0],b.inputs['Height']);L(b.outputs[0],B.inputs['Normal']);kit._m[key]=M;return M
def cuero(c,r=.48,e=.55):return TI('cuero',c,r,0,osc=.28,rel=.8 if e<1 else .55,obj=e)
def plas(c,r=.55,m=0):return TI('grano',c,r,m,osc=.05,rel=.18,obj=1.6)
def IMG(im,nm,r=.5,m=0,em=None,e=0):
    """dibujo pegado con la uv 'esc'; em: dibujo que brilla"""
    p=f'{TMP}/{nm}.png';im.convert('RGB').save(p);M,t,B=nodes('img');N=t.nodes.new;L=t.links.new;u=N('ShaderNodeUVMap');u.uv_map='esc'
    def ti(q):
        i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(q,check_existing=False);i.extension='EXTEND';L(u.outputs[0],i.inputs[0]);return i
    L(ti(p).outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=r;B.inputs['Metallic'].default_value=m
    if em is not None:q=f'{TMP}/{nm}-e.png';em.convert('RGB').save(q);L(ti(q).outputs[0],B.inputs['Emission Color']);B.inputs['Emission Strength'].default_value=e or 1
    return M
# ---- superficies
def red(P,ma,cyc=True,uv=(1,1),tapa=(0,0),fl=0):
    """malla por secciones P[i][j]; cyc: cada sección se cierra; uv: repeticiones; tapa: cierra puntas"""
    bm=bmesh.new();u=bm.loops.layers.uv.new('esc');V=[[bm.verts.new(tuple(p)) for p in r] for r in P];n=len(V[0]);m=len(V);K=n if cyc else n-1
    for i in range(m-1):
        for j in range(K):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            if fl:q=q[::-1]
            f=bm.faces.new([V[a][b%n] for a,b in q])
            for l,(a,b) in zip(f.loops,q):l[u].uv=(b/K*uv[0],a/(m-1)*uv[1])
    for c,r in zip(tapa,(V[0],V[-1])):
        if c:bm.faces.new(r if (r is V[-1])^bool(fl) else r[::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if any(tapa) else None;return bm_obj(bm,ma)
def torno(prof,ma,p=(0,0,0),rot=(0,0,0),n=40,paso=None,sy=1):
    """revolución con uv pareja: una baldosa cada 'paso'"""
    pr=np.array(prof,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))];rm=pr[:,0].max();ps=paso or 1;NU=max(1,round(2*pi*rm/ps));bm=bmesh.new();u=bm.loops.layers.uv.new('esc');V=[[bm.verts.new((r*math.cos(j/n*2*pi),r*math.sin(j/n*2*pi)*sy,z)) for j in range(n)] for r,z in pr]
    for i in range(len(pr)-1):
        for j in range(n):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            try:f=bm.faces.new([V[a][b%n] for a,b in q])
            except ValueError:continue
            for l,(a,b) in zip(f.loops,q):l[u].uv=(b/n*NU,s[a]/ps)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    with at(p,rot):return bm_obj(bm,ma)
def plac(cx,cz,w,h,y,ma,eje='y'):
    """rectángulo con dibujo, mirando a -y (o hacia arriba con eje z)"""
    bm=bmesh.new();u=bm.loops.layers.uv.new('esc');V=[bm.verts.new((cx+a*w/2,y,cz+b*h/2) if eje=='y' else (cx+a*w/2,cz+b*h/2,y)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];f=bm.faces.new(V)
    for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[u].uv=q
    return bm_obj(bm,ma)
def luz(p,e,c=(1,1,1),r=.4):l=bpy.data.lights.new('p','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);bpy.context.scene.collection.objects.link(o);o.parent=PAR[0];o.location=p
def cabl(pts,r,c='#0e0f11'):return tube(pts,r,mat(c,.65),smooth=True)
def tornillo(p,r=.05,eje=(0,-1,0)):q=tuple(a+b*.03 for a,b in zip(p,eje));cyl(p,q,r,mat('#2b2d32',.35,.9),0)
# ===== GABINETES =====
def placa(bl):
    """dibujo de la placa base: pistas, chips, ranuras y letras"""
    N=1024;r=random.Random(4);c0,c1,c2=((22,24,29),(33,36,43),(70,74,84)) if not bl else ((205,208,213),(188,192,199),(140,145,154));a=Image.new('RGB',(N,N),c0);D=ImageDraw.Draw(a)
    for _ in range(420):
        x,y=r.randrange(N),r.randrange(N);L=r.randrange(30,190);dx,dy=r.choice(((1,0),(0,1),(.7,.7),(.7,-.7)));D.line((x,y,x+dx*L,y+dy*L),fill=c1,width=r.choice((2,2,3)))
    for _ in range(520):x,y=r.randrange(N),r.randrange(N);w,h=r.choice(((10,5),(5,10),(14,7)));D.rectangle((x,y,x+w,y+h),fill=r.choice(((116,96,70),(40,42,48),(150,152,156),(90,78,62))))
    for _ in range(26):x,y=r.randrange(60,N-60),r.randrange(60,N-60);w=r.choice((26,38,54));D.rectangle((x,y,x+w,y+w*.8),fill=(18,19,22));D.rectangle((x+3,y+3,x+w-3,y+w*.8-3),fill=(30,31,35))
    for y in(560,760,900):D.rectangle((120,y,760,y+30),fill=(12,13,15));D.line((130,y+15,750,y+15),fill=(120,104,60),width=4)
    D.text((800,660),'GAMING PRO',font=fnt(30),fill=c2);return a
def gab(n):
    W,H,D=[0,4.3,4.5,4.6][n],[0,4.5,4.6,4.5][n],2.1 if n<3 else 2.9;bl=n==2;cu=plas(['','#1a1b1e','#e9ebee','#17181b'][n],.5 if not bl else .42,.35 if not bl else .1);ins=plas('#101114' if not bl else '#cfd2d7',.6,.2);neg=mat('#0a0b0c',.75);al=mat('#8f949d',.35,.95);zb=.12;zt=H+.12
    rej=TI('malla','#24262b' if not bl else '#eef0f2',.5,.5 if not bl else .1,osc=.93,rel=1,obj=1/.24,c2='#050506')
    # chasis: bandeja trasera, piso, techo con rejilla, pata a pata
    box((0,D/2-.04,H/2+zb),(W,.08,H),cu,.02);box((0,0,zb+.05),(W,D,.1),cu,.03);box((0,0,zt-.05),(W,D,.1),cu,.04);box((.1,.05,zt+.005),(W-.9,D-.5,.02),rej,0)
    for x in(-W/2+.5,W/2-.5):box((x,0,.05),(.5,D-.2,.12),mat('#0b0c0d',.8),.03)
    # frente: a la derecha, como en una PC de verdad vista por el vidrio
    if n==1:
        box((W/2-.09,0,H/2+zb),(.16,D,H),cu,.03);box((W/2+.0,0,H/2+zb+.05),(.03,D-.3,H-.55),rej,0);box((-W/2+.04,0,H/2+zb),(.08,D,H),cu,.02)
        for y in(-.5,.5):box((W/2+.012,y,H/2+zb+.05),(.03,.03,H-.55),cu,0)
    else:
        box((-W/2+.04,0,H/2+zb),(.08,D,H),cu,.02);box((W/2-.02,0,H/2+zb),(.035,D-.08,H-.2),glass('#dfe3ea'),.01)
        if n==2:box((W/2-.05,-D/2+.05,H/2+zb),(.07,.07,H),cu,.02)
    # botón, usb y luz arriba
    x=W/2-.55;cyl((x,-D/2+.3,zt),(x,-D/2+.3,zt+.025),.09,al,0);ring((x,-D/2+.3,zt+.02),.1,.012,mat('#dff3ff',.3,e=4),rot=(0,0,0))
    for i in range(2):box((x-.35-i*.3,-D/2+.3,zt+.004),(.2,.09,.012),mat('#123a8a' if i else '#0c0d0f',.4),0);box((x-.35-i*.3,-D/2+.3,zt+.008),(.24,.13,.008),al,0)
    # bandeja con pasacables, placa base
    y0=D/2-.09;box((0,y0,H/2+zb),(W-.14,.03,H-.2),ins,0);mx,mz=-.55 if n<3 else -.62,2.92;ms=2.3
    for z in(3.7,2.9,2.1):poly(rr(.16,.6,.08),.03,neg,(mx+ms/2+.2,y0-.02,z),bev=0)
    box((mx,y0-.09,mz),(ms,.04,ms),mat('#15161a' if not bl else '#c9ccd2',.5),0);plac(mx,mz,ms,ms,y0-.114,IMG(placa(bl),f'placa{n}',.45,.1))
    dis=mat('#2a2c32' if not bl else '#dfe2e6',.38,.8 if not bl else .4);yb=y0-.12
    box((mx-ms/2+.2,yb-.2,mz+.62),(.36,.42,1.05),dis,.04);text('AXON',.13,(mx-ms/2+.2,yb-.415,mz+.62),mat('#8f949d',.4),rot=(90,90,0),d=.002)
    for i in range(7):box((mx-ms/2+.5,yb-.14,mz+.28+i*.13),(.2,.26,.07),dis,0)
    for i in range(7):box((mx-.5+i*.13,yb-.14,mz+ms/2-.14),(.07,.26,.2),dis,0)
    box((mx+.35,yb-.05,mz-.88),(.62,.08,.42),dis,.03);box((mx-.1,yb-.05,mz-.35),(1.2,.07,.2),dis,.02);box((mx-.1,yb-.05,mz-.75+.02),(.7,.06,.16),dis,.02)
    # memoria con luz difusa
    for i in range(4 if n>1 else 2):
        x=mx+.52+i*.14*(1 if n>1 else 2);box((x,yb-.2,mz+.42),(.05,.36,1.3),mat('#1c1d21' if not bl else '#eceef0',.4,.6),0);box((x,yb-.4,mz+.42),(.055,.06,1.26),mat(['#ff4fa3','#8f7bff','#45c8ff','#45ffd0'][i] if n>1 else '#33363d',.35,e=2.6 if n>1 else 0),0)
    cx,cz=mx-.02,mz+.42
    # gráfica: carcasa con canto biselado, placa trasera, logo con luz y ventiladores hacia abajo
    gz=mz-.62;gl=2.75;gx=mx-ms/2+.05+gl/2;gy=yb-.72;gc=mat('#1b1c20' if not bl else '#e8eaed',.42,.5 if not bl else .15);box((gx,gy,gz),(gl,1.2,.36),gc,.07);box((gx,gy,gz+.2),(gl-.04,1.18,.03),mat('#2c2e34' if not bl else '#f3f4f6',.33,.85 if not bl else .3),0)
    for i in range(6):box((gx+gl/2-.3-i*.13,gy,gz+.217),(.06,.8,.008),neg,0)
    box((gx,gy-.6,gz+.05),(gl-.5,.03,.05),mat(['','#7bd35a','#58c8ff','#ff5ab0'][n],.3,e=2.2),0);text('NEXIRA',.16,(gx-.62,gy-.612,gz-.11),mat('#f2f4f7' if not bl else '#4c525c',.4,e=.5),d=.002);text('RT 90' if n>1 else 'RT 60',.1,(gx+.85,gy-.612,gz-.1),mat('#9aa0aa',.4),d=.002)
    for i in range(3 if n>1 else 2):cyl((gx-.9+i*.9,gy,gz-.18),(gx-.9+i*.9,gy,gz-.2),.4,neg,0);ring((gx-.9+i*.9,gy,gz-.2),.41,.02,al,rot=(0,0,0))
    box((gx-gl/2-.02,gy+.05,gz),(.03,1.2,.4),al,0);[tube([(gx+.95+d,gy-.45,gz+.2),(gx+.98+d,gy-.42,gz+.55),(gx+1.05+d,gy+.1,gz+.75),(mx+ms/2+.22,y0-.02,gz+.62)],.028,mat('#141518' if not bl else '#f0f1f3',.7),smooth=True) for d in(-.09,-.03,.03,.09)]
    # cable principal trenzado
    for i in range(5):tube([(mx+ms/2-.08,yb-.08,mz+.1+i*.07),(mx+ms/2+.08,yb-.3,mz+.1+i*.07),(mx+ms/2+.2,y0-.0,mz+.08+i*.07)],.028,mat('#17181b' if not bl else '#f0f1f3',.7),smooth=True)
    # cubierta de la fuente
    if n<3:
        cb=plas('#17181b' if not bl else '#e3e6e9',.5,.3 if not bl else .1);box((0,.0,.68),(W-.2,D-.16,.95),cb,.03);box((-.9,-.1,1.162),(1.6,D-.7,.012),rej,0);text('VOLTA 850W',.15,(-1.15,-D/2+.075,.68),mat('#9aa0aa' if not bl else '#6b717b',.45),d=.002);poly(rr(.9,.32,.05,x=1.15,z=.68),.012,rej,(0,-D/2+.075,0),bev=0)
    else:box((0,.0,.3),(W-.2,D-.16,.18),ins,.02)
    va=mat('#1a1b1f' if not bl else '#eef0f2',.45);asp=mat('#3a3e47' if not bl else '#fbfbfc',.4)
    def vent(p,r,led,rot=(90,0,0),ry=None):
        fan(p,r,va,asp,va,rot=rot,d=.24,noblade=True,led=mat(led,.3,e=2.4))
        x,y,z=p
        if ry is None:m1.FANS.append((x,y-.13,z,r))
        else:m1.FANS.append((x+.13 if ry==1 else x,y,z+(.13 if ry==2 else 0),r,ry))
    LU=['#ff4fa3','#8f7bff','#45c8ff']
    if n==1:
        # disipador de torre con tubos de cobre y su ventilador
        for i in range(16):box((cx,yb-.62,cz-.55+i*.075),(.62,1.0,.012),mat('#c3c7ce',.3,1),0)
        for y in(-.95,-.75,-.5,-.3):cyl((cx,yb+y,cz-.62),(cx,yb+y,cz+.63),.035,mat('#b8714a',.28,1),0)
        box((cx,yb-.62,cz+.61),(.64,1.02,.03),mat('#1a1b1f',.4,.6),0);text('BRISA',.12,(cx,yb-1.135,cz+.0),mat('#dfe2e7',.4),rot=(90,90,0),d=.002);fan((cx+.44,yb-.62,cz),.5,va,asp,va,rot=(0,90,0),d=.2);fan((-W/2+.24,yb-.75,3.75),.5,va,asp,va,rot=(0,90,0),d=.2);[fan((W/2-.32,0,1.75+i*1.12),.52,va,asp,va,rot=(0,90,0),d=.2) for i in range(3)]
    else:
        # refrigeración líquida: bomba con pantalla, mangueras y radiador arriba
        cyl((cx,yb+.02,cz),(cx,yb-.42,cz),.42,va,.05);cyl((cx,yb-.42,cz),(cx,yb-.44,cz),.38,mat('#05060a',.08,coat=1),0);ring((cx,yb-.435,cz),.39,.022,mat('#bfe9ff',.3,e=3),rot=(90,0,0));text('38°',.27,(cx,yb-.447,cz-.02),mat('#f2fbff',.3,e=2.2),d=.002);text('CPU',.08,(cx,yb-.447,cz-.2),mat('#7fd6ff',.3,e=2),d=.002)
        for d in(-.13,.13):tube([(cx+.36,yb-.22+d*.4,cz+d),(cx+.75,yb-.55,cz+.12+d),(cx+1.35,yb-.55,cz+.62+d*.4),(cx+1.45+d,yb-.42,zt-.55)],.075,TI('molet','#1a1b1e' if not bl else '#e9ebee',.7,0,osc=.3,rel=.5,obj=4),smooth=True)
        box((.1,.05,zt-.28),(W-.6,1.25,.32),mat('#141518' if not bl else '#e6e8eb',.5,.4),.02);[box((.1,.05-.632,zt-.28-.1+i*.066),(W-1.0,.01,.03),al,0) for i in range(4)]
        for i in range(3):vent((-1.18+i*1.24,.05,zt-.56),.5,LU[i],(180,0,0),3) if 0 else fan((-1.18+i*1.24,.05,zt-.56),.52,va,asp,va,rot=(180,0,0),d=.2,noblade=True,led=mat(LU[i],.3,e=2.4))
        if n==2:
            [vent((W/2-.3,0,1.72+i*1.08),.49,LU[i],(0,90,0),1) for i in range(3)];fan((-W/2+.24,yb-.75,3.6),.5,va,asp,va,rot=(0,90,0),d=.2,led=mat(LU[1],.3,e=2.4))
        else:
            [vent((1.62,y0-.2,.98+i*1.1),.5,LU[i]) for i in range(3)];[vent((-1.45+i*1.12,-.45,.52),.5,LU[(i+1)%3],(0,0,0),2) for i in range(3)]
        # tiras de luz del chasis
        box((0,-D/2+.1,zb+.13),(W-.3,.04,.03),mat('#8f7bff',.3,e=2.6),0)
    # vidrio lateral ahumado con marco pintado y tornillos
    box((0,-D/2-.01,H/2+zb),(W-.06,.035,H-(.16 if n<3 else .22)),glass('#dfe3ea'),0)
    if n<3:
        for s in(-1,1):box((s*(W/2-.06),-D/2-.031,H/2+zb),(.1,.006,H-.16),mat('#0a0b0d' if not bl else '#eceef0',.25),0)
        for z in(zb+.13,zt-.13):box((0,-D/2-.031,z),(W-.06,.006,.1),mat('#0a0b0d' if not bl else '#eceef0',.25),0)
        for x in(-W/2+.12,W/2-.12):
            for z in(zb+.14,zt-.14):cyl((x,-D/2-.03,z),(x,-D/2-.09,z),.06,TI('molet','#3a3d44',.35,.9,obj=5),0)
    for q,e in(((.2,-D/2+.3,zt-.4),60 if n==1 else 40),((-.6,-D/2+.25,1.5),25)):luz(q,e,(.95,.97,1),.3)
# ===== TECLADOS =====
def tecl(n,v=0):
    if n==0:return m1.kbd(0,v)
    S={(1,0):('60','#1b1c20',('#26282d','#1d1e22'),['#ff3b3b'],'#ffd9d9'),(2,0):('full','#1d1f23',('#212327','#191a1e'),['#ff3d9a','#ff8a2a','#ffd42a','#3fe06a','#35d6ff','#8a5bff'],'#ffffff'),(3,0):('75','#b9bec6',('#efece3','#56606f'),0,'#363b44'),
       (1,1):('full','#17181b',('#24262b','#1c1d21'),['#35b6ff'],'#dff3ff'),(2,1):('full','#121412',('#1b1d1b','#141614'),['#45ff5a'],'#b6ffc0'),(3,1):('60','#16171a',('#1e1f23','#17181b'),['#ffffff'],'#ffffff')}[(n,v)]
    lay,cb,cc,rgb,ink=S;u=.19;bajo=(n,v)==(1,1);cols=22.5 if lay=='full' else 16.25 if lay=='75' else 15;rows=5 if lay=='60' else 6;W=cols*u+.18;D=rows*u+(.18 if lay=='60' else .26);hg=.075 if bajo else .135
    PX=2048/W;tw,th=2048,int(D*PX);T=Image.new('RGB',(tw,th),(10,10,12));E=Image.new('RGB',(tw,th));dT,dE=ImageDraw.Draw(T),ImageDraw.Draw(E);K=[]
    rgbh=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
    # fondo con la luz que se cuela entre teclas
    if rgb:
        y,x=np.mgrid[0:th,0:tw];q=np.array([rgbh(c) for c in rgb]+[rgbh(rgb[-1])],float);f=x/tw*(len(rgb)-(1 if len(rgb)>1 else 0));i=np.minimum(f.astype(int),len(q)-2);g=f-i;E=Image.fromarray(np.clip((q[i]*(1-g)[...,None]+q[i+1]*g[...,None])*.85,0,255).astype('uint8'));dE=ImageDraw.Draw(E);b_=int(.075*PX);[dE.rectangle(q,fill=(0,0,0)) for q in((0,0,tw,b_),(0,th-b_,tw,th),(0,0,b_,th),(tw-b_,0,tw,th))]
    def key(x,y,w,mod,s='',c=None):
        K.append((x,y,w,s));col=rgbh(c or cc[mod]);a,b=(x+W/2)*PX,(D/2-y)*PX;hw,hh=w*u/2*PX,u/2*PX;R_=[a-hw,b-hh,a+hw,b+hh];dT.rectangle(R_,fill=col)
        tc=tuple(min(255,int(p*1.07+3)) for p in col);dT.rounded_rectangle([a-hw+.028*PX,b-hh+.02*PX,a+hw-.028*PX,b+hh-.036*PX],.02*PX,fill=tc)
        if rgb:dE.rectangle([a-hw+.022*PX,b-hh+.022*PX,a+hw-.022*PX,b+hh-.022*PX],fill=(0,0,0))
        if not s:return
        ik=rgbh(ink if not(n,v)==(3,0) or not mod else '#f3f1ea');L=s.split('|');z=.072*PX if len(L[0])==1 else .043*PX
        for d,f in((dT,ik),(dE,tuple(int(k*.8) for k in ik)) if rgb else (dT,ik)):
            if len(L)==2:d.text((a-hw+.05*PX,b-.044*PX),L[0],font=fnt(.05*PX,FT),fill=f,anchor='lm');d.text((a-hw+.05*PX,b+.028*PX),L[1],font=fnt(.05*PX,FT),fill=f,anchor='lm')
            elif len(L[0])==1:d.text((a-hw+.05*PX,b-.022*PX),L[0],font=fnt(z,RB),fill=f,anchor='lm')
            else:d.text((a-hw+.045*PX,b-.012*PX),L[0],font=fnt(z,RB),fill=f,anchor='lm')
    F0=[('~|`!|1@|2#|3$|4%|5^|6&|7*|8(|9)|0_|-+|=','Retroceso'),('Tab','QWERTYUIOP{|[}|]','\\'),('Bloq','ASDFGHJKLÑ"|\'','Intro'),('Shift','ZXCVBNM<|,>|.?|/','Shift'),('Ctrl','Win','Alt','','Alt','Fn','Menú','Ctrl')]
    N0=['~|`','!|1','@|2','#|3','$|4','%|5','^|6','&|7','*|8','(|9',')|0','_|-','+|='];FI=[[*N0,'Retroceso'],['Tab',*'QWERTYUIOP','{|[','}|]','\\'],['Bloq Mayús',*'ASDFGHJKLÑ','"|\'','Intro'],['Shift',*'ZXCVBNM','<|,','>|.','?|/','Shift'],['Ctrl','Win','Alt','','Alt','Fn','Menú','Ctrl']]
    x0=-W/2+.09;y0=D/2-.09-u/2
    if rows==6:
        x=x0
        for i in range(15 if lay=='75' else 13):
            if lay=='full' and i in(1,5,9):x+=.5*u+(.5*u if i==1 else 0)
            key(x+u/2,y0,1,1 if not 1<=i<=4 and not 9<=i<=12 else 0,'Esc' if i==0 else 'F%d'%i if i<13 else 'Supr' if i==13 else '',c='#d9602a' if (n,v)==(3,0) and i==0 else None);x+=u
        if lay=='full':
            x+=u*.25;[key(x+(i+.5)*u,y0,1,1,('Impr','Bloq','Pausa')[i]) for i in range(3)]
        y0-=u+.08
    for r,row in enumerate(m1.L60):
        x=x0
        for i,w in enumerate(row):
            mod=(i==0 and r>0) or i==len(row)-1 or (r==4 and w<6);key(x+w*u/2,y0-r*u,w,int(mod),FI[r][i],c='#d9602a' if (n,v)==(3,0) and r==2 and i==12 else None);x+=w*u
        if lay=='75':key(x+u*.65,y0-r*u,1,1,('Inicio','Fin','Re Pág','Av Pág','→')[r])
        if lay=='full':
            x+=u*.25;C={0:('Ins','Inicio','Re Pág'),1:('Supr','Fin','Av Pág')}.get(r)
            if C:[key(x+(i+.5)*u,y0-r*u,1,1,C[i]) for i in range(3)]
            if r==3:key(x+1.5*u,y0-r*u,1,1,'↑')
            if r==4:[key(x+(i+.5)*u,y0-r*u,1,1,'←↓→'[i]) for i in range(3)]
            x+=u*3.25;NP=[('Num','/','*','-'),('7','8','9','+'),('4','5','6',''),('1','2','3','Intro'),('0','','.','')][r]
            for i in range(4):
                if r==4 and i==1:continue
                if r==4 and i==0:key(x+u,y0-r*u,2,0,'0');continue
                key(x+(i+.5)*u,y0-r*u,1,int(i==3 or r==0),NP[i])
    if rgb: # la luz solo se cuela alrededor de cada tecla, no en la placa vacía
        q=Image.new('L',(tw,th));dq=ImageDraw.Draw(q);[dq.rectangle([(x-w*u/2-.02+W/2)*PX,(D/2-y-u/2-.02)*PX,(x+w*u/2+.02+W/2)*PX,(D/2-y+u/2+.02)*PX],fill=255) for x,y,w,_ in K];q=q.filter(ImageFilter.GaussianBlur(.012*PX));E=Image.composite(E,Image.new('RGB',(tw,th)),q)
    mk=IMG(T,f'kb{n}{v}',.5,0,E if rgb else None,1.5)
    with at((0,0,0),(4.5 if n<3 or v else 5.5,0,0)):
        zc=.24;am=mat(cb,.33,.85) if (n,v)==(3,0) else plas(cb,.45,.3)
        # base: bandeja con borde y bisel, placa del fondo
        P=lambda k,z,g=0:[(a*1,b*1,z) for a,b in [(p[0]*(1),p[1]) for p in rr(W+k*2,D+k*2,.05+max(0,k))]]
        red([P(-.06,.05),P(-.015,.07),P(.03,.13),P(.03,zc+.03),P(.012,zc+.055),P(-.012,zc+.055),P(-.02,zc+.03),P(-.02,zc-.02)],am,tapa=(1,0));bm=bmesh.new();q=bm.loops.layers.uv.new('esc');vs=[bm.verts.new((a*W/2,b*D/2,zc)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];f=bm.faces.new(vs)
        for l,t in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[q].uv=t
        bm_obj(bm,mk)
        # teclas: base recta, costados inclinados y cara hundida
        bm=bmesh.new();q=bm.loops.layers.uv.new('esc');pj=[]
        def cara(V):
            f=bm.faces.new(V)
            f.smooth=True
            for l in f.loops:l[q].uv=((l.vert.co.x+W/2)/W,(l.vert.co.y+D/2)/D)
        for x,y,w,s in K:
            fila=(y0-y)/u;inc=(-.012+.007*abs(fila-2)) if not bajo else 0;A=w*u/2-.0085;B=u/2-.0085;R1=[]
            for a,b,rr_,z,dy in((A,B,.018,zc+.035,0),(A-.012,B-.01,.02,zc+hg*.62,.003),(A-.027,B-.024,.026,zc+hg,.006),(A-.036,B-.033,.026,zc+hg+.004,.006),(max(.01,A-.075),B-.07,.02,zc+hg-.006,.006)):
                pts=[]
                for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
                    for g in(0,45,90) if z>zc+.04 else (0,90):t=R(a0+g);pts.append((x+sx*(a-rr_)+math.cos(t)*rr_,y+dy+sy*(b-rr_)+math.sin(t)*rr_,z+inc*(0 if z<zc+.04 else 1)+(y*0)))
                if len(pts)==8:pts=[pts[k] for k in(0,0,1,2,2,3,4,4,5,6,6,7)]
                R1.append([bm.verts.new(p) for p in pts])
            for a,b in zip(R1,R1[1:]):
                for j in range(12):
                    k=(j+1)%12
                    try:cara((a[j],a[k],b[k],b[j]))
                    except ValueError:pass
            cara(R1[-1])
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);o=bm_obj(bm,mk);o['fijo']=1
        if (n,v)==(3,0):x=W/2-.09-u/2-.0;torno([(0,zc+.2),(.075,zc+.2),(.086,zc+.19),(.09,zc+.02)][::-1],TI('molet','#c9cdd4',.28,1,obj=5,osc=.4),(x,D/2-.09-u/2,0),n=28)
        if lay=='full' and not bajo:
            for i in range(3):box((W/2-.62+i*.14,D/2-.18,zc+.004),(.03,.03,.01),mat('#e9fbff',.3,e=2.5 if i==0 else .2),0)
            text('ORIGEN' if v==0 else 'VENOM',.055,(W/2-.3,D/2-.19,zc+.003),mat('#8d939d',.4),rot=(0,0,0),d=.001)
    if (n,v)!=(3,1):cabl([(0,D/2,.18),(0,D/2+.35,.2),(.35,D/2+.9,.04),(.28,D/2+1.7,.035)],.026)
    if n==2:
        # apoyamuñecas acolchado
        Q=[]
        for a in np.linspace(0,pi,9):Q.append([(p[0]*(1-.012*(1-math.sin(a))),-D/2-.4+p[1]*(math.cos(a)*.0+1)*(.92+.08*math.sin(a)),.02+.17*(a/pi)**.6) for p in rr(W,.7,.09)])
        red(Q,cuero('#17181b',.55,2.6),tapa=(1,1))
# ===== MOUSE =====
def raton(n,v=0):
    if n==0:return m1.mouse(0,v)
    S={(1,0):('#eceef0','#d5d8dd','#6fdcff','LUMEN'),(2,0):('#17191a','#0f1011','#45ff5a','VIPER'),(3,0):('#f1f2f3','#e3e5e8',0,'AERO'),(1,1):('#1a1b1f','#101114','#ff3b3b','LUMEN'),(2,1):('#1a1b1f','#24262b','#35c6ff','TITAN'),(3,1):('#18191c','#18191c',0,'SWIFT')}[(n,v)];c,c2,led,nm=S;w,l,h=(.64,1.24,.4) if n!=2 else (.72,1.28,.43);erg=n==2 and not v
    m=plas(c,.46 if n<3 else .55)
    def alto(t):return h*(.52+.48*math.sin(pi*min(1,t*.86+.12)))  # t 0 atrás, 1 adelante
    def ancho(t):return w/2*(.80+.22*math.sin(pi*min(1,t*1.15+.02))**.7-.13*math.exp(-((t-.55)/.18)**2)+(.03 if t>.75 else 0))
    N=30;M_=26;P=[]
    for i in range(N+1):
        t=(1-math.cos(pi*i/N))/2;e=max(.04,1-abs(2*t-1)**3.2)**.5;Y=-l/2+l*t;a,hh=ancho(t)*(.0+1.0*e),max(.05,alto(t)*(.12+.88*e));r=[]
        for j in range(M_):
            q=j/M_*2*pi;C,S_=math.cos(q),math.sin(q);x=a*math.copysign(abs(C)**.72,C);z=.03+(hh-.03)*(max(0,S_)**.62) if S_>0 else .03;x*=1-.12*max(0,S_)**2
            if erg:z*=1-.16*x/a if a>.05 else 1
            r.append((x+(.03*(z/h) if erg else 0),Y,z))
        P.append(r)
    O=red(P,m,tapa=(1,1),fl=1);O['fijo']=1;bpy.context.view_layer.update();O=O.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def top(y,x=0):
        k,q,_,_=O.ray_cast(Vector((x,y,5)),Vector((0,0,-1)));return q.z if k else 0
    def lado(y,z,s=-1):
        k,q,_,_=O.ray_cast(Vector((s*5,y,z)),Vector((-s,0,0)));return q.x if k else s*w*.45
    g=mat('#050506',.8);box((0,0,.022),(w*.5,l*.66,.03),mat('#0b0c0d',.7),0);[box((0,y,.005),(.3,.1,.012),mat('#e8e9ea',.5),0) for y in(-l*.28,l*.28)]
    # separación de los botones, unión con la palma y rueda
    tube([(0,y,top(y)+.0015) for y in np.linspace(l*.03,l*.44,14)],.0065,g);tube([(x,l*.03+.03*abs(x)/w,top(l*.03,x)+.0012) for x in np.linspace(-w*.4,w*.4,15)],.0045,g)
    wy=l*.25;Tp=top(wy)-.052;poly(rr(.085,.24,.04),.012,g,(0,wy,top(wy)-.004),rot=(0,0,0),bev=0);torno([(0,-.032),(.085,-.032),(.095,-.022),(.095,.022),(.085,.032),(0,.032)],TI('ribs','#26282d',.75,0,osc=.6),(0,wy,Tp),(0,90,0),n=28,paso=.09)
    if led:[torno([(.078,q*.034),(.088,q*.034)],mat(led,.3,e=3),(0,wy,Tp),(0,90,0),n=28) for q in(-1,1)]
    for y in(.0,.0):box((0,l*.08,top(l*.08)+.001),(.05,.09,.012),mat(c2,.4),0)
    # botones laterales y goma con textura
    if (n,v)==(2,1):[box((lado(Y,Z)+.004,Y,Z),(.03,.105,.055),mat('#2e3137',.4),0) for Y in(-.16,-.03,.1,.23) for Z in(.13,.2,.27)]
    else:[red([[(lado(Y+q,z_)-k_,Y+q,z_) for z_ in np.linspace(.215,.275,4)] for k_,q in((-.01,-.1),(.012,-.09),(.016,0),(.012,.09),(-.01,.1))],mat(c2 if c2!=c else '#d0d3d8',.35),cyc=False) for Y in(-.05,.17)]
    if n<3:
        for s in(-1,1):
            G=[[(lado(y,z,s)+s*.006,y,z) for z in np.linspace(.07,.19,5)] for y in np.linspace(-.3,.32,12)];red(G,TI('cuero' if n==1 else 'molet',c2 if n==1 else '#0c0d0e',.8,0,osc=.4,rel=1),cyc=False,uv=(1,4),fl=s<0)
    y=-l*.23;text(nm,.075 if not erg else .06,(0,y,top(y)+(.003 if not erg else .008)),mat(led or '#7d838d',.35,e=1.8 if led else 0),rot=(math.degrees(math.atan2(top(y+.04)-top(y-.04),.08)),8 if erg else 0,0),d=.003)
    if n in(1,2):tube([(ancho(t)*s*max(.0,1-abs(2*t-1)**3.2)**.5*1.0,-l/2+l*t-.004,.04) for s,ts in((-1,np.linspace(.75,.0,16)),(1,np.linspace(.0,.75,16)[1:])) for t in ts],.011,mat(led,.3,e=2.6))
    if n==2:cabl([(0,l*.49,.12),(0,l*.7,.1),(.22,l*1.05,.03),(.08,l*1.5,.03)],.02)
# ===== AUDÍFONOS =====
def cascos(n,v=0):
    if n==0:return m1.phones(0,v)
    band,acc,pad,met,nm={(1,0):('#1b1c1f','#c0202b','#1a1b1d','#c02a33','VULCAN'),(2,0):('#eeb3cb','#ff6db3','#efe3e8','#e9a9c4','NEKO'),(3,0):('#26282c','#8a8f99','#a9adb5','#c3c7cf','AURA'),(1,1):('#27316e','#4a68e0','#1b2045','#8d94a3','VULCAN'),(2,1):('#1a1b1e','#24272d','#1c1d20','#34373d','OBSIDIAN'),(3,1):('#151619','#222327','#151619','#3a3d44','STUDIO')}[(n,v)];Rb=.84;z=1.2;M=mat(met,.28,.95 if met not in('#e9a9c4',) else .1);car=plas(band,.42,.05);cj=cuero(pad,.6,2.6)
    arc=lambda r,a0,a1,k:[(math.cos(R(a))*r,0,z+math.sin(R(a))*r*1.1) for a in np.linspace(a0,a1,k)]
    # fleje de acero y cojín de la diadema con costuras
    def cinta(r,a0,a1,wd,th,ma,k=34):
        S=[]
        for a in np.linspace(a0,a1,k):
            f=min(1,math.sin(pi*(a-a0)/(a1-a0))*3)**.5;c,s=math.cos(R(a)),math.sin(R(a))*1.1;q=[]
            for t in np.linspace(0,2*pi,14,endpoint=False):x=math.copysign(abs(math.cos(t))**.6,math.cos(t))*wd/2*(.75+.25*f);d=math.copysign(abs(math.sin(t))**.8,math.sin(t))*th/2*(.4+.6*f);q.append((c*(r+d),x,z+s*(r+d)))
            S.append(q)
        return red(S,ma,uv=(4,18),tapa=(1,1))
    cinta(Rb+.05,2,178,.2,.035,M);cinta(Rb+.0,24,156,.36,.12,cj)
    if n!=3 or v:cinta(Rb+.055,30,150,.3,.05,car)
    for s in(-1,1):
        x=s*(Rb+.05);box((x,0,z-.08),(.07,.17,.34),car,.03);[box((x+s*.036,0,z-.0-i*.05),(.004,.09,.008),mat('#9aa0a8',.4),0) for i in range(4)]
        # horquilla y copa ovalada
        tube([(x-s*.03,.36,z-.62),(x+s*.03,.37,z-.42),(x+s*.02,.2,z-.23),(x,0,z-.2),(x+s*.02,-.2,z-.23),(x+s*.03,-.37,z-.42),(x-s*.03,-.36,z-.62)],.035,M if n!=2 or v else car,smooth=True)
        with at((x-s*.12,0,z-.62),(0,s*6,0)):
            with at((0,0,0),(0,90*s,0)):
                e=1.18  # más alto que ancho: eje local x = vertical
                def cop(pr,ma,ps=None):
                    o=torno([(a*1,b) for a,b in pr],ma,n=36,paso=ps,sy=1/e);o.scale=(1,1,1);return o
                cop([(.43,-.06),(.455,-.02),(.455,.04),(.42,.12),(.33,.17),(.0,.185)],car);cop([(.18,-.05),(.3,-.055),(.42,-.07),(.465,-.12),(.465,-.2),(.42,-.27),(.34,-.285),(.27,-.25),(.24,-.17),(.235,-.08)],cj,.5);cop([(0,-.09),(.25,-.09)],TI('tejido','#2a2c31',.9,0,osc=.5),.05)
                if n==3 and not v:cop([(.34,.171),(.33,.18),(0,.198)],TI('malla','#3b3e45',.4,.8,osc=.9,c2='#060607'),.07);ring((0,0,.172),.345,.016,M,rot=(0,0,0),s=(1,1/e,1))
                else:
                    cop([(.3,.18),(.295,.2),(0,.207)],mat('#2a2c32' if n!=2 or v else '#f7dbe6',.3,.7 if n!=2 or v else .1));ring((0,0,.19),.31,.014,mat(acc,.3,.6 if e else 0,e=(0 if n==1 else 2.4) if (n,v)!=(3,1) else 0),rot=(0,0,0),s=(1,1/e,1))
                if n!=3 or v:text('V' if n==1 else '♥' if (n,v)==(2,0) else '◆' if n==2 else 'S',.2,(0,0,.208),mat(acc if n!=1 else '#e8eaee',.35,.3,e=1.6 if n==2 else 0),rot=(0,0,90*s),d=.002)
        if (n,v)==(2,0):
            with at((s*.47,0,z+.86),(0,s*26,0)):
                for k,g,ma in((1,.13,car),(.62,.15,mat('#ff7fbd',.4,e=2.0))):
                    poly([(-.23*k,.0+(1-k)*.08),(.23*k,(1-k)*.08),(.1*k,.3*k+(1-k)*.1),(0,.42*k+(1-k)*.1),(-.1*k,.3*k+(1-k)*.1)],g,ma,bev=.03)
    if n<3:
        tube([(-Rb-.1,-.2,z-.82),(-Rb-.08,-.45,z-.98),(-.62,-.68,z-.98),(-.36,-.76,z-.93)],.02,mat('#17181b',.5),smooth=True);soft((-.3,-.78,z-.92),(.2,.13,.13),TI('espuma','#131415',.95,0,osc=.5,obj=3),.75)
    if not(n==3 and v==0) and n!=2:cabl([(-Rb-.12,.05,z-1.05),(-Rb-.1,.15,.35),(-.6,.3,.03),(.2,.35,.03),(.6,.05,.03)],.018)
# ===== MICRÓFONOS =====
def brazo(x=1.55):
    s=plas('#17181b',.42,.6);J=mat('#2a2d33',.3,.85);y=.55;al=mat('#b9bec7',.25,1);box((x,y,.2),(.42,.5,.09),s,.03);box((x,y+.2,.08),(.42,.1,.3),s,.02);cyl((x,y-.08,-.12),(x,y-.08,.16),.05,al,0);cyl((x,y-.08,.12),(x,y-.08,.15),.14,s,0);cyl((x,y,.24),(x,y,.58),.085,al,0);cyl((x,y,.24),(x,y,.4),.12,s,.02)
    A,B,C=Vector((x,y,.6)),Vector((x+.25,y,2.6)),Vector((.14,.12,3.22))
    def tramo(a,b,gr=.075):
        d=(b-a);L=d.length;d.normalize();n=Vector((0,1,0)) if abs(d.y)<.5 else Vector((0,0,1));n=(n-d*n.dot(d)).normalized();k=d.cross(n).normalized()
        for q in(-1,1):tube([tuple(a+k*q*gr+d*.05),tuple(b+k*q*gr-d*.05)],.032,s)
        # resorte entre los dos tubos
        P=[];V=22
        for i in range(V*6+1):t=i/(V*6);w=t*V*2*pi;P.append(tuple(a+d*(L*(.12+.36*t))+k*math.cos(w)*.036+n*math.sin(w)*.036))
        tube(P,.0085,al);tube([tuple(a+d*L*.48),tuple(a+d*L*.62)],.01,al)
    tramo(A,B);tramo(B,C)
    for p in(A,B,C):cyl((p.x,p.y-.12,p.z),(p.x,p.y+.12,p.z),.115,J,.02);cyl((p.x,p.y-.16,p.z),(p.x,p.y-.12,p.z),.07,TI('ribs','#1a1b1e',.6,0,obj=4),0)
    cabl([(x+.05,y+.13,.7),(B.x+.1,y+.14,B.z+.02),(B.x-.1,y+.0,B.z+.12),(.8,.3,3.0),(.3,.2,3.2),(.14,.1,3.0)],.02);[ring((x+.09,y,1.3),.1,.012,mat('#0c0d0e',.9),rot=(0,7,0)),ring((1.0,.38,2.9),.12,.012,mat('#0c0d0e',.9),rot=(0,62,20))]
def micro(n,v=0):
    k=(n,v);osc_=plas('#1a1b1e',.42,.4);J=mat('#24262b',.35,.75)
    if n==0:return m1.mic(0,v)
    if k==(1,0):  # clásico de escritorio plateado
        s=mat('#b7bbc2',.27,.95);torno([(0,0),(.6,0),(.63,.03),(.62,.09),(.52,.13),(.3,.15),(0,.155)],s,n=48);ring((0,0,.012),.6,.02,mat('#111214',.9),rot=(0,0,0))
        for q in(-1,1):tube([(q*.4,0,.12),(q*.6,0,.2),(q*.7,0,.55),(q*.7,0,1.45)],.048,s,smooth=True);torno([(0,-.0),(.13,0),(.14,.02),(.14,.17),(.12,.2),(0,.2)],TI('ribs','#1c1d20',.6,.1,osc=.6),(q*.5,0,1.45),(0,90*q,0),n=30,paso=.12)
        torno([(0,.43),(.4,.43),(.45,.47),(.455,.52),(.455,1.72),(.445,1.76)],mat('#c0c4cb',.3,.95),n=48);torno([(.445,1.74),(.475,1.75),(.475,1.82),(.445,1.83)],s,n=48);torno([(.45,1.82),(.455,2.1),(.44,2.3),(.4,2.48),(.32,2.63),(.2,2.73),(.08,2.77),(0,2.775)],TI('tejido','#cdd1d7',.32,1,osc=.86,rel=1),n=48,paso=.085)
        ring((0,0,2.28),.452,.016,s,rot=(0,0,0));torno([(0,0),(.095,0),(.1,.01),(.1,.05),(.085,.06),(0,.06)],TI('ribs','#d9dce2',.25,1,osc=.35),(0,-.455,.82),(90,0,0),n=28,paso=.09);cyl((0,-.45,1.13),(0,-.465,1.13),.05,mat('#1c1d20',.5),0);ring((0,-.465,1.13),.055,.009,mat('#4dff7a',.3,e=3));text('BOREAL',.12,(0,-.459,1.5),mat('#2b2e34',.5),d=.002);cabl([(.1,.4,.5),(.2,.7,.3),(.5,1.0,.03),(.4,1.6,.03)],.024);return
    if k==(1,1):  # compacto con trípode
        for a in(90,210,330):tube([(0,0,.5),(math.cos(R(a))*.25,math.sin(R(a))*.25,.42),(math.cos(R(a))*.6,math.sin(R(a))*.6,.03)],.04,osc_,smooth=True);ball((math.cos(R(a))*.6,math.sin(R(a))*.6,.03),.05,mat('#0b0c0d',.9))
        cyl((0,0,.45),(0,0,.98),.06,J,0);cyl((0,0,.75),(0,0,.86),.1,TI('ribs','#1d1e22',.6,0,obj=4),0);torno([(0,.95),(.28,.95),(.33,.99),(.335,1.4),(.325,1.43)],osc_);torno([(.32,1.42),(.345,1.43),(.345,1.47),(.32,1.48)],mat('#c9a257',.28,1));torno([(.33,1.47),(.335,1.8),(.31,1.95),(.24,2.06),(.12,2.11),(0,2.12)],TI('tejido','#3d4047',.4,.9,osc=.85),paso=.075);cyl((0,-.33,1.2),(0,-.37,1.2),.06,TI('ribs','#8f949c',.3,1,obj=5),0);text('FIORA',.085,(0,-.342,1.06),mat('#dfe2e7',.4),d=.002);return
    if k==(2,0):  # rojo con araña elástica
        torno([(0,0),(.58,0),(.61,.02),(.6,.07),(.45,.11),(.12,.13),(.07,.2),(.065,.6),(0,.6)],osc_,n=48);r=TI('malla','#ff3322',.5,0,osc=0,obj=None);roj=mat('#ff2418',.45,e=1.5)
        torno([(0,.62),(.33,.62),(.385,.66),(.39,1.12)],osc_);torno([(.37,1.12),(.372,2.45),(.33,2.58),(0,2.62)],roj)
        o=torno([(.39,1.12),(.392,2.45),(.35,2.6),(.2,2.66),(0,2.67)],TI('malla','#121315',.5,.5,osc=0),paso=.11)
        # la luz roja asoma por los agujeros
        M=o.data.materials[0].copy() if o.data.materials else None
        if M:
            t=M.node_tree;B=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');ti=next(q for q in t.nodes if q.type=='TEX_IMAGE');inv=t.nodes.new('ShaderNodeMix');inv.data_type='RGBA';inv.inputs[6].default_value=hx('#ff2a1a');inv.inputs[7].default_value=(0,0,0,1);t.links.new(ti.outputs[0],inv.inputs[0]);t.links.new(inv.outputs[2],B.inputs['Emission Color']);B.inputs['Emission Strength'].default_value=.9;o.data.materials[0]=M
        for z in(.72,1.18):ring((0,0,z),.55,.035,osc_,rot=(0,0,0))
        for i in range(4):a=i*pi/2+.4;cyl((math.cos(a)*.55,math.sin(a)*.55,.7),(math.cos(a)*.55,math.sin(a)*.55,1.2),.045,osc_,0)
        for i in range(8):a=i*pi/4;tube([(math.cos(a)*.55,math.sin(a)*.55,1.18 if i%2 else .72),(math.cos(a+.4)*.39,math.sin(a+.4)*.39,.95)],.016,mat('#d3261c',.7))
        text('HYPERION',.085,(0,-.395,.8),mat('#eceef0',.4),d=.002);cyl((0,0,2.665),(0,0,2.68),.2,J,0);ring((0,0,2.68),.2,.01,mat('#ff4a3a',.3,e=2),rot=(0,0,0));cabl([(0,.4,.75),(.1,.8,.3),(.4,1.1,.03),(.3,1.6,.03)],.024);return
    brazo()
    if k==(3,0):  # dinámico de radio con espuma
        with at((0,-.15,2.42),(0,26,0)):
            E=[(0,-1.0),(.16,-.985),(.27,-.92),(.32,-.8),(.33,-.6),(.33,-.05),(.3,.06),(.26,.1)];torno(E,TI('espuma','#1d1e20',.97,0,osc=.55,rel=1.3),paso=.7,n=44);torno([(.24,.06),(.27,.09),(.275,.14),(.275,.8),(.26,.86),(.2,.9),(0,.9)],plas('#232529',.5,.25),n=44)
            for z in(.17,.77):ring((0,0,z),.277,.009,mat('#0d0e10',.7),rot=(0,0,0))
            for i in range(5):box((0,-.277,.62+i*.03),(.2,.012,.012),mat('#0b0c0e',.8),0)
            text('SV7',.16,(0,-.279,.4),mat('#d8dbe0',.4),d=.002);cyl((0,0,.9),(0,0,1.12),.085,mat('#8d929b',.3,1),0);cyl((0,0,1.1),(0,0,1.22),.07,mat('#151619',.6),0)
            for s in(-1,1):tube([(s*.29,0,.47),(s*.4,0,.5),(s*.42,0,.62),(s*.42,0,1.0),(s*.3,0,1.16),(0,0,1.2)],.036,J,smooth=True);torno([(0,0),(.1,0),(.11,.02),(.11,.07),(.09,.09),(0,.09)],TI('ribs','#2a2d33',.45,.5,osc=.5),(s*.38,0,.47),(0,90*s,0),n=28,paso=.1)
    elif k==(3,1):  # condensador dorado grande
        with at((0,-.15,2.35),(0,14,0)):
            torno([(0,-1.0),(.2,-.985),(.32,-.9),(.36,-.76),(.36,-.12),(.35,-.08)],TI('tejido','#c9a56a',.3,1,osc=.86),paso=.08,n=48);torno([(.34,-.12),(.385,-.1),(.385,-.02),(.34,.0)],mat('#b58d4f',.26,1),n=48);torno([(.35,-.01),(.35,.06),(.3,.16),(.29,.85),(.24,.96),(.12,1.0),(0,1.0)],mat('#c4a06a',.3,.9),n=48);torno([(.39,-.6),(.392,-.56),(.36,-.55)],mat('#b58d4f',.26,1),n=48)
            text('RV2',.13,(0,-.297,.5),mat('#3a2f1c',.5),d=.002);cyl((0,-.29,.68),(0,-.31,.68),.03,mat('#2a2620',.4),0)
            for z in(.12,.42):ring((0,0,z),.58,.026,J,rot=(0,0,0))
            for i in range(12):a=i*pi/6;tube([(math.cos(a)*.58,math.sin(a)*.58,.12 if i%2 else .42),(math.cos(a+.25)*.31,math.sin(a+.25)*.31,.27)],.01,mat('#0e0f11',.8))
            for i in range(4):a=i*pi/2+.4;cyl((math.cos(a)*.58,math.sin(a)*.58,.1),(math.cos(a)*.58,math.sin(a)*.58,.44),.03,J,0)
            tube([(.55,.1,.3),(.45,.25,.8),(.2,.28,1.0)],.03,J,smooth=True)
    else:  # condensador con filtro antipop
        with at((0,-.15,2.35)):
            torno([(0,-.98),(.24,-.98),(.275,-.94),(.28,-.25),(.31,-.17),(.31,-.13)],plas('#22242a',.4,.5),n=44);G=[]
            for z,a in((-.13,.31),(-.05,.33),(.2,.35),(.45,.34),(.62,.28),(.7,.18),(.73,.0)):G.append([(math.copysign(abs(math.cos(t))**.8,math.cos(t))*a,math.copysign(abs(math.sin(t))**.8,math.sin(t))*a*.72,z) for t in np.linspace(0,2*pi,36,endpoint=False)])
            red(G,TI('tejido','#c3c7ce',.32,1,osc=.88),uv=(26,11));ring((0,0,-.13),.315,.025,mat('#b9bdc5',.25,1),rot=(0,0,0));tube([(0,-.25,-.1),(0,-.252,.2),(0,-.245,.45),(0,-.2,.64),(0,0,.74),(0,.2,.64),(0,.245,.45),(0,.252,.2),(0,.25,-.1)],.014,mat('#b9bdc5',.25,1),smooth=True)
            cyl((0,-.27,-.6),(0,-.295,-.6),.045,mat('#d9b25a',.3,1),0);text('RD1',.12,(0,-.283,-.4),mat('#dfe2e7',.4),d=.002)
            for z in(-.28,-.62):ring((0,0,z),.52,.026,J,rot=(0,0,0))
            for i in range(12):a=i*pi/6;tube([(math.cos(a)*.52,math.sin(a)*.52,-.28 if i%2 else -.62),(math.cos(a+.25)*.29,math.sin(a+.25)*.29,-.45)],.01,mat('#c62020',.7))
            for i in range(4):a=i*pi/2+.4;cyl((math.cos(a)*.52,math.sin(a)*.52,-.64),(math.cos(a)*.52,math.sin(a)*.52,-.26),.03,J,0)
            for y in(-.72,-.77):ring((0,y,.25),.47,.018,J)
            cyl((0,-.75,.25),(0,-.748,.25),.46,mat('#141518',.85,alpha=.5),0);tube([(.36,-.7,-.08),(.45,-.45,-.45),(.5,-.1,-.5)],.02,J,smooth=True)
# ===== CÁMARAS =====
def objetivo(p,r,d,gl='#0b1230',mar=1):
    """barril con anillos, vidrio profundo y reflejo violeta"""
    x,y,z=p;torno([(r*.98,0),(r,.01),(r,d*.92),(r*.96,d),(r*.8,d),(r*.74,d-.035),(r*.62,d-.05),(r*.5,d-.11)],plas('#121316',.42,.3),p,(90,0,0),n=44);ring((x,y-d+.02,z),r*.72,r*.018,mat('#5b606a',.3,.9));torno([(r*.62,0),(r*.45,.03),(r*.2,.045),(0,.05)],mat(gl,.03,.1,coat=1),(x,y-d+.09,z),(90,0,0),n=36);cyl((x-r*.16,y-d+.03,z+r*.16),(x-r*.16,y-d+.028,z+r*.16),r*.1,mat('#7f86c8',.1,e=.25),0)
def camar(n,v=0):
    k=(n,v);d=plas('#17181b',.42,.1)
    if n==0:return m1.camera(0,v)
    if k==(1,0):
        soft((0,0,.55),(1.95,.4,.46),d,.42);G=[[(a*(.9+dz*0),-.185+.0*a,.55+b*.19) for a,b in ((-1,-.6),(-.9,-1),(.9,-1),(1,-.6),(1,.6),(.9,1),(-.9,1),(-1,.6))] for dz in(0,1)];poly(rr(1.62,.34,.16),.03,mat('#0a0b0d',.12,coat=1),(0,-.185,.55),bev=0);objetivo((0,-.18,.55),.17,.08);[poly(rr(.36,.2,.06),.012,TI('malla','#2a2c31',.5,.4,osc=.9,obj=9,c2='#050506'),(s*.6,-.203,.55),bev=0) for s in(-1,1)];cyl((.3,-.2,.66),(.3,-.206,.66),.015,mat('#9fe0ff',.3,e=4),0);box((0,.12,.24),(.75,.46,.09),d,.03);box((0,.36,.02),(.62,.07,.46),d,.03);cyl((-.34,.12,.24),(.34,.12,.24),.055,mat('#2a2c32',.4,.7),0);text('1080p',.05,(-.3,-.203,.42),mat('#8d939d',.4),d=.001);cabl([(.2,.2,.55),(.35,.45,.5),(.4,.5,-.4),(.35,.5,-1.2)],.02);return
    if k==(1,1):
        torno([(.42,0),(.44,-.03),(.5,-.045),(.58,-.03),(.6,0)],mat('#fff4e2',.5,e=2.4),(0,-.05,.75),(90,0,0),n=48) ;torno([(0,0),(.6,0),(.64,.02),(.64,.12),(.58,.16),(0,.17)][::-1],d,(0,.12,.75),(90,0,0),n=48);cyl((0,-.03,.75),(0,-.09,.75),.4,mat('#0d0e10',.25,coat=.8),0);objetivo((0,-.08,.75),.19,.1);box((0,.2,.1),(.7,.5,.1),d,.03);cyl((0,.2,.1),(0,.2,.35),.06,mat('#2a2c32',.4,.7),0);return
    if k==(2,0):
        soft((0,0,.62),(1.1,.56,.82),mat('#1a1b1f',.36,.55),.3);cyl((0,-.26,.62),(0,-.3,.62),.34,mat('#0a0b0d',.15,coat=1),0);ring((0,-.3,.62),.34,.014,mat('#8f949c',.3,.95));objetivo((0,-.29,.62),.25,.1);box((0,.1,.14),(.5,.4,.16),d,.03);box((0,.32,-.05),(.5,.06,.4),d,.02);text('4K',.085,(.39,-.283,.9),mat('#d5d8dd',.4),d=.001);cyl((-.39,-.275,.91),(-.39,-.285,.91),.016,mat('#ff5140',.3,e=3),0);return
    if k==(2,1):
        s=plas('#e6e8ea',.4,.05);torno([(0,0),(.46,0),(.49,.03),(.47,.22),(.4,.27),(0,.28)],s,n=44);cyl((0,0,.27),(0,0,.36),.22,mat('#2a2c32',.4,.6),0);[tube([(q*.24,0,.36),(q*.43,0,.42),(q*.45,0,.7),(q*.44,0,.92)],.055,s,smooth=True) for q in(-1,1)];soft((0,0,.92),(.7,.6,.66),s,.7,rot=(-8,0,0));cyl((0,-.24,.94),(0,-.3,.95),.27,mat('#0c0d0f',.2,coat=1),0);objetivo((0,-.29,.95),.2,.09);ring((0,0,.13),.482,.012,mat('#58c8ff',.3,e=2),rot=(0,0,0));return
    can=v;g=cuero('#18191b',.7,3);b=plas('#17181a',.5,.15);Wd,H=(1.55,1.02) if can else (1.4,.84);z0=.16;al=mat('#2c2f35',.38,.75)
    # cuerpo con hombros redondeados, piel antideslizante y empuñadura
    B=[]
    for z,k_ in((z0,.97),(z0+.03,1),(z0+H*.72,1),(z0+H*.9,.985),(z0+H*.98,.95),(z0+H,.9)):B.append([(p[0]*k_,.05+p[1]*k_,z) for p in rr(Wd,.52,.14)])
    red(B,b,tapa=(1,1));G=[]
    for z,k_ in((z0+.02,.9),(z0+.08,1),(z0+H*.6,1.02),(z0+H*.86,.9),(z0+H*.95,.6)):G.append([(-Wd/2+.17+p[0]*k_,-.16+p[1]*k_,z) for p in rr(.36,.56,.15)])
    red(G,g,tapa=(1,1));box((.12,-.212,z0+H*.4),(Wd-.42,.012,H*.62),g,0);lx=.14;lz=z0+H*.47
    if can:soft((lx-.02,.02,z0+H+.14),(.62,.6,.42),b,.45);box((lx,.05,z0+H+.35),(.24,.24,.02),al,0)
    else:
        P=[[(lx+p[0]*q,.04+p[1]*q,z) for p in rr(.5,.46,.08)] for z,q in((z0+H-.03,1.15),(z0+H+.1,.95),(z0+H+.17,.8))];red(P,b,tapa=(0,1));box((lx,.06,z0+H+.18),(.2,.22,.02),al,0)
    for x,r in((.55,.13),(-.28 if not can else .62,.09))[:1 if can else 2]:torno([(0,.0),(r,0),(r,.09),(r*.92,.11),(0,.11)],TI('ribs','#24262b',.45,.6,osc=.5),(x,.05,z0+H-.01),n=30,paso=.09)
    cyl((-Wd/2+.17,-.2,z0+H*.93),(-Wd/2+.17,-.24,z0+H*1.03),.065,mat('#c8ccd3' if not can else '#1a1b1e',.25,.9),0);cyl((lx-.45,-.212,z0+H*.86),(lx-.45,-.22,z0+H*.86),.022,mat('#ff7a3a',.3,e=.8),0)
    # montura y objetivo con anillos estriados
    ring((lx,-.225,lz),.4,.022,mat('#e07a2a' if not can else '#c9ccd2',.3,.85));q=(lx,-.22,lz);gom=TI('ribs','#141517',.85,0,osc=.65,rel=1);met=plas('#1a1b1e',.4,.45)
    torno([(.38,0),(.39,.04),(.39,.1)],met,q,(90,0,0),n=48);torno([(.4,.1),(.41,.11),(.41,.29),(.4,.3)],gom,q,(90,0,0),n=48,paso=.14);torno([(.385,.3),(.385,.38)],met,q,(90,0,0),n=48);torno([(.4,.38),(.415,.39),(.415,.56),(.4,.57)],gom,q,(90,0,0),n=48,paso=.14);torno([(.395,.57),(.41,.6),(.41,.74),(.4,.76),(.37,.76),(.34,.71),(.3,.68),(.24,.62)],met,q,(90,0,0),n=48)
    ring((lx,-.22-.585,lz),.402,.008,mat('#d8342a' if can else '#c9ccd2',.35,.5));torno([(.33,0),(.25,.035),(.12,.055),(0,.06)],mat('#0a0d26',.03,.1,coat=1),(lx,-.22-.6,lz),(90,0,0),n=40);cyl((lx-.09,-.905,lz+.09),(lx-.09,-.907,lz+.09),.035,mat('#8f7fd0',.1,e=.3),0)
    for i,t in enumerate(('24','35','50','70')):a=R(60-i*20);text(t,.05,(lx+math.sin(a)*.0-.2+i*.12,-.22-.34,lz+.375),mat('#e8eaee',.4),rot=(0,0,0),d=.001)
    text('ALTA 7' if not can else 'CANTO',.1 if not can else .09,(lx-.0,-.2 if not can else -.285,z0+H*.0+(z0*0)+H+.2 if can else z0+H+.06),mat('#e6e8ec',.4),d=.002);cyl((0,0,0),(0,0,z0),.16,al,0)
# ===== SILLAS =====
def rueda5(z,r,m):
    ne=mat('#141518',.55)
    for i in range(5):
        a=i*2*pi/5+.3;c,s=math.cos(a),math.sin(a);n=Vector((-s,c,0));S=[]
        for t in np.linspace(0,1,9):q=r*(.12+.88*t);w=.24-.12*t;h=.34-.2*t;zc=z+.16-.24*t**1.3;S.append([tuple(Vector((c*q,s*q,zc+h*.5*b))+n*w*.5*a_) for a_,b in((-1,-1),(-1.1,0),(-.8,1),(0,1.25),(.8,1),(1.1,0),(1,-1),(0,-.7))])
        red(S,m,tapa=(1,1));x,y=c*r,s*r;cyl((x,y,z-.1),(x,y,z-.42),.06,mat('#9aa0a8',.3,1),0)
        for q in(-1,1):p=Vector((x,y,.34))+n*q*.13-Vector((c,s,0))*.1;d=n*.07;cyl(tuple(p-d),tuple(p+d),.33,ne,.05);cyl(tuple(p+d*q*1.0),tuple(p+d*q*1.12),.2,mat('#2b2d32',.4),0)
        box((x-c*.05,y-s*.05,.62),(.26,.26,.14),ne,.04,rot=(0,0,math.degrees(a)))
def cojin(P,ma,cx,cz,fr,esp,n=40,k=7,uv=(6,3)):
    """acolchado: contorno P (x,z) que se hincha hacia -y"""
    p=np.array(P,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))];q=np.r_[p,p[:1]];t=np.linspace(0,s[-1],n,endpoint=False);X=np.stack([np.interp(t,s,q[:,i]) for i in(0,1)],1)
    for _ in range(2):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
    c=np.array([cx,cz]);S=[]
    for a in np.linspace(0,pi/2,k):e=math.cos(a);S.append([(c[0]+(x-c[0])*(.0 if a>1.5 else (.35*e+.65*e**.35)),fr-esp*math.sin(a)**.8,c[1]+(z-c[1])*(.0 if a>1.5 else (.35*e+.65*e**.35))) for x,z in X])
    S=[[(x*1.0,fr+.12,z) for x,_,z in S[0]]]+S;return red(S,ma,uv=uv,fl=1)
def silla(n,v=0):
    import m2
    if n==0:return m2.chair(0,v)
    m=[0,plas('#1b1c1f',.5,.1),plas('#17181b',.45,.3),mat('#c4c8cf',.25,1)][n];ne=plas('#17181b',.55,.05);rueda5(1.05,2.85,m);cyl((0,0,1.0),(0,0,2.5),.26,ne,.02);cyl((0,0,2.4),(0,0,3.6),.15,mat('#8f949c',.22,1),0);box((0,.15,3.68),(1.5,1.9,.28),ne,.08);tube([(.7,-.3,3.65),(1.9,-.5,3.6),(2.2,-.55,3.55)],.05,mat('#1a1b1e',.4,.5),smooth=True)
    def asiento(ma,W=4.2,D=4.1,z=3.95,e=.75,borde=None):
        S=[]
        for zz,k in((0,.9),(.12,.98),(e*.45,1),(e*.75,.985),(e*.94,.93),(e,.8)):S.append([(p[0]*k,-.15+p[1]*k+(-.05 if p[1]<0 else 0),z+zz-.16*max(0,(-p[1]-D*.3)/(D*.2))*(zz/e)+(.0)) for p in rr(W,D,.8,n=6)])
        for f in(.5,.0):S.append([(p[0]*f,-.15+p[1]*f,z+e-.05*(1-f)) for p in rr(W,D,.8,n=6)])
        return red(S,ma,uv=(8,2),tapa=(1,0))
    def apoya(x,ma,z=5.75):
        tube([(x*.72,.25,3.75),(x*.98,.25,3.85),(x,.25,4.2),(x,.2,z-.1)],.12,ne,smooth=True);box((x,.2,z-.55),(.3,.5,.9),ne,.06);S=[[(x+p[0]*k,-.15+p[1]*k,z+h) for p in rr(.62,2.3,.26)] for h,k in((0,.9),(.05,1),(.17,1),(.23,.92),(.25,.6),(.25,.0))];red(S,ma,tapa=(1,0))
    if n==1:
        f=TI('tejido','#4a6484',.95,0,osc=.35,rel=.7,obj=7);asiento(f);bk=[(-1.75,.1),(1.75,.1),(1.95,1.4),(1.8,3.1),(1.4,3.6),(-1.4,3.6),(-1.8,3.1),(-1.95,1.4)]
        with at((0,2.0,4.55),(-9,0,0)):cojin(bk,f,0,1.8,0,.5);cojin([(x*1.03,z) for x,z in bk],ne,0,1.8,-.12,-.2);box((0,.35,.6),(.6,.12,2.2),ne,.05)
        tube([(0,.9,3.7),(0,2.3,3.75),(0,2.5,4.3),(0,2.4,5.2)],.16,ne,smooth=True);[apoya(s*2.45,plas('#1d1e21',.7)) for s in(-1,1)]
    elif n==2:
        L=cuero('#1a1b1d',.45);Q=cuero('#a01f29',.45);cos=mat('#d8323c',.7);asiento(L,3.5,4.3,4.0,.8)
        for s in(-1,1):
            S=[]
            for y in np.linspace(-2.2,1.9,12):t=(y+2.2)/4.1;h=.5+.55*math.sin(pi*min(1,t*.9+.1))**.6;S.append([(s*(1.75+.42*math.cos(a)),y,4.35+(h*.55)*math.sin(a)+.12*math.sin(pi*t)) for a in np.linspace(0,2*pi,14,endpoint=False)])
            red(S,Q,uv=(3,5),tapa=(1,1),fl=s<0)
        with at((0,1.95,4.55),(-12,0,0)):
            bk=[(-1.6,0),(1.6,0),(1.95,1.0),(2.3,2.6),(2.35,4.0),(2.05,4.7),(1.72,5.2),(1.7,6.5),(1.4,7.1),(.9,7.35),(-.9,7.35),(-1.4,7.1),(-1.7,6.5),(-1.72,5.2),(-2.05,4.7),(-2.35,4.0),(-2.3,2.6),(-1.95,1.0)]
            # respaldo: frente acolchado, carcasa atrás y orejas laterales
            cojin(bk,L,0,3.7,0,.42,n=64,k=8,uv=(9,3));cojin(bk,L,0,3.7,0,-.38,n=64,k=8,uv=(9,3))
            for s in(-1,1):
                S=[]
                for z in np.linspace(.4,4.7,14):t=(z-.4)/4.3;w=.30+.16*math.sin(pi*t);x=1.62+.42*math.sin(pi*t**.8);S.append([(s*(x+w*math.cos(a)),-.42-.42*math.sin(pi*t)**.7*(1+math.sin(a))*.6,z+.0*a) for a in np.linspace(0,2*pi,14,endpoint=False)])
                red(S,Q,uv=(3,6),tapa=(1,1),fl=s>0);poly(rr(.72,.36,.17,x=s*.82,z=5.75),.9,mat('#0a0a0b',.9),(0,.0,0),bev=0);poly(rr(.86,.5,.24,x=s*.82,z=5.75),.87,mat('#2a2c30',.35,.5),(0,.0,0),bev=0,holes=[rr(.72,.36,.17,x=s*.82,z=5.75)])
            for x in(-.62,.62):tube([(x,-.43,.7),(x*1.05,-.445,2.5),(x,-.43,4.6)],.014,cos,smooth=True)
            for z,h,w in((6.35,.95,2.1),(1.35,1.35,2.6)):S=[[(p[0]*k,-.42-d,z+p[1]*k) for p in rr(w,h,.36)] for d,k in((-.1,.8),(.05,.97),(.18,1),(.34,.93),(.4,.7),(.42,.0))];red(S,Q,uv=(4,2),fl=1)
            text('VÓRTICE',.36,(0,-.85,6.33),mat('#f0f0f0',.6),d=.006);text('VÓRTICE',.42,(0,.41,4.6),mat('#d8323c',.6),rot=(90,0,180),d=.006)
        [apoya(s*2.7,plas('#1d1e21',.75),5.9) for s in(-1,1)];[box((s*2.0,1.9,4.45),(.3,.7,.7),ne,.08) for s in(-1,1)]
    else:
        ml=TI('tejido','#2f7a75',.8,0,osc=.55,rel=1,obj=4.5);K=plas('#202226',.45,.2);asiento(ml,4.3,4.1,4.05,.22);tube([(p[0],-.15+p[1]+(-.05 if p[1]<0 else 0),4.17-.08*max(0,(-p[1]-1.23)/.82)) for p in rr(4.3,4.1,.8,n=6)],.11,K,cyc=True)
        with at((0,1.95,4.55),(-12,0,0)):
            bk=[(-1.45,.1),(1.45,.1),(1.95,1.2),(2.2,2.8),(2.05,4.6),(1.6,5.4),(.8,5.7),(-.8,5.7),(-1.6,5.4),(-2.05,4.6),(-2.2,2.8),(-1.95,1.2)];cv=lambda x,z:-.42*math.exp(-((z-1.3)/1.1)**2)+.10*x*x*-.55
            p=np.array(bk+bk[:1]);P=[]
            for i in range(17):
                z=.12+i/16*5.55;xs=[a[0]+(z-a[1])/(b[1]-a[1])*(b[0]-a[0]) for a,b in zip(p[:-1],p[1:]) if (a[1]-z)*(b[1]-z)<=0 and a[1]!=b[1]];X=max(xs) if xs else .8;P.append([(x,cv(x,z),z) for x in np.linspace(-X,X,13)])
            red(P,ml,cyc=False);red([[(x,y+.03,z) for x,y,z in r] for r in P],ml,cyc=False,fl=1);tube([(x,cv(x,z),z) for x,z in bk],.12,K,cyc=True,smooth=True);tube([(0,.45,-.6),(0,.4,.6),(0,.12,2.2),(0,.25,3.6)],.13,m,smooth=True);tube([(-1.95,.02,3.6),(-.8,.35,3.5),(.8,.35,3.5),(1.95,.02,3.6)],.09,K,smooth=True);poly(rr(2.6,.8,.35,z=1.35),.14,K,(0,-.02,0),bev=.05);cojin([(x*.62,z*.22+6.1) for x,z in bk],cuero('#1b1c1f',.6),0,6.7,-.0,.25);tube([(0,.2,5.5),(0,.25,6.5)],.09,m)
        [apoya(s*2.65,plas('#1b1c1f',.75),5.95) for s in(-1,1)]
