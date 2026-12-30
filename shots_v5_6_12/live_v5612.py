#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.12 라이브 검증 — HTTP 200 · 배지 3D · v5.6.12 · 탭 ①|1.5 관문길|②|③ · 안전구역 · wind/UV 0 · 도감 드랍률/마일스톤
  · error 0 · 404 0 · 이모지 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib, re
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_12'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

# 1. HTTP — main/gh-pages 배포 반영 대기
live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.12' in html and '《JIU ONLINE》 3D · v5.6.12 · 태초의 섬' in html and 'const TOWN_SAFE_ZONES' in html
                and "ver: '5612c'" in html and 'safeZoneEjectEnemy' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5612_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 2. 자산 라이브 일치 (핵심 패치 파일 sha == 로컬)
asset_files = {
    'assets/island_v5_6_10/walkable_mask.png?v=5612c': 'assets/island_v5_6_10/walkable_mask.png',
    'assets/jiu3d_codex_synth_core.js': 'assets/jiu3d_codex_synth_core.js',
    'assets/codex_ui_core.js': 'assets/codex_ui_core.js',
    'assets/codex_ui_style.css': 'assets/codex_ui_style.css',
}
ast = {}; assets_ok = True
for k, lp in asset_files.items():
    try:
        st, bb = get(URL + k)
        same = hashlib.sha256(bb).hexdigest() == hashlib.sha256(open(f'{ROOT}/{lp}', 'rb').read()).hexdigest()
        ast[k] = {'status': st, 'bytes': len(bb), 'same_local': same}
        if st != 200 or not same: assets_ok = False
    except Exception as e:
        ast[k] = {'err': str(e)[:120]}; assets_ok = False
rep['assets'] = ast; rep['assets_ok'] = assets_ok
print('assets_ok', assets_ok, ast, flush=True)

checks = {}
def ck(name, cond, detail=None):
    checks[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)

errs = []; bad = []
if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(120000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v5612live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        page.wait_for_timeout(900)
        try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        for _ in range(40):
            st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, od:!!A.state.openingDone};})()")
            if st.get('open'): page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
            if st.get('od'): break
            page.wait_for_timeout(150)
        page.wait_for_timeout(800)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugGrant({grade:'rare'}); return 1;})()")
        page.wait_for_timeout(900)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn&&A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.48,0.78); return 1;})()")
        page.wait_for_timeout(1600)
        meta = page.evaluate("""(()=>{const A=window.__JIU3D__; const r=(id)=>{const el=document.getElementById(id); if(!el) return null; const b=el.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),b:+b.bottom.toFixed(1)};};
          const ai=A.aliveInfo(); const wind=A.windProbe(); const sz=A.safeZoneInfo(); const aud=A.spawnSlotAudit();
          const rates={}; ['common','variant','elite','midboss','boss'].forEach(g=>{ const t=window.Jiu3dCodexSynth.codex.tokenList().find(x=>x.grade===g); rates[g]= t? A.debugCodexDropRate(t.monsterId).dropPct : null; });
          const emoji=(document.body.innerText.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{26FF}\\u{2700}-\\u{27BF}\\u{FE0F}]/gu)||[]);
          const L=document.getElementById('miniStatus'), C=document.getElementById('miniStatusComp');
          const exp=L? L.querySelector('.ms-track.exp'):null; const ev=exp? exp.querySelector('.ms-val'):null; const ic=L? L.querySelector('.ms-statline .jiu-si'):null;
          return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim()),
            leader:sz.leader, safeEjects:sz.ejects, slots:{total:aud.total,inSafe:aud.inSafe}, uvWarp:ai.uvWarp, shaderNoWarp:ai.shaderNoWarp, wind:ai.wind, windProbe: wind? wind.nonEmpty : null,
            rates:rates, keys:Object.keys(localStorage).sort(), emoji:emoji.slice(0,8), emojiCount:emoji.length, mini:{leader:r('miniStatus'), comp:r('miniStatusComp'), icon: ic? +ic.getBoundingClientRect().width.toFixed(1):null, expFont: ev? getComputedStyle(ev).fontSize:null, expTrack: exp? +exp.getBoundingClientRect().height.toFixed(1):null},
            hasSafeApi: !!A.safeZoneInfo, boot: A.state&&A.state.booting==null?true:true};})()""")
        rep['meta'] = meta
        ck('L01 배지 v5.6.12 — title/badge/sheet-kicker', 'v5.6.12' in meta['title'] and meta['badge'].strip() == '3D · v5.6.12', {'badge': meta['badge'], 'title': meta['title']})
        ck('L02 상단 탭 ① 태초의 섬 | 1.5 관문길 | ② 잿빛 지하묘지 | ③ 백은 성채', meta['tabs'] == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], meta['tabs'])
        ck('L03 ① 태초 마을 안전구역 — 리더 taecho_town · 스폰 inSafe 0', meta['leader'] and meta['leader']['zone'] == 'taecho_town' and meta['slots']['inSafe'] == 0 and meta['slots']['total'] > 0, {'leader': meta['leader'], 'slots': meta['slots']})
        ck('L04 alive UV 왜곡 0 + 바람 오버레이 파티클', meta['uvWarp'] == 0 and meta['shaderNoWarp'] is True and (meta['wind'] or {}).get('overlay') and (meta['windProbe'] or 0) > 20, {'uvWarp': meta['uvWarp'], 'wind': meta['wind'], 'probe': meta['windProbe']})
        ck('L05 도감 하드코어 드랍률 1.5/1/0.8/5/15 + 4단계', meta['rates'] == {'common': 1.5, 'variant': 1, 'elite': 0.8, 'midboss': 5, 'boss': 15}, meta['rates'])
        ck('L06 미니 상태창 좌상단 + 동료 세로 1열 + 아이콘 16px + EXP 13px 바', meta['mini']['leader'] and meta['mini']['leader']['x'] <= 14 and meta['mini']['leader']['y'] <= 44 and meta['mini']['comp'] and abs(meta['mini']['comp']['x'] - meta['mini']['leader']['x']) <= 1.5 and abs(meta['mini']['comp']['y'] - (meta['mini']['leader']['b'] + 4)) <= 2.5 and meta['mini']['icon'] == 16 and meta['mini']['expTrack'] >= 12, meta['mini'])
        ck('L07 새 localStorage 키 0 (기존 3키 부분집합)', all(k in ('jiu3d_v5_codex_synth', 'jiu3d_v5_command', 'jiu3d_v5_save') for k in meta['keys']), meta['keys'])
        ck('L08 이모지 0', meta['emojiCount'] == 0, meta['emoji'])
        try: page.screenshot(path=f'{OUT}/live_v5612_island.png')
        except Exception as e: rep['shot_err'] = str(e)[:120]
        ck('L09 페이지 오류 0', len(errs) == 0, errs[:4])
        ck('L10 404 0', len(bad) == 0, bad[:4])
        b.close()

rep['checks'] = checks
fails = [k for k, v in checks.items() if not v['ok']]
LIVEPASS = bool(live_ok and assets_ok and not fails)
rep['LIVEPASS'] = LIVEPASS
rep['summary'] = {'pass': len(checks) - len(fails), 'total': len(checks), 'failed': fails}
json.dump(rep, open(f'{OUT}/live_v5612_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nLIVEPASS', LIVEPASS, rep['summary'])
