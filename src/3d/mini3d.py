# Objetos y fondos de los minijuegos. uso: python mini3d.py carpeta pieza...   (b-* = fondo opaco 1080x750, lo demás = objeto recortado)
from kit import *
OUT=sys.argv[1];K=float(os.environ.get('K','1'));SPP=int(os.environ.get('SPP','32'))
rnd=random.uniform
def sh(c,k):
    v=[max(0,min(255,round(int(c[i:i+2],16)*k))) for i in(1,3,5)];return '#%02x%02x%02x'%tuple(v)
def vox(nx,nz,cols,x0=0,z0=0,y=0,s=1,d=1,top=None):
    for i in range(nx):
        for j in range(nz):
            c=top if top and j==nz-1 else cols;box((x0+(i-(nx-1)/2)*s,y,z0+(j+.5)*s),(s*.995,d,s*.995),mat(random.choice(c),.75,bump=.15,bs=9),.035*s,seg=2)
SH=lambda c:[sh(c,k) for k in(.84,.93,1,1.08)]
BL=[('#7a4f2e','#4fae52'),('#b98448',0),('#8e98ab',0),('#c9574a',0),('#4d9be0',0),('#e6bc42',0),('#8a5cd0',0)]
def bloque(n):c,t=BL[n];vox(22,4,SH(c),s=.25,d=1,top=SH(t) if t else None)
def minion(c1='#7a2f44',c2='#4a1a2c',gem='#ff6a5a'):
    R1=mat(c1,.9,bump=.3,bs=30,sheen=.4);lathe([(0,0),(.95,0),(1,.15),(.85,.9),(.6,1.7),(.45,2.0),(0,2.1)],R1,n=48);soft((0,.05,2.35),(1.45,1.4,1.4),R1,.95);ball((0,-.3,2.3),.52,mat('#0c0610',.6),s=(1,.7,1))
    for s in(-1,1):ball((s*.2,-.62,2.34),.1,mat(gem,.3,e=16));soft((s*.95,-.15,1.35),(.5,.6,1.1),R1,.8,rot=(20,s*18,0));ball((s*1.08,-.5,.95),.2,mat('#e8c39a',.6))
    ring((0,0,.95),.86,.09,mat('#e0a83c',.3,1),rot=(0,0,0));g=mat('#8a5a30',.7);cyl((1.2,-.65,.1),(1.2,-.55,3.2),.09,g);poly([(-.6,-.3),(.05,-.45),(.05,.45),(-.6,.3),(-.75,0)],.12,mat('#c3cbd8',.25,1),(1.2,-.55,2.95),bev=.03)
def torre():
    S=[mat(c,.85,bump=.4,bs=14) for c in SH('#7c879b')];lathe([(0,0),(1.5,0),(1.5,.4),(1.2,.6),(0,.6)],S[1],n=8)
    for j in range(9):
        for i in range(12):a=(i+(j%2)/2)/12*2*pi;r=1.1-j*.035;box((math.cos(a)*r,math.sin(a)*r,.8+j*.42),(.36,.56,.4),random.choice(S),.05,rot=(0,0,math.degrees(a)))
    lathe([(0,4.4),(1.05,4.4),(1.35,4.8),(1.35,5.1),(0,5.1)],S[2],n=12)
    for i in range(8):a=i/8*2*pi;box((math.cos(a)*1.15,math.sin(a)*1.15,5.35),(.4,.45,.5),S[1],.05,rot=(0,0,math.degrees(a)))
    for a in range(3):b=a/3*2*pi;tube([(math.cos(b)*.7,math.sin(b)*.7,5.1),(math.cos(b)*.9,math.sin(b)*.9,6.1),(math.cos(b)*.35,math.sin(b)*.35,6.8)],.09,mat('#e0a83c',.3,1),smooth=True)
    lathe([(0,5.6),(.55,6.4),(0,7.4)],mat('#6fd6ff',.1,e=7,coat=1),n=6)
def gkart(part):
    red=mat('#d8232f',.25,coat=1);bk=mat('#17181d',.7);mt=mat('#aab0ba',.3,1);wh=mat('#f2f3f6',.3,coat=1)
    if part==0:
        soft((0,.3,.75),(2.7,4,.8),red,.35);soft((0,-1.5,.85),(3.0,.9,.7),red,.4);box((0,-1.98,.8),(1.7,.08,.32),mat('#8f1420',.4),.03)
        for s in(-1,1):
            for y,r,w in((-1.2,.72,.85),(1.8,.58,.6)):
                cyl((s*(1.95-w/2),y,r),(s*(1.95+w/2),y,r),r,bk,.14);cyl((s*(1.95-w/2-.01),y,r),(s*(1.95+w/2+.02),y,r),r*.5,mt,.04);[box((s*1.95,y+math.sin(a*.35)*r,r+math.cos(a*.35)*r),(w*.96,.06,.06),bk,0,rot=(-a*20,0,0)) for a in range(18)]
            cyl((s*.62,-1.9,.62),(s*.62,-2.35,.68),.2,mt,.03);cyl((s*.62,-2.3,.68),(s*.62,-2.36,.69),.15,mat('#2a0d08',.8,e=.4),0);box((s*1.05,-2.0,1.0),(.55,.08,.2),mat('#ff3a2a',.3,e=9),.03);tube([(s*1.15,-1.5,1.1),(s*1.15,-1.75,1.95)],.07,mt)
        box((0,-1.8,2.0),(3.6,.75,.1),red,.04,rot=(8,0,0));[box((s*1.8,-1.8,2.05),(.08,.9,.5),wh,.03) for s in(-1,1)];soft((0,-.7,1.5),(1.5,.35,1.5),bk,.4);box((0,-2.02,1.35),(.75,.06,.4),wh,.03);text('27',.36,(0,-2.06,1.35),mat('#17181d',.5))
    else:
        g=mat('#d4d4d4',.6,bump=.1);soft((0,-.45,2.0),(1.35,.9,1.35),g,.6);[tube([(s*.6,-.4,2.35),(s*.95,.1,1.95),(s*.5,.7,1.75)],.2,g,smooth=True) for s in(-1,1)];ball((0,-.35,3.1),.72,mat('#d4d4d4',.2,coat=1),s=(1,1.08,1))
