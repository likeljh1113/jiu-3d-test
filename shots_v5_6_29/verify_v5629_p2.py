#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.29 검증 2부 — 모르가스(리더·갤러리·강타), 자동 귀환 v2, 보스룸 스폰, 카리나 웨이트"""
import sys, json, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *
RAW = f'{ROOT}/shots_v5_6_29/raw'
MP = f'{ROOT}/shots_v5_6_29/metrics_v5629.json'
M = json.load(open(MP, encoding='utf-8')) if os.path.exists(MP) else {}

def sec_morgas():
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_mg'); s.pg.wait_for_timeout(500)
        lm = s.ev("(()=>{const A=window.__JIU3D__; return A.v5629.leaderMorgas();})()")
        s.pg.wait_for_timeout(2500)
        vis = s.ev("(()=>window.__JIU3D__.v5629.morgasVisual())()")
        gal = s.ev("(()=>{const A=window.__JIU3D__; A.setView('closeup'); A.selectGalleryChar('morgas'); return {view:A.state.view, ch:A.state.galleryChar};})()")
        s.pg.wait_for_timeout(3000)
        s.pg.screenshot(path=f'{RAW}/ver_morgas_gallery_1280.png')
        sk = s.ev("(()=>window.__JIU3D__.v5629.skills('karina'))()")
        # combat
        s.ev("(()=>{const A=window.__JIU3D__; A.setView('battle'); A.debugSetLevel(20); A.setAuto(false); A.debugTeleportZone('mushroom'); return 1;})()")
        s.pg.wait_for_timeout(1800)
        sp = s.ev("""(()=>{const A=window.__JIU3D__; A.v5629.killAll(); const u=A.v5628.leader();
          const r1=A.v5629.spawnExact('kobold', u.x+1.0, u.z+0.15); const r2=A.v5629.spawnExact('goblin', u.x+2.2, u.z+0.3); const r3=A.v5629.spawnExact('goblin', u.x+4.8, u.z+0.8);
          return {r1,r2,r3};})()""")
        s.pg.wait_for_timeout(300)
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.freeze(true); return 1;})()")
        slam = s.ev("(()=>{const A=window.__JIU3D__; const out=A.v5629.morgasSlamNow(); const en=A.v5629.enemies(); return {out, enemies:en};})()")
        fx0 = s.ev("(()=>{const A=window.__JIU3D__; A.v5629.freeze(true); return A.v5629.setClock(0.001);})()")
        frames = {}
        for t in [0.125, 0.42, 0.70]:
            fx = s.ev("(t=>{const A=window.__JIU3D__; A.v5629.freeze(true); return A.v5629.setClock(t);})(%s)" % t)
            s.pg.wait_for_timeout(500)
            s.pg.screenshot(path=f'{RAW}/ver_slam_t%03d.png' % int(t*1000))
            frames[str(t)] = [{'type': f['type'], 't': f['t'], 'frame': f['frame'], 'rect': f['rect'], 'opacity': f['opacity'], 'visible': f['visible'], 'sizeWu': round(f['sizeWu'],3), 'contentWu': f['contentWu']} for f in fx]
        # release freeze & let 0.3s pass for kb/stun observation
        s.ev("(()=>{const A=window.__JIU3D__; A.v5629.freeze(false); return 1;})()")
        s.pg.wait_for_timeout(700)
        after = s.ev("(()=>{const A=window.__JIU3D__; return {enemies:A.v5629.enemies(), last:A.v5629.info().lastMorgasSlam};})()")
        M['morgas'] = {'leader': lm, 'visual': vis, 'gallery': gal, 'skills': sk, 'spawn': sp, 'slam': slam, 'fxFrames': frames, 'after': after, 'errs': s.errs[:5], 'bad': s.bad[:5]}
        print('morgas ok vis kind', vis.get('kind'), 'cape', vis.get('hasCape'), 'hits', slam['out']['lastMorgasSlam']['hitCount'])
        s.close(); httpd.shutdown(); httpd.server_close()

