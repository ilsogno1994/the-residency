# Billy: sculpted as smooth-blended muscles, turned into a mesh, weighted to a small skeleton. She faces +z, shoulder at .8 m. She is a big dog.
import numpy as np, gzip, json, sys
from skimage.measure import marching_cubes
V=np.array; P=V
def cap(p,a,b,ra,rb):
    a,b=V(a,'f8'),V(b,'f8'); d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def ell(p,c,r): r=V(r,'f8'); q=(p-V(c,'f8')); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
def rb(p,c,h,r): q=np.abs(p-V(c,'f8'))-V(h,'f8')+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def sub(a,b,k): h=np.clip(.5-.5*(a+b)/k,0,1); return a*(1-h)+(-b)*h+k*h*(1-h)
HS=1.2; HC=V((0,1.0,.60))   # she has a big square head
def hd(p): return HC+(p-HC)/HS
def field(p0):
    p=p0; m=p.copy(); m[...,0]=np.abs(m[...,0])
    # trunk: deep chest, waist tucked right up, strong quarters
    d=ell(p,(0,.665,.27),(.158,.215,.25)); d=sm(d,cap(p,(0,.70,.12),(0,.735,-.26),.142,.108),.07); d=sm(d,ell(p,(0,.705,-.34),(.128,.142,.165)),.07)
    d=sm(d,ell(m,(.095,.60,.36),(.075,.11,.09)),.05)   # breast
    d=sm(d,ell(m,(.112,.70,.30),(.066,.15,.115)),.045) # shoulder blade muscle
    d=sm(d,ell(m,(.05,.80,.05),(.05,.035,.26)),.04)    # back muscles with a line between them
    # neck, arched and strong
    n=cap(p,(0,.80,.40),(0,.985,.575),.118,.092); n=sm(n,cap(p,(0,.70,.44),(0,.93,.62),.07,.062),.05); d=sm(d,n,.06)
    body=d; p=hd(p0); m=p.copy(); m[...,0]=np.abs(m[...,0])
    # head: broad skull, stop, square muzzle, cheeks
    h=ell(p,(0,1.072,.645),(.116,.094,.118)); h=sm(h,ell(m,(.062,1.04,.655),(.062,.066,.075)),.03); h=sm(h,rb(p,(0,1.036,.79),(.068,.054,.09),.036),.035); h=sm(h,ell(m,(.044,1.006,.835),(.036,.052,.055)),.022); h=sm(h,ell(m,(.045,1.128,.735),(.034,.018,.024)),.02)
    h=sub(h,ell(m,(.05,1.098,.762),(.02,.019,.018)),.014)   # eye sockets
    e=cap(m,(.072,1.135,.60),(.10,1.235,.585),.036,.008); e=sub(e,cap(m,(.080,1.165,.632),(.100,1.215,.612),.013,.004),.01); h=sm(h,e,.022)
    d=sm(body,h*HS,.05); p=p0; m=p.copy(); m[...,0]=np.abs(m[...,0])
    # front leg
    f=cap(m,(.128,.64,.30),(.134,.43,.245),.074,.05); f=sm(f,cap(m,(.134,.43,.245),(.134,.17,.285),.046,.031),.03); f=sm(f,cap(m,(.134,.17,.285),(.134,.07,.305),.032,.036),.02)
    paw=ell(m,(.134,.042,.338),(.05,.042,.07)); 
    for i in(-1,0,1): paw=sm(paw,ell(m,(.134+i*.029,.03,.392-.008*abs(i)),(.019,.028,.028)),.012)
    d=sm(d,sm(f,paw,.025),.045)
    # back leg: real thigh, real hock
    t=ell(m,(.108,.60,-.33),(.068,.165,.125)); t=sm(t,cap(m,(.122,.60,-.30),(.134,.415,-.225),.088,.054),.04); t=sm(t,cap(m,(.134,.415,-.225),(.134,.235,-.445),.05,.03),.03); t=sm(t,cap(m,(.134,.235,-.445),(.134,.08,-.415),.031,.032),.018)
    paw=ell(m,(.134,.04,-.375),(.046,.04,.066)); 
    for i in(-1,0,1): paw=sm(paw,ell(m,(.134+i*.027,.029,-.325-.008*abs(i)),(.018,.027,.026)),.012)
    d=sm(d,sm(t,paw,.022),.045)
    # tail: a whip
    q=cap(p,(0,.775,-.46),(0,.80,-.64),.034,.024); q=sm(q,cap(p,(0,.80,-.64),(0,.90,-.80),.024,.016),.02); q=sm(q,cap(p,(0,.90,-.80),(0,1.04,-.88),.016,.006),.015); return sm(d,q,.03)
