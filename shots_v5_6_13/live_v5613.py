#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.13 라이브 검증 — HTTP 200 · 배지 3D · v5.6.13 · 대사팩 200/관계망 220/스토리 도감 · 10초 판단/보스 확인 · 마을 귀환 · 스탯 필 바
  · 관문길 52슬롯/캡 3/ATK ×0.58 · error 0 · 404 0 · LIVEPASS"""
import os, json, time, urllib.request, hashlib, re
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
from playwright.sync_api import sync_playwright

URL = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_13'
COMMIT = os.popen(f'cd {ROOT} && git rev-parse --short HEAD').read().strip()
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
rep = {'url': URL, 'commit': COMMIT, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}
t0 = time.time()

def get(u):
    req = urllib.request.Request(u + ('&' if '?' in u else '?') + 'v=' + str(int(time.time())), headers={'Cache-Control': 'no-cache', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()

# 1. HTTP — main/gh-pages 배포 반영 대기
live_ok = False; status = None; html = ''
for i in range(90):
    try:
        status, body = get(URL)
        html = body.decode('utf-8', 'ignore')
        if (status == 200 and '3D · v5.6.13' in html and '《JIU ONLINE》 3D · v5.6.13 · 태초의 섬' in html
                and 'assets/jiu3d_dialogue_pack_v1_200.js?v=5613' in html and 'assets/jiu3d_story_codex.js?v=5613' in html
                and 'assets/jiu3d_living_decisions.js?v=5613' in html and 'v5613TownReturnRespawn' in html and 'v5613BossConfirmGate' in html
                and 'v5613EnemySeparation' in html and 'V5613_ENEMY_ATK_SCALE = 0.58' in html and 'hw_west:   [2, 2, 2, 2, 1, 1, 1, 1]' in html):
            live_ok = True; break
    except Exception as e:
        status = str(e)[:140]
    time.sleep(4)
rep['http'] = {'status': status, 'v5613_in_html': live_ok, 'waitSec': round(time.time() - t0, 1)}
print('http', rep['http'], flush=True)

# 2. 자산 라이브 일치 (핵심 패치 파일 sha == 로컬)
asset_files = {
    'assets/jiu3d_dialogue_pack_v1_200.js?v=5613': 'assets/jiu3d_dialogue_pack_v1_200.js',
    'assets/NPC_RELATIONS_20_SLOTS.json?v=5613': 'assets/NPC_RELATIONS_20_SLOTS.json',
    'assets/jiu3d_story_codex.js?v=5613': 'assets/jiu3d_story_codex.js',
    'assets/jiu3d_living_decisions.js?v=5613': 'assets/jiu3d_living_decisions.js',
    'index.html': 'index.html',
}
ast = {}; assets_ok = True
for k, lp in asset_files.items():
    try:
        st, bb = get(URL + k)
        same = hashlib.sha256(bb).hexdigest() == hashlib.sha256(open(f'{ROOT}/{lp}', 'rb').read()).hexdigest()
        ast[k] = {'status': st, 'bytes': len(bb), 'same_local': same}
        if st != 200 or not same: assets_ok = False
    except Exception as e:
        ast[k] = {'err': str(e)[:120]}; assets_ok = False
rep['assets'] = ast; rep['assets_ok'] = assets_ok
print('assets_ok', assets_ok, ast, flush=True)

checks = {}
def ck(name, cond, detail=None):
    checks[name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else (' | ' + str(detail)[:300])), flush=True)

errs = []; bad = []
if live_ok:
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(120000)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:250]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(URL, wait_until='domcontentloaded', timeout=120000)
        page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        page.evaluate("window.__JIU3D__.enterGame('v5613live')"); page.wait_for_timeout(500)
        if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            page.click('#btnNameStart')
        page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        page.wait_for_timeout(900)
        try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        for _ in range(40):
            st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if st.get('open'): page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); page.wait_for_timeout(250); continue
            if st.get('playing'): break
            page.wait_for_timeout(150)
        page.wait_for_timeout(700)
        page.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugNoSpawn&&A.debugNoSpawn(true); return 1;})()")
        page.wait_for_timeout(400)

        # L01~L05 배지·탭·모듈 상태
        meta = page.evaluate("""(()=>{const A=window.__JIU3D__; const info=A.v5613.info(); const emoji=(document.body.innerText.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{26FF}\\u{2700}-\\u{27BF}\\u{FE0F}]/gu)||[]);
          return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, tabs:Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b=>b.innerText.replace(/\\s+/g,' ').trim()),
            info: info, emojiCount:emoji.length, keys:Object.keys(localStorage).sort()};})()""")
        rep['meta'] = meta
        ck('L01 배지 v5.6.13 — title/badge', 'v5.6.13' in meta['title'] and meta['badge'].strip() == '3D · v5.6.13', {'badge': meta['badge'], 'title': meta['title']})
        ck('L02 상단 탭 ① 태초의 섬 | 1.5 관문길 | ② 잿빛 지하묘지 | ③ 백은 성채', meta['tabs'] == ['① 태초의 섬', '1.5 관문길', '② 잿빛 지하묘지', '③ 백은 성채'], meta['tabs'])
        inf = meta['info']
        ck('L03 대사팩 v1_200(200줄·소문 100) + 스토리 도감 + 10초 리더 판단 로드', inf['ready'] and inf['hasPack'] and inf['hasCodex'] and inf['hasLiving'] and inf['packLines'] == 200 and inf['rumorLines'] == 100 and not inf['bootErr'], {k: inf[k] for k in ('ready', 'packLines', 'rumorLines', 'bootErr')})
        ck('L04 관계망 220종 (NPC 상인 20슬롯 병합 · 히든 118)', (inf['rel'] or {}).get('total') == 220 and inf['npcSlots'] == 20 and inf['rel']['npc']['npcAdded'] == 20, {'total': (inf['rel'] or {}).get('total'), 'npc': inf['rel']['npc']})
        ck('L05 관문길 52슬롯 · 동시 어그로 캡 3 · 몹 ATK ×0.58', inf['highwayPlan']['total'] == 52 and inf['maxAggro'] == 3 and abs(inf['atkScale'] - 0.58) < 1e-9, {'plan': inf['highwayPlan'], 'cap': inf['maxAggro'], 'atkScale': inf['atkScale']})
        ck('L06 이모지 0 (초기 필드 화면)', meta['emojiCount'] == 0, meta['emojiCount'])

        # L07 스토리 도감 UI
        page.evaluate("window.__JIU3D__.openSheet('story')"); page.wait_for_timeout(700)
        st = page.evaluate("""(()=>{const t=document.getElementById('sheetBody').innerText; const f=document.getElementById('sheetFoot').innerText; return {hasTitle:t.includes('이야기 수첩'), hasRepeat:t.includes('100개마다 최대 HP +1'), ladder:[1000,5000,10000,50000].map(n=>t.includes(n.toLocaleString('en-US'))), hasAC:t.includes('AC -1'), hasAtk:t.includes('공격력 +1'), footer:f.includes('관계망 220종')};})()""")
        rep['story'] = st
        ck('L07 스토리 시트 — 이야기 수첩 진행/발견 내역 + 관계망 220종', st['hasTitle'] and st['hasRepeat'] and all(st['ladder']) and st['hasAC'] and st['hasAtk'] and st['footer'], st)
        page.screenshot(path=f'{OUT}/live_v5613_story.png')
        page.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()"); page.wait_for_timeout(300)

        # L08 설정 하드코어 토글 기본 OFF
        page.evaluate("window.__JIU3D__.openSheet('settings')"); page.wait_for_timeout(500)
        hc = page.evaluate("""(()=>{const row=document.getElementById('v5613HardcoreRow'); return {row:!!row, txt:row?row.innerText.replace(/\\s+/g,' ').trim():'', on:window.__JIU3D__.v5613.hardcoreOn()};})()""")
        page.evaluate("window.__JIU3D__.closeSheet && window.__JIU3D__.closeSheet()"); page.wait_for_timeout(200)
        rep['hardcore'] = hc
        ck('L08 설정 — [픽미업 · 하드코어 모드] 기본 OFF (안전)', hc['row'] and hc['on'] is False and 'OFF (안전' in hc['txt'], hc)

        # L09 미니 상태창 스탯 필 바 + 쿨타임 배지 간격
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.v53TeleportUV(0.4688, 0.520); return 1;})()")
        page.wait_for_timeout(700)
        sp = page.evaluate("window.__JIU3D__.debugLeaderUV()")
        page.evaluate("""(()=>{const A=window.__JIU3D__; A.debugSpawn('goblin', %s + 1.1, %s); return 1;})()""" % (sp['x'], sp['z']))
        page.wait_for_timeout(400)
        page.evaluate("(()=>{const A=window.__JIU3D__; return A.debugForceSkill && A.debugForceSkill('karina');})()")
        page.wait_for_timeout(250)
        ms = page.evaluate("""(()=>{const r=(el)=>{if(!el) return null; const b=el.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),b:+b.bottom.toFixed(1),r:+b.right.toFixed(1)};};
          const L=document.getElementById('miniStatus'); const sl=L?L.querySelector('.ms-statline'):null; const skt=L?L.querySelector('.ms-skills .ms-skt'):null; const cs=sl?getComputedStyle(sl):null;
          return {stat:r(sl), skt:r(skt), sktTxt:skt?skt.textContent:null, bgImg:cs?cs.backgroundImage.slice(0,90):null, radius:cs?cs.borderRadius:null};})()""")
        page.screenshot(path=f'{OUT}/live_v5613_ministat.png')
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); return 1;})()")
        rep['ministat'] = ms
        ov = 0; gap = None
        if ms['skt'] and ms['stat']:
            x = max(0, min(ms['skt']['r'], ms['stat']['r']) - max(ms['skt']['x'], ms['stat']['x'])); y = max(0, min(ms['skt']['b'], ms['stat']['b']) - max(ms['skt']['y'], ms['stat']['y']))
            ov = round(x * y, 1); gap = round(ms['stat']['y'] - ms['skt']['b'], 1)
        ck('L09 스탯 필 바(그라디언트·radius 999px) + 쿨타임 배지 겹침 0 · 간격 ≥2px', ms['skt'] is not None and ov == 0 and gap is not None and gap >= 2 and ms['bgImg'] and 'gradient' in ms['bgImg'] and ms['radius'] == '999px', {'skt': ms['skt'], 'stat': ms['stat'], 'overlap': ov, 'gap': gap, 'radius': ms['radius']})

        # L10 10초 리더 판단 모달 (열기 → 마스터 응답 수용)
        d1 = page.evaluate("(()=>{const A=window.__JIU3D__; return A.v5613.openDecision({ title:'다음 길', text:'관문 너머로 길이 이어진다.' });})()")
        page.wait_for_timeout(350)
        m1 = page.evaluate("window.__JIU3D__.v5613.modalInfo()")
        page.click('#ldOpts [data-ld-opt="advance"]'); page.wait_for_timeout(400)
        m2 = page.evaluate("window.__JIU3D__.v5613.modalInfo()")
        page.evaluate("window.__JIU3D__.v5613.closeModal()")
        rep['decision'] = {'d': d1, 'm1': m1, 'm2res': m2['res']}
        ck('L10 10초 리더 판단 모달 — 3칩 카운트다운 · 마스터 응답 수용', m1['open'] and m1['kick'] == '10초 리더 판단' and [o['key'] for o in m1['options']] == ['advance', 'hunt', 'return'] and '마스터님 선택' in m2['res'], {'t': m1['timer'], 'res': m2['res'][:120]})

        # L11 보스전 직접 확인 게이트 (열림 → 보류)
        bg1 = page.evaluate("(()=>{const A=window.__JIU3D__; const r=A.v5613.bossGate('boss_island'); const m=A.v5613.modalInfo(); return {r:r, kick:m['kick'], opts:m['options'].map(o=>o.key)};})()")
        page.click('#ldOpts [data-ld-opt="wait"]'); page.wait_for_timeout(350)
        bg2 = page.evaluate("(()=>{const A=window.__JIU3D__; return {by:(A.v5613.lastResult()||{}).decidedBy, opt:(A.v5613.lastResult()||{}).optionKey, map:A.getMap()};})()")
        page.evaluate("window.__JIU3D__.v5613.closeModal()")
        rep['boss'] = {'open': bg1, 'ans': bg2}
        ck('L11 보스전 직접 확인 — 자동 입장 0 · [입장한다/지금은 보류]', bg1['r'] is True and bg1['kick'] == '보스전 직접 확인' and bg1['opts'] == ['enter', 'wait'] and bg2['opt'] == 'wait' and bg2['map'] == 'island', {'open': bg1, 'ans': bg2})

        # L12 사망 → 가장 가까운 마을 안전구역 귀환 + 풀피 + 토스트
        page.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.v53TeleportUV(0.4688, 0.520); return 1;})()")
        page.wait_for_timeout(600)
        page.evaluate("window.__JIU3D__.debugDownLeader()")
        page.wait_for_timeout(700)
        tr = page.evaluate("(()=>{const A=window.__JIU3D__; return {leader:A.v5613.leader(), tr:A.v5613.townReturn(), hpTxt:(document.getElementById('msHpN')||{}).textContent};})()")
        rep['townReturn'] = tr
        L = tr['leader']
        ck('L12 사망 → ① 태초 마을 안전구역 귀환 · HP 풀피 즉시 동기화 · 토스트', L['safe'] == 'taecho_town' and L['hp'] == L['hpMax'] and L['alive'] is True and tr['tr']['toast'] == '가장 가까운 마을로 귀환했습니다.' and tr['tr']['reviveToast'] is None and tr['hpTxt'].split('/')[0].strip() == str(L['hpMax']), {'leader': L, 'toast': tr['tr']['toast'], 'hpTxt': tr['hpTxt']})
        page.screenshot(path=f'{OUT}/live_v5613_island.png')

        # L13 새 localStorage 키 (모듈 2종) + 기존 키 유지
        keys = page.evaluate("Object.keys(localStorage).sort()")
        rep['keys'] = keys
        allowed = {'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth', 'jiu3d_v5613_story_codex', 'jiu3d_v5613_living'}
        ck('L13 localStorage — 기존 jiu3d_v5_* 유지 + 모듈 키 2종만 추가', ('jiu3d_v5_save' in keys) and ('jiu3d_v5613_story_codex' in keys) and ('jiu3d_v5613_living' in keys) and all(k in allowed for k in keys), keys)
        ck('L14 페이지 오류 0', len(errs) == 0, errs[:4])
        ck('L15 404 0', len(bad) == 0, bad[:4])
        b.close()

rep['checks'] = checks
fails = [k for k, v in checks.items() if not v['ok']]
LIVEPASS = bool(live_ok and assets_ok and not fails)
rep['LIVEPASS'] = LIVEPASS
rep['summary'] = {'pass': len(checks) - len(fails), 'total': len(checks), 'failed': fails}
json.dump(rep, open(f'{OUT}/live_v5613_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nLIVEPASS', LIVEPASS, rep['summary'])
