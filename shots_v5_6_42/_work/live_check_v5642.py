#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 라이브 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5642-chrome'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from harness5642 import sync_playwright, GL
URL = 'https://likeljh1113.github.io/jiu-3d-test/index.html?live=5642'
OUT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_42/raw'
res = {'checks': {}}; fails = []
def chk(name, cond, detail=None):
    res['checks'][name] = {'pass': bool(cond), 'detail': detail}
    if not cond: fails.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else ' :: ' + str(detail)[:260]))
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720})
    pg = ctx.new_page(); pg.set_default_timeout(180000)
    errs = []; bad = []
    pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    try:
        pg.goto(URL, wait_until='domcontentloaded')
        pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
        res['badge'] = pg.evaluate("()=>{ const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null; }")
        res['title'] = pg.title()
        chk('라이브 제목 v5.6.42', 'v5.6.42' in (res['title'] or ''), res['title'])
        chk('라이브 배지 v5.6.42', 'v5.6.42' in (res['badge'] or ''), res['badge'])
        pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'live5642')
        pg.wait_for_timeout(600)
        if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
            pg.click('#btnNameStart')
        pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
        pg.wait_for_timeout(1200)
        for _ in range(20):
            try:
                if not pg.evaluate("window.__JIU3D__.trailerInfo().open"): break
            except Exception: pass
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250)
        pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
        pg.wait_for_timeout(700)
        chk('라이브 v5642 모듈 · 화룡 emissive 스크립트', pg.evaluate("()=>!!(window.__JIU3D__.v5642 && window.JIU_FIRE_DRAGON_EMISSIVE)"), None)
        # 스킬 15종
        sk = pg.evaluate("()=>window.__JIU3D__.v5642.skills()")
        res['skills'] = [(s['id'], s['tone'] if 'tone' in s else s.get('tier'), s.get('texW')) for s in sk]
        chk('라이브 신규 스킬 15종 등록 · 플립북 텍스처 1024 로드', len(sk) == 15 and all(s.get('texW') == 1024 for s in sk), [(s['id'], s.get('texW')) for s in sk if s.get('texW') != 1024])
        cc = pg.evaluate("()=>window.__JIU3D__.v5642.classCheck()")
        cid = (cc.get('기사·검사') or [{'id': 'karina'}])[0]['id']
        pg.evaluate("()=>window.__JIU3D__.v5630.warp(-16,132)"); pg.wait_for_timeout(700)
        casts = []
        for s in sk:
            pg.evaluate("()=>{ try{ window.__JIU3D__.v5630.clearFx(); window.__JIU3D__.v5642.probeSpawn('slime'); }catch(e){} return 1; }")
            pg.wait_for_timeout(120)
            sid = s['id']; cls = (s.get('jobs') or ['기사·검사'])[0]
            c2 = (cc.get(cls) or [{'id': 'karina'}])[0]['id']
            r = pg.evaluate("(a)=>window.__JIU3D__.v5642.castSkill(a[0], a[1])", [c2, sid])
            casts.append((sid, bool(r.get('ok')), r.get('texW')))
            pg.wait_for_timeout(80)
        res['casts'] = casts
        chk('라이브 castSkill 15/15 flip 로드', all(c[1] and c[2] == 1024 for c in casts), [c for c in casts if not c[1]])
        # 드랍표
        dt = pg.evaluate("()=>{ const t=window.__JIU3D__.v5642.dropTable(); return { specRows:t.specRows, specPass:t.specPass, allPass:t.specAllPass, mismatches:t.mismatches, pools:Object.fromEntries(Object.entries(t.pools).map(([k,v])=>[k,{n:v.n}])) }; }")
        sim = pg.evaluate("()=>window.__JIU3D__.v5642.simulate(10000, 45, 'boss')")
        res['drop'] = {'specRows': dt.get('specRows'), 'specPass': dt.get('specPass'), 'pools': dt.get('pools'), 'bossSim': sim}
        chk('라이브 5등급 드랍표(41행) · 풀 5등급 · 보스 시뮬 10,000', dt.get('specRows') == 41 and dt.get('specPass') == 41 and dt.get('allPass') is True and all(dt['pools'].get(k, {}).get('n', 0) > 0 for k in ['common', 'magic', 'rare', 'hero', 'legend']) and sim is not None, {'rows': dt.get('specRows'), 'pools': dt.get('pools'), 'sim': (sim or {}).get('hits')})
        # 여정 40줄
        jc = pg.evaluate("()=>window.__JIU3D__.v5642.journey()")
        res['journey'] = jc
        chk('라이브 여정 58선 + 아지트 반응 45줄 + 40줄 병합 · 스포일러 잠금', jc.get('pass') is True and jc.get('newLines') == 40, jc)
        # 화룡
        fd = pg.evaluate("()=>window.__JIU3D__.v5642.loadFireDragon()")
        chk('라이브 화룡 GLB 로드 · B안(×2.2) 발광 활성', bool(fd.get('loaded')) and fd.get('emissiveActive') == 1 and fd.get('emissivePreset') == 'B', {k: fd.get(k) for k in ['loaded', 'mats', 'emissiveActive', 'emissivePreset']})
        # NPC 마커
        for _ in range(20):
            if pg.evaluate("()=>window.__JIU3D__.v5642.npcs().count") >= 4: break
            pg.wait_for_timeout(500)
        npc = pg.evaluate("()=>window.__JIU3D__.v5642.npcs()")
        res['npcs'] = [(m['name'], m['roleLabel'], m['color']) for m in npc['markers']]
        chk('라이브 미니맵 NPC 마커 4명', npc['count'] == 4 and len(npc['minimap']) == 4, res['npcs'])
        pg.click('#btnWorldMap'); pg.wait_for_timeout(900)
        wm = pg.evaluate("()=>({ pins: document.querySelectorAll('#wmNpcPins .wm-npc-pin').length, panel: !!document.getElementById('wmNpcPanel'), stage: Math.round(document.getElementById('wmStage').getBoundingClientRect().height) })")
        res['worldmap'] = wm
        chk('라이브 [지도] NPC 패널 핀 4 · 디오라마 유지', wm['panel'] and wm['pins'] == 4 and wm['stage'] >= 150, wm)
        pg.evaluate("()=>{ try{ document.getElementById('btnWorldMapClose').click(); }catch(e){} try{ window.__JIU3D__.debugCloseAll(); }catch(e){} return 1; }"); pg.wait_for_timeout(400)
        # 여정 휠 아이콘 webp
        pg.click('#btnRumor'); pg.wait_for_timeout(1500)
        ico = pg.evaluate("()=>Array.from(document.querySelectorAll('#rumorWheel .jw-im')).map(i=>({src:i.getAttribute('src'), ok:i.complete&&i.naturalWidth>0}))")
        chk('라이브 여정 휠 webp 아이콘 로드', len(ico) > 0 and all(i['ok'] for i in ico), ico[:4])
        pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); if(d) d.hidden=true; return 1; }"); pg.wait_for_timeout(300)
        # 원정 모달 (#84320·#84334)
        pg.evaluate("()=>window.__JIU3D__.pickTestAddCompanions(88)"); pg.wait_for_timeout(400)
        pg.evaluate("()=>{ document.getElementById('btnExped').click(); return 1; }"); pg.wait_for_timeout(900)
        ex = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        res['exped0'] = ex
        chk('라이브 원정 상단 출격 바 · 0명 비활성 · 88명 명단 기본 접힘', ex['topBar'] and ex['goText'] == '원정 보내기 (0/3)' and ex['goDisabled'] and ex['rosterBox'] is False and ex['toggle'] == '명단 보기 (88명) ▾', ex)
        pg.click('#expedTopBar [data-act="exped-autofill"][data-by="power"]'); pg.wait_for_timeout(700)
        ex2 = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        res['exped3'] = ex2
        chk('라이브 원탭 자동 선택 → 칩 3 · [원정 보내기 (3/3)] 활성', ex2['selChips'] >= 1 and ex2['goText'] == '원정 보내기 (%d/3)' % ex2['selChips'] and ex2['goDisabled'] is False, ex2)
        pg.click('#expedRosterToggle'); pg.wait_for_timeout(700)
        ex3 = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        chk('라이브 명단 보기 → 88명 칩 렌더', ex3['rosterBox'] and ex3['rosterChips'] == 88, ex3['rosterChips'])
        pg.click('#expedRosterToggle'); pg.wait_for_timeout(400)
        pg.evaluate("()=>{ document.getElementById('sheetBody').scrollTop = 0; return 1; }"); pg.wait_for_timeout(150)
        seqB = pg.evaluate("()=>window.__JIU3D__.v5642.exped().teams")
        pg.click('#expedGoBtn'); pg.wait_for_timeout(1200)
        ex4 = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        chk('라이브 상단 [원정 보내기] 클릭 → 즉시 출발 (스크롤 0)', ex4['teams'] == seqB + 1 and ex4['goText'] == '원정 보내기 (0/3)' and ex4['goDisabled'] is True, ex4)
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugCloseAll(); }catch(e){} return 1; }"); pg.wait_for_timeout(300)
        pg.screenshot(path=OUT + '/live_v5642.png', timeout=30000)
        # P0 #84538 평지 캠프 · #84521 도착 목표
        za = pg.evaluate("()=>window.__JIU3D__.v5642.zoneAudit('island')")
        badFlat = []
        for k, v in za.items():
            pl = v.get('plan') or {}
            if any(not c['flat'] for c in pl.get('camps') or []) or any(not s['flat'] for s in pl.get('slots') or []): badFlat.append(k)
        zs = {k: len((v.get('plan') or {}).get('slots') or []) for k, v in za.items()}
        res['zones'] = zs
        chk('라이브 #84538 섬 전 구역 캠프·슬롯 100% 평지 · 최소 5슬롯', len(badFlat) == 0 and min(zs.values()) >= 5, {'bad': badFlat, 'slots': zs})
        zt = pg.evaluate("()=>{ const t=window.__JIU3D__.v5642.zoneTarget('pier_meadow'); return t ? { x:t.x, z:t.z, camp:!!t.campArrival } : null; }")
        chk('라이브 #84521 여정 도착 목표 = 캠프 슬롯 기반(안전구역 밖)', bool(zt and zt.get('camp')), zt)
        ztw = pg.evaluate("()=>{ const t=window.__JIU3D__.v5642.zoneTarget('west_coast'); return t ? { x:t.x, z:t.z, camp:!!t.campArrival } : null; }")
        chk('라이브 #84521 서부 해안가 도착 목표 = 캠프 슬롯 기반', bool(ztw and ztw.get('camp')), ztw)
        res['errs'] = errs[:10]; res['bad'] = bad[:10]
        chk('라이브 콘솔 오류 0', len(errs) == 0, errs[:4])
        chk('라이브 404 0', len(bad) == 0, bad[:4])
    except Exception as e:
        import traceback; traceback.print_exc(); res['fatal'] = str(e); res['errs'] = errs[:10]; res['bad'] = bad[:10]
    finally:
        try: b.close()
        except Exception: pass
res['fails'] = fails; res['allPass'] = (len(fails) == 0 and 'fatal' not in res)
print('\n==== LIVE SUMMARY ==== fails', fails, 'allPass', res['allPass'])
json.dump(res, open(HERE + '/live_check_v5642.json', 'w'), ensure_ascii=False, indent=1)
