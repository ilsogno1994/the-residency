# real.py: rooms rebuilt around what is actually inside the real places. Loaded by mk.py after specs.py and replaces the older versions
from specs import *
# ---------- parts
def tier(k,x0,z0,x1,z1,y,c='#1b1a1f',edge='#ffffff',mat='panel',seats=0,yaw=0,sofa='#5a1f2a',rail=None):
    """a raised step of floor you can walk up onto (keep one step at .36 or less)"""
    k.box(x0,0,z0,x1,y,z1,mat,c,.9,'b'); k.walk(x0+.1,z0+.1,x1-.1,z1-.1,y)
    for a,b in(((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0))): k.strip((a[0],y-.03,a[1]),(b[0],y-.03,b[1]),edge,0,.014)
    o=k.y; k.y=y; L=(x1-x0) if yaw in(0,pi) else (z1-z0)
    for i in range(seats):
        t=(i+.5)/seats
        if yaw==0: x,z=x0+L*t,z0+.6
        elif yaw==pi: x,z=x0+L*t,z1-.6
        elif yaw>0: x,z=x0+.6,z0+L*t
        else: x,z=x1-.6,z0+L*t
        k.sofa(x,z,min(2.4,L/seats-.5),yaw,sofa); tx,tz=x+math.sin(yaw)*1.15,z+math.cos(yaw)*1.15; k.table(tx,tz,.3,.44); k.at('vip',tx+math.sin(yaw)*.7,tz+math.cos(yaw)*.7,yaw+pi)
    k.y=o
def ring(k,x,y,z,r,c,mat='metal',t=.05,n=28,lit=None):
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n; p=lambda q,rr:(x+math.cos(q)*rr,y,z+math.sin(q)*rr); k.tube(p(a,r),p(b,r),t,mat,c,6)
        if mat=='metal': k.tube((*p(a,r-.28)[:1],y+.0,p(a,r-.28)[2]),p(b,r-.28),t*.7,mat,c,5); i%2==0 and k.tube(p(a,r),p(a,r-.28),t*.5,mat,c,4)
        if lit: k.tube((p(a,r)[0],y-.07,p(a,r)[2]),(p(b,r)[0],y-.07,p(b,r)[2]),.025,'pulse',lit,5,1.6)
def ringrig(k,x,z,r,y,top,c,n=8,ball=.5):
    ring(k,x,y,z,r,'#4a4d54',lit=c)
    for i in range(4): a=pi/4+i*pi/2; k.tube((x+math.cos(a)*r,y,z+math.sin(a)*r),(x+math.cos(a)*r*.7,top,z+math.sin(a)*r*.7),.012,'metal','#333',3)
    for i in range(n): a=2*pi*i/n+.2; k.mover(x+math.cos(a)*(r-.14),y-.05,z+math.sin(a)*(r-.14),i%3)
    if ball: k.ball(x,y-.25,z,ball,top)
def jungle(k,x0,x1,z0,z1,y,n,dens=1.):
    """a planted ceiling: leaves hanging down in rows"""
    for i in range(n):
        x,z=k.rng.uniform(x0,x1),k.rng.uniform(z0,z1); q=i%3
        if q==0: k.fronds(x,y-.1,z,k.rng.uniform(1.,1.6),8,k.rng.uniform(0,6),.13,1.5)
        elif q==1: k.bush(x,y-.25,z,k.rng.uniform(.5,.85),n=14)
        else:
            h=k.rng.uniform(.8,2.); k.tube((x,y,z),(x+.06,y-h,z),.012,'leaf','#3f6b33',4)
            for j in range(5): k.bush(x+.03,y-h*(j+1)/5,z,.13,n=4)
def shark(k,x,y,z,s=1.,top=None):
    """a shark covered in mirror, hung over the floor"""
    k.lathe(0,0,0,[(.02,-2.1),(.3,-1.7),(.5,-.9),(.56,0),(.44,.9),(.22,1.7),(.1,2.2)],'metal','#e8ecf2',14); P,N=k.P[-1],k.N[-1]; a=P.copy(); P[:,0]=a[:,1]*s+x; P[:,1]=a[:,0]*s+y; P[:,2]=a[:,2]*.8*s+z; a=N.copy(); N[:,0]=a[:,1]; N[:,1]=a[:,0]
    f=lambda pts:k.add([(x+p[0]*s,y+p[1]*s,z+p[2]*s) for p in pts],[(0,.3,1)]*len(pts),[(0,1,2),(0,2,1)],'metal','#dfe6ee')
    f([(-.5,.45,0),(.45,.5,0),(.5,1.25,0)]); f([(1.9,.05,0),(2.3,0,0),(2.95,1.05,0)]); f([(1.9,-.05,0),(2.3,0,0),(2.75,-.7,0)])
    for q in(-1,1): f([(-.75,-.2,q*.35),(.1,-.25,q*.35),(.35,-.55,q*1.35)])
    for q in(-1,1): k.sphere(x-1.55*s,y+.1*s,z+q*.27*s,.05*s,'plain','#0a0a0c',8)
    top and [k.tube((x+q*s,y+.4*s,z),(x+q*s,top,z),.01,'plain','#222',3) for q in(-.8,.8)]; k.at('ball',x,z,0,y=y,rad=.7*s)
def bays(k,W,D,H,nb,rise,mat,c,rib=None):
    """barrel vaults running the length of the room"""
    w=W/nb; n=10; y0=H-rise
    for b in range(nb):
        cx=-W/2+w*(b+.5); P=[(cx+math.cos(pi-pi*i/n)*w/2,y0+math.sin(pi*i/n)*rise*.97) for i in range(n+1)]
        for p,q in zip(P,P[1:]): k.grid((p[0],p[1],-D),(q[0]-p[0],q[1]-p[1],0),(0,0,D),mat,c,.6)
        if rib:
            for z in [-D*t for t in(.02,.26,.5,.74,.98)]:
                for p,q in zip(P,P[1:]): k.tube((p[0],p[1],z),(q[0],q[1],z),.09,mat,rib,5)
def battens(k,x0,x1,z0,z1,y,nx,nz,L,c1,c2,drop=0.):
    """rows of pixel bars under the ceiling"""
    for j in range(nz):
        z=z0+(z1-z0)*(j+.5)/nz
        for i in range(nx): x=x0+(x1-x0)*(i+.5)/nx; yy=y-drop*((i+j)%2); k.box(x-L/2,yy-.05,z-.04,x+L/2,yy,z+.04,'plain','#0b0b0d',4); k.box(x-L/2+.02,yy-.065,z-.025,x+L/2-.02,yy-.05,z+.025,'led',c1 if (i+j)%2 else c2,2,'t',1.)
def kin(k,x0,x1,z0,z1,y,nx,nz):
    for j in range(nz):
        for i in range(nx): k.at('kin',x0+(x1-x0)*(i+.5)/nx,z0+(z1-z0)*(j+.5)/nz,0,y=y)
