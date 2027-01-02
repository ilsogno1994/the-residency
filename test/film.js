/* ===================== FILM: every shot in the game is the same picture. Crowd, arrivals and conversations are filmed scenes that follow your mix ===================== */
const FILM=(()=>{
const F={src:{}, packs:{}, a:null, b:null, m:1, fx:{}, shot:"", hands:0, lastBeat:0, conf:[], prog:{}};
/* where the crowd ends and the booth starts in each room, measured on the picture (0 top, 1 bottom) */
const LEDGE={garage:.79,school:.785,ilsogno:.83,splash:.82,splashafters:.77,duneroom:.81,reforma:.80,blindtiger:.79,spotlight:.775,academy:.80,sound:.75,space:.77,pachany:.82,stereo:.78,fabric:.84,berghain:.82,gashouder:.86,caposile:.745,cocorico:.83,room26:.83,zamna:.79,dc10:.80,solidgrooves:.78,brunchbcn:.80,drugstore:.77,exit:.77,villa:.75,amnesia:.78,pacha:.80,unvrs:.82,ushuaia:.80,yuma:.81};
const HEAD={garage:.36,villa:.24,spotlight:.2,caposile:.29,duneroom:.36,reforma:.36,sound:.42,exit:.3};
const DOOR={garage:"d_home",school:"d_gym",ilsogno:"d_bakery",splash:"d_day",brunchbcn:"d_day",ushuaia:"d_day",yuma:"d_night",splashafters:"d_night",exit:"d_night",zamna:"d_night",pachany:"d_night",gashouder:"d_night",villa:"d_villa",caposile:"d_villa",blindtiger:"d_red",berghain:"d_red",drugstore:"d_red",stereo:"d_red",dc10:"d_red",solidgrooves:"d_red",duneroom:"d_club"};
const HALL={garage:"c_home",villa:"c_home",ilsogno:"c_bakery",school:"c_club",splash:"c_fest",brunchbcn:"c_fest",ushuaia:"c_fest",yuma:"c_fest",exit:"c_fest",zamna:"c_fest",pachany:"c_fest",splashafters:"c_fest"};
const TALK=n=>/mom/i.test(n)?"t_mom":/chaperone/i.test(n)?"t_teacher":/friend|your boy/i.test(n)?"t_friend":/stage manager/i.test(n)?"t_stage":/tour manager/i.test(n)?"t_tour":/a&r/i.test(n)?"t_ar":/crew/i.test(n)?"t_crew":/photo/i.test(n)?"t_photo":/older/i.test(n)?"t_older":"t_promoter";
F.DOOR=DOOR; F.HALL=HALL; F.TALK=TALK;
const smooth=(a,b,x)=>{ x=Math.max(0,Math.min(1,(x-a)/(b-a))); return x*x*(3-2*x); };

/* ---------- picture packs: one small download per venue, kept in memory so loops never stutter ---------- */
F.pack=function(id){ if(F.packs[id]) return F.packs[id]; const u=(window.PACKS||{})[id]; if(!u) return F.packs[id]=Promise.reject(new Error("no pack "+id));
  const p=(async()=>{ const r=await fetch(u); if(!r.ok) throw new Error("pack "+r.status); const total=+r.headers.get("content-length")||0; let b;
    if(r.body&&r.body.getReader&&total){ const rd=r.body.getReader(), parts=[]; let n=0; for(;;){ const {done,value}=await rd.read(); if(done) break; parts.push(value); n+=value.length; F.prog[id]=n/total; } b=await new Blob(parts).arrayBuffer(); } else b=await r.arrayBuffer(); F.prog[id]=1;
    const d=new DataView(b), td=new TextDecoder(); let o=0; while(o+30<b.byteLength&&d.getUint32(o,true)===0x04034b50){ const sz=d.getUint32(o+18,true), n=d.getUint16(o+26,true), s=o+30+n+d.getUint16(o+28,true), nm=td.decode(new Uint8Array(b,o+30,n)); F.src[nm.replace(/\.\w+$/,"")]={url:URL.createObjectURL(new Blob([new Uint8Array(b,s,sz)],{type:/mp4$/.test(nm)?"video/mp4":"image/jpeg"})),vid:/mp4$/.test(nm)}; o=s+sz; } return true; })();
  p.catch(()=>{ delete F.packs[id]; }); return F.packs[id]=p; };
F.url=n=>F.src[n]&&F.src[n].url;
function clip(n){ let s=F.src[n]; if(!s&&/~2$/.test(n)){ const o=F.src[n.slice(0,-2)]; if(o) s=F.src[n]={url:o.url,vid:o.vid}; } if(!s) return null; if(s.tex) return s; s.n=n;
  if(s.vid){ const v=document.createElement("video"); v.src=s.url; v.muted=true; v.loop=true; v.playsInline=true; v.setAttribute("playsinline",""); v.preload="auto"; s.el=v; s.tex=new THREE.Texture(v); s.w=1280; s.h=720; v.addEventListener("loadeddata",()=>{ s.ready=true; s.w=v.videoWidth; s.h=v.videoHeight; s.tex.needsUpdate=true; }); }
  else { const i=new Image(); i.crossOrigin="anonymous"; i.onload=()=>{ s.ready=true; s.w=i.naturalWidth; s.h=i.naturalHeight; s.tex.needsUpdate=true; }; i.src=s.url; s.el=i; s.tex=new THREE.Texture(i); }
  s.tex.minFilter=s.tex.magFilter=THREE.LinearFilter; s.tex.generateMipmaps=false; return s; }
F.clip=clip;
const playV=(s,rate)=>{ if(!s||!s.vid) return; const v=s.el; if(rate&&Math.abs(v.playbackRate-rate)>.004) v.playbackRate=Math.max(.25,Math.min(3,rate)); if(v.paused){ const p=v.play(); p&&p.catch(()=>{}); } if(v.readyState>=2&&v.currentTime!==s.ct){ s.ct=v.currentTime; s.tex.needsUpdate=true; s.ready=true; } };
const stopV=s=>{ if(s&&s.vid&&s.el&&!s.el.paused) s.el.pause(); };

/* ---------- the shader: two shots crossfading, plus light, smoke and lasers on top ---------- */
const FS=`precision highp float; varying vec2 v; uniform sampler2D a,b; uniform vec4 ra,rb; uniform float m,beat,amp,lo,hi,pulse,hype,t,ex,sat,fog,ice,co2,las,red,fire,asp,warm,bars,sweep,grain; uniform vec3 c0,c1;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ float s=0.,q=.5; for(int i=0;i<4;i++){ s+=q*n(p); p=p*2.03+7.1; q*=.5; } return s; }
vec2 bob(vec2 u){ if(amp<.0004) return u; float k=smoothstep(lo-.01,lo+.05,u.y)*(1.-smoothstep(hi-.05,hi+.02,u.y)); float d=clamp((u.y-lo)/(hi-lo),0.,1.), s=mix(.3,1.,d); float q=n(vec2(u.x*mix(46.,13.,d),u.y*mix(26.,7.,d))); float p=beat+q*.22; u.y+=k*amp*s*(.35+q)*(abs(sin(3.14159*p))-.5); u.x+=k*amp*.45*s*(q-.5)*sin(3.14159*p); return u; }
vec3 s(sampler2D x,vec4 r,vec2 p,float w){ vec2 u=(p-.5)*r.zw+r.xy; if(w>.5) u=bob(u); return texture2D(x,vec2(u.x,1.-u.y)).rgb; }
uniform float wa,wb;
void main(){ vec2 p=vec2(v.x,1.-v.y); vec3 c=m>=.999? s(b,rb,p,wb) : m<=.001? s(a,ra,p,wa) : mix(s(a,ra,p,wa),s(b,rb,p,wb),smoothstep(0.,1.,m));
 float l=dot(c,vec3(.3,.59,.11)); c+=c*smoothstep(.32,.95,l)*pulse*.75; c+=mix(c0,c1,p.x)*pulse*.05*(1.-p.y); c=mix(vec3(l),c,sat);
 if(sweep>.001){ float x=fract(t*.13)*1.8-.4; c+=vec3(1.,.93,.8)*sweep*exp(-pow((p.x-x)*5.,2.))*(.25+l)*.5; }
 if(red>.001) c=mix(c,vec3(l*1.5+c.r*.5,l*.12,l*.14),red*.8);
 vec2 q=vec2((p.x-.5)*asp,p.y);
 if(las>.001){ vec3 z=vec3(0.); for(int i=0;i<9;i++){ float f=float(i)-4.; float an=f*.17+sin(t*.8+f*.5)*.22; vec2 o=vec2(f*.02,.1), d=vec2(sin(an),cos(an)); vec2 w=q-o; float e=abs(w.x*d.y-w.y*d.x), g=step(0.,dot(w,d)); z+=mix(vec3(.15,1.,.35),c1,step(.5,fract(floor(beat/32.)*.5)))*g*(exp(-e*520.)*1.1+exp(-e*70.)*.16)*(.55+.45*fb(w*7.+t*.5)); } c+=z*las; }
 if(ice>.001){ for(int i=0;i<6;i++){ float x=(float(i)-2.5)*.3*asp*.62; float y=p.y, w=.012+y*.15, k=exp(-pow((q.x-x-(fb(vec2(y*5.-t*3.,float(i)*9.))-.5)*.14*y)/w,2.)); float fr=smoothstep(0.,.12,ice*2.2-y); c=mix(c,vec3(.93,.96,1.),clamp(k*fr*(.35+fb(vec2(q.x*9.,y*7.-t*5.)))*min(1.,ice*2.),0.,.9)); } }
 if(co2>.001){ for(int i=0;i<4;i++){ float x=(i<2? -1.:1.)*(.26+.16*mod(float(i),2.))*asp; float y=max(0.,.74-p.y), w=.014+y*.13, k=exp(-pow((q.x-x-(fb(vec2(y*6.-t*4.,float(i)*5.))-.5)*.12*y)/w,2.))*step(p.y,.76); c=mix(c,vec3(.94,.97,1.),clamp(k*smoothstep(0.,.1,co2*1.3-y)*(.3+fb(vec2(q.x*10.,y*8.-t*7.)))*min(1.,co2*1.6),0.,.88)); } }
 if(fire>.001){ for(int i=0;i<4;i++){ float x=(i<2? -1.:1.)*(.3+.13*mod(float(i),2.))*asp; float y=max(0.,.72-p.y), k=exp(-pow((q.x-x-(fb(vec2(y*9.-t*6.,float(i)*5.))-.5)*.1)/(.022+.03*(1.-y*2.)),2.))*smoothstep(.5*fire+.02,.0,y)*step(p.y,.74); float f=k*(.5+fb(vec2(q.x*14.,y*10.+t*8.))); c+=vec3(1.,.45,.1)*f*1.7+vec3(1.,.8,.4)*f*f; c+=vec3(1.,.4,.1)*.03*fire; } }
 if(fog>.001){ float f=fb(vec2(q.x*2.2+t*.05,p.y*3.-t*.03)); c=mix(c,mix(c0,vec3(.8),.75)*(.3+l*.7),fog*f*.75); }
 c*=ex; c+=(h(v*900.+t)-.5)*grain; vec2 d=v-.5; c*=1.-dot(d,d)*.55; if(bars>.001){ float y=abs(v.y-.5); c*=1.-smoothstep(.5-bars-.001,.5-bars,y); }
 gl_FragColor=vec4(c,1.); }`;
function init(){
  if(F.R) return true; const cv=$("cv3"); try{ F.R=R3.renderer=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true,powerPreference:"high-performance"}); }catch(e){ return false; }
  const R=F.R; F.res=()=>{ const w=Math.max(320,innerWidth), h=Math.max(240,innerHeight); let l=0; try{ l=Math.min(3,+localStorage.getItem("res-gfx")||0); }catch(e){} return Math.max(.8,Math.min(2,window.devicePixelRatio||1,Math.sqrt(3.2e6*[1,.75,.55,.42][l]/(w*h)))); }; F.prMax=F.pr=F.res(); R.setPixelRatio(F.pr); R.toneMapping=THREE.ACESFilmicToneMapping; R.toneMappingExposure=1.12; R.outputEncoding=THREE.sRGBEncoding; R.autoClear=false;
  const blk=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1,THREE.RGBAFormat); blk.needsUpdate=true; F.blk=blk; const V=(x=0,y=0,z=1,w=1)=>new THREE.Vector4(x,y,z,w), U={a:{value:blk},b:{value:blk},ra:{value:V(.5,.5)},rb:{value:V(.5,.5)},c0:{value:new THREE.Color(1,0,.4)},c1:{value:new THREE.Color(0,.8,1)}};
  "m,beat,amp,lo,hi,pulse,hype,t,ex,sat,fog,ice,co2,las,red,fire,asp,warm,bars,sweep,grain,wa,wb".split(",").forEach(k=>U[k]={value:0}); U.m.value=U.ex.value=U.sat.value=1; U.grain.value=.022; F.U=U;
  F.scene=new THREE.Scene(); F.cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1); const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:U,vertexShader:"varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }",fragmentShader:FS,depthTest:false,depthWrite:false})); q.frustumCulled=false; F.scene.add(q);
  const cg=new THREE.PlaneGeometry(1,1); F.cm=new THREE.InstancedMesh(cg,new THREE.MeshBasicMaterial({side:THREE.DoubleSide,toneMapped:false}),260); F.cm.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(780),3); F.cs=new THREE.Scene(); F.cs.add(F.cm); F.cc=new THREE.OrthographicCamera(-1,1,1,-1,-2,2); F.o=new THREE.Object3D(); F.col=new THREE.Color();
  DK.build(R); R3.cam=DK.cam; cv.addEventListener("webglcontextlost",e=>e.preventDefault()); return true;
}
/* go to a shot: crossfade over `sec` */
function to(n,sec=.5){ const s=clip(n); if(!s||F.b===s) return s; if(F.a&&F.a!==s&&F.a!==F.b) stopV(F.a); F.a=F.b; F.ka=F.kb; F.b=s; F.kb={warp:false}; F.m=F.a? 0 : 1; F.sp=1/Math.max(.05,sec); playV(s); return s; }
F.to=to;
/* place a picture on screen: scale, and which point of the picture sits at which point of the screen */
function rect(u,s,asp,scale,px,py,sx,sy){ if(!s) return; const ia=s.w/s.h; let zx,zy; if(asp>ia){ zx=1; zy=ia/asp; } else { zy=1; zx=asp/ia; } zx/=scale; zy/=scale; let cx=px-(sx-.5)*zx, cy=py-(sy-.5)*zy; cx=Math.max(zx/2,Math.min(1-zx/2,cx)); cy=Math.max(zy/2,cy); u.value.set(cx,cy,zx,zy); }

