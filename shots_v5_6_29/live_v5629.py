#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.29 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_29'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None: (PASS if prev['ok'] else FAIL)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# L01 Pages 전파 대기
idx_b = None; served_sha = None
for i in range(80):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.29' in b and served_sha == local_sha: idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5629_sha_match', idx_b is not None and served_sha == local_sha, {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# L02 자산 200
assets = ['assets/portraits/morgas.webp', 'assets/fullbody_2d/fb_morgas_cutout.webp', 'assets/vfx/morgas_slam_sheet.webp', 'assets/vfx/morgas_slam_crack.webp',
          'assets/icons/morgas_blood_slam.webp', 'assets/icons/scroll_teleport_256.webp', 'assets/icons/scroll_return_256.webp',
          'assets/jiu3d_dialogue_pack_v5629_leader.js', 'assets/jiu3d_dialogue_pack_v5629_party.js', 'assets/hd/morgas_basecolor_hd.webp',
          'assets/morgas_boss_h35_opt.glb', 'assets/town_npcs_data.js', 'names_800.json',
          'shots_v5_6_29/v5_6_29_board.png', 'shots_v5_6_29/v5_6_29_final_report.md', 'shots_v5_6_29/metrics_v5629.json', 'shots_v5_6_29/raw/ver_ms_763_tl.png', 'shots_v5_6_29/raw/kpair_after_attack_crop.png']
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a); sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
soft = [x for x in bad if 'live_v5629_report' in x]
ok('L02_live_assets_200', len([x for x in bad if x not in soft]) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_29/v5_6_29_board.png')})

# L03 변경 자산 sha 일치
sha_list = ['assets/portraits/morgas.webp', 'assets/fullbody_2d/fb_morgas_cutout.webp', 'assets/vfx/morgas_slam_sheet.webp', 'assets/vfx/morgas_slam_crack.webp', 'assets/icons/morgas_blood_slam.webp', 'assets/icons/scroll_teleport_256.webp', 'assets/icons/scroll_return_256.webp', 'assets/jiu3d_dialogue_pack_v5629_leader.js', 'assets/jiu3d_dialogue_pack_v5629_party.js', 'assets/hd/morgas_basecolor_hd.webp', 'assets/town_npcs_data.js']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel)
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1]] = (ls == ss); sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# L04 슬림 — 이전 shots(v5_6_28) 제거 · _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_28/v5_6_28_board.png', 'shots_v5_6_28/v5628_verify_report.json', 'shots_v5_6_29/_work/harness.py', 'shots_v5_6_29/backup/index_v5628_before.html']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 라이브 브라우저
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


def boot_live(ctx):
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1000)
    for _ in range(20):
        if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    return pg


