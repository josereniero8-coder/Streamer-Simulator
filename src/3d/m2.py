# Piezas internas, internet, muebles y decoración
from kit import *
import m1,real
from mathutils.noise import noise
from real import FO,scan,lamina
wood=real.madera
AF=lambda k:f'{real.PH}/af-{k}.png'
ST=lambda r=.3:mat('#c3c8d0',r,1,var=.06)
GOLD=lambda:mat('#e0b04a',.28,1)
def pins(n,x0,x1,y,z,w=.03,h=.12):
    for i in range(n):box((x0+(x1-x0)*i/(n-1),y,z),(w,.012,h),GOLD(),0)
# de pie, apoyado hacia atrás
class lean(at):
    def __init__(s,z=0,a=-14,y=0,rz=0):super().__init__((0,y,z),(a,0,rz))
def cpu(n,v=0):
    ink=mat('#4a4f57',.6)
    if n==4:
        with lean():
            box((0,.05,1.5),(3.4,.12,3),mat('#e8701a',.45),.08);box((0,-.03,1.5),(2.95,.08,2.6),mat('#1d5a44',.45,coat=.3),.02);poly(rr(2.5,2.15,.12),.16,ST(.24),(0,-.13,1.5),bev=.05);text('ZERON',.42,(0,-.215,1.72),ink,d=.002);text('MAX 32',.26,(0,-.215,1.32),ink,d=.002);text('AXION',.15,(0,-.215,2.15),ink,d=.002)
            for i in range(14):[box((-1.38+i*.212,-.075,z),(.1,.03,.05),GOLD(),0) for z in(.28,2.72)]
        return
    with lean():
        if v or n==0:
            pcb=mat('#245c3c' if v else '#3f7a48',.45,coat=.3);W,H=(2.0,2.5) if v else (2.2,2.2);poly(rr(W,H,.05),.1,pcb,(0,0,H/2),bev=.01)
            r=.24 if v else .42;P=[(-.78,-.92),(.78,-.92),(.78,-.6),(.88,-.55),(.88,.55),(.78,.6),(.78,.92),(-.78,.92),(-.78,.6),(-.88,.55),(-.88,-.55),(-.78,-.6)] if v else rr(1.6,1.6,.12);poly(P,.16,ST(r),(0,-.1,H/2),bev=.05)
            t=('INTEGRA','C%d'%[0,5,7,9][n],['','','',''][n]) if v else ('INTEGRA','DUO','');text(t[0],.22,(0,-.185,H/2+.42),ink,d=.002);text(t[1],.56,(0,-.185,H/2-.05),ink,d=.002);text('SN 4F82 · GEN %d'%n if v else '2006',.1,(0,-.185,H/2-.52),ink,d=.002);poly(circ(.05),.004,mat('#e0b04a',.4,1),(-.75*W/2.0,-.056,.15),bev=0)
            if n==0:
                for i in range(5):tube([(-.6+i*.25,-.186,H/2-.3),(-.4+i*.27,-.186,H/2-.1+i*.05)],.004,mat('#e8ebf0',.3,1))
            return
        poly(rr(2.3,2.3,.05),.1,mat('#1f6b4a',.45,coat=.3),(0,0,1.15),bev=.01);P=[]
        for q in range(4): # tapa con patas, como estrella
            for x,y in((-.95,-.95),(-.62,-.95),(-.62,-.72),(-.36,-.72),(-.36,-.95),(.36,-.95),(.36,-.72),(.62,-.72),(.62,-.95)):
                a=q*pi/2;P.append((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)))
        poly(P,.18,ST(.22),(0,-.12,1.15),bev=.05)
        for a in range(4):
            for s in(-.49,.49):A=a*pi/2;x,y=s,-.86;box((x*math.cos(A)-y*math.sin(A),-.07,1.15+x*math.sin(A)+y*math.cos(A)),(.13,.05,.09),mat('#b98a58',.5),.01)
        text('AXION',.15,(0,-.215,1.58),ink,d=.002);text('ZERON',.32,(0,-.215,1.3),ink,d=.002);text(str([0,5,7,9][n]),.52,(0,-.215,.9),ink,d=.002)
def gpu(n,v=0):
    if n==0:
        with lean(a=-10):
            box((0,0,1.0),(2.6,.05,1.2),mat('#2b6e45',.45,coat=.3),.01);pins(22,-.7,.5,-.03,.34);box((-1.35,-.1,1.0),(.04,.5,1.5),ST(),.01);box((.1,-.12,1.05),(.75,.2,.75),mat('#9aa1ab',.35,1),.02);[box((.1,-.25,.75+i*.085),(.75,.12,.025),mat('#b5bbc4',.3,1),0) for i in range(8)];[box((x,-.07,z),(.26,.08,.16),mat('#15171b',.4),.01) for x,z in((-.7,1.3),(-.7,.85),(.9,1.3),(.9,.9))];[cyl((1.12,-.03,.6+i*.18),(1.12,-.2,.6+i*.18),.06,mat('#3a56a0',.4,.4),.01) for i in range(5)]
        return
    L,nf=[(0,0),(3.2,2 if v else 1),(4.0,2),(4.9,3),(5.4,2 if not v else 3)][n];H=1.95 if n<4 else 2.25;T=.7 if n<4 else .95
    sh=[0,mat('#23262c',.4,.4),mat('#2b2f36',.35,.6),mat('#aab1bb',.3,.95) if not v else mat('#1a1b1f',.35,.6),mat('#33363d',.33,.85) if not v else mat('#d9dde3',.3,.5)][n];acc=['#76c42a','#d8232f'][v]
    with lean(a=-6,rz=0):
        box((-L/2-.05,0,H/2+.05),(.05,T*1.0,H+.35),ST(.25),.01);[box((-L/2-.085,-.0+(i%2)*0,.5+i*.4),(.02,.25,.16),mat('#0b0c0e',.5),.01) for i in range(4)]
        box((0,T/2,H/2),(L,.05,H),mat('#15171a',.4,.6),.02);[box((0,0,.15+i*(H-.3)/20),(L-.25,T-.15,.02),mat('#aeb4bd',.3,1),0) for i in range(21)];box((-.5,T*.4,-.12),(1.6,.05,.3),mat('#174a33',.5),.01);pins(26,-1.25,.25,T*.4-.03,-.17)
        r=min(H*.44,(L-.3)/nf*.47);xs=[(i-(nf-1)/2)*(L-.25)/nf for i in range(nf)];Fz=H/2
        hol=[circ(r*1.03,48,x) for x in xs];O=[(-L/2,-H/2),(L/2-.22,-H/2),(L/2,-H/2+.25),(L/2,H/2-.25),(L/2-.22,H/2),(-L/2,H/2)];poly(O,.32,sh,(0,-T/2+.05,Fz),holes=hol,bev=.05)
        for x in xs:fan((x,-T/2+.02,Fz),r*.98,sh,mat('#111317',.45),mat('#1a1c21',.35),d=.24,n=11 if n>2 else 9,round_=True,led=mat(acc if n<4 else '#ffffff',.3,e=4 if n>1 else 0) if n in(2,4) or v else None)
        if nf==2 and n==4:poly([(-.32,-H/2),(.32,-H/2),(.12,0),(.32,H/2),(-.32,H/2),(-.12,0)],.06,ST(.25),(0,-T/2-.13,Fz),bev=.02)
        elif n>1 or v:
            for q in range(nf-1):x=(xs[q]+xs[q+1])/2;[poly([(-.16,s*(H/2-.08)),(.16,s*(H/2-.08)),(0,s*(H/2-.38))],.03,mat(acc,.35,.2),(x,-T/2-.12,Fz),bev=.005) for s in(-1,1)]
        text(('NX '+['','16','36','48','59'][n]) if not v else 'VORTEX '+['','65','76','79','97'][n],.17,(L/2-.55 if n>1 else L/2-.4,-T/2-.115,H-.11),mat('#ffffff',.4,e=.6),d=.003)
        box((0,-.02,H+.01),(L*.6,T*.5,.03),mat(acc,.3,e=3 if n>2 else .8),.01)
