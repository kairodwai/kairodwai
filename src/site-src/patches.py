"""ปรับดีไซน์ให้ใช้งานจริง: ขอราคา -> ส่งเข้าระบบ -> ถ่ายรูปผ่านเว็บ (ไม่มีทางลัดไปไลน์ก่อนส่งรูป)"""
import sell
import re

CAM = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex-shrink: 0;"><path d="M4 8h3l2-3h6l2 3h3v11H4z"></path><circle cx="12" cy="13" r="3.5"></circle></svg>'

NEW_SENT = '''<sc-if value="{{ refNo }}" hint-placeholder-val="{{ false }}">
<span style="font-size: 15px; color: #3D3B37;">รหัสอ้างอิง <b style="font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 17px; color: #141414; letter-spacing: 0.5px;">{{ refNo }}</b></span>
</sc-if>
<sc-if value="{{ photoHref }}" hint-placeholder-val="{{ true }}">
<div style="align-self: stretch; display: flex; flex-direction: column; gap: 10px;">
<a href="{{ photoHref }}" style="display: flex; align-items: center; justify-content: center; gap: 10px; height: 56px; border-radius: 28px; background: #141414; text-decoration: none; font-family: 'Kanit', sans-serif; font-weight: 500; font-size: 18px; color: #FFFFFF;">''' + CAM + '''<span>ถ่ายรูปรถ 5 มุม ได้ราคาไวขึ้น</span></a>
<span style="font-size: 14px; color: #55534E;">ถ่ายจากมือถือได้เลย ใช้เวลาราว 2 นาที รูปส่งถึงทีมทันที</span>
</div>
</sc-if>
'''


HDR_OLD = '''<span style="font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 24px; line-height: 1.1; letter-spacing: 0.5px; white-space: nowrap;">ขายรถไว</span>'''
HDR_NEW = '''<img src="/img/logo.png" alt="ขายรถไว" width="444" height="120" style="display: block; height: 30px; width: auto; align-self: flex-start;">'''
FTR_OLD = '''<span style="font-family: 'Kanit', sans-serif; font-size: 22px; font-weight: 600; color: #F5F4F0;">ขายรถไว</span>'''
FTR_NEW = '''<img src="/img/logo-light.png" alt="ขายรถไว" width="444" height="120" style="display: block; height: 26px; width: auto; align-self: flex-start;">'''

# ---- เงื่อนไขเมื่อกดปุ่มแอดไลน์: แผ่นเด้งทันที (bottom sheet) แล้วเลื่อนการ์ดมากลางจอ ----
LINE_SHEET = '''<sc-if value="{{ lineSheet }}" hint-placeholder-val="{{ false }}">
<div class="kr-ov" onClick="{{ sheetClose }}"></div>
<div class="kr-sheet" role="dialog" aria-modal="true" aria-labelledby="kr-sheet-t">
<span class="kr-grab" aria-hidden="true"></span>
<div style="display: flex; align-items: center; gap: 12px; color: #06C755;">__SVG36__<h2 id="kr-sheet-t" style="margin: 0; font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 20px; line-height: 1.3; color: #141414;">แอดไลน์ได้หลังกรอกข้อมูลรถ</h2></div>
<p style="margin: 0; font-size: 16px; line-height: 1.6; color: #3D3B37;">กรอกข้อมูลรถ 3 ขั้นตอน ใช้เวลาไม่ถึง 1 นาที แล้วไลน์จะเปิดให้คุยกับทีมได้ทันที ทีมตอบราคาได้เลยไม่ต้องถามซ้ำ</p>
<div style="display: flex; flex-direction: column; gap: 8px;">
<button type="button" onClick="{{ sheetGo }}" style="height: 56px; border: 0; border-radius: 28px; font-family: 'Kanit', sans-serif; font-size: 17px; font-weight: 500; background: #141414; color: #FFFFFF; cursor: pointer;">กรอกข้อมูลรถง่ายๆ เพียง 3 ขั้นตอน</button>
<button type="button" onClick="{{ sheetClose }}" style="height: 44px; border: 0; background: transparent; font-family: inherit; font-size: 15px; font-weight: 500; color: #55534E; cursor: pointer;">ไว้ก่อน</button>
</div>
</div>
</sc-if>
'''

# ---- คนที่กรอกข้อมูลไว้แล้วแต่ยังไม่ได้ถ่ายรูป (จำไว้ในเครื่อง 7 วัน): กลับมาแล้วพาต่อ ----
RESUME = '''<sc-if value="{{ resumeOn }}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-direction: column; gap: 24px;">
<div style="display: flex; flex-direction: column; gap: 8px;">
<span style="font-size: 14px; font-weight: 500; color: #0B7A36;">ส่งข้อมูลรถไว้แล้ว · รหัส {{ resumeRef }}</span>
<h2 style="margin: 0; font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 24px; line-height: 1.3; text-wrap: balance;">เหลือแค่ถ่ายรูปรถ</h2>
<p style="margin: 0; font-size: 15px; line-height: 1.6; color: #3D3B37;">ถ่ายครบ 5 มุม แล้วแอดไลน์คุยราคากับทีมงานได้เลย รูปที่ถ่ายไว้แล้วยังอยู่ครบ</p>
</div>
<div style="display: flex; flex-direction: column; gap: 8px;">
<a href="{{ resumeHref }}" style="display: flex; align-items: center; justify-content: center; height: 56px; border-radius: 28px; background: #141414; text-decoration: none; font-family: 'Kanit', sans-serif; font-size: 16px; font-weight: 500; color: #FFFFFF;">ถ่ายรูปรถต่อ</a>
<div style="display: flex; justify-content: center;">
<button type="button" onClick="{{ resumeReset }}" style="height: 44px; padding: 0 16px; border: 0; background: transparent; font-family: inherit; font-size: 14px; color: #75736C; cursor: pointer;">ขายรถคันอื่น เริ่มใหม่</button>
</div>
</div>
</div>
</sc-if>
'''

# ---- หน้าคัดกรองก่อนเข้าฟอร์ม: พร้อมขายไหม (กดปุ่มเดียว ไม่ต้องกรอก) ----
# "แค่มาเช็คราคา" ต้องกดค้าง 0.7 วิ (กันมือลั่น ไม่มีคำใบ้) -> หน้าแดงเต็มจอ บอกเหตุผล 3 ข้อ ไม่มีเบอร์/ไลน์ ไม่มีปุ่มเปลี่ยนใจ จำไว้ในเครื่อง 24 ชม. (ล้างด้วย ?kr=reset)
NUM = '''<span style="flex-shrink: 0; width: 28px; height: 28px; border-radius: 50%; border: 1px solid rgba(255,255,255,0.7); display: flex; align-items: center; justify-content: center; font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 14px; line-height: 1;">'''
GATE = '''<sc-if value="{{ gateOn }}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-direction: column; gap: 24px;">
<div style="display: flex; flex-direction: column; gap: 8px;">
<span style="font-size: 14px; font-weight: 500; color: #0B7A36;">ขายง่ายๆ ใน 3 ขั้นตอน · ใช้เวลาไม่ถึง 1 นาที</span>
<h2 style="margin: 0; font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 24px; line-height: 1.3; text-wrap: balance;">พร้อมขายรถตอนนี้ไหม?</h2>
<p style="margin: 0; font-size: 15px; line-height: 1.6; color: #3D3B37;">ทีมไปดูรถถึงบ้าน ประเมินเสร็จรับเงินทันที</p>
</div>
<div style="display: flex; flex-direction: column; gap: 8px;">
<button type="button" onClick="{{ readyYes }}" style="height: 56px; padding: 0 12px; border: 0; border-radius: 28px; white-space: nowrap; font-family: 'Kanit', sans-serif; font-size: 16px; font-weight: 500; background: #141414; color: #FFFFFF; cursor: pointer;">รถพร้อมขายทันที (ภายใน 1-7 วันนี้)</button>
<div style="display: flex; justify-content: center;">
<button type="button" onPointerDown="{{ holdStart }}" onPointerUp="{{ holdEnd }}" onPointerLeave="{{ holdEnd }}" onPointerCancel="{{ holdEnd }}" onContextMenu="{{ noMenu }}" onKeyDown="{{ holdKey }}" onKeyUp="{{ holdKey }}" aria-label="ยังไม่พร้อมขาย แค่มาเช็คราคาเฉยๆ (กดค้างไว้)" style="position: relative; overflow: hidden; height: 44px; padding: 0 16px; border: 0; border-radius: 22px; background: transparent; font-family: inherit; font-size: 14px; font-weight: 400; color: #75736C; cursor: pointer; touch-action: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; -webkit-tap-highlight-color: transparent;">
<span aria-hidden="true" style="position: absolute; left: 0; top: 0; bottom: 0; border-radius: 22px; background: #DEDBD3; {{ holdBar }}"></span>
<span style="position: relative;">ยังไม่พร้อมขาย แค่มาเช็คราคาเฉยๆ</span>
</button>
</div>
</div>
</div>
</sc-if>
<sc-if value="{{ notReady }}" hint-placeholder-val="{{ false }}">
<div role="dialog" aria-modal="true" aria-labelledby="kr-no-title" style="position: fixed; inset: 0; z-index: 9999; background: #B3121B; color: #FFFFFF; display: flex; overflow-y: auto; -webkit-overflow-scrolling: touch;">
<div style="margin: auto; width: 100%; max-width: 560px; box-sizing: border-box; padding: calc(40px + env(safe-area-inset-top, 0px)) 24px calc(40px + env(safe-area-inset-bottom, 0px)); display: flex; flex-direction: column; gap: 32px;">
<img src="/img/logo-light.png" alt="ขายรถไว" width="444" height="120" style="display: block; height: 28px; width: auto; align-self: flex-start;">
<div style="display: flex; flex-direction: column; gap: 12px;">
<h2 id="kr-no-title" style="margin: 0; font-family: 'Kanit', sans-serif; font-weight: 600; font-size: 34px; line-height: 1.2;">วันนี้เรายังไม่ประเมินราคาให้</h2>
<p style="margin: 0; font-size: 17px; line-height: 1.6; opacity: 0.92;">ไม่ใช่ไม่อยากช่วย แต่ราคาที่ให้ตอนคุณยังไม่พร้อมขาย จะทำให้คุณเสียประโยชน์เอง</p>
</div>
<ol style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 16px;">
<li style="display: flex; gap: 16px; align-items: flex-start;">''' + NUM + '''1</span><span style="font-size: 16px; line-height: 1.6;">ราคารถขึ้นลงทุกวัน ตัวเลขวันนี้ไม่ใช่ตัวเลขของวันที่คุณขายจริง</span></li>
<li style="display: flex; gap: 16px; align-items: flex-start;">''' + NUM + '''2</span><span style="font-size: 16px; line-height: 1.6;">เราตีราคาจากการดูรถจริงถึงบ้าน ไม่ใช่จากข้อมูลบนหน้าจอ</span></li>
<li style="display: flex; gap: 16px; align-items: flex-start;">''' + NUM + '''3</span><span style="font-size: 16px; line-height: 1.6;">ราคาที่เราให้ ต้องเป็นราคาที่รับเงินได้ทันที ไม่ใช่ราคาเอาไว้เทียบ</span></li>
</ol>
<div style="border-top: 1px solid rgba(255,255,255,0.3); padding-top: 24px; display: flex; flex-direction: column; gap: 16px;">
<p style="margin: 0; font-size: 16px; line-height: 1.6;">วันที่พร้อมขาย กลับมาที่นี่ได้เลย ทีมไปดูรถถึงบ้าน ประเมินฟรี ตรวจเสร็จโอนเงินทันที</p>
<p style="margin: 0; font-size: 14px; line-height: 1.6; opacity: 0.75;">หน้านี้จะเปิดให้กรอกข้อมูลอีกครั้งในวันพรุ่งนี้</p>
</div>
</div>
</div>
</sc-if>
'''

