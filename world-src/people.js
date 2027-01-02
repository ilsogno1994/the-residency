// people.js: everybody in the world. 24-bone bodies skinned on the GPU, so a full dance floor costs a handful of draw calls.
import * as T from 'three';
import { Wear, print } from './wear.js';
export const gunzip=async u=>{ const r=await fetch(u); if(!r.ok) throw new Error(u+' '+r.status); return new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); };
const hdr=b=>{ const n=new DataView(b.buffer,b.byteOffset).getUint32(0,true); return [JSON.parse(new TextDecoder().decode(b.subarray(4,4+n))),4+n]; };
export const L={ /* shared light uniforms: a baked light map of the floor plan, so people sit in the light of the room they stand in */
  uLG:{value:null}, uLGb:{value:new T.Vector4(0,0,1,1)}, uLGk:{value:1}, uBeat:{value:0}, uTime:{value:0}, uKey:{value:new T.Color(1,1,1)}, uFill:{value:new T.Color(.1,.1,.12)}, uWa:{value:new T.Color(0,0,0)}, uMb:{value:new T.Vector4(0,0,0,0)}, uSil:{value:0}, uKa:{value:new T.Color(0,0,0)}, uKb:{value:new T.Color(0,0,0)}, uBp:{value:new T.Vector3(0,0,0)}, uBc:{value:new T.Color(0,0,0)} };
const REST={}, CLIPS={}; let A=null, bones=null, parent=null, NB=24; const tex={}, PPR=4; export const DYN=64; const dyn=new Float32Array(NB*3*4*DYN); export let dynTex=null; const free=[...Array(DYN).keys()].reverse();
let BASE='';
export async function initPeople(base){ BASE=base; const b=await gunzip(base+'anims.bin'); const [h,o]=hdr(b); A={h,o,buf:b.slice().buffer}; bones=h.bones; parent=h.parent; h.clips.forEach(c=>{ c.q=new Int16Array(A.buf,o+c.o,c.f*NB*4); c.p=new Int16Array(A.buf,o+c.o+c.f*NB*8,c.f*3); (CLIPS[c.g]=CLIPS[c.g]||{})[c.n]=c; });
  dynTex=new T.DataTexture(dyn,NB*3,DYN,T.RGBAFormat,T.FloatType); dynTex.needsUpdate=true; }
export const clip=(g,n)=>(CLIPS[g]&&CLIPS[g][n])||(CLIPS.a&&CLIPS.a[n]); export const dances=()=>Object.keys(CLIPS.a||{});
const Q=new Float32Array(4), qA=new Float32Array(NB*4), wp=new Float32Array(NB*3);
function rot(q,i,x,y,z,o,k){ const a=q[i],b=q[i+1],c=q[i+2],w=q[i+3], tx=2*(b*z-c*y),ty=2*(c*x-a*z),tz=2*(a*y-b*x); o[k]=x+w*tx+b*tz-c*ty; o[k+1]=y+w*ty+c*tx-a*tz; o[k+2]=z+w*tz+a*ty-b*tx; }
const tmp=new Float32Array(3);
/* global rotations per bone + pelvis offset -> skin matrices */
function fk(q,px,py,pz,rest,out,off){ for(let j=0;j<NB;j++){ const r=rest[j], p=parent[j]; if(p<0){ wp[0]=r[0]+px; wp[1]=r[1]+py; wp[2]=r[2]+pz; } else { const s=rest[p]; rot(q,p*4,r[0]-s[0],r[1]-s[1],r[2]-s[2],tmp,0); wp[j*3]=wp[p*3]+tmp[0]; wp[j*3+1]=wp[p*3+1]+tmp[1]; wp[j*3+2]=wp[p*3+2]+tmp[2]; }
    const a=q[j*4],b=q[j*4+1],c=q[j*4+2],w=q[j*4+3], o=off+j*12; rot(q,j*4,r[0],r[1],r[2],tmp,0);
    out[o]=1-2*(b*b+c*c); out[o+1]=2*(a*b-c*w); out[o+2]=2*(a*c+b*w); out[o+3]=wp[j*3]-tmp[0]; out[o+4]=2*(a*b+c*w); out[o+5]=1-2*(a*a+c*c); out[o+6]=2*(b*c-a*w); out[o+7]=wp[j*3+1]-tmp[1]; out[o+8]=2*(a*c-b*w); out[o+9]=2*(b*c+a*w); out[o+10]=1-2*(a*a+b*b); out[o+11]=wp[j*3+2]-tmp[2]; } }
