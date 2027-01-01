#!/usr/bin/env python3
"""Render the Seedance prompt for a 15s Wang Wenfeng oral-quote video.

Usage:
  python3 render_prompt.py --script-file script.txt --theme "带着热爱继续向前" \
      --out prompt.txt [--segments-json segments.json] [--blinks 2.2,5.0,7.9,10.7,13.5]
"""
import argparse
import itertools
import json
import re
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL_ROOT / "assets" / "templates" / "prompt_template.txt"

DEFAULT_OUTFIT = "深蓝色休闲西装外套、内搭白色圆领T恤"
DEFAULT_SCENE = (
    "场景为平潭海峡号客轮码头：人物站在码头前景，画面只露出人物脚下的一小段码头地面与临海护栏，"
    "绝不出现停船泊位、系缆桩、登船跳板或延伸到海里的栈桥；人物身后完全是开阔的台湾海峡海面，"
    "清晨金色阳光洒在海面上；白色海峡号高速客滚船独自停在人物右后方约三百米外的海中央，"
    "整艘船四周被开阔海水包围，船底吃水线贴着海面，船周围看不到任何码头、岸线、防波堤、礁石或陆地，"
    "船与前景码头之间是宽阔海水、绝不相连；远处只有平缓海平线与暖色晨光，没有岸线建筑、没有山体、"
    "没有其他船只、没有第二艘船；海风轻拂，背景自然虚化，但海峡号船体与船身文字保持清晰。"
)
DEFAULT_KEYWORDS = "“别等完美”“把目标拆小”“把脚步放稳”“慢一点没关系”“只要不停”“带着热爱”“继续向前”"


def split_sentences(text: str):
    parts = re.findall(r"[^。！？!?]+[。！？!?]?", text.strip())
    return [p.strip() for p in parts if p.strip()]


def chunk_text(text: str, n: int):
    """Fallback split when there are fewer than n sentences."""
    total = len(text)
    cuts = [round(total * i / n) for i in range(1, n)]
    out, prev = [], 0
    for c in cuts + [total]:
        chunk = text[prev:c].strip()
        if chunk:
            out.append(chunk)
        prev = c
    while len(out) < n:
        out.append("")
    return out[:n]


def split_segments(text: str, n: int = 4):
    sents = split_sentences(text)
    if len(sents) < n:
        return chunk_text(text, n)
    if len(sents) == n:
        return sents
    total = sum(len(s) for s in sents)
    target = total / n
    best, best_score = None, 1e18
    for cuts in itertools.combinations(range(1, len(sents)), n - 1):
        bounds = (0,) + cuts + (len(sents),)
        groups = [sents[bounds[i]:bounds[i + 1]] for i in range(n)]
        lens = [sum(len(s) for s in g) for g in groups]
        score = max(abs(x - target) for x in lens) + 0.35 * (max(lens) - min(lens))
        if score < best_score:
            best_score, best = score, groups
    return ["".join(g) for g in best]


def fmt_time(x: float):
    if abs(x - round(x)) < 1e-6:
        return str(int(round(x)))
    return f"{x:.2f}".rstrip("0").rstrip(".")


def build_segments(script: str, duration: float, blinks, segments_json=None):
    if segments_json:
        raw = json.loads(Path(segments_json).read_text(encoding="utf-8"))
        segs = [{"start": float(s["start"]), "end": float(s["end"]), "text": s["text"]} for s in raw]
    else:
        texts = split_segments(script, 4)
        lengths = [max(len(t), 1) for t in texts]
        total = sum(lengths)
        segs, cur = [], 0.0
        for i, (t, ln) in enumerate(zip(texts, lengths)):
            end = duration if i == len(texts) - 1 else round(cur + duration * ln / total, 2)
            segs.append({"start": round(cur, 2), "end": end, "text": t})
            cur = end
    for s in segs:
        s["start"] = round(float(s["start"]), 2)
        s["end"] = round(float(s["end"]), 2)
    return segs


def blink_phrase(times):
    if not times:
        return ""
    if len(times) == 1:
        return f"第{fmt_time(times[0])}秒处完成一次完整自然眨眼，眼皮闭合再睁开，说话不中断。"
    ts = "、".join(f"第{fmt_time(t)}秒" for t in times)
    return f"{ts}各完成一次完整自然眨眼，眼皮闭合再睁开，说话不中断。"


