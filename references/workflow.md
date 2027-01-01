# 口播金句视频：九步工作流

> 先读全局 `AGENTS.md` 与口播项目 `AGENTS.md`。本 Skill 只负责“王文锋个人口播金句”这一条产线，不接其他人物、普通风景片或品牌广告。
> 默认：Seedance 2.0 Fast / 15 秒 / 9:16 / 720P / 1 条。

## 1. 建档

1. 日期取当前用户本地日期，格式 `YYMMDD`；标题取用户指定，未指定时用 4+4 字方案并告知用户。
2. 建项目目录：`<主项目>/<YYMMDD>_<标题>/`，其下 `最终成果/`、`过程资料/`、`素材/`、`聊天记录/`。
3. 把 `assets/refs/` 的 9 张参考图与 `assets/tail/tail_haixia_traveler.png` 复制到 `素材/`。
4. 写入 `过程资料/任务记录_v1.json`（模板：`assets/templates/task_record.json`）。

## 2. 渲染提示词

```bash
python3 scripts/render_prompt.py --script-file 过程资料/文案.txt --theme "<主题>" \
  --out 过程资料/提示词_v1.txt
```

- 默认 5 次眨眼：`2.5,5.0,7.5,10.0,12.5`；也可传 `--blinks 2.2,5.0,7.9,10.7,13.5`。
- 服装默认深蓝休闲西装 + 白 T 恤；用户明确要求其他服装时传 `--outfit`。
- 默认场景为平潭海峡号客轮码头 + 海中央海峡号；用户明确要其他场景时传 `--scene-desc`。
- 提示词模板内含：4 张本人参考图 + 工牌 + 手表 + 海峡号侧视参考图、无字幕、海中央不靠岸、船体不变形、手势简化、眨眼时间点。
- 需要改提示词结构时，只改 `assets/templates/prompt_template.txt`，不要在每次任务里手写一份。

## 3. 生成原始片

调用 `video_generation`，参数：

- `model_version`: `seedance_2.0_fast`
- `duration`: `15`
- `ratio`: `9:16`
- `resolution`: `720p`
- `video_name`: `<标题>_原始片`
- `image_reference_url_list`: 按 `references/asset-registry.md` 的 9 个 URL 顺序传入
- `prompt`: 第 2 步生成的提示词全文

提交后保存 `task_id` 与 `video_name`；收到成功结果后下载到 `过程资料/raw_v1.mp4`，更新任务记录。用户说“开始吧/继续/开始包装”视为已确认生成与包装。

## 4. 原始片质检（硬门槛）

按 `references/quality-gate.md` 执行，至少包含：

1. `ffprobe` 规格：720×1280、24fps、约 361 帧、15.04s。
2. OCR Detailed：`Subtitle` 类必须为 0；水印只允许 `豆包AI生成` / `AI生成` / `生成`，并记录矩形与时间。
3. 抽帧总览：检查人物、工牌、双手、海峡号、船身文字、是否存在额外人物。
4. `scripts/blink_check.py`：检查候选眨眼点与最大间隔；再抽帧确认是否真正闭眼。
5. 不达标先记录问题；用户要求重做或问题属硬伤时，按问题改写提示词生成 `raw_v2.mp4`，版本号递增。

## 5. 去水印

1. 对原始片做 OCR Detailed：

```bash
mediakit-cli video video-ocr --video-url "过程资料/raw_v1.mp4" --mode Detailed --include-meta
mediakit-cli shared query-task --task-id "<task_id>" --poll-complete
```

2. 用 OCR 终态 JSON 生成擦除段：

```bash
python3 scripts/make_erase_segments.py 过程资料/ocr_raw_result.json \
  --width 720 --height 1280 --out 过程资料/erase_segments.json
```

3. 提交擦除（Text 模式，覆盖左上与右下）：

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

5. 对 `clean1.mp4` 再跑 OCR：不得再出现 `豆包AI生成`，不得出现 `Subtitle`。

## 6. 封面

1. 从 `clean1.mp4` 取一帧表情自然的画面作底图（通常最后一帧或用户指定帧）。
2. 标题默认 2 行 × 4 字；用户指定标题则照排，不擅自改字。
3. 生成封面：

```bash
python3 scripts/make_cover.py --frame 过程资料/frame_cover.jpg \
  --line1 "<上行>" --line2 "<下行>" --out 过程资料/cover.png \
  --title-layer 过程资料/title_layer.png
```

4. 规范见 `references/cover-style.md`：思源黑体 Black 150px、行距 18px、白/金 `#E8C36A`、阴影、底边 ≤766、1 秒 24 帧。

## 7. 固定片尾

- 使用 `assets/tail/tail_haixia_traveler.png`，等比缩放到 720×1280，完整显示不裁剪。
- 1 秒 = 24 帧；不加字幕、不加转场。

## 8. 合成成片

```bash
python3 scripts/build_final.py --clean 过程资料/clean1.mp4 \
  --audio-source 过程资料/raw_v1.mp4 --cover 过程资料/cover.png \
  --tail 过程资料/tail_720.png --out 过程资料/final.mp4
```

- 结构：24 帧封面 + 全部 clean 帧 + 24 帧片尾。
- 音频：原始片音轨延迟 1 秒，后面补静音到总时长；AAC 192k。
- 视频：H.264、24fps、720×1280、CRF 14。

## 9. 成片复核、归档、交付

1. 成片 OCR Detailed：只允许封面标题、工牌自身文字、片尾图文字；不得有 `豆包AI生成`，不得有 `Subtitle`。
2. 运行 `scripts/verify_final.py final.mp4 --ocr-json ocr_final_result.json`，必须 `ok: true`。
3. 复制到 `最终成果/<YYMMDD>_<标题>_竖屏_15s.mp4`，封面复制为 `最终成果/<YYMMDD>_<标题>_封面.png`。
4. 按 `references/archive-delivery.md` 上传飞书「🤓金句口播」并交付 `RichMediaCard`。
5. 回填 `任务记录`：状态、task_id、file_token、成片时长、OCR 结果。

## 返工规则

- 船变形、船靠岸、船身文字错乱：保持人物与参数不变，修改 `prompt_template.txt` 后重生成；参考图必须带 `haixia_side.png`。
- 手势过密过复杂：减少到 3 次腰侧小幅动作；不要把“双手都要动”写成逐句编排。
- 眨眼不足：将眨眼点改到 2.2/5.0/7.9/10.7/13.5 秒并在每段重复；生成后用 `blink_check.py` 复核。
- 出现字幕/水印：字幕属于生成失败需重生成；水印走第 5 步擦除，不得直接入库。
- 工牌镜像/错字：直接弃片重生成，不做后期修补。