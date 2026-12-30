# somewhere better to live: a loft, then a villa. Same anchors as home, so the game treats them alike
import sys,os
import specs; from specs import *
def desk(k,x,z,w=3.6):
    k.rbox(x-w/2,0,z-.38,x+w/2,.88,z+.38,'panel','#1d1a1a',.03); k.blk(x-w/2,z-.38,x+w/2,z+.38); ty=.88
    for a in(-1.15,-.62,.62,1.15): k.rbox(x+a-.23,ty,z-.24,x+a+.23,ty+.11,z+.22,'plain','#141418',.015); k.cyl(x+a,ty+.11,z+.02,.16,.02,'metal','#8d8f96',26); k.cyl(x+a,ty+.13,z+.02,.06,.004,'glow','#19d3e6',16,e=.9); k.box(x+a-.18,ty+.11,z-.23,x+a+.18,ty+.2,z-.12,'glow','#2ad1ff',2,e=.6)
    k.rbox(x-.36,ty,z-.26,x+.36,ty+.12,z+.22,'plain','#101013',.015); [k.cyl(x-.28+i*.14,ty+.12,z-.18+j*.08,.014,.022,'metal','#c9c9d0',6) for i in range(5) for j in range(4)]
    k.speaker(x-w/2-.55,z-.05,.25,2,.5,.45); k.speaker(x+w/2+.55,z-.05,-.25,2,.5,.45); k.at('decks',x,z+.95,pi)
def shelves(k,x0,x1,z,n=4):
    for j in range(n):
        k.box(x0,.12+j*.42,z,x1,.16+j*.42,z+.4,'panel','#5a3f2c',2); x=x0+.05
        while x<x1-.05: w=k.rng.uniform(.012,.03); k.box(x,.16+j*.42,z+.02,x+w,.16+j*.42+.31,z+.34,'plain',k.rng.choice(['#c23b2e','#e8dcc0','#2f6fb0','#1c1c20','#d8a83a','#4a8a5a','#8a5cff','#f4f4f0']),4); x+=w+.004
    k.blk(x0,z,x1,z+.4); k.at('crate',(x0+x1)/2,z+1.05,pi)
def bed(k,x,z,c='#23304a'):
    k.rbox(x-1.1,.1,z-1.35,x+1.1,.42,z+1.35,'panel','#3a2c24',.03); k.rbox(x-1.05,.38,z-1.3,x+1.05,.66,z+1.3,'fabric','#efe9dd',.09)
    for q in(-1,1): k.rbox(x-.98,.62,z+q*.62-.45,x-.3,.8,z+q*.62+.45,'fabric','#ffffff',.09)
    k.rbox(x-.1,.64,z-1.35,x+1.1,.72,z+1.35,'fabric',c,.04); k.rbox(x-1.25,0,z-1.5,x-1.1,1.25,z+1.5,'fabric','#4a3f3a',.05); k.blk(x-1.25,z-1.5,x+1.1,z+1.5); k.at('bed',x+1.7,z,-pi/2)
def kitchen(k,x,z,c='#23262c'):
    k.rbox(x-.42,0,z-1.6,x+.42,.92,z+1.6,'panel',c,.03); k.box(x-.48,.92,z-1.66,x+.48,.98,z+1.66,'marble','#f0ece4',1); k.blk(x-.42,z-1.6,x+.42,z+1.6); [k.pendant(x,3.3 if 0 else 3.05,2.1,z+q,'#ffd9a0',34) for q in(-.8,.8)]; [k.stool(x-.85,z+q) for q in(-1,0,1)]; k.at('fridge',x-1.35,z+.3,pi/2)
