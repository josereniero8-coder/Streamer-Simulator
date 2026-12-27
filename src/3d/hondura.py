import numpy as np,onnxruntime as ort,sys,math,os
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
S=os.environ['TR']+'/';P=np.asarray(Image.open(S+'ph/h/urban_street_03.jpg').convert('RGB'));H,W=P.shape[:2]
o=ort.SessionOptions();o.intra_op_num_threads=2;s=ort.InferenceSession(S+'dep/da.onnx',o);C0=float(sys.argv[1]) # azimut central en vueltas
from scipy.ndimage import map_coordinates as mc
N=700;R=[]
for a0 in(-70,-35,0,35,70):
    f=N/2/math.tan(math.radians(50));y,x=np.mgrid[0:N,0:N];X=(x-N/2+.5)/f;Y=-(y-N/2+.5)/f;az=np.arctan2(X,1)+math.radians(a0);el=np.arctan2(Y,np.hypot(X,1));u=((C0+az/2/np.pi)%1)*W;v=(.5-el/np.pi)*H
    im=np.stack([mc(P[...,k],[v,u],order=1,mode='wrap') for k in range(3)],-1).astype(np.float32)/255
    t=((im-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32);d=s.run(None,{s.get_inputs()[0].name:t})[0][0];print(a0,d.shape,d.min(),d.max());R.append(d)
    Image.fromarray((im*255).astype(np.uint8)).save(S+f'dep/p{a0}.jpg');Image.fromarray((d/d.max()*255).astype(np.uint8)).save(S+f'dep/d{a0}.jpg')
np.save(S+'dep/d.npy',np.stack(R))
