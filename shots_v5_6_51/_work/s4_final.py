import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    # ── A: 여정 휠 전체 잠금 + 절전 재부팅 no-AA ──
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('s4a'); ev = s.ev
        s.pg.wait_for_timeout(1000)
        out['wheel'] = ev("""(async()=>{const A=window.__JIU3D__; const o={lv1:{locked:0,total:0,sample:[]}};
          const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
          A.debugSetLevel(1); A.v5638.openRumor(); await sleep(1300);
          const ab=document.getElementById('rwAllBtn'); if(ab) ab.click(); await sleep(500);
          const cur=A.v5638.rumorWheel(); const n=(cur&&cur.count)||0; o.lv1.total=n;
          for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||'').replace(/\\s+/g,' '); const btn=document.querySelector('#rumorWheel .jw-act');
            if (/🔒 Lv\\./.test(txt)) { o.lv1.locked++; if (o.lv1.sample.length<3) o.lv1.sample.push({i,txt:txt.slice(0,150),disabled:!!(btn&&btn.disabled)}); } }
          for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||''); if (/🔒 Lv\\./.test(txt)) { A.v5638.rumorAct('fight', true); o.lv1.act={lastAct:A.v5638.rumorWheel().lastAct||null, lock:A.state.lastV5651Lock||null, map:A.state.map}; break; } }
          A.debugSetLevel(20); let l20=0; for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||''); if (/🔒 Lv\\./.test(txt)) l20++; }
          o.lv20locked=l20; A.v5638.closeRumor();
          // 발도장 미방문 순간이동 버튼 표시 (Lv20 · 방문한 맵 = island 만)
          A.debugSetLevel(20); A.v5638.openRumor(); await sleep(500);
          let unv=0; for (let i=0;i<Math.min(n,58);i++){ A.v5638.goRumor(i); const txt=((document.getElementById('rwCard')||{}).innerText||''); if (/🔒 미방문/.test(txt)) unv++; }
          o.lv20unvisitedBtn=unv; A.v5638.closeRumor();
          // 절전 설정 → 재부팅 시 no-AA 컨텍스트 + 절전 상태
          A.v5651.gfx.set('sleep'); await sleep(300);
          return o;})()""")
        s.pg.reload(wait_until='domcontentloaded')
        s.pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        s.ev("(n)=>window.__JIU3D__.enterGame(n)", 's4a-reload')
        s.pg.wait_for_timeout(500)
        if s.ev("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): s.pg.click('#btnNameStart')
        s.pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        s.pg.wait_for_timeout(800)
        for _ in range(20):
            if not s.ev("window.__JIU3D__.trailerInfo().open"): break
            s.ev("window.__JIU3D__.debugTrailerSkip()"); s.pg.wait_for_timeout(200)
        out['sleepBoot'] = s.ev("({glMode: (typeof window.__glMode!=='undefined'? window.__glMode : null), choice: window.__JIU3D__.v5651.info().gfxChoice, gfx: window.__JIU3D__.v5651.gfx.runtime(), errs:(window.__errors||[]).length})")
        s.ev("window.__JIU3D__.v5651.gfx.set('auto')")
        out['errsA']=list(s.errs)[:6]; out['badA']=list(s.bad)[:6]
    finally:
        s.close()
    # ── B/C: perf 비교 (패치 vs v5.6.50 기준본) — 같은 절차 ──
    def perf_run(pw, name, url):
        s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
        try:
            s.pg.goto(url, wait_until='domcontentloaded')
            s.pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            s.pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", name)
            s.pg.wait_for_timeout(500)
            if s.pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): s.pg.click('#btnNameStart')
            s.pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            s.pg.wait_for_timeout(800)
            for _ in range(20):
                if not s.pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
                s.pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); s.pg.wait_for_timeout(200)
            r = s.ev("""(async()=>{const sleep=(ms)=>new Promise(r=>setTimeout(r,ms)); const A=window.__JIU3D__; const o={};
              A.setAuto(false); A.debugNoSpawn(false); A.debugSetLevel(14);
              A.v5644.tpUV(0.5,0.62); await sleep(1500);
              A.debugFillSpawns();
              for (let k=0;k<8;k++){ await sleep(700); A.debugFillSpawns(); }
              await sleep(1500);
              const st=A.getStats(); o.enemies=(A.v5651? A.v5651.state().enemies : A.state.enemies || null);
              o.enemyList=(st.enemyList||[]).length; o.visUnits=(st.visibleUnits||[]).length;
              o.rendererInfo=st.rendererInfo; o.fps=st.fps; o.frames=st.frames;
              if (A.v5651) { const p=A.v5651.info().perf; o.vis=p.visibleEnemies; o.en=p.enemies; o.mixers=p.mixers; }
              return o;})()""")
            out[name] = r
            out[name+'_errs'] = list(s.errs)[:4]
        finally:
            s.close()
    perf_run(pw, 'perf_new', 'http://127.0.0.1:8998/index.html')
    perf_run(pw, 'perf_base', 'http://127.0.0.1:8998/_base_v5650.html')
json.dump(out, open('s4_final_out.json','w'), ensure_ascii=False, indent=1)
print('S4 DONE')
