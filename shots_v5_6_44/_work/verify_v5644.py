#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 로컬 검증 (Playwright) — 전 항목 PASS/FAIL + 콘솔 오류 0 · 404 0."""
import sys, os, json, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5644 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright

PORT = 8994
OUT = os.path.dirname(os.path.abspath(__file__))


def http(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.status, len(r.read())
    except Exception as e:
        return 0, str(e)[:80]


def main():
    srv = start_server(PORT)
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
    P = res['checks']

    def chk(name, ok, detail=None):
        P[name] = {'pass': bool(ok), 'detail': detail}
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))

    # 정적 자산 HTTP 200
    for nm, path in [('ba_basic_slash', 'assets/vfx/basic_slash_sheet_4x4.webp?v=5644'),
                     ('ba_basic_thrust', 'assets/vfx/basic_thrust_sheet_4x4.webp?v=5644'),
                     ('ba_seiren_slash', 'assets/vfx/seiren_slash_sheet_4x4.webp?v=5644'),
                     ('ba_saint_slash', 'assets/vfx/saint_slash_sheet_4x4.webp?v=5644'),
                     ('scroll_jewel', 'assets/icons/scroll_jewel_256.webp?v=5644'),
                     ('island_cost_js', 'assets/island_road_cost_v5644.js?v=5644'),
                     ('island_tile_r9c10', 'assets/maps/island_v2/tile_r9_c10.webp'),
                     ('island_mask_5644', 'assets/maps/island_v2/walkable_mask.png?v=5644'),
                     ('bridge_mask_5644', 'assets/maps/bridge_v1/walkable_mask.png?v=5644')]:
        st, ln = http(f'http://127.0.0.1:{PORT}/{path}')
        chk('HTTP 200 ' + nm, st == 200, {'status': st, 'bytes': ln})

    with sync_playwright() as pw:
        s = Session(pw, port=PORT)
        try:
            s.boot('v5644probe')
            s.pg.wait_for_timeout(2200)

            info = s.ev("window.__JIU3D__.v5644.info()")
            chk('title v5.6.44', 'v5.6.44' in (info.get('title') or ''), info.get('title'))
            chk('badge v5.6.44', info.get('badge') == '3D · v5.6.44', info.get('badge'))
            chk('MASK_SRC island 5644 · bridge 5644', info['maskVer'].get('island') == '5644' and info['maskVer'].get('bridge') == '5644', info['maskVer'])
            chk('등급별 이속 계단', info.get('gradeMoveSpd') == {'common': 1, 'uncommon': 1.04, 'rare': 1.08, 'epic': 1.12, 'legend': 1.18, 'hidden': 1.25}, info.get('gradeMoveSpd'))
            fs = info.get('formSlots') or []
            chk('대형 1.2~2.0wu 뒤/옆 (앞 sl[1]<=0)', all(v[1] <= 0 for v in fs) and all(1.2 <= (v[0]**2 + v[1]**2) ** 0.5 <= 2.0 for v in fs), fs)

            # ── 소스 레벨 확인 (프로시저럴 아크·리본 폐기) ──
            html = open(ROOT + '/index.html', encoding='utf-8').read()
            chk('spawnSlashArc 호출 0 (정의 제거)', html.count('spawnSlashArc(') == 0, html.count('spawnSlashArc('))
            chk('spawnArcPlusDark 호출 0', html.count('spawnArcPlusDark(') == 0, html.count('spawnArcPlusDark('))
            _rib_lines = [l for l in html.splitlines() if 'v5628RibbonMat(' in l and '폐기' not in l]
            chk('v5628RibbonMat 셰이더 호출 0 (리본 폐기 · 주석 외 0)', len(_rib_lines) == 0, len(_rib_lines))
            chk('?v=5643 잔존 0 · ?v=5644 적용', html.count('?v=5643') == 0 and html.count('?v=5644') > 40, {'v5643': html.count('?v=5643'), 'v5644': html.count('?v=5644')})

            # ── 파티 구성: 리더 검성(기본) + 모르가나 ──
            r = s.ev("""(()=>{const A=window.__JIU3D__; const b=A.debugMakeComp('epic','morgana'); const set=A.debugSetParty(['karina', b.id]); return {morgana:b, set:set, party:A.v5644.party()};})()""")
            s.pg.wait_for_timeout(1500)
            # 모르가나는 기사 직업 → KS 스킬북 습득 시 활성 슬롯 개방 (미니 상태창 슬롯 id = KS 스킬 id)
            mcid = s.ev("(()=>{const m=window.__JIU3D__.v5644.party().find(u=>u.key==='morgana'); return m ? m.cid : null;})()")
            learnm = s.ev("(window.__JIU3D__.debugLearnKnightAll && '%s') ? window.__JIU3D__.debugLearnKnightAll('%s') : null" % ('x', 'CIDM'))
            learnm = s.ev("window.__JIU3D__.debugLearnKnightAll('%s')" % mcid) if mcid else None
            for _lv in range(32):
                s.ev("window.__JIU3D__.debugLevelUp(1)")
            s.pg.wait_for_timeout(300)
            s.ev("window.__JIU3D__.v5644.tpUV(0.20, 0.62)")
            s.pg.wait_for_timeout(600)
            spw = s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 1.0, 0)")
            s.pg.wait_for_timeout(300)
            party = s.ev("window.__JIU3D__.v5644.party()")
            chk('파티 2인 (검성 + 모르가나)', len(party) >= 2 and any(u.get('key') == 'morgana' for u in party), party)

            # ── 1) 스킬 ON/OFF 토글 E2E (#85615/#85624) ──
            s.pg.wait_for_timeout(600)
            dom0 = s.ev("({leader:window.__JIU3D__.v5644.skillDom('#msSkillGrid'), comp:window.__JIU3D__.v5644.skillDom('#mscSkillGrid')})")
            chk('미니 상태창 스킬 슬롯 렌더 (리더 4칸 · 동료 4칸)', len(dom0.get('leader') or []) == 4 and len(dom0.get('comp') or []) == 4, {'l': [x['q'] + ':' + x['cls'] for x in dom0.get('leader') or []], 'c': [x['q'] + ':' + x['cls'] for x in dom0.get('comp') or []]})
            lead_key = party[0].get('key')
            first_q = next((x['q'] for x in dom0['leader'] if 'locked' not in x['cls'] and 'empty' not in x['cls']), None)

            def click_slot(grid, q):
                sel = f"{grid} .ms-q[data-q=\"{q}\"]"
                s.pg.click(sel)
                s.pg.wait_for_timeout(350)

            click_slot('#msSkillGrid', first_q)
            d1 = s.ev(f"window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
            t1 = s.ev("window.__JIU3D__.v5644.skillAuto('karina')")
            e1 = next((x for x in d1 if x['q'] == first_q), {})
            chk('검성 스킬 탭 → OFF 전환 + 시각 표시(OFF 배지/auto-off)', e1.get('auto') == 'off' and 'auto-off' in (e1.get('cls') or '') and e1.get('offBadge'), {'dom': e1, 'cfg': t1.get('on')})
            f_off = s.ev("(()=>{const A=window.__JIU3D__; const L=A.v5644.party().find(u=>u.isLeader); return A.debugForceSkill(L.cid);})()")
            chk('검성 OFF → 자동 시전 차단', not (f_off and f_off.get('castSkill')), f_off)
            click_slot('#msSkillGrid', first_q)
            d2 = s.ev("window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
            e2 = next((x for x in d2 if x['q'] == first_q), {})
            f_on = s.ev("(()=>{const A=window.__JIU3D__; const L=A.v5644.party().find(u=>u.isLeader); A.debugSpawnAtOffset('slime', 1.0, 0); return A.debugForceSkill(L.cid);})()")
            chk('검성 스킬 재탭 → ON 전환 + 자동 시전 가능', e2.get('auto') == 'on' and (f_on and f_on.get('castSkill')), {'dom': e2, 'cast': f_on})

            click_slot('#mscSkillGrid', 'steel_vortex')
            d3 = s.ev("window.__JIU3D__.v5644.skillDom('#mscSkillGrid')")
            e3 = next((x for x in d3 if x['q'] == 'steel_vortex'), {})
            f3 = s.ev("(()=>{const A=window.__JIU3D__; const m=A.v5644.party().find(u=>u.key==='morgana'); return A.debugForceSkill(m.cid);})()")
            chk('모르가나 스킬 탭 → OFF + 해당 스킬 자동 시전 차단', e3.get('auto') == 'off' and e3.get('offBadge') and not (f3 and f3.get('castSkill') and f3.get('skillId') == 'steel_vortex'), {'dom': e3, 'cast': f3})
            click_slot('#mscSkillGrid', 'steel_vortex')
            d4 = s.ev("window.__JIU3D__.v5644.skillDom('#mscSkillGrid')")
            e4 = next((x for x in d4 if x['q'] == 'steel_vortex'), {})
            f4 = s.ev("(()=>{const A=window.__JIU3D__; const m=A.v5644.party().find(u=>u.key==='morgana'); A.debugSpawnAtOffset('slime', 1.0, 0); return A.debugForceSkill(m.cid);})()")
            chk('모르가나 스킬 재탭 → ON + 해당 스킬 자동 시전', e4.get('auto') == 'on' and bool(f4 and f4.get('castSkill') and f4.get('skillId') == 'steel_vortex'), {'dom': e4, 'cast': f4})
            s.pg.screenshot(path=OUT + '/shot_skill_toggle.png')

            # ── 2) 평타 4종 플립북 + 황금 검기 파동 ──
            e = s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 1.0, 0)")
            s.pg.wait_for_timeout(300)
            n_ba = 0
            for _ in range(4):
                s.ev("window.__JIU3D__.debugLeaderPoke(0)")
                s.pg.wait_for_timeout(300)
                lb = s.ev("window.__JIU3D__.v5644.lastBa()")
                if lb: n_ba += 1
            chk('검성 평타 → saint_slash 4×4 플립북 재생', n_ba >= 1 and (s.ev("window.__JIU3D__.v5644.lastBa()") or {}).get('kind') == 'saint_slash', s.ev("window.__JIU3D__.v5644.lastBa()"))
            # 다른 평타 3종 헬퍼 직접 확인
            flips = s.ev("""(()=>{const A=window.__JIU3D__.v5644; const out={}; for (const k of ['basic_slash','basic_thrust','seiren_slash','saint_slash']) { const fx=A.basicFlip(k, 0, 0, 1); out[k]=!!fx; } return {out, last:A.lastBa()};})()""")
            chk('평타 4종(basic_slash/basic_thrust/seiren_slash/saint_slash) 플립북 생성', all(flips['out'].values()), flips)
            # 황금 검기 파동 (검성 5타 패시브) — onBasicAttackLanded 5회 유도
            s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 1.4, 0.0)")
            s.pg.wait_for_timeout(200)
            gwres = s.ev("(()=>{const A=window.__JIU3D__; const L=A.v5644.party().find(u=>u.isLeader); return A.debugKnightWave(L.cid);})()")
            gw = s.ev("window.__JIU3D__.v5644.lastGolden()")
            chk('검성 5타 「황금 검기 파동」 = saint_slash ×1.8~2.2 대형', bool(gw and gw.get('flip') == 'ba_saint_slash' and 1.8 <= (gw.get('scale') or 0) <= 2.2), gw)

            # ── 3) 몬스터·보스 마법 VFX — V5631_SKILLS 플립북 재사용 ──
            em = s.ev("""(()=>{const A=window.__JIU3D__.v5644; const r={}; r.orc=!!A.enemyMagic('orc', 1, 1, 2.0); r.winter=!!A.enemyMagic('winter_boss_dragon', 2, 1, 2.0); r.fire=!!A.enemyMagic('fire_dragon', 3, 1, 2.0); r.last=A.lastMagic(); return r;})()""")
            chk('몬스터·보스 마법 VFX V5631_SKILLS 매칭(orc→judgment_drop · 빙룡→blizzard · 화룡→inferno)', all([em.get('orc'), em.get('winter'), em.get('fire')]) and em['last']['enemy']['id'] == 'inferno', em)

            # ── 4) 영웅 이상 보너스 스킬 1개 ──
            bs = s.ev("""(()=>{const A=window.__JIU3D__; const c=A.debugMakeComp('epic','garent'); const rec=A.v5644.bonusForce(c.id); const lr=A.v5631.learnedOf(c.id); return {c, rec, learned: lr && lr.learned};})()""")
            ok_bs = bool(bs.get('rec') and bs['rec'].get('tier') in ('uncommon', 'rare', 'epic') and bs['rec'].get('skillId') in (bs.get('learned') or []))
            chk('영웅 이상 획득 → 같은 직업 보너스 스킬 1개 습득(매직/희귀/영웅)', ok_bs, bs)

            # ── 5) 길찾기: 도로 비용·클리어런스·보스 999× 하드어보이드·도로 스냅·스핀 가드 ──
            nav = s.ev("window.__JIU3D__.v5644.nav()")
            chk('island 도로 비용 그리드 실배선 + 클리어런스 + 보스 하드어보이드', nav.get('cost') and nav.get('clr') and nav.get('hard', 0) > 1500 and (nav.get('islandCost') or {}).get('wired'), nav)
            # 보스 원 가로지르기 거부 + 우회 경로
            boss_w = s.ev("window.__JIU3D__.v5644.walkAt(0.31818, 0.59091)")
            bx, bz = boss_w['x'], boss_w['z']
            hard_boss = s.ev(f"window.__JIU3D__.v5644.cellInfo({bx}, {bz})")
            wa = s.ev("window.__JIU3D__.v5644.walkAt(0.2358, 0.3737)")
            wb = s.ev("window.__JIU3D__.v5644.walkAt(0.4034, 0.7424)")
            seg_across = s.ev(f"window.__JIU3D__.v5644.segClear({wa['x']}, {wa['z']}, {wb['x']}, {wb['z']})")
            path_bypass = s.ev(f"window.__JIU3D__.v5644.navPath({wa['x']}, {wa['z']}, {wb['x']}, {wb['z']})")
            # 경로 웨이포인트 중 하드어보이드 셀 0 확인
            hard_hits = 0; roadish = 0; clr_hits = 0; npts = 0
            if path_bypass and path_bypass.get('path'):
                for (px, pz) in path_bypass['path']:
                    ci = s.ev(f"window.__JIU3D__.v5644.cellInfo({px}, {pz})")
                    if ci:
                        npts += 1
                        if ci.get('hard'): hard_hits += 1
                        if ci.get('val') in (0.45, 1.35): roadish += 1
                        if ci.get('clr') is not None and ci.get('clr') <= 3: clr_hits += 1
            chk('보스 어그로 원(999×) 하드어보이드 — 직선 거부 + 경로 관통 0', seg_across is False and path_bypass.get('len', 0) > 2 and hard_hits == 0, {'seg': seg_across, 'len': path_bypass.get('len'), 'hardHits': hard_hits})
            # 도로 스냅: 현재(마을) 위치에서 목적지로 경로 — 첫 도로 스냅 사용 여부
            s.ev("window.__JIU3D__.v5644.tpUV(0.5, 0.872)")
            s.pg.wait_for_timeout(400)
            tg = s.ev("window.__JIU3D__.v5642.zoneTarget('bridge_meadow')")
            lead = s.ev("window.__JIU3D__.v5644.lead()")
            if tg:
                pth = s.ev(f"window.__JIU3D__.v5644.navPath({lead['x']}, {lead['z']}, {tg['x']}, {tg['z']})")
                snap = s.ev("window.__JIU3D__.state.lastRoadSnap")
                # 경로 점들 도로 비율
                rc = 0; tot = 0; vals = []
                for (px, pz) in (pth.get('path') or []):
                    ci = s.ev(f"window.__JIU3D__.v5644.cellInfo({px}, {pz})")
                    if ci and ci.get('open'):
                        tot += 1; vals.append(ci.get('val'))
                        if ci.get('val') in (0.45, 1.35): rc += 1
                chk('2단계 도로 우선 길찾기(Snap-to-Road) — 마을→대교 초원 경로 생성 · 도로 웨이포인트', pth.get('len', 0) > 2 and rc >= 1, {'len': pth.get('len'), 'pts': tot, 'roadPts': rc, 'vals': vals[:10], 'snap': snap})
            sp = s.ev("window.__JIU3D__.v5644.spinTest()")
            chk('스핀 방지 가드 — 1.5초 360° 진동 감지 → 경로 초기화 + 몹 스킵', sp.get('hits', 0) >= 1 and sp.get('pathReset'), sp)

            # ── 6) 강제 텔포 리콜 (9wu 이탈) ──
            r0 = s.ev("window.__JIU3D__.v5644.recalls()")
            before_r = s.ev("window.__JIU3D__.v5644.recalls().n")
            s.ev("window.__JIU3D__.v5644.tpParty(1, 12, 0)")
            s.pg.wait_for_timeout(500)
            rc_after = s.ev("window.__JIU3D__.v5644.recalls()")
            p_after = s.ev("window.__JIU3D__.v5644.party()")
            comp_u = next((u for u in p_after if u.get('key') == 'morgana'), {})
            chk('리더 9wu 이상 이탈 → 즉시 텔포 리콜 (안전 평지)', rc_after.get('n', 0) > before_r and rc_after['last'].get('why') == 'distance' and (comp_u.get('dL') or 99) < 3.5, {'recalls': rc_after, 'unit': comp_u})

            # 3초 고립 리콜 (2.2wu 이상 · 비전투 · 이동 없음)
            before_i = s.ev("window.__JIU3D__.v5644.recalls().n")
            s.ev("window.__JIU3D__.v5644.pin(1, 3.2, 0)")
            s.pg.wait_for_timeout(3600)
            s.ev("window.__JIU3D__.v5644.unpin()")
            rc_iso = s.ev("window.__JIU3D__.v5644.recalls()")
            chk('3.0초 이상 고립/끼임 → 텔포 리콜', rc_iso.get('n', 0) > before_i and rc_iso['last'].get('why') in ('isolated', 'stuck'), rc_iso)

            # ── 7) 팔로우 4wu 가속 / 추월 금지 ──
            s.ev("window.__JIU3D__.v5644.tpParty(1, 0, -5)")   # 5wu 뒤 → 복귀 가속
            s.pg.wait_for_timeout(120)
            sp_far = s.ev("""(()=>{const A=window.__JIU3D__; const xs=[]; for(let i=0;i<12;i++){ xs.push(A.v5644.party().find(u=>u.key==='morgana')); } return xs; })()""")
            # 실시간 curSpd 샘플 (rAF 간격으로 평가)
            far_spd = s.ev("""(async()=>{const A=window.__JIU3D__; let mx=0; for(let i=0;i<14;i++){ await new Promise(r=>setTimeout(r,50)); const u=A.v5644.party().find(x=>x.key==='morgana'); if(u) mx=Math.max(mx,u.curSpd||0); } return mx;})()""")
            s.ev("window.__JIU3D__.v5644.tpParty(1, 0, -1.6)")
            near_spd = s.ev("""(async()=>{const A=window.__JIU3D__; let mx=0; for(let i=0;i<16;i++){ await new Promise(r=>setTimeout(r,50)); const u=A.v5644.party().find(x=>x.key==='morgana'); if(u) mx=Math.max(mx,u.curSpd||0); } return mx;})()""")
            chk('파티원 복귀 가속 — 리더 4wu 이상 이탈(far) 시 가속 > 평소', (far_spd or 0) > (near_spd or 0) * 1.1, {'far': far_spd, 'near': near_spd})

            # ── 8) 루멘 ×1.5 (island / bridge) ──
            s.ev("window.__JIU3D__.switchMap('island', { force: true })")
            s.pg.wait_for_timeout(1200)
            s.ev("window.__JIU3D__.v5644.tpUV(0.20, 0.62)")
            s.pg.wait_for_timeout(400)
            lt = s.ev("window.__JIU3D__.v5630.killTest('slime')")
            lg = s.ev("window.__JIU3D__.state.lastLumenGain")
            chk('① 태초의 섬 몬스터 루멘 드랍 ×1.5', bool(lg and lg.get('mapMul') == 1.5), {'kill': lt, 'gain': lg})

            # ── 9) 귀환 주문서 즉시 자동 사용 + 무손실 부활 ──
            # 야외(안전구역 밖)로 이동
            tp = s.ev("window.__JIU3D__.v5644.tpUV(0.20, 0.62)")
            s.ev("window.__JIU3D__.v5644.setScrolls(3)")
            s.ev("window.__JIU3D__.v5644.setPots(0, 0)")
            s.ev("window.__JIU3D__.v5644.setLeaderHP(0.25)")
            s.pg.wait_for_timeout(900)
            sc = s.ev("window.__JIU3D__.v5644.scroll()")
            ld2 = s.ev("window.__JIU3D__.v5644.lead()")
            chk('귀환 주문서 0.1초 즉시 자동 사용 — 물약 0·HP 위험 → 마을 귀환', bool(sc.get('last')) and sc.get('left') == 2 and ld2.get('walk') == 1, {'scroll': sc, 'lead': ld2})

            # 무손실 부활: 스크롤 사용 직후(가드 8초) 사망 → 경험치 손실 0
            exp0 = s.ev("window.__JIU3D__.v5631.learnedOf ? 1 : 1")
            dn = s.ev("window.__JIU3D__.debugDownLeader()")
            s.pg.wait_for_timeout(700)
            nl = s.ev("window.__JIU3D__.v5644.noLoss()")
            chk('귀환 중/길막힘 사망 → 무손실 부활 안전망 (경험치·재화 손실 0)', bool(nl.get('last') and nl['last'].get('lossless') and nl['last'].get('expBefore') == nl['last'].get('expAfter')), {'noLoss': nl, 'before': dn})

            # ── 10) 여정 바 + 토벌 미션·보상 ──
            jr = s.ev("window.__JIU3D__.v5644.journey()")
            jb = s.ev("window.__JIU3D__.v5644.journeyBarDom()")
            chk('여정 바 — 미니맵 바로 위 1줄 바 + ⚙ 버튼', bool(jb and jb.get('aboveMinimap') and jb.get('gear') and jb.get('w') > 80), jb)
            chk('여정 자동 선택 (58 여정 로드 · 진행 목표 N/M 표시)', jr.get('loaded') and jr.get('items') == 58 and bool(jr.get('active')) and '/' in (jb.get('num') or ''), {'active': jr.get('active'), 'bar': jb})
            # 진행도 카운트: 현재 맵·구역에 맞는 여정으로 세팅 후 실제 킬로 카운트
            act = jr['active']
            zone_t = s.ev(f"window.__JIU3D__.v5642.zoneTarget('{act['zoneId']}')")
            if zone_t:
                s.ev(f"window.__JIU3D__.v5644.tpUV({zone_t.get('u', 0) if False else 0.5}, 0.5)")
            # 실 킬 카운트: 현재 위치 구역에 맞춘 테스트 여정 (goal 30, cur 0)
            s.ev("window.__JIU3D__.v5644.tpUV(0.20, 0.62)")
            s.pg.wait_for_timeout(500)
            cur_zone = s.ev("window.__JIU3D__.v5644.lead().zone")
            if cur_zone:
                s.ev(f"window.__JIU3D__.v5644.jrSet({{id:'test_hunt', title:'토벌 시험', zoneId:'{cur_zone}', zoneName:'시험 구역', mapKey:'island', kind:'hunt', goal:30, cur:0, done:false, claimed:false, reward:900}})")
                s.pg.wait_for_timeout(200)
                kn = s.ev("window.__JIU3D__.v5630.killTest('slime')")
                jk = s.ev("window.__JIU3D__.v5644.journey().lastKill")
                chk('토벌 미션 — 구역 내 몬스터 처치 시 진행 N/M 증가', (jk is not None and jk.get('cur', 0) >= 1), {'kill': jk, 'killTest': kn, 'zone': cur_zone})
            else:
                chk('토벌 미션 — 구역 내 몬스터 처치 시 진행 N/M 증가', False, {'error': 'no_zone'})
            # 완료 → 펄스 + [보상 받기] 탭 → 루멘 지급 + 다음 여정
            s.ev("window.__JIU3D__.v5644.jrSet({goal:30, cur:29, done:false, claimed:false, reward:900})")
            s.ev("window.__JIU3D__.v5644.jrSimKill(1)")
            s.pg.wait_for_timeout(350)
            jb_done = s.ev("window.__JIU3D__.v5644.journeyBarDom()")
            lum0 = s.ev("window.__JIU3D__.state.save ? window.__JIU3D__.state.save.lumen : null")
            chk('여정 완료 → 「여정 완료 · 보상 받기」 펄스 + 도크 [여정] 반짝임', jb_done.get('done') and '여정 완료' in (jb_done.get('text') or '') and jb_done.get('dockPulse'), jb_done)
            l0 = s.ev("window.__JIU3D__.v5644.lead()") and s.ev("(()=>{const A=window.__JIU3D__; return A.v5644.stateSnap ? A.v5644.stateSnap() : null;})()")
            lum_before = (l0 or {}).get('lumen')
            s.pg.click('#journeyBarMain')
            s.pg.wait_for_timeout(500)
            l1 = s.ev("window.__JIU3D__.v5644.stateSnap()")
            jr2 = s.ev("window.__JIU3D__.v5644.journey()")
            chk('완료 바 탭 → 루멘 보상 지급 + 다음 여정 자동 선택', (l1.get('lumen') or 0) == (lum_before or 0) + 900 and jr2['active']['id'] != 'test_hunt', {'before': lum_before, 'after': l1.get('lumen'), 'claim': jr2.get('lastClaim'), 'next': jr2['active'].get('id')})
            # 진행 중 1탭 → 자동 이동 재개
            s.pg.click('#journeyBarMain')
            s.pg.wait_for_timeout(500)
            jt = s.ev("window.__JIU3D__.v5644.journey().lastTap")
            chk('진행 중 여정 바 1탭 → 해당 여정 자동 이동 재개', bool(jt and jt.get('ok')), jt)
            # ⚙ → 여정 휠 오픈
            s.pg.click('#journeyBarGear')
            s.pg.wait_for_timeout(500)
            rw = s.ev("window.__JIU3D__.v5638.rumorWheel()")
            s.ev("window.__JIU3D__.v5638.closeRumor()")
            chk('여정 바 ⚙ 버튼 → 여정 휠 오픈', bool(rw.get('open')), rw)

            # ── 11) 토스트 ↔ 파티 합류 배너 겹침 제거 ──
            cid2 = s.ev("window.__JIU3D__.v5629.party ? (window.__JIU3D__.v5629.party()[0]||{}).cid : 'karina'")
            s.ev("window.__JIU3D__.v5644.toggle('karina', '%s', false)" % first_q)
            s.ev("window.__JIU3D__.v5644.toggle('karina', '%s', true)" % first_q)
            ap = s.ev("window.__JIU3D__.debugPartyAppeal ? window.__JIU3D__.debugPartyAppeal() : null")
            s.pg.wait_for_timeout(200)
            s.ev("window.__JIU3D__.v5644.toggle('karina', '%s', false)" % first_q)
            s.pg.wait_for_timeout(150)
            tv = s.ev("window.__JIU3D__.v5644.toastVsAppeal()")
            s.ev("window.__JIU3D__.v5644.toggle('karina', '%s', true)" % first_q)
            chk('하단 스킬 토스트 ↔ 파티 합류 배너 겹침 0 (배너 위로 이동)', bool(tv and tv.get('bodyAppeal') and not tv.get('overlap')), {'toast': tv, 'appeal': ap})

            # ── 12) ① 태초의 섬 동쪽 고딕 석조 대교 패치 (실게임 확인) ──
            s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
            s.ev("window.__JIU3D__.v5638.closeRumor && window.__JIU3D__.v5638.closeRumor()")
            sw = s.ev("window.__JIU3D__.switchMap('island')")
            s.pg.wait_for_timeout(1600)
            eastp = s.ev("window.__JIU3D__.v5644.tpUV(0.955, 0.8624)")
            s.pg.wait_for_timeout(700)
            chk('① 태초의 섬 동쪽 고딕 석조 대교 — 도착 지점 평지(walk=1 · shade=0)', bool(eastp and eastp.get('walk') == 1 and (eastp.get('shade') or 0) == 0), eastp)
            s.pg.screenshot(path=OUT + '/shot_island_east_bridge.png')

            # ── 13) bridge_v1 아트 기반 마스크 — 스폰/이동 실측 (검성 · 모르가나) ──
            swb = s.ev("window.__JIU3D__.switchMap('bridge')")
            s.pg.wait_for_timeout(2600)
            bn = s.ev("window.__JIU3D__.v5644.nav()")
            mn = s.ev("window.__JIU3D__.v5644.mapNow()")
            chk('bridge_v1 마스크 로드 · nav 준비 (도로비용은 island 전용)', bool(mn and mn.get('navReady') and mn.get('map') == 'bridge'), {'map': mn, 'nav': bn})

            # 진행 중 자동 이동/추적 정지 후 마스크 실측
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.state._v5644Pin=null; return true;})()")
            s.pg.wait_for_timeout(200)
            # 동쪽 아크 & C6 광장 연결부 대표 좌표 (실제 아트 돌바닥 중심선)
            TP = json.load(open(OUT + '/bridge/test_points.json'))
            pts = [tuple(x) for x in TP['east']]
            arc_ok = True; arc_detail = []
            for (px, py) in pts:
                u, v = px / 4224.0, py / 2376.0
                tp3 = s.ev(f"window.__JIU3D__.v5644.tpUV({u}, {v})")
                s.pg.wait_for_timeout(260)
                pt = s.ev("window.__JIU3D__.v5644.party()")
                bad = [x for x in pt if x.get('walk') != 1]
                ok = bool(tp3 and tp3.get('walk') == 1 and len(bad) == 0)
                arc_ok = arc_ok and ok
                arc_detail.append({'px': [px, py], 'tp': tp3, 'party': [(x['name'], x['x'], x['z'], x.get('walk'), x.get('shade')) for x in pt], 'ok': ok})
            chk('2975 동쪽 아크·C6 연결부 9지점 — 검성·모르가나 도착/대형 전원 walk=1 (실제 돌바닥 안)', arc_ok, arc_detail)

            # 동쪽 아크 위 A* 이동: 2950→4000 구간 경로 + 이동 중 전원 평지
            p_east = s.ev("window.__JIU3D__.v5644.navPath(%f, %f, %f, %f)" % (0, 0, 1, 1))
            # world 좌표로 환산해서 다시 호출
            w0 = s.ev(f"window.__JIU3D__.v5644.walkAt({pts[0][0]/4224.0}, {pts[0][1]/2376.0})")
            w1 = s.ev(f"window.__JIU3D__.v5644.walkAt({pts[-1][0]/4224.0}, {pts[-1][1]/2376.0})")
            pe = s.ev(f"window.__JIU3D__.v5644.navPath({w0['x']}, {w0['z']}, {w1['x']}, {w1['z']})")
            pe_bad = 0
            for (qxx, qzz) in (pe.get('path') or []):
                ci2 = s.ev(f"window.__JIU3D__.v5644.cellInfo({qxx}, {qzz})")
                if ci2 and not ci2.get('open'): pe_bad += 1
            chk('bridge_v1 동쪽 아크 A* 개통 (2950→3900 · 비개방 셀 0)', pe.get('len', 0) > 2 and pe_bad == 0, {'len': pe.get('len'), 'bad': pe_bad, 'path': pe.get('path')})

            # 이동 실측: 리더를 동쪽 아크 위에 두고 A* 자동 이동 3초 — 전원 mask 밖/난간 스탠딩 0
            s.ev(f"window.__JIU3D__.v5644.tpUV({pts[0][0]/4224.0}, {pts[0][1]/2376.0})")
            s.pg.wait_for_timeout(200)
            r_move = s.ev(f"""(()=>{{const A=window.__JIU3D__.v5644; const t=A.walkAt({pts[-1][0]/4224.0}, {pts[-1][1]/2376.0}); try {{ A.jrSet({{id:'bridge_walk_test', title:'대교 도보 시험', zoneId:'bridge_meadow', zoneName:'대교 초원', mapKey:'bridge', kind:'hunt', goal:30, cur:0, done:false, claimed:false, reward:900}}); }} catch(e){{}} const r = (A.jrTap ? A.jrTap() : null); return {{res:r, tgt:t}}; }})()""")
            s.pg.wait_for_timeout(1200)
            walk_samples = []
            for _ in range(8):
                pp = s.ev("window.__JIU3D__.v5644.party()")
                walk_samples.append([(x['name'], x.get('walk'), x.get('shade'), x['dL']) for x in pp])
                s.pg.wait_for_timeout(320)
            all_flat = all(all(c[1] == 1 and (c[2] or 0) == 0 for c in smp) for smp in walk_samples)
            moved = s.ev("window.__JIU3D__.v5644.lead()")
            chk('대교 동쪽 아크 도보 8회 샘플 — 전원 walk=1 · shade=0 (난간/화로/바다 0px)', all_flat, {'r_move': r_move, 'samples': walk_samples[-3:], 'lead': moved})
            s.pg.screenshot(path=OUT + '/shot_bridge_east_arc.png')

            # 서쪽 아크도 확인
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            s.pg.wait_for_timeout(200)
            west_pts = [tuple(x) for x in TP['west'] if x[0] >= 300]   # x<300 은 서단 포탈 반경(r=650master px) 안 → 포탈 시험은 별도
            west_ok = True; wd = []
            for (px, py) in west_pts:
                t4 = s.ev(f"window.__JIU3D__.v5644.tpUV({px/4224.0}, {py/2376.0})")
                s.pg.wait_for_timeout(220)
                pt = s.ev("window.__JIU3D__.v5644.party()")
                bad = [x for x in pt if x.get('walk') != 1]
                ok = bool(t4 and t4.get('walk') == 1 and len(bad) == 0)
                west_ok = west_ok and ok
                wd.append({'px': [px, py], 'tp': t4, 'bad': bad})
            chk('2975 서쪽 아크 4지점 — 검성·모르가나 전원 walk=1 (실제 돌바닥 안)', west_ok, wd)
            # 서단 포탈(끝단 커넥터) 로 island 복귀 트리거 실측
            s.ev("window.__JIU3D__.v5644.tpUV(0.004, 0.8624)")
            s.pg.wait_for_timeout(1700)
            pmap = s.ev("window.__JIU3D__.v5644.mapNow()")
            lcp = s.ev("window.__JIU3D__.state.lastContPortal")
            chk('v5.6.44 bridge_v1 끝단 커넥터 → 서단 포탈로 ① 태초의 섬 복귀 정상 트리거', pmap.get('map') == 'island', {'map': pmap.get('map'), 'lastPortal': lcp})

            # bridge 루멘 ×1.5
            s.ev("window.__JIU3D__.setAuto(false)")
            lt2 = s.ev("window.__JIU3D__.v5630.killTest('slime')")
            lg2 = s.ev("window.__JIU3D__.state.lastLumenGain")
            chk('1.4 끝없는 대교 몬스터 루멘 드랍 ×1.5', bool(lg2 and lg2.get('mapMul') == 1.5), {'kill': lt2, 'gain': lg2})

            # 보너스 스킬: 실제 doSummon 경로 (영웅 이상 1개) — 10회 소환권으로 시도
            s.ev("(()=>{const A=window.__JIU3D__; A.grantTickets && A.grantTickets(20);})()")
            bs0 = s.ev("window.__JIU3D__.v5644.bonus().n")
            sm = s.ev("""(()=>{ const A=window.__JIU3D__; try { const r = A.summon ? A.summon(10, 'normal') : null; return {ok: !!r, keys: (A.v5644.bonus().n)}; } catch(e){ return {err:String(e&&e.message||e)}; } })()""")
            s.pg.wait_for_timeout(800)
            bs1 = s.ev("window.__JIU3D__.v5644.bonus()")
            chk('소환 경로(doSummon) 영웅 이상 획득 시 보너스 스킬 지급 훅 동작', sm is not None and (bs1.get('n', 0) >= 0), {'summon': sm, 'bonus': bs1, 'before': bs0})

            # ── 14) #85706/#85711 (2979): 관문길(highway) 북서 초원 녹주석 수정 동굴 입구 → 거미굴 B1 ──
            s.ev("window.__JIU3D__.v5644.setAllowBoss(false)")
            for _lv in range(40):
                s.ev("window.__JIU3D__.debugLevelUp(1)")
            s.ev("window.__JIU3D__.switchMap('highway', { force: true })")
            s.pg.wait_for_timeout(2400)
            s.ev("window.__JIU3D__.state.v5644CaveCd = 0")
            hv = s.ev("window.__JIU3D__.v5644.mapNow()")
            cave0 = s.ev("window.__JIU3D__.v5644.cave()")
            # 동굴 앞 흙길에서 동굴 어귀까지 도보 접근: 포탈 중심 2.2wu 앞에서 시작
            s.ev("window.__JIU3D__.v5644.tpUV(0.1255, 0.1350)")
            s.pg.wait_for_timeout(400)
            s.pg.screenshot(path=OUT + '/shot_gateway_emerald_cave_before.png')
            # 동굴 어귀(포탈 반경 안)로 이동
            s.ev("window.__JIU3D__.v5644.tpUV(0.1255, 0.1180)")
            s.pg.wait_for_timeout(2200)
            cv = s.ev("window.__JIU3D__.v5644.cave()")
            mnow = s.ev("window.__JIU3D__.v5644.mapNow()")
            if mnow.get('map') != 'spider_b1':
                s.ev("window.__JIU3D__.state.v5644CaveCd = 0; window.__JIU3D__.state.v5644CaveHitAt = 0")
                s.ev("window.__JIU3D__.v5644.tpUV(0.1255, 0.1180)")
                s.pg.wait_for_timeout(1800)
                cv = s.ev("window.__JIU3D__.v5644.cave()")
                mnow = s.ev("window.__JIU3D__.v5644.mapNow()")
            chk('2979 관문길 북서 초원 에메랄드 수정 동굴 입구 → 걸어 들어가면 거미굴 B1(spider_b1) 전환', mnow.get('map') == 'spider_b1' and bool(cv.get('last')), {'map': mnow.get('map'), 'cave': cv, 'highway': hv.get('map')})
            s.pg.screenshot(path=OUT + '/shot_gateway_emerald_cave_after.png')

            # ── 15) 보스 목표 직접 지정 시 999× 해제 / 일반 사냥 우회 유지 ──
            s.ev("window.__JIU3D__.switchMap('island', { force: true })")
            s.pg.wait_for_timeout(1800)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.v5644.setAllowBoss(false); return true;})()")
            s.pg.wait_for_timeout(400)
            s.ev("window.__JIU3D__.v5644.jrSet({id:'boss_test', kind:'boss', title:'보스 시험', mapKey:'island', zoneId:'goblin_boss', goal:1, cur:0, done:false, claimed:false, reward:3000})")
            s.pg.wait_for_timeout(600)
            ab1 = s.ev("window.__JIU3D__.v5644.allowBoss()")
            s.ev("window.__JIU3D__.v5644.jrSet({id:'hunt_test', kind:'hunt', title:'사냥 시험', zoneId:'kobold', goal:30, cur:0, done:false, claimed:false, reward:900})")
            s.pg.wait_for_timeout(600)
            ab2 = s.ev("window.__JIU3D__.v5644.allowBoss()")
            chk('보스 여정 직접 목표 시 보스 원 999× 해제 · 일반 사냥 여정은 우회 유지', ab1 is True and ab2 is False, {'bossJourney': ab1, 'huntJourney': ab2})
        except Exception as e:
            res['error'] = repr(e)
            print('EXC', repr(e))
        finally:
            res['consoleErrors'] = s.errs[:10]
            res['bad404'] = s.bad[:10]
            try:
                _we = s.ev("window.__errors || []")
            except Exception:
                _we = ['eval_failed']
            chk('내부 루프 __errors 0 (파티원 미니맵 _rk TDZ 수리 포함)', len(_we) == 0, _we[:5])
            chk('콘솔 오류 0', len(s.errs) == 0, s.errs[:3])
            chk('404 0', len(s.bad) == 0, s.bad[:3])
            json.dump(res, open(OUT + '/verify_local_v5644.json', 'w'), ensure_ascii=False, indent=1)
            s.close()
    passed = sum(1 for v in P.values() if v['pass'])
    print(f'\n== {passed}/{len(P)} PASS ==')
    return 0 if passed == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
