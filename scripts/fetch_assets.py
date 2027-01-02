#!/usr/bin/env python3
"""Download the fixed reference images, tail image and blink model.

Run once after cloning the repository:

    python3 scripts/fetch_assets.py
"""
import argparse
import urllib.request
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]

ASSETS = {
    "assets/refs/person_01_side.jpg": "https://aka.doubaocdn.com/s/1UAlj8YaeB",
    "assets/refs/person_02_front.jpg": "https://aka.doubaocdn.com/s/HCuyYPUUU4",
    "assets/refs/person_03_side_close.jpg": "https://aka.doubaocdn.com/s/e7OIa9LtDl",
    "assets/refs/person_04_front_close.jpg": "https://aka.doubaocdn.com/s/jI46rrCPN6",
    "assets/refs/body_shape.png": "https://aka.doubaocdn.com/s/GRZqhk45f1",
    "assets/refs/badge_front_2026.png": "https://aka.doubaocdn.com/s/HZnfdBPN9b",
    "assets/refs/badge_02_silver.jpg": "https://aka.doubaocdn.com/s/9mfN9hJK1r",
    "assets/refs/watch_side.jpg": "https://aka.doubaocdn.com/s/60vcpxyUWl",
    "assets/refs/watch_strap.jpg": "https://aka.doubaocdn.com/s/PvyF6Hvy2Z",
    "assets/refs/haixia_side.png": "https://aka.doubaocdn.com/s/fOi1Hjj7kh",
    "assets/tail/tail_haixia_traveler.png": "https://aka.doubaocdn.com/s/fd2QMQRnvp",
    "assets/models/face_landmarker.task": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite existing files")
    args = ap.parse_args()
    for rel, url in ASSETS.items():
        out = SKILL_ROOT / rel
        if out.exists() and not args.force:
            print(f"skip  {rel} ({out.stat().st_size} bytes)")
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        print(f"fetch {rel}")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            out.write_bytes(r.read())
        print(f"  -> {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
