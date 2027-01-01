# ผลงานรับซื้อจริง (Moss 7 พ.ย. 69): รูปส่งมอบรถ 30 คันจากทีม — เบลอป้ายทะเบียนและหน้าลูกค้าแล้ว (ทีมงานเห็นหน้าได้) ทำที่ /home/claude/kr-photos
# ข้อมูลใน data/portfolio.json: img (hash ของ img/<hash>.jpg — build ทำ webp/srcset ให้เอง), brand, model, prov, dist, bslug (หน้ายี่ห้อ), pslug (หน้าจังหวัด)
# ไม่มีปี/เดือน/ไฟแนนซ์ของแต่ละคัน (ทีมถ่ายรูปเดียวตอนส่งมอบ ไม่เก็บข้อมูลอื่น) — ห้ามแต่งเพิ่ม
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CARS = json.load(open(os.path.join(HERE, 'data', 'portfolio.json'), encoding='utf-8'))

CARD = ('<article style="background: #FFFFFF; border: 1px solid #DEDBD3; border-radius: 16px; overflow: hidden; display: flex; flex-direction: column;">'
        '<img src="/img/{img}.jpg" alt="{alt}" width="1440" height="1080" style="display: block; width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: cover; background: #ECEAE4;">'
        '<div style="padding: 16px; display: flex; flex-direction: column; gap: 6px;">'
        '<{h} style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 500; font-size: 19px; line-height: 1.35;">{model}</{h}>'
        '{meta}</div></article>')
META = '<span style="font-size: 14px; color: #55534E;">{}</span>'
GRID = '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 16px;">{}</div>'


def where(c):
    return c['prov'] + (' ' + c['dist'] if c['dist'] else '')


def card(c, h='h3', meta=None):
    # meta: None = "รับซื้อถึงบ้าน · จังหวัด" (หน้าแรก/หน้าผลงาน) · ฟังก์ชัน = ข้อความเฉพาะหน้า · '' = ไม่มีบรรทัดรอง
    # ข้อความการ์ดต้องไม่ซ้ำกันข้ามหน้า (ด่าน ai-screen นับบรรทัด ≥ 12 ตัวอักษรที่ซ้ำกับหน้าอื่นเป็น "ซ้ำแม่แบบ")
    same = [x['img'] for x in reversed(CARS) if x['model'] == c['model'] and where(x) == where(c)]   # รุ่นและที่เดียวกันหลายคัน = alt ต้องไม่ซ้ำกัน
    alt = f"{c['model']} ที่ขายรถไวรับซื้อถึงบ้านที่{where(c)}" + (f" คันที่ {same.index(c['img']) + 1}" if len(same) > 1 else '')
    m = ('รับซื้อถึงบ้าน · ' + where(c)) if meta is None else meta
    return CARD.format(img=c['img'], alt=html.escape(alt), h=h, model=html.escape(c['model']),
                       meta=META.format(html.escape(m)) if m else '')


def by_brand(slug, n=8):
    return [c for c in CARS if c['bslug'] == slug][:n]


# 1 ม.ค. 70 (มอส: คำเชียงใหม่ พิษณุโลก อันดับตก ต้องแก้): หน้าที่มีรถจริงคันเดียว โชว์รถที่ทีมไปรับในจังหวัดใกล้ๆ ด้วย · ทุกการ์ดบอกจังหวัดจริง ห้ามทำให้เข้าใจว่าเป็นจังหวัดของหน้า
NEAR = {'chiang-mai': ['ลำปาง', 'เชียงราย'], 'phitsanulok': ['กำแพงเพชร', 'ลำปาง']}


def by_prov(slug, n=12):
    own = [c for c in CARS if c['pslug'] == slug]
    return (own + [c for p in NEAR.get(slug, []) for c in CARS if c['prov'] == p])[:n]


CAR_ITEM = '<div class="kc-i" style="flex: 0 0 86%; min-width: 0; scroll-snap-align: start; display: flex;">{}</div>'
CAR_JS = ('<script>(function(){document.querySelectorAll(".kc").forEach(function(w){var s=w.querySelector(".kc-s"),d=w.querySelectorAll(".kc-d");'
          'if(!s||!d.length)return;function u(){var it=s.children,b=0,m=1e9;for(var i=0;i<it.length;i++){var x=Math.abs(it[i].offsetLeft-s.offsetLeft-s.scrollLeft);if(x<m){m=x;b=i}}'
          'd.forEach(function(e,i){e.style.background=i===b?"#141414":"#CFCBC2";e.style.width=i===b?"20px":"8px"})}'
          's.addEventListener("scroll",function(){window.requestAnimationFrame(u)},{passive:true});u()})})();</script>')


