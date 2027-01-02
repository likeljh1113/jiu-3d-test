#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 검증 A (1280×720 → 730×420): P0 #88578 직업검증 · 세아 3m/5m 성역 · 설정 스킬북 지급 · 물약휠 1탭 ·
   스킬 도감 정렬 · 스토리 5막 · 교차 30줄 · #88618 오우거 소환 제외 · #88654 터치 가로막힘 전수 확인."""
import os, sys, json, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5648 import start_server, Session
from playwright.sync_api import sync_playwright

OUT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_48'
W = OUT + '/_work'
R = {'steps': []}
srv = start_server(8998)

TOUCH_JS = r"""(()=>{
  const vis = el => { const cs=getComputedStyle(el); const r=el.getBoundingClientRect(); return cs.display!=='none' && cs.visibility!=='hidden' && parseFloat(cs.opacity)>0.05 && r.width>1 && r.height>1; };
  const desc = el => el ? ((el.id?('#'+el.id):el.tagName) + (el.className && typeof el.className==='string' ? ('.'+el.className.split(/\s+/).filter(Boolean).slice(0,3).join('.')) : '')) : null;
  const check = (sel, label) => {
    const el = document.querySelector(sel); if (!el) return {label, sel, missing:true};
    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    const cx = Math.round(Math.min(innerWidth-2, Math.max(2, r.left + r.width/2))), cy = Math.round(Math.min(innerHeight-2, Math.max(2, r.top + r.height/2)));
    const top = document.elementFromPoint(cx, cy);
    const inside = !!(top && (top===el || el.contains(top)));
    const topCS = top ? getComputedStyle(top) : null;
    return {label, sel, cx, cy, shown:vis(el), pe:cs.pointerEvents, top:desc(top), topPE:topCS?topCS.pointerEvents:null, hit:inside};
  };
  const out = [];
  ['#miniStatus','#msPortrait','#btnSettings','#btnBgm','#btnLite','#btnWorldMap','#minimapWrap','#journeyBarMain','#journeyBarGear',
   '#btnPot','#btnAuto','#btnRumor','#btnAgit'].forEach(s=>out.push(check(s,s)));
  document.querySelectorAll('.tr-icons .icbtn').forEach(el=>{ const id=el.id; if(id) out.push(check('#'+id, id)); });
  const blockers = [];
  ['#v5647Chat','#speechLayer','#npcShopModal','#sheet','#gearWheel','#potionWheel','#rumorWheel','#worldMapModal','#summonCine','#fusionCine','#deathCine','#rotateOverlay'].forEach(sel=>{ const el=document.querySelector(sel); if(!el) return; const cs=getComputedStyle(el); const r=el.getBoundingClientRect(); blockers.push({sel, hidden:!!el.hidden, display:cs.display, pe:cs.pointerEvents, z:cs.zIndex, w:Math.round(r.width), h:Math.round(r.height), cls:(el.className||'').toString().slice(0,60)}); });
  const miss = out.filter(x=>!x.shown || !x.hit);
  return {n: out.length, missN: miss.length, miss, all: out, blockers};
})()"""


def step(name, fn):
    try:
        v = fn()
        if isinstance(v, (bytes, bytearray)): v = {'saved': len(v)}
        R[name] = v
        R['steps'].append('ok:' + name)
        return v
    except Exception as e:
        R[name] = {'STEP_ERR': str(e)[:300]}
        R['steps'].append('ERR:' + name + ':' + str(e)[:120])
        return None


