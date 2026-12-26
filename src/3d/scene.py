# uso: python scene.py carpeta pieza:n[:v] ...   Habitación: cada pieza por separado, misma cámara y misma luz.
# El dibujo del juego mide 360x200; aquí se renderiza de x=-60 a x=420.
import json
from kit import *
import m1,m2
from bpy_extras.object_utils import world_to_camera_view as wc
K=float(os.environ.get('K','3'));Q=int(os.environ.get('SPP','64'));out=sys.argv[1];EL=R(24);DST=70
UPV=Vector((0,math.sin(EL),math.cos(EL)));DR=Vector((0,-math.cos(EL),math.sin(EL)));WY=2.6
def camera_():
    T=UPV*2.5;c=cam(T+DR*DST,T,36*DST/24);bpy.context.scene.render.resolution_x=int(480*K);bpy.context.scene.render.resolution_y=int(200*K);bpy.context.view_layer.update();return c
def px(p):
    s=bpy.context.scene;v=wc(s,s.camera,Vector(p));return v.x*480-60,(1-v.y)*200
def ray(x,y,ax,val): # punto del plano (ax=1 pared, ax=2 mesa) que se ve en (x,y)
    o=UPV*2.5+DR*DST;d=(UPV*(2.5+(100-y)/20)+Vector(((x-180)/20,0,0)))-o;return o+d*((val-o[ax])/d[ax])
def rig(day=True):
    if day:world(.62);area((-9,-13,13),(0,0,2),7,2100);area((12,-9,8),(0,0,1.5),6,900,'#dbe6ff');area((0,-6,14),(0,0,0),8,420)
    else:
        world(0)
def window():
    w=mat('#f2f3f5',.4,coat=.1);W,H=3.85,2.25;poly(rr(W,H,.05),.28,w,(0,-.1,0),holes=[rr(W/2-.2,H-.3,.03,x=s*(W/4-.02)) for s in(-1,1)],bev=.03)
    for s in(-1,1):poly(rr(W/2-.12,H-.22,.04,x=s*(W/4-.02)),.1,w,(0,-.2,0),holes=[rr(W/2-.34,H-.44,.02,x=s*(W/4-.02))],bev=.02)
    box((0,-.3,-H/2-.05),(W+.5,.6,.12),w,.03);box((.13,-.3,0),(.06,.1,.3),mat('#b9bec7',.3,1),.02);cyl((-W/2-.5,-.32,H/2+.12),(W/2+.5,-.32,H/2+.12),.045,mat('#2a2c32',.35,.8),.01)
    f=mat('#dfe3ea',.95,bump=.3,bs=60,sheen=.3)
    for s in(-1,1):
        bm=bmesh.new();N=40;V=[]
        for i in range(N+1):t=i/N;x=s*(W/2+.42-t*.62);V.append([bm.verts.new((x*(1+.0*z),-.34+math.sin(t*pi*9)*.055,z)) for z in(-H/2-.35,H/2+.12)])
        for a,b in zip(V,V[1:]):bm.faces.new((a[0],b[0],b[1],a[1]))
        bm_obj(bm,f)
def plaque(n):
    c=['#c98148','#c3ccdc','#f2bd3a','#7fe0f4'][n];box((0,.03,0),(.82,.1,1.06),mat('#17181c',.3,coat=.4),.03);box((0,-.025,0),(.68,.02,.92),mat(c,.35,.5),.01);poly([(-.17,-.05),(.2,.15),(-.17,.35)],.09,mat(c,.16,1),(0,-.07,0),bev=.02);box((0,-.045,-.3),(.44,.02,.07),mat('#f4f5f7',.4),.005)
