// ===== DEL JUEGO AL MUNDO 3D: pantalla horizontal, controles y sincronización =====
const M3=()=>window.MUNDO&&window.MUNDO.listo?window.MUNDO:null;
// RO: tamaño del juego (siempre horizontal) y conversión de toques cuando la pantalla está girada
const RO={on:0,W:0,H:0,pt(x,y){return this.on?[y,this.H-x]:[x,y]},rect(e){const b=e.getBoundingClientRect();return this.on?{left:b.top,top:this.H-b.right,width:b.height,height:b.width}:b}};
function medir(){const ios=document.documentElement.classList.contains('ios'),a=ios?screen.width:innerWidth,b=ios?screen.height:innerHeight,mx=Math.max(a,b),mn=Math.min(a,b),v=innerWidth<innerHeight,w=ios?(v?mn:mx):innerWidth,h=ios?(v?mx:mn):innerHeight;RO.on=v?1:0;RO.W=v?h:w;RO.H=v?w:h;
 const p=document.createElement('div');p.style.cssText='position:fixed;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.append(p);const c=getComputedStyle(p),[t,r,bo,l]=['Top','Right','Bottom','Left'].map(k=>parseFloat(c['padding'+k])||0);p.remove();
 const s=$('#rot').style,q=v?{sl:t+(ios?14:0),sr:Math.max(0,bo-8),st:0,sb:0}:{sl:Math.max(0,l-6),sr:Math.max(0,r-6),st:t,sb:Math.max(0,bo-8)};s.setProperty('--w',RO.W+'px');s.setProperty('--h',RO.H+'px');for(const k in q)s.setProperty('--'+k,q[k]+'px');s.transform=v?`translateX(${w}px) rotate(90deg)`:'translateZ(0)';RO.sl=q.sl;RO.sr=q.sr;
 const M=window.MUNDO;if(M&&GO){M.talla(RO.W,RO.H,DP3);encuadre()}}
// nivel de gráficos: se guarda en el dispositivo, no en la partida
// qué tan potente es el chip gráfico: 0 sencillo, 1 medio, 2 potente. Solo hace falta averiguarlo en Android
const potG=()=>{if(!/Android/.test(navigator.userAgent))return 2;let n='';try{const g=document.createElement('canvas').getContext('webgl'),x=g.getExtension('WEBGL_debug_renderer_info');n=String(g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.RENDERER));g.getExtension('WEBGL_lose_context')?.loseContext()}catch{}
 let m;if(m=/Adreno\D*(\d{3})/i.exec(n))return m[1]>=830||m[1]>=730&&m[1]<800?2:m[1]<616?0:1;
 if(/Immortalis/i.test(n))return 2;if(m=/Mali-G(\d+)/i.exec(n))return m[1]>=700?2:m[1]>=600||m[1]>=68&&m[1]<100?1:0;if(/Mali-/i.test(n))return 0;if(m=/Xclipse\D*(\d+)/i.exec(n))return m[1]>=900?2:1;
 return(navigator.deviceMemory||8)<4||(navigator.hardwareConcurrency||8)<7?0:1};
