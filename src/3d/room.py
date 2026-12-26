# uso: python room.py carpeta pieza...   r.<cosa>.<n> = habitación completa (360x200) · w.<cosa>.<n> = fondo de la webcam (cuadrado)
# Cada cosa sale en su propia capa, con la misma cámara y la misma luz; la pared va aparte para poder teñirla.
import json,numpy as np
from kit import *
import m1,m2
from PIL import Image
OUT=sys.argv[1];K=float(os.environ.get('K','1'));SPP=int(os.environ.get('SPP','40'));random.seed(4)
W_=lambda b=.12:mat('#dcdcdc',.92,bump=b,bs=22)
wd=lambda a,b,c,**k:wood(a,b,c,**k)
OAK=('#b98a55','#d3a56c','#e2bb84');NOG=('#4a2a17','#6f4226','#8a5836')
def fabric(c,s=.5):return mat(c,.95,bump=.45,bs=70,sheen=s)
def bricks(w,z0,z1,y=0):
    T=[mat(c,.9,bump=.5,bs=16) for c in('#e2e2e2','#d2d2d2','#c6c6c6','#dadada')];box((0,y+.1,(z0+z1)/2),(w,.1,z1-z0),mat('#a4a4a4',.95),0);n=int(w/1.3)//2+1
    for j in range(int((z1-z0)/.52)+1):
        for i in range(-n,n+1):box((i*1.3+(j%2)*.65,y+random.uniform(-.015,.015),z0+j*.52+.24),(1.24,.14,.46),random.choice(T),.03,seg=1)
def ventana(x,z,w,h,n=2,y=0,sky=('#bfe0ff','#eaf4ff'),fr='#f2f3f5'):
    f=mat(fr,.4,coat=.1);box((x,y-.03,z),(w-.2,.05,h-.2),mat(sky[0],.3,e=4.2),0)
    for i in range(9):hh=random.uniform(.12,.4)*h;box((x-w/2+.3+(i+.3)*(w-.5)/9,y-.07,z-h/2+hh/2),((w-.5)/9*.8,.03,hh),mat('#8fa9c4',.6,e=1.5),0)
    for s in(-1,1):box((x+s*w/2,y,z),(.28,.35,h+.28),f,.03);box((x,y,z+s*h/2),(w,.35,.28),f,.03)
    for i in range(1,n):box((x-w/2+i*w/n,y,z),(.18,.3,h),f,.02)
def libros(x0,x1,y,z,d=.9):
    C=['#c94f4f','#3f6fae','#e2b04a','#4f8f6a','#e9e4d8','#7d5fa8','#2f3a4c','#d98a5a']
    x=x0
    while x<x1-.25:
        w=random.uniform(.16,.34);h=random.uniform(1.1,1.6);box((x+w/2,y,z+h/2),(w*.94,d,h),mat(random.choice(C),.6),.015,seg=1);x+=w
        if random.random()<.12:x+=.5
def cama(x,y,c1,c2,rot=0):
    with at((x,y,0),(0,0,rot)):
        w=wd(*OAK);box((0,0,1.6),(9.2,16,1.2),w,.1);box((0,8.1,3.4),(9.6,.4,5),w,.1);soft((0,-.2,3.0),(9,15.6,2),mat('#f4f4f2',.9,sheen=.4),.25);soft((0,-2.6,3.35),(9.5,11,2.1),fabric(c1),.3);[soft((sx*2.2,5.8,4.5),(3.7,2.2,1.1),fabric(c2),.6) for sx in(-1,1)]
def sofa(x,y,c,rot=0,w=15):
    with at((x,y,0),(0,0,rot)):
        f=fabric(c);box((0,0,.5),(w-.6,6.4,.5),mat('#2a211b',.5),.1);soft((0,0,1.8),(w,7,2.2),f,.18);[soft((sx*w/4,-.4,3.3),(w/2-.7,6,1.5),f,.3) for sx in(-1,1)];[soft((sx*w/4,2.7,5.2),(w/2-.6,1.8,4),f,.35) for sx in(-1,1)];[soft((sx*(w/2-.3),0,3.2),(1.5,7,3.6),f,.35) for sx in(-1,1)];soft((-w/4,1.2,4.9),(2.6,1,2.6),fabric('#f0c04a'),.7,rot=(-14,8,0))
