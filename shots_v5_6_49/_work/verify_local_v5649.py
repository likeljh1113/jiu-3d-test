#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.49 로컬 실측 검증 — 성녀 세아 성역 v2 · 17종 모션 · 5등급 VFX 지름 표준 · 도로 정중앙/벽 끼임 가드."""
import os, sys, json, re, hashlib, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright

W = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(W, 'raw'); os.makedirs(RAW, exist_ok=True)
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}, 'static': {}}
P = res['checks']


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:260]))


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

# ── 정적 검사 ──
chk('정적: title/badge/kicker v5.6.49', ('<title>《JIU ONLINE》 3D · v5.6.49 · 태초의 섬</title>' in html and '<span class="hud-badge">3D · v5.6.49</span>' in html and 'sheet-kicker">《JIU ONLINE》 3D · v5.6.49' in html))
chk('정적: ?v=5648 잔존 0 · ?v=5649 캐시버스트', ('?v=5648' not in html and html.count('?v=5649') >= 50), {'v5649N': html.count('?v=5649')})
# 중첩 블록 주석 스캔 — v5.6.49 삽입 블록(모션 모듈 + 도로 가드 모듈) 내부만 정밀 검사
def scan_nested(src):
    nested = 0; depth = 0; i = 0
    while i < len(src) - 1:
        if src[i:i+2] == '/*':
            if depth > 0: nested += 1
            depth += 1; i += 2; continue
        if src[i:i+2] == '*/':
            if depth > 0: depth -= 1
            i += 2; continue
        i += 1
    return nested, depth
i0 = html.index('/* ═════════════ v5.6.49 — 리니지W급')
i1 = html.index('/* ═════════════ v5.6.48 — 3009 스탯 줄 잘림 해소')
seg1 = html[i0:i1]
nested, unclosed = scan_nested(seg1)
chk('정적: v5.6.49 삽입 블록 중첩 블록 주석 0 · 미닫힘 0 (/* 안 /* 금지)', nested == 0 and unclosed == 0, {'nested': nested, 'unclosed': unclosed, 'segLen': len(seg1)})

v2src = '/workspace/work/aden-idle-rpg/art_20270102_sea_sanctuary_aura_v2/sea_aura_v2_rgba.webp'
v2dst = os.path.join(ROOT, 'assets/vfx/sea_sanctuary_aura_v5649.webp')
from PIL import Image
im = Image.open(v2dst)
chk('정적: 세아 성역 v2 드롭인 (1024×1024 RGBA · 원본 동일 sha)',
    os.path.exists(v2dst) and sha16(v2src) == sha16(v2dst) and im.size == (1024, 1024) and im.mode == 'RGBA',
    {'sha': sha16(v2dst), 'size': list(im.size), 'mode': im.mode, 'bytes': os.path.getsize(v2dst)})
chk('정적: 성역 v2 코드 수정 0줄 호환 (반경 3/5m · opacity 0.66~0.84 설정 불변)',
    ('AURA_RADIUS_M: 5.0, AURA_INNER_M: 3.0' in html and 'AURA_OP_MIN: 0.66, AURA_OP_MAX: 0.84' in html and 'AURA_FOCUS_SCALE: 0.6' in html and 'AURA_PLANE_SIDE_M: 11.745' in html and "EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v5649.webp?v=5649'" in html))
# sea GLB 무수정 (케이프 재가중 보존)
glb_now = sha16(os.path.join(ROOT, 'assets/sea_h35_opt.glb'))
try:
    git_blob = subprocess.check_output(['git', '-C', ROOT, 'show', 'origin/gh-pages:assets/sea_h35_opt.glb'], stderr=subprocess.DEVNULL)
    glb_base = hashlib.sha256(git_blob).hexdigest()[:16]
except Exception as e:
    glb_base = None
