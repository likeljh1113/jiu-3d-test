#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.10 라이브 검증 — HTTP 200 · 배지 3D · v5.6.10 · 자산 200(① 20조각·③ 31조각·highway HQ 마스크·town_npcs·cathedral·potion_green)
 · ① 완전체 로드 · NPC 3종 · 2버튼 이동 모달 · 순간이동 ③ 백은의 성채 입장 · error 0 · 404 0 · emoji 0 · LIVEPASS"""
import os, json, time, urllib.request
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
URL = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_10'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

ISL = [f'assets/island_v5_6_10/tile_r{r}_c{c}.webp' for r in range(4) for c in range(5)] + [
    'assets/island_v5_6_10/walkable_mask.png', 'assets/island_v5_6_10/shade_occl_mask.png', 'assets/island_v5_6_10/alive_mask.png',
    'assets/island_v5_6_10/water_flow_mask.png', 'assets/island_v5_6_10/island_complete_alive_base.webp',
    'assets/island_v5_6_10/minimap_island_complete.jpg', 'assets/island_v5_6_10/mask_v5610c_meta.json']
CIT = [f'assets/maps/silver_citadel/tile_r{r}_c{c}.webp' for r in range(5) for c in range(5)] + [
    f'assets/maps/silver_citadel/tile_boss_r{r}_c{c}.webp' for r in range(2) for c in range(3)] + [
    'assets/maps/silver_citadel/walkable_mask.png', 'assets/maps/silver_citadel/shade_occl_mask.png', 'assets/maps/silver_citadel/alive_mask.png',
    'assets/maps/silver_citadel/water_flow_mask.png', 'assets/maps/silver_citadel/citadel_alive_base.webp', 'assets/maps/silver_citadel/minimap_silver_citadel.jpg',
    'assets/maps/silver_citadel/portals.json', 'assets/maps/silver_citadel/mask_silver_citadel_meta.json']
HW = ['assets/maps/highway_v2/walkable_mask.png', 'assets/maps/highway_v2/shade_occl_mask.png', 'assets/maps/highway_v2/alive_mask.png',
      'assets/maps/highway_v2/water_flow_mask.png', 'assets/maps/highway_v2/highway_alive_base.webp', 'assets/maps/highway_v2/mask_highway_v2_meta.json']
MOD = ['assets/town_npcs_data.js', 'assets/town_npcs_logic.js', 'assets/cathedral_reveal_data.js', 'assets/cathedral_reveal_spec.js', 'assets/icons/potion_green.webp']
ALL = ISL + CIT + HW + MOD
rep = {'url': URL}; t0 = time.time()


def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


live_ok = False; status = None
for i in range(90):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        if status == 200 and ('3D · v5.6.10' in html and '《JIU ONLINE》 3D · v5.6.10 · 태초의 섬' in html and 'v5610ExtendApi' in html
                              and 'CITADEL_ZONES' in html and 'TOWN_NPCS_V5610' in html and 'CATHEDRAL_REVEAL_SPEC' in html and 'btnSummonAgain10' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5610_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

ast = {}; asum = {'island': [0, 0], 'citadel': [0, 0], 'highway': [0, 0], 'mod': [0, 0]}
try:
    for f in ALL:
        st, bb = get(URL + f)
        ast[f] = {'status': st, 'bytes': len(bb)}
        k = 'island' if f.startswith('assets/island') else ('citadel' if f.startswith('assets/maps/silver_citadel') else ('highway' if f.startswith('assets/maps/highway') else 'mod'))
        asum[k][1] += 1
        if st == 200 and len(bb) > 200: asum[k][0] += 1
except Exception as e:
    ast['err'] = str(e)[:160]
rep['assets_summary'] = asum; rep['assets'] = ast
assets_ok = ('err' not in ast) and all(x[0] == x[1] for x in asum.values())
rep['assets_ok'] = assets_ok
print('assets_ok', assets_ok, asum, flush=True)

checks = {}
def ck(name, cond, detail=None):
    checks[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:260])), flush=True)

if live_ok:
    errs = []; bad = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(120000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=150000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=240000)
        page.evaluate("window.__JIU3D__.enterGame('v5610live')"); page.wait_for_timeout(600)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=90000)
        page.wait_for_timeout(900)
        try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        page.wait_for_timeout(500)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
        page.wait_for_timeout(1500)
        ev0 = page.evaluate
        J = lambda js: ev0("(function(){try{ " + js + " }catch(e){ return {__err:String(e&&e.stack||e)}; }})()")

        a = J("""const A=window.__JIU3D__; const m=A.maskInfo(); const t=A.tileStreamInfo(); const n=A.v5610.townNpcs(); const ms=document.getElementById('miniStatus').getBoundingClientRect(); const dock=(document.querySelector('#dock .dock-inner')||document.getElementById('dock')).getBoundingClientRect();
          return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, mask:{loaded:m.loaded,w:m.w,h:m.h}, tiles:{loaded:t.loaded,failed:t.failed,cols:t.cols,rows:t.rows},
            npcs:{built:n.built,count:n.count,roles:n.list.map(x=>x.role)}, tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.dataset.map), gap:+(dock.top-ms.bottom).toFixed(1), exp:(document.getElementById('msExpN')||{}).textContent,
            lumen:A.getStats().save.lumen, hasV5610:!!A.v5610};""")
        rep['live_island'] = a
        page.screenshot(path=f'{OUT}/live_v5610_island.png')
        ck('L01 라이브 v5.6.10 배지 · ① 섬 완전체 5×4 마스크 2464 · 타일 실패 0 · NPC 3명 · 탭 4개 · 미니 상태창 도크 위 + EXP 바', a.get('badge', '').strip() == '3D · v5.6.10' and 'v5.6.10' in a.get('title', '') and a['map'] == 'island' and a['mask']['w'] == 2464 and a['tiles']['failed'] == [] and a['tiles']['cols'] == 5 and a['tiles']['rows'] == 4
           and a['npcs']['count'] == 3 and a['tabs'] == ['island', 'catacomb', 'highway', 'silver_citadel'] and a['gap'] >= 0 and a['exp'] and a['hasV5610'], a)

        # 2버튼 이동 모달
        t8 = J("""const A=window.__JIU3D__; const before=A.state.map; document.querySelector('#mapSwitch .map-tab[data-map="silver_citadel"]').click(); const open=!document.getElementById('travelChoice').hidden; const auto=(document.getElementById('tcAuto')||{}).innerText||'', tele=(document.getElementById('tcTele')||{}).innerText||''; A.v5610.closeTravel(); return {before, after:A.state.map, open, auto:auto.replace(/\\s+/g,' ').trim(), tele:tele.replace(/\\s+/g,' ').trim()};""")
        rep['live_travel'] = t8
        ck('L02 사냥터 탭 → 즉시 워프 0 · [자동 이동(무료)] / [순간이동(500 루멘)] 2버튼 모달', t8['open'] and t8['before'] == t8['after'] == 'island' and '자동 이동' in t8['auto'] and '순간이동' in t8['tele'] and '500' in t8['tele'], t8)

        # 순간이동으로 ③ 백은의 성채 입장
        lum0 = J("return window.__JIU3D__.getStats().save.lumen;")
        tr = J("const A=window.__JIU3D__; A.debugAddLumen(1000); A.v5610.openTravelChoice('cit_gate'); return A.v5610.chooseTravel('tele');")
        page.wait_for_timeout(4500)
        J("const A=window.__JIU3D__; A.v53TeleportUV(0.36, 0.445); return 1;")
        page.wait_for_timeout(1500)
        c = J("""const A=window.__JIU3D__; const m=A.maskInfo(); const t=A.tileStreamInfo(); const n=A.v5610.townNpcs(); return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, mask:{loaded:m.loaded,w:m.w}, tiles:{loaded:t.loaded,failed:t.failed,cols:t.cols,rows:t.rows}, npcs:{built:n.built,count:n.count,ids:n.list.map(x=>x.id)}, lumen:A.getStats().save.lumen, tele:A.v5610.travel().lastTeleport};""")
        rep['live_citadel'] = c
        page.screenshot(path=f'{OUT}/live_v5610_citadel.png')
        ck('L03 순간이동 500 루멘 → ③ 백은의 성채 입장 · 마스크 1344 · 31조각 비정형 타일 실패 0(5×5) · 백은 마을 NPC 3종(sc_*)', c['map'] == 'silver_citadel' and c['mask']['w'] == 1344 and c['tiles']['failed'] == [] and c['tiles']['cols'] == 5 and c['tiles']['rows'] == 5 and c['npcs']['count'] == 3 and c['npcs']['ids'] == ['sc_potion', 'sc_skillbook', 'sc_weapon']
           and c['tele'] and c['tele'].get('cost') == 500, c)

        # 성채 무기 상인 tier2
        w = J("const A=window.__JIU3D__; A.v5610.openShop('sc_weapon'); const ws=A.v5610.weaponState(); A.v5610.closeShop(); return {tier:ws&&ws.tier, rar:ws?shelfRar(ws):null};".replace("shelfRar(ws)", "ws.shelf.map(s=>s.rarity)"))
        rep['live_shop'] = w
        ck('L04 ③ 백은 마을 무기 상인 — 마을 티어 2 (고등급 확률 UP) · 6칸 진열 · 새로고침 3/3', w.get('tier') == 2 and len(w.get('rar') or []) == 6 and any(r in ('rare', 'epic', 'legend') for r in w.get('rar') or []), w)

        # 오류 · 이모지 · 키
        f = J("const A=window.__JIU3D__; const body=document.body.innerText||''; const emoji=(body.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{FE0F}]/gu)||[]).length; return {errN:(window.__errors||[]).length, errs:(window.__errors||[]).slice(-5), loop:A.state.loopErrN||0, emoji, keys:Object.keys(localStorage).sort()};")
        rep['live_final'] = f
        ck('L05 error 0 · 404 0 · loopErr 0 · 이모지 0 · 새 localStorage 키 0', f['errN'] == 0 and f['loop'] == 0 and f['emoji'] == 0 and len(errs) == 0 and len(bad) == 0 and set(f['keys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), {'errs': errs[:4], 'bad': bad[:4], 'f': f})
        rep['pageerrors'] = errs[:8]; rep['http_bad'] = bad[:8]
        b.close()

rep['checks'] = checks
rep['LIVEPASS'] = bool(live_ok and assets_ok and checks and all(v['ok'] for v in checks.values()))
rep['elapsed'] = round(time.time() - t0, 1)
json.dump(rep, open(f'{OUT}/live_v5610_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEPASS', rep['LIVEPASS'], 'http', rep['http']['status'], flush=True)
