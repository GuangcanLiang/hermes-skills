# Patch Application

## Git patch (preferred)

```bash
cd ~/.hermes/hermes-agent
git apply ~/.hermes/skills/mlops/edge-tts-auto-lang/references/edge-tts-tts_tool.py.patch
```

## Fallback (when git apply fails due to line offset)

```bash
cd ~/.hermes/hermes-agent
patch -p1 < ~/.hermes/skills/mlops/edge-tts-auto-lang/references/edge-tts-tts_tool.py.patch
```

## Verify

```bash
cd ~/.hermes/hermes-agent && source venv/bin/activate

# Check Chinese auto-detection
python3 -c "
from tools.tts_tool import _generate_edge_tts
import asyncio
async def t():
    await _generate_edge_tts('你好測試', '/tmp/verify_zh.mp3', {'edge': {}})
    print('Chinese: OK')
asyncio.run(t())
"

# Check English fallback
python3 -c "
from tools.tts_tool import text_to_speech_tool
import json
r = json.loads(text_to_speech_tool('Hello test'))
print('English:', r['success'], r.get('provider'))
"

# Check fallback chain (simulate edge failure)
python3 -c "
import os; os.environ['OPENAI_API_KEY'] = '<set via hermes config>'
from tools import tts_tool
import json, asyncio

async def broken_edge(text, path, cfg):
    raise RuntimeError('simulated failure')
tts_tool._generate_edge_tts = broken_edge

r = json.loads(tts_tool.text_to_speech_tool('fallback test'))
print('Fallback:', r['success'], r.get('provider'))
# Should show: Fallback: True openai
"
```

## Rollback

```bash
cd ~/.hermes/hermes-agent
git checkout tools/tts_tool.py
```
