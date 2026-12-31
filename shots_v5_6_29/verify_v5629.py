#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.29 로컬 검증 — 모든 plan 항목 + steering 2건 실측 · raw 스크린샷 · metrics_v5629.json"""
import sys, json, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_29/raw'; os.makedirs(RAW, exist_ok=True)
M = {}

MSJS = """(()=>{
  const out = [];
  for (const id of ['miniStatus','miniStatusComp']) {
    const root = document.getElementById(id); if (!root) continue;
    const hidden = root.hidden || getComputedStyle(root).display === 'none';
    const R = el => { const r = el.getBoundingClientRect(); return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),r:Math.round(r.right),b:Math.round(r.bottom)}; };
    const g = id === 'miniStatus' ? document.getElementById('msSkillGrid') : document.getElementById('mscSkillGrid');
    let qs = [];
    if (g) for (const e of g.querySelectorAll('.ms-q')) { const r = e.getBoundingClientRect(); qs.push({q:e.getAttribute('data-q'),kind:e.getAttribute('data-kind'),x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)}); }
    const bars = root.querySelector('.ms-core'); const gr = g ? g.getBoundingClientRect() : null; const br = bars ? bars.getBoundingClientRect() : null;
    let square = qs.length > 0; for (const o of qs) if (Math.abs(o.w - o.h) > 0) square = false;
    let overlap = 0; for (let i=0;i<qs.length;i++) for (let j=i+1;j<qs.length;j++){ const a=qs[i], b=qs[j]; if (a.x < b.x+b.w && b.x < a.x+a.w && a.y < b.y+b.h && b.y < a.y+a.h) overlap++; }
    const barsOverlap = (gr && br) ? (gr.left < br.right - 1 && br.left < gr.right - 1 && gr.top < br.bottom - 1 && br.top < gr.bottom - 1) : false;
    out.push({ id, hidden, root:R(root), grid: g ? R(g) : null, dir: g ? getComputedStyle(g).flexDirection : null, qs, rows: qs.length? new Set(qs.map(o=>o.y)).size : 0, cols: qs.length? new Set(qs.map(o=>o.x)).size : 0, square, overlap, barsOverlap, rightOfBars: (gr && br) ? (gr.left >= br.right - 1) : null });
  }
  return { vw: innerWidth, vh: innerHeight, ms: out };
})()"""

def sec_layout():
    res = {}
    for vp in [(1280,720),(763,570)]:
        with sync_playwright() as p:
            httpd = start_server(); s = Session(p, viewport=vp); s.boot('v5629ver_ms%d' % vp[0]); s.pg.wait_for_timeout(500)
            made = s.ev("(()=>{const A=window.__JIU3D__; const m=A.v5629.makeComp('legend','bella'); const party=A.debugSetParty([m.id]); return {id:m.id, party};})()")
            s.pg.wait_for_timeout(1300)
            ms = s.ev(MSJS)
            s.pg.screenshot(path=f'{RAW}/ver_ms_{vp[0]}.png')
            s.pg.screenshot(path=f'{RAW}/ver_ms_{vp[0]}_tl.png', clip={'x':0,'y':0,'width':min(440,vp[0]),'height':min(330,vp[1])})
            # D wheel
            s.ev("(()=>{const A=window.__JIU3D__; A.debugOpenWheel(); return 1;})()"); s.pg.wait_for_timeout(700)
            m = s.ev("(()=>{const m=window.__JIU3D__.v5629.measure(); return m;})()")
            s.pg.screenshot(path=f'{RAW}/ver_wheel_{vp[0]}.png')
            # collapse summary of wheel measure
            def cnt(v): return len(v) if isinstance(v, list) else (1 if v else 0)
            wsum = {k: cnt(m.get(k)) for k in ['slotOverlaps','enhOverlaps','enhSlotOverlaps','skillSlotOverlaps','skillHitsSlot','detailHitsSlot','detailHitsSkill','detailHitsCenter','centerHitsSlot','centerHitsStats']}
            wsum['ring'] = m.get('ring'); wsum['dock'] = m.get('dock'); wsum['skills'] = m.get('skills'); wsum['center'] = m.get('center'); wsum['detail'] = m.get('detail'); wsum['skSlots'] = m.get('skSlots'); wsum['open'] = m.get('open'); wsum['ringCenterOverlay'] = m.get('ringCenterOverlay')
            res[str(vp[0])] = {'ms': ms, 'wheel': wsum, 'errs': s.errs[:5], 'bad': s.bad[:5]}
            print('layout', vp, 'ms ok', [(o['id'], o.get('rows'), o.get('cols'), o.get('square'), o.get('overlap'), o.get('rightOfBars'), o.get('hidden')) for o in ms['ms']], 'wheel keys ok', bool(wsum))
            s.close(); httpd.shutdown(); httpd.server_close()
    M['layout'] = res