const POT=potG(),GRN=['Bajos','Medios','Altos','Ultra'],GRDP=[1,1.5,2,2.5],/* hasta dónde puede bajar la resolución */GRMN=[.75,.9,1,1.25],GR0=()=>{const n=+(localStorage.getItem('graf')??-1);return n>=0&&n<4?n:POT};let NGR=GR0();const dpG=()=>Math.min(GRDP[NGR],devicePixelRatio||1);
function grafi(n,solo){NGR=clamp(n|0,0,3);if(!solo)try{localStorage.setItem('graf',NGR)}catch{}DP3=dpG();RIT=ritmo();if(GO&&window.MUNDO){MUNDO.nivel(NGR);MUNDO.talla(RO.W,RO.H,DP3)}}
// l: cuadros medidos, s: cuadros que se saltan, de: cómo iba antes de bajar, pr/esp/su: cuándo probar a subir, mal: veces que no alcanzó, sub: subidas (dos como mucho, para que no ande cambiando)
const ritmo=()=>({l:[],tt:0,sub:0,s:30,de:null,no:0,ok:0,mal:0,pr:0,esp:2e4,su:-1e9,fin:0});let RIT=ritmo();
let MOVB=localStorage.getItem('mov')==='0'?0:1;let GO=0,DP3=dpG(),ES3='',M3p=Promise.resolve();
for(const e of['resize','orientationchange','pageshow'])addEventListener(e,()=>{medir();for(const t of[250,700,1500])setTimeout(medir,t)});
const anchoP=()=>Math.min(390,Math.max(300,RO.W*.42))+RO.sr;
// dónde queda el monitor cuando te sientas: q según lo que tapa la pantalla
// los menús se ven dentro del monitor: la imagen del monitor llena la pantalla y el panel va justo encima
const enMon=t=>!!t&&!!M3()&&t!=='vida'&&t!=='ajus';
const poseP=()=>{const a=Math.max(RO.sl,RO.sr)+6;return{w:(RO.W-a*2)/RO.W*(S.T.mon>2?.885:1),h:.935,x:.5,y:.5}};
function pantallaMon(){ponFon();const c=M3()?.caja(poseP()),s=$('#rot').style;if(!c)return;const e=clamp(c.h/560,.62,1);/* el escritorio se arma a unos 560 px de alto y se reduce al tamaño del monitor */for(const[k,v]of[['x',c.x],['y',c.y],['w',c.w/e],['h',c.h/e]])s.setProperty('--m'+k,v.toFixed(1)+'px');s.setProperty('--me',e.toFixed(4));s.setProperty('--rw',c.w.toFixed(1)+'px');s.setProperty('--rh',c.h.toFixed(1)+'px');FILAS=Math.max(1,Math.floor((c.h/e-64)/92));$('#app').classList.toggle('ancho',c.w/e>900);$('#app').classList.toggle('ultra',c.w/c.h>2.2);s.setProperty('--mr',S.T.mon?'4px':Math.round(c.h/e*.045)+'px')}
function encuadre(){const M=M3();if(!M)return;if(M.sentado){M.sentar(poseP(),.01);pantallaMon()}M.corre(MEN?-RO.W*.2:tab&&!M.sentado?anchoP()/2:0)}
// ---- lo que se ve: las compras esperan en su caja hasta que las abres
const visto3=()=>{const T={...S.T},V={...S.V};let pan=S.pan;for(const b of S.nb||[]){T[b.k]=b.n;if(b.k==='wall')pan=b.q|0;if(b.v)V[b.k]=1;else delete V[b.k]}return{T,V,pan}};
// tu equipo de siempre llega en las cajas de la mudanza: cada caja trae estas piezas
const KIT={mon:{n:'Monitor',p:['mon'],s:1.22},pc:{n:'PC',p:['case'],s:1.2},per:{n:'Teclado y mouse',p:['kb','mouse'],s:.8},aud:{n:'Micrófono y cámara',p:['mic','head','cam'],s:.88},sil:{n:'Silla',p:['chair'],s:1.42}},KITK=['sil','pc','mon','per','aud'],TAMC={chair:1.42,desk:1.5,case:1.2,mon:1.22,light:1.2,rug:1.2,plant:1.1};
const pendC=()=>!S.name?[]:[...S.emp.map(k=>({id:'k-'+k,n:KIT[k].n,s:KIT[k].s})),...(S.nb||[]).map(b=>({id:'c-'+b.k,n:C[b.k].n,s:TAMC[b.k]||.86}))];
const clima=()=>S.name?window.MUNDO?.climaDe?.(S.m|0,phase())|0:0;
const estado=()=>{const{T,V,pan}=visto3();return{T,V,pan,home:0,fase:phase(),cl:clima(),pared:S.dec.wall?WALLC[S.dec.wall]:null,pat:S.dec.pat|0,led:T.led?LEDC[S.dec.led|0]||'#ff3d9a':null,arco:T.led&&!LEDC[S.dec.led|0]?1:0,plq:plqs(),tro:S.tro.length,cajas:pendC(),falta:S.name?S.emp.flatMap(k=>KIT[k].p):[],pos:S.pos,look:{skin:S.look.skin,hair:S.look.hair,hood:S.look.hood,style:S.look.style|0,f:faceOf(S.look),top:S.look.top|0,gl:S.look.gl|0,ne:S.look.ne|0,bd:S.look.bd|0}}};
function mundo(){const M=window.MUNDO;if(!GO||!M)return;M.luzC(S.corte&&!MEN?[0,0,0]:S.lz);M.cortina(S.cort);const e=estado(),k=JSON.stringify(e);if(k===ES3)return M3p;ES3=k;return M3p=M.casa(e).then(()=>{if(ES3===k&&GO<2){GO=2;encuadre()}}).catch(x=>{console.warn(x);ES3='';})}
async function arranca(){if(!window.MUNDO)return;try{await MUNDO.init($('#mundo'),{calma:CALM,nivel:NGR,cerca:c=>{const b=$('#uso');b.hidden=!c;b.textContent=c?c.n:'';$('#mira').classList.toggle('on',!!c)},edita:()=>edUI(),cuelga:(id,q)=>{S.pos={...S.pos,[id]:q};save()},apunta:id=>{const b=$('#nav [data-a=toma]');if(b)b.hidden=!id},perdido:()=>{if(NGR>1){grafi(NGR-1);toast('Bajé los gráficos porque al teléfono le faltó memoria')}}});GO=1;MUNDO.mueve(MOVB);MUNDO.trueno=(v,t)=>toca('trueno',{v:.5+v*.6,r:azar(.85,1.08),t,o:gA});MUNDO.talla(RO.W,RO.H,DP3);$('#app').classList.add('m3');await mundo();for(let i=0;i<3&&!MUNDO.listo;i++)await mundo();if(MEN)menu();else if(S.name)hud()}catch(e){console.warn('sin 3D',e);GO=0;$('#app').classList.remove('m3')}}
// ---- menú de inicio, con tu cuarto de fondo. MEN: 0 jugando, 1 menú, 2 ajustes
let MEN=0;const VERS=()=>'v0.'+(window.VER||'0'),carga0=()=>{try{const d=JSON.parse(localStorage.getItem(KEY));if(d?.v===1||d?.v===2){load(d);return true}}catch{}return false};
function menu(){MEN=1;$('#app').classList.add('men');$('#menu').classList.add('on');const M=M3();if(M){M.editor.cierra();edUI();M.menu(1);M.corre(-RO.W*.2)}hud();menuUI()}
function cierraMenu(){MEN=0;$('#app').classList.remove('men');$('#menu').classList.remove('on');const M=M3();if(M){M.menu(0);M.corre(0)}hud()}
function menuUI(){const c=S.name;$('#menu').innerHTML=`<div class="mt0"><img src="img/logo.webp" alt="" width="480" height="449"><h1><span>Simulador de</span><b>STREAMER</b></h1></div>${MEN>1?`<div class="mb aj"><div class="mh0"><button class="btn p" data-a="mvol">Volver</button><h2>Ajustes</h2></div>${VID.ajus()}</div>`:`<div class="mb">${c?`<button class="mbt con" data-a="mcon">Continuar<small>${S.reg?esc(S.name):'Sin canal'}, día ${S.m}, ${fmt(S.fol)} seguidores</small></button>`:''}<button class="mbt ${c?'':'con'}" data-a="mnew">Nuevo juego</button><button class="mbt" data-a="majus">Ajustes</button></div>`}<p class="ver">Early Access <b>${VERS()}</b></p>`}
// ---- partida nueva: escalera, llaves, puerta y la carta
const espera=ms=>new Promise(r=>setTimeout(r,ms));
// la escena del pasillo está en llegada.js; aquí van los sonidos, lo que te dicen y el botón de saltar
const DICE=['¡Hola! Tú alquilaste el 3B, ¿verdad?','Esta es tu llave. El primer mes ya está pagado.','Tus cajas te esperan en el cuarto. ¡Suerte!'];
async function llegada(){const v=$('#velo'),F=$('#film'),A=$('#app');audio();v.textContent='';v.classList.add('on');const av=setTimeout(()=>v.textContent='Cargando…',900);await espera(260);
 S.name='Canal nuevo';log('Hoy empiezo de nuevo. Primero tengo que armar mi equipo.');A.classList.add('film');refresh();let E=null;
 try{await M3p;const M=M3();M?.llega();if(M&&!CALM){let n=0,tarde=0;const P=M.entrada((q,i)=>{if(q==='dice'){F.querySelector('p').textContent=DICE[i]||'';F.classList.toggle('di',i>=0)}else if(q==='paso')toca(uno('paso',4),{v:.38,p:n++%2?.15:-.15,r:.94+.03*(n%2),e:.9});else toca(q,{v:q==='llaves'?.6:.8})});P.then(q=>{if(tarde)q?.salta()},()=>{});E=await Promise.race([P,espera(12e3).then(()=>{if(!E)tarde=1;return null})]);if(E)tarde=0}}catch(e){console.warn('sin llegada',e)}
 clearTimeout(av);v.textContent='';if(E){for(let i=0;i<20&&VOL.fx&&!BUF.puerta;i++)await espera(60);F.classList.add('on');v.classList.remove('on');F.querySelector('button').onclick=()=>{sfx('tap');v.classList.add('on');setTimeout(()=>{E.salta();M3()?.llega();setTimeout(()=>v.classList.remove('on'),120)},230)};await E.fin;F.classList.remove('on','di')}
 A.classList.remove('film');v.classList.remove('on');hud();await espera(CALM?0:E?500:200);carta()}
