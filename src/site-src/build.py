#!/usr/bin/env python3
"""สร้างเว็บ kairodwai.com จากไฟล์ดีไซน์ .dc.html"""
import html, json, os, re, shutil, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))        # <repo>/src/site-src
SRC = os.path.dirname(HERE)                               # <repo>/src
ROOT = os.path.dirname(SRC)                               # <repo> = GitHub Pages root
DESIGN = os.path.join(SRC, 'design')                      # design/project/*.dc.html (+ optional *.jpg)
OUT = os.environ.get('KR_OUT') or ROOT                    # build in place; KR_OUT=/tmp/x for a dry run
DOMAIN = 'https://kairodwai.com'

PAGES = {
    'Main':      ('/',            'รับซื้อรถมือสอง ถึงหน้าบ้าน ให้ราคาไว | ขายรถไว',
                  'ขายรถไว รับซื้อรถยนต์มือสองถึงหน้าบ้านคุณ กรอกข้อมูลรถ ส่งรูป ได้ราคาไว จ่ายเงินทันทีใน 1 ชั่วโมง รถติดไฟแนนซ์ก็ขายได้'),
    'Brand':     ('/toyota/',     'รับซื้อรถ Toyota มือสอง ให้ราคาสูง | ขายรถไว',
                  'รับซื้อรถ Toyota มือสองทุกรุ่น Yaris, Vios, Altis, Camry, Fortuner ถึงหน้าบ้าน ประเมินราคาไว จ่ายเงินทันที'),
    'Portfolio': ('/portfolio/',  'ผลงานรับซื้อรถ รูปจริง 48 คัน จากทีมไปรับถึงบ้าน | ขายรถไว',
                  'รถที่ขายรถไวไปรับซื้อถึงบ้านจริง 48 คันใน 21 จังหวัด ทั้ง Benz BMW Honda Toyota Mazda ถ่ายตอนส่งมอบ เบลอป้ายทะเบียนและหน้าลูกค้า ไม่ใช้รูปสต็อก'),
    'Price':     ('/check-price/', 'ประเมินราคารถ ออนไลน์ฟรี เช็คราคารถมือสองใน 5 นาที | ขายรถไว',
                  'ประเมินราคารถยนต์มือสองออนไลน์ฟรี กรอกรุ่น ปี ไมล์ ส่งรูป 5 มุม ทีมรับซื้อเช็คราคาจากสภาพรถคุณจริง แจ้งราคาภายใน 5 นาที พร้อมวิธีเช็คราคาเองให้แม่น'),
    'Finance':   ('/finance/',    'ขายรถติดไฟแนนซ์ ขายดาวน์ ปิดยอดก่อนกำหนด ทำยังไง | ขายรถไว',
                  'ขายรถที่ยังผ่อนไม่หมดให้ถูกกฎหมาย ขายดาวน์กับขายแบบปิดยอดต่างกันยังไง ปิดไฟแนนซ์ก่อนกำหนดได้ส่วนลดดอกเบี้ยเท่าไหร่ตามประกาศ สคบ. และได้เงินส่วนต่างเท่าไหร่'),
    'Docs':      ('/documents/',  'โอนรถมือสอง ใช้เอกสารอะไร ค่าธรรมเนียมเท่าไหร่ | ขายรถไว',
                  'เอกสารขายรถและโอนรถมือสอง: โอนต่อหน้านายทะเบียนกับโอนลอยต่างกันยังไง เอกสารที่ขนส่งใช้ ขั้นตอน ค่าธรรมเนียมโอน และต้องแจ้งภายใน 15 วัน'),
    'Privacy':   ('/privacy/',    'นโยบายความเป็นส่วนตัว | ขายรถไว',
                  'นโยบายความเป็นส่วนตัวของขายรถไว เราเก็บข้อมูลอะไร ใช้ทำอะไร เก็บนานแค่ไหน และคุณขอดูหรือขอลบข้อมูลของตัวเองได้อย่างไร'),
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import provinces, brands, guides, intl
import videos
PAGES.update(brands.pages())      # หน้ายี่ห้อ (Brand = Toyota, Brand@<slug> = ยี่ห้ออื่น)
PAGES.update(provinces.pages())
PAGES.update(guides.pages())     # บทความคู่มือ /guide/<slug>/ (สร้างจาก Docs)   # หน้าจังหวัด (Province = เชียงใหม่, Province@<slug> = จังหวัดอื่น)
LINKS = {'Mobile.dc.html': '/', 'Main.dc.html': '/'}
LINKS.update({k + '.dc.html': v[0] for k, v in PAGES.items() if '@' not in k})
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
ATTR_RE = re.compile(r'''\s([^\s=/>"']+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s>]+))?''')
WHOLE = re.compile(r'^\s*\{\{\s*([^}]*?)\s*\}\}\s*$')


HIDDEN = set()   # หน้าที่ยังไม่มีข้อมูลจริง: noindex + ไม่อยู่ใน sitemap (Portfolio เปิดแล้ว 7 พ.ย. 69 — รูปจริง 30 คัน)
ROBOTS_NOINDEX = '\n<meta name="robots" content="noindex">'
PLACEHOLDER = re.compile(r'\[[^\]{}"<>0-9,\'\[]*[\u0e00-\u0e7f][^\]{}"<>]{0,60}\]')   # ข้อความในวงเล็บเหลี่ยมภาษาไทย = placeholder ที่ยังไม่ได้ใส่ข้อมูลจริง

# Google Ads (บัญชี ขายรถไว · kairodwai 861-119-9182): โหลด tag ทุกหน้า (/, /go, /line/) — gclid จากแอดถูกเก็บเป็นคุกกี้ในเบราว์เซอร์ไลน์ตอนเปิดหน้าแรก แล้ว /line/ ยิง conversion "ส่งรูปครบ" ตอนรูปครบ
AW_ID = 'AW-11123976879'
AW_PHOTOS_DONE = AW_ID + '/I3aICJOklrEdEK_Vqbgp'   # conversion "ส่งรูปครบ (photos complete)" — primary, Submit lead form, 1,666 บาท/ครั้ง, นับครั้งเดียวต่อคลิก
AW_LEAD = AW_ID + '/_mboCLiA4LMdEK_Vqbgp'   # conversion "ส่งฟอร์มให้เบอร์ (lead)" — primary, 500 บาท, นับครั้งเดียว (7 พ.ย. 69: Google เคยนับแค่ตอนรูปครบ เลยเห็นลีดแค่ 2 จาก 8 → นับตั้งแต่กรอกฟอร์ม)
META_PIXEL = '4292793881011346'   # Meta Pixel "ขายรถไว เว็บ" (บัญชีธุรกิจ ขายรถไว)
META_PX = ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
           f"window.KR_PX='{META_PIXEL}';fbq('init','{META_PIXEL}');fbq('track','PageView');</script>")
