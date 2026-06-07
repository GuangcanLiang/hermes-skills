---
name: youtube-download
description: YouTube 视频下载：选最佳画质、获取字幕（含自动翻译）、格式转换
category: media
---

# YouTube 视频下载 (yt-dlp)

## 场景
从 YouTube 下载视频（原画质、带字幕），用于后续处理或搬运到其他平台。

## 依赖

```bash
# 安装 yt-dlp（推荐用 uv tool）
uv tool install yt-dlp

# ffmpeg 用于合并/转码（通常已预装）
ffmpeg -version
```

## 基本下载

### 下载最佳画质（默认）
```bash
yt-dlp "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 下载最佳 1080p（推荐用于搬运）
```bash
yt-dlp -f "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]" \
  --merge-output-format mp4 \
  -o "video_title.mp4" \
  "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 查看可用格式
```bash
yt-dlp -F "https://www.youtube.com/watch?v=VIDEO_ID"
```

## 字幕下载

### 查看可用字幕
```bash
yt-dlp --list-subs "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 下载字幕（不上传视频）
```bash
# 下载手动上传的字幕
yt-dlp --sub-langs en --write-subs --skip-download -o "output" "URL"

# 下载自动生成的字幕
yt-dlp --sub-langs "zh-Hans,en" --write-auto-subs --skip-download -o "output" "URL"
```

### 常见字幕语言代码
- `en` = 英语
- `zh-Hans` = 简体中文（自动翻译）
- `zh-Hans-en` = 简体中文从英语翻译
- `ja` = 日语

### 字幕格式
- `srt` = 通用文本格式（推荐）
- `vtt` = WebVTT 格式
- `json3` = JSON 格式

指定格式： `--sub-format srt`

### 如果遇到 429 Too Many Requests
YouTube 可能限流自动翻译字幕。解决方法：
1. 等待15秒后重试
2. 换不同的 User-Agent
3. 先用 API 获取英文原版，自行翻译（见 `video-subtitle-processing` 技能）

## 重要参数说明

| 参数 | 作用 |
|------|------|
| `-f "bestvideo+bestaudio"` | 最佳画质+最佳音频 |
| `--merge-output-format mp4` | 合并为 MP4 |
| `--write-subs` | 下载手动上传字幕 |
| `--write-auto-subs` | 下载自动生成字幕（含翻译） |
| `--sub-langs "en,zh-Hans"` | 指定字幕语言 |
| `--skip-download` | 只下载字幕不下载视频 |
| `-o "模板"` | 输出文件名模板 |
| `--embed-subs` | 将字幕嵌入视频文件 |
| `--embed-thumbnail` | 嵌入缩略图 |

## 完整示例：下载视频+中英字幕

```bash
yt-dlp -f "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]" \
  --merge-output-format mp4 \
  --sub-langs "en,zh-Hans" \
  --write-auto-subs \
  --sub-format srt \
  --embed-subs \
  -o "~/downloads/%(title)s.%(ext)s" \
  "https://www.youtube.com/watch?v=VIDEO_ID"
```

## 视频大小估算

| 画质 | 编码 | 每小时大小 |
|------|------|-----------|
| 4K (2160p) | AV1 | ~350MB |
| 4K (2160p) | H.264 | ~3-5GB |
| 1080p | AV1 | ~200MB |
| 1080p | H.264 | ~1-1.5GB |
| 720p | H.264 | ~500MB |

## 常见问题

1. **WARNING: JS runtime not found** — 不影响下载，忽略
2. **HTTP Error 429** — 请求太快，加 `sleep` 或换 IP
3. **YouTube 格式经常变** — 保持 yt-dlp 最新版：`uv tool upgrade yt-dlp`
4. **下载很慢** — 尝试加 `--limit-rate 5M` 限制速度不会改善，换时间段再试
