// ===== EL MUNDO EN 3D =====  se empaqueta con three.js en lib/mundo.js (ver build.sh) y el juego lo maneja por window.MUNDO
// Metros; x derecha, y arriba, la pared del escritorio en z=0 y el resto del cuarto hacia z positivo.
import*as T from'three';
import{GLTFLoader}from'three/examples/jsm/loaders/GLTFLoader.js';
import{MeshoptDecoder}from'three/examples/jsm/libs/meshopt_decoder.module.js';
const B='3d/',V3=T.Vector3,cl=(v,a,b)=>Math.min(b,Math.max(a,v)),gr=v=>v*Math.PI/180;
let R,CAM,ES,SOL,cv,W=0,H=0,cb={},listo=0,ACT=null;
const GL=new GLTFLoader();GL.setMeshoptDecoder(MeshoptDecoder);const TL=new T.TextureLoader();
const cache=new Map(),pide=(k,f)=>{let p=cache.get(k);if(!p){p=f();cache.set(k,p);p.catch(()=>cache.delete(k))}return p};
const U=n=>B+n+(window.H3?.[n]?'?'+window.H3[n]:''),modelo=n=>pide('m'+n,()=>GL.loadAsync(U(n+'.glb')).then(g=>{g.scene.traverse(o=>{if(o.isMesh){o.material.envMapIntensity=1;if(o.material.emissiveMap){o.material.emissive.set('#fff');o.material.emissiveIntensity=1.35}for(const k of['map','emissiveMap','roughnessMap'])if(o.material[k])o.material[k].anisotropy=4}});return g.scene}));
const imagen=(n,rep)=>pide('t'+n,()=>TL.loadAsync(n).then(t=>{t.colorSpace=T.SRGBColorSpace;t.flipY=false;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=T.RepeatWrapping}return t}));
const datos=n=>pide('j'+n,()=>fetch(U(n+'.json')).then(r=>r.json()));
// ---- dibujos que se repiten: pared y piso
const lienzo=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c},rnd=s=>{let a=s;return()=>(a=(a*16807+11)%2147483647)/2147483647};
const tex=(c,m=1)=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;t.repeat.set(1/m,1/m);return t};
const PT={},patron=n=>PT[n]||(PT[n]=n===1?null:n===0?tex(lienzo(256,8,(x,w,h)=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);x.fillStyle='#e3e3e3';x.fillRect(0,0,128,h)}),.38):n===2?tex(lienzo(512,512,(x,w,h)=>{x.fillStyle='#b9b9b9';x.fillRect(0,0,w,h);const r=rnd(7);for(let j=0;j<8;j++)for(let i=-1;i<4;i++){const v=205+r()*45|0,X=i*128+(j%2)*64;const q=(dx)=>{x.fillStyle=`rgb(${v},${v},${v})`;x.fillRect(X+dx+4,j*64+4,120,56);x.fillStyle='#ffffff30';x.fillRect(X+dx+4,j*64+4,120,4);x.fillStyle='#00000026';x.fillRect(X+dx+4,j*64+55,120,5)};q(0)}for(let i=0;i<2600;i++){x.fillStyle=r()<.5?'#00000014':'#ffffff18';x.fillRect(r()*w,r()*h,3,2)}}),1.04):n===3?tex(lienzo(512,512,(x,w,h)=>{const r=rnd(3);for(let j=0;j<8;j++){const v=186+r()*52|0;x.fillStyle=`rgb(${v},${v},${v})`;x.fillRect(0,j*64,w,64);for(let k=0;k<26;k++){x.fillStyle=r()<.6?'#0000000e':'#ffffff18';x.fillRect(0,j*64+r()*62,w,1+r()*3)}x.fillStyle='#00000060';x.fillRect(0,j*64,w,3);const X=r()*w;x.fillRect(X,j*64,3,64)}}),1.15):tex(lienzo(256,256,(x,w,h)=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);x.fillStyle='#d3d3d3';for(const[a,b]of[[64,64],[192,192]]){x.beginPath();x.arc(a,b,25,0,7);x.fill()}}),.36));
const PI={},piso=n=>PI[n]||(PI[n]=(()=>{const r=rnd(n*31+5),TA=[['#a98a63','#c2a478','#b8976c'],['#a87f52','#c79f6c','#b58d5c'],['#8a5f38','#a9794a','#9a6d42'],0,['#5b3620','#754a2c','#684026']][n];
 if(n===3)return tex(lienzo(512,512,(x,w,h)=>{x.fillStyle='#a3a3a2';x.fillRect(0,0,w,h);for(let i=0;i<90;i++){const X=r()*w,Y=r()*h,q=30+r()*90;for(const dx of[-w,0,w])for(const dy of[-h,0,h]){const g=x.createRadialGradient(X+dx,Y+dy,0,X+dx,Y+dy,q);g.addColorStop(0,r()<.5?'#ffffff12':'#00000012');g.addColorStop(1,'#0000');x.fillStyle=g;x.fillRect(X+dx-q,Y+dy-q,q*2,q*2)}}for(let i=0;i<1500;i++){x.fillStyle=r()<.5?'#0000000d':'#ffffff12';x.fillRect(r()*w,r()*h,2,2)}}),3);
 if(n===5)return tex(lienzo(512,512,(x,w,h)=>{x.fillStyle='#c3c5c8';x.fillRect(0,0,w,h);for(let i=0;i<900;i++){x.fillStyle=r()<.5?'#00000010':'#ffffff22';x.fillRect(r()*w,r()*h,3,3)}x.fillStyle='#8d9096';x.fillRect(0,0,w,3);x.fillRect(0,0,3,h)}),.8);
 return tex(lienzo(1024,1024,(x,w,h)=>{const L=n===0?256:512,A=n===0?64:128;for(let j=0;j<h/A;j++)for(let i=-1;i<=w/L;i++){const X=i*L+(j*.37%1)*L|0;for(const dx of[0]){const c=TA[r()*3|0];x.fillStyle=c;x.fillRect(X+dx,j*A,L,A);x.save();x.beginPath();x.rect(X+dx,j*A,L,A);x.clip();for(let k=0;k<34;k++){const y=j*A+r()*A;x.strokeStyle=r()<.6?'#2a140030':'#ffe8c028';x.lineWidth=.7+r()*2.4;x.beginPath();x.moveTo(X,y);x.bezierCurveTo(X+L*.3,y+r()*14-7,X+L*.6,y+r()*14-7,X+L,y+r()*8-4);x.stroke()}x.restore();x.fillStyle='#1a0c0070';x.fillRect(X+dx,j*A,L,2);x.fillRect(X+dx,j*A,2,A)}}}),n===0?1.2:1.9)})());
