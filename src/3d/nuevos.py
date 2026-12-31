# Piezas de la 0.48 hechas a partir de fotos: micrófono de radio con su brazo, silla gamer negra, luces de pie y panel de espuma acústica
from kit import *
import kit,m3
from m3 import plas,cuero,TI,red,torno,cabl
import numpy as np
gau=lambda x,c,s:math.exp(-((x-c)/s)**2)
def curva(P,k=3):
    """perfil suave que pasa por los puntos (t,valor)"""
    from scipy.interpolate import PchipInterpolator as Q
    f=Q(*zip(*P));a,b=P[0][0],P[-1][0];return lambda t:float(f(min(b,max(a,t))))
def acolchado(V,U,X,fr,at_,ma,eje):
    """cuerpo cerrado: V alturas, U de -1 a 1, X(v) medio ancho, fr/at_(u,v) superficie de adelante y de atrás; ma(u,v,cara) material; eje lleva (a,v,d) al espacio"""
    bm=bmesh.new();A=[[bm.verts.new(eje(u*X(v),v,fr(u,v))) for u in U] for v in V];B=[[bm.verts.new(eje(u*X(v),v,at_(u,v))) for u in U] for v in V];ms=[];n,m=len(V),len(U)
    def cara(q,k):
        f=bm.faces.new(q)
        if k not in ms:ms.append(k)
        f.material_index=ms.index(k)
    for i in range(n-1):
        for j in range(m-1):
            u,v=(U[j]+U[j+1])/2,(V[i]+V[i+1])/2;cara((A[i][j],A[i][j+1],A[i+1][j+1],A[i+1][j]),ma(u,v,0));cara((B[i][j],B[i+1][j],B[i+1][j+1],B[i][j+1]),ma(u,v,1))
    for i in range(n-1):
        v=(V[i]+V[i+1])/2;cara((A[i][0],A[i+1][0],B[i+1][0],B[i][0]),ma(-1,v,0));cara((A[i][-1],B[i][-1],B[i+1][-1],A[i+1][-1]),ma(1,v,0))
    for j in range(m-1):
        u=(U[j]+U[j+1])/2;cara((A[0][j],B[0][j],B[0][j+1],A[0][j+1]),ma(u,V[0],0));cara((A[-1][j],A[-1][j+1],B[-1][j+1],B[-1][j]),ma(u,V[-1],0))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=bm_obj(bm,ms[0])
    for k in ms[1:]:o.data.materials.append(k)
    return o
