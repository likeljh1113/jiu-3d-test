#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.30 로컬 검증 — 전 plan 항목 + steering(엘린 v2 10발 유도·1.4wu·0.55wu 넉백·경직 0) 실측 · raw 스크린샷 · metrics_v5630.json"""
import sys, json, os, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_30/raw'; os.makedirs(RAW, exist_ok=True)
M = {}
MP = f'{ROOT}/shots_v5_6_30/metrics_v5630.json'


def save():
    json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def prep(s, zone='mushroom'):
    s.ev("(z)=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugTeleportZone(z); return 1;}", zone)
    s.pg.wait_for_timeout(1400)


def equip(s, key):
    r = s.ev("(k=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp(k); V.setParty([c.id]); return {comp:c, party:A.state.v5630 ? undefined : undefined};})", key)
    s.pg.wait_for_timeout(1900)
    return r


def shot_beat(s, t, name, extra_js=None):
    if extra_js: s.ev(extra_js)
    s.ev("(t=>{const A=window.__JIU3D__; A.v5630.freeze(true); return A.v5630.setClock(t);})", t)
    s.pg.wait_for_timeout(320)
    s.pg.screenshot(path=f'{RAW}/{name}.png')


# ═══════════════════ 1) 엘린 · 벨라 ═══════════════════
def sec_skill_elin_bella():
    with sync_playwright() as p:
        httpd = start_server(port=8991); s = Session(p, port=8991, viewport=(1280, 720))
        try:
            s.boot('v5630v_elin'); prep(s)
            equip(s, 'elin')
            # ─ 엘린: 반경 1.4wu — 안(1.2wu) 2마리 + 밖(1.75wu) 1마리
            r = s.ev("""(()=>{
              const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
              const u=V.unitOf('elin');
              const ex=(k,x,z)=>{ const r=A.v5629.spawnExact(k,x,z); return r?{id:r.id,hp:r.hp,hpMax:r.hpMax}:null; };
              const e1=ex('slime', u.x+1.2, u.z+0.05);
              const e2=ex('slime', u.x+1.2, u.z-1.10);
              const e3=ex('slime', u.x+1.2, u.z+1.75);
              const ids=[e1.id,e2.id,e3.id]; const hp0={}; ids.forEach(id=>hp0[id]=50);
              const cast=V.castNow('elin');
              const l=V.last().elin;
              const fx=V.fx();
              const LV=id=>{const t=A.v5629.enemies().find(e=>e.id===id); return t?{id:t.id,hp:t.hp,kbT:t.kbT,kbv:t.kbv,stunT:t.stunT,x:t.x,z:t.z}:null;};
              return {u, ids, hp0, cast:{ok:cast.ok, err:cast.error||null}, last:l, fx:fx.map(f=>({id:f.id,type:f.type,kind:f.kind,sheet:f.sheet,sizeWu:f.sizeWu,contentWu:f.contentWu,delay:f.delay,dur:f.dur,frame:f.frame,anchor:f.anchor,rotZ:f.rotZ,curOpacity:f.curOpacity,k:f.k,side:f.side})),
                kb:ids.map(LV)};
            })()""")
            M['elin_cast'] = r
            print('[elin] cast radius', r['last']['radius'], 'diam', r['last']['diameter'], 'targets', r['last']['enemies'], 'kbCount', r['last']['kbCount'], 'pct', r['last']['totalPct'])
            # 0.05초 스텝으로 전탄 착탄 시각·총딜 실측
            steps = []
            for i in range(12):
                st = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.advance(0.05); const L=V.last().elin;
                  const en=A.v5629.enemies().map(e=>({id:e.id,hp:Math.round(e.hp),kbT:+e.kbT.toFixed(3),stunT:+(e.stunT||0).toFixed(2)}));
                  const fx=V.fx().filter(f=>f.type==='missile').map(f=>({k:f.k,t:+f.t.toFixed(3),pos:f.pos}));
                  return {t:+(0.05*%d).toFixed(2), applied:L.applied, appliedPct:L.appliedPct, packets:L.packets.map(p=>({k:p.k,tg:p.targetId,at:p.impactAt,ap:p.applied,d:p.appliedDmg||p.dmg})), en, aliveMissiles:fx.length};})()""" % (i + 1))
                steps.append(st)
            M['elin_steps'] = steps
            fin = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const L=V.last().elin; const en=A.v5629.enemies();
              const byId={}; en.forEach(e=>byId[e.id]={hp:Math.round(e.hp),hpMax:Math.round(e.hpMax),kbT:+e.kbT.toFixed(3),stunT:+(e.stunT||0).toFixed(3)});
              const totalDmg = L.packets.reduce((a,p)=>a+(p.appliedDmg|| (p.k===0?p.dmg:0)),0);
              return {applied:L.applied, appliedPct:L.appliedPct, lastImpact:L.lastImpactAt, packets:L.packets.map(p=>({k:p.k,tg:p.targetId,at:p.impactAt,ap:p.applied,dm:p.appliedDmg||p.dmg})), totalDmg, skillPow:L.skillPow, ratio:+(totalDmg/(L.skillPow*L.missiles)).toFixed(3), en:byId, fxMissiles:V.fx().filter(f=>f.type==='missile').length, fxAll:V.fx().length};})()""")
            M['elin_final'] = fin
            print('[elin] final applied', fin['applied'], 'totalDmg', fin['totalDmg'], 'ratio', fin['ratio'], 'en', json.dumps(fin['en']))
            # 넉백 실이동 — 별도 표적 1마리, unfreeze 후 kbT 종료까지 추적
            kbm = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(false); A.v5629.killAll(); V.freeze(true); V.resetLast();
              const u=V.unitOf('elin'); const sp=A.v5629.spawnExact('slime', u.x+1.15, u.z+0.05); const x0=sp.x,z0=sp.z,id=sp.id;
              const cast=V.castNow('elin'); const e=A.v5629.enemies().find(t=>t.id===id);
              V.freeze(false);
              window.__kbw={x0,z0,id,ux:u.x,uz:u.z,seen:false,t0:performance.now()};
              return {x0,z0,id,cast:{ok:cast.ok},kbT:e.kbT,kbv:e.kbv,stunT:e.stunT};})()""")
            moved = None
            for i in range(40):
                s.pg.wait_for_timeout(300)
                moved = s.ev("""(()=>{const A=window.__JIU3D__; const w=window.__kbw; const e=A.v5629.enemies().find(x=>x.id===w.id); if(!e) return {gone:true, ms:performance.now()-w.t0};
                  const d=Math.hypot(e.x-w.x0,e.z-w.z0); const out={d:+d.toFixed(3), kbT:+e.kbT.toFixed(3), ms:Math.round(performance.now()-w.t0), dx:+(e.x-w.x0).toFixed(3), dz:+(e.z-w.z0).toFixed(3), stunT:+(e.stunT||0).toFixed(3), hp:Math.round(e.hp)};
                  if (A.v5630.last().elin) { const p=A.v5630.last().elin.packets; out.applied=A.v5630.last().elin.applied; } return out;})()""")
                if moved and (moved.get('kbT', 1) <= 0.001 or moved.get('gone')): break
            M['elin_kb_move'] = {'init': kbm, 'final': moved}
            print('[elin] kb move', json.dumps(moved, ensure_ascii=False)[:200])
            # 보스 넉백 면역
            kb_boss = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); A.v5629.killAll(); V.resetLast();
              const u=V.unitOf('elin'); const sp=A.v5629.spawnExact('morgas_boss', u.x+1.1, u.z+0.05);
              const cast=V.castNow('elin'); const L=V.last().elin;
              const en=A.v5629.enemies().map(e=>({id:e.id,kind:e.kind,x:+(e.x-u.x).toFixed(2),z:+e.z.toFixed(2),hp:Math.round(e.hp)}));
              return {cast:{ok:cast.ok, err:cast.error||null}, spawnId:sp?sp.id:null, enemies:en, kbCount:L?L.kbCount:null, kbIds:L?L.kbIds:null, targets:L?L.targets:null};})()""")
            M['elin_kb_boss'] = kb_boss
            print('[elin] boss kb', json.dumps(kb_boss, ensure_ascii=False)[:400])
            # 4박자 스크린샷 (새 시전 · 고정 시계)
            s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; A.v5629.killAll(); V.resetLast(); const u=V.unitOf('elin');
              A.v5629.spawnExact('slime', u.x+1.25, u.z+0.05); A.v5629.spawnExact('slime', u.x+0.9, u.z-0.9); A.v5629.spawnExact('slime', u.x+2.0, u.z+0.4);
              V.freeze(true); V.castNow('elin'); return 1;})()""")
            for (tt, nm) in [(0.083, 'ver_elin_t083'), (0.208, 'ver_elin_t208'), (0.292, 'ver_elin_t292'), (0.458, 'ver_elin_t458')]:
                shot_beat(s, tt, nm)
                if tt == 0.208:
                    M['elin_fx208'] = s.ev("(()=>window.__JIU3D__.v5630.fx())()")
            M['elin_fx458'] = s.ev("(()=>window.__JIU3D__.v5630.fx())()")

            # ─ 벨라
            s.ev("(()=>{const A=window.__JIU3D__; A.v5630.freeze(false); return 1;})()")
            equip(s, 'bella')
            rb = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
              const u=V.unitOf('bella');
              const e1=A.v5629.spawnExact('slime', u.x+1.5, u.z+0.05);
              const e2=A.v5629.spawnExact('slime', u.x+1.5, u.z+1.50);
              const e3=A.v5629.spawnExact('slime', u.x+1.5, u.z-2.40);
              const cast=V.castNow('bella'); const l=V.last().bella;
              const LV=id=>{const t=A.v5629.enemies().find(e=>e.id===id); return t?{id:t.id,hp:Math.round(t.hp),hpMax:t.hpMax,stunT:t.stunT,dist:+Math.hypot(t.x-e1.x,t.z-e1.z).toFixed(2)}:null;};
              return {u, ids:[e1.id,e2.id,e3.id], hp0:{e1:50,e2:50,e3:50}, en:[e1.id,e2.id,e3.id].map(LV), cast:{ok:cast.ok}, last:l, fx:V.fx().map(f=>({id:f.id,type:f.type,kind:f.kind,sheet:f.sheet,sizeWu:f.sizeWu,contentWu:f.contentWu,delay:f.delay,dur:f.dur,frames:f.frames,fps:f.fps,curOpacity:f.curOpacity}))};})()""")
            M['bella_cast'] = rb
            print('[bella] hits', rb['last']['hitCount'], 'radius', rb['last']['radius'], 'diam', rb['last']['diameter'], 'decal', rb['last']['decalScale'], 'content', rb['last']['decalContentWu'])
            # 프레임별 앵커 매핑 실측 (t = f*1/24 + ε)
            fb = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const out=[];
              for (const t of [0.01,0.05,0.09,0.13,0.18,0.21,0.26,0.30,0.43,0.50]) { V.setClock(t); const f=V.fx().find(x=>x.sheet==='bella_meteor'); out.push({t, frame:f?f.frame:null, tick:f?f.tick:null, anchor:f?f.anchor:null, op:f?f.curOpacity:null}); }
              const d=V.fx().find(x=>x.kind==='bella_decal'); return {out, decal:d?{sizeWu:d.sizeWu,contentWu:d.contentWu,op:d.curOpacity}:null};})()""")
            M['bella_frames'] = fb
            print('[bella] frames', json.dumps(fb['out'], ensure_ascii=False)[:260])
            # 스크린샷용 새 시전
            s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; A.v5629.killAll(); V.resetLast(); const u=V.unitOf('bella');
              A.v5629.spawnExact('slime', u.x+1.5, u.z+0.05); A.v5629.spawnExact('slime', u.x+1.1, u.z+1.1);
              V.freeze(true); V.castNow('bella'); return 1;})()""")
            for (tt, nm) in [(0.083, 'ver_bella_t083'), (0.208, 'ver_bella_t208'), (0.250, 'ver_bella_t250'), (0.417, 'ver_bella_t417')]:
                shot_beat(s, tt, nm)
            M['bella_after'] = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; return {en:A.v5629.enemies().map(e=>({id:e.id,hp:Math.round(e.hp),stunT:+(e.stunT||0).toFixed(2)})), last:V.last().bella};})()")
            M['errs_s1'] = s.errs[:6]; M['bad_s1'] = s.bad[:6]
            print('[s1] errs', s.errs[:3], 'bad', s.bad[:3])
        finally:
            try: s.close()
            except Exception: pass
            httpd.shutdown(); httpd.server_close()


