#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.47 라이브(Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import sys, os, json, time, urllib.request, hashlib
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = os.path.dirname(os.path.abspath(__file__))
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


def http(url):
    try:
        with urllib.request.urlopen(url, timeout=25) as r:
            b = r.read(); return r.status, b
    except Exception as e:
        return 0, str(e).encode()[:80]


def main():
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
    P = res['checks']

    def chk(name, ok, detail=None):
        P[name] = {'pass': bool(ok), 'detail': detail}
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:260]))

    # ── HTTP: 배포 정본 = 로컬 해시 ──
    st, body = http(LIVE + 'index.html?ts=' + str(int(time.time())))
    html = body.decode('utf-8', 'ignore') if st == 200 else ''
    chk('라이브 index.html HTTP 200 · v5.6.47 · ?v=5646 잔존 0 · town_npcs_data.js?v=5647 연결', st == 200 and 'v5.6.47' in html and '?v=5646' not in html and 'assets/town_npcs_data.js?v=5647' in html and html.count('?v=5647') >= 60, {'status': st, 'bytes': len(body), 'v5647': html.count('?v=5647')})
    for nm, path, want16, want_bytes in [
            ('sea_cherry_chatter_20.json', 'assets/story_v5647/sea_cherry_chatter_20.json?v=5647', 'd9667c28786b461c', 26836),
            ('town_npcs_data.js', 'assets/town_npcs_data.js?v=5647', '1d8eb532830bd4ac', 27934),
            ('sea_sanctuary_aura.webp(회귀)', 'assets/vfx/sea_sanctuary_aura.webp?v=5647', '9cae5e570b4cc4f4', None)]:
        st, body = http(LIVE + path)
        h16 = hashlib.sha256(body).hexdigest()[:16] if st == 200 else None
        chk('라이브 HTTP 200 ' + nm + ' — 로컬과 sha 일치', st == 200 and h16 == want16 and (want_bytes is None or len(body) == want_bytes), {'status': st, 'bytes': len(body) if st == 200 else None, 'sha16': h16})
    st, body = http(LIVE + 'assets/town_npcs_data.js?v=5647')
    tjs = body.decode('utf-8', 'ignore') if st == 200 else ''
    chk('라이브 town_npcs_data.js — ① 주문서 상인 제거 · ③ 주문서 상인 이린(irin) · 새 좌표 524,331·428,331·548,331·821,332', 'ti_scroll' not in tjs and "name: '이린', nameplate: '주문서 상인 이린'" in tjs and "modelKey: 'irin'" in tjs and 'x: 524, y: 331' in tjs and 'x: 428, y: 331' in tjs and 'x: 548, y: 331' in tjs and 'x: 821, y: 332' in tjs, {'len': len(tjs)})

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=GL)
        ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        pg = ctx.new_page()
        errs = []; bad = []
        pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[:120]}') if r.status >= 400 else None)
        pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        ev = lambda js: pg.evaluate(js)
        ev("(n)=>window.__JIU3D__.enterGame(n)" if False else "window.__JIU3D__.enterGame('v5647live')")
        pg.wait_for_timeout(500)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        try:
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        except Exception:
            pass
        pg.wait_for_timeout(900)
        for _ in range(40):
            stt = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
            if stt.get('open'):
                ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
            if stt.get('playing'): break
            pg.wait_for_timeout(150)
        for _ in range(40):
            tv = ev("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
            if not tv: break
            try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
            except Exception: pass
            pg.wait_for_timeout(250)
        ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(600)
        title = ev("document.title"); badge = ev("(document.querySelector('.hud-badge')||{}).textContent||''")
        chk('라이브 title/badge = v5.6.47', 'v5.6.47' in title and 'v5.6.47' in badge, {'title': title, 'badge': badge})
        bal = ev("window.__JIU3D__.v5647.balance()")
        chk('라이브 밸런스 — 🔥 화염 1.75(0.583/s) · 🌑 어둠 30초(66.7%) · 카리나×어둠 DEF -3·20초(flat 2.4) · ✨ 신성 30초 대칭', abs(bal.get('fireCoef', 0) - 1.75) < 1e-9 and abs(bal.get('firePerSec', 0) - 0.583) < 1e-6 and bal.get('darkCdSec') == 30 and abs(bal.get('darkUptimePct', 0) - 66.7) < 0.05 and bal.get('karinaDarkDefAmt') == 3 and bal.get('karinaDarkDefSec') == 20 and abs(bal.get('defDownFlat', 0) - 2.4) < 1e-9, bal)
        # 무기 — 갤러리 4인 스킵 + 대조 2인 유지
        PROBE = """async (k) => {
  const A = window.__JIU3D__; const out = {};
  try { A.selectGalleryChar(k); } catch(e) { out.selErr = String(e); }
  try { await A.loadKey(k); } catch(e) { out.loadErr = String(e); }
  for (let i = 0; i < 80 && !A.state.loaded[k]; i++) await new Promise(r => setTimeout(r, 250));
  A.selectGalleryChar(k); await new Promise(r => setTimeout(r, 900));
  try { out.w = A.v5647.weapon(k); } catch(e) { out.wErr = String(e); }
  try { const wp = A.weaponProbe(k); out.count = wp.count; out.assets = (wp.weapons||[]).map(x=>x.asset+':'+x.bone); } catch(e) { out.wpErr = String(e); }
  return out;
}"""
        wres = {}
        for k in ['karina', 'rowen', 'serena', 'morgas', 'sword_saint_v4', 'arin']:
            r = pg.evaluate(PROBE, k); w = r.get('w') or {}
            wres[k] = {'count': r.get('count'), 'skipped': w.get('skipped'), 'rootMark': w.get('rootMark'), 'rightHandCount': w.get('rightHandCount'), 'socketNodes': w.get('socketNodes'), 'assets': r.get('assets'), 'baked': w.get('baked'), 'skipLabel': w.get('skipLabel')}
        chk('라이브 무기 완치 — 카리나·로웬·세레나·모르가스 런타임 무기 count 0 · RightHand 0 · 소켓 0 · skipped true · __baked__', all(wres[k]['count'] == 0 and wres[k]['rightHandCount'] == 0 and wres[k]['socketNodes'] == 0 and wres[k]['skipped'] is True and wres[k]['rootMark'] == '__baked__' and wres[k]['baked'] is True for k in ['karina', 'rowen', 'serena', 'morgas']), {k: {x: wres[k][x] for x in ('count', 'skipped', 'rootMark', 'socketNodes', 'skipLabel')} for k in ['karina', 'rowen', 'serena', 'morgas']})
        chk('라이브 무기 회귀 — 비내장 2종 유지 (검성 태도 odachi ×1 · 아린 지팡이 staff ×1)', wres['sword_saint_v4']['count'] == 1 and wres['sword_saint_v4']['assets'] == ['odachi:RightHand'] and wres['arin']['count'] == 1 and wres['arin']['assets'] == ['staff:RightHand'], {'sword_saint_v4': wres['sword_saint_v4'], 'arin': wres['arin']})
        ev("window.__JIU3D__.setView('battle')"); pg.wait_for_timeout(800)
        # ③ 백은의 성채 NPC 실기동
        ev("window.__JIU3D__.switchMap('silver_citadel', {force:true})"); pg.wait_for_timeout(3200)
        rn = ev("window.__JIU3D__.v5630.npcs()") or []
        isl = ev("window.__JIU3D__.v5630.npcDefs('talking_island')") or []
        cit = ev("window.__JIU3D__.v5630.npcDefs('silver_citadel')") or []
        chk('라이브 ③ 백은의 성채 NPC 4명 — 물약 엘레나 · 스킬북 비비안 · 주문서 이린(irin) · 무기 마르쿠스 · ① 태초 3인(주문서 0)', len(rn) == 4 and [n.get('role') for n in rn] == ['potion', 'skillbook', 'scroll', 'weapon'] and rn[2].get('name') == '이린' and rn[2].get('kind') == 'irin' and all(n.get('modelKey') != 'arin' for n in rn) and len(isl) == 3 and all(n.get('shopType') != 'scroll' for n in isl) and len(cit) == 4, {'citadel': [(n.get('role'), n.get('name'), n.get('kind')) for n in rn], 'island': [(n.get('name')) for n in isl]})
        ev("window.__JIU3D__.v5644.tpUV(0.3700, 0.4600)"); pg.wait_for_timeout(1500); pg.wait_for_timeout(4200)
        pg.screenshot(path=os.path.join(OUT, 'live_npc_silver_market.png'))
        # 세아 리더 — 실제 설정 버튼 경로
        ev("window.__JIU3D__.openSheet('settings')"); pg.wait_for_timeout(700)
        has_btn = ev("!!document.getElementById('btnSeaLeader') && !!document.getElementById('btnSeaNewGame')")
        pg.click('#btnSeaLeader'); pg.wait_for_timeout(500)
        ctitle = ev("document.getElementById('confirmTitle').textContent")
        pg.click('#btnConfirmOk')
        li = {}
        for _ in range(60):
            li = ev("window.__JIU3D__.v5647.leader.info()")
            if li.get('key') == 'sea' and li.get('loadedSea') and li.get('unit') and li['unit'].get('rig'): break
            pg.wait_for_timeout(500)
        pg.wait_for_timeout(1000)
        li = ev("window.__JIU3D__.v5647.leader.info()")
        chk('라이브 세아 리더 체험 — 설정 버튼 2개 → 확인 모달 → 리더 세아(key sea · Lv 유지 · 부유 성서 · 성역 장판 active · 런타임 무기 0)', has_btn and '성녀 세아로' in (ctitle or '') and li.get('key') == 'sea' and li.get('name') == '세아' and bool(li.get('unit')) and li['unit'].get('kind') == 'sea' and li['unit'].get('holyBook') is True and li['unit'].get('weapons') == 0 and li['aura'].get('active') is True and li['aura'].get('visible') is True, {'confirm': ctitle, 'leader': {k: li.get(k) for k in ('key', 'name', 'lv', 'aura')}, 'unit': li.get('unit')})
        pg.screenshot(path=os.path.join(OUT, 'live_sea_leader_silver.png'))
        ci = ev("window.__JIU3D__.v5647.chatter.ensure()")
        chk('라이브 세아 대사팩 로드 — 20줄 · 맵 10 · 구역 16 · 오류 0', ci.get('loaded') is True and ci.get('lines') == 20 and len(ci.get('maps') or []) == 10 and ci.get('zones') == 16 and not ci.get('err'), {k: ci.get(k) for k in ('loaded', 'lines', 'maps', 'zones', 'err')})
        ev("window.__JIU3D__.v5647.chatter.resetLog()")
        ev("window.__JIU3D__.switchMap('bridge', {force:true})"); pg.wait_for_timeout(2800)
        ev("window.__JIU3D__.v5647.chatter.setParams({gapMs:1500, firstDelayMs:500, quietMs:2500, visitMax:6, stripMs:4600})")
        for _ in range(30):
            ci = ev("window.__JIU3D__.v5647.chatter.info()")
            if ci.get('n', 0) >= 3: break
            pg.wait_for_timeout(500)
        ci = ev("window.__JIU3D__.v5647.chatter.info()")
        lg = ci.get('log') or []; ids = [x['id'] for x in lg]
        consec = sum(1 for i in range(1, len(ids)) if ids[i] == ids[i - 1])
        chk('라이브 자동 발화(끝없는 대교) — 벚꽃 성역 active 시 3줄↑ · 연속 같은 줄 0 · 오류 0 · 스트립 표시', ci.get('n', 0) >= 3 and consec == 0 and ci.get('errors') == 0 and (ci.get('strip') or {}).get('on') is True, {'n': ci.get('n'), 'ids': ids[:8], 'consec': consec, 'strip': (ci.get('strip') or {}).get('text', '')[:80], 'errors': ci.get('errors')})
        pg.screenshot(path=os.path.join(OUT, 'live_chatter_bridge.png'))
        js_errs = ev("(window.__errors||[]).slice(0,6)")
        chk('라이브 콘솔 오류 0 · __errors 0 · 404 0', len(errs) == 0 and len(bad) == 0 and len(js_errs) == 0, {'errs': errs[:4], 'bad': bad[:4], 'jsErrors': js_errs})
        res['errs'] = errs[:6]; res['bad'] = bad[:6]
        try: br.close()
        except Exception: pass

    npass = sum(1 for v in P.values() if v['pass'])
    res['summary'] = {'pass': npass, 'total': len(P), 'failed': [k for k, v in P.items() if not v['pass']]}
    json.dump(res, open(os.path.join(OUT, 'live_check_v5647.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n== LIVE SUMMARY %d/%d ==' % (npass, len(P)))
    for k in res['summary']['failed']:
        print('  FAILED:', k)


if __name__ == '__main__':
    main()
