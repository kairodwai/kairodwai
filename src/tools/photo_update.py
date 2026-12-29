# หน้า kairodwai.com/photo-update/ (Moss 30 พ.ย. 69): ทีมอัปรูปส่งมอบรถรายจังหวัด → Apps Script เก็บลง Drive + ชีท "รูปส่งมอบ" (รอเบลอ)
# → Claude เบลอหน้าลูกค้า/ป้ายทะเบียน → portfolio.py → ขึ้นเว็บ. รันใหม่ทุกครั้งที่ portfolio เปลี่ยน: python3 src/tools/photo_update.py
import os, re, sys, json, html, hashlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'site-src'))
import portfolio, provinces_all

API = 'https://script.google.com/macros/s/AKfycbxNPhptcN66kGl4Bm6eiwsQSp-TrAnTsCn3GDosZFSn0Q5XYKdPozMqyXEBrHLWrxS_/exec'
HASH = 'b749698f5421420ddbf30d5d018e91db619285004bdd06b52c798f7479da3d66'   # SHA-256 รหัสทีม (Apps Script เช็คซ้ำฝั่งเซิร์ฟเวอร์)
HASH2 = '3c62ea9a18c97b1314001d8830f7033d9829214d49ce11687b01cb21a89760dc'   # SHA-256 ของกุญแจในลิงก์ทีม (มอส 28 ธ.ค.: ไม่ต้องพิมพ์รหัส) ลิงก์ = /photo-update/#k=<กุญแจ> · ห้ามเขียนกุญแจตรงๆ ใน repo
SHORT = {'กรุงเทพฯ': 'กรุงเทพฯ', 'นครราชสีมา': 'โคราช', 'พระนครศรีอยุธยา': 'อยุธยา', 'สงขลา': 'หาดใหญ่ สงขลา'}
FREQ = ['กรุงเทพฯ', 'นครราชสีมา', 'เชียงใหม่', 'เชียงราย', 'ขอนแก่น', 'ประจวบคีรีขันธ์', 'สระบุรี', 'พระนครศรีอยุธยา', 'อุดรธานี', 'บุรีรัมย์', 'อุบลราชธานี']
HUBS = ['ชลบุรี', 'ระยอง', 'พิษณุโลก', 'สงขลา']
ALL = (['กรุงเทพฯ', 'นนทบุรี', 'สมุทรปราการ', 'สมุทรสาคร', 'ชลบุรี', 'ระยอง', 'สระบุรี', 'นครราชสีมา', 'ขอนแก่น', 'อุบลราชธานี',
        'เชียงใหม่', 'เชียงราย', 'พิษณุโลก', 'สงขลา', 'ภูเก็ต'] + [p for _, p, _ in provinces_all.NEW])

by = {}
for c in portfolio.CARS:
    by.setdefault(c['prov'], []).append({'img': c['img'], 'model': c['model']})
seen = set(FREQ + HUBS)
been = [p for p in by if p not in seen]
other = [p for p in ALL if p not in seen and p not in been]
groups = [('จังหวัดที่ไปบ่อย', FREQ), ('จังหวัดอื่นที่มีหน้าเว็บ', HUBS), ('จังหวัดที่เคยไปรับ', been), ('จังหวัดอื่น', other)]
data = [{'g': gi, 'k': p, 'l': SHORT.get(p, p), 'c': by.get(p, [])} for gi, (_, ps) in enumerate(groups) for p in ps]
tot = len(portfolio.CARS); provs = len(by)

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
need = ''.join(f'<section><h3>{b}<span>{"ยังไม่มีเลย" if len(ms) == n else "ขาด " + str(len(ms)) + " จาก " + str(n)}</span></h3><ul>' + ''.join(f'<li>{m}</li>' for m in ms) + '</ul></section>' for b, n, ms in MISS)

# หน้าเว็บ (อยู่ใน sitemap) ที่ยังไม่มีรูปส่งมอบเลย = ส่งก่อน (มอส 29 ธ.ค. "หน้าที่เหลือตามขึ้นให้ครบ") รูปแรกมา หน้านั้นขึ้นเซกชัน "รับซื้อล่าสุด" เองตอน build
_sm = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
BP = {'Toyota': 'toyota', 'Honda': 'honda', 'Mercedes-Benz': 'benz', 'BMW': 'bmw', 'MG': 'mg', 'Porsche': 'porsche', 'Mazda': 'mazda', 'Nissan': 'nissan',
      'Hyundai': 'hyundai', 'Audi': 'audi', 'BYD': 'byd', 'Lexus': 'lexus', 'Mitsubishi': 'mitsubishi'}