def gkart2():
    ball((0,-.35,3.1),.735,mat('#f5f5f7',.2,coat=1),s=(.3,1.085,1));box((0,-1.02,2.75),(1,.3,.14),mat('#22252c',.4),.05,rot=(-25,0,0))
def moneda(i):
    G=mat('#ffc02a',.22,1);D=mat('#d98a10',.3,1)
    with at((0,0,1),(0,0,i*30)):
        cyl((0,-.13,0),(0,.13,0),1,G,.05);[ring((0,s*.13,0),.8,.05,G) for s in(-1,1)]
        for s in(-1,1):text('$',1.25,(0,s*.15,0),D,rot=(90,0,0 if s<0 else 180),d=.03)
def aceite():pass
def llantas():
    for j in range(3):lathe([(.5,.05),(.85,0),(1,.15),(1,.5),(.85,.62),(.5,.57),(.42,.3),(.5,.05)],mat(('#1c1d22','#e8e8ea','#1c1d22')[j],.75,bump=.2),(rnd(-.05,.05),0,j*.62))
def cono():
    o=mat('#ff5a14',.45,coat=.2);w=mat('#f6f6f6',.4);box((0,0,.08),(1.7,1.7,.16),o,.06);lathe([(0,.1),(.68,.1),(.5,.8),(.0,.8)],o);lathe([(.5,.8),(.34,1.4),(0,1.4)],w);lathe([(.34,1.4),(.15,2.15),(.06,2.2),(0,2.2)],o)
def caja():
    w=wood('#8a5a2c','#b07a40','#c79556');d=wood('#6f4520','#8a5a2c','#a06c38');box((0,0,1),(1.9,1.9,1.9),w,.02)
    for s in(-1,1):
        for x in(-1,1):box((x*.92,s*.97,1),(.26,.12,2),d,.03);box((s*.97,x*.92,1),(.12,.26,2),d,.03)
        for z in(.13,1.87):box((0,s*.98,z),(2.06,.14,.26),d,.03);box((s*.98,0,z),(.14,2.06,.26),d,.03)
        box((0,s*.98,1),(.24,.1,2.2),d,.02,rot=(0,s*45,0))
def soldado(red):
    c='#c8303a' if red else '#2f6fe0';C=mat(c,.85,bump=.3,bs=50);K=mat('#23262d',.6);H=mat(sh(c,.75),.45,coat=.3);sk=mat('#c98d62',.6,sss=.1)
    soft((0,0,1.35),(1.5,.9,1.7),C,.55);soft((0,-.2,1.4),(1.35,.85,1.2),K,.35);[box((x,-.66,1.1),(.32,.16,.42),mat('#33373f',.7),.05) for x in(-.4,0,.4)]
    ball((0,-.05,2.65),.5,sk,s=(.92,1,1.08));ball((0,.02,2.78),.6,H,s=(1,1.08,.92));soft((0,-.48,2.72),(.86,.3,.3),mat('#7fd8ff' if not red else '#ffb040',.08,coat=1),.5);soft((0,-.42,2.35),(.6,.34,.34),K,.6)
    for s in(-1,1):tube([(s*.75,0,2.0),(s*1.0,-.5,1.45),(s*.3,-1.0,1.75)],.2,C,smooth=True);ball((s*.3,-1.05,1.75),.18,K)
    box((.1,-1.2,1.85),(.2,1.7,.28),K,.04);cyl((.1,-2.0,1.88),(.1,-2.6,1.88),.07,K);cyl((.1,-1.4,2.1),(.1,-.7,2.1),.1,K);ball((.1,-1.42,2.1),.085,mat('#ff3030',.2,e=5))
def arbusto():
    G=[mat(c,.8,bump=.4,bs=12) for c in('#2f7a35','#3f9244','#57ab52','#266a30')]
    for i in range(240):
        a=rnd(0,2*pi);b=rnd(0,1);r=1.0;x=math.cos(a)*r*(1-b*b)**.5*1.5;y=math.sin(a)*(1-b*b)**.5*.9;z=b*1.15;ball((x,y,z),.2,random.choice(G),s=(1,.35,.7),rot=(rnd(0,180),rnd(0,90),rnd(0,180)),n=6)
    ball((0,0,.05),1,G[3],s=(1.4,.8,1.05),n=16)
