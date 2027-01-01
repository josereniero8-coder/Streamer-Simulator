# Las cuatro placas de seguidores: cada una con su forma, sus materiales y más trabajo que la anterior.
# uso: RUBIK=<fredoka en .ttf> python placas.py salida [ver] [1 2 3 4]   -> plq1..4.glb (después pasan por opt.mjs); con "ver", fotos de prueba; con "foto", los retratos de img/
# El nombre del canal se escribe en el juego sobre la chapa lisa de cada una: NOM dice dónde va (centro z, ancho, alto, y).
import sys
from kit import *
import kit,types
sys.modules.setdefault('repi',types.ModuleType('repi')) # no hace falta, y repi y glb se piden uno al otro
import glb
NOM={1:(.80,1.16,.25,-.262),2:(.50,1.62,.28,-.222),3:(.80,1.66,.30,-.36),4:(.86,1.86,.32,-.345)}
M=mat
def moldura(P,prof,ma,tapa=None,cen=None):
    """marco que sigue el contorno P (antihorario); prof: (cuánto entra, y). tapa: material del fondo. cen: si se da, entra hacia ese centro (para contornos con curvas cerradas)"""
    n=len(P);N=[]
    for i in range(n):
        a,b,c=(Vector(P[(i+k)%n]) for k in(-1,0,1));u,v=(b-a).normalized(),(c-b).normalized();p,q=Vector((-u.y,u.x)),Vector((-v.y,v.x));m=(p+q).normalized();N.append(m/max(.5,m.dot(p)))
    if cen:N=[Vector(((cen[0]-x)/max(a for a,_ in P),(cen[1]-z)/(cen[1]-min(b for _,b in P)))) for x,z in P]
    bm=bmesh.new();V=[[bm.verts.new((P[i][0]+N[i].x*e,y,P[i][1]+N[i].y*e)) for i in range(n)] for e,y in prof]
    for a,b in zip(V,V[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if tapa:f=bm.faces.new(V[-1]);f.material_index=1
    o=bm_obj(bm,ma)
    if tapa:o.data.materials.append(tapa)
    return o
def suave(P,k=6):
    """curva cerrada que pasa por los puntos; los que llevan un 1 al final son esquinas"""
    n=len(P);R_=[]
    for i in range(n):
        a,b,c,d=(P[(i+j)%n] for j in(-1,0,1,2));e=len(b)>2;f=len(c)>2;A,B,C,D=(Vector(q[:2]) for q in(a,b,c,d));t0=(C-B)*.5 if e else (C-A)*.5;t1=(C-B)*.5 if f else (D-B)*.5
        for j in range(k):s=j/k;q=B*(2*s**3-3*s*s+1)+t0*(s**3-2*s*s+s)+C*(3*s*s-2*s**3)+t1*(s**3-s*s);R_.append((q.x,q.y))
    return R_
def espejo(D):return D+[(-p[0],*p[1:]) for p in D[::-1] if abs(p[0])>1e-6]
def tri(r,c=.3,n=4,dx=.06):
    """triángulo de «reproducir» con las puntas redondas"""
    P=[];k=r*c
    for a in(0,120,240):
        q=R(a);C=Vector((math.cos(q),math.sin(q)))*(r-k*1.15);P+=[(C.x+dx*r+math.cos(q+R(t))*k,C.y+math.sin(q+R(t))*k) for t in[-60+120*i/n for i in range(n+1)]]
    return P
def plano(o):o['plano']=1;return o
def hoja(p,a,l,w,ma,h=.07,y=0):
    """hoja de laurel con nervio; a: hacia dónde apunta"""
    bm=bmesh.new();F=[(0,.25),(.28,.85),(.6,1),(.86,.5),(1,0)];c,s=math.cos(R(a)),math.sin(R(a));g=lambda u,v,z:bm.verts.new((p[0]+c*u*l-s*v*w,y-z,p[1]+s*u*l+c*v*w));E=[[g(u,q*e/2,0) for u,e in F[:-1]]+[None] for q in(-1,1)];T=g(1,0,.01);C=[g(u,0,h*(.5+e*.5)) for u,e in F[:-1]]
    for k,q in enumerate(E):
        for i in range(3):f=(q[i],q[i+1],C[i+1],C[i]);bm.faces.new(f if k==0 else f[::-1])
        f=(q[3],T,C[3]);bm.faces.new(f if k==0 else f[::-1])
    o=bm_obj(bm,ma);return o
def laurel(c,r,a0,a1,n,l,w,ma,y,doble=1):
    for s in(-1,1):
        tube([(c[0]+s*math.cos(R(a))*r,y-.02,c[1]+math.sin(R(a))*r) for a in[a0+(a1-a0)*i/12 for i in range(13)]],.022,ma,res=1)
        for i in range(n):
            a=a0+(a1-a0)*(i+.3)/n;k=1-.35*i/n
            for d in((-1,1) if doble else (1,)):q=a+90-d*30;X,Z=math.cos(R(a))*r,math.sin(R(a))*r;hoja((c[0]+s*X,c[1]+Z),q if s>0 else 180-q,l*k,w*k,ma,y=y-.012*(i%2))
        a=a1;hoja((c[0]+s*math.cos(R(a))*r,c[1]+math.sin(R(a))*r),a+90 if s>0 else 90-a,l*.7,w*.7,ma,y=y)
def perla(p,r,ma):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r);o=bm_obj(bm,ma);o.location=p;o.scale=(1,.7,1);o.data.shade_smooth();return o
def perlas(P,paso,r,ma,y):
    L=[(Vector(P[i])-Vector(P[i-1])).length for i in range(len(P))];T=sum(L);n=round(T/paso);i=0;ac=0
    for k in range(n):
        d=k*T/n
        while ac+L[(i+1)%len(P)]<d:i+=1;ac+=L[i%len(P)]
        a,b=Vector(P[i%len(P)]),Vector(P[(i+1)%len(P)]);q=a.lerp(b,(d-ac)/max(1e-6,(b-a).length));perla((q.x,y,q.y),r,ma)
def rayos(c,r0,r1,n,h,ma,y,lar=None):
    """sol en relieve: n crestas filosas que salen del centro"""
    bm=bmesh.new();A=[];B=[]
    for i in range(n*2):
        a=i*pi/n;t=i%2;R1=r1 if not lar or i//2%2 else r1*lar;A.append(bm.verts.new((c[0]+math.cos(a)*r0,y-h*t*.35,c[1]+math.sin(a)*r0)));B.append(bm.verts.new((c[0]+math.cos(a)*R1,y-h*t,c[1]+math.sin(a)*R1)))
    for i in range(n*2):j=(i+1)%(n*2);bm.faces.new((A[i],A[j],B[j],B[i]))
    C=[bm.verts.new((c[0]+math.cos(i*pi/n)*(r1 if not lar or i//2%2 else r1*lar),y+.03,c[1]+math.sin(i*pi/n)*(r1 if not lar or i//2%2 else r1*lar))) for i in range(n*2)]
    for i in range(n*2):j=(i+1)%(n*2);bm.faces.new((B[i],B[j],C[j],C[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return plano(bm_obj(bm,ma))
def puas(c,r,T,n,m1,m2,y,sin=None):
    """rayos sueltos en punta alrededor de un disco; T: (largo, medio ancho) que se alternan"""
    for i in range(n):
        a=i*360/n;q=R(a);l,b=T[i%2]
        if sin and sin[0]<a<sin[1]:continue
        u=Vector((math.cos(q),math.sin(q)));v=Vector((-u.y,u.x))*b;O=Vector(c)+u*r;bm=bmesh.new();V=[bm.verts.new((s.x,y-e,s.y)) for s,e in((O-v,0),(O+v,0),(O+u*l,.01),(O,.06))];[bm.faces.new(f) for f in((V[0],V[3],V[2]),(V[3],V[1],V[2]),(V[0],V[1],V[3]))];bmesh.ops.recalc_face_normals(bm,faces=bm.faces);plano(bm_obj(bm,m2 if i%2 else m1))
def estre(c,r,h,ma,y,k=.45,n=5):
    bm=bmesh.new();O=bm.verts.new((c[0],y-h,c[1]));V=[bm.verts.new((c[0]+math.sin(i*pi/n)*r*(k if i%2 else 1),y,c[1]+math.cos(i*pi/n)*r*(k if i%2 else 1))) for i in range(n*2)]
    for i in range(n*2):bm.faces.new((O,V[i],V[(i+1)%(n*2)]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=plano(bm_obj(bm,ma));return o
HIELO=['#f4fbff','#bfe6ff','#8fd0fb','#dff4ff','#a9dcff','#e9e2ff','#6fb9f0','#d3fff7']
def gema(P,h,y,T=HIELO,mesa=.52,medio=.8,s0=0):
    """piedra tallada: contorno P, mesa plana arriba y facetas que cambian de tono; es metálica para que refleje como un cristal"""
    bm=bmesh.new();n=len(P);c=sum((Vector(p) for p in P),Vector((0,0)))/n;g=lambda q,k,d:bm.verts.new((c.x+(q[0]-c.x)*k,y-d,c.y+(q[1]-c.y)*k));A=[g(p,1,0) for p in P];W=[g(p,1,h*.18) for p in P];m=[((P[i][0]+P[(i+1)%n][0])/2,(P[i][1]+P[(i+1)%n][1])/2) for i in range(n)];B=[g(q,medio,h*.66) for q in m];C=[g(p,mesa,h) for p in P];F=[]
    for i in range(n):
        j=(i+1)%n;F+=[(A[i],A[j],W[j],W[i]),(W[i],W[j],B[i]),(W[j],C[j],B[i]),(B[i],C[j],C[i]),(B[i],C[i],W[i])]
    F.append(C[::-1]);o=None
    for k,f in enumerate(F):q=bm.faces.new(f);q.material_index=0 if k==len(F)-1 else (k*5+k//5*3+s0)%len(T)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=bm_obj(bm,M(T[0],.07,1))
    for t in T[1:]:o.data.materials.append(M(t,.07,1))
    return plano(o)
def chapa(k,ma,bo,g=.05,r=.06):
    """chapa lisa para el nombre del canal, con su borde y dos remaches"""
    z,w,h,y=NOM[k];poly(rr(w+.14,h+.12,r+.03,n=3,z=z),g,bo,(0,y+g*.5+.02,0),bev=.02,seg=1);poly(rr(w,h,r,n=3,z=z),g,ma,(0,y+g/2+.004,0),bev=.012,seg=1)
    for s in(-1,1):perla((s*(w/2-.07),y,z),.032,bo)
def cifra(t,s,z,y,ma,d=.03):o=text(t,s,(0,y,z),ma,d=d);o.data.resolution_u=3;o.data.bevel_depth=.008;o.data.bevel_resolution=0;return o
# ===== 1 · BRONCE: escudo de nogal con una medalla fundida =====
def placa1():
    no=wood('#3a1f10','#5a331a','#74451f',1.6,.4,'Z',.3);br=M('#c98448',.34,1,var=.12,bs=7);cl=M('#f0b67c',.2,1);os=M('#7a4722',.5,1)
    P=suave(espejo([(0,0,1),(.55,.34),(.98,.95),(1.1,1.7),(1.06,2.42,1),(.72,2.5),(.42,2.66),(0,2.8,1)]),5)
    moldura(P,[(0,0),(0,-.10),(.03,-.15),(.09,-.17),(.13,-.15),(.15,-.12),(.20,-.12),(.23,-.15),(.27,-.16)],no,no,(0,1.5));moldura(P,[(.165,-.11),(.17,-.135),(.19,-.135),(.195,-.11)],cl,None,(0,1.5))
    c=(0,1.72);y=-.15
    lathe([(0,.05),(.50,.05),(.53,.075),(.57,.12),(.63,.13),(.67,.10),(.69,.05),(.70,0)],br,(0,y,c[1]),(90,0,0),n=40);perlas(circ(.53,40,z=c[1]),.125,.024,cl,y-.09);rayos(c,.1,.47,18,.025,os,y-.05)
    poly(tri(.33),.10,cl,(0,y-.09,c[1]),bev=.03,seg=2);laurel(c,.80,-62,10,5,.27,.13,br,y-.02,0)
    chapa(1,cl,os);cifra('1K',.32,.47,-.17,cl)
# ===== 2 · PLATA: tablero lacado con las esquinas cortadas, sol grabado y estrellas =====
def placa2():
    la=M('#0d1524',.16,.1,coat=.8);ce=M('#aab3bf',.33,1);pu=M('#eef2f7',.12,1);os=M('#59626f',.42,1);az=M('#14284a',.5,.3)
    w,h,q=1.3,3.3,.34;P=[(-w+q,0),(w-q,0),(w,q),(w,h-q),(w-q,h),(-w+q,h),(-w,h-q),(-w,q)]
    moldura(P,[(0,0),(0,-.12),(.03,-.16),(.07,-.16)],la);moldura(P,[(.07,-.13),(.07,-.20),(.10,-.235),(.15,-.235),(.18,-.20),(.18,-.16),(.215,-.16),(.215,-.185),(.235,-.185),(.235,-.13)],pu);moldura(P,[(.20,-.13),(.24,-.135)],la,la)
    c=(0,1.96);y=-.13;poly(circ(.85,48,z=c[1]),.05,ce,(0,y-.02,0),bev=.02,seg=1);rayos(c,.30,.77,36,.045,ce,y-.045);ring((0,y-.055,c[1]),.81,.035,pu,n=48,m=6);ring((0,y-.06,c[1]),.50,.03,pu,n=40,m=6);lathe([(0,.10),(.30,.095),(.44,.07),(.49,.03),(.49,0)],az,(0,y-.02,c[1]),(90,0,0),n=36)
    poly(tri(.37),.12,pu,(0,y-.16,c[1]),bev=.045,seg=2)
    for i in range(12):a=R(i*30+15);perla((math.cos(a)*.635,y-.095,c[1]+math.sin(a)*.635),.03,pu)
    for x,r,z in((0,.17,2.93),(-.42,.125,2.84),(.42,.125,2.84)):estre((x,z),r,.07,pu,y)
    for s in(-1,1):
        for z in(.36,h-.36):lathe([(0,.07),(.045,.06),(.065,.03),(.065,0)],pu,(s*.95,y,z),(90,0,0),n=12)
        tube([(s*.44,y-.02,.88),(s*.90,y-.02,.88)],.016,pu,res=1)
    chapa(2,ce,pu);cifra('10K',.38,.90,y-.03,pu)
# ===== 3 · ORO: marco tallado, terciopelo, corona y laurel doble =====
def placa3():
    or_=M('#f0b53c',.17,1);vi=M('#cf8e28',.32,1,var=.1,bs=9);cl=M('#ffe08a',.12,1);te=M('#4d0b18',.92,sheen=.6,var=.05,bs=40);ru=['#ff5a6a','#c4122c','#ff8f9a','#e0243f'];za=['#6fa8ff','#1e4fd0','#a9ccff','#2f66e6']
    w,h=3.2,4.0;P=rr(w,h,.16,n=3,z=h/2);Q=[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    moldura(P,[(0,0),(0,-.16),(.03,-.22),(.08,-.24),(.11,-.20),(.13,-.17),(.16,-.17)],vi);moldura(Q,[(.15,-.16),(.17,-.26),(.22,-.32),(.28,-.33),(.33,-.29),(.35,-.22),(.36,-.16)],or_);moldura(Q,[(.355,-.17),(.43,-.17),(.43,-.20),(.455,-.215),(.48,-.20),(.485,-.10)],vi);moldura(Q,[(.47,-.10),(.49,-.10)],te,te)
    I=rr(w-.78,h-.78,.05,n=1,z=h/2);perlas(I,.135,.036,cl,-.185)
    for sx in(-1,1): # hojas talladas en las esquinas y en los costados
        for sz in(-1,1):
            x,z=sx*(w/2-.22),h/2+sz*(h/2-.22);b=math.degrees(math.atan2(-sz,-sx))
            for d,l,v in((-45,.62,.2),(45,.62,.2),(-45,.36,.3),(45,.36,.3),(-20,.36,.13),(20,.36,.13),(0,.30,.15)):hoja((x-math.cos(R(b))*.07,z-math.sin(R(b))*.07),b+d,l,v*.72,cl if l>.4 or not d else or_,.07,y=-.30-.02*(l<.4))
            perla((x-math.cos(R(b))*.05,-.36,z-math.sin(R(b))*.05),.085,cl)
        for d in(-90,-52,52,90):hoja((sx*(w/2-.24),h/2),d if sx<0 else 180-d,.46 if abs(d)>60 else .2,.13,cl,.08,y=-.29)
        perla((sx*(w/2-.25),-.34,h/2),.07,cl)
    c=(0,2.3);y=-.10
    puas(c,.60,[(.30,.05),(.16,.035)],36,cl,or_,y);lathe([(0,.14),(.40,.135),(.47,.15),(.53,.19),(.58,.19),(.62,.14),(.64,.06),(.66,0)],or_,(0,y,c[1]),(90,0,0),n=44);perlas(circ(.505,40,z=c[1]),.13,.022,cl,y-.17)
    poly(tri(.38),.16,cl,(0,y-.20,c[1]),bev=.055,seg=2);laurel(c,.98,-78,58,9,.33,.15,or_,y-.04,1);estre((0,3.37),.14,.07,cl,y-.02)
    for s in(-1,1):estre((s*.3,3.3),.09,.05,cl,y-.02)
    # cinta con las puntas dobladas detrás de la chapa
    for s in(-1,1):poly([(s*.70,.60),(s*1.10,.52),(s*1.0,.68),(s*1.12,.86),(s*.70,.92)][::s],.03,vi,(0,-.16,0),bev=.01,seg=1)
    box((0,-.20,.80),(1.86,.14,.44),or_,.04,seg=1);chapa(3,cl,vi);cifra('100K',.36,1.17,y-.03,cl)
    # corona sobre el marco
    with at((0,-.20,3.93)):
        C=espejo([(0,.02),(.52,.08),(.60,.50),(.37,.27),(.27,.58),(.14,.30),(0,.70)]);C=C if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(C,C[1:]+C[:1]))>0 else C[::-1]
        poly(C,.16,or_,bev=.03,seg=1);tube([(-.50,-.10,.11),(0,-.12,.05),(.50,-.10,.11)],.045,cl,smooth=True,res=1);[perla((x,-.02,z),r,cl) for x,z,r in((0,.74,.075),(.27,.61,.055),(-.27,.61,.055),(.61,.53,.055),(-.61,.53,.055))]
        gema(circ(.085,8,z=.24),.08,-.08,ru,s0=1);[gema(circ(.055,6,x=s*.27,z=.22),.06,-.08,za,s0=2) for s in(-1,1)]
# ===== 4 · DIAMANTE: obsidiana y platino, un diamante enorme con su halo y una corona de cristales =====
def placa4():
    ob=M('#07090f',.08,.35,coat=1);pl=M('#dfe6ef',.13,1);po=M('#8e99a8',.3,1);lu=M('#8fe4ff',.4,e=2.4);os=M('#232a36',.34,.9)
    w,h=1.8,4.5;P=[(0,0),(1.25,.26),(w,.95),(w,3.35),(1.25,4.1),(0,h),(-1.25,4.1),(-w,3.35),(-w,.95),(-1.25,.26)]
    # cristales en abanico detrás del marco
    for i in range(-3,4):
        a=R(i*14);l=[1.22,.86,.98,.62][abs(i)];b=.19-.02*abs(i);u=Vector((math.sin(a),math.cos(a)));v=Vector((u.y,-u.x));O=Vector((math.sin(a)*1.5,2.55+math.cos(a)*1.66));Q=[O-v*b,O+v*b,O+v*b*1.15+u*l*.55,O+u*l,O-v*b*1.15+u*l*.55]
        bm=bmesh.new();A=[bm.verts.new((q.x,.0,q.y)) for q in Q];q0,q1=(O+u*.02),(O+u*l*.6);B=[bm.verts.new((q.x,-.17,q.y)) for q in(q0-v*b*.35,q0+v*b*.35,q1+v*b*.3,q1-v*b*.3)]
        for k,f in enumerate([(A[0],A[1],B[1],B[0]),(A[1],A[2],B[2],B[1]),(A[2],A[3],B[2]),(A[3],B[3],B[2]),(A[3],A[4],B[3]),(A[4],A[0],B[0],B[3]),B]):bm.faces.new(f).material_index=(k*3+i+4)%8
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=bm_obj(bm,M(HIELO[0],.07,1));[o.data.materials.append(M(t,.07,1)) for t in HIELO[1:]];plano(o)
    moldura(P,[(0,.0),(0,-.17),(.03,-.22),(.07,-.24),(.10,-.24),(.10,-.20),(.27,-.20),(.27,-.27),(.30,-.30),(.34,-.30),(.37,-.27),(.37,-.15)],pl);moldura(P,[(.37,-.17),(.41,-.17),(.41,-.13)],lu);moldura(P,[(.40,-.13),(.43,-.13)],ob,ob)
    # piedras engarzadas en el canal del marco
    n=len(P)
    for i in range(n):
        a,b=Vector(P[i]),Vector(P[(i+1)%n]);d=(b-a).normalized();q=Vector((-d.y,d.x))*.185;L=(b-a).length-.16;k=max(2,round(L/.215))
        for j in range(k):
            t=a+q+d*(.08+L*(j+.5)/k);gema(circ(.072,6,x=t.x,z=t.y,a0=math.atan2(d.y,d.x)),.075,-.195,mesa=.5,s0=i*3+j)
    c=(0,2.42);y=-.13
    # rayos de platino, halo de luz y engarce
    puas(c,1.0,[(.46,.04),(.24,.028)],24,pl,po,y,(245,295))
    ring((0,y-.02,c[1]),.93,.032,lu,n=48,m=6);lathe([(.90,.0),(.90,.10),(.87,.14),(.83,.14),(.80,.10),(.79,.0)],pl,(0,y,c[1]),(90,0,0),n=48)
    poly(circ(.80,40,z=c[1]),.03,ob,(0,y,0),bev=0);T=tri(.72,.34,3,.08);T=[(p[0],p[1]+c[1]) for p in T];gema(T,.36,y-.10,mesa=.50,medio=.79)
    for a in(0,120,240): # uñas que sostienen la piedra
        q=R(a);X,Z=math.cos(q)*.70+.055,c[1]+math.sin(q)*.70;tube([(X+math.cos(q)*.10,y-.06,Z+math.sin(q)*.10),(X+math.cos(q)*.07,y-.24,Z+math.sin(q)*.07),(X-math.cos(q)*.05,y-.27,Z-math.sin(q)*.05)],.034,pl,smooth=True,res=1);perla((X-math.cos(q)*.05,y-.27,Z-math.sin(q)*.05),.045,pl)
    for s in(-1,1): # alas de tres plumas a los lados de la chapa
        for k,(a,l) in enumerate(((10,.62),(30,.52),(52,.40))):hoja((s*.66,1.16+k*.05),a if s>0 else 180-a,l,.15,pl if k%2==0 else po,.07,y=y-.02*k)
    gema(circ(.13,8,z=3.66,a0=pi/8),.11,y-.02,s0=3);[gema(circ(.08,6,x=s*.30,z=3.60),.08,y-.02,s0=5) for s in(-1,1)]
    box((0,-.20,.86),(2.10,.16,.46),pl,.04,seg=1);chapa(4,os,pl);cifra('1M',.48,1.25,y-.04,pl,.045)
PL=[placa1,placa2,placa3,placa4];META=[3600,4600,7600,7600]
def hornea(OUT,n):
    T=[o for o in bpy.context.scene.objects if o.type in('MESH','CURVE','FONT')];Q=[o for o in T if 'plano' in o or o.type=='FONT'];m=glb.unir([o for o in T if o not in Q],'m');q=glb.unir([o for o in Q if o.type=='FONT'],'t');f=glb.unir([o for o in Q if o.type!='FONT'],'f');[bpy.data.objects.remove(o) for o in T]
    for o in(q,f):
        if o:o.data.shade_smooth();o.data.set_sharp_from_angle(angle=R(30 if o is q else 1))
    print('sueltas',glb.tris(m),'letras',glb.tris(q),'facetas',glb.tris(f) if f else 0)
    glb.reducir(m,META[n-1]-glb.tris(q)-(glb.tris(f) if f else 0));bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in(m,q,f) if o];bpy.context.view_layer.objects.active=m;bpy.ops.object.join();m.name='m'
    glb.desplegar(m);A,Ro,Me,E,O,_=glb.hornear(m,1024,ao=24,dist=.5);glb.final(m,'m',A,Ro,Me,E,O,None,1024);glb.exportar([m],f'{OUT}/plq{n}.glb',80);print('OK',n,glb.tris(m),os.path.getsize(f'{OUT}/plq{n}.glb')//1024,'KB',flush=True)
if __name__=='__main__':
    OUT=sys.argv[1];ver='ver' in sys.argv
    for n in[int(a) for a in sys.argv[2:] if a.isdigit()] or[1,2,3,4]:
        reset();random.seed(n);PL[n-1]();bpy.context.view_layer.update()
        if ver:studio(4);frame_cam(-18,6,pad=1.06);setup(620,620,24);shoot(f'{OUT}/plq{n}.png')
        elif 'foto' in sys.argv: # retrato para la celebración: img/plq1..4.webp
            from PIL import Image
            studio(4);area((0,-9,2.4),(0,0,2.2),5,420);frame_cam(-16,5,pad=1.03);setup(560,560,96,exp=.75,look='AgX - High Contrast');shoot(f'{OUT}/plq{n}-f.png');im=Image.open(f'{OUT}/plq{n}-f.png');im.crop(im.getbbox()).save(f'{OUT}/plq{n}.webp',quality=86,method=6)
        else:hornea(OUT,n)
