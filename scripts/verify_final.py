#!/usr/bin/env python3
"""Verify final video specs and optional OCR result.

Usage:
  python3 verify_final.py final.mp4 [--ocr-json ocr_final_result.json] [--json out.json]
"""
import argparse
import json
import subprocess
from pathlib import Path


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path
    ])
    return json.loads(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--ocr-json", default="")
    ap.add_argument("--json", default="")
    ap.add_argument("--min-duration", type=float, default=16.5)
    ap.add_argument("--max-duration", type=float, default=17.6)
    args = ap.parse_args()

    info = probe(args.video)
    v = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    a = next((s for s in info["streams"] if s.get("codec_type") == "audio"), None)
    if not v:
        raise SystemExit("no video stream")
    fps = v.get("avg_frame_rate", "24/1")
    num, den = [float(x) for x in fps.split("/")]
    fps_val = num / den if den else 0
    dur = float(info["format"].get("duration", 0))
    issues = []
    if v.get("width") != 720 or v.get("height") != 1280:
        issues.append("resolution is not 720x1280")
    if abs(fps_val - 24.0) > 0.01:
        issues.append(f"fps is {fps_val}, expected 24")
    if not (args.min_duration <= dur <= args.max_duration):
        issues.append(f"duration {dur} outside [{args.min_duration}, {args.max_duration}]")
    if not a:
        issues.append("no audio stream")

    ocr_summary = None
    if args.ocr_json:
        ocr = json.loads(Path(args.ocr_json).read_text(encoding="utf-8"))
        subs = ocr.get("subtitles", [])
        texts = [s.get("subtitle_text", "") for s in subs]
        wm = [t for t in texts if "豆包" in t or "AI生成" in t]
        sub_labels = [t for t in texts if any(s.get("subtitle_text") == t and s.get("text_label") == "Subtitle" for s in subs)]
        if wm:
            issues.append(f"watermark text found: {wm}")
        if sub_labels:
            issues.append(f"subtitle text found: {sub_labels}")
        ocr_summary = {"total": len(subs), "watermark": wm, "subtitle_label_count": len(sub_labels), "texts": texts}

    result = {
        "video": args.video,
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": round(fps_val, 3),
        "nb_frames": int(v.get("nb_frames", 0)),
        "duration": round(dur, 3),
        "video_codec": v.get("codec_name"),
        "audio_codec": a.get("codec_name") if a else None,
        "ocr": ocr_summary,
        "issues": issues,
        "ok": len(issues) == 0,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
