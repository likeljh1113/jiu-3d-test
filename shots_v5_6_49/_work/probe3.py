import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session
from playwright.sync_api import sync_playwright
srv = start_server(8997)
with sync_playwright() as pw:
    s = Session(pw, port=8997, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5649probe3')
        ev = s.ev
        ev("window.__JIU3D__.v5647.leader.applySea()"); s.pg.wait_for_timeout(2200)
        info = ev("window.__JIU3D__.v5646.info()")
        cid = info.get('seaCid'); print('cid', cid, 'leader', ev("window.__JIU3D__.v5647.leader.info()").get('id'))
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("window.__JIU3D__.debugDrain(0.3, null)")
        pr = ev("([c])=>window.__JIU3D__.usePotion('red', c)", [cid])
        print('potion', pr, 'events', ev("window.__JIU3D__.v5649.events()"))
        print('pots', ev("window.__JIU3D__.v5649.last()"))
        # cast
        ev("window.__JIU3D__.v5649.clearEvents()")
        ev("window.__JIU3D__.v5646.grantBook('book_fireball',1)"); ev("([c])=>window.__JIU3D__.v5646.learn(c,'book_fireball')", [cid])
        r = ev("([c])=>window.__JIU3D__.v5631.castNow(c,'fireball')", [cid])
        print('castNow', json.dumps(r, ensure_ascii=False)[:300])
        print('events1', ev("window.__JIU3D__.v5649.events()"))
        print('fliprec', ev("window.__JIU3D__.v5649.flipStdRec()"))
        print('lastMagic', ev("window.__JIU3D__.state.lastMagicFlip||null"))
        print('safezone?', ev("(()=>{const A=window.__JIU3D__; return A.teleportInfo().leader;})()"))
        print('errs', s.errs[:5], 'bad', s.bad[:5])
    finally:
        s.close()
