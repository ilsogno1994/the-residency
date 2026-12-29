import sys,os
from bake import *; import cities
def make(id,spp=96):
    k=cities.CITY[id](); d=k.sk; ex=dict(name=k.extra['name'],city=1,sky=d['paint'],x=d.get('x',1.6),c1=k.c1,c2=k.c2,day=1 if d is cities.DAY else 2 if d is cities.SET else 0); data=bake(k,d['sky'],d['sun'],spp=spp,wash=False); export(k,data,f'out/v_c_{id}.bin',ex)
if __name__=='__main__':
    for i in sys.argv[1:] or cities.CITY:
        try: make(i,int(os.environ.get('SPP',96)))
        except Exception: import traceback; traceback.print_exc(); print('FAILED',i,flush=True)
