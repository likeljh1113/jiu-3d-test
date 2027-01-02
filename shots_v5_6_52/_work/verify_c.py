#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 verify C — 스티어링 #91278·#91280 «싸우면서 가기» 완치 · #91263·#91313·#91318·#91336·#91339 정령 크기 40cm·딜 절반 하향"""
import os, sys, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright

W = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work'
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
P = res['checks']
def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:340]))

srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5652c')
        info = s.ev("window.__JIU3D__.v5652.info()")
        sb = info.get('spiritBalance') or {}
        mm = sb.get('models') or {}
        chk('정령 3D 크기 40cm/base 0.250 ×5속성 (이전 125cm/0.781)', len(mm) == 5 and all(v.get('cm') == 40 and abs(v.get('base') - 0.25) < 1e-6 for v in mm.values()) and sb.get('elBaseScale') == 0.9, {'models': mm, 'elBaseScale': sb.get('elBaseScale')})
        chk('정령 딜 계수 — 화염 0.90/3s · 번개 0.25/1.8s · 감전 0.06 · 서리 0.18×2 · 신성 공격 0.25', sb.get('fire') == {'coef': 0.9, 'cdS': 3, 'perSec': 0.3} and sb.get('lightning', {}).get('coef') == 0.25 and sb.get('lightning', {}).get('cdS') == 1.8 and sb.get('lightning', {}).get('shockCoef') == 0.06 and sb.get('frost', {}).get('coef') == 0.18 and sb.get('frost', {}).get('cdS') == 3 and sb.get('holy', {}).get('atkCoef') == 0.25, sb)

        # ── 싸우면서 가기: 실제 여정 휠 버튼 클릭 ──
        s.ev("""(async()=>{ const A=window.__JIU3D__; A.setAuto(false); A.debugSpawnerOff(true); A.debugNoSpawn(true); if(A.clearEnemies) A.clearEnemies(); A.debugSetLevel(12);
           A.v5638.openRumor(); await new Promise(r=>setTimeout(r,900)); const b=document.getElementById('rwAllBtn'); if(b) b.click(); await new Promise(r=>setTimeout(r,400)); A.v5638.goRumor(1); await new Promise(r=>setTimeout(r,300)); return 1; })()""")
        card = s.ev("(()=>{ const c=document.getElementById('rwCard'); const b=c?c.querySelector('[data-rw=\"go\"][data-mode=\"fight\"]'):null; return {title: c?c.textContent.slice(0,60):null, hasBtn: !!b}; })()")
        s.pg.click('#rwCard [data-rw="go"][data-mode="fight"]')
        s.pg.wait_for_timeout(300)
        f0 = s.ev("window.__JIU3D__.v5652.fightProbe()")
        chk('여정 휠 [⚔ 싸우면서 가기] 클릭 → state.v5625Travel.mode === fight 유지 (rush 덮어쓰기 0)', card.get('hasBtn') and f0.get('travel') and f0['travel']['active'] is True and f0['travel']['mode'] == 'fight' and f0['travel']['zoneId'] == 'sanctuary' and (f0.get('lastWheelTravel') or {}).get('mode') == 'fight', {'card': card, 'travel': f0.get('travel'), 'wheel': f0.get('lastWheelTravel')})
        # run some frames to start moving, capture direction
        mv = s.ev("""(()=>{ const A=window.__JIU3D__; for(let i=0;i<80;i++){ A.v5651.sim(1,0.05); window.v5652Tick(0.05, i*0.05); const p=A.v5652.fightProbe(); if(p.percept && p.percept.dirSrc && p.percept.dirSrc!=='target') return p; if(p.travel && !p.travel.active) return p; } return A.v5652.fightProbe(); })()""")
        chk('출발 후 실제 진행 방향 인지 (velocity/waypoint 기준 dirSrc · fwd 110° 6.5wu · near 3.0wu)', mv.get('percept') and mv['percept'].get('fwdDeg') == 110 and mv['percept'].get('fwd') == 6.5 and mv['percept'].get('near') == 3.0 and mv['travel']['mode'] == 'fight' and mv['percept'].get('dirSrc') in ('velocity', 'waypoint'), {'percept': mv.get('percept'), 'travel': mv.get('travel'), 'leader': mv.get('leader')})
        # helper to spawn dummy relative to current forward dir & run frames
        TEST = """(o)=>{ const A=window.__JIU3D__; const P=A.v5652; const fp=()=>A.v5652.fightProbe();
          if(A.clearEnemies) A.clearEnemies();
          let p=fp(); if(!p.travel || !p.travel.active || p.travel.mode!=='fight') return {err:'no_travel', p:p};
          for(let i=0;i<2;i++){ A.v5651.sim(1,0.05); window.v5652Tick(0.05, i*0.05); }
          p=fp(); const pc=p.percept||{}; const u=p.leader; let fx=pc.fx, fz=pc.fz; if(!fx&&!fz){ const t=p.travel; const dx=t.x-u.x, dz=t.z-u.z; const l=Math.hypot(dx,dz)||1; fx=dx/l; fz=dz/l; }
          const ang=(o.angleDeg||0)*Math.PI/180; const ca=Math.cos(ang), sa=Math.sin(ang);
          const rx=fx*ca - fz*sa, rz=fx*sa + fz*ca; const d=o.dist;
          let x=u.x + rx*d, z=u.z + rz*d;
          if(!A.v5652.walkOk(x,z)){ x=u.x + rx*d*0.8; z=u.z + rz*d*0.8; }
          A.debugDummy(x, z, o.hp||40);
          let sawEng=false, sawAtk=false, sawTarget=false, minHp=null, firstFrame=-1, endFrame=-1, engagedAt=null;
          const N=o.frames||90;
          for(let i=0;i<N;i++){ A.v5651.sim(1,0.05); window.v5652Tick(0.05, i*0.05); const q=fp(); if(q.travel && q.travel.engaging){ sawEng=true; if(firstFrame<0) firstFrame=i; engagedAt=q.percept; sawTarget=sawTarget||!!q.leader.target; if(q.leader.targetHp!=null) minHp=q.leader.targetHp; } else if(sawEng){ endFrame=i; break; } }
          const q2=fp();
          return {dir:{fx:+fx.toFixed(3), fz:+fz.toFixed(3)}, perceptAtEngage: engagedAt, sawEng, sawTarget, minHp, firstFrame, endFrame, travelAfter:q2.travel, leader:q2.leader, percept:q2.percept, kills:(A.v5651.info&&A.v5651.info().kills)||null}; }"""
        # (1) ahead 4.2wu, 0° → engage & kill & resume
        fa = s.ev(TEST, {'angleDeg': 0, 'dist': 4.2, 'hp': 40, 'frames': 120})
        chk('전방 4.2wu 몹 → T.engaging=true · 실제 타겟 교전 · 처치 후 교전 해제·재출발', fa.get('sawEng') is True and fa.get('sawTarget') is True and fa.get('endFrame', -1) >= 0 and fa.get('travelAfter', {}).get('mode') == 'fight', {'firstFrame': fa.get('firstFrame'), 'endFrame': fa.get('endFrame'), 'percept': fa.get('perceptAtEngage'), 'travelAfter': fa.get('travelAfter'), 'minHp': fa.get('minHp')})
        # restart travel if arrived/finished for next sub-tests
        def ensure_travel():
            r = s.ev("(()=>{ const A=window.__JIU3D__; const p=A.v5652.fightProbe(); if(p.travel && p.travel.active && p.travel.mode==='fight') return {ok:true, reused:true}; const rr=A.v5642.travelTo('sanctuary','fight'); return {ok: !!(rr&&rr.ok), rr: rr}; })()")
            s.pg.wait_for_timeout(120)
            return r
        e1 = ensure_travel(); fa2 = s.ev(TEST, {'angleDeg': 80, 'dist': 5.0, 'hp': 40, 'frames': 40})
        chk('옆(진행 방향 +80° · 5.0wu) 몹도 교전 (구 ±75°/최종목적지 기준이면 놓침)', e1.get('ok') and fa2.get('sawEng') is True and (fa2.get('perceptAtEngage') or {}).get('fwdDeg') == 110, {'ensure': e1, 'sawEng': fa2.get('sawEng'), 'firstFrame': fa2.get('firstFrame'), 'percept': fa2.get('perceptAtEngage'), 'dir': fa2.get('dir')})
        ensure_travel(); fb = s.ev(TEST, {'angleDeg': 180, 'dist': 4.6, 'hp': 40, 'frames': 12})
        chk('뒤(180° · 4.6wu > 근접 3.0wu) 몹은 교전 안 함 (U턴 핑퐁 0)', fb.get('sawEng') is False, {'sawEng': fb.get('sawEng'), 'percept': fb.get('percept'), 'firstFrame': fb.get('firstFrame')})
        ensure_travel(); fc = s.ev(TEST, {'angleDeg': 180, 'dist': 2.5, 'hp': 40, 'frames': 20})
        chk('근접 3.0wu 전방위 — 뒤 2.5wu 몹은 교전', fc.get('sawEng') is True, {'sawEng': fc.get('sawEng'), 'firstFrame': fc.get('firstFrame'), 'percept': fc.get('perceptAtEngage')})
        s.ev("(()=>{ const A=window.__JIU3D__; if(A.clearEnemies) A.clearEnemies(); try{ A.v5625 && A.v5625.stopTravel && A.v5625.stopTravel(); }catch(e){} A.v5652.resetAuto('test_end'); return 1; })()")
        s.pg.wait_for_timeout(200)
        # (2) cross-map fight mode via wheel (rw_07 bridge)
        pre = s.ev("""(async()=>{ const A=window.__JIU3D__; A.setAuto(false); A.v5638.openRumor(); await new Promise(r=>setTimeout(r,700)); const b=document.getElementById('rwAllBtn'); const w=document.getElementById('rumorWheel'); const open=!!w && w.hidden===false; let st0=A.v5652.wheel.state(); let vi=(st0.vis||[]).indexOf('rw_07'); if(vi<0 && b){ b.click(); await new Promise(r=>setTimeout(r,300)); st0=A.v5652.wheel.state(); vi=(st0.vis||[]).indexOf('rw_07'); } if(vi<0) vi=3; A.v5638.goRumor(vi); await new Promise(r=>setTimeout(r,300)); const c=document.getElementById('rwCard'); const btn=c?c.querySelector('[data-rw=\"go\"][data-mode=\"fight\"]'):null; let clickRes=false; if(btn){ btn.click(); clickRes=true; } return {open, title:c?c.textContent.slice(0,40):null, hasBtn:!!btn, clickRes, st:A.v5652.wheel.state().vis}; })()""")
        s.pg.wait_for_timeout(400)
        fx = s.ev("window.__JIU3D__.v5652.fightProbe()")
        res['crossPre'] = pre
        chk('다른 맵 여정 [⚔ 싸우면서 가기] — 경유 자동이동에도 mode=fight 보존 (autoTravel.travelMode=fight · rush 덮어쓰기 0)', (fx.get('lastWheelTravel') or {}).get('via') == 'crossmap' and (fx.get('lastWheelTravel') or {}).get('mode') == 'fight' and (fx.get('autoTravel') or {}).get('travelMode') == 'fight' and (fx.get('autoTravel') or {}).get('targetMap') == 'bridge', {'wheel': fx.get('lastWheelTravel'), 'autoTravel': fx.get('autoTravel'), 'lastAutoTravelMode': fx.get('lastAutoTravelMode')})
        fi = s.ev("window.__JIU3D__.v5652.info()")
        chk('verify-C 전체 클린 (console 0 · __errors 0 · 404 0)', len(s.errs) == 0 and fi.get('errors') == 0 and len(s.bad) == 0, {'errs': s.errs[:5], 'bad': s.bad[:5], 'errors': fi.get('errors'), 'werrs': s.ev("(window.__errors||[]).slice(0,5)")})
        res['snapshots'] = {'spiritBalance': sb, 'fight_ahead': fa, 'fight_side80': fa2, 'fight_back': fb, 'fight_near_back': fc, 'crossmap': fx}
    except Exception as e:
        res['exc'] = str(e)[:900] + '\n' + '\n'.join(s.errs[:8])
        print('EXC', res['exc'])
    finally:
        s.close()
res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(W + '/verify_v5652_c.json', 'w'), ensure_ascii=False, indent=1)
print('VERIFY-C %d/%d PASS' % (res['pass'], res['total']))