def glassbooth(k,ph,w=4.4):
    x,_,z=k.boothp; y=ph; k.box(x-w/2,y+.1,z+1.18,x+w/2,y+1.12,z+1.22,'glass','#bfe8f0',2); k.strip((x-w/2,y+.08,z+1.2),(x+w/2,y+.08,z+1.2),k.c1,10,.02); k.strip((x-w/2,y+1.13,z+1.2),(x+w/2,y+1.13,z+1.2),k.c2,0,.012)
def dark(k,ids=()): return k
# ---------- Miami
def space():
    W,D,H=23,31,7.2
    k=club(dict(id='space',name='Club Space Terrace',W=W,D=D,H=H,floor=('concrete','#6c6c70'),wall=('panel','#2a2320'),ceil=None,wall2=('corr','#33373d','n'),acc='#ff8fab',acc2='#ffb35c',f='truss',ph=1.0,bz=3.6,bw=4.2,stack=4,sx=7.4,n=300,nx=4,nz=2,rigy=5.9,terrace=(12,'The Ground','room'),wall2b=('plain','#0d0d10'),floor2=('concrete','#3a3a3e'),room='The Terrace',hallsign='THE TERRACE',barc='#3a2a20',bart='#1a1512',sofa='#3a2a24',trim='#141214',amb=26))
    # clear roof on a steel frame, and under it the garden
    for i in range(8): x=-W/2+W*i/8; k.grid((x+.05,H+.5,0),(W/8-.1,0,0),(0,0,-D),'glass','#a8c8d4',2.5)
    for i in range(9): x=-W/2+W*i/8; k.box(x-.05,H+.38,-D,x+.05,H+.56,0,'metal','#22252a',3)
    for i in range(11): z=-D*i/10; k.box(-W/2,H+.2,z-.06,W/2,H+.4,z+.06,'metal','#22252a',3); i%2==1 and k.truss(-W/2,z,W/2,z,H-.35,.34,'#3a3d44')
    jungle(k,-W/2+1,W/2-1,-D+2,-1,H-.3,120)
    for i in range(5):
        for q in(-1,1): k.light(q*5.4,4.6,-3.4-i*6,k.c2 if (i+(q>0))%2 else k.c1,170,1.4,1.4,'up'); k.light(q*(W/2-.5),.4,-3.4-i*6,k.c1 if (i+(q>0))%2 else k.c2,110,.4,.4,'up'); k.cyl(q*(W/2-.5),0,-3.4-i*6,.12,.3,'plain','#111',10)
    for q in(-1,1):
        for i in range(8): z=-2-i*3.6; k.bush(q*(W/2-.35),3.4+k.rng.uniform(-.4,1.6),z,.7,n=20); k.fronds(q*(W/2-.3),4.4,z+1.2,1.3,7,0,.13,1.3)
        for i in range(6): z=-4-i*4.2; k.strip((q*(W/2-.08),.5,z),(q*(W/2-.08),3.1,z),k.c1 if i%2 else k.c2,16,.03)
    ringrig(k,0,-10.2,3.1,5.7,H,k.c1,9,.62); ringrig(k,0,-19.6,3.1,5.7,H,k.c2,9,.62)
    glassbooth(k,1.0,5.0)
    for i in range(9): x=-4.8+i*1.2; k.strip((x,1.6,-D+.1),(x,5.4,-D+.1),k.c2 if i%2 else k.c1,14,.03)
    for x in(-10.3,10.3,-9.6,9.6): k.plant(x,-D+1.6,3.2,'palm','#3a322c')
    k.ball((W/2+6.2),2.7,-22,.22,3.6) if 0 else None; return k
def factorytown():
    W,D=28,34
    k=club(dict(id='factorytown',name='Factory Town',W=W,D=D,H=3.4,shape='open',floor=('concrete','#726c62'),wall=('brick','#8a5040'),acc='#ffb45e',acc2='#ff3d9a',f='ledwall',lw=13,lh=4.6,ph=1.3,bz=4,stack=6,sx=10.4,n=300,stageh=8.2,room='Infinity Room',hallsign='FACTORY TOWN',barm='corr',barc='#8a5040',terrace=(11,'The Chain Room','room'),wall2b=('corr','#3a3430')))
    # the factory with its roof taken off: steel columns, beams, a few purlins that stayed
    for i in range(6):
        z=-2.4-i*5.6
        for x in(-9.2,9.2): k.box(x-.2,0,z-.05,x+.2,9.2,z+.05,'metal','#5a4034',2); k.box(x-.06,0,z-.2,x+.06,9.2,z+.2,'metal','#5a4034',2); k.blk(x-.2,z-.2,x+.2,z+.2,True,.1); k.light(x,.5,z+.3,k.c1 if i%2 else k.c2,110,.3,.3,'up')
        k.box(-9.2,8.8,z-.09,9.2,9.25,z+.09,'metal','#4a352c',2); k.tube((-9.2,7.2,z),(-7.2,8.8,z),.06,'metal','#4a352c',5); k.tube((9.2,7.2,z),(7.2,8.8,z),.06,'metal','#4a352c',5)
    for x in(-9.2,-4.6,0,4.6,9.2): k.box(x-.06,9.25,-30.4,x+.06,9.45,-2.4,'metal','#4a352c',3)
    for i in range(5): k.mover(-7+i*3.5,8.8,-8,i%3); k.mover(-7+i*3.5,8.8,-19.2,(i+1)%3)
    for i in range(14): x,z=12.9+k.rng.uniform(1,8),-k.rng.uniform(5,30); k.tube((x,3.5,z),(x,k.rng.uniform(2.2,2.8),z),.018,'metal','#8a8d94',4)
    for q in(-1,1):
        for i,c in enumerate(('#c9a23a','#2f5f8a','#a8432e')): z=-7-i*8; k.box(q*15.6-1.2,0,z-3,q*15.6+1.2,2.6,z+3,'corr',c,1) if q<0 else None
        for i in range(4): k.tree(q*(17.5),-4-i*8,8)
    return k
