import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
N=['korat','khonkaen','ubon','buriram']
L=Image.open('/home/claude/kairodwai/img/logo.png').convert('RGBA')
S=Image.new('RGB',(640,440),(255,255,255));d=ImageDraw.Draw(S);d.rectangle((0,0,639,439),outline=(43,206,110),width=22)
l=L.resize((440,int(440*L.height/L.width)));S.paste(l,(100,110),l)
f=ImageFont.truetype('/tmp/claude-0/-home-claude/1dc34b20-0053-52fb-a39a-aa58d0aeb8d0/scratchpad/kw/tools/fonts/Anuphan-700.ttf',58);t='kairodwai.com';d.text(((640-d.textlength(t,font=f))/2,268),t,font=f,fill=(17,20,22))
S=np.array(S)[:,:,::-1]
for n in N:
    for k in range(1,7):
        m=cv2.imread(f'{n}_{k}.png',-1)
        if m.shape[2]==4: a=m[...,3:]/255.;im=(m[...,:3]*a+255*(1-a)).astype('u1')
        else: im=m[...,:3].copy()
        if k in(1,3,6):
            h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);g=cv2.inRange(h,(45,110,90),(85,255,255));g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9)))
            cs=[c for c in cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]];wd=[c for c in cs if cv2.boundingRect(c)[2]>=.95*cv2.boundingRect(c)[3]] or cs;c=max(wd,key=lambda c:cv2.contourArea(cv2.convexHull(c)))
            H=cv2.convexHull(c);q=None
            for e in np.linspace(.01,.15,60):
                p=cv2.approxPolyDP(H,e*cv2.arcLength(H,True),True)
                if len(p)==4:q=p[:,0].astype('f4');break
            if q is None:print('no quad',n,k)
            else:
                o=q[np.argsort(q[:,1])];tl,tr=sorted(o[:2],key=lambda p:p[0]);bl,br=sorted(o[2:],key=lambda p:p[0])
                M=cv2.getPerspectiveTransform(np.float32([[0,0],[639,0],[639,439],[0,439]]),np.float32([tl,tr,br,bl]))
                w=cv2.warpPerspective(S,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA);mk=cv2.warpPerspective(np.full(S.shape[:2],255,'u1'),M,(im.shape[1],im.shape[0]))
                # วาดเฉพาะบนพื้นบอร์ด (ขาว/เขียว) ไม่ทับมือ
                old=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);board=((old[...,2]>238)&(old[...,1]<25))|(g>0)
                fill=np.zeros(board.shape,'u1');nl,lb=cv2.connectedComponents((board&(mk>127)).astype('u1'));sz=np.bincount(lb.ravel());sz[0]=0;fill[lb==sz.argmax()]=1
                fill=cv2.morphologyEx(fill,cv2.MORPH_CLOSE,np.ones((3,3)))
                im[fill>0]=w[fill>0]
        # ให้ปลายผมอยู่ที่ 1/3 จอพอดีทุกรูป (ย่อ/ขยายยึดขอบล่าง)
        h_,w_=im.shape[:2];top=int(np.argmax((im[:,:,1]<110).sum(1)>12));tg=h_//3+6
        if top<tg: im=np.vstack([np.full((tg-top,w_,3),255,'u1'),im])[:h_]
        else:
            z=(h_-tg)/(h_-top);b=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);x=0 if k!=2 else (b.shape[1]-w_)//2;x=(b.shape[1]-w_)//2;im=b[-h_:,x:x+w_]
        print(n,k,top/h_)
        cv2.imwrite(f'{n}_{k}.jpg',im,[1,92])
r=[np.hstack([cv2.resize(cv2.imread(f'{n}_{k}.jpg'),(330,587)) for k in(1,2,3,4,5,6)]) for n in N];cv2.imwrite('all.jpg',np.vstack(r))
