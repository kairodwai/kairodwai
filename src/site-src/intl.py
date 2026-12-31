"""หน้าภาษาอังกฤษ /en/ และจีน /zh/ (ติ๊ดสั่ง 26 ธ.ค. 2026 "เอาหมดทุกแขนง")
ภาษาละ 1 หน้าขาย เขียนใหม่สำหรับคนต่างชาติ ไม่แปลทั้งเว็บ (Google: หน้าแปลยกชุดไม่มีค่าเพิ่ม)
ฟอร์มใช้ KR.lead ตัวเดียวกับหน้าไทย → ชีตและการ์ดทีมเหมือนเดิม ชื่อรถมีคำว่า (ลูกค้าคุยอังกฤษ/จีน) ต่อท้าย
หน้าส่งรูป /en/photos/ /zh/photos/ = หน้า /line/ ที่แปลตอน build แก้ /line/ ที่เดียวได้ครบ ถ้ามีข้อความไทยใหม่ที่ยังไม่แปล build จะหยุด"""
import html, json, os, re
import portfolio
HERE = os.path.dirname(os.path.abspath(__file__))
D = 'https://kairodwai.com'
TH = re.compile(r'[\u0e00-\u0e7f]')
ROO = 'https://www.roojai.com/en/article/insurance-tips/how-to-transfer-car'
TLO = 'https://www.thailawonline.com/?p=1862'
PROV = {'ระยอง': ('Rayong', '罗勇'), 'กรุงเทพฯ': ('Bangkok', '曼谷'), 'ลพบุรี': ('Lopburi', '华富里'), 'เชียงใหม่': ('Chiang Mai', '清迈'), 'ชลบุรี': ('Chonburi', '春武里'), 'ปทุมธานี': ('Pathum Thani', '巴吞他尼'), 'ขอนแก่น': ('Khon Kaen', '孔敬'), 'จันทบุรี': ('Chanthaburi', '尖竹汶'), 'สมุทรปราการ': ('Samut Prakan', '北榄')}

