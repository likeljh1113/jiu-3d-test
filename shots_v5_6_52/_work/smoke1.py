#!/usr/bin/env python3
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright
srv = start_server(PORT)
res = {}
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5652smoke')
        info = s.ev("(()=>{ try { return window.__JIU3D__.v5652.info(); } catch(e){ return {err:String(e&&e.stack||e)}; } })()")
        res['boot'] = {'errs': s.errs[:8], 'bad': s.bad[:12], 'info_keys': list(info.keys()) if isinstance(info, dict) else None}
        res['info'] = {k: info.get(k) for k in ['ver','title','badge','errors','map','auto','tiles'] if isinstance(info, dict)}
        res['mapinfo'] = info.get('maps') if isinstance(info, dict) else None
        res['portalMatrix'] = info.get('portalMatrix') if isinstance(info, dict) else None
        res['aura'] = info.get('aura') if isinstance(info, dict) else None
        res['wheel'] = info.get('wheel') if isinstance(info, dict) else None
        res['chatter'] = info.get('chatter') if isinstance(info, dict) else None
    except Exception as e:
        res['exc'] = str(e)[:600] + '\n' + '\n'.join(s.errs[:10])
    finally:
        try: res['final_errs'] = s.errs[:12]; res['final_bad'] = s.bad[:12]
        except Exception: pass
        s.close()
json.dump(res, open('shots_v5_6_52/_work/smoke1_out.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False)[:6000])
