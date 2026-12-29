import math,random
from kit import *
pi=math.pi
def base_rooms(k,p):
    """entry, corridor, toilets, green room, the back: every venue has them, each in its own clothes"""
    W,D=p['W'],p['D']; ox=p.get('ox',W*.22); C=p.get('corr',8); c1,c2=p.get('acc','#ff2e63'),p.get('acc2','#ffb45e'); wl=p.get('ewall',p['wall']); fl=p.get('efloor',('concrete','#7d7d80')); cl=p.get('eceil',('plaster','#3a3a3e')); tr=p.get('trim','#19191c')
    # corridor from the door to the dance floor
    k.room('corridor',ox-1.5,0,ox+1.5,C,2.9,fl,wl,cl,[('n',ox,2.2),('s',ox,1.7),('e',C-2.1,1.1),('w',2.4,1.1)] if p.get('wc',1) else [('n',ox,2.2),('s',ox,1.7)],trim=tr,label='Corridor')
    for z in (1.4,4.,6.6)[:max(1,int(C/2.6))]: k.strip((ox-1.42,2.6,z-1),(ox-1.42,2.6,z+1),c1,26,.025,'glow',2.2); k.light(ox,2.75,z,c1,16,.4)
    for z in(3.7,5.4): k.poster(ox+1.47,1.6,z-1.9,-pi/2); 
    k.poster(ox-1.47,1.55,5.2,pi/2); k.at('chat',ox+1.0,4.4,-pi/2); k.at('chat',ox-.95,6.6,pi*.6)
    # entry hall
    ew=p.get('ew',5); eh=p.get('eh',3.4); z0,z1=C,C+p.get('ed',6.5); k.room('entry',ox-ew,z0,ox+ew,z1,eh,p.get('hfloor',fl),wl,p.get('hceil',cl),[('n',ox,1.7),('s',ox-1.2,2.4,2.6)],trim=tr,label='Door')
    k.bar(ox+ew-2.9,z0+1.7,ox+ew-.9,z0+2.35,'s',p.get('desk','#221a18'),'#0f0f10','panel',c2,False); k.at('cloak',ox+ew-1.9,z0+1.1,0); k.sign(p.get('desksign','CLOAKROOM'),ox+ew-1.9,2.15,z0+.06,.26,0,c2)
    k.sofa(ox-ew+1.3,z0+.7,2.,0,p.get('sofa','#5a1f2a')); k.table(ox-ew+1.3,z0+1.75); k.plant(ox-ew+.6,z1-.6,1.8)
    k.sign(p.get('hallsign',p['name'].upper()),ox-ew/2-.4,2.35,z0+.06,.5,0,c1); k.light(ox-ew/2-.4,2.2,z0+.4,c1,28,1.4,.2)
    for x in(-ew*.55,0,ew*.55): k.light(ox+x,eh-.1,(z0+z1)/2,p.get('hlight','#ffd7a8'),p.get('hw',80),.5); k.cyl(ox+x,eh-.05,(z0+z1)/2,.12,.05,'glow',p.get('hlight','#ffd7a8'),12,e=1.6)
    for q in(-1,1): 
        k.tube((ox-1.2+q*1.5,0,z1-1.2),(ox-1.2+q*1.5,1,z1-1.2),.03,'metal','#b08a4a',8); k.cyl(ox-1.2+q*1.5,0,z1-1.2,.16,.03,'metal','#b08a4a',12)
    k.at('spawn',ox-1.2,z1-1.,pi); k.at('greeter',ox-.2,z1-2.6,.35); k.at('bouncer',ox-3.0,z1-1.0,.8); k.at('exit',ox-1.2,z1-.1,0); k.at('chat',ox-2.4,z0+2.9,.9); k.at('chat',ox+1.6,z1-1.8,-.6)
    if p.get('wc',1): # toilets: every night has a scene in here
        k.room('wc',ox+1.5+.25,C-4.6,ox+6.4,C-.4,2.7,('tile','#cfd3d6'),('tile',p.get('wcc','#8f2438')),('plaster','#777777'),[('w',C-2.1,1.1)],trim=tr,label='Toilets')
        for i in range(3): z=C-4.5+1.35*i; k.box(ox+4.7,.12,z+1.25,ox+6.4,2.1,z+1.29,'panel','#1c1c20',1.5); k.box(ox+4.68,.12,z+.05,ox+4.72,2.1,z+.55+(.6 if i==1 else 0),'panel','#1c1c20',1.5); k.lathe(ox+5.9,0,z+.6,[(.16,0),(.14,.2),(.22,.4),(.17,.42)],'plain','#e9ecee',14); k.blk(ox+4.65,z,ox+6.4,z+1.3)
        k.box(ox+2.6,.78,C-4.6,ox+4.4,.9,C-4.1,'marble','#e6e6e6',1); k.blk(ox+2.6,C-4.6,ox+4.4,C-4.1); k.grid((ox+2.6,1.2,C-4.58),(1.8,0,0),(0,1,0),'metal','#dfe7ee',2); k.strip((ox+2.6,2.25,C-4.55),(ox+4.4,2.25,C-4.55),'#ffffff',30,.02,'glow',2)
        k.light(ox+3.9,2.6,C-2.4,p.get('wcl','#ff9ab0'),34,.6); k.at('wc',ox+3.5,C-3.6,pi); k.at('chat',ox+3.,C-1.0,2.6)
    # the back: through the other side of the corridor
    if p.get('wc',1): bx0,bx1=ox-6.6,ox-1.75
    if p.get('wc',1):
        k.room('back',bx0,.4,bx1,4.6,2.5,('planks','#4a372c'),p.get('bwall',('panel','#3a1620')),('fabric','#1c0c12'),[('e',2.4,1.1)],trim=tr,label='The back')
        k.sofa(bx0+2.3,.95,2.6,0,'#6b1430'); k.sofa(bx0+.62,2.7,1.8,pi/2,'#6b1430'); k.table(bx0+2.2,2.1,.42,.42,'#101012','marble',False); k.grid((bx0+1.9,.455,2.3),(.42,0,0),(0,0,-.28),'metal','#cfd8e2',2); k.lamp(bx0+.6,1.1,.8,'#ff3b5c',26); k.light(bx0+2.4,2.35,2.4,'#ff2e55',34,.6); k.strip((bx0+.1,2.4,.5),(bx1-.1,2.4,.5),'#ff2e55',20,.02,'glow',1.6)
        k.at('back',bx0+2.2,3.1,pi); k.at('dealer',bx0+3.7,1.7,-.5); k.at('seatb',bx0+1.9,1.05,0)
    # green room behind the booth
    gz1=-D-.25; gz0=gz1-5.6; gx0,gx1=-W/2+.2,min(W/2-.2,-W/2+9.5)
    k.room('green',gx0,gz0,gx1,gz1,2.9,p.get('gfloor',('planks','#6b4f3a')),p.get('gwall',('plaster','#3f5a4a')),('plaster','#8a8a88'),[('s',gx0+1.2,1.2)],trim=tr,label='Green room')
    k.walk(gx0+.7,gz1-.4,gx0+1.7,gz1+.6)
    k.sofa(gx0+4.4,gz0+.65,3.,0,'#2f4a3c'); k.sofa(gx1-.65,gz0+2.9,2.2,-pi/2,'#2f4a3c'); k.table(gx0+4.4,gz0+1.9,.5,.42,'#20201e','marble'); k.table(gx1-1.9,gz0+2.9,.3)
    k.rbox(gx0+.05,0,gz0+1.,gx0+.65,1.9,gz0+1.8,'plain','#c9ced4',.03); k.box(gx0+.65,.15,gz0+1.05,gx0+.67,1.8,gz0+1.75,'glow','#bfe6ff',2,e=.5); k.blk(gx0,gz0+1.,gx0+.65,gz0+1.8); k.bottles(gz0+1.1,gz0+1.7,1.0,gx0+.72,5,'z'); k.light(gx0+1.1,1.2,gz0+1.4,'#bfe6ff',14,.3)
    k.rbox(gx1-3.,0,gz1-.75,gx1-.6,.78,gz1-.15,'panel','#6b4a34',.03); k.blk(gx1-3.,gz1-.75,gx1-.6,gz1-.15); k.grid((gx1-.8,.95,gz1-.04),(-2,0,0),(0,1.1,0),'metal','#e8eef4',2)
    for i in range(6): k.sphere(gx1-2.9+i*.45,2.12,gz1-.1,.045,'glow','#ffe2b8',8,e=2.4)
    k.light(gx1-1.8,2,gz1-.5,'#ffe2b8',30,1.6,.2); k.pendant(gx0+4.4,2.9,2.15,gz0+1.9,'#ffcf8a',40); k.light(gx0+4,2.8,gz0+3.4,'#ffdcb0',46,1.2); k.plant(gx0+7.6,gz0+.5,1.9); k.poster(gx0+2.2,1.65,gz0+.03,0); k.poster(gx0+7.,1.65,gz0+.03,0)
    k.at('green',gx0+3.2,gz0+3.4,.4); k.at('resident',gx0+5.6,gz0+3.2,-.5); k.at('manager',gx0+2.2,gz0+2.,.9); k.at('fridge',gx0+1.2,gz0+1.4,-pi/2)
