import numpy as np,subprocess,json
from cfg import *
from scipy.signal import butter,lfilter
R=48000;x=np.frombuffer(subprocess.run('ffmpeg -v error -i korat.mp4 -f f32le -ac 2 -ar 48000 -',shell=True,capture_output=True).stdout,'f4').reshape(-1,2)
parts=[]
for a,b in KEEP:
    p=x[int(a*R):int(b*R)].copy();f=int(.008*R);w=np.linspace(0,1,f)[:,None];p[:f]*=w;p[-f:]*=w[::-1];parts.append(p)
v=np.concatenate(parts);cuts=json.load(open('cuts.json'));N=int(cuts[-1]*R);v=np.pad(v[:N],((0,max(0,N-len(v))),(0,0)))
open('v.f32','wb').write(v.astype('f4').tobytes())
subprocess.run('ffmpeg -v error -y -f f32le -ac 2 -ar 48000 -i v.f32 -af "highpass=f=80,loudnorm=I=-14.5:TP=-1.8:LRA=11" -ar 48000 -f f32le v2.f32',shell=True)
v=np.fromfile('v2.f32','f4').reshape(-1,2)[:N].copy();v=np.pad(v,((0,N-len(v)),(0,0)))
rng=np.random.default_rng(3);L=int(.26*R);e=np.sin(np.linspace(0,np.pi,L))**2.2
n=rng.standard_normal(L);lo=lfilter(*butter(2,[300/(R/2),1100/(R/2)],'band'),n);hi=lfilter(*butter(2,[900/(R/2),3000/(R/2)],'band'),n);u=np.linspace(0,1,L)
w=(lo*(1-u)+hi*u)*e;w=w/np.abs(w).max()*10**(-21/20)
for c in cuts[:-1]:
    s=int(c*R)-L//2;v[s:s+L,0]+=w*(1-.3*u[::-1]);v[s:s+L,1]+=w*(1-.3*u)
v.astype('f4').tofile('mix.f32')
subprocess.run(f'ffmpeg -v error -y -i out/v.mp4 -f f32le -ac 2 -ar 48000 -i mix.f32 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest "out/{OUTNAME}"',shell=True)
