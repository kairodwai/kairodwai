# หน้าบทความ/คู่มือ = หน้าขาย (ติ๊ดสั่ง 26 ธ.ค. 69: "ทุกหน้าบทความ ต้องไม่เหมือนบทความ … จบการขาย และแอดไลน์หาเราเลยเหมือนหน้าแรก")
# ยกชิ้นส่วนจริงของหน้าแรก (หัวเว็บปุ่มแอดไลน์ · ฟอร์มขอราคา · 3 ขั้นตอน · แถบแอดไลน์) มาใส่ใน Docs@* , /documents/ , /finance/
# เนื้อหาเดิม title H1 ไม่เปลี่ยน แค่คำตอบสั้นอยู่บนสุดแล้วตามด้วยฟอร์มทันที
import re
MAIN = {}   # patches.apply('Main') เก็บ body/logic ไว้ตรงนี้ (Main build ก่อนทุกหน้า)
MARK = '<!--SELL-->'
LINE_BTN = ('<button type="button" onClick="{{{{ goForm }}}}" style="flex: 1 1 200px; display: inline-flex; align-items: center; justify-content: center; gap: 8px; height: 52px; padding: 0 24px; border: 0; border-radius: 26px; '
            'background: #06C755; color: #0B1A10; font-family: \'Kanit\', sans-serif; font-weight: 500; font-size: 17px; cursor: pointer; white-space: nowrap;">__LINE_SVG__<span>แอดไลน์ ส่งรูปรถ</span></button>')
CALL = ('<a href="tel:+66914922662" style="flex: 1 1 200px; display: inline-flex; align-items: center; justify-content: center; height: 52px; padding: 0 20px; box-sizing: border-box; border: 1px solid #141414; border-radius: 26px; '
        'color: #141414; text-decoration: none; font-weight: 500; font-size: 16px; white-space: nowrap;">โทร 091-492-2662</a>')
CTA = ('<div class="kr-cta" style="margin-top: 16px; background: #FFFFFF; border: 1px solid #DEDBD3; border-radius: 16px; padding: 20px; display: flex; flex-direction: column; gap: 14px;">'
       '<div style="display: flex; flex-direction: column; gap: 4px;"><strong style="font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: 20px; line-height: 1.35;">{}</strong>'
       '<span style="font-size: 15px; line-height: 1.6; color: #3D3B37;">กรอกข้อมูลรถไม่ถึง 1 นาที แล้วคุยราคากับทีมในไลน์</span></div>'
       '<div style="display: flex; flex-wrap: wrap; gap: 10px;">' + LINE_BTN + CALL + '</div></div>')
REVIEW = ('<p style="margin: 0; font-size: 15px; line-height: 1.6; color: #3D3B37;">13 คนที่รีวิวบน<a href="https://www.facebook.com/Kairodwai/reviews" target="_blank" rel="noopener">เพจ Facebook ขายรถไว</a> กดแนะนำทั้งหมด (ธ.ค. 2569)</p>')
CARS = ('<section><div style="max-width: 1120px; margin: 0 auto; padding: 56px 20px; display: flex; flex-direction: column; gap: 24px;">'
        '<h2 style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(26px, 3.5vw, 32px); line-height: 1.3; text-align: center;">รถที่รับซื้อล่าสุด</h2>{}'
        '<div style="display: flex; justify-content: center;"><a href="/portfolio/" style="display: inline-flex; align-items: center; height: 48px; padding: 0 24px; box-sizing: border-box; border: 1px solid #141414; border-radius: 24px; color: #141414; text-decoration: none; font-weight: 500; font-size: 16px;">ดูผลงานรับซื้อทั้งหมด</a></div></div></section>')

# 3 ข้อให้คนอ่านเช็กคนซื้อเอง (จาก Mos Hub: 25 Grams ทำในบทความ) — เป็นกลาง ใครตอบครบก็ได้ผลดีเหมือนกัน · กดแล้วทำงานใน site.js
ASK = '<section class="kr-ask" aria-labelledby="kr-ask-h"><div><h2 id="kr-ask-h">จะขายให้ใคร ถาม 3 ข้อนี้ก่อน</h2><p>ใช้กับทุกเจ้าที่คุยอยู่ รวมถึงเราด้วย กดตามที่เขาตอบ</p><ol><li><div><strong>1. จ่ายเงินครบตอนไหน</strong><p>คำตอบที่ดีคือก่อนเซ็นโอนและก่อนรับรถไป</p></div><div class="kr-ask-b"><button type="button" data-ask="1y" aria-pressed="false">ตอบชัด</button><button type="button" data-ask="1n" aria-pressed="false">ไม่ชัด</button></div></li><li><div><strong>2. นอกจากราคารถ เราต้องจ่ายอะไรอีก</strong><p>ถามให้ครบทั้งค่าตรวจ ค่านัด ค่าโอน</p></div><div class="kr-ask-b"><button type="button" data-ask="2y" aria-pressed="false">ตอบชัด</button><button type="button" data-ask="2n" aria-pressed="false">ไม่ชัด</button></div></li><li><div><strong>3. ถ้ายังผ่อนไม่หมด ใครจัดการยอดปิด</strong><p>ถามว่าใครพาไป และใครเดินเรื่องโอนเล่ม</p></div><div class="kr-ask-b"><button type="button" data-ask="3y" aria-pressed="false">ตอบชัด</button><button type="button" data-ask="3n" aria-pressed="false">ไม่ชัด</button></div></li></ol><p id="kr-ask-r" role="status">ยังไม่ได้กดสักข้อ</p><div class="kr-ask-us"><strong>ขายรถไวตอบ 3 ข้อนี้ว่า</strong><p>ตรวจสภาพเสร็จ รับเงินทันที ประเมินราคาฟรี ทีมไปดูรถถึงที่ฟรี ส่วนค่าโอนผู้ขายจ่ายตามยอดจริงที่ขนส่ง ถ้ายังผ่อนอยู่ ทีมพาไปปิดยอดและเดินเรื่องโอนให้</p></div></div></section>'


