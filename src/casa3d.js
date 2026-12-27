// ===== DEL JUEGO AL MUNDO 3D: pantalla horizontal, controles y sincronización =====
const M3=()=>window.MUNDO&&window.MUNDO.listo?window.MUNDO:null;
// RO: tamaño del juego (siempre horizontal) y conversión de toques cuando la pantalla está girada
const RO={on:0,W:0,H:0,pt(x,y){return this.on?[y,this.H-x]:[x,y]},rect(e){const b=e.getBoundingClientRect();return this.on?{left:b.top,top:this.H-b.right,width:b.height,height:b.width}:b}};
function medir(){const ios=document.documentElement.classList.contains('ios'),a=ios?screen.width:innerWidth,b=ios?screen.height:innerHeight,mx=Math.max(a,b),mn=Math.min(a,b),v=innerWidth<innerHeight,w=ios?(v?mn:mx):innerWidth,h=ios?(v?mx:mn):innerHeight;RO.on=v?1:0;RO.W=v?h:w;RO.H=v?w:h;
 const p=document.createElement('div');p.style.cssText='position:fixed;visibility:hidden;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';document.body.append(p);const c=getComputedStyle(p),[t,r,bo,l]=['Top','Right','Bottom','Left'].map(k=>parseFloat(c['padding'+k])||0);p.remove();
 const s=$('#rot').style,q=v?{sl:t+(ios?14:0),sr:Math.max(0,bo-8),st:0,sb:0}:{sl:Math.max(0,l-6),sr:Math.max(0,r-6),st:t,sb:Math.max(0,bo-8)};s.setProperty('--w',RO.W+'px');s.setProperty('--h',RO.H+'px');for(const k in q)s.setProperty('--'+k,q[k]+'px');s.transform=v?`translateX(${w}px) rotate(90deg)`:'translateZ(0)';RO.sl=q.sl;RO.sr=q.sr;
 const M=window.MUNDO;if(M&&GO){M.talla(RO.W,RO.H,DP3);encuadre()}}
