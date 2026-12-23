import json,subprocess
# (เริ่ม,จบ,ซูม,x0,y0) เวลาต้นฉบับ หน่วยพิกเซลบนจอ 1080
SH=[(0,2.1,1.85,150,0),(2.1,3.68,1.6,255,0),(5.30,5.95,1.65,100,620),(5.95,7.1333,1.15,0,0),(7.1333,8.85,1.4,309,0),(8.85,9.6333,1.5,360,0),(9.6333,10.9,1.5,100,0),(10.9,16.70,1.4,40,0)]
fc='';off=0;head=json.load(open('../sek/head.json'));F={}
for i,(a,b,z,x,y) in enumerate(SH):
    w=int(2160/z/2)*2;h=int(3840/z/2)*2
    fc+=f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={w}:{h}:{min(x*2,2160-w)}:{min(y*2,3840-h)},scale=1080:1920:flags=lanczos,setsar=1[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}];"
    for t,hy,x0,x1 in head:
        if a<=t<b: F[round((t-a+off)*4)]=None if i==2 else (hy*z,(x0-x)*z,(x1-x)*z)
    print('shot',i,round(off,2),round(off+b-a,2),'head',None if i==2 else round(min(hy for t,hy,*_ in head if a<=t<b)*z));off+=b-a
def R(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
for i,(a,b,z,x,y) in enumerate(SH):
    w=int(2160/z/2)*2;h=int(3840/z/2)*2;nf=round((b-a)*30)
    R(['-threads','2','-ss',str(a),'-i','../sek/korat.mp4','-an','-vf',f'crop={w}:{h}:{min(x*2,2160-w)}:{min(y*2,3840-h)},scale=1080:1920:flags=lanczos,setsar=1,fps=30','-frames:v',str(nf),'-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',f'p{i}.mp4'])
open('l.txt','w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(len(SH))))
R(['-f','concat','-safe','0','-i','l.txt','-c','copy','v.mp4'])
R(['-i','../sek/korat.mp4','-vn','-af',"aselect='between(t,0,3.68)+between(t,5.3,16.7)',asetpts=N/SR/TB,highpass=f=80,loudnorm=I=-14.5:TP=-1.8:LRA=11,aresample=48000",'-c:a','aac','-b:a','256k','a.m4a'])
R(['-i','v.mp4','-i','a.m4a','-c','copy','-shortest','source.mp4'])
out=[]
for k in range(int(off*4)+1):
    v=F.get(k)
    if not v: out.append(None);continue
    hy,l,r=v;q=min(455,max(160,(r-l)*1.25));out.append([int(hy+.2*q),int(hy+1.2*q),int(l),int(r)])
json.dump(out,open('faces.json','w'));print(off)
