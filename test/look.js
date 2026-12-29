/* ===================== LOOK: moving LED wall, full-screen sets, venue art ===================== */
const LED_FS=`varying vec2 vUv; uniform float b,h,m; uniform vec3 c0,c1,c2; float bar(float x,float w){ return smoothstep(w,0.,abs(fract(x)-.5)); }
void main(){ vec2 p=(vUv-.5)*vec2(3.2,1.); float k=.5+.5*cos(6.283*b), v=0.; float r=length(p), a=atan(p.y,p.x);
 if(m<.5) v=bar(r*3.-b*.5,.16)*smoothstep(.05,.3,r); else if(m<1.5) v=bar(abs(p.x)*2.6+abs(p.y)*1.6-b*.5,.15); else if(m<2.5){ float x=floor(vUv.x*28.); float e=abs(sin(x*1.7+b*1.57))*.6+abs(sin(x*.6-b*.7))*.35; v=step(abs(p.y)*1.7,e)*step(.18,fract(vUv.x*28.)); } else v=bar(a*2.546+b*.125,.14)*smoothstep(.02,.5,r)+smoothstep(.2,.0,r)*k;
 vec3 col=mix(c0,c1,.5+.5*sin(p.x*1.6+b*.39)); col=mix(col,c2,smoothstep(.8,1.,k)*.35); vec2 g=fract(vUv*vec2(160.,54.))-.5; float dot_=.55+.45*smoothstep(.5,.2,max(abs(g.x),abs(g.y)));
 gl_FragColor=vec4((col*v*(.5+h*.9+k*.35)+col*.035)*dot_,1.); }`;
const buildLook=build3D;
build3D=function(v){ buildLook(v); if(!R3.scene) return; const D=v.scene.depth;
  if(R3.wall){ R3.wall.visible=false; const w=Math.min(15,D*1.3-3); const mt=new THREE.ShaderMaterial({uniforms:{b:{value:0},h:{value:.3},m:{value:0},c0:{value:R3.pal[0]},c1:{value:R3.pal[1]},c2:{value:R3.pal[2]}},vertexShader:"varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",fragmentShader:LED_FS});
    const led=new THREE.Mesh(new THREE.PlaneGeometry(w,w*.34),mt); led.position.set(0,w*.17+1.5,-1.75); R3.scene.add(led); R3.led=mt; } else R3.led=null; };
const drawLook=draw3D;
draw3D=function(){ if(R3.led&&S&&S.J){ const bp=S.J.beatPos||0; R3.led.uniforms.b.value=bp; R3.led.uniforms.h.value=S.hype||.3; R3.led.uniforms.m.value=((Math.floor(bp/32)%4)+4)%4; } return drawLook.apply(null,arguments); };
const showLook=show;
show=function(id){ document.body.classList.toggle("playing",id==="live"); showLook(id); };
const homeLook=renderHome;
renderHome=function(){ homeLook(); document.querySelectorAll(".gig[data-venue]").forEach(g=>{ const a=ART(g.dataset.venue), sw=g.querySelector(".sw"); if(a&&sw){ sw.style.setProperty("background",`linear-gradient(180deg,rgba(0,0,0,.05),rgba(0,0,0,.75)),url(${a}) center/cover`,"important"); sw.style.setProperty("filter","none","important"); } }); };
const setupLook=openSetup;
openSetup=function(v,l){ setupLook(v,l); const a=ART(v.id); if(a) $("sheetCard").insertAdjacentHTML("afterbegin",`<div class="vart" style="background-image:url(${a})"></div>`); };
PACKING.art.then(()=>{ const a=ART("home"), b=$("bgRot"); if(a&&b) b.style.backgroundImage=`url(${a})`; if(!$("home").classList.contains("hidden")) renderHome(); }).catch(e=>console.log("art load",e));
