import sys, json, time
sys.path.insert(0, '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_53/_work')
import harness as H
H.start_server()
with H.sync_playwright() as pw:
    s = H.Session(pw)
    try:
        s.boot()
        pg = s.pg
        pg.wait_for_timeout(1200)
        print('ERRORS', s.errs[:20])
        print('BAD', s.bad[:20])
        info = pg.evaluate("""()=>{ const A=window.__JIU3D__; let r={}; try{r.v5653=A.v5653&&A.v5653.info();}catch(e){r.e=String(e);} try{r.errs=window.__errors||[];}catch(e){} try{r.mask=A.maskInfo();}catch(e){} try{r.dims=A.v5651&&A.v5651.state?null:null}catch(e){} return r; }""")
        print(json.dumps(info, ensure_ascii=False)[:3000])
    finally:
        s.close()
