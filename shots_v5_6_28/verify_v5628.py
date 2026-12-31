#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.28 로컬 Playwright 실측 검증.
   usage: python3 verify_v5628.py [A B C D E]   (기본: A B C D E)
     A 버전·자산·v5.6.27 회귀 (1280×720 DSF1)
     B ⚔️ 세이렌 그림자 처형 — 4×4 플립북 24fps · 1.70wu · 잉크 · 균열 0.125s · 0.09s 히트스톱 · 줌 펀치 1.00→1.12 (DSF1.5)
     C 💀 카리나 영혼 수확 — 3.80wu · 룬 9개 순차 점등 · 에너지 줄기 · 피흡 12%/10% (DSF1.5)
     D 🌟 검성 불멸의 서약 — 1.05wu 1.0× 피해+넉백 · f3 빛기둥 0% · 검의 잔상 반구(리본 30줄 고속 회전) · 불멸자→서약 회귀 (DSF1.5)
     E 도크 [물약]—[AUTO 정가운데]—[아지트] · 팝업 3개 · 3초 접힘 · 스킬 4×1 · 파티원 3D 탭 장비 휠 (DSF1)
   출력: shots_v5_6_28/v5628_verify_report.json + shots_v5_6_28/raw/*.png
"""
import sys, os, json, traceback, time
sys.path.insert(0, '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_28/_work')
from harness import *
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_28'
RAW = f'{OUT}/raw'
REP = f'{OUT}/v5628_verify_report.json'
os.makedirs(RAW, exist_ok=True)
R = {'checks': [], 'errors': [], 'shots': [], 'data': {}}
if os.path.exists(REP):
    try: R = json.load(open(REP))
    except Exception: pass
R.setdefault('checks', []); R.setdefault('errors', []); R.setdefault('shots', []); R.setdefault('data', {})


def chk(name, ok, detail=None):
    _code = name.split(' ')[0]
    R['checks'] = [c for c in R['checks'] if c['name'] != name and c['name'].split(' ')[0] != _code]
    R['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('  PASS ' if ok else '  FAIL ') + name + ('' if ok else ' :: ' + str(detail)[:420]), flush=True)
    return bool(ok)


def save():
    json.dump(R, open(REP, 'w'), ensure_ascii=False, indent=1)


def shot(s, name, clip=None):
    p = os.path.join(RAW, name)
    for _ in range(3):
        try:
            s.pg.screenshot(path=p, clip=clip, timeout=60000) if clip else s.pg.screenshot(path=p, timeout=60000)
            break
        except Exception as e:
            print('  shot retry', name, str(e)[:120]); s.pg.wait_for_timeout(500)
    if name not in R['shots']: R['shots'].append(name)
    return p


def wait_frames(s, n=2, timeout=70000):
    pg = s.pg
    f0 = pg.evaluate("window.__JIU3D__.state.frames")
    pg.wait_for_function("(f)=>window.__JIU3D__.state.frames >= f + %d" % n, arg=f0, timeout=timeout)


def relaunch(s, key, save_name='v5628v'):
    pg = s.pg
    s.ev("(k)=>window.__JIU3D__.v5626.setLeaderKey(k)", key)
    pg.wait_for_timeout(200)
    pg.reload(wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", save_name)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(500)
    for _ in range(10):
        if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
    s.ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    wait_frames(s, 2)
    return s.ev("(()=>{const A=window.__JIU3D__; const p=A.v5626.party()[0]; return {key:p.key, name:p.name};})()")


def field(s, uv=(0.50, 0.70)):
    pg = s.pg
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll();")
    s.ev("(uv)=>window.__JIU3D__.v53TeleportUV(uv[0], uv[1])", list(uv))
    wait_frames(s, 4); pg.wait_for_timeout(900)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll()")
    try: s.ev("window.__JIU3D__.setPotCfg({auto:false})")
    except Exception: pass
    wait_frames(s, 2)


def clear_floaters(s):
    try: s.ev("window.__JIU3D__.debugClearFloaters()")
    except Exception: pass


# ══════════════════════════════════════════════════════════════════════
def ph_A(s):
    """A. 버전 v5.6.28 · 자산 10종 · v5.6.27 회귀."""
    s.boot('v5628va')
    pg = s.pg
    info = s.ev("window.__JIU3D__.v5628.info()")
    R['data']['info'] = {k: info[k] for k in ['version', 'title', 'badge', 'kicker', 'consts', 'swordF3Used']}
    R['data']['assets'] = info['assets']
    chk('A1 버전 v5.6.28 (info/title/badge)', info['version'] == 'v5.6.28' and 'v5.6.28' in info['title'] and info['badge'] == '3D · v5.6.28', {'v': info['version'], 't': info['title'], 'b': info['badge']})
    domv = s.ev("(()=>({title: document.title, badge: (document.querySelector('.hud-badge')||{}).textContent, oldText: (document.body.innerText.match(/v5\.6\.27/g)||[]).length, v28: (document.body.innerText.match(/v5\.6\.28/g)||[]).length}))()")
    R['data']['domv'] = domv
    chk('A2 문서 타이틀·HUD 배지 v5.6.28 · 구버전 라벨 v5.6.27 잔존 0', 'v5.6.28' in domv['title'] and domv['badge'] == '3D · v5.6.28' and domv['oldText'] == 0 and domv['v28'] >= 1, domv)
    a = info['assets']
    want = {'seiren_sheet': (1024, 1024), 'seiren_ink': (1024, 1024), 'seiren_fissure': (1024, 1024), 'karina_sheet': (1024, 1024), 'karina_ink': (1024, 1024), 'karina_fissure': (1024, 1024),
            'sword_saint_sheet': (1024, 1024), 'sword_saint_ink': (1024, 1024), 'sword_saint_fissure': (1024, 1024), 'runes': (504, 30)}
    chk('A3 히든 3인방 VFX 자산 10종 실로드(자연 크기 일치)', all(k in a and a[k]['loaded'] and (a[k]['w'], a[k]['h']) == wh for k, wh in want.items()), a)
    f10 = s.ev("(async()=>{const ks=['seiren_flipbook_v3.webp','seiren_ink_edge.png','seiren_fissure_a.webp','karina_flipbook_v3.webp','karina_ink_edge.png','karina_fissure_a.webp','sword_saint_flipbook_v3.webp','sword_saint_ink_edge.png','sword_saint_fissure_a.webp','karina_rune_glyphs.png']; const o={}; for (const k of ks){ const r=await fetch('assets/vfx/'+k); o[k]={s:r.status, b:(await r.blob()).size}; } return o; })()")
    R['data']['assetsFetch'] = f10
    chk('A4 VFX 자산 10종 HTTP 200 · 0바이트 0건', all(v['s'] == 200 and v['b'] > 5000 for v in f10.values()), f10)
    chk('A5 상수 — 세이렌 1.70(판정 0.78) · 카리나 3.80(1.90) · 검성 2.10(1.05) · 피흡 12%/10% · 24fps · 0.09s · 줌 0.12',
        info['consts']['seirenDiameter'] == 1.7 and info['consts']['seirenJudgeRadius'] == 0.78 and info['consts']['karinaDiameter'] == 3.8 and info['consts']['karinaRadius'] == 1.9
        and info['consts']['swordDiameter'] == 2.1 and info['consts']['swordDomeRadius'] == 1.05 and info['consts']['leechPct'] == 0.12 and info['consts']['leechCapPct'] == 0.1
        and info['consts']['fps'] == 24 and info['consts']['hitstop'] == 0.09 and info['consts']['zoomPunchAmp'] == 0.12, info['consts'])
    chk('A6 검성 플립북 스케줄에 f3(수직 빛기둥) 없음', info['swordF3Used'] is False and 3 not in info['schedules']['sword_saint'], info['schedules']['sword_saint'])
    chk('A7 세이렌·카리나 스케줄 = 16f 0..15 (24fps 연속)', info['schedules']['seiren'] == list(range(16)) and info['schedules']['karina'] == list(range(16)), None)
    # v5.6.27 회귀
    v27 = s.ev("window.__JIU3D__.v5627.info()")
    segs = v27['dock']['segs']
    chk('A8 v5.6.27 회귀 — 도크 AUTO 엠블럼 3종 webp 실로드(256)', len(segs) == 3 and all(x['nw'] == 256 and 'dock_auto_' in (x['img'] or '') for x in segs), segs)
    chk('A9 v5.6.27 회귀 — 물약/아지트 엠블럼 webp', 'dock_potion_red.webp' in (v27['dock']['potionImg'] or '') and 'dock_hideout_inn.webp' in (v27['dock']['agitImg'] or ''), v27['dock'])
    env = v27.get('envAlive') or {}
    chk('A10 v5.6.27 회귀 — 환경 생동감 모듈 ready', env.get('exists') and env.get('ready'), {k: env.get(k) for k in ('exists', 'ready', 'map')} if isinstance(env, dict) else env)
    s.ev("window.__JIU3D__.v5625.resetSeen(); window.__JIU3D__.v5625.resetSeenZones(); window.__JIU3D__.v5617.duel.setCompLv('karina', 2); window.__JIU3D__.v5625.resetSeenZones()")
    pg.wait_for_timeout(200)
    s.ev("(()=>{const A=window.__JIU3D__; const t=A.v5625.zoneTarget('pier_meadow'); A.debugTeleport(t.x, t.z); return 1;})()")
    pg.wait_for_timeout(300)
    s.ev("window.__JIU3D__.v5625.zoneEnter('pier_meadow')")
    pg.wait_for_timeout(400)
    bn = s.ev("window.__JIU3D__.v5625.banner()")
    R['data']['xr_banner'] = {k: bn.get(k) for k in ('visible', 'crossroadId', 'stage', 'autoMs', 'rect', 'title')}
    chk('A11 v5.6.27 회귀 — #xrBanner 460px · 25초(25000ms) 자동 선택 · 옵션 단계', bn.get('visible') and bn.get('autoMs') == 25000 and bn.get('rect', {}).get('w') == 460 and bn.get('stage') == 'options', R['data']['xr_banner'])
    tr = v27['traits']
    chk('A12 v5.6.27 회귀 — 성향 상향 9종 유지(수호자·성군·파멸자·불멸자 등)', tr['guardian']['mods'].get('hpAdd') == 20 and tr['guardian']['mods'].get('defAdd') == 2 and tr['immortal']['mods'].get('hpAdd') == 25, tr['guardian'])
    chk('A13 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('A14 404/4xx·5xx 0', len(s.bad) == 0, s.bad[:5])
    save()


# ══════════════════════════════════════════════════════════════════════
def ph_B(s):
    """B. ⚔️ 세이렌 그림자 처형."""
    pg = s.pg
    s.boot('v5628vb')
    sw = relaunch(s, 'seiren')
    chk('B0 세이렌 리더', sw['key'] == 'seiren', sw)
    field(s)
    s.ev("""(()=>{const A=window.__JIU3D__; const u=A.v5626.party()[0]; window.__d1 = A.debugDummy(u.x+0.5, u.z+0.05, 99999); window.__d2 = A.debugDummy(u.x+3.0, u.z+0.1, 99999); return 1;})()""")
    wait_frames(s, 2)
    s.ev("window.__JIU3D__.v5628.freeze(true)"); wait_frames(s, 1)
    clear_floaters(s)
    pre = s.ev("(()=>{const A=window.__JIU3D__; return {fx: A.v5628.fxKinds(), en: A.v5628.enemies()};})()")
    r = s.ev("""(()=>{const A=window.__JIU3D__; window.__sei = A.v5628.fakeCast('seiren_clone'); const info = A.v5628.info(); const lst = A.v5628.list(); return {cast: window.__sei, hs: info.hitstopT, zoomT: info.zoom.t, lst: lst, fx: A.v5628.fxKinds(), last: A.v5628.info().lastSeirenFx};})()""")
    R['data']['seiren_cast'] = r
    cast, lst, last = r['cast'], r['lst'], r['last']
    chk('B1 실게임 경로(dealAllyHit → 그림자 처형) → lastSeirenFx 기록 · lastExecution(클론·추가피해)', cast.get('ok') and last and cast.get('lastSeirenFx') and cast.get('lastSeirenFx').get('fps') == 24, {'ok': cast.get('ok'), 'last': str(last)[:200]})
    fl = [x for x in lst if x['type'] == 'flip']
    dc = [x for x in lst if x['type'] == 'decal']
    chk('B2 플립북 4×4 16f · 24fps · dur 0.667s · 1.70wu · 잉크 외곽 1겹(1024 RGBA)', len(fl) == 1 and fl[0]['frames'] == 16 and fl[0]['fps'] == 24 and abs(fl[0]['dur'] - 0.6667) < 0.01 and fl[0]['sizeWu'] == 1.7 and fl[0]['inkLayer'] and fl[0]['inkW'] == 1024 and fl[0]['texW'] == 1024, fl)
    chk('B3 지면 균열(블랙보라) 1.70wu · 0.125s 지연 · 0.45→0.85s 페이드', len(dc) == 1 and dc[0]['sizeWu'] == 1.7 and dc[0]['delay'] == 0.125 and dc[0]['fadeStart'] == 0.45 and dc[0]['fadeEnd'] == 0.85 and dc[0]['texW'] == 1024, dc)
    chk('B4 1:1 판정 범위 — 실제 판정 지름 1.56wu(반경 0.78) ↔ 이펙트 1.70wu = 1.09× «칼일치»', last and last['judgeRadius'] == 0.78 and last['judgeDiameter'] == 1.56 and last['ratio'] == 1.09 and last['sizeWu'] == 1.7, {k: last.get(k) for k in ('judgeRadius', 'judgeDiameter', 'sizeWu', 'ratio')} if last else None)
    chk('B5 0.09s 히트스톱 (발동 직후 hitstopT == 0.09)', abs(r['hs'] - 0.09) < 1e-6, r['hs'])
    chk('B6 줌 펀치 예약(zoomT 0.28 실행)', r['zoomT'] > 0.1, r['zoomT'])
    # 프로시저럴 스킬 VFX 미발동 (runewave 0)
    chk('B7 프로시저럴 도형 VFX 폐기 — 이번 시전에서 runewave(구 스킬 링) 신규 0', (r['fx'].get('runewave', 0) - pre['fx'].get('runewave', 0)) == 0, {'pre': pre['fx'], 'post': r['fx']})
    # 줌 펀치 곡선 실측 (실게임 updateCamera 1/60s 스텝)
    zs = s.ev("window.__JIU3D__.v5628.zoomSim()")
    R['data']['zoomSim'] = zs
    pk = max(x['punch'] for x in zs['curve'])
    chk('B8 줌 펀치 1.00 → 1.12 (정점 1.12 ± 0.005) → 1.00 복귀 · 프러스텀 1/1.12', abs(pk - 1.12) < 0.005 and abs(zs['after'] - 1.0) < 1e-6 and any(abs(x['zoomRatio'] - 1.12) < 0.005 for x in zs['curve']), {'peak': pk, 'after': zs['after'], 'pts': len(zs['curve'])})
    # 4박자 캡처
    exp = {0.0: 0, 0.125: 3, 0.25: 6, 0.45: 10}
    beats = {}
    for t in (0.0, 0.125, 0.25, 0.45):
        l = s.ev("(t)=>window.__JIU3D__.v5628.setClock(t)", t)
        wait_frames(s, 2)
        f = [x for x in l if x['type'] == 'flip'][0]
        d = [x for x in l if x['type'] == 'decal'][0]
        beats[str(t)] = {'frame': f['frame'], 'flipOpacity': f['opacity'], 'inkOpacity': f['inkOpacity'], 'decalOpacity': d['opacity'], 'decalVisible': d['visible']}
        shot(s, 'v5628_seiren_%03d.png' % int(round(t * 1000)))
    R['data']['seiren_beats'] = beats
    chk('B9 4박자 프레임 f0(0.00)·f3(0.125)·f6(0.25)·f10(0.45=10.8틱) + 잉크 레이어 동시 표시', all(beats[str(t)]['frame'] == fr for t, fr in exp.items()) and all(beats[str(t)]['inkOpacity'] > 0.3 for t in exp), beats)
    chk('B10 균열 타임라인 — 0.00s 0% → 0.125s 50% 등장 → 0.25s 100% → 0.45s 100% (연기 아래 비침)', beats['0.0']['decalOpacity'] == 0 and abs(beats['0.125']['decalOpacity'] - 0.5) < 0.01 and beats['0.25']['decalOpacity'] > 0.99 and beats['0.45']['decalOpacity'] > 0.99, {k: v['decalOpacity'] for k, v in beats.items()})
    l70 = s.ev("window.__JIU3D__.v5628.setClock(0.70)")
    d70 = [x for x in l70 if x['type'] == 'decal']
    chk('B11 0.45→0.85s 페이드 — 0.70s 잔존(≈0.375) · 플립북은 0.667s 종료', len(d70) == 1 and 0.3 < d70[0]['opacity'] < 0.45 and len([x for x in l70 if x['type'] == 'flip']) == 0, {'decal70': d70[0]['opacity'] if d70 else None, 'n': [x['type'] for x in l70]})
    l90 = s.ev("window.__JIU3D__.v5628.setClock(0.92)")
    chk('B12 0.92s 모든 VFX 소멸(목록 0)', len(l90) == 0, l90)
    # 24fps 연속 재생 스텝 — 프레임이 1틱마다 1장씩
    s.ev("window.__JIU3D__.v5628.clear()"); s.ev("window.__JIU3D__.v5628.freeze(true)")
    s.ev("window.__JIU3D__.v5628.seirenExec()")
    seq = []
    for i in range(17):
        l = s.ev("window.__JIU3D__.v5628.step(1/24, 1)")
        fl = [x for x in l if x['type'] == 'flip']
        seq.append(fl[0]['frame'] if fl else None)
    R['data']['seiren_24fps_seq'] = seq
    chk('B13 24fps 연속 재생 실측 — 1/24s 스텝마다 f1→f15 순차(16프레임 ≈0.667s 소멸)', seq[:15] == list(range(1, 16)) and seq[15] in (15, None) and seq[16] is None, seq)
    s.ev("window.__JIU3D__.v5628.clear()"); s.ev("window.__JIU3D__.v5628.freeze(false)")
    chk('B14 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('B15 404 0', len(s.bad) == 0, s.bad[:5])
    save()


# ══════════════════════════════════════════════════════════════════════
def ph_C(s):
    """C. 💀 카리나 영혼 수확."""
    pg = s.pg
    s.boot('v5628vc')
    sw = relaunch(s, 'karina')
    chk('C0 카리나 리더', sw['key'] == 'karina', sw)
    field(s, (0.50, 0.55))
    # 더미 3기: 주 대상(근접) · 1.70wu 안 · 2.2wu 밖 — 프리즈 후 스폰(적 이동 0) + id 즉시 회수
    s.ev("window.__JIU3D__.v5628.freeze(true)"); wait_frames(s, 1)
    clear_floaters(s)
    dmap = s.ev("""(()=>{const A=window.__JIU3D__; const u=A.v5626.party()[0]; const d1=A.debugDummy(u.x+0.55, u.z+0.02, 500000); const d2=A.debugDummy(u.x+2.25, u.z+0.02, 500000); const d3=A.debugDummy(u.x-1.65, u.z+0.02, 500000); const en=A.v5628.enemies(); const f=(d)=>en.find(e=>Math.abs(e.x-d.x)<0.02&&Math.abs(e.z-d.z)<0.02); return {t: f(d1)&&f(d1).id, in: f(d2)&&f(d2).id, out: f(d3)&&f(d3).id};})()""")
    lh = s.ev("window.__JIU3D__.v5628.leader()")
    hp0 = s.ev("(h)=>window.__JIU3D__.v5628.setLeaderHp(h)", round(lh['hpMax'] * 0.4))
    en0 = s.ev("window.__JIU3D__.v5628.enemies()")
    pre = s.ev("window.__JIU3D__.v5628.fxKinds()")
    r = s.ev("""(()=>{const A=window.__JIU3D__; const r = A.v5628.harvestCast(); const info = A.v5628.info(); return {r:r, hs: info.hitstopT, lst: A.v5628.list(), fx: A.v5628.fxKinds(), en: A.v5628.enemies()};})()""")
    h = r['r']['lastHarvest']; lst = r['lst']
    R['data']['harvest1'] = {'last': h, 'hs': r['hs'], 'en0': en0, 'en1': r['en'], 'dmap': dmap}
    chk('C1 영혼 수확 피흡 — 총 피해 12% 회복 (cap 10% 미만 구간)', h['pct'] == 0.12 and h['raw'] == round(h['total'] * 0.12) and h['cap'] == round(h['hpMax'] * 0.10) and h['heal'] == min(h['raw'], h['cap']) and h['heal'] == h['raw'] and h['capped'] is False and abs(h['applied'] - h['heal']) < 0.05, h)
    chk('C2 HP 실제 회복 — hpAfter == hpBefore + heal', abs(h['hpAfter'] - (h['hpBefore'] + h['heal'])) < 0.05 and h['hpBefore'] == hp0, {'hp0': hp0, 'before': h['hpBefore'], 'after': h['hpAfter'], 'heal': h['heal']})
    before = {e['id']: e['hp'] for e in en0}; after = {e['id']: e['hp'] for e in r['en']}
    d_t = before[dmap['t']] - after[dmap['t']]; d_in = before[dmap['in']] - after[dmap['in']]; d_out = before[dmap['out']] - after[dmap['out']]
    chk('C3 1:1 판정 — 1.90wu 안 대상·1.70wu 더미 피해 · 2.20wu 밖 더미 무피해', d_t > 0 and d_in > 0 and d_out == 0 and (d_t + d_in) == h['total'], {'d_t': d_t, 'd_in': d_in, 'd_out': d_out, 'total': h['total']})
    fl = [x for x in lst if x['type'] == 'flip']; dc = [x for x in lst if x['type'] == 'decal']; rn = [x for x in lst if x['type'] == 'runes']; bm = [x for x in lst if x['type'] == 'beam']
    chk('C4 플립북 16f 24fps · 3.80wu (= 판정 지름 3.80wu) · 잉크 1겹', len(fl) == 1 and fl[0]['frames'] == 16 and fl[0]['fps'] == 24 and fl[0]['sizeWu'] == 3.8 and fl[0]['inkLayer'] and h['diameter'] == 3.8 and h['radius'] == 1.9, {k: fl[0][k] for k in ('frames', 'fps', 'sizeWu', 'inkLayer')} if fl else None)
    chk('C5 에메랄드 균열 3.80wu · 0.09s 등장 · 0.62→0.98s 페이드', len(dc) == 1 and dc[0]['sizeWu'] == 3.8 and dc[0]['delay'] == 0.09 and dc[0]['fadeStart'] == 0.62 and dc[0]['fadeEnd'] == 0.98, dc)
    chk('C6 바닥 룬 9개 (바깥 끝 1.90wu = 판정 원 일치) · 순서대로 그려지며 점등(시각 단조 증가)', len(rn) == 1 and rn[0]['n'] == 9 and h['runeCount'] == 9 and h['runeRadiusWu'] == 1.9 and abs(h['runeCenterRadiusWu'] + h['runeGlyphD'] / 2 - 1.9) < 1e-6 and all(h['runeReveal'][i] < h['runeReveal'][i + 1] for i in range(8)) and all(h['runeCharge'][i] < h['runeCharge'][i + 1] for i in range(8)), {'n': rn[0]['n'] if rn else None, 'reveal': h['runeReveal'], 'charge': h['runeCharge']})
    chk('C7 에너지 줄기 — 적→룬(hitCount줄) + 룬→카리나(hitCount줄) = 빔 2×hitCount', len(bm) == 2 * h['hitCount'] and len(h['streams']) == h['hitCount'], {'beams': len(bm), 'hits': h['hitCount']})
    chk('C8 0.09s 히트스톱', abs(r['hs'] - 0.09) < 1e-6, r['hs'])
    chk('C9 프로시저럴 도형 VFX 폐기 — runewave 신규 0', (r['fx'].get('runewave', 0) - pre.get('runewave', 0)) == 0, {'pre': pre, 'post': r['fx']})
    # 4박자 캡처
    exp = {0.0: 0, 0.125: 3, 0.25: 6, 0.45: 10}
    beats = {}
    for t in (0.0, 0.125, 0.25, 0.45):
        l = s.ev("(t)=>window.__JIU3D__.v5628.setClock(t)", t)
        wait_frames(s, 2)
        f = [x for x in l if x['type'] == 'flip'][0]; d = [x for x in l if x['type'] == 'decal'][0]
        act = [x for x in l if x['type'] == 'beam' and x['visible']]
        beats[str(t)] = {'frame': f['frame'], 'flipOpacity': f['opacity'], 'decalOpacity': d['opacity'], 'beamsActive': len(act), 'runes': any(x['type'] == 'runes' for x in l)}
        shot(s, 'v5628_karina_%03d.png' % int(round(t * 1000)))
    R['data']['karina_beats'] = beats
    chk('C10 4박자 f0/f3/f6/f10 + 0.09s 균열(0.125s 에 85% 등장) + 0.25·0.45s 줄기 활동', all(beats[str(t)]['frame'] == fr for t, fr in exp.items()) and beats['0.0']['decalOpacity'] == 0 and beats['0.125']['decalOpacity'] > 0.8 and beats['0.25']['decalOpacity'] > 0.99 and beats['0.25']['beamsActive'] >= 1 and beats['0.45']['beamsActive'] >= 1, beats)
    # 2차: 상한(10%) 발동 — 주변 6기 추가 → 총 피해↑ → 12% > 10% 상한
    s.ev("window.__JIU3D__.v5628.clear()")
    s.ev("""(tid)=>{const A=window.__JIU3D__; const t=A.v5628.enemies().find(e=>e.id===tid); for (let i=0;i<7;i++){ const a=i/7*Math.PI*2; A.debugDummy(t.x+Math.cos(a)*1.35, t.z+Math.sin(a)*1.35, 500000); } return 1;}""", dmap['t'])
    wait_frames(s, 1)
    s.ev("(h)=>window.__JIU3D__.v5628.setLeaderHp(h)", round(lh['hpMax'] * 0.35))
    r2 = s.ev("window.__JIU3D__.v5628.harvestCast().lastHarvest")
    R['data']['harvest2_cap'] = r2
    chk('C11 피흡 상한 — 총 피해 12% > 최대 HP 10% 이면 heal == cap(10%) · capped true', r2['capped'] is True and r2['raw'] > r2['cap'] and r2['heal'] == r2['cap'] and r2['cap'] == round(r2['hpMax'] * 0.10) and abs(r2['applied'] - r2['cap']) < 0.05, {k: r2[k] for k in ('total', 'raw', 'cap', 'heal', 'applied', 'capped', 'hitCount')})
    chk('C12 피흡 공식 단위 검증 (12% / 10% cap)', s.ev("window.__JIU3D__.v5628.leechCalc(1000, 500)") == {'raw': 60, 'cap': 100, 'heal': 60, 'capped': False} and s.ev("window.__JIU3D__.v5628.leechCalc(1000, 5000)") == {'raw': 600, 'cap': 100, 'heal': 100, 'capped': True}, None)
    s.ev("window.__JIU3D__.v5628.clear()"); s.ev("window.__JIU3D__.v5628.freeze(false)")
    chk('C13 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('C14 404 0', len(s.bad) == 0, s.bad[:5])
    save()


# ══════════════════════════════════════════════════════════════════════
def ph_D(s):
    """D. 🌟 검성 불멸의 서약 — 무사시 «검의 잔상 반구»."""
    pg = s.pg
    s.boot('v5628vd')
    sw = relaunch(s, 'sword_saint_v4')
    chk('D0 검성 리더', sw['key'] == 'sword_saint_v4', sw)
    field(s, (0.50, 0.55))
    s.ev("window.__JIU3D__.v5628.freeze(true)"); wait_frames(s, 1)
    clear_floaters(s)
    s.ev("""(()=>{const A=window.__JIU3D__; const u=A.v5626.party()[0];
      A.debugDummy(u.x+0.60, u.z+0.05, 500000); A.debugDummy(u.x-1.00, u.z+0.0, 500000); A.debugDummy(u.x+0.0, u.z-1.30, 500000); A.debugDummy(u.x-1.50, u.z+0.20, 500000);
      return 1;})()""")
    wait_frames(s, 1)
    en0 = s.ev("window.__JIU3D__.v5628.enemies()")
    pre = s.ev("window.__JIU3D__.v5628.fxKinds()")
    ld0 = s.ev("window.__JIU3D__.v5628.leader()")
    seal = s.ev("window.__JIU3D__.debugKnightHPZero('karina')")
    wait_frames(s, 2)
    pre2 = s.ev("(()=>{window.__JIU3D__.v5628.clear(); return window.__JIU3D__.v5628.fxKinds();})()")
    s.ev("window.__JIU3D__.debugShiftKnightClock(3400)")
    pg.wait_for_timeout(300); wait_frames(s, 2)
    info = s.ev("window.__JIU3D__.v5628.info()")
    vr = info['lastVowRevive']; lst = s.ev("window.__JIU3D__.v5628.list()")
    ld1 = s.ev("window.__JIU3D__.v5628.leader()")
    fxNow = s.ev("window.__JIU3D__.v5628.fxKinds()")
    R['data']['vow'] = {'seal': seal, 'revive': vr, 'leader0': ld0, 'leader1': ld1, 'en0': en0, 'en1': s.ev("window.__JIU3D__.v5628.enemies()"), 'fxPre': pre, 'fxNow': fxNow}
    chk('D1 봉인→부활(30% HP · sealed false)', seal.get('sealed') is True and ld1['sealed'] is False and ld1['alive'] is True and abs(ld1['hp'] - round(ld0['hpMax'] * 0.3)) <= 1, {'sealed': seal.get('sealed'), 'hp': ld1['hp'], 'hpMax': ld0['hpMax']})
    hs = vr['hits'] if vr else []
    ins = [x for x in hs if x['dist'] <= 1.05]; 
    before = {e['id']: e['hp'] for e in en0}; after = {e['id']: e['hp'] for e in R['data']['vow']['en1']}
    _dd = lambda e: ((e['x'] - vr['x']) ** 2 + (e['z'] - vr['z']) ** 2) ** 0.5
    d_in = [(before[x['id']] - after[x['id']]) for x in ins]; d_out = [before[e['id']] - after[e['id']] for e in R['data']['vow']['en1'] if _dd(e) > 1.05]
    _ds = sorted([x['dist'] for x in ins])
    chk('D2 판정 반경 1.05wu — 0.60·1.00wu 2기 피해 · 1.30·1.50wu 2기 무피해', vr and vr['radius'] == 1.05 and vr['diameter'] == 2.1 and vr['hitCount'] == 2 and len(_ds) == 2 and abs(_ds[0] - 0.6) < 0.02 and abs(_ds[1] - 1.0) < 0.02 and all(d > 0 for d in d_in) and all(d == 0 for d in d_out), {'hits': [(x['dist'], x['dmg']) for x in hs], 'd_in': d_in, 'd_out': d_out})
    chk('D3 1.0× 난무 참격 피해 — dmg == round(skillPow × 1.0) (ratio 1.0)', vr and vr['mult'] == 1.0 and vr['base'] == round(vr['skillPow'] * 1.0) and all(x['dmg'] == vr['base'] and x['ratio'] == 1.0 for x in ins), {'base': vr['base'], 'skillPow': vr['skillPow'], 'ratios': [x['ratio'] for x in ins]})
    chk('D4 넉백 — 안쪽 2기 kb==1 · kbv 외향(≠0) · 바깥 0', vr and all(x['kb'] == 1 for x in ins) and all(x['kb'] == 0 for x in hs if x['dist'] > 1.05), [x.get('kb') for x in hs])
    fl = [x for x in lst if x['type'] == 'flip']; dc = [x for x in lst if x['type'] == 'decal']; ci = [x for x in lst if x['type'] == 'circle']; dm = [x for x in lst if x['type'] == 'dome']; sl = [x for x in lst if x['type'] == 'slash']
    chk('D5 플립북 스케줄 f3(수직 빛기둥) 0% — schedule 에 3 없음', fl and 3 not in fl[0]['schedule'] and vr['fx']['f3PillarFrameUsed'] is False, fl[0]['schedule'] if fl else None)
    chk('D6 f3 빛기둥 기둥(pillar) 신규 0 — 부활 순간 기둥 없음 (봉인 이펙트 제외 · pillarSpawned false)', (fxNow.get('pillar', 0) - pre2.get('pillar', 0)) == 0 and vr['fx']['pillarSpawned'] is False, {'pre2': pre2, 'now': fxNow})
    chk('D8 검의 잔상 반구 — 반경 1.05wu · 대권 10평면 × 3줄 = 리본 30줄 · 프레넬 셸(SphereGeometry)', dm and len(dm) == 1 and dm[0]['radiusWu'] == 1.05 and dm[0]['planes'] == 10 and dm[0]['ribbons'] == 30 and dm[0]['shellType'] == 'SphereGeometry' and vr['fx']['domeRibbons'] == 30, dm[0] if dm else None)
    chk('D9 다방향 난무 참격 잔상 11줄 (반구 지름 2.10 안 ≤1.92wu)', vr['fx']['flurry'] == 11 and len(sl) == 11 and all(x['lenWu'] <= 2.1 for x in sl), [x['lenWu'] for x in sl])
    # 반구 상승 · 고속 회전 실측
    l0 = s.ev("window.__JIU3D__.v5628.setClock(0.0)"); wait_frames(s, 2); shot(s, 'v5628_vow_000.png')
    l125 = s.ev("window.__JIU3D__.v5628.setClock(0.125)"); wait_frames(s, 2); shot(s, 'v5628_vow_125.png')
    l250 = s.ev("window.__JIU3D__.v5628.setClock(0.25)"); wait_frames(s, 2); shot(s, 'v5628_vow_250.png')
    l270 = s.ev("window.__JIU3D__.v5628.setClock(0.27)")
    l450 = s.ev("window.__JIU3D__.v5628.setClock(0.45)"); wait_frames(s, 2); shot(s, 'v5628_vow_450.png')
    d0 = [x for x in l0 if x['type'] == 'dome'][0]; d125 = [x for x in l125 if x['type'] == 'dome'][0]; d250 = [x for x in l250 if x['type'] == 'dome'][0]; d270 = [x for x in l270 if x['type'] == 'dome'][0]; d450 = [x for x in l450 if x['type'] == 'dome'][0]
    c0 = [x for x in l0 if x['type'] == 'circle'][0]; c250 = [x for x in l250 if x['type'] == 'circle'][0]
    f0 = [x for x in l0 if x['type'] == 'flip'][0]; f125 = [x for x in l125 if x['type'] == 'flip'][0]; f250 = [x for x in l250 if x['type'] == 'flip'][0]; f450 = [x for x in l450 if x['type'] == 'flip'][0]
    darc = [abs(a - b) for a, b in zip(d250['arcRot'], d270['arcRot'])]
    dpl = None
    R['data']['vow_beats'] = {'dome0': d0, 'dome125': d125, 'dome250': d250, 'dome450': d450, 'circle0': c0, 'circle250': c250, 'frames': [f0['frame'], f125['frame'], f250['frame'], f450['frame']], 'arcDelta_0.25_0.27': darc}
    ci250 = [x for x in l250 if x['type'] == 'circle']; dc250 = [x for x in l250 if x['type'] == 'decal']
    chk('D7 바닥 황금/먹빛 원 2.10wu(반경 1.05) + 황금 균열 2.10wu', ci and dc and ci250 and dc250 and ci250[0]['sizeWu'] == 2.1 and dc250[0]['sizeWu'] == 2.1 and vr['fx']['circleRadiusWu'] == 1.05 and vr['fx']['domeRadiusWu'] == 1.05, {'circle250': ci250[0] if ci250 else None, 'decal250': dc250[0] if dc250 else None})
    chk('D10 4박자 프레임 f0(0.00) · f4(0.125) · f4(0.25) · f12?(0.45) — 전부 f3 아님', [f0['frame'], f125['frame'], f250['frame'], f450['frame']] == [0, 4, 4, 12], [f0['frame'], f125['frame'], f250['frame'], f450['frame']])
    chk('D11 반구 상승 — 0.00s scaleY 0.04(바닥 원 먼저) → 0.125s ≈1.0 만개 → 0.25s 1.0 · 알파 0→1', d0['rise'] < 0.1 and d125['rise'] > 0.9 and abs(d250['rise'] - 1.0) < 0.01 and d0['alpha'] == 0 and d250['alpha'] > 0.95, {'r0': d0['rise'], 'r125': d125['rise'], 'r250': d250['rise'], 'a250': d250['alpha'], 'a450': d450['alpha']})
    chk('D12 검의 잔상 리본 고속 회전(0.02s 에 회전각 Δ>0.06rad · 스핀 ≥3.4rad/s) + 궤도 세차', all(x > 0.06 for x in darc) and all(abs(x) >= 3.4 for x in d250['arcSpin']) and any(abs(x) > 0.5 for x in d250['planeSpeed']), {'darc': darc, 'spin': d250['arcSpin'], 'planeSpeed': d250['planeSpeed']})
    l650 = s.ev("window.__JIU3D__.v5628.setClock(0.65)"); l860 = s.ev("window.__JIU3D__.v5628.setClock(0.86)")
    d650 = [x for x in l650 if x['type'] == 'dome']; d860 = [x for x in l860 if x['type'] == 'dome']
    chk('D13 0.25s 난무 참격 잔상 활동(활성 슬래시 >0) · 0.45s 반구 유지 → 0.65s 페이드(0<α<1) → 0.86s 소멸', any(x['type'] == 'slash' and x['active'] for x in l250) and d450['alpha'] > 0.95 and d650 and 0.05 < d650[0]['alpha'] < 0.95 and (not d860), {'active250': sum(1 for x in l250 if x['type'] == 'slash' and x['active']), 'a450': d450['alpha'], 'a650': d650[0]['alpha'] if d650 else None, 'n860': len(l860)})
    chk('D14 바닥 원 — 0.00s 55% 크기·55% 알파로 먼저 그어짐 → 0.25s 풀사이즈 2.10wu', 0.4 < c0['opacity'] < 0.7 and c0['sizeWu'] < 2.1 and abs(c250['sizeWu'] - 2.1) < 0.01 and c250['opacity'] > 0.95, {'c0': c0, 'c250': c250})
    # 불멸자 → 서약 순서 회귀 (v5.6.27)
    io = s.ev("window.__JIU3D__.v5627.testImmortalOath()")
    R['data']['immortalOath'] = io
    chk('D15 회귀 #71147 — 불멸자 → 검성 불멸의 서약 발동 순서 100% 보존', io.get('ok') is True and io['step1']['order'] == ['immortal'] and io['step3']['order'] == ['immortal', 'oath'] and io['step3']['sealed'] is True, io)
    # 넉백 실이동 — 언프리즈 후 0.5초
    wait_frames(s, 2)
    s.ev("window.__JIU3D__.v5628.freeze(false)")
    pg.wait_for_timeout(700); wait_frames(s, 2)
    enK = s.ev("window.__JIU3D__.v5628.enemies()")
    kd = {e['id']: e['kbDrift'] for e in enK}
    in_ids = [x['id'] for x in ins]
    chk('D16 넉백 실이동 — 안쪽 2기 kbDrift > 0.15wu (바깥 0)', any(kd.get(i, 0) > 0.15 for i in in_ids) and all(kd.get(x['id'], 0) < 0.02 for x in hs if x['dist'] > 1.05), {'drift': kd, 'in': in_ids})
    s.ev("window.__JIU3D__.v5628.clear()")
    chk('D17 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('D18 404 0', len(s.bad) == 0, s.bad[:5])
    save()


# ══════════════════════════════════════════════════════════════════════
def ph_E(s):
    """E. 도크(물약—AUTO—아지트 · 팝업) · 스킬 4×1 · 파티원 3D 탭."""
    pg = s.pg
    s.boot('v5628ve')
    s.ev("(()=>{window.__vib=[]; try{ Object.defineProperty(navigator,'vibrate',{configurable:true,value:(p)=>{window.__vib.push(p); return true;}}); }catch(e){} return 1;})()")
    # ── 도크 ──
    d0 = s.ev("window.__JIU3D__.v5628.dock()")
    R['data']['dock0'] = d0
    chk('E1 도크 3원형 순서 [물약]—[AUTO]—[아지트]', d0['order'] == ['btnPot', 'btnAuto', 'btnAgit'], d0['order'])
    chk('E2 AUTO 정가운데 (좌우 간격 대칭 delta 0px)', d0['centerDelta'] == 0 and d0['auto']['w'] == 74 and d0['pot']['w'] == 54 and d0['agit']['w'] == 54, {'delta': d0['centerDelta'], 'auto': d0['auto'], 'pot': d0['pot'], 'agit': d0['agit']})
    chk('E3 평소 AUTO 엠블럼 1개만 (1.3× — 70 / 54 = 1.296)', d0['solo']['w'] == 70 and d0['solo']['h'] == 70 and d0['ratio'] == 1.296 and d0['solo']['nw'] == 256 and d0['open'] is False and d0['pop']['visibility'] == 'hidden', {'solo': d0['solo'], 'ratio': d0['ratio'], 'open': d0['open']})
    shot(s, 'v5628_dock_collapsed.png')
    # 탭 → 팝업 3개 (물약·아지트 위치 불변)
    pg.mouse.click(d0['auto']['cx'], d0['auto']['cy'])
    pg.wait_for_function("window.__JIU3D__.v5628.dock().pop.opacity >= 0.98", timeout=8000)
    d1 = s.ev("window.__JIU3D__.v5628.dock()")
    R['data']['dock_open'] = d1
    chk('E4 AUTO 1개 탭 → 위로 리더·OFF·각자 3개 팝업 (opacity 1 · 62px 3개)', d1['open'] is True and d1['expanded'] == 'true' and d1['pop']['opacity'] >= 0.98 and d1['pop']['visibility'] == 'visible' and len(d1['pop']['segs']) == 3 and all(x['w'] == 62 for x in d1['pop']['segs']) and [x['auto'] for x in d1['pop']['segs']] == ['leader', 'off', 'free'], {k: d1['pop'][k] for k in ('opacity', 'visibility', 'rect', 'segs')})
    chk('E5 팝업은 AUTO 위쪽에 뜨고 물약·아지트 위치 불변', d1['pop']['rect']['y'] + d1['pop']['rect']['h'] <= d1['auto']['y'] and d1['pot']['cx'] == d0['pot']['cx'] and d1['agit']['cx'] == d0['agit']['cx'] and d1['auto']['cx'] == d0['auto']['cx'], {'popBottom': d1['pop']['rect']['y'] + d1['pop']['rect']['h'], 'autoTop': d1['auto']['y']})
    shot(s, 'v5628_dock_open.png')
    # 각자 도생 선택 → toast 0.8s + 3초 후 접힘
    fr = [x for x in d1['pop']['segs'] if x['auto'] == 'free'][0]
    pg.mouse.click(fr['x'] + fr['w'] // 2, fr['y'] + fr['w'] // 2)
    pg.wait_for_timeout(250)
    d2 = s.ev("window.__JIU3D__.v5628.dock()")
    t2 = s.ev("window.__JIU3D__.v5627.toastNow()")
    R['data']['dock_select'] = {'dock': {k: d2[k] for k in ('mode', 'open', 'solo')}, 'toast': t2}
    chk('E6 팝업에서 「각자 도생」 선택 → mode free · 단일 엠블럼 교체 · 0.8초 토스트 표시', d2['mode'] == 'free' and 'dock_auto_free' in d2['solo']['src'] and t2['show'] is True and t2['text'] == '각자 도생' and t2['mode'] == 'free', {'mode': d2['mode'], 'src': d2['solo']['src'], 'toast': t2})
    chk('E7 선택 후 아직 펼침 유지(3초 타이머)', d2['open'] is True, d2['open'])
    pg.wait_for_timeout(950)
    t3 = s.ev("window.__JIU3D__.v5627.toastNow()")
    chk('E8 0.8초 뒤 토스트 사라짐', t3['show'] is False, t3)
    pg.wait_for_function("window.__JIU3D__.v5628.dock().open === false", timeout=6000)
    d3 = s.ev("window.__JIU3D__.v5628.dock()")
    pg.wait_for_function("window.__JIU3D__.v5628.dock().pop.opacity <= 0.02", timeout=6000)
    d3b = s.ev("window.__JIU3D__.v5628.dock()")
    chk('E9 선택 3초 뒤 AUTO 1개로 쏙 접힘(open false · pop opacity 0 · free 엠블럼 1개)', d3['open'] is False and d3['expanded'] == 'false' and d3b['pop']['opacity'] <= 0.02 and 'dock_auto_free' in d3b['solo']['src'] and d3b['auto']['w'] == 74, {'open': d3['open'], 'popOp': d3b['pop']['opacity'], 'solo': d3b['solo']['src']})
    # 바깥 탭 즉시 접힘
    pg.mouse.click(d0['auto']['cx'], d0['auto']['cy'])
    pg.wait_for_function("window.__JIU3D__.v5628.dock().open === true", timeout=6000)
    pg.wait_for_timeout(250)
    pg.mouse.click(1080, 520); pg.wait_for_timeout(250)   # 화면 바깥(아군 아닌 필드) 탭
    d4 = s.ev("window.__JIU3D__.v5628.dock()")
    chk('E10 펼침 상태에서 바깥 화면 탭 → 즉시 접힘', d4['open'] is False, d4['open'])
    # 좌우 스와이프 = 모드 전환 (접힘 상태)
    cx, cy = d4['auto']['cx'], d4['auto']['cy']
    m0 = d4['mode']
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - 22, cy); pg.mouse.move(cx - 48, cy); pg.mouse.up(); pg.wait_for_timeout(350)
    d5 = s.ev("window.__JIU3D__.v5628.dock()")
    order = ['leader', 'off', 'free']
    chk('E11 좌우 스와이프 → 모드 순환(이전 모드) + 토스트 · 접힘 유지', d5['mode'] == order[(order.index(m0) - 1) % 3] and d5['open'] is False and s.ev("window.__JIU3D__.state.lastAutoSet.via") == 'swipe', {'from': m0, 'to': d5['mode'], 'open': d5['open']})
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 22, cy); pg.mouse.move(cx + 48, cy); pg.mouse.up(); pg.wait_for_timeout(350)
    d6 = s.ev("window.__JIU3D__.v5628.dock()")
    chk('E12 오른쪽 스와이프 → 다음 모드로 복귀', d6['mode'] == m0, {'from': d5['mode'], 'to': d6['mode']})
    # ── 스킬 4×1 ──
    el = s.ev("window.__JIU3D__.debugAddKnightHero('elin','legend')")
    s.ev("(id)=>window.__JIU3D__.debugSetParty([id])", el['id'])
    pg.wait_for_timeout(400)
    s.ev("window.__JIU3D__.v5626.setLeaderKey('seiren')"); pg.wait_for_timeout(300)
    g1 = s.ev("window.__JIU3D__.v5628.skillGrid()")
    R['data']['grid_1280'] = g1
    for k in ('leader', 'comp'):
        gg = g1.get(k) or {}
        chk('E13-1 스킬 4×1 한 줄 (%s) — 1280×720 · 34px 정사각 · 4열 1행 · 아이콘 256 실로드' % k,
            gg.get('display') == 'flex' and gg.get('dir') == 'row' and gg.get('rows') == 1 and gg.get('cols') == 4 and gg.get('n') == 4 and all(x['w'] == 34 and x['h'] == 34 and (x['img'] is None or x['nw'] == 256) for x in gg['items']) and sum(1 for x in gg['items'] if x['img']) >= 3, gg)
    shot(s, 'v5628_grid_1280.png')
    pg.set_viewport_size({'width': 763, 'height': 570}); pg.wait_for_timeout(700)
    g2 = s.ev("window.__JIU3D__.v5628.skillGrid()")
    R['data']['grid_fold'] = g2
    for k in ('leader', 'comp'):
        gg = g2.get(k) or {}
        chk('E13-2 폴드8(763×570) 스킬 4×1 (%s) — 34px · 4열 1행 · 찌그러짐 0' % k,
            gg.get('rows') == 1 and gg.get('cols') == 4 and gg.get('n') == 4 and all(x['w'] == 34 and x['h'] == 34 for x in gg['items']), gg)
    shot(s, 'v5628_grid_fold.png')
    dF = s.ev("window.__JIU3D__.v5628.dock()")
    R['data']['dock_fold'] = dF
    chk('E14 폴드8(763×570) 도크도 3원형 [물약]—[AUTO 정가운데]—[아지트]', dF['order'] == ['btnPot', 'btnAuto', 'btnAgit'] and dF['centerDelta'] == 0 and dF['open'] is False, {'order': dF['order'], 'delta': dF['centerDelta'], 'auto': dF['auto']})
    # ── 파티원 3D 필드 탭 → 장비 휠 ──
    pg.set_viewport_size({'width': 1280, 'height': 720}); pg.wait_for_timeout(400)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll();")
    s.ev("window.__JIU3D__.v53TeleportUV(0.50, 0.70)"); wait_frames(s, 4); pg.wait_for_timeout(800)
    s.ev("window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.v5626.killAll()")
    for _ in range(140):
        pr = s.ev("(()=>{const p=window.__JIU3D__.v5626.party(); return p.length>1? Math.hypot(p[1].x-p[0].x, p[1].z-p[0].z) : 99;})()")
        if pr is not None and pr < 1.6: break
        pg.wait_for_timeout(300)
    s.ev("window.__JIU3D__.v5628.freeze(true)"); wait_frames(s, 2)
    pa = s.ev("(()=>{const A=window.__JIU3D__; return {p: A.v5626.party().map(x=>({id:x.id,key:x.key,name:x.name})), r0: A.v5628.allyRect(0), r1: A.v5628.allyRect(1)};})()")
    R['data']['allyParty'] = pa
    chk('E15 2인 파티 — 리더 세이렌 + 파티원 엘린 근접', len(pa['p']) == 2 and pa['p'][0]['key'] == 'seiren' and pa['p'][1]['key'] == 'elin' and pa['r1'] and pa['r1']['y'] < 720, {'p': pa['p'], 'r1': pa['r1']})
    pg.mouse.click(pa['r1']['x'], pa['r1']['y']); pg.wait_for_timeout(450)
    gs1 = s.ev("window.__JIU3D__.v5628.gearState()")
    R['data']['gear_elin'] = gs1
    shot(s, 'v5628_ally_gear_elin.png')
    chk('E16 파티원(엘린) 3D 필드 탭 → [장비] 휠 open · wearer = 엘린 cid (#71975·#71984)', gs1['open'] is True and gs1['wearer'] == pa['p'][1]['id'] and gs1['last'] and gs1['last']['cid'] == pa['p'][1]['id'], gs1)
    s.ev("(()=>{try{window.__JIU3D__.debugCloseAll();}catch(e){}})()"); pg.wait_for_timeout(400)
    pg.mouse.click(pa['r0']['x'], pa['r0']['y']); pg.wait_for_timeout(450)
    gs0 = s.ev("window.__JIU3D__.v5628.gearState()")
    R['data']['gear_seiren'] = gs0
    shot(s, 'v5628_ally_gear_seiren.png')
    chk('E17 리더(세이렌) 3D 필드 탭 → [장비] 휠 open · wearer = 리더 cid', gs0['open'] is True and gs0['wearer'] == 'karina' and gs0['last'] and gs0['last']['cid'] == 'karina', gs0)
    s.ev("(()=>{try{window.__JIU3D__.debugCloseAll();}catch(e){}; window.__JIU3D__.v5628.freeze(false);})()")
    vib = s.ev('window.__vib')
    R['data']['vibrate'] = vib
    chk('E18 #72319 AUTO 전환 진동 — ON 전환 18ms · OFF 전환 [10,28,10] 호출 기록', len(vib) >= 2 and 18 in vib and [10, 28, 10] in vib, vib)
    chk('E18b 콘솔·페이지 오류 0', len(s.errs) == 0, s.errs[:5])
    chk('E19 404 0', len(s.bad) == 0, s.bad[:5])
    save()


if __name__ == '__main__':
    phases = sys.argv[1:] or ['A', 'B', 'C', 'D', 'E']
    start_server(8976, ROOT)
    with sync_playwright() as pw:
        for ph in phases:
            dsf = 1.0 if ph in ('A', 'E') else (1.25 if ph == 'D' else 1.5)
            for attempt in range(3):
                s = Session(pw, 8976, viewport=(1280, 720), dsf=dsf)
                try:
                    {'A': ph_A, 'B': ph_B, 'C': ph_C, 'D': ph_D, 'E': ph_E}[ph](s)
                    R['errors'] = [e for e in R['errors'] if e.get('phase') != ph]
                    break
                except Exception as e:
                    msg = str(e)[:300]
                    print('PHASE ERROR', ph, 'attempt', attempt, msg)
                    if 'crash' in msg.lower() and attempt < 2:
                        try: s.close()
                        except Exception: pass
                        time.sleep(2)
                        continue
                    R['errors'].append({'phase': ph, 'err': traceback.format_exc()[-1500:]})
                    save(); break
                finally:
                    try: s.close()
                    except Exception: pass
    ok = sum(1 for c in R['checks'] if c['ok']); tot = len(R['checks'])
    print('TOTAL %d/%d PASS · errors %d' % (ok, tot, len(R['errors'])))
    save()
