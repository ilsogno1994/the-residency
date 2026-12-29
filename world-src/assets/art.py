import asyncio,sys,json,os,mimetypes,io
from playwright.async_api import async_playwright
from PIL import Image
root="/home/claude/the-residency/test/world"; ids=sys.argv[1:]; W,H=1120,630
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"])
    pg=await b.new_page(viewport={"width":W,"height":H}); pg.on("pageerror",lambda e:print("ERR",str(e)[:300]))
    async def rt(r):
      u=r.request.url
      if u.startswith("http://localhost/"):
        f=os.path.join(root,u[17:].split("?")[0]); return await (r.fulfill(path=f,content_type="text/javascript" if f.endswith(".js") else mimetypes.guess_type(f)[0] or "application/octet-stream") if os.path.isfile(f) else r.fulfill(status=404))
      if u.startswith(("data:","blob:")): return await r.continue_()
      await r.abort()
    await pg.route("**/*",rt); await pg.goto("http://localhost/gal.html"); await pg.evaluate("ok")
    for i in ids:
      id,_,opt=i.partition(":")
      if id.startswith("c_") or id in("home","drip","gear","academyroom"):
        r=await pg.evaluate(f"place('{id}')"); await pg.evaluate(f"shot('walk',3.1,{{x:{r[0]},z:{r[1]},r:{r[2]},p:.13}})")
      else:
        r=await pg.evaluate(f"venue('{id}')")
        if not r: print("missing",id); continue
        o=json.loads(opt) if opt else {}; await pg.evaluate(f"shot('{o.get('s','cine')}',{o.get('b',36.2)},{json.dumps(dict(t=o.get('t',2),hands=.5))})")
      im=Image.open(io.BytesIO(await pg.screenshot(type="jpeg",quality=95))).convert("RGB"); im.save(f"{root}/p/art_{id}.webp",quality=80); print(id,flush=True)
    await b.close()
asyncio.run(main())
