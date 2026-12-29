from venues import *
def pool(k,x0,z0,x1,z1,c='#2fb8c9',rim='#e8e2d4'):
    t=.35
    for a in((x0-t,z0-t,x1+t,z0),(x0-t,z1,x1+t,z1+t),(x0-t,z0,x0,z1),(x1,z0,x1+t,z1)): k.box(a[0],0,a[1],a[2],.26,a[3],'stone',rim,.8,'b')
    k.grid((x0,.05,z1),(x1-x0,0,0),(0,0,z0-z1),'tile','#7fe0e8',.8); k.grid((x0,.19,z1),(x1-x0,0,0),(0,0,z0-z1),'water',c,1.2); k.blk(x0-t,z0-t,x1+t,z1+t); k.light((x0+x1)/2,.24,(z0+z1)/2,'#7ff0ff',30,x1-x0,z1-z0)
def hotel(k,x0,z,x1,fl,c='#efe6d6',win='#ffd9a0',d=3,face=1,balc='#d8cdbb',h=3.1):
    """a hotel front with balconies, standing beyond the crowd. face=+1 looks towards +z"""
    H=fl*h; k.box(x0,0,min(z,z-face*d),x1,H,max(z,z-face*d),'plaster',c,1.6,'b'); n=int((x1-x0)/3.2)
    for f in range(fl):
        y=f*h
        for i in range(n):
            a=x0+(x1-x0)*(i+.5)/n; lit=k.rng.random()<.55; k.box(a-1.05,y+.35,z,a+1.05,y+2.5,z+face*.03,'glow',win if lit else '#33404c',3,e=.7 if lit else .12); k.box(a-.03,y+.35,z,a+.03,y+2.5,z+face*.06,'metal','#2a2a2c',3)
            if f: k.box(a-1.35,y-.05,min(z,z+face*1.05),a+1.35,y+.08,max(z,z+face*1.05),'plaster',balc,2); k.box(a-1.35,y+.08,z+face*1.0-.02,a+1.35,y+1.,z+face*1.0+.02,'plain',balc,2)
def balloons(k,x,y,z,cs,n=40,r=1.1):
    for i in range(n): a,b=k.rng.uniform(0,6.28),k.rng.uniform(0,3.14); q=k.rng.uniform(.5,1)*r; k.sphere(x+math.sin(b)*math.cos(a)*q,y+math.cos(b)*q*.8,z+math.sin(b)*math.sin(a)*q,.17,'plain',k.rng.choice(cs),9,sq=1.15)
def flags(k,x0,x1,z,y,cs):
    for i in range(int((x1-x0)/.5)): x=x0+i*.5; c=k.rng.choice(cs); k.add([(x,y,z),(x+.4,y,z),(x+.2,y-.5,z+.05)],[(0,0,1)]*3,[(0,1,2),(0,2,1)],'fabric',c)
def rocks(k,pts,c='#9b8f7c'):
    for x,z,r in pts: k.sphere(x,-.1,z,r,'stone',c,9,sq=k.rng.uniform(.6,1.),half=True); k.blk(x-r*.8,z-r*.8,x+r*.8,z+r*.8)
Y='#ffb45e'
def garage():
    k=club(dict(id='garage',name='Backyard Party',W=13,D=15,H=3.4,shape='open',norig=1,rear=0,vip=0,wc=1,wall=('stone','#d8b48c'),floor=('pavers','#c9a582'),acc='#ff7a59',acc2=Y,ph=.18,bz=3.2,stack=1,sx=3.2,n=46,room='Backyard',barsign='COOLER',barc='#c23b2e',barm='plain',barl=3,hallsign='GARAGE',ew=4.2,ed=6,ewall=('plaster','#cfc4b2'),efloor=('concrete','#a5a09a'),desksign='WORKBENCH',hlight='#fff0d8',amb=20))
    pool(k,1.4,-11.2,5.2,-6.2); k.A['dance'][0]['r']=[-3.4,-9.4,.7,-1.4]; k.A['dance'].append(dict(r=[1.4,-5.4,5.6,-1.6],y=0,f=0,n=14))
    for z in(-3,-7,-11): k.bulbs((-6.3,3.3,z),(6.3,3.2,z-1),15,.45,'#ffd08a',46)
    for x,z in((-9,-6),(9,-12),(8.6,-3),(-8.8,-13)): k.tree(x,z,7)
    k.box(-6.5,3.4,-15.2,6.5,3.6,-14.4,'plain','#6b4a34',1); k.box(-6.4,0,-15.05,6.4,3.4,-15,'stone','#d8b48c',1); return k
def school():
    k=club(dict(id='school',name='Homecoming Dance',W=20,D=24,H=7.4,floor=('planks','#d8a868'),wall=('brick','#d9cfc0'),ceil=('corr','#6a6e76'),acc='#3aa0ff',acc2='#ff3d9a',f='truss',bz=3.2,ph=.9,n=130,room='Gym',barsign='PUNCH',barback=False,vip=0,hallsign='HOMECOMING',ewall=('brick','#c9b99f'),efloor=('tile','#d8d2c4'),sofa='#23406b',desksign='TICKETS',stack=3))
    for q in(-1,1): z=-.5 if q>0 else -23.5; 
    k.box(-1.,3.4,-.45,1.,4.6,-.4,'plain','#f4f4f4',1); k.tube((-.3,3.55,-.7),(.3,3.55,-.7),.02,'metal','#ff6a2a',6)
    for z in(-6,-12,-18): balloons(k,0 if z==-12 else (-6 if z==-6 else 6),5.9,z,['#3aa0ff','#ff3d9a','#ffffff','#ffd35a'],34,1.)
    flags(k,-9.5,9.5,-4,6.2,['#3aa0ff','#ff3d9a','#ffd35a','#ffffff']); flags(k,-9.5,9.5,-14,6.2,['#3aa0ff','#ff3d9a','#ffd35a'])
    for i in range(4): k.box(7.2+i*.65,0,-21,7.85+i*.65,.45*(i+1),-7,'planks','#b98a55',1.2); 
    k.blk(7.2,-21,9.9,-7); k.A['dance'][0]['r'][2]=6.6
    for i in range(6): k.at('seat',7.55+(i%4)*.65,-9-i*2,-pi/2,y=.45*((i%4)+1)-.42)
    return k
