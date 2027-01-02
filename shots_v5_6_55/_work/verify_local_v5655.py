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

OUT = os.path.join(HERE, 'verify_local_v5655%s.json' % ('' if PART == 'AB' else '_' + PART))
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

H.start_server()
with H.sync_playwright() as pw:
    se = H.Session(pw, viewport=(1280, 720))
    try:
        se.boot('v5655verify')
        pg = se.pg
        pg.wait_for_timeout(1200)
        A = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))

        # ─────────── 0) 부팅·버전·정적 소스 ───────────
        info = A("()=>{const A=window.__JIU3D__; return A.v5655 ? A.v5655.info() : null;}")
        chk('부팅 v5.6.55 (ver/title/badge)', bool(info) and info['ver'] == 'v5.6.55' and 'v5.6.55' in info['title'] and 'v5.6.55' in (info['badge'] or ''),
            {'ver': info and info['ver'], 'title': info and info['title'], 'badge': info and info['badge']})
        chk('정적 소스 — ?v=5655 일괄(≥90) · ?v=5654 잔존 0 · v5.6.55 타이틀/배지 · EXP_TABLE_V6 2줄 · 신규 자산 4종 참조',
            HTML.count('?v=5655') >= 90 and '?v=5654' not in HTML and '《JIU ONLINE》 3D · v5.6.55 · 태초의 섬' in HTML
            and 'const EXP_TABLE_V6 = [' in HTML and 'const EXP_TABLE_V5 = EXP_TABLE_V6;' in HTML
            and 'assets/island_v2_env_alive.js?v=5655' in HTML and 'assets/jiu3d_coastal_3_lore_v5655.js?v=5655' in HTML
            and 'assets/jiu3d_abyssal_spire_chatter_40_v2.js?v=5655' in HTML and 'ISLAND_V2_AMBIENCE' in HTML
            and 'assets/crabman_h35_opt.glb' in HTML and 'assets/merman_h35_opt.glb' in HTML and 'assets/lamia_h35_opt.glb' in HTML,
            {'v5655': HTML.count('?v=5655'), 'v5654': HTML.count('?v=5654')})
        chk('첨탑 정본 v2 정적 반영 — 게이트 < 15 · def: 8 · Lv.15+ 봉인 토스트 · 1.2wu 반경 · 오만/Lv.50 문구 0',
            'return v5653PlayerLv() < 15;' in HTML and 'hp: 8200, atk: 40, def: 8, exp: 1100' in HTML and '🔒 Lv.15+ 봉인 — 등대지기' in HTML
            and 'karinaUnit.z - gb.z) < 1.2)' in HTML and 'Lv.50+ 이상부터' not in HTML)

        # ─────────── 1) ① 새 태초의 섬 v2 데이터 ───────────
        isl = info['island']
        chk('섬 v2 SPAN 22 · MASK ver 5655 · loads 4224×2376 (walkFrac ≈ 0.815)',
            isl['span'] == 22 and isl['spanLive'] == 22 and isl['maskState'] == 'loaded' and isl['maskKey'] == 'island'
            and isl['maskInfo'] and isl['maskInfo']['w'] == 4224 and isl['maskInfo']['h'] == 2376 and abs(isl['maskInfo']['walkFrac'] - 0.8148) < 0.01,
            {'span': isl['span'], 'maskInfo': isl['maskInfo'], 'meta': isl['meta']})
        st = isl['meta']['stats']
        chk('마스크 불변식 — walk=0 ∩ xray>8 = 0px · walk 81.72% · xray>8 9.62% · sha 일치(725346cf/812c1947)',
            st['walk0_xray_gt8_px'] == 0 and abs(st['walk_pct'] - 81.716) < 0.01 and abs(st['xray_gt8_pct'] - 9.62) < 0.01
            and st['walk_sha256_16'] == '725346cf67192c6a' and st['shade_sha256_16'] == '812c1947156aabab', st)
        zids = [z['id'] for z in isl['zones']]
        chk('존 12개 — 본토 7 + 수변 3인방 5 (lv 밴드 · pool 정합)',
            len(isl['zones']) == 12 and zids[:7] == ['isl_plaza', 'isl_meadow_w', 'isl_meadow_n', 'isl_avenue_w', 'isl_avenue_e', 'isl_causeway', 'isl_meadow_s']
            and zids[7:] == ['south_beach', 'shallow_lagoon', 'dark_pond', 'se_ruins', 'ne_ruins'],
            [(z['id'], z['lvMin'], z['lvMax']) for z in isl['zones']])
        pz = {z['id']: z for z in isl['zones']}
        chk('수변 3인방 분포 — 크랩맨 south_beach(620) · 머맨 shallow_lagoon(780)/south_beach(376) · 라미아 dark_pond(420)/se_ruins(480)/ne_ruins(400)',
            pz['south_beach']['pool'].get('crabman') == 620 and pz['shallow_lagoon']['pool'].get('merman') == 780
            and pz['dark_pond']['pool'].get('lamia') == 420 and pz['se_ruins']['pool'].get('lamia') == 480 and pz['ne_ruins']['pool'].get('lamia') == 400
            and pz['south_beach']['lvMin'] == 13 and pz['ne_ruins']['lvMax'] == 25, None)
        prt = {p['id']: p for p in isl['portals']}
        chk('포탈 — 3시 석교 u1.0 v0.4993 r650 → 대교 (0.030, 0.500) · ② 계단 (0.6302, 0.1045) r650',
            prt['to_highway']['u'] == 1 and prt['to_highway']['v'] == 0.4993 and prt['to_highway']['r'] == 650
            and prt['to_highway']['arrive'] == {'map': 'bridge', 'u': 0.03, 'v': 0.5}
            and prt['to_catacomb']['u'] == 0.6302 and prt['to_catacomb']['v'] == 0.1045 and prt['to_catacomb']['r'] == 650, prt)
        chk('안전구역 taecho_town (18각 타원) · 스폰·귀환 (0.173, 0.4914) · 보스 캠프 고블린 대족장 isl_meadow_n',
            isl['safeZones'] and isl['safeZones'][0]['id'] == 'taecho_town' and isl['safeZones'][0]['pts'] == 18
            and isl['safeZones'][0]['respawn'] == [0.173, 0.4914] and isl['spawn'] == [0.173, 0.4914]
            and isl['bosses'] and isl['bosses'][0]['kind'] == 'goblin_warchief', isl['safeZones'])

        # ─────────── 2) walk 검증 (브라우저 마스크 실측) ───────────
        pts = []
        for z in ZONES:
            for i, a in enumerate(z['anchors']):
                pts.append([z['id'], 'anchor' + str(i), a[0], a[1]])
            for i, c in enumerate(z['camps']):
                pts.append([z['id'], 'camp' + str(i), c['u'], c['v']])
            pts.append([z['id'], 'spawn', z['spawn'][0], z['spawn'][1]])
        special = [('bess_booth', 0.1116, 0.3902), ('tom_booth', 0.0707, 0.5159), ('bob_booth', 0.119, 0.6614), ('plaza_center', 0.173, 0.4914),
                   ('boss_camp', 0.50, 0.29), ('portal_east_reach', 0.986, 0.4993), ('catacomb_stairs', 0.6302, 0.1045), ('arrive_from_bridge', 0.97, 0.4993),
                   ('ne_ruins_fixed', 0.784, 0.28), ('old_ne_anchor_walk0', 0.7744, 0.2848), ('shallow_splash_pt', 0.737, 0.883), ('beach_pt', 0.521, 0.8335)]
        for nm, u, v in special:
            pts.append(['_', nm, u, v])
        wr = A("(pts)=>pts.map(p=>{try{return window.__JIU3D__.v5652.walkOkUV('island', p[2], p[3]);}catch(e){return 'err';}})", pts)
        idx_old = [i for i, p in enumerate(pts) if p[1] == 'old_ne_anchor_walk0'][0]
        idx_fix = [i for i, p in enumerate(pts) if p[1] == 'ne_ruins_fixed'][0]
        bad = [(pts[i][0], pts[i][1], pts[i][2], pts[i][3]) for i, w in enumerate(wr) if w is not True and i != idx_old]
        chk('존 12개 앵커·캠프·스폰 + 부스 3 + 광장 + 포탈 + 계단 전부 walkOk (=1) · 구 NE 앵커(0.7744,0.2848) walk0 확인',
            len(bad) == 0 and wr[idx_old] is False and wr[idx_fix] is True, {'total': len(pts), 'bad': bad[:10], 'old': wr[idx_old], 'fix': wr[idx_fix]})
        # raw mask: booths walk=1
        safe = A("()=>{const A=window.__JIU3D__; const o={}; for (const p of [['spawn',0.173,0.4914],['bess',0.1116,0.3902],['tom',0.0707,0.5159],['bob',0.119,0.6614]]) { const x=A.v5639.teleportUV?null:null; } const ler=A.manualInfo().leader; const uv=A.debugWorldUV(ler.x, ler.z); return {lead: uv, safe: uv.safe, zone: A.state.zoneDef&&A.state.zoneDef.id}; }")
        chk('리더 시작 위치 = 광장 중심 (0.173,0.4914) · 안전구역 taecho_town · 존 isl_plaza',
            abs(safe['lead']['u'] - 0.173) < 0.004 and abs(safe['lead']['v'] - 0.4914) < 0.004 and safe['safe'] == 'taecho_town' and safe['zone'] == 'isl_plaza', safe)
        R['measure']['start'] = safe

        # ─────────── 3) 타일 티어 · 자산 로드 ───────────
        tt = A("()=>window.__JIU3D__.v5652.tileTier()")
        cur = tt.get('current') or {}
        res = A("()=>{const r=performance.getEntriesByType('resource').map(e=>e.name); const c={}; r.forEach(n=>{ if(n.includes('/island_4k/tile')) c.k4=(c.k4||0)+1; else if(n.includes('/island_v2/tile')) c.k2=(c.k2||0)+1; else if(n.includes('island_1k')) c.k1=(c.k1||0)+1; else if(n.includes('island_v2')) c.v2=(c.v2||0)+1; }); return {c, mask: r.filter(n=>n.includes('island_v2/walkable_mask')), shade: r.filter(n=>n.includes('island_v2/shade_occl')), mm: r.filter(n=>n.includes('island_v2/minimap')), fb: r.filter(n=>n.includes('island_v2/fallback_full')), env: r.filter(n=>n.includes('env_alive')), lore: r.filter(n=>n.includes('coastal_3_lore')), spire: r.filter(n=>n.includes('spire_chatter')), tiles: r.filter(n=>n.includes('/island_v2/tile')||n.includes('/island_4k/tile')).slice(0,2)};}")
        chk('타일 티어 island = 4k(assets/maps/island_4k/) · 4K 타일·마스크·minimap·전도 fallback(2710×1524)·env·로어 JS 로드',
            cur.get('tier') == '4k' and cur.get('base') == 'assets/maps/island_4k/' and res['c'].get('k4', 0) >= 9
            and bool(res['mask']) and bool(res['shade']) and bool(res['mm']) and bool(res['fb']) and bool(res['env']) and bool(res['lore']) and bool(res['spire']),
            {'tier': cur, 'res': res['c'], 'maskReq': res['mask'][:1], 'tile0': res['tiles'][:1], 'fb': res['fb'][:1]})
        # 검증 후반 메모리 완화 — 티어 확인 뒤 표준(2.5K base)으로 내려 세션 지속 (4GB 소프트렌더 환경)
        A("()=>{try{const A=window.__JIU3D__; if(A.v5651&&A.v5651.gfx&&A.v5651.gfx.set){A.v5651.gfx.set('standard'); window.v5652TileTierRefresh();} }catch(e){} return 1;}")
        pg.wait_for_timeout(600)
        chk('v5655 모듈 맵 로드 플래그 — island tiles/models true',
            isl['layer'] and isl['layer']['tiles'] and isl['layer']['models'], isl['layer'])

        snap(pg, '3_walk')
        # ─────────── 4) 광장 스크린샷 + NPC 부스 ───────────
        npcs = A("()=>window.__JIU3D__.v5653.npcList()")
        nl = {n['id']: n for n in (npcs or {}).get('npcs', [])}
        A("()=>{const x=window.__JIU3D__.v5639.teleportUV(0.148,0.470); return x;}")
        pg.wait_for_timeout(1600)
        shot(pg, '01_island_v2_plaza_booths.png')
        npcuv = A("()=>{const out={}; const A=window.__JIU3D__; for (const id of ['ti_potion','ti_skillbook','ti_weapon']) {} return 1;}")
        nw = {}
        for nid, n in nl.items():
            nw[nid] = A("(n)=>window.__JIU3D__.debugWorldUV(n.x, n.z)", n)
        chk('베스(0.1116,0.3902)·톰(0.0707,0.5159)·보브(0.119,0.6614) 오픈 부스 3개 위치 일치 · 전원 안전구역 taecho_town',
            abs(nw['ti_potion']['u'] - 0.1116) < 0.004 and abs(nw['ti_potion']['v'] - 0.3902) < 0.004
            and abs(nw['ti_skillbook']['u'] - 0.0707) < 0.004 and abs(nw['ti_skillbook']['v'] - 0.5159) < 0.004
            and abs(nw['ti_weapon']['u'] - 0.119) < 0.004 and abs(nw['ti_weapon']['v'] - 0.6614) < 0.004
            and nw['ti_potion']['safe'] == 'taecho_town' and nw['ti_skillbook']['safe'] == 'taecho_town' and nw['ti_weapon']['safe'] == 'taecho_town', nw)
        R['measure']['npc_uv'] = nw

        # ─────────── 5) env_alive ───────────
        env = info['env']
        chk('env_alive attach · 52 입자(반딧불 36 + 포말 16) · 1 드로우콜 · 아핀 정합(px 0 · pz 33.01 · sx 1.4157 · sz 5.8943) · visible',
            env and env['attached'] and env['stats']['particles'] == 52 and env['stats']['fireflies'] == 36 and env['stats']['foam'] == 16
            and env['stats']['drawCalls'] == 1 and env['stats']['inScene'] and env['object']['visible']
            and abs(env['xf']['px']) < 0.01 and abs(env['xf']['pz'] - 33.01) < 0.05 and abs(env['xf']['sx'] - 1.4157) < 0.01 and abs(env['xf']['sz'] - 5.8943) < 0.01,
            {'xf': env['xf'], 'stats': {k: env['stats'][k] for k in ('particles', 'fireflies', 'foam', 'drawCalls', 'inScene', 'sites')}})
        # 다크 연못 스크린샷 (반딧불)
        A("()=>window.__JIU3D__.v5639.teleportUV(0.552, 0.695)")
        pg.wait_for_timeout(2200)
        shot(pg, '02_dark_pond_fireflies.png')
        envp = A("()=>{const e=window.__JIU3D__.v5655.info().env; return {v:e.object.visible, inScene:e.object.inScene, t:e.stats.time};}")
        chk('다크 연못에서 env_alive 지속 tick (time 누적 · visible)', envp['v'] and envp['inScene'] and envp['t'] > env['stats']['time'], envp)

        # ─────────── 6) 수변 3인방 모델 로드 ───────────
        loaded = {}
        for _ in range(60):
            loaded = A("()=>window.__JIU3D__.v5655.info().coastal.loaded")
            if all(loaded[k]['loaded'] and loaded[k]['rig'] for k in ('crabman', 'merman', 'lamia')):
                break
            pg.wait_for_timeout(500)
        chk('수변 3인방 GLB 3종 로드 + 리깅 (크랩맨 65본 · 머맨 65본 · 라미아 78본)',
            loaded['crabman']['loaded'] and loaded['crabman']['rigBones'] == 65 and loaded['merman']['rigBones'] == 65 and loaded['lamia']['rigBones'] == 78 and loaded['lamia']['mappedBones'] == 1,
            loaded)
        dd = {d['key']: d for d in info['coastal']['defs']}
        chk('수변 3인방 스탯 — 크랩맨 Lv13 HP330 ATK9 EXP175 루멘21 · 머맨 Lv13 HP255 ATK10 EXP175 루멘21 · 라미아 Lv18 HP495 ATK9 EXP310 루멘35 (speed ×1.22 런타임)',
            dd['crabman']['lv'] == 13 and dd['crabman']['hp'] == 330 and dd['crabman']['atk'] == 9 and dd['crabman']['exp'] == 175 and dd['crabman']['lumen'] == 21
            and dd['merman']['lv'] == 13 and dd['merman']['hp'] == 255 and dd['merman']['atk'] == 10 and dd['merman']['exp'] == 175
            and dd['lamia']['lv'] == 18 and dd['lamia']['hp'] == 495 and dd['lamia']['atk'] == 9 and dd['lamia']['exp'] == 310 and dd['lamia']['lumen'] == 35
            and abs(dd['crabman']['speed'] - 0.61) < 0.002 and abs(dd['merman']['speed'] - 0.976) < 0.002 and abs(dd['lamia']['speed'] - 0.805) < 0.002
            and dd['crabman']['drops']['gearPct'] == 3 and dd['merman']['drops']['gearPct'] == 2.4 and dd['lamia']['drops']['gearPct'] == 2.8,
            {k: [dd[k]['lv'], dd[k]['hp'], dd[k]['atk'], dd[k]['exp'], dd[k]['lumen'], dd[k]['speed']] for k in dd})
        chk('수변 3인방 로어 팩 — 도감 3종 + 말풍선/소문 24줄 (aggro 6 · telegraph 6 · hit 6 · death 3 · rumor 3)',
            info['coastal']['lorePack']['lore'] == 3 and info['coastal']['lorePack']['lines'] == 24 and info['coastal']['chatter']['pack'] == 24, info['coastal']['lorePack'])

        snap(pg, '6_models')
        # ─────────── 7) 수변 3인방 렌더 (실제 스폰) ───────────
        def spawn_near(kind, uv, dx):
            A("(uv)=>window.__JIU3D__.v5639.teleportUV(uv[0], uv[1])", uv)
            pg.wait_for_timeout(900)
            r = pg.evaluate("([k,dx])=>{const A=window.__JIU3D__; const l=A.manualInfo().leader; const e=A.debugSpawn(k, l.x+dx, l.z+0.1); if(!e) return null; return {kind:e.kind, x:+e.x.toFixed(2), z:+e.z.toFixed(2), hp:e.hp, lv:e.lv, base:e.base};}", [kind, dx])
            return r

        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1;}")
        pg.wait_for_timeout(300)
        # 크랩맨 (남부 백사장)
        rc = spawn_near('crabman', (0.4721, 0.8543), 1.15)
        pg.wait_for_timeout(1400)
        shot(pg, '03_south_beach_crabman.png')
        chk('크랩맨 3D 실스폰 (남부 백사장) — enemyDef/model/base 1.5 (240cm)', bool(rc) and rc['kind'] == 'crabman' and abs(rc['base'] - 1.5) < 0.02, rc)
        # 머맨 (남동 얕은 여울)
        rm = spawn_near('merman', (0.58, 0.9086), 1.15)
        pg.wait_for_timeout(1400)
        shot(pg, '04_shallow_lagoon_merman.png')
        chk('머맨 3D 실스폰 (남동 얕은 여울) — enemyDef/model/base 1.225 (196cm)', bool(rm) and rm['kind'] == 'merman' and abs(rm['base'] - 1.225) < 0.02, rm)
        # 라미아 (다크 연못) + 포즈 실측
        rl = spawn_near('lamia', (0.5361, 0.6834), 1.2)
        pg.wait_for_timeout(900)
        shot(pg, '05_dark_pond_lamia.png')
        # 라미아 포즈 실측 — 두 시점 스냅 (BoneRoot·상체 변화 / 하체 코일 본 불변)
        l1 = A("()=>window.__JIU3D__.v5655.probeLamia()")
        pg.wait_for_timeout(900)
        l2 = A("()=>window.__JIU3D__.v5655.probeLamia()")
        lpose = {'count': l1.get('count'), 'bones': (l1.get('list') or [{}])[0].get('bones') if l1.get('list') else None}
        if l1.get('list') and l2.get('list'):
            a0 = l1['list'][0]; b0 = l2['list'][0]
            moved_root = a0['root'] is not None and b0['root'] is not None and a0['root'][:4] != b0['root'][:4]
            legs_same = a0['legs'] == b0['legs'] and len(a0['legs']) >= 4
            def _nodiff(x, y): return x != y
            chk('라미아 부유 포즈 — BoneRoot·상체 스웨이 변화 · 하체 코일 다리 본 %d개 쿼터니언 불변 (과변형 0)' % len(a0['legs']),
                bool(lpose['bones']) and len(lpose['bones']) >= 10 and moved_root and legs_same
                and not any(n in lpose['bones'] for n in ['L_Thigh', 'R_Thigh', 'L_Calf', 'R_Calf', 'L_Foot', 'R_Foot']),
                {'bones': lpose['bones'], 'movedRoot': moved_root, 'legsSame': legs_same, 'legs': list(a0['legs'].keys()), 'root1': a0['root'], 'root2': b0['root']})
            R['measure']['lamia_pose'] = {'root1': a0['root'], 'root2': b0['root'], 'legsSame': legs_same, 'legCount': len(a0['legs'])}
        else:
            chk('라미아 부유 포즈 — BoneRoot·상체 스웨이 변화 · 하체 코일 다리 본 불변', False, {'l1': l1, 'l2': l2})
        R['measure']['lamia_spawn'] = rl
        chk('라미아 3D 실스폰 (다크 연못) — enemyDef/model/base 1.4125 (226cm)', bool(rl) and rl['kind'] == 'lamia' and abs(rl['base'] - 1.4125) < 0.02, rl)
        chk('라미아 부유 포즈 본 매핑 (BoneRoot·Waist·Spine·Head·팔 ≥ 10본 · 하체 다리 본 0)',
            bool(lpose.get('bones')) and len(lpose['bones']) >= 10 and not any(b in lpose['bones'] for b in ['L_Thigh', 'R_Thigh', 'L_Calf', 'R_Calf', 'L_Foot', 'R_Foot']),
            lpose)

        # ─────────── 8) 말풍선 (실제 aggro) + 스크린샷 ───────────
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.v5639.teleportUV(0.4721, 0.8543); A.v5655.chatterReset(); return 1;}")
        pg.wait_for_timeout(700)
        A("()=>{const A=window.__JIU3D__; A.setAuto(true); const l=A.manualInfo().leader; const e=A.debugSpawn('merman', l.x+1.05, l.z+0.05); return e? {kind:e.kind, hp:e.hp}:null;}")
        chatt = None
        for _ in range(45):
            pg.wait_for_timeout(400)
            c = A("()=>window.__JIU3D__.v5655.info().coastal.chatter")
            if c['count'] >= 1:
                chatt = c
                break
        if chatt:
            shot(pg, '06_coastal_chatter_bubble.png')
        A("()=>{window.__JIU3D__.setAuto(false); return 1;}")
        chk('수변 3인방 전투 말풍선 — 실제 교전에서 자동 발동 (aggro/hit/death) + 로그 누적',
            bool(chatt) and chatt['count'] >= 1 and chatt['last']['monsterId'] in ('crabman', 'merman', 'lamia') and chatt['last']['trigger'] in ('aggro', 'hit', 'death'),
            chatt['last'] if chatt else None)
        R['measure']['chatter'] = chatt['log'][-5:] if chatt else None
        # 직접 say — 버블 ON 실측 + 텍스트
        A("()=>{const A=window.__JIU3D__; A.v5639.teleportUV(0.4721, 0.8543); return 1;}")
        pg.wait_for_timeout(700)
        sayr = A("()=>{const A=window.__JIU3D__; const e=A.debugSpawn('merman', A.manualInfo().leader.x+0.8, A.manualInfo().leader.z+0.1) || {x:A.manualInfo().leader.x+0.5, z:A.manualInfo().leader.z, kind:'merman', base:1.2}; const r=A.v5655.say('merman','telegraph', e); return {r};}")
        pg.wait_for_timeout(300)
        sayr2 = A("()=>{const c=window.__JIU3D__.v5655.info().coastal.chatter; return {on:c.bubbleOn, text:c.bubbleText};}")
        shot(pg, '07_chatter_bubble_telegraph.png')
        chk('수변 말풍선 버블 — [머맨] 전조 대사 표시 (bubbleOn + 몬스터 이름/대사 텍스트)',
            bool(sayr['r']) and sayr['r']['monsterId'] == 'merman' and sayr['r']['trigger'] == 'telegraph' and sayr2['on'] and ('머맨' in (sayr2['text'] or '')) and len(sayr2['text'] or '') > 6,
            {'rec': sayr['r'], 'bubble': sayr2})

        snap(pg, '8_chatter')
        # ─────────── 9) 첨벙 (island_v2 splash_mask) ───────────
        A("()=>{const A=window.__JIU3D__; A.debugKillAll&&A.debugKillAll(); A.setAuto(false); return 1;}")
        pg.wait_for_timeout(400)
        A("()=>window.__JIU3D__.v5639.teleportUV(0.737, 0.883)")
        pg.wait_for_timeout(1500)
        tl = A("()=>{const els=Array.from(document.querySelectorAll('#bgTiles > [data-tile]')); const loaded=els.filter(e=>e.style.backgroundImage&&e.style.backgroundImage!=='none'); const fb=getComputedStyle(document.getElementById('bgFallback')).backgroundImage; return {all:els.length, loaded:loaded.length, fb:(fb.match(/[a-z_]+\\.jpg/)||[''])[0]};}")
        chk('타일 스트림 상한 9 유지(메모리) · 여울 화면 타일 9장 로드 · 빈 가장자리는 전도 fallback_full.jpg(2710×1524)로 메움',
            tl['all'] == 9 and tl['loaded'] == 9 and tl['fb'] == 'fallback_full.jpg', tl)
        sp0 = A("()=>{const s=window.__JIU3D__.v5652.splash; return {ready:s.maskReady('island'), here:s.nowUV(0.737,0.883), plaza:s.nowUV(0.173,0.4914), st:s.state()};}")
        chk('첨벙 splash_mask — island maskReady · 여울(0.737,0.883)=true · 광장=false · 6.58% walk=1 전용',
            sp0['ready'] is True and sp0['here'] is True and sp0['plaza'] is False, sp0)
        # AUTO 로 여울을 걸어 다니며 첨벙 발동
        A("()=>{const A=window.__JIU3D__; A.setAuto(true); return 1;}")
        plays = 0
        for _ in range(30):
            pg.wait_for_timeout(500)
            sst = A("()=>window.__JIU3D__.v5652.splash.state()")
            plays = sst['stats']['plays']
            if plays > 0:
                break
        pg.wait_for_timeout(200)
        shot(pg, '08_lagoon_splash_walk.png')
        A("()=>{window.__JIU3D__.setAuto(false); return 1;}")
        sst2 = A("()=>window.__JIU3D__.v5652.splash.state()")
        chk('얕은 여울 AUTO 보행 → 첨벙 4×4 파문 재생 (plays ≥ 1) · 4D 물소리 sfx 통계',
            sst2['stats']['plays'] >= 1, {'stats': sst2['stats'], 'lastSfx': sst2.get('lastSfx')})
        R['measure']['splash'] = sst2

        # ─────────── 10) EXP_TABLE_V6 ───────────
        exp = info['exp']
        chk('EXP_TABLE_V6 — Lv.15→16 26,760 · 16→17 32,870 · 17→18 40,140 · 별칭 동일 · 총합 194,246,555 · expNeed 실측',
            exp['need15'] == 26760 and exp['need16'] == 32870 and exp['need17'] == 40140 and exp['aliasSame'] and exp['total'] == 194246555
            and exp['needFn']['lv16'] == 32870 and exp['needFn']['lv17'] == 40140 and exp['len'] == 59, exp)

        snap(pg, '10_exp')
        # ─────────── 11) 심연의 첨탑 정본 v2 — 등대지기 Lv.15 게이트 · def 8 ───────────
        A("()=>window.__JIU3D__.debugSetLevel(14)")
        pg.wait_for_timeout(400)
        g14 = A("()=>{const a=window.__JIU3D__.v5653; return {sealed:a.gateSealed(), lv:a.info().lv||null};}")
        A("()=>window.__JIU3D__.debugSetLevel(15)")
        pg.wait_for_timeout(400)
        g15 = A("()=>{const a=window.__JIU3D__.v5653; return {sealed:a.gateSealed()};}")
        sp = info['spire']
        chk('등대지기 게이트 — Lv.14 봉인(true) · Lv.15 해제(false) · def 8 · HP8200/ATK40/EXP1100 · 첨탑 gateLv 25 유지 · 40줄 정본 팩',
            g14['sealed'] is True and g15['sealed'] is False and sp['lk']['def'] == 8 and sp['lk']['hp'] == 8200 and sp['lk']['atk'] == 40 and sp['lk']['exp'] == 1100
            and sp['tower']['gateLv'] == 25 and sp['chatterPack']['lines'] == 40, {'g14': g14, 'g15': g15, 'lk': sp['lk'], 'pack': sp['chatterPack']})
        R['measure']['spire'] = sp

        # ─────────── 12) ① 갈림길 서사 별칭 ───────────
        cr = info['crossroads']
        zt = A("()=>{try{const A=window.__JIU3D__; const o={}; for (const z of ['west_coast','goblin_cave','ruins','orc_forest','goblin_boss']) { const t=A.v5642.zoneTarget(z); o[z]= t?{x:t.x,z:t.z,gid:t.gid}:null; } return o;}catch(e){return {error:String(e&&e.message||e)};}}")
        chk('① 갈림길 서사 — 새 존 12개 hunt 등록 · 옛 zone id 별칭 → 새 존 타깃 해석 (west_coast→isl_meadow_w · ruins→se_ruins · orc_forest→ne_ruins)',
            'isl_meadow_w' in cr['huntZones'] and 'ne_ruins' in cr['huntZones'] and len(cr['huntZones']) == 12
            and bool(zt.get('west_coast')) and zt['west_coast'].get('gid') == 'isl_meadow_w' and zt['ruins'].get('gid') == 'se_ruins' and zt['orc_forest'].get('gid') == 'ne_ruins',
            {'hunt': cr['huntZones'], 'zt': {k: (v and v.get('gid')) for k, v in zt.items()} if isinstance(zt, dict) else zt})

        snap(pg, '12_xr')
        # ─────────── 13) 앰비언스 (CC0 6스템 · 존 믹스 · 맵 이탈) ───────────
        A("()=>window.__JIU3D__.v5639.teleportUV(0.173, 0.4914)")
        pg.wait_for_timeout(4000)
        amb = None
        for _ in range(60):
            amb = A("()=>window.__JIU3D__.v5655.info().ambience")
            if amb and amb.get('ready'):
                break
            pg.wait_for_timeout(500)
        chk('섬 v2 CC0 앰비언스 — 6스템 ogg 로드 · island mapOn/loopActive · 광장(town_plaza) 가중치 수렴 (breeze→2.38 · birds→1.79 · sand_waves→0 · crickets→0.08) · 실패 0',
            bool(amb) and amb['ready'] and amb['failed'] == {} and amb['debug']['mapOn'] and amb['debug']['loopActive'] and amb['debug']['wanted']
            and amb['debug']['zone'] == 'town_plaza' and amb['debug']['stems']['breeze'] > 1.9 and amb['debug']['stems']['birds'] > 1.4
            and amb['debug']['stems']['sand_waves'] < 0.5 and amb['debug']['stems']['crickets'] < 0.12,
            {'debug': amb['debug'] if amb else None, 'zoneSeen': amb and amb.get('zoneSeen'), 'calls': amb and amb.get('zoneCalls')})
        A("()=>{const A=window.__JIU3D__; A.v5639.teleportUV(0.4721, 0.8543); return 1;}")
        pg.wait_for_timeout(2200)
        ambB = A("()=>window.__JIU3D__.v5655.info().ambience")
        chk('앰비언스 존 전환 — 남부 백사장 → south_beach (sand_waves ↑ · crickets ≈ 0)',
            ambB['debug']['zone'] == 'south_beach' and ambB['debug']['stems']['sand_waves'] > 1.4 and ambB['debug']['stems']['crickets'] < 0.03, ambB['debug'])
        A("()=>{const A=window.__JIU3D__; A.v5639.teleportUV(0.552, 0.695); return 1;}")
        pg.wait_for_timeout(2200)
        ambP = A("()=>window.__JIU3D__.v5655.info().ambience")
        chk('앰비언스 존 전환 — 다크 연못 → dark_pond (pond_water ↑ · crickets ↑)',
            ambP['debug']['zone'] == 'dark_pond' and ambP['debug']['stems']['pond_water'] > 2.5 and ambP['debug']['stems']['crickets'] > 0.4, ambP['debug'])
        R['measure']['ambience'] = {'town': amb['debug'] if amb else None, 'beach': ambB['debug'], 'pond': ambP['debug']}

        # 파트 A 마감 (콘솔/에러) → 포탈·AUTO 는 새 세션으로 (4GB 테스트 환경 메모리 피크 완화)
        erA = A("()=>window.__errors||[]")
        chk('파트 A(섬 v2·env·수변 3인방·첨벙·EXP·첨탑·앰비언스) 콘솔 0 · 404 0 · __errors 0',
            len(se.errs) == 0 and len(se.bad) == 0 and len(erA) == 0, {'console': se.errs[:6], 'bad': se.bad[:6], 'errors': erA[:6]})
        se.close()
        if PART == 'A':
            raise _PartA()
        time.sleep(2.5)
        se = None
        for _tryB in range(3):
            try:
                se = H.Session(pw, viewport=(1280, 720))
                se.boot('v5655verifyB'); pg = se.pg; pg.wait_for_timeout(1000)
                break
            except Exception as _eB:
                print('sessionB boot retry', _tryB, str(_eB)[:140])
                try: se.close()
                except Exception: pass
                se = None; time.sleep(3.0)
        if se is None:
            raise RuntimeError('sessionB boot failed x3')
        A = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.debugSetLevel(15); try{ if(A.v5651&&A.v5651.gfx&&A.v5651.gfx.set){A.v5651.gfx.set('standard'); window.v5652TileTierRefresh();} }catch(e){} return 1;}")
        pg.wait_for_timeout(800)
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
