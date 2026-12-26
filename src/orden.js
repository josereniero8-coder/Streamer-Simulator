// ===== ORDEN DEL JUEGO: DESBLOQUEOS, AVISOS, ACTIVIDADES Y REPETIR SEMANA =====
// lo que aparece con el avance: id, condición, nombre, cómo se consigue, dónde se ve
const UNL=[['mas',()=>S.m>1,'Más actividades','Pasa a la semana 2','act'],['top',()=>S.fol>=30,'Ranking','Llega a 30 seguidores','gente:top'],['neg',()=>S.lvl>0||S.fol>=300,'Negocio','Hazte afiliado','canal:negocio'],['eq',()=>S.fol>=300,'Equipo','Llega a 300 seguidores','canal:negocio'],['copa',()=>S.fol>=100,'Torneos','Llega a 100 seguidores','act'],['marca',()=>S.fol>=500,'Tu marca','Llega a 500 seguidores','canal:negocio']];
const un=k=>S.un.includes(k),nuevo=w=>S.nu.some(n=>n===w||n.startsWith(w+':'));
function unlock(){for(const[k,f,n,,w]of UNL)if(!un(k)&&f()){S.un.push(k);marca(w);S.nk=[...(S.nk||[]),k];log(`Desbloqueé algo nuevo: ${n.toLowerCase()}.`,'ok');aviso(`Desbloqueaste: ${n}`,'nw')}}
const marca=w=>{if(!S.nu.includes(w))S.nu.push(w)},punto=c=>c?'<i class="pto" title="Hay algo nuevo"></i>':'',
 tagN=k=>S.nk?.includes(k)?'<em class="nuevo">Nuevo</em>':'',
 // cosas que esperan un toque: cobrar una meta o pedir el ascenso
 listo=()=>{const q=goalAt(S.goal);return!!(q&&q[1](S)>=q[2])||S.lvl<LV_R.length&&reqOk()&&S.m>=S.ask},
 dot=w=>nuevo(w)||(w==='canal'||w==='canal:progreso')&&listo();
let vis='';
// al salir de una sección lo nuevo deja de ser nuevo
function visto(w){if(vis&&vis!==w){const v=vis;S.nk=(S.nk||[]).filter(k=>UNL.find(u=>u[0]===k)?.[4]!==v)}S.nu=S.nu.filter(n=>n!==w);vis=w}
const donde=()=>tab==='canal'?'canal:'+cs:tab==='gente'?'gente:'+gs:tab==='vida'?'vida:'+vs:tab;

// ---- avisos: de a uno, encima del diario; los logros esperan su turno
const TQ=[];let tE=null,tT=0;
function show(m,c,ms){clearTimeout(tT);tE?.remove();const d=tE=document.createElement('div');d.className='toast '+c;d.textContent=m;$('#toasts').append(d);tT=setTimeout(()=>{d.remove();if(tE===d)tE=null;tT=setTimeout(pump,120)},ms)}
function pump(){if(tE||!TQ.length)return;if(LV||MG.on||$('#modal').classList.contains('open')||$('#party').classList.contains('on')){clearTimeout(tT);tT=setTimeout(pump,400);return}show(...TQ.shift(),1900)}
function toast(m,c=''){show(m,c,2200)}
function aviso(m,c='ok'){const l=TQ.filter(t=>t[1]===c&&/^Logro/.test(t[0]));if(/^Logro/.test(m)&&l.length>1){const i=TQ.indexOf(l[l.length-1]),k=+(TQ[i][0].match(/^Logros: (\d+)/)?.[1]||1);TQ[i]=[`Logros: ${k+1} más`,c]}else TQ.push([m,c]);if(!tE)pump()}

// ---- actividades en tarjetas: lo que ganas, lo que cuesta
const GN={clip:['Más público en tu próximo directo'],char:['Reputación',['mood',14]],meet:['Un amigo nuevo'],party:['Amistad',['mood',14]],gym:[['health',11],['mood',5]],walk:[['mood',17],['health',5]],doc:[['health',22]],psy:[['mood',24]],trip:[['mood',32],['health',6]],train:[['skill',7]],voice:[['car',8]],gig:['Entre $90 y $160'],fix:['Permite el soporte técnico'],cafe:['$180 por semana, ocupa 2 días'],tec:['$380 por semana, ocupa 2 días'],quit:['Recuperas tus 5 días']},
 STN={mood:'Ánimo',health:'Salud',car:'Carisma',skill:'Habilidad'},TARDE=['voice','trip','fix','cafe','tec'],MASN={voice:1,fix:1,cafe:1,trip:1};
