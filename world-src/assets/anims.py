import bpy,numpy as np,glob,os,json,gzip,zipfile,io,pickle,sys
from mathutils import Matrix,Vector,Quaternion
sys.path.insert(0,'.'); from chars import B,P,imp,Y
NB=24; FULL={b:"Bip01 "+b for b in B[:22]}
Y3=Y.to_3x3()
def m3(M): return (Y3@M.to_3x3().normalized()).normalized()
rest={}; rpos={}
for g,n in(("f","Female_Party_01"),("m","Male_Adult_12")):
    a=imp(f"src/{n}/a.fbx"); rest[g]={b:m3(a.matrix_world@a.data.bones[FULL[b]].matrix_local) for b in FULL}; rpos[g]={b:(Y@(a.matrix_world@a.data.bones[FULL[b]].head_local).to_4d()).to_3d() for b in FULL}
clips=[]
def rb(name,f,g,step=1,maxf=None,fps=30,loopfade=8,speed=False,start=0):
    a=imp(f"src/anim/{f}.fbx"); act=bpy.data.actions[0]; f0,f1=[int(round(x)) for x in act.frame_range]; sc=bpy.context.scene; h=bpy.data.objects.get("MotionExtractionHelper"); q=[];p=[]; f0+=start; F=list(range(f0,min(f1,f0+maxf) if maxf else f1,step)); r=rest[g]; hp=[]
    for fr in F:
        sc.frame_set(fr); mw=a.matrix_world; row=[]
        for b in B[:22]:
            D=m3(mw@a.pose.bones[FULL[b]].matrix)@r[b].transposed(); row.append(D.to_quaternion())
        row+= [row[5],row[5]]; q.append([[x.x,x.y,x.z,x.w] for x in row]); w=(Y@(mw@a.pose.bones[FULL["Pelvis"]].matrix).translation.to_4d()).to_3d()-rpos[g]["Pelvis"]; p.append(list(w)); hp.append(h.matrix_world.translation.copy() if h else Vector((0,0,0)))
    q=np.array(q,'f4');p=np.array(p,'f4'); v=(hp[-1]-hp[0]).length/((len(F)-1)*step/30) if speed else 0
    p[:,0]-=p[:,0].mean(); p[:,2]-=p[:,2].mean() if not speed else np.linspace(p[0,2],p[-1,2],len(p))
    add(name,g,q,p,30/step,loopfade,0,v)
def nl(a,b,t):
    s=np.sign((a*b).sum(-1,keepdims=True)); s[s==0]=1; r=a*(1-t)+b*s*t; return r/np.linalg.norm(r,axis=-1,keepdims=True)
def add(name,g,q,p,fps,fade,beats,speed=0):
    n=len(q)-fade
    if fade:   # crossfade the tail into the head so it loops
        for i in range(fade):
            t=(i+1)/(fade+1); q[i]=nl(q[n+i],q[i],t); p[i]=p[n+i]*(1-t)+p[i]*t
        q=q[:n]; p=p[:n]
    for i in range(1,len(q)): q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    clips.append(dict(n=name,g=g,f=len(q),fps=round(fps,3),beats=beats,v=round(float(speed),3),q=q,p=p)); print(name,g,len(q),round(fps,2),beats,round(float(speed),2),flush=True)
R=[("idle","idle_neutral_01",240),("idle2","idle_look_around_01",200),("wait","idle_waiting_01",200),("drunk","idle_drunk_01",200),("talk","gestic_talk_neutral_01",200),("talk2","gestic_talk_relaxed_01",200),("talkx","gestic_talk_excited_01",200),("cool","gestic_talk_cool",200),("text","cell_phone_textmessage",200),("drink","drink_idle",200),("sip","drink_drinking",120),("wave","wave_01",90),("cheer","cheer_01",120),("cheer2","cheer_04",120),("cheer3","cheer_05",120),("clap","claphands_01",90),("sit","sit_chair_idle_relaxed_01",200)]
for g in "fm":
    for n,f,mx in R:
        if os.path.exists(f"src/anim/{g}_{f}.fbx"): rb(n,f"{g}_{f}",g,2,mx)
    rb("walk",f"{g}_walk_neutral",g,1,None,loopfade=0,speed=True); rb("walkc",f"{g}_walk_cool_01",g,1,None,loopfade=0,speed=True); rb("run",f"{g}_run_neutral",g,1,None,loopfade=0,speed=True); rb("walkd",f"{g}_walk_drunk",g,1,None,loopfade=0,speed=True)