// ---- sombra de contacto y brillos
const mancha=()=>pide('mancha',()=>Promise.resolve(tex(lienzo(128,128,(x)=>{const g=x.createRadialGradient(64,64,8,64,64,64);g.addColorStop(0,'#000');g.addColorStop(.55,'#0009');g.addColorStop(1,'#0000');x.fillStyle=g;x.fillRect(0,0,128,128)}))));
let MAN;const sombra=(w,d,a=.5)=>{const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:MAN,transparent:true,opacity:a,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}));m.rotation.x=-Math.PI/2;m.scale.set(w,d,1);m.renderOrder=1;return m};
let HAZ;const brillo=(w,h,c,a)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:HAZ,color:c,transparent:true,opacity:a,blending:T.AdditiveBlending,depthWrite:false}));m.renderOrder=2;return m};
// ---- pantallas: un lienzo del juego se ve en el monitor
const PAN={p:null,p2:null},pantalla=(q,c)=>{if(!c)return;let t=PAN[q];if(!t||t.image!==c){t?.dispose();t=PAN[q]=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=T.LinearFilter;MON[q]&&(MON[q].material.map=t,MON[q].material.color.set('#fff'),MON[q].material.needsUpdate=true)}if(q==='p'&&E){const m=E.T.mon,[a,b]=m===0?[.73,1]:m>2?[1,.77]:[1,1];t.repeat.set(a,b);t.offset.set((1-a)/2,(1-b)/2)}t.needsUpdate=true},MON={p:null,p2:null};
// ===== LUGARES =====
class Lugar{
 constructor(n){this.n=n;this.g=new T.Group();this.cosas={};this.usa=[];this.cho=[];this.anim=[]}
 async casco(){const n=this.n,[g,d]=await Promise.all([modelo(n),datos(n)]);this.d=d;const G=this.s=g;this.pz={};G.traverse(o=>{if(o.isMesh)this.pz[o.name]=o});const{w,f,t}=this.pz;
  for(const o of[w,f,t]){if(o.geometry.attributes.uv1)continue;const p=o.geometry.attributes.position,nr=o.geometry.attributes.normal,u=new Float32Array(p.count*2);o.updateWorldMatrix(true,false);const v=new V3,q=new V3,nm=new T.Matrix3().getNormalMatrix(o.matrixWorld);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);q.fromBufferAttribute(nr,i).applyMatrix3(nm).normalize();if(Math.abs(q.y)>.7)u.set([v.x,v.z],i*2);else u.set([Math.abs(q.x)>.7?v.z:v.x,v.y],i*2)}o.geometry.setAttribute('uv1',o.geometry.attributes.uv);o.geometry.setAttribute('uv',new T.BufferAttribute(u,2))}
  this.cho=d.c.map(([a,b,c,e])=>[a,b,-e,-c]);this.g.add(G);return this}
 async luz(fase,col,pat,ip,vista){const tk=this.tk=(this.tk||0)+1,N=fase>1?'noche':'dia',n=this.n,[tm,tl]=await Promise.all([imagen(U(`${n}-m-${N}.webp`)),imagen(U(`${n}-l-${N}.webp`))]);if(tk!==this.tk)return this;tl.channel=1;const{m,w,f,t,a}=this.pz,k=[1,.92,1.18,1][fase],ti=new T.Color(['#fff','#ffe9cf','#ffe9d6','#fff'][fase]);
  const S=(o,map,c)=>{o.material.dispose?.();o.material=new T.MeshBasicMaterial({map,color:c,lightMap:tl,lightMapIntensity:2*Math.PI*k});o.material.color.multiply(ti)};
  S(w,pat===1?null:patron(pat),new T.Color(col));S(f,ip,new T.Color('#fff'));S(t,null,new T.Color('#fbfaf6'));m.material=new T.MeshBasicMaterial({map:tm,color:new T.Color(1,1,1).multiplyScalar(2*k).multiply(ti)});
  if(a){a.material=new T.MeshBasicMaterial(vista?{map:vista,color:new T.Color(1,1,1).multiplyScalar(fase>2?.8:fase>1?.95:1.7)}:{color:new T.Color(fase>1?'#1b2550':'#d8ebff').multiplyScalar(fase>1?1:1.5)});a.material.fog=false}
  this.fase=fase;return this}
 // reflejos y luz ambiente de las piezas: se toman del propio lugar
 ambiente(p=[0,1.2,1.6]){const e=new T.Scene,o=this.g.parent;const vis=[];for(const k in this.cosas){const c=this.cosas[k];vis.push([c,c.visible]);c.visible=false}e.add(this.g);const P=new T.PMREMGenerator(R),rt=P.fromScene(e,.02,.05,60,{position:new V3(...p)});for(const[c,v]of vis)c.visible=v;this.env?.dispose();this.env=rt;P.dispose();if(o)o.add(this.g);return rt.texture}
 async pon(k,n,p,rot=0,s=1,o={}){// coloca un modelo; p=[x,y,z] metros
  const id=o.id||k,b=await modelo((o.dir||'')+n),g=new T.Group(),q=b.clone();g.add(q);const viejo=this.cosas[id];q.scale.setScalar(s);q.rotation.y=gr(rot);q.updateMatrixWorld(true);const x=new T.Box3().setFromObject(q);if(o.piso!==0)q.position.y=-x.min.y;g.position.set(...p);if(o.sb!==0){const c=x.getCenter(new V3),z=x.getSize(new V3),m=sombra(z.x*1.45,z.z*1.5,o.sb||.5);m.position.set(c.x,.004,c.z);g.add(m)}g.userData={k,n,caja:x};if(viejo)this.g.remove(viejo);this.g.add(g);this.cosas[id]=g;return g}
 quita(id){const c=this.cosas[id];if(c){this.g.remove(c);delete this.cosas[id]}}
 zona(id,n,x0,x1,y0,y1,z0,z1,frente,mira){const m=new T.Mesh(new T.BoxGeometry(x1-x0,y1-y0,z1-z0),new T.MeshBasicMaterial({visible:false}));m.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);m.userData={id,n,frente,mira:mira||[m.position.x,m.position.y,m.position.z]};this.usa=this.usa.filter(u=>u.userData.id!==id||(this.g.remove(u),0));this.g.add(m);this.usa.push(m);return m}
 sinZona(id){this.usa=this.usa.filter(u=>u.userData.id!==id||(this.g.remove(u),0))}
}
// ===== LA CASA =====
const DZ=.732,MS=[.95,1,1,.86,.86],TOP=[4.4,4.15,4.6,4.55,4.55],MH=[2.63,2.6,2.875,2.825,2.825],DH=[.55,.6,.7,.7];
const ZC=[{bed:[1.06,.92],arm:[-2.1,3.1,90],tro:[1.94,2.7]},{bed:[1.16,.94],arm:[-2.7,3.7,90],tro:[2.54,2.3]},{bed:[1.28,.94],arm:[3.3,2.6,-90],tro:[3.14,3.9]},{bed:[1.4,.94],arm:[4.2,2.8,-90],tro:[4.04,4.3]},{bed:[1.6,.94],arm:[4.8,2.9,-90],tro:[4.64,4.5]}];
let E=null,CASA=null,quien=0;
const WCOL=['#ffe3b8','#cfeee4','#cfe2ff','#eab09b','#e6dcc8'];
// una sola carga por lugar aunque lo pidan varias veces seguidas (con internet lento pasaba y la luz quedaba mal puesta)
const lug=n=>pide('lugar'+n,async()=>{const L=new Lugar(n);await L.casco();return L});
async function casa(e){// e: T,V,home,fase,pared,pat,led,plq,tro,cajas
 const yo=++quien,n='c'+e.home;let L=CASA,nuevo=!L||L.n!==n;if(nuevo){L=await lug(n)}if(yo!==quien)return;
 const k=JSON.stringify([e.fase,e.pared,e.pat]);if(nuevo||L.kl!==k){const v=await vista(e.home,e.fase);await L.luz(e.fase,e.pared||WCOL[e.home],e.pat,piso(e.home),v);if(yo!==quien)return;L.kl=k;L.nv=1}
 const D=L.d,X=D.W/2,t=e.T,dh=DH[t.desk],mon4=t.mon>2&&dh<.7||t.mon===4,mx=mon4&&t.mon!==4?0:t.mon===4?-.12:t.case?.12:.02,suelo=mon4,cx=t.case?(suelo?-dh-.32:-dh+.21):-dh+.16,v=q=>q+t[q]+(e.V[q]?'b':'');
 const Q=[['desk','desk'+t.desk,[0,0,.34]],['chair','chair'+t.chair,[.18,0,.98],t.chair?200:196],['mon','mon'+t.mon,[mx,DZ,.24],0,MS[t.mon]],['case','case'+t.case,[cx,suelo?0:DZ,suelo?.42:.30],t.case?(suelo?20:12):8],['kb',v('kb'),[mx-.03,DZ,.52]],['mouse',v('mouse'),[mx+.3,DZ,.53],-6,1],['mic',v('mic'),[t.mon===4?mx-.5:dh-.13,DZ,.44],-14],['head',v('head'),[dh-.16,DZ,t.mon===4?.56:.2],-20,.85],['cam',v('cam'),[mx,DZ+TOP[t.mon]*MS[t.mon]/10-.012,.25],0,.8,{sb:0,piso:0}]];
 if(t.light)Q.push(['light','light'+t.light,[dh-.05,DZ,.1],-14,.85]);if(t.deck)Q.push(['deck','deck'+t.deck,[mx-.36,DZ,.54],8,.8]);if(t.rug)Q.push(['rug','rug'+t.rug,[0,.004,1.55],0,1.7,{sb:0}]);if(t.plant)Q.push(['plant','plant'+t.plant,[-X+.42,0,.42],0,1.35]);if(t.pet)Q.push(['pet','pet'+t.pet,[-dh-.62,.0,1.05],24,t.pet>1?1.05:1]);
 if(t.neon)Q.push(['neon','neon'+t.neon,[-Math.min(X-.75,1.15),1.42,.03],0,.95,{sb:0}]);if(t.wall)Q.push(['wall','wall'+t.wall,[t.wall>2?.12:.12,1.36,.03],0,t.wall>2?.95:.92,{sb:0}]);
 const pon=[],ids=new Set;for(const[id,m,p,r,s,o]of Q){ids.add(id);const h=JSON.stringify([m,p,r,s]);if(!nuevo&&L.cosas[id]?.userData.h===h)continue;pon.push([id,m,p,r,s,o,h])}
 await Promise.all(pon.map(q=>modelo(q[1])));if(yo!==quien)return;
 for(const id in L.cosas)if(!ids.has(id)&&!id.startsWith('_'))L.quita(id);
 for(const[id,m,p,r,s,o,h]of pon){const antes=!nuevo&&CASA===L&&listo,g=await L.pon(id,m,p,r||0,s||1,o||{});g.userData.h=h;if(antes)cae(L,g)}
 if(yo!==quien)return;
 // ventiladores
 if(L.cosas.case&&!L.cosas.case.userData.f&&t.case){const J=await datos('case'+t.case);L.cosas.case.userData.f=[];const tb=await imagen(`img/blade${t.case-1}.webp`);for(const[x,y,z,r]of J.f){const m=new T.Mesh(new T.PlaneGeometry(r*2,r*2),new T.MeshBasicMaterial({map:tb,transparent:true,depthWrite:false,side:T.DoubleSide}));m.position.set(x,z,-y);L.cosas.case.children[0].add(m);L.cosas.case.userData.f.push(m)}}
 // pantallas
 MON.p=MON.p2=null;L.cosas.mon.traverse(o=>{if(o.isMesh&&(o.name==='p'||o.name==='p2')){o.material=new T.MeshBasicMaterial({map:PAN[o.name],color:PAN[o.name]?'#fff':'#101a38',toneMapped:false});MON[o.name]=o}});
 for(const id of Object.keys(L.cosas))if(id.startsWith('_'))L.quita(id);
 if(e.led){const g=new T.Group;for(const[w,h,x,y,z,a]of[[2.6,1.5,0,.95,.012,[.4,.45,.55,.75][e.fase]],...(t.led>1?[[D.W*1.1,1.4,0,D.H,.014,[.35,.4,.5,.7][e.fase]]]:[])]){const m=brillo(w,h,e.led,a);m.position.set(x,y,z);g.add(m)}const tira=new T.Mesh(new T.BoxGeometry(dh*2-.1,.012,.012),new T.MeshBasicMaterial({color:e.led}));tira.position.set(0,.69,.04);g.add(tira);if(t.led>1){const u=new T.Mesh(new T.BoxGeometry(D.W-.1,.02,.02),tira.material);u.position.set(0,D.H-.03,.05);g.add(u)}g.userData={led:1};L.g.add(g);L.cosas._led=g}
 if(t.neon){const m=brillo(1.5,1.2,t.neon>1?'#ff4d9a':'#ffd23a',.5);m.position.set(-Math.min(X-.75,1.15),1.6,.02);L.g.add(m);L.cosas._neon=m}
 premios(L,e);cajas(L,e);
 L.dyn=[[-dh-.05,dh+.05,0,.68],...(suelo&&t.case?[[cx-.26,cx+.26,.1,.75]]:[]),...(t.plant?[[-X,-X+.8,0,.8]]:[]),...(t.pet?[[-dh-.85,-dh-.4,.85,1.25]]:[]),...(e.cajas.length?[[D.p+.6,D.p+1.2,D.D-1.0,D.D-.45]]:[])];
 const Z=ZC[e.home];L.zona('pc','Usar la PC',-dh,dh,.6,1.35,0,.75,[.02,1.45],[mx,1.0,.2]);L.zona('cama','Dormir',X-Z.bed[0],X-.05,0,.75,.1,1.75,[X-Z.bed[0]-.42,1.35],[X-.55,.5,1]);
 {const[x,z,r]=Z.arm,s=r>0?1:-1;L.zona('armario','Abrir el armario',Math.min(x-.32,x+.32)-(r<0?0:.1),x+.42,0,2.05,z-.6,z+.6,[x+s*.9,z],[x,1.3,z])}
 {const[x,z]=Z.tro;L.zona('logros','Ver tus logros',x-.15,x+.2,0,1.7,z-.5,z+.5,[x-.85,z],[x,1,z])}
 L.zona('puerta','Salir',D.p-.5,D.p+.5,0,2.1,D.D-.12,D.D+.05,[D.p,D.D-.75],[D.p,1.35,D.D]);
 if(t.pet)L.zona('gato','Acariciar a Píxel',-dh-.95,-dh-.35,0,t.pet>1?.65:.3,.75,1.35,[-dh-.62,1.85],[-dh-.62,.25,1.05]);else L.sinZona('gato');
 if(e.cajas.length)L.zona('cajas','Abrir tus cajas',D.p+.6,D.p+1.25,0,.35+.3*Math.min(3,e.cajas.length),D.D-1.05,D.D-.45,[D.p+.9,D.D-1.55],[D.p+.9,.4,D.D-.7]);else L.sinZona('cajas');
 if(L.nv||nuevo){L.nv=0;L.envT=L.ambiente([0,1.3,Math.min(2,D.D/2)])}
 if(CASA&&CASA!==L)ES.remove(CASA.g);const otra=CASA!==L;CASA=L;E=e;if(ACT!==L)entrar(L);else ES.environment=L.envT;if(otra)nace()}
