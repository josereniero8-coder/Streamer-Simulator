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
// ---- sombra de contacto y brillos
const mancha=()=>pide('mancha',()=>Promise.resolve(tex(lienzo(128,128,(x)=>{const g=x.createRadialGradient(64,64,8,64,64,64);g.addColorStop(0,'#000');g.addColorStop(.55,'#0009');g.addColorStop(1,'#0000');x.fillStyle=g;x.fillRect(0,0,128,128)}))));
let MAN;const sombra=(w,d,a=.5)=>{const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:MAN,transparent:true,opacity:a,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}));m.rotation.x=-Math.PI/2;m.scale.set(w,d,1);m.renderOrder=1;return m};
let MA2;const sombraR=(w,d,a=.5)=>{MA2=MA2||tex(lienzo(128,128,x=>{const d=x.createImageData(128,128),f=v=>{const u=cl((Math.min(v,127-v)-6)/30,0,1);return u*u*(3-2*u)};for(let i=0;i<16384;i++)d.data[i*4+3]=255*f(i%128)*f(i>>7);x.putImageData(d,0,0)}));const m=sombra(w*1.5,d*1.5,a);m.material.map=MA2;return m};
let HAZ;const brillo=(w,h,c,a)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:HAZ,color:c,transparent:true,opacity:a,blending:T.AdditiveBlending,depthWrite:false}));m.renderOrder=2;return m};
// ---- pantallas: un lienzo del juego se ve en el monitor
const PAN={p:null,p2:null},pantalla=(q,c)=>{if(!c)return;let t=PAN[q];if(!t||t.image!==c){t?.dispose();t=PAN[q]=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=T.LinearFilter;MON[q]&&(MON[q].material.map=t,MON[q].material.color.set('#fff'),MON[q].material.needsUpdate=true)}if(q==='p'&&E){const m=E.T.mon,[a,b]=m===0?[.73,1]:m>2?[1,.77]:[1,1];t.repeat.set(a,b);t.offset.set((1-a)/2,(1-b)/2)}t.needsUpdate=true},MON={p:null,p2:null};
// ===== LUZ Y SOMBRAS =====
// SOL entra solo por el hueco de la ventana (se calcula contra el marco, sin mapa) y KEY es la luz suave del cuarto; las dos proyectan la sombra de muebles y equipo.
let KEY,sucio=3,cuadro=0;const VX=-2.16,VZ=1.2,VY=1.4,US={uSom:{value:.4},uCie:{value:new T.Color},uLam:{value:new T.Color}};
const DSOL=[[-1,.62,.10],[-1,.42,-.42],[-1,.19,-.52],[-1,.62,.34]],ISOL=[15,13,5.5,.8],CSOL=['#fff0d4','#ffd29a','#ff9a5c','#9db8ff'],IKEY=[1.25,1.2,.85,.75],CKEY=['#fdfaf4','#fff0da','#ffdcb0','#ffd6a6'];
const VENT=/* glsl */`
float entre(float v,float h,float w){return smoothstep(-h-w,-h+w,v)-smoothstep(h-w,h+w,v);}
float ventana(vec3 p,vec3 l,float a,float b){if(l.x>-.02)return 0.;float t=(${VX}-p.x)/l.x;if(t<0.)return 0.;vec2 q=(p+l*t).zy-vec2(${VZ},${VY});float w=a+b*t;return entre(q.x,.575,w)*entre(q.y,.475,w)*(1.-.92*entre(q.x,.068,w));}
vec3 alMundo(vec3 v){return transpose(mat3(viewMatrix))*v;}
`;
{const C=T.ShaderChunk,a='getDirectionalLightInfo( directionalLight, directLight );';C.lights_pars_begin=VENT+C.lights_pars_begin;C.lights_fragment_begin=C.lights_fragment_begin.replace(a,a+`
		#if UNROLLED_LOOP_INDEX == 0
		{float ve=ventana(alMundo(geometryPosition)+cameraPosition,alMundo(directLight.direction),.008,.012);directLight.color*=ve;directLight.visible=ve>.004;} // donde no llega el sol no se busca su sombra
		#endif
		`)}
