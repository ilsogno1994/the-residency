/* ===================== THE CROWD: eight real characters, hundreds of dancers, every move locked to your beat ===================== */
const VAT={chars:[],moves:null,ready:false,loading:null,actors:[],failed:false};
const VAT_DANCE={f:["allnight","bass","omg","you","boom","genie"],m:["hiphop","hiphop3","boom","bass"]};
const VAT_HALF=v=>THREE.DataUtils.toHalfFloat(Math.max(-6e4,Math.min(6e4,v)));
async function vatLoad(){
  if(VAT.loading) return VAT.loading;
  return VAT.loading=(async()=>{
    await PACKING.crowd;
    const buf=await (await fetch(ASSET("moves.bin"))).arrayBuffer(), n=new DataView(buf).getUint32(0,true);
    const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n))); meta.data=new Int16Array(buf.slice(4+n)); VAT.moves=meta;
    const L=new THREE.GLTFLoader(), get=u=>new Promise((ok,no)=>L.load(u,ok,undefined,no));
    await Promise.all([0,1,2,3,4,5,6,7].map(async i=>{ VAT.chars[i]=vatChar(await get(ASSET(`p${i}.glb`)),meta,i); }));
    VAT.ready=true;
  })().catch(e=>{ VAT.failed=true; console.log("crowd load",e); });
}
function vatChar(g,meta,idx){
  const lods={}; g.scene.updateMatrixWorld(true);
  g.scene.traverse(o=>{ if(o.isSkinnedMesh) lods[/LOD1/i.test(o.name)||/LOD1/i.test(o.parent&&o.parent.name||"")?1:0]=o; });
  const sk=lods[0].skeleton, bi=meta.bones.map(b=>sk.bones.findIndex(x=>x.name===b)), bind=bi.map(i=>new THREE.Vector3().setFromMatrixPosition(sk.boneInverses[i].clone().invert()));
  // small end bones follow their parent
  const map=sk.bones.map(b=>{ let k=b; while(k&&meta.bones.indexOf(k.name)<0) k=k.parent&&k.parent.isBone?k.parent:null; return k?meta.bones.indexOf(k.name):0; });
  const NB=meta.bones.length, W=NB*2, H=meta.rows, out=new Uint16Array(W*H*4), D=meta.data, st=NB*4+4;
  const q=meta.bones.map(()=>new THREE.Quaternion()), p=meta.bones.map(()=>new THREE.Vector3()), v=new THREE.Vector3(), one=VAT_HALF(1);
  for(let r=0;r<H;r++){ let o=r*st; const hx=D[o]/2e4, hy=D[o+1]/2e4, hz=D[o+2]/2e4; o+=4;
    for(let b=0;b<NB;b++){ q[b].set(D[o]/32767,D[o+1]/32767,D[o+2]/32767,D[o+3]/32767).normalize(); o+=4;
      const pa=meta.parent[b]; if(pa<0) p[b].copy(bind[0]).add(v.set(hx,hy,hz).multiplyScalar(bind[0].y)); else p[b].copy(bind[b]).sub(bind[pa]).applyQuaternion(q[pa]).add(p[pa]);
      v.copy(bind[b]).applyQuaternion(q[b]); const t=(r*W+b*2)*4;
      out[t]=VAT_HALF(q[b].x); out[t+1]=VAT_HALF(q[b].y); out[t+2]=VAT_HALF(q[b].z); out[t+3]=VAT_HALF(q[b].w);
      out[t+4]=VAT_HALF(p[b].x-v.x); out[t+5]=VAT_HALF(p[b].y-v.y); out[t+6]=VAT_HALF(p[b].z-v.z); out[t+7]=one; } }
  const tex=new THREE.DataTexture(out,W,H,THREE.RGBAFormat,THREE.HalfFloatType); tex.magFilter=tex.minFilter=THREE.LinearFilter; tex.generateMipmaps=false; tex.needsUpdate=true;
  const geo=[0,1].map(k=>{ const s=(lods[k]||lods[0]).geometry, ge=new THREE.BufferGeometry(); ge.setIndex(s.index); ["position","normal","uv"].forEach(a=>ge.setAttribute(a,s.attributes[a]));
    const j=s.attributes.skinIndex, n=j.count, a=new Uint8Array(n*4), w=new Float32Array(n*4), sw=s.attributes.skinWeight;
    for(let i=0;i<n;i++){ const J=[j.getX(i),j.getY(i),j.getZ(i),j.getW(i)], Wt=[sw.getX(i),sw.getY(i),sw.getZ(i),sw.getW(i)], sum=Wt.reduce((x,y)=>x+y,0)||1; for(let c=0;c<4;c++){ a[i*4+c]=map[J[c]]; w[i*4+c]=Wt[c]/sum; } }
    ge.setAttribute("vJ",new THREE.BufferAttribute(a,4)); ge.setAttribute("vW",new THREE.BufferAttribute(w,4)); return ge; });
  const map0=lods[0].material.map; if(map0){ map0.anisotropy=4; map0.encoding=THREE.sRGBEncoding; }
  return {idx,tex,geo,map:map0,W,H,fem:idx<4,h:[1.7,1.68,1.68,1.64,1.78,1.84,1.8,1.77][idx]};
}
const VAT_VS=`attribute vec4 vJ; attribute vec4 vW; attribute vec4 aAnim; uniform sampler2D uMv; uniform vec2 uMs; varying float vHue;
vec3 qrot(vec4 q, vec3 v){ return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v); }
void vatAt(float row, inout vec3 P, inout vec3 N, vec3 p, vec3 n, float k){ float y=(row+.5)/uMs.y;
  for(int i=0;i<4;i++){ float w=vW[i]*k; if(w<.004) continue; float x=vJ[i]*2.; vec4 q=normalize(texture2D(uMv,vec2((x+.5)/uMs.x,y))); vec3 t=texture2D(uMv,vec2((x+1.5)/uMs.x,y)).xyz; P+=w*(qrot(q,p)+t); N+=w*qrot(q,n); } }`;