T = {
 'en': dict(
  code='en', path='/en/', team='ลูกค้าคุยอังกฤษ', i=0,
  title='Sell My Car in Thailand: We Come to You, Paid on the Spot | Kairodwai',
  desc='Sell your used car in Thailand as a foreigner. Send 5 photos, get a price within 5 minutes (8:00-20:00), we inspect at your home and pay on the spot. Cars with a loan are fine.',
  h1='Sell your car in Thailand <br>We come to you and pay on the spot',
  lead='Kairodwai (ขายรถไว) buys used cars directly from owners in Bangkok and major cities. Send 5 photos and we reply with a price within 5 minutes, 8:00 to 20:00. No middleman, and the visit is free.',
  bul=['Free valuation, free home visit', 'Car still on finance? We settle the loan and pay you the difference', 'We bring the transfer papers for you to sign at home'],
  add='Get my price on LINE', call='Call 091-492-2662', nav='Get a price',
  fh='Get a price for your car', fs='Takes less than 1 minute. Next you add photos, then chat with us on LINE.',
  year='Year registered', yo='Before 2016', car='Brand and model', cph='e.g. Honda City 1.0 Turbo SV', mile='Mileage (km)', pick='Select', under='Under 5,000', over='Over 150,000',
  fin='Is there a loan on the car?', no='No loan', yes='Yes, still paying', when='When do you want to sell?', w=[('now', 'Now'), ('7d', 'In 7 days'), ('month', 'This month')],
  phone='Thai mobile number', pph='08x-xxx-xxxx', go='Next: add photos', busy='Sending…',
  priv='We use your number to contact you about this car. <a href="/privacy/">Privacy policy (Thai)</a>',
  e1='Please fill in the year, model and mileage.', e2='Please enter a Thai mobile number with 10 digits.', e3='Not sent. Check your connection and try again.',
  r1='Sorry, we only buy cars registered in 2016 or later, with no more than 150,000 km.', r2='Sorry, we do not buy pickup trucks.',
  rev='All 13 people who reviewed us on <a href="https://www.facebook.com/Kairodwai/reviews" target="_blank" rel="noopener">our Facebook page</a> recommend us (Dec 2026).',
  sh='How it works', st=[('Send car details and 5 photos', 'Front, back, interior, mileage and engine. We reply with a price within 5 minutes, 8:00 to 20:00.'), ('We come and check the car', 'You choose a day and time that suits you. We confirm the final price after the inspection.'), ('Sign, get paid, hand over the key', 'You are paid right there. You do not have to go to the transport office.')],
  dh='What a foreign owner needs to sell a car', dl='Most of it you already have. The transport office handling the transfer may ask for different proof of address, so ask us on LINE before the appointment.',
  ds=[('Car registration book', 'The blue book. If a finance company holds it, we settle the loan first.'), ('Passport copies', 'The photo page and the page with your current visa stamp, signed.'), ('Proof of your address in Thailand', 'A residence certificate from Immigration, a yellow house book in your name, or a work permit that shows your home address.')],
  dn=f'If you need the residence certificate, apply early. It can take from 1 to 15 working days depending on the office. Sources: <a href="{ROO}" rel="noopener" target="_blank">Roojai</a>, <a href="{TLO}" rel="noopener" target="_blank">ThaiLawOnline</a>, checked 26 Dec 2026.',
  ch='Cars we buy', cy='Sedans, SUVs, MPVs and private vans, petrol, hybrid or electric, registered in 2016 or later, up to 150,000 km. Japanese, Korean, European and Chinese brands.', cn='We do not buy pickups, trucks, taxis, other commercial-plate vehicles (blue or green plates), pawned cars, flood cars or cars with heavy crash damage.',
  ph='Cars we bought recently', at='Bought at the owner\'s home, ',
  ah='Where we go', ap='Bangkok and nearby provinces, Pattaya and Chonburi, Rayong, Hua Hin, Ayutthaya, Saraburi, Lopburi, Korat, Khon Kaen, Udon Thani, Ubon Ratchathani, Buriram, Chiang Mai, Chiang Rai, Phitsanulok and Chanthaburi. Somewhere else? Ask us on LINE.',
  qh='Questions foreign owners ask',
  qa=[('Can a foreigner sell a car in Thailand?', 'Yes. The owner named in the registration book signs the transfer papers. If the book is in the name of your partner or someone else, that person has to sign.'),
      ('I am leaving Thailand soon. Can I still sell?', 'Yes. Tell us the date you leave and send the photos as early as you can. Check whether you need a residence certificate, because that is the slowest paper to get. You sign the transfer papers with us at home, so you do not have to go to the transport office.'),
      ('Can I sell a car that still has a loan?', 'Yes. We go with you to settle the loan with the finance company, then pay you what is left. Example: we buy at 600,000 baht, the loan is 420,000, you receive 180,000. Selling without telling the finance company is illegal.'),
      ('Do I have to pay anything?', 'The valuation and the visit are free. The seller pays the official transfer fee at the actual amount: 105 baht plus stamp duty of 0.5% of the value set by the transport office.'),
      ('How do you decide the price?', 'We look at the exact model, year, mileage, body and interior, accident or flood history, and how easily that model sells in Thailand. The price is based on your own photos.'),
      ('Can I write to you in English?', 'Yes, write to us on LINE. For English, a written message works better than a phone call.')],
  eh='Ready to sell your car?', ep='Fill in the car details and continue with us on LINE.', home='ภาษาไทย', other=('/zh/', '中文'), hours='Every day 8:00 to 20:00', foot='We buy used cars in Thailand', top='Kairodwai home', logo='Kairodwai (ขายรถไว)',
  svc='Used car buying', font="'Noto Sans Thai',system-ui,sans-serif"),
 'zh': dict(
  code='zh-Hans', path='/zh/', team='ลูกค้าคุยจีน', i=1,
  title='泰国卖车：上门收购二手车，当场付款 | Kairodwai',
  desc='在泰国卖二手车，外国车主也可以。发 5 张照片，营业时间 8:00-20:00 内 5 分钟报价，上门验车，当场付款。贷款没还清也能卖。',
  h1='在泰国卖车<br>我们上门收车，当场付款',
  lead='Kairodwai（ขายรถไว）直接向车主收购二手车，服务曼谷及泰国主要城市。发 5 张照片，8:00 到 20:00 之间 5 分钟内报价。不经过中介，上门看车免费。',
  bul=['免费估价，免费上门看车', '贷款没还清也能卖，我们帮你结清，差额付给你', '过户文件由我们带上门给你签'],
  add='在 LINE 上获取报价', call='电话 091-492-2662', nav='获取报价',
  fh='看看你的车能卖多少钱', fs='不到 1 分钟填完，接着上传照片，然后在 LINE 上聊价格。',
  year='注册年份', yo='2016 年以前', car='品牌和车型', cph='例如 Honda City 1.0 Turbo SV', mile='里程（公里）', pick='请选择', under='5,000 以下', over='150,000 以上',
  fin='车还有贷款吗？', no='没有贷款', yes='还在还款', when='打算什么时候卖？', w=[('now', '现在'), ('7d', '7 天内'), ('month', '这个月内')],
  phone='泰国手机号', pph='08x-xxx-xxxx', go='下一步：上传照片', busy='正在发送…',
  priv='你的号码只用来联系这辆车的事。<a href="/privacy/">隐私政策（泰文）</a>',
  e1='请填写年份、车型和里程。', e2='请输入 10 位泰国手机号。', e3='没有发送成功，请检查网络后再试一次。',
  r1='抱歉，我们只收 2016 年及以后注册、里程不超过 15 万公里的车。', r2='抱歉，我们不收皮卡。',
  rev='在<a href="https://www.facebook.com/Kairodwai/reviews" target="_blank" rel="noopener">我们的 Facebook 主页</a>留下评价的 13 位车主全部推荐我们（2026 年 12 月）。',
  sh='卖车流程', st=[('填写车辆信息，发 5 张照片', '车头、车尾、内饰、里程表、发动机舱。8:00 到 20:00 之间 5 分钟内报价。'), ('上门验车', '日期和时间按你方便来定。看完车确认最终价格。'), ('签字、收款、交钥匙', '钱当场付给你，你不用跑陆运厅。')],
  dh='外国车主卖车需要什么文件', dl='大部分你手上已经有了。各地陆运厅要求的地址证明不完全一样，约看车之前先在 LINE 上问我们。',
  ds=[('车辆登记本', '也就是蓝本。如果蓝本在贷款公司手里，我们先帮你结清贷款。'), ('护照复印件', '照片页和当前签证页，需要签名。'), ('泰国地址证明', '移民局开的居住证明、写有你名字的黄色户口本，或者写明居住地址的工作证，任选一种。')],
  dn=f'需要居住证明的话请早点申请，不同移民局要 1 到 15 个工作日。来源：<a href="{ROO}" rel="noopener" target="_blank">Roojai</a>、<a href="{TLO}" rel="noopener" target="_blank">ThaiLawOnline</a>，2026 年 12 月 26 日查阅。',
  ch='我们收哪些车', cy='轿车、SUV、MPV 和私人厢式车，汽油、混动、纯电都收。2016 年及以后注册，里程不超过 15 万公里。日系、韩系、欧系、中国品牌都可以。', cn='不收皮卡、货车、出租车、蓝牌或绿牌营运车、典当车、泡水车和严重事故车。',
  ph='最近收购的车', at='上门收购，',
  ah='服务地区', ap='曼谷及周边、芭提雅和春武里、罗勇、华欣、大城、北标、华富里、呵叻、孔敬、乌隆、乌汶、武里南、清迈、清莱、彭世洛、尖竹汶。其他地方请在 LINE 上问我们。',
  qh='外国车主常问的问题',
  qa=[('外国人可以在泰国卖车吗？', '可以。由登记本上的车主签过户文件。如果登记的是伴侣或其他人的名字，需要那个人来签字。'),
      ('我快要回国了，还来得及卖吗？', '可以。先告诉我们你哪天离开，照片越早发越好，同时确认要不要居住证明，这份文件办得最慢。过户文件在家跟我们签好就行，你不用跑陆运厅。'),
      ('贷款没还清能卖吗？', '能。我们陪你去贷款公司结清，再把剩下的钱付给你。举例：收购价 60 万泰铢，贷款余额 42 万，你拿到 18 万。瞒着贷款公司卖车是违法的。'),
      ('我需要付什么费用吗？', '估价和上门都免费。官方过户费由卖方按实际金额支付：105 泰铢，加上陆运厅核定车价 0.5% 的印花税。'),
      ('价格是怎么定的？', '看具体配置、年份、里程、车身和内饰、有没有大事故或泡水，以及这款车在泰国好不好卖。报价根据你自己这辆车的照片来定。'),
      ('可以用中文联系你们吗？', '可以，请在 LINE 上发文字。用中文的话，发文字比打电话更清楚。')],
  eh='准备卖车了吗？', ep='先填车辆信息，接着在 LINE 上跟我们聊。', home='ภาษาไทย', other=('/en/', 'English'), hours='每天 8:00 到 20:00', foot='在泰国收购二手车', top='Kairodwai 首页', logo='Kairodwai（ขายรถไว）',
  svc='二手车收购', font="'PingFang SC','Microsoft YaHei','Noto Sans SC','Noto Sans CJK SC',system-ui,sans-serif"),
}