with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5648A')
        step('info', lambda: s.ev("(()=>{const i=window.__JIU3D__.v5648.info(); delete i.traitIds; return i;})()"))
        step('touch_1280', lambda: s.ev(TOUCH_JS))

        # 1) P0 #88578 — 검성(기본 리더) 기사 스킬 습득 → 세아 전환 → 감사
        step('before_audit', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const li=A.v5647.leader.info()||{};
          return {leaderKey:li.key, leaderName:li.name, audit:A.v5648.skillAudit('karina')};})()"""))
        step('learn', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const out={};
          try{ out.grant = A.v5631.grantAll(); }catch(e){ out.grantErr=String(e); }
          const books=['book_s_steel_vortex','book_s_sacred_slash','book_s_strike','book_s_fate_cut','book_s_fireball','book_s_arcane_bolt'];
          out.learn={};
          for(const b of books){ try{ out.learn[b]=A.v5631.learn('karina', b); }catch(e){ out.learn[b]={err:String(e)}; } }
          out.defs = A.v5631.defs('karina'); out.slots = A.v5631.slots('karina').map(x=>({id:x.id,name:x.name,kind:x.kind}));
          return out; })()"""))
        step('before_audit2', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        step('shot_before', lambda: s.pg.screenshot(path=W + '/a01_before_switch_knight_1280.png'))
        step('applySea', lambda: s.ev("window.__JIU3D__.v5647.leader.applySea()"))
        s.pg.wait_for_timeout(2200)
        step('after_audit', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        step('after_defs', lambda: s.ev("window.__JIU3D__.v5631.defs('karina')"))
        step('after_slots', lambda: s.ev("window.__JIU3D__.v5631.slots('karina').map(x=>({id:x.id,name:x.name,kind:x.kind}))"))
        step('stash', lambda: s.ev("""(()=>{try{const m=(save.v5648SkillStash||{}).karina||null; return m?{shared:m.shared,hero:m.hero,ks:m.ks,by:m.by}:null;}catch(e){return {err:String(e)};}})()"""))
        step('allow_check', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const out={};
          out.steel_vortex=A.v5631.canLearn('karina','steel_vortex'); out.fireball=A.v5631.canLearn('karina','fireball'); out.sea_grace=A.v5631.canLearn('karina','sea_grace_ray'); return out;})()"""))
        step('blockedcast_test', lambda: s.ev("""(()=>{const A=window.__JIU3D__; let r=null; try{ r=A.v5631.castNow('karina','steel_vortex'); }catch(e){ r={err:String(e)}; }
          return {cast:r, lastCast:A.v5631.lastCast(), auditBlocked:(A.v5648.skillAudit('karina')||{}).blockedCast || null};})()"""))

        # 2) 세아 성역 3m/5m
        step('aura', lambda: s.ev("window.__JIU3D__.v5646.aura()"))
        step('aura_cfg', lambda: s.ev("(()=>{const c=window.__JIU3D__.v5646.cfg(); return {AURA_PLANE_SIDE_M:c.AURA_PLANE_SIDE_M, AURA_RADIUS_M:c.AURA_RADIUS_M, AURA_INNER_M:c.AURA_INNER_M, AURA_FOCUS_SCALE:c.AURA_FOCUS_SCALE, AURA_OP_MIN:c.AURA_OP_MIN, AURA_OP_MAX:c.AURA_OP_MAX, EL_AURA_ART:c.EL_AURA_ART};})()"))
        s.pg.wait_for_timeout(700)
        step('shot_after', lambda: s.pg.screenshot(path=W + '/after_aura_island_1280.png'))

        # 3) 설정 — 스킬북 종류별 ×1 지급 (체험)
        s.ev("window.__JIU3D__.openSettings()")
        s.pg.wait_for_timeout(800)
        step('settings_btn', lambda: s.ev("""(()=>{const b=document.getElementById('btnV5648BookGrant'); if(!b) return null; const r=b.getBoundingClientRect(); return {text:b.textContent, w:Math.round(r.width), h:Math.round(r.height), visible: r.width>0&&r.height>0};})()"""))
        step('shot_settings', lambda: s.pg.screenshot(path=W + '/settings_grant_1280.png'))
        step('grant_click', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const before={}; const ids=A.v5648.officialBookIds();
          for(const id of ids) before[id]=A.v5631.bookCount(id);
          const b=document.getElementById('btnV5648BookGrant'); b.click();
          let plus1=0, notPlus=[]; for(const id of ids){ const a=A.v5631.bookCount(id); if(a===before[id]+1) plus1++; else notPlus.push(id+':'+before[id]+'->'+a); }
          return {n:ids.length, plus1, notPlus, rec:window.__v5648BookGrant||null, sample:{grace:A.v5631.bookCount('book_s_sea_grace_ray'), spirit:A.v5631.bookCount('book_s_spirit_summon'), strike:A.v5631.bookCount('book_s_strike'), fate:A.v5631.bookCount('book_s_fate_cut')}};})()"""))
        step('close_all1', lambda: s.ev("(()=>{window.__JIU3D__.debugCloseAll&&window.__JIU3D__.debugCloseAll(); return {sheet:!!window.__JIU3D__.state.sheet};})()"))
        s.pg.wait_for_timeout(400)

        # 4) 물약 휠 1탭 열기 (터치 가로막힘 확인 후 JS click)
        step('pot_pos', lambda: s.ev("""(()=>{const el=document.getElementById('btnPot'); const r=el.getBoundingClientRect(); const cx=Math.round(r.left+r.width/2), cy=Math.round(r.top+r.height/2); const top=document.elementFromPoint(cx,cy); return {cx,cy, top: top?(top.id||top.tagName):null, hit: !!(top&&(top===el||el.contains(top)))};})()"""))
        s.pg.mouse.click(1, 1)  # neutral
        step('pot_open', lambda: s.ev("(()=>{document.getElementById('btnPot').click(); return {open:!!window.__JIU3D__.state.v5638PotionWheelOpen, hidden:(document.getElementById('potionWheel')||{}).hidden};})()"))
        s.pg.wait_for_timeout(500)
        step('shot_pot', lambda: s.pg.screenshot(path=W + '/potion_wheel_1280.png'))
        step('pot_drag', lambda: s.ev("""(()=>{const d=document.getElementById('potionWheel'); const wrap=d.querySelector('.jw-ringwrap')||d; const r=wrap.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const before=window.__JIU3D__.state.v5638PotionWheelOpen; const nodes=[...d.querySelectorAll('.jw-node')].map(n=>n.style.transform.slice(0,60));
          const ev=(t,x,y)=>wrap.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:7,pointerType:'touch',isPrimary:true,buttons:1}));
          ev('pointerdown', cx, cy); ev('pointermove', cx-40, cy); ev('pointermove', cx-90, cy); ev('pointerup', cx-90, cy);
          return {before, nodesBefore:nodes};})()"""))
        s.pg.wait_for_timeout(900)
        step('pot_after_drag', lambda: s.ev("""(()=>{const d=document.getElementById('potionWheel'); return {open:!!window.__JIU3D__.state.v5638PotionWheelOpen, rot:(d.querySelector('.jw-ring')||{}).style.transform||null, nodes:[...d.querySelectorAll('.jw-node')].map(n=>n.style.transform.slice(0,48))};})()"""))
        step('pot_close', lambda: s.ev("(()=>{document.getElementById('btnPot').click(); return {open:!!window.__JIU3D__.state.v5638PotionWheelOpen, hidden:(document.getElementById('potionWheel')||{}).hidden};})()"))
        s.pg.wait_for_timeout(300)

        # 5) blur 제거 실측 + 스킬 도감 정렬
        s.ev("window.__JIU3D__.debugOpenWheel()")
        s.pg.wait_for_timeout(900)
        step('wheel_shade', lambda: s.ev("""(()=>{const el=document.querySelector('#rumorWheel .jw-shade'); const cs=el?getComputedStyle(el):null; const gw=document.getElementById('gearWheel'); const gs=getComputedStyle(gw); return {shadeBackdrop: cs?cs.backdropFilter:null, gearOpen:!gw.hidden, gearBackdrop:gs.backdropFilter, rumorOpen:!document.getElementById('rumorWheel').hidden, shadeOpacity: cs?cs.opacity:null};})()"""))
        step('codex_mine', lambda: s.ev("""(()=>{const A=window.__JIU3D__; A.v5631.setTier('mine'); const rows=[...document.querySelectorAll('#v5631Codex .v5631-row')].map(r=>({g:r.getAttribute('data-v5648-g'), id:r.getAttribute('data-v5631-skill'), txt:r.querySelector('.v5631-rn')?r.querySelector('.v5631-rn').textContent.trim():''}));
          const heads=[...document.querySelectorAll('#v5631Codex .v5648-group')].map(h=>h.textContent.trim()); const cs=document.querySelector('#v5631Codex'); return {heads, rowsN:rows.length, seq:rows.map(r=>r.g).join(''), sample:rows.slice(0,16), codexText:(cs?cs.innerText.replace(/\\s+/g,' ').slice(0,300):null)};})()"""))
        step('shot_codex', lambda: s.pg.screenshot(path=W + '/codex_mine_1280.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        s.pg.wait_for_timeout(400)

        # 6) 스토리 도감 5막 + 교차 30줄 로드
        s.ev("window.__JIU3D__.debugOpenSheet('story')")
        s.pg.wait_for_timeout(700)
        step('story_codex', lambda: s.ev("""(()=>{const sl=window.JIU3D_SEA_LORE; const h=window.__JIU3D__.state.sheet; const body=document.getElementById('sheetBody'); const tx=body?body.innerText.replace(/\\s+/g,' '):''; return {sheet:h, summary: sl?sl.summary(save):null, hasTitle: tx.indexOf('안개숲이 키운 아이')>=0, acts:(tx.match(/[1-5]막/g)||[]), tail: tx.slice(-320)};})()"""))
        step('shot_story', lambda: s.pg.screenshot(path=W + '/story_sea_lore_1280.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        s.pg.wait_for_timeout(300)
        step('chatter', lambda: s.ev("""(()=>{const A=window.__JIU3D__; return Promise.resolve(A.v5647.chatter.ensure()).then(()=>{const info=A.v5647.chatter.info(); const pool=A.v5647.chatter.pool('silver_citadel',''); const fx=A.v5647.chatter.pool('fairy_forest','fairy_spring'); const ch=A.v5647.chatter.pool('cherry_path','cherry_north'); return {source:(info&&info.source)||null, poolSilver:pool.map(x=>x.id+':'+x.speaker).slice(0,12), xdSilverN:pool.filter(x=>x.id.indexOf('xd_')===0).length, poolFairyN:fx.length, xdCherryN:ch.filter(x=>x.id.indexOf('xd_')===0).length};});})()"""))
        step('chatter_pool_total', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const maps=['cherry_path','fairy_forest','silver_citadel','winter_field','catacomb']; const out={}; for(const m of maps){ const p=A.v5647.chatter.pool(m,''); out[m]=p.filter(x=>x.id.indexOf('xd_')===0).map(x=>x.id);} return out;})()"""))

        # 7) #88618 오우거 소환 풀 제외
        step('ogre', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const named=A.namedInfo(); let ogre=null; try{ ogre=A.v5636.ogre(); }catch(e){}
          const sim=A.v5648.summonSim(8000,'premium'); const simN=A.v5648.summonSim(4000,'normal');
          let lumen=null; try{ lumen=A.v5639&&A.v5639.lumen45?A.v5639.lumen45():null; }catch(e){}
          return {epicKeys:(named.epic||[]).map(d=>d.key), hasOgreInEpic:(named.epic||[]).some(d=>d.key==='abyssal_ogre_king'),
            ogreDebug: ogre?{inEpicPool:ogre.inEpicPool, inFusion:ogre.inFusion, modelUrl:ogre.model&&ogre.model.url, skill:ogre.skill&&ogre.skill.name, named: ogre.named?{key:ogre.named.key,summonExcluded:!!ogre.named.summonExcluded}:null}:null,
            simPremium:{n:sim.n, ogreN:sim.ogreN, epicKeys:sim.epicKeys, grades:sim.grades}, simNormal:{n:simN.n, ogreN:simN.ogreN, epicKeys:simN.epicKeys, grades:simN.grades}, lumen45:lumen};})()"""))

        # 8) Fold8 730×420
        s.pg.set_viewport_size({'width': 730, 'height': 420})
        s.pg.wait_for_timeout(1100)
        step('shot_after_730', lambda: s.pg.screenshot(path=W + '/after_aura_island_730x420.png'))
        step('touch_730', lambda: s.ev(TOUCH_JS))
        step('fold8_stat', lambda: s.ev("""(()=>{const el=document.querySelector('.mini-status .ms-statline'); if(!el) return null; const r=el.getBoundingClientRect(); const ms=document.getElementById('miniStatus'); const mr=ms?ms.getBoundingClientRect():null; const b=[...el.querySelectorAll('b')].map(x=>({t:x.textContent, r:Math.round(x.getBoundingClientRect().right)})); return {lineSW:el.scrollWidth, lineCW:el.clientWidth, lineRight:Math.round(r.right), msRight: mr?Math.round(mr.right):null, bs:b, visible: r.width>0};})()"""))
        step('shot_stat_730', lambda: s.pg.screenshot(path=W + '/hud_fold8_730x420.png', clip={'x':0,'y':0,'width':340,'height':210}))
        step('pot_open_730', lambda: s.ev("(()=>{document.getElementById('btnPot').click(); return {open:!!window.__JIU3D__.state.v5638PotionWheelOpen};})()"))
        s.pg.wait_for_timeout(500)
        step('shot_pot_730', lambda: s.pg.screenshot(path=W + '/potion_wheel_730x420.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        s.pg.wait_for_timeout(250)
        s.ev("window.__JIU3D__.debugOpenWheel()"); s.pg.wait_for_timeout(800)
        s.ev("window.__JIU3D__.v5631.setTier('mine')"); s.pg.wait_for_timeout(500)
        step('shot_codex_730', lambda: s.pg.screenshot(path=W + '/codex_mine_730x420.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); s.pg.wait_for_timeout(250)
        s.ev("window.__JIU3D__.openSettings()"); s.pg.wait_for_timeout(600)
        step('shot_settings_730', lambda: s.pg.screenshot(path=W + '/settings_grant_730x420.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        R['errs'] = s.errs[:10]; R['bad'] = s.bad[:10]
    finally:
        try: s.close()
        except Exception: pass
json.dump(R, open(W + '/verify_a.json', 'w'), ensure_ascii=False, indent=1)
print('SAVED verify_a.json', R.get('steps'))
for k in ('before_audit', 'learn', 'applySea', 'after_audit', 'after_defs', 'after_slots', 'stash', 'blockedcast_test', 'allow_check', 'aura', 'aura_cfg', 'settings_btn', 'grant_click', 'pot_pos', 'pot_open', 'pot_after_drag', 'pot_close', 'wheel_shade', 'codex_mine', 'story_codex', 'chatter', 'chatter_pool_total', 'ogre', 'touch_1280', 'touch_730', 'fold8_stat', 'errs', 'bad'):
    v = R.get(k)
    if k in ('touch_1280', 'touch_730') and isinstance(v, dict):
        v = {'n': v.get('n'), 'missN': v.get('missN'), 'miss': v.get('miss'), 'blockers': v.get('blockers')}
    print('==', k, ':', json.dumps(v, ensure_ascii=False)[:1100])
