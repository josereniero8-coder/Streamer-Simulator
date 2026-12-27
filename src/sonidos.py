# uso: python sonidos.py carpeta_de_wav salida.bin   -> todos los sonidos grabados en un solo archivo (largo del índice, índice JSON, mp3 seguidos)
# Grabaciones CC0 de Freesound tomadas del conjunto FSD50K; el número es el id de cada una en freesound.org (autores en README.md)
import sys,json,struct,subprocess,os,tempfile
import numpy as np
D,SAL=sys.argv[1:3];SR=44100
def lee(i):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{i}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').copy()
def filtro(x,lo=0,hi=0):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=np.ones_like(f)
    if lo:g*=1/np.sqrt(1+(lo/np.maximum(f,1))**6)
    if hi:g*=1/np.sqrt(1+(f/hi)**6)
    return np.fft.irfft(F*g,len(x)).astype('f4')
def env(x,n=220):return np.sqrt(np.convolve(x*x,np.ones(n)/n,'same'))
def golpes(x,k,sep=.25,um=.25):
    """momentos donde arranca cada golpe, los k más fuertes en orden"""
    e=env(x);d=np.maximum(0,e[441:]-e[:-441]);L=[];d=d.copy();m=d.max()
    while len(L)<k and d.max()>m*um:i=int(d.argmax());L.append(i);d[max(0,i-int(sep*SR)):i+int(sep*SR)]=0
    return sorted(L)
def corta(x,a,b,fi=.004,fo=.05):
    y=x[max(0,int(a*SR)):int(b*SR)].copy();n,m=int(fi*SR),int(fo*SR);y[:n]*=np.linspace(0,1,n);y[-m:]*=np.linspace(1,0,m)**1.5;return y
def bucle(x,a,b,c=1.0):
    """la cola se funde con el comienzo: se repite sin que se note"""
    n=int(c*SR);y=x[int(a*SR):int(b*SR)].copy();t=np.linspace(0,1,n);h=y[:n]*np.sqrt(t)+y[-n:]*np.sqrt(1-t);y=y[:-n];y[:n]=h;return y
def pico(x,v=.9):return x/max(1e-6,np.abs(x).max())*v
def rms(x,v=.12):y=x/max(1e-6,np.sqrt((x*x).mean()))*v;return y/max(1,np.abs(y).max()/.95)
O={}
x=filtro(lee(366111),70)
for i,g in enumerate(golpes(x,4,.4)):O[f'paso{i}']=pico(corta(x,g/SR-.02,g/SR+.26,fo=.1),.8)
x=filtro(lee(371015),90)
for i,g in enumerate(golpes(x,4,.4)):O[f'baldosa{i}']=pico(corta(x,g/SR-.02,g/SR+.24,fo=.1),.8)
x=filtro(lee(423648),120)
for i,g in enumerate(golpes(x,7,.09)):O[f'tecla{i}']=pico(corta(x,g/SR-.008,g/SR+.085,.002,.03),.8)
x=filtro(lee(249931),150);g=golpes(x,2,.2);O['interr']=pico(corta(x,g[0]/SR-.02,g[0]/SR+.2),.8)
x=filtro(lee(414763),100);g=golpes(x,1);O['boton']=pico(corta(x,g[0]/SR-.01,g[0]/SR+.12),.8)
x=filtro(lee(333575),200);g=golpes(x,1);O['clic']=pico(corta(x,g[0]/SR-.008,g[0]/SR+.1),.8)
x=filtro(lee(237403),60);O['puerta']=pico(corta(x,.4,1.35,.02,.25),.85);O['cierra']=pico(corta(x,3.8,4.7,.02,.3),.9)
O['llaves']=pico(corta(filtro(lee(266441),250),0,1.7,.02,.3),.6)
O['cajon']=pico(corta(filtro(lee(364106),70),0,1.0,.02,.2),.8)
O['silla']=pico(corta(filtro(lee(151892),60),.3,2.1,.05,.4),.75)
x=filtro(lee(334214),80);O['caja']=pico(corta(x,1.4,3.6,.03,.5),.85)
x=filtro(lee(209578),120);O['cobro']=pico(corta(x,0,1.7,.004,.8),.7)
x=filtro(lee(397434),90);O['publico']=pico(corta(x,.6,4.6,.25,2.2),.75)
x=filtro(lee(138111),150);O['aplauso']=pico(corta(x,.55,3.6,.03,1.6),.7)
# ambientes
x=filtro(lee(269744),60,6000);O['pc']=rms(bucle(x,.3,5.2,.8),.14)
a=filtro(lee(207120),1200);b=filtro(lee(394913),50,1400);O['dia']=rms(bucle(a,.5,15.5,1.5),.06);O['calle']=rms(bucle(b,.3,14.8,1.2),.09)
O['noche']=rms(bucle(filtro(lee(202749),300),.5,15.5,1.5),.05)
O['nevera']=rms(bucle(filtro(lee(413566),45,2500),.5,8.5,1.0),.1)
O['reloj']=pico(filtro(lee(256544),500),.5)
idx={};dat=b''
for k,x in O.items():
    lazo=k in('pc','dia','calle','noche','nevera','reloj');z=np.concatenate([x[-2400:],x,x[:2400]]) if lazo else x
    with tempfile.NamedTemporaryFile(suffix='.mp3') as t:
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','64k' if lazo else '72k',t.name],input=z.astype('f4').tobytes(),check=True);m=open(t.name,'rb').read()
    # l: largo del bucle en segundos; el margen a cada lado tapa el silencio que agrega el mp3
    idx[k]=[len(dat),len(m)]+([round(len(x)/SR,5)] if lazo else []);dat+=m
j=json.dumps(idx,separators=(',',':')).encode();open(SAL,'wb').write(struct.pack('<I',len(j))+j+dat);print(len(O),'sonidos',(len(j)+len(dat))//1024,'KB');
for k,x in O.items():print(k,round(len(x)/SR,2),end='; ')
