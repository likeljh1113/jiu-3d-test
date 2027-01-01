import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; PORT=8994
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('autoai40b'); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.setAuto(true); return 1; }"); pg.wait_for_timeout(3000); print('ERRST', pg.evaluate("()=>({e: window.__JIU3D__.state.lastAutoAiErr, last: window.__JIU3D__.state.lastAutoAi, att: window.__JIU3D__.state.lastAutoAiAttach, api: window.__JIU3D__.autoAi().attached})"))
        print('ERR', s.errs[:5], s.bad[:5])
    finally:
        s.close(); httpd.shutdown()
