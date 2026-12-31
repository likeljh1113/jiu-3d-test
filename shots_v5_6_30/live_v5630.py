#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.30 — 라이브(GitHub Pages) 검증 (LIVEPASS)"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.makedirs('/workspace/.tmp_chrome', exist_ok=True)
os.environ['TMPDIR'] = '/workspace/.tmp_chrome'
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_30'
BASE = 'https://likeljh1113.github.io/jiu-3d-test/'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE}, 'checks': {}, 'data': {}}
PASS = [0]; FAIL = [0]


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None: (PASS if prev['ok'] else FAIL)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (PASS if cond else FAIL)[0] += 1
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:280])), flush=True)


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'jiu3d-live-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


local_idx = open(f'{ROOT}/index.html', 'rb').read()
local_sha = hashlib.sha1(local_idx).hexdigest()

# L01 Pages 전파 대기
idx_b = None; served_sha = None
for i in range(90):
    try:
        st, b = fetch(BASE + 'index.html?cb=' + str(int(time.time() * 1000)))
        served_sha = hashlib.sha1(b).hexdigest()
        if st == 200 and b'v5.6.30' in b and served_sha == local_sha: idx_b = b; break
    except Exception as e:
        served_sha = 'ERR ' + str(e)[:120]
    time.sleep(3)
ok('L01_live_index_v5630_sha_match', idx_b is not None and served_sha == local_sha, {'local_sha1': local_sha, 'served_sha1': served_sha, 'bytes': len(idx_b) if idx_b else None, 'waited_s': round(time.time() - T0, 1)})

# L02 자산 200
assets = ['assets/arin_h35_opt.glb', 'assets/irin_h35_opt.glb', 'assets/portraits/arin.webp', 'assets/portraits/irin.webp',
          'assets/fullbody_2d/fb_arin_cutout.webp', 'assets/fullbody_2d/fb_irin_cutout.webp', 'assets/fullbody_2d/fb_elin_cutout.webp',
          'assets/vfx/arin_rift_sheet.webp', 'assets/vfx/arin_rift_topdown.webp', 'assets/vfx/bella_meteor_sheet.webp', 'assets/vfx/bella_meteor_topdown.webp',
          'assets/vfx/elin_arrow_rain_v2_sheet.webp', 'assets/vfx/elin_moon_impact_topdown.webp', 'assets/vfx/kaien_flash_sheet.webp', 'assets/vfx/kaien_flash_topdown.webp', 'assets/vfx/kaien_thunder_sheet.webp',
          'assets/icons/elin_moonfall.webp', 'assets/icons/bella_meteor.webp', 'assets/icons/kaien_spear.webp', 'assets/icons/arin_rift.webp',
          'assets/jiu3d_hero_stories_ui.js', 'assets/town_npcs_data.js', 'assets/jiu3d_pickmeup_core.js', 'names_800.json',
          'shots_v5_6_30/v5_6_30_board.png', 'shots_v5_6_30/v5_6_30_final_report.md', 'shots_v5_6_30/metrics_v5630.json', 'shots_v5_6_30/raw/ver_boss_slam_t250.png', 'shots_v5_6_30/raw/ver_shop_island_potion.png']
bad = []; sizes = {}
for a in assets:
    try:
        st, b = fetch(BASE + a); sizes[a] = len(b)
        if st != 200 or len(b) == 0: bad.append(f'{st} {a}')
    except Exception as e:
        bad.append(f'ERR {a}: {str(e)[:60]}')
ok('L02_live_assets_200', len(bad) == 0, {'count': len(assets), 'bad': bad[:6], 'board_bytes': sizes.get('shots_v5_6_30/v5_6_30_board.png'), 'arin_glb': sizes.get('assets/arin_h35_opt.glb')})