def home2():
    k=Kit('home2',-10,-7.5,10,8.5); k.c1,k.c2='#ff8a4a','#2ad1ff'; H=5
    k.room('home',-9,-6,9,7,H,('planks','#8a6040'),('brick','#8a5040'),('concrete','#4a4a4e'),[('s',6.4,1.4)],base='#1c1c1e',trim='#1c1c1e',label='The loft',wall2=('concrete','#8a8a8c','e'))
    k.at('spawn',6.4,5.8,pi); k.at('exit',6.4,6.8,0)
    for i in range(3): # tall factory windows with the city outside
        x=-6.4+i*4.4; k.grid((x-1.7,1.,-5.97),(3.4,0,0),(0,3.2,0),'glow','#33507e',.6,.55); r=random.Random(i+4)
        for j in range(9): a=x-1.65+j*.37; h=r.uniform(.6,2.3); k.box(a,1.,-5.96,a+.33,1+h,-5.95,'plain','#0c1222',2); [k.box(a+.05+q*.12,1.15+t*.28,-5.945,a+.11+q*.12,1.26+t*.28,-5.94,'glow','#ffd28a',3,e=1.2) for q in(0,1) for t in range(int(h/.28)-1) if r.random()<.5]
        for t in range(5): k.box(x-1.7+t*.85-.03,.95,-5.95,x-1.7+t*.85+.03,4.25,-5.88,'metal','#15151a',3)
        for t in range(5): k.box(x-1.72,1+t*.8-.03,-5.95,x+1.72,1+t*.8+.03,-5.88,'metal','#15151a',3)
        k.light(x,2.6,-5.6,'#6a94d8',70,3,2.6,'s')
    for x in(-4.2,.2,4.6): k.box(x-.14,H-.42,-6,x+.14,H,7,'metal','#26262a',1.4,'t')
    desk(k,-2,-4.7,3.8); k.sign('LOUDER, POLITELY',-2,4.55,-5.9,.34,0,'#ff8a4a'); k.light(-2,3.4,-4.4,'#ff8a4a',44,2,.4); shelves(k,4.6,8.8,-5.9,5)
    bed(k,-7.6,3.4); k.grid((-8.98,1.2,5),(0,0,-3.2),(0,1.4,0),'plain','#2a2420',.8); k.lamp(-8.4,1.2,1.3,'#ffcf8a',34); k.cyl(-8.4,0,1.3,.22,1.08,'panel','#3a2a20',12)
    kitchen(k,7.4,-.6); k.rbox(8.3,0,-3,8.95,2.1,-2.1,'plain','#c9ced4',.04); k.sofa(-.2,5.,3.2,pi,'#7a3f2a'); k.sofa(-2.9,2.9,2.2,pi/2,'#7a3f2a'); k.table(-.2,3.,.62,.4,'#3a2a20','panel'); k.grid((-2.6,.012,4.4),(5.2,0,0),(0,0,-3.4),'fabric','#2a3a4a',.8)
    k.plant(3.4,6.3,2.8); k.plant(-8.4,-5.2,3); k.plant(8.4,3.6,2.2); [k.poster(8.97,2.1,2.2+i*1.1,-pi/2) for i in range(3)]; k.at('wall',7.7,3.3,pi/2); k.at('mirror',-4.6,6.2,0)
    for x in(-5,0,5): 
        for z in(-2,3): k.light(x,H-.5,z,'#ffd6a0',60,.6); k.cyl(x,H-.6,z,.12,.2,'metal','#17171a',12)
    k.at('seat',-.2,4.9,pi,y=0); return k
