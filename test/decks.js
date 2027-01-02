/* ===================== DECKS: a playable club setup. Two players, four-channel mixer, real audio engine ===================== */
const DK=(()=>{
const T=THREE, D={ready:false, view:0, viewT:0, panT:0, pan:0, on:false, xf:.5, master:.8, booth:.7, fx:{type:0,beat:2,depth:.35,on:false}, live:null, tint:new T.Color(1,1,1)};
const RIGS={ a9:{n:"DJM-A9",ch:["3","1","2","4"],w:4.1,fx:1}, v10:{n:"DJM-V10",ch:["5","3","1","2","4","6"],w:5.35,fx:1}, x92:{n:"XONE:92",ch:["3","1","2","4"],w:4.1,x:1}, x96:{n:"XONE:96",ch:["5","3","1","2","4","6"],w:5.35,x:1} };
D.rig={mixer:"a9",n:2}; D.slide=0; D.focus=-1; D.guest=null;
let MW=4.1; const PW=3.3, PDp=4.5, MD=4.6, HT=.92, clampN=(x,a,b)=>x<a?a:x>b?b:x;
const HOT=["#26d07c","#ff7a1a","#2f7bff","#ffd400","#ff2e63","#19d3e6","#b44cff","#ff9ad5"];
const mats={}, geos={};
D.PX=(MW+PW)/2+.13; const deckX=i=>(i%2?1:-1)*(D.PX+(PW+.12)*Math.floor(i/2));

/* ---------- materials and textures ---------- */
function canvas(w,h){ const c=document.createElement("canvas"); c.width=w; c.height=h; return c; }
function tex(c,srgb=true){ const t=new T.CanvasTexture(c); if(srgb) t.encoding=T.sRGBEncoding; t.anisotropy=8; return t; }
function rr(g,x,y,w,h,r){ g.beginPath(); g.moveTo(x+r,y); g.arcTo(x+w,y,x+w,y+h,r); g.arcTo(x+w,y+h,x,y+h,r); g.arcTo(x,y+h,x,y,r); g.arcTo(x,y,x+w,y,r); g.closePath(); }
const F=(s,w=600)=>`${w} ${s}px "Space Grotesk","Helvetica Neue",Arial,sans-serif`;
function speckle(g,w,h,n,a){ for(let i=0;i<n;i++){ g.fillStyle=`rgba(${Math.random()<.5?"255,255,255":"0,0,0"},${Math.random()*a})`; g.fillRect(Math.random()*w,Math.random()*h,1.3,1.3); } }
function initMats(){
  const S=(o)=>new T.MeshStandardMaterial(o);
  mats.body=S({color:0x040405,roughness:.38,metalness:.15});
  mats.side=S({color:0x030304,roughness:.5,metalness:.1});
  mats.rubber=S({color:0x0c0c0e,roughness:.7,metalness:.05});
  mats.knob=S({color:0x060607,roughness:.42,metalness:.15});
  mats.cap=S({color:0x9aa0a8,roughness:.3,metalness:.95});
  mats.chrome=S({color:0xc9ced6,roughness:.18,metalness:1});
  mats.btn=S({color:0x101114,roughness:.38,metalness:.35}); mats.steel=S({color:0x15161a,roughness:.3,metalness:.9});
  mats.slot=new T.MeshBasicMaterial({color:0x020203});
  mats.white=new T.MeshBasicMaterial({color:0xe9ecf1});
  mats.glass=S({color:0x050608,roughness:.08,metalness:.6});
  mats.ledge=S({color:0x020203,roughness:.55,metalness:.1});
}
function slab(w,d,h,r,b){ const s=new T.Shape(), x=-w/2+b, y=-d/2+b, W=w-2*b, H=d-2*b; r=Math.max(.01,r-b);
  s.moveTo(x+r,y); s.lineTo(x+W-r,y); s.quadraticCurveTo(x+W,y,x+W,y+r); s.lineTo(x+W,y+H-r); s.quadraticCurveTo(x+W,y+H,x+W-r,y+H); s.lineTo(x+r,y+H); s.quadraticCurveTo(x,y+H,x,y+H-r); s.lineTo(x,y+r); s.quadraticCurveTo(x,y,x+r,y);
  const g=new T.ExtrudeGeometry(s,{depth:h-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:3,curveSegments:6}); g.rotateX(-Math.PI/2); g.translate(0,b,0); return g; }
function mesh(p,g,m,x,y,z){ const o=new T.Mesh(g,m); o.position.set(x,y,z); o.castShadow=o.receiveShadow=true; p.add(o); return o; }
function knobGeo(r,h){ const pts=[[0,h],[r*.78,h],[r*.86,h-.02],[r*.9,h*.35],[r,h*.3],[r*1.04,0]].map(a=>new T.Vector2(a[0],a[1])).reverse(); return new T.LatheGeometry(pts,28); }
function emissive(c,i=1){ const k=new T.Color(c).convertSRGBToLinear(); return new T.MeshStandardMaterial({color:k.clone().multiplyScalar(.05),roughness:.35,metalness:0,emissive:k,emissiveIntensity:i}); }
function hit(p,part,w,h,d,x,y,z){ const o=new T.Mesh(new T.BoxGeometry(w,h,d),mats.hit||(mats.hit=new T.MeshBasicMaterial({visible:false}))); o.position.set(x,y,z); o.userData.part=part; p.add(o); D.hits.push(o); return o; }

/* ---------- face plates (printed labels) ---------- */
const PX=300;
function plate(w,d,draw){ const c=canvas(Math.round(w*PX),Math.round(d*PX)), g=c.getContext("2d"); g.fillStyle="#090a0b"; g.fillRect(0,0,c.width,c.height);
  const gr=g.createLinearGradient(0,0,c.width,c.height); gr.addColorStop(0,"rgba(255,255,255,.05)"); gr.addColorStop(.5,"rgba(255,255,255,0)"); gr.addColorStop(1,"rgba(0,0,0,.18)"); g.fillStyle=gr; g.fillRect(0,0,c.width,c.height); speckle(g,c.width,c.height,26000,.03);
  const X=x=>(x+w/2)*PX, Z=z=>(z+d/2)*PX; g.textAlign="center"; g.textBaseline="middle";
  const t=(s,x,z,sz=20,col="#c7ccd4",wt=600)=>{ g.font=F(sz,wt); g.fillStyle=col; g.fillText(s,X(x),Z(z)); };
  const box=(x,z,bw,bd,r=.04,col="rgba(255,255,255,.16)",lw=2)=>{ rr(g,X(x-bw/2),Z(z-bd/2),bw*PX,bd*PX,r*PX); g.strokeStyle=col; g.lineWidth=lw; g.stroke(); };
  const line=(x1,z1,x2,z2,col="rgba(255,255,255,.22)",lw=2)=>{ g.strokeStyle=col; g.lineWidth=lw; g.beginPath(); g.moveTo(X(x1),Z(z1)); g.lineTo(X(x2),Z(z2)); g.stroke(); };
  draw({g,X,Z,t,box,line});
  for(const sx of [-1,1]) for(const sz of [-1,1]){ const x=X(sx*(w/2-.1)), y=Z(sz*(d/2-.1)); g.fillStyle="#26282c"; g.beginPath(); g.arc(x,y,11,0,7); g.fill(); g.strokeStyle="#000"; g.lineWidth=3; g.beginPath(); g.moveTo(x-6,y-4); g.lineTo(x+6,y+4); g.stroke(); } return tex(c); }

function buildPlayer(root,side,i){
  const P={i, side, x:deckX(i), led:{}, spin:0}, G=new T.Group(); G.position.set(P.x,0,0); root.add(G); P.group=G;
  mesh(G,slab(PW,PDp,HT,.14,.045),mats.body,0,0,0);
  const top=HT+.002;
  const pt=plate(PW-.12,PDp-.12,({g,t,box,line,X,Z})=>{
    t("HOT CUE",-1.02,-.84,17,"#b9c0ca"); "ABCDEFGH".split("").forEach((c,k)=>t(c,-1.2+k*.335,-.41,16,HOT[k]));
    t("CUE",-1.33,1.5,20,"#ffb347"); t("PLAY / PAUSE",-1.27,2.09,15,"#5be08c");
    t("TRACK SEARCH",-1.31,.38,13,"#aab1bb"); t("SEARCH",-1.31,.86,13,"#aab1bb");
    t("TEMPO",1.36,.13,16); box(.02,-.62,2.9,.34,.05,"rgba(255,255,255,.10)"); line(-1.56,-1.02,1.56,-1.02,"rgba(255,255,255,.14)",2); t("LOOP IN / OUT",-1.3,.02,12,"#8a919c"); t("VINYL SPEED",1.33,-.02,11,"#7d8490"); t("JOG MODE",.86,-.4,11,"#7d8490"); t("MASTER TEMPO",1.36,2.2,10,"#7d8490"); line(1.18,1.02,1.27,1.02,"#e9ecf1",3); line(1.45,1.02,1.54,1.02,"#e9ecf1",3);
    for(let k=0;k<=10;k++) line(1.5,.32+k*.14,1.5+(k%5?.05:.09),.32+k*.14,"rgba(255,255,255,.4)",2);
    t("−",1.56,.24,24); t("+",1.56,1.83,24); t("SYNC",1.33,-.36,14,"#aab1bb"); t("RANGE",1.33,2.05,14,"#aab1bb");
    t("CDJ-3000X",0.0,2.12,15,"#8a919c"); t(String(i+1),.52,2.11,30,"#e9ecf1",700); });
  const pl=new T.Mesh(new T.PlaneGeometry(PW-.12,PDp-.12),new T.MeshStandardMaterial({map:pt,roughness:.46,metalness:.45})); pl.rotation.x=-Math.PI/2; pl.position.y=top; pl.receiveShadow=true; G.add(pl);
  // raised back with the screen
  const w=new T.Group(); w.position.set(0,HT,-1.62); G.add(w); const ang=.42;
  const sh=new T.Shape(); sh.moveTo(-.62,0); sh.lineTo(.62,0); sh.lineTo(.62,.03); sh.lineTo(-.54,.56); sh.lineTo(-.62,.54); sh.closePath();
  const wg=new T.ExtrudeGeometry(sh,{depth:PW-.16,bevelEnabled:true,bevelSize:.02,bevelThickness:.03,bevelSegments:2}); wg.rotateY(-Math.PI/2); wg.translate((PW-.16)/2,0,0); mesh(w,wg,mats.side,0,0,0);
  const f=new T.Group(); f.position.set(0,.3,.035); f.rotation.x=ang; w.add(f);
  mesh(f,new T.BoxGeometry(2.5,.05,1.24),mats.glass,-.05,.02,0);
  P.scv=canvas(1024,540); P.stx=tex(P.scv); P.sm=new T.MeshBasicMaterial({map:P.stx,toneMapped:false}); const sc=new T.Mesh(new T.PlaneGeometry(2.36,1.16),P.sm); sc.rotation.x=-Math.PI/2; sc.position.set(-.05,.0475,0); f.add(sc);
  const bk=mesh(f,geos.kBig,mats.knob,1.36,.02,-.18); P.browse=bk; mesh(bk,geos.kLine,mats.white,0,.225,-.09);
  P.loadM=emissive("#dfe6ee",.22); mesh(f,geos.bWide,P.loadM,1.36,.03,.34); hit(f,{k:"load",d:i},.6,.3,1.1,1.36,.1,0);
  [-1.46].forEach(x=>[-.38,-.12,.14,.4].forEach((z,k)=>mesh(f,geos.bTiny,mats.btn,x-.02,.03,z)));
  // hot cues
  P.pads=HOT.map((c,k)=>{ const m=emissive(c,.16); mesh(G,geos.padB,mats.btn,-1.2+k*.335,HT,-.62); const b=mesh(G,geos.pad,m,-1.2+k*.335,HT+.03,-.62); hit(G,{k:"hot",d:i,n:k},.32,.2,.3,-1.2+k*.335,HT+.06,-.62); return m; });
  // jog wheel
  const J=new T.Group(); J.position.set(-.02,HT,.78); G.add(J); P.jog=J; const R=.99;
  mesh(J,new T.CylinderGeometry(R+.06,R+.09,.05,64),mats.side,0,.02,0);
  P.ringM=new T.MeshBasicMaterial({color:0x19d3e6,toneMapped:false}); const ring=new T.Mesh(new T.TorusGeometry(R+.035,.012,8,96),P.ringM); ring.rotation.x=Math.PI/2; ring.position.y=.052; J.add(ring);
  const rot=new T.Group(); J.add(rot); P.rot=rot;
  mesh(rot,new T.LatheGeometry([[R*.8,.15],[R*.86,.172],[R*.93,.165],[R*.985,.12],[R,.05],[R,.02]].map(a=>new T.Vector2(a[0],a[1])).reverse(),96),mats.steel,0,0,0);
  const dim=new T.InstancedMesh(new T.SphereGeometry(.034,10,7),mats.rubber,48), m4=new T.Matrix4(); for(let k=0;k<48;k++){ const a=k/48*6.2832; m4.makeScale(1,.4,1); m4.setPosition(Math.cos(a)*R*.9,.165,Math.sin(a)*R*.9); dim.setMatrixAt(k,m4); } rot.add(dim);
  mesh(J,new T.CylinderGeometry(R*.8,R*.8,.15,72),mats.platter||(mats.platter=new T.MeshStandardMaterial({map:platterTex(),roughness:.42,metalness:.6})),0,.075,0);
  mesh(J,new T.CylinderGeometry(.4,.4,.02,48),mats.chrome,0,.152,0);
  P.dcv=canvas(256,256); P.dtx=tex(P.dcv); const dp=new T.Mesh(new T.CircleGeometry(.375,48),new T.MeshBasicMaterial({map:P.dtx,toneMapped:false})); dp.rotation.x=-Math.PI/2; dp.position.y=.164; J.add(dp);
  hit(G,{k:"jog",d:i},2.1,.24,2.1,-.02,HT+.1,.78);
  // transport
  const round=(z,col,k)=>{ mesh(G,geos.bRing,mats.steel,-1.3,HT,z); const m=emissive(col,.4); mesh(G,geos.bRound,mats.btn,-1.3,HT,z); const gr=mesh(G,geos.bGlow,m,-1.3,HT+.085,z); gr.castShadow=false; mesh(G,k==="cue"?geos.symC:geos.symP,m,-1.3,HT+.094,z).castShadow=false; hit(G,{k,d:i},.52,.24,.5,-1.3,HT+.08,z); return m; };
  P.cueM=round(1.22,"#ff9a1f","cue"); P.playM=round(1.8,"#22e06b","play");
  [[.2,"prev","next"],[.68,"rew","fwd"]].forEach(([z,a,b])=>{ mesh(G,geos.bSm,mats.btn,-1.43,HT,z); mesh(G,geos.bSm,mats.btn,-1.17,HT,z); hit(G,{k:a,d:i},.26,.2,.24,-1.43,HT+.05,z); hit(G,{k:b,d:i},.26,.2,.24,-1.17,HT+.05,z); });
  P.loopM=emissive("#ff9a1f",.35); mesh(G,geos.bWide,P.loopM,-1.3,HT,-.16); hit(G,{k:"loop",d:i},.5,.2,.24,-1.3,HT+.06,-.16);
  P.syncM=emissive("#e9ecf1",.2); mesh(G,geos.bWide,P.syncM,1.33,HT,-.16); hit(G,{k:"sync",d:i},.5,.2,.26,1.33,HT+.06,-.16);
  P.mtM=emissive("#ff2e63",.2); mesh(G,geos.bSm,P.mtM,1.33,HT,1.93); hit(G,{k:"range",d:i},.4,.2,.26,1.33,HT+.06,1.93);
  // tempo
  mesh(G,new T.BoxGeometry(.05,.01,1.5),mats.slot,1.36,HT+.004,1.02); P.tempo=mesh(G,geos.fcap,mats.knob,1.36,HT+.02,1.02); mesh(P.tempo,new T.BoxGeometry(.3,.01,.018),mats.white,0,.105,0); hit(G,{k:"tempo",d:i},.5,.3,1.75,1.36,HT+.1,1.02);
  return P;
}
function platterTex(){ const c=canvas(512,512), g=c.getContext("2d"); g.fillStyle="#0b0c0e"; g.fillRect(0,0,512,512);
  if(g.createConicGradient){ const cg=g.createConicGradient(.6,256,256); for(let k=0;k<=8;k++) cg.addColorStop(k/8, k%2? "rgba(255,255,255,.11)" : "rgba(0,0,0,.25)"); g.fillStyle=cg; g.fillRect(0,0,512,512); }
  for(let r=90;r<256;r+=2.6){ g.strokeStyle=`rgba(${(r|0)%2?"255,255,255":"0,0,0"},${.05+Math.random()*.09})`; g.lineWidth=1.1; g.beginPath(); g.arc(256,256,r,0,7); g.stroke(); } return tex(c); }

/* ---------- mixer ---------- */
let CHX=[-1.2,-.52,.16,.84]; const KZ={trim:-1.66,hi:-1.14,mid:-.62,low:-.1,color:.45};
function buildMixer(root){
  const RG=RIGS[D.rig.mixer], CHN=RG.ch, nc=CHN.length, half=MW/2, X0=RG.x, FXC=half-.49, L0=-half+.27; CHX=CHN.map((_,i)=>-half+.85+i*.68); const mid=(CHX[0]+CHX[nc-1])/2; const M={ch:[],knobs:{},mid}, G=new T.Group(); root.add(G); M.group=G;
  mesh(G,slab(MW,MD,HT+.06,.14,.045),mats.body,0,0,0); const h=HT+.06;
  const pt=plate(MW-.12,MD-.12,({t,box,line,g,X,Z})=>{
    CHX.forEach((x,c)=>{ box(x,-.02,.62,4.2,.05,"rgba(255,255,255,.09)"); t(CHN[c],x,-2.0,34,"#ffffff",700);
      [["TRIM",-1.37],["HI",-.85],["MID",-.33],["LOW",.19],[X0?"VCF":"COLOR",.74]].forEach(a=>t(a[0],x-.05,a[1],14,"#d3d8df")); if(X0){ g.fillStyle=c%2?"rgba(47,123,255,.10)":"rgba(255,46,99,.09)"; g.fillRect(X(x-.31),Z(-2.12),.62*PX,4.2*PX); }
      for(let k=0;k<=8;k++) line(x-.2,1.12+k*.105,x-.12,1.12+k*.105,"rgba(255,255,255,.35)",2); });
    t("MIC",L0,-2.0,15,"#aab1bb"); t("PHONES",L0,1.55,13,"#aab1bb"); t(RG.n,FXC,-2.08,22,"#e9ecf1",700);
    t("MASTER",FXC-.2,-1.37,14); t("BOOTH",FXC+.22,-1.37,14); t(X0?"FILTER":"BEAT FX",FXC,-1.16,16,"#19d3e6"); t("BEAT",FXC-.2,.16,14); t("EFFECT",FXC+.22,.16,14); t("LEVEL / DEPTH",FXC,1.03,14); t("ON / OFF",FXC,1.92,15);
    t("A",mid-.68,2.12,18,"#aab1bb"); t("B",mid+.68,2.12,18,"#aab1bb"); });
  const pl=new T.Mesh(new T.PlaneGeometry(MW-.12,MD-.12),new T.MeshStandardMaterial({map:pt,roughness:.42,metalness:.5})); pl.rotation.x=-Math.PI/2; pl.position.y=h+.002; pl.receiveShadow=true; G.add(pl);
  const knob=(part,x,z,big)=>{ const k=new T.Group(); k.position.set(x,h,z); G.add(k); mesh(k,big?geos.kBig:geos.kEq,mats.knob,0,0,0); mesh(k,big?geos.kCapB:geos.kCap,big?mats.cap:X0&&part.n==='low'?mats.xr:X0&&part.n==='color'?mats.xb:mats.capD,0,big?.2:.19,0); mesh(k,geos.kLine,mats.white,0,big?.225:.215,big?-.12:-.085); hit(G,part,.44,.4,.46,x,h+.12,z); return k; };
  CHX.forEach((x,c)=>{ const ch={leds:[]}; for(const n in KZ) ch[n]=knob({k:"knob",c,n},x-.05,KZ[n]);
    ch.cueM=emissive("#ff9a1f",.15); mesh(G,geos.bWide,ch.cueM,x-.05,h,.92);
    mesh(G,new T.BoxGeometry(.045,.01,.95),mats.slot,x-.05,h+.004,1.54); ch.fader=mesh(G,geos.fcap,mats.cap,x-.05,h+.02,1.9); mesh(ch.fader,new T.BoxGeometry(.3,.01,.018),mats.slot,0,.105,0); hit(G,{k:"fader",c},.5,.3,1.2,x-.05,h+.1,1.54);
    for(let k=0;k<12;k++){ const m=new T.MeshBasicMaterial({color:0x14161a,toneMapped:false}); mesh(G,geos.led,m,x+.23,h+.004,.2-k*.125).castShadow=false; ch.leds.push(m); }
    M.ch.push(ch); });
  [-1.55,-1.05,-.55,-.05].forEach(z=>knob({k:"none"},L0,z)); 
  M.masterK=knob({k:"knob",n:"master"},FXC-.2,-1.68); M.boothK=knob({k:"none"},FXC+.22,-1.68);
  mesh(G,new T.BoxGeometry(.86,.04,.62),mats.glass,FXC,h+.01,-.68); M.fcv=canvas(344,240); M.ftx=tex(M.fcv); const fs=new T.Mesh(new T.PlaneGeometry(.78,.545),new T.MeshBasicMaterial({map:M.ftx,toneMapped:false})); fs.rotation.x=-Math.PI/2; fs.position.set(FXC,h+.033,-.68); G.add(fs);
  M.beatK=knob({k:"knob",n:"beat"},FXC-.2,-.12); M.fxK=knob({k:"knob",n:"fxsel"},FXC+.22,-.12); M.depthK=knob({k:"knob",n:"depth"},FXC,.66,true);
  M.fxM=emissive("#2a8cff",.3); mesh(G,geos.bBigB,mats.steel,FXC,h,1.5); mesh(G,geos.bBig,M.fxM,FXC,h+.02,1.5); hit(G,{k:"fxon"},.6,.3,.55,FXC,h+.08,1.5);
  M.mled=[0,1].map(s=>Array.from({length:14},(_,k)=>{ const m=new T.MeshBasicMaterial({color:0x14161a,toneMapped:false}); mesh(G,geos.led,m,1.1+s*.0,h+.004,99); return m; }));
  mesh(G,new T.BoxGeometry(1.1,.01,.045),mats.slot,mid,h+.004,2.11); M.xf=mesh(G,geos.xcap,mats.cap,mid,h+.02,2.11); hit(G,{k:"xf"},1.45,.3,.34,mid,h+.1,2.11);
  return M;
}
function initGeos(){
  mats.capD=new T.MeshStandardMaterial({color:0x2a2c30,roughness:.35,metalness:.5}); mats.xr=new T.MeshStandardMaterial({color:0x8a1420,roughness:.4,metalness:.2}); mats.xb=new T.MeshStandardMaterial({color:0x14408a,roughness:.4,metalness:.2});
  geos.kEq=knobGeo(.145,.19); geos.kBig=knobGeo(.2,.2); geos.kCap=new T.CylinderGeometry(.105,.11,.02,28); geos.kCapB=new T.CylinderGeometry(.15,.156,.02,32); geos.kLine=new T.BoxGeometry(.02,.012,.09);
  geos.fcap=slab(.32,.2,.1,.04,.02); geos.xcap=slab(.2,.3,.1,.04,.02); geos.pad=slab(.25,.11,.05,.03,.012); geos.padB=slab(.295,.17,.05,.04,.015); geos.bWide=slab(.3,.12,.05,.035,.014); geos.bGlow=new T.TorusGeometry(.172,.012,8,48); geos.bGlow.rotateX(Math.PI/2); geos.symP=new T.CircleGeometry(.062,3); geos.symP.rotateX(-Math.PI/2); geos.symC=new T.RingGeometry(.035,.055,24); geos.symC.rotateX(-Math.PI/2); geos.bBigB=slab(.42,.36,.05,.07,.02); geos.bSm=slab(.2,.17,.055,.04,.015); geos.bTiny=slab(.16,.13,.04,.03,.012); geos.bBig=slab(.34,.28,.06,.05,.02);
  geos.bRound=new T.CylinderGeometry(.185,.195,.09,40); geos.bRound.translate(0,.045,0); geos.bRing=new T.CylinderGeometry(.225,.235,.05,40); geos.bRing.translate(0,.025,0); geos.led=new T.BoxGeometry(.055,.012,.085);
}
function build(renderer){
  if(D.ready) return; initMats(); initGeos(); D.hits=[]; D.R=renderer; D.scene=new T.Scene(); D.cam=new T.PerspectiveCamera(46,1.78,.1,60);
  const root=new T.Group(); D.scene.add(root); D.root=root; table();
  // booth top the gear sits on
  const lg=mesh(D.scene,new T.BoxGeometry(40,.3,6.6),mats.ledge,0,-.17,.3); lg.castShadow=false;
  lived();
  D.keyL=new T.SpotLight(0xfff4e6,.8,40,.75,.8,1); D.keyL.position.set(-4.5,11,3.5); D.keyL.target.position.set(0,0,0); D.keyL.castShadow=true; D.keyL.shadow.mapSize.set(2048,2048); D.keyL.shadow.bias=-.0006; D.keyL.shadow.camera.near=4; D.keyL.shadow.camera.far=22; D.scene.add(D.keyL,D.keyL.target);
  D.hemi=new T.HemisphereLight(0xcfd8ff,0x08080a,.28); D.scene.add(D.hemi);
  D.rimL=new T.PointLight(0xff2e63,.9,16,1.6); D.rimL.position.set(-6,3,-5); D.rimR=new T.PointLight(0x2ad1ff,.9,16,1.6); D.rimR.position.set(6,3,-5); D.scene.add(D.rimL,D.rimR);
  D.ray=new T.Raycaster(); D.ready=true;
}
/* a booth people have actually played in: stickers, tape and cables */
let woodT=null; function wood(){ if(woodT) return woodT; const c=canvas(2048,64), g=c.getContext("2d"); g.fillStyle="#b9793f"; g.fillRect(0,0,2048,64); for(let i=0;i<260;i++){ g.strokeStyle=`rgba(${Math.random()<.6?"70,34,10":"232,178,112"},${.05+Math.random()*.16})`; g.lineWidth=.6+Math.random()*1.6; const y=Math.random()*64; g.beginPath(); g.moveTo(0,y); for(let x=0;x<=2048;x+=64) g.lineTo(x,y+Math.sin(x*.004+i)*3); g.stroke(); } return woodT=tex(c); }
/* the front of the booth: a ledge with light bars, the room's name cut out of wood, an effects box, and far too many cables */
function front(name,cols,o={}){ if(D.fr){ D.scene.remove(D.fr); D.fr.traverse(o=>{ if(o.geometry) o.geometry.dispose(); if(o.material&&o.material.map&&o.material.map!==woodT) o.material.map.dispose(); }); } const G=D.fr=new T.Group(); D.scene.add(G); const S=o=>new T.MeshStandardMaterial(o), add=(g,m,x,y,z,rx=0,ry=0)=>{ const o=new T.Mesh(g,m); o.position.set(x,y,z); o.rotation.set(rx,ry,0); o.castShadow=o.receiveShadow=true; G.add(o); return o; }, B=(w,h,d)=>new T.BoxGeometry(w,h,d);
  const blk=S({color:0x0c0b0c,roughness:.62,metalness:.15}), c1=new T.Color(cols[0]), c2=new T.Color(cols[1]||cols[0]);
  D.ldg=1.26; add(B(34,1.28,.9),blk,0,.62,-3.05); add(B(34,.2,.16),blk,0,1.34,-3.5); add(B(34,.03,.3),S({color:0x15151a,roughness:.16,metalness:.85}),0,1.455,-3.5);
  const bar=D.barC=new T.MeshBasicMaterial({color:c1,toneMapped:false}), wht=D.barM=new T.MeshBasicMaterial({color:0xfff3de,toneMapped:false}); add(B(18.6,.075,.06),bar,0,1.51,-3.44).castShadow=false; add(B(18.6,.022,.03),wht,0,1.3,-3.405).castShadow=false;
  { const k=canvas(64,128), q=k.getContext("2d"), gr=q.createLinearGradient(0,0,0,128); gr.addColorStop(0,"rgba(255,255,255,0)"); gr.addColorStop(.5,"rgba(255,255,255,.55)"); gr.addColorStop(1,"rgba(255,255,255,0)"); q.fillStyle=gr; q.fillRect(0,0,64,128); D.barG=new T.MeshBasicMaterial({map:tex(k),color:c1,transparent:true,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false}); const p=new T.Mesh(new T.PlaneGeometry(18.9,.85),D.barG); p.position.set(0,1.5,-3.36); G.add(p); }
  const gl=new T.PointLight(c1.getHex(),1,9,1.6); gl.position.set(-4.4,1.9,-2.5); const g2=gl.clone(); g2.position.x=4.4; G.add(gl,g2); D.gl=[gl,g2]; { const h={}; c1.getHSL(h); D.barBase=new T.Color().setHSL(h.s<.25||h.l>.8?.9:h.h,1,.5).convertSRGBToLinear(); }
  // the room's name, printed small on the booth
  { const k=canvas(1024,128), q=k.getContext("2d"); let z=92; const t=String(name||"THE RESIDENCY").toUpperCase(), ft=()=>"700 "+z+"px Anton, Impact, sans-serif"; q.font=ft(); while(q.measureText(t).width>980){ z-=4; q.font=ft(); } q.textAlign="center"; q.textBaseline="middle"; q.fillStyle="#fff"; q.fillText(t,512,68); const p=new T.Mesh(new T.PlaneGeometry(2.3,.2875),new T.MeshBasicMaterial({map:tex(k),color:0xcfd4dc,transparent:true,depthWrite:false,toneMapped:false})); p.rotation.x=-Math.PI/2; p.position.set(-2.35,D.ldg+.01,-2.78); G.add(p); }
  // the effects box
  D.hits=D.hits.filter(h=>h.userData.part.k!=="rmx"); const fx=new T.Group(); fx.position.set(1.15,D.ldg,-2.96); fx.rotation.x=.34; G.add(fx); hit(fx,{k:"rmx"},1.9,.8,1.1,0,.35,0); const A=(g,m,x,y,z,rx=0)=>{ const o=new T.Mesh(g,m); o.position.set(x,y,z); o.rotation.x=rx; o.castShadow=true; fx.add(o); return o; }; A(B(1.75,.34,.98),S({color:0x0e0e11,roughness:.34,metalness:.7}),0,.16,0); A(B(1.68,.02,.92),S({color:0x15151a,roughness:.5,metalness:.4}),0,.34,0); [[0x0,0]].forEach(()=>{ for(let i=0;i<4;i++){ A(geos.kEq,mats.knob,-.66+i*.3,.35,-.2); A(geos.kCap,mats.cap,-.66+i*.3,.54,-.2); } for(let i=0;i<4;i++) A(geos.bSm,emissive([cols[0],cols[1]||cols[0],"#ffffff","#ff9a1f"][i],.9),-.66+i*.3,.35,.24); }); A(new T.CylinderGeometry(.29,.3,.07,40),mats.chrome,.57,.37,.08); D.fxD=A(new T.TorusGeometry(.22,.028,10,40),new T.MeshBasicMaterial({color:0x3a9aff,toneMapped:false}),.57,.42,.08,Math.PI/2); A(new T.CylinderGeometry(.13,.13,.1,30),S({color:0x0a1a30,roughness:.2,metalness:.5}),.57,.4,.08);
  // two cables and a gooseneck light each side, and that's it
  { const cb=S({color:0x060607,roughness:.5,metalness:.2}); for(const x of [-6.1,6.1]){ const q=new T.CatmullRomCurve3([new T.Vector3(x,1.27,-2.9),new T.Vector3(x,2.,-2.95),new T.Vector3(x*.9,2.35,-2.7),new T.Vector3(x*.78,2.1,-2.3)]); const o=new T.Mesh(new T.TubeGeometry(q,30,.022,8),cb); o.castShadow=true; G.add(o); add(new T.CylinderGeometry(.05,.07,.16,16),cb,x*.77,2.04,-2.26,.5); } for(const [x,w] of [[-3.4,-.8],[3.6,.9],[.4,1.2]]){ const q=new T.CatmullRomCurve3([new T.Vector3(x,1,-2.26),new T.Vector3(x+w*.2,1.36,-2.5),new T.Vector3(x+w*.6,1.29,-2.75),new T.Vector3(x+w,1.28,-3.2)]); const o=new T.Mesh(new T.TubeGeometry(q,24,.028,7),cb); o.castShadow=true; G.add(o); } }
  if(D.env) G.traverse(o=>{ if(o.material&&o.material.isMeshStandardMaterial) o.material.envMapIntensity=.45; }); solid(); }
function lived(){ const c=canvas(1024,1024), g=c.getContext("2d"), S=[["ONE MORE","#ffd400","#111"],["NO REQUESTS","#ff2e63","#fff"],["RESIDENT","#f2ede4","#111"],["STILL HERE","#19d3e6","#111"],["6AM CLUB","#111","#ff8a3d"],["BASS FACE","#b44cff","#fff"],["LOW END","#26d07c","#111"],["WRONG SPEED","#fff","#d8231f"],["B2B2B","#2f7bff","#fff"]]; S.forEach(([t,b,f],i)=>{ const x=(i%3)*341+170, y=Math.floor(i/3)*341+170, rd=i%2; g.save(); g.translate(x,y); g.fillStyle="rgba(255,255,255,.9)"; if(rd){ g.beginPath(); g.arc(0,0,156,0,7); g.fill(); g.fillStyle=b; g.beginPath(); g.arc(0,0,143,0,7); g.fill(); } else { rr(g,-160,-78,320,156,26); g.fill(); g.fillStyle=b; rr(g,-148,-66,296,132,18); g.fill(); } g.fillStyle=f; let k=74; g.font="800 "+k+"px Anton, Impact, sans-serif"; while(g.measureText(t).width>250) g.font="800 "+(k-=3)+"px Anton, Impact, sans-serif"; g.textAlign="center"; g.textBaseline="middle"; g.fillText(t,0,4); g.globalAlpha=.3; g.globalCompositeOperation="destination-out"; for(let j=0;j<26;j++) g.fillRect((Math.random()-.5)*310,(Math.random()-.5)*300,Math.random()*34,2+Math.random()*3); g.restore(); }); const t=tex(c), m=new T.MeshStandardMaterial({map:t,alphaTest:.5,roughness:.6}); [[-5.6,-2.62,.3,0],[-3.1,-2.66,-.2,1],[-1.1,-2.6,.12,2],[.7,-2.66,-.1,3],[2.7,-2.6,.25,4],[4.9,-2.64,-.3,5]].forEach(([x,z,a,i])=>{ const p=new T.PlaneGeometry(.74,.74), u=p.attributes.uv; for(let k=0;k<4;k++) u.setXY(k,(i%3+u.getX(k))/3,1-(Math.floor(i/3)+1-u.getY(k))/3); const o=new T.Mesh(p,m); o.rotation.set(-Math.PI/2,0,a); o.position.set(x,-.012,z); o.receiveShadow=true; D.scene.add(o); });
  const cb=new T.MeshStandardMaterial({color:0x09090b,roughness:.5}); [[-3.6,-1.2],[-3.2,1.1],[3.5,-.4],[3.9,2.2],[-.6,-2.4],[.5,3]].forEach(([x,b],i)=>{ const q=new T.CatmullRomCurve3([new T.Vector3(x,.5,-2.3),new T.Vector3(x+b*.3,.05,-2.62),new T.Vector3(x+b,.02,-2.5-.1*(i%3)),new T.Vector3(x+b*1.7,.04,-2.78),new T.Vector3(x+b*2.1,.02,-3.1)]); const o=new T.Mesh(new T.TubeGeometry(q,26,.035,7),cb); o.castShadow=true; D.scene.add(o); }); }
/* put this rig on the table. Solo: four channels. Back to back: six players into six channels */
function table(){ const r=D.root; D.hits=[]; while(r.children.length){ const c=r.children[0]; r.remove(c); c.traverse(o=>{ if(o.isMesh&&o.material&&o.material.map&&o.material.map.dispose&&o.material!==mats.platter) o.material.map.dispose(); }); } MW=RIGS[D.rig.mixer].w; D.PX=(MW+PW)/2+.13; D.P=[]; for(let i=0;i<D.rig.n;i++) D.P.push(buildPlayer(r,i%2?1:-1,i)); D.M=buildMixer(r); D.sol=0; if(D.env) D.scene.traverse(o=>{ if(o.material&&o.material.isMeshStandardMaterial) o.material.envMapIntensity=o.material.metalness>.7?.9:.5; }); }
function setRig(o){ const m=RIGS[o.mixer]?o.mixer:"a9", n=o.n||2; if(D.rig.mixer===m&&D.rig.n===n) return; D.rig={mixer:m,n}; D.focus=-1; if(D.ready) table(); }
/* reflections come from the room you are playing in */
function setRoom(img,pal){
  const s=new T.Scene(), q=(w,h,m,x,y,z,ry=0,rx=0)=>{ const o=new T.Mesh(new T.PlaneGeometry(w,h),m); o.position.set(x,y,z); o.rotation.set(rx,ry,0); s.add(o); };
  const B=(c,k=1)=>new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(k),side:2});
  s.background=new T.Color(0x030304);
  if(img){ const t=new T.Texture(img); t.encoding=T.sRGBEncoding; t.needsUpdate=true; q(20,11.2,new T.MeshBasicMaterial({map:t,side:2,color:0x666666}),0,4,-8); q(20,11.2,new T.MeshBasicMaterial({map:t,side:2,color:0x333333}),0,9,-2,0,Math.PI/2); }
  q(8,.3,B(0xffffff,2.4),0,8,3,0,Math.PI/2); q(14,.22,B(pal[0],4),0,2.2,-7); q(.5,5,B(pal[0],1.5),-10,4,0,Math.PI/2); q(.5,5,B(pal[1]||pal[0],1.5),10,4,0,-Math.PI/2);
  const pm=new T.PMREMGenerator(D.R); if(D.env) D.env.dispose(); D.env=pm.fromScene(s,.03); D.scene.environment=D.env.texture; pm.dispose(); D.scene.traverse(o=>{ if(o.material&&o.material.isMeshStandardMaterial) o.material.envMapIntensity=o.material.metalness>.7?.9:.5; });
  D.rimL.color.set(pal[0]); D.rimR.color.set(pal[1]||pal[0]);
}