def ilsogno():
    k=club(dict(id='ilsogno',name='Il Sogno After Hours',W=9,D=15,H=3.5,norig=1,rear=0,vip=0,floor=('tile','#d9cdb8'),wall=('plaster','#e6d5b8'),ceil=('plaster','#cbbfa8'),acc='#ff2e63',acc2='#ffb85c',f='ball,beams,neon',neon='LOTTO',ph=.16,bz=1.9,stack=1,sx=3.4,bw=2.4,n=38,room='The café',barsign='ESPRESSO BAR',barc='#4a3a30',bart='#6b6f74',barl=7,hallsign='IL SOGNO',ew=3.8,ed=5.4,corr=8,ewall=('plaster','#d9c6a4'),desksign='PASTRIES',hlight='#ffd9a0',amb=60,gwall=('tile','#cfd6d2'),bwall=('panel','#5a3a28')))
    k.grid((-4.3,.3,-14.9),(8.6,0,0),(0,2.7,0),'plain','#141018',.6)
    for x in(-2,0,2.4): k.pendant(x,3.5,2.3,-9+x,'#ffcf8a',36)
    for i in range(2): k.table(3.4,-3.4-i*2.6,.4,.74); k.at('chat',2.6,-3.2-i*2.6,pi/2)
    return k
def splash():
    k=club(dict(id='splash',name='Splash House',W=26,D=28,H=2.8,shape='open',floor=('pavers','#e6d6bd'),wall=('plaster','#f4ede0'),acc='#46c6e8',acc2='#ffd166',f='',ph=1.1,bz=4,stack=4,sx=9.4,n=120,vip=0,room='Pool deck',barc='#e8dfcd',bart='#ffffff',barm='panel',canopy='#ff8fab',barl=8,hallsign='CHECK IN',ewall=('plaster','#f0e4cf'),efloor=('tile','#efe8da'),sofa='#46b6c8',desksign='WRISTBANDS',hlight='#fff4e0',stageh=5.5,trim='#c9b79a'))
    pool(k,-5.5,-15,7.5,-6.5,'#38c2d6'); k.A['dance'][0]['r']=[-9.4,-21.5,11,-16.2]; k.A['dance']+= [dict(r=[8.6,-15,12,-2],y=0,f=0,n=26),dict(r=[-9,-5.4,8,-1.6],y=0,f=0,n=36)]
    hotel(k,-14,-34,14,4,'#f6efe2','#8fd0e0',3,1,'#ff9a76'); hotel(k,-15.5,3.2,-4,3,'#f6efe2','#8fd0e0',2,-1,'#ff9a76')
    for x,z in((-14.5,-4),(-14.5,-12),(-14.5,-20),(14.5,-6),(14.5,-14),(14.5,-22),(-8,-31),(9,-31),(-7,-6),(9,-15.8)): k.tree(x,z,8 if abs(x)>12 else 6.5)
    for x,z,c in((-3,-9,'#ff8fab'),(2,-12.4,'#ffd166'),(5,-8.4,'#ffffff')): k.lathe(x,.2,z,[(.75,0),(1.05,.18),(.75,.36),(.5,.18),(.75,0)],'plain',c,20)
    for i in range(5): x=-7.5+i*3.4; k.rbox(x-.35,.28,-5.9 if 0 else -5.55,x+.35,.4,-4.0,'fabric','#ffffff',.04) if 0 else None
    k.sky=1; return k
def splashafters():
    k=club(dict(id='splashafters',name='Splash House Afters',W=28,D=30,H=6,shape='vault',rise=5.5,floor=('concrete','#8d8f94'),wall=('corr','#8a9098'),ceil=('corr','#6a7078'),rib='#4a4e55',acc='#7ad7ff',acc2='#ffb35c',f='truss,ledwall',ph=1.,bz=3.6,stack=4,sx=10,n=170,room='The hangar',lw=11,hallsign='AIR MUSEUM',rigy=6.2,nx=5))
    # a vintage warplane parked over the floor's edge
    x,z=8.4,-9; k.lathe(0,0,0,[(.05,-4.4),(.38,-4),(.75,-2.2),(.95,0),(.92,2),(.72,3.4),(.25,4.1)],'metal','#b8c0c8',20); P,N=k.P[-1],k.N[-1]; a=P.copy(); P[:,0]=a[:,0]+x; P[:,1]=a[:,2]+2.1; P[:,2]=a[:,1]+z; a=N.copy(); N[:,1]=a[:,2]; N[:,2]=a[:,1]
    k.rbox(x-5.4,1.9,z-.1,x+5.4,2.08,z+1.7,'metal','#aab2ba',.06); k.rbox(x-1.8,2.3,z-4.1,x+1.8,2.4,z-3.3,'metal','#aab2ba',.03); k.rbox(x-.06,2.3,z-4.2,x+.06,3.5,z-3.2,'metal','#c23b2e',.03); k.sphere(x,2.75,z+1.1,.62,'plain','#22303a',14); 
    for q in(-1,1): k.tube((x+q*1.7,0.35,z+.9),(x+q*1.7,1.95,z+.9),.07,'metal','#8a9098',8); k.cyl(x+q*1.7-.09,.35,z+.9,.35,.18,'plain','#17171a',16,axis='x')
    for q in(0,1,2): a=q*2.09; k.tube((x,2.1,z+4.15),(x+math.cos(a)*1.4,2.1+math.sin(a)*1.4,z+4.18),.07,'plain','#17171a',6)
    k.blk(x-2,z-4,x+2,z+4.4); k.A['dance'][0]['r'][2]=5.4; return k
