#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 라이브(Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/."""
import sys, os, json, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5644 import Session, ROOT
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
OUT = os.path.dirname(os.path.abspath(__file__))


def http(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            b = r.read(); return r.status, len(b)
    except Exception as e:
        return 0, str(e)[:80]


def main():
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
    P = res['checks']
    def chk(name, ok, detail=None):
        P[name] = {'pass': bool(ok), 'detail': detail}
        print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:280]))

    for nm, path in [('index', ''), ('ba_saint_slash', 'assets/vfx/saint_slash_sheet_4x4.webp?v=5644'), ('island_road_cost', 'assets/island_road_cost_v5644.js?v=5644'),
                     ('scroll_jewel', 'assets/icons/scroll_jewel_256.webp?v=5644'), ('bridge_mask', 'assets/maps/bridge_v1/walkable_mask.png?v=5644'), ('island_tile_r9c10', 'assets/maps/island_v2/tile_r9_c10.webp')]:
        st, ln = http(LIVE + path)
        chk('HTTP 200 ' + nm, st == 200, {'status': st, 'bytes': ln})

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        pg = ctx.new_page()
        errs = []; bad = []
        pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[:120]}') if r.status >= 400 else None)
        s = Session.__new__(Session); s.pg = pg; s.errs = errs; s.bad = bad
        try:
            pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
            pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", 'v5644live')
            pg.wait_for_timeout(500)
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                pg.click('#btnNameStart')
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(900)
            for _ in range(30):
                st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if st.get('open'):
                    pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
                if st.get('playing'): break
                pg.wait_for_timeout(150)
            for _ in range(40):
                tv = pg.evaluate("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
                if not tv: break
                try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
                except Exception: pass
                pg.wait_for_timeout(250)
            pg.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
            pg.wait_for_timeout(600)
            tv2 = pg.evaluate("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
            if tv2:
                try: pg.click('#trailerSkip', timeout=3000)
                except Exception: pass
                pg.wait_for_timeout(500)
            info = s.ev("window.__JIU3D__.v5644.info()")
            chk('라이브 title/badge v5.6.44', 'v5.6.44' in (info.get('title') or '') and info.get('badge') == '3D · v5.6.44', {'title': info.get('title'), 'badge': info.get('badge')})
            chk('라이브 MASK_SRC island/bridge 5644', info['maskVer'].get('island') == '5644' and info['maskVer'].get('bridge') == '5644', {k: info['maskVer'].get(k) for k in ('island', 'bridge')})

            # 파티 구성 + 스킬 토글 E2E
            r = s.ev("(()=>{const A=window.__JIU3D__; const b=A.debugMakeComp('epic','morgana'); A.debugSetParty(['karina', b.id]); return b;})()")
            pg.wait_for_timeout(1400)
            s.ev("(()=>{const A=window.__JIU3D__; for(let i=0;i<30;i++) A.debugLevelUp(1); A.v5644.tpUV(0.20,0.62); return true;})()")
            pg.wait_for_timeout(700)
            s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 1.0, 0)")
            pg.wait_for_timeout(300)
            pg.click('#msSkillGrid .ms-q[data-q="ss_flash_blade"]'); pg.wait_for_timeout(350)
            d1 = s.ev("window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
            e1 = next((x for x in d1 if x['q'] == 'ss_flash_blade'), {})
            f1 = s.ev("(()=>{const A=window.__JIU3D__; const L=A.v5644.party().find(u=>u.isLeader); return A.debugForceSkill(L.cid);})()")
            chk('라이브 스킬 탭 OFF — 표시(OFF 배지) + 자동 시전 차단', e1.get('auto') == 'off' and e1.get('offBadge') and not (f1 and f1.get('castSkill')), {'dom': e1, 'cast': f1})
            pg.click('#msSkillGrid .ms-q[data-q="ss_flash_blade"]'); pg.wait_for_timeout(350)
            d2 = s.ev("window.__JIU3D__.v5644.skillDom('#msSkillGrid')")
            e2 = next((x for x in d2 if x['q'] == 'ss_flash_blade'), {})
            s.ev("window.__JIU3D__.debugSpawnAtOffset('slime', 1.0, 0)")
            f2 = s.ev("(()=>{const A=window.__JIU3D__; const L=A.v5644.party().find(u=>u.isLeader); return A.debugForceSkill(L.cid);})()")
            chk('라이브 스킬 재탭 ON — 자동 시전 복귀', e2.get('auto') == 'on' and bool(f2 and f2.get('castSkill')), {'dom': e2, 'cast': f2})

            # 여정 바
            jb = s.ev("window.__JIU3D__.v5644.journeyBarDom()")
            chk('라이브 여정 바(미니맵 위 1줄 + ⚙)', bool(jb and jb.get('aboveMinimap') and jb.get('gear')), jb)
            # 평타 플립북 + 금색 아크 0
            p0 = s.ev("window.__JIU3D__.debugLeaderPoke(0)"); pg.wait_for_timeout(120)
            lb = s.ev("window.__JIU3D__.v5644.lastBa()")
            chk('라이브 검성 평타 = saint_slash 플립북', bool(lb and lb.get('kind') == 'saint_slash'), {'poke': p0, 'lastBa': lb})

            # 도로 비용 + 보스 하드어보이드 + navPath
            nv = s.ev("window.__JIU3D__.v5644.nav()")
            pth = s.ev("window.__JIU3D__.v5644.navPath(-22.54, 99.41, -15.02, 69.74)")
            chk('라이브 도로 비용/클리어런스/보스 999× + 스냅투로드 경로', bool(nv.get('cost') and nv.get('clr') and nv.get('hard', 0) > 1500 and pth.get('len', 0) > 2), {'nav': {k: nv.get(k) for k in ('cost', 'clr', 'hard')}, 'len': pth.get('len')})

            # bridge 동쪽 아크
            s.ev("window.__JIU3D__.switchMap('bridge', { force: true })"); pg.wait_for_timeout(2600)
            s.ev("(()=>{const A=window.__JIU3D__; A.state.v5625Travel=null; A.setAuto(false); return true;})()")
            tp = s.ev("window.__JIU3D__.v5644.tpUV(%f, %f)" % (3100 / 4224.0, 1616 / 2376.0)); pg.wait_for_timeout(400)
            pt = s.ev("window.__JIU3D__.v5644.party()")
            chk('라이브 bridge_v1 동쪽 아크 — 검성·모르가나 walk=1', bool(tp and tp.get('walk') == 1 and all(x.get('walk') == 1 for x in pt)), {'tp': tp, 'party': [(x['name'], x.get('walk')) for x in pt]})
            pg.screenshot(path=OUT + '/live_bridge_east_arc.png')

            # 2979 에메랄드 동굴 → 거미굴 B1
            for _lv in range(60):
                s.ev("window.__JIU3D__.debugLevelUp(1)")
            s.ev("window.__JIU3D__.switchMap('highway', { force: true })"); pg.wait_for_timeout(2400)
            s.ev("window.__JIU3D__.state.v5644CaveCd = 0; window.__JIU3D__.state.v5644CaveHitAt = 0")
            s.ev("window.__JIU3D__.v5644.tpUV(0.1255, 0.1180)"); pg.wait_for_timeout(2200)
            mnow = s.ev("window.__JIU3D__.v5644.mapNow()"); cv = s.ev("window.__JIU3D__.v5644.cave()")
            chk('라이브 2979 녹주석 수정 동굴 → 거미굴 B1 진입', mnow.get('map') == 'spider_b1' and bool(cv.get('last')), {'map': mnow.get('map'), 'last': cv.get('last')})
            pg.screenshot(path=OUT + '/live_spider_b1.png')

            we = s.ev("window.__errors || []")
            chk('라이브 내부 __errors 0', len(we) == 0, we[:4])
        except Exception as e:
            res['error'] = repr(e); print('EXC', repr(e))
        finally:
            chk('라이브 콘솔 오류 0', len(errs) == 0, errs[:3])
            chk('라이브 404 0', len(bad) == 0, bad[:3])
            json.dump(res, open(OUT + '/live_check_v5644.json', 'w'), ensure_ascii=False, indent=1)
            ctx.close(); br.close()
    passed = sum(1 for v in P.values() if v['pass'])
    print(f'\n== LIVE {passed}/{len(P)} PASS ==')
    return 0 if passed == len(P) else 1


if __name__ == '__main__':
    sys.exit(main())
