#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 보드 최종 컷 — 화룡+B안 발광 · 인페르노 · 스킬북 드랍 토스트 · NPC 미니맵/[지도] · 원정 모달 4컷"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_42/raw'
from harness5642 import sync_playwright, start_server, Session
HIDE = "()=>{ try { const A=window.__JIU3D__; if(A.state.bannerQ) A.state.bannerQ.length=0; const b=document.getElementById('banner'); if(b) b.classList.remove('show'); } catch(e){} return 1; }"
res = {}
httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    try:
        S.boot('final5642')
        # 부두 초원 캠프 슬롯 앞 평지로 이동 (화룡 컷 구도)
        place = pg.evaluate("""()=>{ const A=window.__JIU3D__; const sl=A.v5642.slots('pier_meadow'); if(!sl.length) return null; const s=sl[0];
            for (let k=0;k<16;k++){ const a=k/16*Math.PI*2; for (const r of [2.6, 3.0, 2.2]) { const x=s.x+Math.cos(a)*r, z=s.z+Math.sin(a)*r*0.8; if (A.v5642.flatOk(x,z)) { A.v5630.warp(x,z); return { hero:[+x.toFixed(2),+z.toFixed(2)], dragon:[s.x,s.z] }; } } } return null; }""")
        res['place'] = place
        pg.wait_for_timeout(900); pg.evaluate(HIDE)
        # 화룡
        fd = pg.evaluate("()=>window.__JIU3D__.v5642.loadFireDragon()")
        res['dragon'] = {k: fd.get(k) for k in ['loaded', 'mats', 'emissiveActive', 'emissivePreset']}
        pg.wait_for_timeout(500)
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugClearAllEnemies(); }catch(e){} return 1; }")
        sp = pg.evaluate("(p)=>window.__JIU3D__.v5642.spawnFireDragon(p ? p[0] : undefined, p ? p[1] : undefined)", (place or {}).get('dragon'))
        res['dragonSpawn'] = sp
        pg.wait_for_timeout(1400); pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT + '/s_dragon.png', timeout=30000)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.clearFx(); }catch(e){} return 1; }")
        r = pg.evaluate("()=>window.__JIU3D__.v5642.castSkill('karina','inferno')")
        res['inferno'] = {'ok': r.get('ok')}
        pg.wait_for_function("()=>window.__JIU3D__.v5630.fx().some(f=>f.type==='flip' && f.t>=0.40)", timeout=5000)
        pg.screenshot(path=OUT + '/s_dragon_inferno.png', timeout=30000)
        res['errsAfterDragon'] = S.errs[:4]; res['badAfterDragon'] = S.bad[:4]
        # 스킬북 드랍 토스트 (보스 확정 드랍 · forceRnd 0 → magic/hero/legend 3권)
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.v5630.clearFx(); }catch(e){} return 1; }")
        pg.evaluate(HIDE); pg.wait_for_timeout(200)
        pr = pg.evaluate("()=>window.__JIU3D__.v5642.probeKill({cat:'boss', kind:'slime', lv:45, forceRnd:0})")
        res['bossDrop'] = {'pass': pr.get('pass'), 'gained': [g['tier'] + ':' + g['bookId'] for g in (pr.get('gained') or [])]}
        got = False
        for _ in range(40):
            pg.wait_for_timeout(250)
            txt = pg.evaluate("()=>{ const b=document.getElementById('banner'); return b && b.classList.contains('show') ? b.innerText : ''; }")
            if '스킬북' in (txt or ''):
                got = True; break
        res['dropToastSeen'] = got
        pg.screenshot(path=OUT + '/s_drop_boss.png', timeout=30000)
        pg.evaluate(HIDE)
        # NPC 미니맵 툴팁 + [지도] NPC 패널
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.warp(0, 143.82); }catch(e){} return 1; }")
        pg.wait_for_timeout(1400); pg.evaluate(HIDE)
        npc = pg.evaluate("()=>window.__JIU3D__.v5642.npcs()")
        res['npcCount'] = npc.get('count')
        mm = npc.get('minimap') or []
        geo = pg.evaluate("()=>{ const c=document.getElementById('minimapCanvas'); const r=c.getBoundingClientRect(); return {l:r.left,t:r.top,w:r.width,h:r.height,cw:c.width,ch:c.height}; }")
        if mm:
            pot = next((m for m in mm if m['role'] == 'potion'), mm[0])
            pg.mouse.click(geo['l'] + pot['px'] / geo['cw'] * geo['w'], geo['t'] + pot['py'] / geo['ch'] * geo['h'])
            pg.wait_for_timeout(350)
            pg.screenshot(path=OUT + '/s_npc_minimap_tip.png', timeout=30000)
        pg.click('#btnWorldMap'); pg.wait_for_timeout(1100)
        pg.screenshot(path=OUT + '/s_npc_worldmap.png', timeout=30000)
        pg.evaluate("()=>{ try{ document.querySelector('#worldMapModal .wm-close, #btnWorldMapClose') && document.querySelector('#worldMapModal .wm-close, #btnWorldMapClose').click(); }catch(e){} try{ window.__JIU3D__.debugCloseAll(); }catch(e){} return 1; }")
        pg.wait_for_timeout(3800)   # NPC 툴팁 자동 숨김 대기
        # 원정 모달 — 0명 접힘 / 선택 3명 / 명단 펼침 / 출발 후
        pg.evaluate("()=>{ try{ window.__JIU3D__.pickTestAddCompanions(88); }catch(e){} return 1; }")
        pg.wait_for_timeout(500); pg.evaluate(HIDE)
        pg.evaluate("()=>{ try{ document.getElementById('btnExped').click(); }catch(e){} return 1; }")
        pg.wait_for_timeout(900); pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT + '/s_exped_collapsed.png', timeout=30000)
        pg.click('#expedTopBar [data-act="exped-autofill"][data-by="power"]'); pg.wait_for_timeout(800); pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT + '/s_exped_selected.png', timeout=30000)
        pg.click('#expedRosterToggle'); pg.wait_for_timeout(800); pg.evaluate(HIDE)
        pg.evaluate("()=>{ const b=document.getElementById('sheetBody'); if(b) b.scrollTop = 120; return 1; }"); pg.wait_for_timeout(250)
        pg.screenshot(path=OUT + '/s_exped_expanded.png', timeout=30000)
        pg.evaluate("()=>{ const b=document.getElementById('sheetBody'); if(b) b.scrollTop = 0; return 1; }"); pg.wait_for_timeout(200)
        pg.click('#expedRosterToggle'); pg.wait_for_timeout(500)
        pg.click('#expedGoBtn'); pg.wait_for_timeout(1400); pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT + '/s_exped_sent.png', timeout=30000)
        res['expedAfterSend'] = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        res['errs'] = S.errs[:8]; res['bad'] = S.bad[:8]
    except Exception as e:
        import traceback; traceback.print_exc(); res['fatal'] = str(e); res['errs'] = S.errs[:8]; res['bad'] = S.bad[:8]
    finally:
        try: S.close()
        except Exception: pass
httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:1600])
json.dump(res, open(HERE + '/shots_final_v5642.json', 'w'), ensure_ascii=False, indent=1)