def mesa_noche(x,y,z=4.4):box((x,y,z/2),(3.2,3,z),wd(*OAK),.08);box((x,y-1.52,z*.62),(2.7,.08,1.2),wd(*OAK,scale=1.4),.04);cyl((x,y,z),(x,y,z+.15),.6,mat('#c9a24a',.25,1),.02);cyl((x,y,z+.1),(x,y,z+1.6),.1,mat('#c9a24a',.25,1),0);cyl((x,y,z+1.5),(x,y,z+3),1.1,mat('#fff1d6',.8,e=3),.02,r2=.75)
def cajas(x,y):
    c=mat('#b98d5f',.85,bump=.2)
    for dx,dy,z,s,r in((0,0,1.3,2.6,8),(2.9,.6,1.1,2.2,-12),(.6,.2,3.5,1.9,20)):box((x+dx,y+dy,z),(s*1.25,s,s),c,.04,rot=(0,0,r));box((x+dx,y+dy,z+s/2+.01),(s*1.27,.35,.02),mat('#d9c39a',.5),0,rot=(0,0,r))
def repisa(x,y,w,h,n,ma,back=None):
    for s in(-1,1):box((x+s*w/2,y,h/2),(.25,1.8,h),ma,.03)
    for i in range(n+1):box((x,y,.2+i*(h-.4)/n),(w,1.8,.22),ma,.03)
    if back:box((x,y+.85,h/2),(w,.08,h),back,0)
    for i in range(n):
        z=.32+i*(h-.4)/n
        if i%2==0:libros(x-w/2+.3,x+w/2-.5-(i%3),y,z)
        else:cyl((x-w/4,y,z),(x-w/4,y,z+1.2),.4,mat('#e2b04a',.25,1),.05,r2=.55);ball((x+w/5,y,z+.6),.6,mat('#4aa0d8',.3,coat=.5))
def suelo(n,W=60):
    if n in(1,2,4):
        c=[0,('#a98a63','#c2a478','#d6bb90'),('#8a5f38','#a9794a','#bf9060'),0,NOG][n]
        for i in range(-16,17):
            for j in range(-3,3):box((j*11+(i*3.7)%11,i*1.5-10,-.05),(10.97,1.47,.1),wood(*c,scale=.8+((i*3+j*5)%5)*.12,rough=.32,coat=.3),.01,seg=1)
    elif n==0:
        for i in range(-11,12):
            for j in range(-14,3):box((i*3,j*3,-.05),(2.97,2.97,.1),mat(('#b9b2a4','#c4bdaf')[(i+j)%2],.35,var=.08,coat=.2),.01,seg=1)
    else:box((0,-10,-.05),(W,40,.1),mat('#8f8f90',.42,var=.2,bs=2,bump=.06,coat=.15),0)
def base(n,web=0):
    """arquitectura y muebles fijos de cada vivienda; devuelve los objetos de pared (se tiñen)"""
    a=set(bpy.context.scene.objects)
    box((0,.1,12),(60,.2,24),W_(.12 if n else .3),0) # lisa: el dibujo elegido se aplica en el juego (pat)
    T=set(bpy.context.scene.objects)-a
    if not web:
        suelo(n);box((0,-.12,.5),(60,.12,1),mat('#f1f1ee' if n!=3 else '#2b2d33',.4),.03)
        if n==0:cama(14.6,-8.4,'#7c8fae','#e6e9ee');cajas(-16.5,-3)
        if n==1:cama(14.4,-8.4,'#5f8f82','#f2efe6');repisa(17.4,-1,4,13,5,wd(*OAK)) if 0 else mesa_noche(8.2,-2)
        if n==2:sofa(14.8,-5,'#7f8f9f');box((14.8,-.1,13),(6,.2,3.6),mat('#3a3d45',.4),.05);[box((12.9+i*1.9,-.22,13),(1.6,.1,3),mat(c,.7),0) for i,c in enumerate(('#d98a5a','#f0e2c8','#4f7f8f'))]
        if n==3:sofa(14.6,-5.4,'#7a4a2a');[(cyl((11+i*3.4,-3,24),(11+i*3.4,-3,17.6),.05,mat('#17181c',.4),0),ball((11+i*3.4,-3,17.2),.55,mat('#ffd9a0',.3,e=9))) for i in range(3)];cyl((-30,-.8,18.6),(30,-.8,18.6),.4,mat('#4a4d54',.4,.8),0)
        if n==4:sofa(14.8,-5.4,'#e9e2d4');repisa(14.8,-.9,9,18,5,wd(*NOG,axis='Z'),mat('#ffe2b0',.6,e=1.3)) if 0 else [(box((14.8,-.6,10.5+i*2.7),(9,1.2,.2),wd(*NOG),.03),box((14.8,-.15,10.3+i*2.7),(8.6,.05,.07),mat('#ffd9a0',.4,e=9),0),[cyl((11.6+j*2.1,-.6,10.6+i*2.7),(11.6+j*2.1,-.6,11.9+i*2.7),.25,mat(['#e2b04a','#c9cdd4','#e2b04a','#7fe0f4'][(i+j)%4],.2,1),.04,r2=.55) for j in range(4)]) for i in range(3)]
    else:
        if n==0:
            d=mat('#efe9dc',.5,coat=.1);box((6.0,-.1,10),(5.6,.3,20.5),mat('#dcd4c4',.5),.05);box((6.0,-.3,10),(4.8,.2,20),d,.05);[box((6.0,-.42,z),(3.4,.08,h),mat('#e4dccb',.5),.06) for z,h in((15.5,6),(6.5,8))];ball((4.1,-.7,10.3),.28,mat('#c9a24a',.25,1))
        if n==1:
            for z in(9.2,12.6):box((4.6,-.8,z),(4.6,1.5,.22),wd(*OAK),.03);libros(2.6,5.2,-.8,z+.1);cyl((6.2,-.8,z+.1),(6.2,-.8,z+1.1),.45,mat('#f0f0ec',.4),.05)
        if n==2:
            ventana(5.2,12.5,5,8,2,-.05);f=mat('#dfe6ea',.95,sheen=.4)
            for s in(2.1,8.0):[tube([(s+i*.28,-.5+math.sin(i*2)*.14,4),(s+i*.28,-.5+math.sin(i*2)*.14,17.4)],.22,f) for i in range(5)]
        if n==3:
            ventana(5.4,12.5,6.4,9,3,-.05,fr='#22252b');cyl((-20,-.8,18.2),(20,-.8,18.2),.4,mat('#4a4d54',.4,.8),0);cyl((-3.4,-2,22),(-3.4,-2,17.4),.05,mat('#17181c',.4),0);ball((-3.4,-2,17.0),.5,mat('#ffd9a0',.3,e=9))
        if n==4:
            k=wd(*NOG,axis='Z');box((5,-.6,12),(6.2,1.4,16),k,.05)
            for i in range(4):z=6.2+i*3.1;box((5,-.95,z+1.4),(5.6,1.0,2.7),mat('#ffdfae',.7,e=.8),.02);[cyl((3.1+j*1.9,-1.6,z+.1),(3.1+j*1.9,-1.6,z+1.4),.24,mat(['#e2b04a','#c9cdd4','#7fe0f4'][(i+j)%3],.2,1),.04,r2=.55) for j in range(3)]
    return T
