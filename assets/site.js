/* ขายรถไว — ส่งฟอร์มเข้าระบบ + เก็บที่มาของลูกค้า (แอดไหน) */
(function () {
  var isRoot = location.pathname === '/' || location.pathname === '/index.html';
  var liffState = new URLSearchParams(location.search).get('liff.state');   // LIFF app "kairodwai-web" เปิดมาที่ root พร้อม liff.state → ให้ SDK แปลงเป็น URL จริง (/?via=liff&…) เอง ห้าม redirect แทรก
  // ลิงก์เก่าจากปุ่มในไลน์ (index.html?v=9) และลิงก์ "ถ่ายรูปต่อ" (t=…) ส่งไปหน้าถ่ายรูป
  if (isRoot && !liffState && /[?&](v=|t=)/.test(location.search)) { var lg = /[?&]lang=(en|zh)\b/.exec(location.search); location.replace((lg ? '/' + lg[1] + '/photos/' : '/line/') + location.search); return; }
  var API = 'https://script.google.com/macros/s/AKfycbxNPhptcN66kGl4Bm6eiwsQSp-TrAnTsCn3GDosZFSn0Q5XYKdPozMqyXEBrHLWrxS_/exec';
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); });   // ลูกค้าไม่ต้องเห็นป๊อปอัป 'ติดตั้งแอป' — ทีมติดตั้งได้ที่ /app/
  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid', 'gclid', 'gbraid', 'wbraid', 'ttclid'];   // gbraid/wbraid = รหัสคลิก Google บน iOS ที่ไม่มี gclid
  // เปิดในไลน์ผ่าน LIFF app "kairodwai-web" (endpoint = https://kairodwai.com/) → รู้ตัวตนไลน์ตั้งแต่จอแรก ไม่ต้อง Add LINE/ส่งรหัสทีหลัง
  var LIFF_WEB_ID = window.KR_LIFF_ID || '';   // ค่าจริงใส่ใน build.py (KR_LIFF_ID) — ว่าง = โหมดเว็บธรรมดา
  var VIA_LIFF = (/[?&]via=liff(&|$)/.test(location.search) || (isRoot && !!liffState)) && !!LIFF_WEB_ID;
  var LINE_ME = null;   // { uid, name } หลัง liff.getProfile()
  var webMode = function () { VIA_LIFF = false; document.documentElement.classList.remove('via-liff'); };   // ไม่ได้อยู่ในแอปไลน์จริง → กลับเป็นเว็บธรรมดา (ไม่บังคับล็อกอิน)
  if (VIA_LIFF) {
    document.documentElement.classList.add('via-liff');
    var sdk = document.createElement('script'); sdk.src = 'https://static.line-scdn.net/liff/edge/2/sdk.js';
    sdk.onload = function () {
      liff.init({ liffId: LIFF_WEB_ID }).then(function () {
        if (liffState) return;                                   // SDK กำลังพาไป URL จริงจาก liff.state
        if (!liff.isInClient() && !liff.isLoggedIn()) { webMode(); return; }
        return liff.getProfile().then(function (p) { LINE_ME = { uid: p.userId, name: p.displayName || '' }; store('kr_line', JSON.stringify(LINE_ME)); });
      }).catch(function (e) { webMode(); try { console.warn('liff', e); } catch (x) {} });
    };
    sdk.onerror = webMode;
    document.head.appendChild(sdk);
    // คนจากโฆษณารู้แล้วว่าเรารับซื้อรถ → เปิดมาให้เห็นกล่องคำถาม "พร้อมขายรถตอนนี้ไหม?" เลย
    window.addEventListener('load', function () { setTimeout(function () { var f = document.querySelector('form'); if (f) window.scrollTo({ top: f.getBoundingClientRect().top + window.scrollY - 16 }); }, 500); });
  }

  function store(k, v) { try { if (v == null) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  // จำที่มาจากคลิกแอดล่าสุด (last paid click — แบบที่ Google/Meta นับ) ไว้ 30 วัน; เปิดตรงๆ ไม่มีพารามิเตอร์ = ไม่ทับ
  try { var old = JSON.parse(store('kr_src') || 'null'); if (old && (!old.at || Date.now() - old.at > 7 * 864e5)) localStorage.removeItem('kr_src'); } catch (e) {}   // เกิน 7 วัน = ทิ้ง (แบบ Meta นับคลิก 7 วัน; Moss 6 ธ.ค.)
  // เข้ามาแบบไม่มีที่มาเลย (เบราว์เซอร์/แอปตัด referrer) = จดหน้าแรกที่เข้า + แอปที่เปิด ไว้ แทนปล่อยว่าง (d:1 = เดาจากหน้าแรก ไม่ใช่ที่มาจริง; ที่มาจริงรอบหลังทับได้)
  function inApp() { var u = navigator.userAgent || ''; return /Line\//i.test(u) ? 'line' : /FBAN|FBAV|FB_IAB/i.test(u) ? 'facebook' : /Instagram/i.test(u) ? 'instagram' : /TikTok|musical_ly|BytedanceWebview/i.test(u) ? 'tiktok' : /GSA\//i.test(u) ? 'google-app' : ''; }
  var cur = null; try { cur = JSON.parse(store('kr_src') || 'null'); } catch (e) {}
  var hasReal = !!(cur && !cur.d);
  var q = new URLSearchParams(location.search), src = {};
  KEYS.forEach(function (k) { if (q.get(k)) src[k] = q.get(k).slice(0, 200); });
  if (Object.keys(src).length) {
    src.landing = location.pathname; src.ref = document.referrer.slice(0, 200); src.at = Date.now(); if (VIA_LIFF) src.via = 'liff';
    store('kr_src', JSON.stringify(src));
  } else if (document.referrer && document.referrer.indexOf(location.host) < 0 && (!hasReal || /\/\/(www\.)?(google|bing|yahoo|duckduckgo)\.|android-app:\/\/com\.google\.|chatgpt\.com|perplexity\.ai|gemini\.google/.test(document.referrer))) {
    // ค้นเจอเองรอบใหม่ (Google/AI) ทับคลิกแอดเก่า — แบบ GA นับ "คลิกล่าสุดที่ไม่ใช่เข้าตรง" (last non-direct click)
    store('kr_src', JSON.stringify({ ref: document.referrer.slice(0, 200), landing: location.pathname, at: Date.now() }));
  } else if (!cur) {
    store('kr_src', JSON.stringify({ d: 1, ref: '', landing: location.pathname, at: Date.now(), app: inApp() }));
  }

  var STD = ['Lead', 'Contact', 'ViewContent', 'CompleteRegistration', 'SubmitApplication'];
  function track(name, data, eid) {
    try { if (window.fbq) window.fbq(STD.indexOf(name) >= 0 ? 'track' : 'trackCustom', name, data || {}, eid ? { eventID: eid } : undefined); } catch (e) {}
    try { if (window.gtag) window.gtag('event', name, data || {}); } catch (e) {}
  }

  // Advanced matching (Meta) + Enhanced conversions (Google): ส่งเบอร์ให้แพลตฟอร์มจับคู่ผู้ใช้ — ตัว SDK hash (SHA-256) ก่อนส่งเอง
  function matchUser(phone) {
    var d = String(phone || '').replace(/\D/g, ''); if (d.charAt(0) === '0') d = '66' + d.slice(1); if (d.length < 11) return;
    try { if (window.fbq && window.KR_PX) window.fbq('init', window.KR_PX, { ph: d, country: 'th' }); } catch (e) {}
    try { if (window.gtag) window.gtag('set', 'user_data', { phone_number: '+' + d }); } catch (e) {}
  }

  function lead(st, MILES) {
    var mile = st.mile ? ((MILES.find(function (m) { return m[0] === st.mile; }) || [0, ''])[1] + ' กม.') : '';
    var car = [st.brand === 'ยี่ห้ออื่น' ? (st.other || 'ยี่ห้ออื่น') : st.brand, st.model === 'รุ่นอื่น' ? st.other : st.model,
      st.trim && st.trim !== 'ไม่แน่ใจรุ่นย่อย' ? (st.model && st.trim.indexOf(st.model + ' ') === 0 ? st.trim.slice(st.model.length + 1) : st.trim) : ''].filter(Boolean).join(' ');
    var fin = st.financed ? ['ยังผ่อนอยู่', st.price ? 'ราคาซื้อ ' + st.price : '', st.term ? 'สัญญา ' + st.term : '',
      st.paid ? 'ผ่อนแล้ว ' + st.paid + ' งวด' : '', st.monthly ? 'งวดละ ' + st.monthly : ''].filter(Boolean).join(' · ') : 'ไม่ติดไฟแนนซ์';
    var when = { ready: 'พร้อมขายทันที (1-7 วัน)', now: 'ตอนนี้', '7d': 'ภายใน 7 วัน', month: 'ภายในเดือนนี้' }[st.sell] || '';
    var s = null; try { s = JSON.parse(store('kr_src') || 'null'); } catch (e) {}
    var body = { type: 'lead', car: car, year: st.year, mile: mile, finance: fin, when: when, phone: st.phone,
      page: location.pathname, src: s ? JSON.stringify(s) : '' };
    try {   // Meta CAPI: ส่ง _fbp/_fbc + user agent ให้หลังบ้านใช้จับคู่ (เพิ่ม Event Match Quality)
      var ck = function (n) { var m = document.cookie.match('(?:^|; )' + n + '=([^;]*)'); return m ? decodeURIComponent(m[1]) : ''; };
      body.fbp = ck('_fbp'); body.fbc = ck('_fbc') || (s && s.fbclid ? 'fb.1.' + (s.at || Date.now()) + '.' + s.fbclid : ''); body.ua = navigator.userAgent;
    } catch (e) {}
    if (LINE_ME && LINE_ME.uid) { body.uid = LINE_ME.uid; body.lname = LINE_ME.name; }   // เปิดในไลน์: ผูกลีดกับไลน์เค้าตั้งแต่กรอกฟอร์ม
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
    return fetch(API, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(body), signal: ctl ? ctl.signal : undefined })
      .then(function (r) { return r.json(); })
      .then(function (r) {
        clearTimeout(timer);
        if (r && r.ok) {
          matchUser(st.phone); track('Lead', { content_name: car }, r.t ? 'lead_' + r.t : undefined);
          // Google Ads conversion "ส่งฟอร์มให้เบอร์" — transaction_id = ลีดเดิมไม่นับซ้ำ
          try { if (window.gtag && window.KR_AW_LEAD) window.gtag('event', 'conversion', { send_to: window.KR_AW_LEAD, value: 500, currency: 'THB', transaction_id: r.ref || r.t || '' }); } catch (e) {}
        }
        return r;
      })
      .catch(function () { clearTimeout(timer); return null; });
  }

  window.KR = { lead: lead, track: track, get viaLiff() { return VIA_LIFF; } };
})();