# ═══════════════════ 2) 카이엔 · 아린 ═══════════════════
def sec_skill_kaien_arin():
    with sync_playwright() as p:
        httpd = start_server(port=8992); s = Session(p, port=8992, viewport=(1280, 720))
        try:
            s.boot('v5630v_ka'); prep(s)
            equip(s, 'kaien')
            rk = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
              const u=V.unitOf('kaien');
              const e1=A.v5629.spawnExact('slime', u.x+0.9, u.z+0.05);
              const e2=A.v5629.spawnExact('slime', u.x+0.9, u.z+0.75);
              const cast=V.castNow('kaien'); const L=V.last();
              const jp=V.jumpProbe('kaien');
              const en=A.v5629.enemies().map(e=>({id:e.id,hp:Math.round(e.hp),stunT:e.stunT,x:e.x,z:e.z}));
              return {u, ids:[e1.id,e2.id], cast:{ok:cast.ok}, en, kaien:L.kaien, jump:L.jump, jumpProbe:jp, pending:V.pending(), fx:V.fx().map(f=>({id:f.id,type:f.type,kind:f.kind,sheet:f.sheet,sizeWu:f.sizeWu,contentWu:f.contentWu,delay:f.delay,dur:f.dur,rotZ:f.rotZ,curOpacity:f.curOpacity}))};})()""")
            M['kaien_cast'] = rk
            print('[kaien] 1타', json.dumps({'single': rk['kaien']['singleWu'], 'jumpWu': rk['kaien']['jumpWu'], 'hits': rk['kaien']['hitCount'], 'rot': rk['kaien']['flashRot'], 'decalRot': rk['kaien']['decalRot'], 'jumpMax': rk['jumpProbe']['max'], 'pending': rk['pending']}, ensure_ascii=False))
            shot_beat(s, 0.083, 'ver_kaien_t083')
            # 2박자 대기열 실제 발동 (advance 0.35)
            rk2 = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.advance(0.35); const L=V.last(); const en=A.v5629.enemies();
              const fx=V.fx();
              return {second:L.kaienSecond, spear:L.kaien && L.kaien.second, pending:V.pending(), en:en.map(e=>({id:e.id,hp:Math.round(e.hp),stunT:+(e.stunT||0).toFixed(3)})), fx:fx.map(f=>({id:f.id,type:f.type,sheet:f.sheet,sizeWu:f.sizeWu,t:+f.t.toFixed(3),delay:f.delay,curOpacity:f.curOpacity}))};})()""")
            M['kaien_second'] = rk2
            print('[kaien] 2타', json.dumps({'second': {k: rk2['second'][k] for k in ['hit', 'dmg', 'stunSec', 'stunApplied', 'boss', 'fullStun', 'targetId']}, 'en': rk2['en']}, ensure_ascii=False))
            # 2타 스크린샷 — 2타 플립북을 f6(0.25s) 로
            tid = None
            for f in rk2['fx']:
                if f['sheet'] == 'kaien_thunder': tid = f['id']; break
            if tid is not None:
                s.ev("(id=>{const V=window.__JIU3D__.v5630; V.freeze(true); return V.setClockSince(id, 0.25);})", tid)
                s.pg.wait_for_timeout(320)
                s.pg.screenshot(path=f'{RAW}/ver_kaien_t400.png')
            # 1타 단일 대상 확인 — 2타에서도 두 번째 적 미피해
            # ─ 아린
            s.ev("(()=>{window.__JIU3D__.v5630.freeze(false); return 1;})()")
            equip(s, 'arin')
            ra = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
              const u=V.unitOf('arin');
              const e1=A.v5629.spawnExact('slime', u.x+1.5, u.z+0.05);
              const e2=A.v5629.spawnExact('slime', u.x+1.5, u.z+1.05);
              const e3=A.v5629.spawnExact('slime', u.x+1.5, u.z-2.30);
              const cast=V.castNow('arin'); const L=V.last().arin;
              const kbs=A.v5629.enemies().map(t=>({id:t.id,hp:Math.round(t.hp),stunT:t.stunT,kbT:+t.kbT.toFixed(2),kbv:t.kbv}));
              return {u, ids:[e1.id,e2.id,e3.id], cast:{ok:cast.ok}, en:kbs, last:L, fx:V.fx().map(f=>({id:f.id,type:f.type,kind:f.kind,sheet:f.sheet,sizeWu:f.sizeWu,contentWu:f.contentWu,delay:f.delay,dur:f.dur,curOpacity:f.curOpacity}))};})()""")
            M['arin_cast'] = ra
            print('[arin] hits', ra['last']['hitCount'], 'pulls', ra['last']['pullCount'], 'r', ra['last']['radius'], 'diam', ra['last']['diameter'], 'en', json.dumps(ra['en']))
            shot_beat(s, 0.208, 'ver_arin_t208')
            s.ev("(()=>window.__JIU3D__.v5630.setClock(0.333))()"); s.pg.wait_for_timeout(300); s.pg.screenshot(path=f'{RAW}/ver_arin_t333.png')
            # 프레임 앵커 — arin_rift 전 프레임 0.505
            af = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const out=[]; for (const t of [0.01,0.09,0.13,0.26,0.34,0.43,0.50]) { V.setClock(t); const f=V.fx().find(x=>x.sheet==='arin_rift'); out.push({t, frame:f?f.frame:null, anchor:f?f.anchor:null}); } const d=V.fx().find(x=>x.kind==='arin_decal'); return {out, decal:d?{sizeWu:d.sizeWu,contentWu:d.contentWu}:null};})()""")
            M['arin_frames'] = af
            print('[arin] frames', json.dumps(af['out'], ensure_ascii=False)[:240])
            # 일반 적 흡인 실이동 (unfreeze 후 kbT 종료까지)
            abm = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(false); A.v5629.killAll(); V.freeze(true); V.resetLast();
              const u=V.unitOf('arin'); const m=A.v5629.spawnExact('slime', u.x+1.6, u.z+0.05); const sp=A.v5629.spawnExact('slime', u.x+1.6, u.z+1.05);
              const x0=sp.x, z0=sp.z, id=sp.id, cx=m.x, cz=m.z;
              const cast=V.castNow('arin'); const e=A.v5629.enemies().find(t=>t.id===id); V.freeze(false);
              window.__apw={x0,z0,id,cx:cx,cz:cz}; return {x0,z0,id,cx:cx,cz:cz,d0:+Math.hypot(x0-cx,z0-cz).toFixed(3),cast:{ok:cast.ok},kbT:e.kbT,kbv:e.kbv};})()""")
            amv = None
            for i in range(30):
                s.pg.wait_for_timeout(250)
                amv = s.ev("""(()=>{const w=window.__apw; const A=window.__JIU3D__; const e=A.v5629.enemies().find(x=>x.id===w.id); if(!e) return {gone:true};
                  return {dx:+(e.x-w.x0).toFixed(3), dz:+(e.z-w.z0).toFixed(3), moved:+Math.hypot(e.x-w.x0, e.z-w.z0).toFixed(3), dNow:+Math.hypot(e.x-w.cx, e.z-w.cz).toFixed(3), kbT:+e.kbT.toFixed(3), hp:Math.round(e.hp)};})()""")
                if amv and (amv.get('kbT', 1) <= 0.001 or amv.get('gone')): break
            M['arin_pull_move'] = {'init': abm, 'final': amv}
            print('[arin] pull move', json.dumps(amv, ensure_ascii=False)[:200])
            M['errs_s2'] = s.errs[:6]; M['bad_s2'] = s.bad[:6]
            print('[s2] errs', s.errs[:3], 'bad', s.bad[:3])
        finally:
            try: s.close()
            except Exception: pass
            httpd.shutdown(); httpd.server_close()


# ═══════════════════ 3) 영웅 편입 · 망토 · 갤러리 ═══════════════════
def sec_heroes():
    with sync_playwright() as p:
        httpd = start_server(port=8993); s = Session(p, port=8993, viewport=(1280, 720))
        try:
            s.boot('v5630v_hero'); s.pg.wait_for_timeout(600)
            info = s.ev("(()=>{const A=window.__JIU3D__; const i=A.v5630.info(); return {version:i.version, title:i.title, badge:i.badge, heroes:i.heroes, assets:Object.keys(i.assets).map(k=>k+':'+(i.assets[k].loaded?'ok':'MISSING')).join(','), skills:i.skills};})()")
            M['info'] = info
            print('[heroes] arin', json.dumps(info['heroes']['arin'], ensure_ascii=False)[:420])
            print('[heroes] irin', json.dumps(info['heroes']['irin'], ensure_ascii=False)[:260])
            # 4인 컴프 생성 + 스킬 슬롯/스킬 정의
            comps = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const out={}; for (const k of ['elin','bella','kaien','arin']) out[k]=V.makeComp(k); return out;})()")
            M['comps'] = comps
            M['slots'] = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const out={}; for (const c of ['karina']) out.leader=V.heroSlots(c); return out;})()")
            # 아린 리더 전환 + 스킬 슬롯
            led = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const r=V.leaderArin(); return r;})()")
            s.pg.wait_for_timeout(1800)
            led2 = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const l=A.v5628.leader(); return {lead:l, slots:V.heroSlots('karina'), loadedArin: !!A.state.loaded.arin, loadedIrin: !!A.state.loaded.irin, cape: V.capeOf('arin'), unit: V.unitOf('arin')};})()""")
            M['leader_arin'] = {'set': led, 'after': led2}
            print('[heroes] leader arin', json.dumps({'name': led2['lead']['name'], 'key': led2['lead']['key'], 'slots': [(x['id'], x['kind']) for x in (led2['slots']['slots'] if led2['slots'] else [])], 'cape': led2['cape'].get('capeKind'), 'loadedArin': led2['loadedArin']}, ensure_ascii=False))
            s.pg.screenshot(path=f'{RAW}/ver_arin_leader_battle.png')
            # 망토 — 전설 4인 + 이린 유무
            capes = {}
            s.ev("(k=>{const A=window.__JIU3D__; const V=A.v5630; return 1;})", 'x')
            for k in ['elin', 'bella', 'kaien']:
                s.ev("(k=>{const A=window.__JIU3D__; const V=A.v5630; V.setParty([V.makeComp(k).id]); return 1;})", k)
                s.pg.wait_for_timeout(2300)
                capes[k] = s.ev("(k=>window.__JIU3D__.v5630.capeOf(k))", k)
            # 망토 펄럭임(클럭 변화) — 아린 리더
            s.ev("(()=>{const A=window.__JIU3D__; A.v5630.setParty([]); return 1;})()")
            s.pg.wait_for_timeout(1500)
            c0 = s.ev("(()=>window.__JIU3D__.v5630.capeOf('arin'))()")
            s.pg.wait_for_timeout(900)
            c1 = s.ev("(()=>{const A=window.__JIU3D__; return A.v5630.capeOf('arin');})()")
            M['capes'] = {'elin': capes.get('elin'), 'bella': capes.get('bella'), 'kaien': capes.get('kaien'), 'arin_t0': c0, 'arin_t1': c1}
            print('[heroes] capes', {k: ((v or {}).get('hasCape'), (v or {}).get('kindInfo') or (v or {}).get('capeKind') or (v or {}).get('error')) for k, v in M['capes'].items()})
            # 갤러리 — 아린(망토) · 이린(망토 없음) · 엘린(반망토)
            for k, nm in [('arin', 'ver_gallery_arin'), ('irin', 'ver_gallery_irin'), ('elin', 'ver_gallery_elin')]:
                s.ev("(k=>{const A=window.__JIU3D__; A.setView('closeup'); A.selectGalleryChar(k); return A.state.galleryChar;})", k)
                s.pg.wait_for_timeout(2600)
                s.pg.screenshot(path=f'{RAW}/{nm}.png')
                M['gallery_' + k] = s.ev("(k=>{const A=window.__JIU3D__; const V=A.v5630; const card=document.getElementById('galleryCard'); return {char:A.state.galleryChar, view:A.state.view, card:card?card.textContent:null, cape: V.capeOf(k)};})", k)
                gv = M['gallery_' + k] if isinstance(M['gallery_' + k], dict) else {}
                print('[gallery]', k, gv.get('char'), '|', (gv.get('card') or '')[:60], '| hasCape', (gv.get('cape') or {}).get('hasCape'))
            # 갤러리 스크린샷 크롭용 정보
            M['errs_s3'] = s.errs[:6]; M['bad_s3'] = s.bad[:6]
            print('[s3] errs', s.errs[:3], 'bad', s.bad[:3])
        finally:
            try: s.close()
            except Exception: pass
            httpd.shutdown(); httpd.server_close()


