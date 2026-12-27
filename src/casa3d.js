// ===== DEL JUEGO AL MUNDO 3D: pantalla horizontal, controles y sincronización =====
const M3=()=>window.MUNDO&&window.MUNDO.listo?window.MUNDO:null;
// RO: tamaño del juego (siempre horizontal) y conversión de toques cuando la pantalla está girada
const RO={on:0,W:0,H:0,pt(x,y){return this.on?[y,this.H-x]:[x,y]},rect(e){const b=e.getBoundingClientRect();return this.on?{left:b.top,top:this.H-b.right,width:b.height,height:b.width}:b}};
function medir(){const ios=document.documentElement.classList.contains('ios'),a=ios?screen.width:innerWidth,b=ios?screen.height:innerHeight,mx=Math.max(a,b),mn=Math.min(a,b),v=innerWidth<innerHeight,w=ios?(v?mn:mx):innerWidth,h=ios?(v?mx:mn):innerHeight;RO.on=v?1:0;RO.W=v?h:w;RO.H=v?w:h;
 const p=document.createElement('div');p.style.cssText='position:fixed;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.append(p);const c=getComputedStyle(p),[t,r,bo,l]=['Top','Right','Bottom','Left'].map(k=>parseFloat(c['padding'+k])||0);p.remove();
 const s=$('#rot').style,q=v?{sl:t+(ios?14:0),sr:Math.max(0,bo-8),st:0,sb:0}:{sl:Math.max(0,l-6),sr:Math.max(0,r-6),st:t,sb:Math.max(0,bo-8)};s.setProperty('--w',RO.W+'px');s.setProperty('--h',RO.H+'px');for(const k in q)s.setProperty('--'+k,q[k]+'px');s.transform=v?`translateX(${w}px) rotate(90deg)`:'translateZ(0)';RO.sl=q.sl;RO.sr=q.sr;
 const M=window.MUNDO;if(M&&GO){M.talla(RO.W,RO.H,DP3);encuadre()}}
