#!/usr/bin/env python3
"""Convert MediaKit Detailed OCR JSON into erase-video-subtitle-pro segments JSON.

Usage:
  python3 make_erase_segments.py ocr_result.json --width 720 --height 1280 \
      --out erase_segments.json [--pad 8] [--merge-gap 0.12]
"""
import argparse
import json
import re
from pathlib import Path

DEFAULT_KEYWORDS = ["豆包AI生成", "AI生成", "生成"]


def is_watermark(text: str):
    t = re.sub(r"\s+", "", text or "")
    return t in DEFAULT_KEYWORDS or ("豆包" in t and "AI" in t) or t in {"AI", "豆包"}


def rect_of(loc, w, h, pad):
    x0 = max(0, int(loc["top_left_x"]) - pad)
    y0 = max(0, int(loc["top_left_y"]) - pad)
    x1 = min(w, int(loc["bottom_right_x"]) + pad)
    y1 = min(h, int(loc["bottom_right_y"]) + pad)
    return x0, y0, x1, y1


def overlap_or_touch(a, b, margin=24):
    return not (a[2] < b[0] - margin or b[2] < a[0] - margin or a[3] < b[1] - margin or b[3] < a[1] - margin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ocr_json")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--pad", type=int, default=8)
    ap.add_argument("--merge-gap", type=float, default=0.12)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    data = json.loads(Path(args.ocr_json).read_text(encoding="utf-8"))
    subs = data.get("subtitles", data.get("result", {}).get("subtitles", []))
    items = []
    for s in subs:
        if s.get("text_label") != "Others":
            continue
        if not is_watermark(s.get("subtitle_text", "")):
            continue
        loc = s.get("text_location")
        if not loc:
            continue
        items.append({
            "start": float(s["start_time"]),
            "end": float(s["end_time"]),
            "rect": rect_of(loc, args.width, args.height, args.pad),
        })
    items.sort(key=lambda x: x["start"])
    merged = []
    for it in items:
        if merged:
            last = merged[-1]
            if it["start"] - last["end"] <= args.merge_gap and overlap_or_touch(last["rect"], it["rect"]):
                last["end"] = max(last["end"], it["end"])
                a, b = last["rect"], it["rect"]
                last["rect"] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                continue
        merged.append(dict(it))

    duration = float(data.get("duration") or (max([x["end"] for x in merged]) if merged else 0))
    segs = []
    for m in merged:
        x0, y0, x1, y1 = m["rect"]
        segs.append({
            "start_time": round(max(0.0, m["start"] - 0.05), 3),
            "end_time": round(min(duration, m["end"] + 0.05), 3),
            "erase_ratio_location": [{
                "top_left_x": round(x0 / args.width, 4),
                "top_left_y": round(y0 / args.height, 4),
                "bottom_right_x": round(x1 / args.width, 4),
                "bottom_right_y": round(y1 / args.height, 4),
            }],
        })
    out = {"mode": "selected", "segments": segs}
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"items": len(items), "segments": len(segs), "out": args.out}, ensure_ascii=False))


if __name__ == "__main__":
    main()
