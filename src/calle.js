// ===== LA CALLE Y EL CLIMA =====  modelada a escala real en 3d/calle.py: es un lugar del mismo mundo, 6,6 m más abajo que el cuarto
// La luz viene calculada por partes (cielo, sol de cada momento y faroles) y aquí se mezcla según la hora y el clima.
import*as T from'three';
import{DIB,tuerce}from'./dibujo.js';
const V3=T.Vector3,C=(...a)=>new T.Color(...a),cl=(v,a,b)=>Math.min(b,Math.max(a,v)),mez=(a,b,k)=>a+(b-a)*k;
// clima: 0 despejado, 1 nublado, 2 lluvia, 3 tormenta. sol: cuánto pasa; cie: luz del cielo; gris: cuánto se apaga su color; nub: cielo cubierto; llu: lluvia; moj: suelo mojado; nie: bruma; far: faroles de día; pie: cuánta luz queda dentro del cuarto
export const CLI=[{sol:1,cie:1,gris:0,nub:0,llu:0,moj:0,nie:.0016,far:0,pie:1},{sol:.10,cie:1.12,gris:.75,nub:1,llu:0,moj:0,nie:.0030,far:.05,pie:.90},{sol:0,cie:.80,gris:.9,nub:1,llu:.65,moj:1,nie:.0075,far:.35,pie:.80},{sol:0,cie:.60,gris:.85,nub:1,llu:1,moj:1,nie:.0095,far:.85,pie:.66}];
const CIE=[[.60,.76,1.],[.66,.76,.98],[.62,.52,.70],[.085,.125,.26]],KC=[1.18,1.06,.68,.62],SOLC=[[1,.91,.76],[1,.80,.56],[1,.60,.34],[0,0,0]],KS=[2.1,2.2,2.9,0],LUM=[.80,.78,.50,.055],FAR=[0,0,.75,1],VEN=[.03,.05,.32,.46],LUZF=[1,.66,.34];
// el clima de cada momento sale del día del juego: siempre el mismo para la misma partida
export function climaDe(dia,f){if(dia<2)return 0;const h=n=>{let x=Math.imul(n^0x5bd1e995,0x27d4eb2d);x^=x>>>15;x=Math.imul(x,0x2c1b3c6d);x^=x>>>12;return(x>>>0)/4294967296},d=h(dia*31+7),m=h(dia*97+f*13+3);/* cada día tiene su carácter y puede cambiar a lo largo del día */if(d<.50)return m<.82?0:1;if(d<.72)return m<.55?1:m<.8?0:2;if(d<.90)return m<.6?2:1;return m<.6?3:2}
const U={uCi:{value:C()},uSo:{value:C()},uMs:{value:new V3(1,0,0)},uDs:{value:new V3(0,1,0)},uFa:{value:C()},uNo:{value:0},uMo:{value:0},uLl:{value:0},uNi:{value:0},uFl:{value:0},uTo:{value:1.25},uT:{value:0},uNb:{value:0},uTi:{value:C()},uTn:{value:C()},uNc:{value:0},uC0:{value:null},uC1:{value:null},uCu:{value:null},uL:{value:null},uVi:{value:0}};
const COM=/* glsl */`
uniform vec3 uCi,uSo,uMs,uDs,uFa,uTi,uTn;uniform float uNo,uMo,uLl,uNi,uFl,uTo,uT,uNb,uNc,uVi;uniform sampler2D uC0,uC1;uniform samplerCube uCu;
float az(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ru(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(az(i),az(i+vec2(1.,0.)),f.x),mix(az(i+vec2(0.,1.)),az(i+1.),f.x),f.y);}
vec3 gris(vec3 c,float s){float l=dot(c,vec3(.21,.72,.07));return max(vec3(0.),l+(c-l)*s);}
vec3 cielo(vec3 d){float e=degrees(asin(clamp(d.y,-1.,1.))),v=1.-pow(clamp((e+3.)/93.,0.,1.),.8);vec2 u=vec2(fract(atan(d.z,d.x)*.1591549),v);
 vec3 a=vec3(0.),b=a;if(uNb<1.)a=texture2D(uC0,u).rgb*1.1;if(uNb>0.)b=texture2D(uC1,u).rgb*1.1;a=mix(gris(pow(a,vec3(1.7))*.93,1.4)*uTi,pow(gris(a,.45),vec3(2.6))*uTi,uNc);
 float l=smoothstep(-2.,14.,e);b=gris(b,.8)*uTn*mix(.92,1.05,l);return mix(a,b,uNb)+vec3(.55,.62,.85)*uFl*(.6+ru(d.xz*6.)*.8);}
vec3 bruma(vec3 c,vec3 p){vec3 d=p-cameraPosition;float L=length(d);d/=L;d.y=max(d.y,0.)*.6+.035;float k=1.-exp(-pow(L*uNi,1.25));return k<.012?c:mix(c,cielo(normalize(d)),k);}
vec4 sale(vec3 c){c=max(c,vec3(0.));${DIB?'c=gris(c,1.38)*vec3(1.05,1.,.94);':''}float m=max(c.r,max(c.g,c.b)),a=.72*uTo,k=m>a?a+(uTo-a)*(1.-exp(-(m-a)/(uTo-a))):m;c=c*k/max(m,1e-4);return vec4(c,1.);}
vec3 luz(vec4 l,float f){vec4 t=l*l*vec4(1.2,3.6,3.6,3.6);return (uCi+uFl*vec3(.8,.9,1.2))*t.x+uSo*dot(t.yzw,uMs)+uFa*f*f*6.;}
vec3 color(vec3 c){return c*c*10.;}
// reflejo: lo que rodea la esquina, tomado una vez por cada cambio de hora o clima
vec3 espejo(vec3 p,vec3 r,float b){vec3 q=r;if(r.y>-.4){float t=min(r.x<0.?(-90.-p.x)/min(r.x,-1e-3):(-2.3-p.x)/max(r.x,1e-3),r.z<0.?((p.x<-19.?-5.5:-60.)-p.z)/min(r.z,-1e-3):((p.x<-19.?12.5:60.)-p.z)/max(r.z,1e-3));q=p+r*clamp(t,0.,90.)-vec3(-17.,-3.2,3.5);}return textureCube(uCu,q,b).rgb;}
`;
const VER=/* glsl */`varying vec3 vP;centroid varying vec3 vN;varying vec2 vU,vL;centroid varying vec4 vC,vK;
#ifdef PLANO
attribute vec2 uv1;
#endif
attribute vec4 color;
#ifdef LUZV
attribute vec4 color_1;
#endif
void main(){vec4 p=modelMatrix*vec4(position,1.);vP=p.xyz;
#if defined(PLANO)||defined(LISA)
vN=vec3(0.,1.,0.);/* sin normales: solo las usa el suelo */
#else
vN=normalize(mat3(modelMatrix)*normal);
#endif
vU=vec2(0.);vL=vec2(0.);vK=vec4(0.);vC=color;
#ifdef CONUV
vU=uv;
#endif
#ifdef PLANO
vL=uv1;
#endif
#ifdef LUZV
vK=color_1;
#endif
gl_Position=projectionMatrix*viewMatrix*p;}`,FRA=/* glsl */`varying vec3 vP;centroid varying vec3 vN;varying vec2 vU,vL;centroid varying vec4 vC,vK;uniform sampler2D map,uL;
#ifdef PLANO
vec3 luzP(){vec2 u=vec2(vL.x*.5,vL.y*2./3.);vec3 q=vec3(0.);float a=texture2D(uL,u).r,s;q=(uCi+uFl*vec3(.8,.9,1.2))*a*a*1.2;
 if(uMs.x>.5)a=texture2D(uL,u+vec2(.5,0.)).r;else if(uMs.y>.5)a=texture2D(uL,u+vec2(0.,1./3.)).r;else a=texture2D(uL,u+vec2(.5,1./3.)).r;q+=uSo*a*a*3.6;a=texture2D(uL,u+vec2(0.,2./3.)).r;return q+uFa*a*a*6.;}
#endif
`,FIN='gl_FragColor=sale(bruma(c,vP));\n#include <colorspace_fragment>\n';
const SUELO=/* glsl */`
#ifdef ASFALTO
// pintura: cordón amarillo, eje partido, cruces peatonales y líneas de frenado; gastada por el uso
{vec2 g=vP.xz;float av=step(g.x,-15.8),w=0.,am=0.,gas=smoothstep(.16,.42,ru(g*3.1)*.35+ru(g*41.)*.4+ru(g*17.)*.25);
 if(g.x<-15.75){float dz=g.y-3.5;if(g.x<-25.)am=step(abs(abs(dz)-.11),.05);if(g.x<-19.6&&g.x>-22.4)w=step(.5,fract(dz/.95+.25))*step(abs(dz),4.7);if(g.x<-23.4&&g.x>-23.85&&dz>.25)w=step(dz,4.9);if(g.x<-25.)w=max(w,step(abs(abs(dz)-2.95),.05)*step(.5,fract(g.x/6.)));}
 else{float dx=g.x+10.75,z=g.y;if(z>12.8||z<-5.8){am=step(abs(abs(dx)-.11),.05);if(z>16.2||z<-9.2)w=step(abs(abs(dx)-2.95),.05)*step(.5,fract(z/6.));}if(z>9.6&&z<12.4||z<-2.6&&z>-5.4)w=step(.5,fract(dx/.95+.25))*step(abs(dx),4.8);if(z>13.2&&z<13.65&&dx<-.25||z<-6.2&&z>-6.65&&dx>.25)w=1.;}
 a=mix(a,vec3(.62,.61,.57),w*gas*.85);a=mix(a,vec3(.62,.40,.07),am*gas*.85);}
 float man=ru(vP.xz*.35)*.6+ru(vP.xz*1.7)*.4;a*=mix(.78,1.12,man);
#endif
`;
function mat(o,frag,extra={}){return new T.ShaderMaterial({uniforms:{...U,...extra},defines:o,vertexShader:VER,fragmentShader:COM+FRA+`void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vP),c;${frag}${FIN}}`})}
const F={plano:`vec3 a=texture2D(map,vU).rgb*color(vC.rgb),l=luzP();${SUELO}
#if defined(ASFALTO)||defined(VEREDA)
 if(uMo>0.){/* mojado: más oscuro, con charcos que reflejan la calle y gotas que salpican */float ch=smoothstep(.50,.66,ru(vP.xz*.55+3.)*.7+ru(vP.xz*2.1)*.3)*uMo;a*=mix(1.,.55,uMo);vec3 n=N;vec2 h=vP.xz*2.2;float t=uT*1.6;for(int i=0;i<2;i++){vec2 g=floor(h),f=fract(h)-.5;float r=az(g+float(i)*17.),k=fract(t+r*7.);vec2 e=f-(vec2(az(g+floor(t+r*7.)),az(g+3.1+floor(t+r*7.)))-.5)*.5;float d=length(e),w=sin((d-k*.45)*55.)*smoothstep(.10,.0,abs(d-k*.45))*(1.-k);n.xz+=e/max(d,.01)*w*.35*uLl;h=h*1.7+5.;}n.xz+=(vec2(ru(vP.xz*9.),ru(vP.xz*9.+7.))-.5)*.10*(1.-ch);n=normalize(n);vec3 r=reflect(-V,n);r.y=abs(r.y);float fr=.03+.97*pow(1.-max(0.,dot(V,n)),5.);c=a*l;c=mix(c,espejo(vP,r,mix(2.6,.6,ch)),clamp(fr*mix(.75,1.15,ch)*uMo,0.,.9));}else
#endif
 c=a*l;`,
 pieza:`vec3 a=texture2D(map,vU).rgb*color(vC.rgb);c=min(a,vec3(.86))*luz(vK,vC.a);`,
 liso:`vec3 a=color(vC.rgb);if(vC.a>.97){c=min(a,vec3(1.))*(.05+uFa*2.6+uCi*.32);}else{c=a*luz(vK,vC.a);}`,
 auto:`vec3 a=color(vC.rgb),l=luz(vK,vC.a),r=reflect(-V,N);float n=max(0.,dot(V,N)),g=dot(a,vec3(.33))<.017&&a.r<a.b?1.:.0,go=step(dot(a,vec3(.33)),.028)*(1.-g),fr=(.04+.96*pow(1.-n,5.))*(1.-go*.9);c=a*l;vec3 e=espejo(vP,r,g>.5?0.:1.2);c+=e*fr*mix(.85,1.3,g)+uSo*dot(vK.yzw*vK.yzw*3.6,uMs)*pow(max(0.,dot(r,uDs)),180.)*5.*(1.-go);if(uLl>0.)c+=e*.06*step(.78,az(floor(vP.xz*70.)+floor(vP.y*70.)))*uLl;`,
 lejos:`vec2 g=floor(vU),f=fract(vU);float w=step(.24,f.x)*step(f.x,.76)*step(.3,f.y)*step(f.y,.82);vec3 l=uCi*.75+uSo*max(0.,dot(N,uDs))*.55;c=vC.rgb*mix(vec3(.42),vec3(.13,.15,.18),w*.8)*l;c+=w*step(az(g+floor(vC.a*91.)),uNo*.8)*vec3(1.,.72,.40)*.55*min(1.,uNo*2.4);`,
 // vidrio: detrás hay una habitación simulada, con cortinas; de noche algunas están encendidas
 vid:`vec3 T0=normalize(cross(vec3(0.,1.,0.),N)),d=-V;vec3 q=vec3(dot(d,T0),d.y,-dot(d,N));float ti=step(.5,vC.b),hz=ti>.5?4.:3.4;vec3 b=vec3(3.,3.1,hz),p=vec3(vU.x*3.,vU.y*3.1,0.),s=(step(0.,q)*b-p)/(q+vec3(equal(q,vec3(0.)))*1e-5);s=max(s,0.);float t=min(s.x,min(s.y,s.z));if(ti>.5){/* el local es un solo ambiente: sin paredes a los lados */p.x=dot(vP,T0)+30.;s.x=1e4;t=min(s.y,s.z);}vec3 h=p+q*t;float r1=vC.r,r2=vC.g,en=step(r2,uNo)*(1.-ti)+ti*step(r1,.86+uNo*.0);
 vec3 pa=mix(vec3(.62,.52,.40),vec3(.45,.55,.58),step(.5,fract(r1*7.)));pa=mix(pa,vec3(.66,.63,.58),step(.6,fract(r1*13.)));vec3 k=s.y<=min(s.x,s.z)?(q.y>0.?vec3(.75):vec3(.22,.14,.09)):pa;
 if(s.z<=min(s.x,s.y)){vec2 m=h.xy;if(ti>.5){/* estantes con productos */float y=(m.y-.25)*2.6,lz=floor(m.x/3.7),an=mix(5.,11.,az(vec2(lz,floor(y))));vec2 g=vec2(floor(m.x*an),floor(y)),f=vec2(fract(m.x*an),fract(y));float z=az(g+lz*7.),fa=az(vec2(floor(g.x/5.),g.y+lz));vec3 pr=mix(vec3(.50,.47,.42),.5+.5*cos(6.283*(fa+z*.12+vec3(0.,.30,.62))),.38)*(.35+.6*z);k=vec3(.20,.13,.08);k=mix(k,pr,step(.05,f.x)*step(f.x,.95)*step(f.y,.40+.42*az(vec2(floor(g.x/4.),g.y)))*step(.08,f.y)*step(.12,fract(m.x/3.7))*step(y,5.));k=mix(k,vec3(.52,.40,.27),step(f.y,.08)*step(y,5.));if(y>5.||fract(m.x/3.7)<.12)k=vec3(.58,.52,.43);if(m.y<.95&&az(vec2(lz,3.))>.55)k=vec3(.33,.22,.14);}else{float cu=step(abs(m.x-1.+r1),.42)*step(abs(m.y-1.75),.3);k=mix(k,.35+.4*cos(6.283*(r1*3.+vec3(0.,.2,.45))),cu);k=mix(k,vec3(.20,.15,.12),step(m.y,.85)*step(abs(m.x-1.7),.9));}}
 float ce=ti>.5?1.6:.0;vec3 L=vec3(ti>.5?floor(h.x/2.5)*2.5+1.25:1.5,2.7,hz*.5);float di=length(h-L);vec3 in1=k*(vec3(1.,.70,.40)*(1.9/(1.+di*di*.55)))*en;vec3 nat=k*(uCi*.10+uSo*.02)*exp(-h.z*.35)*(1.-ti*.3);c=nat+in1*mix(min(1.,uNo*2.6),mix(.30,.95,min(1.,uNo*2.2)),ti);
 if(ti<.5){/* cortina o persiana */float al=.62+.55*fract(r2*17.),cu=step(al,vU.y)+step(fract(r1*5.),.45)*step(abs(vU.x-.5),.5)*step(.13+.10*fract(r1*31.),abs(vU.x-.5))*step(abs(vU.x-.5),.21);cu=min(1.,cu);vec3 tc=mix(vec3(.74,.70,.62),vec3(.60,.50,.42),fract(r1*3.))*(.85+.15*sin(vU.x*190.));c=mix(c,tc*(uCi*.42+uSo*dot(vK.yzw*vK.yzw*3.6,uMs)*.35+uFa*vC.a*vC.a*2.+en*min(1.,uNo*2.6)*vec3(.80,.50,.26)*.85),cu);}
 vec3 r=reflect(d,N);float fr=.06+.94*pow(1.-max(0.,dot(V,N)),5.);r.xz+=(vec2(r1,r2)-.5)*.05;c=c*(1.-fr)+espejo(vP,normalize(r),.6)*fr*.95;`};
