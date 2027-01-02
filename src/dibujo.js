// ===== ESTILO DIBUJO ANIMADO =====  una capa encima del mundo realista: casa torcida, muebles exagerados, fotos repintadas a pincel y colores vivos
// Se elige en Ajustes (localStorage 'estilo': 'dibujo'; si no hay nada, realista). Con el realista nada de esto corre y el juego queda como siempre.
import*as T from'three';
const V3=T.Vector3,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),sua=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t)};
export const DIB=(()=>{try{return localStorage.getItem('estilo')==='dibujo'}catch{return false}})();
// ---- la casa torcida: las paredes se inclinan hacia arriba y el techo ondula. El piso no se mueve, y la puerta de entrada tampoco (ahí empieza otra escena)
const TUE=/* glsl */`
vec3 tuerce(vec3 p){if(p.x<-2.6||p.x>3.3||p.z<-.6||p.z>9.4||p.y<0.||p.y>3.2)return p;float h=min(p.y/2.6,1.1),k=h*h*.55+h*.45,f=1.-smoothstep(7.9,9.,p.z);
 return p+f*vec3(k*(.115*sin(p.z*1.25+.5)+.03*sin(p.z*3.1)),.075*smoothstep(1.,2.5,p.y)*sin(p.x*1.5+p.z*1.15+.4),k*.10*sin(p.x*1.45-.5));}
`;
export function tuerce(v){if(!DIB||v.x<-2.6||v.x>3.3||v.z<-.6||v.z>9.4||v.y<0||v.y>3.2)return v;const h=Math.min(v.y/2.6,1.1),k=h*h*.55+h*.45,f=1-sua(7.9,9,v.z),{x,y,z}=v;v.x+=f*k*(.115*Math.sin(z*1.25+.5)+.03*Math.sin(z*3.1));v.y+=f*.075*sua(1,2.5,y)*Math.sin(x*1.5+z*1.15+.4);v.z+=f*k*.10*Math.sin(x*1.45-.5);return v}
if(DIB){const C=T.ShaderChunk;
 C.common+='\n#ifndef RECTO\n'+TUE+'#endif\n';
 C.project_vertex=C.project_vertex.replace('mvPosition = modelViewMatrix * mvPosition;','#ifdef RECTO\nmvPosition=modelViewMatrix*mvPosition;\n#else\n{vec4 wT=modelMatrix*mvPosition;wT.xyz=tuerce(wT.xyz);mvPosition=viewMatrix*wT;}\n#endif');
 C.worldpos_vertex=C.worldpos_vertex.replace('worldPosition = modelMatrix * worldPosition;','worldPosition = modelMatrix * worldPosition;\n#ifndef RECTO\nworldPosition.xyz=tuerce(worldPosition.xyz);\n#endif');
 // color final: más vivo, sombras hacia el violeta y luces cálidas
 C.tonemapping_fragment=C.tonemapping_fragment.replace('#endif','{vec3 q=gl_FragColor.rgb;float l=dot(q,vec3(.2126,.7152,.0722)),s=1.-smoothstep(0.,.30,l);q=max(vec3(0.),mix(vec3(l),q,1.22));q*=mix(vec3(1.03,1.,.95),vec3(.97,.93,1.16),s);q+=s*smoothstep(.0,.03,l)*vec3(.006,.002,.014);gl_FragColor.rgb=q;}\n#endif')}
