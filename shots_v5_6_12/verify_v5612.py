#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.12 — P0 통합 패치 11개 항목 헤드리스 실측 검증 (1280×720 + 900×432)
   실행: python3 shots_v5_6_12/verify_v5612.py   → verify_v5612_report.json + raw/*.png"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_12'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8862
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
STOP = os.environ.get('STOP', ''); SKIP_GEAR = os.environ.get('SKIP_GEAR', '') == '1'; SKIP_GRID = os.environ.get('SKIP_GRID', '') == '1'; NO_SHOT = os.environ.get('NO_SHOT', '') == '1'
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.12', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:420])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []; CUR = ['boot']
def mark(name):
    CUR[0] = name
    print('--- STEP', name, flush=True)

def wait_frames(page, n=1, max_ms=6000):
    f0 = page.evaluate("window.__JIU3D__.state.frames || 0"); t0 = time.time()
    while (time.time() - t0) * 1000 < max_ms:
        page.wait_for_timeout(70)
        f1 = page.evaluate("window.__JIU3D__.state.frames || 0")
        if f1 - f0 >= n: return f1 - f0
    return 0

def enter(page, tag):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5612%s')" % tag)
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    for _ in range(40):
        st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
        if st.get('playing'): break
        page.wait_for_timeout(150)
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); A.debugTimeMul&&A.debugTimeMul(1); return 1;})()")
    page.wait_for_timeout(300)

def rect(page, sel):
    return page.evaluate("""(sel)=>{const el=document.querySelector(sel); if(!el) return null; const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); return {x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),b:+r.bottom.toFixed(1),r:+r.right.toFixed(1),hidden:el.hidden,disp:cs.display,vis:cs.visibility,op:cs.opacity,fs:cs.fontSize};}""", sel)

def overlap(a, b):
    if not a or not b: return 0
    x = max(0, min(a['r'], b['r']) - max(a['x'], b['x'])); y = max(0, min(a['b'], b['b']) - max(a['y'], b['y']))
    return round(x * y, 1)

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:1500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:2500]) if m.type == 'error' else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, 'a')
    pg.wait_for_timeout(1200)

    mark('tabs')
    # ── ④ 상단 탭 순서·라벨 + 버전 배지 ──
    head = pg.evaluate("""(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, kicker:(document.querySelector('.sheet-kicker')||{}).textContent,
      kickers:Array.from(document.querySelectorAll('.sheet-kicker')).map(x=>x.textContent.trim()),
      tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>({key:b.dataset.map, text:b.innerText.replace(/\\s+/g,' ').trim(), raw:b.textContent.replace(/\\s+/g,' ').trim(), w:+b.getBoundingClientRect().width.toFixed(1), overflow: b.scrollWidth-b.clientWidth})),
      map:A.getMap(), lsKeys:Object.keys(localStorage).sort()};})()""")
    R['data']['head'] = head
    tab_txt = [t['text'] for t in head['tabs']]
    ok('04_tabs_order', tab_txt == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], tab_txt)
    ok('04_tabs_no_overflow', all(t['overflow'] <= 0 for t in head['tabs']), [t['overflow'] for t in head['tabs']])
    ok('00_version_badge', ('v5.6.12' in (head['badge'] or '')) and ('v5.6.12' in (head['title'] or '')) and any('v5.6.12' in k for k in head['kickers']), {k: head[k] for k in ('title', 'badge', 'kickers')})

    mark('grant')
    # 동료 1명 합류 (미니 상태창 세로 1열 검증용 — debugGrant 가 편성에도 자동 합류)
    gr = pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); const g=A.debugGrant({grade:'rare'}); A.waitFrames?0:0; return g;})()")
    R['data']['granted_comp'] = gr
    pg.wait_for_timeout(1200)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(false); return 1;})()")
    pg.wait_for_timeout(300)

    mark('summon')
    # ── ⑤ 소환 결과 중복 버튼 0 (10연차 실주행) ──
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.debugGrantTier('normal', 30); A.openSheet('summon'); return 1;})()")
    pg.wait_for_timeout(600)
    pre = pg.evaluate("(()=>({p1:!!document.getElementById('btnPull1'), p10:!!document.getElementById('btnPull10'), again:!!document.getElementById('btnSummonAgain10'), actions:!!document.querySelector('.summon-actions')}))()")
    R['data']['summon_pre'] = pre
    pg.click('#btnPull10')
    pg.wait_for_timeout(700)
    for _ in range(8):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const c=document.getElementById('summonCine'); return {hidden: c? c.hidden : true, active: !!(A.summonCine&&A.summonCine.active)};})()")
        if st['hidden']: break
        pg.evaluate("window.__JIU3D__.debugSummonSkip && window.__JIU3D__.debugSummonSkip()")
        pg.wait_for_timeout(500)
    pg.wait_for_timeout(500)
    # 소환 시트가 열려 있는지 확인(시네마틱 후 닫혔으면 다시 열기)
    if not pg.evaluate("document.getElementById('sheetModal').classList.contains('open')"):
        pg.evaluate("window.__JIU3D__.openSheet('summon')"); pg.wait_for_timeout(500)
    sm = pg.evaluate("""(()=>{const vis=(sel)=>{const el=document.querySelector(sel); if(!el) return false; const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); return r.width>0 && r.height>0 && cs.display!=='none' && cs.visibility!=='hidden';};
      const topBtns=Array.from(document.querySelectorAll('#sheetBody #btnPull1, #sheetBody #btnPull10')).filter(el=>vis('#'+el.id));
      const footBtns=Array.from(document.querySelectorAll('#sheetFoot button')).filter(b=>{const r=b.getBoundingClientRect(); return r.width>0 && r.height>0;}).map(b=>({id:b.id, act:b.dataset.act||null, txt:b.textContent.replace(/\\s+/g,' ').trim()}));
      return {cards:document.querySelectorAll('#pullResult .card').length, actions: !!document.querySelector('.summon-actions'), topBtns: topBtns.length, footBtns: footBtns, again: vis('#btnSummonAgain10'), clear: vis('#btnSummonClear'), totalSummonBtns: topBtns.filter(b=>/소환/.test(b.textContent)).length + footBtns.filter(b=>/소환/.test(b.txt)).length, footTxt: footBtns.map(b=>b.txt)};})()""")
    R['data']['summon_result'] = sm
    ok('05_summon_result_single_button', sm['cards'] == 10 and sm['topBtns'] == 0 and sm['actions'] is False and sm['again'] is True and sm['totalSummonBtns'] == 1, sm)
    pg.screenshot(path=f'{RAW}/v5612_summon_1280.png')
    pg.click('#btnSummonClear')
    pg.wait_for_timeout(500)
    cl = pg.evaluate("(()=>({p1:!!document.querySelector('#sheetBody #btnPull1'), p10:!!document.querySelector('#sheetBody #btnPull10'), again:!!document.getElementById('btnSummonAgain10'), actions:!!document.querySelector('.summon-actions'), cards:document.querySelectorAll('#pullResult .card').length}))()")
    ok('05_summon_clear_restores_top', cl['p1'] and cl['p10'] and not cl['again'] and cl['actions'] and cl['cards'] == 0, cl)
    pg.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()")
    pg.wait_for_timeout(300)

    mark('safezone')
    # ── ① 안전구역: 리더 시작 위치 · 스폰 슬롯 0 · 실시간 몹 0 ──
    sz0 = pg.evaluate("window.__JIU3D__.safeZoneInfo()")
    R['data']['safeZoneInfo'] = {k: sz0[k] for k in ('map', 'leader', 'ejects')}
    R['data']['safeZoneZones'] = {k: [{'id': z['id'], 'name': z['name'], 'pts': z['pts']} for z in v] for k, v in sz0['zones'].items()}
    ok('01_leader_starts_in_town_safezone', sz0['leader'] and sz0['leader']['zone'] == 'taecho_town', sz0['leader'])
    # 스포너 슬롯 준비 대기
    aud = None
    for _ in range(50):
        aud = pg.evaluate("window.__JIU3D__.spawnSlotAudit()")
        if aud and aud['total'] > 0: break
        pg.wait_for_timeout(300)
    R['data']['slotAudit_island'] = aud
    ok('01_safe_zone_slots_zero', aud and aud['total'] > 0 and aud['inSafe'] == 0, aud and {k: aud[k] for k in ('total', 'inSafe', 'byZone')})
    # 스포너 켜고 9초 관찰 — 몹이 하나라도 마을 안에 있으면 FAIL
    pg.evaluate("window.__JIU3D__.debugNoSpawn(false)")
    pg.wait_for_timeout(500)
    hp0 = pg.evaluate("(()=>{const A=window.__JIU3D__; const z=A.zInfo(); return z.hpPct!=null? z.hpPct : null;})()")
    safe_seen = []; n_enemies_seen = 0; max_e = 0; inj = []
    for i in range(24):
        pg.wait_for_timeout(400)
        es = pg.evaluate("window.__JIU3D__.safeZoneEnemies()")
        n_enemies_seen += len(es); max_e = max(max_e, len(es))
        for e in es:
            if e['safe']: inj.append(e)
            if e['target']: inj.append({'targetOnEnemy': e})
    R['data']['island_spawn_watch'] = {'samples': 24, 'sumEnemies': n_enemies_seen, 'maxAlive': max_e, 'violations': inj[:5]}
    ok('01_island_no_monster_inside_town', len(inj) == 0, {'maxAlive': max_e, 'sumEnemies': n_enemies_seen, 'violations': inj[:5]})
    # ① 침입 하드 차단 — 마을 북쪽(경계 안)에서 리더 대기, 다리 위 몹이 추격 시도 → 경계 밖 유지 + ejects>0
    pg.evaluate("""(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.closeSheet&&A.closeSheet(); const p=A.safeZoneProbe(0.48,0.72); A.v53TeleportUV(0.48,0.72); return p;})()""")
    pg.wait_for_timeout(700)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(false)")
    probe_sp = pg.evaluate("window.__JIU3D__.safeZoneProbe(0.4688, 0.640)")
    pg.evaluate("window.__JIU3D__.debugSpawn('goblin', %s, %s)" % (probe_sp['x'], probe_sp['z']))
    pg.wait_for_timeout(1500)
    before_eject = pg.evaluate("window.__JIU3D__.safeZoneInfo().ejects || 0")
    pg.evaluate("window.__JIU3D__.debugMoveEnemyUV(0.48, 0.80)")   # 마을 한복판으로 강제 주입
    pg.wait_for_timeout(900)
    after_eject = pg.evaluate("window.__JIU3D__.safeZoneInfo().ejects || 0")
    es2 = pg.evaluate("window.__JIU3D__.safeZoneEnemies()")
    ok('01_intrusion_hard_block', after_eject > before_eject and all((e['safe'] is None) for e in es2), {'before': before_eject, 'after': after_eject, 'enemies': es2})
    # ① 평화 — AUTO 켜도 마을 안 정지(타겟/공격 0), 피해 0
    pg.evaluate("window.__JIU3D__.debugNoSpawn(true)")
    pg.wait_for_timeout(400)
    pos0 = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
    pg.evaluate("window.__JIU3D__.setAuto(true)")
    pg.wait_for_timeout(1800)
    pos1 = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
    pg.evaluate("window.__JIU3D__.setAuto(false)")
    moved = abs(pos1['x'] - pos0['x']) + abs(pos1['z'] - pos0['z'])
    ok('01_town_peace_auto_stop', moved < 0.05, {'before': pos0, 'after': pos1, 'moved': round(moved, 3)})

    mark('mp_codex_core')
    # ── ⑧ MP 레벨 배율 lm ──
    mp = pg.evaluate("(()=>{const A=window.__JIU3D__; return {lv1:A.debugMpCheck('karina',1), lv26:A.debugMpCheck('karina',26), lv30:A.debugMpCheck('karina',30)};})()")
    R['data']['mp'] = mp
    lm_ok = mp['lv26'] and mp['lv26']['mpMax'] > 150 and mp['lv26']['mpMax'] > mp['lv1']['mpMax'] * 3
    ok('08_mp_level_scale_lm', lm_ok, {'lv1': mp['lv1'], 'lv26': mp['lv26']})

    # ── ⑩ 도감 정수 4단계 + 하드코어 드랍률 (코어 단위검증) ──
    cx = pg.evaluate("""(()=>{const A=window.__JIU3D__; const CS=window.Jiu3dCodexSynth; const st=CS.codex.state()||{}; const list=CS.codex.tokenList();
      const byGrade={}; list.forEach(t=>{ if(!byGrade[t.grade]) byGrade[t.grade]=t; });
      const rates={}; Object.keys(byGrade).forEach(g=>{ const t=byGrade[g]; const d=A.debugCodexDropRate(t.monsterId); rates[g]={id:t.monsterId, dropPct:d.dropPct, n:d.milestones.map(m=>m.n), bonus0:d.milestones[0].bonus, roll014:CS.codex.rollTokenDrop(t.monsterId,0.0).dropped}; });
      return {grades:Object.keys(byGrade), rates:rates, milestones:CS.codex.TOKEN_MILESTONES, msBonus:CS.codex.TOKEN_MILESTONE_BONUS};})()""")
    R['data']['codex_rates'] = cx
    exp = {'common': 1.5, 'variant': 1.0, 'elite': 0.8, 'midboss': 5.0, 'boss': 15.0}
    rate_ok = all(abs((cx['rates'].get(g) or {}).get('dropPct', -1) - v) < 1e-6 for g, v in exp.items()) and cx['milestones'] == [1, 5, 10, 50] and all((cx['rates'][g]['n'] == [1, 5, 10, 50]) for g in cx['rates'])
    ok('10_codex_hardcore_rates_and_4milestones', rate_ok, {g: cx['rates'][g] for g in cx['rates']})
    # 경계 판정: 일반(1.5%) roll 0.014 vs 0.016
    edge = pg.evaluate("""(()=>{const CS=window.Jiu3dCodexSynth; const list=CS.codex.tokenList(); const c=list.find(t=>t.grade==='common'); const b=list.find(t=>t.grade==='boss');
      return {common:{in:CS.codex.rollTokenDrop(c.monsterId,0.0149).dropped, out:CS.codex.rollTokenDrop(c.monsterId,0.0151).dropped}, boss:{in:CS.codex.rollTokenDrop(b.monsterId,0.149).dropped, out:CS.codex.rollTokenDrop(b.monsterId,0.151).dropped}};})()""")
    ok('10_codex_drop_boundary', edge['common']['in'] and not edge['common']['out'] and edge['boss']['in'] and not edge['boss']['out'], edge)
    # 마일스톤 등록→수령 실전 (total 0 몬스터 선택)
    ms_test = pg.evaluate("""(()=>{const A=window.__JIU3D__; const CS=window.Jiu3dCodexSynth; const st=CS.codex.state()||{}; const list=CS.codex.tokenList();
      const t=list.find(x=>((st.tokens&&st.tokens[x.monsterId]&&st.tokens[x.monsterId].total)||0)===0); if(!t) return {error:'no_zero_monster'};
      const id=t.monsterId; const out={id:id, grade:t.grade, name:t.tokenName, steps:[]};
      const b0=Object.assign({},A.state.save?A.state.save.codexBonus:{}); 
      const stats=()=>{ const sb=(A.state.save&&A.state.save.codexBonus)||{}; return Object.assign({},sb); };
      out.before=stats();
      let r=A.debugCodexRegister(id,1); out.reg1={total:r.total, reached:r.reachedCount, ms:r.milestones.map(m=>[m.n,m.reached,m.claimed])};
      let c=A.debugCodexClaimTier(id,0); out.claim1={ok:c.ok, step:c.step, milestone:c.milestone, bonus:c.bonus, sb:stats()};
      let cDup=A.debugCodexClaimTier(id,0); out.claimDup={ok:cDup.ok, error:cDup.error};
      r=A.debugCodexRegister(id,4); out.reg5={total:r.total, reached:r.reachedCount};
      c=A.debugCodexClaimTier(id,1); out.claim5={ok:c.ok, step:c.step, milestone:c.milestone, bonus:c.bonus, sb:stats()};
      r=A.debugCodexRegister(id,5); out.reg10={total:r.total, reached:r.reachedCount};
      c=A.debugCodexClaimTier(id,2); out.claim10={ok:c.ok, step:c.step, milestone:c.milestone, bonus:c.bonus, sb:stats()};
      r=A.debugCodexRegister(id,40); out.reg50={total:r.total, reached:r.reachedCount, complete:r.complete};
      c=A.debugCodexClaimTier(id,3); out.claim50={ok:c.ok, step:c.step, milestone:c.milestone, bonus:c.bonus, sb:stats(), allClaimed:c.allClaimed};
      c=A.debugCodexClaimTier(id); out.claimAfterAll={ok:c.ok, error:c.error};
      out.state=A.debugCodexState(id); out.summary=(()=>{const s=CS.codex.tokenSummary(); return {completed:s.completed, claimed:s.claimed, claimable:s.claimable, bonusTotal:s.bonusTotal};})();
      return out;})()""")
    R['data']['codex_milestone_test'] = ms_test
    if ms_test.get('error'):
        ok('10_codex_milestone_flow', False, ms_test)
    else:
        sb = ms_test['claim50']['sb']
        flow_ok = (ms_test['reg1']['reached'] == 1 and ms_test['claim1']['ok'] and ms_test['claim1']['step'] == 0 and ms_test['claim1']['milestone'] == 1
                   and (not ms_test['claimDup']['ok']) and ms_test['claimDup']['error'] == 'ALREADY_CLAIMED'
                   and ms_test['reg5']['total'] == 5 and ms_test['claim5']['milestone'] == 5 and ms_test['claim5']['ok']
                   and ms_test['reg10']['total'] == 10 and ms_test['claim10']['milestone'] == 10 and ms_test['claim10']['ok']
                   and ms_test['reg50']['total'] == 50 and ms_test['reg50']['complete'] and ms_test['claim50']['milestone'] == 50 and ms_test['claim50']['ok'] and ms_test['claim50']['allClaimed']
                   and (not ms_test['claimAfterAll']['ok']) and ms_test['state']['claimedTiers'] and all(ms_test['state']['claimedTiers'].get(str(i)) for i in range(4)))
        ok('10_codex_milestone_flow', flow_ok, {'id': ms_test['id'], 'grade': ms_test['grade'], 'sb': sb, 'claim50': ms_test['claim50']['bonus'], 'dup': ms_test['claimDup']})
    # 기존 세이브 호환: v5.6.11 형식(claimed:true, n 10/10, total 10) sanitize
    compat = pg.evaluate("""(()=>{const CS=window.Jiu3dCodexSynth; const raw={v:1, codex:{kills:{slime:12}, cleared:{}, tokens:{slime:{n:10,total:10}}, claimed:{slime:true}}};
      const dec=CS.deserialize(raw); const ct=dec.codex.claimedTiers||{}; const t=(dec.codex.tokens||{}).slime||{};
      return {tokens:t, claimed:dec.codex.claimed, claimedTiers:ct, keys:Object.keys(dec.codex)};})()""")
    R['data']['codex_compat'] = compat
    ok('10_codex_legacy_save_compat', compat['tokens'].get('total') == 10 and compat['claimed'].get('slime') is True and isinstance(compat['keys'], list), compat)
    # 새 localStorage 키 0
    keys2 = pg.evaluate("Object.keys(localStorage).sort()")
    allowed_ls = {'jiu3d_v5_save', 'jiu3d_v5_codex_synth', 'jiu3d_v5_command'}
    new_keys = [k for k in keys2 if k not in allowed_ls]
    ok('10_no_new_localStorage_key', len(new_keys) == 0, {'keys': keys2})

    mark('alive')
    # ── ⑨ alive UV 왜곡 0 + 바람 오버레이 파티클 ──
    pg.evaluate("""(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.48,0.78);})()""")
    pg.wait_for_timeout(1800)
    pg.evaluate("document.documentElement.dataset.skipgrid = '%s'" % ("1" if SKIP_GRID else "0"))
    al = pg.evaluate("""(()=>{const A=window.__JIU3D__; const ai=A.aliveInfo(); const src=A.debugAliveSrc();
      const g=[]; const us=[0.09,0.35,0.61,0.87], vs=[0.09,0.35,0.61,0.87]; for (const v of vs) for (const u of us) g.push([u,v]);   /* 16점(32 readPixels) — swiftshader GPU stall 방지 · 물 5 / 육지 11 비율 */
      const p1=A.aliveProbe(g, 0.40), p2=A.aliveProbe(g, 0.95);
      let nAlpha0=0, nWater=0, maxDiff=0, alphaStable=true, zeroStable=true;
      for(let i=0;i<g.length;i++){ const a=p1[i], b2=p2[i]; if(a[3]===0 && b2[3]===0){ nAlpha0++; } else { nWater++; if(a[3]!==b2[3]) alphaStable=false; const d=Math.abs(a[0]-b2[0])+Math.abs(a[1]-b2[1])+Math.abs(a[2]-b2[2]); if(d>maxDiff) maxDiff=d; } }
      return {ai:ai, src:src, wind:A.windProbe(), probe:{grid:g.length, alpha0:nAlpha0, water:nWater, alphaStable:alphaStable, maxWaterRgbDelta:maxDiff, sample:p1.slice(0,6), sample2:p2.slice(0,6)}};})()""")
    R['data']['alive'] = al
    ok('09_alive_uv_warp_zero', al['src']['hasDwx'] is False and al['src']['discardLand'] and al['ai'].get('uvWarp') == 0 and al['ai'].get('shaderNoWarp') is True, {'src': al['src'], 'uvWarp': al['ai'].get('uvWarp'), 'mode': al['ai'].get('shaderMode')})
    ok('09_alive_land_pixels_untouched', al['probe']['alpha0'] >= 8 and al['probe']['water'] >= 2 and al['probe']['alphaStable'], {k: al['probe'][k] for k in ('grid', 'alpha0', 'water', 'alphaStable', 'maxWaterRgbDelta')})
    ok('09_wind_overlay_particles', al['ai'].get('wind', {}).get('streaks') == 9 and al['ai'].get('wind', {}).get('motes') == 26 and al['ai'].get('wind', {}).get('leaves') == 36 and (al['wind'] or {}).get('nonEmpty', 0) > 30, {'wind': al['ai'].get('wind'), 'probe': al['wind']})
    pg.screenshot(path=f'{RAW}/v5612_island_1280.png')

    mark('ministat')
    # ── ⑦ 미니 상태창 (좌상단 + 동료 세로 1열 + 스탯 아이콘 + EXP + 탭 장비창) ──
    pg.wait_for_timeout(500)
    ms = pg.evaluate("""(()=>{const A=window.__JIU3D__; const r=(el)=>{ if(!el) return null; const b=el.getBoundingClientRect(); const cs=getComputedStyle(el); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),b:+b.bottom.toFixed(1),r:+b.right.toFixed(1),disp:cs.display,hidden:el.hidden}; };
      const L=document.getElementById('miniStatus'), C=document.getElementById('miniStatusComp'), hud=document.querySelector('.hud-chip');
      const st=L? Array.from(L.querySelectorAll('.ms-statline .st')).map(s=>({txt:s.textContent.trim(), icon:(()=>{const ic=s.querySelector('.jiu-si'); if(!ic) return null; const b=ic.getBoundingClientRect(); return {w:+b.width.toFixed(1),h:+b.height.toFixed(1)};})(), num:(()=>{const b2=s.querySelector('b'); if(!b2) return null; const cs2=getComputedStyle(b2); return {txt:b2.textContent, fs:cs2.fontSize, fw:cs2.fontWeight};})()})) : [];
      const expTrack=L? L.querySelector('.ms-track.exp'): null; const expVal=expTrack? expTrack.querySelector('.ms-val'):null; const exp=expVal? {txt:expVal.textContent, fs:getComputedStyle(expVal).fontSize, h:+expVal.getBoundingClientRect().height.toFixed(1), trackH:+expTrack.getBoundingClientRect().height.toFixed(1), valTop:+expVal.getBoundingClientRect().top.toFixed(1), valBottom:+expVal.getBoundingClientRect().bottom.toFixed(1), trTop:+expTrack.getBoundingClientRect().top.toFixed(1), trBottom:+expTrack.getBoundingClientRect().bottom.toFixed(1), scrollH:expVal.scrollHeight, clientH:expVal.clientHeight}: null;
      return {leader:r(L), comp:r(C), hud:r(hud), stats:st, statText:L?L.querySelector('.ms-statline').textContent.trim():'', exp:exp, partyUnits:(A.ghostInfo()||{}).partyUnits, vw:innerWidth, vh:innerHeight};})()""")
    R['data']['ministat_1280'] = ms
    leader = ms['leader']; comp = ms['comp']; hudr = ms['hud']
    ok('07_leader_mini_topleft_under_badge', leader and leader['x'] <= 14 and leader['y'] >= (hudr['b'] if hudr else 20) and leader['y'] <= 44, {'leader': leader, 'hud': hudr})
    if comp and not comp['hidden'] and comp['disp'] != 'none':
        ok('07_comp_mini_vertical_below_leader', abs(comp['x'] - leader['x']) <= 1.5 and abs(comp['y'] - (leader['b'] + 4)) <= 2.5, {'leader': leader, 'comp': comp})
    else:
        ok('07_comp_mini_vertical_below_leader', False, {'leader': leader, 'comp': comp, 'note': 'companion mini not visible'})
    korean = [s for s in ms['stats'] if any('\uac00' <= ch <= '\ud7a3' for ch in s['txt'])]
    icons_ok = len(ms['stats']) == 4 and all(s['icon'] and s['icon']['w'] >= 15.5 for s in ms['stats']) and all(float(s['num']['fs'].replace('px', '')) >= 11.5 for s in ms['stats'])
    ok('07_stat_icons_only_enlarged', len(korean) == 0 and icons_ok, [(s['txt'], s['icon'], s['num']) for s in ms['stats']])
    ex = ms['exp']
    exp_ok = ex and ex['txt'].endswith('%') and ex['trackH'] >= 12 and ex['valTop'] >= ex['trTop'] - 0.6 and ex['valBottom'] <= ex['trBottom'] + 0.6 and float(ex['fs'].replace('px', '')) <= ex['trackH'] - 2
    ok('07_exp_text_not_clipped', bool(exp_ok), ex)
    # 토스트 위치·겹침 0 (⑥)
    pg.evaluate("window.__JIU3D__.toast && window.__JIU3D__.toast('테스트 알림 — 바람이 분다', 'teal')")
    pg.wait_for_timeout(250)
    bn = rect(pg, '#banner'); bn['show'] = pg.evaluate("document.getElementById('banner').classList.contains('show')")
    R['data']['banner_1280'] = bn
    ov = {'mini': overlap(bn, leader), 'comp': overlap(bn, comp), 'hud': overlap(bn, hudr)}
    dock = rect(pg, '.dock'); ov['dock'] = overlap(bn, dock)
    cx_center = abs((bn['x'] + bn['w'] / 2) - 640) if bn else 999
    ok('06_toast_top_center_no_overlap', bn and bn['show'] and cx_center <= 2 and bn['y'] <= 110 and ov['mini'] == 0 and ov['comp'] == 0, {'banner': bn, 'overlap': ov, 'centerDx': round(cx_center, 1)})
    pg.wait_for_timeout(1800)
    # 미니 상태창 탭 → 장비창 (리더)
    if not SKIP_GEAR:
        pg.click('#miniStatus .ms-name', position={'x': 10, 'y': 6})
        pg.wait_for_timeout(450)
        gw1 = pg.evaluate("(()=>{const A=window.__JIU3D__; const gw=document.getElementById('gearWheel'); return {open: gw && !gw.hidden, wearer:A.state.bagWearer, wheelOn: document.body.classList.contains('wheel-on')};})()")
        R['data']['gear_tap_leader'] = gw1
        ok('07_tap_mini_opens_gear_leader', gw1['open'] is True and gw1['wearer'] == 'karina', gw1)
        pg.click('#gwClose'); pg.wait_for_timeout(350)
        if comp and not comp['hidden'] and comp['disp'] != 'none':
            pg.click('#miniStatusComp .ms-name', position={'x': 10, 'y': 6})
            pg.wait_for_timeout(450)
            gw2 = pg.evaluate("(()=>{const A=window.__JIU3D__; const gw=document.getElementById('gearWheel'); return {open: gw && !gw.hidden, wearer:A.state.bagWearer, wheelOn: document.body.classList.contains('wheel-on')};})()")
            R['data']['gear_tap_comp'] = gw2
            ok('07_tap_comp_mini_opens_gear', gw2['open'] is True and gw2['wearer'] not in (None, '', 'karina'), gw2)
            pg.click('#gwClose'); pg.wait_for_timeout(300)


    # ═══ 세션 2 (새 페이지) — 경로 주행 + 지하묘지 ═══
    try: ctx.close()
    except Exception: pass
    try: b.close()
    except Exception: pass
    b = p.chromium.launch(headless=True, args=GL)   # 청크마다 브라우저 재시작 — swiftshader GPU 프로세스 ~85~95초 누적 후 컨텍스트 손실(원본 v5.6.11 에서도 동일) 회피
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:1500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:2500]) if m.type == 'error' else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, 'c')
    pg.wait_for_timeout(700)
    mark('path')
    # ── ② 우물 위 → 북쪽 다리 → 대교 초원: BFS 연결 + 실제 캐릭터 주행 ──
    pg.evaluate("""(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.setAuto(false); A.closeSheet&&A.closeSheet();})()""")
    pg.wait_for_timeout(400)
    bfs = pg.evaluate("""(()=>{const A=window.__JIU3D__; const out={}; out.wellToBridge=A.navConnectProbe(0.47,0.756,0.47,0.640); out.wellToMeadow=A.navConnectProbe(0.47,0.756,0.4688,0.50); out.wellToPlaza=A.navConnectProbe(0.47,0.756,0.47,0.66);
      out.wellProbe=A.safeZoneProbe(0.47,0.756); out.corridor=[]; for (let u=0.40; u<=0.54; u+=0.005) { out.corridor.push([+u.toFixed(3), A.safeZoneProbe(u,0.740).mask]); }
      out.start=A.v53TeleportUV(0.47,0.756); out.dest=A.debugManualWalkUV(0.4688,0.50); return out;})()""")
    R['data']['path_bfs'] = bfs
    ok('02_bfs_well_to_meadow', bfs['wellToMeadow'] and bfs['wellToMeadow'].get('ok') is True, bfs['wellToMeadow'])
    ok('02_well_point_walkable', bfs['wellProbe']['mask'] == 1, bfs['wellProbe'])
    open_u = [u for u, m in bfs['corridor'] if m == 1 and 0.42 < u < 0.54]
    ok('02_corridor_wide', len(open_u) >= 8 and min(open_u) < 0.45 and max(open_u) > 0.49, {'open_u_min': min(open_u), 'open_u_max': max(open_u), 'n': len(open_u)})
    trail = []; arrived = False; t0 = time.time()
    while time.time() - t0 < 48:
        pg.wait_for_timeout(350)
        luv = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
        trail.append([luv['u'], luv['v']])
        if luv['v'] is not None and luv['v'] <= 0.515:
            arrived = True; break
    R['data']['drive_trail'] = trail[::3] + trail[-2:]
    ok('02_actual_drive_well_to_meadow', arrived, {'seconds': round(time.time() - t0, 1), 'final': trail[-1], 'samples': len(trail)})
    pg.evaluate("window.__JIU3D__.setAuto(false)")

    mark('catacomb')
    # ── ⑪ ② 잿빛 지하묘지 시작 catacomb3 + 레벨 반전 ──
    cat = pg.evaluate("window.__JIU3D__.debugCatacombInfo()")
    R['data']['catacomb_info'] = cat
    zmap = {z['id']: z for z in cat['zones']}
    ok('11_catacomb_level_flip', zmap['catacomb3']['lvMin'] == 14 and zmap['catacomb3']['lvMax'] == 18 and zmap['catacomb2']['lvMin'] == 19 and zmap['catacomb2']['lvMax'] == 23 and zmap['catacomb1']['lvMin'] == 24 and zmap['catacomb1']['lvMax'] == 34 and zmap['catacomb3']['row'] == 2, {k: [zmap[k]['lvMin'], zmap[k]['lvMax']] for k in ('catacomb3', 'catacomb2', 'catacomb1')})
    ok('11_catacomb_first_spawn_catacomb3', cat['firstSpawnId'] == 'catacomb3' and abs(cat['entranceUV'][0] - 0.50) < 0.01 and abs(cat['entranceUV'][1] - 0.845) < 0.01, {'entranceUV': cat['entranceUV'], 'spawn': cat['spawn']})
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn&&A.debugNoSpawn(true); A.switchMap('catacomb'); return 1;})()")
    for _ in range(80):
        pg.wait_for_timeout(500)
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const l=A.getMap(); const mi=A.mapInfo? A.mapInfo():{}; return {map:l, overlay:!!mi.overlayOpen};})()")
        if st['map'] == 'catacomb' and not st['overlay']: break
    pg.wait_for_timeout(1800)
    catuv = pg.evaluate("(()=>{const A=window.__JIU3D__; const l=A.debugLeaderUV(); const z=A.state.zoneDef||null; return {l:l, zone: z? {id:z.id, lvMin:z.lvMin, lvMax:z.lvMax, idx:z.idx, name:z.name}:null};})()")
    R['data']['catacomb_entry'] = catuv
    ok('11_catacomb_entry_is_catacomb3_gate', catuv['l']['map'] == 'catacomb' and catuv['zone'] and catuv['zone']['id'] == 'catacomb3' and abs((catuv['l']['v'] or 0) - 0.845) < 0.05, catuv)
    pg.screenshot(path=f'{RAW}/v5612_catacomb_1280.png')


    # ═══ 세션 3 (새 페이지) — 도감 UI · 잔상 · 백은 · 900×432 ═══
    try: ctx.close()
    except Exception: pass
    try: b.close()
    except Exception: pass
    b = p.chromium.launch(headless=True, args=GL)   # 청크마다 브라우저 재시작 — swiftshader GPU 프로세스 ~85~95초 누적 후 컨텍스트 손실(원본 v5.6.11 에서도 동일) 회피
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:1500]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:2500]) if m.type == 'error' else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, 'd')
    pg.wait_for_timeout(700)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugGrant({grade:'rare'}); A.setAuto(false); return 1;})()")
    pg.wait_for_timeout(900)
    mark('codex_ui')
    # ── ⑩ 도감 UI 렌더 (4단계 행 1/5/10/50 · 달성/수령/보상 버튼) ──
    seed = pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugCodexRegister('slime', 50); A.debugCodexClaimTier('slime', 0); A.debugCodexClaimTier('slime', 1); const st=A.debugCodexState('slime'); A.openSheet('codex'); return {rec:st.rec, tiers:st.claimedTiers, sb:st.saveBonus};})()")
    R['data']['codex_ui_seed'] = seed
    pg.wait_for_timeout(800)
    card = pg.evaluate("""(id)=>{const A=window.__JIU3D__; const ok=A.debugCodexSelect(id); return {ok};}""", 'slime')
    pg.wait_for_timeout(700)
    dui = pg.evaluate("""(()=>{const A=window.__JIU3D__;
      const rows=Array.from(document.querySelectorAll('.cdx-ms-row')).map(r=>({n:r.dataset.cdxMsN, cls:r.className, txt:r.textContent.replace(/\\s+/g,' ').trim().slice(0,120), btn:!!r.querySelector('[data-cdx-act="claim"]'), tier:(r.querySelector('[data-cdx-act="claim"]')||{dataset:{}}).dataset.cdxTier || null}));
      const actBtns=Array.from(document.querySelectorAll('.cdx-act-btns button')).map(b=>b.textContent.replace(/\\s+/g,' ').trim());
      const cardMini=Array.from(document.querySelectorAll('.cdx-ms-mini')).length;
      const cards=document.querySelectorAll('.cdx-card').length;
      return {rows:rows, actBtns:actBtns, cards:cards, cardMini:cardMini, sheetOpen: document.getElementById('sheetModal').classList.contains('open')};})()""")
    R['data']['codex_ui'] = {'select': card, 'detail': dui}
    rn = [r['n'] for r in dui['rows']]
    disc_cards = pg.evaluate("document.querySelectorAll('.cdx-card:not(.cdx-is-undisc)').length")
    rows_ok = (rn == ['1', '5', '10', '50'] and 'cdx-ms-done' in dui['rows'][0]['cls'] and 'cdx-ms-done' in dui['rows'][1]['cls']
               and 'cdx-ms-ready' in dui['rows'][2]['cls'] and dui['rows'][2]['btn'] and dui['rows'][2]['tier'] == '2'
               and 'cdx-ms-ready' in dui['rows'][3]['cls'] and dui['rows'][3]['btn'] and dui['rows'][3]['tier'] == '3'
               and any('보상 받기 (10개 단계)' in b for b in dui['actBtns']))
    ok('10_codex_ui_4steps', rows_ok and dui['cards'] > 10 and dui['cardMini'] >= max(1, disc_cards), {'rows': [(r['n'], r['cls'].replace('cdx-ms-row ', ''), r['btn']) for r in dui['rows']], 'cards': dui['cards'], 'discCards': disc_cards, 'cardMini': dui['cardMini'], 'actBtns': dui['actBtns']})
    pg.screenshot(path=f'{RAW}/v5612_codex_1280.png')
    # UI [보상 받기] 실클릭 → 10개 단계 수령 & 다음 단계(50) 버튼 갱신
    pg.click('.cdx-act-btns .cdx-btn-claim')
    pg.wait_for_timeout(700)
    after_click = pg.evaluate("""(()=>{const A=window.__JIU3D__; const st=A.debugCodexState('slime');
      const rows=Array.from(document.querySelectorAll('.cdx-ms-row')).map(r=>({n:r.dataset.cdxMsN, cls:r.className.replace('cdx-ms-row ',''), btn:!!r.querySelector('[data-cdx-act="claim"]')}));
      const actBtns=Array.from(document.querySelectorAll('.cdx-act-btns button')).map(b=>b.textContent.replace(/\\s+/g,' ').trim());
      return {tiers:st.claimedTiers, sb:st.saveBonus, rows:rows, actBtns:actBtns};})()""")
    R['data']['codex_ui_after_claim'] = after_click
    ok('10_codex_ui_claim_click', bool(after_click['tiers']) and after_click['tiers'].get('2') is True and after_click['rows'][2]['cls'] == 'cdx-ms-done' and after_click['rows'][3]['cls'] == 'cdx-ms-ready' and after_click['rows'][3]['btn'] and any('50개 단계' in b for b in after_click['actBtns']), {'tiers': after_click['tiers'], 'rows': after_click['rows'], 'actBtns': after_click['actBtns'], 'sb': after_click['sb']})
    pg.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()")
    pg.wait_for_timeout(300)

    mark('ghost')
    # ── ③ 잔상(고스트) 즉시 제거 ──
    pg.evaluate("""(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.4688, 0.520);})()""")
    pg.wait_for_timeout(900)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); return 1;})()")
    pg.wait_for_timeout(300)
    g0 = pg.evaluate("window.__JIU3D__.ghostInfo()")
    d = pg.evaluate("""(()=>{const A=window.__JIU3D__; const z=A.zInfo(); const lx=A.state.save? 0:0; const l=A.debugLeaderUV(); const sp=A.safeZoneProbe(0.4688,0.52); const out=[];
      for (const o of [[1.3,0],[1.7,0.6]]) { const e=A.debugDummy(sp.x+o[0], sp.z+o[1], 999999); if(e) out.push(e); }
      return {spawned: out, leader:l};})()""")
    pg.wait_for_timeout(250)
    pg.evaluate("window.__JIU3D__.debugKillAll()")
    pg.wait_for_timeout(120)
    g1 = pg.evaluate("window.__JIU3D__.ghostInfo()")
    die_max = 0.0; g2 = g1; tg = time.time(); removed_at = None
    while time.time() - tg < 16:
        pg.wait_for_timeout(150)
        g2 = pg.evaluate("window.__JIU3D__.ghostInfo()")
        for x in g2['dying']: die_max = max(die_max, x['dieT'])
        if len(g2['dying']) == 0 and g2['enemies'] == 0: removed_at = round(time.time() - tg, 2); break
    R['data']['ghost'] = {'before': g0, 'justKilled': g1, 'after': g2, 'dieMaxObserved': die_max, 'removedAfterRealSec': removed_at, 'spawned': d['spawned']}
    ok('03_ghost_xray_plate_off_at_kill', g1['xrayOnDead'] == 0 and g1['orphanPlates'] == 0 and len(g1['dying']) >= 1, {'dying': g1['dying'], 'xrayOnDead': g1['xrayOnDead'], 'orphanPlates': g1['orphanPlates']})
    ok('03_ghost_zero_after_anim', g2['enemies'] == 0 and len(g2['dying']) == 0 and g2['xrayOnDead'] == 0 and g2['orphanPlates'] == 0 and g2['enemiesRemoved'] > g0['enemiesRemoved'] and 0.85 <= die_max <= 1.12, {'after': {k: g2[k] for k in ('enemies', 'dying', 'xrayOnDead', 'orphanPlates', 'enemiesRemoved')}, 'dieMax': die_max, 'removedAfterRealSec': removed_at})
    # 맵 이동 클린업
    pg.evaluate("window.__JIU3D__.switchMap('highway')")
    pg.wait_for_timeout(2500)
    g3 = pg.evaluate("window.__JIU3D__.ghostInfo()")
    pg.evaluate("window.__JIU3D__.switchMap('island')")
    pg.wait_for_timeout(2500)
    g4 = pg.evaluate("window.__JIU3D__.ghostInfo()")
    R['data']['ghost_zone'] = {'highway': g3, 'island': g4}
    ok('03_ghost_zone_change_clean', g3['zoneCleanups'] > g2['zoneCleanups'] and g4['zoneCleanups'] > g3['zoneCleanups'] and g3['xrayOnDead'] == 0 and g4['xrayOnDead'] == 0 and g3['orphanPlates'] == 0 and g4['orphanPlates'] == 0, {'zoneCleanups': [g2['zoneCleanups'], g3['zoneCleanups'], g4['zoneCleanups']], 'highwayEnemies': g3['enemies'], 'islandEnemies': g4['enemies'], 'shadowTemp': [g3['shadowTemp'], g4['shadowTemp']]})
    # 편성 해제 클린업
    pid = pg.evaluate("(()=>{const A=window.__JIU3D__; const p=A.debugPartyIds(); return p;})()")
    g5 = pg.evaluate("(()=>{const A=window.__JIU3D__; const before=A.ghostInfo().partyCleanups; const ids=A.debugPartyIds(); if(ids.length){ A.debugSetParty([]); } return {before:before, after:A.ghostInfo().partyCleanups, party:A.debugPartyIds(), info:A.ghostInfo()};})()")
    R['data']['ghost_party'] = {'partyIdsBefore': pid, 'after': {'cleanups': g5['after'] - g5['before'], 'party': g5['party'], 'xrayOnDead': g5['info']['xrayOnDead'], 'orphanPlates': g5['info']['orphanPlates']}}
    ok('03_ghost_party_release_clean', g5['after'] > g5['before'] and g5['info']['xrayOnDead'] == 0 and g5['info']['orphanPlates'] == 0, R['data']['ghost_party'])

    mark('silver')
    # ── ① ③ 백은 마을 안전구역 ──
    pg.evaluate("(()=>{const A=window.__JIU3D__; const zi=document.querySelectorAll('#miniStatus'); A.debugNoSpawn&&A.debugNoSpawn(true); A.switchMap('silver_citadel'); return 1;})()")
    for _ in range(90):
        pg.wait_for_timeout(500)
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const mi=A.mapInfo? A.mapInfo():{}; return {map:A.getMap(), overlay:!!mi.overlayOpen};})()")
        if st['map'] == 'silver_citadel' and not st['overlay']: break
    pg.wait_for_timeout(900)
    pg.evaluate("window.__JIU3D__.debugNoSpawn && window.__JIU3D__.debugNoSpawn(false)")
    sil = {'aud': None}
    for _ in range(40):
        aud2 = pg.evaluate("window.__JIU3D__.spawnSlotAudit()")
        if aud2 and aud2['total'] > 0: sil['aud'] = aud2; break
        pg.wait_for_timeout(300)
    sil['zones'] = pg.evaluate("(()=>{const A=window.__JIU3D__; return {atSquare:A.safeZoneAtUV(0.30,0.45), atMarket:A.safeZoneAtUV(0.40,0.42), atOutside:A.safeZoneAtUV(0.3125,0.9101), atSouthRoad:A.safeZoneAtUV(0.33,0.74), leader:A.safeZoneInfo().leader};})()")
    pg.wait_for_timeout(2500)
    sil['enemies'] = pg.evaluate("window.__JIU3D__.safeZoneEnemies()")
    R['data']['silver_safezone'] = sil
    ok('01_silver_town_safezone', sil['zones']['atSquare'] == 'silver_town' and sil['zones']['atMarket'] == 'silver_town' and sil['zones']['atOutside'] is None and sil['zones']['leader']['zone'] is None and sil['aud'] and sil['aud']['total'] > 0 and sil['aud']['inSafe'] == 0 and all(e['safe'] is None for e in sil['enemies']), {'zones': sil['zones'], 'aud': (sil['aud'] or {}).get('inSafe'), 'total': (sil['aud'] or {}).get('total'), 'byZone': (sil['aud'] or {}).get('byZone'), 'enemies': sil['enemies'][:4]})
    pg.screenshot(path=f'{RAW}/v5612_silver_1280.png')

    mark('900')
    # ── ⑥ 900×432 레이아웃 재검 (미니 상태창·토스트·탭) ──
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn&&A.debugNoSpawn(true); A.switchMap('island'); return 1;})()")
    for _ in range(80):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'island': break
    pg.wait_for_timeout(1500)
    pg.evaluate("(()=>{const A=window.__JIU3D__; if (A.debugPartyIds().length === 0) A.debugGrant({grade:'rare'}); return A.debugPartyIds();})()")
    pg.wait_for_timeout(1200)
    pg.set_viewport_size({'width': 900, 'height': 432})
    pg.wait_for_timeout(900)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.48,0.78); A.debugNoSpawn(true); A.setAuto(false); A.toast&&A.toast('나룻배 출항 — 테스트', 'teal'); return 1;})()")
    pg.wait_for_timeout(350)
    sm2 = pg.evaluate("""(()=>{const r=(el)=>{ if(!el) return null; const b=el.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),b:+b.bottom.toFixed(1),r:+b.right.toFixed(1),hidden:el.hidden,disp:getComputedStyle(el).display}; };
      const L=document.getElementById('miniStatus'), C=document.getElementById('miniStatusComp'), B=document.getElementById('banner'), H=document.querySelector('.hud-chip');
      const ic=L? L.querySelector('.ms-statline .jiu-si'):null; const ex=L? L.querySelector('.ms-track.exp'):null; const ev=ex? ex.querySelector('.ms-val'):null;
      return {leader:r(L), comp:r(C), banner:r(B), hud:r(H), icon: ic? {w:+ic.getBoundingClientRect().width.toFixed(1),h:+ic.getBoundingClientRect().height.toFixed(1)}:null,
        exp: ev? {txt:ev.textContent, fs:getComputedStyle(ev).fontSize, trackH:+ex.getBoundingClientRect().height.toFixed(1), valTop:+ev.getBoundingClientRect().top.toFixed(1), valBottom:+ev.getBoundingClientRect().bottom.toFixed(1), trTop:+ex.getBoundingClientRect().top.toFixed(1), trBottom:+ex.getBoundingClientRect().bottom.toFixed(1)}:null,
        statTxt: L? L.querySelector('.ms-statline').textContent.trim():'', tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>({t:b.innerText.replace(/\\s+/g,' ').trim(), ov:b.scrollWidth-b.clientWidth}))};})()""")
    R['data']['ministat_900'] = sm2
    l9, c9, b9, h9 = sm2['leader'], sm2['comp'], sm2['banner'], sm2['hud']
    o9 = {'mini': overlap(b9, l9), 'comp': overlap(b9, c9), 'hud': overlap(b9, h9)}
    ok('07_900x432_layout', l9 and l9['x'] <= 10 and l9['y'] >= h9['b'] and c9 and (c9['hidden'] or c9['disp'] == 'none' or abs(c9['x'] - l9['x']) <= 1.5 and abs(c9['y'] - (l9['b'] + 4)) <= 2.5) and sm2['icon'] and sm2['icon']['w'] >= 11.5 and sm2['exp'] and sm2['exp']['valTop'] >= sm2['exp']['trTop'] - 0.6 and sm2['exp']['valBottom'] <= sm2['exp']['trBottom'] + 0.6 and b9['y'] <= 56 and o9['mini'] == 0 and o9['comp'] == 0 and all(t['ov'] <= 0 for t in sm2['tabs']), {'leader': l9, 'comp': c9, 'banner': b9, 'hud': h9, 'icon': sm2['icon'], 'exp': sm2['exp'], 'overlap': o9, 'tabs': sm2['tabs']})
    pg.screenshot(path=f'{RAW}/v5612_island_900x432.png')

    # ── 최종 오류·404 ──
    R['data']['errors'] = errs[:20]; R['data']['bad_responses'] = bad[:20]
    ok('00_no_page_errors', len(errs) == 0, errs[:6])
    ok('00_no_404', len(bad) == 0, bad[:6])
    b.close()

fails = [k for k, v in R['checks'].items() if not v['ok']]
R['summary'] = {'total': len(R['checks']), 'pass': len(R['checks']) - len(fails), 'fail': len(fails), 'failed': fails}
json.dump(R, open(f'{OUT}/verify_v5612_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== SUMMARY', json.dumps(R['summary'], ensure_ascii=False), '===')
sys.exit(1 if fails else 0)
