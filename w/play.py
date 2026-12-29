# play.py steps w h : drive the test build inside the media sandbox, with the real picture packs re-encoded for this browser
import sys,asyncio,json,os,glob
from playwright.async_api import async_playwright
steps=json.loads(open(sys.argv[1]).read() if os.path.isfile(sys.argv[1]) else sys.argv[1]); w,h=int(sys.argv[2]) if len(sys.argv)>2 else 1440,int(sys.argv[3]) if len(sys.argv)>3 else 810
H=os.path.expanduser("~"); T=H+"/wip/test"; P=H+"/film/tz"
async def main():
  async with async_playwright() as p:
    ex=(glob.glob("/ms-playwright/chromium-*/chrome-linux*/chrome")+[None])[0]
    b=await p.chromium.launch(executable_path=ex,args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--autoplay-policy=no-user-gesture-required","--mute-audio"])
    pg=await b.new_page(viewport={"width":w,"height":h}); pg.on("pageerror",lambda e:print("ERR",str(e)[:700])); pg.on("console",lambda m:print("LOG",m.text[:240]) if "GPU stall" not in m.text and "Failed to load" not in m.text else None)
    names=dict((v,k) for k,v in json.load(open(H+"/wip/w/packids.json")).items())
    async def rt(r):
      u=r.request.url
      if u.startswith("http://g.local/"):
        f=os.path.join(T,u[15:].split("?")[0] or "index.html"); return await (r.fulfill(path=f) if os.path.isfile(f) else r.fulfill(status=404))
      if ".zip" in u:
        n=next((k for i,k in names.items() if i in u),None); f=f"{P}/{n}.zip"
        return await (r.fulfill(path=f,headers={"access-control-allow-origin":"*"}) if n and os.path.isfile(f) else r.fulfill(status=404,headers={"access-control-allow-origin":"*"}))
      await r.continue_()
    await pg.route("**/*",rt); await pg.goto("http://g.local/index.html",wait_until="domcontentloaded",timeout=60000)
    for st in steps:
      op=st[0]
      try:
        if op=="wait": await pg.wait_for_timeout(st[1])
        elif op=="shot": await pg.screenshot(path=st[1],type="jpeg",quality=st[2] if len(st)>2 else 72,timeout=60000)
        elif op=="js": print("=>",json.dumps(await pg.evaluate(st[1]))[:1500])
        elif op=="click": await pg.click(st[1],timeout=9000)
        elif op=="key": await pg.keyboard.press(st[1])
        elif op=="xy": await pg.mouse.click(st[1],st[2])
        elif op=="until": await pg.wait_for_function(st[1],timeout=st[2] if len(st)>2 else 40000)
      except Exception as e: print("STEP",st,str(e)[:300])
    await b.close()
asyncio.run(main())