const vista=async(h,f)=>{const t=await imagen('img/views.webp');const q=t.clone();q.flipY=false;q.repeat.set(1/4,1/5);q.offset.set(f/4,h/5);q.needsUpdate=true;return q};
function cae(L,g){const y=g.position.y,t0=reloj;g.position.y=y+.5;L.anim.push(t=>{const u=cl((t-t0)/.55,0,1);g.position.y=y+.5*(1-u)**2*Math.abs(Math.cos(u*4.2));if(u>=1)g.position.y=y;return u<1})}
// trofeos en la repisa y placas en la pared
let ORO;function premios(L,e){const g=new T.Group,[x,z]=ZC[e.home].tro;ORO=ORO||new T.MeshStandardMaterial({color:'#e8b647',metalness:1,roughness:.22});const P=[[0,0],[.045,0],[.045,.02],[.014,.03],[.012,.06],[.035,.075],[.05,.115],[.052,.16],[.046,.16],[.04,.115],[0,.085]].map(q=>new T.Vector2(...q)),geo=new T.LatheGeometry(P,20);for(let i=0;i<Math.min(12,e.tro);i++){const m=new T.Mesh(geo,ORO);m.position.set(x-.03,.45+Math.floor(i/6)*.77,z-.38+(i%6)*.15);g.add(m)}
 for(let i=0;i<e.plq;i++){const c=['#c98a5a','#cfd6df','#e8b647','#8fe6f5'][i],m=new T.Mesh(new T.BoxGeometry(.2,.26,.02),new T.MeshStandardMaterial({color:'#14161c',roughness:.4})),p=new T.Mesh(new T.CircleGeometry(.062,3),new T.MeshStandardMaterial({color:c,metalness:1,roughness:.25}));m.position.set(.62+i*.25,1.98,.015);p.position.set(0,0,.012);p.rotation.z=0;m.add(p);g.add(m)}L.g.add(g);L.cosas._premios=g}