def simple(**p): return lambda:club(p)
V=dict(garage=garage,school=school,ilsogno=ilsogno,splash=splash,splashafters=splashafters,
 duneroom=simple(id='duneroom',name='Dune Room',W=14,D=17,H=4.4,floor=('planks','#a8794e'),wall=('sand','#d8a878'),ceil=('plaster','#7a4a30'),acc='#ff8a3d',acc2='#ffd28a',f='lanterns,beams,arches',n=62,barc='#8a5a38',sofa='#a5583a',room='Dune floor',stack=2),
 reforma=simple(id='reforma',name='Reforma',W=16,D=18,H=5,floor=('tile','#c9b48a'),wall=('plaster','#1f4a3a'),ceil=('panel','#3a2a1c'),acc='#2ee6a0',acc2='#d4af37',f='foliage,lanterns,neon',neon='MÁS TARDE',n=70,barc='#1f4a3a',bart='#e8dcc0',sofa='#8a2f3f',up=dict(l='Mezcal balcony',y=2.75) if 0 else None,room='Dance floor',terrace=(9,'Patio','out')),
 blindtiger=simple(id='blindtiger',name='Blind Tiger',W=12,D=18,H=3.1,floor=('planks','#3a2a22'),wall=('brick','#5a2a28'),ceil=('panel','#1a1010'),acc='#ff2a2a',acc2='#ff7a1a',f='bulbs,pipes,neon',neon='NO PHOTOS',ph=.25,n=78,norig=1,bzz=0,sofa='#5a1414',amb=70,stack=2,barsign='LAST CALL? NEVER',room='The den',trim='#140c0c'),
 spotlight=simple(id='spotlight',name='Spotlight',W=11,D=16,H=3.8,floor=('concrete','#4a4a50'),wall=('panel','#1c1c26'),ceil=('plaster','#101014'),acc='#ff2e63',acc2='#8a5cff',f='ledceil,neon',neon='BE NICE OR LEAVE',ph=.3,n=74,stack=2,nz=2,room='Dance floor'),
 academy=simple(id='academy',name='Academy',W=22,D=28,H=8.4,floor=('concrete','#4c4e54'),wall=('panel','#15151b'),ceil=('plaster','#0c0c10'),acc='#29ff6a',acc2='#2ad1ff',f='truss,ledwall,columns',ph=1.3,bz=3.4,stack=5,n=190,lw=15,lh=5,nx=6,nz=4,up=dict(l='VIP balcony',y=3.6),room='Main room'),
 sound=simple(id='sound',name='Sound Nightclub',W=15,D=20,H=4.2,floor=('planks','#3a2c26'),wall=('panel','#2a1c18'),ceil=('panel','#151012'),acc='#8a5cff',acc2='#2ad1ff',f='ledceil,columns',col=('panel','#3a2822'),ph=.35,n=104,sofa='#2c2440',room='Main room',stack=3,terrace=(9,'Patio','out')),
 space=simple(id='space',name='Club Space Terrace',W=24,D=28,H=8.6,floor=('concrete','#8a8a8e'),wall=('corr','#5a5f68'),ceil=('corr','#3a4048'),wall2=('plaster','#d8d0c4','e'),acc='#ff8fab',acc2='#ffb35c',f='truss,industrial,windows,foliage',win='#ffb98a',ph=.8,bz=3.4,stack=4,n=190,nx=5,nz=3,up=dict(l='Loft',y=3.6),terrace=(12,'Ground','room'),room='The Terrace',hallsign='SPACE'),
 pachany=simple(id='pachany',name='Pacha New York',W=28,D=30,H=5,shape='open',floor=('concrete','#6a6a70'),wall=('corr','#7a3a30'),acc='#ff1f3d',acc2='#ffd400',f='ledwall',lw=20,lh=5.5,ph=1.5,bz=4,stack=5,sx=11.4,n=210,stageh=8.5,room='The courtyard',terrace=(11,'Greenhouse','room'),hallsign='PACHA NYC'),
 stereo=simple(id='stereo',name='Stereo',W=18,D=22,H=5.2,floor=('planks','#6b4a34'),wall=('fabric','#1a1820'),ceil=('plaster','#0c0c10'),acc='#ffb85c',acc2='#7fb3c8',f='ball,truss',ph=.5,stack=5,sx=6.6,n=120,room='The sound room',amb=30,up=None),
 fabric=simple(id='fabric',name='fabric',W=17,D=24,H=4.6,floor=('concrete','#55555a'),wall=('brick','#8a5a48'),ceil=('concrete','#4a4a4e'),acc='#2a6bff',acc2='#ff2a6d',f='columns,pipes',col=('brick','#8a5a48'),colx=4.6,ph=.5,stack=4,n=140,terrace=(11,'Room Two','room'),room='Room One',up=None),
 berghain=simple(id='berghain',name='Berghain',W=22,D=30,H=12,floor=('concrete','#6a6a6c'),wall=('concrete','#7a7a7a'),ceil=('concrete','#4a4a4c'),acc='#cfd8e8',acc2='#7a8aa8',f='columns,pipes,windows,industrial',win='#5a6a88',colx=6.6,ph=.9,stack=5,n=190,sofa='#1c1c1e',up=dict(l='Panorama Bar',y=4.6,c='#ff8a5a',bar=1),room='Main floor',barsign='',hallsign='NO PHOTOS',amb=40,wcc='#3a3a3c',bwall=('concrete','#5a5a5a'),hlight='#e8eeff',terrace=None),
 gashouder=simple(id='gashouder',name='Gashouder',W=34,D=34,H=14,shape='round',floor=('concrete','#6a6a70'),wall=('brick','#7a4a3a'),ceil=('panel','#3a2c26'),rib='#2c2a2c',acc='#ff3a2a',acc2='#2ad1ff',f='',ph=1.4,bz=5.2,stack=5,sx=7.4,rear=0,n=230,nx=6,nz=4,rigy=9.5,bar=0,vip=0,room='The drum',hallsign='GASHOUDER'),
 caposile=simple(id='caposile',name='After Caposile',W=15,D=19,H=5,floor=('concrete','#8a8078'),wall=('plaster','#c9a58a'),ceil=('panel','#4a382c'),acc='#ff5a3d',acc2='#ffd28a',f='windows,beams,ball',win='#ffd8b0',ph=.25,n=88,stack=3,norig=0,terrace=(10,'Cortile','out'),room='The workshop',hallsign='VIA CAPOSILE'),
 cocorico=simple(id='cocorico',name='Cocoricò',W=26,D=26,H=4,shape='tent',canvas='#4a4860',floor=('tile','#5a5a62'),wall=('plaster','#e8e4ee'),acc='#ff3df2',acc2='#2ad1ff',f='',ph=1.,bz=3.6,stack=4,n=190,nx=5,nz=3,room='La Piramide',hallsign='COCORICÒ',rigy=6.2),
 room26=simple(id='room26',name='Room 26',W=17,D=22,H=6.6,floor=('marble','#d8d2c8'),wall=('plaster','#3a3048'),ceil=('plaster','#1a1620'),acc='#b06aff',acc2='#ffd28a',f='columns,ledwall,arches',col=('marble','#e8e2d8'),ph=.8,n=110,up=dict(l='Privé',y=3.2),room='Sala grande',hallsign='ROOM 26'),
 yuma=simple(id='yuma',name='Yuma Tent',W=26,D=30,H=6,shape='tent',canvas='#4a4048',floor=('planks','#7a5a40'),wall=('fabric','#23202c'),acc='#ff7a3d',acc2='#8a5cff',f='',ph=1.,bz=3.6,stack=4,n=220,nx=6,nz=4,room='The tent',hallsign='YUMA',rigy=7.2,ball=1),
 drugstore=simple(id='drugstore',name='Drugstore',W=18,D=26,H=8,floor=('concrete','#5c5a58'),wall=('brick','#6b4a40'),ceil=('concrete','#3a3a3c'),acc='#ff2a2a',acc2='#8aa0b8',f='industrial,pipes,windows,columns',win='#8a98a8',col=('concrete','#6a6a6a'),ph=.6,stack=4,n=150,room='The slaughterhouse',up=dict(l='Catwalk',y=3.4),hallsign='APOTEKA',amb=36),
 chinois=simple(id='chinois',name='Chinois',W=18,D=21,H=6.4,floor=('marble','#3a3034'),wall=('panel','#6b1a22'),ceil=('plaster','#1c0e12'),acc='#ff2e4a',acc2='#ffc46a',f='lanterns,columns,balls',col=('marble','#8a1f2a'),ph=.7,n=120,sofa='#8a1f2a',up=dict(l='Red balcony',y=3.2),room='Main floor',hallsign='CHINOIS'))
