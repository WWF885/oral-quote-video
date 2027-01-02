# 口播金句视频：十步工作流

> 先读全局 `AGENTS.md` 与口播项目 `AGENTS.md`。本 Skill 只负责“王文锋个人口播金句”这一条产线，不接其他人物、普通风景片或品牌广告。
> 默认：Seedance 2.0 Fast / 15 秒 / 9:16 / 720P / 1 条。

## 0. 内容先行确认（硬门槛）

1. 根据用户主题先拟 **2 行封面标题**（每行≤4字）＋ **1 行全大写英文副标**（3–6 个英文词，如 `KEEP MOVING FORWARD WITH PASSION`）＋ **约 70 字口播文案**（60–80字，口语短句、结尾有行动/祝福）。
2. 三样一起发给用户确认，可各给候选；未得到明确确认前，不提交视频生成、不占额度。
3. 用户确认后把最终标题、英文副标与逐字稿写入 `过程资料/文案.txt`，再进入建档与生成。

## 1. 建档

1. 日期取当前用户本地日期，格式 `YYMMDD`；标题取用户确认的标题。
2. 建项目目录：`<主项目>/<YYMMDD>_<标题>/`，其下 `最终成果/`、`过程资料/`、`素材/`、`聊天记录/`。
3. 复制所需参考图与 `assets/tail/tail_haixia_traveler.png` 到 `素材/`；参考图清单以第 3 步脚本输出为准。
4. 写入 `过程资料/任务记录_v1.json`（模板：`assets/templates/task_record.json`）。

## 2. 场景与袖长决策

先决定组合，再渲染：

| 用户要求 | 参数 | 参考图 |
|---|---|---|
| 海峡号背景（默认） | `--mode ship` | 4张本人＋体型＋海峡号（6张） |
| 戴工牌（其他场景） | `--mode badge` | 4张本人＋体型＋2张工牌（7张） |
| 背景不是船/换个背景 | `--mode badge` | 同戴工牌；默认海边观景平台，画面不出现任何船只 |
| 长袖（默认） | `--sleeve long` | 不传手表参考图；袖口盖腕、不露表 |
| 短袖 | `--sleeve short` | 追加2张手表参考图（总8或9张，≤9） |

- 工牌与海峡号二选一：**有船不戴牌，戴牌不出现船**。
- 用户说“背景不是船/不要船/换个背景”时，按 `badge` 模式处理（戴 02 工牌，默认海边观景平台、不出现海峡号或其他船只）；不要继续用 `ship` 只删掉船描述，也不要改成无工牌的无船场景。
- 服装默认浅灰色休闲西装外套＋白色圆领T恤；用户明确换款时传 `--outfit`，仍遵守“休闲外套或衬衫＋内搭T恤”和袖长规则。
- 用户另有场景要求时传 `--scene-desc`，但 `mode=badge` 的场景不得出现海峡号。

## 3. 渲染提示词

```bash
python3 scripts/render_prompt.py --script-file 过程资料/文案.txt \
  --theme "<主题>" --mode ship --sleeve long \
  --out 过程资料/提示词_v1.txt
```

- 默认 6 次眨眼：`1.0,3.6,6.2,8.8,11.4,14.0`；可用 `--blinks` 调整，相邻间隔不得超 4 秒。
- 脚本输出 JSON 里的 `refs` 顺序就是 `video_generation` 上传顺序，必须照用。
- 默认文案切 4 段；也可用 `--segments-json` 指定 4 段 `{start,end,text}`。
- 模板中的“人物与体型”“海峡号/工牌条件块”“眨眼”“全局补充”不要删改；改结构只改模板与脚本。

## 4. 生成原始片

调用 `video_generation`，参数：

- `model_version`: `seedance_2.0_fast`
- `duration`: `15`
- `ratio`: `9:16`
- `resolution`: `720p`
- `video_name`: `<标题>_原始片`
- `image_reference_url_list`: 按脚本输出 `refs` 的 URL 顺序传入（6–9 张）
- `prompt`: 第 3 步生成的提示词全文

提交后保存 `task_id` 与 `video_name`；收到成功结果后下载到 `过程资料/raw_v1.mp4`，更新任务记录。用户说“开始吧/继续/开始包装”视为已确认生成与包装。

## 5. 原始片质检（硬门槛）

按 `references/quality-gate.md` 执行，至少包含：

1. `ffprobe` 规格：720×1280、24fps、约 361 帧、15.04s。
2. OCR Detailed：`Subtitle` 类必须为 0；水印只允许 `豆包AI生成` / `AI生成` / `生成`，并记录矩形与时间；船身文字只允许海峡号自身标识。
3. 抽帧总览：检查人物、体型、服装袖口、双手、工牌或海峡号、船身文字、是否存在额外人物/领夹麦。
4. `scripts/blink_check.py`：检查候选眨眼点与最大间隔；再抽面部特写确认真正闭眼。
5. 不达标先记录问题；用户要求重做或问题属硬伤时，按问题改写提示词生成 `raw_v2.mp4`，版本号递增。

## 6. 去水印

1. 对原始片做 OCR Detailed：

```bash
mediakit-cli video video-ocr --video-url "过程资料/raw_v1.mp4" --mode Detailed --include-meta
mediakit-cli shared query-task --task-id "<task_id>" --poll-complete
```

