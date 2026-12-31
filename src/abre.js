// ===== COSAS QUE SE ABREN ===== la heladera (dos puertas y lo que hay adentro) y las cortinas del cuarto. Las usa mundo.js
import*as T from'three';
const V3=T.Vector3,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mez=(a,b,u)=>a+(b-a)*u;
// saca de una malla los triángulos que elige `cual` (0 se queda, -1 se borra, n va al grupo n) y los devuelve en mallas sueltas, en medidas del mundo
function aparta(o,B,cual){o.updateWorldMatrix(true,false);const g=o.geometry,A=g.attributes,P=A.position,N=A.normal,I=g.index,v=new V3,nm=new T.Matrix3().getNormalMatrix(o.matrixWorld),W=new Float32Array(P.count*3),queda=[],G={};
 for(let i=0;i<P.count;i++)v.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld).toArray(W,i*3);
 for(let k=0;k<I.count;k+=3){const t=[I.getX(k),I.getX(k+1),I.getX(k+2)],i0=t[0]*3,q=W[i0]<B[0][0]||W[i0]>B[0][1]||W[i0+1]<B[1][0]||W[i0+1]>B[1][1]||W[i0+2]<B[2][0]||W[i0+2]>B[2][1]?0:cual(t.map(i=>[W[i*3],W[i*3+1],W[i*3+2]]),()=>v.fromBufferAttribute(N,t[0]).applyMatrix3(nm).normalize());if(!q)queda.push(...t);else if(q>0)(G[q]=G[q]||[]).push(...t)}
 g.setIndex(queda);const R={};
 for(const q in G){const de=new Map,ix=G[q].map(i=>{if(!de.has(i))de.set(i,de.size);return de.get(i)}),b=new T.BufferGeometry,l=[...de.keys()];for(const n in A){const a=A[n],z=a.itemSize,d=new Float32Array(l.length*z);l.forEach((i,j)=>{if(n==='position')for(let c=0;c<3;c++)d[j*3+c]=W[i*3+c];else if(n==='normal')v.fromBufferAttribute(a,i).applyMatrix3(nm).normalize().toArray(d,j*3);else for(let c=0;c<z;c++)d[j*z+c]=a.getComponent(i,c)});b.setAttribute(n,new T.BufferAttribute(d,z))}
  b.setIndex(ix);const m=new T.Mesh(b,o.material);m.name=o.name;Object.assign(m.userData,o.userData);R[q]=m}
 return R}
const dentro=(t,b)=>t.every(p=>p.every((x,i)=>x>=b[i][0]&&x<=b[i][1]));
// ---- HELADERA: 1 la puerta de arriba, 2 el congelador. Cuerpo x -2.08 a -1.52, z 7.64 a 8.30; las bisagras están en z=8.30
const BIS=[-1.503,8.3];
export class Heladera{
 constructor(L){const z=L.hz,D=this.p=[new T.Group,new T.Group];this.a=[0,0];this.n=[0,0];this.L=L;
  const CJ=[[-1.5245,-1.4],[.04,1.83],[7.63,8.31]],cual=(t,n)=>{if(!dentro(t,CJ))return 0;if(t.every(p=>p[0]<-1.5185)&&n().x>.5)return-1;return(t[0][1]+t[1][1]+t[2][1])/3>.78?1:2};
  for(const o of[...z.k,z.c]){const R=aparta(o,CJ,cual);for(const q in R){const m=R[q];m.geometry.translate(-BIS[0],0,-BIS[1]);D[q-1].add(m);if(o!==z.c)z.k.push(m)}}
  D.forEach(g=>{g.position.set(BIS[0],0,BIS[1]);L.h.add(g)});this.pon()}
 // lo de adentro llega aparte (3d/nevera.py), con su luz ya pintada: n el interior, d y e la cara de adentro de cada puerta
 llena(g,n,p){const m={};g.traverse(o=>{if(o.isMesh)m[(o.parent!==g&&o.parent?.name||o.name)[0]]=o});const mt=t=>new T.MeshBasicMaterial({map:t,toneMapped:false}),a=mt(n),b=mt(p);m.n.material=a;m.d.material=m.e.material=b;
  this.L.h.add(this.f=m.n);this.i=[m.d,m.e];this.i.forEach((o,i)=>this.p[i].add(o));this.pon()}
 pon(){this.a.forEach((a,i)=>{const u=a*a*(3-2*a);this.p[i].rotation.y=-1.78*u;if(this.i)this.i[i].visible=a>0});if(this.f)this.f.visible=this.a[0]>0||this.a[1]>0}
 mueve(i,v,ya){this.n[i]=v;if(ya){this.a[i]=v;this.pon();return}let t0;this.L.anim.push(t=>{const dt=t0===undefined?0:Math.min(.1,t-t0);t0=t;const n=this.n[i];if(n!==v)return false;this.a[i]=v?Math.min(1,this.a[i]+dt/.75):Math.max(0,this.a[i]-dt/.6);this.pon();return this.a[i]!==v})}}