def ibiza():
    def dc10(): 
        k=club(dict(id='dc10',name='DC-10',W=17,D=20,H=4.1,floor=('concrete','#7a5a50'),wall=('plaster','#a53a2e'),ceil=('panel','#3a1c18'),acc='#ff2e2e',acc2='#ffb85c',f='beams,bulbs,pipes',ph=.3,stack=3,n=140,room='Main room',terrace=(12,'The Garden','out'),ewall=('plaster','#f0dfc4'),efloor=('tile','#b8684a'),hallsign='AEROPORT',sofa='#8a2f22',barc='#8a5a38',nz=2)); 
        k.sign('CIRCO',0,3.1,-19.93,.7,0,'#ff3b2e'); return k
    def amnesia():
        k=club(dict(id='amnesia',name='Amnesia',W=24,D=28,H=6,shape='vault',rise=6,rib='#e8ecf4',floor=('concrete','#7a7c82'),wall=('plaster','#dfe4ea'),ceil=('glass','#a8c8d8'),acc='#8a5cff',acc2='#2ad1ff',f='truss',ph=.8,bz=3.4,stack=4,n=210,nx=6,nz=4,rigy=7.4,up=dict(l='VIP gallery',y=3.3),room='La Terraza',terrace=(11,'Main Room','room'),hallsign='AMNESIA'))
        for i in range(8):
            for q in(-1,1): z=-2-i*3.4; k.lathe(q*10.6,.0,z,[(.25,0),(.3,.4),(0,.4)],'plaster','#f0ece2',10); k.fronds(q*10.6,.6,z,1.2,9)
        return k
    def pacha():
        k=club(dict(id='pacha',name='Pacha',W=22,D=25,H=7.6,floor=('marble','#3c3638'),wall=('plaster','#efe9df'),ceil=('plaster','#2a1c20'),wall2=('panel','#7a1420','n'),acc='#ff1f3d',acc2='#ffc46a',f='arches,truss,ledwall',lw=10,ph=.8,bz=3.4,stack=4,n=180,nx=5,sofa='#a5182a',up=dict(l='El Cielo',y=3.4),terrace=(11,'The rooftop','out'),room='Main room',ewall=('plaster','#f2ede4'),hallsign='PACHA',barc='#8a1420')); return k
    def unvrs():
        k=club(dict(id='unvrs',name='[UNVRS]',W=30,D=34,H=13,floor=('concrete','#4a4e58'),wall=('plaster','#cfd6e2'),ceil=('plaster','#1a1e28'),acc='#6a7cff',acc2='#ff5ad8',f='ribs,dome,truss,ledwall',lw=18,lh=6.5,ph=1.5,bz=4,stack=6,sx=11,n=260,nx=6,nz=4,rigy=10.5,up=dict(l='Orbit deck',y=4.2),room='The hyperclub',hallsign='[UNVRS]',ewall=('plain','#d8dee8'),ew=6)); return k
    def hi():
        k=club(dict(id='hi',name='Hï Ibiza',W=26,D=30,H=10,floor=('concrete','#45474e'),wall=('panel','#20222a'),ceil=('plaster','#0e1016'),acc='#2affd6',acc2='#ff5ab0',f='truss,ledwall,columns',lw=18,lh=6,ph=1.4,bz=3.8,stack=5,sx=10,n=230,nx=6,nz=4,up=dict(l='VIP ring',y=3.8),terrace=(12,'Club Room','room'),room='The Theatre',hallsign='HÏ',wcc='#1f5a5a')); k.sign('WILD CORNER',W_(k)+4.2,2.35,3.45,.3,0,'#2affd6') if 0 else None; return k
    def ushuaia():
        k=club(dict(id='ushuaia',name='Ushuaïa',W=32,D=34,H=3,shape='open',floor=('pavers','#e0cdb0'),wall=('plaster','#f2ece0'),acc='#ff4a2e',acc2='#ffd166',f='ledwall',lw=20,lh=6,ph=1.8,bz=4.4,stack=6,sx=12.4,n=190,vip=0,stageh=10,room='The stage',barc='#e8dfcd',bart='#ffffff',ewall=('plaster','#f2ece0'),efloor=('tile','#e8e0d0'),hallsign='USHUAÏA',sofa='#ff6a4a',trim='#c9b79a'))
        pool(k,3.5,-15.5,12.5,-5.5); k.A['dance'][0]['r']=[-12.4,-26,13.4,-16.5]; k.A['dance']+=[dict(r=[-12,-15.5,2.6,-2],y=0,f=0,n=80)]
        hotel(k,16.6,-31,18,5) if 0 else None
        for q in(-1,1):
            j=len(k.P); hotel(k,-15,-3,17,6,'#f4eee2','#ffd9a0',3,1,'#ffffff'); k.turn(j,(0,-3),-q*pi/2); 
            for a in k.P[j:]: a[:,0]+=q*17.2 ; a[:,2]+=-13
        for x,z in((-14.6,-6),(-14.6,-22),(14.6,-20),(3,-3),(13.8,-3),(2.8,-15.8)): k.tree(x,z,7.5)
        k.sky=1; return k
    def obeach():
        k=club(dict(id='obeach',name='O Beach',W=26,D=26,H=2.6,shape='open',floor=('planks','#d8b488'),wall=('plaster','#fbf7ef'),acc='#ff5a8a',acc2='#46c6e8',f='',ph=.9,bz=3.6,stack=4,sx=9.2,n=90,vip=0,canopy='#ffffff',stageh=5,room='Pool',barc='#ffffff',bart='#fff',ewall=('plaster','#fbf7ef'),efloor=('tile','#f2ece0'),hallsign='O BEACH',sofa='#ff8fab',trim='#d8cdb8'))
        pool(k,-7.6,-14.6,9.4,-6.4,'#30bcd8'); k.A['dance'][0]['r']=[-9.6,-20,11,-15.8]; k.A['dance']+=[dict(r=[-9,-5.4,10,-1.6],y=0,f=0,n=40)]
        for i in range(7):
            x=-7+i*2.7; k.rbox(x-.9,0,-1.4,x+.9,.42,-.35,'fabric','#ffffff',.08) if x<2.5 or x>8.6 else None
        for x,z in((-12.4,-5),(-12.4,-13),(12.4,-9),(12.4,-17),(-9,-24.8),(9,-24.8)): k.tree(x,z,7)
        k.sky=1; return k
    def f528():
        k=club(dict(id='f528',name='528 Ibiza',W=24,D=26,H=3.2,shape='open',floor=('sand','#c9a27a'),wall=('stone','#b8a184'),acc='#ff9a3d',acc2='#7ad7ff',f='',ph=1.,bz=3.8,stack=4,sx=8.4,n=170,canopy='#c9a27a',stageh=6,room='The garden',barc='#8a6a48',barm='planks',ewall=('stone','#d8c4a0'),efloor=('stone','#c9a582'),hallsign='528',sofa='#c9834f'))
        for x,z in((-13.4,-4),(-13.4,-14),(13.4,-6),(13.4,-16),(-8,-29),(6,-29)): k.tree(x,z,6.5,'pine')
        for i in range(5): k.bulbs((-11.8,5,-3-i*4),(11.8,5.2,-4-i*4),18,.7,'#ffd08a',50); 
        for z in(-3,-11,-19): [k.tube((q*11.8,0,z),(q*11.8,5.2,z),.07,'panel','#6b4a34',6) for q in(-1,1)]
        return k
    def villa():
        k=club(dict(id='villa',name='Ibiza Villa Afters',W=18,D=18,H=2.6,shape='open',norig=1,rear=0,floor=('tile','#f0eadc'),wall=('plaster','#fbf6ec'),acc='#ff9a6a',acc2='#ffd28a',f='',ph=.15,bz=2.8,stack=1,sx=3.4,bw=2.6,n=46,room='The terrace',barsign='',barc='#f0eadc',bart='#c9b79a',barl=4,ewall=('plaster','#fbf6ec'),efloor=('tile','#e8dcc6'),hallsign='',desksign='SHOES OFF',sofa='#d8c4a0',trim='#a5774a',wcc='#c9b48a'))
        pool(k,1.2,-13.6,7.4,-7.4); k.A['dance'][0]['r']=[-5.4,-12.6,.4,-2]
        for x,z in((-10.4,-4),(10.4,-3),(10.4,-15),(-10.4,-14)): k.tree(x,z,6.5,'pine' if x<0 else 'palm')
        k.sky=1; return k
    return dict(dc10=dc10,amnesia=amnesia,pacha=pacha,unvrs=unvrs,hi=hi,ushuaia=ushuaia,obeach=obeach,f528=f528,villa=villa)
