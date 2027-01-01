// รูปแนวนอน 1280x720 ของคลิป (ใส่ใน VideoObject กับ sitemap ให้ Google โชว์แล้วอ่านออก)
// คำต้องจบเหนือ y=460 เพราะป้ายเวลาของ Google ทับมุมล่างซ้าย (25 Grams เจอ 1 ม.ค. 2027)
// ใช้: node src/tools/clip/thumb_wide.js <slug> <บรรทัด 1> <บรรทัด 2> <รูปคนตัดพื้น.png> · รูปคนตัดจากปกจริง ห้ามให้ AI แตะคน
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const [slug, l1, l2, cut] = process.argv.slice(2), R = path.join(__dirname, '../../..');
const b64 = (f, t) => `data:${t};base64,` + fs.readFileSync(f).toString('base64'), F = path.join(R, 'src/site-src/fonts');
const face = (w, s) => `@font-face{font-family:K;font-weight:${w};src:url(${b64(`${F}/kanit-${s}-${w}-normal.woff2`, 'font/woff2')});unicode-range:${s === 'thai' ? 'U+0E00-0E7F' : 'U+0000-00FF'}}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.setContent(`<style>${face(700, 'thai')}${face(700, 'latin')}*{margin:0}body{width:1280px;height:720px;background:#2BD071;position:relative;overflow:hidden;font-family:K;font-weight:700;color:#141414}
  #t{position:absolute;left:64px;top:124px;height:328px;display:flex;flex-direction:column;justify-content:center;white-space:nowrap}#t div{line-height:1.45}#m{position:absolute;right:0;bottom:0;height:680px}
  #l{position:absolute;left:64px;top:40px;height:44px;background:#fff;border-radius:16px;padding:12px 20px}</style><img id=l src="${b64(R + '/src/site-src/logo.png', 'image/png')}"><div id=t><div id=a>${l1}</div><div id=b style="color:#fff;background:#141414;border-radius:24px;padding:0 32px;align-self:flex-start">${l2}</div></div><img id=m src="${b64(cut, 'image/png')}">`);
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode()));
    const room = m.getBoundingClientRect().left - 64 - 32; for (const e of [a, b]) { let s = 150; do e.style.fontSize = s + 'px', s -= 2; while (s > 112 || e.scrollWidth > room || e.getBoundingClientRect().width > room); } });
  await p.screenshot({ path: path.join(R, `video/rub-sue-rot-${slug}-wide.jpg`), type: 'jpeg', quality: 86 });
  await b.close();
})();
