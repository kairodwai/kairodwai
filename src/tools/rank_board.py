#!/usr/bin/env python3
"""ข้อมูลหน้า "อันดับ Google ขายรถไว" (Data artifact F5nfv1pTY4J5amqMhPw8ex) จากไฟล์ใน repo
ใช้: python3 src/tools/rank_board.py <โฟลเดอร์ปลายทาง> → ranks.json rivals.json leads.json work.json
อัปเดตทุกเสาร์หลังเก็บอันดับ: แก้ work.json/leads.json ใน src/ops/board/ แล้วรัน แล้วอัปโหลดไฟล์ใหม่ (asset) + แก้ datasets/<id>.source.url + updated.at"""
import json, glob, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
fs = sorted(glob.glob(R + '/src/ops/competitors/serp-*.json')); W = [1, .6, .45, .35, .28, .22, .18, .15, .12]
NAME = {'car2gold.com': 'car2gold', 'xn--42cg9a5b4h6d.com': 'คุณพ้ง', 'taladrod.com': 'ตลาดรถ', 'justcar.co.th': 'justcar', 'goodcarrodzing.com': 'goodcarrodzing', '154car.com': '154car', 'thailovercars.com': 'thailovercars', 'carsbuya': 'เพจ carsbuya', 'kairodwai.com': 'ขายรถไว (เรา)', 'ktc.co.th': 'KTC', 'xn--12cqe8brb6dcu0fxbi5e9ildg.com': 'รับซื้อรถมือสอง (เว็บจังหวัด)'}
def who(u):
    l = u.lower(); h = l.split('/')[0].replace('www.', '')
    if h == 'facebook.com':
        if 'carsbuya' in l: return 'เพจ carsbuya'
        if 'justcar' in l: return 'justcar'
        if 'kairodwai' in l: return 'ขายรถไว (เรา)'
        return 'กลุ่ม Facebook' if '/groups/' in l else 'เพจ Facebook ในพื้นที่'
    return NAME.get(h, h)
def rank(o): return next((i + 1 for i, u in enumerate(o) if 'kairodwai.com' in u.lower()), None)
PROV = 'กรุงเทพ ชลบุรี พัทยา ระยอง สระบุรี โคราช ขอนแก่น อุบล เชียงใหม่ เชียงราย พิษณุโลก อยุธยา ลพบุรี จันทบุรี อุดรธานี บุรีรัมย์ ประจวบคีรีขันธ์'.split()
now = json.load(open(fs[-1])); prev = json.load(open(fs[-2]))['queries'] if len(fs) > 1 else {}
rows = []
for q, v in now['queries'].items():
    last = q.split()[-1]; g = 'จังหวัด' if last in PROV else 'ยี่ห้อ' if last.isascii() else 'คำใหญ่'
    rows.append({'kw': q, 'short': last if g != 'คำใหญ่' else q, 'group': g, 'rank': rank(v['organic']), 'prev': rank(prev[q]['organic']) if q in prev else None, 'leader': who(v['organic'][0]) if v['organic'] else '', 'date': now['date']})
# อันดับรอบใหม่ที่เก็บแค่ของเรา (rank-*.json) ทับอันดับ ถ้าใหม่กว่า serp · คำที่ไม่ได้เช็กรอบนั้นคงวันเดิม
rk = sorted(glob.glob(R + '/src/ops/competitors/rank-*.json'))
if rk:
    k = json.load(open(rk[-1]))
    if k['date'] > now['date']:
        for r in rows:
            if r['kw'] in k['ranks']: r['prev'], r['rank'], r['date'] = r['rank'], k['ranks'][r['kw']] or None, k['date']
rows.sort(key=lambda r: (r['rank'] or 99, r['short']))
sc = {}
for v in now['queries'].values():
    seen = set()
    for i, u in enumerate(v['organic'][:9]):
        n = who(u)
        if n in seen or n in ('กลุ่ม Facebook', 'เพจ Facebook ในพื้นที่'): continue
        seen.add(n); s = sc.setdefault(n, [0, 0]); s[0] += W[i]; s[1] += 1
riv = [{'place': i + 1, 'name': n, 'score': round(s[0], 2), 'words': s[1]} for i, (n, s) in enumerate(sorted(sc.items(), key=lambda x: -x[1][0])[:12])]
B = R + '/src/ops/board/'
for n, d in (('ranks', rows), ('rivals', riv), ('leads', json.load(open(B + 'leads.json'))), ('work', json.load(open(B + 'work.json')))):
    json.dump(d, open(f'{out}/{n}.json', 'w'), ensure_ascii=False, indent=0)
print(len(rows), 'คำ · หน้าแรก', sum(1 for r in rows if r['rank']), '\n', riv)