def lightrig(k,x0,z0,x1,z1,y,nx=4,nz=3,truss=True):
    for j in range(nz):
        z=z0+(z1-z0)*(j+.5)/nz
        if truss: k.truss(x0,z,x1,z,y)
        for i in range(nx): k.mover(x0+(x1-x0)*(i+.5)/nx,y-.02,z,(i+j)%3)
def club(p):
    W,D,H=p['W'],p['D'],p['H']; f2=p.get('up'); tw=p.get('terrace'); C=p.get('corr',8); ox=p.setdefault('ox',W*.22 if not f2 else W*.24); ew=p.get('ew',5)
    xr=max(W/2+(tw[0]+1.5 if tw else 1.),ox+ew+2.5); k=Kit(p['id'],min(-W/2-1.5,ox-7.5),-D-7.5,xr,C+p.get('ed',6.5)+1.5,2 if f2 else 1)
    p['wall']=p.get('wall',('plaster','#2a2a30')); k.c1,k.c2=p.get('acc','#ff2e63'),p.get('acc2','#ffb45e'); base_rooms(k,p); c1,c2=p.get('acc','#ff2e63'),p.get('acc2','#ffb45e'); sh=p.get('shape','hall')
    doors=[('s',ox,2.2),('n',-W/2+1.4,1.2)]
    if tw: doors.append(('e',-D*.42,2.6,2.6))
    fl=p.get('floor',('concrete','#5c5c60')); wl=p['wall']; cl=p.get('ceil',('plaster','#141416')) 
    if sh in('hall','vault','open','tent'): k.room('main',-W/2,-D,W/2,0,H,fl,wl,None if sh!='hall' else cl,doors,trim=p.get('trim','#19191c'),label=p.get('room','Dance floor'),wall2=p.get('wall2'))
    if sh=='round':
        R=W/2; k.room('main',-R,-D,R,0,H,fl,wl,None,doors,walls='',label=p.get('room','Dance floor')); n=40
        k.lathe(0,0,-D/2,[(R,0),(R,H*.5),(R,H*.72)],wl[0],wl[1],n,True); k.lathe(0,0,-D/2,[(R,H*.72),(R*.86,H*.86),(R*.5,H*.97),(R*.14,H)],cl[0],cl[1],n,True)
        for i in range(20): a=2*pi*i/20; k.tube((math.cos(a)*(R-.12),0,-D/2+math.sin(a)*(R-.12)),(math.cos(a)*(R-.12),H*.72,-D/2+math.sin(a)*(R-.12)),.09,'metal',p.get('rib','#4a3a32'),6); k.tube((math.cos(a)*(R-.12),H*.72,-D/2+math.sin(a)*(R-.12)),(math.cos(a)*R*.5,H*.96,-D/2+math.sin(a)*R*.5),.07,'metal',p.get('rib','#4a3a32'),6)
        for yy in(H*.3,H*.5,H*.7):
            for i in range(40): a,b=2*pi*i/40,2*pi*(i+1)/40; k.tube((math.cos(a)*(R-.1),yy,-D/2+math.sin(a)*(R-.1)),(math.cos(b)*(R-.1),yy,-D/2+math.sin(b)*(R-.1)),.05,'metal',p.get('rib','#4a3a32'),5)
        g=k.g[0]; 
        for j in range(k.gh):
            for i in range(k.gw):
                x,z=k.b[0]+(i+.5)*k.res,k.b[1]+(j+.5)*k.res
                if -R-.3<x<R+.3 and -D-.1<z<.1:
                    rr=math.hypot(x,z+D/2)
                    if rr>R-.35 and not(abs(x-ox)<1.3 and z>-2.2) and not(x<-W/2+2.4 and z<-D+2.5): g[j,i]&=0xFE; g[j,i]|=2
        k.walk(ox-1,-R*.5,ox+1,.3); 
    if sh=='vault':
        n=22; 
        for i in range(n):
            a0,a1=pi*i/n,pi*(i+1)/n; P=lambda a:(math.cos(a)*W/2,H+math.sin(a)*p.get('rise',W*.28)); A,B=P(a0),P(a1); k.grid((A[0],A[1],0),(0,0,-D),(B[0]-A[0],B[1]-A[1],0),cl[0],cl[1],1.2)
        for z in [-D*t for t in(.0,.2,.4,.6,.8,1)]:
            for i in range(n): a0,a1=pi*i/n,pi*(i+1)/n; P=lambda a:(math.cos(a)*(W/2-.12),H+math.sin(a)*(p.get('rise',W*.28)-.12)); A,B=P(a0),P(a1); k.tube((A[0],A[1],z),(B[0],B[1],z),.13,'plain',p.get('rib','#8a8a90'),6)
        for zz in(0,-D): 
            for i in range(n): a0,a1=pi*i/n,pi*(i+1)/n; q=(math.cos(a0)*W/2,math.cos(a1)*W/2); hh=(math.sin(a0)+math.sin(a1))/2*p.get('rise',W*.28); k.grid((q[1],H,zz),(q[0]-q[1],0,0),(0,hh,0),wl[0],wl[1],1.5) if zz else k.grid((q[0],H,zz),(q[1]-q[0],0,0),(0,hh,0),wl[0],wl[1],1.5)
    if sh=='tent':
        for i in range(8):
            z0,z1=-D*i/8,-D*(i+1)/8
            for q in(-1,1): k.grid((q*W/2,H,z0) if q>0 else (0,H*1.45,z0),(0,0,z1-z0),(-W/2,H*.45,0) if q>0 else (-W/2,-H*.45,0),'fabric',p.get('canvas','#23232c'),1.4)
            k.truss(-W/2,z0-.1,W/2,z0-.1,H-.2)
    feats=p.get('f',''); bz=-D+p.get('bz',2.6); ph=p.get('ph',.6)
    if 'columns' in feats:
        cc=p.get('col',('concrete','#777777')); cx=p.get('colx',W*.3)
        for z in [-D*t for t in p.get('colz',(.24,.5,.76))]:
            for x in(-cx,cx): k.box(x-.35,0,z-.35,x+.35,H,z+.35,cc[0],cc[1],.7); k.blk(x-.35,z-.35,x+.35,z+.35,True); k.strip((x-.37,.3,z+.37),(x-.37,H-.3,z+.37),c1,0,.02)
    if 'arches' in feats:
        for z in [-D*t for t in(.2,.4,.6,.8)]:
            for q in(-1,1):
                x=q*(W/2-.03); n=10; R=1.25; pts=[(z+math.cos(pi*i/n)*R,2.2+math.sin(pi*i/n)*R) for i in range(n+1)]
                k.box(min(x,x-q*.1),0,z-R-.18,max(x,x-q*.1),2.2,z-R,'stone','#c9b79a',1); k.box(min(x,x-q*.1),0,z+R,max(x,x-q*.1),2.2,z+R+.18,'stone','#c9b79a',1)
                for a,b in zip(pts,pts[1:]): k.tube((x,a[1],a[0]),(x,b[1],b[0]),.11,'stone','#c9b79a',6)
                k.grid((x-q*.02,0,z+q*R),(0,0,-q*2*R),(0,3.1,0),'glow',c1,.8,.35); k.light(x-q*.4,2,z,c1,26,.3,1.6)
    if 'pipes' in feats:
        for x in(-W*.36,-W*.33,W*.35): k.tube((x,H-.35,-.1),(x,H-.35,-D+.1),.12,'metal','#5a5d62',10)
        k.tube((-W*.1,H-.5,-.1),(-W*.1,H-.5,-D+.1),.28,'metal','#7c8086',14)
    if 'beams' in feats:
        for i in range(int(D/2.4)): z=-1.2-i*2.4; k.box(-W/2,H-.32,z-.12,W/2,H,z+.12,p.get('beam','panel'),p.get('beamc','#2a1c14'),1.4,'t')
    if 'dome' in feats:
        R=min(W,D)*.34; k.lathe(0,H-R*.62,-D*.45,[(R,0),(R*.93,R*.35),(R*.7,R*.68),(R*.35,R*.9),(0.02,R)],'led',c1,28,True,e=.7); 
        for i in range(10): a=2*pi*i/10; k.tube((math.cos(a)*R,H-R*.62,-D*.45+math.sin(a)*R),(math.cos(a)*W*.48,H*.35,-D*.45+math.sin(a)*D*.42),.1,'plain','#e8e8ee',8); k.strip((math.cos(a)*R*.98,H-R*.6,-D*.45+math.sin(a)*R*.98),(math.cos(a)*W*.47,H*.37,-D*.45+math.sin(a)*D*.41),c2,8,.03)
    if 'ribs' in feats:
        for i in range(6):
            z=-1.5-i*(D-3)/5.; 
            for q in(-1,1):
                pts=[(q*(W/2-.1),0),(q*(W/2-.5),H*.45),(q*W*.36,H*.78),(q*W*.16,H*.96)]
                for a,b in zip(pts,pts[1:]): k.tube((a[0],a[1],z),(b[0],b[1],z),.22,'plain','#dfe2ea',8); k.strip((a[0]-q*.24,a[1]+.05,z),(b[0]-q*.24,b[1]-.05,z),c1 if i%2 else c2,10,.04)
    if 'ledwall' in feats: lw=min(W*.8,p.get('lw',12)); lh=min(max(H,p.get('stageh',0))-ph-1.2,p.get('lh',4.5)); k.grid((-lw/2,ph+.9,-D+.12),(lw,0,0),(0,lh,0),'led',c1,.6,.75); k.light(0,ph+lh*.6,-D+.7,c1,130,lw*.7,.3); k.box(-lw/2-.15,ph+.75,-D,lw/2+.15,ph+.9,-D+.2,'plain','#0a0a0c',2); 
    if 'ledceil' in feats:
        for i in range(6):
            for j in range(4): x=-W*.36+i*W*.72/5; z=-D*.18-j*D*.17; k.box(x-.6,H-.12,z-.6,x+.6,H-.06,z+.6,'led',c1 if (i+j)%2 else c2,1.4,'t',.8)
        k.light(0,H-.3,-D*.45,c1,80,W*.6,D*.5)
    if 'balls' in feats:
        for x,z,r in((0,-D*.42,.6),(-W*.2,-D*.3,.32),(W*.2,-D*.58,.38),(W*.1,-D*.24,.26)): k.ball(x,H-1.2-r,z,r,H)
    elif 'ball' in feats: k.ball(0,H-1.1,-D*.42,.42,H)
    if 'bulbs' in feats:
        for i in range(5): z=-2-i*(D-4)/4; k.bulbs((-W/2+.1,H-.5,z),(W/2-.1,H-.5,z+(1.5 if i%2 else -1)),14,.5,c2,26)
    if 'lanterns' in feats:
        for i in range(12): x,z=k.rng.uniform(-W*.4,W*.4),-k.rng.uniform(2,D-4); y=k.rng.uniform(H*.55,H-.9); k.sphere(x,y,z,.26,'glow',k.rng.choice(['#ffb45e','#ff7a4a','#ffd08a']),10,e=1.1,sq=1.25); k.tube((x,y+.3,z),(x,H,z),.008,'plain','#222',3); k.light(x,y-.3,z,'#ffae6a',14,.3)
    if 'foliage' in feats:
        for i in range(26): x=k.rng.uniform(-W/2+.4,W/2-.4); z=-k.rng.uniform(.4,D-.4); (k.fronds(x,H-.2,z,1.3,8,0,.12,1.2) if i%2 else k.bush(x,H-.3,z,.6,n=14))
    if 'neon' in feats: k.sign(p.get('neon','DANCE NOW, CRY LATER'),W/2-.06,min(2.7,H-.7),-D*.72,.42,-pi/2,c1); k.light(W/2-.4,2.5,-D*.72,c1,34,.2,2.2)
    if 'industrial' in feats:
        for x in(-W/2+.06,W/2-.06):
            for i in range(int(D/3.2)): z=-1.6-i*3.2; q=1 if x<0 else -1; k.box(min(x,x+q*.28),0,z-.16,max(x,x+q*.28),H,z+.16,'metal','#4d4440',1); 
            k.tube((x+(.2 if x<0 else -.2),H*.62,0),(x+(.2 if x<0 else -.2),H*.62,-D),.07,'metal','#7a4a30',8)
    if 'windows' in feats:
        for i in range(int(D/3.4)):
            z=-2-i*3.4
            for q in(-1,1): x=q*(W/2-.02); k.grid((x,1.4 if 'low' in feats else H*.45,z+q*.95),(0,0,-q*1.9),(0,H*.36,0),'glow',p.get('win','#9fb8d8'),.8,.8); k.light(x-q*.3,H*.6,z,p.get('win','#9fb8d8'),34,.2,1.6,'w' if q>0 else 'e'); [k.box(min(x,x-q*.05),(1.4 if 'low' in feats else H*.45)+H*.36*j/3-.03,z-.95,max(x,x-q*.05),(1.4 if 'low' in feats else H*.45)+H*.36*j/3+.03,z+.95,'metal','#1c1c1e',3) for j in range(4)]; [k.box(min(x,x-q*.05),1.4 if 'low' in feats else H*.45,z-.95+1.9*j/3-.03,max(x,x-q*.05),(1.4 if 'low' in feats else H*.45)+H*.36,z-.95+1.9*j/3+.03,'metal','#1c1c1e',3) for j in range(4)]
    # light thrown up the walls so tall rooms read as tall rooms
    if sh in('round','vault','tent') or H>7:
        m=6
        for i in range(m):
            z=-D*(i+.5)/m
            for q in(-1,1):
                if sh=='round': a=2*pi*(i+.25+(q>0)*.5)/m; k.light(math.cos(a)*(W/2-.7),.5,-D/2+math.sin(a)*(W/2-.7),c1 if (i+(q>0))%2 else c2,150,.5,.5,'up'); k.cyl(math.cos(a)*(W/2-.7),0,-D/2+math.sin(a)*(W/2-.7),.14,.3,'plain','#111',10)
                else: k.light(q*(W/2-.45),.5,z,c1 if (i+(q>0))%2 else c2,H*13,.4,.4,'up'); k.cyl(q*(W/2-.45),0,z,.12,.3,'plain','#111',10)
    if sh=='tent':
        k.strip((0,H*1.44,-.2),(0,H*1.44,-D+.2),c1,90,.06)
        for i in range(5):
            z=-D*i/4; k.strip((-W/2+.1,H,z),(0,H*1.43,z),c2 if i%2 else c1,30,.045); k.strip((W/2-.1,H,z),(0,H*1.43,z),c2 if i%2 else c1,30,.045)
    # booth, sound, lights
    k.booth(p.get('bx',0),bz,p.get('bw',3.6),ph,front=p.get('bfront',('panel','#17171b')),glow=c1,steps='w')
    sx=min(W/2-1.,p.get('sx',W*.34)); 
    for q in(-1,1): k.speaker(q*sx,-D+1.1,0,p.get('stack',3),.95,.9)
    if p.get('rear',1) and W>9: 
        for q in(-1,1): k.speaker(q*(W/2-.8),-2.6-(1.6 if f2 and q<0 else 0),pi,2,.7,.7)
    if sh!='open' and not p.get('norig'): lightrig(k,-W*.38,-D*.86,W*.38,-D*.14,p.get('rigy',H-.35 if sh=='hall' else H-.1),p.get('nx',4),p.get('nz',3),truss='truss' in feats or H>4.2)
    if sh=='open' and not p.get('norig'):
        T=p.get('stageh',6.5)
        for q in(-1,1): k.truss(q*W*.36,-D+.8,q*W*.36,-D+3.8,T); k.box(q*W*.36-.2,0,-D+.6,q*W*.36+.2,T,-D+1.,'metal','#33363c',1); k.box(q*W*.36-.2,0,-D+3.6,q*W*.36+.2,T,-D+4.,'metal','#33363c',1); k.blk(q*W*.36-.2,-D+.6,q*W*.36+.2,-D+4,True)
        for z in(-D+.8,-D+3.8): k.truss(-W*.36,z,W*.36,z,T)
        for i in range(6): k.mover(-W*.3+i*W*.12,T,-D+3.8,i%3); k.mover(-W*.3+i*W*.12,T,-D+.9,(i+1)%3)
        if p.get('canopy'): k.grid((-W*.38,T+.4,-D+.4),(W*.76,0,0),(0,.3,4.2),'fabric',p['canopy'],1.2)
    # bar on the west side (moves east when there is a gallery)
    bx=-W/2+1.6; bl=p.get('barl',min(D*.42,9)); bzc=-D*.44
    if p.get('bar',1): k.bar(bx,bzc-bl/2,bx+.7,bzc+bl/2,'e',p.get('barc','#3a2418'),p.get('bart','#141416'),p.get('barm','panel'),c2,w=p.get('barw',70),back=p.get('barback',True)); k.sign(p.get('barsign','BAR'),-W/2+.05,2.75,bzc,.36,pi/2,c2)
    if p.get('vip',1) and W>11:
        vx=W/2-2.1; vz=-D*.86 if not tw else -D*.8
        for i,z in enumerate((vz,vz+3.1)):
            if tw and abs(z+D*.42)<2.4: continue
            k.sofa(vx+1.2,z+.6,2.3,-pi/2,p.get('sofa','#5a1f2a')); k.table(vx,z+.6,.36,.44); k.at('vip',vx-.8,z+.6,pi/2)
    # where people dance
    dx0,dx1=(bx+1.9 if p.get('bar',1) else -W/2+1),W/2-(3.4 if p.get('vip',1) and W>11 else 1.1); k.A['dance']=[dict(r=[round(dx0,1),round(bz+2.6,1),round(dx1,1),-1.9 if not f2 else -2.6],y=0,f=0,n=p.get('n',130))]
    for x,z,r in((dx0+.4,-1.5,2.4),(dx1-.6,-3.2,-2.6),(dx0+.2,bz+3.4,1.9)): k.at('chat',x,z,r)
    k.at('floor',(dx0+dx1)/2,-D*.36,pi)
    for x in(-W*.28,W*.28): k.light(x,H-.5 if sh!='open' else 6,-D*.5,c1 if x<0 else c2,p.get('amb',50),2.5)
    if f2: gallery(k,p,f2,W,D,H,c1,c2)
    if tw: terrace(k,p,tw,W,D,c1,c2)
    return k