/* ===================== AUDIO ENGINE ===================== */
const WK=`class P extends AudioWorkletProcessor{constructor(){super();this.L=null;this.R=null;this.n=0;this.p=0;this.r=0;this.t=0;this.k=.02;this.s=0;this.sv=0;this.lp=null;this.q=1;this.c=0;
this.port.onmessage=e=>{const m=e.data;if(m.load){this.L=m.L;this.R=m.R;this.n=m.L.length;this.q=m.sr/sampleRate;this.p=m.p||0;this.t=0;this.r=0;this.lp=null;}if(m.t!==undefined){this.t=m.t;this.k=m.k||.02;}if(m.p!==undefined&&!m.load)this.p=m.p;if(m.o)this.p+=m.o;if(m.lp!==undefined)this.lp=m.lp;if(m.s!==undefined){this.s=m.s;this.sv=m.sv||0;}};}
process(_,o){const a=o[0][0],b=o[0][1]||a;if(this.L){const L=this.L,R=this.R,N=this.n-3;for(let i=0;i<a.length;i++){const w=this.s?this.sv:this.t;this.r+=(w-this.r)*(this.s?.012:this.k);const p=this.p,j=p|0;
if(j>=1&&j<N&&Math.abs(this.r)>1e-4){const f=p-j,h=(X)=>{const y0=X[j-1],y1=X[j],y2=X[j+1],y3=X[j+2],c1=.5*(y2-y0),c2=y0-2.5*y1+2*y2-.5*y3,c3=.5*(y3-y0)+1.5*(y1-y2);return((c3*f+c2)*f+c1)*f+y1;};const g=Math.min(1,Math.abs(this.r)*4);a[i]=h(L)*g;b[i]=h(R)*g;}else{a[i]=0;b[i]=0;}
let q=p+this.r*this.q;if(this.lp&&!this.s&&q>=this.lp[1])q-=this.lp[1]-this.lp[0];if(q<0)q=0;if(q>N){q=N;this.t=0;}this.p=q;}}
if(++this.c%4===0)this.port.postMessage([this.p,this.r]);return true;}}registerProcessor("he-deck",P);
class R extends AudioWorkletProcessor{constructor(){super();this.N=Math.ceil(sampleRate*9);this.b=[new Float32Array(this.N),new Float32Array(this.N)];this.w=0;this.L=0;this.nl=0;this.s=0;this.t=0;this.p=0;this.g=0;this.up=1;this.ut=1;this.on=0;
this.port.onmessage=e=>{const m=e.data;if(m.roll!==undefined){const n=Math.round(m.roll);if(n>0&&!this.on){this.on=1;this.s=this.w;this.t=0;this.p=0;this.L=n;this.nl=n;this.up=1;}else if(n>0)this.nl=n;else this.on=0;}if(m.up!==undefined)this.ut=m.up;};}
process(I,O){const i=I[0],o=O[0],l=i[0],r=i[1]||i[0],N=this.N,B=this.b;for(let k=0;k<o[0].length;k++){const a=l?l[k]:0,b=r?r[k]:0;if(!this.on||this.t<sampleRate*4.2){B[0][this.w]=a;B[1][this.w]=b;this.w=(this.w+1)%N;}
if(this.on){this.up+=(this.ut-this.up)*.00002;if(this.p>=this.L){this.p-=this.L;this.L=this.nl;if(this.p>=this.L)this.p%=this.L;}const live=this.t<this.L&&this.up<1.001,e=Math.min(1,this.p/90,(this.L-this.p)/90),q=this.s+this.p,j=Math.floor(q),f=q-j,x=c=>B[c][j%N]*(1-f)+B[c][(j+1)%N]*f;o[0][k]=live?a:x(0)*e;o[1][k]=live?b:x(1)*e;this.p+=this.up;this.t++;this.g=0;}
else{this.g=Math.min(1,this.g+.004);this.up=1;o[0][k]=a*this.g;o[1][k]=b*this.g;}}return true;}}registerProcessor("he-rmx",R);`;
const mk=(i)=>({i, tr:null, playing:false, rate:1, tempo:0, range:.08, pos:0, posT:0, vr:0, cue:0, hot:Array(8).fill(null), loop:null, sync:false, cueHeld:false, ch:{trim:.5,hi:.5,mid:.5,low:.5,color:.5,fader:0}, node:null});
D.decks=[0,1,2,3,4,5].map(mk); D.decks[0].ch.fader=1;
const deckOfCh=c=>{ const i=RIGS[D.rig.mixer].ch.length===6?[4,2,0,1,3,5][c]:[2,0,1,3][c]; return i<D.rig.n?i:-1; }, inPlay=()=>D.decks.slice(0,D.rig.n);
const other=d=>inPlay().filter(o=>o!==d&&o.tr&&o.playing).sort((a,b)=>audible(b)-audible(a))[0]||D.decks[d.i%2?d.i-1:d.i+1];
async function audio(){
  if(D.ctx) return D.ctx; A.ctx=A.ctx||new (window.AudioContext||window.webkitAudioContext)(); const x=A.ctx; try{ await x.resume(); }catch(e){}
  const u=URL.createObjectURL(new Blob([WK],{type:"application/javascript"})); await x.audioWorklet.addModule(u);
  const mg=x.createGain(), lim=x.createDynamicsCompressor(); lim.threshold.value=-3; lim.knee.value=2; lim.ratio.value=16; lim.attack.value=.002; lim.release.value=.12; D.out=x.createGain(); D.bus=mg; const mx=D.rmx=new AudioWorkletNode(x,"he-rmx",{numberOfInputs:1,outputChannelCount:[2]}), bh=D.bhp=x.createBiquadFilter(); bh.type="highpass"; bh.frequency.value=12; bh.Q.value=.9; mg.connect(bh).connect(mx); D.fxin=mx;
  // beat fx send on the whole mix: echo, reverb, filter roll
  const dry=x.createGain(), wet=x.createGain(), dl=x.createDelay(4), fb=x.createGain(), hp=x.createBiquadFilter(); hp.type="highpass"; hp.frequency.value=220; wet.gain.value=0; fb.gain.value=.55; mx.connect(dry).connect(lim); mx.connect(D.send=x.createGain()); D.send.gain.value=0; D.send.connect(dl); dl.connect(hp).connect(fb).connect(dl); hp.connect(wet).connect(lim);
  const cv=x.createConvolver(), n=x.sampleRate*2.2|0, ir=x.createBuffer(2,n,x.sampleRate); for(let c=0;c<2;c++){ const d=ir.getChannelData(c); for(let i=0;i<n;i++) d[i]=(Math.random()*2-1)*Math.pow(1-i/n,2.6); } cv.buffer=ir; D.rsend=x.createGain(); D.rsend.gain.value=0; const rg=x.createGain(); rg.gain.value=.5; mx.connect(D.rsend).connect(cv).connect(rg).connect(lim);
  Object.assign(D,{dry,wet,dl,fb,lim}); lim.connect(D.out); D.man=x.createAnalyser(); D.man.fftSize=1024; D.out.connect(D.man);
  D.decks.forEach(d=>{ const nd=new AudioWorkletNode(x,"he-deck",{numberOfInputs:0,outputChannelCount:[2]}); d.node=nd; nd.port.onmessage=e=>{ d.pos=e.data[0]; d.vr=e.data[1]; d.posT=performance.now(); };
    const f=(t,fr,q)=>{ const b=x.createBiquadFilter(); b.type=t; b.frequency.value=fr; if(q) b.Q.value=q; return b; };
    d.g={trim:x.createGain(),low:f("lowshelf",180),mid:f("peaking",1000,.7),hi:f("highshelf",4200),lp:f("lowpass",20000,.9),hp:f("highpass",10,.9),fader:x.createGain(),xf:x.createGain(),an:x.createAnalyser()}; d.g.an.fftSize=512;
    nd.connect(d.g.trim).connect(d.g.low).connect(d.g.mid).connect(d.g.hi).connect(d.g.hp).connect(d.g.lp).connect(d.g.fader).connect(d.g.xf).connect(mg); d.g.lp.connect(d.g.an); });
  D.ctx=x; applyAll(); D.decks.forEach(d=>{ if(d.tr&&d.tr.buf&&!d.sent) sendLoad(d); }); return x;
}
const eqDb=v=>v<.5? -30*Math.pow(1-v*2,1.35) : (v-.5)*12;
function applyAll(){ if(!D.ctx) return; const t=D.ctx.currentTime, S=(p,v)=>p.setTargetAtTime(v,t,.012);
  D.decks.forEach((d,i)=>{ const c=d.ch,g=d.g; S(g.trim.gain,c.trim<.5?c.trim*2:1+(c.trim-.5)*2); S(g.low.gain,eqDb(c.low)); S(g.mid.gain,eqDb(c.mid)); S(g.hi.gain,eqDb(c.hi));
    const k=(c.color-.5)*2; S(g.lp.frequency,k<-.04? 20000*Math.pow(.006,(-k-.04)/.96) : 20000); S(g.hp.frequency,k>.04? 10*Math.pow(620,(k-.04)/.96) : 10);
    S(g.fader.gain,Math.pow(c.fader,1.6)); const x=i>1? 1 : i? D.xf : 1-D.xf; S(g.xf.gain,Math.min(1,x*2)); });
  S(D.bus.gain,D.master*1.15); const f=D.fx, on=f.on?1:0, bp=masterBpm()||124; D.dl.delayTime.setTargetAtTime(Math.min(3.9,60/bp*[.25,.5,.75,1,2][f.beat]),t,.03);
  S(D.send.gain,on&&f.type===0?1:0); S(D.wet.gain,f.type===0? f.depth*1.1 : 0); S(D.fb.gain,.25+f.depth*.5); S(D.rsend.gain,on&&f.type===1? f.depth*1.2 : 0); S(D.dry.gain,on&&f.type===2? 1-f.depth : 1); }
