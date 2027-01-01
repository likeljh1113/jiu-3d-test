#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 probe — ① highway(관문길) 서단 석교 통행 실측 ② 검성 스킬북 습득 실측"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
from harness5643 import sync_playwright, start_server, Session

RES = {}
httpd = start_server(8993, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8993, viewport=(1280, 720))
    pg = S.pg
    try:
        S.boot('v5643gate')
        # ── highway 서단 석교 통행 ──
        pg.evaluate("()=>window.__JIU3D__.switchMap('highway')")
        pg.wait_for_timeout(2500)
        info = pg.evaluate("""()=>{
          const A=window.__JIU3D__; const out={map:A.state.map};
          try{ out.nav = A.navInfo ? {ready:A.navInfo().ready, w:A.navInfo().w, h:A.navInfo().h, ds:A.navInfo().ds, clear:A.navInfo().clear, open:A.navInfo().openCells} : null; }catch(e){ out.navErr=String(e); }
          // 대표 좌표: 관문 초원 동쪽(u0.12,v0.90) → 서단 석교(u0.02,v0.842) → 서쪽 끝(u0.001,v0.842)
          const P=(u,v)=>A.v5621PortalWorld(u,v);
          const a=P(0.12,0.90), b=P(0.02,0.8424), c=P(0.002,0.8424);
          out.pts={a,b,c};
          out.mask={a:A.v5621MaskProbe(0.12,0.90), b:A.v5621MaskProbe(0.02,0.8424), c:A.v5621MaskProbe(0.002,0.8424)};
          try{ out.path_a_c = A.navPath(a.x,a.z,c.x,c.z); }catch(e){ out.pathErr=String(e); }
          try{ out.path_b_c = A.navPath(b.x,b.z,c.x,c.z); }catch(e){}
          // 브리지 밴드를 가로로 훑어 walk=255 폭 실측 (x 0..700 mask px)
          out.scan=[];
          for(let u of [0.002,0.02,0.05,0.08,0.09,0.10,0.11,0.12,0.14]){
            let lo=null, hi=null, cnt=0;
            for(let v=0.78; v<=0.90; v+=0.001){
              const p=A.v5621MaskProbe(u,v); if(p && p.walk!==0){ if(lo==null) lo=v; hi=v; cnt++; }
            }
            out.scan.push({u, lo:lo==null?null:+lo.toFixed(4), hi:hi==null?null:+hi.toFixed(4), n:cnt});
          }
          return out;
        }""")
        RES['highway'] = info
    except Exception as e:
        RES['exception'] = repr(e)
    finally:
        RES['errs'] = S.errs[:12]; RES['bad'] = S.bad[:12]
        S.close()
httpd.shutdown()
print(json.dumps(RES, ensure_ascii=False)[:6000])
json.dump(RES, open(HERE + '/probe_gate_passage.json', 'w'), ensure_ascii=False, indent=1)