# ═══════════════════ 4) 쌍둥이 NPC · [지인 할인 10%] ═══════════════════
def sec_npc():
    with sync_playwright() as p:
        httpd = start_server(port=8994); s = Session(p, port=8994, viewport=(1280, 720))
        try:
            s.boot('v5630v_npc'); s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return A.switchMap('silver_citadel');})()")
            s.pg.wait_for_timeout(4000)
            noA = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; return {npcs:V.npcs(), disc:V.discount(), cape:V.capeOf('arin')};})()")
            M['npc_silver_no_arin'] = noA
            print('[npc] no-arin scroll npc:', json.dumps([n for n in noA['npcs'] if n['role'] == 'scroll'][0], ensure_ascii=False)[:300])
            s.pg.screenshot(path=f'{RAW}/ver_npc_arin.png')
            s.ev("(()=>{const A=window.__JIU3D__; A.v5630.openScrollShop('sc_scroll'); return 1;})()"); s.pg.wait_for_timeout(500)
            M['shop_no_arin'] = s.ev("(()=>window.__JIU3D__.v5630.shopText())()")
            s.pg.screenshot(path=f'{RAW}/ver_shop_arin.png')
            try: s.ev("(()=>{const A=window.__JIU3D__; if (typeof closeTownNpcShop === 'function') closeTownNpcShop(); else { const b=document.getElementById('npcShopClose'); if (b) b.click(); } return 1;})()")
            except Exception: pass
            s.pg.wait_for_timeout(300)
            c = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp('arin'); const p=V.setParty([c.id]); return {c, p};})()")
            s.pg.wait_for_timeout(2600)
            wA = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; return {npcs:V.npcs(), disc:V.discount(), capeArin:V.capeOf('arin')};})()")
            M['npc_silver_arin'] = wA
            print('[npc] arin-in-party scroll npc:', json.dumps([n for n in wA['npcs'] if n['role'] == 'scroll'][0], ensure_ascii=False)[:360])
            print('[npc] discount', json.dumps(wA['disc'], ensure_ascii=False))
            s.pg.screenshot(path=f'{RAW}/ver_npc_irin_sub.png')
            s.ev("(()=>{const A=window.__JIU3D__; A.debugSetLumen(300000); A.v5630.openScrollShop('sc_scroll'); return 1;})()"); s.pg.wait_for_timeout(500)
            M['shop_arin'] = s.ev("(()=>window.__JIU3D__.v5630.shopText())()")
            s.pg.screenshot(path=f'{RAW}/ver_shop_irin_discount.png')
            # 6종 실구매 가격 실측
            buys = {}; l0 = s.ev("(()=>window.__JIU3D__.v5629.pots().lumen)()")
            for k in ['return', 'tele', 'armor', 'stone', 'jewel', 'weapon']:
                buys[k] = s.ev("(k=>window.__JIU3D__.v5629.buyScroll(k))(\"%s\")" % k)
                s.pg.wait_for_timeout(140)
            l1 = s.ev("(()=>window.__JIU3D__.v5629.pots().lumen)()")
            M['buys_arin'] = {'buys': buys, 'lumenBefore': l0, 'lumenAfter': l1, 'spent': l0 - l1}
            print('[npc] buys', {k: (v.get('price') if isinstance(v, dict) else v) for k, v in buys.items()}, 'spent', l0 - l1)
            try: s.ev("(()=>{const A=window.__JIU3D__; if (typeof closeTownNpcShop === 'function') closeTownNpcShop(); else { const b=document.getElementById('npcShopClose'); if (b) b.click(); } return 1;})()")
            except Exception: pass
            # 아린 없는 파티 — 할인 원복 확인 (다시 성채 NPC 아린)
            s.ev("(()=>{const A=window.__JIU3D__; A.v5630.setParty([]); return 1;})()")
            s.pg.wait_for_timeout(2500)
            back = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; return {npc:[V.npcs()].map(a=>a.filter(n=>n.role==='scroll').map(n=>({name:n.name,modelKey:n.modelKey,sub:n.substitute,hasCape:n.hasCape,capeKind:n.capeKind}))), disc:V.discount().disc};})()")
            M['npc_back_to_arin'] = back
            print('[npc] back', json.dumps(back, ensure_ascii=False)[:300])
            # 섬 이린 NPC
            s.ev("(()=>{const A=window.__JIU3D__; return A.switchMap('island');})()"); s.pg.wait_for_timeout(3500)
            isl = s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; return {npcs:V.npcs(), defs:V.npcDefs('talking_island')};})()")
            M['npc_island'] = {'scroll': [n for n in isl['npcs'] if n['role'] == 'scroll'], 'defs': [d for d in (isl['defs'] or []) if d.get('shopType') == 'scroll']}
            print('[npc] island scroll:', json.dumps(M['npc_island']['scroll'], ensure_ascii=False)[:300])
            M['errs_s4'] = s.errs[:6]; M['bad_s4'] = s.bad[:6]
            print('[s4] errs', s.errs[:3], 'bad', s.bad[:3])
        finally:
            try: s.close()
            except Exception: pass
            httpd.shutdown(); httpd.server_close()


