import base64,sys,os,json
from playwright.sync_api import sync_playwright
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
T='/tmp/claude-0/-home-claude/1dc34b20-0053-52fb-a39a-aa58d0aeb8d0/scratchpad/kw/tools/fonts/'
F=''.join(f"@font-face{{font-family:A;font-weight:{w};src:url(data:font/ttf;base64,{b(T+f'Anuphan-{w}.ttf')})}}" for w in(400,600,700))
LOGO=b('/home/claude/kairodwai/img/logo-light.png')
HEAD=['เปิดคลิป','ตอบเลย','ได้อะไร','ไปถึงที่ รับเงินเลย','ยังผ่อนอยู่ก็ขายได้','ปิดท้าย ชวนเข้าเว็บ']
TM=['0–3 วิ','3–7 วิ','7–11 วิ','11–16 วิ','16–20 วิ','20–25 วิ']
DO=['ยืนข้างรถ มือหนึ่งวางบนฝากระโปรง อีกมือชี้เข้ากล้อง ยิ้ม พูดทันที ไม่สวัสดี',
'ถือมือถือแนวนอน เล็งถ่ายหน้ารถ พูดไปถ่ายไป ให้เห็นหน้าคนพูด',
'หันจอมือถือเข้ากล้อง อีกมือชี้ที่จอ ยิ้มกว้าง',
'ตบฝากระโปรงเบาๆ 1 ที แล้วยกนิ้วโป้งเข้ากล้อง',
'ยกซองเอกสารระดับอก ผายมือมาที่ซอง สีหน้าสบายใจ',
'ผายมือไปที่ป้ายขายรถไวบนกระจกรถ มือห้ามบังป้าย มองกล้อง ยิ้มค้าง 2 วิหลังพูดจบ']
C={
'korat':dict(prov='โคราช',end='ครับ',hooks=['คนโคราช อยากขายรถ ขายที่ไหนดี','ขายรถที่โคราช ไม่ต้องนั่งรอคนซื้อ','คนโคราช มีรถอยากขาย เริ่มตรงนี้'],
 say=['คนโคราช อยากขายรถ ขายที่ไหนดี','ถ่ายรูปรถ 5 มุม ส่งมาที่เว็บเราเลยครับ','เดี๋ยวเราประเมินราคาให้ฟรี','ตกลงราคากันได้ เฮาไปรับซื้อถึงหม่อง ตรวจเสร็จรับเงินเลย','รถยังผ่อนอยู่ก็ขายได้ เราปิดไฟแนนซ์ให้ครับ','รถปี 2016 เป็นต้นไป ส่งรูปมาที่ขายรถไวดอตคอมครับ'],
 wear='เสื้อโปโลขาวขายรถไว กางเกงขายาวสีกากี',fix='รอบที่แล้วถ่ายกลางคืน หน้ามืด รอบนี้ถ่ายกลางวัน 9–11 โมงหรือ 4–5 โมงเย็น'),
'khonkaen':dict(prov='ขอนแก่น',end='ค่ะ',hooks=['คนขอนแก่น อยากขายรถ ขายหม่องใด๋ดี','ขายรถที่ขอนแก่น บ่ต้องรอคนมาเบิ่ง','คนขอนแก่น ผู้ใด๋อยากขายรถ เริ่มตรงนี้'],
 say=['คนขอนแก่น อยากขายรถ ขายหม่องใด๋ดี','ถ่ายรูปรถ 5 มุม ส่งเข้าเว็บเฮาได้เลยค่ะ','ทีมงานประเมินราคาให้ฟรีเด้อค่ะ','ทีมงานไปตรวจรถฮอดหม่อง ตกลงราคาแล้วรับเงินทันที','รถยังผ่อนอยู่กะขายได้ เฮาปิดไฟแนนซ์ให้ค่ะ','รถปี 2016 เป็นต้นไป ส่งรูปมาที่ขายรถไวดอตคอมเด้อจ้า'],
 wear='เสื้อโปโลขาวขายรถไว กางเกงยีนส์',fix='รอบที่แล้วพูดแค่ “รถปี 2016” รอบนี้ต้องพูดให้ครบว่า “ปี 2016 เป็นต้นไป”'),
'ubon':dict(prov='อุบล',end='ค่ะ',hooks=['คนอุบล อยากขายรถ แต่บ่อยากโดนกดราคา','ขายรถที่อุบล ขายหม่องใด๋ดี','คนอุบล ผู้ใด๋อยากขายรถ เริ่มตรงนี้'],
 say=['คนอุบล อยากขายรถ แต่บ่อยากโดนกดราคา','ถ่ายรูปรถ 5 มุม ส่งเข้าเว็บขายรถไวได้เลยค่ะ','ทีมงานโทรกลับ ประเมินราคาให้ฟรีเด้อค่ะ','ทีมงานไปตรวจรถฮอดหม่อง ตกลงราคาแล้วรับเงินทันที','ผู้ใด๋ยังผ่อนอยู่ เฮาปิดไฟแนนซ์ให้พร้อมค่ะ','รถปี 2016 เป็นต้นไป ส่งรูปมาที่ขายรถไวดอตคอมเด้อค่ะ'],
 wear='เสื้อโปโลขาวขายรถไว กางเกงขาว เข็มขัดดำ',fix='รอบที่แล้วกว่าจะตอบใช้ 12 วิ รอบนี้ตอบ “ถ่ายรูปรถ 5 มุม” ให้ได้ภายในวิที่ 5'),
'buriram':dict(prov='บุรีรัมย์',end='ครับ',hooks=['พี่น้องบุรีรัมย์ อยากขายรถ ขายหม่องใด๋ดี','ขายรถที่บุรีรัมย์ บ่ต้องขับรถไปไส','พี่น้องบุรีรัมย์ มีรถอยากขาย เริ่มตรงนี้'],
 say=['พี่น้องบุรีรัมย์ อยากขายรถ ขายหม่องใด๋ดี','ถ่ายรูปรถ 5 มุม ส่งเข้าเว็บเราเลยครับ','ทีมงานประเมินราคาให้ฟรีครับ','ทีมงานไปตรวจรถถึงหม่อง ตกลงราคาแล้วรับเงินทันที','รถยังผ่อนอยู่กะขายได้ เราปิดไฟแนนซ์ให้ครับ','รถปี 2016 เป็นต้นไป ส่งรูปมาที่ขายรถไวดอตคอมครับ'],
 wear='เสื้อโปโลขาวขายรถไว กางเกงขายาวสีเข้ม',fix='ห้ามพูดว่า “รีไฟแนนซ์” ต้องพูดว่า “ปิดไฟแนนซ์” เท่านั้น และรอบนี้ใส่กางเกงขายาว ยิ้มตอนพูด'),
}
CSS=F+"""@page{size:A4;margin:0}*{box-sizing:border-box;margin:0}body{font-family:A;color:#111416;-webkit-print-color-adjust:exact}
.pg{width:794px;height:1122px;background:#F2F3F4;padding:34px 36px 30px;display:flex;flex-direction:column;gap:16px;page-break-after:always;overflow:hidden;position:relative}
.top{display:flex;align-items:center;gap:14px}.top .b{background:#111416;border-radius:10px;padding:9px 14px 8px}.top .b img{height:20px;display:block}.top p{font-size:15px;color:#5A6068}.top .n{margin-left:auto;font-size:15px;color:#5A6068}
h1{font-size:34px;line-height:1.3;font-weight:700}
.box{background:#fff;border:1px solid #E1E4E7;border-radius:16px;padding:18px 20px}
.box h2{font-size:18px;line-height:1.4;margin-bottom:10px}
.hk{display:flex;flex-direction:column;gap:8px}.hk div{background:#F4F5F6;border-radius:10px;padding:10px 14px;display:flex;gap:12px;align-items:center;font-size:18px;font-weight:600;line-height:1.4}
.c{flex:none;width:28px;height:28px;border-radius:50%;background:#2BCE6E;color:#111416;font-weight:700;font-size:16px;display:flex;align-items:center;justify-content:center;line-height:1}
.s{background:#fff;border:1px solid #E1E4E7;border-radius:16px;overflow:hidden;flex:1;display:flex;flex-direction:column;min-height:0}
.sh{background:#111416;color:#fff;display:flex;align-items:center;gap:12px;padding:10px 18px;font-size:20px;font-weight:700;line-height:1.4}.sh span:last-child{margin-left:auto;background:#fff;color:#111416;border-radius:9px;font-size:15px;padding:4px 12px}
.sb{display:flex;flex:1;min-height:0}.im{width:292px;flex:none;border-right:1px solid #E1E4E7;display:flex;align-items:center;justify-content:center;background:#fff;overflow:hidden}.im img{width:100%;height:100%;object-fit:cover;object-position:50% 0;display:block}
.tx{flex:1;min-width:0;padding:12px 22px;display:flex;flex-direction:column;justify-content:center;gap:20px}
.k{font-size:14px;font-weight:700;color:#12803F;line-height:1.4;margin-bottom:2px}.say{font-size:25px;font-weight:700;line-height:1.45}.do{font-size:18px;line-height:1.55;color:#33383E}
.ch{display:flex;flex-wrap:wrap;gap:8px}.ch b{background:#2BCE6E;border-radius:8px;padding:5px 13px;font-size:17px;line-height:1.45}
.g{display:grid;grid-template-columns:252px 1fr;gap:20px}ul{padding-left:20px;display:flex;flex-direction:column;gap:7px}li{font-size:16px;line-height:1.5}
.no{border-left:6px solid #E5484D}
"""
def nb(t): # ไม่หักกลางคำ: ห่อคำด้วย nowrap
    from pythainlp.tokenize import word_tokenize
    from pythainlp.util import dict_trie
    from pythainlp.corpus.common import thai_words
    global TR
    try: TR
    except NameError: TR=dict_trie(set(thai_words())|{'ขายรถไวดอตคอม','ขายรถไว','หม่องใด๋','ผู้ใด๋','ไฟแนนซ์','ปิดไฟแนนซ์','เป็นต้นไป','บุรีรัมย์','ขอนแก่น','โคราช','ฮอดหม่อง','ถึงหม่อง','เด้อค่ะ','เด้อจ้า','ประเมินราคา','กดราคา','ได้เลยค่ะ','ให้ครับ','ให้ค่ะ','ดอตคอม','ฝากระโปรง','นิ้วโป้ง','ทีมงาน','ที่ไหนดี','หม่องใด๋ดี','เว็บเราเลยครับ','เว็บเฮา','ขายได้','รับเงินทันที','รับเงินเลย','เห็นหน้า','คนพูด','พูดจบ','ส่งรูปมาที่','เข้ากล้อง','สบายใจ','ถือเอง','ห้ามซูม','ถ่ายไป','ให้พร้อมค่ะ'})
    return ''.join(w if w.isspace() else f'<span style="white-space:nowrap">{w}</span>' for w in word_tokenize(t,custom_dict=TR,engine='newmm'))