def ram(n,v=0):
    k=[1,2,2,4][n]
    for i in range(k):
        with at((i*.16-(k-1)*.08,(i-(k-1)/2)*.62,0),(-6,0,0)):
            box((0,0,.62),(5.0,.045,1.15),mat('#1f6b45' if n==0 else '#121417',.45,coat=.3),.01);pins(60,-2.35,2.35,-.026,.13,.045,.14);pins(60,-2.35,2.35,.026,.13,.045,.14);box((.3,0,.09),(.07,.07,.2),mat('#dfe3ea',1),0)
            if n==0:
                for s in(-1,1):
                    for j in range(8):box((-2.05+j*.585,s*.05,.75),(.42,.05,.55),mat('#17181b',.35),.01)
                box((-.9,-.08,.75),(1.5,.004,.5),mat('#f2f3f5',.6),0);text('8 GB',.24,(-.9,-.085,.77),mat('#22262e',.6),d=.001);continue
            hs=[0,mat('#1a1b1f',.4,.5),mat('#24272d',.35,.7),ST(.24)][n];top=[0,1.35,1.4,1.5][n]
            for s in(-1,1):
                P=[(-2.5,.27),(2.5,.27),(2.5,top-.2),(2.1,top),(.6,top),(.4,top-.1),(-.4,top-.1),(-.6,top),(-2.1,top),(-2.5,top-.2)] if n==1 else [(-2.5,.27),(2.5,.27),(2.5,top),(-2.5,top)];poly(P,.07,hs,(0,s*.075,0),bev=.02);[box((x,s*.115,.75),(.05,.02,.7),mat('#0e0f12',.5),.005) for x in((-1.8,-1.6,1.6,1.8) if n<3 else (-2.2,2.2))]
            if n>1:
                cs=['#ff3d9a','#ff7a3a','#ffd42a','#3fe06a','#35d6ff','#5a7bff','#a05bff','#ff3d9a'];[box((-2.18+j*.623,0,top+.09),(.622,.17,.2),mat(cs[(j+i)%8],.3,e=2.6),.0) for j in range(8)]
            text(['','BLAZE','VECTOR','REGENT'][n],.3,(0,-.118,.78),mat('#f2f4f7' if n<3 else '#33373f',.4),d=.003)
def mobo(n,v=0):
    W,H=[2.9,3.6,3.9][n],[3.3,3.6,4.5][n];pcb=mat(['#2c6b3f','#17191e','#101115'][n],.45,.05,coat=.3,bump=.08,bs=25);hs=[mat('#5a7ab8',.35,.9),mat('#8f959f',.3,1),mat('#24262c',.3,.85)][n]
    with lean(a=-12):
        box((0,0,H/2),(W,.07,H),pcb,.02);y=-.035
        poly(rr(1.0,1.05,.05),.1,ST(.25),(-.2,y-.05,H-1.15),bev=.02);poly(rr(.72,.72,.03),.02,mat('#d9b45a',.35,1),(-.2,y-.105,H-1.15),bev=0);tube([(.4,y-.12,H-.75),(.4,y-.12,H-1.65),(.3,y-.12,H-1.7)],.02,ST())
        for i in range([2,4,4][n]):box((.72+i*.17,y-.09,H-1.2),(.09,.18,1.7),mat(['#2b4fb0','#0c0d10','#2a2d33'][n] if i%2==0 or n==2 else '#8a8f99',.45),.01)
        for i in range([2,3,3][n]):z=H-2.45-i*.42;box((-.35,y-.08,z),(1.75,.16,.12),mat('#eceef1' if n==0 else '#111216',.4) if n<2 else ST(.3),.015);box((-.35,y-.162,z),(1.6,.004,.03),mat('#050506',.6),0)
        box((-W/2+.32,y-.25,H-1.0),(.5,.5,1.4 if n else .9),mat('#b9bec7',.35,.9) if n==0 else hs,.03);[box((-W/2+.0,y-.2-.0,H-.5-i*.32),(.03,.3,.2),mat('#0a0b0d',.5),.01) for i in range(3)]
        if n:[box((-.2,y-.17,H-.28+0),(1.3,.34,.36),hs,.04)];[box((-.75+i*.16,y-.345,H-.28),(.05,.02,.3),mat('#0c0d10',.6),0) for i in range(8)];poly(rr(.95,.85,.1),.16,hs,(.85,y-.1,.75),bev=.04);text(['','B6','X8'][n],.3,(.85,y-.19,.75),mat('#ffffff' if n==2 else '#22262e',.4,e=1.2 if n==2 else 0),d=.003)
        else:box((.6,y-.1,.65),(.5,.2,.5),mat('#c9a040',.4,.8),.02)
        if n==2:poly(rr(1.9,.5,.06),.1,hs,(-.55,y-.09,.55),bev=.03);text('TITAN',.24,(-.55,y-.145,.55),mat('#ffb02e',.4,e=2),d=.003);box((-W/2+.04,y-.3,H/2+.2),(.04,.4,1.9),mat('#ff3d9a',.3,e=4),.01)
        random.seed(5)
        for i in range(16):x,z=random.uniform(-W/2+.15,W/2-.15),random.uniform(.12,H*.42);cyl((x,y,z),(x,y-.16,z),.055,mat('#1b1d22' if n else '#23408f',.35,.4),.01,n=20);cyl((x,y-.16,z),(x,y-.163,z),.045,mat('#c9cdd4',.3,1),0,n=20)
        for i in range(8):z=H-.55-i*.17;box((-.98 if n else -.9,y-.06,z),(.11,.12,.12),mat('#3a3e46',.5),.01)
        for x in(-W/2+.12,W/2-.12):
            for z in(.12,H-.12):ring((x,y-.002,z),.065,.02,GOLD())
def ssd(n,v=0):
    if n==0:
        with lean(a=-12):
            box((0,0,1.5),(2.05,.5,3.0),mat('#777d86',.4,.9),.04);poly(rr(1.9,2.85,.1),.04,ST(.28),(0,-.26,1.5),bev=.015);cyl((0,-.28,1.95),(0,-.31,1.95),.78,mat('#d9dde3',.1,1),.01);cyl((0,-.31,1.95),(0,-.34,1.95),.2,mat('#a9aeb7',.25,1),.02);box((0,-.285,.72),(1.5,.006,.8),mat('#f4f5f7',.6),0);text('SEAPORT',.2,(0,-.292,.88),mat('#1f7a3a',.6),d=.001);text('500 GB HDD',.13,(0,-.292,.6),mat('#22262e',.6),d=.001);[cyl((x,-.28,z),(x,-.3,z),.06,mat('#4a4f58',.4,.9),.01) for x in(-.85,.85) for z in(.14,1.5,2.86)]
            poly([(-.06,-.5),(.06,-.5),(.16,.4),(0,.62),(-.16,.4)],.03,mat('#9aa0aa',.25,1),(.45,-.33,1.55),rot=(90,-35,0),bev=.01)
        return
    if n==1:
        with lean(a=-12):poly(rr(2.0,2.85,.12),.2,mat('#1c1e23',.42,.5),(0,0,1.43),bev=.04);box((.62,-.105,2.4),(.42,.01,.42),mat('#e8562a',.5),.005);text('SOLARIS',.26,(-.1,-.105,1.55),mat('#eef0f3',.5),d=.003);text('S8 · 1 TB',.15,(-.1,-.105,1.25),mat('#aab0ba',.5),d=.003);pins(16,-.7,.3,-.09,.02,.035,.06)
        return
    with at((0,0,.5),(0,0,0)):
        with at((0,0,.0),(-62 if 0 else -20,0,0)):
            box((0,0,0),(4.0,.05,1.1),mat('#15171b',.4,coat=.4),.01);pins(24,-.45,.45,-.03,0) if 0 else [box((-1.97,-.028,-.45+i*.05),(.12,.01,.03),GOLD(),0) for i in range(19) if i not in(5,6)]
            if n==2:[box((x,-.06,0),(w,.08,.8),mat('#0d0e10',.35),.01) for x,w in((-.85,.6),(.05,.95),(1.2,.95))];box((.6,-.103,0),(2.2,.004,.62),mat('#23408f',.5),0);text('WESTLAND 2 TB',.2,(.6,-.108,0),mat('#ffffff',.5),d=.001)
            else:
                box((.1,-.16,0),(3.6,.26,1.08),mat('#1a1b1f',.32,.8),.04);[box((.1,-.3,-.45+i*.15),(3.5,.1,.045),mat('#24262c',.3,.85),.01) for i in range(7)];box((-1.2,-.36,0),(.75,.03,.9),mat('#17181b',.4,.6),.01);text('S9',.36,(-1.2,-.378,.0),mat('#f1f3f6',.4,e=.6),d=.003);box((.1,-.3,.56),(3.5,.06,.04),mat('#ff7a3a',.3,e=4),.01)
