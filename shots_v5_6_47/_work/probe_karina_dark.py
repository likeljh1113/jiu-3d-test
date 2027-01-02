#!/usr/bin/env python3
"""카리나 × 🌑 어둠 정령 시너지(적 DEF -3 · 20초) 독립 프로브 — crash 시 재시도용"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5647 import Session, start_server, PORT
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'karina_dark_probe.json')
srv = start_server(PORT)
res = {}
with sync_playwright() as pw:
    s = Session(pw, port=PORT)
    s.boot('v5647kd')
    A = lambda js, arg=None: s.ev(js, arg)
    print('booted', flush=True)
    A("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    A("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(600)
    A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(900)
    A("window.__JIU3D__.v5632.setLeaderKey('karina')")
    liK = {}
    for _ in range(50):
        liK = A("window.__JIU3D__.v5647.leader.info()")
        if liK.get('key') == 'karina' and liK.get('unit') and liK['unit'].get('rig'): break
        s.pg.wait_for_timeout(400)
    print('leader', liK.get('key'), liK.get('skillPow'), flush=True)
    A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 4)")
    lgk = A("window.__JIU3D__.v5646.learn('karina', 'book_s_spirit_summon')")
    A("window.__JIU3D__.v5646.loadSpiritModel()"); s.pg.wait_for_timeout(1600)
    A("window.__JIU3D__.v5646.clearSpirits()")
    A("window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000; window.__JIU3D__.v5617.duel.hideAppeal();")
    A("window.__JIU3D__.v5646.setElement('karina', 'dark')"); s.pg.wait_for_timeout(250)
    A("window.__JIU3D__.v5646.forceSpirit('karina')"); s.pg.wait_for_timeout(350)
    spw = A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.15, 0.25)"); s.pg.wait_for_timeout(500)
    sp0 = (A("window.__JIU3D__.v5646.spirits()") or [{}])[0]
    c0 = (sp0.get('counters') or {}).get('darkDebuff', 0)
    A("window.__JIU3D__.v5646.primeSpirit('karina', {tDark: 29.0})"); s.pg.wait_for_timeout(500)
    c1 = ((A("window.__JIU3D__.v5646.spirits()") or [{}])[0].get('counters') or {}).get('darkDebuff', 0)
    A("window.__JIU3D__.v5646.primeSpirit('karina', {tDark: 29.9})"); s.pg.wait_for_timeout(600)
    sp2 = (A("window.__JIU3D__.v5646.spirits()") or [{}])[0]
    c2 = (sp2.get('counters') or {}).get('darkDebuff', 0)
    lastd = A("window.__JIU3D__.v5646.last()")
    dark = lastd.get('darkDebuff') or {}
    res.update({'learn': lgk, 'spawn': spw, 'sp0el': sp0.get('el'), 'c0': c0, 'c1': c1, 'c2': c2, 'dark': dark, 'darkAt': None})
    print('dark', json.dumps(dark, ensure_ascii=False)[:300], flush=True)
    tid = (dark.get('targetIds') or [None])[0]
    dd = A("window.__JIU3D__.v5647.defDown(%s)" % json.dumps(tid))
    res['defDown'] = dd
    print('defDown', dd, flush=True)
    rw = A("window.__JIU3D__.v5647.hitProbe('karina', false, 40, %s)" % json.dumps(tid)); s.pg.wait_for_timeout(600)
    A("window.__JIU3D__.v5647.defDownClear(%s)" % json.dumps(tid))
    ro = A("window.__JIU3D__.v5647.hitProbe('karina', false, 40, %s)" % json.dumps(tid)); s.pg.wait_for_timeout(600)
    res['with'] = rw; res['without'] = ro
    print('diff', (rw.get('meanLanded') or 0) - (ro.get('meanLanded') or 0), flush=True)
    res['errs'] = s.errs[:6]; res['bad'] = s.bad[:6]; res['jsErrors'] = A("(window.__errors||[]).slice(0,4)")
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SAVED', flush=True)
    try: s.close()
    except Exception: pass
try: srv.shutdown()
except Exception: pass