def jaw(p): p=hd(p); m=p.copy(); m[...,0]=np.abs(m[...,0]); return HS*sm(rb(p,(0,.968,.77),(.054,.019,.082),.018),ell(p,(0,.975,.69),(.058,.034,.055)),.02)
def mesh(f,lo,hi,s):
    ax=[np.arange(l,h+s,s) for l,h in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=np.zeros(G.shape[:3],'f4')
    for i in range(len(ax[0])): D[i]=f(G[i])
    v,t,n,_=marching_cubes(D,0,spacing=(s,)*3); v+=V(lo); e=.004; n=np.stack([f(v+V(o)*e)-f(v-V(o)*e) for o in np.eye(3)],1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (c*n[t[:,0]]).sum()<0: t=t[:,::-1]
    return v,n,t
# joints: name, parent, position. weights come from distance to the bone's segment
J=[('hips',-1,(0,.72,-.34)),('spine',0,(0,.74,-.02)),('chest',1,(0,.72,.26)),('neck',2,(0,.84,.42)),('head',3,(0,1.0,.60)),('jaw',4,(0,.984,.708)),
   ('tail1',0,(0,.775,-.45)),('tail2',6,(0,.80,-.64)),('tail3',7,(0,.90,-.80)),
   ('fl1',2,(.128,.66,.30)),('fl2',9,(.134,.43,.245)),('fl3',10,(.134,.15,.29)),('fr1',2,(-.128,.66,.30)),('fr2',12,(-.134,.43,.245)),('fr3',13,(-.134,.15,.29)),
   ('bl1',0,(.115,.68,-.33)),('bl2',15,(.134,.415,-.225)),('bl3',16,(.134,.235,-.445)),('br1',0,(-.115,.68,-.33)),('br2',18,(-.134,.415,-.225)),('br3',19,(-.134,.235,-.445))]
END={0:(0,.74,-.02),1:(0,.72,.26),2:(0,.80,.40),3:(0,1.0,.60),4:(0,1.04,.90),5:(0,.96,.90),6:(0,.80,-.64),7:(0,.90,-.80),8:(0,1.04,-.88),9:(.134,.43,.245),10:(.134,.15,.29),11:(.134,.03,.38),12:(-.134,.43,.245),13:(-.134,.15,.29),14:(-.134,.03,.38),15:(.134,.415,-.225),16:(.134,.235,-.445),17:(.134,.03,-.35),18:(-.134,.415,-.225),19:(-.134,.235,-.445),20:(-.134,.03,-.35)}
RAD={0:.15,1:.15,2:.19,3:.11,4:.145,6:.03,7:.022,8:.015,9:.08,10:.045,11:.045,12:.08,13:.045,14:.045,15:.10,16:.05,17:.042,18:.10,19:.05,20:.042}
def weights(v):
    W=np.zeros((len(v),len(J)))
    for j in RAD: d=np.maximum(0,cap(v,J[j][2],END[j],RAD[j],RAD[j])+.02); W[:,j]=1/(d+.012)**4
    for j in(9,10,11,15,16,17): W[v[:,0]<.0,j]=0
    for j in(12,13,14,18,19,20): W[v[:,0]>.0,j]=0
    o=np.argsort(-W,axis=1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); return o,w
v,n,t=mesh(field,(-.3,-.03,-.95),(.3,1.36,1.06),float(sys.argv[1]) if len(sys.argv)>1 else .0092); a,b,c=mesh(jaw,(-.12,.88,.56),(.12,1.05,.98),.007)
o,w=weights(v); q=hd(v); col=np.tile(V([.93,.875,.775]),(len(v),1)); 
# coat: warm shadow under the belly and on the ears, pink inside the ears, grey freckles on the muzzle
u=np.clip((.60-v[:,1])/.2,0,1)*(abs(v[:,0])<.12)*(np.abs(v[:,2])<.42); col*=1-.12*u[:,None]; ear=(q[:,1]>1.15)&(n[:,2]>.25)&(abs(q[:,0])>.06); col[ear]=[.80,.56,.52]
muz=(q[:,2]>.80)&(q[:,1]<1.035)&(q[:,1]>.98); g=(np.sin(v[:,1]*430)*np.sin(v[:,2]*400+v[:,0]*160))>.86; col[muz&g]=[.45,.38,.36]; lip=(q[:,2]>.72)&(q[:,1]<.985)&(q[:,1]>.945)&(n[:,1]<-.3); col[lip]=[.32,.20,.20]
nj=len(a); V_=np.concatenate([v,a]); N_=np.concatenate([n,b]); T_=np.concatenate([t,c+len(v)]); C_=np.concatenate([col,np.tile(V([.86,.79,.70]),(nj,1))]); O_=np.concatenate([o,np.tile([5,0,0,0],(nj,1))]); W_=np.concatenate([w,np.tile([1.,0,0,0],(nj,1))])
wi=np.round(W_*255).astype(int); wi[:,0]+=255-wi.sum(1)
B=[np.round(V_*20000).astype('<i2'),np.round(N_*127).astype('i1'),np.round(C_*255).astype('u1'),O_.astype('u1'),wi.astype('u1'),T_.astype('<u2' if len(V_)<65536 else '<u4')]
H=json.dumps(dict(nv=len(V_),ni=int(T_.size),u32=len(V_)>=65536,j=[[q[0],q[1],list(q[2])] for q in J])).encode(); H+=b' '*(-len(H)%4); body=b''.join(x.tobytes()+b'\0'*(-len(x.tobytes())%4) for x in B); open('../../test/world/p/billy.bin','wb').write(gzip.compress(len(H).to_bytes(4,'little')+H+body,9)); import os; print(len(V_),len(T_),os.path.getsize('../../test/world/p/billy.bin')//1024,'KB')
