# uso: python sonidos_clima.py ventana.wav trueno.ogg son.bin  -> agrega (o cambia) la lluvia y el trueno en el archivo de sonidos, sin rehacer los demás
# Los dos son CC0 de OpenGameArt (enlaces en README.md)
import sys,json,struct,subprocess,tempfile
import numpy as np
A,B,SAL=sys.argv[1:4];SR=44100
def lee(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').copy()
def filtro(x,lo,hi):F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/np.sqrt(1+(lo/np.maximum(f,1))**6)/np.sqrt(1+(f/hi)**6),len(x)).astype('f4')
def bucle(x,c=1.0):n=int(c*SR);t=np.linspace(0,1,n);h=x[:n]*np.sqrt(t)+x[-n:]*np.sqrt(1-t);y=x[:-n].copy();y[:n]=h;return y
x=bucle(filtro(lee(A),90,9000));x=x/np.sqrt((x*x).mean())*.09;x=np.clip(x,-.95,.95)
# el trueno se filtra para que la lluvia de su grabación casi no se oiga y suene a lo lejos
y=filtro(lee(B)[int(20.9*SR):int(33*SR)],28,900);n=int(.05*SR);m=int(5*SR);y[:n]*=np.linspace(0,1,n);y[-m:]*=np.linspace(1,0,m)**1.5;y=y/np.abs(y).max()*.9
b=open(SAL,'rb').read();k=struct.unpack('<I',b[:4])[0];I=json.loads(b[4:4+k]);D=b[4+k:];S={q:(D[v[0]:v[0]+v[1]],v[2:]) for q,v in I.items()}
for q,z,l in(('lluvia',np.concatenate([x[-2400:],x,x[:2400]]),[round(len(x)/SR,5)]),('trueno',y,[])):
    with tempfile.NamedTemporaryFile(suffix='.mp3') as t:subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k',t.name],input=z.astype('f4').tobytes(),check=True);S[q]=(open(t.name,'rb').read(),l)
idx={};d=b''
for q,(m_,l) in S.items():idx[q]=[len(d),len(m_)]+l;d+=m_
j=json.dumps(idx,separators=(',',':')).encode();open(SAL,'wb').write(struct.pack('<I',len(j))+j+d);print(len(S),'sonidos',(len(j)+len(d))//1024,'KB')