def gallery(k,p,f2,W,D,H,c1,c2):
    """second storey: a gallery with its own bar and seats, reached by a real staircase"""
    y1=f2.get('y',3.3); gw=f2.get('w',4.6); x0,x1=-W/2,-W/2+gw; L=y1/.18*.29; z0,z1=-D+3.4,-.12
    k.box(x0,y1-.28,z0,x1,y1,z1,'concrete','#5a5a60',.8,'t'); k.strip((x1+.02,y1-.2,z0),(x1+.02,y1-.2,z1),c1,18,.03)
    for z in(z0+.3,(z0+z1)/2,z1-2.4): k.cyl(x1-.2,0,z,.13,y1-.28,'metal','#3a3a40',12); k.blk(x1-.32,z-.12,x1-.08,z+.12)
    k.flight(x1,-1.75,x1+L,-.15,y1,0,'x',('metal','#4a4a50')); k.blk(x1,-1.9,x1+L-.6,-1.78,pad=.02); k.rail(x1+L,-1.78,x1,-1.78) if 0 else None
    n=7
    for i in range(n): a,b=i/n,(i+1)/n; k.tube((x1+L*a,y1*(1-a)+1,-1.76),(x1+L*b,y1*(1-b)+1,-1.76),.028,'metal','#c9a35a',8); k.tube((x1+L*a,y1*(1-a),-1.76),(x1+L*a,y1*(1-a)+1,-1.76),.018,'metal','#5a5a60',5)
    g=k.g[0]; r=k._r(x1,-1.7,x1+.3,-.2); g[r]|=4
    k.floor=1; k.y=y1; k.grid((x0,y1,z1),(gw,0,0),(0,0,-(z1-z0)),*f2.get('floor',('planks','#5a4030')),.45); k.walk(x0+.3,z0+.3,x1-.3,z1-.3); k.rooms.append(dict(n='up',l=f2.get('l','Upstairs'),r=[round(v,2) for v in(x0,z0,x1,z1)],h=round(H,2),f=1,y=y1))
    r=k._r(x1-.4,-1.7,x1+1.2,-.2); k.g[1][r]|=1; r2=k._r(x1,-1.7,x1+1.2,-.2); nx=r2[1].stop-r2[1].start; k.hgt[1][r]=y1; k.hgt[1][r2]=np.repeat((y1-np.linspace(0,1.2*y1/L,nx))[None],r2[0].stop-r2[0].start,0); k.g[1][k._r(x1+.75,-1.7,x1+1.2,-.2)]|=8
    k.rail(x1,z0,x1,-1.95); k.rail(x0,z0,x1,z0)
    if f2.get('bar',1): k.bar(x0+1.5,z0+1.6,x0+2.1,z0+5.4,'e',p.get('barc','#3a2418'),'#141416','panel',c2,shelf=2,name='upbar')
    zz=z0+7.2
    while zz<z1-3: k.sofa(x0+.65,zz,2.1,pi/2,f2.get('sofa',p.get('sofa','#5a1f2a'))); k.table(x0+1.9,zz,.32,.44); k.at('vip',x0+2.8,zz,-pi/2); zz+=3
    k.at('chat',x1-.8,z0+1.,-.9); k.at('chat',x1-.8,(z0+z1)/2,-pi/2); k.at('up',x1-1.2,(z0+z1)/2+1,pi/2)
    if f2.get('dj'): k.sign(f2['dj'],x0+.05,y1+2.2,z0+3.5,.42,pi/2,c1)
    k.light(x0+gw/2,H-.4,(z0+z1)/2,f2.get('c',c2),60,1.6,6); k.floor=0; k.y=0
