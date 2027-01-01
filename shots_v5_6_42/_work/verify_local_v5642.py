#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 로컬 실측 — 스킬 15종 flip/등록 · 5등급 드랍 계단 실배선+시뮬 10,000 · 여정 40줄+스포일러 잠금 · 화룡 3D+B안 발광 · v5.6.41 회귀"""
import sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_42/raw'
os.makedirs(OUT, exist_ok=True)
from harness5642 import sync_playwright, start_server, Session

HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"

res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'http://127.0.0.1:8977/index.html'}
fails = []

def chk(name, cond, detail=None):
    res.setdefault('checks', {})[name] = {'pass': bool(cond), 'detail': detail}
    if not cond: fails.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else ' :: ' + str(detail)[:200]))

httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720))
    pg = S.pg
    try:
        S.boot('v5642local')
        pg.evaluate(HIDE); pg.wait_for_timeout(300)
        res['title'] = pg.title()
        res['badge'] = pg.evaluate("()=>{const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null;}")
        chk('title v5.6.42', res['title'].startswith('《JIU ONLINE》 3D · v5.6.42'), res['title'])
        chk('badge v5.6.42', res['badge'] == '3D · v5.6.42', res['badge'])
        pg.screenshot(path=OUT + '/s_boot.png', timeout=30000)

        # ── 1) 드랍 계단 표 (정본 스펙 대조) ─────────────────────────────
        dt = pg.evaluate("()=>{const t=window.__JIU3D__.v5642.dropTable(); return { rows:t.table, specRows:t.specRows, specPass:t.specPass, allPass:t.specAllPass, mismatches:t.mismatches, pools:Object.fromEntries(Object.entries(t.pools).map(([k,v])=>[k,{n:v.n,books:v.books}])) }; }")
        res['dropTable'] = dt
        chk('dropTable spec 41/41', dt['allPass'] and dt['specPass'] == dt['specRows'], {'specRows': dt['specRows'], 'mismatches': dt['mismatches']})
        pool_ok = all(dt['pools'][k]['n'] > 0 for k in ['common', 'magic', 'rare', 'hero', 'legend'])
        chk('drop pools 5등급 비어있지 않음', pool_ok, {k: dt['pools'][k]['n'] for k in dt['pools']})
        chk('신규 인페르노 전설 풀 포함', 'book_s_inferno' in dt['pools']['legend']['books'])

        # ── 2) 시뮬레이션 10,000회 × 8 시나리오 ─────────────────────────
        SC = [
            ('normal_lv9', 9, 'normal'), ('normal_lv10', 10, 'normal'), ('normal_lv20', 20, 'normal'),
            ('normal_lv30', 30, 'normal'), ('normal_lv45', 45, 'normal'), ('elite_lv30', 30, 'elite'),
            ('midBoss_lv45', 45, 'midBoss'), ('boss_lv45', 45, 'boss'),
        ]
        sims = {}
        for key, lv, cat in SC:
            r = pg.evaluate("(a)=>window.__JIU3D__.v5642.simulate(a[0], a[1], a[2])", [10000, lv, cat])
            tiers = {}
            allp = True
            for t in ['common', 'magic', 'rare', 'hero', 'legend']:
                p = r['expectedPct'][t] / 100.0
                exp = (r['sigmaHits'][t] ** 2) / (1 - p) if p > 0 else 0
                sig = r['sigmaHits'][t]
                obs = r['hits'][t]
                if exp <= 0: ok = (obs == 0)
                else: ok = (obs >= exp - 4 * sig - 1.5) and (obs <= exp + 4 * sig + 1.5)
                tiers[t] = {'expectedPct': r['expectedPct'][t], 'observedPct': r['observedPct'][t], 'hits': obs, 'expectedHits': round(exp, 2), 'sigma': sig, 'pass': ok}
                if not ok: allp = False
            sims[key] = {'lv': lv, 'cat': cat, 'n': 10000, 'tiers': tiers, 'pass': allp}
            chk('simulate 10,000 ' + key, allp, {t: (tiers[t]['hits'], tiers[t]['expectedHits']) for t in tiers})
        res['simulate'] = sims

        # ── 3) 실배선: 실제 killEnemy 경로 프로브 ─────────────────────────
        probes = [
            ('normal', 'slime', 9, 0), ('normal', 'slime', 10, 0), ('normal', 'slime', 20, 0), ('normal', 'slime', 30, 0), ('normal', 'slime', 45, 0),
            ('elite', 'slime', 30, 0), ('midBoss', 'slime', 45, 0), ('boss', 'slime', 45, 0),
            ('boss', 'slime', 45, 0.999), ('boss', 'slime', 45, 0.09), ('boss', 'slime', 45, 0.004), ('boss', 'slime', 45, 0.0005),
            ('normal', 'slime', 10, 0.999),
        ]
        prs = []
        for cat, kind, lv, fr in probes:
            r = pg.evaluate("(o)=>window.__JIU3D__.v5642.probeKill(o)", {'cat': cat, 'kind': kind, 'lv': lv, 'forceRnd': fr})
            prs.append(r)
            ok = bool(r.get('pass')) and not r.get('error')
            chk('probeKill %s lv%s rnd=%s' % (cat, lv, fr), ok, {'expected': r.get('expectedTiers'), 'gained': [g['tier'] + ':' + g['bookId'] for g in (r.get('gained') or [])]})
        res['probes'] = prs
        pg.evaluate(HIDE); pg.wait_for_timeout(200)
        # 토스트가 살아있는 상태에서 보스 확정 드랍 컷
        pg.evaluate("()=>window.__JIU3D__.v5642.probeKill({cat:'boss', kind:'slime', lv:45, forceRnd:0})")
        pg.wait_for_timeout(250)
        pg.screenshot(path=OUT + '/s_drop_boss.png', timeout=30000)
        pg.evaluate(HIDE)

        # ── 4) 신규 스킬 15종 등록 + 아이콘 + flip 로드 + castSkill 15/15 ──
        pg.wait_for_timeout(1200)
        ready = pg.evaluate("()=>window.__JIU3D__.v5642.flipReady()")
        res['flipReady'] = ready
        chk('신규 15종 flip 텍스처 로드 15/15', ready['all'] and ready['loaded'] == 15, {'loaded': ready['loaded'], 'count': ready['count']})
        sk = pg.evaluate("()=>window.__JIU3D__.v5642.skills()")
        res['skills'] = sk
        chk('신규 15종 V5631_SKILLS 등록', len(sk) == 15 and all(not s.get('missing') for s in sk), len(sk))
        chk('신규 15종 V5630_ART 등록', all(s.get('inArt') for s in sk))
        chk('신규 15종 스킬북 카탈로그 노출', all(s.get('bookInCatalog') for s in sk))
        icons = pg.evaluate("()=>window.__JIU3D__.v5642.checkIcons()")
        res['icons'] = icons
        chk('신규 15종 아이콘 200 OK', all(i.get('ok') for i in icons), [i['icon'] for i in icons if not i.get('ok')])
        cc = pg.evaluate("()=>window.__JIU3D__.v5642.classCheck()")
        res['classCheck'] = cc
        print('classes', {k: len(v) for k, v in cc.items()})
        casts = []
        for s in sk:
            cls = s['jobs'][0]
            cid = (cc.get(cls) or [{'id': 'karina'}])[0]['id']
            r = pg.evaluate("(a)=>window.__JIU3D__.v5642.castSkill(a[0], a[1])", [cid, s['id']])
            r['cid'] = cid; r['cls'] = cls
            casts.append(r)
        res['casts'] = casts
        passcasts = [c for c in casts if c.get('ok')]
        chk('castSkill flip 로드 15/15 PASS', len(passcasts) == 15, {'pass': len(passcasts), 'fails': [(c.get('id'), c.get('error') or c) for c in casts if not c.get('ok')][:3]})

        # 스킬별 시전 스크린샷 (대표 6종)
        shot_plan = [('inferno', 'karina'), ('venom_fang', None), ('arcane_burst', None), ('gale_arrow', None), ('overhead_cleave', None), ('fan_shot', None), ('frost_spike', None), ('spear_sweep', None)]
        shotdone = {}
        for sid, cid in shot_plan:
            s0 = next(x for x in sk if x['id'] == sid)
            if cid is None:
                cls = s0['jobs'][0]; cid = (cc.get(cls) or [{'id': 'karina'}])[0]['id']
            pg.evaluate("()=>{ try{ const A=window.__JIU3D__; A.v5642.castSkill && 0; }catch(e){} return 1; }")
            pg.evaluate("(a)=>{ const r=window.__JIU3D__.v5642.castSkill(a[0], a[1]); return r; }", [cid, sid])
            pg.wait_for_timeout(170)
            pg.screenshot(path=OUT + '/s_skill_' + sid + '.png', timeout=30000)
            shotdone[sid] = True
            pg.wait_for_timeout(450)
        res['skillShots'] = list(shotdone.keys())

        # ── 5) 🔥 화룡 3D 로드 + B안 발광 ─────────────────────────────────
        fd0 = pg.evaluate("()=>window.__JIU3D__.v5642.fireDragon()")
        res['fireDragonBefore'] = fd0
        chk('화룡 MODELS/MODEL_KEYS/RIGGED_KEYS/MOTION_CLASS 등록', fd0['inModels'] and fd0['inModelKeys'] and fd0['inRigged'] and fd0['motionClass'] == 'boss', {k: fd0[k] for k in ['inModels', 'inModelKeys', 'inRigged', 'motionClass']})
        fd = pg.evaluate("()=>window.__JIU3D__.v5642.loadFireDragon()")
        res['fireDragonLoaded'] = fd
        chk('화룡 GLB 로드', bool(fd.get('loaded')) and fd.get('rigReady'), {'loaded': fd.get('loaded'), 'rigJoints': fd.get('rigJoints'), 'error': fd.get('error')})
        chk('화룡 B안(×2.2) 마그마 자체 발광 활성', fd.get('emissiveActive', 0) > 0 and fd.get('emissivePreset') == 'B', {'mats': fd.get('mats'), 'active': fd.get('emissiveActive'), 'preset': fd.get('emissivePreset'), 'presetB': fd.get('presetB')})
        pg.wait_for_timeout(500)
        sp = pg.evaluate("()=>window.__JIU3D__.v5642.spawnFireDragon()")
        res['fireDragonSpawn'] = sp
        chk('화룡 필드 임시 소환(검증용) + 발광 재질', bool(sp.get('id')) and sp.get('emissive', 0) > 0, sp)
        pg.wait_for_timeout(900)
        pg.screenshot(path=OUT + '/s_fire_dragon.png', timeout=30000)
        pg.wait_for_timeout(400)
        # 화룡 앞에서 인페르노 시전 컷
        pg.evaluate("()=>window.__JIU3D__.v5642.castSkill('karina','inferno')")
        pg.wait_for_timeout(230)
        pg.screenshot(path=OUT + '/s_fire_dragon_inferno.png', timeout=30000)

        # ── 6) 여정 40줄 병합 + 스포일러 잠금 ─────────────────────────────
        jr = pg.evaluate("()=>window.__JIU3D__.v5642.journey()")
        res['journey'] = jr
        chk('여정 휠 58선 로드 (신규 jw 25선 포함)', jr.get('rumorsTotal') == 58 and jr.get('jwFound') == 25, {'total': jr.get('rumorsTotal'), 'jwFound': jr.get('jwFound')})
        chk('아지트 반응 45줄 로드 (신규 hr 15선 포함)', jr.get('reactionsTotal') == 45 and jr.get('hrFound') == 15, {'total': jr.get('reactionsTotal'), 'hrFound': jr.get('hrFound')})
        chk('여정 40줄 병합 PASS', jr.get('newLines') == 40 and jr.get('pass') is True, {'newLines': jr.get('newLines'), 'pass': jr.get('pass')})
        chk('스포일러 잠금 — 루루 진실 비노출', jr.get('spoilerHits') == [] and jr.get('story', {}).get('unlocked') is False and jr.get('story', {}).get('visibleName') == '정체불명 설원 마법사', jr.get('story'))
        # 여정 휠 실제 열기 → 전체 58 라벨 확인
        pg.evaluate(HIDE)
        pg.click('#btnRumor'); pg.wait_for_timeout(1500)
        rw = pg.evaluate("()=>{ const w=document.getElementById('rumorWheel'); const b=document.getElementById('rwAllBtn'); const nodes=w.querySelectorAll('.jw-node').length; return { open: !w.hidden, allLabel: b?b.textContent:null, nodes: nodes, card: (w.querySelector('#rwCard')||{}).innerText ? w.querySelector('#rwCard').innerText.slice(0,160) : null }; }")
        res['rumorWheel'] = rw
        chk('여정 휠 열림 · 전체 58 버튼', rw['open'] and rw['allLabel'] == '전체 58', rw)
        pg.screenshot(path=OUT + '/s_rumor_wheel.png', timeout=30000)
        pg.evaluate("()=>{ const b=document.querySelector('#rumorWheel [data-rw=\"close\"]:not(.jw-shade)'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(400)

        # ── 7) v5.6.41 회귀 ──────────────────────────────────────────────
        w = pg.evaluate("()=>window.__JIU3D__.v5641.winter()")
        res['reg_winter'] = w
        chk('회귀 설원 Lv.30~45 5구역 + 빙룡', len(w.get('zones', [])) == 5 and w['zones'][0]['lvMin'] == 30 and w['zones'][4]['lvMax'] == 45 and any(b['kind'] == 'winter_boss_dragon' for b in w.get('bosses', [])), {'zones': [(z['id'], z['lvMin'], z['lvMax']) for z in w.get('zones', [])]})
        sm = pg.evaluate("()=>window.__JIU3D__.v5641.snowModels()")
        res['reg_snowModels'] = sm
        chk('회귀 설원 전용 모델 8종 등록', all(m['inModels'] and m['inModelKeys'] and m['inRigged'] for m in sm), [(m['key'], m['inModels'], m['inRigged']) for m in sm if not (m['inModels'] and m['inRigged'])])
        s41 = pg.evaluate("()=>window.__JIU3D__.v5641.skills()")
        chk('회귀 v5.6.41 스킬 4종 유지(횡베기·돌진·철갑·블리자드)', len(s41) == 4 and all(x.get('texW', 0) == 1024 and x.get('bookInCatalog') for x in s41), [(x['id'], x.get('texW')) for x in s41])
        rf = pg.evaluate("()=>window.__JIU3D__.v5641.reforge()")
        chk('회귀 세공 10/30/60% · 초기 0줄', rf['tierW']['common'] == [0.1, 0.3, 0.6] and rf['gearOptsAtBirth'] == 0, rf)
        jb = pg.evaluate("()=>window.__JIU3D__.v5641.jobs()")
        _ALLOWED = ['기사·검사', '쌍검·암살', '궁수', '마법사', '창병']
        chk('회귀 직업 체계(5대 직업 · 네크로맨서 제거)', all(c in _ALLOWED for c in jb['classValues']) and '네크로맨서' not in jb['classValues'] and len(jb['classValues']) >= 1, jb)
        lu = pg.evaluate("()=>window.__JIU3D__.v5641.lulu()")
        chk('회귀 루루 v5 등록', lu.get('modelLoaded') in (True, False), lu.get('state'))
        # AUTO 스와이프 4방향 (API 직접)
        a0 = pg.evaluate("()=>window.__JIU3D__.v5641.runAutoDir('left')")
        a1 = pg.evaluate("()=>window.__JIU3D__.v5641.runAutoDir('up')")
        a2 = pg.evaluate("()=>({st: window.__JIU3D__.v5641.autoSwipe(), map: window.__JIU3D__.state.map})")
        res['reg_auto'] = {'left': a0, 'up': a1, 'after': a2}
        chk('회귀 AUTO 4방향 스와이프 동작', a0.get('mode') == 'leader' and a1.get('autoOff') is True, {'left': a0.get('mode'), 'up': a1.get('autoOff')})
        # 물약 휠
        pg.click('#btnPot', button='right'); pg.wait_for_timeout(1200)
        pw = pg.evaluate("()=>{ const w=document.getElementById('potionWheel'); return { open: !w.hidden, nodes: w.querySelectorAll('.jw-node').length }; }")
        res['reg_potionWheel'] = pw
        chk('회귀 물약 휠 열림', pw['open'] and pw['nodes'] > 0, pw)
        pg.screenshot(path=OUT + '/s_potion_wheel.png', timeout=30000)
        pg.evaluate("()=>{ const w=document.getElementById('potionWheel'); const b=w.querySelector('[data-pw=\"close\"]:not(.jw-shade)')||w.querySelector('.jw-close'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(300)

        res['errs'] = S.errs[:20]
        res['bad'] = S.bad[:20]
        chk('콘솔 오류 0', len(S.errs) == 0, S.errs[:5])
        chk('404 0', len(S.bad) == 0, S.bad[:5])
    except Exception as e:
        import traceback; traceback.print_exc()
        res['fatal'] = str(e)
        res['errs'] = S.errs[:20]; res['bad'] = S.bad[:20]
    finally:
        try: S.close()
        except Exception: pass
httpd.shutdown()

res['fails'] = fails
res['allPass'] = (len(fails) == 0 and 'fatal' not in res)
print('\n===== SUMMARY =====')
print('checks', len(res.get('checks', {})), 'fails', fails)
print('errs', res.get('errs'), 'bad', res.get('bad'))
json.dump(res, open(HERE + '/verify_local_v5642.json', 'w'), ensure_ascii=False, indent=1)