def home3():
    k=Kit('home3',-13,-9.5,13,16.5); k.c1,k.c2='#ff9a5a','#46c6e8'; H=3.7
    k.room('home',-11,-8,11,3,H,('marble','#e8e0d2'),('plaster','#f4ede0'),('planks','#a87a52'),[('s',-6.5,3,3),('s',0,3.6,3),('s',6.5,3,3),('e',-5.6,1.4)],base='#d8ccb8',trim='#3a322c',label='The villa',wall2=('stone','#c9b08c','n'))
    k.room('terrace',-12,3.25,12,15.5,3,('pavers','#e0d2ba'),None,None,[('n',-6.5,3),('n',0,3.6),('n',6.5,3)],walls='',label='The terrace')
    k.at('spawn',9.6,-5.6,-pi/2); k.at('exit',10.7,-5.6,pi/2)
    desk(k,-4,-6.9,4); k.sign('GOLDEN HOUR',-4,3.05,-7.9,.34,0,'#ff9a5a'); k.light(-4,2.9,-6.6,'#ff9a5a',44,2.4,.4); shelves(k,1.4,6.2,-7.95,5)
    bed(k,-9.3,-2.4,'#c9785a'); kitchen(k,8.2,-1.2,'#e8dcc6'); k.rbox(10.3,0,.6,10.95,2.1,1.5,'plain','#c9ced4',.04); k.sofa(1.4,1.7,3.4,pi,'#e8dcc6'); k.sofa(-1.9,-.6,2.4,pi/2,'#e8dcc6'); k.table(1.4,-.4,.7,.38,'#a87a52','panel'); k.grid((-1.4,.012,1.4),(5.6,0,0),(0,0,-3.6),'fabric','#d8b48c',.8)
    pool(k,-7.5,7.2,4.4,11.8,'#38c2d6','#efe6d4'); 
    for x in(6.4,8.4,10.4): k.rbox(x-.42,.22,8.4,x+.42,.36,10.6,'fabric','#ffffff',.05); k.rbox(x-.42,.3,8.3,x+.42,.95,8.55,'fabric','#ff9a5a',.05); k.blk(x-.42,8.3,x+.42,10.6)
    k.lathe(9,0,13,[(.9,.32),(.82,.4),(.6,.42),(.0,.36)],'stone','#5a5048',16); k.cyl(9,0,13,.9,.34,'stone','#8a7a68',16); k.sphere(9,.62,13,.34,'glow','#ff8a2e',10,e=1.6,sq=1.4); k.light(9,1.1,13,'#ff9a3d',60,.6); k.blk(8.1,12.1,9.9,13.9)
    k.rail(-12,15.4,12,15.4,1.05,'#d8d2c4',True); [k.rail(q*11.95,3.4,q*11.95,15.4,1.05,'#d8d2c4',True) for q in(-1,1)]; 
    for x,z in((-11,5),(11,5),(-11,13.6),(5.6,14.4)): k.tree(x,z,6.6)
    for q in(4.2,): k.bulbs((-11,3.6,5),(11,3.6,5),20,.4,'#ffd08a',36)
    k.grid((-150,-6,240),(300,0,0),(0,0,-225),'sand','#b08a62',14,maxn=24); r=random.Random(3)
    for i in range(170): x,z=r.uniform(-130,130),r.uniform(34,200); k.box(x-.35,-5.9,z-.35,x+.35,-5.2,z+.35,'glow',r.choice(['#ffd28a','#ffb45e','#ffffff']),3,e=1.4)
    for i,c in enumerate(('#6a4a5a','#4a3448')):
        P=[];I=[]; n=36
        for a in range(n+1): x=150-300*a/n; h=10+12*abs(math.sin(a*.7+i))+6*math.sin(a*1.9); P+=[(x,-6,190+i*26),(x,h+i*9,193+i*26)]
        for a in range(n): q=a*2; I+=[(q,q+2,q+3),(q,q+3,q+1)]
        k.add(P,[(0,.2,-1)]*len(P),I,'plain',c)
    k.plant(-10.3,-7.2,2.6); k.plant(7.6,-7.2,2.6); [k.poster(-10.97,1.9,.4+i*1.0,pi/2) for i in range(2)]; k.at('wall',-9.7,1.2,-pi/2); k.at('mirror',-7.2,-7.,pi); k.at('seat',1.4,1.6,pi,y=0)
    for x in(-8,-2,4,9): 
        for z in(-5.4,-.4): k.light(x,H-.3,z,'#ffdcb0',50,.6); k.cyl(x,H-.06,z,.13,.05,'glow','#ffe2b8',12,e=1.4)
    k.sky=1; return k
V_=dict(home2=home2,home3=home3); specs.V.update(V_); specs.SKY.update(home3=SET)
if not isinstance(specs.YOURS,dict): specs.YOURS=list(specs.YOURS)+['home2','home3']
if __name__=='__main__':
    import mk
    for i in sys.argv[1:] or V_: mk.make(i,int(os.environ.get('SPP',96)))
