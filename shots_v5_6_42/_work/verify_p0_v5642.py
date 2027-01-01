#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 P0 검증 — #84521 여정 '싸우면서 가기' 도착 후 몬스터 조우·실제 공격/처치 + #84538 캠프 평지 스폰·클램핑"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_42/raw'
from harness5642 import sync_playwright, start_server, Session

res = {'checks': {}, 'fails': []}
def chk(name, cond, detail=None):
    res['checks'][name] = {'pass': bool(cond), 'detail': detail}
    if not cond: res['fails'].append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else ' :: ' + str(detail)[:300]))

def wheel_goto(pg, want):
    pg.click('#btnRumor'); pg.wait_for_timeout(1500)
    card = pg.evaluate("()=>document.getElementById('rwCard').innerText")
    def okc(c): return bool(c) and want in c and 'Lv.1~3' in c
    if not okc(card):
        pg.evaluate("()=>{ const b=document.getElementById('rwAllBtn'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(900)
        card = pg.evaluate("()=>document.getElementById('rwCard').innerText")
    for i in range(70):
        if okc(card): break
        pg.evaluate("()=>{ const w=document.getElementById('rumorWheel'); const nodes=Array.from(w.querySelectorAll('.jw-node')); const top=w.querySelector('.jw-node.top'); const cur=top&&top.dataset.i!=null?Number(top.dataset.i):0; if(nodes.length) nodes[(cur+1)%nodes.length].click(); return 1; }")
        pg.wait_for_timeout(380)
        card = pg.evaluate("()=>document.getElementById('rwCard').innerText")
    return card

def run_journey(pg, S, want_zone, shot):
    out = {}
    S.boot('p0_' + want_zone)
    pg.wait_for_timeout(900)
    pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1; }")
    pg.wait_for_timeout(300)
    card = wheel_goto(pg, want_zone)
    pg.wait_for_timeout(400)
    out['icons'] = pg.evaluate("()=>Array.from(document.querySelectorAll('#rumorWheel .jw-im')).map(i=>({src:i.getAttribute('src'), ok:i.complete&&i.naturalWidth>0, w:i.naturalWidth}))")
    out['card'] = (card or '').split('\n')[:4]
    target = pg.evaluate("()=>{ const A=window.__JIU3D__; const it=(A.v5642 && 0)||null; return null; }")
    clicked = pg.evaluate("()=>{ const b=document.querySelector('#rwCard [data-rw=\"go\"][data-mode=\"fight\"]'); if(b){ b.click(); return true; } return false; }")
    out['clicked'] = clicked
    t0 = time.time()
    res_travel = None
    for i in range(150):
        pg.wait_for_timeout(500)
        st = pg.evaluate("()=>{ const A=window.__JIU3D__; const tr=A.v5642.travel(); const h=A.v5642.hero(); return { active:tr.active, T:tr.T, last:tr.last, safe:!!tr.safeZone, hero:h, auto:h&&h.auto }; }")
        if i == 0: out['travelStart'] = {'T': st['T']}
        if st['last'] and not st['active']:
            res_travel = st; break
    out['travel'] = res_travel
    if not res_travel:
        out['timeout'] = True; return out
    out['arrivePos'] = [res_travel['hero']['x'], res_travel['hero']['z']]
    out['arriveSafe'] = res_travel['safe']
    out['autoAfter'] = res_travel['hero']['auto']
    out['assureAtArrive'] = pg.evaluate("()=>window.__JIU3D__.v5642.arrival()")
    # 도착 직후 실제 스폰 활성 → 몬스터 조우/공격/처치까지 관찰
    pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); return 1; }")
    k0 = pg.evaluate("()=>window.__JIU3D__.v5642.prog()")
    seq = []
    for i in range(120):
        pg.wait_for_timeout(600)
        s = pg.evaluate("""()=>{ const A=window.__JIU3D__; const h=A.v5642.hero(); const near=A.v5642.nearEnemies(7).slice(0,3); const st=A.state; return { t:+(performance.now()/1000).toFixed(1), pos:h?[h.x,h.z]:null, target:h?h.target:null, moving:h?h.moving:false, near: near.map(n=>[n.kind,n.d]), kills:A.v5642.prog().kills, patrol: st.autoPatrol||null, aiErr: st.lastAutoAiErr||null, assure: st.lastV5642ArriveAssure||null, force: st.lastV5642ForceRespawn||null, hp: h?h.hp:null }; }""")
        seq.append(s)
        if i == 2 and shot:
            pg.screenshot(path=OUT + '/' + shot + '_arrive.png', timeout=30000)
        if s['kills'] > k0['kills'] and len(seq) > 4:
            break
        if s['patrol'] and s['near'] and any(n[1] < 5 for n in s['near']) and i > 40:
            pass
    out['seq'] = seq[-6:]
    out['nearSeen'] = any(len(s['near']) > 0 for s in seq)
    out['targetSeen'] = any(s['target'] for s in seq)
    out['killDelta'] = seq[-1]['kills'] - k0['kills']
    out['moved'] = bool(seq and seq[-1]['pos'] and out.get('arrivePos') and seq[-1]['pos'] != out['arrivePos'])
    if shot:
        pg.screenshot(path=OUT + '/' + shot + '_fight.png', timeout=30000)
    out['errs'] = S.errs[:6]; out['bad'] = S.bad[:6]
    return out