def sec_ar():
    out = {}
    # A) silver_citadel : full walk loop
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_ar_s'); s.pg.wait_for_timeout(500)
        s.ev("(()=>{const A=window.__JIU3D__; return A.switchMap('silver_citadel');})()"); s.pg.wait_for_timeout(2500)
        s.ev("""(()=>{const A=window.__JIU3D__; A.v5629.killAll(); A.debugTeleport(-13.2,-36.43); A.debugSetLumen(30000); A.v5629.setPots({red:0,hi:0,green:3,clear:3}); A.v5629.setArTargets({red:20,hi:5,green:5,clear:5,tele:2,ret:2}); A.v5629.arReset(); A.v5610.setAuto(true); A.setPotCfg({auto:false}); return 1;})()""")
        t0 = time.time(); done = False
        while time.time()-t0 < 40 and not done:
            s.pg.wait_for_timeout(350)
            a = s.ev("(()=>{const A=window.__JIU3D__; const ar=A.v5629.autoReturn(); const ld=A.v5610.leader(); return {ph:ar.phase, act:ar.active, lx:ld.x, lz:ld.z, ev: ar.data? ar.data.events:null, data: ar.data?{potSpot:ar.data.potSpot, scrollSpot:ar.data.scrollSpot, potMerchant:ar.data.potMerchant, scrollMerchant:ar.data.scrollMerchant}:null, end: ar.endReason};})()")
            if a['ph'] == 'idle' and a['ev'] and len(a['ev']) >= 5: done = True
            if len(a['ev'] or []) >= 3 and a['ph'] == 'walkScroll' and not out.get('_shot'):
                s.pg.screenshot(path=f'{RAW}/ver_ar_silver_walkscroll.png'); out['_shot'] = True
        fin = s.ev("(()=>{const A=window.__JIU3D__; const ar=A.v5629.autoReturn(); return {end:ar.endReason, ev: ar.data? ar.data.events:null, ev_types: ar.data? ar.data.events.map(e=>e.type):null, pots:A.v5629.pots().pots, lumen:A.v5629.pots().lumen, tele:A.v5629.pots().teleportScrolls, ret:A.v5629.pots().returnScrolls, spent: ar.data? ar.data.spent:null, cfg:A.v5629.arTargets()};})()")
        out['silver'] = {'final': fin, 'errs': s.errs[:4], 'bad': s.bad[:4]}
        out.pop('_shot', None)
        print('AR silver ok', fin.get('ev_types'))
        s.close(); httpd.shutdown(); httpd.server_close()
    # B) island town : walk from plaza to potion spot, restock, scroll walk, return auto-move started
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_ar_i'); s.pg.wait_for_timeout(600)
        s.ev("""(()=>{const A=window.__JIU3D__; A.v5629.killAll(); A.debugSetLumen(30000); A.v5629.setPots({red:0,hi:0,green:3,clear:3}); A.v5629.setArTargets({red:20,hi:5,green:5,clear:5,tele:2,ret:2}); A.v5629.arReset(); A.v5610.setAuto(true); A.setPotCfg({auto:false}); return 1;})()""")
        t0 = time.time(); phases = []
        while time.time()-t0 < 75:
            s.pg.wait_for_timeout(350)
            a = s.ev("(()=>{const A=window.__JIU3D__; const ar=A.v5629.autoReturn(); const ld=A.v5610.leader(); return {ph:ar.phase, act:ar.active, lx:ld.x, lz:ld.z, ev: ar.data? ar.data.events:null, spots: ar.data?{pot:ar.data.potSpot, scroll:ar.data.scrollSpot}:null, end: ar.endReason};})()")
            if not phases or phases[-1]['ph'] != a['ph']: phases.append({'ph': a['ph'], 't': round(time.time()-t0,1), 'lead': [a['lx'], a['lz']]})
            if a['ph'] == 'idle' and a['end'] == 'returned': break
        post = []
        for i in range(6):
            s.pg.wait_for_timeout(600)
            post.append(s.ev("(()=>{const A=window.__JIU3D__; const l=A.v5610.leader(); return {x:+l.x.toFixed(2), z:+l.z.toFixed(2), manual: !!(A.state.manualDest), map:A.state.map};})()"))
        fin = s.ev("(()=>{const A=window.__JIU3D__; const ar=A.v5629.autoReturn(); return {end:ar.endReason, ev_types: ar.data? ar.data.events.map(e=>e.type):null, events: ar.data? ar.data.events:null, pots:A.v5629.pots().pots, lumen:A.v5629.pots().lumen, tele:A.v5629.pots().teleportScrolls, ret:A.v5629.pots().returnScrolls, map:A.state.map};})()")
        out['island'] = {'phases': phases, 'final': fin, 'postMove': post, 'errs': s.errs[:4], 'bad': s.bad[:4]}
        print('AR island ok phases', [p2['ph'] for p2 in phases], 'post', post[-1])
        s.close(); httpd.shutdown(); httpd.server_close()
    M['autoReturn'] = out

def sec_boss_room():
    with sync_playwright() as p:
        httpd = start_server(); s = Session(p, viewport=(1280,720)); s.boot('v5629ver_boss'); s.pg.wait_for_timeout(600)
        r = s.ev("(()=>{const A=window.__JIU3D__; return A.switchMap('boss_island');})()")
        s.pg.wait_for_timeout(3000)
        d = s.ev("(()=>{const A=window.__JIU3D__; return {map:A.state.map, enemies:A.v5629.enemies(), last:A.v5629.lastBossLevel(), lead:A.v5628.leader()};})()")
        M['bossRoom'] = {'switch': r, 'state': d, 'errs': s.errs[:5], 'bad': s.bad[:5]}
        print('boss room', json.dumps(d, ensure_ascii=False)[:400])
        s.close(); httpd.shutdown(); httpd.server_close()

if __name__ == '__main__':
    sec_morgas(); json.dump(M, open(MP,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    sec_ar(); json.dump(M, open(MP,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    sec_boss_room(); json.dump(M, open(MP,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
    print('WROTE p2')
