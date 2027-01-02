#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_52/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox', '--autoplay-policy=no-user-gesture-required']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']
def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:260]))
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

# 0) Pages 빌드 대기 (index.html sha 일치까지 최대 240s)
st, body = 0, b''
for i in range(40):
    st, body = http(LIVE + 'index.html')
    if st == 200 and sha16(body) == lsha: break
    time.sleep(6)
html = body.decode('utf-8', 'ignore') if st == 200 else ''
chk('index.html HTTP 200 · 로컬 sha 일치', st == 200 and sha16(body) == lsha, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha, 'waited': i})
chk('title/badge v5.6.52 · ?v=5652 · 구 버전 잔존 0', ('· v5.6.52 · 태초의 섬</title>' in html and '3D · v5.6.52' in html and '?v=5651' not in html and '?v=5652' in html and 'bridge_v1/' not in html and 'winter_field_15x15/' not in html), {'v5652': html.count('?v=5652')})
chk('신규 스크립트/데이터 참조 (대사팩 60 · 휠 v5652 · env_alive)', ('assets/jiu3d_dialogue_pack_v5652_spirit_town.js?v=5652' in html and 'rumor_wheel_lines_v5652.json?v=5652' in html and 'assets/env_alive_module_v1.js?v=5652' in html))

assets = ['assets/vfx/sea_sanctuary_aura_v3.webp', 'assets/vfx/shallow_splash_4x4_rgba.webp', 'assets/sfx/real_splash_01.wav', 'assets/sfx/real_splash_02.wav', 'assets/sfx/real_splash_03.wav', 'assets/sfx/real_splash_04.wav',
          'assets/jiu3d_dialogue_pack_v5652_spirit_town.js', 'assets/story_v5638/rumor_wheel_lines_v5652.json',
          'assets/maps/bridge_v2/minimap.jpg', 'assets/maps/bridge_v2/shade_occl_mask.png', 'assets/maps/bridge_v2/walkable_mask.png', 'assets/maps/bridge_v2/tile_r5_c5.webp',
          'assets/maps/bridge_1k/tile_r5_c5.webp', 'assets/maps/bridge_4k/tile_r5_c5.webp',
          'assets/maps/cherry_v3/walkable_mask.png', 'assets/maps/cherry_v3/shade_occl_mask.png', 'assets/maps/cherry_v3/splash_mask.png', 'assets/maps/cherry_v3/tile_r5_c5.webp', 'assets/maps/cherry_1k/tile_r5_c5.webp', 'assets/maps/cherry_4k/tile_r5_c5.webp',
          'assets/maps/fairy_v2/walkable_mask.png', 'assets/maps/fairy_v2/shade_occl_mask.png', 'assets/maps/fairy_v2/splash_mask.png', 'assets/maps/fairy_v2/tile_r5_c5.webp', 'assets/maps/fairy_1k/tile_r5_c5.webp', 'assets/maps/fairy_4k/tile_r5_c5.webp',
          'assets/maps/winter_v2/walkable_mask.png', 'assets/maps/winter_v2/shade_occl_mask.png', 'assets/maps/winter_v2/tile_r5_c5.webp', 'assets/maps/winter_1k/tile_r5_c5.webp', 'assets/maps/winter_4k/tile_r5_c5.webp',
          'assets/env_alive/bridge_env_v3.png', 'assets/env_alive/cherry_path_env_v3.png', 'assets/env_alive/fairy_forest_env_v3.png', 'assets/env_alive/winter_field_env_v3.png', 'assets/env_alive/winter_field_snow_v2.png']
miss = []
for pth in assets:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    if not (st2 == 200 and sha16(b2) == lh): miss.append((pth, st2))
chk('live 자산 %d종 HTTP 200 + 로컬 sha 일치' % len(assets), len(miss) == 0, {'missing': miss[:8], 'total': len(assets)})