def frame(img,h,lab=False): # เฟรม 9:16 จริง มีเส้นหัวที่ 1/3
    w=h*9/16;t=h/3
    L=f'<text x="{w/2}" y="{t*.42}" text-anchor="middle" font-size="{h*.043}" font-weight="700" fill="#111416">ที่ว่างเหนือหัว 1 ใน 3</text><text x="{w/2}" y="{t*.62}" text-anchor="middle" font-size="{h*.034}" fill="#33383E">เว้นไว้ใส่การ์ดกับซับ</text>' if lab else f'<text x="{w/2}" y="{t*.55}" text-anchor="middle" font-size="15" fill="#33383E">เว้นว่าง</text>'
    return f"""<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="A" style="flex:none;display:block"><defs><clipPath id="r{h}"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs><g clip-path="url(#r{h})"><rect width="{w}" height="{h}" fill="#fff"/>
<image href="{img}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/><rect width="{w}" height="{t}" fill="#2BCE6E" opacity=".1"/>{L}
<line x1="0" y1="{t}" x2="{w}" y2="{t}" stroke="#12803F" stroke-width="2" stroke-dasharray="7 5"/></g><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="none" stroke="#111416" stroke-width="2"/></svg>"""
def make(n,pg):
    c=C[n];im=[f'data:image/jpeg;base64,{b(f"{n}_{k+1}.jpg")}' for k in range(6)]
    ON=[['ขายรถ'+c['prov'],'ที่ไหนดี?'],['ถ่ายรูปรถ 5 มุม'],['ประเมินราคาฟรี'],['ไปถึงที่','รับเงินทันที'],['ยังผ่อนอยู่ ขายได้'],['kairodwai.com','ปี 2016 เป็นต้นไป']]
    top=lambda i:f'<div class=top><div class=b><img src="data:image/png;base64,{LOGO}"></div><p>คลิป{c["prov"]} · แนวตั้ง 9:16 · ประมาณ 25 วินาที</p><p class=n>หน้า {i}/4</p></div>'
    sc=lambda k:f'<div class=s><div class=sh><span class=c>{k+1}</span><span>{HEAD[k]}</span><span>{TM[k]}</span></div><div class=sb><div class=im>{frame(im[k],420)}</div><div class=tx><div><div class=k>พูดว่า</div><div class=say>{nb("“"+c["say"][k]+"”")}</div></div><div><div class=k>ตัวหนังสือขึ้นจอ (ใส่ตอนตัด)</div><div class=ch>{"".join(f"<b>{x}</b>" for x in ON[k])}</div></div><div><div class=k>ทำอะไร</div><div class=do>{nb(DO[k])}</div></div></div></div></div>'
    li=lambda L:'<ul>'+''.join(f'<li>{nb(x)}</li>' for x in L)+'</ul>'
    p1=f"""<div class=pg>{top(1)}<h1>ขายรถ{c['prov']} ที่ไหนดี?</h1><div class=box><h2>ประโยคเปิด ถ่ายให้ครบ 3 แบบ</h2><div class=hk>{''.join(f'<div><span class=c>{i+1}</span><span>“{h}”</span></div>' for i,h in enumerate(c['hooks']))}</div></div>
<div class="box g">{frame(im[0],448,True)}<div><h2>ตั้งกล้องแบบนี้ทุกฉาก</h2>{li(['มือถือแนวตั้ง 9:16 ความละเอียด 4K เปิดกล้องหลัง วางบนขาตั้ง ห้ามซูมระหว่างถ่าย','เห็นตั้งแต่เข่าขึ้นไป หัวอยู่ต่ำกว่าขอบบน 1 ใน 3 ของจอ','รถกับป้ายขายรถไวอยู่ในภาพด้วย ป้ายหันเข้ากล้อง อ่านออก','แสงเข้าหน้า ห้ามย้อนแสง ห้ามมีเงาพาดหน้า','ติดไมค์ที่ปกเสื้อ ถ่ายที่เงียบ','แต่งตัว: '+c['wear'],'ก่อนพูดกับหลังพูดนิ่งไว้อย่างละ 1 วิ แล้วค่อยกดหยุด'])}</div></div>
<div class="box no"><h2>ห้ามพลาด</h2>{li([c['fix'],'พูดตามบอร์ดทุกคำ ผิดคำไหนถ่ายฉากนั้นใหม่ทั้งฉาก','ปิดป้ายทะเบียนรถให้มิด รวมกรอบป้ายที่มีชื่อเต็นท์','ห้ามบอกราคารับซื้อ ห้ามบอกว่าทีมมาจากไหน ห้ามบอกว่าต้องนัดล่วงหน้ากี่วัน ห้ามชวนแอดไลน์'])}</div></div>"""
    H=f'<meta charset=utf-8><style>{CSS}</style>'+p1+''.join(f'<div class=pg>{top(i+2)}{sc(2*i)}{sc(2*i+1)}</div>' for i in range(3))
    pg.set_content(H);pg.evaluate('document.fonts.ready');pg.wait_for_timeout(300)
    print(n,pg.evaluate("[...document.querySelectorAll('.pg')].map(p=>p.scrollHeight-p.clientHeight+'/'+Math.max(...[...p.querySelectorAll('.tx')].map(t=>t.scrollHeight-t.clientHeight),0))"))
    o=f"storyboard-{c['prov']}.pdf";pg.pdf(path=o,format='A4',print_background=True,margin=dict(top='0',bottom='0',left='0',right='0'));return o
if __name__=='__main__':
    with sync_playwright() as p:
        br=p.chromium.launch();pg=br.new_page(viewport=dict(width=794,height=1122))
        for n in (sys.argv[1:] or C): make(n,pg)
