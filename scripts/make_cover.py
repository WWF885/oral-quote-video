#!/usr/bin/env python3
"""Create the editorial-v1 720x1280 cover for 口播金句视频.

Template (editorial-v1):
- 720x1280, base frame from clean1
- Lower-third two-line title: Noto Sans CJK SC Black 150px, white + #E8C36A,
  block top y=780 (2x4 -> text bottom ~1091, visual ~1112), never covers the face
- Deep-navy bottom scrim (y=640..1200, max alpha 150), subtle vignette + grain
- Top masthead: 海峡旅者 · 王文锋 AI + date + thin gold rule at y=82
- Centered gold divider at y=1143 + tracked uppercase English subline at y~1164

Usage:
  python3 make_cover.py --frame frame_cover.jpg --line1 带着热爱 --line2 继续向前 \
      --english "KEEP MOVING FORWARD WITH PASSION" --date 2027.01.02 \
      --out cover.png [--title-layer title_layer.png]
"""
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

DEFAULT_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
DEFAULT_MEDIUM = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
W, H = 720, 1280
TEMPLATE = "editorial-v1"


def hex_rgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def today_shanghai():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y.%m.%d")
    except Exception:
        return datetime.now(timezone(timedelta(hours=8))).strftime("%Y.%m.%d")


def tracked_width(text, font, tracking):
    widths = [font.getlength(ch) for ch in text]
    return sum(widths) + tracking * max(0, len(text) - 1), widths


def draw_tracked(draw, center_y, text, font, fill, tracking, widths=None):
    """Draw centered text with letter-spacing; return total_width."""
    if widths is None:
        _, widths = tracked_width(text, font, tracking)
    total = sum(widths) + tracking * max(0, len(text) - 1)
    asc = font.getbbox("H")[1]
    x = (W - total) / 2
    for ch, w in zip(text, widths):
        if ch != " ":
            draw.text((x, center_y - asc), ch, font=font, fill=fill)
        x += w + tracking
    return total


def fit_tracked(draw, center_y, text, font_path, index, size, fill, tracking, max_width):
    """Fit English subline within max_width by tightening tracking, then shrinking font."""
    font = ImageFont.truetype(font_path, size, index=index)
    for t in (tracking, 2.2, 1.6, 1.2):
        total, widths = tracked_width(text, font, t)
        if total <= max_width:
            draw_tracked(draw, center_y, text, font, fill, t, widths)
            return total, size, t
    new_size = max(12, int(size * max_width / total))
    font = ImageFont.truetype(font_path, new_size, index=index)
    while new_size > 12:
        total, widths = tracked_width(text, font, 1.2)
        if total <= max_width:
            break
        new_size -= 1
        font = ImageFont.truetype(font_path, new_size, index=index)
    total, widths = tracked_width(text, font, 1.2)
    draw_tracked(draw, center_y, text, font, fill, 1.2, widths)
    return total, new_size, 1.2


