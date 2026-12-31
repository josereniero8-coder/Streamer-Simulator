// ===== COSAS QUE SE ABREN ===== la heladera (dos puertas y lo que hay adentro) y las cortinas del cuarto. Las usa mundo.js
import*as T from'three';
import{mergeGeometries}from'three/examples/jsm/utils/BufferGeometryUtils.js';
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
const BIS=[-1.503,8.3],ALTO=[[.795,1.825],[.05,.795]],DEN=[[.845,1.785],[.095,.755]],Z0=7.68,Z1=8.26,X0=-2.04,X1=-1.521;
// piezas de color liso con la luz de la bombita ya calculada en cada vértice
class Lote{constructor(luz){this.l=new V3(...luz);this.g=[]}
 mas(g,c,x,y,z,brillo=1){g=g.index?g.toNonIndexed():g;g.deleteAttribute('uv');g.translate(x,y,z);const P=g.attributes.position,N=g.attributes.normal,C=new Float32Array(P.count*3),k=new T.Color(c),p=new V3,n=new V3,h=new V3;{const q=k.r*.3+k.g*.59+k.b*.11;k.lerp(new T.Color(q,q,q),.2)}g.computeBoundingBox();const y0=g.boundingBox.min.y,al=g.boundingBox.max.y-y0;for(let i=0;i<P.count;i++){p.fromBufferAttribute(P,i);n.fromBufferAttribute(N,i);const d=this.l.clone().sub(p),r=d.length(),nl=n.dot(d.divideScalar(r)),/* más oscuro donde se apoya */ao=al<.35?.62+.38*cl((p.y-y0)/.045):1,e=brillo*ao*(.30+.78*Math.max(0,.22+.78*nl)/(1+(r/.8)**2)),/* un destello del lado de quien mira */s=al<.35?.22*Math.pow(Math.max(0,n.dot(h.set(1.1,.25,-.25).add(d).normalize())),22):0;C.set([k.r*e+s,k.g*e+s,k.b*e+s],i*3)}g.setAttribute('color',new T.BufferAttribute(C,3));this.g.push(g);return this}
 caja(x,y,z,a,h,p,c,n=1,b){return this.mas(new T.BoxGeometry(a,h,p,n,n,n),c,x,y+h/2,z,b)}
 cil(x,y,z,r,h,c,r2=r){return this.mas(new T.CylinderGeometry(r2,r,h,28,4),c,x,y+h/2,z)}
 torno(x,y,z,P,c){return this.mas(new T.LatheGeometry(P.map(q=>new T.Vector2(...q)),28),c,x,y,z)}
 bola(x,y,z,r,c,e=1){const g=new T.SphereGeometry(r,22,16);g.scale(1,e,1);return this.mas(g,c,x,y+r*e,z)}
 malla(m){return new T.Mesh(mergeGeometries(this.g),m)}}
