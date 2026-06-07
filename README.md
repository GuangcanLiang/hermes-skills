# Hermes Agent Skills

> Reusable, portable skills for [Hermes Agent](https://github.com/NousResearch/hermes-agent) — also compatible with Codex CLI and Claude Code with minimal adaptation.

## Skills

| Category | Skill | Description |
|----------|-------|-------------|
| Social Media | `bilibili-login` | Bilibili QR code login, cookie management, session validation |
| Media | `youtube-download` | YouTube video/audio download via yt-dlp, subtitle extraction |
| Media | `video-subtitle-processing` | Bilingual subtitle translation & hardcode burn-in via ffmpeg |
| Media | `yt-to-bilibili` | Full pipeline: download → translate → encode → upload |
| MLOps | `edge-tts-auto-lang` | Auto-detect CJK language for Edge TTS, fallback to OpenAI |

## Usage

Each skill is a `SKILL.md` file with YAML frontmatter. Load in Hermes with:

```
skill_view(name='bilibili-login')
```

For Codex / Claude Code, copy the relevant procedure sections into your prompt.

## License

MIT