P={'case':(50,153,.95,14),'mon':(170,146,1,0),'cam':(170,146,.72,0),'mic':(268,157,.95,0),'light':(320,139,.82,0),'plant':(347,141,.62,0),'head':(296,169,.82,-14),'pet':(337,178,.6,0),'kb':(163,173,1,0),'mouse':(224,174,1.2,-6),'deck':(106,177,.88,10),'wall':(38,34,.56,0),'neon':(318,31,.6,0),'win':(111,27,1,0),'plq':(213,17,1,0)}
def monS(n):return .95 if n==0 else .82 if n>2 else 1.0
def build(k,n,v):
    X,Y,s,rz=P[k]
    if k=='mon':s=monS(n);X=160 if n==4 else 170
    if k in('wall','neon','win','plq'):p=ray(X,Y,1,WY)
    else:p=ray(X,Y,2,0)
    if k=='cam':p=Vector((0,0,0))
    with at(p,(0,0,rz),s) as g:
        if k=='win':window()
        elif k=='plq':plaque(n)
        elif k in('wall','neon'):
            with at((0,-.12/s,-2.3 if k=='wall' else -2.25 if n==1 else -1.4)):getattr(m2,k)(n,v)
        elif k=='case':m1.FANS.clear();m1.case(n,v,False)
        else:{**{q:F_[0] for q,F_ in m2.F.items()},'mon':m1.monitor,'kb':m1.kbd,'mouse':m1.mouse,'head':m1.phones,'mic':m1.mic,'cam':m1.camera,'light':m1.light,'deck':m1.deck}[k](n,v)
    if k in('head','mouse','pet','plant','kb','deck'):g.location.z-=min(q.z for q in bounds())
    if k=='kb':g.rotation_euler.x=R(7);bpy.context.view_layer.update();g.location.z-=min(q.z for q in bounds())
    return g
def planes(day,k):
    m=mat('#9a9aa0',.6);a=box((0,-1.2,-.05),(40,7.6,.1),m,bev=0);b=box((0,WY+.05,4),(40,.1,12),mat('#b9b9c0',.9),bev=0);a.is_shadow_catcher=b.is_shadow_catcher=day
    if k=='cam':a.hide_render=b.hide_render=True
    return a,b
