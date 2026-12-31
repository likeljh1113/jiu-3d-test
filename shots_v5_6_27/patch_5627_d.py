#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.27 패치 D — v5627Css 블록을 body 안 마지막 <style>(v5625Css) 뒤로 이동해 캐스케이드 최우선으로."""
from pathlib import Path
import sys

P = Path('/workspace/work/jiu-3d-test-ghpages/index.html')
s = P.read_text(encoding='utf-8')

a = s.find('<style id="v5627Css">')
b = s.find('</style>', a) + len('</style>')
if a < 0 or b < len('</style>'):
    print('FAIL locate v5627Css'); sys.exit(1)
block = s[a:b]
# 원래 자리에서 제거 (앞의 개행 정리)
s = s[:a] + s[b:]
anchor = ".v5625-listbar .rchip.schip.on{border-color:#ffd98a;background:linear-gradient(180deg,rgba(58,48,22,.92),rgba(24,19,8,.92));color:#ffe9a8}\n</style>"
if s.count(anchor) != 1:
    print('FAIL anchor v5625Css end', s.count(anchor)); sys.exit(1)
s = s.replace(anchor, anchor + '\n\n' + block)
P.write_text(s, encoding='utf-8')
print('MOVED v5627Css after v5625Css · len', len(block))
