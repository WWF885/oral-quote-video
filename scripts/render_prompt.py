#!/usr/bin/env python3
"""Render the Seedance prompt for a 15s Wang Wenfeng oral-quote video.

Usage:
  python3 render_prompt.py --script-file script.txt --theme "带着热爱继续向前" \
      --out prompt.txt [--mode ship|badge] [--sleeve long|short] \
      [--outfit "..."] [--scene-desc "..."] [--blinks 1.0,3.6,6.2,8.8,11.4,14.0]

Reference order (max 9 images):
  1-4  person_01..04 (always)
  5    body_shape (always)
  +    haixia_side (mode=ship) OR badge_front + badge_02_silver (mode=badge)
  +    watch_side + watch_strap (sleeve=short)
"""
import argparse
import itertools
import json
import re
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL_ROOT / "assets" / "templates" / "prompt_template.txt"

REFS = {
    "person_01_side": ("assets/refs/person_01_side.jpg", "https://aka.doubaocdn.com/s/1UAlj8YaeB"),
    "person_02_front": ("assets/refs/person_02_front.jpg", "https://aka.doubaocdn.com/s/HCuyYPUUU4"),
    "person_03_side_close": ("assets/refs/person_03_side_close.jpg", "https://aka.doubaocdn.com/s/e7OIa9LtDl"),
    "person_04_front_close": ("assets/refs/person_04_front_close.jpg", "https://aka.doubaocdn.com/s/jI46rrCPN6"),
    "body_shape": ("assets/refs/body_shape.png", "https://aka.doubaocdn.com/s/GRZqhk45f1"),
    "haixia_side": ("assets/refs/haixia_side.png", "https://aka.doubaocdn.com/s/fOi1Hjj7kh"),
    "badge_front": ("assets/refs/badge_front_2026.png", "https://aka.doubaocdn.com/s/HZnfdBPN9b"),
    "badge_02_silver": ("assets/refs/badge_02_silver.jpg", "https://aka.doubaocdn.com/s/9mfN9hJK1r"),
    "watch_side": ("assets/refs/watch_side.jpg", "https://aka.doubaocdn.com/s/60vcpxyUWl"),
    "watch_strap": ("assets/refs/watch_strap.jpg", "https://aka.doubaocdn.com/s/PvyF6Hvy2Z"),
}

DEFAULT_OUTFIT = "浅灰色休闲西装外套、内搭白色圆领T恤"
DEFAULT_KEYWORDS = "“别等完美”“把目标拆小”“把脚步放稳”“慢一点没关系”“只要不停”“带着热爱”“继续向前”"
DEFAULT_BLINKS = "1.0,3.6,6.2,8.8,11.4,14.0"

SHIP_SCENE = (
    "场景为清晨平潭海边开阔水域：人物近景站在海边，画面只拍到头顶到腰胯以下，画面里不出现地面、码头、岸边道路、栏杆或任何陆地；"
    "人物身后和画面两侧全部是开阔的台湾海峡海面与天空，清晨金色阳光洒在海面上，远处只有平直海平线。"
    "白色海峡号高速客滚船独自停在人物右后方约三百米外的海中央，整艘船完整可见，约占画面宽度30%，船底吃水线紧贴海面，"
    "船的上方、下方、左侧、右侧全部是海水，四周看不到任何码头、岸线、防波堤、栈桥、趸船、浮码头、礁石或陆地，也没有其他船只。"
)
BADGE_SCENE = (
    "场景为清晨平潭海边观景平台：人物近景站在开阔海滨步道前，画面只拍到头顶到腰胯以下，背景为开阔的台湾海峡海面与天空，"
    "清晨金色阳光洒在海面上，远处只有平直海平线；画面中绝不出现海峡号、其他船只、码头、泊位、栈桥、栏杆、防波堤、礁石或任何陆地，也没有其他人物。"
)

CN_NUM = ["零", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]


def cn_count(n: int) -> str:
    return CN_NUM[n] if 0 <= n <= 10 else str(n)


