# uso: python packm.py carpeta   -> ../../img/g-*.webp y b-*.webp (minijuegos)
import sys,os,glob
from PIL import Image
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../img');P=sys.argv[1];n=0
bb=lambda i:i.getchannel('A').point(lambda v:255 if v>5 else 0).getbbox();T=('kart','piloto','piloto2')
kb=[bb(Image.open(f'{P}/{n}.png').convert('RGBA')) for n in T if os.path.exists(f'{P}/{n}.png')] # kart y piloto comparten recorte
kb=(min(b[0] for b in kb),min(b[1] for b in kb),max(b[2] for b in kb),max(b[3] for b in kb))
for f in glob.glob(P+'/*.png'):
    b=os.path.basename(f)[:-4]
    if b[:2]=='b-':Image.open(f).convert('RGB').save(f'{O}/{b}.webp',quality=78,method=6)
    else:
        im=Image.open(f).convert('RGBA');im=im.crop(kb if b in T else bb(im));im.save(f'{O}/g-{b}.webp',quality=82,alpha_quality=85,method=6)
    n+=1
F=glob.glob(O+'/[gb]-*.webp');print(n,sum(map(os.path.getsize,F))//1024,'KB')