# ---------- Ibiza
def dc10():
    W,D,H=17,21,3.5
    k=club(dict(id='dc10',name='DC-10',W=W,D=D,H=H,floor=('planks','#6b4a38'),wall=('plaster','#b8324e'),ceil=('planks','#2c1a18'),acc='#ff2e2e',acc2='#ff7a4a',f='beams,bulbs',beamc='#1e1210',ph=.35,bz=2.8,stack=3,sx=5.6,n=230,nz=2,nx=4,norig=0,rigy=3.15,room='The Terrace',terrace=(14,'The Garden','out'),vip=0,ewall=('plaster','#f4ece0'),efloor=('tile','#b8684a'),hallsign='SALINAS ROAD',sofa='#8a2f22',barc='#7a2a30',bart='#e8dcc8',amb=30,n2=60))
    for i in range(9): # daylight finds the gaps in the roof
        x=-W/2+1+i*1.9; k.box(x,H-.03,-15,x+.1,H-.01,-3,'glow','#ffd9b0',2,e=.5)
    for z in(-5,-9.5,-14,-18):
        for q in(-1,1): k.box(q*(W/2)-.14,0,z-.18,q*(W/2)+.14,H,z+.18,'plaster','#c23a56',1)
    gx0,gx1=W/2+.25,W/2+14; z0=-D+.4; mx=(gx0+gx1)/2-1 # the garden: whitewash, a low booth, cane shade
    k.box(mx-1.9,0,z0+.3,mx+1.9,.3,z0+2.,'plaster','#f4ece0',1,'b'); k.rbox(mx-1.5,.3,z0+1.5,mx+1.5,1.3,z0+2.1,'plaster','#f4ece0',.05); [k.rbox(mx+a-.19,1.3,z0+1.55,mx+a+.19,1.4,z0+2.,'plain','#141418',.015) for a in(-.45,0,.45)]; k.blk(mx-1.9,z0+.2,mx+1.9,z0+2.2)
    for q in(-1,1): k.speaker(mx+q*2.9,z0+.9,0,3,.8,.7); k.tube((mx+q*3.6,0,z0+4.6),(mx+q*3.6,3.3,z0+4.6),.06,'panel','#6b4a34',6)
    for i in range(26): z=z0+.2+i*.18; k.tube((mx-3.8,3.3,z),(mx+3.8,3.3,z),.05,'panel',k.rng.choice(['#c9a46a','#b8935a','#d8b47a']),5)
    for x,z in((gx1-.9,-9),(gx0+.9,-12),(gx1-.9,-15)): k.plant(x,z,3,'palm','#f0e4d0')
    return k
def amnesia():
    W,D=25,31
    k=club(dict(id='amnesia',name='Amnesia',W=W,D=D,H=5.6,shape='vault',rise=6.4,rib='#eef2f6',floor=('concrete','#6e7076'),wall=('plaster','#e6eaee'),ceil=('glass','#a8c8d8'),acc='#8a5cff',acc2='#2ad1ff',f='truss',ph=1.1,bz=3.6,bw=4.2,stack=5,sx=8.2,n=320,nx=6,nz=3,rigy=7.,up=dict(l='VIP gallery',y=3.3),room='La Terraza',terrace=(12,'Main Room','room'),wall2b=('plain','#101014'),hallsign='AMNESIA',ewall=('plaster','#f2ede4'),sofa='#e8e4da'))
    for z in range(1,10): # the glazing bars of the roof
        zz=-D*z/10; n=14
        for i in range(n): a0,a1=pi*i/n,pi*(i+1)/n; P=lambda a:(math.cos(a)*(W/2-.06),5.6+math.sin(a)*6.34); A,B=P(a0),P(a1); k.tube((A[0],A[1],zz),(B[0],B[1],zz),.035,'plain','#dfe6ec',4)
    for i in range(1,14): a=pi*i/14; k.tube((math.cos(a)*(W/2-.06),5.6+math.sin(a)*6.34,0),(math.cos(a)*(W/2-.06),5.6+math.sin(a)*6.34,-D),.03,'plain','#dfe6ec',4)
    for i in range(9): # palms and beds down the sunny side, and hanging from the gallery
        z=-2.4-i*3.2; x=W/2-.8
        if abs(z+D*.42)>2: k.rbox(x-.35,0,z-.6,x+.35,.5,z+.6,'plaster','#f4f0e8',.06); k.bush(x,.9,z,.6,n=22); i%2==0 and k.fronds(x,3.4,z,1.9,12); i%2==0 and k.tube((x,.5,z),(x,3.4,z),.08,'panel','#8a7154',7); k.blk(x-.35,z-.6,x+.35,z+.6)
        k.bush(-W/2+4.7,3.2,z,.5,n=16)
    for q in(-1,1): # the ice cannons over the floor
        for z in(-9,-17): k.cyl(q*5.4,6.2,z,.22,.8,'metal','#c9ced6',14,.34)
    return k
def pacha():
    W,D,H=24,27,6.6
    k=club(dict(id='pacha',name='Pacha',W=W,D=D,H=H,floor=('planks','#5a4438'),wall=('plaster','#f2ede4'),ceil=('plaster','#1c1416'),acc='#ff1f3d',acc2='#ffc46a',f='arches',ph=.6,bz=10.5,bw=3.4,bfront=('plaster','#f2ede4'),stack=3,sx=9.6,n=250,nx=4,nz=2,rigy=6.2,up=dict(l='The balcony',y=3.3,floor=('planks','#6b5444')),terrace=(11,'The rooftop','out'),room='Main room',ewall=('plaster','#f6f1e8'),hallsign='PACHA',barc='#e8dcc8',bart='#8a1420',sofa='#a5182a',vip=0,trim='#8a1420'))
    bz=-D+10.5 # the booth stands in the middle of the floor, under a honeycomb and one very large mirror ball
    for i in range(-3,4):
        for j in range(-2,3):
            x=i*1.56; z=bz+.6+j*1.8+(i%2)*.9
            if math.hypot(x,(z-bz-.6))>4.6: continue
            pts=[(x+math.cos(pi/3*a)*.98,z+math.sin(pi/3*a)*.98) for a in range(7)]
            for a,b in zip(pts,pts[1:]): k.tube((a[0],4.7,a[1]),(b[0],4.7,b[1]),.045,'metal','#3a3236',5); k.tube((a[0],4.64,a[1]),(b[0],4.64,b[1]),.018,'pulse',k.c1 if (i+j)%2 else k.c2,4,1.5)
    k.ball(0,H-1.05,bz+.6,.95,H); r=k.A['dance'][0]['r']; x0,x1=r[0],W/2-1.4; r[2]=x1
    k.A['dance']+=[dict(r=[x0,-D+1.6,x1,bz-2.1],y=0,f=0,n=80),dict(r=[x0,bz-2,-3.6,bz+2.4],y=0,f=0,n=34),dict(r=[3.4,bz-2,x1,bz+2.4],y=0,f=0,n=40)]
    tier(k,W/2-3.2,-D+.1,W/2-.1,-D+8.6,.36,'#e8dcc8','#ff1f3d','plaster',2,-pi/2,'#a5182a')
    for z in(-3,-7,-16.5,-20.5,-24): # curved limewash, no straight lines
        q=1; x=W/2; k.lathe(x,0,z,[(.5,0),(.42,1.2),(.5,2.6),(.9,3.4),(1.3,3.9)],'plaster','#f2ede4',18); k.blk(x-.5,z-.4,x,z+.4)
    for q in(-1,1):
        for z in(-2.6,-D+2.6): k.speaker(q*6.4,z,pi if z>-5 else 0,3,.9,.8)
    return k
