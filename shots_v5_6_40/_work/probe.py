#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.40 탐침 — 부팅 · 콘솔/404 · 지도별 bg 아핀(px/wu, scaleX) 측정"""
import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness5640 import sync_playwright, start_server, Session

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
PORT = 8961

def main():
    maps = sys.argv[1:] or ['spider_b1']
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1280, 720))
        pg = s.pg
        out = {}
        try:
            s.boot('probe40')
            pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
            pg.wait_for_timeout(800)
            out['boot'] = pg.evaluate("()=>({map: window.__JIU3D__.state.map, errs: (window.__errors||[]).slice(0,10), ver: document.title})")
            for mk in maps:
                pg.evaluate("(k)=>window.__JIU3D__.switchMap(k)", mk)
                pg.wait_for_timeout(2600)
                info = pg.evaluate("""()=>{ const A=window.__JIU3D__; const b=A.state.island.bg||{}; const st=A.state;
                    return {map: st.map, bg: {kx:b.kx,kz:b.kz,bgW:b.bgW,bgH:b.bgH,scaleX:b.scaleX,pxPerWorldX:b.pxPerWorldX,pxPerWorldZ:b.pxPerWorldZ,xWalkMin:b.xWalkMin,xWalkMax:b.xWalkMax,zMin:b.zMin,zMax:b.zMax},
                      dims: (A.mapInfo? A.mapInfo().dims : null), mask: st.maskLoadInfo||null, errs:(window.__errors||[]).slice(0,8)}; }""")
                out[mk] = info
                print(mk, json.dumps(info, ensure_ascii=False)[:700], flush=True)
            out['errs'] = s.errs[:10]
            out['bad'] = s.bad[:10]
        finally:
            s.close(); httpd.shutdown()
        print('ERRS', json.dumps(out.get('errs'), ensure_ascii=False))
        print('BAD', json.dumps(out.get('bad'), ensure_ascii=False))
        json.dump(out, open(HERE + '/probe_out.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
