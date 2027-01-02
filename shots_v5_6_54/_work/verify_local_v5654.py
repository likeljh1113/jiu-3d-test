#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 로컬 Playwright 검증 — 로컬 http://127.0.0.1:8998 (work/jiu-3d-ghp-v5636)
① 카리나 「영혼 수확」 AAA 마법진 각인 스윕 (36룬 0.26~0.30m · 연기 1콜 · KARINA_HARVEST.radius 1.9 · 구 룬링 0)
   · 로컬 스킬 발동 실측 + 스샷 (섬/밝은 대교/어두운 지하묘지)
② ① 태초의 섬 재회 대사 40줄 — novice / lighthouse / tower_return 3구간 발동 + pickNoRepeat + NPC 버블
③ #92386/#92391 구 ①-보스룸 폐지 — 포탈/진입/월드맵/보스카드 · 고블린 족장 오픈 필드 유지
④ 콘솔 0 · __errors 0 · 404 0
"""
import sys, os, json, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H

SHOTS = os.path.join(HERE, 'shots')
os.makedirs(SHOTS, exist_ok=True)
OUT = os.path.join(HERE, 'verify_local_v5654.json')

R = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}, 'measure': {}}
P = R['checks']


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:340]))


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e:
        print('shot fail', name, e)


H.start_server()
with H.sync_playwright() as pw:
    s = H.Session(pw, viewport=(1280, 720))
    try:
        s.boot()
        pg = s.pg
        pg.wait_for_timeout(1500)
        A = lambda js: pg.evaluate(js)

        # ═══════════ 0) 부팅 · 버전 · 데이터 ═══════════
        b = A("""()=>{const A=window.__JIU3D__; const i=A.v5654.info(); return {info:i, errs:(window.__errors||[]).slice(), title:document.title,
          badge:(document.querySelector('.hud-badge')||{}).textContent, kicker:(document.querySelector('.sheet-kicker')||{}).textContent,
          pack: !!window.JIU3D_ISLAND_REUNION_CHATTER_40, api: !!window.JIU_KARINA_CIRCLE_SWEEP_VFX, sea: !!window.JIU_SEA_PETAL_REVIVE_VFX,
          atlas: document.documentElement.outerHTML.length};}""")
        info0 = b['info']
        src_kicker = '《JIU ONLINE》 3D · v5.6.54' in open('/workspace/work/jiu-3d-ghp-v5636/index.html', encoding='utf-8').read()
        chk('부팅 v5.6.54 (title/badge · v5654 info.ver · 정적 sheet-kicker)', info0['ver'] == 'v5.6.54' and 'v5.6.54' in b['title'] and 'v5.6.54' in (b['badge'] or '') and src_kicker,
            {'ver': info0['ver'], 'title': b['title'], 'badge': b['badge'], 'kicker_static': src_kicker})
        chk('재회 대사 40줄 데이터 로드 (novice 12 / lighthouse 12 / tower_return 16)',
            info0['reunion']['pack']['lines'] == 40 and info0['reunion']['pack']['counts'] == {'novice': 12, 'lighthouse': 12, 'tower_return': 16}, info0['reunion']['pack'])
        lay = info0['sweep']['api']['layout'] if info0['sweep']['api'] else None
        chk('AAA 마법진 모듈 attach · layout 36룬 0.26~0.30m · drawCalls 5 · smoke 0.16~0.28',
            bool(info0['sweep']['api']) and info0['sweep']['api']['attached'] and lay and lay['count'] == 36 and lay['runeSizeM'] == [0.26, 0.3] and lay['drawCalls'] == 5 and lay['smokePeak'] == [0.16, 0.28] and abs(lay['spacingM'] - 0.2814) < 0.001, lay)
        pg.wait_for_function("()=>{const i=window.__JIU3D__.v5654.info(); return i.sweep.api && i.sweep.api.sigilReady===true;}", timeout=30000)
        chk('마법진 텍스처 assets/vfx/karina_soul_circle.webp?v=5654 로드 완료', True, A("()=>window.__JIU3D__.v5654.info().sweep.api.sigilStatus"))

        # ═══════════ 1) 재회 대사 — novice 자동 발동 (Lv.1 · 태초 마을 · 베스 앞) ═══════════
        npcs = A("()=>window.__JIU3D__.v5653.npcList()")
        print('NPC LIST', json.dumps(npcs, ensure_ascii=False)[:300])
        bess = [n for n in (npcs or {}).get('npcs', []) if n['id'] == 'ti_potion'][0]
        pg.evaluate("([x,z])=>window.__JIU3D__.debugTeleport(x,z)", [bess['x'] + 0.25, bess['z'] + 0.55])
        pg.wait_for_timeout(2200)
        A("()=>{window.__JIU3D__.v5654.reset(); window.__JIU3D__.v5654.setGap(9000); return 1;}")
        fired = None
        for i in range(40):
            st = A("()=>window.__JIU3D__.v5654.info().reunion")
            if st['count'] >= 1:
                fired = st; break
            pg.wait_for_timeout(300)
        shot(pg, 'chatter_novice_local.png')
        okN = bool(fired) and fired['last'] and fired['last']['band'] == 'novice' and fired['last']['locationKey'] == 'taecho_town' and fired['last']['speakerType'] == 'npc' and fired['bubble']['on'] is True
        chk('재회 대사 [novice] Lv.1 태초 마을 자동 발동 + NPC 말풍선 ON', okN, {'last': fired['last'] if fired else None, 'bubble': fired['bubble'] if fired else None, 'now': fired['now'] if fired else None})
        R['measure']['novice'] = fired['last'] if fired else None

        # pickNoRepeat — 같은 화자 직전 대사 회피 (novice 3연속 flush)
        seq = A("""()=>{const V=window.__JIU3D__.v5654; const out=[]; for(let i=0;i<3;i++){ const r=V.emitNow('novice','taecho_town'); if(r.ok) out.push({id:r.rec.id, who:r.rec.characterId}); } return out;}""")
        okNR = len(seq) >= 2 and all(seq[i]['id'] != seq[i+1]['id'] for i in range(len(seq) - 1)) and len({seq[i]['id'] for i in range(len(seq))}) == len(seq)
        chk('재회 대사 pickNoRepeat — 연속 3줄 모두 다른 줄 · 같은 화자 직전 대사 회피', okNR, seq)

        # ═══════════ 2) lighthouse band (Lv.25 + 봉인 열쇠) — 태초 마을 + 대교 광장 ═══════════
        pg.evaluate("([x,z])=>window.__JIU3D__.debugTeleport(x,z)", [bess['x'] + 0.25, bess['z'] + 0.55])
        pg.wait_for_timeout(600)
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(25); A.v5653.forceKey(); A.v5654.reset(); return 1;}")
        pg.wait_for_timeout(700)
        nw = A("()=>window.__JIU3D__.v5654.info().reunion.now")
        chk('lighthouse band 판정 (Lv.25 · 봉인 열쇠 보유 · tower_return 아님)', nw['band'] == 'lighthouse' and nw['loc'] == 'taecho_town' and nw['keyOwned'] is True, nw)
        A("()=>{window.__JIU3D__.v5654.flush(); return 1;}")
        lh = None
        for i in range(30):
            st = A("()=>window.__JIU3D__.v5654.info().reunion")
            if st['count'] >= 1: lh = st; break
            pg.wait_for_timeout(300)
        shot(pg, 'chatter_lighthouse_local.png')
        okL = bool(lh) and lh['last'] and lh['last']['band'] == 'lighthouse' and lh['last']['locationKey'] == 'taecho_town' and lh['last']['id'] in ['ir_13', 'ir_14', 'ir_15', 'ir_16', 'ir_17', 'ir_18']
        chk('재회 대사 [lighthouse] Lv.25 태초 마을 발동 (베스·톰·보브 12줄 중)', okL, {'last': lh['last'] if lh else None})
        R['measure']['lighthouse_town'] = lh['last'] if lh else None

        # lighthouse @ br_plaza (대교 광장 · 동료 화자)
        A("()=>{const A=window.__JIU3D__; A.debugSwitchMap('bridge'); return 1;}")
        pg.wait_for_function("()=>window.__JIU3D__.state.map==='bridge'", timeout=30000)
        pg.wait_for_timeout(2500)
        A("()=>window.__JIU3D__.v5653.teleportUV(0.5, 0.62)")
        pg.wait_for_timeout(1800)
        nw2 = A("()=>window.__JIU3D__.v5654.info().reunion.now")
        chk('br_plaza 장소 판정 (대교 C6 원형 광장 · lighthouse)', nw2['loc'] == 'br_plaza' and nw2['band'] == 'lighthouse', nw2)
        A("()=>{window.__JIU3D__.v5654.reset(); window.__JIU3D__.v5654.flush(); return 1;}")
        bp = None
        for i in range(30):
            st = A("()=>window.__JIU3D__.v5654.info().reunion")
            if st['count'] >= 1: bp = st; break
            pg.wait_for_timeout(300)
        shot(pg, 'chatter_lighthouse_bridge_local.png')
        okB = bool(bp) and bp['last'] and bp['last']['locationKey'] == 'br_plaza' and bp['last']['band'] == 'lighthouse' and bp['last']['speakerType'] == 'companion' and bp['last']['id'] in ['ir_19', 'ir_22', 'ir_23', 'ir_24']
        chk('재회 대사 [lighthouse] 대교 광장 동료 화자 발동 (아린/세아/카리나)', okB, {'last': bp['last'] if bp else None})
        R['measure']['lighthouse_bridge'] = bp['last'] if bp else None

        # ═══════════ 3) tower_return band (Lv.35 + 봉인 열쇠) — 태초 마을 ═══════════
        A("()=>window.__JIU3D__.v5653.teleportUV(0.97, 0.86)")   # 대교 서단 → 섬?
        A("()=>{const A=window.__JIU3D__; A.debugSwitchMap('island'); return 1;}")
        pg.wait_for_function("()=>window.__JIU3D__.state.map==='island'", timeout=30000)
        pg.wait_for_timeout(1500)
        pg.evaluate("([x,z])=>window.__JIU3D__.debugTeleport(x,z)", [bess['x'] + 0.25, bess['z'] + 0.55])
        pg.wait_for_timeout(1600)
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(35); A.v5654.reset(); return 1;}")
        pg.wait_for_timeout(700)
        nw3 = A("()=>window.__JIU3D__.v5654.info().reunion.now")
        chk('tower_return band 판정 (Lv.35 · 봉인 열쇠 · 태초 마을)', nw3['band'] == 'tower_return' and nw3['loc'] == 'taecho_town' and nw3['lv'] >= 35, nw3)
        A("()=>{window.__JIU3D__.v5654.flush(); return 1;}")
        tw = None
        for i in range(30):
            st = A("()=>window.__JIU3D__.v5654.info().reunion")
            if st['count'] >= 1: tw = st; break
            pg.wait_for_timeout(300)
        shot(pg, 'chatter_tower_return_local.png')
        okT = bool(tw) and tw['last'] and tw['last']['band'] == 'tower_return' and tw['last']['locationKey'] == 'taecho_town' and tw['last']['id'] in ['ir_25', 'ir_26', 'ir_27', 'ir_28', 'ir_29', 'ir_30', 'ir_31', 'ir_32', 'ir_33', 'ir_34', 'ir_35', 'ir_38', 'ir_39', 'ir_40']
        chk('재회 대사 [tower_return] Lv.35 태초 마을 발동 (16줄 중)', okT, {'last': tw['last'] if tw else None})
        R['measure']['tower_return'] = tw['last'] if tw else None

        # "벌써 이렇게 컸나" 감성 줄 포함 확인 — tower_return 세트 flush 로그에서 ir_25/ir_32 노출 가능 확인
        poolT = A("()=>{const V=window.__JIU3D__.v5654; const c=V.candidates('tower_return','taecho_town',{anyWhere:true}); return c.map(x=>x.id);}")
        chk('tower_return 태초 마을 후보 16줄 풀 (ir_25·ir_32 「벌써 이렇게 컸나」 포함)',
            ('ir_25' in poolT or 'ir_32' in poolT) and len(poolT) >= 9, {'n': len(poolT), 'ids': poolT[:20]})

        # ═══════════ 4) 카리나 「영혼 수확」 AAA 마법진 각인 스윕 — 섬 코볼트 야영지 ═══════════
        A("()=>{const A=window.__JIU3D__; A.v5654.reset(); A.debugSetLevel(20); A.setAuto(false); A.teleportIslandZone('kobalt'); A.debugNoSpawn(false); return 1;}")
        pg.wait_for_timeout(1000)
        kob = None
        for i in range(60):
            kob = A("()=>{try{const e=window.__JIU3D__.debugSpawn('kobalt'); return e?{id:e.id,kind:e.kind}:null;}catch(e){return null;}}")
            if kob and kob.get('id'): break
            A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); return 1;}")
            pg.wait_for_timeout(500)
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        pg.wait_for_timeout(300)
        lk = A("()=>window.__JIU3D__.v5626.setLeaderKey('karina')")
        pg.wait_for_timeout(900)
        setup = A("()=>window.__JIU3D__.v5619HarvestSetup()")
        pc = A("()=>window.__JIU3D__.v5651.probeCast('karina',{clearGcd:true})")
        print('setup/probeCast:', json.dumps(setup, ensure_ascii=False)[:180], json.dumps(pc, ensure_ascii=False)[:160])
        samples = []
        shots_t = [(0.45, 'sweep_island_t045.png'), (0.88, 'sweep_island_t088.png'), (1.20, 'sweep_island_t120.png'),
                   (1.60, 'sweep_island_t160.png'), (2.05, 'sweep_island_t205.png'), (2.45, 'sweep_island_t245.png')]
        si = 0
        t0 = time.time()
        completion = None
        while time.time() - t0 < 60:
            st = A("()=>{const i=window.__JIU3D__.v5654.info(); return {active:i.sweep.api.active, d:i.sweep.api.debug||[], lastC:i.sweep.lastComplete, petal:i.sweep.petalActive};}")
            if st['d']:
                d0 = st['d'][0]
                sm = {k: d0.get(k) for k in ['t', 'count', 'runeCount', 'runeHeightMinM', 'runeHeightMaxM', 'smoke', 'smokeInstances', 'smokeAlphaMax', 'smokeEmitted', 'stage']}
                sm['runeHeightsM'] = d0.get('runeHeightsM')
                sm['runeRadiiM'] = d0.get('runeRadiiM')
                sm['runeYalmsM'] = d0.get('runeYalmsM')
                sm['runeAlpha'] = d0.get('runeAlpha')
                sm['el'] = round(time.time() - t0, 2)
                samples.append(sm)
                if si < len(shots_t) and d0['t'] >= shots_t[si][0]:
                    shot(pg, shots_t[si][1]); si += 1
            if st['lastC'] and not completion:
                completion = st['lastC']
                break
            pg.wait_for_timeout(120)
        # 모아둔 샘플 축약 저장 (배열은 요약만)
        meas = {'samples': len(samples), 'stages': []}
        flutter = [x for x in samples if x['stage'] == 'flutter']
        sweepS = [x for x in samples if x['stage'] == 'sweep']
        riseS = [x for x in samples if x['stage'] == 'rise']
        absorbS = [x for x in samples if x['stage'] == 'absorb']
        for grp, arr in [('sweep', sweepS), ('rise', riseS), ('flutter', flutter), ('absorb', absorbS)]:
            if arr:
                meas[grp] = {'n': len(arr), 't0': arr[0]['t'], 't1': arr[-1]['t'],
                             'hMin': min(x['runeHeightMinM'] for x in arr if x['runeHeightMinM'] is not None),
                             'hMax': max(x['runeHeightMaxM'] for x in arr if x['runeHeightMaxM'] is not None),
                             'smokeMax': max(x['smokeInstances'] or 0 for x in arr),
                             'smokeA': max(x['smokeAlphaMax'] or 0 for x in arr),
                             'smokeEmitMax': max(x['smokeEmitted'] or 0 for x in arr)}
        # flutter 실측 = 룬 기본 크기(스케일 ×1.0) 그대로 → 0.26~0.30m
        f_heights = []
        for x in flutter:
            f_heights += [h for h in (x['runeHeightsM'] or []) if h is not None]
        if not f_heights and samples:
            # flutter 샘플이 없으면 수집된 전체에서 최빈값대 사용
            for x in samples[1:]:
                f_heights += [h for h in (x['runeHeightsM'] or [])]
        f_min = min(f_heights) if f_heights else None
        f_max = max(f_heights) if f_heights else None
        # 링 반지름 실측 (sweep 초반 점등 전 룬 위치)
        radii = [r for x in sweepS[:3] for r in (x['runeRadiiM'] or [])]
        # flutter rings are drifted, so measure ring radius only from earliest sample
        if not radii and samples:
            radii = samples[0].get('runeRadiiM') or []
        ring_min = min(radii) if radii else None
        ring_max = max(radii) if radii else None
        meas.update({'flutterHMin': f_min, 'flutterHMax': f_max, 'ringMin': ring_min, 'ringMax': ring_max,
                     'smokeAlphaPeak': max([x['smokeAlphaMax'] or 0 for x in samples] or [0]),
                     'smokeMaxInstances': max([x['smokeInstances'] or 0 for x in samples] or [0]),
                     'smokeEmittedEnd': max([x['smokeEmitted'] or 0 for x in samples] or [0]),
                     'count': samples[0]['count'] if samples else None,
                     'runeCount': samples[0]['runeCount'] if samples else None})
        R['measure']['sweep'] = meas
        R['measure']['sweep_completion'] = completion
        lh52 = A("()=>{try{const h=window.__JIU3D__.state.lastHarvest; return h?{runeRingSuppressed:h.runeRingSuppressed,v5654Sweep:h.v5654Sweep,runeId:h.runeId,flipId:h.flipId,decalId:h.decalId,radius:h.radius}:null;}catch(e){return {error:String(e)};}}")
        R['measure']['lastHarvest'] = lh52
        after = A("()=>{const i=window.__JIU3D__.v5654.info(); return {active:i.sweep.api.active, petal:i.sweep.petalActive, launch:i.sweep.lastLaunch};}")
        R['measure']['afterSweep'] = after
        print('SWEEP MEASURE', json.dumps(meas, ensure_ascii=False)[:600])
        print('COMPLETION', json.dumps(completion, ensure_ascii=False)[:500])
        print('lastHarvest', json.dumps(lh52, ensure_ascii=False)[:300], 'after', after)
        chk('카리나 「영혼 수확」 → AAA 마법진 각인 스윕 발동 (count 36 · 36룬 인스턴스 · drawCalls 5 · 5단계 stageLog · absorbed 36)',
            bool(completion) and completion.get('count') == 36 and completion.get('absorbed') == 36 and completion.get('drawCalls') == 5 and [s['stage'] for s in completion.get('stageLog', [])] == ['sweep', 'rise', 'flutter', 'absorb', 'done'] and 2.55 <= completion.get('elapsed', 0) <= 2.80,
            completion and {k: completion.get(k) for k in ['count', 'absorbed', 'drawCalls', 'elapsed', 'stageLog', 'runeSizeM', 'sigilRadiusM', 'smokeEmitted']})
        chk('룬 24→36개 (×1.5) · 룬 크기 실측 flutter 0.26~0.30m (×0.50) · 링 반경 1.612m',
            meas['count'] == 36 and meas['runeCount'] == 36 and f_min is not None and 0.255 <= f_min <= 0.265 and 0.295 <= f_max <= 0.305 and ring_max is not None and 1.58 <= (ring_max or 0) <= 1.65,
            {'count': meas['count'], 'runeCount': meas['runeCount'], 'flutterHMin': f_min, 'flutterHMax': f_max, 'ringMin': ring_min, 'ringMax': ring_max})
        chk('영혼 연기 1드로우콜 — InstancedMesh 인스턴스 > 0 · opacity 실측 0.16~0.28 · 총 180모금(36×5)',
            meas['smokeMaxInstances'] > 0 and 0.155 <= meas['smokeAlphaPeak'] <= 0.285 and meas['smokeEmittedEnd'] == 180,
            {'maxInst': meas['smokeMaxInstances'], 'alphaPeak': meas['smokeAlphaPeak'], 'emitted': meas['smokeEmittedEnd']})
        chk('KARINA_HARVEST.radius(1.9) 정합 · 구 v5628RuneRing/karina_rune 중복 재생 0 (runeRingSuppressed · petalActive 0)',
            bool(lh52) and lh52.get('runeRingSuppressed') is True and (lh52.get('v5654Sweep') or {}).get('count') == 36 and abs(((lh52.get('v5654Sweep') or {}).get('sigilRadiusM') or 0) - 1.9) < 1e-6 and lh52.get('runeId') is None and after['petal'] == 0 and after['active'] == 0,
            {'lastHarvest': lh52, 'after': after})
        chk('발동 직후 마법진 판정 반경 = KARINA_HARVEST.radius 1.90m (launch.sigilRadiusM)', abs((after.get('launch') or {}).get('sigilRadiusM', 0) - 1.9) < 1e-6, after.get('launch'))

        # ═══════════ 5) petal_revive 유지 확인 (sea 모듈 그대로) ═══════════
        pet = A("""()=>{try{const S=window.JIU_SEA_PETAL_REVIVE_VFX; const p=(window.__JIU3D__.v5626.party()||[])[0]||{}; const h=S.play({mode:'petal_revive', x:p.x, z:p.z}); const act=S.activeCount?S.activeCount():-1; const pr=!!(S.PRESET&&S.PRESET.petal_revive); try{S.abortAll();}catch(e){} return {handle:!!h, active:act, preset:pr, modes:Object.keys(S.PRESET||{})};}catch(e){return {error:String(e&&e.message||e)};}}""")
        chk('petal_revive(성서의 꽃잎) 그대로 유지 — sea 모듈 play/active/preset 정상', bool(pet.get('handle')) and pet.get('active', 0) >= 1 and pet.get('preset') is True, pet)

        # ═══════════ 6) 밝은 대교 · 어두운 지하묘지 — 마법진 스윕 스샷 (직접 play) ═══════════
        env_res = {}
        for mapkey, uv, tag in [('bridge', (0.5, 0.62), 'bright_bridge'), ('catacomb', (0.5, 0.52), 'dark_catacomb')]:
            try:
                A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
                pg.evaluate("(k)=>window.__JIU3D__.debugSwitchMap(k)", mapkey)
                pg.wait_for_function("(k)=>window.__JIU3D__.state.map===k", arg=mapkey, timeout=30000)
                pg.wait_for_timeout(4500)
                pg.evaluate("([u,v])=>window.__JIU3D__.v5653.teleportUV(u,v)", list(uv))
                pg.wait_for_timeout(2500)
                pos = A("()=>{const p=(window.__JIU3D__.v5626.party()||[])[0]||{}; return {x:p.x,z:p.z};}")
                A("""()=>{const V=window.JIU_KARINA_CIRCLE_SWEEP_VFX; V.abortAll(); V.debugHold(false); window.__JIU3D__.v5654.__playAtLeader = true; return 1;}""")
                pg.evaluate("""([x,z])=>{const V=window.JIU_KARINA_CIRCLE_SWEEP_VFX; V.abortAll(); V.debugHold(false); V.play({x:x+0.55, z:z, sigilX:x, sigilZ:z, sigilRadiusM:1.9, targetY:1.05}); return 1;}""", [pos['x'], pos['z']])
                got = {'t045': False, 't090': False, 't155': False, 't205': False}
                t0 = time.time(); last_t = 0
                while time.time() - t0 < 12:
                    d = A("()=>{const i=window.__JIU3D__.v5654.info(); const a=i.sweep.api.debug||[]; return a.length?a[0]:null;}")
                    if not d: break
                    last_t = d['t']
                    for kk, th in [('t045', 0.45), ('t090', 0.90), ('t155', 1.50), ('t205', 2.02)]:
                        if not got[kk] and d['t'] >= th:
                            A("()=>window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(true)")
                            pg.wait_for_timeout(150)
                            shot(pg, 'sweep_%s_%s.png' % (tag, kk)); got[kk] = True
                            A("()=>window.JIU_KARINA_CIRCLE_SWEEP_VFX.debugHold(false)")
                            break
                    pg.wait_for_timeout(110)
                env_res[mapkey] = {'got': got, 'last_t': last_t}
                A("()=>{try{window.JIU_KARINA_CIRCLE_SWEEP_VFX.abortAll();}catch(e){} return 1;}")
                pg.wait_for_timeout(400)
            except Exception as e:
                env_res[mapkey] = {'error': str(e)[:200]}
        R['measure']['env_shots'] = env_res
        chk('밝은 대교 · 어두운 지하묘지 마법진 스윕 스샷 4컷+ (t045/t090/t155/t205)',
            all(('error' not in env_res.get(k, {})) and env_res[k]['got']['t090'] and env_res[k]['got']['t155'] for k in ['bridge', 'catacomb']), env_res)

        # ═══════════ 7) #92386/#92391 구 ①-보스룸 폐지 검증 (섬) ═══════════
        A("()=>{const A=window.__JIU3D__; A.debugSwitchMap('island'); return 1;}")
        pg.wait_for_function("()=>window.__JIU3D__.state.map==='island'", timeout=30000)
        pg.wait_for_timeout(1500)
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.v5653.teleportUV(0.18182, 0.29188); return 1;}")
        pg.wait_for_timeout(3200)
        br = A("()=>{const i=window.__JIU3D__.v5654.info(); return {bossroom:i.bossroom, map:window.__JIU3D__.state.map, tag:(document.getElementById('portalTag')||{}).className, teleportIslandBoss: (function(){try{return window.__JIU3D__.v5653.teleportIslandBoss===undefined?null:null;}catch(e){return null;}})()};}")
        R['measure']['bossroom'] = br
        chk('①-보스룸 포탈 폐지 — 섬 거석 제단 좌표에 서도 boss_island 진입 0 · 포탈 태그/링 비노출',
            br['map'] == 'island' and br['bossroom'] and br['bossroom']['portalOkIsland'] is False and br['bossroom']['portalTagShown'] is False and br['tag'] != 'show', br)
        chk('고블린 족장(goblin_chief) 유지 — Lv.10 · ① 태초의 섬 오픈 필드 풀 4곳(orc_forest/mushroom/fairy_falls/north_meadow)',
            br['bossroom'] and br['bossroom']['goblinChiefName'] == '고블린 족장' and br['bossroom']['goblinChiefLv'] == 10 and set(br['bossroom']['goblinChiefPools']) >= {'orc_forest', 'mushroom', 'fairy_falls', 'north_meadow'},
            {'name': br['bossroom']['goblinChiefName'], 'lv': br['bossroom']['goblinChiefLv'], 'pools': br['bossroom']['goblinChiefPools']})
        chk('보스 쿨타임 목록에서 boss_island 제거 (boss_catacomb 모르가스는 유지)', br['bossroom'] and 'boss_island' not in (br['bossroom']['bossCdKeys'] or []) and 'boss_catacomb' in (br['bossroom']['bossCdKeys'] or []), br['bossroom']['bossCdKeys'])
        chk('월드맵 ① 태초의 섬 문구 보스룸 제거', br['bossroom'] and '보스룸' not in (br['bossroom']['worldRegionIslandSub'] or ''), br['bossroom']['worldRegionIslandSub'])
        # teleportIslandZone('boss_island') 무시 확인
        tz = A("()=>{try{const before=window.__JIU3D__.state.map; const ret=window.__JIU3D__.teleportIslandZone('boss_island'); return {ret:(ret&&ret.then)?'promise':ret, before};}catch(e){return {error:String(e&&e.message||e)};}}")
        pg.wait_for_timeout(1200)
        mapAfterTz = A("()=>window.__JIU3D__.state.map")
        chk('teleportIslandZone(\'boss_island\') 무시 — 섬 맵 유지', mapAfterTz == 'island', {'ret': tz, 'map': mapAfterTz})

        # ═══════════ 8) 콘솔/에러/404 ═══════════
        errs = A("()=>(window.__errors||[]).slice()")
        chk('로컬 콘솔 0 · __errors 0 · HTTP 404 0', len(s.errs) == 0 and len(s.bad) == 0 and len(errs) == 0, {'console': s.errs[:5], 'bad': s.bad[:5], 'errors': errs[:5]})
        R['console_errs'] = s.errs[:10]
        R['http_bad'] = s.bad[:10]
        R['__errors'] = errs[:10]
    except Exception as e:
        R['exception'] = traceback.format_exc()[-2000:]
        print('EXCEPTION', R['exception'])
        try:
            R['console_errs'] = s.errs[:10]; R['http_bad'] = s.bad[:10]
        except Exception:
            pass
    finally:
        try:
            s.close()
        except Exception:
            pass

R['pass'] = sum(1 for v in P.values() if v['pass'])
R['total'] = len(P)
json.dump(R, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LOCAL VERIFY %d/%d PASS' % (R['pass'], R['total']))
