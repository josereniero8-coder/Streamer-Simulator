# Genera la app en la raíz del repositorio (pantalla completa, icono, sin internet)
import hashlib,os,json
D=os.path.dirname(os.path.abspath(__file__)); O=os.path.dirname(D)
s=open(D+'/index.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r('user-scalable=no">','user-scalable=no,viewport-fit=cover">')
r('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fredoka:wght@300..700&display=swap">','''<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Streamer"><meta name="theme-color" content="#16339a">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png?v=14"><link rel="icon" href="icon-192.png?v=14">
'''+''.join(f'<link rel="apple-touch-startup-image" media="(device-width:{w}px) and (device-height:{h}px) and (-webkit-device-pixel-ratio:{d}) and (orientation:{o})" href="inicio/{w}x{h}@{d}{z}.png?16">' for o,z in(('portrait',''),('landscape','-h')) for w,h,d in[(402,874,3),(440,956,3),(420,912,3),(393,852,3),(430,932,3),(390,844,3),(428,926,3),(375,812,3),(414,896,3),(414,896,2),(375,667,2)])+'''
<style>@font-face{font-family:Fredoka;font-weight:300 700;font-display:swap;src:url(fredoka.woff2) format("woff2")}@font-face{font-family:Caveat;font-weight:600;font-display:swap;src:url(caveat.woff2) format("woff2")}</style>''')
# modelos 3D: cada archivo lleva su huella, así solo se vuelve a bajar lo que cambió
L3=sorted(f for f in os.listdir(O+'/3d') if f.endswith(('.glb','.webp','.json','.bin')))
H3={f:hashlib.md5(open(O+'/3d/'+f,'rb').read()).hexdigest()[:6] for f in L3}
# lo más pesado del cuarto empieza a bajar enseguida, sin esperar al código
r('</title>','</title>'+''.join('<link rel="preload" as="fetch" crossorigin href="3d/%s?%s">'%(f,H3[f]) for f in('pas.glb','c0.glb','calle.glb')))
r('</head><body>','''<style>html:has(#carga),html:has(#carga) body{background:#16339a!important}</style>
<script>window.VER="49";window.VH="@VH@";window.H3=%s;
// iPhone como app: iOS informa mal el alto; el juego usa la pantalla completa
if(navigator.standalone===true||/iPhone/.test(navigator.userAgent)&&matchMedia("(display-mode:standalone)").matches)document.documentElement.classList.add("ios")
</script></head><body>'''%json.dumps(H3,separators=(',',':')))
r('<script src="lib/mundo.js">','<script src="lib/mundo.js?%s">'%hashlib.md5(open(O+'/lib/mundo.js','rb').read()).hexdigest()[:6])
r('''lang/'+LNG+'.js">''','''lang/'+LNG+'.js?'+LH[LNG]+'">''')
LN={l:hashlib.md5(open(O+'/lang/%s.js'%l,'rb').read()).hexdigest()[:6] for l in('en','pt','fr')}
r('var IDIO=','var LH=%s,IDIO='%json.dumps(LN,separators=(',',':')))
r('</body></html>','<script>if("serviceWorker"in navigator&&location.protocol!=="file:")navigator.serviceWorker.register("sw.js").catch(()=>{});navigator.storage?.persist?.();screen.orientation?.lock?.("landscape").catch(()=>{});'
 '/* con el juego ya abierto, guarda los modelos que faltan para jugar sin internet */addEventListener("load",()=>setTimeout(async()=>{if(!navigator.serviceWorker?.controller||navigator.connection?.saveData)return;const c=await caches.open("streamer-3d"),ya=performance.getEntriesByType("resource").map(r=>r.name).join();/* primero lo que ya usa tu cuarto */for(const f of Object.keys(H3).sort((x,y)=>ya.includes("/3d/"+y)-ya.includes("/3d/"+x))){while(document.querySelector("#live.on"))await new Promise(r=>setTimeout(r,3e3));const u="3d/"+f+"?"+H3[f];if(!await c.match(u))try{await fetch(u)}catch{return}await new Promise(r=>setTimeout(r,60))}},2e4))</script></body></html>')
open(O+'/manifest.webmanifest','w').write('{"name":"Simulador de Streamer","short_name":"Streamer","lang":"es","id":"./","start_url":"./","scope":"./","display":"standalone","orientation":"landscape","background_color":"#16339a","theme_color":"#16339a","icons":[{"src":"icon-192.png?v=14","sizes":"192x192","type":"image/png"},{"src":"icon-512.png?v=14","sizes":"512x512","type":"image/png"},{"src":"icon-512.png?v=14","sizes":"512x512","type":"image/png","purpose":"maskable"}]}')
I=sorted(f for f in os.listdir(O+'/img') if f.endswith('.webp'))
h=hashlib.md5(s.encode())
for f in I:h.update(open(O+'/img/'+f,'rb').read())
LB='lib/mundo.js?'+hashlib.md5(open(O+'/lib/mundo.js','rb').read()).hexdigest()[:6]
v=h.hexdigest()[:8]
open(O+'/index.html','w').write(s.replace('@VH@',v)) # la copia sabe su propia huella: así nota si hay una más nueva
open(O+'/sw.js','w').write('''const V="streamer-%s",F=["./","manifest.webmanifest","fredoka.woff2","caveat.woff2","icon-180.png","icon-192.png","icon-512.png","%s",%s],M=%s;
addEventListener("install",e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>skipWaiting())));
addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith("streamer-")&&x!==V&&x!=="streamer-3d").map(x=>caches.delete(x)))).then(()=>caches.open("streamer-3d")).then(async c=>{const ok=new Set(M.map(u=>new URL(u,registration.scope).href));for(const r of await c.keys())if(!ok.has(r.url))await c.delete(r)}).then(()=>clients.claim())));
addEventListener("fetch",e=>{if(e.request.method!=="GET"||!e.request.url.startsWith(registration.scope))return;const nav=e.request.mode==="navigate",key=nav?"./":e.request;
e.respondWith(nav?fetch(e.request.url,{cache:"no-cache"}).then(r=>{if(r.ok){const c=r.clone();e.waitUntil(caches.open(V).then(x=>x.put("./",c)))}return r}).catch(()=>caches.match(key)):caches.match(key).then(r=>r||fetch(e.request).then(r=>{if(r.ok&&e.request.url.includes("/3d/")){const c=r.clone();e.waitUntil(caches.open("streamer-3d").then(x=>x.put(e.request,c)))}return r})))});
'''%(v,LB,','.join(['"lang/%s.js?%s"'%q for q in LN.items()]+['"img/%s"'%f for f in I]),json.dumps(['3d/%s?%s'%q for q in H3.items()],separators=(',',':'))))
