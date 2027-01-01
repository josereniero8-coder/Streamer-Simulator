// ===== TU CUARTO =====
const R3=n=>pic1(n),RW=['#ffe3b8','#cfeee4','#cfe2ff','#eab09b','#d8ccff'],SEAC=[['#ffd166','#ff7a59','#2fd3e8'],['#ff8a1f','#8b5cf6','#46d977'],['#ff3d4d','#2fbf6b','#ffd84a'],['#ff5fa2','#2fd3e8','#c8f04a']];
const layers=(v,T)=>[['wall',T.wall],['neon',T.neon],['plant',T.plant]].filter(q=>q[1]).map(q=>q.join(''));
const plqs=()=>[1e3,1e4,1e5,1e6].filter(n=>S.fol>=n).length;
// dibuja la pared del color elegido y las piezas; devuelve null mientras cargan
function back(v,home,col,pat=1){const b=R3(`${v}-base${home}`),t=`${v}-base${home}t`,P=pat!==1&&R3(`${v}-pat${pat}`);if(!rdy(b)||!rdy(R3(t))||P&&!rdy(P))return null;const c=cvs(b.naturalWidth,b.naturalHeight),x=c.getContext('2d');x.drawImage(b,0,0);const i=R3(t),d=cvs(c.width,c.height),y=d.getContext('2d');y.drawImage(i,0,0);y.globalCompositeOperation='multiply';y.fillStyle=mix(col,'#ffffff',.12);y.fillRect(0,0,c.width,c.height);if(P){y.globalCompositeOperation='source-over';y.drawImage(P,0,0,c.width,c.height)}y.globalCompositeOperation='destination-in';y.drawImage(i,0,0);x.drawImage(d,0,0);d.width=0;return c}
const put3=(x,n,U,W,dx=0,dy=0)=>{const q=RM[n];if(!q)return true;const i=R3(n);if(!rdy(i))return false;const k=W/U;x.drawImage(i,(q[0]+dx)*k,(q[1]+dy)*k,q[2]*k,q[3]*k);return true};
// guirnalda de la temporada
function garland(x,W,y,n,t,cs,r){for(let i=0;i<n;i++){const u=i/(n-1),X=u*W,Y=y+Math.sin(u*Math.PI*3)**2*r*5,q=cs[i%cs.length],a=.45+.4*Math.sin(t*2.2+i*1.9);if(i<n-1){const v=(i+1)/(n-1);x.strokeStyle='#20304acc';x.lineWidth=r*.35;x.beginPath();x.moveTo(X,Y-r*.6);x.lineTo(v*W,y+Math.sin(v*Math.PI*3)**2*r*5-r*.6);x.stroke()}x.globalAlpha=Math.max(.15,a)*.5;x.fillStyle=q;x.beginPath();x.arc(X,Y,r*2.3,0,7);x.fill();x.globalAlpha=1;x.beginPath();x.arc(X,Y,r*.85,0,7);x.fill()}}
// segundo monitor: el chat de tu canal
// ---- lo que ve la cámara: tu cuarto detrás, más o menos enfocado
const WB=new Map();
function camBack(o){const k=JSON.stringify(o),q=WB.get(k);if(q){WB.delete(k);WB.set(k,q);return q}const b=back('w',o.h,o.c,o.p);if(!b)return null;const x=b.getContext('2d');let ok=true;for(const n of layers('w',o))ok=put3(x,'w-'+n,100,b.width)&&ok;if(!ok)return null;
 if(o.d){x.fillStyle=`rgba(8,10,36,${o.d})`;x.fillRect(0,0,b.width,b.height)}
 let r=b;for(const z of[[],[150],[92,150],[46,80,150]][o.f]||[]){const c=cvs(z,z),y=c.getContext('2d');y.imageSmoothingQuality='high';y.drawImage(r,0,0,z,z);r=c}WB.set(k,r);if(WB.size>4)WB.delete(WB.keys().next().value);return r}
