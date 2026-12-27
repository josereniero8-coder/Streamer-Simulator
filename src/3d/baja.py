import json,sys,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as P
B=os.environ['PH']+'/' # carpeta de trabajo
def g(url,f=None):
    if f and os.path.exists(f) and os.path.getsize(f):return
    for i in range(4):
        try:
            d=u.urlopen(u.Request(url,headers={'User-Agent':'game-dev'}),timeout=60).read();break
        except Exception as e:
            if i==3:raise
    if f:os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(d)
    return d
def uno(n):
    try:
        k,n,*r=n.split(':');r=r[0] if r else '1k';j=json.loads(g('https://api.polyhaven.com/files/'+n))
        if k=='m':
            q=j['gltf'][r]['gltf'];g(q['url'],B+f'm/{n}/{n}.gltf');[g(v['url'],B+f'm/{n}/{a}') for a,v in q['include'].items()]
        else:
            for a,b in(('Diffuse','d'),('nor_gl','n'),('arm','a')):
                if a in j:g(j[a][r]['jpg']['url'],B+f't/{n}_{b}.jpg')
        return n+' ok'
    except Exception as e:return n+' FALLO '+repr(e)[:90]
for x in P(8).map(uno,sys.argv[1:]):print(x,end='; ')
