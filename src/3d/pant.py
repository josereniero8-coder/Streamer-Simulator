# uso: python pant.py  -> ../screens.js: dónde caen las pantallas en la vista del cuarto (RSC) y el segundo monitor del escritorio (SC2)
import sys;sys.argv=['x','/tmp']
from kit import *
import room,json,re
import numpy as np
from PIL import Image
from bpy_extras.object_utils import world_to_camera_view as wc
D=os.path.dirname(os.path.abspath(__file__));reset();c=room.camr();s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=1080,600;bpy.context.view_layer.update()
G=[1]
def P(x,y,z):v=wc(s,c,Vector((x*G[0]-2.2,y*G[0]-2.6,z*G[0]+7.35)));return v.x*360,(1-v.y)*200
def rect(L):X=[p[0] for p in L];Y=[p[1] for p in L];return[round(min(X),2),round(min(Y),2),round(max(X)-min(X),2),round(max(Y)-min(Y),2)]
G[0]=room.MS[0]
R_={0:rect([P(sx*1.74,-1.02,2.63+sz*1.34) for sx in(-1,1) for sz in(-1,1)])}
for n,(w,h,b,z0) in {1:(5.3,3.1,.1,1.05),2:(6.0,3.45,.07,1.15),3:(8.0,3.45,.09,1.1),4:(8.0,3.45,.09,1.1)}.items():
    z=z0+h/2;y=0;G[0]=room.MS[n]
    if n>2:y=-(18-math.sqrt(18*18-(w/2)**2))*0
    R_[n]=rect([P(sx*(w/2-b),y,z+.03+sz*(h/2-b-.03)) for sx in(-1,1) for sz in(-1,1)])
a=R(-16);Q=[P(5.35+math.cos(a)*sx*.95,-.55+math.sin(a)*sx*.95,3.25+.03+sz*1.70) for sx in(-1,1) for sz in(-1,1)];R_['m2']=rect(Q)
# borde de arriba de cada monitor respecto del 1, donde se renderizó la cámara
Y=[]
for n in range(5):G[0]=room.MS[n];Y.append(P(0,.1 if n else -.6,[4.4,4.15,4.6,4.55,4.55][n])[1])
R_['top']=[round(y-Y[1],2) for y in Y]
t=open(D+'/../sprites.js').read();S=json.loads(re.search(r'const SPR=(\{.*?\})[,;]\s*(?:ICN|const|\n)',t,re.S).group(1)) if 0 else None
i=t.index('"mon":');d=json.JSONDecoder().raw_decode(t[i+6:])[0];q=d['4']['d'];im=np.array(Image.open(D+'/../../img/s-mon.webp').convert('RGBA')).astype(int)
x0=1784;A=im[420:620,x0:1892];m=(A[...,2]>A[...,0]+45)&(A[...,3]>200);cols=np.where(m.sum(0)>60)[0];l,r=cols[0]+1,cols[-1]-1
def ed(x):ys=np.where(m[:,x])[0];return ys[0],ys[-1]
U=lambda X,Y:[round(q[0]+(X+x0-q[4])*q[2]/q[6],2),round(q[1]+(Y+420-q[5])*q[3]/q[7],2)]
(a1,b1),(a2,b2)=ed(l+2),ed(r-2);C=[U(l,a1),U(r,a2),U(r,b2),U(l,b1)];X=[p[0] for p in C];Y=[p[1] for p in C];x,y,w,h=min(X),min(Y),max(X)-min(X),max(Y)-min(Y)
S2=dict(x=x,y=y,w=round(w,2),h=round(h,2),clip='polygon('+','.join(f'{(p[0]-x)/w*100:.1f}% {(p[1]-y)/h*100:.1f}%' for p in C)+')')
print(R_,S2);open(D+'/../screens.js','w').write('// Generado por src/3d/pant.py: pantallas en la vista del cuarto y segundo monitor del escritorio\nconst RSC='+json.dumps(R_,separators=(',',':'))+',SC2='+json.dumps(S2,separators=(',',':'))+';\n')
