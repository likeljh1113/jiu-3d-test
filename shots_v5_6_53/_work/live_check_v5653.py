#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.53 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_53/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox', '--autoplay-policy=no-user-gesture-required']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']
def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))
def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:120]
sha16 = lambda b: hashlib.sha256(b).hexdigest()[:16] if b else None
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
st, body = 0, b''
for i in range(45):
    st, body = http(LIVE + 'index.html')
    if st == 200 and sha16(body) == lsha: break
    time.sleep(6)
html = body.decode('utf-8', 'ignore') if st == 200 else ''
st_e, b_e = http(LIVE + 'assets/env_alive_module_v1.js')
ev_env = b_e.decode('utf-8', 'ignore')
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha, 'waited': i})
chk('title/badge v5.6.53 · ?v=5653 · 구버전/구마스크 잔존 0', ('· v5.6.53 · 태초의 섬</title>' in html and '3D · v5.6.53' in html and '?v=5652' not in html and html.count('?v=5653') >= 80 and 'bridge_env_v3' not in html and '성서의 찬가' not in html and 'sea_sanctuary_aura_v3' not in html and 'bridge_env_v4.png?v=5653' in (ev_env or '')), {'v5653': html.count('?v=5653')})
assets = ['assets/icons/icon_sea_hymn.webp', 'assets/icons/icon_spirit_summon.webp', 'assets/icons/icon_spirit_fire.webp', 'assets/icons/icon_spirit_lightning.webp', 'assets/icons/icon_spirit_frost.webp', 'assets/icons/icon_spirit_holy.webp', 'assets/icons/icon_spirit_dark.webp',
          'assets/vfx/sea_sanctuary_aura_v5.webp', 'assets/sfx/bridge_ocean_loop.wav', 'assets/sfx/bridge_chains_accent.wav', 'assets/env_alive/bridge_env_v4.png',
          'assets/maps/bridge_v2/shade_occl_mask.png', 'assets/maps/bridge_v2/mask_meta.json', 'assets/env_alive_module_v1.js', 'assets/story_v5638/rumor_wheel_lines_v5652.json']