# ═══════════════════ 5) 스폰 분산 (6맵) ═══════════════════
def sec_spawn():
    maps = ['island', 'highway', 'silver_citadel', 'cherry_path', 'fairy_forest', 'bridge']
    out = {}
    for m in maps:
        with sync_playwright() as p:
            httpd = start_server(port=8995); s = Session(p, port=8995, viewport=(1280, 720))
            try:
                s.boot('v5630v_sp_' + m)
                if m != 'island':
                    s.ev("(m=>{const A=window.__JIU3D__; return A.switchMap(m);})", m)
                s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); try{A.debugSpawnerOff(false);}catch(e){} return 1;})()")
                for i in range(70):
                    s.pg.wait_for_timeout(500)
                    ok = s.ev("(()=>{const A=window.__JIU3D__; const n=A.navInfo?A.navInfo():null; const a=A.v5630.spawnAudit(); return {navReady: n?!!n.ready:null, map:A.state.map, slots:a.slots};})()")
                    if ok.get('map') == m and ok.get('slots', 0) > 0: break
                s.pg.wait_for_timeout(900)
                audit = s.ev("window.__JIU3D__.v5630.spawnAudit()")
                probe = s.ev("window.__JIU3D__.v5630.respawnProbe(24)")
                old = s.ev("""(m=>{const C=window.JIU_CONTINENT; const M=C.maps[m]; const out={zones:0,camps:0,slots:0,campPts:[]};
                  for (const z of (M.zones||[])) { out.zones++; for (const c of (z.camps||[])) { out.camps++; out.slots+=c.size||1; out.campPts.push([c.u,c.v]); } }
                  const pts=out.campPts; let s=0,c=0,mn=9e9;
                  for (let i=0;i<pts.length;i++){ let nn=9e9; for(let j=0;j<pts.length;j++){ if(i===j) continue; const du=(pts[i][0]-pts[j][0])*M.W, dv=(pts[i][1]-pts[j][1])*M.H; const d=Math.hypot(du,dv); if(d<nn) nn=d; } if(nn<1e8){ s+=nn;c++; if(nn<mn) mn=nn; } }
                  out.nnMean = c? +(s/c).toFixed(2):null; out.nnMin = mn<9e8?+mn.toFixed(2):null; delete out.campPts; return out;})""", m)
                audit['old'] = old; audit['probe'] = {k: probe.get(k) for k in ['n', 'ok', 'minR', 'maxR']}; audit['probeSamples'] = probe.get('samples', [])
                audit['errs'] = s.errs[:4]; audit['bad'] = s.bad[:4]
                out[m] = audit
                print('[spawn]', m, 'camps', audit.get('camps'), 'slots', audit.get('slots'), 'nn', audit.get('nn'), 'old nn', old.get('nnMean'), old.get('nnMin'), 'probe', audit['probe'], 'fallback', audit.get('fallback'))
            finally:
                try: s.close()
                except Exception: pass
                httpd.shutdown(); httpd.server_close()
        M['spawn'] = out; save()


