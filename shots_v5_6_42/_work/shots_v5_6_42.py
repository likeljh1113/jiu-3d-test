#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 보드용 실측 스크린샷 — 스킬 15종 플립북 시전 컷 · 화룡+B안 발광 · 보스 확정 드랍 토스트 · 여정 휠"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_42/raw'
from harness5642 import sync_playwright, start_server, Session
HIDE = "()=>{ try { const A=window.__JIU3D__; if(A.state.bannerQ) A.state.bannerQ.length=0; const b=document.getElementById('banner'); if(b) b.classList.remove('show'); } catch(e){} return 1; }"

res = {}
httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    try:
        S.boot('shots5642')
        pg.evaluate(HIDE); pg.wait_for_timeout(400)
        pg.screenshot(path=OUT + '/s_boot.png', timeout=30000)
        # 부두 초원 평지로 리더 이동 (스킬 연출 컷 배경)
        moved = pg.evaluate("()=>{ try { window.__JIU3D__.v5630.warp(-16, 132); return true; } catch(e){ return String(e); } }")
        res['warped'] = moved
        pg.wait_for_timeout(900)
        cc = pg.evaluate("()=>window.__JIU3D__.v5642.classCheck()")
        skills = pg.evaluate("()=>window.__JIU3D__.v5642.skills()")
        plan = ['reverse_slash', 'venom_fang', 'backstep_ambush', 'rapid_shot', 'fire_arrow', 'gale_arrow', 'arcane_bolt', 'frost_spike', 'arcane_burst', 'overhead_cleave', 'cross_scratch', 'fan_shot', 'arcane_pulse', 'spear_sweep', 'inferno']
        shotok = []
        for sid in plan:
            s0 = next(x for x in skills if x['id'] == sid)
            cls = s0['jobs'][0]
            cid = (cc.get(cls) or [{'id': 'karina'}])[0]['id']
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.clearFx(); }catch(e){} return 1; }")
            pg.evaluate(HIDE)
            pg.evaluate("(k)=>{ try{ window.__JIU3D__.v5642.probeSpawn(k); }catch(e){} return 1; }", 'slime')
            pg.wait_for_timeout(140)
            r = pg.evaluate("(a)=>window.__JIU3D__.v5642.castSkill(a[0], a[1])", [cid, sid])
            # flip 이 목표 시점(0.30s · 인페르노 0.42s)에 도달하면 즉시 캡처 (프리즈 없이 실시간 렌더 그대로)
            got = False
            try:
                pg.wait_for_function("(t)=>window.__JIU3D__.v5630.fx().some(f=>f.type==='flip' && f.t>=t)", arg=(0.42 if sid == 'inferno' else 0.28), timeout=4000)
                got = True
            except Exception:
                got = False
            pg.screenshot(path=OUT + '/s_skill_' + sid + '.png', timeout=30000)
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.clearFx(); }catch(e){} return 1; }")
            shotok.append({'id': sid, 'ok': bool(r.get('ok')), 'flip': r.get('flipId'), 'fxSeen': got, 'err': r.get('error')})
            pg.wait_for_timeout(120)
        res['skillShots'] = shotok
        # 화룡 로드 + 임시 소환 + B안 발광 컷
        fd = pg.evaluate("()=>window.__JIU3D__.v5642.loadFireDragon()")
        res['fireDragon'] = {k: fd.get(k) for k in ['loaded', 'mats', 'emissiveActive', 'emissivePreset', 'rigJoints', 'error']}
        pg.wait_for_timeout(400)
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugClearAllEnemies(); }catch(e){} return 1; }")
        sp2 = pg.evaluate("()=>window.__JIU3D__.v5642.spawnFireDragon()")
        res['dragonSpawn'] = sp2
        pg.wait_for_timeout(1100)
        pg.screenshot(path=OUT + '/s_dragon.png', timeout=30000)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.clearFx(); }catch(e){} return 1; }")
        r = pg.evaluate("()=>window.__JIU3D__.v5642.castSkill('karina','inferno')")
        res['infernoOnDragon'] = {'ok': r.get('ok')}
        pg.wait_for_timeout(70)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.freeze(true); window.__JIU3D__.v5630.setClock(0.417); }catch(e){} return 1; }")
        pg.wait_for_timeout(180)
        pg.screenshot(path=OUT + '/s_dragon_inferno.png', timeout=30000)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.freeze(false); }catch(e){} return 1; }")
        pg.wait_for_timeout(600)
        # 보스 확정 드랍 토스트 컷 (실제 killEnemy 경로 · forceRnd 0)
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugClearAllEnemies(); }catch(e){} return 1; }")
        pr = pg.evaluate("()=>window.__JIU3D__.v5642.probeKill({cat:'boss', kind:'slime', lv:45, forceRnd:0})")
        res['bossDrop'] = {'pass': pr.get('pass'), 'gained': [g['tier'] + ':' + g['bookId'] for g in (pr.get('gained') or [])]}
        pg.wait_for_timeout(260)
        pg.screenshot(path=OUT + '/s_drop_boss.png', timeout=30000)
        pg.evaluate(HIDE)
        pg.wait_for_timeout(300)
        # 여정 휠
        pg.click('#btnRumor'); pg.wait_for_timeout(1500)
        pg.screenshot(path=OUT + '/s_rumor_wheel.png', timeout=30000)
        res['errs'] = S.errs[:10]; res['bad'] = S.bad[:10]
    except Exception as e:
        import traceback; traceback.print_exc(); res['fatal'] = str(e); res['errs'] = S.errs[:10]; res['bad'] = S.bad[:10]
    finally:
        try: S.close()
        except Exception: pass
httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:2500])
json.dump(res, open(HERE + '/shots_v5_6_42.json', 'w'), ensure_ascii=False, indent=1)
