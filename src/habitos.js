// ===== VIDA DE STREAMER ===== el horario y la costumbre, la comida y la gente que vuelve siempre
// ---- día de la semana y hora: no es lo mismo un martes por la mañana que un sábado por la noche
const DSEM=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'],dSem=(m=S.m)=>(m-1)%7,finde=()=>dSem()>4;
// público según el momento (S.time: 1 noche, 2 tarde, 3 mañana). En una semana completa el promedio queda en 1. La costumbre va de -5 % a +10 %
const HFP=[.85,1.2,1,.85],HABX=5,horaF=()=>HFP[clamp(S.time,0,3)]*(finde()?1.12:.96),habF=()=>.95+S.hab[clamp(S.time,0,3)]*.03,horF=()=>horaF()*habF(),
 horT=()=>{const f=horaF();return f>1.1?'Mucha gente conectada':f>.94?'Hay gente conectada':'Poca gente conectada'},
 habT=()=>{const h=S.hab[clamp(S.time,0,3)];return h>=3?'Tu público te espera a esta hora':h?'Tu público empieza a conocer este horario':'Transmite varios días a esta hora y tu público se acostumbra'},
 horUI=()=>S.time?`<div class="hor"><b>${DSEM[dSem()]}, ${MOM()}</b><span>${horT()}</span><span class="lv">${Array.from({length:HABX},(_,i)=>`<i class="${i<S.hab[S.time]?'on':''}"></i>`).join('')}</span><small>${habT()}</small></div>`:'';
// al dormir: cada momento en que transmitiste suma costumbre; los demás la pierden de a poco
function cierraHab(){for(let i=1;i<4;i++){const a=S.hab[i],n=S.hbh[i]?Math.min(HABX,a+1):Math.max(0,a-1);S.hab[i]=n;if(a<3&&n>2)aviso(['','Tu público ya te espera por la noche','Tu público ya te espera por la tarde','Tu público ya te espera por la mañana'][i])}S.hbh=[0,0,0,0]}

// ---- comer: S.lle es qué tan lleno estás y S.com las comidas que quedan en la heladera
const SUPER=18,SUPN=8,PIZZA=9,hambre=n=>{S.lle=clamp(S.lle-n,0,100)},conH=()=>S.lle<25;
function come(n,a){S.lle=clamp(S.lle+n,0,100);add('mood',a);add('health',1.5);sfx('win')}
// lo que se ofrece al abrir la heladera. Al terminar, la puerta se cierra sola
const cierraH=()=>{if(window.MUNDO?.abierto?.[1])abreH(0)};
function cocina(){const lle=S.lle>85;
 modal('Tu heladera',`<p>${S.com?S.com===1?'Queda una comida.':`Quedan ${S.com} comidas.`:'No queda nada que alcance para una comida.'} ${lle?'No tienes hambre.':conH()?'Te mueres de hambre.':''}</p><div class="bar ${conH()?'low':''}"><i style="width:${S.lle}%"></i></div>`,[
 ['Comer algo',()=>{S.com--;come(50,2);toast('Comiste algo rico','ok');refresh();cierraH()},'r',!S.com||lle],
 [`Hacer el súper: ${SUPN} comidas ($${SUPER})`,()=>{S.money-=SUPER;S.com+=SUPN;sfx('buy');log(`Hice el súper por ${usd(SUPER)}.`);refresh();cocina()},'p',S.money<SUPER||S.com>SUPN],
 [`Pedir una pizza ($${PIZZA})`,()=>{S.money-=PIZZA;come(60,5);log('Pedí una pizza. Llegó tibia, pero me alegró el día.');toast('Llegó tu pizza','ok');refresh();cierraH()},'p',S.money<PIZZA||lle],
 ['Cerrar la heladera',cierraH,'p']]);$('#modal .box').classList.add('dos')}
