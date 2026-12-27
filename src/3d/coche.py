# recorta un auto de otra panorámica (Poly Haven, CC0) para que pase por la calle: python coche.py salida.webp
import numpy as np,onnxruntime as ort,sys,os
from PIL import Image,ImageFilter;Image.MAX_IMAGE_PIXELS=None
S=os.environ['TR']+'/';im=Image.open(S+'ph/h/stuttgart_suburbs.jpg').convert('RGB').crop((4080,2030,5220,2570));w,h=im.size
q=ort.InferenceSession(S+'dep/is.onnx');a=np.asarray(im.resize((1024,1024)),np.float32)/255-.5;m=q.run(None,{q.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min());M=Image.fromarray((m*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)
A=np.asarray(M,np.float32)/255;A=np.clip((A-.35)/.4,0,1);r=np.dstack([np.asarray(im),(A*255).astype(np.uint8)]);ys,xs=np.where(A>.5);print(im.size,xs.min(),xs.max(),ys.min(),ys.max());o=Image.fromarray(r).crop((xs.min()-4,ys.min()-4,xs.max()+5,ys.max()+5));o.save(sys.argv[1],quality=88);b=Image.new('RGB',o.size,(200,60,200));b.paste(o,(0,0),o);b.save(sys.argv[1]+'.jpg')
# de costado: se endereza con las dos ruedas (a 200 px por metro), sin patente ni insignias
o=o.convert('RGBA');W_,H_=1020,330;src=[(85,150),(85,288),(685,230),(685,410)];dst=[(178,180),(178,312),(742,180),(742,312)]
B=[];z=[]
for(x,y),(u,v) in zip(src,dst):B+=[[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-y*u,-y*v]];z+=[x,y]
c=np.linalg.solve(np.array(B,float),np.array(z,float))
for(x0,y0,x1,y1),r in(((978,170,1002,226),14),((990,140,1008,170),9),((150,128,172,148),8),((70,208,94,232),6),((668,312,700,340),8)):p=o.crop((x0,y0,x1,y1));o.paste(p.filter(ImageFilter.GaussianBlur(r)),(x0,y0))
o=o.transform((W_,H_),Image.PERSPECTIVE,c.tolist(),Image.BICUBIC);o.save(sys.argv[1],quality=88);b=Image.new('RGB',o.size,(120,120,120));b.paste(o,(0,0),o);b.save(sys.argv[1]+'.jpg')
