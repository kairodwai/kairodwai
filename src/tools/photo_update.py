# หน้า kairodwai.com/photo-update/ : ทีมส่งรูป + คลิป ของทุกหน้าเว็บ ยอดรวมทั้งทีมข้างบน แล้วเลือกหน้าเอง ไม่มีวันกำหนดไม่มีคิว (มอส 30 ธ.ค. 69) · ลำดับโชว์+บทถ่าย = site-src/data/team-plan.json
# คลิป: เบราว์เซอร์ส่งตรงเข้า Drive (Apps Script clipStart/clipDone) → ชีท "คลิปทีม" สถานะ รอตัด → ตัดเสร็จขึ้น data/videos.json แล้วเปลี่ยนเป็น "ขึ้นเว็บแล้ว" · ต้องถ่ายใหม่ = "ถ่ายใหม่: เหตุผล" จะโชว์ให้ทีมเห็น
# รูป (Moss 30 พ.ย. 69): ทีมอัปรูปส่งมอบรถรายจังหวัด → Apps Script เก็บลง Drive + ชีท "รูปส่งมอบ" (รอเบลอ)
# → Claude เบลอหน้าลูกค้า/ป้ายทะเบียน → portfolio.py → ขึ้นเว็บ. รันใหม่ทุกครั้งที่ portfolio เปลี่ยน: python3 src/tools/photo_update.py
import os, re, sys, json, html, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'site-src'))
import portfolio, provinces, provinces_all, brands, videos

API = 'https://script.google.com/macros/s/AKfycbxNPhptcN66kGl4Bm6eiwsQSp-TrAnTsCn3GDosZFSn0Q5XYKdPozMqyXEBrHLWrxS_/exec'
HASH = 'b749698f5421420ddbf30d5d018e91db619285004bdd06b52c798f7479da3d66'   # SHA-256 รหัสทีม (Apps Script เช็คซ้ำฝั่งเซิร์ฟเวอร์)
HASH2 = '3c62ea9a18c97b1314001d8830f7033d9829214d49ce11687b01cb21a89760dc'   # SHA-256 ของกุญแจในลิงก์ทีม (มอส 28 ธ.ค.: ไม่ต้องพิมพ์รหัส) ลิงก์ = /photo-update/#k=<กุญแจ> · ห้ามเขียนกุญแจตรงๆ ใน repo
SHORT = {'กรุงเทพฯ': 'กรุงเทพฯ', 'กรุงเทพมหานคร': 'กรุงเทพฯ', 'นครราชสีมา': 'โคราช', 'พระนครศรีอยุธยา': 'อยุธยา', 'สงขลา': 'หาดใหญ่ สงขลา'}
ALL = (['กรุงเทพฯ', 'นนทบุรี', 'สมุทรปราการ', 'สมุทรสาคร', 'ชลบุรี', 'ระยอง', 'สระบุรี', 'นครราชสีมา', 'ขอนแก่น', 'อุบลราชธานี',
        'เชียงใหม่', 'เชียงราย', 'พิษณุโลก', 'สงขลา', 'ภูเก็ต'] + [p for _, p, _ in provinces_all.NEW])


# รุ่นที่ยังไม่มีรูปบนเว็บ (มอส 29 ธ.ค. "ต้องครบเลย จะให้ลูกน้องคอยอัพ") = รายการรับซื้อทั้งหมด ลบรุ่นที่มีรูปแล้ว
ALIAS = {'C350e': 'C-Class', 'CLA 250': 'CLA', 'GLA 200': 'GLA', 'GLA 250': 'GLA', 'GLC 250d': 'GLC', 'SLC 300': 'SLC',
         '320i': 'Series 3', '330e': 'Series 3', '528i': 'Series 5', '3': 'MG3', '2': 'Mazda2', 'Yaris Ativ': 'Yaris ATIV'}
_h = open(os.path.join(ROOT, 'src', 'design', 'project', 'Price.dc.html')).read()
CARS_ALL = json.JSONDecoder().raw_decode(_h[_h.index('var CARS = ') + 11:])[0]
def _has(brand):
    out = set()
    for c in portfolio.CARS:
        if c['brand'] != brand: continue
        m = re.sub('^' + re.escape(brand) + r'\s*', '', c['model'])
        m = next((v for k, v in ALIAS.items() if m == k or (len(k) > 2 and m.startswith(k))), m)
        hit = [x for x in CARS_ALL[brand] if m.lower() == x.lower() or m.lower().startswith(x.lower() + ' ') or x.lower() == 'corolla ' + m.lower()]
        if hit: out.add(max(hit, key=len))

    return out
