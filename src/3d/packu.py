# cambia solo algunos retratos de la tienda dentro de img/i-*.webp : python packu.py carpeta pieza ...
import sys,re,os
import numpy as np
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__));O=os.path.join(D,'../../img');T=264
for f in sys.argv[2:]:
    k,i=re.match(r'([a-z]+)(\d)',f).groups();i=int(i);s=Image.open(f'{O}/i-{k}.webp').convert('RGBA');a=np.asarray(Image.open(f'{sys.argv[1]}/{f}.png').convert('RGBA')).astype(float);S=a.shape[0];y,x=np.mgrid[0:S,0:S];e=np.clip(np.minimum(np.minimum(x,S-1-x),np.minimum(y,S-1-y))/(S*.11),0,1);dark=(a[...,:3].max(2)<12)&(a[...,3]<200);A=a[...,3];a[...,3]=np.where(dark,np.clip(A-7,0,255)*e*e*(3-2*e),A);im=Image.fromarray(a.astype('uint8')).resize((T,T),Image.LANCZOS)
    s.paste((0,0,0,0),(i*T,0,i*T+T,T));s.paste(im,(i*T,0));print(k,i,im.getchannel('A').point(lambda v:255 if v>215 else 0).getbbox());s.save(f'{O}/i-{k}.webp',quality=84,alpha_quality=80,method=6)
