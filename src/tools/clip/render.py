import cv2,numpy as np,json,subprocess
from cfg import *
F=60;SRC='korat.mp4';head=json.load(open('head.json'));H=lambda a,b:min(y for t,y,*_ in head if a<=t<=b)
def load(p):
    i=cv2.imread(p,-1);a=i[...,3];ys,xs=np.where(a>8);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    c=i[y0:y1,x0:x1].astype('f4');al=c[...,3:]/255;return c[...,:3]*al,al,x0,y0
items=[]
info=[]
bx=[]
for i,(a,b,*_) in enumerate(BOXES):
    c,al,x0,_=load(f'ov/b{i}.png');h=H(a+.05,b-.05);y=round((h-c.shape[0])/2);items.append((a,b,c,al,x0,y));bx.append((a,b,y+c.shape[0],h));info.append(('box',i,'top',y,'bot',y+c.shape[0],'head',h))
for i,(a,b,t) in enumerate(SUBS):
    c,al,x0,y0=load(f'ov/s{i}.png');n=c.shape[0];B=[q for q in bx if q[0]-.03<=a<q[1]]
    if B:y=B[0][2]+26+y0-min(load(f'ov/s{k}.png')[3] for k,q in enumerate(SUBS) if B[0][0]-.03<=q[0]<B[0][1]);h=H(a+.05,b-.03)
    elif t=='ถ่ายรูปรถ':h=0;y=170;x0=280-c.shape[1]//2
    else:
        h=H(a+.05,b-.03);y=round((h-n)/2)
    items.append((a,b,c,al,x0,y));info.append((t,'y',y,y+n,'head',h,'gap',h-y-n,'x',x0,x0+c.shape[1]))
for q in info:print(*q)
cap=cv2.VideoCapture(SRC);fr=[]
while True:
    ok,f=cap.read()
    if not ok:break
    t=len(fr)/F;fr.append(cv2.imencode('.jpg',cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA),[1,97])[1] if any(a-.02<=t<=b+.02 for a,b in KEEP) else None)
tl=[k for a,b in KEEP for k in range(round(a*F),min(round(b*F),len(fr)))]
get=lambda k:cv2.imdecode(fr[k],1)
cuts=[];
for s in SHOTS:
    k=round(s*F);j=min(range(len(tl)),key=lambda j:(tl[j]<k,tl[j]));cuts.append(j)
card=cv2.imread('ov/card.png');n=len(tl);N=n+round(CARDLEN*F);cuts.append(n)
json.dump([c/F for c in cuts]+[N/F],open('cuts.json','w'));print('cuts',cuts,'N',N)
ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r {F} -i - -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 out/v.mp4',shell=True,stdin=subprocess.PIPE)
base=lambda j:get(tl[j]) if j<n else card
W=6
for j in range(N):
    c=next((c for c in cuts if c-W<=j<c+W),None)
    if c is None:f=base(j)
    else:
        A=base(min(j,c-1));B=base(max(j,c));u=(j-(c-W)+.5)/(2*W);u=u*u*(3-2*u);d=round(1080*u)   # ดันไปทางขวา
        f=np.empty_like(A);f[:,d:]=A[:,:1080-d];f[:,:d]=B[:,1080-d:] if d else f[:,:d]
    f=f.copy()
    if j<n:
        t=tl[j]/F
        for a,b,cc,al,x,y in items:
            if a<=t<b:
                r=f[y:y+cc.shape[0],x:x+cc.shape[1]];r[:]=np.clip(r*(1-al)+cc,0,255)
    ff.stdin.write(f.tobytes())
ff.stdin.close();ff.wait()