MISS = [(b, len(ms), [m for m in ms if m not in _has(b)]) for b, ms in CARS_ALL.items()]
MISS = [(b, n, ms) for b, n, ms in MISS if ms]
nmiss = sum(len(ms) for _, _, ms in MISS); nall = sum(len(m) for m in CARS_ALL.values())
need = ''.join(f'<section><h3>{b}<span>{"ไม่มีรูป" if len(ms) == n else "ขาด " + str(len(ms)) + " จาก " + str(n)}</span></h3><ul>' + ''.join(f'<li>{m}</li>' for m in ms) + '</ul></section>' for b, n, ms in MISS)

# ---------- ทุกหน้าเว็บที่ต้องมีคลิปกับรูป (อ่านจาก sitemap = หน้าใหม่ขึ้นเอง) ----------
PLAN = json.load(open(os.path.join(ROOT, 'src', 'site-src', 'data', 'team-plan.json'), encoding='utf-8'))
_sm = [m.strip('/') for m in re.findall(r'<loc>https://kairodwai\.com(/[^<]*)</loc>', open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read())]
ORDER = PLAN['order']
PAGES = []
def add(slug, label, g, cars, who, prov=None):
    PAGES.append(dict(s=slug, l=label, g=g, clip=int(slug in videos.REG), need=PLAN['photos_need'] if g != 'กลาง' else 0,
                      n=len(cars), c=[[c['img'], c['model']] for c in cars[:12]], p=prov, w=who, v=videos.src(slug) if slug in videos.REG else ''))
add('main', 'หน้าแรก', 'กลาง', [], '')
for s in _sm:
    if s in provinces.BY:
        d = provinces.BY[s]; add(s, SHORT.get(d['prov'], d['prov']), 'จังหวัด', [c for c in portfolio.CARS if c['pslug'] == s], d['short'], 'กรุงเทพฯ' if s == 'bangkok' else d['prov'])
    elif s in brands.BY:
        add(s, brands.BY[s]['name'], 'ยี่ห้อ', [c for c in portfolio.CARS if c['bslug'] == s], brands.BY[s]['name'])
    elif s in PLAN['models'] or s.split('/')[0] in brands.BY:
        m = PLAN['models'].get(s) or dict(label=s.split('/')[-1], match=re.escape(s.split('/')[-1]), say=s.split('/')[-1])
        add(s, m['label'], 'รุ่น', [c for c in portfolio.CARS if re.search(m['match'], c['model'])], m['say'])
PAGES.sort(key=lambda x: ORDER.index(x['s']) if x['s'] in ORDER else 99)
# ผลงานที่เผยแพร่แล้ว (มอส 30 ธ.ค. 69: ให้เห็นว่าตัดเสร็จเป็นยังไง ไว้ตรวจซ้ำ) ใหม่สุดก่อน · รูปใหม่ได้วันที่ของวันที่รันสคริปต์นี้ครั้งแรก
_df = os.path.join(ROOT, 'src', 'site-src', 'data', 'portfolio-dates.json'); _pd = json.load(open(_df)); _today = __import__('datetime').date.today().isoformat()
for c in portfolio.CARS: _pd.setdefault(c['img'], _today)
json.dump(_pd, open(_df, 'w'), indent=0)
LAB = {x['s']: x['l'] for x in PAGES}
DONE = dict(v=[[videos.src(k), LAB.get(k, v['name']), v['date'], '/' if k == 'main' else f'/{k}/'] for k, v in sorted(videos.REG.items(), key=lambda x: x[1]['date'], reverse=True)],
            p=[[c['img'], c['model'], _pd[c['img']], f"/{c['pslug'] if c['pslug'] in provinces.BY else c['bslug'] or 'portfolio'}/", SHORT.get(c['prov'], c['prov'])] for c in sorted(portfolio.CARS, key=lambda c: _pd[c['img']], reverse=True)])
PROVS = sorted(set(ALL) | {c['prov'] for c in portfolio.CARS}, key=lambda p: (p not in {x['p'] for x in PAGES}, p))

page = open(os.path.join(ROOT, 'src', 'tools', 'photo_update.html'), encoding='utf-8').read()
J = lambda x: json.dumps(x, ensure_ascii=False).replace('<', '\\u003c')
for k, v in {'__NEED__': need, '__NMISS__': str(nmiss), '__API__': API, '__HASH__': HASH, '__HASH2__': HASH2, '__PAGES__': J(PAGES),
             '__PROVS__': J(PROVS), '__SC__': J(PLAN['scenes']), '__SETUP__': J(PLAN['setup']), '__NEVER__': J(PLAN['never']), '__DONE__': J(DONE)}.items():
    assert k in page, k
    page = page.replace(k, v)
os.makedirs(os.path.join(ROOT, 'photo-update'), exist_ok=True)
open(os.path.join(ROOT, 'photo-update', 'index.html'), 'w', encoding='utf-8').write(page)
print('photo-update/index.html', len(page) // 1024, 'KB', len(PAGES), 'หน้า · คลิป', sum(x['clip'] for x in PAGES), '· รูปครบ', sum(x['need'] and x['n'] >= x['need'] for x in PAGES))