/* คลิป: เลื่อนถึงแล้วเล่นเองแบบปิดเสียง เลื่อนพ้นแล้วหยุด · กด "เปิดเสียง" = เริ่มใหม่พร้อมเสียง · คนกดหยุดเอง/เปิดโหมดประหยัดเน็ต/ลดการเคลื่อนไหว = ไม่เล่นเอง (มอส 30 ธ.ค. 69) */
(function () {
  if (!window.IntersectionObserver) return;
  var c = navigator.connection || {}, still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var off = still || c.saveData || /2g/.test(c.effectiveType || '');
  function setup(v) {
    if (v._auto) return; v._auto = true;
    var btn = v.parentNode.querySelector('[data-snd]'), seen = false, ours = false, stop = off, sound = false;
    function pill() { if (btn) btn.hidden = !(v.muted && !v.paused && !sound); }
    function go() { if (stop || !seen || !v.paused || document.hidden) return; if (!sound) { v.muted = true; v.loop = true; } var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    function halt() { if (!v.paused) { ours = true; v.pause(); } }
    v.addEventListener('play', function () { ours = false; stop = false; pill(); });
    v.addEventListener('pause', function () { if (!ours && !v.ended) stop = true; ours = false; pill(); });
    v.addEventListener('ended', function () { stop = true; });
    v.addEventListener('volumechange', function () { if (!v.muted) { sound = true; v.loop = false; } pill(); });
    if (btn) btn.addEventListener('click', function () { sound = true; v.loop = false; v.muted = false; v.currentTime = 0; stop = false; var p = v.play(); if (p && p.catch) p.catch(function () {}); pill(); });
    new IntersectionObserver(function (es) { seen = es[es.length - 1].intersectionRatio >= 0.5; if (seen) go(); else if (es[es.length - 1].intersectionRatio < 0.2) halt(); }, { threshold: [0, 0.2, 0.5] }).observe(v);
    document.addEventListener('visibilitychange', function () { if (document.hidden) halt(); else go(); });
  }
  function scan() { [].forEach.call(document.querySelectorAll('video[data-auto]'), setup); }
  scan(); new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
})();

/* เครื่องคิดเลขในหน้าคู่มือ (/guide/transfer-fee/, /guide/car-tax/) — ฟังจาก document เพราะ dc.js วาดหน้าใหม่ทั้งหน้า */
(function () {
  function num(id) { var e = document.getElementById(id); return e ? Number(String(e.value).replace(/[^\d.]/g, '')) || 0 : 0; }
  function out(id, v) { var e = document.getElementById(id); if (e) e.textContent = v; }
  function baht(n) { return Math.round(n).toLocaleString('th-TH') + ' บาท'; }
  function calc() {
    if (document.getElementById('kr-tf-value')) {
      var v = num('kr-tf-value'), plate = document.getElementById('kr-tf-plate');
      var stamp = Math.ceil(v / 200), extra = plate && plate.checked ? 200 : 0;
      out('kr-tf-stamp', baht(stamp)); out('kr-tf-plate-out', baht(extra));
      out('kr-tf-total', v ? baht(5 + 100 + stamp + extra) : '-');
    }
    if (document.getElementById('kr-tax-cc')) {
      var cc = num('kr-tax-cc'), reg = num('kr-tax-year');
      var base = Math.min(cc, 600) * 0.5 + Math.max(0, Math.min(cc, 1800) - 600) * 1.5 + Math.max(0, cc - 1800) * 4;
      var now = new Date().getFullYear() + 543;
      if (reg && reg < 2400) reg += 543;   // กรอกปี ค.ศ. มาก็รับ
      var n = reg ? now - reg + 1 : 1, cut = n >= 10 ? 50 : n >= 6 ? (n - 5) * 10 : 0;
      out('kr-tax-base', cc ? baht(base) : '-');
      out('kr-tax-cut', cut ? 'ลด ' + cut + '% (ปีที่ ' + n + ')' : 'ยังไม่ได้ลด (ปีที่ ' + n + ')');
      out('kr-tax-total', cc ? baht(base * (100 - cut) / 100) : '-');
    }
  }
  document.addEventListener('input', calc);
  document.addEventListener('change', calc);
})();

/* "ถาม 3 ข้อนี้ก่อน" ในหน้าคู่มือ (sell.py ASK) — ฟังจาก document เหมือนเครื่องคิดเลข */
(function () {
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-ask]'); if (!b) return;
    var box = b.closest('.kr-ask');
    b.parentNode.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    var on = [].slice.call(box.querySelectorAll('[aria-pressed=true]')), yes = on.filter(function (x) { return /y$/.test(x.getAttribute('data-ask')); }).length;
    document.getElementById('kr-ask-r').textContent = on.length < 3 ? 'เหลืออีก ' + (3 - on.length) + ' ข้อ'
      : yes === 3 ? 'ตอบชัดครบ 3 ข้อ คุยต่อได้' : 'ยังไม่ชัด ' + (3 - yes) + ' ข้อ ถามให้จบก่อนส่งมอบรถ';
  });
})();

/* แถบปุ่มล่างมือถือในหน้าคู่มือ (sell.py BAR): โชว์เมื่อเลื่อนพ้นฟอร์มแล้ว ซ่อนเมื่อถึงแถบแอดไลน์ท้ายหน้าหรือกำลังพิมพ์ */
(function () {
  var wait = 0;
  function upd() {
    wait = 0;
    var bar = document.querySelector('.kr-bar'), top = bar && document.getElementById('top'), end = bar && document.querySelector('section[aria-label="ติดต่อ"]');
    var f = document.activeElement, typing = f && /^(INPUT|SELECT|TEXTAREA)$/.test(f.tagName);
    document.documentElement.classList.toggle('kr-bar-on', !!(top && end && !typing && top.getBoundingClientRect().bottom < 0 && end.getBoundingClientRect().top > window.innerHeight));
  }
  function ask() { if (!wait) wait = requestAnimationFrame(upd); }
  ['scroll', 'resize'].forEach(function (n) { addEventListener(n, ask, { passive: true }); });
  ['focusin', 'focusout'].forEach(function (n) { document.addEventListener(n, ask); });
})();
