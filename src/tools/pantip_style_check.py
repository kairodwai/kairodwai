#!/usr/bin/env python3
"""ตัวเช็กร่างคอมเมนต์ Pantip ขายรถไว ให้อ่านเหมือนคนพิมพ์ ไม่มีกลิ่น AI (ติ๊ดสั่ง 16 ธ.ค. 2026)

ใช้: python3 src/tools/pantip_style_check.py <ไฟล์ร่าง> [ไฟล์อื่น ...]
     หรือส่งข้อความทาง stdin: echo "..." | python3 src/tools/pantip_style_check.py -
ข้ามบรรทัดหัวไฟล์ที่ขึ้นต้นด้วย thread: / topic: / title: / link:
ถ้าไฟล์มีหลายร่าง ให้คั่นแต่ละร่างด้วยบรรทัดที่ขึ้นต้นด้วย [ ตามด้วยเลข เช่น "[1] 44308892 ..."
แล้วบรรทัด "ร่าง:" (รูปแบบ scratchpad/pantip_MMDD.md) — จะเช็กทีละร่าง
exit 0 = ผ่านทุกร่าง · exit 1 = มีร่างตก (พิมพ์เหตุผลทุกข้อ) · ห้ามแก้ตัวเช็กให้หลวมลง ให้แก้ประโยคแทน
"""
import re
import sys

HEADER = re.compile(r'^\s*(thread|topic|title|link)\s*:', re.I)

# เครื่องหมายที่ห้าม (ขีดในช่วงตัวเลข เช่น 2-3 ปี อนุญาต — จัดการแยกด้านล่าง)
BANNED_CHARS = {
    '_': 'ขีดล่าง _',
    '—': 'ขีดยาว —',
    '–': 'ขีดกลาง –',
    '"': 'อัญประกาศ "',
    '“': 'อัญประกาศ “',
    '”': 'อัญประกาศ ”',
    '‘': 'อัญประกาศ ‘',
    '’': 'อัญประกาศ ’',
    '`': 'backtick `',
    '…': 'จุดไข่ปลา …',
    '•': 'bullet •',
    ';': 'อัฒภาค ;',
    '→': 'ลูกศร →',
}
BANNED_SEQ = {'**': 'ตัวหนา **', '##': 'หัวข้อ ##', '--': 'ขีดคู่ --'}

BANNED_WORDS = [
    'อย่างไรก็ตาม', 'นอกจากนี้', 'ดังนั้น', 'ทั้งนี้', 'กล่าวคือ', 'หวังว่าจะเป็นประโยชน์',
    'สรุปง่ายๆ คือ', 'สรุปง่ายๆคือ', 'สรุปสั้นๆ คือ', 'สรุปสั้นๆคือ', 'ประเด็นสำคัญคือ', 'ข้อดีคือ',
    'ข้อควรระวังคือ', 'ขอแนะนำให้', 'เป็นคำถามที่ดี', 'แน่นอนครับ', 'ลองพิจารณา', 'ปัจจัยหลัก',
    'ในยุคปัจจุบัน', 'มาดูกันเลย', 'เคล็ดลับ', 'ยกระดับ', 'ปลดล็อก', 'ไม่ต้องกังวลอีกต่อไป',
    'ต้องบอกเลยว่า', 'อย่างไม่ต้องสงสัย',
]

LIST_DASH = re.compile(r'^\s*[-*]\s')          # "- " หรือ "* " ทำข้อ
LIST_NUM = re.compile(r'^\s*\d+\s*[.)]\s*')     # "1." "1)" ทำข้อ
LIST_THAI_NUM = re.compile(r'^\s*[๐-๙]+\s*[.)]')
HYPHEN_OK = re.compile(r'(?<=\d)\s?-\s?(?=\d)')  # 2-3 ปี


def check(text):
    errs = []
    lines = [l for l in text.split('\n') if not HEADER.match(l)]
    body = '\n'.join(lines)
    for i, l in enumerate(lines, 1):
        s = l.rstrip()
        if not s:
            continue
        if LIST_DASH.match(s):
            errs.append(f'บรรทัด {i}: ทำข้อด้วยขีด "- " ให้เขียนเป็นประโยคต่อกัน')
        if LIST_NUM.match(s) or LIST_THAI_NUM.match(s):
            errs.append(f'บรรทัด {i}: ทำข้อด้วยเลข "1." ให้เขียนเป็นประโยคต่อกัน')
        if s.endswith(':') or s.endswith('：'):
            errs.append(f'บรรทัด {i}: ขึ้นบรรทัดลงท้ายด้วย ":"')
    for seq, name in BANNED_SEQ.items():
        if seq in body:
            errs.append(f'มี{name}')
    for ch, name in BANNED_CHARS.items():
        if ch in body:
            errs.append(f'มี{name}')
    # ขีด - เดี่ยว: อนุญาตเฉพาะในช่วงตัวเลข
    stripped = HYPHEN_OK.sub('', body)
    if '-' in stripped.replace('--', ''):
        errs.append('มีขีด - (อนุญาตเฉพาะช่วงตัวเลข เช่น 2-3 ปี)')
    if '...' in body:
        errs.append('มีจุดไข่ปลา ...')
    for w in BANNED_WORDS:
        if w in body:
            errs.append(f'มีคำแบบแชทบอท "{w}"')
    n_krub = body.count('ครับ')
    if n_krub > 6:
        errs.append(f'"ครับ" {n_krub} ครั้ง (เกิน 6)')
    paras = [p.strip() for p in re.split(r'\n\s*\n', body) if p.strip()]
    if len(paras) >= 3:
        lens = [len(p) for p in paras]
        if max(lens) - min(lens) < max(15, 0.15 * max(lens)):
            errs.append('ย่อหน้ายาวพอๆ กันทุกย่อหน้า ให้สั้นยาวต่างกัน')
    return sorted(set(errs), key=errs.index)


def split_drafts(text):
    """คืน [(ชื่อ, ร่าง)] — ถ้าเป็นไฟล์ scratchpad หลายร่าง แยกตาม [N] ... / ร่าง:"""
    if re.search(r'^\[\d+\]', text, re.M) and 'ร่าง:' in text:
        out = []
        for block in re.split(r'(?m)^(?=\[\d+\])', text):
            if not block.strip():
                continue
            head = block.split('\n', 1)[0].strip()
            if 'ร่าง:' not in block:
                continue
            draft = block.split('ร่าง:', 1)[1].strip('\n')
            out.append((head[:60], draft))
        return out
    return [('ร่าง', text)]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    total = 0
    for path in argv[1:]:
        text = sys.stdin.read() if path == '-' else open(path, encoding='utf-8').read()
        for name, draft in split_drafts(text):
            total += 1
            errs = check(draft)
            if errs:
                bad += 1
                print(f'ตก  {path} · {name}')
                for e in errs:
                    print(f'    {e}')
            else:
                print(f'ผ่าน {path} · {name}')
    print(f'รวม {total} ร่าง · ตก {bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
