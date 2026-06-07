---
name: yt-to-bilibili
description: 完整搬运流水线：YouTube搜索下载 → 中英双语字幕 → ffmpeg硬编码 → B站上传发布
category: media
related_skills:
  - youtube-download
  - video-subtitle-processing
  - bilibili-login
---

# YouTube → Bilibili 完整搬运流水线

## 什么时候用这个技能

用户要求「把油管视频搬运到B站，加中英文字幕」时使用。

## 前置依赖

```bash
# 工具检查
uv tool install yt-dlp     # YouTube下载
uv tool install biliup      # B站上传（Rust CLI版！）
ffmpeg -version             # 视频处理
```

## 完整工作流（8步）

### Phase 1: 定位视频

```bash
# 方法1：用 yt-dlp 搜索
yt-dlp --flat-playlist --dump-json "ytsearch5:C++ documentary 2026"

# 方法2：用 web_search / browser 搜索
# 找到视频后记录 URL
```

### Phase 2: 下载视频

```bash
# 1080p 最佳（平衡画质和文件大小）
yt-dlp -f "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]" \
  --merge-output-format mp4 \
  -o "video_raw.mp4" \
  "https://www.youtube.com/watch?v=VIDEO_ID"
```

> 4K 视频文件太大（每小时3-5GB），B站上传可能超限。1080p 是最佳选择。

### Phase 2.5: 标题与简介命名规范

搬运视频时，标题和简介应遵循以下规则（用户偏好）：

**标题格式**：`原视频标题中文翻译｜补充说明【搬运】`

示例：
```
C++的故事：世界上最具影响力的编程语言｜官方纪录片【搬运】
```

规则：
- 翻译原标题，保留核心技术术语（C++、Python等不翻译）
- 如有副标题用 `｜` 分隔
- 末尾加 `【搬运】` 标注
- 控制在80字以内（B站限制）

**简介格式**：中英双语，包含：
1. 中文概述（1-2句）
2. 英文原文概述（可选，如果是中文内容则不需要）
3. `📥 本视频为搬运，原视频由 xxx 制作`
4. `🔗 原出处：` + 原始链接
5. 章节时间线（如果视频有章节）

### Phase 3: 下载字幕

```bash
# 查看是否有字幕
yt-dlp --list-subs "URL"

# 下载英文字幕（SRT格式）
yt-dlp --sub-langs en --write-subs --sub-format srt --skip-download -o "video" "URL"

# 尝试下载中文自动翻译字幕
yt-dlp --write-auto-subs --sub-langs "zh-Hans" --sub-format srt --skip-download -o "video" "URL"
```

### Phase 4: 翻译字幕为中英双语

如果中文自动字幕被限流（429），自行翻译：

1. 从英文 SRT 提取纯文本（每行一条）
2. 拆分为 4 批（~400行/批）
3. 用 `delegate_task` 并行翻译
4. 合并为双语 SRT：英文原文 + 中文翻译（同一时间轴下）

双语 SRT 格式：
```
1
00:00:01,000 --> 00:00:04,000
English text here
中文翻译文本
```

> 完整参考脚本：`~/bili_videos/merge_subs.py`

### Phase 5: ffmpeg 硬编码字幕

```bash
ffmpeg -i video_raw.mp4 \
  -vf "subtitles=bilingual.srt:fontsdir=/usr/share/fonts/truetype:force_style='\
    FontName=WenQuanYi+Zen+Hei,FontSize=16,\
    PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,\
    BorderStyle=1,Outline=2,MarginV=40,Alignment=2'" \
  -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  video_final.mp4
```

> 编码耗时约等于视频时长。71分钟视频约需50-60分钟。

### Phase 6: B站扫码登录

用 B站 TV 端扫码登录获取 cookies：
- 生成二维码 → 发送给用户
- 用户用 B 站 App 扫码
- 自动保存 cookies 到 `~/bilibili_cookies.json`

完整流程见 `bilibili-login` 技能。

### Phase 7: 上传并发布（关键步骤）

⚠️ **必须用 Rust 版 biliup CLI**，Python 版提交接口已过时！

```bash
biliup --user-cookie ~/bilibili_cookies.json upload \
  --title "视频标题｜中英双语字幕" \
  --tid 122 \                    # 科技分区
  --copyright 2 \                # 转载
  --source "原YouTube链接" \
  --tag "C++,纪录片,科技,中英双语" \
  --desc "简介（中英双语）" \
  video_final.mp4
```

成功后输出 `BVID`，即为 B 站视频 ID。

### Phase 8: 检查发布结果

```bash
# 检查视频是否在线
curl -s "https://api.bilibili.com/x/web-interface/view?bvid=BV1xxxx" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data']['title'] if d['code']==0 else d['message'])"
```

---

## 跨 Agent 兼容性

这些技能本质是 **Markdown 操作指南 + 命令行模板**，任何 AI Agent 都能读懂并执行：

| Agent | 使用方式 |
|-------|---------|
| **Hermes Agent** | 原生支持 SKILL.md，`hermes skills install` 直接加载 |
| **Claude Code** | 内容可直接作为 `CLAUDE.md` 或对话上下文使用 |
| **Codex CLI** | 同理，作为 AGENTS.md 或对话上下文 |
| **Cursor / Windsurf** | 放入 `.cursorrules` 或项目规则文件 |
| **其他 Agent** | 直接阅读 Markdown 内容即可 |

无需格式转换——核心价值在于操作步骤和陷阱记录，任何能读 Markdown 的 Agent 都能用。

## 关键陷阱（血泪教训）

### ⚠️ 不要用 Python biliup 提交
错误: `code 21001 参数错误`
解决: **必须用 Rust CLI** (`uv tool install biliup`)

### ⚠️ 不要重复运行上传命令
每次运行会创建**新视频**（不同 BVID），导致重复投稿。

### ⚠️ TV 登录 cookies 不能编辑/删除
编辑标题简介需要用户在 B 站创作者中心手动操作。

### ⚠️ ffmpeg 编解码很慢
71分钟视频约需50-60分钟。用 `-preset fast -crf 23` 可加快。

### ⚠️ YouTube 自动字幕可能被限流
如果下载中文自动字幕遇到 429，自己翻译更可靠。

---

## 时间估算

| 步骤 | 时间 |
|------|------|
| 搜索视频 | 1-3分钟 |
| 下载视频 | 2-15分钟 |
| 下载字幕 | 1分钟 |
| 翻译（并行） | 10-15分钟 |
| ffmpeg 编码 | 30-60分钟 |
| 上传B站 | 1-2分钟 |
| **总计** | **45-90分钟** |
