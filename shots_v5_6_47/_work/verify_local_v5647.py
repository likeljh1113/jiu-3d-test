#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.47 로컬 실측 — ① 내장 무기 스킵(P0 무기 2개 완치) BEFORE/AFTER ② 세아 벚꽃 성역 대사 20줄 실배선 ③ 성녀 세아로 새 게임 시작/리더 체험.
  · 서버: 127.0.0.1:8997 (work/jiu-3d-ghp-v5636)
  · 세션 S1: 무기 probe + 세아 리더 전환 + 대사 자동/강제 + 말풍선 + 스토리 기록
  · 세션 S2: 새 브라우저 컨텍스트(빈 localStorage) → 설정 [성녀 세아로 새 게임 시작] → 확인 → 새로고침 → 세아 리더 Lv.1 부팅 + 가챠 확률 무변경
  · 산출: verify_local_v5647.json · weapon_probe_AFTER.json · shot_*.png
"""
import sys, os, json, re, time, subprocess, urllib.request, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness5647 import Session, start_server, PORT, ROOT
from playwright.sync_api import sync_playwright

NODE = '/workspace/.local/lib/python3.12/site-packages/playwright/driver/node'
RES = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': {}}
P = RES['checks']


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))


def http_get(url, timeout=25):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:100]


def static_checks():
    # ── 0-0) 자산 ──
    src = '/workspace/work/aden-idle-rpg/story_pack_20270102_sea_cherry_chatter/sea_cherry_chatter_20.json'
    src_sha = hashlib.sha256(open(src, 'rb').read()).hexdigest()[:16]
    st, body = http_get(f'http://127.0.0.1:{PORT}/assets/story_v5647/sea_cherry_chatter_20.json?v=5647')
    h16 = hashlib.sha256(body).hexdigest()[:16] if st == 200 else None
    chk('HTTP200+sha sea_cherry_chatter_20.json (원본 팩과 동일)', st == 200 and h16 == src_sha == 'd9667c28786b461c', {'status': st, 'bytes': len(body) if st == 200 else None, 'sha16': h16})
    try:
        j = json.loads(body.decode('utf-8'))
        ls = j['lines']
        ids = [l['id'] for l in ls]
        chk('대사팩 정본 — 20줄 · sc_01~sc_20 · zoneLive 17/3 · 중복 0', len(ls) == 20 and ids == ['sc_%02d' % i for i in range(1, 21)] and sum(1 for l in ls if l.get('zoneLive') is True) == 17 and sum(1 for l in ls if l.get('zoneLive') is False) == 3 and len(set(l['text'] for l in ls)) == 20,
            {'n': len(ls), 'live': sum(1 for l in ls if l.get('zoneLive') is True), 'soon': sum(1 for l in ls if l.get('zoneLive') is False)})
        sea_n = sum(1 for l in ls if l.get('speakerType') == 'sea')
        chk('대사팩 — 세아 응답 5줄 · 동료 반응 15줄 · 사용자 원문 sc_01 그대로', sea_n == 5 and sum(1 for l in ls if l.get('speakerType') == 'companion') == 15 and ls[0]['text'] == '어? 여기 벚꽃나무도 없는데 왜 벚꽃이 휘날리지?', {'sea': sea_n})
        bad = []
        for l in ls:
            if re.search(r'[0-9]', l['text']) or any(w in l['text'] for w in ['레벨', '해금', '권장', '경험치', '가챠', '던전', '보스', '시스템', '퀘스트', '스탯']):
                bad.append(l['id'])
        chk('대사 문구 — 숫자 0 · 게임 메타 용어 0', not bad, {'bad': bad})
    except Exception as e:
        chk('대사팩 정본 파싱', False, repr(e))

    # ── 0-1) index.html 소스 ──
    html = open(ROOT + '/index.html', encoding='utf-8').read()
    before = open(HERE + '/index_v5646_BEFORE.html', encoding='utf-8').read()
    chk('index.html 버전 — ?v=5646 잔존 0 · ?v=5647 적용(≥64)', html.count('?v=5646') == 0 and html.count('?v=5647') >= 64, {'v5646': html.count('?v=5646'), 'v5647': html.count('?v=5647')})
    chk('index.html 제목/배지 v5.6.47', 'v5.6.47 · 태초의 섬</title>' in html and '3D · v5.6.47</span>' in html and '《JIU ONLINE》 3D · v5.6.47</div>' in html)
    chk('내장 무기 스킵 소스 — BAKED_WEAPON_KEYS 11키(모델 10 + morgas_boss 별칭) · hasBakedWeapon · attachJobWeapon 분기',
        'const BAKED_WEAPON_KEYS = {' in html and 'function hasBakedWeapon(key)' in html and 'v5.6.47 P0: 내장 무기 모델은 런타임 무기 부착 스킵' in html
        and all(("  %s:" % k) in html for k in ['karina', 'rowen', 'serena', 'morgas', 'morgas_boss', 'goblin', 'kobalt', 'skeleton', 'skeleton_soldier', 'snowfield_kobold', 'snowfield_troll']))
    chk('v5647 모듈 — tick 연결 · 대사팩 URL · 세아 시작 템플릿 · 설정 버튼 2개',
        'window.v5647Tick(rawDt, t)' in html and 'assets/story_v5647/sea_cherry_chatter_20.json?v=5647' in html and 'function makeSeaLeaderV5647()' in html
        and 'data-act="v5647-sea-newgame"' in html and 'data-act="v5647-sea-leader"' in html and 'function v5647SeaNewGame()' in html)
    # 가챠 코드 무변경 — SUMMON_TICKETS 블록 대조
    def grab(src, start_pat, end_pat):
        i = src.find(start_pat)
        if i < 0:
            return ''
        k = src.find(end_pat, i + len(start_pat))
        return src[i:k + len(end_pat)]
    t0 = grab(before, 'const SUMMON_TICKETS', '};')
    t1 = grab(html, 'const SUMMON_TICKETS', '};')
    chk('가챠 확률표(SUMMON_TICKETS) 무변경 — v5.6.46 원문과 바이트 동일', bool(t0) and t0 == t1, {'len': len(t0)})
    g0 = grab(before, 'const GRADES = {', '};')
    g1 = grab(html, 'const GRADES = {', '};')
    chk('등급 확률표(GRADES) 무변경 — v5.6.46 원문과 바이트 동일', bool(g0) and g0 == g1, {'len': len(g0)})
    # node --check
    scripts = re.findall(r'<script(?P<a>[^>]*)>(?P<b>.*?)</script>', html, flags=re.S)
    big = [b for a, b in scripts if len(b) > 100000][0]
    io_p = HERE + '/_inline_v5647.js'
    open(io_p, 'w', encoding='utf-8').write(big)
    r = subprocess.run([NODE, '--check', io_p], capture_output=True, text=True)
    chk('node --check 인라인 스크립트 통과', r.returncode == 0, {'stderr': r.stderr[:200]})
    # BEFORE 실측 json 존재 확인
    if os.path.exists(HERE + '/weapon_probe_BEFORE.json'):
        bj = json.load(open(HERE + '/weapon_probe_BEFORE.json'))
        chk('BEFORE 실측(v5.6.46 원본 재부팅) — 카리나 지팡이 6,500 · 로웬/세레나/모르가스 대검 6,999 RightHand count 1',
            bj['keys']['karina']['count'] == 1 and bj['keys']['karina']['weapons'][0]['asset'] == 'staff' and bj['keys']['karina']['weapons'][0]['tris'] == 6500
            and all(bj['keys'][k]['count'] == 1 and bj['keys'][k]['weapons'][0]['asset'] == 'greatsword' and bj['keys'][k]['weapons'][0]['tris'] == 6999 and bj['keys'][k]['weapons'][0]['bone'] == 'RightHand' for k in ['rowen', 'serena', 'morgas']),
            {k: {'count': bj['keys'][k]['count'], 'w': [(w['asset'], w['bone'], w['tris']) for w in bj['keys'][k]['weapons']]} for k in ['karina', 'rowen', 'serena', 'morgas']})

    # ── 0-3) 마을 NPC 배치 — #87652 접지 · #87661/#87664 태초 주문서 상인 제거 · #87671/#87674 ③ 주문서 상인 = 이린 ──
    try:
        nj = subprocess.run([NODE, '-e', "global.window={}; require('%s/assets/town_npcs_data.js'); const D=window.TOWN_NPCS_V5610; console.log(JSON.stringify(D.townList.map(t=>({id:t.id,npcs:t.npcs.map(n=>({id:n.id,role:n.role,name:n.name,nameplate:n.nameplate,modelKey:n.modelKey,x:n.master.x,y:n.master.y,u:n.uv.u,v:n.uv.v})),anchor:t.returnAnchor}))))" % ROOT], capture_output=True, text=True)
        chk('town_npcs_data.js node --check + JSON 추출', nj.returncode == 0, {'stderr': nj.stderr[:200]})
        towns = {t['id']: t for t in json.loads(nj.stdout)}
        isl = towns['talking_island']['npcs']; cit = towns['silver_citadel']['npcs']
        chk('① 태초의 섬 — 주문서 상인 제거 · 물약(미나)·스킬북(도현)·무기(철수) 3인만', len(isl) == 3 and all(n['role'] != 'scroll' for n in isl) and [n['role'] for n in isl] == ['potion', 'skillbook', 'weapon'], [(n['role'], n['name']) for n in isl])
        chk('③ 백은의 성채 — 주문서 상인 = 이린(irin · 동생 NPC 전용) · 아린(arin) NPC 0', len(cit) == 4 and [n['role'] for n in cit] == ['potion', 'skillbook', 'scroll', 'weapon'] and cit[2]['name'] == '이린' and cit[2]['modelKey'] == 'irin' and all(n['modelKey'] != 'arin' and n['name'] != '아린' for n in cit), [(n['role'], n['name'], n['modelKey']) for n in cit])
        from PIL import Image as _I
        import numpy as _np
        wm = _np.array(_I.open(ROOT + '/assets/maps/silver_v4/walkable_mask.png').convert('L')); H, W = wm.shape
        pts = [(n['id'], n['name'], int(wm[int(round(n['v'] * H)), int(round(n['u'] * W))])) for n in cit]
        chk('③ 백은의 성채 NPC 4명 전원 walk=255 보도블록 (문 앞 접지 · 지붕/망루 위 0) · 귀환 앵커 = 물약 상인 문 앞', all(w == 255 for _, _, w in pts) and [(n['id'], n['x'], n['y']) for n in cit] == [('sc_potion', 524, 331), ('sc_skillbook', 428, 331), ('sc_scroll', 548, 331), ('sc_weapon', 821, 332)] and towns['silver_citadel']['anchor'] == {'x': 524, 'y': 331}, pts)
        wmi = _np.array(_I.open(ROOT + '/assets/maps/island_v2/walkable_mask.png').convert('L')); Hi, Wi = wmi.shape
        ptsi = [(n['id'], int(wmi[int(round(n['v'] * Hi)), int(round(n['u'] * Wi))])) for n in isl]
        chk('① 태초의 섬 NPC 3명 walk=255', all(w == 255 for _, w in ptsi), ptsi)
        chk('index.html — 주문서 상인 아린 잔존 0 · 이린 고정(대타 치환 비활성) · 데이터에 주문서 상인 이린', '주문서 상인 아린' not in html and "'silver_irin'" in html and 'v5.6.47 #87671/#87674' in html and '주문서 상인 이린' in open(ROOT + '/assets/town_npcs_data.js', encoding='utf-8').read())
    except Exception as e:
        chk('마을 NPC 데이터 검사', False, repr(e))

PROBE_JS = """async (k) => {
  const A = window.__JIU3D__; const out = {};
  try { out.sel = A.selectGalleryChar(k); } catch(e) { out.selErr = String(e); }
  try { await A.loadKey(k); } catch(e) { out.loadErr = String(e); }
  for (let i = 0; i < 80 && !A.state.loaded[k]; i++) await new Promise(r => setTimeout(r, 250));
  A.selectGalleryChar(k); await new Promise(r => setTimeout(r, 900));
  try { out.wp = A.weaponProbe(k); } catch(e) { out.wpErr = String(e); }
  try { out.w = A.v5647.weapon(k); } catch(e) { out.wErr = String(e); }
  return out;
}"""


def run_s1a(pw):
    s = Session(pw, port=PORT)
    s.boot('v5647local1')
    A = lambda js, arg=None: s.ev(js, arg)
    CH = P

    # ── 1) AFTER 무기 probe ──
    after = {}
    for k in ['karina', 'rowen', 'serena', 'morgas', 'sword_saint_v4', 'seiren', 'arin', 'kaien']:
        r = A(PROBE_JS, k); wp = r.get('wp') or {}; w = r.get('w') or {}
        after[k] = {'count': wp.get('count'), 'kind': wp.get('kind'), 'label': wp.get('label'), 'rigBones': wp.get('rigBones'),
                    'weapons': [{'asset': x.get('asset'), 'bone': x.get('bone'), 'tris': x.get('tris'), 'filled': x.get('filled')} for x in (wp.get('weapons') or [])],
                    'procLeft': wp.get('procLeft') or [], 'rootUD': wp.get('rootUD') or [], 'skip': w.get('skipped'), 'skipLabel': w.get('skipLabel'),
                    'rootMark': w.get('rootMark'), 'rightHandCount': w.get('rightHandCount'), 'socketNodes': w.get('socketNodes'), 'errs': [r.get('selErr'), r.get('loadErr'), r.get('wpErr'), r.get('wErr')]}
        s.pg.screenshot(path=os.path.join(HERE, 'shot_after_%s.png' % k))
    json.dump({'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'keys': after}, open(HERE + '/weapon_probe_AFTER.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    CH['AFTER 카리나 — 내장 낫만 · 런타임 무기 count 0 · RightHand 0 · 소켓 0 · __baked__'] = {'pass': after['karina']['count'] == 0 and after['karina']['rightHandCount'] == 0 and after['karina']['socketNodes'] == 0 and after['karina']['skip'] is True and after['karina']['rootMark'] == '__baked__' and after['karina']['weapons'] == [], 'detail': after['karina']}
    for k in ['rowen', 'serena', 'morgas']:
        CH[f'AFTER {k} — 내장 무기만 · 런타임 무기 count 0 · RightHand 0 · 소켓 0 · __baked__'] = {'pass': after[k]['count'] == 0 and after[k]['rightHandCount'] == 0 and after[k]['socketNodes'] == 0 and after[k]['skip'] is True and after[k]['rootMark'] == '__baked__' and after[k]['weapons'] == [], 'detail': after[k]}
    CH['회귀 — 비내장 4종 런타임 무기 유지(검성 태도 6,500 · 세이렌 쌍단검 2×6,499 · 아린 지팡이 · 카이엔 장창)'] = {'pass': after['sword_saint_v4']['count'] == 1 and after['sword_saint_v4']['weapons'][0]['asset'] == 'odachi' and after['sword_saint_v4']['weapons'][0]['tris'] == 6500
            and after['seiren']['count'] == 2 and all(x['asset'] == 'dagger' for x in after['seiren']['weapons'])
            and after['arin']['count'] == 1 and after['arin']['weapons'][0]['asset'] == 'staff' and after['kaien']['count'] == 1 and after['kaien']['weapons'][0]['asset'] == 'spear',
            'detail': {k: (after[k]['count'], [x['asset'] for x in after[k]['weapons']]) for k in ['sword_saint_v4', 'seiren', 'arin', 'kaien']}}
    wt = A("window.__JIU3D__.v5647.weaponTable()")
    CH['정적 표 — 내장 11키 baked true · morgas_boss JOB_WEAPON 없음 · 비내장 7키 expectRuntime true'] = {
        'pass': all(wt[k]['baked'] and wt[k]['expectRuntime'] is False for k in ['karina', 'rowen', 'serena', 'morgas', 'morgas_boss', 'goblin', 'kobalt', 'skeleton', 'skeleton_soldier', 'snowfield_kobold', 'snowfield_troll'])
        and wt['morgas_boss']['jobWeapon'] is None and wt['karina']['jobWeapon'] == 'staff' and wt['rowen']['jobWeapon'] == 'sword' and wt['serena']['jobWeapon'] == 'sword' and wt['morgas']['jobWeapon'] == 'sword'
        and all(wt[k]['expectRuntime'] is True for k in ['sword_saint_v4', 'seiren', 'arin', 'bella', 'kaien', 'cursed_knight', 'kartoon']), 'detail': wt}
    slog = A("window.__v5647WeaponSkip")
    CH['스킵 로그 — 카리나·로웬·세레나·모르가스 스킵 카운트 ≥1'] = {'pass': bool(slog) and all((slog.get('byKey') or {}).get(k, 0) >= 1 for k in ['karina', 'rowen', 'serena', 'morgas']), 'detail': slog}

    RES['S1a'] = {'errs': s.errs[:8], 'bad': s.bad[:8], 'n_errs': len(s.errs), 'n_bad': len(s.bad)}
    CH['S1a 콘솔 오류 0 · __errors 0 · 404 0'] = {'pass': len(s.errs) == 0 and len(s.bad) == 0 and A("(window.__errors||[]).length") == 0, 'detail': {'errs': s.errs[:4], 'bad': s.bad[:4]}}
    s.close()


def run_s1b(pw):
    # 소프트웨어 GL 누적 방지 — 세션 분리: 밸런스(정령 5속성 + 카리나×어둠 시너지)
    s = Session(pw, port=PORT)
    s.boot('v5647local1b')
    A = lambda js, arg=None: s.ev(js, arg)
    CH = P

    # ── 1b) v5.6.47 밸런스 (#87523 · #87565) — 정령 5속성 2건 + 카리나 × 🌑 어둠 시너지 ──
    bal = A("window.__JIU3D__.v5647.balance()")
    CH['밸런스 cfg — 🔥 화염 계수 1.75(초당 0.583×) · 🌑 어둠 쿨 30초(가동률 66.7%) · ✨ 신성 30초 대칭 · 카리나×어둠 DEF -3/20초'] = {
        'pass': abs(bal.get('fireCoef', 0) - 1.75) < 1e-9 and abs(bal.get('firePerSec', 0) - 0.583) < 1e-6 and bal.get('darkCdSec') == 30 and bal.get('darkSec') == 20
        and abs(bal.get('darkUptimePct', 0) - 66.7) < 0.05 and bal.get('holyCdSec') == 30 and bal.get('holySec') == 20
        and bal.get('karinaDarkDefAmt') == 3 and bal.get('karinaDarkDefSec') == 20 and abs(bal.get('defDownFlat', 0) - 2.4) < 1e-9, 'detail': bal}
    A("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(700)
    A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(900)
    A("window.__JIU3D__.debugNoSpawn(true)")
    A("window.__JIU3D__.v5632.setLeaderKey('karina')")
    liK = {}
    for _ in range(50):
        liK = A("window.__JIU3D__.v5647.leader.info()")
        if liK.get('key') == 'karina' and liK.get('unit') and liK['unit'].get('rig'): break
        s.pg.wait_for_timeout(400)
    A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 4)")
    lgk = A("window.__JIU3D__.v5646.learn('karina', 'book_s_spirit_summon')")
    A("window.__JIU3D__.v5646.loadSpiritModel()"); s.pg.wait_for_timeout(1600)
    A("window.__JIU3D__.v5646.clearSpirits()")
    A("window.__JIU3D__.state.nextPartyAppealAt=Date.now()+600000; window.__JIU3D__.v5617.duel.hideAppeal();")
    # ① 🔥 화염 — 계수 1.75 실피해
    A("window.__JIU3D__.v5646.setElement('karina', 'fire')"); s.pg.wait_for_timeout(250)
    A("window.__JIU3D__.v5646.forceSpirit('karina')"); s.pg.wait_for_timeout(350)
    spw_fire = A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.2, 0.2)")
    s.pg.wait_for_timeout(3600)
    lastf = A("window.__JIU3D__.v5646.last()")
    fire = lastf.get('fire') or {}
    powK = liK.get('skillPow')
    f_ok = fire.get('coef') == 1.75 and fire.get('cdSec') == 3.0 and fire.get('dmg', 0) > 0 and powK and (powK * 1.75 * 0.92 - 1) <= fire.get('dmg', 0) <= (powK * 1.75 * 1.08 + 1) and fire.get('dmg', 0) > powK * 1.62
    CH['🔥 화염 실피해 — 계수 1.75 · 3초 파이볼 1방 (실측 dmg ≈ skillPow × 1.75 × 0.92~1.08)'] = {'pass': bool(f_ok), 'detail': {'fire': fire, 'skillPow': powK, 'expect': round(powK * 1.75, 1) if powK else None, 'spawn': spw_fire, 'learn': lgk}}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_balance_fire.png'))
    A("window.__JIU3D__.v5646.clearSpirits()"); s.pg.wait_for_timeout(250)
    # ② 🌑 어둠 — 쿨 30초 임계 (29.0 은 미발동 · 29.9 는 30초에 발동 · 35초 아님)
    A("window.__JIU3D__.v5646.setElement('karina', 'dark')"); s.pg.wait_for_timeout(250)
    A("window.__JIU3D__.v5646.forceSpirit('karina')"); s.pg.wait_for_timeout(350)
    spw_dark = A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.15, 0.25)"); s.pg.wait_for_timeout(500)
    sp0 = (A("window.__JIU3D__.v5646.spirits()") or [{}])[0]
    c0 = (sp0.get('counters') or {}).get('darkDebuff', 0)
    A("window.__JIU3D__.v5646.primeSpirit('karina', {tDark: 29.0})"); s.pg.wait_for_timeout(500)
    c1 = ((A("window.__JIU3D__.v5646.spirits()") or [{}])[0].get('counters') or {}).get('darkDebuff', 0)
    A("window.__JIU3D__.v5646.primeSpirit('karina', {tDark: 29.9})"); s.pg.wait_for_timeout(600)
    sp2 = (A("window.__JIU3D__.v5646.spirits()") or [{}])[0]
    c2 = (sp2.get('counters') or {}).get('darkDebuff', 0)
    lastd = A("window.__JIU3D__.v5646.last()")
    dark = lastd.get('darkDebuff') or {}
    CH['🌑 어둠 쿨 30초 — tDark 29.0 미발동 · 29.9 → 30초 도달 즉시 발동 (cdSec 30 · 구 35초 아님) · 적 공격력 -5 · 20초'] = {
        'pass': sp0.get('el') == 'dark' and c1 == c0 and c2 == c0 + 1 and dark.get('cdSec') == 30 and dark.get('amt') == 5 and dark.get('sec') == 20 and dark.get('targets', 0) >= 1 and dark.get('defDown', {}).get('amt') == 3,
        'detail': {'c0': c0, 'c1_after29': c1, 'c2_after299': c2, 'darkDebuff': dark, 'spawn': spw_dark}}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_balance_dark_karina.png'))
    # ③ 카리나 × 🌑 어둠 전용 시너지 — 적 DEF -3 · 20초 추가
    tid = (dark.get('targetIds') or [None])[0]
    dd = A("window.__JIU3D__.v5647.defDown(%s)" % json.dumps(tid))
    CH['카리나 × 🌑 어둠 시너지 — 어둠 파동이 적에게 DEF -3 · 20초(v5647DefDown) 추가 (공격력 -5 와 함께)'] = {
        'pass': isinstance(dd, dict) and dd.get('active') is True and dd.get('amt') == 3 and dd.get('sec') == 20 and 12000 <= (dd.get('remainMs') or 0) <= 20000 and abs(dd.get('flatBonus', 0) - 2.4) < 1e-9 and dd.get('atkDebuff') == 5
        and dark.get('synergy') == 'karina_dark_def_down' and (dark.get('defDown') or {}).get('sec') == 20,
        'detail': {'defDown': dd, 'lastDark': {k: dark.get(k) for k in ['amt', 'sec', 'cdSec', 'defDown', 'synergy']}}}
    # 실피해 +2 검증 — 같은 적, 방어 -3 적용/해제 비교 (dealAllyHit 실경로)
    rw = A("window.__JIU3D__.v5647.hitProbe('karina', false, 90, %s)" % json.dumps(tid))
    A("window.__JIU3D__.v5647.defDownClear(%s)" % json.dumps(tid))
    ro = A("window.__JIU3D__.v5647.hitProbe('karina', false, 90, %s)" % json.dumps(tid))
    diff = None
    try:
        diff = round(rw.get('meanLanded') - ro.get('meanLanded'), 3)
    except Exception:
        pass
    CH['적 DEF -3 실효과 — 방어 -3 중 받는 피해가 착탄마다 +2 (meanLanded 차 +2.0 · +3×0.8=+2.4 반올림) · dealAllyHit 실경로'] = {
        'pass': bool(rw.get('ok')) and bool(ro.get('ok')) and rw.get('landed', 0) >= 30 and ro.get('landed', 0) >= 30 and diff is not None and abs(diff - 2.0) <= 0.6 and rw.get('defDownActive') is True and ro.get('defDownActive') is False,
        'detail': {'with': rw, 'without': ro, 'diff': diff}}
    # ④ 비카리나(아린) — 🌑 어둠이어도 시너지 미적용
    A("window.__JIU3D__.v5646.clearSpirits()"); s.pg.wait_for_timeout(250)
    A("window.__JIU3D__.v5647.defDownClear()")
    arin = A("window.__JIU3D__.debugMakeComp('legend', 'arin')")
    arinid = arin.get('id')
    A("window.__JIU3D__.debugSetParty([%s])" % json.dumps(arinid)); s.pg.wait_for_timeout(900)
    A("window.__JIU3D__.v5646.grantBook('book_s_spirit_summon', 3)")
    lgA = A("window.__JIU3D__.v5646.learn(%s, 'book_s_spirit_summon')" % json.dumps(arinid))
    A("window.__JIU3D__.v5646.setElement(%s, 'dark')" % json.dumps(arinid)); s.pg.wait_for_timeout(250)
    A("window.__JIU3D__.v5646.forceSpirit(%s)" % json.dumps(arinid)); s.pg.wait_for_timeout(350)
    A("window.__JIU3D__.debugSpawnAtOffset('orc', 1.2, -0.3)"); s.pg.wait_for_timeout(400)
    A("window.__JIU3D__.v5646.primeSpirit(%s, {tDark: 29.85})" % json.dumps(arinid)); s.pg.wait_for_timeout(600)
    lastA = A("window.__JIU3D__.v5646.last()")
    darkA = lastA.get('darkDebuff') or {}
    anyDef = A("window.__JIU3D__.v5647.anyDefDown()")
    CH['비카리나(아린) × 🌑 어둠 — 공격력 -5 만 적용 · 적 DEF -3 시너지 0 (카리나 전용)'] = {
        'pass': darkA.get('cdSec') == 30 and darkA.get('amt') == 5 and darkA.get('defDown') is None and darkA.get('synergy') is None and anyDef is False,
        'detail': {'darkDebuff': {k: darkA.get(k) for k in ['amt', 'sec', 'cdSec', 'defDown', 'synergy', 'targets']}, 'anyDefDown': anyDef}}
    A("window.__JIU3D__.v5646.clearSpirits()"); s.pg.wait_for_timeout(200)
    A("window.__JIU3D__.debugSetParty([])"); s.pg.wait_for_timeout(700)
    RES['S1b'] = {'errs': s.errs[:8], 'bad': s.bad[:8], 'n_errs': len(s.errs), 'n_bad': len(s.bad)}
    CH['S1b 콘솔 오류 0 · __errors 0 · 404 0'] = {'pass': len(s.errs) == 0 and len(s.bad) == 0 and A("(window.__errors||[]).length") == 0, 'detail': {'errs': s.errs[:4], 'bad': s.bad[:4]}}
    s.close()


def run_s1c(pw):
    # 세션 분리: 세아 리더 전환 + 성역 장판 + 실전투 규칙 + 대사팩 20줄
    s = Session(pw, port=PORT)
    s.boot('v5647local1c')
    A = lambda js, arg=None: s.ev(js, arg)
    CH = P

    # ── 2) 갤러리 → 전투 뷰 → 설정 [세아를 리더로] 버튼 → 확인 ──
    A("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(900)
    A("window.__JIU3D__.openSheet('settings')"); s.pg.wait_for_timeout(600)
    btns = A("Array.from(document.querySelectorAll('#sheetBody [data-act^=\"v5647\"]')).map(b=>({id:b.id, t:b.textContent.trim()}))")
    CH['설정 시트 버튼 2개 — [성녀 세아로 새 게임 시작] · [세아를 리더로 — 현재 세이브 체험]'] = {'pass': len(btns) == 2 and any('성녀 세아로 새 게임 시작' in b['t'] for b in btns) and any('세아를 리더로' in b['t'] for b in btns), 'detail': btns}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_settings_buttons.png'))
    s.pg.click('#btnSeaLeader'); s.pg.wait_for_timeout(500)
    ctitle = A("document.getElementById('confirmTitle').textContent")
    CH['[세아를 리더로] 확인 모달 — 제목 · 확인 버튼'] = {'pass': A("document.getElementById('confirmModal').classList.contains('open')") and '성녀 세아로' in ctitle and '세아로 전환' in A("document.getElementById('btnConfirmOk').textContent"), 'detail': ctitle}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_confirm_sealeader.png'))
    s.pg.click('#btnConfirmOk'); s.pg.wait_for_timeout(600)
    for _ in range(60):
        li = A("window.__JIU3D__.v5647.leader.info()")
        if li.get('key') == 'sea' and li.get('loadedSea') and li.get('unit') and li['unit'].get('rig'):
            break
        s.pg.wait_for_timeout(500)
    s.pg.wait_for_timeout(1200)
    li = A("window.__JIU3D__.v5647.leader.info()")
    CH['[세아를 리더로] — leaderKey sea · 세아 · Lv 유지 · isLeader · rig · 부유 성서 · 성역 장판 active'] = {
        'pass': li.get('key') == 'sea' and li.get('name') == '세아' and li.get('id') == 'karina' and li.get('first') is True and li.get('lv') == 1
        and bool(li.get('unit')) and li['unit'].get('kind') == 'sea' and li['unit'].get('isLeader') is True and li['unit'].get('rig') is True and li['unit'].get('holyBook') is True and li['unit'].get('weapons') == 0 and li['unit'].get('inParty') is True
        and li['unit'].get('alive') is True and li['aura'].get('visible') is True and li['aura'].get('active') is True, 'detail': li}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_sea_leader_island.png'))
    au = A("window.__JIU3D__.v5646.aura()")
    CH['성서의 찬가 성역 장판 — 최대 반경 10m · 내부 5m · 텍스처 1024² 로드 · active'] = {'pass': bool(au.get('active')) and au.get('radiusM') == 10.0 and au.get('innerM') == 5.0 and au.get('textureLoaded') is True and au.get('visible') is True, 'detail': {k: au.get(k) for k in ['active', 'visible', 'radiusM', 'innerM', 'textureLoaded', 'texW', 'opacity', 'rotationDeg']}}
    slots = A("(()=>{const i=window.__JIU3D__.v5646.info(); return i.seaSlots;})()")
    CH['세아 리더 스킬 슬롯 1번 = 「성서의 찬가」 (성서의 찬가 패시브+액티브)'] = {'pass': bool(slots) and len(slots) >= 1 and slots[0].get('id') == 'sea_hymn_of_scripture' and slots[0].get('cdMax') == 43200, 'detail': slots}

    RES['S1c'] = {'errs': s.errs[:8], 'bad': s.bad[:8], 'n_errs': len(s.errs), 'n_bad': len(s.bad)}
    CH['S1c 콘솔 오류 0 · __errors 0 · 404 0'] = {'pass': len(s.errs) == 0 and len(s.bad) == 0 and A("(window.__errors||[]).length") == 0, 'detail': {'errs': s.errs[:4], 'bad': s.bad[:4], 'jsErrors': A("(window.__errors||[]).slice(0,4)")}}
    s.close()


def run_s1c2(pw):
    # 세션 분리: 세아 리더 실전투 (은혜의 빛줄기 + 데미지 규칙 실측)
    s = Session(pw, port=PORT)
    s.boot('v5647local1c2')
    A = lambda js, arg=None: s.ev(js, arg)
    CH = P
    A("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true)")
    A("window.__JIU3D__.v5647.leader.applySea()")
    for _ in range(40):
        li2 = A("window.__JIU3D__.v5647.leader.info()")
        if li2.get('key') == 'sea' and li2.get('loadedSea') and li2.get('unit') and li2['unit'].get('rig'): break
        s.pg.wait_for_timeout(400)
    s.pg.wait_for_timeout(900)

    # ── 3) 세아 리더 실전투 — 은혜의 빛줄기 + 데미지 규칙(기본 ×1.15 · 마법 ×0.70) ──
    A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(900)
    A("window.__JIU3D__.debugNoSpawn(true)")
    gc = A("window.__JIU3D__.v5646.graceCast('karina')")
    CH['세아 리더 — 「은혜의 빛줄기」 시전 성공 (rec 반환 · 오류 0)'] = {'pass': isinstance(gc, dict) and bool(gc.get('rec')) and not gc.get('error'), 'detail': {'hasRec': bool(isinstance(gc, dict) and gc.get('rec'))}}
    A("window.__JIU3D__.setAuto(false)")
    pair = A("(()=>{const A=window.__JIU3D__; const sp=A.debugSpawnAtOffset('orc', 1.5, 0.25); const en=A.v5647.enemyPick('orc')||A.v5647.enemyPick(); return {sp:sp, en:en};})()")
    spw_sea = pair.get('sp'); ens = pair.get('en')
    eid = (ens or {}).get('id')
    # 한 번에 많은 타격(플로터 폭주)을 피해 22/16회씩 배치로 나눠 측정
    def _batch(is_skill, times, n_each):
        tot = 0.0; land = 0; miss = 0; ref = None
        for _i in range(times):
            r = A("window.__JIU3D__.v5647.hitProbe('karina', %s, %d, %s)" % ('true' if is_skill else 'false', n_each, json.dumps(eid)))
            s.pg.wait_for_timeout(700)
            if not r or not r.get('ok'): return r or {'error': 'no_res'}
            ref = r
            if r.get('meanLanded') and r.get('landed'):
                tot += r['meanLanded'] * r['landed']; land += r['landed']
            miss += r.get('misses', 0)
        out = dict(ref); out.update({'meanLanded': round(tot / land, 3) if land else None, 'landed': land, 'misses': miss, 'batches': times})
        return out
    hb = _batch(False, 3, 22)
    hs = _batch(True, 3, 16)
    rb = (hb.get('meanLanded') / hb.get('atk')) if hb.get('meanLanded') and hb.get('atk') else None
    rs = (hs.get('meanLanded') / hs.get('skillPow')) if hs.get('meanLanded') and hs.get('skillPow') else None
    # 치명타 기대값 보정 (mean = factor × (1 + crit% × (critDmg − 1)))
    ck = (hb.get('crit') or 0) / 100.0 * ((hb.get('critDmg') or 1) - 1)
    critMul = 1 + ck
    eB = 1.15 * critMul; eS = 0.70 * critMul
    CH['세아 리더 — 기본 공격 ×1.15 · 공격 마법 ×0.70 실제 적용 (dealAllyHit 실측 · 착탄 평균 비율 · 치명타 기대값 보정)'] = {
        'pass': bool(hb.get('ok')) and bool(hs.get('ok')) and hb.get('landed', 0) >= 30 and hs.get('landed', 0) >= 30 and rb is not None and rs is not None and abs(rb - eB) <= 0.05 and abs(rs - eS) <= 0.045,
        'detail': {'basicRatio': round(rb, 3) if rb else None, 'skillRatio': round(rs, 3) if rs else None, 'crit': hb.get('crit'), 'critDmg': hb.get('critDmg'), 'critMul': round(critMul, 4), 'expectBasic': round(eB, 3), 'expectSkill': round(eS, 3), 'basic': hb, 'skill': hs, 'target': ens, 'spawn': spw_sea}}

    RES['S1c2'] = {'errs': s.errs[:8], 'bad': s.bad[:8], 'n_errs': len(s.errs), 'n_bad': len(s.bad)}
    CH['S1c2 콘솔 오류 0 · __errors 0 · 404 0'] = {'pass': len(s.errs) == 0 and len(s.bad) == 0 and A("(window.__errors||[]).length") == 0, 'detail': {'errs': s.errs[:4], 'bad': s.bad[:4], 'jsErrors': A("(window.__errors||[]).slice(0,4)")}}
    s.close()


def run_s1d(pw):
    # 세션 분리: 세아 벚꽃 대사팩 20줄 실배선 (새 세션 · Sea 리더 API 경로)
    s = Session(pw, port=PORT)
    s.boot('v5647local1d')
    A = lambda js, arg=None: s.ev(js, arg)
    CH = P
    A("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true)")
    A("window.__JIU3D__.v5647.leader.applySea()")
    for _ in range(40):
        li2 = A("window.__JIU3D__.v5647.leader.info()")
        if li2.get('key') == 'sea' and li2.get('loadedSea') and li2.get('unit') and li2['unit'].get('rig'): break
        s.pg.wait_for_timeout(400)
    s.pg.wait_for_timeout(900)

    # ── 4) 대사팩 실배선 ──
    ci = A("window.__JIU3D__.v5647.chatter.ensure()")
    CH['대사팩 로드 — 20줄 · 맵 10(용의 계곡 포함) · 구역 16 · 오류 0'] = {'pass': ci.get('loaded') is True and ci.get('lines') == 20 and len(ci.get('maps') or []) == 10 and ci.get('zones') == 16 and not ci.get('err'), 'detail': {k: ci.get(k) for k in ['loaded', 'lines', 'maps', 'zones', 'err', 'source']}}
    pool = {
        'island': A("window.__JIU3D__.v5647.chatter.pool('island', null).length"),
        'dragon_valley(zoneLive=false 3줄 제외)': A("window.__JIU3D__.v5647.chatter.pool('dragon_valley', 'dragon_valley').length"),
        'bridge': A("window.__JIU3D__.v5647.chatter.pool('bridge', 'br_west').map(l=>l.id+':'+l.speaker)"),
        'silver_citadel': A("window.__JIU3D__.v5647.chatter.pool('silver_citadel', 'w_moon').map(l=>l.id+':'+l.speaker)"),
        'spider_b1': A("window.__JIU3D__.v5647.chatter.pool('spider_b1', 'spider_b1').map(l=>l.id+':'+l.speaker)"),
        'winter_field': A("window.__JIU3D__.v5647.chatter.pool('winter_field', 'wf_trail').map(l=>l.id+':'+l.speaker)"),
        'lumen_f5': A("window.__JIU3D__.v5647.chatter.pool('lumen_f5', 'lumen_f5').map(l=>l.id+':'+l.speaker)"),
        'fairy_forest': A("window.__JIU3D__.v5647.chatter.pool('fairy_forest', 'fairy_west').map(l=>l.id+':'+l.speaker)"),
        'spider_b2': A("window.__JIU3D__.v5647.chatter.pool('spider_b2', 'spider_b2').map(l=>l.id+':'+l.speaker)"),
        'lumen_f1': A("window.__JIU3D__.v5647.chatter.pool('lumen_f1', 'lumen_f1').map(l=>l.id+':'+l.speaker)"),
    }
    CH['장소 풀 — 태초의 섬 0(대사 없음) · 용의 계곡 예고 3줄 제외 0 · 실존 8개 장소 17줄 전부 매칭'] = {
        'pass': pool['island'] == 0 and pool['dragon_valley(zoneLive=false 3줄 제외)'] == 0 and pool['bridge'] == ['sc_08:엘린', 'sc_09:검성'] and pool['silver_citadel'] == ['sc_12:세아', 'sc_10:아린', 'sc_11:베아']
        and pool['spider_b1'] == ['sc_01:이린', 'sc_02:세아'] and pool['winter_field'][0] == 'sc_05:유리나' and len(pool['winter_field']) == 3 and pool['lumen_f5'] == ['sc_15:세아'] and len(pool['fairy_forest']) == 2 and len(pool['spider_b2']) == 2 and pool['lumen_f1'] == ['sc_13:카리나'],
        'detail': pool}
    import urllib.parse
    sim_bridge = A("window.__JIU3D__.v5647.chatter.simulate('bridge', 'br_west', 60, 20270102)")
    CH['뽑기 시뮬(bridge 60회) — 연속 같은 줄 0 · 연속 같은 화자 0 · 2줄 모두 출현'] = {'pass': sim_bridge.get('dupId') == 0 and sim_bridge.get('dupSpeaker') == 0 and sim_bridge.get('uniqueIds') == 2 and abs(sim_bridge.get('hist', {}).get('sc_08', 0) - sim_bridge.get('hist', {}).get('sc_09', 0)) <= 6, 'detail': {k: sim_bridge.get(k) for k in ['poolN', 'n', 'dupId', 'dupSpeaker', 'seaN', 'uniqueIds', 'hist']}}
    sim_silver = A("window.__JIU3D__.v5647.chatter.simulate('silver_citadel', 'w_moon', 90, 20270102)")
    CH['뽑기 시뮬(silver_citadel 90회) — 연속 중복 0 · 3줄 전부 · 세아 응답은 낮은 빈도(5~45%)'] = {'pass': sim_silver.get('dupId') == 0 and sim_silver.get('dupSpeaker') == 0 and sim_silver.get('uniqueIds') == 3 and 5 <= sim_silver.get('seaPct', 0) <= 45, 'detail': {k: sim_silver.get(k) for k in ['poolN', 'n', 'dupId', 'dupSpeaker', 'seaN', 'seaPct', 'uniqueIds', 'hist']}}
    sim_spider = A("window.__JIU3D__.v5647.chatter.simulate('spider_b1', 'spider_b1', 50, 777)")
    CH['뽑기 시뮬(spider_b1 50회) — 이린↔세아 응답 교대 · 연속 중복 0'] = {'pass': sim_spider.get('dupId') == 0 and sim_spider.get('dupSpeaker') == 0 and sim_spider.get('uniqueIds') == 2 and sim_spider.get('seaN', 0) >= 5, 'detail': {k: sim_spider.get(k) for k in ['poolN', 'n', 'dupId', 'dupSpeaker', 'seaN', 'seaPct', 'hist']}}

    # 자동 발화 — 끝없는 대교
    A("window.__JIU3D__.v5647.chatter.resetLog()")
    A("window.__JIU3D__.switchMap('bridge', {force:true})"); s.pg.wait_for_timeout(2800)
    loc1 = A("window.__JIU3D__.v5647.chatter.info()")
    A("window.__JIU3D__.v5647.chatter.setParams({gapMs:1500, firstDelayMs:500, quietMs:2500, visitMax:6, stripMs:4600})")
    n_target = 4
    for _ in range(40):
        ci = A("window.__JIU3D__.v5647.chatter.info()")
        if ci.get('n', 0) >= n_target: break
        s.pg.wait_for_timeout(500)
    ci = A("window.__JIU3D__.v5647.chatter.info()")
    lg = ci.get('log') or []
    ids = [x['id'] for x in lg]
    sps = [x['speakerType'] if x['speakerType'] == 'sea' else x['speakerKey'] if 'speakerKey' in x else x['speaker'] for x in lg]
    consec_id = sum(1 for i in range(1, len(ids)) if ids[i] == ids[i - 1])
    consec_sp = sum(1 for i in range(1, len(sps)) if sps[i] == sps[i - 1])
    CH['자동 발화(끝없는 대교 · 실전투) — 장판 active 시 4줄 이상 자동 출력 · 연속 같은 줄 0 · 연속 같은 화자 0 · 2줄 전부'] = {
        'pass': loc1.get('auraOn') is True and loc1.get('zoneId') == 'br_west' and loc1.get('poolN') == 2 and ci.get('n', 0) >= 4 and consec_id == 0 and consec_sp == 0 and set(ids) == {'sc_08', 'sc_09'} and ci.get('errors') == 0,
        'detail': {'auraOn': loc1.get('auraOn'), 'zone': loc1.get('zoneId'), 'n': ci.get('n'), 'ids': ids, 'speakers': sps, 'consec_id': consec_id, 'consec_sp': consec_sp, 'errors': ci.get('errors')}}
    # 스트립 DOM
    strip = ci.get('strip') or {}
    CH['화면 「동료 대화」 스트립 — 표시 중 · 마지막 줄 텍스트 일치 · 화면 안(rect)'] = {
        'pass': strip.get('exists') is True and strip.get('on') is True and strip.get('opacity') == '1' and bool(lg) and lg[-1]['text'] in (strip.get('text') or '') and lg[-1]['speaker'] in (strip.get('text') or '') and strip.get('rect', [0, 0])[0] >= 0 and strip.get('rect', [0, 0])[1] > 0,
        'detail': {'strip': strip, 'lastId': lg[-1]['id'] if lg else None}}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_bridge_chatter_strip.png'))
    # 스토리 타임라인(대화) 첫 기록
    story = A("window.__JIU3D__.v5647.chatter.storyTail(8)")
    seen = A("window.__JIU3D__.v5647.chatter.seenIds()")
    CH['대화 타임라인 첫 기록 — 처음 본 줄 1회 pushStory(talk) · save.v5647Chatter.seen · 재등장 시 중복 push 0'] = {
        'pass': ci.get('storyNew', 0) >= 2 and ci.get('storyPushed', 0) == ci.get('storyNew', -1) and len(seen) >= 2 and any('엘린 — ' in (x.get('text') or '') for x in story) and any('검성 — ' in (x.get('text') or '') for x in story) and all(len(x.get('actors') or []) == 1 for x in story),
        'detail': {'storyNew': ci.get('storyNew'), 'storyPushed': ci.get('storyPushed'), 'seen': seen, 'storyTail': story}}
    # 6회 중복 재등장(같은 장소 재방문) — seen 줄은 다시 push 안 됨
    A("window.__JIU3D__.v5647.chatter.setParams({gapMs:1200, firstDelayMs:400, quietMs:2000, visitMax:6, stripMs:4600})")
    s.pg.wait_for_timeout(8000)
    ci2 = A("window.__JIU3D__.v5647.chatter.info()")
    CH['중복 0 — 재등장(같은 줄 반복)에도 타임라인 push 추가 0 · seen 2줄 그대로'] = {'pass': ci2.get('storyNew') == ci.get('storyNew') and len(A("window.__JIU3D__.v5647.chatter.seenIds()")) == len(seen) and ci2.get('n', 0) >= ci.get('n', 0) + 2, 'detail': {'n0': ci.get('n'), 'n1': ci2.get('n'), 'storyNew0': ci.get('storyNew'), 'storyNew1': ci2.get('storyNew')}}

    # ── 5) 세아 말풍선 — 백은의 성채 · 세아 줄 강제 출력 → 머리 위 3D 말풍선 DOM ──
    A("window.__JIU3D__.switchMap('silver_citadel', {force:true})"); s.pg.wait_for_timeout(2800)
    A("window.__JIU3D__.v5647.chatter.setParams({gapMs:9000, firstDelayMs:4000, quietMs:110000, visitMax:3, stripMs:4600})")
    rnow = A("window.__JIU3D__.v5647.chatter.now('sc_12')")
    s.pg.wait_for_timeout(450)
    bub = A("Array.from(document.querySelectorAll('#speechLayer .bubble.on')).map(b=>({t:b.textContent, tf:b.style.transform, r:(()=>{const q=b.getBoundingClientRect(); return [Math.round(q.left),Math.round(q.top),Math.round(q.width),Math.round(q.height)];})()}))")
    CH['세아 말풍선 — 파티에 있는 화자(세아 리더)는 머리 위 3D 말풍선 표시 (#speechLayer .bubble.on)'] = {
        'pass': bool(rnow.get('ok')) and rnow.get('rec', {}).get('bubbleUnit') == '세아' and any('이 성채에도 한때 봄이 머물렀겠죠' in b.get('t', '') and b.get('t', '').startswith('세아') for b in bub) and ci.get('errors') == 0,
        'detail': {'now': {'ok': rnow.get('ok'), 'bubbleUnit': rnow.get('rec', {}).get('bubbleUnit')}, 'bubbles': bub}}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_silver_sea_bubble.png'))
    # 미파티 화자(아린) → 말풍선 없음(스트립만) 확인
    rnow2 = A("window.__JIU3D__.v5647.chatter.now('sc_10')")
    s.pg.wait_for_timeout(400)
    CH['비파티 화자(아린) — 말풍선 없음(파티에 없음) · 스트립만 표시'] = {'pass': bool(rnow2.get('ok')) and rnow2.get('rec', {}).get('bubbleUnit') is None and '아린' in (A("document.getElementById('v5647Chat').textContent") or ''), 'detail': {'bubbleUnit': rnow2.get('rec', {}).get('bubbleUnit')}}

    # ── 6) 장판이 꺼졌을 때(세아 없음) → 대사 0 확인은 S2 대신 여기서 뷰 전환으로: closeup(감상)에서는 view!=='battle' → auraOn false ──
    A("window.__JIU3D__.setView('closeup')"); s.pg.wait_for_timeout(900)
    off = A("window.__JIU3D__.v5647.chatter.auraOn()")
    ci3 = A("window.__JIU3D__.v5647.chatter.info()")
    A("window.__JIU3D__.setView('battle')"); s.pg.wait_for_timeout(600)
    CH['조건 밖(감상 closeup 뷰) — auraOn false · 자동 발화 정지(arena 0)'] = {'pass': off is False, 'detail': {'auraOnCloseup': off, 'view': ci3.get('view')}}

    RES['S1d'] = {'errs': s.errs[:8], 'bad': s.bad[:8], 'n_errs': len(s.errs), 'n_bad': len(s.bad)}
    CH['S1d 콘솔 오류 0 · __errors 0 · 404 0'] = {'pass': len(s.errs) == 0 and len(s.bad) == 0 and A("(window.__errors||[]).length") == 0, 'detail': {'errs': s.errs[:4], 'bad': s.bad[:4], 'jsErrors': A("(window.__errors||[]).slice(0,4)")}}
    s.close()


def run_s2(pw):
    # 새 컨텍스트(빈 localStorage) — 실제 사용자 경로: 설정 → [성녀 세아로 새 게임 시작] → 확인 → 새로고침 → 부팅
    s = Session(pw, port=PORT)
    s.boot('v5647local2')
    A = lambda js, arg=None: s.ev(js, arg)
    li0 = A("window.__JIU3D__.v5647.leader.info()")
    CH = P
    CH['S2 시작 — 새 세이브 기본 리더 = 검성 (v5.6.26 유지)'] = {'pass': li0.get('key') == 'sword_saint_v4' and li0.get('name') == '검성' and li0.get('first') is True, 'detail': {'key': li0.get('key'), 'name': li0.get('name')}}
    A("window.__JIU3D__.openSheet('settings')"); s.pg.wait_for_timeout(600)
    s.pg.click('#btnSeaNewGame'); s.pg.wait_for_timeout(500)
    chk_t = A("document.getElementById('confirmTitle').textContent")
    chk_d = A("document.getElementById('confirmDesc').textContent")
    CH['[성녀 세아로 새 게임 시작] 확인 모달 — 백업·가챠 무변경 안내'] = {'pass': A("document.getElementById('confirmModal').classList.contains('open')") and '성녀 세아로 새 게임' in chk_t and 'jiu3d_v5_save_prev' in chk_d and '가챠 확률' in chk_d, 'detail': chk_t}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_confirm_sea_newgame.png'))
    try:
        s.pg.click('#btnConfirmOk')
    except Exception:
        pass
    s.pg.wait_for_timeout(3500)
    s.pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    saved = A("(()=>{const j=JSON.parse(localStorage.getItem('jiu3d_v5_save')); const prev=localStorage.getItem('jiu3d_v5_save_prev'); return {owned:j.owned.map(c=>({key:c.key,name:c.name,lv:c.lv,first:c.first,title:c.title,job:c.job,trait:c.trait,id:c.id,grade:c.grade,sex:c.sex,cm:c.cm})), party:j.party, start:j.v5647StartLeader||null, prev:!!prev, prevLeader: prev ? (JSON.parse(prev).owned||[]).map(c=>c.key) : null, name:j.name, tickets:j.tickets, ticketsG:j.ticketsG};})()")
    CH['새 게임 저장 — owned 1명 = sea 세아 Lv.1 first · 직전 저장 prev 백업 · v5647StartLeader sea'] = {
        'pass': len(saved['owned']) == 1 and saved['owned'][0]['key'] == 'sea' and saved['owned'][0]['name'] == '세아' and saved['owned'][0]['lv'] == 1 and saved['owned'][0]['first'] is True and saved['owned'][0]['id'] == 'karina'
        and saved['start'] == 'sea' and saved['prev'] is True and saved['party'] == [], 'detail': saved}
    # 부팅 계속 — 이름 입력 → 시작 → 예고편 스킵
    s.pg.evaluate('(n)=>window.__JIU3D__.enterGame(n)', '세아테스트')
    s.pg.wait_for_timeout(500)
    if s.pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        s.pg.click('#btnNameStart')
    s.pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    s.pg.wait_for_timeout(900)
    for _ in range(30):
        stt = s.pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'):
            s.pg.evaluate('window.__JIU3D__.debugTrailerSkip()'); s.pg.wait_for_timeout(250); continue
        if stt.get('playing'):
            break
        s.pg.wait_for_timeout(150)
    s.pg.wait_for_timeout(500)
    for _ in range(10):
        if not s.pg.evaluate('window.__JIU3D__.trailerInfo().open'):
            break
        s.pg.evaluate('window.__JIU3D__.debugTrailerSkip()'); s.pg.wait_for_timeout(250)
    s.pg.wait_for_timeout(1500)
    li = A("window.__JIU3D__.v5647.leader.info()")
    CH['S2 부팅 완료 — 세아가 리더로 스폰 (unit kind sea · isLeader · rig · 부유 성서 · 성역 장판 active · 런타임 무기 0)'] = {
        'pass': li.get('key') == 'sea' and li.get('name') == '세아' and li.get('lv') == 1 and li.get('first') is True and li.get('startLeaderSaved') == 'sea'
        and bool(li.get('unit')) and li['unit'].get('kind') == 'sea' and li['unit'].get('isLeader') is True and li['unit'].get('rig') is True and li['unit'].get('holyBook') is True and li['unit'].get('alive') is True and li['unit'].get('weapons') == 0
        and li['aura'].get('visible') is True and li['aura'].get('active') is True and li.get('partyLen') == 1 and li.get('ownedN') == 1, 'detail': li}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_sea_newgame_start.png'))
    # 가챠 밸런스 무변경
    hr = A("window.__JIU3D__.v5645.hiddenRolls(400)")
    gi = A("window.__JIU3D__.v5645.info().gacha")
    bj = open(HERE + '/index_v5646_BEFORE.html', encoding='utf-8').read()
    m = re.search(r"hidden:\s*\{[^}]*prob:\s*([0-9.]+)", bj)
    want_prob = float(m.group(1)) if m else None
    CH['가챠 밸런스 무변경 — hidden 400회 추첨에 sea 0회 · 세이렌/검성만 · 확률표 원문과 동일'] = {
        'pass': hr.get('seaCount') == 0 and set(hr.get('keys', {}).keys()) <= {'seiren', 'sword_saint_v4'} and len(hr.get('keys', {})) == 2 and all(v > 0 for v in hr.get('keys', {}).values())
        and gi.get('seaInNamedDefs') is False and want_prob is not None and abs(float(gi.get('hiddenProb', -1)) - want_prob) < 1e-9 and gi.get('ratesNormal') is not None,
        'detail': {'rolls': hr, 'hiddenProb': gi.get('hiddenProb'), 'want': want_prob, 'seaInNamedDefs': gi.get('seaInNamedDefs'), 'ratesNormal': gi.get('ratesNormal')}}
    # 세아 리더 실전투(기본 공격) — 섬에서 자동사냥 켜고 잠깐 관찰
    A("window.__JIU3D__.v5644.tpUV(0.50, 0.60)"); s.pg.wait_for_timeout(800)
    A("window.__JIU3D__.debugSpawnAtOffset('slime', 1.8, 0.2)"); s.pg.wait_for_timeout(300)
    A("window.__JIU3D__.setAuto && window.__JIU3D__.setAuto(true)")
    got_dmg = False; obs = None
    for _ in range(36):
        s.pg.wait_for_timeout(700)
        d = A("window.__JIU3D__.state.lastV5646SeaDmg || null")
        if d:
            got_dmg = True; obs = d; break
        if _ == 3: A("window.__JIU3D__.debugSpawnAtOffset('slime', 1.6, 0.0)")
    kills = A("(window.__JIU3D__.getStats().kills||0)")
    CH['세아 리더 실전투 — 자동사냥에서 세아가 직접 공격(패시브 ×1.15 적용 기록) · 오류 0'] = {'pass': got_dmg and bool(obs) and float(obs.get('basicMul') or 0) == 1.15, 'detail': {'lastSeaDmg': obs, 'kills': kills}}
    A("window.__JIU3D__.setAuto && window.__JIU3D__.setAuto(false)")
    # 대사: 섬(대사 없음)에서는 0줄 · 말풍선 없음
    s.pg.wait_for_timeout(1200)
    ci = A("window.__JIU3D__.v5647.chatter.info()")
    CH['태초의 섬(대사 없는 장소) — poolN 0 · 자동 발화 0 · 오류 0 (조용히 대기)'] = {'pass': ci.get('map') == 'island' and ci.get('poolN') == 0 and ci.get('n', 0) == 0 and ci.get('errors') == 0 and ci.get('auraOn') is True, 'detail': {k: ci.get(k) for k in ['map', 'zoneId', 'poolN', 'n', 'errors', 'auraOn']}}
    # 끝없는 대교로 이동해 세아 리더 상태에서 자동 대화 1회 확인 + 캡처
    A("window.__JIU3D__.switchMap('bridge', {force:true})"); s.pg.wait_for_timeout(2800)
    A("window.__JIU3D__.v5647.chatter.setParams({gapMs:1500, firstDelayMs:400, quietMs:2500, visitMax:4, stripMs:6000})")
    for _ in range(30):
        ci = A("window.__JIU3D__.v5647.chatter.info()")
        if ci.get('n', 0) >= 2:
            break
        s.pg.wait_for_timeout(500)
    ci = A("window.__JIU3D__.v5647.chatter.info()")
    CH['S2 세아 리더 + 끝없는 대교 — 자동 동료 대화 2줄 이상 · 스트립 표시 · 오류 0'] = {'pass': ci.get('n', 0) >= 2 and ci.get('errors') == 0 and (ci.get('strip') or {}).get('on') is True, 'detail': {k: ci.get(k) for k in ['n', 'errors', 'map', 'zoneId', 'poolN']}}
    s.pg.screenshot(path=os.path.join(HERE, 'shot_sea_newgame_bridge.png'))

    # ── S2 끝 — ③ 백은의 성채 NPC 4명 실기동 + 접지 스크린샷 ──
    A("window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);")
    A("window.__JIU3D__.switchMap('silver_citadel', {force:true})"); s.pg.wait_for_timeout(3200)
    rn = A("window.__JIU3D__.v5630.npcs()") or []
    rn_isl = A("window.__JIU3D__.v5630.npcDefs('talking_island')") or []
    rn_cit = A("window.__JIU3D__.v5630.npcDefs('silver_citadel')") or []
    CH['③ 백은의 성채 NPC 실기동 — 4명(물약 엘레나 · 스킬북 비비안 · 주문서 이린(irin) · 무기 마르쿠스) · 아린 NPC 0 · ① 태초 3인(주문서 없음)'] = {
        'pass': len(rn) == 4 and [n.get('role') for n in rn] == ['potion', 'skillbook', 'scroll', 'weapon'] and rn[2].get('name') == '이린' and rn[2].get('kind') == 'irin' and rn[2].get('substitute') is False and all(n.get('modelKey') != 'arin' for n in rn)
        and len(rn_isl) == 3 and all(n.get('shopType') != 'scroll' for n in rn_isl) and len(rn_cit) == 4 and rn_cit[2].get('modelKey') == 'irin',
        'detail': {'citadel': [(n.get('id'), n.get('role'), n.get('name'), n.get('kind'), n.get('x'), n.get('z')) for n in rn], 'islandDefs': [(n.get('role'), n.get('name')) for n in rn_isl]}}
    A("window.__JIU3D__.v5644.tpUV(0.3700, 0.4600)"); s.pg.wait_for_timeout(1500)
    s.pg.wait_for_timeout(5200)
    s.pg.screenshot(path=os.path.join(HERE, 'shot_npc_silver_market_after.png'))
    A("window.__JIU3D__.v5644.tpUV(0.3540, 0.4600)"); s.pg.wait_for_timeout(1500)
    s.pg.wait_for_timeout(5200)
    s.pg.screenshot(path=os.path.join(HERE, 'shot_npc_silver_bluehouse_after.png'))
    A("window.__JIU3D__.v5644.tpUV(0.6109, 0.4550)"); s.pg.wait_for_timeout(1500)
    s.pg.wait_for_timeout(5200)
    s.pg.screenshot(path=os.path.join(HERE, 'shot_npc_silver_forge_after.png'))
    RES['S2'] = {'errs': s.errs[:8], 'bad': s.bad[:8], 'n_errs': len(s.errs), 'n_bad': len(s.bad)}
    CH['S2 콘솔 오류 0 · __errors 0 · 404 0'] = {'pass': len(s.errs) == 0 and len(s.bad) == 0 and A("(window.__errors||[]).length") == 0, 'detail': {'errs': s.errs[:4], 'bad': s.bad[:4], 'jsErrors': A("(window.__errors||[]).slice(0,4)")}}
    s.close()


def main():
    part = (sys.argv[1] if len(sys.argv) > 1 else 'all').lower()
    out_p = HERE + '/verify_local_v5647.json'
    global P
    if part != 'all' and os.path.exists(out_p):
        _prev = json.load(open(out_p, encoding='utf-8'))
        RES.clear(); RES.update(_prev)
        RES['checks'] = dict((_prev.get('checks') or {}))
        P = RES['checks']
    srv = start_server(PORT)
    if part in ('all', 'static', 's1a'):
        static_checks()
    with sync_playwright() as pw:
        if part in ('all', 's1a'):
            run_s1a(pw)
        if part in ('all', 's1b'):
            run_s1b(pw)
        if part in ('all', 's1c'):
            run_s1c(pw)
        if part in ('all', 's1c2'):
            run_s1c2(pw)
        if part in ('all', 's1d'):
            run_s1d(pw)
        if part in ('all', 's2'):
            run_s2(pw)
    npass = sum(1 for v in P.values() if v['pass'])
    RES['summary'] = {'pass': npass, 'total': len(P), 'failed': [k for k, v in P.items() if not v['pass']]}
    RES['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
    json.dump(RES, open(out_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n== SUMMARY %d/%d ==' % (npass, len(P)))
    for k in RES['summary']['failed']:
        print('  FAILED:', k)
    try:
        srv.shutdown()
    except Exception:
        pass


if __name__ == '__main__':
    main()