V.update(ibiza())
def solid(): 
    k=club(dict(id='solidgrooves',name='Solid Grooves',W=22,D=26,H=3.4,shape='open',floor=('concrete','#8a8480'),wall=('corr','#5a5f68'),acc='#ffd400',acc2='#ff5a2e',f='',ph=.7,bz=3.6,stack=5,sx=8.2,n=190,stageh=6.5,canopy='#1c1c20',room='The yard',hallsign='SOLID',barm='corr',barc='#6a7078'))
    for q in(-1,1):
        for i,c in enumerate(('#c23b2e','#2f5f8a','#c9a23a')): z=-4-i*6.4; k.box(q*12.4-1.2,0,z-3,q*12.4+1.2,2.6,z+3,'corr',c,1); k.box(q*12.4-1.2,2.65,z-2.4,q*12.4+1.2,5.2,z+3.4,'corr',('#2f5f8a','#c9a23a','#c23b2e')[i],1)
    return k
def brunch():
    k=club(dict(id='brunchbcn',name='Brunch Barcelona',W=28,D=30,H=2.6,shape='open',floor=('sand','#d8bf9a'),wall=('leaf','#4f7a3a'),acc='#ffd166',acc2='#ff8fab',f='',ph=1.3,bz=4,stack=5,sx=10.4,n=200,vip=0,stageh=7,canopy='#ffd166',room='The park',barm='planks',barc='#c98a4f',hallsign='BRUNCH',ewall=('planks','#c9a27a'),efloor=('sand','#d8bf9a')))
    for i in range(7): k.tree(-15.6,-2-i*4.4,6,'oak'); k.tree(15.6,-3-i*4.4,6.6,'oak' if i%2 else 'palm')
    flags(k,-13,13,-6,4.6,['#ffd166','#ff8fab','#46c6e8','#ffffff']); flags(k,-13,13,-14,4.6,['#ffd166','#ff8fab','#46c6e8']); [k.tube((q*13,0,z),(q*13,4.7,z),.06,'panel','#8a6a48',6) for q in(-1,1) for z in(-6,-14)]; k.sky=1; return k
def exitf():
    k=club(dict(id='exit',name='EXIT Dance Arena',W=30,D=36,H=7,shape='open',floor=('sand','#a58a68'),wall=('brick','#a5664a'),acc='#ff5a2e',acc2='#2ad1ff',f='ledwall',lw=18,lh=6,ph=2,bz=4.6,stack=6,sx=12,n=270,vip=0,stageh=10,room='The moat',hallsign='TVRĐAVA',ewall=('brick','#b57a5a'),efloor=('pavers','#a59078'),barsign='PIVO'))
    for q in(-1,1):
        for i in range(6): z=-3-i*5.6; k.box(q*15.3-.9,0,z-.9,q*15.3+.9,8.2,z+.9,'brick','#9a5c42',1)
        k.box(q*17.5-2.4,6.6,-36,q*17.5+2.4,9.6,0,'leaf','#4a6a34',1.6)
        for i in range(5): k.tree(q*17.6,-4-i*7,0.1,'oak') if 0 else None
    flags(k,-14,14,-10,7.4,['#ff5a2e','#ffffff','#2a6bff']); return k
def zamna():
    k=club(dict(id='zamna',name='Zamna Tulum',W=28,D=32,H=2.2,shape='open',floor=('sand','#cbb291'),wall=('leaf','#38592a'),acc='#2affc8',acc2='#ff9a3d',f='',ph=1.4,bz=4.2,stack=5,sx=10.6,n=230,stageh=8,canopy='#5a4632',room='The jungle',hallsign='ZAMNA',ewall=('planks','#8a6a48'),efloor=('sand','#cbb291'),barm='planks',barc='#7a5a3a',sofa='#c9b79a',hlight='#ffb06a',hw=60))
    for i in range(16): x=k.rng.choice((-1,1))*k.rng.uniform(15,18.5); z=-k.rng.uniform(1,34); k.tree(x,z,k.rng.uniform(6,10),k.rng.choice(('palm','oak')))
    for i in range(7): k.bush(-14.2,1.6,-2-i*4.6,1.6,n=34); k.bush(14.2,1.6,-3-i*4.6,1.6,n=34)
    for i in range(18): x,z=k.rng.uniform(-12,12),-k.rng.uniform(4,22); y=k.rng.uniform(4.4,6.4); k.sphere(x,y,z,.24,'glow','#ffae5a',9,e=1.2,sq=1.3); k.light(x,y-.3,z,'#ffae6a',16,.3)
    for q in(-1,1): k.bulbs((q*12,6,-3),(q*9,6.6,-24),24,.6,'#ffc98a',30)
    return k
