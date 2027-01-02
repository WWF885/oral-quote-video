---
name: oral-quote-video
display_name: "口播金句视频"
description: "制作王文锋本人出镜的15秒口播金句短视频：先拟两行封面标题和约70字口播文案交用户确认，确认后才生成 Seedance 原始片；按场景与服装条件锁定工牌或海中央海峡号（戴工牌不进海峡号背景、海峡号背景不戴工牌），体型参照红西装宽肩厚胸版；长袖袖口盖表、短袖露固定手表；逐项核验眨眼与手势，去水印，加2×4标准封面与1秒固定片尾，输出720×1280竖屏成片并归档飞书「🤓金句口播」。当用户说“做一条口播/口播金句/开始包装/继续做/按口播流程做/开始吧”，或给出主题要求生成并包装成片时使用。不适用于其他人物、普通风景片或品牌广告。"
---

# 口播金句视频

> 只负责“王文锋个人口播金句”这一条产线。默认：Seedance 2.0 Fast、15 秒、9:16、720P、1 条；成片 = 1 秒封面 + 15 秒正片 + 1 秒固定片尾。

## 先做四件事

1. 读全局 `AGENTS.md` 与本条口播项目规则。
2. **内容先行确认（硬门槛）**：根据主题拟 2 行封面标题（每行≤4字）＋约 70 字口播文案（60–80字），两样一起给用户确认；未得到确认前不生成视频、不占额度。
3. 用户确认后，按 `references/workflow.md` 建项目目录，写 `文案.txt`、`任务记录_v1.json`。
4. 读 `references/prompt-spec.md` 与 `references/asset-registry.md`，确认场景（`ship` / `badge`）、袖长（`long` / `short`）与参考图顺序。

## 十步主流程

| 步骤 | 做什么 | 必读/命令 |
|---|---|---|
| 1 内容确认 | 给 2 行封面标题＋约70字口播，等用户明确确认 | 未确认不进入下一步 |
| 2 建档 | 建 `YYMMDD_标题/` 四件套；复制所需参考图与片尾图到 `素材/` | `references/workflow.md` §1 |
| 3 渲染提示词 | 按场景/袖长组合输出提示词；默认 `ship + long` | `python3 scripts/render_prompt.py ...` |
| 4 生成原始片 | 调 `video_generation`，参考图顺序以脚本输出为准（6–9张），15 秒、9:16、720p | `references/prompt-spec.md` |
| 5 原始片质检 | 规格、OCR、眨眼、抽帧检查体型/袖口/工牌或海峡号；不达标先记录再定向重做 | `references/quality-gate.md` A |
| 6 去水印 | OCR Detailed → 擦除框放宽到完整水印 → 仅水印矩形羽化回贴 → `clean1.mp4` | `make_erase_segments.py` + `mediakit-cli` + `compose_clean.py` |
| 7 封面 | 取 `clean1` 帧，2×4 标题，思源黑体 Black 150px，白/金 | `make_cover.py`；`references/cover-style.md` |
| 8 固定片尾 | `assets/tail/tail_haixia_traveler.png` 等比缩到 720×1280，24 帧 | `references/workflow.md` §7 |
| 9 合成成片 | 24 封面帧 + clean 全部帧 + 24 片尾帧；原声延迟 1 秒 | `build_final.py` |
| 10 复核交付 | 成片 OCR + `verify_final.py`；上传「🤓金句口播」；RichMediaCard | `references/archive-delivery.md` |

## 不可违反的硬规则

- **人物**：固定王文锋本人；只用素材1–4锁脸；不瘦脸、不美颜、不换脸、不换装；不出现第二人物。
- **体型**：参照素材5（红西装躯干参考图），肩宽、胸围厚实、上身敦实；禁止窄肩、溜肩、瘦削单薄、细胳膊、小骨架。
- **工牌与海峡号二选一**：
  - `mode=ship`：海峡号背景，**全程不戴工牌、不挂绳、不夹领夹麦**；船停海中央，四周都是海水，不靠岸、不靠码头，不出现泊位/栈桥/系缆桩/防波堤/趸船/浮码头/岸线/陆地；船身「CSF」「海峡号」正向可读。
  - `mode=badge`：佩戴 02 云母白钛银工牌，**场景必须是其他场景**（默认海边观景平台），画面绝不出现海峡号或其他船只；工牌正面文字按素材卡面，不镜像、不错字、不遮挡。
