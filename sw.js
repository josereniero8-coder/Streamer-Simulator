const V="streamer-e0937468",F=["./","manifest.webmanifest","rubik.woff2","icon-180.png","icon-192.png","icon-512.png"];
addEventListener("install",e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>skipWaiting())));
addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith("streamer-")&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener("fetch",e=>{if(e.request.method!=="GET"||!e.request.url.startsWith(registration.scope))return;const nav=e.request.mode==="navigate",key=nav?"./":e.request;
e.respondWith(nav?fetch(e.request.url,{cache:"no-cache"}).then(r=>{if(r.ok){const c=r.clone();e.waitUntil(caches.open(V).then(x=>x.put("./",c)))}return r}).catch(()=>caches.match(key)):caches.match(key).then(r=>r||fetch(e.request)))});
