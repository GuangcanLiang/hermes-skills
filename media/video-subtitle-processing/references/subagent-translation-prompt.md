# SubAgent 翻译任务模板

当你需要并行翻译字幕时，用 `delegate_task` 发送以下内容给每个子 Agent：

## 任务 Goal

```
翻译字幕文件 <batch_N.txt> 中的英文字幕为中文。

要求：
- 每行是一个独立的英文字幕文本
- 逐行翻译，保持每一行的顺序不变
- 输出到 <batch_N_zh.txt>
- 技术术语要准确：专有名词保留英文
- 翻译要自然流畅，符合中文表达习惯
```

## 任务 Context

```
这是B站视频字幕翻译任务。每个英文字幕行独立，需要翻译成中文。

目录: <path/to/trans_batches/>
```

## 批次拆分逻辑

```python
total = 1604  # 总条目数
batch_size = total // 4  # 401

for i in range(4):
    start = i * batch_size
    end = (i + 1) * batch_size if i < 3 else total
    batch = lines[start:end]
```

## 翻译注意事项

1. 对话标记 `>>` 保留在译文中
2. 技术专有名词保留英文：C++、Bjarne Stroustrup、Bell Labs、AT&T、STL等
3. 口语语气词适当保留（"uh"→"呃", "um"→"嗯"）
4. 每条译文独立成行，不要合并或拆分
5. 保持与原文行数一致

## 合并翻译

翻译完成后，用 `merge_bilingual_srt.py` 脚本合并：
```bash
python3 scripts/merge_bilingual_srt.py input.en.srt batch_1_zh.txt batch_2_zh.txt batch_3_zh.txt batch_4_zh.txt output_bilingual.srt
```