// lo que no se tuerce: el equipo (se corre entero, así la pantalla sigue siendo un rectángulo), tus manos y las personas
let DR;export function recto(o,sombra=1){if(!DIB||!o)return o;if(o.isMaterial){if(!o.defines?.RECTO){o.defines={...o.defines,RECTO:1};o.needsUpdate=true}return o}o.traverse(m=>{if(!m.isMesh)return;for(const a of[].concat(m.material))if(a&&!a.isShaderMaterial)recto(a);if(sombra&&!m.customDepthMaterial)m.customDepthMaterial=DR||(DR=recto(new T.MeshDepthMaterial))});return o}
// ---- más vértices donde los triángulos son grandes: si no, una pared plana no se puede doblar. Parte por el medio cada lado de más de `L` metros
export function tesela(g,M,L=.34){const A=g.attributes,N=Object.keys(A),P=A.position,n0=P.count,W=[],v=new V3,L2=L*L;let n=n0;for(let i=0;i<n;i++){v.fromBufferAttribute(P,i).applyMatrix4(M);W.push(v.x,v.y,v.z)}
 const I=g.index?g.index.array:Array.from({length:n},(_,i)=>i),O=[],d2=(a,b)=>{const x=W[a*3]-W[b*3],y=W[a*3+1]-W[b*3+1],z=W[a*3+2]-W[b*3+2];return x*x+y*y+z*z};let H=[];
 for(let i=0;i<I.length;i+=3){const a=I[i],b=I[i+1],c=I[i+2];(d2(a,b)>L2||d2(b,c)>L2||d2(c,a)>L2?H:O).push(a,b,c)}if(!H.length)return g;
 const E=new Map,D=Object.fromEntries(N.map(k=>[k,[]])),de=(k,i,c)=>i<n0?A[k].getComponent(i,c):D[k][(i-n0)*A[k].itemSize+c],mitad=(a,b)=>{if(d2(a,b)<=L2)return-1;const k=a<b?a*4194304+b:b*4194304+a;let m=E.get(k);if(m===undefined){m=n++;E.set(k,m);for(const q of N)for(let c=0;c<A[q].itemSize;c++)D[q].push((de(q,a,c)+de(q,b,c))/2);for(let c=0;c<3;c++)W.push((W[a*3+c]+W[b*3+c])/2)}return m};
 for(let r=0;r<6&&H.length;r++){const Q=[];for(let i=0;i<H.length;i+=3){let a=H[i],b=H[i+1],c=H[i+2],p=mitad(a,b),q=mitad(b,c),s=mitad(c,a);const t=(p>=0)+(q>=0)+(s>=0);if(!t){O.push(a,b,c);continue}if(t===3){Q.push(a,p,s,p,b,q,s,q,c,p,q,s);continue}
   // se gira para que el lado partido (o el que no) quede primero
   while(t===1?p<0:p>=0){[a,b,c]=[b,c,a];[p,q,s]=[q,s,p]}if(t===1)Q.push(a,p,c,p,b,c);else Q.push(a,b,q,a,q,s,s,q,c)}H=Q}for(const i of H)O.push(i);
 const G=new T.BufferGeometry;for(const k of N){const a=A[k],z=a.itemSize,d=new Float32Array(n*z);for(let i=0,j=0;i<n0;i++)for(let c=0;c<z;c++)d[j++]=a.getComponent(i,c);d.set(D[k],n0*z);G.setAttribute(k,new T.BufferAttribute(d,z))}G.setIndex(O);return G}
// una superficie plana (el espejo) que acompaña a la pared
export function curva(m,nx,ny){if(!DIB)return;const{width:w,height:h}=m.geometry.parameters,g=new T.PlaneGeometry(w,h,nx,ny),P=g.attributes.position,v=new V3;m.updateWorldMatrix(true,false);const B=m.matrixWorld.clone().invert();for(let i=0;i<P.count;i++){tuerce(v.fromBufferAttribute(P,i).applyMatrix4(m.matrixWorld)).applyMatrix4(B);P.setXYZ(i,v.x,v.y,v.z)}g.computeBoundingSphere();m.geometry=g}
// ---- muebles exagerados. f(p): cambia un punto en medidas de `R`; los normales salen de mirar los puntos de al lado
export function deforma(R,f,L=.22){if(!DIB||!R)return;R.updateWorldMatrix(true,true);const inv=R.matrixWorld.clone().invert(),hecho=new Map;R.traverse(m=>{if(!m.isMesh||m.userData.def)return;m.userData.def=1;const M=inv.clone().multiply(m.matrixWorld),B=M.clone().invert(),k=m.geometry.uuid+M.elements.map(x=>x.toFixed(4)).join();let G=hecho.get(k);if(!G){/* solo los vértices que se usan: los muebles comparten una misma lista */const g0=m.geometry,ix=g0.index,de=new Map,I=[];if(ix){for(let i=0;i<ix.count;i++){const q=ix.getX(i);let j=de.get(q);if(j===undefined)de.set(q,j=de.size);I.push(j)}}let g=g0;if(ix){g=new T.BufferGeometry;const l=[...de.keys()];for(const n in g0.attributes){const a=g0.attributes[n],z=a.itemSize,d=new Float32Array(l.length*z);l.forEach((q,j)=>{for(let c=0;c<z;c++)d[j*z+c]=a.getComponent(q,c)});g.setAttribute(n,new T.BufferAttribute(d,z))}g.setIndex(I)}
   G=tesela(g,M,L);if(G===g0)G=g0.clone();const P=G.attributes.position,N=G.attributes.normal,n=P.count,p=new Float32Array(n*3),q=new Float32Array(n*3),a=new V3,b=new V3,u=new V3,w=new V3,c=new V3,d=new V3,nm=new T.Matrix3().getNormalMatrix(M),ni=new T.Matrix3().getNormalMatrix(B),e=.004;
   for(let i=0;i<n;i++){a.fromBufferAttribute(P,i).applyMatrix4(M);if(N){b.fromBufferAttribute(N,i).applyMatrix3(nm).normalize();u.set(Math.abs(b.y)<.9?0:1,Math.abs(b.y)<.9?1:0,0).cross(b).normalize();w.crossVectors(b,u);c.copy(a).addScaledVector(u,e);d.copy(a).addScaledVector(w,e);f(c);f(d)}f(a);if(N){c.sub(a);d.sub(a);c.cross(d).normalize().applyMatrix3(ni).normalize().toArray(q,i*3)}a.applyMatrix4(B).toArray(p,i*3)}
   G.setAttribute('position',new T.BufferAttribute(p,3));if(N)G.setAttribute('normal',new T.BufferAttribute(q,3));G.computeBoundingSphere();G.computeBoundingBox();hecho.set(k,G)}m.geometry=G;delete m.userData.radio})}