if __name__=='__main__':
    for it in sys.argv[2:]:
        k,n,*v=it.split(':');n=int(n);v=int(v[0]) if v else 0;nm=f'{out}/{k}{n}{"b" if v else ""}'
        if os.path.exists(nm+'.json'):continue
        try:
            reset();random.seed(n*7+v)
            if k in('desk','pat'):
                camera_();rig()
                if k=='desk':
                    box((0,WY+.05,4),(40,.1,12),mat('#b9b9c0',.9),bev=0);ma=m2.DM(n);box((0,(WY-4.9)/2,-.17),(40,4.9+WY,.34),ma,.06)
                    if n==2:tube([(-20,-4.93,-.2),(20,-4.93,-.2)],.045,mat('#ff3d9a',.3,e=9))
                    if n==3:pass
                    box((0,2,-4),(40,.1,8),mat('#1c1f27',.9),bev=0)
                else:
                    box((0,-1.2,-.17),(40,7.6,.34),mat('#a8a4a0',.6),bev=0);w=mat('#d9d9d9',.92,bump=.12,bs=24);d=mat('#bdbdbd',.92,bump=.12,bs=24)
                    if n!=2 and n!=3:box((0,WY+.05,4),(40,.1,12),w,bev=0)
                    if n==0:[box((i*1.9,WY+.045,4),(.95,.1,12),d,bev=0) for i in range(-10,11)]
                    if n==2:
                        box((0,WY+.12,4),(40,.1,12),mat('#a9a9a9',.95,bump=.6,bs=30),bev=0);random.seed(4);T=[mat(c,.9,bump=.5,bs=16) for c in('#d9d9d9','#cdcdcd','#c3c3c3','#d2d2d2')]
                        for j in range(16):
                            for i in range(-11,12):box((i*1.32+(j%2)*.66,WY+.05+random.uniform(-.015,.015),.02+j*.56),(1.24,.12,.48),random.choice(T),.035,seg=2)
                    if n==3:
                        for j in range(12):[box((i*6.1+(j*2.3)%6,WY+.05,.2+j*.72),(6.07,.1,.69),wood('#8f8f8f','#bdbdbd','#dcdcdc',scale=.9+((i*3+j*5)%5)*.13,rough=.6,coat=.05),.025,seg=2) for i in range(-4,5)]
                    if n==4:[cyl((i*1.35+(j%2)*.675,WY+.0,.3+j*1.0),(i*1.35+(j%2)*.675,WY+.02,.3+j*1.0),.2,d,bev=0) for j in range(9) for i in range(-10,11)]
                setup(int(480*K),int(200*K),Q,alpha=False,exp=.1,look='AgX - Medium High Contrast');s=bpy.context.scene;s.render.image_settings.file_format='PNG';shoot(nm+'.png');J={'line':px((0,WY,0))[1],'front':px((0,-4.9,-.34))[1]}
                if k=='desk' and n==2:pass
                json.dump(J,open(nm+'.json','w'));print('OK',it,flush=True);continue
            g=build(k,n,v);bpy.context.view_layer.update();camera_();J={}
            B=[px(p) for p in bounds()];x0,x1=min(p[0] for p in B),max(p[0] for p in B);y0,y1=min(p[1] for p in B),max(p[1] for p in B)
            if k=='case':J['fans']=[[round(q,2) for q in(lambda c,u,w:(u[0]-c[0],u[1]-c[1],w[0]-c[0],w[1]-c[1],c[0],c[1]))(*[px(g.matrix_world@Vector(a)) for a in((x,y,z),(x+r,y,z),(x,y,z-r))])] for x,y,z,r in m1.FANS]
            if k=='mon':
                w,h,b,cur=[(3.5,2.7,0,0),(5.3,3.1,.1,0),(6.0,3.45,.07,0),(8.0,3.45,.09,18),(8.0,3.45,.09,18)][n];z=2.63 if n==0 else [0,1.05,1.15,1.1,1.1][n]+h/2+.03;w-=2*b;h=h-2*b-(.06 if n else 0);yy=lambda a:(-1.03 if n==0 else -.01)-(cur-math.sqrt(cur*cur-a*a) if cur else 0);N=12
                Pq=[px(g.matrix_world@Vector(((i/N-.5)*w,yy((i/N-.5)*w),z+h/2))) for i in range(N+1)]+[px(g.matrix_world@Vector(((.5-i/N)*w,yy((.5-i/N)*w),z-h/2))) for i in range(N+1)];J['scr']=[[round(a,2),round(b,2)] for a,b in Pq]
                top=[4.4,1.05+3.1,1.15+3.45,1.1+3.45,1.1+3.45][n];J['top']=[round(q,2) for q in px(g.matrix_world@Vector((0,.1 if n else -.6,top)))]
            if k=='cam':J['foot']=[round(q,2) for q in px((0,0,0))]
            for day in(1,0):
                for o in list(bpy.context.scene.objects):
                    if o.type=='LIGHT' and o.data.type=='AREA' or o.get('pl'):bpy.data.objects.remove(o)
                rig(day);[o.__setitem__('pl',1) for o in planes(day,k)];s=setup(int(480*K),int(200*K),Q if day else Q*2//3,alpha=True,exp=.22 if day else .3,look='AgX - Medium High Contrast');m=(26 if k not in('cam','win','plq') else 6) if day else 46
                if k=='wall':m=10
                a0,a1,b0,b1=max(-60,x0-m),min(420,x1+m),max(0,y0-m),min(200,y1+(m if day else m)*.7);s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=(a0+60)/480;s.render.border_max_x=(a1+60)/480;s.render.border_min_y=1-b1/200;s.render.border_max_y=1-b0/200
                f=nm+('.png' if day else '_g.png');shoot(f);J['d' if day else 'g']=[round(a0,2),round(b0,2)];J['fd' if day else 'fg']=[round(q,1) for q in(x0-a0 if a0>-60 else 0,y0-b0 if b0>0 else 0,a1-x1 if a1<420 else 0,b1-y1 if b1<200 else 0)]
                emi=any(n_.type=='BSDF_PRINCIPLED' and n_.inputs['Emission Strength'].default_value>0 for q in bpy.data.materials if q.use_nodes for n_ in q.node_tree.nodes)
                if day and not emi:break
            json.dump(J,open(nm+'.json','w'));print('OK',it,flush=True)
        except Exception as e:
            import traceback;print('FALLO',it,traceback.format_exc()[-600:],flush=True)