// nivel de gráficos: se guarda en el dispositivo, no en la partida
const GRN=['Bajos','Medios','Altos','Ultra'],GRDP=[1,1.5,2,2.5],GR0=()=>{const n=+(localStorage.getItem('graf')??-1);return n>=0&&n<4?n:/Android/.test(navigator.userAgent)&&((navigator.deviceMemory||8)<6||(navigator.hardwareConcurrency||8)<7)?1:2};let NGR=GR0();const dpG=()=>Math.min(GRDP[NGR],devicePixelRatio||1);
function grafi(n,solo){NGR=clamp(n|0,0,3);if(!solo)try{localStorage.setItem('graf',NGR)}catch{}DP3=dpG();lento=0;if(GO&&window.MUNDO){MUNDO.nivel(NGR);MUNDO.talla(RO.W,RO.H,DP3)}}
let MOVB=localStorage.getItem('mov')==='0'?0:1;let GO=0,DP3=dpG(),ES3='',M3p=Promise.resolve();
for(const e of['resize','orientationchange','pageshow'])addEventListener(e,()=>{medir();for(const t of[250,700,1500])setTimeout(medir,t)});
const anchoP=()=>Math.min(390,Math.max(300,RO.W*.42))+RO.sr;
// dónde queda el monitor cuando te sientas: q según lo que tapa la pantalla
// los menús se ven dentro del monitor: la imagen del monitor llena la pantalla y el panel va justo encima
let LADO=0;const enMon=t=>!!t&&!!M3()&&t!=='vida'&&t!=='ajus'&&!(t==='act'&&LADO);
const poseP=()=>{const a=Math.max(RO.sl,RO.sr)+6;return{w:(RO.W-a*2)/RO.W*(S.T.mon>2?.885:1),h:.935,x:.5,y:.5}};
function pantallaMon(){ponFon();const c=M3()?.caja(poseP()),s=$('#rot').style;if(!c)return;const e=clamp(c.h/560,.62,1);/* el escritorio se arma a unos 560 px de alto y se reduce al tamaño del monitor */for(const[k,v]of[['x',c.x],['y',c.y],['w',c.w/e],['h',c.h/e]])s.setProperty('--m'+k,v.toFixed(1)+'px');s.setProperty('--me',e.toFixed(4));s.setProperty('--rw',c.w.toFixed(1)+'px');s.setProperty('--rh',c.h.toFixed(1)+'px');FILAS=Math.max(1,Math.floor((c.h/e-64)/92));$('#app').classList.toggle('ancho',c.w/e>900);$('#app').classList.toggle('ultra',c.w/c.h>2.2);s.setProperty('--mr',S.T.mon?'4px':Math.round(c.h/e*.045)+'px')}
function encuadre(){const M=M3();if(!M)return;if(M.sentado){M.sentar(poseP(),.01);pantallaMon()}M.corre(MEN?-RO.W*.2:tab&&!M.sentado?anchoP()/2:0)}
// ---- lo que se ve: las compras esperan en su caja hasta que las abres
const visto3=()=>{const T={...S.T},V={...S.V};for(const b of S.nb||[]){T[b.k]=b.n;if(b.v)V[b.k]=1;else delete V[b.k]}return{T,V}};
const estado=()=>{const{T,V}=visto3();return{T,V,home:0,fase:phase(),pared:S.dec.wall?WALLC[S.dec.wall]:null,pat:S.dec.pat|0,led:T.led?LEDC[S.dec.led|0]||'#ff3d9a':null,arco:T.led&&!LEDC[S.dec.led|0]?1:0,plq:plqs(),tro:S.tro.length,cajas:(S.nb||[]).map(b=>b.k),pos:S.pos,look:{skin:S.look.skin,hair:S.look.hair,hood:S.look.hood,style:S.look.style|0,f:faceOf(S.look),top:S.look.top|0,gl:S.look.gl|0,ne:S.look.ne|0,bd:S.look.bd|0}}};
function mundo(){const M=window.MUNDO;if(!GO||!M)return;const e=estado(),k=JSON.stringify(e);if(k===ES3)return M3p;ES3=k;return M3p=M.casa(e).then(()=>{if(ES3===k&&GO<2){GO=2;encuadre()}}).catch(x=>{console.warn(x);ES3='';})}
async function arranca(){if(!window.MUNDO)return;try{await MUNDO.init($('#mundo'),{calma:CALM,nivel:NGR,cerca:c=>{const b=$('#uso');b.hidden=!c;b.textContent=c?c.n:'';$('#mira').classList.toggle('on',!!c)},edita:()=>edUI(),apunta:id=>{const b=$('#nav [data-a=toma]');if(b)b.hidden=!id},perdido:()=>{if(NGR>1){grafi(NGR-1);toast('Bajé los gráficos porque al teléfono le faltó memoria')}}});GO=1;MUNDO.mueve(MOVB);MUNDO.talla(RO.W,RO.H,DP3);$('#app').classList.add('m3');await mundo();for(let i=0;i<3&&!MUNDO.listo;i++)await mundo();if(MEN)menu();else if(S.name)hud()}catch(e){console.warn('sin 3D',e);GO=0;$('#app').classList.remove('m3')}}
// ---- menú de inicio, con tu cuarto de fondo. MEN: 0 jugando, 1 menú, 2 ajustes
let MEN=0;const VERS=()=>'v0.'+(window.VER||'0'),carga0=()=>{try{const d=JSON.parse(localStorage.getItem(KEY));if(d?.v===1||d?.v===2){load(d);return true}}catch{}return false};
function menu(){MEN=1;$('#app').classList.add('men');$('#menu').classList.add('on');const M=M3();if(M){M.editor.cierra();edUI();M.menu(1);M.corre(-RO.W*.2)}hud();menuUI()}
function cierraMenu(){MEN=0;$('#app').classList.remove('men');$('#menu').classList.remove('on');const M=M3();if(M){M.menu(0);M.corre(0)}hud()}
function menuUI(){const c=S.name;$('#menu').innerHTML=`<div class="mt0"><img src="img/logo.webp" alt="" width="480" height="449"><h1><span>Simulador de</span><b>STREAMER</b></h1></div>${MEN>1?`<div class="mb aj"><div class="mh0"><button class="btn p" data-a="mvol">Volver</button><h2>Ajustes</h2></div>${VID.ajus()}</div>`:`<div class="mb">${c?`<button class="mbt con" data-a="mcon">Continuar<small>${S.reg?esc(S.name):'Sin canal'}, día ${S.m}, ${fmt(S.fol)} seguidores</small></button>`:''}<button class="mbt ${c?'':'con'}" data-a="mnew">Nuevo juego</button><button class="mbt" data-a="majus">Ajustes</button></div>`}<p class="ver">Early Access ${VERS()}</p>`}
// ---- ir a los lugares
const velo=(t,f)=>{const v=$('#velo');v.textContent=t||'';v.classList.add('on');setTimeout(async()=>{try{await f()}catch(e){console.warn('sin cargar',e);toast('No se pudo cargar. Revisa tu conexión.')}finally{setTimeout(()=>v.classList.remove('on'),t?420:120)}},230)};
// cada panel lleva la cámara a su sitio
// ---- encendido: la PC sigue como la dejaste al levantarte; solo se apaga desde ella misma (Inicio, Apagar)
let PCON=0,BOOT=0;const luzPC=()=>PCON||BOOT||MEN?1:0;let luzA=-1;
function pcEst(){const c=$('#app').classList;c.toggle('pcoff',!PCON);c.toggle('corte',!!S.corte&&!MEN);$('#boot').classList.toggle('b',!!BOOT);p3T=p3U=0}
function apaga(){if(BOOT)clearTimeout(BOOT);if(PCON)sfx('nopc');PCON=BOOT=0;AB=[];WL='web';INI=0;pcEst()}
function enciende(ya){if(PCON||BOOT&&!ya)return;if(S.corte)return sinLuz();const f=()=>{BOOT=0;PCON=1;pcEst();if(tab)SPL=''};if(ya){clearTimeout(BOOT);return f()}sfx('pc');BOOT=setTimeout(f,CALM?250:1700);pcEst()}
function lleva(t){const M=M3();if(!M)return;const ap=$('#app').classList,mon=enMon(t);ap.toggle('mon',mon);if(!mon){ap.remove('ya')}if(!t){LADO=0;M.corre(0);if(M.sentado&&!LV)M.parar();return}if(mon){pantallaMon();M.corre(0);if(M.sentado&&ap.contains('ya'))return;if(!M.sentado)sfx('silla');M.sentar(poseP(),.75).then(()=>{if(enMon(tab)&&!LV)ap.add('ya')})}else if(M.sentado)M.parar().then(()=>{if(tab===t)M.corre(anchoP()/2)});else M.corre(anchoP()/2)}
const USO={pc:()=>open('pc'),cama:()=>next(),armario:()=>{sfx('cajon');vs='ropa';open('vida')},logros:()=>{vs='logros';open('vida')},puerta:()=>{sfx('interr');LADO=1;open('act')},cajas:()=>abreCajas()};
function usar(id){if(!id||LV||MG.on)return;audio();USO[id]?.()}
function ve(id){const M=M3();if(!M)return usar(id);if(!M.ir(id,()=>usar(id)))usar(id)}
function abreCajas(){const l=S.nb||[];if(!l.length)return;S.nb=[];sfx('caja');confetti();M3()?.confeti();modal(l.length>1?'Abriste tus cajas':'Abriste tu caja',`<div class="reqs">${l.map(b=>`<div>${art(b.k,S.T[b.k],'',S.V[b.k])}<span><b>${esc(item(b.k)[0])}</b><br><small>${C[b.k].n}</small></span></div>`).join('')}</div>`,[...(l.some(b=>nueva(b.k)&&!S.pos[b.k])?[['Elegir dónde va',()=>mueve(l.find(b=>nueva(b.k)&&!S.pos[b.k]).k),'r']]:[]),['¡A usarlo!',()=>{if(l.some(b=>C[b.k].g!=='pc'))M3()?.ir('pc')},'p']]);refresh()}
// una compra llega en caja; las piezas viejas siguen puestas en el cuarto hasta abrirla
function encarga(k,n,v){if(k==='net')return;S.nb=S.nb||[];if(!S.nb.some(b=>b.k===k))S.nb.push({k,n,v:v?1:0})}
// ---- OPC: cosas que se pueden quitar y dejar el lugar vacío. Al comprar otra, reemplaza a la que tenías
const OPC=['light','deck','led','neon','wall','rug','plant'],SITIO=['desk','chair','mon','case','kb','mouse','mic','head','light','deck','rug','plant','neon','wall'],nueva=k=>['light','deck','rug','plant','neon','wall'].includes(k)&&S.T[k]>0,venta=k=>Math.round(price(k,S.T[k],S.V[k])*.4);
// por qué no se puede poner una pieza con el resto de tu PC
const noVa=(k,n)=>{if(need(k,n))return need(k,n);if(k==='mobo'){const q=['cpu','ram'].find(q=>C[q].gen[S.T[q]]>C.mobo.gen[n]);if(q)return`Tu ${q==='cpu'?'procesador':'memoria'} necesita una placa mejor`}if(k==='ssd'&&S.games.length-1>C.ssd.cap[n])return'No caben tus juegos';return''};
function quita(k){if(!OPC.includes(k)||!S.T[k])return;const n=item(k)[0],v=venta(k);modal(v?`¿Vender ${n}?`:`¿Quitar ${n}?`,`<p>${v?`Te dan ${usd(v)} y el`:'El'} lugar queda vacío.</p>`,[[v?'Vender':'Quitar',()=>{S.nb=S.nb.filter(q=>q.k!==k);S.T[k]=0;delete S.V[k];S.money+=v;sfx(v?'buy':'tap');log(`Vendí ${n} por ${usd(v)}.`);refresh()}],['Dejarlo ahí',()=>{},'p']])}
// ---- acomodar: apuntas a algo, lo tomas y lo llevas con la mirada
const NMU={bed:'La cama',arm:'El armario',tro:'La repisa',mes:'La mesita',caj:'Las cajas viejas',plq:'Las placas',desk:'El escritorio',chair:'La silla',mon:'El monitor',case:'La PC',kb:'El teclado',mouse:'El mouse',mic:'El micrófono',head:'Los audífonos',light:'El aro de luz',deck:'El panel de atajos',rug:'La alfombra',plant:'La planta',neon:'El letrero',wall:'La decoración'};
let edN=0;
function edUI(){const M=M3(),e=$('#edit');if(!M)return;const E=M.editor,on=E.on;$('#app').classList.toggle('ed',on);if(!on){e.innerHTML='';return}const id=E.id||E.ve,g=OPC.includes(id)?`<button class="btn p" data-a="edguarda">Vender</button>`:'';
 e.innerHTML=`<div class="et"><b>${E.id?NMU[id]:id?NMU[id]:'Acomoda tu cuarto'}</b><span>${E.id?E.no||(E.pared(id)?'Mira a la pared donde lo quieres':'Mira a donde lo quieres'):id?'Toca «Mover» para tomarlo':'Camina y apunta a lo que quieras mover'}</span></div>${E.id?'':'<button class="btn listo" data-a="edfin">Listo</button>'}<div class="ea">${E.id?`${g}<button class="btn p" data-a="eddeja">Cancelar</button>${E.pared(id)?'':'<button class="btn p" data-a="edgira">Girar</button>'}<button class="btn pon" data-a="edpon" ${E.no?'disabled':''}>Colocar</button>`:id?`${g}<button class="btn pon" data-a="edtoma">Mover</button>`:''}</div>`}
