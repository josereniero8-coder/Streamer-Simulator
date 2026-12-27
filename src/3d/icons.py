# uso: python icons.py carpeta pieza:n[:v] ...   (retrato de catálogo de cada pieza)
from kit import *
import m1,m3
try:import m2
except ImportError:m2=None
F={'case':(lambda n,v:m3.gab(n) if n else m1.case(n,v),26,12),'mon':(m1.monitor,-24,10),'kb':(m3.tecl,-22,46),'mouse':(m3.raton,-38,34),'head':(m3.cascos,-30,10),'mic':(m3.micro,-22,8),'cam':(m3.camar,-30,12),'light':(lambda n,v:m1.light(n,v,1),-20,4),'deck':(m1.deck,-22,38)}
if m2:F.update({**m2.F,'chair':(m3.silla,*m2.F['chair'][1:])})
S=int(os.environ.get('SZ','384'));Q=int(os.environ.get('SPP','72'));out=sys.argv[1]
for it in sys.argv[2:]:
    k,n,*v=it.split(':');n=int(n);v=int(v[0]) if v else 0;f=F[k];name=f'{out}/{k}{n}{"b" if v else ""}.png'
    if os.path.exists(name):continue
    try:
        reset();random.seed(n*7+v);f[0](n,v);P=bounds();z=min(p.z for p in P);h=max((max(p[i] for p in P)-min(p[i] for p in P)) for i in range(3));az,el={('led',2):(28,12),('gpu',0):(-20,14)}.get((k,n),f[1:3]);frame_cam(az,el,pad=1.1)
        if len(f)<4 or f[3]:catcher(z)
        studio(h);setup(S,S,Q);shoot(name);print('OK',it,flush=True)
    except Exception as e:
        import traceback;print('FALLO',it,traceback.format_exc()[-500:],flush=True)
