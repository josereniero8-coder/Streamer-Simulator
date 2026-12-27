# Escritorio: gabinete, monitor, teclado, mouse, audífonos, micrófono, cámara, luces, panel de atajos
from kit import *
BK=lambda r=.5:mat('#17191e',r,coat=.05,bump=.03,bs=90)
DK='#17191e';WH='#e9ebee'
def SC(img='#0a1430',e=1.2):  # pantalla encendida: degradado frío
    k=('scr',img,e)
    from kit import _m
    if k in _m:return _m[k]
    M,t,B=nodes('scr');co=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=ramp(t,[(0,'#5a2a7a'),(.5,'#23408f'),(1,'#0c1a48')]);L=t.links.new;L(co.outputs['Generated'],s.inputs[0]);L(s.outputs['Y'],r.inputs[0]);L(r.outputs[0],B.inputs['Emission Color']);B.inputs['Emission Strength'].default_value=e*.42;B.inputs['Base Color'].default_value=hx('#050608');B.inputs['Roughness'].default_value=.12;_m[k]=M;return M
# ---------- gabinetes (la cara lateral de vidrio mira al frente)
FANS=[]  # ventiladores de la escena: (x,z,radio,color)
def case(n,v=0,blades=True):
    if n==0:
        c=mat('#d8cfb6',.55,bump=.05,bs=40);d=mat('#c4b99c',.6);box((0,0,2.15),(1.95,4.2,4.2),c,.06)
        for i,z in enumerate((3.85,3.4,2.95)):box((0,-2.13,z),(1.55,.06,.36),d,.03);box((0,-2.17,z),(1.42,.03,.05),mat('#a59b80',.6),.01)
        box((0,-2.15,2.95),(1.45,.05,.3),mat('#cfc5aa',.5),.02);box((.45,-2.19,2.88),(.24,.04,.08),d,.02)
        box((0,-2.13,2.5),(1.05,.06,.27),mat('#bdb295',.6),.02);box((0,-2.165,2.52),(.9,.02,.035),mat('#2a2822',.7),0)
        cyl((-.5,-2.1,1.85),(-.5,-2.2,1.85),.17,mat('#e4dcc4',.4),.03);cyl((.2,-2.1,1.9),(.2,-2.16,1.9),.05,mat('#3fe06a',.3,e=6),.01);cyl((.45,-2.1,1.9),(.45,-2.16,1.9),.05,mat('#ffb02e',.3,e=4),.01)
        for i in range(9):box((0,-2.11,1.35-i*.12),(1.4,.04,.05),mat('#6f6750',.8),.01)
        for x in(-.8,.8):
            for y in(-1.8,1.8):cyl((x,y,0),(x,y,.08),.12,mat('#33302a',.8))
        with at((.72,-2.14,2.55),(90,0,8)):box((0,0,.01),(.5,.5,.008),mat('#ffe45c',.8),0);text('no apagar',.085,(0,.05,.02),mat('#333333',.8),rot=(0,0,0),d=.001)
        return
    W,H=[0,4.3,4.5,4.6][n],[0,4.5,4.6,4.5][n];fr=[0,mat('#1b1d22',.42,.55,var=.08),mat('#eceef1',.35,.1,coat=.2),mat('#1a1b20',.35,.7)][n];ins=mat('#1b1e24',.6,.2) if n!=2 else mat('#c9cdd4',.5,.2);D=2.1 if n<3 else 2.9
    box((0,D/2-.04,H/2+.12),(W,.06,H),ins,.01);box((0,0,H+.1),(W,D,.07),fr,.03);box((0,0,.16),(W,D,.09),fr,.03);box((W/2-.04,0,H/2+.12),(.07,D,H),fr,.03)
    if n==1:box((-W/2+.04,0,H/2+.12),(.05,D,H),mesh_mat('#22252b',9,.33),.01)
    elif n==2:box((-W/2+.04,0,H/2+.12),(.05,D,H),mesh_mat('#dfe2e6',7,.33,m=.1),.01)
    for x in(-W/2+.4,W/2-.4):
        for y in(-D/2+.25,D/2-.25):cyl((x,y,0),(x,y,.12),.13,mat('#0b0c0e',.8))
    # interior: placa, gráfica, memoria, disipador
    by=D/2-.1;pcb=mat('#23272f',.45,.1,bump=.1) if n<3 else mat('#d9dde4',.4,.2);box((.35,by-.06,2.75),(2.35,.06,2.75),pcb,.01)
    for i in range(3):box((-.45+i*.05,by-.16,3.6-i*.0),(.3,.2,.5),mat('#30343c',.3,.8),.03) if i==0 else None
    box((.6,by-.16,4.0),(1.1,.16,.3),mat('#33373f',.3,.8),.04)
    for i in range(4 if n>1 else 2):
        box((1.12+i*.13,by-.3,3.25),(.07,.4,1.15),mat('#1b1d22',.4,.6) if n<3 else mat('#e6e8ec',.35,.3),.01)
        if n>1:box((1.12+i*.13,by-.51,3.25),(.07,.05,1.12),mat(['#ff3d9a','#35d6ff','#8a5bff','#35d6ff'][i],.3,e=5),.01)
    gc=mat('#3a3e47',.35,.4) if n<3 else mat('#eceef2',.3,.2);box((-.0,by-.68,1.75),(2.9,1.15,.42),gc,.06);box((-.0,by-1.265,1.75),(2.5,.03,.1),mat('#76d14a' if n==1 else '#35d6ff',.3,e=3),.01);text('NEXIRA',.17,(-.7,by-1.27,1.84),mat('#ffffff',.4,e=1),d=.004)
    box((0,0,.62),(W-.15,D-.12,.85),fr if n!=3 else mat('#23252b',.4,.5),.03)
    if n==1:
        with at((.55,by-.5,3.3)):
            for i in range(14):box((0,0,-.5+i*.077),(1.1,.55,.018),mat('#c9cdd4',.28,1),0)
            for x in(-.35,-.1,.15,.4):cyl((x,0,-.55),(x,0,.62),.035,mat('#c77b4a',.25,1),0)
            fan((0,-.42,0),.56,mat('#191b20',.5),mat('#3a3e47',.45),mat('#23262c',.4),d=.25,noblade=not blades);FANS.append((.55,by-.5-.42-.13,3.3,.56))
        fan((-1.6,.6,3.4),.56,BK(),mat('#2b2e35',.4),mat('#23262c',.4),rot=(90,0,0),d=.25,noblade=not blades);FANS.append((-1.6,.6-.13,3.4,.56))
        tube([(1.4,.7,1.1),(1.6,.3,1.5),(1.3,.4,2.2),(1.5,.8,2.6)],.05,mat('#111214',.7),smooth=True)
        box((-1.2,-D/2-.01,.62),(.5,.02,.2),mat('#2c2f36',.4),.01)
    if n>=2:
        with at((.55,by-.5,3.3)):cyl((0,.3,0),(0,-.1,0),.52,mat('#1a1c21',.3,.5) if n==3 else mat('#f0f1f3',.25,.1),.04);cyl((0,-.1,0),(0,-.12,0),.44,mat('#060810',.1),0);ring((0,-.12,0),.44,.03,mat('#35d6ff',.3,e=9));text('38°',.34,(0,-.13,.02),mat('#eaf8ff',.3,e=3),d=.002)
        for dx in(-.14,.14):tube([(.55+dx,by-.55,3.75),(.5+dx,by-.7,4.2),(-.3+dx,by-.6,4.3),(-.95,by-.5,4.2+dx*.5)],.065,mat('#0f1013',.6) if n==3 else mat('#e4e6ea',.5),smooth=True)
        cols=['#ff3d9a','#35d6ff','#8a5bff'];fp=[(-1.62,1.05+i*1.13+.3,.5) for i in range(3)] if n==2 else [(1.72,.75+i*1.13+.2,.5) for i in range(3)]+[(-1.25+i*1.05,.72,.4) for i in range(3)]
        for i,(x,z,r) in enumerate(fp):
            y=-D/2+.45 if n==3 or 1 else 0;col=cols[i%3];fan((x,y,z),r,fr if n==2 else BK(),mat('#f4f6fa',.35,e=.12,tr=.3) if n==2 else mat('#5b6070',.35,tr=.3),mat('#e6e8ec' if n==2 else '#24262c',.35),led=mat(col,.3,e=9),d=.22,noblade=not blades);FANS.append((x,y-.13,z,r))
        pass;l=bpy.data.lights.new('p','POINT');l.energy=26;l.color=(.45,.6,1);l.shadow_soft_size=.6;o=bpy.data.objects.new('p',l);bpy.context.scene.collection.objects.link(o);o.parent=PAR[0];o.location=(-.3,-.35,2.7)
        l=bpy.data.lights.new('p','POINT');l.energy=16;l.color=(1,.35,.8);l.shadow_soft_size=.6;o=bpy.data.objects.new('p',l);bpy.context.scene.collection.objects.link(o);o.parent=PAR[0];o.location=(-1.2,-.2,1.4)
    for q,e in(((.2,-D/2+.25,H-.25),[0,260,70,110][n]),((-.6,-D/2+.2,1.25),[0,110,22,36][n])):l=bpy.data.lights.new('p','POINT');l.energy=e;l.color=(.93,.96,1);l.shadow_soft_size=.3;o=bpy.data.objects.new('p',l);bpy.context.scene.collection.objects.link(o);o.parent=PAR[0];o.location=q
    if n<3:
        box((0,-D/2,H/2+.12),(W-.12,.035,H-.1),glass('#e6e9ee'),.01)
        for x in(-W/2+.18,W/2-.18):
            for z in(.42,H-.18):cyl((x,-D/2-.05,z),(x,-D/2,z),.06,mat('#2a2d33',.3,.9),.01)
    else:
        box((0,-D/2,H/2+.12),(W-.02,.035,H-.1),glass('#eef2f8'),.01);box((-W/2+.02,0,H/2+.12),(.035,D-.02,H-.1),glass('#eef2f8'),.01);box((0,-D/2-.01,.17),(W,.05,.05),mat('#35d6ff',.3,e=7),.01)
    if n==2:box((-W/2+.02,-D/2+.02,H/2+.12),(.06,.06,H),fr,.02)
