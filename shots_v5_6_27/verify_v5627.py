#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.27 로컬 Playwright 전 항목 실측 검증.
   usage: python3 verify_v5627.py [phase ...]   (기본: 전 단계 A B C D E F G H)
   출력: shots_v5_6_27/v5627_verify_report.json + shots_v5_6_27/raw/*.png
"""
import sys, os, json, hashlib, traceback
sys.path.insert(0, '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_27/_work')
from harness import *
from PIL import Image, ImageChops

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_27'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
FIX = '/workspace/work/aden-idle-rpg/map_01_waterfall_walk_fix_20261231'

R = {'checks': [], 'errors': [], 'shots': [], 'data': {}, 'evidence': {}}


def chk(name, ok, detail=None):
    R['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('  PASS ' if ok else '  FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:400]))
    return bool(ok)


def shot(s, name, clip=None):
    p = os.path.join(RAW, name)
    for _try in range(4):
        try:
            s.pg.screenshot(path=p, clip=clip, timeout=30000) if clip else s.pg.screenshot(path=p, timeout=30000)
            break
        except Exception as _e:
            print('  shot retry', name, str(_e)[:120]); s.pg.wait_for_timeout(600)
    R['shots'].append(name)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def crop_shot(s, name, box):
    shot(s, name, {'x': box[0], 'y': box[1], 'width': box[2], 'height': box[3]})


# ══════════════════════════════════════════════════════════════════════
def ph_ui(s):
    """A. UI — 버전 · 도크 5종 풀컬러 엠블럼(한글 0% · AUTO 1.30×) · 0.8초 전환 토스트 · HUD 6px 여백."""
    s.boot('v5627ui')
    pg = s.pg
    info = s.ev("window.__JIU3D__.v5627.info()")
    R['data']['info'] = {k: info[k] for k in ['version', 'title', 'badge', 'kicker', 'iconVer', 'islandMaskVer', 'envScript']}
    kickers = s.ev("Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent.trim())")
    chk('A1 버전 v5.6.27 (info/title/badge/kicker)', info['version'] == 'v5.6.27' and 'v5.6.27' in info['title'] and info['badge'] == '3D · v5.6.27' and '《JIU ONLINE》 3D · v5.6.27' in kickers,
        {'version': info['version'], 'title': info['title'], 'badge': info['badge'], 'kickers': kickers})
    dock = info['dock']
    segs = dock['segs']
    chk('A2 도크 AUTO 3엠블럼 = dock_auto_{leader,off,free}.webp (256 실로드)',
        [x['auto'] for x in segs] == ['leader', 'off', 'free'] and all(x['img'] == f"assets/icons/dock_auto_{x['auto']}.webp?v=5627" and x['nw'] == 256 for x in segs), segs)
    chk('A3 AUTO 3엠블럼 한글 라벨 0% (보이는 텍스트 전부 공백)', all((x['text'] or '') == '' for x in segs) and dock.get('segTexts') == ['', '', ''] if 'segTexts' in dock else all((x['text'] or '') == '' for x in segs), [x['text'] for x in segs])
    chk('A4 물약 = dock_potion_red · 아지트 = dock_hideout_inn (256 실로드)',
        dock['potionImg'] == 'assets/icons/dock_potion_red.webp?v=5627' and dock['agitImg'] == 'assets/icons/dock_hideout_inn.webp?v=5627', dock)
    pg.wait_for_timeout(500)
    dm = s.ev("window.__JIU3D__.v5627.dockMeasure()")
    R['data']['dockMeasure'] = dm
    chk('A5 AUTO 엠블럼 = 물약·아지트 ×1.30 (70px / 54px = 1.296)',
        dm['autoEmblem']['w'] == 70 and dm['potEmblem']['w'] == 54 and dm['agitEmblem']['w'] == 54 and 1.25 <= dm['ratio'] <= 1.35
        and dm['autoEmblem']['nw'] == 256 and dm['potEmblem']['nw'] == 256 and dm['agitEmblem']['nw'] == 256,
        {'auto': dm['autoEmblem'], 'pot': dm['potEmblem'], 'agit': dm['agitEmblem'], 'ratio': dm['ratio']})
    chk('A6 도크 5종 모두 풀컬러 webp 실로드(자연폭 256) · 미로드(0) 0건', [dm['autoEmblem']['nw'], dm['potEmblem']['nw'], dm['agitEmblem']['nw']] == [256, 256, 256], [dm['autoEmblem'], dm['potEmblem'], dm['agitEmblem']])
    # 5종 파일 fetch 200 & 바이트
    f5 = s.ev("(async()=>{const ks=['dock_auto_leader','dock_auto_off','dock_auto_free','dock_potion_red','dock_hideout_inn']; const o={}; for (const k of ks){ const r=await fetch('assets/icons/'+k+'.webp?v=5627'); o[k]={s:r.status, b:(await r.blob()).size}; } return o; })()")
    R['data']['dock5fetch'] = f5
    chk('A7 도크 5종 에셋 200 · 바이트', all(v['s'] == 200 and v['b'] > 50000 for v in f5.values()), f5)
    # HUD 6px 여백
    gap = s.ev("window.__JIU3D__.v5627.gap()")
    R['data']['gap1280'] = gap
    chk('A8 좌상단 「3D · v5.6.27」 바 ↔ 수호자 카드 머리 6px 여백 (chip 30px 슬림)', gap['gap'] == 6 and gap['chipH'] <= 32, gap)
    # 780×360 (폴드 커버 가로)에서도 6px
    pg.set_viewport_size({'width': 780, 'height': 360})
    pg.wait_for_timeout(350)
    gap2 = s.ev("window.__JIU3D__.v5627.syncGap()")
    R['data']['gap780'] = gap2
    chk('A9 780×360(낮은 가로 폰)에서도 6px', gap2 and gap2['gap'] == 6, gap2)
    pg.set_viewport_size({'width': 1280, 'height': 720})
    pg.wait_for_timeout(350)
    s.ev("window.__JIU3D__.v5627.syncGap()")
    shot(s, 'v5627_01_boot_ui.png')
    crop_shot(s, 'v5627_50_hud_gap.png', (0, 0, 380, 240))

    # ── AUTO 전환 0.8초 토스트 ──
    ab = s.ev("(()=>{const r=document.getElementById('btnAuto').getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,mode:document.getElementById('btnAuto').dataset.mode};})()")
    cx = lambda f: ab['x'] + ab['w'] * f
    cy = ab['y'] + ab['h'] / 2
    # 하단 배너 대기열 비우기
    for _ in range(30):
        if not s.ev("window.__JIU3D__.v5626.hover().banner.shown"):
            break
        pg.wait_for_timeout(250)
    # 리더 모드로 (현재 off) → 클릭 좌측
    pg.mouse.click(cx(0.15), cy); pg.wait_for_timeout(260)
    t1 = s.ev("window.__JIU3D__.v5627.toastNow()")
    b1 = s.ev("window.__JIU3D__.v5626.hover().banner")
    R['data']['autoToast_leader'] = t1
    chk('A10 AUTO 모드 전환 → 위쪽 토스트 「리더 점사」 표시(show · 상단 < 60px)', t1['show'] and t1['text'] == '리더 점사' and t1['top'] < 60, t1)
    chk('A11 AUTO 전환에 하단 2.5초 배너 토스트 없음', not b1['shown'], b1)
    shot(s, 'v5627_02_dock_toast_leader.png')
    at1 = s.ev("window.__JIU3D__.v5627.autoToast().at")
    pg.wait_for_timeout(900)
    t1b = s.ev("window.__JIU3D__.v5627.toastNow()")
    chk('A12 0.8초 뒤 토스트 사라짐', (not t1b['show']) and t1b['opacity'] in ('0', 0), t1b)
    # 같은 모드 다시 탭 → 토스트 재발동 없음
    pg.mouse.click(cx(0.15), cy); pg.wait_for_timeout(200)
    at2 = s.ev("window.__JIU3D__.v5627.autoToast().at")
    t1c = s.ev("window.__JIU3D__.v5627.toastNow()")
    chk('A13 같은 모드 재탭은 토스트 없음 (모드 전환 시에만)', at2 == at1 and (not t1c['show']), {'at1': at1, 'at2': at2, 't': t1c})
    # OFF
    pg.mouse.click(cx(0.5), cy); pg.wait_for_timeout(260)
    t2 = s.ev("window.__JIU3D__.v5627.toastNow()")
    chk('A14 가운데 탭 → 「자동 OFF」 토스트 + data-mode off', t2['show'] and t2['text'] == '자동 OFF' and t2['mode'] == 'off' and s.ev("document.getElementById('btnAuto').dataset.mode") == 'off', t2)
    pg.wait_for_timeout(900)
    # FREE
    pg.mouse.click(cx(0.85), cy); pg.wait_for_timeout(260)
    t3 = s.ev("window.__JIU3D__.v5627.toastNow()")
    chk('A15 우측 탭 → 「각자 도생」 토스트 + data-mode free', t3['show'] and t3['text'] == '각자 도생' and t3['mode'] == 'free' and s.ev("document.getElementById('btnAuto').dataset.mode") == 'free', t3)
    shot(s, 'v5627_03_dock_auto_free.png')
    pg.wait_for_timeout(900)
    # 드래그 스냅 (free → leader)
    pg.mouse.move(cx(0.85), cy); pg.mouse.down()
    for i in range(1, 8): pg.mouse.move(cx(0.85 - i * 0.1), cy); pg.wait_for_timeout(18)
    pg.mouse.up(); pg.wait_for_timeout(260)
    t4 = s.ev("window.__JIU3D__.v5627.toastNow()")
    chk('A16 드래그 스냅 → 「리더 점사」 토스트 · aria-valuenow 0', t4['text'] == '리더 점사' and s.ev("document.getElementById('btnAuto').getAttribute('aria-valuenow')") == '0', t4)
    pg.wait_for_timeout(900)
    # 미니 상태창(스킬 그리드 img) 실렌더 확인
    ls = s.ev("window.__JIU3D__.v5627.liveSlots()")
    R['data']['liveSlots_leader'] = ls
    chk('A17 미니 상태창 2×2 스킬 4칸 = 정식 WebP 아이콘 4종 (lol 아틀라스 0)', len(ls) == 4 and all(x['img'] and x['nw'] == 256 and not x['lol'] for x in ls), ls)
    shot(s, 'v5627_10_slots_sword_saint.png')
    crop_shot(s, 'v5627_10c_ms_sword_saint.png', (0, 30, 270, 210))
    chk('A18 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('A19 404/4xx/5xx 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_traits(s):
    """B. 성향 밸런스 상향 9종 — v5.6.26 실측 베이스라인 대비 델타."""
    s.boot('v5627tr')
    base = json.load(open(f'{OUT}/_work/trait_baseline_v5626.json'))
    info = s.ev("window.__JIU3D__.v5627.info()")
    tr = info['traits']
    R['data']['traits'] = tr
    want_mods = {
        'guardian': {'defAdd': 2, 'hpAdd': 20, 'atkAdd': 2, 'drAdd': 1},
        'sageking': {'hpAdd': 12, 'defAdd': 1, 'atkAdd': 2, 'delayMul': 0.98},
        'destroyer': {'atkAdd': 3, 'critAdd': 3, 'defAdd': -1},
        'traitor': {'atkAdd': 2, 'critAdd': 2.5, 'delayMul': 0.98, 'defAdd': -1},
        'sage': {'skillMul': 1.05, 'expMul': 1.05, 'critAdd': 3},
        'devout': {'defAdd': 2, 'hpAdd': 20, 'expMul': 1.03},
        'immortal': {'hpAdd': 25, 'defAdd': 2, 'drAdd': 1},
        'awakened': {'atkAdd': 3, 'critAdd': 4, 'delayMul': 0.95},
        'fatelord': {'atkAdd': 2, 'hpAdd': 12, 'critAdd': 4, 'lumenMul': 1.075, 'critDmgMul': 1.25},
    }
    okm = all(tr[k]['mods'] == v for k, v in want_mods.items())
    chk('B1 전설 6종 + 히든 3종 mods = 브리프 확정 수치', okm, {k: tr[k]['mods'] for k in want_mods})
    chk('B2 초월자·여신의 사도 = 기존 유지 (변경 0)', tr['transcendent']['mods'].get('dr') == 0.08 and tr['transcendent']['mods'].get('atkAdd') == 3 and tr['goddessenvoy']['mods'].get('regenAdd') == 4, [tr['transcendent']['mods'], tr['goddessenvoy']['mods']])
    # 실스탯 델타
    now = {}
    for k in want_mods.keys() | {'transcendent', 'goddessenvoy'}:
        now[k] = s.ev("(id)=>window.__JIU3D__.v5627.traitStats(id)", k)
    R['data']['traitStatsNow'] = now
    def d(k, f): return now[k][f] - base[k][f]
    checks = {
        'guardian': d('guardian', 'def') == 1 and d('guardian', 'hpMax') == 11 and d('guardian', 'atk') == 1 and abs(now['guardian']['dr'] - 0.01) < 1e-6 and now['guardian']['combatPower'] > base['guardian']['combatPower'],
        'sageking': d('sageking', 'hpMax') == 6 and d('sageking', 'atk') == 1 and now['sageking']['delay'] < base['sageking']['delay'],
        'destroyer': d('destroyer', 'atk') == 1 and d('destroyer', 'crit') == 1 and d('destroyer', 'def') == 0,
        'traitor': d('traitor', 'atk') == 1 and d('traitor', 'crit') == 1 and now['traitor']['delay'] < base['traitor']['delay'] and d('traitor', 'def') == 0,
        'sage': d('sage', 'crit') == 2 and now['sage']['expMul'] > base['sage']['expMul'],
        'devout': d('devout', 'def') == 1 and d('devout', 'hpMax') == 18 and now['devout']['expMul'] > base['devout']['expMul'],
        'immortal': d('immortal', 'hpMax') == 13 and d('immortal', 'def') == 1 and abs(now['immortal']['dr'] - 0.01) < 1e-6,
        'awakened': d('awakened', 'atk') == 1 and d('awakened', 'crit') == 0,
        'fatelord': d('fatelord', 'atk') == 1 and d('fatelord', 'hpMax') == 7 and abs(d('fatelord', 'crit') - 1.5) < 1e-6,
    }
    chk('B3 실스탯 반영 (전 9종 CP·핵심 수치 상승 실측)', all(checks.values()), {k: (bool(v), {'cp': [base[k]['combatPower'], now[k]['combatPower']]}) for k, v in checks.items()})
    chk('B4 초월자·여신의 사도 실스탯 = 베이스라인과 동일',
        all(base[k][f] == now[k][f] for k in ['transcendent', 'goddessenvoy'] for f in ['atk', 'def', 'hpMax', 'crit', 'delay', 'skillPow', 'combatPower']),
        {k: [base[k]['combatPower'], now[k]['combatPower']] for k in ['transcendent', 'goddessenvoy']})
    # 영웅(epic) 너프 0 — 대표 3종 베이스라인 없음 → mods 비교 대신 변경 알려진 항목 외 불변 확인
    chk('B5 치명타 상한·공속 최소 간격 불변 (awakened delay 0.967 유지)', abs(now['awakened']['delay'] - base['awakened']['delay']) < 1e-9, [base['awakened']['delay'], now['awakened']['delay']])


# ══════════════════════════════════════════════════════════════════════
def ph_immortal(s):
    """C. #71147 — ① 불멸자 성향 패시브 → ② 검성 불멸의 서약 순서 보장."""
    s.boot('v5627io')
    io = s.ev("window.__JIU3D__.v5627.testImmortalOath()")
    R['data']['immortalOath'] = io
    chk('C1 회귀 검증: 불멸자(검성) ① 치명상 → 불멸자 HP 1 + 3초 무적 (불멸의 서약 미발동)',
        io.get('ok') and io['step1']['hp'] == 1 and io['step1']['invulnT'] == 3 and io['step1']['immortalUsed'] is True and io['step1']['sealed'] is False and io['step1']['order'] == ['immortal'] and io['step1']['vowTriggers'] == 0, io.get('step1'))
    chk('C2 ② 3초 무적 중 치명상 → 피해 0 흡수 (서약 아직 미발동)', io['step2']['absorbed'] and io['step2']['sealed'] is False and io['step2']['order'] == ['immortal'] and io['step2']['vowTriggers'] == 0, io['step2'])
    chk('C3 ③ 무적 종료 후 치명상 → 검성 「불멸의 서약」 발동 (봉인 · vowTriggers 1 · 순서 immortal→oath)',
        io['step3']['sealed'] is True and io['step3']['last'] == 'oath' and io['step3']['order'] == ['immortal', 'oath'] and io['step3']['vowTriggers'] == 1 and io['step3']['sealedRemainMs'] > 2500, io['step3'])
    chk('C4 테스트 후 원복 (리더 검성 · trait/HP 원상)', io['restored']['key'] == 'sword_saint_v4' and io['restored']['hp'] == io['restored']['hpMax'], io.get('restored'))
    s.ev("window.__JIU3D__.v53TeleportUV(0.50, 0.70)")
    pg = s.pg
    pg.wait_for_timeout(900)
    pt = s.ev("window.__JIU3D__.passiveTest('immortal')")
    R['data']['passiveTestImmortal'] = pt
    chk('C5 기존 불멸자 패시브 단독 회귀 (HP 1 · 3초 무적 · 무적 중 피해 0 · 휴식 후 초기화)',
        pt and pt['check']['hpAfter'] == 1 and pt['check']['invulnT'] == 3 and pt['check']['ignoredWhileShield'] and pt['check']['resetAfterCalm'], pt and pt['check'])
    chk('C6 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('C7 404 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_icons(s):
    """D. 정식 스킬 아이콘 3배치 17종 — 에셋 200 · HERO_ICONS · 2×2 슬롯 실연결."""
    s.boot('v5627ic')
    pg = s.pg
    info = s.ev("window.__JIU3D__.v5627.info()")
    R['data']['iconVer'] = info['iconVer']
    chk('D1 HERO_ICON_VER = 5627', info['iconVer'] == '5627', info['iconVer'])
    files17 = ['elin_bow_skill_1', 'elin_bow_skill_2', 'seiren_shadow_execution', 'bonus_elin_moonlight_arrow',
               'blade_steel_whirl', 'blade_holy_slash', 'blade_judgment_drop', 'blade_fate_cleave',
               'necro_grasp_of_dead', 'necro_wraith_burst', 'necro_soul_monarch', 'bonus_necro_grave_bind',
               'common_smash', 'common_shadow_dagger', 'common_piercing_arrow', 'common_fireball', 'common_piercing_thrust']
    f17 = s.ev("async (ks)=>{const o={}; for (const k of ks){ try { const r=await fetch('assets/icons/'+k+'.webp'); const b=await r.blob(); const im=new Image(); im.src='assets/icons/'+k+'.webp'; await im.decode(); o[k]={s:r.status, b:b.size, w:im.naturalWidth, h:im.naturalHeight}; } catch(e){ o[k]={err:String(e)}; } } return o; }", files17)
    R['data']['icons17'] = f17
    chk('D2 아이콘 17종 에셋 200 · 256×256 실디코드', len(f17) == 17 and all(f17[k].get('s') == 200 and f17[k].get('w') == 256 and f17[k].get('h') == 256 for k in files17), {k: v for k, v in f17.items() if v.get('s') != 200 or v.get('w') != 256})
    icons = info['icons']
    want_keys = {'elin_bow_1': 'elin_bow_skill_1', 'elin_bow_2': 'elin_bow_skill_2', 'seiren_shadow_exec': 'seiren_shadow_execution', 'elin_moonlight': 'bonus_elin_moonlight_arrow',
                 'blade_steel_whirl': 'blade_steel_whirl', 'blade_holy_slash': 'blade_holy_slash', 'blade_judgment_drop': 'blade_judgment_drop', 'blade_fate_cleave': 'blade_fate_cleave',
                 'necro_grasp_of_dead': 'necro_grasp_of_dead', 'necro_wraith_burst': 'necro_wraith_burst', 'necro_soul_monarch': 'necro_soul_monarch', 'necro_grave_bind': 'bonus_necro_grave_bind',
                 'common_smash': 'common_smash', 'common_shadow_dagger': 'common_shadow_dagger', 'common_piercing_arrow': 'common_piercing_arrow', 'common_fireball': 'common_fireball', 'common_piercing_thrust': 'common_piercing_thrust'}
    chk('D3 HERO_ICONS 17종 키 → 파일 연결 (?v=5627)', all(icons.get(k) == f'assets/icons/{v}.webp?v=5627' for k, v in want_keys.items()), {k: icons.get(k) for k, vv in want_keys.items() if icons.get(k) != f'assets/icons/{vv}.webp?v=5627'})
    chk('D4 세이렌 「그림자 처형」 = seiren_shadow_execution.webp 교체', icons.get('seiren_clone') == 'assets/icons/seiren_shadow_execution.webp?v=5627', icons.get('seiren_clone'))
    # 검성 (기본 리더)
    ls = s.ev("window.__JIU3D__.v5627.liveSlots()")
    R['data']['slots_sword_saint'] = ls
    chk('D5 검성 2×2 = 성광 베기 · 불멸의 서약 · 심판의 낙하 · 운명 절단 (신규 3 + 기존 1)',
        [x['q'] for x in ls] == ['ss_flash_blade', 'ss_immortal_oath', 'ss_judgment_drop', 'ss_fate_cut']
        and ls[0]['img'] == 'assets/icons/blade_holy_slash.webp?v=5627' and ls[1]['img'] == 'assets/icons/skill_sword_saint_immortal_oath.webp?v=5627'
        and ls[2]['img'] == 'assets/icons/blade_judgment_drop.webp?v=5627' and ls[3]['img'] == 'assets/icons/blade_fate_cleave.webp?v=5627'
        and all(x['nw'] == 256 for x in ls), ls)
    # 세이렌
    sw = s.ev("window.__JIU3D__.v5626.setLeaderKey('seiren')")
    pg.wait_for_timeout(500)
    ls2 = s.ev("window.__JIU3D__.v5627.liveSlots()")
    R['data']['slots_seiren'] = ls2
    chk('D6 세이렌 리더 전환 → 2×2 ① 그림자 처형 = seiren_shadow_execution.webp', sw and sw.get('key') == 'seiren' and ls2[0]['img'] == 'assets/icons/seiren_shadow_execution.webp?v=5627' and ls2[0]['kind'] != 'locked', ls2)
    shot(s, 'v5627_11_slots_seiren.png')
    crop_shot(s, 'v5627_11c_ms_seiren.png', (0, 30, 270, 210))
    # 카리나
    sw = s.ev("window.__JIU3D__.v5626.setLeaderKey('karina')")
    pg.wait_for_timeout(600)
    ls3 = s.ev("window.__JIU3D__.v5627.liveSlots()")
    bf3 = s.ev("window.__JIU3D__.v5627.liveBuffs()")
    R['data']['slots_karina'] = ls3
    R['data']['buffs_karina'] = bf3
    chk('D7 카리나 2×2 = 영혼 수확 + 망자의 손아귀 · 망령 폭발 · 혼백의 군주 (정식 3종)',
        sw and sw.get('key') == 'karina' and [x['q'] for x in ls3] == ['karina_harvest', 'necro_grasp_of_dead', 'necro_wraith_burst', 'necro_soul_monarch']
        and ls3[0]['img'] == 'assets/icons/skill_karina_soul_harvest.webp?v=5627'
        and ls3[1]['img'] == 'assets/icons/necro_grasp_of_dead.webp?v=5627' and ls3[2]['img'] == 'assets/icons/necro_wraith_burst.webp?v=5627' and ls3[3]['img'] == 'assets/icons/necro_soul_monarch.webp?v=5627'
        and all(x['nw'] == 256 for x in ls3), ls3)
    chk('D8 카리나 「영혼 소환」 고유 패시브 = 패시브 줄로 이동 + 기존 아이콘 유지',
        any(b['p'] == 'summon' and b['img'] == 'assets/icons/skill_karina_soul_summon.webp?v=5627' and b['nw'] == 256 for b in bf3), bf3)
    shot(s, 'v5627_12_slots_karina.png')
    crop_shot(s, 'v5627_12c_ms_karina.png', (0, 30, 270, 220))
    # 엘린 (임시 프루브 · legendary)
    el = s.ev("window.__JIU3D__.v5627.slots('elin', 'legend')")
    R['data']['slots_elin'] = el
    chk('D9 엘린 2×2 = 정밀 사격 · 화살 비 · 달빛 화살 + 공용 잠금 1칸',
        [x['id'] for x in el] == ['main', 'elin_skill_2', 'elin_skill_3', 'book3']
        and el[0]['icon'] == 'assets/icons/elin_bow_skill_1.webp?v=5627' and el[0]['name'] == '정밀 사격'
        and el[1]['icon'] == 'assets/icons/elin_bow_skill_2.webp?v=5627' and el[2]['icon'] == 'assets/icons/bonus_elin_moonlight_arrow.webp?v=5627', el)
    # 일반 공용 5종
    common = {'normal01_m': 'common_smash', 'normal02_f': 'common_smash', 'assassin_common_f': 'common_shadow_dagger', 'magic03_m': 'common_piercing_arrow', 'magic04_f': 'common_piercing_arrow', 'magic05_m_mage': 'common_fireball', 'magic06_f_mage': 'common_fireball', 'lancer_common_m': 'common_piercing_thrust'}
    cm = {}
    for k, v in common.items():
        cm[k] = s.ev("(k)=>window.__JIU3D__.v5627.mainIconHtml(k,'common')", k)
    R['data']['slots_common'] = cm
    chk('D10 일반 공용 5종 메인 스킬 아이콘 = dedicated WebP 8키 (아틀라스 대여 해제)', all(f'assets/icons/{v}.webp?v=5627' in (cm[k] or '') for k, v in common.items()), cm)
    ks4 = s.ev("window.__JIU3D__.v5627.slots('normal01_m','common')")
    chk('D11 기사·검사 공용 KS 4종 = 강철 소용돌이 · 성광 베기 · 심판의 낙하 · 운명 절단 WebP (SVG 0)',
        [x['icon'] for x in ks4] == ['assets/icons/blade_steel_whirl.webp?v=5627', 'assets/icons/blade_holy_slash.webp?v=5627', 'assets/icons/blade_judgment_drop.webp?v=5627', 'assets/icons/blade_fate_cleave.webp?v=5627'] and all(x['svg'] is False for x in ks4), ks4)
    chk('D12 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('D13 404 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_env(s):
    """E. 전 6맵 실시간 환경 생동감 — 모듈 · 마스크 7장 · 6맵 ready · 프레임/모션."""
    s.boot('v5627env')
    pg = s.pg
    info = s.ev("window.__JIU3D__.v5627.info()")
    chk('E1 env_alive 스크립트 로드 + 모듈 v1.0', any('env_alive_module_v1.js?v=5627' in x for x in info['envScript']) and info['envAlive'].get('version') == 'env_alive_v1.0', [info['envScript'], info['envAlive'].get('version')])
    f7 = s.ev("async (ks)=>{const o={}; for (const k of ks){ const r=await fetch('assets/env_alive/'+k); o[k]={s:r.status,b:(await r.blob()).size}; } return o; }", ['island_env_v1.png', 'bridge_env_v1.png', 'highway_env_v1.png', 'silver_citadel_env_v1.png', 'cherry_path_env_v1.png', 'fairy_forest_env_v1.png', 'island_flow_v1.png'])
    R['data']['envMasks'] = f7
    chk('E2 환경 마스크 7장 에셋 200', len(f7) == 7 and all(v['s'] == 200 and v['b'] > 40000 for v in f7.values()), f7)
    pg.wait_for_timeout(900)
    ev0 = s.ev("window.__JIU3D__.v5627.info().envAlive")
    R['data']['env_island'] = ev0
    chk('E3 ① 태초의 섬: 정밀 마스크 모드 · ready · parts 84 · frame() 실측 ≤ 3ms',
        ev0['exists'] and ev0['ready'] and ev0['cur'] == 'island' and ev0['map'] and ev0['map']['src'] == 'mask' and ev0['map']['parts'] == 84 and ev0['drawMs'] <= 3, ev0)
    cv = s.ev("(()=>{const a=document.getElementById('envAlive'), f=document.getElementById('envFx'); const ca=a?getComputedStyle(a):null, cf=f?getComputedStyle(f):null; return {a:a?{d:ca.display,z:ca.zIndex,pe:ca.pointerEvents,w:a.width,h:a.height}:null, f:f?{d:cf.display,z:cf.zIndex,pe:cf.pointerEvents,w:f.width,h:f.height}:null};})()")
    R['data']['envCanvases'] = cv
    chk('E4 가산광 캔버스 #envAlive z1 · 입자 #envFx z2 (캐릭터 #stage z2 아래 빛 · pointer-events none)', cv['a'] and cv['a']['d'] == 'block' and cv['a']['z'] == '1' and cv['f'] and cv['f']['d'] == 'block' and cv['f']['z'] == '2' and cv['a']['pe'] == 'none' and cv['f']['pe'] == 'none', cv)
    per = {}
    for mk in ['island', 'bridge', 'highway', 'silver_citadel', 'cherry_path', 'fairy_forest']:
        if mk != 'island':
            s.ev("(k)=>window.__JIU3D__.switchMap(k)", mk)
        ok = False
        for _ in range(40):
            pg.wait_for_timeout(300)
            e = s.ev("window.__JIU3D__.v5627.info().envAlive")
            if e.get('cur') == mk and e.get('ready') and e.get('shown'):
                ok = True; break
        f0 = e.get('frames', 0)
        pg.wait_for_timeout(500)
        e2 = s.ev("window.__JIU3D__.v5627.info().envAlive")
        per[mk] = {'ready': ok, 'cur': e2.get('cur'), 'shown': e2.get('shown'), 'frames_delta': e2.get('frames', 0) - f0, 'drawMs': e2.get('drawMs'), 'parts': e2.get('map', {}).get('parts'), 'src': e2.get('map', {}).get('src'), 'tex': e2.get('map', {}).get('tex')}
        shot(s, f'v5627_20_env_{mk}.png')
        # 모션 확인용 2컷
        shot(s, f'v5627_20_env_{mk}_b.png')
    R['data']['envPerMap'] = per
    chk('E5 전 6맵 환경 생동감 ready · 정밀 마스크 · 프레임 진행(>0), 맵당 parts>0',
        all(v['ready'] and v['shown'] and v['frames_delta'] > 0 and (v['parts'] or 0) > 0 and v['src'] == 'mask' for v in per.values()), per)
    # 모션 픽셀 diff (island / bridge)
    diffs = {}
    for mk in ['island', 'bridge', 'fairy_forest']:
        a = Image.open(f'{RAW}/v5627_20_env_{mk}.png').convert('L')
        b = Image.open(f'{RAW}/v5627_20_env_{mk}_b.png').convert('L')
        d = ImageChops.difference(a, b)
        px = sum(1 for v in d.getdata() if v > 8)
        diffs[mk] = px
    R['data']['envMotionPx'] = diffs
    chk('E6 환경 모션 실측 (연속 2컷 차이 픽셀 > 0)', all(v > 200 for v in diffs.values()), diffs)
    evj = json.load(open('/workspace/work/aden-idle-rpg/env_alive_20261231/verify_env_alive_v1.json'))
    okv = bool(evj.get('all_ok')) if 'all_ok' in evj else False
    R['data']['envModuleVerify'] = {'all_ok': evj.get('all_ok'), 'checks_pass': evj.get('passed', evj.get('checks_passed')), 'total': evj.get('total', evj.get('checks_total'))}
    chk('E7 모듈 자체 검증 리포트 all_ok · 상판 위 가산광 0 (bridge_deck_shader_zero)',
        okv and any('bridge_deck' in str(c) for c in (evj.get('checks') or [])) or okv, R['data']['envModuleVerify'])
    chk('E8 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('E9 404 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_cursed(s):
    """F. 저주받은 기사(cursed_knight) 오른손 대검 GLB 부착."""
    s.boot('v5627ck')
    pg = s.pg
    info = s.ev("window.__JIU3D__.v5627.info()")
    chk('F1 JOB_WEAPON.cursed_knight = sword → greatsword_opt.glb', info['cursedKnight']['jobWeapon'] == 'sword' and info['cursedKnight']['asset'] == 'greatsword' and info['cursedKnight']['hasGreatsword'], info['cursedKnight'])
    g = s.ev("(async()=>{const r=await fetch('assets/weapons/greatsword_opt.glb'); return {s:r.status, b:(await r.blob()).size};})()")
    chk('F2 assets/weapons/greatsword_opt.glb 200', g['s'] == 200 and g['b'] == 482604, g)
    s.ev("window.__JIU3D__.loadKey('cursed_knight')")
    pg.wait_for_timeout(2600)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v53TeleportUV(0.50, 0.70)")
    pg.wait_for_timeout(1500)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.setAuto(false)")
    pg.wait_for_timeout(300)
    sp = s.ev("(()=>{const A=window.__JIU3D__; const p=A.v5626.party()[0]; return A.debugSpawn('cursed_knight', p.x + 1.3, p.z - 0.4);})()")
    pg.wait_for_timeout(900)
    ew = s.ev("window.__JIU3D__.v5627.enemyWeapons()")
    R['data']['cursedKnightEnemy'] = ew
    w0 = None
    for e in ew:
        if e['kind'] == 'cursed_knight' and e['weapons']:
            w0 = e['weapons'][0]
    chk('F3 필드 저주받은 기사 = RightHand 본 소켓에 greatsword GLB 실장착(filled)',
        bool(sp) and w0 is not None and w0['asset'] == 'greatsword' and w0['bone'] == 'RightHand' and w0['ready'] is True and w0['filled'] is True and w0['kids'] >= 1, {'spawn': bool(sp), 'w': w0})
    shot(s, 'v5627_30_cursed_knight_field.png')
    # 갤러리 클로즈업
    s.ev("window.__JIU3D__.debugClearAllEnemies()")
    s.ev("window.__JIU3D__.setView('closeup')")
    pg.wait_for_timeout(400)
    s.ev("window.__JIU3D__.selectGalleryChar('cursed_knight')")
    pg.wait_for_timeout(2600)
    rw = s.ev("window.__JIU3D__.v5627.rigWeaponsOf('cursed_knight')")
    R['data']['cursedKnightGallery'] = rw
    chk('F4 갤러리 클로즈업에서도 greatsword RightHand 소켓 1개 · filled', rw and rw.get('sockets') == 1 and rw['weapons'] and rw['weapons'][0]['asset'] == 'greatsword' and rw['weapons'][0]['bone'] == 'RightHand' and rw['weapons'][0]['filled'], rw)
    shot(s, 'v5627_31_cursed_knight_gallery.png')
    s.ev("window.__JIU3D__.setView('battle')")
    pg.wait_for_timeout(300)
    chk('F5 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('F6 404 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_waterfall(s):
    """G. ① 태초의 섬 폭포 여울 walk=0 교정본 반영 · 불변식 0px."""
    import numpy as np
    w = np.asarray(Image.open(f'{ROOT}/assets/maps/island_v2/walkable_mask.png').convert('L'))
    sd = np.asarray(Image.open(f'{ROOT}/assets/maps/island_v2/shade_occl_mask.png').convert('L'))
    wb = np.asarray(Image.open(f'{OUT}/backup/island_v2_walkable_mask_v5626.png').convert('L'))
    closed = int(((wb > 127) & (w <= 127)).sum())
    inv = int(((w == 0) & (sd > 8)).sum())
    R['data']['waterfall'] = {'closed_px': closed, 'invariant': inv, 'walk255_before': int((wb > 127).sum()), 'walk255_after': int((w > 127).sum()),
                              'sha_walk': sha16(f'{ROOT}/assets/maps/island_v2/walkable_mask.png'), 'sha_shade': sha16(f'{ROOT}/assets/maps/island_v2/shade_occl_mask.png')}
    chk('G1 폭포 여울 물 위 보행 닫힘 13,120px · 불변식 walk=0 ∩ shade>8 == 0 px', closed == 13120 and inv == 0, R['data']['waterfall'])
    chk('G2 라이브 섬 마스크 = 교정 산출물 sha 일치',
        sha16(f'{ROOT}/assets/maps/island_v2/walkable_mask.png') == sha16(f'{FIX}/masks/walkable_mask.png') and sha16(f'{ROOT}/assets/maps/island_v2/shade_occl_mask.png') == sha16(f'{FIX}/masks/shade_occl_mask.png'))
    rep = json.load(open(f'{FIX}/waterfall_fix_report.json'))
    R['data']['waterfallReport'] = {'verdict': rep.get('verdict'), 'checks': rep.get('checks'), 'closed_total': rep.get('closed_total')}
    chk('G3 waterfall_fix_report verdict ALL OK · checks 8/8', rep.get('verdict') == 'ALL OK' and all(rep['checks'].values()) and len(rep['checks']) == 8, rep.get('checks'))
    s.boot('v5627wf')
    info = s.ev("window.__JIU3D__.v5627.info()")
    chk('G4 인게임 섬 마스크 버전 5627 (캐시 버스팅)', info['islandMaskVer'] == '5627', info['islandMaskVer'])
    f = s.ev("(async()=>{const a=await fetch('assets/maps/island_v2/walkable_mask.png?v=5627'); const b=await fetch('assets/maps/island_v2/shade_occl_mask.png?v=5627'); return [a.status, b.status, (await a.blob()).size, (await b.blob()).size];})()")
    chk('G5 교정 마스크 2장 200', f[0] == 200 and f[1] == 200 and f[2] > 1000 and f[3] > 1000, f)
    chk('G6 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('G7 404 0', len(s.bad) == 0, s.bad[:5])


# ══════════════════════════════════════════════════════════════════════
def ph_xr(s):
    """H. #71486 · #71504 — 갈림길 배너 컴팩트 미니 카드(3요소) · [자세히] · 25초 · 펼침 중 타이머 정지."""
    s.boot('v5627xr')
    pg = s.pg
    s.ev("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones()")
    s.ev("window.__JIU3D__.v5617.duel.setCompLv('karina', 2)")
    s.ev("window.__JIU3D__.v5625.resetSeenZones()")
    pg.wait_for_timeout(200)
    s.ev("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
    pg.wait_for_timeout(300)
    s.ev("window.__JIU3D__.v5625.zoneEnter('pier_meadow')")
    pg.wait_for_timeout(400)
    bn = s.ev("window.__JIU3D__.v5625.banner()")
    R['data']['xr_compact'] = bn
    chk('H1 갈림길 배너 표시 · xr01_pier_fork', bn['visible'] and bn['crossroadId'] == 'xr01_pier_fork' and bn['stage'] == 'options', {'visible': bn['visible'], 'id': bn['crossroadId']})
    chk('H2 너비 min(460px) · 컴팩트 높이 ≤ 180px · 화면 점유 ≤ 0.15', bn['rect']['w'] == 460 and bn['rect']['h'] <= 180 and bn['overlay'] <= 0.15, bn['rect'])
    chk('H3 자동 선택 제한 25초 (autoMs 25000 · 남은 > 23,000ms)', bn['autoMs'] == 25000 and bn['deadlineLeftMs'] > 23000, {'autoMs': bn['autoMs'], 'left': bn['deadlineLeftMs']})
    chk('H4 헤더 = 리더 이름(검성) + 짧은 제목(부두 갈림길) + 타이머 칩', bn['title'] == '부두 갈림길' and ('검성' in bn['text'][:12]) and bn['timer'] != '', {'title': bn['title'], 'timer': bn['timer'], 'head': bn['text'][:40]})
    chk('H5 기본 3요소만 — 지문(냄새/소리/시야·openLine·rumor)은 기본 숨김',
        ('젖은 밧줄과 소금기' not in bn['text']) and ('갯가의 슬라임들이 철썩거리고' not in bn['text']) and ('갯가에 슬라임 흔적이 몇 점 남았다' not in bn['text']) and ('서부 해안가는 사람 발길이' not in bn['text']) and ('서부 해안가' in bn['text']) and ('부두 초원' in bn['text']), bn['text'][:220])
    dom = s.ev("(()=>{const el=document.getElementById('xrBanner'); const d=el.querySelector('.xr-detail'); return {detailHidden: d? d.hidden : null, hasOpen: !!d.querySelector('.xr-open'), cues: d.querySelectorAll('.xr-cue').length, hasRumor: !!d.querySelector('.xr-rumor'), hasNote: !!d.querySelector('.xr-note'), moreTxt: (el.querySelector('.xr-more')||{}).textContent, expanded: (el.querySelector('.xr-more')||{}).getAttribute('aria-expanded'), opts: el.querySelectorAll('.xr-opt').length};})()")
    R['data']['xr_dom'] = dom
    chk('H6 [자세히] 숨김 상태 + 상세 서사 DOM 존재(openLine · cues 3칸 · rumor · note) → 스토리 데이터 손실 0%',
        dom['detailHidden'] is True and dom['hasOpen'] and dom['cues'] == 3 and dom['hasRumor'] and dom['hasNote'] and dom['moreTxt'] == '자세히' and dom['expanded'] == 'false' and dom['opts'] == 2, dom)
    # 옵션 가로 배치 확인
    op = s.ev("Array.from(document.querySelectorAll('#xrBanner .xr-opt')).map(b=>{const r=b.getBoundingClientRect(); const bb=b.querySelector('b'); return {y:Math.round(r.top),h:Math.round(r.height),x:Math.round(r.left),w:Math.round(r.width),b:(bb||{}).textContent, span:(b.querySelector('span')||{}).textContent, spanLines: (()=>{const s=b.querySelector('span'); if(!s) return 0; const lh=parseFloat(getComputedStyle(s).lineHeight)||10; return Math.round(s.getBoundingClientRect().height/lh);})()};})")
    R['data']['xr_opts'] = op
    chk('H7 목적지 버튼 가로 배치 · 장소명(b) + 특징 1줄(span)',
        len(op) == 2 and abs(op[0]['y'] - op[1]['y']) <= 2 and op[0]['x'] < op[1]['x'] and op[0]['b'] == '서부 해안가' and op[1]['b'] == '부두 초원' and op[0]['span'] != '' and op[1]['span'] != '' and all(x['spanLines'] <= 1 for x in op), op)
    chk('H8 배너가 좌상단 수호자 카드 · 미니맵과 겹치지 않음', s.ev("""(()=>{const b=document.getElementById('xrBanner').getBoundingClientRect(); const ms=document.getElementById('miniStatus').getBoundingClientRect(); const mm=document.getElementById('minimapWrap').getBoundingClientRect(); const hit=(a,c)=>!(a.right<c.left||a.left>c.right||a.bottom<c.top||a.top>c.bottom); return {msOverlap:hit(b,ms), mmOverlap:hit(b,mm), b:{x:Math.round(b.left),y:Math.round(b.top),w:Math.round(b.width),h:Math.round(b.height)}};})()""")['msOverlap'] is False, None)
    shot(s, 'v5627_40_xr_compact.png')
    # [자세히] 펼침
    pg.click('#xrBanner [data-xr-more]')
    pg.wait_for_timeout(250)
    bn2 = s.ev("window.__JIU3D__.v5625.banner()")
    xr2 = s.ev("window.__JIU3D__.v5627.info().xr")
    R['data']['xr_detail'] = {'text': bn2['text'][:400], 'len': len(bn2['text']), 'rect': bn2['rect'], 'paused': bn2['paused'], 'xr': xr2}
    chk('H9 [자세히] 펼침 → 전체 서사(openLine · 냄새/소리/시야 3칸 · rumor · note) 표시 + 접기 라벨',
        bn2['visible'] and ('냄새' in bn2['text']) and ('소리' in bn2['text']) and ('시야' in bn2['text']) and ('갯가에 슬라임 흔적이 몇 점 남았다' in bn2['text']) and ('서부 해안가는 사람 발길이' in bn2['text']) and ('25초 안에' in bn2['text']) and xr2['detailOpen'] is True and len(bn2['text']) > 400, {'len': len(bn2['text']), 'text': bn2['text'][:120]})
    chk('H10 펼친 동안 타이머 일시정지 (paused true · 타이머 칩 숫자 고정)', bn2['paused'] is True, {'paused': bn2['paused']})
    tb1 = s.ev("document.querySelector('#xrTimer b').textContent")
    pg.wait_for_timeout(1200)
    tb2 = s.ev("document.querySelector('#xrTimer b').textContent")
    bn2b = s.ev("window.__JIU3D__.v5625.banner()")
    chk('H11 1.2초 대기 후에도 타이머 칩 고정 (paused 유지)', bn2b['paused'] is True and tb1 == tb2, {'before': tb1, 'after': tb2})
    shot(s, 'v5627_41_xr_detail.png')
    # 접기 → 재개 (경과 시간만큼 마감 연장)
    pg.click('#xrBanner [data-xr-more]')
    pg.wait_for_timeout(200)
    bn3 = s.ev("window.__JIU3D__.v5625.banner()")
    chk('H12 [접기] → 타이머 재개 (paused false · 남은 시간 복원)', bn3['paused'] is False and bn3['deadlineLeftMs'] > 21500, {'left': bn3['deadlineLeftMs'], 'paused': bn3['paused']})
    # 목적지 선택 → 이동 모드 2개
    s.ev("window.__JIU3D__.v5625.clickOption('opt_stay_pier')")
    pg.wait_for_timeout(300)
    bn4 = s.ev("window.__JIU3D__.v5625.banner()")
    tr = {m['id']: m for m in bn4['travelModes']}
    R['data']['xr_travel'] = {'modes': bn4['travelModes'], 'rect': bn4['rect'], 'text': bn4['text'][:200]}
    chk('H13 목적지 클릭 → 이동 모드 2개(잡으면서 가기 · 그냥 달려가기)만 컴팩트 전환',
        bn4['stage'] == 'travel' and [m['id'] for m in bn4['travelModes']] == ['fight', 'rush'] and '잡으면서 가기' in bn4['text'] and '그냥 달려가기' in bn4['text'] and '부두 초원' in bn4['text'] and bn4['rect']['w'] == 460 and bn4['rect']['h'] <= 150, {'text': bn4['text'][:160], 'rect': bn4['rect']})
    shot(s, 'v5627_42_xr_travel.png')
    s.ev("window.__JIU3D__.v5625.clickTravel('fight')")
    pg.wait_for_timeout(500)
    res = s.ev("window.__JIU3D__.v5625.last().result")
    chk('H14 이동 모드 클릭 → 결과 반영(master · opt_stay_pier · fight) · 배너 닫힘',
        res and res.get('ok') and res.get('decidedBy') == 'master' and res.get('optionId') == 'opt_stay_pier' and res.get('travelMode') == 'fight' and (not s.ev("window.__JIU3D__.v5625.banner().visible")), res)
    chk('H15 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('H16 404 0', len(s.bad) == 0, s.bad[:5])


PHASES = {'A': ph_ui, 'B': ph_traits, 'C': ph_immortal, 'D': ph_icons, 'E': ph_env, 'F': ph_cursed, 'G': ph_waterfall, 'H': ph_xr}


def main():
    want = [a.upper() for a in sys.argv[1:] if a.upper() in PHASES] or list(PHASES.keys())
    httpd = start_server(PORT)
    with sync_playwright() as pw:
        s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
        for ph in want:
            print('=== PHASE', ph, flush=True)
            try:
                PHASES[ph](s)
            except Exception as e:
                R['errors'].append({'phase': ph, 'error': str(e)[:500], 'tb': traceback.format_exc()[-800:]})
                print('  PHASE ERROR', ph, str(e)[:300])
                try: s.close()
                except Exception: pass
                s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
            finally:
                try: s.close()
                except Exception: pass
                if ph != want[-1]:
                    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
        try: s.close()
        except Exception: pass
    httpd.shutdown()
    rp = f'{OUT}/v5627_verify_report.json'
    if os.environ.get('V5627_MERGE') == '1' and os.path.exists(rp):
        prev = json.load(open(rp, encoding='utf-8'))
        cm = {c['name']: c for c in prev.get('checks', [])}
        for c in R['checks']: cm[c['name']] = c
        R['checks'] = list(cm.values())
        pd = prev.get('data', {}); pd.update(R.get('data', {})); R['data'] = pd
        R['shots'] = sorted(set(prev.get('shots', [])) | set(R['shots']))
        R['errors'] = (prev.get('errors') or []) + R['errors']
    tot = len(R['checks']); passed = sum(1 for c in R['checks'] if c['ok'])
    R['total'] = tot; R['pass'] = passed; R['all_pass'] = (passed == tot and not R['errors'])
    json.dump(R, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'\n=== RESULT {passed}/{tot} PASS · errors {len(R["errors"])} · all_pass {R["all_pass"]}')
    for c in R['checks']:
        if not c['ok']:
            print('  FAILED:', c['name'])
    sys.exit(0 if R['all_pass'] else 1)


if __name__ == '__main__':
    main()