function carta(){const pap=()=>{if(ac&&VOL.fx)[0,.09,.2].forEach((d,i)=>hiss(ac.currentTime+d,.16,.05-.01*i,3600+i*700,.5,0,'bandpass',.03))},hoja=(h,b)=>{modal('',h,b);$('#modal .box').classList.add('carta');pap()};
 hoja('<div class="cof"><b>COMERCIAL ANDÉN</b><p>Asunto: fin de tu contrato</p><p>Por el cierre de la sucursal, tu puesto de trabajo termina hoy. Gracias por estos tres años con nosotros.</p><p>Junto a esta carta recibes tu último pago: <b>$120</b>.</p><p>Recursos Humanos</p></div>',[['Dar vuelta la hoja',()=>hoja('<div class="mano"><p>La leí tres veces en el bus de vuelta.</p><p>Esa noche no podía dormir y me apareció el directo de alguien que jugaba desde su cuarto, con un micrófono barato y miles de personas hablándole. Contó que también empezó cuando se quedó sin trabajo.</p><p>Me quedé mirando hasta las cuatro de la mañana. ¿Y si lo intento yo?</p><p>Alquilé este departamento, traje mi PC vieja en cajas y me quedan $120. Hoy empiezo.</p></div>',[['Guardar la carta',()=>{S.fl.carta=1;save();hud()},'r']])]])}
