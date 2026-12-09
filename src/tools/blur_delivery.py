"""เบลอรูปส่งมอบ ขายรถไว
ใช้: python3 src/tools/blur_delivery.py IN.jpg OUT.jpg spec.json
spec.json = {"faces":[[cx,cy,w,h],...], "plates":[[x0,y0,x1,y1,px],...]}  (พิกัดในรูปต้นฉบับ)
หน้า = Gaussian blur วงรีขอบนุ่ม, ป้าย = pixelate + blur สี่เหลี่ยม. ทำ contact sheet ดูเองทุกครั้งก่อนใช้.
"""
import json, sys
from PIL import Image, ImageFilter, ImageDraw

def run(src, dst, spec):
    im = Image.open(src).convert('RGB')
    for cx, cy, w, h in spec.get('faces', []):
        x0, y0 = int(cx - w // 2), int(cy - h // 2)
        box = (x0, y0, x0 + int(w), y0 + int(h))
        bl = im.crop(box).filter(ImageFilter.GaussianBlur(max(w, h) // 6))
        m = Image.new('L', (int(w), int(h)), 0)
        ImageDraw.Draw(m).ellipse((8, 8, int(w) - 9, int(h) - 9), 255)
        im.paste(bl, box[:2], m.filter(ImageFilter.GaussianBlur(6)))
    for p in spec.get('plates', []):
        x0, y0, x1, y1 = map(int, p[:4]); px = int(p[4]) if len(p) > 4 else 10
        r = im.crop((x0, y0, x1, y1)); w, h = r.size
        r = r.resize((max(1, w // px), max(1, h // px))).resize((w, h), Image.NEAREST).filter(ImageFilter.GaussianBlur(3))
        im.paste(r, (x0, y0))
    im.save(dst, quality=92)

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])))
