"""ชื่อไฟล์รูปที่อ่านออก (ติ๊ดสั่งเช็กครบ 27 ธ.ค. 2569): /img/<รหัส 32 ตัว>.webp → /img/mazda-2-rayong.webp
Google: ใช้ชื่อไฟล์สั้นและบอกว่าเป็นรูปอะไร (developers.google.com/search/docs/appearance/google-images)
- ต้นทางยังเป็น <รหัส>.jpg เหมือนเดิม ทีมส่งรูปใหม่ = ได้ชื่อเองตอน build · ชื่อที่ตั้งแล้วเก็บใน data/img_names.json ห้ามเปลี่ยน (URL รูปต้องนิ่ง)
- ไฟล์ชื่อเดิมไม่ลบ ลิงก์เก่าที่ Google เก็บไว้ยังเปิดได้"""
import glob, json, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(HERE, 'data', 'img_names.json')
PROV = {'กรุงเทพฯ': 'bangkok', 'กำแพงเพชร': 'kamphaeng-phet', 'ขอนแก่น': 'khon-kaen', 'จันทบุรี': 'chanthaburi', 'ชลบุรี': 'chonburi', 'นครราชสีมา': 'korat',
        'ปทุมธานี': 'pathum-thani', 'ประจวบคีรีขันธ์': 'prachuap', 'พัทลุง': 'phatthalung', 'พิษณุโลก': 'phitsanulok', 'มุกดาหาร': 'mukdahan', 'ระนอง': 'ranong',
        'ระยอง': 'rayong', 'ลพบุรี': 'lopburi', 'ลำปาง': 'lampang', 'สมุทรปราการ': 'samut-prakan', 'สมุทรสาคร': 'samut-sakhon', 'สระแก้ว': 'sa-kaeo',
        'อ่างทอง': 'ang-thong', 'เชียงราย': 'chiang-rai', 'เชียงใหม่': 'chiang-mai'}
FIXED = {'0ca6a9d72efe9fec0e27e099e4853686': 'take-car-photos-with-phone', '5bb629183ee18eb7e71eb60d0e645224': 'car-engine-inspection-at-home',
         '53ef84de59f2b2f0db7e133de60909da': 'agree-car-price-handshake', '79224caabf517f041e290c29debb09fa': 'car-handover-cash-paid',
         'c31350f083b905592e2205942503c19e': 'send-car-photos-by-chat', '2fe13b3e8dcdf05aba9a586f9a8414ef': 'car-body-inspection-at-home',
         '9f59bf8814017f872e949efe78ff042b': 'bank-transfer-car-sale'}
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def names():
    db = json.load(open(DB, encoding='utf-8')) if os.path.exists(DB) else {}
    used = set(db.values())
    for h, n in FIXED.items():
        if h not in db: db[h] = n; used.add(n)
    for c in json.load(open(os.path.join(HERE, 'data', 'portfolio.json'), encoding='utf-8')):
        if c['img'] in db: continue
        p = PROV.get(c['prov']) or slug(c.get('pslug') or '')   # จังหวัดใหม่ที่ยังไม่มีใน PROV = ใช้แค่ชื่อรุ่น
        base = slug(c['model'] + ' ' + p); n = base; i = 2
        while n in used: n = f'{base}-{i}'; i += 1
        db[c['img']] = n; used.add(n)
    open(DB, 'w', encoding='utf-8').write(json.dumps(db, ensure_ascii=False, indent=0) + '\n')
    return db


def apply(out):
    db = names(); img = os.path.join(out, 'img'); pat = re.compile(r'/img/(' + '|'.join(db) + r')((?:-800|-1200)?\.webp)')
    for h, n in db.items():
        for suf in ('.webp', '-800.webp', '-1200.webp'):
            a, b = os.path.join(img, h + suf), os.path.join(img, n + suf)
            if os.path.exists(a) and not os.path.exists(b): shutil.copy(a, b)
    files = [f for f in glob.glob(os.path.join(out, '**', 'index.html'), recursive=True) if '/src/' not in f[len(out):]] + [os.path.join(out, 'sitemap.xml')]
    for f in files:
        s = open(f, encoding='utf-8').read(); t = pat.sub(lambda m: '/img/' + db[m[1]] + m[2], s)
        if t != s: open(f, 'w', encoding='utf-8').write(t)