def sec_potions():
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_pot'); s.pg.wait_for_timeout(500)
        m = s.ev("(()=>{const A=window.__JIU3D__; const m=A.v5629.makeComp('legend','bella'); A.debugSetParty([m.id]); return m.id;})()")
        s.pg.wait_for_timeout(1000)
        pots0 = s.ev("(()=>window.__JIU3D__.v5629.pots())()")
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.setPots({red:5,hi:3,green:2,clear:3}); A.v5629.setHpFrac('karina',0.9); A.v5629.setHpFrac('%s',0.30); return 1;})()" % m)
        red = s.ev("(()=>{const A=window.__JIU3D__; const before=A.v5629.party(); const res=A.usePotion('red'); return {before, res, after:A.v5629.party()};})()")
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.setHpFrac('karina',0.5); A.v5629.setHpFrac('%s',0.5); return 1;})()" % m)
        hi = s.ev("(()=>{const A=window.__JIU3D__; const before=A.v5629.party(); const res=A.usePotion('hi'); return {before, res, after:A.v5629.party()};})()")
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.setMp('karina',5); A.v5629.setMp('%s',5); return 1;})()" % m)
        clear = s.ev("(()=>{const A=window.__JIU3D__; const res=A.usePotion('clear'); const p0=A.v5629.pots(); const before=A.v5629.party(); const tick=A.v5629.clearTickNow(999); return {res, active:p0.clearActive, leftSec:p0.clearLeftSec, before, tick, after:A.v5629.party()};})()")
        notchk = s.ev("(()=>{const A=window.__JIU3D__; A.v5629.clearTickNow(1); return {tickT: A.v5629.pots().clearTickT, last:A.v5629.pots().lastClearTick};})()")
        green = s.ev("(()=>{const A=window.__JIU3D__; const res=A.usePotion('green'); const p=A.v5629.pots(); return {res, greenActive:p.greenActive, greenLeftSec:p.greenLeftSec};})()")
        auto = s.ev("""(()=>{const A=window.__JIU3D__; A.v5629.setPots({red:5,hi:3,green:0,clear:3}); A.v5629.setHpFrac('karina',0.40); A.v5629.setHpFrac('%s',0.40); A.setPotCfg({auto:true}); const r1=A.v5629.potionTick(0.016); const r2=A.v5629.potionTick(0.016); return {r1:r1.lastPotUse, r2:r2.lastPotUse};})()""" % m)
        M['potions'] = {'pots0': pots0, 'red': red, 'hi': hi, 'clear': clear, 'notick': notchk, 'green': green, 'auto': auto, 'errs': s.errs[:5], 'bad': s.bad[:5]}
        print('potions ok')
        s.close(); httpd.shutdown(); httpd.server_close()

def sec_panel_dialogue():
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_pn'); s.pg.wait_for_timeout(500)
        s.ev("(()=>{const A=window.__JIU3D__; const b=Array.from(document.querySelectorAll('button')).find(b=>/지휘/.test(b.textContent||'')); if(b) b.click(); return !!b;})()")
        s.pg.wait_for_timeout(800)
        pn = s.ev("""(()=>{const el=document.getElementById('ccBody'); const rst=document.getElementById('v5629Restock'); return {open: !!(el && el.offsetParent!==null), hasOnboard: !!(el && /첫 출발|출발 세팅|ob-apply|온보딩/i.test(el.innerText)), restockRows: rst?rst.querySelectorAll('[data-v5629-restock]').length:0, restockText: rst?rst.innerText.replace(/\\n/g,' ').slice(0,150):null, restockAboveCols: !!(rst && el.querySelector('.cc-cols') && rst.getBoundingClientRect().top < el.querySelector('.cc-cols').getBoundingClientRect().top)};})()""")
        s.pg.screenshot(path=f'{RAW}/ver_panel_1280.png')
        btn = s.pg.query_selector('#v5629Restock [data-v5629-restock="red"][data-dir="1"]')
        if btn: btn.click(); s.pg.wait_for_timeout(300)
        afterclick = s.ev("(()=>{const A=window.__JIU3D__; return {red: A.v5629.cmd().restockCfg.red, txt: document.getElementById('v5629Rst_red').textContent};})()")
        # dialogue
        dl = s.ev("""(()=>{const A=window.__JIU3D__; const L=window.JIU3D_LEADER_DIALOGUE_PACK, P=window.JIU3D_PARTY_DIALOGUE_PACK;
          const out=[]; for (const [kind,key] of [['leader','kill'],['leader','start'],['leader','loot'],['leader','crisis']]) { try { const r=A.v5629.bubble(kind, key); out.push({kind, key, who:r.who, text:(r.lastText||'').slice(0,60), src: r.last && (r.last.src||r.last.pack)||null}); } catch(e){ out.push({kind, key, err:String(e)}); } }
          return {Lmeta:{lines:L.meta.totalLines, heroes:L.meta.counts&&L.meta.counts.heroes, personas:L.meta.counts&&L.meta.counts.personas, heroCounts:L.meta.heroCounts, situations:L.meta.situations}, Pmeta:{lines:P.meta.totalLines, cats:Object.keys(P.meta.categories||P.meta.counts||{})}, out};})()""")
        bcss = s.ev("(()=>window.__JIU3D__.v5629.bubbleCss())()")
        M['panel'] = {'panel': pn, 'afterClick': afterclick}
        M['dialogue'] = {'meta': dl, 'bubbleCss': bcss, 'errs': s.errs[:5], 'bad': s.bad[:5]}
        print('panel', json.dumps(pn, ensure_ascii=False)[:300]); print('bubbleCss', json.dumps(bcss, ensure_ascii=False)[:400])
        s.close(); httpd.shutdown(); httpd.server_close()

