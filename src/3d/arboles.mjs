// Árboles de la calle con ez-tree (MIT, Daniel Greenheck). Las cuatro formas que lee calle.py salen con:
//   S="o.branch.sections={0:6,1:3,2:2,3:1};o.branch.segments={0:7,1:4,2:3,3:3};o.leaves.start=.05;"
//   node g.mjs "Ash Medium" 21 4 2.2 t0.json "$S"
//   node g.mjs "Oak Medium" 11 5 2.0 t1.json "$S"
//   S2="o.branch.sections={0:4,1:2,2:1,3:1};o.branch.segments={0:5,1:3,2:3,3:3};o.leaves.start=.05;"
//   node g.mjs "Ash Medium" 21 2 3.1 l0.json "$S2"
//   node g.mjs "Oak Medium" 11 2 3.1 l1.json "$S2"
import {Tree} from '@dgreenheck/ez-tree';import fs from 'fs';
const[,,pre,seed,n,sz,out,over]=process.argv;const t=new Tree();t.loadPreset(pre);t.options.seed=+seed;if(over)Function('o',over)(t.options);t.options.leaves.count=+n;t.options.leaves.size*=+sz;t.generate();
const g=(m)=>{const a=m.geometry.attributes;return{p:[...a.position.array],n:[...a.normal.array],u:[...a.uv.array],i:[...m.geometry.index.array]}};
const o={b:g(t.branchesMesh),l:g(t.leavesMesh)};fs.writeFileSync(out,JSON.stringify(o));let mx=[-1e9,-1e9,-1e9],mn=[1e9,1e9,1e9];for(let i=0;i<o.l.p.length;i++){mx[i%3]=Math.max(mx[i%3],o.l.p[i]);mn[i%3]=Math.min(mn[i%3],o.l.p[i])}console.log(pre,o.b.i.length/3,o.l.i.length/3,mn,mx,t.options.leaves.count)