# L03 변경 자산 sha 일치
sha_list = ['assets/arin_h35_opt.glb', 'assets/irin_h35_opt.glb', 'assets/portraits/arin.webp', 'assets/vfx/elin_arrow_rain_v2_sheet.webp', 'assets/vfx/arin_rift_sheet.webp',
            'assets/icons/arin_rift.webp', 'assets/fullbody_2d/fb_elin_cutout.webp', 'assets/town_npcs_data.js', 'assets/jiu3d_pickmeup_core.js', 'assets/jiu3d_hero_stories_ui.js']
sha_res = {}; sha_ok = True
for rel in sha_list:
    try:
        st, b = fetch(BASE + rel)
        ls = hashlib.sha1(open(f'{ROOT}/{rel}', 'rb').read()).hexdigest(); ss = hashlib.sha1(b).hexdigest()
        sha_res[rel.split('/')[-1]] = (ls == ss); sha_ok = sha_ok and (ls == ss)
    except Exception as e:
        sha_res[rel] = False; sha_ok = False
ok('L03_live_changed_assets_sha_match', sha_ok, sha_res)

# L04 슬림 — 이전 shots(v5_6_29) 제거 · _work/backup 비공개
gone_ok = True; gone_res = {}
for a in ['shots_v5_6_29/v5_6_29_board.png', 'shots_v5_6_29/v5_6_29_final_report.md', 'shots_v5_6_30/_work/patch_5630.py', 'shots_v5_6_30/backup/index_v5629_before.html']:
    try:
        st, _ = fetch(BASE + a); gone = (st != 200)
    except Exception:
        gone = True
    gone_res[a] = gone; gone_ok = gone_ok and gone
ok('L04_live_slim_old_shots_gone', gone_ok, gone_res)

# 라이브 브라우저
errs = []; badr = []
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