def unvrs():
    W,D,H=32,37,14
    k=club(dict(id='unvrs',name='[UNVRS]',W=W,D=D,H=H,floor=('concrete','#3c3f47'),wall=('concrete','#8f8c88'),ceil=('plaster','#121419'),acc='#6a7cff',acc2='#ff5ad8',f='ribs,truss,ledwall',lw=20,lh=7.5,ph=1.5,bz=4,bw=4.6,stack=7,sx=12.2,n=340,nx=6,nz=3,rigy=10.5,up=dict(l='Sky deck',y=4.2),vip=0,terrace=(15,'The dome terrace','out'),room='The hyperclub',hallsign='[UNVRS]',ewall=('plaster','#f0eae0'),efloor=('stone','#cfc4b2'),ew=6,n2=50))
    for q in(-1,1): # sculpted concrete fins with LED poured into the joints
        for i in range(5): z=-D+3+i*1.5; x=q*(11+i*.95); k.box(x-.28,0,z-.6,x+.28,11.5-i*1.1,z+.6,'concrete','#a5a29c',1.2); k.box(x-.3,1,z+.6,x+.3,11-i*1.1,z+.64,'led',k.c1 if i%2 else k.c2,2,e=.9); k.blk(x-.3,z-.6,x+.3,z+.6,True)
    for i,r in enumerate((7.2,5.2,3.2)): ring(k,0,H-1.6-i*.9,-D*.48,r,k.c1 if i%2 else k.c2,'pulse',.07,40); k.light(0,H-2-i,-D*.48,k.c1 if i%2 else k.c2,160,r,r)
    tier(k,W/2-4.4,-D+12,W/2-.1,-D*.42-2,.36,'#2a2c34','#6a7cff','concrete',2,-pi/2,'#3a3e58'); tier(k,W/2-4.4,-D*.42+2,W/2-.1,-1.2,.36,'#2a2c34','#ff5ad8','concrete',3,-pi/2,'#3a3e58'); k.A['dance'][0]['r'][2]=W/2-4.8
    x,z=W/2+7.4,-D*.5; R=6.2 # the old glass dome, out on the terrace
    k.lathe(x,2.2,z,[(R,0),(R*.95,R*.3),(R*.8,R*.58),(R*.5,R*.8),(.02,R*.9)],'glass','#bfe0ea',24)
    for i in range(12): a=2*pi*i/12; pr=[(R,0),(R*.95,R*.3),(R*.8,R*.58),(R*.5,R*.8),(.02,R*.9)]; [k.tube((x+math.cos(a)*p[0],2.2+p[1],z+math.sin(a)*p[0]),(x+math.cos(a)*q[0],2.2+q[1],z+math.sin(a)*q[0]),.05,'plain','#f4f4f4',5) for p,q in zip(pr,pr[1:])]
    for rr,yy in((R*.95,R*.3),(R*.8,R*.58),(R*.5,R*.8)): ring(k,x,2.2+yy,z,rr,'#f4f4f4','plain',.04,24)
    for q in((W/2+1.4,-5),(W/2+13.6,-6),(W/2+1.4,-30)): k.tree(q[0],q[1],6)
    kin(k,-7,7,-D+9,-6,8.6,8,7); return k
def hi():
    W,D,H=28,32,9.5
    k=club(dict(id='hi',name='Hï Ibiza',W=W,D=D,H=H,floor=('concrete','#3c3e45'),wall=('panel','#15161c'),ceil=('plaster','#08090d'),acc='#2affd6',acc2='#ff5ab0',f='truss,ledwall',lw=21,lh=6.4,ph=1.3,bz=3.8,bw=4.4,stack=6,sx=11.4,n=320,nx=6,nz=3,rigy=7.8,vip=0,up=dict(l='VIP ring',y=3.8),terrace=(12,'Club Room','room'),wall2b=('panel','#1a1a20'),room='The Theatre',hallsign='HÏ',wcc='#1f5a5a',sofa='#2c3040'))
    # an amphitheatre: the floor in the middle, two steps of terrace wrapped around it
    for za,zb in((-D+5.5,-D*.42-1.9),(-D*.42+1.9,-.4)):
        tier(k,W/2-5.2,za,W/2-2.7,zb,.36,'#1e2028','#2affd6'); n=max(1,int((zb-za)/3.2)); tier(k,W/2-2.7,za,W/2-.1,zb,.72,'#23252e','#ff5ab0','panel',n,-pi/2,'#2c3040')
    k.A['dance'][0]['r'][2]=W/2-5.6
    n=70 # the twist of light that runs the length of the ceiling
    for s in(0,pi):
        P=[(math.cos(s+i*.22)*3.4,H-1.5+math.sin(s+i*.22)*.75,-2-i*(D-7)/n) for i in range(n+1)]
        for i,(a,b) in enumerate(zip(P,P[1:])): k.tube(a,b,.07,'pulse',k.c1 if s else k.c2,5,1.7); s==0 and i%3==0 and k.tube(a,(-a[0],2*(H-1.5)-a[1],a[2]),.03,'pulse','#ffffff',4,.8)
    for z in(-8,-16,-24): k.light(0,H-2,z,k.c1 if z==-16 else k.c2,120,3,3)
    return k
def chinois():
    W,D,H=19,23,6.6
    k=club(dict(id='chinois',name='Chinois',W=W,D=D,H=H,floor=('marble','#2c2226'),wall=('fabric','#7a1420'),ceil=('plaster','#16090c'),acc='#ff2e4a',acc2='#ffc46a',f='columns,lanterns',col=('metal','#d8a84a'),colx=6.,ph=.7,bz=3,stack=4,n=200,sofa='#8a1f2a',up=dict(l='Salon balcony',y=3.2),room='Main floor',hallsign='CHINOIS',barc='#5a1018',bart='#1c1012',trim='#d8a84a',ewall=('fabric','#6b1220'),nx=4,nz=2))
    for x in(-6.,6.): # sculpted gold columns
        for z in [-D*t for t in(.24,.5,.76)]:
            k.lathe(x,0,z,[(.62,0),(.62,.25),(.44,.45),(.4,2.2),(.4,H-1.5),(.55,H-.9),(.95,H-.3),(1.1,H)],'metal','#e0b050',18); [k.tube((x+math.cos(a)*.45,.5,z+math.sin(a)*.45),(x+math.cos(a+1.4)*.45,H-1.3,z+math.sin(a+1.4)*.45),.05,'metal','#f0c868',5) for a in(0,2.1,4.2)]
    y=4.5; e=.1 # one screen that goes all the way around
    k.grid((-W/2+e,y,-D+e),(W-2*e,0,0),(0,1.5,0),'led',k.c1,.6,.8); k.grid((W/2-e,y,-D+e),(0,0,D-2*e),(0,1.5,0),'led',k.c1,.6,.8); k.grid((W/2-e,y,-e),(-(W-2*e),0,0),(0,1.5,0),'led',k.c1,.6,.8)
    for yy in(y-.06,y+1.54): k.strip((-W/2+e,yy,-D+e*1.4),(W/2-e,yy,-D+e*1.4),k.c2,0,.03,'glow',1.2); k.strip((W/2-e*1.4,yy,-D+e),(W/2-e*1.4,yy,-e),k.c2,0,.03,'glow',1.2)
    k.light(0,5.2,-D+1,k.c1,90,W*.6,.3); k.light(W/2-1,5.2,-D/2,k.c1,90,.3,D*.6)
    for i in range(7): x=-W/2+1.2+i*2.7; k.lathe(x,0,-D+.14,[(.5,0),(.34,.6),(.5,1.4),(.34,2.4),(.5,3.4),(.34,4.3)],'fabric','#9a1a2a',10)
    return k
