import cv2,numpy as np
from ov import CSS,b
from playwright.sync_api import sync_playwright
f=cv2.imread('cov.png').astype('f4');m=cv2.imread('mA.png',0).astype('f4')/255
x0,y0,w=110,430,1600;h=round(w*16/9);sz=(1080,1920)
f=cv2.resize(f[y0:y0+h,x0:x0+w],sz,interpolation=cv2.INTER_AREA);m=cv2.resize(m[y0:y0+h,x0:x0+w],sz,interpolation=cv2.INTER_AREA)
m=np.clip((m-.35)/.4,0,1)
hard=(m>.5).astype('u1');n,l,st,_=cv2.connectedComponentsWithStats(hard);k=1+np.argmax(st[1:,4]);hard=(l==k).astype('u1');m*=cv2.dilate(hard,np.ones((5,5)))
d=cv2.distanceTransform(1-hard,cv2.DIST_L2,5);ol=np.clip(11.5-d,0,1);ol=cv2.GaussianBlur(ol,(3,3),0)
o=f*(1-ol[...,None])+255*ol[...,None];o=o*(1-m[...,None])+f*m[...,None]
cv2.imwrite('cb.png',o.astype('u1'))
H=f"""<meta charset=utf-8><style>{CSS}
.k{{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap}}
.l1{{top:1168px;background:#2BCE6E;color:#101010;font:700 104px/1.36 K;padding:0 44px;border-radius:20px}}
.l2{{top:1300px;font:700 196px/1.35 K;-webkit-text-stroke:26px #101010;paint-order:stroke fill}}
.h{{position:absolute;font:700 62px/1.42 M;-webkit-text-stroke:12px #101010;paint-order:stroke fill;text-align:center;white-space:nowrap}}
</style><img src="data:image/png;base64,{b('cb.png')}" style="position:absolute;inset:0">
<div class=h style="left:44px;top:390px;transform:rotate(-7deg)">ขายเอง<br>นานไหม?</div>
<div class=h style="left:690px;top:300px;transform:rotate(5deg)">ส่งรูปกี่มุม?</div>
<div class=h style="left:720px;top:520px;transform:rotate(-4deg)">ประเมิน<br>ฟรีไหม?</div>
<div class="k l1">ขายรถโคราช</div><div class="k l2">ที่ไหนดี?</div>"""
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport=dict(width=1080,height=1920));pg.set_content(H);pg.evaluate('document.fonts.ready');pg.wait_for_timeout(300);pg.screenshot(path='out/cover.png')
i=cv2.imread('out/cover.png');cv2.imwrite('out/rub-sue-rot-korat-cover.jpg',i,[1,95])
cv2.imwrite('covz.jpg',np.hstack([cv2.resize(i,(720,1280)),cv2.resize(i[290:1170,60:900],(1222,1280))]))