PP = {'สระบุรี': 'saraburi', 'พระนครศรีอยุธยา': 'ayutthaya', 'อุดรธานี': 'udon-thani', 'บุรีรัมย์': 'buriram', 'อุบลราชธานี': 'ubon', 'สงขลา': 'hat-yai', 'ชลบุรี': 'chonburi',
      'ระยอง': 'rayong', 'พิษณุโลก': 'phitsanulok', 'เชียงใหม่': 'chiang-mai', 'เชียงราย': 'chiang-rai', 'ขอนแก่น': 'khon-kaen', 'ประจวบคีรีขันธ์': 'prachuap', 'นครราชสีมา': 'korat'}
_live = lambda slug: f'kairodwai.com/{slug}/<' in _sm
e_b = [b for b, s in BP.items() if _live(s) and not any(c['bslug'] == s for c in portfolio.CARS)]
e_p = [SHORT.get(p, p) for p, s in PP.items() if _live(s) and not any(c['pslug'] == s for c in portfolio.CARS)]
_ul = lambda t, xs: f'<h3>{t}</h3><ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>' if xs else ''
first = (f'<section class="first"><h2>ส่งก่อน<span>{len(e_b) + len(e_p)} หน้าเว็บยังไม่มีรูปเลย</span></h2>' + _ul('ยี่ห้อ', e_b) + _ul('จังหวัด', e_p) + '</section>') if e_b or e_p else ''