def cinta(P,w,e,ma,lado):
    """correa plana que sigue los puntos; lado: hacia dónde va el ancho"""
    P=[Vector(p) for p in P];l=Vector(lado).normalized();S=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();n=d.cross(l).normalized();S.append([tuple(p+l*a*w/2+n*b*e/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
    return red(S,ma,tapa=(1,1))
def estrella(p,eje,r,h,ma,n=6):
    """perilla de lóbulos para apretar a mano"""
    q=Vector(eje).normalized();P=[]
    for i in range(n*6):a=i/(n*6)*2*pi;k=r*(1+.13*math.cos(a*n));P.append((math.cos(a)*k,math.sin(a)*k))
    rot=q.to_track_quat('Z','Y').to_euler();o=[math.degrees(v) for v in rot]
    with at(p,o):poly(P,h,ma,(0,0,h/2),rot=(0,0,0),bev=.02,seg=1);cyl((0,0,h),(0,0,h+.02),r*.45,mat('#3a3d44',.35,.8),0)
# ===== MICRÓFONO =====
def brazo_radio(A,B,C):
    """brazo articulado: abrazadera en el borde de la mesa, dos tramos gruesos y perillas en cada codo"""
    s=plas('#141518',.42,.35);J=plas('#1c1d21',.36,.55);go=mat('#0b0c0d',.9);al=mat('#c3c7ce',.22,1);x,y=A.x,A.y
    # abrazadera con su tornillo y zócalo
    poly([(-.34,.0),(.34,.0),(.34,.1),(.2,.16),(-.2,.16),(-.34,.1)],.62,s,(x,y,0),bev=.03,seg=1);box((x,y,.012),(.6,.56,.024),go,0)
    cyl((x,y,.15),(x,y,.36),.15,J,0);torno([(.15,0),(.175,.01),(.175,.09),(.15,.1)],TI('ribs','#1d1e22',.55,.2,osc=.55),(x,y,.2),n=28,paso=.1)
    for q in(-1,1):box((x,y+q*.13,A.z-.05),(.24,.06,.42),J,.02)
    cz=lambda p,r=.17:(cyl((p.x,p.y-.1,p.z),(p.x,p.y+.1,p.z),r,J,0),ring((p.x,p.y-.1,p.z),r*.9,.014,mat('#0c0d0e',.8)),estrella((p.x,p.y-.1,p.z),(0,-1,0),.15,.12,s),cyl((p.x,p.y+.1,p.z),(p.x,p.y+.14,p.z),r*.6,mat('#3a3d44',.35,.8),0))
    def tramo(a,b):
        d=b-a;L=d.length;d.normalize();h=Vector((0,1,0));k=d.cross(h).normalized();h=k.cross(d).normalized();S=[];P=rr(.215,.25,.06,n=3)
        for t in(.1,L-.1):S.append([tuple(a+d*t+k*u+h*w) for u,w in P])
        red(S,s,tapa=(1,1))
        for t in(.1,L-.2): # casquillos de las puntas
            S=[];P2=rr(.25,.285,.07,n=3)
            for e in(0,.1):S.append([tuple(a+d*(t+e)+k*u+h*w) for u,w in P2])
            red(S,J,tapa=(1,1))
        for q in(-1,1): # ranura a lo largo, donde se esconde el resorte
            S=[[tuple(a+d*t+k*q*.108+h*w+k*q*e) for w,e in((-.035,0),(.035,0),(.035,.004),(-.035,.004))] for t in(.3,L-.3)];red(S,go,tapa=(1,1))
        return d,k,h,L
    tramo(A,B);d,k,h,L=tramo(B,C);cz(A);cz(B,.2);cz(C,.15)
    # cable sujeto con abrojos
    n=Vector((0,.17,0));P=[A+Vector((.02,.2,-.2))]+[A.lerp(B,t)+n for t in(.12,.5,.85)]+[B+Vector((.06,.2,.12))]+[B.lerp(C,t)+n for t in(.16,.5,.84)]+[C+Vector((-.02,.2,.1))]
    for a,b in((A,B),(B,C)):
        for t in(.3,.7):
            p=a.lerp(b,t);e=(b-a).normalized();f=e.cross(Vector((0,1,0))).normalized();cinta([p+f*.116-Vector((0,.132,0)),p+f*.116+Vector((0,.19,0)),p-f*.116+Vector((0,.19,0)),p-f*.116-Vector((0,.132,0)),p+f*.116-Vector((0,.132,0))],.08,.008,go,e)
    return [tuple(p) for p in P]
def micro_radio():
    J=plas('#1d1e22',.38,.55);K=plas('#1a1b1f',.44,.35);al=mat('#c3c7ce',.2,1);go=mat('#0b0c0d',.9)
    A,B,C=Vector((1.55,.5,.5)),Vector((1.98,.5,3.05)),Vector((.1,-.05,4.55));P=brazo_radio(A,B,C);x,y=C.x,C.y;m=Vector((x,y,3.66))
    # cabezal: palanca, rosca plateada y unión con el soporte
    cyl((x,y,4.46),(x,y,4.22),.1,J,0);tube([(x,y-.1,4.32),(x-.05,y-.2,4.3),(x-.2,y-.3,4.16),(x-.27,y-.33,4.07)],.028,J,smooth=True,res=2);ball((x-.28,y-.335,4.05),.045,go,n=6);cyl((x,y,4.24),(x,y,4.0),.075,al,0)
    torno([(.075,0),(.105,.01),(.105,.13),(.075,.14)],TI('ribs','#c3c7ce',.25,1,osc=.45),(x,y,4.06),n=24,paso=.07);cyl((x,y,4.03),(x,y,3.96),.12,J,0)
    with at(tuple(m),(0,0,-42),.86): # el micrófono apunta hacia -x: la espuma adelante
        # soporte en U: baja por los dos lados hasta el eje
        for s in(-1,1):
            cinta([(.22,0,.41),(.22,s*.2,.41),(.22,s*.36,.34),(.22,s*.405,.2),(.22,s*.405,-.09)],.2,.045,J,(1,0,0));estrella((.22,s*.42,0),(0,s,0),.13,.09,K,8);cyl((.22,s*.28,0),(.22,s*.42,0),.07,al,0)
        cyl((.22,0,.39),(.22,0,.46),.13,J,0);cyl((.12,0,.42),(.0,0,.42),.05,J,0) if 0 else None
        with at((0,0,0),(0,90,0)): # eje z -> +x (la parte de atrás)
            torno([(0,-1.12),(.13,-1.115),(.25,-1.085),(.325,-1.02),(.355,-.93),(.365,-.8),(.368,-.5),(.365,-.16),(.35,-.09),(.3,-.06)],TI('espuma','#232427',.98,0,osc=.6,rel=1.4),paso=.5,n=40)
            torno([(.27,-.1),(.315,-.075),(.32,-.05),(.32,0),(.3,.02)],J,n=40);torno([(.295,.0),(.3,.03),(.3,.76),(.29,.8),(.27,.83)],plas('#25262b',.46,.3),n=40)
            for z in(.06,.74):ring((0,0,z),.301,.01,go,rot=(0,0,0),n=40)
            torno([(.272,.8),(.275,.86),(.262,.95),(.22,1.0),(.0,1.01)],J,n=40);torno([(0,0),(.1,0),(.1,.12),(.085,.13),(0,.13)],al,(0,0,1.0),n=24);cyl((0,0,1.1),(0,0,1.42),.078,K,0);[ring((0,0,1.34+i*.05),.06,.016,go,rot=(0,0,0)) for i in range(4)]
            # rejillas laterales y placa de ajustes en la parte de abajo
            for a in(-90,90):
                for i in range(6):
                    q=R(a+(i-2.5)*9);cinta([(math.sin(q)*.302,math.cos(q)*.302,.47),(math.sin(q)*.302,math.cos(q)*.302,.68)],.022,.008,go,(math.cos(q),-math.sin(q),0))
            box((.293,0,.4),(.03,.26,.3),mat('#101114',.6),0);[box((.31,q*.06,.4),(.02,.03,.12),mat('#8d929b',.35,.9),0) for q in(-1,1)]
        f=PAR[0].matrix_basis.copy()
    e=f@Vector((1.44,0,0));cabl([tuple(e),tuple(e+Vector((.16,.14,.03))),tuple(e+Vector((.2,.2,.45))),(x+.42,y+.42,4.5),(x+.18,y+.26,4.72),P[-2]],.026);cabl(P[:-1],.026)
# ===== SILLA =====
def silla_negra():
    """butaca de carreras toda negra: orejas, canales cosidos, almohadas y apoyabrazos regulables"""
    ne=plas('#17181b',.5,.1);me=plas('#1c1d21',.34,.75);L=cuero('#17181b',.42,1.5);Q=TI('malla','#222327',.62,0,osc=.55,rel=.7,obj=6.5);hi=mat('#5a5d65',.6);al=mat('#8f949c',.22,1)
    m3.rueda5(1.05,2.95,me);torno([(.42,0),(.4,.16),(.3,.24)],me,(0,0,1.0),n=30);cyl((0,0,1.1),(0,0,2.3),.27,ne,0);cyl((0,0,2.3),(0,0,2.75),.225,ne,0);cyl((0,0,2.7),(0,0,3.5),.14,al,0)
    box((0,.1,3.55),(1.7,2.3,.26),me,.05);box((0,.1,3.38),(.9,1.1,.2),ne,.04);tube([(.6,-.2,3.5),(1.7,-.35,3.46),(2.15,-.4,3.4)],.045,me,smooth=True,res=2);cyl((2.05,-.385,3.42),(2.45,-.43,3.36),.075,ne,0)
    US=[0,.2,.4,.53,.56,.6,.66,.74,.82,.89,.95,.985,1];U=[-u for u in US[:0:-1]]+US;SE=.565
    # respaldo
    X=curva([(0,1.5),(.5,1.72),(1.2,1.9),(2.2,2.02),(3.2,2.3),(4.0,2.48),(4.55,2.4),(5.0,2.06),(5.5,1.78),(6.4,1.72),(7.0,1.52),(7.4,1.12),(7.62,.55)]);CA=[.75+.52*i for i in range(9)]
    V=sorted({0,.06,.2,.45,5.0,5.25,5.5,5.8,6.1,6.5,6.8,7.05,7.25,7.42,7.54,7.62}|{round(c+d,3) for c in CA for d in(-.2,-.06,0,.06,.2)});bo=curva([(0,.25),(.8,.6),(1.6,.62),(2.6,.42),(3.5,.62),(4.2,.75),(4.8,.5),(5.3,.16),(6.2,.12),(7.6,.05)]);ex=curva([(0,.25),(.06,.6),(.2,.85),(.5,1),(7.0,1),(7.3,.85),(7.5,.55),(7.62,.12)]);lu=curva([(0,0),(1.2,.16),(2.4,.0),(4.5,-.04),(6.3,.1),(7.6,0)])
    def fr(u,z):
        a=abs(u);e=max(0,1-a**7)**.5;g=sum(gau(z,c,.045) for c in CA)*.11*(a<.55);return -(ex(z)*e*(.36+bo(z)*gau(a,.8,.19)-.1*gau(a,SE,.03)-g)+lu(z)*e)
    def tr(u,z):a=abs(u);return ex(z)*max(0,1-a**5)**.5*(.34+.06*math.cos(z*.7))
    with at((0,1.95,4.5),(-13,0,0)):
        CO=[];o=acolchado(V,U,X,fr,tr,lambda u,z,c:Q if not c and abs(u)<SE and .5<z<5.1 else L,lambda a,z,d:(a,d,z))
        for s in(-1,1): # pasadores para los cinturones: agujeros de verdad con su marco
            c=poly(rr(.74,.34,.165,x=s*.84,z=5.72),3,ne,(0,0,0),bev=0);b=o.modifiers.new('h','BOOLEAN');b.operation='DIFFERENCE';b.object=c;b.solver='EXACT';o.modifiers.move(len(o.modifiers)-1,0);CO.append(c)
            for y in(-.40,.36):poly(rr(.9,.5,.25,x=s*.84,z=5.72),.12,me,(0,y,0),bev=.03,seg=1,holes=[rr(.72,.32,.155,x=s*.84,z=5.72)])
            poly(rr(.74,.34,.165,x=s*.84,z=5.72),.72,mat('#0a0a0b',.9),(0,-.02,0),bev=0,holes=[rr(.70,.30,.145,x=s*.84,z=5.72)])
            tube([(s*SE*X(z),fr(SE,z)-.012,z) for z in np.linspace(.35,5.0,16)],.017,hi,res=1);tube([(s*.945*X(z),fr(.945,z)-.004,z) for z in np.linspace(.4,7.0,20)],.013,hi,res=1)
        bpy.context.view_layer.update();me_=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me_;[bpy.data.objects.remove(c) for c in CO]
        # almohadas con sus correas
        def almo(z0,w,h,g,y,ma):
            U2=[-1,-.96,-.85,-.65,-.35,0,.35,.65,.85,.96,1];V2=[-1,-.95,-.82,-.55,-.2,.2,.55,.82,.95,1];k=lambda u,v:(max(0,1-abs(u)**3.4)*max(0,1-abs(v)**3))**.45
            acolchado(V2,U2,lambda v:w/2*(1-.05*v*v),lambda u,v:-g*k(u,v),lambda u,v:g*.45*k(u,v),lambda *a:ma,lambda a,v,d:(a,y+d,z0+v*h/2*(1-.1*(a/w*2)**2)));tube([(math.copysign(abs(math.cos(t))**.55,math.cos(t))*w*.482,y-.02,z0+math.copysign(abs(math.sin(t))**.6,math.sin(t))*h*.455) for t in np.linspace(0,2*pi,32,endpoint=False)],.02,hi,cyc=True,res=1)
        almo(6.32,2.15,1.0,.36,-.5,L);almo(1.55,2.5,1.5,.44,-.62,L)
        for s in(-1,1):cinta([(s*.86,-.5,6.1),(s*.86,-.46,5.85),(s*.86,-.2,5.74),(s*.86,.3,5.74),(s*.8,.44,5.9)],.3,.03,ne,(1,0,0));cinta([(s*1.1,-.5,1.55),(s*1.45,-.78,1.55),(s*1.75,-.62,1.56),(s*1.96,-.1,1.57),(s*1.9,.2,1.57),(s*1.2,.4,1.57),(0,.44,1.57)],.2,.03,ne,(0,0,1))
        text('MEYER',.3,(0,-.875,6.32),mat('#b9bdc6',.5),d=.006);text('MEYER',.5,(0,.42,4.6),mat('#83878f',.5),rot=(90,0,180),d=.006)
    # asiento: hondo al medio, con los costados levantados
    W=curva([(-2.35,1.55),(-2.2,1.85),(-1.8,2.0),(0,2.08),(1.4,1.95),(1.95,1.75)]);CS=[-1.45,-.9,-.35,.2,.75];VS=sorted({-2.35,-2.3,-2.2,-2.0,-1.75,1.1,1.4,1.7,1.88,1.95}|{round(c+d,3) for c in CS for d in(-.2,-.06,0,.06,.2)});es=curva([(-2.35,.15),(-2.3,.42),(-2.2,.66),(-2.0,.87),(-1.7,1),(1.6,1),(1.88,.8),(1.95,.4)]);bs=curva([(-2.35,.0),(-1.7,.22),(-.6,.5),(.8,.62),(1.95,.55)])
    def su(u,y):a=abs(u);e=max(0,1-a**8)**.5;return 3.72+es(y)*e*(.78+bs(y)*gau(a,.82,.2)-.09*gau(a,SE,.03)-sum(gau(y,c,.045) for c in CS)*.1*(a<.55))
    acolchado(VS,U,W,su,lambda u,y:3.66,lambda u,y,c:Q if not c and abs(u)<SE and y>-2.0 else L,lambda a,y,d:(a,y-.12,d))
    for s in(-1,1):tube([(s*SE*W(y),y-.12,su(SE,y)+.012) for y in np.linspace(-2.05,1.6,14)],.017,hi,res=1);tube([(s*.95*W(y),y-.12,su(.95,y)+.004) for y in np.linspace(-2.0,1.6,12)],.013,hi,res=1)
    for s in(-1,1):
        # bisagra con tapa y palanca para reclinar
        poly([(-.42,-.55),(.3,-.62),(.55,.0),(.42,.95),(-.05,1.05),(-.4,.3)],.2,ne,(s*2.0,1.72,4.35),rot=(90,0,90),bev=.05,seg=2);cyl((s*2.08,1.75,4.45),(s*2.15,1.75,4.45),.3,me,0);ring((s*2.15,1.75,4.45),.24,.015,hi,rot=(0,90,0))
        # apoyabrazos: poste, botón y almohadilla con curva
        x=s*2.62;poly([(-.5,0),(.5,0),(.34,.2),(.24,.42),(-.24,.42),(-.34,.2)],.5,me,(s*2.38,.15,3.44),rot=(90,0,90),bev=.04,seg=1);box((s*2.1,.15,3.55),(1.0,.8,.14),me,.03);cinta([(s*2.36,.15,3.6),(x,.15,3.9),(x,.15,4.5)],.62,.2,ne,(0,1,0));box((x,.15,4.72),(.24,.62,.9),ne,.04);box((x,.15,5.2),(.17,.48,.8),me,.03);box((x+s*.12,.15,4.95),(.05,.2,.14),hi,0);box((x,.15,5.66),(.5,.8,.12),ne,.03)
        U3=[-1,-.93,-.7,-.3,.3,.7,.93,1];V3=[-1.45,-1.42,-1.3,-1.05,-.6,0,.6,1.0,1.25,1.37,1.4];ea=curva([(-1.45,.2),(-1.42,.55),(-1.3,.88),(-1.05,1),(1.0,1),(1.25,.88),(1.37,.55),(1.4,.2)]);W3=curva([(-1.45,.27),(-1.3,.36),(-.6,.4),(.6,.37),(1.4,.27)])
        acolchado(V3,U3,W3,lambda u,y:5.74+.27*ea(y)*(max(0,1-abs(u)**5)**.5)*(1-.12*gau(u,0,.5))-.03*(y<-.9)*(-.9-y),lambda u,y:5.7,lambda *a:plas('#1d1e21',.75),lambda a,y,d:(x+a,y-.05,d))
# ===== LUCES DE PIE =====  c=1: versión baja para el retrato de la tienda
def _celu(zf,h,y=.09):
    s=mat('#191b1f',.4,.6);import m1;box((0,y,zf),(.5,.14,.34),s,.04);box((0,y-.12,zf),(h*.49,.09,h),mat('#101114',.3,coat=.6),.06);box((0,y-.17,zf),(h*.45,.012,h*.93),m1.SC(e=1),.03)
def tripode(z0,pa,s,m,g):
    for a in(90,210,330):
        x,y=math.cos(R(a)),math.sin(R(a));tube([(x*.12,y*.12,z0),(x*pa*.97,y*pa*.97,.14)],.1,s,res=2);ball((x*pa,y*pa,.12),.15,g,n=6);tube([(x*.1,y*.1,z0*.42),(x*pa*.5,y*pa*.5,z0*.51)],.05,m,res=1)
    cyl((0,0,z0*.3),(0,0,z0+.35),.15,s,0);cyl((0,0,z0-.12),(0,0,z0+.22),.25,s,0)
def poste(z0,z1,zm,s,m,g):
    cyl((0,0,z0),(0,0,zm),.125,s,0);cyl((0,0,zm-.25),(0,0,zm+.1),.21,s,0);cyl((0,0,zm),(0,0,z1),.09,m,0)
    for z in(z0+.05,zm-.08):cyl((.2,0,z),(.4,0,z),.055,m,0);estrella((.4,0,z),(1,0,0),.14,.13,g,5)
def luz1(c=0):
    """aro fino blanco: tubo de luz, trípode y celular al centro"""
    b=mat('#e9ebee',.35,.05);s=mat('#d5d8dd',.4,.1);m=mat('#aeb4bd',.28,1);g=mat('#23252a',.7);r,w=1.95,.2;zc=14.6 if not c else r+5.0;z0=2.6 if not c else 2.0;zb=zc-r-w;tripode(z0,3.0 if not c else 2.3,s,m,g);poste(z0,zb-.2,z0+(zb-z0)*.52,s,m,g)
    cyl((0,.12,zb-.5),(0,.12,zb-.05),.17,g,0);box((0,.12,zb+.1),(.6,.3,.4),b,.06);ring((0,.13,zc),r,w*1.12,b,s=(1,1,.7));ring((0,-.03,zc),r,w*.93,mat('#fff6e6',.5,e=5),s=(1,1,.7))
    for a in range(0,360,45):q=R(a+22.5);box((math.cos(q)*r,.275,zc+math.sin(q)*r),(.05,.02,.3),g,0,rot=(0,90-math.degrees(q),0))
    tube([(0,.14,zb+.2),(0,.3,zb+.7),(0,.24,zc-.6)],.045,g,smooth=True,res=2);_celu(zc-.1,1.3);tube([(.02,.24,zb),(.2,.3,zb-1.0),(.16,.13,zb-3 if not c else zb-1.6),(.14,.1,z0+.6)],.025,g,smooth=True,res=1)
def luz2(c=0):
    """aro ancho y plano, negro, sobre base redonda pesada, con perillas y control de mano"""
    s=plas('#17181b',.42,.3);m=mat('#8f949c',.25,1);g=mat('#0d0e10',.8);ac=mat('#b9bec7',.25,1);ro,ri=2.7,1.75;zc=15.2 if not c else ro+4.2;zb=zc-ro
    torno([(0,0),(1.75,0),(1.8,.03),(1.8,.12),(1.72,.2),(.5,.32),(.3,.42),(.2,.6),(0,.6)],s,n=48);ring((0,0,.04),1.79,.025,g,rot=(0,0,0),n=48);zm=(zb-.2)*.5;poste(.4,zb-1.0,zm,s,m,g)
    # horquilla que toma el aro por los costados
    H=[(math.cos(R(a))*(ro+.28),.2,zc+math.sin(R(a))*(ro+.28)) for a in np.linspace(180,360,25)];tube(H,.085,s,res=2);cyl((0,.0,zb-1.1),(0,.0,zb-.72),.19,s,0);cyl((0,0,zb-.76),(0,.2,zb-.28),.12,s,0)
    for q in(-1,1):cyl((q*(ro-.05),.2,zc),(q*(ro+.38),.2,zc),.13,s,0);estrella((q*(ro+.38),.2,zc),(q,0,0),.23,.16,s,6)
    F=lambda a,b,d,ma,y:poly(circ(a,64),d,ma,(0,y,zc),bev=.03 if d>.1 else 0,seg=2,holes=[circ(b,48)]);F(ro,ri,.3,s,.2);F(ro-.13,ri+.13,.05,mat('#fff3df',.5,e=5),.035);F(ro,ro-.1,.07,ac,.04);F(ri+.1,ri,.07,ac,.04)
    for i in range(28): # aletas para el calor en la espalda
        a=R(i*360/28);box((math.cos(a)*(ro+ri)/2,.37,zc+math.sin(a)*(ro+ri)/2),(.62,.05,.05),g,0,rot=(0,-math.degrees(a),0))
    box((0,.42,zc-(ro+ri)/2),(1.1,.18,.6),s,.04);[cyl((q*.3,.5,zc-(ro+ri)/2),(q*.3,.58,zc-(ro+ri)/2),.12,ac,0) for q in(-1,1)]
    zk=min(zm-1.4,10.2) if not c else zm-.8;box((0,-.2,zk),(.46,.16,1.05),s,.05);box((0,-.285,zk+.3),(.32,.012,.28),mat('#9fd8ff',.3,e=1.2),0);[cyl((0,-.28,zk-.02-i*.2),(0,-.31,zk-.02-i*.2),.065,ac,0) for i in range(3)];tube([(.05,-.1,zk+.5),(.2,.1,zk+1.2),(.17,.14,zb-1.6),(.3,.4,zb-.4),(.2,.5,zc-ro+.2)],.028,g,smooth=True,res=1)
def luz3(c=0):
    """panel LED rectangular de esquinas redondas, borde ancho con textura y rótula sobre un poste telescópico"""
    s=plas('#17181b',.4,.4);J=plas('#202227',.34,.65);m=mat('#24262b',.3,.85);g=mat('#0d0e10',.85);W,H,r=6.4,4.1,.72;zc=15.5 if not c else H/2+3.9;zb=zc-H/2;y0=0
    N=11;P=rr(W,H,r,n=N);K=lambda k,y:[(math.copysign(abs(x)-k*1,x),y,zc+math.copysign(abs(z)-k*1,z)) for x,z in P]
    # contorno: bisel de adelante, canto con textura y tapa de atrás
    red([K(.17,-.255),K(.03,-.25),K(0,-.21)],J,fl=0);red([K(0,-.21),K(0,.13)],TI('malla','#3a3d44',.45,.5,osc=.85,rel=1),uv=(96,2));red([K(0,.13),K(.05,.2),K(.3,.24)],J);poly(rr(W-.58,H-.58,r-.26,n=N),.04,s,(0,.235,zc),bev=0)
    # difusor apenas abombado
    red([K(.17,-.255),K(.21,-.235),K(.3,-.245)]+[[(x*t,-.245-.035*(1-t),zc+(z-zc)*t) for x,_,z in K(.3,0)] for t in(.8,.5,.2)],mat('#fffaf0',.55,e=5),tapa=(0,1))
    # espalda: caja de control, rejillas y dos ruedas
    box((0,.36,zc-.3),(2.3,.24,1.7),s,.07);[box((q*(1.95+i*.2),.262,zc+.3),(.08,.02,2.1),g,0) for q in(-1,1) for i in range(4)];[(cyl((q*.62,.48,zc-.1),(q*.62,.58,zc-.1),.2,J,0),box((q*.62,.585,zc-.02),(.03,.01,.12),mat('#d8dbe0',.4),0)) for q in(-1,1)];box((0,.485,zc-.75),(.8,.012,.26),mat('#9fd8ff',.3,e=1.2),0)
    # rótula bajo el panel
    box((0,.02,zb-.05),(.95,.34,.16),J,.04);cyl((0,.02,zb-.1),(0,.02,zb-.34),.15,s,0);ball((0,.02,zb-.42),.2,m,n=10);cyl((0,0,zb-.5),(0,0,zb-1.05),.23,s,0);torno([(.23,0),(.26,.015),(.26,.13),(.23,.145)],TI('ribs','#25272c',.5,.3,osc=.55),(0,0,zb-.72),n=28,paso=.1);cyl((.2,0,zb-.86),(.42,0,zb-.86),.05,m,0);estrella((.42,0,zb-.86),(1,0,0),.17,.16,g,5)
    z0=2.8 if not c else 1.7;tripode(z0,3.3 if not c else 2.3,s,m,g);zt=zb-1.0
    if c:poste(z0,zt,z0+(zt-z0)*.55,s,m,g)
    else: # tres tramos, cada uno más fino, con su collar
        a,b=z0+(zt-z0)*.4,z0+(zt-z0)*.72;cyl((0,0,z0),(0,0,a),.16,s,0);cyl((0,0,a),(0,0,b),.125,m,0);cyl((0,0,b),(0,0,zt),.09,m,0)
        for z,q in((a,.23),(b,.19)):cyl((0,0,z-.32),(0,0,z+.1),q,s,0);ring((0,0,z+.09),q*.95,.02,J,rot=(0,0,0));cyl((q*.8,0,z-.12),(q+.2,0,z-.12),.05,m,0);estrella((q+.2,0,z-.12),(1,0,0),.15,.14,g,5)
    tube([(.4,.5,zc-1.0),(.45,.62,zc-1.5),(.3,.4,zb-.4),(.2,.14,zb-1.4),(.2,.12,zb-3 if not c else z0+.5)],.03,g,smooth=True,res=1)
def luz_pie(n,c=0):[luz1,luz2,luz3][n-1](c)
# ===== PANEL ACÚSTICO =====
def espuma(nx=4,nz=3,q=3.2):
    """un solo objeto: nx x nz planchas de espuma en cuña, una acostada y la siguiente parada"""
    T=[TI('espuma',c,.98,0,osc=.42,rel=.8,obj=1.1) for c in('#adb3bd','#a2a7b1')];K=8;g=q-.004;fo=.13;al=.42
    perf=[(0,0),(.16,.10),(.40,.86),(.46,.98),(.54,.98),(.60,.86),(.84,.10)] # una cuña con la punta roma
    S=[((i+a)*g/K-g/2,-fo-h*(al-.1)) for i in range(K) for a,h in perf]+[(g/2,-fo)]
    for j in range(nz):
        for i in range(nx):
            x,z=(i-(nx-1)/2)*q,q/2+j*q;pa=(i+j)%2;bm=bmesh.new();P=(lambda t,y,o:(x+t,y,z+o)) if pa else (lambda t,y,o:(x+o,y,z+t))
            a,b=[[bm.verts.new(P(t,y,o)) for t,y in S] for o in(-g/2,g/2)];A,B=[[bm.verts.new(P(t,.0,o)) for t in(-g/2,g/2)] for o in(-g/2,g/2)]
            for u in range(len(S)-1):bm.faces.new((a[u],a[u+1],b[u+1],b[u]))
            bm.faces.new([A[0],*a,A[1]]);bm.faces.new([B[1],*b[::-1],B[0]]);bm.faces.new((A[0],B[0],b[0],a[0]));bm.faces.new((A[1],a[-1],b[-1],B[1]));bm.faces.new((A[0],A[1],B[1],B[0]));bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm_obj(bm,T[pa])
