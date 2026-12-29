// play.cjs steps.json w h : drive the test build inside the media sandbox, with the picture packs re-encoded for this browser
const {chromium}=require('playwright'),fs=require('fs'),H='/home/user';
(async()=>{ const steps=JSON.parse(fs.readFileSync(process.argv[2],'utf8')), w=+(process.argv[3]||1440), h=+(process.argv[4]||810);
 const ex=require('child_process').execSync('ls -d /ms-playwright/chromium-*/chrome-linux*/chrome | head -1').toString().trim();
 const b=await chromium.launch({executablePath:ex,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--mute-audio']});
 const cx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:w<700}); const pg=await cx.newPage(); pg.on('pageerror',e=>console.log('ERR',String(e.stack||e).slice(0,700))); pg.on('console',m=>{ const t=m.text(); if(!/GPU stall|Failed to load|swiftshader/i.test(t)) console.log('LOG',t.slice(0,240)); });
 const ids=JSON.parse(fs.readFileSync(H+'/wip/w/packids.json','utf8')), name=u=>Object.keys(ids).find(k=>u.includes(ids[k]));
 await pg.route('**/*',async r=>{ const u=r.request().url(); if(u.startsWith('http://localhost/')){ const f=H+'/wip/test/'+(u.slice(17).split('?')[0]||'index.html'); return fs.existsSync(f)&&fs.statSync(f).isFile()? r.fulfill({path:f}) : r.fulfill({status:404,body:''}); }
  if(u.includes('.zip')){ const f=`${H}/film/tz/${name(u)}.zip`, hd={'access-control-allow-origin':'*'}; return fs.existsSync(f)? r.fulfill({path:f,headers:hd}) : r.fulfill({status:404,headers:hd,body:''}); } return r.continue(); });
 await pg.goto('http://localhost/index.html',{waitUntil:'domcontentloaded',timeout:60000});
 for(const s of steps){ const op=s[0]; try{ if(op==='wait') await pg.waitForTimeout(s[1]); else if(op==='shot') await pg.screenshot({path:s[1],type:'jpeg',quality:s[2]||70,timeout:60000}); else if(op==='js') console.log('=>',(JSON.stringify(await pg.evaluate(s[1]))||'').slice(0,1500)); else if(op==='click') await pg.click(s[1],{timeout:9000}); else if(op==='key') await pg.keyboard.press(s[1]); else if(op==='xy') await pg.mouse.click(s[1],s[2]); else if(op==='until') await pg.waitForFunction(s[1],null,{timeout:s[2]||40000}); }catch(e){ console.log('STEP',JSON.stringify(s),String(e).slice(0,300)); } }
 await b.close(); })();
