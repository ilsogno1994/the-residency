# Rocketbox avatars (MIT) -> compact skinned meshes sharing 24 bones, two LODs, one atlas each
import bpy,numpy as np,glob,sys,json,os,re
from mathutils import Matrix,Vector,Quaternion
from PIL import Image,ImageFilter
B=["Pelvis","Spine","Spine1","Spine2","Neck","Head","L Clavicle","L UpperArm","L Forearm","L Hand","R Clavicle","R UpperArm","R Forearm","R Hand","L Thigh","L Calf","L Foot","L Toe0","R Thigh","R Calf","R Foot","R Toe0","Jaw","Lids"]
P=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20,5,5]
def tgt(n):
    n=n.replace("Bip01 ","")
    if n in B: return B.index(n)
    if "Finger" in n: return B.index("L Hand" if n[0]=="L" else "R Hand")
    if n in("MJaw","MBottomLip","MTongue","LMouthBottom","RMouthBottom"): return 22
    if n in("REyeBlinkTop","LEyeBlinkTop"): return 23
    return 5
def imp(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.fbx_import(filepath=p); return [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
Y=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))   # blender -> three
curl={}
def curls():
    for g in "fm":
        a=imp(f"src/anim/{g}_idle_neutral_01.fbx"); bpy.context.scene.frame_set(60); d={}
        for b in a.pose.bones:
            if "Finger" in b.name: 
                h=a.pose.bones[("Bip01 L Hand" if " L " in b.name else "Bip01 R Hand")]; d[b.name]=(h.matrix.inverted()@b.matrix).copy()
        curl[g]=d