# ═══════════════════ 6) 루멘 ×2 ═══════════════════
def sec_lumen():
    with sync_playwright() as p:
        httpd = start_server(port=8996); s = Session(p, port=8996, viewport=(1280, 720))
        try:
            s.boot('v5630v_lum'); prep(s)
            out = {}
            for kind in ['slime', 'goblin_warchief', 'morgas_boss']:
                s.ev("(()=>{const A=window.__JIU3D__; A.v5629.killAll(); return 1;})()")
                s.pg.wait_for_timeout(250)
                out[kind] = s.ev("(k=>{const A=window.__JIU3D__; return A.v5630.lumenKill(k);})", kind)
                print('[lumen]', kind, json.dumps(out[kind], ensure_ascii=False)[:260])
            # 일반 처치 경로(처치 시 실제 획득) — 슬라임 1마리 직접 타격? lumenKill 이 killEnemy 정규 경로
            M['lumen'] = out
            # 원정 코어 ×2 정적 검증
            pc = open(os.path.join(ROOT, 'assets/jiu3d_pickmeup_core.js'), encoding='utf-8').read()
            M['expedition'] = {'baseAdenX2': pc.count('* durMul * 2)'), 'adenBonusX2': pc.count('* 0.4 * 2)')}
            print('[lumen] expedition', M['expedition'])
            M['errs_s6'] = s.errs[:6]; M['bad_s6'] = s.bad[:6]
        finally:
            try: s.close()
            except Exception: pass
            httpd.shutdown(); httpd.server_close()