const now=(d)=>{ const e=(performance.now()-d.posT)/1000; return d.tr? clampN(d.pos+(e<.25? e*d.vr*d.tr.sr : 0),0,d.tr.len) : 0; };
const bpmOf=d=>d.tr? d.tr.bpm*(1+d.tempo*d.range) : 0;
const beatOf=(d,p)=>d.tr? ((p==null?now(d):p)/d.tr.sr-d.tr.off)*d.tr.bpm/60 : 0;
const posAt=(d,b)=>(b*60/d.tr.bpm+d.tr.off)*d.tr.sr;
const audible=d=>d.playing? Math.pow(d.ch.fader,1.6)*Math.min(1,(d.i>1? 1 : d.i? D.xf : 1-D.xf)*2) : 0;
const lead=()=>inPlay().reduce((a,b)=>audible(b)>audible(a)?b:a);
const masterBpm=()=>{ const d=lead(); return bpmOf(d.playing? d : other(d)); };
function setRate(d,k){ d.rate=1+d.tempo*d.range; if(d.node) d.node.port.postMessage({t:d.playing? d.rate+(d.nudge||0) : 0,k:k||.02}); }
function sendLoad(d){ const b=d.tr.buf, L=b.getChannelData(0).slice(), R=(b.numberOfChannels>1? b.getChannelData(1) : b.getChannelData(0)).slice(); d.sent=true; d.node.port.postMessage({load:1,L,R,sr:b.sampleRate,p:d.pos},[L.buffer,R.buffer]); d.posT=performance.now(); d.vr=0; }
async function load(i,tr){ const d=D.decks[i]; if(d.playing && audible(d)>.05){ D.onMsg&&D.onMsg("That deck is playing to the room. Bring its fader down first."); return false; } await audio(); if(!tr.buf&&tr.make){ D.onMsg&&D.onMsg("Loading "+tr.title+"…"); await tr.make(); }
  Object.assign(d,{tr,playing:false,loop:null,nudge:0,sync:false,hot:tr.hot? tr.hot.slice() : Array(8).fill(null),pos:Math.max(0,tr.off*tr.sr)}); d.cue=d.pos; d.hot[0]=d.hot[0]==null? d.cue : d.hot[0]; sendLoad(d); D.onLoad&&D.onLoad(i,tr); return true; }
