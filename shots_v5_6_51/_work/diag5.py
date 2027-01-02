import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
JS = """(ms)=>new Promise(res=>{ const A=window.__JIU3D__; const arr=[]; const t0=performance.now();
  const iv=setInterval(()=>{ const L=A.v5644.lead(); const T=A.v5625.travel(); const tr=T.leader||{};
    arr.push({w:+((performance.now()-t0)/1000).toFixed(2), gt:+(A.state.gameT||0).toFixed(2), fps:+(A.state.fps||0).toFixed(1), x:L.x, z:L.z, yaw:tr.yaw, mv:tr.moving, spd:tr.curSpd, tgt:L.target, atkT:tr.attackT, sw:(A.state.allySwings||0), spin:(A.state.navSpinGuards||0), lastSpin:A.state.lastNavSpin||null, ts:A.state.lastTargetSwitch||null});
    if(performance.now()-t0>=ms){ clearInterval(iv); res(arr); } }, 125); })"""
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('diag5'); ev = s.ev
        out['sea'] = ev("(()=>{const A=window.__JIU3D__; const r=A.v5647.leader.applySea({}); return {ok:r.ok,key:r.key,lv:r.lv};})()")
        s.pg.wait_for_timeout(800)
        ev("(()=>{const A=window.__JIU3D__; A.debugSetLevel(14); A.setAuto(true); try{A.debugNoSpawn(false);}catch(e){} return 1;})()")
        out['tp'] = ev("(v)=>{const A=window.__JIU3D__; return A.v5644.tpUV(v[0], v[1]);}", [0.5, 0.6])
        s.pg.wait_for_timeout(500)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugFillSpawns();}catch(e){} return 1;})()")
        out['samples'] = ev(JS, 20000)
        out['errs'] = list(s.errs)[:5]; out['bad'] = list(s.bad)[:5]; out['errors'] = ev("(window.__errors||[]).slice(0,8)")
        for d in out['samples'][::4]:
            print(d['w'], d['gt'], 'fps', d['fps'], d['x'], d['z'], 'yaw', d['yaw'], 'mv', d['mv'], 'spd', d['spd'], 'tgt', d['tgt'], 'sw', d['sw'], 'spin', d['spin'], d['lastSpin'])
    finally:
        s.close()
json.dump(out, open('diag5_out.json', 'w'), ensure_ascii=False, indent=1)