// ---- ir a los lugares
const velo=(t,f)=>{const v=$('#velo');v.textContent=t||'';v.classList.add('on');setTimeout(async()=>{try{await f()}catch(e){console.warn('sin cargar',e);toast('No se pudo cargar. Revisa tu conexión.')}finally{setTimeout(()=>v.classList.remove('on'),t?420:120)}},230)};
// cada panel lleva la cámara a su sitio
// ---- encendido: la PC sigue como la dejaste al levantarte; solo se apaga desde ella misma (Inicio, Apagar)
let PCON=0,BOOT=0;const luzPC=()=>PCON||BOOT||MEN?1:0;let luzA=-1;
function pcEst(){const c=$('#app').classList;c.toggle('pcoff',!PCON);c.toggle('corte',!!S.corte&&!MEN);$('#boot').classList.toggle('b',!!BOOT);p3T=p3U=0}
function apaga(){if(BOOT)clearTimeout(BOOT);if(PCON)sfx('nopc');PCON=BOOT=0;AB=[];WL='web';INI=0;pcEst()}
function enciende(ya){if(PCON||BOOT&&!ya)return;if(S.corte)return sinLuz();const f=()=>{BOOT=0;PCON=1;pcEst();if(tab)SPL=''};if(ya){clearTimeout(BOOT);return f()}sfx('pc');BOOT=setTimeout(f,CALM?250:1700);pcEst()}
function lleva(t){const M=M3();if(!M)return;const ap=$('#app').classList,mon=enMon(t);ap.toggle('mon',mon);if(!mon){ap.remove('ya')}if(!t){M.corre(0);if(M.sentado&&!LV)M.parar();return}if(mon){pantallaMon();M.corre(0);if(M.sentado&&ap.contains('ya'))return;if(!M.sentado)sfx('silla');M.sentar(poseP(),.75).then(()=>{if(enMon(tab)&&!LV)ap.add('ya')})}else if(M.sentado)M.parar().then(()=>{if(tab===t)M.corre(anchoP()/2)});else M.corre(anchoP()/2)}
const USO={pc:()=>open('pc'),cama:()=>next(),armario:()=>{sfx('cajon');vs='ropa';open('vida')},logros:()=>{vs='logros';open('vida')},cortina:()=>{S.cort=S.cort?0:1;sfx('cortina');hud();save()},heladera:()=>abreH(0),congela:()=>abreH(1),cajas:()=>abreCaja(pendC()[0]?.id)};
function usar(id){if(!id||LV||MG.on)return;audio();if(id.startsWith('cj:'))return abreCaja(id.slice(3));if(id.startsWith('luz'))return llaveLuz(+id[3]);USO[id]?.()}
const abreH=i=>sfx(M3()?.puertaH(i)?'abreh':'cierrah');
// interruptores: 0 cuarto, 1 cocina, 2 baño
function llaveLuz(i){sfx('interr');if(S.corte)return toast('No hay luz. Paga la factura en Correo.','no');S.lz[i]=S.lz[i]?0:1;hud();save()}
function ve(id){const M=M3();if(id==='cajas'){const c=pendC()[0];if(!c)return;id='cj:'+c.id}if(!M)return usar(id);/* lo que ya tienes a mano no necesita que camines */if(M.cerca?.id===id&&/^(luz|cj|cortina)/.test(id)){const m=M.cerca.mira;if(Math.hypot(m[0]-M.yo.x,m[2]-M.yo.z)<1.7)return usar(id)}if(!M.ir(id,()=>usar(id)))usar(id)}
function abreCaja(id){if(!id)return;const k=id.slice(2);sfx('caja');
 if(id[0]==='k'){if(!S.emp.includes(k))return;S.emp=S.emp.filter(q=>q!==k);refresh();const M=M3();M3p?.then?.(()=>{const g=M3()?.act?.cosas[KIT[k].p[0]];if(g&&!tab)M.mirar3([g.position.x,k==='sil'?.6:.95,g.position.z],null);setTimeout(()=>sfx('pon'),CALM?0:330)});if(S.emp.length)toast(`${KIT[k].n}: en su lugar`,'ok');else{confetti();M?.confeti();toast('¡Tu setup está listo!','ok')}return}
 const b=(S.nb||[]).find(b=>b.k===k);if(!b)return;/* los bloques de paneles que venían en esta caja */const pn=k==='wall'&&S.T.wall>2?(b.n>2?[]:['wall']).concat(PANS.slice(b.n>2?b.q|0:0,S.pan)):[];S.nb=S.nb.filter(q=>q!==b);confetti();M3()?.confeti();modal('Abriste tu caja',`<div class="reqs"><div>${art(b.k,S.T[b.k],'',S.V[b.k])}<span><b>${esc(item(b.k)[0])}</b><br><small>${pn.length>1?`${pn.length} bloques`:C[b.k].n}</small></span></div></div>`,[...(pn.length>1?[['Elegir dónde van',()=>mueve(...pn),'r']]:pn.length&&pn[0]!=='wall'?[['Elegir dónde va',()=>mueve(pn[0]),'r']]:nueva(b.k)&&!S.pos[b.k]?[['Elegir dónde va',()=>mueve(b.k),'r']]:[]),['¡A usarlo!',()=>{if(C[b.k].g!=='pc')M3()?.ir('pc')},'p']]);refresh()}
