#!/usr/bin/env python3
"""Composite erase output back onto the raw video only inside watermark rectangles.

This preserves the original pixels everywhere else and feathers the replaced rectangles.

Usage:
  python3 compose_clean.py --raw raw.mp4 --clean erase.mp4 \
      --segments erase_segments.json --out clean1.mp4 [--feather 9]
"""
import argparse
import json
import subprocess

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--clean", required=True)
    ap.add_argument("--segments", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--feather", type=float, default=9.0)
    ap.add_argument("--crf", type=int, default=14)
    args = ap.parse_args()

    raw = cv2.VideoCapture(args.raw)
    clean = cv2.VideoCapture(args.clean)
    if not raw.isOpened() or not clean.isOpened():
        raise SystemExit("cannot open raw/clean video")
    fps = raw.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(raw.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(raw.get(cv2.CAP_PROP_FRAME_HEIGHT))
    segs = json.load(open(args.segments, encoding="utf-8"))["segments"]
    masks = []
    for seg in segs:
        m = np.zeros((h, w), np.float32)
        for r in seg.get("erase_ratio_location", []):
            x0, y0 = int(r["top_left_x"] * w), int(r["top_left_y"] * h)
            x1, y1 = int(r["bottom_right_x"] * w), int(r["bottom_right_y"] * h)
            m[y0:y1, x0:x1] = 1.0
        m = cv2.GaussianBlur(m, (0, 0), args.feather)[..., None]
        masks.append((float(seg["start_time"]), float(seg["end_time"]), m))

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-r", str(fps), "-g", "48", args.out,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = 0
    while True:
        ok1, a = raw.read()
        ok2, b = clean.read()
        if not ok1 or not ok2:
            break
        t = n / fps
        out = a.astype(np.float32)
        for s, e, m in masks:
            if s - 0.05 <= t <= e + 0.05:
                out = out * (1 - m) + b.astype(np.float32) * m
        p.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
        n += 1
    p.stdin.close()
    rc = p.wait()
    print(json.dumps({"frames": n, "out": args.out, "rc": rc}))
    if rc != 0:
        raise SystemExit(rc)


if __name__ == "__main__":
    main()