chk('정적: sea_h35_opt.glb 무수정 (v5.6.48 세아 v6 케이프 재가중 보존)', glb_now == glb_base, {'now': glb_now, 'origin_gh_pages': glb_base})
res['static'] = {'aura_sha': sha16(v2dst), 'glb_sha': glb_now, 'glb_base': glb_base, 'nestedComments': nested}

# ── Playwright 로컬 ──
srv = start_server(8997)
with sync_playwright() as pw:
    s = Session(pw, port=8997, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5649local')
        chk('로컬: 콘솔/페이지 오류 0 · 404 0', len(s.errs) == 0 and len(s.bad) == 0, {'errs': s.errs[:4], 'bad': s.bad[:4]})
        ev = s.ev
        info = ev("window.__JIU3D__.v5649.info()")
        chk('로컬: v5.6.49 타이틀·배지 · EL_AURA_ART v5649', ('v5.6.49' in (info.get('title') or '') and 'v5.6.49' in (info.get('badge') or '') and 'sea_sanctuary_aura_v5649' in (info.get('clock') or '')), {'title': info.get('title'), 'badge': info.get('badge'), 'clock': info.get('clock')})
        mt = info.get('motions') or {}
        chk('모션: 신규 17종 (영웅 10 · 몬스터 5 · 보스 2) · 총 13/8/10', mt.get('newCount') == 17 and mt.get('heroNew') == 10 and mt.get('monsterNew') == 5 and mt.get('bossNew') == 2 and mt.get('heroTotal') == 13 and mt.get('monsterTotal') == 8 and mt.get('bossTotal') == 10, mt)
        res['motions'] = ev("window.__JIU3D__.v5649.motions()")
        pa = ev("window.__JIU3D__.v5649.poseAudit()")
        chk('모션: 17변형(variants) 포즈 유한값 · 전부 적용', pa.get('finiteOk') is True and pa.get('variants') == 17 and all(r.get('applied') and r.get('nonzeroChannels', 0) >= 8 for r in pa.get('results', [])), {'variants': pa.get('variants'), 'finiteOk': pa.get('finiteOk')})
        res['poseAudit'] = pa
        ra = ev("window.__JIU3D__.v5649.rigAudit()")
        chk('모션: 리깅 80종 · 무골격 9종 폴백 예외 0', ra.get('riggedN') == 80 and ra.get('nonRiggedN') == 9 and ra.get('exceptions') == 0, {'rigged': ra.get('riggedN'), 'non': ra.get('nonRiggedN'), 'ex': ra.get('exceptions'), 'list': ra.get('nonRigged')})
        res['rigAudit'] = ra

        # VFX 5등급 표
        vt = ev("window.__JIU3D__.v5649.vfxTable()")
        chk('VFX: 63종 전수 · AFTER 63/63 등급 밴드 · 판정 반경 초과 0', vt.get('total') == 63 and vt.get('inBandAfterN') == 63 and vt.get('outOfBandAfterN') == 0 and vt.get('overRadiusAfterN') == 0 and vt.get('maxAfterR', 9) <= 1.6001,
            {'total': vt.get('total'), 'inBandAfter': vt.get('inBandAfterN'), 'outBefore': vt.get('outOfBandBeforeN'), 'outAfter': vt.get('outOfBandAfterN'), 'overBefore': vt.get('overRadiusBeforeN'), 'overAfter': vt.get('overRadiusAfterN'), 'maxAfterR': vt.get('maxAfterR')})
        res['vfx'] = vt

        # 세아 전환 → 성역 v2 실측 (일반 5m · 집중 3m)
        ap = ev("(()=>{try{return window.__JIU3D__.v5647.leader.applySea();}catch(e){return {err:String(e)};}})()")
        s.pg.wait_for_timeout(2200)
        au = ev("window.__JIU3D__.v5646.aura()")
        chk('성역: 실게임 v2 텍스처 · 판정·시각 5m/3m · plane 11.745 · opacity 0.66~0.84',
            au.get('textureLoaded') is True and 'sea_sanctuary_aura_v5649' in (au.get('texSrc') or '') and au.get('radiusM') == 5 and au.get('innerM') == 3 and au.get('planeSideM') == 11.745 and au.get('opMin') == 0.66 and au.get('opMax') == 0.84 and au.get('opMin', 0) <= (au.get('opacity') or 0) <= au.get('opMax', 1),
            {k: au.get(k) for k in ('radiusM', 'innerM', 'planeSideM', 'opacity', 'opMin', 'opMax', 'texSrc', 'textureLoaded', 'texW', 'texH')})
        res['aura_leader'] = au
        s.ev("(()=>{try{window.__JIU3D__.v5646.setFocus(3);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(1800)
        au2 = ev("window.__JIU3D__.v5646.aura()")
        chk('성역: 활성화 집중 3m 축소(×0.6) 동작 — 외곽 3m · 내부 1.8m', au2.get('focused') is True and abs((au2.get('radiusM') or 0) - 3.0) < 0.02 and abs((au2.get('innerM') or 0) - 1.8) < 0.02 and abs((au2.get('scale') or 0) - 0.6) < 0.01, {k: au2.get(k) for k in ('focused', 'radiusM', 'innerM', 'scale')})
        s.pg.wait_for_timeout(100)
        shot_aura = os.path.join(RAW, 'local_aura_island.png'); s.pg.screenshot(path=shot_aura)

        # ── 실게임 트리거 (마을 안전구역 밖 = 세계수 성지로 이동) ──
        tz = ev("(()=>{try{return window.__JIU3D__.teleportIslandZone('sanctuary');}catch(e){return {err:String(e)};}})()")
        s.pg.wait_for_timeout(1200)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true);}catch(e){} return 1;})()")
        znow = ev("(()=>{const A=window.__JIU3D__; return {zone:(A.state.zoneDef&&A.state.zoneDef.id)||null, leader:A.teleportInfo().leader};})()")
        chk('실게임: 필드(세계수 성지) 이동 — 안전구역 밖', bool(tz) and (znow or {}).get('zone') == 'sanctuary', {'tz': str(tz)[:60], 'now': znow})
        ev("window.__JIU3D__.v5649.clearEvents()")
        sci = (ev("window.__JIU3D__.v5646.info()") or {}).get('seaCid')
        cid = sci or 'karina'
        ev("([b])=>{window.__JIU3D__.v5646.grantBook(b,1); return 1;}", ['book_fireball'])
        ev("([b])=>{window.__JIU3D__.v5646.grantBook(b,1); return 1;}", ['book_meteor'])
        lr1 = ev("([c,b])=>window.__JIU3D__.v5646.learn(c,b)", [cid, 'book_fireball'])
        lr2 = ev("([c,b])=>window.__JIU3D__.v5646.learn(c,b)", [cid, 'book_meteor'])
        s.pg.wait_for_timeout(200)
        tg1 = ev("(()=>{const A=window.__JIU3D__; const L=A.teleportInfo().leader; return A.debugSpawnAt('kobalt', L.x+1.2, L.z);})()")
        s.pg.wait_for_timeout(300)
        c1 = ev("([c])=>window.__JIU3D__.v5631.castNow(c,'fireball')", [cid])
        s.pg.wait_for_timeout(250)
        evs = ev("window.__JIU3D__.v5649.events()")
        rec = ev("window.__JIU3D__.v5649.flipStdRec()")
        chk('실게임 Cast(마법사·성녀): castNow fireball → cast:mage 이벤트 · v5649CastT 진행', any(e.get('act') == 'cast:mage' for e in evs), {'ev': [e.get('act') for e in evs][-6:], 'castOk': (c1 or {}).get('ok'), 'learn': [lr1.get('ok') if isinstance(lr1, dict) else lr1]})
        fb = ((rec or {}).get('byId') or {}).get('fireball') or {}
        chk('실게임 VFX: fireball 적용 지름 = 일반 밴드 0.602wu (0.57~0.92)', abs((fb.get('afterDiaWu') or 0) - 0.602) < 0.02 and (fb.get('afterDiaWu') or 0) <= 0.92, fb)
        s.pg.wait_for_timeout(600)
        c2 = ev("([c])=>window.__JIU3D__.v5631.castNow(c,'meteor')", [cid])
        s.pg.wait_for_timeout(300)
        rec2 = ev("window.__JIU3D__.v5649.flipStdRec()")
        me = ((rec2 or {}).get('byId') or {}).get('meteor') or {}
        chk('실게임 VFX: meteor 적용 지름 = 전설 밴드 2.933wu (2.13~3.20 · 화면 절반 이하)', abs((me.get('afterDiaWu') or 0) - 2.933) < 0.03 and 2.13 <= (me.get('afterDiaWu') or 0) <= 3.20, me)

        # victory (레벨업)
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("([c])=>window.__JIU3D__.debugLevelUpOne(c)", [cid])
        s.pg.wait_for_timeout(200)
        evs = ev("window.__JIU3D__.v5649.events()")
        chk('실게임 Victory/LevelUp: debugLevelUpOne → victory 이벤트', any(e.get('act') == 'victory' for e in evs), [e.get('act') for e in evs][-5:])

        # drink_potion (실제 usePotion)
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("window.__JIU3D__.debugDrain(0.3, null)")
        pr = ev("([c])=>window.__JIU3D__.usePotion('red', c)", [cid])
        s.pg.wait_for_timeout(200)
        evs = ev("window.__JIU3D__.v5649.events()")
        chk('실게임 Drink Potion: usePotion → drink_potion 이벤트', bool((pr or {}).get('ok')) and any(e.get('act') == 'drink_potion' for e in evs), {'use': (pr or {}).get('ok'), 'ev': [e.get('act') for e in evs][-5:]})

        # hit (실제 피격 damageAlly)
        ev("window.__JIU3D__.v5649.clearEvents()")
        dp = ev("([c])=>window.__JIU3D__.v5646.damageProbe(c, 8)", [cid])
        s.pg.wait_for_timeout(250)
        evs = ev("window.__JIU3D__.v5649.events()")
        chk('실게임 Hit: damageAlly 피격 → hit 이벤트', any(e.get('act') == 'hit' for e in evs), {'dmg': (dp or {}).get('dmg'), 'ev': [e.get('act') for e in evs][-5:]})

        # 나머지 타이머 트리거 (fire): revive·recall·dodge·knockback·stun
        ev("window.__JIU3D__.v5649.clearEvents()")
        for act in ['revive', 'recall', 'dodge', 'knockback', 'stun']:
            ev("([a])=>window.__JIU3D__.v5649.fire(a)", [act]); s.pg.wait_for_timeout(120)
        evs = ev("window.__JIU3D__.v5649.events()")
        got = set(e.get('act') for e in evs)
        chk('모션 트리거: revive·recall·dodge·knockback·stun 타이머 발동', all(a in got for a in ['revive', 'recall', 'dodge', 'knockback', 'stun']), sorted(got))
        s.pg.wait_for_timeout(1700)

        # 보스: 등장 포효 · 페이즈 그로기 · 예고
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("window.__JIU3D__.debugKillFieldEnemies()")
        s.pg.wait_for_timeout(300)
        try:
            s.pg.evaluate("(k)=>window.__JIU3D__.setGalleryChar(k)", 'kartoon')
            s.pg.wait_for_timeout(1600)
            ev("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(900)
        except Exception as eBK:
            print('kartoon preload warn', str(eBK)[:120])
        sp = ev("(()=>{const A=window.__JIU3D__; const t=A.teleportInfo().leader; return A.debugSpawnAt('kartoon', t.x+1.8, t.z);})()")
        s.pg.wait_for_timeout(400)
        evs = ev("window.__JIU3D__.v5649.events()")
        chk('실게임 Spawn Roar: 보스 스폰 → spawn_roar 이벤트', sp is not None and any(e.get('act') == 'spawn_roar' for e in evs), {'sp': sp, 'ev': [e.get('act') for e in evs][-5:]})
        # 페이즈 전환 그로기: 보스 HP 70% 아래로 (반복 타격)
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("([c])=>window.__JIU3D__.debugSetLevel(40, c)", [cid])
        s.pg.wait_for_timeout(200)
        grog = False; hpTrace = []
        for _ in range(240):
            r = ev("(()=>{const A=window.__JIU3D__; try{ return A.debugSimulateHit(0, false); }catch(e){ return {err:String(e)}; }})()")
            if _ % 20 == 0: hpTrace.append((r or {}).get('hp'))
            evs = ev("window.__JIU3D__.v5649.events()")
            if any(e.get('act') == 'groggy' for e in evs):
                grog = True; break
            if isinstance(r, dict) and r.get('dying'): break
        chk('실게임 Groggy/Phase Transition: 보스 HP 70% 전환 → groggy 이벤트', grog, {'ev': [e.get('act') for e in evs][-8:], 'hpTrace': hpTrace[:8], 'lastHit': r})
        # 보스 예고: 새 보스를 리더 앞에 세우고 AI가 붉은 장판 예고를 쓰면 boss_telegraph 이벤트
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("window.__JIU3D__.debugKillAll()"); s.pg.wait_for_timeout(1400)
        ev("(()=>{const A=window.__JIU3D__; try{A.teleportIslandZone('sanctuary');}catch(e){} return 1;})()"); s.pg.wait_for_timeout(900)
        ev("([c])=>{const A=window.__JIU3D__; try{A.debugSetLevel(20, c); A.debugDrain(1.0, 1.0);}catch(e){} return 1;}", [cid])
        sp2 = ev("(()=>{const A=window.__JIU3D__; const t=A.teleportInfo().leader; return A.debugSpawnAt('kartoon', t.x+1.5, t.z);})()")
        tele = False; evs = []
        for _ in range(30):
            s.pg.wait_for_timeout(500)
            evs = ev("window.__JIU3D__.v5649.events()")
            if any(e.get('act') == 'boss_telegraph' for e in evs): tele = True; break
        chk('실게임 Boss Telegraph: 보스 예고(붉은 장판) 발동 → boss_telegraph 이벤트', tele, {'spawn': sp2, 'ev': [e.get('act') for e in evs][-8:], 'lastTel': ev("window.__JIU3D__.state.lastTelegraph||null")})
        res['triggerEvents'] = ev("window.__JIU3D__.v5649.events()")
        ev("(()=>{const A=window.__JIU3D__; try{A.debugKillAll(); A.debugClearFloaters();}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(1200)

        # ── P0 도로 정중앙 / 벽 끼임 가드 ──
        ev("(()=>{const A=window.__JIU3D__; try{A.debugKillFieldEnemies();}catch(e){} return 1;})()")
        road_i = ev("window.__JIU3D__.v5649.roadAudit()")
        chk('P0 도로: ① 섬 도로 0.15× · 벽 인접 1~2셀 ×2.0 · 휴리스틱 0.15 · 스트링 0.60',
            road_i.get('hasRoadGrid') is True and road_i.get('costVals') == [0, 0.15, 1, 1.35, 3, 999] and road_i.get('params', {}).get('wallAdjMul') == 2.0 and road_i.get('params', {}).get('heurMul') == 0.15 and road_i.get('params', {}).get('segAvgMax') == 0.60,
            {'costVals': road_i.get('costVals'), 'params': road_i.get('params'), 'costs': road_i.get('costCounts'), 'clr': road_i.get('openByClearance')})
        res['road_island'] = road_i
        ld = ev("window.__JIU3D__.teleportInfo()")
        lead = ld.get('leader') or {}; portal = ld.get('portal') or {}
        pp = None
        if lead and portal:
            pp = ev("([a,b,c,d])=>window.__JIU3D__.v5649.pathProbe(a,b,c,d)", [lead.get('x'), lead.get('z'), portal.get('x'), portal.get('z')])
        chk('P0 도로: 실경로 A* 프로브 (섬 리더→포탈) — 도로 비중·평균 클리어런스 실측', bool(pp and pp.get('ok')), {k: (pp or {}).get(k) for k in ('ok', 'waypoints', 'samples', 'roadPct', 'floorPct', 'otherPct', 'avgCost', 'avgClr', 'pathLenWu', 'ms')})
        res['path_island'] = pp
        dw = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_wall')")
        chk('P0 가드: 벽(walk=0) 셀 끼임 → 즉시 도로 정중앙(walk=1 & road=1) 스냅 (섬)', bool(dw.get('cellAfter', {}).get('open')) and dw.get('cellAfter', {}).get('cost') == 1 and (dw.get('last') or {}).get('reason') == 'inside_wall', {'after': dw.get('after'), 'cell': dw.get('cellAfter'), 'last': dw.get('last')})
        ds = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_stuck')")
        chk('P0 가드: 1.5초 전진 실패(Δ<0.15wu) → 도로 정중앙 스냅 (섬)', (ds.get('last') or {}).get('reason') == 'stuck_1.5s', {'after': ds.get('after'), 'last': ds.get('last')})
        res['road_demo_island'] = {'wall': dw, 'stuck': ds}

        # ③ 백은의 성채 (3040 P0 현장) — 도로 비용 그리드 없는 맵: 벽 인접 ×2.0 + 탈출은 벽에서 가장 먼 열린 셀
        ev("window.__JIU3D__.switchMap('silver_citadel')"); s.pg.wait_for_timeout(2800)
        road_s = ev("window.__JIU3D__.v5649.roadAudit()")
        chk('P0 도로(③ 백은의 성채): 비용 그리드 없음 → 벽 인접 ×2.0 + 길 가운데 0.8× + 탈출 스냅 가동', road_s.get('map') == 'silver_citadel' and road_s.get('hasRoadGrid') is False and road_s.get('params', {}).get('wallAdjMul') == 2.0, {'map': road_s.get('map'), 'hasRoadGrid': road_s.get('hasRoadGrid'), 'clr': road_s.get('openByClearance')})
        res['road_silver'] = road_s
        dws = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_wall')")
        chk('P0 가드(③ 백은의 성채): 건물 벽 셀 끼임 → 즉시 열린 길(cl≥3)로 스냅', bool(dws.get('cellAfter', {}).get('open')) and (dws.get('cellAfter', {}).get('cl') or 0) >= 3 and (dws.get('last') or {}).get('map') == 'silver_citadel' and (dws.get('last') or {}).get('reason') == 'inside_wall', {'after': dws.get('after'), 'cell': dws.get('cellAfter'), 'last': dws.get('last')})
        dss = ev("window.__JIU3D__.v5649.roadGuardDemo('sim_stuck')")
        chk('P0 가드(③ 백은의 성채): 1.5초 정체 → 열린 길 스냅', (dss.get('last') or {}).get('reason') == 'stuck_1.5s', dss.get('last'))
        res['road_demo_silver'] = {'wall': dws, 'stuck': dss}
        shot_silver = os.path.join(RAW, 'local_silver_road.png'); s.pg.screenshot(path=shot_silver)

        errN = ev("(window.__errors||[]).length")
        chk('로컬 최종: 콘솔 오류 0 · __errors 0 · 404 0', len(s.errs) == 0 and errN == 0 and len(s.bad) == 0, {'errs': s.errs[:4], 'errN': errN, 'bad': s.bad[:4]})
    finally:
        s.close()

json.dump(res, open(os.path.join(W, 'verify_local_v5649.json'), 'w'), ensure_ascii=False, indent=1)
npass = sum(1 for v in P.values() if v['pass']); ntot = len(P)
print('LOCAL %d/%d PASS' % (npass, ntot))