def build_segment_block(segs, blinks, duration: float):
    blocks = []
    for i, s in enumerate(segs):
        st, en, text = s["start"], s["end"], s["text"].strip()
        seg_blinks = [b for b in blinks if st - 0.05 <= b < en - 0.05]
        head = (
            f"{fmt_time(st)}–{fmt_time(en)}秒（口播，中景七分身，正面平视，固定机位，"
            "人物位于画面左侧三分之一略靠上，一镜到底）："
        )
        tail = "手势始终低于胸口、在工牌两侧，不经过工牌前方；"
        if i == 0:
            body = (
                "0.0秒人物双唇自然闭合、目光直视镜头、带自信笑意，随即立即开口，不留空白停顿；"
                "0.3–1.0秒右手在腰侧（胸口以下、工牌右下方）轻轻抬起，掌心向上小幅一摊，动作简单缓慢；"
                f"1.1–{fmt_time(max(1.1, en - 0.1))}秒右手自然放回身侧，双手放松垂在身体两侧，不再做其他手势；"
            )
            tone = "语气沉稳明亮，"
        elif i == 1:
            body = (
                f"{fmt_time(st)}–{fmt_time(st + 0.9)}秒双手放松垂在身体两侧，右手保持不动；"
                f"{fmt_time(st + 0.9)}–{fmt_time(st + 1.8)}秒左手在腰侧（胸口以下、工牌左下方）轻轻向外小幅一摊，掌心向上，动作简单缓慢；"
                f"{fmt_time(st + 1.8)}–{fmt_time(en - 0.1)}秒左手自然放回身侧，双手放松垂在身体两侧，不再做其他手势；"
            )
            tone = "语气沉稳舒展开来、带希望感，"
        elif i == 2:
            body = (
                f"{fmt_time(st)}–{fmt_time(en)}秒双手几乎全程自然放松垂在身体两侧，只随呼吸有轻微自然起伏，"
                "不做主动手势，不抬手、不摆臂；"
            )
            tone = "语气坚定有力量，"
        else:
            body = (
                f"{fmt_time(st)}–{fmt_time(st + 0.9)}秒双手在腰侧（胸口以下、工牌两侧）略微向外打开，掌心向上轻轻一送，"
                "动作小、不举过肩、不遮工牌；"
                f"{fmt_time(st + 0.9)}–{fmt_time(max(st + 0.9, en - 0.8))}秒双手自然放回身侧；"
                "最后约0.6秒嘴角带自信温暖微笑收尾，不点头；"
            )
            tone = "语气昂扬坚定，"
        blink = blink_phrase(seg_blinks)
        end_note = "15.0秒自然微笑收尾。" if i == len(segs) - 1 else ""
        blocks.append(
            f"{head}{body}{tail}{tone}说：“{text}”（注意：仅发声，无字幕）{blink}"
            f"{end_note}（不要字幕，不要任何画面文字）"
        )
    return "\n".join(blocks)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--script")
    g.add_argument("--script-file")
    ap.add_argument("--theme", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", type=float, default=15.0)
    ap.add_argument("--outfit", default=DEFAULT_OUTFIT)
    ap.add_argument("--scene-desc", default=DEFAULT_SCENE)
    ap.add_argument("--keywords", default=DEFAULT_KEYWORDS)
    ap.add_argument("--blinks", default="", help="comma separated seconds; default evenly spaced 5 blinks")
    ap.add_argument("--segments-json", default="")
    args = ap.parse_args()

    script = args.script_file and Path(args.script_file).read_text(encoding="utf-8").strip() or args.script.strip()
    if args.blinks.strip():
        blinks = sorted(float(x) for x in re.split(r"[,，\s]+", args.blinks.strip()) if x)
    else:
        blinks = [round(args.duration * i / 6, 1) for i in range(1, 6)]
    segs = build_segments(script, args.duration, blinks, args.segments_json or None)
    gaps = [round(blinks[i + 1] - blinks[i], 1) for i in range(len(blinks) - 1)]
    gap_txt = f"约{min(gaps):.1f}–{max(gaps):.1f}秒" if gaps else "约3秒"
    blink_points = "、".join(f"第{fmt_time(b)}秒" for b in blinks)

    template = TEMPLATE.read_text(encoding="utf-8")
    out = (
        template.replace("{{OUTFIT}}", args.outfit)
        .replace("{{SCENE_DESC}}", args.scene_desc)
        .replace("{{THEME}}", args.theme)
        .replace("{{KEYWORDS}}", args.keywords)
        .replace("{{SCRIPT}}", script)
        .replace("{{BLINK_POINTS}}", blink_points)
        .replace("{{BLINK_GAPS}}", gap_txt)
        .replace("{{SEGMENT_BLOCK}}", build_segment_block(segs, blinks, args.duration))
    )
    Path(args.out).write_text(out, encoding="utf-8")
    print(json.dumps({"out": args.out, "chars": len(out), "segments": segs, "blinks": blinks}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