// cada mueble con su carácter. b: su caja, con el centro en 0; la pared queda de un lado y por ahí no crece
export const MUE={
 arm:b=>p=>{const H=b.max.y,h=cl(p.y/H,0,1.2),u=(p.x-b.min.x)/(b.max.x-b.min.x);/* ropero: panzón al medio, más ancho arriba */p.x=b.min.x+(p.x-b.min.x)*(.90+.26*h*h+.10*Math.sin(h*3.1));p.z=p.z*(.84+.24*h*h)+.075*Math.sin(h*2.9)+.03*h;p.y+=.075*h*(p.z/b.max.z)*h;return p},
 tro:b=>p=>{const h=cl(p.y/b.max.y,0,1.2);p.x=b.max.x-(b.max.x-p.x)*(1.08-.20*h);p.z=p.z*(1.06-.20*h)+.10*Math.sin(h*2.6);p.y+=.05*h*Math.sin(p.z*4.);return p},
 mes:b=>p=>{const h=cl(p.y/Math.min(.6,b.max.y),0,1.5),k=Math.min(h,1);p.x*=.80+.26*k;p.z=b.min.z+(p.z-b.min.z)*(.84+.22*k);p.x+=.03*k;return p},
 caj:b=>p=>{const h=cl(p.y/b.max.y,0,1);p.x*=.88+.18*h;p.z*=.88+.18*h;return p},
 bed:b=>p=>{const a=sua(b.min.z+.34,b.min.z+.02,p.z),h=cl(p.y/b.max.y,0,1.1);/* la cabecera crece y se abre; el colchón queda más gordo */p.y+=a*.34*h*h*(1+.35*Math.cos(p.x*3.))+(1-a)*.05*h;p.x*=1+a*.10*h*h;return p}};
// equipo: por nombre de modelo
const EQU=[[/^desk/,(b)=>{const t=b.max.y-.07;return p=>{const k=1-cl(p.y/t);p.x+=Math.sign(p.x)*-.075*k*sua(.2,.5,Math.abs(p.x));return p}}],
 [/^chair/,(b)=>{const H=b.max.y-b.min.y;return p=>{const h=sua(.45,1,(p.y-b.min.y)/H);p.y+=.09*h*H;p.x*=1+.20*h;p.x+=.05*h*h;return p}}],
 [/^case/,(b)=>{const H=b.max.y-b.min.y;return p=>{const h=(p.y-b.min.y)/H-.5;p.z*=1+.10*h;return p}}],
 [/^plant/,(b)=>{const H=b.max.y-b.min.y;return p=>{const h=cl((p.y-b.min.y)/H),k=sua(.3,1,h);p.x*=1+.22*k;p.z*=1+.22*k;p.y+=.10*H*k;return p}}],
 [/^(mic|cam|head|mouse)/,(b)=>{const c=b.getCenter(new V3);return p=>{const h=cl((p.y-b.min.y)/(b.max.y-b.min.y)),k=1+.16*sua(.25,.9,h);p.x=c.x+(p.x-c.x)*k;p.z=c.z+(p.z-c.z)*k;return p}}]];