function seek(d,p){ d.pos=clampN(p,0,d.tr.len); d.posT=performance.now(); d.node.port.postMessage({p:d.pos}); }
function play(d,on){ if(!d.tr) return; if(on==null) on=!d.playing; d.playing=on; if(on && d.sync) alignTo(d); setRate(d,on?.02:.004); if(on&&d.sync) settle(d); if(on) D.onPlay&&D.onPlay(d.i); }
/* a record needs a moment to get going, so once it has, measure where it really is and take out what's left */
async function settle(d){ const my=d.setl=(d.setl||0)+1, o=other(d); if(!o||!o.playing) return; for(let k=0;k<3;k++){ await new Promise(r=>setTimeout(r,130)); const E=[]; for(let i=0;i<9;i++){ if(d.setl!==my||!d.sync||!d.playing||!o.playing||D.held&&D.held()) return; E.push(((beatOf(o)-beatOf(d))%1+1.5)%1-.5); await new Promise(r=>setTimeout(r,16)); } const e=E.sort((x,y)=>x-y)[4]; if(Math.abs(e)<.002) return; D.shift(d,posAt(d,100+e)-posAt(d,100)); } }
function alignTo(d){ const o=other(d); if(!o||!o.tr||!o.playing) return; d.tempo=clampN((bpmOf(o)/d.tr.bpm-1)/d.range,-1,1); const fo=beatOf(o)%1, b=beatOf(d), fd=((b%1)+1)%1; let df=fo-fd; if(df>.5) df-=1; if(df<-.5) df+=1; while(posAt(d,b+df)<0) df+=1; seek(d,posAt(d,b+df)); }
function press(p,down=true){
  const d=p.d!=null? D.decks[p.d] : null;
  if(p.k==="rmx"){ if(down) D.onRmx&&D.onRmx(); return; }
  if(p.k==="load"){ if(down) D.onCrate&&D.onCrate(p.d); return; }
  if(p.k==="fxon"){ if(down){ D.fx.on=!D.fx.on; applyAll(); } return; }
  if(!d) return; if(!d.tr){ if(down&&["play","cue","jog","hot","loop","sync"].includes(p.k)) D.onCrate&&D.onCrate(p.d); return; }
  if(p.k==="play"&&down){ d.cueHeld=false; play(d); }
  if(p.k==="cue"){ if(down){ if(d.playing&&!d.cueHeld){ play(d,false); seek(d,d.cue); } else { if(Math.abs(now(d)-d.cue)>d.tr.sr*.02) d.cue=now(d), seek(d,d.cue); d.cueHeld=true; play(d,true); } } else if(d.cueHeld){ d.cueHeld=false; play(d,false); seek(d,d.cue); } }
  if(p.k==="hot"&&down){ if(d.hot[p.n]==null){ d.hot[p.n]=posAt(d,Math.round(beatOf(d))); } else { let t=d.hot[p.n]; if(d.playing){ const f=beatOf(d)%1; t+=((f+1)%1)*60/d.tr.bpm*d.tr.sr; } seek(d,t); if(!d.playing) play(d,true); } }
  if(p.k==="loop"&&down){ if(d.loop){ d.loop=null; } else { const b=Math.floor(beatOf(d)); d.loop=[posAt(d,b),posAt(d,b+4)]; } d.node.port.postMessage({lp:d.loop}); }
  if(p.k==="sync"&&down){ d.sync=!d.sync; if(d.sync){ alignTo(d); setRate(d); if(d.playing) settle(d); } }
  if(p.k==="range"&&down){ const R=[.06,.08,.1,.16], k=(R.indexOf(d.range)+1)%4, cur=d.tempo*d.range; d.range=R[k]; d.tempo=clampN(cur/d.range,-1,1); setRate(d); }
  if((p.k==="prev"||p.k==="next")&&down) seek(d,p.k==="prev"? d.tr.off*d.tr.sr : now(d)+32*60/d.tr.bpm*d.tr.sr);
  if((p.k==="rew"||p.k==="fwd")&&down) seek(d,now(d)+(p.k==="rew"?-1:1)*4*60/d.tr.bpm*d.tr.sr);
}
/* ---------- pointer ---------- */
const ptr=new Map();
function pick3(x,y,r){ if(!D.ready||!D.on) return null; D.ray.setFromCamera({x:(x-r.left)/r.width*2-1,y:-((y-r.top)/r.height*2-1)},D.cam); const all=D.ray.intersectObjects(D.hits,false); let h=all[0];
  /* the crossfader sits right under the channel faders. Where their grab areas overlap, you get the cap nearest your finger */
  if(h&&(h.object.userData.part.k==="xf"||h.object.userData.part.k==="fader")){ const v=new T.Vector3(), far=o=>{ const q=o.object.userData.part; (q.k==="xf"?D.M.xf:D.M.ch[q.c].fader).getWorldPosition(v).project(D.cam); return Math.hypot((v.x+1)/2*r.width-(x-r.left),(1-v.y)/2*r.height-(y-r.top)); }; all.filter(o=>["xf","fader"].includes(o.object.userData.part.k)).forEach(o=>{ if(far(o)<far(h)-.5) h=o; }); }
  return h? {part:h.object.userData.part,point:h.point,obj:h.object} : null; }