# แถบปุ่มล่างมือถือ (จาก Mos Hub: 25 Grams มี) — โผล่หลังเลื่อนพ้นฟอร์ม หายเมื่อถึงแถบแอดไลน์ท้ายหน้า/กำลังพิมพ์ (เปิดปิดใน site.js)
# อยู่หลัง </footer> ตั้งใจ: lastmod.fp ไม่นับข้อความหลัง footer → วันที่อัปเดตของหน้าไม่ขยับทั้งที่เนื้อหาไม่เปลี่ยน
BAR = ('<div class="kr-bar" role="region" aria-label="ปุ่มติดต่อด่วน"><button type="button" onClick="{{ goForm }}">__LINE_SVG__<span>แอดไลน์ ส่งรูปรถ</span></button>'
       '<a href="tel:+66914922662" aria-label="โทร 091-492-2662">โทร</a></div>')


def _cut(s, a, b):
    i = s.index(a); return s[i:s.index(b, i) + len(b)]


def wrap(name, body, full):
    m = MAIN['body']
    head = _cut(m, '<header', '</header>')
    form = _cut(m, '<form', '</form>')
    steps = _cut(m, '<section aria-labelledby="steps-h"', '</section>')
    band = _cut(m, '<section aria-label="ติดต่อ"', '</section>')
    top = _cut(m, '<section id="top"', '<form'); ul = _cut(top, '<ul', '</ul>')
    body = body.replace(_cut(body, '<header', '</header>'), head, 1)
    if MARK not in body:   # /documents/ /finance/ : ใต้ย่อหน้าแรกหลัง h1
        p = body.index('</p>', body.index('</h1>')) + 4
        body = body[:p] + MARK + body[p:]
    sell = '<div id="top" style="display: flex; flex-direction: column; gap: 20px; width: 100%;">' + form + '%%CLIP%%' + REVIEW + (ul if name != 'Finance' else '') + '</div>'
    if full in (None, 'Docs') and name == 'Docs':   # /documents/ รายการเอกสารอยู่ใต้ฟอร์มแล้ว ต้องมีหัวข้อของมันเอง
        sell += '<h2 style="margin: 12px 0 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(24px, 3.5vw, 30px); line-height: 1.3;">ขายกับเรา เตรียม 3 อย่างนี้</h2>'
    # การ์ดแอดไลน์คั่นกลางเนื้อหา: ก่อนหัวข้อที่ 3 ของส่วนหลัก (ถ้าเนื้อหายาวพอ)
    i = body.index(MARK); end = body.index('</section>', i)
    hs = [x.start() for x in re.finditer(r'<h2', body[i:end])]
    if len(hs) >= 5:
        j = i + hs[2]
        body = body[:j] + CTA.format('รถคุณขายได้เท่าไหร่ ให้ทีมดูรูปก่อนได้') + body[j:]
    body = body.replace(MARK, sell, 1)
    a = body.rindex('<section style="background: #06C755;">'); b = body.index('</section>', a) + 10
    t = re.search(r'<h2[^>]*>(.*?)</h2>', body[a:b], re.S).group(1)
    if t not in ('พร้อมขายรถแล้ว', 'เอกสารพร้อมแล้ว'): band = band.replace('อยากรู้ราคารถคุณตอนนี้', t)
    cars = ''
    if 'ที่ขายรถไวรับซื้อถึงบ้านที่' not in body:
        import portfolio
        cars = CARS.format(portfolio.carousel(portfolio.CARS[:8], 'h3', portfolio.where))
    if name == 'Finance':   # หน้านี้มีจุดเด่นกับขั้นตอนของตัวเองแล้ว ไม่ใส่ซ้ำ · ปุ่มเช็คราคาเดิมพาออกไปหน้าแรก → การ์ดแอดไลน์แทน
        steps = ''
        x = re.search(r'<a href="[^"]*"[^>]*>เช็คราคารถของคุณ</a>', body[:a]); assert x, 'finance cta'
        c = CTA.format('ผ่อนอยู่ จะเหลือเงินเท่าไหร่')
        body = body[:x.start()] + c + body[x.end():]; a += len(c) - (x.end() - x.start()); b += len(c) - (x.end() - x.start())
    tail = body[b:]; assert tail.count('</footer>') == 1, (name, 'footer')
    # กล่อง 'ถาม 3 ข้อ' (ASK) เอาออก 30 ธ.ค. 69 มอส: เว็บพูดเยอะเหมือนไล่ลูกค้าไปถามเจ้าอื่น
    return body[:a] + steps + cars + band + tail.replace('</footer>', '</footer>' + BAR), MAIN['logic']