export function exagera(n,G){if(!DIB)return;const q=EQU.find(q=>q[0].test(n));if(q){G.updateMatrixWorld(true);deforma(G,q[1](new T.Box3().setFromObject(G)),/^plant/.test(n)?9:.16)}
 if(/^(c0|pas|repi|wall|neon|plq|calle0)/.test(n)){const H=new Map;G.updateMatrixWorld(true);G.traverse(m=>{if(!m.isMesh)return;let g=H.get(m.geometry);if(!g)H.set(m.geometry,g=tesela(m.geometry,m.matrixWorld,/^(c0|pas)/.test(n)?.36:.2));m.geometry=g})}
 // mate, como pintado: el plástico y el metal casi no brillan
 G.traverse(m=>{const a=m.material;if(a?.isMeshStandardMaterial&&!a.userData.dib){a.userData.dib=1;a.roughness=Math.max(a.roughnessMap?1:.62,a.roughness);a.metalness*=.45;a.envMapIntensity=.85;a.normalScale?.multiplyScalar(.7)}})}
// ---- repintar: cada foto pasa una vez por el chip gráfico con un filtro de pincel (Kuwahara: junta los colores parecidos en manchas de borde neto) y queda a menor tamaño
let R0,ESC,QM,CAMQ;export const conMotor=R=>{R0=R};
const FIL=/* glsl */`varying vec2 v;uniform sampler2D t;uniform vec2 p;uniform float sa,co;
vec3 lee(vec2 d){return sqrt(max(texture2D(t,v+d*p).rgb,0.));}
void main(){vec3 m[4],s[4];for(int k=0;k<4;k++){m[k]=vec3(0.);s[k]=vec3(0.);}
 for(int j=0;j<=RA;j++)for(int i=0;i<=RA;i++){vec2 d=vec2(float(i),float(j));vec3 c=lee(d);m[0]+=c;s[0]+=c*c;c=lee(vec2(-d.x,d.y));m[1]+=c;s[1]+=c*c;c=lee(vec2(d.x,-d.y));m[2]+=c;s[2]+=c*c;c=lee(-d);m[3]+=c;s[3]+=c*c;}
 float n=float((RA+1)*(RA+1)),W=0.;vec3 o=vec3(0.);for(int k=0;k<4;k++){m[k]/=n;vec3 a=abs(s[k]/n-m[k]*m[k]);float w=1./(1.+pow((a.r+a.g+a.b)*900.,3.));w+=1e-5;o+=m[k]*w;W+=w;}o/=W;
 float l=dot(o,vec3(.3,.59,.11));o=mix(vec3(l),o,sa);o=(o-l)+mix(l,smoothstep(0.,1.,l),co);o=clamp(o,0.,1.);gl_FragColor=vec4(o*o,texture2D(t,v).a);}`;