const cards=q=>{const l=ACT.filter(a=>q.includes(a[1])&&a[6]()&&(un('mas')||!TARDE.includes(a[0])));return l.length?`<div class="cards">${l.map(a=>{const c=a[5](),g=GN[a[0]]||[a[3]],no=S.time<a[4]?'Sin días libres':c&&S.money<c?`Te faltan ${usd(c-S.money)}`:'',rec=g.some(x=>Array.isArray(x)&&(x[0]==='mood'||x[0]==='health')&&S[x[0]]<35);return`<button class="card ${rec&&!no?'rec':''}" data-a="act:${a[0]}" ${no?'disabled':''}>${tile(AI[a[0]],'c'+ACT.indexOf(a)%6)}<h3>${a[2]}${MASN[a[0]]?tagN('mas'):''}</h3><span class="gn">${g.map(x=>Array.isArray(x)?`<span aria-label="${STN[x[0]]}">${ic(x[0])}+${x[1]}</span>`:`<span>${x}</span>`).join('')}</span><span class="cs">${no||[a[4]?'1 día':GN[a[0]].length>1||a[1]==='vida'?'No gasta días':'',c?usd(c):''].filter(Boolean).join(', ')}</span></button>`}).join('')}</div>`:''};
const actUI=()=>`<div class="tip dias"><b>${S.time?`Te ${S.time===1?'queda 1 día':`quedan ${S.time} días`} esta semana`:'No te quedan días esta semana'}</b>${S.time?'':'<button class="btn" data-a="next">Siguiente semana</button>'}</div><p class="sec">Tu canal</p>${cards(['canal'])}${un('copa')?cupUI():''}<p class="sec">Cuidarte y aprender</p>${cards(['vida'])}<p class="sec">Amigos</p>${cards(['gente'])}<p class="sec">Trabajo: ${JOBS[S.job].n.toLowerCase()}</p>${cards(['job'])}`;

// ---- tu imagen y tu sonido, dentro de la tienda
const porque=()=>{const q=stream();return q.by==='net'?'Te limita el internet':q.by==='cpu'?'Te limita la PC':'La mejor imagen posible'},
 calUI=()=>{const r=RES[stream().i],k=(c,t,d)=>{const m=C[c].t.length-1,n=S.T[c];return`<button class="li" data-a="goto:${c}">${tile(c,'c'+Object.keys(C).indexOf(c)%6)}<span class="g"><h3>${t}</h3><span class="mut">${d}</span><span class="lv">${C[c].t.map((_,i)=>`<i class="${i<=n?'on':''}"></i>`).join('')}</span></span><span class="end ${n<m?'blue':'good'}">${n<m?'Mejorar':'Máximo'}</span></button>`};return`<div class="air"><div><span>Imagen</span><b>${r[0]}</b></div><div><span>Fluidez</span><b>${r[1]}</b></div><div><span>Sonido</span><b>${SON()}</b></div></div><p class="tip">${porque()}.</p>${k('cam','Cámara',['Borrosa y pixelada','Se te ve bien','Muy nítida','Calidad de cine'][S.T.cam])}${k('mic','Micrófono',['Suena a lata','Voz clara','Voz limpia y cálida','Calidad de radio'][S.T.mic])}${k('light','Iluminación',['Cara oscura','Cara iluminada','Luz suave','Luz de estudio'][S.T.light])}${k('net','Internet',C.net.t[S.T.net][2])}${k('cpu','Procesador',item('cpu')[0])}${k('gpu','Gráfica',item('gpu')[0])}`},
 SON=()=>['Malo','Bueno','Muy bueno','De radio'][S.T.mic];

// ---- Mi canal: Progreso y Negocio
const NIV=[[0,'Donaciones directas','Desde el primer día'],[1,'Suscripciones','Recibes $2,50 al mes por cada una'],[1,'Anuncios','Pagan según tu público'],[2,'Mejor reparto','Recibes $3,50 por suscripción'],[2,'Insignia de socio','Más gente te descubre'],[3,'Reparto de oro','Recibes $4 por suscripción y un premio de $5000'],[4,'Portada de la plataforma','Recibes $4,50 por suscripción y 10 % más de público'],[5,'Leyenda del streaming','Recibes $5 por suscripción y 20 % más de público']],
 nivL=(l,no)=>l.map(([,t,d])=>`<div class="li ${no?'lock':''}">${tile(no?'lock':'star')}<span class="g"><h3>${t}</h3><span class="mut">${d}</span></span></div>`).join('');
