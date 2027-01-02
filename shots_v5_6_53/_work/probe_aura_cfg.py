import os, sys, json
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
from harness import start_server, Session, ROOT
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
srv = start_server(9004); out = {}
with sync_playwright() as pw:
    s = Session(pw, port=9004, viewport=(1280, 720), dsf=1); s.boot('v5653ac'); ev = s.ev; pg = s.pg
    pg.wait_for_timeout(800)
    out['cfg'] = ev("(()=>{const C=window.JIU_V5646_CONFIG||{}; return {plane:C.AURA_PLANE_SIDE_M, r:C.AURA_RADIUS_M, inner:C.AURA_INNER_M, focus:C.AURA_FOCUS_SCALE, art:C.EL_AURA_ART, hymn:C.SKILL_HYMN, ver:C.VER};})()")
    out['aura'] = ev("(()=>{const A=window.__JIU3D__; const a=A.v5646.aura(); return {texSrc:a.texSrc, texW:a.texW, texH:a.texH, galleries:a.gallery, healTickS:a.healTickS, scale:a.scale};})()")
    out['info'] = ev("(()=>{const A=window.__JIU3D__; const i=A.v5653.info(); return {ver:i.ver, amb:i.ambience, fx:i.reviveFx};})()")
    out['title'] = ev("document.title")
    out['errs'] = s.errs[:10]; out['badResp'] = s.bad[:10]; out['errList'] = ev("window.__errors||[]")
    s.close()
srv.shutdown()
print(json.dumps(out, ensure_ascii=False)[:2500])
