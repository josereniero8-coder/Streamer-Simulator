// ===== LLEGADA ===== la escena de una partida nueva: el pasillo del edificio, te dan la llave y entras a tu departamento. La usa mundo.js
import*as T from'three';
import{Persona}from'./efectos.js';
const V3=T.Vector3,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),sv=(t,a,b)=>{const u=cl((t-a)/(b-a));return u*u*(3-2*u)},mez=(a,b,u)=>a+(b-a)*u;
// quien te alquila: pelo canoso, barba y anteojos
const DUENO={skin:'#d9a583',hair:'#8b8783',hood:'#4a6076',style:0,f:0,top:2,gl:1,ne:0,bd:2,ba:3.4},EL=[-1.62,10.02];
// por dónde va la cámara: segundo, posición y a qué mira
const RUTA=[[0,[2.75,1.6,10.5],[-1.6,1.42,10.15]],[3.1,[-.12,1.6,10.42],[-1.6,1.44,10.05]],[8.7,[-.16,1.6,10.4],[-1.6,1.44,10.05]],[10,[-.52,1.6,10.32],[-.72,1.05,9.2]],[12.3,[-.52,1.6,10.12],[-.68,1.05,9.2]],[13.6,[-.52,1.6,9.9],[-.55,1.45,7]],[15.6,[-.55,1.6,8.5],[-.55,1.552,7.54]]];
export const DUR=RUTA[RUTA.length-1][0];
const TOMA=6.6,CERR=[-.9,.83,9.32],HECHOS=[[.25,'paso'],[.75,'paso'],[1.25,'paso'],[1.75,'paso'],[2.25,'paso'],[2.75,'paso'],[3,'dice',0],[5.4,'dice',1],[6.5,'llaves'],[8.1,'dice',2],[9,'paso'],[9.5,'paso'],[10.2,'dice',-1],[10.7,'llaves'],[12,'puerta'],[13.1,'paso'],[13.7,'paso'],[14.3,'paso'],[14.9,'paso'],[15.1,'cierra']];
export function carga(K){return K.pide('llegada',async()=>{const[g,a,b]=await Promise.all([K.modelo('ent'),...['e','h'].map(n=>K.imagen(K.U('ent-'+n+'.webp')))]);const p=new Persona(K);await p.viste(DUENO);return{g,a,b,p}})}
function llave(neutro){const g=new T.Group,m=new T.MeshStandardMaterial({color:'#e2b757',metalness:.85,roughness:.28,envMap:neutro}),pon=(q,x,y,z=0)=>{const o=new T.Mesh(q,m);o.position.set(x,y,z);g.add(o);return o};
 pon(new T.TorusGeometry(.013,.0045,10,24),0,.013);pon(new T.BoxGeometry(.0075,.05,.004),0,-.024);pon(new T.BoxGeometry(.010,.006,.0035),.007,-.036);pon(new T.BoxGeometry(.008,.005,.0035),.006,-.046);pon(new T.TorusGeometry(.012,.0014,6,24),0,.036).rotation.y=1;
 const c=document.createElement('canvas');c.width=128;c.height=176;const x=c.getContext('2d');x.fillStyle='#c9302c';x.fillRect(0,0,128,176);x.fillStyle='#fff';x.font='700 76px Fredoka,sans-serif';x.textAlign='center';x.fillText('3B',64,118);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const e=new T.Mesh(new T.BoxGeometry(.030,.041,.004),new T.MeshStandardMaterial({map:t,roughness:.4,envMap:neutro}));e.position.set(.022,.012,.006);e.rotation.z=.25;g.add(e);return g}
