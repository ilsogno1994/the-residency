from kit import *
from specs import DAY,NIGHT,SET,RISE,hotel,pool
import math
pi=math.pi
def car(k,x,z,yaw=0,c='#c23b2e',low=1):
    j=len(k.P); L=2.15; k.rbox(x-.9,.32,z-L,x+.9,.86,z+L,'metal',c,.16); k.rbox(x-.76,.8,z-1.25,x+.76,1.36,z+.95,'plain','#14181c',.2); k.rbox(x-.7,1.33,z-.9,x+.7,1.41,z+.6,'metal',c,.05)
    for a in(-1,1):
        for b in(-1.35,1.35): k.cyl(x+a*.82-.12,.34,z+b,.34,.24,'plain','#141416',14,axis='x'); k.cyl(x+a*.95-.02,.34,z+b,.2,.04,'metal','#b8bcc4',10,axis='x')
        k.rbox(x+a*.62-.18,.58,z+L-.04,x+a*.62+.18,.72,z+L+.03,'glow','#fff2d0',.02,e=.9); k.rbox(x+a*.66-.16,.6,z-L-.03,x+a*.66+.16,.72,z-L+.04,'glow','#ff2a20',.02,e=.8)
    k.turn(j,(x,z),yaw); a,b=(1.1,2.3) if abs(math.cos(yaw))>.7 else (2.3,1.1); k.blk(x-a,z-b,x+a,z+b)
def scooter(k,x,z,yaw,c): j=len(k.P); [k.cyl(x-.06,.24,z+b,.24,.12,'plain','#141416',12,axis='x') for b in(-.62,.62)]; k.rbox(x-.16,.3,z-.75,x+.16,.72,z-.05,'metal',c,.1); k.rbox(x-.17,.72,z-.7,x+.17,.82,z-.02,'fabric','#1c1c1e',.05); k.rbox(x-.2,.3,z+.35,x+.2,1.,z+.48,'metal',c,.05); k.tube((x-.32,1.05,z+.4),(x+.32,1.05,z+.4),.02,'metal','#222',6); k.turn(j,(x,z),yaw); k.blk(x-.4,z-.8,x+.4,z+.8)
def post(k,x,z,c='#ffd9a0',h=5,w=130,style='pole',arm=1.1,face=1):
    if style=='palmlight': pass
    k.cyl(x,0,z,.11,.5,'metal','#26282c',10); k.cyl(x,0,z,.05,h,'metal','#26282c',8)
    if style=='globe': k.sphere(x,h+.18,z,.24,'glow',c,12,e=1.5); k.light(x,h-.1,z,c,w,.5)
    else: k.tube((x,h,z),(x,h+.15,z+face*arm),.04,'metal','#26282c',6); k.box(x-.12,h+.05,z+face*arm-.3,x+.12,h+.14,z+face*arm+.3,'glow',c,2,e=1.7); k.light(x,h,z+face*arm,c,w,.5)
    k.blk(x-.12,z-.12,x+.12,z+.12,pad=.1)
def facade(k,x0,x1,z,face,fl,st,door=None,sg=None,sc='#ffffff',lit=.45,shop=False,depth=7,extra=None):
    """one building front. z is the pavement line, face=+1 looks to +z. door: dict(to=..,n=label)"""
    h=st.get('fh',3.2); g=st.get('gh',3.6); H=g+(fl-1)*h; W=x1-x0; b=lambda a0,y0,d0,a1,y1,d1,*r,**q:k.box(a0,y0,min(z+face*d0,z+face*d1),a1,y1,max(z+face*d0,z+face*d1),*r,**q)
    b(x0,0,0,x1,H,-depth,st['wall'],st['c'],.95,skip='b'); k.blk(x0,z,x1,z-face*depth,True,pad=.1)
    if st.get('base'): b(x0,0,0,x1,.9,.06,st.get('basem','stone'),st['base'],1.2)
    if st.get('cornice',1): b(x0-.1,H-.12,-.1,x1+.1,H+.22,.3,'plaster',st.get('trim','#ffffff'),1.5)
    if st.get('band'): [b(x0,g+i*h-.12,0,x1,g+i*h+.06,.1,'plaster',st.get('trim','#fff'),1.5) for i in range(fl-1)]
    if st.get('roof')=='gable':
        n=5; 
        for i in range(n): w=W*(1-i/n)/2; b((x0+x1)/2-w,H+i*.55,-.3,(x0+x1)/2+w,H+(i+1)*.55,0,st['wall'],st['c'],1.2)
    if st.get('roof')=='tile': k.grid((x0-.2,H+.2,z+face*.45),(W+.4,0,0),(0,1.3,-face*2.6),'pavers','#b5603c',1)
    if st.get('roof')=='water' : k.cyl((x0+x1)/2,H+1.6,z-face*3,1.1,2.2,'panel','#6b4a34',14); k.lathe((x0+x1)/2,H+3.8,z-face*3,[(1.2,0),(0,.8)],'metal','#4a4440',14)
    wn=st.get('wn',1.15); wh=st.get('wh',1.7); sp=st.get('sp',2.7); n=max(1,int((W-.8)/sp)); fc=st.get('frame','#f4f0e8')
    for f in range(1,fl):
        for i in range(n):
            a=x0+W*(i+.5)/n; y=g+(f-1)*h+(h-wh)*.45; on=k.rng.random()<lit; col=k.rng.choice(st.get('win',['#ffd9a0','#ffcf8a','#ffe8c8'])) if on else '#22303c'; e=.75 if on else .1
            b(a-wn/2,y,-.02,a+wn/2,y+wh,.02,'glow',col,3,e=e); 
            for q in(-1,1): b(a+q*wn/2-.05,y-.05,0,a+q*wn/2+.05,y+wh+.05,.08,'panel',fc,3)
            b(a-wn/2-.05,y+wh,0,a+wn/2+.05,y+wh+.1,.1,'panel',fc,3); b(a-wn/2-.12,y-.12,0,a+wn/2+.12,y-.02,.16,'plaster',st.get('trim','#fff'),3); b(a-.025,y,0,a+.025,y+wh,.05,'panel',fc,3); b(a-wn/2,y+wh*.55,0,a+wn/2,y+wh*.55+.05,.05,'panel',fc,3)
            if st.get('shut'): [b(a+q*(wn/2+.33)-.26,y-.03,0,a+q*(wn/2+.33)+.26,y+wh+.03,.06,'panel',st['shut'],3) for q in(-1,1)]
            if st.get('balc') and (i+f)%st['balc']==0:
                b(a-wn/2-.35,y-.3,0,a+wn/2+.35,y-.18,.95,'plaster',st.get('trim','#fff'),3)
                for q in range(9): X=a-wn/2-.33+(wn+.66)*q/8; k.tube((X,y-.18,z+face*.92),(X,y+.72,z+face*.92),.012,'metal','#1c1c1e',4)
                k.tube((a-wn/2-.35,y+.74,z+face*.92),(a+wn/2+.35,y+.74,z+face*.92),.025,'metal','#1c1c1e',6)
            if st.get('ac') and k.rng.random()<.25: b(a+wn/2+.1,y-.5,0,a+wn/2+.75,y-.05,.4,'plain','#d8d8d4',3)
    if st.get('fire') and fl>2:   # fire escape
        a=x0+W*.28
        for f in range(1,fl): y=g+(f-1)*h+.2; b(a-1.4,y,0,a+1.4,y+.06,1.1,'metal','#1c1c1e',2); [k.tube((a-1.4+2.8*q/7,y,z+face*1.1),(a-1.4+2.8*q/7,y+.9,z+face*1.1),.014,'metal','#1c1c1e',4) for q in range(8)]; k.tube((a-1.4,y+.9,z+face*1.1),(a+1.4,y+.9,z+face*1.1),.02,'metal','#1c1c1e',4); f<fl-1 and k.tube((a-1.1,y,z+face*.6),(a+1.1,y+h,z+face*.6),.05,'metal','#1c1c1e',4)
    # ground floor
    dx=x0+W*(.5 if W<7 else .34) if door else None; dw=st.get('dw',1.5)
    if door:
        dc=door.get('c','#1c1c20'); b(dx-dw/2-.16,0,0,dx+dw/2+.16,2.75,.14,'panel',st.get('dframe','#2a2622'),2); b(dx-dw/2,0,.12,dx+dw/2,2.45,.17,'panel',dc,2); b(dx-.02,0,.16,dx+.02,2.45,.19,'plain','#0c0c0e',3); [k.cyl(dx+q*.12,1.05,z+face*.24,.025,.35,'metal','#d8b46a',8) for q in(-1,1)]
        b(dx-dw/2-.2,0,0,dx+dw/2+.2,.12,.9,'stone','#8a8580',2); k.lamp(dx-dw/2-.45,2.4,z+face*.25,door.get('lc','#ffd9a0'),46,.1); k.lamp(dx+dw/2+.45,2.4,z+face*.25,door.get('lc','#ffd9a0'),46,.1)
        k.at('door',dx,z+face*.9,pi if face>0 else 0,to=door['to'],n=door['n']); k.at('dfront',dx+face*1.7,z+face*1.9,0 if face>0 else pi,to=door['to'])
        if door.get('rope'): 
            for q in(-1,1): 
                for t in(1.2,2.6): k.cyl(dx+q*1.1,0,z+face*t,.03,.95,'metal','#c9a35a',8); k.cyl(dx+q*1.1,0,z+face*t,.15,.03,'metal','#c9a35a',12); k.blk(dx+q*1.1-.05,z+face*t-.05,dx+q*1.1+.05,z+face*t+.05,pad=.12)
                k.tube((dx+q*1.1,.85,z+face*1.2),(dx+q*1.1,.7,z+face*1.9),.025,'fabric','#a5182a',6); k.tube((dx+q*1.1,.7,z+face*1.9),(dx+q*1.1,.85,z+face*2.6),.025,'fabric','#a5182a',6)
            k.box(dx-.9,.0,min(z+face*.9,z+face*3.4),dx+.9,.02,max(z+face*.9,z+face*3.4),'fabric','#8a1420',1)
    if sg: k.sign(sg,dx if door and W>9 else (x0+x1)/2,g-.32 if g>3.4 else 3.0,z+face*.24,st.get('sh',.62) if len(sg)<16 else .46,0 if face>0 else pi,sc,'anton','neon',W*.9)
    if shop or st.get('shopall'):
        for a0,a1 in ([(x0+.5,dx-dw/2-.6),(dx+dw/2+.6,x1-.5)] if door else [(x0+.5,x1-.5)]):
            if a1-a0<1.1: continue
            b(a0,.55,-.02,a1,2.55,.03,'glow',st.get('shopc','#ffe2b8'),1.4,e=.55); b(a0-.06,.45,0,a1+.06,.55,.14,'panel',st.get('dframe','#2a2622'),2); b(a0-.06,2.55,0,a1+.06,2.65,.12,'panel',st.get('dframe','#2a2622'),2); m=max(1,int((a1-a0)/1.6)); [b(a0+(a1-a0)*q/m-.03,.55,0,a0+(a1-a0)*q/m+.03,2.55,.08,'panel',st.get('dframe','#2a2622'),2) for q in range(m+1)]; k.light((a0+a1)/2,1.7,z+face*.5,st.get('shopc','#ffe2b8'),44,a1-a0,.3); k.signs.append(dict(t='',p=[round((a0+a1)/2,2),1.55,round(z+face*.045,2)],h=1.98,w=round(a1-a0-.04,2),r=0 if face>0 else round(pi,3),k='win',s=(k.rng.randrange(3)*2+(0 if door and door['to']=='shop:drip' else 1))))
        if st.get('awn'): k.grid((x0+.3,2.85,z+face*1.25) if face>0 else (x1-.3,2.85,z-1.25),(W-.6,0,0) if face>0 else (-(W-.6),0,0),(0,.55,-face*1.2),'fabric',st['awn'],.8)
    return dx
