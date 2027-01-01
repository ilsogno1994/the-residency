# build.py: base game + the new layers -> test/index.html
import json,re,hashlib,glob,os
ROOT=os.environ.get('RES_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V=hashlib.md5(b''.join(open(f,'rb').read() for f in sorted(glob.glob(ROOT+'/test/*.js')+glob.glob(ROOT+'/test/*.css')+glob.glob(ROOT+'/test/world/world.js')))).hexdigest()[:8]
NEWS=json.load(open(ROOT+'/cloud/news.json',encoding='utf8')); json.dump({'version':NEWS['version'],'name':NEWS['name'],'build':V},open(ROOT+'/test/version.json','w'))
src=open(ROOT+'/index.html',encoding='utf8').read()
a=src.index('<script>try{\n( function () {'); b=src.index('<script type="application/octet-stream" id="glbDancer">'); c=src.index('<script>\nconst PIP=')
s=src[:a]+src[c:]     # the old 3D people and their loaders are gone, so the page is far lighter
s=s.replace('const LS = "he-rise-career-v2";','const LS = "he-rise-career-v2-test";')
s=s.replace('<title>The Residency</title>','<title>The Residency</title>\n<meta name="robots" content="noindex">\n<link rel="apple-touch-icon" href="icon/180.png"><link rel="icon" type="image/png" href="icon/192.png"><link rel="manifest" href="icon/app.webmanifest"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black"><meta name="apple-mobile-web-app-title" content="The Residency"><meta name="theme-color" content="#07080c">',1)
s=s.replace('</head>','<script>window.WORLD_V="'+V+'";window.NEWS_DATA='+json.dumps(NEWS,ensure_ascii=False)+'</script><link rel="stylesheet" href="ui.css?v='+V+'">\n</head>',1)
s=s.replace('loadCareer(); updReelSnd(); renderReel(); runLoading(30000);','window.BOOT=()=>{ loadCareer(); updReelSnd(); renderReel(); };')
assert 'window.BOOT' in s
for a_,b_ in [('Learn it and play it at the same time, on your own decks.','Learn it and play it at the same time, on the decks on screen or your own.'),
 ("<b>On the decks:</b> plug in your mixer or controller and do the drill live while The Residency's crowd listens and grades it. Works with rekordbox, Traktor, Serato or any setup, because the crowd hears your actual audio.","<b>On the decks:</b> do the drill on the decks on screen, or plug in your own mixer or controller. The crowd listens to your actual audio and grades it, so rekordbox, Traktor and Serato all work."),
 ('Do this drill on my decks','Do this drill')]:
    assert a_ in s, a_; s=s.replace(a_,b_)
a_='const E = S.turn==="legend" ? S.legendE'; assert a_ in s; s=s.replace(a_,'if(S.legend&&S.legend.local&&S.turn==="legend") S.legendE+=(S.E-S.legendE)*Math.min(1,dt*.3); const E = S.turn==="legend"&&!S.legend.local ? S.legendE')
i=s.rindex('</body>'); s=s[:i]+''.join(f'<script src="{f}?v={V}"></script>\n' for f in ['ui.js','packs.js','decks.js','crate.js','film.js','billy.js','config.js','cloud.js','ai.js','cast.js','kit.js','start.js','account.js','home.js','walk.js','life.js','dog.js','school.js','tunes.js','together.js','news.js','readout.js','rmx.js']+(['music/tracks.js','artists.js'] if os.path.exists(ROOT+'/test/music/tracks.js') else []))+s[i:]
open(ROOT+'/test/index.html','w',encoding='utf8').write(s); print(len(s))