export async function repinta(t,{sa=1.3,co=.35,ra=4,max=1024,paso=1}={}){const i=t.image;if(!DIB||!R0||!i||t.userData.pin)return t;t.userData.pin=1;const w0=i.width,h0=i.height,k=Math.min(1,max/Math.max(w0,h0)),w=Math.max(4,Math.round(w0*k)),h=Math.max(4,Math.round(h0*k));
 if(!QM){QM=new T.Mesh(new T.PlaneGeometry(2,2));QM.frustumCulled=false;ESC=new T.Scene;ESC.add(QM);CAMQ=new T.Camera}
 const u=new T.Texture(i);u.flipY=false;u.colorSpace=T.SRGBColorSpace;u.wrapS=t.wrapS;u.wrapT=t.wrapT;u.minFilter=T.LinearFilter;u.generateMipmaps=false;u.needsUpdate=true;
 const m=new T.ShaderMaterial({defines:{RA:ra},uniforms:{t:{value:u},p:{value:new T.Vector2(paso/w,paso/h)},sa:{value:sa},co:{value:co}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:FIL,depthTest:false,depthWrite:false,blending:T.NoBlending,toneMapped:false}),rt=new T.WebGLRenderTarget(w,h,{depthBuffer:false,generateMipmaps:false});rt.texture.colorSpace=T.SRGBColorSpace;
 const an=R0.getRenderTarget(),d=new Uint8ClampedArray(w*h*4);try{QM.material=m;R0.setRenderTarget(rt);R0.render(ESC,CAMQ);R0.setRenderTarget(an);await R0.readRenderTargetPixelsAsync(rt,0,0,w,h,new Uint8Array(d.buffer));const b=await createImageBitmap(new ImageData(d,w,h),{premultiplyAlpha:'none',colorSpaceConversion:'none'});t.dispose();t.image=b;t.needsUpdate=true}catch(e){console.warn('sin pintar',e)}finally{R0.setRenderTarget(an);rt.dispose();u.dispose();m.dispose()}return t}
// qué fotos se repintan y cuánto
const QUE=[[/^f-esc\.webp/,{sa:1.45,ra:3,max:2048}],[/^f-lan\.webp/,{sa:1.9,ra:5,max:512}],[/^f-(mar|pin|alf|tel)\.webp/,{sa:1,co:0,ra:5,max:256}],[/^calle-(lad|cla|yeso|asf|ver|bit|tr1|tr2|obj|tro)\.webp/,{sa:1.45,ra:4,max:512}],[/^cielo-[0-3]\.webp/,{sa:1.6,ra:5,max:1024,paso:1.5}],[/^cu-[abmtjzrcpgn]\w*\.webp/,{sa:1.18,co:.15,ra:3}],[/^nev-[np]\.webp/,{sa:1.3,ra:3}]];
export const pincel=n=>{const k=n.split('/').pop();return QUE.find(q=>q[0].test(k))?.[1]};
// las texturas de los objetos
export async function pintaG(n,G){if(!DIB||/^(cu|c0|pas|repi|nev)/.test(n))return;const S=new Set;G.traverse(m=>{const t=m.material?.map;if(t)S.add(t)});await Promise.all([...S].map(t=>repinta(t,{sa:1.35,ra:3})))}
// ===== TEXTURAS PROPIAS ===== dibujadas a mano alzada con trazos; se repiten sin costura
const az=s=>()=>(s=(s*16807+11)%2147483647)/2147483647,hex=(r,g,b,a=1)=>`rgba(${r|0},${g|0},${b|0},${a})`;
const lie=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c},tx=(c,srgb=1)=>{const t=new T.CanvasTexture(c);t.flipY=false;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;return t};
// dibuja algo y sus copias a los lados, para que el borde izquierdo siga en el derecho
const rep=(x,w,h,f)=>{for(const a of[-w,0,w])for(const b of[-h,0,h]){x.save();x.translate(a,b);f();x.restore()}};
// pincelada: una tira que se afina en las puntas y tiembla un poco
function pinc(x,r,X,Y,L,A,g,c){const n=6,P=[],Q=[];let d=0;for(let i=0;i<=n;i++){const u=i/n,e=A*.5*Math.sin(Math.PI*(.12+.76*u))*(.8+.4*r());d+=(r()-.5)*A*.35;P.push([u*L-L/2,d-e]);Q.unshift([u*L-L/2,d+e])}x.save();x.translate(X,Y);x.rotate(g);x.fillStyle=c;x.beginPath();x.moveTo(...P[0]);for(const p of[...P,...Q].slice(1))x.lineTo(...p);x.closePath();x.fill();x.restore()}
const manchas=(x,w,h,r,n,L,A,g,tono)=>{for(let i=0;i<n;i++){const s=r()*2147483000|0,X=r()*w,Y=r()*h,l=L*(.6+r()*.8),a=A*(.6+r()*.8),q=g+(r()-.5)*.5,c=tono(r()),m=l/2+a;for(const u of[-w,0,w])for(const v of[-h,0,h])if(X+u>-m&&X+u<w+m&&Y+v>-m&&Y+v<h+m)pinc(x,az(s+1),X+u,Y+v,l,a,q,c)}};
// línea temblorosa
const tiem=(x,r,a,b,c,d,w,col,n=8,am=3)=>{x.strokeStyle=col;x.lineWidth=w;x.lineCap='round';x.lineJoin='round';x.beginPath();for(let i=0;i<=n;i++){const u=i/n,k=i&&i<n?am:0;x.lineTo(a+(c-a)*u+(r()-.5)*k,b+(d-b)*u+(r()-.5)*k)}x.stroke()};
// tabla de madera en [X,Y,W,H], con la veta a lo largo de x
function tabla(x,r,X,Y,W,H,[R,G,B],gr=1){const q=[0,1,2,3].map(()=>(r()-.5)*H*.07);x.save();x.beginPath();x.moveTo(X,Y+q[0]);x.lineTo(X+W,Y+q[1]);x.lineTo(X+W,Y+H+q[2]);x.lineTo(X,Y+H+q[3]);x.closePath();x.fillStyle=hex(R,G,B);x.fill();x.clip();
 for(let i=0;i<9;i++)pinc(x,r,X+r()*W,Y+r()*H,W*(.3+r()*.4),H*.22,(r()-.5)*.05,r()<.5?hex(R*1.13,G*1.14,B*1.1,.55):hex(R*.86,G*.82,B*.8,.5));
 const no=r()<.55?[X+W*(.15+r()*.7),Y+H*(.3+r()*.4),H*(.10+r()*.07)]:null,veta=y=>{x.beginPath();for(let i=0;i<=40;i++){const a=X+W*i/40;let b=y+Math.sin(i*.33+y*.13)*H*.035;if(no){const d=(a-no[0])/(no[2]*2.6),e=y-no[1];b+=Math.sign(e||1)*no[2]*1.5*Math.exp(-d*d)*Math.exp(-Math.abs(e)/(H*.25))}x.lineTo(a,b)}};
 for(let i=0,n=5+r()*3|0;i<n;i++){veta(Y+H*(i+.3+r()*.5)/n);x.strokeStyle=hex(R*.66,G*.58,B*.52,.75);x.lineWidth=(1.5+r()*3)*gr;x.stroke()}
 if(no){for(const[k,c]of[[1,hex(R*.55,G*.46,B*.42)],[.62,hex(R*.78,G*.68,B*.6)],[.3,hex(R*.42,G*.34,B*.32)]]){x.fillStyle=c;x.beginPath();x.ellipse(no[0],no[1],no[2]*1.5*k,no[2]*k,.1,0,7);x.fill()}}
 x.fillStyle=hex(R*1.32,G*1.3,B*1.2,.6);x.fillRect(X,Y+H*.03,W,H*.055);x.fillStyle=hex(R*.5,G*.4,B*.42,.55);x.fillRect(X,Y+H*.91,W,H*.12);x.restore()}