def tower(k,x,z,w,h,c='#3a4250',d=None): d=d or w; k.box(x-w/2,0,z-d/2,x+w/2,h,z+d/2,21,c,30,skip='b')
def bench(k,x,z,yaw=0): j=len(k.P); [k.rbox(x-.9,.42,z-.22+i*.15,x+.9,.46,z-.1+i*.15,'panel','#8a6a48',.015) for i in range(3)]; [k.rbox(x-.9,.62+i*.16,z-.3,x+.9,.74+i*.16,z-.26,'panel','#8a6a48',.015) for i in range(2)]; [k.box(x+q*.75-.04,0,z-.28,x+q*.75+.04,.42,z+.25,'metal','#26282c',2) for q in(-1,1)]; k.turn(j,(x,z),yaw); k.blk(x-.9,z-.35,x+.9,z+.35)
def cafe(k,x,z,c='#ff8fab'): 
    k.cyl(x,0,z,.03,2.5,'metal','#d8d4cc',8); k.lathe(x,2.05,z,[(1.35,0),(.7,.35),(0,.5)],'fabric',c,12); k.table(x,z,.45,.72,'#e8e2d8')
    for q in(-1,1): k.rbox(x+q*.85-.2,.42,z-.2,x+q*.85+.2,.47,z+.2,'panel','#8a6a48',.02); [k.tube((x+q*.85+a*.17,0,z+b*.17),(x+q*.85+a*.17,.42,z+b*.17),.014,'metal','#2a2a2c',4) for a in(-1,1) for b in(-1,1)]; k.blk(x+q*.85-.2,z-.2,x+q*.85+.2,z+.2,pad=.1); k.at('seat',x+q*.85,z,-q*pi/2,y=-.02)
def billboard(k,x,z,h=6,yaw=0,ad=0): [k.tube((x+q*1.6,0,z),(x+q*1.6,h,z),.09,'metal','#3a3c42',8) for q in(-1,1)]; k.box(x-3.1,h,z-.12,x+3.1,h+3.,z+.12,'plain','#e8e8e4',2,yaw=yaw); k.signs.append(dict(t='',p=[round(x+math.sin(yaw)*.16,2),h+1.5,round(z+math.cos(yaw)*.16,2)],h=2.8,w=5.9,r=round(yaw,3),k='ad',s=ad)); k.light(x+math.sin(yaw)*1.2,h+3.2,z+math.cos(yaw)*1.2,'#fff4e0',70,3,.3)
def street(id,name,L,lots,st,day,**p):
    """a street you can walk: road down the middle, pavements, doors on both sides. North side faces +z."""
    R=p.get('road',6.4); S=p.get('pave',4.2); zN=-(R/2+S); zS=R/2+S; k=Kit(id,-L/2-3,zN-1,L/2+3,zS+1); k.c1,k.c2=p.get('acc','#ff8fab'),p.get('acc2','#2ad1ff')
    rm,rc=p.get('roadm',('asphalt','#5a5c62')); pm,pc=p.get('pavem',('pavers','#b8aa98')); k.grid((-L/2-26,0,R/2),(L+52,0,0),(0,0,-R),rm,rc,.9,maxn=200)
    for q in(-1,1): z0,z1=(q*R/2,q*(R/2+S)); a,b=min(z0,z1),max(z0,z1); k.grid((-L/2-26,.12,b),(L+52,0,0),(0,0,a-b),pm,pc,.8,maxn=200); k.box(-L/2-26,0,min(z0,z0-q*.16) if q<0 else z0-.0,L/2+26,.13,max(z0,z0-q*.16) if q<0 else z0+.16,'stone','#c9c2b8',2)
    if rm=='asphalt' and p.get('lines',1): [k.box(x,.002,-.07,x+1.8,.012,.07,'plain','#d8d2c0',3,'b') for x in np.arange(-L/2-4,L/2+4,4.2)]
    k.rooms.append(dict(n='street',l=name,r=[-L/2,zN,L/2,zS],h=60,f=0,y=0)); k.walk(-L/2,zN+.25,L/2,zS-.25,0); r=k._r(-L/2,zN,L/2,-R/2); k.hgt[0][r]=.12; r=k._r(-L/2,R/2,L/2,zS); k.hgt[0][r]=.12
    for q in(-1,1): k.g[0][k._r(q*(L/2)-1,-20,q*(L/2)+1,20)]&=0xFE
    x={-1:-L/2,1:-L/2}; 
    for lot in lots:
        s=lot.get('s',-1); w=lot['w']; x0=x[s]; x1=x0+w; x[s]=x1+lot.get('gap',0); z=zN if s<0 else zS; S2=dict(st[lot.get('st','a')]); S2.update(lot.get('o',{})); f=1 if s<0 else -1
        d=lot.get('door'); 
        if d: d=dict(to=d[0],n=d[1],**(dict(rope=1) if d[0][:2]=='v:' else {}),**(d[2] if len(d)>2 else {}))
        if lot.get('open'): lot['open'](k,x0,x1,z,f)
        else: facade(k,x0,x1,z,f,lot.get('fl',3),S2,d,lot.get('sign'),lot.get('sc','#ffffff'),lot.get('lit',p.get('lit',.45)),lot.get('shop',bool(d) and d['to'][:2]!='v:'),lot.get('d',7))
        if lot.get('x'): lot['x'](k,x0,x1,z,f)
        k.at('ped',(x0+x1)/2,z+f*2.4,0 if f>0 else pi)
    # street furniture
    n=int(L/12)
    for i in range(n+1):
        X=-L/2+4+i*(L-8)/n
        for q in(-1,1):
            if p.get('lamps',1): post(k,X+(3 if q>0 else 0),q*(R/2+.45),p.get('lampc','#ffd9a0'),p.get('lh',4.6),p.get('lw',120),p.get('lamp','pole'),1.,-q)
            T=p.get('tree'); 
            if T and i<n: k.y=.12; k.tree(X+6+(1.5 if q>0 else 0),q*(R/2+.75),T[1]*k.rng.uniform(.9,1.1),T[0],T[2] if len(T)>2 else None); k.y=0
    for i,(X,q,c) in enumerate(p.get('cars',[])): car(k,X,q*(R/2-1.15),pi/2 if q>0 else -pi/2,c)
    for X,q,c in p.get('scoot',[]): scooter(k,X,q*(R/2+.9),pi/2,c)
    for X,q in p.get('bench',[]): k.y=.12; bench(k,X,q*(R/2+1.2),0 if q<0 else pi); k.at('seat',X-.4,q*(R/2+1.2),0 if q<0 else pi,y=-.04+.0); k.y=0
    for X,q,c in p.get('cafe',[]): k.y=.0; cafe(k,X,q*(R/2+S-1.6),c)
    for X,q,a in p.get('ads',[]): billboard(k,X,q*(R/2+S+8.6),7.5,0 if q<0 else pi,a)
    sx=p.get('spawn',0); k.at('spawn',sx,p.get('sz',1.2),pi); k.y=0
    if p.get('far'): p['far'](k,L,zN,zS)
    k.extra=dict(name=name); k.sk=day; return k