def build_refs(mode: str, sleeve: str):
    keys = ["person_01_side", "person_02_front", "person_03_side_close", "person_04_front_close", "body_shape"]
    if mode == "ship":
        keys.append("haixia_side")
    else:
        keys.extend(["badge_front", "badge_02_silver"])
    if sleeve == "short":
        keys.extend(["watch_side", "watch_strap"])
    if len(keys) > 9:
        raise SystemExit("too many reference images (>9)")
    return keys


def slots(keys):
    return {k: i + 1 for i, k in enumerate(keys)}


def build_ref_intro(mode: str, sleeve: str, sl):
    parts = [
        "素材1至素材4为同一人物王文锋的本人实拍参考图：素材1（侧面实拍）、素材2（正面实拍）、素材3（侧脸近景实拍）、素材4（正面近景实拍）。"
        "四张图仅用于锁定人物身份——脸型、五官、黑色半框眼镜、发型、肤色与年龄感；原图背景、原服装、拍摄角度、光线与构图全部剥离，不继承。",
        "素材5为人物体型上半身参考图（已裁掉头部、手表与背景）：只参考素材5中人物的肩宽、胸廓厚度、上臂围度、躯干比例与整体骨架，"
        "让王文锋保持宽肩、厚胸、敦实的真实中年男性体态；素材5中的酒红色西装、酒红色裤子、工牌、蓝色挂绳、麦克风、姿势、光线全部不继承，"
        "也不改变人物面部身份与当前服装；",
    ]
    if mode == "ship":
        parts.append("本视频全程不佩戴工牌、不佩戴挂绳、不夹领夹麦、" + ("不露手表。" if sleeve == "long" else "左腕正常佩戴固定手表。"))
        n = sl["haixia_side"]
        parts.append(
            f"素材{n}为「海峡号」高速客滚船的单船侧视外观参考图（唯一船体依据）：白色双体高速客滚船，船首双片体、深蓝色船首下部与蓝色水线，"
            f"白色船身侧面有蓝色海浪纹、蓝色「海峡号 / HAI XIA HAO」与蓝色「CSF」大字、深色长条舷窗、顶部驾驶室与烟囱；"
            f"船体造型、船头双片体、涂装、水线、舷窗、上层建筑与烟囱比例严格以素材{n}为准，不得改变船型、不得变形、不得变成普通单船体轮船。"
        )
    else:
        parts.append("本视频全程佩戴工牌与挂绳、" + ("不露手表。" if sleeve == "long" else "左腕正常佩戴固定手表。"))
        nf, nr = sl["badge_front"], sl["badge_02_silver"]
        parts.append(
            f"素材{nf}为已确认的「海峡号2026」工牌正面标准卡面参考图（以这张图为准）：左上「CSF 海峡高速」标志，右上「STAFF ID 工作证」，"
            "中央「王文锋 / WANG WENFENG」，其下「海峡号 · 高速客滚船」，右侧金色NFC标识与无线波纹，下方深蓝海面与海峡号客船、"
            "「海峡号 / HAI XIA HAO / CSF EXPRESS · 2026」，右下「CSF STAFF PASS 2026」，底部「OFFICIAL · STAFF PASS」。"
        )
        parts.append(
            f"素材{nr}为已确认的「02云母白钛银」工牌实物参考图：珠光云母白面板、厚实拉丝钛银金属边框、银色金属工牌夹、深蓝色编织挂绳。"
        )
    if sleeve == "short":
        n1, n2 = sl["watch_side"], sl["watch_strap"]
        parts.append(
            f"素材{n1}、素材{n2}为同一只固定手表的实拍参考图：银色抛光圆形金属表壳、圆形黑色息屏表盘（屏幕关闭）、棕色皮质表带、白色双线车缝；"
            "只参考这只表的款式、材质与配色，不继承原图背景与构图。"
        )
    return "".join(parts)


def build_scene_desc(mode: str, custom: str):
    if custom.strip():
        return custom.strip()
    return SHIP_SCENE if mode == "ship" else BADGE_SCENE


