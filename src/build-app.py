# Genera la app en la raíz del repositorio (pantalla completa, icono, sin internet)
import hashlib,os
D=os.path.dirname(os.path.abspath(__file__)); O=os.path.dirname(D)
s=open(D+'/index.html').read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r('user-scalable=no">','user-scalable=no,viewport-fit=cover">')
r('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&display=swap">','''<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Streamer"><meta name="theme-color" content="#16339a">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png?v=14"><link rel="icon" href="icon-192.png?v=14">
'''+''.join(f'<link rel="apple-touch-startup-image" media="(device-width:{w}px) and (device-height:{h}px) and (-webkit-device-pixel-ratio:{d}) and (orientation:portrait)" href="inicio/{w}x{h}@{d}.png">' for w,h,d in[(402,874,3),(440,956,3),(420,912,3),(393,852,3),(430,932,3),(390,844,3),(428,926,3),(375,812,3),(414,896,3),(414,896,2),(375,667,2)])+'''
<style>@font-face{font-family:Rubik;font-weight:300 900;font-display:swap;src:url(rubik.woff2) format("woff2")}</style>''')
r('</head>','''<style>.tb{padding-top:max(7px,calc(env(safe-area-inset-top) + 8px))!important}#lt{padding-top:max(6px,calc(env(safe-area-inset-top) + 8px))!important}
html,body,#app{height:var(--H,100%)}
/* iOS difumina los bordes con el color del fondo y de las franjas fijas: deben coincidir con el juego */
html,body{background:#d32632}#bt,#bb{position:fixed;left:0;right:0;pointer-events:none;z-index:1}#bt{top:0;height:env(safe-area-inset-top);background:#d32632}#bb{top:calc(var(--H,100%) - env(safe-area-inset-bottom)*.2);height:calc(env(safe-area-inset-bottom)*.2);background:#fff}
/* en iPhone como app, el difuminado del sistema baja unos 38 px más que la zona segura: ningún texto ahí */
.ios{--T:calc(env(safe-area-inset-top) + 38px)}.ios .tb{padding-top:var(--T)!important;padding-bottom:9px}.ios #lt{padding-top:calc(var(--T) - 4px)!important}.ios #modal{padding-top:var(--T);padding-bottom:max(18px,env(safe-area-inset-bottom))}.ios #modal .box{max-height:100%}.ios #alert{top:calc(var(--T) + 48px)}.ios #toasts{top:calc(var(--T) + 72px)}
html:has(#live.on,#mini.full,#party.on),html:has(#live.on,#mini.full,#party.on) body,html:has(#live.on,#mini.full,#party.on) :is(#bt,#bb){background:#173a6b}.ios #mini.full,.ios #party{padding-top:var(--T)}#modal{bottom:auto;height:var(--H,100%)}
#stats{padding-bottom:max(10px,calc(env(safe-area-inset-bottom) - 8px))}.acts4{padding-bottom:max(12px,calc(env(safe-area-inset-bottom) - 6px))}</style>
<script>window.VER="14";
// iPhone como app: iOS informa una altura menor que la pantalla y dejaba una franja vacía abajo
if(navigator.standalone===true||/iPhone/.test(navigator.userAgent)&&matchMedia("(display-mode:standalone)").matches){document.documentElement.classList.add("ios");const alto=()=>{const v=innerWidth<innerHeight,a=Math.max(screen.width,screen.height),b=Math.min(screen.width,screen.height);document.documentElement.style.setProperty("--H",(v?a:b)+"px")};alto();for(const e of["resize","orientationchange","pageshow"])addEventListener(e,alto)}
</script></head>''')
r('</body></html>','<div id="bt"></div><div id="bb"></div><script>new MutationObserver(()=>document.querySelector("meta[name=theme-color]").content=document.querySelector("#live").classList.contains("on")?"#173a6b":"#d32632").observe(document.querySelector("#live"),{attributes:true,attributeFilter:["class"]});if("serviceWorker"in navigator&&location.protocol!=="file:")navigator.serviceWorker.register("sw.js").catch(()=>{});navigator.storage?.persist?.()</script></body></html>')
open(O+'/index.html','w').write(s)
open(O+'/manifest.webmanifest','w').write('{"name":"Simulador de Streamer","short_name":"Streamer","lang":"es","id":"./","start_url":"./","scope":"./","display":"standalone","orientation":"portrait","background_color":"#16339a","theme_color":"#d32632","icons":[{"src":"icon-192.png?v=14","sizes":"192x192","type":"image/png"},{"src":"icon-512.png?v=14","sizes":"512x512","type":"image/png"},{"src":"icon-512.png?v=14","sizes":"512x512","type":"image/png","purpose":"maskable"}]}')
I=sorted(f for f in os.listdir(O+'/img') if f.endswith('.webp'))
h=hashlib.md5(s.encode())
for f in I:h.update(open(O+'/img/'+f,'rb').read())
v=h.hexdigest()[:8]
open(O+'/sw.js','w').write('''const V="streamer-%s",F=["./","manifest.webmanifest","rubik.woff2","icon-180.png","icon-192.png","icon-512.png",%s];
addEventListener("install",e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>skipWaiting())));
addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith("streamer-")&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener("fetch",e=>{if(e.request.method!=="GET"||!e.request.url.startsWith(registration.scope))return;const nav=e.request.mode==="navigate",key=nav?"./":e.request;
e.respondWith(nav?fetch(e.request.url,{cache:"no-cache"}).then(r=>{if(r.ok){const c=r.clone();e.waitUntil(caches.open(V).then(x=>x.put("./",c)))}return r}).catch(()=>caches.match(key)):caches.match(key).then(r=>r||fetch(e.request)))});
'''%(v,','.join('"img/%s"'%f for f in I)))
