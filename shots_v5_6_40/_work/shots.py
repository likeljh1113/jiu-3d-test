#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 컷 촬영 — 맵 전환 · 스폰/좌표 텔레포트 · HUD 숨김 · 스크린샷 · 콘솔/404 기록"""
import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness5640 import sync_playwright, start_server, Session

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_40/raw'
PORT = 8962

HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const b=document.getElementById('xrTravelHud'); if(b) b.style.opacity='0'; const x=document.getElementById('xrBanner'); if(x){x.hidden=true; x.innerHTML=''; x.classList.remove('on');} const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"

def main():
    spec = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [{'name':'spider_b1_spawn','map':'spider_b1'}]
    os.makedirs(OUT, exist_ok=True)
    res = {'shots': [], 'errs': [], 'bad': []}
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1280, 720))
        pg = s.pg
        try:
            s.boot('shots40')
            pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
            pg.wait_for_timeout(600)
            for it in spec:
                mk = it['map']
                pg.evaluate("(k)=>window.__JIU3D__.switchMap(k)", mk)
                pg.wait_for_timeout(it.get('wait', 2800))
                if it.get('uv'):
                    pg.evaluate("""(a)=>{ const A=window.__JIU3D__; const st=A.state; const k=st.map; const M=(window.JIU_CONTINENT.maps[k]||{});
                        try { A.v5639.teleportUV(a[0], a[1]); } catch(e) { try { window.__err1=String(e); } catch(e2){} } return 1; }""", it['uv'])
                    pg.wait_for_timeout(it.get('wait2', 1500))
                if it.get('eval'):
                    r = pg.evaluate(it['eval'])
                    res.setdefault('eval', {})[it['name']] = r
                pg.evaluate(HIDE); pg.wait_for_timeout(250)
                path = f'{OUT}/{it["name"]}.png'
                for _try in range(4):
                    try:
                        pg.screenshot(path=path, timeout=30000); break
                    except Exception as se:
                        print('RETRY', it['name'], _try, str(se)[:80], flush=True); pg.wait_for_timeout(800)
                res['shots'].append(it['name'])
                print('SHOT', it['name'], flush=True)
            res['errs'] = s.errs[:12]; res['bad'] = s.bad[:12]
        finally:
            s.close(); httpd.shutdown()
    print('ERRS', json.dumps(res['errs'], ensure_ascii=False)[:1500])
    print('BAD', json.dumps(res['bad'], ensure_ascii=False)[:600])
    json.dump(res, open(HERE + '/shots_out.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