def psu(n,v=0):
    b=[mat('#a9aeb6',.4,.9,var=.1),mat('#1b1c20',.5,.4,bump=.05),mat('#17181c',.45,.5),mat('#101114',.35,.6)][n]
    box((0,0,.95),(3.3,3.0,1.8),b,.06);box((0,-1.505,1.0),(2.9,.02,1.45),mat(['#e8e6dc','#e04a2a','#ffd42a','#d6b36a'][n],.5) if n<3 else mat('#15161a',.3,.7),.01)
    t=mat('#22262e' if n in(0,2) else '#ffffff' if n==1 else '#e0b04a',.4,.8 if n==3 else 0);text(['300 W','500 W','750 W','1000 W'][n],.52,(0,-1.52,1.12),t,d=.004);text(['SIN MARCA','EVORA · BRONCE','ARMADA · ORO','SONATA · PLATINO'][n],.18,(0,-1.52,.62),t,d=.003)
    cyl((0,0,1.84),(0,0,1.86),1.25,mat('#0a0b0d',.6),0);fan((0,0,1.72),1.22,b,mat('#1c1e23',.45),mat('#24262c',.4),rot=(0,0,0),d=.2,round_=True)
    for i in range(6):ring((0,0,1.88),.2+i*.2,.016,mat('#c9cdd4' if n==0 else '#2a2c32',.3,.9),rot=(0,0,0))
    for a in(0,90):box((0,0,1.88),(2.5,.05,.02),mat('#c9cdd4' if n==0 else '#2a2c32',.3,.9),0,rot=(0,0,a+45))
    cs=['#d8232f','#e6c12a','#2a2c31','#e6762a'] if n<1 else ['#141518']*4
    for i in range(6 if n<2 else 4):
        x=1.7;y=-.6+i*.22;tube([(1.6,y,.6),(2.2,y-.1,.75),(2.6+i*.05,y-.4,.3),(2.5+i*.08,y-1.0,.1+i*.02)],.05 if n<1 else .075,mat(cs[i%4],.6),smooth=True)
def cool(n,v=0):
    al=mat('#c6cad1',.28,1)
    if n==0:
        for i in range(44):a=i/44*2*pi;box((math.cos(a)*.95,math.sin(a)*.95,.35),(.75,.03,.65),al,0,rot=(0,0,math.degrees(a)+12))
        cyl((0,0,.05),(0,0,.65),.6,al,.02);fan((0,0,.85),1.25,mat('#1a1c20',.5),mat('#202329',.5),mat('#f0f1f3',.5),rot=(0,0,0),d=.35,n=7,round_=True);[box((x*1.15,y*1.15,.35),(.2,.2,.7),mat('#e8eaed',.5),.05,rot=(0,0,45)) for x in(-1,1) for y in(-1,1)];return
    def tower(y,w,h,z=.9,t=.65,m=al):
        [box((0,y,z+i*.082),(w,t,.018),m,0) for i in range(int(h/.082))]
        for x in(-w*.36,-w*.13,w*.13,w*.36):cyl((x,y,.3),(x,y,z+h+.08),.055,mat('#c77b4a',.22,1) if n==1 else ST(.2),.02)
    if n==1:box((0,0,.25),(1.1,.9,.3),al,.03);tower(0,2.3,2.5);fan((0,-.5,2.15),1.13,mat('#1a1c20',.45),mat('#e9edf3',.35,tr=.4),mat('#22252b',.4),d=.28,led=mat('#35d6ff',.3,e=4));box((0,0,3.43),(2.3,.65,.05),mat('#1a1c20',.4,.5),.01)
    elif n==2:
        box((0,.3,.25),(1.1,1.2,.3),al,.03);tower(-.15,2.75,2.7);tower(1.05,2.75,2.7);[(fan((0,y,2.2),1.3,mat('#d9c3a0',.55),mat('#7a4a33',.5),mat('#7a4a33',.45),d=.28)) for y in(-.68,.45)];[cyl((x,-.86,z),(x,-.7,z),.14,mat('#7a4a33',.6),.02) for x in(-1.2,1.2) for z in(1.0,3.4)]
    else:
        with at((0,.5,0),(-4,0,0)):
            box((0,.2,1.45),(7.0,.3,2.5),mat('#17181c',.4,.5),.05);box((0,.05,1.45),(6.6,.03,2.2),mesh_mat('#2a2d33',10,.2),0)
            for i in range(3):fan(((i-1)*2.25,-.08,1.45),1.08,mat('#1a1c20',.45),mat('#5b6070',.35,tr=.3),mat('#24262c',.4),d=.26,led=mat(['#ff3d9a','#35d6ff','#8a5bff'][i],.3,e=7))
        for d in(0,.28):tube([(3.3,.6,2.2-d*2),(4.3,.2,2.3-d*2),(4.2,-1.1,1.2),(2.2+d,-1.7,.45)],.12,mat('#0e0f12',.65,bump=.4,bs=120),smooth=True)
        with at((1.5,-1.9,.75),(35,0,0)):cyl((0,0,-.45),(0,0,.1),.75,mat('#17181c',.3,.7),.05);cyl((0,0,.1),(0,0,.12),.64,mat('#050712',.1,coat=1),0);ring((0,0,.11),.66,.03,mat('#35d6ff',.3,e=7),rot=(0,0,0));text('38°C',.36,(0,0,.13),mat('#dff6ff',.4,e=3),rot=(0,0,0),d=.002)
