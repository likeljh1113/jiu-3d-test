#!/usr/bin/env python3
import sys, os
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
with sync_playwright() as p:
    httpd = start_server(8963, ROOT)
    b = p.chromium.launch(headless=True, args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox'])
    pg = b.new_page()
    def onerr(e):
        print('PAGEERR', str(e)[:300])
        try: print('STACK', (e.stack or '')[:800])
        except Exception as ex: print('nostack', ex)
    pg.on('pageerror', onerr)
    pg.on('console', lambda m: print('CONSOLE', m.type, m.text[:300], (m.location or {})) if m.type in ('error','warning') else None)
    pg.goto(f'http://127.0.0.1:8963/index.html', wait_until='domcontentloaded')
    pg.wait_for_timeout(6000)
    # inspect inline scripts parse via Function
    r = pg.evaluate("""()=>{ const out=[]; document.querySelectorAll('script:not([src])').forEach((s,i)=>{ try{ new Function(s.textContent); }catch(e){ out.push({i, len:s.textContent.length, err:String(e), head:s.textContent.slice(0,80), tail:s.textContent.slice(-80)}); } }); return out; }""")
    print('INLINE_PARSE', r)
    r2 = pg.evaluate("""()=>{ const out=[]; document.querySelectorAll('script[src]').forEach((s)=>{ out.push(s.getAttribute('src')); }); return out.filter(x=>x.includes('5640')||x.includes('auto_ai')); }""")
    print('SRC', r2)
    b.close(); httpd.shutdown()