MODE = sys.argv[1] if len(sys.argv) > 1 else 'audit'
OUTJSON = HERE + '/verify_p0_' + MODE + '.json'
httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    try:
      if MODE == 'audit':
        # ── #84538 구역 감사 (섬 전 구역 캠프 평지·분산) ─────────────────────
        S.boot('p0_audit'); pg.wait_for_timeout(1200)
        audit = pg.evaluate("()=>window.__JIU3D__.v5642.zoneAudit('island')")
        json.dump(audit, open(HERE + '/zone_audit_island_after.json', 'w'), ensure_ascii=False, indent=1)
        zsum = {}
        allflat = True; zoneok = True; minslots = 99
        for k, v in audit.items():
            pl = v['plan'] or {}
            camps = pl.get('camps') or []; slots = pl.get('slots') or []
            cf = sum(1 for c in camps if c['flat']); cz = sum(1 for c in camps if c['zone'] == k)
            sf = sum(1 for s in slots if s['flat'])
            if cf != len(camps): allflat = False
            if cz != len(camps): zoneok = False
            if sf != len(slots): allflat = False
            minslots = min(minslots, len(slots))
            zsum[k] = {'name': v['name'], 'camps': len(camps), 'slots': len(slots), 'flatCamps': cf, 'flatSlots': sf, 'zoneOk': cz, 'cands': pl.get('cands'), 'xs': [min([c['x'] for c in camps]) if camps else None, max([c['x'] for c in camps]) if camps else None], 'zs': [min([c['z'] for c in camps]) if camps else None, max([c['z'] for c in camps]) if camps else None]}
        res['zoneAudit'] = zsum
        chk('#84538 섬 전 구역 캠프·슬롯 100% 평지(walk=255 · shade=0 · 충돌0)', allflat, {k: (v['flatCamps'], v['camps'], v['flatSlots'], v['slots']) for k, v in zsum.items() if v['flatCamps'] != v['camps'] or v['flatSlots'] != v['slots']})
        chk('#84538 캠프가 모두 자기 구역 안', zoneok, [k for k, v in zsum.items() if v['zoneOk'] != v['camps']])
        chk('#84538 전 구역 최소 5슬롯 · 서부 해안가 몰림 해소', minslots >= 5 and zsum['west_coast']['slots'] >= 6, {k: v['slots'] for k, v in zsum.items()})
        chk('#84538 서부 해안가 캠프가 z축으로 넓게 분산', zsum['west_coast']['zs'][1] - zsum['west_coast']['zs'][0] >= 15, zsum['west_coast'])
        # 스폰 클램핑: 비평지 좌표(물/절벽) 소환 → 평지로 보정되는지
        cancel = pg.evaluate("""()=>{ const A=window.__JIU3D__; return 1; }""")
        clamp = pg.evaluate("""()=>{ const A=window.__JIU3D__; let bad=null; for (let x=-30; x<=30 && !bad; x+=0.8) for (let z=30; z<=165 && !bad; z+=0.8) { if (!A.v5642.flatOk(x,z) && A.v5642.arrival) bad=[+x.toFixed(2),+z.toFixed(2)]; }
            if (!bad) return null; let r=null; try { r=A.debugSpawnAt('slime', bad[0], bad[1]); } catch(e) { r=String(e); } const a=A.v5642.arrival(); let near=[]; try { near=A.v5642.nearEnemies(999).filter(e=>Math.hypot(e.x-bad[0], e.z-bad[1])<2.5).slice(0,2); } catch(e) {}
            return { bad: bad, spawned: r, clamp: a.clamp, clampN: a.clampN, near: near }; }""")
        res['clamp'] = clamp
        chk('#84538 비평지 소환 → 평지 클램핑', bool(clamp and clamp.get('clamp')), clamp)
        # 여정 휠 아이콘 webp 로드 실측
        pg.click('#btnRumor'); pg.wait_for_timeout(1600)
        ico = pg.evaluate("()=>Array.from(document.querySelectorAll('#rumorWheel .jw-im')).map(i=>({src:i.getAttribute('src'), ok:i.complete&&i.naturalWidth>0, w:i.naturalWidth}))")
        res['icons'] = ico
        chk('#84354 여정 휠 카테고리 아이콘 webp 로드 (jw-im complete · journey_*.webp)', len(ico) > 0 and all(i['ok'] and 'journey_' in (i['src'] or '') for i in ico), ico[:6])
        pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); if(d){ d.hidden=true; } return 1; }")
      if MODE == 'pier':
        # ── #84521 부두 초원 '싸우면서 가기' → 도착 후 조우·공격·처치 ─────────
        r1 = run_journey(pg, S, '부두 초원', 'p0_pier')
        res['pier'] = r1
        tr = r1.get('travel') or {}
        last = tr.get('last') or {}
        chk('#84521 부두 초원 싸우면서 가기 도착 ok', last.get('ok') is True and last.get('reason') == 'arrived', last)
        chk('#84521 도착 지점이 마을 안전구역 밖', r1.get('arriveSafe') is False, {'pos': r1.get('arrivePos'), 'safe': r1.get('arriveSafe')})
        goal = (tr.get('T') or {})
        chk('#84521 도착 후 AUTO 자동 ON 복귀', r1.get('autoAfter') is True, r1.get('autoAfter'))
        chk('#84521 도착 후 몬스터 조우(반경 7 이내)', r1.get('nearSeen') is True, r1.get('seq'))
        chk('#84521 도착 후 실제 타겟·공격·처치 진행', bool(r1.get('targetSeen')) and (r1.get('killDelta') or 0) >= 1, {'target': r1.get('targetSeen'), 'killDelta': r1.get('killDelta'), 'seq': r1.get('seq')[-2:]})
        chk('#84521 여정 중 콘솔 오류 0 · 404 0', not r1.get('errs') and not r1.get('bad'), {'e': r1.get('errs'), 'b': r1.get('bad')})

      if MODE == 'west':
        # ── #84521·#84538 서부 해안가 '싸우면서 가기' — 도착 후 몬스터 분산·조우·처치 ──
        S.boot('p0_west'); pg.wait_for_timeout(900)
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); return 1; }")
        pg.wait_for_timeout(300)
        tinfo = pg.evaluate("()=>{ const A=window.__JIU3D__; const t=A.v5642.zoneTarget('west_coast'); const r=A.v5642.travelTo('west_coast','fight'); return { tgt: t ? { x:t.x, z:t.z, campArrival:!!t.campArrival, orig:[t.origX,t.origZ], slotIdx:t.slotIdx } : null, r: r }; }")
        res['west_target'] = tinfo
        chk('#84521 서부 해안가 도착 목표 = 캠프 슬롯 기반 (campArrival)', bool(tinfo.get('tgt') and tinfo['tgt'].get('campArrival')), tinfo.get('tgt'))
        seqw = []; arrived = None
        for i in range(140):
            pg.wait_for_timeout(500)
            st = pg.evaluate("()=>{ const A=window.__JIU3D__; const tr=A.v5642.travel(); const h=A.v5642.hero(); return { active:tr.active, last:tr.last, safe:!!tr.safeZone, hero:h }; }")
            if st['last'] and not st['active']:
                arrived = st; break
        res['west_travel'] = arrived
        chk('#84521 서부 해안가 싸우면서 가기 도착 ok · 안전구역 밖', bool(arrived and arrived['last'].get('ok') and arrived['safe'] is False), {'pos': arrived and [arrived['hero']['x'], arrived['hero']['z']], 'last': arrived and arrived['last']})
        chk('#84521 서부 해안가 도착 후 AUTO ON', bool(arrived and arrived['hero']['auto']), arrived and arrived['hero']['auto'])
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); return 1; }")
        k0 = pg.evaluate("()=>window.__JIU3D__.v5642.prog()")
        seq = []
        for i in range(110):
            pg.wait_for_timeout(600)
            s2 = pg.evaluate("""()=>{ const A=window.__JIU3D__; const h=A.v5642.hero(); const near=A.v5642.nearEnemies(8).slice(0,3); const inf=A.spawnerInfo(); const en=(inf.fieldEnemies||[]); const hs=A.v5642.hero(); return { pos:h?[h.x,h.z]:null, target:h?h.target:null, tHp:h?h.targetHp:null, tHpMax:h?h.targetHpMax:null, atk:h?h.attackT:null, near:near.map(n=>[n.kind,n.d,n.hp,n.hpMax]), kills:A.v5642.prog().kills, enemies:(en||[]).length, aliveSlots:inf.aliveSlots, patrol:A.state.autoPatrol||null, heroHp: hs?hs.hp:null }; }""")
            if (s2['tHp'] is not None and s2['tHpMax'] and s2['tHp'] < s2['tHpMax']) or any(n[2] is not None and n[3] and n[2] < n[3] for n in s2['near']) or (s2.get('atk') or -1) >= 0: s2['dmgSeen'] = True
            seq.append(s2)
            if i == 2:
                pg.screenshot(path=OUT + '/p0_west_arrive.png', timeout=30000)
            if s2['kills'] > k0['kills'] and len(seq) > 4: break
            if s2.get('dmgSeen') and len(seq) >= 10: break
        pg.screenshot(path=OUT + '/p0_west_fight.png', timeout=30000)
        res['west_seq'] = seq[-4:]
        chk('#84521 서부 해안가 도착 후 몬스터 조우·타겟', any(len(x['near']) > 0 for x in seq) and any(x['target'] for x in seq), seq[-2:])
        dmg = any(x.get('dmgSeen') for x in seq)
        chk('#84521 서부 해안가 도착 후 실제 공격·처치 진행', seq[-1]['kills'] > k0['kills'] or dmg, {'kills': [k0['kills'], seq[-1]['kills']], 'dmgSeen': dmg, 'seq': seq[-2:]})
        # 스폰된 몬스터가 서부 해안가 구역 안에 고르게 분포 (한 구석 몰림 0)
        spread = pg.evaluate("""()=>{ const A=window.__JIU3D__; A.v5642.forceSpawnAll('west_coast'); return 1; }""")
        pg.wait_for_timeout(2500)
        dist = pg.evaluate("""()=>{ const A=window.__JIU3D__; const near=A.v5642.nearEnemies(9999); const zs=near.filter(e=>e.x<-25 && e.z>90).map(e=>[e.x,e.z]); const xs=zs.map(p=>p[0]), zz=zs.map(p=>p[1]); return zs.length ? { n:zs.length, x:[Math.min(...xs),Math.max(...xs)], z:[Math.min(...zz),Math.max(...zz)] } : { n:0 }; }""")
        res['west_spread'] = dist
        chk('#84538 서부 해안가 몬스터가 구역 전역에 분산 (z 폭 ≥ 12wu)', dist.get('n', 0) >= 5 and (dist['z'][1] - dist['z'][0]) >= 12, dist)
        chk('#84521 서부 해안가 콘솔 오류 0 · 404 0', not S.errs and not S.bad, {'e': S.errs[:4], 'b': S.bad[:4]})
    except Exception as e:
        import traceback; traceback.print_exc(); res['fatal'] = str(e)
    finally:
        try: S.close()
        except Exception: pass
httpd.shutdown()
res['allPass'] = len(res['fails']) == 0 and 'fatal' not in res
print('\n==== P0 SUMMARY (' + MODE + ') ==== fails', res['fails'], 'allPass', res['allPass'])
json.dump(res, open(OUTJSON, 'w'), ensure_ascii=False, indent=1)