const DIBU={
 't-piso':()=>lie(1024,1024,(x,w,h)=>{const r=az(41),n=7,C=[[206,126,62],[188,106,50],[221,146,76],[174,97,52],[212,133,58]];x.fillStyle='#4a2418';x.fillRect(0,0,w,h);for(let j=0;j<n;j++){const H=h/n,a=w*(.15+r()*.6);for(const[X,W,c]of[[a-w,w*.58,1],[a-w*.42,w*.42,2],[a,w*.58,1],[a+w*.58,w*.42,2]]){const q=az(j*97+c*31+5),k=C[(j*2+c)%5];tabla(x,q,X+4,j*H+4,W-8,H-8,k,1.3);for(const u of[14,W-26]){x.fillStyle='#3a1a12';x.beginPath();x.arc(X+u+6,j*H+H*.27,5,0,7);x.arc(X+u+6,j*H+H*.74,5,0,7);x.fill()}}}}),
 't-los':()=>lie(1024,1024,(x,w,h)=>{const r=az(17),n=6,s=w/n;x.fillStyle='#3c4a4e';x.fillRect(0,0,w,h);for(let j=0;j<n;j++)for(let i=0;i<n;i++)losa(x,r,i*s,j*s,s,(i+j)%2?[238,221,178]:[78,146,142])}),
 't-aje':()=>lie(1024,1024,(x,w,h)=>{const r=az(29),n=8,s=w/n;x.fillStyle='#2b3350';x.fillRect(0,0,w,h);for(let j=0;j<n;j++)for(let i=0;i<n;i++)losa(x,r,i*s,j*s,s,(i+j)%2?[240,232,206]:[70,96,168])}),
 't-azu':()=>lie(1024,1024,(x,w,h)=>{const r=az(53),H=h/9;x.fillStyle='#8a9a86';x.fillRect(0,0,w,h);for(let j=0;j<9;j++){const n=6,W=w/n,o=0;for(let i=0;i<n;i++){const q=r();losa(x,r,i*W+o,j*H,W,q<.1?[244,178,74]:q<.2?[112,184,170]:[248,238,206],H)}}}),
 't-lad':()=>lie(1024,1024,(x,w,h)=>{const r=az(61),n=10,H=h/n;x.fillStyle='#d8cdbc';x.fillRect(0,0,w,h);for(let j=0;j<n;j++)for(let i=-1;i<4;i++){const W=w/4,X=i*W+(j%2)*W/2,q=az(j*19+((i+4)%4)*7+3),v=q();losa(x,q,X,j*H,W,[238-v*50,232-v*54,226-v*54],H)}}),
 't-mad':()=>lie(1024,1024,(x,w,h)=>{const r=az(71),n=6;x.fillStyle='#6a5a50';x.fillRect(0,0,w,h);x.translate(w,0);x.rotate(Math.PI/2);for(let j=0;j<n;j++){const v=.82+r()*.2;tabla(x,r,-4,j*h/n+4,w+8,h/n-8,[238*v,224*v,206*v],1.3)}})};