// superficies del cuarto: luz ya calculada en Blender + sombras vivas + sol de la ventana (+ reflejo en el piso)
function pared3(o,t){const m=new T.MeshLambertMaterial(o);m.userData.t=t;m.customProgramCacheKey=()=>'cuarto'+t;m.onBeforeCompile=q=>{Object.assign(q.uniforms,US);q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nuniform float uSom;uniform vec3 uCie,uLam;').replace('#include <lights_lambert_fragment>','').replace('#include <lights_fragment_begin>','').replace('#include <lights_fragment_maps>','').replace('#include <lights_fragment_end>','').replace(/vec3 outgoingLight = [^;]+;/,`
 vec3 Ng=normalize(vNormal),pW=alMundo(-vViewPosition)+cameraPosition,L0=directionalLights[0].direction,L1=directionalLights[1].direction;float s0=1.,s1=1.;
 float ve=ventana(pW,alMundo(L0),.006,.011)*step(.001,dot(normal,L0));
 #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 1
 if(receiveShadow){if(ve>.004)s0=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,1.,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]);s1=getShadow(directionalShadowMap[1],directionalLightShadows[1].shadowMapSize,1.,directionalLightShadows[1].shadowBias,directionalLightShadows[1].shadowRadius,vDirectionalShadowCoord[1]);}
 #endif
 float k1=dot(Ng,L1);vec3 base=diffuseColor.rgb;
 #ifdef USE_LIGHTMAP
 base*=texture2D(lightMap,vLightMapUv).rgb*lightMapIntensity*RECIPROCAL_PI;
 #endif
 base*=mix(1.,s1,uSom*smoothstep(-.02,.4,k1))*clamp(1.+(dot(normal,L1)-k1)*.9,.55,1.4);
 base+=diffuseColor.rgb*directionalLights[0].color*max(0.,dot(normal,L0))*s0*ve*RECIPROCAL_PI*${t==='h'?'.62':'1.'};
 ${t==='f'?`{vec3 V=normalize(cameraPosition-pW),nW=alMundo(normalize(mix(Ng,normal,.22))),r=reflect(-V,nW);float c=max(0.,dot(V,nW)),fr=.045+.75*pow(1.-c,4.);base+=uCie*fr*ventana(pW,r,.05,.09)*(.6+.4*s1);float t=2.27/max(.05,r.y);vec2 q=(pW+r*t).xz-vec2(0.,2.);base+=uLam*fr*(1.-smoothstep(.10,.42,length(q)));base+=uCie*fr*.10*s1;}`:''}
 vec3 outgoingLight=base;`)};return m}
const sombrea=(o,c=true,r=true)=>o.traverse(m=>{if(!m.isMesh)return;const a=m.material;if(!a||a.transparent||a.blending!==T.NormalBlending)return;m.castShadow=c;m.receiveShadow=r});
function luzDe(f){const v=new V3(...DSOL[f]).normalize();SOL.target.position.set(0,.9,1.9);SOL.position.copy(SOL.target.position).addScaledVector(v,6);SOL.intensity=ISOL[f];SOL.color.set(CSOL[f]);KEY.target.position.set(0,.9,1.9);KEY.position.copy(KEY.target.position).add(f>1?new V3(.4,5,3):new V3(-2.7,4.4,2.9));KEY.intensity=IKEY[f];KEY.color.set(CKEY[f]);US.uSom.value=f>1?.5:.42;US.uCie.value.set(['#dcecff','#ffe2b8','#f0a07c','#2c3d72'][f]).multiplyScalar([1.5,1.5,.9,.5][f]);US.uLam.value.set('#ffe6bd').multiplyScalar(f>1?2.6:.25);sucio=3}
// ===== LA CALLE DE LA VENTANA =====
// la textura de otro momento del día suelta su memoria de video (se vuelve a subir si hace falta)
const suelta=(a,b)=>{if(a&&a!==b)a.dispose()};let CALLE;async function calle(f){if(!CALLE){const g=(await modelo('calle')).clone(),G=new T.Group;CALLE={G,p:{}};g.traverse(o=>{if(o.isMesh)CALLE.p[o.name]=o});const c=new T.Mesh(new T.SphereGeometry(115,40,20,-Math.PI/2,Math.PI,gr(36),gr(60)),new T.MeshBasicMaterial({side:T.BackSide}));CALLE.p.c=c;const k=CALLE.p.k;G.add(g,c);c.position.y=1.4;g.rotation.y=Math.PI/2;G.position.set(-2.1,0,VZ);for(const n in CALLE.p){const m=CALLE.p[n];m.material=new T.MeshBasicMaterial({toneMapped:false,side:n==='c'?T.BackSide:T.FrontSide});m.updateMatrix();m.matrixAutoUpdate=false}
  // el coche va dentro de un grupo: la malla comprimida guarda su propia altura y no hay que pisarla
  const co=CALLE.co=new T.Group;co.visible=false;k.parent.add(co);co.add(k);const som=new T.Mesh(new T.PlaneGeometry(5.6,2.9),new T.MeshBasicMaterial({color:'#000',alphaMap:HAZ,transparent:true,opacity:.85,depthWrite:false,toneMapped:false}));som.rotation.x=-Math.PI/2;som.position.y=.015;co.add(som);const P=CALLE.p;P.h.material.vertexColors=true;P.h.material.side=T.DoubleSide;P.h.renderOrder=1;
  const ces=await imagen(U('t-cesped.webp'),1);ces.colorSpace=T.NoColorSpace;ces.needsUpdate=true;P.s.material.onBeforeCompile=o=>{o.uniforms.ces={value:ces};o.vertexShader=o.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vPas;').replace('#include <project_vertex>','#include <project_vertex>\nvPas=(modelMatrix*vec4(transformed,1.)).zx;');o.fragmentShader=o.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vPas;uniform sampler2D ces;').replace('#include <map_fragment>','#include <map_fragment>\nvec3 pa=texture2D(ces,vPas/2.3).rgb*2.,pb=texture2D(ces,vPas.yx/7.1+.37).rgb*2.;diffuseColor.rgb*=pa*pa*mix(vec3(1.),pb,.6);')};
  // faros del coche que pasa
  CALLE.fa=[-.6,.6].map(z=>{const s=new T.Sprite(new T.SpriteMaterial({map:HAZ,color:'#ffedc4',blending:T.AdditiveBlending,transparent:true,depthWrite:false,toneMapped:false}));s.scale.setScalar(1.3);s.position.set(2.3,.72,z);co.add(s);return s})}
 const I=await Promise.all([...'nlsk'].map(q=>imagen(U(`calle-${q}-${f}.webp`))).concat(imagen(U(`cielo${f}.webp`))));CALLE.f=f;['n','l','s','k'].forEach((q,i)=>{suelta(CALLE.p[q].material.map,I[i]);CALLE.p[q].material.map=I[i];if(q!=='k')CALLE.p[q].material.color.setScalar([1.08,1.05,1.15,1.7][f]);CALLE.p[q].material.needsUpdate=true});CALLE.p.h.material.map=CALLE.p.s.material.map;CALLE.p.h.material.color.copy(CALLE.p.s.material.color).multiplyScalar(2);CALLE.p.h.material.needsUpdate=true;const c=I[4];c.repeat.y=-1;c.offset.y=1;suelta(CALLE.p.c.material.map,c);CALLE.p.c.material.map=c;CALLE.p.c.material.needsUpdate=true;for(const s of CALLE.fa)s.visible=f>1;return CALLE.G}
let AUT={t:6,on:0};function autos(dt){const k=CALLE?.co;if(!k||CALMA)return;if(!AUT.on){k.visible=false;if((AUT.t-=dt)>0)return;const d=Math.random()<.5?1:-1;AUT={on:1,d,x:-46*d,v:7+Math.random()*4,t:5+Math.random()*14};k.rotation.y=d>0?0:Math.PI;k.position.set(AUT.x,-2.94,d>0?-10.1:-11.6);CALLE.p.k.material.color.set(['#fff','#8fb4e8','#e8a0a0','#d8d8d8','#9fd0a8'][Math.random()*5|0]);k.visible=true;return}AUT.x+=AUT.d*AUT.v*dt;k.position.x=AUT.x;if(AUT.x*AUT.d>46)AUT.on=0}
// ===== LUGARES =====
class Lugar{
 constructor(n){this.n=n;this.g=new T.Group();this.cosas={};this.usa=[];this.cho=[];this.anim=[]}
 async casco(){const n=this.n,[g,d]=await Promise.all([modelo(n),datos(n)]);this.d=d;const G=this.s=g;this.pz={};G.traverse(o=>{if(o.isMesh)this.pz[o.name]=o});const{w,f,t}=this.pz;
  for(const o of[w,f,t]){if(o.geometry.attributes.uv1)continue;const p=o.geometry.attributes.position,nr=o.geometry.attributes.normal,u=new Float32Array(p.count*2);o.updateWorldMatrix(true,false);const v=new V3,q=new V3,nm=new T.Matrix3().getNormalMatrix(o.matrixWorld);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);q.fromBufferAttribute(nr,i).applyMatrix3(nm).normalize();if(Math.abs(q.y)>.7)u.set([v.x,v.z],i*2);else u.set([Math.abs(q.x)>.7?v.z:v.x,v.y],i*2)}o.geometry.setAttribute('uv1',o.geometry.attributes.uv);o.geometry.setAttribute('uv',new T.BufferAttribute(u,2))}
  this.cho=d.c.map(([a,b,c,e])=>[a,b,-e,-c]);this.def={};this.lg={};this.mv={};this.partir();this.g.add(G);return this}
 // los muebles vienen en una sola malla: se separan según el rectángulo de piso que ocupa cada uno
 partir(){const o=this.pz.b;if(!o)return;const P=o.geometry.attributes.position,I=o.geometry.index.array,v=new V3,Q=new Float32Array(P.count*3),L=MV.map(()=>[]);o.updateWorldMatrix(true,false);for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld);Q.set([v.x,v.y,v.z],i*3)}
  for(let i=0;i<I.length;i+=3){const x=(Q[I[i]*3]+Q[I[i+1]*3]+Q[I[i+2]*3])/3,z=(Q[I[i]*3+2]+Q[I[i+1]*3+2]+Q[I[i+2]*3+2])/3;let k=0,b=9;MV.forEach((_,j)=>{const[a,c,d,e]=this.cho[j],h=Math.max(a-x,x-c,0)+Math.max(d-z,z-e,0);if(h<b){b=h;k=j}});L[k].push(I[i],I[i+1],I[i+2])}
  MV.forEach((id,j)=>{const g=new T.BufferGeometry;for(const n in o.geometry.attributes)g.setAttribute(n,o.geometry.attributes[n]);g.setIndex(L[j]);const m=new T.Mesh(g,o.material);m.applyMatrix4(o.matrixWorld);const x=new T.Box3;for(const i of L[j])x.expandByPoint(v.set(Q[i*3],Q[i*3+1],Q[i*3+2]));const c=x.getCenter(new V3),z=x.getSize(new V3),q=new T.Group,G=new T.Group;q.add(m);q.position.set(-c.x,0,-c.z);G.add(q);const s=sombraR(z.x,z.z,.55);s.position.y=.004;G.add(s);x.translate(new V3(-c.x,0,-c.z));G.userData={k:id,caja:x,malla:m,dentro:q};this.g.add(G);this.mv[id]=G;this.def[id]={t:'p',x:c.x,z:c.z,a:0}});o.removeFromParent();this.cho=[]}
 cosa(id){return this.cosas[id]||this.mv[id]}
 async luz(fase,col,pat){const tk=this.tk=(this.tk||0)+1,N=fase>1?'noche':'dia',n=this.n,[tm,tl,tb]=await Promise.all(['m','l',...(this.pz.b?['b']:[])].map(k=>imagen(U(`${n}-${k}-${N}.webp`))));if(tk!==this.tk)return this;tl.channel=1;const{m,w,f,t,a,b}=this.pz,k=[1,.95,1.04,1][fase],ti=new T.Color(['#fff','#fff0dc','#fff0e4','#fff'][fase]);
  // piso y paredes: textura con relieve; el yeso lleva un grano fino
  const T3=(n,m,srgb=1)=>imagen(U(n+'.webp'),1).then(t=>{t.repeat.set(1/m,1/m);if(!srgb&&t.colorSpace!==T.NoColorSpace){t.colorSpace=T.NoColorSpace;t.needsUpdate=true}return t}),[pm,pn,yn]=await Promise.all([T3('t-piso',1.6),T3('t-piso-n',1.6,0),T3('t-yeso-n',.55,0)]),wm=pat===2?await T3('t-lad',1.7):pat===3?await T3('t-mad',1.3):pat===1?null:patron(pat),wn=pat===2?await T3('t-lad-n',1.7,0):pat===3?await T3('t-mad-n',1.3,0):yn,calG=await calle(fase);if(tk!==this.tk)return this;
  const S=(o,map,c,nm,ns,t)=>{o.material.dispose?.();o.material=pared3({map,color:c,lightMap:tl,lightMapIntensity:2*Math.PI*k,normalMap:nm,normalScale:new T.Vector2(ns,ns)},t);o.material.color.multiply(ti);o.receiveShadow=true},H=t=>{const q=pared3({map:t,color:new T.Color(1,1,1).multiplyScalar(2*k).multiply(ti)},'h');return q};
  S(w,wm,new T.Color(col),wn,pat===2||pat===3?1:.5,'w');S(f,pm,new T.Color('#fff'),pn,.8,'f');S(t,null,new T.Color('#fbfaf6'),yn,.4,'w');suelta(m.material.map,tm);m.material=H(tm);m.receiveShadow=true;
  if(b){suelta(b.material.map,tb);b.material=H(tb);for(const id in this.mv){const q=this.mv[id].userData.malla;q.material=b.material;q.castShadow=q.receiveShadow=true}}
  if(a)a.visible=false;if(calG.parent!==this.g)this.g.add(calG);
  this.fase=fase;return this}
 // reflejos y luz ambiente de las piezas: se toman del propio lugar
 ambiente(p=[0,1.2,1.6]){const e=new T.Scene,o=this.g.parent;const vis=[];for(const k in this.cosas){const c=this.cosas[k];vis.push([c,c.visible]);c.visible=false}luzDe(this.fase);e.add(this.g,SOL,SOL.target,KEY,KEY.target);const P=new T.PMREMGenerator(R),rt=P.fromScene(e,.02,.05,140,{position:new V3(...p)});for(const[c,v]of vis)c.visible=v;this.env?.dispose();this.env=rt;P.dispose();ES.add(SOL,SOL.target,KEY,KEY.target);if(o)o.add(this.g);return rt.texture}
 async pon(k,n,p,rot=0,s=1,o={}){// coloca un modelo; p=[x,y,z] metros
  const id=o.id||k,b=await modelo((o.dir||'')+n),g=new T.Group(),q=b.clone();g.add(q);const viejo=this.cosas[id];q.scale.setScalar(s);q.rotation.y=gr(rot);q.updateMatrixWorld(true);const x=new T.Box3().setFromObject(q);if(o.piso!==0){q.position.y=-x.min.y;x.translate(new V3(0,-x.min.y,0))}g.position.set(...p);if(o.sb!==0){const c=x.getCenter(new V3),z=x.getSize(new V3),m=sombra(z.x*1.45,z.z*1.5,o.sb||.5);m.position.set(c.x,.004,c.z);g.add(m)}g.userData={k,n,caja:x};sombrea(g,k!=='rug');if(viejo)this.g.remove(viejo);this.g.add(g);this.cosas[id]=g;return g}
 quita(id){const c=this.cosas[id];if(c){this.g.remove(c);delete this.cosas[id]}}
 // zona en las medidas propias de un objeto que puede estar en cualquier sitio: tr=[x,z,giro]
 zonaT(id,n,x0,x1,y0,y1,z0,z1,frentes,mira,tr){const W=(x,z)=>{const[a,b]=rota(x,z,tr[2]);return[a+tr[0],b+tr[1]]},F=frentes.map(f=>W(...f)),f=F.find(p=>!choca(p[0],p[1],RA,this))||F[0],[a,b]=W(mira[0],mira[2]),[cx,cz]=W((x0+x1)/2,(z0+z1)/2),m=this.zona(id,n,x0,x1,y0,y1,z0,z1,f,[a,mira[1],b]);m.position.set(cx,m.position.y,cz);m.rotation.y=tr[2];return m}
 zona(id,n,x0,x1,y0,y1,z0,z1,frente,mira){const m=new T.Mesh(new T.BoxGeometry(x1-x0,y1-y0,z1-z0),new T.MeshBasicMaterial({visible:false}));m.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);m.userData={id,n,frente,mira:mira||[m.position.x,m.position.y,m.position.z]};this.usa=this.usa.filter(u=>u.userData.id!==id||(this.g.remove(u),0));this.g.add(m);this.usa.push(m);return m}
 sinZona(id){this.usa=this.usa.filter(u=>u.userData.id!==id||(this.g.remove(u),0))}
}
// ===== LA CASA =====
const rota=(x,z,a)=>{const c=Math.cos(a),s=Math.sin(a);return[x*c+z*s,-x*s+z*c]},MV=['bed','arm','tro','caj','mes'];
const DZ=.732,MS=[.95,1,1,.86,.86],TOP=[4.4,4.15,4.6,4.55,4.55],MH=[2.63,2.6,2.875,2.825,2.825],DH=[.55,.6,.7,.7];
const ZC=[{bed:[1.06,.92],arm:[-2.1,3.1,90],tro:[1.94,2.7]},{bed:[1.16,.94],arm:[-2.7,3.7,90],tro:[2.54,2.3]},{bed:[1.28,.94],arm:[3.3,2.6,-90],tro:[3.14,3.9]},{bed:[1.4,.94],arm:[4.2,2.8,-90],tro:[4.04,4.3]},{bed:[1.6,.94],arm:[4.8,2.9,-90],tro:[4.64,4.5]}];
let E=null,CASA=null,quien=0;
const WCOL=['#ffe3b8','#cfeee4','#cfe2ff','#eab09b','#e6dcc8'];
// una sola carga por lugar aunque lo pidan varias veces seguidas (con internet lento pasaba y la luz quedaba mal puesta)
const lug=n=>pide('lugar'+n,async()=>{const L=new Lugar(n);await L.casco();return L});
async function casa(e){// e: T,V,home,fase,pared,pat,led,plq,tro,cajas
 const yo=++quien,n='c'+e.home;let L=CASA,nuevo=!L||L.n!==n;if(nuevo){L=await lug(n)}if(yo!==quien)return;
 const k=JSON.stringify([e.fase,e.pared,e.pat]);if(nuevo||L.kl!==k){await L.luz(e.fase,e.pared||WCOL[e.home],e.pat);if(yo!==quien)return;L.kl=k;L.nv=1}
 L.T=e.T;const D=L.d,X=D.W/2,t=e.T,dh=DH[t.desk],mon4=t.mon>2&&dh<.7||t.mon===4,mx=mon4&&t.mon!==4?0:t.mon===4?-.12:t.case?.12:.02,suelo=mon4,cx=t.case?(suelo?-dh-.32:-dh+.21):-dh+.16,v=q=>q+t[q]+(e.V[q]?'b':'');
 const Q=[['desk','desk'+t.desk,[0,0,.34]],['chair','chair'+t.chair,[.18,0,.98],t.chair?200:196],['mon','mon'+t.mon,[mx,DZ,.24],0,MS[t.mon]],['case','case'+t.case,[cx,suelo?0:DZ,suelo?.42:.30],t.case?(suelo?20:12):8],['kb',v('kb'),[mx-.03,DZ,.52]],['mouse',v('mouse'),[mx+.3,DZ,.53],-6,1],['mic',v('mic'),[t.mon===4?mx-.5:dh-.13,DZ,.44],-14],['head',v('head'),[dh-.16,DZ,t.mon===4?.56:.2],-20,.85],['cam',v('cam'),[mx,DZ+TOP[t.mon]*MS[t.mon]/10-.012,.25],0,.8,{sb:0,piso:0}]];
 if(t.light)Q.push(['light','light'+t.light,[suelo?-dh-.92:-dh-.5,0,.4],42,1]);if(t.deck)Q.push(['deck','deck'+t.deck,[mx-.36,DZ,.54],8,.8]);if(t.rug)Q.push(['rug','rug'+t.rug,[0,.004,1.55],0,1.7,{sb:0}]);if(t.plant)Q.push(['plant','plant'+t.plant,[-X+.42,0,.42],0,1.35]);if(t.pet)Q.push(['pet','pet'+t.pet,[-dh-.62,.0,1.05],24,t.pet>1?1.05:1]);
 if(t.neon)Q.push(['neon','neon'+t.neon,[-Math.min(X-.75,1.15),1.42,.03],0,.95,{sb:0}]);if(t.wall)Q.push(['wall','wall'+t.wall,[t.wall>2?.12:.12,1.36,.03],0,t.wall>2?.95:.92,{sb:0}]);
 const pon=[],ids=new Set;for(const[id,m,p,r,s,o]of Q){ids.add(id);const h=JSON.stringify([m,r,s]);if(!nuevo&&L.cosas[id]?.userData.h===h)continue;pon.push([id,m,p,r,s,o,h])}

 // dónde va cada cosa si no la has movido: p piso, m sobre el escritorio, d en el piso pero junto al escritorio, c pegada al monitor, w pared
 const F=L.def,caen=[];for(const[id,,p]of Q)F[id]=id==='desk'||id==='rug'||id==='plant'||id==='pet'?{t:'p',x:p[0],z:p[2],a:0}:id==='neon'||id==='wall'?{t:'w',l:0,u:p[0],y:p[1]}:id==='cam'?{t:'c',y:p[1]}:{t:id==='chair'||id==='light'||id==='case'&&suelo?'d':'m',x:p[0],z:p[2]-.34,a:0};
 await Promise.all(pon.map(q=>modelo(q[1])));if(yo!==quien)return;
 for(const id in L.cosas)if(!ids.has(id)&&id!=='plq'&&!id.startsWith('_'))L.quita(id);
 for(const[id,m,p,r,s,o,h]of pon){const antes=!nuevo&&CASA===L&&listo,g=await L.pon(id,m,p,r||0,s||1,o||{});g.userData.h=h;if(antes)caen.push(g)}
 if(yo!==quien)return;
 // ventiladores
 if(L.cosas.case&&!L.cosas.case.userData.f&&t.case){const J=await datos('case'+t.case);L.cosas.case.userData.f=[];const tb=await imagen(`img/blade${t.case-1}.webp`);for(const[x,y,z,r]of J.f){const m=new T.Mesh(new T.PlaneGeometry(r*2,r*2),new T.MeshBasicMaterial({map:tb,transparent:true,depthWrite:false,side:T.DoubleSide}));m.position.set(x,z,-y);L.cosas.case.children[0].add(m);L.cosas.case.userData.f.push(m)}}
 // pantallas
 MON.p=MON.p2=null;L.cosas.mon.traverse(o=>{if(o.isMesh&&(o.name==='p'||o.name==='p2')){o.material=new T.MeshBasicMaterial({map:PAN[o.name],color:PAN[o.name]?'#fff':'#101a38',toneMapped:false});MON[o.name]=o}});
 for(const id of Object.keys(L.cosas))if(id.startsWith('_'))L.quita(id);
 if(e.led){const g=new T.Group,m=brillo(2.6,1.5,e.led,[.4,.45,.55,.75][e.fase]),tira=new T.Mesh(new T.BoxGeometry(dh*2-.1,.012,.012),new T.MeshBasicMaterial({color:e.led}));m.position.y=.95;tira.position.set(0,.69,-.3);g.add(m,tira);g.userData={led:1,luz:m};L.g.add(g);L.cosas._led=g;if(t.led>1){const h=new T.Group,q=brillo(D.W*1.1,1.4,e.led,[.35,.4,.5,.7][e.fase]),u=new T.Mesh(new T.BoxGeometry(D.W-.1,.02,.02),tira.material);q.position.set(0,D.H,.014);u.position.set(0,D.H-.03,.05);h.add(q,u);L.g.add(h);L.cosas._led2=h}}
 if(t.neon&&!L.cosas.neon.userData.br){const m=brillo(1.5,1.2,t.neon>1?'#ff4d9a':'#ffd23a',.5);m.position.set(0,.18,-.01);L.cosas.neon.add(m);L.cosas.neon.userData.br=1}
 if(t.light&&!L.cosas.light.userData.br){const n=t.light-1,m=brillo([1.6,1.9,2.4][n],[1.6,1.9,2.4][n],'#ffe9c8',[.24,.27,.31][n]);m.position.set(0,[1.46,1.52,1.54][n],-.055);L.cosas.light.children[0].add(m);L.cosas.light.traverse(o=>{if(o.isMesh&&o.material.emissiveMap){o.material.emissiveIntensity=2.6;o.material.toneMapped=false}});L.cosas.light.userData.br=1}
 premios(L,e);cajas(L,e);brilla(L);
 L.zona('puerta','Salir',D.p-.5,D.p+.5,0,2.1,D.D-.12,D.D+.05,[D.p,D.D-.75],[D.p,1.35,D.D]);
 L.pos=e.pos||{};L.nc=e.cajas.length;acomoda(L);zonas3(L);for(const g of caen)cae(L,g);
 if(e.cajas.length)L.zona('cajas','Abrir tus cajas',D.p+.6,D.p+1.25,0,.35+.3*Math.min(3,e.cajas.length),D.D-1.05,D.D-.45,[D.p+.9,D.D-1.55],[D.p+.9,.4,D.D-.7]);else L.sinZona('cajas');
 if(L.nv||nuevo){L.nv=0;L.envT=L.ambiente([0,1.3,Math.min(2,D.D/2)])}
 if(CASA&&CASA!==L)ES.remove(CASA.g);const otra=CASA!==L;CASA=L;E=e;if(ACT!==L)entrar(L);else ES.environment=L.envT;if(otra)nace()}
// ---- luces conectadas a la PC (teclado, aro, neón, tiras, torre): LT encendidas o no, LZ brillo de ahora
let LZ=0,LT=0;const APA=new T.Color('#4a4d58'),SINPC=['pet','plant','plq','chair','rug'];
function brilla(L=CASA){if(!L)return;for(const id in L.cosas){if(SINPC.includes(id))continue;const led=id.startsWith('_led');L.cosas[id].traverse(o=>{const m=o.material;if(!m)return;const u=m.userData;if(m.emissiveMap){u.e0??=m.emissiveIntensity;m.emissiveIntensity=u.e0*LZ}else if(m.blending===T.AdditiveBlending){u.o0??=m.opacity;m.opacity=u.o0*LZ}else if(led){u.c0??=m.color.clone();m.color.lerpColors(APA,u.c0,LZ)}})}}
function luces(v,ya){LT=v?1:0;if(ya||CALMA){LZ=LT;brilla()}}
// ---- lo que ve la webcam de verdad: el cuarto desde la cámara, hacia donde apunta el monitor
let C2;function foto(x,w,h){const c=CASA?.cosas.cam;if(!c||ACT!==CASA||!listo)return false;const k=Math.min(1,cv.width/w,cv.height/h),pw=Math.floor(w*k),ph=Math.floor(h*k),pr=R.getPixelRatio(),a=c.rotation.y,s=CASA.cosas.chair,m=[c.visible,s?.visible,MARCO?.visible];C2=C2||new T.PerspectiveCamera(50,16/9,.05,140);C2.aspect=w/h;C2.updateProjectionMatrix();C2.position.set(c.position.x+Math.sin(a)*.08,c.position.y+.05,c.position.z+Math.cos(a)*.08);C2.lookAt(C2.position.x+Math.sin(a),C2.position.y-.06,C2.position.z+Math.cos(a));
 c.visible=false;if(s)s.visible=false;if(MARCO)MARCO.visible=false;R.setViewport(0,0,pw/pr,ph/pr);R.setScissor(0,0,pw/pr,ph/pr);R.setScissorTest(true);R.render(ES,C2);x.drawImage(cv,0,cv.height-ph,pw,ph,0,0,w,h);R.setScissorTest(false);R.setViewport(0,0,W,H);c.visible=m[0];if(s)s.visible=m[1];if(MARCO)MARCO.visible=m[2];R.render(ES,CAM);return true}
function cae(L,g){const y=g.position.y,t0=reloj;g.position.y=y+.5;L.anim.push(t=>{const u=cl((t-t0)/.55,0,1);g.position.y=y+.5*(1-u)**2*Math.abs(Math.cos(u*4.2));if(u>=1)g.position.y=y;return u<1})}
// trofeos en la repisa y placas en la pared
let ORO;function premios(L,e){const g=new T.Group,[x,z]=ZC[e.home].tro;L.mv.tro.userData.pr&&L.mv.tro.userData.dentro.remove(L.mv.tro.userData.pr);L.mv.tro.userData.pr=g;L.mv.tro.userData.dentro.add(g);ORO=ORO||new T.MeshStandardMaterial({color:'#e8b647',metalness:1,roughness:.22});const P=[[0,0],[.045,0],[.045,.02],[.014,.03],[.012,.06],[.035,.075],[.05,.115],[.052,.16],[.046,.16],[.04,.115],[0,.085]].map(q=>new T.Vector2(...q)),geo=new T.LatheGeometry(P,20);for(let i=0;i<Math.min(12,e.tro);i++){const m=new T.Mesh(geo,ORO);m.position.set(x-.03,.45+Math.floor(i/6)*.77,z-.38+(i%6)*.15);g.add(m)}
 L.quita('plq');if(!e.plq)return;const h=new T.Group;for(let i=0;i<e.plq;i++){const c=['#c98a5a','#cfd6df','#e8b647','#8fe6f5'][i],m=new T.Mesh(new T.BoxGeometry(.2,.26,.02),new T.MeshStandardMaterial({color:'#14161c',roughness:.4})),p=new T.Mesh(new T.CircleGeometry(.062,3),new T.MeshStandardMaterial({color:c,metalness:1,roughness:.25}));m.position.set((i-(e.plq-1)/2)*.25,.13,-.01);p.position.set(0,0,.012);m.add(p);h.add(m)}h.userData={k:'plq',caja:new T.Box3().setFromObject(h)};L.g.add(h);L.cosas.plq=h;L.def.plq={t:'w',l:0,u:.62+(e.plq-1)*.125,y:1.85}}
let CAR;function cajas(L,e){if(!e.cajas.length)return;CAR=CAR||[lienzo(256,256,(x,w,h)=>{x.fillStyle='#b98d5f';x.fillRect(0,0,w,h);const r=rnd(5);for(let i=0;i<700;i++){x.fillStyle=r()<.5?'#0000000c':'#ffffff10';x.fillRect(0,r()*h,w,1)}x.fillStyle='#e2cda4';x.fillRect(108,0,40,h);x.strokeStyle='#6d4a2a';x.lineWidth=5;x.strokeRect(24,150,60,72);x.fillStyle='#6d4a2a';x.font='700 40px sans-serif';x.fillText('↑',42,200)})].map(c=>tex(c));const g=new T.Group,D=L.d;e.cajas.slice(0,5).forEach((q,i)=>{const s=[.42,.36,.3,.34,.28][i],m=new T.Mesh(new T.BoxGeometry(s*1.15,s,s),new T.MeshStandardMaterial({map:CAR[0],roughness:.9})),y=[0,.42,.78,0,.34][i],x=D.p+[.9,.92,.88,1.36,1.36][i];m.position.set(x,y+s/2,D.D-.72);m.rotation.y=[.1,-.25,.3,-.1,.2][i];g.add(m)});const sm=sombra(.8,.75);sm.position.set(D.p+.9,.004,D.D-.72);g.add(sm);L.g.add(g);L.cosas._cajas=g;sombrea(g)}
// ===== ACOMODAR =====
const MESA=['mon','kb','mouse','mic','head','deck','case'],PARED=['neon','wall','plq'],GRANDE=['desk',...MV],ENPISO=['desk','chair','rug','plant','pet','case','light',...MV],PI2=Math.PI/2;
const sitio=(L,id)=>L.pos[id]&&(L.pos[id].t!=='m'||MESA.includes(id))?L.pos[id]:L.def[id];
// rectángulo que ocupa en el piso (o sobre la mesa) con un giro
const huella=(L,id,x,z,a)=>{const b=L.cosa(id).userData.caja;let r=[9e9,-9e9,9e9,-9e9];for(const u of[b.min.x,b.max.x])for(const v of[b.min.z,b.max.z]){const[p,q]=rota(u,v,a);r=[Math.min(r[0],x+p),Math.max(r[1],x+p),Math.min(r[2],z+q),Math.max(r[3],z+q)]}return r};
const mete=(q,r,[a,b,c,d])=>{q.x+=r[1]-r[0]>b-a?(a+b-r[0]-r[1])/2:Math.max(0,a-r[0])-Math.max(0,r[1]-b);q.z+=r[3]-r[2]>d-c?(c+d-r[2]-r[3])/2:Math.max(0,c-r[2])-Math.max(0,r[3]-d);return q};
function encaja(L,id,q){q={...q};const D=L.d,X=D.W/2;if(q.t==='p')return mete(q,huella(L,id,q.x,q.z,q.a),[-X,X,0,D.D]);if(q.t==='m'){const h=DH[E3(L).desk];return mete(q,huella(L,id,q.x,q.z,q.a),[-h,h,-.34,.34])}
 if(q.t==='w'){const b=L.cosa(id).userData.caja,h=Math.max(-b.min.x,b.max.x),[a,c]=q.l%3?[0,D.D]:[-X,X];q.u=cl(q.u,a+h,c-h);q.y=cl(q.y,.12,D.H-b.max.y-.04)}return q}
const E3=L=>L.T;
function pone(L,id,q){const g=L.cosa(id);if(!g)return;const D=L.d,X=D.W/2,k=L.lg.desk;L.lg[id]=q;let x=q.x,z=q.z,y=id==='rug'?.004:0,a=q.a||0;
 if(q.t==='m'||q.t==='d'){[x,z]=rota(q.x,q.z,k.a);x+=k.x;z+=k.z;a+=k.a;if(q.t==='m')y=DZ;/* el aro nunca atraviesa la pared aunque el escritorio esté en una esquina */if(id==='light'){const c={x,z};mete(c,huella(L,id,x,z,a),[-X,X,0,D.D]);x=c.x;z=c.z}}
 else if(q.t==='c'){const m=L.cosas.mon;x=m.position.x+Math.sin(m.rotation.y)*.01;z=m.position.z+Math.cos(m.rotation.y)*.01;y=q.y;a=m.rotation.y}
 else if(q.t==='w'){[x,z,a]=[[q.u,.03,0],[-X+.03,q.u,PI2],[X-.03,q.u,-PI2],[q.u,D.D-.03,Math.PI]][q.l];y=q.y}
 g.position.set(x,y,z);g.rotation.y=a}
const orden=L=>['desk',...Object.keys(L.cosas).filter(k=>k!=='desk'&&k!=='cam'&&k[0]!=='_'),...MV,'cam'];
function acomoda(L){for(const id of orden(L)){if(!L.cosa(id))continue;const q=sitio(L,id);pone(L,id,q===L.def[id]?q:encaja(L,id,q))}pegados(L);sucio=3}
// la luz de la tira acompaña al escritorio y solo pinta la pared si está cerca
function pegados(L){const g=L.cosas._led,k=L.lg.desk;if(g){g.position.set(k.x,0,k.z);g.rotation.y=k.a;const D=L.d,n=Math.round(k.a/PI2)&3,d=[k.z,k.x+D.W/2,D.D-k.z,D.W/2-k.x][n],m=g.userData.luz;m.visible=d<.75;m.position.z=.014-d}}
const mundoR=(L,id)=>{const g=L.cosa(id);return huella(L,id,g.position.x,g.position.z,g.rotation.y)},enPiso=(L,id)=>!!L.cosa(id)&&ENPISO.includes(id)&&L.lg[id].t!=='m',toca2=(a,b)=>Math.max(0,Math.min(a[1],b[1])-Math.max(a[0],b[0]))*Math.max(0,Math.min(a[3],b[3])-Math.max(a[2],b[2])),area=a=>(a[1]-a[0])*(a[3]-a[2]);
// por dónde no se puede caminar y dónde se usa cada cosa
function zonas3(L,sin){const D=L.d;L.dyn=ENPISO.filter(i=>i!==sin&&i!=='rug'&&i!=='chair'&&enPiso(L,i)).map(i=>{const r=mundoR(L,i),k=i==='plant'||i==='pet'?.12:i==='light'?.2:0,x=(r[1]-r[0])*k,z=(r[3]-r[2])*k;return[r[0]+x,r[1]-x,r[2]+z,r[3]-z]});if(L.nc)L.dyn.push([D.p+.6,D.p+1.2,D.D-1,D.D-.45]);
 const tr=i=>{const g=L.cosa(i);return[g.position.x,g.position.z,g.rotation.y]},b=i=>L.cosa(i).userData.caja,h=DH[E3(L).desk],k=tr('desk'),m=L.cosas.mon.position;
 const u=L.zonaT('pc','Usar la PC',-h,h,.6,1.35,-.34,.41,[[.02,1.11],[-.5,1.0],[.5,1.0]],[0,1,0],k);u.userData.mira=[m.x,1,m.z];
 {const c=b('bed');L.zonaT('cama','Dormir',c.min.x,c.max.x,0,.75,c.min.z,c.max.z,[[c.min.x-.42,.47],[c.max.x+.42,.47],[0,c.max.z+.4]],[-.02,.5,.12],tr('bed'))}
 {const c=b('arm');L.zonaT('armario','Abrir el armario',c.min.x,c.max.x,0,2.05,c.min.z,c.max.z,[[.9,0],[.7,.3],[.7,-.3]],[0,1.3,0],tr('arm'))}
 {const c=b('tro');L.zonaT('logros','Ver tus logros',c.min.x-.1,c.max.x,0,1.7,c.min.z,c.max.z,[[-.85,0],[-.6,.3],[-.6,-.3]],[0,1,0],tr('tro'))}
 if(L.cosas.pet){const c=b('pet');L.zonaT('gato','Acariciar a Píxel',c.min.x-.05,c.max.x+.05,0,c.max.y+.05,c.min.z-.05,c.max.z+.05,[[0,.8],[.8,0],[-.8,0],[0,-.8]],[0,.25,0],tr('pet'))}else L.sinZona('gato')}
// ¿cabe ahí? devuelve por qué no
function pega(L,id){const D=L.d,q=L.lg[id],lim=(a,b)=>[a,b].includes('chair')?([a,b].includes('desk')?.75:.3):.05;
 if(q.t==='w'){const R=i=>{const b=L.cosa(i).userData.caja,g=L.lg[i];return[g.u+b.min.x,g.u+b.max.x,g.y,g.y+b.max.y]},r=R(id);if(q.l===1&&toca2(r,[.3,2.1,.6,2.2])>.004)return'La ventana estorba';if(q.l===3&&toca2(r,[D.p-.55,D.p+.55,0,2.2])>.004)return'La puerta estorba';for(const i of PARED)if(i!==id&&L.cosas[i]&&L.lg[i].l===q.l){const o=R(i);if(toca2(r,o)>.1*Math.min(area(r),area(o)))return'Ya hay algo ahí'}return''}
 if(q.t==='m'){const r=mundoR(L,id);for(const i of MESA)if(i!==id&&L.cosas[i]&&L.lg[i].t==='m'){const o=mundoR(L,i);if(toca2(r,o)>.35*Math.min(area(r),area(o)))return'Ya hay algo ahí'}return''}
 if(id==='rug')return'';const r=mundoR(L,id);if(toca2(r,[D.p-.5,D.p+.5,D.D-.75,D.D])>.01)return'Tapa la puerta';
 for(const i of ENPISO)if(i!==id&&i!=='rug'&&enPiso(L,i)&&!(L.lg[i].t==='d'&&id==='desk')){const o=mundoR(L,i);if(toca2(r,o)>lim(id,i)*Math.min(area(r),area(o)))return'Ya hay algo ahí'}
 // delante del escritorio tiene que haber sitio para sentarse
 {const k=L.lg.desk,E=[];for(const[u,v]of[[-.3,.45],[.3,.95]]){const[a,b]=rota(u,v,k.a);E.push([k.x+a,k.z+b])}const f=[Math.min(E[0][0],E[1][0]),Math.max(E[0][0],E[1][0]),Math.min(E[0][1],E[1][1]),Math.max(E[0][1],E[1][1])];if(f[0]<-D.W/2-.01||f[1]>D.W/2+.01||f[2]<-.01||f[3]>D.D+.01)return'No queda sitio para sentarte';for(const i of ENPISO)if(i!=='rug'&&i!=='chair'&&i!=='desk'&&i!=='pet'&&enPiso(L,i)&&toca2(f,mundoR(L,i))>.05)return'No queda sitio para sentarte'}
 return''}
const ED={on:0,ve:null,id:null,no:''};let MARCO=null;
// lo que señala un rayo, comparando con la caja de cada objeto
const rayo=new T.Ray,INV=new T.Matrix4;
function apuntado(x=0,y=0){RY.setFromCamera(PV.set(x,y),CAM);let b=9e9,r=null;const v=new V3;for(const id of orden(ACT)){const g=ACT.cosa(id);if(!g||id==='cam')continue;g.updateMatrixWorld();rayo.copy(RY.ray).applyMatrix4(INV.copy(g.matrixWorld).invert());if(rayo.intersectBox(g.userData.caja,v)){const d=v.distanceTo(rayo.origin)+(GRANDE.includes(id)||id==='rug'?.12:0);if(d<b){b=d;r=id}}}LEJ=b;return r}
// lo que se puede mover y tienes en la mira, a no más de 2.8 m, mientras caminas
let LEJ=0,APU=null;function apunta(){let r=null;if(!ED.on&&!ruta&&!cine&&!fijo&&!MEN){r=apuntado();if(LEJ>2.8)r=null}if(r!==APU){APU=r;cb.apunta?.(r)}}
// lleva lo que tienes en la mano a donde miras
function lleva3(){const L=ACT,id=ED.id,D=L.d,X=D.W/2,o=CAM.position,d=new V3(0,0,-1).applyQuaternion(CAM.quaternion),a=L.lg[id].a||0,k=L.lg.desk;let q;
 if(PARED.includes(id)){const C=[[d.z<0?-o.z/d.z:9e9,0],[d.x<0?(-X-o.x)/d.x:9e9,1],[d.x>0?(X-o.x)/d.x:9e9,2],[d.z>0?(D.D-o.z)/d.z:9e9,3]].sort((a,b)=>a[0]-b[0])[0],t=C[0],b=L.cosas[id].userData.caja;q={t:'w',l:C[1],u:C[1]%3?o.z+d.z*t:o.x+d.x*t,y:o.y+d.y*t-(b.min.y+b.max.y)/2}}
 else{const en=y=>{const t=d.y<-.03?Math.min(7,(y-o.y)/d.y):7;return[o.x+d.x*t,o.z+d.z*t]},c=L.cosa(id).userData.caja.getCenter(new V3);let m=MESA.includes(id);if(m){const p=en(DZ),[x,z]=rota(p[0]-k.x,p[1]-k.z,-k.a),h=DH[E3(L).desk];if(id==='case'&&(Math.abs(x)>h+.06||Math.abs(z)>.42))m=false;else{const[e,f]=rota(c.x,c.z,a);q={t:'m',x:x-e,z:z-f,a}}}if(!m){const p=en(0),[e,f]=rota(c.x,c.z,a);q={t:'p',x:p[0]-e,z:p[1]-f,a}}}
 pone(L,id,encaja(L,id,q));if(id==='desk'||id==='mon')for(const i of orden(L))if(i!==id&&L.cosa(i)&&'mdc'.includes(L.lg[i].t))pone(L,i,L.lg[i]);if(id==='desk')pegados(L);return pega(L,id)}
function marco(id,c){if(!MARCO){const b=new T.BoxGeometry(1,1,1);MARCO=new T.Group;MARCO.add(new T.LineSegments(new T.EdgesGeometry(b),new T.LineBasicMaterial({transparent:true,opacity:.95,toneMapped:false})),new T.Mesh(b,new T.MeshBasicMaterial({transparent:true,opacity:.2,depthWrite:false,toneMapped:false})));MARCO.renderOrder=5;ES.add(MARCO)}MARCO.visible=!!id;if(!id)return;const g=ACT.cosa(id),b=g.userData.caja,p=b.getCenter(new V3),z=b.getSize(new V3),[x,y]=rota(p.x,p.z,g.rotation.y);MARCO.position.set(g.position.x+x,g.position.y+p.y,g.position.z+y);MARCO.rotation.y=g.rotation.y;MARCO.scale.set(z.x+.02,Math.max(.02,z.y)+.02,z.z+.02);for(const m of MARCO.children)m.material.color.set(c)}
function edita(){if(!ED.on){if(MARCO?.visible)MARCO.visible=false;return}const a=ED.ve+ED.no+ED.id;if(ED.id){ED.no=lleva3();marco(ED.id,ED.no?'#ff4040':'#38e070')}else{ED.ve=ruta||cine?null:apuntado();ED.no='';marco(ED.ve,'#ffffff')}if(a!==ED.ve+ED.no+ED.id)cb.edita?.()}
const editor={get on(){return!!ED.on},get ve(){return ED.ve},get id(){return ED.id},get no(){return ED.no},pared:id=>PARED.includes(id),
 abre(){ED.on=1;ED.id=ED.ve=null;ruta=null},cierra(){if(ED.id)this.deja();ED.on=0;ED.ve=null},toca:(x,y)=>apuntado(x/W*2-1,1-y/H*2),
 toma(id){if(!ACT?.cosa(id)||id==='cam')return false;ED.id=id;{const q=ACT.lg[id];if(q.t==='d')ACT.lg[id]={...q,a:(q.a||0)+ACT.lg.desk.a}}ED.no='';zonas3(ACT,id);cb.edita?.();return true},
 gira(){const id=ED.id;if(!id||PARED.includes(id))return;const q=ACT.lg[id];if(q.t==='d')return;q.a=((q.a||0)+(GRANDE.includes(id)?PI2:Math.PI/6))%(2*Math.PI);ACT.lg[id]=q},
 // suelta: si cabe devuelve dónde quedó
 pon(){const id=ED.id;if(!id||ED.no)return null;const q={...ACT.lg[id]};for(const k of['x','z','u','y','a'])if(k in q)q[k]=Math.round(q[k]*1e3)/1e3;ED.id=null;ACT.pos={...ACT.pos,[id]:q};acomoda(ACT);zonas3(ACT);if(choca(YO.x,YO.z))[YO.x,YO.z]=hueco(YO.x,YO.z);return{id,q}},
 deja(){const id=ED.id;if(!id)return;ED.id=null;acomoda(ACT);zonas3(ACT);if(choca(YO.x,YO.z))[YO.x,YO.z]=hueco(YO.x,YO.z)}};
// ===== MOVERSE =====
const YO={x:0,z:2.4,yaw:0,pit:-.08,vx:0,vz:0,paso:0},JOY={x:0,y:0};let ruta=null,cine=null,fijo=null,reloj=0,cerca=null,fov=60,corr=0;
let MEN=0;const nace=()=>{const D=ACT.d;[YO.x,YO.z]=hueco(-.55,Math.min(D.D-1,2.7));{const k=ACT.lg.desk;YO.yaw=Math.atan2(-(k.x-YO.x),-(k.z-YO.z))+.1}YO.pit=-.24;ruta=null;fijo=null;cine=null};
function entrar(L){if(ACT)ES.remove(ACT.g);ACT=L;ES.add(L.g);ES.environment=L.envT;ES.environmentIntensity=1;luzDe(L.fase)}
// el punto libre más cercano
function hueco(x,z){for(let r=0;r<3;r+=.12)for(let i=0;i<(r?16:1);i++){const a=x+Math.cos(i*Math.PI/8)*r,b=z+Math.sin(i*Math.PI/8)*r;if(!choca(a,b))return[a,b]}return[x,z]}
const RA=.24,choca=(x,z,r=RA,ACT=window.MUNDO.act)=>{const D=ACT.d;if(x<-D.W/2+r||x>D.W/2-r||z<r||z>D.D-r)return true;for(const l of[ACT.cho,ACT.dyn])for(const[a,b,c,d]of l)if(x>a-r&&x<b+r&&z>c-r&&z<d+r)return true;return false};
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
 if(!ACT||ruta||fijo||cine||ED.on)return null;for(const[a,b]of[[0,0],[0,-.07],[0,.07],[-.035,0],[.035,0]]){const h=zonas(a,b);if(h&&h.distance<9)return h.object}return null}
// rectángulo (en puntos de pantalla) que ocupa la imagen del monitor cuando te sientas con la pose q
function caja(q){const o=MON.p;if(!o||!CASA?.cosas.mon||!E)return null;const P=pose(q),c=CAM.clone();c.position.copy(P.p);c.quaternion.copy(mirada(P.p,P.m));c.setViewOffset(W,H,P.ox,P.oy,W,H);c.updateMatrixWorld(true);o.updateWorldMatrix(true,false);const A=o.geometry.attributes.position,V=[];for(let i=0;i<A.count;i++){const v=new V3().fromBufferAttribute(A,i).applyMatrix4(o.matrixWorld).project(c);V.push([(v.x+1)/2*W,(1-v.y)/2*H])}const X=V.map(v=>v[0]),l=Math.min(...X),r=Math.max(...X),m=(l+r)/2;// en los curvos manda la altura del centro
 let ds=Math.min(...X.map(x=>Math.abs(x-m)))+2;const Y=V.filter(v=>Math.abs(v[0]-m)<=ds).map(v=>v[1]);return{x:l,y:Math.min(...Y),w:r-l,h:Math.max(...Y)-Math.min(...Y)}}
function toca(x,y){if(!ACT||fijo||cine)return null;const h=zonas(x/W*2-1,1-y/H*2);return h?h.object.userData.id:null}
// cámara de cine: sentarse frente al monitor
function pose(q){const M=MS[E.T.mon],g=CASA.cosas.mon,c=g.position,y=DZ+MH[E.T.mon]*M/10,an=[.348,.51,.586,.782,.782][E.T.mon]*M,al=[.268,.29,.331,.327,.327][E.T.mon]*M,o=[.1,.02,.02,.02,.02][E.T.mon],nx=Math.sin(g.rotation.y),nz=Math.cos(g.rotation.y),asp=W/H,t=Math.tan(gr(fov/2));
 // q.w: parte del ancho de la pantalla que ocupa el monitor; q.x: dónde queda su centro (0..1)
 const d=Math.max(an/2/(t*asp*q.w),al/2/(t*(q.h||.9)));return{p:new V3(c.x+nx*(o+d),y,c.z+nz*(o+d)),m:new V3(c.x+nx*o,y,c.z+nz*o),ox:(.5-q.x)*W,oy:(.5-(q.y??.5))*H}}
function sentar(q,ms=.9){return new Promise(r=>{if(!CASA?.cosas.mon||!E){r();return}ruta=null;const P=pose(q);cine={t:0,ms:CALMA?.01:ms,a:{p:CAM.position.clone(),q:CAM.quaternion.clone(),ox:OX,oy:OY},P,r,fin:'fijo',q};if(CASA.cosas.chair)CASA.cosas.chair.visible=false;sucio=2})}
function parar(ms=.6){return new Promise(r=>{if(!fijo&&!cine){r();return}fijo=null;{const k=CASA.lg.desk,[x,z]=rota(0,1.06,k.a);[YO.x,YO.z]=hueco(k.x+x,k.z+z);YO.yaw=Math.atan2(YO.x-k.x,YO.z-k.z)}YO.pit=-.3;const m=new T.Object3D;cine={t:0,ms:CALMA?.01:ms,a:{p:CAM.position.clone(),q:CAM.quaternion.clone(),ox:OX,oy:OY},P:{p:new V3(YO.x,1.6,YO.z),e:1,ox:PX,oy:0},r,fin:''};if(CASA?.cosas.chair)CASA.cosas.chair.visible=true;sucio=2})}
let OX=0,OY=0,PX=0,CALMA=0;const O3=new T.Object3D,EU=new T.Euler(0,0,0,'YXZ');
const mirada=(p,m)=>{const M=new T.Matrix4().lookAt(p,m,new V3(0,1,0));return new T.Quaternion().setFromRotationMatrix(M)};
function camara(dt){if(cine){const c=cine;c.t+=dt/c.ms;const u=cl(c.t,0,1),e=u*u*(3-2*u),qf=c.P.e?new T.Quaternion().setFromEuler(EU.set(YO.pit,YO.yaw,0)):mirada(c.P.p,c.P.m);CAM.position.lerpVectors(c.a.p,c.P.p,e);CAM.quaternion.slerpQuaternions(c.a.q,qf,e);OX=c.a.ox+(c.P.ox-c.a.ox)*e;OY=c.a.oy+(c.P.oy-c.a.oy)*e;if(u>=1){cine=null;if(c.fin==='fijo')fijo={q:c.q};c.r()}}
 else if(fijo){const P=pose(fijo.q);CAM.position.copy(P.p);CAM.quaternion.copy(mirada(P.p,P.m));OX=P.ox;OY=P.oy}
 else{const m=Math.hypot(YO.vx,YO.vz),b=CALMA?0:Math.sin(YO.paso*1.6)*.012*Math.min(1,m);CAM.position.set(YO.x,1.6+b,YO.z);{const u=MEN&&!CALMA?performance.now()/1000:0;CAM.quaternion.setFromEuler(EU.set(YO.pit+Math.sin(u*.23)*.015,YO.yaw+Math.sin(u*.3)*.07,0))}OX+=(PX-OX)*Math.min(1,dt*9);if(Math.abs(OX-PX)<.4)OX=PX;OY+=(0-OY)*Math.min(1,dt*9)}
 if(OX||OY)CAM.setViewOffset(W,H,OX,OY,W,H);else CAM.clearViewOffset()}
function paso(dt,t,ver){reloj=t;if(!listo||!ACT)return;mover(dt);const c=mirar();if(c!==cerca){cerca=c;cb.cerca?.(c?{id:c.userData.id,n:c.userData.n}:null)}
 for(const L of[ACT]){const n=L.anim.length;L.anim=L.anim.filter(f=>f(t));if(n&&!L.anim.length)sucio=2}
 if(!CALMA){const f=ACT.cosas.case?.userData.f;if(f)for(const m of f)m.rotation.z-=dt*9*LZ;const p=ACT.cosas.pet;if(p)p.children[0].scale.y=(ACT.sy=ACT.sy||p.children[0].scale.y)*(1+Math.sin(t*2)*.012);if(ACT.vend)ACT.vend.rotation.y=Math.atan2(CAM.position.x-ACT.vend.position.x,CAM.position.z-ACT.vend.position.z);const l=ACT.cosas._led;if(l&&E?.arco&&LZ){const q=new T.Color().setHSL(t*.08%1,.9,.58);for(const l of[ACT.cosas._led,ACT.cosas._led2])l?.traverse(o=>{const m=o.material;if(m)m.blending===T.AdditiveBlending?m.color.copy(q):m.color.lerpColors(APA,q,LZ)})}}
 if(LZ!==LT){LZ=LT>LZ?Math.min(1,LZ+dt*1.6):Math.max(0,LZ-dt*2.6);brilla()}
 autos(dt);camara(dt);edita();apunta();/* las sombras solo se rehacen cuando algo se movió */if((ED.id||ACT.anim.length)&&!(cuadro=(cuadro+1)%3))sucio=1;else if(ED.ul!==ED.id)sucio=2;ED.ul=ED.id;if(ver!==false){if(sucio>0){sucio--;R.shadowMap.needsUpdate=true}R.render(ES,CAM)}}
function talla(w,h,dpr){W=w;H=h;R.setPixelRatio(dpr);R.setSize(w,h,false);CAM.aspect=w/h;fov=w/h>1.9?50:56;CAM.fov=fov;CAM.updateProjectionMatrix()}
async function init(c,o){cv=c;cb=o;CALMA=o.calma?1:0;R=new T.WebGLRenderer({canvas:c,antialias:true,powerPreference:'high-performance'});R.toneMapping=T.NeutralToneMapping;R.toneMappingExposure=1;ES=new T.Scene;ES.background=new T.Color('#0d1222');R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;const luzS=(n,ra)=>{const l=new T.DirectionalLight('#fff',1),c=l.shadow.camera;l.castShadow=true;l.shadow.mapSize.set(n,n);l.shadow.radius=ra;l.shadow.bias=-.0006;l.shadow.normalBias=.012;c.left=c.bottom=-2.9;c.right=c.top=2.9;c.near=.5;c.far=11;ES.add(l,l.target);return l};SOL=luzS(2048,2.2);KEY=luzS(1024,4.5);CAM=new T.PerspectiveCamera(58,2,.04,140);MAN=await mancha();HAZ=tex(lienzo(128,128,x=>{const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'#fff');g.addColorStop(.35,'#7a7a7a');g.addColorStop(1,'#000');x.fillStyle=g;x.fillRect(0,0,128,128)}));c.addEventListener('webglcontextlost',e=>e.preventDefault());c.addEventListener('webglcontextrestored',()=>{for(const L of[CASA])if(L)L.envT=L.ambiente([0,1.3,2]);sucio=3;if(ACT){ES.environment=ACT.envT}});listo=1}
window.MUNDO={/* para las pruebas: pone el auto quieto en x y dice a qué altura le quedan las ruedas */auto(x,d=1){AUT={on:1,d,x,v:.001,t:9};const k=CALLE.co;k.rotation.y=d>0?0:Math.PI;k.position.set(x,-2.94,d>0?-10.1:-11.6);k.visible=true;CALLE.G.updateMatrixWorld(true);const b=new T.Box3().setFromObject(CALLE.p.k);return[b.min.y,b.max.y].map(v=>+v.toFixed(3))},editor,luces,foto,get luz(){return LZ},get apunta(){return APU},init,talla,paso,casa,ir,toca,caja,sentar,parar,pantalla,T,modelo,
 joy(x,y){JOY.x=x;JOY.y=y},gira(a,b){if(cine||fijo)return;ruta=null;YO.yaw-=a;YO.pit=cl(YO.pit-b,-1.1,.9)},alto(){ruta=null},cae:id=>{const g=ACT?.cosas[id];g&&cae(ACT,g)},
 corre(x){PX=x},// menú de inicio: la cámara vuelve a la entrada y se mece despacio
 menu(on){MEN=on;if(on&&ACT){nace();YO.vx=YO.vz=0}},mirar3(m,p){if(!ACT)return;ruta={p:p&&Math.hypot(YO.x-p[0],YO.z-p[1])>.4?camino(...p)||[]:[],mira:m,t:0}},
 get sentado(){return!!fijo||cine?.fin==='fijo'},get cerca(){return cerca?.userData},get yo(){return YO},get listo(){return!!ACT},get info(){return R.info.render},get act(){return ACT},proy(id){const u=busca(id);if(!u)return null;const v=new V3(...u.userData.mira).project(CAM);return[(v.x+1)/2*W,(1-v.y)/2*H,v.z]},pt(v){v.project(CAM);return[(v.x+1)/2*W,(1-v.y)/2*H,v.z]},choca:(x,z)=>choca(x,z),libera(){for(const[k,p]of cache)if(k.startsWith('mc')&&k!=='mc'+E?.home)cache.delete(k)}};