def pat(n):
    """dibujos de pared, iguales a los del escritorio (scene.py)"""
    w=mat('#d9d9d9',.92,bump=.12,bs=24);d=mat('#bdbdbd',.92,bump=.12,bs=24)
    if n not in(2,3):box((0,.1,12),(60,.2,24),w,0)
    if n==0:[box((i*1.9,.02,12),(.95,.1,24),d,0) for i in range(-16,17)]
    if n==2:
        box((0,.12,12),(60,.1,24),mat('#a9a9a9',.95,bump=.6,bs=30),0);random.seed(4);T=[mat(c,.9,bump=.5,bs=16) for c in('#d9d9d9','#cdcdcd','#c3c3c3','#d2d2d2')]
        for j in range(42):
            for i in range(-16,17):box((i*1.32+(j%2)*.66,.05+random.uniform(-.015,.015),.02+j*.56),(1.24,.12,.48),random.choice(T),.035,seg=1)
    if n==3:
        for j in range(32):[box((i*6.1+(j*2.3)%6,.05,.2+j*.72),(6.07,.1,.69),wood('#8f8f8f','#bdbdbd','#dcdcdc',scale=.9+((i*3+j*5)%5)*.13,rough=.6,coat=.05),.025,seg=1) for i in range(-5,5)]
    if n==4:[cyl((i*1.35+(j%2)*.675,-.0,.3+j*1.0),(i*1.35+(j%2)*.675,-.02,.3+j*1.0),.2,d,bev=0) for j in range(23) for i in range(-16,17)]
def flat(v):
    M=bpy.data.materials.new('f');M.use_nodes=True;t=M.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(v,v,v,1);t.links.new(e.outputs[0],o.inputs[0]);return M
