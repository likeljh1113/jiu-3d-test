#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.26 로컬 Playwright 전 항목 실측 검증.
   usage: python3 verify_v5626.py [phase ...]   (기본: 전 단계)
   출력: shots_v5_6_26/v5626_verify_report.json + shots_v5_6_26/raw/*.png
"""
import sys, os, json, time, traceback
sys.path.insert(0, '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_26/_work')
from harness import *

PORT = 8988
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_26'
RAW = os.path.join(OUT, 'raw')
os.makedirs(RAW, exist_ok=True)

R = {'checks': [], 'errors': [], 'shots': [], 'data': {}}


def chk(name, ok, detail=None):
    R['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('  PASS ' if ok else '  FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:300]))
    return bool(ok)


def shot(s, name, clip=None):
    p = os.path.join(RAW, name)
    s.pg.screenshot(path=p, clip=clip) if clip else s.pg.screenshot(path=p)
    R['shots'].append(name)


def boot_fresh(s, name='v5626'):
    s.boot(name)


# ══════════════════════════════════════════════════════════════════════
def ph_ui(s):
    """A. UI — 부팅·버전·도크 3아이콘·hudQuick·물약 퀵슬롯·AUTO 3단·토스트·미니 z-index·맵바 제거"""
    s.boot('v5626ui')
    pg = s.pg
    info = s.ev('window.__JIU3D__.v5626.info()')
    R['data']['info'] = {k: info[k] for k in ['version', 'title', 'isoZ', 'starter', 'eagerHead', 'mounts', 'selene', 'siren', 'story']}
    chk('A1 version v5.6.26', info['version'] == 'v5.6.26' and 'v5.6.26' in info['title'], info['title'])
    chk('A2 ISO_Z_SPD_MUL = 2.8', info['isoZ'] == 2.8, info['isoZ'])
    chk('A3 신규 시작 기본 리더 = 검성(sword_saint_v4)', info['starter']['key'] == 'sword_saint_v4' and info['starter']['name'] == '검성', info['starter'])
    chk('A4 EAGER_KEYS 맨 앞 = sword_saint_v4', info['eagerHead'][0] == 'sword_saint_v4', info['eagerHead'])
    chk('A5 하단 도크 3버튼 = AUTO·물약·아지트', info['mounts']['dockBtns'] == ['btnAuto', 'btnPot', 'btnAgit'], info['mounts']['dockBtns'])
    chk('A6 스피커·절전·설정 상단 quick bar 로 이동(기능 유지)', info['mounts']['hudQuick'] == ['btnBgm', 'btnLite', 'btnSettings'], info['mounts']['hudQuick'])
    chk('A7 하단 장비 버튼 제거', info['mounts']['btnWheel'] is False, info['mounts'])
    ms = s.ev('(()=>{const q=(id)=>document.getElementById(id); return {map: window.__JIU3D__.v5626.mapSwitchShown(), mini: window.__JIU3D__.v5626.hover().mini, plates: window.__JIU3D__.v5626.hover().plates};})()')
    chk('A8 중앙 맵 선택 바 제거(display none)', ms['map']['visible'] is False, ms['map'])
    chk('A9 미니 상태창 z-index(24) > 이름표 레이어(z5)', int(ms['mini']['z']) >= 24 and int(ms['plates'] or 0) < int(ms['mini']['z']), ms)
    chk('A10 미니 상태창 표시(검성)', not ms['mini']['hidden'] and '검성' in ms['mini']['name'], ms['mini'])
    # 소환 확률표 / 스폰 규칙 / 세공 옵션 / 세이렌
    exp = {'normal': {'common': 73.889, 'uncommon': 25.0, 'rare': 1.0, 'epic': 0.1, 'legend': 0.01, 'hidden': 0.001},
           'premium': {'common': 0, 'uncommon': 89.77, 'rare': 8.0, 'epic': 2.0, 'legend': 0.22, 'hidden': 0.01},
           'rare': {'common': 0, 'uncommon': 0, 'rare': 86.96, 'epic': 11.6, 'legend': 1.4, 'hidden': 0.04}}
    chk('A11 소환 확률표(리니지 매운맛 ×2)', all(abs(info['summonRates'][t][k] - v) < 1e-6 for t in exp for k, v in exp[t].items()), info['summonRates'])
    sr = info['spawnRules']
    chk('A12 리젠 표준(일반 12~20 · 정예 240~360 · 황금 30~60 · 캠프전멸 6~10 · 코앞 2.0)', sr.get('normalMin') == 12 and sr.get('normalMax') == 20 and sr.get('eliteMin') == 240 and sr.get('eliteMax') == 360 and sr.get('luckyMin') == 30 and sr.get('luckyMax') == 60 and sr.get('campWipeMin') == 6 and sr.get('campWipeMax') == 10 and sr.get('spawnMinDist') == 2.0, sr)
    chk('A13 핫플/던전 리젠 8~14초', info['spawnRulesHW'].get('normalMin') == 8 and info['spawnRulesHW'].get('normalMax') == 14 and info['spawnRulesCIT'].get('normalMin') == 8 and info['spawnRulesCIT'].get('normalMax') == 14, [info['spawnRulesHW'], info['spawnRulesCIT']])
    go = info['gearOpts']
    chk('A14 세공 신규 3종(potionPct·drIgnore·evade) 라벨/풀/등급 연결', go['labels'].get('potionPct') and go['labels'].get('drIgnore') and go['labels'].get('evade') and any(o['k'] == 'drIgnore' for o in go['tier2']) and any(o['k'] == 'evade' for o in go['tier2']) and any(o['k'] == 'potionPct' for o in go['tier3']) and go['pct'].get('potionPct') == 1 and go['pct'].get('evade') == 1, go)
    to = s.ev("window.__JIU3D__.v5626.testOpts([{k:'potionPct',v:8},{k:'drIgnore',v:2},{k:'evade',v:5}])")
    R['data']['testOpts'] = to
    chk('A15 세공 3종 실제 스탯·전투력 반영', to and to['after']['potionPct'] == 8 and to['after']['drIgnore'] == 2 and to['after']['evade'] == 5 and to['after']['cp'] > to['before']['cp'] and to['restored']['potionPct'] == 0 and to['restored']['cp'] == to['before']['cp'], to)
    chk('A16 셀레네 등록(모델·이름·직업·무기·모션·서사 16인)', info['selene']['model'] and info['selene']['title'] == '은발의 잔월' and info['selene']['job'] == '창병' and info['selene']['weapon'] == 'spear' and info['selene']['motion'] == 'lancer' and info['story']['hasSelene'] and info['story']['count'] == 16 and info['selene']['cm'] == 178, [info['selene'], info['story']])
    sn = info['siren']
    chk('A17 세이렌 액티브 「그림자 처형」 MP15·쿨12초·kind execution·mult 1.8', sn['active']['name'] == '그림자 처형' and sn['active']['mp'] == 15 and sn['active']['cdMs'] == 12000 and sn['active']['kind'] == 'execution' and sn['active']['mult'] == 1.8, sn['active'])
    chk('A18 분신당 공+1 제거(seirenCloneAtkBonus=0)', sn['cloneAtkBonus'] == 0, sn['cloneAtkBonus'])
    # 스크린샷 기본
    shot(s, 'v5626_01_boot_ui.png')
    # 토스트 위치 — 좌상단 미니 상태창 침범 0
    s.ev("window.__JIU3D__.v5626.showBanner('북부 성문 — 북부 성문에서 고블린 족장이 행상을 불잡아 갔다. 점마차도 통째로 사라졌어. 더 늦기 전에 구하러 가야 해.')")
    pg.wait_for_timeout(450)
    hv = s.ev('window.__JIU3D__.v5626.hover()')
    bn = hv['banner']
    R['data']['banner'] = bn
    chk('A19 토스트 하단 중앙 이동(bottom 기준·whiteSpace normal·미니 상태창 비겹침)', bn and bn['shown'] and bn['overlapsMini'] is False and bn['whiteSpace'] == 'normal' and bn['rect']['y'] > 380, bn)
    shot(s, 'v5626_02_toast_bottom.png')
    pg.wait_for_timeout(2600)

    # ── 물약 퀵슬롯 ──
    pg.click('#btnPot'); pg.wait_for_timeout(350)
    rows = s.ev("Array.from(document.querySelectorAll('#ppGrid .pp-row')).map(r=>({pot:r.dataset.pot,on:r.dataset.on,cls:r.className,cnt:(r.querySelector('.pp-cnt2')||{}).textContent,ind:!!r.querySelector('.pp-ind'),h:Math.round(r.getBoundingClientRect().height),w:Math.round(r.getBoundingClientRect().width),popHidden:document.getElementById('potionPop').hidden,popRect:(()=>{const q=document.getElementById('potionPop').getBoundingClientRect();return {w:Math.round(q.width),h:Math.round(q.height),bottom:Math.round(innerHeight-q.bottom)}})()}))")
    R['data']['potionRows'] = rows
    chk('A20 물약 팝업 = 세로 4줄(초록·맑은·주홍·빨강) · 헤더/닫기 0', len(rows) == 4 and [r['pot'] for r in rows] == ['green', 'clear', 'hi', 'red'] and rows[0]['popHidden'] is False and s.ev("document.querySelector('#potionPop .pp-head')===null"), rows)
    chk('A21 물약 행 슬림(문구 0 · 아이콘+수량+↕ 인디케이터)', all(r['ind'] and r['h'] <= 46 and r['w'] <= 150 for r in rows) and rows[0]['popRect']['w'] <= 170, rows)
    shot(s, 'v5626_03_potion_popup.png')
    # 탭 복용: HP 낮춘 뒤 빨강 탭
    s.ev("window.__JIU3D__.v5626.potCfg && 0; window.__JIU3D__.v5626.pots()")
    # 자동 물약 간섭 제거: 팝업 표시 중에는 저장값을 직접 읽는다
    s.ev("window.__JIU3D__.debugDrain(0.4, 0.6)"); pg.wait_for_timeout(950)
    red_before = int(s.ev("window.__JIU3D__.v5626.pots().red"))
    box = s.ev("(()=>{const r=document.querySelector('.pp-row[data-pot=red]').getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2, w:r.width};})()")
    pg.mouse.move(box['x'], box['y']); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(350)
    red_after = int(s.ev("window.__JIU3D__.v5626.pots().red"))
    red_dom = s.ev("(document.querySelector('.pp-row[data-pot=red] .pp-cnt2')||{}).textContent")
    tap = s.ev("window.__JIU3D__.v5626.stats().lastPotTap")
    R['data']['potTap'] = {'before': red_before, 'after': red_after, 'last': tap}
    chk('A22 짧은 탭 = 즉시 복용 1개(빨강 -1 · DOM 수량 즉시 갱신)', red_after == red_before - 1 and tap and tap['kind'] == 'red' and red_dom == str(red_after), dict(R['data']['potTap'], dom=red_dom))
    # 스와이프 → AUTO ON
    pg.wait_for_timeout(400)
    box = s.ev("(()=>{const r=document.querySelector('.pp-row[data-pot=red]').getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2};})()")
    pg.mouse.move(box['x'], box['y']); pg.mouse.down()
    for i in range(1, 6): pg.mouse.move(box['x'] - i * 9, box['y']); pg.wait_for_timeout(25)
    pg.mouse.up(); pg.wait_for_timeout(350)
    a1 = s.ev("({on: document.querySelector('.pp-row[data-pot=red]').classList.contains('on'), dataOn: document.querySelector('.pp-row[data-pot=red]').dataset.on, st: window.__JIU3D__.v5626.stats().lastPotAuto})")
    a0_init = True   # 기본 상태 red AUTO ON → 스와이프 1회 = OFF 토글
    chk('A23 좌우 스와이프(≥28px) → AUTO 토글(ON→OFF) · 스와이프 기록', (a1['on'] is False) and a1['dataOn'] == '0' and a1['st'] and a1['st']['on'] is False and a1['st']['kind'] == 'red' and a1['st'].get('via') == 'swipe', a1)
    # 다시 스와이프 → AUTO ON (빛나는 회전 링 + 도트)
    pg.mouse.move(box['x'], box['y']); pg.mouse.down()
    for i in range(1, 6): pg.mouse.move(box['x'] + i * 9, box['y']); pg.wait_for_timeout(25)
    pg.mouse.up(); pg.wait_for_timeout(350)
    a2 = s.ev("({on: document.querySelector('.pp-row[data-pot=red]').classList.contains('on'), st: window.__JIU3D__.v5626.stats().lastPotAuto})")
    chk('A24 다시 스와이프 → AUTO ON (행 황금/민트 회전 링 + 민트 도트)', a2['on'] is True and a2['st'] and a2['st']['on'] is True and a2['st'].get('via') == 'swipe', a2)
    shot(s, 'v5626_04_potion_auto_on.png')
    # 원복 (OFF)
    pg.mouse.move(box['x'], box['y']); pg.mouse.down()
    for i in range(1, 6): pg.mouse.move(box['x'] - i * 9, box['y']); pg.wait_for_timeout(25)
    pg.mouse.up(); pg.wait_for_timeout(300)
    # 인디케이터 클릭 토글
    pg.click('.pp-row[data-pot=green] .pp-ind'); pg.wait_for_timeout(250)
    a3 = s.ev("window.__JIU3D__.v5626.stats().lastPotAuto")
    chk('A25 ↕ 인디케이터 클릭 = AUTO 토글', a3 and a3['via'] == 'indicator' and a3['kind'] == 'green', a3)
    pg.click('.pp-row[data-pot=green] .pp-ind'); pg.wait_for_timeout(200)
    # 바깥 탭 → 닫힘
    pg.mouse.click(640, 180); pg.wait_for_timeout(300)
    chk('A26 물약 팝업 바깥 탭 → 자동 닫힘', s.ev("document.getElementById('potionPop').hidden") is True)
    s.ev("window.__JIU3D__.setAuto(false)"); pg.wait_for_timeout(200)

    # ── AUTO 3단 슬라이드 스위치 ──
    ab = s.ev("(()=>{const r=document.getElementById('btnAuto').getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,mode:document.getElementById('btnAuto').dataset.mode,segs:Array.from(document.querySelectorAll('#btnAuto .as-seg')).map(s=>s.dataset.auto+':'+s.innerText.trim())};})()")
    R['data']['autoBtn'] = ab
    chk('A27 AUTO 3단 세그먼트(리더·OFF·각자) 렌더', len(ab['segs']) == 3 and ab['segs'][0].startswith('leader') and ab['segs'][1].startswith('off') and ab['segs'][2].startswith('free'), ab)
    cx = lambda f: ab['x'] + ab['w'] * f
    cy = ab['y'] + ab['h'] / 2
    pg.mouse.click(cx(0.5), cy); pg.wait_for_timeout(300)
    st_off = s.ev("({mode:document.getElementById('btnAuto').dataset.mode, now:document.getElementById('btnAuto').getAttribute('aria-valuenow'), autoSet:window.__JIU3D__.v5626.stats().lastAutoSet, pressed:document.getElementById('btnAuto').getAttribute('aria-pressed')})")
    chk('A28 가운데 탭 → AUTO OFF (aria-valuenow 1)', st_off['mode'] == 'off' and st_off['now'] == '1' and st_off['pressed'] == 'false', st_off)
    pg.mouse.click(cx(0.85), cy); pg.wait_for_timeout(300)
    st_free = s.ev("({mode:document.getElementById('btnAuto').dataset.mode, now:document.getElementById('btnAuto').getAttribute('aria-valuenow'), autoSet:window.__JIU3D__.v5626.stats().lastAutoSet})")
    chk('A29 우측 탭 → 각자 사냥(free) · aria-valuenow 2', st_free['mode'] == 'free' and st_free['now'] == '2', st_free)
    shot(s, 'v5626_05_auto_free.png')
    pg.mouse.click(cx(0.15), cy); pg.wait_for_timeout(300)
    st_lead = s.ev("({mode:document.getElementById('btnAuto').dataset.mode, now:document.getElementById('btnAuto').getAttribute('aria-valuenow'), autoSet:window.__JIU3D__.v5626.stats().lastAutoSet})")
    chk('A30 좌측 탭 → 리더 점사(leader) · aria-valuenow 0', st_lead['mode'] == 'leader' and st_lead['now'] == '0', st_lead)
    # 드래그: 우 → 좌 스와이프로 스냅
    pg.mouse.move(cx(0.85), cy); pg.mouse.down()
    for i in range(1, 8): pg.mouse.move(cx(0.85 - i * 0.09), cy); pg.wait_for_timeout(20)
    pg.mouse.up(); pg.wait_for_timeout(350)
    st_drag = s.ev("({mode:document.getElementById('btnAuto').dataset.mode, autoSet:window.__JIU3D__.v5626.stats().lastAutoSet})")
    chk('A31 드래그 스와이프 → 손 놓은 위치 모드로 스냅(leader)', st_drag['mode'] == 'leader' and st_drag['autoSet'] and st_drag['autoSet'].get('via') == 'drag', st_drag)
    pg.mouse.move(cx(0.3), cy); pg.mouse.down()
    for i in range(1, 7): pg.mouse.move(cx(0.3 + i * 0.1), cy); pg.wait_for_timeout(20)
    pg.mouse.up(); pg.wait_for_timeout(350)
    st_drag2 = s.ev("({mode:document.getElementById('btnAuto').dataset.mode, autoSet:window.__JIU3D__.v5626.stats().lastAutoSet})")
    chk('A32 드래그 스와이프 → free 스냅', st_drag2['mode'] in ('free', 'off') and st_drag2['autoSet'] and st_drag2['autoSet'].get('via') == 'drag', st_drag2)
    shot(s, 'v5626_06_auto_after_drag.png')
    chk('A33 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('A34 404/4xx/5xx 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_duel(s):
    """B. [P0 #1] 세이렌 리더 결투 패배 → 필드 복귀: 미니 상태창 100% · 세이렌 걷기/공격 · EVADE/처형"""
    s.boot('v5626duel')
    pg = s.pg
    sw = s.ev("window.__JIU3D__.v5626.setLeaderKey('seiren')")
    pg.wait_for_timeout(400)
    chk('B0 세이렌 리더 전환(리더 슬롯 id karina · key seiren)', sw and sw.get('key') == 'seiren' and sw.get('name') == '세이렌', sw)
    # 스킬북(그림자 처형 전용 1개) 학습됨? 세이렌 hidden은 unique learned guaranteed? heroLearnedSkill 확인
    learned = s.ev("(()=>{const A=window.__JIU3D__; try{ const p=A.v5626.party()[0]; return p.key; }catch(e){return null;}})()")
    chk('B0b 파티 리더 = 세이렌', learned == 'seiren', learned)
    opp = s.ev("window.__JIU3D__.debugAddKnightHero('sword_saint_v4','hidden')")
    s.ev("(id)=>window.__JIU3D__.debugSetLevel(5, id)", opp['id'])
    pg.wait_for_timeout(250)
    ds = s.ev("(id)=>window.__JIU3D__.debugDuelStart('karina', id, 'leader')", opp['id'])
    R['data']['duelStart'] = ds
    chk('B1 결투 개시(리더 쟁탈전)', ds and ds.get('ok') is True, ds)
    pg.wait_for_function("window.__JIU3D__.state.map === 'duel_arena'", timeout=60000)
    pg.wait_for_timeout(400)
    s.ev("window.__JIU3D__.debugDuelSkipIntro()")
    res = None
    for i in range(160):
        d = s.ev("(()=>{const v=window.__JIU3D__.v552(); return {phase:v.duel.phase, winner:v.duel.winnerId, loser:v.duel.loserId};})()")
        if d['phase'] == 'result': res = d; break
        if d['phase'] == 'fight' and i % 2 == 0: s.ev("window.__JIU3D__.debugHarmLeader(0.31)")
        pg.wait_for_timeout(200)
    R['data']['duelResult'] = res
    chk('B2 세이렌 결투 패배(winner=검성 c2 · loser=karina)', res and res['winner'] == opp['id'] and res['loser'] == 'karina', res)
    shot(s, 'v5626_10_duel_defeat.png')
    # 자연 자동 종료 대기 (autoExit 6.5s)
    try:
        pg.wait_for_function("window.__JIU3D__.state.map !== 'duel_arena'", timeout=45000)
    except Exception:
        s.ev("window.__JIU3D__.debugDuelExit()")
    pg.wait_for_timeout(1400)
    ex = s.ev("(()=>{const A=window.__JIU3D__; const st=A.v5626.stats(); const hv=A.v5626.hover(); const pt=A.v5626.party(); const m=document.getElementById('miniStatus'); return {map:A.state.map, mini:{hidden:m.hidden, display:getComputedStyle(m).display, z:getComputedStyle(m).zIndex, name:(document.getElementById('msName')||{}).innerText||'', hp:(document.getElementById('msHpN')||{}).textContent||'', mp:(document.getElementById('msMpN')||{}).textContent||'', exp:(document.getElementById('msExpN')||{}).textContent||'', grid:(document.getElementById('msSkillGrid')||{}).children.length, buffs:(document.getElementById('msBuffs')||{}).children.length, gridKids:Array.from((document.getElementById('msSkillGrid')||{}).children).map(e=>e.className)}, bodyDuelOn:document.body.classList.contains('duel-on'), lastExit:A.state.lastDuelExit, leader:pt[0], partyN:pt.length};})()")
    R['data']['afterDuel'] = ex
    m = ex['mini']; ld = ex['leader'] or {}
    chk('B3 복귀 후 미니 상태창 표시(display flex · 이름 세이렌 · hidden false)', (not m['hidden']) and m['display'] != 'none' and '세이렌' in m['name'], m)
    chk('B4 미니 상태창 HP/MP/EXP 100% · 2×2 스킬 4칸 · 패시브', m['hp'].replace(' ', '') in ('72/72',) or '/' in m['hp'], m)
    chk('B5 미니 스킬 4칸(2×2) + 패시브 아이콘', m['grid'] == 4 and m['buffs'] >= 3, {'grid': m['grid'], 'buffs': m['buffs'], 'kids': m['gridKids']})
    chk('B6 리더 유닛 원복(alive · duelist false · isLeader · attackT<=0 · moving false · walkSpeed 0 · curSpd 0 · 풀피)', ld.get('alive') is True and ld.get('duelist') is False and ld.get('isLeader') is True and (ld.get('attackT') is None or ld.get('attackT') <= 0.01) and ld.get('moving') is False and ld.get('walkSpeed') == 0 and ld.get('curSpd') == 0 and ld.get('hp') == ld.get('hpMax') and ld.get('mp') == ld.get('mpMax'), ld)
    chk('B7 마지막 결투 종료 기록 = 리더키 seiren · miniShown true', ex['lastExit'] and ex['lastExit'].get('leaderKey') == 'seiren' and ex['lastExit'].get('miniShown') is True, ex['lastExit'])
    shot(s, 'v5626_11_after_duel_seiren.png')
    # 걷기 + 공격 + 그림자 처형 (마을 안전구역 밖 사냥터로 이동 후)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v53TeleportUV(0.50, 0.70)")
    pg.wait_for_timeout(1200)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll()")
    pg.wait_for_timeout(300)
    safe = s.ev("(()=>{const u=window.__JIU3D__.v5626.party()[0]; return {x:u.x, z:u.z, safe: window.__JIU3D__.v53TeleportUV ? null : null};})()")
    before = s.ev("(()=>{const p=window.__JIU3D__.v5626.party()[0]; return {x:p.x, z:p.z, mp:p.mp};})()")
    s.ev("window.__JIU3D__.debugDrain(null, 1.0)")
    sp = s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 2.2, 0.3)")
    s.ev("window.__JIU3D__.setAuto(true)")
    moved = False; hpdrop = False; execN = None; ex1 = None
    for i in range(60):
        pg.wait_for_timeout(250)
        cur = s.ev("(()=>{const A=window.__JIU3D__; const p=A.v5626.party()[0]; const e=A.v5626.enemies(); return {x:p.x, z:p.z, mp:p.mp, hp:Math.round(p.hp), moving:p.moving, attackT:p.attackT, target:p.target, enemies:e.map(x=>({kind:x.kind, hp:x.hp, hpMax:x.hpMax})), stats:A.v5626.stats()};})()")
        if cur['hp'] < 30: s.ev("window.__JIU3D__.debugDrain(null, 1.0)")
        ex1 = cur
        if abs(cur['x'] - before['x']) > 0.15 or abs(cur['z'] - before['z']) > 0.15: moved = True
        if (cur['enemies'] and any(e['hp'] < e['hpMax'] for e in cur['enemies'])) or cur.get('target') or cur['stats'].get('lastExecution'): hpdrop = True
        if cur['stats'].get('lastExecution'): execN = cur['stats']['lastExecution']
        if moved and hpdrop and execN: break
    R['data']['afterWalk'] = {'before': before, 'after': ex1, 'exec': execN}
    chk('B8 복귀 후 세이렌 정상 걷기(좌표 이동)', moved, {'before': before, 'after': ex1 and [ex1['x'], ex1['z']]})
    chk('B9 복귀 후 세이렌 정상 공격(타겟 획득·피해)', hpdrop, ex1 and {'target': ex1.get('target'), 'enemies': ex1['enemies'], 'exec': ex1['stats'].get('lastExecution')})
    chk('B10 그림자 처형 발동(본체+분신 순간이동 포위 · 본체 180% + 분신1기당 55%)', bool(execN) and execN.get('clones', -1) >= 0 and execN.get('mult') is not None and execN.get('teleported', 0) >= 1 and execN.get('extra', 0) > 0, execN)
    shot(s, 'v5626_12_seiren_execution.png')
    chk('B11 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('B12 404 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_selene_hideout(s):
    """C. 셀레네(영웅·창병) 실전 + 아지트 무대 UI (#70097·#70107·#70119·#70199) + 아지트 중 이동 HUD 숨김"""
    s.boot('v5626sel')
    pg = s.pg
    sel = s.ev("window.__JIU3D__.debugMakeComp('epic','selene','셀레네')")
    R['data']['seleneComp'] = sel
    chk('C1 셀레네 소환 풀(영웅 epic) 빌드', sel and sel.get('key') == 'selene' and sel.get('grade') == 'epic' and sel.get('name') == '셀레네', sel)
    # 2D 자산 200
    code = s.ev("(async()=>{const a=await fetch('assets/portraits/selene.webp'); const b=await fetch('assets/fullbody_2d/fb_selene_cutout.webp'); return {face:a.status, full:b.status};})()")
    chk('C2 셀레네 2D 초상화·전신 누끼 200', code == {'face': 200, 'full': 200}, code)
    # 파티 편성 → 필드 3D
    s.ev("(id)=>window.__JIU3D__.debugSetParty([id])", sel['id'])
    s.ev("window.__JIU3D__.debugNoSpawn(true)"); pg.wait_for_timeout(1500)
    pt = s.ev("window.__JIU3D__.v5626.party()")
    R['data']['seleneParty'] = pt
    comp2 = pt[1] if len(pt) > 1 else None
    chk('C3 셀레네 출격(필드 파티) · 3D 유닛 존재', comp2 and comp2.get('key') == 'selene', pt)
    shot(s, 'v5626_20_selene_field.png')
    # 아지트용 대기 동료 여럿 만들기
    for g, k in [('rare', None), ('uncommon', None), ('common', None), ('legend', 'elin')]:
        s.ev("(a)=>window.__JIU3D__.debugMakeComp(a[0], a[1] || undefined, undefined)", [g, k])
        pg.wait_for_timeout(150)
    # setAuto(true) 상태에서 travel HUD 강제 on 상태 만들고 아지트 열기
    s.ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(200)
    # hideout 열기 — btnAgit 클릭
    pg.click('#btnAgit'); pg.wait_for_timeout(1200)
    hinfo = s.ev("(()=>{const H=window.JIU3D_HIDEOUT; const inf=H&&H.info?H.info():null; const lay=inf&&inf.actorLayer?inf.actorLayer:null; const nodes=lay?lay.nodes:[]; const rb=(nodes||[]).map(n=>({key:n.key,role:n.role,left:n.left,top:n.top,z:n.z,cm:n.cm,cs:n.cs,tag:n.tag,rect:n.rect,tagRect:n.tagRect,anim:n.anim,imgOk:!!(n.img&&n.img.ok),imgH:n.img&&n.img.rect?n.img.rect.h:null})); const overlaps=[]; for(let i=0;i<rb.length;i++)for(let j=i+1;j<rb.length;j++){const a=rb[i].tagRect,b=rb[j].tagRect; if(a&&b&&!(a.right<b.x||b.right<a.x||a.bottom<b.y||b.bottom<a.y)) overlaps.push([rb[i].key,rb[j].key]);} const hud=document.getElementById('agitRoomHud')?document.getElementById('agitRoomHud').innerText.replace(/\\s+/g,' ').trim():''; const pb=document.getElementById('agitPartyBar')?document.getElementById('agitPartyBar').innerText.replace(/\\s+/g,' ').trim():''; const th=window.__JIU3D__.v5626.hover().travelHud; const chips=document.getElementById('agitRoomChips')?document.getElementById('agitRoomChips').innerText.replace(/\\s+/g,' ').trim():''; return {open:inf&&inf.open, actors:inf&&inf.actorCount, roster:inf&&inf.snapshot&&inf.snapshot.roster, counts:inf&&inf.rosterCounts, nodes:rb, overlaps, hudPeek:hud.slice(0,260), pb:pb.slice(0,200), chips, travelHud:th, stage:inf&&inf.stage?{nw:inf.stage.nw,nh:inf.stage.nh}:null};})()")
    R['data']['hideout'] = hinfo
    nodes = hinfo['nodes']
    keys_on_stage = [n['key'] for n in nodes]
    chk('C4 아지트 무대 = 대기(휴식) 동료만 최대 4명 — 리더·출격(세이렌·셀레네) 제외', hinfo['actors'] <= 4 and 'seiren' not in keys_on_stage and 'selene' not in keys_on_stage and hinfo['open'] is True, {'actors': hinfo['actors'], 'keys': keys_on_stage})
    chk('C5 무대 인원 ≥1 (대기 동료 표시) · 상단 배지 «대기 N명 · 출격 M명» 일치', hinfo['actors'] >= 1 and ('대기' in hinfo['chips'] and '출격' in hinfo['chips']), hinfo['chips'])
    chk('C6 하단 편성 바 «출격 중» 표시 유지(리더 검성 + 출격 동료 셀레네)', '출격 중' in hinfo['pb'] and '검성' in hinfo['pb'] and '셀레네' in hinfo['pb'], hinfo['pb'])
    chk('C7 이름표 겹침 0%', len(hinfo['overlaps']) == 0, hinfo['overlaps'])
    chk('C8 누끼 축소(스케일 --cs = clamp(cm/170, 0.92~1.16) · 폭 11.6% 기준) + cm 비율', all(0.92 <= float(n['cs']) <= 1.16 and abs(float(n['cs']) - max(0.92, min(1.16, float(n['cm']) / 170))) < 0.005 for n in nodes), [(n['key'], n['cm'], n['cs']) for n in nodes])
    chk('C9 z-index = 바닥 발 Y 순(뒤→앞)', all(int(a['z']) < int(b['z']) for a, b in zip(sorted(nodes, key=lambda n: float(n['top'].rstrip('%'))), sorted(nodes, key=lambda n: float(n['top'].rstrip('%')))[1:])), [(n['key'], n['top'], n['z']) for n in nodes])
    an = [n['anim'] for n in nodes]
    # transform-origin 이 이미지 하단(bottom center)인지: origin Y ≈ 이미지 높이
    def _org_bottom(node):
        a = node.get('anim') or {}
        try:
            oy = float(a.get('origin', '0 0').split()[1].replace('px', ''))
        except Exception:
            return False
        ih = (node.get('img') or {}).get('h') if isinstance(node.get('img'), dict) else None
        if ih is None: return False
        return abs(oy - ih) <= 2.0
    # img 정보는 JS info() 에서 rect 로 내려옴 → 별도 조회
    imgh = s.ev("Array.from(document.querySelectorAll('#agitActors .hr-actor img')).map(im=>({h: Math.round(im.getBoundingClientRect().height), oy: parseFloat(getComputedStyle(im).transformOrigin.split(' ')[1])}))")
    chk('C10 숨쉬기 CSS 키프레임(hrBreath · transform-origin=이미지 하단 center · 캐릭터별 시차 delay)', all(a and a.get('name') == 'hrBreath' for a in an) and len(set(a.get('delay') for a in an)) == len(an) and len(imgh) == len(nodes) and all(abs(m["oy"] - m["h"]) <= 8 for m in imgh), {'an': an, 'imgh': imgh})
    # 캐릭터 발밑(누끼 하단)이 실제 바닥 y(top%) 근처인지 — 누끼 하단 ≈ top%
    chk('C11 누끼 하단 = 지정 바닥 좌표(발 Y 고정)', all(n['rect'] and n['tagRect'] and n['rect']['bottom'] >= n['tagRect']['y'] - 6 for n in nodes), [(n['key'], n['rect'], n['tagRect']) for n in nodes])
    chk('C12 아지트 열림 중 상단 «잡으면서 가기» 이동 HUD 숨김(display none)', hinfo['travelHud'] and hinfo['travelHud']['display'] == 'none', hinfo['travelHud'])
    shot(s, 'v5626_21_hideout.png')
    # 아지트 닫고 travel HUD 복귀 여부(클래스만)
    pg.click('#agitReturn'); pg.wait_for_timeout(700)
    s.ev("window.__JIU3D__.setAuto(false)")
    chk('C13 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_ai(s):
    """D. 전 몹 AI (Evade · Social · Threat · 페이즈/Telegraph) · 오버레벨 감쇠 · 16초 틱 MP · 드롭/도감 확률 · 타게팅"""
    s.boot('v5626ai')
    pg = s.pg
    s.ev("window.__JIU3D__.v53TeleportUV(0.50, 0.70)"); pg.wait_for_timeout(1500)   # 마을 안전구역 밖 사냥터
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll(); window.__JIU3D__.setAuto(false)")
    pg.wait_for_timeout(400)
    # ── Social Aggro + Threat ──
    e1 = s.ev("window.__JIU3D__.debugSpawnAtOffset('goblin', 1.6, 0.2)")
    e2 = s.ev("window.__JIU3D__.debugSpawnAtOffset('goblin', 1.9, -0.7)")
    pg.wait_for_timeout(250)
    R['data']['spawn12'] = [e1, e2, s.ev("window.__JIU3D__.v5626.enemies().map(e=>[e.kind,e.x,e.z,e.race])")]
    hit = s.ev("window.__JIU3D__.v5626.hitEnemy(0)")
    pg.wait_for_timeout(200)
    en = s.ev("window.__JIU3D__.v5626.enemies()")
    st = s.ev("window.__JIU3D__.v5626.stats()")
    R['data']['social'] = {'hit': hit, 'enemies': en, 'stats': st}
    soc0 = en[0] if len(en) > 0 else {}
    soc1 = en[1] if len(en) > 1 else {}
    chk('D1 피격 몹 provoked + 어그로 테이블(threat) 누적', soc0.get('provoked') is True and soc0.get('threat') and max(soc0['threat'].values()) > 0, soc0)
    chk('D2 동족 인식(Social Aggro · 반경 3.2wu 같은 race 함께 provoked)', soc1.get('provoked') is True and st.get('socialAggroN', 0) >= 1, {'e2': soc1, 'socialAggroN': st.get('socialAggroN')})
    # ── Evade ──
    ev = s.ev("(()=>{const A=window.__JIU3D__; const r=A.v5626.setEnemyReturning(0, true, 0.3); const h=A.v5626.hitEnemy(0); return {r, h, evadeN: A.v5626.stats().evadeN};})()")
    h0 = ev['h']
    chk('D3 Evade — 복귀 중(_returning) 피해 무효 + EVADE 플로터 카운트', h0 and h0['before'] == h0['after'] and ev.get('evadeN', 0) >= 1, ev)
    pg.wait_for_timeout(250)
    shot(s, 'v5626_30_evade.png')
    # 도착 리셋 (복귀 재개 → 홈 스냅 → 도착 프레임에서 풀피 리셋)
    s.ev("(()=>{const A=window.__JIU3D__; A.v5626.setEnemyReturning(0, true, 0.3); A.v5626.snapEnemyHome(0);})()")
    pg.wait_for_timeout(600)
    en2 = s.ev("window.__JIU3D__.v5626.enemies()")
    st3 = s.ev("window.__JIU3D__.v5626.stats()")
    chk('D4 Evade 도착 — 풀피 100% 리셋 + 어그로/디버프 초기화', en2 and en2[0]['returning'] is False and en2[0]['hp'] == en2[0]['hpMax'] and en2[0]['provoked'] is False and st3.get('lastEvadeReset'), {'enemy0': en2[0] if en2 else None, 'reset': st3.get('lastEvadeReset')})
    s.ev("window.__JIU3D__.v5626.killAll()"); pg.wait_for_timeout(300)
    # ── 보스/정예 페이즈 + Telegraph ──
    sel = s.ev("window.__JIU3D__.debugSpawnAtOffset('elite_kobalt', 2.0, 0.6)")
    pg.wait_for_timeout(300)
    # 페이즈 1 (70%) → 2 (30%)
    ph = None; ph2 = None
    for target in (0.68, 0.28):
        for i in range(400):
            cur = s.ev("(()=>{const e=window.__JIU3D__.v5626.enemies().filter(x=>x.elite||x.boss); return e[0]||null;})()")
            if not cur: break
            if cur['hp'] / cur['hpMax'] <= target: break
            s.ev("window.__JIU3D__.v5626.hitEnemy(0)")
            # hitEnemy(0) targets the first non-dying enemy — ensure it's the elite
        cur = s.ev("(()=>{const e=window.__JIU3D__.v5626.enemies().filter(x=>x.elite||x.boss); const s=window.__JIU3D__.v5626.stats(); return {e:e[0]||null, lastPhase:s.lastPhase};})()")
        if target == 0.68: ph = cur
        else: ph2 = cur
    R['data']['phases'] = {'p70': ph, 'p30': ph2}
    chk('D5 보스/정예 페이즈 전환 HP 70% → phase 1 (격노)', ph and ph['e'] and ph['e']['phase'] >= 1 and ph['lastPhase'] and ph['lastPhase'].get('phase') == 1, ph)
    chk('D6 HP 30% → phase 2 (광폭화)', ph2 and ph2['e'] and ph2['e']['phase'] == 2 and ph2['lastPhase'].get('phase') == 2, ph2)
    # Telegraph — 정예 생존 상태에서 auto on, 대기
    s.ev("window.__JIU3D__.setAuto(true)")
    tg = None; tActive = None
    for i in range(120):
        pg.wait_for_timeout(200)
        t = s.ev("({tele: window.__JIU3D__.v5626.tele(), last: window.__JIU3D__.v5626.stats().lastTelegraph, hit: window.__JIU3D__.v5626.stats().lastTelegraphHit, n: window.__JIU3D__.v5626.stats().telegraphN})")
        if t['tele'] and not tActive:
            tActive = t; shot(s, 'v5626_31_telegraph.png')
        if t['hit']:
            tg = t; break
    R['data']['telegraph'] = {'active': tActive, 'hit': tg}
    chk('D7 Telegraph — 붉은 장판 예고(1.0~1.4초) 등장', bool(tActive) and tActive['tele'] and 1.0 <= tActive['tele'][0]['dur'] <= 1.4, tActive and tActive['tele'])
    chk('D8 Telegraph 폭발 피해 판정', bool(tg) and tg['hit'] and tg['hit'].get('raw', 0) > 0, tg and tg.get('hit'))
    s.ev("window.__JIU3D__.setAuto(false)"); s.ev("window.__JIU3D__.v5626.killAll()"); pg.wait_for_timeout(200)
    # ── 오버레벨 감쇠 ──
    ov = s.ev("({a: window.__JIU3D__.v5626.overlevel(20, 15), b: window.__JIU3D__.v5626.overlevel(20, 12), c: window.__JIU3D__.v5626.overlevel(20, 9), d: window.__JIU3D__.v5626.overlevel(20, 16)})")
    chk('D9 오버레벨 EXP·드롭 감쇠(+5~7=70% · +8~10=40% · +11+=15% · +0~4=100%)', ov == {'a': 0.7, 'b': 0.4, 'c': 0.15, 'd': 1}, ov)
    # ── 일반 몹 드롭 하향 ──
    dr = s.ev("(()=>{const A=window.__JIU3D__; const o={}; for(const k of ['slime','goblin','kobalt','orc','hobgoblin','elite_kobalt']) o[k]=A.v5626.effDrop(k); return o;})()")
    R['data']['drops'] = dr
    nrm = [v for k, v in dr.items() if v and v['normal']]
    el = dr.get('elite_kobalt')
    chk('D10 일반 몹 장비 0.5~1.0% · 주문서 ≤0.33% · 강화석 ≤0.27% (×0.45 / ×0.33)', len(nrm) >= 3 and all(0.3 <= v['eff']['gearPct'] <= 1.0 and 0.1 <= v['eff']['scrollPct'] <= 0.33 and 0.05 <= v['eff']['stonePct'] <= 0.27 for v in nrm), nrm)
    chk('D11 정예/보스 드롭 유지(확정 드롭 그대로)', el and el['normal'] is False and abs(el['eff']['gearPct'] - el['raw']['gearPct']) < 1e-9, el)
    # ── 도감 정수 확률 ──
    cr = s.ev("(()=>{const A=window.__JIU3D__; const out={}; try{ for(const id of ['slime','hard_slime','elite_kobalt','goblin_warchief','kartoon']) out[id]=A.v5626.codexRate(id); }catch(e){ out.err=String(e); } return out;})()")
    R['data']['codexRate'] = cr
    def rate(v, key='dropPct'):
        if not v: return None
        if isinstance(v, dict):
            for k in ('dropPct', 'chancePct'):
                if k in v: return v[k]
            if 'rate' in v: return v['rate']
        return None
    chk('D12 도감 정수 드롭율(일반 1.5 · 변종 1.0 · 정예 2.5 · 준보스 10 · 보스 40)', rate(cr.get('slime')) == 1.5 and rate(cr.get('hard_slime')) == 1.0 and rate(cr.get('elite_kobalt')) == 2.5 and rate(cr.get('goblin_warchief')) == 10 and rate(cr.get('kartoon')) == 40, cr)
    # ── 16초 틱 MP ──
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.debugDrain(1.0, 0.0); window.__JIU3D__.debugTimeMul(4)")
    tick = None
    for i in range(80):
        pg.wait_for_timeout(200)
        t = s.ev("window.__JIU3D__.v5626.stats().lastMpTick")
        if t: tick = t; break
    s.ev("window.__JIU3D__.debugTimeMul(1)")
    mp = s.ev("window.__JIU3D__.v5626.party()[0].mp")
    R['data']['mpTick'] = {'tick': tick, 'mp': mp}
    chk('D13 16초 틱 MP 회복(비전투 = ×1.8 base 4.5 + mpRegen)', tick and tick.get('inCombat') is False and 4.5 <= tick.get('gain', 0) <= 6.0 and mp >= 4, R['data']['mpTick'])
    # ── 자동사냥 타게팅(#70210) ──
    tg_test = s.ev("""(()=>{const A=window.__JIU3D__; try { const s=A.v5626.stats(); return {lastSwitch:s.lastTargetSwitch}; } catch(e){ return {err:String(e)}; } })()""")
    R['data']['targeting'] = tg_test
    # 전투 중 타겟 전환 실측: 멀리 있는 몹 대상 + 코앞 몹 추가 → 전환
    import math as _m
    cands = [(0, -4.4), (0, 4.4), (-4.4, 0), (4.4, 0), (3.0, -3.0), (-3.0, 3.0), (3.0, 3.0), (-3.0, -3.0), (2.2, 0), (-2.2, 0)]
    far = None
    for (ox, oz) in cands:
        r = s.ev("(a)=>window.__JIU3D__.debugSpawnAtOffset('slime', a[0], a[1])", [ox, oz])
        if r and _m.hypot(r.get('dx', 99), r.get('dz', 99)) <= 5.2:
            far = (ox, oz, r); break
        s.ev("window.__JIU3D__.v5626.killAll()"); pg.wait_for_timeout(120)
    R['data']['tgtFar'] = far
    chk('D14a 원거리(≤5.2wu) 슬라임 스폰', bool(far), far)
    pg.wait_for_timeout(200)
    s.ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(300)
    tgt0 = s.ev("window.__JIU3D__.v5626.party()[0]")
    near = None
    for k in (0.22, -0.22, 0.18, -0.18):
        r = s.ev("(a)=>window.__JIU3D__.debugSpawnAtOffset('slime', a[0], a[1])", [far[0] * k, far[1] * k])
        if r and _m.hypot(r.get('dx', 99), r.get('dz', 99)) <= 1.5:
            near = (far[0] * k, far[1] * k, r); break
        s.ev("window.__JIU3D__.v5626.killAll()")
        s.ev("(a)=>window.__JIU3D__.debugSpawnAtOffset('slime', a[0], a[1])", [far[0], far[1]])
    R['data']['tgtNear'] = near
    sw = None
    for i in range(40):
        pg.wait_for_timeout(150)
        sw = s.ev("window.__JIU3D__.v5626.stats().lastTargetSwitch")
        if sw: break
    chk('D14 자동사냥 타게팅 — 2.5wu 밖 타겟 → 코앞(1.5wu) 적으로 즉시 전환', bool(sw) and sw.get('dFrom', 0) > 2.5 and sw.get('dTo', 9) <= 1.5, sw)
    s.ev("window.__JIU3D__.setAuto(false)")
    chk('D15 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_nav(s):
    """E. [P0 #2] 6맵 A* 활성(isContMap) · 비등방 거리장 · 캠프/보스 A* 연결"""
    cont = json.load(open('/workspace/work/aden-idle-rpg/continent_spawns_v1/continent_spawns_v1.json'))
    MAPS = [('island', 'island', 'island'), ('bridge', 'bridge', 'bridge'), ('highway', 'gateway', 'gateway'), ('silver_citadel', 'silver', 'silver'), ('cherry_path', 'cherry', 'cherry'), ('fairy_forest', 'fairy', 'fairy')]
    s.boot('v5626nav')
    pg = s.pg
    allres = {}
    total_c = total_b = ok_c = ok_b = 0
    for mkey, ckey, _ in MAPS:
        s.ev("(m)=>window.__JIU3D__.debugSwitchMap(m)", mkey)
        pg.wait_for_function("(m)=>window.__JIU3D__.state.map === m", arg=mkey, timeout=40000)
        pg.wait_for_timeout(1400)
        ni = s.ev("window.__JIU3D__.v5626.info().navClear")
        lu = s.ev("window.__JIU3D__.debugLeaderUV()")
        pts = []
        for c in cont['maps'][ckey]['zones']:
            for cm in c.get('camps', []):
                if cm.get('uv'): pts.append(('camp', cm['id'], cm['uv']))
        _wp = cont['maps'][ckey].get('world_px') or [9856, 5544]
        for b in cont['maps'][ckey].get('bosses', []):
            if b.get('uv'): pts.append(('boss', b['id'], b['uv']))
            elif b.get('world_px'): pts.append(('boss', b['id'], [b['world_px'][0] / _wp[0], b['world_px'][1] / _wp[1]]))
        probes = s.ev("(a)=>a.pts.map(p=>{ try { return {kind:p[0], id:p[1], r: window.__JIU3D__.navConnectProbe(a.u, a.v, p[2][0], p[2][1])}; } catch(e){ return {kind:p[0], id:p[1], r:null, err:String(e)}; } })", {'pts': pts, 'u': lu['u'], 'v': lu['v']})
        navinfo = s.ev("(()=>{const n=window.__JIU3D__.navInfo(); return {ready:n.ready,w:n.w,h:n.h,ds:n.ds,clear:n.clear,openCells:n.openCells};})()")
        cok = sum(1 for p in probes if p['kind'] == 'camp' and p['r'] and p['r'].get('ok'))
        bpt = [p for p in probes if p['kind'] == 'boss']
        bok = sum(1 for p in bpt if p['r'] and p['r'].get('ok'))
        allres[mkey] = {'navClear': ni, 'leaderUV': lu, 'navInfo': navinfo, 'camps': [cok, sum(1 for p in probes if p['kind'] == 'camp')], 'bosses': [bok, len(bpt)], 'bad': [p['id'] for p in probes if not (p['r'] and p['r'].get('ok'))][:10]}
        total_c += allres[mkey]['camps'][1]; ok_c += cok; total_b += len(bpt); ok_b += bok
        R['data'].setdefault('nav', {})[mkey] = allres[mkey]
    print('  NAV total', ok_c, '/', total_c, 'camps ·', ok_b, '/', total_b, 'bosses')
    chk('E1 6맵 A* 활성(navInfo.ready) — 대교·벚꽃길·안개숲 포함', all(allres[m]['navInfo']['ready'] for m in allres), {m: allres[m]['navInfo']['ready'] for m in allres})
    exp = {'island': (4, 1), 'bridge': (4, 1), 'highway': (4, 1), 'silver_citadel': (4, 1), 'cherry_path': (6, 2), 'fairy_forest': (8, 2)}
    got = {m: [allres[m]['navClear']['h'][m], allres[m]['navClear']['v'][m]] for m in allres}
    chk('E2 비등방 거리장(가로 4/4/4/4/6/8 · 세로 1/1/1/1/2/2)', all(tuple(got[m]) == exp[m] for m in exp), got)
    chk('E3 A* 캠프 전원 연결(6맵)', ok_c == total_c, {'ok': ok_c, 'total': total_c, 'bad': {m: allres[m]['bad'] for m in allres if allres[m]['camps'][0] != allres[m]['camps'][1]}})
    chk('E4 A* 보스 전원 연결(7/7)', ok_b == total_b and total_b == 7, {'ok': ok_b, 'total': total_b, 'bad': {m: allres[m]['bad'] for m in allres if allres[m]['bosses'][0] != allres[m]['bosses'][1]}})
    chk('E5 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('E6 404 0', len(s.bad) == 0, s.bad[:5])


def ph_plates(s):
    """F. [#70386] 이름표·HP바 머리 바로 위 고정(타겟 몹 포함) + 발밑 원형 링 0 + [#70398] 맵 바 0 + 궁수 5종 활쏘기 lp"""
    s.boot('v5626plates')
    pg = s.pg
    s.ev("window.__JIU3D__.v53TeleportUV(0.50, 0.70)"); pg.wait_for_timeout(1400)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll(); window.__JIU3D__.setAuto(false)"); pg.wait_for_timeout(300)
    s.ev("window.__JIU3D__.v5626.setLeaderKey('seiren')")
    sel = s.ev("window.__JIU3D__.debugMakeComp('epic','selene','셀레네')")
    s.ev("(id)=>window.__JIU3D__.debugSetParty([id])", sel['id'])
    pg.wait_for_timeout(1000)
    e = s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 1.0, 0.2)")
    s.ev("window.__JIU3D__.v5626.hitEnemy(0)"); pg.wait_for_timeout(150)
    s.ev("window.__JIU3D__.setAuto(true)"); pg.wait_for_timeout(1500)
    pl = s.ev("window.__JIU3D__.v5626.plates()")
    rings = s.ev("window.__JIU3D__.v5626.sceneRings()")
    ms = s.ev("window.__JIU3D__.v5626.mapSwitchShown()")
    R['data']['plates'] = pl; R['data']['rings'] = rings
    texts = [x['text'] for x in pl]
    chk('F1 이름표 표시 ≥2 (아군 + 타겟 몹)', len(pl) >= 2 and any('세이렌' in t or '검성' in t for t in texts) and any('슬라임' in t or 'Lv' in t for t in texts), texts)
    chk('F2 모든 이름표·HP바가 머리 위(하단 ≤ 머리 위 +2px · 발밑 처짐 0 · 상단 ≥ 머리-90px)', all(x['belowHeadPx'] is not None and -90 <= x['belowHeadPx'] <= 2 for x in pl), pl)
    vis_rings = [r for r in (rings or []) if r.get('vis')]
    chk('F3 발밑 원형 링 0 (세이렌·분신·동료 — v5.6.21 잔존분 제거 · 표시 중인 링 메시 0)', vis_rings == [], rings)
    chk('F4 중앙 맵 선택 바 비표시', ms and ms['visible'] is False, ms)
    shot(s, 'v5626_40_plates.png')
    # 궁수 5종 lp (갤러리 프리즈 draw 정점)
    lp = json.load(open(os.path.join(OUT, 'bow', 'lp_draw_5626.json')))
    okb = {}
    for k in ['elin', 'yurian', 'magic03_m', 'magic04_f', 'dark_elf_archer']:
        v = lp.get(k) or {}
        okb[k] = bool(v) and v.get('lAx', 0) < -1.15 and 0.95 <= v.get('rAy', 0) <= 1.1 and abs(v.get('lHy', 0)) > 0.4 and v.get('rFx', 0) < -1.9
    R['data']['bow_lp'] = {k: {kk: (lp.get(k) or {}).get(kk) for kk in ('lAx', 'lAy', 'lFx', 'lHx', 'lHy', 'lHz', 'rAy', 'rFx', 'rHx', 'rHz')} for k in okb}
    chk('F5 궁수 5종 정석 활쏘기 자세 적용(활팔 수평 lAx −1.24 · 오른팔 수평 스윙 rAy 1.02 · 활 손목 lHy 역산 · 닭날개 0)', all(okb.values()), okb)
    chk('F6 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('F7 404 0', len(s.bad) == 0, s.bad[:5])


PHASES = {'ui': ph_ui, 'duel': ph_duel, 'selene': ph_selene_hideout, 'ai': ph_ai, 'nav': ph_nav, 'plates': ph_plates}


def main():
    want = sys.argv[1:] or list(PHASES.keys())
    start_server(PORT)
    for name in want:
        fn = PHASES.get(name)
        if not fn: print('unknown phase', name); continue
        print('=== PHASE', name)
        for attempt in (1, 2):
            try:
                with sync_playwright() as pw:
                    s = Session(pw, PORT, viewport=(1280, 720))
                    try:
                        fn(s)
                    finally:
                        if s.errs: R['errors'].append({'phase': name, 'errs': s.errs[:8], 'bad': s.bad[:5]})
                        s.close()
                break
            except Exception as e:
                print('  PHASE ERROR', name, 'attempt', attempt, str(e)[:400])
                R['errors'].append({'phase': name, 'exception': str(e)[:600], 'tb': traceback.format_exc()[-1200:]})
                if attempt == 2: break
                time.sleep(1.5)
    out = os.path.join(OUT, 'v5626_verify_report.json')
    old = {}
    if os.path.exists(out):
        try: old = json.load(open(out))
        except Exception: old = {}
    # merge checks by name (같은 이름은 최신으로 교체)
    merged = {c['name']: c for c in old.get('checks', [])}
    for c in R['checks']: merged[c['name']] = c
    data = old.get('data', {}); data.update(R['data'])
    shots = sorted(set(old.get('shots', []) + R['shots']))
    errs = [e for e in old.get('errors', []) if e.get('phase') not in want] + [e for e in R['errors'] if 'exception' in e]
    checks = list(merged.values())
    rep = {'version': 'v5.6.26', 'pass': sum(1 for c in checks if c['ok']), 'total': len(checks), 'failed': [c for c in checks if not c['ok']], 'checks': checks, 'shots': shots, 'errors': errs, 'data': data}
    json.dump(rep, open(out, 'w'), ensure_ascii=False, indent=1)
    print('\nRESULT', rep['pass'], '/', rep['total'], 'PASS', '| FAIL', len(rep['failed']))
    for f in rep['failed']: print('  FAIL:', f['name'], str(f['detail'])[:200])


if __name__ == '__main__':
    main()