miss = []
for pth in assets:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    if not (st2 == 200 and sha16(b2) == lh): miss.append((pth, st2))
chk('live 자산 %d종 HTTP 200 + 로컬 sha 일치' % len(assets), len(miss) == 0, {'missing': miss[:8], 'total': len(assets)})
with sync_playwright() as pw:
    br = pw.chromium.launch(args=GL)
    ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev = lambda js: pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('v5653live')"); pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    except Exception: pass
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(1500)
    for _ in range(6):
        try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        pg.wait_for_timeout(300)
    try: ev("(()=>{const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    except Exception: pass
    pg.wait_for_timeout(800)
    info = ev("window.__JIU3D__.v5653.info()")
    chk('live 부팅 v5.6.53 (ver/title/badge)', info.get('ver') == 'v5.6.53' and 'v5.6.53' in (pg.title() or '') and 'v5.6.53' in (ev("(document.querySelector('.hud-badge')||{}).textContent") or ''), {'ver': info.get('ver'), 'title': pg.title()})
    chk('live 레벨 계단 (MAP_MIN_LV bridge15·catacomb15 · 섬/대교/지하묘지 존)', info.get('minLv', {}).get('bridge') == 15 and info.get('minLv', {}).get('catacomb') == 15 and info.get('minLv', {}).get('highway') == 10 and len(info.get('levels', {}).get('bridge', [])) == 5, {'minLv': info.get('minLv'), 'bridgeZones': [(z['id'], z['lvMin'], z['lvMax']) for z in info.get('levels', {}).get('bridge', [])], 'catacombZones': [(z['id'], z['lvMin'], z['lvMax']) for z in info.get('levels', {}).get('catacomb', [])]})
    cfg = ev("(()=>{const C=window.JIU_V5646_CONFIG||{}; return {plane:C.AURA_PLANE_SIDE_M, r:C.AURA_RADIUS_M, inner:C.AURA_INNER_M, focus:C.AURA_FOCUS_SCALE, art:C.EL_AURA_ART};})()")
    chk('live 세아 장판 v5 상수/텍스처', cfg.get('plane') == 9.3958 and cfg.get('r') == 4 and cfg.get('inner') == 2 and cfg.get('focus') == 0.5 and 'sea_sanctuary_aura_v5.webp?v=5653' in (cfg.get('art') or ''), cfg)
    # bridge live
    ev("window.__JIU3D__.v5651.gfx.set('standard')"); pg.wait_for_timeout(400)
    ev("window.__JIU3D__.debugSetLevel(25)"); ev("window.__JIU3D__.debugNoSpawn(true)"); ev("window.__JIU3D__.debugSwitchMap('bridge')"); pg.wait_for_timeout(8000)
    bi = ev("window.__JIU3D__.v5653.info()")
    bg = ev("window.__JIU3D__.bgInfo()")
    mk = ev("window.__JIU3D__.maskInfo()")
    chk('live 대교 SPAN 22 · 마스크 loaded+bridge · X-ray shade loaded', bi.get('bridgeSpan') == 22 and bg.get('span') == 22 and mk.get('mapKey') == 'bridge' and mk.get('loaded') and mk.get('info', {}).get('shadeLoaded') if False else (bi.get('bridgeSpan') == 22 and bg.get('span') == 22 and mk.get('mapKey') == 'bridge' and mk.get('loaded') and mk.get('shadeLoaded')), {'span': bi.get('bridgeSpan'), 'bgW': bg.get('bgW'), 'scaleX': bg.get('scaleX'), 'mask': mk.get('state'), 'shadeLoaded': mk.get('shadeLoaded'), 'walkFrac': mk.get('info', {}).get('walkFrac')})
    chk('live 등대지기 Lv.25 문지기 배치(Lv.25 개방) · 심연의 첨탑 Lv.35+ 봉인', (bi.get('boss') or {}).get('lv') == 25 and (bi.get('boss') or {}).get('sealed') is False and abs((bi.get('boss') or {}).get('z', 0) - 22.9) < 2.5 and (bi.get('tower') or {}).get('keyName') == '심연의 봉인 열쇠' and (bi.get('tower') or {}).get('floor1') == 'Lv.35+' and (bi.get('tower') or {}).get('towerLocked') is True, {'boss': bi.get('boss'), 'tower': bi.get('tower')})
    ev("window.__JIU3D__.v5653.teleportUV(0.5, 0.47)"); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(OUT, 'v5653_live_bridge_1280.png'))
    ev("window.__JIU3D__.debugNoSpawn(false)"); ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(12000)
    w = ev("""(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); const n=A.navInfo(); let badU=0, nU=0; for(const u of (n.units||[])){ nU++; try{ if(A.maskAt(u.x,u.z).value===0) badU++; }catch(e){} } const sp=A.spawnerInfo(); return {guard:i.bridgeGuard, badU:nU?badU:0, nU, slots:N=sp.slots.length, slotsBad:sp.slots.filter(s=>s.mask===0).length, amb:i.ambience};})()""".replace('slots:N=sp.slots.length', 'slotsN:sp.slots.length'))
    ev("window.__JIU3D__.setAuto(false)")
    chk('live 대교 12초 AUTO — walk=0 0 · 스폰 슬롯 walk 0 · 가드 스윕 · 앰비언스 로드', (w.get('badU') == 0) and (w.get('slotsBad') == 0) and (w.get('guard') or {}).get('sweeps', 0) > 10 and (w.get('amb') or {}).get('loaded') is True and (w.get('amb') or {}).get('mapOn') is True, w)
    # wheels live
    ev("window.__JIU3D__.debugSwitchMap('island')"); pg.wait_for_timeout(4000)
    ev("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(800)
    gw = ev("""(()=>{const g=document.getElementById('gearWheel'); const ring=g.querySelector('.gw-ring'); const rr=ring.getBoundingClientRect(); return {ringW:Math.round(rr.width)};})()""")
    ev("(()=>{window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'})); const b=document.querySelector('#gearWheel .gw-close'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(400)
    ev("(()=>{const b=document.getElementById('btnPot'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(900)
    pw_ = ev("""(()=>{const d=document.getElementById('potionWheel'); const wrap=d.querySelector('.jw-ringwrap'); const nodes=[...d.querySelectorAll('.jw-node')]; const wr=wrap.getBoundingClientRect(); const cx=wr.x+wr.width/2, cy=wr.y+wr.height/2; const rad=nodes.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); const on=d.querySelector('.pw-on'); return {wrapW:Math.round(wr.width), maxR:Math.max(...rad), nodes:nodes.length, pwOn: on?{w:getComputedStyle(on).width, bg:getComputedStyle(on).backgroundColor}:null};})()""")
    ev("(()=>{const b=document.getElementById('btnPot'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(400)
    ev("(()=>{const b=document.getElementById('btnRumor'); if(b) b.click(); return 1;})()"); pg.wait_for_timeout(1600)
    rw = ev("""(()=>{const d=document.getElementById('rumorWheel'); const wrap=d.querySelector('.jw-ringwrap'); const nodes=[...d.querySelectorAll('.jw-node')]; const wr=wrap.getBoundingClientRect(); const cx=wr.x+wr.width/2, cy=wr.y+wr.height/2; const rad=nodes.map(e=>{const r=e.getBoundingClientRect(); return Math.round(Math.hypot(r.x+r.width/2-cx, r.y+r.height/2-cy));}); return {wrapW:Math.round(wr.width), maxR:Math.max(...rad), nodes:nodes.length, hint:(d.querySelector('.jw-hint')||{}).textContent};})()""")
    chk('live 3대 휠 통일 (박스/R 동일 · 여정 10 · 물약 무테)', gw.get('ringW') == pw_.get('wrapW') == rw.get('wrapW') and pw_.get('maxR') == rw.get('maxR') and rw.get('nodes') == 10 and pw_.get('pwOn', {}).get('w') == '8px', {'gear': gw, 'potion': pw_, 'rumor': rw})
    chk('live 콘솔 0 · 404 0 · __errors 0', len(errs) == 0 and len(bad) == 0 and ev("(window.__errors||[]).length") == 0, {'errs': errs[:5], 'bad': bad[:5], 'errors': ev("window.__errors||[]")})
    br.close()
res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(OUT + '/live_check_v5653.json', 'w'), ensure_ascii=False, indent=1)
print('LIVE CHECK %d/%d PASS' % (res['pass'], res['total']))
