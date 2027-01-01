#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
        S.boot('v5643probe')
        info = pg.evaluate("""()=>{
          const A=window.__JIU3D__; const out={};
          const c = A.state && A.state.save ? A.state.save.owned[0] : null;
          out.stateKeys = Object.keys(A.state).slice(0,80);
          out.saveInfo = (function(){ try { return { n: (A.debugOwned?A.debugOwned():null) }; } catch(e){ return null; } })();
          try{ out.owned0 = (A.debugOwnedList? A.debugOwnedList() : null); }catch(e){}
          out.leaderComp = (function(){ try{ const l=A.leaderComp?A.leaderComp():null; return l; }catch(e){ return String(e); } })();
          out.api = Object.keys(A).filter(k=>/skill|book|bag|comp|hero|save/i.test(k)).slice(0,80);
          return out;
        }""")
        RES['info'] = info
        tryout = pg.evaluate("""()=>{
          const A=window.__JIU3D__; const out={}; const v=A.v5631;
          out.can = v.canLearn('karina','cleave');
          out.can2 = v.canLearn('karina','steel_vortex');
          out.learned0 = v.learnedOf('karina');
          const tests=['book_steel_vortex','book_sacred_slash','book_s_cleave','book_s_holy_slash'];
          out.rows=[];
          for(const bid of tests){
            let before=v.bookCount(bid);
            let g=null; try{ g=A.debugGiveBooks(bid,2); }catch(e){ g=String(e); }
            let afterGrant=v.bookCount(bid);
            let r=null; try{ r=v.learn('karina', bid); }catch(e){ r={thrown:String(e)}; }
            out.rows.push({bid, before, g, afterGrant, after:v.bookCount(bid), r, learned:v.learnedOf('karina').learned});
          }
          out.slots = v.slots('karina');
          out.defs = v.defs('karina');
          out.bookIds = ['cleave','dash_slash'].map(id=>{ try{ return A.v5631.catalog().filter(s=>s.id===id).map(s=>[s.id,s.bookId,s.jobText]) }catch(e){ return String(e) } });
          return out;
        }""")
        RES['tryout'] = tryout
    except Exception as e:
        RES['exception'] = repr(e)
    finally:
        RES['console_errors'] = S.errs[:30]
        RES['bad'] = S.bad[:30]
        S.close()
httpd.shutdown()
print(json.dumps(RES, ensure_ascii=False, indent=1)[:14000])
json.dump(RES, open(HERE + '/probe_skillbook.json', 'w'), ensure_ascii=False, indent=1)