// baldosa pintada: color parejo, pinceladas, un borde claro y otro oscuro, y esquinas que no son rectas
function losa(x,r,X,Y,W,[R,G,B],H=W){const g=Math.min(W,H)*.045,q=()=>g+(r()-.5)*g*1.1,v=.93+r()*.12,P=[[X+q(),Y+q()],[X+W-q(),Y+q()],[X+W-q(),Y+H-q()],[X+q(),Y+H-q()]];R*=v;G*=v;B*=v;const L=c=>{x.lineJoin='round';x.beginPath();P.forEach(p=>x.lineTo(...p));x.closePath();x.fillStyle=c;x.fill()};L(hex(R,G,B));x.save();x.clip();for(let i=0;i<7;i++)pinc(x,r,X+r()*W,Y+r()*H,W*(.35+r()*.4),H*.16,-.6+(r()-.5)*.5,r()<.5?hex(R*1.09,G*1.09,B*1.08,.6):hex(R*.9,G*.89,B*.92,.5));const b=Math.min(W,H)*.06;x.fillStyle=hex(255,250,232,.38);x.beginPath();[P[0],P[1],[P[1][0]-b,P[1][1]+b],[P[0][0]+b,P[0][1]+b],[P[3][0]+b,P[3][1]-b],P[3]].forEach(p=>x.lineTo(...p));x.fill();x.fillStyle=hex(40,20,50,.24);x.beginPath();[P[2],P[3],[P[3][0]+b,P[3][1]-b],[P[2][0]-b,P[2][1]-b],[P[1][0]-b,P[1][1]+b],P[1]].forEach(p=>x.lineTo(...p));x.fill();x.restore()}
// la veta de los muebles va a lo largo de y; su color medio es el de la foto que reemplaza, así el tinte de cada mueble sigue valiendo
DIBU['f-mad']=()=>lie(512,1024,(x,w,h)=>{const r=az(83);x.translate(w,0);x.rotate(Math.PI/2);const n=3;x.fillStyle='#6b4a30';x.fillRect(0,0,h,w);for(let j=0;j<n;j++)tabla(x,r,-6,j*w/n,h+12,w/n,[176,138,92],1.1)});
// trazos que se suman a todo lo que se ve de cerca: r largos (madera), g tela, b manchas
DIBU['t-det']=()=>lie(512,512,(x,w,h)=>{const c=['#f00','#0f0','#00f'];const A=c.map((_,k)=>lie(w,h,y=>{const r=az(7+k*13);y.fillStyle='#808080';y.fillRect(0,0,w,h);manchas(y,w,h,r,[90,150,110][k],[260,70,120][k],[14,14,44][k],[0,.8,-.6][k],q=>{const v=q<.5?60+q*90:150+q*70;return hex(v,v,v,.42)})}).getContext('2d').getImageData(0,0,w,h).data),d=x.createImageData(w,h);for(let i=0;i<d.data.length;i+=4){for(let k=0;k<3;k++)d.data[i+k]=A[k][i];d.data[i+3]=255}x.putImageData(d,0,0)});
const PLA=()=>lie(4,4,x=>{x.fillStyle='rgb(128,128,255)';x.fillRect(0,0,4,4)});
// textura propia que reemplaza a un archivo, o nada
export function propia(n){if(!DIB)return null;const k=n.split('/').pop().replace(/\.webp.*/,'');if(DIBU[k])return tx(DIBU[k](),k!=='t-det');if(/^t-(piso|los|aje|azu|lad|mad|yeso)-n$/.test(k))return tx(PLA(),0);return null}
// ---- empapelados: 0 rayas con rombos, 1 liso a pinceladas, 2 ladrillo, 3 madera, 4 lunares. Se multiplican por el color que eligió el jugador
export const EMP=n=>{const t=tx(lie(1024,1024,(x,w,h)=>{const r=az(101+n);x.fillStyle='#f2f2f2';x.fillRect(0,0,w,h);
 if(n===0){const N=6,W=w/N;for(let i=0;i<N;i+=2){x.fillStyle='#b9b4c4';x.beginPath();for(let y=0;y<=16;y++)x.lineTo(i*W+Math.sin(y*Math.PI/8+i)*5,y*h/16);for(let y=16;y>=0;y--)x.lineTo(i*W+W+Math.sin(y*Math.PI/4+i*2)*6,y*h/16);x.fill()}
  for(let i=0;i<N;i++)for(let j=0;j<4;j++){const X=(i+.5)*W,Y=(j+(i%2?.5:0)+.25)*h/4,a=i%2?'#c2bccb':'#fffdf4',s=W*.20;x.save();x.translate(X,Y);x.rotate((r()-.5)*.3);x.fillStyle=a;if(i%2){/* rombo */x.beginPath();x.moveTo(0,-s*1.5);x.lineTo(s*.8,0);x.lineTo(0,s*1.5);x.lineTo(-s*.8,0);x.fill()}else{/* hoja doble */for(const q of[-1,1]){x.beginPath();x.moveTo(0,s*1.2);x.quadraticCurveTo(q*s*1.5,s*.2,q*s*.35,-s*1.3);x.quadraticCurveTo(0,-s*.2,0,s*1.2);x.fill()}}x.restore()}
  for(let i=0;i<N;i++)for(const d of[7,-7])tiem(x,az(i*5+9),i*W+(i%2?-d:d)+(d>0?0:0),-4,i*W+(i%2?-d:d),h+4,3,i%2?'#ffffffb0':'#8f8a9c90',12,0)}
 if(n===4)for(let j=0;j<4;j++)for(let i=0;i<4;i++){const X=(i+(j%2?.75:.25))*w/4,Y=(j+.5)*h/4;rep(x,w,h,()=>{const q=az(i*7+j*3+1);x.fillStyle='#aaa3b8';x.beginPath();for(let a=0;a<14;a++){const e=42*(.88+q()*.26);x.lineTo(X+Math.cos(a*.449)*e,Y+Math.sin(a*.449)*e)}x.fill();x.fillStyle='#ffffff66';x.beginPath();x.ellipse(X-10,Y-12,15,9,-.6,0,7);x.fill()})}
 manchas(x,w,h,r,n===1?150:90,210,46,n===1?-.7:1.45,q=>q<.5?hex(120,100,150,.07):hex(255,255,245,.16))}));const m=n===0?1.5:n===4?1.3:1.6;t.repeat.set(1/m,1/m);return t};
// colores de la casa cuando el jugador no eligió otro
export const COLC=['#7fc4b4'];
// color de las familias de foto: la madera va al naranja y las telas grises, a mostaza
export const VIVO=/* glsl */`{float l=dot(diffuseColor.rgb,vec3(.2126,.7152,.0722)),M=max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b)),s=(M-min(diffuseColor.r,min(diffuseColor.g,diffuseColor.b)))/max(M,1e-4);FAMI diffuseColor.rgb=max(vec3(0.),mix(vec3(l),diffuseColor.rgb,1.25));}`;
export const vivo=f=>VIVO.replace('FAMI',f==='mad'?'diffuseColor.rgb*=vec3(1.22,.94,.66);':f==='tel'||f==='alf'?'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.9,.62,.16)*(l+.05),(1.-smoothstep(.10,.28,s))*(1.-smoothstep(.20,.42,l)));':f==='pin'?'diffuseColor.rgb*=mix(vec3(1.),vec3(1.05,.98,.82),smoothstep(.3,.6,l));':'')
