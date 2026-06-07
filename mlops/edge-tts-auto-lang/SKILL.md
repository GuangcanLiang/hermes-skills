---
name: edge-tts-auto-lang
description: >
  Edge TTS 语言自动检测 + OpenAI fallback. 补丁文件及恢复教程。
  Patch files in references/ for re-apply after Hermes updates.
version: 2.0.0
author: Lingca
tags: [tts, edge, voice, language-detection, patch, fallback]
related_skills: [hermes-agent]
---

# Edge TTS 语言自适应 + OpenAI Fallback Patch

## 修改了什么

对 `tools/tts_tool.py` 做了三处改动，见 `references/edge-tts-tts_tool.py.patch`：

### 1. 语言-语音映射表

检测文本中的文字范围，自动选择匹配的 Edge TTS 语音：

- 中文 CJK → `zh-CN-XiaoxiaoNeural`
- 日文 Hiragana/Katakana → `ja-JP-NanamiNeural`
- 韩文 Hangul → `ko-KR-SunHiNeural`
- 英文/其他 → 配置的 `edge.voice` 或默认 `en-US-AriaNeural`

### 2. `_generate_edge_tts()` 自动检测

即使 config 里写了 `voice: en-US-AriaNeural`，中文文本也会自动切换语音。配置的语音只作为英文首选。

### 3. Edge → OpenAI fallback

Edge TTS 生成失败时（语音不匹配、网络问题），自动尝试 OpenAI TTS。

## 配置文件参考

完整修改后的文件：`references/tts_tool.py.modified`

## 更新后重新打补丁

```bash
cd ~/.hermes/hermes-agent
git pull
git apply ~/.hermes/skills/mlops/edge-tts-auto-lang/references/edge-tts-tts_tool.py.patch
```

`git apply` 因行号偏移失败时：

```bash
cd ~/.hermes/hermes-agent
patch -p1 < ~/.hermes/skills/mlops/edge-tts-auto-lang/references/edge-tts-tts_tool.py.patch
```

## 验证

```bash
cd ~/.hermes/hermes-agent && source venv/bin/activate
python3 -c "from tools.tts_tool import _generate_edge_tts; import asyncio; asyncio.run(_generate_edge_tts('你好測試', '/tmp/v.mp3', {'edge': {}})); print('OK')"
```

## 回滚

```bash
cd ~/.hermes/hermes-agent
git checkout tools/tts_tool.py
```
