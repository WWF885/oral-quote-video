# Prompt 规格与素材顺序

## 调用参数

- 工具：`video_generation`
- 模型：`seedance_2.0_fast`
- 时长：15 秒；比例：9:16；分辨率：720p；数量：1 条
- 素材仅使用图片：`image_reference_url_list`（6–9 张，按 `render_prompt.py` 输出顺序）
- `input_video_urls`、`input_audio_urls` 留空
- 用户明确指定其他模型，或台词明显超出 15 秒容量时，先按 `doubao-creative-video` 的交互合同确认，不自行换模型。

## 参考图顺序（按组合条件，最多 9 张）

前 5 张永远相同，之后按 `mode/sleeve` 追加：

| 序号 | 用途 | 本地资产 | 原 URL |
|---|---|---|---|
| 素材1 | 王文锋侧面实拍 | `assets/refs/person_01_side.jpg` | `https://aka.doubaocdn.com/s/1UAlj8YaeB` |
| 素材2 | 王文锋正面实拍 | `assets/refs/person_02_front.jpg` | `https://aka.doubaocdn.com/s/HCuyYPUUU4` |
| 素材3 | 王文锋侧脸近景 | `assets/refs/person_03_side_close.jpg` | `https://aka.doubaocdn.com/s/e7OIa9LtDl` |
| 素材4 | 王文锋正面近景 | `assets/refs/person_04_front_close.jpg` | `https://aka.doubaocdn.com/s/jI46rrCPN6` |
| 素材5 | 体型参考（红西装上半身、已裁掉头/表/背景） | `assets/refs/body_shape.png` | `https://aka.doubaocdn.com/s/GRZqhk45f1` |
| 追加 | `mode=ship`：海峡号单船侧视（裁剪） | `assets/refs/haixia_side.png` | `https://aka.doubaocdn.com/s/fOi1Hjj7kh` |
| 追加 | `mode=badge`：工牌正面标准卡面 | `assets/refs/badge_front_2026.png` | `https://aka.doubaocdn.com/s/HZnfdBPN9b` |
| 追加 | `mode=badge`：02 云母白钛银工牌实物 | `assets/refs/badge_02_silver.jpg` | `https://aka.doubaocdn.com/s/9mfN9hJK1r` |
| 追加 | `sleeve=short`：手表侧视 | `assets/refs/watch_side.jpg` | `https://aka.doubaocdn.com/s/60vcpxyUWl` |
| 追加 | `sleeve=short`：手表表带正面 | `assets/refs/watch_strap.jpg` | `https://aka.doubaocdn.com/s/PvyF6Hvy2Z` |

组合与张数：

| 组合 | 张数 | 参考图顺序 |
|---|---|---|
| `ship + long`（默认） | 6 | 1–4 本人、5 体型、6 海峡号 |
| `ship + short` | 8 | 1–4 本人、5 体型、6 海峡号、7–8 手表 |
| `badge + long` | 7 | 1–4 本人、5 体型、6 工牌卡面、7 工牌实物 |
| `badge + short` | 9 | 1–4 本人、5 体型、6–7 工牌、8–9 手表 |

> 若链接失效，用 `FileBatchUpload` 上传本地资产并更新本表与 `scripts/render_prompt.py` 的 `REFS`。
> 素材 URL 与源码在公开仓库中已暴露，注意隐私边界；不要随意更换人物素材。

## 渲染方式

```bash
python3 scripts/render_prompt.py --script-file 过程资料/文案.txt \
  --theme "<主题>" --mode ship --sleeve long \
  --out 过程资料/提示词_v1.txt
```

- `--mode ship`：海峡号背景，不戴工牌；`--mode badge`：戴 02 工牌，非海峡号场景。
- `--sleeve long`：长袖遮表，不传手表图；`--sleeve short`：短袖露表，自动追加手表图。
- 默认自动把文案分为 4 段并按字数分配 0–15 秒；也可用 `--segments-json` 指定 4 段 `{start,end,text}`。
- 默认服装 `浅灰色休闲西装外套、内搭白色圆领T恤`，可传 `--outfit` 覆盖（须为休闲外套或衬衫＋T恤）。
- 默认 6 次眨眼 `1.0,3.6,6.2,8.8,11.4,14.0`，可用 `--blinks` 覆盖，间隔不得超 4 秒。
- 脚本输出 JSON 的 `refs` 即上传顺序与槽位；不要改动顺序或超过 9 张。

## 必须保留的硬约束

1. **人物锁定**：只用素材1–4做身份参考；不瘦脸、不美颜、不年轻化、不换脸、不换装。
2. **体型**：素材5决定肩宽、胸廓厚度与骨架；肩宽厚胸敦实，禁止窄肩溜肩瘦削单薄。
3. **工牌与海峡号二选一**：`mode=ship` 不戴工牌/挂绳，船海中央、四周纯海水，不靠岸、无码头/趸船/浮码头/登船平台；`mode=badge` 戴 02 工牌，场景不出现海峡号或其他船。用户说“背景不是船/换个背景”时必须走 `mode=badge`（带 2 张工牌参考图），不得只删船而保留无工牌。
4. **服装**：休闲外套或衬衫＋T恤；长袖袖口盖腕、不出现手表/表盘/表带；短袖完整佩戴固定手表（银圆壳、黑息屏、棕皮带白双线）。
5. **构图**：人物位于画面左侧三分之一略靠上；高度约 68%、宽度不超过 50%；头顶留约 10%；双臂双手完整入镜。
6. **手势**：全片 3 次腰侧小动作（开场右手一摊、中段左手一摊、结尾双手轻开一送），其余时间双手自然垂放；不要捏手指、按压、连续交替、举过肩。
7. **眨眼**：6 个固定时间点，约每 2.6 秒一次，最长不超过 4 秒；必须完整闭眼再睁开，不用眯眼替代。
8. **无字幕**：每段写“仅发声，无字幕”“不要字幕，不要任何画面文字”；结尾写“全程禁止出现任何文字字幕、逐句字幕、自动字幕、标题、花字、标语、水印、Logo、贴纸”。
9. **单镜头**：固定机位完全静止，不推拉摇移、不变焦、不切镜、不晃动。
10. **开场**：0.0 秒直接开口，不设开头定格；封面和片尾走后期。

## 禁止写法

- 不要把工牌与海峡号写在同一画面（“戴工牌站在海峡号前”直接违规）。
- 用户要求背景不是船时，不要继续用 `mode=ship` 或只把船写没；必须改 `--mode badge` 并上传工牌参考图。
- 不要写“长袖袖口可露一半手表/表壳自然可见”（已废止）；长袖必须盖住手腕不露表。
- 不要把船写在码头边、岸边或写着“停泊在码头旁”。
- 不要逐句编写复杂手势（如“捏合、按压、交替、双手同时抬起再收拢”）。
- 不要写“人物居中”与“左侧三分之一”混用。
- 不要只写“无字幕”四个字而不写反向约束。
- 不要用文字替代参考图；参考图必须按脚本顺序实际传入。