function planePt(x,y,r,h){ D.ray.setFromCamera({x:(x-r.left)/r.width*2-1,y:-((y-r.top)/r.height*2-1)},D.cam); const o=D.ray.ray.origin, v=D.ray.ray.direction, t=(h-o.y)/v.y; return {x:o.x+v.x*t,z:o.z+v.z*t}; }
const getV=p=>{ if(p.k==="tempo") return D.decks[p.d].tempo*.5+.5; if(p.k==="xf") return D.xf; if(p.k==="fader"){ const d=deckOfCh(p.c); return d<0?0:D.decks[d].ch.fader; }
  if(p.n==="master") return D.master; if(p.n==="depth") return D.fx.depth; if(p.n==="beat") return D.fx.beat/4; if(p.n==="fxsel") return D.fx.type/2; const d=deckOfCh(p.c); return d<0?.5:D.decks[d].ch[p.n]; };
const setV=(p,v)=>{ v=clampN(v,0,1); if(p.k==="tempo"){ const d=D.decks[p.d]; d.tempo=(v-.5)*2; if(Math.abs(d.tempo)<.012) d.tempo=0; d.sync=false; setRate(d); return; } if(p.k==="xf") D.xf=Math.abs(v-.5)<.03?.5:v; else if(p.k==="fader"){ const d=deckOfCh(p.c); if(d>=0) D.decks[d].ch.fader=v; }
  else if(p.n==="master") D.master=v; else if(p.n==="depth") D.fx.depth=v; else if(p.n==="beat") D.fx.beat=Math.round(v*4); else if(p.n==="fxsel") D.fx.type=Math.round(v*2); else { const d=deckOfCh(p.c); if(d>=0) D.decks[d].ch[p.n]=Math.abs(v-.5)<.025?.5:v; } applyAll(); };