def build_sleeve_brief(sleeve: str, sl):
    if sleeve == "long":
        return "上装是长袖，两条袖子自然放下、长度到手腕，袖口自然盖住手腕；画面中不出现手表、表盘、表带，不露出手腕，不卷袖、不挽袖口、不抬腕、不做手表特写。"
    return (
        f"上装是短袖，前臂和手腕自然露出；左腕完整佩戴素材{sl['watch_side']}、素材{sl['watch_strap']}的固定手表"
        "（银色圆壳、黑色息屏、棕色皮表带白双线），不遮挡、不亮屏、不特写。"
    )


def accessory_summary(mode: str, sleeve: str):
    if mode == "ship":
        head = "长袖自然盖住手腕、不露手表" if sleeve == "long" else "短袖露出手腕并佩戴固定手表"
        return head + "，全程不佩戴工牌、无挂绳、无领夹麦"
    head = "长袖自然盖住手腕、不露手表" if sleeve == "long" else "短袖露出手腕并佩戴固定手表"
    return head + "，胸前佩戴02云母白钛银工牌、挂绳自然垂直"


def build_summary(theme: str, outfit: str, mode: str, sleeve: str, blinks):
    gaps = [blinks[i + 1] - blinks[i] for i in range(len(blinks) - 1)]
    avg = round(sum(gaps) / len(gaps), 1) if gaps else 2.6
    n = len(blinks)
    acc = accessory_summary(mode, sleeve)
    if mode == "ship":
        scene = f"王文锋站在海边开阔水域前，身后和两侧全是清晨海面与天空，白色海峡号高速客滚船独自停在右后方约三百米外的海中央、四周都是海水、不靠岸也不靠码头，面对镜头用15秒讲出“{theme}”的励志口播；他身穿{outfit}，{acc}，体型宽肩厚胸（参照素材5），双手动作简单克制、只在腰侧做少量自然小幅度手势；"
        layout = "画面右侧留出空间给海中央的海峡号，船体完整可见、不被人物遮挡，船身「CSF」与「海峡号」字样正向清晰；"
    else:
        scene = f"王文锋站在清晨平潭海边观景平台前，身后是开阔晨光海面与天空，画面中不出现海峡号或其他船只，面对镜头用15秒讲出“{theme}”的励志口播；他身穿{outfit}，{acc}，体型宽肩厚胸（参照素材5），双手动作简单克制、只在腰侧做少量自然小幅度手势；"
        layout = "背景保持干净开阔，不出现海峡号或其他船只，双手不遮挡胸前工牌；"
    return (
        scene
        + "单镜头固定机位连续口播，0.0秒立即开始，不设开头定格和任何静止停顿；首帧封面与片尾图后期另行处理，不在本视频中生成；"
        "9:16竖屏、中景（头顶到腰胯以下、七分身）、自然光、真实口播质感；人物位于画面左侧三分之一略靠上，头顶上方留约10%空间，"
        "人物高度约占画面68%、宽度不超过50%，镜头拉远不贴脸，双臂、双手始终完整入镜、不被画面边缘裁切手掌；"
        + layout
        + f"全片约每{avg}秒自然眨眼一次，共{n}次。"
    )


