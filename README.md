> **本 Skill 已更名为 [wwf-oral-quote-video](https://github.com/WWF885/wwf-oral-quote-video)，版本 v1.2.0（含 editorial-v1 封面模板）。本仓库仅保留为历史版本，请使用新仓库。**

# 口播金句视频（oral-quote-video）

当前版本：**v1.1.0**（2027-01-02）｜封面模板：**editorial-v1（杂志刊头·下置标题）**

豆包个人专用 Skill：按王文锋固定形象制作 15 秒竖屏口播金句短视频。

**默认产线**：先出 2 行封面标题＋全大写英文副标＋约 70 字口播文案 → 用户确认 → Seedance 2.0 Fast / 15 秒 / 9:16 / 720P → 原始片质检（体型、袖口/手表、工牌或海峡号、眨眼、手势、无字幕）→ 去「豆包AI生成」水印 → 杂志刊头风下置标题封面 → 1 秒固定片尾 → 复核 → 上传飞书「🤓金句口播」。

**硬规则**：工牌与海峡号二选一（有船不戴牌，戴牌不出现船）；长袖袖口盖表不露表，短袖完整露固定手表；服装为休闲外套或衬衫＋内搭 T 恤；体型参照红西装宽肩厚胸版；默认 6 次眨眼（约每 2.6 秒一次）；全程无字幕。封面固定 `editorial-v1`：顶部刊头＋日期＋细金线，标题下置不挡脸，底部英文副标＋深蓝渐变衬底。

## 安装

1. 把本仓库放到 `workspace/.user_skills/oral-quote-video`（目录名保持 `oral-quote-video`）。
2. 拉取固定素材（本人 4 张、体型、海峡号、工牌、手表、片尾图、眨眼模型）：

```bash
python3 -m pip install -r requirements.txt
python3 scripts/fetch_assets.py
```

3. 系统需有 `ffmpeg` / `ffprobe` / `mediakit-cli`，封面字体为 `Noto Sans CJK SC Black`（`/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc`）与 `Noto Sans CJK SC Medium`（`/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc`）。

## 使用

对豆包说“用口播金句视频做一条……”或 `$oral-quote-video`，并给出主题。默认先给封面标题、英文副标＋约 70 字口播候选，等确认后才生成；生成后默认完成去水印、封面、片尾、飞书归档与预览交付；精选库入库与审核表回填需要另行明确指令。

封面模板 `editorial-v1` 生成：

```bash
python3 scripts/make_cover.py --frame 过程资料/frame_cover.jpg \
  --line1 "带着热爱" --line2 "继续向前" \
  --english "KEEP MOVING FORWARD WITH PASSION" \
  --date 2027.01.02 --out 过程资料/cover.png --title-layer 过程资料/title_layer.png
```

用户明确说“背景不是船/换个背景”时，自动切换为工牌模式（02 工牌＋海边观景平台，画面不出现海峡号或其他船只）。

提示词按场景/袖长渲染：

```bash
# 默认：海峡号背景、不戴工牌、长袖遮表（6张图）
python3 scripts/render_prompt.py --script-file 过程资料/文案.txt \
  --theme "主题" --mode ship --sleeve long --out 过程资料/提示词_v1.txt

# 戴工牌、其他场景、长袖（7张图）
python3 scripts/render_prompt.py --script-file 过程资料/文案.txt \
  --theme "主题" --mode badge --sleeve long --out 过程资料/提示词_v1.txt
```

## 目录

```text
SKILL.md                # 技能入口与硬规则
agents/                 # 豆包面板显示配置
references/             # 工作流、提示词规格、质检、封面、素材、归档
scripts/                # 提示词渲染、眨眼检测、擦除回贴、封面、合成、复核
assets/templates/       # 提示词与任务记录模板
assets/refs/            # 参考图（fetch_assets.py 拉取）
assets/tail/            # 固定片尾图（fetch_assets.py 拉取）
assets/models/          # 眨眼模型（fetch_assets.py 拉取）
```

## 隐私

素材与配置包含个人肖像、工牌与账号信息；如仓库公开，请确认已了解素材链接可见的风险，不要上传未授权的私密素材。
