#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.31 — 라이브(GitHub Pages) 검증 (LIVEPASS)."""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_31'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None: (PASS if prev['ok'] else FAIL)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:280])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def save_report():
    R['summary'] = {'pass': PASS[0], 'fail': FAIL[0], 'livepass': FAIL[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S')}
    json.dump(R, open(f'{OUT}/live_v5631_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# L01 Pages 전파 대기 · index sha 일치
idx_b = None; served_sha = None
for i in range(90):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.31' in b and served_sha == local_sha: idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5631_sha_match', idx_b is not None and served_sha == local_sha,
   {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0)})

# L02 자산 200
assets = ['assets/maps/island_v2/walkable_mask.png?v=5631', 'assets/maps/silver_v4/walkable_mask.png?v=5631',
          'assets/fullbody_2d/fb_bella_cutout.webp?v=5631', 'assets/fullbody_2d/fb_kaien_cutout.webp?v=5631', 'assets/fullbody_2d/fb_arin_cutout.webp?v=5631',
          'assets/icons/leg_shadow_summon.webp?v=5631', 'assets/icons/leg_meteor.webp?v=5631', 'assets/icons/rare_chain_lightning.webp?v=5631',
          'assets/icons/magic_scorch.webp?v=5631', 'assets/icons/magic_steel_vortex.webp?v=5631', 'assets/icons/epic_judgment_drop.webp?v=5631', 'assets/icons/rare_holy_slash.webp?v=5631',
          'assets/vfx/common_smash_sheet_4x4.webp', 'assets/vfx/common_shadow_dagger_sheet_4x4.webp', 'assets/vfx/common_piercing_arrow_sheet_4x4.webp',
          'assets/vfx/common_fireball_sheet_4x4.webp', 'assets/vfx/common_piercing_thrust_sheet_4x4.webp', 'assets/vfx/magic_steel_vortex_sheet_4x4.webp',
          'assets/vfx/magic_twin_dagger_sheet_4x4.webp', 'assets/vfx/magic_precision_shot_sheet_4x4.webp', 'assets/vfx/magic_scorch_sheet_4x4.webp', 'assets/vfx/magic_whirl_spear_sheet_4x4.webp',
          'assets/town_npcs_data.js', 'assets/cathedral_2d_v5614.js', 'assets/jiu3d_hero_stories_ui.js', 'assets/jiu3d_hideout_v5617.js', 'names_800.json',
          'shots_v5_6_31/v5_6_31_board.png', 'shots_v5_6_31/metrics_v5631.json']
bad = []
for a in assets:
    try:
        st, b = fetch(BASE + a)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6]})

# L03 변경 자산 sha 일치
sha_list = ['index.html', 'assets/maps/island_v2/walkable_mask.png', 'assets/maps/silver_v4/walkable_mask.png',
            'assets/fullbody_2d/fb_bella_cutout.webp', 'assets/fullbody_2d/fb_kaien_cutout.webp', 'assets/fullbody_2d/fb_arin_cutout.webp',
            'assets/icons/leg_shadow_summon.webp', 'assets/town_npcs_data.js', 'assets/vfx/magic_scorch_sheet_4x4.webp']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel + '?cb=' + str(int(time.time() * 1000)))
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1]] = (ls == ss); sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# L04 슬림 — 이전 shots(v5_6_30) 제거 · _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_30/v5_6_30_board.png', 'shots_v5_6_30/v5_6_30_final_report.md', 'shots_v5_6_31/_work/patch_5631.py', 'shots_v5_6_31/backup/index_before_v5631.html']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 라이브 브라우저 — 페이지 A(통합 L05~L10) · 페이지 B(③ 백은 성채 L12) · 페이지 C(① 고발 동굴→보스룸 L11) 분리 (상호 상태 오염 0)
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