let GO=0,DP3=Math.min(2,devicePixelRatio||1),ES3='',M3p=Promise.resolve();
for(const e of['resize','orientationchange','pageshow'])addEventListener(e,()=>{medir();setTimeout(medir,250)});
const anchoP=()=>Math.min(470,Math.max(330,RO.W*.51))+RO.sr;
// dónde queda el monitor cuando te sientas: q según lo que tapa la pantalla
// los menús se ven dentro del monitor: la imagen del monitor llena la pantalla y el panel va justo encima
let LADO=0;const enMon=t=>!!t&&!!M3()&&enCasa()&&t!=='vida'&&!(t==='act'&&LADO);
const poseP=()=>{const a=Math.max(RO.sl,RO.sr)+6;return{w:(RO.W-a*2)/RO.W*(S.T.mon>2?.885:1),h:.935,x:.5,y:.5}};
function pantallaMon(){const c=M3()?.caja(poseP()),s=$('#rot').style;if(!c)return;for(const k of['x','y','w','h'])s.setProperty('--m'+k,c[k].toFixed(1)+'px');$('#app').classList.toggle('ancho',S.T.mon>2);s.setProperty('--mr',S.T.mon?'3px':Math.round(c.h*.045)+'px')}
const poseV=()=>{const a=RO.sl,b=RO.W*.6;return{w:(b-a)*.97/RO.W,h:.94,x:(a+b)/2/RO.W,y:.5}};
function encuadre(){const M=M3();if(!M)return;if(M.sentado){M.sentar(LV?poseV():poseP(),.01);if(!LV)pantallaMon()}M.corre(tab&&!M.sentado?anchoP()/2:0)}
// ---- lo que se ve: las compras esperan en su caja hasta que las abres
const visto3=()=>{const T={...S.T},V={...S.V};for(const b of S.nb||[]){T[b.k]=b.n;if(b.v)V[b.k]=1;else delete V[b.k]}return{T,V}};
const estado=()=>{const{T,V}=visto3();return{T,V,home:0,fase:phase(),pared:S.dec.wall?WALLC[S.dec.wall]:null,pat:S.dec.pat|0,led:T.led?LEDC[S.dec.led|0]||'#ff3d9a':null,arco:T.led&&!LEDC[S.dec.led|0]?1:0,plq:plqs(),tro:S.tro.length,cajas:(S.nb||[]).map(b=>b.k)}};
function mundo(){const M=window.MUNDO;if(!GO||!M)return;const e=estado(),k=JSON.stringify(e);if(k===ES3)return M3p;ES3=k;return M3p=M.casa(e).then(()=>{if(ES3===k&&GO<2){GO=2;encuadre()}}).catch(x=>{console.warn(x);ES3='';})}
async function arranca(){if(!window.MUNDO)return;try{await MUNDO.init($('#mundo'),{calma:CALM,cerca:c=>{const b=$('#uso');b.hidden=!c;b.textContent=c?c.n:'';$('#mira').classList.toggle('on',!!c)},perdido:()=>{}});GO=1;MUNDO.talla(RO.W,RO.H,DP3);$('#app').classList.add('m3');await mundo();for(let i=0;i<3&&!MUNDO.listo;i++)await mundo()}catch(e){console.warn('sin 3D',e);GO=0;$('#app').classList.remove('m3')}}
// ---- ir a los lugares
const velo=(t,f)=>{const v=$('#velo');v.textContent=t||'';v.classList.add('on');setTimeout(async()=>{try{await f()}catch(e){console.warn('sin cargar',e);toast('No se pudo cargar. Revisa tu conexión.')}finally{setTimeout(()=>v.classList.remove('on'),t?420:120)}},230)};
const enCasa=()=>MUNDO.lugar==='casa',frente3=(k,n)=>{if(k==='dec')return[0,1,2].slice(0,n);const L=C[k].t.length-1;return C[k].t.map((_,i)=>i).filter(i=>i&&(L<=n||i>=S.T[k]||i>L-n)).slice(0,n)};
function aTienda(f){const M=M3();if(!M)return f?.();if(!enCasa())return f?.();velo('',async()=>{const l=document.createElement('canvas');l.width=l.height=512;VC.c=l;await M.tienda({frente:frente3,nom:c=>c==='games'?'Ver juegos':'Ver '+SHN[c].toLowerCase().replace('ram','RAM'),juegos:GAMES.slice(1).map(g=>g.id),tapa:async id=>{for(let i=0;i<40;i++){const e=document.createElement('canvas');e.width=150;e.height=210;e.dataset.g=id;if(tapa(e))return e;await new Promise(r=>setTimeout(r,120))}},vendedor:l});hud();f?.()})}
function aCasa(f){const M=M3();if(!M||enCasa())return f?.();velo('',async()=>{M.volver();ES3='';await mundo();hud();f?.()})}
const VC={c:null,t:0};
// cada panel lleva la cámara a su sitio
function lleva(t){const M=M3();if(!M)return;const ap=$('#app').classList,mon=enMon(t);ap.toggle('mon',mon);if(!mon)ap.remove('ya');if(!t){LADO=0;M.corre(0);if(M.sentado&&!LV)M.parar();return}if(mon){pantallaMon();M.corre(0);if(M.sentado&&ap.contains('ya'))return;M.sentar(poseP(),.75).then(()=>{if(enMon(tab)&&!LV)ap.add('ya')})}else if(M.sentado)M.parar().then(()=>{if(tab===t)M.corre(anchoP()/2)});else M.corre(anchoP()/2)}
const USO={pc:()=>open('pc'),cama:()=>cama(),armario:()=>{vs='ropa';open('vida')},logros:()=>{vs='logros';open('vida')},puerta:()=>modal('Salir','<p>¿A dónde vas?</p>',[['Ir a la tienda',()=>aTienda(),'p'],['Hacer una actividad',()=>{LADO=1;open('act')},'p'],['Quedarme',null,'p']]),gato:()=>gato(),cajas:()=>abreCajas(),casa:()=>aCasa()};
function usar(id){if(!id||LV||MG.on)return;audio();if(id.startsWith('sec:')){const c=id.slice(4).split('#')[0];sub={g:c==='mipc'?'mipc':c==='games'?'games':c==='dec'?'room':C[c].g,c,x:0};return open('tienda')}USO[id]?.()}
function ve(id){const M=M3();if(!M)return usar(id);if(!M.ir(id,()=>usar(id)))usar(id)}
function gato(){const w=S.fl.gat!==S.m;S.fl.gat=S.m;sfx('win');M3()?.cae('pet');if(w){add('mood',4);toast('Píxel ronronea. +4 de ánimo','ok');refresh()}else toast('Píxel se estira y vuelve a dormir')}
function cama(){const a=ACT.find(q=>q[0]==='walk');modal('Descansar',`<p>${S.time?`Te ${S.time===1?'queda 1 día libre':`quedan ${S.time} días libres`} esta semana.`:'Ya usaste todos tus días de esta semana.'}</p>`,[...(S.time?[['Descansar un día (+17 de ánimo, +5 de salud)',()=>A.act('walk'),'p']]:[]),['Dormir hasta la próxima semana',()=>A.next(),'r'],['Volver',null,'p']])}
function abreCajas(){const l=S.nb||[];if(!l.length)return;S.nb=[];sfx('buy');confetti();modal(l.length>1?'Abriste tus cajas':'Abriste tu caja',`<div class="reqs">${l.map(b=>`<div>${art(b.k,S.T[b.k],'',S.V[b.k])}<span><b>${esc(item(b.k)[0])}</b><br><small>${C[b.k].n}</small></span></div>`).join('')}</div>`,[['¡A usarlo!',()=>{const M=M3(),k=l.find(b=>['desk','chair','mon','case','kb','mouse','mic','head','cam','light','deck','rug','plant','pet','neon','wall','led'].includes(b.k));if(M&&k)M.ir('pc')}]]);refresh()}
// una compra llega en caja; las piezas viejas siguen puestas en el cuarto hasta abrirla
function encarga(k,n,v){if(k==='net')return;S.nb=S.nb||[];if(!S.nb.some(b=>b.k===k))S.nb.push({k,n,v:v?1:0})}
// ---- menú de la computadora
const appB=(a,i,n,p,c='')=>`<button class="${c}" data-a="${a}">${i}${n}${punto(p)}</button>`;
const pcUI=()=>{const g=GAMES.find(q=>q.id===setup);return`<div class="barra"><span>Semana ${S.m}</span><b>${S.time?`Te ${S.time===1?'queda 1 día':`quedan ${S.time} días`}`:'Sin días libres'}</b>${ST.slice(0,2).map(([n,k])=>`<span class="nv" aria-label="${n}: ${Math.round(S[k])} %">${ic(k)}<i class="${S[k]<25?'low':S[k]<50?'mid':''}"><u style="width:${S[k]}%"></u></i></span>`).join('')}</div><div class="apps">${S.time?`<button class="vivo" data-a="vivo">${ic('live')}<span>Salir en vivo<small>${g.id==='chat'?g.n:'con '+g.n}</small></span></button>`:`<button class="vivo sig" data-a="next"><span>Siguiente semana<small>Ya usaste todos tus días</small></span></button>`}${appB('tab:canal',tile('star','c2'),'Mi canal',dot('canal'))}${appB('tab:tienda',tile('shop','c1'),'Tienda en línea',dot('tienda'))}${appB('tab:gente',tile('two','c3'),'Amigos',dot('gente'))}${appB('acti',tile('gym','c4'),'Actividades',dot('act'))}${appB('grp:mipc',tile('case'),'Mi PC',0)}${appB('diario',tile('talk','c5'),'Diario',0)}</div>`};
// ---- controles: izquierda camina, derecha mira, un toque usa lo que tocas
{const c=$('#mundo'),J=$('#joy'),P=new Map();const base=()=>{J.style.left='';J.style.top='';J.style.bottom='';J.firstChild.style.transform='';J.style.opacity=''};
c.addEventListener('pointerdown',e=>{const M=M3();if(!M||LV)return;audio();const[x,y]=RO.pt(e.clientX,e.clientY),izq=x<RO.W*.4&&!tab&&![...P.values()].some(p=>p.j);P.set(e.pointerId,{x,y,x0:x,y0:y,t:performance.now(),j:izq,m:0});try{c.setPointerCapture(e.pointerId)}catch{}});
c.addEventListener('pointermove',e=>{const p=P.get(e.pointerId),M=M3();if(!p||!M)return;const[x,y]=RO.pt(e.clientX,e.clientY),dx=x-p.x,dy=y-p.y;p.m=Math.max(p.m,Math.hypot(x-p.x0,y-p.y0));if(p.j){if(p.m<8)return;const a=x-p.x0,b=y-p.y0,d=Math.hypot(a,b),k=Math.min(1,52/d);if(!p.v){p.v=1;Object.assign(J.style,{left:p.x0-56+'px',top:p.y0-56+'px',bottom:'auto',opacity:1})}J.firstChild.style.transform=`translate(${a*k}px,${b*k}px)`;M.joy(a*k/52,b*k/52)}else if(!tab)M.gira(dx*.0052,dy*.0046);p.x=x;p.y=y});
const fin=e=>{const p=P.get(e.pointerId),M=M3();if(!p)return;P.delete(e.pointerId);if(p.j){M?.joy(0,0);base()}if(e.type==='pointerup'&&p.m<10&&performance.now()-p.t<450&&M){if(tab){open('');return}const id=M.toca(p.x0,p.y0);if(id){sfx('tap');ve(id)}}};c.addEventListener('pointerup',fin);c.addEventListener('pointercancel',fin);c.addEventListener('contextmenu',e=>e.preventDefault());
// teclado, para jugar en computadora
const K={},T={w:[0,-1],ArrowUp:[0,-1],s:[0,1],ArrowDown:[0,1],a:[-1,0],ArrowLeft:[-1,0],d:[1,0],ArrowRight:[1,0]},mv=()=>{let x=0,y=0;for(const k in K)if(K[k]){x+=T[k][0];y+=T[k][1]}M3()?.joy(clamp(x,-1,1),clamp(y,-1,1))};addEventListener('keydown',e=>{if(e.target.matches?.('input'))return;if(T[e.key]&&!tab&&!LV){K[e.key]=1;mv()}else if(e.key==='e'&&!tab&&!LV)A.uso()});addEventListener('keyup',e=>{if(T[e.key]){K[e.key]=0;mv()}})}
// ---- un cuadro del mundo: pantallas del monitor, vendedor y cámara
let p3T=0,p3U=0,p3L=0,lento=0,PC3=null,CH3=null;
function cuadro3(dt,t,now){const M=M3();if(!M)return;const seat=M.sentado,box=$('#modal').classList.contains('open')||$('#party').classList.contains('on')||$('#mini').classList.contains('full');
 if(enCasa()&&!LV&&now-p3T>(CALM?1e9*(p3T>0):seat?50:110)){p3T=now;PC3=PC3||cvs(640,360);const x=PC3.getContext('2d');x.setTransform(1.25,0,0,1.25,0,0);if($('#app').classList.contains('mon')){x.fillStyle='#1768c4';x.fillRect(0,0,512,144);x.fillStyle='#fff';x.fillRect(0,144,512,144)}else paint(x,setup,CALM?2:t);M.pantalla('p',PC3)}
 if(visto3().T.mon===4&&now-p3U>400){p3U=now;CH3=CH3||cvs(180,316);const y=CH3.getContext('2d');y.setTransform(1,0,0,1,0,0);chatS(y,180,316,CALM?2:t);M.pantalla('p2',CH3)}
 if(!enCasa()&&VC.c&&now-VC.t>50){VC.t=now;const g=rig('v',CLK,0),x=VC.c.getContext('2d');g.step(.05,80,1);x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,512,512);x.scale(5.12,5.12);x.translate(0,-2);g.draw(x);M.vendedor()}
 // quieto y con algo encima: la mitad de cuadros para no calentar el teléfono
 if((box||seat&&!LV||tab)&&now-p3L<30)return;const d=Math.min(.1,(now-p3L)/1000);p3L=now;M.paso(d,t)}
// si el teléfono no llega, baja la resolución del 3D
function calidad3(a){if(!GO||DP3<=1)return;lento=a>.024?lento+1:0;if(lento>140){lento=0;DP3=Math.max(1,DP3-.4);MUNDO.talla(RO.W,RO.H,DP3)}}
