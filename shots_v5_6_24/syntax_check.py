#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문법 검사 — index.html 인라인 IIFE 스크립트를 뽑아 Chromium 에서 파싱 에러 확인"""
import os, re, sys
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_24/_syntax.html'
s = open(f'{ROOT}/index.html', encoding='utf-8').read()
m = re.search(r'<script>\n\(\(\) => \{.*\n\}\)\(\);\n</script>', s, re.S)
if not m:
    print('inline script not found'); sys.exit(1)
js = m.group(0)[len('<script>\n'):-len('\n</script>')]
head = ('<html><head><script>window.__e=[];window.addEventListener("error",function(e){window.__e.push(e.message+" @"+e.lineno+":"+e.colno);});</script></head>'
        '<body><script>' + js + '</script></body></html>')
open(OUT, 'w', encoding='utf-8').write(head)
lines = head.split('\n')
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox'])
    pg = b.new_page()
    pg.goto('file://' + OUT)
    pg.wait_for_timeout(400)
    all_e = pg.evaluate('window.__e')
    errs = [e for e in all_e if 'SyntaxError' in e or 'Unexpected token' in e or 'Invalid or unexpected' in e or 'missing ) after' in e]
    print('runtime (non-syntax, expected without DOM):', [e for e in all_e if e not in errs][:3])
    print('parse errors:', errs[:12])
    for e in errs[:6]:
        m2 = re.search(r'@(\d+):(\d+)', e)
        if m2:
            ln = int(m2.group(1))
            for i in range(max(1, ln - 1), min(len(lines), ln + 1) + 1):
                print(i, lines[i - 1][:240])
    b.close()
    sys.exit(0 if len(errs) == 0 else 2)