function vatMat(ch,far){
  const m=new THREE.MeshStandardMaterial({map:ch.map,roughness:far?.85:.62,metalness:.04});
  m.onBeforeCompile=s=>{ s.uniforms.uMv={value:ch.tex}; s.uniforms.uMs={value:new THREE.Vector2(ch.W,ch.H)}; s.uniforms.uRim=VAT.rim; s.uniforms.uFill=VAT.fill;
    s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\n"+VAT_VS)
      .replace("#include <beginnormal_vertex>",`vHue=aAnim.w; vec3 vp_=vec3(0.), vn_=vec3(0.); if(aAnim.z<.995) vatAt(aAnim.x,vp_,vn_,position,normal,1.-aAnim.z); if(aAnim.z>.005) vatAt(aAnim.y,vp_,vn_,position,normal,aAnim.z); vec3 objectNormal=normalize(vn_);`)
      .replace("#include <begin_vertex>","vec3 transformed=vp_/(aAnim.z<.005?1.-aAnim.z:aAnim.z>.995?aAnim.z:1.);");
    s.fragmentShader=s.fragmentShader.replace("#include <common>",`#include <common>
      varying float vHue; uniform vec3 uRim; uniform float uFill;
      vec3 hueRot(vec3 c,float a){ const vec3 k=vec3(.57735); float ca=cos(a); return max(vec3(0.),c*ca+cross(k,c)*sin(a)+k*dot(k,c)*(1.-ca)); }`)
      .replace("#include <map_fragment>",`#include <map_fragment>
      { vec3 c=diffuseColor.rgb; float mx=max(c.r,max(c.g,c.b)), mn=min(c.r,min(c.g,c.b)), sat=(mx-mn)/max(mx,.001);
        float skin=step(c.g*1.02,c.r)*step(c.b,c.g*1.02)*smoothstep(.12,.28,sat);           // leave skin, hair and warm tones alone
        vec3 cl=hueRot(c,vHue*6.283); float pale=smoothstep(.35,.6,mn)*(1.-smoothstep(.1,.25,sat));
        vec3 tint=.55+.45*cos(6.283*(vHue+vec3(0.,.33,.67))); cl=mix(cl,c*mix(vec3(1.),tint,.75),pale*step(.08,vHue));
        diffuseColor.rgb=mix(cl,c,skin); }`)
      .replace("#include <emissivemap_fragment>",`#include <emissivemap_fragment>
      { float f=pow(1.-saturate(dot(normalize(vNormal),normalize(vViewPosition))),3.4); totalEmissiveRadiance+=uRim*f*(.35+.65*smoothstep(-.2,.9,normalize(vNormal).y))+diffuseColor.rgb*uFill; }`); };
  m.customProgramCacheKey=()=>"vat"+(far?1:0); return m;
}
VAT.rim={value:null}; VAT.fill={value:.05};
/* one instanced batch per character and detail level */
function vatStage(scene,max){
  const mk=(ch,l,n)=>{ const g=ch.geo[l].clone(); const a=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute("aAnim",a);
    const m=new THREE.InstancedMesh(g,vatMat(ch,l),n); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled=false; m.count=0; m.userData.a=a; m.userData.n=n; scene.add(m); return m; };
  const sg=new THREE.PlaneGeometry(.95,.95); sg.rotateX(-Math.PI/2); const sh=new THREE.InstancedMesh(sg,new THREE.MeshBasicMaterial({map:radialTex("rgba(0,0,0,.85)","rgba(0,0,0,0)"),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,fog:false}),700); sh.frustumCulled=false; sh.count=0; sh.renderOrder=1; scene.add(sh);
  const st=VAT.chars.map(ch=>[mk(ch,0,64),mk(ch,1,max)]); st.sh=sh; return st;
}
function vatRow(name,beat){ const c=VAT.moves.clips[name]||VAT.moves.clips.idle; let u=(beat/c.beats)%1; if(u<0) u+=1; return c.row+u*c.n; }
const vatM=new THREE.Matrix4(), vatQ=new THREE.Quaternion(), vatP=new THREE.Vector3(), vatSc=new THREE.Vector3(), vatUp=new THREE.Vector3(0,1,0);
function vatPut(st,ci,lod,x,y,z,yaw,s,a,b,mix,hue){ const m=st[ci][lod], i=m.count; if(i>=m.userData.n) return; m.count=i+1;
  vatM.compose(vatP.set(x,y,z),vatQ.setFromAxisAngle(vatUp,yaw),vatSc.set(s,s,s)); vatM.toArray(m.instanceMatrix.array,i*16); const A=m.userData.a.array; A[i*4]=a; A[i*4+1]=b; A[i*4+2]=mix; A[i*4+3]=hue;
  const h=st.sh; if(h&&y<.05&&h.count<700){ vatM.makeTranslation(x,.018,z); vatM.toArray(h.instanceMatrix.array,h.count*16); h.count++; } }
