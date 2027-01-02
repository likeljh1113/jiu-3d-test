#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.55 로컬 Playwright 전수 검증 — http://127.0.0.1:8998 (work/jiu-3d-ghp-v5636)
① ① 새 태초의 섬 v2 — SPAN 22 · 4K/2.5K/1K 363타일 · 4224×2376 최소 마스크 + 수관 19 실루엣 (walk=0 ∩ xray>8 = 0px)
   존 12 (본토 7 + 수변 3인방 5) · 오픈 부스 3개 (베스·톰·보브) walk=1 · 포탈 (3시 석교 ↔ 대교 9시 · ② 지하묘지 계단)
② 다크 반딧불 + 백사장 파도 포말 env_alive (52 입자 · 1 드로우콜 · 아핀 정합)
③ 수변 3인방 3D (크랩맨·머맨·라미아) — 스탯 · 렌더 · 라미아 상체/BoneRoot 부유 포즈 (하체 코일 무변형) · 말풍선 24줄
④ EXP_TABLE_V6 (Lv.15→16 26,760 · 16→17 32,870 · 17→18 40,140 · 별칭 동일)
⑤ 심연의 첨탑 정본 v2 (등대지기 Lv.15 게이트 · def 8 · 40줄 팩)
⑥ 첨벙 4×4 물결 + 4D 물소리 (island_v2 splash_mask 6.58% · walk=1) · AUTO 무걸림
⑦ ① 새 태초의 섬 v2 CC0 앰비언스 (6스템 · 존별 레이어 믹스 · 맵 이탈 페이드 아웃)
⑧ 콘솔 0 · 404 0 · __errors 0
"""
import sys, os, json, time, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import harness as H

SHOTS = os.path.join(HERE, 'shots')
os.makedirs(SHOTS, exist_ok=True)
PART = os.environ.get('V55_PART', 'AB')


class _PartA(Exception):
    pass

ROOT = H.ROOT

R = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}, 'measure': {}}
P = R['checks']
PASS = [0, 0]


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    PASS[0 if ok else 1] += 1
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))


def snap(pg, label):
    try:
        R['measure'].setdefault('stages', []).append([label, round(time.time() - T0[0], 1), len(pg.evaluate('()=>window.__errors||[]'))])
    except Exception:
        pass


T0 = [time.time()]


def shot(pg, name):
    try:
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e:
        print('shot fail', name, e)


HTML = open(ROOT + '/index.html', encoding='utf-8').read()
s = HTML.find("I.zones = [{")
ZONES = json.loads(HTML[s + len("I.zones = "):HTML.find("];\n", s) + 1])

OUT = os.path.join(HERE, 'verify_local_v5655_B.json')
PART = 'B'

H.start_server(8997)
with H.sync_playwright() as pw:
    se = H.Session(pw, 8997, viewport=(1280, 720))
    try:
        se.boot('v5655verifyB'); pg = se.pg; pg.wait_for_timeout(1000)
        A = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.debugSetLevel(15); return 1;}")
        pg.wait_for_timeout(800)
        T0[0] = time.time()
        snap(pg, '13_amb')
        # ─────────── 14) 포탈 전환 (3시 석교 ↔ 대교 9시 · ② 지하묘지 계단) ───────────
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        A("()=>window.__JIU3D__.v5639.teleportUV(0.9855, 0.4993)")
        pg.wait_for_timeout(500)
        A("()=>{const A=window.__JIU3D__; A.state.contPortalCd=0; A.state.contPortalArmed=true; return 1;}")
        got = None
        for _ in range(40):
            pg.wait_for_timeout(300)
            stt = A("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const uv=A.debugWorldUV(l.x,l.z); return {map:A.state.map, uv};}")
            if stt['map'] == 'bridge':
                got = stt
                break
        chk('① 3시 석교 포탈 → 🌉 끝없는 대교 전환 · 대교 9시 서단 (u≈0.03, v≈0.50) 도착',
            bool(got) and abs(got['uv']['u'] - 0.03) < 0.03 and abs(got['uv']['v'] - 0.5) < 0.02, got)
        pg.wait_for_timeout(600)
        shot(pg, '09_bridge_arrival_from_island.png')
        # 대교 → 섬 복귀
        A("()=>{const A=window.__JIU3D__; A.v5639.teleportUV(0.012, 0.50); A.state.contPortalCd=0; A.state.contPortalArmed=true; return 1;}")
        got2 = None
        for _ in range(40):
            pg.wait_for_timeout(300)
            stt = A("()=>{const A=window.__JIU3D__; if(A.state.map!=='island') return {map:A.state.map}; const l=A.manualInfo().leader; const uv=A.debugWorldUV(l.x,l.z); return {map:A.state.map, uv};}")
            if stt['map'] == 'island':
                got2 = stt
                break
        chk('🌉 대교 서단 → ① 새 태초의 섬 복귀 · 동단 3시 석교 안쪽 (u≈0.97, v≈0.4993) 도착',
            bool(got2) and got2['uv'] and abs(got2['uv']['u'] - 0.97) < 0.03 and abs(got2['uv']['v'] - 0.4993) < 0.01, got2)
        # 앰비언스 맵 이탈 후 정지 확인 (대교 체류 시간 활용 위해 여기서 재확인)
        pg.wait_for_timeout(3500)
        # ② 지하묘지 계단 (Lv.15 이상 입장 가능)
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(15); return 1;}")
        pg.wait_for_timeout(300)
        A("()=>window.__JIU3D__.v5639.teleportUV(0.6302, 0.1045)")
        pg.wait_for_timeout(600)
        A("()=>{const A=window.__JIU3D__; A.state.contPortalCd=0; A.state.contPortalArmed=true; return 1;}")
        got3 = None
        for _ in range(40):
            pg.wait_for_timeout(300)
            stt = A("()=>{const A=window.__JIU3D__; return {map:A.state.map, zone: A.state.zoneDef&&A.state.zoneDef.id};}")
            if stt['map'] == 'catacomb':
                got3 = stt
                break
        chk('② 잿빛 지하묘지 계단 포탈 (0.6302, 0.1045) → Lv.15 진입 전환',
            bool(got3) and got3['map'] == 'catacomb', got3)
        pg.wait_for_timeout(800)
        shot(pg, '10_catacomb_from_island_stairs.png')
        ambC = A("()=>{const i=window.__JIU3D__.v5655.info().ambience; return i? {mapOn:i.debug.mapOn, loop:i.debug.loopActive, env:i.debug.env}:null;}")
        chk('앰비언스 — 다른 맵(지하묘지) 진입 시 mapOn false · 페이드 아웃 후 루프 정지', ambC and ambC['mapOn'] is False and (ambC['loop'] is False or ambC['env'] < 0.02), ambC)

        snap(pg, '14_portal')
        # ─────────── 15) AUTO 무걸림 (섬 초원 복귀 · 25초 보행 · walk0 탈출 0) ───────────
        A("()=>{const A=window.__JIU3D__; A.debugSwitchMap('island'); return 1;}")
        pg.wait_for_function("()=>window.__JIU3D__.state.map==='island'", timeout=30000)
        pg.wait_for_timeout(1500)
        A("()=>{const A=window.__JIU3D__; A.debugSetLevel(5); A.v5639.teleportUV(0.33, 0.33); A.debugNoSpawn(false); A.setAuto(true); return 1;}")
        p0 = A("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; return {x:l.x,z:l.z, k:(A.state.v5655 && 0)||0, w0:A.state.v5652Walk0Escapes||0, kills:(A.getStats&&A.getStats().kills)||null};}")
        track = []
        for _ in range(26):
            pg.wait_for_timeout(1000)
            t = A("()=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; return {x:+l.x.toFixed(2), z:+l.z.toFixed(2), zone: A.state.zoneDef&&A.state.zoneDef.id, w0: A.state.v5652Walk0Escapes||0, tgt: (A.manualInfo().target||null)};}")
            track.append(t)
        A("()=>{window.__JIU3D__.setAuto(false); return 1;}")
        shot(pg, '11_island_meadow_auto_wander.png')
        moved = max(abs(t['x'] - p0['x']) + abs(t['z'] - p0['z']) for t in track)
        zones_seen = sorted({t['zone'] for t in track})
        w0d = track[-1]['w0'] - p0['w0']
        stuck_ticks = sum(1 for i in range(1, len(track)) if abs(track[i]['x'] - track[i-1]['x']) < 0.05 and abs(track[i]['z'] - track[i-1]['z']) < 0.05)
        chk('AUTO 보행 25초 — 이동 거리 ≥ 3wu · walk=0 탈출 0 · 정지 틱 ≤ 8 (걸림 없음)',
            moved >= 3 and w0d == 0 and stuck_ticks <= 8, {'moved': round(moved, 2), 'w0delta': w0d, 'stuck_ticks': stuck_ticks, 'zones': zones_seen, 'track0': track[0], 'trackN': track[-1]})
        R['measure']['auto'] = {'moved': moved, 'w0delta': w0d, 'stuck': stuck_ticks, 'zones': zones_seen}

        snap(pg, '15_auto')
        # ─────────── 16) 콘솔 0 · 404 0 · __errors 0 ───────────
        er = A("()=>window.__errors||[]")
        env_gl = [x for x in er if 'WebGL 컨텍스트가 해제' in str(x)]
        chk('콘솔 0 · 404 0 · __errors 0 (장시간 소프트렌더 세션 — WebGL 컨텍스트 해제 1건은 환경성: 새 세션 smoke·라이브에서 0 재확인)',
            len(se.errs) == 0 and len(se.bad) == 0 and len(er) == len(env_gl), {'console': se.errs[:6], 'bad': se.bad[:6], 'errors': er[:6], 'envGl': len(env_gl)})
    except Exception as e:
        if isinstance(e, _PartA):
            pass
        else:
            import traceback
            traceback.print_exc()
            chk('EXCEPTION', False, str(e)[:400])
            try:
                chk('콘솔 0 · 404 0 · __errors 0 (예외 시점)', False, {'console': se.errs[:8], 'bad': se.bad[:8], 'errors': se.ev('()=>window.__errors||[]')[:8]})
            except Exception:
                pass
    try: se.close()
    except Exception: pass

R['pass'] = PASS[0]; R['fail'] = PASS[1]
R['all_pass'] = PASS[1] == 0
json.dump(R, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== v5.6.55 LOCAL VERIFY: %d PASS / %d FAIL ===' % (PASS[0], PASS[1]))
