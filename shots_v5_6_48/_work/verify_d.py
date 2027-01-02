#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 검증 D: ① 시전 차단(강철 소용돌이) ② 가방 학습 대상=리더 고정 + [세아 ▾] 전환 실시간 갱신 + 정령 소환 설명 정리
   ③ 스킬 도감 «내 직업» 정렬 ④ 여정 휠 아이콘 중복 해소."""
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


with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5648D')
        # ① P0 #88578 시전 차단
        s.ev("(()=>{const A=window.__JIU3D__; A.v5631.grantAll(); ['book_steel_vortex','book_sacred_slash','book_fate_cut','book_judgment_drop','book_s_strike'].forEach(b=>A.v5631.learn('karina',b)); return 1;})()")
        step('p0_pre', lambda: s.ev("window.__JIU3D__.v5631.defs('karina').map(d=>d.name)"))
        step('p0_applySea', lambda: s.ev("window.__JIU3D__.v5647.leader.applySea()"))
        s.pg.wait_for_timeout(1600)
        step('p0_audit', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        s.ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(false);}catch(e){} try{A.switchMap('highway');}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(4200)
        step('p0_setlv', lambda: s.ev("window.__JIU3D__.debugSetLevel(45)"))
        s.ev("window.__JIU3D__.debugSetLevel(45)")
        s.pg.wait_for_timeout(700)
        def cast_try():
            return s.ev("""(()=>{const A=window.__JIU3D__; const ep=A.v5647.enemyPick(); if(!ep) return {error:'no_enemy'};
              try{ A.v5630.warp(ep.x+0.30, ep.z); }catch(e){ }
              const hp0=ep.hp; let blocked=null, lastCast=null, tries=0, miss0=(A.state.missN||0);
              for(let i=0;i<50;i++){ tries++; try{ A.v5631.castNow('karina','steel_vortex'); }catch(e){}
                blocked=(A.state||{}).v5648BlockedCast||null; lastCast=A.v5631.lastCast(); if(blocked) break; }
              const after=A.v5647.enemyPick(ep.kind);
              return {tries, enemy:ep.kind, lv:ep.lv, hp0, hpAfter: after?after.hp:null, dmgDelta: after?(hp0-after.hp):null, blocked, lastCast, missDelta:(A.state.missN||0)-miss0};})()""")
        r = cast_try()
        if isinstance(r, dict) and r.get('error') == 'no_enemy':
            s.pg.wait_for_timeout(2500)
            r = cast_try()
        R['p0_cast_loop'] = r
        R['steps'].append('ok:p0_cast_loop')

        # ② 가방 학습 대상 = 리더 고정 + [세아 ▾] 전환
        step('give_books', lambda: s.ev("(()=>{const A=window.__JIU3D__; return A.v5648.grantAllSkillbooks();})()"))
        step('summon_archer', lambda: s.ev("(()=>{const A=window.__JIU3D__; try{ A.debugSummonCine('epic','유리안','yurian'); }catch(e){ return {err:String(e)}; } const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); return {owned:(sv.owned||[]).map(c=>({id:c.id,key:c.key,name:c.name,grade:c.grade}))};})()"))
        s.pg.wait_for_timeout(1500)
        step('setup_party', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const y=(sv.owned||[]).find(c=>c.key==='yurian'); if(!y) return {error:'no_yurian'};
          try{A.debugSetParty([y.id]);}catch(e){}
          try{ A.state.bagWearer = y.id; }catch(e){}
          return {yid:y.id, bagWearerBefore:A.state.bagWearer, leaderKey:(A.v5647.leader.info()||{}).key};})()"""))
        s.pg.wait_for_timeout(700)
        step('open_bag_click', lambda: s.ev("""(()=>{const b=document.getElementById('btnBag'); const r=b.getBoundingClientRect(); const cx=Math.round(r.left+r.width/2), cy=Math.round(r.top+r.height/2); const top=document.elementFromPoint(cx,cy); b.click(); return {top: top?(top.id||top.tagName):null, hit:!!(top&&(top===b||b.contains(top))), sheet:A_stateSheet()};})()""".replace("sheet:A_stateSheet()", "sheet:window.__JIU3D__.state.sheet")))
        s.pg.wait_for_timeout(800)
        step('bag_open_state', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const y=(sv.owned||[]).find(c=>c.key==='yurian'); const lc=(sv.owned||[]).find(c=>c.id==='karina'); const tabs=[...document.querySelectorAll('#sheetTabs [data-bagtab]')].map(t=>t.dataset.bagtab+':'+t.textContent.trim()); return {sheet:A.state.sheet, bagTab:A.state.bagTab, bagWearer:A.state.bagWearer, yid:y&&y.id, leaderId:lc&&lc.id, isLeader: A.state.bagWearer===(lc&&lc.id), tabs};})()"""))
        step('bag_books_tab', lambda: s.ev("""(()=>{const t=[...document.querySelectorAll('#sheetTabs [data-bagtab]')].find(x=>x.dataset.bagtab==='books'); if(!t) return {error:'no_books_tab'}; t.click(); return {clicked:true};})()"""))
        s.pg.wait_for_timeout(800)
        step('bag_books_cells', lambda: s.ev("""(()=>{const cells=[...document.querySelectorAll('#v5633BagGrid [data-v5633-sel]')].map(c=>({sel:c.dataset.v5633Sel, txt:(c.innerText||'').replace(/\\s+/g,' ').slice(0,22)})); return {n:cells.length, cells:cells.slice(0,10), gridTab:(document.getElementById('v5633BagGrid')||{}).dataset.tab};})()"""))
        step('select_spirit', lambda: s.ev("""(()=>{const cells=[...document.querySelectorAll('#v5633BagGrid [data-v5633-sel]')]; const el=cells.find(c=>(c.innerText||'').indexOf('정령 소환')>=0); if(!el) return {error:'no_spirit_cell', have:cells.map(c=>(c.innerText||'').replace(/\\s+/g,' ').slice(0,16))}; el.click(); return {sel:el.dataset.v5633Sel};})()"""))
        s.pg.wait_for_timeout(700)
        step('card_spirit_default', lambda: s.ev("""(()=>{const d=document.getElementById('v5633BagDetail'); const sel=document.getElementById('v5633LearnerSel'); const btn=d?d.querySelector('[data-v5633-act]'):null; const tx=d?d.innerText.replace(/\\s+/g,' '):''; return {selVal:sel?sel.value:null, opts:sel?[...sel.options].map(o=>o.value+':'+o.textContent):null, btnLabel:btn?btn.textContent:null, btnOff:btn?btn.getAttribute('aria-disabled'):null, hasCleanDesc: tx.indexOf('5속성(화염 · 번개 · 서리 · 신성 · 어둠)')>=0, hasEmoji: /[🔥⚡❄✨🌑]/.test(tx), ctx: (d?d.querySelector('.v5633-ctx-t'):{innerText:''}).innerText.replace(/\\s+/g,' ')};})()"""))
        step('shot_bag_sea', lambda: s.pg.screenshot(path=W + '/d01_bag_books_sea_1280.png'))
        # 학습 대상을 궁수(유리안)로 전환
        step('switch_to_archer', lambda: s.ev("""(()=>{const sel=document.getElementById('v5633LearnerSel'); const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const y=(sv.owned||[]).find(c=>c.key==='yurian'); sel.value=y.id; sel.dispatchEvent(new Event('change',{bubbles:true})); return {set:y.id};})()"""))
        s.pg.wait_for_timeout(800)
        step('card_spirit_archer', lambda: s.ev("""(()=>{const d=document.getElementById('v5633BagDetail'); const sel=document.getElementById('v5633LearnerSel'); const btn=d?d.querySelector('[data-v5633-act]'):null; return {selVal:sel?sel.value:null, btnLabel:btn?btn.textContent:null, btnOff:btn?btn.getAttribute('aria-disabled'):null, bagWearer:window.__JIU3D__.state.bagWearer};})()"""))
        step('shot_bag_archer', lambda: s.pg.screenshot(path=W + '/d02_bag_books_archer_1280.png'))
        # 다시 리더(세아)로 → [배우기] 활성 → 클릭 습득
        step('switch_back_leader', lambda: s.ev("""(()=>{const sel=document.getElementById('v5633LearnerSel'); const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const lc=(sv.owned||[]).find(c=>c.id==='karina'); sel.value=lc.id; sel.dispatchEvent(new Event('change',{bubbles:true})); return {set:lc.id};})()"""))
        s.pg.wait_for_timeout(800)
        step('card_spirit_leader', lambda: s.ev("""(()=>{const d=document.getElementById('v5633BagDetail'); const btn=d?d.querySelector('[data-v5633-act]'):null; return {btnLabel:btn?btn.textContent:null, btnAct:btn?btn.dataset.v5633Act:null, btnOff:btn?btn.getAttribute('aria-disabled'):null};})()"""))
        step('learn_spirit_click', lambda: s.ev("""(()=>{const before=window.__JIU3D__.v5631.bookCount('book_s_spirit_summon'); const d=document.getElementById('v5633BagDetail'); const btn=d?d.querySelector('[data-v5633-act]'):null; if(!btn) return {error:'no_btn'}; btn.click(); return {before, label:btn.textContent};})()"""))
        s.pg.wait_for_timeout(900)
        step('learn_spirit_after', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const d=document.getElementById('v5633BagDetail'); const btn=d?d.querySelector('[data-v5633-act]'):null; return {bookAfter:A.v5631.bookCount('book_s_spirit_summon'), btnLabel:btn?btn.textContent:null, btnOff:btn?btn.getAttribute('aria-disabled'):null, learnedOf:(A.v5631.learnedOf('karina')||{}).learned.map(x=>x.id)};})()"""))
        step('shot_bag_learned', lambda: s.pg.screenshot(path=W + '/d03_bag_books_learned_1280.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); s.pg.wait_for_timeout(400)

        # ③ 스킬 도감 — 내 직업 정렬
        s.ev("window.__JIU3D__.debugOpenWheel()"); s.pg.wait_for_timeout(700)
        step('gsk_click', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const el=document.querySelector('#gearWheel .gw-sk'); if(!el) return {err:'no_gw_sk'}; const attr=[...el.attributes].map(a=>a.name+'='+a.value).join(' '); el.click(); return {attr:attr.slice(0,200)};})()"""))
        s.pg.wait_for_timeout(700)
        step('codex_check', lambda: s.ev("""(()=>{const A=window.__JIU3D__; try{A.v5631.setTier('mine');}catch(e){return {err:String(e)}} const rows=[...document.querySelectorAll('#v5631Codex .v5631-row')].map(r=>({g:r.getAttribute('data-v5648-g'), id:r.getAttribute('data-v5631-skill'), txt:(r.querySelector('.v5631-rn')||{}).textContent||''}));
          const heads=[...document.querySelectorAll('#v5631Codex .v5648-group')].map(h=>h.textContent.trim()); const cs=document.querySelector('#v5631Codex');
          return {exists:!!cs, heads, rowsN:rows.length, seq:rows.map(r=>r.g).join(''), first:rows.slice(0,12), head: cs?(cs.querySelector('.v5631-head')||{}).textContent:null};})()"""))
        s.pg.wait_for_timeout(400)
        step('shot_codex', lambda: s.pg.screenshot(path=W + '/d04_codex_mine_sea_1280.png'))
        s.pg.set_viewport_size({'width': 730, 'height': 420}); s.pg.wait_for_timeout(800)
        step('codex_check_730', lambda: s.ev("""(()=>{const rows=[...document.querySelectorAll('#v5631Codex .v5631-row')].map(r=>r.getAttribute('data-v5648-g')); return {rowsN:rows.length, seq:rows.join(''), heads:[...document.querySelectorAll('#v5631Codex .v5648-group')].map(h=>h.textContent.trim())};})()"""))
        step('shot_codex_730', lambda: s.pg.screenshot(path=W + '/d05_codex_mine_sea_730x420.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()"); s.pg.wait_for_timeout(300)
        s.pg.set_viewport_size({'width': 1280, 'height': 720}); s.pg.wait_for_timeout(500)

        # ④ 여정 휠 아이콘 중복 해소
        step('rumor_open', lambda: s.ev("(()=>{document.getElementById('btnRumor').click(); return 1;})()"))
        s.pg.wait_for_timeout(2600)
        step('rumor_nodes', lambda: s.ev("""(()=>{const d=document.getElementById('rumorWheel'); if(!d) return null; const nodes=[...d.querySelectorAll('.jw-node')].map(n=>{const im=n.querySelector('img.jw-im'); return im?im.getAttribute('src').split('/').pop().split('?')[0]:'svg';}); const counts={}; nodes.forEach(s=>counts[s]=(counts[s]||0)+1); const card=(d.querySelector('#rwCard')||{}).innerText||''; return {n:nodes.length, nodes, counts, maxDup:Math.max(0,...Object.values(counts)), card:card.replace(/\\s+/g,' ').slice(0,140)};})()"""))
        step('shot_rumor', lambda: s.pg.screenshot(path=W + '/d06_rumor_wheel_1280.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        R['errs'] = s.errs[:10]; R['bad'] = s.bad[:10]
    finally:
        try: s.close()
        except Exception: pass
json.dump(R, open(W + '/verify_d.json', 'w'), ensure_ascii=False, indent=1)
print('SAVED verify_d.json', R.get('steps'))
for k in ('p0_pre', 'p0_applySea', 'p0_audit', 'p0_cast_loop', 'give_books', 'setup_party', 'open_bag_click', 'bag_open_state', 'bag_books_tab', 'bag_books_cells', 'select_spirit', 'card_spirit_default', 'switch_to_archer', 'card_spirit_archer', 'switch_back_leader', 'card_spirit_leader', 'learn_spirit_click', 'learn_spirit_after', 'gsk_click', 'codex_check', 'codex_check_730', 'rumor_nodes', 'errs', 'bad'):
    print('==', k, ':', json.dumps(R.get(k), ensure_ascii=False)[:900])