GTAG = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={AW_ID}"></script>'
        f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{AW_ID}',{{allow_enhanced_conversions:true}});window.KR_AW='{AW_PHOTOS_DONE}';window.KR_AW_LEAD='{AW_LEAD}';</script>"
        + META_PX)

# หน้าเนื้อหา (ไม่ใช่ /line/ /go/): โหลด gtag + Meta Pixel หลังคนเริ่มใช้งานหน้า (แตะ/เลื่อน/พิมพ์) หรือครบ 5 วิหลังหน้าโหลด
# คำสั่ง gtag()/fbq() ที่เรียกก่อนหน้านั้นเข้าคิวไว้ ส่งครบเมื่อสคริปต์โหลด (SEO/ความเร็ว 28 พ.ย. 69: PageSpeed มือถือ 85 เพราะ gtag+fbevents บล็อก 250ms)
GTAG_LAZY = ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());"
             f"gtag('config','{AW_ID}',{{allow_enhanced_conversions:true}});window.KR_AW='{AW_PHOTOS_DONE}';window.KR_AW_LEAD='{AW_LEAD}';"
             "!function(f,b){if(f.fbq)return;var n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[]}(window,document);"
             f"window.KR_PX='{META_PIXEL}';fbq('init','{META_PIXEL}');fbq('track','PageView');"
             "(function(){var done=0;function go(){if(done)return;done=1;['scroll','touchstart','pointerdown','keydown'].forEach(function(e){removeEventListener(e,go,true)});"
             f"[\"https://www.googletagmanager.com/gtag/js?id={AW_ID}\",'https://connect.facebook.net/en_US/fbevents.js'].forEach(function(u){{var t=document.createElement('script');t.async=1;t.src=u;document.head.appendChild(t)}})}}"
             "['scroll','touchstart','pointerdown','keydown'].forEach(function(e){addEventListener(e,go,{capture:true,passive:true})});"
             "addEventListener('load',function(){setTimeout(go,5000)})})();</script>")

IMG_MAP = json.load(open(os.path.join(HERE, 'img_map.json'))) if os.path.exists(os.path.join(HERE, 'img_map.json')) else {}

