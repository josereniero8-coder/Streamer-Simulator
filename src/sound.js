// ===== SONIDO =====
let ac,mg,mt=0,ms=0,nb,sfB;function audio(){if(!ac)try{ac=new(window.AudioContext||webkitAudioContext)();mg=ac.createGain();mg.gain.value=.05;const f=ac.createBiquadFilter();f.type='lowpass';f.frequency.value=1500;mg.connect(f).connect(ac.destination);
 nb=ac.createBuffer(1,ac.sampleRate,ac.sampleRate);const d=nb.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
 // eco corto para que los efectos no suenen secos
 sfB=ac.createGain();const dl=ac.createDelay(.5),fb=ac.createGain(),w=ac.createGain();dl.delayTime.value=.13;fb.gain.value=.28;w.gain.value=.3;sfB.connect(ac.destination);sfB.connect(dl);dl.connect(fb).connect(dl);dl.connect(w).connect(ac.destination)}catch{return}if(ac.state==='suspended')ac.resume().catch(()=>{})}
function note(f,t,d,v,ty='triangle',o,f2){const a=ac.createOscillator(),g=ac.createGain();a.type=ty;a.frequency.setValueAtTime(f,t);if(f2)a.frequency.exponentialRampToValueAtTime(f2,t+d);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.012);g.gain.exponentialRampToValueAtTime(.0008,t+d);a.connect(g).connect(o||sfB);a.start(t);a.stop(t+d+.05)}
// ruido filtrado: platillos, golpes, público
function hiss(t,d,v,f,q=1,o,ty='bandpass',at=.005){const s=ac.createBufferSource(),b=ac.createBiquadFilter(),g=ac.createGain();s.buffer=nb;s.loop=true;b.type=ty;b.frequency.value=f;b.Q.value=q;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+at);g.gain.exponentialRampToValueAtTime(.0006,t+d);s.connect(b).connect(g).connect(o||sfB);s.start(t,Math.random()*.5);s.stop(t+d+.05)}
const arp=(l,t,s,d,v,ty)=>l.forEach((f,i)=>note(f,t+i*s,d,v,ty)),crowd=(t,d=1.6,v=.05)=>{hiss(t,d,v,1100,.6,0,'bandpass',.25);hiss(t+.05,d*.9,v*.7,2300,.8,0,'bandpass',.3);for(let i=0;i<14;i++)hiss(t+.1+Math.random()*d*.7,.05,v*.9,1500+Math.random()*1400,2)};
const SF={pc:t=>{hiss(t,.05,.08,2200);note(70,t+.05,1.3,.05,'sine',0,150);arp([392,587,784],t+1.1,.12,.5,.06,'sine')},tap:t=>{note(640,t,.05,.045,'sine');hiss(t,.02,.02,3000)},buy:t=>{hiss(t,.05,.05,4200);arp([523,659,784],t+.03,.06,.22,.08)},no:t=>{note(190,t,.14,.08,'square');note(140,t+.1,.2,.08,'square')},coin:t=>{note(1175,t,.08,.06);note(1760,t+.07,.32,.06)},win:t=>arp([523,659,784,1047],t,.08,.35,.08),
 fan:t=>{arp([392,392,392,523],t,.11,.2,.07,'sawtooth');[523,659,784,1047].forEach(f=>note(f,t+.44,1.1,.06));note(131,t+.44,.9,.12,'sine');hiss(t+.44,1.2,.04,7000,.5,0,'highpass');crowd(t+.5,2.2)},
 live:t=>{arp([392,523,659,784],t,.1,.4,.09);hiss(t+.3,.6,.03,6500,.5,0,'highpass')},ban:t=>{note(320,t,.1,.08,'sawtooth',0,150);hiss(t,.08,.09,700)},crowd:t=>crowd(t),don:t=>{arp([784,988,1319],t,.07,.28,.07);note(1976,t+.21,.4,.04,'sine')},sub:t=>arp([659,784,988,1319],t,.06,.3,.06),
 hit:t=>{note(700,t,.1,.08,'triangle',0,1100);hiss(t,.03,.04,3500)},per:t=>{arp([1047,1319,1568],t,.045,.24,.07);hiss(t,.05,.04,6000)},miss:t=>{note(210,t,.22,.1,'sawtooth',0,90);hiss(t,.12,.08,420)},shot:t=>{hiss(t,.16,.16,900,.7);note(170,t,.12,.14,'square',0,50)},scare:t=>{for(const f of[620,661,703])note(f,t,.8,.06,'sawtooth',0,f*1.6);hiss(t,.7,.12,1800,.8)},creak:t=>note(240,t,.35,.05,'sawtooth',0,170),
 raid:t=>{note(110,t,.9,.1,'sawtooth',0,440);arp([523,659,784,1047,1319],t+.7,.07,.4,.08);crowd(t+.8,2)},step:t=>hiss(t,.05,.05,300),off:t=>{note(500,t,.7,.1,'sawtooth',0,60);hiss(t,.5,.06,2500)},week:t=>{arp([392,494,587],t,.09,.3,.06);hiss(t,.25,.025,5000,.6,0,'highpass',.1)}};
[['n0',523],['n1',659],['n2',784],['n3',988]].forEach(([k,f])=>SF[k]=t=>note(f,t,.3,.1));
function sfx(n){if(!S.snd||!ac||ac.state!=='running'&&n!=='tap')return;SF[n]?.(ac.currentTime)}
// dos temas: tranquilo en casa y movido en directo
const CHD=[[[220,261.6,329.6,392],[174.6,220,261.6,329.6],[130.8,196,246.9,329.6],[196,246.9,293.7,349.2]],[[174.6,220,261.6,329.6],[196,246.9,293.7,392],[220,261.6,329.6,440],[164.8,196,246.9,329.6]]];
function music(){if(!S.mus||!ac||document.hidden)return;while(mt<ac.currentTime+.6){if(mt<ac.currentTime)mt=ac.currentTime+.05;const lv=!!LV||MG.on,sp=lv?.23:.33,c=CHD[(ms>>6)%2][(ms>>3)%4],b=ms%8,ph=(ms>>5)%4,n=note;
 if(!b)c.forEach(f=>n(f,mt,sp*7,lv?.2:.32,'triangle',mg));if(b===0||b===5||lv&&b===3)n(c[0]/2,mt,sp*1.8,1,'sine',mg);
 if(lv||ph){if(b%4===0)n(120,mt,.16,1.300,'sine',mg,45);if(b%4===2)hiss(mt,.12,.8,1700,.8,mg);if(lv||b%2)hiss(mt,.04,.35,7000,.5,mg,'highpass')}
 if(rn(ms)>(lv?.35:.5))n(c[Math.floor(rn(ms*3)*4)]*2,mt+(b%2?sp*.12:0),sp*(lv?1.2:2),.28,lv?'square':'sine',mg);if(lv&&b%2===0&&ph>1)n(c[(ms>>1)%4]*4,mt,.18,.12,'square',mg);mt+=sp;ms++}}
setInterval(music,250);
