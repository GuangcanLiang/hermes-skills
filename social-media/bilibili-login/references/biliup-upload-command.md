# biliup 上传命令模板

## Rust CLI（推荐——上传+提交一步完成）

```bash
biliup --user-cookie ~/bilibili_cookies.json upload \
  --title "标题" \
  --tid 122 \
  --copyright 2 \
  --source "https://youtube.com/watch?v=xxx" \
  --tag "标签1,标签2" \
  --desc "简介" \
  video.mp4
```

## 常见分区

| TID | 名称 |
|-----|------|
| 122 | 科技 |
| 124 | 趣味科普人文 |
| 171 | 计算机技术 |
| 174 | 生活 |
| 4 | 游戏 |
| 181 | 影视 |

## 上传时间参考

1.2GB 视频上传约 45-50 秒（~28 MB/s）。