def back(c,h,n=26,w=(7,16),z=(26,70),seed=1,L=170):
    def f(k,LL,zN,zS):
        r=random.Random(seed)
        for i in range(n): q=r.choice((-1,1)); x=r.uniform(-L/2-20,L/2+20); d=r.uniform(*z); tower(k,x,q*d,r.uniform(*w),r.uniform(*h),r.choice(c),r.uniform(*w))
        for q in(-1,1): 
            for i in range(4): tower(k,q*(LL/2+14+i*13),r.uniform(-14,14),r.uniform(*w),r.uniform(h[0],h[1]*.7),r.choice(c))
    return f
def hills(cs,seed=2,h=(8,26),r0=70,r1=130,n=26,mat='sand'):
    def f(k,LL,zN,zS):
        r=random.Random(seed)
        for i in range(n): a=2*pi*i/n+r.uniform(-.1,.1); d=r.uniform(r0,r1); hh=r.uniform(*h); k.lathe(math.cos(a)*d*1.2,-1,math.sin(a)*d,[(r.uniform(26,44),0),(r.uniform(14,20),hh*.55),(r.uniform(4,8),hh*.9),(0,hh)],mat,r.choice(cs),11)
        k.grid((-200,-.25,200),(400,0,0),(0,0,-400),'sand',cs[0],20,maxn=24)
    return f
both=lambda *fs:(lambda *a:[f(*a) for f in fs])
# ---- fronts with a character of their own
def domef(k,x0,x1,z,f): c=(x0+x1)/2; k.lathe(c,6.6,z-f*9,[(9,0),(8.6,3),(6.6,6),(3.4,8.2),(0,9)],'led','#6a7cff',26,e=.5); [k.tube((c+math.cos(a)*9,6.6,z-f*9+math.sin(a)*9),(c+math.cos(a)*13,0,z-f*9+math.sin(a)*8),.3,'plain','#e8ecf4',8) for a in np.linspace(0,pi,7)*(1 if f>0 else -1)]; k.strip((x0,6.7,z+f*.15),(x1,6.7,z+f*.15),'#ff5ad8',60,.06)
def pyr(k,x0,x1,z,f): c=(x0+x1)/2; k.lathe(c,3.6,z-f*8,[(11,0),(0,12)],'led','#ff3df2',4,e=.35,a0=pi/4,a1=2*pi+pi/4); [k.tube((c+math.cos(a)*11,3.6,z-f*8+math.sin(a)*11),(c,15.6,z-f*8),.14,'plain','#f4f0f8',6) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)]
def blockf(k,x0,x1,z,f): c=(x0+x1)/2; k.box(x0+1,0,min(z-f*7,z-f*22),x1-1,24,max(z-f*7,z-f*22),'concrete','#8a8a86',2.4,'b'); [k.box(x0+2.2+i*2.6,8,min(z-f*7,z-f*6.85),x0+3.4+i*2.6,21,max(z-f*7,z-f*6.85),'glow','#6a7a98',3,e=.3 if i%3 else .8) for i in range(int((x1-x0-3)/2.6))]
def drum(k,x0,x1,z,f): c=(x0+x1)/2; k.lathe(c,0,z-f*17,[(16,0),(16,11),(14,14),(8,16.4),(0,17.4)],'brick','#8a4a38',34); [k.tube((c+math.cos(a)*16.1,0,z-f*17+math.sin(a)*16.1),(c+math.cos(a)*16.1,11.4,z-f*17+math.sin(a)*16.1),.14,'metal','#2c2a2c',6) for a in np.linspace(0,2*pi,20)]
def hotelf(k,x0,x1,z,f): hotel(k,x0+.5,z-f*7.2,x1-.5,8,'#f6f0e4','#ffd9a0',4,f,'#ff8a6a')
def hangar(k,x0,x1,z,f): c=(x0+x1)/2; R=(x1-x0)/2-.4; n=12; [k.grid((c+math.cos(pi*i/n)*R,3.4+math.sin(pi*i/n)*R*.6,z-f*.2),(0,0,-f*18),(math.cos(pi*(i+1)/n)*R-math.cos(pi*i/n)*R,(math.sin(pi*(i+1)/n)-math.sin(pi*i/n))*R*.6,0),'corr','#aab2ba',1.6) for i in range(n)]
def gate(k,x0,x1,z,f): [k.lathe(q,0,z-f*1.4,[(2.4,0),(2.1,9),(2.5,9.4),(2.5,10.8)],'brick','#a5664a',18) for q in(x0+2,x1-2)]; k.box(x0,8.4,z-f*2-1,x1,10,z-f*2+1,'brick','#9a5c42',1.2)
def jung(k,x0,x1,z,f): [k.tree(x0+k.rng.uniform(0,x1-x0),z-f*k.rng.uniform(8,16),k.rng.uniform(7,12),k.rng.choice(('palm','oak'))) for _ in range(9)]; [k.bush(x0+k.rng.uniform(0,x1-x0),2.6,z-f*k.rng.uniform(.5,3),1.5,n=30) for _ in range(6)]
def plane(k,x0,x1,z,f):   # DC-10 sits under the runway: a jet is always coming in
    x,y,zz=(x0+x1)/2+6,24,z-f*16; j=len(k.P); k.lathe(0,0,0,[(.1,-13),(1.4,-11.6),(1.9,-8),(1.9,8),(1.2,12),(.2,14)],'metal','#eef2f6',18); P,N=k.P[-1],k.N[-1]; a=P.copy(); P[:,0]=a[:,1]+x; P[:,1]=a[:,0]+y; P[:,2]=a[:,2]+zz; a=N.copy(); N[:,0]=a[:,1]; N[:,1]=a[:,0]
    for q in(-1,1): k.add([(x-2.4,y-.3,zz+q*1.6),(x+2.6,y-.3,zz+q*1.6),(x+5.2,y+.7,zz+q*13),(x+3.6,y+.7,zz+q*13)],[(0,1,0)]*4,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],'metal','#d8dee4'); k.cyl(x-1.4,y-1.6,zz+q*5.4,.8,3,'metal','#c9ced4',14,axis='x'); k.sphere(x-1.6,y-1.6,zz+q*5.4,.5,'glow','#fff2d0',8,e=3)
    k.add([(x+10.6,y+1,zz),(x+13.6,y+1,zz),(x+15,y+6,zz),(x+13,y+6,zz)],[(0,0,1)]*4,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],'metal','#c23b2e')
