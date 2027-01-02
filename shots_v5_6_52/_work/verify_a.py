#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 local verify A — boot · maps/portals Δ6h · tile tiers (1K/2.5K/4K + 404 demote) · AUTO toggle north-run 0 · journey wheel diet/alive/lock"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright

W = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work'
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
P = res['checks']
def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))

srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5652a')
        info = s.ev("window.__JIU3D__.v5652.info()")
        chk('v5.6.52 title/badge/ver', info['ver'] == 'v5.6.52' and 'v5.6.52' in info['title'] and 'v5.6.52' in (info['badge'] or ''), {'ver': info['ver'], 'title': info['title'], 'badge': info['badge']})
        chk('boot clean (console 0 · __errors 0 · 404 0)', len(s.errs) == 0 and info['errors'] == 0 and len(s.bad) == 0, {'errs': s.errs[:4], 'bad': s.bad[:4], 'errors': info['errors']})
        M = info['maps']
        chk('winter SPAN 58 11×11 · bridge v2 asset', M['winter_field']['SPAN'] == 58 and M['winter_field']['W'] == 27104 and M['winter_field']['H'] == 15246 and M['winter_field']['cols'] == 11 and M['winter_field']['asset'] == 'assets/maps/winter_v2/', {'winter': M['winter_field'], 'bridgeAsset': M['bridge']['asset']})
        chk('bridge v2 zones/spawn/portals 9↔3시', M['bridge']['asset'] == 'assets/maps/bridge_v2/' and M['bridge']['spawn'] == [0.03, 0.5] and any(p['id'] == 'to_island' and p['u'] == 0 and p['v'] == 0.5 for p in M['bridge']['portals']) and any(p['id'] == 'to_gateway' and p['u'] == 1 and p['v'] == 0.5 for p in M['bridge']['portals']), M['bridge']['portals'])
        chk('cherry/fairy new spawns+portals+reserved', M['cherry_path']['spawn'] == [0.06696, 0.51455] and M['fairy_forest']['spawn'] == [0.06881, 0.49728] and any(p['id'] == 'to_next_east' and p['kind'] == 'reserved' for p in M['fairy_forest']['portals']), {'cherryPortals': M['cherry_path']['portals'], 'fairyPortals': M['fairy_forest']['portals']})
        pm = info['portalMatrix']
        chk('portal matrix Δ6h 6쌍 전부 PASS (≤0.25h)', len(pm) == 6 and all(x.get('pass') for x in pm), pm)
        # ── journey wheel diet ──
        s.ev("(()=>{ const A=window.__JIU3D__; A.v5638.openRumor(); return 1; })()")
        s.pg.wait_for_timeout(1800)
        s.ev("(()=>{ const b=document.getElementById('rwAllBtn'); if(b) b.click(); return 1; })()"); s.pg.wait_for_timeout(500)
        w0 = s.ev("window.__JIU3D__.v5652.wheel.state()")
        chk('여정 휠 다이어트 58→15 (12~16) · 보스 4 (≤4) · 보스 Lv.Lv 표기', w0 and w0['total'] == 15 and 12 <= w0['total'] <= 16 and w0['bossCount'] == 4 and w0['visCount'] == 15 and all(str(b.get('label','')).startswith('보스 Lv.') for b in w0['bosses']), {'total': w0 and w0['total'], 'bosses': w0 and w0['bosses'], 'vis': w0 and w0['visCount']})
        wl = s.ev("window.__JIU3D__.v5646.setCompLv('karina', 1); window.__JIU3D__.v5652.wheel.lock({isBossRumor:true,bossLv:45,bossKind:'winter_boss_dragon',bossMapKey:'winter_field',bossName:'백야의 빙룡'}, 'winter_field')")
        wl_ok = s.ev("window.__JIU3D__.v5652.wheel.lock({isBossRumor:true,bossLv:15,bossKind:'lighthouse_keeper',bossMapKey:'bridge',bossName:'등대지기'}, 'bridge')")
        chk('보스 잠금 = 보스 Lv 기준 (Lv.1 → 보스 Lv.45/15 잠금)', wl['locked'] is True and wl['need'] == 45 and wl['isBoss'] is True and wl_ok['need'] == 15 and wl_ok['locked'] is True, {'winter': wl, 'bridge': wl_ok})
        # boss dead → hidden from wheel
        hd = s.ev("""(()=>{ const A=window.__JIU3D__; A.v5652.testForceBossCd('winter_field','winter_boss_dragon',120);
           try{ A.v5638.goRumor(0); }catch(e){} return {stat:A.v5652.wheel.status('winter_field','winter_boss_dragon')}; })()""")
        s.pg.wait_for_timeout(900)
        w1 = s.ev("window.__JIU3D__.v5652.wheel.state()")
        s.ev("window.__JIU3D__.v5652.testClearBossCd('winter_field','winter_boss_dragon'); window.__JIU3D__.v5638.goRumor(0); 1"); s.pg.wait_for_timeout(700)
        w2 = s.ev("window.__JIU3D__.v5652.wheel.state()")
        chk('보스 리스폰 대기 중이면 여정에서 숨김 (vis 15→14 · hiddenBoss≥1 → 복구 15)', w1['visCount'] == 14 and w1['hiddenBoss'] >= 1 and w1['lastHidden'] and w2['visCount'] == 15, {'w0': w0['visCount'], 'w1': w1['visCount'], 'hidden': w1['hiddenBoss'], 'lastHidden': w1['lastHidden'], 'w2': w2['visCount']})
        s.ev("(()=>{ const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll();}catch(e){} return 1; })()"); s.pg.wait_for_timeout(400)
        # ── tile tiers ──
        def tier_probe(q):
            return s.ev("""(q)=>{ try{
              const A=window.__JIU3D__; A.v5651.gfx.set(q); window.v5652TileTierRefresh();
              const info=A.v5652.info(); const ts=info.tiles.tileStream||{};
              return {q:q, gfx:A.v5651.gfx.current().key, tier:info.tiles.tierOf, cur:info.tiles.current, switches:info.tiles.switches, tiles:(ts.tiles||[]).slice(0,3), loaded:ts.loaded, errors:ts.errors, retries:ts.retries};
            }catch(e){return {err:String(e&&e.stack||e)};} }""", q)
        # switch to cherry_path to exercise real tile streaming (raise level so v5651 level locks allow it)
        s.ev("(()=>{ const A=window.__JIU3D__; try{ A.v5646.setCompLv('karina', 45); }catch(e){} return A.v5646.info().seaCid||null; })()")
        sw1 = s.ev("(async()=>{ const A=window.__JIU3D__; A.debugCloseAll&&A.debugCloseAll(); await A.switchMap('cherry_path'); return A.state.map; })()")
        s.pg.wait_for_timeout(1200)
        res['sw1'] = sw1
        t_std = tier_probe('standard'); s.pg.wait_for_timeout(900)
        st_std = s.ev("window.__JIU3D__.v5652.info().tiles")
        t_sleep = tier_probe('sleep'); s.pg.wait_for_timeout(900)
        st_sleep = s.ev("window.__JIU3D__.v5652.info().tiles")
        t_high = tier_probe('high'); s.pg.wait_for_timeout(900)
        st_high = s.ev("window.__JIU3D__.v5652.info().tiles")
        chk('gfxQual 라우팅 sleep→1k · standard→base(2.5K) · high→4k (cherry_path)', t_sleep['gfx'] == 'sleep' and t_sleep['cur']['tier'] == '1k' and 'cherry_1k' in t_sleep['cur']['base'] and t_std['cur']['tier'] == 'base' and 'cherry_v3' in t_std['cur']['base'] and t_high['cur']['tier'] == '4k' and 'cherry_4k' in t_high['cur']['base'], {'sleep': t_sleep['cur'], 'standard': t_std['cur'], 'high': t_high['cur']})
        chk('tileStreamClear 즉시 반영 (switches ≥3) · 실제 로드 URL 티어 일치', st_sleep['switches'] >= 3 and all('cherry_1k' in (x.get('url') or '') for x in (st_sleep['tileStream']['tiles'] or [])) and any('cherry_4k' in (x.get('url') or '') for x in (st_high['tileStream']['tiles'] or [])) and st_high['tileStream']['loaded'] > 0, {'stdSw': st_std['switches'], 'sleepTiles': st_sleep['tileStream']['tiles'][:2], 'highTiles': st_high['tileStream']['tiles'][:2], 'loadedHigh': st_high['tileStream']['loaded']})
        # 404 demote (simulated slot error)
        dem = s.ev("""()=>{ const A=window.__JIU3D__; const before=A.v5652.info().tiles.tierOf.cherry_path;
          const base='assets/maps/cherry_4k/tile_r0_c0.webp?v=5652';
          const hit=window.v5652TileOnError({url:base});
          const after=A.v5652.info().tiles; return {hit, before:before.tier, afterTier:after.tierOf.cherry_path.tier, dem:after.tierOf.cherry_path.demoted, demotions:after.demotions}; }""")
        chk('티어 폴더 404 → 세션 강등 → base 체인 폴백', dem['hit'] is True and dem['before'] == '4k' and dem['afterTier'] == 'base' and dem['dem']['4k'] is True and dem['demotions'] >= 1, dem)
        s.ev("window.__JIU3D__.v5651.gfx.set('standard'); window.__JIU3D__.v5652.tileTier(); 1")
        # tier map availability (all 4 maps 1k/4k folders exist in TILE_TIER config)
        avail = s.ev("(()=>{const C=window.JIU_V5652_CONFIG.TILE_TIER; return Object.keys(C).map(k=>({k, base:C[k].base, t1:C[k]['1k'], t4:C[k]['4k']}));})()")
        chk('티어 표 4맵 (bridge·cherry·fairy·winter) 1k/4k 등록', len(avail) == 4 and all(x['t1'] and x['t4'] for x in avail), avail)
        # ── AUTO toggle north-railing infinite run test on bridge_v2 ──
        sw2 = s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('bridge'); A.debugCloseAll&&A.debugCloseAll(); A.v53TeleportUV(0.10,0.50); return A.state.map; })()")
        s.pg.wait_for_timeout(1200)
        res['sw2'] = sw2
        auto_res = s.ev("""(()=>{ const A=window.__JIU3D__; const out={};
          A.debugNoSpawn(true);
          // warm: AUTO ON at west deck, run 3s real frames
          A.setAuto(true);
          out.map=A.state.map; out.info0=A.v5652.info().auto;
          return out; })()""")
        s.pg.wait_for_timeout(2500)
        pre = s.ev("(()=>{ const A=window.__JIU3D__; const m=A.manualInfo(); const fi=A.v5652.info(); return {leader:m.leader, dest:m.dest, auto:m.auto, diag:fi.auto, resets:fi.autoResets}; })()")
        # toggle OFF → ON via A.setAuto and via cycleAutoMode (A.toggleAuto)
        s.ev("window.__JIU3D__.setAuto(false); 1"); s.pg.wait_for_timeout(700)
        s.ev("window.__JIU3D__.setAuto(true); 1"); s.pg.wait_for_timeout(500)
        r1 = s.ev("(()=>{ const A=window.__JIU3D__; const m=A.manualInfo(); const fi=A.v5652.info(); return {leader:m.leader, dest:m.dest, auto:m.auto, diag:fi.auto, resets:fi.autoResets, lastReset:fi.auto.lastReset}; })()")
        s.ev("window.__JIU3D__.toggleAuto(); 1"); s.pg.wait_for_timeout(400)
        s.ev("(()=>{ const A=window.__JIU3D__; if(!A.v5651.state().auto) A.toggleAuto(); return A.v5651.state().auto; })()"); s.pg.wait_for_timeout(400)
        r2 = s.ev("(()=>{ const A=window.__JIU3D__; const m=A.manualInfo(); const fi=A.v5652.info(); return {leader:m.leader, dest:m.dest, auto:m.auto, diag:fi.auto, resets:fi.autoResets, lastReset:fi.auto.lastReset}; })()")
        # simulate 20s game via v5651.sim + v5652Tick while AUTO on; measure z travel & any walk-0
        sim = s.ev("""(()=>{ const A=window.__JIU3D__; let minZ=99, maxZ=-99; const z0=A.manualInfo().leader.z;
          for(let i=0;i<400;i++){ try{ A.v5651.sim(1,0.05); window.v5652Tick(0.05, i*0.05); }catch(e){}
            const L=A.manualInfo().leader; if(L){ minZ=Math.min(minZ,L.z); maxZ=Math.max(maxZ,L.z); } }
          const fi=A.v5652.info(); const L=A.manualInfo().leader; const dd=fi.auto||{};
          return {z0:z0, leader:L, minZ:+minZ.toFixed(2), maxZ:+maxZ.toFixed(2), diag:dd, resets:fi.autoResets, dest:A.manualInfo().dest, calls:(A.v5651.info().perf||{}).calls}; })()""")
        s.pg.wait_for_timeout(600)
        post = s.ev("(()=>{ const A=window.__JIU3D__; const m=A.manualInfo(); const fi=A.v5652.info(); const e=fi.errors; const w=window.__errors||[]; return {leader:m.leader, dest:m.dest, diag:fi.auto, resets:fi.autoResets, errors:e, werrs:w.slice(0,5), auto:m.auto}; })()")
        chk('AUTO OFF→ON 토글 시 목적지 초기화 (setAuto/resume/toggle 리셋 기록 · resets 증가)', r1['resets'] >= 1 and r2['resets'] > r1['resets'] and r1['lastReset'].get('reason') in ('setAuto', 'resume', 'toggle') and r2['lastReset'].get('reason') in ('setAuto', 'resume', 'toggle'), {'r1': {'dest': r1['dest'], 'resets': r1['resets'], 'lastReset': r1['lastReset']}, 'r2': {'dest': r2['dest'], 'resets': r2['resets'], 'lastReset': r2['lastReset']}})
        chk('AUTO 재개 후 bridge_v2 북쪽 난간 무한 달리기 0 (northRun 0 · walk0Escapes 0 · stallClears 0)', post['diag'] and post['diag'].get('walk0Escapes', 0) == 0 and post['diag'].get('stallClears', 0) == 0 and sim['diag'].get('walk0Escapes', 0) == 0, {'post': post['diag'], 'simDiag': sim['diag'], 'leader': post['leader']})
        chk('AUTO 시뮬 20초 후 리더가 수역/밖으로 이탈 0 (walk=1 · deck v 0.22~0.80)', post['diag'] and post['diag'].get('leaderWalkOk') is True and post['diag'].get('leaderUV') and 0.22 <= post['diag']['leaderUV'][1] <= 0.80 and len(s.bad) == 0, {'diag': post['diag'], 'sim': {'minZ': sim['minZ'], 'maxZ': sim['maxZ']}})
        # walk=0 destination rejected by setManualDest
        rej = s.ev("""(()=>{ const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false);
           const w={}; try{ w.walkSea=A.v5652.walkOkUV('bridge',0.5,0.06); w.walkDeck=A.v5652.walkOkUV('bridge',0.5,0.5); w.setSea=A.v5652.testSetManualUV(0.5,0.06); w.setDeck=A.v5652.testSetManualUV(0.5,0.5); }catch(e){w.err=String(e&&e.stack||e);}
           return w; })()""")
        chk('walk=0(바다) 목적지 금지 — setManualDest 거부/스냅 · deck 허용', rej.get('walkSea') is False and rej.get('walkDeck') is True and (rej.get('setSea', {}).get('dest') is None or rej.get('setSea', {}).get('snaps', 0) >= 1) and rej.get('setDeck', {}).get('dest') is not None, rej)
        fi = s.ev("window.__JIU3D__.v5652.info()")
        chk('local 전체 클린 (console 0 · __errors 0 · 404 0)', len(s.errs) == 0 and fi['errors'] == 0 and len(s.bad) == 0, {'errs': s.errs[:5], 'bad': s.bad[:5], 'errors': fi['errors'], 'werrs': s.ev("(window.__errors||[]).slice(0,5)")})
        res['snapshots'] = {'auto': {'pre': pre, 'r1': r1, 'r2': r2, 'sim': sim, 'post': post}, 'tiers': {'std': st_std, 'sleep': st_sleep, 'high': st_high, 'demote': dem}, 'wheel': {'w0': w0, 'w1': w1, 'w2': w2}}
    except Exception as e:
        res['exc'] = str(e)[:800] + '\n' + '\n'.join(s.errs[:8])
        print('EXC', res['exc'])
    finally:
        s.close()
res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(W + '/verify_v5652_a.json', 'w'), ensure_ascii=False, indent=1)
print('VERIFY-A %d/%d PASS' % (res['pass'], res['total']))