# ---------- monitores
def monitor(n,v=0):
    if n==0:
        c=mat('#d9d0b7',.5,bump=.05,bs=40);soft((0,.9,2.45),(4.0,3.0,3.1),c,.18,f=lambda x,y,z:(x*(1-.34*max(0,(y+.6)/2)),y,z*(1-.3*max(0,(y+.6)/2))));poly(rr(4.5,3.85,.3),.7,c,(0,-.75,2.45),bev=.1,holes=[rr(3.65,2.85,.3,z=.18)])
        soft((0,-.72,2.63),(3.72,.55,2.92),mat('#0a100d',.07,coat=1),.1);poly(rr(3.5,2.7,.28),.02,mat('#0c1712',.06,e=0,coat=1),(0,-1.02,2.63),bev=0)
        box((-1.55,-1.12,.78),(.55,.04,.12),mat('#c1b699',.5),.02);text('Asterion',.14,(-1.55,-1.15,.78),mat('#555044',.6),d=.002);cyl((1.75,-1.1,.8),(1.75,-1.16,.8),.045,mat('#3fe06a',.3,e=8),.01)
        for i in range(3):cyl((.8+i*.25,-1.1,.8),(.8+i*.25,-1.15,.8),.06,mat('#b5aa8c',.5),.01)
        cyl((0,.3,.12),(0,.3,.6),.7,c,.04,r2=.5);soft((0,.25,.12),(2.7,2.3,.25),c,.5);return
    P=[0,(5.3,3.1,.1,0),(6.0,3.45,.07,0),(8.0,3.45,.09,18),(8.0,3.45,.09,18)][n];w,h,b,cur=P;z0=[0,1.05,1.15,1.1,1.1][n]+h/2;body=mat('#1a1c21',.4,coat=.1,bump=.02)
    def panel(w,h,b,z,cur,x=0,y=0,rz=0):
        with at((x,y,z),(0,0,rz)):
            N=28 if cur else 1;Rr=cur
            def strip(ww,hh,off,ma,th=0,zc=0):
                bm=bmesh.new();V=[]
                for i in range(N+1):
                    a=(i/N-.5)*ww;yy=-(Rr-math.sqrt(Rr*Rr-a*a)) if cur else 0;V.append([bm.verts.new((a,yy+off,zc+s*hh/2)) for s in(-1,1)])
                for p,q in zip(V,V[1:]):bm.faces.new((p[0],q[0],q[1],p[1]))
                o=bm_obj(bm,ma)
                if th:s=o.modifiers.new('s','SOLIDIFY');s.thickness=th;s.offset=-1;o.modifiers.move(len(o.modifiers)-1,0);bv=o.modifiers.new('bv','BEVEL');bv.width=.035;bv.segments=3
                return o
            strip(w,h,0,body,.28);strip(w-b*2,h-b*2-.06,-.008,SC(),0,.03)
            box((0,-(0)-.012,-h/2+.055),(.55,.02,.07),mat('#3a3e46',.3,.8),.01) if not cur else text('ORBIT',.08,(0,-.02,-h/2+.045),mat('#aab0ba',.4),d=.002)
    panel(w,h,b,z0,cur)
    st=mat('#24272d',.3,.85) if n>1 else mat('#1c1e23',.45)
    if n==1:cyl((0,.45,.1),(0,.45,2.2),.2,st,.02);box((0,.35,.06),(2.5,1.6,.1),st,.05);box((0,.35,2.4),(.9,.3,.8),st,.05)
    elif n==2:
        box((0,.5,1.5),(.5,.2,2.9),st,.05)
        for s in(-1,1):box((s*.75,-.1,.07),(1.9,.28,.1),st,.04,rot=(0,0,s*28))
        ring((0,.38,1.0),.13,.03,mat('#ff7a1a',.4))
    else:
        cyl((0,.45,.1),(0,.45,2.4),.24,mat('#c9cdd4',.25,1),.02);poly([(-1.5,0),(-1.2,-.12),(1.2,-.12),(1.5,0),(.4,1.5),(-.4,1.5)],.1,mat('#c9cdd4',.28,1),(0,-.25,.06),rot=(0,0,0),bev=.04);box((0,.35,2.6),(1,.4,1),st,.06)
    if n==4:
        panel(2.05,3.6,.07,3.25,0,5.35,-.55,-16)
        with at((5.35,-.55,0),(0,0,-16)):cyl((0,.35,.1),(0,.35,2.6),.13,st,.02);cyl((0,.25,.02),(0,.25,.1),.75,st,.03);box((0,.2,3.2),(.5,.25,.5),st,.04)