CSS = '''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#F5F4F0;color:#141414;font:400 16px/1.65 var(--f);-webkit-text-size-adjust:100%}
.w{max-width:1120px;margin:0 auto;padding-inline:max(20px,env(safe-area-inset-left,0px)) max(20px,env(safe-area-inset-right,0px))}a{color:inherit}h1,h2,h3{font-family:'Kanit',var(--f);font-weight:600;line-height:1.3;margin:0;text-wrap:balance}
header .w{display:flex;align-items:center;justify-content:space-between;gap:12px;height:68px}header img{height:30px;width:auto;display:block}.lang{display:flex;gap:14px;align-items:center;font-size:14px}
.lang a{padding:10px 0;white-space:nowrap}.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:8px 24px;border-radius:28px;border:0;font:500 17px/1.3 'Kanit',var(--f);text-decoration:none;cursor:pointer;text-align:center}
.g{background:#06C755;color:#0B1A10}.k{background:#141414;color:#fff}.o{border:1px solid #141414;background:transparent}
.hero{display:grid;grid-template-columns:1fr;gap:28px;padding-block:24px 48px}.hero>*{min-width:0}h1{font-size:clamp(28px,5vw,44px)}.hero p{margin:14px 0 0;color:#3D3B37}.bul{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:10px}.bul li{padding-left:18px;position:relative}.bul li:before{content:"";position:absolute;left:0;top:.62em;width:8px;height:8px;border-radius:50%;background:#06C755}
form,.card{background:#fff;border:1px solid #DEDBD3;border-radius:20px;padding:22px}form{display:grid;gap:16px}form h2{font-size:22px}form p{margin:4px 0 0!important;font-size:15px}label,fieldset{display:grid;gap:6px;font-size:15px;font-weight:500;min-width:0;margin:0;padding:0;border:0}legend{padding:0;margin-bottom:6px}
input[type=text],input[type=tel],select{height:48px;width:100%;min-width:0;padding:0 12px;border:1px solid #C9C5BC;border-radius:12px;background:#fff;color:#141414;font:400 16px var(--f)}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}.seg{display:flex;gap:8px}.seg label{flex:1;position:relative}.seg input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
.seg span{display:flex;align-items:center;justify-content:center;min-height:48px;padding:6px;border:1px solid #C9C5BC;border-radius:12px;text-align:center;font-weight:400;line-height:1.3}.seg input:checked+span{background:#141414;color:#fff;border-color:#141414}.seg input:focus-visible+span,.btn:focus-visible{outline:3px solid #06C755;outline-offset:2px}
.err{color:#A3260B;font-size:15px;font-weight:500}.sm{font-size:13px!important;color:#55534E!important}section{padding-block:44px}section h2{font-size:clamp(24px,3.5vw,32px)}.white{background:#fff}.grid{display:grid;gap:16px;margin-top:22px;grid-template-columns:1fr}.grid h3{font-size:18px}.grid p,.lead{margin:6px 0 0;color:#3D3B37}
.n{display:inline-flex;width:34px;height:34px;border-radius:50%;background:#141414;color:#fff;align-items:center;justify-content:center;font:600 16px 'Kanit';margin-bottom:10px}.cars{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;margin-top:22px;padding-bottom:8px}.cars figure{margin:0;flex:0 0 min(270px,76%);scroll-snap-align:start}.cars{align-items:flex-start}.cars img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:16px;display:block}.cars figcaption{font-size:14px;line-height:1.5;margin-top:8px;color:#55534E}.cars b{color:#141414;font-size:16px;display:block}
details{border-top:1px solid #DEDBD3;padding:16px 0}summary{font-weight:600;cursor:pointer;min-height:28px}details p{margin:8px 0 0;color:#3D3B37}.band{background:#06C755;color:#0B1A10;text-align:center}.band .btns{justify-content:center}.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}footer{background:#121212;color:#D6D3CC;font-size:14px;padding-block:36px}footer .w{display:grid;gap:8px}footer img{height:26px;width:auto}
@media(min-width:860px){.hero{grid-template-columns:1.1fr 1fr;gap:56px;align-items:start;padding-block:40px 64px}.grid{grid-template-columns:repeat(3,1fr)}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}'''


