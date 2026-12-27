// saca de la habitación horneada los objetos que ahora van aparte (repi.py) : node quita.mjs entrada.glb salida.glb
import{NodeIO}from'@gltf-transform/core';import{ALL_EXTENSIONS}from'@gltf-transform/extensions';import{MeshoptDecoder,MeshoptEncoder}from'meshoptimizer';import{prune,weld}from'@gltf-transform/functions';await MeshoptDecoder.ready;await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder}),[I,O]=process.argv.slice(2),d=await io.read(I);
for(const n of d.getRoot().listNodes()){if(n.getName()[0]!=='b')continue;const t=n.getTranslation(),s=n.getScale();for(const p of n.getMesh().listPrimitives()){if(!p.getMaterial().getName().startsWith('esc'))continue;
 const P=p.getAttribute('POSITION'),ix=p.getIndices(),A=ix.getArray(),V=[],e=[];for(let i=0;i<P.getCount();i++){P.getElement(i,e);V.push(e.map((v,k)=>v*s[k]+t[k]))}
 const R=[];let q=0;for(let i=0;i<A.length;i+=3){const c=[0,1,2].map(k=>(V[A[i]][k]+V[A[i+1]][k]+V[A[i+2]][k])/3),x=(c[0]-1.94)*10,l=(c[2]-2.7)*10,y=c[1]*10;let f=0;
  if(Math.abs(x)<1.9&&Math.abs(l)<4.9){if(y>15.9)f=1;else if(y>8.2&&y<11.6&&l>.9)f=1;else if(y>.5&&y<4)f=1}
  if([0,1,2].every(k=>{const v=V[A[i+k]];return v[1]>.4375&&v[1]<.462&&Math.abs(v[0]-.875)<.13&&v[2]>.17&&v[2]<.4}))f=1; // la tapa de la mesita queda: sus caras son más grandes
  if(c[0]>1.18&&c[2]>3.28)f=1; // las cajas viejas
  if(f)q++;else R.push(A[i],A[i+1],A[i+2])}
 console.log(p.getMaterial().getName(),'fuera',q,'de',A.length/3);ix.setArray(new Uint32Array(R))}}
await d.transform(weld(),prune({keepAttributes:true,keepLeaves:true}));await io.write(O,d);
