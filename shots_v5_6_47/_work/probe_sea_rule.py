#!/usr/bin/env python3
"""세아 리더 데미지 규칙(기본 ×1.15 · 공격 마법 ×0.70) + 은혜의 빛줄기 — 독립 세션 프로브 (crash 시 재시도용)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5647 import Session, start_server, PORT
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sea_rule_probe.json')
srv = start_server(PORT)
res = {}
with sync_playwright() as pw:
    s = Session(pw, port=PORT)
    s.boot('v5647searule')
    A = lambda js, arg=None: s.ev(js, arg)
    print('booted', flush=True)
    A("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    A("window.__JIU3D__.v5647.leader.applySea()")
    print('applySea sent', flush=True)
    for _ in range(50):
        try:
            li = A("window.__JIU3D__.v5647.leader.info()")
        except Exception as e:
            print('info err', e, flush=True); raise
        if li.get('key') == 'sea' and li.get('loadedSea') and li.get('unit') and li['unit'].get('rig'): break
        s.pg.wait_for_timeout(400)
    s.pg.wait_for_timeout(900)
    print('leader', li.get('key'), li.get('name'), li.get('lv'), flush=True)
    A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(900)
    A("window.__JIU3D__.debugNoSpawn(true)")
    gc = A("window.__JIU3D__.v5646.graceCast('karina')")
    res['grace'] = {'ok': isinstance(gc, dict) and bool(gc.get('rec')) and not gc.get('error')}
    print('grace', res['grace'], flush=True)
    s.pg.wait_for_timeout(600)
    pair = A("(()=>{const A=window.__JIU3D__; const sp=A.debugSpawnAtOffset('orc', 1.5, 0.25); const en=A.v5647.enemyPick('orc')||A.v5647.enemyPick(); return {sp:sp, en:en};})()")
    eid = (pair.get('en') or {}).get('id')
    res['spawn'] = pair.get('sp'); res['target'] = pair.get('en')
    print('pair', pair, flush=True)
    def batch(is_skill, times, n_each):
        tot = 0.0; land = 0; miss = 0; ref = None
        for _i in range(times):
            r = A("window.__JIU3D__.v5647.hitProbe('karina', %s, %d, %s)" % ('true' if is_skill else 'false', n_each, json.dumps(eid)))
            s.pg.wait_for_timeout(650)
            if not r or not r.get('ok'): return r or {'error': 'no_res'}
            ref = r
            if r.get('meanLanded') and r.get('landed'):
                tot += r['meanLanded'] * r['landed']; land += r['landed']
            miss += r.get('misses', 0)
        out = dict(ref); out.update({'meanLanded': round(tot / land, 3) if land else None, 'landed': land, 'misses': miss, 'batches': times})
        return out
    hb = batch(False, 3, 22); print('hb', hb, flush=True)
    hs = batch(True, 3, 16); print('hs', hs, flush=True)
    res['hb'] = hb; res['hs'] = hs
    res['errs'] = s.errs[:6]; res['bad'] = s.bad[:6]; res['jsErrors'] = A("(window.__errors||[]).slice(0,4)")
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('SAVED', flush=True)
    try: s.close()
    except Exception: pass
try: srv.shutdown()
except Exception: pass
