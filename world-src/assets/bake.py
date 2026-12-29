import bpy,numpy as np,json,gzip,os,time
from kit import *
def fin(k):
    P=np.concatenate(k.P);N=np.concatenate(k.N);C=np.concatenate(k.C);M=np.concatenate(k.M);I=np.concatenate(k.I);E=np.concatenate(k.S)
    a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]]; g=np.cross(b-a,c-a); ar=np.linalg.norm(g,axis=1); f=(g*(N[I[:,0]]+N[I[:,1]]+N[I[:,2]])).sum(1)<0; I[f]=I[f][:,[0,2,1]]; I=I[ar>1e-9]; return P,N,C,M,I,E
def bake(k,sky=None,sun=None,spp=256,amb=.0,wash=True):
    P,N,C,M,I,E=fin(k); t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.caustics_reflective=False; sc.cycles.sample_clamp_indirect=6
    solid=(M!=MAT['glass'])&(M!=MAT['water']); T=I[solid[I[:,0]]]; me=bpy.data.meshes.new('v'); B=np.stack([P[:,0],-P[:,2],P[:,1]],1); me.vertices.add(len(P)); me.vertices.foreach_set('co',B.ravel()); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index',T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3)); 
    emi=np.isin(M[T[:,0]],[16,17,18]); me.polygons.foreach_set('material_index',emi.astype('i4')); lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    alb=np.array([ALB.get(i,1.) for i in range(32)],'f4')[M]; col=np.ones((len(P),4),'f4'); col[:,:3]=lin(C)*np.where(M<16,alb*1.25,1)[:,None]; col[:,:3]=np.clip(col[:,:3],0,.9); ec=col.copy(); ec[:,:3]=lin(C)*E[:,None]; col[M>=16]=ec[M>=16]
    ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',col.ravel()); bk=me.color_attributes.new('bake','FLOAT_COLOR','POINT'); me.update(); me.validate(); me.normals_split_custom_set_from_vertices(np.stack([N[:,0],-N[:,2],N[:,1]],1).tolist())
    def mt(n,em):
        m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='tint'; o=nt.nodes.new('ShaderNodeOutputMaterial')
        if em: s=nt.nodes.new('ShaderNodeEmission'); s.inputs['Strength'].default_value=2.2
        else: s=nt.nodes.new('ShaderNodeBsdfDiffuse')
        nt.links.new(a.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],o.inputs[0]); return m
    me.materials.append(mt('d',0)); me.materials.append(mt('e',1)); ob=bpy.data.objects.new('v',me); sc.collection.objects.link(ob); me.color_attributes.active_color=bk; me.attributes.render_color_index=me.attributes.find('bake') if hasattr(me.attributes,'render_color_index') else 0
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground')
    def world(c,s): bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=s
    import mathutils
    def lamp(x,y,z,c,wt,sx,sz,d):
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=max(.05,sx); l.size_y=max(.05,sz); l.energy=wt; l.color=c; o=bpy.data.objects.new('l',l); o.location=(x,-z,y); 
        v=dict(down=(0,0,-1),up=(0,0,1),w=(-1,0,0),e=(1,0,0),n=(0,1,0),s=(0,-1,0))[d]; o.rotation_euler=mathutils.Vector(v).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
    ob.select_set(True); bpy.context.view_layer.objects.active=ob; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
    def go():
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); o=np.zeros(len(P)*4,'f4'); me.color_attributes['bake'].data.foreach_get('color',o); return o.reshape(-1,4)[:,:3].copy()
    if sky: world(sky[0],sky[1])
    else: world((.62,.66,.85),amb)
    ls=[lamp(*l) for l in k.lights]; 
    if sun: s=bpy.data.lights.new('s','SUN'); s.energy=sun[2]; s.color=sun[1]; s.angle=sun[3] if len(sun)>3 else .02; o=bpy.data.objects.new('s',s); o.rotation_euler=mathutils.Vector((sun[0][0],-sun[0][2],sun[0][1])).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); ls.append(o)
    A=go(); W=np.zeros(len(P),'f4')
    if wash and k.wash:
        for o in ls: bpy.data.objects.remove(o)
        world((0,0,0),0); st=[n for n in bpy.data.materials['e'].node_tree.nodes if n.type=='EMISSION'][0]; st.inputs['Strength'].default_value=0
        for x,y,z in k.wash: lamp(x,y,z,(1,1,1),42,.5,.5,'down')
        sc.cycles.samples=spp//2; W=go().mean(1)
    print(k.id,'verts',len(P),'tris',len(I),'bake %.0fs'%(time.time()-t),'mean %.2f'%A.mean(),flush=True); return P,N,C,M,I,E,A,W