const botella=(L,x,y,z,r,h,c,tapa)=>L.torno(x,y,z,[[0,0],[r,0],[r,h*.6],[r*.8,h*.7],[r*.36,h*.84],[r*.36,h*.93]],c).cil(x,y+h*.93,z,r*.42,h*.07,tapa),lata=(L,x,y,z,c,d)=>L.cil(x,y,z,.026,.012,'#c9ced4').cil(x,y+.012,z,.03,.05,c).cil(x,y+.062,z,.0302,.03,d).cil(x,y+.092,z,.03,.03,c).cil(x,y+.122,z,.03,.01,'#c9ced4',.025),carton=(L,x,y,z,c,d)=>{L.caja(x,y,z,.07,.15,.07,c).caja(x,y+.05,z,.0712,.045,.0712,d);const g=new T.CylinderGeometry(.008,.05,.045,4);g.rotateY(Math.PI/4);L.mas(g,c,x,y+.1725,z).caja(x,y+.19,z,.012,.022,.068,c)},tarro=(L,x,y,z,c,t,r=.032,h=.075)=>L.cil(x,y,z,r,h,c).cil(x,y+h,z,r*1.04,.016,t),taper=(L,x,y,z,a,h,p,c,t)=>L.caja(x,y,z,a,h,p,c).caja(x,y+h,z,a+.008,.012,p+.008,t);
// el hueco: cinco paredes que miran hacia adentro
function hueco(L,[y0,y1]){const g=new T.BoxGeometry(X1-X0,y1-y0,Z1-Z0,6,10,6),I=g.index,q=[];for(let k=0;k<I.count;k+=3){const a=I.getX(k),b=I.getX(k+1),c=I.getX(k+2);if(g.attributes.normal.getX(a)>.9)continue;q.push(a,c,b)}g.setIndex(q);const N=g.attributes.normal;for(let i=0;i<N.count*3;i++)N.array[i]*=-1;return L.mas(g,'#e9eef0',(X0+X1)/2,(y0+y1)/2,(Z0+Z1)/2)}
export class Heladera{
 constructor(L){const z=L.hz,D=this.p=[new T.Group,new T.Group];this.a=[0,0];this.n=[0,0];this.L=L;
  const CJ=[[-1.5245,-1.4],[.04,1.83],[7.63,8.31]],cual=(t,n)=>{if(!dentro(t,CJ))return 0;if(t.every(p=>p[0]<-1.5185)&&n().x>.5)return-1;return(t[0][1]+t[1][1]+t[2][1])/3>.78?1:2};
  for(const o of[...z.k,z.c]){const R=aparta(o,CJ,cual);for(const q in R){const m=R[q];m.geometry.translate(-BIS[0],0,-BIS[1]);D[q-1].add(m);if(o!==z.c)z.k.push(m)}}
  // el marco de adelante, con sus dos huecos
  const s=new T.Shape([[7.647,.06],[8.293,.06],[8.293,1.813],[7.647,1.813]].map(p=>new T.Vector2(...p)));for(const[a,b]of DEN)s.holes.push(new T.Path([[Z0,a],[Z0,b],[Z1,b],[Z1,a]].map(p=>new T.Vector2(...p))));const f=new T.ShapeGeometry(s);{const P=f.attributes.position,N=f.attributes.normal;for(let i=0;i<P.count;i++){P.setXYZ(i,0,P.getY(i),P.getX(i));N.setXYZ(i,1,0,0)}const I=f.index.array;for(let k=0;k<I.length;k+=3)[I[k+1],I[k+2]]=[I[k+2],I[k+1]]}
  const M=this.m=new T.MeshBasicMaterial({vertexColors:true}),V=new T.MeshBasicMaterial({color:'#dff1f4',transparent:true,opacity:.13,depthWrite:false,side:T.DoubleSide}),A=new Lote([-1.66,1.74,7.97]),B=new Lote([-1.6,.72,7.97]),vi=[];
  A.mas(f,'#dfe2e4',-1.5195,0,0,1.15);hueco(A,DEN[0]);hueco(B,DEN[1]);
  A.caja(-1.72,1.772,7.97,.1,.014,.2,'#fffef4',1,2.2);
  // estantes de vidrio con su borde y cajón de verduras
  for(const y of[1.055,1.285,1.515]){const g=new T.BoxGeometry(.4,.006,.57);g.translate(-1.835,y,7.97);vi.push(g);A.caja(-1.633,y-.009,7.97,.01,.02,.574,'#f7fafb').caja(-1.835,y-.007,7.686,.4,.014,.008,'#f0f4f5').caja(-1.835,y-.007,8.254,.4,.014,.008,'#f0f4f5')}
  {const g=new T.BoxGeometry(.006,.15,.55);g.translate(-1.645,.945,7.97);vi.push(g);A.caja(-1.64,1.015,7.97,.018,.016,.555,'#f7fafb').caja(-1.84,.85,7.97,.39,.008,.55,'#dfe7ea')}
  const c=(q,...a)=>q(A,...a);
  // verduras
  for(const[x,w,r,k]of[[-1.72,7.78,.042,'#d8372b'],[-1.73,7.87,.04,'#df4030'],[-1.82,7.82,.041,'#d2352a'],[-1.74,8.17,.05,'#e8a13a'],[-1.84,8.14,.05,'#e59a33']])A.bola(x,.858,w,r,k,.92);A.bola(-1.76,.858,8.02,.066,'#6fae3e',.85).bola(-1.8,.875,7.99,.055,'#8cc655',.9);for(const w of[7.92,7.945])A.cil(-1.82,.858,w,.012,.12,'#ee8130',.018);
  // abajo: olla de fideos de ayer, tápers y huevos
  A.cil(-1.83,1.06,7.8,.085,.09,'#b9402f').cil(-1.83,1.15,7.8,.088,.012,'#cfd4d8').cil(-1.83,1.162,7.8,.014,.018,'#33373c');c(taper,-1.8,1.06,8.0,.15,.055,.13,'#d9a066','#3f86c9');c(taper,-1.8,1.127,8.0,.13,.045,.12,'#c9d9a0','#e2574c');A.caja(-1.77,1.06,8.17,.2,.03,.13,'#b9b2a4');for(let i=0;i<8;i++)A.bola(-1.845+(i%4)*.05,1.078,8.143+(i>3?.055:0),.021,'#f1d9bf',1.25);
  // medio: leche, jugo, queso, pizza y latas para los directos largos
  A.caja(-1.8,1.29,7.86,.29,.032,.29,'#d9b98a').caja(-1.655,1.306,7.86,.002,.004,.286,'#8a6a42').cil(-1.79,1.322,7.86,.085,.008,'#f2f3f4',.092);{const q=new T.ExtrudeGeometry(new T.Shape([[0,0],[.12,.032],[.12,-.032]].map(p=>new T.Vector2(...p))),{depth:.045,bevelEnabled:false});q.rotateX(-Math.PI/2);q.rotateY(.7);A.mas(q,'#e8b64a',-1.84,1.33,7.89)}[8.06,8.13,8.2].forEach((w,i)=>{c(lata,-1.69,1.29,w,['#1f2430','#f1f3f5','#1f2430'][i],['#39d98a','#8a5cf0','#39d98a'][i]);c(lata,-1.765,1.29,w,['#f1f3f5','#1f2430','#1f2430'][i],['#8a5cf0','#39d98a','#ff7a3a'][i])});
  // arriba
  c(tarro,-1.71,1.52,7.75,'#b5322c','#f2f2ee');c(tarro,-1.72,1.52,7.83,'#7d3b6b','#d9b24a',.03,.065);c(tarro,-1.8,1.52,7.78,'#8aa35a','#2f6f45',.034,.085);A.caja(-1.76,1.52,7.96,.11,.04,.07,'#f3dc82').caja(-1.76,1.532,7.96,.112,.016,.072,'#2f7fc4');c(taper,-1.78,1.52,8.13,.17,.06,.17,'#e9e2d2','#58b38a');A.cil(-1.76,1.592,8.13,.045,.055,'#f6f7f8').cil(-1.76,1.647,8.13,.047,.006,'#5aa9e0');
  // congelador: tres cajones
  for(const[i,y]of[.105,.325,.545].entries()){B.caja(-1.8,y,7.97,.42,.2,.565,'#d5e4ea',3).caja(-1.578,y,7.97,.016,.2,.57,'#eef5f8',3).caja(-1.567,y+.135,7.97,.012,.03,.2,'#b7c8d0')}
  const F=this.f=[A.malla(M),B.malla(M)],vd=this.v=new T.Mesh(mergeGeometries(vi),V);
  // lo de la cara de adentro de las puertas (se arma cerrada y después gira con ella)
  const da=new Lote([-1.75,1.7,7.97]),db=new Lote([-1.75,.7,7.97]);da.caja(-1.5265,.822,7.97,.007,.976,.62,'#eef1f2',8);db.caja(-1.5265,.075,7.97,.007,.69,.62,'#eef1f2',8);
  for(const[y,h]of[[.87,.075],[1.2,.06],[1.5,.05]])da.caja(-1.572,y,7.97,.085,.008,.55,'#e3eaed').caja(-1.612,y,7.97,.006,h,.55,'#f4f8f9').caja(-1.572,y,7.697,.085,h,.006,'#eaf0f2').caja(-1.572,y,8.243,.085,h,.006,'#eaf0f2');
  carton(da,-1.571,.879,7.76,'#f4f6f8','#2f7fd0');carton(da,-1.571,.879,7.85,'#f7a52b','#e2591f');botella(da,-1.571,.879,7.95,.036,.27,'#3a1a12','#c62828');botella(da,-1.571,.879,8.04,.036,.27,'#8fd0ea','#2b6fb5');botella(da,-1.571,.879,8.14,.034,.25,'#5aa54a','#f0f0ee');
  botella(da,-1.571,1.209,7.77,.028,.19,'#c22a22','#f4f4f0');botella(da,-1.571,1.209,7.85,.028,.19,'#ecb62f','#c22a22');tarro(da,-1.571,1.209,7.95,'#f3ead0','#3a78b8');tarro(da,-1.571,1.209,8.04,'#6b3a24','#e8e2d6');botella(da,-1.571,1.209,8.14,.024,.18,'#33261c','#1f7a42');
  for(let i=0;i<4;i++)da.caja(-1.571,1.508,7.76+i*.055,.04,.045,.04,['#e8574c','#f4f1e6','#58b38a','#f4c542'][i]);tarro(da,-1.571,1.508,8.08,'#d8c08a','#5a3b28',.03,.06);
  this.i=[da,db].map((q,i)=>{const m=q.malla(M);m.geometry.translate(-BIS[0],0,-BIS[1]);D[i].add(m);return m});
  D.forEach(g=>{g.position.set(BIS[0],0,BIS[1]);L.h.add(g)});L.h.add(...F,vd);this.pon()}
 pon(){this.a.forEach((a,i)=>{const u=a*a*(3-2*a);this.p[i].rotation.y=-1.78*u;this.f[i].visible=this.i[i].visible=a>0});this.v.visible=this.a[0]>0;/* el marco va con el hueco de arriba y hace falta con cualquiera de las dos */this.f[0].visible=this.a[0]>0||this.a[1]>0;this.v.visible=this.f[0].visible}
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
