#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.35 — 검증 (로컬 기본 · --live 로 GitHub Pages 라이브).
   static(마스크·자산) + Playwright 실기기(P0 던전 체류 · UI 제스처 · 레이더 · 밸런스 · 망토 v2 · 히든 v2).
   사용: python3 shots_v5_6_35/verify_v5635.py            (로컬 127.0.0.1:8991)
         python3 shots_v5_6_35/verify_v5635.py --live    (https://likeljh1113.github.io/jiu-3d-test/)
"""
import os, sys, json, time, hashlib, io
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'shots_v5_6_32', '_work'))
from harness import *
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright

LIVE = '--live' in sys.argv
BASE = 'https://likeljh1113.github.io/jiu-3d-test/' if LIVE else 'http://127.0.0.1:8991/'
OUT = f'{ROOT}/shots_v5_6_35'
RAW = f'{OUT}/raw' if not LIVE else f'{OUT}/raw_live'
os.makedirs(RAW, exist_ok=True)
REPORT = f'{OUT}/verify_v5635_report.json' if not LIVE else f'{OUT}/live_v5635_report.json'
T0 = time.time()
R = {'meta': {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'base': BASE, 'live': LIVE}, 'checks': {}}
P = [0]; F = [0]


def ok(name, cond, detail=None):
    prev = R['checks'].get(name)
    if prev is not None:
        (P if prev['ok'] else F)[0] -= 1
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    (P if cond else F)[0] += 1
    json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(('PASS ' if cond else 'FAIL ') + '[%3ds] ' % (time.time() - T0) + name + ('' if detail is None else ' | ' + str(detail)[:260]), flush=True)


def sha1f(p): return hashlib.sha1(open(p, 'rb').read()).hexdigest()


# ══════════ 1) STATIC (로컬 파일) ══════════
def static_checks():
    idx = open(f'{ROOT}/index.html', encoding='utf-8').read()
    ok('S01_index_version_5635', 'v5.6.35 · 태초의 섬' in idx and '3D · v5.6.35' in idx and 'v5.6.34 · 태초의 섬' not in idx)
    # ② 묘지 마스크 — 1원칙
    D = f'{ROOT}/assets/catacomb_v2_3x3'
    w = np.array(Image.open(f'{D}/walkable_mask.png').convert('L')); sh = np.array(Image.open(f'{D}/shade_occl_mask.png').convert('L'))
    K = 2464 / 1344
    at = lambda mx, my: (int(w[int(round(my * K)), int(round(mx * K))]), int(sh[int(round(my * K)), int(round(mx * K))]))
    altar_foot = at(111, 171); dais = [at(70, 168)[0], at(160, 170)[0], at(112, 196)[0]]
    braz = at(1149, 491); colf = at(479, 341); colb = at(479, 290)
    overlap = int(((w == 0) & (sh > 8)).sum())
    ok('S02_catacomb_altar_dais_1rule', altar_foot[0] == 0 and all(d == 255 for d in dais) and braz[0] == 0 and colf[0] == 0 and colb[0] == 255 and colb[1] > 8 and overlap == 0,
       {'altar_foot': altar_foot, 'dais_walk': dais, 'brazier_foot': braz, 'col_foot': colf, 'col_body': colb, 'overlap8': overlap})
    # 2864 다리 난간 — 몸통 255+X-ray / 밑선 0 (북 난간 밑선 master y≈396, 몸통 y≈375)
    par_body = at(286, 372)
    xm = int(round(286 * K)); y_lo, y_hi = int(round(388 * K)), int(round(400 * K))
    par_base0 = int((w[y_lo:y_hi, xm] == 0).sum())
    ok('S02b_catacomb_parapet_xray', par_body[0] == 255 and par_body[1] > 8 and par_base0 >= 1, {'body': par_body, 'base_walk0_in_band': par_base0})
    # 루멘 던전 원화 타일 5층 × 36 + 최소 1장 sha 변경 감지(손그림 vs 절차 도면 크기 동일)
    t_ok = True; t_info = {}
    for f in range(1, 6):
        d = f'{ROOT}/assets/maps/lumen_f{f}'
        names = [f'tile_r{r}_c{c}.webp' for r in range(6) for c in range(6)]
        im = Image.open(f'{d}/tile_r0_c0.webp'); mm = Image.open(f'{d}/minimap.jpg')
        cnt = sum(1 for n in names if os.path.exists(f'{d}/{n}'))
        t_ok = t_ok and cnt == 36 and im.size == (896, 504) and mm.size == (512, 288)
        t_info[f'f{f}'] = {'tiles': cnt, 'tile': im.size, 'mm': mm.size, 'r0c0_bytes': os.path.getsize(f'{d}/tile_r0_c0.webp')}
    ok('S03_lumen_art_tiles_5x36', t_ok and all(v['r0c0_bytes'] > 12000 for v in t_info.values()), t_info)
    # 신규 플립북 18 + 히든 v2 3 + 망토 GLB 5 + 엘린 2D 망토 교체
    vfx = os.listdir(f'{ROOT}/assets/vfx')
    need = ['sacred_slash', 'new_ice_arrow', 'new_chain_lightning', 'new_heaven_spear', 'new_grasp_dead', 'judgment_drop', 'new_arrow_rain', 'new_frost_chain', 'new_dragon_shock', 'new_wraith_burst',
            'fate_cut', 'meteor', 'new_storm_barrage', 'new_aimed_strike', 'new_judgment_bolt', 'new_crescendo', 'new_sky_piercer', 'new_soul_lord']
    miss = [s for s in need if f'{s}_sheet_4x4.webp' not in vfx]
    miss += [s for s in ['hidden_siren_exec_v2.webp', 'hidden_sword_saint_v2.webp', 'hidden_karina_soul_v2.webp'] if s not in vfx]
    ok('S04_flipbooks_21_present', len(miss) == 0, {'missing': miss})
    OK = [f'{ROOT}/assets/vfx/{s}_sheet_4x4.webp' for s in need] + [f'{ROOT}/assets/vfx/hidden_siren_exec_v2.webp', f'{ROOT}/assets/vfx/hidden_sword_saint_v2.webp', f'{ROOT}/assets/vfx/hidden_karina_soul_v2.webp']
    sizes = [Image.open(p).size for p in OK]
    ok('S04b_flipbooks_4x4_1024', all(s == (1024, 1024) for s in sizes), {'n': len(sizes)})
    capes = [k for k in ('bella', 'kaien', 'morgas', 'elin', 'arin') if os.path.exists(f'{ROOT}/assets/cape_open_{k}_opt.glb')]
    ok('S05_cape_glb_5', len(capes) == 5 and os.path.exists(f'{ROOT}/assets/cape_open_arin_tight_opt.glb'), {'capes': capes})
    src = '/workspace/work/aden-idle-rpg/art_20270101_elin_long_cape_2d/elin_long_cape_fullbody_cutout.webp'
    ok('S06_elin_2d_cape_replaced', os.path.exists(src) and sha1f(src) == sha1f(f'{ROOT}/assets/fullbody_2d/fb_elin_cutout.webp'))
    return idx


# ══════════ 2) Playwright 실기기 ══════════
def boot(pg, tag):
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=180000)
    pg.evaluate("(n)=>window.__JIU3D__.enterGame(n)", tag)
    pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    pg.wait_for_timeout(800)
    for _ in range(40):
        st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
        if st.get('open'):
            pg.evaluate("window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(250); continue
        break
    try:
        pg.evaluate("()=>{ const tm=document.getElementById('trailerModal'); if(tm){ tm.hidden=true; tm.style.display='none'; } const tv=document.getElementById('trailerVideo'); if(tv){ try{tv.pause();}catch(e){} } return 1; }")
    except Exception:
        pass
    pg.evaluate("()=>{ try { const A=window.__JIU3D__; A.debugCloseAll && A.debugCloseAll(); } catch(e){} return 1; }")
    return pg


def main():
    static_checks()
    errs = []; bad = []
    GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
          '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
    httpd = None
    with sync_playwright() as p:
        if not LIVE:
            httpd = start_server(port=8991)
        br = p.chromium.launch(headless=True, args=GL)
        ctx = br.new_context(viewport={'width': 1440, 'height': 810})
        pg = ctx.new_page(); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errs.append('PAGEERR:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-80:]}') if r.status >= 400 else None)
        boot(pg, 'v5635a')
        info = pg.evaluate("()=>{ const A=window.__JIU3D__; return {ready:A.state.ready, playing:A.state.playing, api:!!A.v5635, ver:A.v5635?A.v5635.version():null}; }")
        ok('B01_boot_v5635', info['ready'] and info['api'] and info['ver']['build'] == 'v5.6.35' and info['ver']['errors'] == 0, {'ver': info['ver']})
        mv = info['ver']['mapMaskVer']
        ok('B02_mask_ver_catacomb_5635', mv.get('catacomb') == '5635', mv)

        # ── UI: 스킬 슬롯 제스처 (탭 = 팝오버만 · → ON · ← OFF) ──
        pg.wait_for_timeout(600)
        sk = pg.evaluate("""()=>{ const A=window.__JIU3D__; const q=document.querySelector('#msSkillGrid .ms-q'); if(!q) return {err:'no_slot'};
          const id=q.getAttribute('data-q'); const cid='karina';
          const before=A.v5635.getSkillAuto(cid,id);
          const r=q.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const ev=(type,x,y)=>q.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,pointerId:7,clientX:x,clientY:y,pointerType:'touch'}));
          // 1) 단순 탭
          ev('pointerdown',cx,cy); ev('pointerup',cx,cy);
          const afterTap=A.v5635.getSkillAuto(cid,id);
          // 2) 오른쪽 스와이프 → ON
          q.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true,pointerId:8,clientX:cx,clientY:cy,pointerType:'touch'}));
          q.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,cancelable:true,pointerId:8,clientX:cx+40,clientY:cy,pointerType:'touch'}));
          const afterRight=A.v5635.getSkillAuto(cid,id);
          // 3) 왼쪽 스와이프 → OFF
          q.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true,pointerId:9,clientX:cx,clientY:cy,pointerType:'touch'}));
          q.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,cancelable:true,pointerId:9,clientX:cx-40,clientY:cy,pointerType:'touch'}));
          const afterLeft=A.v5635.getSkillAuto(cid,id);
          return {id, before, afterTap, afterRight, afterLeft, lastSwipe:A.state.lastSkillSwipe||null, lastTap:A.state.lastSkillTap||null};
        }""")
        pg.wait_for_timeout(300)
        off_cls = pg.evaluate("()=>{ const q=document.querySelector('#msSkillGrid .ms-q'); return q?q.className:null; }")
        ok('B03_skill_slot_gesture', sk.get('id') and sk['before'] is True and sk['afterTap'] is True and sk['afterRight'] is True and sk['afterLeft'] is False and 'auto-off' in (off_cls or ''),
           {'id': sk.get('id'), 'tap': sk.get('afterTap'), 'right': sk.get('afterRight'), 'left': sk.get('afterLeft'), 'cls': off_cls})
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.v5635.skillAuto('karina','__none__',true); const q=document.querySelector('#msSkillGrid .ms-q'); if(q) A.v5635.skillAuto('karina', q.getAttribute('data-q'), true); return 1; }")

        # ── AUTO ↑ 일시정지 ──
        pz = pg.evaluate("()=>{ const A=window.__JIU3D__; const on=A.v5635.pause(true); const el=document.getElementById('v5635Pause'); return {on, hidden: el?el.hidden:null, paused: !!A.state.paused}; }")
        pg.screenshot(path=f'{RAW}/v5635_pause.png')
        pz2 = pg.evaluate("()=>{ const A=window.__JIU3D__; const off=A.v5635.pause(false); return {off, paused: !!A.state.paused}; }")
        ok('B04_autopause', pz['on'] is True and pz['hidden'] is False and pz['paused'] is True and pz2['off'] is False and pz2['paused'] is False, {'on': pz, 'off': pz2})

        # ── 레이더 (2866) ──
        pg.evaluate("()=>{ const A=window.__JIU3D__; A.switchMap && A.switchMap('catacomb'); return 1; }")
        try:
            pg.wait_for_function("() => { const s=window.__JIU3D__.state; return !!(s.island && s.island.bg && s.island.bg.kx); }", timeout=60000)
        except Exception:
            pass
        pg.wait_for_timeout(2500)
        pg.screenshot(path=f'{RAW}/v5635_radar_catacomb.png')
        rad = pg.evaluate("()=>window.__JIU3D__.v5635.radar()")
        ok('B05_radar_sight', rad.get('minimap') and rad.get('sight') is not None and rad.get('sight', {}).get('rWu') == 6.0, {'sight': rad.get('sight'), 'vision': rad.get('vision')})

        # ── 밸런스 · 리젠 · 결투 · xr · 히든v2 ──
        bal = pg.evaluate("()=>window.__JIU3D__.v5635.balance()")
        bd = {b['id']: b for b in bal}
        ok('B06_balance_tiers',
           bd['sacred_slash']['mp'] == 18 and bd['sacred_slash']['cd'] == 12 and abs(bd['sacred_slash']['mult'] - 2.3) < 1e-6 and bd['sacred_slash']['sheet'] == 'sacred_slash_sheet_4x4.webp'
           and bd['judgment_drop']['mp'] == 28 and abs(bd['judgment_drop']['mult'] - 3.0) < 1e-6
           and bd['meteor']['mp'] == 42 and bd['meteor']['cd'] == 26 and abs(bd['meteor']['mult'] - 3.9) < 1e-6
           and bd['new_soul_lord']['mult'] == 3.9 and bd['new_soul_lord']['cd'] == 27,
           {'rare': bd['sacred_slash'], 'epic': bd['judgment_drop'], 'leg': bd['meteor'], 'leg2': bd['new_soul_lord']})
        base = pg.evaluate("()=>window.__JIU3D__.v5635.spawnRules()")
        stg = pg.evaluate("()=>[10,35,60].map(l=>window.__JIU3D__.v5635.stagger(l))")
        ok('B07_respawn_8_14_stagger', base['normalMin'] == 8 and base['normalMax'] == 14 and stg[0]['nMin'] == 1 and stg[0]['nMax'] == 3 and stg[0]['gapMin'] == 1.2 and stg[1]['nMax'] == 2 and stg[1]['gapMin'] == 3.0 and stg[2]['nMax'] == 1,
           {'rules': [base['normalMin'], base['normalMax']], 'stagger': [(x['band'], x['nMin'], x['nMax'], x['gapMin'], x['gapMax']) for x in stg]})
        duel = pg.evaluate("()=>window.__JIU3D__.v5635.duelRules()")
        ok('B08_duel_rules', duel['gapBlock'] is None and duel['sample']['gap'] is None and duel['sample']['party'] and duel['sample']['party'][0] == 'karina', {'sample': duel['sample'], 'party': duel['partyIds']})
        xr = pg.evaluate("()=>window.__JIU3D__.v5635.xrModes()")
        ok('B09_xr_modes3', len(xr) == 3 and any(x.startswith('fight:⚔️') for x in xr) and any(x.startswith('rush:🏃') for x in xr) and any(x.startswith('teleport:⚡') for x in xr), xr)
        hv = pg.evaluate("()=>window.__JIU3D__.v5635.hiddenV2()")
        ok('B10_hidden_v2_registered', hv['fns']['siren'] == 'function' and hv['fns']['sword'] == 'function' and hv['fns']['karina'] == 'function' and all(s['url'] for s in hv['sheets']), hv['fns'])

        # ── 전설 5인 망토 v2 GLB ──
        pg.evaluate("()=>{ try { window.__JIU3D__.openDuelPicker && 1; } catch(e){} const A=window.__JIU3D__; try { A.debugAddKnightHero && 1; } catch(e){} return 1; }")
        cap = pg.evaluate("()=>window.__JIU3D__.v5635.cape()")
        ok('B11_cape_v2_loaded', len(cap.get('kinds') or []) == 5, cap)

        # ── P0 핵심: Lv.30 · AUTO ON · 지휘 자동 → [던전] 루멘 1층 입장 → 8초 대기 → lumen_f1 체류 ──
        r30 = pg.evaluate("()=>window.__JIU3D__.v5634.demo30Run()")
        pg.wait_for_timeout(400)
        cc = pg.evaluate("()=>{ const A=window.__JIU3D__; let ob=null; try { A.setAuto(true); } catch(e){} try { ob=A.debugCmdResetOnboard(); } catch(e){} return {auto:(A.v5635.dungeonStay()||{}).auto, zone:ob?ob.zone:null}; }")
        ent = pg.evaluate("async ()=>{ const A=window.__JIU3D__; try { return await A.v5632.dungeonEnter(1,'lumen'); } catch(e){ return {err:String(e)}; } }")
        pg.wait_for_timeout(800)
        m0 = pg.evaluate("()=>window.__JIU3D__.v5635.dungeonStay()")
        pg.screenshot(path=f'{RAW}/v5635_lumen_f1_art.png')
        pg.wait_for_timeout(8000)
        m1 = pg.evaluate("()=>window.__JIU3D__.v5635.dungeonStay()")
        pg.screenshot(path=f'{RAW}/v5635_lumen_f1_after8s.png')
        ok('B12_P0_dungeon_stay_8s', bool(r30.get('ok')) and cc['auto'] is True and cc['zone'] == 'auto' and m0['map'] == 'lumen_f1' and m1['map'] == 'lumen_f1' and m1['inDungeon'] is True,
           {'demo30': r30.get('ok'), 'auto': cc, 'enter': str(ent)[:120], 't0': m0, 't8': m1})
        pg.wait_for_timeout(300)
        ok('B13_no_console_404', len(errs) == 0 and len(bad) == 0, {'errs': errs[:4], 'bad': bad[:4]})
        R['summary'] = {'pass': P[0], 'fail': F[0], 'livepass': F[0] == 0, 'done_at': time.strftime('%Y-%m-%d %H:%M:%S')}
        json.dump(R, open(REPORT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        try: ctx.close(); br.close()
        except Exception: pass
    print('LIVEPASS' if LIVE else 'LOCALPASS', F[0] == 0, 'pass', P[0], 'fail', F[0])


if __name__ == '__main__':
    main()
