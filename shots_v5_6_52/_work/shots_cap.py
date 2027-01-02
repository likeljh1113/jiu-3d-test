#!/usr/bin/env python3
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright
RAW = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work/raw'
os.makedirs(RAW, exist_ok=True)
srv = start_server(PORT)
out = {}
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('cap5652')
        s.pg.mouse.click(200, 650)
        s.pg.wait_for_timeout(500)
        s.ev("""(async()=>{ const A=window.__JIU3D__; const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          A.v5647.leader.applySea({}); const sea=A.v5646.info().seaCid;
          A.v5646.learn(sea,'book_s_spirit_summon'); await A.v5646.loadSpiritModel(); A.v5646.setElement(sea,'holy'); A.v5646.forceSpirit(sea);
          A.v5646.setCompLv('karina', 45); A.v5651.debugAddFollowers(1);
          A.debugSetLevel(45); A.clearEnemies && A.clearEnemies(); A.debugNoSpawn(true); A.setAuto(false);
          return 1; })()""")
        s.pg.wait_for_timeout(2600)
        # 1) island — 세아 성역 v3 + 벚꽃잎 + +HP
        s.ev("""(()=>{ const A=window.__JIU3D__; const sea=A.v5646.info().seaCid; const p=A.v5646.partyHp();
           A.v5646.setPartyHp(sea, 0.45); for(const x of p) if(x.cid!==sea) A.v5646.setPartyHp(x.cid, 0.40); A.v5646.auraHealNow(); A.v5646.auraHealNow(); return 1; })()""")
        s.pg.wait_for_timeout(700)
        s.pg.screenshot(path=os.path.join(RAW, 'island_aura_v3.png'))
        # 2) bridge_v2
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('bridge'); A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true); A.setAuto(false); A.v53TeleportUV(0.50,0.50); return A.state.map; })()")
        s.pg.wait_for_timeout(1800)
        s.pg.screenshot(path=os.path.join(RAW, 'bridge_v2.png'))
        # 3) cherry_v3 — 연못 첨벙 + 성역
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('cherry_path'); A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true); A.setAuto(false); A.v53TeleportUV(0.6012,0.842); A.v5652.testSetManualUV(0.598,0.845); return A.state.map; })()")
        s.pg.wait_for_timeout(1500)
        s.ev("window.__JIU3D__.v5652.splash.playUV(0.6012,0.842,{size:0.62}); 1")
        s.pg.wait_for_timeout(250)
        s.pg.screenshot(path=os.path.join(RAW, 'cherry_v3_splash.png'))
        # 4) fairy_v2 — 연못
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('fairy_forest'); A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true); A.setAuto(false); A.v53TeleportUV(0.185,0.790); return A.state.map; })()")
        s.pg.wait_for_timeout(1600)
        s.ev("window.__JIU3D__.v5652.splash.playUV(0.185,0.795,{size:0.62}); 1")
        s.pg.wait_for_timeout(250)
        s.pg.screenshot(path=os.path.join(RAW, 'fairy_v2.png'))
        # 5) winter_v2 SPAN 58
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('winter_field'); A.debugCloseAll&&A.debugCloseAll(); A.debugNoSpawn(true); A.setAuto(false); A.v53TeleportUV(0.5,0.80); return A.state.map; })()")
        s.pg.wait_for_timeout(1600)
        s.pg.screenshot(path=os.path.join(RAW, 'winter_v2.png'))
        # 6) journey wheel
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('island'); A.debugSetLevel(45); A.v5638.openRumor(); return 1; })()")
        s.pg.wait_for_timeout(1400)
        s.pg.screenshot(path=os.path.join(RAW, 'wheel_diet.png'))
        out['wheel_state'] = s.ev("window.__JIU3D__.v5652.wheel.state()")
        out['chk_note'] = 'ok'
        out['errs'] = s.errs[:5]; out['bad'] = s.bad[:5]
    except Exception as e:
        out['exc'] = str(e)[:500]
    finally:
        s.close()
json.dump(out, open('/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work/shots_cap_out.json', 'w'), ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False)[:400])