def smooth(P,N,I,V,it=2):   # settle what noise is left, only between neighbours on the same surface
    e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); ok=(N[e[:,0]]*N[e[:,1]]).sum(1)>.8; e=e[ok]
    for _ in range(it):
        s=V.copy(); n=np.ones(len(V)); np.add.at(s,e[:,0],V[e[:,1]]); np.add.at(s,e[:,1],V[e[:,0]]); np.add.at(n,e[:,0],1); np.add.at(n,e[:,1],1); V=s/n.reshape(-1,*([1]*(V.ndim-1)))
    return V
def export(k,data,path,extra):
    P,N,C,M,I,E,A,W=data; A=smooth(P,N,I,A); W=smooth(P,N,I,W)
    # order by material family: solid first, then glass and water
    tr=np.isin(M,[19,20]); ti=tr[I[:,0]]; I=np.concatenate([I[~ti],I[ti]]); nop=int((~ti).sum()*3)
    lo=P.min(0);hi=P.max(0); sc=(hi-lo).max()/65535; q=np.round((P-lo)/sc).astype('u2'); enc=lambda v,m:np.round(np.sqrt(np.clip(v/m,0,1))*255).astype('u1')
    bk=np.concatenate([enc(A,6.),enc(W,6.)[:,None]],1); tn=np.concatenate([np.round(C*255).astype('u1'),M[:,None]],1); nn=np.concatenate([np.round(N*127).astype('i1'),np.round(np.clip(E,0,4)/4*127).astype('i1')[:,None]],1)
    # floor light map for the people: sample the bake just above the floor
    res=.5; x0,z0,x1,z1=k.b; gw,gh=int((x1-x0)/res),int((z1-z0)/res); lgs=[]
    for f in range(len(k.g)):
        y=[r['y'] for r in k.rooms if r['f']==f]; y=y[0] if y else 0; fl=(N[:,1]>.9)&(abs(P[:,1]-y)<(.35 if f else 1.6))&(M<16); acc=np.zeros((gh,gw,3));cnt=np.zeros((gh,gw)); ix=((P[fl,0]-x0)/res).astype(int).clip(0,gw-1); iz=((P[fl,2]-z0)/res).astype(int).clip(0,gh-1); np.add.at(acc,(iz,ix),A[fl]); np.add.at(cnt,(iz,ix),1); im=np.where(cnt[...,None]>0,acc/np.maximum(cnt,1)[...,None],np.nan)
        for _ in range(12):
            pad=np.pad(im,((1,1),(1,1),(0,0)),constant_values=np.nan); st=np.stack([pad[1:-1,1:-1],pad[:-2,1:-1],pad[2:,1:-1],pad[1:-1,:-2],pad[1:-1,2:]]); 
            with np.errstate(all='ignore'): m=np.nanmean(st,0)
            im=np.where(np.isnan(im),m,im)
        im=np.nan_to_num(im); 
        for _ in range(2): pad=np.pad(im,((1,1),(1,1),(0,0)),'edge'); im=(pad[1:-1,1:-1]*2+pad[:-2,1:-1]+pad[2:,1:-1]+pad[1:-1,:-2]+pad[1:-1,2:])/6
        lgs.append(enc(im,6.))
    bs=[];o={};off=0
    def put(n,a):
        nonlocal off
        b=a.tobytes(); b+=b"\0"*(-len(b)%4); o[n]=off; off+=len(b); bs.append(b)
    put('p',np.concatenate([q,np.zeros((len(q),1),'u2')],1)); put('n',nn); put('t',tn); put('b',bk); put('i',I.astype('u4'))
    for f in range(len(k.g)): put(f'g{f}',k.g[f]); put(f'h{f}',np.round(k.hgt[f]*100).clip(-32000,32000).astype('i2')); put(f'l{f}',lgs[f])
    H=dict(id=k.id,nv=len(P),ni=int(I.size),nop=nop,lo=lo.tolist(),sc=float(sc),o=o,b=k.b,gw=k.gw,gh=k.gh,res=k.res,lw=gw,lh=gh,nf=len(k.g),fix=k.fix,A=k.A,signs=k.signs,rooms=k.rooms,**extra); h=json.dumps(H,separators=(',',':'),default=float).encode(); h+=b" "*(-len(h)%4); open(path,'wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+b"".join(bs),9)); print('  ->',path,os.path.getsize(path)//1024,'KB',flush=True)
if __name__=='__main__':
    import venues as v
    k=v.club(dict(id='t',name='Test Club',W=16,D=22,H=6.8,up=dict(l='Balcony'),terrace=(11,'Terrace','out'),f='truss,ledwall,columns,ball,neon')); export(k,bake(k,spp=128),'out/v_t.bin',dict(name='Test Club'))
