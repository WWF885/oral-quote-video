#!/usr/bin/env python3
"""Build final video: cover (1s) + clean talking clip + fixed tail (1s), with delayed raw audio.

Usage:
  python3 build_final.py --clean clean1.mp4 --audio-source raw.mp4 \
      --cover cover.png --tail tail.png --out final.mp4
"""
import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

W, H, FPS = 720, 1280, 24


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clean", required=True)
    ap.add_argument("--audio-source", required=True)
    ap.add_argument("--cover", required=True)
    ap.add_argument("--tail", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cover-sec", type=float, default=1.0)
    ap.add_argument("--tail-sec", type=float, default=1.0)
    ap.add_argument("--crf", type=int, default=14)
    args = ap.parse_args()

    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    cover = cv2.cvtColor(np.array(Image.open(args.cover).convert("RGB").resize((W, H), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
    tail = cv2.cvtColor(np.array(Image.open(args.tail).convert("RGB").resize((W, H), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
    cap = cv2.VideoCapture(args.clean)
    if not cap.isOpened():
        raise SystemExit("cannot open clean video")
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if f.shape[1] != W or f.shape[0] != H:
            raise SystemExit(f"unexpected clean frame size: {f.shape[1]}x{f.shape[0]}")
        frames.append(f)
    cover_n = int(round(args.cover_sec * FPS))
    tail_n = int(round(args.tail_sec * FPS))
    seq = [cover.copy() for _ in range(cover_n)] + frames + [tail.copy() for _ in range(tail_n)]
    total = len(seq) / FPS
    video_tmp = out.with_name(out.stem + "_video_only.mp4")
    audio_tmp = out.with_name(out.stem + "_audio.m4a")

    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "48", str(video_tmp),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in seq:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg video encode failed")

    delay_ms = int(round(args.cover_sec * 1000))
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", args.audio_source, "-vn",
        "-af", f"adelay={delay_ms}:all=1,apad=pad_dur={args.tail_sec + 1.0}",
        "-t", f"{total:.6f}", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(audio_tmp),
    ], check=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(video_tmp), "-i", str(audio_tmp), "-c:v", "copy", "-c:a", "copy",
        "-t", f"{total:.6f}", "-movflags", "+faststart", str(out),
    ], check=True)
    video_tmp.unlink(missing_ok=True)
    audio_tmp.unlink(missing_ok=True)
    print({"out": str(out), "clean_frames": len(frames), "total_frames": len(seq), "duration": round(total, 3)})


if __name__ == "__main__":
    main()
