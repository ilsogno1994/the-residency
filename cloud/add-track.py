# python3 cloud/add-track.py song.wav "Title" "Artist" "EP" "Label" [bpm] [key]   -> test/music/<title>.mp3 + test/music/tracks.js
import sys,os,re,json,subprocess,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); f,title,artist,ep,label=sys.argv[1:6]; gb=float(sys.argv[6]) if len(sys.argv)>6 else 0; key=sys.argv[7] if len(sys.argv)>7 else ''
slug=re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-'); out=f'{R}/test/music/{slug}.mp3'; subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-map','0:a:0','-map_metadata','-1','-c:a','libmp3lame','-b:a','192k','-ar','44100','-ac','2',out],check=True)
sr=11025; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',out,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4'); hop=64; fr=sr/hop
k=np.exp(-np.arange(200)*2*np.pi*140/sr); lo=np.convolve(x,k/k.sum())[:len(x)]; n=len(x)//hop; e=np.abs(lo[:n*hop]).reshape(n,hop).max(1); on=np.maximum(0,e-np.roll(e,2)); on[:2]=0; idx=np.arange(n)
def comb(b,o): t=np.arange(o*fr,n-2,fr*60/b); i=t.astype(int); w=t-i; return (on[i]*(1-w)+on[i+1]*w).mean()
def best(bs,m): return max(((comb(b,o),b,o) for b in bs for o in np.arange(m)/m*60/b),default=None)
if not gb: F=np.fft.rfft(on,2*n); ac=np.fft.irfft(np.abs(F)**2); gb=max(np.arange(100,160,.25),key=lambda q:sum(ac[int(round(fr*60/q*j))] for j in(1,2,4,8))*(1-abs(q-126)/260))
s,b,o=best(np.arange(gb-.5,gb+.5,.02),24); b=round(b*2)/2 if abs(b-round(b*2)/2)<.06 else round(b,2); s,_,o=best([b],96)
T=f'{R}/test/music/tracks.js'; L=json.loads(open(T,encoding='utf8').read().split('=',1)[1].rstrip(';\n')) if os.path.exists(T) else []
L=[t for t in L if t['id']!='a_'+slug]+[dict(id='a_'+slug,title=title,artist=artist,ep=ep,label=label,src=f'music/{slug}.mp3',bpm=float(b),key=key,off=round(float(o),4),dur=round(len(x)/sr,3))]
open(T,'w',encoding='utf8').write('window.ARTIST_TRACKS='+json.dumps(L,ensure_ascii=False,indent=1)+';\n'); print(L[-1],os.path.getsize(out)//1024,'KB')