let CAR;function cajas(L,e){if(!e.cajas.length)return;CAR=CAR||[lienzo(256,256,(x,w,h)=>{x.fillStyle='#b98d5f';x.fillRect(0,0,w,h);const r=rnd(5);for(let i=0;i<700;i++){x.fillStyle=r()<.5?'#0000000c':'#ffffff10';x.fillRect(0,r()*h,w,1)}x.fillStyle='#e2cda4';x.fillRect(108,0,40,h);x.strokeStyle='#6d4a2a';x.lineWidth=5;x.strokeRect(24,150,60,72);x.fillStyle='#6d4a2a';x.font='700 40px sans-serif';x.fillText('↑',42,200)})].map(c=>tex(c));const g=new T.Group,D=L.d;e.cajas.slice(0,5).forEach((q,i)=>{const s=[.42,.36,.3,.34,.28][i],m=new T.Mesh(new T.BoxGeometry(s*1.15,s,s),new T.MeshStandardMaterial({map:CAR[0],roughness:.9})),y=[0,.42,.78,0,.34][i],x=D.p+[.9,.92,.88,1.36,1.36][i];m.position.set(x,y+s/2,D.D-.72);m.rotation.y=[.1,-.25,.3,-.1,.2][i];g.add(m)});const sm=sombra(.8,.75);sm.position.set(D.p+.9,.004,D.D-.72);g.add(sm);L.g.add(g);L.cosas._cajas=g}
// ===== MOVERSE =====
const YO={x:0,z:2.4,yaw:0,pit:-.08,vx:0,vz:0,paso:0},JOY={x:0,y:0};let ruta=null,cine=null,fijo=null,reloj=0,cerca=null,fov=60,corr=0;
const nace=()=>{const D=ACT.d;YO.x=-.55;YO.z=Math.min(D.D-1,2.7);YO.yaw=-.12;YO.pit=-.24;ruta=null;fijo=null;cine=null};
function entrar(L){if(ACT)ES.remove(ACT.g);ACT=L;ES.add(L.g);ES.environment=L.envT;ES.environmentIntensity=1.15;SOL.intensity=[1.1,1.2,.7,.35][L.fase];SOL.color.set(L.fase>1?'#ffd9a8':'#fff1dc')}
const RA=.24,choca=(x,z,r=RA)=>{const D=ACT.d;if(x<-D.W/2+r||x>D.W/2-r||z<r||z>D.D-r)return true;for(const l of[ACT.cho,ACT.dyn])for(const[a,b,c,d]of l)if(x>a-r&&x<b+r&&z>c-r&&z<d+r)return true;return false};
// camino hasta un punto (cuadrícula de 15 cm)
function camino(x1,z1){const D=ACT.d,q=.15,nx=Math.ceil(D.W/q),nz=Math.ceil(D.D/q),I=(x,z)=>x+z*nx,cx=x=>cl(Math.round((x+D.W/2)/q),0,nx-1),cz=z=>cl(Math.round(z/q),0,nz-1),ok=new Uint8Array(nx*nz);for(let j=0;j<nz;j++)for(let i=0;i<nx;i++)ok[I(i,j)]=choca(i*q-D.W/2,j*q,RA+.02)?0:1;
 const libre=(i,j)=>{if(ok[I(i,j)])return[i,j];let m=null,b=1e9;for(let a=0;a<nx;a++)for(let c=0;c<nz;c++)if(ok[I(a,c)]){const d=(a-i)**2+(c-j)**2;if(d<b){b=d;m=[a,c]}}return m};const A=libre(cx(YO.x),cz(YO.z)),Z=libre(cx(x1),cz(z1));if(!A||!Z)return null;const de=new Int32Array(nx*nz).fill(-1),co=[Z];de[I(...Z)]=I(...Z);for(let h=0;h<co.length;h++){const[i,j]=co[h];if(i===A[0]&&j===A[1])break;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const u=i+a,v=j+b;if(u<0||v<0||u>=nx||v>=nz||!ok[I(u,v)]||de[I(u,v)]>=0||a&&b&&(!ok[I(i,v)]||!ok[I(u,j)]))continue;de[I(u,v)]=I(i,j);co.push([u,v])}}
 let k=I(...A);if(de[k]<0)return null;const P=[];while(k!==I(...Z)){k=de[k];P.push([(k%nx)*q-D.W/2,Math.floor(k/nx)*q])}// alisar
 const O=[];let p=[YO.x,YO.z],i=0;const ve=(a,b)=>{const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.08);for(let t=1;t<n;t++)if(choca(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n,RA))return false;return true};while(i<P.length){let j=P.length-1;while(j>i&&!ve(p,P[j]))j--;O.push(P[j]);p=P[j];i=j+1}return O}