function acomodar(){const M=M3();if(!M)return;ED1=0;const s=M.sentado;if(tab)open('');const f=()=>{M.editor.abre();edUI();if(!S.fl.ed){S.fl.ed=1;save()}};return s?M.parar().then(f):Promise.resolve(f())}
// abre el modo de acomodar con algo ya en la mano, cuando el cuarto termine de cargarlo
async function mueve(k){hud();const M=M3();if(!M)return;await acomodar();await M3p;if(M.editor.on&&M.editor.toma(k)){edUI();if(M.yo.pit>-.35)M.yo.pit=M.editor.pared(k)?0:-.5}}
// «Mover» en el cuarto: toma lo que tienes en la mira y, al colocarlo o cancelar, sigues caminando
let ED1=0;function tomar(){const M=M3(),id=M?.apunta;if(!id||tab||LV)return;M.editor.abre();if(M.editor.toma(id))ED1=1;else M.editor.cierra();edUI();hud()}
function edFin(){if(!ED1)return;ED1=0;M3().editor.cierra();edUI();hud()}
function edPon(){const r=M3().editor.pon();if(!r)return sfx('no');S.pos[r.id]=r.q;ES3='';sfx('pon');hud();save();edUI();edFin()}
function edToca(x,y){const E=M3().editor;if(E.id)return E.no?sfx('no'):edPon();const id=E.toca(x,y);if(id&&E.toma(id)){sfx('tap');edUI()}}
// posiciones guardadas: solo números con sentido
const limpPos=p=>{const o={};if(p&&typeof p==='object')for(const k of Object.keys(NMU)){const q=p[k];if(!q||!['p','m','w'].includes(q.t)||(q.t==='w')!==['neon','wall','plq'].includes(k))continue;const c=q.t==='w'?{t:'w',l:clamp(q.l|0,0,3),u:+q.u,y:+q.y}:{t:q.t,x:+q.x,z:+q.z,a:+q.a||0};if(Object.values(c).every(v=>v==='p'||v==='m'||v==='w'||Number.isFinite(v)&&Math.abs(v)<20))o[k]=c}return o};
// ---- controles: izquierda camina, derecha mira, un toque usa lo que tocas
{const c=$('#mundo'),J=$('#joy'),P=new Map();const base=()=>{J.style.left='';J.style.top='';J.style.bottom='';J.firstChild.style.transform='';J.style.opacity=''};
c.addEventListener('pointerdown',e=>{const M=M3();if(!M||LV)return;audio();const[x,y]=RO.pt(e.clientX,e.clientY),izq=x<RO.W*.4&&!tab&&![...P.values()].some(p=>p.j);P.set(e.pointerId,{x,y,x0:x,y0:y,t:performance.now(),j:izq,m:0});try{c.setPointerCapture(e.pointerId)}catch{}});
c.addEventListener('pointermove',e=>{const p=P.get(e.pointerId),M=M3();if(!p||!M)return;const[x,y]=RO.pt(e.clientX,e.clientY),dx=x-p.x,dy=y-p.y;p.m=Math.max(p.m,Math.hypot(x-p.x0,y-p.y0));if(p.j){if(p.m<8)return;const a=x-p.x0,b=y-p.y0,d=Math.hypot(a,b),k=Math.min(1,44/d);if(!p.v){p.v=1;Object.assign(J.style,{left:p.x0-48+'px',top:p.y0-48+'px',bottom:'auto',opacity:1})}J.firstChild.style.transform=`translate(${a*k}px,${b*k}px)`;M.joy(a*k/44,b*k/44)}else if(!tab)M.gira(dx*.0052,dy*.0046);p.x=x;p.y=y});
const fin=e=>{const p=P.get(e.pointerId),M=M3();if(!p)return;P.delete(e.pointerId);if(p.j){M?.joy(0,0);base()}if(e.type==='pointerup'&&p.m<10&&performance.now()-p.t<450&&M){if(M.editor.on)return edToca(p.x0,p.y0);if(tab){open('');return}const id=M.toca(p.x0,p.y0);if(id){sfx('tap');id==='cama'?M.ir(id):ve(id)}}};c.addEventListener('pointerup',fin);c.addEventListener('pointercancel',fin);c.addEventListener('contextmenu',e=>e.preventDefault());
// teclado, para jugar en computadora
const K={},T={w:[0,-1],ArrowUp:[0,-1],s:[0,1],ArrowDown:[0,1],a:[-1,0],ArrowLeft:[-1,0],d:[1,0],ArrowRight:[1,0]},mv=()=>{let x=0,y=0;for(const k in K)if(K[k]){x+=T[k][0];y+=T[k][1]}M3()?.joy(clamp(x,-1,1),clamp(y,-1,1))};addEventListener('keydown',e=>{if(e.target.matches?.('input'))return;if(T[e.key]&&!tab&&!LV){K[e.key]=1;mv()}else if(e.key==='e'&&!tab&&!LV)A.uso()});addEventListener('keyup',e=>{if(T[e.key]){K[e.key]=0;mv()}})}
// ---- un cuadro del mundo: pantallas del monitor y cámara
let p3T=0,p3U=0,p3L=0,lento=0,PC3=null,CH3=null;
// en el monitor curvo asoma un borde arriba y abajo del panel: se pinta como continuación del directo
function fondoLV(x){const g=x.createLinearGradient(0,0,512,0);x.fillStyle=CCOL[S.col|0];x.fillRect(0,0,512,60);g.addColorStop(0,'#1a144059');g.addColorStop(1,'#1a1440e0');x.fillStyle=g;x.fillRect(0,0,512,60);x.fillStyle='#262a52';x.fillRect(0,60,512,228);const s=$('#scr');if(s)x.drawImage(s,95,60,299,228);x.fillStyle='#17122f';x.fillRect(394,60,118,228)}
function cuadro3(dt,t,now){const M=M3();if(!M)return;{const l=luzPC();if(l!==luzA){M.luces(l,luzA<0);luzA=l}}const seat=M.sentado,box=$('#modal').classList.contains('open')||$('#party').classList.contains('on')||$('#mini').classList.contains('full');
 if(now-p3T>(seat?200:600)){p3T=now;PC3=PC3||cvs(640,360);const x=PC3.getContext('2d');x.setTransform(1.25,0,0,1.25,0,0);if(LV)fondoLV(x);else if(!PCON&&!MEN){x.fillStyle='#04060b';x.fillRect(0,0,512,288)}else escri(x,$('#app').classList.contains('mon'));M.pantalla('p',PC3)}
 if(visto3().T.mon===4&&now-p3U>400){p3U=now;CH3=CH3||cvs(360,632);const y=CH3.getContext('2d');y.setTransform(2,0,0,2,0,0);if(!PCON&&!MEN&&!LV){y.fillStyle='#04060b';y.fillRect(0,0,180,316)}else if(S.fon2&&!LV){const f=fonC(S.fon2-1);y.drawImage(f,(1024-328)/2,0,328,576,0,0,180,316)}else chatS(y,180,316,CALM?2:t);M.pantalla('p2',CH3)}
 // quieto y con algo encima: la mitad de cuadros para no calentar el teléfono
 if((box||seat||tab)&&now-p3L<30)return;const d=Math.min(.1,(now-p3L)/1000);p3L=now;M.paso(d,t);pisa()}
// si el teléfono no llega, baja la resolución del 3D
function calidad3(a){if(!GO||DP3<=1)return;lento=a>.024?lento+1:0;if(lento>140){lento=0;DP3=Math.max(1,DP3-.4);MUNDO.talla(RO.W,RO.H,DP3)}}
