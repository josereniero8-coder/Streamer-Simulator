# uso: python packp.py carpeta_personas carpeta_cuartos   -> ../../img/c-*, r-*, w-*.webp y ../people.js
import sys,os,json,glob
import numpy as np
from PIL import Image
P,Rm=sys.argv[1:3];D=os.path.dirname(os.path.abspath(__file__));O=os.path.join(D,'../../img');CAP={};RM={}
def save(im,n,q=84,aq=85):im.save(f'{O}/{n}.webp',quality=q,alpha_quality=aq,method=6)
def rd(n,d=P):
    f=f'{d}/{n}.png';return Image.open(f).convert('RGBA') if os.path.exists(f) else None
def bb(im,t=3):return im.getchannel('A').point(lambda v:255 if v>t else 0).getbbox()
def put(n,im,q=84):
    k=im.width/100;b=bb(im)
    if not b:return
    save(im.crop(b),'c-'+n,q);CAP[n]=[round(b[0]/k,2),round(b[1]/k-10,2),round((b[2]-b[0])/k,2),round((b[3]-b[1])/k,2)]
def strip(n,L,box):
    """varios gestos en una tira; art.js funde el borde de cada uno con el rostro base"""
    k=L[0].width/100;b=[round(v) for v in(box[0]*k,(box[1]+10)*k,box[2]*k,(box[3]+10)*k)];w,h=b[2]-b[0],b[3]-b[1];s=Image.new('RGBA',(w*len(L),h))
    for i,x in enumerate(L):
        x=x.crop(b)
        s.paste(x,(i*w,0))
    save(s,'c-'+n,86);CAP[n]=[box[0],box[1],box[2]-box[0],box[3]-box[1]]
for f in'01':
    put('h'+f,rd('h'+f),88);strip('e'+f,[rd(f'e{f}{i}') for i in range(1,6)],(26,31,74,55));strip('o'+f,[rd(f'o{f}{i}') for i in range(6)],(26,31,74,55));strip('m'+f,[rd(f'm{f}{c}') for c in'stabchjo'],(27,47,73,84));put('b'+f,rd('b'+f));put('v'+f+'1',rd(f'v{f}1'));put('v'+f+'2',rd(f'v{f}2'))
for i in range(8):
    put(f'p{i}',rd(f'p{i}'),82);s=rd(f's{i}');b=bb(s,6)
    if b:k=s.width/100;save(s.crop(b),f'c-s{i}',40,70);CAP[f's{i}']=[round(b[0]/k,2),round(b[1]/k-10,2),round((b[2]-b[0])/k,2),round((b[3]-b[1])/k,2)]
for n in[*(f't{i}_{c}' for i in range(6) for c in'xt'),'c3_x','c3_t','n1','n2','n3','g1','g2','g3','g4','a1','a2','a3','k0','k1','k2','k3']:
    im=rd(n)
    if im and bb(im):put(n,im,82)
# cuartos: 'r' habitación (360x200 unidades) y 'w' fondo de webcam (100x100)
for f in sorted(glob.glob(Rm+'/*.png')):
    n=os.path.basename(f)[:-4]
    if n.endswith('_m'):continue
    im=Image.open(f).convert('RGBA');U=360 if n[0]=='r' else 100;k=im.width/U
    if 'pat' in n: # dibujo de pared: solo lo que oscurece respecto de la pared lisa
        if n[-1]=='1':continue
        g=lambda q:np.array(Image.open(q).convert('L')).astype(float);a=(1-np.clip(g(f)/np.maximum(g(f[:-5]+'1.png'),1),0,1))*255;z=np.zeros_like(a);q=Image.fromarray(np.dstack([z,z,z,a]).astype('uint8'),'RGBA')
        if U==360:q=q.resize((720,400),Image.LANCZOS)
        save(q,n,50,60);continue
    if 'base' in n:
        save(im.convert('RGB'),n,80);m=np.array(Image.open(f[:-4]+'_m.png').convert('L').resize(im.size)).astype(float);a=np.array(im);a[...,3]=m.clip(0,255);a[...,:3]=np.minimum(a[...,:3]*(1.22 if U==360 else 1.06),255).astype('uint8');save(Image.fromarray(a),n+'t',72,60);continue
    a=np.array(im).astype(float);h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];sh=a[...,3]<250;a[...,3]=np.where(sh,np.clip(a[...,3]-9,0,255)*1.03,a[...,3]);im=Image.fromarray(a.clip(0,255).astype('uint8'));b=bb(im,5)
    if not b:continue
    # las sombras se apagan antes del borde de la zona renderizada
    a=np.array(im).astype(float);d=np.minimum(np.minimum(x-b[0],b[2]-1-x) if b[0]>0 and b[2]<w else np.where(b[0]>0,x-b[0],np.where(b[2]<w,b[2]-1-x,99)),y-b[1] if b[1]>0 else 99)/(.02*w);a[...,3]=np.where(sh,a[...,3]*d.clip(0,1),a[...,3]);im=Image.fromarray(a.clip(0,255).astype('uint8'))
    save(im.crop(b),n,82);RM[n]=[round(v/k,2) for v in(b[0],b[1],b[2]-b[0],b[3]-b[1])]
open(D+'/../people.js','w').write('// Generado por src/3d/packp.py: posición de cada capa de los personajes (100x120) y de los cuartos\nconst CAP='+json.dumps(CAP,separators=(',',':'))+',RM='+json.dumps(RM,separators=(',',':'))+';\n')
F=glob.glob(O+'/[crw]-*.webp');print(len(F),'capas',sum(map(os.path.getsize,F))//1024,'KB; faltan',[n for n in('h0','e0','p1','t5_t','a3') if n not in CAP])
