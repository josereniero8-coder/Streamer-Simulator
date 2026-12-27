# uso: python cesped.py salida  -> t-cesped.webp: pasto visto de cerca que se repite; solo multiplica la luz ya pintada, por eso su promedio es gris medio
import sys,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFilter
N=1024;q=random.Random(3);im=Image.new('RGB',(N,N),(62,66,50));d=ImageDraw.Draw(im)
for i in range(30000):
    f=i/30000;x,y=q.uniform(0,N),q.uniform(0,N);a=q.gauss(-math.pi/2,.75);L=q.uniform(16,46);w=q.uniform(2,4.6);b=60+120*f*q.uniform(.7,1.15);t=q.random();c=(b*(.92+.28*t*t),b*(1.0+.05*t),b*(.62+.1*q.random()))
    if q.random()<.025:c=(b*1.25,b*1.12,b*.7)
    k=q.uniform(-.5,.5);P=[(x,y),(x+math.cos(a)*L*.55,y+math.sin(a)*L*.55),(x+math.cos(a+k)*L,y+math.sin(a+k)*L)];nx,ny=-math.sin(a)*w/2,math.cos(a)*w/2
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if -60<x+ox<N+60 and -60<y+oy<N+60:d.polygon([(P[0][0]+nx+ox,P[0][1]+ny+oy),(P[1][0]+nx*.8+ox,P[1][1]+ny*.8+oy),(P[2][0]+ox,P[2][1]+oy),(P[1][0]-nx*.8+ox,P[1][1]-ny*.8+oy),(P[0][0]-nx+ox,P[0][1]-ny+oy)],fill=tuple(int(v) for v in c))
a=np.asarray(im).astype(float)/255;a=a/a.mean((0,1))*.5;im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((512,512),Image.LANCZOS);im.save(sys.argv[1]+'/t-cesped.webp',quality=80,method=6)
