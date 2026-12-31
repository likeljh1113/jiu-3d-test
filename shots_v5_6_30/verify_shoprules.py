#!/usr/bin/env python3
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_30/raw'; MP = f'{ROOT}/shots_v5_6_30/metrics_v5630.json'
M = json.load(open(MP, encoding='utf-8'))
out = {}
with sync_playwright() as p:
    httpd = start_server(port=9013); s = Session(p, port=9013, viewport=(1280, 720))
    try:
        s.boot('v5630rule'); s.pg.wait_for_timeout(1200)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugSetLumen(50000); return 1;})()")
        # 1) 섬 물약 상인 상점
        op = s.ev("(()=>{const A=window.__JIU3D__; const ok=A.v5610.openShop('ti_potion'); return {ok, st:A.v5610.shopState(), text:A.v5630.shopText()};})()")
        out['island_potion_shop'] = {'ok': op['ok'], 'text': op['text']}
        rows = s.ev("""(()=>{const box=document.getElementById('npcShopBox'); const pots=[...box.querySelectorAll('[data-ns=\"pot\"]')].length; const sc=[...box.querySelectorAll('[data-ns=\"scroll\"]')].map(b=>b.dataset.key); const secs=[...box.querySelectorAll('.ns-sec')].map(x=>x.textContent.trim().slice(0,30)); return {pots, sc, secs};})()""")
        out['island_rows'] = rows
        print('[island potion shop]', rows)
        s.pg.screenshot(path=f'{RAW}/ver_shop_island_potion.png')
        # 아린 동행 상태에서도 섬 물약 상인 주문서는 정가인지
        s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp('arin'); V.setParty([c.id]); return 1;})()")
        s.pg.wait_for_timeout(1200)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5610.openShop('ti_potion'); return 1;})()"); s.pg.wait_for_timeout(300)
        buys = {}
        for k in ['return', 'tele']:
            buys[k] = s.ev("(k=>window.__JIU3D__.v5629.buyScroll(k))(\"%s\")" % k)
        out['island_potion_scroll_buys_with_arin'] = {k: (v.get('price') if isinstance(v, dict) else v) for k, v in buys.items()}
        print('[island scroll buys w/ arin]', out['island_potion_scroll_buys_with_arin'])
        s.ev("(()=>{const A=window.__JIU3D__; try{A.v5610.closeShop();}catch(e){} return 1;})()"); s.pg.wait_for_timeout(200)
        # 2) 섬 자동 귀환 — potPause 후 같은 자리에서 주문서까지 보충 (이린 도보 생략)
        sim = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; A.v5629.killAll();
          A.v5629.setPots({red:0,hi:0,green:0,clear:0}); A.v5629.setArTargets({tele:3,ret:3,red:10,hi:5,green:2,clear:2});
          const l=A.v5628.leader(); const p0=A.v5629.pots();
          state = A.state;
          A.state.v5629Ar = { phase:'potPause', timer:0, data:{ townId:'talking_island', townMap:'island', townName:'① 태초의 마을', reason:'potion_empty', huntWorld:{x:+l.x.toFixed(2), z:+l.z.toFixed(2), map:A.state.map}, events:[], potSpot:{x:+l.x.toFixed(3), z:+l.z.toFixed(3), off:0}, scrollSpot:null, spent:0 } };
          A.state.autoReturn = A.state.autoReturn || { walkTarget:null, events:[] };
          const ev=[]; let snap=null;
          for (let i=0;i<26;i++){ const r=V.autoReturnProbe(0.1, 1); if (i===0||i===9||i===13||i===19||i===25){ ev.push({i, phase:r.phase, timer:r.timer, events:r.events.map(e=>e.type)}); } snap=r; }
          const p1=A.v5629.pots();
          return {before:{tele:p0.teleportScrolls, ret:p0.returnScrolls, pots:p0.pots}, after:{tele:p1.teleportScrolls, ret:p1.returnScrolls, pots:p1.pots, lumen:p1.lumen}, ev, final:snap};})()""")
        out['island_auto_return_one_stop'] = sim
        print('[island auto-return]', json.dumps({'ev': sim['ev'][-1], 'after': sim['after']}, ensure_ascii=False)[:400])
        # 3) 성채 주문서 상점 6종 + 지인할인 (아린 동행 상태)
        s.ev("(()=>{const A=window.__JIU3D__; return A.switchMap('silver_citadel');})()"); s.pg.wait_for_timeout(4200)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5630.openScrollShop('sc_scroll'); return 1;})()"); s.pg.wait_for_timeout(400)
        cit = s.ev("""(()=>{const box=document.getElementById('npcShopBox'); const rows=[...box.querySelectorAll('[data-ns=\"scroll\"]')].map(b=>b.dataset.key); return {rows, text: window.__JIU3D__.v5630.shopText().slice(0,240)};})()""")
        out['citadel_scroll_shop'] = cit
        print('[citadel]', json.dumps(cit['rows']), cit['text'][:120])
        M['shop_rules'] = out
        M['errs_rule'] = s.errs[:4]; M['bad_rule'] = s.bad[:4]
        print('errs', s.errs[:3], 'bad', s.bad[:3])
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()
json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