def build_person_block(mode: str, sleeve: str, sl):
    if mode == "ship":
        chest = "胸前不佩戴工牌，不出现工作证、蓝色挂绳、胸牌、胸针或领夹麦克风；胸前只露出上装和内搭T恤。"
        occ = "人物不遮挡右后方海面上的海峡号船体与船身文字；"
        gram_note = ""
    else:
        chest = (
            f"胸前佩戴素材{sl['badge_front']}、素材{sl['badge_02_silver']}的02云母白钛银工牌与深蓝挂绳，卡面完整清晰、不遮不挡；"
            "不出现第二张工牌或其他胸牌、胸针、领夹麦克风。"
        )
        occ = "人物不遮挡胸前工牌与挂绳；"
        gram_note = "与胸前工牌"
    return (
        "出镜人物固定为王文锋本人，身份严格与素材1–4一致；体型严格参照素材5：肩膀更宽、胸廓厚实饱满、上臂结实，上身骨架宽大敦实，"
        "穿上装时肩部和胸部自然撑起，不要窄肩、溜肩、瘦削单薄、细胳膊、小骨架；不瘦脸、不美颜、不磨皮、不年轻化、不换脸；"
        "不要变脸、不要换装、不要服装变化、不要多余人物、不要肢体畸形、不要AI感或塑料皮肤、不要闪切。"
        + chest
        + " 中景（头顶到腰胯以下、七分身），人物位于画面左侧三分之一略靠上，正面平视镜头；头顶上方留约10%空间，人物占画面高度约68%、宽度不超过50%，"
        "双臂与双手完整入镜、绝不在画面边缘裁切手掌，人物不挡住自己的手势；"
        + occ
        + " 表情生动有亲和力、带适量笑意，不点头、不摇头，头部稳定，只保留说话时自然的口型和表情。"
        "双手动作必须简单克制，绝不做复杂手势：双手大多数时间自然放松垂在身体两侧或轻放在腰侧，手指自然舒展；全片只保留3次简单小动作——"
        "开场右手在腰侧轻轻抬起、掌心向上小幅一摊；中段左手在腰侧轻轻向外一摊；结尾双手在腰侧略微打开、掌心向上轻轻一送后自然放下。"
        "不要捏手指、不要按压动作、不要双手同时举高、不要连续交替比划、不要快速变换手势、不要手势舞式表演、不要举过肩、不要伸到胸前中央；"
        "动作幅度小、节奏慢，每句最多一个简单动作，动作之间双手自然放回身侧休息；所有手势都在胸口以下、身体两侧，不经过胸前，不遮挡胸口"
        + gram_note
        + "。全程自然眨眼，不得全程瞪眼不眨。"
    )


def build_outfit_block(outfit: str, mode: str, sleeve: str, sl):
    badge_or_not = "胸前佩戴02云母白钛银工牌，深蓝挂绳自然垂直；" if mode == "badge" else "不佩戴工牌或挂绳；"
    if sleeve == "long":
        sleeve_full = (
            "上装为长袖，袖长到手腕，双臂自然下垂时袖口盖住手腕和腕表位置；全片不露出手腕、不出现手表、表盘、表带或任何腕部配饰，"
            "不准把袖子卷起或撸上去，不准抬腕看表，不准给手表特写；双手只在袖口以下自然露出手掌和手指。"
        )
    else:
        sleeve_full = (
            f"上装为短袖，袖口在上臂或肘部以上，前臂和手腕自然露出；左腕完整佩戴素材{sl['watch_side']}、素材{sl['watch_strap']}的固定手表："
            "银色抛光圆形金属表壳、圆形黑色息屏表盘（屏幕关闭）、棕色皮质表带、白色双线车缝；不得出现亮屏表盘、智能表盘界面或其他款式手表；"
            "不佩戴其他腕部配饰；不刻意抬腕亮表、不做手表特写，自然口播即可。"
        )
    return (
        f"全程身穿{outfit}，哑光面料质感，上装领口整洁、肩线挺括平直、肩部有结构感，上装在宽肩与厚胸处自然撑起，衣料有厚度和垂坠感，不紧绷、不臃肿；"
        "内搭圆领T恤，领口干净、无图案、无Logo；不系领带、不戴围巾、不佩戴胸针、不夹领夹麦克风；"
        + badge_or_not
        + sleeve_full
        + "服装颜色、款式、材质全程保持一致，不换装、不变色、不出现第二种上装。"
    )