const vatHash=n=>{ const s=Math.sin(n*127.1+311.7)*43758.5453; return s-Math.floor(s); };
const HUES=[0,0,.12,.28,.42,.55,.68,.84];
function vatMobile(){ return Math.min(innerWidth,innerHeight)<700 || (navigator.maxTouchPoints>1 && innerWidth<1100); }
/* who is standing where */
const crowdBase=buildCrowd;
buildCrowd=function(v,scene,maxW,D){
  crowdBase(v,scene,maxW,D); R3.vat=null; R3.balcony=[];
  const kids=v.id==="school", F=kids?[2]:[0,1,2,3], M=kids?[4,6,7]:[4,5,6,7];
  const keep=[], gap=v.cap<=60?.85:.62, N=Math.min(v.cap,460), base=v.cap<=60?1.7:v.cap<=500?3:5.4;
  for(let t=0;t<N*14&&keep.length<N;t++){ const z=2.05+Math.pow(Math.random(),1.2)*Math.min(D*.85,24), w=Math.min(maxW,base+(z-2)*.6), x=(Math.random()*2-1)*w; if(keep.some(q=>Math.abs(q.x-x)<gap&&Math.abs(q.z-z)<gap)) continue;
    keep.push({x,z,fem:Math.random()<.52,h:1,ph:Math.random()*6.28,hand:Math.random(),phone:Math.random(),yaw:(Math.random()-.5)*.7,dz:Math.random(),r:z+Math.random()*D*.25}); }
  keep.sort((a,b)=>a.r-b.r).forEach((p,i)=>{ p.rank=i; }); R3.vppl=keep;
  keep.forEach((p,i)=>{ const h=vatHash(i+1); p.ci=(p.fem?F:M)[Math.floor(h*(p.fem?F:M).length)]; p.hue=HUES[Math.floor(vatHash(i*3.3+7)*HUES.length)]; p.lead=vatHash(i*5.1+2); p.vm=0; p.vs=.96+.08*vatHash(i*9.7);
    const set=p.fem?VAT_DANCE.f:VAT_DANCE.m; p.star=set[Math.floor(vatHash(i*2.7+4)*set.length)]; p.move=p.lead<.3?"twostep":p.lead<.78?"groove":p.star; p.up=p.lead<.42?"handsup":p.lead<.78?"pump":"wave"; p.rest=p.hand<.35?"drink":"idle"; p.off=Math.floor(vatHash(i*6.1)*4)*(p.move===p.star?4:2); });
};
function vatEnsure(){
  if(!VAT.ready||!R3.scene||!R3.vppl) return false;
  if(R3.vat&&R3.vat.scene===R3.scene) return true;
  const mob=vatMobile(); R3.vat={scene:R3.scene,st:vatStage(R3.scene,mob?40:110),near:mob?12:46,cap:mob?130:460,mob};
  VAT.rim.value=VAT.rim.value||new THREE.Color(); R3.ppl=R3.vppl; Object.values(R3.C||{}).forEach(m=>m.visible=false); if(R3.real) R3.real.forEach(d=>d.o.visible=false);
  return true;
}
const poseCrowdBase=poseCrowd;
poseCrowd=function(){
  if(!vatEnsure()){ if(VAT.failed) poseCrowdBase(); else Object.values(R3.C||{}).forEach(m=>m.visible=false); return; }
  const V=R3.vat, st=V.st, bp=S.J.beatPos||0, hype=S.hype||0, now=performance.now(), dt=Math.min(.1,(now-(V.t||now))/1000); V.t=now;
  st.forEach(l=>l.forEach(m=>m.count=0)); st.sh.count=0;
  const pal=R3.pal, day=R3.day; VAT.rim.value.copy(pal[((Math.floor(bp/8)%3)+3)%3]).multiplyScalar(day?.03:(.09+hype*.17+(S.beatFlash||0)*.1)); VAT.fill.value=day?.02:.045+hype*.03;
  const cp=R3.cam.position, shown=Math.min(V.cap,Math.round(R3.vppl.length*(S.crowd==null?1:S.crowd))), wreck=S.J.sync==="flam"||S.J.sync==="drift", up=hype>.62||S.burst>.3, phones=S.v.phones, live=(R3.camOv?R3.camOv.shot!=="drive"&&R3.camOv.shot!=="door":true);
  if(live){
    const list=[]; for(const p of R3.vppl){ if(p.rank>=shown) continue; const dx=p.x-cp.x, dz=p.z-cp.z, d=dx*dx+dz*dz; if(d<(cp.y<2.3?1.1:.4)) continue; p.d=d; list.push(p); }
    list.sort((a,b)=>a.d-b.d);
    list.forEach((p,i)=>{ const lod=i<V.near?0:1, dancing=p.dz<(S.dance==null?1:S.dance), film=phones&&p.phone<(S.filming||0), want=dancing&&up&&p.hand<(hype-.35)*1.5||S.burst>.3&&p.hand<.85;
      const b=(bp+p.off)+(wreck?p.ph*.35:(p.ph-3.14)*.025);
      // two-stage blend: rest -> dance -> hands up
      const tgt=!dancing?0:want?2:Math.min(1,.45+hype*.75); p.vm+=(tgt-p.vm)*Math.min(1,dt*(want?5:2.2)); let A,B,k;
      if(film&&!want){ A=vatRow("film",b); B=A; k=0; } else if(p.vm<=1){ A=vatRow(p.rest,b*.5+p.ph*3); B=vatRow(p.move,b); k=p.vm; } else { A=vatRow(p.move,b); B=vatRow(p.up,b); k=p.vm-1; }
      vatPut(st,p.ci,lod,p.x,0,p.z,Math.PI+Math.atan2(p.x*.55,p.z)*-1*.6+p.yaw*.5,p.vs,A,B,k,p.hue); });
    const bn=Math.round(R3.balcony.length*Math.min(1,(S.crowd||1)*1.15)); for(let i=0;i<bn;i++){ const p=R3.balcony[i], b=bp+p.o; vatPut(st,p.ci,1,p.x,p.y,p.z,p.yaw,p.s,vatRow(p.m,b),vatRow("handsup",b),up&&p.h<hype?.9:0,p.hue); }
  }
  vatActors(st,bp,now/1000,hype); st.sh.instanceMatrix.needsUpdate=true;
  st.forEach(l=>l.forEach(m=>{ m.visible=m.count>0; if(m.count){ m.instanceMatrix.needsUpdate=true; m.userData.a.needsUpdate=true; } }));
};
function vatSeat(x,y,z,yaw){ const i=R3.balcony.length+500; R3.balcony.push({x,y,z,yaw,ci:Math.floor(vatHash(i)*8),hue:HUES[Math.floor(vatHash(i*2.1)*8)],s:.97+.06*vatHash(i*3),o:Math.floor(vatHash(i*4)*8),h:vatHash(i*5),m:["groove","twostep","drink","groove"][Math.floor(vatHash(i*6)*4)]}); }
/* the DJ, your crew, bar staff, door and backstage people use the same characters */
const npcBase=npc; npc=function(scene){ const d=npcBase.apply(null,arguments); (scene.userData.npcs=scene.userData.npcs||[]).push(d); d.ci=Math.floor(vatHash((scene.userData.npcs.length)*3.7+d.x*1.3+d.z)*8); d.hue=d.role&&/security|door|bouncer/i.test(d.role)?0:HUES[Math.floor(vatHash(d.x*2.2+d.z*5+1)*8)]; if(d.role&&/security|door|bouncer/i.test(d.role)) d.ci=5; return d; };
const HERO=()=>{ const h=C.hero; if(h!=null) return h; try{ return avLook().body==="f"?1:7; }catch(e){ return 7; } };
function vatActors(st,bp,t,hype){
  const hidePrim=d=>{ if(!d||d.vatHid) return; d.vatHid=true; const ps=d.parts; for(const k in ps) ps[k].traverse?ps[k].traverse(o=>{ if(o.isMesh) o.layers.set(5); }):0; };
  for(const d of (R3.scene.userData.npcs||[])){ hidePrim(d); if(!d.grp.visible) continue; const dx=d.x-R3.cam.position.x, dz=d.z-R3.cam.position.z, dd=dx*dx+dz*dz; if(dd>900) continue;
    const face=d.lookAt!=null?d.lookAt:d.yaw, b=bp+Math.floor((d.ph||d.x)*2), talk=t*2+d.x; let A,B,k=0;
    if(d.fr){ A=vatRow("drink",b); B=vatRow(d.ph>3?"groove":"twostep",b); k=Math.min(1,.35+hype*.7); if(hype>.75&&Math.floor(bp/16+d.ph)%3===0){ A=B; B=vatRow("handsup",b); k=.9; } }
    else if(d.nod||d.warmTalk){ A=vatRow("talk",talk*1.05); B=A; } else if(d.wave){ A=vatRow("pump",b); B=vatRow("handsup",b); k=.5; } else if(d.clip){ A=vatRow("idle",talk); B=vatRow("dj",talk); k=.55; } else if(d.phone){ A=vatRow("film",talk*.3); B=A; }
    else { A=vatRow("idle",talk); B=vatRow("drink",talk*.5); k=(d.x*7%1+1)%1>.5?.8:.1; }
    vatPut(st,d.ci,dd<120?0:1,d.x,d.y||0,d.z,face,1,A,B,k,d.hue); }
  const dj=(d,ci,active)=>{ if(!d) return; hidePrim(d); if(!d.grp.visible) return; const hands=active&&(S.burst>.3||(S.djHands||0)>0); d.vm=(d.vm||0)+((hands?1:0)-(d.vm||0))*.12; const A=active?vatRow("dj",bp):vatRow("groove",bp), B=vatRow(active?"djup":"handsup",bp); vatPut(st,ci,0,d.x,R3.SH,-.2,0,1,A,B,d.vm,0); };
  dj(R3.djYou,HERO(),S.turn==="you"); if(R3.djThem) dj(R3.djThem,(HERO()+3+((S.legend&&S.legend.name.length)||0))%8===HERO()?(HERO()+1)%8:(HERO()+3+((S.legend&&S.legend.name.length)||0))%8,S.turn!=="you");
}
const poseNPCBase=poseNPC; poseNPC=function(d,t,fx,fz){ d.lookAt=fx!=null?Math.atan2(fx-d.x,fz-d.z):null; return poseNPCBase(d,t,fx,fz); };
addRealDancers=function(){ R3.real=[]; };
vatLoad();
