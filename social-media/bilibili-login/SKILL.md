---
name: bilibili-login
description: B站自动化：扫码登录、上传视频、提交发布，以及cookies管理与API限制说明
category: social-media
---

# B站扫码登录流程 (Bilibili QR Login)

## 场景
用户想让你登录ta的B站账号并执行操作（如上传视频、获取信息等）。AI agent本身没有B站账号，需要通过用户扫码来完成登录。

## 准备工作

确保以下Python包已安装：
```bash
uv pip install requests qrcode[pil]
```

（biliup 非必需，但安装后可复用其登录逻辑）

## 登录步骤

### Step 1: 获取 QR Code auth_code

调用 B站 TV 端登录 API：
```
POST http://passport.bilibili.com/x/passport-tv-login/qrcode/auth_code
参数: appkey=4409e2ce8ffd12b8, local_id=0, ts=当前时间戳
签名: md5(urlencode(params) + "59b43e04ad6965f34319062b478f83dd")
```

返回：
```json
{
  "code": 0,
  "data": {
    "url": "https://passport.bilibili.com/x/passport-tv-login/h5/qrcode/auth?auth_code=xxx",
    "auth_code": "xxx"
  }
}
```

### Step 2: 生成二维码图片

将以下 URL 编码为二维码：
```
https://passport.bilibili.com/x/passport-tv-login/h5/qrcode/auth?auth_code=<auth_code>
```

用 `qrcode` 库生成 PNG 图片，通过 `MEDIA:` 方式发送给用户。

同时提供手机浏览器打开链接的方式（更快捷），用户打开后自动跳转B站App。

### Step 3: 轮询等待用户扫码

```
POST http://passport.bilibili.com/x/passport-tv-login/qrcode/poll
参数: appkey=4409e2ce8ffd12b8, auth_code=<auth_code>, local_id=0, ts=当前时间戳
签名: md5(urlencode(params) + "59b43e04ad6965f34319062b478f83dd")
```

状态码：
- `86039`: 等待扫码（未扫描）
- `86042`: 已扫码，等待确认
- `0`: 登录成功！返回的数据包含 cookies
- `86038`: 二维码过期（需重新生成）

### Step 4: 保存登录态

登录成功返回的 `data.cookie_info.cookies` 数组中包含：
- `SESSDATA` — 会话cookie
- `bili_jct` — CSRF token
- `DedeUserID` — 用户UID
- `sid` — session id

同时还有 `access_token` 和 `refresh_token`（有效期180天）。

将完整 data 保存为 JSON 文件供后续使用。

## 参考脚本

保存在 `~/bili_login_flow.py` 的完整脚本实现了以上所有流程：
- 生成二维码并保存为 PNG
- 轮询扫描状态
- 登录成功自动保存 cookies 到 `~/bilibili_cookies.json`

## 常见问题

1. **二维码过期**：有效期约3分钟，超时后需重新生成
2. **速率限制 (429)**：连续请求可能触发，间隔15秒再试
3. **用户收不到二维码**：两种方式都发给用户（图片 + 链接）
4. **cookies有效期**：约180天，refresh_token可续期

## 上传视频（完整流程）

登录后可用 `biliup` 工具上传视频。推荐使用 **Rust 版 biliup CLI**（上传+提交一次完成）。

### 安装 biliup CLI

```bash
uv tool install biliup
# 验证安装
biliup --version  # 应显示 biliup-cli 1.2.1+
```

### 上传并提交（推荐用 Rust CLI）

```bash
biliup --user-cookie ~/bilibili_cookies.json upload \
  --title "视频标题（80字以内）" \
  --tid 122 \              # 分区ID：122=科技
  --copyright 2 \           # 2=转载，1=原创
  --source "原视频出处URL" \
  --tag "标签1,标签2,标签3" \
  --desc "视频简介" \
  /path/to/video.mp4
```

