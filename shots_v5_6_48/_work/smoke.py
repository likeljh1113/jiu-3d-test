import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5648 import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5648smoke')
        info = s.ev("(()=>{try{return window.__JIU3D__.v5648.info();}catch(e){return {err:String(e)}}})()")
        print('INFO', json.dumps({k:v for k,v in (info or {}).items() if k!='traitIds'}, ensure_ascii=False)[:1200])
        print('errs', s.errs[:6]); print('bad', s.bad[:6])
    finally:
        s.close()