V.update(solidgrooves=solid,brunchbcn=brunch,exit=exitf,zamna=zamna)
# how each place is lit at the hour you arrive: sky (colour, strength), sun (direction, colour, strength), and what the game paints above it
DAY=dict(sky=((.55,.72,.95),1.0),sun=((-.45,-.8,.35),(1,.93,.8),4.2),paint=dict(top='#1f6fc4',mid='#7ec3ee',low='#e8efe8',sun=[.45,.8,-.35],sunc='#fff2d8',cloud=.7),wash=.0,x=1.0)
NIGHT=dict(sky=((.12,.16,.34),.34),sun=None,paint=dict(top='#03050f',mid='#0b1230',low='#2a2440',sun=[.3,.5,-.8],sunc='#8a9ac8',stars=.9,size=.9991,k=.8,cloud=.25),x=1.7)
SET=dict(sky=((.75,.48,.42),.62),sun=((-.5,-.32,.75),(1,.55,.28),3.2,.05),paint=dict(top='#25305e',mid='#c9688a',low='#ffb070',sun=[.5,.24,-.8],sunc='#ffb060',cloud=.85),x=1.15)
RISE=dict(sky=((.62,.56,.7),.6),sun=((.55,-.35,.7),(1,.66,.46),2.4,.05),paint=dict(top='#3a5a9a',mid='#e69a9a',low='#ffd8a0',sun=[-.5,.2,-.8],sunc='#ffd0a0',cloud=.8),x=1.15)
SKY=dict(garage=NIGHT,splash=DAY,pachany=NIGHT,ushuaia=SET,obeach=DAY,f528=NIGHT,villa=RISE,solidgrooves=SET,brunchbcn=DAY,exit=RISE,zamna=NIGHT)

# more rooms for the cities that only had one
V.update(factorytown=simple(id='factorytown',name='Factory Town',W=26,D=30,H=4,shape='open',floor=('concrete','#7a7468'),wall=('brick','#8a5040'),acc='#ffb45e',acc2='#ff3d9a',f='',ph=1.1,bz=4,stack=5,sx=9.8,n=210,stageh=7.5,canopy='#2a2a30',room='The yard',hallsign='FACTORY TOWN',barm='corr',barc='#8a5040',terrace=(11,'Infinity Room','room')),
 basementny=simple(id='basementny',name='Basement',W=13,D=26,H=3.2,floor=('concrete','#4a4a4c'),wall=('brick','#4a3a36'),ceil=('brick','#3a2c2a'),acc='#ff2a2a',acc2='#ff5a3a',f='pipes,columns,beams',col=('brick','#4a3a36'),colx=4.4,ph=.35,stack=3,n=120,nz=3,nx=3,room='The tunnel',hallsign='NO PHOTOS',barsign='WATER IS FREE',amb=40),
 tresor=simple(id='tresor',name='Tresor',W=14,D=20,H=3.4,floor=('concrete','#4c4c4e'),wall=('concrete','#5c5c5e'),ceil=('concrete','#3c3c3e'),acc='#ff2a2a',acc2='#c9d2e0',f='pipes,industrial,columns',colx=4.2,ph=.3,stack=4,n=110,room='The vault',hallsign='TRESOR',up=None,amb=34,terrace=(9,'Globus','room')),
 shelter=simple(id='shelter',name='Shelter',W=16,D=22,H=3.8,floor=('concrete','#56585e'),wall=('metal','#4a4e56'),ceil=('metal','#24262c'),acc='#2ad1ff',acc2='#ff5a3d',f='ledceil,pipes',ph=.4,stack=4,n=130,room='The bunker',hallsign='SHELTER'),
 goa=simple(id='goa',name='Goa Club',W=16,D=21,H=5.4,floor=('tile','#6a5a54'),wall=('plaster','#7a2f22'),ceil=('panel','#2a1814'),acc='#ff5a2e',acc2='#ffd28a',f='lanterns,columns,neon',neon='ROMA NON DORME',col=('plaster','#8a3a2a'),ph=.6,stack=4,n=120,sofa='#7a2f3a',up=dict(l='Balcone',y=2.9),room='Sala uno',hallsign='GOA'),
 papaya=simple(id='papaya',name='Full Moon Beach',W=26,D=26,H=1.8,shape='open',floor=('sand','#d8c4a0'),wall=('planks','#8a6a48'),acc='#ff9a5a',acc2='#2affc8',f='',ph=.5,bz=3.4,stack=3,sx=8.4,n=130,vip=1,canopy='#e8dcc6',stageh=5,room='The beach',hallsign='LUNA LLENA',ewall=('planks','#9a7a58'),efloor=('sand','#d8c4a0'),barm='planks',barc='#8a6a48',bart='#e8dcc6',sofa='#e8dcc6',hw=60),
 sava2044=simple(id='sava2044',name='20/44',W=11,D=22,H=3.1,floor=('planks','#7a5a40'),wall=('panel','#6b4a34'),ceil=('planks','#5a4030'),acc='#2ad1ff',acc2='#ffb45e',f='windows,low,bulbs,ball',win='#4a7ab0',ph=.2,stack=2,sx=3.6,n=74,norig=1,room='The boat',hallsign='SPLAV',barsign='RAKIJA',amb=60,terrace=(8,'The deck','out')),
 fold=simple(id='fold',name='FOLD',W=16,D=24,H=5.4,floor=('concrete','#5a5c60'),wall=('corr','#6a6e76'),ceil=('corr','#2c2e34'),acc='#ffffff',acc2='#6a8aff',f='truss,industrial',ph=.5,stack=5,n=140,room='The warehouse',hallsign='UNFOLD',barsign='',amb=40),
 magazzini=simple(id='magazzini',name='Magazzini Generali',W=20,D=26,H=8,floor=('concrete','#6a665e'),wall=('brick','#9a6a4a'),ceil=('metal','#2a2c30'),acc='#ffd400',acc2='#ff3d6a',f='truss,industrial,ledwall,windows',win='#8a9ab0',lw=12,ph=1,stack=5,n=180,nx=5,up=dict(l='Balconata',y=3.4),room='The hall',hallsign='MAGAZZINI'))
SKY.update(factorytown=NIGHT,papaya=NIGHT)
def destino():
    k=club(dict(id='destino',name='Destino',W=26,D=25,H=1.3,shape='open',floor=('tile','#f0e6d4'),wall=('plaster','#fbf6ec'),acc='#ff8f5a',acc2='#46c6e8',f='',ph=.7,bz=3.6,stack=4,sx=8.8,n=110,vip=0,canopy='#e8937a',stageh=5,room='The terrace',barc='#e8937a',bart='#fff',ewall=('plaster','#fbf6ec'),efloor=('tile','#efe4d0'),hallsign='DESTINO',sofa='#e8937a',trim='#d8c4a0'))
    pool(k,-6.6,-13.4,8.4,-7.2,'#2fc0d8'); k.A['dance'][0]['r']=[-9.4,-19,11,-14.6]; k.A['dance']+=[dict(r=[-9,-6,10,-1.6],y=0,f=0,n=46)]
    for x,z in((-12.4,-5),(-12.4,-13),(12.4,-8),(12.4,-16),(-10,-23.6),(10,-23.6)): k.tree(x,z,6.5,'pine' if x>0 else 'palm')
    k.grid((-160,-9,60),(320,0,0),(0,0,-300),'water','#2a8fb8',14,maxn=26); [k.lathe(q,-10,-150,[(34,0),(20,9),(6,16),(0,18)],'stone','#a59a80',10) for q in(-90,-40,70)]
    return k
