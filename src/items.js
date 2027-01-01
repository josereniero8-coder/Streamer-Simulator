// ===== PIEZAS RENDERIZADAS EN 3D (img/) E ICONOS DIBUJADOS =====
const {mix,art,ARTS,icon,ICONS,WALLC,LEDC}=(()=>{
function mix(a,b,t){const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),x=p(a),y=p(b);return'#'+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')).join('')}
// degradados y materiales compartidos
const GDS=new Set(),def=h=>$('#gdefs').insertAdjacentHTML('beforeend',h),ST=(...a)=>a.map(([o,q,p=1])=>`<stop offset="${o}" stop-color="${q}" stop-opacity="${p}"/>`).join(''),
 gd=c=>{if(c[0]!=='#'||c.length!==7)return c;const id='g'+c.slice(1);if(!GDS.has(id)){GDS.add(id);def(`<linearGradient id="${id}" x1=".1" y1="0" x2=".4" y2="1">${ST([0,mix(c,'#ffffff',.36)],[.12,mix(c,'#ffffff',.14)],[.5,c],[.86,mix(c,'#0a1030',.34)],[1,mix(c,'#0a1030',.2)])}</linearGradient>`)}return`url(#${id})`},
 gr=c=>{if(c[0]!=='#'||c.length!==7)return c;const id='q'+c.slice(1);if(!GDS.has(id)){GDS.add(id);def(`<radialGradient id="${id}" cx=".36" cy=".28" r=".85">${ST([0,mix(c,'#ffffff',.5)],[.3,mix(c,'#ffffff',.1)],[.65,c],[1,mix(c,'#0a1030',.5)])}</radialGradient>`)}return`url(#${id})`};
def(`<linearGradient id="rim" x1="0" y1="0" x2=".3" y2="1">${ST([0,'#fff',.75],[.35,'#fff',.12],[.7,'#000',.05],[1,'#000',.4])}</linearGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1">${ST([0,'#fff',.3],[.42,'#fff',.05],[.5,'#fff',0],[1,'#000',.16])}</linearGradient>
<linearGradient id="cyl">${ST([0,'#050818',.6],[.14,'#050818',.12],[.27,'#fff',.42],[.38,'#fff',.08],[.6,'#050818',.08],[.86,'#050818',.5],[.95,'#8fb4ff',.16],[1,'#050818',.45])}</linearGradient>
<linearGradient id="key" x1="0" y1="0" x2="0" y2="1">${ST([0,'#fff',.42],[.55,'#fff',.04],[.74,'#000',.06],[.78,'#000',.3],[1,'#000',.44])}</linearGradient>
<radialGradient id="glass" cx=".4" cy=".34" r=".75">${ST([0,'#6f8fe8'],[.22,'#3b2f9c'],[.5,'#181a4e'],[.78,'#080b1e'],[1,'#1b2244'])}</radialGradient>
<radialGradient id="ball" cx=".36" cy=".26" r=".9">${ST([0,'#fff',.6],[.3,'#fff',.1],[.6,'#050818',.08],[1,'#050818',.62])}</radialGradient>
<pattern id="mesh" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M0 0H3V3H0z" fill="#070a18" fill-opacity=".62"/><path d="M0 1.500L1.500 0L3 1.500L1.500 3z" fill="none" stroke="#fff" stroke-opacity=".62" stroke-width=".5"/></pattern>
<pattern id="foam" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M1 1h.7M3.400 .6h.6M2.200 2.500h.8M4.300 3.100h.5M.6 3.700h.7M3 4.300h.7" stroke="#8d9ab8" stroke-opacity=".55" stroke-width=".7"/><path d="M1.800 1.500h.8M4 1.800h.6M.4 2.500h.7M1.900 4.100h.6M3.500 3.300h.4" stroke="#000" stroke-opacity=".6" stroke-width=".8"/></pattern>
<pattern id="lea" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 1Q1 0 2 1T4 1M0 3Q1 2 2 3T4 3" fill="none" stroke="#fff" stroke-opacity=".13" stroke-width=".5"/></pattern>
<pattern id="brush" width="40" height="1.400" patternUnits="userSpaceOnUse"><path d="M0 .4H40" stroke="#fff" stroke-opacity=".2" stroke-width=".4"/><path d="M0 1.100H40" stroke="#000" stroke-opacity=".1" stroke-width=".4"/></pattern>`);
const r=(x,y,w,h,f,q=0,e='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" fill="${f}" ${e}/>`,c=(x,y,q,f,e='')=>`<circle cx="${x}" cy="${y}" r="${q}" fill="${f}" ${e}/>`,o=(x,y,a,b,f,e='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" ${e}/>`,p=(d,f,e='')=>`<path d="${d}" fill="${f}" ${e}/>`,l=(d,s,w=3,e='')=>`<path d="${d}" fill="none" class="ln" style="--w:${w}" stroke="${s}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${e}/>`,
 P=(d,f,e)=>p(d,gd(f),e)+p(d,'none','class="nl" stroke="url(#rim)" stroke-width="1.100"'),C=(x,y,q,f)=>c(x,y,q,gr(f))+(q>3?c(x,y,q-.6,'none','class="nl" stroke="url(#rim)" stroke-width=".9"'):''),
 // caja con volumen: brillo arriba y sombra abajo
 Bx=(x,y,w,h,f,q=5)=>r(x,y,w,h,gd(f),q)+(w>5&&h>4?r(x,y,w,h,'url(#gloss)',q,'class="nl"')+r(x+.6,y+.6,w-1.200,h-1.200,'none',Math.max(0,q-.6),'class="nl" stroke="url(#rim)" stroke-width="1.100"'):''),
 Tx=(x,y,s,f,t,e='')=>`<text class="nl" x="${x}" y="${y}" font-size="${s}" fill="${f}" text-anchor="middle" font-weight="700" font-family="Fredoka,sans-serif" ${e}>${t}</text>`,
 NL=s=>`<g class="nl">${s}</g>`,N=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join(''),G=(x,y,s,a,...z)=>`<g transform="translate(${x} ${y}) rotate(${a}) scale(${s})">${z.join('')}</g>`,
 fan=(x,y,q,fr,b,lit)=>C(x,y,q,fr)+c(x,y,q*.88,'#0b0f1e')+NL(c(x,y,q*.88,'none',`stroke="#fff" stroke-opacity=".22" stroke-width="${q*.035}"`))+(lit?c(x,y,q*.82,'none',`stroke="${lit}" stroke-width="${q*.1}"`)+NL(c(x,y,q*.84,'none',`stroke="#fff" stroke-opacity=".55" stroke-width="${q*.03}"`)):'')+`<g transform="translate(${x} ${y})"><g class="bl">${N(9,i=>`<g transform="rotate(${i*40})"><path d="M0 0C${q*.1} ${-q*.36} ${q*.46} ${-q*.58} ${q*.26} ${-q*.76}C${-q*.02} ${-q*.76} ${-q*.16} ${-q*.34} 0 0z" fill="${b}"/><path class="nl" d="M${q*.02} ${-q*.24}C${q*.14} ${-q*.4} ${q*.38} ${-q*.58} ${q*.26} ${-q*.76}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="${q*.035}"/><path class="nl" d="M0 0C${-q*.16} ${-q*.34} ${-q*.02} ${-q*.76} ${q*.12} ${-q*.76}L0 0z" fill="#0a1030" fill-opacity=".34"/></g>`)}${C(0,0,q*.24,fr)}${NL(c(0,0,q*.15,'none',`stroke="#fff" stroke-opacity=".3" stroke-width="${q*.03}"`))}</g></g>`;
const D='#2a3148',D2='#434d6b',W='#f3f5fb',S='#b9c3d6',GR='#2fae66',RE='#e63946',OR='#ff8c2b',YE='#ffc928',BL='#2f7bff',CY='#2fd3e8',PI='#ff5fa2',PU='#8b5cf6',TA='#dfd3b4',GO='#e8ac2e',WO='#b8743d';
const tri=(x,y)=>l(`M${x} ${y}L${x-20} ${y+26}M${x} ${y}V${y+28}M${x} ${y}L${x+20} ${y+26}`,D,4);
const plantA=(x,y,s,pot)=>G(x,y,s,0,l('M0 -26Q-4 -50 -22 -58M0 -26Q4 -54 20 -66M0 -26V-74M0 -26Q-16 -34 -32 -32M0 -26Q18 -34 32 -38','#1f7a45',3),[[-24,-62,-38],[22,-70,32],[0,-80,0],[-35,-34,-74],[35,-41,66]].map(([a,b,t],i)=>`<g transform="translate(${a} ${b}) rotate(${t})">${P('M0 13C-20 4 -15 -17 0 -20C15 -17 20 4 0 13z',i%2?'#3fb866':'#2a9a55')}${l('M0 9V-13','#1f7a45',1.5)}${p('M7 -9l8 -2l-7 6zM-7 -1l-8 1l8 4z','#1f7a45')}</g>`).join(''),P('M-18 -28H18L13 0H-13z',pot),Bx(-21,-33,42,9,mix(pot,'#ffffff',.15),3));
const cat=(x,y,s)=>G(x,y,s,0,'<g class="tail">'+l('M22 -10Q44 -10 38 -34',OR,9)+'</g>',P('M-22 0Q-26 -34 0 -36Q30 -36 28 0z',OR),p('M4 -34q3 8 0 13M13 -33q4 8 2 13M21 -28q3 6 2 11','#c95f10'),o(-10,-4,11,5,W),P('M-34 -38L-32 -60L-18 -50zM4 -38L2 -60L-12 -50z',OR),p('M-30 -48l1 -7l6 5zM0 -48l-1 -7l-6 5z',PI),C(-15,-36,20,OR),p('M-17 -56l2 9l2 -9M-22 -54l3 7M-8 -54l-3 7','#c95f10'),o(-15,-29,11,7.500,W),c(-23,-38,3.800,'#20243a')+c(-7,-38,3.800,'#20243a')+c(-22,-39.500,1.400,'#fff')+c(-6,-39.500,1.400,'#fff'),p('M-17.500 -33h5l-2.500 3z',PI),l('M-15 -30q-3 4 -6 1M-15 -30q3 4 6 1','#20243a',1.500));
const poster=(x,y,w,h,f,a)=>Bx(x,y,w,h,D,2)+r(x+3,y+3,w-6,h-6,f,1)+a;
// retrato de catálogo: una hoja por categoría, una casilla por pieza; las variantes de marca van al final
const T=264,cell=(k,n,v)=>{const[t,a]=ICN[k];return v&&a?t+n-a:n},cells=k=>ICN[k][0]+({cpu:3,gpu:4,kb:3,mouse:3,head:3,mic:3,cam:3}[k]||0);
const art=(k,n,cl='',v=0)=>`<svg class="art q${Math.min(4,ICN[k][0]<4&&n?n+1:n)} ${cl}" viewBox="${cell(k,n,v)*T} 0 ${T} ${T}" aria-hidden="true"><image href="img/i-${k}.webp" width="${cells(k)*T}" height="${T}"/></svg>`;
const WALLC=['','#ffe3b8','#cfeee4','#cfe2ff','#ffd0dc','#d8ccff','#3d4766','#e39a80','#f1f2f5','#2f6f63'],LEDC=[0,'#ff5fa2','#2fd3e8','#8b5cf6','#46d977','#ffb02e','#ff4d4d'];
const HT='M60 104C10 68 8 26 36 22Q52 20 60 38Q68 20 84 22C112 26 110 68 60 104z',face=(f,a)=>C(60,60,46,f)+a,cov=(f,a)=>Bx(4,4,112,112,f,20)+a,man=(x,y,s,f,h)=>G(x,y,s,0,P('M-30 50Q-30 14 0 14T30 50z',f),C(0,-8,21,'#f3c7a0'),P('M-22 -8Q-24 -34 0 -32T22 -8Q10 -20 -22 -8z',h));
const I={
mail:()=>Bx(8,26,104,70,GO,6)+p('M10 30L60 68L110 30V34L60 74L10 34z','#7a5208')+C(60,66,14,RE)+P('M60 57L62.500 63L69 63.500L64 68L65.500 74.500L60 71L54.500 74.500L56 68L51 63.500L57.500 63z',YE),
shirt:()=>P('M40 14Q60 30 80 14L112 32L100 56L88 50V108H32V50L20 56L8 32z',BL)+l('M41 15Q60 32 79 15','#0c3f86',4)+P('M50 58L74 70L50 82z',W),
train:()=>P('M14 40H70L96 56Q110 66 108 86H14z',RE)+Bx(22,48,22,16,CY,3)+Bx(50,48,20,16,CY,3)+Bx(8,86,104,8,D2,3)+C(32,96,9,D)+C(84,96,9,D)+P('M60 34Q70 20 62 8Q82 16 80 34Q88 30 86 22Q98 36 88 46z',OR),
shop:()=>P('M8 18H24L34 74H96L108 34H30',BL)+l('M8 18H24L36 78H96',D,6)+C(46,98,10,D2)+C(88,98,10,D2)+r(42,46,54,5,'#ffffff66',2),
live:()=>l('M30 30Q10 58 30 86M90 30Q110 58 90 86',RE,8)+l('M44 44Q32 58 44 72M76 44Q88 58 76 72',OR,7)+C(60,58,12,RE)+P('M54 70H66L74 110H46z',S),
two:()=>man(82,56,.95,PU,'#7a3f1d')+man(42,62,1.050,OR,'#2b1a14'),
run:()=>P('M8 60L60 14L112 60H98V106H22V60z',GR)+Bx(48,68,24,38,WO,3)+Bx(28,64,15,15,YE,2)+Bx(77,64,15,15,YE,2)+p('M8 60L60 14L112 60H98L60 28L22 60z','#1d7a45'),
mood:()=>face(YE,c(43,50,6,D)+c(77,50,6,D)+P('M34 66H86Q82 92 60 92T34 66z','#8c2433')+r(42,67,36,6,'#fff',2)),
lle:()=>P('M60 34C44 20 16 28 16 60C16 90 38 110 50 110C56 110 57 107 60 107S64 110 70 110C82 110 104 90 104 60C104 28 76 20 60 34z',RE)+l('M60 34Q60 18 68 10',WO,6)+o(36,54,7,12,'#ffffff88','transform="rotate(18 36 54)"'),
health:()=>P(HT,RE)+o(38,42,9,6,'#ffffff88','transform="rotate(-35 38 42)"'),
heart:()=>P(HT,PI)+o(38,42,9,6,'#ffffff88','transform="rotate(-35 38 42)"'),
car:()=>face(YE,p('M20 44H100L94 66Q78 72 66 52H54Q42 72 26 66z',D)+l('M30 50l10 0M74 50l10 0','#fff',4)+l('M44 82Q62 92 78 78',D,5)),
skill:()=>C(56,64,46,RE)+c(56,64,34,'#fff')+c(56,64,22,RE)+c(56,64,10,'#fff')+l('M56 64L98 22',D,5)+P('M92 28L94 12L108 6L106 18L116 20L104 30z',CY),
star:()=>P('M60 8L76 42L113 46L85 71L93 108L60 89L27 108L35 71L7 46L44 42z',YE)+p('M60 20L70 46L60 60z','#ffffff66'),
cut:()=>l('M38 82L92 14M82 82L28 14',S,9)+c(30,92,14,'none',`stroke="${RE}" stroke-width="9"`)+c(90,92,14,'none',`stroke="${RE}" stroke-width="9"`)+C(60,54,5,D),
bag:()=>P('M36 16Q60 34 84 16L114 36L100 58L90 52V106H30V52L20 58L6 36z',PU)+P('M66 48L48 74H60L54 94L76 66H64z',YE),
gym:()=>Bx(30,54,60,12,S,3)+Bx(20,32,16,56,D2,5)+Bx(84,32,16,56,D2,5)+Bx(8,42,12,36,RE,4)+Bx(100,42,12,36,RE,4),
sun:()=>N(8,i=>`<g transform="rotate(${i*45} 50 50)">${P('M44 14L50 2L56 14z',OR)}</g>`)+C(50,50,27,YE)+P('M40 100Q24 100 26 86Q28 74 42 76Q48 58 68 62Q84 64 86 78Q104 78 104 90T90 100z',W),
plus:()=>Bx(12,30,96,72,W,10)+l('M42 30V18H78V30',D2,7)+P('M52 44H68V58H82V74H68V88H52V74H38V58H52z',RE),
talk:()=>P('M8 20Q8 10 20 10H76Q88 10 88 20V52Q88 62 76 62H42L22 80V62Q8 62 8 52z','#2bb5a8')+l('M26 28H70M26 44H56','#fff',6)+P('M56 72H100Q112 72 112 82V98Q112 106 102 106V116L88 106H60Q50 106 50 98',YE),
plane:()=>P('M6 58L112 10L82 108L56 76z',W)+P('M56 76L112 10L42 66L38 100z','#8fb6f0')+p('M38 100L56 76L64 86z',BL),
game:()=>P('M34 32H86Q104 32 110 66Q116 100 98 100Q86 100 78 82H42Q34 100 22 100Q4 100 10 66Q16 32 34 32z',D2)+l('M36 46V66M26 56H46',W,7)+c(78,48,6,YE)+c(90,60,6,RE)+c(78,70,6,CY),
cup:()=>l('M30 26H12Q12 54 36 58M90 26H108Q108 54 84 58',GO,7)+P('M28 12H92V44Q92 76 60 78T28 44z',YE)+Bx(52,76,16,16,GO,2)+Bx(34,92,52,16,WO,4)+p('M60 26l5 12l12 1l-9 8l3 12l-11 -7l-11 7l3 -12l-9 -8l12 -1z','#fff'),
tool:()=>G(60,60,1,45,Bx(-9,-22,18,76,BL,8),P('M-24 -52V-28Q-24 -10 0 -10T24 -28V-52L10 -58V-34H-10V-58z',S)),
mug:()=>l('M84 50Q110 48 106 68T82 84',W,9)+P('M18 40H88V84Q88 104 68 104H38Q18 104 18 84z',W)+o(53,41,35,8,'#7a4a26')+l('M38 26q-6 -8 0 -16M58 26q-6 -8 0 -16',S,5)+p('M46 62l8 8l12 -14v10L54 82l-8 -10z',OR),
cap:()=>P('M30 56V84Q60 102 90 84V56z',D2)+P('M4 46L60 20L116 46L60 72z','#39425f')+l('M60 46L100 56V84',YE,5)+C(100,90,7,YE),
door:()=>Bx(26,8,68,104,WO,4)+Bx(36,18,48,36,'#d99a5e',3)+Bx(36,64,48,36,'#d99a5e',3)+C(84,60,5,YE),
lock:()=>l('M38 56V38Q38 14 60 14T82 38V56',S,11)+Bx(22,52,76,58,YE,10)+c(60,76,8,D)+P('M56 78H64L68 96H52z',D),
ok:()=>C(60,60,50,GR)+l('M36 62L54 80L86 42','#fff',12),
play:()=>C(60,60,50,GR)+P('M46 34L88 60L46 86z',W),
add:()=>C(60,60,50,BL)+l('M60 36V84M36 60H84','#fff',12),
smile:()=>face(YE,l('M28 50l18 6l-18 8M92 50l-18 6l18 8',D,5)+P('M36 72H84Q80 98 60 98T36 72z','#8c2433')+P('M12 60Q4 76 14 80T24 66zM108 60Q116 76 106 80T96 66z',CY)),
ad:()=>P('M14 46H40L88 18V96L40 70H14Q6 70 6 58T14 46z',OR)+P('M24 70H42L50 104H32z',D2)+Bx(86,14,10,86,W,4)+l('M106 40l10 -8M108 58h10M106 76l10 8',YE,6),
gift:()=>Bx(16,50,88,60,PI,5)+Bx(10,34,100,20,'#ff86bb',4)+Bx(52,34,16,76,YE,1)+P('M60 34Q30 34 32 16Q46 4 60 34Q74 4 88 16Q90 34 60 34z',YE),
end:()=>C(60,60,50,RE)+Bx(40,40,40,40,W,5),
eye:()=>P('M4 60Q60 0 116 60Q60 120 4 60z',W)+C(60,60,24,BL)+c(60,60,12,D)+c(52,52,6,'#fff'),
chat:()=>cov(PI,P('M18 30Q18 20 30 20H78Q90 20 90 30V56Q90 66 78 66H46L30 80V66Q18 66 18 56z',W)+c(38,43,5,PI)+c(54,43,5,PI)+c(70,43,5,PI)+P('M56 74H92Q102 74 102 84V92Q102 100 94 100V108L82 100H60',YE)),
bloque:()=>cov('#5fb8f5',C(94,26,11,YE)+P('M60 26L100 46L60 66L20 46z','#58c25a')+P('M20 46L60 66V108L20 86z','#9a6238')+P('M100 46L60 66V108L100 86z','#7a4a26')+p('M20 46L60 66V76L50 71V78L38 72V66L20 57zM100 46L60 66V76L72 70V78L86 70V64L100 57z','#3f9a45')),
titan:()=>cov('#3b2d78',l('M26 92L92 26',S,9)+l('M22 78L42 98',YE,8)+P('M60 24L94 36V62Q92 90 60 104Q28 90 26 62V36z',BL)+p('M60 34L84 42V62Q82 82 60 93z','#ffffff33')+P('M60 42L66 56L81 57L69 67L73 82L60 74L47 82L51 67L39 57L54 56z',YE)),
kart:()=>cov('#ff8c2b',p('M4 84H116V96Q116 116 96 116H24Q4 116 4 96z','#4d5876')+l('M16 100H34M52 100H70M88 100H106','#fff',4)+P('M22 62L42 58L50 40H74L80 58L102 66V82H16z',RE)+C(62,34,15,W)+r(54,30,20,9,D,3)+C(34,84,15,D)+c(34,84,6,YE)+C(86,84,15,D)+c(86,84,6,YE)),
royal:()=>cov('#2fc3dc',C(28,28,11,YE)+P('M14 92Q60 58 106 92Q100 106 60 106T14 92z','#f3d58a')+l('M62 82Q56 58 66 40',WO,9)+[-70,-25,25,70].map(a=>`<g transform="rotate(${a} 66 38)">${P('M66 40Q58 22 66 6Q76 22 66 40z','#2fae66')}</g>`).join('')+Bx(26,76,24,18,OR,3)+r(36,76,4,18,YE)),
atico:()=>cov('#2b1a52',C(88,30,14,'#ffe9a8')+P('M30 100V58Q30 24 60 24T90 58V100L80 90L70 100L60 90L50 100L40 90z',W)+o(49,56,6,9,D)+o(71,56,6,9,D)+o(60,76,7,9,D)),
ceniza:()=>cov('#5a1622',P('M60 14Q92 44 88 72Q86 104 60 106Q32 104 32 72Q32 56 44 44Q46 56 54 54Q48 34 60 14z',OR)+p('M60 50Q78 68 74 84Q70 100 60 100T46 84Q46 70 60 50z',YE)+P('M55 40H65V84H55z',S)+P('M42 82H78V90H42z',GO)+Bx(56,88,8,18,WO,2)),
neo:()=>cov('#ff4d8f',C(60,52,28,YE)+p('M30 54H90V58H30zM32 64H88V69H32z','#ff4d8f')+P('M12 96V54H30V40H46V96zM74 96V34H92V56H108V96z','#1b1440')+N(4,i=>r(17+i%2*18,60+(i>>1)*12,7,5,CY)+r(79+i%2*17,62+(i>>1)*12,7,5,YE))+p('M4 88H116V96Q116 116 96 116H24Q4 116 4 96z','#2b1a6b')+l('M60 90V116M40 116L54 90M80 116L66 90',CY,3))};
const icon=(k,cl='')=>{const s=(I[k]||I.star)();return`<svg class="ico ${cl}" viewBox="-6 -6 132 132" aria-hidden="true"><g class="ol">${s}</g>${s}</svg>`};
return{mix,art,ARTS:ICN,icon,ICONS:I,WALLC,LEDC}})();