def sec_scroll_boss():
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_scr'); s.pg.wait_for_timeout(500)
        isl = s.ev("(()=>window.__JIU3D__.v5629.scrollShop('talking_island'))()")
        s.ev("(()=>{const A=window.__JIU3D__; return A.switchMap('silver_citadel');})()"); s.pg.wait_for_timeout(2500)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.killAll(); A.debugSetLumen(200000); return 1;})()")
        info = s.ev("(()=>{const A=window.__JIU3D__; return {npcs:A.v5610.townNpcs(), shop:A.v5629.scrollShop('silver_citadel')};})()")
        op = s.ev("(()=>{const A=window.__JIU3D__; const ok=A.v5610.openShop('sc_scroll'); return {ok, st:A.v5610.shopState()};})()")
        s.pg.wait_for_timeout(500)
        s.pg.screenshot(path=f'{RAW}/ver_scrollshop_1280.png')
        btn = s.pg.query_selector('#npcShopBox [data-ns="scroll"][data-key="tele"]')
        if btn: btn.click(); s.pg.wait_for_timeout(400)
        buys = {}
        for k in ['return','tele','armor','stone','jewel','weapon']:
            buys[k] = s.ev("(k=>window.__JIU3D__.v5629.buyScroll(k))(\"%s\")" % k)
        pots = s.ev("(()=>window.__JIU3D__.v5629.pots())()")
        boss = s.ev("(()=>{const A=window.__JIU3D__; const out={}; for (const k of ['morgas_boss','kartoon','goblin_chieftain','goblin_warchief','lighthouse_keeper','bugbear_warlord','morgana_boss','king_bugbear','grove_warden_boss','death_knight','balrog']) out[k]=A.v5629.bossLevel(k); return out;})()")
        # spawn a boss to confirm lastBossLevel & atk preserved
        sb = s.ev("(()=>{const A=window.__JIU3D__; A.v5629.killAll(); A.debugTeleportZone('mushroom'); return 1;})()"); s.pg.wait_for_timeout(600)
        sp = s.ev("(()=>{const A=window.__JIU3D__; const l=A.v5628.leader(); const r=A.v5629.spawnExact('morgas_boss', l.x+2.0, l.z+0.2); return {r, last:A.v5629.lastBossLevel()};})()")
        consts = s.ev("(()=>{const A=window.__JIU3D__; const i=A.v5629.info(); return {consts:i.consts, dialoguePacks:i.dialoguePacks, traits:i.traits, npc:i.npc, morgas:i.morgas, assets:i.assets};})()")
        pt = s.ev("(()=>{const el=document.getElementById('portalTag'); if(!el) return {exists:false}; return {exists:true, z: getComputedStyle(el).zIndex};})()")
        M['scroll'] = {'islandShop': isl, 'citadelNpc': info.get('npcs'), 'citadelShop': info.get('shop'), 'open': op, 'buys': buys, 'after': {'lumen': pots.get('lumen'), 'tele': pots.get('teleportScrolls'), 'ret': pots.get('returnScrolls'), 'scrolls': pots.get('scrolls'), 'stones': pots.get('stones')}, 'errs': s.errs[:5], 'bad': s.bad[:5]}
        M['boss'] = {'table': boss, 'spawned': sp, 'portalTagZ': pt}
        M['consts'] = consts
        print('scroll ok buys', {k: (v.get('price') if isinstance(v,dict) else v) for k,v in buys.items()})
        print('boss spawn', json.dumps(sp, ensure_ascii=False)[:260]); print('portalTag', pt)
        s.close(); httpd.shutdown(); httpd.server_close()

if __name__ == '__main__':
    sec_layout(); sec_potions(); sec_panel_dialogue(); sec_scroll_boss()
    json.dump(M, open(f'{ROOT}/shots_v5_6_29/metrics_v5629.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
    print('WROTE metrics_v5629.json')
