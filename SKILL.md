---
name: oral-quote-video
display_name: "口播金句视频"
description: "制作王文锋本人出镜的15秒口播金句短视频：按固定人设与4张实拍参考图生成 Seedance 原始片，锁定工牌/手表/海中央海峡号，逐项核验眨眼与手势，去水印，加2×4标准封面与1秒固定片尾，输出720×1280竖屏成片并归档飞书「🤓金句口播」。当用户说“做一条口播/口播金句/开始包装/继续做/按口播流程做/开始吧”，或给出文案要求生成并包装成片时使用。不适用于其他人物、普通风景片或品牌广告。"
---

# 口播金句视频

> 只负责“王文锋个人口播金句”这一条产线。默认：Seedance 2.0 Fast、15 秒、9:16、720P、1 条；成片 = 1 秒封面 + 15 秒正片 + 1 秒固定片尾。

## 先做三件事

1. 读全局 `AGENTS.md` 与本条口播项目规则；确认用户已给文案、主题或“直接做”的授权。
2. 按 `references/workflow.md` 建项目目录，写 `文案.txt`、`任务记录_v1.json`。
3. 读 `references/prompt-spec.md` 与 `references/asset-registry.md`，确认 9 张参考图顺序和本地资产。

## 九步主流程

| 步骤 | 做什么 | 必读/命令 |
|---|---|---|
| 1 建档 | 建 `YYMMDD_标题/` 四件套；复制 `assets/refs/` 与片尾图到 `素材/` | `references/workflow.md` §1 |
| 2 渲染提示词 | 文案自动切 4 段，默认 5 次眨眼；输出 `提示词_v1.txt` | `python3 scripts/render_prompt.py ...` |
| 3 生成原始片 | 调 `video_generation`，传 9 张参考图、15 秒、9:16、720p | `references/prompt-spec.md` |
| 4 原始片质检 | 规格、OCR、眨眼、抽帧检查船/手/工牌；不达标先记录再定向重做 | `references/quality-gate.md` A |
| 5 去水印 | OCR Detailed → 擦除 → 仅水印矩形羽化回贴 → 得 `clean1.mp4` | `make_erase_segments.py` + `mediakit-cli` + `compose_clean.py` |
| 6 封面 | 取 `clean1` 帧，2×4 标题，思源黑体 Black 150px，白/金 | `make_cover.py`；`references/cover-style.md` |
| 7 固定片尾 | `assets/tail/tail_haixia_traveler.png` 等比缩到 720×1280，24 帧 | `references/workflow.md` §7 |
| 8 合成成片 | 24 封面帧 + clean 全部帧 + 24 片尾帧；原声延迟 1 秒 | `build_final.py` |
| 9 复核交付 | 成片 OCR + `verify_final.py`；上传「🤓金句口播」；RichMediaCard | `references/archive-delivery.md` |

## 不可违反的硬规则

- **人物**：固定王文锋本人；只用素材1–4锁脸；不瘦脸、不美颜、不换脸、不换装；不出现第二人物。
- **工牌**：02 云母白钛银；卡面文字严格按素材5，正向、清晰、不镜像、不被手遮挡；出现镜像/错字直接弃片。
- **手表**：素材7、8同一只表；银色圆壳、黑息屏、棕皮带白双线；不亮屏、不特写。
- **海峡号**：必须带素材9单船侧视参考图；双体客滚船；停在右后方海中央、四周 360° 是海水；不靠岸、不靠码头、不出现泊位/栈桥/系缆桩/防波堤；船体不变形、不换船型；船身「CSF」「海峡号」正向可读。
- **构图**：人物在画面左侧 1/3 略靠上，高约 68%、宽 ≤50%，头顶留 10%，右侧留给海峡号，双手完整入镜。
- **手势**：只保留 3 次腰侧小动作（开场右手一摊、中段左手一摊、结尾双手轻开一送），其余时间双手自然垂放；不要复杂编排。
- **眨眼**：5 个固定时间点（默认 2.5/5.0/7.5/10.0/12.5 或 2.2/5.0/7.9/10.7/13.5），约每 3 秒一次，最长不超过 3.5 秒；生成后必须抽帧核验。
- **字幕/水印**：全片无字幕、无标题、无花字、无水印；「豆包AI生成」必须擦除后才能入库；成片 OCR 只允许封面标题、工牌、片尾文字。
- **镜头**：单镜头固定机位完全静止，不推拉摇移、不变焦、不切镜、不晃动；0.0 秒直接开口，不设开头定格。
- **封面**：2 行×4 字；思源黑体 Black 150px；行距 18；第一行白、第二行金 `#E8C36A`；阴影 4px/4px 模糊 8px 黑 55%；底边 ≤766。
- **片尾**：固定图完整显示不裁剪，1 秒 24 帧。

## 默认场景与可覆盖项

- 默认场景：平潭海峡号客轮码头前景 + 海中央海峡号 + 晨光海面。
- 默认服装：深蓝色休闲西装外套 + 白色圆领 T 恤。
- 用户明确要求其他场景/服装时，`render_prompt.py` 传 `--scene-desc` / `--outfit`；未明确时不要自行改动。
- 封面标题优先用户指定；未指定时由主题拟 1 个 2×4 方案并在交付前告知。

## 交付要求

- 成片与封面分开用两个 `<RichMediaCard>`；成片在前、封面在后；不得用本地路径或 Markdown 媒体语法。
- 飞书归档到「🤓金句口播」（`ZE6kfO8PmlpDNUdgHPsc7Dk8n7b`）；「精选库」与审核表回填仅在用户明确要求时执行。
- 回复以“👾启禀主公”开头，结论先行；不暴露内部 task_id。

## 资源索引

| 路径 | 何时读/用 |
|---|---|
| `references/workflow.md` | 开始任务时必读：九步细节、命令、返工规则 |
| `references/prompt-spec.md` | 渲染提示词、上传参考图前必读：9 张图顺序与硬约束 |
| `references/quality-gate.md` | 原始片、clean1、封面、成片验收时必读 |
| `references/cover-style.md` | 生成封面前必读 |
| `references/asset-registry.md` | 找素材 URL、本地路径、归档 token 时读 |
| `references/archive-delivery.md` | 上传、命名、记录、卡片交付时读 |
| `assets/templates/prompt_template.txt` | `render_prompt.py` 读取；改提示词只改此模板 |
| `assets/refs/*` | 9 张固定参考图；复制到项目 `素材/` 后上传 |
| `assets/tail/tail_haixia_traveler.png` | 固定片尾图 |
| `assets/models/face_landmarker.task` | `blink_check.py` 默认模型 |
| `scripts/render_prompt.py` | 文案 → 完整 Seedance 提示词 |
| `scripts/blink_check.py` | 逐帧眨眼候选检测 |
| `scripts/make_erase_segments.py` | OCR 终态 JSON → 擦除段 JSON |
| `scripts/compose_clean.py` | 擦除产物按水印矩形羽化回贴 |
| `scripts/make_cover.py` | 生成标准封面与标题层 |
| `scripts/build_final.py` | 封面+正片+片尾+音频合成 |
| `scripts/verify_final.py` | 成片规格与 OCR 复核 |
| `scripts/fetch_assets.py` | 素材缺失（克隆仓库后）一键拉取 9 张参考图、片尾图与眨眼模型 |