# ═══════════════════ 7) 보스룸 실보스 — 풀 스턴 2.0초 · 넉백 면역 · 흡인 50% ═══════════════════
def sec_boss():
    with sync_playwright() as p:
        httpd = start_server(port=8997); s = Session(p, port=8997, viewport=(1280, 720))
        try:
            s.boot('v5630v_boss')
            for k in ['kaien', 'elin', 'arin']:
                s.ev("(k=>{const A=window.__JIU3D__; return A.v5630.makeComp(k);})", k)
            ids = s.ev("(()=>{const A=window.__JIU3D__; const own=A.state&&null; const V=A.v5630; const out={}; return 1;})()")
            s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); return A.switchMap('boss_catacomb');})()")
            boss = None
            for i in range(46):
                s.pg.wait_for_timeout(700)
                st = s.ev("(()=>{const A=window.__JIU3D__; const en=A.v5629.enemies().filter(e=>e.kind==='morgas_boss'); return {map:A.state.map, boss: en.length?en[0]:null, n:A.v5629.enemies().length};})()")
                if st.get('boss'): boss = st['boss']; break
            print('[boss] spawned', json.dumps(boss, ensure_ascii=False)[:240])
            out = {'boss': boss}
            for k in ['kaien', 'elin', 'arin']:
                s.ev("(k=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp(k); V.setParty([c.id]); V.freeze(true); V.resetLast(); return 1;})", k)
                s.pg.wait_for_timeout(1500)
                if k == 'kaien':
                    r = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const u=V.unitOf('kaien'); const cast=V.castNow('kaien');
                      const b1=A.v5629.enemies().find(e=>e.kind==='morgas_boss');
                      V.advance(0.35); const S=V.last().kaienSecond; const b2=A.v5629.enemies().find(e=>e.kind==='morgas_boss');
                      return {cast:{ok:cast.ok,err:cast.error||null}, target:S&&S.targetId, bossId:b1?b1.id:null, second:S, stunT:b2?b2.stunT:null, hp:b2?Math.round(b2.hp):null, hpMax:b2?b2.hpMax:null};})()""")
                    out['kaien_boss_stun'] = r
                    print('[boss] kaien stun', json.dumps({'hit': r['second'] and r['second']['hit'], 'boss': r['second'] and r['second']['boss'], 'stunSec': r['second'] and r['second']['stunSec'], 'stunApplied': r['second'] and r['second']['stunApplied'], 'fullStun': r['second'] and r['second']['fullStun'], 'stunT_live': r['stunT']}, ensure_ascii=False))
                elif k == 'elin':
                    r = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const u=V.unitOf('elin'); const cast=V.castNow('elin'); const L=V.last().elin;
                      const b=A.v5629.enemies().find(e=>e.kind==='morgas_boss');
                      return {cast:{ok:cast.ok,err:cast.error||null}, last:{radius:L.radius,enemies:L.enemies,kbCount:L.kbCount,kbIds:L.kbIds,targets:L.targets}, bossKbT:b?b.kbT:null, bossKbv:b?b.kbv:null};})()""")
                    out['elin_boss_kb'] = r
                    print('[boss] elin kb immunity', json.dumps({'enemies': r['last']['enemies'], 'kbCount': r['last']['kbCount'], 'bossKbT': r['bossKbT']}, ensure_ascii=False))
                elif k == 'arin':
                    r = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const u=V.unitOf('arin'); const cast=V.castNow('arin'); const L=V.last().arin;
                      const b=A.v5629.enemies().find(e=>e.kind==='morgas_boss');
                      return {cast:{ok:cast.ok,err:cast.error||null}, last:{hits:L.hitCount,pulls:L.pulls,pullCount:L.pullCount}, bossKbT:b?b.kbT:null, bossKbv:b?b.kbv:null};})()""")
                    out['arin_boss_pull'] = r
                    print('[boss] arin boss pull', json.dumps({'pulls': r['last']['pulls'], 'bossKbv': r['bossKbv']}, ensure_ascii=False)[:300])
            M['boss_room'] = out
            M['errs_s7'] = s.errs[:6]; M['bad_s7'] = s.bad[:6]
        finally:
            try: s.close()
            except Exception: pass
            httpd.shutdown(); httpd.server_close()


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if os.path.exists(MP):
        try: M.update(json.load(open(MP, encoding='utf-8')))
        except Exception: pass
    if which in ('all', 's1'): sec_skill_elin_bella(); save()
    if which in ('all', 's2'): sec_skill_kaien_arin(); save()
    if which in ('all', 's3'): sec_heroes(); save()
    if which in ('all', 's4'): sec_npc(); save()
    if which in ('all', 's5'): sec_spawn(); save()
    if which in ('all', 's6'): sec_lumen(); save()
    if which in ('all', 's7'): sec_boss(); save()
    print('WROTE', MP)