const busca=id=>ACT?.usa.find(u=>u.userData.id===id);
function ir(id,f){const u=busca(id);if(!u)return false;const[x,z]=u.userData.frente,d=Math.hypot(YO.x-x,YO.z-z);const p=d<.35?[]:camino(x,z);if(!p){f?.();return true}ruta={p,mira:u.userData.mira,f,t:0};return true}
function ang(a,b){return((b-a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI}
function mover(dt){let dx=0,dz=0,v=0;if(cine||fijo){return}
 if(ruta&&(Math.hypot(JOY.x,JOY.y)>.2))ruta=null;
 if(ruta){ruta.t+=dt;const o=ruta.p[0];if(o&&ruta.t<9){const a=o[0]-YO.x,b=o[1]-YO.z,d=Math.hypot(a,b);if(d<.12)ruta.p.shift();else{v=Math.min(3.3,1.2+ruta.t*6,.8+d*4);dx=a/d*v;dz=b/d*v}const yw=Math.atan2(-a,-b);if(d>.3)YO.yaw+=ang(YO.yaw,yw)*Math.min(1,dt*7);YO.pit+=(-.06-YO.pit)*Math.min(1,dt*5)}else{const[mx,my,mz]=ruta.mira,a=mx-YO.x,b=mz-YO.z,yw=Math.atan2(-a,-b),pt=Math.atan2(my-1.6,Math.hypot(a,b)),q=ang(YO.yaw,yw);YO.yaw+=q*Math.min(1,dt*11);YO.pit+=(pt-YO.pit)*Math.min(1,dt*11);ruta.g=(ruta.g||0)+dt;if(Math.abs(q)<.07||ruta.g>.6){const f=ruta.f;ruta=null;f?.()}}}
 else{const j=Math.hypot(JOY.x,JOY.y);if(j>.08){const s=Math.min(1,j)*2.6,c=Math.cos(YO.yaw),n=Math.sin(YO.yaw);dx=(JOY.x*c+JOY.y*n)/j*s;dz=(-JOY.x*n+JOY.y*c)/j*s}}
 YO.vx+=(dx-YO.vx)*Math.min(1,dt*12);YO.vz+=(dz-YO.vz)*Math.min(1,dt*12);const nx=YO.x+YO.vx*dt,nz=YO.z+YO.vz*dt;const dentro=choca(YO.x,YO.z);if(dentro||!choca(nx,YO.z))YO.x=nx;else YO.vx=0;if(dentro||!choca(YO.x,nz))YO.z=nz;else YO.vz=0;const D=ACT.d;YO.x=cl(YO.x,-D.W/2+.2,D.W/2-.2);YO.z=cl(YO.z,.2,D.D-.2);const m=Math.hypot(YO.vx,YO.vz);YO.paso+=m*dt*5.2}
const RY=new T.Raycaster();
const zonas=(x,y)=>{RY.setFromCamera(PV.set(x,y),CAM);for(const u of ACT.usa)u.material.visible=true;const h=RY.intersectObjects(ACT.usa,false)[0];for(const u of ACT.usa)u.material.visible=false;return h},PV=new T.Vector2();
function mirar(){// lo que señala el puntito del centro, con un poco de tolerancia
 if(!ACT||ruta||fijo||cine)return null;for(const[a,b]of[[0,0],[0,-.07],[0,.07],[-.035,0],[.035,0]]){const h=zonas(a,b);if(h&&h.distance<9)return h.object}return null}
// rectángulo (en puntos de pantalla) que ocupa la imagen del monitor cuando te sientas con la pose q
function caja(q){const o=MON.p;if(!o||!CASA?.cosas.mon||!E)return null;const P=pose(q),c=CAM.clone();c.position.copy(P.p);c.quaternion.copy(mirada(P.p,P.m));c.setViewOffset(W,H,P.ox,P.oy,W,H);c.updateMatrixWorld(true);o.updateWorldMatrix(true,false);const A=o.geometry.attributes.position,V=[];for(let i=0;i<A.count;i++){const v=new V3().fromBufferAttribute(A,i).applyMatrix4(o.matrixWorld).project(c);V.push([(v.x+1)/2*W,(1-v.y)/2*H])}const X=V.map(v=>v[0]),l=Math.min(...X),r=Math.max(...X),m=(l+r)/2;// en los curvos manda la altura del centro
 let ds=Math.min(...X.map(x=>Math.abs(x-m)))+2;const Y=V.filter(v=>Math.abs(v[0]-m)<=ds).map(v=>v[1]);return{x:l,y:Math.min(...Y),w:r-l,h:Math.max(...Y)-Math.min(...Y)}}
function toca(x,y){if(!ACT||fijo||cine)return null;const h=zonas(x/W*2-1,1-y/H*2);return h?h.object.userData.id:null}
// cámara de cine: sentarse frente al monitor
function pose(q){const M=MS[E.T.mon],c=CASA.cosas.mon.position,y=DZ+MH[E.T.mon]*M/10,an=[.348,.51,.586,.782,.782][E.T.mon]*M,al=[.268,.29,.331,.327,.327][E.T.mon]*M,z=c.z+[.1,.02,.02,.02,.02][E.T.mon],asp=W/H,t=Math.tan(gr(fov/2));
 // q.w: parte del ancho de la pantalla que ocupa el monitor; q.x: dónde queda su centro (0..1)
 const d=Math.max(an/2/(t*asp*q.w),al/2/(t*(q.h||.9)));return{p:new V3(c.x,y,z+d),m:new V3(c.x,y,z),ox:(.5-q.x)*W,oy:(.5-(q.y??.5))*H}}
function sentar(q,ms=.9){return new Promise(r=>{if(!CASA?.cosas.mon||!E){r();return}ruta=null;const P=pose(q);cine={t:0,ms:CALMA?.01:ms,a:{p:CAM.position.clone(),q:CAM.quaternion.clone(),ox:OX,oy:OY},P,r,fin:'fijo',q};if(CASA.cosas.chair)CASA.cosas.chair.visible=false})}
function parar(ms=.6){return new Promise(r=>{if(!fijo&&!cine){r();return}fijo=null;YO.x=.0;YO.z=1.4;if(choca(YO.x,YO.z)){YO.z=1.7}YO.yaw=0;YO.pit=-.12;const m=new T.Object3D;cine={t:0,ms:CALMA?.01:ms,a:{p:CAM.position.clone(),q:CAM.quaternion.clone(),ox:OX,oy:OY},P:{p:new V3(YO.x,1.6,YO.z),e:1,ox:PX,oy:0},r,fin:''};if(CASA?.cosas.chair)CASA.cosas.chair.visible=true})}
let OX=0,OY=0,PX=0,CALMA=0;const O3=new T.Object3D,EU=new T.Euler(0,0,0,'YXZ');
const mirada=(p,m)=>{const M=new T.Matrix4().lookAt(p,m,new V3(0,1,0));return new T.Quaternion().setFromRotationMatrix(M)};
function camara(dt){if(cine){const c=cine;c.t+=dt/c.ms;const u=cl(c.t,0,1),e=u*u*(3-2*u),qf=c.P.e?new T.Quaternion().setFromEuler(EU.set(YO.pit,YO.yaw,0)):mirada(c.P.p,c.P.m);CAM.position.lerpVectors(c.a.p,c.P.p,e);CAM.quaternion.slerpQuaternions(c.a.q,qf,e);OX=c.a.ox+(c.P.ox-c.a.ox)*e;OY=c.a.oy+(c.P.oy-c.a.oy)*e;if(u>=1){cine=null;if(c.fin==='fijo')fijo={q:c.q};c.r()}}
 else if(fijo){const P=pose(fijo.q);CAM.position.copy(P.p);CAM.quaternion.copy(mirada(P.p,P.m));OX=P.ox;OY=P.oy}
 else{const m=Math.hypot(YO.vx,YO.vz),b=CALMA?0:Math.sin(YO.paso*1.6)*.012*Math.min(1,m);CAM.position.set(YO.x,1.6+b,YO.z);CAM.quaternion.setFromEuler(EU.set(YO.pit,YO.yaw,0));OX+=(PX-OX)*Math.min(1,dt*9);if(Math.abs(OX-PX)<.4)OX=PX;OY+=(0-OY)*Math.min(1,dt*9)}
 if(OX||OY)CAM.setViewOffset(W,H,OX,OY,W,H);else CAM.clearViewOffset()}
let sucio=1;
function paso(dt,t,ver){reloj=t;if(!listo||!ACT)return;mover(dt);const c=mirar();if(c!==cerca){cerca=c;cb.cerca?.(c?{id:c.userData.id,n:c.userData.n}:null)}
 for(const L of[ACT])L.anim=L.anim.filter(f=>f(t));
 if(!CALMA){const f=ACT.cosas.case?.userData.f;if(f)for(const m of f)m.rotation.z-=dt*9;const p=ACT.cosas.pet;if(p)p.children[0].scale.y=(ACT.sy=ACT.sy||p.children[0].scale.y)*(1+Math.sin(t*2)*.012);if(ACT.vend)ACT.vend.rotation.y=Math.atan2(CAM.position.x-ACT.vend.position.x,CAM.position.z-ACT.vend.position.z);const l=ACT.cosas._led;if(l&&E?.arco){const q=new T.Color().setHSL(t*.08%1,.9,.58);l.traverse(o=>o.material&&o.material.color.copy(q))}}
 camara(dt);if(ver!==false)R.render(ES,CAM)}
function talla(w,h,dpr){W=w;H=h;R.setPixelRatio(dpr);R.setSize(w,h,false);CAM.aspect=w/h;fov=w/h>1.9?50:56;CAM.fov=fov;CAM.updateProjectionMatrix()}
async function init(c,o){cv=c;cb=o;CALMA=o.calma?1:0;R=new T.WebGLRenderer({canvas:c,antialias:true,powerPreference:'high-performance'});R.toneMapping=T.NeutralToneMapping;R.toneMappingExposure=1;ES=new T.Scene;ES.background=new T.Color('#0d1222');SOL=new T.DirectionalLight('#fff',1);SOL.position.set(-1.6,2.2,2);ES.add(SOL);CAM=new T.PerspectiveCamera(58,2,.04,80);MAN=await mancha();HAZ=tex(lienzo(128,128,x=>{const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'#fff');g.addColorStop(.35,'#7a7a7a');g.addColorStop(1,'#000');x.fillStyle=g;x.fillRect(0,0,128,128)}));c.addEventListener('webglcontextlost',e=>e.preventDefault());c.addEventListener('webglcontextrestored',()=>{for(const L of[CASA])if(L)L.envT=L.ambiente([0,1.3,2]);if(ACT){ES.environment=ACT.envT}});listo=1}
window.MUNDO={init,talla,paso,casa,ir,toca,caja,sentar,parar,pantalla,T,modelo,
 joy(x,y){JOY.x=x;JOY.y=y},gira(a,b){if(cine||fijo)return;ruta=null;YO.yaw-=a;YO.pit=cl(YO.pit-b,-1.1,.9)},alto(){ruta=null},cae:id=>{const g=ACT?.cosas[id];g&&cae(ACT,g)},
 corre(x){PX=x},mirar3(m,p){if(!ACT)return;ruta={p:p&&Math.hypot(YO.x-p[0],YO.z-p[1])>.4?camino(...p)||[]:[],mira:m,t:0}},
 get sentado(){return!!fijo||cine?.fin==='fijo'},get cerca(){return cerca?.userData},get yo(){return YO},get listo(){return!!ACT},get info(){return R.info.render},get act(){return ACT},proy(id){const u=busca(id);if(!u)return null;const v=new V3(...u.userData.mira).project(CAM);return[(v.x+1)/2*W,(1-v.y)/2*H,v.z]},libera(){for(const[k,p]of cache)if(k.startsWith('mc')&&k!=='mc'+E?.home)cache.delete(k)}};
