#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 로컬 부팅 프로브 — 콘솔 오류 0 · 404 0 · 버전 · v5642 API 존재"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harness5642 import sync_playwright, start_server, Session

httpd = start_server()
with sync_playwright() as pw:
    S = Session(pw)
    S.boot('v5642probe')
    pg = S.pg
    res = {}
    res['title'] = pg.title()
    res['badge'] = pg.evaluate("()=>{const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null;}")
    res['env'] = pg.evaluate("()=>({ v5641: !!(window.__JIU3D__ && window.__JIU3D__.v5641), v5642: !!(window.__JIU3D__ && window.__JIU3D__.v5642), ver5642: (window.__JIU_V5642__||{}).ver, emissive: typeof window.JIU_FIRE_DRAGON_EMISSIVE, errs: (window.__errors||[]).slice(-5) })")
    res['dropTable'] = pg.evaluate("()=>{const t=window.__JIU3D__.v5642.dropTable(); return { rows: t.table.length, specRows: t.specRows, specPass: t.specPass, allPass: t.specAllPass, mismatches: t.mismatches, pools: Object.fromEntries(Object.entries(t.pools).map(([k,v])=>[k,v.n])) }; }")
    res['skills'] = pg.evaluate("()=>window.__JIU3D__.v5642.skills().map(s=>({id:s.id,name:s.name,tier:s.tier,book:s.bookInCatalog,inArt:s.inArt,texW:s.texW}))")
    res['fireDragon'] = pg.evaluate("()=>window.__JIU3D__.v5642.fireDragon()")
    res['journey'] = pg.evaluate("()=>window.__JIU3D__.v5642.journey()")
    res['errs'] = S.errs[:10]; res['bad'] = S.bad[:10]
    S.close()
httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:6000])
json.dump(res, open(HERE + '/probe_boot.json', 'w'), ensure_ascii=False, indent=1)