def run(n):
    a=imp(f"src/{n}/a.fbx"); g="f" if "Female" in n else "m"; m=[o for o in bpy.data.objects if o.type=='MESH'][0]
    bones={b.name:(a.matrix_world@b.matrix_local) for b in a.data.bones}; nm=lambda M:M
    W=Y
    head=lambda s:(W@Matrix.Translation(bones["Bip01 "+s].translation)).translation
    rest=[head(b) if b not in("Jaw","Lids") else None for b in B]; rest[22]=head("MJaw"); rest[23]=(head("REye")+head("LEye"))/2
    # finger curl baked into the rest mesh
    fx={}
    for b in a.data.bones:
        if "Finger" in b.name and b.name in curl[g]:
            h="Bip01 L Hand" if " L " in b.name else "Bip01 R Hand"; H=a.data.bones[h].matrix_local; F=b.matrix_local; t=H@curl[g][b.name]@F.inverted(); fx[b.name]=a.matrix_world@t@a.matrix_world.inverted()
    me=m.data; vg={v.index:v.name for v in m.vertex_groups}; mw=m.matrix_world
    # apply curl
    for v in me.vertices:
        p=mw@v.co; q=Vector((0,0,0)); tw=0
        for e in v.groups:
            nme=vg[e.group]; q+=e.weight*((fx[nme]@p) if nme in fx else p); tw+=e.weight
        v.co=mw.inverted()@(q/tw if tw else p)
    me.update()
    mats=[x.name for x in me.materials]; reg=[]
    for x in mats: reg.append(0 if x.endswith("body") else 1 if x.endswith("head") else 2)
    out={}
    for lod in (0,1):
        o=m
        if lod:
            o=m.copy(); o.data=m.data.copy(); bpy.context.collection.objects.link(o); o.modifiers.clear(); md=o.modifiers.new("d","DECIMATE"); md.ratio=min(1,2300/max(1,len(me.polygons)*1.0)); md.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); d2=bpy.data.meshes.new_from_object(e); o=type("O",(),{"data":d2})
        d=o.data; d.calc_loop_triangles(); uv=d.uv_layers.active.data; key={}; pos=[];nor=[];uvs=[];si=[];sw=[];idx=[]
        cn=d.corner_normals; nmat=(mw.to_3x3().inverted().transposed())
        for t in d.loop_triangles:
            r=reg[t.material_index]
            if r==2 and mats[t.material_index].endswith("equipment"): r=2
            for li in t.loops:
                vi=d.loops[li].vertex_index; u,vv=uv[li].uv; no=(nmat@cn[li].vector).normalized(); k=(vi,round(u,4),round(vv,4),r,round(no.x,1),round(no.y,1),round(no.z,1)); j=key.get(k)
                if j is None:
                    j=key[k]=len(pos); p=W@(mw@d.vertices[vi].co).to_4d(); pos.append(p[:3]); nn=W.to_3x3()@no; nor.append(nn[:]); u%=1.00001; vv%=1.00001
                    if r==0: uvs.append((u*.4,1-vv))
                    elif r==1: uvs.append((.4+u*.4,1-vv))
                    else: uvs.append((.8+u*.2,(1-vv)*.5))
                    ws={}
                    for e in d.vertices[vi].groups:
                        if e.weight>0: b=tgt(vg[e.group]); ws[b]=ws.get(b,0)+e.weight
                    w=sorted(ws.items(),key=lambda x:-x[1])[:4] or [(5,1)]; s=sum(x[1] for x in w); w=[(x,y/s) for x,y in w]+[(0,0)]*(4-len(w)); si.append([x for x,_ in w]); sw.append([y for _,y in w])
                idx.append(j)
        out[lod]=[np.array(pos,'f4'),np.array(nor,'f4'),np.array(uvs,'f4'),np.array(si,'u1'),np.array(sw,'f4'),np.array(idx,'u4')]
    # atlas
    f=lambda s:(glob.glob(f"src/{n}/*_{s}.tga") or [None])[0]; L=lambda s,sz,md:Image.open(f(s)).convert(md).resize((sz,sz),Image.LANCZOS)
    A=Image.new("RGBA",(2560,1024),(60,50,45,255)); A.paste(L("body_color",1024,"RGB"),(0,0)); A.paste(L("head_color",1024,"RGB"),(1024,0)); op="opacity_color" if f("opacity_color") else "equipment_color"
    if f(op):
        im=Image.open(f(op)).convert("RGBA"); arr=np.array(im); 
        al=arr[...,3:4]/255.; rgb=arr[...,:3]*1.; 
        if al.min()<.5:
            k=al[...,0]>.4; mean=rgb[k].mean(0); bl=Image.fromarray((rgb*al+mean*(1-al)).astype('u1')); arr[...,:3]=np.array(bl)
        A.paste(Image.fromarray(arr).resize((512,512),Image.LANCZOS),(2048,0))
    A.save(f"out/{n}.webp",quality=82,method=6); A.resize((1280,512),Image.LANCZOS).save(f"out/{n}_s.webp",quality=78,method=6)
    # normals + cloth mask in blue
    N=Image.new("RGB",(1280,512),(128,128,0))
    bn=np.array(L("body_normal",512,"RGB")); hn=np.array(L("head_normal",512,"RGB")); bc=np.array(L("body_color",512,"RGB").filter(ImageFilter.GaussianBlur(1.2)))/255.; hc=np.array(L("head_color",512,"RGB"))/255.
    ref=hc[int(512*.38):int(512*.46),int(512*.38):int(512*.62)].reshape(-1,3); ref=ref[ref.sum(1)>.6].mean(0) if len(ref) else np.array([.8,.6,.5])
    def ch(c): s=c.sum(-1,keepdims=True)+.06; return c/s
    dist=np.abs(ch(bc)-ch(ref[None,None]))[...].sum(-1); lum=bc.mean(-1); skin=(dist<.10)&(lum>ref.mean()*.45); sk=Image.fromarray((skin*255).astype('u1')).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1.5)); mk=255-np.array(sk)
    N.paste(Image.fromarray(np.dstack([bn[...,0],bn[...,1],mk])),(0,0)); N.paste(Image.fromarray(np.dstack([hn[...,0],hn[...,1],hn[...,0]*0])),(512,0)); N.save(f"out/{n}_n.webp",quality=80,method=6)
    # binary: header json + arrays
    bs=[]; meta={"rest":[[round(x,4) for x in r] for r in rest],"g":g,"lod":[]}; off=0
    for lod in (0,1):
        p,no,uvv,s,w,ix=out[lod]; e={"nv":len(p),"ni":len(ix)}
        for nme,arr in (("p",np.round(p*8000).clip(-32767,32767).astype('i2')),("n",np.round(no*127).astype('i1')),("u",np.round(uvv*65535).clip(0,65535).astype('u2')),("s",s),("w",np.round(w*255).astype('u1')),("i",ix.astype('u2' if len(p)<65536 else 'u4'))):
            b=arr.tobytes(); b+=b"\0"*(-len(b)%4); e[nme]=off; off+=len(b); bs.append(b)
        meta["lod"].append(e)
    import gzip
    h=json.dumps(meta,separators=(',',':')).encode(); h+=b" "*(-len(h)%4); open(f"out/{n}.bin","wb").write(gzip.compress(len(h).to_bytes(4,'little')+h+b"".join(bs),9))
    print(n,[(e["nv"],e["ni"]//3) for e in meta["lod"]],os.path.getsize(f"out/{n}.bin")//1024,os.path.getsize(f"out/{n}.webp")//1024,os.path.getsize(f"out/{n}_n.webp")//1024,"mask",round(float((mk>128).mean()),2),flush=True)
if __name__=="__main__":
    curls(); N=sys.argv[1:] or sorted(os.path.basename(x) for x in glob.glob("src/*_*") )
    for n in N:
        if n!="anim": run(n)