# ---- แถบขั้นตอนแบบเลข 1-2-3 (ขั้นที่ผ่านแล้วเป็นติ๊กเขียว) แทนเส้นบางๆ ----
SEG_OLD = '''<div style="display: flex; gap: 6px;" aria-hidden="true">
<span style="flex: 1 1 0; height: 4px; border-radius: 2px; background: #141414;"></span>
<span style="flex: 1 1 0; height: 4px; border-radius: 2px; {{ seg2 }}"></span>
<span style="flex: 1 1 0; height: 4px; border-radius: 2px; {{ seg3 }}"></span>
</div>'''
SEG_NEW = '''<div style="display: flex; align-items: center; gap: 8px;" aria-hidden="true">
<span style="{{ dot1 }}">{{ dot1Txt }}</span>
<span style="flex: 1 1 0; height: 2px; border-radius: 1px; {{ ln1 }}"></span>
<span style="{{ dot2 }}">{{ dot2Txt }}</span>
<span style="flex: 1 1 0; height: 2px; border-radius: 1px; {{ ln2 }}"></span>
<span style="{{ dot3 }}">3</span>
</div>'''

LOGIC_VALS = '''    const DOT = 'width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; font-family: \\'Kanit\\', sans-serif; font-weight: 600; font-size: 16px; line-height: 1; ';
    const DONE = 'background: #06C755; color: #FFFFFF;', ACTIVE = 'background: #141414; color: #FFFFFF;', TODO = 'background: #E9E6DF; color: #55534E;';
    const LN_ON = 'background: #06C755;', LN_OFF = 'background: #DEDBD3;';
    const trk = (n) => { try { window.KR.track(n); } catch (e) {} };
    const quit = () => { this._hold = null; this.setState({ holding: false, ready: false, missing: false }); trk('NotReady'); try { localStorage.setItem('kr_noready', String(Date.now())); } catch (e) {} };
    const focusCard = () => setTimeout(() => { const f = document.querySelector('form'); if (!f) return; const r = f.getBoundingClientRect();
      if (r.height > innerHeight * 0.8) scrollTo({ top: r.top + scrollY - 16, behavior: 'smooth' }); else f.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 60);
    const sheetShut = () => { this.setState({ lineSheet: false }); document.body.style.overflow = ''; if (this._esc) { removeEventListener('keydown', this._esc); this._esc = null; } };
    const sheetOpen = () => { this.setState({ lineSheet: true }); document.body.style.overflow = 'hidden'; this._esc = (e) => { if (e.key === 'Escape') sheetShut(); }; addEventListener('keydown', this._esc); };
    const holdStart = (e) => { if (e && e.preventDefault) e.preventDefault(); if (this._hold) return; this._hold = setTimeout(quit, 700); this.setState({ holding: true }); };
    const holdEnd = () => { if (!this._hold) return; clearTimeout(this._hold); this._hold = null; this.setState({ holding: false }); };
    return {
      holdStart, holdEnd,
      holdKey: (e) => { if (e.key !== ' ' && e.key !== 'Enter') return; e.preventDefault(); if (e.type === 'keydown') { if (!e.repeat) holdStart(); } else holdEnd(); },
      noMenu: (e) => e.preventDefault(),
      lineSheet: !!st.lineSheet,
      holdBar: st.holding ? 'width: 100%; transition: width 0.7s linear;' : 'width: 0; transition: none;',
      resumeOn: !st.sent && !!st.resume && st.ready === null,
      resumeRef: st.resume ? st.resume.ref : '',
      resumeHref: st.resume ? '/line/?t=' + encodeURIComponent(st.resume.t) + '&ref=' + encodeURIComponent(st.resume.ref) : '',
      resumeReset: () => { try { localStorage.removeItem('kr_resume'); } catch (e) {} this.setState({ resume: null }); },
      gateOn: !st.sent && st.ready === null && !st.resume,
      notReady: !st.sent && st.ready === false,
      readyYes: () => { this.setState({ ready: true, missing: false, sell: 'ready' }); trk('ReadyToSell'); focusCard(); },
      readyNo: quit,
      dot1: DOT + (st.step > 1 ? DONE : ACTIVE), dot1Txt: st.step > 1 ? '\\u2713' : '1',
      dot2: DOT + (st.step > 2 ? DONE : st.step === 2 ? ACTIVE : TODO), dot2Txt: st.step > 2 ? '\\u2713' : '2',
      dot3: DOT + (st.step === 3 ? ACTIVE : TODO),
      ln1: st.step > 1 ? LN_ON : LN_OFF, ln2: st.step > 2 ? LN_ON : LN_OFF,
      refNo: st.refNo || '',
      photoHref: st.photoHref || '',
      brands:'''


def _rep1(body, old, new, tag):
    assert body.count(old) == 1, (tag, old[:60], body.count(old))
    return body.replace(old, new)


