import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
H.start_server()
with H.sync_playwright() as pw:
    for k in ('A','B'):
        t0=time.time()
        s = H.Session(pw, viewport=(1280, 720))
        try:
            s.boot('v5655two'+k); pg=s.pg; pg.wait_for_timeout(1500)
            ev=s.ev
            print(k, 'boot ok', round(time.time()-t0,1), 'tier', json.dumps(ev("()=>window.__JIU3D__.v5652.tileTier().current")), 'tiles', ev("()=>document.querySelectorAll('#bgTiles > [data-tile]').length"), 'errs', s.errs[:2], s.bad[:2])
        except Exception as e:
            print(k, 'FAIL', str(e)[:200], s.errs[:2], s.bad[:2])
        finally:
            s.close()
            time.sleep(1)
