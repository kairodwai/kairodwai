// ด่านกันพัง 3 ภาษา (ติ๊ดสั่ง 26 ธ.ค. 2026 "อย่าให้พัง และคอยเช็กตลอด") · release.sh เรียกทุกครั้งก่อนขึ้นเว็บ
// ใช้: node src/tools/intl.js  (ต้องมี http.server 8090 ที่ root) → พิมพ์ INTL OK หรือ FAIL แล้ว exit 1 · ไม่ส่งข้อมูลเข้าระบบจริง
const { chromium, devices } = require('playwright'); const B = 'http://localhost:8090', TH = /[\u0e00-\u0e7f]/;
const bad = []; const ok = (c, m) => { if (!c) bad.push(m); };
const TAG = { en: 'ลูกค้าคุยอังกฤษ', zh: 'ลูกค้าคุยจีน' }, HL = ['th', 'en', 'zh-Hans', 'x-default'].join();
(async () => {
  const b = await chromium.launch();
  const mk = async w => { const c = await b.newContext(w < 500 ? { ...devices['iPhone 13'] } : { viewport: { width: w, height: 800 } }); const p = await c.newPage(); p.posts = []; p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
    await p.route('**/*', r => { const u = r.request().url(); if (u.includes('script.google.com')) { p.posts.push(JSON.parse(r.request().postData())); return r.fulfill({ json: { ok: true, t: 'tok1', ref: 'KR-9999' } }); } return u.startsWith(B) ? r.continue() : r.abort(); }); return p; };
  const heads = p => p.evaluate(() => [...document.querySelectorAll('link[hreflang][rel=alternate]')].map(x => x.hreflang).join());
  let p = await mk(390);
  await p.goto(B + '/'); ok(await heads(p) === HL, 'หน้าแรกป้ายภาษาไม่ครบ'); ok(await p.locator('footer a[href="/en/"]').count() && await p.locator('footer a[href="/zh/"]').count(), 'หน้าแรกไม่มีลิงก์ไปหน้าอังกฤษ/จีน');
  const sm = await (await p.request.get(B + '/sitemap.xml')).text(), ll = await (await p.request.get(B + '/llms.txt')).text();
  for (const k of ['en', 'zh']) {
    ok(sm.includes(`kairodwai.com/${k}/</loc>`), k + ' ไม่อยู่ใน sitemap'); ok(ll.includes(`kairodwai.com/${k}/`), k + ' ไม่อยู่ใน llms.txt');
    for (const w of [390, 1280]) {
      p = await mk(w); await p.goto(`${B}/${k}/`);
      ok(await heads(p) === HL, k + ' ป้ายภาษาไม่ครบ'); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${k} ล้นจอ ${w}`);
      ok((await p.locator('link[rel=canonical]').getAttribute('href')) === `https://kairodwai.com/${k}/`, k + ' canonical ผิด'); ok(!(await p.locator('meta[name=robots][content*=noindex]').count()), k + ' ติด noindex');
      ok(await p.locator('h1').count() === 1 && /FAQPage/.test(await p.content()), k + ' H1/FAQ หาย');
      ok(!(await p.locator('.cars img').evaluateAll(async xs => { const r = await Promise.all(xs.map(x => fetch(x.src).then(y => y.ok))); return r.includes(false) || xs.length < 4; })), k + ' รูปรถหาย');
      const go = () => p.click('form button');
      await go(); ok(await p.locator('.err').isVisible(), k + ' ฟอร์มว่างส่งผ่านได้');
      await p.selectOption('[name=year]', '2021'); await p.selectOption('[name=mile]', '30000'); await p.fill('[name=phone]', '+66 81 234 5678'); await p.fill('[name=car]', 'Isuzu D-Max'); await go(); ok(!p.posts.length, k + ' รับกระบะ');
      await p.fill('[name=car]', 'Honda City'); await p.selectOption('[name=year]', 'old'); await go(); ok(!p.posts.length, k + ' รับรถเก่ากว่า 2016');
      await p.selectOption('[name=year]', '2021'); await go(); await p.waitForURL('**/photos/**', { timeout: 8000 }).catch(() => bad.push(k + ' ส่งฟอร์มแล้วไม่ไปหน้าส่งรูป'));
      const L = p.posts[0] || {}; ok(L.type === 'lead' && L.car === `Honda City (${TAG[k]})` && L.phone === '0812345678' && L.page === `/${k}/` && L.year === '2021', k + ' ข้อมูลลีดผิด ' + JSON.stringify(L));
      await p.waitForTimeout(400); ok(!TH.test(await p.locator('body').innerText()), k + ' หน้าส่งรูปมีภาษาไทยหลุด');
      await p.goto(`${B}/?lang=${k}&via=liff&t=tok1&ref=KR-9999`); await p.waitForURL(`**/${k}/photos/**`, { timeout: 5000 }).catch(() => bad.push(k + ' เปิดในไลน์แล้วไม่ไปหน้าส่งรูปภาษานั้น'));
      ok(await p.locator('#grid .slot').count() === 6, k + ' ช่องส่งรูปไม่ครบ'); ok(!p.errs.length, k + ' JS error ' + p.errs); await p.context().close();
    }
  }
  p = await mk(390); await p.goto(B + '/?t=a&ref=KR-1'); await p.waitForURL('**/line/**', { timeout: 5000 }).catch(() => {}); ok(new URL(p.url()).pathname === '/line/', 'ลูกค้าไทยไม่ไปหน้า /line/');
  await b.close(); console.log(bad.length ? 'FAIL: ' + [...new Set(bad)].join(' | ') : 'INTL OK'); process.exit(bad.length ? 1 : 0);
})().catch(e => { console.log('FAIL:', e.message); process.exit(1); });