def cofre():
    w=wood('#5a3318','#7c4a24','#95602f');g=mat('#f0b32c',.25,1);box((0,0,.7),(2.6,1.7,1.4),w,.05)
    with at((0,.85,1.4),(-58,0,0)):cyl((-1.3,-.85,0),(1.3,-.85,0),.85,w,.03)
    [box((x,0,.7),(.22,1.78,1.46),g,.03) for x in(-1,1)];box((0,-.9,1.1),(.5,.12,.55),g,.04)
    for i in range(46):cyl((x:=rnd(-1.1,1.1),y:=rnd(-.65,.65),z:=1.35+rnd(0,.35)-abs(x)*.15),(x+rnd(-.06,.06),y,z+.07),.2,mat('#ffc83a',.2,1),.01,n=20)
def fantasma(k):
    W=mat('#e6ebff',.5,sss=.4,e=.5 if k<2 else .25);bm=bmesh.new();N=72;Z=26;V=[]
    for j in range(Z+1):
        u=j/Z;row=[]
        for i in range(N):
            a=i/N*2*pi
            if u<.35:t=u/.35*pi/2;r=math.sin(t)*1.0;z=3.0+math.cos(t)*1.0
            else:v=(u-.35)/.65;r=1.0+.35*v+.16*v*math.sin(a*7+1);z=3.0*(1-v)+.25*v*math.sin(a*3+.6)+.15
            row.append(bm.verts.new((math.cos(a)*r,math.sin(a)*r*.8,z)))
        V.append(row)
    for a,b in zip(V,V[1:]):
        for i in range(N):bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3);bm_obj(bm,W)
    for s in(-1,1):tube([(s*.95,-.1,2.4),(s*1.5,-.6,2.3 if k<2 else 3.0),(s*1.7,-1.0,2.1 if k<2 else 3.6)],.24,W,smooth=True);ball((s*1.7,-1.0,2.1 if k<2 else 3.6),.27,W)
    if k:
        D=mat('#07030c',.7);[ball((s*.36,-.72,3.15),.24,D,s=(.85,.5,1.35)) for s in(-1,1)];ball((0,-.86,2.45),.2 if k==1 else .42,D,s=(.8,.4,1.4))
        if k==2:[ball((s*.36,-.86,3.12),.09,mat('#ff2a30',.2,e=26)) for s in(-1,1)];[poly([(-.07,0),(.07,0),(0,-.22)],.05,mat('#ffffff',.3),(x,-1.04,2.92-abs(x)*.5),bev=.01) for x in(-.18,0,.18)]
def jefe(p):
    A=mat('#3b4152',.35,.9,bump=.15,bs=12);A2=mat('#6b7488',.28,1);G=mat('#d69a2c',.28,1);F=mat('#ff7a1e',.4,e=22);K=mat('#111219',.8)
    if p==1:
        g=mat('#d8dfee',.18,1);poly([(-.32,.6),(-.27,5.4),(0,6.2),(.27,5.4),(.32,.6)],.16,g,bev=.07);box((0,-.09,2.9),(.09,.03,4.2),mat('#ff8a28',.4,e=10),0);box((0,0,.55),(1.7,.34,.28),G,.08);[ball((s*.9,0,.55),.22,G) for s in(-1,1)];cyl((0,0,-.8),(0,0,.5),.14,wood('#3a2012','#54301a','#6d4224'),.02);ball((0,0,-.95),.24,G);return
    poly([(-1.9,0),(-2.2,1.6),(-1.7,4.4),(1.7,4.4),(2.2,1.6),(1.9,0),(1.1,.35),(.4,0),(-.5,.4),(-1.2,.05)],.12,mat('#6d1420',.95,sheen=.6,bump=.3,bs=14),(0,.85,.2),bev=.03)
    for s in(-1,1):cyl((s*.62,0,.2),(s*.6,0,2.0),.46,A,.08);cyl((s*.62,-.05,1.1),(s*.61,-.05,1.4),.55,A2,.06);soft((s*.66,-.3,.18),(.8,1.4,.42),A2,.5)
    soft((0,0,3.2),(2.7,1.6,2.5),A,.45);soft((0,-.55,3.6),(2.0,.8,1.3),A2,.5);poly([(-1.0,.5),(0,-.35),(1.0,.5),(1.0,.2),(0,-.7),(-1.0,.2)],.14,G,(0,-1.0,3.55));box((0,0,2.05),(2.5,1.6,.35),G,.1);poly([(-.6,0),(.6,0),(.45,-1.2),(0,-1.5),(-.45,-1.2)],.12,mat('#6d1420',.9),(0,-.85,1.95))
    for s in(-1,1):
        ball((s*1.6,0,4.15),.8,A2,s=(1,1,.8));[lathe([(.2,0),(.12,.45),(0,.95)],G,(s*(1.45+i*.35),0,4.6-i*.18),rot=(0,s*(15+i*28),0),n=16) for i in range(3)];tube([(s*1.75,0,3.9),(s*2.05,-.25,2.9),(s*1.85,-1.0,2.2)],.36,A,smooth=True);soft((s*1.82,-1.1,2.15),(.72,.8,.7),A2,.6)
    soft((0,-.05,5.0),(1.2,1.25,1.35),A2,.6);box((0,-.66,5.0),(.92,.14,.24),K,.03);[ball((s*.25,-.72,5.0),.11,F) for s in(-1,1)];[box((x,-.68,4.65),(.05,.08,.34),K,0) for x in(-.24,-.08,.08,.24)]
    ring((0,-.05,5.5),.66,.11,G,rot=(0,0,0));[lathe([(.15,0),(.09,.5),(0,.95 if i%2 else .7)],G,(math.cos(i/8*2*pi)*.64,-.05+math.sin(i/8*2*pi)*.64,5.5),n=12) for i in range(8)]
    for i in range(12):ball((rnd(-1.2,1.2),-.82,rnd(2.5,4)),.035,F,n=8)
