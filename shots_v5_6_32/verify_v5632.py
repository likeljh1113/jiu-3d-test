#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.32 통합 검증 — P0 설정버튼 · P0 예배당 마스크 · 루멘 던전 1~5층 · 신규 몹 4종 · HIT/MISS · 밸런스 · 링 제거 · 보스쿨타임 · 망각의 주문서 · 감상 카리나."""
import sys, os, json, time, hashlib, math
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '_work'))
from harness import *
from PIL import Image, ImageDraw

PAGES = sys.argv[1] if len(sys.argv) > 1 else 'ABCDE'
import numpy as np

RAW = f'{ROOT}/shots_v5_6_32/raw'
os.makedirs(RAW, exist_ok=True)
RB = f'{ROOT}/shots_v5_6_32/raw/before'
os.makedirs(RB, exist_ok=True)
M = {}
CHK = {}

try:
    _old = json.load(open(f'{ROOT}/shots_v5_6_32/metrics_v5632.json', encoding='utf-8'))
    M.update(_old); CHK.update(_old.get('checks', {}))
except Exception:
    pass


def ok(name, cond, detail=None):
    CHK[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:260])), flush=True)


def save():
    M['checks'] = CHK
    M['summary'] = {'pass': sum(1 for v in CHK.values() if v['ok']), 'fail': sum(1 for v in CHK.values() if not v['ok'])}
    json.dump(M, open(f'{ROOT}/shots_v5_6_32/metrics_v5632.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


def dbg_boot(pg, port):
    pg.goto(f'http://127.0.0.1:{port}/index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'verify5632')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1500)
    n = 0
    for _ in range(40):
        if pg.evaluate("window.__JIU3D__.trailerInfo().open"):
            n = 0; pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(320)
        else:
            n += 1; pg.wait_for_timeout(240)
            if n >= 4: break
    pg.wait_for_timeout(500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)


with sync_playwright() as p:
    httpd = start_server(port=8977)
    br = p.chromium.launch(headless=True, args=GL)

    def new_page():
        ctx = br.new_context(viewport={'width': 1280, 'height': 720})
        pg = ctx.new_page(); pg.set_default_timeout(90000)
        errs, bad = [], []
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        dbg_boot(pg, 8977)
        return ctx, pg, errs, bad

    if 'A' in PAGES:
        # ════════════════════════ PAGE A — 버전·설정·HIT·밸런스·성향·무기제한·링·MISS ════════════════════════
        ctxA, pgA, errsA, badA = new_page()
        ev = pgA.evaluate
        try:
            ver = ev("window.__JIU3D__.v5632.info()")
            M['version'] = ver
            ok('A01_version_v5632', ver['version'] == 'v5.6.32' and 'v5.6.32' in ver['title'] and 'v5.6.32' in (ver['badge'] or ''), ver)

            # ── P0 설정 버튼: 실제 마우스 클릭 오픈 ──
            sh = ev("window.__JIU3D__.v5632.settingsHit()")
            M['settingsHit'] = sh
            pgA.mouse.click(sh['rect']['x'] + sh['rect']['w'] / 2, sh['rect']['y'] + sh['rect']['h'] / 2)
            pgA.wait_for_timeout(600)
            sheet1 = ev("window.__JIU3D__.state.sheet")
            bodyTxt = ev("(document.getElementById('sheetBody')||{}).innerText||''")
            pgA.screenshot(path=f'{RAW}/v5632_01_settings_open.png')
            ok('A02_p0_settings_btn_click_opens', bool(sh['isBtn']) and sheet1 == 'settings' and len(bodyTxt) > 30, {'hit': sh, 'sheet': sheet1, 'bodyLen': len(bodyTxt)})
            ev("window.__JIU3D__.debugCloseAll()"); pgA.wait_for_timeout(300)

            # ── HIT 표기: 미니 상태창 + D안 휠 ──
            hitUi = ev("window.__JIU3D__.v5632.hitUi()")
            ev("window.__JIU3D__.debugOpenWheel()"); pgA.wait_for_timeout(700)
            hitUi2 = ev("window.__JIU3D__.v5632.hitUi()")
            M['hitUi'] = {'mini': hitUi, 'wheel': hitUi2}
            pgA.screenshot(path=f'{RAW}/v5632_02_gearwheel_hit.png')
            ev("(()=>{const b=document.querySelector('#gearWheel .gw-close'); if(b) b.click(); return 1;})()"); pgA.wait_for_timeout(300)
            ok('A03_hit_icon_mini_status', hitUi['hitIconLoaded'] and 'stat_hit_512.webp' in (hitUi['hitIconSrc'] or ''), hitUi)
            ok('A04_hit_icon_wheel_atk_def_hit_hp', hitUi2['wheelHasHit'] and hitUi2['wheelIconLoaded'] and 'HIT' in (hitUi2['wheelSumText'] or ''), hitUi2)

            # ── MISS 공식 표 (리니지W식 레벨 차 + HIT) ──
            hc = ev("(()=>{const V=window.__JIU3D__.v5632; return {g0:V.hitChance(10,10,0), g1:V.hitChance(10,11,0), g2:V.hitChance(10,12,0), g5:V.hitChance(10,15,0), g10:V.hitChance(10,20,0), g15:V.hitChance(10,25,0), g15hit20:V.hitChance(10,25,20), g5hit10:V.hitChance(10,15,10), up:V.hitChance(30,10,0)};})()")
            M['hitChance'] = hc
            ok('A05_miss_formula_table',
               hc['g0'] == 100 and hc['g1'] == 98 and hc['g2'] == 95 and abs(hc['g5'] - 75) < 0.1 and abs(hc['g10'] - 45) < 0.1 and abs(hc['g15'] - 30) < 0.1
               and hc['g15hit20'] == 80 and hc['g5hit10'] == 100 and hc['up'] == 100, hc)

            # ── 보스 밸런스 ──
            bd = {b['kind']: b for b in ev("window.__JIU3D__.v5632.bossDefs()") if b}
            M['bossDefs'] = bd
            expected = {'morgas_boss': (33, 62, 0.66), 'goblin_chieftain': (17, 36, None), 'kartoon': (20, 40, None), 'king_bugbear': (43, 88, None), 'death_knight': (60, 115, None), 'balrog': (62, 155, None)}
            b_ok = True; b_det = {}
            for k, (lv, atk, spd) in expected.items():
                e = bd.get(k) or {}
                good = e.get('atk') == atk and e.get('formula', {}).get('lv') == lv and (spd is None or abs(e.get('speed', 0) - spd) < 1e-9)
                b_det[k] = {'lv': e.get('formula', {}).get('lv'), 'atk': e.get('atk'), 'speed': e.get('speed'), 'ok': good}
                b_ok = b_ok and good
            ok('A06_boss_balance', b_ok, b_det)

            # ── 성향 evadeAdd · aspdPts 반영 ──
            tr0 = ev("window.__JIU3D__.v5632.traitsAudit('karina')")
            tr1 = ev("window.__JIU3D__.v5632.setTrait('karina','restless')")
            trA = ev("window.__JIU3D__.v5632.traitsAudit('karina')")
            ev("(id=>window.__JIU3D__.v5632.setTrait('karina', id))('" + str(tr0.get('trait') or 'brave') + "')")
            M['traits'] = {'before': tr0, 'after': tr1, 'audit': trA}
            ok('A07_traits_evadeAdd_aspdPts',
               tr1 is not None and tr1.get('trait') == 'restless' and abs(tr1.get('evade', 0) - (tr0.get('evade', 0) + 1)) < 1e-6
               and tr1.get('delay', 9) < tr0.get('delay', 0) - 0.005, {'trait': tr1, 'evade0': tr0.get('evade'), 'delay0': tr0.get('delay')})

            # ── 직업별 무기 제한 ──
            wt = ev("window.__JIU3D__.v5632.weaponTable()")
            M['weaponTable'] = wt
            comps = ev("(()=>{const A=window.__JIU3D__; const out=[]; try{ for(const c of (A.state.comps||[])){} }catch(e){} return out; })()")
            # 클래스 대표 구성: 리더(검성) + 카리나(네크로) + 세이렌
            wp = ev("""(()=>{
              const V=window.__JIU3D__.v5632;
              const cases=[['karina','낡은 철검'],['karina','녹슨 사냥꾼의 활'],['karina','초보 마법사의 지팡이'],['karina','붉은 기사의 대검'],['karina','오리하루콘 단검']];
              const out={};
              for(const [cid,nm] of cases){ const r=V.weaponAllowed(cid,{slot:'weapon',name:nm}); out[nm]=r?{group:r.group, aff:r.aff, allowed:r.allowed}:null; }
              return out;
            })()""")
            M['weaponAllowed_karina'] = wp
            eq1 = ev("window.__JIU3D__.v5632.equipTest('karina','녹슨 사냥꾼의 활')")
            eq2 = ev("window.__JIU3D__.v5632.equipTest('karina','낡은 철검')")
            M['equipTest'] = {'bow': eq1, 'sword': eq2}
            ok('A08_weapon_class_restriction',
               wp['낡은 철검']['allowed'] is True and wp['녹슨 사냥꾼의 활']['allowed'] is False and wp['초보 마법사의 지팡이']['allowed'] is False
               and wp['붉은 기사의 대검']['allowed'] is True and wp['오리하루콘 단검']['allowed'] is False
               and eq1.get('ok') is False and eq1.get('reason') == 'job_weapon' and eq2.get('ok') is not False,
               {'allowed': wp, 'equipBow': eq1, 'equipSword': eq2})

            # ── 전역 링 제거: 소환·등장 FX + 오라 후 scene 링 0 ──
            ev("window.__JIU3D__.state.noSpawn = false")
            ev("(()=>{const A=window.__JIU3D__; const V=A.v5629; const u=A.v5630.unitOf('karina'); if(V.spawnExact) V.spawnExact('slime', u.x+1.6, u.z); A.setAuto(true); return 1;})()")
            pgA.wait_for_timeout(2600)
            rings1 = ev("window.__JIU3D__.v5632.ringAudit()")
            fxr = ev("window.__JIU3D__.v5632.fxRingCount()")
            pgA.screenshot(path=f'{RAW}/v5632_03_battle_rings.png')
            ev("(()=>{const A=window.__JIU3D__; try{A.v5629.killAll();}catch(e){} A.setAuto(false); A.state.noSpawn = true; return 1;})()")
            pgA.wait_for_timeout(500)
            ok('A09_floor_ring_removed', len(rings1) == 0 and fxr == 0, {'rings': rings1, 'fxRingCount': fxr})

            # ── MISS 실전 + 레벨 차 피격 증폭 ──
            ev("window.__JIU3D__.v5632.resetMiss()")
            ev("(()=>{const A=window.__JIU3D__; const V=A.v5629; const u=A.v5630.unitOf('karina'); V.spawnExact('morgas_boss', u.x+1.4, u.z); A.setAuto(true); return 1;})()")
            pgA.wait_for_timeout(5200)
            pgA.screenshot(path=f'{RAW}/v5632_04_miss_battle.png')
            ms = ev("window.__JIU3D__.v5632.missStats()")
            M['missStats'] = ms
            ev("(()=>{const A=window.__JIU3D__; try{A.v5629.killAll();}catch(e){} A.setAuto(false); A.state.noSpawn = true; return 1;})()")
            ok('A10_miss_in_battle', (ms.get('missN') or 0) > 0 and ms.get('lastMiss') and ms['lastMiss'].get('chancePct', 100) <= 15, ms)

            la = ev("window.__JIU3D__.v5632.lvAmp(1, 17)")
            la2 = ev("window.__JIU3D__.v5632.lvAmp(17, 17)")
            la3 = ev("window.__JIU3D__.v5632.lvAmp(1, 99)")
            lastAmp = (ms.get('lastLvAmp') or {})
            M['lvAmp'] = {'l1_17': la, 'l17_17': la2, 'l1_99': la3, 'lastLvAmp': lastAmp}
            ok('A11_level_gap_dmg_amp', la['amp'] == 1.96 and la2['amp'] == 1 and la3['amp'] == 2.2, M['lvAmp'])

            # ── 망각의 주문서: 상점 7종 · 스킬 학습→망각 ──
            sc = ev("window.__JIU3D__.v5632.scrollInfo()")
            M['scroll'] = sc
            fg = ev("""(async()=>{
              const A=window.__JIU3D__; const V=A.v5631;
              try{ V.grantAll(); }catch(e){}
              await new Promise(r=>setTimeout(r,600));
              const info=V.info(); const owned=info.booksOwned||{}; let learnedId=null, bookId=null;
              for(const bid of Object.keys(owned)){
                if((owned[bid]||0)<1) continue;
                const r=V.learn('karina', bid);
                if(r && r.ok){ learnedId=r.skillId; bookId=bid; break; }
              }
              return {ownedN:Object.keys(owned).length, learnedId, bookId};
            })()""")
            pgA.wait_for_timeout(600)
            grant = ev("window.__JIU3D__.v5632.grantOblivion(2)")
            fl = ev("window.__JIU3D__.v5632.forgetList('karina')")
            forget_res = None
            if fg.get('learnedId'):
                forget_res = ev("(sid=>window.__JIU3D__.v5632.forget('karina', sid))('" + fg['learnedId'] + "')")
            pgA.wait_for_timeout(400)
            fl2 = ev("window.__JIU3D__.v5632.forgetList('karina')")
            left_scroll = ev("window.__JIU3D__.v5632.scrollInfo().oblivionScrolls")
            M['forget'] = {'learn': fg, 'before': fl, 'result': forget_res, 'after': fl2, 'scrollsLeft': left_scroll}
            ok('A12_oblivion_scroll_shop_7items', any(i['key'] == 'oblivion' for i in sc['shopItems']) and len(sc['shopItems']) == 7, [i['key'] for i in sc['shopItems']])
            before_has = any(x['id'] == fg.get('learnedId') for x in (fl.get('list') or []))
            after_gone = all(x['id'] != fg.get('learnedId') for x in (fl2.get('list') or []))
            ok('A13_oblivion_forget_shared_skill',
               bool(fg.get('learnedId')) and before_has and bool(forget_res) and forget_res.get('ok') is True and after_gone and left_scroll == 1,
               {'learn': fg, 'beforeHas': before_has, 'afterGone': after_gone, 'result': forget_res, 'scrollsLeft': left_scroll})

            M['pageA'] = {'errors': errsA[:10], 'bad': badA[:10]}
            ok('A14_pageA_zero_errors_404', len(errsA) == 0 and len(badA) == 0, {'errs': errsA[:5], 'bad': badA[:5]})
        finally:
            save()
            ctxA.close()

    if 'B' in PAGES:
        # ════════════════════════ PAGE B — 루멘 던전 1~5층 · [던전] · 신규 몹 · 타이머 · 보스쿨타임 ════════════════════════
        ctxB, pgB, errsB, badB = new_page()
        ev = pgB.evaluate
        try:
            bd0 = ev("window.__JIU3D__.v5632.btnDungeon()")
            M['btnDungeon'] = bd0
            ok('B01_shop_btn_replaced_by_dungeon', bd0 and bd0.get('exists') and bd0.get('label') == '던전' and bd0.get('shopExists') is False, bd0)
            pgB.mouse.click(bd0['x'] + bd0['w'] / 2, bd0['y'] + bd0['h'] / 2)
            pgB.wait_for_timeout(600)
            sheet = ev("window.__JIU3D__.state.sheet")
            cards = ev("document.querySelectorAll('.v5632-dcard').length")
            left0 = ev("(document.getElementById('dungeonLeft')||{}).textContent||null")
            pgB.screenshot(path=f'{RAW}/v5632_05_dungeon_sheet.png')
            ok('B02_dungeon_btn_opens_5floor_sheet', sheet == 'dungeon' and cards == 5 and left0 == '60:00', {'sheet': sheet, 'cards': cards, 'left': left0})

            # 레벨업 → 1층 입장 (실클릭)
            ev("(()=>{for(let i=0;i<40;i++){ if(window.__JIU3D__.v5632.dungeon().leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return window.__JIU3D__.v5632.dungeon().leaderLv; })()")
            pgB.wait_for_timeout(400)
            ev("window.__JIU3D__.v5632.openDungeonSheet()"); pgB.wait_for_timeout(400)
            eb = ev("(()=>{const b=document.querySelector('[data-act=\"dungeon-enter\"][data-floor=\"1\"]'); if(!b) return null; const r=b.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,disabled:!!b.disabled}; })()")
            pgB.mouse.click(eb['x'], eb['y'])
            pgB.wait_for_timeout(6500)
            st1 = ev("window.__JIU3D__.v5632.dungeon()")
            ev("window.__JIU3D__.state.noSpawn = false")
            pgB.wait_for_timeout(7000)
            sd = ev("window.__JIU3D__.v5632.spawnDebug()")
            en = ev("window.__JIU3D__.v5626.enemies().slice(0,40).map(e=>e.variant||e.kind)")
            kinds = sorted(set(en))
            pgB.screenshot(path=f'{RAW}/v5632_06_lumen_f1.png')
            M['lumen_f1'] = {'state': st1, 'spawn': sd, 'enemyKinds': kinds, 'enemyN': len(en)}
            ok('B03_lumen_f1_enter_real_click', st1.get('map') == 'lumen_f1' and st1.get('inDungeon') is True, {'map': st1.get('map'), 'leftSec': st1.get('leftSec')})
            ok('B04_lumen_f1_new_3d_mobs_spawn', ('dwarf_raider' in kinds) and ('imp_blacksmith' in kinds) and sd.get('camps') == 34, {'kinds': kinds, 'camps': sd.get('camps'), 'slots': sd.get('slots')})
            d1 = ev("window.__JIU3D__.v5632.dungeon()")
            pgB.wait_for_timeout(4500)
            d2 = ev("window.__JIU3D__.v5632.dungeon()")
            ok('B05_daily_timer_counts_down', d2['leftSec'] < d1['leftSec'] - 2 and d1['leftSec'] < 3600, {'t1': d1['leftSec'], 't2': d2['leftSec']})
            # 포탈 → 2층: 현재 층 portal uv 로 워프
            p1 = ev("window.__JIU3D__.v5632.dungeon().maps[0].portal")
            ev("(uv=>{ const r=window.__JIU3D__.v5631.warpUV(uv[0], uv[1]); return r; })(" + json.dumps([p1['u'], p1['v']]) + ")")
            pgB.wait_for_timeout(5000)
            m2 = ev("window.__JIU3D__.state.map")
            ev("window.__JIU3D__.state.noSpawn = false"); pgB.wait_for_timeout(6500)
            en2 = ev("window.__JIU3D__.v5626.enemies().slice(0,40).map(e=>e.variant||e.kind)")
            k2 = sorted(set(en2))
            pgB.screenshot(path=f'{RAW}/v5632_07_lumen_f2.png')
            M['lumen_f2'] = {'map': m2, 'kinds': k2, 'enemyN': len(en2)}
            ok('B06_portal_f1_to_f2_and_f2_mobs', m2 == 'lumen_f2' and 'lizardman_spearman' in k2, M['lumen_f2'])

            p2 = ev("window.__JIU3D__.v5632.dungeon().maps[1].portal")
            ev("(uv=>window.__JIU3D__.v5631.warpUV(uv[0], uv[1]))(" + json.dumps([p2['u'], p2['v']]) + ")")
            pgB.wait_for_timeout(5000)
            m3 = ev("window.__JIU3D__.state.map")
            ev("window.__JIU3D__.state.noSpawn = false"); pgB.wait_for_timeout(6500)
            en3 = ev("window.__JIU3D__.v5626.enemies().slice(0,40).map(e=>e.variant||e.kind)")
            k3 = sorted(set(en3))
            pgB.screenshot(path=f'{RAW}/v5632_08_lumen_f3.png')
            M['lumen_f3'] = {'map': m3, 'kinds': k3, 'enemyN': len(en3)}
            ok('B07_portal_f2_to_f3_and_f3_mobs', m3 == 'lumen_f3' and 'abyssal_troll' in k3, M['lumen_f3'])

            # 맵 4·5층 로드 확인 (전환만)
            load45 = []
            for mk, pool in [('lumen_f4', 'cursed_knight'), ('lumen_f5', 'ogre')]:
                ev("(mk=>window.__JIU3D__.switchMap(mk))('" + mk + "')")
                pgB.wait_for_timeout(5200)
                ev("window.__JIU3D__.state.noSpawn = false"); pgB.wait_for_timeout(5500)
                enx = ev("window.__JIU3D__.v5626.enemies().slice(0,40).map(e=>e.variant||e.kind)")
                load45.append({'map': ev("window.__JIU3D__.state.map"), 'kinds': sorted(set(enx)), 'ok': pool in enx})
                ev("window.__JIU3D__.state.noSpawn = true")
            M['lumen_f45'] = load45
            ok('B08_lumen_f4_f5_playable', all(x['ok'] for x in load45) and all(x['map'] == ('lumen_f4' if i == 0 else 'lumen_f5') for i, x in enumerate(load45)), load45)

            # 나가기 → 이전 맵 복귀
            ev("window.__JIU3D__.v5632.dungeonLeave()"); pgB.wait_for_timeout(4500)
            mv = ev("window.__JIU3D__.state.map")
            M['leave'] = {'map': mv}
            ok('B09_dungeon_leave_returns', mv == 'island', mv)

            M['pageB'] = {'errors': errsB[:10], 'bad': badB[:10]}
            ok('B10_pageB_zero_errors_404', len(errsB) == 0 and len(badB) == 0, {'errs': errsB[:5], 'bad': badB[:5]})
        finally:
            save()
            ctxB.close()

    if 'C' in PAGES:
        # ════════════════════════ PAGE C — 보스 쿨타임 영구 저장 (respawnAtMs · 새로고침 유지) ════════════════════════
        ctxC, pgC, errsC, badC = new_page()
        ev = pgC.evaluate
        try:
            ev("window.__JIU3D__.switchMap('boss_catacomb')")
            pgC.wait_for_timeout(5200)
            pgC.wait_for_timeout(2500)
            pre = ev("window.__JIU3D__.v5632.respawn()")
            e_in = ev("window.__JIU3D__.v5626.enemies().slice(0,6).map(e=>({k:e.variant||e.kind, lv:e.lv, hp:e.hpMax, atk:e.atk}))")
            M['bossroom_before_kill'] = {'respawn': pre, 'enemies': e_in}
            ok('C01_morgas_boss_lv33_atk62', any(e['k'] == 'morgas_boss' and e['lv'] == 33 and e['atk'] == 62 for e in e_in), e_in)
            ev("window.__JIU3D__.v5629.killAll()")
            pgC.wait_for_timeout(1200)
            r1 = ev("window.__JIU3D__.v5632.respawn()")
            M['bossroom_after_kill'] = r1
            ra = (r1.get('bossRespawnAtMs') or {}).get('boss_catacomb', 0)
            ok('C02_boss_kill_writes_respawnAtMs', ra > 0 and r1.get('roomBossT', 0) > 200, {'respawnAtMs': ra, 'roomBossT': r1.get('roomBossT')})
            # 맵 이동 → 복귀: 쿨타임 유지
            ev("window.__JIU3D__.switchMap('island')"); pgC.wait_for_timeout(3500)
            ev("window.__JIU3D__.switchMap('boss_catacomb')"); pgC.wait_for_timeout(3500)
            r2 = ev("window.__JIU3D__.v5632.respawn()")
            ok('C03_boss_cooldown_survives_map_switch', r2.get('roomBossT', 0) > 200 and (r2.get('bossRespawnAtMs') or {}).get('boss_catacomb', 0) == ra,
               {'roomBossT': r2.get('roomBossT'), 'same': (r2.get('bossRespawnAtMs') or {}).get('boss_catacomb', 0) == ra})
            # 새로고침 → 재진입: 쿨타임 유지
            pgC.goto(f'http://127.0.0.1:8977/index.html', wait_until='domcontentloaded', timeout=120000)
            pgC.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pgC.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'verify5632reload')
            pgC.wait_for_timeout(800)
            pgC.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pgC.wait_for_timeout(1500)
            nn = 0
            for _ in range(40):
                if pgC.evaluate("window.__JIU3D__.trailerInfo().open"):
                    nn = 0; pgC.evaluate("window.__JIU3D__.debugTrailerSkip()"); pgC.wait_for_timeout(320)
                else:
                    nn += 1; pgC.wait_for_timeout(240)
                    if nn >= 4: break
            pgC.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pgC.wait_for_timeout(500)
            r3pre = ev("window.__JIU3D__.v5632.respawn()")
            ev("window.__JIU3D__.switchMap('boss_catacomb')"); pgC.wait_for_timeout(5200)
            r3 = ev("window.__JIU3D__.v5632.respawn()")
            en3 = ev("window.__JIU3D__.v5626.enemies().slice(0,6).map(e=>e.variant||e.kind)")
            M['respawn_after_reload'] = {'pre': r3pre, 'after': r3, 'enemies': en3}
            ok('C04_boss_cooldown_survives_reload', r3pre.get('roomBossT', 0) > 200 and r3.get('roomBossT', 0) > 200 and ('morgas_boss' not in en3),
               {'pre': r3pre.get('roomBossT'), 'after': r3.get('roomBossT'), 'enemies': en3})
            M['pageC'] = {'errors': errsC[:10], 'bad': badC[:10]}
            ok('C05_pageC_zero_errors_404', len(errsC) == 0 and len(badC) == 0, {'errs': errsC[:6], 'bad': badC[:6]})
        finally:
            save()
            ctxC.close()

    if 'D' in PAGES:
        # ════════════════════════ PAGE D — 감상 '카리나' 탭 (리더=세이렌) ════════════════════════
        ctxD, pgD, errsD, badD = new_page()
        ev = pgD.evaluate
        try:
            lr = ev("window.__JIU3D__.v5632.setLeaderKey('seiren')")
            pgD.wait_for_timeout(2200)
            ev("window.__JIU3D__.selectGalleryChar('karina')")
            pgD.wait_for_timeout(2200)
            g1 = ev("window.__JIU3D__.v5632.gallery()")
            pgD.screenshot(path=f'{RAW}/v5632_09_gallery_karina.png')
            ev("window.__JIU3D__.selectGalleryChar('seiren')")
            pgD.wait_for_timeout(1800)
            g2 = ev("window.__JIU3D__.v5632.gallery()")
            pgD.screenshot(path=f'{RAW}/v5632_10_gallery_seiren.png')
            M['gallery'] = {'leader': lr, 'karina': g1, 'seiren': g2}
            kg = g1.get('karinaGallery') or {}
            ok('D01_gallery_karina_tab_real_karina',
               g1.get('char') == 'karina' and g1.get('curKind') == 'karina' and g1.get('curIsKarinaUnit') is False
               and kg.get('cloned') is True and kg.get('sameAsLeaderRig') is False and kg.get('bones', 0) >= 20,
               g1)
            ok('D02_gallery_seiren_tab_seiren', g2.get('char') == 'seiren' and g2.get('curKind') == 'seiren', g2)
            M['pageD'] = {'errors': errsD[:10], 'bad': badD[:10]}
            ok('D03_pageD_zero_errors_404', len(errsD) == 0 and len(badD) == 0, {'errs': errsD[:5], 'bad': badD[:5]})
        finally:
            save()
            ctxD.close()

    if 'E' in PAGES:
        # ════════════════════════ PAGE E — ②-1 예배당 마스크 재커팅 ════════════════════════
        ctxE, pgE, errsE, badE = new_page()
        ev = pgE.evaluate
        try:
            ev("window.__JIU3D__.switchMap('catacomb')")
            pgE.wait_for_timeout(6500)
            pgE.wait_for_timeout(1500)
            # ②-1 타일(좌상단 1/3) 지점들: u = tileX/2464/3, v = tileY/1386/3
            pts = {
                'wall_north_a': (1500 / 2464 / 3, 300 / 1386 / 3),
                'wall_north_b': (2000 / 2464 / 3, 200 / 1386 / 3),
                'wall_niche': (1500 / 2464 / 3, 420 / 1386 / 3),
                'pillar_center': (960 / 2464 / 3, 620 / 1386 / 3),
                'dais_altar': (620 / 2464 / 3, 850 / 1386 / 3),
                'dais_right': (850 / 2464 / 3, 800 / 1386 / 3),
                'right_pillar': (2265 / 2464 / 3, 745 / 1386 / 3),
                'floor_open_a': (1500 / 2464 / 3, 800 / 1386 / 3),
                'floor_open_b': (1200 / 2464 / 3, 1200 / 1386 / 3),
                'floor_carpet': (1600 / 2464 / 3, 1000 / 1386 / 3),
            }
            res = {}
            for k, (u, v) in pts.items():
                res[k] = ev("(uv=>window.__JIU3D__.v5631.maskAtUV(uv[0], uv[1]))(" + json.dumps([u, v]) + ")")
            M['cathedral_mask'] = res
            blocked_ok = all(res[k] == 0 for k in ['wall_north_a', 'wall_north_b', 'wall_niche', 'pillar_center', 'dais_altar', 'dais_right', 'right_pillar'])
            open_ok = all(res[k] == 1 for k in ['floor_open_a', 'floor_open_b', 'floor_carpet'])
            ok('E01_cathedral_mask_wall_pillar_dais_blocked', blocked_ok and open_ok, res)
            pgE.screenshot(path=f'{RAW}/v5632_11_catacomb.png')
            M['pageE'] = {'errors': errsE[:10], 'bad': badE[:10]}
            ok('E02_pageE_zero_errors_404', len(errsE) == 0 and len(badE) == 0, {'errs': errsE[:5], 'bad': badE[:5]})
        finally:
            save()
            ctxE.close()

    br.close()
    httpd.shutdown()

# ── 파일 지표 ──
files = {
    'index.html': sha16(f'{ROOT}/index.html'),
    'assets/catacomb_v2_3x3/walkable_mask.png': sha16(f'{ROOT}/assets/catacomb_v2_3x3/walkable_mask.png'),
    'assets/karina_h35_opt.glb': sha16(f'{ROOT}/assets/karina_h35_opt.glb'),
    'assets/seiren_h35_opt.glb': sha16(f'{ROOT}/assets/seiren_h35_opt.glb'),
    'assets/dwarf_raider_h35_opt.glb': sha16(f'{ROOT}/assets/dwarf_raider_h35_opt.glb'),
    'assets/imp_blacksmith_h35_opt.glb': sha16(f'{ROOT}/assets/imp_blacksmith_h35_opt.glb'),
    'assets/lizardman_spearman_h35_opt.glb': sha16(f'{ROOT}/assets/lizardman_spearman_h35_opt.glb'),
    'assets/abyssal_troll_h35_opt.glb': sha16(f'{ROOT}/assets/abyssal_troll_h35_opt.glb'),
    'assets/icons/stat_hit_512.webp': sha16(f'{ROOT}/assets/icons/stat_hit_512.webp'),
    'assets/icons/scroll_oblivion_512.webp': sha16(f'{ROOT}/assets/icons/scroll_oblivion_512.webp'),
    'assets/jiu3d_lumen_dungeon_v5632.js': sha16(f'{ROOT}/assets/jiu3d_lumen_dungeon_v5632.js'),
    'assets/town_npcs_data.js': sha16(f'{ROOT}/assets/town_npcs_data.js'),
}
M['files'] = files
save()
p_ = sum(1 for v in CHK.values() if v['ok']); f_ = sum(1 for v in CHK.values() if not v['ok'])
print(f'\n=== v5.6.32 검증 요약: PASS {p_} · FAIL {f_} ===')
for k, v in CHK.items():
    if not v['ok']: print('  FAILED:', k)