def f528():
    W,D=27,29
    k=club(dict(id='f528',name='528 Ibiza',W=W,D=D,H=3.2,shape='open',floor=('sand','#c9a27a'),wall=('stone','#b8a184'),acc='#ff9a3d',acc2='#7ad7ff',f='',ph=1.1,bz=3.8,stack=5,sx=8.8,n=260,vip=0,canopy='#c9a27a',stageh=6.4,room='The amphitheatre',barc='#8a6a48',barm='planks',ewall=('stone','#d8c4a0'),efloor=('stone','#c9a582'),hallsign='528',sofa='#c9834f'))
    for i in range(3): tier(k,W/2-4.6+i*1.45,-D+5,W/2-.2,-5.4,.36*(i+1),'#c4ad8c','#ffb45e','stone') # stone terraces up the hillside
    k.A['dance'][0]['r'][2]=W/2-5; k.A['dance'].append(dict(r=[W/2-4.4,-D+5.6,W/2-.6,-6],y=0,f=0,n=34))
    for x,z in((-15,-4),(-15,-14),(-15,-24),(15.4,-3),(16,-11),(16,-19),(16,-27),(-8,-32),(6,-32)): k.tree(x,z,7.5,'pine')
    for i in range(6): k.bulbs((-W/2+.5,5,-3-i*4),(W/2-.5,5.4,-4-i*4),18,.7,'#ffd08a',50)
    for z in(-3,-11,-19,-23): [k.tube((q*(W/2-.4),0,z),(q*(W/2-.4),5.4,z),.07,'panel','#6b4a34',6) for q in(-1,1)]
    return k
# ---------- Los Angeles
def sound():
    W,D,H=17,23,4.9
    k=club(dict(id='sound',name='Sound Nightclub',W=W,D=D,H=H,floor=('concrete','#3a3a40'),wall=('planks','#6b4630'),ceil=('plaster','#0c0c10'),wall2=('plain','#0d0d10','n'),acc='#8a5cff',acc2='#2ad1ff',f='truss',ph=.9,bz=3.2,bw=3.8,stack=4,sx=5.8,n=190,nx=4,nz=2,rigy=4.5,vip=0,sofa='#2c2440',room='Main room',terrace=(9,'Patio','out'),barc='#4a3020',hallsign='SOUND'))
    for za,zb in((-D+4.6,-D*.42-1.7),(-D*.42+1.7,-.4)): tier(k,W/2-3.6,za,W/2-.1,zb,.36,'#4a3020','#8a5cff','planks',max(1,int((zb-za)/2.9)),-pi/2,'#2c2440')
    tier(k,-W/2+4.2,-2.5,2.2,-.35,.36,'#4a3020','#2ad1ff','planks'); k.A['dance'][0]['r'][2]=W/2-4; k.A['dance'][0]['r'][3]=-3
    for z in(-3,-7.5,-12,-16.5): k.tube((-W/2+.12,2.55,z),(-W/2+.12,2.55,z-3.4),.06,'metal','#7a5a3a',6) # railway iron along the panelling
    kin(k,-4.2,4.2,-D+6.5,-4,3.9,7,7); shark(k,1.2,3.75,-5.2,.5,H); return k
def academy():
    W,D,H=24,30,8.4
    k=club(dict(id='academy',name='Academy',W=W,D=D,H=H,floor=('concrete','#3e4046'),wall=('panel','#101116'),ceil=('plaster','#08080b'),acc='#29ff6a',acc2='#2ad1ff',f='truss,ledwall',ph=1.5,bz=3.6,bw=4.2,stack=6,n=300,lw=17,lh=5.6,nx=6,nz=3,up=dict(l='VIP balcony',y=3.6),room='Main room',hallsign='ACADEMY'))
    battens(k,-9.5,9.5,-D+4,-2,H-1.1,8,9,1.9,k.c1,k.c2,.7)
    for q in(-1,1):
        for i in range(7): z=-3-i*3.6; (q>0 and abs(z+D*.86)>0) and [k.box(W/2-.1,1.+j*1.15,z-.9,W/2-.05,1.06+j*1.15,z+.9,'led',k.c1 if (i+j)%2 else k.c2,2,e=1.) for j in range(6)]
    return k
# ---------- Europe
def berghain():
    W,D,H=24,32,18
    k=club(dict(id='berghain',name='Berghain',W=W,D=D,H=H,floor=('concrete','#5c5c5e'),wall=('concrete','#6e6e70'),ceil=('concrete','#3a3a3c'),acc='#cfd8e8',acc2='#7a8aa8',f='columns,pipes,industrial',colx=8.6,colz=(.2,.42,.64,.86),ph=.5,bz=3.4,stack=6,sx=6.2,n=300,nx=4,nz=3,rigy=8.4,sofa='#1c1c1e',up=dict(l='Panorama Bar',y=4.6,c='#ff8a5a',bar=1),room='Main floor',barsign='',hallsign='NO PHOTOS',amb=150,wcc='#3a3a3c',bwall=('concrete','#5a5a5a'),hlight='#e8eeff',terrace=None,vip=0))
    for q in(-1,1): # a stack in every corner, tall steel-framed windows far above
        k.speaker(q*6.2,-4.2,pi,6,1.,.9)
        for i in range(5): z=-4-i*6; k.grid((q*(W/2-.02),7.5,z+q*1.2),(0,0,-q*2.4),(0,7.5,0),'glow','#3a4a6a',1.2,.5); [k.box(min(q*(W/2),q*(W/2-.08)),7.5+j*1.25,z-1.2,max(q*(W/2),q*(W/2-.08)),7.56+j*1.25,z+1.2,'metal','#1a1a1c',3) for j in range(7)]; [k.box(min(q*(W/2),q*(W/2-.08)),7.5,z-1.2+j*.8,max(q*(W/2),q*(W/2-.08)),15,z-1.15+j*.8,'metal','#1a1a1c',3) for j in range(4)]
    for i in range(4): z=-5-i*7; k.box(-W/2,13.5,z-.35,W/2,14.5,z+.35,'concrete','#5a5a5c',1.2)
    k.grid((W/2-.03,1.,-9),(0,0,7),(0,2.6,0),'glow','#2a5aff',.8,.6); k.light(W/2-.6,2.4,-5.5,'#2a5aff',90,.3,5,'w'); [k.box(W/2-.1,1.,-9+j*1.4,W/2-.02,3.6,-8.93+j*1.4,'metal','#1a1a1c',3) for j in range(6)]
    for i in range(3): k.tube((-4+i*4,15.5,-.1),(-4+i*4,15.5,-D+.1),.34,'metal','#5a5d62',12)
    for x in(-1.9,1.9): k.tube((x,8,-D+4),(x,1.5,-D+4),.012,'metal','#8a8d94',4) # the table hangs on chains
    return k
