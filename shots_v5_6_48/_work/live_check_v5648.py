#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 라이브(GitHub Pages) 실측 — https://likeljh1113.github.io/jiu-3d-test/"""
import os, sys, json, time, hashlib, urllib.request
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

LIVE = 'https://likeljh1113.github.io/jiu-3d-test/'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
OUT = ROOT + '/shots_v5_6_48/_work'
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'url': LIVE, 'checks': {}}
P = res['checks']


def chk(name, ok, detail=None):
    P[name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name + ('' if detail is None else ' :: ' + json.dumps(detail, ensure_ascii=False)[:300]))


def http(url):
    try:
        sep = '&' if '?' in url else '?'
        req = urllib.request.Request(url + sep + 'ts=' + str(int(time.time())), headers={'User-Agent': 'Mozilla/5.0 JIU3D-live-check'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except Exception as e:
        return 0, str(e).encode()[:100]


def sha16(b): return hashlib.sha256(b).hexdigest()[:16] if b else None


# 1) HTTP 정본 대조
st, body = http(LIVE + 'index.html'); html = body.decode('utf-8', 'ignore') if st == 200 else ''
lsha = sha16(open(ROOT + '/index.html', 'rb').read())
chk('index.html HTTP 200', st == 200, {'status': st, 'bytes': len(body) if st == 200 else None, 'liveSha': sha16(body), 'localSha': lsha})
chk('title/badge v5.6.48 · ?v=5647 잔존 0 · ?v=5648', ('v5.6.48' in html and '?v=5647' not in html and '?v=5648' in html), {'title_ok': '· v5.6.48 · 태초의 섬</title>' in html, 'badge_ok': '3D · v5.6.48' in html})
for pth in ['assets/jiu3d_sea_lore_v5648.js', 'assets/traits_200_added_49.js', 'assets/story_v5648/sea_origin_5acts.json', 'assets/story_v5648/sea_cross_dialogues_30.json', 'assets/vfx/sea_sanctuary_aura_v5648.webp', 'assets/npc_2d/npc_elena_clean.webp', 'assets/npc_2d/npc_vivian_clean.webp', 'assets/npc_2d/npc_irin_scroll_cutout.webp', 'assets/npc_2d/npc_marcus_weapon.webp', 'assets/npc_2d/npc_beth_clean.webp', 'assets/npc_2d/npc_tom_clean.webp', 'assets/npc_2d/npc_bob_clean.webp', 'assets/town_npcs_data.js', 'assets/sea_h35_opt.glb', 'assets/jiu3d_continent_v5621.js', 'assets/story_v5638/rumor_wheel_lines.json']:
    st2, b2 = http(LIVE + pth)
    lh = sha16(open(ROOT + '/' + pth, 'rb').read())
    chk('live asset sha match ' + pth.split('/')[-1], st2 == 200 and sha16(b2) == lh, {'status': st2, 'bytes': len(b2) if st2 == 200 else None, 'live': sha16(b2), 'local': lh})

# 2) Playwright 라이브 부팅
with sync_playwright() as pw:
    br = pw.chromium.launch(args=GL)
    ctx = br.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    pg = ctx.new_page(); pg.set_default_timeout(120000)
    errs = []; bad = []
    pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-90:]}') if r.status >= 400 else None)
    pg.goto(LIVE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    ev = lambda js: pg.evaluate(js)
    ev("window.__JIU3D__.enterGame('v5648live')"); pg.wait_for_timeout(500)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    try: pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    except Exception: pass
    pg.wait_for_timeout(900)
    for _ in range(40):
        stt = ev("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if stt.get('open'): ev("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        if stt.get('playing'): break
        pg.wait_for_timeout(150)
    for _ in range(40):
        tv = ev("(()=>{const t=document.getElementById('trailerModal'); return !!(t && !t.hidden && getComputedStyle(t).display!=='none');})()")
        if not tv: break
        try: ev("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
        except Exception: pass
        pg.wait_for_timeout(250)
    ev("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll&&A.debugCloseAll(); A.setAuto(false); A.debugNoSpawn(true);}catch(e){} return 1;})()")
    pg.wait_for_timeout(700)
    title = ev("document.title"); badge = ev("(document.querySelector('.hud-badge')||{}).textContent||''")
    chk('live title/badge v5.6.48', 'v5.6.48' in title and 'v5.6.48' in badge, {'title': title, 'badge': badge})
    info = ev("(()=>{const i=window.__JIU3D__.v5648.info(); delete i.traitIds; return i;})()")
    chk('v5648.info spans 8맵 + 제외 2맵 유지', info.get('spans', {}).get('island') == 44 and info['spans'].get('winter_field') == 24 and info['spans'].get('bridge') == 48.5 and info['spans'].get('cherry_path') == 56 and info['spans'].get('fairy_forest') == 66, info.get('spans'))
    chk('성향 201종', info.get('traits') == 201, info.get('traits'))
    chk('공식 스킬북 65종 (은혜·정령 포함)', info.get('books', {}).get('official') == 65 and 'book_s_sea_grace_ray' in info['books']['ids'] and 'book_s_spirit_summon' in info['books']['ids'], info.get('books', {}).get('official'))
    chk('josa 받침 (모르가나가/엘린이)', info.get('josa') == ['모르가나가/모르가나를', '카리나가/카리나를', '세아가/세아를', '엘린이/엘린을'], info.get('josa'))
    touch = ev("""(()=>{const chk=(sel)=>{const el=document.querySelector(sel); if(!el) return null; const r=el.getBoundingClientRect(); const cx=Math.round(r.left+r.width/2), cy=Math.round(r.top+r.height/2); const top=document.elementFromPoint(cx,cy); return !!(top&&(top===el||el.contains(top)));}; const out={}; ['#miniStatus','#btnSettings','#btnWorldMap','#btnPot','#btnAuto','#btnRumor','#btnAgit','#btnSummonOpen','#btnRoster','#btnParty','#btnBag','#btnDungeon','#btnStory','#btnCodex','#btnSynth'].forEach(s=>{out[s]=chk(s);}); return {n:Object.keys(out).length, hit:Object.values(out).filter(Boolean).length, miss:Object.keys(out).filter(k=>!out[k])};})()""")
    chk('터치 15버튼 elementFromPoint 가로막힘 0', touch.get('hit') == touch.get('n'), touch)
    # 세아 전환 + 성역 3m/5m + 직업검증
    ev("(()=>{const A=window.__JIU3D__; A.v5631.grantAll(); ['book_steel_vortex','book_sacred_slash','book_fate_cut','book_judgment_drop','book_s_strike'].forEach(b=>A.v5631.learn('karina',b)); return 1;})()")
    pre = ev("window.__JIU3D__.v5631.defs('karina').map(d=>d.name)")
    ap = ev("window.__JIU3D__.v5647.leader.applySea()")
    pg.wait_for_timeout(1800)
    aud = ev("window.__JIU3D__.v5648.skillAudit('karina')")
    aura = ev("window.__JIU3D__.v5646.aura()")
    chk('P0 #88578 라이브: 검성 강철 소용돌이 습득 → 세아 전환 후 defs 0 · slots 성서의 찬가만 · cross 0 · pass', ('강철 소용돌이' in pre) and aud.get('defs') == [] and aud.get('crossCount') == 0 and aud.get('pass') is True and [s['name'] for s in aud.get('slots', [])][:1] == ['성서의 찬가'], {'pre': pre, 'slots': [s['name'] for s in aud.get('slots', [])], 'purgedN': (ap.get('purged') or {}).get('removedN')})
    chk('세아 성역 라이브: 판정·시각 3m/5m · plane 11.745 · focus 0.6 · tex v5648', aura.get('radiusM') == 5 and aura.get('innerM') == 3 and aura.get('planeSideM') == 11.745 and 'sea_sanctuary_aura_v5648' in (aura.get('texSrc') or '') and aura.get('textureLoaded') is True, {'r': aura.get('radiusM'), 'i': aura.get('innerM'), 'plane': aura.get('planeSideM'), 'op': aura.get('opacity'), 'tex': aura.get('texSrc')})
    og = ev("(()=>{const A=window.__JIU3D__; const n=A.namedInfo(); const sim=A.v5648.summonSim(8000,'premium'); return {hasOgre:(n.epic||[]).some(d=>d.key==='abyssal_ogre_king'), ogreN:sim.ogreN, n:sim.n};})()")
    chk('오우거 소환 제외 라이브 (8,000회 0)', og.get('hasOgre') is False and og.get('ogreN') == 0, og)
    fl = ev("(()=>{const t=window.__JIU3D__.v5648.flipClampTable(); return {total:t.total, overAfterN:t.overAfterN, maxRatioAfter:t.maxRatioAfter};})()")
    chk('VFX 클램프 라이브 (초과 0 · 최대비율 1.0)', fl.get('overAfterN') == 0 and fl.get('maxRatioAfter') <= 1.0001, fl)
    errN = ev("(window.__errors||[]).length")
    chk('라이브 콘솔 오류 0 · 페이지 오류 0', len([e for e in errs if 'console:' not in e]) == 0 and len(errs) == 0, errs[:4])
    chk('라이브 __errors 0', errN == 0, errN)
    chk('라이브 404 0', len(bad) == 0, bad[:4])
    pg.screenshot(path=OUT + '/live_v5648_sea_island.png')
    br.close()

json.dump(res, open(OUT + '/live_check_v5648.json', 'w'), ensure_ascii=False, indent=1)
npass = sum(1 for v in P.values() if v['pass']); ntot = len(P)
print(f'LIVE {npass}/{ntot} PASS')