// ---- árboles repetidos, que se mueven con el viento. La luz se calcula por vértice: las hojas se tapan mucho entre sí
const ARV=/* glsl */`attribute vec3 aL,aH;varying vec3 vP;centroid varying vec3 vS;varying vec2 vU;void main(){vec3 q=position;float h=q.y;
#ifdef HOJA
float w=uT*1.7;q+=vec3(sin(w+q.x*17.+q.y*11.+instanceMatrix[3].x),sin(w*1.3+q.z*19.)*.6,cos(w*.9+q.z*15.+q.y*7.))*.0035*(1.+uVi*2.4);
#endif
vec4 p=instanceMatrix*vec4(q,1.);float k=h*h*(.6+uVi);p.x+=sin(uT*.8+p.z*.4)*.05*k;p.z+=sin(uT*1.05+p.x*.3)*.05*k;p=modelMatrix*p;vP=p.xyz;vU=uv;gl_Position=projectionMatrix*viewMatrix*p;
vec3 N=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*normal),V=normalize(cameraPosition-vP);float so=dot(mix(aL,aH,smoothstep(.35,.9,h)),uMs),d=dot(N,uDs);
#ifdef HOJA
float n=h<0.?0.:fract(sin(dot(floor(vP*1.4),vec3(12.99,78.23,37.7)))*43758.5);vS=mix(vec3(.46,.50,.33),vec3(.70,.66,.40),n*.7)*.95*((uCi+uFl)*(.42+.38*N.y)*(smoothstep(.25,.95,h)*.5+.5)+uSo*so*(max(0.,d)*.62+pow(max(0.,dot(-V,uDs)),3.)*.55*max(0.,.4-d*.4)+.05)+uFa*.20*(1.-smoothstep(.3,.8,h))*(.6-.4*N.y));
#else
vS=vec3(.62,.58,.52)*((uCi+uFl)*(.28+.2*N.y)+uSo*so*max(0.,d)*.6+uFa*.5*(1.-h));
#endif
}`,
ARF=/* glsl */`varying vec3 vP;centroid varying vec3 vS;varying vec2 vU;uniform sampler2D map;void main(){vec4 t=texture2D(map,vU);
#ifdef HOJA
t.a=(t.a-.5)/max(fwidth(t.a),.0001)+.5;if(t.a<.3)discard;t.rgb=gris(t.rgb,.82);
#endif
gl_FragColor=sale(bruma(t.rgb*clamp(vS,0.,4.),vP));
#ifdef HOJA
gl_FragColor.a=clamp(t.a,0.,1.);
#endif
#include <colorspace_fragment>
}`;
// ---- lluvia: capas de gotas que caen, y el agua en el vidrio de cada ventana
const LLV='varying vec3 vP;varying vec2 vU;void main(){vU=uv;vec4 p=modelMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',LLF=/* glsl */`varying vec3 vP;varying vec2 vU;uniform float uK;void main(){vec2 p=vec2(vP.z+vP.y*.07*(1.+uLl),vP.y);float a=0.;for(int i=0;i<2;i++){float f=float(i),e=uK*(1.+f*.7);vec2 g=vec2(p.x*e*9.,p.y*e*.85+uT*(8.5+f*2.)*e*.85);float co=floor(g.x);g.y+=az(vec2(co,f+uK))*19.;vec2 q=vec2(fract(g.x)-.5,fract(g.y));float r=az(vec2(co,floor(g.y)+f*7.));a+=step(1.-uLl*.55,r)*smoothstep(.13,.0,abs(q.x+(r-.5)*.5))*smoothstep(0.,.25,q.y)*smoothstep(.62,.3,q.y);}vec3 c=cielo(normalize(vec3(-1.,.35,0.)))*.9+uFa*.10;gl_FragColor=vec4(sale(c).rgb,min(.5,a*.26));
#include <colorspace_fragment>
}`,GOF=/* glsl */`varying vec3 vP;varying vec2 vU;uniform vec2 uS;
vec3 gota(vec2 p,float e,float f){vec2 g=floor(p*e),q=fract(p*e)-.5;float r=az(g+f*31.),t=fract(uT*.035*(.5+r)+r*5.);vec2 o=(vec2(az(g+7.7+f),az(g+1.3+f))-.5)*.5;q-=o;q.y*=.86;float R=(.05+.20*fract(r*37.))*smoothstep(0.,.03,t)*smoothstep(1.,.8,t)*step(1.-.42*uMo,r),d=length(q);return vec3(q/max(R,.001),1.)*step(d,R);}
vec3 corre(vec2 p){float e=11.,co=floor(p.x*e),r=az(vec2(co,4.)),v=uT*(.05+.10*r)+r*9.;float y=p.y*1.3+v+.05*sin(p.y*17.+r*20.)*.0,c=floor(y),t=fract(y);if(az(vec2(co,c))>.42*uLl)return vec3(0.);float x=(fract(p.x*e)-.5)-(.24*sin(p.y*11.+r*30.)*.7);vec2 q=vec2(x/.17,(t-.12)/.022*.55);float d=length(q);if(d<1.)return vec3(q,1.);return vec3(x/.09,0.,.55)*step(abs(x),.055*(1.-t))*step(.12,t);}
void main(){vec2 p=vU*uS;vec3 g=corre(p);if(g.z<.01)g=gota(p,46.,0.);if(g.z<.01)g=gota(p+.37,24.,1.);if(g.z<.01)g=gota(p+.11,90.,2.);if(g.z<.01){/* el vidrio apenas empañado */gl_FragColor=vec4(sale(cielo(vec3(-.94,.3,0.))).rgb,.045*uMo);}else{vec3 V=normalize(vP-cameraPosition);/* la gota ve la calle al revés */vec3 r=normalize(V+vec3(0.,-g.y*1.05,-g.x*1.05)*-1.);vec3 c=espejo(vec3(-3.,-1.,vP.z),r,1.);float b=length(g.xy);c*=mix(1.2,.8,smoothstep(.6,1.,b));c+=smoothstep(.35,.1,length(g.xy-vec2(-.3,.4)))*cielo(vec3(-.9,.4,0.))*.55;gl_FragColor=vec4(sale(c).rgb,g.z*uMo*.72*smoothstep(1.02,.8,b));}
#include <colorspace_fragment>
}`;
// ---- vista rápida (todos los niveles): la calle se dibuja una sola vez por cada hora y clima, desde cada ventana, y después es una sola imagen
// que se corrige según dónde estés parado, con el suelo y las fachadas como referencia. Lluvia y gotas siguen vivas. Con entera=1 se dibuja completa en cada cuadro: hará falta para caminar por la calle.
const TAM=[640,896,1152,1536],KP=1.012,CARAS=[[-1,0,0,0,1,0],[0,0,1,0,1,0],[0,0,-1,0,1,0],[0,-1,0,-1,0,0]];
const COF='varying vec2 vU;uniform sampler2D t;void main(){vec3 c=max(texture2D(t,vU).rgb,vec3(0.));float m=max(c.r,max(c.g,c.b)),a=sqrt(clamp((m/1.3-1.)/12.,0.,1.));a=ceil(a*255.)/255.;gl_FragColor=vec4(sqrt(clamp(c/(1.3*(1.+a*a*12.)),0.,1.)),a);}',
POV='varying vec3 vP;void main(){vec4 p=modelMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',POF=/* glsl */`varying vec3 vP;uniform sampler2D uA;uniform vec3 uO;uniform float uFl;
void main(){vec3 d=normalize(vP-cameraPosition);d.x=min(d.x,-1e-4);float g=d.y<0.?(-6.5-vP.y)/d.y:1e4,t=(-19.25-vP.x)/d.x,z=vP.z+d.z*t;if(z>-5.5&&z<12.5)t=min((-140.-vP.x)/d.x,(d.z>0.?12.5-vP.z:vP.z+5.5)/max(abs(d.z),1e-4));t=min(t,g);t*=1.+30.*smoothstep(8.,17.,vP.y+d.y*t);
 vec3 q=vP+d*t-uO,a=abs(q);vec2 u,o;if(-q.y>a.x&&-q.y>a.z){u=vec2(-q.z,-q.x)/a.y;o=vec2(1.,1.);}else if(a.z>a.x){u=vec2(q.z>0.?-q.x:q.x,q.y)/a.z;o=q.z>0.?vec2(1.,0.):vec2(0.,1.);}else{u=vec2(-q.z,q.y)/a.x;o=vec2(0.);}
 vec4 c=texture2D(uA,(clamp(u*(.5/${KP})+.5,.002,.998)+o)*.5);gl_FragColor=vec4(c.rgb*c.rgb*1.3*(1.+c.a*c.a*12.)*(1.+uFl*1.6)+uFl*vec3(.03,.035,.05),1.);
#include <colorspace_fragment>
}`;
export class Calle{
 constructor(K){this.K=K;this.G=new T.Group;this.G.name='calle';this.V=new T.Group;this.G.add(this.V);this.f=0;this.c=0;this.k={...CLI[0]};this.mov=[];this.ray=0;this.t=0;this.tr=9;this.nivel=2}
 async carga(){const{GL,imagen,U:R}=this.K,dat=await fetch(R('calle.json')).then(r=>r.json()),N=['lad','cla','yeso','asf','ver','bit','tr1','tr2','obj','tro'],[g,l,h0,h1,...t]=await Promise.all([GL.loadAsync(R('calle.glb')),imagen(R('calle-l'+(this.K.NV()<1?'b':'')+'.webp')),imagen(R('calle-ho0.webp')),imagen(R('calle-ho1.webp')),...N.map(n=>imagen(R(`calle-${n}.webp`),1))]),X=Object.fromEntries(N.map((n,i)=>[n,t[i]]));this.dat=dat;
  l.colorSpace=T.NoColorSpace;l.format=T.RedFormat;l.generateMipmaps=false;l.minFilter=T.LinearFilter;l.anisotropy=1;l.needsUpdate=true;U.uL.value=l;const A={};this.zonas=[];
  for(const o of[...g.scene.children]){const n=o.name,t1=/^z_(tr[12]|[a-z]+)/.exec(n),q=t1?t1[1]:n.slice(2);if(n[0]==='a'){A[q]=o;continue}
   if(n[0]==='p')o.material=mat({PLANO:1,CONUV:1,...(q==='asf'?{ASFALTO:1}:q==='ver'?{VEREDA:1}:{})},F.plano,{map:{value:X[q]}});else o.material=q==='lejos'?mat({CONUV:1},F.lejos):q==='vid'?mat({CONUV:1,LUZV:1},F.vid):q==='auto'?mat({LUZV:1},F[q]):q==='liso'?mat({LUZV:1,LISA:1},F[q]):mat({CONUV:1,LUZV:1,LISA:1},F.pieza,{map:{value:X[q]}});
   if(q==='liso')o.material.side=T.DoubleSide;o.userData.radio=q==='lejos'?900:q==='vid'?40:/^(obj|liso|auto|tr)/.test(q)?50:n[0]==='p'?100:60;o.updateMatrixWorld();o.userData.caja=new T.Box3().setFromObject(o);this.zonas.push(o);this.V.add(o)}
  for(const k of[0,1])for(const L of'tl'){const I=dat.ar.filter(a=>a[2]===k&&(this.K.NV()>0&&Math.hypot(a[0]+2,a[1]-2)<34)===(L==='t'));if(!I.length)continue;for(const p of'bl'){const o=A[L+k+p];o.updateMatrix();const s=o.geometry,q=new T.BufferGeometry,P=s.attributes.position,a=new Float32Array(P.count*3),v=new V3;for(let i=0;i<P.count;i++)v.fromBufferAttribute(P,i).applyMatrix4(o.matrix).toArray(a,i*3);q.setAttribute('position',new T.BufferAttribute(a,3));q.setAttribute('normal',s.attributes.normal);q.setAttribute('uv',s.attributes.uv);q.setIndex(s.index);q.setAttribute('aL',new T.InstancedBufferAttribute(new Float32Array(I.flatMap(a=>a.slice(5,8))),3));q.setAttribute('aH',new T.InstancedBufferAttribute(new Float32Array(I.flatMap(a=>a.slice(8,11))),3));
    const m=new T.InstancedMesh(q,new T.ShaderMaterial({uniforms:{...U,map:{value:p==='l'?[h0,h1][k]:X.tro}},defines:p==='l'?{HOJA:1}:{},vertexShader:'uniform vec3 uCi,uSo,uMs,uDs,uFa;uniform float uT,uVi,uFl;'+ARV,fragmentShader:COM+ARF,side:p==='l'?T.DoubleSide:T.FrontSide,alphaToCoverage:p==='l'}),I.length),M=new T.Matrix4,Q=new T.Quaternion;I.forEach((a,i)=>m.setMatrixAt(i,M.compose(new V3(a[0],dat.su-.05,a[1]),Q.setFromAxisAngle(new V3(0,1,0),a[4]),new V3(a[3],a[3],a[3]))));m.frustumCulled=false;m.userData.radio=p==='l'?45:46;this.V.add(m)}}
  const c=this.cie=new T.Mesh(new T.SphereGeometry(400,32,20),new T.ShaderMaterial({uniforms:U,side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}',fragmentShader:COM+'varying vec3 vP;void main(){gl_FragColor=sale(cielo(normalize(vP)));\n#include <colorspace_fragment>\n}'}));c.frustumCulled=false;c.userData.radio=2000;this.V.add(c);
  // nuestro propio edificio: solo se dibuja en los reflejos
  const b=this.nos=new T.Mesh(new T.PlaneGeometry(80,16),new T.ShaderMaterial({uniforms:{...U,map:{value:X.lad}},vertexShader:LLV,fragmentShader:COM+'varying vec3 vP;varying vec2 vU;uniform sampler2D map;void main(){vec2 g=vec2(vU.x*26.,vU.y*5.2);vec2 f=fract(g);float w=step(.3,f.x)*step(f.x,.7)*step(.25,f.y)*step(f.y,.78);vec3 c=texture2D(map,vP.zy/1.95).rgb*(uCi*.45+uSo*max(0.,-uDs.x)*.8+uFa*.25);c=mix(c,vec3(.03)+step(az(floor(g)),uNo)*vec3(.9,.6,.3)*min(1.,uNo*2.6),w);gl_FragColor=vec4(c,1.);}'}));b.rotation.y=-Math.PI/2;b.position.set(-2.26,1.4,0);b.visible=false;this.G.add(b);
  this.gotas=[[1.2,1.4,1.12,.92],[6.55,1.6,1.16,.86]].map(([z,y,w,h])=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.ShaderMaterial({uniforms:{...U,uS:{value:new T.Vector2(w,h)}},transparent:true,depthWrite:false,vertexShader:LLV,fragmentShader:COM+GOF}));m.rotation.y=Math.PI/2;m.position.set(-2.215,y,z);tuerce(m.position);m.renderOrder=1;this.G.add(m);return m});
  {const m=new T.Mesh(new T.PlaneGeometry(.05,1.1),new T.MeshBasicMaterial({color:'#4a4a4c'}));m.rotation.y=Math.PI/2;m.position.set(-2.225,1.4,1.2);m.userData.radio=1;this.G.add(m);this.junta=m}// junta del medio de la ventana
  this.lluvia=[[-3.1,1.7],[-6,1.],[-13,.55]].map(([x,k],i)=>{const m=new T.Mesh(new T.PlaneGeometry(130,40),new T.ShaderMaterial({uniforms:{...U,uK:{value:k}},transparent:true,depthWrite:false,vertexShader:LLV,fragmentShader:COM+LLF}));m.rotation.y=Math.PI/2;m.position.set(x,4,3);m.renderOrder=-i;this.G.add(m);return m});
  this.post=[[1.2,1.5,2.3,2.1],[6.55,1.5,2.3,2.1]].map(([z,y,w,h])=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.ShaderMaterial({uniforms:{uA:{value:null},uO:{value:new V3(-1.75,1.5,z)},uFl:U.uFl},vertexShader:POV,fragmentShader:POF,depthWrite:false}));m.rotation.y=Math.PI/2;m.position.set(-2.262,y,z);m.userData.radio=100;m.visible=false;this.G.add(m);return m});this.fot=Object.values(X).concat(l,h0,h1);
  const rt=this.rt=new T.WebGLCubeRenderTarget(this.K.NV()<1?64:192,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,type:T.HalfFloatType});this.cub=new T.CubeCamera(.2,900,rt);this.cub.position.set(-17,-3.2,3.5);
  return this}
 // f: 0 mañana, 1 tarde, 2 atardecer, 3 noche. c: clima. ya: sin transición
 async pon(f,c,ya){const{imagen,U:R}=this.K,tk=this.tk=(this.tk||0)+1,[a,b]=await Promise.all([imagen(R(`cielo-${f}.webp`)),imagen(R(`cielo-${c>1?'t':'n'}.webp`))]);if(tk!==this.tk)return;for(const t of[a,b])if(t.generateMipmaps){t.generateMipmaps=false;t.minFilter=T.LinearFilter;t.wrapS=T.RepeatWrapping;t.needsUpdate=true}
  U.uC0.value=a;U.uC1.value=b;const ra=this.rapida=!this.entera;ya=ya||ra||f!==this.f||!this.listo;this.f=f;this.c=c;if(ya)Object.assign(this.k,CLI[c]);this.listo=1;this.mezcla();this.sucio=1;this.nueva=ra;if(!ra)this.muestra(0)}
 // v: 1 las imágenes, 0 la calle entera
 muestra(v){this.V.visible=!v;for(const m of this.post){m.visible=!!v;if(!v&&m.userData.rt){m.userData.rt.dispose();m.userData.rt=null}}this.G.children.forEach(o=>{if(o.userData.astro)o.visible=!v})}
 mezcla(){const k=this.k,f=this.f,c=C(...CIE[f]),l=.21*c.r+.72*c.g+.07*c.b,g=C(l*.97,l,l*1.05);U.uCi.value.copy(c.lerp(g,k.gris)).multiplyScalar(KC[f]*k.cie);U.uSo.value.setRGB(...SOLC[f]).multiplyScalar(KS[f]*k.sol);U.uMs.value.set(+(f===0),+(f===1),+(f===2));U.uDs.value.set(...this.K.DSOL[f]).normalize();
  const fa=Math.max(FAR[f],f<3?k.far:1);U.uFa.value.setRGB(...LUZF).multiplyScalar(fa*(f===3?1:.8));U.uNo.value=Math.max(VEN[f],k.far*.42);U.uMo.value=k.moj;U.uLl.value=k.llu;U.uNi.value=k.nie*(f===3?.8:1);U.uNb.value=k.nub;U.uNc.value=+(f===3);U.uVi.value=k.llu;U.uTi.value.setRGB(...[[1,1,1],[1.02,.98,.95],[1.05,.92,.88],[.16,.23,.46]][f]).multiplyScalar(1);const n=LUM[f]*mez(1.15,.62,k.llu)*k.cie*1.35;U.uTn.value.setRGB(...[[.97,1,1.05],[1,1,1.02],[1.05,.93,.95],[.75,.9,1.35]][f]).multiplyScalar(n);U.uTo.value=this.K.post()?1.25:1;
  const on=k.llu>.01;for(const m of this.lluvia)m.visible=on;for(const m of this.gotas)m.visible=k.moj>.01;this.interior=k.pie;this.solK=k.sol}
 // deja solo las zonas que se alcanzan a ver desde p a través de las ventanas L = [Box3]
 recorta(p,L){if(this.rapida)return;const F=L.map(b=>{if(p.x-b.max.x<.5)return null;const x=b.max.x,q=[[b.min.y,b.min.z],[b.min.y,b.max.z],[b.max.y,b.max.z],[b.max.y,b.min.z]].map(([y,z])=>new V3(x,y,z)),m=b.getCenter(new V3);return q.map((a,i)=>{const e=new T.Plane().setFromCoplanarPoints(p,a,q[(i+1)%4]);return e.distanceToPoint(m)<0?e.negate():e})});const v=new V3,ve=(c,P)=>P.every(e=>{v.set(e.normal.x>0?c.max.x:c.min.x,e.normal.y>0?c.max.y:c.min.y,e.normal.z>0?c.max.z:c.min.z);return e.distanceToPoint(v)>=0});for(const o of this.zonas)o.visible=F.some(P=>!P||ve(o.userData.caja,P))}
 // reflejos: se rehacen solo cuando cambió algo
 refleja(R){if(!this.sucio||!this.listo)return;this.sucio=0;this.V.visible=true;this.post.forEach(m=>m.visible=false);const p=this.G.parent,v=[...this.lluvia,...this.gotas].map(m=>[m,m.visible]);v.forEach(([m])=>m.visible=false);this.nos.visible=true;const s=new T.Scene,to=U.uTo.value,mo=U.uMo.value,ni=U.uNi.value;s.add(this.G);for(const o of this.zonas)o.visible=true;const g=this.G.visible;this.G.visible=true;U.uTo.value=6;U.uCu.value=null;const a=[];this.G.traverse(o=>{if(o.userData.astro){a.push([o,o.visible]);o.visible=false}});const au=R.shadowMap.autoUpdate,nu=R.shadowMap.needsUpdate;R.shadowMap.needsUpdate=false;this.cub.update(R,s);R.shadowMap.autoUpdate=au;R.shadowMap.needsUpdate=nu;U.uTo.value=to;U.uCu.value=this.rt.texture;a.forEach(([o,q])=>o.visible=q);v.forEach(([m,q])=>m.visible=q);this.nos.visible=false;this.G.visible=g;if(p)p.add(this.G);if(this.nueva){this.nueva=0;this.retrata(R)}}
 // toma las imágenes de la vista rápida: cuatro caras (frente, lados y abajo) por ventana, con bordes suaves, en una sola textura
 retrata(R){const S=TAM[this.K.NV()],p=this.G.parent,v=[...this.lluvia,...this.gotas].map(m=>[m,m.visible]),s=new T.Scene,g=this.G.visible,tmp=new T.WebGLRenderTarget(S,S,{type:T.HalfFloatType,samples:4,generateMipmaps:false}),cam=new T.PerspectiveCamera(2*Math.atan(KP)*180/Math.PI,1,.2,900),co=this.co||(this.co=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{t:{value:null}},vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:COF,depthTest:false,depthWrite:false,blending:T.NoBlending}))),sc=new T.Scene,ac=R.autoClear,nu=R.shadowMap.needsUpdate,an=R.getRenderTarget();
  co.frustumCulled=false;sc.add(co);this.muestra(0);this.junta.visible=false;for(const o of this.zonas)o.visible=true;this.post.forEach(m=>m.visible=false);v.forEach(([m])=>m.visible=false);this.G.visible=true;s.add(this.G);R.shadowMap.needsUpdate=false;co.material.uniforms.t.value=tmp.texture;
  for(const m of this.post){const a=m.userData.rt=new T.WebGLRenderTarget(S*2,S*2,{depthBuffer:false,generateMipmaps:false});m.material.uniforms.uA.value=a.texture;cam.position.copy(m.material.uniforms.uO.value);CARAS.forEach((c,i)=>{cam.up.set(c[3],c[4],c[5]);cam.lookAt(cam.position.x+c[0],cam.position.y+c[1],cam.position.z+c[2]);R.autoClear=true;R.setRenderTarget(tmp);R.render(s,cam);const x=[0,1,0,1][i]*S,y=[0,0,1,1][i]*S;a.viewport.set(x,y,S,S);R.autoClear=false;R.setRenderTarget(a);R.render(sc,co.cam||(co.cam=new T.Camera))})}
  R.autoClear=ac;R.setRenderTarget(an);R.shadowMap.needsUpdate=nu;tmp.dispose();v.forEach(([m,q])=>m.visible=q);this.muestra(1);this.junta.visible=true;this.G.visible=g;if(p)p.add(this.G);/* las fotos y las mallas ya no hacen falta en el chip gráfico hasta la próxima hora */for(const t of this.fot)t.dispose();this.V.traverse(o=>o.geometry?.dispose())}
 paso(dt,t,quieto){U.uT.value=quieto?3:t%600;if(!this.listo)return 0;const a=CLI[this.c],k=this.k;let m=0;for(const n in a){const d=a[n]-k[n];if(Math.abs(d)>1e-5){m=1;k[n]=Math.abs(d)<.002*(n==='nie'?.01:1)?a[n]:k[n]+d*Math.min(1,dt*.6)}}
  if(m){this.mezcla();if((this.tm=(this.tm||0)+dt)>1.2){this.tm=0;this.sucio=1}if(k.nie===a.nie&&k.llu===a.llu&&k.nub===a.nub)this.sucio=1}
  // relámpagos: dos o tres destellos y el trueno llega después
  let r=0;if(this.c===3&&k.llu>.8){if((this.tr-=dt)<0){this.tr=9+Math.random()*16;this.ra=0;this.fz=.5+Math.random()*.5;this.K.trueno?.(this.fz,(1-this.fz)*5+.35)}}if(this.ra!==undefined){this.ra+=dt;const x=this.ra;r=x>.9?0:this.fz*(Math.exp(-x*16)+(x>.14?Math.exp(-(x-.14)*9)*.8:0)+(x>.42?Math.exp(-(x-.42)*7)*.5:0));if(x>.9)this.ra=undefined;if(quieto)r*=.15}U.uFl.value=r*(this.f===3?.55:.9);this.rayo=r;return m||r>0||this.ra!==undefined}
}