def tresor():
    W,D,H=12,21,2.9
    k=club(dict(id='tresor',name='Tresor',W=W,D=D,H=H,floor=('concrete','#3e3e40'),wall=('concrete','#4c4a48'),ceil=('concrete','#2e2e30'),acc='#ff2a2a',acc2='#c9d2e0',f='pipes,columns',col=('concrete','#4a4846'),colx=3.9,ph=.25,bz=2.5,bw=3.,stack=3,sx=3.9,n=170,norig=0,nx=3,nz=2,rigy=2.7,room='The vault',hallsign='TRESOR',amb=16,terrace=(9,'Globus','room'),vip=0,rear=0,barsign=''))
    b=-D+2.5; x=-4.9 # the steel bars from the old bank, between you and them
    while x<=4.9: k.tube((x,0,b+1.95),(x,H,b+1.95),.018,'metal','#8a8580',6); x+=.2
    for y in(.06,.9,H-.05): k.box(-4.9,y-.03,b+1.92,4.9,y+.03,b+1.98,'metal','#6a6560',3)
    for i in range(5):
        for q in(-1,1): k.light(q*4.3,H-.3,-2.5-i*3.6,'#ff3a2a' if (i+(q>0))%2 else '#ffb08a',95,.3,1.6,'e' if q>0 else 'w')
    k.blk(-4.9,b+1.85,4.9,b+2.05,pad=.05); rust=['#7a4a30','#8a5a3a','#6a4434','#5a4a42','#93603c','#4a423e']
    for q in(-1,1): # walls of safe deposit boxes, half of them hanging open
        X=q*(W/2-.02); z=-1.2
        while z>-D+1.5:
            if q<0 and -13.5<z<-4.4 or q>0 and abs(z+D*.42)<1.7: z-=.52; continue
            for j in range(7):
                y=.2+j*.36; r=k.rng.random(); d=.02 if r>.2 else .0
                if r>.2: k.box(min(X,X-q*(.05+d)),y,z-.48,max(X,X-q*(.05+d)),y+.33,z,'metal',k.rng.choice(rust),2); k.cyl(X-q*(.08+d),y+.14,z-.24,.018,.02,'metal','#b8b0a0',6,axis='x')
                else: k.box(min(X,X-q*.01),y,z-.48,max(X,X-q*.01),y+.33,z,'plain','#0a0908',2); k.add([(X,y,z),(X-q*.38,y,z+.16),(X-q*.38,y+.33,z+.16),(X,y+.33,z)],[(0,0,1)]*4,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],'metal',k.rng.choice(rust))
            z-=.52
    return k
def fabric():
    W,D,H=18,26,5.2
    k=club(dict(id='fabric',name='fabric',W=W,D=D,H=H,floor=('planks','#4a3a30'),wall=('brick','#8a5444'),ceil=('concrete','#3a3a3e'),acc='#2a6bff',acc2='#ff2a6d',f='columns',col=('brick','#7a4a3c'),colx=3.,colz=(.2,.44,.68,.9),ph=.8,bz=3,stack=5,sx=6.2,n=230,nx=3,nz=3,rigy=4.2,terrace=(11,'Room Two','room'),wall2b=('brick','#5a3a30'),room='Room One',up=None,vip=0,hallsign='FARRINGDON',ewall=('brick','#8a5444')))
    bays(k,W,D,H,3,1.9,'brick','#8a5444','#6b4034'); k.A['dance'][0]['r'][2]=W/2-1.2
    for q in(-1,1): # metal against brick
        for z in(-5,-12,-19): k.box(q*3-.37,0,z-.02,q*3+.37,1.1,z+.02,'metal','#7a8088',2) if 0 else k.tube((q*(W/2-.25),.0,z),(q*(W/2-.25),H-1.6,z),.07,'metal','#8a9098',8)
    k.speaker(-6.2,-3.4,pi,5,.95,.9); k.speaker(6.9,-3.4,pi,5,.95,.9)
    for i in range(9): z=-4-i*2.1; k.box(-W/2+4,.004,z-.01,W/2-1.2,.012,z+.01,'metal','#6a7078',4) # seams of the floor that shakes
    return k
def cocorico():
    W=D=28
    k=club(dict(id='cocorico',name='Cocoricò',W=W,D=D,H=3,floor=('tile','#4a4a52'),wall=('plaster','#dcd8e4'),ceil=None,acc='#ff3df2',acc2='#2ad1ff',f='truss',ph=1.,bz=3.8,bw=4.2,stack=5,sx=9,n=300,nx=5,nz=3,rigy=6.4,room='La Piramide',hallsign='COCORICÒ',amb=60))
    T=17.; c=(0,T,-D/2); B=[(-W/2,3,0),(W/2,3,0),(W/2,3,-D),(-W/2,3,-D)]; mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    for i in range(4): # glass and steel, all the way up
        a,b=B[i],B[(i+1)%4]; n=np.cross(np.subtract(b,a),np.subtract(c,a)); n=n/np.linalg.norm(n); k.add([a,b,c],[tuple(n)]*3,[(0,1,2)],'glass','#9ab4d0'); k.tube(a,c,.14,'metal','#c9ced6',8)
        for j in range(1,8): t=j/8; k.tube(mix(a,c,t),mix(b,c,t),.05,'metal','#aeb6c2',5)
        for j in range(1,8): t=j/8; p=mix(a,b,t); u=1-abs(2*t-1); k.tube(p,mix(p,mix(mix(a,c,u),mix(b,c,u),.5),1.),.045,'metal','#aeb6c2',5)
        for j in(2,4,6): t=j/8; k.strip(mix(mix(a,c,t),(0,mix(a,c,t)[1],-D/2),.02),mix(mix(b,c,t),(0,mix(a,c,t)[1],-D/2),.02),k.c1 if j==4 else k.c2,60,.05)
    k.ball(0,8.6,-D/2,.7,T-1); return k
def drugstore():
    W,D,H=19,28,7.6
    k=club(dict(id='drugstore',name='Drugstore',W=W,D=D,H=H,floor=('concrete','#4c4a48'),wall=('concrete','#6a6662'),ceil=('concrete','#343436'),acc='#ff2a2a',acc2='#8aa0b8',f='industrial,pipes,columns',col=('concrete','#5c5a58'),ph=.9,bz=3.2,stack=5,sx=6.6,n=230,nx=4,nz=3,rigy=5.4,room='The slaughterhouse',up=dict(l='Catwalk',y=3.4),hallsign='APOTEKA',amb=40,vip=0))
    for q,zz in((1,(-D+.2,-.2)),): k.grid((W/2-.04,0,zz[0]),(0,0,zz[1]-zz[0]),(0,2.3,0),'tile','#d8dcd8',.6)
    k.grid((-W/2+.1,0,-D+.05),(W-.2,0,0),(0,2.3,0),'tile','#d8dcd8',.6)
    for x in(-2.6,0,2.6): # the rails the carcasses ran on
        k.box(x-.04,3.9,-D+4,x+.04,4.05,-1.5,'metal','#7a7670',3); [k.tube((x,4.05,z),(x,H,z),.03,'metal','#5a5652',4) for z in(-4,-10,-16,-22)]
        for i in range(8): z=-3-i*2.7+x*.2; k.cyl(x,3.84,z,.06,.06,'metal','#9a968e',8); k.tube((x,3.84,z),(x,3.3,z),.014,'metal','#b8b4ac',4); k.tube((x,3.3,z),(x+.12,3.16,z),.014,'metal','#b8b4ac',4); k.tube((x+.12,3.16,z),(x+.16,3.32,z),.012,'metal','#b8b4ac',4)
    return k