const myBack=()=>{const T=S.T;return{h:0,c:S.dec.wall?WALLC[S.dec.wall]:RW[0],p:S.dec.pat|0,wall:T.wall,neon:T.neon,plant:T.plant,d:phase()>2?.34:phase()>1?.14:0,f:T.cam}},
 frBack=f=>{const n=Math.floor(f.fol)%7,h=f.fol>5e4?4:f.fol>9e3?3:f.fol>1500?2:f.fol>200?1:0,i=f.n.length+f.n.charCodeAt(0);return{h,c:WALLC[1+i%6],p:h===3?2:1,wall:i%4,neon:h>1?i%3:0,plant:(i>>1)%3,d:0,f:h>2?3:h>1?2:1}};

// ---- tu webcam: el fondo es tu cuarto visto desde la cámara, a donde apunte el monitor
let CR=null,CRl=null,CRb=null,CRt=-1e9,CRk='';
// encuadre de tu cámara: zoom (0,5 a 3), giro y altura (-1 a 1)
const ENC0=()=>[1,0,0],encL=e=>Array.isArray(e)?[clamp(+e[0]||1,.5,3),clamp(+e[1]||0,-1,1),clamp(+e[2]||0,-1,1)]:ENC0();
// g: 1 para pantallas que piden más detalle que 640 x 360
function camReal(g=0){const M=M3();if(!M)return null;const AW=g?960:640,AH=AW*.5625,n=performance.now(),k=AW+ES3+S.T.cam+Math.round(M.luz*4)+S.enc;/* mientras mueves el encuadre, el cuarto se dibuja pocas veces por segundo */if(CR&&k!==CRk&&n-CRt<90)return CRb;if(CR&&k===CRk&&n-CRt<(S.T.led&&!LEDC[S.dec.led|0]&&!CALM?800:5000))return CRb;const bo=S.T.cam>1,va=c=>c?.width===AW?c:cvs(AW,AH),a=va(CR),l=bo?va(CRl):null,x=a.getContext('2d');if(!M.foto(x,AW,AH,S.enc,bo?l.getContext('2d'):x))return CRb;CR=a;if(l)CRl=l;CRt=n;CRk=k;
 // cada cámara enfoca distinto: la de 480p es gruesa y las buenas desenfocan el fondo
 /* achica y agranda de a mitades: saltar de golpe a un tamaño chico deja cuadraditos y dientes de sierra en iPhone. 'S' repasa con cuatro copias corridas medio punto */
 let r=bo?CRl:CR;for(const z of[[320,214],[],[320],[320,'S']][S.T.cam]||[]){const s=z==='S',w=s?r.width:z,c=cvs(w,w*.5625),y=c.getContext('2d');if(s)[[-.5,-.5],[.5,-.5],[-.5,.5],[.5,.5]].forEach(([a,b],i)=>{y.globalAlpha=1/(i+1);if(!i)y.drawImage(r,0,0);y.drawImage(r,a,b)});else y.drawImage(r,0,0,c.width,c.height);r=c}return CRb=r}
// lo que hace la persona ahora mismo, para su cuerpo en 3D
const gesto=r=>{const b=CALM?1:r.bt<.06?1-r.bt/.06:r.bt<.1?0:r.bt<.22?(r.bt-.1)/.12:1;return{y:r.y,r:r.r+r.x*.6,yw:r.yw,mo:r.mo,sm:r.sm,br:r.br,em:r.em,ci:r.em==='laugh'?Math.max(.55,1-b):r.em==='wow'?0:1-b,luz:S.T.light}};
function miCam(x,w,h,t){const g=w<h*1.7&&h>420&&NGR>1?1:0,img=camReal(g),v=img&&M3().webcam(gesto(rig('me',S.look,S.T.head)),img,S.T.cam?CR:img,S.enc,g);shot(x,w,rig('me',S.look,S.T.head),t,{img:v||img,solo:!!v,b:img?0:myBack(),led:!img&&S.T.led?LEDC[S.dec.led|0]||`hsl(${t*28%360} 90% 58%)`:0,dark:[.2,.06,0,0][S.T.light],cam:S.T.cam,chair:S.T.chair,sea:!img},h)}
