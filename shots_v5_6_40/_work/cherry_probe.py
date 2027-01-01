#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2919 벚꽃 초원 이상현상 재현 — cherry_path 중앙에서 AUTO 전투 20초 · 스샷 + 큰 타원형 DOM/캔버스 오버레이 탐침"""
import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harness5640 import sync_playwright, start_server, Session
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_40/raw'; PORT = 8973
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; } catch(e){} return 1; }"

def main():
    res = {}
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1280, 720)); pg = s.pg
        try:
            s.boot('cherry40')
            pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')")
            pg.wait_for_timeout(3000)
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }")
            pg.wait_for_timeout(1500)
            pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
            pg.wait_for_timeout(9000)
            pg.evaluate(HIDE); pg.screenshot(path=OUT + '/c_repro_t9.png', timeout=30000)
            pg.wait_for_timeout(9000)
            pg.evaluate(HIDE); pg.screenshot(path=OUT + '/c_repro_t18.png', timeout=30000)
            info = pg.evaluate("""()=>{ const A=window.__JIU3D__; const st=A.state; const b=st.island.bg||{};
              const ts=A.tileStreamInfo? A.tileStreamInfo():null;
              const lg=A.leaderPos? A.leaderPos(): (A.manualInfo? A.manualInfo().leader:null);
              return {map:st.map, bg:{kx:b.kx,bgW:b.bgW,bgH:b.bgH,scaleX:b.scaleX}, tiles: ts? {cols:ts.cols,rows:ts.rows,resident:ts.resident,wanted:ts.wanted,failed:ts.failed,tileErrors:ts.tileErrors,fallbackVisible:ts.fallbackVisible,loads:ts.loads,evictions:ts.evictions}:null,
                leader: lg, enemies: (A.enemyList? A.enemyList(): null)}; }""")
            res['info'] = info
            # big ellipse DOM scan
            dom = pg.evaluate("""()=>{ const out=[]; const els=document.querySelectorAll('body *');
              for (const el of els){ const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden') continue; const r=el.getBoundingClientRect(); if(r.width<90||r.height<60) continue;
                const br=cs.borderRadius||''; const isEll=(br.includes('50%')||parseFloat(br)>=Math.min(r.width,r.height)*0.3); const bgc=cs.backgroundColor; if(!isEll) continue; if(bgc && bgc!=='rgba(0, 0, 0, 0)' && bgc!=='transparent') out.push({id:el.id, cls:(el.className||'').toString().slice(0,50), w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.left), y:Math.round(r.top), bg:bgc, op:cs.opacity, z:cs.zIndex}); }
              return out.slice(0,25); }""")
            res['ellipseDom'] = dom
        finally:
            s.close(); httpd.shutdown()
    res['errs'] = s.errs[:8]; res['bad'] = s.bad[:8]
    print(json.dumps(res, ensure_ascii=False)[:3000])
    json.dump(res, open(HERE + '/cherry_probe.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
