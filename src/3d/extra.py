# uso: python extra.py carpeta : aspas de ventilador y vistas de la ventana (5 viviendas x 4 momentos del día)
from kit import *
import m2
out=sys.argv[1];only=sys.argv[2:]
for i,(b,h) in enumerate((('#4a4f59','#23262c'),('#f4f6fa','#e6e8ec'),('#6b7180','#24262c'))):
    if only and f'b{i}' not in only:continue
    reset();fan((0,0,0),1,mat('#000'+'000'),mat(b,.4),mat(h,.4),d=.25,round_=True)
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH' and max(abs(v.co.x) for v in o.data.vertices)>1.02:bpy.data.objects.remove(o)
    c=cam((0,-20,0),(0,0,0),50);c.data.type='ORTHO';c.data.ortho_scale=2;studio(2);setup(150,150,40);shoot(f'{out}/blade{i}.png')
SKY=[(('#f7d9b8','#a9d4f5','#5fa5e8'),'#fff1d6',3.2,(-.6,-.5,.45),1.0),(('#cfe6f7','#7fbdf0','#3f86da'),'#fffaf0',4.2,(-.3,-.5,.9),1.1),(('#ff9a52','#c9628a','#4a3a86'),'#ffb070',2.4,(.8,-.3,.16),.8),(('#2b3568','#111a40','#060a20'),'#8fa8e8',.25,(.3,-.6,.6),.45)]
def bld(x,y,w,h,c,night,fl=.55,seed=0):
    random.seed(seed);box((x,y,h/2-3),(w,w*.8,h),mat(c,.8,bump=.1,bs=6),.02);n=max(2,int(w/.55));k=int(h/fl)
    for i in range(n):
        for j in range(k):
            on=random.random()<(.34 if night==3 else .22 if night==2 else .02);box((x-w/2+(i+.5)*w/n,y-w*.4-.01,j*fl-2.7),(w/n*.55,.03,fl*.55),mat('#ffd38a',.3,e=9 if night==3 else 4) if on else mat('#3d5570',.08,coat=1),0)
for h in range(5):
    for ph in range(4):
        if only and f'v{h}{ph}' not in only:continue
        reset();G,sc,sp,sd,wk=SKY[ph];w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;b=t.nodes['Background'];co=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=ramp(t,[(.0,G[0]),(.13,G[1]),(.4,G[2])]);L=t.links.new;L(co.outputs['Generated'],s.inputs[0]);L(s.outputs['Z'],r.inputs[0]);L(r.outputs[0],b.inputs['Color']);b.inputs['Strength'].default_value=wk
        l=bpy.data.lights.new('s','SUN');l.energy=sp;l.color=hx(sc)[:3];l.angle=.03;o=bpy.data.objects.new('s',l);bpy.context.scene.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(sd).to_track_quat('Z','Y')
        if ph==3:ball((5.6,40,8.2),.75,mat('#f3f5ff',.5,e=6));random.seed(1);[ball((random.uniform(-16,16),60,random.uniform(3,17)),.028,mat('#ffffff',.5,e=20),n=6) for _ in range(60)]
        elif ph!=1:ball(([-6,0,5.5][ph],60,[7,0,2.6][ph]),[1.5,0,2.2][ph],mat('#fff0c8' if ph==0 else '#ffb45a',.5,e=12))
        gn=mat('#5d8a48',.95,bump=.8,bs=3);tree=lambda x,y,q,z=-3:(cyl((x,y,z),(x,y,z+1.2*q),.12*q,mat('#6b4a2f',.9)),[ball((x+random.uniform(-.4,.4)*q,y+random.uniform(-.3,.3),z+(1.5+random.random()*.8)*q),.65*q,mat('#3f7a3a',.95,bump=1,bs=6),n=12) for _ in range(5)])
        random.seed(h)
        if h==0:
            box((0,20,-3.1),(60,40,.2),gn,0)
            for i,(x,c) in enumerate(((-6.5,0),(-.6,0),(5.6,0))):
                with at((x,11+i%2*2,-3),(0,0,(-8,6,-4)[i]),1.05):m2.home(0)
            [tree(x,8.5+abs(x)*.1,1.1) for x in(-3.6,2.6,8.2)]
        elif h==1:
            box((0,20,-3.1),(60,40,.2),gn,0);[tree(random.uniform(-9,9),random.uniform(9,17),random.uniform(1,1.7)) for _ in range(16)];[bld(x,26,3,7+q,c,ph,seed=x) for x,q,c in((-9,0,'#b9836a'),(-3,2,'#8fa3b8'),(4,1,'#c9a98a'),(9,3,'#9a8fb0'))]
        elif h in(2,3):
            C=['#7f8fa6','#a98a78','#5f7390','#8d98a8','#6a5f7a','#b09a86'];random.seed(h*3)
            for r_ in range(3):
                for i in range(9):bld(-13+i*3.2+r_*1.1,12+r_*7,2.4+random.random()*.6,(2.2+random.random()*3+r_*1.7)*(1 if h==2 else 1.35),random.choice(C),ph,seed=i+r_*20)
        else:
            box((0,60,-3.2),(140,90,.1),mat('#1f7fa8',.12,coat=1,bump=.5,bs=2.5),0);box((0,9,-3.1),(60,10,.25),mat('#e8cf9e',.95,bump=.5,bs=4),0)
            for x,y,q in((-5,9,1.5),(4.2,10,1.25),(7,12,1.4)):
                tube([(x,y,-3),(x+.25,y,-.8),(x+.7,y,1.6*q)],.13,mat('#8a6a48',.9),smooth=True)
                for i in range(11):
                    with at((x+.7,y,1.6*q),(0,0,i*33)):
                        with at((0,0,0),(62+(i%3)*14,0,0)):m2.leaf(2.3,.24,mat('#3f8a46',.5),.9)
        c=cam((0,-3,.2),(0,10,.55),46);c.data.dof.use_dof=True;c.data.dof.focus_distance=2.2;c.data.dof.aperture_fstop=1.1;setup(240,138,48,alpha=False,exp=.25 if ph<3 else .6);shoot(f'{out}/view{h}{ph}.png')
print('OK')