V.update(destino=destino); SKY.update(destino=SET)
# places that are yours
def home():
    k=Kit('home',-7,-6.5,7,6.5); k.c1,k.c2='#ffb45e','#8a5cff'
    k.room('home',-6,-5,6,5,3.1,('planks','#a8784e'),('plaster','#d8ccb8'),('plaster','#e8e2d6'),[('s',3.6,1.3)],base='#f4f0e8',trim='#f4f0e8',label='Home',wall2=('brick','#a56a52','n'))
    k.at('spawn',3.6,3.9,pi); k.at('exit',3.6,4.8,0); 
    # decks against the brick wall
    k.rbox(-2.,0,-4.7,1.4,.86,-3.95,'panel','#2a2320',.03); k.blk(-2,-4.7,1.4,-3.95); ty=.86
    for a in(-.86,.26): k.rbox(a-.17,ty,-4.55,a+.21,ty+.1,-4.1,'plain','#141418',.015); k.cyl(a+.02,ty+.1,-4.3,.13,.018,'metal','#8d8f96',24); k.cyl(a+.02,ty+.118,-4.3,.05,.004,'glow','#19d3e6',16,e=.9); k.box(a-.1,ty+.1,-4.54,a+.14,ty+.17,-4.44,'glow','#2ad1ff',2,e=.6)
    k.rbox(-.62,ty,-4.55,.02,ty+.11,-4.1,'plain','#101013',.015); [k.cyl(-.55+i*.16,ty+.11,-4.4+j*.09,.014,.02,'metal','#c9c9d0',6) for i in range(4) for j in range(3)]
    k.speaker(-2.55,-4.4,.25,1,.42,.4); k.speaker(1.95,-4.4,-.25,1,.42,.4); k.at('decks',-.3,-3.5,pi); k.sign('ONE MORE TRACK',-.3,2.25,-4.95,.34,0,'#ff5a8a'); k.light(-.3,2.1,-4.6,'#ff5a8a',30,2,.2)
    # record shelves
    for j in range(3): 
        k.box(2.7,.12+j*.42,-4.9,5.6,.16+j*.42,-4.5,'panel','#6b4a34',2); x=2.75
        while x<5.5: w=k.rng.uniform(.012,.03); k.box(x,.16+j*.42,-4.88,x+w,.16+j*.42+.31,-4.56,'plain',k.rng.choice(['#c23b2e','#e8dcc0','#2f6fb0','#1c1c20','#d8a83a','#4a8a5a','#8a5cff','#f4f4f0']),4); x+=w+.004
    k.blk(2.7,-4.9,5.6,-4.5); k.at('crate',4.1,-3.9,pi)
    k.rbox(-5.8,.12,-1.2,-3.7,.42,1.4,'panel','#4a382c',.03); k.rbox(-5.75,.38,-1.15,-3.75,.62,1.35,'fabric','#e8e2d6',.09); k.rbox(-5.6,.58,-1.,-4.9,.76,-.2,'fabric','#ffffff',.09); k.rbox(-5.6,.58,.3,-4.9,.76,1.1,'fabric','#ffffff',.09); k.rbox(-4.7,.6,-1.2,-3.7,.68,1.4,'fabric','#3a5a7a',.04); k.blk(-5.8,-1.2,-3.7,1.4); k.at('bed',-3.2,.2,-pi/2)
    k.sofa(1.2,3.9,2.3,pi,'#4a5a4a'); k.table(1.2,2.6,.46,.4,'#6b4a34','panel'); k.plant(-5.4,4.3,2.2); k.plant(5.3,1.2,1.7); k.lamp(-5.5,1.15,1.9,'#ffcf8a',34); k.cyl(-5.5,0,1.9,.2,1.03,'panel','#6b4a34',12)
    k.rbox(4.9,0,-2.6,5.7,.9,-.4,'panel','#e8e2d6',.03); k.box(4.86,.9,-2.64,5.74,.95,-.36,'marble','#f4f0ea',1); k.blk(4.9,-2.6,5.7,-.4); k.at('fridge',4.3,-1.5,pi/2)
    k.grid((-5.98,1.,4.2),(0,0,-2.2),(0,1.5,0),'glow','#7aa8d8',.8,.7); k.light(-5.7,1.8,3.1,'#9ac0ea',60,.3,2,'e'); k.box(-5.99,.95,3.08,-5.94,2.55,3.12,'panel','#f4f0e8',2)
    k.pendant(-.3,3.1,2.2,1.,'#ffd9a0',60); k.light(3.5,3,1,'#ffdcb0',50,.6); k.light(-3,3,-2.5,'#ffdcb0',40,.6); k.grid((-2.6,.012,2.6),(4.6,0,0),(0,0,-3.6),'fabric','#8a3a3a',.8)
    for i in range(3): k.poster(5.97,1.7,-3.6+i*1.2 if i<1 else 2.4+i*.9,-pi/2)
    k.poster(-3.6,1.75,-4.96,0); k.poster(-4.6,1.75,-4.96,0); k.at('wall',-4.1,-3.8,pi); k.at('mirror',5.2,3.,pi/2); k.grid((5.97,.4,2.6),(0,0,.9),(0,1.7,0),'metal','#e8eef4',2) if 0 else None; return k
def drip():
    k=Kit('drip',-7,-7,7,6.5); k.c1,k.c2='#ffffff','#ff5a8a'
    k.room('drip',-6,-6,6,5,3.6,('marble','#e8e4de'),('plaster','#f0ece4'),('plaster','#f4f0ea'),[('s',0,1.6)],base='#1c1c20',trim='#1c1c20',label='Boutique',wall2=('panel','#1c1c22','n'))
    k.at('spawn',0,3.8,pi); k.at('exit',0,4.8,0); k.at('clerk',0,-4.9,0); k.rbox(-1.6,0,-4.3,1.6,1.,-3.7,'marble','#1c1c20',.03); k.blk(-1.6,-4.3,1.6,-3.7); k.at('till',0,-3.1,pi); k.sign('NO, YOU CAN’T AFFORD IT',0,2.75,-5.93,.42,0,'#ffffff')
    for q in(-1,1):
        for j in range(2):
            z=-3.4+j*3.9; k.tube((q*5.3,1.7,z-1.2),(q*5.3,1.7,z+1.2),.02,'metal','#d8b46a',8); [k.tube((q*5.3,0,z+a*1.2),(q*5.3,1.7,z+a*1.2),.02,'metal','#d8b46a',8) for a in(-1,1)]
            for i in range(15): zz=z-1.05+i*.15; k.rbox(q*5.3-.24,.75+.1*(i%3==0),zz-.025,q*5.3+.24,1.64,zz+.025,'fabric',k.rng.choice(['#111114','#e8e4da','#8a1f2a','#c9a13a','#2a3a5a','#ff8fab','#3a4a3a']),.02)
            k.blk(q*5.3-.3,z-1.25,q*5.3+.3,z+1.25); k.at('rack',q*4.4,z,q*pi/2)
    for x,z,c in((-2.4,.2,'#111114'),(2.4,.2,'#c9a13a'),(0,-1.4,'#ff5a8a')): k.cyl(x,0,z,.55,.28,'marble','#ffffff',24); k.blk(x-.5,z-.5,x+.5,z+.5); k.at('mannequin',x,z,k.rng.uniform(-.5,.5),y=.28)
    for x in(-4,0,4):
        for z in(-4,0,3.4): k.light(x,3.5,z,'#fff4e4',58,.4); k.cyl(x,3.55,z,.12,.05,'glow','#fff4e4',12,e=1.8)
    k.sofa(3.6,3.9,1.8,pi,'#f4f0ea'); return k
