import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
LIVE='https://likeljh1113.github.io/jiu-3d-test/'
with H.sync_playwright() as pw:
    s = H.Session(pw, 8998, (1280, 720), 1)
    pg = s.pg
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5654livecrk')
    pg.wait_for_timeout(500)
    try:
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    except Exception: pass
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1200)
    for _ in range(8):
        try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        pg.wait_for_timeout(250)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(1500)
    print('VER', pg.title(), pg.evaluate("()=>document.querySelector('.hud-badge').textContent"))
    pg.screenshot(path='shots/live_5654_boot.png')
    print('ERR', s.errs[:3], s.bad[:3])
    s.close()