# รูปประกอบหน้าเว็บ: jpg ต้นฉบับอยู่ <repo>/img → build ทำ .webp (เบากว่า ~3 เท่า ภาพเท่าเดิม) + ตัวย่อ 800px สำหรับมือถือ แล้วใส่ srcset/lazy ให้ทุก <img>
IMG_SIZES = {}
HERO_PRELOAD = ''                                         # <link preload> ของรูป hero หน้าปัจจุบัน (ตั้งใน img_attrs, ใช้ใน page_html)                                            # hash → ความกว้างต้นฉบับ (เติมตอน make_webp)
def make_webp():
    try: from PIL import Image
    except ImportError: print('no PIL: skip webp'); return
    d = os.path.join(OUT, 'img'); src_d = os.path.join(ROOT, 'img')
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(src_d):
        if not re.match(r'^[0-9a-f]{32}\.jpg$', f): continue
        h = f[:-4]; im = Image.open(os.path.join(src_d, f)).convert('RGB'); IMG_SIZES[h] = im.width
        full = os.path.join(d, h + '.webp'); small = os.path.join(d, h + '-800.webp')
        if not os.path.exists(full): im.save(full, 'WEBP', quality=78, method=6)
        if im.width > 800 and not os.path.exists(small):
            s = im.copy(); s.thumbnail((800, 800 * im.height // im.width)); s.save(small, 'WEBP', quality=76, method=6)
        mid = os.path.join(d, h + '-1200.webp')                                 # จอมือถือ 3x เลือกตัวนี้ (คมพอ ไม่ต้องโหลด 1600)
        if im.width > 1200 and not os.path.exists(mid):
            s = im.copy(); s.thumbnail((1200, 1200 * im.height // im.width)); s.save(mid, 'WEBP', quality=76, method=6)
        elif im.width <= 800: IMG_SIZES[h] = -im.width                   # ติดลบ = ไม่มีตัวย่อ

def img_attrs(attrs):
    cls = next((a.get('v', '') for a in attrs if a['n'] == 'class'), '')
    for a in attrs:
        if a['n'] == 'src' and 'v' in a:
            m = re.match(r'^/img/([0-9a-f]{32})\.jpg$', a['v'])
            if m and m.group(1) in IMG_SIZES:
                h, w = m.group(1), IMG_SIZES[m.group(1)]
                a['v'] = '/img/' + h + '.webp'
                if w > 800:
                    ss = '/img/%s-800.webp 800w, ' % h + ('/img/%s-1200.webp 1200w, ' % h if w > 1200 else '') + '/img/%s.webp %dw' % (h, w)
                    attrs.append({'n': 'srcset', 'v': ss})
                    attrs.append({'n': 'sizes', 'v': '(max-width: 760px) 100vw, 600px'})
    src = next((a.get('v', '') for a in attrs if a['n'] == 'src'), '')
    attrs.append({'n': 'decoding', 'v': 'async'})
    if 'hero' in cls:
        # รูป hero ซ่อนบนมือถือ (<720px) → lazy = มือถือไม่โหลดเลย (เดิมโหลด 53KB ความสำคัญสูง แย่งแบนด์วิดท์กับฟอนต์/ตัวหนังสือจอแรก)
        # จอคอม (โชว์รูป) ได้ preload ใน <head> แทน (HERO_PRELOAD, media min-width:720px) → ยังโหลดเร็วเหมือนเดิม
        global HERO_PRELOAD
        ss = next((a['v'] for a in attrs if a['n'] == 'srcset'), '')
        HERO_PRELOAD = ('<link rel="preload" as="image" fetchpriority="high" media="(min-width: 720px)" '
                        + (f'imagesrcset="{ss}" imagesizes="(max-width: 760px) 100vw, 600px" ' if ss else '') + f'href="{src}">')
        attrs.append({'n': 'loading', 'v': 'lazy'})
    elif 'logo' not in src: attrs.append({'n': 'loading', 'v': 'lazy'})  # รูปอื่นโหลดเมื่อเลื่อนถึง (โลโก้บนหัวไม่ lazy)


def fix_val(v):
    v = LINKS.get(v, v)
    def img(m):
        d = IMG_MAP.get(m.group(1))
        return 'https://lh3.googleusercontent.com/d/' + d + '=w1200' if d else '/img/' + m.group(1) + '.jpg'
    v = re.sub(r'/_blob/([0-9a-f]{32})', img, v)
    return v


class Compiler(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {'kids': []}
        self.stack = [self.root]

    def _node(self, tag):
        raw = self.get_starttag_text()
        names = [m.group(1) for m in ATTR_RE.finditer(raw[len(tag) + 1:])]
        vals = [m.group(2) for m in ATTR_RE.finditer(raw[len(tag) + 1:])]
        attrs = []
        ttype = ''
        for n, v in zip(names, vals):
            if v is None: v = ''
            elif v[0] in '"\'': v = v[1:-1]
            v = html.unescape(v)
            if n.lower() == 'type': ttype = v
        text_input = tag == 'textarea' or (tag == 'input' and not re.match(r'^(checkbox|radio|file|submit|button)$', ttype, re.I))
        for n, v in zip(names, vals):
            if v is None: v = ''
            elif v[0] in '"\'': v = v[1:-1]
            v = fix_val(html.unescape(v))
            if n.startswith('hint-'): continue
            if n == 'onChange' and text_input: n = 'onInput'
            m = WHOLE.match(v)
            if m: attrs.append({'n': n, 'p': m.group(1)})
            elif '{{' in v: attrs.append({'n': n, 's': v})
            else: attrs.append({'n': n, 'v': v})
        if tag == 'sc-if':
            p = next((a.get('p') or a.get('v') for a in attrs if a['n'] == 'value'), 'false')
            return {'k': 'if', 'p': p, 'kids': []}
        if tag == 'sc-for':
            p = next((a.get('p') or a.get('v') for a in attrs if a['n'] == 'list'), '')
            a_ = next((a.get('v') for a in attrs if a['n'] == 'as'), 'item')
            return {'k': 'for', 'p': p, 'as': a_, 'kids': []}
        if tag == 'img': img_attrs(attrs)
        return {'k': 'e', 'tag': tag, 'attrs': attrs, 'kids': []}

    def handle_starttag(self, tag, attrs):
        n = self._node(tag)
        self.stack[-1]['kids'].append(n)
        if tag not in VOID: self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1]['kids'].append(self._node(tag))

    def handle_endtag(self, tag):
        if tag in VOID: return
        for i in range(len(self.stack) - 1, 0, -1):
            n = self.stack[i]
            if n.get('tag') == tag or (n['k'] == 'if' and tag == 'sc-if') or (n['k'] == 'for' and tag == 'sc-for'):
                del self.stack[i:]
                return

    def handle_data(self, data):
        k = self.stack[-1]['kids']
        if '{{' in data:
            parts, last = [], 0
            for m in re.finditer(r'\{\{\s*([^}]*?)\s*\}\}', data):
                if m.start() > last: parts.append(data[last:m.start()])
                parts.append({'p': m.group(1)})
                last = m.end()
            if last < len(data): parts.append(data[last:])
            k.append({'k': 'x', 'parts': parts})
        else:
            k.append({'k': 't', 'v': data})


def strip_ws(n):
    """ตัดช่องว่างระหว่างแท็กที่เป็นแค่ขึ้นบรรทัด (ไม่กระทบหน้าตา) ให้ไฟล์เล็กลง"""
    if 'kids' not in n: return
    out = []
    for c in n['kids']:
        if c['k'] == 't' and c['v'].strip() == '' and '\n' in c['v']:
            continue
        strip_ws(c); out.append(c)
    n['kids'] = out


def split_page(path):
    s = open(path, encoding='utf-8').read()
    helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
    body = re.search(r'</helmet>(.*?)</x-dc>', s, re.S).group(1)
    logic = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)
    return helmet, body, logic


def js_safe(t):
    return t.replace('</', '<\\/')


# แผ่นเงื่อนไขเมื่อกดปุ่มไลน์: bottom sheet บนมือถือ, กล่องกลางจอบนคอม (เด้งทันทีที่กด ให้รู้ว่ามาจากปุ่มนั้น)
LIFF_WEB_ID = '2012318037-06TwYIml'   # LIFF app "kairodwai-web" (LINE Login channel 2012318037, endpoint https://kairodwai.com/) — ว่าง = ยังไม่เปิดโหมดเปิดในไลน์
SHEET_CSS = ('.kr-ov{position:fixed;inset:0;background:rgba(20,20,20,.55);z-index:9990;animation:krFade .2s}'
    '.kr-sheet{position:fixed;left:0;right:0;bottom:0;z-index:9991;background:#FFFFFF;color:#141414;border-radius:24px 24px 0 0;'
    'padding:12px 24px calc(24px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:16px;max-width:560px;margin:0 auto;'
    'box-sizing:border-box;animation:krUp .25s ease-out}'
    '.kr-grab{width:40px;height:4px;border-radius:2px;background:#DEDBD3;align-self:center;margin-bottom:4px}'
    '@media(min-width:720px){.kr-sheet{bottom:auto;top:50%;left:50%;right:auto;transform:translate(-50%,-50%);border-radius:24px;'
    'padding:32px;width:min(480px,calc(100% - 48px));animation:krPop .2s ease-out}.kr-grab{display:none}}'
    '@keyframes krUp{from{transform:translateY(32px);opacity:0}to{transform:none;opacity:1}}'
    '@keyframes krPop{from{transform:translate(-50%,-50%) scale(.96);opacity:0}to{transform:translate(-50%,-50%);opacity:1}}'
    '@keyframes krFade{from{opacity:0}}'
    '@media(prefers-reduced-motion:reduce){.kr-ov,.kr-sheet{animation:none}}'
    '.kr-ask>div{max-width:760px;margin:0 auto;padding:56px 20px;display:flex;flex-direction:column;gap:16px}'
    ".kr-ask h2{margin:0;font-family:'Kanit',sans-serif;font-weight:600;font-size:clamp(26px,3.5vw,32px);line-height:1.3;text-align:center}"
    '.kr-ask p{margin:0;font-size:16px;line-height:1.6;color:#3D3B37}.kr-ask h2+p{text-align:center}'
    '.kr-ask ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:12px}'
    '.kr-ask li,.kr-ask-us{background:#FFFFFF;border:1px solid #DEDBD3;border-radius:16px;padding:16px 20px;display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center}'
    '.kr-ask li>div:first-child{flex:1 1 300px}.kr-ask strong{font-weight:600;font-size:17px;line-height:1.5}'
    '.kr-ask-b{display:flex;gap:8px;flex:0 1 220px}.kr-ask-b button{flex:1 1 0;height:44px;padding:0 12px;border:1px solid #141414;border-radius:22px;background:#FFFFFF;color:#141414;font:500 16px "Noto Sans Thai",sans-serif;white-space:nowrap;cursor:pointer}'
    '.kr-ask-b button[aria-pressed=true]{background:#141414;color:#FFFFFF}'
    '#kr-ask-r{font-weight:600;color:#141414;text-align:center}.kr-ask-us{flex-direction:column;align-items:flex-start;gap:4px}'
    '.kr-bar{display:none}@media(max-width:719px){html:not(.via-liff) .kr-bar{position:fixed;left:0;right:0;bottom:0;z-index:900;display:flex;gap:10px;box-sizing:border-box;'
    'padding:10px 20px calc(10px + env(safe-area-inset-bottom,0px));background:#FFFFFF;border-top:1px solid #DEDBD3;transform:translateY(100%);visibility:hidden;transition:transform .2s,visibility .2s}'
    'html.kr-bar-on:not(.via-liff) .kr-bar{transform:none;visibility:visible}}'
    ".kr-bar button,.kr-bar a{height:48px;box-sizing:border-box;border-radius:24px;display:flex;align-items:center;justify-content:center;gap:8px;font:500 17px 'Kanit',sans-serif;white-space:nowrap;cursor:pointer}"
    '.kr-bar button{flex:1 1 0;border:0;background:#06C755;color:#0B1A10}.kr-bar a{flex:0 0 96px;border:1px solid #141414;color:#141414;text-decoration:none}'
    '@media(prefers-reduced-motion:reduce){.kr-bar{transition:none!important}}'
    '.via-liff .kr-line{display:none!important}')   # เปิดในไลน์ (LIFF): เป็นเพื่อนกันแล้ว ไม่ต้องมีปุ่มแอดไลน์


# ฟอนต์โฮสต์เอง (7 พ.ย. 69): ไฟล์ woff2 จาก @fontsource (= ไฟล์เดียวกับ Google Fonts แยก subset ไทย/ละติน) อยู่ที่ /assets/fonts/ —
# ไม่ต้องรอ CSS จาก fonts.googleapis.com ก่อนค่อยโหลดฟอนต์ (ประหยัด 1 รอบ DNS+TLS บนมือถือ) + preload ตัวที่ใช้บนจอแรก (Kanit 600 หัวข้อ, Noto Sans Thai 400 เนื้อหา)
TH_RANGE = 'U+02D7,U+0303,U+0331,U+0E01-0E5B,U+200C-200D,U+25CC'
LA_RANGE = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
def _ff(fam, file, w, rng):
    return f"@font-face{{font-family:'{fam}';font-style:normal;font-display:swap;font-weight:{w};src:url(/assets/fonts/{file}-{w}-normal.woff2) format('woff2');unicode-range:{rng}}}"
FONT_CSS = ''.join(_ff('Kanit', 'kanit-' + s, w, r) for w in (500, 600) for s, r in (('thai', TH_RANGE), ('latin', LA_RANGE))) + \
           ''.join(_ff('Noto Sans Thai', 'noto-sans-thai-' + s, w, r) for w in (400, 500, 600) for s, r in (('thai', TH_RANGE), ('latin', LA_RANGE)))
FONT_PRELOAD = ''.join(f'<link rel="preload" as="font" type="font/woff2" crossorigin href="/assets/fonts/{f}.woff2">'
                       for f in ('noto-sans-thai-thai-400-normal', 'kanit-thai-600-normal'))


def page_html(name, helmet, tree, logic, prerender='', ld=''):
    path, title, desc = PAGES[name]
    url = DOMAIN + path
    helmet = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">\s*', '', helmet)
    helmet, nf = re.subn(r'<link rel="stylesheet" href="https://fonts.googleapis.com/css2[^>]*>\s*', '', helmet)
    assert nf == 1, (name, 'google fonts link')
    return f'''<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="facebook-domain-verification" content="6qio2m0h19tu6rmc24q9r7ozlmnm6x" />
<meta name="business-profile-verification" content="vnyRcujTUWAWew7k1qZR5Nlzzqa1XI1u-dqKArTA4N8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">{ROBOTS_NOINDEX if name in HIDDEN else ''}{chr(10) + intl.alternates().strip() if name == 'Main' else ''}
<meta property="og:type" content="{'article' if name.startswith('Docs@') and guides.BY[name[5:]].get('article', True) else 'website'}">
<meta property="og:site_name" content="ขายรถไว">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/img/{og_img(name)}">
<meta property="og:image:alt" content="{html.escape(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F5F4F0">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
{FONT_PRELOAD}{HERO_PRELOAD}
{helmet.strip()}
<style>{FONT_CSS}{SHEET_CSS}</style>
{ld}{GTAG_LAZY}
<script>window.KR_LIFF_ID='{LIFF_WEB_ID}';</script>
<script src="/assets/preact.min.js" defer></script>
<script src="/assets/site.js" defer></script>
<script src="/assets/dc.js" defer></script>
</head>
<body>
<div id="root">{prerender}</div>
<script type="application/json" id="dc-tpl">{js_safe(json.dumps(tree, ensure_ascii=False, separators=(',', ':')))}</script>
<script type="text/x-dc" id="dc-logic">{js_safe(logic)}</script>
</body>
</html>
'''


CRUMB = {'Portfolio': 'ผลงานรับซื้อ', 'Price': 'ประเมินราคารถมือสอง', 'Brand': 'รับซื้อรถ Toyota', 'Finance': 'ขายรถติดไฟแนนซ์', 'Docs': 'เอกสารขายรถ · โอนรถ', 'Privacy': 'นโยบายความเป็นส่วนตัว'}


def json_ld(name, pre_html):
    """structured data (Google + AI อ่านว่าเราเป็นใคร ทำอะไร): Organization, WebSite, Service, FAQPage (จากคำถามในหน้า), BreadcrumbList
    ไม่ใส่ชื่อบริษัท/ที่อยู่ (Moss 5 พ.ย. 69 ไม่เอา) · FAQ อ่านจากหน้าที่ prerender แล้ว = ตรงกับที่คนเห็นเป๊ะ (กฎ Google: schema ต้องตรงกับเนื้อหาบนหน้า)"""
    path, title, desc = PAGES[name]
    url = DOMAIN + path
    org = {'@type': 'Organization', '@id': DOMAIN + '/#org', 'name': 'ขายรถไว', 'alternateName': 'Kairodwai', 'url': DOMAIN + '/',
           'logo': DOMAIN + '/icon-512.png', 'areaServed': {'@type': 'Country', 'name': 'Thailand'},
           'telephone': '+66914922662', 'contactPoint': {'@type': 'ContactPoint', 'telephone': '+66914922662', 'contactType': 'customer service', 'areaServed': 'TH', 'availableLanguage': ['th', 'en', 'zh']}, 'sameAs': ['https://www.facebook.com/Kairodwai', 'https://line.me/R/ti/p/@kairodwai', 'https://www.instagram.com/kairodwai/', 'https://www.youtube.com/@kairodwai', 'https://www.tiktok.com/@kairodwai']}   # โปรไฟล์ทางการของแบรนด์ (Google/AI เชื่อมว่าเป็นธุรกิจเดียวกัน)
    g = [org, {'@type': 'WebSite', '@id': DOMAIN + '/#site', 'url': DOMAIN + '/', 'name': 'ขายรถไว', 'inLanguage': 'th', 'publisher': {'@id': DOMAIN + '/#org'}},
         {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'th', 'isPartOf': {'@id': DOMAIN + '/#site'}}]
    base = name.split('@')[0]
    if base in ('Main', 'Price', 'Brand', 'Province', 'Finance'):
        svc = {'@type': 'Service', '@id': url + '#service', 'serviceType': 'รับซื้อรถยนต์มือสอง', 'name': title.split(' | ')[0], 'description': desc,
               'provider': {'@id': DOMAIN + '/#org'}, 'areaServed': {'@type': 'Country', 'name': 'Thailand'}, 'url': url}
        if base == 'Province':
            pd = provinces.BY[path.strip('/')]
            svc['areaServed'] = {'@type': 'AdministrativeArea', 'name': pd['prov']}
        g.append(svc)
    vk = videos.own(path)
    if vk:   # คลิปที่อยู่บนหน้าจริง
        v, f = videos.REG[vk], DOMAIN + videos.src(vk)
        g.append({'@type': 'VideoObject', '@id': url + '#video', 'name': v['name'], 'description': v['p'], 'thumbnailUrl': ([f + '-wide.jpg'] if videos.wide(vk) else []) + [f + '.jpg'],
                  'uploadDate': v['date'] + 'T21:00:00+07:00', 'duration': f"PT{v['sec']}S", 'contentUrl': f + '.mp4', 'inLanguage': 'th',
                  'publisher': {'@id': DOMAIN + '/#org'}})
    qa = re.findall(r'<summary[^>]*>\s*<span>(.*?)</span>.*?</summary>\s*<p[^>]*>(.*?)</p>', pre_html or '', re.S)
    clean = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    if qa:
        g.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': clean(q), 'acceptedAnswer': {'@type': 'Answer', 'text': clean(a)}} for q, a in qa]})
    if base == 'Docs' and '@' in name and guides.BY[name.split('@')[1]].get('article', True):   # บทความ: Article schema (ผู้เขียน วันที่ ผู้เผยแพร่) — ตรงกับบรรทัด "เขียนโดย…" บนหน้า
        gd = guides.BY[name.split('@')[1]]
        g.append({'@type': 'Article', '@id': url + '#article', 'headline': title.split(' | ')[0], 'description': desc, 'inLanguage': 'th',
                  'datePublished': gd['pub'], 'dateModified': gd['mod'], 'author': {'@id': DOMAIN + '/#org'}, 'publisher': {'@id': DOMAIN + '/#org'},
                  'mainEntityOfPage': url})
    if base == 'Docs' and '@' in name:
        crumb = guides.BY[name.split('@')[1]]['crumb']
    elif base == 'Brand' and name != 'Brand':
        crumb = 'รับซื้อรถ ' + brands.BY[path.strip('/')]['name']
    else:
        crumb = CRUMB.get(name) or (('รับซื้อรถมือสอง ' + provinces.BY[path.strip('/')]['h1']) if base == 'Province' else None)
    if crumb:
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'ขายรถไว', 'item': DOMAIN + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': url}]})
    data = json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return '<script type="application/ld+json">' + data + '</script>\n'


def og_img(name):   # รูปแชร์แยกต่อหน้า (src/tools/og.js) ถ้ามี ไม่งั้นใช้รูปกลาง
    slug = PAGES[name][0].strip('/').replace('/', '-')   # ต้องตรงกับ src/tools/og.js
    return f'og/{slug}.jpg' if slug and os.path.exists(os.path.join(ROOT, 'img', 'og', slug + '.jpg')) else 'og.jpg'


def lastmod(name):   # วันที่แก้หน้าจริงล่าสุด (git) — Google ใช้ lastmod เมื่อมันตรงกับความจริงเท่านั้น
    import subprocess
    files = [os.path.join(DESIGN, 'project', name.split('@')[0] + '.dc.html'), os.path.join(HERE, 'patches.py'), os.path.join(HERE, 'provinces.py'), os.path.join(HERE, 'brands.py'), os.path.join(HERE, 'guides.py')]
    try:
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--'] + files, cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or None
    except Exception:
        return None


def main():
    pre = {}
    pre_file = os.path.join(HERE, 'prerender.json')
    if '--prerender' in sys.argv and os.path.exists(pre_file):
        pre = json.load(open(pre_file, encoding='utf-8'))
    os.makedirs(OUT, exist_ok=True)
    make_webp()
    patches = __import__('patches')
    for name in PAGES:
        base = name.split('@')[0]
        helmet, body, logic = split_page(os.path.join(DESIGN, 'project', base + '.dc.html'))
        if base == 'Province':
            body = provinces.transform(body, PAGES[name][0].strip('/'))
        if base == 'Brand':
            body = brands.transform(body, PAGES[name][0].strip('/'))
        if base == 'Docs' and '@' in name:
            body = guides.transform(body, name.split('@')[1])
        if base in ('Docs', 'Finance'):   # หน้าขายใช้สไตล์ฟอร์มของหน้าแรก
            helmet = split_page(os.path.join(DESIGN, 'project', 'Main.dc.html'))[0]
        body, logic = patches.apply(base, body, logic, name)
        body = videos.place(body, base, PAGES[name][0]).replace('%%CLIP%%', videos.inline(PAGES[name][0], base) if '%%CLIP%%' in body else '')   # ฟอร์ม → คลิป → รูปส่งมอบ (videos.py)
        global HERO_PRELOAD; HERO_PRELOAD = ''
        c = Compiler(); c.feed(body); c.close()
        strip_ws(c.root)
        d = os.path.join(OUT, PAGES[name][0].strip('/'))
        os.makedirs(d, exist_ok=True)
        out_html = page_html(name, helmet, c.root['kids'], logic, pre.get(name, ''), '' if name in HIDDEN else json_ld(name, pre.get(name, '')))
        # content gate: placeholder ภาษาไทยในวงเล็บเหลี่ยม = ข้อมูลที่ยังไม่ได้ใส่ — หน้าแรก (หน้าที่แอดพามา) ห้ามมีเลย, หน้าอื่นเตือน
        ph = sorted(set(m for m in PLACEHOLDER.findall(out_html) if not m.startswith("['")))
        if ph:
            print(('BLOCK ' if name == 'Main' else 'WARN  ') + PAGES[name][0] + ' placeholder: ' + ' '.join(ph))
            if name == 'Main': sys.exit('content gate: หน้าแรกยังมี placeholder')
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(out_html)
    # ไฟล์ประกอบ
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
    shutil.copy(os.path.join(SRC, 'vendor/preact.min.umd.js'), os.path.join(OUT, 'assets/preact.min.js'))
    shutil.copy(os.path.join(HERE, 'dc.js'), os.path.join(OUT, 'assets/dc.js'))
    shutil.copy(os.path.join(HERE, 'site.js'), os.path.join(OUT, 'assets/site.js'))
    shutil.copy(os.path.join(SRC, 'vendor/qrcode.min.js'), os.path.join(OUT, 'assets/qrcode.min.js'))
    os.makedirs(os.path.join(OUT, 'assets/fonts'), exist_ok=True)
    for f in os.listdir(os.path.join(HERE, 'fonts', 'web')): shutil.copy(os.path.join(HERE, 'fonts', 'web', f), os.path.join(OUT, 'assets/fonts', f))   # ฟอนต์โฮสต์เอง (FONT_CSS)   # QR บนหน้า /line/ (เปิดจากคอม → สแกนไปส่งรูปในไลน์) — qrcode-generator 1.4.4 MIT
    for f in os.listdir(DESIGN):  # page photos live in <repo>/img; design/*.jpg only if re-exported from Claude Design
        if f.endswith('.jpg'): shutil.copy(os.path.join(DESIGN, f), os.path.join(OUT, 'img', f))
    json.dump({k: v[0] for k, v in PAGES.items()}, open(os.path.join(HERE, 'pages.json'), 'w'), ensure_ascii=False)
    print('built', OUT)




def build_line():
    s = open(os.path.join(SRC, 'line-page/index.html'), encoding='utf-8').read()
    os.makedirs(os.path.join(OUT, 'line'), exist_ok=True)
    open(os.path.join(OUT, 'line/index.html'), 'w', encoding='utf-8').write(s.replace('__LIFF_WEB_ID__', LIFF_WEB_ID).replace('</head>', GTAG + '\n</head>', 1))


def extras():
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
    shutil.copy(os.path.join(HERE, 'og.jpg'), os.path.join(OUT, 'img/og.jpg'))
    shutil.copy(os.path.join(HERE, 'logo.png'), os.path.join(OUT, 'img/logo.png'))
    shutil.copy(os.path.join(HERE, 'logo-light.png'), os.path.join(OUT, 'img/logo-light.png'))
    shutil.copy(os.path.join(HERE, 'richmenu-wait.png'), os.path.join(OUT, 'img/richmenu-wait.png'))
    shutil.copy(os.path.join(HERE, 'richmenu-lead.png'), os.path.join(OUT, 'img/richmenu-lead.png'))
    os.makedirs(os.path.join(OUT, 'img/ico'), exist_ok=True)   # ไอคอนเส้นบนปุ่มการ์ดกลุ่มทีม (LINE flex ดึงจาก URL นี้)
    for f in os.listdir(os.path.join(HERE, 'ico')): shutil.copy(os.path.join(HERE, 'ico', f), os.path.join(OUT, 'img/ico', f))   # เมนูล่าง "รอรูปรถของคุณ | โทรหาเรา" (กรอกฟอร์มแล้ว ยังไม่ส่งรูป — setupLeadMenu)
    os.makedirs(os.path.join(OUT, 'go'), exist_ok=True)
    open(os.path.join(OUT, 'go/index.html'), 'w', encoding='utf-8').write(open(os.path.join(HERE, 'go.html'), encoding='utf-8').read().replace('__LIFF_WEB_ID__', LIFF_WEB_ID).replace('</head>', GTAG + '</head>', 1))   # ลิงก์โฆษณา kairodwai.com/go → เด้งเข้า LIFF (มือถือ) / เว็บธรรมดา (คอม)  # เมนูล่าง LINE "รอประเมินราคา" (Apps Script setupWaitMenu ดึงจาก URL นี้)
    shutil.copy(os.path.join(HERE, 'favicon.png'), os.path.join(OUT, 'favicon.png'))
    shutil.copy(os.path.join(HERE, 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))  # browsers that ask /favicon.ico by default
    shutil.copy(os.path.join(HERE, 'apple-touch-icon.png'), os.path.join(OUT, 'apple-touch-icon.png'))
    for f in ('manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'sw.js'):   # ไอคอน + service worker = ติดตั้งเป็นแอปจริง (WebAPK)
        shutil.copy(os.path.join(HERE, f), os.path.join(OUT, f))
    os.makedirs(os.path.join(OUT, 'app'), exist_ok=True)   # /app/ = หน้าลับไว้ติดตั้งแอป (noindex ไม่อยู่ใน sitemap)
    shutil.copy(os.path.join(HERE, 'app.html'), os.path.join(OUT, 'app', 'index.html'))
    open(os.path.join(OUT, 'CNAME'), 'w').write('kairodwai.com\n')
    open(os.path.join(OUT, 'googlef54c075a0606bad3.html'), 'w').write('google-site-verification: googlef54c075a0606bad3.html')   # ไฟล์ยืนยัน Google Search Console (Moss อนุมัติ 6 พ.ย. 69) ห้ามลบ
    urls = [(DOMAIN + v[0], lastmod(k)) for k, v in PAGES.items() if k not in HIDDEN]
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'  <url><loc>{u}</loc>' + (f'<lastmod>{d}</lastmod>' if d else '') + '</url>\n' for u, d in urls) + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nDisallow: /line/\nDisallow: /photo-update/\nSitemap: {DOMAIN}/sitemap.xml\n')
    # llms.txt (ข้อมูลสรุปให้ AI อ่าน · 18 ธ.ค. 2026) ใช้แต่ข้อเท็จจริงที่มีบนเว็บแล้ว
    _llms = ['# ขายรถไว (kairodwai.com)', '',
             '> ขายรถไว รับซื้อรถยนต์มือสองถึงบ้านเจ้าของรถ ในกรุงเทพฯ ปริมณฑล และหัวเมืองหลัก รับซื้อเองไม่ผ่านนายหน้า ประเมินจากรูป 5 มุมและสภาพจริง ตรวจเสร็จรับเงินทันที รถติดไฟแนนซ์ก็ขายได้ ทีมพาไปปิดยอด', '',
             '- เวลาทำการ: ทุกวัน 8:00–20:00',
             '- เกณฑ์รับซื้อ: รถปี 2016 ขึ้นไป ทั้งเก๋ง SUV และรถตู้ เลขไมล์ไม่เกิน 150,000 กม.',
             '- ไม่รับ: รถกระบะ รถบรรทุก รถแท็กซี่ รถป้ายฟ้าหรือป้ายเขียว รถจมน้ำ รถชนหนัก รถหลุดจำนำ',
             '- ติดต่อ: LINE @kairodwai หรือกรอกข้อมูลที่ https://kairodwai.com/check-price/', '',
             '## หน้าหลัก',
             '- [ประเมินราคารถมือสองฟรี](https://kairodwai.com/check-price/)',
             '- [ขายรถติดไฟแนนซ์](https://kairodwai.com/finance/)',
             '- [เอกสารขายรถ โอนรถ](https://kairodwai.com/documents/)',
             '- [รถที่รับซื้อแล้ว (รูปส่งมอบจริง)](https://kairodwai.com/portfolio/)',
             '- [เกี่ยวกับเรา วิธีประเมิน เกณฑ์รับซื้อ](https://kairodwai.com/about/)', '',
             '## Other languages',
             '- [Sell your car in Thailand (English, for foreign owners)](https://kairodwai.com/en/)',
             '- [在泰国卖车（中文）](https://kairodwai.com/zh/)', '',
             '## รับซื้อรถมือสองรายจังหวัด']
    for _h in provinces.HUBS:
        if _h['slug'] in provinces.HOLD_HUBS: continue
        _llms.append(f"- [{_h['h1'].replace('<br>',' ')}]({DOMAIN}/{_h['slug']}/)")
    _llms += ['', '## รับซื้อรถรายยี่ห้อ']
    for _b in brands.B: _llms.append(f"- [รับซื้อรถ {_b['name']} ({_b['th']}) มือสอง]({DOMAIN}/{_b['slug']}/)")
    _llms += ['', '## บทความและเครื่องคิดเลข']
    for _g in guides.G:
        if _g.get('slug') == 'mazda2': _llms.append(f"- [รับซื้อ Mazda2 มือสอง]({DOMAIN}/mazda/mazda2/)"); continue
        if _g.get('slug') == 'atto3': _llms.append(f"- [รับซื้อ BYD Atto 3 มือสอง]({DOMAIN}/byd/atto-3/)"); continue
        if _g.get('slug') == 'european': _llms.append(f"- [รับซื้อรถยุโรปมือสอง]({DOMAIN}/european-cars/)"); continue
        if _g.get('slug') == 'alphard': _llms.append(f"- [รับซื้อ Toyota Alphard และ Vellfire มือสอง]({DOMAIN}/toyota/alphard-vellfire/)"); continue
        if _g.get('path') or not _g.get('slug'): continue
        _llms.append(f"- [{re.sub('<[^>]+>', '', _g['crumb'])}]({DOMAIN}/guide/{_g['slug']}/)")
    # IndexNow key (Bing/Yandex/Naver รู้ว่าหน้าเปลี่ยน · Bing ป้อน ChatGPT search) 18 ธ.ค. 2026
    open(os.path.join(OUT, '14b0a4129aa94f2a8e95524602f54086.txt'), 'w').write('14b0a4129aa94f2a8e95524602f54086')
    # หน้าเครื่องคิดเลขแบบฝังเว็บอื่น (iframe) ลิงก์กลับหน้าเต็ม · noindex · 18 ธ.ค. 2026
    _calcjs = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site.js')).read()
    _calcjs = _calcjs[_calcjs.index('/* เครื่องคิดเลขในหน้าคู่มือ'):]
    for _e, _box, _title, _guide in [('transfer-fee', guides.TF_BOX, 'คำนวณค่าโอนรถยนต์', 'transfer-fee'), ('car-tax', guides.TAX_BOX, 'คำนวณภาษีรถยนต์ประจำปี', 'car-tax')]:
        os.makedirs(os.path.join(OUT, 'embed', _e), exist_ok=True)
        open(os.path.join(OUT, 'embed', _e, 'index.html'), 'w').write(
            '<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="{DOMAIN}/guide/{_guide}/"><title>{_title} | ขายรถไว</title>'
            '<style>body{margin:0;padding:12px;background:transparent;font-family:system-ui,-apple-system,"Noto Sans Thai",sans-serif;color:#141414}input{font:inherit}</style></head><body>'
            + _box
            + f'<p style="margin:10px 4px 0;font-size:13px;color:#6B6862">{_title} โดย <a href="{DOMAIN}/guide/{_guide}/" target="_blank" rel="noopener" style="color:#141414">ขายรถไว (kairodwai.com)</a></p>'
            + '<script>' + _calcjs + '</script></body></html>')
    open(os.path.join(OUT, 'llms.txt'), 'w').write('\n'.join(_llms) + '\n')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(
        '<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>ไม่พบหน้านี้ | ขายรถไว</title><body style="margin:0;font-family:system-ui,sans-serif;background:#F5F4F0;color:#141414;'
        'display:grid;place-items:center;min-height:100vh;text-align:center;padding:24px"><div><h1 style="font-size:24px">ไม่พบหน้านี้</h1>'
        '<p><a href="/" style="color:#141414">กลับหน้าแรก ขายรถไว</a></p></div></body></html>')


TH_MONTH = 'มกราคม กุมภาพันธ์ มีนาคม เมษายน พฤษภาคม มิถุนายน กรกฎาคม สิงหาคม กันยายน ตุลาคม พฤศจิกายน ธันวาคม'.split()


def video_row(slug, page):
    """คลิปที่อยู่บนหน้าจริง → บอก Google ใน sitemap ด้วย (ข้อความชุดเดียวกับ VideoObject)"""
    k = videos.own(slug)
    if not k or videos.src(k) + '.mp4' not in page: return ''
    v, f = videos.REG[k], videos.src(k)
    return (f'<video:video><video:thumbnail_loc>{DOMAIN}{f}{'-wide' if videos.wide(k) else ''}.jpg</video:thumbnail_loc><video:title>{html.escape(v["name"])}</video:title><video:description>{html.escape(v["p"])}</video:description>'
            f'<video:content_loc>{DOMAIN}{f}.mp4</video:content_loc><video:duration>{v["sec"]}</video:duration><video:publication_date>{v["date"]}T21:00:00+07:00</video:publication_date></video:video>')


def image_sitemap():
    """SEO 5 ธ.ค. 69 (Moss อยากติดกล่อง Images ใน Google): sitemap ใส่รูปของแต่ละหน้า (image:image) — รูปปก og ที่มีคำค้นบนรูป + รูปส่งมอบจริงที่โชว์บนหน้า
    อ่านจาก HTML รอบ --prerender = รูปที่คนเห็นจริงบนหน้าเท่านั้น"""
    import re, lastmod as LM
    rows = []; db = LM.load()
    for k, v in PAGES.items():
        if k in HIDDEN: continue
        f = os.path.join(OUT, v[0].strip('/'), 'index.html') if v[0] != '/' else os.path.join(OUT, 'index.html')
        imgs = []
        try: html = open(f, encoding='utf-8').read()
        except OSError: html = ''
        m = re.search(r'property="og:image" content="([^"]+)"', html)
        if m: imgs.append(m.group(1))
        for src in re.findall(r'<img[^>]+src="(/img/[^"]+)"', html):
            if '/logo' in src or '/ico/' in src: continue
            u = DOMAIN + src
            if u not in imgs: imgs.append(u)
        d = LM.date_of(db, v[0], html) if html else None   # วันที่ข้อความบนหน้าเปลี่ยนจริง (lastmod.py)
        if d:   # วันที่ข้อความเปลี่ยนจริง โชว์ท้ายหน้าให้คน Google และ AI เห็น (อยู่หลัง footer จึงไม่นับในลายนิ้วมือ lastmod)
            y, mo, da = d.split('-')
            line = f'<p style="margin:0;padding:0 20px 24px;background:#121212;color:#A8A49B;font:400 14px/1.6 \'Noto Sans Thai\',sans-serif;text-align:center">อัปเดตข้อมูลหน้านี้ <time datetime="{d}">{int(da)} {TH_MONTH[int(mo) - 1]} {int(y) + 543}</time></p>'
            mark = '<script type="application/json" id="dc-tpl">'; assert html.count(mark) == 1, f
            open(f, 'w', encoding='utf-8').write(html.replace(mark, line + '\n' + mark))
        rows.append(f'  <url><loc>{DOMAIN + v[0]}</loc>' + (f'<lastmod>{d}</lastmod>' if d else '') + ''.join(f'<image:image><image:loc>{u}</image:loc></image:image>' for u in imgs[:200]) + video_row(v[0].strip('/'), html) + '</url>\n')
    for t in intl.T.values():   # หน้าอังกฤษ/จีน (intl.py)
        page = open(os.path.join(OUT, t['path'].strip('/'), 'index.html'), encoding='utf-8').read()
        rows.append(f"  <url><loc>{DOMAIN + t['path']}</loc><lastmod>{LM.date_of(db, t['path'], page)}</lastmod></url>\n")
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n' + ''.join(rows) + '</urlset>\n')
    LM.save(db)


if __name__ == '__main__':
    build_line(); extras()

    sys.path.insert(0, HERE)
    main()
    intl.build(OUT, open(os.path.join(OUT, 'line/index.html'), encoding='utf-8').read(), GTAG_LAZY, FONT_CSS, '<meta name="facebook-domain-verification" content="6qio2m0h19tu6rmc24q9r7ozlmnm6x" />')
    if '--prerender' in sys.argv: image_sitemap()
    import img_names; img_names.apply(OUT)   # ชื่อไฟล์รูปที่อ่านออก (ทำท้ายสุดเสมอ)