2. 生成擦除段；**OCR 边界常漏掉第一个字**（曾出现只擦掉“包AI生成”留下“豆”），需把水印框向外扩到覆盖整组文字（左上约 `x=0.02–0.39, y=0.008–0.105`，右下约 `x=0.67–1.0, y=0.908–1.0`，可按实际 OCR 调整）：

```bash
python3 scripts/make_erase_segments.py 过程资料/ocr_raw_result.json \
  --width 720 --height 1280 --out 过程资料/erase_segments.json
# 检查四段矩形是否覆盖完整水印；过紧则手动外扩并另存 erase_segments_b.json
```

3. 提交擦除（Text 模式）：

```bash
mediakit-cli video erase-video-subtitle-pro --video-url "过程资料/raw_v1.mp4" \
  --mode Text --model-version v5 --time-segment-filter "@过程资料/erase_segments.json"
mediakit-cli shared query-task --task-id "<erase_task_id>" --poll-complete
```

4. 下载擦除产物 `process/erase.mp4`，只在水印矩形内羽化回贴原始片：

```bash
python3 scripts/compose_clean.py --raw 过程资料/raw_v1.mp4 \
  --clean 过程资料/erase.mp4 --segments 过程资料/erase_segments.json \
  --out 过程资料/clean1.mp4
```

5. 对 `clean1.mp4` 再跑 OCR 并抽帧看水印区：不得再出现 `豆包AI生成`、残字（如“豆”）或 `Subtitle`。

## 7. 封面（editorial-v1 杂志刊头·下置标题）

1. 从 `clean1.mp4` 取一帧表情自然、眼睛睁开、嘴部自然、人脸位于画面上半部的画面作底图（通常最后一帧或用户指定帧）；底图必须无水印。
2. 标题用第 0 步用户确认的 2 行中文标题＋全大写英文副标；用户指定标题则照排，不擅自改字。
3. 生成封面：

```bash
python3 scripts/make_cover.py --frame 过程资料/frame_cover.jpg \
  --line1 "<上行>" --line2 "<下行>" \
  --english "<全大写英文副标>" \
  --date 2027.01.02 \
  --out 过程资料/cover.png --title-layer 过程资料/title_layer.png
```

4. 规范见 `references/cover-style.md`：思源黑体 Black 150px、行距 18px、白/金 `#E8C36A`、阴影；标题文字块顶边 y=780（不挡脸）；顶部刊头＋日期 y=44、金线 y=82；底部深蓝渐变衬底 y=640–1200；y=1143 短金线＋y≈1164 英文副标；封面 1 秒 24 帧。
5. 检查脚本输出：`template=editorial-v1`、`title_top=780`、`title_bottom<=1135`、每行 `title_width<=640`、人脸无遮挡。

## 8. 固定片尾

- 使用 `assets/tail/tail_haixia_traveler.png`，等比缩放到 720×1280，完整显示不裁剪。
- 1 秒 = 24 帧；不加字幕、不加转场。

## 9. 合成成片

```bash
python3 scripts/build_final.py --clean 过程资料/clean1.mp4 \
  --audio-source 过程资料/raw_v1.mp4 --cover 过程资料/cover.png \
  --tail 过程资料/tail_720.png --out 过程资料/final.mp4
```

- 结构：24 帧封面 + 全部 clean 帧 + 24 帧片尾。
- 音频：原始片音轨延迟 1 秒，后面补静音到总时长；AAC 192k。
- 视频：H.264、24fps、720×1280、CRF 14。

## 10. 成片复核、归档、交付

1. 成片 OCR Detailed：只允许封面标题、顶部刊头/日期、英文副标、工牌自身文字、海峡号 CSF 标识、片尾图文字；不得有 `豆包AI生成`、残字，不得有 `Subtitle`。
2. 运行 `scripts/verify_final.py final.mp4 --ocr-json ocr_final_result.json`，必须 `ok: true`。
3. 复制到 `最终成果/<YYMMDD>_<标题>_竖屏_15s.mp4`，封面复制为 `最终成果/<YYMMDD>_<标题>_封面.png`。
4. 按 `references/archive-delivery.md` 上传飞书「🤓金句口播」并交付 `RichMediaCard`。
5. 回填 `任务记录`：状态、task_id、file_token、成片时长、OCR 结果。

## 返工规则

- 工牌与船同框：属于硬伤，按 `mode=ship`（去工牌）或 `mode=badge`（换非海峡号场景）重生成。
- 体型偏窄/瘦削：保持其余参数，强化“体型参照素材5、宽肩厚胸、上装肩胸撑起”，重生成。
- 船靠岸/带浮码头/船头接浮台：改提示词“四周与船头船尾只有海水、不得有趸船/浮码头/登船平台”，重生成。
- 长袖露表：检查是否误传手表参考图；改回不传手表图并强调袖口盖住手腕、不卷袖不抬腕，重生成。
- 短袖表被遮挡或没出现：确认传了两张手表参考图并强调短袖完整露表；重生成。
- 手势过密过复杂：减少到 3 次腰侧小幅动作；不要把“双手都要动”写成逐句编排。
- 眨眼不足/间隔过长：把眨眼点改为 1.0/3.6/6.2/8.8/11.4/14.0 秒并在每段重复；生成后用 `blink_check.py` 复核。
- 出现字幕：字幕属于生成失败需重生成；水印走第 6 步擦除，不得直接入库。
- 工牌镜像/错字：直接弃片重生成，不做后期修补。
