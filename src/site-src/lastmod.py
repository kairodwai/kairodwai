"""วันที่แก้จริงของแต่ละหน้า (SEO 23 ธ.ค. 69) สำหรับ sitemap lastmod.
เดิมใช้วัน commit ของไฟล์ต้นทางที่ทุกหน้าใช้ร่วมกัน (brands.py, guides.py ...) → แก้หน้าเดียว ทุกหน้าได้วันใหม่หมด ซึ่งไม่จริง
ตอนนี้: ลายนิ้วมือของข้อความที่คนเห็นบนหน้า (ไม่นับ footer) เก็บใน lastmod.json — ข้อความเปลี่ยน = วันใหม่ ไม่เปลี่ยน = วันเดิม
เริ่มใหม่จากประวัติ git: python3 src/site-src/lastmod.py --seed"""
import datetime, hashlib, html as H, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); FILE = os.path.join(HERE, 'lastmod.json')


def fp(page):
    b = page[page.find('<body'):]
    i = b.rfind('<footer')
    if i > 0: b = b[:i]
    b = re.sub(r'<nav aria-label="บทความที่เกี่ยวข้อง".*?</nav>', ' ', b, flags=re.S)   # ลิงก์ "อ่านต่อ" ไม่ใช่เนื้อหา เพิ่มลิงก์ไม่ถือว่าอัปเดตหน้า
    b = re.sub(r'<(script|style|svg|noscript|template)\b.*?</\1>', ' ', b, flags=re.S)
    return hashlib.sha1(re.sub(r'\s+', '', H.unescape(re.sub(r'<[^>]+>', '', b))).encode()).hexdigest()[:16]


def load():
    try: return json.load(open(FILE, encoding='utf-8'))
    except OSError: return {}


def save(d): open(FILE, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=0, sort_keys=True) + '\n')


def date_of(db, path, page):
    h = fp(page); e = db.get(path)
    if not e or e[0] != h:
        db[path] = e = [h, (datetime.datetime.utcnow() + datetime.timedelta(hours=7)).strftime('%Y-%m-%d')]
    return e[1]


def seed():
    git = lambda *a: subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True).stdout
    db = {}
    for loc in re.findall(r'<url><loc>https://[^/]+(/[^<]*)</loc>', open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()):
        f = (loc.strip('/') + '/index.html').lstrip('/')
        now = fp(open(os.path.join(ROOT, f), encoding='utf-8').read()); day = None
        for line in git('log', '--format=%h %cs', '--', f).splitlines():
            c, d = line.split()
            if fp(git('show', f'{c}:{f}')) != now: break
            day = d
        db[loc] = [now, day or datetime.date.today().isoformat()]
    save(db); return db


if __name__ == '__main__' and '--seed' in sys.argv:
    import collections
    print(sorted(collections.Counter(v[1] for v in seed().values()).items()))