// una compra llega en caja; las piezas viejas siguen puestas en el cuarto hasta abrirla
function encarga(k,n,v){if(k==='net')return;S.nb=S.nb||[];if(!S.nb.some(b=>b.k===k))S.nb.push({k,n,v:v?1:0,...(k==='wall'?{q:S.pan}:{})})}
// ---- paneles acústicos: puedes tener varios bloques y colocar cada uno. El primero es la pieza 'wall'; los demás (S.pan) son pan2, pan3...
const PANX=12,PANS=Array.from({length:PANX-1},(_,i)=>'pan'+(i+2)),esPan=k=>PANS.includes(k),nPan=()=>S.T.wall>2?S.pan+1:0;let PQ=1;
const panB=()=>{const mx=PANX-nPan(),p=C.wall.t[3][1];PQ=clamp(PQ,1,Math.max(1,mx));return mx?`<div class="cant"><div><button class="btn p" aria-label="Uno menos" data-a="panq:-1" ${PQ<2?'disabled':''}>−</button><b>${PQ}</b><button class="btn p" aria-label="Uno más" data-a="panq:1" ${PQ>=mx||S.money<p*(PQ+1)?'disabled':''}>+</button></div><button class="btn" data-a="pan" ${S.money<p*PQ?'disabled':''}>$${(p*PQ).toLocaleString('es')}</button></div>`:'<b class="good">Máximo</b>'};
function compraPan(){const h=nPan(),n=PQ,p=C.wall.t[3][1]*n;if(h+n>PANX||S.money<p)return sfx('no');encarga('wall',S.T.wall);S.money-=p;S.T.wall=3;S.pan=h+n-1;PQ=1;add('mood',5);sfx('buy');log(n>1?`Compré ${n} bloques de paneles acústicos por ${usd(p)}.`:`Compré ${item('wall')[0]} por ${usd(p)}.`);toast(`${item('wall')[0]}: la caja te espera junto a la puerta`,'ok');refresh()}
// se vende un bloque: si hay otro, el último ocupa su número y nada más cambia de lugar
function vendePan(id){const v=venta('wall');modal('¿Vender este bloque de paneles?',`<p>Te dan ${usd(v)} y el lugar queda vacío.</p>`,[['Vender',()=>{if(S.T.wall<3||!S.pan)return;const b=S.nb.find(b=>b.k==='wall'),n=b?b.q|0:S.pan,u=n?PANS[n-1]:'wall',P={...S.pos};if(P[u]&&u!==id)P[id]=P[u];else delete P[id];if(u!==id)delete P[u];S.pos=P;if(b){if(n)b.q=n-1;else b.n=0}S.pan--;S.money+=v;sfx('buy');log(`Vendí un bloque de paneles acústicos por ${usd(v)}.`);refresh()}],['Dejarlo ahí',()=>{},'p']])}
// ---- OPC: cosas que se pueden quitar y dejar el lugar vacío. Al comprar otra, reemplaza a la que tenías
const OPC=['light','deck','led','neon','wall','rug','plant'],SITIO=['desk','chair','mon','case','kb','mouse','mic','head','light','deck','rug','plant','neon','wall'],nueva=k=>['light','deck','rug','plant','neon','wall'].includes(k)&&S.T[k]>0,venta=k=>Math.round(price(k,S.T[k],S.V[k])*.4);
// por qué no se puede poner una pieza con el resto de tu PC
const noVa=(k,n)=>{if(need(k,n))return need(k,n);if(k==='mobo'){const q=['cpu','ram'].find(q=>C[q].gen[S.T[q]]>C.mobo.gen[n]);if(q)return`Tu ${q==='cpu'?'procesador':'memoria'} necesita una placa mejor`}if(k==='ssd'&&S.games.length-1>C.ssd.cap[n])return'No caben tus juegos';return''};
function quita(k){if(nPan()>1&&(esPan(k)||k==='wall'))return vendePan(k);if(esPan(k))k='wall';if(!OPC.includes(k)||!S.T[k])return;const n=item(k)[0],v=venta(k);modal(v?`¿Vender ${n}?`:`¿Quitar ${n}?`,`<p>${v?`Te dan ${usd(v)} y el lugar queda vacío.`:'El lugar queda vacío.'}</p>`,[[v?'Vender':'Quitar',()=>{S.nb=S.nb.filter(q=>q.k!==k);S.T[k]=0;delete S.V[k];S.money+=v;sfx(v?'buy':'tap');log(`Vendí ${n} por ${usd(v)}.`);refresh()}],['Dejarlo ahí',()=>{},'p']])}
// ---- acomodar: apuntas a algo, lo tomas y lo llevas con la mirada
const NMU={bed:'La cama',arm:'El armario',tro:'La repisa',mes:'La mesita',plq:'Las placas',desk:'El escritorio',chair:'La silla',mon:'El monitor',case:'La PC',kb:'El teclado',mouse:'El mouse',mic:'El micrófono',head:'Los audífonos',light:'La luz de pie',deck:'El panel de atajos',rug:'La alfombra',plant:'La planta',neon:'El letrero',wall:'La decoración',...Object.fromEntries(PANS.map(k=>[k,'Paneles acústicos']))},vende=k=>OPC.includes(k)||esPan(k);
let edN=0;
function edUI(){const M=M3(),e=$('#edit');if(!M)return;if(edG&&M.editor.id)return;const E=M.editor,on=E.on;$('#app').classList.toggle('ed',on);if(!on){e.innerHTML='';return}const id=E.id||E.ve,g=vende(id)?`<button class="btn p" data-a="edguarda">Vender</button>`:'';
 e.innerHTML=`<div class="et"><b>${E.id?NMU[id]:id?NMU[id]:'Acomoda tu cuarto'}</b><span>${E.id?E.no||(E.pared(id)?'Mira a la pared donde lo quieres':'Mira a donde lo quieres'):id?'Toca «Mover» para tomarlo':'Camina y apunta a lo que quieras mover'}</span></div>${E.id?'':'<button class="btn listo" data-a="edfin">Listo</button>'}<div class="ea">${E.id?`${g}<button class="btn p" data-a="eddeja">Cancelar</button>${E.torcido?'<button class="btn p" data-a="edrecto">Enderezar</button>':''}${E.pared(id)?'':'<button class="btn p" data-a="edgira">Girar</button>'}<button class="btn pon" data-a="edpon" ${E.no?'disabled':''}>Colocar</button>`:id?`${g}<button class="btn pon" data-a="edtoma">Mover</button>`:''}</div>`}
