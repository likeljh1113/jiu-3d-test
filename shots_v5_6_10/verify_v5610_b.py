#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.10 검증 B — 900×432 (폴드8 접은 가로) · 레이아웃·겹침 0"""
import functools, http.server, threading, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_10'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.10', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'viewport': [900, 432]}}


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8842), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []

with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 900, 'height': 432}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5610verifyB')"); page.wait_for_timeout(500)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    page.wait_for_timeout(400)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(1000)
    ev0 = page.evaluate
    J = lambda js: ev0("(function(){try{ " + js + " }catch(e){ return {__err:String(e&&e.stack||e)}; }})()")

    b2 = J("""const tabs=Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>{const r=b.getBoundingClientRect(); return {key:b.dataset.map,text:b.innerText.replace(/\\s+/g,' ').trim(),w:+r.width.toFixed(1),h:+r.height.toFixed(1),overflow:Math.max(0,b.scrollWidth-b.clientWidth),r:r.right}});
      return {vw:innerWidth, vh:innerHeight, badge:(document.querySelector('.hud-badge')||{}).textContent, tabs, docW:document.documentElement.scrollWidth, tabsLeft:Math.min(...tabs.map(t=>t.r-t.w))};""")
    R['data']['meta'] = b2
    ok('B01 900×432 — 맵 탭 4개 한 줄 · 넘침 0px · 화면 밖으로 안 나감 (좌표 %s) · badge «3D · v5.6.10»' % round(b2['tabsLeft']),
       b2['vw'] == 900 and b2['vh'] == 432 and len(b2['tabs']) == 4 and len(set(t['h'] for t in b2['tabs'])) == 1 and all(t['overflow'] == 0 for t in b2['tabs']) and b2['tabsLeft'] >= 0 and b2['badge'].strip() == '3D · v5.6.10', b2)

    b3 = J("""const A=window.__JIU3D__; const ms=document.getElementById('miniStatus').getBoundingClientRect(); const dock=(document.querySelector('#dock .dock-inner')||document.getElementById('dock')).getBoundingClientRect(); const exp=document.getElementById('msExpN'); const expF=document.getElementById('msExpF'); const tr=expF?expF.closest('.ms-track').getBoundingClientRect():null;
      const tiles=A.tileStreamInfo(); const m=A.maskInfo(); const n=A.v5610.townNpcs();
      return {map:A.state.map, mask:{loaded:m.loaded,w:m.w,h:m.h}, tiles:{loaded:tiles.loaded,failed:tiles.failed}, npcs:n.count,
        ms:{l:+ms.left.toFixed(1),t:+ms.top.toFixed(1),r:+ms.right.toFixed(1),b:+ms.bottom.toFixed(1),w:+ms.width.toFixed(1)}, dock:{t:+dock.top.toFixed(1),l:+dock.left.toFixed(1),r:+dock.right.toFixed(1)},
        gap:+(dock.top-ms.bottom).toFixed(1), expText:exp?exp.textContent:null, expH:tr?+tr.height.toFixed(1):null, msFits: ms.left>=0 && ms.right<=innerWidth && ms.top>=0};""")
    R['data']['layout'] = b3
    page.screenshot(path=f'{RAW}/b_island_900x432.png')
    ok('B02 900×432 ① 섬 완전체 — 마스크 로드 · 타일 실패 0 · NPC 3명 · 미니 상태창 도크 위(겹침 0 · EXP 바 %s · 높이 %spx)' % (b3.get('expText'), b3.get('expH')),
       b3['map'] == 'island' and b3['mask']['loaded'] and b3['mask']['w'] == 2464 and b3['tiles']['failed'] == [] and b3['npcs'] == 3
       and b3['gap'] >= 0 and b3['msFits'] and b3['expText'] and '%' in b3['expText'] and 4 <= (b3['expH'] or 0) <= 8, b3)

    # 무기 상점 900×432 (6열 셸프 · 모달이 화면 안에)
    J("const A=window.__JIU3D__; A.debugAddLumen(50000); return A.v5610.openShop('ti_weapon');")
    page.wait_for_timeout(600)
    b4 = J("""const box=document.getElementById('npcShopBox').getBoundingClientRect(); const cards=Array.from(document.querySelectorAll('#npcShopBox .ns-card')).map(e=>e.getBoundingClientRect()); const cols=Array.from(new Set(cards.map(c=>Math.round(c.left)))).length; const btns=Array.from(document.querySelectorAll('#npcShopBox .ns-buy')).map(b=>b.getBoundingClientRect().height);
      return {box:{t:+box.top.toFixed(1),b:+box.bottom.toFixed(1),l:+box.left.toFixed(1),r:+box.right.toFixed(1)}, vh:innerHeight, vw:innerWidth, cards:cards.length, cols, btnMinH:Math.min(...btns), overflow:+(document.getElementById('npcShopBox').scrollHeight-document.getElementById('npcShopBox').clientHeight).toFixed(0)};""")
    R['data']['shop_900'] = b4
    page.screenshot(path=f'{RAW}/b_shop_weapon_900x432.png')
    ok('B03 900×432 무기 상점 모달 — 화면 안(상하 여백) · 카드 6칸 6열 한 줄 · 구매 버튼 터치 높이 ≥24px',
       b4['box']['t'] >= 0 and b4['box']['b'] <= b4['vh'] and b4['box']['l'] >= 0 and b4['box']['r'] <= b4['vw'] and b4['cards'] == 6 and b4['cols'] == 6 and b4['btnMinH'] >= 24, b4)
    J("window.__JIU3D__.v5610.closeShop(); return 1;")

    # 2버튼 이동 선택 900×432
    J("document.querySelector('#mapSwitch .map-tab[data-map=\"silver_citadel\"]').click(); return 1;")
    page.wait_for_timeout(500)
    b5 = J("""const box=document.getElementById('travelChoiceBox').getBoundingClientRect(); const a=document.getElementById('tcAuto'), t=document.getElementById('tcTele'); const ra=a?a.getBoundingClientRect():null, rt=t?t.getBoundingClientRect():null;
      return {open:!document.getElementById('travelChoice').hidden, box:{t:+box.top.toFixed(1),b:+box.bottom.toFixed(1),l:+box.left.toFixed(1),r:+box.right.toFixed(1)}, auto:ra?{w:+ra.width.toFixed(0),h:+ra.height.toFixed(0)}:null, tele:rt?{w:+rt.width.toFixed(0),h:+rt.height.toFixed(0)}:null, vh:innerHeight, vw:innerWidth, title:(document.querySelector('.tc-title')||{}).textContent, sub:(document.querySelector('.tc-sub')||{}).textContent};""")
    R['data']['travel_900'] = b5
    page.screenshot(path=f'{RAW}/b_travel_choice_900x432.png')
    ok('B04 900×432 [자동 이동]/[순간이동] 2버튼 모달 — 화면 안 · 버튼 터치 높이 ≥70px · 제목 «백은 성채 · 옛 성문»',
       b5['open'] and b5['box']['t'] >= 0 and b5['box']['b'] <= b5['vh'] and b5['box']['l'] >= 0 and b5['box']['r'] <= b5['vw']
       and b5['auto']['h'] >= 70 and b5['tele']['h'] >= 70 and '백은' in (b5['title'] or ''), b5)
    J("window.__JIU3D__.v5610.closeTravel(); return 1;")

    # 순간이동 → ③ 백은의 성채 900×432
    J("const A=window.__JIU3D__; A.v5610.openTravelChoice('cit_gate'); return A.v5610.chooseTravel('tele');")
    page.wait_for_timeout(4200)
    J("const A=window.__JIU3D__; A.v53TeleportUV(0.36, 0.445); return 1;")
    page.wait_for_timeout(1400)
    b6 = J("""const A=window.__JIU3D__; const m=A.maskInfo(); const t=A.tileStreamInfo(); const n=A.v5610.townNpcs(); const ms=document.getElementById('miniStatus').getBoundingClientRect(); const dock=(document.querySelector('#dock .dock-inner')||document.getElementById('dock')).getBoundingClientRect();
      return {map:A.state.map, zone:A.state.zoneDef?A.state.zoneDef.id:null, mask:{loaded:m.loaded,w:m.w}, tiles:{loaded:t.loaded,failed:t.failed}, npcs:n.count, gap:+(dock.top-ms.bottom).toFixed(1), tabsOn:Array.from(document.querySelectorAll('#mapSwitch .map-tab.on')).map(b=>b.dataset.map), zoneName:(document.getElementById('zoneName')||{}).textContent};""")
    R['data']['citadel_900'] = b6
    page.screenshot(path=f'{RAW}/b_citadel_900x432.png')
    ok('B05 900×432 ③ 백은의 성채 — 마스크 1344 · 타일 실패 0 · NPC 3명 · 탭 ③ 활성 · 미니 상태창 겹침 0',
       b6['map'] == 'silver_citadel' and b6['mask']['loaded'] and b6['mask']['w'] == 1344 and b6['tiles']['failed'] == [] and b6['npcs'] == 3
       and b6['tabsOn'] == ['silver_citadel'] and b6['gap'] >= 0, b6)

    b7 = J("""const A=window.__JIU3D__; const body=document.body.innerText||''; const emoji=(body.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{FE0F}]/gu)||[]).length; return {errs:(window.__errors||[]).slice(-6), errN:(window.__errors||[]).length, loop: A.state.loopErrN||0, emoji};""")
    ok('B06 900×432 error 0 · 404 0 · loopErr 0 · 이모지 0',
       len(errs) == 0 and len(bad) == 0 and b7['errN'] == 0 and b7['loop'] == 0 and b7['emoji'] == 0, {'errs': errs[:4], 'bad': bad[:4], 'b7': b7})
    R['data']['pageerrors'] = errs[:8]; R['data']['http_bad'] = bad[:8]
    b.close()
httpd.shutdown()
npass = sum(1 for v in R['checks'].values() if v['ok']); nfail = len(R['checks']) - npass
R['meta']['pass'] = npass; R['meta']['fail'] = nfail
json.dump(R, open(f'{OUT}/verify_b.json', 'w'), ensure_ascii=False, indent=1)
print(f'==== v5.6.10 VERIFY B — PASS {npass} / FAIL {nfail} ====')