def slide(k,x0,x1,z,f): 
    for i in range(3): x=x0+2+i*(x1-x0-4)/2; k.tree(x,z-f*9,8)
def hill_town(k,x,z,n=46,c=('#f2ece0','#e8dcc6','#fbf6ec')):   # Dalt Vila on its rock
    k.lathe(x,0,z,[(40,0),(30,7),(22,8),(20,15),(12,16),(9,22),(0,24)],'stone','#b8a184',18); r=k.rng
    for i in range(n): a=r.uniform(0,2*pi); d=r.uniform(4,26); h=max(0,24-d*.92); w=r.uniform(3,5.5); k.box(x+math.cos(a)*d-w/2,h-2,z+math.sin(a)*d-w/2,x+math.cos(a)*d+w/2,h+r.uniform(2,5),z+math.sin(a)*d+w/2,21,r.choice(c),9)
    k.box(x-3,22,z-3,x+3,33,z+3,'stone','#d8c4a0',4); k.lathe(x,33,z,[(3,0),(0,5)],'pavers','#b5603c',4,a0=pi/4,a1=2*pi+pi/4)
def sea(k,z0,z1,c='#2a8fb0',L=420): k.grid((-L/2,-.3,max(z0,z1)),(L,0,0),(0,0,-abs(z1-z0)),'water',c,14,maxn=30)
A=dict
def C_():
    out={}
    FIN=A(a=A(wall='plaster',c='#f4eee2',trim='#ffffff',frame='#8a6a48',shut='#6a8a9a',roof='',gh=3.6,sp=3.1,wn=1,wh=1.3,dframe='#6b4a34'),b=A(wall='stone',c='#d8c4a0',trim='#e8dcc6',frame='#6b4a34',shut='#8a5a38',gh=3.7,sp=3.2,wn=.95,wh=1.2,dframe='#4a3424'),c=A(wall='plaster',c='#fbf7ef',trim='#ffffff',frame='#2a2a2c',gh=4.2,sp=3.4,wn=2.1,wh=1.8,cornice=1,balc=1))
    out['ibiza']=lambda:street('c_ibiza','Ibiza',156,[
        A(w=15,fl=2,st='b',door=('v:dc10','DC-10'),sign='DC-10',sc='#ff3b2e',x=plane),A(w=7,fl=2,st='a',door=('shop:drip','Boutique'),sign='BALENCI-GONE',sc='#ffffff',o=A(awn='#1c1c20')),A(w=18,fl=2,st='c',door=('v:amnesia','Amnesia'),sign='AMNESIA',sc='#8a5cff'),A(w=6,fl=3,st='a',shop=1),A(w=20,fl=2,st='c',door=('v:unvrs','[UNVRS]'),sign='[UNVRS]',sc='#9ab0ff',x=domef,o=A(wall='plain',c='#dfe4ee')),A(w=8,fl=2,st='a',door=('v:villa','Villa afters'),sign=''),A(w=17,fl=2,st='c',door=('v:hi','Hï Ibiza'),sign='HÏ',sc='#2affd6',o=A(wall='panel',c='#2a2c34',trim='#3a3c44')),A(w=8,fl=3,st='a',door=('travel','Departures'),sign='ES CODOLAR AIR',sc='#ffd166'),A(w=22,fl=2,st='c',door=('v:ushuaia','Ushuaïa'),sign='USHUAÏA',sc='#ff5a3d',x=hotelf),A(w=16,fl=2,st='b',door=('v:f528','528 Ibiza'),sign='528',sc='#ffb45e'),A(w=16,fl=2,st='a',door=('v:destino','Destino'),sign='DESTINO',sc='#ff8f5a',x=slide),
        A(s=1,w=14,fl=2,st='a',door=('home','Your finca'),sign=''),A(s=1,w=8,fl=2,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=20,fl=2,st='a',door=('v:pacha','Pacha'),sign='PACHA',sc='#ff1f3d',o=A(sp=4)),A(s=1,w=9,fl=2,st='b',shop=1,sign='BOCADILLO DAMAGE',sc='#ffd166',o=A(awn='#ff8fab')),A(s=1,w=16,fl=2,st='c',door=('v:chinois','Chinois'),sign='CHINOIS',sc='#ff2e4a',o=A(wall='panel',c='#8a1f2a',trim='#ffc46a')),A(s=1,w=16,fl=1,st='a',door=('v:obeach','O Beach'),sign='O BEACH',sc='#ff5a8a',x=slide),A(s=1,w=8,fl=3,st='a',shop=1,sign='LOUIS FUTON',sc='#ffd28a',o=A(awn='#6b4a34')),A(s=1,w=16,fl=2,st='b',door=('v:solidgrooves','Solid Grooves'),sign='SOLID GROOVES',sc='#ffd400'),A(s=1,w=22,fl=2,st='b')],FIN,SET,
        acc='#ff8f5a',acc2='#ff3d9a',tree=('palm',6.6),cars=[(-60,-1,'#f4f4f0'),(-20,1,'#2f6fb0'),(30,-1,'#ffd166'),(58,1,'#c23b2e')],scoot=[(-48,1,'#ff8fab'),(-46.8,1,'#46c6e8'),(8,-1,'#ffd166'),(44,1,'#ffffff')],bench=[(-30,-1),(20,1),(62,-1)],cafe=[(-24,1,'#ff8fab'),(-20,1,'#ffffff')],ads=[(-36,-1,0),(40,1,1)],spawn=-52,lit=.6,pavem=('stone','#d8c4a0'),lampc='#ffc98a',far=lambda k,L,a,b:(hill_town(k,-64,-112),hills(['#8a9a5a','#7a8a50','#a5a06a'],5,(6,18),96,150,18,'leaf')(k,L,a,b),sea(k,46,220)))
    PS=A(a=A(wall='plaster',c='#f2e4d0',trim='#ffffff',frame='#2a2a2c',gh=3.5,sp=3.4,wn=2.2,wh=1.2,fh=3),b=A(wall='stone',c='#d8a87a',trim='#f4ede0',frame='#4a3a2c',gh=3.5,sp=3.4,wn=2,wh=1.2),c=A(wall='plaster',c='#e8937a',trim='#fff4e8',frame='#ffffff',gh=3.5,sp=3.,wn=1.6,wh=1.3),d=A(wall='brick',c='#e8d8c0',trim='#c9b79a',frame='#2a2a2c',gh=4,sp=2.8,wn=1.8,wh=1.6))
    out['palmsprings']=lambda:street('c_palmsprings','Palm Springs & the desert',146,[
        A(w=13,fl=1,st='b',door=('v:garage','Backyard party'),sign='THE GARAGE',sc='#ffb45e'),A(w=11,fl=1,st='a',door=('home','Home'),sign=''),A(w=17,fl=2,st='d',door=('v:school','Homecoming'),sign='PALM DESERT HIGH',sc='#3aa0ff'),A(w=11,fl=2,st='d',door=('academy','The Academy'),sign='THE ACADEMY',sc='#ffd28a',o=A(c='#d8c4a0')),A(w=11,fl=1,st='c',door=('v:ilsogno','Il Sogno'),sign='IL SOGNO',sc='#ffcf8a',shop=1,o=A(awn='#8a2f3f',wall='plaster',c='#e6d5b8')),A(w=8,fl=1,st='a',door=('shop:drip','Boutique'),sign='DOLCE & BANANA',sc='#ffe14d',o=A(awn='#1c1c20')),A(w=20,fl=3,st='a',door=('v:splash','Splash House'),sign='SPLASH HOUSE',sc='#46c6e8',x=slide,o=A(balc=1,trim='#ff9a76')),A(w=14,fl=1,st='c',door=('v:reforma','Reforma'),sign='REFORMA',sc='#2ee6a0',o=A(c='#2f6a54')),A(w=8,fl=1,st='a',door=('travel','PSP Airport'),sign='PSP DEPARTURES',sc='#ffd166'),
        A(s=1,w=22,fl=1,st='a',door=('v:splashafters','Splash afters'),sign='AIR MUSEUM',sc='#7ad7ff',x=hangar,o=A(wall='corr',c='#9aa2aa')),A(s=1,w=9,fl=1,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=14,fl=1,st='b',door=('v:duneroom','Dune Room'),sign='DUNE ROOM',sc='#ff8a3d',o=A(c='#c98a5a')),A(s=1,w=9,fl=1,st='c',shop=1,sign='DATE SHAKE MAFIA',sc='#ffd28a',o=A(awn='#46b6c8')),A(s=1,w=22,fl=1,st='a',door=('v:yuma','Yuma Tent'),sign='COACHELLA',sc='#ff7a3d',x=lambda k,x0,x1,z,f:([k.lathe((x0+x1)/2+q*5.4,3.4,z-f*9,[(5.8,0),(2.4,2.6),(.2,5)],'fabric','#f4ede0' if q else '#ff9a5a',12) for q in(-1,0,1)],[k.cyl(x1-3,0,z-f*22,.3,13,'metal','#e8e8ec',8)],[k.tube((x1-3+math.cos(a)*9,13+math.sin(a)*9,z-f*22),(x1-3+math.cos(a+.4)*9,13+math.sin(a+.4)*9,z-f*22),.16,'glow','#ff8fd0',6,e=1.4) for a in np.arange(0,2*pi,.4)],[k.tube((x1-3,13,z-f*22),(x1-3+math.cos(a)*9,13+math.sin(a)*9,z-f*22),.07,'plain','#ffffff',5) for a in np.arange(0,2*pi,.4)])),A(s=1,w=26,fl=1,st='c'),A(s=1,w=20,fl=1,st='a')],PS,SET,
        acc='#ff9a5a',acc2='#46c6e8',tree=('palm',8.4),cars=[(-50,-1,'#ffd1dc'),(-14,1,'#46b6c8'),(26,-1,'#f4f4f0'),(50,1,'#1c1c20')],bench=[(-34,-1),(12,1)],cafe=[(-9.5,-1,'#8a2f3f'),(-5.6,-1,'#8a2f3f')],ads=[(-30,1,2),(38,-1,3)],spawn=-40,pavem=('concrete','#e0d0b8'),lampc='#ffd0a0',far=hills(['#b5785a','#a56a50','#c98a68','#8a5a4a'],3,(16,44),72,140,22))
    LA=A(a=A(wall='plaster',c='#e8d0b8',trim='#f4ede0',frame='#2a2a2c',gh=4,sp=3,wn=1.6,wh=1.6),b=A(wall='brick',c='#a56a52',trim='#d8c4a0',frame='#1c1c1e',gh=4,sp=2.8,fire=1),c=A(wall='concrete',c='#6a6c72',trim='#8a8c92',frame='#1c1c1e',gh=4.2,sp=3.2,wn=2),d=A(wall='panel',c='#1c1c24',trim='#2a2a34',frame='#0c0c0e',gh=4.4,sp=3.2))
    out['la']=lambda:street('c_la','Los Angeles',118,[
        A(w=12,fl=1,st='b',door=('v:blindtiger','Blind Tiger',A(c='#3a1010',lc='#ff2a2a')),sign='',o=A(c='#4a2a26')),A(w=14,fl=2,st='d',door=('v:spotlight','Spotlight'),sign='SPOTLIGHT',sc='#ff2e63'),A(w=8,fl=2,st='a',door=('shop:drip','Boutique'),sign='OFF-WHY?',sc='#ffffff',o=A(awn='#1c1c20')),A(w=20,fl=3,st='d',door=('v:academy','Academy'),sign='ACADEMY',sc='#29ff6a'),A(w=9,fl=3,st='b',shop=1,sign='$24 SMOOTHIE',sc='#ffd1dc'),A(w=14,fl=2,st='a',door=('home','Your apartment'),sign=''),A(w=20,fl=2,st='c'),A(w=20,fl=4,st='b'),
        A(s=1,w=14,fl=3,st='a',shop=1,sign='DISPENSARY OF REGRET',sc='#6fff8a'),A(s=1,w=16,fl=2,st='d',door=('v:sound','Sound Nightclub'),sign='SOUND',sc='#8a5cff'),A(s=1,w=9,fl=2,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=16,fl=1,st='a',shop=1,sign='CELEBRITY VAPES',sc='#ff8fd0'),A(s=1,w=9,fl=3,st='c',door=('travel','LAX'),sign='LAX-ISH',sc='#ffd166'),A(s=1,w=20,fl=2,st='b'),A(s=1,w=20,fl=3,st='a'),A(s=1,w=14,fl=2,st='c')],LA,NIGHT,
        acc='#ff3d9a',acc2='#8a5cff',tree=('palm',9.4),cars=[(-40,1,'#1c1c20'),(-6,-1,'#f4f4f0'),(20,1,'#c23b2e'),(36,-1,'#2a2a30')],bench=[(4,1)],ads=[(-32,-1,4),(-20,1,5),(24,-1,0)],spawn=-30,pavem=('concrete','#8a8a8e'),lampc='#ffb070',lw=190,wet=.0,far=both(back(['#3a4250','#2e3440','#4a4a5a'],(14,58),22,(9,16),(46,96),4),hills(['#2a2e38','#1e222c'],7,(14,34),120,170,16)))
    MI=A(a=A(wall='plaster',c='#ffc9d8',trim='#ffffff',frame='#ffffff',gh=4,sp=2.8,wn=1.7,wh=1.4,band=1),b=A(wall='plaster',c='#a8e6e0',trim='#ffffff',frame='#ffffff',gh=4,sp=2.8,wn=1.7,wh=1.4,band=1),c=A(wall='plaster',c='#ffe9b8',trim='#ff8fab',frame='#ffffff',gh=4,sp=2.8,wn=1.7,wh=1.4,band=1),d=A(wall='corr',c='#8a5a6a',trim='#ff5ab0',frame='#1c1c1e',gh=4.6,sp=4,wn=2))
    deco=lambda c:(lambda k,x0,x1,z,f:(k.box((x0+x1)/2-1,3.6,min(z,z+f*.5),(x0+x1)/2+1,13.5,max(z,z+f*.5),'plaster','#ffffff',1.5),k.strip(((x0+x1)/2-1.1,3.8,z+f*.5),((x0+x1)/2-1.1,13.4,z+f*.5),c,50,.05),k.strip(((x0+x1)/2+1.1,3.8,z+f*.5),((x0+x1)/2+1.1,13.4,z+f*.5),c,50,.05)))
    out['miami']=lambda:street('c_miami','Miami',104,[
        A(w=18,fl=2,st='d',door=('v:space','Club Space'),sign='CLUB SPACE',sc='#ff8fab'),A(w=10,fl=3,st='a',door=('home','Your apartment'),sign='',x=deco('#ff5ab0')),A(w=9,fl=3,st='b',door=('shop:drip','Boutique'),sign='VERSARCHIE',sc='#ffd28a'),A(w=12,fl=3,st='c',shop=1,sign='CRYPTO BRUNCH',sc='#2affd6',x=deco('#2ad1ff')),A(w=9,fl=2,st='a',door=('travel','MIA'),sign='MIA-MI GONE',sc='#ffd166'),A(w=18,fl=3,st='b',x=deco('#ff5ab0')),A(w=22,fl=3,st='c'),
        A(s=1,w=20,fl=2,st='d',door=('v:factorytown','Factory Town'),sign='FACTORY TOWN',sc='#ffb45e',o=A(wall='brick',c='#8a5040')),A(s=1,w=9,fl=2,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=14,fl=3,st='a',shop=1,sign='LAMBO RENTAL (HOURLY)',sc='#ff5ab0'),A(s=1,w=14,fl=3,st='c',x=deco('#2affd6')),A(s=1,w=20,fl=3,st='b'),A(s=1,w=20,fl=3,st='a',x=deco('#ff5ab0'))],MI,NIGHT,
        acc='#ff5ab0',acc2='#2affd6',tree=('palm',8),cars=[(-34,1,'#ffe14d'),(-2,-1,'#ff5ab0'),(22,1,'#f4f4f0')],bench=[(-20,-1),(14,1)],cafe=[(-1,-1,'#ff8fab')],ads=[(18,-1,6),(-10,1,1)],spawn=-28,pavem=('tile','#d8b8c0'),lampc='#ff9ad0',lw=190,far=both(back(['#2e3a50','#3a4a64','#4a3a5a'],(18,70),20,(9,15),(44,90),9),lambda k,L,a,b:sea(k,40,240,'#12405a')))
    NY=A(a=A(wall='brick',c='#8a4a3a',trim='#c9b79a',frame='#1c1c1e',gh=4,sp=2.3,wn=1.05,wh=1.8,fire=1,ac=1,roof='water'),b=A(wall='brick',c='#6b4238',trim='#a5937a',frame='#e8e0d0',gh=4,sp=2.3,wn=1.05,wh=1.8,ac=1),c=A(wall='brick',c='#b5937a',trim='#d8c4a0',frame='#1c1c1e',gh=4,sp=2.4,wn=1.1,wh=1.8,fire=1),d=A(wall='corr',c='#7a3a30',trim='#4a4a50',frame='#1c1c1e',gh=5,sp=4,wn=2.6))
    out['newyork']=lambda:street('c_newyork','New York',104,[
        A(w=20,fl=2,st='d',door=('v:pachany','Pacha New York'),sign='PACHA NEW YORK',sc='#ff1f3d'),A(w=9,fl=5,st='a',door=('home','Your walk-up'),sign=''),A(w=8,fl=4,st='b',door=('shop:drip','Boutique'),sign='SUPREAM',sc='#ffffff',o=A(awn='#a5182a')),A(w=10,fl=5,st='c',shop=1,sign='$1.50 SLICE ($6)',sc='#ffd166'),A(w=8,fl=4,st='a',door=('travel','JFK'),sign='JFK SHUTTLE',sc='#ffd166'),A(w=12,fl=5,st='b'),A(w=14,fl=4,st='c'),A(w=20,fl=5,st='a'),
        A(s=1,w=18,fl=3,st='b',door=('v:basementny','The Basement',A(lc='#ff2a2a')),sign='BASEMENT',sc='#ff2a2a'),A(s=1,w=9,fl=4,st='c',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=10,fl=5,st='a',shop=1,sign='BODEGA CAT DELI',sc='#6fff8a',o=A(awn='#c23b2e')),A(s=1,w=14,fl=5,st='b'),A(s=1,w=12,fl=4,st='c'),A(s=1,w=20,fl=5,st='a'),A(s=1,w=18,fl=4,st='b')],NY,NIGHT,
        acc='#ff3b2e',acc2='#ffd166',tree=('oak',6,'#5a6a34'),cars=[(-30,1,'#ffcc22'),(-4,-1,'#ffcc22'),(18,1,'#1c1c20'),(34,-1,'#ffcc22')],bench=[(-16,1)],ads=[(26,1,4)],spawn=-26,pavem=('concrete','#8a8a8c'),lampc='#ffc080',lw=200,far=back(['#2e3440','#3a3e4c','#4a4650','#26303e'],(24,96),34,(9,17),(30,90),12))
    TU=A(a=A(wall='planks',c='#9a7a58',trim='#c9b79a',frame='#5a4632',gh=3.8,sp=3.4,wn=1.6,wh=1.4,cornice=0,roof='tile'),b=A(wall='plaster',c='#e8dcc6',trim='#f4ede0',frame='#6b5136',gh=3.8,sp=3.4,wn=1.5,wh=1.4),c=A(wall='stone',c='#c9b99a',trim='#d8c9ac',frame='#5a4632',gh=3.8,sp=3.4,wn=1.3,wh=1.4))
    out['tulum']=lambda:street('c_tulum','Tulum',96,[
        A(w=22,fl=1,st='c',door=('v:zamna','Zamna'),sign='ZAMNA',sc='#2affc8',x=jung),A(w=9,fl=1,st='a',door=('shop:drip','Boutique'),sign='CHAKRA KHAN',sc='#ffd28a',shop=1),A(w=9,fl=2,st='b',door=('home','Your cabaña'),sign='',x=jung),A(w=9,fl=1,st='b',shop=1,sign='CACAO & CONSEQUENCES',sc='#ffb45e'),A(w=9,fl=1,st='a',door=('travel','Airport van'),sign='COLECTIVO TO CUN',sc='#ffd166'),A(w=26,fl=1,st='c',x=jung),
        A(s=1,w=22,fl=1,st='b',door=('v:papaya','Beach club'),sign='FULL MOON BEACH',sc='#ff9a5a',x=slide),A(s=1,w=9,fl=1,st='a',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=14,fl=1,st='c',shop=1,sign='$38 CEVICHE',sc='#ff8fab'),A(s=1,w=20,fl=1,st='b',x=jung),A(s=1,w=24,fl=1,st='a',x=jung)],TU,SET,
        acc='#ff9a5a',acc2='#2affc8',roadm=('sand','#cbb291'),pavem=('sand','#d8c4a0'),lines=0,tree=('palm',7),cars=[(24,1,'#e8dcc6')],scoot=[(-20,1,'#ffd166'),(-18.6,1,'#2affc8'),(10,-1,'#ff8fab')],bench=[(-6,-1)],cafe=[(2,1,'#e8dcc6')],spawn=-24,lamp='globe',lampc='#ffb870',lh=2.8,lw=90,far=lambda k,L,a,b:([k.box(-60-i*0,i*3,-70-26+i*3.4,-60+44-i*0-2*i,i*3+3,-70+26-i*3.4,'stone','#b8a888',4) for i in range(7)] if 0 else [k.box(-48-(22-i*2.6),i*3,-72-(22-i*2.6),-48+(22-i*2.6),i*3+3,-72+(22-i*2.6),'stone','#b8a888',4) for i in range(7)],sea(k,38,240,'#2fb0b0'),[k.tree(k.rng.uniform(-90,90),k.rng.choice((-1,1))*k.rng.uniform(26,34),k.rng.uniform(8,12),k.rng.choice(('palm','oak'))) for _ in range(26)]))
    EU=lambda c1,c2,c3,**o:A(a=A(wall='plaster',c=c1,trim='#f0e8da',frame='#f4f0e8',gh=4.2,sp=2.5,wn=1.1,wh=1.9,band=1,base='#8a8580',**o),b=A(wall='plaster',c=c2,trim='#f0e8da',frame='#f4f0e8',gh=4.2,sp=2.5,wn=1.1,wh=1.9,band=1,base='#8a8580',**o),c=A(wall='brick',c=c3,trim='#d8c9ac',frame='#e8e0d0',gh=4.2,sp=2.5,wn=1.1,wh=1.9,**o),d=A(wall='concrete',c='#8a8a88',trim='#6a6a6a',frame='#1c1c1e',gh=4.6,sp=3.4,wn=2))
    out['berlin']=lambda:street('c_berlin','Berlin',104,[
        A(w=26,fl=1,st='d',door=('v:berghain','Berghain',A(c='#3a3a3c',lc='#e8eeff')),sign='',x=blockf),A(w=9,fl=5,st='a',door=('home','Your Altbau'),sign=''),A(w=9,fl=5,st='b',door=('shop:drip','Boutique'),sign='ALL BLACK EVERYTHING',sc='#ffffff'),A(w=10,fl=4,st='c',shop=1,sign='SPÄTI 24/8',sc='#ffd166'),A(w=9,fl=5,st='a',door=('travel','BER'),sign='BER (OPEN, FINALLY)',sc='#ffd166'),A(w=16,fl=5,st='b'),A(w=20,fl=5,st='a'),
        A(s=1,w=18,fl=2,st='d',door=('v:tresor','Tresor',A(lc='#ff2a2a')),sign='TRESOR',sc='#ff3b2e'),A(s=1,w=9,fl=5,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=9,fl=5,st='a',shop=1,sign='DÖNER KEBAB THERAPY',sc='#ff8f5a'),A(s=1,w=16,fl=5,st='c'),A(s=1,w=16,fl=5,st='a'),A(s=1,w=16,fl=5,st='b'),A(s=1,w=16,fl=4,st='c')],EU('#b8a890','#8a9488','#7a4a3c',balc=3),NIGHT,
        acc='#cfd8e8',acc2='#ff5a3d',tree=('oak',7,'#6a6a34'),cars=[(-20,1,'#4a6a8a'),(10,-1,'#e8e4da'),(32,1,'#3a3a3c')],bench=[(6,1)],ads=[],spawn=-22,pavem=('pavers','#8a8580'),lampc='#ffc890',lw=170,wet=.85,far=both(back(['#3a3e46','#46464c'],(12,26),24,(10,20),(28,80),21),lambda k,L,a,b:(k.lathe(30,0,-120,[(3.4,0),(1.6,30),(1.3,62)],'concrete','#a5a8ae',14),k.sphere(30,66,-120,6,'metal','#c9d2da',18),k.lathe(30,71,-120,[(.9,0),(.4,14),(.1,34)],'metal','#d84a3a',8),k.strip((30,72,-113),(30,72,-112.6),'#ff2a2a',0,.5))))
    def canal(k,L,a,b): 
        k.box(-L/2-26,.0,-2.6,L/2+26,.1,-2.4,'brick','#7a4a3c',2); k.box(-L/2-26,0,2.4,L/2+26,.1,2.6,'brick','#7a4a3c',2)
    out['amsterdam']=lambda:street('c_amsterdam','Amsterdam',98,[
        A(w=30,fl=1,st='c',door=('v:gashouder','Gashouder'),sign='GASHOUDER',sc='#ff5a3d',x=drum),A(w=6,fl=4,st='a',door=('home','Your canal house'),sign=''),A(w=6,fl=5,st='c',shop=1,sign='STROOPWAFEL DEALER',sc='#ffd166'),A(w=6,fl=4,st='b'),A(w=6,fl=5,st='c',door=('shop:drip','Boutique'),sign='GUCCHEAP',sc='#6fff8a'),A(w=7,fl=4,st='a'),A(w=6,fl=5,st='b'),A(w=6,fl=4,st='c'),A(w=6,fl=4,st='a'),A(w=9,fl=4,st='b'),A(w=10,fl=4,st='c'),
        A(s=1,w=16,fl=2,st='d',door=('v:shelter','Shelter'),sign='SHELTER',sc='#2ad1ff'),A(s=1,w=7,fl=4,st='c',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=6,fl=5,st='a'),A(s=1,w=7,fl=4,st='b',door=('travel','Schiphol'),sign='SCHIPHOL SPRINTER',sc='#ffd166'),*[A(s=1,w=6.2,fl=4+(i%2),st='abc'[i%3]) for i in range(10)]],EU('#4a5a52','#8a3a30','#6b3a2e',roof='gable'),NIGHT,
        acc='#ff8f5a',acc2='#2ad1ff',tree=('oak',6.4,'#7a7a34'),scoot=[(-30+i*5.3,(-1)**i,c) for i,c in enumerate(['#1c1c20','#c23b2e','#2f6fb0','#1c1c20','#e8c34a','#1c1c20','#4a8a5a','#1c1c20','#8a5cff'])],bench=[(-14,-1),(20,1)],spawn=-26,roadm=('pavers','#7a4a40'),lines=0,pavem=('pavers','#8a6a5c'),lamp='globe',lampc='#ffcf90',lh=3.2,lw=130,wet=.6,far=back(['#4a3a38','#3a3436','#5a4640'],(10,17),30,(6,10),(26,60),33))
    out['milano']=lambda:street('c_milano','Milano & the Riviera',104,[
        A(w=17,fl=3,st='c',door=('v:caposile','After Caposile'),sign='CAPOSILE',sc='#ff5a3d'),A(w=9,fl=5,st='a',door=('home','Your bilocale'),sign=''),A(w=9,fl=5,st='b',door=('shop:drip','Boutique'),sign='PRADUH',sc='#ffffff',o=A(awn='#1c2a24')),A(w=9,fl=5,st='a',shop=1,sign='LOUIS FUTON',sc='#ffd28a'),A(w=22,fl=1,st='a',door=('v:cocorico','Cocoricò'),sign='COCORICÒ',sc='#ff3df2',x=pyr),A(w=18,fl=5,st='b'),A(w=14,fl=5,st='a'),
        A(s=1,w=16,fl=3,st='d',door=('v:magazzini','Magazzini'),sign='MAGAZZINI',sc='#ffd400'),A(s=1,w=9,fl=5,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=10,fl=5,st='a',shop=1,sign='APERITIVO EMERGENCY',sc='#ff8a3d',o=A(awn='#c2502e')),A(s=1,w=9,fl=5,st='c',door=('travel','Linate'),sign='LINATE EXPRESS',sc='#ffd166'),A(s=1,w=16,fl=5,st='a'),A(s=1,w=16,fl=5,st='b'),A(s=1,w=24,fl=5,st='a')],EU('#e0b878','#d89a70','#a5664a',shut='#4a6a54',balc=2),NIGHT,
        acc='#ff8a3d',acc2='#ff3df2',tree=('oak',6),cars=[(-24,1,'#c23b2e'),(28,-1,'#e8e4da')],scoot=[(-8,-1,'#a8d8c0'),(-6.8,-1,'#c23b2e'),(12,1,'#ffd166')],cafe=[(-9.5,1,'#ff8a3d'),(-5.5,1,'#ff8a3d')],bench=[(16,-1)],spawn=-24,pavem=('stone','#a59a8c'),lampc='#ffca88',lw=190,wet=.3,far=back(['#6a5a4a','#5a4e44','#7a6650'],(14,26),28,(10,18),(28,74),41))
    def rome(k,L,a,b):
        for i in range(16): x=-96+i*12; k.box(x-1.6,0,-58,x+1.6,15,-54,'stone','#c9ae88',2.4); k.box(x-1.6,15,-58,x+10.6,19,-54,'stone','#c9ae88',2.4); [k.tube((x+6+math.cos(q)*4.4,11+math.sin(q)*4.4,-54.2),(x+6+math.cos(q+.35)*4.4,11+math.sin(q+.35)*4.4,-54.2),.5,'stone','#c9ae88',6) for q in np.arange(0,pi,.35)]
        k.lathe(46,18,-110,[(13,0),(13,8),(11.6,14),(8,19),(3,22),(1.4,22.4),(1.4,27),(0,30)],'stone','#d8c9ac',26); k.box(22,0,-128,70,18,-94,'stone','#d8c4a0',6)
        [k.tree(k.rng.uniform(-90,90),k.rng.choice((-1,1))*k.rng.uniform(24,46),k.rng.uniform(9,13),'pine') for _ in range(18)]; back(['#a57a5a','#b58a66','#8a6a54'],(10,20),20,(10,18),(28,50),51)(k,L,a,b)
    out['rome']=lambda:street('c_rome','Roma',100,[
        A(w=18,fl=3,st='a',door=('v:room26','Room 26'),sign='ROOM 26',sc='#b06aff'),A(w=10,fl=4,st='b',door=('home','Your old student flat'),sign=''),A(w=9,fl=4,st='a',door=('shop:drip','Boutique'),sign='FENDER',sc='#ffd28a',o=A(awn='#6b4a34')),A(w=11,fl=4,st='c',shop=1,sign='NONNA SAID NO',sc='#ffd166',o=A(awn='#8a2f22')),A(w=9,fl=4,st='b',door=('travel','Fiumicino'),sign='FCO TAXI (NO METER)',sc='#ffd166'),A(w=20,fl=4,st='a'),A(w=18,fl=4,st='b'),
        A(s=1,w=16,fl=2,st='c',door=('v:goa','Goa Club'),sign='GOA',sc='#ff5a2e'),A(s=1,w=9,fl=4,st='a',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=12,fl=4,st='b',shop=1,sign='VERSARCHIE',sc='#ffd28a'),A(s=1,w=18,fl=4,st='a'),A(s=1,w=18,fl=4,st='c'),A(s=1,w=22,fl=4,st='b')],EU('#d89a62','#c97a54','#b5704e',shut='#4a5a44',roof='tile'),SET,
        acc='#ff8a3d',acc2='#b06aff',tree=('cypress',6.5),cars=[(20,1,'#c23b2e')],scoot=[(-20,1,'#a8d8c0'),(-18.8,1,'#c23b2e'),(-17.6,1,'#f4f0e8'),(6,-1,'#ffd166')],cafe=[(-1,-1,'#8a2f22'),(3,-1,'#8a2f22')],bench=[(-10,-1),(14,1)],spawn=-24,roadm=('pavers','#6a6660'),lines=0,pavem=('pavers','#8a8278'),lamp='globe',lampc='#ffc480',lh=3.4,lw=110,far=rome)
    def bel(k,L,a,b): [k.box(-90+i*13,0,-74,-90+i*13+11,12+3*(i%3==0),-66,'stone','#b8a488',3) for i in range(14)]; k.grid((-140,-.2,-30),(280,0,0),(0,0,-34),'water','#3a5a6a',12,maxn=24); back(['#5a5a5c','#6a625a','#4a4a50'],(14,34),26,(12,22),(28,80),61)(k,L,a,b)
    out['belgrade']=lambda:street('c_belgrade','Beograd & Novi Sad',104,[
        A(w=20,fl=2,st='c',door=('v:drugstore','Drugstore',A(lc='#ff2a2a')),sign='DRUGSTORE',sc='#ff2a2a'),A(w=9,fl=5,st='a',door=('home',"Your aunt's flat"),sign=''),A(w=9,fl=4,st='b',door=('shop:drip','Boutique'),sign='ADIDADA',sc='#ffffff'),A(w=11,fl=4,st='a',shop=1,sign='ĆEVAPI O’CLOCK',sc='#ff8f5a',o=A(awn='#a5182a')),A(w=9,fl=5,st='b',door=('travel','Airport & bus'),sign='NIKOLA TESLA AIR',sc='#ffd166'),A(w=24,fl=2,st='c',door=('v:exit','EXIT Dance Arena'),sign='EXIT',sc='#ff5a2e',x=gate),A(w=18,fl=5,st='a'),
        A(s=1,w=18,fl=1,st='d',door=('v:sava2044','20/44'),sign='20/44 SPLAV',sc='#2ad1ff',o=A(wall='planks',c='#8a6a48')),A(s=1,w=9,fl=4,st='a',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=11,fl=5,st='b',shop=1,sign='RAKIJA FOR BREAKFAST',sc='#ffd28a'),A(s=1,w=18,fl=5,st='a'),A(s=1,w=18,fl=4,st='c'),A(s=1,w=24,fl=5,st='b')],EU('#c9b48a','#a5937a','#8a5a48',ac=1,balc=2),NIGHT,
        acc='#ff5a2e',acc2='#2ad1ff',tree=('oak',6.6),cars=[(-20,1,'#c9b48a'),(8,-1,'#8a2f2a'),(30,1,'#e8e4da')],cafe=[(5,-1,'#a5182a'),(1,-1,'#a5182a')],bench=[(-8,1)],spawn=-24,pavem=('pavers','#8a8278'),lampc='#ffb870',lw=190,far=bel)
    LO=A(a=A(wall='brick',c='#9a7a5a',trim='#f0e8da',frame='#f4f0e8',gh=4,sp=2.4,wn=1.05,wh=1.8,band=1),b=A(wall='brick',c='#7a4638',trim='#f0e8da',frame='#f4f0e8',gh=4,sp=2.4,wn=1.05,wh=1.8),c=A(wall='plaster',c='#e8e2d4',trim='#ffffff',frame='#1c1c1e',gh=4,sp=2.4,wn=1.05,wh=1.8,base='#d8d2c4'),d=A(wall='brick',c='#5a4a44',trim='#8a7a6a',frame='#1c1c1e',gh=5,sp=3,wn=1.8))
    out['london']=lambda:street('c_london','London',98,[
        A(w=20,fl=2,st='d',door=('v:fabric','fabric'),sign='fabric',sc='#9ab8ff'),A(w=8,fl=4,st='a',door=('home','Your flatshare'),sign=''),A(w=9,fl=4,st='c',door=('shop:drip','Boutique'),sign='STONE EYELAND',sc='#ffd400'),A(w=10,fl=3,st='b',shop=1,sign='THE LAST ORDERS',sc='#ffd28a'),A(w=8,fl=4,st='a',door=('travel','Heathrow'),sign='LHR (DELAYED)',sc='#ffd166'),A(w=16,fl=4,st='b'),A(w=22,fl=4,st='a'),
        A(s=1,w=16,fl=2,st='d',door=('v:fold','FOLD'),sign='FOLD',sc='#ffffff'),A(s=1,w=8,fl=4,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=10,fl=3,st='c',shop=1,sign='MEAL DEAL MAYFAIR',sc='#6fff8a'),A(s=1,w=18,fl=4,st='a'),A(s=1,w=18,fl=4,st='b'),A(s=1,w=24,fl=4,st='c')],LO,NIGHT,acc='#9ab8ff',acc2='#ff2a6d',tree=('oak',6.6),cars=[(-18,1,'#1c1c20'),(12,-1,'#1c1c20'),(30,1,'#c23b2e')],bench=[(2,1)],spawn=-22,pavem=('stone','#8a8a88'),lampc='#ffd0a0',lw=170,wet=.95,far=back(['#3a3e48','#46424a','#2e3440'],(12,60),28,(8,16),(30,96),71))
    out['montreal']=lambda:street('c_montreal','Montréal',84,[
        A(w=20,fl=3,st='c',door=('v:stereo','Stereo'),sign='STEREO',sc='#ffb85c'),A(w=9,fl=3,st='b',door=('home','Your triplex'),sign=''),A(w=9,fl=3,st='a',door=('shop:drip','Boutique'),sign='CANADA GEESE',sc='#ff3b2e'),A(w=10,fl=3,st='c',shop=1,sign='POUTINE AT 7AM',sc='#ffd166'),A(w=9,fl=3,st='b',door=('travel','YUL'),sign='YUL DEPARTS',sc='#ffd166'),A(w=18,fl=3,st='a'),
        A(s=1,w=16,fl=3,st='a'),A(s=1,w=9,fl=3,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=18,fl=3,st='c'),A(s=1,w=18,fl=3,st='a'),A(s=1,w=20,fl=3,st='b')],EU('#8a8a92','#a55a44','#7a4238',fire=1),NIGHT,acc='#ffb85c',acc2='#7fb3c8',tree=('oak',6.4,'#a5562e'),cars=[(-14,1,'#4a6a8a'),(16,-1,'#e8e4da')],bench=[(0,1)],spawn=-20,pavem=('concrete','#9a9a9c'),lampc='#ffc890',lw=170,wet=.4,far=back(['#3a4250','#4a4a54'],(18,60),24,(10,16),(34,90),81))
    out['barcelona']=lambda:street('c_barcelona','Barcelona',88,[
        A(w=24,fl=1,st='a',door=('v:brunchbcn','Brunch in the park'),sign='BRUNCH',sc='#ffd166',x=jung),A(w=10,fl=5,st='b',door=('home','Your piso'),sign=''),A(w=9,fl=5,st='a',door=('shop:drip','Boutique'),sign='LOEWE-KEY',sc='#ffd28a'),A(w=10,fl=5,st='b',shop=1,sign='PATATAS BRAVADO',sc='#ff8f5a',o=A(awn='#c2502e')),A(w=9,fl=5,st='a',door=('travel','El Prat'),sign='EL PRAT',sc='#ffd166'),A(w=22,fl=5,st='b'),
        A(s=1,w=20,fl=5,st='a'),A(s=1,w=9,fl=5,st='b',door=('shop:gear','Gear'),sign='KNOB & FADER',sc='#2ad1ff'),A(s=1,w=20,fl=5,st='a'),A(s=1,w=20,fl=5,st='b')],EU('#e8d0a0','#d8a888','#b5704e',shut='#6a8a7a',balc=1),DAY,acc='#ffd166',acc2='#ff8fab',tree=('oak',7),scoot=[(-10,1,'#c23b2e'),(-8.6,1,'#c23b2e'),(12,-1,'#46c6e8')],cafe=[(7,-1,'#c2502e'),(3,-1,'#c2502e')],bench=[(-6,-1),(16,1)],spawn=-18,pavem=('tile','#c9bca8'),lampc='#ffe0b0',lw=20,lit=.1,far=both(back(['#c9a888','#b8987a','#d8bfa0'],(16,28),26,(12,20),(28,70),91),hills(['#6a8a5a','#7a9a64'],8,(20,40),110,160,12,'leaf')))
    return out
CITY=C_()
