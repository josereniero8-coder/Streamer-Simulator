// ===== TU CUARTO =====
// Dos vistas hechas con las mismas piezas 3D: 'r' la habitación entera (360x200) y 'w' lo que ve tu cámara (100x100).
const R3=n=>pic1(n),RW=['#ffe3b8','#cfeee4','#cfe2ff','#eab09b','#d8ccff'],SEAC=[['#ffd166','#ff7a59','#2fd3e8'],['#ff8a1f','#8b5cf6','#46d977'],['#ff3d4d','#2fbf6b','#ffd84a'],['#ff5fa2','#2fd3e8','#c8f04a']];
const layers=(v,T)=>v==='w'?[['wall',T.wall],['neon',T.neon],['plant',T.plant],['pet',T.pet]].filter(q=>q[1]).map(q=>q.join('')):[['wall',T.wall],['neon',T.neon],['plant',T.plant],['rug',T.rug],['desk',T.desk,1],['case',T.case,1],['mon',T.mon,1],['light',T.light],['mic',T.mic,1],['kb',T.kb,1]].filter(q=>q[1]||q[2]).map(q=>q[0]+q[1]);
// dibuja la pared del color elegido y las piezas; devuelve null mientras cargan
function back(v,home,col){const b=R3(`${v}-base${home}`),t=`${v}-base${home}t`;if(!rdy(b)||!rdy(R3(t)))return null;const c=cvs(b.naturalWidth,b.naturalHeight),x=c.getContext('2d');x.drawImage(b,0,0);const i=R3(t),d=cvs(c.width,c.height),y=d.getContext('2d');y.drawImage(i,0,0);y.globalCompositeOperation='multiply';y.fillStyle=mix(col,'#ffffff',.12);y.fillRect(0,0,c.width,c.height);y.globalCompositeOperation='destination-in';y.drawImage(i,0,0);x.drawImage(d,0,0);d.width=0;return c}
const put3=(x,n,U,W)=>{const q=RM[n];if(!q)return true;const i=R3(n);if(!rdy(i))return false;const k=W/U;x.drawImage(i,q[0]*k,q[1]*k,q[2]*k,q[3]*k);return true};
// guirnalda de la temporada
function garland(x,W,y,n,t,cs,r){for(let i=0;i<n;i++){const u=i/(n-1),X=u*W,Y=y+Math.sin(u*Math.PI*3)**2*r*5,q=cs[i%cs.length],a=.45+.4*Math.sin(t*2.2+i*1.9);if(i<n-1){const v=(i+1)/(n-1);x.strokeStyle='#20304acc';x.lineWidth=r*.35;x.beginPath();x.moveTo(X,Y-r*.6);x.lineTo(v*W,y+Math.sin(v*Math.PI*3)**2*r*5-r*.6);x.stroke()}x.globalAlpha=Math.max(.15,a)*.5;x.fillStyle=q;x.beginPath();x.arc(X,Y,r*2.3,0,7);x.fill();x.globalAlpha=1;x.beginPath();x.arc(X,Y,r*.85,0,7);x.fill()}}
const RV={k:'',b:null,f:null,g:null};
// habitación completa: fondo y piezas se componen una vez; la pantalla, el LED y la guirnalda se mueven
function roomView(cv,t){const T=S.T,ph=phase(),ks=JSON.stringify([T,S.dec,ph]);
 if(RV.k!==ks){const b=back('r',T.home,S.dec.wall?WALLC[S.dec.wall]:RW[T.home]);if(!b)return;const f=cvs(b.width,b.height),g=cvs(b.width,b.height),x=f.getContext('2d'),y=g.getContext('2d'),L=layers('r',T),A=['chair'+T.chair,...(T.pet?['pet'+T.pet]:[])];if(![...L,...A].map(n=>rdy(R3('r-'+n))||!RM['r-'+n]).every(Boolean))return;for(const n of L)put3(x,'r-'+n,360,b.width);for(const n of A)put3(y,'r-'+n,360,b.width);
  const q=['','rgba(255,190,120,.10)','rgba(190,80,50,.24)','rgba(10,16,60,.56)'][ph];if(q)for(const l of[b,f,g]){const z=l.getContext('2d');z.globalCompositeOperation='source-atop';z.fillStyle=q;z.fillRect(0,0,l.width,l.height)}Object.assign(RV,{k:ks,b,f,g})}
 const x=cv.getContext('2d'),w=cv.width,h=cv.height,s=Math.max(w/360,h/200);x.setTransform(s,0,0,s,(w-360*s)/2,(h-200*s)*.7);x.imageSmoothingQuality='high';x.drawImage(RV.b,0,0,360,200);
 const G=(X,Y,r,q,a)=>{const g=x.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,q);g.addColorStop(1,'transparent');x.globalAlpha=a;x.fillStyle=g;x.fillRect(X-r,Y-r,r*2,r*2);x.globalAlpha=1};
 if(T.led){const q=LEDC[S.dec.led|0]||`hsl(${t*40%360} 95% 60%)`;x.globalCompositeOperation='screen';G(150,112,110,q,[.5,.55,.7,.85][ph]);G(150,150,70,q,.35);x.globalCompositeOperation='source-over'}
 garland(x,360,9,28,CALM?0:t,SEAC[seaN()],2.1);
 x.drawImage(RV.f,0,0,360,200);const m=RSC[T.mon];if(m){x.save();x.beginPath();x.rect(...m);x.clip();x.translate(m[0],m[1]);x.scale(m[2]/512,m[3]/288);paint(x,setup,t);x.restore();const m2=RSC.m2;if(T.mon===4&&m2){x.save();x.translate(m2[0],m2[1]);chatS(x,m2[2],m2[3],t);x.restore()}if(ph>1){x.globalCompositeOperation='screen';G(m[0]+m[2]/2,m[1]+m[3]/2,80,'#7fb4ff',.3);x.globalCompositeOperation='source-over'}}
 if(ph>1&&T.light){x.globalCompositeOperation='screen';G(212,72,95,'#ffe2b0',ph>2?.62:.35);x.globalCompositeOperation='source-over'}x.drawImage(RV.g,0,0,360,200)}