page = r'''<!doctype html>
<html lang="th"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>รูปส่งมอบ · ขายรถไว</title>
<meta name="theme-color" content="#141312">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link href="https://fonts.googleapis.com/css2?family=Kanit:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}html{color-scheme:dark}
:root{--bg:#141312;--card:#1E1C1A;--line:#2E2B28;--fg:#F5F4F0;--mut:#B9B6AE;--green:#06C755;--amber:#F2B233;--red:#FF6B5B}
body{margin:0;background:var(--bg);color:var(--fg);font-family:Kanit,'Noto Sans Thai',system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
.hdr{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:calc(16px + env(safe-area-inset-top,0px)) max(16px,env(safe-area-inset-right,0px)) 14px max(16px,env(safe-area-inset-left,0px))}
.hdr h1{font-size:22px;font-weight:600;margin:0}
.hdr p{margin:4px 0 12px;color:var(--mut);font-size:14px}
.search{width:100%;height:46px;border-radius:12px;background:var(--card);border:1px solid var(--line);color:var(--fg);font:400 16px Kanit,system-ui,sans-serif;padding:0 14px}
.search::placeholder{color:#8A867E}
.list{padding:4px max(16px,env(safe-area-inset-right,0px)) calc(32px + env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));max-width:560px;margin:0 auto}
.grp{font-size:13px;letter-spacing:.04em;color:var(--mut);margin:18px 4px 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;margin-bottom:12px;display:flex;flex-direction:column;gap:12px}
.top{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.top h2{font-size:18px;font-weight:600;margin:0;min-width:0}
.cnt{font-size:14px;color:var(--mut);white-space:nowrap}
.cnt.zero{color:var(--amber)} .wait{color:var(--amber);font-weight:500}
.row{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}.row::-webkit-scrollbar{display:none}
.row img,.pend{width:64px;height:64px;border-radius:10px;flex:none;object-fit:cover;background:#2A2724}
.pend{background:repeating-linear-gradient(45deg,#2A2724 0 8px,#24211F 8px 16px);display:flex;align-items:flex-end;justify-content:center;padding-bottom:6px}
.pend span{font-size:11px;background:var(--amber);color:#1a1a1a;border-radius:6px;padding:1px 6px}
.empty{height:64px;border:1.5px dashed var(--line);border-radius:10px;display:grid;place-items:center;color:var(--mut);font-size:14px}
.btn{height:48px;border:0;border-radius:12px;background:var(--green);color:#fff;font:600 17px Kanit,system-ui,sans-serif;width:100%;cursor:pointer}
.btn:active{filter:brightness(.92)} .btn:disabled{opacity:.5}
.need{max-width:560px;margin:14px auto 0;padding:0 max(16px,env(safe-area-inset-right,0px)) 0 max(16px,env(safe-area-inset-left,0px))}
.need .first{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;margin-bottom:12px}.need .first h2{margin:0 0 12px;font-size:17px;font-weight:600;display:flex;justify-content:space-between;align-items:baseline;gap:12px}.need .first h2 span{color:var(--amber);font-weight:500;font-size:14px;white-space:nowrap}.need .first h3{font-size:14px;font-weight:400;color:var(--mut)}.need .first ul+h3{margin-top:14px}
.need details{background:var(--card);border:1px solid var(--line);border-radius:16px}
.need summary{min-height:56px;padding:0 14px;display:flex;align-items:center;justify-content:space-between;gap:12px;font-size:17px;font-weight:600;cursor:pointer;list-style:none}.need summary::-webkit-details-marker{display:none}
.need summary span{color:var(--amber);font-weight:500;font-size:14px;white-space:nowrap}
.need .in{padding:0 14px 16px;display:flex;flex-direction:column;gap:16px}.need .in p{margin:0;color:var(--mut);font-size:14px;line-height:1.5}
.need h3{margin:0 0 8px;font-size:16px;font-weight:600;display:flex;justify-content:space-between;align-items:baseline;gap:8px}.need h3 span{font-size:13px;font-weight:400;color:var(--mut);white-space:nowrap}
.need ul{margin:0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:6px}.need li{border:1px solid var(--line);border-radius:8px;padding:4px 10px;font-size:14px}
.none{color:var(--mut);text-align:center;padding:24px 8px;font-size:15px}
/* sheet */
.dim{position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:20}
.sheet{position:fixed;left:0;right:0;bottom:0;z-index:21;background:var(--bg);border-radius:22px 22px 0 0;border-top:1px solid var(--line);max-height:92vh;overflow-y:auto;
 padding:10px max(20px,env(safe-area-inset-right,0px)) calc(20px + env(safe-area-inset-bottom,0px)) max(20px,env(safe-area-inset-left,0px));display:flex;flex-direction:column;gap:14px;max-width:560px;margin:0 auto}
.sheet>*{flex:none}
.grab{width:40px;height:5px;border-radius:3px;background:#3A3632;margin:0 auto 2px}
.shead{display:flex;justify-content:space-between;align-items:center;gap:8px}
.shead h3{margin:0;font-size:20px;font-weight:600}
.x{width:44px;height:44px;border:0;border-radius:22px;background:var(--card);color:var(--fg);font-size:22px;cursor:pointer;flex:none}
.sub{margin:-8px 0 0;color:var(--mut);font-size:14px}
.picked{display:flex;flex-direction:column;gap:16px}
.ph{display:flex;flex-direction:column;gap:8px}
.ph .im{position:relative;border-radius:12px;overflow:hidden;background:#2A2724}
.ph img{width:100%;max-height:46vh;object-fit:contain;display:block}
.ph .ask{margin:2px 0 0;font-size:16px;font-weight:500;text-align:center}.ph .ask small{display:block;font-size:13px;font-weight:400;color:var(--mut)}
.side{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.side button{height:52px;border-radius:12px;border:1.5px solid #4A4540;background:var(--card);color:var(--fg);font:600 17px Kanit,system-ui,sans-serif;cursor:pointer}
.side button.no{grid-column:1/-1;height:44px;font-weight:400;font-size:15px;color:var(--mut)}
.side button[aria-pressed=true]{background:var(--amber);border-color:var(--amber);color:#1a1a1a}
.ph.miss .side button[aria-pressed=false]{border-color:var(--red)}
.picked .add{height:56px;border-radius:12px;display:grid;place-items:center;border:1.5px dashed #4A4540;color:var(--fg);font-size:16px;cursor:pointer}
.picked .st{position:absolute;inset:auto 8px 8px auto;font-size:11px;border-radius:6px;padding:1px 6px;background:var(--green);color:#fff}
label{font-size:14px;color:var(--mut);display:flex;flex-direction:column;gap:6px}
.inp{height:48px;border-radius:12px;background:var(--card);border:1px solid var(--line);color:var(--fg);font:400 16px Kanit,system-ui,sans-serif;padding:0 14px}
.inp::placeholder{color:#77736C}
.bar{height:8px;border-radius:4px;background:#2A2724;overflow:hidden}.bar i{display:block;height:100%;width:0;background:var(--green);transition:width .3s}
.prog{display:flex;justify-content:space-between;font-size:14px;color:var(--mut);margin-bottom:6px}
.msg{font-size:15px;text-align:center;margin:0}.sheet .msg:empty{display:none}
.msg.ok{color:var(--green)} .msg.err{color:var(--red)}
.note{font-size:13px;color:var(--mut);text-align:center;margin:0}
[hidden]{display:none!important}
/* gate */
#gate{position:fixed;inset:0;z-index:50;background:var(--bg);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;padding:24px;text-align:center}
#gate h1{margin:0;font-size:24px;font-weight:600} #gate p{margin:0;color:var(--mut);font-size:16px}
#gf{width:100%;max-width:320px;display:flex;flex-direction:column;gap:12px}
</style></head><body>
<div id="gate"><h1>รูปส่งมอบ</h1><p>เปิดจากลิงก์ของทีม หรือใส่รหัสทีม</p>
<form id="gf"><input id="gp" class="inp" type="password" autocomplete="current-password" placeholder="รหัสทีม"><button class="btn">เข้าใช้</button><p id="ge" class="msg err"></p></form></div>
<div class="hdr"><h1>รูปส่งมอบ</h1><p id="sum">ขึ้นเว็บแล้ว __TOT__ รูป · __PROVS__ จังหวัด</p>
<input id="q" class="search" type="search" placeholder="ค้นหาจังหวัด" autocomplete="off"></div>
<div class="need">__FIRST__<details><summary>รุ่นที่ยังไม่มีรูป<span>__NMISS__ รุ่น · กดดู</span></summary><div class="in"><p>ซื้อคันไหนในนี้ ถ่ายหน้ารถ 1 รูปแล้วอัปที่จังหวัดนั้น อัปเฉพาะคันที่เราซื้อจริง พอรูปขึ้นเว็บ ชื่อรุ่นจะหายไปจากรายการเอง</p>__NEED__</div></details></div>
<div class="list" id="list"></div>
<div class="dim" id="dim" hidden></div>
<div class="sheet" id="sheet" hidden role="dialog" aria-modal="true" aria-labelledby="st">
 <div class="grab"></div>
 <div class="shead"><h3 id="st">อัปรูป</h3><button class="x" id="close" aria-label="ปิด">×</button></div>
 <p class="sub">เลือกได้หลายรูป ระบบย่อรูปให้เองก่อนส่ง</p>
 <div class="picked" id="picked"><div class="add" id="add" role="button" tabindex="0" aria-label="เลือกรูป">+ เลือกรูป</div></div>
 <input id="file" type="file" accept="image/*" multiple hidden>
 <label>รุ่นรถ<input id="model" class="inp" placeholder="เช่น Honda Civic e:HEV" autocomplete="off"></label>
 <label>เลข KR (ไม่ใส่ก็ได้)<input id="kr" class="inp" placeholder="เช่น KR-1182" autocomplete="off"></label>
 <div id="progw" hidden><div class="prog"><span id="pt"></span><span id="pp"></span></div><div class="bar"><i id="pb"></i></div></div>
 <p class="msg" id="sm"></p>
 <button class="btn" id="send">ส่งรูป</button>
 <p class="note">เบลอหน้าลูกค้ากับป้ายทะเบียนก่อนขึ้นเว็บทุกรูป</p>
</div>
<script>
var API="__API__",H=["__HASH__","__HASH2__"],DATA=__DATA__,GROUPS=__GROUPS__,CODE='',PEND=[],cur=null,files=[];
function $(i){return document.getElementById(i)}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
async function sha(v){var b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v));return [].map.call(new Uint8Array(b),function(n){return n.toString(16).padStart(2,'0')}).join('')}
function enter(code){CODE=code;$('gate').remove();load()}
(async function(){var m=location.hash.match(/^#k=([a-z0-9]+)$/),sv=m&&m[1];if(sv)history.replaceState(null,'',location.pathname);
 if(sv&&H.indexOf(await sha(sv))>=0){try{localStorage.setItem('pu_code',sv)}catch(e){}return enter(sv)}
 try{sv=localStorage.getItem('pu_code')}catch(e){sv=''}if(sv&&H.indexOf(await sha(sv))>=0)enter(sv)})();
$('gf').addEventListener('submit',async function(e){e.preventDefault();var v=$('gp').value;if(H.indexOf(await sha(v))>=0){try{localStorage.setItem('pu_code',v)}catch(e){}enter(v)}else $('ge').textContent='รหัสไม่ถูก ลองใหม่'});
function api(b){b.code=CODE;return fetch(API,{method:'POST',body:JSON.stringify(b),headers:{'Content-Type':'text/plain;charset=utf-8'}}).then(function(r){return r.json()})}
function load(){render();api({type:'delivList'}).then(function(r){if(r&&r.ok){PEND=r.pending||[];render()}}).catch(function(){})}
function render(){
 var q=$('q').value.trim(),L=$('list');L.textContent='';var last=-1,shown=0;
 $('sum').textContent='ขึ้นเว็บแล้ว __TOT__ รูป · __PROVS__ จังหวัด'+(PEND.length?' · รอเบลอ '+PEND.length:'');
 DATA.forEach(function(d){
  var p=PEND.filter(function(x){return x.prov===d.k}).length;
  if(q){if(d.k.indexOf(q)<0&&d.l.indexOf(q)<0)return}else if(d.g===3&&!p)return;
  if(d.g!==last){L.appendChild(el('p','grp',GROUPS[d.g]));last=d.g}shown++;
  var c=el('section','card'),t=el('div','top');t.appendChild(el('h2',null,d.l));
  var n=el('span','cnt'+(d.c.length?'':' zero'),d.c.length+' รูป');if(p){n.appendChild(document.createTextNode(' · '));n.appendChild(el('b','wait','รอเบลอ '+p))}
  t.appendChild(n);c.appendChild(t);
  if(d.c.length||p){var r=el('div','row');for(var i=0;i<p;i++){var s=el('div','pend');s.appendChild(el('span',null,'รอเบลอ'));r.appendChild(s)}
   d.c.forEach(function(x,i){var im=el('img');im.src='/img/'+x.img+'-800.webp';im.alt=x.model;im.loading='lazy';im.decoding='async';r.appendChild(im)});c.appendChild(r)}
  else c.appendChild(el('div','empty','ยังไม่มีรูปจังหวัดนี้'));
  var b=el('button','btn','+ อัปรูป');b.type='button';b.addEventListener('click',function(){openSheet(d)});c.appendChild(b);L.appendChild(c)});
 if(!shown)L.appendChild(el('p','none','ไม่เจอจังหวัด "'+q+'" ลองพิมพ์ชื่อเต็ม'));
}
$('q').addEventListener('input',render);
function openSheet(d){cur=d;files=[];$('st').textContent='อัปรูป · '+d.l;$('model').value='';$('kr').value='';$('sm').textContent='';$('sm').className='msg';$('progw').hidden=true;$('send').disabled=false;drawPicked();$('dim').hidden=false;$('sheet').hidden=false;document.body.style.overflow='hidden'}
function closeSheet(){$('dim').hidden=true;$('sheet').hidden=true;document.body.style.overflow=''}
$('close').onclick=closeSheet;$('dim').onclick=closeSheet;
function pick(){$('file').click()}$('add').onclick=pick;$('add').onkeydown=function(e){if(e.key==='Enter')pick()};
$('file').addEventListener('change',function(){[].forEach.call(this.files,function(f){if(/^image\//.test(f.type))files.push({f:f,url:URL.createObjectURL(f),done:false})});this.value='';drawPicked()});
function drawPicked(){var P=$('picked');[].slice.call(P.children).forEach(function(n){if(n.id!=='add')n.remove()});
 files.forEach(function(x){var d=el('div','ph'+(x.miss?' miss':'')),w=el('div','im'),im=el('img');im.src=x.url;im.alt='';w.appendChild(im);if(x.done)w.appendChild(el('span','st','ส่งแล้ว'));d.appendChild(w);
  if(!x.done){var a=el('p','ask','ทีมงานเรายืนฝั่งไหน');a.appendChild(el('small',null,'ซ้ายหรือขวาตามที่เห็นในรูปบนจอ'));d.appendChild(a);var g=el('div','side');
   [['ซ้าย','ซ้าย'],['ขวา','ขวา'],['ไม่มี','ไม่มีทีมงานในรูป']].forEach(function(o){var b=el('button',o[0]==='ไม่มี'?'no':'',o[1]);b.type='button';b.setAttribute('aria-pressed',String(x.side===o[0]));b.onclick=function(){x.side=o[0];x.miss=false;$('sm').textContent='';d.classList.remove('miss');[].forEach.call(g.children,function(c){c.setAttribute('aria-pressed',String(c===b))})};g.appendChild(b)});d.appendChild(g)}
  P.insertBefore(d,$('add'))});$('add').textContent=files.length?'+ เพิ่มรูป':'+ เลือกรูป'}
function shrink(f){return new Promise(function(res,rej){var im=new Image();im.onload=function(){var m=2000,w=im.naturalWidth,h=im.naturalHeight,s=Math.min(1,m/Math.max(w,h));
 var cv=document.createElement('canvas');cv.width=Math.round(w*s);cv.height=Math.round(h*s);cv.getContext('2d').drawImage(im,0,0,cv.width,cv.height);res(cv.toDataURL('image/jpeg',.85).split(',')[1])};im.onerror=rej;im.src=URL.createObjectURL(f)})}
$('send').addEventListener('click',async function(){
 var model=$('model').value.trim(),todo=files.filter(function(x){return !x.done});
 if(!todo.length){$('sm').className='msg err';$('sm').textContent='เลือกรูปก่อน';return}
 if(!model){$('sm').className='msg err';$('sm').textContent='ใส่รุ่นรถก่อน';$('model').focus();return}
 var ns=todo.filter(function(x){return !x.side});if(ns.length){ns.forEach(function(x){x.miss=true});drawPicked();$('sm').className='msg err';$('sm').textContent='กดก่อนว่าทีมงานเรายืนซ้ายหรือขวา';document.querySelector('.ph.miss').scrollIntoView({block:'center'});return}
 this.disabled=true;$('progw').hidden=false;$('sm').textContent='';var n=todo.length,ok=0;
 for(var i=0;i<n;i++){$('pt').textContent='กำลังส่ง '+(i+1)+' / '+n+' รูป';$('pp').textContent=Math.round(i/n*100)+'%';$('pb').style.width=(i/n*100)+'%';
  try{var data=await shrink(todo[i].f);var r=await api({type:'deliv',prov:cur.k,model:model,kr:($('kr').value.trim().slice(0,10)+' ทีม'+todo[i].side).trim(),i:i,data:data});
   if(r&&r.ok){todo[i].done=true;ok++;PEND.push({prov:cur.k,model:model});drawPicked()}else if(r&&r.err==='code'){$('sm').className='msg err';$('sm').textContent='รหัสทีมถูกเปลี่ยน ปิดหน้าแล้วเข้าใหม่';break}}catch(e){}}
 $('pb').style.width='100%';$('pp').textContent='100%';$('pt').textContent='ส่งแล้ว '+ok+' / '+n+' รูป';
 if(ok===n){$('sm').className='msg ok';$('sm').textContent='อัปแล้ว ✓ รูปรอเบลอก่อนขึ้นเว็บ';render();setTimeout(closeSheet,1600)}
 else{$('sm').className='msg err';$('sm').textContent=(n-ok)+' รูปส่งไม่ผ่าน เน็ตอาจหลุด กดส่งรูปอีกครั้ง';this.disabled=false;render()}
});
</script></body></html>'''
page = (page.replace('__FIRST__', first).replace('__NEED__', need).replace('__NMISS__', str(nmiss)).replace('__API__', API).replace('__HASH__', HASH).replace('__HASH2__', HASH2).replace('__TOT__', str(tot)).replace('__PROVS__', str(provs))
        .replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__GROUPS__', json.dumps([g for g, _ in groups], ensure_ascii=False)))
os.makedirs(os.path.join(ROOT, 'photo-update'), exist_ok=True)
open(os.path.join(ROOT, 'photo-update', 'index.html'), 'w').write(page)
print('photo-update/index.html', len(page) // 1024, 'KB', tot, 'cars', provs, 'provinces', '· ยังไม่มีรูป:', e_b, e_p)
