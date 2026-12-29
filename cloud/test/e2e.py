import asyncio,json,os,subprocess,tempfile,shutil,psycopg2,psycopg2.extras
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)); PG="/usr/lib/postgresql/16/bin"; W=tempfile.mkdtemp(); os.chmod(W,0o777)
sh=lambda c:subprocess.run(["su","postgres","-c",c],check=True,capture_output=True)
sh(f"{PG}/initdb -D {W}/d"); sh(f"{PG}/pg_ctl -D {W}/d -o '-p 5498 -k {W} -c listen_addresses=' -l {W}/log -w start")
db=psycopg2.connect(host=W,port=5498,user="postgres",dbname="postgres"); db.autocommit=True; cur=db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
for f in ["stubs.sql","../schema.sql"]: cur.execute(open(os.path.join(H,f)).read())
cur.execute("alter table auth.users disable trigger invite_only")
mails={}; pages=[]; topics={}; down=False; n=0
def J(o): return json.dumps(o,default=str)
def own(q,a=()): cur.execute("reset role"); cur.execute(q,a); return cur.fetchall() if cur.description else None
def check(ok,what):
    global n
    if not ok: raise SystemExit("FAIL "+what)
    n+=1; print("ok",what)
async def push(skip,*a):
    for p in pages:
        if p is not skip: asyncio.ensure_future(p.evaluate("a=>window.__recv&&window.__recv(...a)",list(a)))
def adapt(v): return psycopg2.extras.Json(v) if isinstance(v,(dict,list)) else v
def bind(page):
    async def srv(kind,uid,a):
        a=json.loads(a)
        if kind=="signup":
            u=own("insert into auth.users(raw_user_meta_data) values(%s) returning id",[J(a["meta"])])[0]; mails[a["email"]]=str(u["id"]); return J({"data":{"id":u["id"],"email":a["email"]}})
        if kind=="signin": return J({"data":{"id":mails[a["email"]],"email":a["email"]}} if a["email"] in mails else {"error":{"message":"Invalid login"}})
        if kind=="bc": await push(page,a["topic"],"broadcast",a["event"],a["payload"]); return "{}"
        if kind in("track","untrack"):
            t=topics.setdefault(a["topic"],{}); t[uid]=[a["p"]] if kind=="track" else t.pop(uid,None)
            if kind=="untrack": t.pop(uid,None)
            await push(None,a["topic"],"presence","sync",t); return "{}"
        if down: return J({"error":{"message":"offline"}})
        try:
            cur.execute("reset role"); cur.execute("select set_config('request.uid',%s,false)",[uid]); cur.execute("set role "+("authenticated" if uid else "anon"))
            if kind=="rpc":
                ar=a["a"] or {}; cur.execute(f"select public.{a['n']}("+",".join(k+"=>%s" for k in ar)+") as r",[adapt(v) for v in ar.values()]); r=cur.fetchone()["r"]
                if "invite" in a["n"]:
                    for i in own("select * from b2b_invites order by created_at desc limit 3"):
                        i=json.loads(J(i)); await push(None,"","pg","to_id=eq."+i["to_id"],i); await push(None,"","pg","from_id=eq."+i["from_id"],i)
                return J({"data":None if r=="" else r})
            w=" and ".join(k+(" is not null" if o[0]=="notnull" else f" {o[0]} %s") for k,*o in a["where"]); wv=[o[1] for k,*o in a["where"] if len(o)>1]; w=" where "+w if w else ""
            if a["op"]=="insert": cur.execute(f"insert into public.{a['table']}({','.join(a['v'])}) values({','.join(['%s']*len(a['v']))})",[adapt(v) for v in a["v"].values()]); return J({"data":None})
            if a["op"]=="update": cur.execute(f"update public.{a['table']} set "+",".join(k+"=%s" for k in a["v"])+w,list(a["v"].values())+wv); return J({"data":None})
            cur.execute(f"select {a['cols']} from public.{a['table']}{w}"+(" order by "+",".join(k+(" desc nulls last" if d else "") for k,d in a["order"]) if a["order"] else "")+(f" limit {a['limit']}" if a.get("limit") else ""),wv); return J({"data":cur.fetchall()})
        except psycopg2.Error as e: return J({"error":{"message":str(e).split("\n")[0]}})
    return srv