def _pick():
    s = open(os.path.join(os.path.dirname(HERE), 'design/project/Main.dc.html'), encoding='utf-8').read() + open(os.path.join(HERE, 'patches.py'), encoding='utf-8').read()
    return re.search(r'PICK_RE = (/.+?/i);', s).group(1)


def alternates():
    return ''.join(f'<link rel="alternate" hreflang="{h}" href="{D}{p}">\n' for h, p in (('th', '/'), ('en', '/en/'), ('zh-Hans', '/zh/'), ('x-default', '/en/')))


def page(k, gtag, fonts, vfy):
    t = T[k]; url = D + t['path']; e = html.escape
    li = lambda xs: ''.join(f'<li>{x}</li>' for x in xs)
    opts = ''.join(f'<option>{y}</option>' for y in range(2026, 2015, -1)) + f'<option value="old">{t["yo"]}</option>'
    miles = [['u5', t['under']], ['5-10', '5,000 – 10,000']] + [[str(a), f'{a:,} – {a + 10000:,}'] for a in range(10000, 150000, 10000)] + [['150up', t['over']]]
    mo = ''.join(f'<option value="{a}">{b}</option>' for a, b in miles)
    cars = ''.join(f'<figure><img src="/img/{c["img"]}-800.webp" alt="{e(c["model"])}, {PROV[c["prov"]][t["i"]]}" width="{c["w"]}" height="{c["h"]}" loading="lazy" decoding="async"><figcaption><b>{e(c["model"])}</b>{t["at"]}{PROV[c["prov"]][t["i"]]}</figcaption></figure>' for c in portfolio.CARS[1:9] if c['prov'] in PROV)
    graph = [{'@type': 'Organization', '@id': D + '/#org', 'name': 'ขายรถไว', 'alternateName': 'Kairodwai', 'url': D + '/', 'logo': D + '/icon-512.png', 'telephone': '+66914922662'},
             {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': t['title'], 'description': t['desc'], 'inLanguage': t['code'], 'publisher': {'@id': D + '/#org'}},
             {'@type': 'Service', '@id': url + '#service', 'serviceType': t['svc'], 'name': t['title'].split(' | ')[0], 'description': t['desc'], 'provider': {'@id': D + '/#org'}, 'areaServed': {'@type': 'Country', 'name': 'Thailand'}, 'url': url},
             {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['qa']]}]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))
    cfg = json.dumps({x: t[x] for x in ('e1', 'e2', 'e3', 'r1', 'r2', 'go', 'busy', 'team')} | {'k': k}, ensure_ascii=False)
    radio = lambda n, xs: '<div class="seg">' + ''.join(f'<label><input type="radio" name="{n}" value="{v}"{" checked" if j == 0 else ""}><span>{l}</span></label>' for j, (v, l) in enumerate(xs)) + '</div>'
    btns = f'<div class="btns"><a class="btn %s" href="#form" data-line>{t["add"]}</a><a class="btn o" href="tel:+66914922662">{t["call"]}</a></div>'
    og = 'og/' + k + '.jpg'
    return f'''<!doctype html>
<html lang="{t['code']}">
<head>
<meta charset="utf-8">
{vfy}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{url}">
{alternates()}<meta property="og:type" content="website">
<meta property="og:site_name" content="Kairodwai">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{D}/img/{og}">
<meta property="og:image:alt" content="{e(t['title'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F5F4F0">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<style>{fonts}:root{{--f:{t['font']}}}{CSS}</style>
<script type="application/ld+json">{ld}</script>
{gtag}
<script src="/assets/site.js" defer></script>
</head>
<body>
<header><div class="w"><a href="{t['path']}" aria-label="{t['logo']}"><img src="/img/logo.png" alt="{t['logo']}" width="444" height="120"></a><nav class="lang"><a href="/" hreflang="th" lang="th">{t['home']}</a><a href="{t['other'][0]}">{t['other'][1]}</a></nav></div></header>
<main>
<div class="w hero"><div><h1>{t['h1']}</h1><p>{t['lead']}</p><ul class="bul">{li(t['bul'])}</ul></div>
<form id="form" novalidate><div><h2>{t['fh']}</h2><p>{t['fs']}</p></div>
<div class="two"><label>{t['year']}<select name="year"><option value="">{t['pick']}</option>{opts}</select></label><label>{t['mile']}<select name="mile"><option value="">{t['pick']}</option>{mo}</select></label></div>
<label>{t['car']}<input type="text" name="car" maxlength="80" autocomplete="off" placeholder="{t['cph']}"></label>
<fieldset><legend>{t['fin']}</legend>{radio('fin', [('', t['no']), ('1', t['yes'])])}</fieldset>
<fieldset><legend>{t['when']}</legend>{radio('sell', t['w'])}</fieldset>
<label>{t['phone']}<input type="tel" name="phone" maxlength="20" autocomplete="tel" inputmode="tel" placeholder="{t['pph']}"></label>
<div class="err" role="alert" hidden></div>
<button class="btn k" type="submit">{t['go']}</button><p class="sm">{t['priv']}</p></form></div>
<section class="white"><div class="w"><h2>{t['sh']}</h2><div class="grid">{''.join(f'<div><span class="n">{j}</span><h3>{a}</h3><p>{b}</p></div>' for j, (a, b) in enumerate(t['st'], 1))}</div>{btns % 'g'}</div></section>
<section><div class="w"><h2>{t['dh']}</h2><p class="lead">{t['dl']}</p><div class="grid">{''.join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in t['ds'])}</div><p class="lead" style="margin-top:16px;font-size:15px">{t['dn']}</p></div></section>
<section class="white"><div class="w"><h2>{t['ph']}</h2><p class="lead">{t['rev']}</p><div class="cars" tabindex="0" aria-label="{t['ph']}">{cars}</div></div></section>
<section><div class="w"><h2>{t['ch']}</h2><p class="lead">{t['cy']}</p><p class="lead">{t['cn']}</p><h2 style="margin-top:36px">{t['ah']}</h2><p class="lead">{t['ap']}</p></div></section>
<section class="white"><div class="w" style="max-width:800px"><h2 style="margin-bottom:18px">{t['qh']}</h2>{''.join(f'<details{" open" if j == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for j, (q, a) in enumerate(t['qa']))}</div></section>
<section class="band"><div class="w"><h2>{t['eh']}</h2><p style="margin:8px 0 0">{t['ep']}</p>{btns % 'k'}</div></section>
</main>
<footer><div class="w"><img src="/img/logo-light.png" alt="{t['logo']}" width="444" height="120" loading="lazy"><span>{t['foot']}</span><span><a href="tel:+66914922662">091-492-2662</a> · LINE @kairodwai · {t['hours']}</span><span class="lang"><a href="/" lang="th">{t['home']}</a><a href="{t['other'][0]}">{t['other'][1]}</a></span></div></footer>
<script>
(function(){{var C={cfg},PICK={_pick()};
var f=document.getElementById('form'),er=f.querySelector('.err'),b=f.querySelector('button'),sending=false;
var MILES=[['u5','น้อยกว่า 5,000'],['5-10','5,000 – 10,000']];for(var k=10000;k<150000;k+=10000)MILES.push([String(k),k.toLocaleString('en-US')+' – '+(k+10000).toLocaleString('en-US')]);
function msg(t){{er.textContent=t;er.hidden=!t;if(t)er.scrollIntoView({{block:'nearest'}})}}
document.querySelectorAll('[data-line]').forEach(function(a){{a.addEventListener('click',function(e){{e.preventDefault();try{{KR.track('LineTap')}}catch(x){{}}f.scrollIntoView();f.elements.year.focus({{preventScroll:true}})}})}});
f.addEventListener('input',function(){{msg('')}});
f.addEventListener('submit',function(e){{e.preventDefault();if(sending)return;var x=f.elements,car=x.car.value.trim(),p=x.phone.value.replace(/\\D/g,'');
if(!x.year.value||!x.mile.value||!car)return msg(C.e1);
if(x.year.value==='old'||x.mile.value==='150up'){{try{{KR.track('Disqualified')}}catch(z){{}}return msg(C.r1)}}
if(PICK.test(car)){{try{{KR.track('Disqualified',{{reason:'pickup'}})}}catch(z){{}}return msg(C.r2)}}
if(p.indexOf('66')===0&&p.length>=11)p='0'+p.slice(2).replace(/^0/,'');if(!/^0[689]\\d{{8}}$/.test(p))return msg(C.e2);
sending=true;b.textContent=C.busy;b.disabled=true;
KR.lead({{brand:'ยี่ห้ออื่น',other:car+' ('+C.team+')',year:x.year.value,mile:x.mile.value,financed:!!x.fin.value,sell:x.sell.value,phone:p}},MILES).then(function(r){{
if(r&&r.ok&&r.t){{location.href='/'+C.k+'/photos/?t='+encodeURIComponent(r.t)+'&ref='+encodeURIComponent(r.ref||'')+'&lang='+C.k;return}}
sending=false;b.disabled=false;b.textContent=C.go;msg(C.e3)}})}});
}})();
</script>
</body>
</html>
'''


