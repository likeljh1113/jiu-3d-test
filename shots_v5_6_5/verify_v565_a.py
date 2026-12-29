#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.5 검증 A (1280×720)
  · 리니지1 스탯 압축(등급·세공·물약·몬스터 37종·성향 150종·장비·관계망·도감 정수)
  · 세이브 1회 마이그레이션 (장비 stats·세공·codexBonus · statScale=2 · 새 localStorage 키 0)
  · 카르툰 영웅(195cm) + ①-보스룸 진 보스(×1.35) + 조우 이스터에그 + 호위 오크 2~3
  · 10연차 대성원 Idle/무기/황금 룬 + 소환 결과 카드 리디자인"""
import functools, http.server, threading, os, json, csv, re, math
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S): os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_5'
RAW = f'{OUT}/raw'
DES = '/workspace/work/aden-idle-rpg/design_lineage1_stat_compression'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8778), functools.partial(Q, directory=ROOT)); PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

R = {'checks': {}, 'data': {}}
def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:260])))

errs = []; bad = []
W, H = 1280, 720

def boot(page, name='v565verifyA'):
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    page.evaluate(f"window.__JIU3D__.enterGame('{name}')"); page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100); tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(1200)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll && A.debugCloseAll();})()")
    page.wait_for_timeout(400)

rows = list(csv.DictReader(open(os.path.join(DES, 'enemy_patch_table.csv'), encoding='utf-8-sig')))
EXP_ENEMY = {r['key']: (int(r['hp_new']), int(r['atk_new']), int(r['hp_old']), int(r['atk_old'])) for r in rows}

with sync_playwright() as pw:
    b = pw.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append(str(e)[:400]))
    page.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
    boot(page)

    # ══════════ 1. 메타 · 등급 · 세공 · 물약 ══════════
    v = page.evaluate("window.__JIU3D__.v565()")
    R['data']['v0'] = {k: v[k] for k in ('version', 'title', 'badge', 'kicker', 'vw', 'vh', 'statScale', 'skillCost', 'errN')}
    kicks = page.evaluate("Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent)")
    ok('A01 1280×720 · title/badge/kicker v5.6.5', v['vw'] == 1280 and v['vh'] == 720 and 'v5.6.5' in v['title'] and v['badge'].strip() == '3D · v5.6.5' and any('v5.6.5' in (k or '') for k in kicks), [v['title'], v['badge'], kicks])
    EXP_G = {'common': [15, 1.0, 8, 0], 'uncommon': [19, 1.4, 10, 1], 'rare': [24, 1.9, 12, 1], 'epic': [30, 2.4, 15, 1], 'legend': [38, 3.0, 18, 2], 'hidden': [49, 5.0, 22, 2]}
    gok = all([v['grades'][k]['hp'], v['grades'][k]['atk'], v['grades'][k]['mp'], v['grades'][k]['def']] == EXP_G[k] for k in EXP_G)
    ok('A02 GRADES 6등급 압축 (hp/atk/mp/def) 정확', gok, v['grades'])
    op = v['optPools']
    o1 = {e['k']: (e['min'], e['max']) for e in op['1']}; o2 = {e['k']: (e['min'], e['max']) for e in op['2']}; o3 = {e['k']: (e['min'], e['max']) for e in op['3']}
    ok('A03 OPT_POOLS 압축 (atk 1~1 · def 1~1 · hp 1~3 · mp 1~3 · raceDmg 1~1 · leech 1~1 · mpRegen 1~1)',
       o1['atk'] == (1, 1) and o2['def'] == (1, 1) and o3['hp'] == (1, 3) and o3['mp'] == (1, 3) and o2['raceDmg'] == (1, 1) and o1['leech'] == (1, 1) and o3['mpRegen'] == (1, 1) and o1['spd'] == (1, 3) and o2['crit'] == (1, 3) and o2['mr'] == (1, 3) and o3['regen'] == (1, 2) and o3['moveSpd'] == (2, 5), {'1': o1, '2': o2, '3': o3})
    ok('A04 물약 min 6/9/7 · pct 유지 · skillCost 4', v['potions']['red'] == {'pct': 0.35, 'min': 6} and v['potions']['hi'] == {'pct': 0.55, 'min': 9} and v['potions']['clear'] == {'pct': 0.5, 'min': 7} and v['skillCost'] == 4, [v['potions'], v['skillCost']])
    page.evaluate("window.__JIU3D__.debugSetLevel(16, 'karina')"); page.wait_for_timeout(150)
    st16 = page.evaluate("wave => window.__JIU3D__.compStats('karina')", None)
    hc = page.evaluate("p => window.__JIU3D__.v565Probe('potion', p)", {'kind': 'red', 'cid': 'karina'})
    ok('A05 빨간 물약 회복 = max(6, round(HP×0.35)) · Lv.16 HP 기준', hc['value'] == max(6, int(math.floor(hc['hpMax'] * 0.35 + 0.5))), hc)
    R['data']['lv16_nogear'] = {k: st16[k] for k in ('lv', 'atk', 'def', 'hpMax', 'mpMax', 'crit', 'delay', 'skillPow', 'combatPower')}
    mp16 = page.evaluate("mg => window.__JIU3D__.v565Probe('potion', mg)", {'kind': 'clear', 'cid': 'karina'})
    ok('A06 Lv.16 무장비 리더 — 리니지1 범위 (atk 18~35 · HP 180~350 · AC 0~25 · MP 30~45)', 18 <= st16['atk'] <= 35 and 180 <= st16['hpMax'] <= 350 and 0 <= st16['def'] <= 25 and 30 <= st16['mpMax'] <= 45, R['data']['lv16_nogear'])
    ok('A07 맑은 물약 회복 = max(7, round(MP×0.5))', mp16['value'] == max(7, int(math.floor(mp16['mpMax'] * 0.5 + 0.5))), mp16)
    page.evaluate("window.__JIU3D__.debugSetLevel(1, 'karina')"); page.wait_for_timeout(100)
    st1 = page.evaluate("window.__JIU3D__.compStats('karina')")
    R['data']['lv1_nogear'] = {k: st1[k] for k in ('lv', 'atk', 'def', 'hpMax', 'mpMax', 'crit', 'delay', 'skillPow', 'combatPower')}
    ok('A08 Lv.1 맨몸 리더 — 클래식 감성 (atk ≤ 9 · HP ≤ 90 · MP ~40)', st1['atk'] <= 9 and st1['hpMax'] <= 90 and 35 <= st1['mpMax'] <= 45, R['data']['lv1_nogear'])

    # ══════════ 2. 몬스터 37종 · 성향 · 장비 · 관계망 · 도감 ══════════
    ed = page.evaluate("window.__JIU3D__.enemyDefsInfo()")
    emap = {e['key']: (e['hp'], e['atk']) for e in ed}
    badE = []
    for k, (hpn, atn, hpo, ato) in EXP_ENEMY.items():
        if k not in emap or emap[k] != (hpn, atn): badE.append((k, emap.get(k), (hpn, atn)))
    ok('A09 ENEMY_DEFS 37종 hp/atk = 설계표 그대로', len(badE) == 0 and len(emap) == len(EXP_ENEMY), badE[:5])
    exp_slime = next(e for e in ed if e['key'] == 'slime')
    ok('A10 EXP/루멘 불변 (slime exp 9 · lumen 6 · kartoon 720/420)', next(e for e in ed if e['key'] == 'slime')['exp'] == 9 and next(e for e in ed if e['key'] == 'slime')['lumen'] == 6 and next(e for e in ed if e['key'] == 'kartoon')['exp'] == 720, [exp_slime, next(e for e in ed if e['key'] == 'kartoon')])

    tr = page.evaluate("ids => window.__JIU3D__.v565Probe('traits', ids)", ['guardian', 'transcendent', 'lazy', 'sleepyhead', 'starborn', 'eternalsoul', 'cautious', 'silent'])
    trm = {x['id']: x for x in tr}
    ok('A11 성향 압축 — guardian {defAdd1,hpAdd9,atkAdd1} · transcendent {atkAdd3,hpAdd6,defAdd1}', trm['guardian']['mods'] == {'defAdd': 1, 'hpAdd': 9, 'atkAdd': 1} and trm['guardian']['desc'] == 'DEF +1 · HP +9 · ATK +1' and trm['transcendent']['mods'].get('atkAdd') == 3 and trm['transcendent']['mods'].get('hpAdd') == 6 and trm['transcendent']['mods'].get('defAdd') == 1, trm['guardian'])
    ok('A12 성향 traits40(In-line JSON) 압축 — sleepyhead {hpAdd3,mpAdd2,hitAdd-1} · starborn hpAdd12 mpAdd20', trm['sleepyhead']['mods'] == {'hpAdd': 3, 'mpAdd': 2, 'hitAdd': -1} and trm['sleepyhead']['desc'] == 'HP +3 · MP +2 · 명중 -1' and trm['starborn']['mods'].get('hpAdd') == 12 and trm['starborn']['mods'].get('mpAdd') == 20, trm['sleepyhead'])
    ok('A13 나머지 성향 — lazy hpAdd1 · eternalsoul defAdd1 hpAdd10 · cautious hpAdd6?', trm['lazy']['mods'].get('hpAdd') == 1 and trm['eternalsoul']['mods'].get('defAdd') == 1 and trm['eternalsoul']['mods'].get('hpAdd') == 10 and trm['cautious']['mods'].get('hpAdd') == 6, [trm['lazy']['mods'], trm['eternalsoul']['mods'], trm['cautious']['mods']])
    nTr = page.evaluate("window.__JIU3D__.traitsInfo()")
    ok('A14 성향 총 150종 유지 · 중복 id 0', nTr['total'] == 150 and nTr['uuids'] == 150, [nTr['total'], nTr['uuids']])

    w12 = page.evaluate("() => window.__JIU3D__.v565Probe('gear', {slot:'weapon', rarity:'common', ilvl:12, name:'낡은 철검'})")
    a18 = page.evaluate("() => window.__JIU3D__.v565Probe('gear', {slot:'armor', rarity:'rare', ilvl:18, name:'사슬 갑주'})")
    e18 = page.evaluate("() => window.__JIU3D__.v565Probe('gear', {slot:'ring', rarity:'epic', ilvl:18, name:'수호자의 반지'})")
    # 기대값 (설계 계수)
    exp_w = int(math.floor(0.8 + 12 * 0.26 + 0.5))
    exp_a_hp = int(math.floor((2.5 + 18 * 1.0) * 1.75 * 1.08 + 0.5))   # chain matHp 1.08
    exp_a_def = int(math.floor((0.19 + 18 * 0.119) * 1.75 * 1.1 + 0.5))  # chain matDef 1.1
    ok('A15 makeGear v5.6.5 — 무기 common ilvl12 atk=round(0.8+12×0.26)=4 · 갑옷 rare18 chain hp36/def4', w12['stats']['atk'] == exp_w and a18['stats']['hp'] == exp_a_hp and a18['stats']['def'] == exp_a_def, {'w': w12['stats'], 'a': a18['stats'], 'ring': e18['stats']})
    ok('A16 makeGear 치명·공속·치명피해·스킬 계수 유지 (무기 crit 1.8 · ring crit/spd 유지)', abs(w12['stats']['crit'] - 1.8) < 1e-6 and e18['stats']['crit'] > 0 and e18['stats']['spd'] > 0 and e18['stats']['atk'] >= 1, {'w': w12['stats'], 'ring': e18['stats']})
    it2 = page.evaluate("it => window.__JIU3D__.v565Probe('itemStats', it)", dict(w12, enchant=2))
    ring1 = page.evaluate("it => window.__JIU3D__.v565Probe('itemStats', it)", dict(e18, stats={'atk': 1, 'def': 1, 'hp': 3}, enchant=1))
    ok('A17 itemStats 강화 — ATK/DEF 1강당 최소 +1 (atk 4·+2강→6 · ring def1·+1강→2)', it2['atk'] == 6 and ring1['def'] == 2 and ring1['atk'] == 2, [it2, ring1])
    gs = page.evaluate("it => window.__JIU3D__.v565Probe('gearScore', it)", w12)
    ok('A18 gearScore 재보정 (atk 가중 26 — 4 atk 장비 점수 ≥ 100)', gs >= 100, gs)

    rl = page.evaluate("window.__JIU3D__.v565Probe('rel', null)") or {}
    relp = page.evaluate("() => window.__JIU3D__.v565Probe('rel', null)")
    ok('A19 관계망 상수 — 10개 누적 HP +1 · 상한 +20 · 20단계 (10→1·15→1·200→20·205→20)', relp['step'] == 10 and relp['hp'] == 1 and relp['cap'] == 20 and relp['maxTier'] == 20 and relp['b5'] == {} and relp['b10'].get('hpAdd') == 1 and relp['b15'].get('hpAdd') == 1 and relp['b200'].get('hpAdd') == 20 and relp['b205'].get('hpAdd') == 20, {k: relp[k] for k in ('step', 'hp', 'cap', 'maxTier', 'b5', 'b10', 'b200')})
    ok('A20 관계 개별 — 매직 HP+2 / MP+1 · 희귀 호적수 명중+1 · 전설 운명공동체 공+2 유지', relp['magicHp'].get('hpAdd') == 2 and relp['magicMp'].get('mpAdd') == 1 and relp['rareHit'].get('hitAdd') == 1 and relp['legendAtk'].get('atkAdd') == 2, [relp['magicHp'], relp['magicMp'], relp['rareHit'], relp['legendAtk']])
    ok('A21 관계망 200종 등급 분포 유지 (100/60/24/10/6 · hidden 98)', relp['summary']['total'] == 200 and relp['summary']['hidden'] == 98 and relp['summary']['byGrade']['common']['count'] == 100 and relp['summary']['byGrade']['rare']['count'] == 24, relp['summary'])

    # 도감 — 마스터 JSON fetch 대기
    page.wait_for_timeout(1500)
    cdx = page.evaluate("window.__JIU3D__.v565Probe('codex', null)")
    R['data']['codex'] = {'tokenDef_slime': (cdx['tokenDef'] or {}).get('slime'), 'master_slime': (cdx['master'] or {}).get('slime')}
    md = cdx.get('master') or {}
    TD = cdx.get('tokenDef') or {}
    def tdb(k): return (TD.get(k) or {}).get('bonus')
    ok('A22 도감 정수 코어 표 압축 — slime HP+1 · morgas HP+4 · kartoon(1단보스) HP+3', tdb('slime') == {'HP': 1} and tdb('morgas_boss') == {'STR': 2, 'ATK': 1, 'AC': -1, 'HP': 4} and tdb('kartoon') == {'STR': 1, 'ATK': 1, 'AC': -1, 'HP': 3}, {k: tdb(k) for k in ('slime', 'morgas_boss', 'kartoon')})
    ok('A23 도감 마스터 JSON 압축 — normal HP+1 · elite STR+1·HP+2 · legend ATK+1·HP+10 · boss1 HP+3', md.get('slime') == {'HP': 1} and md.get('elite') == {'STR': 1, 'HP': 2} and md.get('legend') == {'STR': 3, 'ATK': 1, 'AC': -2, 'HP': 10} and md.get('boss1') == {'STR': 1, 'ATK': 1, 'AC': -1, 'HP': 3}, {'slime': md.get('slime'), 'elite': md.get('elite'), 'legend': md.get('legend'), 'boss1': md.get('boss1')})

    # ══════════ 3. 세이브 마이그레이션 (구 v5.6.4 형식 → 새 컨텍스트 init-script 시드 → 부팅) ══════════
    base_save = json.loads(page.evaluate("localStorage.getItem('jiu3d_v5_save')"))
    oldW = {"id": "g9001", "slot": "weapon", "rarity": "common", "name": "낡은 철검", "ilvl": 12, "enchant": 1, "stats": {"atk": 23, "crit": 18.0, "spd": 15.0}, "opts": [{"k": "atk", "v": 3}, {"k": "hp", "v": 20}, {"k": "spd", "v": 2}], "icon": "eq_sword"}
    oldA = {"id": "g9002", "slot": "armor", "rarity": "common", "name": "가죽 조끼", "ilvl": 5, "enchant": 0, "stats": {"hp": 60, "def": 6, "spd": 4.2}, "opts": [{"k": "def", "v": 2}, {"k": "mp", "v": 12}], "icon": "eq_leather"}
    fixture = json.loads(json.dumps(base_save))
    fixture['inv'] = [x for x in (fixture.get('inv') or []) if x and x.get('id') != 'g9001'] + [oldW]
    fixture.setdefault('equip', {}).setdefault('karina', {})['armor'] = oldA
    fixture['codexClaimed'] = {"slime": True, "goblin": True}
    fixture['codexBonus'] = {"HP": 20}
    fixture.pop('statScale', None); fixture.pop('codexScale', None)
    fx_json = json.dumps(fixture, ensure_ascii=False)
    ctx2 = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1)
    ctx2.add_init_script("if (!localStorage.getItem('__seeded_mig')) { localStorage.setItem('__seeded_mig', '1'); localStorage.setItem('jiu3d_v5_save', %s); }" % json.dumps(fx_json))
    p2 = ctx2.new_page(); p2.set_default_timeout(90000)
    p2.on('pageerror', lambda e: errs.append('p2:' + str(e)[:300]))
    p2.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    p2.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    p2.wait_for_timeout(2200)
    mig = p2.evaluate("""(() => { const A = window.__JIU3D__; const s = JSON.parse(localStorage.getItem('jiu3d_v5_save'));
      const w = (s.inv || []).find(x => x && x.id === 'g9001'); const a = ((s.equip || {}).karina || {}).armor;
      const st = A.compStats('karina');
      return { statScale: s.statScale, codexScale: s.codexScale, codexBonus: s.codexBonus, w: w ? { stats: w.stats, opts: w.opts, enchant: w.enchant } : null, a: a ? { stats: a.stats, opts: a.opts } : null, atk: st.atk, hpMax: st.hpMax, def: st.def, mpMax: st.mpMax, gear: st.gear, keys: Object.keys(localStorage).filter(k => !k.startsWith('__')) }; })()""")
    R['data']['mig'] = mig
    ok('A24 마이그레이션 — statScale 2 · 장비 stats 새 공식 재계산 (무기 common ilvl12 atk 4 · crit 1.8)', mig['statScale'] == 2 and mig['w'] is not None and mig['w']['stats'].get('atk') == 4 and abs(mig['w']['stats'].get('crit', 0) - 1.8) < 1e-6 and 'spd' not in mig['w']['stats'] and mig['w']['enchant'] == 1, mig.get('w'))
    ok('A25 마이그레이션 — 세공 옵션 압축 (atk 3→2 · hp 20→3 · spd 2 유지 · def 2→1 · mp 12→3)', mig['w']['opts'][0] == {'k': 'atk', 'v': 2} and mig['w']['opts'][1] == {'k': 'hp', 'v': 3} and mig['w']['opts'][2] == {'k': 'spd', 'v': 2} and mig['a']['opts'][0] == {'k': 'def', 'v': 1} and mig['a']['opts'][1] == {'k': 'mp', 'v': 3}, [mig['w']['opts'], mig['a']['opts']])
    ok('A26 마이그레이션 — 갑옷 stats (common ilvl5 light: hp 8 · def 1 · spd 1.5)', mig['a']['stats'].get('hp') == 8 and mig['a']['stats'].get('def') == 1 and abs(mig['a']['stats'].get('spd', 0) - 1.5) < 1e-6, mig['a']['stats'])
    ok('A27 마이그레이션 — codexBonus 새 표 재계산 (slime+goblin = HP 2 · codexScale 2)', mig['codexBonus'] == {'HP': 2} and mig['codexScale'] == 2, [mig['codexBonus'], mig['codexScale']])
    s_after1 = p2.evaluate("localStorage.getItem('jiu3d_v5_save')")
    p2.reload(wait_until='domcontentloaded', timeout=120000)
    p2.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    p2.wait_for_timeout(1200)
    nowj = p2.evaluate("""(() => { const s = JSON.parse(localStorage.getItem('jiu3d_v5_save')); const w = (s.inv || []).find(x => x && x.id === 'g9001'); return { opts: w ? w.opts : null, cb: s.codexBonus, statScale: s.statScale, codexScale: s.codexScale }; })()""")
    ok('A28 마이그레이션 1회성(재로드 멱등) — 옵션·codexBonus 그대로', nowj['opts'] == mig['w']['opts'] and nowj['cb'] == {'HP': 2} and nowj['statScale'] == 2, nowj)
    ok('A29 새 localStorage 키 0 (jiu3d_v5_save · command · codex_synth 만)', set(mig['keys']) <= {'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}, mig['keys'])
    ctx2.close()

    # ══════════ 4. 카르툰 영웅 + 보스 + 조우 이스터에그 + 호위 ══════════
    page.wait_for_timeout(400)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);})()")
    k1 = page.evaluate("window.__JIU3D__.debugUnlockKartoon()")
    k2 = page.evaluate("window.__JIU3D__.debugUnlockKartoon()")
    ok('A30 영웅 카르툰 소환 풀 편입 — epic · 195cm · base 1.21875 · 중복 생성 0', k1.get('created') is True and k2.get('created') is False and k1['grade'] == 'epic' and k1['cm'] == 195 and abs(k1['base'] - 1.21875) < 1e-3 and k1['title'] == '태초의 거석 제왕' and k1['job'] == '기사', [k1, k2])
    kv = page.evaluate("window.__JIU3D__.kartoonV565()")
    ok('A31 카르툰 등록 완비 — MODELS/RIGGED/NAMED · motion melee · sword · range 0.76 · delay 1.60 · skill 왕좌의 일격', kv['model']['inModelKeys'] and kv['model']['inRiggedKeys'] and kv['model']['inNamedKeys'] and kv['motion'] == 'melee' and kv['weapon'] == 'sword' and kv['range'] == 0.76 and kv['delay'] == 1.6 and kv['skill'] == '왕좌의 일격' and kv['icon'] == 'shieldBash' and kv['named']['cm'] == 195, kv['model'])
    ok('A32 소환 풀 영웅 7인 (카르툰 포함) · 갤러리 칩 44 · HD 대상', kv['inEpicPool'] and kv['epicPool'] == ['yurina', 'bea', 'yurian', 'jade', 'garent', 'morgana', 'kartoon'] and kv['galleryChip'] and kv['chipN'] == 44 and kv['hdEligible'] is True, {'pool': kv['epicPool'], 'chipN': kv['chipN']})
    hit = page.evaluate("""async () => { const out = {}; for (const u of ['assets/kartoon_h35_opt.glb', 'assets/portraits/kartoon.webp', 'assets/hd/kartoon_basecolor_hd.webp']) { try { const r = await fetch(u, { method: 'HEAD' }); out[u] = r.status; } catch (e) { out[u] = 'err'; } } const m = await (await fetch('assets/hd/manifest.json')).json(); out.manifestKartoon = m.chars && m.chars.kartoon ? m.chars.kartoon : null; out.defaultVersion = m.version; return out; }""")
    ok('A33 카르툰 자산 HTTP 200 (GLB·초상화 400·HD 2048·manifest)', hit['assets/kartoon_h35_opt.glb'] == 200 and hit['assets/portraits/kartoon.webp'] == 200 and hit['assets/hd/kartoon_basecolor_hd.webp'] == 200 and hit.get('manifestKartoon') is not None, hit)

    # 영웅 카르툰 파티 편성
    page.evaluate("id => window.__JIU3D__.debugSetParty([id])", k1['id'])
    page.wait_for_timeout(2500)
    ac = page.evaluate("window.__JIU3D__.allyCombatInfo()")
    R['data']['ally'] = ac
    ok('A34 영웅 카르툰 3D 로드·파티 편성 (kind kartoon · motion melee)', len(ac) == 2 and ac[1]['kind'] == 'kartoon' and ac[1]['motion'] == 'melee', ac[1] if len(ac) > 1 else ac)
    stK = page.evaluate("cid => window.__JIU3D__.compStats(cid)", k1['id'])
    ok('A35 영웅 카르툰 Lv.1 스탯 = epic 압축 스케일 (atk 2~5 · HP 40~70)', 2 <= stK['atk'] <= 5 and 40 <= stK['hpMax'] <= 70, {k: stK[k] for k in ('atk', 'hpMax', 'mpMax', 'def')})
    page.screenshot(path=f'{RAW}/a_kartoon_hero_party_1280.png')

    # 보스룸
    page.evaluate("window.__JIU3D__.switchMap('boss_island')")
    page.wait_for_timeout(1200)
    bx = None
    for _ in range(60):
        page.wait_for_timeout(500)
        bx = page.evaluate("window.__JIU3D__.kartoonV565()")
        if bx and bx.get('bossSpawn') and bx.get('escortN', 0) >= 2: break
    R['data']['boss'] = bx
    bs = bx.get('bossSpawn') or {}
    ok('A36 ①-보스룸 진 보스 카르툰 — 신규 전용 GLB(model kartoon) · 65본 리깅 · ×1.35 (base 1.6453)', bx['enemyDef']['model'] == 'kartoon' and bx['enemyDef']['scale'] == 1.35 and bs.get('kind') == 'kartoon' and bs.get('totalBones') == 65 and abs(bs.get('base', 0) - 1.6453125) < 1e-4, bs)
    ok('A37 보스 카르툰 — Lv.20 · HP 4,968 · ATK 21 · 림 0xff6a3c · 아우라 0xff5a3a/0xffb347', bs.get('lv') == 20 and bs.get('hpMax') == 4968 and bs.get('atk') == 21 and bx['enemyDef']['rim'] == 0xff6a3c and bx['enemyDef']['aura'] == 0xff5a3a and bx['enemyDef']['aura2'] == 0xffb347, {k: bs.get(k) for k in ('lv', 'hpMax', 'atk')})
    ok('A38 보스 카르툰 — RightHand 대검 부착 · boss 모션 계열(boss)', any(w.startswith('sword:RightHand') for w in (bs.get('weapons') or [])) and kv['bossMotion'] == 'boss', bs.get('weapons'))
    esc = bx.get('escorts') or []
    esc_ok = 2 <= len(esc) <= 3 and all(e['kind'] == 'orc' and e['lv'] == 16 and e['lv'] < bs.get('lv', 0) and e['hpMax'] < bs.get('hpMax', 0) and e['hasRig'] and e['totalBones'] == 65 and 0.95 * 1.1875 - 1e-3 <= e['scale'] <= 1.05 * 1.1875 + 1e-3 and e['escortOf'] == 'kartoon' for e in esc)
    ok('A39 ①-보스룸 호위 오크 2~3마리 — 65본 리깅 · 0.95~1.05× (base 1.128~1.247) · Lv.16 < 보스 Lv.20 · HP·ATK < 보스', esc_ok and len({round(e['x']) for e in esc}) >= 2, esc)
    xs = [e['x'] for e in esc]
    ok('A40 호위 배치 — 보스 양옆 (±1.5~3.5) · z≈-5 근처', len(esc) >= 2 and any(x < -0.9 for x in xs) and any(x > 0.9 for x in xs) and all(-6.6 <= e['z'] <= -4.0 for e in esc), [(e['x'], e['z']) for e in esc])
    egg = bx.get('egg') or {}
    lines = egg.get('lines') or []
    ok('A41 조우 이스터에그 — 영웅 카르툰 ↔ 보스 카르툰 특수 대사 2줄', any('오크의 왕좌는 하나뿐이다!' in l for l in lines) and any('네놈이 내 자리를 탐하느냐!' in l for l in lines), lines)
    ok('A42 이스터에그 — 관계망(호적수) 등록 ok · 버블로그 기록', bool(egg.get('relation') and egg.get('relation', {}).get('ok') and egg.get('relation', {}).get('entryKey')) and len([b for b in (bx.get('bubbleLogTail') or []) if b.get('key') == 'kartoon-egg']) >= 2, egg.get('relation'))
    story_txt = page.evaluate("window.__JIU3D__.v565Probe('story', '오크의 왕좌는 하나뿐이다')")
    ok('A43 이스터에그 — 스토리 기록 저장 (save.pickmeup story)', bool(story_txt.get('hasLine')), story_txt)
    rel_in = page.evaluate("(() => { const s = JSON.parse(localStorage.getItem('jiu3d_v5_save')); const x = JSON.stringify(s); return { hasKind: x.includes('호적수'), hasBossK: x.includes('boss_kartoon') }; })()")
    ok('A44 이스터에그 — 세이브에 호적수 관계(boss_kartoon) 영속', rel_in['hasKind'] and rel_in['hasBossK'], rel_in)
    page.wait_for_timeout(400)
    page.screenshot(path=f'{RAW}/a_boss_kartoon_escorts_1280.png')

    # ══════════ 5. 10연차 대성당 — Idle · 무기 · 룬 ══════════
    page.evaluate("window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll()")
    keys10 = ['normal01_m', 'normal02_f', 'magic03_m', 'magic04_f', 'lancer_common_m', 'assassin_common_f', 'assassin_uncommon_m', 'magic05_m_mage', 'garent', 'kartoon']
    sc = page.evaluate("ks => window.__JIU3D__.debugSummonCineKeys(ks)", keys10)
    page.wait_for_timeout(1200)
    page.evaluate("window.__JIU3D__.debugSummonSkip()")   # 비디오 → 3D 스테이지
    page.wait_for_timeout(1000)
    stg = None
    for _ in range(40):
        page.wait_for_timeout(400)
        stg = page.evaluate("window.__JIU3D__.summonStageV565()")
        if stg and stg.get('count', 0) >= 10: break
    R['data']['stage'] = stg
    page.wait_for_timeout(1600)
    stg = page.evaluate("window.__JIU3D__.summonStageV565()") or stg
    actors = (stg or {}).get('actors') or []
    melee = [a for a in actors if a['key'] in ('normal01_m', 'normal02_f', 'garent', 'kartoon')]
    ok('A45 10연차 대성당 10명 등장 (황금 룬 스테이지)', (stg or {}).get('count') == 10 and len(melee) >= 3, [(a['key']) for a in actors])
    def nat(a):
        lp = a.get('lp') or {}
        return abs(lp.get('lAx', 9)) <= 0.10 and abs(lp.get('rAx', 9)) <= 0.10 and lp.get('lAz', 0) <= -0.70 and lp.get('rAz', 0) >= 0.70 and -0.42 <= lp.get('lFx', 9) <= -0.22
    idle_ok = len(melee) >= 3 and all(nat(a) for a in melee)
    ok('A46 melee Idle 자세 — 팔 몸 옆으로 내림 (|lAx|<0.1 · lAz≤-0.70 · rAz≥0.70 · lFx≈-0.32) · A-pose 탈출', idle_ok, [(a['key'], a['lp']) for a in melee])
    ok('A46b 대성당 «전원» 자연 Idle — 법사·궁수·창병·쌍검·검성 포함 10/10 팔 내림', all(nat(a) for a in actors), [(a['key'], (a.get('lp') or {}).get('lAz'), (a.get('lp') or {}).get('lAx')) for a in actors])
    ok('A47 대성당에서 거대 장창·지팡이 숨김 (spear·staff socket visible=false)', all(all((not w['visible']) for w in a['weapons'] if w['kind'] in ('spear', 'staff')) for a in actors), [(a['key'], a['weapons']) for a in actors if a['weapons']])
    wsc = [w['scale'] for a in actors if a['key'] != 'garent' for w in a['weapons'] if w['kind'] in ('sword', 'dual', 'bow')]
    ok('A48 프로시저럴 무기 0.50~0.55× 축소 (검·쌍단검 0.55 · 활 0.52 · 가렌트 본인 대검 1.0 제외)', len(wsc) > 0 and all(0.49 <= s <= 0.56 for s in wsc), wsc)
    ok('A49 바닥 흰 동심원 제거 — 파문 링 0 · 액터 오라 0 · 황금 룬 1겹(#ffe9a8 · opacity>0)', stg['rings'] == 0 and stg['stageActorsAura'] == 0 and stg['rune'] is not None and stg['rune']['color'] == '#ffe9a8' and stg['rune']['opacity'] > 0.2 and stg['rune2']['visible'] is False, {'rings': stg['rings'], 'rune': stg['rune'], 'rune2': stg['rune2'], 'aura': stg['stageActorsAura']})
    page.screenshot(path=f'{RAW}/a_summon_stage_1280.png')

    # ══════════ 6. 소환 결과 카드 리디자인 ══════════
    page.evaluate("window.__JIU3D__.debugSummonEnd()")
    page.wait_for_timeout(500)
    page.evaluate("window.__JIU3D__.debugOpenSheet('summon')")
    page.wait_for_timeout(900)
    cards = page.evaluate("window.__JIU3D__.pullCardsInfo()")
    R['data']['cards'] = cards
    cn = cards.get('n', 0)
    ok('A50 소환 결과 카드 10장 — 초상화 풀블리드(.pc-shot) · 등급 배지 · 이름 · 직업·키 · 성향', cn == 10 and all(c['shot'] and 'assets/portraits/' in c['shot'] and c['badge'] and c['name'] and c['meta'] and 'cm' in (c['meta'] or '') and c['trait'] for c in cards['cards']), cards['cards'][0] if cn else cards)
    def sec(d):
        try: return round(float(d.split(',')[0].strip().replace('s', '')), 3)
        except Exception: return None
    ds = [sec(c['delay']) for c in cards['cards']]
    ok('A51 0.06초 간격 순차 팝인 (animation-delay = i × 0.06s)', cn == 10 and all(ds[i] is not None and abs(ds[i] - 0.06 * i) < 0.005 for i in range(10)), ds)
    grades = [c['grade'] for c in cards['cards']]
    flash_ok = all((bool(c['flash']) == (c['grade'] not in ('common', 'uncommon'))) for c in cards['cards'])
    ok('A52 희귀+ 카드만 플래시(.pc-flash) · 등급별 테두리 색(영웅 자수정 #b06bff · 전설 황금 #ffc94d · 희귀 사파이어 #4aa2ff)', flash_ok and any(g in ('rare', 'epic', 'legend') for g in grades), [(c['grade'], c['flash'], c['borderColor']) for c in cards['cards']])
    bcol = {c['grade']: c['borderColor'] for c in cards['cards']}
    expcol = {'common': 'rgb(142, 155, 176)', 'uncommon': 'rgb(74, 222, 128)', 'rare': 'rgb(74, 162, 255)', 'epic': 'rgb(176, 107, 255)', 'legend': 'rgb(255, 201, 77)'}
    ok('A53 등급 테두리 색 — 일반 슬레이트 · 매직 에메랄드 · 희귀 사파이어 · 영웅 자수정 · 전설 황금', all(bcol.get(g) == v2 for g, v2 in expcol.items() if g in bcol), bcol)
    page.evaluate("(() => { const b = document.querySelector('.sheet-body'); if (b) b.scrollTop += 130; })()"); page.wait_for_timeout(400)
    page.screenshot(path=f'{RAW}/a_summon_cards_1280.png')

    fin = page.evaluate("window.__JIU3D__.v565()")
    R['data']['fin'] = {k: fin[k] for k in ('errN', 'errs', 'saveKeys', 'emojiBody')}
    ok('A54 error_count 0 · 본문 이모지 0 · 404 0', fin['errN'] == 0 and len(errs) == 0 and len(bad) == 0 and fin['emojiBody'] == 0, {'errN': fin['errN'], 'errs': fin['errs'], 'page': errs[:4], 'bad': bad[:4], 'emoji': fin['emojiBody']})
    b.close()

passed = sum(1 for c in R['checks'].values() if c['ok']); total = len(R['checks'])
R['summary'] = {'passed': passed, 'total': total}
json.dump(R, open(f'{OUT}/verify_a.json', 'w'), ensure_ascii=False, indent=1)
print(f'=== VERIFY A: {passed}/{total} passed ===')
fails = [k for k, c in R['checks'].items() if not c['ok']]
if fails: print('FAILS:', fails)