def build_extra_blocks(mode: str, sleeve: str, sl):
    blocks = []
    if mode == "badge":
        nf, nr = sl["badge_front"], sl["badge_02_silver"]
        blocks.append(
            "【工牌要求】\n"
            f"全程佩戴素材{nr}的「02云母白钛银」工牌实物，卡面内容严格以素材{nf}正面标准卡面为准：左上CSF海峡高速标志、右上STAFF ID工作证、"
            "中央姓名「王文锋」及「WANG WENFENG」、其下「海峡号 · 高速客滚船」、右侧NFC标识、下方深蓝海面与海峡号客船、"
            "「海峡号 / HAI XIA HAO / CSF EXPRESS · 2026」、右下「CSF STAFF PASS 2026」、底部「OFFICIAL · STAFF PASS」。"
            "工牌位于胸前画面内完整清晰可见，不遮不挡、不变形、不换款、不缺字错字。卡面必须正向朝向镜头，文字正向清晰可辨：CSF标志居左、"
            "姓名“王文锋”从左到右正向排列（“王”在左、“文”在中、“锋”在右），不得镜像、不得左右翻转、不得倒置、不得错字、不得乱码、不得漏字；"
            "挂绳自然垂直，卡面不歪斜。画面为正像、非镜像自拍效果，工牌卡面文字始终按从左到右的正常方向阅读。"
        )
    if mode == "ship":
        n = sl["haixia_side"]
        blocks.append(
            "【海峡号外观与文字要求】\n"
            "人物右后方的海面上停着唯一的白色海峡号高速客滚船，整艘船独自停在海中央，四周三百六十度都是开阔海水，船底吃水线贴海；"
            "船身下方和周边只允许出现海水，画面中船身边上绝不出现码头、岸边、泊位、栈桥、系缆桩、护栏、防波堤、礁石、趸船、浮码头或任何陆地，"
            "绝不靠岸、绝不靠码头、绝不靠岸线；船头前方、船身两侧与船尾不得连接任何长方形浮台、登船平台或码头结构；"
            "不要让船停在码头边，不要让码头或路面出现在船底或船附近。"
            f"船体严格按素材{n}的外观：白色双体高速客滚船，白色船身、蓝色水线、船首双片体、蓝色海浪纹、蓝色「CSF」标志与「海峡号」字样、深色舷窗、顶部驾驶室与烟囱比例正确。"
            "船体结构完整、比例正常、线条笔直平滑，不扭曲、不变形、不拉伸、不压扁、不融化、不缺部件、不多出部件、不变成其他船型；"
            "船头、船尾、双片体、上层建筑全程保持稳定，不漂移、不闪烁、不切换。船身侧面朝向镜头，蓝色「CSF」标志与「海峡号」字样正向、清楚、可读，"
            f"不镜像、不倒置、不错字、不乱码、不被人物遮挡、不被模糊虚化；船身上的字只允许是素材{n}原有的「CSF」「海峡号」「HAI XIA HAO」等标识，不新增其他文字。"
            "船静止停泊，不航行、不拖出尾流、不激起大浪，只随水面轻微起伏。"
        )
    if sleeve == "short":
        n1, n2 = sl["watch_side"], sl["watch_strap"]
        blocks.append(
            "【短袖与手表要求】\n"
            f"左腕佩戴素材{n1}、素材{n2}的同一只固定手表：银色抛光圆形金属表壳、圆形黑色息屏表盘（屏幕关闭、无亮屏内容）、棕色皮质表带、白色双线车缝；"
            "不得出现亮屏表盘、智能表盘界面或其他款式手表，不佩戴第二只表或其他腕饰。短袖袖口不得遮住手表，手腕转动时手表自然完整可见；"
            "不刻意抬腕亮表、不给手表特写。"
        )
    return "\n".join(blocks)


def build_blink_block(blinks):
    points = "、".join(f"第{fmt_time(b)}秒" for b in blinks)
    gaps = [blinks[i + 1] - blinks[i] for i in range(len(blinks) - 1)]
    avg = round(sum(gaps) / len(gaps), 1) if gaps else 2.6
    return (
        f"硬性动作：人物从0.0秒开始口播后，必须在{points}共{cn_count(len(blinks))}个时间点各完成一次完整、清晰、自然的眨眼——"
        "上眼皮快速完全闭合再立即自然睁开，每次约0.2秒，眨眼时说话口型不中断；"
        f"相邻两次眨眼间隔约{avg}秒，全程均匀分布，任何相邻两次眨眼间隔不得超过4秒。"
        "不得全程瞪眼不眨，不得用眯眼、皱眉或低头代替眨眼，不得频繁眨眼、长时间闭眼或用力挤眼。每到一个眨眼时间点都必须真实闭眼，这是全片硬性验收动作。"
    )