- **服装**：休闲外套或衬衫＋内搭 T 恤；默认浅灰色休闲西装外套＋白色圆领 T 恤，用户可指定换款。
  - **长袖（sleeve=long）**：不刻意露表，袖口自然盖住手腕，画面不出现手表/表盘/表带，不卷袖、不抬腕、不拍表；不传手表参考图。
  - **短袖（sleeve=short）**：自然完整佩戴固定手表（银色圆壳、黑色息屏、棕色皮表带白双线），传两张手表参考图；不亮屏、不遮挡、不特写。
- **构图**：人物在画面左侧 1/3 略靠上，高约 68%、宽 ≤50%，头顶留 10%，双臂双手完整入镜。
- **手势**：只保留 3 次腰侧小动作（开场右手一摊、中段左手一摊、结尾双手轻开一送），其余时间双手自然垂放；不要复杂编排。
- **眨眼**：默认 6 个固定时间点（1.0/3.6/6.2/8.8/11.4/14.0秒），约每 2.6 秒一次，最长不超过 4 秒；生成后必须抽帧核验真正闭眼。
- **字幕/水印**：全片无字幕、无标题、无花字；「豆包AI生成」必须擦除后才能入库；OCR 边界常偏紧，擦除框要外扩覆盖整组水印并复核无残字。
- **镜头**：单镜头固定机位完全静止，不推拉摇移、不变焦、不切镜、不晃动；0.0 秒直接开口，不设开头定格。
- **封面**：2 行×4 字；思源黑体 Black 150px；行距 18；第一行白、第二行金 `#E8C36A`；阴影 4px/4px 模糊 8px 黑 55%；底边 ≤766。
- **片尾**：固定图完整显示不裁剪，1 秒 24 帧。

## 默认场景与可覆盖项

- 默认组合：`--mode ship --sleeve long`，浅灰休闲西装外套＋白 T，海峡号海中央背景，不戴工牌、不露手表。
- 要戴工牌 → `--mode badge`，自动切换为不出现海峡号的观景平台场景；如用户指定场景，传 `--scene-desc`，但场景不得出现海峡号。
- 要短袖 → `--sleeve short`，自动加入两张手表参考图并写完整露表要求。
- 封面标题优先用户指定；未指定时由主题拟 1 个 2×4 方案，并与口播文案一起先给用户确认。

## 交付要求

- 成片与封面分开用两个 `<RichMediaCard>`；成片在前、封面在后；不得用本地路径或 Markdown 媒体语法。
- 飞书归档到「🤓金句口播」（`ZE6kfO8PmlpDNUdgHPsc7Dk8n7b`）；「精选库」与审核表回填仅在用户明确要求时执行。
- 回复以“👾启禀主公”开头，结论先行；不暴露内部 task_id。

## 资源索引

| 路径 | 何时读/用 |
|---|---|
| `references/workflow.md` | 开始任务时必读：流程细节、命令、返工规则 |
| `references/prompt-spec.md` | 渲染提示词、上传参考图前必读：参考图条件顺序与硬约束 |
| `references/quality-gate.md` | 原始片、clean1、封面、成片验收时必读 |
| `references/cover-style.md` | 生成封面前必读 |
| `references/asset-registry.md` | 找素材 URL、本地路径、归档 token 时读 |
| `references/archive-delivery.md` | 上传、命名、记录、卡片交付时读 |
| `assets/templates/prompt_template.txt` | `render_prompt.py` 读取；改提示词只改模板 |
| `assets/refs/*` | 参考图（4张本人＋体型＋海峡号/工牌/手表由脚本按条件选取） |
| `assets/tail/tail_haixia_traveler.png` | 固定片尾图 |
| `assets/models/face_landmarker.task` | `blink_check.py` 默认模型 |
| `scripts/render_prompt.py` | 文案 → 按 `mode/sleeve` 生成完整 Seedance 提示词与参考图顺序 |
| `scripts/blink_check.py` | 逐帧眨眼候选检测 |
| `scripts/make_erase_segments.py` | OCR 终态 JSON → 擦除段 JSON（必要时手动外扩） |
| `scripts/compose_clean.py` | 擦除产物按水印矩形羽化回贴 |
| `scripts/make_cover.py` | 生成标准封面与标题层 |
| `scripts/build_final.py` | 封面+正片+片尾+音频合成 |
| `scripts/verify_final.py` | 成片规格与 OCR 复核 |
| `scripts/fetch_assets.py` | 素材缺失（克隆仓库后）一键拉取参考图、片尾图与眨眼模型 |