GAME="""window.C={xp:0,cash:300,rep:0,followers:120,gear:[],crew:[],b2bDone:[],invites:[],history:[],played:{}}; window.ev=[]; window.playing=false;
CLOUD.beatNow=0; for(const k of ['auth','invite','match','turn','peer','audio','score','matchEnd','declined','error','message']) CLOUD.on(k,d=>ev.push([k,k==='audio'?{state:d.state}:d])); for(const k of ['roomPeer','roomSay','room']) CLOUD.on(k,d=>ev.push([k,d]));
CLOUD.on('audio',d=>{ if(d.stream){ const x=window.ax=window.ax||new AudioContext(); x.resume(); const a=window.an=x.createAnalyser(); a.fftSize=2048; x.createMediaStreamSource(d.stream).connect(a); } });
window.level=()=>{ const b=new Float32Array(2048); an.getFloatTimeDomainData(b); return Math.sqrt(b.reduce((s,v)=>s+v*v,0)/2048); };
window.deck=()=>{ const x=new AudioContext(), o=x.createOscillator(), g=x.createGain(), d=x.createMediaStreamDestination(); g.gain.value=.5; o.connect(g).connect(d); o.start(); x.resume(); return d.stream; };
window.start=()=>CLOUD.init({getCareer:()=>C,setCareer:c=>{C=c},blankCareer:()=>({xp:0,cash:300,gear:[],crew:[],b2bDone:[],invites:[],history:[],played:{}}),isPlaying:()=>playing});"""
async def main():
    global down
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required","--disable-features=WebRtcHideLocalIpsWithMdns"])
        async def device(cfg="{url:'http://x',key:'pub',iceServers:[],beatMs:400,lobbyMs:300,billy:true}",ctx=None):
            ctx=ctx or await b.new_context(); pg=await ctx.new_page(); pg.on("pageerror",lambda e:print("PAGE ERROR",e))
            async def r(rt): await rt.fulfill(content_type="text/html",body="<body></body>")
            await pg.route("**/*",r); await pg.expose_function("srv",bind(pg)); await pg.goto("http://game.test/"); pages.append(pg)
            await pg.evaluate("window.CLOUD_CONFIG="+cfg); await pg.add_script_tag(path=H+"/mock.js"); await pg.add_script_tag(path=H+"/../cloud.js"); await pg.evaluate(GAME); return pg
        async def until(pg,js,what,t=8000):
            try: await pg.wait_for_function(js,timeout=t)
            except Exception: print(await pg.evaluate("JSON.stringify(ev.slice(-12))")); raise SystemExit("FAIL "+what)
            check(True,what)
        off=await device("{}")
        r=await off.evaluate("(async()=>[await start(),await CLOUD.save(),await CLOUD.signUp('a','b','c'),await CLOUD.track('x'),await CLOUD.setAvailable(true),await CLOUD.askBilly('hi'),await CLOUD.listAvailable(),await CLOUD.myStats(),CLOUD.match,CLOUD.user,(await CLOUD.signOut()).ok])()")
        check(r[0]["ok"] is False and r[2]["offline"] and r[5] is None and r[6]==[] and r[8] is None,"no config: everything no-ops")
        ana=await device(); await ana.evaluate("C.xp=100;C.history=[{venue:'Garage',score:70,at:1}]"); await ana.evaluate("start()")
        check((await ana.evaluate("CLOUD.signUp('ana@x','pw','Ana')"))["ok"],"sign up"); check(own("select data->>'xp' x from careers")[0]["x"]=="100","guest career moves into the new account")
        await ana.evaluate("(async()=>{ const q=[]; for(let i=1;i<=20;i++){ C.xp=100+i; q.push(CLOUD.save()); await new Promise(r=>setTimeout(r,i%3)); } await Promise.all(q); })()"); check(own("select data->>'xp' x from careers")[0]["x"]=="120","20 rapid saves: newest wins")
        ana2=await device(); await ana2.evaluate("start()"); await ana2.evaluate("CLOUD.signIn('ana@x','pw')"); check(await ana2.evaluate("C.xp")==120,"second device gets the career")
        await ana2.evaluate("C.xp=200;C.gear.push('subs');C.history.push({venue:'Spotlight',score:80,at:50});CLOUD.save()"); r=await ana.evaluate("(async()=>{C.crew.push('manager');C.cash=50;C.history.push({venue:'Sound',score:75,at:40});const r=await CLOUD.save();return [r.ok,C]})()"); c=r[1]
        check(r[0] and c["xp"]==200 and c["gear"]==["subs"] and c["crew"]==["manager"] and len(c["history"])==3 and c["cash"]==300,"two devices at once: merged, nothing lost, cash not doubled")
        down=True; await ana.evaluate("C.xp=300;CLOUD.save()"); r=await ana.evaluate("CLOUD.signOut()"); check(r.get("unsaved") and await ana.evaluate("!!CLOUD.user"),"offline: sign-out refuses to lose progress")
        down=False; await asyncio.sleep(1.2); check(own("select data->>'xp' x from careers")[0]["x"]=="300","back online: saved by itself")
        await ana.evaluate("playing=true"); await asyncio.sleep(2.6); own("update play_sessions set last_seen=last_seen-interval '20 seconds', play_seen=play_seen-interval '20 seconds'"); await asyncio.sleep(1); s=await ana.evaluate("CLOUD.myStats()"); check(s["play_seconds"]>=20 and s["sessions"]==1,f"time played counted {s}"); await ana.evaluate("playing=false")
        await ana.evaluate("CLOUD.track('set_finished',{venue:'sound',score:81})"); check(own("select count(*) c from game_events where name='set_finished'")[0]["c"]==1,"event tracked")
        check((await ana.evaluate("CLOUD.publishProfile({alias:'Ana',rating:81.4,level:3,djscore:77})"))["ok"] and own("select rating from profiles where alias='Ana'")[0]["rating"]==81,"profile published")
        await ana2.evaluate("CLOUD.signOut()"); check(await ana2.evaluate("C.xp")==0,"sign out clears the device"); await ana2.evaluate("CLOUD.signUp('zed@x','pw','Zed')"); check(own("select count(*) c from careers where data->>'xp'='0'")[0]["c"]==1,"next player on the device starts fresh")
        bo=await device(); await bo.evaluate("start()"); await bo.evaluate("CLOUD.signUp('bo@x','pw','Bo')"); await bo.evaluate("CLOUD.setAvailable(true)"); await ana.evaluate("CLOUD.setAvailable(true)")
        await until(ana,"CLOUD.players.some(p=>p.alias==='Bo')","lobby shows Bo"); bid=mails["bo@x"]
        await ana.evaluate("id=>CLOUD.invite(id,'spotlight')",bid); await until(bo,"CLOUD.invites.length===1&&CLOUD.invites[0].from.alias==='Ana'","Bo gets the invite with a name"); await bo.evaluate("CLOUD.decline(CLOUD.invites[0].id)"); await until(ana,"ev.some(e=>e[0]==='declined')","decline reaches Ana")
        await ana.evaluate("id=>CLOUD.invite(id,'spotlight')",bid); await until(bo,"CLOUD.invites.length===1","second invite"); r=await bo.evaluate("CLOUD.accept(CLOUD.invites[0].id)"); check(r["ok"],"accept")
        await until(ana,"CLOUD.match&&CLOUD.match.here&&CLOUD.match.myTurn","match opens for Ana, her turn"); await until(bo,"CLOUD.match&&CLOUD.match.here&&!CLOUD.match.myTurn","match opens for Bo")
        await ana.evaluate("CLOUD.setAudio(deck())"); await bo.evaluate("CLOUD.setAudio(deck())"); await until(bo,"ev.some(e=>e[0]==='audio'&&e[1].state==='connected')","sound link connects")
        await until(bo,"window.an&&level()>.1","Bo hears Ana's deck"); check(await ana.evaluate("!window.an||level()<.01"),"Ana does not hear Bo while it is her turn")
        check((await bo.evaluate("CLOUD.passTurn()"))["ok"] is False,"Bo cannot take the turn"); await ana.evaluate("CLOUD.passTurn()"); await until(bo,"CLOUD.match.myTurn","turn passes"); await until(ana,"window.an&&level()>.1","Ana hears Bo's deck"); await until(bo,"level()<.01","Bo hears nothing from Ana now")
        await bo.evaluate("CLOUD.passTurn()"); await until(ana,"CLOUD.match.myTurn&&CLOUD.match.turnNo===3","turn comes back"); await ana.evaluate("CLOUD.sendMessage('fire')"); await until(bo,"ev.some(e=>e[0]==='message'&&e[1].text==='fire')","chat line")
        await ana.evaluate("CLOUD.submitScore(80)"); await bo.evaluate("CLOUD.submitScore(90)"); await until(ana,"ev.some(e=>e[0]==='score'&&e[1].b2b==85)","combined score reaches both")
        await bo.evaluate("CLOUD.leaveMatch()"); await until(ana,"!CLOUD.match&&ev.some(e=>e[0]==='matchEnd')","leaving ends it for both")
        await ana.evaluate("CLOUD.joinRoom('pacha',{n:'Ana',k:{n:'Female_Adult_08'}})"); await bo.evaluate("CLOUD.joinRoom('pacha',{n:'Bo',k:{n:'Male_Adult_12'}})"); await until(ana,"ev.some(e=>e[0]==='room'&&e[1].count===2)","both in the same club"); await bo.evaluate("CLOUD.move([1,2,0,3.1,'wave'])"); await until(ana,"ev.some(e=>e[0]==='roomPeer'&&e[1].n==='Bo'&&e[1].s&&e[1].s[1]===2&&e[1].k.n==='Male_Adult_12')","Ana sees Bo walk")
        await bo.evaluate("CLOUD.shout('tune')"); await until(ana,"ev.some(e=>e[0]==='roomSay'&&e[1].t==='tune'&&e[1].n==='Bo')","Ana hears Bo talk"); await bo.evaluate("CLOUD.move(['x',2,0,1,0])"); await asyncio.sleep(.3); check(await ana.evaluate("!ev.some(e=>e[0]==='roomPeer'&&e[1].s&&e[1].s[0]==='x')"),"bad positions ignored")
        await bo.evaluate("CLOUD.joinRoom('fabric',{n:'Bo'})"); await until(ana,"ev.some(e=>e[0]==='roomPeer'&&e[1].n===undefined&&e[1].s===null)","Bo leaves the club and disappears"); await ana.evaluate("(ev.length=0,CLOUD.block('"+bid+"'))"); await ana.evaluate("CLOUD.leaveRoom()"); await ana.evaluate("CLOUD.joinRoom('fabric',{n:'Ana'})"); await asyncio.sleep(.4); await bo.evaluate("CLOUD.move([5,5,0,0,0])"); await asyncio.sleep(.4); check(await ana.evaluate("!ev.some(e=>e[0]==='roomPeer'&&e[1].s)"),"blocked players stay invisible")
        check(await ana.evaluate("CLOUD.askBilly('hi')") is None,"Billy unavailable: null"); await ana.evaluate("window.billyMock={data:{answer:'Woof'}}"); check(await ana.evaluate("CLOUD.askBilly('hi',{level:3})")=="Woof","Billy answers"); await ana.evaluate("CLOUD.config.billy=false"); check(await ana.evaluate("CLOUD.askBilly('hi')") is None,"Billy off: null")
        check((await bo.evaluate("CLOUD.deleteAccount()"))["ok"] and own("select count(*) c from profiles where alias='Bo'")[0]["c"]==0,"delete account")
        await b.close(); print(n,"checks passed")
try: asyncio.run(main())
finally: db.close(); sh(f"{PG}/pg_ctl -D {W}/d -m immediate stop"); shutil.rmtree(W,ignore_errors=True)
