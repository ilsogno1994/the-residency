# kit.py: a construction kit for rooms, streets and everything in them. Plans in metres, y up, z towards you.
import numpy as np, math, json, gzip, random
MAT=dict(tower=21,plaster=0,concrete=1,brick=2,planks=3,panel=4,tile=5,asphalt=6,stone=7,metal=8,corr=9,fabric=10,sand=11,leaf=12,pavers=13,marble=14,plain=15,glow=16,pulse=17,led=18,glass=19,water=20)
ALB={0:.75,1:.45,2:.5,3:.45,4:.35,5:.6,6:.16,7:.6,8:.35,9:.45,10:.4,11:.65,12:.3,13:.45,14:.75,15:.75}
def hexc(c):
    if not isinstance(c,str): return tuple(c)
    c=c.lstrip('#'); 
    if len(c)==3: c=''.join(x*2 for x in c)
    s=[int(c[i:i+2],16)/255 for i in(0,2,4)]; return tuple(s)
lin=lambda c:tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
class Kit:
    def __init__(s,id,x0,z0,x1,z1,floors=1,seed=None):
        s.id=id; s.P=[];s.N=[];s.C=[];s.M=[];s.I=[];s.nv=0; s.S=[]; s.rng=random.Random(seed or id); s.b=(x0,z0,x1,z1); s.res=.25; s.gw=int(round((x1-x0)/s.res)); s.gh=int(round((z1-z0)/s.res)); s.g=[np.zeros((s.gh,s.gw),'u1') for _ in range(floors)]; s.hgt=[np.zeros((s.gh,s.gw),'f4') for _ in range(floors)]
        s.lights=[]; s.wash=[]; s.fix=[]; s.A={}; s.signs=[]; s.rooms=[]; s.props=[]; s.floor=0; s.y=0; s.swp=[]
    # ---- raw mesh
    def add(s,p,n,i,mat,tint,e=None):
        p=np.asarray(p,'f4').reshape(-1,3); n=np.asarray(n,'f4').reshape(-1,3); k=len(p); s.P.append(p); s.N.append(n); s.C.append(np.tile(np.array(hexc(tint),'f4'),(k,1))); s.M.append(np.full(k,MAT[mat] if isinstance(mat,str) else mat,'u1')); s.I.append(np.asarray(i,'i4').reshape(-1,3)+s.nv); s.nv+=k; s.S.append(np.full(k,1. if e is None else e,'f4'))
    def grid(s,o,u,v,mat,tint,seg=.5,e=None,maxn=60):
        o,u,v=[np.array(x,'f4') for x in(o,u,v)]; nu=int(np.clip(math.ceil(np.linalg.norm(u)/seg),1,maxn)); nv=int(np.clip(math.ceil(np.linalg.norm(v)/seg),1,maxn)); a,b=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); p=o+a[...,None]*u+b[...,None]*v; n=np.cross(u,v); n/=np.linalg.norm(n)+1e-9; w=nu+1; I=[]
        for j in range(nv):
            for i in range(nu): q=j*w+i; I+=[(q,q+1,q+w+1),(q,q+w+1,q+w)]
        s.add(p,np.tile(n,((nu+1)*(nv+1),1)),I,mat,tint,e)
    def box(s,x0,y0,z0,x1,y1,z1,mat,tint,seg=.8,skip='',e=None,yaw=0):
        n0=s.nv; k=len(s.P); dx,dy,dz=x1-x0,y1-y0,z1-z0
        if 't' not in skip: s.grid((x0,y1,z1),(dx,0,0),(0,0,-dz),mat,tint,seg,e)
        if 'b' not in skip: s.grid((x0,y0,z0),(dx,0,0),(0,0,dz),mat,tint,seg,e)
        if 's' not in skip: s.grid((x0,y0,z1),(dx,0,0),(0,dy,0),mat,tint,seg,e)
        if 'n' not in skip: s.grid((x1,y0,z0),(-dx,0,0),(0,dy,0),mat,tint,seg,e)
        if 'e' not in skip: s.grid((x1,y0,z1),(0,0,-dz),(0,dy,0),mat,tint,seg,e)
        if 'w' not in skip: s.grid((x0,y0,z0),(0,0,dz),(0,dy,0),mat,tint,seg,e)
        if yaw: s.turn(k,((x0+x1)/2,(z0+z1)/2),yaw)
    def turn(s,k,c,yaw):
        cs,sn=math.cos(yaw),math.sin(yaw)
        for L in(s.P,s.N):
            for i in range(k,len(L)):
                a=L[i].copy(); ox,oz=(c if L is s.P else (0,0)); x,z=a[:,0]-ox,a[:,2]-oz; L[i][:,0]=x*cs+z*sn+ox; L[i][:,2]=-x*sn+z*cs+oz
    def rbox(s,x0,y0,z0,x1,y1,z1,mat,tint,r=.05,e=None):   # box with rounded edges
        r=min(r,(x1-x0)/2.01,(y1-y0)/2.01,(z1-z0)/2.01); c=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); h=np.array([x1-x0,y1-y0,z1-z0])/2
        for ax in range(3):
            for sg in(-1,1):
                u,v=(ax+1)%3,(ax+2)%3; pts=[];nn=[]
                ks=[(-1,1),(-1,.35),(1,.35),(1,1)]
                for a,na in ks:
                    for b,nb in ks:
                        # inner ring lies flat, outer ring bends to the 45 degree edge
                        ia,ib=na<1,nb<1; p=np.zeros(3); p[ax]=sg*h[ax] if ia and ib else sg*(h[ax]-r*.29*((not ia)+(not ib))*1.0); p[u]=a*((h[u]-r) if ia else (h[u]-r*.29)); p[v]=b*((h[v]-r) if ib else (h[v]-r*.29)); n=np.zeros(3); n[ax]=sg; n[u]=0 if ia else a*.95; n[v]=0 if ib else b*.95; n/=np.linalg.norm(n); pts.append(c+p); nn.append(n)
                I=[]
                for i in range(3):
                    for j in range(3): q=i*4+j; t=[(q,q+4,q+5),(q,q+5,q+1)]; I+=t if sg>0 else [(a_,c_,b_) for a_,b_,c_ in t]
                s.add(pts,nn,I,mat,tint,e)
    def cyl(s,x,y0,z,r,h,mat,tint,n=16,r2=None,cap='tb',e=None,seg=1.2,axis='y',smooth=True):
        r2=r if r2 is None else r2; m=max(1,int(math.ceil(h/seg))); a=np.linspace(0,2*math.pi,n+1); P=[];N=[];I=[]
        for j in range(m+1):
            t=j/m; rr=r+(r2-r)*t
            for q in a: P.append((math.cos(q)*rr,h*t,math.sin(q)*rr)); N.append((math.cos(q),(r-r2)/max(h,.01),math.sin(q)))
        for j in range(m):
            for i in range(n): q=j*(n+1)+i; I+=[(q,q+n+1,q+n+2),(q,q+n+2,q+1)]
        for f,yy,rr,ny in(('b',0,r,-1),('t',h,r2,1)):
            if f in cap and rr>.001:
                k=len(P); P.append((0,yy,0)); N.append((0,ny,0))
                for q in a: P.append((math.cos(q)*rr,yy,math.sin(q)*rr)); N.append((0,ny,0))
                for i in range(n): I.append((k,k+1+i,k+2+i) if ny<0 else (k,k+2+i,k+1+i))
        P=np.array(P);N=np.array(N); N/=np.linalg.norm(N,axis=1,keepdims=True)
        if axis=='x': P=P[:,[1,0,2]]*[1,1,-1]; N=N[:,[1,0,2]]*[1,1,-1]
        if axis=='z': P=P[:,[0,2,1]]*[1,-1,1]; N=N[:,[0,2,1]]*[1,-1,1]
        s.add(P+np.array([x,y0,z]),N,I,mat,tint,e)
    def tube(s,a,b,r,mat,tint,n=6,e=None):
        a,b=np.array(a,'f4'),np.array(b,'f4'); d=b-a; L=np.linalg.norm(d); d/=L; u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(d,u); P=[];N=[];I=[]; m=max(1,int(L/1.5))
        for j in range(m+1):
            for i in range(n+1): q=2*math.pi*i/n; k=u*math.cos(q)+w*math.sin(q); P.append(a+d*L*j/m+k*r); N.append(k)
        for j in range(m):
            for i in range(n): q=j*(n+1)+i; I+=[(q,q+n+1,q+n+2),(q,q+n+2,q+1)]
        s.add(P,N,[(x,z,y) for x,y,z in I],mat,tint,e)
    def sphere(s,x,y,z,r,mat,tint,n=16,e=None,sq=1,half=False):
        P=[];N=[];I=[]; m=n//2
        for j in range(m+1):
            t=(math.pi/2 if half else math.pi)*j/m
            for i in range(n+1): q=2*math.pi*i/n; k=(math.sin(t)*math.cos(q),math.cos(t),math.sin(t)*math.sin(q)); P.append((x+k[0]*r,y+k[1]*r*sq,z+k[2]*r)); N.append(k)
        for j in range(m):
            for i in range(n): q=j*(n+1)+i; I+=[(q,q+1,q+n+2),(q,q+n+2,q+n+1)]
        s.add(P,N,I,mat,tint,e)
    def lathe(s,x,y,z,prof,mat,tint,n=20,inside=False,e=None,a0=0,a1=2*math.pi):
        P=[];N=[];I=[]; pr=np.array(prof,'f4'); m=len(pr); d=np.gradient(pr,axis=0); nn=np.stack([d[:,1],-d[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; sg=-1 if inside else 1
        for j in range(m):
            for i in range(n+1): q=a0+(a1-a0)*i/n; P.append((x+math.cos(q)*pr[j,0],y+pr[j,1],z+math.sin(q)*pr[j,0])); N.append((sg*math.cos(q)*nn[j,0],sg*nn[j,1],sg*math.sin(q)*nn[j,0]))
        for j in range(m-1):
            for i in range(n): q=j*(n+1)+i; t=[(q,q+n+1,q+n+2),(q,q+n+2,q+1)]; I+=[(a,c,b) for a,b,c in t] if inside else t
        s.add(P,N,I,mat,tint,e)
    # ---- the walkable plan. bits: 1 walk, 2 tall solid, 4 goes up a floor, 8 goes down
    def _r(s,x0,z0,x1,z1):
        X,Z=s.b[0],s.b[1]; f=lambda a,o,m:int(np.clip(round((a-o)/s.res),0,m)); return slice(f(min(z0,z1),Z,s.gh),f(max(z0,z1),Z,s.gh)),slice(f(min(x0,x1),X,s.gw),f(max(x0,x1),X,s.gw))
    def walk(s,x0,z0,x1,z1,y=None,on=True):
        r=s._r(x0,z0,x1,z1); g=s.g[s.floor]
        if on: g[r]|=1; s.hgt[s.floor][r]=s.y if y is None else y
        else: g[r]&=0xFE
    def blk(s,x0,z0,x1,z1,tall=False,pad=.22):
        r=s._r(min(x0,x1)-pad,min(z0,z1)-pad,max(x0,x1)+pad,max(z0,z1)+pad); s.g[s.floor][r]&=0xFE
        if tall: r=s._r(x0,z0,x1,z1); s.g[s.floor][r]|=2
    def ramp(s,x0,z0,x1,z1,y0,y1,axis):   # height field across a rect; y0 at the low coordinate
        r=s._r(x0,z0,x1,z1); g=s.g[s.floor]; h=s.hgt[s.floor]; g[r]|=1; nz=r[0].stop-r[0].start; nx=r[1].stop-r[1].start; t=np.linspace(0,1,nz if axis=='z' else nx); v=y0+(y1-y0)*t; h[r]=np.repeat(v[:,None],nx,1) if axis=='z' else np.repeat(v[None],nz,0)
    # ---- rooms
    def room(s,name,x0,z0,x1,z1,h,floor=('concrete','#8a8a8a'),wall=('plaster','#cccccc'),ceil=('plaster','#999999'),doors=(),base='#222222',trim=None,label=None,seg=.5,walls='nsew',wall2=None):
        """doors: (side,centre,width[,height]). Walls get real thickness and framed openings."""
        y=s.y; T=.12; s.rooms.append(dict(n=name,l=label or name,r=[round(v,2) for v in(x0,z0,x1,z1)],h=round(y+h,2),f=s.floor,y=round(y,2)))
        if floor: s.grid((x0,y,z1),(x1-x0,0,0),(0,0,-(z1-z0)),floor[0],floor[1],.42,maxn=90)
        if ceil: s.grid((x0,y+h,z0),(x1-x0,0,0),(0,0,z1-z0),ceil[0],ceil[1],.9)
        s.walk(x0+.3,z0+.3,x1-.3,z1-.3)
        for sd in 'nsew':
            L0,L1=(x0,x1) if sd in 'ns' else (z0,z1); D=sorted([d for d in doors if d[0]==sd],key=lambda d:d[1]); cur=L0; segs=[]
            for d in D:
                a,b=d[1]-d[2]/2,d[1]+d[2]/2; dh=d[3] if len(d)>3 else 2.35; segs.append((cur,a,0,h)); 
                if dh<h: segs.append((a,b,dh,h))
                cur=b
                # the opening itself
                e=.32
                if sd=='n': s.walk(a+.1,z0-e,b-.1,z0+e)
                if sd=='s': s.walk(a+.1,z1-e,b-.1,z1+e)
                if sd=='w': s.walk(x0-e,a+.1,x0+e,b-.1)
                if sd=='e': s.walk(x1-e,a+.1,x1+e,b-.1)
                if walls and sd in walls:
                    f=.09; fc=trim or '#1a1a1c'
                    def fr(u0,u1,v0,v1):
                        if sd=='n': s.box(u0,y+v0,z0-T,u1,y+v1,z0+.05,'panel',fc,2)
                        if sd=='s': s.box(u0,y+v0,z1-.05,u1,y+v1,z1+T,'panel',fc,2)
                        if sd=='w': s.box(x0-T,y+v0,u0,x0+.05,y+v1,u1,'panel',fc,2)
                        if sd=='e': s.box(x1-.05,y+v0,u0,x1+T,y+v1,u1,'panel',fc,2)
                    fr(a-f,a,0,min(dh+f,h)); fr(b,b+f,0,min(dh+f,h)); 
                    if dh<h: fr(a,b,dh,dh+f)
            segs.append((cur,L1,0,h))
            if sd not in walls: continue
            for a,b,v0,v1 in segs:
                if b-a<.02: continue
                w=wall2 if wall2 and sd in wall2[2] else wall
                if sd=='n': s.grid((a,y+v0,z0),(b-a,0,0),(0,v1-v0,0),w[0],w[1],seg)
                if sd=='s': s.grid((b,y+v0,z1),(-(b-a),0,0),(0,v1-v0,0),w[0],w[1],seg)
                if sd=='w': s.grid((x0,y+v0,b),(0,0,-(b-a)),(0,v1-v0,0),w[0],w[1],seg)
                if sd=='e': s.grid((x1,y+v0,a),(0,0,b-a),(0,v1-v0,0),w[0],w[1],seg)
                if v0==0:
                    if base:
                        bh=.12;t=.03
                        if sd=='n': s.box(a,y,z0,b,y+bh,z0+t,'plain',base,3,'bn')
                        if sd=='s': s.box(a,y,z1-t,b,y+bh,z1,'plain',base,3,'bs')
                        if sd=='w': s.box(x0,y,a,x0+t,y+bh,b,'plain',base,3,'bw')
                        if sd=='e': s.box(x1-t,y,a,x1,y+bh,b,'plain',base,3,'be')
                    if sd=='n': r=s._r(a,z0-.25,b,z0)
                    if sd=='s': r=s._r(a,z1,b,z1+.25)
                    if sd=='w': r=s._r(x0-.25,a,x0,b)
                    if sd=='e': r=s._r(x1,a,x1+.25,b)
                    s.g[s.floor][r]|=2
    def light(s,x,y,z,c,w,sx=.5,sz=None,dir='down'): s.lights.append((x,y,z,lin(hexc(c)),w,sx,sz or sx,dir))
    def at(s,k,x,z,r=0,**o): s.A.setdefault(k,[]).append(dict(p=[round(x,2),round(s.y if 'y' not in o else o.pop('y'),2),round(z,2)],r=round(r,2),f=s.floor,**o))
    def sign(s,t,x,y,z,h,yaw=0,c='#ffffff',font='anton',kind='neon',w=None): s.signs.append(dict(t=t,p=[round(v,2) for v in(x,y,z)],h=h,r=round(yaw,3),c=c,f=font,k=kind,w=w))
    # ---- furniture
    def lamp(s,x,y,z,c='#ffd9a0',w=25,r=.09): s.sphere(x,y,z,r,'glow',c,8,e=2.2); s.light(x,y-.12,z,c,w,.25)
    def pendant(s,x,top,y,z,c='#ffcf8a',w=30,shade='#222'): s.tube((x,top,z),(x,y+.18,z),.012,'plain','#111',4); s.lathe(x,y,z,[(.03,.2),(.16,.1),(.22,0)],'metal',shade,12); s.sphere(x,y+.03,z,.07,'glow',c,8,e=2.5); s.light(x,y-.05,z,c,w,.3)
    def strip(s,a,b,c,w=0,r=.02,kind='pulse',e=1.6):
        s.tube(a,b,r,kind,c,5,e)
        if w: s.light((a[0]+b[0])/2,(a[1]+b[1])/2-.05,(a[2]+b[2])/2,c,w,max(.2,abs(a[0]-b[0])),max(.2,abs(a[2]-b[2])))
    def stool(s,x,z,c='#2a1c18'): y=s.y; s.cyl(x,y,z,.2,.03,'metal','#444',12,cap='t'); s.cyl(x,y,z,.03,.72,'metal','#777',8,cap=''); s.lathe(x,y+.7,z,[(.0,.11),(.15,.11),(.19,.07),(.18,0),(0,0)][::-1],'fabric',c,14); s.blk(x-.12,z-.12,x+.12,z+.12,pad=.1)
    def bottles(s,x0,x1,y,z,n,axis='x',depth=.0):
        cs=['#6fbf73','#c98a3a','#e8e2d0','#b23a3a','#5aa0d8','#d9c04a','#7a4bb0','#e07a30']
        for i in range(n):
            t=(i+.5)/n; p=x0+(x1-x0)*t+s.rng.uniform(-.02,.02); h=s.rng.uniform(.2,.3); c=s.rng.choice(cs); X,Z=(p,z) if axis=='x' else (z,p); s.lathe(X,y,Z,[(.036,0),(.036,h*.62),(.013,h*.78),(.013,h)],'glow',c,7,e=.25)
    def bar(s,x0,z0,x1,z1,face,c='#3a2418',top='#15110f',mat='panel',glow='#ffb45e',back=True,shelf=3,name='bar',w=70):
        """counter along the long side; face = side guests stand on (n s e w)"""
        y=s.y; s.rbox(x0,y,z0,x1,y+1.02,z1,mat,c,.03); o=.12; s.rbox(x0-o*(face!='e'),y+1.02,z0-o*(face!='s'),x1+o*(face!='w'),y+1.1,z1+o*(face!='n'),'marble',top,.03); s.blk(x0-.1,z0-.1,x1+.1,z1+.1)
        ax='x' if (x1-x0)>(z1-z0) else 'z'; L=(x1-x0) if ax=='x' else (z1-z0); d=1.15
        q=dict(n=(0,-1),s=(0,1),e=(1,0),w=(-1,0))[face]; gx=(x0 if q[0]<0 else x1); gz=(z0 if q[1]<0 else z1)
        if ax=='x': s.strip((x0+.1,y+.08,gz+q[1]*.03),(x1-.1,y+.08,gz+q[1]*.03),glow,12,.018,'glow',1.6)
        else: s.strip((gx+q[0]*.03,y+.08,z0+.1),(gx+q[0]*.03,y+.08,z1-.1),glow,12,.018,'glow',1.6)
        n=max(2,int(L/1.05))
        for i in range(n):
            t=(i+.5)/n
            if s.rng.random()<.75:
                X,Z=((x0+L*t),gz+q[1]*.55) if ax=='x' else (gx+q[0]*.55,z0+L*t); s.stool(X,Z)
        if back: # shelves behind
            if ax=='x':
                bz=(z0-d-.35) if q[1]>0 else (z1+d); s.box(x0,y,bz,x1,y+.95,bz+.35,mat,c,1); f=1 if q[1]>0 else -1; wz=bz if f>0 else bz+.35
                for k in range(shelf): sy=y+1.25+k*.42; s.box(x0+.1,sy,bz+.05,x1-.1,sy+.035,bz+.3,'glass' if 0 else 'marble',top,2); s.bottles(x0+.2,x1-.2,sy+.035,bz+.18,int(L/.13)); s.strip((x0+.15,sy-.02,bz+.18),(x1-.15,sy-.02,bz+.18),glow,w/shelf,.012,'glow',1.8)
                s.blk(x0,bz,x1,bz+.35); 
                for t in(.3,.72): s.at('barman',x0+L*t,(z0+bz+.35)/2 if q[1]>0 else (z1+bz)/2,0 if q[1]>0 else math.pi)
                s.at('bar',(x0+x1)/2,gz+q[1]*.75,math.pi if q[1]>0 else 0,n=name)
            else:
                bx=(x0-d-.35) if q[0]>0 else (x1+d); s.box(bx,y,z0,bx+.35,y+.95,z1,mat,c,1)
                for k in range(shelf): sy=y+1.25+k*.42; s.box(bx+.05,sy,z0+.1,bx+.3,sy+.035,z1-.1,'marble',top,2); s.bottles(z0+.2,z1-.2,sy+.035,bx+.18,int(L/.13),'z'); s.strip((bx+.18,sy-.02,z0+.15),(bx+.18,sy-.02,z1-.15),glow,w/shelf,.012,'glow',1.8)
                s.blk(bx,z0,bx+.35,z1)
                for t in(.3,.72): s.at('barman',(x0+bx+.35)/2 if q[0]>0 else (x1+bx)/2,z0+L*t,math.pi/2*q[0])
                s.at('bar',gx+q[0]*.75,(z0+z1)/2,-math.pi/2*q[0],n=name)
    def sofa(s,x,z,w=2.,yaw=0,c='#5a1f2a',seats=True):
        k=len(s.P); y=s.y; s.rbox(x-w/2,y+.1,z-.42,x+w/2,y+.42,z+.42,'fabric',c,.07); s.rbox(x-w/2,y+.35,z-.45,x+w/2,y+.86,z-.2,'fabric',c,.09)
        for q in(-1,1): s.rbox(x+q*(w/2)-.09+q*.02,y+.1,z-.42,x+q*(w/2)+.09+q*.02,y+.62,z+.42,'fabric',c,.07)
        n=max(1,round(w/.75)); 
        for i in range(n): a=x-w/2+w*i/n; s.rbox(a+.02,y+.4,z-.2,a+w/n-.02,y+.54,z+.4,'fabric',c,.06)
        s.turn(k,(x,z),yaw); cs,sn=abs(math.cos(yaw)),abs(math.sin(yaw)); hx,hz=(w/2+.1)*cs+.45*sn,(w/2+.1)*sn+.45*cs; s.blk(x-hx,z-hz,x+hx,z+hz)
        if seats:
            for i in range(n): a=-w/2+w*(i+.5)/n; s.at('seat',x+a*math.cos(yaw)+.12*math.sin(yaw),z-a*math.sin(yaw)+.12*math.cos(yaw),yaw)
    def table(s,x,z,r=.32,h=.45,c='#1c1a1a',mat='marble',stuff=True):
        y=s.y; s.cyl(x,y,z,.18,.02,'metal','#555',12,cap='t'); s.cyl(x,y,z,.03,h,'metal','#666',8,cap=''); s.cyl(x,y+h,z,r,.03,mat,c,20); s.blk(x-r*.7,z-r*.7,x+r*.7,z+r*.7,pad=.1)
        if stuff:
            for i in range(3): a=s.rng.uniform(0,6.3); s.cyl(x+math.cos(a)*r*.55,y+h+.03,z+math.sin(a)*r*.55,.03,.1,'glass',s.rng.choice(['#ffd9a0','#ff9a6b','#cfe8ff']),8,.036)
    def speaker(s,x,z,yaw=0,n=2,w=.75,d=.7,c='#0d0d0f'):
        k=len(s.P); y=s.y
        for i in range(n):
            h=.62 if i<n-1 or n==1 else .9; s.rbox(x-w/2,y,z-d/2,x+w/2,y+h-.02,z+d/2,'plain',c,.025); s.box(x-w/2+.05,y+.05,z+d/2,x+w/2-.05,y+h-.07,z+d/2+.012,'metal','#1b1b1e',2,'n')
            for q in([0] if i<n-1 or n==1 else [0,.36]): r=.24 if not q else .1; s.lathe(x,0,0,[(r,0),(r*.7,-.04),(r*.25,-.05),(0,-.02)],'plain','#26262b',16); P=s.P[-1]; N=s.N[-1]; yy,zz=P[:,1].copy(),P[:,2].copy(); P[:,1]=zz+y+h*.45+(q-.0)-(.1 if n>1 and i==n-1 else 0); P[:,2]=yy+z+d/2+.05; a,b=N[:,1].copy(),N[:,2].copy(); N[:,1]=b; N[:,2]=np.abs(a)+.2
            y+=h
        s.turn(k,(x,z),yaw); m=max(w,d)/2; s.blk(x-m,z-m,x+m,z+m)
    def booth(s,x,z,w=3.6,ph=.5,c='#101014',front=('panel','#17171b'),glow='#ff2e63',back=None,d=2.4,steps='w',table=1.02):
        """raised DJ booth facing +z; you walk up the steps at one side"""
        y=s.y; hw=w/2+.7; s.box(x-hw,y,z-d/2-.4,x+hw,y+ph,z+d/2,'panel',c,.7,'b'); s.walk(x-hw+.25,z-d/2-.2,x+hw-.25,z+.1,y+ph); r=s._r(x-hw,z+.1,x+hw,z+d/2); s.g[s.floor][r]&=0xFE
        # counter with decks
        ty=y+ph+table; cz=z+.62; s.rbox(x-w/2,y+ph,cz-.36,x+w/2,ty-.04,cz+.4,front[0],front[1],.03); s.rbox(x-w/2-.06,ty-.04,cz-.45,x+w/2+.06,ty,cz+.45,'plain','#0c0c0e',.02); s.strip((x-w/2+.05,y+ph+.25,cz+.42),(x+w/2-.05,y+ph+.25,cz+.42),glow,18,.02)
        for q in(-1,1):
            a=x+q*.42; s.rbox(a-.19,ty,cz-.24,a+.19,ty+.1,cz+.2,'plain','#141418',.015); s.cyl(a,ty+.1,cz-.05,.13,.018,'metal','#8d8f96',24); s.cyl(a,ty+.118,cz-.05,.05,.004,'glow','#19d3e6',16,e=.9); s.box(a-.12,ty+.1,cz+.1,a+.12,ty+.17,cz+.19,'plain','#0b0b0d',2); s.grid((a+.105,ty+.108,cz+.098),(-.21,0,0),(0,.056,.0),'glow','#2ad1ff',2,.8); s.cyl(a-.15,ty+.1,cz-.2,.02,.01,'glow','#3cff7a',8,e=1)
        s.rbox(x-.17,ty,cz-.24,x+.17,ty+.11,cz+.2,'plain','#101013',.015)
        for i in range(4):
            for j in range(4): s.cyl(x-.12+i*.08,ty+.11,cz-.02+j*.05,.012,.02,'metal','#c9c9d0',6)
            s.box(x-.128+i*.08,ty+.11,cz-.2,x-.112+i*.08,ty+.118,cz-.1,'glow','#3cff7a',2,e=.5)
        s.speaker(x-w/2-.42,z+.55,math.pi*.86,1,.5,.45); s.speaker(x+w/2+.42,z+.55,-math.pi*.86,1,.5,.45)
        n=max(1,round(ph/.18)); q=-1 if steps=='w' else 1
        for i in range(n): a=x+q*(hw+.28*(n-i)); s.box(min(a,x+q*hw),y,z-d/2-.4,max(a,x+q*hw),y+ph*(i+1)/(n+1),z-d/2+.7,'panel',c,1,'b')
        L=.28*n; xa,xb=(x-hw-L,x-hw+.3) if q<0 else (x+hw-.3,x+hw+L); s.ramp(xa,z-d/2-.2,xb,z-d/2+.6,0 if q<0 else ph,ph if q<0 else 0,'x'); s.hgt[s.floor][s._r(xa,z-d/2-.2,xb,z-d/2+.6)]+=y
        s.at('booth',x,z-.05,0,y=y+ph); s.boothp=(x,y+ph,z); s.at('decks',x,cz,0,y=ty)
    def truss(s,x0,z0,x1,z1,y,w=.3,c='#5c5f66'):
        a=np.array([x0,y,z0]);b=np.array([x1,y,z1]); d=b-a; L=np.linalg.norm(d); d/=L; sd=np.cross(d,(0,1,0)); o=[sd*w/2,-sd*w/2,np.array([0,w*.85,0])]
        for q in o: s.tube(a+q,b+q,.025,'metal',c,5)
        n=int(L/.6)
        for i in range(n): p,q=a+d*L*i/n,a+d*L*(i+1)/n; s.tube(p+o[0],q+o[2],.012,'metal',c,3); s.tube(p+o[1],q+o[2],.012,'metal',c,3); s.tube(p+o[0],q+o[1],.012,'metal',c,3)
    def mover(s,x,y,z,c=0): # a moving head: the game aims and colours the beam
        s.rbox(x-.13,y-.12,z-.13,x+.13,y,z+.13,'plain','#0c0c0e',.02); s.cyl(x,y-.42,z,.11,.3,'plain','#111114',12); s.cyl(x,y-.425,z,.085,.01,'glow','#fff',12,e=.3); s.fix.append([round(x,2),round(y-.42,2),round(z,2),c]); s.wash.append((x,y-.5,z))
    def ball(s,x,y,z,r=.35,top=None): s.sphere(x,y,z,r,'metal','#e8ecf2',20); s.at('ball',x,z,0,y=y,rad=r); top and s.tube((x,y+r,z),(x,top,z),.01,'plain','#222',4)
    def plant(s,x,z,h=1.6,kind='palm',pot='#c9b79a'):
        y=s.y
        if kind=='palm': 
            if pot: s.lathe(x,y,z,[(.18,0),(.26,.36),(.22,.38),(0,.33)],'plaster',pot,14); s.blk(x-.2,z-.2,x+.2,z+.2,pad=.12); y+=.33
            t=s.rng.uniform(0,6); s.tube((x,y,z),(x+.05,y+h*.55,z+.03),.035,'panel','#6b5136',6); s.fronds(x+.05,y+h*.55,z+.03,h*.62,11,t)
        else:
            if pot: s.rbox(x-.3,y,z-.3,x+.3,y+.5,z+.3,'plaster',pot,.04); s.blk(x-.3,z-.3,x+.3,z+.3)
            s.bush(x,y+.5+h*.3,z,h*.4)
    def fronds(s,x,y,z,L,n=12,t0=0,w=.13,droop=.75,c=None):
        for i in range(n):
            a=t0+2*math.pi*i/n+s.rng.uniform(-.15,.15); l=L*s.rng.uniform(.8,1.1); up=s.rng.uniform(.25,.8); P=[];N=[];I=[]; m=6; cc=c or s.rng.choice(['#4f7a3a','#5d8a42','#3f6b33','#6a9147'])
            for j in range(m+1):
                q=j/m; r=l*q*(1-.12*q); yy=y+l*(up*q-droop*q*q); ww=w*L*(math.sin(math.pi*min(1,q*.9+.1))**.7)*(1-q*.5); fold=.35*ww
                for k,sd in((0,-1),(1,0),(2,1)): P.append((x+math.cos(a)*r-math.sin(a)*ww*sd,yy-(fold if sd else 0),z+math.sin(a)*r+math.cos(a)*ww*sd)); N.append((-math.sin(a)*sd*.4+math.cos(a)*.2,1,math.cos(a)*sd*.4+math.sin(a)*.2))
            for j in range(m):
                for k in(0,1): q=j*3+k; I+=[(q,q+1,q+4),(q,q+4,q+3),(q,q+4,q+1),(q,q+3,q+4)]
            N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True); s.add(P,N,I,'leaf',cc)
    def bush(s,x,y,z,r,c=None,n=26):
        for i in range(n):
            a,b=s.rng.uniform(0,6.28),math.acos(s.rng.uniform(-.4,1)); d=np.array([math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)]); p=np.array([x,y,z])+d*r*s.rng.uniform(.55,1); u=np.cross(d,(0,1,.1)); u/=np.linalg.norm(u)+1e-6; v=np.cross(d,u); q=r*s.rng.uniform(.3,.5); cc=c or s.rng.choice(['#4f7a3a','#44692f','#5d8a42','#38592a']); P=[p-u*q*.5,p+v*q,p+u*q*.5,p-v*q]; s.add(P,[d]*4,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],'leaf',cc)
    def tree(s,x,z,h=6,kind='palm',c=None):
        y=s.y; s.blk(x-.15,z-.15,x+.15,z+.15,pad=.12)
        if kind=='palm':
            lean=s.rng.uniform(-.05,.05); m=8; pr=(x,y,z)
            for j in range(m): q=(j+1)/m; p=(x+lean*h*q*q,y+h*q,z+lean*.4*h*q); s.tube(pr,p,.17-.06*q,'panel','#8a7154' if j%2 else '#7a6248',9); pr=p
            s.fronds(*pr,h*.3+.8,16,s.rng.uniform(0,6),.09,.95); s.fronds(pr[0],pr[1]-.1,pr[2],h*.22+.6,9,1,.08,1.5,'#8a7a45')
        elif kind=='pine':
            s.tube((x,y,z),(x+.3,y+h*.8,z),.16,'panel','#6b4a35',8); 
            for i in range(5): s.bush(x+.3+s.rng.uniform(-1,1)*h*.18,y+h*(.82+.05*i%2),z+s.rng.uniform(-1,1)*h*.18,h*.17,'#3f6136',22)
        elif kind=='cypress':
            s.tube((x,y,z),(x,y+.6,z),.1,'panel','#5a4433',6); s.lathe(x,y+.4,z,[(.05,0),(h*.1,h*.12),(h*.105,h*.4),(h*.05,h*.8),(0,h)],'leaf','#2f4d2c',12)
        else:
            s.tube((x,y,z),(x,y+h*.45,z),.13,'panel','#5d4a3a',8)
            for i in range(7): a=i*.9; s.tube((x,y+h*.42,z),(x+math.cos(a)*h*.2,y+h*.68,z+math.sin(a)*h*.2),.05,'panel','#5d4a3a',5); s.bush(x+math.cos(a)*h*.22,y+h*(.7+.07*(i%3)),z+math.sin(a)*h*.22,h*.2,c,20)
    def bulbs(s,a,b,n=14,sag=.5,c='#ffd08a',w=16):
        a,b=np.array(a,'f4'),np.array(b,'f4'); pr=a
        for i in range(1,n+1):
            t=i/n; p=a+(b-a)*t; p[1]-=sag*4*t*(1-t); s.tube(pr,p,.008,'plain','#1a1a1a',3)
            if i<n: s.sphere(p[0],p[1]-.05,p[2],.04,'glow',c,6,e=3)
            pr=p
        m=(a+b)/2; s.light(m[0],m[1]-sag-.1,m[2],c,w,max(.4,abs(b[0]-a[0])*.8),max(.4,abs(b[2]-a[2])*.8))
    def rail(s,x0,z0,x1,z1,h=1.05,c='#2a2a2e',glass=False,y=None):
        y=s.y if y is None else y; L=math.hypot(x1-x0,z1-z0); n=max(1,int(L/1.3)); f=lambda t:(x0+(x1-x0)*t,z0+(z1-z0)*t)
        for i in range(n+1): a=f(i/n); s.tube((a[0],y,a[1]),(a[0],y+h,a[1]),.02,'metal',c,6)
        a,b=f(0),f(1); s.tube((a[0],y+h,a[1]),(b[0],y+h,b[1]),.028,'metal',c,8)
        for q in(.35,.7): s.tube((a[0],y+h*q,a[1]),(b[0],y+h*q,b[1]),.012,'metal',c,5)
    def flight(s,x0,z0,x1,z1,y0,y1,axis,c=('concrete','#777'),rail=True):
        """a straight staircase; y0 at the low coordinate end"""
        n=int(abs(y1-y0)/.18); up=y1>y0
        for i in range(n):
            t0,t1=i/n,(i+1)/n; yy=y0+(y1-y0)*((i+1)/n if up else i/n); lo=min(y0,y1)
            if axis=='z': s.box(x0,max(lo,yy-.5),z0+(z1-z0)*t0,x1,yy,z0+(z1-z0)*t1,c[0],c[1],1.2)
            else: s.box(x0+(x1-x0)*t0,max(lo,yy-.5),z0,x0+(x1-x0)*t1,yy,z1,c[0],c[1],1.2)
        s.ramp(x0,z0,x1,z1,y0,y1,axis)
    def poster(s,x,y,z,yaw,w=.7,h=1.,k='party'): s.signs.append(dict(t='',p=[round(v,2) for v in(x,y,z)],h=h,w=w,r=round(yaw,3),k='poster',s=s.rng.randrange(9999)))
