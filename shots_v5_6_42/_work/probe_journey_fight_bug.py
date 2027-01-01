#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""#84521 재현 — Lv.1 새 세이브 → 마을 → 여정 휠 → 부두 초원 '싸우면서 가기' → 도착 후 몬스터/AUTO 상태 시계열"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_42/raw'
from harness5642 import sync_playwright, start_server, Session

res = {'series': []}
httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    try:
        S.boot('journeybug')
        pg.evaluate("()=>{ const A=window.__JIU3D__; try{ A.debugNoSpawn(false); A.setAuto(true); }catch(e){} return 1; }")
        pg.wait_for_timeout(2500)
        # 여정 휠 열기 → 부두 초원 카드 선택
        pg.click('#btnRumor'); pg.wait_for_timeout(1500)
        card = pg.evaluate("()=>{ const c=document.getElementById('rwCard'); return c?c.innerText:null; }")
        res['card0'] = card
        # 부두 초원 카드가 나올 때까지 회전(휠 다음 카드)
        for i in range(14):
            if card and '부두 초원' in card: break
            pg.evaluate("()=>{ const w=document.getElementById('rumorWheel'); const nodes=Array.from(w.querySelectorAll('.jw-node')); const top=w.querySelector('.jw-node.top'); const cur=top&&top.dataset.i!=null?Number(top.dataset.i):0; if(nodes.length) nodes[(cur+1)%nodes.length].click(); return 1; }")
            pg.wait_for_timeout(600)
            card = pg.evaluate("()=>{ const c=document.getElementById('rwCard'); return c?c.innerText:null; }")
        res['card1'] = card
        ok_pier = bool(card and '부두 초원' in card)
        res['pierCard'] = ok_pier
        if ok_pier:
            pg.evaluate("()=>{ const b=document.querySelector('#rwCard [data-rw=\"go\"][data-mode=\"fight\"]'); if(b) b.click(); return !!b; }")
            t0 = time.time()
            for i in range(70):
                pg.wait_for_timeout(700)
                s = pg.evaluate("""()=>{ const A=window.__JIU3D__; const st=A.state; const info=A.spawnerInfo?A.spawnerInfo():null; const en=(info&&info.fieldEnemies)||[]; const h=A.v5642.hero();
                    return { t:+(performance.now()/1000).toFixed(1), zone:h&&h.zone, pos:h?[h.x,h.z]:null, auto:h&&h.auto, target:h&&h.target, travel: st.v5625Travel ? {active:!!st.v5625Travel.active, fights:st.v5625Travel.fights, mode:st.v5625Travel.mode} : (st.lastV5625Travel||null), enemies:(en||[]).length, aliveSlots:info?info.aliveSlots:null, lastAutoAi: st.lastAutoAi||null, dest: st.manualDest||null }; }""")
                res['series'].append(s)
                tr = s.get('travel') or {}
                if isinstance(tr, dict) and tr.get('ok') and not tr.get('active'):
                    # 도착 후 6초 더 관찰
                    for j in range(10):
                        pg.wait_for_timeout(700)
                        s2 = pg.evaluate("""()=>{ const A=window.__JIU3D__; const st=A.state; const info=A.spawnerInfo?A.spawnerInfo():null; const en=(info&&info.fieldEnemies)||[]; const h=A.v5642.hero(); return { t:+(performance.now()/1000).toFixed(1), zone:h&&h.zone, pos:h?[h.x,h.z]:null, auto:h&&h.auto, target:h&&h.target, moving:h&&h.moving, en:(en||[]).length, aliveSlots:info?info.aliveSlots:null, lastAutoAi: st.lastAutoAi||null, dest: st.manualDest||null }; }""")
                        res['series'].append(s2)
                    break
        pg.screenshot(path=OUT + '/repro_journey_fight_arrive.png', timeout=30000)
        res['errs'] = S.errs[:10]; res['bad'] = S.bad[:10]
    except Exception as e:
        import traceback; traceback.print_exc(); res['fatal'] = str(e); res['errs'] = S.errs[:10]
    finally:
        try: S.close()
        except Exception: pass
httpd.shutdown()
json.dump(res, open(HERE + '/probe_journey_fight_bug.json', 'w'), ensure_ascii=False, indent=1)
print('pierCard', res.get('pierCard'), 'series', len(res['series']), 'errs', res.get('errs'))
for s in res['series'][-12:]: print(json.dumps(s, ensure_ascii=False)[:400])
