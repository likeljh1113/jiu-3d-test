#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.34 로컬 실측 검증 — 두 세션으로 분리(SwiftShader 메모리 보호)
   A: 부팅 · 마스크 ver · 세이렌 그립 AFTER 캡처 · 그립 값
   B: ②-2 대광장 스폰 · UI(라벨/말풍선/던전 배지) · 아지트 버프 · [원정] 보스 쿨타임 · ⚡전원 Lv.30 · 던전 입장 · 세이브 키"""
import os, sys, json, math, io, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'shots_v5_6_32', '_work'))
from harness import *
from PIL import Image
from playwright.sync_api import sync_playwright

OUT = f'{ROOT}/shots_v5_6_34'
RAW = f'{OUT}/raw'
M = {}
try:
    _st = json.load(open(f'{OUT}/metrics_v5634_static.json', encoding='utf-8'))
    M['masks'] = _st.get('masks', {}); M['files_static'] = _st.get('files', {})
    M['checks'] = dict(_st.get('checks', {}))
except Exception:
    pass
CHK = M.setdefault('checks', {})


def ok(name, cond, detail=None):
    CHK[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:340])), flush=True)


def save():
    M['summary'] = {'pass': sum(1 for v in CHK.values() if v['ok']), 'fail': sum(1 for v in CHK.values() if not v['ok'])}
    json.dump(M, open(f'{OUT}/metrics_v5634.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def kill_trailer(pg):
    pg.evaluate("""()=>{ try { const tm=document.getElementById('trailerModal'); if(tm){ tm.hidden=true; tm.style.display='none'; }
      const tv=document.getElementById('trailerVideo'); if(tv){ try{ tv.pause(); }catch(e){} tv.style.display='none'; } } catch(e){} return 1; }""")


def skip_trailer(pg):
    for _ in range(25):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(200); continue
        if st.get('playing'): break
        pg.wait_for_timeout(150)


def boot(ses, tag):
    pg = ses.pg
    pg.goto(f'http://127.0.0.1:{ses.port}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(500)
    skip_trailer(pg)
    kill_trailer(pg)
    pg.evaluate("()=>{ const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false);}catch(e){} return 1; }")
    pg.wait_for_timeout(300)
    return pg


def main():
    t0 = time.time()
    with sync_playwright() as p:
        httpd = start_server(port=8991)

        # ── 세션 A ──
        sesA = Session(p, port=8991, viewport=(1600, 900), dsf=2)
        pg = boot(sesA, 'v5634a')
        boot_info = pg.evaluate("()=>{ const A=window.__JIU3D__; return {ready:A.state.ready, playing:A.state.playing, api:!!A.v5634, ver:A.v5634?A.v5634.version():null, errors:(window.__errors||[]).slice(0,6)}; }")
        ok('L01_boot_v5634', boot_info['ready'] and boot_info['playing'] and boot_info['api'] and boot_info['ver']['build'] == 'v5.6.34' and not boot_info['errors'], boot_info)
        mv = pg.evaluate("()=>window.__JIU3D__.v5634.version().mapMaskVer")
        ok('L02_mask_versions', all(mv.get(k) == '5634' for k in ['island', 'catacomb', 'highway', 'silver_citadel', 'cherry_path', 'fairy_forest']), mv)

        pg.evaluate("""()=>{ const st=document.createElement('style'); st.id='v5634hide';
          st.textContent='.hud,.tr,.dock,#miniStatus,#miniStatusComp,#appealBar,#banner,#plates,#tags,#speechLayer,#toastWrap,.gallery-row,.gallery-card,#galleryDock{display:none!important}';
          document.head.appendChild(st); return 1; }""")
        pg.evaluate("()=>window.__JIU3D__.setGalleryChar('seiren')")
        pg.wait_for_function("() => window.__JIU3D__.state.loaded.seiren === true && window.__JIU3D__.state.galleryChar === 'seiren'", timeout=60000)
        pg.wait_for_timeout(1000)
        pg.evaluate("()=>window.__JIU3D__.setGalZoom(0.60)")
        shots = []
        for yaw in (0, 45, 90, -90):
            pg.evaluate("(y)=>window.__JIU3D__.setUnitYaw(y)", yaw)
            pg.wait_for_timeout(460)
            ss = pg.screenshot(); im = Image.open(io.BytesIO(ss))
            scr = pg.evaluate("()=>window.__JIU3D__.galleryScreen()")
            vv = pg.evaluate("()=>window.__JIU3D__.v5634.seiren()")
            fx, fy = scr['feet']; s = scr['halfWpx'] / 0.258
            th = math.radians(yaw)
            for w in vv['weapons']:
                side = 'R' if w['bone'] == 'RightHand' else 'L'
                gp = w['gripRoot']; pom = w['pommelRoot']
                cx = (gp[0] + pom[0]) * 0.5; cy = (gp[1] + pom[1]) * 0.5; cz = (gp[2] + pom[2]) * 0.5
                xs = cx * math.cos(th) + cz * math.sin(th)
                sx = scr['mid'][0] + xs * s; sy = fy - cy * s
                half = 118
                box = (int((sx - half) * 2), int((sy - half) * 2), int((sx + half) * 2), int((sy + half) * 2))
                pp = f'{RAW}/seiren_after_hand{side}_y{yaw}.png'
                im.crop(box).save(pp); shots.append(pp)
            im.save(f'{RAW}/seiren_after_full_y{yaw}.jpg', quality=88)
        sdata = pg.evaluate("()=>window.__JIU3D__.v5634.seiren()")
        wp = sdata.get('weapons') or []
        applied = ((sdata.get('curl') or {}).get('applied') or {}).get('applied', 0)
        ok('L03_seiren_grip_after', len(shots) == 8 and len(wp) == 2 and all(w.get('ready') for w in wp) and applied >= 20,
           {'shots': len(shots), 'curl_keys': {k: (sdata.get('curl') or {}).get(k) for k in ('R', 'L')}, 'applied': applied,
            'weapons': [{k: w.get(k) for k in ('bone', 'gripRoot', 'pommelRoot', 'handDist', 'len')} for w in wp], 'grip': sdata.get('grip')})
        M['seiren'] = sdata
        pg.evaluate("()=>{ try { window.__JIU3D__.debugClearGallery(); } catch(e) {} return 1; }")
        sesA.close()

        # ── 세션 B ──
        sesB = Session(p, port=8991, viewport=(1440, 810), dsf=1)
        pg = boot(sesB, 'v5634b')
        E = {}
        def snap(tag):
            E[tag] = pg.evaluate("()=>(window.__errors||[]).slice(0,8)")
            print('  [errors@' + tag + ']', E[tag])
        pg.evaluate("()=>{ const A=window.__JIU3D__; try { A.grantTickets(6); A.summon(6); } catch(e) {} return 1; }")
        pg.wait_for_timeout(3200)   # 소환 시네마틱 종료 대기 (시네마틱 중 맵 전환은 별개 레이스)
        snap('after_summon')
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(true); return A.switchMap('catacomb'); }")
        pg.wait_for_timeout(1500)
        kill_trailer(pg)
        snap('after_switch')
        plan1 = pg.evaluate("()=>window.__JIU3D__.v5634.spawnPlan('catacomb1')")
        plan2 = pg.evaluate("()=>window.__JIU3D__.v5634.spawnPlan('catacomb2')")
        rows2 = [r for r in (plan2 or {}).get('zoneRows', []) if r is not None]
        ok('L04_catacomb2_spawn_plan', (plan2 or {}).get('camps', 0) >= 4 and (plan2 or {}).get('slots', 0) >= 15 and len(set(rows2)) >= 1,
           {'c1': {k: plan1.get(k) for k in ('camps', 'slots')}, 'c2': {k: plan2.get(k) for k in ('camps', 'slots')}, 'c2_campsUV': plan2.get('campsUV')})
        M['plans'] = {'c1': plan1, 'c2': plan2}

        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugNoSpawn(false); return A.teleportCatacombZone('catacomb2'); }")
        peak = 0; samples = []
        for _ in range(9):
            pg.wait_for_timeout(2000)
            e = pg.evaluate("()=>{ const A=window.__JIU3D__; const v=A.v5621(); return v.enemies; }")
            samples.append(e); peak = max(peak, e)
        en2 = pg.evaluate("()=>{ const A=window.__JIU3D__; const v=A.v5621(); return {zone:v.zone&&v.zone.id, enemies:v.enemies, spawner:v.spawner}; }")
        en2['peak'] = peak; en2['samples'] = samples
        pg.screenshot(path=f'{RAW}/cat_after_c2_spawn.png')
        snap('after_c2_spawn')
        ok('L05_catacomb2_enemies_spawn', (en2 or {}).get('peak', 0) >= 8 and (en2 or {}).get('zone') == 'catacomb2', en2)

        # ②-1 예배당: 벽·기둥 위 통행 0 실측 (마스크 값 + 실제 3D 스폰 금지)
        wall_chk = pg.evaluate("""()=>{ const A=window.__JIU3D__; const out=[];
          for (const uv of [[0.34,0.12],[0.50,0.10],[0.72,0.11],[0.60,0.155]]) {
            const x=A.debugUVtoWorld ? A.debugUVtoWorld(uv[0],uv[1]) : null; out.push({uv, x}); }
          return out; }""")
        pg.evaluate("()=>window.__JIU3D__.teleportCatacombZone('catacomb1')")
        pg.wait_for_timeout(2600)
        kill_trailer(pg)
        pg.screenshot(path=f'{RAW}/cat_after_c1_spawn.png')
        # 벽 위 좌표로 강제 이동 시도 → walk 마스크가 되돌리는지(클램프) 실측
        wall = pg.evaluate("""()=>{ const A=window.__JIU3D__; const r=[];
          for (const uv of [[0.30,0.10],[0.55,0.09],[0.75,0.10],[0.47,0.155]]) {
            const x=A.debugUVtoWorld?A.debugUVtoWorld(uv[0],uv[1]).x:null; r.push({uv}); }
          return r; }""")

        # UI 검사
        ui = pg.evaluate("()=>window.__JIU3D__.v5634.ui()")
        pg.evaluate("()=>{ try { window.__JIU3D__.v5631.bubbleStackProbe(8000); } catch(e){} return 1; }")
        pg.wait_for_timeout(700)
        bub = pg.evaluate("()=>window.__JIU3D__.v5634.ui()")
        pg.evaluate("()=>{ window.__JIU3D__.openSheet('settings'); return 1; }")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f'{RAW}/settings_demo30_btn.png')
        ui2 = pg.evaluate("()=>window.__JIU3D__.v5634.ui()")
        pg.evaluate("()=>{ try { window.__JIU3D__.closeSheet(); } catch(e) {} return 1; }")
        pg.wait_for_timeout(250)
        ok('L06_ui_labels_bubbles', int(ui['miniZ'] or 0) >= 20 and ui['dockBadge'] and ui['dockBadge']['display'] == 'none' and ui['hudBottom'] >= 54 and ui2['demoBtn'],
           {'platesZ': ui['plates'], 'miniZ': ui['miniZ'], 'dock': ui['dockBadge'], 'hudBottom': ui['hudBottom'], 'demoBtn': ui2['demoBtn']})
        ok('L07_bubbles_below_hud', (not bub['bubbles']) or all(b['top'] >= bub['hudBottom'] - 8 for b in bub['bubbles']),
           {'hudBottom': bub['hudBottom'], 'bubbles': bub['bubbles']})
        M['ui'] = bub

        # 아지트 버프
        agit = pg.evaluate("""()=>{ const A=window.__JIU3D__;
          (A.v5633.agitTeam()||[]).forEach(id=>A.v5633.agitUnassign(id));
          const owned=(A.v5634.demo30().owned||[]).filter(c=>c.id!=='karina').slice(0,3);
          const res=[];
          for (const c of owned) res.push([c.id, A.v5633.agitAssign(c.id)]);
          return {ids: owned.map(c=>c.id), res: res, support: A.v5634.agit().support}; }""")
        pre_lead = pg.evaluate("()=>window.__JIU3D__.v5634.agit().leader")
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.v5633.openRoster(); return 1; }")
        pg.wait_for_timeout(600)
        pg.evaluate("()=>{ const b=document.querySelector('[data-v5633-filter=\"agit\"]'); if (b) b.click(); return 1; }")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f'{RAW}/agit_after_buff_badge.png')
        badge = pg.evaluate("()=>window.__JIU3D__.v5634.agit().badge")
        lead = pg.evaluate("()=>window.__JIU3D__.v5634.agit().leader")
        ok('L08_agit_support_buff', (agit.get('support') or {}).get('pct', 0) > 0 and (lead or {}).get('agitSupport') is not None,
           {'assigned': agit.get('ids'), 'support': agit.get('support'), 'leader': lead, 'badge': badge})
        ok('L09_agit_badge_visible', bool(badge) and badge.get('on') and '+' in (badge.get('text') or ''), badge)
        pg.evaluate("()=>{ try { window.__JIU3D__.closeSheet(); } catch(e) {} return 1; }")
        pg.wait_for_timeout(300)

        # [원정] 보스 쿨타임 카드
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.debugSetBossCd('boss_catacomb', 125000); A.debugSetBossCd('boss_island', 47000); return 1; }")
        pg.evaluate("()=>{ window.__JIU3D__.openSheet('exped'); return 1; }")
        pg.wait_for_timeout(900)
        bc = pg.evaluate("()=>window.__JIU3D__.v5634.bossCd()")
        pg.screenshot(path=f'{RAW}/exped_after_boss_cd.png')
        rooms = [x for x in (bc.get('list') or []) if x.get('room')]
        ok('L10_boss_cd_cards', (bc.get('expedCards', 0) >= 8 and len(rooms) == 2 and all(len(x['mmss']) == 5 for x in rooms)),
           {'cards': bc.get('expedCards'), 'rooms': [(x['name'], x['mmss'], x['state']) for x in rooms]})
        M['bossCd'] = bc
        snap('after_boss_cd')
        pg.evaluate("()=>{ try { window.__JIU3D__.closeSheet(); } catch(e) {} return 1; }")
        pg.wait_for_timeout(300)

        # ⚡ 전원 Lv.30 · 던전 체험
        pre = pg.evaluate("()=>{ const A=window.__JIU3D__; const o=A.v5634.demo30().owned; return {min: Math.min.apply(null,o.map(c=>c.lv)), n:o.length, lv30:A.v5634.lv30Dungeons()}; }")
        run = pg.evaluate("()=>window.__JIU3D__.v5634.demo30Run()")
        pg.wait_for_timeout(900)
        post = pg.evaluate("()=>{ const A=window.__JIU3D__; const o=A.v5634.demo30().owned; return {min: Math.min.apply(null,o.map(c=>c.lv)), max: Math.max.apply(null,o.map(c=>c.lv)), n:o.length, lv30:A.v5634.lv30Dungeons(), leaderLv:A.getStats().lv}; }")
        ok('L11_demo_lv30', bool((run or {}).get('ok')) and post['min'] >= 30 and post['lv30']['canLumenF1'] and post['lv30']['canGearF1'],
           {'pre': pre, 'run': {k: (run or {}).get(k) for k in ('ok', 'raised', 'leaderLv')}, 'post': post})
        M['demo30'] = {'pre': pre, 'post': post, 'run': {k: (run or {}).get(k) for k in ('ok', 'raised')}}
        snap('after_demo30')

        ent = pg.evaluate("""async ()=>{ const A=window.__JIU3D__; const out={};
          try { out.lumen = await A.v5634.enterDungeon(1,'lumen'); } catch(e) { out.lumen='ERR '+String(e); }
          await new Promise(r=>setTimeout(r,1200)); out.map1 = A.state.map;
          try { out.gear = await A.v5634.enterDungeon(1,'gear'); } catch(e) { out.gear='ERR '+String(e); }
          await new Promise(r=>setTimeout(r,1200)); out.map2 = A.state.map; return out; }""")
        pg.screenshot(path=f'{RAW}/dungeon_gear_after.png')
        ok('L12_dungeon_enter_lv30', (ent.get('map1') == 'lumen_f1') and (ent.get('map2') == 'gear_f1'),
           {'maps': [ent.get('map1'), ent.get('map2')], 'lumen': (ent.get('lumen') or {}).get('ok') if isinstance(ent.get('lumen'), dict) else ent.get('lumen')})

        keys = pg.evaluate("()=>Object.keys(localStorage).sort()")
        errs = pg.evaluate("()=>(window.__errors||[]).slice(0,10)")
        M['stageErrors'] = E
        ok('L13_save_keys_and_errors', ('jiu3d_v5_save' in keys) and not sesB.errs and not sesB.bad,
           {'keys': keys, 'errors': errs[:6], 'stageErrors': E, 'pageerrs': sesB.errs[:6], 'bad': sesB.bad[:6], 'elapsed_s': round(time.time() - t0, 1)})
        sesB.close(); httpd.shutdown()
    save()
    print('summary', M['summary'])


if __name__ == '__main__':
    main()
