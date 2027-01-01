#!/usr/bin/env python3
"""Detect eye-blink candidates in a talking-head video using MediaPipe FaceLandmarker.

Usage:
  python3 blink_check.py video.mp4 [--json out.json] [--ear-threshold 0.23] [--model path]
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = SKILL_ROOT / "assets" / "models" / "face_landmarker.task"
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def eye_aspect_ratio(pts, ids, w, h):
    p = np.array([[pts[k].x * w, pts[k].y * h] for k in ids], dtype=float)
    v1 = np.linalg.norm(p[1] - p[5])
    v2 = np.linalg.norm(p[2] - p[4])
    hd = np.linalg.norm(p[0] - p[3])
    return float((v1 + v2) / (2 * hd)) if hd > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--json", default="")
    ap.add_argument("--model", default=str(DEFAULT_MODEL))
    ap.add_argument("--ear-threshold", type=float, default=0.23)
    ap.add_argument("--min-gap", type=float, default=0.18, help="minimum seconds between blink candidates")
    args = ap.parse_args()

    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"cannot open video: {args.video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    opts = vision.FaceLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=args.model),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=1,
        min_face_detection_confidence=0.3,
        min_face_presence_confidence=0.3,
        min_tracking_confidence=0.3,
    )
    rows = []
    with vision.FaceLandmarker.create_from_options(opts) as lm:
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = lm.detect_for_video(
                mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb),
                int(round(i * 1000 / fps)),
            )
            if res.face_landmarks:
                pts = res.face_landmarks[0]
                ear = (eye_aspect_ratio(pts, LEFT_EYE, w, h) + eye_aspect_ratio(pts, RIGHT_EYE, w, h)) / 2
                rows.append({"i": i, "t": round(i / fps, 3), "ear": round(ear, 4)})
            else:
                rows.append({"i": i, "t": round(i / fps, 3), "ear": None})
            i += 1
    cap.release()

    vals = [r for r in rows if r["ear"] is not None]
    if not vals:
        raise SystemExit("no face detected")
    med = float(np.median([r["ear"] for r in vals]))
    thr = min(args.ear_threshold, med * 0.80)
    cands = []
    for j in range(1, len(vals) - 1):
        r, prev, nxt = vals[j], vals[j - 1], vals[j + 1]
        if r["ear"] <= thr and r["ear"] <= prev["ear"] and r["ear"] <= nxt["ear"]:
            if not cands or r["t"] - cands[-1]["t"] >= args.min_gap:
                cands.append({"t": r["t"], "ear": r["ear"]})
    times = [c["t"] for c in cands]
    gaps = [round(times[k + 1] - times[k], 2) for k in range(len(times) - 1)]
    result = {
        "video": str(args.video),
        "fps": fps,
        "frames": len(rows),
        "detected": len(vals),
        "ear_median": round(med, 4),
        "threshold": round(thr, 4),
        "blink_candidates": times,
        "gaps": gaps,
        "max_gap": max(gaps) if gaps else None,
        "note": "候选眨眼点仅作辅助；需结合抽帧看是否真正闭眼，并检查片头/片尾长间隔。",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps({"result": result, "frames": rows}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