function norm(q,i){ const l=Math.hypot(q[i],q[i+1],q[i+2],q[i+3])||1; q[i]/=l;q[i+1]/=l;q[i+2]/=l;q[i+3]/=l; }
function bake(g,rest){ if(tex[g]) return tex[g]; const list=[...Object.values(CLIPS[g]||{}),...Object.values(CLIPS.a||{})]; let F=0; list.forEach(c=>{ c['s'+g]=F; F+=c.f; }); const W=NB*3*PPR,H=Math.ceil(F/PPR), d=new Float32Array(W*H*4); list.forEach(c=>{ for(let f=0;f<c.f;f++){ for(let k=0;k<NB*4;k++) qA[k]=c.q[f*NB*4+k]/32767; for(let j=0;j<NB;j++) norm(qA,j*4); const n=c['s'+g]+f; fk(qA,c.p[f*3]/8000,c.p[f*3+1]/8000,c.p[f*3+2]/8000,rest,d,(Math.floor(n/PPR)*W+(n%PPR)*NB*3)*4); } });
  const hf=new Uint16Array(d.length); for(let i=0;i<d.length;i++) hf[i]=T.DataUtils.toHalfFloat(d[i]); const t=new T.DataTexture(hf,W,H,T.RGBAFormat,T.HalfFloatType); t.needsUpdate=true; return tex[g]=t; }

/* ---------- bodies ---------- */
const bodies={}, loader=new T.TextureLoader(); const tx=(u,srgb)=>new Promise(r=>loader.load(u,t=>{ t.flipY=false; t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace; t.anisotropy=4; r(t); },undefined,()=>r(null)));
export const EXTRA={}; const src=(n,k)=>EXTRA[n]?EXTRA[n][k]:BASE+n+({b:'.bin',c:'.webp',s:'_s.webp',n:'_n.webp'})[k];
export function body(n){ return bodies[n]||(bodies[n]=(async()=>{ const b=await gunzip(src(n,'b')); const [h,o]=hdr(b), buf=b.slice().buffer; REST[h.g]=REST[h.g]||h.rest; const geo=h.lod.map(e=>{ const g=new T.BufferGeometry(), at=(k,C,n,s,nz)=>new T.BufferAttribute(new C(buf,o+e[k],e.nv*s),s,nz);
      const pp=new Int16Array(buf,o+e.p,e.nv*3), f=new Float32Array(e.nv*3), sk=new Uint8Array(buf,o+e.s,e.nv*4), pt=new Float32Array(e.nv); for(let i=0;i<f.length;i++) f[i]=pp[i]/8000; for(let i=0;i<e.nv;i++){ const s=sk[i*4]; pt[i]=(s>=14&&s<22)||s<4?Math.max(-1,Math.min(1,(h.rest[0][1]-.015-f[i*3+1])*4)):-1; }
      g.setAttribute('position',new T.BufferAttribute(f,3)); g.setAttribute('normal',at('n',Int8Array,0,3,true)); g.setAttribute('uv',at('u',Uint16Array,0,2,true)); g.setAttribute('aS',new T.BufferAttribute(sk,4)); g.setAttribute('aW',at('w',Uint8Array,0,4,true)); g.setAttribute('aP',new T.BufferAttribute(pt,1)); g.setIndex(new T.BufferAttribute(new (e.nv<65536?Uint16Array:Uint32Array)(buf,o+e.i,e.ni),1)); g.boundingSphere=new T.Sphere(new T.Vector3(0,.95,0),1.6); return g; });
    return {n,g:h.g,geo,rest:h.rest,mats:{}}; })()); }