// al despertar: acostarse con hambre se nota, y nadie se queda sin comer por falta de dinero
function cierraCom(){if(S.lle<20){F(-4,-5);log('Me acosté con hambre y dormí mal.','no')}hambre(20);if(!S.com&&S.money<SUPER&&S.lle<50){S.com=2;log('Un amigo me dejó comida en la puerta.','ok')}if(conH())aviso('Tienes hambre: abre la heladera','no')}
// descansar un rato sin terminar el día: así puedes esperar a la noche para transmitir
function siesta(){if(S.time<2)return;const f=()=>{S.time--;hambre(12);F(6,3);S.over=Math.max(0,S.over-.3);log('Descansé un rato.');refresh()};CALM||!M3()?f():velo($L('Descansando…'),async()=>f())}
function aLaCama(){if(S.time<2)return next();modal('Tu cama',`<p>${DSEM[dSem()]}, ${MOM()}.</p>`,[[S.time>2?'Descansar hasta la tarde':'Descansar hasta la noche',siesta,'r'],['Dormir hasta mañana',()=>next()],['Seguir despierto',null,'p']])}

// ---- gente fiel: espectadores que vuelven y cuentan su vida de un día para otro
// cada historia: [lo que escribe, lo que le contestas, días hasta el siguiente mensaje]
const VIDF=[
[['Mañana tengo examen y no estudié nada :susto:','¡Cierra el directo y a estudiar! Aquí te esperamos.',2],['¡Aprobé el examen! :copa:','¡Sabía que podías! Felicidades.']],
[['Hoy perdí mi trabajo. Vine a distraerme un rato :llora:','Lo siento mucho. Yo también empecé así.',4],['Mañana tengo una entrevista, deséenme suerte :rayo:','¡Toda la suerte! Cuéntanos cómo te va.',2],['¡Me dieron el trabajo! :copa:','¡Qué alegría! Hoy celebramos contigo.']],
[['Adopté un gato y no sé qué nombre ponerle :ojos:','¡Que lo vote el chat!',3],['El gato ya tiene nombre: le puse como tu canal :jaja:','¡Qué honor! Dale un abrazo de mi parte.']],
[['Me mudo de ciudad y no conozco a nadie allá','Aquí ya tienes gente que te conoce.',4],['Hice una amistad en la ciudad nueva, ¡y también te mira! :cora:','¡Un saludo enorme para ustedes!']],
[['Estoy pensando en abrir mi propio canal','¡Hazlo! Empieza con lo que tengas.',3],['Hice mi primer directo y vinieron tres personas :wow:','Yo empecé igual. ¡Sigue así!',5],['¡Ya tengo 50 seguidores! Gracias por animarme :cora:','¡Eso se celebra! El mérito es tuyo.']],
[['Estoy en el hospital, nada grave. Tu directo me acompaña','Recupérate pronto. Hoy te hacemos compañía.',3],['¡Ya estoy en casa! Gracias por la compañía :cora:','¡Qué buena noticia! Te extrañamos.']]],
 FIX=5,nuevaF=n=>({n,v:1,a:3,i:-1,p:0,d:0,e:[]}),
 // quién de tu gente vino hoy y cuándo va a escribir
 vienen=()=>S.fie.filter(()=>R01()<.8).slice(0,3).map((f,i)=>({f,t:14+i*30+R01()*14}));
// qué escribe: su historia, si faltaste, o un saludo
function fielD(f){if(f.i<0&&f.v>2&&R01()<.6){const l=VIDF.map((_,i)=>i).filter(i=>!f.e.includes(i)&&!S.fie.some(x=>x.i===i));if(l.length){f.i=pick(l);f.p=0;f.d=S.m}}
 if(f.i>=0&&S.m>=f.d){const q=VIDF[f.i][f.p];return{m:q[0],r:q[1],h:1}}
 const fal=S.ud?S.m-S.ud:0;if(fal>1&&!LV.af){LV.af=1;return{m:fal>2?'¡Volviste! Pensé que habías dejado el canal':'Ayer no hubo directo, ¿todo bien?',r:'Todo bien, necesitaba descansar. ¡Gracias por preguntar!'}}
 if(S.hab[S.time]>2)return{m:S.time===1?'Ya cené y aquí estoy, como siempre :cora:':'Aquí estoy, como siempre a esta hora :cora:',r:'¡Qué bueno verte otra vez!'};
 return{m:pick(['¿Cómo va el día?','¡Otra vez por aquí! :pulgar:','Hoy necesitaba reírme un rato']),r:'¡Qué bueno verte otra vez!'}}
