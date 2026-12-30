# the outdoor festivals: each one is a little world past the fence, not a stage on a car park
import sys,os; os.makedirs('out',exist_ok=True)
import specs; from specs import *
def ground(k,mat,c,x=90,z0=-150,z1=60,y=-.12): k.grid((-x,y,z1),(2*x,0,0),(0,0,z0-z1),mat,c,5,maxn=44)
def ridge(k,cs,z,y0,y1,w=200,n=40,seed=3,side=None):
    r=random.Random(seed)
    for j,c in enumerate(cs):
        P=[];N=[];I=[]; zz=z-j*-16
        for i in range(n+1): a=i/n; h=y0+(y1-y0)*(.45+.35*math.sin(a*9+seed+j*2)+.2*math.sin(a*23+j*5)+r.uniform(-.08,.08))*(1-.28*(len(cs)-1-j) if 0 else 1-.3*j); x=-w+2*w*a; P+=[(x,-1,zz),(x,max(2,h),zz-3)]; N+=[(0,.25,1)]*2
        for i in range(n): q=i*2; I+=[(q,q+2,q+3),(q,q+3,q+1)]
        k.add(P,N,I,'plain',c)
def wheel(k,x,z,R=11,cs=('#ff5ab0','#ffd166','#46c6e8'),yaw=0):
    j=len(k.P); y=R+2.2; n=20
    for s in(-.7,.7):
        for i in range(n):
            a,b=2*pi*i/n,2*pi*(i+1)/n; p=(x+math.cos(a)*R,y+math.sin(a)*R,z+s); k.tube(p,(x+math.cos(b)*R,y+math.sin(b)*R,z+s),.1,'plain','#f4f4f4',6); 
            if i%2==0: k.tube((x,y,z+s),p,.05,'plain','#ffffff',4); k.tube((x+math.cos(a)*R*.3,y+math.sin(a)*R*.3,z+s*1.05),(x+math.cos(a)*R*.97,y+math.sin(a)*R*.97,z+s*1.05),.07,'glow',cs[(i//2)%len(cs)],5,e=1.5)
    for i in range(0,n,2): a=2*pi*i/n; k.rbox(x+math.cos(a)*R-.7,y+math.sin(a)*R-1.7,z-.6,x+math.cos(a)*R+.7,y+math.sin(a)*R-.5,z+.6,'plain',cs[(i//2)%len(cs)],.15)
    for q in(-1,1): 
        for s in(-1.2,1.2): k.tube((x+q*R*.5,0,z+s),(x,y,z+s*.6),.22,'plain','#e8e8ec',8)
    if yaw: k.turn(j,(x,z),yaw)
def tower(k,x,z,h=15,r=3.2):   # a walk-in colour tower: bands of glass from red to violet
    cs=['#ff4a5a','#ff8a3d','#ffd23d','#6ae06a','#3dc8e8','#5a6bff','#b05aff']; n=len(cs)
    for i,c in enumerate(cs): y=.6+(h-1.2)*i/n; k.cyl(x,y,z,r,(h-1.2)/n-.12,'glow',c,20,cap='',e=.62); k.cyl(x,y-.12,z,r+.12,.12,'plain','#ffffff',20)
    k.cyl(x,h-.7,z,r+.2,.3,'plain','#ffffff',20); k.blk(x-r,z-r,x+r,z+r)
def orbs(k,a,b,n,y0,y1,cs):   # a chain of balloons that goes up and does not come down
    for i in range(n): t=i/(n-1); k.sphere(a[0]+(b[0]-a[0])*t+math.sin(t*7)*1.5,y0+(y1-y0)*math.sin(t*pi*.62),a[1]+(b[1]-a[1])*t,.42,'glow',cs[i%len(cs)],9,e=.75)
def sideart(k,x,z,cs,h=5.6):
    for i,c in enumerate(cs): k.tube((x+i*.55,0,z+i*.2),(x+i*.55+math.sin(i)*.4,h-i*.35,z+i*.2),.16,'plain',c,8); k.sphere(x+i*.55+math.sin(i)*.4,h-i*.35,z+i*.2,.42,'plain',c,10)
    k.blk(x-.4,z-.4,x+len(cs)*.55,z+1.4)
def camp(k,x0,x1,z,cs):
    x=x0
    while x<x1: c=k.rng.choice(cs); k.lathe(x,0,z+k.rng.uniform(-1.5,1.5),[(1.5,0),(1.25,.75),(.55,1.35),(.05,1.5)],'fabric',c,10); x+=k.rng.uniform(3.4,4.6)
def coachella():
    k=club(dict(id='coachella',name='Coachella',W=34,D=40,H=1.5,shape='open',floor=('leaf','#8aa05a'),wall=('fabric','#f4ede0'),acc='#ff7a3d',acc2='#ff5ab0',f='ledwall',lw=21,lh=7,ph=2,bz=4.8,stack=7,sx=13.2,n=300,vip=0,stageh=11.5,canopy='#f8f2e6',room='The polo field',hallsign='WELCOME TO THE DESERT',ewall=('fabric','#f4ede0'),efloor=('sand','#d8bf9a'),barm='planks',barc='#d8a87a',bart='#ffffff',barsign='$19 LEMONADE',sofa='#ff9a7a',desksign='WRISTBANDS'))
    ground(k,'leaf','#7d9450'); ridge(k,['#9a6a6e','#7a5668'],-120,16,42); ridge(k,['#a8787a'],-96,6,18,seed=8)
    for q in(-1,1):
        for i in range(8): k.tree(q*(18.6+(i%2)*1.6),-2-i*5.2,10.5+(i%3))
        for i in range(5): k.tree(q*(30+i*5),-44-i*4,12)
    wheel(k,-27,-52,12); tower(k,24.5,-21,15,3.4); tower(k,24.5,-21,15,3.4) if 0 else None
    orbs(k,(-16,-38),(20,-70),46,3,34,['#ff5ab0','#ffd166','#ff7a3d','#ffffff','#46c6e8']); camp(k,-34,-20,-14,['#46c6e8','#ff8fab','#ffd166','#ffffff']); camp(k,20,38,4,['#ff8fab','#ffd166','#7ad7ff'])
    sideart(k,-14.6,-9,['#ff4a6a','#ff8a3d','#ffd23d','#46c6e8']); flags(k,-16,16,-13,6.4,['#ff7a3d','#ff5ab0','#ffd166','#ffffff']); [k.tube((q*16,0,-13),(q*16,6.5,-13),.08,'panel','#c9a27a',6) for q in(-1,1)]
    k.sky=1; return k
def crssd():
    k=club(dict(id='crssd',name='CRSSD',W=30,D=34,H=1.3,shape='open',floor=('pavers','#d8d2c4'),wall=('leaf','#5a8a45'),acc='#2ad1ff',acc2='#ffb45e',f='',ph=1.4,bz=4.4,stack=6,sx=11.6,n=240,vip=0,stageh=9,canopy='#ffffff',room='Ocean View',hallsign='SAN DIEGO',ewall=('plaster','#f2ece0'),efloor=('pavers','#e0d8c8'),barc='#f4f1ea',bart='#ffffff',barsign='FISH TACOS, ALSO BEER',sofa='#46b6c8',desksign='WRISTBANDS'))
    ground(k,'leaf','#6f9a52',90,-52,60); k.grid((-150,-.3,-52),(300,0,0),(0,0,-150),'water','#2f86b0',8,maxn=40); ridge(k,['#6f8fa8'],-190,4,11,w=240)
    pool(k,5.5,-15,13.4,-4,'#5ad0e0'); 
    for i in range(6): x=6.4+i*1.25; [k.tube((x,.2,-9.5),(x+.02,1.5+.5*math.sin(i*1.3),-9.5),.045,'glow','#dff6ff',5,e=.5)]
    k.A['dance'][0]['r']=[-11,-26.5,13,-16.2]; k.A['dance']+=[dict(r=[-11,-15,4.4,-2],y=0,f=0,n=90)]
    # the old civic building with its little tower, and downtown behind it
    k.box(-46,0,-30,-22,13,-6,'plaster','#efe4cc',2.4,'b'); k.box(-38,13,-22,-30,24,-14,'plaster','#f4ead4',2,'b'); k.box(-36.5,24,-20.5,-31.5,27,-15.5,'plaster','#e8d8b8',2,'b')
    for i in range(7): 
        for j in range(3): k.box(-21.98,2+j*3.6,-28.6+i*3.2,-21.9,4.4+j*3.6,-27+i*3.2,'glow','#5a7a96',3,e=.3)
    r=random.Random(5)
    for i in range(13): x=26+r.uniform(0,58); z=-r.uniform(-8,46); w=r.uniform(5,9); k.box(x,0,z-w,x+w,r.uniform(24,62),z,'tower',r.choice(['#8aa0b4','#a8b8c4','#c9d2d8','#7a90a8']),6,'b')
    for q in(-1,1):
        for i in range(8): k.tree(q*(16.6+(i%2)),-2-i*4.4,9+(i%3)*.8)
    for x,z,s in((-30,-84,1),(10,-96,-1),(38,-80,1)): k.rbox(x-3,-.2,z-.9,x+3,.8,z+.9,'plain','#ffffff',.3); k.add([(x,1,z),(x+s*3.4,1.4,z),(x,9,z)],[(0,0,1)]*3,[(0,1,2),(0,2,1)],'fabric','#ffffff')
    flags(k,-14,14,-7,5,['#2ad1ff','#ffb45e','#ffffff']); [k.tube((q*14,0,-7),(q*14,5.1,-7),.06,'metal','#c9c9cc',6) for q in(-1,1)]; k.sky=1; return k
def daytrip():
    k=club(dict(id='daytrip',name='Day Trip',W=32,D=36,H=1.5,shape='open',floor=('concrete','#b8b2a6'),wall=('corr','#46b6c8'),acc='#ff6a3d',acc2='#ffd23d',f='ledwall',lw=17,lh=5.5,ph=1.7,bz=4.6,stack=6,sx=12.4,n=280,vip=0,stageh=9.5,canopy='#ff8a4a',room='The waterfront',hallsign='DAY TRIP',ewall=('corr','#ffb45e'),efloor=('concrete','#b8b2a6'),barm='corr',barc='#ff8a4a',bart='#ffffff',barsign='COLD',sofa='#ffd23d',desksign='WRISTBANDS'))
    ground(k,'concrete','#a8a298',90,-46,60); k.grid((-160,-.3,-46),(320,0,0),(0,0,-160),'water','#2a7a9a',8,maxn=40)
    # an old ocean liner tied up across the water: black hull, white decks, three red funnels
    z=-104; k.box(-62,-.4,z-9,40,8,z,'plain','#15171c',4,'b'); k.box(-62,8,z-9,40,9,z,'plain','#e8e4da',4,'b')
    for j,(a,b) in enumerate(((-50,30),(-45,25),(-38,18))): k.box(a,9+j*3,z-7.5+j,b,12+j*3,z-1.2-j,'plain','#f4f1ea',3,'b'); [k.box(a+1+i*2.6,10+j*3,z-1.2-j,a+2.4+i*2.6,11.2+j*3,z-1.1-j,'glow','#4a6a80',3,e=.4) for i in range(int((b-a-2)/2.6))]
    for x in(-28,-10,8): k.cyl(x,18,z-4.6,2.7,9.5,'plain','#d8432e',18); k.cyl(x,27.4,z-4.6,2.75,1.7,'plain','#15171c',18)
    k.add([(40,-.4,z),(40,8,z),(52,9,z-4.5),(40,-.4,z-9),(40,8,z-9)],[(0,0,1),(0,0,1),(1,0,0),(0,0,-1),(0,0,-1)],[(0,2,1),(3,4,2),(1,2,4),(0,3,2)],'plain','#15171c')
    for x in(46,66): # harbour cranes
        for dx in(-5,5):
            for dz in(-3,3): k.tube((x+dx,0,-84+dz),(x+dx*.8,26,-84+dz),.5,'plain','#e8e4da',6)
        k.box(x-6,25,-90,x+6,27,-60,'plain','#e8e4da',5); k.tube((x,38,-84),(x,27,-60),.3,'plain','#e8e4da',5); k.tube((x,26,-84),(x,38,-84),.4,'plain','#e8e4da',5)
    for q in(-1,1):
        for i,c in enumerate(('#ff6a3d','#2f8aa8','#ffd23d','#e8e4da','#c2402e')): zz=-3-i*6.6; k.box(q*18-1.25,0,zz-3,q*18+1.25,2.6,zz+3,'corr',c,1.2); (i%2==0) and k.box(q*18-1.25,2.65,zz-2.4,q*18+1.25,5.25,zz+3.6,'corr',('#2f8aa8','#ffd23d','#ff6a3d')[i//2],1.2)
        for i in range(5): k.tree(q*(21+(i%2)*2),-4-i*7,10.5)
    for i in range(7): x=-12+i*4; k.tube((x,0,-9.5),(x,5.8,-9.5),.05,'metal','#d8d8dc',5); k.add([(x,5.8,-9.5),(x+1.1,5.3,-9.5),(x,4.6,-9.5)],[(0,0,1)]*3,[(0,1,2),(0,2,1)],'fabric',('#ff6a3d','#ffd23d','#46b6c8')[i%3]); k.blk(x-.1,-9.6,x+.1,-9.4,pad=.1)
    lw=wheel(k,34,-34,9,('#ff6a3d','#ffd23d','#46b6c8')); k.sky=1; return k
def pumpkin(k,x,z,r,lit=1):
    for i in range(9): a=2*pi*i/9; k.sphere(x+math.cos(a)*r*.42,r*.74,z+math.sin(a)*r*.42,r*.66,'plain','#e0681c' if i%2 else '#d45a14',12,sq=1.12)
    k.tube((x,r*1.4,z),(x+r*.12,r*1.85,z),r*.1,'plain','#4a5a24',6); f=z+r*1.04
    if lit:
        for q in(-1,1): k.add([(x+q*r*.2,r*.86,f),(x+q*r*.56,r*.86,f-.06*r),(x+q*r*.38,r*1.2,f-.02*r)],[(0,0,1)]*3,[(0,1,2),(0,2,1)],'pulse','#ffd23d',2.4)
        pts=[(-.6,.58),(-.36,.4),(-.24,.52),(-.1,.36),(.08,.5),(.24,.36),(.38,.52),(.6,.58),(.34,.2),(0,.12),(-.34,.2)]; k.add([(x+a*r,b*r,f+.02*r-abs(a)*.12*r) for a,b in pts],[(0,0,1)]*11,[t for i in range(7) for t in((i,i+1,9),(i,9,i+1))]+[(0,9,10),(0,10,9),(7,8,9),(7,9,8)],'pulse','#ff9a2e',2.2); k.light(x,r*.7,f+.6,'#ff8a2e',60*r,r*.6)
    k.blk(x-r,z-r,x+r,z+r)
def escape():
    k=club(dict(id='escape',name='Escape',W=32,D=38,H=3,shape='open',floor=('asphalt','#5a5460'),wall=('planks','#3a2c40'),acc='#ff6a1c',acc2='#8a3dff',f='ledwall',lw=19,lh=6,ph=1.9,bz=4.8,stack=7,sx=12.6,n=290,vip=0,stageh=11,canopy='#1c1024',room='The grounds',hallsign='TURN BACK',ewall=('planks','#33243a'),efloor=('asphalt','#4a4450'),barm='planks',barc='#4a2c54',bart='#15101a',barsign='POISON (IT’S CIDER)',sofa='#4a1f5a',desksign='LAST WORDS?',hlight='#b06aff',hw=70))
    ground(k,'asphalt','#3a3640',90); ridge(k,['#1c1826','#14101c'],-120,14,34)
    pumpkin(k,-10.4,-9,1.5); pumpkin(k,12.4,-6,1.9); pumpkin(k,13,-20,1.4); pumpkin(k,-21.5,-24,5.2); pumpkin(k,22.5,-30,6.2)
    # a crooked mansion behind the fence, every window lit by somebody who shouldn't be home
    for x,w,h,t in((-32,9,13,5),(-23.5,6,18,8),(-41,8,10,5)):
        z=-46; k.box(x,0,z-8,x+w,h,z,'planks','#2c2036',2,'b'); k.lathe(x+w/2,h,z-4,[(w*.78,0),(w*.3,t*.6),(.05,t)],'plain','#17101e',4)
        for j in range(int(h/3.6)):
            for i in range(int(w/2.8)): k.box(x+.9+i*2.7,1.5+j*3.5,z,x+2.2+i*2.7,3.6+j*3.5,z+.06,'glow',k.rng.choice(['#8aff5a','#ffb03d','#b06aff']),3,e=k.rng.choice([.2,1.3,1.3]))
    for i in range(16): x=k.rng.choice((-1,1))*k.rng.uniform(17.4,23); z=-k.rng.uniform(2,18); j=len(k.P); k.rbox(x-.42,0,z-.09,x+.42,1.05+k.rng.uniform(0,.4),z+.09,'stone','#8a8694',.07); k.turn(j,(x,z),k.rng.uniform(-.5,.5))
    for i in range(7): # bare trees
        x=(-1)**i*(18.5+k.rng.uniform(0,4)); z=-4-i*5; k.tube((x,0,z),(x+.3,3.2,z),.2,'plain','#1c1418',7)
        for a in range(6): t=a*1.05; k.tube((x+.3,2.4+a*.2,z),(x+.3+math.cos(t)*1.9,4.4+a*.35,z+math.sin(t)*1.9),.07,'plain','#1c1418',5); k.tube((x+.3+math.cos(t)*1.9,4.4+a*.35,z+math.sin(t)*1.9),(x+.3+math.cos(t+.5)*2.6,5.6+a*.3,z+math.sin(t+.5)*2.6),.035,'plain','#1c1418',4)
    for i in range(9): x,z,y=k.rng.uniform(-13,13),-k.rng.uniform(4,24),k.rng.uniform(5.4,8); k.lathe(x,y-1.5,z,[(.62,0),(.42,.6),(.36,1.05),(.2,1.4),(.02,1.52)],'glow','#d8e4ff',10,e=.42); [k.sphere(x+q*.13,y-.32,z+.31,.055,'plain','#101014',6) for q in(-1,1)]
    for q in(-1,1): k.bulbs((q*14.6,5.4,-2),(q*13,6.2,-26),26,.7,'#ff8a2e',26); k.light(q*9,6,-14,'#8a3dff',120,3)
    wheel(k,33,-52,11,('#8a3dff','#ff6a1c','#5aff6a')); return k
F=dict(coachella=coachella,crssd=crssd,daytrip=daytrip,escape=escape); specs.V.update(F); specs.SKY.update(coachella=SET,crssd=DAY,daytrip=dict(SET,sun=((-.6,-.5,.5),(1,.82,.55),3.8,.04),sky=((.62,.62,.78),.85),paint=dict(top='#2f6ab0',mid='#9ac4dc',low='#ffd8a0',sun=[.6,.42,-.55],sunc='#ffe0a0',cloud=.6),x=1.05),escape=dict(NIGHT,paint=dict(NIGHT['paint'],top='#080312',mid='#1c0c30',low='#4a2040')))
if __name__=='__main__':
    import mk
    for i in sys.argv[1:] or F: mk.make(i,int(os.environ.get('SPP',96)))
