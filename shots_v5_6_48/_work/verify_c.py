#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 검증 C: ① 시전 차단(강철 소용돌이 castNow 반복 — blockedCast 실측) ② 스킬 도감 «내 직업» 정렬(실제 스킬 칸 선택) ③ 백은 도심 미니맵 라벨."""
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
        s.boot('v5648C')
        s.ev("(()=>{const A=window.__JIU3D__; A.v5631.grantAll(); ['book_steel_vortex','book_sacred_slash','book_fate_cut','book_judgment_drop','book_s_strike'].forEach(b=>A.v5631.learn('karina',b)); return 1;})()")
        step('p0_applySea', lambda: s.ev("window.__JIU3D__.v5647.leader.applySea()"))
        s.pg.wait_for_timeout(1800)
        step('p0_audit_clean', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        step('p0_setlv', lambda: s.ev("window.__JIU3D__.debugSetLevel(40)"))
        s.pg.wait_for_timeout(500)
        step('p0_cast_loop', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const ep=A.v5647.enemyPick(); if(!ep) return {error:'no_enemy'};
          try{ A.v5630.warp(ep.x+0.35, ep.z); }catch(e){ }
          const hp0=ep.hp;
          let blocked=null, lastCast=null, tries=0, dmgDelta=null;
          for(let i=0;i<40;i++){ tries++; try{ A.v5631.castNow('karina','steel_vortex'); }catch(e){}
            blocked=(A.state||{}).v5648BlockedCast||null; lastCast=A.v5631.lastCast(); if(blocked) break; }
          const after=A.v5647.enemyPick(ep.kind); dmgDelta=after? (hp0-after.hp):null;
          return {tries, enemy:ep.kind, lv:ep.lv, hp0, hpAfter: after?after.hp:null, dmgDelta, blocked, lastCast, missN:(A.state||{}).missN||0};})()"""))
        step('p0_audit_after_cast', lambda: s.ev("window.__JIU3D__.v5648.skillAudit('karina')"))
        # 마법사 스킬은 정상 습득/시전 가능한지 (positive control)
        step('p0_mage_ok', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const r=A.v5631.learn('karina','book_fireball'); const defs=A.v5631.defs('karina'); const slots=A.v5631.slots('karina').map(x=>({id:x.id,name:x.name,kind:x.kind})); return {learn:r, defs, slots, can:A.v5631.canLearn('karina','fireball')};})()"""))

        # ② 스킬 도감 — 스킬 칸 선택
        step('wheel_open', lambda: s.ev("window.__JIU3D__.debugOpenWheel()"))
        s.pg.wait_for_timeout(700)
        step('skill_slot_pick', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const el=document.querySelector('#gearWheel .gw-sk'); if(!el) return {err:'no_gw_sk', skN:0}; const slot=el.dataset.slot; A.debugWheelHover(slot); return {slot, skN:document.querySelectorAll('#gearWheel .gw-sk').length};})()"""))
        s.pg.wait_for_timeout(600)
        step('codex_mine', lambda: s.ev("""(()=>{const A=window.__JIU3D__; A.v5631.setTier('mine'); const rows=[...document.querySelectorAll('#v5631Codex .v5631-row')].map(r=>({g:r.getAttribute('data-v5648-g'), id:r.getAttribute('data-v5631-skill'), txt:r.querySelector('.v5631-rn')?r.querySelector('.v5631-rn').textContent.trim():''}));
          const heads=[...document.querySelectorAll('#v5631Codex .v5648-group')].map(h=>h.textContent.trim()); const cs=document.querySelector('#v5631Codex'); return {heads, rowsN:rows.length, seq:rows.map(r=>r.g).join(''), sample:rows.slice(0,20), codexText:(cs?cs.innerText.replace(/\\s+/g,' ').slice(0,420):null)};})()"""))
        step('codex_shot', lambda: s.pg.screenshot(path=W + '/c01_codex_mine_sea_1280.png'))
        s.pg.set_viewport_size({'width': 730, 'height': 420}); s.pg.wait_for_timeout(900)
        step('codex_mine_730', lambda: s.ev("""(()=>{const A=window.__JIU3D__; const el=document.querySelector('#gearWheel .gw-sk'); if(el) A.debugWheelHover(el.dataset.slot); A.v5631.setTier('mine'); const rows=[...document.querySelectorAll('#v5631Codex .v5631-row')].map(r=>r.getAttribute('data-v5648-g')); return {rowsN:rows.length, seq:rows.join(''), heads:[...document.querySelectorAll('#v5631Codex .v5648-group')].map(h=>h.textContent.trim())};})()"""))
        s.pg.wait_for_timeout(600)
        step('codex_shot_730', lambda: s.pg.screenshot(path=W + '/c02_codex_mine_sea_730x420.png'))
        s.ev("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
        s.pg.set_viewport_size({'width': 1280, 'height': 720}); s.pg.wait_for_timeout(500)

        # ③ 백은 도심 라벨
        s.ev("(()=>{window.__JIU3D__.switchMap('silver_citadel'); return 1;})()"); s.pg.wait_for_timeout(2400)
        s.ev("(()=>{window.__JIU3D__.v5639.teleportUV(0.50,0.45); return 1;})()"); s.pg.wait_for_timeout(900)
        step('label_city', lambda: s.ev("({mm:(document.getElementById('mmLabelName')||{}).textContent, aria:(document.getElementById('minimapWrap')||{}).getAttribute('aria-label'), title:document.title, zone:(window.__JIU3D__.debugLeaderUV()||{}).zone})"))
        step('shot_label_city', lambda: s.pg.screenshot(path=W + '/c03_silver_city_label_1280.png'))
        s.ev("(()=>{window.__JIU3D__.v5639.teleportUV(0.15,0.50); return 1;})()"); s.pg.wait_for_timeout(900)
        step('label_west', lambda: s.ev("({mm:(document.getElementById('mmLabelName')||{}).textContent, zone:(window.__JIU3D__.debugLeaderUV()||{}).zone})"))
        R['errs'] = s.errs[:10]; R['bad'] = s.bad[:10]
    finally:
        try: s.close()
        except Exception: pass
json.dump(R, open(W + '/verify_c.json', 'w'), ensure_ascii=False, indent=1)
print('SAVED verify_c.json', R.get('steps'))
for k in ('p0_applySea', 'p0_audit_clean', 'p0_cast_loop', 'p0_mage_ok', 'skill_slot_pick', 'codex_mine', 'codex_mine_730', 'label_city', 'label_west', 'errs', 'bad'):
    print('==', k, ':', json.dumps(R.get(k), ensure_ascii=False)[:1100])
