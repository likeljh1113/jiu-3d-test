#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 검증 B: P0 #88578 실제 기사 스킬(강철 소용돌이) 상속→해제·시전차단 실측 · 스킬 도감 정렬 · 세아 5막 ·
   백은/태초 NPC 50% 풀하이트 바스트업 + 미니맵 라벨 · 포탈 +6h 실이동 · 터치 가로막힘."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5648 import start_server, Session
from playwright.sync_api import sync_playwright

OUT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_48'
W = OUT + '/_work'
R = {'steps': []}
srv = start_server(8998)


def step(name, fn):
    try:
        v = fn()
        if isinstance(v, (bytes, bytearray)): v = {'saved': len(v)}
        R[name] = v; R['steps'].append('ok:' + name); return v
    except Exception as e:
        R[name] = {'STEP_ERR': str(e)[:300]}; R['steps'].append('ERR:' + name + ':' + str(e)[:140]); return None


SHOP_DOM_JS = r"""(()=>{
  const m=document.getElementById('npcShopModal'), box=document.getElementById('npcShopBox');
  if(!m||!box) return null;
  const img=box.querySelector('.ns-npc-img'); const npcW=box.querySelector('.ns-npc'); const main=box.querySelector('.ns-main'); const body=box.querySelector('.ns-body');
  const R=el=>{ if(!el) return null; const r=el.getBoundingClientRect(); return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),right:Math.round(r.right),bottom:Math.round(r.bottom)}; };
  const boxR=R(box), imgR=R(img), npcR=R(npcW), mainR=R(main), bodyR=R(body);
  const vw=innerWidth, vh=innerHeight;
  return {open:!m.hidden, vw, vh, box:boxR, npc:npcR, img:imgR, main:mainR, body:bodyR,
    imgNat: img?{nw:img.naturalWidth, nh:img.naturalHeight, complete:img.complete, src:img.getAttribute('src')}:null,
    imgCovers: imgR? (imgR.y <= 1 && imgR.bottom >= vh-1 && Math.abs((imgR.x+imgR.w/2) - vw*0.25) < vw*0.08) : false,
    leftHalf: !!(npcR && Math.abs(npcR.w - vw/2) <= 2 && Math.abs(npcR.h - vh) <= 2),
    rightHalf: !!(mainR && Math.abs(mainR.w - vw/2) <= 2 && mainR.x >= vw/2 - 2 && mainR.h >= vh - 2),
    bodyVisibleH: bodyR? bodyR.h : 0,
    overlap: !!(mainR && npcR && mainR.x < npcR.right - 2),
    text: box.innerText.replace(/\s+/g,' ').slice(0,220)};
})()"""

