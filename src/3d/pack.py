# uso: python pack.py carpeta_iconos carpeta_escena   -> ../../img/*.webp y ../sprites.js
import sys,json,os,glob
from PIL import Image,ImageChops as C
ic,sc=sys.argv[1:3];K=3;D=os.path.dirname(os.path.abspath(__file__));O=os.path.join(D,'../../img');os.makedirs(O,exist_ok=True)
import numpy as np
N=dict(cpu=5,gpu=5,ram=4,mobo=3,ssd=4,psu=4,cool=4,case=4,mon=5,kb=4,mouse=4,head=4,mic=4,cam=4,light=4,deck=3,net=4,chair=4,desk=4,led=3,neon=3,wall=4,rug=3,plant=3,pet=3,home=5,dec=3)
AL=dict(cpu=[1,2,3],gpu=[1,2,3,4],kb=[1,2,3],mouse=[1,2,3],head=[1,2,3],mic=[1,2,3],cam=[1,2,3])
def fade(a,m): # apaga la sombra hacia el borde del recorte
    h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];f=np.ones((h,w))
    for d,q in((x,m[0]),(y,m[1]),(w-1-x,m[2]),(h-1-y,m[3])):
        if q>0:t=np.clip(d/(q*K*.92),0,1);f*=t*t*(3-2*t)
    return f
def save(im,n,q=84,aq=80):im.save(f'{O}/{n}.webp',quality=q,alpha_quality=aq,method=6)
T=264;IC={}
for k,n in N.items():
    L=[f'{k}{i}' for i in range(n)]+[f'{k}{i}b' for i in AL.get(k,[])];s=Image.new('RGBA',(T*len(L),T));IC[k]=[n,AL.get(k,[0])[0],[]]
    for i,f in enumerate(L):
        a=np.asarray(Image.open(f'{ic}/{f}.png').convert('RGBA')).astype(float);y,x=np.mgrid[0:a.shape[0],0:a.shape[1]];S=a.shape[0];e=np.minimum(np.minimum(x,S-1-x),np.minimum(y,S-1-y))/(S*.11);e=np.clip(e,0,1);dark=(a[...,:3].max(2)<12)&(a[...,3]<200);A=a[...,3];A=np.where(dark,np.clip(A-7,0,255)*e*e*(3-2*e),A);a[...,3]=A;im=Image.fromarray(a.astype('uint8')).resize((T,T),Image.LANCZOS);s.paste(im,(i*T,0));IC[k][2].append(im.getchannel('A').point(lambda v:255 if v>215 else 0).getbbox())
    save(s,'i-'+k)
SP={};X={}
for k in('case','mon','kb','mouse','head','mic','cam','light','deck','plant','pet','wall','neon','win','plq'):
    P=[]
    for f in sorted(glob.glob(f'{sc}/{k}[0-9]*.json')):
        n=os.path.basename(f)[:-5];J=json.load(open(f));E=[]
        for g in('d','g'):
            if g not in J:continue
            a=np.asarray(Image.open(f'{sc}/{n}{"" if g=="d" else "_g"}.png').convert('RGBA')).astype(float)
            if g=='d':
                f_=fade(a,J['fd']);sh=a[...,3]<250;a[...,3]=np.where(sh,np.clip(a[...,3]-4,0,255)*f_,a[...,3])
            else:
                L=a[...,:3].max(2);L=np.clip(L-5,0,255)*255/250;q=a[...,:3]*255/np.maximum(a[...,:3].max(2),1)[...,None];a=np.dstack([q,L*fade(a,J['fg'])])
            im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA');b=im.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox()
            if not b or(g=='g' and im.getchannel('A').getextrema()[1]<30):continue
            half=2 if g=='g' and k in('neon','light') else 1;im=im.crop(b);w=im.size
            if half>1:im=im.resize((max(1,w[0]//half),max(1,w[1]//half)),Image.LANCZOS)
            E.append((g,im,J[g][0]+b[0]/K,J[g][1]+b[1]/K,w[0]/K,w[1]/K))
        P.append((n[len(k):],J,E))
    W=0;H=0;Y=0;pos=[];x=y=h=0
    for n,J,E in P:
        for e in E:
            w_,h_=e[1].size
            if x+w_>2000:x=0;y+=h+2;h=0
            pos.append((n,e,x,y));x+=w_+2;h=max(h,h_);W=max(W,x)
    H=y+h;s=Image.new('RGBA',(W,H));SP[k]={'s':[W,H]}
    for n,e,x,y in pos:s.paste(e[1],(x,y));SP[k].setdefault(n,{})[e[0]]=[round(e[2],1),round(e[3],1),round(e[4],1),round(e[5],1),x,y,*e[1].size]
    for n,J,E in P:
        for q in('fans','scr','top','foot'):
            if q in J:SP[k][n][q]=J[q]
    save(s,'s-'+k,86,85)
J=json.load(open(f'{sc}/desk0.json'));ln=int(J['line']*K);SP['line']=round(ln/K,2)
s=Image.new('RGB',(1440,(600-ln)*4))
for i in range(4):s.paste(Image.open(f'{sc}/desk{i}.png').convert('RGB').crop((0,ln,1440,600)),(0,i*(600-ln)))
s.save(f'{O}/s-desk.webp',quality=80,method=6)
G=[np.asarray(Image.open(f'{sc}/pat{i}.png').convert('L').crop((0,0,1440,ln))).astype(float) for i in range(5)];ref=np.percentile(G[1],97)
for i,g in enumerate(G):
    a=(1-np.clip(g/ref,0,1))*255;z=np.zeros_like(a);Image.fromarray(np.dstack([z,z,z,a]).astype('uint8'),'RGBA').resize((960,round(ln*2/3)),Image.LANCZOS).save(f'{O}/w{i}.webp',quality=50,alpha_quality=62,method=6)
s=Image.new('RGB',(240*4,138*5))
for h in range(5):
    for p in range(4):s.paste(Image.open(f'{sc}/view{h}{p}.png').convert('RGB'),(p*240,h*138))
s.save(f'{O}/views.webp',quality=78,method=6)
s=Image.new('RGBA',(450,150))
for i in range(3):s.paste(Image.open(f'{sc}/blade{i}.png').convert('RGBA'),(i*150,0))
for i in range(3):save(s.crop((i*150,0,i*150+150,150)),f'blade{i}')
Image.fromarray(np.roll(np.asarray(Image.open(f'{sc}/shelf.png').convert('RGB')),-96,0)).save(f'{O}/shelf.webp',quality=82,method=6)
for i in range(5):Image.open(f'{sc}/shop{i}.png').convert('RGB').save(f'{O}/shop{i}.webp',quality=80,method=6)
F=sorted(os.path.basename(f) for f in glob.glob(O+'/*.webp'));open(D+'/../sprites.js','w').write('// Generado por src/3d/pack.py: posición de cada pieza renderizada dentro de su hoja\nconst SPR='+json.dumps(SP,separators=(',',':'))+',ICN='+json.dumps(IC,separators=(',',':'))+',IMGS='+json.dumps(F,separators=(',',':'))+';\n')
print(len(F),'hojas',sum(os.path.getsize(f'{O}/{f}') for f in F)//1024,'KB');print(sorted((os.path.getsize(f'{O}/{f}')//1024,f) for f in F)[-14:])
