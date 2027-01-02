import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots')
H.start_server()
with H.sync_playwright() as pw:
    s = H.Session(pw, viewport=(1280, 720))
    try:
        s.boot('v5655splash'); pg = s.pg; pg.wait_for_timeout(1000)
        A = lambda js, arg=None: (pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
        A("()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.v5639.teleportUV(0.715, 0.875); return 1;}")
        pg.wait_for_timeout(1200)
        print('here', A("()=>window.__JIU3D__.v5652.splash.nowUV(0.715,0.875)"), A("()=>window.__JIU3D__.v5652.splash.nowUV(0.737,0.883)"))
        got = False; t0 = time.time(); i = 0
        pts = [[0.76, 0.885], [0.72, 0.876], [0.78, 0.886], [0.70, 0.872]]
        while time.time() - t0 < 25 and not got:
            p = pts[i % len(pts)]; i += 1
            A("(p)=>window.__JIU3D__.v5652.testSetManualUV(p[0], p[1])", p)
            for _ in range(30):
                pg.wait_for_timeout(60)
                st = A("()=>window.__JIU3D__.v5652.splash.state()")
                if st['active'] > 0:
                    pg.screenshot(path=os.path.join(SHOTS, 's06_lagoon_splash.png'))
                    print('GOT', json.dumps(st['stats']), 'active', st['active'])
                    got = True
                    break
        print('ERR', s.errs[:3], s.bad[:3], A("()=>(window.__errors||[]).slice()"))
    finally:
        try: s.close()
        except Exception: pass