function down(e,r){ const h=pick3(e.clientX,e.clientY,r); if(!h||h.part.k==="none") return !!h; if(D.guard&&!D.guard(h.part)) return true; const p=h.part, o={p,x:e.clientX,y:e.clientY,v0:null,r};
  if(["knob","fader","tempo","xf"].includes(p.k)){ o.v0=getV(p); o.pp=planePt(e.clientX,e.clientY,r,HT+.1); }
  else if(p.k==="jog"){ const d=D.decks[p.d]; if(!d.tr){ press(p); return true; } const P=D.P[p.d], q=planePt(e.clientX,e.clientY,r,HT+.15), cx=P.x-.02, cz=.78; o.cx=cx; o.cz=cz; o.a=Math.atan2(q.z-cz,q.x-cx); o.t=performance.now(); o.top=Math.hypot(q.x-cx,q.z-cz)<.8; if(o.top) d.node.port.postMessage({s:1,sv:0}); }
  else press(p,true);
  ptr.set(e.pointerId,o); return true; }
function move(e){ const o=ptr.get(e.pointerId); if(!o) return false; const p=o.p;
  if(p.k==="knob") setV(p,o.v0+(o.y-e.clientY+(e.clientX-o.x)*.6)/170);
  else if(p.k==="fader"||p.k==="tempo"){ const q=planePt(e.clientX,e.clientY,o.r,HT+.1), dz=q.z-o.pp.z; setV(p, p.k==="fader"? o.v0-dz/.76 : o.v0+dz/1.4); }
  else if(p.k==="xf"){ const q=planePt(e.clientX,e.clientY,o.r,HT+.1); setV(p,o.v0+(q.x-o.pp.x)/.9); }
  else if(p.k==="jog"){ const d=D.decks[p.d], q=planePt(e.clientX,e.clientY,o.r,HT+.15), a=Math.atan2(q.z-o.cz,q.x-o.cx); let da=a-o.a; if(da>Math.PI) da-=6.2832; if(da<-Math.PI) da+=6.2832; const n=performance.now(), dt=Math.max(.004,(n-o.t)/1000); o.a=a; o.t=n; const w=da/dt/(6.2832*33.33/60); o.w=(o.w||0)*.5+w*.5;
    if(o.top) d.node.port.postMessage({s:1,sv:clampN(o.w,-6,6)}); else if(d.playing){ d.nudge=clampN(o.w*.05,-.12,.12); setRate(d); } else seek(d,now(d)+da/6.2832*1.8*d.tr.sr*.25); clearTimeout(o.idle); o.idle=setTimeout(()=>{ if(!ptr.has(e.pointerId)) return; o.w=0; if(o.top) d.node.port.postMessage({s:1,sv:0}); else { d.nudge=0; setRate(d); } },40); }
  return true; }
function up(e){ const o=ptr.get(e.pointerId); if(!o) return false; ptr.delete(e.pointerId); clearTimeout(o.idle); if(o.p.k==="jog"){ const d=D.decks[o.p.d]; if(d.node&&d.tr){ d.node.port.postMessage({s:0}); d.nudge=0; setRate(d,.004); } } else if(o.v0==null) press(o.p,false); return true; }
function wheel(e,r){ const h=pick3(e.clientX,e.clientY,r); if(!h||!["knob","fader","tempo","xf"].includes(h.part.k)) return false; if(D.guard&&!D.guard(h.part)) return true; setV(h.part,getV(h.part)-e.deltaY*.0012); return true; }
function reset(e,r){ const h=pick3(e.clientX,e.clientY,r); if(h&&D.guard&&!D.guard(h.part)) return true; if(h&&(h.part.k==="knob"&&h.part.c!=null||h.part.k==="tempo"||h.part.k==="xf")){ setV(h.part,.5); return true; } return false; }

/* ===================== TRACK ANALYSIS: grid, waveform, key ===================== */
const tick=()=>new Promise(r=>setTimeout(r,0));
async function analyse(buf,known){
  const sr=buf.sampleRate, a=buf.getChannelData(0), b=buf.numberOfChannels>1? buf.getChannelData(1) : a, n=buf.length, hop=Math.round(sr/150), N=Math.ceil(n/hop), W={lo:new Float32Array(N),mid:new Float32Array(N),hi:new Float32Array(N)};
  const k1=1-Math.exp(-6.2832*150/sr), k2=1-Math.exp(-6.2832*2200/sr); let l1=0,l1b=0,l2=0;
  for(let i=0;i<N;i++){ let A0=0,M0=0,H0=0; const e=Math.min(n,(i+1)*hop); for(let j=i*hop;j<e;j++){ const x=(a[j]+b[j])*.5; l1+=(x-l1)*k1; l1b+=(l1-l1b)*k1; l2+=(x-l2)*k2; const lo=Math.abs(l1b), m=Math.abs(l2-l1), h=Math.abs(x-l2); if(lo>A0)A0=lo; if(m>M0)M0=m; if(h>H0)H0=h; } W.lo[i]=A0; W.mid[i]=M0; W.hi[i]=H0; if(i%6000===5999) await tick(); }
  let mx=1e-4; for(let i=0;i<N;i++) mx=Math.max(mx,W.lo[i]); let mh=1e-4; for(let i=0;i<N;i++) mh=Math.max(mh,W.mid[i],W.hi[i]); for(let i=0;i<N;i++){ W.lo[i]=Math.pow(W.lo[i]/mx,.8); W.mid[i]=Math.pow(W.mid[i]/mh,.8); W.hi[i]=Math.pow(W.hi[i]/mh,.8); }
  const fr=sr/hop, out={wave:W,fr,sr,len:n,dur:n/sr}; if(known) return Object.assign(out,known);
  const on=new Float32Array(N); for(let i=2;i<N;i++) on[i]=Math.max(0,W.lo[i]-W.lo[i-2]);
  let best=0,bpm=124; const M=Math.min(N,Math.round(fr*100)), s0=Math.max(0,Math.floor((N-M)/2)); for(let q=90;q<=180;q+=.5){ const lag=fr*60/q; let s=0; for(let i=s0;i<s0+M-lag*4-1;i++){ if(!on[i]) continue; for(const m of [1,2,4]){ const f=i+lag*m, j=f|0, t=f-j; s+=on[i]*(on[j]*(1-t)+on[j+1]*t); } } s*=1-Math.abs(q-126)/260; if(s>best){ best=s; bpm=q; } } await tick();
  const comb=(q,off)=>{ const st=fr*60/q; let s=0; for(let f=off*fr;f<N-1;f+=st){ const j=f|0; if(j>=0) s+=Math.max(on[j],on[j+1]); } return s; };
  let bs=0,bo=0,bq=bpm; for(let q=bpm-.6;q<=bpm+.6;q+=.02){ for(let k=0;k<24;k++){ const s=comb(q,k/24*60/q); if(s>bs){ bs=s; bo=k/24*60/q; bq=q; } } } await tick(); if(Math.abs(bq-Math.round(bq*2)/2)<.045) bq=Math.round(bq*2)/2;
  bs=0; let off=bo; for(let k=-40;k<=40;k++){ const o=bo+k/40*.03, s=comb(bq,o); if(s>bs){ bs=s; off=o; } } off-=.006; while(off<0) off+=60/bq;
  // put the "one" where the energy lifts most often
  const st=fr*60/bq, E=(A,f,n)=>{ let u=0; const e=Math.min(N,f+n|0); for(let z=Math.max(0,f|0);z<e;z++) u+=A[z]; return u/n; };
  // claps and snares sit on 2 and 4, and most phrases open with the kick coming back
  const bk=[0,0]; for(let m=0;m<800;m++){ const f=off*fr+m*st; if(f+st>=N) break; bk[m%2]+=E(W.mid,f,st*.3)+E(W.hi,f,st*.3); } const par=bk[0]>bk[1]?1:0; let pb=par,pv=-1; for(let k=par;k<16;k+=2){ let s=0; for(let m=0;;m++){ const f=off*fr+(k+m*16)*st; if(f+st*4>=N) break; if(f-st*4<0) continue; s+=Math.max(0,E(W.lo,f,st*.5)-E(W.lo,f-st,st*.5))*1.5+Math.max(0,E(W.hi,f,st)-E(W.hi,f-st*2,st))+Math.abs(E(W.mid,f,st*4)-E(W.mid,f-st*4,st*4)); } if(s>pv){ pv=s; pb=k%4; } }
  out.bpm=+bq.toFixed(2); out.off=off+pb*60/bq; let key=""; try{ const ch=new Array(12).fill(0), Z=8192, g0=Math.floor(n*.3); for(let w=0;w<10;w++){ const s=g0+Math.floor(w*n*.04); if(s+Z>=n) break; for(let m=45;m<81;m++){ const f=440*Math.pow(2,(m-69)/12), c=2*Math.cos(6.2832*f/sr); let q0=0,q1=0,q2=0; for(let i=0;i<Z;i++){ q0=c*q1-q2+a[s+i]; q2=q1; q1=q0; } ch[m%12]+=Math.sqrt(Math.max(0,q1*q1+q2*q2-c*q1*q2)); } await tick(); } const kk=keyOf(ch); key=kk&&(kk.cam||kk.camelot||kk.name)||(typeof kk==="string"?kk:""); }catch(e){} out.key=key; return out;
}
async function fromFile(file){ await audio(); const ab=await file.arrayBuffer(); const buf=await D.ctx.decodeAudioData(ab); const an=await analyse(buf); const nm=file.name.replace(/\.[a-z0-9]+$/i,""), sp=nm.split(/\s+-\s+/); return Object.assign({id:"f"+Math.random().toString(36).slice(2),buf,title:sp.length>1? sp.slice(1).join(" - ") : nm,artist:sp.length>1? sp[0] : "Your library",mine:true},an); }

