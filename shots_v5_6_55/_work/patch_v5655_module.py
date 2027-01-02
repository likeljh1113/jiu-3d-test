#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.55 모듈 드롭인 — v5655Module 삽입 + v5655Tick 호출부."""
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
IDX = ROOT + '/index.html'
MOD = ROOT + '/shots_v5_6_55/_work/v5655_module.js'
s = open(IDX, encoding='utf-8').read()
mod = open(MOD, encoding='utf-8').read().strip()

anchor = "})();\n\n\nboot();\n})();\n</script>"
assert s.count(anchor) == 1, s.count(anchor)
s = s.replace(anchor, "})();\n\n" + mod + "\n\nboot();\n})();\n</script>")

old_call = "  try { if (typeof window.v5653Tick === 'function') window.v5653Tick(rawDt, t); } catch (e53) { v56Err('v5653', e53); }   /* v5.6.53: 대교 보행 가드 · 문지기 봉인 · 꽃잎 VFX/부활 yLift · 앰비언스 · 각인 정령 아이콘 */\n"
assert s.count(old_call) == 1, s.count(old_call)
new_call = old_call + "  try { if (typeof window.v5655Tick === 'function') window.v5655Tick(rawDt, t); } catch (e55) { v56Err('v5655', e55); }   /* v5.6.55: ① 새 태초의 섬 v2 — 수변 3인방 말풍선 · env_alive 추적 */\n"
s = s.replace(old_call, new_call)
open(IDX, 'w', encoding='utf-8').write(s)
print('v5.6.55 module inserted — index.html len', len(s))