async function maps(b,hi){ const k=hi?'hi':'lo'; return b[k]||(b[k]=Promise.all([tx(src(b.n,hi?'c':'s'),true),tx(src(b.n,'n'),false)])); }
const SKIN=`
uniform highp sampler2D uBones; attribute vec4 aS; attribute vec4 aW; attribute float aP; varying float vP; varying vec3 vWp; varying float vLy;
#ifdef CROWD
attribute vec4 aA; attribute vec4 aC; attribute vec4 aT1; attribute vec4 aT2; varying vec4 vT1; varying vec4 vT2; uniform float uBeat; uniform float uTime;
#else
uniform float uRow; uniform vec4 uT1; uniform vec4 uT2; varying vec3 vRp; varying float vRn;
#endif
void addM(inout mat4 M,ivec2 o,int b,float w){ vec4 r0=texelFetch(uBones,ivec2(o.x+b*3,o.y),0), r1=texelFetch(uBones,ivec2(o.x+b*3+1,o.y),0), r2=texelFetch(uBones,ivec2(o.x+b*3+2,o.y),0); M[0]+=w*vec4(r0.x,r1.x,r2.x,0.); M[1]+=w*vec4(r0.y,r1.y,r2.y,0.); M[2]+=w*vec4(r0.z,r1.z,r2.z,0.); M[3]+=w*vec4(r0.w,r1.w,r2.w,0.); }
#ifdef CROWD
void pose(inout mat4 M,vec4 a,float k){ float len=floor(abs(a.y)), fr=a.y<0.? (uBeat*12.+a.w*len) : (uTime*a.z+a.w*len); fr=mod(fr,len); float i=floor(fr), f=fr-i; int s=int(a.x+i+.5), e=int(a.x+mod(i+1.,len)+.5); ivec2 p=ivec2((s%4)*72,s/4), q=ivec2((e%4)*72,e/4);
  for(int n=0;n<BN;n++){ float w=aW[n]*k; if(w>.004){ int b=int(aS[n]+.5); addM(M,p,b,w*(1.-f)); addM(M,q,b,w*f); } } }
#endif
mat4 skinM(){ mat4 M=mat4(0.);
#ifdef CROWD
  float k=aC.w<0.?0.:clamp(floor(aC.w)/100.,0.,1.); vec4 c=vec4(aC.xyz,fract(abs(aC.w))); if(k<.99) pose(M,aA,1.-k); if(k>.01) pose(M,c,k);
#else
  for(int n=0;n<4;n++) if(aW[n]>.002) addM(M,ivec2(0,int(uRow+.5)),int(aS[n]+.5),aW[n]);
#endif
  float w=0.; for(int n=0;n<4;n++) w+=aW[n]; 
#ifdef CROWD
  w=0.; for(int n=0;n<BN;n++) w+=aW[n]>.004?aW[n]:0.;
#endif
  M/=max(w,.01); M[3][3]=1.; return M; }`;
