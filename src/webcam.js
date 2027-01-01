// ===== TU WEBCAM ===== la persona en 3D sentada frente al monitor, vista por la cámara de verdad. La usa mundo.js
// El cuarto se dibuja una vez y queda como fondo (con su profundidad); en cada cuadro solo se dibuja la persona encima.
import*as T from'three';
import{MeshoptSimplifier as SIM}from'three/examples/jsm/libs/meshopt_simplifier.module.js';
import{Persona,EY}from'./efectos.js';
const V3=T.Vector3,Q=T.Quaternion,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
// articulaciones del modelo en reposo (lado izquierdo; el derecho es su espejo)
const HO=new V3(.198,1.425,-.105),CO=new V3(.222,1.12,-.082),MU=new V3(.226,.965,.098),L1=HO.distanceTo(CO),L2=CO.distanceTo(MU),D1=CO.clone().sub(HO).normalize(),D2=MU.clone().sub(CO).normalize(),DE=new V3(.0,-.80,.60).normalize(),SIL=.36;// SIL: cuánto baja el cuerpo al sentarse
const f3=v=>`vec3(${v.toArray().map(n=>n.toFixed(5)).join()})`;
const GL=/* glsl */`attribute float aBo;uniform vec3 uHe;uniform vec4 uBo;uniform vec3 uCo[2],uMu[2];uniform mat3 uB1[2],uB2[2],uB3[2];uniform vec4 uDe[2];uniform float uPu[2];uniform float uFa;varying float vBo;
vec3 rx(vec3 p,float a){float s=sin(a),k=cos(a);return vec3(p.x,p.y*k-p.z*s,p.y*s+p.z*k);}
vec3 ry(vec3 p,float a){float s=sin(a),k=cos(a);return vec3(p.x*k+p.z*s,p.y,p.z*k-p.x*s);}
vec3 rz(vec3 p,float a){float s=sin(a),k=cos(a);return vec3(p.x*k-p.y*s,p.x*s+p.y*k,p.z);}
vec3 ej(vec3 v,vec3 e,float a){return v*cos(a)+cross(e,v)*sin(a)+e*dot(e,v)*(1.-cos(a));}
float gs(vec3 d,float r){return exp(-dot(d,d)/(r*r));}
// boca, sonrisa y cejas: uBo = abierta, sonrisa, cejas
vec3 cara(vec3 p){vBo=0.;if(p.y<1.47||p.z<-.09)return p;vec3 o=p;p.y-=uFa*smoothstep(1.60,1.57,p.y);float x=abs(p.x),zs=.0168-9.5*x*x;/* el interior de la boca queda en sombra */vBo=max(smoothstep(zs,zs-.005,p.z)*step(1.506+18.*x*x,p.y),smoothstep(.0262-18.5*x*x,.0243-18.5*x*x,p.z)*step(1.528,p.y))*step(x,.030)*step(p.y,1.576);float c=x/.027,l=1.53715+.0013*c*c,g=max(0.,1.-c*c),b=aBo!=0.?-aBo*max(abs(l-p.y),1e-4):l-p.y;
 float in_=smoothstep(.016,.004,p.z),m=b>0.?mix(g,smoothstep(.075,.03,x),smoothstep(0.,.020,b)):0.;m*=smoothstep(-.055,-.005,p.z)*smoothstep(1.478,1.496,p.y);
 if(in_>0.&&x<.03)m=mix(m,smoothstep(1.555,1.515,p.y),in_*.8);
 o.y-=uBo.x*.0185*m;o.z-=uBo.x*.006*m;if(b<=0.)o.y+=uBo.x*.0028*g*smoothstep(.014,0.,-b);
 float e=gs(vec3(x-.027,p.y-1.5385,p.z-.016),.0165);o.x+=sign(p.x)*uBo.y*.0050*e;o.y+=uBo.y*.0056*e;o.z-=uBo.y*.0022*e;o.y+=uBo.y*.0028*gs(vec3(x-.036,p.y-1.567,p.z-.012),.018);
 o.y+=uBo.z*.0065*smoothstep(1.612,1.630,p.y)*smoothstep(1.665,1.640,p.y)*smoothstep(-.02,.0,p.z);return o;}
vec3 brazo(vec3 q,vec3 v,float n,int i){float s=i==0?1.:-1.;q.x*=s;v.x*=s;vec3 ho=${f3(HO)},co=${f3(CO)},mu=${f3(MU)},d1=${f3(D1)},d2=${f3(D2)},de=${f3(DE)};
 float a=dot(q-co,d2)/${L2.toFixed(5)},wc=smoothstep(-.048,.048,dot(q-co,normalize(d1+d2))),wm=smoothstep(-.022,.026,dot(q-mu,normalize(d2+de)));vec3 A,B,C;float tw=uDe[i].x*smoothstep(.05,1.,a);
 // dedos: se doblan en los nudillos y en las dos falanges; el pulgar se arrima aparte (uPu)
 vec3 ee=vec3(0.,.60,.80),h=q,hn=v;float lar=dot(q-mu,de),lat=dot(q-mu,ee);if(lar>.0){float cu=uDe[i].y+uDe[i].z*sin(uDe[i].w+lat*150.),th=mix(.032,.040,smoothstep(.035,.055,lar))+max(0.,lar-.055)*.5,pu=smoothstep(th,th+mix(.014,.006,smoothstep(.035,.055,lar)),lat)*step(lar,.0905)*smoothstep(.012,.045,lar)*uPu[i],me=1.-step(.054,lat)*step(lar,.0905);
  float k=.126-abs(lat-.012)*.20,a3=cu*.35*smoothstep(-.007,.007,lar-k-.026)*me,a2=cu*.60*smoothstep(-.008,.008,lar-k)*me,a1=cu*.65*smoothstep(.078,.100,lar)*me;
  vec3 n3=mu+de*(k+.026)+vec3(.003,0.,0.),n2=mu+de*k+vec3(.008,0.,0.),n1=mu+de*.089+vec3(.012,0.,0.);h=n3+ej(h-n3,ee,-a3);h=n2+ej(h-n2,ee,-a2);h=n1+ej(h-n1,ee,-a1);hn=ej(v,ee,-a1-a2-a3);
  if(pu!=0.){vec3 np=mu+de*.020+ee*.024;h=np+ej(h-np,vec3(1.,0.,0.),pu);hn=ej(hn,vec3(1.,0.,0.),pu);}}
 if(n>.5){A=uB1[i]*v;B=uB2[i]*ej(v,d2,tw);C=uB3[i]*hn;}
 else{A=ho+uB1[i]*(q-ho);B=uCo[i]+uB2[i]*ej(q-co,d2,tw);C=uMu[i]+uB3[i]*(h-mu);}
 vec3 r=mix(mix(A,B,wc),C,wm);r.x*=s;return r;}
vec3 dobla(vec3 p,vec3 q,float n){float ax=abs(p.x);if(n<.5)vBo=0.;
 // brazos
 if(ax>.140&&p.y>.70&&p.y<1.47&&(p.y>1.0||ax>.185||(ax>.160&&p.z>.0))){/* abajo la manga cuelga separada del cuerpo; solo el hombro se funde con él */float al=smoothstep(1.14,1.27,p.y),b=smoothstep(mix(.150,.148,al),mix(.160,.206,al),ax)*(1.-smoothstep(1.43,1.47,p.y)*(1.-smoothstep(.17,.21,ax)));if(p.y<1.0)b=1.;vec3 r=brazo(q,q,n,p.x>0.?0:1);return n>.5?mix(q,r,b):mix(q,r,b);}
 // piernas sentadas
 if(p.y<.97){float h=smoothstep(.915,.80,p.y)*-1.45,k=smoothstep(.56,.44,p.y)*1.45;vec3 ca=vec3(0.,.90,-.11),ro=vec3(0.,.50,-.10);if(n>.5)return rx(rx(q,k),h);vec3 r=ro+rx(q-ro,k);return ca+rx(r-ca,h);}
 if(n<.5)q=cara(q);
 // cabeza
 float w=smoothstep(uEy-.31,uEy-.13,p.y);vec3 c=vec3(0.,uEy-.15,-.10);if(n>.5)return rz(ry(rx(q,uHe.x*w),uHe.y*w),uHe.z*w);return c+rz(ry(rx(q-c,uHe.x*w),uHe.y*w),uHe.z*w);}
`;
const FONDO={vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D c,d,n;varying vec2 u;void main(){float z=texture2D(d,u).r;gl_FragColor=z<.99999?texture2D(n,u):texture2D(c,u);gl_FragDepth=z;\n#include <colorspace_fragment>\n}'};
const mira=(a,b,c,d)=>{/* giro que lleva los ejes a,b a c,d */const m=(x,y)=>{const z=new V3().crossVectors(x,y).normalize(),w=new V3().crossVectors(z,x);return new T.Matrix4().makeBasis(x,w,z)};return new Q().setFromRotationMatrix(m(c,d).multiply(m(a,b).transpose()))};
// dobla el brazo i (0 izquierdo, 1 derecho) para que la muñeca llegue a w; hz: hacia dónde van los dedos, pa: hacia dónde mira la palma. Todo con x positiva hacia su lado
export function codo(u,i,w,hz,pa){const v=w.clone().sub(HO);let l=v.length();const mx=(L1+L2)*.975,mi=.20;if(l>mx||l<mi){const k=cl(l,mi,mx);v.multiplyScalar(k/l);l=k;w.copy(HO).add(v)}
 const e=v.clone().normalize(),co=cl((L1*L1+l*l-L2*L2)/(2*L1*l),-1,1),po=new V3(.16,-1,-.30);po.addScaledVector(e,-po.dot(e)).normalize();const E=HO.clone().addScaledVector(e,L1*co).addScaledVector(po,L1*Math.sqrt(1-co*co)),d1=E.clone().sub(HO).normalize(),d2=w.clone().sub(E).normalize();
 const b1=new Q().setFromUnitVectors(D1,d1),b2=new Q().setFromUnitVectors(D2.clone().applyQuaternion(b1),d2).multiply(b1);
 // sobre el escritorio: dedos hacia adelante y palma hacia abajo
 const b3=mira(DE,new V3(-1,0,0),typeof hz==='number'?new V3(cl(d2.x*.55+hz,-.55,.45),i?.04:.06,1).normalize():hz,pa||new V3(0,-1,0));
 const r=b2.clone().invert().multiply(b3),pd=r.x*D2.x+r.y*D2.y+r.z*D2.z;let tw=2*Math.atan2(pd,r.w);if(tw>Math.PI)tw-=2*Math.PI;if(tw<-Math.PI)tw+=2*Math.PI;
 u.uCo.value[i].copy(E);u.uMu.value[i].copy(w);[b1,b2,b3].forEach((b,j)=>u[['uB1','uB2','uB3'][j]].value[i].setFromMatrix4(new T.Matrix4().makeRotationFromQuaternion(b)));return tw}
// una Persona cuyos brazos se doblan de verdad
export function conBrazos(P){P.DOB=GL;P.kd='sen';const M3=()=>[new T.Matrix3,new T.Matrix3],V=()=>[new V3,new V3];Object.assign(P.u,{uHe:{value:new V3},uBo:{value:new T.Vector4},uFa:{value:0},uCo:{value:V()},uMu:{value:V()},uB1:{value:M3()},uB2:{value:M3()},uB3:{value:M3()},uDe:{value:[new T.Vector4,new T.Vector4]},uPu:{value:[0,0]}});return P}
// en la webcam se ve chica: la misma malla con menos triángulos (los vértices se comparten con la del espejo)
// a qué labio pertenece cada punto (1 arriba, -1 abajo): se camina por la malla desde el centro de cada labio, porque cerrados se tocan
function labios(g,fa){const P=g.attributes.position.array,I=g.index.array,n=P.length/3,L=new Float32Array(n),K=new Map(),id=new Int32Array(n).fill(-1),N=[],Y=1.5371+fa;for(let i=0;i<n;i++){const x=P[i*3],y=P[i*3+1],z=P[i*3+2];if(Math.abs(x)<.04&&Math.abs(y-Y)<.035&&z>-.012){const k=[x,y,z].map(v=>Math.round(v*2e4)).join();let j=K.get(k);if(j===undefined){K.set(k,j=N.length);N.push({x,y,z,v:new Set,d:9,l:0})}id[i]=j}}
 for(let i=0;i<I.length;i+=3)for(let a=0;a<3;a++){const p=id[I[i+a]],q=id[I[i+(a+1)%3]];if(p>=0&&q>=0&&p!==q){N[p].v.add(q);N[q].v.add(p)}}
 const co=[];for(const[l,dy]of[[1,.007],[-1,-.007]]){let m=null,e=9;for(const q of N){const d=Math.hypot(q.x,q.y-Y-dy,(q.z-.033)*.6);if(d<e){e=d;m=q}}if(m){m.d=0;m.l=l;co.push(m)}}
 while(co.length){const q=co.shift();for(const j of q.v){const r=N[j],d=q.d+Math.hypot(q.x-r.x,q.y-r.y,q.z-r.z);if(d<r.d-1e-6){r.d=d;r.l=q.l;co.push(r)}}}
 for(let i=0;i<n;i++)if(id[i]>=0)L[i]=N[id[i]].l;return new T.BufferAttribute(L,1)}
const LIV=new WeakMap();
function liviana(g,k,cara,fa){let l=LIV.get(g);if(l)return l;const P=g.attributes.position.array,I=new Uint32Array(g.index.array);l=new T.BufferGeometry;for(const n in g.attributes)l.setAttribute(n,g.attributes[n]);if(g.morphAttributes.position){l.morphAttributes.position=g.morphAttributes.position;l.morphTargetsRelative=true}let i=I;if(cara)l.setAttribute('aBo',labios(g,fa));try{if(cara){/* la boca y los párpados quedan enteros, porque se mueven */const a=[],b=[],f=j=>{const x=Math.abs(P[j*3]),y=P[j*3+1],z=P[j*3+2];return z>-.012&&(x<.034&&y>1.522&&y<1.562||x>.014&&x<.05&&y>1.597&&y<1.624)};for(let j=0;j<I.length;j+=3)(f(I[j])||f(I[j+1])||f(I[j+2])?a:b).push(I[j],I[j+1],I[j+2]);const r=SIM.simplify(new Uint32Array(b),P,3,Math.floor(b.length*.22/3)*3,.02,['LockBorder'])[0];i=new Uint32Array(a.length+r.length);i.set(a);i.set(r,a.length)}else i=SIM.simplify(I,P,3,Math.floor(I.length*k/3)*3,.03)[0]}catch{}l.setIndex(new T.BufferAttribute(P.length/3<65536?new Uint16Array(i):i,1));LIV.set(g,l);return l}
export class Webcam{
 constructor(K){this.K=K;this.P=conBrazos(new Persona(K));
  const s=this.s=new T.Scene;this.hs=new T.HemisphereLight('#fff','#6b5a4a',1.1);this.lk=new T.DirectionalLight('#fff',1.6);this.lp=new T.DirectionalLight('#9cc4ff',.5);this.lr=new T.DirectionalLight('#fff',0);this.lq=new T.DirectionalLight('#fff',0);s.add(this.lr,this.lr.target,this.lq,this.lq.target,this.hs,this.lk,this.lk.target,this.lp,this.lp.target,this.P.g);
  this.fo=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{c:{value:null},d:{value:null},n:{value:null}},...FONDO,toneMapped:false,depthFunc:T.AlwaysDepth}));this.fo.frustumCulled=false;this.fo.renderOrder=-9;s.add(this.fo);
  this.C=new T.PerspectiveCamera(50,16/9,.05,140);this.C.layers.enable(1);this.r2=[0,0];this.te=0;this.ju=new T.Object3D;s.add(this.ju);this.pos=new V3;this.ry=0;this.ME=[]}
 async viste(l,hd){const k=JSON.stringify(l);if(k!==this.kl){this.kl=k;Promise.all([this.P.viste(l),SIM.ready]).then(()=>{if(this.kl!==k)return;for(const m of[...this.P.g.children]){if(m.userData.pie){this.P.g.remove(m);continue}const n=m.geometry.index.count/3;m.geometry=liviana(m.geometry,m===this.P.cara?1:m.material.vertexColors?(n>9e3?.36:.5):n>6e3?.62:1,m===this.P.cara,l.f===1?.00875:0);m.updateMorphTargets()}this.P.u.uFa.value=l.f===1?.00875:0;this.lis=1}).catch(x=>console.warn('webcam',x))}if(hd!==this.hd){this.hd=hd;const g=hd?await this.K.modelo('head'+hd).catch(()=>null):null;if(this.hd!==hd)return;this.ju.clear();if(g){const m=g.clone();m.traverse(o=>{if(o.isMesh){o.layers.set(1);o.frustumCulled=false}});this.ju.add(m);/* el modelo está de pie sobre el escritorio: acá se abre y se acomoda en la cabeza */m.scale.set(1.42,1.06,1.12);m.position.set(0,1.522,-.085)}}}
 // color de las tiras led en [r,g,b], o nada si no hay
 color(h,arco,t){if(!h)return null;const c=this.cl=this.cl||new T.Color;arco?c.setHSL(t*.08%1,.9,.58):c.set(h);return[c.r,c.g,c.b]}
 get listo(){return!!this.lis}
 // dónde se sienta: frente a la cámara, mirándola
 sienta(cam,a,M,ap){const d=.62;this.pos.set(cam.x+Math.sin(a)*d,-SIL,cam.z+Math.cos(a)*d);this.ry=a+Math.PI;
  // M: teclado por la izquierda, teclado por la derecha y mouse. Cada mano toma lo que tiene de su lado, así los brazos nunca se cruzan
  const L=new V3(Math.cos(this.ry),0,-Math.sin(this.ry)),F=new V3(Math.sin(this.ry),0,Math.cos(this.ry)),f=m=>{const v=m.clone().sub(this.pos);return[v.dot(L),v.dot(F),m.y]},[k,q,m]=M.map(f),z=m[0]>(k[0]+q[0])/2,I=z?m:k,D=z?q:m;this.zu=z;
  // y se queda donde un brazo sentado llega cómodo: ni encima de la otra, ni abierta de par en par
  const pon=(p,s)=>{const x=cl(p[0]*s,.05,.37)*s,y=cl(p[1],.27,.50-.25*Math.max(0,Math.abs(x)-.2));if(Math.hypot(x-p[0],y-p[1])>.06)p[2]=ap;p[0]=x;p[1]=y};pon(I,1);pon(D,-1);const fa=.20-(I[0]-D[0]);if(fa>0){I[0]+=fa/2;D[0]-=fa/2}
  this.ME=[I,D].map(p=>new V3().copy(this.pos).addScaledVector(L,p[0]).addScaledVector(F,p[1]).setY(p[2]))}
 // la cámara apunta a la persona; e: zoom, giro y altura. Solo se mueve ella
 apunta(C,cam,a,e,asp){const f=Math.tan(25*Math.PI/180)/e[0];C.fov=2*Math.atan(f)*180/Math.PI;C.aspect=asp;C.updateProjectionMatrix();C.position.copy(cam);C.lookAt(this.pos.x,EY-SIL-.055,this.pos.z);C.rotation.reorder('YXZ');C.rotation.y-=Math.atan(e[1]*.9*f);C.rotation.x+=Math.atan(e[2]*.9*f);C.updateMatrixWorld()}
 // cv: el cuarto como lo enfoca tu cámara; ni: nítido, para lo que está a tu altura (escritorio, teclado, silla)
 fondo(cv,ni){const q=this.fo.material.uniforms,te=(k,c)=>{let t=q[k].value;if(t?.image!==c){t?.dispose();t=q[k].value=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=T.LinearFilter}t.needsUpdate=true};te('c',cv);te('n',ni);
  // color medio del cuarto: tiñe la luz sobre la persona
  const m=this.mc=this.mc||Object.assign(document.createElement('canvas'),{width:6,height:4}),x=m.getContext('2d',{willReadFrequently:true});x.drawImage(cv,0,0,6,4);const D=x.getImageData(0,0,6,4).data,k=[0,0,0];for(let i=0;i<96;i++)if(i%4<3)k[i%4]+=D[i]/24/255;const c=new T.Color().setRGB(...k,T.SRGBColorSpace),l=Math.max(.02,(c.r+c.g+c.b)/3);this.amb=l;this.hs.color.copy(c).multiplyScalar(1/l).lerp(new T.Color('#fff'),.45)}
 // profundidad de lo que puede quedar delante
 fondoD(R,C){const q=this.fo.material.uniforms,obj=this.obj;if(!this.rd){this.rd=new T.WebGLRenderTarget(640,360,{depthTexture:new T.DepthTexture(640,360)});this.dm=new T.MeshDepthMaterial({side:T.DoubleSide});q.d.value=this.rd.depthTexture;this.es=new T.Scene;this.es.matrixWorldAutoUpdate=false;this.es.overrideMaterial=this.dm}
  const oc=[];for(const o of obj){o.updateWorldMatrix(true,true);o.traverse(m=>{if(m.isMesh&&m.visible&&[].concat(m.material).some(a=>a.transparent||a.blending===T.AdditiveBlending)){m.visible=false;oc.push(m)}})}
  const h=this.es.children;this.es.children=obj;const t=R.getRenderTarget();R.setRenderTarget(this.rd);R.clear();R.render(this.es,C);R.setRenderTarget(t);this.es.children=h;for(const m of oc)m.visible=true}
 // postura: q trae lo que hace la persona (boca, gesto, cabeza) y luz 0 a 3
 posa(q,t,calma,led){const P=this.P,u=P.u,g=P.g,n=(f,o)=>calma?0:Math.sin(t*f+o)*.6+Math.sin(t*f*2.3+o*3)*.4;g.visible=true;g.position.copy(this.pos);const la=q.em==='laugh',wo=q.em==='wow',sa=q.em==='sad';g.rotation.set(0,this.ry,0);
  const le=this.le=(this.le||0)+((la?.05:wo?-.05:sa?.07:0)+n(.33,2)*.012-(this.le||0))*.12;g.rotation.set(le,this.ry+n(.21,5)*.018,n(.27,1)*.010,'YXZ');/* se inclina desde la cadera */{const h=new V3(0,.9,-.1),a=h.clone().applyQuaternion(g.quaternion),b=h.clone().applyAxisAngle(new V3(0,1,0),this.ry);g.position.add(b).sub(a)}g.updateMatrixWorld(true);
  u.uHe.value.set(-.02-le*.6+q.y*.022+(wo?-.06:0),q.yw*.09+n(.23,3)*.05,q.r*.022);u.uBo.value.set(cl(q.mo)*.82,q.sm*1.05,cl(q.br*.7,-1,1.2),0);if(P.cara?.morphTargetInfluences)P.cara.morphTargetInfluences[0]=q.ci;
  // los brazos llegan de verdad al teclado y al mouse
  const iv=g.matrixWorld.clone().invert(),te=calma?0:cl(n(.7,4)*2.2+.6);for(let i=0;i<2;i++){const s=i?-1:1,m=this.ME[i],w=new V3(m.x,m.y,m.z).applyMatrix4(iv);w.x*=s;if(!!i!==!!this.zu)w.x+=n(1.1,7)*.004,w.z+=n(.9,2)*.004;else w.y+=te*.002*Math.sin(t*17);
   const d=codo(u,i,w,i?-.05:-.12);u.uDe.value[i].set(d,i?.30:.42,(i?.05:.20)*te,t*(i?5:15))}
  // sombra de las manos sobre lo que tocan
  if(!this.so){const c=Object.assign(document.createElement('canvas'),{width:64,height:64}),x=c.getContext('2d'),q=x.createRadialGradient(32,32,2,32,32,32);q.addColorStop(0,'#000c');q.addColorStop(.45,'#0008');q.addColorStop(1,'#0000');x.fillStyle=q;x.fillRect(0,0,64,64);const tx=new T.CanvasTexture(c);this.so=[0,1].map(()=>{const m=new T.Mesh(new T.PlaneGeometry(.17,.26).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:tx,blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,depthWrite:false,depthTest:false}));m.renderOrder=-5;this.s.add(m);return m})}
  this.so.forEach((m,i)=>{const q=this.ME[i];m.position.set(q.x+Math.sin(this.ry)*.06,q.y-.035,q.z+Math.cos(this.ry)*.06);m.rotation.y=this.ry});
  // audífonos
  const h=u.uHe.value;this.ju.visible=!!this.ju.children.length;const pv=new V3(0,EY-.15,-.10),m=new T.Matrix4().makeTranslation(pv.x,pv.y,pv.z).multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(h.x,h.y,h.z,'ZYX'))).multiply(new T.Matrix4().makeTranslation(-pv.x,-pv.y,-pv.z));this.ju.matrixAutoUpdate=false;this.ju.matrix.multiplyMatrices(g.matrixWorld,m);
  // luz del cuarto, lámpara y monitor
  const A=cl(this.amb??.4,.02,.9),a=this.ry,f=(x,y,z,l)=>{l.position.set(this.pos.x+Math.sin(a+x)*z,EY-SIL+y,this.pos.z+Math.cos(a+x)*z);l.target.position.set(this.pos.x,EY-SIL-.1,this.pos.z)};f(.85,.8,1.2,this.lk);f(-.35,-.1,1,this.lp);this.hs.intensity=.08+A*1.75;this.lk.intensity=.14+A*2.7+[0,1.25,1.6,1.9][q.luz|0]*(1-.75*cl(A*3.2));f(2.2,.25,1.2,this.lr);f(-2.2,.25,1.2,this.lq);for(const l of[this.lr,this.lq]){l.intensity=led?2.2*(1-.6*cl(A*2.5)):0;if(led)l.color.setRGB(...led)}{const e=cl(.10+A*2.1+[0,.16,.2,.24][q.luz|0],0,1.05);for(const m of g.children)m.material.envMapIntensity=e*(m.material.vertexColors?.55:1)}this.lp.intensity=.25+(1-A)*.45+(calma?0:.05*Math.sin(t*3.1)*Math.sin(t*1.3+1))}
}