def gear():
    k=Kit('gear',-7,-7,7,6.5); k.c1,k.c2='#2ad1ff','#ff2e63'
    k.room('gear',-6,-6,6,5,3.3,('concrete','#6a6c72'),('panel','#23232a'),('plaster','#1c1c22'),[('s',0,1.6)],trim='#101014',label='Gear shop')
    k.at('spawn',0,3.8,pi); k.at('exit',0,4.8,0); k.at('clerk',0,-4.9,0); k.rbox(-2,0,-4.3,2,1.02,-3.7,'panel','#3a2a22',.03); k.blk(-2,-4.3,2,-3.7); k.at('till',0,-3.1,pi); k.sign('KNOB & FADER',0,2.6,-5.93,.55,0,'#2ad1ff'); k.light(0,2.5,-5.6,'#2ad1ff',40,2.6,.2)
    for q in(-1,1):
        for j in range(3):
            z=-4.2+j*2.9; k.rbox(q*5-.55,0,z-1.05,q*5+.55,.84,z+1.05,'panel','#1a1a20',.03); k.blk(q*5-.55,z-1.05,q*5+.55,z+1.05)
            for a in(-.5,.5): X,Z=q*5,z+a; k.rbox(X-.24,.84,Z-.2,X+.24,.94,Z+.2,'plain','#101014',.015); k.cyl(X-q*.05,.94,Z,.13,.018,'metal','#9a9ca4',20); k.cyl(X-q*.05,.958,Z,.05,.004,'glow',k.rng.choice(['#19d3e6','#ff2e63','#3cff7a']),14,e=.9); k.box(X+q*.1,.94,Z-.14,X+q*.2,1.02,Z+.14,'glow','#2ad1ff',2,e=.6)
            k.box(q*5.9-.1,1.5,z-1.1,q*5.9+.1,1.54,z+1.1,'panel','#6b4a34',2); [k.speaker(q*5.72,z-.7+i*.7,-q*pi/2,1,.34,.3) for i in range(0)]; [k.rbox(q*5.72-.15,1.54,z-.8+i*.7-.14,q*5.72+.15,2.0,z-.8+i*.7+.14,'plain','#0e0e12',.02) for i in range(3)]; k.strip((q*5.8,1.46,z-1),(q*5.8,1.46,z+1),'#2ad1ff',24,.015,'glow',1.6); k.at('demo',q*3.9,z,q*pi/2)
    for x in(-3,0,3):
        for z in(-3.4,0,3.2): k.light(x,3.2,z,'#ffe8d0',46,.4); k.cyl(x,3.25,z,.1,.05,'glow','#ffe8d0',12,e=1.8)
    for i in range(3): k.speaker(-1.6+i*1.6,.6,0,2,.7,.6) if i!=1 else k.table(0,.6,.5,.8,'#1a1a20','panel',False)
    return k
def academy():
    k=Kit('academyroom',-8,-8,8,7); k.c1,k.c2='#ffd28a','#2ad1ff'
    k.room('academy',-7,-7,7,5.4,3.4,('planks','#b58a5a'),('plaster','#e0d6c4'),('plaster','#f0ece2'),[('s',4.4,1.5)],trim='#6b4a34',base='#6b4a34',label='The Academy',wall2=('panel','#2a3a34','n'))
    k.at('spawn',4.4,4.2,pi); k.at('exit',4.4,5.2,0); k.at('teacher',-3.4,-5.6,.4); k.at('board',-1.6,-4.6,pi); k.sign('WEEK 1: STOP LOOKING AT YOUR PHONE',-.6,2.35,-6.93,.34,0,'#ffffff'); k.grid((-4.4,.9,-6.95),(7.6,0,0),(0,1.9,0),'plain','#1c2a26',1)
    k.rbox(3.2,0,-6.2,6.4,.95,-5.3,'panel','#2a2320',.03); k.blk(3.2,-6.2,6.4,-5.3); [ (k.rbox(a-.19,.95,-5.95,a+.19,1.05,-5.5,'plain','#141418',.015),k.cyl(a,1.05,-5.7,.13,.018,'metal','#8d8f96',24),k.cyl(a,1.068,-5.7,.05,.004,'glow','#19d3e6',16,e=.9)) for a in(4.3,5.3)]; k.rbox(4.52,.95,-5.95,5.08,1.06,-5.5,'plain','#101013',.015); k.at('demo',4.8,-4.7,pi)
    for r in range(2):
        for c in range(3): x,z=-4.6+c*2.7,-1.6+r*2.8; k.rbox(x-.8,.68,z-.35,x+.8,.74,z+.35,'panel','#c99a66',.02); [k.tube((x+a*.7,0,z+b*.28),(x+a*.7,.7,z+b*.28),.02,'metal','#3a3a40',5) for a in(-1,1) for b in(-1,1)]; k.rbox(x-.22,.42,z+.55,x+.22,.47,z+.95,'panel','#8a5a38',.02); k.blk(x-.8,z-.35,x+.8,z+.35); k.blk(x-.22,z+.55,x+.22,z+.95,pad=.1); k.at('seat',x,z+.75,pi,y=-.02)
    for i in range(3): z=-4.4+i*3.2; k.grid((-6.97,1.,z+1),(0,0,-2),(0,1.7,0),'glow','#cfe4f4',.8,.7); k.light(-6.6,1.9,z,'#dcecf8',90,.3,1.8,'e')
    for x in(-3.5,.5,4.4): k.light(x,3.3,-1,'#fff0dc',50,1.4); k.box(x-.6,3.32,-1.1,x+.6,3.38,-.9,'glow','#fff0dc',2,e=1.4)
    k.poster(6.97,1.7,-2,-pi/2); k.poster(6.97,1.7,-.9,-pi/2); k.poster(6.97,1.7,1.2,-pi/2); k.plant(6.3,3.6,2.) ; k.plant(-6.3,4.6,2.2); return k
YOURS=dict(home=home,drip=drip,gear=gear,academyroom=academy); V.update(YOURS)