// «Girar» avanza de a 15 grados; si lo mantienes apretado, sigue girando. Mientras tanto los botones no se redibujan: iOS perdería el dedo
let edG=0;const edSuelta=()=>{if(edG){clearInterval(edG);edG=0;setTimeout(edUI)}};addEventListener('pointerdown',e=>{if(!e.target.closest?.('[data-a=edgira]'))return;clearInterval(edG);const t0=Date.now();edG=setInterval(()=>{if(!M3()?.editor.id)edSuelta();else if(Date.now()-t0>380)M3().editor.gira()},110)});for(const k of['pointerup','pointercancel','blur'])addEventListener(k,edSuelta);
function acomodar(){const M=M3();if(!M)return;ED1=0;const s=M.sentado;if(tab)open('');const f=()=>{M.editor.abre();edUI();if(!S.fl.ed){S.fl.ed=1;save()}};return s?M.parar().then(f):Promise.resolve(f())}
// abre el modo de acomodar con algo ya en la mano, cuando el cuarto termine de cargarlo
// si son varias cosas, después de colocar una sigue con la otra
let COLA=[];async function mueve(k,...mas){hud();const M=M3();if(!M)return;await acomodar();await M3p;COLA=mas;if(M.editor.on&&M.editor.toma(k)){edUI();if(M.yo.pit>-.35)M.yo.pit=M.editor.pared(k)?0:-.5}}
// «Mover» en el cuarto: toma lo que tienes en la mira y, al colocarlo o cancelar, sigues caminando
let ED1=0;function tomar(){const M=M3(),id=M?.apunta;if(!id||tab||LV)return;M.editor.abre();if(M.editor.toma(id))ED1=1;else M.editor.cierra();edUI();hud()}
function edFin(){if(!ED1)return;ED1=0;M3().editor.cierra();edUI();hud()}
function edPon(){const r=M3().editor.pon();if(!r)return sfx('no');S.pos[r.id]=r.q;ES3='';sfx('pon');hud();save();edUI();edFin();sigue()}
async function sigue(){if(!COLA.length)return;await M3p;const M=M3();if(M?.editor.on&&!M.editor.id&&COLA.length&&M.editor.toma(COLA.shift()))edUI()}
function edToca(x,y){const E=M3().editor;if(E.id)return E.no?sfx('no'):edPon();const id=E.toca(x,y);if(id&&E.toma(id)){sfx('tap');edUI()}}
// posiciones guardadas: solo números con sentido
const limpPos=p=>{const o={};if(p&&typeof p==='object')for(const k of Object.keys(NMU)){const q=p[k];if(!q||!['p','m','w'].includes(q.t)||(q.t==='w')!==['neon','wall','plq',...PANS].includes(k))continue;const c=q.t==='w'?{t:'w',l:clamp(q.l|0,0,3),u:+q.u,y:+q.y}:{t:q.t,x:+q.x,z:+q.z,a:+q.a||0,...(q.r===1?{r:1}:{})};if(Object.values(c).every(v=>v==='p'||v==='m'||v==='w'||Number.isFinite(v)&&Math.abs(v)<20))o[k]=c}return o};
// ---- controles: izquierda camina, derecha mira, un toque usa lo que tocas
{const c=$('#mundo'),J=$('#joy'),P=new Map();const base=()=>{J.style.left='';J.style.top='';J.style.bottom='';J.firstChild.style.transform='';J.style.opacity=''};
c.addEventListener('pointerdown',e=>{const M=M3();if(!M||LV)return;audio();const[x,y]=RO.pt(e.clientX,e.clientY),izq=x<RO.W*.4&&!tab&&![...P.values()].some(p=>p.j);P.set(e.pointerId,{x,y,x0:x,y0:y,t:performance.now(),j:izq,m:0});try{c.setPointerCapture(e.pointerId)}catch{}});
c.addEventListener('pointermove',e=>{const p=P.get(e.pointerId),M=M3();if(!p||!M)return;const[x,y]=RO.pt(e.clientX,e.clientY),dx=x-p.x,dy=y-p.y;p.m=Math.max(p.m,Math.hypot(x-p.x0,y-p.y0));if(p.j){if(p.m<8)return;const a=x-p.x0,b=y-p.y0,d=Math.hypot(a,b),k=Math.min(1,44/d);if(!p.v){p.v=1;Object.assign(J.style,{left:p.x0-48+'px',top:p.y0-48+'px',bottom:'auto',opacity:1})}J.firstChild.style.transform=`translate(${a*k}px,${b*k}px)`;M.joy(a*k/44,b*k/44)}else if(!tab)M.gira(dx*.0052,dy*.0046);p.x=x;p.y=y});
const fin=e=>{const p=P.get(e.pointerId),M=M3();if(!p)return;P.delete(e.pointerId);if(p.j){M?.joy(0,0);base()}if(e.type==='pointerup'&&p.m<10&&performance.now()-p.t<450&&M){if(M.editor.on)return edToca(p.x0,p.y0);if(tab){open('');return}const id=M.toca(p.x0,p.y0);if(id){sfx('tap');id==='cama'?M.ir(id):ve(id)}}};c.addEventListener('pointerup',fin);c.addEventListener('pointercancel',fin);c.addEventListener('contextmenu',e=>e.preventDefault());
// teclado, para jugar en computadora
const K={},T={w:[0,-1],ArrowUp:[0,-1],s:[0,1],ArrowDown:[0,1],a:[-1,0],ArrowLeft:[-1,0],d:[1,0],ArrowRight:[1,0]},mv=()=>{let x=0,y=0;for(const k in K)if(K[k]){x+=T[k][0];y+=T[k][1]}M3()?.joy(clamp(x,-1,1),clamp(y,-1,1))};addEventListener('keydown',e=>{if(e.target.matches?.('input'))return;if(T[e.key]&&!tab&&!LV){K[e.key]=1;mv()}else if(e.key==='e'&&!tab&&!LV)A.uso()});addEventListener('keyup',e=>{if(T[e.key]){K[e.key]=0;mv()}})}
// ---- un cuadro del mundo: pantallas del monitor y cámara
let p3K='',p3T=0,p3U=0,p3L=0,PC3=null,CH3=null;
// en el monitor curvo asoma un borde arriba y abajo del panel: se pinta como continuación del directo
function fondoLV(x){const g=x.createLinearGradient(0,0,512,0);x.fillStyle=CCOL[S.col|0];x.fillRect(0,0,512,60);g.addColorStop(0,'#1a144059');g.addColorStop(1,'#1a1440e0');x.fillStyle=g;x.fillRect(0,0,512,60);x.fillStyle='#262a52';x.fillRect(0,60,512,228);const s=$('#scr');if(s)x.drawImage(s,95,60,299,228);x.fillStyle='#17122f';x.fillRect(394,60,118,228)}
function cuadro3(dt,t,now){const M=M3();if(!M)return;{const l=luzPC();if(l!==luzA){M.luces(l,luzA<0);luzA=l}}const seat=M.sentado,box=$('#modal').classList.contains('open')||$('#party').classList.contains('on')||$('#mini').classList.contains('full');
 {/* el dibujo del monitor solo se rehace seguido si algo cambia */const k=[!!LV,PCON,!!MEN,seat,!!tab,S.fon,S.T.mon,$('#app').classList.contains('mon'),S.m,S.time].join();if(k!==p3K){p3K=k;p3T=-1e4}}
 if(now-p3T>(LV?seat?200:600:1500)){p3T=now;PC3=PC3||cvs(640,360);const x=PC3.getContext('2d');x.setTransform(1.25,0,0,1.25,0,0);if(LV)fondoLV(x);else if(!PCON&&!MEN){x.fillStyle='#04060b';x.fillRect(0,0,512,288)}else escri(x,$('#app').classList.contains('mon'));M.pantalla('p',PC3)}
 if(visto3().T.mon===4&&now-p3U>400){p3U=now;CH3=CH3||cvs(360,632);const y=CH3.getContext('2d');y.setTransform(2,0,0,2,0,0);if(!PCON&&!MEN&&!LV){y.fillStyle='#04060b';y.fillRect(0,0,180,316)}else if(S.fon2&&!LV){const f=fonC(S.fon2-1);y.drawImage(f,(1024-328)/2,0,328,576,0,0,180,316)}else chatS(y,180,316,CALM?2:t);M.pantalla('p2',CH3)}
 // quieto y con algo encima: la mitad de cuadros para no calentar el teléfono
 if((box||seat||tab)&&now-p3L<(LV&&seat||tab==='vivo'?NGR<2?48:40:30))return;const d=Math.min(.1,(now-p3L)/1000);p3L=now;M.paso(d,t);pisa()}
