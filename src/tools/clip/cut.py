import cv2,numpy as np,onnxruntime as ort
f=cv2.imread('cov.png');h,w=f.shape[:2]
s=ort.InferenceSession('isnet-general-use.onnx')
def run(x0,y0,x1,y1):
    c=f[y0:y1,x0:x1];x=cv2.resize(cv2.cvtColor(c,cv2.COLOR_BGR2RGB),(1024,1024)).astype('f4');x=x/x.max()-.5
    m=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f4')})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    M=np.zeros((h,w),'f4');M[y0:y1,x0:x1]=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC).clip(0,1);return M
A=run(150,700,1650,3840);B=run(250,750,1450,2000)
cv2.imwrite('mA.png',(A*255).astype('u1'));cv2.imwrite('mB.png',(B*255).astype('u1'))
g=np.array([200,60,200],'f4');o=[ (f*M[...,None]+g*(1-M[...,None])).astype('u1')[700:3840,150:1650] for M in(A,B)]
cv2.imwrite('maskchk.jpg',cv2.resize(np.hstack([f[700:3840,150:1650]]+o),(0,0),fx=.45,fy=.45))