# ---- หน้าส่งรูป: ข้อความไทยบน /line/ -> (อังกฤษ, จีน) เรียงยาวไปสั้นตอนแทน ----
P = json.load(open(os.path.join(HERE, 'intl_photos.json'), encoding='utf-8'))
KEEP = ['เก็บลิงก์ถ่ายรูปรถของฉันไว้ (รหัส ', '(รหัส ', 'ส่งรูปครบ', 'ขายรถไว']   # คำที่บอทหลังบ้านอ่าน / ชื่อแบรนด์


def photos(k, s):
    i = T[k]['i']
    s = re.sub(r'(?m)(?<![:\'"])//(?=[^\n\'"`]*[\u0e00-\u0e7f])[^\n]*$', '', s)
    s = re.sub(r'(?m)(?<=[;}\]])\s{2,}//[^\n]*$', '', s)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = s.replace(KEEP[0], '@@KEEP@@')
    for th in sorted(P, key=len, reverse=True):
        assert th in s or any(th in o and o != th for o in P), ('หน้า /line/ เปลี่ยนข้อความแล้ว แก้ intl_photos.json', th)
        s = s.replace(th, P[th][i] if "'" in th else P[th][i].replace("'", '’'))
    s = s.replace('@@KEEP@@', KEEP[0]).replace('<html lang="th">', f'<html lang="{T[k]["code"]}">').replace("const q = 'via=liff&t='", f"const q = 'lang={k}&via=liff&t='").replace("location.pathname + '?t='", "'/line/?t='").replace('<a href="/">', f'<a href="/{k}/">')
    assert f'lang={k}&via=liff' in s
    left = s
    for w in KEEP: left = left.replace(w, '')
    bad = sorted({m.strip() for m in re.findall(r'[^\n\'"<>]*[\u0e00-\u0e7f][^\n\'"<>]*', left)})
    assert not bad, ('ยังมีข้อความไทยบนหน้าส่งรูป ' + k, bad)
    return s


def build(out, line_html, gtag, fonts, vfy):
    for k in T:
        os.makedirs(os.path.join(out, k, 'photos'), exist_ok=True)
        open(os.path.join(out, k, 'index.html'), 'w', encoding='utf-8').write(page(k, gtag, fonts, vfy))
        open(os.path.join(out, k, 'photos', 'index.html'), 'w', encoding='utf-8').write(photos(k, line_html))
