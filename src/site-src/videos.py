# คลิปบนหน้าเว็บ (มอส 30 ธ.ค. 69: "ทุกหน้าควรมี vdo" + "จัดเรียงให้ perfect ในแต่ละหน้าอะไรควรอยู่ตรงไหน")
# เพิ่มคลิป = วางไฟล์ /video/<file>.mp4 .webp .jpg แล้วเพิ่ม 1 รายการใน data/videos.json (key = path ไม่มี / หัวท้าย · "main" = คลิปกลาง) build แล้วขึ้นเอง
# ลำดับหน้า: ฟอร์ม → คลิป → รูปส่งมอบจริง → รายละเอียด → คำถาม · หน้ารุ่นที่ยังไม่มีคลิปของตัวเอง ใช้ของยี่ห้อ แล้วค่อยคลิปกลาง
# หน้าจังหวัด/ยี่ห้อที่ยังไม่มีคลิปตัวเอง = ไม่โชว์ (ไม่แปะคลิปกลางทุกหน้า) · preload=none ไม่ถ่วงความเร็ว · เลื่อนถึงแล้วเล่นเองแบบปิดเสียง + ปุ่มเปิดเสียง (site.js)
import json, os, re
REG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'videos.json'), encoding='utf-8'))


def src(key):
    return '/video/' + REG[key].get('file', 'rub-sue-rot-' + key.replace('/', '-'))


def wide(key):
    """มีรูปแนวนอน 1280x720 ไหม (ทำด้วย src/tools/clip/thumb_wide.js) · Google ใช้รูปนี้โชว์ในผลค้น ปกแนวตั้งใช้บนหน้าเว็บเหมือนเดิม"""
    return os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..') + src(key) + '-wide.jpg')


def key_for(path, base):
    """คลิปที่หน้านี้ใช้: ของตัวเอง → ยี่ห้อแม่ → คลิปกลาง"""
    p = path.strip('/')
    if p in REG: return p
    if base in ('Brand', 'Province') : return None
    if '/' in p and p.split('/')[0] in REG: return p.split('/')[0]
    return 'main' if 'main' in REG else None


def own(path):
    """คลิปที่หน้านี้เป็นเจ้าของ (บอก Google ที่หน้าเดียว) · คลิปกลางเป็นของหน้าแรก"""
    p = path.strip('/') or 'main'
    return p if p in REG else None


def _tag(k):
    f = src(k)
    return ('<div style="position: relative; width: 300px; max-width: 100%; margin: 0 auto;">'
            f'<video data-auto="1" controls="controls" playsinline="playsinline" preload="none" poster="{f}.webp" src="{f}.mp4" width="540" height="960" aria-label="{REG[k]["h"]}" '
            'style="display: block; width: 100%; height: auto; aspect-ratio: 9 / 16; border-radius: 20px; background: #141414;"></video>'
            '<button type="button" data-snd="1" hidden="hidden" style="position: absolute; bottom: 76px; left: 50%; transform: translateX(-50%); white-space: nowrap; min-height: 44px; padding: 0 16px; border: 0; border-radius: 22px; background: rgba(20, 20, 20, 0.78); color: #FFFFFF; font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer;">เปิดเสียง</button></div>')


H2 = '<h2 style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(26px, 3.5vw, 32px); line-height: 1.3;">{}</h2>'
P = '<p style="margin: 0; font-size: 16px; line-height: 1.7; color: #3D3B37; max-width: 760px;">{}</p>'


def section(k):
    v = REG[k]
    return ('<section id="คลิป"><div style="max-width: 1120px; margin: 0 auto; padding: 24px 20px; display: flex; flex-wrap: wrap; align-items: center; gap: 24px 48px;">'
            '<div style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 16px;">' + H2.format(v['h']) + P.format(v['p']) + '</div>' + _tag(k) + '</div></section>')


def inline(path, base='Docs'):
    """หน้าบทความ: อยู่ใต้ฟอร์มในเนื้อหา"""
    k = key_for(path, base)
    return f'<div id="คลิป" style="display: flex; flex-direction: column; gap: 16px; margin-top: 12px;"><strong style="font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: 22px; line-height: 1.35;">{REG[k]["h"]}</strong>{_tag(k)}</div>' if k else ''


def _sec(body, i):
    a = body.rindex('<section', 0, i); return a, body.index('</section>', i) + len('</section>')


def place(body, base, path):
    """ยี่ห้อ/จังหวัด: ฟอร์ม → คลิป → รูปส่งมอบ · หน้าแรก/เช็คราคา: คลิปต่อจากฟอร์ม"""
    if base not in ('Brand', 'Province', 'Main', 'Price'): return body
    k, cars = key_for(path, base), ''
    if base in ('Brand', 'Province'):
        m = re.search(r'<h2[^>]*>[^<]*(?:ที่รับซื้อล่าสุด|ล่าสุด)</h2>', body)
        if m:
            a, b = _sec(body, m.start()); cars = body[a:b]; body = body[:a] + body[b:]
    e = body.index('</section>', body.index('<section id="top"')) + len('</section>')
    return body[:e] + (section(k) if k else '') + cars + body[e:]