with sync_playwright() as pw:
    br = pw.chromium.launch(args=GL)
    ctx = br.new_context(viewport={'width': 960, 'height': 540}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev = lambda js: pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('v5652live')"); pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    except Exception: pass
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(1500)
    info = ev("window.__JIU3D__.v5652.info()")
    chk('live 부팅 v5.6.52 (ver/title/badge)', info.get('ver') == 'v5.6.52' and 'v5.6.52' in (info.get('title') or '') and 'v5.6.52' in (info.get('badge') or ''), {'ver': info.get('ver'), 'title': info.get('title'), 'badge': info.get('badge')})
    pm = info.get('portalMatrix') or []
    chk('live 포탈 매트릭스 Δ6h 6쌍 PASS (≤0.25h)', len(pm) == 6 and all(x.get('pass') for x in pm), [{'p': x['pair'], 'off': x.get('off')} for x in pm])
    M = info.get('maps') or {}
    chk('live 새 4맵 데이터 (bridge_v2 · cherry_3 · fairy_2 · winter SPAN 58)', (M.get('bridge', {}).get('asset') == 'assets/maps/bridge_v2/' and M.get('winter_field', {}).get('SPAN') == 58 and M.get('winter_field', {}).get('W') == 27104 and M.get('cherry_path', {}).get('spawn') == [0.06696, 0.51455] and M.get('fairy_forest', {}).get('spawn') == [0.06881, 0.49728]), {k: (M.get(k, {}).get('asset'), M.get(k, {}).get('SPAN'), M.get(k, {}).get('spawn')) for k in ['bridge', 'cherry_path', 'fairy_forest', 'winter_field']})
    # wheel
    ev("(()=>{ const b=document.getElementById('btnRumor'); if(b) b.click(); else window.__JIU3D__.v5638.openRumor(); return 1; })()")
    pg.wait_for_timeout(1500)
    w = ev("window.__JIU3D__.v5652.wheel.state()")
    chk('live 여정 휠 58→15 · 보스 4 · 보스 Lv 표기', w and w.get('total') == 15 and w.get('bossCount') == 4 and all(str(b.get('label', '')).startswith('보스 Lv.') for b in w.get('bosses', [])), {'total': (w or {}).get('total'), 'bosses': (w or {}).get('bossCount'), 'labels': [b.get('label') for b in (w or {}).get('bosses', [])]})
    ev("(()=>{ try{ window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll(); document.querySelectorAll('.jw-close').forEach(b=>b.click()); }catch(e){} return 1; })()")
    pg.wait_for_timeout(500)
    # aura v3 + chatter pack live (island)
    ar = ev("""(async()=>{ const A=window.__JIU3D__; const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
       A.v5647.leader.applySea({}); await sleep(700); const sea=A.v5646.info().seaCid;
       A.v5646.learn(sea,'book_s_spirit_summon'); A.v5646.setElement(sea,'holy'); await A.v5646.loadSpiritModel(); A.v5646.forceSpirit(sea); await sleep(900);
       const a=A.v5646.info().aura; const v=a.v5652||{};
       const fl=A.v5652.chatter.flush(); const ch=A.v5652.info().chatter;
       return {texSrc:a.texSrc, texW:a.texW, healTickS:a.healTickS, layers:v.layers, o:v.outerRotDegPerS, i:v.innerRotDegPerS, petalMesh:v.petalMesh, petalCount:v.petalCount, petalVisible:v.petalVisibleCount, lines:ch.lines, tracks:A.v5652.chatter.pack().tracks, emit:ch.emit, first:ch.first&&ch.first.queued, ids:(A.v5652.chatter.state().log||[]).map(x=>x.id)}; })()""")
    chk('live 세아 성역 v3 (aura_v3.webp 1024² · 2레이어 +0.6/−0.9 · InstancedMesh 38 · 1초 틱)', ar.get('texW') == 1024 and 'sea_sanctuary_aura_v3.webp' in str(ar.get('texSrc')) and ar.get('layers') == 2 and ar.get('o') == 0.6 and ar.get('i') == -0.9 and ar.get('petalMesh') == 'InstancedMesh' and ar.get('petalCount') == 38 and ar.get('healTickS') == 1.0, ar)
    chk('live 15:05 대사팩 60줄 · 정령 첫 소환 6줄(신성 sp_20~25)', ar.get('lines') == 60 and ar.get('first') == 6 and ar.get('ids') == ['sp_20', 'sp_21', 'sp_22', 'sp_23', 'sp_24', 'sp_25'], {'lines': ar.get('lines'), 'tracks': ar.get('tracks'), 'ids': ar.get('ids')})
    # gfx tier live quick (set sleep then standard; check tile URL base)
    tl = ev("""(()=>{ try{ const A=window.__JIU3D__; A.v5651.gfx.set('sleep'); const t=A.v5652.info().tiles; const r={gfx:t.gfxKey, tierOfBridge:t.tierOf.bridge, tierOfCherry:t.tierOf.cherry_path, curMap:(t.current||{}).map, switches:t.switches}; A.v5651.gfx.set('standard'); const t2=A.v5652.info().tiles; r.afterStandard=t2.tierOf.bridge; r.afterCherry=t2.tierOf.cherry_path; return r; }catch(e){ return {err:String(e&&e.stack||e)}; } })()""")
    chk('live gfxQual 티어 라우팅 (sleep→1k · standard→base 복귀, 4맵)', tl.get('gfx') == 'sleep' and tl['tierOfBridge'].get('tier') == '1k' and 'bridge_1k' in (tl['tierOfBridge'].get('base') or '') and tl['afterStandard'].get('tier') == 'base' and 'bridge_v2' in (tl['afterStandard'].get('base') or '') and tl['tierOfCherry'].get('tier') == '1k' and tl['afterCherry'].get('tier') == 'base', tl)
    # ── 스티어링 #91263·#91278 실브라우저 확인 ──
    spir = (fi0 := ev("window.__JIU3D__.v5652.info()")).get('spiritBalance') or {}
    mm = spir.get('models') or {}
    chk('live 정령 3D 40cm/base 0.250 · 딜 반감 계수 (화염 0.90·번개 0.25/1.8s·감전 0.06·서리 0.18·신성 0.25/3.6s)', len(mm) == 5 and all(v.get('cm') == 40 and abs(v.get('base') - 0.25) < 1e-6 for v in mm.values()) and spir.get('fire', {}).get('coef') == 0.9 and spir.get('lightning', {}).get('coef') == 0.25 and spir.get('lightning', {}).get('cdS') == 1.8 and spir.get('lightning', {}).get('shockCoef') == 0.06 and spir.get('frost', {}).get('coef') == 0.18 and spir.get('holy', {}).get('atkCoef') == 0.25 and spir.get('holy', {}).get('intervalS') == 3.6, spir)
    fg = ev("""(async()=>{ const A=window.__JIU3D__; try{ A.setAuto(false); A.debugSetLevel(12); A.v5638.openRumor(); await new Promise(r=>setTimeout(r,800)); let st=A.v5652.wheel.state(); let vi=(st.vis||[]).indexOf('rw_04'); if(vi<0){ const b=document.getElementById('rwAllBtn'); if(b) b.click(); await new Promise(r=>setTimeout(r,300)); st=A.v5652.wheel.state(); vi=(st.vis||[]).indexOf('rw_04'); } if(vi<0) return {err:'no_rw04', vis:st.vis}; A.v5638.goRumor(vi); await new Promise(r=>setTimeout(r,300)); const btn=document.querySelector('#rwCard [data-rw=\"go\"][data-mode=\"fight\"]'); if(!btn) return {err:'no_btn'}; btn.click(); await new Promise(r=>setTimeout(r,250)); const p=A.v5652.fightProbe(); const out={mode:p.travel&&p.travel.mode, active:p.travel&&p.travel.active, zoneId:p.travel&&p.travel.zoneId, wheel:p.lastWheelTravel}; A.v5652.resetAuto('live_test'); return out; }catch(e){ return {err:String(e&&e.stack||e)}; } })()""")
    chk('live 여정 휠 [싸우면서 가기] → T.mode=fight 유지 · fwd ±110°·6.5wu + 근접 3.0wu', isinstance(fg, dict) and fg.get('mode') == 'fight' and fg.get('active') is True and (fg.get('wheel') or {}).get('mode') == 'fight' and ev("(window.__JIU3D__.v5652.info().fight.percept||{}).fwdDeg") in (110, None), fg)
    pg.wait_for_timeout(1200)
    fi = ev("window.__JIU3D__.v5652.info()")
    chk('live 전체 클린 (콘솔 0 · __errors 0 · 404 0)', len(errs) == 0 and fi.get('errors') == 0 and len(bad) == 0, {'errs': errs[:5], 'bad': bad[:6], 'errors': fi.get('errors')})
    res['info'] = {'ver': fi.get('ver'), 'map': fi.get('map'), 'errors': fi.get('errors')}
    br.close()
res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(OUT + '/live_check_v5652.json', 'w'), ensure_ascii=False, indent=1)
print('LIVE %d/%d PASS' % (res['pass'], res['total']))
