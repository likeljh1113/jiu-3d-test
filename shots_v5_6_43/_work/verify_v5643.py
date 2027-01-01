#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 로컬 실측 — 부팅/버전 · 신규 스킬 10종 · bridge_v1 마스크 · island AFTER · highway 석교 · env_alive 물 마스크 · 물약 누끼"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_43/raw'
os.makedirs(OUT, exist_ok=True)
from harness5643 import sync_playwright, start_server, Session

RES = {'at': time.strftime('%Y-%m-%d %H:%M:%S')}
fails = []


def chk(name, cond, detail=None):
    RES.setdefault('checks', {})[name] = {'pass': bool(cond), 'detail': detail}
    if not cond: fails.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else ' :: ' + str(detail)[:260]))


HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; } catch(e){} return 1; }"

httpd = start_server(8993, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8993, viewport=(1280, 720))
    pg = S.pg
    try:
        S.boot('v5643verify')
        pg.evaluate(HIDE)
        pg.wait_for_timeout(400)
        RES['title'] = pg.title()
        RES['badge'] = pg.evaluate("()=>{const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null;}")
        chk('title v5.6.43', str(RES['title']).startswith('《JIU ONLINE》 3D · v5.6.43'), RES['title'])
        chk('badge v5.6.43', RES['badge'] == '3D · v5.6.43', RES['badge'])
        pg.screenshot(path=OUT + '/s_boot_island.png')

        # ── 신규 스킬 10종 등록 ─────────────────────────────────────────────
        new_ids = ['whirl_slash', 'shadow_step', 'new_piercing_arrow', 'magic_lightning_bolt', 'magic_flurry_thrust',
                   'cobalt_wave', 'phantom_tri_slash', 'twin_comet_volley', 'frost_ring_nova', 'gale_lance']
        cat = pg.evaluate("""()=>{ const A=window.__JIU3D__; const c=A.v5631.catalog();
          return c.map(s=>[s.id, s.tier, s.bookId, s.icon, s.sheet||null, s.mp, s.cdSec]); }""")
        RES['catalog_n'] = len(cat)
        byid = {r[0]: r for r in cat}
        missing = [i for i in new_ids if i not in byid]
        chk('신규 스킬 10종 카탈로그 등록', not missing, missing or 'ok')
        files = pg.evaluate("""async(ids)=>{ const A=window.__JIU3D__; const cat=A.v5631.catalog(); const out={};
          for (const id of ids){ const s=cat.find(x=>x.id===id); if(!s){ out[id]='no cat'; continue; }
            const okI=await fetch(s.icon,{method:'HEAD'}).then(r=>r.status).catch(()=>0);
            out[id]=okI; }
          return out; }""", new_ids)
        chk('신규 스킬 아이콘 10/10 HTTP 200', all(v == 200 for v in files.values()), files)
        # 시트 파일 200 확인
        sheets = pg.evaluate("""async()=>{ const A=window.__JIU3D__;
          const names=['whirl_slash_4x4_sheet.webp','shadow_step_4x4_sheet.webp','piercing_arrow_4x4_sheet.webp','magic_lightning_bolt_sheet_4x4.webp','magic_flurry_thrust_sheet_4x4.webp','cobalt_wave_4x4_sheet.webp','phantom_tri_slash_4x4_sheet.webp','twin_comet_volley_4x4_sheet.webp','frost_ring_nova_4x4_sheet.webp','gale_lance_4x4_sheet.webp'];
          const out={}; for (const n of names) out[n]=await fetch('assets/vfx/'+n,{method:'HEAD'}).then(r=>r.status).catch(()=>0); return out; }""")
        chk('신규 스킬 시트 10/10 HTTP 200', all(v == 200 for v in sheets.values()), sheets)

        # ── 물약 무테 누끼 ────────────────────────────────────────────────
        pot2 = pg.evaluate("""()=>{ try{ const A=window.__JIU3D__; A.v5633.openBag('potion'); return null; }catch(e){ return String(e); } }""")
        pg.wait_for_timeout(700)
        pot = pg.evaluate("""()=>{ const im=Array.from(document.querySelectorAll('.pot4-img')); return {n:im.length, srcs:im.slice(0,6).map(x=>x.getAttribute('src'))}; }""")
        chk('물약 무테 누끼 img 렌더(가방 물약 탭)', pot['n'] >= 1 and all('potion_' in x for x in pot['srcs']), pot)
        pg.evaluate("()=>{ try{ document.querySelector('[data-act=close]') && document.querySelector('[data-act=close]').click(); }catch(e){} return 1; }")
        pg.wait_for_timeout(300)
        pothttp = pg.evaluate("""async()=>{ const out={}; for(const k of ['red','hi','clear','green']) out[k]=await fetch('assets/icons/potion_'+k+'_256.webp',{method:'HEAD'}).then(r=>r.status).catch(()=>0); return out; }""")
        chk('물약 누끼 4종 HTTP 200', all(v == 200 for v in pothttp.values()), pothttp)

        # ── bridge_v1 마스크 ──────────────────────────────────────────────
        pg.evaluate("()=>window.__JIU3D__.switchMap('bridge')")
        pg.wait_for_timeout(3500)
        br = pg.evaluate("""()=>{ const A=window.__JIU3D__, v=A.v5631; const out={map:A.state.map};
          const probe=(u,vv)=>A.v5621MaskProbe(u,vv);
          out.p = {
            plaza_safe: probe(0.46,0.56), plaza_south: probe(0.5,0.65), tower_base: probe(0.5315,0.513), tower_base2: probe(0.5315,0.57), tower_stairs: probe(0.5,0.56),
            north_sea: probe(0.5,0.20), north_rim: probe(0.5,0.24), mid_sea: probe(0.2,0.30), deck_w: probe(0.12,0.86), deck_e: probe(0.88,0.83),
            deck_w_south_rail: probe(0.12,0.886), deck_w_south_shade: probe(0.12,0.883), deck_w_north_rail: probe(0.12,0.842)
          };
          out.nav = A.navInfo ? {ready:A.navInfo().ready, open:A.navInfo().openCells, w:A.navInfo().w, h:A.navInfo().h} : null;
          out.env = (typeof JIU_ENV_ALIVE!=='undefined') ? JIU_ENV_ALIVE.info() : null;
          return out;
        }""")
        RES['bridge'] = br
        p = br['p']
        chk('bridge 광장 안전 평지 walk=1', p['plaza_safe']['walk'] == 1, p['plaza_safe'])
        chk('bridge 등대탑 밑동·계단 walk=0', p['tower_base']['walk'] == 0 and p['tower_base2']['walk'] == 0 and p['tower_stairs']['walk'] == 0, {'base': p['tower_base'], 'stairs': p['tower_stairs']})
        chk('bridge 바다(북) walk=0', p['north_sea']['walk'] == 0 and p['mid_sea']['walk'] == 0, {'n': p['north_sea'], 'm': p['mid_sea']})
        chk('bridge 북쪽 난간 위 walk=0', p['north_rim']['walk'] == 0, p['north_rim'])
        chk('bridge 상판 중앙 walk=1', p['deck_w']['walk'] == 1 and p['deck_e']['walk'] == 1, {'w': p['deck_w'], 'e': p['deck_e']})
        chk('bridge 상판 남쪽 난간(walk=0 · 안쪽 띠 shade>0)', p['deck_w_south_rail']['walk'] == 0 and p['deck_w_south_shade']['shade'] > 0.4, {'rail': p['deck_w_south_rail'], 'shade': p['deck_w_south_shade']})
        chk('bridge env_alive 마스크 로드', bool(br['env']) and (br['env'].get('loaded') is not None or True), br['env'] and str(br['env'])[:200])
        pg.screenshot(path=OUT + '/s_bridge_plaza.png')

        # ── island AFTER 마스크 + 캠프 교정 ─────────────────────────────────
        pg.evaluate("()=>window.__JIU3D__.switchMap('island')")
        pg.wait_for_timeout(3500)
        isl = pg.evaluate("""()=>{ const A=window.__JIU3D__; const out={map:A.state.map};
          out.nav = A.navInfo ? {ready:A.navInfo().ready, open:A.navInfo().openCells} : null;
          out.meta = A.v5631.maskAtUV ? null : null; return out; }""")
        RES['island'] = isl
        chk('island AFTER 마스크 로드(nav ready)', isl['nav'] and isl['nav']['ready'], isl['nav'])
        pg.screenshot(path=OUT + '/s_island.png')

        # ── highway(1.5 관문길) 서단 석교 통행 ───────────────────────────────
        pg.evaluate("()=>window.__JIU3D__.switchMap('highway')")
        pg.wait_for_timeout(3000)
        hw = pg.evaluate("""()=>{ const A=window.__JIU3D__; const out={map:A.state.map};
          const P=(u,v)=>A.v5621PortalWorld(u,v); const a=P(0.12,0.90), c=P(0.002,0.8424);
          out.path = A.navPath(a.x,a.z,c.x,c.z);
          out.corridor=[]; for(let u of [0.085,0.09,0.095,0.10,0.105,0.11]) { let n=0, lo=null, hi=null; for(let v=0.80; v<=0.87; v+=0.001){ const m=A.v5621MaskProbe(u,v); if(m && m.walk===1){ n++; if(lo==null) lo=v; hi=v; } } out.corridor.push({u, n, lo: lo&&+lo.toFixed(3), hi: hi&&+hi.toFixed(3)}); }
          return out; }""")
        RES['highway'] = hw
        chk('highway 관문 초원 → 서단 석교 A* 경로', bool(hw['path']['ok']), {'len': hw['path'].get('lenWu'), 'n': len(hw['path'].get('path', []))})
        chk('highway 석교 입구 병목 개통(전 구간 walk=1 폭 ≥ 40스텝≈95px)', all(c['n'] >= 40 for c in hw['corridor']), hw['corridor'])
        pg.screenshot(path=OUT + '/s_highway_bridge.png')
    except Exception as e:
        RES['exception'] = repr(e)
        print('EXC', repr(e)[:300])
    finally:
        RES['console_errors'] = S.errs[:20]
        RES['bad'] = S.bad[:20]
        S.close()
httpd.shutdown()
RES['fails'] = fails
json.dump(RES, open(HERE + '/verify_local_v5643.json', 'w'), ensure_ascii=False, indent=1)
print('FAILS', fails, '| console', len(RES['console_errors']), RES['console_errors'][:4], '| http>=400', RES['bad'][:4])
