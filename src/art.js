// ===== PERSONAJES =====
const rn=i=>{const v=Math.sin(i*127.1)*43758.5;return v-Math.floor(v)};
const ic=k=>icon(k),tile=(k,n)=>ARTS[k]?(typeof n==='number'?art(k,n):art(k,S.T[k],'',S.V[k])):icon(k,'tile');
const CALM=matchMedia('(prefers-reduced-motion:reduce)').matches;
// ---- capas 3D: hojas compartidas; las que cambian de color se tiñen una vez y se guardan
const PIC={},pic1=n=>{let i=PIC[n];if(!i){i=PIC[n]=new Image();i.decoding='async';i.src=`img/${n}.webp`}return i},rdy=i=>i.complete&&i.naturalWidth>0;
const TN=new Map(),cvs=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c};
function dye(n,col,z=1,sheen=0){const k=n+col+z,q=TN.get(k);if(q){TN.delete(k);TN.set(k,q);return q}const i=pic1(n);if(!rdy(i))return null;const c=cvs(i.naturalWidth*z,i.naturalHeight*z),x=c.getContext('2d'),d=()=>x.drawImage(i,0,0,c.width,c.height);x.imageSmoothingQuality='high';x.fillStyle=/^c-[hem]\d/.test(n)?'#f6cdb0':/^c-[pbv]/.test(n)?'#a89d94':'#c8c8c8';x.fillRect(0,0,c.width,c.height);d();x.globalCompositeOperation='multiply';x.fillStyle=col;x.fillRect(0,0,c.width,c.height);if(sheen){x.globalCompositeOperation='screen';x.globalAlpha=sheen;d();x.globalAlpha=1}x.globalCompositeOperation='destination-in';d();const N={'c-e':5,'c-m':8}[n.slice(0,3)];if(N)feather(x,c.width/N,c.height,N);x.globalCompositeOperation='source-over';TN.set(k,c);
 let px=0;for(const v of TN.values())px+=v.width*v.height;for(const[a,v]of TN){if(px<16e6)break;px-=v.width*v.height;v.width=v.height=0;TN.delete(a)}return c}
// difumina el borde de cada gesto para que se funda con el rostro
function feather(x,w,h,N){const f=Math.min(w,h)*.2;x.globalCompositeOperation='destination-out';for(let i=0;i<N;i++)for(const[a,b,c,d,X,Y,W,H]of[[0,0,f,0,0,0,f,h],[w,0,w-f,0,w-f,0,f,h],[0,0,0,f,0,0,w,f],[0,h,0,h-f,0,h-f,w,f]]){const o=i*w,g=x.createLinearGradient(o+a,b,o+c,d);g.addColorStop(0,'#000');g.addColorStop(.25,'#000');g.addColorStop(.6,'#0008');g.addColorStop(1,'#0000');x.fillStyle=g;x.fillRect(o+X,Y,W,H)}}
const hx3=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),rgb3=a=>`rgb(${a.map(v=>Math.max(0,Math.min(255,Math.round(v)))).join()})`,
 skinC=c=>{const r=[246,205,176];return rgb3(hx3(c).map((v,i)=>265*(v/r[i])**.85))},nor=(a,k=1)=>{const m=Math.max(255,...a);return rgb3(a.map(v=>v*255/m*k))},hairC=(c,k=1)=>nor(hx3(c).map(v=>v*1.38+8),k),clothC=c=>nor(hx3(c).map(v=>v*1.12+3));