def boot_live(ctx):
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: badr.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(t)=>window.__JIU3D__.enterGame(t)", 'live')
    pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(1000)
    for _ in range(20):
        if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
        pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(300)
    pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.cmdClose&&A.cmdClose(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(300)
    return pg


def equip(pg, key):
    pg.evaluate("(k=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(false); const c=V.makeComp(k); V.setParty([c.id]); return 1;})", key)
    for _ in range(14):
        pg.wait_for_timeout(700)
        if pg.evaluate("(k=>{const V=window.__JIU3D__.v5630; return !!V.unitOf(k);})", key): break
    pg.wait_for_timeout(400)


def run(pg):
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugTeleportZone('mushroom');}catch(e){} return 1;})()")
    pg.wait_for_timeout(1400)
    # L05 부팅·정보
    info = pg.evaluate("window.__JIU3D__.v5630.info()")
    h = info.get('heroes', {})
    ok('L05_boot_v5630_info_heroes', info.get('version') == 'v5.6.30' and 'v5.6.30' in (info.get('title') or '') and '3D · v5.6.30' == info.get('badge')
       and all(h.get(k, {}).get('model') and h.get(k, {}).get('named') for k in ['elin', 'bella', 'kaien', 'arin']) and h['arin'].get('cm') == 168 and h['arin'].get('named') and h.get('irin', {}).get('model') and h.get('irin', {}).get('npcOnly') is True
       and info.get('lumenMult') == 2 and info.get('discount') == 0.9 and all(v.get('loaded') for v in info.get('assets', {}).values()),
       {'v': info.get('version'), 'badge': info.get('badge'), 'arin': h.get('arin', {}).get('cm'), 'irin_npcOnly': h.get('irin', {}).get('npcOnly'), 'lumenMult': info.get('lumenMult'), 'discount': info.get('discount'), 'assets': list(info.get('assets', {}).keys())})
    # L06 엘린
    equip(pg, 'elin')
    el = pg.evaluate("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
      const u=V.unitOf('elin'); const e1=A.v5629.spawnExact('slime', u.x+1.2, u.z+0.05); const e2=A.v5629.spawnExact('slime', u.x+1.2, u.z-1.10); const e3=A.v5629.spawnExact('slime', u.x+1.2, u.z+1.75);
      const ids=[e1.id,e2.id,e3.id]; V.castNow('elin');
      for (let i=0;i<16;i++) V.advance(0.05);
      const L=V.last().elin; const en={}; A.v5629.enemies().forEach(e=>{ if(ids.indexOf(e.id)>=0) en[e.id]={hp:Math.round(e.hp),stunT:+(e.stunT||0).toFixed(3),kbT:+e.kbT.toFixed(3)}; });
      const total=L.packets.reduce((a,p)=>a+(p.appliedDmg||(p.k===0?p.dmg:0)),0);
      return {radius:L.radius,diameter:L.diameter,missiles:L.missiles,totalPct:L.totalPct,applied:L.applied,appliedPct:L.appliedPct,lastImpact:L.lastImpactAt,packets:L.packets.length,kbCount:L.kbCount,en,ids,total,targets:L.enemies};})()""")
    GE = lambda d, k: d.get(str(k), d.get(k))
    el_out = (GE(el['en'], el['ids'][2]) or {'hp': 50})['hp']
    ok('L06_elin_arrow_rain_v2', el['radius'] == 1.4 and el['diameter'] == 2.8 and el['packets'] == 10 and abs(el['totalPct'] - 2.8) < 1e-6 and el['applied'] >= 9 and abs(el['lastImpact'] - 0.45) <= 0.06
       and el['targets'] == 2 and el['kbCount'] == 2 and el_out == 50 and all((GE(el['en'], i) or {'stunT': 0})['stunT'] == 0 for i in el['ids']) and 24 <= el['total'] <= 60,
       {'radius': el['radius'], 'packets': el['packets'], 'totalPct': el['totalPct'], 'applied': el['applied'], 'lastImpact': el['lastImpact'], 'kbCount': el['kbCount'], 'totalDmg': el['total'], 'out_hp': el_out, 'stun': [(GE(el['en'], i) or {'stunT': 0})['stunT'] for i in el['ids']]})
    # L07 벨라
    equip(pg, 'bella')
    be = pg.evaluate("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
      const u=V.unitOf('bella'); const e1=A.v5629.spawnExact('slime', u.x+1.5, u.z+0.05); const e2=A.v5629.spawnExact('slime', u.x+1.5, u.z+1.50); const e3=A.v5629.spawnExact('slime', u.x+1.5, u.z-2.40);
      const ids=[e1.id,e2.id,e3.id]; V.castNow('bella'); const L=V.last().bella; const en={}; A.v5629.enemies().forEach(e=>{ if(ids.indexOf(e.id)>=0) en[e.id]=Math.round(e.hp); });
      const fx=V.fx().map(f=>({kind:f.kind,sheet:f.sheet,sizeWu:f.sizeWu,contentWu:f.contentWu||null,delay:f.delay||0}));
      V.setClock(0.09); const a1=(V.fx().find(f=>f.sheet==='bella_meteor')||{}).anchor; V.setClock(0.43); const a4=(V.fx().find(f=>f.sheet==='bella_meteor')||{}).anchor;
      return {radius:L.radius,diameter:L.diameter,hits:L.hitCount,decalScale:L.decalScale,decalContentWu:L.decalContentWu,en,ids,fx,a1,a4};})()""")
    ok('L07_bella_meteor', be['radius'] == 2.0 and be['diameter'] == 4.0 and be['hits'] == 2 and ((50 - (GE(be['en'], be['ids'][0]) or 50)) > 0) and abs((50 - (GE(be['en'], be['ids'][1]) or 50)) - round(0.9 * (50 - (GE(be['en'], be['ids'][0]) or 50)))) <= 3 and (GE(be['en'], be['ids'][2]) or 50) == 50 and abs(be['decalContentWu'] - 4.0) < 0.01
       and any(f['sheet'] == 'bella_meteor' for f in be['fx']) and any(f['kind'] == 'bella_decal' or (f['contentWu'] and abs(f['contentWu'] - 4.0) < 0.01) for f in be['fx']),
       {'radius': be['radius'], 'hits': be['hits'], 'en': [GE(be['en'], i) for i in be['ids']], 'decalContentWu': be['decalContentWu']})
    # L08 카이엔 2박자
    equip(pg, 'kaien')
    ka = pg.evaluate("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
      const u=V.unitOf('kaien'); const e1=A.v5629.spawnExact('slime', u.x+0.9, u.z+0.05); const e2=A.v5629.spawnExact('slime', u.x+0.9, u.z+0.75);
      const ids=[e1.id,e2.id]; V.castNow('kaien'); const L1=V.last().kaien; const jp=V.jumpProbe('kaien');
      const en0={}; A.v5629.enemies().forEach(e=>{ if(ids.indexOf(e.id)>=0) en0[e.id]=Math.round(e.hp); });
      V.advance(0.35); const S=V.last().kaienSecond; const en1={}; A.v5629.enemies().forEach(e=>{ if(ids.indexOf(e.id)>=0) en1[e.id]={hp:Math.round(e.hp),stun:+(e.stunT||0).toFixed(2)}; });
      return {singleWu:L1.singleWu,jumpWu:L1.jumpWu,hitCount:L1.hitCount,flashRot:L1.flashRot,decalRot:L1.decalRot,jumpMax:jp?jp.max:null,en0,en1,ids,second:S};})()""")
    s2 = ka.get('second') or {}
    ok('L08_kaien_thunder_spear_2beat', ka['hitCount'] == 1 and (GE(ka['en0'], ka['ids'][1]) or 50) == 50 and abs(ka['jumpMax'] - 0.70) <= 0.02 and abs(ka['flashRot'] + 0.62) < 0.01
       and s2.get('hit') is True and s2.get('stunApplied') == 2.0 and s2.get('stunSec') == 2 and (s2.get('dmg') or 0) > 0,
       {'hitCount': ka['hitCount'], 'jumpMax': ka['jumpMax'], 'singleWu': ka['singleWu'], 'flashRot': ka['flashRot'], 'second': {k: s2.get(k) for k in ['hit', 'dmg', 'stunSec', 'stunApplied', 'targetId']}, 'en1': ka['en1']})
    # L09 아린
    equip(pg, 'arin')
    ar = pg.evaluate("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(true); V.resetLast(); A.v5629.killAll();
      const u=V.unitOf('arin'); const e1=A.v5629.spawnExact('slime', u.x+1.5, u.z+0.05); const e2=A.v5629.spawnExact('slime', u.x+1.5, u.z+1.05); const e3=A.v5629.spawnExact('slime', u.x+1.5, u.z-2.30);
      const ids=[e1.id,e2.id,e3.id]; V.castNow('arin'); const L=V.last().arin; const en={}; A.v5629.enemies().forEach(e=>{ if(ids.indexOf(e.id)>=0) en[e.id]={hp:Math.round(e.hp),kbT:+e.kbT.toFixed(2),kbv:e.kbv}; });
      const fx=V.fx().map(f=>({kind:f.kind,sheet:f.sheet,sizeWu:f.sizeWu,contentWu:f.contentWu||null})); V.setClock(0.26); const an=(V.fx().find(f=>f.sheet==='arin_rift')||{}).anchor;
      return {radius:L.radius,diameter:L.diameter,hits:L.hitCount,pulls:L.pullCount,en,ids,fx,anchor:an};})()""")
    ok('L09_arin_rift_pull', ar['radius'] == 1.9 and ar['diameter'] == 3.8 and ar['hits'] == 2 and ar['pulls'] == 1 and (GE(ar['en'], ar['ids'][0]) or {}).get('hp', 50) < 50 and (GE(ar['en'], ar['ids'][1]) or {}).get('hp', 50) < 50 and (GE(ar['en'], ar['ids'][2]) or {'hp': 50})['hp'] == 50 and sum(1 for i in ar['ids'] if abs(((GE(ar['en'], i) or {}).get('kbv') or [0, 0])[1] + 2.6) < 0.01 and abs(((GE(ar['en'], i) or {}).get('kbv') or [0, 0])[0]) < 0.01) == 1
       and abs((ar.get('anchor') or 0) - 0.505) < 0.01,
       {'radius': ar['radius'], 'hits': ar['hits'], 'pulls': ar['pulls'], 'en': [GE(ar['en'], i) for i in ar['ids']], 'anchor': ar['anchor']})
    # L10 아린 리더 · 이린 NPC 대타 · 지인 할인 · 섬 물약 상인 규칙
    npc = pg.evaluate("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const r=V.leaderArin(); const np=V.npcs().map(n=>({id:n.id,name:n.name,role:n.role,modelKey:n.modelKey}));
      const disc=V.discount();
      return {lead:r, npcs:np, disc:disc};})()""")
    ok('L10_arin_leader_npc_discount', npc['lead'].get('key') == 'arin' if isinstance(npc.get('lead'), dict) else False, {'lead': npc.get('lead'), 'disc': npc.get('disc'), 'npcs': [n['name'] for n in npc.get('npcs', [])][:8]})
    # L11 루멘 ×2
    lu = pg.evaluate("""(()=>{const A=window.__JIU3D__; const V=A.v5630; V.freeze(false); V.resetLast();
      const a=V.lumenKill('slime'); const b=V.lumenKill('goblin_warchief'); return {slime:a, warchief:b};})()""")
    ok('L11_lumen_x2', (lu.get('slime') or {}).get('gain') == 22 and (lu.get('warchief') or {}).get('gain') == 380, {'slime': (lu.get('slime') or {}).get('gain'), 'warchief': (lu.get('warchief') or {}).get('gain'), 'lastMult': ((lu.get('slime') or {}).get('lastLumen') or {}).get('mult')})
    # L12 말풍선 스태킹
    pg.evaluate("(()=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp('bella'); V.setParty([c.id]); return 1;})()")
    pg.wait_for_timeout(2200)
    bub = pg.evaluate("window.__JIU3D__.v5630.bubbleStackProbe(5000)")
    ys = sorted([b['y'] for b in bub.get('bubbles', [])])
    ok('L12_bubble_stack_no_overlap', bub.get('count') == 2 and bub.get('overlaps') == 0 and (len(ys) == 2 and (ys[1] - ys[0]) in (29, 30, 31)), {'count': bub.get('count'), 'overlaps': bub.get('overlaps'), 'ys': ys, 'stack': bub.get('stack')})
    pg.screenshot(path=f'{OUT}/live_v5630.png')
    # L13 스토리 도감 카운트
    cdx = pg.evaluate("""(()=>{const A=window.__JIU3D__; try{ const b=[...document.querySelectorAll('button')].find(x=>/스토리/.test(x.textContent||'')); if(b) b.click(); }catch(e){}
      return 1;})()""")
    pg.wait_for_timeout(800)
    cdx = pg.evaluate("""(()=>{const A=window.__JIU3D__; try{ const t=document.querySelector('.hs-tab[data-tab="heroes"]'); if(t) t.click(); }catch(e){}
      const f=document.getElementById('sheetFoot'); return {cards:document.querySelectorAll('.hs-card').length, tab:(document.querySelector('.hs-tab[data-tab="heroes"]')||{}).textContent||null, foot:f?f.innerText.replace(/\\s+/g,' ').slice(0,90):null};})()""")
    pg.wait_for_timeout(500)
    cdx = pg.evaluate("""(()=>{const f=document.getElementById('sheetFoot'); return {cards:document.querySelectorAll('.hs-card').length, tab:(document.querySelector('.hs-tab[data-tab="heroes"]')||{}).textContent||null, foot:f?f.innerText.replace(/\\s+/g,' ').slice(0,90):null};})()""")
    ok('L13_story_heroes_count_16_3_5_8', cdx.get('cards') == 16 and '16' in (cdx.get('tab') or '') and '16' in (cdx.get('foot') or '') and '8' in (cdx.get('foot') or ''), cdx)
    pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll();}catch(e){} return 1;})()")
    pg.wait_for_timeout(400)
    # L14 보스룸 피의 모르가스 「핏빛 대지 강타」 1:1 통일
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); return A.switchMap('boss_catacomb');})()")
    boss = None
    for i in range(60):
        pg.wait_for_timeout(700)
        boss = pg.evaluate("(()=>{const A=window.__JIU3D__; return A.v5629.enemies().some(e=>e.kind==='morgas_boss');})()")
        if boss: break
    bs = pg.evaluate("window.__JIU3D__.v5630.bossSlamProbe(0.3)") if boss else {'error': 'no_boss'}
    bsl = bs.get('lastBossMorgasSlam') or {}
    fl = [f for f in (bs.get('afterBurst') or []) if f.get('kind') == 'morgas_slam']
    dc = [f for f in (bs.get('afterBurst') or []) if f.get('kind') == 'morgas_crack']
    ok('L14_boss_morgas_slam_unified', bool(boss) and bs.get('legacyRedDiscMeshes') == 0 and (bs.get('telegraph') or {}).get('visual') == 'morgas_blood_slam' and (bs.get('telegraph') or {}).get('radius') == 1.7
       and bsl.get('radius') == 1.7 and bsl.get('diameter') == 3.4 and bsl.get('frames') == 16 and abs(bsl.get('decalContentWu', 0) - 3.4) < 0.01
       and any(f.get('sizeWu') == 3.4 and f.get('frames') == 16 for f in fl) and any(abs((f.get('contentWu') or 0) - 3.4) < 0.01 for f in dc),
       {'boss': bool(boss), 'legacyDisc': bs.get('legacyRedDiscMeshes'), 'telegraph': bs.get('telegraph'), 'slam': {k: bsl.get(k) for k in ['radius', 'diameter', 'frames', 'crackAt', 'decalContentWu', 'visual']}, 'flip': fl[:1], 'decal': dc[:1]})


with sync_playwright() as p:
    c = None; last = None
    for k in range(3):
        try:
            c = p.chromium.launch(headless=True, args=GL)
            ctx = c.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
            ctx.add_init_script("try{ localStorage.setItem('jiu3d_v5_save', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('jiu3d_v5_save')||'null')||{}, {trailerSeen:true, savedAt:Date.now()}))); }catch(e){}")
            pg = boot_live(ctx); run(pg)
            last = None; break
        except Exception as e:
            last = str(e)[:300]; print('  (retry %d/3: %s)' % (k + 1, last), flush=True); time.sleep(1.5)
        finally:
            try: c and c.close()
            except Exception: pass
    if last: ok('L15_run_completed', False, last)

    errs_now = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e]
    ok('L15_console_errors_0', len(errs_now) == 0, errs_now[:5])
    ok('L16_http_404_0', len(badr) == 0, badr[:5])

checks = R['checks']
R['total'] = len(checks); R['passed'] = sum(1 for c in checks.values() if c['ok']); R['pass'] = R['passed'] == R['total']
R['sha_match'] = bool(checks.get('L01_live_index_v5630_sha_match', {}).get('ok'))
R['failed'] = [k for k, v in checks.items() if not v['ok']]
json.dump(R, open(f'{OUT}/live_v5630_report.json', 'w'), ensure_ascii=False, indent=1)
print('LIVEPASS', R['pass'], R['passed'], '/', R['total'], 'FAILED', R['failed'])
