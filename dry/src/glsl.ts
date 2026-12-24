/* Shared shader code. Still light is baked; lamps that change, the head torch with its shadow, fog and moon shafts are added here. Everything is written as linear light, post.ts turns it into a picture. */
export const COMMON = /* glsl */ `
precision highp float; precision highp sampler2D;
uniform vec3 uCam,uLp,uLd,uEp; uniform float uT,uLi,uEi,uClip,uLinear; uniform vec4 uBig; uniform vec4 uPt[6]; uniform vec3 uPc[6]; uniform vec3 uHole[8]; uniform sampler2D uNz,uAmb,uSh; uniform mat4 uShM;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec4 fin(vec3 c,float a){ return vec4(min(c,vec3(6.)),a); }
// height of the water: a slow swell plus the big wave that crosses the hall
float front(vec2 p){ float a=dot(p,vec2(-uBig.y,uBig.x)); return dot(p,uBig.xy)-uBig.z+.55*sin(a*.21+uT*.35)+.30*sin(a*.53-uT*.8); }
float bigw(vec2 p){ if(uBig.w<=0.) return 0.; float d=front(p); float s=d>0.?1.05:5.5; return uBig.w*(exp(-d*d/(2.*s*s))-.32*exp(-(d-6.)*(d-6.)/14.)); }
float swell(vec2 p){ float t=uT; return .075*sin(dot(p,vec2(.31,.17))+t*.9)+.055*sin(dot(p,vec2(-.22,.43))+t*1.15)+.034*sin(dot(p,vec2(.71,-.38))+t*1.6)+.018*sin(dot(p,vec2(-.95,-.62))+t*2.1)+bigw(p); }
vec3 amb(vec2 p){ vec3 a=texture2D(uAmb,p/144.+.5).rgb; return a*a*a*1.2; }
// what a wet surface mirrors: the holes in the ceiling and the grey of the hall
vec3 env(vec3 p,vec3 r,float ro){ vec3 c=amb(p.xz)*.35+vec3(.0012,.0017,.0018); if(r.y<.04) return c; vec2 q=p.xz+r.xz*(22.-p.y)/r.y; float k=ro*(22.-p.y)*1.4+.15; for(int i=0;i<8;i++){ vec2 d=uHole[i].z-abs(q-uHole[i].xy); c+=vec3(.42,.60,.72)*smoothstep(-k,k,d.x)*smoothstep(-k,k,d.y)*.55; } return c; }
// moonlight standing in the damp air under every hole, and the grey of distance
vec3 air(vec3 c,vec3 p){ vec3 d=p-uCam; float L=length(d); d/=L; vec3 f=vec3(.0034,.0046,.0050); float k=1.-exp(-L*.020-max(0.,L-26.)*.010); c=c*(1.-k)+f*k; vec3 s=vec3(0.);
#ifdef LOW
 for(int i=0;i<4;i++){
#else
 for(int i=0;i<8;i++){
#endif
 vec3 h=uHole[i]; vec2 lo=(h.xy-h.z-uCam.xz)/d.xz,hi=(h.xy+h.z-uCam.xz)/d.xz; vec2 a=min(lo,hi),b=max(lo,hi); float n=max(max(a.x,a.y),0.),x=min(min(b.x,b.y),L); if(x>n){ float y=uCam.y+d.y*(n+x)*.5; vec2 q=uCam.xz+d.xz*(n+x)*.5-h.xy; float e=1.-.6*dot(q,q)/(h.z*h.z*2.); s+=vec3(.0017,.0023,.0026)*(x-n)*e*exp(-n*.014)*smoothstep(-2.,20.,y)*(.45+1.1*texture2D(uNz,vec2(dot(q,vec2(.05,.03))+uT*.004,y*.010)).r); } }
 // dust in the beam of the torch
 vec3 o=uCam-uLp; float b=dot(d,uLd),e=dot(d,o),g=dot(uLd,o),t=clamp((b*g-e)/max(1.-b*b,.02),0.,L); vec3 q=o+d*t; float z=dot(q,uLd),r=length(q-uLd*z); s+=vec3(.0030,.0032,.0032)*uLi*smoothstep(0.,1.2,z)*exp(-z*.16)*smoothstep(.42*z+.12,.05,r)/max(sqrt(1.-b*b),.25)*.45; return c+s; }
vec3 deep(){ return vec3(.0008,.0016,.0015); }
vec3 wet(vec3 c,vec3 p,float lv){ float q=p.y-lv; if(q>=0.) return c; float up=max(uCam.y-lv,.05),l=distance(uCam,p)*(-q)/(up-q); vec3 t=exp(-l*vec3(1.15,.72,.70)); return c*t+deep()*(1.-t); }
float shade(vec3 p,vec3 n){
#ifdef LOW
 return 1.;
#else
 vec4 q=uShM*vec4(p+n*.03,1.); if(q.w<.05) return 1.; vec3 s=q.xyz/q.w; if(s.x<.0||s.x>1.||s.y<.0||s.y>1.) return 1.; float r=0.,a=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))*6.28; mat2 m=mat2(cos(a),sin(a),-sin(a),cos(a))*.0021; vec2 k[5]; k[0]=vec2(0.); k[1]=vec2(.9,.2); k[2]=vec2(-.4,.8); k[3]=vec2(-.7,-.6); k[4]=vec2(.5,-.9); for(int i=0;i<5;i++) r+=step(s.z-.00022,texture2D(uSh,s.xy+m*k[i]).r); return r*.2;
#endif
}
// light that moves or changes. returns diffuse, adds shine (GGX, ro is roughness) to s
float ggx(float nh,float a2){ float q=nh*nh*(a2-1.)+1.; return min(a2/(4.*q*q),60.); }
vec3 dyn(vec3 p,vec3 n,vec3 V,float ro,float f0,inout vec3 s){ vec3 r=vec3(0.); float a2=ro*ro*ro*ro+1e-4; for(int i=0;i<6;i++){ vec3 d=uPt[i].xyz-p; float l2=dot(d,d),R=uPt[i].w; if(l2>R*R) continue; float l=sqrt(l2); d/=l; float w=1.-l/R; vec3 c=uPc[i]*w*w/(1.+l2*.18)*max(dot(n,d),0.); r+=c; vec3 h=normalize(d+V); s+=c*ggx(max(dot(n,h),0.),a2)*(f0+(1.-f0)*pow(1.-max(dot(V,h),0.),5.)); }
 vec3 d=p-uLp; float l=length(d)+.001; d/=l; float k=dot(d,uLd),sp=smoothstep(.79,.965,k)*(.62+.5*smoothstep(.95,.998,k))*(.93+.07*sin(k*210.))+smoothstep(.3,1.,k)*.05; vec3 c=vec3(.90,.90,.84)*uLi*sp/(1.+l*l*.030); if(k>.5) c*=shade(p,n); c*=max(dot(n,-d),0.); r+=c; vec3 h=normalize(V-d); s+=c*ggx(max(dot(n,h),0.),a2)*(f0+(1.-f0)*pow(1.-max(dot(V,h),0.),5.)); r+=vec3(1.,.95,.85)*.020*uLi/(1.+l*l*.9); return r; }
`;
export const STONE = /* glsl */ `
uniform sampler2D uCt,uCc,uTt,uTc,uRt,uRc;
// ed: place inside the face in metres and its size, for worn edges. A, B: directions of the face
vec3 stone(vec3 p,vec3 n,int m,vec2 uv,vec3 E,float lv,vec4 ed,vec3 A,vec3 B){
  vec3 V=normalize(uCam-p); bool fl=abs(n.y)>.5; vec3 T=fl?vec3(1,0,0):vec3(n.z,0,-n.x),Bt=fl?vec3(0,0,1):vec3(0,1,0);
  if(uLinear>.5){ vec3 q=vec3(0.); vec3 a0=(m==4?vec3(.09,.055,.035):m==1?vec3(.13,.14,.125):vec3(.17,.17,.155))*(1.-.7*(1.-smoothstep(0.,1.2,p.y))); return air(a0*(E+dyn(p,n,V,.6,.04,q))+q,p); }
  float dist=distance(uCam,p),hh=p.y-lv,near=1./(1.+dist*.10); float S=m==1?1.2:m==4?1.6:2.4; vec2 q=uv/S; vec3 tv=vec3(dot(V,T),dot(V,Bt),max(dot(V,n),.25)); vec4 a=texture2D(uNz,uv*.093),b=texture2D(uNz,uv*.47+.3);
  float hg; if(m==1) hg=texture2D(uTt,q).b; else if(m==4) hg=texture2D(uRt,q).b; else hg=texture2D(uCt,q).b; q-=tv.xy/tv.z*(.60-hg)*(m==1?.020:.030)/S*near*2.;
  vec3 t,al; float ro,ft=1.; if(m==1){ t=texture2D(uTt,q).rgb; al=texture2D(uTc,q).rgb; } else if(m==4){ t=texture2D(uRt,q).rgb; al=texture2D(uRc,q).rgb; } else { t=texture2D(uCt,q).rgb; al=texture2D(uCc,q).rgb; vec2 q2=vec2(q.y,-q.x)*.31+.37; vec3 t2=texture2D(uCt,q2).rgb; vec3 c2=texture2D(uCc,q2).rgb; al*=.45+c2.g*1.25; t.rg+=(t2.rg-.5)*.7; ft=.9; }
  al*=al; vec3 dt=texture2D(uCt,uv*1.3).rgb; vec2 gr=(t.rg-.5)*2.*ft+(dt.rg-.5)*1.1*near+(a.gb-.5)*.35; al*=.72+.5*a.r; ro=m==1?.34+.4*(1.-smoothstep(.48,.62,t.b)):m==4?.62+.2*b.r:.80;
  if((m==0||m==3)&&!fl){ float y=uv.y/.62,f=abs(fract(y)-.5)*.62,w=fwidth(uv.y); float s=(1.-smoothstep(.004,.012+w,.31-f))/(1.+w*30.); al*=1.-.5*s; gr.y+=s*sign(fract(y)-.5)*.5; al*=.84+.26*h21(vec2(floor(y),floor(uv.x/3.1+h21(vec2(floor(y),2.))*3.))); }
  // edges are knocked off and dirty
  float big=max(ed.z,ed.w); if(big<40.){ vec2 e=min(ed.xy,ed.zw-ed.xy); float w=.010+.050*smoothstep(.45,.75,b.r)*step(.0,1.); float ex=1.-smoothstep(0.,w,e.x),ey=1.-smoothstep(0.,w,e.y); vec3 bend=A*(ed.x<ed.z*.5?-1.:1.)*ex+B*(ed.y<ed.w*.5?-1.:1.)*ey; n=normalize(n+bend*.75*near*2.); float k=max(ex,ey); al=mix(al,al*.55+vec3(.030,.028,.024),k*.7); ro=mix(ro,.85,k); gr*=1.-.3*k; }
  // leaks, slime at the water line, everything near the water is wet
  if(!fl){ float s=texture2D(uNz,vec2(uv.x*.22,uv.y*.012+.2)).r,s2=texture2D(uNz,vec2(uv.x*.9,uv.y*.03)).r; float k=smoothstep(.46,.68,s*.65+s2*.35); al*=1.-.60*k; ro-=.36*k; }
  float line=1.-smoothstep(.0,1.0,hh+(b.r-.5)*.9); al=mix(al,vec3(.012,.016,.009)*(.5+b.r),line*.80); float wt=1.-smoothstep(.15,2.1,hh+(a.r-.5)*1.5+(b.r-.5)*.8); float pud=0.; if(fl&&n.y>0.){ float z=texture2D(uNz,uv*.16+.6).r*.65+b.r*.20+(.62-t.b)*.7; pud=smoothstep(.50,.60,z+.10*wt); wt=max(wt*.8,max(pud,smoothstep(.36,.55,z)*.8)); }
  al*=1.-.50*wt; ro=mix(ro,.24,wt*.75); ro=mix(ro,.05,pud); gr*=1.-.35*wt; gr=mix(gr,(texture2D(uNz,uv*.8+uT*.02).gb-.5)*.05,pud); ro=clamp(ro+.12*(1.-near),.05,1.);
  vec3 N=normalize(n-T*gr.x*.85-Bt*gr.y*.85); if(dot(N,V)<.02) N=normalize(N+V*(.02-dot(N,V))); float cav=mix(1.,smoothstep(.25,.58,t.b),.55); vec3 s=vec3(0.); vec3 L=E*cav*(1.+.9*dot(N-n,vec3(.2,1.,.1)))+dyn(p,N,V,ro,.04,s)*(.6+.4*cav); float fr=.04+.96*pow(1.-max(dot(N,V),0.),5.)*(1.-ro*.8); vec3 R=reflect(-V,N); vec3 col=al*L+s+fr*env(p,R,ro)*(1.-ro*.75)*mix(1.,min(1.,dot(E,vec3(20.))+.25),.6); return air(wet(col,p,lv),p);
}
`;
/** dead or living skin, cloth and paint. al colour, ro roughness */
export const FLESH = /* glsl */ `
vec3 flesh(vec3 p,vec3 n,vec3 al,float ro,float sss,vec3 E,float lv,vec2 uv,float bump,float ao){ vec3 V=normalize(uCam-p); vec4 a=texture2D(uNz,uv*.35),b=texture2D(uNz,uv*1.7),c=texture2D(uNz,uv*5.3); vec3 bp=vec3(a.g+b.g+c.g-1.5,a.b+b.b+c.b-1.5,b.g-b.b+c.g-c.b); vec3 N=normalize(n+bp*bump); if(dot(N,V)<.02) N=normalize(N+V*(.02-dot(N,V))); al*=.7+.6*a.r; ro=clamp(ro+(b.r-.5)*.35,.08,1.); float w=1.-smoothstep(-.1,.9,p.y-lv+(a.r-.5)*.6); ro=mix(ro,.16,w*.8); al*=1.-.35*w;
  vec3 s=vec3(0.),L=E*(.72+.45*N.y+.15*bp.x)*ao+dyn(p,N,V,ro,.04,s); if(sss>0.){ vec3 d=normalize(uLp-p); float nl=dot(n,d),sp=smoothstep(.79,.97,-dot(d,uLd)),l2=dot(uLp-p,uLp-p); L+=vec3(.30,.10,.07)*sss*uLi*sp*(smoothstep(-.45,.25,nl)-smoothstep(.0,.8,nl))/(1.+l2*.03); }
  float fr=.04+.96*pow(1.-max(dot(N,V),0.),5.)*(1.-ro*.7); vec3 col=al*L+s*ao+fr*env(p,reflect(-V,N),ro)*(1.-ro*.6)*ao*.8; return air(wet(col,p,lv),p); }
`;
