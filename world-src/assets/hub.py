import asyncio,sys,json,os,mimetypes,io,base64
from playwright.async_api import async_playwright
root="/home/claude/the-residency/test/world"; vid,out,W,H,N0,N1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); hub=sys.argv[7] if len(sys.argv)>7 else "null"; os.makedirs(out,exist_ok=True)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"])
    pg=await b.new_page(viewport={"width":W,"height":H}); pg.on("pageerror",lambda e:print("ERR",str(e)[:900]))
    async def rt(r):
      u=r.request.url
      if u.startswith("http://localhost/"):
        f=os.path.join(root,u[17:].split("?")[0]); return await (r.fulfill(path=f,content_type="text/javascript" if f.endswith(".js") else mimetypes.guess_type(f)[0] or "application/octet-stream") if os.path.isfile(f) else r.fulfill(status=404))
      if u.startswith(("data:","blob:")): return await r.continue_()
      await r.abort()
    await pg.route("**/*",rt); await pg.goto("http://localhost/gal.html"); await pg.evaluate("ok")
    await pg.evaluate("Math.random=(()=>{ let s=7; return ()=>{ s=(s*16807)%2147483647; return s/2147483647; }; })()")
    print(await pg.evaluate(f"venue('{vid}',{{look:{{n:'Male_Adult_04'}},crowd:{{k:1,dress:'mix',wild:.45}}}})"))
    await pg.evaluate(f"W3.hub={hub}; W3.V.S.traverse(()=>0); shot('hub',32,{{e:.9}}); W3.reduced=false; window.fr=i=>{{ const u=i/185.8; W3.hubU=u; W3.t=5+i/24; W3.beatFn=()=>32+i*124/60/24; W3.hands=(i%186)>110&&(i%186)<168?.55:0; W3.hold=false; W3.frame(1/24); return document.getElementById('c').toDataURL('image/jpeg',.93); }}")
    if N0>0: await pg.evaluate(f"for(let i={max(0,N0-6)};i<{N0};i++) fr(i)")
    for i in range(N0,N1):
      d=await pg.evaluate(f"fr({i})"); open(f"{out}/{i:04d}.jpg","wb").write(base64.b64decode(d.split(",")[1]))
    await b.close()
asyncio.run(main())