def net(n,v=0):
    led=lambda x,y,z,c='#3fe06a':cyl((x,y,z),(x,y-.012,z),.03,mat(c,.3,e=7),0,n=16)
    def ant(x,y,z,h,a,m,b=0,w=.09):
        with at((x,y,z),(b,a,0)):cyl((0,0,0),(0,0,.2),w*.75,m,.02);box((0,0,.2+h/2),(w*2,w*1.1,h),m,.05)
    if n==0:c=mat('#c8cbc6',.55,bump=.05);box((0,0,.3),(2.7,1.7,.42),c,.08);box((0,-.85,.3),(2.4,.02,.2),mat('#4a4f58',.4),.01);[led(-.9+i*.3,-.86,.3,['#3fe06a','#3fe06a','#ffb02e','#ff3b3b','#4a4f58'][i]) for i in range(5)];ant(-1.05,.85,.35,1.9,-14,c,-6);ant(1.05,.85,.35,1.6,24,c,-14);[box((0,-.2+i*.16,.515),(1.6,.05,.01),mat('#8f938e',.7),0) for i in range(4)];return
    if n==1:
        d=mat('#1a1c21',.3,coat=.4);soft((0,0,.3),(3.0,1.9,.5),d,.25);[ant(x,.8,.35,1.9,a,d,-4) for x,a in((-1.25,-10),(1.25,10))];[led(-.5+i*.25,-.93,.27,'#35d6ff') for i in range(5)];text('TERALINK',.2,(0,-.2,.555),mat('#8a909a',.4),rot=(0,0,0),d=.002);[tube([(-1.2+i*.12,.6-i*.28,.555),(1.2-i*.12,.6-i*.28,.555)],.012,mat('#30343c',.4)) for i in(0,4)];return
    if n==2:
        w=mat('#eceef1',.3,coat=.3);poly([(-1.7,0),(1.7,0),(1.3,.55),(-1.3,.55)],1.9,w,(0,0,.1),bev=.1);[ant(x,.85,.4,2.2,a,w,-4) for x,a in((-1.4,-12),(-.5,-3),(.5,3),(1.4,12))];box((0,-.96,.22),(1.7,.02,.035),mat('#35d6ff',.3,e=7),.01);[box((-.75+i*.3,0,.655),(.13,1.1,.02),mat('#cfd3d9',.5),.01) for i in range(6)];return
    d=mat('#15161a',.4,.4);r=mat('#d8232f',.3,.7);O=circ(1.7,8,a0=pi/8);poly(O,.45,d,(0,0,.35),rot=(0,0,0),bev=.08);poly(circ(1.15,8,a0=pi/8),.1,mat('#1f2126',.35,.6),(0,0,.6),rot=(0,0,0),bev=.03,holes=[circ(.75,8,a0=pi/8)]);cyl((0,0,.55),(0,0,.6),.72,mesh_mat('#2a2d33',11,.33),0);cyl((0,0,.5),(0,0,.52),.72,mat('#ff2a2a',.4,e=1.500),0);text('STORM',.2,(0,-1.32,.585),mat('#ffffff',.4,e=1),rot=(0,0,0),d=.002)
    for i in range(8):
        a=i*pi/4+pi/8;x,y=math.cos(a)*1.62,math.sin(a)*1.62
        with at((x,y,.35),(0,0,math.degrees(a)-90)):
            with at((0,0,0),(-16,0,0)):cyl((0,0,0),(0,0,.25),.1,r,.02);box((0,0,1.0),(.3,.1,1.6),d,.05);box((0,.055,1.0),(.05,.01,1.3),r,0);box((0,-.055,1.0),(.05,.01,1.3),r,0)
def base5(z,r,m,wm,w=.16):
    for i in range(5):a=R(i*72+18);x,y=math.cos(a)*r,math.sin(a)*r;tube([(0,0,z),(x*.5,y*.5,z-.05),(x,y,z-.28)],.13,m,smooth=True);[cyl((x-.09*q,y-.0,w),(x-.18*q,y,w),w,wm,.03) for q in(-1,1)]
def chair(n,v=0):
    wm=mat('#17181b',.6)
    if n==0:
        scan('plastic_monobloc_chair_01',(0,0,0),0);return
        w=mat('#e6e8ea',.45,coat=.1);[tube([(x*1.6,y*1.5-.1,4.2),(x*1.9,y*2.0-.1,0)],.16,w) for x in(-1,1) for y in(-1,1)];poly(rr(3.9,3.7,.7),.22,w,(0,-.1,4.3),rot=(0,0,0),bev=.08)
        with at((0,1.7,4.3),(-14,0,0)):
            poly(rr(3.9,4.2,.9,z=2.2),.18,w,holes=[rr(.32,2.5,.15,x=(i-2)*.62,z=2.2) for i in range(5)],bev=.06)
        for s in(-1,1):tube([(s*2.0,-1.6,4.2),(s*2.15,-1.5,5.9),(s*2.15,.8,6.0),(s*1.95,1.9,6.1)],.17,w,smooth=True)
        return
    m=[0,mat('#c3c8d0',.3,.9),mat('#1b1c20',.4,.5),mat('#c9cdd4',.25,1)][n];base5(1.05,2.9,m,wm,.28);cyl((0,0,.9),(0,0,3.6),.2,mat('#1a1b1f',.3,.7),.02)
    if n==1:
        f=FO('jersey_melange','#38506e',.29,.95);soft((0,0,4.2),(4.3,4.2,.95),f,.3)
        with at((0,1.95,4.4),(-10,0,0)):soft((0,0,2.2),(3.6,.7,3.6),f,.3);tube([(0,.3,-.8),(0,.45,.8)],.18,m)
        for s in(-1,1):tube([(s*1.7,.3,3.9),(s*2.5,.3,4.2),(s*2.5,.2,5.5)],.1,wm,smooth=True);soft((s*2.5,-.1,5.6),(.5,2.3,.25),wm,.5)
    elif n==2:
        L=FO('leather_white','#1d1e21',.3,.5,sat=0);Q=FO('leather_white','#9c1f28',.3,.5,sat=0);soft((0,-.1,4.3),(3.2,4.3,.95),L,.3);[soft((s*1.85,-.2,4.5),(1.0,4.3,1.0),Q,.45,rot=(0,s*-14,0)) for s in(-1,1)]
        with at((0,1.9,4.5),(-13,0,0)):
            poly([(-1.75,0),(1.75,0),(2.2,2.2),(2.35,4.3),(1.75,4.9),(1.65,6.6),(1.1,7.3),(-1.1,7.3),(-1.65,6.6),(-1.75,4.9),(-2.35,4.3),(-2.2,2.2)],.75,L,holes=[rr(.75,.4,.18,x=s*.75,z=5.75) for s in(-1,1)],bev=.3,seg=6);[soft((s*1.75,-.35,3.0),(.75,.6,3.8),Q,.55) for s in(-1,1)];soft((0,-.62,6.2),(2.2,.6,.95),Q,.55);soft((0,-.65,1.4),(2.6,.65,1.25),Q,.5);text('V',.55,(0,-.94,6.2),mat('#ffffff',.5),d=.01);[box((x,-.385,2.8),(.035,.02,3.2),mat('#d8232f',.6),0) for x in(-.7,0,.7)]
        for s in(-1,1):tube([(s*2.0,.3,3.9),(s*2.65,.3,4.1),(s*2.65,.2,5.7)],.14,m,smooth=True);soft((s*2.65,-.1,5.85),(.62,2.4,.28),wm,.4)
    else:
        g=mesh_mat('#2f6f6b',9,.2,.7,0);K=mat('#23262b',.4,.4)
        poly(rr(4.4,4.2,1.0),.1,g,(0,-.1,4.4),rot=(4,0,0),bev=0);ring((0,-.1,4.4),1,.14,K,rot=(4,0,0),s=(2.2,2.1,1))
        with at((0,1.9,4.6),(-14,0,0)):
            P=[(-1.6,0),(1.6,0),(2.25,2.6),(2.0,5.2),(1.4,5.7),(-1.4,5.7),(-2.0,5.2),(-2.25,2.6)];poly(P,.05,g,bev=0);tube([(x,0,z) for x,z in P],.13,K,cyc=True,smooth=True);[poly([(s*.15,1.2),(s*1.2,1.0),(s*1.1,1.9),(s*.15,2.1)],.14,K,(0,.12,0),bev=.05) for s in(-1,1)];tube([(0,.35,-.4),(0,.4,3)],.16,m)
        for s in(-1,1):tube([(s*1.9,.9,4.3),(s*2.7,.7,4.5),(s*2.7,.4,5.9)],.13,K,smooth=True);soft((s*2.7,-.1,6.05),(.7,2.4,.28),wm,.45)
    if n!=0:box((0,.1,3.75),(2.0,2.0,.25),mat('#1a1b1f',.4,.5),.05)
