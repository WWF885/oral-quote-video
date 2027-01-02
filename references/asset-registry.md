# 固定素材与账号参数

## 1. 参考图（按条件组合，最多 9 张）

| 顺序/角色 | 文件 | 说明 | 原 URL |
|---|---|---|---|
| 1 | `assets/refs/person_01_side.jpg` | 王文锋侧面实拍 | `https://aka.doubaocdn.com/s/1UAlj8YaeB` |
| 2 | `assets/refs/person_02_front.jpg` | 正面实拍（白墙、黑白千鸟格外套） | `https://aka.doubaocdn.com/s/HCuyYPUUU4` |
| 3 | `assets/refs/person_03_side_close.jpg` | 侧脸近景（灰衬衫） | `https://aka.doubaocdn.com/s/e7OIa9LtDl` |
| 4 | `assets/refs/person_04_front_close.jpg` | 正面近景（灰衬衫） | `https://aka.doubaocdn.com/s/jI46rrCPN6` |
| 5（必带） | `assets/refs/body_shape.png` | 红西装躯干体型参考（上半身无头无表，宽肩厚胸） | `https://aka.doubaocdn.com/s/GRZqhk45f1` |
| 追加（ship） | `assets/refs/haixia_side.png` | 海峡号单船侧视（由多角度图裁剪） | `https://aka.doubaocdn.com/s/fOi1Hjj7kh` |
| 追加（badge） | `assets/refs/badge_front_2026.png` | 「海峡号2026」工牌正面标准卡面 | `https://aka.doubaocdn.com/s/HZnfdBPN9b` |
| 追加（badge） | `assets/refs/badge_02_silver.jpg` | 02 云母白钛银工牌实物 | `https://aka.doubaocdn.com/s/9mfN9hJK1r` |
| 追加（short） | `assets/refs/watch_side.jpg` | 手表侧视（银色圆壳、黑息屏、棕皮带） | `https://aka.doubaocdn.com/s/60vcpxyUWl` |
| 追加（short） | `assets/refs/watch_strap.jpg` | 手表表带正面（棕皮带白双线） | `https://aka.doubaocdn.com/s/PvyF6Hvy2Z` |

- 多角度海峡号原图（备用）：`https://aka.doubaocdn.com/s/ezHVrhXtpM`
- 组合张数：`ship+long` 6 张；`ship+short` 8 张；`badge+long` 7 张；`badge+short` 9 张。
- 铁律：**有船不戴牌，戴牌不出现船**；长袖不传手表图，短袖才传两张手表图。
- 如果链接失效，用 `FileBatchUpload` 上传本地文件，得到新的 `aka.doubaocdn.com` URL 后同步更新本表与 `scripts/render_prompt.py`；不要凭空编 URL。

## 2. 固定片尾

| 文件 | 原 URL | 用法 |
|---|---|---|
| `assets/tail/tail_haixia_traveler.png` | `https://aka.doubaocdn.com/s/fd2QMQRnvp` | 等比缩放到 720×1280，完整显示，1 秒 24 帧 |

## 3. 本地工具与模型

| 项 | 路径 |
|---|---|
| 眨眼模型 | `assets/models/face_landmarker.task`（MediaPipe FaceLandmarker） |
| 封面字体 | Black：`/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc`（index 2，150px 主标题）；Medium：`/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc`（index 2，刊头/日期/英文副标） |
| 视频处理 | `ffmpeg` / `ffprobe` |
| 图片处理 | Python `PIL`、`opencv-python`、`numpy` |
| MediaKit | `mediakit-cli video video-ocr` / `erase-video-subtitle-pro` / `shared query-task` |

## 4. 固定账号与归档参数

| 项 | 值 |
|---|---|
| 用户 | 王文锋（海峡旅者王文锋 AI） |
| 口播成片飞书文件夹 | `ZE6kfO8PmlpDNUdgHPsc7Dk8n7b`（「🤓金句口播」） |
| 口播项目本地目录 | `/home/user/Doubao/chats/38462738866846722/261230_口播金句语录` |
| 根 AGENTS.md | `https://fcnn27nk91qr.feishu.cn/file/JL4rbWr2hosyEixoR9Oc7StUnsu` |
| 👾豆包创作根文件夹 | `BCpQfBey2lmRS3df0jmcfwzHnQx` |

## 5. 默认人设与文案风格

- 王文锋：1987 年生于福建平潭东庠岛，深耕平潭两岸文旅（海峡号客轮、海坛1号游轮、旅游行业协会、团委副书记），个人 IP「海峡旅者王文锋 AI」，定位传统行业 AI 转型实战探索者。
- 口播文案：短句、口语、有推进感；约 70 字（60–80字）；不写自我介绍（用户明确要求时除外）；不说“第一天/第二天”；结尾给行动或祝福。
- 默认造型：浅灰色休闲西装外套＋白色圆领T恤；长袖袖口盖腕不露表；可换衬衫＋T恤或其他休闲外套。
