import asyncio,base64,json,glob
from cfg import *
from playwright.sync_api import sync_playwright
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
def face(f,w,p):
    return ''.join(f"@font-face{{font-family:{f};font-weight:{w};src:url(data:font/woff2;base64,{b(glob.glob(f'npm/fontsource-{p}*/package/files/{p}-{s}-{w}-normal.woff2')[0])});{'unicode-range:U+0E00-0E7F,U+25CC;' if s=='thai' else ''}}}" for s in('latin','thai'))
CSS=face('K',700,'kanit')+face('K',600,'kanit')+face('M',700,'mali')+"""*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:K;background:transparent;position:relative;color:#fff}
.s{position:absolute;top:300px;left:0;width:1080px;text-align:center;font:700 66px/1.5 K;white-space:nowrap;-webkit-text-stroke:12px #101010;paint-order:stroke fill;}
.b{position:absolute;left:190px;top:300px;width:700px;height:184px;background:#141414;border-radius:22px;text-align:center;white-space:nowrap}
.b div{position:absolute;left:0;width:100%}.b .a{top:8px;font:600 37px/48px K;color:#d9d6ce}.b .n{top:50px;font:700 62px/84px K;color:#2BCE6E}.b .r{top:127px;font:600 37px/48px K}"""
LOGO=b('/home/claude/kairodwai/img/logo-light.png')
CARDCSS=""".c{position:absolute;inset:0;background:#141414;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:120px}
.c img{width:400px;margin-bottom:70px}.c h1{font:700 74px/1.4 K;margin-bottom:34px;white-space:nowrap}.c ol{list-style:none;padding:0;width:max-content}.c li{font:600 60px/1.75 K;display:flex;gap:28px}.c li b{color:#2BCE6E;width:44px}
.c .w{margin-top:70px;background:#2BCE6E;color:#101010;border-radius:22px;padding:22px 54px 24px;text-align:center}.c .w i{font:600 38px/1.4 K;display:block}.c .w u{font:700 82px/1.2 K;text-decoration:none;display:block}"""
if __name__=='__main__':
  with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport=dict(width=1080,height=1920))
    def shot(h,out):
        pg.set_content(f'<meta charset=utf-8><style>{CSS}{CARDCSS}</style>{h}');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(120);pg.screenshot(path=out,omit_background=True)
    for i,s in enumerate(SUBS):shot(f'<div class=s>{s[2]}</div>',f'ov/s{i}.png')
    for i,x in enumerate(BOXES):shot(f'<div class=b><div class=a>{x[2]}</div><div class=n>{x[3]}</div><div class=r>{x[4]}</div></div>',f'ov/b{i}.png')
    shot(f"<div class=c><img src='data:image/png;base64,{LOGO}'><h1>{CARD['h']}</h1><ol>{''.join(f'<li><b>{i+1}</b>{t}</li>' for i,t in enumerate(CARD['l']))}</ol><div class=w><i>เข้าเว็บ</i><u>kairodwai.com</u></div></div>",'ov/card.png')