def main():
    ap = argparse.ArgumentParser(description="Create the editorial-v1 cover (720x1280).")
    ap.add_argument("--frame", required=True, help="Clean frame from clean1 (watermark-free)")
    ap.add_argument("--line1", required=True, help="First title line, e.g. 带着热爱")
    ap.add_argument("--line2", required=True, help="Second title line, e.g. 继续向前")
    ap.add_argument("--english", required=True, help="Uppercase English subline shown under title")
    ap.add_argument("--date", default="", help="Masthead date YYYY.MM.DD; default: today Asia/Shanghai")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title-layer", default="")
    ap.add_argument("--font", default=DEFAULT_BLACK)
    ap.add_argument("--font-index", type=int, default=2)
    ap.add_argument("--font-medium", default=DEFAULT_MEDIUM)
    ap.add_argument("--font-medium-index", type=int, default=2)
    ap.add_argument("--size", type=int, default=150)
    ap.add_argument("--gap", type=int, default=18)
    ap.add_argument("--max-width", type=int, default=640)
    ap.add_argument("--title-top", type=int, default=780)
    ap.add_argument("--max-bottom", type=int, default=1135)
    ap.add_argument("--color1", default="#FFFFFF")
    ap.add_argument("--color2", default="#E8C36A")
    ap.add_argument("--accent", default="#F5D28C")
    ap.add_argument("--soft", default="#F2F0EA")
    ap.add_argument("--masthead", default="海峡旅者 · 王文锋 AI")
    ap.add_argument("--scrim-start", type=int, default=640)
    ap.add_argument("--scrim-end", type=int, default=1200)
    ap.add_argument("--scrim-alpha", type=int, default=150)
    ap.add_argument("--vignette", type=float, default=0.16)
    ap.add_argument("--grain", type=float, default=2.0)
    ap.add_argument("--grain-seed", type=int, default=20260101)
    args = ap.parse_args()

    date_str = args.date.strip() or today_shanghai()
    accent_rgb = hex_rgb(args.accent)
    soft_rgb = hex_rgb(args.soft)
    title_lines = [(args.line1, hex_rgb(args.color1)), (args.line2, hex_rgb(args.color2))]

    # ---------- 1) title layer ----------
    if len(args.line1) > 4 or len(args.line2) > 4:
        print("WARN: 封面标题超过每行 4 字，将按原话照排并在安全宽度内等比缩放")

    font_size = args.size
    font = ImageFont.truetype(args.font, font_size, index=args.font_index)

    def measure(f):
        out = []
        for t, c in title_lines:
            b = f.getbbox(t)
            out.append((b, b[2] - b[0], b[3] - b[1]))
        return out

    metrics = measure(font)
    max_w = max(m[1] for m in metrics)
    if max_w > args.max_width:
        scale = args.max_width / max_w
        font_size = max(40, int(args.size * scale))
        font = ImageFont.truetype(args.font, font_size, index=args.font_index)
        metrics = measure(font)
        max_w = max(m[1] for m in metrics)
        print(f"WARN: 标题超出安全宽度，字号 {args.size} -> {font_size}px")

    total_h = sum(m[2] for m in metrics) + args.gap
    top = args.title_top
    bottom = top + total_h
    if bottom > args.max_bottom:
        raise SystemExit(
            f"封面标题底边 y={bottom} 超过安全线 y={args.max_bottom}；"
            "请缩短标题、减小字号或使用更靠上的底图。"
        )

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    y = top
    for (t, c), (b, w, h) in zip(title_lines, metrics):
        x = (W - w) // 2 - b[0]
        sd.text((x + 4, y - b[1] + 4), t, font=font, fill=(0, 0, 0, 255))
        y += h + args.gap
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    r, g, bch, a = shadow.split()
    a = a.point(lambda v: int(v * 0.55))
    shadow = Image.merge("RGBA", (r, g, bch, a))

    text = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text)
    y = top
    for (t, c), (b, w, h) in zip(title_lines, metrics):
        x = (W - w) // 2 - b[0]
        td.text((x, y - b[1]), t, font=font, fill=c + (255,))
        y += h + args.gap
    title_layer = Image.alpha_composite(shadow, text)
    if args.title_layer:
        Path(args.title_layer).parent.mkdir(parents=True, exist_ok=True)
        title_layer.save(args.title_layer)

    # ---------- 2) base + bottom scrim + title ----------
    base = Image.open(args.frame).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    yy = np.arange(H, dtype=np.float32)
    t = np.clip((yy - args.scrim_start) / (args.scrim_end - args.scrim_start), 0, 1)
    s = t * t * (3 - 2 * t)
    alpha = (s * args.scrim_alpha).astype(np.uint8)
    scrim = np.zeros((H, W, 4), dtype=np.uint8)
    scrim[:, :, 0] = 8
    scrim[:, :, 1] = 18
    scrim[:, :, 2] = 28
    scrim[:, :, 3] = alpha[:, None]
    base_with_scrim = Image.alpha_composite(base, Image.fromarray(scrim, "RGBA"))
    composed = Image.alpha_composite(base_with_scrim, title_layer)

    # ---------- 3) vignette + fine grain (unifies photo + scrim + title) ----------
    arr = np.asarray(composed.convert("RGB")).astype(np.float32)
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (gx - W / 2) / (W / 2)
    dy = (gy - H / 2) / (H / 2)
    rad = np.sqrt(dx * dx + dy * dy)
    vig = np.clip((rad - 0.55) / 0.8, 0, 1) ** 1.6
    arr *= (1 - args.vignette * vig)[..., None]
    if args.grain > 0:
        rng = np.random.default_rng(args.grain_seed)
        arr = np.clip(arr + rng.normal(0, args.grain, (H, W, 1)), 0, 255)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # ---------- 4) masthead + hairline + divider + English subline ----------
    d = ImageDraw.Draw(img, "RGBA")
    font_brand = ImageFont.truetype(args.font_medium, 18, index=args.font_medium_index)
    font_date = ImageFont.truetype(args.font_medium, 16, index=args.font_medium_index)
    font_en = ImageFont.truetype(args.font_medium, 17, index=args.font_medium_index)
    soft = soft_rgb + (222,)
    date_col = soft_rgb + (190,)
    accent = accent_rgb + (235,)
    x0, x1 = 40, W - 40
    d.text((x0, 44), args.masthead, font=font_brand, fill=soft)
    date_w = d.textlength(date_str, font=font_date)
    d.text((x1 - date_w, 45), date_str, font=font_date, fill=date_col)
    d.line([(x0, 82), (x1 - 1, 82)], fill=accent_rgb + (170,), width=1)
    d.line([(x0, 83), (x1 - 1, 83)], fill=accent_rgb + (70,), width=1)

    div_w = 64
    d.line([(W / 2 - div_w / 2, 1143), (W / 2 + div_w / 2, 1143)],
           fill=accent_rgb + (190,), width=2)
    en_w, en_size, en_track = fit_tracked(
        d, 1164, args.english, args.font_medium, args.font_medium_index,
        17, soft, 2.8, args.max_width
    )

    out = img.convert("RGB")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out.save(args.out)

    print(json.dumps({
        "out": args.out,
        "template": TEMPLATE,
        "canvas": [W, H],
        "title_font_px": font_size,
        "title_top": top,
        "title_bottom": bottom,
        "title_widths": [m[1] for m in metrics],
        "title_max_width": max_w,
        "date": date_str,
        "masthead": args.masthead,
        "english": args.english,
        "english_font_px": en_size,
        "english_tracking": round(en_track, 2),
        "english_width": round(en_w, 1),
        "title_layer": args.title_layer or None,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