# ---------- teclados
L60=[[1]*13+[2],[1.5]+[1]*12+[1.5],[1.75]+[1]*11+[2.25],[2.25]+[1]*10+[2.75],[1.25]*3+[6.25]+[1.25]*4]
TX=['`1234567890-=⌫','⇥QWERTYUIOP[]\\','⇪ASDFGHJKL;\'⏎','⇧ZXCVBNM,./⇧','']
def kbd(n,v=0):
    sty={(0,0):('full','#d8cfb6',['#ece5d0','#cfc5a8'],0,'#5a5444'),(1,0):('60','#1b1d22',['#23262c','#23262c'],['#ff3b3b'],'#ff6a6a'),(2,0):('full','#22252b',['#1b1d22','#1b1d22'],['#ff3d9a','#ff8a2a','#ffd42a','#3fe06a','#35d6ff','#8a5bff'],'#ffffff'),(3,0):('75','#c3c8d0',['#f1eee6','#5a6270'],0,'#3a3f49'),
         (1,1):('full','#1a1c20',['#24272d','#24272d'],['#35d6ff'],'#dff6ff'),(2,1):('full','#15171a',['#1c1f1c','#1c1f1c'],['#45ff5a'],'#8dff9a'),(3,1):('60','#191a1d',['#1f2024','#1f2024'],['#ffffff'],'#ffffff')}[(n,v)]
    lay,cb,cc,rgb,ink=sty;u=.19;cols=[15,22.5][lay=='full'] if lay!='75' else 16.25;rows=5 if lay=='60' else 6;W=cols*u+.16;D=rows*u+(.16 if lay=='60' else .24);low=n==0 or(n,v)==(1,1)
    with at((0,0,.0),(4.5,0,0)):
        box((0,0,.16),(W+(.1 if n==0 else 0),D+(.35 if n==0 else 0),.2),mat(cb,.5 if n==0 else .32,.9 if (n,v)==(3,0) else .3 if n else 0,bump=.04 if n==0 else 0,bs=40),.06);hgt=.1 if low else .15;zt=.27
        if rgb:box((0,0,.262),(W-.14,D-.12,.01),mat('#0c0d10',.5),0)
        def key(x,y,w,c,s='',i=0,ex=None):
            m=mat(ex or c,.48 if n else .55,bump=.02);box((x,y,zt+hgt/2),(w*u-.022,u-.022,hgt),m,.022,taper=((w*u-.075)/(w*u-.022),.7))
            if rgb:
                k=rgb[int((x/W+.5)*len(rgb)*.999)%len(rgb)];box((x,y,.272),(w*u-.004,u-.004,.012),mat(k,.4,e=4.500),0)
            if s:text(s,.075 if len(s)==1 else .05,(x-.0,y+.012,zt+hgt+.002),mat(ink,.5,e=2.2 if rgb else 0),rot=(0,0,0),d=.001)
        x0=-W/2+.08;y0=D/2-.08-u/2-(.0)
        if rows==6:
            x=x0
            for i in range(16 if lay=='75' else 13):
                gap=(.5*u if lay=='full' and i in(1,5,9) else 0);x+=gap+(u if i==1 and lay=='full' else 0)
                if lay=='75' and i==15:break
                key(x+u/2,y0,1,cc[1],'esc' if i==0 else 'F%d'%i if i<13 else '',ex='#e8662e' if (n,v)==(3,0) and i==0 else None);x+=u
            if (n,v)==(3,0):cyl((W/2-.2,y0,.26),(W/2-.2,y0,.48),.115,mat('#d7dbe2',.22,1),.02)
            if n==0:
                for i in range(3):cyl((W/2-.5+i*.16,y0,.26),(W/2-.5+i*.16,y0,.27),.02,mat('#3fe06a',.3,e=5),0)
            y0-=u+.08
        for r,row in enumerate(L60):
            x=x0
            for i,w in enumerate(row):
                s=TX[r][i] if i<len(TX[r]) else '';s=s if s and s.isascii() else '';mod=i==0 and r or i==len(row)-1 or r==4 and w<6;acc=None
                if (n,v)==(3,0) and r==2 and i==12:acc='#e8662e'
                key(x+w*u/2,y0-r*u,w,cc[1 if mod else 0],s,ex=acc);x+=w*u
            if lay=='75':key(x+u*.65,y0-r*u,1,cc[1])
            if lay=='full':
                x+=u*.25
                if r in(0,1):[key(x+(i+.5)*u,y0-r*u,1,cc[1]) for i in range(3)]
                if r==3:key(x+1.5*u,y0-r*u,1,cc[1])
                if r==4:[key(x+(i+.5)*u,y0-r*u,1,cc[1]) for i in range(3)]
                x+=u*3.25
                [key(x+(i+.5)*u,y0-r*u,1,cc[0 if i<3 else 1],('789','456','123','0.')[r-1][i] if 0<r<4 and i<3 else '') for i in range(4)]
        if n!=1 or v:
            if (n,v)!=(3,1):tube([(0,D/2,.2),(0,D/2+.4,.25),(.4,D/2+1.0,.05),(.3,D/2+1.8,.04)],.03,mat('#c9c0a6' if n==0 else '#111214',.6),smooth=True)
        if (n,v)==(2,0) or (n,v)==(2,1):
            box((0,-D/2-.42,.09),(W,.72,.1),mat('#141518',.75,bump=.25,bs=220),.05)
