import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright
RAW='/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work/raw'
srv = start_server(PORT)
out={}
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('capwheel')
        s.ev("(()=>{ const A=window.__JIU3D__; A.debugSetLevel(22); A.v5638.openRumor(); return 1; })()")
        s.pg.wait_for_timeout(1600)
        out['st'] = s.ev("window.__JIU3D__.v5652.wheel.state()")
        s.pg.screenshot(path=os.path.join(RAW,'wheel_diet.png'))
        out['errs']=s.errs[:5]; out['bad']=s.bad[:5]
    except Exception as e: out['exc']=str(e)[:400]
    finally: s.close()
json.dump(out, open('/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work/cap_wheel_out.json','w'), ensure_ascii=False)
print(json.dumps({k:out.get(k) for k in ['errs','bad','exc']})[:200], 'vis', (out.get('st') or {}).get('visCount'), 'total', (out.get('st') or {}).get('total'))