# ---- real dancers: AIST++ motion annotations (Google, CC BY 4.0)
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n) in(("numpy.core.multiarray","_reconstruct"),("numpy","ndarray"),("numpy","dtype"),("numpy.core.multiarray","scalar")): 
            import numpy; return getattr(numpy._core.multiarray if "multiarray" in m else numpy,n)
        raise pickle.UnpicklingError(m+n)
Z=zipfile.ZipFile("aist/motions.zip"); names=[x for x in Z.namelist() if x.startswith("motions/g") and x.endswith(".pkl")]
MAP=[0,3,6,9,12,15,13,16,18,20,14,17,19,21,1,4,7,10,2,5,8,11]
SP=[-1,0,0,0,1,2,3,4,5,6,7,8,9,9,9,12,13,14,16,17,18,19,20,21]
def aa(v):
    th=np.linalg.norm(v,axis=-1,keepdims=True); k=v/np.maximum(th,1e-8); s=np.sin(th/2); return np.concatenate([k*s,np.cos(th/2)],-1)
def qm(a,b):
    ax,ay,az,aw=np.moveaxis(a,-1,0); bx,by,bz,bw=np.moveaxis(b,-1,0); return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
def align(g):   # rest limb direction -> T pose direction
    p=rpos[g]; A=[Quaternion()]*22; X=Vector((1,0,0))
    def s(i,j,t): d=(p[B[j]]-p[B[i]]).normalized(); return d.rotation_difference(t)
    for side,sg,o in(("L",1,6),("R",-1,10)):
        A[o+1]=s(o+1,o+2,X*sg); A[o+2]=s(o+2,o+3,X*sg); A[o+3]=A[o+2]
    for o in(14,18): A[o]=s(o,o+1,Vector((0,-1,0))); A[o+1]=s(o+1,o+2,Vector((0,-1,0)))
    return np.array([[a.x,a.y,a.z,a.w] for a in A],'f4')
AL={g:align(g) for g in "fm"}
def load(n):
    d=U(io.BytesIO(Z.read(n))).load(); po=np.array(d["smpl_poses"],'f4').reshape(-1,24,3); tr=np.array(d["smpl_trans"],'f4')/float(np.array(d["smpl_scaling"]).reshape(-1)[0]); 
    m=n.split("_m")[1][:3]; bpm=(110+5*int(m[2])) if m[:2]=="HO" else 80+10*int(m[2]); q=aa(po); w=np.zeros_like(q); w[:,0]=q[:,0]
    for j in range(1,24): w[:,j]=qm(w[:,SP[j]],q[:,j])
    return w,tr,bpm
def beatres(w,tr,bpm,fpb=12):
    n=len(w); T=np.arange(0,n-1,60*60/bpm/fpb); i=T.astype(int); f=(T-i)[:,None]; q=nl(w[i],w[np.minimum(i+1,n-1)],f[:,None]); return q,tr[i]*(1-f)+tr[np.minimum(i+1,n-1)]*f
def ang(q0): # yaw of pelvis
    x,y,z,w=np.moveaxis(q0,-1,0); return np.arctan2(2*(x*z+w*y),1-2*(x*x+y*y))
cand=[]
for n in names:
    ge=n.split("/")[1][1:3]
    if ge not in("HO","MH","LH","LO") or "_sBM_" not in n: continue
    w,tr,bpm=load(n)
    if bpm<100: continue
    q,t=beatres(w,tr,bpm); L=len(q); fpb=12; best=None
    for nb in(8,):
        N=nb*fpb
        for s in range(0,L-N-6,6):
            d=1-np.abs((q[s,:22]*q[s+N,:22]).sum(-1)).mean(); d+=np.abs(1-np.abs((q[s+3,:22]*q[s+N+3,:22]).sum(-1))).mean(); d+=.3*np.linalg.norm(t[s]-t[s+N])
            if best is None or d<best[0]: best=(d,s,N)
    if not best: continue
    d,s,N=best; seg=slice(s,s+N); yaw=np.unwrap(ang(q[seg,0])); trv=np.ptp(t[seg][:,[0,2]],0).max(); wr=np.abs(np.diff(t[seg][:,1])).mean(); cand.append(dict(n=n,ge=ge,bpm=bpm,d=d,s=s,N=N,yr=float(np.ptp(yaw)),y0=float(yaw.mean()),tr=float(trv),low=float(np.ptp(t[seg][:,1]))))
