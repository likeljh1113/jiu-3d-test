#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""보드용 5속성 정령 3D 쇼케이스 컷 (로컬) — shot_spirit5_{el}.png 크롭 (520×340)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5646 import start_server, Session
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = os.path.dirname(os.path.abspath(__file__)); PORT = 8991
srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, port=PORT)
    try:
        s.boot('v5646board'); s.pg.wait_for_timeout(2200)
        A = lambda js: s.ev(js)
        A("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.state.manualDest=null; A.state.autoMoveTarget=null; A.setAuto(false); A.debugNoSpawn(true); return 1})()")
        A("window.__JIU3D__.setView('battle')")
        A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(800)
        A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
        arin = A("window.__JIU3D__.debugMakeComp('legend', 'arin')"); aid = arin['id']
        A("window.__JIU3D__.debugSetParty(['%s'])" % aid); s.pg.wait_for_timeout(800)
        A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 2)")
        print(A("window.__JIU3D__.v5646.learn('%s','book_s_spirit_summon')" % aid))
        A("window.__JIU3D__.v5646.loadSpiritModel()"); s.pg.wait_for_timeout(1500)
        A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(600)
        A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
        for el in ['fire','lightning','frost','holy','dark']:
            A("window.__JIU3D__.v5646.setElement('%s', '%s')" % (aid, el)); s.pg.wait_for_timeout(250)
            print(el, A("window.__JIU3D__.v5646.forceSpirit('%s')" % aid))
            s.pg.wait_for_timeout(1700)
            A("window.__JIU3D__.v5617.duel.hideAppeal(); window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000;")
            A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(350)
            s.pg.screenshot(path=OUT + f'/_raw_sp5_{el}.png')
            im = Image.open(OUT + f'/_raw_sp5_{el}.png')
            im.crop((300, 180, 820, 520)).save(OUT + f'/shot_spirit5_{el}.png')
        print('errors', s.errs[:5], s.bad[:5], A("window.__errors||[]"))
    except Exception as e:
        print('EXC', repr(e), s.errs[:5], s.bad[:5])
    finally:
        s.close()
