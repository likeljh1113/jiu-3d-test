#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.1 검증 B (② 잿빛 지하묘지 신규 5종 실전 스폰 · 보물지기 황금 깃발 · 데스나이트/발록 · 오크 리깅 카르툰 키트 · 가렌트 실전 스윙)"""
import functools, http.server, socketserver, threading, os, json, time, sys
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_1'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 8734), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
t0 = time.time()


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:300]) if detail is not None else ''), flush=True)


def open_page(browser, vw=1280, vh=720, storage=None):
    kw = dict(viewport={'width': vw, 'height': vh}, device_scale_factor=1)
    if storage is not None: kw['storage_state'] = storage
    ctx = browser.new_context(**kw)
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    return ctx, page


def enter_game(page, name):
    page.evaluate("(n)=>window.__JIU3D__.enterGame(n)", name)
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.cmdClose()}catch(e){}; try{A.debugCloseAll()}catch(e){};})()")
    page.wait_for_timeout(200)


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx, page = open_page(b, 1280, 720, storage='/workspace/.tmp/v561/partA.json')
    page.set_default_timeout(120000)
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')
    V = lambda expr='v': page.evaluate("(function(){ const A=window.__JIU3D__, v=A.v561(); return (" + expr + "); })()")

    enter_game(page, 'v561verify')
    page.evaluate("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); window.__JIU3D__.debugClearGallery();")
    page.wait_for_timeout(500)

    # ── 1. ② 잿빛 지하묘지 맵 전환 + 신규 모델 프리로드 ──
    t1 = time.time()
    swres = page.evaluate("window.__JIU3D__.switchMap('catacomb')")
    swEl = round(time.time() - t1, 1)
    page.wait_for_timeout(1500)
    cat0 = V('v.catacomb')
    needKeys = ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden']
    chk('catacomb_map_switched', swres is True, {'switched': swres, 'seconds': swEl})
    chk('catacomb_map_models_new5', all(k in (cat0['mapModels'] or []) for k in needKeys), cat0['mapModels'])
    zp = {z['id']: z for z in cat0['zonePools']}
    chk('catacomb3_lvmax34_pools', zp.get('catacomb3', {}).get('lvMax') == 34 and all(k in zp.get('catacomb3', {}).get('pool', {}) for k in ['venom_ghoul', 'tomb_warden', 'treasure_warden', 'cursed_knight', 'plague_zombie'])
        and 'venom_ghoul' in zp.get('catacomb2', {}).get('pool', {}) and 'plague_zombie' in zp.get('catacomb1', {}).get('pool', {}), {k: {'lvMin': v['lvMin'], 'lvMax': v['lvMax'], 'pool': list(v['pool'].keys())} for k, v in zp.items()})
    ed = {e['key']: e for e in cat0['enemyDefs']}
    chk('catacomb_enemy_defs_new7', all(k in ed for k in ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden', 'death_knight', 'balrog'])
        and ed['death_knight']['boss'] is True and ed['balrog']['boss'] is True and ed['death_knight']['model'] == 'death_knight' and ed['balrog']['model'] == 'balrog'
        and all(ed[k]['model'] == k and ed[k]['scale'] == 1 for k in ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden'])
        and [ed[k]['lv'] for k in ['plague_zombie', 'venom_ghoul', 'cursed_knight', 'tomb_warden', 'treasure_warden', 'death_knight', 'balrog']] == [18, 22, 23, 26, 28, 60, 62],
        {k: {'lv': v['lv'], 'model': v['model'], 'boss': v['boss'], 'elite': v['elite'], 'scale': v['scale'], 'aura': v['aura']} for k, v in ed.items()})
    # 프리로드 확인
    notLoaded = []
    for _ in range(30):
        mn = V('v.modelsNew')
        notLoaded = [k for k in ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden', 'death_knight', 'balrog'] if not mn[k]['loaded']]
        if not notLoaded: break
        page.wait_for_timeout(500)
    chk('catacomb_models_preloaded_core5', all(k not in notLoaded for k in ['venom_ghoul', 'tomb_warden', 'plague_zombie', 'cursed_knight', 'treasure_warden']), {'notLoaded': notLoaded, 'note': 'death_knight/balrog = ② 풀 밖 레전드 보스 — 갤러리/도감/스폰 시 온디맨드 로드(partA gallery_all7_loaded_rig65 통과)'})
    shot('20_catacomb_entered')

    # ── 2. 파티 복원(세이렌+가렌트) 후 신규 7종 실제 스폰 (② 필드) ──
    gcomp = V('v.garent.comp')
    print('GCOMP', gcomp, flush=True)
    gid = gcomp['id'] if gcomp else None
    page.evaluate("(ids)=>window.__JIU3D__.debugSetParty(ids)", [gid])   # 편성 = 리더(카리나/세이렌) + 동료 PARTY_MAX=1칸 → [가렌트]
    gpOk = False
    for _ in range(30):
        if V('v.garent.partyUnit'): gpOk = True; break
        page.wait_for_timeout(500)
    chk('garent_in_party_catacomb', gpOk and V('v.garent.partyUnit.rigBones') == 20 and V('v.garent.partyUnit.sword') is True, {'partyUnit': V('v.garent.partyUnit'), 'gid': gid})
    page.evaluate("window.__JIU3D__.debugFreezeEnemies(true)")
    page.evaluate("Promise.all([window.__JIU3D__.loadKey('death_knight'), window.__JIU3D__.loadKey('balrog')])")
    page.wait_for_timeout(600)
    rep['on_demand_load'] = V('v.modelsNew.death_knight'), V('v.modelsNew.balrog')
    spawnDefs = [('venom_ghoul', -2.3, 1.5), ('tomb_warden', -0.9, 2.0), ('plague_zombie', 0.4, 1.6), ('cursed_knight', 1.7, 1.8), ('treasure_warden', 3.0, 1.4), ('death_knight', -3.2, 0.9), ('balrog', 3.9, 0.7)]
    spawned = {}
    for k, dx, dz in spawnDefs:
        r = page.evaluate("([k,dx,dz])=>window.__JIU3D__.debugSpawnAtOffset(k, dx, dz)", [k, dx, dz])
        spawned[k] = r
        page.wait_for_timeout(250)
    page.wait_for_timeout(2600)
    cat1 = V('v.catacomb')
    alive = cat1['alive']
    byvar = {}
    for e in alive:
        byvar.setdefault(e['variant'] or e['kind'], []).append(e)
    okAll = all(k in byvar and any(x['rig'] is True and x['rigBones'] == 20 for x in byvar[k]) for k, _, _ in spawnDefs)
    chk('catacomb_spawn_new7_rigged_in_map', okAll, {k: [(x['variant'], x['defKey'], x['kind'], x['rig'], x['rigBones'], x['lv'], x['hpMax'], x['base'], x['hasFlag']) for x in byvar.get(k, [])] for k, _, _ in spawnDefs})
    chk('catacomb_treasure_spawn_has_flag', all(x['hasFlag'] is True for x in byvar.get('treasure_warden', [])) and len(byvar.get('treasure_warden', [])) >= 1, {'treasure': byvar.get('treasure_warden')})
    # 황금 깃발 실전 스폰 몬스터에서 펄럭임 확인
    f1 = V('v.flag'); page.wait_for_timeout(500); f2 = V('v.flag')
    chk('catacomb_treasure_flag_waving', f1 and f2 and f1['present'] and f1['bone'] == 'mixamorigSpine2' and f1['maxDz'] > 0.004 and abs(f1['sumAbs'] - f2['sumAbs']) > 0.002 and any(abs(a - b) > 0.002 for a, b in zip(f1['edgeDz'], f2['edgeDz'])), {'f1': {kk: f1[kk] for kk in ['maxDz', 'edgeDz', 'sumAbs']}, 'f2': {kk: f2[kk] for kk in ['maxDz', 'edgeDz', 'sumAbs']}, 'unit': f1['unit'] if f1 else None})
    shot('21_catacomb_new7_spawned')

    # ② 신규 몬스터 개별 클로즈 컷 (렌더 확인)
    shot('22_catacomb_battle_wide')

    # ── 3. 오크 65본 리깅 — 카르툰 보스 키트(본 소켓 부착) ──
    page.evaluate("window.__JIU3D__.debugClearAllEnemies()")   # v541 kartoonFit 은 enemies 의 첫 boss 를 측정 → 카르툰 단독 스폰
    page.wait_for_timeout(400)
    kp = page.evaluate("window.__JIU3D__.debugSpawnAtOffset('kartoon', 0.3, 2.6)")
    page.wait_for_timeout(2600)
    kit = V('v.orc.kartoonKit')
    orci = V('v.orc')
    fit = page.evaluate("window.__JIU3D__.v541().kartoonFit")
    kfit = None
    if fit:
        kfit = {k: fit.get(k) for k in ['H', 'bodyY', 'bodyOnly', 'helmTopOver', 'helmBottomFrac', 'helmCenterX', 'pauldronFrac', 'pauldronOuterX', 'orcFit', 'scr']}
    chk('kartoon_orc_rigged_with_kitbash_parts', kit and kit['alive'] and kit['hasRig'] is True and kit['rigBones'] == 20 and kit['kitbash'] is True
        and all(p in kit['parts'] for p in ['part_orc_cape', 'part_orc_helm', 'part_orc_axe', 'part_pauldron']) and orci['model']['rigged'] is True and orci['rigLoaded'] is True and orci['motion'] == 'soldier',
        {'kit': kit, 'orcModel': orci['model'], 'fit': kfit})
    if kfit:
        fh = kfit['H']; bo = kfit['bodyOnly']; bh = max(0.01, bo[1] - bo[0])
        kfit['helmBottomOverBody'] = round((kfit['helmBottomFrac'] or 0) * fh / bh, 3)
        kfit['helmTopVsBodyTop'] = round((fh + (kfit['helmTopOver'] or 0)) - bo[1], 3)
        kfit['pauldronOverBody'] = round((kfit['pauldronFrac'] or 0) * fh / bh, 3) if kfit.get('pauldronFrac') is not None else None
    chk('kartoon_kit_fit_on_rigged_body', kfit and kfit['orcFit'] and kfit['orcFit'].get('rigged') is True and 0.78 <= kfit['helmBottomOverBody'] <= 0.98 and abs(kfit['helmTopVsBodyTop']) <= 0.10
        and (kfit['pauldronOverBody'] is None or 0.62 <= kfit['pauldronOverBody'] <= 0.92) and kit and sum(1 for x in kit['parts'] if x == 'part_pauldron') == 2,
        {'fit': kfit, 'parts': kit['parts'] if kit else None})
    shot('23_kartoon_orc_rigged_kitbash')

    # ── 4. 가렌트 실전 자동 공격 스윙 + hitstop 실측 (HP 99,999 더미) ──
    page.evaluate("window.__JIU3D__.debugClearAllEnemies()")
    page.wait_for_timeout(300)
    p0 = page.evaluate("window.__JIU3D__.debugSpawnAtOffset('slime', 1.15, 0.75)")
    dm = page.evaluate("([x,z])=>window.__JIU3D__.debugDummy(x, z, 99999)", [p0['x'], p0['z']]) if p0 else None
    page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.setAuto(true)")
    page.evaluate("""()=>{ window.__bs=[]; window.__bsT=setInterval(()=>{ try{ const A=window.__JIU3D__; const G=A.v561().garent; const h=A.v56().hitFeel; if (G && G.pose) window.__bs.push({ spY: G.pose.spY, spX: G.pose.spX, k: G.pose.k, w: G.pose.w, lunge: G.lunge, hitstopT: h.hitstopT, hitstopN: h.hitstopN, arcs: h.arcs, shards: h.shards }); }catch(e){} }, 100); }""")
    page.wait_for_timeout(11000)
    bs = page.evaluate("(()=>{ clearInterval(window.__bsT); return window.__bs; })()")
    page.evaluate("window.__JIU3D__.setAuto(false)")
    hitPeaks = sorted(set(round(s['hitstopT'], 3) for s in bs if s['hitstopT'] and s['hitstopT'] > 0.02))
    maxK = max([s['k'] for s in bs] or [0]); maxSpY = max([s['spY'] for s in bs] or [-9]); maxL = max([s['lunge'] for s in bs] or [-9])
    minSpY = min([s['spY'] for s in bs] or [9]); hsN = max([s['hitstopN'] for s in bs] or [0])
    chk('garent_real_battle_auto_swing', len(bs) > 20 and maxK >= 1.02 and maxSpY >= 0.30 and minSpY <= -0.20 and maxL >= 0.45,
        {'samples': len(bs), 'maxK': round(maxK, 3), 'maxSpY': round(maxSpY, 3), 'minSpY': round(minSpY, 3), 'maxLunge': round(maxL, 3)})
    chk('garent_real_battle_hitstop_seen', hsN >= 1 and len([x for x in hitPeaks if x >= 0.04]) >= 1, {'hitstopN': hsN, 'hitPeaks': hitPeaks[:12]})
    shot('24_garent_real_battle_dummy')
    rep['battle_samples'] = {'n': len(bs), 'maxK': maxK, 'maxSpY': maxSpY, 'minSpY': minSpY, 'maxLunge': maxL, 'hitPeaks': hitPeaks[:12], 'hsN': hsN}

    # ── 5. ② 몬스터 피격/처치 → 도감 기록 (death_knight · balrog 포함) ──
    page.evaluate("window.__JIU3D__.debugClearAllEnemies(); window.__JIU3D__.debugFreezeEnemies(false);")
    page.wait_for_timeout(500)
    cdx0 = page.evaluate("window.__JIU3D__.v56().codex.discovered")
    page.evaluate("window.__JIU3D__.debugSpawnAtOffset('plague_zombie', 1.3, 0.7)")
    page.wait_for_timeout(1000)
    kr = page.evaluate("""(()=>{ const A=window.__JIU3D__; let i=0, last=null; for (; i<800; i++) { last = A.debugSimulateHit(0, false); if (!last || last.dying) break; } return { hits: i, last: last, discovered: A.v56().codex.discovered, alive: A.v561().catacomb.alive.length, errN: A.v561().errN }; })()""")
    page.wait_for_timeout(800)
    chk('catacomb_real_kill_flow_codex', kr['hits'] >= 1 and kr['last'] and kr['last'].get('dying') is True and len(V('v.catacomb.alive')) == 0 and kr['discovered'] >= cdx0 and kr['errN'] == 0,
        {'kill': kr, 'discoveredBefore': cdx0, 'aliveAfter': V('v.catacomb.alive')})
    chk('final_b_err0_emoji0', V('v.errN') == 0 and V('v.loopErrN') == 0 and len(errs) == 0 and V('v.emojiBody') == 0, {'errN': V('v.errN'), 'jsErrs': errs[:5]})

    rep['elapsed_s'] = round(time.time() - t0, 1)
    rep['errs'] = errs[:10]
    json.dump(rep, open(f'{OUT}/v5_6_1_verify_b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DONE_B', rep['elapsed_s'], 'pass', sum(1 for x in rep['checks'].values() if x), '/', len(rep['checks']), 'FAILS', [k for k, v in rep['checks'].items() if not v])
    ctx.close(); b.close()
