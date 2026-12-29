# ui.py: two real players go through the real game screens against a real Postgres (Supabase client stood in by mock.js)
import os,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"e2e.py")).read(); exec(compile(src[:src.index('GAME="""')].replace("__file__","'"+os.path.abspath(__file__)+"'"),"e2e","exec"))
T="/home/claude/the-residency/test"; OUT=os.environ.get("OUT","/home/claude/work/ui")
os.makedirs(OUT,exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--autoplay-policy=no-user-gesture-required","--mute-audio","--disable-features=WebRtcHideLocalIpsWithMdns"])
        async def device():
            ctx=await b.new_context(viewport={"width":1100,"height":700}); pg=await ctx.new_page(); pg.on("pageerror",lambda e:print("PAGE ERROR",str(e)[:300]))
            async def r(rt):
                u=rt.request.url
                if "three.min.js" in u: return await rt.fulfill(path="/home/claude/work/node_modules/three/build/three.min.js")
                if "/config.js" in u: return await rt.fulfill(content_type="text/javascript",body="")   # the test supplies its own
                if u.startswith("http://localhost/"):
                    f=os.path.join(T,u[17:].split("?")[0] or "index.html"); return await (rt.fulfill(path=f) if os.path.isfile(f) else rt.fulfill(status=404))
                if u.startswith(("data:","blob:")): return await rt.continue_()
                await rt.abort()
            await pg.route("**/*",r); await pg.expose_function("srv",bind(pg)); await pg.add_init_script("window.CLOUD_CONFIG={url:'http://x',key:'pub',iceServers:[],beatMs:500,lobbyMs:300,billy:true};"+open(H+"/mock.js").read()); await pg.goto("http://localhost/index.html",wait_until="domcontentloaded"); pages.append(pg); return pg
        async def until(pg,js,what,t=15000):
            try: await pg.wait_for_function(js,timeout=t)
            except Exception: await pg.screenshot(path=OUT+"/fail.png"); raise SystemExit("FAIL "+what)
            check(True,what)
        async def join(pg,name,mail,look):
            await until(pg,"document.querySelector('#gate:not(.hidden) #gtN')","sign-up screen shows for "+name); await pg.evaluate("LOADS.on&&document.getElementById('lsSkip').click()"); await pg.wait_for_timeout(700)
            await pg.fill("#gtN",name); await pg.fill("#gtE",mail); await pg.fill("#gtP","longenough1"); await pg.click("#gtB"); await until(pg,"document.getElementById('lkS')",name+" picks a DJ"); await pg.click(f"[data-lk='{look}']"); await pg.click("#lkS"); await until(pg,"C.alias==='"+name+"'&&C.lookId=="+str(look),name+" is in")
        a=await device(); await a.screenshot(path=OUT+"/gate.png"); await join(a,"Ana","ana@x.co",2); await a.wait_for_timeout(600)
        check(own("select data->>'lookId' l from careers")[0]["l"]=="2","the choice is saved in the account"); check(own("select look,alias from profiles")[0]["look"]==2,"other players will see it")
        await a.evaluate("BILLY.open(false); C.xp+=50; saveCareer()"); await a.wait_for_timeout(500); check(own("select data->>'xp' x from careers")[0]["x"]=="50","progress goes to the cloud as you play")
        await a.evaluate("ACCOUNT.open()"); await until(a,"document.getElementById('acO')","account screen"); check(await a.evaluate("document.getElementById('acN').classList.contains('hidden')"),"numbers hidden from a normal player")
        own("update auth.users set email='ana@x.co' where id=%s",[mails["ana@x.co"]]); own("insert into metrics.owners values('ana@x.co')"); await a.evaluate("closeSheet(); ACCOUNT.open()"); await until(a,"document.getElementById('acN')&&!document.getElementById('acN').classList.contains('hidden')","the owner sees the numbers button"); await a.screenshot(path=OUT+"/account.png"); await a.click("#acN"); await until(a,"document.querySelector('.kp')&&document.querySelectorAll('.tb').length===2","numbers page opens"); await a.screenshot(path=OUT+"/numbers.png")
        await a.evaluate("closeSheet()"); c=await device(); await join(c,"Bo","bo@x.co",5); await c.evaluate("BILLY.open(false)")
        await a.evaluate("HUB.go('b2b')"); await c.evaluate("HUB.go('b2b')"); await until(a,"[...document.querySelectorAll('.lobby-r b')].some(x=>x.textContent==='Bo')","Ana sees Bo online"); await a.screenshot(path=OUT+"/lobby.png"); await a.click(".lobby-r [data-inv]"); await until(c,"document.querySelector('.ask .btn')","Bo gets asked"); await c.screenshot(path=OUT+"/invite.png"); await c.evaluate("document.querySelector('.ask .btn').click()")
        await until(a,"document.getElementById('mbar')&&CLOUD.match","both in the match"); await until(c,"document.getElementById('goLive')","venue opens for Bo"); await until(a,"document.getElementById('mbP')","Ana can pass the decks"); await a.screenshot(path=OUT+"/match.png"); await a.evaluate("document.getElementById('mbP').click()"); await until(c,"document.getElementById('mbP')","Bo has them now"); await c.evaluate("document.getElementById('mbL').click()"); await until(a,"!document.getElementById('mbar')","leaving ends it")
        await a.evaluate("closeSheet(); ACCOUNT.open()"); await until(a,"document.getElementById('acO')","account again"); await a.click("#acO"); await until(a,"document.querySelector('#gate:not(.hidden) #gtE')","signed out, back at the door"); check(await a.evaluate("C.xp")==0,"nothing left behind"); await a.fill("#gtE","ana@x.co"); await a.fill("#gtP","longenough1"); await a.click("#gtB"); await until(a,"C.xp===50&&C.alias==='Ana'","signing back in brings it all back")
        await b.close(); print(n,"checks passed")
try: asyncio.run(main())
finally: db.close(); sh(f"{PG}/pg_ctl -D {W}/d -m immediate stop"); shutil.rmtree(W,ignore_errors=True)
