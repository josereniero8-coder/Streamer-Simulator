// Idiomas. Al compilar, cada texto del código que está en idiomas.txt (español|inglés|portugués|francés)
// pasa por $L("texto {0}",dato), que lo busca en lang/<idioma>.js. En español queda igual.
// node idiomas.mjs src salida   -> archivos envueltos en salida/, y lang/*.js. Avisa de textos sin traducir o sin uso.
import{parse}from'acorn';import fs from'fs';
const limpia=t=>t.replace(/\{\d+\}/g,'').replace(/&\w+;/g,''),HAY=/[a-záéíóúñü]{2}/i;
// un pedazo de texto (sin etiquetas) que vale la pena traducir
export const vale=(k,sup)=>{const t=limpia(k).trim();if(!HAY.test(t)||NO.test(k.trim())&&!sup)return false;if(sup)return true;if(/^[\s\S]*[;:{}=]\s*[\w#.-]+[;)}]/.test(t)&&/(px|%|rgba?\(|#[0-9a-f]{3}|var\()/.test(t))return false;return/[A-ZÁÉÍÓÚÑ¿¡]/.test(t[0])||/\s/.test(t)||/[áéíóúñ¿¡]/i.test(t)};
const NO=/Fredoka|Caveat|safe-area|^#|^\.|vec[234]|stroke|^M-?\{?\d|^\w+\(\{?[\d-]|rotate\(|^float |^(Escape|YXZ|Aa|Top|Right|Bottom|Left|ya ent|sin 3D|sin cargar|VS|RAM|FPS|PC|Web|Mail|Chat|Live|TV|Stream|Play|Hype:|Chat:|Internet|Mouse|Monitor|Tomi|Bruno|Ciro|Elías|Dani|Alex|Noel|Gael|Kross|Malakai|Livaro|Nova|Pixel|Luma|Turbo|Kiwi|Orbita|Zorro|Cometa|Bruma|Rayo)$|^#?if |varying|UNROLLED|getDirectional|^[nN]\.y&&|^\.5\?|^0\.\)|^\{\{0\}vec/,ATR=/^(aria-label|placeholder|alt|title)=$/;
// parte una secuencia de caracteres y datos en texto y etiquetas
export function trozos(P){const O=[];let b=[],en=0,q='',at='',pal='';const tira=t=>{if(b.length)O.push({t,p:b});b=[]};
 for(const x of P){if(typeof x!=='string'){b.push(x);continue}for(const c of x){
  if(!en){if(c==='<'){tira('x');en=1;pal='';b.push(c)}else b.push(c)}
  else if(q){if(c===q){tira(at?'x':'h');b.push(c);q=at='';pal=''}else b.push(c)}
  else if(c==='>'){b.push(c);tira('h');en=0}
  else if(c==='"'){b.push(c);at=ATR.test(pal);q=c;if(at)tira('h')}
  else{pal=/\s/.test(c)?'':pal+c;b.push(c)}}}tira(en?'h':'x');return O.map(o=>({t:o.t,p:o.p.reduce((a,c)=>(typeof c==='string'&&typeof a.at(-1)==='string'?a[a.length-1]+=c:a.push(c),a),[])}))}
const clave=p=>{let n=0;const s=p.map(x=>typeof x==='string'?x:`{${n++}}`).join('');const m=s.match(/^(\s*)([\s\S]*?)(\s*)$/);return[m[1],m[2],m[3]]};
export function pasa(src,ok,ve){const a=parse(src,{ecmaVersion:2024,sourceType:/^import/m.test(src)?'module':'script',allowReturnOutsideFunction:true});const J=JSON.stringify,E=[];
 // reescribe un nodo y devuelve su texto; los demás se copian con sus hijos ya cambiados
 const hijos=n=>{const r=[];for(const k in n){const v=n[k];for(const h of Array.isArray(v)?v:[v])if(h&&typeof h.type==='string')r.push(h)}return[...new Set(r)].sort((a,b)=>a.start-b.start)};
 const copia=n=>{let o='',i=n.start;for(const h of hijos(n)){if(h.start<i)continue;o+=src.slice(i,h.start)+da(h,n);i=h.end}return o+src.slice(i,n.end)};
 const una=(p,lit)=>{const[x,k,z]=clave(p);if(!vale(k)&&!ok.has(k))return null;ve?.(k);if(!ok.has(k))return null;const A=p.filter(q=>typeof q!=='string').map(q=>copia2(q));return{x,z,c:`$L(${[J(k),...A].join(',')})`}};
 const copia2=n=>da(n,null);
 function da(n,pa){
  if(n.type==='Literal'&&typeof n.value==='string'){if(pa&&(pa.type==='Property'&&pa.key===n&&!pa.computed||pa.type==='ImportDeclaration'))return src.slice(n.start,n.end);const T=trozos([n.value]);let c=0;const r=T.map(o=>{if(o.t==='h')return J(o.p.join(''));const u=una(o.p);if(!u)return J(o.p.join(''));c=1;return[u.x&&J(u.x),u.c,u.z&&J(u.z)].filter(Boolean).join('+')});return c?(/[\w$]/.test(src[n.start-1])?' ':'')+(r.length>1||/\+/.test(r[0].replace(/"(\\.|[^"])*"/g,''))?`(${r.join('+')})`:r[0]):src.slice(n.start,n.end)}
  if(n.type==='CallExpression'&&n.callee.name==='$L'&&n.arguments[0]?.type==='Literal'){ve?.(n.arguments[0].value);return src.slice(n.start,n.end)}
  if(n.type==='TaggedTemplateExpression')return src.slice(n.start,n.end);
  if(n.type==='TemplateLiteral'){const P=[];n.quasis.forEach((q,i)=>{P.push(q.value.cooked);if(n.expressions[i])P.push(n.expressions[i])});const T=trozos(P),es=s=>s.replace(/[\\`]|\$(?=\{)/g,'\\$&').replace(/\r/g,'\\r');
   return'`'+T.map(o=>{const u=o.t==='x'&&una(o.p);if(u)return es(u.x)+'${'+u.c+'}'+es(u.z);return o.p.map(x=>typeof x==='string'?es(x):'${'+da(x,null)+'}').join('')}).join('')+'`'}
  return copia(n)}
 return src.slice(0,a.start)+copia(a)+src.slice(a.end)}
export const ARCH='people data paint items art sound mini story meta habitos room orden casa3d correo logos casas chat pc game mundo'.split(' ');
if(process.argv[2]){const[,,D,O]=process.argv,T=fs.readFileSync(D+'/idiomas.txt','utf8').split('\n').filter(Boolean).map(l=>l.split('|')),ok=new Set(T.map(l=>l[0])),us=new Set,nu=[];
 const H=fs.readFileSync(D+'/head.html','utf8');for(const f of ['minis',...ARCH])fs.writeFileSync(`${O}/${f}.js`,pasa(fs.readFileSync(`${D}/${f}.js`,'utf8'),ok,k=>ok.has(k)?us.add(k):nu.push(f+': '+k)));
 fs.mkdirSync(D+'/../lang',{recursive:true});['en','pt','fr'].forEach((l,i)=>fs.writeFileSync(`${D}/../lang/${l}.js`,'LD='+JSON.stringify(Object.fromEntries(T.filter(t=>t[i+1]!==t[0]).map(t=>[t[0],t[i+1]])))));
 fs.writeFileSync(O+'/faltan.txt',nu.join('\n'));const s=[...ok].filter(k=>!us.has(k)&&!H.includes(k));if(s.length)console.error('sin uso:',s.length,s.slice(0,20))}