const CANO={
progreso:()=>{const l=S.lvl,q0=goalAt(S.goal),v=q0?Math.min(q0[1](S),q0[2]):0,mx=Math.max(1,...S.hist.map(h=>h.v)),px=UNL.find(u=>!un(u[0])),tiene=NIV.filter(n=>n[0]<=l),sig=NIV.filter(n=>n[0]===l+1);return`<div class="lvl l${l}"><span>Tu nivel</span><b>${LV_N[l]}</b></div>
${l<LV_R.length?`<p class="sec">Para ser ${LV_N[l+1].toLowerCase()}</p>${LV_R[l].map(([n,f,m])=>{const v=f(S),o=v>=m;return prog(n,`${o?'Listo: ':''}${v<10&&v%1?v.toFixed(1).replace('.',','):fmt(v)} de ${fmt(m)}`,v/m*100,o?'done':'')}).join('')}<button class="btn w" style="margin-top:8px" data-a="apply" ${reqOk()&&S.m>=S.ask?'':'disabled'}>${S.m<S.ask?`Puedes volver a intentarlo en la semana ${S.ask}`:reqOk()?'Enviar solicitud':'Aún no cumples todo'}</button><p class="mut" style="margin:10px 14px">Cuentan las últimas 4 semanas. Cada directo suma 2 horas y 1 día.</p>`:''}
${q0?`<p class="sec">Tu meta</p><button class="mission" data-a="goal">${tile('cup','c2')}<span class="g"><h3>${q0[0]}</h3><span class="bar"><i style="width:${v/q0[2]*100}%"></i></span><span class="${v>=q0[2]?'good':'mut'}">${v>=q0[2]?`Toca para cobrar ${usd(q0[3])}`:`${fmt(v)} de ${fmt(q0[2])}. Premio: ${usd(q0[3])}`}</span></span></button>`:''}
<p class="sec">Tus números</p><div class="grid2">${[['Seguidores',fmt(S.fol)],['Suscriptores',fmt(S.subs)],['Récord de público',fmt(S.st.best)],['Ganado en total',usd(S.st.earn)]].map(([n,v],i)=>`<div class="stat k${i}"><p>${n}</p><p class="big">${v}</p></div>`).join('')}</div>${prog('Reputación',Math.round(S.rep)+' %',S.rep,S.rep<35?'low':'')}
${S.hist.length?`<details><summary>Tus últimos directos</summary>${S.hist.slice(-6).reverse().map(h=>prog(esc(GAMES.find(x=>x.id===h.g)?.n||''),fmt(h.v)+' de promedio',h.v/mx*100)).join('')}</details>`:''}
${sig.length||px?`<p class="sec">Lo que viene</p>${px?`<div class="li lock">${tile('lock')}<span class="g"><h3>${px[2]}</h3><span class="mut">${px[3]}</span></span></div>`:''}${nivL(sig,1)}`:''}<details><summary>Lo que ya ganas por tu nivel</summary>${nivL(tiene)}</details>`},
negocio:()=>{const c=S.con;return`${S.lvl?`<p class="sec">Saldo en la plataforma ${tagN('neg')}</p>${prog('Pago mínimo de $50',usd(S.bal),S.bal/50*100,S.bal>=50?'done':'')}<p class="mut">Se paga cada 4 semanas si llegas al mínimo. Si no, se acumula.</p>`:''}<p class="sec">Patrocinio</p>${c?`<h3 style="padding-top:8px">${c.b}: ${usd(c.p)}</h3>${prog(`Directos con ${fmt(c.v)} espectadores o más`,`${c.k} de ${c.n}`,c.k/c.n*100)}`:`<p class="mut">${S.lvl?'Sin contrato. Las ofertas llegan al avanzar el tiempo.':'Las marcas solo buscan canales afiliados.'}</p>`}${un('marca')?brandUI():''}${un('eq')?`<p class="sec">Tu equipo ${tagN('eq')}</p>${teamUI()}`:''}`}};

// ---- pantalla principal: botón de directo, actividades y lo último del diario
function hub(){const g=GAMES.find(q=>q.id===setup),l=S.log.slice(-6).reverse();
 $('#hub').innerHTML=S.time?`<button class="vivo" data-a="vivo">${ic('live')}<span><b>Salir en vivo</b><small>${g.id==='chat'?g.n:'con '+g.n}</small></span></button><button class="acti" data-a="acti">${ic('gym')}<b>Actividades</b>${punto(dot('act'))}</button>`:`<button class="vivo sig" data-a="next"><span><b>Siguiente semana</b><small>Ya usaste todos tus días</small></span></button><button class="acti" data-a="acti">${ic('gym')}<b>Actividades</b>${punto(dot('act'))}</button>`;
 $('#log').innerHTML=`<span class="lh"><b>Diario</b><span>Ver todo</span></span>${l.map(x=>`<span class="ln ${x.c}">${esc(x.t)}</span>`).join('')}`}