F.enter=async function(v){ if(!PACKS[v.id]&&typeof WALK!=='undefined'){ F.v=v; F.fx={}; F.conf.length=0; F.day=false; DK.setRoom(null,v.scene.pal); DK.view=DK.viewT=0; DK.live=null; DK.on=false; return; } F.v=v; F.fx={}; F.conf.length=0; F.a=F.b=null; F.m=1; F.shot=""; F.day=v.scene.outdoor&&(v.scene.time==="day"||v.scene.time==="sunset"||v.scene.time==="sunrise"); const p=v.scene.pal; F.U.c0.value.set(p[0]); F.U.c1.value.set(p[1]||p[0]); DK.setRoom(null,p); DK.view=DK.viewT=0; DK.live=null; DK.on=false;
  F.L=LEDGE[v.id]||.8; F.H=HEAD[v.id]||.44;
  F.pack("talk").catch(()=>{}); try{ await F.pack(v.id); }catch(e){ console.log("film",e.message); } if(F.v!==v) return; [v.id+"_g",v.id+"_p","x_"+v.id,DOOR[v.id]||"d_club",HALL[v.id]||"c_club"].forEach(clip);
  const g=clip(v.id+"_g"); if(g){ const go=()=>{ if(F.v!==v) return; const c=document.createElement("canvas"); c.width=640; c.height=360; c.getContext("2d").drawImage(g.el,0,0,640,360); DK.setRoom(c,p); }; if(g.el.readyState>=2) go(); else g.el.addEventListener("loadeddata",go,{once:true}); } };
