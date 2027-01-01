# 口播金句视频（oral-quote-video）

豆包个人专用 Skill：按王文锋固定形象制作 15 秒竖屏口播金句短视频。

**默认产线**：Seedance 2.0 Fast / 15 秒 / 9:16 / 720P → 原始片质检（眨眼、手势、工牌、海峡号、无字幕）→ 去「豆包AI生成」水印 → 2×4 标准封面 → 1 秒固定片尾 → 复核 → 上传飞书「🤓金句口播」。

## 安装

1. 把本仓库放到 `workspace/.user_skills/oral-quote-video`（目录名保持 `oral-quote-video`）。
2. 拉取固定素材（9 张参考图、片尾图、眨眼模型）：

```bash
python3 -m pip install -r requirements.txt
python3 scripts/fetch_assets.py
```

3. 系统需有 `ffmpeg` / `ffprobe`，封面字体为 `Noto Sans CJK SC Black`（`/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc`）。

## 使用

对豆包说“用口播金句视频做一条……”或 `$oral-quote-video`，并给出文案/主题。默认自动完成生成、去水印、封面、片尾、飞书归档与预览交付；精选库入库与审核表回填需要另行明确指令。

## 目录

```text
SKILL.md                # 技能入口与硬规则
agents/                 # 豆包面板显示配置
references/             # 工作流、提示词规格、质检、封面、素材、归档
scripts/                # 提示词渲染、眨眼检测、擦除回贴、封面、合成、复核
assets/templates/       # 提示词与任务记录模板
assets/refs/            # 9 张固定参考图（fetch_assets.py 拉取）
assets/tail/            # 固定片尾图（fetch_assets.py 拉取）
assets/models/          # 眨眼模型（fetch_assets.py 拉取）
```

## 隐私

素材与配置包含个人肖像、工牌与账号信息，建议仓库保持 **Private**；公开前请先移除 `references/asset-registry.md` 中的个人素材链接并替换占位素材。
