// ===== ORDEN DEL JUEGO: DESBLOQUEOS Y AVISOS =====
// lo que aparece con el avance: id, condición, nombre, cómo se consigue, dónde se ve
const UNL=[['top',()=>S.fol>=30,'Ranking','Llega a 30 seguidores','gente:top'],['neg',()=>S.lvl>0||S.fol>=300,'Negocio','Hazte afiliado','canal:negocio'],['eq',()=>S.fol>=300,'Equipo','Llega a 300 seguidores','canal:negocio'],['marca',()=>S.fol>=500,'Tu marca','Llega a 500 seguidores','canal:negocio']];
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

// ---- conocer a otro streamer: gasta una parte del día
const buscaUI=()=>{const no=S.time<1?'Ya es hora de dormir':fr().length>7?'Ya tienes 8 amigos':'';return`<div class="cards"><button class="card" data-a="meet" ${no?'disabled':''}>${tile('two','c2')}<h3>Buscar streamers</h3><span class="gn"><span>Un amigo nuevo</span></span><span class="cs">${no||'Ocupa la '+MOM()}</span></button></div>`};

// ---- tu imagen y tu sonido, dentro de la tienda
const porque=()=>{const q=stream();return q.by==='net'?'Te limita el internet':q.by==='cpu'?'Te limita la PC':'La mejor imagen posible'},
 calUI=()=>{const r=RES[stream().i],k=(c,t,d)=>{const m=C[c].t.length-1,n=S.T[c];return`<button class="li" data-a="goto:${c}">${tile(c,'c'+Object.keys(C).indexOf(c)%6)}<span class="g"><h3>${t}</h3><span class="mut">${d}</span><span class="lv">${C[c].t.map((_,i)=>`<i class="${i<=n?'on':''}"></i>`).join('')}</span></span><span class="end ${n<m?'blue':'good'}">${n<m?'Mejorar':'Máximo'}</span></button>`};return`<div class="air"><div><span>Imagen</span><b>${r[0]}</b></div><div><span>Fluidez</span><b>${r[1]}</b></div><div><span>Sonido</span><b>${SON()}</b></div></div><p class="tip">${porque()}.</p>${k('cam','Cámara',['Borrosa y pixelada','Se te ve bien','Muy nítida','Calidad de cine'][S.T.cam])}${k('mic','Micrófono',['Suena a lata','Voz clara','Voz limpia y cálida','Calidad de radio'][S.T.mic])}${k('light','Iluminación',['Cara oscura','Cara iluminada','Luz suave','Luz de estudio'][S.T.light])}${k('net','Internet',C.net.t[S.T.net][2])}${k('cpu','Procesador',item('cpu')[0])}${k('gpu','Gráfica',item('gpu')[0])}`},
 SON=()=>['Malo','Bueno','Muy bueno','De radio'][S.T.mic];

// ---- Mi canal: Progreso y Negocio
const NIV=[[0,'Donaciones directas','Desde el primer día'],[1,'Suscripciones','Recibes $2,50 cada 7 días por cada una'],[1,'Anuncios','Pagan según tu público'],[2,'Mejor reparto','Recibes $3,50 por suscripción'],[2,'Insignia de socio','Más gente te descubre'],[3,'Reparto de oro','Recibes $4 por suscripción y un premio de $5000'],[4,'Portada de Livaro','Recibes $4,50 por suscripción y 10 % más de público'],[5,'Leyenda del streaming','Recibes $5 por suscripción y 20 % más de público']],
 nivL=(l,no)=>l.map(([,t,d])=>`<div class="li ${no?'lock':''}">${tile(no?'lock':'star')}<span class="g"><h3>${t}</h3><span class="mut">${d}</span></span></div>`).join('');
