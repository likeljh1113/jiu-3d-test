#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.45 BEFORE 캡처 — 2977 관문길 남부 초원 개울 (v5.6.44 · mask 5643 · 패치 전)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5645 import start_server, Session
from playwright.sync_api import sync_playwright
PORT = 8995; OUT = os.path.dirname(os.path.abspath(__file__))
def main():
    srv = start_server(PORT)
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S')}
    with sync_playwright() as pw:
        s = Session(pw, port=PORT)
        try:
            s.boot('v5645probe')
            s.pg.wait_for_timeout(1500)
            s.ev("window.__JIU3D__.switchMap('highway', {force:true})")
            s.pg.wait_for_timeout(2600)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); return true;})()")
            tp = s.ev("window.__JIU3D__.v5644.tpUV(0.412, 0.757)")
            s.pg.wait_for_timeout(1300)
            res['tp'] = tp
            res['map'] = s.ev("window.__JIU3D__.v5644.mapNow().map")
            res['maskVer'] = s.ev("window.__JIU3D__.v5644.info().maskVer")
            pts = {'water_a': (0.4272, 0.7861), 'water_b': (0.397, 0.8005), 'water_c': (0.4041, 0.8272), 'water_d': (0.4001, 0.7833), 'wedge': (0.4196, 0.8093)}
            res['walk'] = {k: s.ev(f"window.__JIU3D__.v5644.walkAt({u},{v})") for k, (u, v) in pts.items()}
            s.pg.screenshot(path=OUT + '/before_highway_south_stream.png')
            print(json.dumps(res, ensure_ascii=False)[:1500])
        finally:
            res['consoleErrors'] = s.errs[:5]; res['bad404'] = s.bad[:5]
            json.dump(res, open(OUT + '/before_capture_v5645.json', 'w'), ensure_ascii=False, indent=1)
            s.close()
if __name__ == '__main__':
    main()
