import * as T from 'three';
import { COMMON, WVS } from './glsl';
import { U } from './world';
/** The water surface: a live mirror of the hall, bent by small waves; the colour of the depth is made by the tiles below. */
export class Water {
  mesh: T.Mesh; rt: T.WebGLRenderTarget; cam = new T.PerspectiveCamera(); mat: T.ShaderMaterial; rings = Array.from({ length: 6 }, () => new T.Vector4(0, 0, -99, 0)); ri = 0; on = true;
  constructor(scale: number) {
    this.rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType }); this.on = scale > 0;
    this.mat = new T.ShaderMaterial({ transparent: true, side: T.DoubleSide, depthWrite: false, uniforms: { ...U, uRefl: { value: this.rt.texture }, uM: { value: new T.Matrix4() }, uR: { value: this.rings }, uMir: { value: this.on ? 1 : 0 }, uL: { value: new T.Vector3(0.5, 0.5, 0.5) } },
      vertexShader: `precision highp float; uniform mat4 uM; uniform vec4 uWave; varying vec3 vP; varying vec4 vS; varying float vC; ${WVS} void main(){ vec4 w=modelMatrix*vec4(position,1.); vS=uM*w; vC=crest(w.xz); w.y+=vC; vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `${COMMON} uniform sampler2D uRefl; uniform vec4 uR[6]; uniform float uMir; uniform vec3 uL; varying vec3 vP; varying vec4 vS; varying float vC; ${WVS}
      void main(){ if(uLinear>.5) discard; float far=1./(1.+distance(uCam,vP)*.11); vec2 g=wgrad(vP.xz)*far; for(int i=0;i<6;i++){ float a=uT-uR[i].z; if(a<0.||a>3.5) continue; vec2 d=vP.xz-uR[i].xy; float r=length(d)+.001,q=r-a*1.5; g+=d/r*cos(q*11.)*exp(-q*q*3.)*uR[i].w*.22*(1.-a/3.5)/(1.+r*.35); }
      float cz=crest(vP.xz+vec2(0,.08))-crest(vP.xz-vec2(0,.08)); g.y+=cz/.16; vec3 N=normalize(vec3(-g.x,1.,-g.y)),V=normalize(uCam-vP); bool under=uCam.y<vP.y; if(under) N=-N;
      float d=max(dot(N,V),.02),f=.02+.98*pow(1.-d,5.); vec3 R=reflect(-V,N); vec3 c; float a;
      if(under){ vec3 e=env(vP,refract(-V,N,1.33)+vec3(0,.001,0),2.); float tir=smoothstep(.62,.7,d); c=mix(vec3(.02,.17,.19)*(uL+uGlow),e*vec3(.6,.95,.95),tir); a=.93; c=c*exp(-distance(uCam,vP)*vec3(.42,.105,.088)); gl_FragColor=fin(c,a); return; }
      vec3 m; if(uMir>.5){ vec2 s=vS.xy/vS.w+vec2(-g.x,g.y)*vec2(.9,.9)/(1.+distance(uCam,vP)*.05); vec4 q=texture2D(uRefl,clamp(s,.002,.998)); m=q.a>.99?q.rgb:mix(env(vP,R,1.5),q.rgb/max(q.a,.01),q.a); } else m=env(vP,R,1.);
      vec3 t=torch(vP,vec3(0,1,0)); c=m*f+t*pow(max(dot(R,V),0.),60.)*2.; float foam=smoothstep(.25,.7,vC)*(.35+.65*vn(vP.xz*9.+uT)); c+=foam*(uL+.1)*.55; a=clamp(f+foam*.8+.04,0.,1.); c/=max(a,.05); gl_FragColor=fin(c,a); }` });
    this.mesh = new T.Mesh(new T.PlaneGeometry(1, 1), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 5;
  }
  place(x0: number, x1: number, d0: number, d1: number, fine: boolean) { this.mesh.geometry.dispose(); const w = x1 - x0, h = d1 - d0; this.mesh.geometry = new T.PlaneGeometry(w, h, fine ? 1 : 1, fine ? Math.round(h * 7) : 1).rotateX(-Math.PI / 2); this.mesh.position.set((x0 + x1) / 2, 0, -(d0 + d1) / 2); }
  ring(x: number, z: number, s: number) { this.rings[this.ri++ % 6].set(x, z, U.uT.value, s); }
  size(w: number, h: number, k: number) { if (this.on) this.rt.setSize(Math.max(8, Math.round(w * k)), Math.max(8, Math.round(h * k))); }
  /** draws the mirrored view; the mirror picture keeps the same tone curve, the surface shader undoes it */
  mirror(rd: T.WebGLRenderer, sc: T.Scene, cam: T.PerspectiveCamera) {
    const y = U.uWater.value; this.mesh.position.y = y; if (!this.on || U.uCam.value.y < y) return;
    const p = cam.getWorldPosition(new T.Vector3()), dir = cam.getWorldDirection(new T.Vector3()), up = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), c = this.cam; c.position.set(p.x, 2 * y - p.y, p.z); c.up.set(up.x, -up.y, up.z); c.lookAt(p.x + dir.x, 2 * y - p.y - dir.y, p.z + dir.z); c.projectionMatrix.copy(cam.projectionMatrix); c.updateMatrixWorld(); 
    (this.mat.uniforms.uM.value as T.Matrix4).set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    this.mesh.visible = false; U.uClip.value = 1; U.uLinear.value = 1; rd.setRenderTarget(this.rt); rd.setClearColor(0, 0); rd.clear(); rd.render(sc, c); rd.setRenderTarget(null); rd.setClearColor(0x0a1a1d, 1); U.uClip.value = 0; U.uLinear.value = 0; this.mesh.visible = true;
  }
}