/* ===================== SCREENS ===================== */
const tm=s=>{ s=Math.max(0,s); return String(Math.floor(s/60)).padStart(2,"0")+":"+(s%60).toFixed(1).padStart(4,"0"); };
function drawScreen(P){
  const g=P.scv.getContext("2d"), W=1024, H=540, d=D.decks[P.i], tr=d.tr, L=D.live; g.fillStyle="#05070b"; g.fillRect(0,0,W,H);
  g.fillStyle="#0d1118"; g.fillRect(0,0,W,86); g.textBaseline="middle"; g.textAlign="left"; g.fillStyle="#19d3e6"; g.fillRect(0,0,70,86); g.fillStyle="#04161a"; g.font=F(54,700); g.textAlign="center"; g.fillText(String(P.i+1),35,46); g.textAlign="left";
  if(L){ drawLive(g,W,H,P,L); P.stx.needsUpdate=true; return; }
  if(D.guest&&P.i%2&&!tr){ g.fillStyle="#e9ecf1"; g.font=F(34); g.fillText(D.guest.name,92,44); g.textAlign="center"; g.fillStyle="#aab1bb"; g.font=F(40); g.fillText(D.guest.on?"Playing now":"Looking for the next one",W/2,H/2+20); P.stx.needsUpdate=true; return; }
  if(!tr){ const L0=typeof CRATE!=="undefined"?CRATE.list:[], n=L0.length, c0=n?(P.i*3)%n:0, C=["#22e06b","#ff9a1f","#2f9bff","#ff2e63","#ffd400","#b44cff"]; g.fillStyle="#e9ecf1"; g.font=F(32); g.fillText("Tracks",92,44); g.textAlign="right"; g.fillStyle="#8a93a0"; g.font=F(24); g.fillText("Tap the screen to load",W-24,44); g.textAlign="left";
    for(let r=0;r<7&&r<n;r++){ const t=L0[(c0+r)%n], y=92+r*63, on=r===1; g.fillStyle=on?"#1549e0":r%2?"#080b11":"#0b0f16"; g.fillRect(0,y,W,62); g.fillStyle=C[(c0+r)%6]; g.beginPath(); g.arc(34,y+31,9,0,7); g.fill(); g.fillStyle=on?"#fff":"#c9d0da"; g.font=F(30,on?700:500); g.fillText(String(t.title).slice(0,26),64,y+33); g.textAlign="right"; g.fillStyle=on?"#fff":"#8a93a0"; g.font=F(28); g.fillText(t.bpm?Math.round(t.bpm)+"":"",W-150,y+33); g.fillStyle=on?"#fff":"#5be08c"; g.fillText(t.key||"",W-34,y+33); g.textAlign="left"; } P.stx.needsUpdate=true; return; }
  const p=now(d), bpm=bpmOf(d), b=beatOf(d,p);
  g.fillStyle="#f4f6f9"; g.font=F(36,700); g.fillText(tr.title.slice(0,30),92,30); g.fillStyle="#9aa2ad"; g.font=F(24); g.fillText(tr.artist.slice(0,40),92,64);
  g.textAlign="right"; g.fillStyle="#fff"; g.font=F(56,700); g.fillText(bpm.toFixed(2),W-22,36); g.font=F(20); g.fillStyle="#9aa2ad"; g.fillText(`${d.tempo*d.range>=0?"+":""}${(d.tempo*d.range*100).toFixed(2)}%  ±${Math.round(d.range*100)}`,W-22,72); if(tr.key){ g.textAlign="center"; g.fillStyle="#1c3b2b"; rr(g,700,20,86,46,10); g.fill(); g.fillStyle="#5be08c"; g.font=F(28,700); g.fillText(tr.key,743,44); }
  // zoomed waveform
  const y0=96, h=278, mid=y0+h/2, sp=7.2/ (d.rate||1), pps=W/sp, fr=tr.fr, wv=tr.wave, c0=p/tr.sr; g.fillStyle="#070a10"; g.fillRect(0,y0,W,h);
  const bt=60/tr.bpm, b0=Math.floor((c0-sp/2-tr.off)/bt), b1=Math.ceil((c0+sp/2-tr.off)/bt); if(d.loop){ const x1=W/2+(d.loop[0]/tr.sr-c0)*pps, x2=W/2+(d.loop[1]/tr.sr-c0)*pps; g.fillStyle="rgba(255,154,31,.22)"; g.fillRect(x1,y0,x2-x1,h); }
  for(const [arr,col,k] of [[wv.lo,"#1f6bff",.97],[wv.mid,"#ff8a2a",.62],[wv.hi,"#f4f6f9",.36]]){ g.fillStyle=col; g.beginPath(); for(let x=0;x<=W;x+=2){ const i=Math.round((c0+(x-W/2)/pps)*fr), v=i>=0&&i<arr.length? arr[i]*h*.5*k : 0; x? g.lineTo(x,mid-v) : g.moveTo(x,mid-v); } for(let x=W;x>=0;x-=2){ const i=Math.round((c0+(x-W/2)/pps)*fr), v=i>=0&&i<arr.length? arr[i]*h*.5*k : 0; g.lineTo(x,mid+v); } g.fill(); }
  for(let k=b0;k<=b1;k++){ const x=W/2+(tr.off+k*bt-c0)*pps, one=((k%4)+4)%4===0, ph=((k%32)+32)%32===0; g.fillStyle=ph?"#ff2e63":one?"rgba(255,255,255,.75)":"rgba(255,255,255,.28)"; g.fillRect(x-1,y0,ph?4:2,one?22:12); g.fillRect(x-1,y0+h-(one?22:12),ph?4:2,one?22:12); }
  d.hot.forEach((c,k)=>{ if(c==null) return; const x=W/2+(c/tr.sr-c0)*pps; if(x<0||x>W) return; g.fillStyle=HOT[k]; g.fillRect(x-1.5,y0,3,h); g.fillRect(x,y0,28,26); g.fillStyle="#000"; g.font=F(20,700); g.textAlign="center"; g.fillText("ABCDEFGH"[k],x+14,y0+14); });
  g.fillStyle="#ff3b30"; g.fillRect(W/2-2,y0-4,4,h+8);
  // phase against the other deck
  const o=other(d)||d, py=388; for(let k=0;k<4;k++){ const lit=Math.floor(((b%4)+4)%4)===k; g.fillStyle=lit?(k?"#19d3e6":"#ff2e63"):"#1a212c"; rr(g,22+k*66,py,58,20,5); g.fill(); if(o.tr&&o.playing){ const l2=Math.floor(((beatOf(o)%4)+4)%4)===k; g.fillStyle=l2?"#ffb347":"#1a212c"; rr(g,22+k*66,py+25,58,12,4); g.fill(); } }
  g.textAlign="left"; g.font=F(34,700); g.fillStyle="#f4f6f9"; g.fillText(tm(c0),310,py+19); g.fillStyle="#9aa2ad"; g.fillText("−"+tm((tr.len-p)/tr.sr/(d.rate||1)),480,py+19);
  const bars=Math.max(0,32-(((b%128)+128)%128)/4); g.textAlign="right"; g.font=F(24); g.fillText(`phrase in ${Math.ceil(((32-(((b%32)+32)%32)))/4)} bars`,W-22,py+19);
  // whole track
  const oy=438, oh=84; g.fillStyle="#070a10"; g.fillRect(16,oy,W-32,oh); if(!tr.ov){ const oc=canvas(W-32,oh), q=oc.getContext("2d"), n=wv.lo.length, st=n/(W-32); for(let x=0;x<W-32;x++){ let l=0,m=0,hh=0; for(let i=Math.floor(x*st);i<(x+1)*st;i+=2){ l=Math.max(l,wv.lo[i]||0); m=Math.max(m,wv.mid[i]||0); hh=Math.max(hh,wv.hi[i]||0); } q.fillStyle="#1f6bff"; q.fillRect(x,oh-l*oh*.95,1,l*oh*.95); q.fillStyle="#ff8a2a"; q.fillRect(x,oh-m*oh*.6,1,m*oh*.6); q.fillStyle="#f4f6f9"; q.fillRect(x,oh-hh*oh*.35,1,hh*oh*.35); } tr.ov=oc; }
  g.drawImage(tr.ov,16,oy); const px=16+p/tr.len*(W-32); g.fillStyle="rgba(5,7,11,.62)"; g.fillRect(16,oy,px-16,oh); g.fillStyle="#ff3b30"; g.fillRect(px-2,oy-6,4,oh+12); d.hot.forEach((c,k)=>{ if(c!=null){ g.fillStyle=HOT[k]; g.fillRect(16+c/tr.len*(W-32)-2,oy-8,5,10); } });
  if((tr.len-p)/tr.sr<30&&d.playing){ g.strokeStyle="#ff2e63"; g.lineWidth=8; g.strokeRect(4,4,W-8,H-8); }
  P.stx.needsUpdate=true;
}
/* your own gear plugged in: the screens show what the room hears */
function drawLive(g,W,H,P,L){ const on=P.i===0||L.mixing&&P.i===1; g.fillStyle="#f4f6f9"; g.font=F(36,700); g.textAlign="left"; g.fillText(on? "Your decks, live" : "Waiting for your next track",92,30); g.fillStyle="#9aa2ad"; g.font=F(24); g.fillText(P.i? (L.mixing?"Blend in progress":"The room hears one track") : "What the room hears right now",92,64);
  g.textAlign="right"; g.fillStyle="#fff"; g.font=F(56,700); g.fillText(L.bpm? L.bpm.toFixed(1) : "—",W-22,36); g.font=F(20); g.fillStyle=L.sync==="tight"?"#5be08c":L.sync==="na"?"#9aa2ad":"#ff5a4d"; g.fillText(L.sync==="tight"?"LOCKED":L.sync==="na"?"LISTENING":"DRIFTING",W-22,72);
  const y0=96,h=330,mid=y0+h/2,B=L.buf,n=B.length,vis=460,st=W/vis; g.globalAlpha=on?1:.25; for(const [k,col,s] of [[0,"#1f6bff",.97],[1,"#ff8a2a",.62],[2,"#f4f6f9",.36]]){ g.fillStyle=col; for(let i=0;i<vis;i++){ const e=B[(L.w-vis+i+n*4)%n]; if(!e) continue; const v=Math.min(1,e[k])*h*.5*s; g.fillRect(i*st,mid-v,st+.5,v*2); } } g.globalAlpha=1; g.fillStyle="#ff3b30"; g.fillRect(W-5,y0,5,h);
  const bp=((L.beat%4)+4)%4; for(let k=0;k<4;k++){ g.fillStyle=Math.floor(bp)===k?(k?"#19d3e6":"#ff2e63"):"#1a212c"; rr(g,22+k*110,448,100,34,8); g.fill(); } g.textAlign="right"; g.font=F(28); g.fillStyle="#9aa2ad"; g.fillText(`bar ${Math.floor(L.beat/4)%8+1} of 8`,W-22,466); }
function feedLive(an,J){ let L=D.live; if(!L) L=D.live={buf:new Array(1024),w:0,x:new Float32Array(1024),f:new Uint8Array(256)}; L.bpm=J.bpm; L.beat=J.beatPos||0; L.sync=J.sync; L.mixing=J.mixing; if(!an) return; if(!L.an){ L.an=an.context.createAnalyser(); L.an.fftSize=512; L.an.smoothingTimeConstant=.2; } if(L.src!==an){ L.src=an; try{ A.in.connect(L.an); }catch(e){} } L.an.getByteFrequencyData(L.f); const m=(a,b)=>{ let s=0; for(let i=a;i<b;i++) s=Math.max(s,L.f[i]); return Math.pow(s/255,2.2); }; L.buf[L.w=(L.w+1)%1024]=[m(0,2),m(3,24),m(40,140)]; }
function drawDisc(P){ const g=P.dcv.getContext("2d"), d=D.decks[P.i], L=D.live, b=L? L.beat : beatOf(d), a=L? b*Math.PI*.55 : (d.tr? now(d)/d.tr.sr/1.8*6.2832 : 0); g.fillStyle="#04060a"; g.fillRect(0,0,256,256); g.save(); g.translate(128,128); const act=L?(P.i===0||L.mixing):d.playing;
  g.strokeStyle="#1a212c"; g.lineWidth=12; g.beginPath(); g.arc(0,0,108,0,7); g.stroke(); if(d.tr&&!L){ g.strokeStyle="#19d3e6"; g.beginPath(); g.arc(0,0,108,-1.57,-1.57+now(d)/d.tr.len*6.283); g.stroke(); } g.rotate(a); g.fillStyle=act?"#ffffff":"#7c8591"; g.fillRect(-7,-92,14,54); g.restore();
  g.textAlign="center"; g.textBaseline="middle"; g.fillStyle="#fff"; g.font=F(40,700); g.fillText(L? (L.bpm?L.bpm.toFixed(0):"—") : d.tr? bpmOf(d).toFixed(1) : "—",128,132); g.font=F(18); g.fillStyle="#9aa2ad"; g.fillText("BPM",128,164); P.dtx.needsUpdate=true; }
