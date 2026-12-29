/* ===================== AI: runs on the player’s own Claude key, kept only in this browser. Never put a key in this repo. ===================== */
const AI_LS="res-ai-key", AI_LIVE="claude-haiku-5-5", AI_REVIEW="claude-sonnet-5-6";
const AI_STR={type:"string"}, AI_LIST={type:"array", items:{type:"string"}};
const aiSchema = props=>({type:"object", properties:props, required:Object.keys(props), additionalProperties:false});
let aiMem="";
function aiKey(){ try{ return localStorage.getItem(AI_LS)||aiMem; }catch(e){ return aiMem; } }
function aiSetKey(k){ aiMem=k; try{ k? localStorage.setItem(AI_LS,k) : localStorage.removeItem(AI_LS); }catch(e){} aiNav(); }
function aiNav(){ const el=$("aiNavState"); if(el) el.textContent = aiKey()? "On. The crowd reacts to your track changes." : "Connect your Claude key for a smarter crowd."; }
async function askClaude({model, prompt, schema, maxTokens=1000, effort="low", timeout=20000, key}){
  const ctl=new AbortController(), tm=setTimeout(()=>ctl.abort(), timeout);
  try{
    const res = await fetch("https://api.anthropic.com/v1/messages", {method:"POST", signal:ctl.signal,
      headers:{"content-type":"application/json","x-api-key":key||aiKey(),"anthropic-version":"2023-06-01","anthropic-dangerous-direct-browser-access":"true"},
      body:JSON.stringify({model, max_tokens:maxTokens, messages:[{role:"user",content:prompt}], output_config:{effort, format:{type:"json_schema", schema}}})});
    const j = await res.json().catch(()=>({}));
    if(!res.ok){ const e=new Error(j.error?.message||"Request failed"); e.status=res.status; throw e; }
    if(j.stop_reason!=="end_turn") throw new Error("Incomplete answer");
    return JSON.parse(j.content.filter(b=>b.type==="text").map(b=>b.text).join(""));
  } finally { clearTimeout(tm); }
}
function aiErr(e){ const m=e?.message||"";
  if(e?.status===401) return "That key was not accepted. Copy it again from the Claude Console.";
  if(/credit|billing/i.test(m)) return "The key works but the account is out of credits. Add some under Billing in the Console.";
  if(e?.status===429) return "Rate or spend limit reached. Try again later or check your limits in the Console.";
  if(e?.status) return "Claude returned an error: "+m;
  return "Could not reach Claude. Check your connection and try again."; }