def terrace(k,p,tw,W,D,c1,c2):
    """second space through the side: outdoor terrace, garden, room two"""
    w,name,style=tw; x0,x1=W/2+.25,W/2+w; z0,z1=-D+.4,-1.2; col=p.get('tc',c2)
    outd=style!='room'; k.room('two',x0,z0,x1,z1,3.6 if outd else p.get('h2',3.6),('stone','#c9b08c') if outd else p.get('floor2',('planks','#4a372c')),(('plaster','#e6dcc8') if outd else p.get('wall2b',('brick','#6b3f32'))),None if outd else ('plaster','#2a2024'),[('w',-D*.42,2.6,2.6)],label=name,trim=p.get('trim'))
    k.bar(x1-1.9-.6,z0+1.2,x1-1.9,z0+5.2,'w',p.get('barc','#3a2418'),'#e8ddc8' if outd else '#141416','stone' if outd else 'panel',col,shelf=2,name='bar2')
    if outd:
        for i in range(4): z=z0+1+i*(z1-z0-2)/3; k.bulbs((x0,3.4,z),(x1,3.5,z+.8),12,.45,col,30)
        for x,z in((x0+.7,z1-.7),(x1-.7,z1-.7),(x0+.7,z0+.7)): k.plant(x,z,2.6,'palm','#b5603c')
        k.light((x0+x1)/2,3.5,(z0+z1)/2,col,70,w*.6,8)
    else:
        k.ball((x0+x1)/2,2.8,(z0+z1)/2,.3,3.6); k.booth((x0+x1)/2-.6,z0+1.9,2.4,.3,glow=col,steps='w',d=2.) if 0 else None; lightrig(k,x0+.6,z0+2,x1-.6,z1-1,3.5,3,2,False); k.light((x0+x1)/2,3.4,(z0+z1)/2,col,80,3,5)
    z=z1-1.8
    for i in range(2): k.sofa(x1-.75,z-i*3.1,2.2,-pi/2,p.get('sofa2','#c9b79a' if outd else '#5a1f2a')); k.table(x1-2.,z-i*3.1,.36,.42); k.at('vip',x1-2.9,z-i*3.1,pi/2)
    k.A.setdefault('dance2',[]).append(dict(r=[round(x0+1,1),round(z0+1.5,1),round(x1-3.6,1),round(z1-1.,1)],y=0,f=0,n=p.get('n2',24)))
    k.at('smoke',x0+2.,z1-1.4,2.4); k.at('chat',x0+1.4,z0+2.,.7); k.at('chat',x0+3.2,z1-2.6,-.5)
