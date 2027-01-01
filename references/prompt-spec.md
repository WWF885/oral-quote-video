# Prompt 规格与素材顺序

## 调用参数

- 工具：`video_generation`
- 模型：`seedance_2.0_fast`
- 时长：15 秒；比例：9:16；分辨率：720p；数量：1 条
- 素材仅使用图片：`image_reference_url_list`（9 张）
- `input_video_urls`、`input_audio_urls` 留空
- 用户明确指定其他模型，或台词明显超出 15 秒容量时，先按 `doubao-creative-video` 的交互合同确认，不自行换模型。

## 参考图顺序（不可打乱）

| 序号 | 用途 | 本地资产 | 原 URL |
|---|---|---|---|
| 素材1 | 王文锋侧面实拍 | `assets/refs/person_01_side.jpg` | `https://aka.doubaocdn.com/s/1UAlj8YaeB` |
| 素材2 | 王文锋正面实拍 | `assets/refs/person_02_front.jpg` | `https://aka.doubaocdn.com/s/HCuyYPUUU4` |
| 素材3 | 王文锋侧脸近景 | `assets/refs/person_03_side_close.jpg` | `https://aka.doubaocdn.com/s/e7OIa9LtDl` |
| 素材4 | 王文锋正面近景 | `assets/refs/person_04_front_close.jpg` | `https://aka.doubaocdn.com/s/jI46rrCPN6` |
| 素材5 | 工牌正面标准卡面 | `assets/refs/badge_front_2026.png` | `https://aka.doubaocdn.com/s/HZnfdBPN9b` |
| 素材6 | 02 云母白钛银工牌实物 | `assets/refs/badge_02_silver.jpg` | `https://aka.doubaocdn.com/s/9mfN9hJK1r` |
| 素材7 | 手表侧视 | `assets/refs/watch_side.jpg` | `https://aka.doubaocdn.com/s/60vcpxyUWl` |
| 素材8 | 手表表带正面 | `assets/refs/watch_strap.jpg` | `https://aka.doubaocdn.com/s/PvyF6Hvy2Z` |
| 素材9 | 海峡号单船侧视（裁剪） | `assets/refs/haixia_side.png` | `https://aka.doubaocdn.com/s/fOi1Hjj7kh` |

> 素材9 由用户上传的多角度参考图 `https://aka.doubaocdn.com/s/ezHVrhXtpM` 裁剪成单船侧视，避免多船视图互相干扰。若 URL 失效，用 `FileBatchUpload` 重新上传本地资产并更新本表。

## 渲染方式

```bash
python3 scripts/render_prompt.py --script-file 过程资料/文案.txt \
  --theme "<一句主题>" --blinks "2.2,5.0,7.9,10.7,13.5" \
  --out 过程资料/提示词_v1.txt
```

- 默认自动把文案分为 4 段并按字数分配 0–15 秒。
- 也可用 `--segments-json` 指定 4 段 `{start,end,text}`。
- 默认场景、服装、关键词写在脚本常量与 `assets/templates/prompt_template.txt` 中；用户指定后传 `--scene-desc` / `--outfit` / `--keywords` 覆盖。
- 模板文件中的“海峡号外观与文字要求”“眨眼要求”“全局补充”不要删改；改结构时只改模板。

## 必须保留的硬约束

1. **人物锁定**：只用素材1–4做身份证参考；不瘦脸、不美颜、不年轻化、不换脸、不换装。
2. **工牌**：素材5决定卡面内容与文字，素材6决定材质与挂绳；卡面必须正向、清晰、不镜像、不遮挡。
3. **手表**：素材7、8同一只表；银色圆壳、黑色息屏、棕皮带白双线；袖口可遮一部分，不刻意亮表。
4. **海峡号**：素材9是唯一船体依据；双体高速客滚船；停在人物右后方海中央；四周 360° 都是开阔海水；画面中船边不出现码头、岸线、泊位、栈桥、系缆桩、护栏、防波堤、礁石；船体不扭曲、不变形、不换船型；船身「CSF」「海峡号」字样正向可读、不镜像、不错字。
5. **构图**：人物位于画面左侧三分之一略靠上；高度约 68%、宽度不超过 50%；头顶留约 10%；右侧留给海峡号；双手完整入镜。
6. **手势**：全片 3 次腰侧小动作（开场右手一摊、中段左手一摊、结尾双手轻开一送），其余时间双手自然垂放；不要捏手指、按压、连续交替、举过肩。
7. **眨眼**：5 个固定时间点，约每 3 秒一次，最长间隔不超过 3.5 秒；必须完整闭眼再睁开，不用眯眼替代。
8. **无字幕**：每段写“仅发声，无字幕”“不要字幕，不要任何画面文字”；结尾写“全程禁止出现任何文字字幕、逐句字幕、自动字幕、标题、花字、标语、水印、Logo、贴纸”。
9. **单镜头**：固定机位完全静止，不推拉摇移、不变焦、不切镜、不晃动。
10. **开场**：0.0 秒直接开口，不设开头定格；封面和片尾走后期。

## 禁止写法

- 不要逐句编写复杂手势（如“捏合、按压、交替、双手同时抬起再收拢”）。
- 不要把船写在码头边、岸边或写着“停泊在码头旁”。
- 不要写“人物居中”与“左侧三分之一”混用。
- 不要只写“无字幕”四个字而不写反向约束。
- 不要用文字替代素材1–9；所有参考图必须实际传入。