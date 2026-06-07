---
name: video-subtitle-processing
description: 视频字幕处理：SRT解析、批量翻译中英双语、ffmpeg硬编码字幕到视频
category: media
---

# 视频字幕处理 (中英双语)

## 场景
为下载的视频添加中英双语硬编码字幕，适合搬运到国内平台（如B站）。

## 工作流

1. 下载英文字幕（SRT格式）
2. 提取文本 → 批量翻译成中文
3. 合并为双语SRT
4. ffmpeg 硬编码到视频

---

## 第一步：字幕提取与翻译

### 提取英文字幕文本

```python
import re

with open('video.en.srt') as f:
    content = f.read()

entries = re.split(r'\n\n+', content.strip())
lines_data = []
for entry in entries:
    lines = entry.strip().split('\n')
    if len(lines) >= 3:
        text = '\n'.join(lines[2:]).strip()
        lines_data.append(text.replace('\n', ' '))

# 保存纯文本行
with open('english_texts.txt', 'w') as f:
    for line in lines_data:
        f.write(line + '\n')
```

### 批量翻译（并行 subagent）

字幕条目多（~1600条/小时视频），拆成4批用 `delegate_task` 并行翻译：

```
批次大小 = 总条目 ÷ 4
每批约 400 行，~14KB 文本
```

翻译要求：
- 逐行翻译，保持顺序
- 技术专有名词保留英文（C++、Bjarne Stroustrup 等）
- 对话标记 `>>` 保留
- 口语化自然

### 合并为双语 SRT

```python
# 格式：双语条目
1
00:00:01,000 --> 00:00:04,000
English text here
中文翻译文本

2
00:00:04,000 --> 00:00:08,000
Next English line
下一句中文
```

参考脚本：`~/bili_videos/merge_subs.py`

内置脚本：`scripts/merge_bilingual_srt.py` — 一键合并英文SRT和各批次中文翻译

翻译模板：`references/subagent-translation-prompt.md` — 复用给子 Agent 的任务描述

---

## 第二步：ffmpeg 硬编码字幕

### 基本命令

```bash
ffmpeg -i input.mp4 \
  -vf "subtitles=bilingual.srt:fontsdir=/usr/share/fonts/truetype:force_style='\
    FontName=WenQuanYi+Zen+Hei,\
    FontSize=16,\
    PrimaryColour=&H00FFFFFF,\
    OutlineColour=&H00000000,\
    BorderStyle=1,\
    Outline=2,\
    MarginV=40,\
    Alignment=2'" \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  output.mp4
```

### 字幕样式参数说明

| 参数 | 值 | 作用 |
|------|-----|------|
| FontName | WenQuanYi+Zen+Hei | 中英文都支持的字体 |
| FontSize | 16 | 字号（自适应） |
| PrimaryColour | &H00FFFFFF | 白色字体 |
| OutlineColour | &H00000000 | 黑色描边 |
| BorderStyle | 1 | 轮廓边框 |
| Outline | 2 | 描边宽度 |
| MarginV | 40 | 底部边距 |
| Alignment | 2 | 底部居中 |

### 编码参数说明

| 参数 | 值 | 说明 |
|------|-----|------|
| `-c:v libx264` | H.264编码 | 兼容性最好 |
| `-preset medium` | 平衡 | 越快画质越差，越慢文件越小 |
| `-crf 20` | 高质量 | 18-28范围，数值越小质量越高 |
| `-c:a aac -b:a 128k` | 音频 | 128kbps 立体声 |
| `-movflags +faststart` | 网络优化 | 元数据移到文件头 |

### CRF 质量参考

| CRF | 质量 | 文件大小（1h 1080p） |
|-----|------|---------------------|
| 18 | 极高 | ~3-4 GB |
| 20 | 高（推荐） | ~1-2 GB |
| 23 | 中等 | ~700MB-1GB |
| 28 | 低 | ~300-500MB |

### 编码速度参考

| 硬件 | 视频时长 | 编码时间 |
|------|---------|---------|
| 2核CPU | 1小时 1080p | 50-60分钟 |
| 4核CPU | 1小时 1080p | 30-40分钟 |
| 8核CPU | 1小时 1080p | 15-25分钟 |

---

## 常见问题

1. **字体找不到** — 先 `fc-list :lang=zh` 查看已安装的中文字体
2. **字幕不同步** — 检查 SRT 时间戳格式是否正确
3. **编码太慢** — 用 `-preset fast` 或 `-crf 23` 牺牲一点质量换速度
4. **视频太大** — 提高 CRF 值或降低分辨率
