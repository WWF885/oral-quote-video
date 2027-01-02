# 归档与交付

## 1. 本地命名

```text
<主项目>/<YYMMDD>_<标题>/
├── 最终成果/
│   ├── <YYMMDD>_<标题>_竖屏_15s.mp4
│   └── <YYMMDD>_<标题>_封面.png
├── 过程资料/
│   ├── 文案.txt
│   ├── 提示词_v1.txt
│   ├── 任务记录_v1.json
│   ├── raw_v1.mp4
│   ├── ocr_raw_result.json
│   ├── erase_segments.json
│   ├── erase.mp4
│   ├── clean1.mp4
│   ├── cover.png
│   ├── title_layer.png
│   ├── final.mp4
│   └── ocr_final_result.json
├── 素材/
│   ├── refs...
│   ├── tail_720.png
│   └── 片尾固定图_海峡旅者.png
└── 聊天记录/
```

- **YYMMDD** 取当前用户本地日期（如 2027-01-02 → 270102）。
- 文件名里“15s”沿用既定规格名；实际成片因封面和片尾约 17 秒，这是既定做法，不改成“17s”。
- 封面与视频同名，只是后缀 `_封面.png`。

## 2. 飞书上传

口播成片统一上传到飞书「🤓金句口播」文件夹（token `ZE6kfO8PmlpDNUdgHPsc7Dk8n7b`）：

```bash
lark-cli drive +upload --as user \
  --file "最终成果/<YYMMDD>_<标题>_竖屏_15s.mp4" \
  --folder-token "ZE6kfO8PmlpDNUdgHPsc7Dk8n7b" \
  --name "<YYMMDD>_<标题>_竖屏_15s.mp4"
```

- 上传前先读 `lark-drive/SKILL.md` 与其 upload reference。
- 如果同名旧成片已存在，优先用 `--file-token <旧file_token>` 覆盖上传，保留同一条链接，避免产生重复文件。
- 上传成功后把 `data.file_token`、`data.url` 记入 `任务记录`。
- 不要未经用户明确要求做“精选库入库”或审核表回填；用户说“存入精选库”时才走精选库流程。

## 3. 预览链接

- 用 `FileBatchUpload` 上传最终 mp4 与封面 PNG，得到 `aka.doubaocdn.com/s/...` 链接。
- 视频与封面要分开用两个 `<RichMediaCard>`，不得混在同一卡片里。
- 成片卡片放在前，封面卡片放在后；卡片前各有一句简短说明。
- 不得用本地路径、Markdown 图片/视频语法代替 `RichMediaCard`。

示例：

```text
成片预览：
<RichMediaCard>{"refs":["<最终 mp4 URL>"]}</RichMediaCard>

封面预览：
<RichMediaCard>{"refs":["<封面 PNG URL>"]}</RichMediaCard>
```

## 4. 交付文案

- 以“👾启禀主公”开头，结论先行。
- 汇报：规格（720×1280、24fps、成片时长）、包装内容（封面+正片+片尾）、无字幕/无水印复核、飞书归档位置。
- 不重复大段制作过程，不暴露 task_id / open_id 等内部 ID。
- 不把原始生成片与最终成片混淆：封面、片尾、去水印都必须完成后才交付。

## 5. 任务记录字段建议

```json
{
  "title": "带着热爱继续向前",
  "script": "……",
  "model": "seedance_2.0_fast",
  "duration": 15,
  "ratio": "9:16",
  "resolution": "720p",
  "video_task_id": "",
  "raw_url": "",
  "raw_qc": {"pass": true, "issues": [], "blinks": [], "ship": "ok"},
  "final_local": "最终成果/270102_带着热爱继续向前_竖屏_15s.mp4",
  "final_duration": 17.042,
  "final_frames": 409,
  "feishu_file_token": "",
  "feishu_file_url": "",
  "ocr_check": "成片仅封面标题/刊头/日期/英文副标/工牌/片尾文字，无水印，无字幕",
  "status": "packaged_delivered"
}
```