// segundo monitor: el chat de tu canal
function chatS(x,w,h,t){const k=w/60;x.fillStyle='#10152b';x.fillRect(0,0,w,h);x.save();x.beginPath();x.rect(0,0,w,h);x.clip();x.scale(k,k);const H=h/k,v=t*.8,b=Math.floor(v),f=v-b,L=7.2;for(let i=-1;i<H/L;i++){const n=b-i,y=H-(i+1)*L-Math.min(1,f*4)*L+L;x.fillStyle=['#ff7a8a','#ffc53d','#2fd3a8','#8b9cff','#5fd0ff'][Math.floor(rn(n+9)*5)];x.beginPath();x.arc(5,y,1.9,0,7);x.fill();x.fillRect(9,y-1.1,8+rn(n+3)*8,2.2);x.fillStyle='#c9d2ea';x.fillRect(27,y-1.1,8+rn(n)*22,2.2)}x.fillStyle='#d32632';x.fillRect(0,0,60,8.5);x.fillStyle='#fff';x.font='700 6px Rubik,sans-serif';x.textAlign='left';x.textBaseline='middle';x.fillText('CHAT EN VIVO',4,4.6);x.restore()}
// ---- lo que ve la cámara: tu cuarto detrás, más o menos enfocado
const WB=new Map();
function camBack(o){const k=JSON.stringify(o),q=WB.get(k);if(q){WB.delete(k);WB.set(k,q);return q}const b=back('w',o.h,o.c);if(!b)return null;const x=b.getContext('2d');let ok=true;for(const n of layers('w',o))ok=put3(x,'w-'+n,100,b.width)&&ok;if(!ok)return null;
 if(o.d){x.fillStyle=`rgba(8,10,36,${o.d})`;x.fillRect(0,0,b.width,b.height)}
 let r=b;for(const z of[[],[150],[92,150],[46,80,150]][o.f]||[]){const c=cvs(z,z),y=c.getContext('2d');y.imageSmoothingQuality='high';y.drawImage(r,0,0,z,z);r=c}WB.set(k,r);if(WB.size>4)WB.delete(WB.keys().next().value);return r}
const myBack=()=>{const T=S.T;return{h:T.home,c:S.dec.wall?WALLC[S.dec.wall]:RW[T.home],wall:T.wall,neon:T.neon,plant:T.plant,pet:T.pet,d:phase()>2?.34:phase()>1?.14:0,f:T.cam}},
 frBack=f=>{const n=Math.floor(f.fol)%7,h=f.fol>5e4?4:f.fol>9e3?3:f.fol>1500?2:f.fol>200?1:0,i=f.n.length+f.n.charCodeAt(0);return{h,c:WALLC[1+i%6],wall:i%4,neon:h>1?i%3:0,plant:(i>>1)%3,pet:0,d:0,f:h>2?3:h>1?2:1}};