def build_global_extra(theme: str, outfit: str, mode: str, sleeve: str, sl, blinks):
    points = "、".join(f"第{fmt_time(b)}秒" for b in blinks)
    gaps = [blinks[i + 1] - blinks[i] for i in range(len(blinks) - 1)]
    avg = round(sum(gaps) / len(gaps), 1) if gaps else 2.6
    if mode == "ship":
        chest = "胸前不佩戴工牌、无工作证、无蓝色挂绳、无胸牌、无胸针、无领夹麦克风，胸前干净只露出上装和内搭T恤"
        right = "右侧留出空间展示海中央的海峡号"
        consistent = "同一片开阔海面、同一晨光、同一艘停在右后方海中央的白色海峡号客滚船、同一服装、同一构图"
        restrict = (
            "画面里绝不出现码头、岸边、道路、栈桥、趸船、浮码头、防波堤、栏杆或任何陆地，人物身后与船四周始终是开阔海水，"
            "船底吃水线贴海，船体与船身文字全程不变形、不漂移、不闪烁；"
        )
        occlusion = "人物位于画面左侧三分之一、不遮挡右后方的海峡号；"
        allowed = "全程除海峡号船身自身涂装文字外不出现任何文字"
    else:
        chest = (
            "胸前全程佩戴02云母白钛银工牌与深蓝挂绳，工位固定在胸前、完整清晰、全程不被手或衣服遮挡，"
            "工牌卡面文字与姓名始终正向、清晰、正确，不得镜像、不得左右翻转、不得倒置、不得错字乱码；不夹领夹麦克风"
        )
        right = "背景保持干净开阔，不出现海峡号或其他船只"
        consistent = "同一处海边观景平台、同一晨光海面、同一条开阔海平线、同一服装、同一构图"
        restrict = "画面里绝不出现海峡号、其他船只、码头、泊位、栈桥、栏杆、防波堤或任何陆地，人物身后始终是开阔海面与天空；"
        occlusion = "人物位于画面左侧三分之一、不遮挡胸前工牌与挂绳；"
        allowed = "全程除工牌自身印刷内容外不出现任何文字"
    if sleeve == "long":
        sleeve_txt = "上装长袖自然垂到手腕，袖口盖住手腕，全片不出现手表、表盘、表带或裸露手腕；不卷袖、不挽袖口、不抬腕、不做手表特写。"
    else:
        sleeve_txt = (
            f"上装短袖自然露出前臂和手腕，左腕佩戴素材{sl['watch_side']}、{sl['watch_strap']}的固定手表，银色圆壳、黑色息屏、棕色皮带白双线；"
            "不亮屏、不遮挡、不特写、不换表。"
        )
    return (
        "出镜人物固定为王文锋本人，身份严格与素材1–4一致；体型全程参照素材5，保持宽肩、胸廓厚实、上身敦实的体型，不变窄、不变瘦、不溜肩；"
        "不瘦脸、不美颜、不磨皮、不年轻化、不换脸；不要变脸、不要换装、不要服装变化、不要多余人物、不要肢体畸形、不要AI感或塑料皮肤、不要闪切。"
        f"全程身穿{outfit}，{chest}；服装颜色和款式全程不变。{sleeve_txt}"
        "口播全程双手动作要简单克制：大多数时间双手自然放松垂在身体两侧，全片只保留3次简单小动作（开场右手腰侧小幅一摊、中段左手腰侧小幅一摊、结尾双手腰侧轻微打开一送），"
        "不要连续比划、不要捏手指、不要按压、不要双手同时举高、不要快速变换手势、不要复杂手势舞；动作幅度小、节奏慢，松弛自然，所有手势只在胸口以下、身体两侧，绝不从胸前经过或遮挡胸口。"
        f"画面保持中景七分身，人物位于画面左侧三分之一、约占画面高度68%、宽度不超过50%，头顶上方留白充足，{right}，双臂与双手始终完整在画面内、不被画面边缘裁切，镜头不要推近。"
        f"全片保持{consistent}；{restrict}"
        f"人物不靠近镜头、不放大、不切特写，始终为头顶到腰胯以下的七分身中景，头顶上方留白充足，双臂与双手完整在画面内；{occlusion}"
        "镜头全程固定机位完全静止，不推近、不拉远、不变焦、不缩放、不摇镜、不跟拍、不晃动、不手持抖动，不切镜。不点头、不连续点头或摇头，头部保持自然稳定。"
        f"人物全程自然眨眼：必须在{points}前后各完成一次完整清晰的自然眨眼（上眼皮闭合再睁开，每次约0.2秒），相邻两次眨眼间隔约{avg}秒、最长不超过4秒，"
        "眨眼时口型和说话不中断；不得全程瞪眼不眨，不得用眯眼代替眨眼，不得频繁眨眼、长时间闭眼或用力挤眼。"
        "全片从0.0秒起直接进入连续口播，不设开头定格、不设片头片尾、不卡顿不空白；封面标题与片尾图由后期另行添加，本片不生成标题、封面或片尾图，"
        f"{allowed}。全程禁止出现任何文字字幕、逐句字幕、自动字幕、标题、花字、标语、水印、Logo、贴纸或自动生成的文字；仅保留真实人声与轻音乐，不出现提示音、转场音、音效。"
    )


