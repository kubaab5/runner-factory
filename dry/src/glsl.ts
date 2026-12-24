/* Shared shader code. Still light is baked; lamps that change, the head torch, the eyes of the creature, fog and moon shafts are added here. */
export const COMMON = /* glsl */ `
precision highp float;
uniform vec3 uCam,uLp,uLd,uEp,uEd; uniform float uT,uExp,uLi,uEi,uClip,uLinear,uGrain; uniform vec4 uBig; uniform vec4 uPt[6]; uniform vec3 uPc[6]; uniform vec3 uHole[8]; uniform sampler2D uNz,uAmb;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
#ifndef VTX
vec4 fin(vec3 c,float a){ if(uLinear>.5) return vec4(min(c,vec3(30.)),1.); c*=uExp; float l=dot(c,vec3(.3,.6,.1)); c=mix(vec3(l),c,.82); c=pow(aces(c),vec3(1./2.2)); c+=(h21(gl_FragCoord.xy+fract(uT)*61.)-.5)*uGrain; return vec4(c,a); }
#endif
// height of the water: a slow swell plus the big wave that crosses the hall
float bigw(vec2 p){ if(uBig.w<=0.) return 0.; float d=dot(p,uBig.xy)-uBig.z; float s=d>0.?1.25:5.5; return uBig.w*(exp(-d*d/(2.*s*s))-.32*exp(-(d-6.)*(d-6.)/14.)); }
float swell(vec2 p){ float t=uT; return .095*sin(dot(p,vec2(.31,.17))+t*.9)+.070*sin(dot(p,vec2(-.22,.43))+t*1.15)+.042*sin(dot(p,vec2(.71,-.38))+t*1.6)+.024*sin(dot(p,vec2(-.95,-.62))+t*2.1)+bigw(p); }
// moonlight standing in the damp air under every hole, and the grey of distance
vec3 air(vec3 c,vec3 p){ vec3 d=p-uCam; float L=length(d); d/=L; vec3 f=vec3(.0042,.0068,.0076); float k=1.-exp(-L*.017); c=c*(1.-k)+f*k; vec3 s=vec3(0.);
#ifdef LOW
 for(int i=0;i<4;i++){
#else
 for(int i=0;i<8;i++){
#endif
 vec3 h=uHole[i]; vec2 lo=(h.xy-h.z-uCam.xz)/d.xz,hi=(h.xy+h.z-uCam.xz)/d.xz; vec2 a=min(lo,hi),b=max(lo,hi); float n=max(max(a.x,a.y),0.),x=min(min(b.x,b.y),L); if(x>n){ float y=uCam.y+d.y*(n+x)*.5; s+=vec3(.0021,.0031,.0036)*(x-n)*exp(-n*.012)*smoothstep(-2.,20.,y)*(.75+.5*texture2D(uNz,vec2((uCam.x+d.x*n)*.02+uT*.004,y*.013)).r); } }
 if(uEi>0.){ vec3 e=uEp-uCam; float m=clamp(dot(e,d),0.,L); float q=length(e-d*m); s+=vec3(1.,.42,.08)*uEi*.0011/(.25+q*q); } return c+s; }
vec3 deep(){ return vec3(.0016,.0042,.0044); }
vec3 wet(vec3 c,vec3 p,float lv){ float q=p.y-lv; if(q>=0.) return c; float up=max(uCam.y-lv,.05),l=distance(uCam,p)*(-q)/(up-q); vec3 t=exp(-l*vec3(.95,.52,.47)); return c*t+deep()*(1.-t); }
vec3 amb(vec2 p){ vec3 a=texture2D(uAmb,p/144.+.5).rgb; return a*a*a*1.2; }
// lights that move or change. returns diffuse, adds shine to s
vec3 dyn(vec3 p,vec3 n,vec3 V,float gl,float pw,inout vec3 s){ vec3 r=vec3(0.); for(int i=0;i<6;i++){ vec3 d=uPt[i].xyz-p; float l2=dot(d,d),R=uPt[i].w; if(l2>R*R) continue; float l=sqrt(l2); d/=l; float w=1.-l/R; vec3 c=uPc[i]*w*w/(1.+l2*.18); r+=c*max(dot(n,d),0.); s+=c*pow(max(dot(n,normalize(d+V)),0.),pw)*gl; }
 vec3 d=p-uLp; float l=length(d)+.001; d/=l; float k=dot(d,uLd),sp=smoothstep(.80,.97,k)*.75+smoothstep(.2,1.,k)*.10; vec3 c=vec3(.60,.62,.58)*uLi*sp/(1.+l*l*.028); r+=c*max(dot(n,-d),0.); s+=c*pow(max(dot(n,normalize(V-d)),0.),pw)*gl; r+=vec3(1.,.9,.76)*.035*uLi/(1.+l*l*.9);
 if(uEi>0.){ d=p-uEp; l=length(d)+.001; d/=l; k=smoothstep(.55,.95,dot(d,uEd))+.12; c=vec3(.95,.50,.16)*uEi*k/(1.+l*l*.02); r+=c*max(dot(n,-d),0.); s+=c*pow(max(dot(n,normalize(V-d)),0.),pw)*gl; } return r; }
`;
export const STONE = /* glsl */ `
vec3 stone(vec3 p,vec3 n,int m,vec2 uv,vec3 E,float lv){
  vec3 V=normalize(uCam-p),T=abs(n.y)>.5?vec3(1,0,0):vec3(n.z,0,-n.x),Bt=abs(n.y)>.5?vec3(0,0,1):vec3(0,1,0); if(uLinear>.5){ vec3 q=vec3(0.); vec3 a0=(m==4?vec3(.13,.08,.05):m==1?vec3(.17,.19,.17):vec3(.21,.215,.20))*(1.-.7*(1.-smoothstep(0.,1.2,p.y))); return air(a0*(E+dyn(p,n,V,.3,30.,q))+q*.3,p); } float dist=distance(uCam,p),hh=p.y-lv; bool flat_=abs(n.y)>.5;
  vec4 a=texture2D(uNz,uv*.11),b=texture2D(uNz,uv*.53+.3),c=texture2D(uNz,uv*2.3+.7); float g=a.r*.5+b.r*.32+c.r*.18; vec2 gr=(a.gb-.5)*.5+(b.gb-.5)*1.1+(c.gb-.5)*1.2/(1.+dist*.12); vec3 al; float gl=.10,pw=28.;
  al=(m==4?vec3(.20,.105,.055):m==3?vec3(.20,.21,.20):vec3(.265,.275,.255))*(.45+1.1*g);
  if(m==4){ float r=smoothstep(.45,.62,b.r); al=mix(vec3(.07,.075,.08),al,r); gl=.5*(1.-r)+.08; }
  if(m==0&&!flat_){ float y=uv.y/.62,f=abs(fract(y)-.5)*.62,aa=fwidth(uv.y); float s=(1.-smoothstep(.006,.012+aa,.31-f))/(1.+aa*30.); al*=1.-.55*s; al*=.90+.16*h21(vec2(floor(y),floor(uv.x/3.1+h21(vec2(floor(y),2.))*3.))); }
  if(m==1){ float S=.3; vec2 q=uv/S,id=floor(q),f=(fract(q)-.5)*S,d=S*.5-abs(f); float e=min(d.x,d.y),aa=length(fwidth(uv))*.7,far=smoothstep(.08,.25,aa),w=.005; float grt=(1.-smoothstep(w,w+aa+.002,e))*(1.-far)+far*.07,h=h21(id),lost=step(h21(id+7.),.055)*(1.-far);
    vec3 tl=mix(vec3(.15,.195,.185),vec3(.24,.255,.225),h)*(.55+.8*g); tl*=1.-.65*smoothstep(.5,.72,a.r); al=mix(tl,vec3(.055,.058,.05),max(grt,lost*.8)); vec2 bv=sign(f)*smoothstep(vec2(.012),vec2(0.),d)*.5*(1.-far); gr=gr*.35+bv*(1.-grt)+(vec2(h,h21(id+3.))-.5)*.10*(1.-far)+gr*lost; gl=.55*(1.-grt)*(1.-lost); pw=90.; }
  // leaks, slime at the water line, everything near the water is wet
  if(!flat_){ float s=texture2D(uNz,vec2(uv.x*.22,uv.y*.012+.2)).r,s2=texture2D(uNz,vec2(uv.x*.9,uv.y*.03)).r; float k=smoothstep(.50,.68,s*.65+s2*.35); al*=1.-.62*k; gl+=.22*k; }
  float line=1.-smoothstep(.0,1.15,hh+(b.r-.5)*.9); al=mix(al,vec3(.028,.042,.022)*(.6+b.r),line*.82); float wt=1.-smoothstep(.2,2.4,hh+(a.r-.5)*1.5); if(flat_) wt=max(wt,smoothstep(.45,.6,a.r)); al*=1.-.42*wt; gl=mix(gl,max(gl,.75),wt); pw=mix(pw,140.,wt); gr*=1.-.45*wt;
  vec3 N=normalize(n-T*gr.x*.42-Bt*gr.y*.42); vec3 s=vec3(0.); vec3 L=E*(1.+.8*dot(N-n,vec3(.2,1.,.1)))+dyn(p,N,V,gl,pw,s); float fr=.03+.6*pow(1.-max(dot(N,V),0.),5.); vec3 col=al*L+s*.35+gl*fr*(E*.9+vec3(.0025,.004,.0045))*1.3; return air(wet(col,p,lv),p);
}
`;
