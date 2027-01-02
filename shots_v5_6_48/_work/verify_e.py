#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 검증 E: ① 강철 소용돌이 castNow 차단(피해 0) + 마법사 화염구 정상 시전(양성 대조)
  ② 가방 스킬북 카드 — 정령 소환 선택 · 설명 정리 · 학습 대상 [세아 ▾] 전환 · [배우기] 습득."""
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
        s.boot('v5648E')
        s.ev("(()=>{const A=window.__JIU3D__; A.v5631.grantAll(); ['book_steel_vortex','book_sacred_slash','book_fate_cut','book_judgment_drop','book_s_strike'].forEach(b=>A.v5631.learn('karina',b)); return 1;})()")
        step('p0_pre_defs', lambda: s.ev("window.__JIU3D__.v5631.defs('karina').map(d=>d.name)"))
        s.ev("window.__JIU3D__.v5647.leader.applySea()"); s.pg.wait_for_timeout(1500)
        s.ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(false);}catch(e){} try{A.switchMap('highway');}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(4200)
        s.ev("window.__JIU3D__.debugSetLevel(45)"); s.pg.wait_for_timeout(600)
        def cast():
            return s.ev("""(()=>{const A=window.__JIU3D__; const ep=A.v5647.enemyPick(); if(!ep) return {error:'no_enemy'};
              try{ A.v5630.warp(ep.x+0.30, ep.z); }catch(e){}
              const hp0=ep.hp; A.state.v5648BlockedCast=null; const r=A.v5631.castNow('karina','steel_vortex'); const after=A.v5647.enemyPick(ep.kind);
              return {cast:r, hp0, hpAfter:after?after.hp:null, dmgDelta:after?(hp0-after.hp):null, blocked:(A.state||{}).v5648BlockedCast||null, lastCast:A.v5631.lastCast()};})()""")
        r = cast()
        if isinstance(r, dict) and r.get('error') == 'no_enemy':
            s.pg.wait_for_timeout(2500); r = cast()
        R['cast_knight_blocked'] = r; R['steps'].append('ok:cast_knight_blocked')
        # 양성 대조: 마법사 화염구는 정상 습득/시전
        step('learn_fireball', lambda: s.ev("window.__JIU3D__.v5631.learn('karina','book_fireball')"))
        step('cast_fireball', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const ep=A.v5647.enemyPick(); if(!ep) return {error:'no_enemy'}; try{ A.v5630.warp(ep.x+0.30, ep.z); }catch(e){}
          A.state.v5648BlockedCast=null; const hp0=ep.hp; const r=A.v5631.castNow('karina','fireball'); const after=A.v5647.enemyPick(ep.kind); const lc=A.v5631.lastCast();
          return {cast:r&&{ok:r.ok,skillId:r.skillId}, hp0, hpAfter:after?after.hp:null, dmgDelta:after?(hp0-after.hp):null, lastCast: lc?{skillId:lc.skillId,name:lc.name}:null};})()"""))

        # 가방 스킬북
        step('give_books', lambda: s.ev("window.__JIU3D__.v5648.grantAllSkillbooks()"))
        step('summon_archer', lambda: s.ev("(()=>{const A=window.__JIU3D__; try{ A.debugSummonCine('epic','유리안','yurian'); }catch(e){} const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const y=(sv.owned||[]).find(c=>c.key==='yurian'); return {yid:y&&y.id};})()"))
        s.pg.wait_for_timeout(1200)
        step('setup_party', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const y=(sv.owned||[]).find(c=>c.key==='yurian'); try{A.debugSetParty([y.id]);}catch(e){} try{ A.state.bagWearer = y.id; }catch(e){} return {yid:y.id, staleBagWearer:A.state.bagWearer};})()"""))
        s.pg.wait_for_timeout(600)
        step('open_bag', lambda: s.ev("(()=>{document.getElementById('btnBag').click(); return window.__JIU3D__.state.sheet;})()"))
        s.pg.wait_for_timeout(700)
        step('open_books_tab', lambda: s.ev("(()=>{const t=[...document.querySelectorAll('#sheetTabs [data-bagtab]')].find(x=>x.dataset.bagtab==='books'); t.click(); return true;})()"))
        s.pg.wait_for_timeout(700)
        step('bag_default_leader', lambda: s.ev("(()=>{const A=window.__JIU3D__; return {bagWearer:A.state.bagWearer, gridTab:(document.getElementById('v5633BagGrid')||{}).dataset.tab, hasSelect:!!document.getElementById('v5633LearnerSel')};})()"))
        step('select_spirit_cell', lambda: s.ev("""(()=>{const el=document.querySelector('#v5633BagGrid [data-v5633-sel="book:spirit_summon"]'); if(!el) return {error:'no_cell'}; el.click(); return {sel:el.dataset.v5633Sel};})()"""))
        s.pg.wait_for_timeout(700)
        CARD_JS = """(()=>{const d=document.getElementById('v5633BagDetail'); const sel=document.getElementById('v5633LearnerSel'); const btn=d?d.querySelector('[data-v5633-act]'):null; const tx=d?d.innerText.replace(/\\s+/g,' '):''; return {selVal:sel?sel.value:null, opts:sel?[...sel.options].map(o=>o.value+':'+o.textContent):null, btnLabel:btn?btn.textContent.trim():null, btnAct:btn?btn.dataset.v5633Act:null, btnOff:btn?btn.getAttribute('aria-disabled'):null, hasCleanDesc: tx.indexOf('5속성(화염 · 번개 · 서리 · 신성 · 어둠)')>=0, hasEmoji: /[🔥⚡❄✨🌑]/.test(tx), ctx: (d&&d.querySelector('.v5633-ctx-t')?d.querySelector('.v5633-ctx-t').innerText.replace(/\\s+/g,' '):null), desc: tx.slice(tx.indexOf('5속성'), tx.indexOf('5속성')+90)};})()"""
        step('card_sea', lambda: s.ev(CARD_JS))
        step('shot_bag_sea', lambda: s.pg.screenshot(path=W + '/e01_bag_books_spirit_sea_1280.png'))
        step('switch_archer', lambda: s.ev("""(()=>{const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const y=(sv.owned||[]).find(c=>c.key==='yurian'); const sel=document.getElementById('v5633LearnerSel'); sel.value=y.id; sel.dispatchEvent(new Event('change',{bubbles:true})); return y.id;})()"""))
        s.pg.wait_for_timeout(700)
        step('card_archer', lambda: s.ev(CARD_JS))
        step('shot_bag_archer', lambda: s.pg.screenshot(path=W + '/e02_bag_books_spirit_archer_1280.png'))
        step('switch_leader', lambda: s.ev("""(()=>{const sv=JSON.parse(localStorage.getItem('jiu3d_v5_save')||'{}'); const lc=(sv.owned||[]).find(c=>c.id==='karina'); const sel=document.getElementById('v5633LearnerSel'); sel.value=lc.id; sel.dispatchEvent(new Event('change',{bubbles:true})); return lc.id;})()"""))
        s.pg.wait_for_timeout(700)
        step('card_leader', lambda: s.ev(CARD_JS))
        step('learn_click', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const b0=A.v5631.bookCount('book_s_spirit_summon'); const d=document.getElementById('v5633BagDetail'); const btn=d?d.querySelector('[data-v5633-act]'):null; if(!btn) return {error:'no_btn'}; btn.click(); return {bookBefore:b0, label:btn.textContent.trim(), act:btn.dataset.v5633Act};})()"""))
        s.pg.wait_for_timeout(900)
        step('after_learn', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const d=document.getElementById('v5633BagDetail'); const btn=d?d.querySelector('[data-v5633-act]'):null; return {bookAfter:A.v5631.bookCount('book_s_spirit_summon'), btnLabel:btn?btn.textContent.trim():null, learnedOf:(A.v5631.learnedOf('karina')||{learned:[]}).learned.map(x=>x.id), slots:A.v5631.slots('karina').map(x=>x.name)};})()"""))
        step('shot_bag_learned', lambda: s.pg.screenshot(path=W + '/e03_bag_books_spirit_learned_1280.png'))
        # Fold8 730×420 가방 카드
        s.pg.set_viewport_size({'width': 730, 'height': 420}); s.pg.wait_for_timeout(900)
        step('fold8_bag', lambda: s.ev(CARD_JS))
        step('shot_bag_730', lambda: s.pg.screenshot(path=W + '/e04_bag_books_spirit_730x420.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        step('flip_table', lambda: s.ev("(()=>{const t=window.__JIU3D__.v5648.flipClampTable(); return {total:t.total, overBeforeN:t.overBeforeN, overAfterN:t.overAfterN, maxRatioBefore:t.maxRatioBefore, maxRatioAfter:t.maxRatioAfter, worst:t.worst};})()"))
        step('flip_rec', lambda: s.ev("window.__JIU3D__.v5648.flipClampRec()"))
        R['errs'] = s.errs[:10]; R['bad'] = s.bad[:10]
    finally:
        try: s.close()
        except Exception: pass
json.dump(R, open(W + '/verify_e.json', 'w'), ensure_ascii=False, indent=1)
print('SAVED verify_e.json', R.get('steps'))
for k in ('p0_pre_defs', 'cast_knight_blocked', 'learn_fireball', 'cast_fireball', 'setup_party', 'bag_default_leader', 'select_spirit_cell', 'card_sea', 'card_archer', 'card_leader', 'learn_click', 'after_learn', 'fold8_bag', 'flip_table', 'flip_rec', 'errs', 'bad'):
    print('==', k, ':', json.dumps(R.get(k), ensure_ascii=False)[:800])