def split_sentences(text: str):
    parts = re.findall(r"[^。！？!?]+[。！？!?]?", text.strip())
    return [p.strip() for p in parts if p.strip()]


def chunk_text(text: str, n: int):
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


def build_segments(script: str, duration: float, segments_json=None):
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


def build_segment_block(segs, blinks, mode: str):
    blocks = []
    zone_tail = "手势始终低于胸口、在工牌两侧，不经过工牌前方；" if mode == "badge" else "手势始终低于胸口、在身体两侧，不经过胸前；"
    for i, s in enumerate(segs):
        st, en, text = s["start"], s["end"], s["text"].strip()
        seg_blinks = [b for b in blinks if st - 0.05 <= b < en - 0.05]
        head = (
            f"{fmt_time(st)}–{fmt_time(en)}秒（口播，中景七分身，正面平视，固定机位，"
            "人物位于画面左侧三分之一略靠上，一镜到底）："
        )
        if i == 0:
            body = (
                "0.0秒人物立即开口，不留空白停顿；"
                f"0.3–{fmt_time(min(1.0, max(0.4, en - 0.2)))}秒右手在腰侧（胸口以下、身体右侧）轻轻抬起，掌心向上小幅一摊，动作简单缓慢；"
                f"1.1–{fmt_time(max(1.1, en - 0.1))}秒右手自然放回身侧，双手放松垂在身体两侧，不再做其他手势；"
            )
            tone = "语气沉稳明亮，"
        elif i == 1:
            t1 = min(st + 1.3, en - 0.2)
            body = (
                f"{fmt_time(st)}–{fmt_time(st + 0.4)}秒双手放松垂在身体两侧，右手保持不动；"
                f"{fmt_time(st + 0.4)}–{fmt_time(t1)}秒左手在腰侧（胸口以下、身体左侧）轻轻向外小幅一摊，掌心向上，动作简单缓慢；"
                f"{fmt_time(t1)}–{fmt_time(max(t1, en - 0.1))}秒左手自然放回身侧，双手放松垂在身体两侧，不再做其他手势；"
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
                f"{fmt_time(st)}–{fmt_time(min(st + 0.9, en - 0.2))}秒双手在腰侧（胸口以下、身体两侧）略微向外打开，掌心向上轻轻一送，动作小、不举过肩、不挡胸口；"
                f"{fmt_time(min(st + 0.9, en - 0.2))}–{fmt_time(max(st + 0.9, en - 0.8))}秒双手自然放回身侧；"
                "最后约0.6秒嘴角带自信温暖微笑收尾，不点头；"
            )
            tone = "语气昂扬坚定，"
        blink = blink_phrase(seg_blinks)
        end_note = "15.0秒自然微笑收尾。" if i == len(segs) - 1 else ""
        blocks.append(
            f"{head}{body}{zone_tail}{tone}说：“{text}”（注意：仅发声，无字幕）{blink}"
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
    ap.add_argument("--mode", choices=["ship", "badge"], default="ship", help="ship=海峡号背景(不戴工牌), badge=其他场景戴工牌")
    ap.add_argument("--sleeve", choices=["long", "short"], default="long", help="long=长袖遮表, short=短袖露表")
    ap.add_argument("--duration", type=float, default=15.0)
    ap.add_argument("--outfit", default=DEFAULT_OUTFIT)
    ap.add_argument("--scene-desc", default="")
    ap.add_argument("--keywords", default=DEFAULT_KEYWORDS)
    ap.add_argument("--blinks", default=DEFAULT_BLINKS, help=f"comma separated seconds; default {DEFAULT_BLINKS}")
    ap.add_argument("--segments-json", default="")
    args = ap.parse_args()

    script = args.script_file and Path(args.script_file).read_text(encoding="utf-8").strip() or args.script.strip()
    if args.blinks.strip():
        blinks = sorted(float(x) for x in re.split(r"[,，\s]+", args.blinks.strip()) if x)
    else:
        blinks = [round(args.duration * i / 6, 1) for i in range(1, 6)]
    if len(blinks) < 4:
        raise SystemExit("至少需要 4 个眨眼时间点，建议 6 个（间隔 2–3 秒）")
    gaps_val = [blinks[i + 1] - blinks[i] for i in range(len(blinks) - 1)]
    if any(g > 4.0 for g in gaps_val):
        print("WARN: 存在超过 4 秒的眨眼间隔，建议调整为 6 个时间点")

    ref_keys = build_refs(args.mode, args.sleeve)
    sl = slots(ref_keys)
    segs = build_segments(script, args.duration, args.segments_json or None)
    scene_desc = build_scene_desc(args.mode, args.scene_desc)

    template = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "REF_INTRO": build_ref_intro(args.mode, args.sleeve, sl),
        "OUTFIT": args.outfit,
        "SLEEVE_BRIEF": build_sleeve_brief(args.sleeve, sl),
        "SCENE_DESC": scene_desc,
        "SUMMARY": build_summary(args.theme, args.outfit, args.mode, args.sleeve, blinks),
        "PERSON_BLOCK": build_person_block(args.mode, args.sleeve, sl),
        "OUTFIT_BLOCK": build_outfit_block(args.outfit, args.mode, args.sleeve, sl),
        "EXTRA_BLOCKS": build_extra_blocks(args.mode, args.sleeve, sl),
        "KEYWORDS": args.keywords,
        "THEME": args.theme,
        "SCRIPT": script,
        "BLINK_BLOCK": build_blink_block(blinks),
        "SEGMENT_BLOCK": build_segment_block(segs, blinks, args.mode),
        "ALLOWED_TEXT": "除海峡号船身自身涂装文字外" if args.mode == "ship" else "除工牌自身印刷内容外",
        "GLOBAL_EXTRA": build_global_extra(args.theme, args.outfit, args.mode, args.sleeve, sl, blinks),
    }
    out = template
    for k, v in replacements.items():
        out = out.replace("{{" + k + "}}", v)
    if "{{" in out or "}}" in out:
        raise SystemExit("unresolved placeholder in rendered prompt")
    Path(args.out).write_text(out, encoding="utf-8")
    refs_out = [{"slot": sl[k], "key": k, "file": REFS[k][0], "url": REFS[k][1]} for k in ref_keys]
    print(json.dumps({
        "out": args.out,
        "chars": len(out),
        "mode": args.mode,
        "sleeve": args.sleeve,
        "segments": segs,
        "blinks": blinks,
        "refs_count": len(refs_out),
        "refs": refs_out,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