function fielVive(){const L=LV,q=L.fi?.[0];if(!q||L.t<q.t||L.mini)return;L.fi.shift();const d=fielD(q.f);chatAdd('q',d.m,q.f.n,1);const o=L.chat[L.chat.length-1];o.fi=q.f;o.fd=d;o.el.classList.add('fi');if(d.h)(L.fq=L.fq||[]).push(q.f)}
// al contestarle
function fielR(o){const f=o.fi,d=o.fd,L=LV;L.fq=(L.fq||[]).filter(x=>x!==f);S.st.rep++;f.a=Math.min(10,f.a+1);add('car',.3*aire(L));add('mood',.6);hy(9);sfx('coin');chatAdd('yo',`@${f.n} ${d.r}`);sube('cora',3);
 if(!d.h)return;const s=VIDF[f.i];if(f.p<s.length-1){f.d=S.m+s[f.p][2];f.p++;return}
 /* fin de la historia: lo agradece con una donación y trae gente */f.e=[...f.e,f.i].slice(-VIDF.length+1);f.i=-1;f.a=Math.min(10,f.a+2);L.fol+=(3+L.v*.05)*aire(L);log(`${f.n} me contó una buena noticia en el chat.`,'ok');ola('bien',3);setTimeout(()=>LV===L&&donate(f.n),900)}
// al terminar un directo: si no contestaste a lo que te contaban se enfría, y puede sumarse alguien nuevo. Devuelve el aviso para el resumen
function fielFin(L,p){let t='';for(const{f}of L.fv||[])f.v++;for(const f of L.fq||[])f.a--;
 if(L.gt&&p>.5&&S.fie.length<FIX&&S.st.streams>1&&R01()<.4){const n=L.gt.slice(0,8).find(n=>!S.fie.some(f=>f.n===n));if(n){S.fie.push(nuevaF(n));t=`<p class="good">${esc(n)} ya es parte de tu gente fiel.</p>`;log(`${n} empezó a venir a todos mis directos.`,'ok')}}return t}
function cierraFiel(){if(S.ud&&S.m-S.ud>5)for(const f of S.fie)f.a--;for(const f of S.fie.filter(f=>f.a<1))log(`${f.n} dejó de venir a mis directos.`,'no');S.fie=S.fie.filter(f=>f.a>0)}
const fielUI=()=>`<p class="sec">Tu gente fiel</p>${S.fie.map(f=>`<div class="li"><span class="avf">${avaChat(f.n)}</span><span class="g"><h3>${esc(f.n)}</h3><span class="mut">${f.i>=0&&f.p?'Tiene algo que contarte':f.v>1?`Vino a ${f.v} directos`:'Acaba de sumarse'}</span><span class="bar ${f.a<3?'low':''}"><i style="width:${f.a*10}%"></i></span></span></div>`).join('')||'<p class="mut">Si transmites seguido, habrá gente que vuelva siempre. Contéstale en el chat para que no se vaya.</p>'}`;
// lo que dice el chat según el día, la hora y cómo estás
const chatDia=()=>{const d=dSem(),t=S.time;return[...(d===0?['lunes otra vez, gracias por la compañía']:[]),...(d===4?['¡por fin viernes! :rayo:']:[]),...(d>4?['los fines de semana me quedo hasta el final :cora:']:[]),...(t===3&&d<5?['te veo a escondidas en el trabajo :ojos:','desayunando con tu directo']:[]),...(t===1&&d!==4&&d!==5?['mañana madrugo, pero me quedo un rato más']:[]),...(conH()?['¿ya comiste hoy?','se escuchó tu panza :jaja:']:[])]};
// partidas guardadas
function limpHab(d){const L=(v,x)=>[0,1,2,3].map(i=>clamp(v?.[i]|0,0,x));S.hab=L(d.hab,HABX);S.hbh=L(d.hbh,1);S.lle=d.lle===undefined?80:clamp(+d.lle||0,0,100);S.com=d.com===undefined?6:clamp(d.com|0,0,20);S.ud=clamp(d.ud|0,0,S.m);
 S.fie=(Array.isArray(d.fie)?d.fie:[]).filter(f=>f&&CHN.includes(f.n)).slice(0,FIX).map(f=>{const i=VIDF[f.i]?f.i|0:-1;return{n:f.n,v:Math.max(1,f.v|0),a:clamp(f.a|0,0,10),i,p:i<0?0:clamp(f.p|0,0,VIDF[i].length-1),d:+f.d||0,e:(Array.isArray(f.e)?f.e:[]).filter(x=>VIDF[x])}})}