function patch(m,u,crowd){ m.defines=Object.assign({},m.defines,crowd?{CROWD:1,BN:crowd}:{}); m.onBeforeCompile=s=>{ Object.assign(s.uniforms,u,L); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+SKIN).replace('#include <beginnormal_vertex>',`mat4 SM=skinM(); vec3 objectNormal=normalize(mat3(SM)*normal);
#ifdef USE_TANGENT
vec3 objectTangent=vec3(tangent.xyz);
#endif`).replace('#include <begin_vertex>',`${m.isMeshDepthMaterial?'mat4 SM=skinM();':''} vec3 transformed=(SM*vec4(position,1.)).xyz; vP=aP; vLy=transformed.y;
#ifdef CROWD
vT1=aT1; vT2=aT2;
#else
vRp=position; vRn=normal.z;
#endif`).replace('#include <project_vertex>',`#include <project_vertex>
 { vec4 wq=vec4(transformed,1.);
#ifdef USE_INSTANCING
 wq=instanceMatrix*wq;
#endif
 vWp=(modelMatrix*wq).xyz; }`);
    if(m.isMeshDepthMaterial) return;
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform sampler2D uNm; uniform sampler2D uLG; uniform vec4 uLGb; uniform float uLGk; uniform vec3 uFill; uniform vec3 uWa; uniform vec4 uMb; uniform float uSil; uniform vec3 uBp,uBc,uKa,uKb; varying float vP; varying vec3 vWp; varying float vLy; float gMask;
#ifdef CROWD
varying vec4 vT1; varying vec4 vT2;
#define TT1 vT1
#define TT2 vT2
#else
uniform vec4 uT1; uniform vec4 uT2; uniform sampler2D uPr; uniform vec4 uPb; varying vec3 vRp; varying float vRn;
#define TT1 uT1
#define TT2 uT2
#endif`).replace('#include <map_fragment>',`vec4 tc=texture2D(map,vMapUv); vec4 nt=texture2D(uNm,vMapUv); gMask=vMapUv.x<.4?nt.b:0.; vec4 tn=vP>0.?TT2:TT1; float lu=dot(tc.rgb,vec3(.3,.59,.11)); tc.rgb=mix(tc.rgb,tn.rgb*(.22+lu*1.5),smoothstep(.35,.8,gMask)*tn.a);
#ifndef CROWD
 if(uPb.w>0.&&abs(vRn)>.18&&gMask>.4&&vP<0.6){ vec2 q=vec2((vRp.x*sign(vRn)-uPb.x)/uPb.z+.5,(uPb.y-vRp.y)/(uPb.z)); if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){ vec4 pr=texture2D(uPr,vec2(q.x*.5+(vRn<0.?.5:0.),q.y)); tc.rgb=mix(tc.rgb,pr.rgb*(.42+lu*1.25+(1.-tn.a)*.2),pr.a*smoothstep(.4,.8,gMask)*smoothstep(.18,.4,abs(vRn))); } }