const faceOf=l=>l.f===0||l.f===1?l.f:[1,2,5].includes(l.style)?1:0;
let EYE=null; // lienzo compartido para componer iris y luz del ojo
// Persona por capas renderizadas: respira, mira, parpadea, habla y reacciona.
class Rig{
 constructor(look,head,z=4){this.k=JSON.stringify([look,head]);this.look=look;this.hd=head|0;this.z=z>2?1:.5;const f=this.f=faceOf(look),st=look.style|0,tp=Math.min(5,look.top|0),p=this.p='c-';
  this.L=[...new Set(['h'+f,'e'+f,'o'+f,'m'+f,'b'+f,'s'+st,'p'+st,...(look.bd?['v'+f+look.bd]:[]),`t${tp}_t`,`t${tp}_x`,...(look.ne?['n'+look.ne]:[]),...(look.gl?['g'+look.gl]:[]),...(st===3?['c3_t','c3_x']:[]),...(this.hd?['a'+this.hd]:[])])].filter(n=>CAP[n]);for(const n of this.L)pic1(p+n);
  Object.assign(this,{x:0,y:0,r:0,yw:0,vx:0,vy:0,vr:0,vw:0,lag:0,vl:0,gx:0,gy:0,tx:0,ty:0,nx:0,bk:2,bt:9,mo:0,sm:.5,br:0,t:Math.random()*50,em:'',et:0,sp:0,ma:-1,mb:-1,mp:1,ld:0})}
 get ok(){return this.L.every(n=>rdy(pic1(this.p+n)))}
 emote(e,s=1.6){this.em=e;this.et=s}
 step(dt,mood,talk){this.ld=dt;if(CALM){this.sm=mood>60?.9:mood>32?.15:-.8;return}dt=Math.min(dt,.05);const t=this.t+=dt;if((this.et-=dt)<=0)this.em='';const e=this.em,n=(f,o)=>Math.sin(t*f+o)*.6+Math.sin(t*f*2.3+o*3)*.4;
  // voz: frases con pausas y sílabas irregulares
  const ph=Math.sin(t*.9)+Math.sin(t*.37+2)*.8>-.35,sy=Math.abs(Math.sin(t*9.3+Math.sin(t*3.1)*1.5))*(.45+.55*Math.abs(Math.sin(t*2.7))),sp=talk&&ph&&!e?sy:0;this.sp+=(sp-this.sp)*Math.min(1,dt*22);
  const la=e==='laugh'?Math.sin(t*26):0,tx=n(.5,1)*1.6+(e==='sad'?-.5:0),ty=n(.8,4)*.7+this.sp*.9+(e==='laugh'?-1+la*1.1:e==='wow'?-2.4:e==='sad'?3:0),tr=n(.43,2)*2.6+(e==='laugh'?la*.8-3:e==='sad'?4:0)+this.sp*1.2*Math.sin(t*2.1),tw=n(.36,7)*.55+this.tx*.22;
  const sg=(p,v,g,k,d)=>{this[v]+=((g-this[p])*k-this[v]*d)*dt;this[p]+=this[v]*dt};sg('x','vx',tx,60,13);sg('y','vy',ty,e?190:80,e?15:14);sg('r','vr',tr,55,12);sg('yw','vw',tw,45,12);sg('lag','vl',this.r+this.yw*5,75,6.5);
  if((this.nx-=dt)<=0){const g=Math.random();[this.tx,this.ty]=g<.5?[0,0]:g<.8?[-1.6,1]:[1.9,.6];this.tx+=(Math.random()-.5)*.6;this.nx=.5+Math.random()*2.2}this.gx+=(this.tx-this.gx)*Math.min(1,dt*28);this.gy+=(this.ty-this.gy)*Math.min(1,dt*28);
  this.bt+=dt;if((this.bk-=dt)<=0){this.bt=0;this.bk=Math.random()<.18?.28:1.6+Math.random()*3.6}
  const mo=e==='laugh'?.75+la*.2:e==='wow'?.85:e==='sad'?.05:this.sp;this.mo+=(mo-this.mo)*Math.min(1,dt*24);this.sm+=((e==='laugh'?1:e==='wow'?.2:e==='sad'?-1:mood>60?.9:mood>32?.15:-.8)-this.sm)*Math.min(1,dt*7);this.br+=((e==='wow'?1.6:e==='laugh'?.7:e==='sad'?-.9:this.sp*.7+n(.31,5)*.25)-this.br)*Math.min(1,dt*12)}
 // boca: -1 rostro base; luego sonrisa, triste, a, b, c, risa, carcajada, asombro
 mouth(){const s=this,m=s.mo;if(s.em==='wow')return 7;if(s.em==='laugh')return m>.72?6:5;if(s.em==='sad')return 1;return m<.14?(s.sm>.6?0:s.sm<-.4?1:-1):m<.34?2:m<.62?3:4}
 // ojos: 0 abiertos, 1 entrecerrados, 2 cerrados, 3 muy abiertos, 4 risueños, 5 tristes
 lids(){const s=this,b=CALM?1:s.bt<.06?1-s.bt/.06:s.bt<.1?0:s.bt<.22?(s.bt-.1)/.12:1;return b<.35?2:b<.8?1:s.em==='wow'?3:s.em==='laugh'?4:s.em==='sad'||s.sm<-.5?5:0}
 // o.chair: silla detrás · solo cabeza y hombros en coordenadas 100x110
 draw(c,o={}){const s=this,l=s.look,z=s.z,f=s.f,st=l.style|0,tp=Math.min(5,l.top|0),b=CALM?0:Math.sin(s.t*1.75),P=(n,im,dx=0,dy=0)=>{const q=CAP[n];if(q&&im&&(im.getContext||rdy(im)))c.drawImage(im,q[0]+dx,q[1]+dy,q[2],q[3])},I=n=>CAP[n]&&pic1('c-'+n),D=(n,col,sh)=>CAP[n]&&dye('c-'+n,col,z,sh),
   F=(n,im,i,N,a=1)=>{const q=CAP[n];if(!q||!im||!(im.getContext||rdy(im)))return;const W=(im.naturalWidth||im.width)/N,H=im.naturalHeight||im.height;c.globalAlpha=a;c.drawImage(im,i*W,0,W,H,...q);c.globalAlpha=1},sk=skinC(l.skin),hc=hairC(l.hair),hood=clothC(l.hood),up=s.y*.55+b*.3;
  const hd=g=>{c.save();c.translate(0,up);c.translate(50,88);c.rotate((s.r*.8+s.x*.75)*Math.PI/180);c.translate(-50,-88);g();c.restore()};
  if(o.chair!=null)P('k'+o.chair,I('k'+o.chair));
  hd(()=>{P('h'+f,D('h'+f,sk));const e=s.lids(),m=s.mouth();if(e)F('e'+f,D('e'+f,sk),e-1,5);
   if(m!==s.mb){s.ma=s.mb;s.mb=m;s.mp=0}s.mp=Math.min(1,s.mp+(s.ld||.03)*16);const M=D('m'+f,sk);if(s.mp<1&&s.ma>=0)F('m'+f,M,s.ma,8);if(s.mb>=0)F('m'+f,M,s.mb,8,s.ma>=0&&s.mp<1?Math.max(.35,s.mp):s.mp);
   P('s'+st,I('s'+st));if(e!==2)s.eyes(c,e);
   const B=D('b'+f,hairC(l.hair,.8)),q=CAP['b'+f];if(B&&q)for(const d of[0,1]){const w=(50-q[0]),W=B.width*w/q[2],x=d?50:q[0],an=(s.sm<-.3?-7:s.em==='wow'?2:0)*(d?-1:1),y=-s.br*1.25+(s.sm<-.3?.5:0);c.save();c.translate(x+w/2,q[1]+q[3]/2+y);c.rotate(-an*Math.PI/180);c.drawImage(B,d?W:0,0,d?B.width-W:W,B.height,-w/2,-q[3]/2,d?q[0]+q[2]-50:w,q[3]);c.restore()}
   if(l.bd)P('v'+f+l.bd,D('v'+f+l.bd,hairC(l.hair,.9)),0,l.bd===1&&m>=2?[0,0,.5,1,1.6,.6,1.4,1.4][m]:0)});
  c.save();c.translate(50,110);c.scale(1+b*.004,1+b*.008);c.translate(-50,-110);P(`t${tp}_x`,I(`t${tp}_x`));P(`t${tp}_t`,D(`t${tp}_t`,hood));if(l.ne)P('n'+l.ne,I('n'+l.ne));c.restore();
  const yw=s.yw*.35;hd(()=>{if(l.gl)P('g'+l.gl,I('g'+l.gl),yw);c.save();c.translate(50,20);c.rotate((s.lag-s.r-s.yw*5)*.18*Math.PI/180);c.translate(-50,-20);P('p'+st,D('p'+st,hc,.05));c.restore();if(st===3){P('c3_x',I('c3_x'));P('c3_t',D('c3_t',hood))}if(s.hd)P('a'+s.hd,I('a'+s.hd),yw*.5)})}
 eyes(c,e){const s=this,n='o'+s.f,i=pic1('c-'+n),q=CAP[n];if(!q||!rdy(i))return;const K=5,W=q[2]*K,H=q[3]*K;EYE||(EYE=cvs(W,H));const x=EYE.getContext('2d'),w=i.naturalWidth/6;x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-over';x.fillStyle='#f8f4f1';x.fillRect(0,0,W,H);x.setTransform(K,0,0,K,-q[0]*K,-q[1]*K);
  const ir=['#5a3a20','#6b4526','#3d6f8c','#4d7348'][parseInt(s.look.hair.slice(1),16)%4],pu=s.em==='wow'?1.3:1.05;for(const d of[-1,1]){const X=50+d*8.3+s.gx*.62,Y=43.1+s.gy*.45,g=x.createRadialGradient(X,Y+.8,.4,X,Y,2.65);g.addColorStop(0,mix(ir,'#ffffff',.35));g.addColorStop(.6,ir);g.addColorStop(.88,mix(ir,'#0a0608',.45));g.addColorStop(1,'#120a0a');x.fillStyle=g;x.beginPath();x.arc(X,Y,2.65,0,7);x.fill();x.strokeStyle=mix(ir,'#ffe6b8',.55);x.lineWidth=.14;x.globalAlpha=.5;for(let j=0;j<18;j++){const a=j*.349;x.beginPath();x.moveTo(X+Math.cos(a)*1.3,Y+Math.sin(a)*1.3);x.lineTo(X+Math.cos(a)*2.2,Y+Math.sin(a)*2.2);x.stroke()}x.globalAlpha=1;x.fillStyle='#050406';x.beginPath();x.arc(X,Y,pu,0,7);x.fill()}
  x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='multiply';x.drawImage(i,e*w,0,w,i.naturalHeight,0,0,W,H);x.globalCompositeOperation='source-over';x.setTransform(K,0,0,K,-q[0]*K,-q[1]*K);x.fillStyle='#fff';for(const d of[-1,1]){const X=50+d*8.3+s.gx*.62,Y=43.1+s.gy*.45;x.globalAlpha=.95;x.beginPath();x.ellipse(X-.85,Y-.95,.58,.7,.4,0,7);x.fill();x.globalAlpha=.45;x.beginPath();x.arc(X+.95,Y+1,.34,0,7);x.fill()}x.globalAlpha=1;
  x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='destination-in';x.drawImage(i,e*w,0,w,i.naturalHeight,0,0,W,H);c.drawImage(EYE,...q)}
}
const RG={},rig=(id,look,head)=>{const k=JSON.stringify([look,head]);return RG[id]?.k===k?RG[id]:RG[id]=Object.assign(new Rig({...look},head),RG[id]?{t:RG[id].t}:{})};
// encuadre de un retrato cuadrado de w píxeles; los pequeños se acercan al rostro
const por=(x,w,css)=>{const k=css<=70?1.24:1.02;x.scale(w/100,w/100);x.translate(50-50*k,css<=70?-1.5:5);x.scale(k,k)};
// retrato vivo: 'me' o el id de un amigo
const face=(id='me',mood=60,cl='')=>`<canvas class="ava rg ${cl}" width="336" height="336" data-id="${id}" data-mood="${mood}" aria-hidden="true"></canvas>`;
// retrato fijo para listas: se dibuja una sola vez
const pic=(look,head=0,cl='')=>`<canvas class="ava st ${cl}" width="150" height="150" data-look="${esc(JSON.stringify([look,head]))}" aria-hidden="true"></canvas>`,
 pics=()=>{let n=0;for(const e of document.querySelectorAll('canvas.st:not(.ok)')){const g=e._g||(e._g=new Rig(...JSON.parse(e.dataset.look),2));if(!g.ok)continue;if(++n>4)break;const css=e.clientWidth||46,w=fit(e,css),x=e.getContext('2d');x.imageSmoothingQuality='high';por(x,w,css);g.sm=.8;g.bt=1;g.mp=1;g.ma=-1;g.draw(x);e._g=null;e.classList.add('ok')}};
