#!/usr/bin/env python3
import os, re
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = '/workspace/.tmp_v551/syntax_check.html'
s = open(f'{ROOT}/index.html', encoding='utf-8').read()
m = re.search(r'<script>\n\(\(\) => \{.*\n\}\)\(\);\n</script>', s, re.S)
js = m.group(0)[len('<script>\n'):-len('\n</script>')]
head = ('<html><head><script>window.__e=[];window.addEventListener("error",function(e){window.__e.push(e.message+" @"+e.lineno+":"+e.colno);});</script></head>'
        '<body><script>' + js + '</script></body></html>')
open(OUT, 'w', encoding='utf-8').write('<html><body><script>window.__js = ' + __import__('json').dumps(js) + ';</script></body></html>')
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox'])
    pg = b.new_page()
    pg.goto('file://' + OUT)
    r = pg.evaluate("(() => { try { new Function(window.__js); return 'OK'; } catch (e) { return String(e && e.stack || e); } })()")
    print('syntax:', r)
    b.close()