#endif
 diffuseColor*=tc;`)
    .replace('#include <normal_fragment_maps>',`{ vec3 q0=dFdx(-vViewPosition), q1=dFdy(-vViewPosition); vec2 st0=dFdx(vMapUv), st1=dFdy(vMapUv); vec3 Nn=normal; vec3 q1p=cross(q1,Nn), q0p=cross(Nn,q0); vec3 TN=q1p*st0.x+q0p*st1.x, BN_=q1p*st0.y+q0p*st1.y; float dt=max(dot(TN,TN),dot(BN_,BN_)); float sc=dt==0.?0.:inversesqrt(dt); vec2 nn=vMapUv.x<.8? nt.xy*2.-1. : vec2(0.); normal=normalize(TN*sc*nn.x-BN_*sc*nn.y+Nn*sqrt(max(.05,1.-dot(nn,nn)))); }`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(vMapUv.x>.8?.6:.52,.82,gMask);')
    .replace('#include <lights_fragment_begin>',`#include <lights_fragment_begin>
 { vec3 lg=texture2D(uLG,(vWp.xz-uLGb.xy)*uLGb.zw).rgb*uLGk; vec3 wn=inverseTransformDirection(normal,viewMatrix); float up=wn.y*.5+.5; vec2 mb=smoothstep(vec2(-1.),vec2(.6),vWp.xz-uMb.xy)*smoothstep(vec2(-1.),vec2(.6),uMb.zw-vWp.xz); vec3 wa=uWa*mb.x*mb.y; float fr=max(dot(normal,normalize(vViewPosition)),0.); vec3 flat_=lg*(.45+.75*up)+uFill+wa*(.35+.5*abs(wn.x)+.5*max(wn.z*-1.,0.));
 /* lit like a body: one key from the booth, a colour from each side, and dark where people stand in each other's shade */
 float lm=dot(lg,vec3(.3,.55,.15)), ao=mix(.3,1.,smoothstep(.35,1.5,vLy)); vec3 kc=mix(lg,vec3(1.,.9,.82)*lm,.6)*mix(.95,.4,smoothstep(5.,24.,length(vWp-uBp))); float kd=max(dot(wn,vec3(.28,.52,-.81)),0.); vec3 sh=(lg*(.035+.09*up)+uFill*.45+kc*kd*kd*1.15+uKa*pow(max(dot(wn,vec3(-.9,.3,-.3)),0.),1.3)+uKb*pow(max(dot(wn,vec3(.88,.34,.33)),0.),1.3))*ao;
 irradiance+=mix(flat_,sh,uSil)*PI; float rim=pow(1.-fr,3.); irradiance+=(lg*2.2+wa*5.)*rim*(.35+.65*up)*mix(1.,.55,uSil); vec3 tb=uBp-vWp; float d2=dot(tb,tb); irradiance+=uBc*max(dot(wn,normalize(tb)),0.)*(7./(1.5+d2))*mix(1.,.5,uSil); }`); };
  m.customProgramCacheKey=()=>(crowd?'c'+crowd:'d')+(m.isMeshDepthMaterial?'z':''); return m; }
async function mat(b,crowd,hi){ const [map,nm]=await maps(b,hi); const u={uBones:{value:crowd?bake(b.g,b.rest):dynTex},uNm:{value:nm}}; if(!crowd){ u.uRow={value:0}; u.uT1={value:new T.Vector4(1,1,1,0)}; u.uT2={value:new T.Vector4(1,1,1,0)}; u.uPr={value:null}; u.uPb={value:new T.Vector4(0,0,1,0)}; } const m=patch(new T.MeshStandardMaterial({map,roughness:.8,metalness:0,alphaTest:.45,side:T.FrontSide}),u,crowd); m.userData.u=u; m.alphaToCoverage=true; const d=patch(new T.MeshDepthMaterial({map}),u,crowd); d.alphaTest=0; m.userData.depth=d; return m; }

/* ---------- a person with their own mind: blends between clips, looks at you, talks and blinks ---------- */
export class Person{ constructor(){ this.obj=new T.Group(); this.cur=null; this.prev=null; this.k=1; this.t=0; this.pt=0; this.q=new Float32Array(NB*4); this.q2=new Float32Array(NB*4); this.pos=[0,0,0]; this.talk=0; this.look=0; this.lookT=0; this.bl=Math.random()*3; this.rate=1; }
  async load(name,o={}){ const b=await body(name); this.b=b; this.name=name; const m=await mat(b,0,o.hi!==false); this.m=m; if(this.row==null){ this.row=free.pop(); if(this.row==null) this.row=0; } m.userData.u.uRow.value=this.row; if(this.mesh) this.obj.remove(this.mesh); this.mesh=new T.Mesh(b.geo[o.lod||0],m); this.mesh.frustumCulled=false; this.mesh.customDepthMaterial=m.userData.depth; this.mesh.castShadow=true; this.obj.add(this.mesh); this.tint(o.t1,o.t2); this.dress(o.pr,o.acc); this.play(o.clip||'idle',0); this.update(0); return this; }
  tint(a,b){ const u=this.m.userData.u; const s=(v,c)=>{ if(c){ const x=new T.Color(c); v.set(x.r,x.g,x.b,1); } else v.w=0; }; s(u.uT1.value,a); s(u.uT2.value,b); }
  /* print: {t,c,s}. acc: [{k:'glasses'|'cap'|'phones'|'chain'|'bag',...}] */
  dress(pr,acc){ const u=this.m.userData.u, t=print(pr), m=this.b.g==='m'; if(t){ u.uPr.value=t; u.uPb.value.set(0,m?1.46:1.39,m?.3:.26,1); } else u.uPb.value.w=0; if(!this.w&&acc&&acc.length) this.w=new Wear(); if(this.w){ this.w.set(this.b,this.obj,acc); if(this.cur) this.update(0); } }
  play(n,fade=.25,rate=1){ const c=clip(this.b.g,n); if(!c||(this.cur===c)) { this.rate=rate; return; } this.prev=fade?this.cur:null; this.pt=this.t; this.prevRate=this.rate; this.cur=c; this.t=c.beats?0:0; this.k=fade?0:1; this.fade=fade; this.rate=rate; }
  sample(c,t,q,pw){ const n=c.f; let fr=c.beats? (L.uBeat.value*12+(this.phase||0)*12)%n : t*c.fps%n; if(fr<0) fr+=n; const i=Math.floor(fr), f=fr-i, e=(i+1)%n; for(let k=0;k<NB;k++){ const a=(i*NB+k)*4,b=(e*NB+k)*4; let d=0; for(let x=0;x<4;x++) d+=c.q[a+x]*c.q[b+x]; const s=d<0?-1:1; for(let x=0;x<4;x++) q[k*4+x]=(c.q[a+x]*(1-f)+c.q[b+x]*f*s)/32767; norm(q,k*4); } const a=i*3,b=e*3; for(let x=0;x<3;x++) pw[x]=(c.p[a+x]*(1-f)+c.p[b+x]*f)/8000; }
  update(dt){ if(!this.b) return; this.t+=dt*this.rate; this.sample(this.cur,this.t,this.q,this.pos); if(this.k<1&&this.prev){ this.k=Math.min(1,this.k+dt/this.fade); this.pt+=dt*this.prevRate; const p2=[0,0,0]; this.sample(this.prev,this.pt,this.q2,p2); const k=this.k*this.k*(3-2*this.k); for(let j=0;j<NB;j++){ let d=0; for(let x=0;x<4;x++) d+=this.q[j*4+x]*this.q2[j*4+x]; const s=d<0?-1:1; for(let x=0;x<4;x++) this.q[j*4+x]=this.q[j*4+x]*k+this.q2[j*4+x]*(1-k)*s; norm(this.q,j*4); } for(let x=0;x<3;x++) this.pos[x]=this.pos[x]*k+p2[x]*(1-k); }
    // head turns to whoever it is talking to; jaw moves while speaking; eyelids blink
    this.look+=(this.lookT-this.look)*Math.min(1,dt*5); const yaw=(j,a)=>{ const s=Math.sin(a/2),c=Math.cos(a/2),q=this.q,o=j*4,x=q[o],y=q[o+1],z=q[o+2],w=q[o+3]; q[o]=c*x+s*z; q[o+1]=c*y+s*w; q[o+2]=c*z-s*x; q[o+3]=c*w-s*y; }; if(Math.abs(this.look)>.01){ yaw(3,this.look*.2); yaw(4,this.look*.4); yaw(5,this.look*.75); }
    const hd=5*4, cp=(j,a)=>{ const s=Math.sin(a/2),c=Math.cos(a/2),q=this.q,x=q[hd],y=q[hd+1],z=q[hd+2],w=q[hd+3],o=j*4; q[o]=x*c+w*s; q[o+1]=y*c+z*s; q[o+2]=z*c-y*s; q[o+3]=w*c-x*s; };
    this.bl-=dt; if(this.bl<-.14) this.bl=1.6+Math.random()*3.4; cp(23,this.bl<0?.55*Math.sin(-this.bl/.14*Math.PI):0); const tt=this.t*1; cp(22,this.talk?Math.max(0,.045+.055*Math.sin(tt*13)+.035*Math.sin(tt*21+1)):0);
    if(this.squash) this.pos[1]+=this.squash; fk(this.q,this.pos[0],this.pos[1],this.pos[2],this.b.rest,dyn,this.row*NB*12); dynTex.needsUpdate=true; if(this.w&&this.w.g.length) this.w.pose(dyn,this.row*NB*12); }
  dispose(){ if(this.row!=null) free.push(this.row); this.row=null; this.obj.removeFromParent(); } }

/* ---------- a dance floor ---------- */
/* a body for the back of the room: the same person with a quarter of the triangles */
function coarse(g,c=.062){ const p=g.attributes.position, id=new Map(), to=new Uint32Array(p.count); for(let i=0;i<p.count;i++){ const y=p.getY(i), q=y>1.45?c*.72:c, k=Math.round(p.getX(i)/q)+','+Math.round(y/q)+','+Math.round(p.getZ(i)/q)+','+(y>1.45); if(!id.has(k)) id.set(k,i); to[i]=id.get(k); } const I=g.index.array, o=[]; for(let i=0;i<I.length;i+=3){ const a=to[I[i]],b=to[I[i+1]],d=to[I[i+2]]; if(a!==b&&b!==d&&a!==d) o.push(a,b,d); } const r=g.clone(); r.setIndex(o); return r; }
export class Crowd{ constructor(){ this.group=new T.Group(); this.m=[]; this.list=[]; }
  /* people: [{n,x,y,z,r,s,clip,t1,t2,ph}] */
  async build(people,o={}){ this.list=people; const by={}; people.forEach(p=>{ const k=(p.hi?'1':'0')+p.n; (by[k]=by[k]||[]).push(p); }); for(const kn in by){ const n=kn.slice(1), hi=kn[0]==='1', b=await body(n), P=by[kn], m=await mat(b,hi?4:o.bn||3,hi), g=new T.InstancedBufferGeometry().copy(o.far?(b.far||(b.far=coarse(b.geo[1]))):b.geo[hi?0:o.lod??1]); g.instanceCount=P.length; const at=(k,a)=>{ const x=new T.InstancedBufferAttribute(a,4); x.setUsage(T.DynamicDrawUsage); g.setAttribute(k,x); return x; }; const N=P.length, aA=new Float32Array(N*4), aC=new Float32Array(N*4), t1=new Float32Array(N*4), t2=new Float32Array(N*4); const im=new T.InstancedMesh(g,m,N); im.frustumCulled=false; im.customDepthMaterial=m.userData.depth; const M=new T.Matrix4(), E=new T.Euler(), V=new T.Vector3(), S=new T.Vector3(), QQ=new T.Quaternion();
      P.forEach((p,i)=>{ const s=p.s||1; M.compose(V.set(p.x,p.y||0,p.z),QQ.setFromEuler(E.set(0,p.r||0,0)),S.set(s,s,s)); im.setMatrixAt(i,M); this.enc(aA,i,b.g,p.clip,p.ph??Math.random()); this.enc(aC,i,b.g,p.alt||'cheer',p.ph??Math.random(),0); const c=(a,h)=>{ if(h){ const k=new T.Color(h); a[i*4]=k.r;a[i*4+1]=k.g;a[i*4+2]=k.b;a[i*4+3]=1; } }; c(t1,p.t1); c(t2,p.t2); p.i=i; p.im=im; p.g=b.g; });
      im.userData={aA:at('aA',aA),aC:at('aC',aC),P}; at('aT1',t1); at('aT2',t2); this.group.add(im); this.m.push(im); } return this; }
  enc(a,i,g,n,ph,mix){ const c=clip(g,n)||clip(g,'idle'); a[i*4]=c['s'+g]; a[i*4+1]=c.beats?-c.f:c.f; a[i*4+2]=c.fps||12; a[i*4+3]=mix==null? ph%1 : Math.floor(mix*100)+Math.min(.999,ph%1); }
  /* hands: 0..1 how much of the floor has its hands up */
  react(dt,hands){ this.hm=this.hm||0; for(const im of this.m){ const {aC,P}=im.userData; for(let i=0;i<P.length;i++){ const p=P[i]; p.th=p.th??Math.random(); const w=hands>p.th*.96+.04?1:0; p.mx=(p.mx||0)+Math.sign(w-(p.mx||0))*Math.min(Math.abs(w-(p.mx||0)),dt*(1.6+p.th)); const f=aC.array[i*4+3]; aC.array[i*4+3]=Math.floor(p.mx*100)+(f-Math.floor(f)); } aC.needsUpdate=true; } }
  dispose(){ this.group.removeFromParent(); this.m.forEach(m=>{ m.geometry.dispose(); m.material.dispose(); }); this.m=[]; this.list=[]; } }
export { T };