def run(pg):
    pg.wait_for_timeout(800)
    info = pg.evaluate("window.__JIU3D__.v5629.info()")
    a = info['assets']
    ok('L05_boot_v5629_info_assets', info['version'] == 'v5.6.29' and 'v5.6.29' in info['title'] and info['badge'] == '3D · v5.6.29' and a.get('sheet', {}).get('loaded') and a.get('crack', {}).get('loaded') and info['morgas']['cm'] == 205 and info['morgas']['active']['id'] == 'morgas_slam',
       {'v': info['version'], 'badge': info['badge'], 'assets': list(a.keys()), 'morgas': info['morgas'].get('cm')})
    # L06 미니 상태창 1×4 (라이브 763×570) + 파티원 카드
    pg.evaluate("(()=>{const A=window.__JIU3D__; const m=A.v5629.makeComp('legend','bella'); A.debugSetParty([m.id]); return 1;})()")
    pg.wait_for_timeout(1300)
    ms = pg.evaluate("""(()=>{const out=[]; for (const id of ['miniStatus','miniStatusComp']) { const root=document.getElementById(id); if(!root) continue; const hidden=root.hidden||getComputedStyle(root).display==='none'; const g=id==='miniStatus'?document.getElementById('msSkillGrid'):document.getElementById('mscSkillGrid'); let qs=[]; if(g) for(const e of g.querySelectorAll('.ms-q')){const r=e.getBoundingClientRect(); qs.push({x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)});} let ov=0; for(let i=0;i<qs.length;i++)for(let j=i+1;j<qs.length;j++){const a=qs[i],b=qs[j]; if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h) ov++;} out.push({id, hidden, rows: qs.length?new Set(qs.map(o=>o.y)).size:0, cols: qs.length?new Set(qs.map(o=>o.x)).size:0, w: qs[0]&&qs[0].w, h: qs[0]&&qs[0].h, square: qs.every(o=>o.w===o.h), overlap: ov, dir: g?getComputedStyle(g).flexDirection:null}); } return {vw:innerWidth, vh:innerHeight, ms:out};})()""")
    ok('L06_mini_status_1x4_square', all(o['rows'] == 4 and o['cols'] == 1 and o['square'] and o['overlap'] == 0 and o['w'] == 25 and o['h'] == 25 and o['dir'] == 'column' and not o['hidden'] for o in ms['ms']) and len(ms['ms']) == 2, {'vw': ms['vw'], 'vh': ms['vh'], 'ms': [(o['id'], o['rows'], o['cols'], o['w'], o['h'], o['overlap']) for o in ms['ms']]})
    pg.screenshot(path=f'{OUT}/live_v5629_ms763.png')
    # L07 D안 휠 반응형 763×570
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll();}catch(e){} A.debugOpenWheel(); return 1;})()")
    pg.wait_for_timeout(800)
    m = pg.evaluate("(()=>{const m=window.__JIU3D__.v5629.measure(); const ks=['slotOverlaps','enhOverlaps','enhSlotOverlaps','skillSlotOverlaps','skillHitsSlot','detailHitsSlot','detailHitsSkill','detailHitsCenter','centerHitsSlot','centerHitsStats']; return {open:m.open, ring:m.ring, sk:m.skSlots[0]&&m.skSlots[0].box, ov: ks.reduce((s,k)=>s+(Array.isArray(m[k])?m[k].length:0),0), centerInRing:m.centerInRing, skillsInRing:m.skillsInRing, statsInRing:m.statsInRing, ringCenterOverlay:m.ringCenterOverlay};})()")
    ok('L07_daan_wheel_763_zero_overlap', m['open'] and m['ov'] == 0 and m['ringCenterOverlay'] == 0 and m['centerInRing'] is False and m['skillsInRing'] is False and m['statsInRing'] is False, m)
    pg.screenshot(path=f'{OUT}/live_v5629_wheel763.png')
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{ A.debugCloseWheel&&A.debugCloseWheel(); document.getElementById('gearWheel')&&document.getElementById('gearWheel').classList.remove('open'); }catch(e){} return 1;})()")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    # L08 모르가스 리더·갤러리·강타
    lm = pg.evaluate("(()=>window.__JIU3D__.v5629.leaderMorgas())()")
    pg.wait_for_timeout(2200)
    vis = pg.evaluate("(()=>window.__JIU3D__.v5629.morgasVisual())()")
    ok('L08_morgas_leader_cape_eyes', lm.get('key') == 'morgas' and vis.get('kind') == 'morgas' and vis.get('hasCape') is True and vis.get('hasEyes') is True and vis.get('verts', 0) >= 200,
       {'leader': lm.get('name'), 'job': lm.get('job'), 'kind': vis.get('kind'), 'cape': vis.get('hasCape'), 'verts': vis.get('verts')})
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); A.setView('closeup'); A.selectGalleryChar('morgas'); return 1;})()")
    pg.wait_for_timeout(2600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; if(t.open){A.debugTrailerSkip();} return 1;})()")
    pg.wait_for_timeout(500); pg.screenshot(path=f'{OUT}/live_v5629_morgas.png')
    gal = pg.evaluate("(()=>{const A=window.__JIU3D__; return {view:A.state.view, ch:A.state.galleryChar, hd: document.querySelectorAll('canvas').length};})()")
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.setView('battle'); A.debugSetLevel(20); A.setAuto(false); A.debugTeleportZone('mushroom'); return 1;})()")
    pg.wait_for_timeout(1600)
    sp = pg.evaluate("""(()=>{const A=window.__JIU3D__; A.v5629.killAll(); const u=A.v5628.leader(); const r1=A.v5629.spawnExact('kobold', u.x+1.0, u.z+0.15); const r2=A.v5629.spawnExact('goblin', u.x+2.2, u.z+0.3); const r3=A.v5629.spawnExact('goblin', u.x+4.8, u.z+0.8); A.v5629.freeze(true); const out=A.v5629.morgasSlamNow(); return {r1:!!r1, r2:!!r2, r3:!!r3, s:out.lastMorgasSlam};})()""")
    s = sp.get('s') or {}
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.v5629.setClock(0.125); return 1;})()"); pg.wait_for_timeout(450); pg.screenshot(path=f'{OUT}/live_v5629_slam.png')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.v5629.freeze(false); return 1;})()")
    ok('L09_morgas_slam_radius_hits_fx', sp.get('r1') and sp.get('r2') and sp.get('r3') and s.get('hitCount') == 2 and s.get('radius') == 1.7 and s.get('stunSec') == 0.6 and s.get('kbSpeed') == 5.2 and s.get('frames') == 16 and s.get('fps') == 24 and s.get('crackContentWu') == 3.4,
       {'hits': [(h.get('kind'), h.get('dist'), h.get('dmg'), h.get('main')) for h in (s.get('hits') or [])], 'radius': s.get('radius')})
    # L10 물약 4종 로직
    pot = pg.evaluate("""(()=>{const A=window.__JIU3D__; const party=A.v5629.party(); const cid=party[1]&&party[1].cid; const wis=(party[0]&&party[0].wis)||0; A.v5629.setPots({red:5,hi:3,green:2,clear:3}); A.v5629.setHpFrac('karina',0.9); if(cid) A.v5629.setHpFrac(cid,0.30); const red=A.usePotion('red'); A.v5629.setHpFrac('karina',0.5); if(cid) A.v5629.setHpFrac(cid,0.5); const hi=A.usePotion('hi'); A.v5629.setMp('karina',5); const cl=A.usePotion('clear'); const tick=A.v5629.clearTickNow(999); const gr=A.usePotion('green'); const p=A.v5629.pots(); return {red:red, hi:hi, cl:cl, tick:tick, gr:gr, greenActive:p.greenActive, prices:p.prices, wis:wis, expectGain:8+Math.floor(wis*0.25)};})()""")
    red = pot.get('red') or {}; hi = pot.get('hi') or {}; tk = pot.get('tick') or {}
    ok('L10_potions4_logic', red.get('mode') == 'single_lowest' and red.get('healed') == 8 and hi.get('mode') == 'all_party' and len(hi.get('targets') or []) == 2 and tk.get('gain') == pot.get('expectGain') and tk.get('n') == 2 and pot.get('greenActive') is True and pot.get('prices') == {'red': 25, 'hi': 110, 'clear': 340, 'green': 180},
       {'red': red.get('mode'), 'red_healed': red.get('healed'), 'hi_mode': hi.get('mode'), 'tick_gain': tk.get('gain'), 'expect': pot.get('expectGain'), 'wis': pot.get('wis'), 'prices': pot.get('prices')})
    # L11 주문서 상점 구매 + 지휘 패널
    shop = pg.evaluate("""(()=>{const A=window.__JIU3D__; return A.switchMap('island');})()""")
    pg.wait_for_timeout(2200)
    sc = pg.evaluate("""(()=>{const A=window.__JIU3D__; A.v5629.killAll(); A.debugSetLumen(200000); const shop=A.v5629.scrollShop('talking_island'); const op=A.v5610.openShop('ti_scroll'); const b1=A.v5629.buyScroll('tele'); const b2=A.v5629.buyScroll('return'); const p=A.v5629.pots(); return {npc:shop.npc, n:(shop.items||[]).length, prices:(shop.items||[]).map(i=>i.price), open:op, b1:b1, b2:b2, lumen:p.lumen, tele:p.teleportScrolls, ret:p.returnScrolls};})()""")
    ok('L11_scroll_shop_6_buy', sc.get('n') == 6 and sc.get('prices') == [40, 100, 30000, 30000, 40000, 50000] and sc.get('open') and (sc.get('b1') or {}).get('ok') and (sc.get('b2') or {}).get('ok') and sc.get('tele') == 1 and sc.get('ret') == 1 and sc.get('lumen') == 199860,
       {'npc': (sc.get('npc') or {}).get('name'), 'prices': sc.get('prices'), 'lumen': sc.get('lumen'), 'tele': sc.get('tele'), 'ret': sc.get('ret')})
    pg.evaluate("(()=>{try{ window.__JIU3D__.v5610.closeShop(); }catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    pn = pg.evaluate("""(()=>{const A=window.__JIU3D__; const b=Array.from(document.querySelectorAll('button')).find(b=>/지휘/.test(b.textContent||'')); if(b) b.click(); return !!b;})()""")
    pg.wait_for_timeout(700)
    pnl = pg.evaluate("""(()=>{const el=document.getElementById('ccBody'); const rst=document.getElementById('v5629Restock'); const btn=rst?rst.querySelector('[data-v5629-restock="red"][data-dir="1"]'):null; const before=btn?document.getElementById('v5629Rst_red').textContent:null; if(btn) btn.click(); const after=btn?document.getElementById('v5629Rst_red').textContent:null; return {open: !!(el&&el.offsetParent!==null), onboard: !!(el && /첫 출발|출발 세팅|ob-apply|온보딩/i.test(el.innerText)), rows: rst?rst.querySelectorAll('[data-v5629-restock]').length:0, before, after, cfg: window.__JIU3D__.v5629.cmd().restockCfg};})()""")
    ok('L12_command_panel_no_onboard_restock6', pn and pnl.get('open') and pnl.get('onboard') is False and pnl.get('rows') == 12 and pnl.get('before') == '50' and pnl.get('after') == '55' and (pnl.get('cfg') or {}).get('red') == 55,
       {k: pnl.get(k) for k in ('open', 'onboard', 'rows', 'before', 'after')})
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll();}catch(e){} return 1;})()")
    # L13 대화팩 + 말풍선 CSS + 보스 레벨표
    dl = pg.evaluate("""(()=>{const A=window.__JIU3D__; const L=window.JIU3D_LEADER_DIALOGUE_PACK, P=window.JIU3D_PARTY_DIALOGUE_PACK; const b=A.v5629.bubble('leader','kill'); const css=A.v5629.bubbleCss(); const boss=A.v5629.bossLevel('morgas_boss'); const k=A.v5629.bossLevel('kartoon'); return {L:L.meta.totalLines, P:P.meta.totalLines, text:(b.lastText||'').slice(0,40), css:css, boss:{lv:boss.lv, atk:boss.atk, applied:boss.applied}, kartoon:{lv:k.lv, applied:k.applied}};})()""")
    ok('L13_dialogue_packs_bubblecss_bossLv', dl.get('L') == 237 and dl.get('P') == 392 and len(dl.get('text') or '') > 4 and (dl.get('css') or {}).get('maxWidth') == '280px' and (dl.get('boss') or {}).get('lv') == 39 and (dl.get('boss') or {}).get('atk') == 30 and (dl.get('kartoon') or {}).get('lv') == 20,
       {'L': dl.get('L'), 'P': dl.get('P'), 'css': dl.get('css'), 'boss': dl.get('boss'), 'kartoon': dl.get('kartoon')})
    pg.screenshot(path=f'{OUT}/live_v5629.png')


with sync_playwright() as p:
    c = None; last = None
    for k in range(3):
        try:
            c = p.chromium.launch(headless=True, args=GL)
            ctx = c.new_context(viewport={'width': 763, 'height': 570}, device_scale_factor=1)
            ctx.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
            pg = boot_live(ctx); run(pg)
            last = None; break
        except Exception as e:
            last = str(e)[:300]; print('  (retry %d/3: %s)' % (k + 1, last), flush=True); time.sleep(1.5)
        finally:
            try: c and c.close()
            except Exception: pass
    if last: ok('L14_run_completed', False, last)

    errs_now = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]
    ok('L14_console_errors_0', len(errs_now) == 0, errs_now[:5])
    ok('L15_http_404_0', len(badr) == 0, badr[:5])

checks = R['checks']
R['total'] = len(checks); R['passed'] = sum(1 for c in checks.values() if c['ok']); R['pass'] = R['passed'] == R['total']
R['sha_match'] = bool(checks.get('L01_live_index_v5629_sha_match', {}).get('ok'))
R['failed'] = [k for k, v in checks.items() if not v['ok']]
json.dump(R, open(f'{OUT}/live_v5629_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['pass'], R['passed'], '/', R['total'], 'FAILED', R['failed'])
