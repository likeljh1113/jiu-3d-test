#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.2 검증 C — 좁은 가로 폰(900×432 · 840×360) 초슬림 미니 상태창 2인 잘림 0px · 전장 가림 면적 실측 · 어필 배너 겹침 0 (#57390)"""
import functools, http.server, socketserver, threading, os, json, time
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_2'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


httpd = TS(('127.0.0.1', 8738), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:360]) if detail is not None else ''), flush=True)


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    for (vw, vh, tag) in [(900, 432, '900x432'), (840, 360, '840x360')]:
        ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=1)
        page = ctx.new_page()
        page.set_default_timeout(60000)
        pe = []
        page.on('pageerror', lambda e: pe.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: pe.append('console:' + m.text[:240]) if m.type == 'error' else None)
        page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v562c')")
        page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
        for _ in range(35):
            page.wait_for_timeout(100)
            if page.evaluate("window.__JIU3D__.trailerInfo().open"): break
        page.click('#trailerSkip'); page.wait_for_timeout(350)
        page.wait_for_timeout(800)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn(true);})()")
        page.wait_for_timeout(300)
        page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){};})()")
        # 2인 편성 (리더 + 가렌트)
        g = page.evaluate("window.__JIU3D__.debugUnlockGarent()")
        page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", [g['id']])
        ok2 = False
        for _ in range(50):
            page.wait_for_timeout(250)
            w = page.evaluate("window.__JIU3D__.v562().weapons")
            if len(w) == 2 and any(x['key'] == 'garent' and x['count'] == 1 for x in w):
                ok2 = True; break
        page.wait_for_timeout(600)
        v = page.evaluate("window.__JIU3D__.v562()")
        h = v['hud']
        extra = page.evaluate("""(()=>{ const ms=document.getElementById('miniStatus'), mc=document.getElementById('miniStatusComp');
          const stat=document.getElementById('msStatLine');
          const inView = el => { const r = el.getBoundingClientRect(); return r.top >= 0 && r.left >= 0 && r.bottom <= innerHeight + 0.5 && r.right <= innerWidth + 0.5; };
          return { miniInView: inView(ms), compInView: mc && !mc.hidden ? inView(mc) : null, statOverflow: stat ? stat.scrollWidth - stat.clientWidth : null,
            compVisible: !!(mc && !mc.hidden && mc.getBoundingClientRect().width > 50), chipH: +document.getElementById('hudChip').getBoundingClientRect().height.toFixed(1), chipW: +document.getElementById('hudChip').getBoundingClientRect().width.toFixed(1),
            hudPlate: document.querySelectorAll('.hud-plate').length, statIcons: document.querySelectorAll('#msStatLine .jiu-si').length, statText: stat ? stat.textContent.replace(/\\s+/g,' ').trim() : null,
            menuIcons6: document.querySelectorAll('.tr-icons .menu-ic.m6').length }; })()""")
        hh, mm = h['mini'], h['comp']
        side_by_side = mm is not None and abs(mm['y'] - hh['y']) <= 1.0 and mm['x'] >= hh['r'] - 0.5 and mm['r'] <= vw and mm['x'] > hh['x'] + 50
        cond = (ok2 and mm is not None and hh['w'] <= 190.5 and hh['w'] <= vw * 0.22 + 0.6 and mm['w'] <= 190.5
                and side_by_side and h['miniBottomPct'] <= 34.0 and h['cutByDock'] is False
                and mm['b'] < h['dock']['y'] and extra['miniInView'] is True and extra['compInView'] is True and extra['compVisible'] is True
                and extra['statOverflow'] is not None and extra['statOverflow'] <= 0 and extra['statIcons'] == 4 and extra['hudPlate'] == 0
                and extra['menuIcons6'] == 6 and len(h['gridCols'].split()) == 4 and h['gridGap'] == '2px')
        chk(f'mini_2p_compact_{tag}', cond, {'mini': hh, 'comp': mm, 'sideBySide': side_by_side, 'bottomPct': h['miniBottomPct'], 'widthPct': h['miniWidthPct'], 'unionAreaPct': h['unionAreaPct'], 'dock': h['dock'], 'tr': h['tr'], 'extra': extra, 'grid': [h['gridCols'], h['gridGap']]})
        page.screenshot(path=f'{RAW}/24_responsive_{tag}.png')
        # 어필 배너 겹침
        ap = page.evaluate("window.__JIU3D__.debugItemAppeal()")
        page.wait_for_timeout(500)
        v2 = page.evaluate("window.__JIU3D__.v562()")
        h2 = v2['hud']
        ap_ok = bool(ap and ap.get('ok')) and h2['appeal'] is not None and h2['appeal']['w'] > 100 and h2['overlapAppeal'] is False and h2['appeal']['b'] <= h2['dock']['y'] + 0.5 and h2['appeal']['x'] >= 0 and h2['appeal']['r'] <= vw + 0.5 and h2['appeal']['y'] >= 0
        chk(f'appeal_no_overlap_{tag}', ap_ok, {'appeal': h2['appeal'], 'dock': h2['dock'], 'tr': h2['tr'], 'overlapAppeal': h2['overlapAppeal'], 'mini': h2['mini'], 'comp': h2['comp']})
        page.screenshot(path=f'{RAW}/25_appeal_{tag}.png')
        try:
            if page.evaluate("(()=>{const b=document.getElementById('apNo'); return !!(b && b.offsetParent);})()"):
                page.click('#apNo', timeout=5000)
        except Exception: pass
        page.wait_for_timeout(250)
        chk(f'tiny_err0_{tag}', v['errN'] == 0 and len(pe) == 0 and v['badge'] == '3D · v5.6.2', {'errN': v['errN'], 'errs': v['errs'], 'jsErrs': pe[:4]})
        ctx.close()
    b.close()

rep['elapsed_s'] = round(time.time() - t0, 1)
rep['passed'] = sum(1 for x in rep['checks'].values() if x)
rep['total'] = len(rep['checks'])
with open(f'{OUT}/v5_6_2_verify_c.json', 'w', encoding='utf-8') as f:
    json.dump(rep, f, ensure_ascii=False, indent=1)
print('RESULT', rep['passed'], '/', rep['total'], 'elapsed', rep['elapsed_s'], 'FAILS:', [k for k, x in rep['checks'].items() if not x])