with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5648B')

        # ── P0 #88578: 검성에게 실제 기사 스킬(강철 소용돌이 등) 습득 → 세아 전환 → 즉시 해제 + 시전 차단
        step('p0_grant', lambda: s.ev("window.__JIU3D__.v5631.grantAll()"))
        step('p0_learn_knight', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const out={};
          const books=['book_steel_vortex','book_sacred_slash','book_fate_cut','book_judgment_drop','book_s_strike'];
          for(const b of books) out[b]=A.v5631.learn('karina', b);
          out.defs=A.v5631.defs('karina'); out.slots=A.v5631.slots('karina').map(x=>({id:x.id,name:x.name,kind:x.kind})); return out;})()"""))
        step('p0_before_shot', lambda: s.pg.screenshot(path=W + '/b00_knight_before_sea_1280.png'))
        step('p0_applySea', lambda: s.ev("window.__JIU3D__.v5647.leader.applySea()"))
        s.pg.wait_for_timeout(2000)
        step('p0_after_audit', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        step('p0_after_defs', lambda: s.ev("window.__JIU3D__.v5631.defs('karina')"))
        step('p0_after_slots', lambda: s.ev("window.__JIU3D__.v5631.slots('karina').map(x=>({id:x.id,name:x.name,kind:x.kind}))"))
        step('p0_purge', lambda: s.ev("(()=>{const p=(window.__JIU3D__.state||{}).v5648Purge||window.__v5648Purge||null; return p?{removedN:p.removedN, shared:p.removed.shared, hero:p.removed.hero, ks:p.removed.ks, by:p.by, cls:p.cls}:null;})()"))
        step('p0_stash', lambda: s.ev("(()=>{try{const st=(window.__JIU3D__.v5648.stash?window.__JIU3D__.v5648.stash():null); return st;}catch(e){return {err:String(e)};}})()"))
        # 시전 차단: 안전구역 밖(적 옆)으로 이동 후 castNow('steel_vortex')
        step('p0_cast', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const ep=A.v5647.enemyPick?A.v5647.enemyPick():null; if(!ep) return {error:'no_enemy'};
          try{ A.v5630.warp(ep.x+0.4, ep.z); }catch(e){}
          const before={id:ep.id, kind:ep.kind, hp:ep.hp, x:ep.x, z:ep.z};
          const r=A.v5631.castNow('karina','steel_vortex');
          const after=A.v5647.enemyPick?A.v5647.enemyPick(ep.kind):null;
          return {enemy:before, cast:r, lastCast:A.v5631.lastCast(), blocked:(A.state||{}).v5648BlockedCast||null, enemyAfter:after};})()"""))
        step('p0_audit_passin60', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        step('p0_back_to_town', lambda: s.ev("(()=>{const A=window.__JIU3D__; try{ A.switchMap('island'); }catch(e){} return true;})()"))
        s.pg.wait_for_timeout(2200)

        # ── 스킬 도감 정렬 (장비 휠 → 상세 → 코드덱스)
        step('codex_open', lambda: s.ev("(()=>{const A=window.__JIU3D__; A.debugOpenWheel(); A.debugWheelHover('weapon'); return true;})()"))
        s.pg.wait_for_timeout(600)
        step('codex_mine', lambda: s.ev("""(()=>{const A=window.__JIU3D__; A.v5631.setTier('mine'); const rows=[...document.querySelectorAll('#v5631Codex .v5631-row')].map(r=>({g:r.getAttribute('data-v5648-g'), id:r.getAttribute('data-v5631-skill'), txt:r.querySelector('.v5631-rn')?r.querySelector('.v5631-rn').textContent.trim():''}));
          const heads=[...document.querySelectorAll('#v5631Codex .v5648-group')].map(h=>h.textContent.trim()); const cs=document.querySelector('#v5631Codex'); return {heads, rowsN:rows.length, seq:rows.map(r=>r.g).join(''), sample:rows.slice(0,18), codexText:(cs?cs.innerText.replace(/\\s+/g,' ').slice(0,360):null)};})()"""))
        step('codex_shot', lambda: s.pg.screenshot(path=W + '/b01_codex_mine_ksj_1280.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); s.pg.wait_for_timeout(300)

        # ── 스토리 도감 — 세아 5막 (스크롤 아래)
        s.ev("window.__JIU3D__.debugOpenSheet('story')"); s.pg.wait_for_timeout(600)
        step('story_lore', lambda: s.ev("""(()=>{const body=document.getElementById('sheetBody'); if(body) body.scrollTop=body.scrollHeight; const tx=body?body.innerText.replace(/\\s+/g,' '):''; const i=tx.indexOf('안개숲이 키운 아이'); return {hasTitle:i>=0, acts:(tx.slice(i>=0?i:0).match(/[1-5]막/g)||[]).slice(0,8), snippet: i>=0?tx.slice(i, i+420):null};})()"""))
        s.pg.wait_for_timeout(500)
        step('story_shot', lambda: s.pg.screenshot(path=W + '/b02_story_sea_lore_1280.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); s.pg.wait_for_timeout(300)

        # ── 백은의 성채: 미니맵 라벨 + NPC 4인 상점
        s.ev("(()=>{window.__JIU3D__.switchMap('silver_citadel'); return 1;})()")
        s.pg.wait_for_timeout(2600)
        step('silver_label_out', lambda: s.ev("(()=>{const A=window.__JIU3D__; try{A.v5639.teleportUV(0.15,0.50);}catch(e){} return 'moved';})()"))
        s.pg.wait_for_timeout(700)
        step('silver_label_out_txt', lambda: s.ev("({mm:(document.getElementById('mmLabelName')||{}).textContent, aria:(document.getElementById('minimapWrap')||{}).getAttribute('aria-label'), title:document.title})"))
        s.ev("(()=>{window.__JIU3D__.v5639.teleportUV(0.50,0.45); return 1;})()")
        s.pg.wait_for_timeout(800)
        step('silver_label_city', lambda: s.ev("({mm:(document.getElementById('mmLabelName')||{}).textContent, aria:(document.getElementById('minimapWrap')||{}).getAttribute('aria-label'), title:document.title, zone:(window.__JIU3D__.debugLeaderUV()||{}).zone})"))
        step('silver_shot', lambda: s.pg.screenshot(path=W + '/b03_silver_city_label_1280.png'))
        step('silver_npcs', lambda: s.ev("window.__JIU3D__.v5610.townNpcs()"))
        # 4인 상점 순회 (1280)
        for i, role in enumerate(['sc_potion', 'sc_skillbook', 'sc_scroll', 'sc_weapon']):
            step('open_' + role, lambda role=role: s.ev("(()=>{const A=window.__JIU3D__; const list=A.v5610.townNpcs().list; const n=list.find(x=>x.id===%s||x.role===%s); const r=n?A.v5610.openShop(n.id):false; return {opened:r, id:n?n.id:null, name:n?n.name:null};})()" % (repr(role), repr(role))))
            s.pg.wait_for_timeout(700)
            step('dom_' + role, lambda: s.ev(SHOP_DOM_JS))
            step('shot_' + role, lambda role=role: s.pg.screenshot(path=W + '/b04_shop_' + role + '_1280.png'))
            s.ev("window.__JIU3D__.v5610.closeShop()"); s.pg.wait_for_timeout(250)
        # Fold8 730×420: 물약(엘레나) · 주문서(이린)
        s.pg.set_viewport_size({'width': 730, 'height': 420}); s.pg.wait_for_timeout(900)
        for role in ['sc_potion', 'sc_scroll']:
            step('open730_' + role, lambda role=role: s.ev("(()=>{const A=window.__JIU3D__; const list=A.v5610.townNpcs().list; const n=list.find(x=>x.id===%s||x.role===%s); return n?A.v5610.openShop(n.id):false;})()" % (repr(role), repr(role))))
            s.pg.wait_for_timeout(700)
            step('dom730_' + role, lambda: s.ev(SHOP_DOM_JS))
            step('shot730_' + role, lambda role=role: s.pg.screenshot(path=W + '/b05_shop_' + role + '_730x420.png'))
            s.ev("window.__JIU3D__.v5610.closeShop()"); s.pg.wait_for_timeout(250)

        # ── 포탈 +6h 실이동: highway 동단(1.0, 0.5229) → silver 서단(0.0292, 0.5229)
        s.ev("(()=>{window.__JIU3D__.switchMap('highway'); return 1;})()"); s.pg.wait_for_timeout(2400)
        step('portal_highway', lambda: s.ev("(()=>{const A=window.__JIU3D__; const r=A.v5639.portalGo(1.0, 0.5229, true); return {go:r, map:A.state.map};})()"))
        s.pg.wait_for_timeout(3200)
        step('portal_arrive', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const uv=A.debugLeaderUV?A.debugLeaderUV():null; return {map:A.state.map, uv:uv, lastPortal:A.state.lastContPortal||null, lastArrive:A.state.lastContArrive||null};})()"""))
        step('portal_shot', lambda: s.pg.screenshot(path=W + '/b06_portal_arrive_silver_west_730x420.png'))

        # ── 태초의 섬: NPC 3인 개명 + 물약상점 주문서 2종 + 망각 정리
        s.pg.set_viewport_size({'width': 1280, 'height': 720}); s.pg.wait_for_timeout(600)
        s.ev("(()=>{window.__JIU3D__.switchMap('island'); return 1;})()"); s.pg.wait_for_timeout(2600)
        step('island_npcs', lambda: s.ev("window.__JIU3D__.v5610.townNpcs()"))
        step('open_ti_potion', lambda: s.ev("(()=>{const A=window.__JIU3D__; const list=A.v5610.townNpcs().list; const n=list.find(x=>x.role==='potion'||x.id.indexOf('ti_')===0&&x.role==='potion')||list[0]; return {n, opened:n?A.v5610.openShop(n.id):false};})()"))
        s.pg.wait_for_timeout(700)
        step('dom_ti_potion', lambda: s.ev(SHOP_DOM_JS))
        step('shot_ti_potion', lambda: s.pg.screenshot(path=W + '/b07_shop_island_potion_1280.png'))
        s.ev("window.__JIU3D__.v5610.closeShop()"); s.pg.wait_for_timeout(250)
        # Thy island scroll: 주문서 상점이 섬에도 있는지 role 로 순회하여 텍스트 확인
        step('island_shops_text', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const list=A.v5610.townNpcs().list; const out=[];
          for(const n of list){ const ok=A.v5610.openShop(n.id); const tx=(document.getElementById('npcShopBox')||{}).innerText||''; out.push({id:n.id, role:n.role, name:n.name, plate:n.plate, opened:!!ok, hasGwichan:tx.indexOf('귀환')>=0, hasTele:tx.indexOf('순간이동')>=0, hasOblivion:tx.indexOf('망각의 주문서')>=0, badTag:tx.indexOf('(v5.6.32)')>=0, hasScrollGlyph:tx.indexOf('📜')>=0, head:tx.replace(/\\s+/g,' ').slice(0,90)}); A.v5610.closeShop(); }
          return out;})()"""))
        # Fold8 태초 물약(베스)
        s.pg.set_viewport_size({'width': 730, 'height': 420}); s.pg.wait_for_timeout(700)
        step('open_ti_potion_730', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const list=A.v5610.townNpcs().list; const n=list.find(x=>x.role==='potion')||list[0]; return n?A.v5610.openShop(n.id):false;})()"""))
        s.pg.wait_for_timeout(700)
        step('dom730_ti_potion', lambda: s.ev(SHOP_DOM_JS))
        step('shot730_ti_potion', lambda: s.pg.screenshot(path=W + '/b08_shop_island_potion_730x420.png'))
        s.ev("window.__JIU3D__.v5610.closeShop()")
        R['errs'] = s.errs[:10]; R['bad'] = s.bad[:10]
    finally:
        try: s.close()
        except Exception: pass
json.dump(R, open(W + '/verify_b.json', 'w'), ensure_ascii=False, indent=1)
print('SAVED verify_b.json')
print(R.get('steps'))
for k in ('p0_learn_knight', 'p0_applySea', 'p0_after_audit', 'p0_after_defs', 'p0_after_slots', 'p0_purge', 'p0_cast', 'codex_mine', 'story_lore', 'silver_label_out_txt', 'silver_label_city', 'portal_highway', 'portal_arrive', 'island_npcs', 'island_shops_text', 'dom_sc_potion', 'dom730_sc_scroll', 'dom730_ti_potion', 'errs', 'bad'):
    print('==', k, ':', json.dumps(R.get(k), ensure_ascii=False)[:1000])