F.ready=v=>!!(F.src[v.id+"_g"]&&F.src["x_"+v.id]);
const beatRate=(s,bpm)=>{ const beats=Math.max(1,Math.round((s.el.duration||4)*2)); return bpm/60*(s.el.duration||4)/beats; };   // clips are filmed at 120 BPM
/* hold the loop to the beat: the dancers bounce on your kick, not near it */
function lock(s,bp,bpm){ if(!s||!s.vid||!s.el.duration) return playV(s); const D=s.el.duration, n=Math.max(1,Math.round(D*2)), want=(((bp%n)+n)%n)/n*D; let e=want-s.el.currentTime; if(e>D/2) e-=D; if(e<-D/2) e+=D; const base=beatRate(s,bpm); const fr=((e/D*n)%1+1.5)%1-.5; playV(s,base*(1+Math.max(-.12,Math.min(.12,fr*.35)))); }

F.draw=function(dt,shot){
  if(!F.R||!S) return; const U=F.U, v=S.v, t=performance.now()/1000%600, J=S.J, bp=J.beatPos||0, bpm=J.bpm>70? J.bpm : 124, asp=Math.max(.3,W/Math.max(1,H)), dance=S.dance||0, hype=S.hype||0, fx=F.fx;
  for(const k in fx) fx[k]=Math.max(0,fx[k]-dt);
  U.t.value=t; U.asp.value=asp; U.beat.value=bp; let bars=0, ex=1, amp=0, sweep=0, sat=1, dk=0;
  const g=v.id+"_g", pk=v.id+"_p";
  if(shot==="drive"){ to("x_"+v.id,.01); const u=(typeof ARR!=="undefined"?ARR.t:0)/7; F.kb.r=[1.02+u*.34,.5,.56-u*.02,.5,.52]; bars=.036; sweep=F.day?0:.6; ex=.98+.02*Math.sin(t*2.3); }
  else if(shot==="door"){ to(DOOR[v.id]||"d_club",.45); F.kb.r=[1,.5,.5,.5,.5]; bars=.036; playV(F.b,1); }
  else if(shot==="backstage"){ to(HALL[v.id]||"c_club",.45); const u=Math.max(0,((typeof ARR!=="undefined"?ARR.t:0)-12.6)/5.6); F.kb.r=[1.02+u*u*.75,.5,.5,.5,.5]; bars=.036; ex=1+u*u*.5; playV(F.b,1); }
  else if(shot==="talk"){ const nm=F.src[F.talker]? F.talker : F.src.t_promoter? "t_promoter" : DOOR[v.id]||"d_club", q=asp<1, R=q?[1,({t_promoter:.58})[nm]||.5,.4,.5,.34]:[1.34,({t_promoter:.6,t_teacher:.46})[nm]||.5,.4,.3,.42]; F.tq=F.tq||{}; if(F.tq.n!==nm){ F.tq={n:nm,k:0,w:0}; const s=to(nm,.35); if(s&&s.vid) s.el.currentTime=.25; } F.tq.w-=dt;
    const seg=F.talking? [.25,1.72] : [1.95,2.95], cur=F.b; if(cur&&cur.vid&&nm[0]==="t"&&cur.el.readyState>=2&&F.tq.w<=0&&(cur.el.currentTime>seg[1]-.2||cur.el.currentTime<seg[0]-.15)){ F.tq.k^=1; const o=clip(nm+(F.tq.k?"~2":"")); if(o){ o.el.currentTime=seg[0]; to(o.n,.2); F.tq.w=.35; } }
    F.kb.r=R; if(F.ka) F.ka.r=F.ka.r||R; playV(F.b,F.talking?1:.7); }
  else { // the room
    const peak=S.burst>.35||F.hands>0||(hype>.8&&dance>.7&&Math.floor(bp/16)%2===1); F.hands=Math.max(0,F.hands-dt); F.pkT=peak? 1.2 : Math.max(0,(F.pkT||0)-dt); to(F.pkT>0&&F.src[pk]? pk : g, peak?.28:.7);
    const lazy=J.isReal? Math.max(.42,Math.min(1,.4+dance*1.15)) : 1; [F.a,F.b].forEach(s=>{ if(s&&(s.n===g||s.n===pk)) lazy<.97? playV(s,beatRate(s,bpm)*lazy) : lock(s,bp,bpm); });
    amp=(.0035+.0125*dance)*(J.kick===false?.35:1)*(S.wreckT>0?.15:1); let r;
    if(shot==="cine"||shot==="floor"){ const k=shot==="floor"? 4 : Math.floor(S.cineT/8)%4, u=(S.cineT%8)/8, e=[[1.02+u*.1,.5,.45,.5,.5],[1.75,.3+u*.12,.42,.5,.5],[1.75,.7-u*.12,.42,.5,.5],[1.45-u*.2,.5,.6,.5,.62],[1.5,.5+(S.yaw||0)*.22,F.L-.17+(S.pitch||0)*-.1,.5,.6]][k]; r=e; bars=shot==="cine"?.05:0; if(F.ck!==k){ F.ck=k; } }
    else { const u=DK.view*DK.view*(3-2*DK.view), rv=shot==="reveal"&&typeof ARR!=="undefined"&&ARR.on? smooth(18.2,22.6,ARR.t) : 1; if(shot==="reveal"&&typeof ARR!=="undefined"&&ARR.on){ DK.viewT=ARR.t<20? 1 : 0; ex=.02+.98*smooth(18.3,21.2,ARR.t); } r=[1.12+u*.2,.5+(S.yaw||0)*.045,F.L,.5,(asp<1?.715:.742)-u*(asp<1?.2:.23)]; dk=1; }
    [F.ka,F.kb].forEach((k,i)=>{ const s=i?F.b:F.a; if(k&&s&&(s.n===g||s.n===pk)){ k.r=r; k.warp=true; } });
    if(J.isReal){ sat=.8+.2*Math.min(1,dance*2.2); ex*=.86+.18*Math.min(1,hype*1.3); }
  }
  if(F.m<1) F.m=Math.min(1,F.m+dt*(F.sp||2)); if(F.m>=1&&F.a){ stopV(F.a!==F.b?F.a:null); }
  const A0=F.a||F.b, B0=F.b; if(A0) playV(A0.el&&!A0.el.paused?A0:null); U.a.value=A0&&A0.ready?A0.tex:F.blk; U.b.value=B0&&B0.ready?B0.tex:(A0&&A0.ready?A0.tex:F.blk); U.m.value=B0&&B0.ready?F.m:0; const kr=(k,s,u)=>{ if(k&&k.r&&s) rect(u,s,asp,...k.r); }; kr(F.ka||F.kb,A0,U.ra); kr(F.kb,B0,U.rb); U.wa.value=F.ka&&F.ka.warp?1:0; U.wb.value=F.kb&&F.kb.warp?1:0; if(B0&&!B0.ready&&!(A0&&A0.ready)&&F.v) ex*=.0;
  const pulse=(S.beatFlash||0)*(shot==="drive"||shot==="door"||shot==="talk"||shot==="backstage"?0:.25+hype*.75)*(F.day?.35:1); U.pulse.value=pulse; U.hype.value=hype; U.amp.value=amp; U.lo.value=F.H-.02; U.hi.value=F.L; U.bars.value=asp>1.2?bars:0; U.sweep.value=sweep; U.sat.value=sat;
  // effects you fire from the booth
  const jet=(S.co2=S.co2.filter(j=>(j.life-=dt)>0)).reduce((m,j)=>Math.max(m,j.life),0); U.co2.value=jet; U.ice.value=fx.ice?Math.min(1,fx.ice/2.6*1.4):0; U.las.value=Math.max(fx.laser>0?Math.min(1,fx.laser):0,(v.scene.lasers&&hype>.62&&J.isReal)?.3+.25*Math.sin(bp*.39):0)*(dk||bars?1:0); U.red.value=fx.red>0?Math.min(1,fx.red):0; U.fog.value=fx.fog>0?Math.min(1,fx.fog/3):0; U.fire.value=S.flames>0?Math.min(1,S.flames):0;
  if(fx.black>1.4) ex*=.05; else if(fx.black>0) ex*=1.25-.25*(1.4-fx.black)/1.4+.0; if(fx.flick>0) ex*=SAFE()? .45+.55*Math.abs(Math.cos(fx.flick*1.2)) : (Math.floor(t*9)%3?1:.3); U.ex.value=ex;
  $("strobe").style.opacity="0";
  if(v.id==="dc10"||v.id==="solidgrooves"){ S.planeT-=dt; if(S.planeT<0){ S.planeT=70+Math.random()*60; if(J.isReal&&cd("plane",50)){ toast("A jet comes in low over the roof. The whole room screams with it."); F.hands=3; } } }
  F.R.clear(); F.R.render(F.scene,F.cam); confetti(dt,asp);
  if(dk){ DK.on=true; DK.setYaw=0; if(setup&&setup.src!=="decks"&&J.isReal) DK.feedLive(A.an,J); DK.update(dt,{yaw:S.yaw*.12,pitch:0,pulse:S.beatFlash||0,hype,day:F.day,level:J.isReal? Math.min(1,(J.rmsS||0)*2.6) : .0}); DK.render(); } else DK.on=false;
  if(J&&J.isReal) updBubbles();
};
function confetti(dt,asp){ const L=S.confetti; if(!L.length){ if(F.cn){ F.cm.count=0; F.cn=0; } return; } S.confetti=L.filter(f=>(f.y+=f.vy*dt*1.4)>-1); const n=F.cn=Math.min(260,S.confetti.length), o=F.o; F.cm.count=n; for(let i=0;i<n;i++){ const f=S.confetti[i]; f.r+=dt*5; const z=6/(3+f.z*.55); o.position.set((f.x+Math.sin(f.r*.6)*.4)*z*.075/asp*1.2,(f.y*.19-.75)*Math.min(1.4,z),0); o.rotation.set(f.r,f.r*.7,f.r*.4); const q=.017*z; o.scale.set(q/asp*1.1,q*1.7,1); o.updateMatrix(); F.cm.setMatrixAt(i,o.matrix); F.cm.setColorAt(i,F.col.set(f.c)); } F.cm.instanceMatrix.needsUpdate=true; F.cm.instanceColor.needsUpdate=true; F.R.render(F.cs,F.cc); }
F.reset=()=>{ F.tq=null; }; F.stop=()=>{ Object.values(F.src).forEach(s=>stopV(s)); F.v=null; };
F.init=init; return F;
})();

