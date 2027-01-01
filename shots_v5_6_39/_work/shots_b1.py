#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 보드용 컷 — 거미굴 B1: 스폰 몹 무리 + 준보스(고치 추적자) (전투 중 실제 화면)."""
import sys, os, json, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, start_server, Session
raw = ROOT + '/shots_v5_6_39/raw'; PORT = 8973
hide = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const b=document.getElementById('xrTravelHud'); if(b) b.style.opacity='0'; } catch(e){} return 1; }"
which = os.environ.get('WHICH', 'all')
with sync_playwright() as p:
    httpd = start_server(PORT, ROOT)
    s = Session(p, port=PORT, viewport=(1440, 810))
    pg = s.pg; ev = pg.evaluate
    def shot(name):
        ev(hide); pg.wait_for_timeout(60)
        for i in range(5):
            try: pg.screenshot(path=f'{raw}/{name}.png', timeout=30000); print('SHOT', name, flush=True); return True
            except Exception as e: print('RETRY', i, str(e)[:60], flush=True); pg.wait_for_timeout(700)
        return False
    def until(js, n=90, ms=250):
        for _ in range(n):
            pg.wait_for_timeout(ms)
            try:
                if ev(js): return True
            except Exception: pass
        return False
    try:
        s.boot('shotsB1')
        ev("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1; }")
        pg.wait_for_timeout(500)
        ev("()=>{ for(let i=0;i<40;i++){ const d=window.__JIU3D__.v5632.dungeon(); if(d.leaderLv>=36) break; window.__JIU3D__.debugLevelUp(1); } return 1; }")
        pg.wait_for_timeout(300)
        ev("()=>{ window.__JIU3D__.v5639.enter(1, 'spider'); return 1; }")
        until("()=>{const A=window.__JIU3D__; return A.state.map==='spider_b1' && !A.state.fadeActive && A.v5639.state().maskState==='loaded'; }")
        pg.wait_for_timeout(1500)
        if which in ('all', 'mob'):
            ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
            ok = until("()=>{ const sc=window.__JIU3D__.v5639.enemyScreen(); return sc.filter(e=>!e.contBoss && e.scr && e.scr[0]>140 && e.scr[0]<1300 && e.scr[1]>90 && e.scr[1]<700).length>=2 && window.__JIU3D__.v5639.state().enemies.length>=6; }", 90, 250)
            pg.wait_for_timeout(350)
            print('mob ready', ok, flush=True)
            shot('v5639_spider_b1_mobs')
            ev("()=>{ window.__JIU3D__.state.noSpawn=true; return 1; }")
        if which in ('all', 'boss'):
            ev("()=>window.__JIU3D__.v5639.teleportUV(0.6250, 0.4740)")
            pg.wait_for_timeout(1200)
            ev("()=>{ window.__JIU3D__.state.noSpawn=false; return 1; }")
            ok = until("()=>{ const v=window.__JIU3D__.v5639; const st=v.state(); const sc=v.enemyScreen().filter(e=>e.contBoss); return st.contBoss.slots.length>0 && st.contBoss.slots[0].alive && sc.length>0 && sc[0].scr && sc[0].scr[0]>150 && sc[0].scr[0]<1290 && sc[0].scr[1]>80 && sc[0].scr[1]<700; }", 100, 250)
            pg.wait_for_timeout(900)
            print('boss ready', ok, json.dumps(ev("()=>window.__JIU3D__.v5639.enemyScreen()")[:4], ensure_ascii=False)[:400], flush=True)
            shot('v5639_spider_b1_boss')
        print('done', flush=True)
    except Exception:
        traceback.print_exc()
    finally:
        try: s.close()
        except Exception: pass
        try: httpd.shutdown()
        except Exception: pass