function drawFx(){ if(RIGS[D.rig.mixer].x) return drawVcf(); const M=D.M, g=M.fcv.getContext("2d"), f=D.fx; g.fillStyle="#04060a"; g.fillRect(0,0,344,240); g.textAlign="center"; g.textBaseline="middle"; g.fillStyle=f.on?"#19d3e6":"#7c8591"; g.font=F(44,700); g.fillText(["ECHO","REVERB","CUT"][f.type],172,50); g.fillStyle="#fff"; g.font=F(56,700); g.fillText(["1/4","1/2","3/4","1","2"][f.beat],172,118); g.font=F(24); g.fillStyle="#9aa2ad"; g.fillText((D.live? D.live.bpm||0 : masterBpm()||0).toFixed(1)+" BPM",172,166); g.fillStyle="#1a212c"; g.fillRect(40,200,264,14); g.fillStyle="#19d3e6"; g.fillRect(40,200,264*f.depth,14); M.ftx.needsUpdate=true; }
function drawVcf(){ const M=D.M, g=M.fcv.getContext("2d"), f=D.fx; g.fillStyle="#0a0b0d"; g.fillRect(0,0,344,240); g.textAlign="center"; g.textBaseline="middle"; ["ECHO","VERB","CUT"].forEach((n,i)=>{ const on=f.type===i; g.fillStyle=on?(f.on?"#ff3344":"#7a2028"):"#1c1f25"; rr(g,16+i*106,24,98,62,10); g.fill(); g.fillStyle=on?"#fff":"#8a919c"; g.font=F(24,700); g.fillText(n,65+i*106,56); }); g.fillStyle="#e9ecf1"; g.font=F(40,700); g.fillText(["1/4","1/2","3/4","1","2"][f.beat]+" beat",172,128); for(let i=0;i<16;i++){ g.fillStyle=i/16<f.depth?(i>12?"#ff3344":"#ffb03a"):"#1c1f25"; g.fillRect(18+i*19.6,176,15,34); } M.ftx.needsUpdate=true; }
const LEDC=k=>k>10?0xff2a2a:k>8?0xffa21f:0x28e06a, lvl=new Float32Array(1024);
function peak(an){ if(!an) return 0; const b=lvl.subarray(0,an.fftSize); an.getFloatTimeDomainData(b); let m=0; for(let i=0;i<b.length;i+=2){ const v=Math.abs(b[i]); if(v>m)m=v; } return m; }
let fN=0;
function update(dt,o={}){
  if(!D.ready) return; fN++; D.viewT+=0; D.view+=(D.viewT-D.view)*Math.min(1,dt*7); D.pan+=(D.panT-D.pan)*Math.min(1,dt*7);
  const as=D.cam.aspect, u=D.view*D.view*(3-2*D.view), por=clampN((1.5-as)/.95,0,1);   // on a phone the camera steps closer to one deck at a time
  const L=(a,b)=>a+(b-a)*u, z0=7.6+por*3.4, y0=4.35+por*.2; let y1=7.5, z1=6.1; if(as<1.5){ y1=7.5+por*.6; }
  const fo=D.focus==null?-1:D.focus, tx=fo<0?0:por>.05?deckX(fo)*Math.min(1,por*1.4)*.97:fo<2?0:Math.sign(deckX(fo))*(Math.abs(deckX(fo))-(PW+.12)*.55); D.slide+=(tx*D.viewT-D.slide)*Math.min(1,dt*6); const sx=D.slide, wd=(MW-4.1)*.5;
  D.cam.fov=46; D.cam.position.set(sx+(o.yaw||0)*-1.2*(1-u),L(y0,y1)+wd*.5,L(z0,z1)+wd*1.1); D.cam.up.set(0,1,0); D.cam.lookAt(sx+(o.yaw||0)*9*(1-u),L(y0-1.25+(o.pitch||0)*8,.35),L(z0-10,-.72)); D.cam.updateProjectionMatrix(); D.cam.updateMatrixWorld();
  const np=D.P.length; D.P.forEach((P,i)=>{ const d=D.decks[i], live=D.live, act=live? (i===0||live.mixing&&i===1) : d.playing; if(np>2?(i<2?fN%3===i:fN%(3*(np-2))===2+3*(i-2)):fN%2===i){ drawScreen(P); drawDisc(P); }
    P.rot.rotation.y=live? (act?-(live.beat||0)*Math.PI*.55:P.rot.rotation.y) : d.tr? -now(d)/d.tr.sr/1.8*6.2832 : 0; const bt=live? live.beat : beatOf(d), bl=((bt%1)+1)%1<.5;
    P.playM.emissiveIntensity=act?1.5:(d.tr&&bl0()?1:.18); P.cueM.emissiveIntensity=d.tr&&!d.playing?(bl0()?1.4:.35):act?.9:.2; P.ringM.color.set(act?0x19d3e6:0x3a4048); if(act) P.ringM.color.multiplyScalar(.6+.6*Math.exp(-(((bt%1)+1)%1)*4));
    P.pads.forEach((m,k)=>m.emissiveIntensity=(live? (act&&Math.floor(bt)%8===k?1:.12) : d.hot[k]!=null?1.05:.1)); P.loopM.emissiveIntensity=d.loop?1.5:.2; P.syncM.emissiveIntensity=d.sync?1.2:.08; P.loadM.emissiveIntensity=d.tr||live?.5:(bl0()?1.6:.4); P.tempo.position.z=1.02+d.tempo*.68; });
  const rot=v=>(.5-v)*4.7; D.M.ch.forEach((c,ci)=>{ const di=deckOfCh(ci), d=di<0?null:D.decks[di]; for(const n in KZ) c[n].rotation.y=rot(d? d.ch[n] : .5); let f=d? d.ch.fader : 0; if(D.live&&d) f=di===0||di===1&&D.live.mixing?1:.0; c.sf=(c.sf==null?f:c.sf+(f-c.sf)*Math.min(1,dt*(D.live?3:40))); c.fader.position.z=1.95-c.sf*.8;
    const raw=d? (D.live? (di===0||di===1&&D.live.mixing? (o.level||0)*.95 : 0) : peak(d.g&&d.g.an)) : 0; c.pk=Math.max(raw,(c.pk||0)-dt*1.6); const n=Math.round(clampN((20*Math.log10(c.pk+1e-4)+36)/39,0,1)*12); c.leds.forEach((m,k)=>m.color.setHex(k<n? LEDC(k) : 0x14161a)); c.cueM.emissiveIntensity=d&&(d.playing||D.live)?.6:.08; });
  D.M.masterK.rotation.y=rot(D.master); D.M.depthK.rotation.y=rot(D.fx.depth); D.M.beatK.rotation.y=rot(D.fx.beat/4); D.M.fxK.rotation.y=rot(D.fx.type/2); D.M.xf.position.x=D.M.mid+(D.xf-.5)*.9; D.M.fxM.emissiveIntensity=D.fx.on?(bl0()?1.8:.9):.25; if(fN%6===0) drawFx();
  const k=o.pulse||0, h=o.hype||0; D.rimL.intensity=D.rimR.intensity=(.32+k*.4+h*.25)*(.75+.25*u); if(D.barM){ const q=.72+.28*Math.exp(-(D.live?0:0)-(1-k)*1.2); D.barM.color.setRGB(1,.94,.82).multiplyScalar(q); D.barC.color.copy(D.barBase).lerp(wc,.06).multiplyScalar(.75+.35*q); D.barG.color.copy(D.barBase); D.barG.opacity=.35+.4*q; D.gl.forEach(l=>{l.color.copy(D.barBase);l.intensity=.35+.5*q;}); D.fxD.material.color.set(D.rolling?0xff3a1e:D.fx.on?0xff7a1e:0x3a9aff); D.fxD.rotation.z=D.rolling?fN*.35:0; } D.keyL.intensity=(o.day?1.1:.34+.1*k); D.hemi.intensity=o.day?.3:.03;
}
const bl0=()=>performance.now()%900<450;
/* the decks sit over the 3D room, so every part of them has to be solid */
function solid(){ D.scene.traverse(o=>{ for(const m of [].concat(o.material||[])) if(!m.transparent&&!m.userData.sol){ m.userData.sol=1; const b=m.onBeforeCompile; m.onBeforeCompile=(s,r)=>{ b&&b.call(m,s,r); s.fragmentShader=s.fragmentShader.replace('vec4( outgoingLight, diffuseColor.a )','vec4( outgoingLight, 1.0 )'); }; m.needsUpdate=true; } }); }
function render(){ if(!D.sol){ D.sol=1; solid(); } D.R.shadowMap.enabled=true; D.R.shadowMap.type=T.PCFSoftShadowMap; D.R.autoClear=false; D.R.clearDepth(); D.R.render(D.scene,D.cam); }
function stop(){ D.decks.forEach(d=>{ d.playing=false; d.loop=null; if(d.node) d.node.port.postMessage({t:0,k:.02,lp:null}); }); D.fx.on=false; applyAll(); }
function key(e,dn){ if(!D.on||D.live||e.repeat&&dn||e.metaKey||e.ctrlKey||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName||"")) return false; const k=e.key.toLowerCase(), M={q:["cue",0],w:["play",0],e:["sync",0],r:["loop",0],u:["cue",1],i:["play",1],o:["sync",1],p:["loop",1]}[k]; if(M){ if(D.guard&&!D.guard({k:M[0],d:M[1]})) return true; press({k:M[0],d:M[1]},dn); return true; } return false; }
/* where a control is on the screen (0 to 1), so somebody can point at it. chOf: the channel a player runs into */
const wv=new T.Vector3(), wc=new T.Color(1,1,1); D.held=()=>ptr.size>0; D.chOf=i=>RIGS[D.rig.mixer].ch.findIndex((_,c)=>deckOfCh(c)===i); D.where=q=>{ const o=D.ready&&D.hits.find(o=>Object.keys(q).every(k=>o.userData.part[k]===q[k])); if(!o) return null; (q.k==="fader"?D.M.ch[q.c].fader:q.k==="tempo"?D.P[q.d].tempo:o).getWorldPosition(wv).project(D.cam); return {x:(wv.x+1)/2,y:(1-wv.y)/2}; };
/* slide a running record by an exact amount, wherever it has got to when the message lands */ D.shift=(d,n)=>{ d.pos+=n; d.node.port.postMessage({o:n}); };
D.nud=d=>setRate(d); Object.assign(D,{setRig,front,deckX,other,build,setRoom,update,render,audio,load,press,down,move,up,wheel,reset,analyse,fromFile,feedLive,stop,key,applyAll,now_:now,bpmOf,beatOf,audible,lead,masterBpm,play,seek,setV,getV,posAt,tm}); return D;
})();
