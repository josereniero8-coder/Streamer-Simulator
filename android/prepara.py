# Copia el juego ya compilado (la raíz del repositorio) a los archivos de la app, sin lo que solo sirve en la web
import os,re,shutil
D=os.path.dirname(os.path.abspath(__file__));O=os.path.dirname(D);A=D+'/app/src/main/assets'
shutil.rmtree(A,ignore_errors=True);os.makedirs(A)
for d in('3d','img','lib','lang'):shutil.copytree(f'{O}/{d}',f'{A}/{d}',ignore=lambda p,n:[f for f in n if f.endswith('.py') or f=='__pycache__'])
for f in('fredoka.woff2','caveat.woff2','icon-180.png','icon-192.png'):shutil.copy(f'{O}/{f}',A)
s=open(O+'/index.html').read()
def quita(p,r,m=1):
    global s;s,n=re.subn(p,r,s);assert n>=m,p
quita(r'<link rel="(manifest|apple-touch-startup-image)"[^>]*>','')
quita(r'if\("serviceWorker"in navigator&&location\.protocol!=="file:"\)navigator\.serviceWorker\.register\("sw\.js"\)\.catch\(\(\)=>\{\}\);','')
quita(r'<script>window\.VER=','<script>window.APK=1;window.VER=')
open(A+'/index.html','w').write(s)
print(sum(os.path.getsize(os.path.join(r,f)) for r,_,l in os.walk(A) for f in l)>>20,'MB')
