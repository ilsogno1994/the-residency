# 16 tileable surfaces, made from scratch: colour, and normal+roughness
import numpy as np
from PIL import Image
S=512; rg=np.random.default_rng(7); yy,xx=np.mgrid[0:S,0:S]/S
def fbm(beta=1.8,lo=1,hi=S/2,seed=None):
    r=np.random.default_rng(seed) if seed is not None else rg; f=np.fft.fftfreq(S)*S; k=np.hypot(*np.meshgrid(f,f)); a=np.where((k>=lo)&(k<=hi),1/np.maximum(k,1)**beta,0); z=np.fft.ifft2(np.fft.fft2(r.normal(size=(S,S)))*a).real; z-=z.mean(); return z/z.std()
def warp(im,dx,dy): X=((xx*S+dx)%S).astype(int);Y=((yy*S+dy)%S).astype(int); return im[Y,X]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cells(n,seed=1):   # tileable voronoi
    r=np.random.default_rng(seed); p=r.random((n,2)); d1=np.full((S,S),9.);d2=np.full((S,S),9.);idm=np.zeros((S,S),int)
    for i,(a,b) in enumerate(p):
        dx=np.abs(xx-a);dx=np.minimum(dx,1-dx);dy=np.abs(yy-b);dy=np.minimum(dy,1-dy);d=np.hypot(dx,dy); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); idm=np.where(m,i,idm); d1=np.where(m,d,d1)
    return d1,d2,idm
def tiles(nx,ny,off=0,gap=.02,bev=.03):
    v=yy*ny; r=np.floor(v); u=xx*nx+off*(r%2); c=np.floor(u); fu,fv=u-c,v-r; gx,gy=gap*nx/ny if nx<ny else gap,gap; e=np.minimum(np.minimum(fu,1-fu)/ (1/nx) / nx*1.0, np.minimum(fv,1-fv)); eu=np.minimum(fu,1-fu)*(ny/nx); ev=np.minimum(fv,1-fv); e=np.minimum(eu,ev); h=ss(gap,gap+bev,e); idn=(r*131+(c%nx)*17).astype(int); q=np.random.default_rng(3).random(100000); return h,q[idn%100000],q[(idn*7+13)%100000],fu,fv
