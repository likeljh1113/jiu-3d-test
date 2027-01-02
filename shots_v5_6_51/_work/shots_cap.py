import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
RAW='shots_v5_6_51/_work/raw'; os.makedirs(RAW, exist_ok=True)
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('caps'); ev=s.ev; s.pg.wait_for_timeout(1000)
        ev("""(async()=>{const A=window.__JIU3D__; const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          A.v5647.leader.applySea({}); const sea=A.v5646.info().seaCid;
          A.v5646.learn(sea,'book_s_spirit_summon'); await A.v5646.loadSpiritModel();
          A.v5646.setElement(sea,'holy'); A.v5646.forceSpirit(sea);
          A.debugSetLevel(14); A.v5639.grant({lumen:5000,pots:{red:99,hi:99,clear:50,green:50}});
          A.v5651.freeze(true); A.v5644.tpUV(0.5,0.62); A.setAuto(true); A.debugFillSpawns(); A.v5651.sim(120,0.05); A.debugFillSpawns(); A.v5651.sim(80,0.05); A.v5651.sim(12,0.05);
          A.v5651.freeze(false); await sleep(2600); return 1;})()""")
        s.pg.screenshot(path=os.path.join('..','..',RAW,'game_sea_holy.png'))
        ev("(()=>{const A=window.__JIU3D__; A.openSettings(); return 1;})()")
        s.pg.wait_for_timeout(900)
        # scroll settings to gfx buttons
        ev("(()=>{const b=document.querySelector('#sheetBody [data-act=\"gfx-qual\"]'); if(b) b.scrollIntoView({block:'center'}); return !!b;})()")
        s.pg.wait_for_timeout(1200)
        s.pg.screenshot(path=os.path.join('..','..',RAW,'settings_gfx.png'))
        print('shots', ev("window.__JIU3D__.v5651.info().perf"))
    finally:
        s.close()
