# build.py: base game + the new layers -> test/index.html
import re,hashlib,glob
V=hashlib.md5(b''.join(open(f,'rb').read() for f in sorted(glob.glob('/home/claude/the-residency/test/*.js')+glob.glob('/home/claude/the-residency/test/*.css')+glob.glob('/home/claude/the-residency/test/world/world.js')))).hexdigest()[:8]
src=open('/home/claude/the-residency/index.html',encoding='utf8').read()
a=src.index('<script>try{\n( function () {'); b=src.index('<script type="application/octet-stream" id="glbDancer">'); c=src.index('<script>\nconst PIP=')
s=src[:a]+src[c:]     # the old 3D people and their loaders are gone, so the page is far lighter
s=s.replace('const LS = "he-rise-career-v2";','const LS = "he-rise-career-v2-test";')
s=s.replace('<title>The Residency</title>','<title>The Residency</title>\n<meta name="robots" content="noindex">',1)
s=s.replace('</head>','<script>window.WORLD_V="'+V+'"</script><link rel="stylesheet" href="ui.css?v='+V+'">\n</head>',1)
s=s.replace('loadCareer(); updReelSnd(); renderReel(); runLoading(30000);','window.BOOT=()=>{ loadCareer(); updReelSnd(); renderReel(); };')
assert 'window.BOOT' in s
for a_,b_ in [('Learn it and play it at the same time, on your own decks.','Learn it and play it at the same time, on the decks on screen or your own.'),
 ("<b>On the decks:</b> plug in your mixer or controller and do the drill live while The Residency's crowd listens and grades it. Works with rekordbox, Traktor, Serato or any setup, because the crowd hears your actual audio.","<b>On the decks:</b> do the drill on the decks on screen, or plug in your own mixer or controller. The crowd listens to your actual audio and grades it, so rekordbox, Traktor and Serato all work."),
 ('Do this drill on my decks','Do this drill')]:
    assert a_ in s, a_; s=s.replace(a_,b_)
i=s.rindex('</body>'); s=s[:i]+''.join(f'<script src="{f}?v={V}"></script>\n' for f in ['packs.js','decks.js','crate.js','film.js','billy.js','config.js','cloud.js','ai.js','cast.js','kit.js','start.js','account.js','home.js','walk.js'])+s[i:]
open('/home/claude/the-residency/test/index.html','w',encoding='utf8').write(s); print(len(s))
