import sys,os,time
from bake import *; import specs, real
def make(id,spp=160):
    k=specs.V[id](); sk=specs.SKY.get(id); ex=dict(name=id)
    import inspect
    k.meta=ex; data=bake(k,sk and sk['sky'],sk and sk['sun'],spp=spp,amb=.045 if id not in specs.YOURS else 0); 
    if sk: ex['sky']=sk['paint']; ex["x"]=sk.get("x",1.6); sk.get("dawn") and ex.update(dawn=1); sk.get("dusk") and ex.update(dusk=1)
    ex['c1'],ex['c2']=k.c1,k.c2; export(k,data,f'out/v_{id}.bin',ex)
if __name__=='__main__':
    for i in sys.argv[1:] or specs.V: 
        try: make(i,int(os.environ.get('SPP',160)))
        except Exception as e: import traceback; traceback.print_exc(); print('FAILED',i,flush=True)
