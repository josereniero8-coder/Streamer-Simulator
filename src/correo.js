// ===== MAIL: facturas de la luz, la renta, internet y el sueldo del equipo =====
// La luz se mide de verdad: cada hora del día suma lo que gastan la PC (según sus piezas), el monitor, las luces y el cuarto.
const RENTA=300,KWH=.22,FIJO=4,RECO=15,NETM=[0,35,60,95],MONW=[70,22,45,60,85],HD=[15,12,6,0],PLAZO=7;
const CU0=()=>({pc:0,mon:0,luz:0,casa:0,h:0,d:0,net:0,eq:{edit:0,mod:0,mgr:0,prod:0}}),MAIL0=()=>[{id:1,k:'hola',d:1},{id:2,k:'holaluz',d:1}];
const QUI={luz:['Luz','Factura de la luz','#b86e00'],renta:['Renta','Renta del mes','#6d48e5'],net:['Internet','Factura de internet','#1874bd'],equipo:['Sueldos','Sueldos del mes','#0f8456'],hola:['Tu cuarto','Tu cuarto','#6d48e5'],holaluz:['Tu luz','Cómo se paga la luz','#b86e00']};
const CGA={Computadora:'#5868ff',Monitor:'#ff7b97','Luces y decoración':'#f5b400','Resto del cuarto':'#23b26b'};
const kw=n=>n.toFixed(n<10?1:0).replace('.',DEC)+' kWh',deudas=()=>S.mail.filter(m=>m.a&&!m.p),mailN=()=>S.mail.filter(m=>!m.r||m.a&&!m.p).length;
// suma h horas de consumo; vivo=1 mientras transmites
function gastaL(h,vivo){
 if(!(h>0))return;
 const c=S.cu,on=PCON||vivo,k=h/1000;
 c.pc+=k*(on?specs().w*(vivo?.85:.3):3);
 if(on){c.mon+=k*MONW[S.T.mon];c.luz+=k*([0,18,30,50][S.T.light]+[0,15,25][S.T.neon]+[0,12,40][S.T.led])}
 c.casa+=k*(S.corte?0:90);
}
// se llama cada vez que cambia algo: cuenta las horas que pasaron desde la última vez
function mide(vivo){
 const c=S.cu,H=HD[clamp(S.time,0,3)];
 if(vivo){const a=HD[clamp(S.time+1,0,3)];gastaL(a-c.h);gastaL(H-Math.max(a,c.h),1)}else gastaL(H-c.h);
 c.h=Math.max(c.h,H);
}
const costoL=c=>[['Computadora',c.pc],['Monitor',c.mon],['Luces y decoración',c.luz],['Resto del cuarto',c.casa]].map(([n,v])=>[n,kw(v),Math.round(v*KWH)]);
function manda(k,a,l,n){
 const id=S.mail.reduce((x,m)=>Math.max(x,m.id),0)+1;
 S.mail.push({id,k,d:S.m,a,l,v:S.m+PLAZO,n:n||0,p:0,z:0,r:0});
 while(S.mail.length>24){const i=S.mail.findIndex(m=>!m.a||m.p);if(i<0)break;S.mail.splice(i,1)}
 aviso(`Nuevo correo: ${QUI[k][1].toLowerCase()}, ${usd(a)}`);
}
// al dormir se cierra la cuenta del día: la noche también gasta si la PC quedó encendida
function cierraDia(){
 const c=S.cu;gastaL(24-c.h);c.h=0;c.d++;c.net+=S.sinNet?0:NETM[S.T.net]/30;
 for(const k in STAFF)c.eq[k]+=wage(k,S.staff[k]);
}
// al despertar: llegan las facturas y se revisan las vencidas. Devuelve los avisos para mostrar
function correo(){
 const q=[],c=S.cu,D=S.m%30;
 if(D===10){const l=costoL(c).filter(x=>x[2]>0);l.push(['Cargo fijo','',FIJO]);manda('luz',l.reduce((a,x)=>a+x[2],0),l,c.d);c.pc=c.mon=c.luz=c.casa=c.d=0}
 if(D===15&&c.net>=1){const a=Math.round(c.net);manda('net',a,[[item('net')[0],'',a]]);c.net=0}
 if(D===28){
  const l=Object.keys(STAFF).filter(k=>c.eq[k]>=1).map(k=>[STAFF[k].n,'',Math.round(c.eq[k])]);
  if(l.length)manda('equipo',l.reduce((a,x)=>a+x[2],0),l);
  for(const k in STAFF)c.eq[k]=0;
 }
 if(D===1&&S.m>1)manda('renta',RENTA,[['Renta del cuarto','',RENTA]]);
 for(const m of deudas()){
  const n=QUI[m.k][1].toLowerCase(),op=()=>S.money>=m.a?[[`Pagar ${usd(m.a)}`,()=>{paga(m);return''}],['Pagar después',()=>'']]:[['No me alcanza por ahora',()=>'']];
  if(S.m===m.v-1)aviso(`Mañana vence: ${n}, ${usd(m.a)}`);
  if(S.m===m.v)aviso(`Hoy vence: ${n}, ${usd(m.a)}`);
  if(S.m<=m.v)continue;
  if(!m.z){
   m.z=1;
   if(m.k==='luz'){
    m.a+=RECO;m.l.push(['Reconexión','',RECO]);S.corte=1;apaga();log('Me cortaron la luz por no pagar la factura.','no');
    q.push({t:'Te cortaron la luz',d:`No pagaste la factura a tiempo. La PC no enciende hasta que pagues ${usd(m.a)}, con la reconexión incluida.`,o:op()});
   }else if(m.k==='net'){
    S.sinNet=1;log('Me cortaron internet por no pagar. Uso el wifi del vecino.','no');
    q.push({t:'Te cortaron internet',d:`Transmitirás con el wifi del vecino hasta que pagues ${usd(m.a)}.`,o:op()});
   }else if(m.k==='renta'){
    const r=Math.round(m.a*.1);m.a+=r;m.l.push(['Recargo por atraso','',r]);add('mood',-6);log(`Me atrasé con la renta y sumaron ${usd(r)} de recargo.`,'no');
    q.push({t:'Renta atrasada',d:`Te cobran ${usd(r)} de recargo. Si no pagas en ${PLAZO} días, lo descontarán de tu cuenta aunque quedes en negativo.`,o:op()});
   }else{
    m.p=3;S.staff=NEW().staff;rp(-5);for(const k in STAFF)c.eq[k]=0;log('No pagué los sueldos y mi equipo se fue.','no');
    q.push({t:'Tu equipo se fue',d:'No recibieron su sueldo a tiempo y dejaron el canal. Tu reputación bajó.',o:[['Entendido',()=>'']]});
   }
  }else if(m.k==='renta'&&S.m>m.v+PLAZO){
   S.money-=m.a;m.p=2;add('mood',-12);log(`Me descontaron ${usd(m.a)} de renta atrasada.`,'no');
  }else if(m.k==='luz'&&S.m>m.v+3&&S.money<m.a){ // sin luz no hay directos: si no hay con qué pagar, alguien ayuda
   m.p=1;vuelveS();F(-12);log('Un amigo me pagó la luz. Le debo una.','no');aviso('Un amigo pagó tu factura de la luz');
  }
 }
 return q;
}
function vuelveS(){S.corte=deudas().some(m=>m.k==='luz'&&m.z)?1:0;S.sinNet=deudas().some(m=>m.k==='net'&&m.z)?1:0}
function paga(m){
 if(!m||!m.a||m.p)return 0;
 if(S.money<m.a){sfx('no');toast(`Te faltan ${usd(m.a-S.money)}`,'no');return 0}
 const c=S.corte;S.money-=m.a;m.p=1;m.r=1;vuelveS();
 log(`Pagué ${usd(m.a)}: ${QUI[m.k][1].toLowerCase()}.`);sfx('buy');toast(c&&!S.corte?'Volvió la luz':`Pagaste ${usd(m.a)}`,'ok');return 1;
}
// sin luz la PC no enciende: se paga desde aquí
function sinLuz(){
 const m=deudas().find(m=>m.k==='luz'&&m.z);if(!m)return vuelveS();
 const no=S.money<m.a;sfx('no');
 modal('No hay luz',`<p>Te cortaron la luz porque la factura venció. Con la reconexión son <b>${usd(m.a)}</b>.</p>${no?`<p class="bad">Te faltan ${usd(m.a-S.money)}. Puedes conseguir un trabajo desde la puerta de la cocina.</p>`:''}`,[[`Pagar ${usd(m.a)}`,()=>{paga(m);refresh()},'r',no],['Volver',null,'p']]);
}
let MS=0;
const RAYO='M13 3L5 14h6l-1 7 8-11h-6z',CASA='M4 11l8-7 8 7v9h-5v-6H9v6H4z',GLM={luz:RAYO,holaluz:RAYO,net:'M4 10a12 12 0 0 1 16 0M7 13.500a7.500 7.500 0 0 1 10 0M12 17.500h.01',equipo:'M9 11a3.500 3.500 0 1 0 0-7a3.500 3.500 0 0 0 0 7M3 20c0-4 2.500-6 6-6s6 2 6 6M16 4.500a3.500 3.500 0 0 1 0 6M18 14.500c2 .8 3 2.800 3 5.500'};
const caraM=m=>`<span class="mca" style="background:${QUI[m.k][2]}">${gli(GLM[m.k]||CASA)}</span>`;
const estM=m=>!m.a?'':m.p===1?'<em class="ok">Pagada</em>':m.p===2?'<em class="ok">Descontada</em>':m.p===3?'<em class="mal">Vencida</em>':m.z?'<em class="mal">Atrasada</em>':`<em>Vence el día ${m.v}</em>`;
const TXM={luz:'Si no pagas a tiempo, te cortan la luz y la PC no enciende.',net:'Si no pagas a tiempo, te quedas con el wifi del vecino.',renta:'Si te atrasas, hay un recargo del 10 %.',equipo:'Si no pagas a tiempo, tu equipo se va.'};
function cuerpoM(m){
 if(m.k==='hola')return`<p>Te damos la bienvenida. El primer mes ya está pagado.</p><p>Desde el día 31, la renta cuesta <b>${usd(RENTA)} al mes</b>. Tienes ${PLAZO} días para pagarla.</p>`;
 if(m.k==='holaluz')return`<p>Pagas lo que gastas: <b>$${KWH.toFixed(2).replace('.',DEC)} por kWh</b>, más ${usd(FIJO)} fijos.</p><p>Una PC potente gasta más, sobre todo en directo. Apágala antes de dormir y ahorras.</p>`;
 const t={luz:`Lo que gastaste en ${m.n} ${m.n===1?'día':'días'}:`,equipo:'Solo cuentan los días trabajados.'}[m.k];
 const av=m.z?m.k==='renta'?`Si no pagas, el día ${m.v+PLAZO+1} se descuenta de tu cuenta.`:'Tu servicio está cortado hasta que pagues.':TXM[m.k];
 const g=m.l.filter(l=>CGA[l[0]]);
 return`${t?`<p>${t}</p>`:''}${g.length?`<div class="gas">${g.map(l=>`<i style="flex:${l[2]};background:${CGA[l[0]]}"></i>`).join('')}</div>`:''}<table>${m.l.length<2?'':m.l.map(([a,b,v])=>`<tr><td>${CGA[a]?`<i style="background:${CGA[a]}"></i>`:''}${esc(a)}</td><td>${esc(b)}</td><td>${usd(v)}</td></tr>`).join('')}</table>${m.p?'':`<p class="mut">${av}</p><button class="btn r pag" data-a="mpaga:${m.id}" ${S.money<m.a?'disabled':''}>${S.money<m.a?`Te faltan ${usd(m.a-S.money)}`:`Pagar ${usd(m.a)}`}</button>`}`;
}
function mailUI(){
 const pend=m=>m.a&&!m.p?1:0,L=[...S.mail].sort((a,b)=>pend(b)-pend(a)||b.d-a.d||b.id-a.id),m=L.find(x=>x.id===MS)||L[0],D=deudas(),t=D.reduce((a,x)=>a+x.a,0),c=S.cu;
 if(m){MS=m.id;m.r=1}
 const lista=L.map(x=>`<button class="mli ${x===m?'on':''} ${x.r?'':'nl'}" data-a="mver:${x.id}">${caraM(x)}<span><b>${QUI[x.k][0]}</b>${estM(x)}</span>${x.a?`<strong>${usd(x.a)}</strong>`:''}</button>`).join('');
 return`<div class="cor"><div class="bam">${D.length>1?`<div class="deu"><span>Debes <b>${usd(t)}</b></span><button class="btn" data-a="mtodo" ${S.money<t?'disabled':''}>Pagar todo</button></div>`:''}${lista}<div class="con"><b>Luz hasta hoy</b><span>${kw(c.pc+c.mon+c.luz+c.casa)}<strong>${usd(costoL(c).reduce((a,x)=>a+x[2],0)+FIJO)}</strong></span><small>La factura llega el día ${S.m+((40-S.m%30)%30||30)}</small></div></div><article class="mcu">${m?`<div class="hero" style="background:${QUI[m.k][2]}">${caraM(m)}<span><b>${QUI[m.k][1]}</b>${m.a?{0:m.z?'Está atrasada':`Paga antes del día ${m.v+1}`,1:'Ya está pagada',2:'Se descontó de tu cuenta',3:'Venció sin pagar'}[m.p]:'Mensaje de bienvenida'}</span>${m.a?`<strong>${usd(m.a)}</strong>`:''}</div>${cuerpoM(m)}`:'<p>No tienes correos.</p>'}</article></div>`;
}
function limpMail(d){
 const c=CU0(),x=d.cu||{};
 for(const k in c)if(k!=='eq')c[k]=Math.max(0,+x[k]||0);
 for(const k in c.eq)c.eq[k]=Math.max(0,+x.eq?.[k]||0);
 S.cu=c;
 S.mail=Array.isArray(d.mail)?d.mail.filter(m=>m&&Object.hasOwn(QUI,m.k)).slice(-40).map(m=>({id:+m.id||0,k:m.k,d:+m.d||1,a:Math.max(0,+m.a||0),v:+m.v||0,n:+m.n||0,p:+m.p||0,z:m.z?1:0,r:m.r?1:0,l:(Array.isArray(m.l)?m.l:[]).map(l=>[String(l?.[0]||''),String(l?.[1]||''),+l?.[2]||0])})):MAIL0();
 vuelveS();
}