def DM(n):return [mat('#dcd8cc',.5,bump=.06,bs=60,coat=.1),wood('#b98a55','#d3a56c','#e2bb84'),mat('#23262c',.45,.1,bump=.1,bs=140),wood('#4a2a17','#6f4226','#8a5836',rough=.34,coat=.3)][n]
def desk(n,v=0):
    m=DM(n)
    if n==0:
        box((0,0,7.2),(11,6,.25),m,.08);g=mat('#8f959f',.35,.9)
        for s in(-1,1):tube([(s*4.9,-2.4,7.0),(s*2.0,2.4,.0)],.1,g) if 0 else [tube([(s*4.6,y,7.05),(s*4.2,-y,.05)],.11,g) for y in(-2.3,2.3)];tube([(s*4.2,-2.3,.1),(s*4.2,2.3,.1)],.1,g)
    elif n==1:
        box((0,0,7.2),(12,6,.35),m,.04);d=wood('#b98a55','#d3a56c','#e2bb84',axis='Z');box((-5.7,0,3.5),(.35,5.8,7),d,.03);box((4.2,0,3.5),(3.2,5.6,7),d,.03);[box((4.2,-2.85,1.4+i*2.1),(3.0,.12,1.95),m,.03) or cyl((4.2,-2.95,1.4+i*2.1),(4.2,-3.15,1.4+i*2.1),.17,mat('#3a3e46',.3,.9),.03) for i in range(3)]
    elif n==2:
        poly([(-7,-3),(7,-3),(7,3),(-2.2,3),(-2.2,7),(-7,7)],.3,m,(0,0,7.2),rot=(0,0,0),bev=.05);[box((x,y,3.5),(.4,.4,7),mat('#15161a',.4,.7),.04) for x,y in((-6.7,-2.7),(6.7,-2.7),(6.7,2.7),(-6.7,6.7),(-2.5,6.7),(-2.5,2.7))];tube([(-7.03,7,7.05),(-7.03,-3.05,7.05),(7.03,-3.05,7.05),(7.03,3,7.05)],.05,mat('#ff3d9a',.3,e=9))
    else:
        poly(rr(14,6.4,.3),.3,m,(0,0,7.2),rot=(0,0,0),bev=.09);g=mat('#1b1c20',.4,.7)
        for s in(-1,1):box((s*4.5,0,.12),(.7,5.8,.24),g,.06);box((s*4.5,0,2.4),(.75,.75,4.5),g,.04);box((s*4.5,0,5.6),(.6,.6,3),mat('#2c2e34',.35,.8),.03);box((s*4.5,0,6.95),(.6,5,.2),g,.04)
        box((0,0,6.8),(8.6,.6,.35),g,.03);box((5.4,-3.1,6.95),(1.3,.25,.2),g,.04);text('72',.18,(5.4,-3.235,6.95),mat('#35d6ff',.3,e=5),d=.002)