const CANO={
progreso:()=>{const l=S.lvl,q0=goalAt(S.goal),v=q0?Math.min(q0[1](S),q0[2]):0,mx=Math.max(1,...S.hist.map(h=>h.v)),px=UNL.find(u=>!un(u[0])),tiene=NIV.filter(n=>n[0]<=l),sig=NIV.filter(n=>n[0]===l+1);return`<div class="lvl l${l}"><span>Tu nivel</span><b>${LV_N[l]}</b></div>
${l<LV_R.length?`<p class="sec">Para ser ${LV_N[l+1].toLowerCase()}</p>${LV_R[l].map(([n,f,m])=>{const v=f(S),o=v>=m;return prog(n,`${o?'Listo: ':''}${v<10&&v%1?v.toFixed(1).replace('.',DEC):fmt(v)} de ${fmt(m)}`,v/m*100,o?'done':'')}).join('')}<button class="btn w" style="margin-top:8px" data-a="apply" ${reqOk()&&S.m>=S.ask?'':'disabled'}>${S.m<S.ask?`Puedes volver a intentarlo el día ${S.ask}`:reqOk()?'Enviar solicitud':'Aún no cumples todo'}</button><p class="mut" style="margin:10px 14px">Cuentan los últimos 7 días. Suman las horas que pases en vivo, hasta 12 por directo.</p>`:''}
${q0?`<p class="sec">Tu meta</p><button class="mission" data-a="goal">${tile('cup','c2')}<span class="g"><h3>${q0[0]}</h3><span class="bar"><i style="width:${v/q0[2]*100}%"></i></span><span class="${v>=q0[2]?'good':'mut'}">${v>=q0[2]?`Toca para cobrar ${usd(q0[3])}`:`${fmt(v)} de ${fmt(q0[2])}. Premio: ${usd(q0[3])}`}</span></span></button>`:''}
<p class="sec">Tus números</p><div class="grid2">${[['Seguidores',fmt(S.fol)],['Suscriptores',fmt(S.subs)],['Récord de público',fmt(S.st.best)],['Ganado en total',usd(S.st.earn)]].map(([n,v],i)=>`<div class="stat k${i}"><p>${n}</p><p class="big">${v}</p></div>`).join('')}</div>${prog('Reputación',Math.round(S.rep)+' %',S.rep,S.rep<35?'low':'')}
${S.hist.length?`<details><summary>Tus últimos directos</summary>${S.hist.slice(-6).reverse().map(h=>prog(esc(h.t||GAMES.find(x=>x.id===h.g)?.n||''),fmt(h.v)+' de promedio',h.v/mx*100)).join('')}</details>`:''}
${sig.length||px?`<p class="sec">Lo que viene</p>${px?`<div class="li lock">${tile('lock')}<span class="g"><h3>${px[2]}</h3><span class="mut">${px[3]}</span></span></div>`:''}${nivL(sig,1)}`:''}<details><summary>Lo que ya ganas por tu nivel</summary>${nivL(tiene)}</details>`},
negocio:()=>{const c=S.con;return`${S.lvl?`<p class="sec">Tu próximo cobro ${tagN('neg')}</p>${prog(faltaC()===1?'Cobras mañana':`Cobras en ${faltaC()} días`,usd(cobro()),(7-faltaC()+1)/7*100,'done')}<div class="sum" style="margin:4px 14px 8px"><div><span>Suscriptores: ${fmt(S.subs)}</span><b>${usd(cobroS())}</b></div><div><span>Anuncios y suscripciones nuevas</span><b>${usd(cobro()-cobroS())}</b></div></div><p class="mut">Livaro te paga cada 7 días. Las donaciones las recibes al terminar cada directo.</p>`:''}<p class="sec">Patrocinio</p>${c?`<h3 style="padding-top:8px">${c.b}: ${usd(c.p)}</h3>${prog(`Directos con ${fmt(c.v)} espectadores o más`,`${c.k} de ${c.n}`,c.k/c.n*100)}`:`<p class="mut">${S.lvl?'Sin contrato. Las ofertas llegan al avanzar el tiempo.':'Las marcas solo buscan canales afiliados.'}</p>`}${un('marca')?brandUI():''}${un('eq')?`<p class="sec">Tu equipo ${tagN('eq')}</p>${teamUI()}`:''}`}};

function diario(){const G=[];for(const l of S.log){const t='Día '+l.m;if(!G.length||G[G.length-1].t!==t)G.push({t,l:[]});G[G.length-1].l.push(l)}return G.length?`<div id="dia">${G.reverse().map(x=>`<article><h2>${x.t}</h2>${x.l.map(l=>`<p class="${l.c}">${esc(l.t)}</p>`).join('')}</article>`).join('')}</div>`:`<div class="nada">${lg('log')}<b>Tu diario está vacío</b><span>Aquí se anota lo que te pasa cada día.</span></div>`}

const CEL={100:'Ya no caben en tu cuarto.',1000:'Te llegó la placa de bronce.',1e4:'Te llegó la placa de plata.',1e5:'Te llegó la placa de oro.',1e6:'Te llegó la placa de diamante.',1e7:'Eres parte de la historia.'};