with sync_playwright() as p:
    br = p.chromium.launch(headless=True, args=GL)

    def new_page(tag):
        ctx = br.new_context(viewport={'width': 1280, 'height': 720})
        pg = ctx.new_page(); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", tag)
        pg.wait_for_timeout(500)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1200)
        closedN = 0
        for _ in range(40):
            if pg.evaluate("window.__JIU3D__.trailerInfo().open"):
                closedN = 0
                pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(320)
            else:
                closedN += 1; pg.wait_for_timeout(260)
                if closedN >= 4: break
        pg.wait_for_timeout(400)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(400)
        return ctx, pg

    # ── 페이지 A: 통합 L05~L10 ──
    ctxA, pg = new_page('live')
    ev = lambda js, arg=None: pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    ev("(()=>{const A=window.__JIU3D__; try{A.debugTeleportZone('mushroom');}catch(e){} return 1;})()"); pg.wait_for_timeout(1300)

    info = ev("window.__JIU3D__.v5631.info()")
    v27 = ev("(()=>{const i=window.__JIU3D__.v5627.info(); return {ver:i.iconVer, ks:i.ksIconImg};})()")
    loaded_icons = ev("""(async()=>{const A=window.__JIU3D__; const cat=A.v5631.catalog(); const urls=Array.from(new Set(cat.map(s=>s.icon))); let okN=0;
      const load=u=>new Promise(res=>{const im=new Image(); im.onload=()=>res(im.naturalWidth>0); im.onerror=()=>res(false); im.src=u;});
      for(const u of urls) if(await load(u)) okN++; return {n:urls.length, ok:okN};})()""")
    title = ev("document.title"); badge = ev("(document.querySelector('.hud-badge')||{}).textContent||''")
    ok('L05_boot_v5631_info',
       info.get('version') == 'v5.6.31' and 'v5.6.31' in title and 'v5.6.31' in badge and info.get('catalog') == 42 and info.get('byTier', {}).get('legend') == 9
       and v27.get('ver') == '5631' and sum(1 for f in info['flipbooks'] if f['loaded']) == 10 and loaded_icons['ok'] == loaded_icons['n']
       and all(v['count'] >= 1 for v in info['booksOwned'].values()) and bool(info.get('booksGranted')),
       {'v': info.get('version'), 'title': title[:40], 'catalog': info.get('catalog'), 'byTier': info.get('byTier'), 'iconVer': v27.get('ver'), 'icons': loaded_icons, 'flips': sum(1 for f in info['flipbooks'] if f['loaded']), 'bookZero': [k for k, v in info['booksOwned'].items() if v['count'] < 1][:4]})
    save_report()

    ev("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(500)
    ev("document.querySelector('#gearWheel .gw-sk[data-idx=\"0\"]').click()"); pg.wait_for_timeout(450)
    cs0 = ev("window.__JIU3D__.v5631.codexState()")
    chips = ev("Array.from(document.querySelectorAll('#v5631Codex .v5631-chip')).map(c=>c.innerText)")
    ev("document.querySelector('#v5631Codex [data-v5631-tier=\"all\"]').click()"); pg.wait_for_timeout(400)
    cs_all = ev("window.__JIU3D__.v5631.codexState()")
    ev("document.querySelector('#v5631Codex [data-v5631-tier=\"legend\"]').click()"); pg.wait_for_timeout(400)
    ev("document.querySelector('#v5631Codex [data-v5631-skill=\"leg_shadow_summon\"]').click()"); pg.wait_for_timeout(400)
    det = ev("(document.querySelector('#v5631Codex [data-v5631-detail]')||{}).innerText||''")
    btn = ev("(()=>{const b=document.querySelector('#v5631Codex [data-v5631-detail] .v5631-btn'); return b?{txt:b.innerText,dis:!!b.disabled}:null;})()")
    meas = ev("window.__JIU3D__.v5629.measure()")
    ok('L06_codex_all_grades_mine_filter',
       cs0.get('tier') == 'mine' and cs0.get('rows') == 15 and cs0.get('chips') == 8 and cs_all.get('rows') == 42 and '일어나라' in det and btn and btn.get('dis') is True and '마법사·세이렌' in (btn.get('txt') or '')
       and not any(meas.get(k) for k in ['slotOverlaps', 'skillSlotOverlaps', 'detailHitsSkill', 'detailHitsSlot', 'skillHitsSlot', 'skillHitsStats']),
       {'default': cs0, 'chips': chips, 'all': cs_all.get('rows'), 'btn': btn, 'measure_overlaps': sum(len(meas.get(k) or []) for k in ['slotOverlaps', 'skillSlotOverlaps', 'detailHitsSkill', 'detailHitsSlot', 'skillHitsSlot', 'skillHitsStats'])})
    save_report()

    ev("(()=>{const A=window.__JIU3D__; return A.v5626.setLeaderKey('seiren');})()"); pg.wait_for_timeout(1500)
    ev("document.querySelector('#gearWheel .gw-close').click()"); pg.wait_for_timeout(350)
    ev("window.__JIU3D__.debugOpenWheel()"); pg.wait_for_timeout(450)
    ev("document.querySelector('#gearWheel .gw-sk[data-idx=\"0\"]').click()"); pg.wait_for_timeout(450)
    rows_seiren = ev("Array.from(document.querySelectorAll('#v5631Codex .v5631-row')).map(r=>r.dataset.v5631Skill)")
    ev("document.querySelector('#v5631Codex [data-v5631-skill=\"leg_shadow_summon\"]').click()"); pg.wait_for_timeout(450)
    ev("(()=>{const b=document.querySelector('#v5631Codex [data-v5631-detail] [data-v5631-learn]'); if(b) b.click(); return !!b;})()"); pg.wait_for_timeout(600)
    sl = ev("(()=>{const A=window.__JIU3D__; return {learned:A.v5631.learnedOf('karina').learned, slots:A.v5631.slots('karina').map(s=>({id:s.id,kind:s.kind})), defs:A.v5631.defs('karina').map(d=>d.id), hasOld:document.body.innerText.indexOf('그림자 비기')>=0, bookLeft:A.v5631.bookCount('book_shadow_raise')};})()")
    ok('L07_seiren_shadow_summon_learn_codex',
       len(rows_seiren) == 15 and 'leg_shadow_summon' in rows_seiren and 'leg_shadow_summon' in sl['learned'] and any(s['id'] == 'leg_shadow_summon' and s['kind'] == 'ready' for s in sl['slots'])
       and 'leg_shadow_summon' in sl['defs'] and sl['hasOld'] is False and sl['bookLeft'] == 0,
       {'mine_rows': len(rows_seiren), 'learned': sl['learned'], 'slots': sl['slots'], 'hasOldName': sl['hasOld']})
    save_report()

    try: ev("document.querySelector('#gearWheel .gw-close').click()")
    except Exception: pass
    pg.wait_for_timeout(300)
    ev("window.__JIU3D__.debugOpenSheet('bag')"); pg.wait_for_timeout(500)
    ev("document.querySelector('[data-bagtab=\"books\"]').click()"); pg.wait_for_timeout(500)
    bag = ev("(()=>{const tabs=Array.from(document.querySelectorAll('#sheetTabs [data-bagtab]')).map(b=>b.innerText); const rows=document.querySelectorAll('.v5631-brow').length; return {tabs, rows};})()")
    ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp('arin'); V.setParty([c.id]); A.state.bagWearer=c.id; return c.id;})()"); pg.wait_for_timeout(1600)
    ev("window.__JIU3D__.debugOpenSheet('bag')"); pg.wait_for_timeout(400)
    ev("document.querySelector('[data-bagtab=\"books\"]').click()"); pg.wait_for_timeout(500)
    ev("(()=>{const chips=Array.from(document.querySelectorAll('#sheetBody .chip')); const c=chips.find(x=>x.innerText.indexOf('아린')>=0); if(c) c.click(); return !!c;})()"); pg.wait_for_timeout(500)
    clicked = ev("(()=>{const b=document.querySelector('.v5631-brow [data-v5631-book=\"book_s_new_chain_lightning\"]'); if(!b) return false; b.click(); return true;})()"); pg.wait_for_timeout(600)
    ar = ev("(cid=>{const A=window.__JIU3D__; return {cid, learned:A.v5631.learnedOf(cid).learned, slots:A.v5631.slots(cid).map(s=>s.id), chainBook:A.v5631.bookCount('book_s_new_chain_lightning'), canGS:A.v5631.canLearn(cid,'leg_shadow_summon').can};})(window.__JIU3D__.state.bagWearer)")
    ok('L08_bag_skillbook_tab_learn',
       any('스킬북' in t for t in bag['tabs']) and bag['rows'] == 56 and clicked and 'new_chain_lightning' in ar['learned'] and ar['chainBook'] == 0 and 'new_chain_lightning' in ar['slots'] and ar['canGS'] is True,
       {'tabs': bag['tabs'], 'rows': bag['rows'], 'clicked': clicked, 'arin': ar})
    save_report()

    ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); A.v5629.killAll(); const u=V.unitOf('arin'); A.v5629.spawnExact('slime', u.x+1.2, u.z); return 1;})()"); pg.wait_for_timeout(200)
    cast1 = ev("(cid=>{const A=window.__JIU3D__; const r=A.v5631.castNow(cid, 'new_scorch'); return {ok:r.ok, lc:r.lastCast?{name:r.lastCast.name, hits:r.lastCast.hits.length, flip:r.lastCast.flip, radius:r.lastCast.radius}:null, fx:A.v5630.fx().filter(f=>f.type==='flip').map(f=>({sheet:f.sheet,sizeWu:f.sizeWu}))};})(window.__JIU3D__.state.bagWearer)")
    ev("window.__JIU3D__.v5630.freeze(false)")
    ok('L09_shared_skill_cast_flipbook', bool(cast1.get('ok')) and cast1.get('lc') and cast1['lc']['name'] == '작열' and any(f['sheet'] == 'v5631_new_scorch' for f in cast1.get('fx', [])), cast1)
    save_report()

    sc = ev("(()=>{const V=window.__JIU3D__.v5631; return {up:V.shadowScale(30,20), cap:V.shadowScale(30,10), down:V.shadowScale(20,24), floor:V.shadowScale(20,40)};})()")
    ev("window.__JIU3D__.debugSetLevel(20, 'karina')")
    shd = ev("""(()=>{const A=window.__JIU3D__; const V=A.v5631; A.v5630.freeze(true); V.clearShadowUnits(); A.v5629.killAll();
      V.setShadowMem({kind:'slime', name:'슬라임', lv:10, atk:30, hpMax:100, at:Date.now(), map:A.state.map});
      const u=A.v5630.unitOf('seiren'); A.v5629.spawnExact('slime', u.x+0.9, u.z+0.1);
      const r=V.castNow('karina', 'leg_shadow_summon'); const l=r.lastShadow||{};
      A.v5629.killAll(); const b=A.v5629.spawnExact('goblin', u.x+1.0, u.z); const hp0=b?Math.round(b.hp):null;
      const units=V.stepShadow(0.05, 40); A.v5630.freeze(false);
      return {mul:l.mul, eff:l.effectivePct, diff:l.diff, stats:l.stats, units:units, hits:units[0]?units[0].hits:0, hp0:hp0};})()""")
    ok('L10_shadow_summon_level_scaling',
       sc['up']['mul'] == 1.32 and sc['cap']['capped'] is True and sc['cap']['mul'] == 1.43 and abs(sc['down']['mul'] - 0.924) < 0.002 and sc['floor']['floorHit'] is True and sc['floor']['mul'] == 0.44
       and shd['mul'] == 1.32 and shd['stats']['atk'] == 40 and shd['stats']['hpMax'] == 132 and len(shd['units']) == 1 and shd['hits'] >= 1,
       {'scale': {k: {kk: sc[k][kk] for kk in ['mul', 'effectivePct', 'capped', 'floorHit']} for k in sc}, 'cast': {'mul': shd['mul'], 'stats': shd['stats'], 'hits': shd['hits'], 'unit': shd['units'][0] if shd['units'] else None}})
    save_report()
    try: ctxA.close()
    except Exception: pass

    # ── 페이지 C: P0 ① 고블린 동굴 입구 → boss_island 실보행 ──
    ctxC, pg = new_page('livec')
    ev = lambda js, arg=None: pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return A.switchMap('island');})()"); pg.wait_for_timeout(4500)
    ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); try{A.debugSetParty([]);}catch(e){} return A.v5626.setLeaderKey('seiren');})()"); pg.wait_for_timeout(1200)
    ev("window.__JIU3D__.v5631.warpUV(0.18572, 0.55577)"); pg.wait_for_timeout(900)
    st0 = ev("(()=>{const A=window.__JIU3D__; const p=A.v5631.portal().pos; const wm=A.v5631.worldToMask(p.x,p.z); let badN=0; for(let dz=-1.5;dz<=1.5;dz+=0.5) for(let dx=-1.5;dx<=1.5;dx+=0.5) if(A.v5631.walkBlockedAt(p.x+dx,p.z+dz)) badN++; return {portal:p, wm:wm, openNear: badN===0, blockedN: badN};})()")
    ev("window.__JIU3D__.v5631.autoMoveBossRoom()")
    passed = False; modal = False; t0 = time.time(); dmin = 999
    while time.time() - t0 < 110:
        pg.wait_for_timeout(2000)
        cur = ev("""(()=>{const A=window.__JIU3D__; const u=A.v5630.unitOf('seiren'); const p=A.v5631.portal().pos; const mi=(A.v5613&&A.v5613.modalInfo)?A.v5613.modalInfo():null;
          return {map:A.state.map, dist:(u&&p)?+Math.hypot(u.x-p.x,u.z-p.z).toFixed(2):null, modal: mi&&mi.options?mi.options.map(o=>o.key):null};})()""")
        if cur['dist'] is not None: dmin = min(dmin, cur['dist'])
        if cur['map'] == 'boss_island': passed = True; break
        if cur['modal'] and 'enter' in cur['modal']:
            modal = True
            pg.wait_for_timeout(300); pg.screenshot(path=f'{OUT}/live_v5631_portal_decision.png')
            ev("window.__JIU3D__.v5613.clickOption('enter')")
            for _ in range(15):
                pg.wait_for_timeout(1000)
                if ev("window.__JIU3D__.state.map") == 'boss_island': passed = True; break
            break
    pg.wait_for_timeout(800)
    pg.screenshot(path=f'{OUT}/live_v5631.png')
    ok('L11_p0_goblin_cave_portal_walk_pass', bool(st0.get('openNear')) and modal and passed,
       {'portal_mask_val': st0['wm'].get('val'), 'portal_blocked': st0['wm'].get('blocked'), 'open_near_3wu': st0['openNear'], 'blocked_n': st0.get('blockedN'), 'modal': modal, 'passed': passed, 'min_dist': dmin, 'elapsed': round(time.time() - t0, 1)})
    try: ctxC.close(); br.close()
    except Exception: pass

