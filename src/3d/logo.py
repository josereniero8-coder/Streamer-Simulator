# uso: python logo.py salida.png   -> el logo del juego (botón de play con audífonos), fondo transparente
from kit import *
S=int(os.environ.get('SZ','400'));Q=int(os.environ.get('SPP','24'))
def tri(r,k):
    """triángulo de play con puntas redondeadas"""
    V=[(-.60*r,.98*r),(-.60*r,-.98*r),(1.06*r,0)];o=[]
    for i,(x,z) in enumerate(V):
        a,b=V[i-1],V[(i+1)%3];u=Vector((a[0]-x,a[1]-z)).normalized();v=Vector((b[0]-x,b[1]-z)).normalized();p,q=Vector((x,z))+u*k*1.7,Vector((x,z))+v*k*1.7
        for t in range(11):t/=10;o.append(tuple(p*(1-t)**2+Vector((x,z))*2*t*(1-t)+q*t*t))
    return o
reset();W=mat('#fbfcff',.28,coat=.6);N=mat('#ffb400',.3,coat=.7);D=mat('#132a63',.42,coat=.3);G=mat('#e3202f',.28,coat=.7);C=mat('#20304f',.85,sheen=.6,bump=.15);A=mat('#e5182a',.3,coat=.6)
with at((0,0,0),(0,0,0)):
    poly(rr(5.0,4.5,1.45),1.5,W,(0,0,0),bev=.42);poly(tri(1.62,.5),.55,A,(.02,-.95,0),bev=.16)
    a=[(math.cos(t)*3.02,.05,.35+math.sin(t)*3.05) for t in [pi*i/40 for i in range(41)]]
    tube(a,.36,N);tube([(math.cos(t)*2.66,.05,.35+math.sin(t)*2.68) for t in [pi*(.22+.56*i/30) for i in range(31)]],.3,C)
    for s in(-1,1):
        cyl((s*2.35,.05,-.15),(s*2.85,.05,-.15),1.22,C,.2);cyl((s*2.8,.05,-.15),(s*3.42,.05,-.15),1.3,N,.24);cyl((s*3.38,.05,-.15),(s*3.58,.05,-.15),.86,G,.09)
    tube([(-3.1,-.6,-.9),(-3.05,-1.3,-1.75),(-2.4,-1.85,-2.25),(-1.35,-2.0,-2.3)],.13,D,smooth=True);cyl((-1.55,-2.0,-2.3),(-.75,-2.02,-2.26),.33,D,.16);ball((-.72,-2.03,-2.26),.2,mat('#ff2635',.3,e=1.5))
e=R(7);z=R(-17);c=Vector((0,0,.15));cam(c+Vector((math.sin(z)*math.cos(e),-math.cos(z)*math.cos(e),math.sin(e)))*40,c,36*40/8.6)
world(.8);area((-9,-16,14),(0,0,0),7,3000,'#fff4e4');area((13,-12,3),(0,0,0),7,900,'#dfe8ff');area((0,9,12),(0,0,1),6,1800);area((2,-24,2),(0,0,0),12,2200)
setup(S,S,Q,exp=-.18);bpy.context.scene.view_settings.view_transform='Standard';bpy.context.scene.view_settings.look='None';shoot(sys.argv[1]);print('OK')