// mantiene el juego fluido: mide los cuadros mientras caminas y ajusta la resolución del 3D a lo que el teléfono puede dar
function calidad3(dt,now){const r=RIT;if(!GO||!M3())return;
 // no se mide mientras carga, ni quieto frente al monitor o con un menú encima (ahí va a la mitad de cuadros a propósito)
 if(document.querySelector('#carga')||$('#velo').classList.contains('on')||$('#modal').classList.contains('open')||tab&&!MEN||M3().sentado||r.fin){r.l=[];r.tt=0;r.s=6;return}
 if(r.s>0){r.s--;return}r.l.push(dt);r.tt+=dt;if(r.l.length<36&&(r.tt<1.3||r.l.length<9))return;
 // sin los peores cuadros: un tirón suelto no cuenta
 const k=Math.ceil(r.l.length*.9),m=r.l.sort((a,b)=>a-b).slice(0,k).reduce((a,b)=>a+b)/k,mn=Math.min(GRMN[NGR],dpG());r.l=[];r.tt=0;
 const baja=()=>{if(!NGR||localStorage.getItem('grafF')===String(NGR))return 0;try{localStorage.setItem('grafB',NGR)}catch{}grafi(NGR-1);toast('Bajé los gráficos para que el juego vaya más fluido');return 1};
 const pon=d=>{DP3=d;r.s=6;MUNDO.talla(RO.W,RO.H,DP3)};
 if(r.de){/* ¿sirvió bajar? Si no mejora, el límite es otro (por ejemplo, ahorro de batería): vuelve a como estaba */if(m>r.de.m*.93&&m>.0195){if(++r.no>1){if(m>.04&&baja())return;r.fin=1;return pon(r.de.d)}}else{r.de=null;r.no=0}}
 if(m>.0195){r.ok=0;if(now-r.su<6000){r.esp*=2;r.su=-1e9}r.pr=now+r.esp;
  if(DP3>mn+.01){r.de=r.de||{d:DP3,m};return pon(Math.max(mn,Math.round(DP3*clamp(Math.sqrt(.0165/m),.75,.93)*20)/20))}
  // ni así alcanza: un nivel menos, salvo que lo hayas vuelto a elegir tú
  if(m>.031&&!r.de&&(r.mal+=m>.05?2:1)>3)baja();
  return}
 r.mal=0;if(m<.0175&&DP3<dpG()-.01&&r.sub<2&&++r.ok>9&&now>r.pr){r.ok=0;r.sub++;r.su=now;pon(Math.min(dpG(),Math.round(DP3*1.12*20)/20))}}