def carousel(cars, h='h3', meta=None):
    """รถที่รับซื้อล่าสุด (Moss 30 พ.ย. 69): ปัดซ้าย-ขวา ใหม่สุดซ้าย มีจุดบอกตำแหน่ง · คันเดียว = การ์ดเต็มกว้างแบบเดิม"""
    if len(cars) < 2:
        return grid(cars, h, meta)
    items = []
    for i, c in enumerate(cars):
        a = card(c, h, meta(c) if callable(meta) else meta).replace('<article style="', '<article style="width: 100%; ', 1)
        if i: a = a.replace('<img src=', '<img loading="lazy" decoding="async" src=', 1)
        items.append(CAR_ITEM.format(a))
    dots = ''.join('<span class="kc-d" style="display: block; height: 8px; width: 8px; border-radius: 4px; background: #CFCBC2; transition: width .2s;"></span>' for _ in cars)
    return ('<div class="kc" style="display: flex; flex-direction: column; gap: 14px; min-width: 0;">'
            '<div class="kc-s" style="display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 2px;">'
            + ''.join(items) + '</div>'
            f'<div aria-hidden="true" style="display: flex; justify-content: center; gap: 6px;">{dots}</div></div>' + CAR_JS)


def grid(cars, h='h3', meta=None):
    return GRID.format(''.join(card(c, h, meta(c) if callable(meta) else meta) for c in cars))


def prov_meta(c):
    # ในหน้าจังหวัดไม่ต้องย้ำชื่อจังหวัด — บอกเขต/อำเภอถ้ามี ไม่มีก็ไม่ใส่บรรทัดรอง
    return (('เขต' if c['prov'] == 'กรุงเทพฯ' else 'อ.') + c['dist']) if c['dist'] else ''


def brand_meta(c):
    return where(c)


def intro(cars, label, total=0):
    # ประโยคเปิดเซกชัน "รับซื้อล่าสุด" ต่อหน้า — ใส่รายชื่อรุ่นจริง จะได้ไม่ซ้ำกับหน้าอื่น (ด่าน ai-screen)
    # total: จำนวนจริงทั้งหมดของหน้านั้น — การ์ดโชว์ไม่เกิน 8/12 คัน อย่าให้เลขขัดกับหน้าผลงาน (29 ธ.ค. 69)
    n = f"{len(cars)} คันล่าสุดจาก {total} คัน" if total and total > len(cars) else f"{len(cars)} คัน"
    return f"{n}ที่ทีมไปรับถึงบ้าน{label}: " + ', '.join(c['model'] for c in cars) + ' ถ่ายตอนส่งมอบ เบลอป้ายทะเบียนและหน้าลูกค้า'


def chips(linkable):
    """แถวชิปลิงก์ไปหน้ายี่ห้อ/จังหวัดที่มีรถจริง (ลิงก์ภายใน: Google ตามจากหน้าผลงานไปหน้าอื่นได้)"""
    chip = 'height: 40px; padding: 0 14px; box-sizing: border-box; border-radius: 20px; background: #FFFFFF; border: 1px solid #DEDBD3; display: inline-flex; align-items: center; gap: 6px; font-size: 14px; white-space: nowrap; text-decoration: none; color: #141414;'
    cnt = '<span style="color: #55534E;">{}</span>'
    return '<div style="display: flex; flex-wrap: wrap; gap: 8px;">' + ''.join(
        f'<a href="/{slug}/" style="{chip}">{html.escape(label)} ' + cnt.format(n) + '</a>' for slug, label, n in linkable) + '</div>'


def portfolio_sections():
    """หน้า /portfolio/: การ์ดทั้ง 30 คันแบบ static (อยู่ใน HTML ตรงๆ — ไม่ต้องรอ JS, build ใส่ webp/srcset/lazy ให้ทุกรูป)"""
    import brands, provinces
    bc = {}
    for c in CARS:
        if c['bslug']: bc[c['bslug']] = bc.get(c['bslug'], 0) + 1
    pc = {}
    for c in CARS:
        if c['pslug'] and c['pslug'] in provinces.BY: pc[c['pslug']] = pc.get(c['pslug'], 0) + 1
    brand_chips = chips([(s, brands.BY[s]['name'], n) for s, n in sorted(bc.items(), key=lambda x: -x[1])])
    prov_chips = chips([(s, provinces.BY[s]['h1'], n) for s, n in sorted(pc.items(), key=lambda x: -x[1])])
    lab = '<span style="font-size: 14px; font-weight: 500; color: #55534E;">{}</span>'
    nprov = len(set(c['prov'] for c in CARS))
    head = (f'<p style="margin: 0; font-size: 17px; line-height: 1.6; color: #3D3B37;">{len(CARS)} คันจาก {nprov} จังหวัด ถ่ายตอนทีมไปรับรถและส่งมอบเงินถึงบ้านลูกค้า '
            'เบลอป้ายทะเบียนและหน้าลูกค้าทุกคัน ไม่มีรูปสต็อกหรือรูปที่สร้างด้วยคอมพิวเตอร์</p>'
            '<div style="display: flex; flex-direction: column; gap: 10px;">' + lab.format('ดูหน้ายี่ห้อ') + brand_chips
            + lab.format('ดูหน้าจังหวัด') + prov_chips + '</div>')
    return head, grid(CARS, 'h2')
