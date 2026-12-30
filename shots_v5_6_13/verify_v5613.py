#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.13 — 통합 패치 헤드리스 실측 검증 (1280×720 + 900×432 · 4 세션 분할 · 세션당 25~40초)
   실행: python3 shots_v5_6_13/verify_v5613.py → verify_v5613_report.json + raw/*.png"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_13'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
PORT = 8864
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
R = {'checks': {}, 'data': {}, 'meta': {'version': 'v5.6.13', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': 'local'}}

def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:400])), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

errs = []; bad = []; CUR = ['boot']
def mark(name):
    CUR[0] = name; print('--- STEP', name, flush=True)

def session(p, w=1280, h=720, tag='s'):
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    pg.on('pageerror', lambda e: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'PAGEERR:' + str(e)[:600]))
    pg.on('console', lambda m: errs.append(('t=%.1f [%s] ' % (time.time() - T0, CUR[0])) + 'console:' + m.text[:500]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    enter(pg, tag)
    return b, ctx, pg

def enter(page, tag):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('v5613%s')" % tag)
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
    page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    page.wait_for_timeout(300)

def rect(page, sel):
    return page.evaluate("""(sel)=>{const el=document.querySelector(sel); if(!el) return null; const r=el.getBoundingClientRect(); const cs=getComputedStyle(el); return {x:+r.x.toFixed(1),y:+r.y.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1),b:+r.bottom.toFixed(1),r:+r.right.toFixed(1),hidden:el.hidden,disp:cs.display,txt:(el.textContent||'').trim().slice(0,40)};}""", sel)

def overlap(a, b):
    if not a or not b: return 0
    x = max(0, min(a['r'], b['r']) - max(a['x'], b['x'])); y = max(0, min(a['b'], b['b']) - max(a['y'], b['y']))
    return round(x * y, 1)

with sync_playwright() as p:
    # ══════════════════ SESSION 1 (1280×720) — 버전·모듈·관계망220·스토리 도감 UI·하드코어 토글·스탯 필 바 ══════════════════
    b, ctx, pg = session(p, 1280, 720, 'a')
    pg.wait_for_timeout(800)

    mark('version_modules')
    head = pg.evaluate("""(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent,
      kickers:Array.from(document.querySelectorAll('.sheet-kicker')).map(x=>x.textContent.trim()),
      hasPack: typeof window.JIU_DIALOGUE_V1 !== 'undefined', hasCodex: typeof window.Jiu3dStoryCodex !== 'undefined', hasLiving: typeof window.Jiu3dLivingDecisions !== 'undefined',
      scripts: Array.from(document.querySelectorAll('script[src*="assets/"]')).map(s=>s.getAttribute('src')).filter(s=>/5613|dialogue_pack|story_codex|living_decisions/.test(s)),
      tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim())};})()""")
    R['data']['head'] = head
    ok('00_version_badge_5613', ('v5.6.13' in (head['badge'] or '')) and ('v5.6.13' in (head['title'] or '')) and any('v5.6.13' in k for k in head['kickers']) and not any('5.6.12' in k for k in head['kickers']) and '5.6.12' not in (head['title'] or ''), {k: head[k] for k in ('title', 'badge', 'kickers')})
    ok('00_tabs_intact', head['tabs'] == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], head['tabs'])
    sc = head['scripts']
    ok('00_modules_loaded_with_cache_bust', head['hasPack'] and head['hasCodex'] and head['hasLiving'] and any('jiu3d_dialogue_pack_v1_200.js?v=5613' in s for s in sc) and any('jiu3d_story_codex.js?v=5613' in s for s in sc) and any('jiu3d_living_decisions.js?v=5613' in s for s in sc), sc)

    info = pg.evaluate("window.__JIU3D__.v5613.info()")
    R['data']['info'] = info
    ok('01_v5613_boot_ready', info['ready'] and info['hasCodex'] and info['hasLiving'] and info['hasPack'] and not info['bootErr'], {k: info[k] for k in ('ready', 'bootErr', 'hasPack', 'hasCodex', 'hasLiving')})
    ok('01_dialogue_pack_200', info['packLines'] == 200 and info['rumorLines'] == 100, {'packLines': info['packLines'], 'rumorLines': info['rumorLines']})
    ok('01_relations_220', (info['rel'] or {}).get('total') == 220 and info['npcSlots'] == 20 and info['rel']['npc']['npcAdded'] == 20, {'total': (info['rel'] or {}).get('total'), 'npc': info['rel']['npc'] if info['rel'] else None, 'byGrade': (info['rel'] or {}).get('byGrade')})
    ok('01_highway_plan_52_aggro3_atk58', (info['highwayPlan'] or {}).get('total') == 52 and info['maxAggro'] == 3 and abs(info.get('atkScale', 0) - 0.58) < 1e-9, {'plan': info['highwayPlan'], 'maxAggro': info['maxAggro'], 'atkScale': info.get('atkScale')})
    relchk = pg.evaluate("""(()=>{const R=window.Jiu3dRelGrades; const a=R.get('백은의 열쇠'); const b=R.get('단골 손님'); const c=R.get('천 번의 담금질');
      return {kinds:R.allKinds().length, total:R.summary().total, hidden:R.summary().hidden, a:a?{hidden:a.hidden,grade:a.grade,mods:a.mods}:null, b:b?{hidden:b.hidden,grade:b.grade}:null, c:c?{mods:c.mods}:null};})()""")
    R['data']['relchk'] = relchk
    ok('01_relations_220_kinds_detail', relchk['kinds'] == 220 and relchk['total'] == 220 and relchk['a'] and relchk['a']['hidden'] and relchk['a']['mods'].get('atkAdd') == 1 and relchk['a']['mods'].get('defAdd') == 1, relchk)

    mark('story_codex_ui')
    pg.evaluate("window.__JIU3D__.openSheet('story')"); pg.wait_for_timeout(700)
    st_ui = pg.evaluate("""(()=>{const b=document.getElementById('sheetBody'); const t=b?b.innerText:''; const f=document.getElementById('sheetFoot');
      return {open:document.getElementById('sheetModal').classList.contains('open'), hasTitle:t.includes('이야기 수첩'), hasRepeat:t.includes('100개마다 최대 HP +1'),
        ladder:[1000,5000,10000,50000].map(n=>t.includes(n.toLocaleString('en-US'))), hasAC:t.includes('AC -1'), hasAtk:t.includes('공격력 +1'),
        footer:f?f.innerText.replace(/\\s+/g,' ').trim():'', len:t.length};})()""")
    R['data']['story_ui'] = st_ui
    ok('05_story_codex_ui_open', st_ui['open'] and st_ui['hasTitle'] and st_ui['hasRepeat'] and all(st_ui['ladder']) and st_ui['hasAC'] and st_ui['hasAtk'], st_ui)
    ok('05_relations_footer_220', '관계망 220종' in st_ui['footer'], st_ui['footer'])
    pg.screenshot(path=f'{RAW}/v5613_story_1280.png')
    pg.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(300)

    mark('settings_hardcore')
    pg.evaluate("window.__JIU3D__.openSheet('settings')"); pg.wait_for_timeout(600)
    hc0 = pg.evaluate("""(()=>{const row=document.getElementById('v5613HardcoreRow'); const btn=row?row.querySelector('[data-act="v5613-hardcore"]'):null;
      return {row:!!row, txt:row?row.innerText.replace(/\\s+/g,' ').trim():'', btn:btn?btn.textContent.trim():null, on:window.__JIU3D__.v5613.hardcoreOn()};})()""")
    pg.click('#v5613HardcoreRow [data-act="v5613-hardcore"]'); pg.wait_for_timeout(500)
    hc1 = pg.evaluate("""(()=>({on:window.__JIU3D__.v5613.hardcoreOn(), btn:(document.querySelector('#v5613HardcoreRow [data-act="v5613-hardcore"]')||{}).textContent, row:(document.getElementById('v5613HardcoreRow')||{}).innerText.replace(/\\s+/g,' ').trim()}))()""")
    pg.click('#v5613HardcoreRow [data-act="v5613-hardcore"]'); pg.wait_for_timeout(500)
    hc2 = pg.evaluate("(()=>{const row=document.getElementById('v5613HardcoreRow'); return {on:window.__JIU3D__.v5613.hardcoreOn(), btn:(row.querySelector('[data-act=\"v5613-hardcore\"]')||{}).textContent, txt:row.innerText.replace(/\\s+/g,' ').trim()};})()")
    R['data']['hardcore'] = {'off': hc0, 'on': hc1, 'off2': hc2}
    ok('06_hardcore_default_off_toggle', hc0['row'] and hc0['on'] is False and 'OFF (안전' in hc0['txt'] and hc1['on'] is True and hc1['btn'].strip() == 'ON' and hc2['on'] is False and hc2['btn'].strip() == 'OFF', R['data']['hardcore'])
    pg.screenshot(path=f'{RAW}/v5613_settings_1280.png')
    pg.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(300)

    mark('ministat_pill')
    # 마을 밖으로 이동 + 몹 1마리 소환 → 스킬 쿨타임 배지(.ms-skt) 실표시
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.4688, 0.520); return 1;})()")
    pg.wait_for_timeout(700)
    sp = pg.evaluate("(()=>{const A=window.__JIU3D__; const l=A.debugLeaderUV(); return l;})()")
    pg.evaluate("""(()=>{const A=window.__JIU3D__; const l=A.v53TeleportUV(0.4688, 0.520); A.debugSpawn('goblin', %s + 1.1, %s); return 1;})()""" % (sp['x'], sp['z']))
    pg.wait_for_timeout(400)
    forc = pg.evaluate("(()=>{const A=window.__JIU3D__; return A.debugForceSkill && A.debugForceSkill('karina');})()")
    pg.wait_for_timeout(250)
    ms = pg.evaluate("""(()=>{const L=document.getElementById('miniStatus'); const sl=L?L.querySelector('.ms-statline'):null; const skt=L?L.querySelector('.ms-skills .ms-skt'):null; const sk=L?L.querySelector('.ms-skills'):null;
      const cs=sl?getComputedStyle(sl):null; const r=(el)=>{if(!el) return null; const b=el.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),b:+b.bottom.toFixed(1),r:+b.right.toFixed(1)};};
      return {stat:r(sl), skt:r(skt), sktTxt:skt?skt.textContent:null, sk:r(sk), bg:cs?cs.backgroundColor:null, bgImg:cs?cs.backgroundImage.slice(0,80):null, radius:cs?cs.borderRadius:null, border:cs?cs.borderTopWidth:null,
        stats:Array.from(L.querySelectorAll('.ms-statline .st')).map(s=>s.textContent.trim())};})()""")
    R['data']['ministat_1280'] = ms
    ov_sk = overlap(ms['skt'], ms['stat']) if ms['skt'] else None
    gap = (ms['stat']['y'] - ms['skt']['b']) if (ms['skt'] and ms['stat']) else None
    bg_dark = bool(ms['bg'] and ('rgba(9, 13, 15' in ms['bg'] or 'rgba(5, 8, 10' in ms['bg'])) or (ms['bgImg'] and 'gradient' in ms['bgImg'])
    ok('07_ministat_pill_backdrop', bool(bg_dark) and ms['radius'] and float(ms['radius'].replace('px', '')) >= 10 and len(ms['stats']) == 4 and not any(any('\uac00' <= ch <= '\ud7a3' for ch in s) for s in ms['stats']), {'bg': ms['bg'], 'bgImg': ms['bgImg'], 'radius': ms['radius'], 'stats': ms['stats']})
    ok('07_cooldown_badge_no_overlap_1280', ms['skt'] is not None and ov_sk == 0 and gap is not None and gap >= 2, {'skt': ms['skt'], 'stat': ms['stat'], 'overlap': ov_sk, 'gapPx': gap, 'forced': forc})
    pg.screenshot(path=f'{RAW}/v5613_ministat_1280.png')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(200)
    try: ctx.close()
    except Exception: pass
    try: b.close()
    except Exception: pass

    # ══════════════════ SESSION 2 (1280×720) — 10초 리더 판단 · 보스 직접 확인 · 영구 사망 허락 UI ══════════════════
    b, ctx, pg = session(p, 1280, 720, 'b')
    pg.wait_for_timeout(600)
    mark('decision_ui')
    d1 = pg.evaluate("(()=>{const A=window.__JIU3D__; return A.v5613.openDecision({ title:'다음 길', text:'숲 너머에서 무리의 흔적이 보인다.' }); })()")
    pg.wait_for_timeout(300)
    m1 = pg.evaluate("window.__JIU3D__.v5613.modalInfo()")
    pg.wait_for_timeout(1300)
    m1b = pg.evaluate("window.__JIU3D__.v5613.modalInfo()")
    R['data']['decision_open'] = {'d': d1, 'm1': m1, 'm1b': m1b}
    t1 = float(m1['timer'].replace('s', '')) if m1['timer'].endswith('s') else -1
    t1b = float(m1b['timer'].replace('s', '')) if m1b['timer'].endswith('s') else -1
    ok('08_decision_modal_10s_countdown', m1['open'] and m1['kick'] == '10초 리더 판단' and len(m1['options']) == 3 and [o['key'] for o in m1['options']] == ['advance', 'hunt', 'return'] and 0 < t1b < t1 <= 10.0 and t1 - t1b >= 0.8, {'t1': t1, 't1b': t1b, 'opts': [o['key'] for o in m1['options']], 'title': m1['title']})
    pg.screenshot(path=f'{RAW}/v5613_decision_1280.png')
    pg.click('#ldOpts [data-ld-opt="advance"]'); pg.wait_for_timeout(400)
    m2 = pg.evaluate("window.__JIU3D__.v5613.modalInfo()")
    res2 = pg.evaluate("(()=>{const A=window.__JIU3D__; const d=A.v5613.lastResult(); return d;})()")
    R['data']['decision_master_answer'] = {'modal': m2, 'res': res2}
    ok('08_master_answer_within_10s', m2['open'] and '마스터님 선택' in m2['res'] and res2 and res2.get('decidedBy') == 'master' and res2.get('optionKey') == 'advance' and 0 <= res2.get('elapsed', 99999) <= 10000, {'res': m2['res'][:200], 'decidedBy': res2.get('decidedBy') if res2 else None, 'elapsed': res2.get('elapsed') if res2 else None})
    pg.evaluate("window.__JIU3D__.v5613.closeModal()"); pg.wait_for_timeout(200)

    mark('decision_timeout')
    pg.evaluate("(()=>{const A=window.__JIU3D__; return A.v5613.openDecision({ title:'기다려 보자', text:'안개가 걷히길 기다린다.' });})()")
    tm0 = time.time(); decided = None
    while time.time() - tm0 < 13.0:
        pg.wait_for_timeout(400)
        mm = pg.evaluate("window.__JIU3D__.v5613.modalInfo()")
        if '리더 자율 판단' in mm['res'] or '마스터님 선택' in mm['res']:
            decided = mm; break
    lr = pg.evaluate("(()=>{const A=window.__JIU3D__; const id=A.v5613.lastDecision().id; const d=window.Jiu3dLivingDecisions.getDecision(id); return d?{id:d.id,status:d.status,result:d.result}:null;})()")
    R['data']['decision_timeout'] = {'modal': decided, 'res': lr, 'sec': round(time.time() - tm0, 1)}
    dd = (lr or {}).get('result') or {}
    ok('08_timeout_leader_autonomy', decided is not None and '리더 자율 판단' in (decided or {}).get('res', '') and lr and lr.get('status') == 'decided' and dd.get('decidedBy') == 'leader' and dd.get('elapsed', 0) >= 10000, {'sec': round(time.time() - tm0, 1), 'status': (lr or {}).get('status'), 'decidedBy': dd.get('decidedBy'), 'elapsed': dd.get('elapsed'), 'res': (decided or {}).get('res', '')[:160]})
    pg.evaluate("window.__JIU3D__.v5613.closeModal()"); pg.wait_for_timeout(200)

    mark('boss_gate')
    bg1 = pg.evaluate("(()=>{const A=window.__JIU3D__; const r=A.v5613.bossGate('boss_island'); const m=A.v5613.modalInfo(); const d=A.v5613.lastDecision(); return {r:r, m:m, d:d, map:A.getMap()};})()")
    R['data']['boss_gate_open'] = bg1
    ok('09_boss_direct_confirm_modal', bg1['r'] is True and bg1['m']['open'] and bg1['m']['kick'] == '보스전 직접 확인' and [o['key'] for o in bg1['m']['options']] == ['enter', 'wait'] and bg1['d']['isBoss'] and bg1['d']['directConfirmRequired'], {'kick': bg1['m']['kick'], 'opts': [o['key'] for o in bg1['m']['options']], 'd': bg1['d']})
    pg.screenshot(path=f'{RAW}/v5613_boss_confirm_1280.png')
    tb0 = time.time(); bg2 = None
    while time.time() - tb0 < 13.0:
        pg.wait_for_timeout(400)
        mm = pg.evaluate("window.__JIU3D__.v5613.modalInfo()")
        if mm['timer'] == '확인 대기' or '확인 대기' in mm['timer'] or '자동 입장하지 않습니다' in mm['note'] and mm['timer'] != '' and mm['timer'].endswith('대기'):
            bg2 = mm; break
    st_b = pg.evaluate("(()=>{const A=window.__JIU3D__; const d=A.v5613.lastDecision(); const L=window.Jiu3dLivingDecisions; const dd=L.getDecision(d.id); return {status:dd.status, map:A.getMap(), timer:(document.getElementById('ldTimer')||{}).textContent};})()")
    R['data']['boss_gate_await'] = {'modal': bg2, 'status': st_b, 'sec': round(time.time() - tb0, 1)}
    ok('09_boss_timeout_awaits_master_no_autoenter', bg2 is not None and st_b['status'] == 'awaiting_boss_confirm' and st_b['map'] == 'island' and st_b['timer'] == '확인 대기', {'status': st_b, 'sec': round(time.time() - tb0, 1)})
    pg.click('#ldOpts [data-ld-opt="wait"]'); pg.wait_for_timeout(400)
    bg3 = pg.evaluate("(()=>{const A=window.__JIU3D__; const r=A.v5613.lastResult(); return {res:r, map:A.getMap(), modal:A.v5613.modalInfo()};})()")
    ok('09_boss_late_answer_accepted', bg3['res'] and bg3['res'].get('decidedBy') == 'boss_master_late' and bg3['res'].get('optionKey') == 'wait' and bg3['map'] == 'island', {'decidedBy': (bg3['res'] or {}).get('decidedBy'), 'opt': (bg3['res'] or {}).get('optionKey'), 'map': bg3['map']})
    pg.evaluate("window.__JIU3D__.v5613.closeModal()"); pg.wait_for_timeout(200)

    mark('death_permission')
    # 안전 모드 · 치명상 확률 강제(roll 0.9999 >= 0.999) → 영구 사망 허락 대기 UI 자동 표시
    dp = pg.evaluate("(()=>{const A=window.__JIU3D__; const out=A.v5613.resolveDuel({ rng: () => 0.9999 }); return {outcome: out && out.outcome, pendingPermission: out && out.pendingPermission, permissionId: out && out.permissionId, permanentDeath: out && out.permanentDeath};})()")
    pg.wait_for_timeout(500)
    pm = pg.evaluate("window.__JIU3D__.v5613.modalInfo()")
    R['data']['death_perm'] = {'duel': dp, 'modal': pm}
    ok('10_fatal_safe_mode_waits_permission_ui', dp['outcome'] == 'fatal' and dp['permanentDeath'] is False and dp['permissionId'] and pm['open'] and pm['kick'] == '영구 사망 확인' and [o['key'] for o in pm['options']] == ['permit', 'intervene'], {'duel': dp, 'kick': pm['kick'], 'opts': [o['key'] for o in pm['options']]})
    pg.screenshot(path=f'{RAW}/v5613_permission_1280.png')
    pg.click('#ldOpts [data-ld-opt="intervene"]'); pg.wait_for_timeout(400)
    pm2 = pg.evaluate("(()=>{const A=window.__JIU3D__; return {modal:A.v5613.modalInfo(), perms:A.v5613.listPermissions({type:'death_permission'}).map(p=>({id:p.id,status:p.status,outcome:p.outcome?{intervened:p.outcome.intervened,permanentDeath:p.outcome.permanentDeath}:null}))};})()")
    R['data']['death_perm_answer'] = pm2
    ok('10_permission_intervene_no_death', pm2['perms'] and pm2['perms'][-1]['status'] == 'intervened' and pm2['perms'][-1]['outcome']['intervened'] is True and pm2['perms'][-1]['outcome']['permanentDeath'] is False and pm2['modal']['open'] and len(pm2['modal']['options']) == 0, pm2['perms'][-1] if pm2['perms'] else None)
    pg.evaluate("window.__JIU3D__.v5613.closeModal()")
    try: ctx.close()
    except Exception: pass
    try: b.close()
    except Exception: pass

    # ══════════════════ SESSION 3 (1280×720) — 관문길 밀도·separation·어그로 캡 · 사망 → 마을 귀환 ══════════════════
    b, ctx, pg = session(p, 1280, 720, 'c')
    pg.wait_for_timeout(600)
    mark('highway_density')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.setAuto(false); return 1;})()")
    pg.evaluate("window.__JIU3D__.switchMap('highway')")
    for _ in range(60):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'highway': break
    pg.wait_for_timeout(1200)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(false)")
    aud = None
    for _ in range(40):
        pg.wait_for_timeout(400)
        aud = pg.evaluate("window.__JIU3D__.spawnSlotAudit()")
        if aud and aud['total'] > 0: break
    R['data']['highway_audit'] = aud
    ok('02_highway_slots_50_65', aud and 50 <= aud['total'] <= 65 and aud['inSafe'] == 0 and aud['byZone'].get('hw_west', 0) <= 14 and aud['byZone'].get('hw_bridge', 0) <= 10, {'total': aud['total'] if aud else None, 'inSafe': aud['inSafe'] if aud else None, 'byZone': aud['byZone'] if aud else None})
    # 8.5초 대기 (SwiftShader ~3.5fps · dt 0.05 캡 → timeMul 8 로 게임시간 가속) → 생존 마릿수 · 겹침 · 어그로 캡 샘플링
    pg.evaluate("window.__JIU3D__.debugTimeMul && window.__JIU3D__.debugTimeMul(8)")
    alive_hist = []; max_on = 0; sep_min = 9.0; sep_under = 0; sep_moves = 0; aggro_seen = []
    t_w = time.time(); map_broke = False
    while time.time() - t_w < 14.0:
        pg.wait_for_timeout(400)
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugHpAll && A.debugHpAll(1); return {map:A.getMap(), n:A.safeZoneEnemies().length, ag:A.v5613.aggroInfo(), sp:A.v5613.sepInfo()};})()")
        if st['map'] != 'highway': map_broke = True; break
        alive_hist.append(st['n']); max_on = max(max_on, st['ag']['maxOnOne']); sep_moves = st['sp']['moves']; aggro_seen.append(st['ag']['maxOnOne'])
        if time.time() - t_w > 8.0:   # separation 이 자리잡은 뒤부터 측정
            sep_min = min(sep_min, st['sp']['minPairDist']); sep_under += st['sp']['under025']
    pg.evaluate("window.__JIU3D__.debugTimeMul && window.__JIU3D__.debugTimeMul(1)")
    pg.wait_for_timeout(600)
    fin = pg.evaluate("(()=>{const A=window.__JIU3D__; return {map:A.getMap(), n:A.safeZoneEnemies().length, ag:A.v5613.aggroInfo(), sp:A.v5613.sepInfo(), frames:A.state.frames};})()")
    R['data']['highway_watch'] = {'alive': alive_hist, 'final': fin, 'maxOnOne': max_on, 'sepMinAfter': sep_min, 'sepUnderSum': sep_under, 'sepMoves': sep_moves, 'mapBroke': map_broke}
    ok('02_highway_alive_50_65', (not map_broke) and 50 <= fin['n'] <= 65, {'final': fin['n'], 'hist': alive_hist, 'map': fin['map']})
    ok('03_enemy_separation_active', fin['sp']['moves'] > 0 and fin['sp']['minPairDist'] >= 0.18 and sep_min >= 0.18 and fin['sp']['under025'] <= 3 and fin['sp']['under046'] < fin['n'], {'sep': fin['sp'], 'sepMinAfter4s': sep_min, 'underSum': sep_under, 'moves': fin['sp']['moves']})
    ok('03_aggro_cap_max3_highway', max_on <= 3 and fin['ag']['maxOnOne'] <= 3 and fin['ag']['cap'] == 3, {'aggroSamples': aggro_seen, 'final': fin['ag'], 'maxOnOne': max_on})
    pg.screenshot(path=f'{RAW}/v5613_highway_1280.png')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); return 1;})()")

    mark('town_return')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.18, 0.60); return 1;})()")
    pg.wait_for_timeout(600)
    before = pg.evaluate("(()=>{const A=window.__JIU3D__; return A.v5613.leader();})()")
    pg.evaluate("window.__JIU3D__.debugDownLeader()")
    for _ in range(40):
        pg.wait_for_timeout(300)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'island': break
    pg.wait_for_timeout(900)
    tr1 = pg.evaluate("(()=>{const A=window.__JIU3D__; return {leader:A.v5613.leader(), tr:A.v5613.townReturn(), hpTxt:(document.getElementById('msHpN')||{}).textContent, lastPlace:A.state.lastTownReturnPlace||null};})()")
    R['data']['town_return_hw_west'] = {'before': before, 'after': tr1}
    L1 = tr1['leader']
    ok('04_death_hw_west_to_taecho_town', L1['map'] == 'island' and L1['safe'] == 'taecho_town' and L1['alive'] is True and L1['hp'] == L1['hpMax'], {'leader': L1, 'town': tr1['tr']['last'].get('town') if tr1['tr']['last'] else None, 'from': tr1['tr']['last'].get('from') if tr1['tr']['last'] else None})
    ok('04_town_return_toast_and_hp_sync', tr1['tr']['toast'] == '가장 가까운 마을로 귀환했습니다.' and tr1['tr']['reviveToast'] is None and tr1['hpTxt'] and tr1['hpTxt'].split('/')[0].strip() == str(L1['hpMax']), {'toast': tr1['tr']['toast'], 'reviveToast': tr1['tr']['reviveToast'], 'hpTxt': tr1['hpTxt'], 'hpMax': L1['hpMax']})
    pg.screenshot(path=f'{RAW}/v5613_town_return_1280.png')

    # 같은 맵(① 태초의 섬 필드)에서 사망 → ① 태초 마을 즉시 귀환
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.v53TeleportUV(0.4688, 0.520); return 1;})()")
    pg.wait_for_timeout(700)
    pg.evaluate("window.__JIU3D__.debugDownLeader()")
    pg.wait_for_timeout(700)
    tr2 = pg.evaluate("(()=>{const A=window.__JIU3D__; return {leader:A.v5613.leader(), tr:A.v5613.townReturn(), hpTxt:(document.getElementById('msHpN')||{}).textContent};})()")
    R['data']['town_return_island_same_map'] = tr2
    L2 = tr2['leader']
    ok('04_death_island_field_same_map_return', L2['map'] == 'island' and L2['safe'] == 'taecho_town' and L2['hp'] == L2['hpMax'] and tr2['tr']['last'] and tr2['tr']['last'].get('sameMap') is True and abs(L2['uv'][0] - 0.47) < 0.03 and abs(L2['uv'][1] - 0.756) < 0.03, {'leader': L2, 'sameMap': tr2['tr']['last'].get('sameMap') if tr2['tr']['last'] else None})

    # 관문길 동쪽(성채 출구)에서 사망 → ③ 백은 마을
    pg.evaluate("window.__JIU3D__.switchMap('highway')")
    for _ in range(60):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'highway': break
    pg.wait_for_timeout(900)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.878, 0.443); return 1;})()")
    pg.wait_for_timeout(600)
    pg.evaluate("window.__JIU3D__.debugDownLeader()")
    for _ in range(50):
        pg.wait_for_timeout(300)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'silver_citadel': break
    pg.wait_for_timeout(900)
    tr3 = pg.evaluate("(()=>{const A=window.__JIU3D__; return {leader:A.v5613.leader(), tr:A.v5613.townReturn(), hpTxt:(document.getElementById('msHpN')||{}).textContent};})()")
    R['data']['town_return_hw_east'] = tr3
    L3 = tr3['leader']
    ok('04_death_hw_east_to_silver_town', L3['map'] == 'silver_citadel' and L3['safe'] == 'silver_town' and L3['hp'] == L3['hpMax'] and tr3['tr']['last'] and tr3['tr']['last'].get('town') == 'silver_town' and tr3['tr']['toast'] == '가장 가까운 마을로 귀환했습니다.', {'leader': L3, 'town': tr3['tr']['last'].get('town') if tr3['tr']['last'] else None})
    pg.screenshot(path=f'{RAW}/v5613_silver_return_1280.png')
    try: ctx.close()
    except Exception: pass
    try: b.close()
    except Exception: pass

    # ══════════════════ SESSION 4 (900×432) — 폴드8 접은 화면 스탯 필 바 + 배지 간격 · 수첩 100개 보상 ══════════════════
    b, ctx, pg = session(p, 1280, 720, 'd')
    pg.wait_for_timeout(600)
    mark('codex_bonus')
    cb0 = pg.evaluate("(()=>{const A=window.__JIU3D__; const s=A.v5613.codexState(); const l=A.v5613.leader(); return {total:s.total, hpAdd:s.bonus.hpAdd, hpMax:l.hpMax, atkAdd:s.bonus.atkAdd, defAdd:s.bonus.defAdd};})()")
    last = pg.evaluate("(()=>{const A=window.__JIU3D__; return A.v5613.codexSeed(100, 'event');})()")
    pg.wait_for_timeout(600)
    cb1 = pg.evaluate("(()=>{const A=window.__JIU3D__; const s=A.v5613.codexState(); const l=A.v5613.leader(); return {total:s.total, hpAdd:s.bonus.hpAdd, hpMax:l.hpMax, hpToNext:s.bonus.hpToNext, atkAdd:s.bonus.atkAdd, defAdd:s.bonus.defAdd};})()")
    R['data']['codex_bonus'] = {'before': cb0, 'after': cb1, 'lastDiscover': {'added': last.get('added') if last else None, 'delta': last.get('delta') if last else None}}
    ok('11_codex_100_repeat_hp_plus1', cb1['total'] == cb0['total'] + 100 and cb1['hpAdd'] == cb0['hpAdd'] + 1 and cb1['hpMax'] == cb0['hpMax'] + 1, {'before': cb0, 'after': cb1})
    # 스토리 시트에서 발견 내역 · 진행 갱신 확인
    pg.evaluate("window.__JIU3D__.openSheet('story')"); pg.wait_for_timeout(700)
    su2 = pg.evaluate("(()=>{const t=document.getElementById('sheetBody').innerText; return {hasCount:t.includes(String(JSON.parse(localStorage.getItem('jiu3d_v5613_story_codex')||'{}').order?JSON.parse(localStorage.getItem('jiu3d_v5613_story_codex')).order.length:0)+'건 발견'), snippet:t.slice(0,260).replace(/\\s+/g,' ')};})()")
    R['data']['story_ui_after_seed'] = su2
    ok('11_story_ui_progress_after_discover', su2['hasCount'] and '다음 HP +1까지' in su2['snippet'] or su2['hasCount'], su2)
    pg.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()"); pg.wait_for_timeout(300)

    mark('900x432')
    pg.set_viewport_size({'width': 900, 'height': 432}); pg.wait_for_timeout(900)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.4688, 0.520); return 1;})()")
    pg.wait_for_timeout(700)
    lv = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
    pg.evaluate("""(()=>{const A=window.__JIU3D__; A.debugSpawn('goblin', %s + 1.05, %s); return 1;})()""" % (lv['x'], lv['z']))
    pg.wait_for_timeout(350)
    pg.evaluate("(()=>{const A=window.__JIU3D__; return A.debugForceSkill && A.debugForceSkill('karina');})()")
    pg.wait_for_timeout(250)
    ms9 = pg.evaluate("""(()=>{const L=document.getElementById('miniStatus'); const sl=L?L.querySelector('.ms-statline'):null; const skt=L?L.querySelector('.ms-skills .ms-skt'):null;
      const cs=sl?getComputedStyle(sl):null; const r=(el)=>{if(!el) return null; const b=el.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),b:+b.bottom.toFixed(1),r:+b.right.toFixed(1)};};
      const H=document.querySelector('.hud-chip'); const hb=H?H.getBoundingClientRect():null;
      return {stat:r(sl), skt:r(skt), sktTxt:skt?skt.textContent:null, bg:cs?cs.backgroundColor:null, bgImg:cs?cs.backgroundImage.slice(0,90):null, radius:cs?cs.borderRadius:null,
        hud: hb?{b:+hb.bottom.toFixed(1), r:+hb.right.toFixed(1)}:null, leader:r(L), vw:innerWidth, vh:innerHeight, statTxt: sl?sl.textContent.trim():''};})()""")
    R['data']['ministat_900'] = ms9
    ov9 = overlap(ms9['skt'], ms9['stat']) if ms9['skt'] else None
    gap9 = (ms9['stat']['y'] - ms9['skt']['b']) if (ms9['skt'] and ms9['stat']) else None
    bg9 = bool(ms9['bg'] and ('rgba(9, 13, 15' in ms9['bg'] or 'rgba(5, 8, 10' in ms9['bg'])) or (ms9['bgImg'] and 'gradient' in ms9['bgImg'])
    ok('07_900x432_pill_and_gap', ms9['skt'] is not None and ov9 == 0 and gap9 is not None and gap9 >= 2 and bool(bg9) and ms9['leader'] and ms9['leader']['x'] <= 10 and ms9['leader']['y'] >= (ms9['hud']['b'] if ms9['hud'] else 0), {'skt': ms9['skt'], 'stat': ms9['stat'], 'overlap': ov9, 'gapPx': gap9, 'bg': ms9['bg'], 'radius': ms9['radius'], 'leader': ms9['leader']})
    pg.screenshot(path=f'{RAW}/v5613_ministat_900x432.png')
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.debugNoSpawn(true); return 1;})()")
    pg.wait_for_timeout(200)

    mark('regression')
    # v5.6.12 회귀 — 마을 안전구역 스폰 0 · 저장 키
    pg.set_viewport_size({'width': 1280, 'height': 720}); pg.wait_for_timeout(500)
    pg.evaluate("window.__JIU3D__.switchMap('island')")
    for _ in range(60):
        pg.wait_for_timeout(400)
        if pg.evaluate("window.__JIU3D__.getMap()") == 'island': break
    pg.wait_for_timeout(600)
    pg.evaluate("window.__JIU3D__.debugNoSpawn(false)")
    aud0 = None
    for _ in range(30):
        pg.wait_for_timeout(400)
        aud0 = pg.evaluate("window.__JIU3D__.spawnSlotAudit()")
        if aud0 and aud0['total'] > 0: break
    ls = pg.evaluate("Object.keys(localStorage).sort()")
    R['data']['regression'] = {'islandAudit': {'total': aud0['total'] if aud0 else None, 'inSafe': aud0['inSafe'] if aud0 else None}, 'ls': ls}
    ok('12_regression_island_safezone_zero', aud0 and aud0['total'] > 0 and aud0['inSafe'] == 0, {'total': aud0['total'] if aud0 else None, 'inSafe': aud0['inSafe'] if aud0 else None})
    allowed_ls = {'jiu3d_v5_save', 'jiu3d_v5_codex_synth', 'jiu3d_v5_command', 'jiu3d_v5613_story_codex', 'jiu3d_v5613_living'}
    ok('12_localstorage_keys', ('jiu3d_v5_save' in ls) and ('jiu3d_v5_command' in ls) and ('jiu3d_v5613_story_codex' in ls) and ('jiu3d_v5613_living' in ls) and all(k in allowed_ls for k in ls), ls)

    mark('atk_aggro_probe')
    # ── 13 몹 ATK -42% 실측 + 동시 어그로 캡 3 실측 (① 태초의 섬 대교 초원 · 비선공 poison_goblin 8마리) ──
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.setAuto(false); A.v53TeleportUV(0.4688, 0.520); return 1;})()")
    pg.wait_for_timeout(700)
    lv0 = pg.evaluate("window.__JIU3D__.debugLeaderUV()")
    sp8 = pg.evaluate("""(()=>{const A=window.__JIU3D__; const l=A.debugLeaderUV(); const pts=[]; for(let i=0;i<8;i++){ const a=i*Math.PI*2/8; const x=l.x + Math.cos(a)*2.7, z=l.z + Math.sin(a)*2.0; const r=A.debugSpawn('poison_goblin', x, z); pts.push(r?{x:+r.x.toFixed(2), z:+r.z.toFixed(2)}:null); } return pts;})()""")
    R['data']['atk_probe_spawn'] = sp8
    pg.evaluate("window.__JIU3D__.debugTimeMul && window.__JIU3D__.debugTimeMul(4)")
    ag_max = 0; ag_hist = []; esamp = []
    for _ in range(14):
        pg.wait_for_timeout(350)
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugHpAll && A.debugHpAll(1); return {ag:A.v5613.aggroInfo(), es:A.v5613.enemySample(), bal:A.v5613.balance()};})()")
        ag_max = max(ag_max, st['ag']['maxOnOne']); ag_hist.append(st['ag']['maxOnOne'])
        if st['es']: esamp = st['es']
        bal = st['bal']
    pg.evaluate("window.__JIU3D__.debugTimeMul && window.__JIU3D__.debugTimeMul(1)")
    pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.debugNoSpawn(true); return 1;})()")
    pg_enemy = [e for e in esamp if e['variant'] == 'poison_goblin']
    exp_ok = bool(pg_enemy) and all(e['rawAtk'] == 6 and e['atk'] == 3 for e in pg_enemy)
    R['data']['atk_aggro_probe'] = {'balance': bal, 'aggroMax': ag_max, 'aggroHist': ag_hist, 'enemies': esamp[:6], 'expOk': exp_ok}
    ok('13_enemy_atk_minus_42pct', exp_ok and bal['atkScaleByMap']['island'] == 0.58 and bal['atkScaleByMap']['highway'] == 0.58 and bal['atkScaleByMap']['catacomb'] == 0.58 and bal['atkScaleByMap']['silver_citadel'] == 1 and bal['atkScaleByMap']['boss_island'] == 1, {'enemies': esamp[:4], 'bal': bal})
    ok('13_aggro_cap_3_in_field', 2 <= ag_max <= 3 and all(v <= 3 for v in ag_hist) and bal['aggroCap'] == 3, {'aggroMax': ag_max, 'aggroHist': ag_hist, 'cap': bal['aggroCap']})
    pg.screenshot(path=f'{RAW}/v5613_aggro_probe_1280.png')
    try: ctx.close()
    except Exception: pass
    try: b.close()
    except Exception: pass

    R['data']['errors'] = errs[:25]; R['data']['bad_responses'] = bad[:20]
    ok('00_no_page_errors', len(errs) == 0, errs[:8])
    ok('00_no_404', len(bad) == 0, bad[:8])

fails = [k for k, v in R['checks'].items() if not v['ok']]
R['summary'] = {'total': len(R['checks']), 'pass': len(R['checks']) - len(fails), 'fail': len(fails), 'failed': fails}
json.dump(R, open(f'{OUT}/verify_v5613_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n=== SUMMARY', json.dumps(R['summary'], ensure_ascii=False), '===')
sys.exit(1 if fails else 0)
