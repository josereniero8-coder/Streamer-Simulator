// node pulgar.mjs cu.glb salida.glb u,v : cuerpo.py deja fuera la cara de adentro del pulgar (queda un hueco). Acá se cierra con una superficie redondeada.
// Necesita @gltf-transform/core, extensions, functions y meshoptimizer
import{NodeIO}from'@gltf-transform/core';import{ALL_EXTENSIONS}from'@gltf-transform/extensions';import{dequantize,meshopt}from'@gltf-transform/functions';import{MeshoptEncoder,MeshoptDecoder}from'meshoptimizer';
await MeshoptEncoder.ready;await MeshoptDecoder.ready;const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const d=await io.read(process.argv[2]),n=d.getRoot().listNodes().find(n=>n.getMesh()&&/^m\b/.test(n.getName())),m=n.getMesh().listPrimitives()[0];
const sub=(a,b)=>a.map((v,i)=>v-b[i]),mas=(a,b,k=1)=>a.map((v,i)=>v+b[i]*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),uni=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)},cru=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
/* un solo punto de la textura para todo el parche, con el color del pulgar: u,v */const uv=(process.argv[4]||'.5,.5').split(',').map(Number);await d.transform(dequantize());const M=n.getWorldMatrix(),e=Math.hypot(M[0],M[1],M[2]),aM=p=>[0,1,2].map(i=>M[i]*p[0]+M[4+i]*p[1]+M[8+i]*p[2]+M[12+i]),deM=q=>{const r=[0,1,2].map(i=>q[i]-M[12+i]);return[0,1,2].map(i=>dot([M[i*4],M[i*4+1],M[i*4+2]],r)/(e*e))};
const A=Object.fromEntries(m.listSemantics().map(s=>[s,m.getAttribute(s)])),N0=A.POSITION.getCount(),P=[...Array(N0).keys()].map(i=>aM(A.POSITION.getElement(i,[]))),I=[...m.getIndices().getArray()],K=new Map,id=P.map(p=>{const k=p.map(v=>Math.round(v*1e4)).join();if(!K.has(k))K.set(k,K.size);return K.get(k)}),E=new Map;
for(let i=0;i<I.length;i+=3)for(let j=0;j<3;j++)E.set(id[I[i+j]]+'_'+id[I[i+(j+1)%3]],[I[i+j],I[i+(j+1)%3]]);
const B=new Map;for(const[k,[a,b]]of E){const[x,y]=k.split('_');if(!E.has(y+'_'+x))B.set(x,[y,a])}
const vis=new Set,nu={P:[],N:[],U:[]},tri=[];for(const s of B.keys()){if(vis.has(s))continue;const L=[];let k=s;while(B.has(k)&&!vis.has(k)){vis.add(k);L.push(B.get(k)[1]);k=B.get(k)[0]}
 const Q=L.map(i=>P[i]);/* el hueco del pulgar: cerca de la mano y más adentro que la muñeca */if(k!==s||!Q.every(q=>Math.abs(q[0])<.21&&q[1]<.975))continue;const sg=Math.sign(Q[0][0]);
 // eje del pulgar: entre los dos puntos más lejanos del borde
 let a,b,g=0;for(const p of Q)for(const q of Q){const l=Math.hypot(...sub(p,q));if(l>g){g=l;a=p;b=q}}const ax=uni(sub(b,a)),c=Q.reduce((s,q)=>mas(s,q,1/Q.length),[0,0,0]),T=Q.map(q=>dot(sub(q,c),ax)),t0=Math.min(...T)+.009,t1=Math.max(...T)-.009;
 // hacia adentro, perpendicular al eje
 let h=[0,0,0];for(let i=0;i<Q.length;i++)h=mas(h,cru(sub(Q[i],c),sub(Q[(i+1)%Q.length],c)));h=uni(h);if(h[0]*sg>0)h=h.map(v=>-v);h=uni(mas(h,ax,-dot(h,ax)));
 const R=6,n0=N0+nu.P.length;for(let r=0;r<=R;r++)Q.forEach((q,i)=>{const t=Math.min(t1,Math.max(t0,T[i])),o=mas(c,ax,t),w=sub(q,o),y=r/R*Math.PI/2,f=.0115*(.85+.15*Math.cos((t-t0)/(t1-t0)*Math.PI)),p=mas(mas(o,w,Math.cos(y)),h,Math.sin(y)*f),nn=uni(mas(uni(w).map(v=>v*Math.cos(y)),h,Math.sin(y)+.001));
  const v0=A.NORMAL.getElement(L[i],[]),z=Math.min(1,r/2);nu.P.push(r?deM(p):A.POSITION.getElement(L[i],[]));nu.N.push(uni(mas(v0.map(v=>v*(1-z)),nn,z)));nu.U.push(uv)});
 const l=Q.length;for(let r=0;r<R;r++)for(let i=0;i<l;i++){const j=(i+1)%l,p=n0+r*l+i,q=n0+r*l+j,u=p+l,v=q+l;tri.push(q,p,u,q,u,v)}console.log('pulgar cerrado',l,'puntos',h.map(v=>v.toFixed(2)).join())}
if(process.env.VER){const fs=await import('fs');fs.writeFileSync(process.env.VER,JSON.stringify(P.map((p,i)=>[...p,...A.TEXCOORD_0.getElement(i,[])])))}
const pon=(s,k,X)=>{const a=A[s],o=a.getArray(),r=new Float32Array(o.length+X.length*k);r.set(o);r.set(X.flat(),o.length);a.setArray(r)};if(Object.keys(A).length!==3)throw Error('atributos: '+Object.keys(A));pon('POSITION',3,nu.P);pon('NORMAL',3,nu.N);pon('TEXCOORD_0',2,nu.U);m.getIndices().setArray(new Uint16Array([...I,...tri]));
await d.transform(meshopt({encoder:MeshoptEncoder,level:'medium'}));await io.write(process.argv[3],d)