def regalo():
    r=mat('#e8364a',.35,coat=.5);g=mat('#ffd04a',.25,.6);box((0,0,.85),(1.8,1.8,1.7),r,.08);box((0,0,1.75),(2.0,2.0,.42),r,.08);box((0,0,1.0),(.42,2.04,2.0),g,.02);box((0,0,1.0),(2.04,.42,2.0),g,.02);[ring((s*.42,0,2.25),.38,.13,g,s=(1.2,.7,1),rot=(90,s*25,0)) for s in(-1,1)];ball((0,0,2.05),.2,g)
def bomba():
    ball((0,0,1),1,mat('#1c2130',.25,.3,coat=1));cyl((0,0,1.9),(0,0,2.2),.3,mat('#39404f',.4,.8),.04);tube([(0,0,2.2),(.15,0,2.6),(.55,0,2.75)],.07,mat('#c9a878',.9),smooth=True);ball((.6,0,2.78),.17,mat('#ffb040',.3,e=25))
def corazon():
    P=[(16*math.sin(t)**3/16,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in[i/60*2*pi for i in range(60)]];poly(P,.7,mat('#ff3d6e',.2,coat=1),(0,0,1.1),bev=.3,seg=8)
def gema():
    M=mat('#25c4e6',.05,e=.25,coat=1);lathe([(0,0),(1,1.15),(.62,1.6),(0,1.6)],M,n=8)
def canasta():
    g=mat('#7c4dff',.35,coat=.8);w=mat('#f3f4f8',.35,coat=.6);lathe([(0,0),(1.5,0),(2.0,1.35),(2.12,1.4),(2.12,1.6),(1.86,1.6),(1.38,.16),(0,.16)],g,n=80);ring((0,0,1.5),2.02,.14,w,rot=(0,0,0));poly(circ(.55),.12,w,(0,-1.8,.78),rot=(72,0,0));poly([(-.18,-.28),(.32,0),(-.18,.28)],.1,mat('#e8364a',.3),(0,-1.88,.8),rot=(72,0,0))
def mena(k):
    vox(4,4,SH('#767d89'),s=.5,d=.5)
    c={1:('#58e6fa',2.2),2:('#ffc62e',.4),3:('#ff6a1e',9),4:('#e03848',1.2)}.get(k)
    if c:
        M=mat(c[0],.15,.5 if k==2 else 0,e=c[1],coat=1);random.seed(k*5)
        for x,z in((-.55,1.45),(.5,1.5),(-.1,.95),(-.62,.42),(.6,.55),(.1,.25),(.25,1.15)):ball((x,-.26,z),rnd(.15,.24),M,s=(1,.7,1),rot=(rnd(0,90),0,rnd(0,90)),n=3)
def semaforo():
    b=mat('#1a1c22',.4,coat=.4);box((0,0,1),(9.4,.7,2.2),b,.2);box((0,.1,2.6),(.3,.3,1.4),mat('#8b929e',.3,1),.03)
    for i in range(5):cyl(((i-2)*1.8,-.3,1),((i-2)*1.8,-.42,1),.78,mat('#33363f',.35,.6),.03);ball(((i-2)*1.8,-.3,1),.66,mat('#2a1012',.2,coat=1),s=(1,.35,1))
def carta(k):
    if k:box((0,0,1.4),(2.1,.14,2.8),mat('#fbfaf5',.4,coat=.3),.06)
    else:
        box((0,0,1.4),(2.1,.14,2.8),mat('#3b2a8c',.35,coat=.6),.06);poly(rr(1.8,2.5,.15,z=1.4),.03,mat('#ffc83a',.25,1),(0,-.08,0),holes=[rr(1.66,2.36,.1,z=1.4)],bev=.005);poly(circ(.5,z=1.4),.05,mat('#ffc83a',.25,1),(0,-.08,0));poly([(-.17,1.12),(.32,1.4),(-.17,1.68)],.05,mat('#3b2a8c',.35),(0,-.12,0))
# ---- fondos
def cielo(c,e=1.6,y=60,s=160):box((0,y,20),(s,.1,90),mat(c,1,e=e),0)
def pasto(cs,w,d,y0=0,n=2600,h=.5):
    M=[mat(c,.9) for c in cs];bm=[bmesh.new() for _ in M]
    for i in range(n):
        b=bm[i%len(M)];x,y=rnd(-w/2,w/2),y0+rnd(0,d);a=rnd(0,pi);q=rnd(.4,1)*h;v=[b.verts.new(p) for p in((x-math.cos(a)*.05*h,y-math.sin(a)*.05*h,0),(x+math.cos(a)*.05*h,y+math.sin(a)*.05*h,0),(x+rnd(-.3,.3)*h,y+rnd(-.3,.3)*h,q))];b.faces.new(v)
    for b,m in zip(bm,M):bm_obj(b,m,smooth=0)
def arbol(x,y,s=1,cs=('#2c6b3a','#3a8148','#4f9a55')):
    with at((x,y,0),(0,0,rnd(0,360)),s):
        cyl((0,0,0),(0,0,2.4),.28,wood('#4a2f1a','#6a4527','#7d5633',axis='Z'),.02,r2=.18)
        for i in range(12):a=rnd(0,2*pi);r=rnd(0,1.1);ball((math.cos(a)*r,math.sin(a)*r,rnd(2.4,4.2)),rnd(.6,1.05),mat(random.choice(cs),.9,bump=1,bs=9),n=14)
def f_bloque():
    cielo('#8fcfff',1.5)
    for i in range(-16,17):
        for j in range(-9,9):
            h=round((math.sin(i*.45+j*.3)+math.sin(i*.21-j*.6)+2.1)*max(0,j)*.33);x,y=i*1.6,6+j*2.4
            for k in range(max(0,h-1),h+1):box((x,y,k*1.0),(1.59,2.39,1.0),mat(random.choice(SH('#58ad50' if k==h else '#80563a')),.85),.03,seg=1)
            if random.random()<.1 and j>1:
                box((x,y,h+1.5),(.5,.5,2),mat('#5f3f26',.9),.02);[box((x+a*.8,y+b*.8,h+3+c*.8),(.8,.8,.8),mat(random.choice(SH('#2f7d3d')),.9),.02,seg=1) for a in(-1,0,1) for b in(-1,0,1) for c in(0,1) if random.random()<.85]
    for i in range(7):
        x,z=rnd(-24,24),rnd(13,19);[box((x+a*1.6,34,z+b*.8),(1.6,1.6,.8),mat('#ffffff',1,e=1),0) for a in range(-2,3) for b in(0,1) if random.random()<.7]
    return dict(c=((0,-24,8.4),(0,0,7.2),40),sun=((-20,-20,34),14000,'#fff0d0'),w=1.0)
def f_titan():
    cielo('#5f9a8c',.5);box((0,20,-.1),(80,80,.2),mat('#4c7a40',1,bump=1,bs=4),0);pasto(('#5c9048','#4c7f3e','#74a853'),44,34,-10,9000,.55)
    poly([(-9,-14),(9,-14),(6.2,2),(7.4,14),(4,34),(-1,34),(1.4,14),(-1.4,2)],.12,mat('#b59a6a',1,bump=1,bs=3),(0,0,0),rot=(0,0,0));[ball((rnd(-5,5),rnd(-9,12),.02),rnd(.1,.34),mat(random.choice(SH('#9c9484')),.9),s=(1,1,.5),n=8) for _ in range(46)]
    for i in range(34):s=random.choice((-1,1));y=rnd(4,34);arbol(s*rnd(8.5,22),y,rnd(.9,1.5))
    for s in(-1,1):arbol(s*11.4,-2,1.15)
    with at((7.6,9,0),(0,0,0),1.25):torre()
    return dict(c=((0,-24,12),(0,4,2.2),40),sun=((-16,-16,30),11000,'#ffe9c0'),w=.8)
def f_kart():
    cielo('#8ec6f5',1.3,y=110,s=320);M=[mat(c,1,bump=.8,bs=.5) for c in('#6f86b0','#8397bd','#5b75a0')]
    for i in range(11):x=(i-5)*17+rnd(-3,3);h=rnd(10,20);lathe([(rnd(12,16),0),(5,h*.55),(1.2,h*.94),(0,h)],M[i%3],(x,96,0),n=9);lathe([(3.1,h*.74),(1.2,h*.945),(0,h*1.01)],mat('#f3f6ff',.9),(x,95.7,0),n=9)
    box((0,40,-.2),(320,140,.2),mat('#5da955',1,bump=.6,bs=1),0)
    for i in range(46):arbol(rnd(-60,60),rnd(46,84),rnd(1.1,1.9))
    for s in(-1,1):
        for k in range(5):box((s*20,40,2+k*.9),(16,1+0*k,.5),mat(('#d8dbe4','#c23a44')[k%2],.6),.02);[ball((s*20+rnd(-7.5,7.5),39.6,2.7+k*.9),.3,mat(random.choice(('#e8b84a','#4d9be0','#f3f3f3','#d8434c','#57ab52')),.8),n=8) for _ in range(22)]
    poly(rr(26,2.4,.2),.4,mat('#c8202c',.5),(0,42,10.5));text('GRAN CIRCUITO',1.5,(0,41.7,10.5),mat('#ffffff',.5));[box((s*12.4,42,5),(.6,.6,11),mat('#dfe3ea',.4,.5),.05) for s in(-1,1)]
    return dict(c=((0,-30,5),(0,40,6.1),42),sun=((-60,-40,90),160000,'#fff0d0'),w=1.0,h=300)
def palmera(x,y,s=1):
    with at((x,y,0),(0,0,rnd(-30,30)),s):
        P=[(.0,0,0),(.4,0,2),(1.1,0,4.2),(2.1,0,6)];tube(P,.24,mat('#8a6a45',.9,bump=1,bs=8),smooth=True)
        for i in range(11):
            a=i/11*2*pi;L=2.9;bm=bmesh.new();V=[]
            for j in range(9):u=j/8;r=u*L;z=6+.8*math.sin(u*2.2)-u*u*2.2;w=.42*math.sin(pi*min(1,u*.9+.1));V.append([bm.verts.new((2.1+math.cos(a)*r-math.sin(a)*q*w,math.sin(a)*r+math.cos(a)*q*w,z-abs(q)*.22)) for q in(-1,0,1)])
            for p,q in zip(V,V[1:]):bm.faces.new((p[0],p[1],q[1],q[0]));bm.faces.new((p[1],p[2],q[2],q[1]))
            bm_obj(bm,mat(('#3f9244','#57a84e','#2f7a38')[i%3],.7))
def f_royal():
    cielo('#9ad6f2',1.35,y=120,s=360);box((0,70,-.35),(360,120,.1),mat('#1c8fb8',.12,bump=.5,bs=1.2,coat=.6),0);box((0,-4,-.3),(160,44,.6),mat('#e6cf98',1,bump=.7,bs=2),.3);box((0,-14,-.2),(160,30,.55),mat('#8fae58',1,bump=1,bs=3),.2);pasto(('#86ab4e','#9dbd60','#74984a'),46,20,-18,9000,.5)
    for x,z in((-46,9),(52,7),(20,5)):lathe([(24,0),(12,z*.6),(3,z),(0,z)],mat('#6b93a8',1),(x,112,0),n=12)
    for x,y,s in((-13,2,1.1),(12.5,3,1.2),(-7,10,.8),(5,12,.75),(17,8,.9)):palmera(x,y,s)
    with at((-3.4,12,0),(0,0,14)):box((0,0,1.6),(5,3,3.2),wood('#9a7a55','#b8966c','#cfae82'),.05);poly([(-3,0),(0,2),(3,0)],3.6,mat('#b04a38',.8),(0,0,3.2));box((0,-1.55,1.1),(1.1,.1,2.2),mat('#4a3322',.8),.02)
    [ball((rnd(-16,16),rnd(-10,6),0),rnd(.2,.6),mat('#a59c8c',.95,bump=.6,bs=5),s=(1.2,1,.7),n=10) for _ in range(12)]
    return dict(c=((0,-28,7.5),(0,6,2.6),40),sun=((-30,-30,44),26000,'#fff0cc'),w=1.0)
def f_atico():
    w=wood('#2c1c14','#4a3022','#5d3e2c',axis='Z');f=wood('#2a1a12','#44291a','#57382a',axis='Y');D=30
    for i in range(-5,6):box((i*.9,D/2-4,0),(.88,D+8,.2),f,.02)
    for s in(-1,1):
        for j in range(17):y=j*2-6;box((s*4.5,y,3.6),(.2,1.97,7.4),mat(('#4a3a58','#43344f')[j%2],.95,bump=.4,bs=5),.02)
        box((s*4.4,D/2-4,1.3),(.24,D+8,.16),w,.03);[box((s*4.42,j*1-6,.65),(.12,.94,1.3),w,.03) for j in range(34)]
        for j,y in enumerate((2,9,17)):
            box((s*4.35,y,4),(.12,1.9,2.4),mat('#b08a3e',.4,.8),.05);box((s*4.27,y,4),(.06,1.5,2.0),mat(('#2a2f28','#30242c','#22303a')[j],.7),0);ball((s*4.22,y,4.3),.34,mat('#8f7f86',.9),s=(.1,1,1.2));soft((s*4.22,y,3.5),(.08,1.1,.9),mat('#3a2530',.9),.6)
        for y in(-1,5.5,13):cyl((s*4.3,y,4.2),(s*3.9,y,4.2),.06,mat('#8a6a2c',.4,.9));cyl((s*3.9,y,4.2),(s*3.9,y,4.7),.1,mat('#e8dcc0',.7));ball((s*3.9,y,4.85),.09,mat('#ffb04a',.3,e=40),s=(1,1,1.7));area((s*3.7,y,4.95),(0,y,2),.3,46,'#ff9a3c')
    for i in range(14):y=i*2.3-5;box((0,y,6.6),(9.2,.4,.5),w,.05)
    box((0,D/2-4,7),(9.2,D+8,.1),mat('#241a2c',.95),0);box((0,D-3,3.3),(9.2,.2,6.8),mat('#4a3a58',.95,bump=.4,bs=5),0);d=wood('#5a3018','#7a4626','#8f5a34',axis='Z');box((0,D-3.2,2.5),(3.1,.2,5.0),mat('#2a1a12',.7),.06);box((0,D-3.35,2.4),(2.6,.16,4.7),d,.05);[box((x,D-3.45,z),(.9,.08,1.7),mat('#4f2c18',.7),.05) for x in(-.62,.62) for z in(1.2,3.5)];ball((1.05,D-3.5,2.3),.13,mat('#ffcf50',.2,1));box((0,D-3.42,.13),(2.6,.05,.1),mat('#ffd070',.3,e=30),0)
    r=mat('#5f1620',.98,sheen=.5,bump=.5,bs=20);box((0,D/2-5,.13),(3.0,D+4,.05),r,.01);[box((s*1.4,D/2-5,.16),(.12,D+4,.03),mat('#c9983a',.6,.5),0) for s in(-1,1)];area((0,D-5,5),(0,D-3,2),2,120,'#ffcf80')
    return dict(c=((0,-7.5,3.1),(0,20,3.0),24),sun=0,w=.3)
def f_ceniza():
    cielo('#c8481c',1.1);S=[mat(c,.9,bump=.6,bs=5) for c in('#4a3d42','#5a4a4e','#3c3238')]
    for x in(-15,-8.6,8.6,15):
        for j in range(13):cyl((x,8,j*1.1),(x,8,j*1.1+1.08),1.25-.02*j,random.choice(S),.08,n=10)
        lathe([(1.3,0),(2,.7),(2,1.2),(0,1.2)],S[1],(x,8,14.2),n=10)
    for i in range(-14,15):
        for j in range(-6,12):box((i*2.2+(j%2)*1.1,j*2,-.15+rnd(-.05,.05)),(2.12,1.92,.3),random.choice(S),.07,seg=2)
    for i in range(-7,8):
        h=rnd(6,16);box((i*5,34,h/2),(4.4,3,h),mat('#3b2026',1),.05);lathe([(3,0),(0,rnd(3,6))],mat('#2c171d',1),(i*5,34,h),n=8);[box((i*5+rnd(-1.4,1.4),32.4,rnd(2,h-1)),(.5,.1,.9),mat('#ffa040',.5,e=14),0) for _ in range(3)]
    for i in range(9):s=(-1)**i;y=rnd(-6,6);box((s*rnd(8,13),y,.5),(rnd(1,2),rnd(1,2),rnd(.6,1.4)),random.choice(S),.15,rot=(rnd(-15,15),rnd(-15,15),rnd(0,90)))
    for s in(-1,1):cyl((s*6.8,5,0),(s*6.8,5,2.2),.14,mat('#23252d',.5,.9));lathe([(.2,2),(1.1,2.5),(1.2,3),(1,3),(.2,2.3)],mat('#2b2d36',.4,.9),(s*6.8,5,0));[ball((s*6.8+rnd(-.5,.5),5+rnd(-.3,.3),3.1+k*.4),.55-k*.09,mat('#ff7a1e',.5,e=16),s=(1,1,1.5),n=10) for k in range(5)];area((s*6.8,3.6,4),(0,0,1),1,900,'#ff8a3a')
    return dict(c=((0,-22,5.2),(0,6,5.6),36),sun=((14,24,26),9000,'#ff9a5a'),w=.35)
def f_neo():
    box((0,60,20),(200,.1,120),mat('#3a1450',1,e=1.1),0);box((0,20,-.1),(80,90,.2),mat('#141222',.12,.2,var=.1,bs=.6,coat=1),0);NE=['#ff3d8f','#2fe0f5','#ffcf3a','#8b5cf6','#46e08a']
    for s in(-1,1):
        for j in range(7):
            y=j*6-4;w=rnd(5,7);h=rnd(13,30);x=s*(7.5+w/2+rnd(0,1.2)+j*.15);box((x,y,h/2),(w,5.5,h),mat(random.choice(('#1c1a33','#231c3d','#181a2e')),.4,.3),.1)
            for k in range(int(h/1.3)):
                for q in range(4):
                    if random.random()<.55:box((x-s*(w/2+.02),y-2+q*1.3,1.4+k*1.3),(.06,.8,.6),mat(random.choice(('#ffd48a','#7fe4ff','#ff9ad0')),.5,e=rnd(1,4)//1),0)
            c=random.choice(NE);box((x-s*(w/2+.7),y-1,rnd(5,11)),(1.3,.25,rnd(2.4,5)),mat('#0c0b16',.5),.06);b=mat(c,.4,e=14);z=rnd(4,10);[box((x-s*(w/2+.7),y-1.2,z+k*.8),(.95,.08,.45),b,.03) for k in range(4)];box((x-s*(w/2+.05),y,3),(.1,5.4,.14),mat(random.choice(NE),.4,e=12),0)
    for i in range(9):h=rnd(16,42) if abs(i-4)>1 else rnd(8,12);box(((i-4)*7,56,h/2),(6,3,h),mat('#241a44',.8),0);[box(((i-4)*7+rnd(-2.4,2.4),54.4,rnd(3,h-2)),(.7,.1,.4),mat(random.choice(NE),.5,e=5),0) for _ in range(14)]
    for x in(-1.6,1.6):[box((x*1.2,y*3,0.02),(.16,1.6,.02),mat('#ffcf3a',.5,e=3),0) for y in range(-3,14)]
    cyl((0,59,19),(0,58.8,19),8.5,mat('#ff7ab0',.6,e=3.4),0)
    return dict(c=((0,-20,4.2),(0,10,7.0),28),sun=0,w=.35,ar=[((0,-6,14),(0,6,0),8,1600,'#c060ff')])
def f_chat():
    box((0,9,10),(60,.2,40),mat('#4a2f63',.95,bump=.4,bs=4),0);w=wood('#4a2a17','#6f4226','#8a5836')
    for z in(4.5,9,13.5):
        box((0,8,z),(24,1.8,.3),w,.05)
        for x in range(-11,12):
            if random.random()<.75:h=rnd(1.4,2.7);box((x+rnd(-.2,.2),8,z+.15+h/2),(rnd(.4,.9),1.2,h),mat(random.choice(('#e2574c','#3f7fc4','#f0b440','#58a878','#efe8da','#8a62b8')),.6),.04)
            elif random.random()<.5:ball((x,7.8,z+.75),.6,mat(random.choice(('#ffd070','#ff7ab0','#6fe0ff')),.4,e=7))
    for i in range(34):x=(i-16.5)*.8;ball((x,6.6,17.6-abs(math.sin(i*.42))*1.6),.13,mat('#ffc870',.4,e=30))
    for s in(-1,1):ball((s*10,6,3),1.2,mat('#ff9ad0' if s<0 else '#8fd0ff',.4,e=5))
    return dict(c=((0,-22,9),(0,8,9),46),sun=((-10,-14,20),2600,'#ffd0b0'),w=.3,dof=9)
def f_mina():
    S=[mat(c,1,bump=.6,bs=4) for c in SH('#4c5060')]
    for i in range(-13,14):
        for j in range(-1,19):d=(abs(i)/11)**2+((j-9)/9)**2;y=9-min(9,d*7)+rnd(-.5,.5);box((i*1.05,y,j*1.05-1),(1.04,3,1.04),random.choice(S),.05,seg=1)
    for i in range(16):a=rnd(0,2*pi);x=math.cos(a)*rnd(7,11);z=9+math.sin(a)*rnd(7,9);y=2.5;lathe([(.25,0),(.3,.9),(0,1.5)],mat(random.choice(('#58e6fa','#b07cff','#ffcf4a')),.1,e=5),(x,y,z),rot=(rnd(30,80),0,rnd(-40,40)),n=6)
    for s in(-1,1):
        box((s*9.4,-1,8),(.9,.9,19),wood('#5a3a20','#7a5230','#8d6440',axis='Z'),.06);cyl((s*8.4,-1.6,12),(s*8.4,-1.6,13),.35,mat('#ffb04a',.4,e=20),.05);area((s*8.0,-2.2,12.5),(0,6,8),1,900,'#ffb060')
    box((0,-1,16.6),(20,1,1),wood('#5a3a20','#7a5230','#8d6440'),.06)
    return dict(c=((0,-24,8.6),(0,6,8.6),46),sun=((0,-20,20),1800,'#cfe0ff'),w=.25)
OBJ=dict(red=(lambda:soldado(1),0,8),azul=(lambda:soldado(0),0,8),minion=(minion,-10,12),minion2=(lambda:minion('#3f3a7a','#211c4a','#6fe0ff'),-10,12),kart=(lambda:gkart(0),0,20),piloto=(lambda:gkart(1),0,20),piloto2=(gkart2,0,20),llantas=(llantas,-10,16),cono=(cono,0,14),caja=(caja,-22,18),arbusto=(arbusto,0,12),cofre=(cofre,-20,18),jefe=(lambda:jefe(0),0,6),espada=(lambda:jefe(1),0,0),regalo=(regalo,-24,20),bomba=(bomba,-12,10),corazon=(corazon,0,4),gema=(gema,0,10),canasta=(canasta,0,16),semaforo=(semaforo,0,4),carta0=(lambda:carta(0),0,0),carta1=(lambda:carta(1),0,0),torre=(torre,-20,10))
for i in range(7):OBJ[f'bloque{i}']=(lambda i=i:bloque(i),0,24)
for i in range(6):OBJ[f'moneda{i}']=(lambda i=i:moneda(i),0,6)
for i in range(3):OBJ[f'fant{i}']=(lambda i=i:fantasma(i),0,0)
for i in range(5):OBJ[f'mena{i}']=(lambda i=i:mena(i),0,0)
for it in sys.argv[2:]:
    try:
        reset();random.seed(7);n=f'{OUT}/{it}.png'
        if it[:2]=='b-':
            q=globals()['f_'+it[2:]]();world(q['w']);p,t,l=q['c'];c=cam(p,t,l)
            if q['sun']:a,pw,cl=q['sun'];area(a,(0,4,2),7,pw,cl)
            for a in q.get('ar',()):area(*a)
            if q.get('dof'):c.data.dof.use_dof=True;c.data.dof.focus_distance=q['dof'];c.data.dof.aperture_fstop=.9
            setup(round(1080*K),round(q.get('h',750)*K),SPP,alpha=False,exp=.25)
        else:
            f,az,el=OBJ[it];f();P=bounds();h=max(max(p[i] for p in P)-min(p[i] for p in P) for i in(0,2));studio(h*.8)
            # el piloto usa el mismo encuadre que el kart
            if it in('kart','piloto','piloto2'):cam(Vector((0,-math.cos(R(20)),math.sin(R(20))))*40+Vector((0,-.3,1.8)),(0,-.3,1.8),36*40/5)
            else:frame_cam(az,el,110,1.03)
            s=560 if it in('jefe','espada','kart','piloto','piloto2','semaforo') or it[:4] in('bloq','fant') else 300
            setup(round(s*K),round(s*K),SPP,exp=.25)
        shoot(n);print('OK',it,flush=True)
    except Exception:
        import traceback;print('FALLO',it,traceback.format_exc()[-400:],flush=True)
