# 归档与交付

## 1. 本地命名

```text
<主项目>/<YYMMDD>_<标题>/
├── 最终成果/
│   ├── <YYMMDD>_<标题>_竖屏_15s.mp4
│   └── <YYMMDD>_<标题>_封面.png
├── 过程资料/
│   ├── 文案.txt
│   ├── 任务记录_v1.json
│   ├── 提示词_v1.txt
│   ├── raw_v1.mp4 / clean1.mp4 / final.mp4
│   ├── ocr_raw_result.json / ocr_final_result.json / final_verify_v1.json
│   └── cover.png / title_layer.png
├── 素材/
└── 聊天记录/
```

- 文件名标题使用用户确认的标题（去掉空格与标点）。
- `过程资料/` 保留每一版 raw、提示词、任务记录，不覆盖历史。

## 2. 飞书归档

- 固定文件夹：「🤓金句口播」，folder_token `ZE6kfO8PmlpDNUdgHPsc7Dk8n7b`。
- 上传前确认目标文件不存在同名文件；避免重复上传。
- 上传后把 `data.file_token`、`data.url` 记入 `任务记录`。

```bash
lark-cli drive +upload --as user \
  --parent-folder-token ZE6kfO8PmlpDNUdgHPsc7Dk8n7b \
  --file "最终成果/<YYMMDD>_<标题>_竖屏_15s.mp4" \
  --name "<YYMMDD>_<标题>_竖屏_15s.mp4"
```

> 内联 Markdown 路径仅示意；调用前先读 `lark-drive/SKILL.md` 与 upload reference，以真实参数为准。
> 使用 `--as user`，不要用 bot 身份。

## 3. 上传后 RichMediaCard 交付

先 `FileBatchUpload` 上传本地预览：

```json
{"path_list":["最终成果/<YYMMDD>_<标题>_竖屏_15s.mp4"]}
```

得到 URL 后输出两个独立卡片：

```html
<RichMediaCard>{"refs":["https://aka.doubaocdn.com/s/成片URL"]}</RichMediaCard>

<RichMediaCard>{"refs":["https://aka.doubaocdn.com/s/封面URL"]}</RichMediaCard>
```

- 成片与封面分开两个卡片，成片在前、封面在后。
- 不使用 Markdown 图片/链接，不使用本地路径。
- 对话里只需要简短说明成片已去字幕、去水印、含封面与 1 秒片尾、已上传飞书。

## 4. 任务记录更新

按 `C:\Users\Administrator\AppData\Local\DoubaoWork\User Data\Profile 25\.doubaowork\agent_mode\workspace\.user_skills\oral-quote-video\references\workflow.md` 的任务记录模板更新：

```json
{
  "status": "packaged_delivered",
  "task_id": "<Seedance task_id>",
  "feishu_file_token": "<飞书 file_token>",
  "feishu_file_url": "<飞书链接>",
  "final_path": "最终成果/<YYMMDD>_<标题>_竖屏_15s.mp4",
  "cover_path": "最终成果/<YYMMDD>_<标题>_封面.png",
  "ocr_check": "成片 OCR 仅封面标题+船身字+片尾字，无豆包AI生成、无Subtitle",
  "verify": {"ok": true, "duration": 17.042, "frames": 409}
}
```

- 若需精选库入库：先请用户确认（方案 B + 封面 URL），再按用户确认更新总览表与精选表，不自动复制到「精选库」。
- 若用户来自审核表：回填成片链接、成片附件、执行状态=已生成。

## 5. 交付前检查

- [ ] 成片无字幕、无「豆包AI生成」水印
- [ ] 时长与规格：720×1280、24fps、17 秒
- [ ] 固定片尾 1 秒
- [ ] 封面标题与用户确认一致
- [ ] 飞书已上传并在任务记录留存链接
- [ ] 两个 RichMediaCard 已按顺序发出