def basementny():
    W,D=13,28
    k=club(dict(id='basementny',name='Basement',W=W,D=D,H=2.4,shape='vault',rise=1.7,rib='#3a2822',floor=('concrete','#3c3c3e'),wall=('brick','#5a3a32'),ceil=('brick','#4a302a'),acc='#ff2a2a',acc2='#ff5a3a',f='',ph=.4,bz=2.8,stack=3,sx=4.6,n=190,nz=3,nx=3,rigy=3.4,room='The tunnel',hallsign='NO PHOTOS',barsign='WATER IS FREE',amb=22,vip=0,rear=0))
    for x in(-4.9,5.2): k.tube((x,2.5,-.1),(x,2.5,-D+.1),.12,'metal','#4a4d52',10)
    for i in range(7): z=-3-i*3.6; k.strip((-3.2,3.72,z),(3.2,3.72,z),k.c1,24,.025)
    return k
def gashouder():
    k=specs_V['gashouder'](); D=34; H=14
    for i,r in enumerate((11.5,7.5)): ring(k,0,10.2-i*.8,-D/2,r,k.c1 if i else k.c2,'pulse',.06,48); [k.mover(math.cos(a)*r,10.-i*.8,-D/2+math.sin(a)*r,(i+int(a*5))%3) for a in [2*pi*j/10 for j in range(10)]]
    return k
def yuma():
    W,D=28,34
    k=club(dict(id='yuma',name='Yuma Tent',W=W,D=D,H=6,shape='tent',canvas='#1c1820',floor=('planks','#7a5a40'),wall=('fabric','#17141c'),acc='#ff7a3d',acc2='#8a5cff',f='',ph=1.1,bz=3.8,bw=4.6,stack=5,sx=9.6,n=340,nx=6,nz=3,rigy=6.6,room='The tent',hallsign='YUMA',sofa='#6b3a5a',vip=1))
    shark(k,0,5.,-D*.46,1.25,8.2)
    for x,z,r in((-6.4,-8,.42),(6.4,-8,.42),(-6.4,-22,.42),(6.4,-22,.42),(0,-5,.6),(0,-26,.6)): k.ball(x,6.1,z,r,7.8)
    battens(k,-6,6,-D+.4,-D+.9,5.6,8,1,1.3,k.c1,k.c2)
    for i in range(7): x=-6+i*2; k.strip((x,1.6,-D+.12),(x,5.2,-D+.12),k.c1 if i%2 else k.c2,20,.035)
    return k
def stereo():
    W,D,H=18,23,5.
    k=club(dict(id='stereo',name='Stereo',W=W,D=D,H=H,floor=('planks','#8a5f40'),wall=('fabric','#141218'),ceil=('plaster','#08080a'),acc='#ffb85c',acc2='#7fb3c8',f='ball',ph=.6,bz=3,stack=6,sx=6.6,n=210,nx=3,nz=2,room='The sound room',amb=18,up=None,vip=0,rear=0,sofa='#2a2420',barsign='WATER'))
    for q in(-1,1): k.speaker(q*6.6,-2.6,pi,6,1.1,1.) # four corners, all sound
    for q in(-1,1): k.rbox(q*6.6-.7,0,-D+1.9,q*6.6+.7,1.1,-D+3.,'planks','#6b4630',.04); k.blk(q*6.6-.7,-D+1.9,q*6.6+.7,-D+3.)
    return k
def leaves(k,c,r,col,n):
    P=[];N=[];I=[]
    for i in range(n):
        a,b=k.rng.uniform(0,6.283),math.acos(k.rng.uniform(-.7,1)); d=np.array([math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)]); p=np.array(c)+d*r*k.rng.uniform(.7,1.06); t=np.array([k.rng.uniform(-1,1),k.rng.uniform(-.6,.3),k.rng.uniform(-1,1)]); u=np.cross(d,t); u/=np.linalg.norm(u)+1e-6; v=np.cross(d,u)+d*.35; q=k.rng.uniform(.13,.23); m=len(P)
        P+=[p-v*q,p+u*q*.5,p+v*q*1.1,p-u*q*.5]; N+=[d*.8+np.array([0,.35,0])]*4; I+=[(m,m+1,m+2),(m,m+2,m+3),(m,m+2,m+1),(m,m+3,m+2)]
    N=np.array(N); N/=np.linalg.norm(N,axis=1,keepdims=True); k.add(P,N,I,'leaf',col)
def bigtree(k,x,z,h=7.5,stems=5,dens=1.,lit=True):
    """an old garden tree: several trunks out of one root, one heavy round crown, bulbs wound through it"""
    R=h*.42; k.blk(x-.6,z-.6,x+.6,z+.6,pad=.1); tips=[]
    for i in range(stems):
        a=2*pi*i/stems+k.rng.uniform(-.3,.3); p=(x+math.cos(a)*.22,0,z+math.sin(a)*.22); lean=k.rng.uniform(.22,.34)
        for j in range(4):
            q=(j+1)/4; e=(x+math.cos(a)*(.22+lean*h*q*q*.8),h*.56*q,z+math.sin(a)*(.22+lean*h*q*q*.8)); k.tube(p,e,.15-.07*q,'panel','#6a5a4a',7); p=e
        tips.append(p)
    cs=['#3a5a26','#476b2c','#2f4c22','#5a7a34','#6a7c32']
    for i in range(int(26*dens)):
        a,b=k.rng.uniform(0,2*pi),math.acos(k.rng.uniform(-.25,1)); rr=R*k.rng.uniform(.62,.98); c=(x+math.sin(b)*math.cos(a)*rr*1.15,h*.68+math.cos(b)*rr*.72,z+math.sin(b)*math.sin(a)*rr*1.15); leaves(k,c,R*k.rng.uniform(.34,.46),k.rng.choice(cs),int(120*dens))
    k.sphere(x,h*.7,z,R*.7,'leaf','#22361a',12,sq=.66)
    if lit:
        for i in range(18): a=k.rng.uniform(0,2*pi); r=R*k.rng.uniform(.5,1.05); k.sphere(x+math.cos(a)*r,h*k.rng.uniform(.5,.74),z+math.sin(a)*r,.05,'glow','#ffd9a0',6,e=3.2)
        k.light(x,h*.42,z,'#ffcf9a',150,1.5)
