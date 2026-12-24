/* Shared shader code. Everything is lit by the baked light; the water fog, caustics and the torch are added here. */
export const COMMON = /* glsl */ `
precision highp float;
uniform vec3 uCam; uniform float uT, uWater, uExp, uFlash, uClip, uLinear, uGrain, uWet; uniform vec3 uDir; uniform vec4 uWave; uniform vec3 uFogC;
uniform samplerCube uEnv; uniform vec3 uEnvP, uEnvA, uEnvB; uniform vec3 uGlow;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return vn(p)*.5+vn(p*2.03+7.)*.25+vn(p*4.1+3.)*.125; }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
vec4 fin(vec3 c,float a){ if(uLinear>.5) return vec4(min(c,vec3(60.)),1.); c=pow(aces(c*uExp),vec3(1./2.2)); c+=(h21(gl_FragCoord.xy+fract(uT)*61.)-.5)*uGrain; return vec4(c,a); }
vec2 h22(vec2 p){ return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
float cell(vec2 p,float t){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y),o=.5+.42*sin(t+6.283*h22(i+g)); float d=length(g+o-f); if(d<a){b=a;a=d;} else if(d<b) b=d; } return b-a; }
// bright net of light at the bottom of a pool, average about .2
float caus(vec2 p){ vec2 w=vec2(vn(p*1.3+uT*.25),vn(p*1.3+9.-uT*.22))*.55; 
#ifdef LOW
 float q=1.-smoothstep(0.,.26,cell(p*1.15+w,uT*.8)); return q*q;
#endif
 float a=cell(p*1.15+w,uT*.8),b=cell(p*1.9-w+4.,uT*1.05); a=1.-smoothstep(0.,.26,a); b=1.-smoothstep(0.,.3,b); return a*a*.55+b*b*.3+a*b*.5; }
vec2 wgrad(vec2 p){ vec2 g=vec2(0.); float t=uT; g+=vec2(.8,.6)*cos(dot(p,vec2(.8,.6))*1.7+t*1.1)*.022; g+=vec2(-.5,.86)*cos(dot(p,vec2(-.5,.86))*2.9+t*1.4)*.02; g+=vec2(.97,-.24)*cos(dot(p,vec2(.97,-.24))*5.3-t*1.9)*.014; vec2 e=vec2(.05,0); float n=vn(p*3.1+t*.35); g+=vec2(vn((p+e.xy)*3.1+t*.35)-n,vn((p+e.yx)*3.1+t*.35)-n)*.55; return g; }
vec3 env(vec3 p,vec3 r,float l){ vec3 a=(uEnvA-p)/r,b=(uEnvB-p)/r,m=max(a,b); float d=min(min(m.x,m.y),m.z); return textureLod(uEnv,p+r*max(d,0.)-uEnvP,l).rgb; }
// light travels through water: what is left of the colour and what the water adds
vec3 wet(vec3 c,vec3 p,vec3 amb){ float up=uCam.y-uWater,q=p.y-uWater,l=distance(uCam,p),f=(up<0.&&q<0.)?1.:(q<0.?q/(q-up):(up<0.?up/(up-q):0.)); l*=f; vec3 t=exp(-l*vec3(.42,.105,.088)); return c*t+vec3(.012,.115,.125)*amb*(1.-t); }
vec3 torch(vec3 p,vec3 n){ if(uFlash<=0.) return vec3(0.); vec3 d=p-uCam; float l=length(d); d/=l; float c=dot(d,uDir),s=smoothstep(.86,.975,c)*.8+smoothstep(.975,.995,c)*.5+smoothstep(.6,1.,c)*.05; return vec3(1.,.93,.8)*s*uFlash*max(.12,dot(n,-d))/(1.+l*l*.03); }
`;
export const TILE = /* glsl */ `
// ceramic tile: grout, rounded edges, every tile slightly tilted and tinted
void tile(int m,vec2 uv,out vec3 al,out vec3 nt,out float gl,out float gr){
  vec3 base=vec3(.80,.81,.79); float s=.2,w=.0032; gl=.92;
  if(m==1){base=vec3(.06,.27,.52);s=.1;w=.0024;} else if(m==2){base=vec3(.38,.70,.73);s=.2;} else if(m==4){base=vec3(.80,.60,.22);s=.15;} else if(m==7){base=vec3(.06,.23,.18);s=.15;} else if(m==6){base=vec3(.75);s=50.;gl=.6;} else if(m==8){base=vec3(.6,.05,.03);s=50.;}
  if(m==3){ float n=fbm(uv*1.4); al=vec3(.77,.76,.72)*(.9+.12*n); al*=1.-.35*smoothstep(.62,.8,fbm(uv*.55+3.)); nt=vec3((vn(uv*60.)-.5)*.05,(vn(uv*60.+9.)-.5)*.05,1.); gl=.0; gr=0.; return; }
  vec2 g=uv/s,id=floor(g),f=(fract(g)-.5)*s; vec2 d=s*.5-abs(f); float e=min(d.x,d.y),fw=length(fwidth(uv))*.7; float far=smoothstep(s*.25,s*.9,fw);
  gr=(1.-smoothstep(w-fw*.5,w+fw+.0006,e))*(1.-far)+far*(4.*w/s); float h=h21(id+float(m)*17.),h2=h21(id*1.7+4.);
  al=base*(.93+.11*h); al=mix(al,al*vec3(.93,.97,1.02),h2*.6); float dirt=uClip>.5?.3:smoothstep(.55,.85,fbm(uv*.8)); vec3 gc=mix(vec3(.42,.41,.37),vec3(.20,.19,.15),dirt); if(m==7||m==1) gc*=.5; al=mix(al*(1.-.10*dirt),gc,gr); gl*=1.-gr;
  vec2 tl=(vec2(h,h2)-.5)*.022*(1.-far); float r=.007; vec2 b=sign(f)*smoothstep(vec2(r),vec2(0.),d)*.55*(1.-smoothstep(.002,.012,fw)); nt=normalize(vec3(tl+b*(1.-gr),1.));
}
`;
export const LIT = /* glsl */ `
vec2 cuv(vec3 p,vec3 n){ return abs(n.y)>.5?p.xz:vec2(abs(n.x)>.5?p.z:p.x,p.y*.7+uT*.03)+n.xz*3.; }
vec3 shade(vec3 p,vec3 n,int m,vec2 uv,vec3 E,float dyn){
  vec3 V=normalize(uCam-p); float under=step(p.y,uWater); vec2 u2=uv;
  if(under>.5&&uCam.y>uWater){ vec3 x=uCam+(p-uCam)*((uCam.y-uWater)/(uCam.y-p.y)); vec2 g=wgrad(x.xz)*(uWater-p.y)*.32; u2+=abs(n.y)>.5?g:vec2(g.x+g.y,g.y); }
  vec3 al,nt; float gl,gr; tile(m,u2,al,nt,gl,gr); vec3 T=abs(n.y)>.5?vec3(1,0,0):vec3(n.z,0,-n.x),Bt=abs(n.y)>.5?vec3(0,0,1):vec3(0,1,0); vec3 N=normalize(T*nt.x+Bt*nt.y+n*nt.z);
  float pud=0.; if(n.y>.5&&under<.5&&m!=6&&uClip<.5){ pud=smoothstep(.40,.56,fbm(p.xz*.9+2.))*uWet; N=normalize(mix(N,n+vec3((vn(p.xz*9.+uT*.2)-.5)*.02,0,0),pud*.85)); al*=1.-.35*pud; gl=mix(gl,1.35,pud); }
  float line=smoothstep(.34,.0,abs(p.y-uWater-.04))*(1.-under); al*=1.-.18*line*step(abs(n.y),.5);
  E*=1.+.10*dot(N-n,vec3(.3,1.,.2));
  vec3 L=E; if(under>.5) L*=1.+1.9*(caus(cuv(p,n)*(abs(n.y)>.5?1.:1.6))-.2)*exp((p.y-uWater)*.12)*smoothstep(0.,.35,uWater-p.y); else { float hh=p.y-uWater; if(n.y<.5&&uClip<.5) L*=1.+.38*(caus(cuv(p,n)*.55)-.2)*exp(-hh*.16); }
  L+=torch(p,N); vec3 c=al*L;
  if(uLinear<.5||dyn>.5){ float fr=.04+.96*pow(1.-max(dot(N,V),0.),5.); fr*=gl*(under>.5?.12:1.); vec3 R=reflect(-V,N); float rough=mix(2.2,.6,clamp(pud,0.,1.)); vec3 e=env(p,R,rough); c+=e*fr*min(1.,dot(E,vec3(1.2))*1.3+.12); if(uFlash>0.){ float sp=pow(max(dot(R,normalize(uCam-p)),0.),180.); c+=torch(p,n)*sp*gl*.5; } }
  return wet(c,p,E*.5+uGlow);
}
`;
export const WVS = /* glsl */ `float crest(vec2 p){ if(uWave.x<=0.) return 0.; float s=0.; for(int i=0;i<4;i++){ float d=p.y-(uWave.y+float(i)*uWave.z); s+=exp(-d*d*.9)*uWave.x*smoothstep(0.,3.,-(uWave.w-p.y))*1.; } return s; }`;