// el mismo doblez del brazo que hace el dibujo de la persona, para saber dónde queda la mano
const mano=br=>{const a=-br,E=1.596-.24,y=.86-E,z=.235+.11;return new V3(-.265,y*Math.cos(a)-z*Math.sin(a)+E,y*Math.sin(a)+z*Math.cos(a)-.11)};
export class Llegada{
 constructor(K,D,o){this.o=o;this.t=0;this.i=0;const G=this.G=new T.Group;this.K=K;this.P=D.p;D.g.updateMatrixWorld(true);let H;
  const M=t=>new T.MeshBasicMaterial({map:t,toneMapped:false});this.mt=[M(D.a),M(D.b)];D.g.traverse(q=>{if(q.isMesh){const h=(q.name+(q.parent?.name||''))[0]==='h';q.material=this.mt[+h];if(h)H=q.parent===D.g?q:q.parent}});this.D=D;G.add(D.g);/* la hoja gira sobre su bisagra */const b=this.hoja=new T.Group;b.position.z=9.225;G.add(b);b.add(H);this.mt.push(new T.MeshBasicMaterial({color:'#8d877b',toneMapped:false}));for(const[x,w]of[[-.034,.09],[-.988,.036]]){const q=new T.Mesh(new T.BoxGeometry(w,2.1,.05),this.mt[2]);q.position.set(x,1.05,9.286);G.add(q)}
  const g=this.P.g;g.visible=true;g.position.set(EL[0],0,EL[1]);g.traverse(q=>q.layers.set(0));G.add(g);const s=K.sombra(.75,.6,.6);s.position.set(EL[0],.006,EL[1]);G.add(s);
  this.ll=llave(K.neutro());this.ll.scale.setScalar(1.35);G.add(this.ll);this.q=new T.Quaternion;this.m4=new T.Matrix4}
 // un cuadro: mueve todo y pone la cámara. Devuelve true al terminar
 cuadro(dt,C){const t=this.t=Math.min(DUR,this.t+Math.min(dt,.08));while(this.i<HECHOS.length&&HECHOS[this.i][0]<=t){const h=HECHOS[this.i++];this.o.hace?.(h[1],h[2])}
  let k=0;while(k<RUTA.length-2&&t>=RUTA[k+1][0])k++;const A=RUTA[k],B=RUTA[k+1],u=sv(t,A[0],B[0]),p=new V3(...A[1]).lerp(new V3(...B[1]),u),m=new V3(...A[2]).lerp(new V3(...B[2]),u),v=Math.min(1,p.distanceTo(this.ant||p)/Math.max(dt,.001)/1.1);this.ant=p.clone();this.an=(this.an||0)+((v>.2?1:0)-(this.an||0))*Math.min(1,dt*6);
  p.y+=Math.sin(t*12.6)*.014*this.an;C.position.copy(p);C.position.x+=Math.sin(t*6.3)*.008*this.an;C.quaternion.setFromRotationMatrix(this.m4.lookAt(C.position,m,new V3(0,1,0)));C.clearViewOffset();C.updateMatrixWorld();
  // la persona: te mira, asiente al hablar y estira el brazo
  const P=this.P,U=P.u,br=.85*sv(t,5.3,6.3)*(1-sv(t,7.1,8));P.g.rotation.y=Math.atan2(p.x-EL[0],p.z-EL[1])*sv(t,-1,1);U.uBr.value=br;U.uPa.value=Math.sin(t*1.3)*.018;const hab=(t>3&&t<5)||(t>5.4&&t<7.6)||(t>8.1&&t<9.4);this.hb=(this.hb||0)+((hab?1:0)-(this.hb||0))*Math.min(1,dt*5);U.uCa.value=.03+Math.sin(t*5.2)*.035*this.hb+.10*sv(t,5.4,6)*(1-sv(t,6.6,7.2));P.parpadea(dt);
  // la llave: en su mano, después en la tuya y al final en la cerradura
  const L=this.ll,a=mano(br).applyAxisAngle(new V3(0,1,0),P.g.rotation.y).add(P.g.position);a.y-=.035;L.visible=t>4.9&&t<13;
  const b=new V3(.075,-.062+Math.sin(t*2.1)*.004,-.33).applyMatrix4(C.matrixWorld),c=new V3(...CERR),x=sv(t,TOMA,TOMA+.75),w=sv(t,10.1,10.9);L.position.copy(a).lerp(b,x).lerp(c,w);
  const qa=new T.Quaternion().setFromEuler(new T.Euler(0,P.g.rotation.y,Math.sin(t*3)*.08)),qb=C.quaternion.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(-.15,-.35+Math.sin(t*1.7)*.1,-.25))),qc=new T.Quaternion().setFromEuler(new T.Euler(Math.PI/2,0,sv(t,11.1,11.6)*1.5,'ZXY'));L.quaternion.copy(qa).slerp(qb,x).slerp(qc,w);
  // la puerta se abre hacia adentro
  const ab=sv(t,12,13.3);this.hoja.rotation.y=-1.5*ab;if(L.visible&&ab>0)L.visible=false;return t>=DUR}
 // la llave mientras la tienes tú, vista desde tus ojos
 mia(C){return this.t>TOMA+.3&&this.t<11.9&&this.ll.visible?this.ll.position.clone().applyMatrix4(C.matrixWorldInverse):null}
 fin(){this.P.g.visible=false;this.G.removeFromParent();this.ll.removeFromParent();this.hoja.rotation.y=0;this.mt.forEach(m=>m.dispose());this.ll.traverse(q=>{q.geometry?.dispose();q.material?.map?.dispose();q.material?.dispose()});for(const t of[this.D.a,this.D.b])t.dispose()}}