/* ---------- the game's camera, arrivals and conversations now use the filmed scenes ---------- */
init3D=function(){ R3.ok=FILM.init(); R3.inited=true; R3.comp=null; $("cv3").classList.toggle("hidden",!R3.ok); $("cv").classList.toggle("hidden",R3.ok); return R3.ok; };
build3D=function(v){ if(!init3D()) return; R3.v=v; R3.scene={fog:{}}; R3.hemi={}; R3.fogBase=0; R3.hemiBase=0; R3.djX=0; R3.SH=0; R3.ppl=null; R3.friends=null; R3.fx=FILM.fx; const grp=()=>({visible:false}); R3.arr={plan:arrivalPlan(v),dash:{},npcs:[],warm:{grp:grp()},talker:{grp:grp()}}; FILM.enter(v); R3.fx=FILM.fx; };
draw3D=function(dt,o){ FILM.draw(dt,o? o.shot : S.cam); };
npc=function(){ return {grp:{visible:false}}; }; poseNPC=function(){};
arrivalCam=function(t){ return {x:0,y:0,z:0,shot:t<7?"drive":t<12.6?"door":t<18.2?"backstage":"reveal"}; };
venueSpecial=(old=>v=>old(v))(venueSpecial);
perfStep=function(now){ const F=FILM; if(!F.R) return; const d=(now-(F.pt||now))/1000; F.pt=now; if(document.body.classList.contains("w3set")&&window.W3&&W3.pace) W3.pace(d); const p=F.res(); if(Math.abs(p-F.pr)>.02){ F.pr=p; F.R.setPixelRatio(p); resize(); } };   // one sharpness for the whole picture. It steps down once if the machine needs it and stays there
/* wait for the pictures before the car pulls up */
const runArrival0=runArrival; runArrival=function(){ const v=S.v, go=()=>{ if(!S||S.v!==v) return; $("fade").innerHTML=""; runArrival0(); }; if(FILM.ready(v)){ go(); return; }
  $("live").classList.add("arriving"); const f=$("fade"); f.style.opacity=1; f.innerHTML=`<div class="fl"><div class="tc-sub">${esc(v.city)}</div><div class="tc-title">${esc(v.name)}</div><div class="fl-b"><i></i></div></div>`; const t0=performance.now(), tm=setInterval(()=>{ const p=FILM.prog[v.id]||0, b=f.querySelector("i"); if(b) b.style.width=Math.round(p*100)+"%"; if(!S||S.v!==v){ clearInterval(tm); f.innerHTML=""; f.style.opacity=0; return; } if(FILM.ready(v)||performance.now()-t0>45000){ clearInterval(tm); go(); } },120); };
