#!/usr/bin/env python3
"""ย้ายบรรทัดเก่าของไฟล์โน้ตงานตั้งเวลาไปชั้นเก็บ แบบคำต่อคำ แล้วเช็คว่า lost = 0

ใช้:  python3 src/tools/ops_archive.py          # ย้ายจริง + เช็ค
      python3 src/tools/ops_archive.py --check  # เช็คอย่างเดียว ไม่ย้าย

กติกา
- src/ops/notes.md: บรรทัดบันทึก (`- YYYY-MM-DD ...`) ที่อยู่ก่อนบรรทัด summary ล่าสุด
  ย้ายไป src/docs/claude/notes-archive/YYYY-MM.md ตามเดือนของบรรทัดนั้น
  บรรทัด summary ล่าสุดกับทุกอย่างหลังมันอยู่ที่เดิม หัวไฟล์/กฎ/การตัดสินใจไม่แตะ
- src/ops/seo-queue.md: ส่วน "## ทำแล้ว" เก็บ 10 บรรทัดบนสุด (ใหม่สุด) ที่เหลือย้ายไป
  src/docs/claude/seo-done-archive.md  ส่วนอื่น (ฐาน คิว ล็อก/ห้าม) ไม่แตะ
- ก่อนเขียน นับทุกบรรทัดเดิม ต้องเจอครบในไฟล์หลัก+ชั้นเก็บ ถ้าหายแม้บรรทัดเดียว ไม่เขียนอะไรเลย exit 1
"""
import re, sys, collections, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
NOTES = ROOT / "src/ops/notes.md"
SEO = ROOT / "src/ops/seo-queue.md"
ARCH = ROOT / "src/docs/claude"
LOG = re.compile(r"^- (\d{4})-(\d{2})-\d{2} ")
SUMMARY = re.compile(r"^- \d{4}-\d{2}-\d{2} \d{2}:\d{2} summary\s*$")
KEEP_DONE = 10


def read(p):
    return p.read_text(encoding="utf-8").splitlines() if p.exists() else []


def plan():
    out = {}  # path -> new lines
    # notes.md
    notes = read(NOTES)
    last = max((i for i, l in enumerate(notes) if SUMMARY.match(l)), default=-1)
    keep, moved = [], collections.defaultdict(list)
    for i, l in enumerate(notes):
        m = LOG.match(l)
        if i < last and m:
            moved[f"{m.group(1)}-{m.group(2)}"].append(l)
        else:
            keep.append(l)
    out[NOTES] = keep
    for ym, lines in moved.items():
        p = ARCH / "notes-archive" / f"{ym}.md"
        old = read(p) or [f"# โน้ตงานตั้งเวลา ขายรถไว — {ym} (ย้ายมาจาก src/ops/notes.md คำต่อคำ)", ""]
        out[p] = old + lines
    # seo-queue.md
    seo = read(SEO)
    try:
        s = next(i for i, l in enumerate(seo) if l.startswith("## ทำแล้ว"))
    except StopIteration:
        s = None
    if s is not None:
        e = next((j for j in range(s + 1, len(seo)) if seo[j].startswith("## ")), len(seo))
        body = [l for l in seo[s + 1:e] if l.startswith("- ")]
        if len(body) > KEEP_DONE:
            old_done = body[KEEP_DONE:]
            new_sec = [seo[s]] + body[:KEEP_DONE] + [""]
            out[SEO] = seo[:s] + new_sec + seo[e:]
            p = ARCH / "seo-done-archive.md"
            old = read(p) or ["# งาน SEO ที่ทำแล้ว (เก่า) — ย้ายมาจาก src/ops/seo-queue.md คำต่อคำ", ""]
            out[p] = old + old_done
    return out


def check(out):
    before = collections.Counter(read(NOTES) + read(SEO))
    for p in (ARCH / "notes-archive").glob("*.md") if (ARCH / "notes-archive").exists() else []:
        before.update(read(p))
    before.update(read(ARCH / "seo-done-archive.md"))
    after = collections.Counter()
    files = {NOTES, SEO, ARCH / "seo-done-archive.md"}
    files |= set((ARCH / "notes-archive").glob("*.md")) if (ARCH / "notes-archive").exists() else set()
    files |= set(out)
    for p in files:
        after.update(out.get(p, read(p)))
    lost = before - after
    lost = {k: v for k, v in lost.items() if k.strip()}
    return sum(lost.values()), lost


def main():
    only_check = "--check" in sys.argv
    out = {} if only_check else plan()
    n, lost = check(out)
    moved = sum(len(read(p)) - len(out[p]) for p in (NOTES, SEO) if p in out)
    if n:
        print(f"lost = {n} — ไม่เขียนอะไร")
        for k in lost:
            print("  หาย:", k)
        sys.exit(1)
    for p, lines in out.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"lost = 0 · ย้าย {max(moved,0)} บรรทัด")


if __name__ == "__main__":
    main()