# ── 전용 신선 브라우저: P0 ③ 백은의 성채 (king bugbear HP bar / minimap pins / NPC) ──
with sync_playwright() as p:
    br2 = p.chromium.launch(headless=True, args=GL)
    ctx2 = br2.new_context(viewport={'width': 1280, 'height': 720})
    pg2 = ctx2.new_page(); pg2.set_default_timeout(120000)
    pg2.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg2.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg2.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg2.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg2.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg2.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'liveb')
    pg2.wait_for_timeout(500)
    if pg2.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg2.click('#btnNameStart')
    pg2.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg2.wait_for_timeout(1400)
    pg2.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg2.wait_for_timeout(600)
    pg2.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg2.wait_for_timeout(400)
    ev2 = lambda js, arg=None: pg2.evaluate(js, arg) if arg is not None else pg2.evaluate(js)
    ev2("(()=>{const A=window.__JIU3D__; return A.switchMap('silver_citadel');})()"); pg2.wait_for_timeout(2500)
    bwait = 0
    while bwait < 14 and not ev2("(window.__JIU3D__.v5631.bossBarInfo().bosses||[]).length"):
        pg2.wait_for_timeout(1500); bwait += 1
    nw = ev2("(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const info=A.v5631.bossBarInfo(); const u=A.v5630.unitOf(A.v5631.learnedOf('karina').key)||{x:0,z:0}; const b=(info.bosses||[])[0]; return {shown:el.className.indexOf('show')>=0, bosses:info.bosses||[], pins:A.state.v5631BossPins||[], dist:b?+Math.hypot(b.x-u.x,b.z-u.z).toFixed(1):null};})()")
    b0 = (nw.get('bosses') or [{}])[0]
    ev2("(b=>{const A=window.__JIU3D__; A.v5630.warp(b.x - 1.5, b.z + 2.2); const st=document.createElement('style'); st.id='v5631capHide'; st.textContent='#miniStatus,#miniStatusComp,.ms-wrap,#hintBar,#ragHint,#storyHint{display:none !important;}'; document.head.appendChild(st); return 1;})", b0); pg2.wait_for_timeout(800)
    near = ev2("""(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const hp=document.getElementById('hudParty'); const host=hp?hp.closest('.hud')||hp:null;
      const br=el.getBoundingClientRect(), hr=hp?hp.getBoundingClientRect():null, hlr=host?host.getBoundingClientRect():null;
      const ov=(a,b)=>{ if(!a||!b) return 0; const x0=Math.max(a.left,b.left), y0=Math.max(a.top,b.top), x1=Math.min(a.right,b.right), y1=Math.min(a.bottom,b.bottom); return (x1<=x0||y1<=y0)?0:Math.round((x1-x0)*(y1-y0)/(a.width*a.height)*1000)/10; };
      return {shown:el.className.indexOf('show')>=0, cls:el.className, name:document.getElementById('bossBarName').textContent, lv:document.getElementById('bossBarLv').textContent, ovParty:ov(br,hr), ovHud:ov(br,hlr), pins:(A.state.v5631BossPins||[]).map(p=>({name:p.name,x:p.x,y:p.y}))};})()""")
    pg2.screenshot(path=f'{OUT}/live_v5631_bossbar.png')
    npc = ev2("window.__JIU3D__.v5630.npcs().map(n=>({role:n.role, name:n.name, nameplate:n.nameplate}))")
    npc_ok = set([(n['role'], n['name']) for n in npc]) == set([('potion', '엘레나'), ('skillbook', '비비안'), ('scroll', '아린'), ('weapon', '마르쿠스')])
    ok('L12_p0_king_bugbear_hpbar_minimap_pins_npc',
       nw['shown'] is False and len(nw.get('bosses') or []) >= 1 and len(nw.get('pins') or near.get('pins') or []) >= 2 and near['shown'] is True and near['name'] == '킹 버그베어' and near['lv'] == 'Lv.43'
       and near['ovParty'] == 0 and near['ovHud'] == 0 and npc_ok,
       {'bwait': bwait, 'nw_shown': nw['shown'], 'bosses': [(b.get('name'), b.get('lv')) for b in nw['bosses'][:3]], 'pins': [(p.get('name'), p.get('x'), p.get('y')) for p in (nw.get('pins') or near.get('pins') or [])[:3]], 'near': near, 'npc': [(n['role'], n['name']) for n in npc]})
    save_report()
    ok('L13_live_console_errors_404_zero', len(errs) == 0 and len(badr) == 0, {'errors': errs[:5], 'bad': badr[:5]})
    save_report()
    try: ctx2.close(); br2.close()
    except Exception: pass

save_report()
print('LIVE_DONE', json.dumps(R['summary'], ensure_ascii=False), f'pass={PASS[0]} fail={FAIL[0]}')
