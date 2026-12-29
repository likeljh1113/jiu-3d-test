#!/usr/bin/env python3
import os, re
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = '/workspace/work/jiu-online-3d-v5-4-2/syntax_check.html'
s = open(f'{ROOT}/index.html', encoding='utf-8').read()
m = re.search(r'<script>\n\(\(\) => \{.*\n\}\)\(\);\n</script>', s, re.S)
js = m.group(0)[len('<script>\n'):-len('\n</script>')]
head = ('<html><head><script>window.__e=[];window.addEventListener("error",function(e){window.__e.push(e.message+" @"+e.lineno+":"+e.colno);});</script></head>'
        '<body><script>' + js + '</script></body></html>')
open(OUT, 'w', encoding='utf-8').write(head)
lines = head.split('\n')
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox'])
    pg = b.new_page()
    pg.goto('file://' + OUT)
    pg.wait_for_timeout(800)
    errs = pg.evaluate('window.__e')
    print('syntax errors:', errs)
    for e in errs:
        m2 = re.search(r'@(\d+):(\d+)', e)
        if m2:
            ln = int(m2.group(1))
            for i in range(max(1, ln - 2), min(len(lines), ln + 2) + 1):
                print(i, lines[i - 1][:240])
    b.close()
