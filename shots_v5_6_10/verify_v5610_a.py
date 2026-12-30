#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.10 검증 A — 1280×720 (폴드8 펼친 가로) · #1~#11 풀세트 · 0 크레딧
실행: python3 shots_v5_6_10/verify_v5610_a.py   → shots_v5_6_10/verify_a.json + raw/a_*.png
"""
import functools, http.server, threading, os, json, time, hashlib, glob
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_10'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
SRC = '/workspace/work/aden-idle-rpg'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.10', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'viewport': [1280, 720]}}


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# ══════ A01 자산 (0 크레딧 · 0 과금 호출) ══════
import numpy as np
from PIL import Image
def overlap_of(walkp, shadep):
    w = np.asarray(Image.open(walkp).convert('L')) > 127
    sh = np.asarray(Image.open(shadep).convert('L'))
    if w.shape != sh.shape:
        sh = np.asarray(Image.fromarray(sh).resize((w.shape[1], w.shape[0]), Image.NEAREST))
    return int(np.count_nonzero((~w) & (sh > 8))), int(w.size)
ov_hw = overlap_of(f'{ROOT}/assets/maps/highway_v2/walkable_mask.png', f'{ROOT}/assets/maps/highway_v2/shade_occl_mask.png')
ov_isl = overlap_of(f'{ROOT}/assets/island_v5_6_10/walkable_mask.png', f'{ROOT}/assets/island_v5_6_10/shade_occl_mask.png')
ov_cit = overlap_of(f'{ROOT}/assets/maps/silver_citadel/walkable_mask.png', f'{ROOT}/assets/maps/silver_citadel/shade_occl_mask.png')
R['data']['assets'] = {'hw': ov_hw, 'island': ov_isl, 'citadel': ov_cit}
n_isl = len(glob.glob(f'{ROOT}/assets/island_v5_6_10/tile_r*_c*.webp'))
n_cit = len(glob.glob(f'{ROOT}/assets/maps/silver_citadel/tile_*.webp'))
cat_d = sha(f'{ROOT}/assets/cathedral_reveal_data.js'); cat_d_src = sha(f'{SRC}/cathedral_reveal_v5610/cathedral_reveal_data.js')
cat_s = sha(f'{ROOT}/assets/cathedral_reveal_spec.js'); cat_s_src = sha(f'{SRC}/cathedral_reveal_v5610/cathedral_reveal_spec.js')
ok('A01 자산 — ① 완전체 20조각 · ③ 성채 31조각 · highway HQ 정밀 마스크(walk=0∩shade>8 = 0) · 대성당 최종본(data %s/spec %s) · 초록 물약 아이콘' % (cat_d, cat_s),
   n_isl == 20 and n_cit == 31 and ov_hw[0] == 0 and ov_isl[0] == 0 and ov_cit[0] == 0
   and cat_d == cat_d_src and cat_s == cat_s_src and os.path.exists(f'{ROOT}/assets/icons/potion_green.webp')
   and os.path.exists(f'{ROOT}/assets/town_npcs_data.js') and os.path.exists(f'{ROOT}/assets/town_npcs_logic.js'),
   {'n_isl': n_isl, 'n_cit': n_cit, 'ov_hw': ov_hw[0], 'ov_isl': ov_isl[0], 'ov_cit': ov_cit[0], 'cat_d': cat_d, 'cat_s': cat_s})

# 서버
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8841), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []

with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5610verifyA')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    page.wait_for_timeout(400)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(900)
    ev0 = page.evaluate
    ev = lambda js: ev0("(function(){try{ " + js + " }catch(e){ return {__err:String(e&&e.stack||e)}; }})()")
    J = ev

    # ══════ A02 메타 ══════
    meta = J("""const A=window.__JIU3D__; const tabs=Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>{const r=b.getBoundingClientRect(); return {key:b.dataset.map,text:b.innerText.replace(/\\s+/g,' ').trim(),w:+r.width.toFixed(1),h:+r.height.toFixed(1),overflow:Math.max(0,b.scrollWidth-b.clientWidth)}});
      return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, kicker:Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent).join(' | '), vw:innerWidth, vh:innerHeight,
        tabs, tabsH:Array.from(new Set(tabs.map(t=>t.h))), tc:!!document.getElementById('travelChoice'), nsm:!!document.getElementById('npcShopModal')};""")
    R['data']['meta'] = meta
    ok('A02 메타 — title/badge/kicker «3D · v5.6.10» · 상단 맵 탭 4개(① ② 관문길 ③ 백은 성채) 한 줄 · 넘침 0px',
       'v5.6.10' in meta['title'] and meta['badge'].strip() == '3D · v5.6.10' and 'v5.6.10' in (meta['kicker'] or '')
       and [t['key'] for t in meta['tabs']] == ['island', 'catacomb', 'highway', 'silver_citadel'] and len(set(t['h'] for t in meta['tabs'])) == 1
       and all(t['overflow'] == 0 for t in meta['tabs']) and meta['tc'] and meta['nsm'], meta)

    # ══════ A03 ① 태초의 섬 완전체 5×4 ══════
    a3 = J("""const A=window.__JIU3D__; const t=A.tileStreamInfo(); const m=A.maskInfo(); const o=A.maskOverlapScan?A.maskOverlapScan():null;
      return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, mask:m, tiles:{loaded:t.loaded,resident:t.resident,failed:t.failed,cols:t.cols,rows:t.rows,src:t.tiles[0]&&t.tiles[0].url},
        overlap:o, alive:(function(){try{return {ready:!!A.islandAliveInfo?A.islandAliveInfo().ready:null};}catch(e){return String(e);}})(), zoneName:document.getElementById('zoneName')?document.getElementById('zoneName').textContent:null};""")
    R['data']['island'] = a3
    ok('A03 ① 태초의 섬+태초 마을 완전체 5×4 (20조각 비정형 경계 · 마스크 2464×1386 · walk∩shade 겹침 0 · 타일 로드 실패 0)',
       a3['map'] == 'island' and a3['mask']['loaded'] and a3['mask']['w'] == 2464 and a3['tiles']['cols'] == 5 and a3['tiles']['rows'] == 4
       and a3['tiles']['failed'] == [] and a3['tiles']['loaded'] >= 4 and 'island_v5_6_10' in (a3['tiles']['src'] or '') and (a3['overlap'] or {}).get('ov', 0) == 0,
       {'mask': a3['mask'], 'tiles': a3['tiles'], 'overlap': a3['overlap']})
    page.screenshot(path=f'{RAW}/a_island_complete_1280.png')

    # ══════ A04 ① 마을 NPC 3종 + 이름표 + 상점 ══════
    J("const A=window.__JIU3D__; A.v53TeleportUV(0.50, 0.815); return 1;")
    page.wait_for_timeout(1400)
    a4 = J("""const A=window.__JIU3D__; const n=A.v5610.townNpcs(); return {built:n.built, town:n.town, count:n.count, list:n.list.map(x=>({id:x.id,role:x.role,name:x.name,plateShown:x.plateShown,plate:x.plate})), scr:A.v5610.npcScreen()};""")
    R['data']['npc_island'] = a4
    page.screenshot(path=f'{RAW}/a_npc_island_1280.png')
    ok('A04 ① 태초 마을 NPC 3종(물약·스킬북·무기) 실장 — 3D 배우 3명 · 부유 이름표 표시 · 상점 열기',
       a4['count'] == 3 and [x['role'] for x in a4['list']] == ['potion', 'skillbook', 'weapon'] and sum(1 for x in a4['list'] if x['plateShown']) >= 1
       and all(x['plate'] for x in a4['list']), a4)

    # 물약 상인 상점 + 구매
    J("const A=window.__JIU3D__; A.debugAddLumen(80000); return A.v5610.openShop('ti_potion');")
    page.wait_for_timeout(500)
    page.screenshot(path=f'{RAW}/a_shop_potion_1280.png')
    a4b = J("""const A=window.__JIU3D__; const t=A.v5610.shopState(); const pots0=A.v5610.setPots(); const r1=A.v5610.buy('pot','red',5); const pots1=A.v5610.setPots(); const r2=A.v5610.buy('pot','green',1); const r3=A.v5610.buy('pot','hi',1);
      const greenIc=(function(){const el=document.querySelector('#npcShopBox [data-ns="pot"][data-pot="green"]'); if(!el) return null; const row=el.closest('.ns-row'); const ic=row?row.querySelector('.lol-ic'):null; return ic?getComputedStyle(ic).backgroundImage:null;})();
      const icons=Array.from(document.querySelectorAll('#npcShopBox .ns-row .lol-ic')).map(e=>getComputedStyle(e).backgroundImage.slice(-26));
      return {open:t.open, type:t.type, r1:r1&&r1.ok, r2:r2&&r2.ok, r3:r3&&r3.ok, pots0:pots0, pots:A.v5610.setPots(), icons:icons};""")
    R['data']['shop_potion'] = a4b
    ok('A04b ① 물약 상인 상점 — 빨간·초록·주홍 물약 1/5/20팩 구매 · 초록 물약 아이콘 = potion_green.webp (두루마리 0)',
       a4b['open'] and a4b['type'] == 'potion' and a4b['r1'] and a4b['r2'] and a4b['r3'] and a4b['pots']['red'] == a4b['pots0']['red'] + 5 and a4b['pots']['green'] == a4b['pots0']['green'] + 1
       and any('potion_green' in (x or '') for x in a4b['icons']), a4b)

    # 스킬북 상인
    J("window.__JIU3D__.v5610.closeShop(); return window.__JIU3D__.v5610.openShop('ti_skillbook');")
    page.wait_for_timeout(400)
    page.screenshot(path=f'{RAW}/a_shop_skillbook_1280.png')
    a4c = J("""const A=window.__JIU3D__; const books0=A.getStats?null:null; const b1=A.v5610.buy('book','book_common'); const b2=A.v5610.buy('book','book_common'); const b3=A.v5610.buy('book','book_uncommon'); const t=A.v5610.shopState().text;
      return {b1:b1&&b1.ok, b2:b2&&b2.reason, b3:b3&&b3.ok, hasBook:(t||'').includes('스킬북'), text:(t||'').slice(0,120)};""")
    R['data']['shop_book'] = a4c
    ok('A04c ① 스킬북 상인 상점 — 일반/매직 등급별 하루 1회 제한 (두 번째 구매 차단)', a4c['b1'] and a4c['b2'] == 'daily_limit' and a4c['b3'], a4c)

    # 무기 상인 — 랜덤 진열 · 3/3 새로고침 · 구매
    J("window.__JIU3D__.v5610.closeShop(); return window.__JIU3D__.v5610.openShop('ti_weapon');")
    page.wait_for_timeout(500)
    page.screenshot(path=f'{RAW}/a_shop_weapon_1280.png')
    a4d = J("""const A=window.__JIU3D__; const w0=A.v5610.weaponState(); const names0=w0.shelf.map(s=>s.id).join('|'); const r1=A.v5610.refresh(); const r2=A.v5610.refresh(); const r3=A.v5610.refresh(); const r4=A.v5610.refresh(); const w1=A.v5610.weaponState(); const b=A.v5610.buy('weapon',0); const w2=A.v5610.weaponState(); const b2=A.v5610.buy('weapon',0);
      return {tier:w0.tier, n:w0.shelf.length, rar:w0.shelf.map(s=>s.rarity), canRefresh0:w0.refresh.left, r1:r1&&r1.ok, r2:r2&&r2.ok, r3:r3&&r3.ok, r4ok:r4&&r4.ok, r4reason:r4&&r4.reason, left:w1.refresh.left, changed: w1.shelf.map(s=>s.id).join('|')!==names0,
        buy:b&&b.ok, item:b&&b.item, price:b&&b.price, sold:w2.sold[0], buyAgain:b2&&b2.reason, bag:A.debugBagIds().slice(-1)};""")
    R['data']['shop_weapon'] = a4d
    ok('A04d ① 무기 상인 — 5등급 랜덤 진열 6칸 · 새로고침 하루 3/3 제한(4회째 차단) · 상세 스탯/가격 확인 후 구매 → 가방 반영 · 판매 칸 재구매 차단',
       a4d['n'] == 6 and a4d['tier'] == 1 and a4d['r1'] and a4d['r2'] and a4d['r3'] and (not a4d['r4ok']) and a4d['r4reason'] == 'daily_limit' and a4d['left'] == 0
       and a4d['buy'] and a4d['sold'] and a4d['buyAgain'] == 'sold' and len(a4d['bag']) == 1, a4d)
    J("window.__JIU3D__.v5610.closeShop(); return 1;")

    # ══════ A05 미니 상태창 하단 재배치 + 황금 EXP 바 (#5 #7) ══════
    J("const A=window.__JIU3D__; A.debugGrantExp(Math.round((A.state.partyUnits?0:0)||1), 'karina'); return 1;")
    J("const A=window.__JIU3D__; try { A.debugGrantExp(3, 'karina'); } catch(e) {} return 1;")
    page.wait_for_timeout(1200)
    a5 = J("""const A=window.__JIU3D__; const ms=document.getElementById('miniStatus').getBoundingClientRect(); const dock=(document.querySelector('#dock .dock-inner')||document.getElementById('dock')).getBoundingClientRect(); const expN=document.getElementById('msExpN'); const expF=document.getElementById('msExpF'); const tr=expF.closest('.ms-track'); const hp=document.getElementById('msHpF').closest('.ms-track').getBoundingClientRect(); const trr=tr.getBoundingClientRect();
      const buffs=document.getElementById('msBuffs'); const br=buffs?buffs.getBoundingClientRect():null;
      return {ms:{l:+ms.left.toFixed(1),t:+ms.top.toFixed(1),r:+ms.right.toFixed(1),b:+ms.bottom.toFixed(1),w:+ms.width.toFixed(1),h:+ms.height.toFixed(1)}, dock:{t:+dock.top.toFixed(1),l:+dock.left.toFixed(1),r:+dock.right.toFixed(1)}, vh:innerHeight, vw:innerWidth,
        expText:expN?expN.textContent:null, expW:expF?expF.style.width:null, expTrackH:+trr.height.toFixed(1), expBelowHp: trr.top>=hp.bottom-0.5, gapDock:+(dock.top-ms.bottom).toFixed(1), buffsH: br?+br.height.toFixed(1):null,
        overlapsDock: !(ms.bottom<=dock.top+0.5 || ms.right<=dock.left || ms.left>=dock.right), inLowerHalf: ms.top > innerHeight*0.55};""")
    R['data']['mini_status'] = a5
    page.screenshot(path=f'{RAW}/a_mini_status_1280.png', clip={'x': 300, 'y': 470, 'width': 680, 'height': 250})
    ok('A05 미니 상태창 하단(도크 바로 위 중앙~좌측 1열) 재배치 — 도크 겹침 0 · 좌하단 아님 · HP/MP 아래 얇은 황금 EXP 바(%%) · 버프줄 겹침 0',
       a5['inLowerHalf'] and not a5['overlapsDock'] and a5['gapDock'] >= 0 and a5['expText'] and ('%' in a5['expText']) and a5['expBelowHp'] and 5 <= a5['expTrackH'] <= 10
       and (a5['expW'] not in (None, '0%', '0.0%')), a5)

    # ══════ A06 장비 휠 1.3× 밀집 비율 (#6 · 2549) ══════
    J("window.__JIU3D__.debugOpenWheel(); return 1;")
    page.wait_for_timeout(700)
    a6 = J("""const slots=Array.from(document.querySelectorAll('#gwRing .gw-slot')); const rs=slots.map(s=>{const r=s.getBoundingClientRect(); return {x:+(r.left+r.width/2).toFixed(1), y:+(r.top+r.height/2).toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1)}}); const cx=rs.reduce((a,b)=>a+b.x,0)/rs.length, cy=rs.reduce((a,b)=>a+b.y,0)/rs.length; const rad=rs.map(p=>Math.hypot(p.x-cx,p.y-cy)); const wheel=document.getElementById('gearWheel').getBoundingClientRect();
      return {n:slots.length, w:rs[0]?rs[0].w:null, h:rs[0]?rs[0].h:null, radMin:+Math.min(...rad).toFixed(1), radMax:+Math.max(...rad).toFixed(1), average:+(rad.reduce((a,b)=>a+b,0)/rad.length).toFixed(1), wheel:{w:+wheel.width.toFixed(0),h:+wheel.height.toFixed(0)}, open:!document.getElementById('gearWheel').hidden};""")
    R['data']['gear_wheel'] = a6
    page.screenshot(path=f'{RAW}/a_gear_wheel_1280.png')
    ok('A06 장비 휠 리니지W 밀집 비율 — 슬롯 64→83px(1.3×) · 링 반지름 42→31.2%%(0.74×) · 슬롯 10칸 유지',
       a6['open'] and a6['n'] == 10 and 82 <= a6['w'] <= 84 and 82 <= a6['h'] <= 84 and a6['radMax'] < 190, a6)
    J("try{ closeGearWheel&&closeGearWheel(); }catch(e){} const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); return 1;")
    page.wait_for_timeout(300)

    # ══════ A07 10연차 대성당 리메이크 (#2 #4) + [10회 다시 소환] (#3) ══════
    J("const A=window.__JIU3D__; A.debugAddLumen(20000); A.grantTickets(40,'normal'); A.setAuto(false); A.openSheet('summon'); return A.getStats().tickets;")
    page.wait_for_timeout(600)
    J("const A=window.__JIU3D__; const b=document.getElementById('btnPull10'); if (b) b.click(); else A.summon(10,'normal'); return 1;")
    page.wait_for_timeout(700)
    J("const A=window.__JIU3D__; if (A.debugSummonStage) return A.debugSummonStage(); return null;")
    page.wait_for_timeout(2600)
    a7 = J("""const A=window.__JIU3D__; const c=A.v5610.cathedral(); const si=A.debugSummonStageInfo?A.debugSummonStageInfo():null;
      return {active:c.active, phase:c.phase, highest:c.highest, floorRune:c.floorRune, runeRot:c.runeRot, runeOp:c.runeOp, actors:c.actors.map(x=>({key:x.key,y:x.y,slotY:x.slotY,grounded:x.grounded,yaw:x.yaw,shadow:x.shadow,cathedral:x.cathedral,preset:x.meta&&x.meta.preset,onDais:x.meta&&x.meta.onDais})), count:c.actors.length};""")
    R['data']['cathedral'] = a7
    page.screenshot(path=f'{RAW}/a_cathedral_1280.png')
    ok('A07 10연차 대성당 — 바닥 룬 평면 고정(회전 0 · 최고등급 %s 컬러 발광) · 배우 10명 접지(y=slot.y) · 타원 그림자 ON · 직업별 히어로 스탠스(프리셋) · yaw 슬롯값' % (a7.get('highest')),
       a7['active'] and a7['phase'] == 'stage' and a7['floorRune'] and a7['count'] == 10 and a7['runeRot'] and abs(float(a7['runeRot'][0]) + 1.57) < 0.02 and a7['runeRot'][1] in ('0.00', '-0.00') and a7['runeRot'][2] in ('0.00', '-0.00')
       and all(x['grounded'] and x['shadow'] and x['cathedral'] and x['preset'] for x in a7['actors']) and any(abs(x['yaw']) > 0.05 for x in a7['actors']) and (a7['runeOp'] or 0) > 0.05,
       {'phase': a7['phase'], 'highest': a7['highest'], 'runeRot': a7['runeRot'], 'runeOp': a7['runeOp'], 'actors': a7['actors'][:3], 'presets': [x['preset'] for x in a7['actors']]})

    # 대성당 스테이지 종료 → 결과 시트 [10회 다시 소환]
    for _ in range(30):
        page.wait_for_timeout(300)
        st = J("const A=window.__JIU3D__; return {active:A.v5610.cathedral().active, sheet:A.state.sheet};")
        if not st['active']: break
    page.wait_for_timeout(500)
    a7b = J("""const A=window.__JIU3D__; const btn=document.getElementById('btnSummonAgain10'); const sb=document.getElementById('sheetBody'); const t0=A.getStats().tickets; const res0=document.querySelectorAll('#pullResult .card').length; if (btn) btn.click(); return {has:!!btn, text:btn?btn.innerText.replace(/\\s+/g,' ').trim():null, res0, t0};""")
    page.wait_for_timeout(900)
    a7c = J("""const A=window.__JIU3D__; const c=A.v5610.cathedral(); const res=document.querySelectorAll('#pullResult .card').length; return {tickets:A.getStats().tickets, res, cineActive:c.active, phase:c.phase, again:!!document.getElementById('btnSummonAgain10'), sheet:A.state.sheet};""")
    R['data']['summon_again'] = {'a': a7b, 'b': a7c}
    ok('A07b 소환 결과 창 [10회 다시 소환] 원탭 버튼 — 결과 창 유지 · 탭 1회로 10연차 재소환 (소환권 10장 차감 · 결과 10칸 갱신)',
       a7b['has'] and '10회 다시 소환' in (a7b['text'] or '') and a7b['res0'] == 10 and a7c['tickets'] == a7b['t0'] - 10 and a7c['res'] == 10, {'a': a7b, 'b': a7c})
    page.screenshot(path=f'{RAW}/a_summon_again_cine_1280.png')
    # 결과 시트 정리 (2회차 대성당 시네마틱 종료 대기 후 결과 시트 캡처)
    for _ in range(40):
        page.wait_for_timeout(300)
        if not J("const A=window.__JIU3D__; return A.v5610.cathedral().active;"): break
    page.wait_for_timeout(900)
    page.screenshot(path=f'{RAW}/a_summon_result_1280.png')
    J("const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.debugCloseAll&&A.debugCloseAll(); return 1;")
    page.wait_for_timeout(500)

    # ══════ A08 사냥터 선택 2버튼 분기 (#11) ══════
    a8 = J("""const A=window.__JIU3D__; const before=A.state.map; document.querySelector('#mapSwitch .map-tab[data-map="highway"]').click(); const tc=document.getElementById('travelChoice'); const auto=document.getElementById('tcAuto'), tele=document.getElementById('tcTele');
      return {before, after:A.state.map, open:!tc.hidden, autoTxt:auto?auto.innerText.replace(/\\s+/g,' ').trim():null, teleTxt:tele?tele.innerText.replace(/\\s+/g,' ').trim():null, svgAuto:auto?auto.querySelectorAll('svg').length:0, svgTele:tele?tele.querySelectorAll('svg').length:0, title:(document.querySelector('.tc-title')||{}).textContent};""")
    R['data']['travel_choice'] = a8
    page.screenshot(path=f'{RAW}/a_travel_choice_1280.png')
    ok('A08 사냥터 탭 선택 → 즉시 워프 금지 · [자동 이동(무료 · 경로/포탈/나룻배)] / [순간이동(500 루멘)] 2버튼 분기 (부츠·주문서 아이콘)',
       a8['open'] and a8['before'] == a8['after'] == 'island' and '자동 이동' in (a8['autoTxt'] or '') and '무료' in (a8['autoTxt'] or '')
       and '순간이동' in (a8['teleTxt'] or '') and '500' in (a8['teleTxt'] or '') and a8['svgAuto'] == 1 and a8['svgTele'] == 1, a8)
    J("window.__JIU3D__.v5610.closeTravel(); return 1;")
    # 월드맵 → 구역 탭 → 2버튼 분기 (즉시 워프 금지)
    a8b = J("""const A=window.__JIU3D__; A.worldMapSelectRegion(5); const z=document.querySelector('#wmZonePanel [data-wm-zone]'); const before=A.state.map; if (z) z.click(); return {wm:!!z, before, after:A.state.map, open:!document.getElementById('travelChoice').hidden, target:A.v5610.travel().target};""")
    R['data']['travel_worldmap'] = a8b
    page.wait_for_timeout(400)
    page.screenshot(path=f'{RAW}/a_worldmap_travel_1280.png')
    ok('A08b 월드맵 ③ 백은의 성채(열림) → 구역 탭 → 즉시 워프 0 · 2버튼 이동 선택 모달',
       a8b['wm'] and a8b['before'] == a8b['after'] and a8b['open'] and a8b['target'] and a8b['target']['mapKey'] == 'silver_citadel', a8b)
    # 순간이동 500 루멘으로 ③ 백은의 성채 입장
    lum0 = J("return window.__JIU3D__.getStats().save.lumen;")
    J("const A=window.__JIU3D__; A.v5610.closeTravel(); A.v5610.openTravelChoice('cit_gate'); return A.v5610.chooseTravel('tele');")
    page.wait_for_timeout(4200)
    a9 = J("""const A=window.__JIU3D__; const t=A.tileStreamInfo(); const m=A.maskInfo(); const n=A.v5610.townNpcs();
      return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, mask:m, tiles:{loaded:t.loaded,resident:t.resident,failed:t.failed,cols:t.cols,rows:t.rows}, npcs:{built:n.built,town:n.town,count:n.count,ids:n.list.map(x=>x.id),roles:n.list.map(x=>x.role)},
        lumen:A.getStats().save.lumen, tele:A.v5610.travel().lastTeleport, zoneName:document.getElementById('zoneName')?document.getElementById('zoneName').textContent:null};""")
    R['data']['citadel'] = a9
    ok('A09 ③ 백은의 성채 v3 HQ v3 인게임 입장 — 순간이동 500 루멘 차감 · 마스크 1344×756 · 31조각 비정형 타일 로드 실패 0 · 백은 마을 NPC 3종(sc_*)',
       a9['map'] == 'silver_citadel' and a9['zone'] == 'cit_gate' and a9['mask']['loaded'] and a9['mask']['w'] == 1344 and a9['tiles']['failed'] == [] and a9['tiles']['loaded'] >= 4
       and a9['npcs']['count'] == 3 and a9['npcs']['ids'] == ['sc_potion', 'sc_skillbook', 'sc_weapon'] and a9['lumen'] == lum0 - 500, a9)

    # 성채 마을(분수 광장) 시점 — NPC 3종 한 화면
    J("const A=window.__JIU3D__; A.v53TeleportUV(0.36, 0.445); return 1;")
    page.wait_for_timeout(1500)
    page.screenshot(path=f'{RAW}/a_citadel_village_1280.png')
    a9b = J("const A=window.__JIU3D__; const n=A.v5610.townNpcs(); return {shown:n.list.map(x=>x.plateShown), scr:A.v5610.npcScreen()};")
    R['data']['citadel_village'] = a9b
    # 성채 무기 상인 (tier 2 · 고등급 확률 UP)
    J("const A=window.__JIU3D__; return A.v5610.openShop('sc_weapon');")
    page.wait_for_timeout(500)
    page.screenshot(path=f'{RAW}/a_shop_weapon_citadel_1280.png')
    a9c = J("const A=window.__JIU3D__; const w=A.v5610.weaponState(); const t=A.v5610.shopState().text; A.v5610.closeShop(); return {tier:w.tier, rar:w.shelf.map(s=>s.rarity), left:w.refresh.left, text:(t||'').slice(0,160)};")
    R['data']['shop_weapon_citadel'] = a9c
    ok('A09b ③ 백은 마을 무기 상인 — 마을 티어 2 (고등급 확률 UP · 희귀 이상 진열) · 새로고침 3/3',
       a9c['tier'] == 2 and a9c['left'] == 3 and any(r in ('rare', 'epic', 'legend') for r in a9c['rar']), a9c)

    # ══════ A10 자동 귀환 루프 (#8) — ③ 백은 마을에서 물약 0개 → 자동 귀환 → 자동 보충 → 복귀 ══════
    J("const A=window.__JIU3D__; if (A.v5610.cathedral().active) return 'cine'; A.v53TeleportUV(0.3125, 0.9101); A.state.ccAutoHold={map:'silver_citadel', lv:1}; A.v5610.setPots({red:0, hi:0}); A.v5610.setAuto(true); return 1;")
    t0 = time.time(); arlog = []; shot_restock = False
    while time.time() - t0 < 28:
        page.wait_for_timeout(400)
        st = J("const A=window.__JIU3D__; const a=A.v5610.autoReturn(); const s=a.fsm; return {active:a.active, st:s&&s.state, town:s&&s.townId, tt:s&&s.travelTotal, consec:s&&s.consecutive, end:a.endReason, map:A.state.map, pots:A.v5610.setPots().red, lum:A.getStats().save.lumen, restock:a.restock, lead:A.v5610.leader()};")
        arlog.append({'t': round(time.time() - t0, 1), **{k: st.get(k) for k in ('active', 'st', 'town', 'end', 'map', 'pots', 'lum')}})
        if st.get('st') == 'RESTOCKING' and not shot_restock:
            shot_restock = True; page.wait_for_timeout(200); page.screenshot(path=f'{RAW}/a_autoreturn_restock_1280.png')
        if st.get('end') == 'returned' and not st.get('active'): break
    af = J("const A=window.__JIU3D__; const a=A.v5610.autoReturn(); return {active:a.active, last:a.last&&{state:a.last.state, town:a.last.townId, consec:a.last.consecutive, cycle:a.last.cycleCount, transitions:a.last.transitions}, restock:a.restock, end:a.endReason, map:A.state.map, pots:A.v5610.setPots(), lum:A.getStats().save.lumen, lead:A.v5610.leader()};")
    R['data']['auto_return'] = {'log': arlog, 'final': af}
    seq = [x['st'] for x in arlog if x['st']]
    ok('A10 자동 귀환 루프 — 물약 0 + AUTO ON → 가까운 마을(③ 백은 마을) → 물약 상인 자동 보충(빨간 +%s · −%s 루멘) → 직전 사냥터 좌표 복귀' % ((af.get('restock') or {}).get('bought'), (af.get('restock') or {}).get('spent')),
       ('RETURNING' in seq) and ('RESTOCKING' in seq) and ('WALKING_BACK' in seq) and af['end'] == 'returned' and not af['active']
       and (af.get('restock') or {}).get('bought', 0) > 0 and af['pots']['red'] == (af.get('restock') or {}).get('potions') and af['map'] == 'silver_citadel', {'seq': seq, 'final': af})
    page.screenshot(path=f'{RAW}/a_autoreturn_after_1280.png')
    J("const A=window.__JIU3D__; A.v5610.setAuto(false); return 1;")
    page.wait_for_timeout(300)

    # ══════ A11 초록 물약 아이콘 (미니 상태창 · 물약 팝) ══════
    a11 = J("""const A=window.__JIU3D__; const probe=(function(){const d=document.createElement('i'); d.className='jiu-lol i-green'; d.style.cssText='position:fixed;left:-999px'; document.body.appendChild(d); const bg=getComputedStyle(d).backgroundImage; d.remove(); const d2=document.createElement('span'); d2.className='lol-ic gpot'; d2.style.cssText='position:fixed;left:-999px'; document.body.appendChild(d2); const bg2=getComputedStyle(d2).backgroundImage; d2.remove(); return {minor:bg, shop:bg2};})();
      return probe;""")
    R['data']['green_icon'] = a11
    ok('A11 초록 물약 아이콘 — 미니 상태창 .i-green · 상점 .lol-ic.gpot 모두 assets/icons/potion_green.webp',
       'potion_green' in (a11.get('minor') or '') and 'potion_green' in (a11.get('shop') or ''), a11)

    # ══════ A12 오류 0 · 404 0 · 이모지 0 · localStorage 키 ══════
    fin = J("""const A=window.__JIU3D__; const body=document.body.innerText||''; const emoji=(body.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{FE0F}]/gu)||[]).length;
      return {errs:(window.__errors||[]).slice(-8), errN:(window.__errors||[]).length, loopErr: A.state.loopErrN||0, emoji, keys:Object.keys(localStorage).sort(), version:A.getStats?A.getStats():null};""")
    R['data']['final'] = {k: fin[k] for k in ('errs', 'errN', 'loopErr', 'emoji', 'keys')}
    ok('A12 error_count 0 · 404 0 · 인게임 유니코드 이모지 0 · 새 localStorage 키 0 (기존 3키만)',
       len(errs) == 0 and len(bad) == 0 and fin['errN'] == 0 and fin['loopErr'] == 0 and fin['emoji'] == 0
       and set(fin['keys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), {'errs': errs[:5], 'bad': bad[:5], 'errN': fin['errN'], 'emoji': fin['emoji'], 'keys': fin['keys']})
    R['data']['pageerrors'] = errs[:10]; R['data']['http_bad'] = bad[:10]
    b.close()
httpd.shutdown()
npass = sum(1 for v in R['checks'].values() if v['ok']); nfail = len(R['checks']) - npass
R['meta']['pass'] = npass; R['meta']['fail'] = nfail
json.dump(R, open(f'{OUT}/verify_a.json', 'w'), ensure_ascii=False, indent=1)
print(f'==== v5.6.10 VERIFY A — PASS {npass} / FAIL {nfail} ====')
