#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_diacritics.py — warn when Vietnamese text has lost its accent marks.

Why this exists: a Vietnamese quote once shipped to a public page with the accents
stripped. In Vietnamese that is not a typo, it changes the words. "Dang van chuyen"
(being shipped) contains the letters of "huy" (cancelled) — which is exactly how a
piece of my software once marked 41 live orders as cancelled.

Runs as a PostToolUse hook on Write/Edit. Reads the tool payload as JSON on stdin,
prints a warning to stderr, and ALWAYS exits 0. A gate that blocks gets disabled;
a gate that shouts stays switched on.

    python check_diacritics.py < payload.json
"""
import json, re, sys, unicodedata

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Words that are unambiguously Vietnamese and are almost always written with marks.
# If we see the bare form, somebody has stripped the accents.
BARE = {
    "khong": "không", "duoc": "được", "nguoi": "người", "nhung": "nhưng",
    "viec": "việc", "thoi gian": "thời gian", "hang": "hàng", "dat hang": "đặt hàng",
    "khach hang": "khách hàng", "dia chi": "địa chỉ", "dien thoai": "điện thoại",
    "thanh toan": "thanh toán", "van chuyen": "vận chuyển", "huy": "huỷ",
    "hoan tien": "hoàn tiền", "so luong": "số lượng", "tong tien": "tổng tiền",
    "ten": "tên", "gia": "giá", "moi": "mới", "cu": "cũ", "ngay": "ngày",
    "thang": "tháng", "nam": "năm", "gio": "giờ", "cam on": "cảm ơn",
    "xin chao": "xin chào", "vui long": "vui lòng", "chua": "chưa", "roi": "rồi",
}
MARKED = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩị"
                    r"òóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]", re.I)


def looks_vietnamese(text):
    """Only complain about files that are trying to be Vietnamese in the first place."""
    return bool(MARKED.search(text)) or sum(
        1 for w in BARE if re.search(r"\b%s\b" % re.escape(w), text, re.I)) >= 3


def offenders(text):
    hits = []
    for bare, correct in BARE.items():
        for m in re.finditer(r"\b%s\b" % re.escape(bare), text, re.I):
            line = text.count("\n", 0, m.start()) + 1
            hits.append((line, m.group(0), correct))
    return hits


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    inp = payload.get("tool_input") or {}
    path = inp.get("file_path") or inp.get("path") or "(unknown file)"
    text = inp.get("content") or inp.get("new_string") or ""
    if not text or not looks_vietnamese(text):
        return 0

    hits = offenders(text)
    if not hits:
        return 0

    print("\n  ⚠  Vietnamese without diacritics in %s" % path, file=sys.stderr)
    print("     Vietnamese with the marks stripped is not a typo — it is different words.",
          file=sys.stderr)
    for line, found, correct in hits[:8]:
        print("       line %-4d  %-14s →  %s" % (line, found, correct), file=sys.stderr)
    if len(hits) > 8:
        print("       ...and %d more" % (len(hits) - 8), file=sys.stderr)
    print("", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