cand=[c for c in cand if c["yr"]<1.5 and c["tr"]<.9 and c["low"]<.35]; seen={}
cand.sort(key=lambda c:c["d"]); pick=[]
for c in cand:
    k=(c["ge"],c["n"].split("_")[-1][:4],c["n"].split("_")[3])
    if seen.get(k): continue
    seen[k]=1; pick.append(c)
print(len(cand),len(pick)); lim={"HO":14,"MH":6,"LH":4,"LO":3}; cnt={}
json.dump(pick,open("pick.json","w"))
sel=json.load(open("sel.json")) if os.path.exists("sel.json") else None
for c in pick:
    cnt[c["ge"]]=cnt.get(c["ge"],0)+1
    if sel is None and cnt[c["ge"]]>lim[c["ge"]]: continue
    if sel is not None and c["n"] not in sel: continue
    w,tr,bpm=load(c["n"]); q,t=beatres(w,tr,bpm); s,N=c["s"],c["N"]; fd=6; qq=q[s:s+N+fd,MAP]; yw=-c["y0"]; yq=np.array([0,np.sin(yw/2),0,np.cos(yw/2)],'f4'); g="f" if "_d" in c["n"] and int(c["n"].split("_d")[1][:2])%2 else "m"
    qq=qm(np.broadcast_to(yq,qq.shape),qq); D=qm(qq,np.broadcast_to(AL["m"],qq.shape)); D=np.concatenate([D,D[:,5:6],D[:,5:6]],1).astype('f4')
    tt=t[s:s+N+fd]; tt=tt-tt.mean(0)*[1,0,1]; cs,sn=np.cos(yw),np.sin(yw); x=tt[:,0]*cs+tt[:,2]*sn; z=-tt[:,0]*sn+tt[:,2]*cs; pp=np.stack([x,tt[:,1],z],1).astype('f4')
    # put the lowest foot on the floor
    ft=[]
    for i in range(len(D)):
        def fk(j):
            pt=np.zeros(3); ch=[]; k=j
            while k>=0: ch.append(k); k=P[k]
            ch=ch[::-1]; pos=np.array(rpos["m"]["Pelvis"]); 
            for a_,b_ in zip(ch,ch[1:]): v=Vector(rpos["m"][B[b_]])-Vector(rpos["m"][B[a_]]); Q=Quaternion((D[i,a_,3],D[i,a_,0],D[i,a_,1],D[i,a_,2])); pos=pos+np.array(Q@v)
            return pos
        ft.append(min(fk(16)[1],fk(20)[1]))
    base=rpos["m"]["L Foot"][1]; ft=np.array(ft); k=np.ones(9)/9; lift=base-ft; lift=np.convolve(np.pad(lift,4,'edge'),k,'valid'); pp[:,1]=lift
    add("d_"+c["ge"]+"_"+c["n"].split("_")[-1][:4]+c["n"].split("_")[3],"a",D,pp,0,fd,8)
bs=[];o=0;h=[]
for c in clips:
    b=np.round(c["q"]*32767).astype('i2').tobytes()+np.round(c["p"]*8000).astype('i2').tobytes(); b+=b"\0"*(-len(b)%4); h.append(dict(n=c["n"],g=c["g"],f=c["f"],fps=c["fps"],beats=c["beats"],v=c["v"],o=o)); o+=len(b); bs.append(b)
hh=json.dumps(dict(bones=B,parent=P,clips=h),separators=(',',':')).encode(); hh+=b" "*(-len(hh)%4); open("out/anims.bin","wb").write(gzip.compress(len(hh).to_bytes(4,'little')+hh+b"".join(bs),9)); print("anims",os.path.getsize("out/anims.bin")//1024,"KB",len(clips))
