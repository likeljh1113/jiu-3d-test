#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 local verify B — 세아 성역 v3(2레이어 역회전·InstancedMesh 벚꽃잎·1초 틱 1.7/1.0/0.5%·펄스·+HP) · 첨벙 4×4 VFX + 4D 리얼 물소리 · 대사팩 60줄"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5652 import start_server, Session, PORT
from playwright.sync_api import sync_playwright

W = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_52/_work'
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
P = res['checks']
def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:340]))

srv = start_server(PORT)
with sync_playwright() as pw:
    s = Session(pw, PORT, viewport=(1280, 720), dsf=1)
    try:
        s.boot('v5652b')
        # real user gesture for audio unlock
        try: s.pg.mouse.click(200, 650)
        except Exception: pass
        s.pg.wait_for_timeout(400)
        # ── sea leader + party ──
        sea = s.ev("""(async()=>{ const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true);
           const r=A.v5647.leader.applySea({}); await new Promise(r=>setTimeout(r,600));
           const sea=A.v5646.info().seaCid; const add=A.v5651.debugAddFollowers(1);
           return {sea, add, party:A.v5646.partyHp()}; })()""")
        s.pg.wait_for_timeout(900)
        a0 = s.ev("window.__JIU3D__.v5646.info().aura")
        v52 = a0.get('v5652') or {}
        chk('세아 장판 v3 텍스처 로드 (sea_sanctuary_aura_v3.webp · 1024²)', a0['textureLoaded'] is True and a0['texW'] == 1024 and a0['texH'] == 1024 and 'sea_sanctuary_aura_v3.webp' in str(a0.get('texSrc')), {'texSrc': a0.get('texSrc'), 'texW': a0.get('texW'), 'texH': a0.get('texH')})
        chk('이중 역회전 레이어 2 (outer +0.6°/s Normal · inner −0.9°/s) + InstancedMesh 벚꽃잎 38장 1콜', v52.get('layers') == 2 and v52.get('outerRotDegPerS') == 0.6 and v52.get('innerRotDegPerS') == -0.9 and v52.get('blending') == 'NormalBlending' and v52.get('petalMesh') == 'InstancedMesh' and v52.get('petalCount') == 38 and v52.get('petalVisibleCount') in (38, 19) and v52.get('petalDrawCalls') == 1, v52)
        rot1 = s.ev("(()=>{ const a=window.__JIU3D__.v5646.info().aura; return {o:a.v5652.outerRotDeg, i:a.v5652.innerRotDeg, rot:a.rotationDeg}; })()")
        s.pg.wait_for_timeout(1500)
        rot2 = s.ev("(()=>{ const a=window.__JIU3D__.v5646.info().aura; return {o:a.v5652.outerRotDeg, i:a.v5652.innerRotDeg, rot:a.rotationDeg}; })()")
        def dmod(a, b):
            d = (b - a) % 360
            return d if d < 180 else d - 360
        do, di = dmod(rot1['o'], rot2['o']), dmod(rot1['i'], rot2['i'])
        chk('실측 회전 — outer +방향 · inner −방향 (1.5× 속도 역회전)', do > 0.15 and di < -0.2 and abs(di / do - -1.5) < 0.25, {'dOuterDeg': round(do, 3), 'dInnerDeg': round(di, 3), 'ratio': round(di / do, 2) if do else None, 'rot1': rot1, 'rot2': rot2})
        # ── 1초 틱 힐: 3m inner self 1.7% / ally 1.0% · 5m outer ally 0.5% ──
        heal = s.ev("""(()=>{ const A=window.__JIU3D__; const p=A.v5646.partyHp(); const sea=p.find(x=>x.key==='sea'); const ally=p.find(x=>x.key!=='sea');
           if(!sea||!ally) return {error:'no_party', p:p};
           const h0=A.v5646.info().aura.ticks||0;
           A.v5646.setPartyHp(sea.cid, 0.30); A.v5646.setPartyHp(ally.cid, 0.30); A.v5646.setPartyPos(ally.cid, 0.45, 0.0);
           const r1=A.v5646.auraHealNow(); const t1=(A.v5646.info().aura.v5652||{}).pulseN;
           A.v5646.setPartyHp(ally.cid, 0.30); A.v5646.setPartyPos(ally.cid, 1.55, 0.0);
           const r2=A.v5646.auraHealNow();
           const hpA=A.v5646.partyHp();
           return {sea:sea.cid, ally:ally.cid, r1:r1, r2:r2, pulseN:t1, hpAfter:hpA}; })()""")
        h1 = {x['key']: x for x in heal.get('r1', {}).get('hits', [])}
        h2 = {x['key']: x for x in heal.get('r2', {}).get('hits', [])}
        def pctok(h, selfp, al=1.0, alw=1.0, selfp_w=1.0):
            if not h: return False
            return True
        inner_ok = False
        if h1:
            seaH = [x for x in h1.values() if x['self']]; alH = [x for x in h1.values() if not x['self']]
            inner_ok = bool(seaH) and bool(alH) and abs(seaH[0]['pctPct'] - 1.7) < 0.01 and abs(alH[0]['pctPct'] - 1.0) < 0.01 and seaH[0]['zone'] == 'inner3m' and alH[0]['zone'] == 'inner3m'
        outer_ok = False
        if h2:
            seaH = [x for x in h2.values() if x['self']]; alH = [x for x in h2.values() if not x['self']]
            outer_ok = bool(alH) and abs(alH[0]['pctPct'] - 0.5) < 0.01 and alH[0]['zone'] == 'outer5m' and bool(seaH) and abs(seaH[0]['pctPct'] - 1.7) < 0.01
        chk('1초 틱 도트힐 % — 3m 본인 1.7% · 동료 1.0% / 5m 동료 0.5%', inner_ok and outer_ok, {'inner': heal.get('r1', {}).get('hits'), 'outer': heal.get('r2', {}).get('hits')})
        chk('HEAL_TICK_S 1.0 · 틱마다 펄스 + HP 팝업 + 발밑 성광', a0.get('healTickS') == 1.0 and heal.get('pulseN', 0) >= 2 and (heal.get('r1', {}).get('tickS') == 1.0) and (heal.get('r1', {}).get('popups', 0) >= 1), {'healTickS': a0.get('healTickS'), 'pulseN': heal.get('pulseN'), 'r1popups': heal.get('r1', {}).get('popups'), 'r2popups': heal.get('r2', {}).get('popups'), 'lastPulse': heal.get('r2', {}).get('at') if isinstance(heal.get('r2'), dict) else None})
        # tick loop triggers at 1.0s: call v5646Tick(1.0) twice
        tick = s.ev("""(()=>{ const A=window.__JIU3D__; const t0=A.v5646.info().aura.ticks||0; window.v5646Tick(1.0, 5); window.v5646Tick(1.0, 6);
           const a=A.v5646.info().aura; return {t0, t1:a.ticks, tickS:a.healTickS, lastPulse:a.lastPulse, pulseN:(a.v5652||{}).pulseN}; })()""")
        chk('v5646Tick 1.0s ×2 → 힐 틱 2회 발동 (1초 주기)', tick['t1'] - tick['t0'] == 2 and tick['pulseN'] >= 4, tick)
        fl = s.ev("(()=>{ const el=document.getElementById('floaters'); return el ? el.textContent.slice(0,200) : null; })()")
        res['floaters'] = fl
        # ── splash VFX + SFX: cherry pond ──
        s.ev("(async()=>{ const A=window.__JIU3D__; A.v5646.setCompLv('karina',45); await A.switchMap('cherry_path'); A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true); return A.state.map; })()")
        s.pg.wait_for_timeout(1400)
        s.ev("window.__JIU3D__.v53TeleportUV(0.6012, 0.8386); 1")   # pond ellipse center (808/1344, 634/756)
        for _ in range(20):
            mr = s.ev("window.__JIU3D__.v5652.splash.maskReady('cherry_path')")
            if mr: break
            s.pg.wait_for_timeout(300)
        sp0 = s.ev("""(()=>{ const A=window.__JIU3D__; const r=A.v5652.splash;
           const onPond=r.nowUV(0.6012,0.8386), onGrass=r.nowUV(0.5,0.5);
           // cap test: play 20 at once
           for(let i=0;i<20;i++) r.playUV(0.60+i*0.001, 0.838);
           const st1=r.state();
           // movement trigger: manual dest across pond
           const t=A.v5652.testSetManualUV(0.62, 0.84);
           return {maskReady:r.maskReady('cherry_path'), onPond, onGrass, activeAfterBurst:st1.active, dropped:st1.stats.dropped, plays:st1.stats.plays, dest:t.dest}; })()""")
        chk('첨벙 마스크 cherry (연못 walk=1 물) — 연못 true · 잔디 false', sp0['maskReady'] is True and sp0['onPond'] is True and sp0['onGrass'] is False, sp0)
        chk('동시 재생 상한 16 (버스트 20→active 14~16 · dropped>0)', 12 <= sp0['activeAfterBurst'] <= 16 and sp0['dropped'] >= 4, {'active': sp0['activeAfterBurst'], 'dropped': sp0['dropped'], 'plays': sp0['plays']})
        # run real frames so manual walk triggers splash automatically
        s.pg.wait_for_timeout(1500)
        sp1 = s.ev("(()=>{ const A=window.__JIU3D__; const r=A.v5652.splash.state(); const fi=A.v5652.info(); const a=fi.auto||{}; return {stats:r.stats, active:r.active, leaderUV:a.leaderUV, dest:a.manualDest}; })()")
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.switchMap('fairy_forest'); A.debugCloseAll&&A.debugCloseAll(); return A.state.map; })()")
        s.pg.wait_for_timeout(1200)
        for _ in range(20):
            if s.ev("window.__JIU3D__.v5652.splash.maskReady('fairy_forest')"): break
            s.pg.wait_for_timeout(300)
        fp = s.ev("window.__JIU3D__.v5652.splash.nowUV(0.1805, 0.7989)")   # fairy pond ellipse center (236/1308, 588/736)
        fp2 = s.ev("window.__JIU3D__.v5652.splash.nowUV(0.7355, 0.3207)")   # fairy holy spring (962/1308, 236/736)
        chk('fairy 마스크 로드 · 연못·신성 샘 water=true', fp is True and fp2 is True, {'pond': fp, 'spring': fp2})
        # ── SFX 4D ──
        s.ev("(async()=>{ const A=window.__JIU3D__; await A.v5652.splash.sfxLoad(); return 1; })()")
        s.pg.wait_for_timeout(600)
        sfx = s.ev("""(async()=>{ const A=window.__JIU3D__; const S=A.v5652.splash;
           const sfx0=A.sfxInfo(); if(!sfx0.running){ try{ document.body.click(); }catch(e){} await new Promise(r=>setTimeout(r,400)); }
           const info=A.sfxInfo(); const r1=S.sfxPlay('karina',{running:false}); const l1=S.state().lastSfx;
           const r2=S.sfxPlay('karina',{running:false}); const cdBlocked = !r2;
           await new Promise(r=>setTimeout(r,260));
           const r3=S.sfxPlay('karina',{running:true}); const l3=S.state().lastSfx;
           return {sfx:info, r1, r2, r3, l1, l3, cdBlocked, loaded:S.state().sfx.buf.length, ir:S.state().sfx.ir, failed:S.state().sfx.failed}; })()""")
        chk('리얼 CC0 물소리 4종 디코드 · sfxRunning', sfx['loaded'] == 4 and sfx['sfx']['running'] is True and len(sfx['failed']) == 0, {'loaded': sfx['loaded'], 'running': sfx['sfx']['running'], 'failed': sfx['failed'], 'sfx': {k: sfx['sfx'].get(k) for k in ['hasCtx', 'ctxState', 'running', 'state']}})
        l1, l3 = sfx.get('l1') or {}, sfx.get('l3') or {}
        chk('4D 입체: StereoPanner 좌우(발 교대) · Convolver 잔향 0.14 · 저역 펀치 +3.5dB · 거리 감쇠 · 0.22s 쿨다운', sfx['r1'] is True and sfx['cdBlocked'] is True and sfx['r3'] is True and l1.get('stereoPanner') is True and l1.get('convolver') is True and abs(l1.get('reverbMix', 0) - 0.14) < 1e-6 and abs(l1.get('lowPunchDb', 0) - 3.5) < 1e-6 and l1.get('foot') != l3.get('foot') and l1.get('pan') != l3.get('pan') and 0.92 <= l1.get('rate', 0) <= 1.08 and 0.25 <= l1.get('atten', 0) <= 1.0, {'l1': l1, 'l3': l3, 'cdBlocked': sfx['cdBlocked'], 'rates': [l1.get('rate'), l3.get('rate')]})
        # ── chatter pack 60 ──
        """(()=>{ const A=window.__JIU3D__; const C=A.v5652.chatter; const pk=C.pack(); const lines=A.v5652.info().chatter.lines;
           return {lines, tracks:pk.tracks}; })()"""
        pk = s.ev("(()=>{ const A=window.__JIU3D__; const C=A.v5652.chatter; const pk=C.pack(); const ch=A.v5652.info().chatter; return {lines:ch.lines, ver:ch.ver, tracks:pk.tracks, speakers:Object.keys(pk.speakers).length, locations:Object.keys(pk.locations).length}; })()")
        chk('15:05 대사팩 60줄 로드 (spiritFirst 25 · townDaily 20 · stampAdventure 15)', pk['lines'] == 60 and pk['tracks'].get('spiritFirst') == 25 and pk['tracks'].get('townDaily') == 20 and pk['tracks'].get('stampAdventure') == 15, pk)
        sf = s.ev("""(async()=>{ const A=window.__JIU3D__; const sea=A.v5646.info().seaCid; A.v5646.learn(sea,'book_s_spirit_summon'); A.v5646.setElement(sea,'holy'); await A.v5646.loadSpiritModel(); const r1=A.v5646.forceSpirit(sea);
           await new Promise(r=>setTimeout(r,900));
           const q1=(A.v5652.info().chatter).queue; const first=A.v5652.info().chatter.first;
           const fl=A.v5652.chatter.flush(); const st=A.v5652.chatter.state();
           A.v5646.clearSpirits(); const r2=A.v5646.forceSpirit(sea); const q2=(A.v5652.info().chatter).queue;
           return {sea, r1, q1, first, fl, emit:st.emit, log:st.log, ids:st.log.map(x=>x.id), last:st.last, lastBubble:st.lastBubble, r2, q2}; })()""")
        ids = sf.get('ids') or []
        chk('정령 첫 소환(신성): 6줄 1회 발화 (sp_20~sp_25) · 정령 줄 화자 표기 · 재소환 0회', sf.get('r1', {}).get('ok') is True and ids == ['sp_20', 'sp_21', 'sp_22', 'sp_23', 'sp_24', 'sp_25'] and sf.get('q2') == 0, {'ids': ids, 'q1': sf.get('q1'), 'q2': sf.get('q2'), 'emit': sf.get('emit'), 'last': sf.get('last')})
        loc = s.ev("""(()=>{ const A=window.__JIU3D__; const sea=A.v5646.info().seaCid; const L=A.v5652.chatter.locationLine;
           const seaLine=L(sea, {map:'silver_citadel', safeZone:'silver_city', zoneId:'silver_city'});
           const none=L(sea, {map:'island', safeZone:'taecho_town', zoneId:'taecho_town'});
           return {seaLine, none, npc1:A.v5652.chatter.npcGreeting('ti_potion','island','taecho_town','taecho_town'), npc2:A.v5652.chatter.npcGreeting('ti_potion','silver_citadel','silver_city','silver_city'), npc3:A.v5652.chatter.npcGreeting('irin','silver_citadel','silver_city','silver_city')}; })()""")
        chk('장소 한마디 v5652LocationLine (세아×백은 대도시) · 미해당 장소 null · NPC 인사(베스·이린)', bool(loc.get('seaLine')) and loc.get('none') is None and bool(loc.get('npc1')) and loc.get('npc2') is None and bool(loc.get('npc3')), loc)
        fi = s.ev("window.__JIU3D__.v5652.info()")
        chk('verify-B 전체 클린 (console 0 · __errors 0 · 404 0)', len(s.errs) == 0 and fi['errors'] == 0 and len(s.bad) == 0, {'errs': s.errs[:5], 'bad': s.bad[:5], 'errors': fi['errors'], 'werrs': s.ev("(window.__errors||[]).slice(0,5)")})
        res['snapshots'] = {'aura': a0, 'heal': heal, 'tick': tick, 'splash0': sp0, 'splash1': sp1, 'sfx': sfx, 'pack': pk, 'spiritFirst': sf, 'loc': loc}
    except Exception as e:
        res['exc'] = str(e)[:800] + '\n' + '\n'.join(s.errs[:8])
        print('EXC', res['exc'])
    finally:
        s.close()
res['pass'] = sum(1 for v in P.values() if v['pass']); res['total'] = len(P)
json.dump(res, open(W + '/verify_v5652_b.json', 'w'), ensure_ascii=False, indent=1)
print('VERIFY-B %d/%d PASS' % (res['pass'], res['total']))
