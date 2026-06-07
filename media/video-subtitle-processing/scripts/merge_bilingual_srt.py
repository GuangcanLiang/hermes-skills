#!/usr/bin/env python3
"""
Merge translated Chinese subtitles into bilingual SRT format.
Usage: python3 merge_bilingual_srt.py <english.srt> <zh_batch1.txt> [zh_batch2.txt ...] <output.srt>

Batch files contain one line of Chinese translation per line, matching the English SRT lines.
"""
import re
import sys

def parse_srt(path):
    with open(path) as f:
        content = f.read()
    entries = re.split(r'\n\n+', content.strip())
    result = []
    for entry in entries:
        parts = entry.strip().split('\n')
        if len(parts) >= 3:
            result.append({
                'idx': parts[0].strip(),
                'timecode': parts[1].strip(),
                'text': '\n'.join(parts[2:]).strip()
            })
    return result

def load_zh_lines(batch_files):
    lines = {}
    line_no = 1
    for bf in batch_files:
        with open(bf) as f:
            for l in f:
                l = l.strip()
                if l:
                    lines[line_no] = l
                line_no += 1
    return lines

def main():
    if len(sys.argv) < 4:
        print("Usage: python3 merge_bilingual_srt.py <en.srt> <zh_batch1.txt> [zh_batchN.txt...] <output.srt>")
        sys.exit(1)
    
    en_srt = sys.argv[1]
    output = sys.argv[-1]
    batch_files = sys.argv[2:-1]
    
    entries = parse_srt(en_srt)
    zh_lines = load_zh_lines(batch_files)
    
    missing = 0
    output_lines = []
    for i, entry in enumerate(entries):
        num = i + 1
        zh = zh_lines.get(num, '')
        if not zh:
            missing += 1
        output_lines.append(str(num))
        output_lines.append(entry['timecode'])
        output_lines.append(entry['text'])
        if zh:
            output_lines.append(zh)
        output_lines.append('')
    
    with open(output, 'w') as f:
        f.write('\n'.join(output_lines))
    
    entries_check = re.split(r'\n\n+', ''.join(output_lines).strip())
    print(f"Total entries: {len(entries)}")
    print(f"Chinese translations: {len(entries) - missing}")
    print(f"Missing: {missing}")
    print(f"Output: {output}")

if __name__ == '__main__':
    main()