def dc10garden():
    W,D=30,36
    k=club(dict(id='dc10garden',name='DC-10 Garden',W=W,D=D,H=3.1,shape='open',floor=('concrete','#a89c8c'),wall=('plaster','#efe9de'),acc='#ff3a2a',acc2='#ffb45e',f='',ph=.9,bz=4.2,bw=5.2,bfront=('panel','#1a1412'),stack=7,sx=6.6,n=330,vip=0,norig=1,rear=0,room='The Garden',barc='#7a2a24',bart='#e8dcc8',hallsign='THE GARDEN',ewall=('plaster','#f4ece0'),efloor=('tile','#b8684a'),sofa='#8a2f22',barsign='BAR',hlight='#ffd9a0'))
    for x,z,h in((-8.6,-13.5,8.4),(-9.4,-22,7.6),(-3.6,-5.2,7.2)): bigtree(k,x,z,h)
    for x,z,h in((-19.5,-6,8),(-20,-17,9),(-19,-28,8),(18,6,7),(-8,6,0)): h and bigtree(k,x,z,h,4,.7,False)
    # the farmhouse down the right: low white boxes, red light in the windows
    k.box(W/2-.3,0,-9.4,W/2+7,4.2,-.2,'plaster','#efe8dc',1.6,'b'); k.box(W/2+.05,0,-31,W/2+6,3.5,-20,'plaster','#e6ded0',1.6,'b'); k.box(W/2-.3,0,-19.6,W/2+8,7.8,-9.6,'plaster','#d8cfc2',1.,'b')
    for i in range(5): z=-9.+i*1.75; k.box(W/2-.34,2.1,z,W/2-.29,3.5,z+1.3,'glow','#ff2a1c',2,e=1.); [k.box(W/2-.38,2.1,z+a,W/2-.3,3.5,z+a+.06,'panel','#e8e0d2',3) for a in(0,.62,1.24)]; i%2==0 and k.light(W/2-.6,2.8,z+.7,'#ff3a2a',60,.2,1.2,'w')
    k.box(W/2-1.1,0,-16.2,W/2,2.5,-13.8,'plaster','#f4eee2',1); k.blk(W/2-1.1,-16.2,W/2,-13.8); k.box(W/2-1.14,.7,-15.6,W/2-1.08,1.9,-14.4,'plain','#14100e',2)
    for i in range(46): # the wall by the booth is rough with half-buried tiles
        z,y=-k.rng.uniform(9.9,19.3),k.rng.uniform(4.2,7.5); k.sphere(W/2-.32,y,z,.3,'stone',k.rng.choice(['#c9bfb0','#b8ad9e','#ddd4c6']),8,sq=k.rng.uniform(.3,.6))
    cy,cz=5.6,-14.6 # red neon on it: a flower that could also be a hand
    for i in range(9):
        a=pi*.12+pi*.76*i/8; P=[(W/2-.62,cy-.9+math.sin(a)*r+.25*math.sin(r*2+i),cz+math.cos(a)*r*(.5+.35*r)) for r in(0,.5,1.,1.5,1.95)]
        for p,q in zip(P,P[1:]): k.tube(p,q,.045,'glow','#ff3a22',6,2.4)
    for r in(.4,.8):
        for i in range(12): a,b=2*pi*i/12,2*pi*(i+1)/12; k.tube((W/2-.62,cy-.9+math.sin(a)*r,cz+math.cos(a)*r),(W/2-.62,cy-.9+math.sin(b)*r,cz+math.cos(b)*r),.04,'glow','#ff3a22',6,2.4)
    k.light(W/2-1.5,cy-.4,cz,'#ff3a22',170,.4,2,'w')
    for i in range(9): z=-9+i*1.; k.tube((W/2+1,4.2,z),(W/2+1+k.rng.uniform(-.4,.4),5+k.rng.uniform(0,.9),z+.3),.03,'metal','#2a2624',4); k.sphere(W/2+1,5.1+k.rng.uniform(0,.6),z,.09,'glow','#ffdca8',7,e=3) # scrap and bulbs on the roof
    for i in range(7): z=-4-i*3.6; k.bulbs((-W/2+.3,4.6,z),(W/2-.3,4.4,z-1.2),22,.8,'#ffd08a',42)
    for z in(-4,-14,-25): [k.tube((q*(W/2-.25),0,z),(q*(W/2-.25),4.8,z),.07,'panel','#6b4a34',6) for q in(-1,1)]
    for i in range(11): z=-1.5-i*3; k.box(-W/2+.02,3.1,z-1.4,-W/2+.1,3.9,z+1.4,'panel','#b8935a',.6) # cane along the top of the wall
    for i in range(12): x=-10+i*2; k.box(x,2.1,-.05,x+.9,2.2,-.02,'glow','#ff3a22',3,e=1.3)
    for x,z in((-13.6,-31),(13.4,-4),(-13.4,-3)): k.plant(x,z,3.2,'palm','#e8dcc8')
    for q in(-1,1): k.speaker(q*9.4,-4,pi,5,1.,.9)
    for i in range(6): k.mover(-5+i*2,5.6,-D+5.4,i%3); # a plain bar over the booth
    k.truss(-7.4,-D+5.4,7.4,-D+5.4,5.6); [k.tube((q*7.4,0,-D+5.4),(q*7.4,5.7,-D+5.4),.09,'metal','#3a3d44',8) for q in(-1,1)]
    k.grid((-60,-.14,-37),(160,0,0),(0,0,-120),'asphalt','#5a5450',8,maxn=30); [k.sphere(-50+i*9,.4,-70,.2,'glow','#5aa0ff' if i%2 else '#ffd08a',6,e=3) for i in range(14)] # the runway is right there
    k.sky=1; return k
specs_V=dict(V)
V.update(dc10garden=dc10garden,space=space,factorytown=factorytown,dc10=dc10,amnesia=amnesia,pacha=pacha,unvrs=unvrs,hi=hi,chinois=chinois,f528=f528,sound=sound,academy=academy,berghain=berghain,tresor=tresor,fabric=fabric,cocorico=cocorico,drugstore=drugstore,basementny=basementny,gashouder=gashouder,yuma=yuma,stereo=stereo)
# rooms you can see the sky from. dawn=1: the night turns into morning while you play
SKY.update(dc10garden=dict(SET,dusk=1,paint=dict(top='#4a4a86',mid='#b878a8',low='#ff9a78',sun=[-.25,.07,1],sunc='#ff9a68',cloud=.95),sun=((.25,-.3,-1),(1,.56,.34),2.6,.05),sky=((.62,.46,.56),.7),x=1.2),space=dict(RISE,dawn=1),amnesia=dict(RISE,dawn=1),cocorico=dict(NIGHT,x=1.6)); SKY['exit']=dict(SKY['exit'],dawn=1)
REAL=['dc10garden','space','factorytown','dc10','amnesia','pacha','unvrs','hi','chinois','f528','sound','academy','berghain','tresor','fabric','cocorico','drugstore','basementny','gashouder','yuma','stereo']