L=[]
def put(h,val,col=None,rough=.8,ns=1.,var=None):
    """h height, val albedo multiplier around 1 (grey), col optional rgb"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*ns; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*ns; n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); c=np.repeat(val[...,None],3,2) if col is None else col*val[...,None]; r=rough if isinstance(rough,np.ndarray) else np.full((S,S),rough); L.append((np.clip(c,0,1),n,np.clip(r,.04,1)))
A,B2,Cc,D=fbm(1.9),fbm(1.2,8),fbm(.6,30),fbm(2.4,1,12)
put(A*.5+B2*.25,.86+.035*D+.02*A+.015*B2,rough=.86+.03*D,ns=1.1)                                           # 0 plaster
pit=ss(1.7,2.3,fbm(.7,14,seed=5)); st=ss(.4,1.8,fbm(2.2,1,20,seed=6)); put(A*.4-pit*2.5+B2*.2,.74+.07*D+.03*A-.22*pit-.09*st,rough=.72-.18*st+.1*pit,ns=.9)   # 1 concrete
h,q,q2,fu,fv=tiles(4,12,.5,.05,.05); put(h*4+B2*.5*h,(.45+.12*q)*h+.62*(1-h)+.05*A*h+.03*Cc,col=np.dstack([np.where(h>.5,1.05+.12*q2,.95),np.where(h>.5,.98,.95),np.where(h>.5,.94,.93)]),rough=.86,ns=1.3)     # 2 brick
def wood(ny,gap,sc=1,dark=.0):
    v=yy*ny; r=np.floor(v); fv=v-r; Q=np.random.default_rng(9).random((64,4)); ri=r.astype(int); u=(xx+Q[ri,0])%1; jn=np.minimum(np.abs(u-.0),np.abs(1-u)); e=np.minimum(np.minimum(fv,1-fv)/ny*6,jn*6); h=ss(gap,gap+.03,e)
    g=np.stack([np.roll(fbm(1.4,2,seed=20+i),i*37,0) for i in range(3)]); gr=warp(g[0],Q[ri,1]*S,0); gr=np.fft.ifft2(np.fft.fft2(gr)*np.exp(-(np.fft.fftfreq(S)*S)[None]**2/18)).real; gr/=gr.std(); ln=np.sin((yy*ny*9+gr*1.4+Q[ri,2]*9)*2*np.pi)*.5+.5; fine=np.fft.ifft2(np.fft.fft2(rg.normal(size=(S,S)))*np.exp(-(np.fft.fftfreq(S)*S)[None]**2/60)).real; fine/=fine.std(); val=(.62+.22*Q[ri,3])*(1-.16*ln)+.045*fine-dark; return h,val,ln,fine,Q[ri,2]
h,v,ln,fn,q=wood(8,.012); put(h*3+fn*.15-ln*.12,v*h+.12*(1-h),col=np.dstack([np.full((S,S),1.12),1.0+.03*q,.84+.08*q]),rough=.5+.12*ln+.3*(1-h),ns=.9)     # 3 planks
h,v,ln,fn,q=wood(3,.006); put(h*2+fn*.12,(v*.92+.06)*h+.2*(1-h),col=np.dstack([np.full((S,S),1.06),np.ones((S,S)),.93+0*q]),rough=.46+.1*ln,ns=.7)   # 4 panel
h,q,q2,_,_=tiles(6,6,0,.025,.03); put(h*3+A*.06,(.82+.1*q)*h+.5*(1-h)+.012*A,rough=.2+.12*q+.6*(1-h),ns=1.)      # 5 tile
sp=ss(.2,1.4,fbm(.4,60,seed=8)); put(Cc*.5+sp*.8,.5+.05*D+.09*Cc*.5+.16*sp,rough=.82-.1*sp-.12*ss(.5,1.5,D),ns=.9)   # 6 asphalt
h,q,q2,_,_=tiles(3,6,.5,.03,.05); put(h*4+A*.9+B2*.3,((.74+.16*q)+.05*A+.03*B2)*(.55+.45*h),col=np.dstack([np.full((S,S),1.03),1.0+.0*q,.95-.03*q2]),rough=.85,ns=1.2)     # 7 stone
br=np.fft.ifft2(np.fft.fft2(rg.normal(size=(S,S)))*np.exp(-(np.fft.fftfreq(S)*S)[None]**2/8)).real; br/=br.std(); put(br*.18+A*.05,.82+.03*br+.03*D,rough=.36+.05*br+.05*D,ns=.6)   # 8 metal
w=np.sin(xx*2*np.pi*16); put(w*3.2+A*.1,.72+.12*w+.05*D-.12*ss(.8,2,fbm(1.8,2,seed=11)),rough=.45+.1*D,ns=1.)       # 9 corrugated
wv=np.sin(xx*2*np.pi*96)*np.sin(yy*2*np.pi*96); put(wv*.7+A*.25,.78+.08*wv+.05*D+.03*B2,rough=.95,ns=1.)      # 10 fabric
rp=np.sin((yy*14+A*.12+D*.35)*2*np.pi); put(rp*.6+A*.8+Cc*.25,.84+.04*rp+.04*D+.04*Cc,col=np.dstack([np.full((S,S),1.04),np.full((S,S),.99),np.full((S,S),.9)]),rough=.95,ns=1.)    # 11 sand
d1,d2,i=cells(140,4); vq=np.random.default_rng(2).random(200)[i]; put(ss(0,.03,d2-d1)*1.5+Cc*.3,(.62+.3*vq)*(.6+.4*ss(0,.02,d2-d1))+.04*Cc,rough=.7,ns=1.2)     # 12 leaf
h,q,q2,_,_=tiles(8,8,.5,.06,.12); put(h*4+A*.4+Cc*.2,(.58+.24*q+.03*A)*(.42+.58*h),rough=.66+.2*(1-h)-.1*q,ns=1.2)      # 13 pavers
m1=np.abs(warp(fbm(1.9,1,40,seed=14),D*26,A*12)); ve=1-ss(.0,.16,m1); m2=1-ss(0,.07,np.abs(fbm(1.7,2,60,seed=15))); put(A*.02,.9-.34*ve-.14*m2+.02*D,rough=.12+.08*ve,ns=.4)    # 14 marble
put(Cc*.06+A*.05,.92+.012*D,rough=.55+.03*D,ns=.4)      # 15 plain
al=np.concatenate([np.clip(np.where(c<=.0,0,c),0,1) for c,n,r in L]); no=np.concatenate([np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,r]) for c,n,r in L])
Image.fromarray((al*255).round().astype('u1')).save('out/tex_c.webp',quality=86,method=6); Image.fromarray((no*255).round().astype('u1')).save('out/tex_n.webp',quality=88,method=6)
s=Image.new('RGB',(2048,512)); 
for i in range(16): s.paste(Image.fromarray((L[i][0]*255).astype('u1')).resize((256,256)),((i%8)*256,(i//8)*256))
s.crop((0,0,2048,512)).save('texs.jpg',quality=80)
