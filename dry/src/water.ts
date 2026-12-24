import * as T from 'three';
import { COMMON } from './glsl';
import { HALF, low, U } from './world';
/** Dark water with a real relief: swell and the big wave move the mesh, ripples bend a live mirror of the hall, foam gathers at the walls and behind the creature. */
export class Water {
  mesh: T.Mesh; rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType }); cam = new T.PerspectiveCamera(); mat: T.ShaderMaterial; rings = Array.from({ length: 8 }, () => new T.Vector4(0, 0, -99, 0)); wake = Array.from({ length: 10 }, () => new T.Vector4(0, 0, 0, 0)); ri = 0;
  constructor(seg: number, public on: boolean) {
    this.mat = new T.ShaderMaterial({ transparent: true, depthWrite: true, uniforms: { ...U, uRefl: { value: this.rt.texture }, uM: { value: new T.Matrix4() }, uR: { value: this.rings }, uWk: { value: this.wake }, uMir: { value: on ? 1 : 0 } },
      vertexShader: `${low}
#define VTX
${COMMON} uniform mat4 uM; varying vec3 vP; varying vec4 vS; varying vec3 vG; void main(){ vec4 w=modelMatrix*vec4(position,1.); vS=uM*vec4(w.x,0.,w.z,1.); vec2 e=vec2(.35,0.); float h0=swell(w.xz); vG=vec3(h0,(swell(w.xz+e.xy)-h0)/.35,(swell(w.xz+e.yx)-h0)/.35); w.y=h0; vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `${low}${COMMON} uniform sampler2D uRefl,uWn,uDt; uniform vec4 uR[8],uWk[10]; uniform float uMir; varying vec3 vP; varying vec4 vS; varying vec3 vG;
      void main(){ vec2 p=vP.xz; vec3 V=uCam-vP; float D=length(V); V/=D; float h0=vG.x; vec2 g=vG.yz;
      vec4 a=texture2D(uWn,p*.055+uT*vec2(.010,.006)),b=texture2D(uWn,vec2(p.y,-p.x)*.13+uT*vec2(-.017,.011)),c=texture2D(uWn,p*.41+uT*vec2(.05,-.032)); float n1=1./(1.+D*.012),n2=1./(1.+D*.05); g+=(a.rg-.5)*.34*n1+(b.rg-.5)*.36*n1+(c.rg-.5)*.34*n2; float rough=(a.b+b.b*.6)*.6;
      float fo=0.; for(int i=0;i<8;i++){ float t=uT-uR[i].z; if(t<0.||t>4.) continue; vec2 d=p-uR[i].xy; float r=length(d)+.001,q=r-t*2.1; if(abs(q)<1.4){ float w=uR[i].w*exp(-q*q*2.2)*(1.-t/4.)/(1.+r*.22); g+=d/r*cos(q*6.5)*w*.5; fo+=max(0.,w-.35)*exp(-t*1.6)*.8; } }
      for(int i=0;i<10;i++){ vec2 d=p-uWk[i].xy; float r=dot(d,d),R=uWk[i].z; if(r>R*R*5.) continue; float w=uWk[i].w*exp(-r/(R*R)); g+=(c.rg-.5)*w*1.6+d*w*.10; fo+=w*(.35+.9*c.b); }
      float edge=texture2D(uDt,p/144.+.5).r*2.2,pulse=.5+.5*sin(uT*1.3+a.b*6.+edge*3.); fo+=smoothstep(.55+.35*pulse,.0,edge+(b.b-.5)*.9)*(.30+.7*c.b)*.9; float bw=bigw(p); float dd=dot(p,uBig.xy)-uBig.z; float cr=bw/max(uBig.w,.01),al2=dot(p,vec2(-uBig.y,uBig.x)); float st=texture2D(uNz,vec2(al2*.35,dd*.09-uT*.5)).r,cl=texture2D(uNz,vec2(al2*.13,dd*.22+uT*.1)).r; if(uBig.w>0.) fo+=smoothstep(.80,1.,cr+(cl-.5)*.5)*smoothstep(-2.6,-.2,dd)*(.25+1.2*c.b)+smoothstep(.12,.6,cr)*step(0.,dd)*smoothstep(.56,.75,st)*.75+smoothstep(.25,.8,cr)*step(dd,0.)*smoothstep(.52,.7,cl*.6+c.b*.4)*.5+exp(-(dd-2.7)*(dd-2.7)*2.)*.30*smoothstep(.4,.7,c.b+cl*.3);
      fo=clamp(fo*smoothstep(.18,.75,texture2D(uNz,p*.9+uT*.03).r+fo*.55),0.,1.);
      vec3 N=normalize(vec3(-g.x,1.,-g.y)); float nv=max(dot(N,V),.03),f=.02+.98*pow(1.-nv,5.); f=min(f,.92); vec3 m; if(uMir>.5){ vec2 s=vS.xy/vS.w; vec2 k=vec2(g.x*.5,g.y)*(uCam.y+1.)*.055; vec2 v=normalize(uCam.xz-p); float along=dot(g,v),side=dot(g,vec2(-v.y,v.x)); s+=vec2(side*.085,-along*.20)/(1.+D*.012); m=texture2D(uRefl,clamp(s,.003,.997)).rgb*.55+texture2D(uRefl,clamp(s+vec2(0.,.022),.003,.997)).rgb*.27+texture2D(uRefl,clamp(s-vec2(0.,.020),.003,.997)).rgb*.18; } else m=vec3(.004,.0065,.007)+amb(p)*.12;
      vec3 A=amb(p),sp=vec3(0.),df=dyn(vP,N,V,1.,260.,sp); vec3 body=deep()+(A*.07+df*.035)*vec3(.30,.75,.72)*(1.+max(0.,h0)*2.2); vec3 col=m*f+body*(1.-f)+sp*1.2*(.3+f*3.); col=mix(col,(A*.9+df*.28+vec3(.0016))*vec3(.82,.90,.88),fo*.85); col=air(col,vP); float al=clamp(f+.38+fo+smoothstep(6.,40.,D)*.6,0.,1.); gl_FragColor=fin(col,al); }` });
    this.mesh = new T.Mesh(new T.PlaneGeometry(HALF * 2, HALF * 2, seg, seg).rotateX(-Math.PI / 2), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 5;
  }
  ring(x: number, z: number, s: number) { this.rings[this.ri++ % 8].set(x, z, U.uT.value, s); }
  size(w: number, h: number, k: number) { if (this.on) this.rt.setSize(Math.max(8, Math.round(w * k)), Math.max(8, Math.round(h * k))); }
  mirror(rd: T.WebGLRenderer, sc: T.Scene, cam: T.PerspectiveCamera) {
    if (!this.on) return; const p = cam.position, dir = cam.getWorldDirection(new T.Vector3()), up = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), c = this.cam; c.position.set(p.x, -p.y, p.z); c.up.set(up.x, -up.y, up.z); c.lookAt(p.x + dir.x, -p.y - dir.y, p.z + dir.z); c.projectionMatrix.copy(cam.projectionMatrix); c.updateMatrixWorld();
    (this.mat.uniforms.uM.value as T.Matrix4).set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); const cp = U.uCam.value.clone(); U.uCam.value.copy(c.position); this.mesh.visible = false; U.uClip.value = 1; U.uLinear.value = 1; rd.setRenderTarget(this.rt); rd.setClearColor(0x000000, 1); rd.clear(); rd.render(sc, c); rd.setRenderTarget(null); U.uClip.value = 0; U.uLinear.value = 0; this.mesh.visible = true; U.uCam.value.copy(cp);
  }
}
