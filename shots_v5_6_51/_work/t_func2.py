import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('func2'); ev = s.ev
        # ── A) 마을 20%/s 회복 ──
        out['regen'] = ev("""(()=>{const A=window.__JIU3D__; A.v5651.freeze(true);
          A.v5647.leader.applySea({}); 
          A.v5639.teleportUV && A.v5639.teleportUV(0.5,0.873);
          return A.v5644.lead();})()""")
        s.pg.wait_for_timeout(700)
        out['regen2'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5639.setHp(0.05); const l0=A.v5644.lead(); o.before={hp:l0.hp, mp:l0.mp, hpMax:l0.hpMax, mpMax:l0.mpMax, x:l0.x, z:l0.z};
          A.v5651.sim(20,0.05);  // 1.0초
          const l1=A.v5644.lead(); o.after={hp:l1.hp, mp:l1.mp};
          o.hpPctDelta = +((l1.hp-l0.hp)/l0.hpMax*100).toFixed(1); o.mpPctDelta = +((l1.mp-l0.mp)/l0.mpMax*100).toFixed(1);
          o.townRegen = A.state.lastTownRegen||null; o.safe = l1.safe||null;
          return o;})()""")
        # ── B) 스핀 락온 + 자동 사냥 공격 ──
        out['spinAuto'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(14); A.v5651.sim(1,0.05);
          A.v5644.tpUV(0.5,0.60); A.v5644.setPots(99,99); A.v5639.grant({lumen:3000}); A.v5644.setScrolls(0);
          A.setAuto(true); A.debugNoSpawn(false); A.debugFillSpawns && A.debugFillSpawns();
          const sw0=A.state.allySwings||0;
          A.v5651.sim(300,0.05);  // 15 game s
          o.swings=(A.state.allySwings||0)-sw0; o.spinLocks=A.state.v5651SpinLocks||0; o.localPaths=A.state.v5651LocalPaths||0;
          o.leader=A.v5651.state().leader; o.percept=A.state.lastV5644Percept||null;
          o.enemies=A.v5651.state().enemies; o.casts=(A.state.v5651CastLog||[]).length;
          return o;})()""")
        out['spinArm'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5651.sim(100,0.05);
          const sw0=A.state.allySwings||0; const L0=A.v5651.state().leader;
          o.before={target:L0.target, dist:L0.tgtDist, range:L0.range, mov:L0.mov};
          o.arm=A.v5651.spin.armLeader(0.7);
          A.v5651.sim(14,0.05);  // 0.7초
          const L1=A.v5651.state().leader;
          o.after={target:L1.target, dist:L1.tgtDist, lockT:L1.lockT, attackT:L1.attackT};
          o.swings=(A.state.allySwings||0)-sw0;
          o.locks=A.state.v5651SpinLocks||0;
          return o;})()""")
        # ── C) 싸우면서 가기 — 전방 인지 6.5wu / 75° ──
        out['travelPercept'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.v5644.tpUV(0.5,0.72); A.v5625.stopTravel();
          const r=A.v5625.startTravel('pier_meadow','fight'); o.start=r&&{ok:r.ok,zone:r.zoneId};
          A.v5651.sim(2,0.05); o.percept=A.state.lastV5644Percept||null;
          const sw0=A.state.allySwings||0; const f0=(A.v5625.travel()||{}).fights||0;
          A.v5651.sim(600,0.05);
          const T=A.v5625.travel()||null;
          o.swings=(A.state.allySwings||0)-sw0; o.lastTravel=A.state.lastV5625Travel||null; o.travel=T;
          o.leader=A.v5651.state().leader; o.spinLocks=A.state.v5651SpinLocks||0;
          return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
    finally:
        s.close()
json.dump(out, open('t_func2_out.json','w'), ensure_ascii=False, indent=1)
print('OK')
