import cv2,numpy as np,onnxruntime as ort,json
s=ort.InferenceSession('u2net_human_seg.onnx');c=cv2.VideoCapture('korat.mp4');n=0;out=[]
while True:
    ok=c.grab()
    if not ok:break
    if n%6==0:
        _,f=c.retrieve();f=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA)
        x=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2RGB),(320,320)).astype('f4');x/=x.max()
        x=(x-[.485,.456,.406])/[.229,.224,.225]
        m=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f4')})[0][0,0]
        m=cv2.resize(m,(1080,1920));r=np.where((m>.5).sum(1)>25)[0];y=int(r[0]) if len(r) else -1
        xs=np.where(m[y:y+60]>.5)[1] if y>=0 else [0]
        out.append((round(n/60,2),y,int(np.min(xs)),int(np.max(xs))))
    n+=1
json.dump(out,open('head.json','w'));print(n)
for o in out:print(*o,end=' | ')