/* one short reaction per track change, at most every 45 seconds; never changes the score */
async function aiCrowd(tr){
  if(!aiKey() || !S || S.done || S.aiBusy || S.aiOff || (S.aiLast!=null && S.t-S.aiLast<45)) return;
  const set=S; set.aiBusy=true; set.aiLast=set.t;
  try{
    const d={ venue:set.v.name, city:set.v.city, vibe:set.v.vibe, crowdLikes:topGenres(set.v), minute:Math.round(set.t/60), bpm:Math.round(set.J.bpm||0),
      floorEnergyPct:Math.round(set.hype*100), change:{ kind:tr.cut?"quick cut":Math.round(tr.bars)+"-bar blend", smoothnessPct:Math.round((tr.q||0)*100), beatsLockedPct:tr.syncPct==null?null:Math.round(tr.syncPct*100),
      bothBasslines:!!tr.bassClash, keyClash:!!tr.keyClash, volumeJumpDb:Math.round(tr.levelJump||0) }, alreadySaid:(set.aiSaid||[]).slice(-4) };
    const out = await askClaude({model:AI_LIVE, prompt:`You are one person on the dance floor in a DJ training game, reacting to the DJ's last track change. The numbers were measured from their real audio.
"line": what you say to a friend, 12 words at most, in the way this venue's crowd talks. Judge groove, feel and flow first, not technical precision. Be honest: warm when it was smooth, clear when it was not. Never request a song, never name a track or artist, never repeat alreadySaid.
"hint": if something needs fixing, one practical DJ fix in 10 words at most. Otherwise an empty string.
Data: ${JSON.stringify(d)}`, schema:aiSchema({line:AI_STR, hint:AI_STR}), maxTokens:1000});
    if(S!==set || set.done || !out.line) return;
    (set.aiSaid||(set.aiSaid=[])).push(out.line); crowdBubble(out.line.slice(0,110), (out.hint||"").slice(0,90));
  }catch(e){ if(S===set && (e.status===400||e.status===401||e.status===403||e.status===429)) set.aiOff=true; }
  finally{ set.aiBusy=false; }
}
function openAI(){
  const on=!!aiKey();
  $("sheetCard").innerHTML=`<div class="row" style="justify-content:space-between;align-items:flex-start"><div><div class="mute" style="font-size:14px">${on?"Connected":"Not connected"}</div><h2>AI</h2></div><button class="btn ghost small" id="closeSheet">Close</button></div>
    <p class="mute" style="font-size:14px">With your Claude key, Billy answers for real, the people in the world talk back, someone on the floor reacts to your track changes, and your review is written from your set. Your score is still measured from your audio.</p>
    <div class="panel" style="margin-top:10px"><label for="aiIn"><b>Claude API key</b></label>
      <input id="aiIn" type="password" autocomplete="off" spellcheck="false" placeholder="${on?"Key saved. Paste a new one to replace it":"Paste the key that starts with sk-ant-"}" style="width:100%;margin-top:8px;background:var(--surface2);color:var(--ink);border:1px solid var(--rule);border-radius:10px;padding:10px">
      <div class="row" style="margin-top:8px;gap:8px"><button class="btn small" id="aiSave">Connect and test</button>${on?'<button class="btn ghost small" id="aiDel">Remove key</button>':""}</div>
      <div id="aiMsg" role="status" style="font-size:14px;margin-top:8px"></div></div>
    <p class="mute" style="font-size:13px;margin-top:10px">The key stays in this browser and is sent only to Claude. It is not in your career code. Use it on your own devices only, and set a spend limit in the Console. <a href="https://platform.claude.com/settings/keys" target="_blank" rel="noopener">Get a key</a></p>`;
  $("sheet").classList.remove("hidden"); $("closeSheet").onclick=()=>$("sheet").classList.add("hidden");
  if(on) $("aiDel").onclick=()=>{ aiSetKey(""); openAI(); };
  $("aiSave").onclick=async()=>{ const k=$("aiIn").value.trim()||aiKey(), m=$("aiMsg"), b=$("aiSave");
    if(!/^sk-ant-/.test(k)){ m.textContent="That does not look like a Claude key. It starts with sk-ant-."; return; }
    b.disabled=true; m.textContent="Testing…";
    try{ await askClaude({key:k, model:AI_LIVE, prompt:"Set ok to true.", schema:aiSchema({ok:{type:"boolean"}}), maxTokens:500});
      aiSetKey(k); openAI(); $("aiMsg").textContent="Connected. Go and talk to someone."; }
    catch(e){ m.textContent=aiErr(e); b.disabled=false; } };
}
aiNav();
window.NPCAI=async function(who,text){ if(aiKey()){ const r=await askClaude({model:AI_LIVE,prompt:`${who}\n\nThey say to you: "${text}"\n\n"line": your reply.`,schema:aiSchema({line:AI_STR}),maxTokens:400,timeout:14000}); return String(r.line||"").slice(0,260); } return CLOUD.askBilly(text,{persona:who.slice(0,900)}); };
/* Billy uses the key first, then the shared one, then what he already knows */
{ const c0=CLOUD.askBilly; CLOUD.askBilly=async function(q,st){ if(!aiKey()||st&&st.persona) return c0(q,st); try{ const r=await askClaude({model:AI_LIVE,prompt:`You are Billy, the white dog in a cone from The Residency, a DJ career game. You are the player's coach and best friend: dry, warm, brief, knows house music and DJing deeply. Two or three short sentences, plain words, no emojis. Use the player's real numbers when they help. Never invent quotes from real artists.\nPlayer: ${JSON.stringify(st||{}).slice(0,1500)}\n\nThey ask: "${q}"\n\n"line": your answer.`,schema:aiSchema({line:AI_STR}),maxTokens:600,timeout:16000}); return r.line||null; }catch(e){ return c0(q,st); } }; }
async function aiReview1(r){
  const box=$("aiReview");
  const fallback = ()=>{ if(!box) return; box.classList.remove("mute"); box.textContent = r.score>=82? `A set that understood ${r.v.name}. The mixing held up and the room went with you.` : r.score>=60? "Solid, with flashes of something more. The room was with you; tighten the details and it’ll be all the way." : "The night didn’t fully click yet, but the coaching notes show exactly where to start. Fix those and the room follows."; };
  try{
    const sample = aiKey()? null : await window.claude?.use?.("sample"); if(!sample && !aiKey()){ fallback(); return; }
    const data = { venue:r.v.name, city:r.v.city, type:KINDS[r.v.kind], venueReality:r.v.vibe, crowdWants:topGenres(r.v), crowdIsHeads:r.v.crowd.ears>.6, phones:r.v.phones,
      score:r.score, grade:r.grade, minutes:Math.round(r.dur/60), bpm:Math.round(r.bpm||0), inputWas:r.src==="file"?"recorded mix":r.mic?"room mic (less precise)":r.src==="demo"?"demo loop":"line in",
      measured:{ beatmatchInBlendsPct:r.syncInBlends==null?null:Math.round(r.syncInBlends*100), phraseOnGrid:r.phrase==null?null:`${r.phraseOK}/${r.phraseN}`, deadAirSec:Math.round(r.deadAir), clippingSec:r.mic?null:Math.round(r.clip),
        trackChanges:r.trs.map(t=>({at:fmtT(t.start), bars:t.cut?"cut":Math.round(t.bars), syncPct:t.syncPct==null?null:Math.round(t.syncPct*100), bassClash:t.bassClash, keys:t.keyOld?`${t.keyOld.camelot}->${t.keyNew.camelot}`:null, keyClash:t.keyClash, levelJumpDb:Math.round(t.levelJump)})) },
      breakdown:Object.fromEntries(r.parts.map(p=>[p[0]+" ("+SRC_LBL[p[3]]+")",Math.round(p[1]*100)])),
      grooveReadEstimate:Object.fromEntries(Object.entries(r.groove.r).map(([k,v])=>[GENRES[k],Math.round(v*100)])),
      drinksSold:r.drinks, filmingPct:Math.round(r.film*100), liveListenerVotes:r.realVotes, liveListenerRatingPct:r.real==null?null:Math.round(r.real*100),
      b2bPartner:r.legend? r.legend.name+" ("+r.legend.style+")":null, moments:r.moments.slice(0,30).map(m=>`${fmtT(m.t)} [${SRC_LBL[KIND_SRC[m.kind]||"sim"]}] ${m.text} (${m.pts})`) };
    const prompt = `You write the post-set review for a DJ career game. The player DJed a real set at home. The game measured their real audio (beatmatching, phrasing, track changes, keys, levels, dead air) and simulated the crowd at a real venue based on its known reputation.

Voice: a respected resident DJ at this venue mentoring a rising DJ. Warm, direct and honest. Name what genuinely worked first. Then be clear about what didn't, with specific fixes and timestamps. Never insulting, sarcastic or harsh, and never flattering when the numbers are weak. Ground comments in how this real venue's crowd listens. Only use the data given: don't invent tracks, names, or events. Treat "Crowd" items as simulated and "Estimated" items as rough; lean on "Measured" ones. If an artist is named as the B2B partner, don't put words in their mouth.

Set data:
${JSON.stringify(data)}

Return JSON only: {"review":"3-4 sentences on the night, specific to this venue","crowd":["three short, realistic things people on this venue's floor might say, matching how that crowd talks"],"tips":["three concrete practice drills or fixes tied to the measured data, one sentence each"]}`;
    const out = sample? await sample.json(prompt, {modelTier:"default"})
      : await askClaude({model:AI_REVIEW, prompt, maxTokens:4000, effort:"medium", timeout:60000, schema:aiSchema({review:AI_STR, crowd:AI_LIST, tips:AI_LIST})});
    if(box){ box.classList.remove("mute"); box.innerHTML = `<p style="margin:0 0 10px">${esc(out.review||"")}</p>${(out.crowd||[]).slice(0,3).map(c=>`<p class="mute" style="margin:0 0 4px;font-size:15px">“${esc(c)}”</p>`).join("")}`; }
    const tips=$("aiTips"); if(tips && out.tips?.length){ const ul=document.createElement("div"); ul.innerHTML=`<div style="font-weight:700;margin-top:10px">Practice drills</div><ul class="tips">${out.tips.slice(0,3).map(t=>`<li>${esc(t)}</li>`).join("")}</ul>`; tips.append(ul); }
  }catch(e){ fallback(); }
}
{ const r0=aiReview; aiReview=async function(r){ return aiKey()?aiReview1(r):r0(r); }; const g0=gradeMoment; gradeMoment=function(tr){ g0(tr); aiCrowd(tr); }; }