function diario(){const G=[];for(const l of S.log){const t='Semana '+l.m;if(!G.length||G[G.length-1].t!==t)G.push({t,l:[]});G[G.length-1].l.push(l)}return`<div id="dia">${G.map(x=>`<article><h2>${x.t}</h2>${x.l.map(l=>`<p class="${l.c}">${esc(l.t)}</p>`).join('')}</article>`).join('')}</div>`}

// ---- repetir semana: se apunta lo que gastó un día y se vuelve a hacer de una vez
const apunta=o=>{S.wk=[...S.wk,o].slice(-9)},okW=o=>o&&(o.k==='live'?GAMES.some(g=>g.id===o.g):o.k==='act'?ACT.some(a=>a[0]===o.g&&a[4]):o.k==='am'?[0,1].includes(o.n):0),
 limpW=l=>(Array.isArray(l)?l:[]).filter(okW).slice(-9).map(o=>o.k==='am'?{k:'am',f:Number(o.f)||0,n:o.n}:{k:o.k,g:o.g,...(Number(o.f)?{f:Number(o.f)}:{})}),
 puedeRep=()=>S.pw.length>0&&S.time>0&&!tab&&S.m>1;
const nomW=o=>o.k==='live'?`Directo: ${GAMES.find(g=>g.id===o.g).n}`:o.k==='act'?ACT.find(a=>a[0]===o.g)[2]:o.n?'Consejos de un amigo':'Jugar con un amigo';
function repetir(){if(!puedeRep())return;const l=S.pw.slice(0,S.time),c=l.reduce((a,o)=>a+(o.k==='act'?ACT.find(q=>q[0]===o.g)[5]():0),0),n={};for(const o of l){const t=nomW(o);n[t]=(n[t]||0)+1}
 modal('Repetir semana',`<p>Harás lo mismo que la semana anterior:</p><ul class="rep">${Object.entries(n).map(([t,k])=>`<li><span>${esc(t)}</span><b>${k>1?k+' veces':'1 día'}</b></li>`).join('')}</ul><p class="mut">${c?`Cuesta ${usd(c)}. `:''}Los directos se resuelven solos y traen algo menos de público que si los juegas.</p>`,[['Repetir',()=>hazRep(l),'r'],['Elegir día por día',null,'p']])}
function hazRep(l){const a={fol:S.fol,money:S.money,bal:S.bal,mood:S.mood,health:S.health},no=[];let cel=0,n=0;
 for(const o of l){if(!S.time)break;let ok=0;
  if(o.k==='live'){if(S.health<12)no.push('Un directo: necesitas descansar');else if(!S.games.includes(o.g)||!canPlay(GAMES.find(g=>g.id===o.g)))no.push(`${nomW(o)}: ya no puedes jugarlo`);else{const f=fr().find(p=>p.id===o.f);guest=f&&f.q>=35&&f.c!==S.m?f.id:0;const s=setup;setup=o.g;cel=Math.max(cel,rapido(2)||0);setup=s;ok=1}}
  else if(o.k==='act')ok=haz(o.g);else{const f=fr().find(p=>p.id===o.f)||fr()[0];if(f){conAmigo(f,o.n);ok=1}}
  if(ok)n++;else if(o.k!=='live')no.push(`${nomW(o)}: esta semana no se pudo`)}
 guest=0;refresh();const d=(k,v,u)=>{const x=Math.round(S[k]-a[k]);return[v,(x>0?'+':x<0?'-':'')+(u?usd(Math.abs(x)):fmt(Math.abs(x)))]};
 const fin=f=>()=>cel?party(`¡${fmt(cel)} seguidores!`,CEL[cel],'me',f):f();
 modal('Tu semana',`<div class="grid2">${[d('fol','Seguidores'),d('money','Dinero',1),d('mood','Ánimo'),d('health','Salud')].map(([t,v],i)=>`<div class="stat k${i}"><p>${t}</p><p class="big">${v}</p></div>`).join('')}</div>${S.lvl&&S.bal>a.bal?`<p class="mut">Saldo de la plataforma: +${usd(S.bal-a.bal)}</p>`:''}${no.length?`<p class="bad">${no.map(esc).join('. ')}.</p>`:''}${S.time?`<p class="mut">Te ${S.time===1?'queda 1 día libre':`quedan ${S.time} días libres`}.</p>`:''}`,S.time?[['Usar los días que quedan',fin(()=>{}),'r'],['Siguiente semana',fin(next),'p']]:[['Siguiente semana',fin(next),'r'],['Quedarme en esta semana',fin(()=>{}),'p']])}
const CEL={100:'Ya no caben en tu cuarto.',1000:'Te llegó la placa de bronce.',1e4:'Te llegó la placa de plata.',1e5:'Te llegó la placa de oro.',1e6:'Te llegó la placa de diamante.',1e7:'Eres parte de la historia.'};