DZ=7.35;MS=[.95,1,1,.86,.86] # escala de cada monitor, como en el escritorio
R_={'desk':(-2.4,-3.4,0,0,1),'case':(-7.2,-3.2,DZ,14,1),'mon':(-2.2,-2.6,DZ,0,1),'kb':(-2.4,-5.0,DZ,0,1),'mic':(2.2,-3.6,DZ,-14,1),'light':(3.6,-1.6,DZ,-24,.9),'plant':(-15.4,-3.4,0,0,1.5),'pet':(-10.6,-9.4,0,-24,1.05),'wall':(1.2,-.12,12.2,0,.95),'neon':(-4.2,-.15,14.2,0,.9),'rug':(-.6,-9.8,0,0,1.9),'chair':(7.0,-9.6,0,-150,1),'mouse':(-.1,-5.2,DZ,-6,1.15),'head':(3.5,-5.1,DZ,-14,.85),'deck':(-4.9,-5.5,DZ,10,.8),'cam':(-2.2,-2.5,DZ+4.15,0,.8)}
W_P={'wall':(-4.35,-.12,11.0,0,.66),'neon':(-4.3,-.3,15.2,0,.62),'plant':(4.6,-3.2,8.2,0,.8),'pet':(-4.1,-3,8.3,16,.8)}
def pieza(k,n,v=0):
    if k=='mon':return m1.monitor(n)
    if k=='case':m1.FANS.clear();return m1.case(n,0,True)
    if k=='kb':return m1.kbd(n,v)
    if k=='mic':return m1.mic(n,v)
    if k in('mouse','head','deck','cam'):return {'mouse':m1.mouse,'head':m1.phones,'deck':m1.deck,'cam':m1.camera}[k](n,v)
    if k=='light':return m1.light(n)
    return getattr(m2,k)(n,0)
def camr():
    e=R(11);c=Vector((-.4,-6,8.7));D=95;return cam(c+Vector((0,-math.cos(e),math.sin(e)))*D,c,36*D/36.5)
def camw():c=cam(Vector((0,-26,12.4)),Vector((0,0,12.4)),36*26/12.5);return c
def luz(web):
    world(.5)
    if web:area((-9,-20,20),(0,0,12),8,2600,'#fff3e2');area((10,-16,14),(0,0,12),6,900,'#dfe8ff')
    else:area((-14,-26,26),(0,-4,5),12,6200,'#fff3e2');area((18,-22,16),(0,-4,6),9,2000,'#dfe8ff')
if __name__=='__main__':
    for it in sys.argv[2:]:
        v,k,n,*b=it.split('.');n=int(n);b=int(b[0]) if b else 0;nm=f'{OUT}/{v}-{k}{n}'+('b' if b else '')
        try:
            reset();random.seed(n*7+3);w,h=(1080,600) if v=='r' else (460,460)
            if k=='base':
                T=base(n,v=='w');luz(v=='w');(camr if v=='r' else camw)();setup(round(w*K),round(h*K),SPP,alpha=False,exp=.1);shoot(nm+'.png');s=bpy.context.scene;s.cycles.use_denoising=False;s.cycles.samples=10;s.view_settings.view_transform='Standard';s.view_settings.exposure=0
                on,off=flat(1),flat(0)
                for o in s.objects:
                    if o.type in('MESH','CURVE','FONT'):
                        for sl in o.material_slots:sl.material=on if o in T else off
                shoot(nm+'_m.png');print('OK',it,flush=True);continue
            if k=='pat':
                pat(n);luz(v=='w');(camr if v=='r' else camw)();setup(round(w*K),round(h*K),SPP,alpha=False,exp=.1);shoot(nm+'.png');print('OK',it,flush=True);continue
            q=(R_ if v=='r' else W_P)[k]
            if k=='mon':q=(*q[:4],MS[n])
            with at(q[:3],(0,0,q[3]),q[4]) as g:pieza(k,n,b)
            if k in('head','mouse','deck','pet'):g.location.z+=q[2]-min(p.z for p in bounds());bpy.context.view_layer.update()
            if v=='w' and k=='plant':cyl((4.6,-3.2,5),(4.6,-3.2,8.2),1.9,wd(*OAK,axis='Z'),.05)
            if v=='w' and k=='pet':box((-4.4,-3,8.15),(5,3,.3),wd(*OAK),.04)
            P=bounds();pl=[box((0,-10,-.05),(60,40,.1),mat('#a8a29a',.7),bev=0),box((0,.05,12),(60,.1,24),mat('#c4c4c4',.9),bev=0)]
            if k in('case','mon','kb','mic','light','mouse','head','deck'):pl.append(box((-2.4,-3.4,DZ-.05),(14,6,.1),mat('#a98a66',.6),bev=0))
            for o in pl:o.is_shadow_catcher=True
            luz(v=='w');c=(camr if v=='r' else camw)();S_=setup(round(w*K),round(h*K),SPP,exp=.1)
            # solo se calcula la zona de la pieza y su sombra
            from bpy_extras.object_utils import world_to_camera_view as wc
            bpy.context.view_layer.update();q=[wc(S_,c,p) for p in P];mx,my=(.07,.08) if v=='r' else (.16,.14);r=S_.render;r.use_border=True;r.use_crop_to_border=False
            r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=[min(1,max(0,t)) for t in(min(p.x for p in q)-mx,max(p.x for p in q)+mx,min(p.y for p in q)-my,max(p.y for p in q)+.03)];shoot(nm+'.png');print('OK',it,flush=True)
        except Exception as e:
            import traceback;print('FALLO',it,traceback.format_exc()[-300:])
