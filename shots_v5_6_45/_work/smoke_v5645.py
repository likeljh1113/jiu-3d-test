#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5645 import start_server, Session
from playwright.sync_api import sync_playwright
PORT = 8996; OUT = os.path.dirname(os.path.abspath(__file__))
def main():
    srv = start_server(PORT)
    with sync_playwright() as pw:
        s = Session(pw, port=PORT)
        try:
            s.boot('v5645smoke')
            s.pg.wait_for_timeout(1500)
            print('ERR0', s.errs[:5], s.bad[:5])
            print('INFO', json.dumps(s.ev("window.__JIU3D__.v5645.info()"), ensure_ascii=False)[:1800])
            r = s.ev("window.__JIU3D__.v5645.selectSea()")
            s.pg.wait_for_timeout(2200)
            print('BOOK_GALLERY', json.dumps(s.ev("window.__JIU3D__.v5645.book()"), ensure_ascii=False)[:900])
            s.pg.screenshot(path=OUT + '/smoke_gallery_sea.png')
            # field spawn
            s.ev("window.__JIU3D__.switchMap('island', {force:true})")
            s.pg.wait_for_timeout(2000)
            sp = s.ev("window.__JIU3D__.v5645.testSpawn()")
            s.pg.wait_for_timeout(2500)
            print('SPAWN', json.dumps(sp, ensure_ascii=False)[:600])
            s.ev("window.__JIU3D__.v5644.tpUV(0.30, 0.66)")
            s.pg.wait_for_timeout(1500)
            print('BOOK_FIELD', json.dumps(s.ev("window.__JIU3D__.v5645.book()"), ensure_ascii=False)[:900])
            print('PARTY', json.dumps(s.ev("window.__JIU3D__.v5644.party()"), ensure_ascii=False)[:700])
            s.pg.screenshot(path=OUT + '/smoke_field_sea.png')
            print('ROLLS', json.dumps(s.ev("window.__JIU3D__.v5645.hiddenRolls(400)"), ensure_ascii=False)[:400])
            print('ERR', s.errs[:5], s.bad[:5], 'we', s.ev("window.__errors||[]")[:5])
        finally:
            s.close()
if __name__ == '__main__':
    main()