def common(body, full=None):
    # ท้ายเว็บทุกหน้า: ลิงก์หน้าจังหวัด + หน้ายี่ห้อ (บอทตามได้ทุกหน้า ไม่มีหน้ากำพร้า) — Moss 6 พ.ย. 69
    if '</footer>' in body and 'kr-foot-links' not in body:
        import provinces, brands
        L = lambda href, t: f'<a href="{href}" style="color: #D6D3CC;">{t}</a>'
        row = lambda head, links: ('<div style="display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: 14px; line-height: 1.6;">'
                                   f'<span style="font-weight: 600; color: #F5F4F0;">{head}</span>' + ''.join(links) + '</div>')
        foot = ('<div class="kr-foot-links" style="max-width: 1120px; margin: 0 auto; padding: 0 20px 48px; display: flex; flex-direction: column; gap: 12px; border-top: 1px solid #2A2A2A; padding-top: 24px;">'
                + row('พื้นที่ให้บริการ', [L(f'/{d["slug"]}/', d['h1']) for d in provinces.HUBS] + ([L('/#area-h', 'ดูทุกจังหวัด')] if len(provinces.P) > len(provinces.HUBS) else []))
                + row('รับซื้อตามยี่ห้อ', [L(f'/{d["slug"]}/', d['key']) for d in brands.B]) + '</div>\n')
        body = body.replace('</footer>', foot + '</footer>', 1).replace('padding: 48px 20px 56px;', 'padding: 48px 20px 32px;', 1)
    body = body.replace('<a href="Portfolio.dc.html" style="color: #D6D3CC;">ผลงานรับซื้อ</a>', '<a href="Main.dc.html" style="color: #D6D3CC;">รับซื้อรถมือสอง ถึงบ้าน</a>\n<a href="Portfolio.dc.html" style="color: #D6D3CC;">ผลงานรับซื้อ</a>', 1)   # SEO 18 พ.ย. 69: ลิงก์ภายในทุกหน้ากลับหน้าแรกด้วยคำ "รับซื้อรถมือสอง"
    body = body.replace('<a href="Finance.dc.html" style="color: #D6D3CC;">คู่มือขายรถติดไฟแนนซ์</a>', '<a href="Price.dc.html" style="color: #D6D3CC;">ประเมินราคารถ ออนไลน์ฟรี</a>\n<a href="Finance.dc.html" style="color: #D6D3CC;">คู่มือขายรถติดไฟแนนซ์</a>', 1)   # ลิงก์ภายในไปหน้าประเมินราคา (ทุกหน้า)
    body = body.replace('<a href="Privacy.dc.html" style="color: #D6D3CC;">นโยบายความเป็นส่วนตัว</a>', '<a href="Privacy.dc.html" style="color: #D6D3CC;">นโยบายความเป็นส่วนตัว</a>\n<a href="/en/" hreflang="en" lang="en" style="color: #D6D3CC;">Sell your car (English)</a>\n<a href="/zh/" hreflang="zh-Hans" lang="zh-Hans" style="color: #D6D3CC;">在泰国卖车（中文）</a>', 1)   # 26 ธ.ค. หน้าอังกฤษ/จีน (intl.py)
    body = body.replace('รูปรถ 4 มุม เลขไมล์ หน้าเล่มทะเบียน ทีมแจ้งช่วงราคาภายใน [กี่ชั่วโมง]', 'ถ่ายรูปรถ 5 มุมผ่านเว็บ ทีมโทรกลับพร้อมราคาภายใน 5 นาที (8:00–20:00)')
    body = re.sub(r'<span[^>]*>ตัวอย่าง · รอรูปจริง</span>', '', body)
    body = body.replace('ส่งรูปทางไลน์ได้ 24 ชม.', 'ส่งข้อมูลผ่านไลน์ได้ 24 ชม.')
    # โลโก้ตัวจริงแทนตัวหนังสือ หัวเว็บ + ท้ายเว็บ
    assert HDR_OLD in body and FTR_OLD in body, 'logo anchor missing'
    body = body.replace(HDR_OLD, HDR_NEW).replace(FTR_OLD, FTR_NEW)
    # ระบบสี: ดำ = หัวข้อ/เนื้อหา/ปุ่มหลัก, เขียว = จุดเดียวต่อส่วน (ป้ายจุดขาย, tagline, ไลน์, ความคืบหน้า)
    badge_old = 'height: 32px; padding: 0 14px; border-radius: 16px; background: #141414; color: #F5F4F0; font-size: 14px; font-weight: 500;">ยังผ่อนไม่หมดก็ขายได้</span>'
    body = body.replace(badge_old, 'height: 32px; padding: 0 14px; border-radius: 16px; background: #06C755; color: #0B1A10; font-family: \'Kanit\', sans-serif; font-size: 14px; font-weight: 500;">ยังผ่อนไม่หมดก็ขายได้</span>')
    body = body.replace('ยังผ่อนไม่หมด ก็ขายได้ถูกกฎหมาย', 'ยังผ่อนไม่หมด ก็ขายได้ถูกต้องตามกฎหมาย 100%')
    body = body.replace('>ยังไม่รับ<', '>ไม่ผ่านเกณฑ์<')
    body = body.replace('เลือกปีหรือไมล์ผิด? กดแก้ไข', 'กรอกข้อมูลผิด? กดแก้ไข')
    # เกณฑ์รับซื้อ: "ไมล์ไม่เกิน 150,000" (ติ๊กเขียว) -> "ไม่รับรถไมล์เกิน 150,000 กม." (กากบาทแดง)
    body = body.replace('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#1E7A3C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex-shrink: 0;"><path d="M5 12l5 5L20 7"></path></svg><span>ไมล์ไม่เกิน <strong style="font-weight: 600;">150,000</strong> กม.</span>',
                        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#A33A16" stroke-width="2.4" stroke-linecap="round" aria-hidden="true" style="flex-shrink: 0;"><path d="M6 6l12 12M18 6L6 18"></path></svg><span>ไม่รับรถ<strong style="font-weight: 600;">ไมล์เกิน 150,000 กม.</strong></span>')
    # ส่วนไฟแนนซ์: ไม่มีระบบเช็คราคาในเว็บ ปุ่ม "เช็คว่ารถคุณเหลือเงินเท่าไหร่" -> ลิงก์ไปคู่มือขายรถติดไฟแนนซ์แทน
    body = body.replace('<a href="#top" style="align-self: flex-start; display: inline-flex; align-items: center; height: 52px; padding: 0 24px; border-radius: 26px; background: #F5F4F0; color: #141414; text-decoration: none; font-weight: 600; font-size: 16px;">เช็คว่ารถคุณเหลือเงินเท่าไหร่',
                        '<a href="/finance/" style="align-self: flex-start; display: inline-flex; align-items: center; height: 52px; padding: 0 24px; border-radius: 26px; background: #F5F4F0; color: #141414; text-decoration: none; font-weight: 600; font-size: 16px;">ดูขั้นตอนขายรถติดไฟแนนซ์')
    # ไม่พร้อมขาย ไม่ให้แอด: เอาไอดีไลน์ท้ายเว็บออก
    body = re.sub(r'<span>LINE @kairodwai</span>\s*', '', body)
    body = body.replace('<a href="Privacy.dc.html" style="color: #D6D3CC;">นโยบายความเป็นส่วนตัว</a>', '<a href="/about/" style="color: #D6D3CC;">เกี่ยวกับเรา</a>\n<a href="Privacy.dc.html" style="color: #D6D3CC;">นโยบายความเป็นส่วนตัว</a>', 1)
    # ของปลอม/placeholder ห้ามขึ้นเว็บจริง: รีวิวลูกค้ายังไม่มีของจริง → ตัดทั้งเซกชัน
    # "รถที่รับซื้อล่าสุด" (หน้ายี่ห้อ/จังหวัด): มีรถจริงของยี่ห้อ/จังหวัดนั้น → ใส่การ์ดรูปจริง (portfolio.py) · ไม่มี → ตัดทั้งเซกชันเหมือนเดิม
    import portfolio
    cars = []
    if full:
        base, _, slug = full.partition('@')
        if base == 'Brand': cars = portfolio.by_brand(slug or 'toyota')
        if base == 'Province': cars = portfolio.by_prov(slug or 'chiang-mai')
    for marker in ('รีวิวจริงจาก Google ทุกอัน', '[เดือน ปี]'):
        i = body.find(marker)
        if i < 0: continue
        a = body.rfind('<section', 0, i); b = body.find('</section>', i)
        assert a >= 0 and b > i and '<section' not in body[a + 8:i], ('placeholder section', marker)
        if marker == '[เดือน ปี]' and cars:
            g0 = body.find('<div style="display: grid;', a); g1 = body.rfind('</article>', g0, b) + len('</article></div>')
            assert a < g0 < g1 < b and body[g1 - 6:g1] == '</div>', ('recent grid', full)
            is_prov = full.startswith('Province')
            body = body[:g0] + portfolio.carousel(cars, 'h3', portfolio.prov_meta if is_prov and (slug or 'chiang-mai') not in portfolio.NEAR else portfolio.brand_meta) + body[g1:]
            P = '<p style="margin: 0; font-size: 16px; line-height: 1.6; color: #55534E; ">{}</p>'
            if is_prov:   # ดีไซน์มี <p> ใต้หัวข้ออยู่แล้ว → แทนข้อความ · หัวข้อยังเป็น "เชียงใหม่" จากต้นแบบ (provinces.transform ไม่แตะเซกชันนี้) → ใส่ชื่อจังหวัดจริง
                import provinces
                short = provinces.BY[slug or 'chiang-mai']['short']
                near = portfolio.NEAR.get(slug or 'chiang-mai', [])
                h2 = 'รถที่รับซื้อในเชียงใหม่ล่าสุด'
                h2e = body.find('</h2>', a) + len('</h2>')
                assert body.count(h2, a, h2e) == 1, ('recent h2', full)
                body = body[:a] + body[a:h2e].replace(h2, f'รถที่รับซื้อใน{short}' + ('และจังหวัดใกล้เคียง' if near else 'ล่าสุด')) + body[h2e:]
                h2e = body.find('</h2>', a) + len('</h2>')
                p0 = body.find('<p ', h2e); p1 = body.find('</p>', p0) + len('</p>')
                gs = [x for x in (body.find('<div style="display: grid;', a), body.find('<div class="kc"', a)) if x >= 0]
                assert gs and h2e <= p0 < p1 < min(gs), ('recent intro', full)
                body = body[:p0] + P.format(portfolio.intro(cars, 'ใน' + ' '.join([short] + near), 0 if near else sum(c['pslug'] == cars[0]['pslug'] for c in portfolio.CARS))) + body[p1:]
            else:
                h2e = body.find('</h2>', a) + len('</h2>')
                body = body[:h2e] + P.format(portfolio.intro(cars, '', sum(c['bslug'] == cars[0]['bslug'] for c in portfolio.CARS))) + body[h2e:]
            continue
        body = body[:a] + body[b + len('</section>'):]
    return body


def first_p(body, full, fn):
    """แก้ย่อหน้าแรกใต้ h1 (ประโยคที่ AI/Google หยิบไปอ้าง): fn(text) → text ใหม่"""
    h = body.find('</h1>'); assert h > 0, (full, 'h1')
    p0 = body.find('<p', h); p1 = body.find('>', p0) + 1; p2 = body.find('</p>', p1)
    assert 0 < p0 < p1 < p2, (full, 'first p')
    return body[:p1] + fn(body[p1:p2]) + body[p2:]   # ข้อความใน <p> อาจมี <span> (ห้ามตัดบรรทัด) — fn ต้องจับข้อความให้ตรง


def apply(name, body, logic, full=None):
    body = common(body, full)
    # ย่อหน้าแรกทุกหน้าตอบจบในประโยคเดียว ใคร-ทำอะไร-ที่ไหน-เร็วแค่ไหน (GEO: AI ชอบอ้างประโยคที่ตอบจบในตัว) — ตัวเลขใช้เฉพาะที่ใช้อยู่แล้วบนเว็บ/แอด
    if name == 'Main':
        body = first_p(body, full, lambda t: _rep1(t, 'รับซื้อเก๋ง SUV ไฮบริด และรถไฟฟ้า <span style="white-space: nowrap;">ทุกยี่ห้อ</span>',
            'ขายรถไว รับซื้อรถมือสองถึงบ้านคุณในกรุงเทพฯ ปริมณฑล และหัวเมืองหลัก ทั้งเก๋ง SUV ไฮบริด และรถไฟฟ้า <span style="white-space: nowrap;">ทุกยี่ห้อ</span> ปี 2016 ขึ้นไป ส่งรูป 5 มุมรู้ราคาใน 5 นาที ตรวจรถเสร็จรับเงินทันที', 'main p1'))
    if name == 'Brand':
        import brands
        bn = brands.BY[(full or 'Brand').partition('@')[2] or 'toyota']['name']
        body = first_p(body, full, lambda t: f'ขายรถไว รับซื้อ {bn} มือสองถึงบ้านคุณ ทั้ง ' + _rep1(t, ' ทีมไปดูรถถึงบ้านคุณ', ' ส่งรูป 5 มุมรู้ราคาใน 5 นาที ทีมไปดูรถถึงบ้าน ตรวจเสร็จรับเงินทันที', 'brand p1'))
    if name == 'Province':
        import provinces
        short = provinces.BY[(full or 'Province').partition('@')[2] or 'chiang-mai']['short']
        body = first_p(body, full, lambda t: _rep1(t, 'ขายรถใน', 'ขายรถไว รับซื้อรถมือสองถึงบ้านใน', 'province p1').rstrip() + ' ส่งรูป 5 มุมรู้ราคาใน 5 นาที')
    if name == 'Price':
        body = first_p(body, full, lambda t: _rep1(t, 'กรอกรุ่น ปี และเลขไมล์', 'ขายรถไวประเมินราคารถมือสองออนไลน์ให้ฟรีใน 5 นาที: กรอกรุ่น ปี และเลขไมล์', 'price p1'))
        # SEO 14 พ.ย. 69 (Moss "มีไรต้องแก้ทำเลย"): คำที่คนค้นจริงใน Search Console = ประเมินราคารถ / ประเมินราคารถ ออนไลน์ / เช็คราคาประเมินรถยนต์
        body = _rep1(body, '<span style="white-space: nowrap;">ประเมินราคา</span><br><span style="white-space: nowrap;">รถมือสองฟรี</span>',
                     '<span style="white-space: nowrap;">ประเมินราคารถ</span><br><span style="white-space: nowrap;">ออนไลน์ฟรี</span>', 'price h1')
        _faq_end = '<p style="margin: 0; padding: 0 0 20px; font-size: 16px; line-height: 1.7; color: #3D3B37;">ส่งรูปครบ ทีมแจ้งราคาภายใน 5 นาที ในเวลา 8:00–20:00</p>\n</details>'
        _a = body.index(_faq_end); _s = body.rindex('<details', 0, _a); _blk = body[_s:_a + len(_faq_end)]
        _new = (_blk.replace('<span>ประเมินราคาใช้เวลานานไหม</span>', '<span>เช็คราคาประเมินรถยนต์ออนไลน์ กับโปรแกรมคำนวณราคา ต่างกันยังไง</span>')
                    .replace('ส่งรูปครบ ทีมแจ้งราคาภายใน 5 นาที ในเวลา 8:00–20:00', 'โปรแกรมคำนวณให้ตัวเลขคร่าวๆ จากรุ่นและปี แต่ไม่เห็นสภาพรถ ที่ขายรถไว ทีมรับซื้อดูจากรูปรถคุณจริง ราคาที่แจ้งจึงเป็นราคาที่เราซื้อได้จริง และนัดไปดูรถถึงบ้านได้เลย'))
        assert _new != _blk and _new.count('โปรแกรมคำนวณ') == 2, 'price faq'
        # SEO 4 ธ.ค. 69 (Moss "คำไหน search volume เยอะต้องอันดับ 1": ประเมินราคารถ 1,300 / เช็คราคารถมือสอง 1,600): คำถามที่คนค้นคำนี้ถามจริง
        _more = ''
        for q, a in (
            ('ราคาประเมินรถของกรมการขนส่ง กับราคารับซื้อ ต่างกันยังไง', 'ราคาประเมินของกรมการขนส่งทางบกใช้คิดค่าอากรแสตมป์ตอนโอนรถ (0.5% ของราคาประเมิน) ไม่ได้บอกว่ารถคุณขายได้เท่าไหร่ ส่วนราคารับซื้อคิดจากราคาตลาดของรุ่น ปี ไมล์ และสภาพรถจริง ลองคิดค่าโอนได้ที่ <a href="/guide/transfer-fee/">คำนวณค่าโอนรถยนต์</a>'),
            ('ราคาที่ไฟแนนซ์ใช้ให้วงเงิน กับราคาที่ขายได้ เท่ากันไหม', 'ไม่เท่า ไฟแนนซ์ส่วนใหญ่ใช้ราคากลางของรุ่นและปีเป็นฐาน แล้วให้วงเงินเป็นเปอร์เซ็นต์ของราคานั้น ราคาที่ขายได้จริงขึ้นกับสภาพรถคันนั้นและความต้องการในตลาดตอนขาย'),
            ('เช็คราคารถมือสองหลายที่ ควรเทียบยังไง', 'เทียบราคาที่ได้เงินจริงเข้ามือ หลังหักยอดปิดไฟแนนซ์และค่าใช้จ่ายทั้งหมด ถามด้วยว่าราคานี้ยืนตอนดูรถจริงไหม และใครจ่ายค่าโอน ถ้าเทียบแค่ตัวเลขแรกที่บอก อาจได้น้อยกว่าที่คิด'),
            ('มีรอยขีดข่วนหรือไฟเตือนขึ้น ซ่อมก่อนขายดีไหม', 'อย่าเพิ่งซ่อม ส่งรูปรอยและไฟเตือนที่ขึ้นมาถามราคาตามสภาพก่อน แล้วเทียบกับค่าซ่อม ถ้าซ่อมแล้วราคาไม่ขึ้นเกินค่าซ่อม ขายตามสภาพคุ้มกว่า ของที่ทำเองได้ถูกๆ เช่น ล้างรถ เก็บของในรถ หรือเปลี่ยนหลอดไฟที่ขาด ทำก่อนถ่ายรูปได้เลย ถ้าเคยซ่อมมาแล้วเก็บใบเสร็จไว้ให้ดู'),
            ('กุญแจรถเหลือดอกเดียว ขายได้ไหม', 'ขายได้ บอกทีมตั้งแต่ตอนส่งรูป เพราะราคาอาจต้องเผื่อค่าทำกุญแจเพิ่ม อย่าเพิ่งไปทำดอกใหม่ก่อนรู้ราคา ถ้าดอกที่หายไม่รู้ว่าอยู่กับใคร บอกด้วย จะได้ลบดอกเก่าออกจากระบบของรถ'),   # 29 ธ.ค. 69 จาก webuyanycar
        ):
            x = _blk.replace('<span>ประเมินราคาใช้เวลานานไหม</span>', '<span>' + q + '</span>').replace('ส่งรูปครบ ทีมแจ้งราคาภายใน 5 นาที ในเวลา 8:00–20:00', a)
            assert x != _blk and q in x and a in x, 'price faq more'
            _more += '\n' + x
        body = body[:_a + len(_faq_end)] + '\n' + _new + _more + body[_a + len(_faq_end):]
    if name == 'Finance':
        body = first_p(body, full, lambda t: _rep1(t, 'รถยังผ่อนอยู่ก็ขายได้ ทีมพาไปปิดยอด', 'ขายรถไวรับซื้อรถติดไฟแนนซ์ รถยังผ่อนอยู่ก็ขายได้ ทีมพาไปปิดยอด', 'finance p1'))
    if name == 'Finance':   # SEO 17 พ.ย. 69 (เป้า "ขายรถติดไฟแนนซ์" 880 / "ขายดาวน์รถ" 390 / "รับซื้อรถติดไฟแนนซ์" 320): คำถามที่คนขายรถติดไฟแนนซ์ถามจริง
        _end = '<p style="margin: 0; padding: 0 0 20px; font-size: 16px; line-height: 1.7; color: #3D3B37;">วันเดียวกัน ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีเจ้าของรถในวันนั้นเลย</p>\n</details>'
        _a = body.index(_end); _s = body.rindex('<details', 0, _a); _blk = body[_s:_a + len(_end)]
        _qs = [
            ('รับซื้อรถติดไฟแนนซ์ ต้องเตรียมเอกสารอะไร', 'บัตรประชาชนของคนที่มีชื่อในสัญญาเช่าซื้อ เลขที่สัญญาหรือใบเสร็จค่างวดล่าสุด และกุญแจรถครบทุกดอก เล่มทะเบียนยังอยู่ที่ไฟแนนซ์ ไม่ต้องหามา ทีมรับเล่มออกมาให้ตอนปิดยอด ส่วนเอกสารโอนรถดูได้ที่หน้าเอกสารที่ต้องใช้ขายรถ'),
            ('ขายดาวน์รถ กับขายให้ร้านแบบปิดยอด แบบไหนได้เงินไวกว่า', 'ขายดาวน์ต้องรอหาคนมาผ่อนต่อ แล้วรอไฟแนนซ์อนุมัติคนใหม่ก่อน ถึงจะได้เงินดาวน์ ขายแบบปิดยอดไม่ต้องรอใคร ทีมไปดูรถ ตกลงราคา พาไปปิดยอด แล้วโอนส่วนต่างให้ในวันเดียวกัน'),
            ('รถติดไฟแนนซ์เป็นชื่อคนอื่น ขายได้ไหม', 'ขายได้ แต่คนที่มีชื่อในสัญญาเช่าซื้อต้องเป็นคนตกลงขายและมาทำเรื่องปิดยอดด้วย เพราะไฟแนนซ์จะออกยอดปิดและคืนเล่มทะเบียนให้คนในสัญญา ส่วนต่างที่เหลือก็จ่ายให้คนในสัญญาเช่นกัน'),
            ('ขอยอดปิดไฟแนนซ์ได้จากไหน', 'โทรถามคอลเซ็นเตอร์ของไฟแนนซ์ หรือดูในแอปของไฟแนนซ์ บอกว่าต้องการยอดปิดบัญชี ณ วันที่จะขาย ยอดจะเปลี่ยนตามวันที่ปิดจริง ถ้าไม่สะดวก กรอกข้อมูลรถกับทีม แล้วทีมช่วยเช็คยอดปิดให้ก่อนเสนอราคา'),
        ]
        _new = ''
        for q, a in _qs:
            x = _blk.replace('<span>ใช้เวลากี่วันกว่าจะได้เงิน</span>', '<span>' + q + '</span>').replace('วันเดียวกัน ทีมพาไปปิดยอดไฟแนนซ์ แล้วโอนส่วนต่างเข้าบัญชีเจ้าของรถในวันนั้นเลย', a)
            assert x != _blk and a in x and q in x, 'finance faq'
            _new += '\n' + x
        body = body[:_a + len(_end)] + _new + body[_a + len(_end):]
    if name == 'Docs' and full in (None, 'Docs'):
        body = first_p(body, full, lambda t: _rep1(t, 'เตรียมแค่ 3 อย่าง ที่เหลือทีมจัดการให้', 'ขายรถกับขายรถไว เตรียมแค่ 3 อย่าง ที่เหลือทีมจัดการให้', 'docs p1'))
    if name == 'Portfolio':   # หน้าผลงาน: รูปจริง 30 คันจากทีม (7 พ.ย. 69) แบบ static แทนตัวกรองตัวอย่าง
        import portfolio
        head, cards = portfolio.portfolio_sections()
        rep = lambda old, new: _rep1(body, old, new, 'portfolio')
        body = rep('รถที่ทีมไปรับซื้อจริง อัปเดตทุกสัปดาห์ เบลอป้ายทะเบียนทุกคัน', 'รถที่ทีมไปรับซื้อถึงบ้านจริง ถ่ายตอนส่งมอบ')
        a = body.index('<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px;">'); b = body.index('<span style="font-size: 14px; color: #55534E;">{{ countText }}</span>')
        body = body[:a] + head + body[b + len('<span style="font-size: 14px; color: #55534E;">{{ countText }}</span>'):]
        a = body.index('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 16px;">\n<sc-for list="{{ items }}"')
        b = body.index('ดูเพิ่ม</button>') + len('ดูเพิ่ม</button>')
        import sell as _sell   # ทุกหน้าต้องมีปุ่มไลน์ (กฎ INDEX ข้อ 2.1 · 29 ธ.ค. 69)
        cta = _sell.CTA.format('อยากรู้ว่ารถคุณขายได้เท่าไหร่')   # หน้านี้ไม่มีฟอร์ม goForm เลยกดไม่ติด (เจอ 30 ธ.ค. 69) → ลิงก์ไปหน้าที่มีฟอร์ม
        svg = re.search(r'(<svg[^>]*>(?:(?!</svg>).)*</svg>)\s*<span>แอดไลน์', _sell.MAIN['body'], re.S).group(1)
        cta = cta.replace('<button type="button" onClick="{{ goForm }}" style="', '<a href="/check-price/" style="box-sizing: border-box; text-decoration: none; ').replace('</button>', '</a>').replace('__LINE_SVG__', svg)
        assert 'goForm' not in cta and '__' not in cta, 'portfolio cta'
        body = body[:a] + cta + cards + body[b:]
        logic, n = re.subn(r'var ITEMS = \[.*?\];.*?class Component extends DCLogic \{.*?\n\}', 'class Component extends DCLogic { renderVals() { return {}; } }', logic, count=1, flags=re.S)
        assert n == 1, 'portfolio logic'
    if name == 'Privacy':   # PDPA ม.23 (Moss 7 พ.ย. 69): ผู้ควบคุมข้อมูล = บุคคลธรรมดา (เจ้าของ) + สถานที่ติดต่อ — ชื่อนี้อยู่หน้านี้หน้าเดียว ไม่ใส่ใน schema/ท้ายเว็บ
        for old, nw in (
            ('ปรับปรุงล่าสุด 3 พฤศจิกายน 2569', 'ปรับปรุงล่าสุด 7 พฤศจิกายน 2569 · มีผลตั้งแต่ 7 พฤศจิกายน 2569'),
            ('ขายรถไว (kairodwai.com) ติดต่อเรื่องข้อมูลส่วนบุคคลได้ที่ โทร 091-492-2662 หรือ LINE @kairodwai',
             'นายนที ปัทมะสุคนธ์ ผู้ให้บริการเว็บไซต์ขายรถไว (kairodwai.com) สถานที่ติดต่อ 468 ถนนเทพรักษ์ แขวงท่าแร้ง เขตบางเขน กรุงเทพมหานคร 10220 ติดต่อเรื่องข้อมูลส่วนบุคคลได้ที่ โทร 091-492-2662 (8:00–20:00) หรือ LINE @kairodwai'),
            ('เฉพาะที่จำเป็นต่อการซื้อขาย เช่น บริษัทไฟแนนซ์ตอนปิดยอด และกรมการขนส่งทางบกตอนโอนรถ เราไม่ขายข้อมูลของคุณให้ใคร',
             'เฉพาะที่จำเป็นต่อการซื้อขาย เช่น บริษัทไฟแนนซ์ตอนปิดยอด และกรมการขนส่งทางบกตอนโอนรถ ส่วนผู้ให้บริการที่เราใช้ทำงาน ได้แก่ Google (เก็บข้อมูลฟอร์มและวัดผลโฆษณา), Meta (วัดผลโฆษณา), LINE (แชทและส่งรูป) และผู้ให้บริการส่ง SMS เบอร์โทรที่ส่งให้ Google และ Meta เพื่อวัดผลโฆษณาถูกแปลงเป็นรหัสที่อ่านย้อนกลับไม่ได้ก่อนส่ง เราไม่ขายข้อมูลของคุณให้ใคร'),
            ('ข้อมูลจากฟอร์มที่ไม่ได้ซื้อขายกัน เก็บไม่เกิน 30 วัน ข้อมูลการซื้อขายจริงเก็บตามที่กฎหมายกำหนด',
             'ข้อมูลจากฟอร์มที่ไม่ได้ซื้อขายกัน เก็บไม่เกิน 3 ปีนับจากวันที่ส่ง เพื่อติดต่อกลับเมื่อคุณพร้อมขายรถ ครบกำหนดแล้วเราลบชื่อ เบอร์โทร ชื่อ LINE และรูปรถ เหลือเฉพาะข้อมูลรถที่ระบุตัวคุณไม่ได้ (ยี่ห้อ รุ่น ปี ไมล์ จังหวัด) ไว้ทำสถิติ ข้อมูลและเอกสารการซื้อขายจริงเก็บ 5 ปีตามกฎหมายบัญชีและภาษี'),
            ('คุณขอดู ขอแก้ไข ขอลบ หรือขอให้หยุดใช้ข้อมูลของคุณได้ ติดต่อตามช่องทางด้านบน',
             'คุณขอดู ขอสำเนา ขอแก้ไข ขอลบ ขอให้หยุดใช้ หรือคัดค้านการใช้ข้อมูลของคุณได้ ติดต่อตามช่องทางด้านบน เราตอบภายใน 30 วัน ถ้าเห็นว่าเราใช้ข้อมูลไม่ถูกต้อง ร้องเรียนได้ที่สำนักงานคณะกรรมการคุ้มครองข้อมูลส่วนบุคคล (สคส.)'),
        ):
            body = _rep1(body, old, nw, 'privacy')
    if name == 'Main':   # SEO 16 พ.ย. 69 (เป้า "รับซื้อรถมือสอง" / "รับซื้อรถ"): คำถามที่คนจะขายรถถามจริง ตอบตามข้อมูลที่เว็บใช้อยู่แล้ว
        _end = '<p style="margin: 0; padding: 0 0 20px; font-size: 16px; line-height: 1.7; color: #3D3B37;">ตรวจสภาพรถเสร็จ ตกลงราคากันแล้ว รับเงินตอนนั้นเลย ไม่ต้องรอ</p>\n</details>'
        _a = body.index(_end); _s = body.rindex('<details', 0, _a); _blk = body[_s:_a + len(_end)]
        _qs = [
            ('รับซื้อรถมือสองปีไหนบ้าง รับรถเก่าไหม', 'รับรถปี 2016 ขึ้นไป เลขไมล์ไม่เกิน 150,000 กม. ทั้งเก๋ง SUV รถตู้ส่วนบุคคล ไฮบริด และรถไฟฟ้า รถที่ไม่รับ ได้แก่ รถกระบะ รถบรรทุก รถแท็กซี่ รถป้ายฟ้าหรือป้ายเขียว รถจมน้ำ รถชนหนัก และรถหลุดจำนำ'),
            ('รับซื้อรถถึงบ้าน ไปพื้นที่ไหนบ้าง', 'ทีมไปดูรถถึงบ้านในกรุงเทพฯ ปริมณฑล และหัวเมืองหลัก เช่น ชลบุรี ระยอง โคราช ขอนแก่น และเชียงใหม่ ดูรายชื่อพื้นที่ได้ด้านบน ถ้าอยู่จังหวัดอื่น ทักไลน์มาถามได้'),
            ('ราคารับซื้อรถคิดจากอะไร', 'ดูจากรุ่นย่อย ปีจดทะเบียน เลขไมล์ สภาพตัวถังและภายใน ประวัติชนหนักหรือน้ำท่วม และความนิยมของรุ่นในตลาด ทีมดูจากรูปรถคันของคุณจริง ไม่ได้ใช้ราคาจากตาราง'),
            ('ขายให้ร้านรับซื้อรถ กับลงประกาศขายเอง ต่างกันยังไง', 'ลงประกาศขายเองมักได้ราคาสูงกว่า แต่ต้องรอคนซื้อ ตอบแชท นัดดูรถ และจัดการโอนเอง ขายให้ร้านรับซื้อได้เงินเร็วกว่าและไม่ต้องจัดการเอง ราคาอาจต่ำกว่าขายเองบ้าง เลือกตามว่าคุณให้ความสำคัญกับเวลาหรือราคา'),
            ('หาร้านรับซื้อรถมือสองใกล้ฉัน ต้องขับไปหาไหม', 'ไม่ต้องขับไปหาร้าน ส่งข้อมูลรถกับรูป 5 มุมจากหน้านี้ ทีมแจ้งราคาภายใน 5 นาทีในเวลาทำการ 8:00–20:00 ตกลงราคาแล้วทีมนัดดูรถถึงบ้านในกรุงเทพฯ และปริมณฑล ส่วนต่างจังหวัดไปตามรายชื่อจังหวัดด้านบน บางจังหวัดนัดในตัวเมืองเป็นหลัก ดูพื้นที่ได้ในหน้าของจังหวัดนั้น'),   # SEO 7 ธ.ค. 69: รับซื้อรถมือสองใกล้ฉัน 590/เดือน
            ('อยากขายรถให้ได้ราคาสูง ต้องเตรียมอะไร', 'ส่งรูปให้ครบ 5 มุมในที่สว่าง บอกรุ่นย่อย ปี และเลขไมล์ให้ตรง เตรียมสมุดเช็คระยะหรือประวัติเข้าศูนย์ และกุญแจสำรองถ้ามี ข้อมูลยิ่งครบ ทีมยิ่งให้ราคาใกล้ราคาจริงตั้งแต่รอบแรก'),
        ]
        _new = ''
        for q, a in _qs:
            x = _blk.replace('<span>ได้เงินเมื่อไหร่</span>', '<span>' + q + '</span>').replace('ตรวจสภาพรถเสร็จ ตกลงราคากันแล้ว รับเงินตอนนั้นเลย ไม่ต้องรอ', a)
            assert x != _blk and a in x and q in x, 'main faq'
            _new += '\n' + x
        body = body[:_a + len(_end)] + _new + body[_a + len(_end):]
    if name == 'Main':   # ลิงก์ภายในไปหน้าจังหวัด (SEO ขั้น 2): ให้ Google เจอทุกหน้าจังหวัดจากหน้าแรก
        import provinces
        chip = 'height: 44px; padding: 0 16px; box-sizing: border-box; border-radius: 22px; background: #FFFFFF; border: 1px solid #DEDBD3; display: inline-flex; align-items: center; font-size: 15px; white-space: nowrap; text-decoration: none; color: #141414;'
        areas = ('<section aria-labelledby="area-h" style="max-width: 1120px; margin: 0 auto; padding: 64px 20px 0; display: flex; flex-direction: column; gap: 20px; align-items: center; text-align: center;">'
                 '<h2 id="area-h" style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(28px, 3.5vw, 36px);">พื้นที่ให้บริการ</h2>'
                 '<p style="margin: 0; font-size: 16px; line-height: 1.6; color: #3D3B37;">ทีมไปดูรถถึงบ้านใน<a href="/bangkok/#ปริมณฑล" style="color: #141414;">กรุงเทพฯ และปริมณฑล</a> และหัวเมืองหลัก</p>'
                 '<div style="display: flex; flex-wrap: wrap; gap: 8px; justify-content: center;">'
                 + ''.join(f'<a href="/{d["slug"]}/" style="{chip}">{d["h1"]}</a>' for d in provinces.HUBS) + '</div>'
                 + '<div style="display: flex; flex-direction: column; gap: 10px; max-width: 900px; font-size: 15px; line-height: 1.8;">'
                 + ''.join('<p style="margin: 0; color: #3D3B37;"><span style="font-weight: 600; color: #141414;">' + rn + '</span> '
                           + ' · '.join(f'<a href="/{d["slug"]}/" style="color: #3D3B37;">{d["h1"]}</a>' for d in provinces.P if not d['hub'] and d['region'] == rg) + '</p>'
                           for rg, rn in (('c', 'ภาคกลางและตะวันออก'), ('n', 'ภาคเหนือ'), ('ne', 'ภาคอีสาน'), ('s', 'ภาคใต้'))
                           if any(not d['hub'] and d['region'] == rg for d in provinces.P))
                 + '</div></section>\n')
        import portfolio
        recent = ('<section aria-labelledby="recent-h" style="max-width: 1120px; margin: 0 auto; padding: 0 20px; display: flex; flex-direction: column; gap: 20px;">'
                  '<div style="display: flex; flex-direction: column; gap: 8px; align-items: center; text-align: center;">'
                  '<h2 id="recent-h" style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(28px, 3.5vw, 36px);">รถที่รับซื้อล่าสุด</h2>'
                  '<p style="margin: 0; font-size: 16px; line-height: 1.6; color: #3D3B37;">13 คนที่รีวิวบน <a href="https://www.facebook.com/Kairodwai/reviews" rel="noopener" target="_blank" style="color: inherit; text-decoration: underline; text-underline-offset: 3px;">เพจ Facebook ขายรถไว</a> กดแนะนำทั้งหมด (ธ.ค. 2569)</p>'
                  '</div>'
                  + portfolio.grid(portfolio.CARS[:6], 'h3')
                  + '<a href="/portfolio/" style="align-self: center; display: inline-flex; align-items: center; height: 48px; padding: 0 24px; border: 1px solid #141414; border-radius: 24px; text-decoration: none; color: #141414; font-weight: 500; font-size: 16px;">ดูผลงานรับซื้อทั้ง ' + str(len(portfolio.CARS)) + ' คัน</a></section>\n')
        faq = '<section aria-labelledby="faq-h"'
        assert body.count(faq) == 1, 'main faq anchor'
        body = body.replace(faq, recent + areas + faq)
    if name in ('Main', 'Price'):   # ลิงก์ภายในไปหน้ายี่ห้อ (เดิมไม่มีหน้าไหนลิงก์ไป /toyota/ = Google หาไม่เจอ)
        import brands
        lk = lambda nm, sl: f'<a href="/{sl}/" style="color: inherit; text-decoration: underline; text-underline-offset: 3px;">{nm}</a>'
        for d in brands.B:
            b_old = f', {d["key"]}, '
            if d['slug'] in ('audi', 'byd', 'lexus', 'mitsubishi') and body.count(b_old) != 1: continue   # ยี่ห้อที่เพิ่ม 11 พ.ย. 69 อาจไม่อยู่ในรายชื่อย่อหน้านี้
            assert body.count(b_old) == 1, ('brand list', d['key'])
            body = body.replace(b_old, ', ' + lk(d['key'], d['slug']) + ', ')
    if name == 'Docs' and full in (None, 'Docs'):   # SEO ขั้น 2 (6 พ.ย. 69): คนค้น "โอนรถ" ~3,600/เดือน -> ขยายเป็นคู่มือโอนรถมือสอง อ้างอิงกรมการขนส่งทางบก
        H2 = '<h2 style="margin: 24px 0 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(24px, 3.5vw, 30px); line-height: 1.3;">{}</h2>'
        P = '<p style="margin: 0; font-size: 17px; line-height: 1.7; color: #3D3B37;">{}</p>'
        CARD = '<li style="background: #FFFFFF; border: 1px solid #DEDBD3; border-radius: 16px; padding: 16px 20px; display: flex; flex-direction: column; gap: 4px;"><strong style="font-weight: 600; font-size: 17px;">{}</strong><span style="font-size: 15px; line-height: 1.6; color: #3D3B37;">{}</span></li>'
        UL = lambda items: '<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 10px;">' + ''.join(CARD.format(a, b) for a, b in items) + '</ul>'
        OL = lambda items: '<ol style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 10px;">' + ''.join(
            '<li style="display: flex; gap: 14px; align-items: flex-start;"><span style="flex-shrink: 0; width: 32px; height: 32px; border-radius: 16px; background: #141414; color: #FFFFFF; display: flex; align-items: center; justify-content: center; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: 15px;">' + str(i + 1) + '</span><span style="font-size: 16px; line-height: 1.7; color: #3D3B37; padding-top: 3px;"><strong style="font-weight: 600; color: #141414;">' + a + '</strong> ' + b + '</span></li>' for i, (a, b) in enumerate(items)) + '</ol>'
        guide = (H2.format('โอนรถมือสอง มี 2 แบบ')
            + UL([('โอนต่อหน้านายทะเบียน', 'ผู้ขายและผู้ซื้อไปยื่นเรื่องที่สำนักงานขนส่งด้วยกัน ชื่อในเล่มเปลี่ยนเป็นของผู้ซื้อวันนั้นเลย'),
                  ('โอนลอย', 'ผู้ขายเซ็นแบบคำขอโอนและหนังสือมอบอำนาจไว้ให้ผู้ซื้อไปโอนเอง ถ้าผู้ซื้อไม่ไปโอนให้เสร็จ ชื่อในเล่มยังเป็นของผู้ขาย และผู้ขายอาจต้องรับผิดเรื่องที่เกิดจากรถคันนั้น')])
            + P.format('ขายรถกับขายรถไว คุณไม่ต้องไปขนส่งเอง ทีมเตรียมเอกสารโอนมาให้เซ็นที่บ้าน')
            + H2.format('เอกสารที่ขนส่งใช้โอนรถ')
            + UL([('เล่มทะเบียนรถตัวจริง', 'ถ้ารถยังผ่อนอยู่ เล่มอยู่กับไฟแนนซ์ ต้องปิดยอดก่อนจึงได้เล่มมาโอน'),
                  ('แบบคำขอโอนและรับโอน', 'ลงลายมือชื่อทั้งผู้โอนและผู้รับโอน'),
                  ('สำเนาบัตรประชาชน', 'ของผู้โอนและผู้รับโอน ถ้าเป็นบริษัท ใช้หนังสือรับรองการจดทะเบียนนิติบุคคลเพิ่ม'),
                  ('หลักฐานการซื้อขาย', 'สัญญาซื้อขาย ใบเสร็จ หรือใบกำกับภาษี'),
                  ('หนังสือมอบอำนาจ', 'ใช้เมื่อมีคนไปทำเรื่องแทน พร้อมสำเนาบัตรประชาชนของผู้รับมอบอำนาจ'),
                  ('ใบเปลี่ยนชื่อหรือนามสกุล (ถ้าเคยเปลี่ยน)', 'ถ้าชื่อบนบัตรไม่ตรงกับชื่อในเล่ม ให้แนบไว้ด้วย จะได้เห็นว่าเป็นคนเดียวกัน บอกทีมตั้งแต่ก่อนนัด แต่ละกรณีอาจใช้เอกสารเพิ่ม ถามขนส่งได้ที่ 1584')])
            # 27 ธ.ค. 69: ช่องว่างจาก 154car.com (หน้าวิธีเซ็นเอกสาร) · วิธีเซ็นอ้าง สคบ. ผ่านประชาชาติ
            + H2.format('เซ็นสำเนาบัตรประชาชนยังไงให้ปลอดภัย')
            + OL([('ถ่ายแค่หน้าบัตร', 'ไม่ต้องถ่ายด้านหลัง'),
                  ('ขีดเส้นคร่อม 2 เส้นบนตัวบัตร', 'อย่าขีดทับรูปหน้า'),
                  ('เขียนระหว่างเส้นว่าใช้ทำอะไร', 'เช่น #ใช้สำหรับโอนรถ ทะเบียน (เลขทะเบียนรถคุณ) เท่านั้น# ใส่ # หัวท้ายกันคนเติมข้อความ'),
                  ('ลงวันที่ เขียนสำเนาถูกต้อง แล้วเซ็นทับบนตัวบัตร', 'ไม่เซ็นในที่ว่างด้านล่าง')])
            + '<p style="margin: 0; font-size: 14px; line-height: 1.6; color: #55534E;">วิธีเซ็นจากคำแนะนำของ สคบ. (<a href="https://www.prachachat.net/hilight-prachachat/news-1748669" rel="noopener" style="color: #55534E;">ประชาชาติธุรกิจ 5 ก.พ. 2568</a>)</p>'
            # 28 ธ.ค. 69: ช่องว่างจาก 221616.com (Gulliver ตอบเรื่องขายรถตอนอยู่ต่างประเทศ) · อ้างสถานกงสุลใหญ่ ณ นครซิดนีย์
            + H2.format('เจ้าของรถอยู่ต่างประเทศ ขายรถได้ไหม')
            + P.format('ขายได้ ให้คนที่ไทยทำเรื่องแทนด้วยหนังสือมอบอำนาจ เจ้าของรถไปเซ็นที่สถานทูตหรือสถานกงสุลไทยในประเทศที่อยู่ แล้วส่งตัวจริงกลับมา')
            + OL([('กรอกหนังสือมอบอำนาจให้ครบ แต่ยังไม่ต้องเซ็น', 'ระบุว่ามอบให้ใคร ทำเรื่องขายและโอนรถทะเบียนอะไร ก่อนกรอกให้คนที่ไทยถามขนส่งที่ 1584 ว่าต้องใช้แบบไหนและเอกสารอะไรเพิ่ม'),
                  ('ไปเซ็นต่อหน้าเจ้าหน้าที่กงสุลด้วยตัวเอง', 'เตรียมพาสปอร์ตกับบัตรประชาชนที่ยังไม่หมดอายุ แต่ละแห่งขอเอกสารไม่เหมือนกัน เช็กเว็บของสถานทูตหรือกงสุลที่จะไปก่อน'),
                  ('ส่งตัวจริงมาให้คนที่ไทย แล้วค่อยนัดทีม', 'เงินค่ารถโอนเข้าบัญชีที่ชื่อตรงกับเจ้าของรถเท่านั้น')])
            + '<p style="margin: 0; font-size: 14px; line-height: 1.6; color: #55534E;">เรื่องเซ็นต่อหน้าเจ้าหน้าที่ อ้างอิง <a href="https://sydney.thaiembassy.org/th/publicservice/sydney-power-of-attorney" rel="noopener" style="color: #55534E;">สถานกงสุลใหญ่ ณ นครซิดนีย์</a> (ดูเมื่อ 28 ธ.ค. 2569)</p>'
            + H2.format('ขั้นตอนโอนที่สำนักงานขนส่ง')
            + OL([('ตรวจสภาพรถ', 'เจ้าหน้าที่ตรวจเลขตัวถัง เลขเครื่องยนต์ และสีรถให้ตรงกับเล่มทะเบียน'),
                  ('ยื่นเอกสารและชำระค่าธรรมเนียม', 'ที่ช่องงานทะเบียน'),
                  ('รับเล่มทะเบียนคืน', 'พร้อมใบเสร็จ ชื่อในเล่มเปลี่ยนเป็นเจ้าของใหม่')])
            + H2.format('ค่าธรรมเนียมโอนรถ')
            + UL([('ค่าคำขอ', '5 บาท'), ('ค่าธรรมเนียมโอน', '100 บาท'),
                  ('ค่าอากรแสตมป์', 'ร้อยละ 0.5 ของราคารถที่เจ้าหน้าที่ประเมิน เช่น ราคาประเมิน 400,000 บาท ค่าอากร 2,000 บาท')])
            + P.format('ต้องแจ้งนายทะเบียนภายใน 15 วันนับจากวันโอน ถ้าแจ้งช้ามีโทษปรับตามกฎหมาย อัตราค่าธรรมเนียมอาจเปลี่ยน เช็กล่าสุดได้ที่กรมการขนส่งทางบก สายด่วน 1584')
            # ภาษีรถขาด (6 พ.ย. 69): คนขายรถถามบ่อย อ้างอิง กรมการขนส่งทางบก + ข้อตกลงตำรวจ-ขนส่ง เรื่องใบสั่ง (เริ่ม 1 ส.ค. 2569)
            + H2.format('ภาษีรถขาด ขายได้ไหม')
            + P.format('ขายได้ ภาษีที่ค้างเป็นค่าใช้จ่ายของรถคันนั้น บอกทีมตอนกรอกข้อมูลว่าป้ายภาษีหมดตั้งแต่เมื่อไหร่ จะได้คิดราคาครบในรอบเดียว')
            + UL([('ขาดไม่เกิน 3 ปี', 'ต่อได้ตามปกติ เสียเงินเพิ่มร้อยละ 1 ต่อเดือนของภาษีที่ค้าง'),
                  ('ขาดเกิน 3 ปีติดกัน', 'ทะเบียนถูกระงับ ต่อออนไลน์ไม่ได้ ต้องติดต่อสำนักงานขนส่ง'),
                  ('ต่อล่วงหน้าได้ 90 วัน', 'นับจากวันหมดอายุบนป้ายวงกลม'),
                  ('เอกสารต่อภาษี', 'สำเนาเล่มทะเบียน พ.ร.บ. และใบตรวจสภาพจาก ตรอ. ถ้ารถอายุเกิน 7 ปี'),
                  ('มีใบสั่งค้าง', 'ใบสั่งที่ออกตั้งแต่ 1 ส.ค. 2569 ยังต่อภาษีได้ แต่ได้ใบเสร็จชั่วคราว 30 วัน ต้องจ่ายค่าปรับก่อนจึงได้ป้ายวงกลม')])
            + H2.format('ภาษีรถเก๋งรถส่วนบุคคล คิดยังไง')
            + UL([('600 ซีซีแรก', 'ซีซีละ 0.50 บาท'), ('ซีซีที่ 601 ถึง 1,800', 'ซีซีละ 1.50 บาท'), ('ส่วนที่เกิน 1,800 ซีซี', 'ซีซีละ 4 บาท'),
                  ('ตัวอย่าง 1,500 ซีซี', '600 × 0.50 + 900 × 1.50 = 1,650 บาทต่อปี'),
                  ('รถอายุเกิน 5 ปี', 'ปีที่ 6 ลด 10% แล้วลดเพิ่มปีละ 10% จนถึง 50% ตั้งแต่ปีที่ 10'),
                  ('รถไฟฟ้า', 'คิดจากน้ำหนักรถ ไม่ได้คิดจากซีซี')])
            + '<p style="margin: 0; font-size: 14px; line-height: 1.6; color: #55534E;">ข้อมูลอ้างอิง: กรมการขนส่งทางบก, สำนักงานตำรวจแห่งชาติ · ปรับปรุงล่าสุด 28 ธันวาคม 2569</p>')
        end_ul = '</ul>\n</div></section>'
        assert body.count(end_ul) == 1, 'docs list end'
        import guides
        body = body.replace(end_ul, '</ul>\n' + guide + guides.links_block() + '\n</div></section>')
        for a, b in (('aria-current="page" style="color: #141414;">เอกสารที่ต้องใช้ขายรถ</span>', 'aria-current="page" style="color: #141414;">เอกสารขายรถ · โอนรถ</span>'),
                     ('line-height: 1.2;">เอกสารที่ต้องใช้ขายรถ</h1>', 'line-height: 1.2;"><span style="white-space: nowrap;">เอกสารขายรถ</span><br><span style="white-space: nowrap;">และโอนรถมือสอง</span></h1>'),
                     ('>ขายรถกับขายรถไว เตรียมแค่ 3 อย่าง ที่เหลือทีมจัดการให้ ไม่ต้องไปขนส่งเอง</p>', '>ขายรถกับขายรถไว เตรียมแค่ 3 อย่าง ที่เหลือทีมจัดการให้ ไม่ต้องไปขนส่งเอง ด้านล่างคือขั้นตอน เอกสาร และค่าธรรมเนียมโอนรถมือสองที่ขนส่ง</p>')):
            assert body.count(a) == 1, ('docs', a[:40]); body = body.replace(a, b)
    if name == 'Finance':   # SEO ขั้น 2 (6 พ.ย. 69): คนค้น "ขายดาวน์รถ" ~390 + "ปิดไฟแนนซ์รถ" ~210 -> เพิ่ม 2 ส่วน อ้างอิงประกาศ สคบ.
        SEC = '<section style="{bg}"><div style="max-width: 1120px; margin: 0 auto; padding: 56px 20px; display: flex; flex-direction: column; gap: 24px;"><h2 style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(26px, 3.5vw, 32px); line-height: 1.3; ">{h}</h2>{body}</div></section>'
        P = '<p style="margin: 0; font-size: 16px; line-height: 1.7; color: #3D3B37; max-width: 760px;">{}</p>'
        GRID = '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); gap: 12px;">{}</div>'
        CARD = '<div style="background: #FFFFFF; border: 1px solid #DEDBD3; border-radius: 16px; padding: 20px; display: flex; flex-direction: column; gap: 6px;"><h3 style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: 19px;">{}</h3><p style="margin: 0; font-size: 16px; line-height: 1.7; color: #3D3B37;">{}</p></div>'
        down = SEC.format(bg='', h='<span style="white-space: nowrap;">ขายดาวน์รถ</span> <span style="white-space: nowrap;">กับขายแบบปิดยอด</span> <span style="white-space: nowrap;">ต่างกันยังไง</span>', body=GRID.format(
            CARD.format('ขายดาวน์ (ให้คนอื่นผ่อนต่อ)', 'ผู้ซื้อจ่ายเงินดาวน์ให้คุณ แล้วรับภาระผ่อนต่อ ต้องให้ไฟแนนซ์อนุมัติผู้ซื้อคนใหม่และทำเรื่องโอนสัญญาเช่าซื้อ มีค่าธรรมเนียมตามที่ไฟแนนซ์กำหนด ถ้าส่งรถให้คนอื่นผ่อนต่อโดยไฟแนนซ์ไม่อนุมัติ ชื่อในสัญญายังเป็นของคุณ ถ้าเขาไม่จ่าย คุณต้องรับผิดชอบ')
            + CARD.format('ขายแบบปิดยอด (แบบที่เราทำ)', 'เราจ่ายยอดปิดให้ไฟแนนซ์ทั้งหมด รับเล่มทะเบียนออกมา แล้วโอนรถ ส่วนที่เหลือจ่ายให้คุณ สัญญาเช่าซื้อจบ ชื่อคุณหลุดจากไฟแนนซ์ ไม่ต้องรอไฟแนนซ์อนุมัติใคร')))
        close = SEC.format(bg='background: #FFFFFF; border-top: 1px solid #DEDBD3; border-bottom: 1px solid #DEDBD3;', h='<span style="white-space: nowrap;">ปิดไฟแนนซ์ก่อนกำหนด</span> <span style="white-space: nowrap;">ได้ส่วนลดดอกเบี้ยเท่าไหร่</span>',
            body=P.format('ตามประกาศ สคบ. สัญญาเช่าซื้อรถที่ทำตั้งแต่ 10 มกราคม 2566 ถ้าปิดบัญชีก่อนครบสัญญา ต้องได้ส่วนลดดอกเบี้ยส่วนที่ยังไม่ถึงกำหนด ตามจำนวนงวดที่ผ่อนไปแล้ว')
            + GRID.format(CARD.format('ผ่อนไปไม่เกิน 1 ใน 3', 'ส่วนลดอย่างน้อย 60% ของดอกเบี้ยที่ยังไม่ถึงกำหนด')
                          + CARD.format('ผ่อนไปเกิน 1 ใน 3 แต่ไม่เกิน 2 ใน 3', 'ส่วนลดอย่างน้อย 70% ของดอกเบี้ยที่ยังไม่ถึงกำหนด')
                          + CARD.format('ผ่อนไปเกิน 2 ใน 3', 'ส่วนลดดอกเบี้ยที่ยังไม่ถึงกำหนดทั้งหมด'))
            + P.format('สัญญาที่ทำตั้งแต่ 3 ธันวาคม 2568 อยู่ใต้ประกาศธนาคารแห่งประเทศไทยด้วย ใช้ขั้นส่วนลดชุดเดียวกัน ส่วนสัญญาที่ทำก่อน 10 มกราคม 2566 ใช้เงื่อนไขเดิมตามสัญญา บางเจ้าเริ่มใช้ก่อนวันบังคับ เช่น ทีทีบี ไดรฟ์ ใช้กับสัญญาตั้งแต่ 21 พฤศจิกายน 2565 และลีสซิ่งกสิกรไทยตั้งแต่ 22 พฤศจิกายน 2565 (ลูกค้าบุคคลธรรมดา) ถ้าสัญญาคุณอยู่ช่วงปลายปี 2565 ให้ถามไฟแนนซ์ว่าเข้าเกณฑ์ไหน')
            + '<p style="margin: 0; font-size: 14px; line-height: 1.6; color: #55534E;">ข้อมูลอ้างอิง: ประกาศคณะกรรมการว่าด้วยสัญญา (สคบ.) เรื่องให้ธุรกิจให้เช่าซื้อรถยนต์และรถจักรยานยนต์เป็นธุรกิจที่ควบคุมสัญญา พ.ศ. 2565 · ประกาศธนาคารแห่งประเทศไทยเรื่องธุรกิจให้เช่าซื้อและลีสซิ่งรถยนต์และรถจักรยานยนต์ (2568) · เอกสารสินเชื่อเช่าซื้อของทีทีบี · ข่าวลีสซิ่งกสิกรไทย (ไทยรัฐ พ.ย. 2565) · ปรับปรุงล่าสุด ธันวาคม 2569</p>')
        faq_h = '<section style=""><div style="max-width: 1120px; margin: 0 auto; padding: 56px 20px; display: flex; flex-direction: column; gap: 24px;"><h2 style="margin: 0; font-family: \'Kanit\', sans-serif; font-weight: 600; font-size: clamp(26px, 3.5vw, 32px); line-height: 1.3; ">คำถามเรื่องขายรถติดไฟแนนซ์</h2>'
        assert body.count(faq_h) == 1, 'finance faq anchor'
        # 26 ธ.ค. 69: ตัดส่วนซ้ำ (ขายดาวน์/ส่วนลดปิดก่อนกำหนด) ออกจาก Finance.dc.html แล้วเพิ่มช่องทางขอยอดปิด — เบอร์จากเอกสาร/หน้าเว็บของไฟแนนซ์เองเท่านั้น
        payoff = SEC.format(bg='', h='<span style="white-space: nowrap;">เช็คยอดปิดไฟแนนซ์</span> <span style="white-space: nowrap;">โทรที่ไหน ถามอะไร</span>',
            body=P.format('ยอดปิดบัญชีไม่ใช่ค่างวดคูณงวดที่เหลือ เพราะต้องหักส่วนลดดอกเบี้ย และเปลี่ยนตามวันที่ปิดจริง เตรียมเลขที่สัญญากับเลขบัตรประชาชนของคนในสัญญาไว้ แล้วติดต่อไฟแนนซ์ของคุณ')
            + GRID.format(CARD.format('ทีทีบี ไดรฟ์ (ttb drive)', 'โทร 1428 หรือปิดบัญชีเองในแอป ttb touch: บัญชี > สินเชื่อ > เลือกสัญญารถ > บริการอื่น > ปิดบัญชี')
                          + CARD.format('ลีสซิ่งกสิกรไทย (KLeasing)', 'โทร 02-696-9999 วันจันทร์ถึงเสาร์ 8:30–17:30')
                          + CARD.format('โตโยต้า ลีสซิ่ง', 'โทร 1486 Toyota Contact Center')
                          + CARD.format('ทิสโก้', 'โทร 02-633-6000 หรือ 02-080-6000')
                          + CARD.format('ไฟแนนซ์เจ้าอื่น', 'ดูเบอร์บนใบเสร็จค่างวดหรือในแอปของไฟแนนซ์ อย่าโทรเบอร์ที่มีคนส่งมาในแชท'))
            + P.format('ถาม 4 เรื่องให้ครบในสายเดียว: ยอดปิดของวันที่จะขายและใช้ได้ถึงวันไหน ส่วนลดดอกเบี้ยคิดให้กี่เปอร์เซ็นต์ มีค่าธรรมเนียมหรือค่างวดค้างอะไรอีก และปิดแล้วได้เล่มทะเบียนกับชุดโอนเมื่อไหร่ ได้ตัวเลขมาแล้วเอาไปลบจากราคาที่มีคนเสนอซื้อ ก็รู้เลยว่าเหลือถึงมือเท่าไหร่')
            + '<p style="margin: 0; font-size: 14px; line-height: 1.6; color: #55534E;">เบอร์จากหน้าเว็บและเอกสารของไฟแนนซ์แต่ละเจ้า ตรวจเมื่อ 26 ธันวาคม 2569 ขายกับเรา ทีมเช็คยอดปิดให้ก่อนเสนอราคา</p>')
        body = body.replace(faq_h, down + close + payoff + faq_h)
    if name == 'Main':
        sell.MAIN.update(body=body, logic=logic)
    is_sell = name in ('Docs', 'Finance')   # บทความ/คู่มือ = หน้าขาย มีฟอร์มกับปุ่มแอดไลน์เหมือนหน้าแรก
    if is_sell:
        body, logic = sell.wrap(name, body, full)
    if not is_sell and name not in ('Main', 'Price', 'Brand', 'Province'):
        return body, logic
    m = re.search(r'(<svg[^>]*>(?:(?!</svg>).)*</svg>)\s*<span>แอดไลน์', body, re.S)   # โลโก้ LINE จากดีไซน์ (ก่อนตัดการ์ดขอบคุณ)
    assert m, (name, 'line svg')
    line_svg = m.group(1)
    # ---- หน้าจอหลังกดขอราคา: แทนกล่อง "ส่งทางไลน์" + ปุ่มไลน์ ด้วยปุ่มถ่ายรูป ----
    a = body.index('<div style="align-self: stretch; background: #F5F4F0; border: 1px solid #DEDBD3; border-radius: 16px; padding: 20px;')
    b = body.index('<a href="{{ lineHref }}" style="align-self: stretch', a)
    c = body.index('</a>', b) + 4
    body = body[:a] + NEW_SENT + body[c:]
    # ---- ตัด "หรือ / ส่งรูปรถทางไลน์" ใต้ปุ่มต่อไป ----
    a = body.index('<div style="display: flex; align-items: center; gap: 12px; color: #55534E; font-size: 14px;" aria-hidden="true">')
    b = body.index('<p style="margin: 0; font-size: 13px; color: #55534E; text-align: center;">ข้อมูลใช้ติดต่อ', a)
    body = body[:a] + body[b:]
    # ---- ปุ่มไลน์: ให้ดูเป็นปุ่มแอดไลน์จริง (เขียว LINE) แต่กดแล้วเลื่อนไปฟอร์ม + ขึ้นเงื่อนไข "กรอกข้อมูลรถก่อน" ----
    body = re.sub(r'(<button type="button" onClick="\{\{ goForm \}\}" aria-label=")[^"]*("[^>]*>)\s*<svg.*?</svg>\s*<span>แอดไลน์</span>',
                  lambda m: m.group(1) + 'แอดไลน์ (กรอกข้อมูลรถก่อน)' + m.group(2).replace('background: #E4E1DA;', 'background: #06C755;').replace('color: #4A4843;', 'color: #0B1A10;') + line_svg + '<span>แอดไลน์</span>', body, count=1, flags=re.S)
    sec_old = 'font-family: \'Kanit\', sans-serif; font-size: 18px; font-weight: 500;">กรอกข้อมูลรถก่อน</button>'
    assert body.count(sec_old) == (1 if name in ('Main', 'Price') or is_sell else 0), (name, 'section line button')
    body = body.replace(sec_old, 'gap: 10px; font-family: \'Kanit\', sans-serif; font-size: 18px; font-weight: 500;">' + line_svg.replace('width="20" height="20"', 'width="22" height="22"') + '<span>แอดไลน์ ขายรถไว</span></button>')
    body = body.replace('__LINE_SVG__', line_svg)
    body = body.replace('ส่งรูปทางไลน์ รับราคา', 'กรอกข้อมูลรถ ส่งรูป คุยต่อในไลน์')
    body = body.replace('ส่งรูปมาทางไลน์ ทีมตอบกลับเร็วในเวลาทำการ', 'คุยกับทีมทางไลน์ ตอบไวในเวลาทำการ')
    note = LINE_SHEET.replace('__SVG36__', line_svg.replace('width="20" height="20"', 'width="36" height="36"'))
    # ---- หน้าคัดกรอง "พร้อมขายไหม" ก่อนฟอร์ม + แถบขั้นตอนแบบเลข ----
    anchor = '<sc-if value="{{ formOn }}" hint-placeholder-val="{{ true }}">'
    assert body.count(anchor) == 1, (name, 'formOn anchor')
    body = body.replace(anchor, note + RESUME + GATE + anchor)
    # ขั้น 1: เรียงใหม่ ปี | ยี่ห้อ / รุ่น | รุ่นย่อย / ไมล์ (เต็มกว้าง ไม่โดนตัดคำ)
    def lbl(text):
        m = re.search(r'<label style="[^"]*">' + re.escape(text) + r'\n.*?</label>', body, re.S)
        assert m, (name, 'label', text)
        return m.group(0)
    L_YEAR, L_MILE, L_BRAND, L_MODEL = lbl('ปีจดทะเบียน'), lbl('เลขไมล์ (กม.)'), lbl('ยี่ห้อ'), lbl('รุ่น')
    m_trim = re.search(r'<sc-if value="\{\{ showTrim \}\}"[^>]*>.*?</sc-if>', body, re.S); assert m_trim, (name, 'trim block')
    m_ask = re.search(r'<sc-if value="\{\{ askText \}\}"[^>]*>.*?</sc-if>', body, re.S); assert m_ask, (name, 'ask block')
    start = body.index('<div style="display: flex; flex-direction: column; gap: 12px;">', body.index('<sc-if value="{{ step1 }}"'))
    end = m_ask.end()
    GRID = '<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px;">'
    TRIM = m_trim.group(0).replace('<option value="{{ t }}">{{ t }}</option>', '<option value="{{ t.v }}">{{ t.l }}</option>')
    assert TRIM != m_trim.group(0)
    body = body[:start] + GRID + '\n' + L_YEAR + '\n' + L_BRAND + '\n</div>\n' + L_MODEL + '\n' + TRIM + '\n' + m_ask.group(0) + '\n' + L_MILE + body[end:]
    # ขั้น 2: ตัดคำถาม "จะขายเมื่อไหร่" ออก (หน้า gate ถามไปแล้วว่าพร้อมขายใน 1-7 วัน)
    body, n = re.subn(r'<div style="display: flex; flex-direction: column; gap: 8px; margin-top: 16px;">\s*<span style="font-size: 15px; font-weight: 600;">จะขายเมื่อไหร่</span>.*?</sc-for>\s*</div>', '', body, count=1, flags=re.S)
    assert n == 1, (name, 'sell-when block')
    assert body.count(SEG_OLD) == 1, (name, 'segment anchor')
    body = body.replace(SEG_OLD, SEG_NEW)

    # ---- logic ----
    def rep(old, new):
        nonlocal logic
        assert logic.count(old) >= 1, (name, old[:60])
        logic = logic.replace(old, new)
    rep("this.state = { sell: '', photoIdx: 0, step: 1,",
        "this.state = { ready: (() => { try { if (/[?&]kr=reset\\b/.test(location.search)) localStorage.removeItem('kr_noready'); "
        "const t = +localStorage.getItem('kr_noready') || 0; return Date.now() - t < 864e5 ? false : null; } catch (e) { return null; } })(), "
        "resume: (() => { try { const r = JSON.parse(localStorage.getItem('kr_resume') || 'null'); return r && r.t && r.ref && Date.now() - r.ts < 7 * 864e5 ? r : null; } catch (e) { return null; } })(), "
        "sell: '', photoIdx: 0, step: 1,")
    rep("formOn: !st.sent && !blocked,", "formOn: !st.sent && !blocked && st.ready === true,")
    rep("lineReady: !!(st.brand && st.year && st.mile) && !blocked,", "lineReady: false,")
    rep("lineLocked: !(st.brand && st.year && st.mile) || blocked,", "lineLocked: true,")
    rep("[['7d', 'ภายใน 7 วัน'], ['month', 'ภายในเดือนนี้'], ['price', 'แค่อยากรู้ราคา']]",
        "[['now', 'ตอนนี้'], ['7d', 'ภายใน 7 วัน'], ['month', 'ภายในเดือนนี้']]")
    # ส่งเข้าระบบ: สำเร็จ -> ไปหน้าเลือกรูป /line/ ทันที (ไม่มีหน้าขอบคุณคั่น); ล้มเหลว (เน็ตหลุด/หมดเวลา 20 วิ) -> อยู่หน้าเดิม บอกให้กดใหม่
    rep("else this.setState({ sent: true, missing: false });",
        "else if (!st.sending) { this.setState({ sending: true, missing: false, failed: false }); "
        "window.KR.lead(st, MILES).then((r) => { "
        "if (r && r.ok && r.t) { const h = '/line/?t=' + r.t + '&ref=' + encodeURIComponent(r.ref || '') + (window.KR && KR.viaLiff ? '&via=liff' : ''); setTimeout(() => { location.href = h; }, 350); return; } "
        "if (r && r.ok) this.setState({ sending: false, sent: true, refNo: r.ref || '', photoHref: '' }); "
        "else this.setState({ sending: false, sent: false, failed: true, missing: true }); }); }")
    rep("(st.step < 3 ? 'ต่อไป' : 'ขอราคา')", "(st.step < 3 ? 'ต่อไป' : (st.sending ? 'กรุณารอสักครู่…' : 'ยืนยัน'))")
    rep("missingText: st.step === 1 ?", "missingText: st.failed ? 'ส่งไม่สำเร็จ สัญญาณอาจหลุด กดยืนยันอีกครั้งได้เลย' : st.step === 1 ?")
    rep("    return {\n      brands:", LOGIC_VALS)
    rep("send: () => { if (!blocked) this.setState({ sent: true }); },", "send: () => {},")
    # นอกเกณฑ์ (ปีก่อน 2016 / ไมล์เกิน 150,000): คงตัวเลือกไว้ให้คนตอบตามจริง -> หน้า "ไม่ผ่านเกณฑ์" สุภาพ + ยิง event Disqualified ให้แอดเอาไปกันคนกลุ่มนี้ออก
    rep("pickMile: (e) => this.setState({ mile: e.target.value || null, missing: false }),",
        "pickMile: (e) => { const v = e.target.value || null; this.setState({ mile: v, missing: false }); if (v === '150up') trk('Disqualified'); },")
    # ไม่รับกระบะทุกรุ่นในไทย; MU-X / MU-7 อนุโลม (Moss 6 พ.ย. 69 "กูไม่รับกระบะ" · "MUx MU7 อนุโลม"): ในรายการไม่มีกระบะอยู่แล้ว แต่คนเลือก "รุ่นอื่น/ยี่ห้ออื่น" แล้วพิมพ์เอง (เช่น Isuzu "1.9" = D-Max)
    # -> ถ้าพิมพ์ชื่อกระบะ หรือ Isuzu รุ่นอื่นที่ไม่ใช่ MU-X = หน้า "ไม่ผ่านเกณฑ์" + ยิง Disqualified (แอดตัดคนกลุ่มนี้ออก)
    rep("const blocked = yearOld || mileHigh;",
        "const PICK_RE = /กระบะ|pick ?-?up|d ?-?max|ดี ?แม็?ก|ดี ?แม็?ค|ดี ?แม็?ซ|hilux|ไฮลักซ์|revo|รีโว่|vigo|วีโก้|ranger|แรนเจอร์|เรนเจอร์|triton|ไทรทัน|navara|นาวาร่า|bt ?-?50|colorado|โคโลราโด|extender|เอ็กซ์เทนเดอร์|cannon|แคนนอน|strada|สตราด้า|hi ?-?lander|ไฮแลนเดอร์|v ?-?cross|วีครอส|space ?cab|cab\\b|แคป|ตอนเดียว|ตอนครึ่ง|raptor|แร็พเตอร์|wildtrak|ไวลด์แทร็ก|rocco|ร็อคโค่|champ|แชมป์|travo|carry|แครี่|shark|tunland|poer|hi ?-?racer|ไฮเรเซอร์|pre ?-?runner|พรีรันเนอร์|frontier|ฟรอนเทียร์/i;\n"
        "    const isPick = (brand, model, txt) => { txt = String(txt || ''); const free = brand === 'ยี่ห้ออื่น' || model === 'รุ่นอื่น'; return free && (PICK_RE.test(txt) || (brand === 'Isuzu' && !/mu ?-?x|mu ?-?7|มิว ?เอ็กซ์|มิว ?เซเว่น|มิว ?7|มิวx|มิว ?x/i.test(txt))); };\n"
        "    const pickup = isPick(st.brand, st.model, st.other) && !!String(st.other || '').trim();\n"
        "    const blocked = yearOld || mileHigh || pickup;")
    rep("rejectReason: yearOld && mileHigh ?", "rejectReason: pickup ? 'ตอนนี้เรายังไม่รับซื้อรถกระบะทุกรุ่น' : yearOld && mileHigh ?")
    rep("fixBlocked: () => this.setState({ year: yearOld ? '' : st.year, mile: mileHigh ? null : st.mile, missing: false }),",
        "fixBlocked: () => this.setState({ year: yearOld ? '' : st.year, mile: mileHigh ? null : st.mile, other: pickup ? '' : st.other, model: pickup && st.brand === 'Isuzu' ? null : st.model, missing: false }),")
    rep("setOther: (e) => this.setState({ other: e.target.value }),",
        "setOther: (e) => { const v = e.target.value; this.setState({ other: v }); if (v.trim() && isPick(st.brand, st.model, v) && !this._dqPick) { this._dqPick = true; try { window.KR.track('Disqualified', { reason: 'pickup' }); } catch (x) {} } },")
    rep("this.setState({ year: v, brand, model, trim, missing: false });", "this.setState({ year: v, brand, model, trim, missing: false }); if (v === 'old') trk('Disqualified');")
    # รุ่นย่อยชื่อยาว (เช่น "A4 Avant 45 TFSI quattro S Line Black Edition"): ตัดชื่อรุ่นที่ซ้ำข้างหน้าออกตอนแสดง
    rep("trims: trimList.concat(['ไม่แน่ใจรุ่นย่อย']),", "trims: trimList.concat(['ไม่แน่ใจรุ่นย่อย']).map((t) => ({ v: t, l: st.model && t.indexOf(st.model + ' ') === 0 ? t.slice(st.model.length + 1) : t })),")
    rep("st.trim && st.trim !== 'ไม่แน่ใจรุ่นย่อย' ? st.trim : ''", "st.trim && st.trim !== 'ไม่แน่ใจรุ่นย่อย' ? (st.model && st.trim.indexOf(st.model + ' ') === 0 ? st.trim.slice(st.model.length + 1) : st.trim) : ''")
    rep("goForm: () => { if (!blocked) this.setState({ missing: true }); const f = document.querySelector('form'); if (f) f.scrollIntoView({ behavior: 'smooth', block: 'start' }); },",
        "goForm: () => { trk('LineTap'); if (st.sent && st.photoHref) { location.href = st.photoHref; return; } sheetOpen(); },\n"
        "      sheetGo: () => { sheetShut(); this.setState({ missing: st.ready === true && !blocked }); focusCard(); },\n"
        "      prev: () => { this.setState({ step: st.step - 1, missing: false }); focusCard(); },\n"
        "      sheetClose: () => sheetShut(),")
    rep("      prev: () => this.setState({ step: st.step - 1, missing: false }),\n", "")
    rep("if (st.step < 3) this.setState({ step: st.step + 1, missing: false });", "if (st.step < 3) { this.setState({ step: st.step + 1, missing: false }); focusCard(); }")
    # ปุ่มแอดไลน์ทั้งสองปุ่ม (หัวเว็บ + เซกชัน) ติดคลาสไว้ให้ซ่อนได้ตอนเปิดในไลน์ (LIFF)
    body = body.replace('onClick="{{ goForm }}"', 'class="kr-line" onClick="{{ goForm }}"')
    body = body.replace('<a href="{{ lineHref }}"', '<a class="kr-line" href="{{ lineHref }}"')   # หน้า Brand/Province ใช้ลิงก์ไลน์ตรง
    return body, logic