常用分区 TID：
- 122 = 科技
- 124 = 趣味科普人文
- 171 = 计算机技术
- 174 = 生活
- 4 = 游戏

上传完毕后 biliup 会自动提交发布，成功输出 `BVID` 即为 B 站视频 ID。

### 备用方案：Python biliup 库

如果 Rust CLI 不可用，可用 Python 库分步上传：

```python
from biliup.plugins.bili_webup import BiliBili, Data

video = Data()
video.title = "标题"
video.tid = 122
video.tag = ["标签"]
video.desc = "简介"
video.copyright = 2
video.source = "来源URL"

bili = BiliBili(video)
# 设置 cookies（从 bilibili_cookies.json 加载）
import json
with open('~/bilibili_cookies.json') as f:
    cookies = json.load(f)
from requests.utils import add_dict_to_cookiejar
cookie_dict = {c['name']: c['value'] for c in cookies['cookie_info']['cookies']}
add_dict_to_cookiejar(bili._BiliBili__session.cookies, cookie_dict)

# 上传文件
result = bili.upload_file('/path/to/video.mp4')
video_part = result
video.append(video_part)

# 提交
submit_result = bili.submit('web')
```

## 编辑/删除视频的限制

⚠️ **TV 端扫码获取的 cookies（SESSDATA + bili_jct）对 B 站网页端编辑/删除 API 不兼容**，会遇到 CSRF 校验失败（code -111）或参数错误（code 21001）。

解决方案：
- ✅ 上传和提交功能正常（用 Rust biliup CLI 或 Python 库都可）
- ❌ 编辑标题/简介、删除视频：需要用户自己在 **B 站创作者中心**（https://member.bilibili.com）手动操作
- ❌ 通过 TV 登录获取的 access_token 不支持 web 编辑接口的 CSRF 验证

## 跨平台兼容性

这些「技能」本质是结构性 Markdown + 命令行模板，所有现代 AI Agent 都能直接使用：
- **Claude Code**: 内容可作为 `CLAUDE.md` 或上下文
- **Codex CLI**: 同理，作为 AGENTS.md
- **Cursor / Windsurf**: 放入项目规则文件(.cursorrules)
- 无需格式转换

## 完整工作流时间参考

从 YouTube 搬运到 B 站的典型耗时（1小时视频，1.2GB）：

| 步骤 | 耗时 | 备注 |
|------|------|------|
| 搜索定位视频 | 1-3分钟 | web_search / yt-dlp search |
| 下载原视频 | 2-15分钟 | 取决于画质和网速 |
| 下载字幕 | 30秒 | yt-dlp --write-subs |
| 翻译（1600条） | 10-15分钟 | 并行subagent翻译 |
| ffmpeg硬编码字幕 | 30-60分钟 | 取决于CPU和视频时长 |
| 上传B站 | 45秒-2分钟 | 1.2GB约45秒 |
| 总耗时 | 约45-90分钟 | 大部分在ffmpeg编码 |

## 重要经验教训

1. **不要用 Python 版 biliup 提交**（参数过旧，code 21001 参数错误）。**必须用 Rust 版 biliup CLI** 才能成功提交发布。

2. **TV端扫码cookies的局限**：获取的 SESSDATA + bili_jct 可以成功上传和发布，但**不兼容网页端编辑/删除 API**（CSRF 校验失败 -111）。编辑标题简介需要用户手动在 B 站创作者中心操作。

3. **重复提交的坑**：如果多次运行上传命令，会创建**多条重复视频**（不同 BVID）。上传前先确认。

4. **biliup Rust CLI 全量重传**：每次运行都会重新上传整个文件（即使文件已上传过）。上传完成后自动提交发布。

5. **biliup 安装方式**：用 `uv tool install biliup` 而不是 `uv pip install biliup`，前者提供完整的 Rust CLI 二进制，后者只有 Python 库（提交部分已过时）。

## 常见问题