const openDialogue0=openDialogue; openDialogue=function(cb){ FILM.talker=FILM.TALK(buildDialogueName()); openDialogue0(cb); FILM.talker=FILM.TALK(DLG.d.name); $("live").classList.add("talking"); };
function buildDialogueName(){ return ""; }
const dlgSay0=dlgSay; dlgSay=function(t){ dlgSay0(t); if(DLG.d) FILM.talker=FILM.TALK(DLG.d.name); FILM.talking=true; };
const dlgFrame0=dlgFrame; dlgFrame=function(now){ if(!DLG.on) return; const dt=Math.max(0,Math.min(.05,(now-DLG.last)/1000)); DLG.last=now;
  if(DLG.shown<DLG.full.length){ DLG.typeT+=dt*48; const n=Math.min(DLG.full.length,Math.floor(DLG.typeT)); if(n>DLG.shown){ DLG.shown=n; $("dlgLine").textContent=DLG.full.slice(0,n); } FILM.talkEnd=now+500; } FILM.talking=now<(FILM.talkEnd||0); S.J.beatPos+=dt*124/60; FILM.draw(dt,"talk"); RAF(dlgFrame); };
const closeDialogue0=closeDialogue; closeDialogue=function(){ $("live").classList.remove("talking"); closeDialogue0(); };
/* hands up, drops and specials move the crowd at once */
const crowdAction0=crowdAction; crowdAction=function(k){ const b=S&&S.burst; crowdAction0(k); if(S&&(k==="hands"||k==="special")&&S.burst>b) FILM.hands=k==="hands"&&S.hype<=.55?1.6:3.4; };
const moment0=moment; moment=function(kind,text,pts,t){ if((kind==="drop"||kind==="peak")&&pts>0) FILM.hands=4; return moment0(kind,text,pts,t); };