// ---- CORTINAS: cada mitad se estira desde su borde de afuera hasta el centro de la ventana
export class Cortinas{
 constructor(L){this.c=0;this.g=[];const pz=L.pz.m,G=this.G=new T.Group;
  for(const o of[...pz]){const tela=/^tel/.test(o.material.name),caja=tela?[[-2.07,-1.94],[.49,2.07],[.23,2.17]]:[[-2.04,-1.97],[2.035,2.105],[.25,2.14]];if(!tela&&!/^pin/.test(o.material.name))continue;const R=aparta(o,caja,t=>dentro(t,caja)?1:0);if(!R[1])continue;const m=R[1],g=m.geometry,P=g.attributes.position,N=g.attributes.normal,K=g.attributes.color;m.receiveShadow=true;G.add(m);pz.push(m);const z=new Float32Array(P.count),e=new Float32Array(P.count);for(let i=0;i<P.count;i++){z[i]=P.getZ(i);/* las argollas se corren enteras: se mueven con su centro */e[i]=tela?z[i]:z[i]<VZ?.2765+Math.round((z[i]-.2765)/.0527)*.0527:2.1235-Math.round((2.1235-z[i])/.0527)*.0527}
   g.boundingSphere=new T.Sphere(new V3(-2,1.3,VZ),1.3);this.g.push({P,N,K,k0:K?.array.slice(),z,e,tela,n:N.array.slice(),x:Float32Array.from({length:P.count},(_,i)=>P.getX(i)),y:Float32Array.from({length:P.count},(_,i)=>P.getY(i))})}
  L.s.add(G)}
 // c: 0 abiertas, 1 cerradas
 pon(c){if(c===this.c)return;this.c=c;const u=c*c*(3-2*c),a=mez(1,2.64,u),b=mez(1,2.72,u);for(const q of this.g){const{P,N,K,z,e,n,x}=q;for(let i=0;i<P.count;i++){const iz=z[i]<VZ,k=iz?a:b,w=iz?.244+(e[i]-.244)*k:2.15-(2.15-e[i])*k;P.setZ(i,w+z[i]-e[i]);if(q.tela){P.setX(i,x[i]+u*((iz?.018:.034)+.075*(1-cl((q.y[i]-.5)/.9))));/* abajo se separa de la pared para pasar por delante del radiador; al estirarse, los pliegues quedan más planos */const nx=n[i*3],ny=n[i*3+1],nz=n[i*3+2]/k,l=Math.hypot(nx,ny,nz)||1;N.setXYZ(i,nx/l,ny/l,nz/l);/* el borde que daba a la ventana tenía su luz pintada: cerrado ya no le llega */const f=1-.74*u*(1-cl(((iz?.626-z[i]:z[i]-1.78)-.012)/.022));for(let j=0;j<3;j++)K.array[i*K.itemSize+j]=q.k0[i*K.itemSize+j]*f}}if(q.tela)K.needsUpdate=true;P.needsUpdate=N.needsUpdate=true}}}
const VZ=1.2;