def led(n,v=0):
    if n==0:
        with at((0,0,0)):cyl((0,0,2.5),(0,0,3.1),.38,mat('#e9ebee',.4),.05);tube([(0,0,3.1),(0,0,4.2)],.04,mat('#17181b',.6));ball((0,0,1.75),.62,mat('#fff2d0',.2,e=1.6),(1,1,1.08));lathe([(.3,2.5),(.33,2.2),(.5,2.05)],mat('#fff2d0',.2,e=1.2))
        return
    cs=['#ff3d9a','#ff7a3a','#ffd42a','#3fe06a','#35d6ff','#5a7bff','#a05bff']
    def reel(x,y,off,tl):
        N=150;[None for _ in [0]];P=[(math.cos(i/N*6*pi)*(1.25+i/N*.55),math.sin(i/N*6*pi)*(1.25+i/N*.55)) for i in range(N)]
        with at((x,y,.35)):
            cyl((0,0,-.33),(0,0,-.27),1.95,mat('#e9ebee',.35,alpha=.9),.02);cyl((0,0,-.3),(0,0,.3),.55,mat('#e9ebee',.4),.03)
            for i in range(0,N-1,1):
                a,b=P[i],P[i+1];mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2;an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));L=math.dist(a,b);box((mx,my,0),(L*1.05,.03,.45),mat('#f0f2f5',.5),0,rot=(0,0,an))
                if i%4==0:box((mx*1.012,my*1.012,.0),(.12,.05,.14),mat(cs[(i//8+off)%7],.3,e=8),0,rot=(0,0,an))
            for i in range(tl):t=i/tl;box((1.8+t*2.4,-.3-t*t*1.6,-.31),(2.6/tl+.02,.3,.02),mat('#f0f2f5',.5),0,rot=(0,0,-45*t));box((1.8+t*2.4,-.3-t*t*1.6,-.29),(.1,.1,.04),mat(cs[(i+off)%7],.3,e=8),0)
    if n==1:reel(0,0,0,9)
    else:
        w=mat('#c9ccd4',.8);box((0,0,-.05),(6,6,.1),wood('#5a3a26','#7a5236','#946a49'),0);box((0,3,2.4),(6,.1,4.9),w,0);box((-3,0,2.4),(.1,6,4.9),w,0);box((0,.0,4.9),(6,6,.08),w,0)
        for p,q,c in(((-2.9,2.9,4.75),(3,2.9,4.75),'#ff3d9a'),((-2.9,2.9,4.75),(-2.9,-3,4.75),'#35d6ff'),((-2.9,2.9,.1),(3,2.9,.1),'#8a5bff'),((-2.9,2.9,.1),(-2.9,-3,.1),'#ff3d9a')):tube([p,q],.06,mat(c,.3,e=22))
        box((.4,2.2,1.5),(3.2,1.2,.12),mat('#1b1c20',.4),.02);[box((.4+s*1.4,2.2,.75),(.12,1.1,1.5),mat('#1b1c20',.4),.02) for s in(-1,1)];box((.4,2.4,2.4),(2,.08,1.15),mat('#0c0d10',.3),.02);box((.4,2.35,2.4),(1.9,.02,1.05),m1.SC(e=2),0)
def neon(n,v=0):
    if n==0:
        w=mat('#e4d6bd',.9,bump=.35,bs=14);box((0,0,2),(4,.2,4),w,.02);tube([(-.3,-.11,3.0),(.05,-.11,2.6),(-.15,-.11,2.2),(.3,-.11,1.7),(.2,-.11,1.3)],.018,mat('#7a6a50',.9));cyl((.9,-.08,3.2),(.9,-.3,3.2),.07,ST(.3),.01);cyl((.9,-.3,3.2),(.9,-.33,3.2),.13,ST(.3),.02);return
    if n==1:
        P=[(.45,4.4),(-1.05,2.2),(.0,2.2),(-.5,.1),(1.15,2.65),(.1,2.65),(.45,4.4)];poly([(x*1.28+.0,(z-2.25)*1.12+2.25) for x,z in P[:-1]],.06,mat('#14161b',.25,coat=.8,alpha=.75),(0,.12,0),bev=.01);tube([(x,0,z) for x,z in P],.075,mat('#ffdc3a',.3,e=5),cyc=False);[cyl((x,0,z),(x,.14,z),.05,mat('#c9cdd4',.4),.01) for x,z in P[1:5]];tube([(-.5,.1,.1),(-.6,.12,-.2),(-.3,.1,-.5)],.025,mat('#111',.6) if 0 else mat('#111111',.6),smooth=True)
    else:
        poly(rr(5.2,2.5,.4),.1,mat('#101218',.2,coat=.9),(0,.14,1.4),bev=.03);O=rr(4.7,2.0,.3);tube([(x,0,z+1.4) for x,z in O],.055,mat('#35d6ff',.3,e=6),cyc=True);p=mat('#ff4d9a',.3,e=6);T=lambda *q:tube([(x,-.02,z+1.4) for x,z in q],.065,p)
        T((-1.85,.6),(-1.85,-.6),(-1.1,-.6));T((-.65,.6),(-.65,-.6));T((-.2,.6),(.25,-.6),(.7,.6));T((1.85,.6),(1.1,.6),(1.1,-.6),(1.85,-.6));T((1.1,0),(1.65,0));ball((2.0,-.02,2.13),.08,mat('#ff3030',.3,e=14))
def poster(x,z,w,h,bg,fn,rot=0):
    with at((x,0,z),(0,rot,0)):box((0,.03,0),(w+.1,.05,h+.1),mat('#111216',.4),.01);box((0,0,0),(w,.01,h),bg,0);fn()
def grad(*c):
    k=('gr',)+c
    from kit import _m
    if k in _m:return _m[k]
    M,t,B=nodes('gr');co=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=ramp(t,[(i/(len(c)-1),q) for i,q in enumerate(c)]);t.links.new(co.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs['Z'],r.inputs[0]);t.links.new(r.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.45;_m[k]=M;return M
def wall(n,v=0):
    P=lambda pts,c,y=-.012:poly(pts,.006,mat(c,.5),(0,y,0),bev=0)
    def A():P(circ(.45,x=.25,z=.55),'#ffe08a');P([(-1,-1.3),(-1,-.2),(-.4,.35),(.1,-.3),(.5,.1),(1,-.5),(1,-1.3)],'#2b1a4a',-.02);P([(-1,-1.3),(-1,-.8),(0,-.5),(1,-.95),(1,-1.3)],'#120a26',-.028)
    def B():text('GG',.95,(0,-.02,.15),mat('#101218',.5),d=.004);text('BUENA PARTIDA',.15,(0,-.02,-.6),mat('#101218',.5),d=.004)
    def C_():P(rr(1.35,.85,.35),'#f4f6fa');P(circ(.12,x=-.35,z=.0),'#d8232f',-.02);P(circ(.12,x=.35,z=.0),'#2f7bff',-.02);P(rr(.4,.1,.03,x=-.35,z=.2),'#22262e',-.02);text('PLAYER 1',.2,(0,-.02,-.8),mat('#ffffff',.5),d=.004)
    if n==0:box((0,.1,2.2),(4.4,.2,4.4),mat('#dccfb6',.9,bump=.3,bs=10),.02);tube([(-.6,-.01,4.2),(-.3,-.01,3.4),(-.7,-.01,2.8),(-.2,-.01,2.1)],.016,mat('#7a6a50',.9));box((.9,-.005,2.6),(1.1,.01,1.5),mat('#e9dfca',.9),0);[cyl((x,0,3.25),(x,-.03,3.25),.03,ST(),0) for x in(.45,1.35)];return
    if n==1:lamina(-1.35,2.7,2,2.7,AF('a'),-1);lamina(.95,3.1,1.7,2.3,AF('b'),.5);lamina(1.15,.95,2.2,1.6,AF('c'));return
    if n==2:
        lamina(-1.5,3.6,1.6,2.1,AF('a'));lamina(1.0,3.75,2.4,1.75,AF('c'));box((0,-.45,1.3),(5,1,.18),wood('#6f4226','#8a5836','#a06c45'),.03);[box((s*1.9,-.2,1.05),(.12,.5,.35),mat('#17181b',.4,.7),.02) for s in(-1,1)]
        scan('book_encyclopedia_set_01',(-1.45,-.45,1.39),0,.62);scan('ceramic_vase_03',(-.3,-.45,1.39),20,.42)
        lathe([(0,0),(.4,0),(.4,.18),(.12,.24),(.09,.5),(.28,.62),(.42,.95),(.44,1.35),(.38,1.35),(.34,.95),(0,.7)],mat('#e0b04a',.18,1),(.65,-.45,1.39));[ring((.65+s*.5,-.45,2.45),.2,.035,mat('#e0b04a',.18,1)) for s in(-1,1)]
        box((1.75,-.45,1.75),(.85,.6,.72),mat('#22252b',.35),.06);box((1.75,-.755,1.8),(.68,.01,.5),m1.SC(e=2),.02);return
    cs=['#7a4bd8','#2b2e36','#ff5fa2','#2b2e36','#35b8d8','#2b2e36','#7a4bd8','#2b2e36','#ff5fa2']
    for i in range(9):
        x,z=(i%3-1)*1.42,.75+(i//3)*1.42;m=mat(cs[i],.97,bump=.6,bs=60,sheen=.3);box((x,.1,z),(1.38,.12,1.38),m,.02)
        if i%2:[poly([(-.13,0),(.13,0),(0,.36)],1.36,m,(x-.52+j*.26,.05,z),rot=(0,0,0),bev=.01) if 0 else box((x-.52+j*.26,-.08,z),(.15,.3,1.36),m,.05) for j in range(5)]
        else:
            bm=bmesh.new();q=.68;b=[bm.verts.new((sx*q,.05,sz*q)) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))];t=bm.verts.new((0,-.35,0));[bm.faces.new((b[j],b[(j+1)%4],t)) for j in range(4)];o=bm_obj(bm,m,smooth=0);o.location=(x,0,z)
def fur(o,c1,c2,L=.09,n=9000,wid=.006,seed=1):
    M,t,B=nodes('fur');h=t.nodes.new('ShaderNodeHairInfo');r=ramp(t,[(0,c1),(.45,c2),(1,c2)]);t.links.new(h.outputs['Intercept'],r.inputs[0]);t.links.new(r.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.6;B.inputs['Sheen Weight'].default_value=.3;o.data.materials.append(M)
    p=o.modifiers.new('p','PARTICLE_SYSTEM').particle_system.settings;p.type='HAIR';p.count=n;p.hair_length=L;p.render_type='PATH';p.child_type='INTERPOLATED';p.rendered_child_count=12;p.material=len(o.data.materials);p.root_radius=wid*10;p.tip_radius=wid*2;p.radius_scale=.1;p.roughness_1=L*.2;p.roughness_2=L*.25;p.clump_factor=.25;p.brownian_factor=L*.12;p.render_step=3;return p
def rug(n,v=0):
    if n==0:
        for i in range(9):[box((-3.6+(i%2)*.9+j*1.8*1.0-0,-2.4+i*.6,.05),(1.79,.59,.1),wood('#a8713c','#c48a52','#d6a06a',scale=1+((i*5+j*3)%4)*.25),.01) for j in range(5)]
        return
    if n==1: # lana tejida con borde
        cr,az=FO('poly_wool_herringbone','#c9bda6',.34,.97,sat=.4),FO('poly_wool_herringbone','#3f4c58',.34,.97,sat=.4);cyl((0,0,0),(0,0,.13),3.4,az,.05,n=96);cyl((0,0,.1),(0,0,.145),2.95,cr,.02,n=96);ring((0,0,.13),2.62,.05,az,rot=(0,0,0),n=96);ring((0,0,.13),2.45,.025,az,rot=(0,0,0),n=96);return
    bm=bmesh.new();random.seed(3);nx,ny=70,48;W,H=3.3,2.2 # felpa: superficie irregular con la foto del pelo rizado
    def alt(x,y):
        d=min(W-abs(x),H-abs(y));k=min(1,max(0,d/.35));return .06+.24*k**.5+(noise(Vector((x*3.1,y*3.1,0)))*.05+noise(Vector((x*8,y*8,4)))*.035)*k
    V=[[bm.verts.new((x+noise(Vector((y*2,1,x)))*.05,y+noise(Vector((x*2,7,y)))*.05,alt(x,y))) for y in[(-1+2*j/ny)*H for j in range(ny+1)]] for x in[(-1+2*i/nx)*W for i in range(nx+1)]]
    for i in range(nx):
        for j in range(ny):bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    bm_obj(bm,FO('curly_teddy_natural','#cfc3b0',.55,.97,sat=.8));box((0,0,.03),(6.5,4.3,.06),mat('#8d8272',.95),.02)
def leaf(L,W,m,bend=.6,split=0):
    bm=bmesh.new();N=14;V=[]
    for i in range(N+1):
        t=i/N;w=W*math.sin(min(1,t*1.12)**.75*pi)**.8 if 0<t<1 else 0.004;z=math.sin(t*bend*pi/2)*L*.9 if 0 else L*t*math.cos(bend*t);y=-L*t*math.sin(bend*t);V.append([bm.verts.new((s*w,y-abs(s)*-.10*W,z)) for s in(-1,-.5,0,.5,1)])
    for i,(p,q) in enumerate(zip(V,V[1:])):
        for j in range(4):
            if split and i%4==2 and j in(0,3) and i>2:continue
            bm.faces.new((p[j],p[j+1],q[j+1],q[j]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3);o=bm_obj(bm,m);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.018;return o
def pot(r,h,m):lathe([(0,0),(r*.72,0),(r*.98,h*.86),(r*1.08,h*.86),(r*1.1,h),(r*.95,h),(r*.92,h*.88),(0,h*.88)],m);cyl((0,0,h*.8),(0,0,h*.9),r*.92,mat('#3a2718',.98,bump=1,bs=20),0)
def monstera(s=1,pm='#e8e4da',seed=3,n=11):
    random.seed(seed);pot(.85*s,1.35*s,mat(pm,.45,bump=.08));
    for i in range(n):
        a=i*137.5;h=(1.5+i%4*.55+random.random()*.3)*s;ra=(.45+random.random()*.75)*s;x,y=math.cos(R(a))*ra,math.sin(R(a))*ra;g=mat(['#1f6b34','#2c7f3d','#3a9148','#246f3a'][i%4],.35,coat=.25,sss=.0);z=1.15*s+h;tube([(x*.1,y*.1,1.15*s),(x*.5,y*.5,1.15*s+h*.6),(x,y,z)],.035*s,mat('#4a8a3f',.5),smooth=True)
        with at((x,y,z),(0,0,a+90)):
            with at((0,0,0),(48+random.random()*22,0,random.uniform(-15,15))):leaf(1.35*s,.52*s,g,.9,1)
def plant(n,v=0):
    if n==0:pot(1.0,1.4,mat('#b8623a',.8,bump=.2,bs=30));tube([(0,0,1.2),(.08,0,1.9),(-.1,0,2.4)],.04,mat('#8a7248',.9),smooth=True);[tube([(0,0,2.0),(s*.35,0,2.2),(s*.5,-.1,1.9)],.02,mat('#8a7248',.9),smooth=True) for s in(-1,1)];return
    def succ(x,y,s,m):
        with at((x,y,0),(0,0,0),s):
            pot(.6,.75,mat(m,.45));
            for j in range(4):
                for i in range(9-j*2):
                    with at((0,0,.72+j*.1),(0,0,i*360/(9-j*2)+j*20)):soft((0,-.42+j*.1,.08+j*.05),(.26,.6-j*.09,.14),mat(['#7fb8a0','#8cc4ab','#9fd0b6','#c9d8a8'][j],.5,sss=.1),.7,rot=(-22-j*14,0,0))
    if n==1:scan('potted_plant_02',(-.3,.3,0),20,.8);scan('potted_plant_04',(2.7,-2.3,0),0,1.15);return
    scan('potted_plant_02',(2.0,.2,0),200,.85);scan('potted_plant_01',(-2.0,.5,0),40,.95);scan('potted_plant_04',(-.2,-2.3,0),70,1.1);return
    with at((.6,.4,0)):monstera(1.25,'#2f3a45',5,14)
    with at((-1.6,.2,0)):
        pot(.7,1.0,mat('#e8e4da',.45))
        for i in range(12):
            with at((math.cos(i*2.4)*.25,math.sin(i*2.4)*.25,.85),(0,0,i*137)):
                with at((0,0,0),(8+i%3*7,0,0)):leaf(2.3+i%4*.35,.13,mat('#3f7f4a' if i%2 else '#6fa05a',.4,coat=.2),.18)
    succ(-.6,-1.25,.75,'#c9763f')
    with at((1.95,-1.1,0)):
        pot(.5,.6,mat('#7c5cff',.4));lathe([(0,.5),(.3,.55),(.36,.95),(.3,1.4),(.12,1.6),(0,1.62)],mat('#3f8a4f',.6));[tube([(math.cos(a)*.34*k,math.sin(a)*.34*k,z),(math.cos(a)*.44*k,math.sin(a)*.44*k,z+.03)],.008,mat('#f1ead0',.6)) for a in[i*pi/6 for i in range(12)] for z,k in((.75,1),(.95,1.05),(1.15,1),(1.35,.85))];ball((.05,-.05,1.66),.12,mat('#ff5fa2',.5))
def catg(s=1):
    O1,O2='#a8541a','#eea04c'
    def b(p,r,sc,rot=(0,0,0),n=2500,L=.13,c=(O1,O2)):o=ball(p,r,mat(c[1],.9),sc,rot,20);fur(o,*c,L,n,.007);return o
    b((0,.25,.72),.78,(1.25,.95,.92),n=5000);b((-.55,-.25,.55),.5,(.9,1.1,1),n=2000);b((.55,.15,.6),.62,(1,1.05,.95),n=2500);b((-.62,-.42,1.42),.47,(1.05,.95,.92),n=3200,L=.1)
    for q in(-1,1):
        with at((-.62+q*.27,-.36,1.75),(0,q*16,0)):e=lathe([(.2,0),(.13,.2),(0,.4)],mat(O2,.9));e.scale=(1,.45,1);fur(e,O1,O2,.06,700,.006);e2=lathe([(.13,.02),(.08,.16),(0,.3)],mat('#e8a090',.8));e2.scale=(1,.3,1);e2.location=(0,-.06,0)
        ball((-.62+q*.185,-.855,1.47),.105,mat('#c9d34a',.03,coat=1),(1,.6,1));ball((-.62+q*.185,-.915,1.47),.075,mat('#07080a',.03,coat=1),(.48,.35,1));ball((-.62+q*.185+.03,-.945,1.51),.014,mat('#ffffff',.3,e=6));b((-.62+q*.11,-.86,1.27),.13,(1,.75,.8),n=700,L=.05,c=('#e8d2b8','#fff6ea'));b((-.75+q*.24,-.72,.14),.17,(1,1.5,.85),n=700,L=.05,c=('#e8d2b8','#fff6ea'))
        for j in range(3):tube([(-.62+q*.14,-.96,1.27+j*.03),(-.62+q*.5,-1.05,1.24+j*.09),(-.62+q*.75,-1.0,1.18+j*.14)],.005,mat('#ffffff',.5),smooth=True)
    b((-.68,-.62,.75),.34,(.9,.5,1.2),n=1200,L=.12,c=('#e8d2b8','#fff6ea'));ball((-.62,-.965,1.335),.04,mat('#d9707a',.35),(1.2,.7,.8))
    pts=[(1.1,.4,.45),(1.55,.1,.25),(1.4,-.55,.2),(.8,-.8,.2),(.2,-.85,.2)];[b(Vector(pts[i]).lerp(Vector(pts[i+1]),t/4),.17,(1,1,1),n=420,L=.1) for i in range(4) for t in range(4)]
    ring((-.62,-.35,1.1),.4,.05,mat('#d8232f',.5),rot=(12,0,0),s=(1,.9,1));ball((-.62,-.8,1.02),.07,mat('#e0b04a',.25,1))
def pet(n,v=0):
    if n==0:
        f=mat('#7a6bb0',.95,bump=.6,bs=40,sheen=.5);lathe([(0,.0),(1.5,0),(1.85,.3),(1.8,.75),(1.5,.85),(1.3,.6),(1.2,.35),(0,.3)],f,sub=1);soft((0,0,.42),(2.4,2.3,.3),mat('#e9e2f4',.95,bump=.5,bs=40,sheen=.5),.75);lathe([(0,0),(.45,0),(.55,.3),(.45,.3),(.4,.12),(0,.1)],mat('#d9dde3',.2,1),(2.0,-1.1,0));[ball((2.0+math.cos(i)*.25,-1.1+math.sin(i)*.25,.17),.09,mat('#8a5a32',.8),(1,1,.6)) for i in range(7)];return
    if n==1:return catg()
    c=mat('#cfc4b2',.95,bump=.6,bs=30,sheen=.4);r=mat('#c9a46a',.95,bump=.0);box((0,0,.12),(3.6,2.6,.24),c,.05);box((.95,.2,1.0),(1.5,1.9,1.6),c,.08);cyl((.95,-.74,1.0),(.95,-.76,1.0),.48,mat('#1a1410',1),0);ring((.95,-.76,1.0),.5,.05,c)
    for x,z0,z1 in((-1.0,.24,2.9),(1.1,1.8,2.9)):cyl((x,.3,z0),(x,.3,z1),.2,r,0);[ring((x,.3,z0+.05+j*.075),.205,.036,r,rot=(0,0,0),n=20,m=6) for j in range(int((z1-z0)/.075))]
    box((0,.2,3.0),(3.5,2.1,.2),c,.05)
    with at((.1,.2,3.1)):catg()
    tube([(-1.5,-.8,2.9),(-1.5,-.8,2.1)],.015,mat('#e8ebf0',.6));b=ball((-1.5,-.8,1.95),.17,mat('#ff5fa2',.9));fur(b,'#c22a6a','#ff8fbc',.08,900,.007)
def home(n,v=0):
    random.seed(n+2);W=lambda lit:mat('#ffd98a',.3,e=2.2) if lit else mat('#33485f',.08,coat=1);gr=lambda s:box((0,0,-.08),(s,s,.16),mat('#6f9a55',.95,bump=.8,bs=8),.06)
    if n==0:
        box((0,0,1.6),(3.6,3.4,3.2),mat('#d9b48a',.85,bump=.3,bs=12),.03);poly([(-2.1,0),(2.1,0),(0,1.7)],3.8,mat('#a3412e',.8,bump=.6,bs=10),(0,0,3.2),bev=.03);box((0,-1.72,.85),(.8,.08,1.7),wood('#5a3520','#734628','#8a5836',axis='Z'),.02);[(box((x,-1.71,1.9),(.8,.06,.8),mat('#f0ebe0',.5),.02),box((x,-1.75,1.9),(.62,.02,.62),W(x>0),0),box((x,-1.765,1.9),(.04,.02,.62),mat('#f0ebe0',.5),0)) for x in(-1.1,1.1)];box((1.0,.6,4.6),(.5,.5,1.2),mat('#8f4a36',.9),.02);box((0,-2.2,.02),(.9,1.0,.05),mat('#b9b3a6',.9),.01);gr(5.6);return
    def tower(x,y,w,d,h,c,fl,cols,p=.35,balc=0):
        with at((x,y,0)):
            box((0,0,h/2),(w,d,h),mat(c,.75,bump=.15,bs=12),.03);box((0,0,h+.06),(w+.12,d+.12,.14),mat('#c9ccd1',.6),.02);fh=(h-.7)/fl
            for i in range(fl):
                for j in range(cols):
                    X=(j-(cols-1)/2)*w/cols;z=.95+fh*(i+.35);box((X,-d/2-.005,z),(w/cols*.62,.03,fh*.62),W(random.random()<p),.0)
                    if balc:box((X,-d/2-.12,z-fh*.36),(w/cols*.74,.25,.04),mat('#e8eaed',.5),0);box((X,-d/2-.24,z-fh*.24),(w/cols*.74,.015,fh*.22),glass(),0)
                cs=max(2,int(cols*d/w+.5));[box((-w/2-.005,(j-(cs-1)/2)*d/cs,.95+fh*(i+.35)),(.03,d/cs*.6,fh*.62),W(random.random()<p),0) for j in range(cs)]
            box((0,-d/2-.01,.35),(w*.3,.05,.66),mat('#22303c',.08,coat=1),0)
    if n==1:tower(0,0,2.8,2.4,4.6,'#7fa79a',5,3);gr(4.6);return
    if n==2:tower(-1.25,.2,2.2,2.4,5.0,'#c98a63',6,3,balc=1);tower(1.25,.4,2.4,2.4,6.6,'#5d7fae',8,3,balc=1);gr(6.4);return
    if n==3:
        box((0,0,1.9),(6,3.6,3.8),mat('#99432f',.85,bump=.6,bs=16),.03);[box((0,-1.81,.4+i*.3),(6,.012,.02),mat('#c98a72',.9),0) for i in range(11)];K=mat('#17181b',.4,.6)
        for x in(-1.9,.05,2.0):
            poly([(-.98,0),(.98,0),(.98,.35),(-.75,1.25),(-.98,1.25)],3.6,mat('#3a3e46',.4,.8),(x,0,3.8),bev=.02)
        for x in(-1.9,2.0,.05):
            box((x,-1.82,2.1),(1.5,.04,1.9),W(1),0);[box((x-.75+i*.5,-1.85,2.1),(.04,.03,1.9),K,0) for i in range(4)];[box((x,-1.85,1.15+i*.475),(1.5,.03,.04),K,0) for i in range(5)]
        box((.05,-1.85,.5),(1.1,.05,1.0),K,.01);box((.05,-2.1,1.08),(1.8,.55,.05),mat('#d8232f',.5),.01);gr(7.2);return
    w=mat('#f1efe9',.55,bump=.05);box((0,.2,1.3),(5.2,3,2.6),w,.03);box((-3.2,.4,.95),(1.7,2.4,1.9),w,.03);box((3.2,.4,.95),(1.7,2.4,1.9),w,.03);poly([(-2.9,0),(2.9,0),(1.6,1.2),(-1.6,1.2)],3.4,mat('#47506a',.6,bump=.4,bs=12),(0,.2,2.6),bev=.03);[box((s*3.2,.4,1.97),(1.9,2.6,.14),mat('#47506a',.6),.03) for s in(-1,1)];poly([(-1.3,0),(1.3,0),(0,.75)],.7,w,(0,-1.5,2.65),bev=.02)
    [(cyl((x,-1.75,.1),(x,-1.75,2.6),.12,w,.01),box((x,-1.75,.06),(.32,.32,.12),w,.01),box((x,-1.75,2.6),(.32,.32,.1),w,.01)) for x in(-1.1,-.4,.4,1.1)];box((0,-1.32,.75),(.62,.05,1.4),wood('#5a3520','#734628','#8a5836',axis='Z'),.02)
    [box((x,-1.31,z),(.5,.04,.75),W(1),.0) for x in(-2.1,-1.55,1.55,2.1) for z in(.85,1.95)];[box((s*3.2+q*.4,-.81,.95),(.4,.04,.9),W(1),0) for s in(-1,1) for q in(-1,1)];box((0,-3.6,.0),(3.2,1.5,.1),mat('#e8e4da',.7),.03);box((0,-3.6,.04),(2.9,1.2,.06),mat('#3fc0e0',.05,coat=1,e=.25),.0);[ball((s*x,-2.3,.28),.3,mat('#3f7a3a',.95,bump=1,bs=14)) for s in(-1,1) for x in(1.9,2.5,3.1,3.7)];box((0,-1.2,-.08),(9.4,7.4,.16),mat('#6f9a55',.95,bump=.8,bs=8),.06)
def dec(n,v=0): # lata de pintura para la sección de colores
    c=['#ff5fa2','#2f9bff','#ffb02e'][n];lathe([(0,0),(1.0,0),(1.03,.05),(1.0,.1),(1.0,2.1),(1.05,2.16),(1.0,2.22),(.88,2.2),(.86,2.05),(0,2.05)],ST(.25));lathe([(1.008,.3),(1.008,1.85)],mat(c,.45,coat=.2));cyl((0,0,2.0),(0,0,2.09),.86,mat(c,.08,coat=1),0);text('COLOR',.42,(0,-1.02,1.1),mat('#ffffff',.4),d=.01)
    ring((0,-.05,1.95),1.04,.025,ST(.3),rot=(18,0,0),arc=(180,360));ball((.55,-.86,1.62),.17,mat(c,.1,coat=1),(1,.4,1.9))
F={'dec':(dec,-16,24),'cpu':(cpu,-24,12),'gpu':(gpu,-26,12),'ram':(ram,-30,20),'mobo':(mobo,-26,10),'ssd':(ssd,-26,14),'psu':(psu,-34,34),'cool':(cool,-30,22),'net':(net,-22,28),'chair':(chair,-32,12),'desk':(desk,-30,16),'led':(led,-24,40),'neon':(neon,-14,3),'wall':(wall,-20,6),'rug':(rug,-20,42),'plant':(plant,-18,10),'pet':(pet,-14,14),'home':(home,-32,20)}
