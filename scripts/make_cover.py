#!/usr/bin/env python3
"""Create the standard 720x1280 cover with a two-line bold title.

Usage:
  python3 make_cover.py --frame f360.jpg --line1 带着热爱 --line2 继续向前 \
      --out cover.png [--title-layer title_layer.png]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

DEFAULT_FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W, H = 720, 1280


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--line1", required=True)
    ap.add_argument("--line2", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title-layer", default="")
    ap.add_argument("--font", default=DEFAULT_FONT)
    ap.add_argument("--font-index", type=int, default=2)
    ap.add_argument("--size", type=int, default=150)
    ap.add_argument("--gap", type=int, default=18)
    ap.add_argument("--max-bottom", type=int, default=766)
    ap.add_argument("--color1", default="#FFFFFF")
    ap.add_argument("--color2", default="#E8C36A")
    args = ap.parse_args()

    def hex_rgb(s):
        s = s.lstrip("#")
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

    if len(args.line1) > 4 or len(args.line2) > 4:
        print("WARN: 封面标题超过每行 4 字，将按用户原话照排")
    font = ImageFont.truetype(args.font, args.size, index=args.font_index)
    lines = [(args.line1, hex_rgb(args.color1)), (args.line2, hex_rgb(args.color2))]
    metrics = []
    for t, c in lines:
        b = font.getbbox(t)
        metrics.append((b, b[2] - b[0], b[3] - b[1]))
    total_h = sum(m[2] for m in metrics) + args.gap
    top = min((H - total_h) // 2, args.max_bottom - total_h)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    y = top
    for (t, c), (b, w, h) in zip(lines, metrics):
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
    for (t, c), (b, w, h) in zip(lines, metrics):
        x = (W - w) // 2 - b[0]
        td.text((x, y - b[1]), t, font=font, fill=c + (255,))
        y += h + args.gap
    layer = Image.alpha_composite(shadow, text)
    if args.title_layer:
        layer.save(args.title_layer)

    base = Image.open(args.frame).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    out = Image.alpha_composite(base, layer).convert("RGB")
    out.save(args.out)
    print({"out": args.out, "total_h": total_h, "top": top, "bottom": top + total_h,
           "widths": [m[1] for m in metrics]})


if __name__ == "__main__":
    main()
