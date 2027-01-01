// ===== TUS MANOS ===== las que ves al caminar por la casa: los brazos del mismo personaje, pegados a la vista. Las usa mundo.js
// Se dibujan aparte y al final, así nunca atraviesan paredes ni muebles.
import*as T from'three';
import{Persona,EY}from'./efectos.js';
import{codo,conBrazos}from'./webcam.js';
const V3=T.Vector3,Q=T.Quaternion,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),sv=u=>u*u*(3-2*u);
// poses, en metros desde los ojos: x hacia su lado, y arriba, z adelante. d: dedos, p: palma, c: cuánto se cierran
const QUIETA={w:[.205,-.185,.345],d:[-.10,.15,1],p:[-.70,-.70,.0],c:.55};
export class Manos{
 constructor(K){this.P=conBrazos(new Persona(K));const s=this.s=new T.Scene;this.hs=new T.HemisphereLight('#fff','#8a7360',1);this.lk=new T.DirectionalLight('#fff',1);s.add(this.hs,this.lk,this.lk.target,this.P.g);this.ob=new T.Group;s.add(this.ob);this.M=[0,1].map(()=>({w:new V3(...QUIETA.w).setY(-.5),d:new V3(...QUIETA.d),p:new V3(...QUIETA.p),c:.5}));this.v=0;this.la=new V3;this.ga=0}
 viste(l){const k=JSON.stringify(l);if(k===this.k)return;this.k=k;this.P.viste(l).then(()=>{if(this.k!==k)return;
  // del cuerpo quedan solo los brazos
  for(const m of[...this.P.g.children]){const g=this.brazo(m.geometry);if(!g){this.P.g.remove(m);continue}m.geometry=g;m.layers.set(0);m.updateMorphTargets()}this.lista=1}).catch(x=>console.warn('manos',x))}
 brazo(g){const C=Manos.C=Manos.C||new WeakMap();if(C.has(g))return C.get(g);const P=g.attributes.position.array,I=g.index.array,n=[],ok=i=>{const x=Math.abs(P[i*3]),y=P[i*3+1];return y>.70&&y<1.38&&x>(y>1.2?.19:y>1.0?.155:P[i*3+2]>0?.16:.185)};for(let i=0;i<I.length;i+=3)if(ok(I[i])&&ok(I[i+1])&&ok(I[i+2]))n.push(I[i],I[i+1],I[i+2]);let l=null;if(n.length>150){l=new T.BufferGeometry;for(const k in g.attributes)l.setAttribute(k,g.attributes[k]);l.setIndex(n)}C.set(g,l);return l}
 // lo que llevas: una copia del objeto entre las manos. c: su caja
 toma(g,c){this.ob.clear();this.cj=null;if(!g)return;const t=c.getSize(new V3),m=c.getCenter(new V3),o=g.clone();o.position.set(-m.x,-m.y,-m.z);o.rotation.set(0,0,0);o.visible=true;o.traverse(q=>{q.layers.set(0);q.frustumCulled=false;if(q.isMesh&&(q.material.transparent||q.material.blending===T.AdditiveBlending))q.visible=false});const q=new T.Group;q.add(o);this.ob.add(q);this.cj=t;this.en=0}
 // estira la mano para tocar algo
 toca(){if(this.to===undefined)this.to=0}
 // e: {ver, yo, t, dt, calma, luz:[r,g,b], amb, env, lados: dónde queda a los costados lo que mueves, llave}
 paso(C,e){const{t,dt,calma}=e,k=Math.min(1,dt*9);this.v+=((e.ver?1:0)-this.v)*Math.min(1,dt*7);if(!e.ver&&this.v<.02){this.v=0;return false}if(!this.lista)return false;
  const f=Math.tan(C.fov*Math.PI/360)*C.aspect,an=cl(f/1.0,.42,1),m=Math.min(1,Math.hypot(e.yo.vx,e.yo.vz)/2),n=(a,b)=>calma?0:Math.sin(t*a+b),pa=e.yo.paso;
  // al girar la vista, las manos llegan un poquito después
  const gi=Math.atan2(Math.sin(e.yo.yaw-(this.yw??e.yo.yaw)),Math.cos(e.yo.yaw-(this.yw??e.yo.yaw)));this.yw=e.yo.yaw;this.ga+=(cl(gi/Math.max(dt,.004)*.012,-.03,.03)-this.ga)*Math.min(1,dt*8);const g=calma?0:this.ga;
  let to=0;if(this.to!==undefined){this.to+=dt/.62;if(this.to>=1)this.to=undefined;else to=Math.sin(Math.PI*sv(this.to))}
  const ob=this.cj,U=this.P.u,ex=e.llave?cl((-e.llave.z-.47)*1.15,0,.72):0,ba=ex*.48;/* si hay que llegar lejos, el cuerpo acompaña, y baja para que el hombro no entre en la vista */
  if(ob){this.en=Math.min(1,this.en+dt*3.2);const z=.40+ob.z/2+(ob.x<.16?ob.y*.55:0)+Math.max(0,ob.x-.45)*.45,y=ob.x<.16?-.13-ob.y*.12:Math.min(-.135,-.075-ob.y/2);this.ce=this.ce||new V3;this.ce.set(0,y+n(1.3,0)*.003+(calma?0:Math.abs(Math.sin(pa*.8))*.010*m)-(1-sv(this.en))*.25,z);this.ra=ob.y<.09?.42:.10}
  for(let i=0;i<2;i++){const s=i?-1:1,M=this.M[i];let w,d,p,c;
   if(ob){const uno=ob.x<.16;
    if(uno&&!i){[w,d,p,c]=this.libre(0,an)}
    else if(uno){/* algo chico lo agarra la derecha */d=new V3(-.30,.10,1).normalize();p=new V3(-1,-.12,-.25).normalize();w=new V3(-.01+ob.x/2,this.ce.y-.004,this.ce.z-.005).addScaledVector(d,-.085).addScaledVector(p,-.026);c=.95}
    else{/* se sostiene por los costados, con los dedos por debajo si es chato */const ch=ob.y<.09;d=new V3(ch?-.75:-.22,ch?-.05:.25,1).normalize();p=ch?new V3(-.42,.90,-.05):new V3(-1,.05,.1);p.normalize();w=new V3(ob.x/2,this.ce.y+(ch?-.020:Math.max(-.02,-.17-this.ce.y+0)),this.ce.z+(ch?.03:-.03)).addScaledVector(d,-.088).addScaledVector(p,-.030);c=ch?.35:.35}}
   else if(e.lados){/* algo grande: las manos lo toman de los bordes */const q=e.lados[i];w=new V3(cl(q[0]+.045,.13,Math.min(.34,f*.50*.8)),cl(q[1],-.20,-.055),.40);d=new V3(-.10,.22,1);p=new V3(-1,.0,.25);c=.16}
   else if(e.llave&&i){const q=e.llave;w=new V3(q.x+.046+ex*.05,q.y-.028+ex*.07,-q.z-.100);d=new V3(-.12,.16,1);p=new V3(-.95,-.3,0);c=1.05}
   else{[w,d,p,c]=this.libre(i,an,i?to:0);if(ex)w.y-=ex*.9}
   if(!ob){w.x+=n(.9,i*2)*.003;w.y+=n(1.25,i)*.004+(calma?0:Math.cos(pa*1.6)*.007*m);w.z+=calma?0:s*Math.sin(pa*.8)*.045*m}
   const r=e.llave&&i?1:k*(to?1.8:1);M.w.lerp(w,Math.min(1,r));M.d.lerp(d.normalize(),k);M.p.lerp(p.normalize(),k);M.c+=(c-M.c)*k;
   const W=M.w.clone();W.x+=s*g;W.y-=(1-sv(cl(this.v)))*.30;W.z-=ex;/* de la vista al cuerpo */W.y+=EY+ba;
   const tw=codo(U,i,W,M.d.clone().normalize(),M.p.clone().normalize());this.pu=this.pu||[.42,.42];this.pu[i]+=((ob&&ob.y<.09&&ob.x>.16?-.25:.30)-this.pu[i])*k;U.uPu.value[i]=this.pu[i];U.uDe.value[i].set(tw,M.c,calma?0:.03,t*1.1+i*2)}
  // pegadas a la vista
  const G=this.P.g;G.visible=true;G.quaternion.copy(C.quaternion).multiply(this.q=this.q||new Q().setFromAxisAngle(new V3(0,1,0),Math.PI));G.position.set(0,-EY-ba,ex).applyQuaternion(G.quaternion).add(C.position);
  if(ob){const o=this.ob,c=this.ce;o.position.set(-c.x-g,c.y-(1-sv(cl(this.v)))*.30,-c.z);if(ob.x<.16)o.position.x+=.01;o.position.applyQuaternion(C.quaternion).add(C.position);o.quaternion.copy(C.quaternion).multiply(new Q().setFromAxisAngle(new V3(1,0,0),this.ra))}
  // la luz del lugar
  const[r,gr,b]=e.luz,me=(r+gr+b)/3;this.hs.color.setRGB(r,gr,b);this.hs.intensity=1.15;this.lk.color.setRGB(r,gr*.96,b*.88);this.lk.intensity=1.5;this.lk.position.copy(C.position).add(new V3(-.5,1.2,-.3));this.lk.target.position.copy(C.position);this.s.environment=e.env;this.s.environmentIntensity=me;for(const m of G.children)m.material.envMapIntensity=.55*me;return true}
 libre(i,an,to=0){const q=QUIETA,w=new V3(q.w[0]*an,q.w[1],q.w[2]),d=new V3(...q.d),p=new V3(...q.p);if(to){w.lerp(new V3(.05,-.10,.47),to);d.lerp(new V3(-.10,.18,1),to);p.lerp(new V3(-.35,-.9,0),to)}return[w,d,p,q.c*(1-to*.75)]}
 pinta(R,C){const a=R.autoClear;R.autoClear=false;R.clearDepth();R.render(this.s,C);R.autoClear=a}
}