# ---------- mouse
def mouse(n,v=0):
    S={(0,0):('#ddd4bc','#cfc5a8',0),(1,0):('#e8eaed','#d9dce1','#35d6ff'),(2,0):('#1b1e1b','#141614','#45ff5a'),(3,0):('#f1f2f4','#f1f2f4',0),(1,1):('#1a1c21','#111317','#ff3b3b'),(2,1):('#1a1c21','#2a2d33','#35d6ff'),(3,1):('#1a1c1f','#1a1c1f',0)}[(n,v)];c,c2,led=S;w,l,h=[.62,1.18,.4] if n!=2 else [.74,1.27,.44]
    m=mat(c,.38 if n else .5,coat=.1,bump=.015,bs=200)
    def f(x,y,z):
        t=y/l+.5;hh=h*(.52+.55*math.sin(min(1,(1-t)*1.05+.12)*pi*.72));wd=1-.16*math.sin(t*pi)+(.06 if t<.3 else 0)
        z=(z/h+.5);return(x*wd*(1-.18*z)+(.05*z if n==2 else 0),y,z*hh)
    O=soft((0,0,.02),(w,l,h),m,.52,f=f);bpy.context.view_layer.update();O=O.evaluated_get(bpy.context.evaluated_depsgraph_get());box((0,0,.03),(w*.6,l*.7,.05),mat('#0c0d0f',.6),.02)
    def top(y,x=0):
        k,q,_,_=O.ray_cast(Vector((x,y,5)),Vector((0,0,-1)));return (q.z if k else 0)+.022
    def side(y,z):
        k,q,_,_=O.ray_cast(Vector((-5,y,z-.02)),Vector((1,0,0)));return q.x if k else -w*.45
    g=mat('#08090b',.7);tube([(0,y/20*l*.5,top(y/20*l*.5)+.002) for y in range(2,19)],.007,g)
    if n!=0:tube([(x/10*w*.42,l*.03,top(l*.03,x/10*w*.42)+.001) for x in range(-8,9)],.0045,g)
    else:tube([(x/10*w*.42,l*.1,top(l*.1,x/10*w*.42)+.001) for x in range(-8,9)],.007,g)
    wy=l*.27;Tp=top(wy)-.07;cyl((-.045,wy,Tp),(.045,wy,Tp),.1,mat('#1a1c20',.8),.02);[box((0,wy+math.sin(a*.4)*.1,Tp+math.cos(a*.4)*.1),(.09,.012,.012),mat('#3a3d44',.7),.003) for a in range(-3,4)]
    if led:cyl((-.05,wy,Tp),(-.055,wy,Tp),.085,mat(led,.3,e=6),0);cyl((.05,wy,Tp),(.055,wy,Tp),.085,mat(led,.3,e=6),0);text('L' if n!=2 or v else 'R',.2,(0,-l*.22,top(-l*.22)+.002),mat(led,.3,e=2.5),rot=(-20,0,0),d=.003)
    elif n==3:text('AERO' if not v else 'SWIFT',.07,(0,-l*.25,top(-l*.25)+.003),mat('#8a909a' if not v else '#4a5058',.4),rot=(-22,0,0),d=.002)
    for i in range(6 if (n,v)==(2,1) else 2):(lambda Y,Z:box((side(Y,Z)+.005,Y,Z),(.05,.17 if n<2 or not v else .13,.06),mat(c2,.35),.015))((.03+(i%2)*.19-.0) if n<2 or not v else (i%3)*.14-.08,h*.55 if n<2 or not v else h*.45+(i//3)*.09)
    if n in(1,2):tube([(w*.43*math.sin(a/20*pi*1.0+pi*1.5),-l*.5*math.cos(a/20*pi-pi/2)*.96,.09) for a in range(0,21)],.012,mat(led,.3,e=6))
    if n<3:tube([(0,l*.47,.12),(0,l*.7,.1),(.25,l*1.05,.03),(.1,l*1.5,.03)],.022,mat('#cfc6ad' if n==0 else '#121316',.6),smooth=True)
# ---------- audífonos (apoyados de pie, mirando al frente)
def phones(n,v=0):
    if n==0:
        w=mat('#eceef1',.3,coat=.3);
        for s in(-1,1):
            with at((s*.33,0,.72+.05*s),(0,s*18,s*25)):lathe([(0,.0),(.1,.0),(.17,.05),(.18,.11),(.12,.17),(.05,.2),(0,.2)],w,rot=(90,0,0));cyl((0,-.0,0),(0,-.012,0),.115,mesh_mat('#3a3d44',60,.3),0);soft((0,.1,-.2),(.09,.1,.38),w,.6)
        tube([(-.33,.08,.42),(-.28,.05,.2),(-.05,0,.05),(.1,-.1,.03),(.02,-.35,.03),(-.4,-.45,.03),(-.6,-.2,.03),(-.2,.0,.03),(.5,-.1,.03),(.7,-.4,.03)],.022,w,smooth=True);tube([(.33,.08,.5),(.3,.05,.25),(.05,0,.06)],.022,w,smooth=True);return
    A={(1,0):('#1a1b1f','#d3202c','#1a1b1f'),(2,0):('#f49cc4','#f7b8d5','#d9d9e2'),(3,0):('#2a2d33','#8a8f99','#b9bdc6'),(1,1):('#2b3c8f','#3f63e8','#1c2350'),(2,1):('#1b1d22','#24272d','#24272d'),(3,1):('#17181b','#1f2024','#17181b')}[(n,v)];band,acc,pad=A;Rb=.86;z=1.18;bm=mat(band,.42,coat=.1)
    pts=[(math.cos(R(a))*Rb,0,z+math.sin(R(a))*Rb*1.08) for a in range(-4,185,6)];o=tube(pts,.05,mat('#c5cad2',.25,1) if n==3 and not v or n==1 and not v else bm)
    poly([(math.cos(R(a))*(Rb+.05),math.sin(R(a))*(Rb+.05)*1.08) for a in range(22,159,4)]+[(math.cos(R(a))*(Rb-.09),math.sin(R(a))*(Rb-.09)*1.08) for a in range(158,21,-4)],.34,mat(band,.75,bump=.15,bs=120),(0,0,z),bev=.06)
    for s in(-1,1):
        x=s*(Rb-.02);box((x+s*.02,0,z-.05),(.06,.2,.5),bm,.02)
        with at((x-s*.06,0,z-.5),(0,s*7,0)):
            with at((0,0,0),(0,90*s,0)):
                lathe([(0,.21),(.3,.205),(.4,.17),(.45,.09),(.46,-.02),(.42,-.05),(0,-.05)],mat('#1b1d22' if n!=2 or v else band,.38,coat=.15),sub=0);lathe([(.2,-.05),(.41,-.05),(.47,-.13),(.44,-.23),(.33,-.26),(.22,-.22),(.2,-.12)],mat(pad if n!=3 else '#8f939c',.85,bump=.2,bs=90,sheen=.4),sub=1)
                if n==3 and not v:cyl((0,0,.2),(0,0,.222),.36,mesh_mat('#3a3d45',16,.3),.0);ring((0,0,.21),.37,.022,mat('#c5cad2',.25,1),rot=(0,0,0))
                else:ring((0,0,.2),.27,.022,mat(acc,.3,.4 if n==1 else 0,e=0 if n==1 and not v or n==3 else 5),rot=(0,0,0));cyl((0,0,.2),(0,0,.214),.2,mat('#2a2c33',.3,.6),.005)
    if n==1 and not v:
        for s in(-1,1):ring((s*(Rb-.02),0,z-.45),.24,.024,mat('#c61f2b',.3,.8),rot=(0,90,0),arc=(20,160))
    if n==2 and not v:
        for s in(-1,1):
            with at((s*.5,0,z+.82),(0,s*28,0)):poly([(-.24,0),(.24,0),(.06,.42),(-.06,.42)],.14,mat('#f49cc4',.4),bev=.05);poly([(-.14,.06),(.14,.06),(.02,.3),(-.02,.3)],.16,mat('#ff5fb0',.3,e=4),bev=.03)
    if n<3:tube([(-Rb-.05,-.1,z-.72),(-Rb+.0,-.45,z-.92),(-.35,-.68,z-.86)],.028,mat('#1b1d22',.5),smooth=True);soft((-.3,-.7,z-.86),(.2,.12,.12),mat('#101114',.9),.7)
# ---------- micrófonos
def stand_arm(x=1.55,base=True):
    s=mat('#191b1f',.35,.7);J=mat('#2b2e34',.3,.8);y=.55
    if base:box((x,y,.12),(.45,.5,.24),s,.05);cyl((x,y,.2),(x,y,.55),.1,s,.02)
    a,b,c=(x,y,.55),(x+.25,y,2.55),(.12,.1,3.15)
    for d in(-.07,.07):tube([(a[0]+d,y,a[2]),(b[0]+d,y,b[2])],.035,s);tube([(b[0],y,b[2]+d),(c[0],c[1],c[2]+d)],.035,s)
    for p in(a,b,c):cyl((p[0],p[1]-.13,p[2]),(p[0],p[1]+.13,p[2]),.12,J,.03)
    tube([(b[0],y-.1,b[2]),(1.2,.35,2.75),(.5,.2,2.95)],.025,mat('#0c0d0f',.7),smooth=True)
def mic(n,v=0):
    k=(n,v);dark=mat('#1b1d21',.4,.5)
    if k==(0,0):
        f=mat('#101114',.95,bump=.8,bs=70);cyl((0,0,0),(0,0,.1),.55,mat('#1c1e22',.4),.04);tube([(0,0,.1),(.02,0,.9),(-.08,-.05,1.7),(-.3,-.2,2.2)],.045,mat('#24262b',.4,.5),smooth=True);soft((-.36,-.24,2.35),(.38,.38,.5),f,.85,rot=(20,-25,0));tube([(.5,.1,.06),(1,.3,.03),(1.3,-.2,.03),(1.8,.2,.03)],.022,mat('#111214',.6),smooth=True);return
    if k==(1,0): # clásico de escritorio plateado
        s=mat('#b9bec7',.3,.95,var=.05);cyl((0,0,.0),(0,0,.12),.62,s,.05)
        for q in(-1,1):tube([(q*.45,0,.1),(q*.68,0,.4),(q*.66,0,1.45)],.055,s,smooth=True);cyl((q*.52,0,1.45),(q*.82,0,1.45),.13,mat('#24262b',.4,.4),.03)
        lathe([(0,.45),(.42,.45),(.47,.5),(.47,1.75),(.44,1.8)],s);lathe([(.44,1.8),(.45,2.1),(.42,2.4),(.33,2.62),(.18,2.76),(0,2.8)],mat('#8f959f',.35,1));lathe([(.455,1.8),(.465,2.1),(.435,2.4),(.345,2.63),(.19,2.775),(0,2.815)],mesh_mat('#d5d9e0',22,.3,.3,1));ring((0,0,1.8),.465,.028,s,rot=(0,0,0));cyl((0,-.46,.85),(0,-.52,.85),.1,mat('#d8dce3',.25,1),.02);cyl((0,-.46,1.2),(0,-.49,1.2),.05,mat('#35ff6a',.3,e=5),.01);text('BOREAL',.13,(0,-.478,1.52),mat('#33363c',.5),d=.003);return
    if k==(2,0): # luz roja en araña
        lathe([(0,0),(.6,0),(.62,.05),(.5,.1),(.08,.13),(.07,.55),(0,.55)],dark);r=mat('#ff2a2a',.4,e=2.6);lathe([(0,.62),(.36,.62),(.4,.68),(.4,1.1)],dark);lathe([(.385,1.1),(.385,2.5),(.33,2.62),(0,2.66)],r);lathe([(.4,1.1),(.405,2.5),(.345,2.64),(0,2.69)],mesh_mat('#101114',15,.27,.5,.3));cyl((0,0,2.68),(0,0,2.72),.24,dark,.02)
        ring((0,0,1.15),.56,.05,mat('#26282e',.5),rot=(0,0,0));ring((0,0,.72),.56,.05,mat('#26282e',.5),rot=(0,0,0))
        for i in range(8):a=i*pi/4;tube([(math.cos(a)*.56,math.sin(a)*.56,1.15 if i%2 else .72),(math.cos(a+.4)*.4,math.sin(a+.4)*.4,.93)],.02,r)
        for i in range(4):a=i*pi/2+.4;cyl((math.cos(a)*.56,math.sin(a)*.56,.7),(math.cos(a)*.56,math.sin(a)*.56,1.17),.05,dark,.01)
        text('HYPERION',.09,(0,-.412,.85),mat('#ffffff',.4),d=.003);l=bpy.data.lights.new('p','POINT');l.energy=6;l.color=(1,.1,.1);o=bpy.data.objects.new('p',l);bpy.context.scene.collection.objects.link(o);o.parent=PAR[0];o.location=(0,-.7,1.8);return
    if k in((3,0),(3,1),(2,1)):
        stand_arm();J=mat('#24262b',.35,.7)
        if k==(3,0): # dinámico de radio con espuma
            with at((0,-.15,2.35),(0,24,0)):
                soft((0,0,-.42),(.62,.62,1.15),mat('#1b1c1f',.97,bump=1,bs=45,sheen=.3),.78);cyl((0,0,.1),(0,0,.95),.3,mat('#2b2d32',.5,.3),.05);cyl((0,0,.95),(0,0,1.02),.22,mat('#191a1d',.5),.02);[ring((0,0,z),.305,.014,mat('#111214',.6),rot=(0,0,0)) for z in(.2,.86)];box((0,-.3,.52),(.32,.03,.5),mat('#1c1d20',.5),.01);text('SV7',.17,(0,-.32,.52),mat('#dfe2e7',.4),d=.003)
                for s in(-1,1):tube([(s*.33,0,.45),(s*.45,0,.55),(s*.45,0,1.15),(0,0,1.25)],.045,J,smooth=True)
        elif k==(3,1):
            with at((0,-.15,2.3),(0,20,0)):
                lathe([(0,-.8),(.34,-.76),(.42,-.6),(.42,-.05),(.36,.05),(.28,.15),(.27,.95),(.2,1.05),(0,1.06)],mat('#c6a878',.35,.85));lathe([(0,-.815),(.35,-.77),(.432,-.6),(.432,-.08)],mesh_mat('#3a362f',16,.3,.4,.8));ring((0,0,-.05),.43,.03,mat('#b3935e',.3,1),rot=(0,0,0));text('RV2',.15,(0,-.283,.55),mat('#2a2620',.5),d=.003)
                for i in range(8):a=i*pi/4;tube([(math.cos(a)*.62,math.sin(a)*.62,.2),(math.cos(a)*.3,math.sin(a)*.3,.35)],.014,mat('#111214',.7))
                ring((0,0,.2),.62,.035,J,rot=(0,0,0))
        else:
            with at((0,-.15,2.3)):
                lathe([(0,-.95),(.27,-.95),(.3,-.9),(.3,-.2),(.33,-.1)],mat('#24262b',.35,.6));soft((0,0,.3),(.72,.42,.85),mat('#8e949d',.35,1),.5);soft((0,0,.3),(.75,.45,.88),mesh_mat('#c9cdd4',20,.3,.3,1),.5);cyl((0,-.15,-.55),(0,-.31,-.55),.05,mat('#d9b25a',.3,1),.02);text('RD1',.13,(0,-.305,-.35),mat('#dfe2e7',.4),d=.003);ring((0,0,-.6),.5,.035,J,rot=(0,0,0));ring((0,0,-.25),.5,.035,J,rot=(0,0,0))
                for i in range(6):a=i*pi/3;tube([(math.cos(a)*.5,math.sin(a)*.5,-.25 if i%2 else -.6),(math.cos(a+.5)*.3,math.sin(a+.5)*.3,-.42)],.014,mat('#c62020',.6))
                ring((0,-.75,.25),.5,.02,J);cyl((0,-.75,.25),(0,-.745,.25),.49,mat('#101114',.8,alpha=.55),0);tube([(.3,-.6,-.15),(.35,-.3,-.6),(.45,0,-.6)],.02,J,smooth=True)
        return
    if k==(1,1): # pequeño
        for a in(90,210,330):tube([(0,0,.55),(math.cos(R(a))*.55,math.sin(R(a))*.5,.02)],.045,dark)
        cyl((0,0,.5),(0,0,.95),.07,dark,.02);lathe([(0,.95),(.3,.95),(.34,1.0),(.34,1.45)],mat('#1d1f24',.35,.4));lathe([(.33,1.45),(.335,1.85),(.27,2.05),(0,2.14)],mat('#666b75',.4,1));lathe([(.34,1.45),(.345,1.85),(.28,2.065),(0,2.155)],mesh_mat('#2f3239',20,.3,.4,.8));ring((0,0,1.45),.342,.02,mat('#d9b25a',.3,1),rot=(0,0,0));cyl((0,-.34,1.2),(0,-.37,1.2),.07,mat('#c9cdd4',.3,1),.01);text('FIORA',.1,(0,-.345,1.06),mat('#dfe2e7',.4),d=.003)
# ---------- cámaras (base en z=0; en la escena van sobre el monitor)
def lens(p,r,d=.12,gl='#1a2a6a'):
    x,y,z=p;cyl((x,y,z),(x,y-d,z),r,mat('#101114',.35,.4),.03);cyl((x,y-d,z),(x,y-d-.005,z),r*.78,mat('#050608',.2),0);ball((x,y-d+.02,z),r*.62,mat(gl,.03,.2,coat=1),(1,.45,1));ring((x,y-d,z),r*.8,r*.04,mat('#3a3e46',.3,.8))
def camera(n,v=0):
    k=(n,v);d=mat('#1a1c20',.4,coat=.1)
    if k==(0,0):
        w=mat('#e3e5e8',.35,coat=.2);ball((0,0,.72),.46,w);lens((0,-.36,.72),.24,.14);box((0,.05,.14),(.75,.5,.1),mat('#c9ccd1',.4),.04);cyl((0,0,.15),(0,0,.35),.09,mat('#9a9ea6',.4),.02);cyl((0,-.2,1.13),(0,-.21,1.14),.03,mat('#3fe06a',.3,e=7),0);tube([(.4,.2,.6),(.75,.25,.3),(.8,.3,-.6)],.025,mat('#c9ccd1',.5),smooth=True);return
    if k==(1,0):
        soft((0,0,.55),(1.9,.42,.48),d,.45);cyl((0,-.18,.55),(0,-.235,.55),.24,mat('#0a0b0d',.15,coat=1),.02);lens((0,-.2,.55),.17,.07);[cyl((s*.62,-.2,.55),(s*.62,-.215,.55),.14,mesh_mat('#33363d',28,.3),0) for s in(-1,1)];cyl((.34,-.205,.55),(.34,-.22,.55),.02,mat('#5ab8ff',.3,e=8),0);box((0,.15,.22),(.7,.5,.12),d,.04);box((0,.38,-.02),(.6,.08,.5),d,.03);text('1080p',.07,(-.36,-.216,.44),mat('#aab0ba',.4),d=.002);return
    if k==(2,0):
        soft((0,0,.62),(1.15,.62,.85),mat('#1c1e23',.35,.4),.32);cyl((0,-.29,.62),(0,-.36,.62),.33,mat('#0b0c0e',.2,coat=1),.02);lens((0,-.33,.62),.26,.1,'#15206a');box((0,.1,.12),(.5,.4,.2),d,.04);text('4K',.12,(.42,-.31,.92),mat('#e8ebf0',.4),d=.002);cyl((-.42,-.3,.92),(-.42,-.315,.92),.025,mat('#ff3b3b',.3,e=7),0);return
    if k==(1,1):
        ring((0,-.05,.75),.52,.1,mat('#fff6e8',.4,e=5));cyl((0,.15,.75),(0,-.05,.75),.64,d,.05);cyl((0,-.05,.75),(0,-.1,.75),.4,mat('#101114',.4),.02);lens((0,-.08,.75),.2,.1);box((0,.2,.1),(.7,.5,.12),d,.04);cyl((0,.2,.1),(0,.2,.4),.08,d,.02);return
    if k==(2,1):
        s=mat('#24272d',.35,.5);box((0,0,.14),(.95,.6,.24),s,.07);cyl((0,0,.24),(0,0,.36),.24,s,.03);[box((q*.46,0,.7),(.13,.34,.78),s,.06) for q in(-1,1)];soft((0,0,.92),(.72,.56,.66),mat('#c9cdd4',.3,.8),.6,rot=(-8,0,0));lens((0,-.24,.92),.22,.1);cyl((0,-.31,.14),(0,-.315,.14),.035,mat('#35d6ff',.3,e=8),0);return
    if k==(3,0) or k==(3,1):
        can=k==(3,1);b=mat('#15161a',.55,.2,bump=.25,bs=160);g=mat('#1c1d21',.85,bump=.5,bs=110);W,H=(1.55,1.05) if can else (1.35,.86)
        box((0,.05,H/2+.15),(W,.6,H),b,.1 if can else .05);box((-W/2+.14,-.12,H/2+.13),(.34,.75,H-.04),g,.14)
        if can:soft((0,.05,H+.24),(.62,.62,.42),b,.5);cyl((-.55,0,H+.15),(-.55,0,H+.24),.15,mat('#24262b',.4,.6),.02)
        else:box((.05,.05,H+.2),(.45,.5,.18),b,.05)
        cyl((.55,.05,H+.14),(.55,.05,H+.25),.14,mat('#2a2c32',.4,.7),.03);cyl((-.5 if not can else -.66,-.3,H+.1),(-.5 if not can else -.66,-.34,H+.17),.07,mat('#c62020' if can else '#c9cdd4',.3,.6),.02)
        x=.12;z=H/2+.14;ring((x,-.27,z),.4,.035,mat('#e8701a' if not can else '#c62020',.35,.7));cyl((x,-.25,z),(x,-.72,z),.4,mat('#1a1b1f',.4,.4),.02);[ring((x,-.36-i*.035,z),.402,.012,mat('#0c0d0f',.8)) for i in range(7)];cyl((x,-.72,z),(x,-1.02,z),.43,mat('#17181b',.38,.4),.04);cyl((x,-1.02,z),(x,-1.03,z),.37,mat('#040507',.3),0);ball((x,-.93,z),.31,mat('#241a5a',.03,.3,coat=1),(1,.35,1));ring((x,-1.03,z),.385,.018,mat('#7f858f',.3,.9));text('S7' if not can else 'C5',.13,(-.38 if not can else -.33,-.262,H+.02),mat('#e8ebf0',.4),d=.003);cyl((0,0,0),(0,0,.16),.2,mat('#24262b',.4,.6),.02)
# ---------- luces
def light(n,v=0,c=0):
    s=mat('#191b1f',.4,.6);W=mat('#fff3dc',.5,e=7)
    if n==0:
        cyl((0,0,0),(0,0,.1),.55,mat('#2f6f63',.4,.3),.04);tube([(0,0,.1),(.45,.1,1.3),(-.1,0,2.4)],.05,mat('#c9a24a',.3,1));
        with at((-.35,-.1,2.35),(20,38,0)):lathe([(.12,.45),(.18,.42),(.5,-.15),(.52,-.18)],mat('#2f6f63',.35,.3));ball((0,0,-.02),.17,mat('#fff0c8',.4,e=2))
        return
    # aros de pie: del piso hasta más arriba del monitor. c=1 es la versión baja, solo para el retrato de la tienda
    r,w,zc,pa=[(1.95,.3,14.6,3.0),(2.45,.36,15.2,3.2),(3.2,.46,15.4,3.4)][n-1];zc=zc if not c else r+5.2;z0=2.6 if not c else 2.0;pa=pa if not c else 2.3
    m=mat('#c3c8d0',.28,1);b=s if n<3 else mat('#e9ebee',.35,.1);g=mat('#0d0e10',.8);zb=zc-r-w
    for a in(90,210,330):
        x,y=math.cos(R(a)),math.sin(R(a));tube([(x*.12,y*.12,z0),(x*pa*.97,y*pa*.97,.14)],.1,s,smooth=False);ball((x*pa,y*pa,.12),.15,g);tube([(x*.1,y*.1,z0*.42),(x*pa*.5,y*pa*.5,z0*.51)],.055,m,smooth=False)
    cyl((0,0,z0*.3),(0,0,z0+.35),.15,s,.02);cyl((0,0,z0-.12),(0,0,z0+.22),.25,s,.04);zm=z0+(zb-z0)*.52
    cyl((0,0,z0),(0,0,zm),.125,s,.01);cyl((0,0,zm-.25),(0,0,zm+.1),.21,s,.03);cyl((0,0,zm),(0,0,zb-.2),.09,m,0)
    for z in(z0+.05,zm-.08):cyl((.2,0,z),(.44,0,z),.055,m,0);cyl((.4,0,z),(.56,0,z),.15,g,.02)
    # cabezal, aro y difusor
    cyl((0,.12,zb-.5),(0,.12,zb-.05),.17,s,.03);cyl((-.34,.12,zb-.2),(.34,.12,zb-.2),.12,g,.02);box((0,.16,zb+.12),(.75,.36,.5),b,.08)
    ring((0,.12,zc),r,w*1.16,b,s=(1,1,.62));ring((0,-.05,zc),r,w,mat('#fff6e6',.5,e=5),s=(1,1,.6))
    # brazo con el celular al centro
    zf=zc-(.1 if n<3 else .25);tube([(0,.1,zb+.2),(0,.34,zb+w*2+.2),(0,.2,zf-.55)],.055,s);h=1.42 if n>1 else 1.3;box((0,.09,zf),(.5,.14,.34),s,.04);box((0,-.03,zf),(h*.49,.09,h),mat('#101114',.3,coat=.6),.06);box((0,-.08,zf),(h*.45,.012,h*.93),SC(e=1),.03)
    # control en el tubo y cable
    if n>1:zk=min(zm-1.6,10.2) if not c else zm-.9;box((0,-.24,zk),(.5,.22,.95),b if n==3 else s,.05);[cyl((0,-.34,zk+q),(0,-.39,zk+q),.09,mat('#dfe3ea',.3,e=.6),0) for q in(-.25,0,.25)];tube([(.1,-.2,zk+.45),(.2,.05,zk+1.2),(.13,.12,zb-.6),(.1,.2,zb)],.03,g)
# ---------- panel de atajos
def deck(n,v=0):
    if n==0:
        for i,(x,y,a,c) in enumerate(((0,0,6,'#ffe45c'),(.12,.1,-9,'#8ee0ff'))):
            with at((x,y,.02+(1-i)*.03),(0,0,a)):box((0,0,0),(1.3,1.3,.03),mat(c,.85),.005)
        with at((0,0,.07),(0,0,6)):[text(t,.17,(-.5,.36-i*.27,0),mat('#2b3a6b',.7),rot=(0,0,0),d=.001,al='LEFT') for i,t in enumerate(('F1 escena','F2 mic','F3 cámara'))]
        with at((.75,-.45,.09),(0,90,35)):cyl((0,0,-.7),(0,0,.6),.05,mat('#2467c9',.35),.01);cyl((0,0,.6),(0,0,.75),.05,mat('#d9dde3',.3,1),0,r2=.008)
        return
    cx,cy=(3,2) if n==1 else (5,3);p=.3;W,D=cx*p+.2,cy*p+.22
    with at((0,0,.42 if n==2 else .3),(38,0,0)):
        box((0,0,0),(W,D,.22),mat('#16181c',.4,.3),.07);cs=['#ff3d9a','#35d6ff','#8a5bff','#3fe06a','#ffb02e','#ff5a4a','#4a7bff','#ffe45c'];ic='◆●▲■♪★✚▶'
        for j in range(cy):
            for i in range(cx):
                x,y=(i-(cx-1)/2)*p,(j-(cy-1)/2)*p;c=cs[(i*3+j*2)%8];box((x,y,.12),(.255,.255,.04),mat('#08090b',.2,coat=.6),.04);box((x,y,.143),(.21,.21,.004),mat(c,.4,e=1.300),.03);q=(i+j*2)%4;w=mat('#ffffff',.4,e=2.500)
                [lambda:poly([(-.045,-.055),(.06,0),(-.045,.055)],.004,w,(x,y,.149),rot=(0,0,0),bev=0),lambda:poly(circ(.05),.004,w,(x,y,.149),rot=(0,0,0),bev=0),lambda:poly(rr(.1,.08,.02),.004,w,(x,y,.149),rot=(0,0,0),bev=0),lambda:(box((x,y,.149),(.11,.03,.004),w,0),box((x,y,.149),(.03,.11,.004),w,0))][q]()
    box((0,.18,.12),(W*.8,.5,.2),mat('#16181c',.5),.05);text('ELARIS',.09,(0,-D*.42,.12),mat('#8a909a',.5),d=.002)
