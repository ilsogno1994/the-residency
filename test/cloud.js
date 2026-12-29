/* The Residency cloud: accounts, saves, metrics, live B2B, AI Billy.
   With url/key empty everything quietly does nothing and the game stays offline. */
(function(){
"use strict";
const CFG=Object.assign({ url:"", key:"",             // Supabase project URL and PUBLISHABLE key only. Never the secret key.
  lib:"https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2",
  iceServers:[{urls:"stun:stun.l.google.com:19302"}],  // add a TURN server here for strict networks
  billy:false,                                         // set true once the billy function is deployed with its key
  beatMs:30000, lobbyMs:10000 }, window.CLOUD_CONFIG||{});
const META="res-cloud-meta", BACKUP="res-backup-";
const enabled=()=>!!(CFG.url&&CFG.key);
let sb=null, user=null, booting=null, hooks={}, sid=null, beatT=0, lobbyT=0, avail=false, players=[], invites=[], sentId=null, invCh=null, match=null;
let saving=null, again=null, ready=false, loading=null, ver=0, authSeq=0, applying=Promise.resolve();
const listeners={};
const on=(ev,fn)=>{ (listeners[ev]=listeners[ev]||new Set()).add(fn); return ()=>listeners[ev].delete(fn); };
const emit=(ev,d)=>{ for(const fn of listeners[ev]||[]) try{ fn(d); }catch(e){ console.error("cloud",e); } };
const off={ok:false, offline:true};
const fail=e=>({ok:false, error:(e&&e.message)||String(e)});
const ls={ get(k){ try{ return JSON.parse(localStorage.getItem(k)); }catch(e){ return null; } }, set(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} }, del(k){ try{ localStorage.removeItem(k); }catch(e){} } };
const copy=o=>JSON.parse(JSON.stringify(o));
async function rpc(name,args){ const {data,error}=await sb.rpc(name,args||{}); if(error) throw error; return data; }

/* ---------- start ---------- */
// hooks: getCareer(), setCareer(obj), blankCareer(), isPlaying()
function init(h){ if(h) hooks=h; if(!enabled()) return Promise.resolve(off); return booting||(booting=boot().catch(e=>{ booting=null; return fail(e); })); }
async function ensure(){ const r=await init(); if(!sb) throw new Error(r.error||"Can’t reach the server"); }
async function boot(){
  if(!window.supabase) await new Promise((ok,no)=>{ const s=document.createElement("script"); s.src=CFG.lib; s.onload=ok; s.onerror=()=>no(new Error("Can’t reach the server")); document.head.append(s); });
  if(!sb){ sb=window.supabase.createClient(CFG.url,CFG.key);
    // never await Supabase calls inside this callback: it holds the auth lock
    sb.auth.onAuthStateChange((ev,s)=>{ setTimeout(()=>applyUser(s&&s.user||null),0); if(ev==="PASSWORD_RECOVERY") emit("newPassword",{}); });
    document.addEventListener("visibilitychange",()=>beat(document.visibilityState==="visible"?"back":"leaving")); }
  const {data}=await sb.auth.getSession(); await applyUser(data.session&&data.session.user||null);
  return {ok:true, user:user&&user.id};
}
function applyUser(u){ if((u&&u.id)===(user&&user.id)) return applying; return applying=switchUser(u); }
async function switchUser(u){
  const seq=++authSeq, had=!!user; user=u; ready=false; ver=0; if(had) stopAll();
  if(u){
    await tryLoad(); if(seq!==authSeq) return;
    await startSession(); if(seq!==authSeq) return; watchInvites(); await resumeMatch().catch(()=>{});
    if(seq!==authSeq) return;
  }
  emit("auth",{user:u?{id:u.id,email:u.email}:null});
}
function stopAll(){ leaveRoom(); clearInterval(beatT); clearInterval(lobbyT); beatT=lobbyT=0; avail=false; sid=null; players=[]; invites=[]; sentId=null; again=null;
  if(match) closeMatch("signed out"); if(invCh){ sb.removeChannel(invCh); invCh=null; } }

/* ---------- accounts ---------- */
const here=()=>location.origin+location.pathname;
async function signUp(email,password,alias,inv){ if(!enabled()) return off; try{ await ensure();
  const {data,error}=await sb.auth.signUp({email,password,options:{data:Object.assign({alias:String(alias||"DJ").slice(0,28)},inv?{invite:inv.code,invite_key:inv.key}:{}), emailRedirectTo:here()}}); if(error) throw error;
  if(data.session) await applyUser(data.user); return {ok:true, needsEmailConfirm:!data.session}; }catch(e){ return fail(e); } }
async function signIn(email,password){ if(!enabled()) return off; try{ await ensure(); const {data,error}=await sb.auth.signInWithPassword({email,password}); if(error) throw error; await applyUser(data.user); return {ok:true}; }catch(e){ return fail(e); } }
// Refuses if the last progress could not be saved, unless force is passed.
async function signOut(o){ if(!user) return off; const force=!!(o&&o.force);
  const s=await save(); if(!s.ok&&!force) return {ok:false, unsaved:true, error:"Your latest progress isn’t saved yet. Check your connection."};
  if(match) await leaveMatch(); if(avail) await setAvailable(false); await beat("leaving");
  try{ const {error}=await sb.auth.signOut({scope:"local"}); if(error) throw error; await applyUser(null); ls.del(META);
    if(hooks.setCareer&&hooks.blankCareer) hooks.setCareer(hooks.blankCareer()); return {ok:true}; }catch(e){ return fail(e); } }
async function resetPassword(email){ if(!enabled()) return off; try{ await ensure(); const {error}=await sb.auth.resetPasswordForEmail(email,{redirectTo:here()}); if(error) throw error; return {ok:true}; }catch(e){ return fail(e); } }
async function setPassword(password){ if(!user) return off; try{ const {error}=await sb.auth.updateUser({password}); if(error) throw error; return {ok:true}; }catch(e){ return fail(e); } }
async function deleteAccount(){ if(!user) return off; try{ await rpc("delete_my_account"); await sb.auth.signOut({scope:"local"}); await applyUser(null); ls.del(META); return {ok:true}; }catch(e){ return fail(e); } }
function guest(){ emit("auth",{user:null,guest:true}); return {ok:true, guest:true}; }

/* ---------- saves ---------- */
const progressed=c=>!!c&&((c.xp||0)>0||(c.history||[]).length>0);
const lastSet=c=>Math.max(0,...(c.history||[]).map(h=>+h.at||0));
// Same player on two devices: the one who played last leads, and nothing earned on the other is lost. Cash follows the leader so it can't be doubled.
function mergeCareer(x,y){
  const xFirst=lastSet(x)>lastSet(y)||(lastSet(x)===lastSet(y)&&(x.xp||0)>=(y.xp||0)), lead=xFirst?x:y, rest=xFirst?y:x, m=Object.assign(copy(rest),copy(lead));
  for(const k of ["gear","crew","b2bDone","invites"]) m[k]=[...new Set([...(lead[k]||[]),...(rest[k]||[])])];
  const seen=new Set(); m.history=[...(lead.history||[]),...(rest.history||[])].filter(h=>{ const k=h.at? h.at+"|"+h.venue : JSON.stringify(h); if(seen.has(k)) return false; seen.add(k); return true; }).sort((a,b)=>(a.at||0)-(b.at||0)).slice(-30);
  for(const k of ["xp","rep","followers"]) m[k]=Math.max(x[k]||0,y[k]||0);
  m.played=Object.assign({},rest.played); for(const v in lead.played||{}){ const o=m.played[v]; if(!o||(lead.played[v].score||0)>=(o.score||0)) m.played[v]=lead.played[v]; }
  if(x.badges||y.badges) m.badges=Object.assign({},rest.badges,lead.badges);
  return m;
}
function setMeta(uid,dirty){ ls.set(META,{uid,version:ver,dirty}); }
function tryLoad(){ return loading||(loading=load().catch(e=>{ emit("error",fail(e)); return fail(e); }).finally(()=>{ loading=null; })); }
async function load(){
  if(!user) return off; const uid=user.id; const {data:row,error}=await sb.from("careers").select("data,version").eq("user_id",uid).maybeSingle(); if(error) throw error;
  if(!user||user.id!==uid) return off;
  const mine=copy(hooks.getCareer()), meta=ls.get(META), same=!!meta&&meta.uid===uid; let use=mine, push=false;
  if(meta&&!same&&meta.dirty) ls.set(BACKUP+meta.uid,mine);                                         // someone else's unsaved progress: keep it aside
  if(!row){ if(meta&&!same&&hooks.blankCareer) use=hooks.blankCareer(); push=true; }                // a new account takes over a guest career, never another player's
  else if(!same){ if(!meta&&progressed(mine)) ls.set(BACKUP+"guest",mine); use=row.data; }           // the cloud wins; guest progress is kept aside
  else if(meta.version===row.version) push=!!meta.dirty;                                             // this device is up to date or ahead
  else if(!meta.dirty) use=row.data;                                                                 // another device moved on
  else { use=mergeCareer(mine,row.data); push=true; }
  ver=row?row.version:0; ready=true; setMeta(uid,push);
  if(use!==mine&&hooks.setCareer) hooks.setCareer(copy(use)); if(push) await save(use);
  return {ok:true, pushed:push};
}
// Call after every local save. Saves never overlap, the newest state always goes last, and a failed one is retried on the next heartbeat.
function save(c){
  if(!user) return Promise.resolve(off); const uid=user.id;
  if(!ready){ const m=ls.get(META); if(m&&m.uid===uid) ls.set(META,Object.assign(m,{dirty:true})); return tryLoad(); }
  c=copy(c||hooks.getCareer()); setMeta(uid,true);
  if(saving){ again=c; return saving; }
  saving=(async()=>{ let next=c, res={ok:false,error:"Save is busy"};
    try{ for(let n=0;next&&n<8;n++){ const r=await rpc("save_career",{p_data:next,p_expected:ver}); if(!user||user.id!==uid) return off; ver=r.version;
        if(r.ok){ next=again; again=null; setMeta(uid,!!next); res={ok:true,version:ver}; }
        else { next=r.data? mergeCareer(again||next,r.data) : (again||next); again=null; setMeta(uid,true); if(hooks.setCareer) hooks.setCareer(copy(next)); emit("merged",{}); res={ok:false,error:"Save is busy"}; } }
      return res;
    }catch(e){ return fail(e); } finally{ saving=null; again=null; } })();
  return saving;
}
async function publishProfile(p){ if(!user) return off; const o={}; for(const k of ["alias","rating","djscore","momentum","level","sound","sets","look"]) if(p[k]!=null) o[k]= k==="alias"? String(p[k]).trim().slice(0,28)||"DJ" : k==="sound"? String(p[k]).slice(0,40) : Math.round(p[k]);
  try{ const {error}=await sb.from("profiles").update(o).eq("id",user.id); if(error) throw error; return {ok:true}; }catch(e){ return fail(e); } }

/* ---------- metrics ---------- */
const playing=()=>!!(hooks.isPlaying&&hooks.isPlaying());
async function startSession(){ try{ sid=await rpc("start_session",{p_platform:location.protocol==="file:"?"app":"web"}); }catch(e){ sid=null; } clearInterval(beatT); if(user) beatT=setInterval(()=>beat("tick"),CFG.beatMs); }
// A set still counts while the DJ is looking at rekordbox or Traktor; an idle background tab does not.
async function beat(why){ if(!user) return; if(why==="tick"&&document.visibilityState==="hidden"&&!playing()) return;
  try{ if(!sid) sid=await rpc("start_session",{p_platform:"web"}); const ok=await rpc("heartbeat",{p_session:sid,p_playing:playing(),p_count:why!=="back"||playing()}); if(!ok) await startSession(); }catch(e){}
  const m=ls.get(META); if(user&&!saving&&(!ready||(m&&m.dirty))) save(); }
async function track(name,props){ if(!user) return off; try{ const {error}=await sb.from("game_events").insert({name,props:props||{}}); if(error) throw error; return {ok:true}; }catch(e){ return fail(e); } }
async function myStats(){ if(!user) return null; try{ return await rpc("my_stats"); }catch(e){ return null; } }
async function ownerStats(){ if(!user) return null; try{ return await rpc("owner_dashboard"); }catch(e){ return null; } }   // null for everyone but the owner
async function ranks(){ if(!user) return []; try{ const {data,error}=await sb.from("public_players").select("*").not("rating","is",null).order("rating",{ascending:false}).limit(100); if(error) throw error; return data; }catch(e){ return []; } }

/* ---------- AI Billy: null means "use the scripted Billy" ---------- */
async function askBilly(question,state){ const q=String(question||"").trim().slice(0,300); if(!user||!CFG.billy||!q) return null;
  try{ const {data,error}=await Promise.race([sb.functions.invoke("billy",{body:{question:q,state:state||{}}}), new Promise((_,no)=>setTimeout(()=>no(new Error("slow")),12000))]);
    return !error&&data&&typeof data.answer==="string"&&data.answer.trim() || null; }catch(e){ return null; } }

/* ---------- the walkable world: who is in the same street or club as you ---------- */
let rm=null; const near=new Set();
async function joinRoom(id,me){ if(!user) return off; if(rm&&rm.id===id){ rm.me=me; return {ok:true}; } leaveRoom(); const r=rm={id,me,names:{},blocked:new Set()}; try{ await sb.realtime.setAuth(); const {data}=await sb.from("b2b_blocks").select("blocked_id"); (data||[]).forEach(b=>r.blocked.add(b.blocked_id)); }catch(e){} if(rm!==r||!user) return off;
  const okp=k=>k&&k!==user.id&&!r.blocked.has(k); r.ch=sb.channel("room:"+id,{config:{private:true,broadcast:{self:false},presence:{key:user.id}}});
  r.ch.on("presence",{event:"sync"},()=>{ if(rm!==r) return; const st=r.ch.presenceState(), ids=Object.keys(st).filter(okp).slice(0,30); r.names={}; ids.forEach(k=>r.names[k]=(st[k]&&st[k][0])||{}); near.forEach(k=>{ if(!r.names[k]){ near.delete(k); emit("roomPeer",{id:k,s:null}); } }); emit("room",{id,count:ids.length+1}); if(r.last) move(r.last); })
    .on("broadcast",{event:"m"},({payload:p})=>{ if(rm!==r||!p||!okp(p.i)||!r.names[p.i]||!Array.isArray(p.s)||p.s.length!==5||!p.s.slice(0,4).every(Number.isFinite)) return; near.add(p.i); const n=r.names[p.i]; emit("roomPeer",{id:p.i,s:p.s,n:n.n,k:n.k}); })
    .on("broadcast",{event:"c"},({payload:p})=>{ if(rm===r&&p&&okp(p.i)&&r.names[p.i]&&typeof p.t==="string") emit("roomSay",{id:p.i,n:r.names[p.i].n,t:p.t.slice(0,120)}); })
    .subscribe(async s=>{ if(rm===r&&s==="SUBSCRIBED"){ await r.ch.track({n:String(me.n||"DJ").slice(0,28),k:me.k||null}); if(r.last) move(r.last); } }); return {ok:true}; }
function move(s){ if(!rm||!user||!rm.ch) return; rm.last=s; rm.ch.send({type:"broadcast",event:"m",payload:{i:user.id,s}}); }
let shoutT=0; function shout(t){ if(!rm||!user||!rm.ch||Date.now()-shoutT<900) return; shoutT=Date.now(); rm.ch.send({type:"broadcast",event:"c",payload:{i:user.id,t:String(t).slice(0,120)}}); }
function leaveRoom(){ const r=rm; rm=null; near.forEach(k=>emit("roomPeer",{id:k,s:null})); near.clear(); if(r&&r.ch) try{ sb.removeChannel(r.ch); }catch(e){} }

/* ---------- lobby and invites ---------- */
async function setAvailable(v){ if(!user) return off; try{ await rpc("set_available",{p_on:!!v}); avail=!!v; clearInterval(lobbyT); lobbyT=0; if(avail){ lobbyT=setInterval(()=>tick(),CFG.lobbyMs); await tick(true); } emit("available",avail); return {ok:true}; }catch(e){ return fail(e); } }
async function tick(first){ if(!user||!avail) return; try{ if(!first) await rpc("set_available",{p_on:true}); await listAvailable(); await pollInvites(); }catch(e){} }
async function listAvailable(){ if(!user) return []; const {data,error}=await sb.from("public_players").select("*").eq("available",true).neq("id",user.id).order("rating",{ascending:false,nullsFirst:false}).limit(50); if(!error){ players=data; emit("lobby",players); } return players; }
function watchInvites(){ const uid=user.id, seen=p=>{ if(user&&user.id===uid&&p.new&&p.new.id) gotInvite(p.new); };
  invCh=sb.channel("invites-"+uid).on("postgres_changes",{event:"*",schema:"public",table:"b2b_invites",filter:"to_id=eq."+uid},seen).on("postgres_changes",{event:"UPDATE",schema:"public",table:"b2b_invites",filter:"from_id=eq."+uid},seen).subscribe(); }
async function pollInvites(){ const uid=user.id; const {data}=await sb.from("b2b_invites").select("*").gt("created_at",new Date(Date.now()-180000).toISOString()); if(user&&user.id===uid) (data||[]).forEach(gotInvite); }
function gotInvite(i){
  if(i.from_id===user.id){ if(i.id!==sentId||i.status==="pending") return; sentId=null; if(i.status==="accepted") openMatch(i.match_id,true); else if(i.status==="declined") emit("declined",i); return; }
  const open=i.status==="pending"&&Date.parse(i.expires_at)>Date.now(), had=invites.some(x=>x.id===i.id); if(open===had) return;
  invites=invites.filter(x=>x.id!==i.id); if(!open) return emit("invites",invites.slice());
  const inv=Object.assign({from:{id:i.from_id,alias:"DJ"}},i); invites.push(inv); announce(inv);
}
async function announce(i){ const {data}=await sb.from("public_players").select("id,alias,rating,level,sound,look").eq("id",i.from_id).maybeSingle(); if(data) i.from=data; if(!invites.includes(i)) return; emit("invites",invites.slice()); emit("invite",i); setTimeout(()=>{ if(invites.includes(i)) drop(i.id); },Math.max(0,Date.parse(i.expires_at)-Date.now())); }
async function invite(id,venue){ if(!user) return off; try{ sentId=await rpc("send_invite",{p_to:id,p_venue:venue||""}); return {ok:true,id:sentId}; }catch(e){ return fail(e); } }
async function cancelInvite(){ if(!user||!sentId) return off; const id=sentId; sentId=null; try{ await rpc("cancel_invite",{p_invite:id}); return {ok:true}; }catch(e){ return fail(e); } }
async function accept(id){ if(!user) return off; try{ const m=await rpc("respond_invite",{p_invite:id,p_accept:true}); drop(id); await openMatch(m,true); return {ok:true,match:m}; }catch(e){ drop(id); return fail(e); } }
async function decline(id){ if(!user) return off; try{ await rpc("respond_invite",{p_invite:id,p_accept:false}); drop(id); return {ok:true}; }catch(e){ drop(id); return fail(e); } }
function drop(id){ invites=invites.filter(x=>x.id!==id); emit("invites",invites.slice()); }
async function block(id,reason){ if(!user) return off; try{ const {error}=await sb.from("b2b_blocks").insert({blocked_id:id,reason:String(reason||"").slice(0,500)}); if(error) throw error; invites.filter(i=>i.from_id===id).forEach(i=>drop(i.id)); if(match&&match.other.id===id) await leaveMatch(); await listAvailable(); return {ok:true}; }catch(e){ return fail(e); } }

/* ---------- live match: turns over a private channel, sound straight between the two players ---------- */
async function resumeMatch(){ const {data}=await sb.from("b2b_matches").select("id").eq("status","active").gt("touched_at",new Date(Date.now()-120000).toISOString()).limit(1); if(data&&data[0]) await openMatch(data[0].id,false); }
async function openMatch(id,fresh){
  if(match&&match.id===id) return; if(match) await leaveMatch(); clearInterval(lobbyT); lobbyT=0; avail=false;
  const m=match={id, venue:"", turn:null, turnNo:0, caller:false, other:{alias:"DJ"}, pc:null, n:0, ice:[], here:false, el:null, track:null};
  const {data:r,error}=await sb.from("b2b_matches").select("*").eq("id",id).maybeSingle(); if(match!==m) return; if(error||!r||!user){ match=null; return emit("error",fail(error||"Match not found")); }
  const oid=r.a===user.id?r.b:r.a; const {data:o}=await sb.from("public_players").select("*").eq("id",oid).maybeSingle(); await sb.realtime.setAuth(); if(match!==m) return;
  Object.assign(m,{venue:r.venue, turn:r.turn, turnNo:r.turn_no, caller:r.a===user.id, other:o||{id:oid,alias:"DJ"}});
  m.ch=sb.channel("match:"+id,{config:{private:true,broadcast:{self:false,ack:true},presence:{key:user.id}}});
  m.ch.on("broadcast",{event:"turn"},({payload:p})=>setTurn(m,p.turn,p.turn_no))
    .on("broadcast",{event:"rtc"},({payload:p})=>signal(m,p).catch(e=>emit("audio",{state:"failed",error:e.message})))
    .on("broadcast",{event:"msg"},({payload:p})=>emit("message",p))
    .on("broadcast",{event:"score"},({payload:p})=>emit("score",p))
    .on("broadcast",{event:"bye"},()=>{ if(match===m) closeMatch("they left"); })
    .on("presence",{event:"sync"},()=>{ const h=Object.keys(m.ch.presenceState()).includes(oid); if(match!==m||h===m.here) return; m.here=h; emit("peer",{here:h}); if(!h) hangUp(m); else if(m.caller) call(m).catch(()=>{}); })
    .subscribe(async s=>{ if(match!==m) return; if(s==="SUBSCRIBED"){ await m.ch.track({at:Date.now()}); resync(m); } else if(s==="CHANNEL_ERROR"||s==="TIMED_OUT") emit("error",fail("The b2b connection dropped. Reconnecting.")); });
  m.ping=setInterval(()=>{ rpc("match_ping",{p_match:id}).catch(()=>{}); resync(m); },20000);
  emit("match",pub()); if(fresh) track("b2b_started",{venue:r.venue});
}
const pub=()=>match&&{id:match.id, venue:match.venue, other:match.other, myTurn:!!user&&match.turn===user.id, turnNo:match.turnNo, here:match.here};
function setTurn(m,t,n){ if(match!==m||n<=m.turnNo) return; m.turn=t; m.turnNo=n; mute(m); emit("turn",pub()); }
// The database has the final word on whose turn it is, in case a message got lost.
async function resync(m){ const {data:r}=await sb.from("b2b_matches").select("turn,turn_no,status").eq("id",m.id).maybeSingle(); if(match!==m||!r) return; if(r.status==="ended") return closeMatch("ended"); setTurn(m,r.turn,r.turn_no); }
const say=(m,event,payload)=>m.ch.send({type:"broadcast",event,payload});
async function passTurn(){ const m=match; if(!m) return off; if(m.turn!==user.id) return {ok:false,error:"Not your turn"}; try{ const r=await rpc("pass_turn",{p_match:m.id}); setTurn(m,r.turn,r.turn_no); await say(m,"turn",r); return {ok:true}; }catch(e){ return fail(e); } }
function sendMessage(t){ if(!match) return off; say(match,"msg",{from:user.id,text:String(t).slice(0,200)}); return {ok:true}; }
async function submitScore(score){ const m=match; if(!m) return off; try{ const r=await rpc("submit_b2b_score",{p_match:m.id,p_score:Math.max(0,Math.min(100,Math.round(score)))}); await say(m,"score",r); emit("score",r); if(r.status==="finished") track("b2b_finished",{score:r.b2b}); return Object.assign({ok:true},r); }catch(e){ return fail(e); } }
async function leaveMatch(){ const m=match; if(!m) return off; try{ await say(m,"bye",{}); }catch(e){} try{ await rpc("end_match",{p_match:m.id}); }catch(e){} if(match===m) closeMatch("you left"); return {ok:true}; }
function hangUp(m){ if(m.pc){ m.pc.close(); m.pc=null; } if(m.el) m.el.srcObject=null; m.ice=[]; }
function closeMatch(why){ const m=match; match=null; if(!m) return; clearInterval(m.ping); hangUp(m); if(m.track) m.track.stop(); if(m.el) m.el.remove(); if(m.ch) sb.removeChannel(m.ch); emit("matchEnd",{id:m.id,why}); }

// Pass the game's own mixer stream (A.dest.stream). It is cloned, so the recording is untouched. Only the DJ whose turn it is gets heard.
async function setAudio(stream){ const m=match; if(!m) return off; const t=stream&&stream.getAudioTracks()[0]; if(!t) return {ok:false,error:"No sound from your decks"};
  if(m.track) m.track.stop(); m.track=t.clone(); try{ m.track.contentHint="music"; }catch(e){} mute(m); if(m.pc) await attach(m); else if(m.caller) await call(m); return {ok:true}; }
function mute(m){ if(m.track&&user) m.track.enabled= m.turn===user.id; }
// n numbers each connection attempt, so late messages from an old one are ignored
function peer(m,n){ hangUp(m); m.n=n; const pc=m.pc=new RTCPeerConnection({iceServers:CFG.iceServers});
  pc.onicecandidate=e=>{ if(e.candidate&&m.pc===pc) say(m,"rtc",{n,ice:e.candidate.toJSON()}); };
  pc.ontrack=e=>{ if(!m.el){ m.el=document.createElement("audio"); m.el.autoplay=true; m.el.setAttribute("playsinline",""); document.body.append(m.el); } m.el.srcObject=new MediaStream([e.track]); const p=m.el.play(); if(p&&p.catch) p.catch(()=>emit("audio",{state:"tap-needed"})); emit("audio",{state:"track",stream:m.el.srcObject}); };
  pc.onconnectionstatechange=()=>{ if(m.pc!==pc) return; emit("audio",{state:pc.connectionState}); if(pc.connectionState==="failed"){ if(m.caller){ hangUp(m); call(m).catch(()=>{}); } else say(m,"rtc",{again:1}); } };
  return pc; }
// stereo and 256k: the default is mono voice quality
const music=sdp=>{ const id=(sdp.match(/a=rtpmap:(\d+) opus/i)||[])[1]; return id? sdp.replace(new RegExp("a=fmtp:"+id+" [^\\r\\n]*"),l=>l.replace(/;?(stereo|sprop-stereo|maxaveragebitrate|usedtx)=\d+/g,"")+";stereo=1;sprop-stereo=1;maxaveragebitrate=256000;usedtx=0") : sdp; };
async function attach(m){ const tx=m.pc.getTransceivers()[0]; if(tx){ tx.direction="sendrecv"; if(m.track) await tx.sender.replaceTrack(m.track); } }
async function drain(m){ for(const c of m.ice.splice(0)) await m.pc.addIceCandidate(c).catch(()=>{}); }
// The inviter always makes the offer, so the two sides never collide.
async function call(m){ if(match!==m||!m.caller||!m.here||m.pc) return; const n=m.n+1, pc=peer(m,n); pc.addTransceiver("audio",{direction:"sendrecv"}); await attach(m); const o=await pc.createOffer(), sdp=music(o.sdp); if(m.pc!==pc) return; await pc.setLocalDescription({type:"offer",sdp}); await say(m,"rtc",{n,offer:sdp}); }
async function signal(m,p){ if(match!==m) return;
  if(p.again){ if(m.caller){ hangUp(m); await call(m); } return; }
  if(p.offer&&!m.caller){ const pc=peer(m,p.n); await pc.setRemoteDescription({type:"offer",sdp:p.offer}); await attach(m); const a=await pc.createAnswer(), sdp=music(a.sdp); if(m.pc!==pc) return; await pc.setLocalDescription({type:"answer",sdp}); await drain(m); await say(m,"rtc",{n:p.n,answer:sdp}); return; }
  if(p.n!==m.n||!m.pc) return;
  if(p.answer&&m.pc.signalingState==="have-local-offer"){ await m.pc.setRemoteDescription({type:"answer",sdp:p.answer}); await drain(m); }
  else if(p.ice){ if(m.pc.remoteDescription) await m.pc.addIceCandidate(p.ice).catch(()=>{}); else m.ice.push(p.ice); } }
function resumeAudio(){ return match&&match.el? match.el.play() : Promise.resolve(); }

window.CLOUD={ config:CFG, get enabled(){ return enabled(); }, get user(){ return user&&{id:user.id,email:user.email}; }, get players(){ return players.slice(); }, get invites(){ return invites.slice(); }, get available(){ return avail; }, get match(){ return pub()||null; },
  init, on, signUp, signIn, signOut, resetPassword, setPassword, deleteAccount, guest, load:tryLoad, save, mergeCareer, publishProfile, track, myStats, ownerStats, ranks, askBilly,
  setAvailable, listAvailable, invite, cancelInvite, accept, decline, block, passTurn, sendMessage, submitScore, leaveMatch, setAudio, resumeAudio,
  joinRoom, move, shout, leaveRoom, get room(){ return rm&&rm.id; } };
})();
