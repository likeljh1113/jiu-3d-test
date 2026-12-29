#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D · v5.6.3 검증 A (1280×720)
   지휘 복원(자동·성향대로 위임·성향 반응 대사) · 관계망 200종(5개 누적 HP+5·상한 200·??? 마스킹·결투 호적수 승격)
   모르가나(영웅+보스 이중 등록·거울 너머의 나 이스터에그) + 성채 5종 GLB 로드/렌더/본 애니메이션
   합성 시네마틱 v2(아바타 제단 v2 3D · 스킬북 고딕 대도서관 v2 2D · MP4 5종) · 합성 모달 UI 폴리시"""
import functools, http.server, threading, os, json, time, re
from playwright.sync_api import sync_playwright

_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_3'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', 8755), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()

rep = {'checks': {}, 'info': {}, 'raw': RAW}
errs = []
real_js = []
missing = []
t0 = time.time()


def chk(name, cond, detail=None):
    rep['checks'][name] = bool(cond)
    if detail is not None: rep['info'][name] = detail
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)[:420]) if detail is not None else ''), flush=True)


def V(expr):
    return page.evaluate("(function(){ const A=window.__JIU3D__; const v=A.v563(); return (" + expr + "); })()")


with sync_playwright() as p:
    b = p.chromium.launch(args=GL, headless=True)
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(90000)
    page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    def _console(m):
        if m.type == 'error':
            t = m.text[:300]
            errs.append('console:' + t)
            if 'WebGL' not in t and 'GPU stall' not in t and 'GL Driver' not in t: real_js.append(t)
    page.on('console', _console)
    page.on('response', lambda r: missing.append(str(r.status) + ' ' + r.url.split('/')[-1]) if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded', timeout=120000)
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state.ready === true', timeout=180000)
    shot = lambda n: page.screenshot(path=f'{RAW}/{n}.png')

    # ── 0. 부팅 · v5.6.3 · 새 저장 키 0 ──
    page.wait_for_timeout(400)
    page.evaluate("window.__JIU3D__.enterGame('v563verify')")
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=40000)
    for _ in range(40):
        page.wait_for_timeout(100)
        tr = page.evaluate("window.__JIU3D__.trailerInfo()")
        if tr and tr.get('open'): break
    try: page.click('#trailerSkip')
    except Exception: pass
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; try{A.debugCloseAll()}catch(e){}; A.setAuto(false); A.debugNoSpawn && A.debugNoSpawn(true);})()")
    page.wait_for_timeout(300)
    shot('01_boot_v563')
    v0 = V("v")
    chk('boot_version_563_badge', v0['version'] == 'v5.6.3' and 'v5.6.3' in (v0['badge'] or '') and 'v5.6.3' in v0['title'], {'badge': v0['badge'], 'title': v0['title']})
    chk('boot_err0_emoji0', v0['errN'] == 0 and v0['emojiBody'] == 0, {'errN': v0['errN'], 'errs': v0['errs'], 'emoji': v0['emojiBody']})
    chk('boot_save_keys_no_new', set(v0['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), v0['saveKeys'])

    # ── 1. 지휘 모달: [성향대로] 위임 · 성향 반응 대사 · ob-apply auto 추천 사냥터 ──
    page.evaluate("window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(350)
    shot('02_command_modal_onboard')
    panel = page.evaluate("""(()=>{ const b=document.getElementById('ccBody'); const t=b.innerText; const ob=b.querySelector('[data-cc=\"ob-apply\"]');
        return { hasDelegate: !!b.querySelector('[data-cc=\"delegate-trait\"]'), delegateText: (b.querySelector('[data-cc=\"delegate-trait\"]')||{}).textContent||'',
          rows: Array.from(b.querySelectorAll('[data-kind]')).map(x=>x.dataset.kind+'='+x.dataset.val).slice(0,60),
          labs: Array.from(b.querySelectorAll('.cc-btn')).map(x=>x.textContent).filter(x=>x.indexOf('성향대로')>=0),
          onboard: !!ob, text: t.slice(0, 900) }; })()""")
    chk('cmd_delegate_button_present', panel['hasDelegate'] and '성향대로' in panel['delegateText'] and any('성향대로' in l for l in panel['labs']), {'btn': panel['delegateText'], 'labs': panel['labs'][:6]})
    chk('cmd_onboard_dynamic_recommend', panel['onboard'] and ('추천 사냥터' in panel['text']), panel['text'][-220:])

    # 1a) 첫 출발 세팅 [적용·출발] — zone 'auto' → 추천 사냥터(pier 등) 로 실제 이동
    page.evaluate("""(()=>{ const ob=document.querySelector('#ccBody [data-cc=\"ob\"][data-ob=\"zone\"][data-val=\"auto\"]'); if (ob) ob.click(); })()""")
    page.wait_for_timeout(150)
    page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()")
    page.wait_for_timeout(1200)
    a1 = V("v.cmd")
    chk('cmd_ob_apply_auto_departs_island_zone', a1['lastAuto'] and a1['lastAuto'].get('map') == 'island' and a1['lastAuto'].get('zoneId') in ('pier', 'bridge', 'waterfall', 'plaza', 'ruins', 'mushroom', 'north_gate', 'orc_camp') and a1['lastAuto'].get('lv') == 1 and a1['lastAuto'].get('arrived') == a1['lastAuto'].get('zoneId'), a1['lastAuto'])
    chk('cmd_ob_apply_auto_closes_panel_auto_on', a1['panelOpen'] is False and a1['policy']['autoHunt'] is True, {'panelOpen': a1['panelOpen'], 'autoHunt': a1['policy']['autoHunt'], 'zoneDef': a1['zoneDef']})
    page.evaluate("window.__JIU3D__.setAuto(false)")
    page.wait_for_timeout(200)
    shot('03_after_ob_apply_auto')

    # 1b) Lv.20 리더 → auto 추천 = ② catacomb1 실제 switchMap + 도착
    page.evaluate("(()=>{ const A=window.__JIU3D__; A.debugSetLevel(20); const c=A.debugMakeComp('rare', null, '검증동료'); A.debugSetLevel(20, c.id); A.debugSetParty([c.id]); })()")
    page.wait_for_timeout(500)
    page.evaluate("window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(250)
    page.evaluate("""(()=>{ const st=document.querySelector('#ccBody'); return true; })()""")
    # onboard 섹션은 이미 완료 → 재표시 위해 CMD state onboard.done 리셋 API 사용
    reset_ok = page.evaluate("(()=>{ const A=window.__JIU3D__; if (!A.debugCmdResetOnboard) return false; A.debugCmdResetOnboard(); A.cmdClose(); A.cmdOpen(); return true; })()")
    page.wait_for_timeout(300)
    if reset_ok:
        page.evaluate("""(()=>{ const ob=document.querySelector('#ccBody [data-cc=\"ob\"][data-ob=\"zone\"][data-val=\"auto\"]'); if (ob) ob.click(); })()""")
        page.wait_for_timeout(120)
        page.evaluate("document.querySelector('#ccBody [data-cc=\"ob-apply\"]').click()")
        for _ in range(40):
            page.wait_for_timeout(250)
            a2 = V("v.cmd")
            if a2['lastAuto'] and a2['lastAuto'].get('arrived') is not None: break
        a2 = V("v.cmd")
        chk('cmd_ob_apply_auto_lv20_to_catacomb1', a2['lastAuto'] and a2['lastAuto'].get('zoneId') == 'catacomb1' and a2['lastAuto'].get('map') == 'catacomb' and a2['lastAuto'].get('arrived') == 'catacomb1' and a2['zoneDef'] == 'catacomb1' and a2['lastAuto'].get('recLv') == 14, a2['lastAuto'])
        chk('cmd_ob_apply_auto_switchmap_zoneDef_catacomb1', a2['map'] == 'catacomb' and a2['zoneDef'] == 'catacomb1', {'map': a2['map'], 'zoneDef': a2['zoneDef'], 'leader': a2['leader']})
    else:
        chk('cmd_ob_apply_auto_lv20_to_catacomb1', False, 'debugCmdResetOnboard missing')
    page.evaluate("window.__JIU3D__.setAuto(false)")
    page.wait_for_timeout(300)
    shot('04_catacomb1_auto_depart')

    # 1c) [성향대로] 위임 버튼 + 지시 변경 성향 반응 대사
    page.evaluate("window.__JIU3D__.cmdOpen()")
    page.wait_for_timeout(300)
    # 먼저 zoneLvMargin 을 0 으로 바꿔놓고
    page.evaluate("""(()=>{ const b=document.querySelector('#ccBody [data-kind=\"zoneLvMargin\"][data-val=\"0\"]'); if (b) b.click(); })()""")
    page.wait_for_timeout(200)
    r1 = V("v.cmd")
    chk('cmd_directive_reaction_text', r1['policy']['zoneLvMargin'] == 0 and r1['lastReaction'] and '명령 접수' in r1['lastReaction'].get('text', '') and r1['lastReaction'].get('trait') is not None, r1['lastReaction'])
    page.evaluate("""(()=>{ const b=document.querySelector('#ccBody [data-cc=\"delegate-trait\"]'); b.click(); })()""")
    page.wait_for_timeout(250)
    r2 = V("v.cmd")
    trail = page.evaluate("(()=>{ const b=window.__JIU3D__; return { bubbles: (b.state && b.state.bubbleLog || []).filter(x=>x.key==='directive').slice(-3), leadBubble: (b.state && b.state.lastDirectiveReaction) || null }; })()")
    chk('cmd_delegate_trait_resets_auto', r2['policy']['zoneLvMargin'] == 'auto' and r2['policy']['zoneMinPotions'] == 'auto' and r2['lastDelegate'] and r2['lastDelegate'].get('ok') is True, r2['lastDelegate'])
    chk('cmd_delegate_trait_reaction_dialogue', r2['lastReaction'] and '성향대로' in r2['lastReaction'].get('text', '') and r2['lastReaction'].get('trait') is not None and '명령 접수' in r2['lastReaction'].get('text', ''), r2['lastReaction'])
    # 지휘 패널에서 성향 반응 대사가 말풍선/스토리로 즉시 출력되는지
    page.evaluate("window.__JIU3D__.cmdClose()")
    page.wait_for_timeout(600)
    shot('05_after_delegate_trait')

    # ── 2. 관계망 200종 ──
    v1 = V("v")
    rel = v1['rel']
    chk('rel200_summary_counts', rel['summary']['total'] == 200 and rel['summary']['byGrade']['common']['count'] == 100 and rel['summary']['byGrade']['uncommon']['count'] == 60 and rel['summary']['byGrade']['rare']['count'] == 24 and rel['summary']['byGrade']['epic']['count'] == 10 and rel['summary']['byGrade']['legend']['count'] == 6, rel['summary'])
    chk('rel200_pick_kinds_200_attached', rel['kindsLen'] == 200 and rel['extAttached'] is True and rel['ext'] and rel['ext'].get('added') == 90 and rel['ext'].get('hidden') == 98, {'kindsLen': rel['kindsLen'], 'ext': rel['ext']})
    chk('rel200_masked_public_entry', rel['maskedSample'] and rel['maskedSample'].get('masked') is True and rel['maskedSample'].get('kind') == '???' and rel['maskedSample'].get('grade') is None and rel['maskedSample'].get('condText') == '???', rel['maskedSample'])
    chk('rel200_cond_masked', rel['condSample'] == '???', rel['condSample'])
    chk('rel200_new_save_subobj_only', rel['hasRelCodex'] is True and rel['relCodexV'] == 1, {'has': rel['hasRelCodex'], 'v': rel['relCodexV']})

    # 2a) 스토리 시트: 관계망 200종 + ??? 히든 도감 + 진행 바
    page.evaluate("window.__JIU3D__.openSheet('story')")
    page.wait_for_timeout(500)
    st = page.evaluate("""(()=>{ const b=document.getElementById('sheetBody'); const foot=document.getElementById('sheetFoot'); const items=Array.from(b.querySelectorAll('.pm-relitem'));
        return { text: b.innerText.slice(0, 300), n: items.length, masked: items.filter(x=>x.classList.contains('masked')).length, maskedText: items.filter(x=>x.classList.contains('masked')).slice(0,2).map(x=>x.textContent.trim()),
          progress: !!b.querySelector('.pm-relprog'), sec: (Array.from(b.querySelectorAll('.pm-sec')).map(x=>x.textContent).find(t=>t.indexOf('관계망')>=0)||''), foot: foot.textContent.replace(/\\s+/g,' ').trim() }; })()""")
    page.evaluate("document.querySelector('#sheetBody').scrollTop = 99999")
    page.wait_for_timeout(300)
    shot('06_story_rel200_masked')
    chk('story_rel200_title_and_foot', '관계망 200종' in st['sec'] and '관계망 200종' in st['foot'] and st['progress'] is True, {'sec': st['sec'], 'foot': st['foot'][:120]})
    chk('story_rel200_grid_200_masked_98', st['n'] == 200 and st['masked'] == 98 and all('???' in t for t in st['maskedText']), {'n': st['n'], 'masked': st['masked'], 'sample': st['maskedText']})
    page.evaluate("window.__JIU3D__.closeSheet()")
    page.wait_for_timeout(200)

    # 2b) 보너스 검증: 5개 누적 HP +5 · 리더=개별 0 + 도감만 · 동료=개별 + 도감 · 상한 +200
    page.evaluate("window.__JIU3D__.debugRelReset()")
    page.wait_for_timeout(200)
    page.evaluate("(()=>{ const A=window.__JIU3D__; const c=A.debugMakeComp('common', null, '관계검증'); A.debugSetParty([c.id]); window.__relTestId = c.id; })()")
    page.wait_for_timeout(400)
    base = page.evaluate("(()=>{ const A=window.__JIU3D__; return { kar: A.debugCompInfo('karina'), comp: A.debugCompInfo(window.__relTestId) }; })()")
    # 1개 관계 (매직 '죽마고우' HP+5) — 리더는 개별 0, 동료는 +5
    page.evaluate("window.__JIU3D__.debugRelAddDirect('karina', window.__relTestId, '죽마고우', 20)")
    page.wait_for_timeout(350)
    r1c = page.evaluate("(()=>{ const A=window.__JIU3D__; return { kar: A.debugCompInfo('karina'), comp: A.debugCompInfo(window.__relTestId) }; })()")
    chk('rel_individual_comp_only_leader_zero', r1c['comp']['hpMax'] == base['comp']['hpMax'] + 5 and r1c['kar']['hpMax'] == base['kar']['hpMax'] and r1c['comp'].get('relBonus', {}).get('hpAdd') == 5 and not r1c['kar'].get('relBonus', {}).get('hpAdd'), {'base': [base['kar']['hpMax'], base['comp']['hpMax']], 'after': [r1c['kar']['hpMax'], r1c['comp']['hpMax']], 'compBonus': r1c['comp'].get('relBonus'), 'karBonus': r1c['kar'].get('relBonus')})
    # 4개 더 (일반 '친구' — 개별 0) → 누적 5개 → 도감 HP +5 (리더·동료 모두)
    page.evaluate("window.__JIU3D__.debugRelBulk(4, '친구')")
    page.wait_for_timeout(350)
    r5 = page.evaluate("(()=>{ const A=window.__JIU3D__; const v=A.v563(); return { kar: A.debugCompInfo('karina'), comp: A.debugCompInfo(window.__relTestId), prog: v.rel.progress, karMods: v.rel.leaderMods, compMods: v.rel.compMods }; })()")
    chk('rel_codex_5_hp5_leader_and_comp', r5['prog']['count'] == 5 and r5['kar']['hpMax'] == base['kar']['hpMax'] + 5 and r5['comp']['hpMax'] == base['comp']['hpMax'] + 10 and r5['kar']['relBonus'].get('hpAdd') == 5 and r5['comp']['relBonus'].get('hpAdd') == 10, {'kar': r5['kar']['hpMax'], 'comp': r5['comp']['hpMax'], 'prog': r5['prog'], 'karBonus': r5['kar']['relBonus'], 'compBonus': r5['comp']['relBonus']})
    # 205개 → 상한 +200 (리더), 동료 = +200 + 개별 +5 = +205
    page.evaluate("window.__JIU3D__.debugRelBulk(200, '친구')")
    page.wait_for_timeout(400)
    r205 = page.evaluate("(()=>{ const A=window.__JIU3D__; const v=A.v563(); return { kar: A.debugCompInfo('karina'), comp: A.debugCompInfo(window.__relTestId), prog: v.rel.progress }; })()")
    chk('rel_codex_cap_hp200', r205['prog']['count'] >= 200 and r205['prog']['capped'] is True and r205['prog']['bonus'].get('hpAdd') == 200 and r205['kar']['hpMax'] == base['kar']['hpMax'] + 200 and r205['comp']['hpMax'] == base['comp']['hpMax'] + 205, {'kar': r205['kar']['hpMax'], 'comp': r205['comp']['hpMax'], 'base': [base['kar']['hpMax'], base['comp']['hpMax']], 'prog': {k: r205['prog'].get(k) for k in ['count', 'capped', 'bonus', 'maxTier']}})
    page.evaluate("window.__JIU3D__.debugRelReset()")
    page.wait_for_timeout(250)

    # ── 3. 모르가나 + 성채 5종 ──
    mg = page.evaluate("window.__JIU3D__.debugAddMorgana()")
    chk('morgana_hero_named_epic_172', mg and mg.get('key') == 'morgana' and mg.get('grade') == 'epic' and mg.get('cm') == 172 and mg.get('title') == '잔월의 심판관' and mg.get('weapon') == 'sword', mg)
    v2 = V("v")
    chk('morgana_dual_registered_hero_and_boss', v2['models']['morganaNamed'] is True and v2['models']['morganaInModels'] is True and v2['models']['models'].get('morgana_boss', {}).get('el', {}).get('midBoss') is True and abs(v2['models']['models'].get('morgana_boss', {}).get('el', {}).get('scale', 0) - 1.28) < 1e-6 and v2['models']['models'].get('morgana_boss', {}).get('el', {}).get('model') == 'morgana', v2['models']['models'].get('morgana_boss'))

    # 3D 감상 — 6종 GLB 로드·렌더·본 애니메이션
    gal = {}
    for i, key in enumerate(['morgana', 'lycan', 'bugbear', 'ogre', 'dark_elf', 'king_bugbear']):
        ok = page.evaluate(f"window.__JIU3D__.setGalleryChar('{key}').then(()=>true).catch(e=>String(e))")
        page.wait_for_timeout(450)
        page.evaluate("window.__JIU3D__.galleryAttack(0.9)")
        page.wait_for_timeout(380)
        info = page.evaluate("(()=>{ const A=window.__JIU3D__; const ri=A.rigInfo(); const g=ri.gallery.find(x=>x.kind===window.__JIU3D__.state.galleryChar); const sc=A.galleryScreen(); const ri2=A.rigInfo(); return { kind: window.__JIU3D__.state.galleryChar, rig: g, screen: sc }; })()")
        gal[key] = info
        shot(f'10_gallery_{i}_{key}')
    for key, inf in gal.items():
        rg = inf.get('rig') or {}
        dl = rg.get('delta') or {}
        moving = any((dl.get(k) or 0) > 0.01 for k in ('LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg', 'LeftForeArm', 'RightForeArm', 'LeftLeg', 'RightLeg'))
        chk(f'gallery_{key}_glb_loaded_rig_animated', rg.get('totalBones', 0) >= 65 and rg.get('skinned') is True and moving and inf.get('screen') and inf['screen'].get('head', [0, 0])[1] < inf['screen'].get('feet', [0, 999])[1], {'bones': rg.get('bones'), 'totalBones': rg.get('totalBones'), 'skinned': rg.get('skinned'), 'motion': rg.get('motion'), 'delta': {k: dl.get(k) for k in ('LeftArm', 'RightArm', 'LeftUpLeg')}, 'screen': inf.get('screen') and {'feet': inf['screen'].get('feet'), 'head': inf['screen'].get('head')}})
    page.evaluate("window.__JIU3D__.setView('battle')")
    page.wait_for_timeout(500)

    # 3a) 몬스터 스폰: 성채 5종 + 다크엘프 4파생 + 킹 버그베어 + 모르가나 중간보스(이스터에그)
    page.evaluate("window.__JIU3D__.debugClearAllEnemies && window.__JIU3D__.debugClearAllEnemies()")
    page.wait_for_timeout(200)
    sp = {}
    keys8 = ['lycan', 'bugbear', 'ogre', 'dark_elf_warrior', 'dark_elf_archer', 'dark_elf_mage', 'dark_elf_guardian', 'king_bugbear']
    for i, key in enumerate(keys8):
        dx = 1.2 + (i % 3) * 1.1; dz = 0.4 + (i // 3) * 0.55
        r = page.evaluate("(a)=>window.__JIU3D__.debugSpawnAt(a.k, a.dx, a.dz)", {'k': key, 'dx': dx, 'dz': dz})
        sp[key] = r
    page.wait_for_timeout(700)
    v3 = V("v")
    en = {e['variant']: e for e in v3['models']['enemies']}
    ok_sp = all(sp[k] for k in sp) and all(k in en and en[k].get('rigJoints', 0) >= 1 and en[k].get('totalBones', 0) >= 65 for k in ['lycan', 'bugbear', 'ogre', 'dark_elf_warrior', 'dark_elf_archer', 'dark_elf_mage', 'dark_elf_guardian', 'king_bugbear'])
    chk('monsters_spawn_rig65_all8', ok_sp, {k: (en.get(k) or sp.get(k)) for k in sp})
    chk('dark_elf_4derived_weapons', en.get('dark_elf_warrior', {}).get('weapons') == ['sword:RightHand'] and en.get('dark_elf_archer', {}).get('weapons') == ['bow:LeftHand'] and en.get('dark_elf_mage', {}).get('weapons') == ['staff:RightHand'] and en.get('dark_elf_guardian', {}).get('weapons') == ['spear:RightHand'], {k: en.get(k, {}).get('weapons') for k in ['dark_elf_warrior', 'dark_elf_archer', 'dark_elf_mage', 'dark_elf_guardian']})
    chk('king_bugbear_boss_330cm', sp.get('king_bugbear') is not None and abs(en.get('king_bugbear', {}).get('base', 0) - 2.0625) < 0.01, en.get('king_bugbear'))
    shot('11_field_new_monsters')
    page.evaluate("window.__JIU3D__.debugClearAllEnemies && window.__JIU3D__.debugClearAllEnemies()")
    page.wait_for_timeout(250)

    # 3b) 모르가나 보스 스폰 → 거울 너머의 나 희귀 관계 + 이스터에그 대사
    egg = page.evaluate("window.__JIU3D__.debugMorganaEgg()")
    page.wait_for_timeout(500)
    v4 = V("v")
    has_mirror = page.evaluate("window.__JIU3D__.debugRelHas('거울 너머의 나')")
    chk('morgana_boss_spawn_egg_dialogue', egg and egg.get('variant') == 'morgana_boss' and v4['models']['morganaEgg'] and v4['models']['morganaEgg'].get('lines') == ['모르가나: …과거의 내 그림자인가.', '잔월의 심판관 모르가나: 배신한 나 자신이라니!'], v4['models']['morganaEgg'])
    chk('morgana_egg_relation_mirror_rare', has_mirror and has_mirror.get('achieved') is True and any('거울 너머의 나' in k for k in has_mirror.get('keys', [])) and v4['rel']['mirrorEntry'] and v4['rel']['mirrorEntry'].get('masked') is False and v4['rel']['mirrorEntry'].get('grade') == 'rare' and v4['rel']['mirrorEntry'].get('mods', {}).get('hitAdd') == 1, {'has': has_mirror, 'mirror': v4['rel']['mirrorEntry']})
    shot('12_morgana_boss_egg')
    page.evaluate("window.__JIU3D__.debugClearAllEnemies && window.__JIU3D__.debugClearAllEnemies()")
    page.wait_for_timeout(250)

    # 3c) 결투 승격 (1~2회 견제 대상 → 3회+ 호적수 승격)
    duel_ok = page.evaluate("""(async ()=>{ const A=window.__JIU3D__; const cid=window.__relTestId; const out=[];
        const wait=(ms)=>new Promise(r=>setTimeout(r,ms));
        for (let i=1;i<=3;i++){
          try { A.debugSetDuelRest('karina', 0); A.debugSetDuelRest(cid, 0); try{A.debugSetDuelEventCd(0);}catch(e){} try{A.debugDuelRestTick();}catch(e){} } catch(e){}
          let st;
          try { st = await A.debugDuelStart('karina', cid, 'friendly', {}); } catch(e){ out.push({err:String(e)}); break; }
          if (st && st.ok === false) { out.push({startFail: st}); break; }
          await wait(700);
          try { A.debugDuelSkipIntro && A.debugDuelSkipIntro(); } catch(e){}
          await wait(400);
          try { A.debugDuelForfeit(); } catch(e){ out.push({forfeitErr:String(e)}); }
          await wait(900);
          try { A.debugDuelExit(); } catch(e){}
          await wait(500);
          const v=A.v563(); const du=v.rel.duelInfo; const key=Object.keys(du).find(k=>k.indexOf(cid)>=0) || Object.keys(du)[0];
          out.push({ i, duel: key ? JSON.parse(JSON.stringify(du[key])) : null, hasJ: JSON.parse(JSON.stringify(A.debugRelHas('호적수'))), hasG: JSON.parse(JSON.stringify(A.debugRelHas('견제 대상'))) });
        }
        return out; })()""")
    chk('duel_1_2_gyeongje_3_hwajiksu_promotion', duel_ok and len(duel_ok) == 3 and duel_ok[0].get('duel', {}).get('n') == 1 and duel_ok[1].get('duel', {}).get('n') == 2 and duel_ok[2].get('duel', {}).get('n') == 3 and duel_ok[0].get('hasJ', {}).get('achieved') is False and duel_ok[1].get('hasJ', {}).get('achieved') is False and duel_ok[2].get('hasJ', {}).get('achieved') is True and duel_ok[2].get('hasG', {}).get('achieved') is True, duel_ok)
    page.evaluate("(()=>{ try{ window.__JIU3D__.debugDuelExit(); window.__JIU3D__.debugSetDuelRest('karina', 0); window.__JIU3D__.debugSetDuelRest(window.__relTestId, 0); window.__JIU3D__.debugDuelRestTick(); }catch(e){} })()")
    page.wait_for_timeout(800)

    # ── 4. 합성 시네마틱 v2 ──
    page.evaluate("window.__JIU3D__.openSheet('synth')")
    page.wait_for_timeout(400)
    ui0 = page.evaluate("""(()=>{ const sh=document.querySelector('#sheetModal .sheet'); const tabs=Array.from(document.querySelectorAll('#sheetTabs .v56-tab')); const act=tabs.find(t=>t.classList.contains('on'))||tabs[0]; const inact=tabs.find(t=>!t.classList.contains('on'))||tabs[1]; const cs=getComputedStyle(act), ci=inact?getComputedStyle(inact):null;
        const bef=getComputedStyle(sh,'::before'); const btn=document.querySelector('#sheetBody .v56-btn'); const chip=document.querySelector('#sheetBody .v56-chip');
        return { synthMode: sh.classList.contains('synth-mode'), tabBg: cs.backgroundColor, tabBgImg: cs.backgroundImage.slice(0,60), tabColor: cs.color, tabRadius: cs.borderRadius, inBg: ci?ci.backgroundColor:null, inBgImg: ci?ci.backgroundImage.slice(0,40):null, inColor: ci?ci.color:null,
          sheetBefore: bef.backgroundImage.slice(-60), dataTab: sh.getAttribute('data-tab'), btnBg: btn ? getComputedStyle(btn).backgroundColor : null, btnRadius: btn ? getComputedStyle(btn).borderRadius : null, btnShadow: btn ? getComputedStyle(btn).boxShadow.slice(0,40) : null, chipBg: chip ? getComputedStyle(chip).backgroundColor : null, tabsDisplay: tabs.length ? getComputedStyle(tabs[0].parentElement).display : null }; })()""")
    page.wait_for_timeout(500)
    shot('20_synth_modal_avatar_polish')
    chk('synth_modal_tabs_dark_gold_not_white', ui0['synthMode'] is True and 'linear-gradient' in (ui0['tabBgImg'] or '') and ui0['tabColor'] == 'rgb(18, 16, 10)' and ui0['tabRadius'] == '9px' and ui0['inColor'] == 'rgb(217, 207, 184)' and 'linear-gradient(rgba(17, 22, 25' in (ui0['inBgImg'] or '') and ui0['tabsDisplay'] == 'flex', ui0)
    chk('synth_modal_avatar_bg_altar_glass', 'fusion_altar_bg' in ui0['sheetBefore'] and ui0['dataTab'] == 'avatar' and ui0['btnBg'] and ('rgba(6, 10, 14' in ui0['btnBg'] or 'rgba(0, 0, 0, 0)' in ui0['btnBg']), ui0)

    # 4a) 아바타 합성 성공 (common ×4 → uncommon, 상위 등급 컬러 #5fe08a)
    page.evaluate("window.__JIU3D__.debugGiveSynthAvatars('common', 4)")
    page.wait_for_timeout(250)
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-fill-av\"]').click()")
    page.wait_for_timeout(200)
    page.evaluate("window.__origRandom = Math.random; Math.random = () => 0.01")
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-do-av\"]').click()")
    page.wait_for_timeout(450)
    f1 = V("v.fusion")
    chk('fusion_av_success_video_phase', f1['active'] is True and f1['phase'] == 'video' and f1['kind'] == 'av' and f1['success'] is True and f1['videoName'] == 'jiu_fusion_4s.mp4' and f1['color'] == '#5fe08a' and f1['rarity'] == 'uncommon' and f1['heroKey'] is not None, {k: f1.get(k) for k in ['active', 'phase', 'kind', 'success', 'videoName', 'color', 'rarity', 'heroKey', 'heroName']})
    shot('21_fusion_av_video_fusion4s')
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(700)
    f2 = V("v.fusion")
    chk('fusion_av_stage_altar_rune_fill_actor_walk_start', f2['phase'] == 'stage' and f2['cls'].find('stage3d') >= 0 if isinstance(f2['cls'], list) else ('stage3d' in f2['cls']) and f2['rune'] and f2['rune']['color'] == '#5fe08a' and f2['rune']['fill'] > 0.1 and f2['actorKey'] is not None and f2['daisPos'] is not None and f2['actorPos'] is not None and f2['actorPos']['z'] < f2['daisPos']['z'] - 0.5, {k: f2.get(k) for k in ['phase', 'cls', 'rune', 'actorKey', 'actorPos', 'daisPos', 'actorBones', 'actorTotalBones']})
    shot('22_fusion_av_stage_rune_charge')
    page.wait_for_timeout(1200)
    f3 = V("v.fusion")
    shot('23_fusion_av_stage_hero_walk')
    page.wait_for_timeout(1500)
    f4 = V("v.fusion")
    shot('24_fusion_av_stage_hero_on_altar')
    chk('fusion_av_hero_walks_onto_altar', f3['phase'] == 'stage' and f3['actorPos']['z'] > f2['actorPos']['z'] and f4['actorPos'] and abs(f4['actorPos']['z'] - f4['daisPos']['z']) < 0.25 and f4['rune']['fill'] == 1.0, {'f2': f2['actorPos'], 'f3': f3['actorPos'], 'f4': f4['actorPos'], 'dais': f4['daisPos'], 'fill4': f4['rune']})
    for _ in range(20):
        page.wait_for_timeout(300)
        f5 = V("v.fusion")
        if f5['active'] is False: break
    chk('fusion_av_ends_and_overlay_hidden', f5['active'] is False and f5['overlayHidden'] is True and f5['bodyClass'] is False, {k: f5.get(k) for k in ['active', 'phase', 'overlayHidden', 'bodyClass']})
    page.wait_for_timeout(300)
    shot('25_fusion_av_result_back')

    # 4b) 아바타 합성 실패 (common ×4 → 같은 등급 컬러 #cfd6e2)
    page.evaluate("window.__JIU3D__.debugGiveSynthAvatars('common', 4)")
    page.wait_for_timeout(200)
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-fill-av\"]').click()")
    page.wait_for_timeout(150)
    page.evaluate("Math.random = () => 0.99")
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-do-av\"]').click()")
    page.wait_for_timeout(400)
    ff = V("v.fusion")
    chk('fusion_av_fail_video_same_grade_color', ff['active'] is True and ff['success'] is False and ff['videoName'] == 'jiu_fusion_fail_3s.mp4' and ff['color'] == '#cfd6e2' and ff['rarity'] == 'common', {k: ff.get(k) for k in ['active', 'success', 'videoName', 'color', 'rarity']})
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(900)
    ff2 = V("v.fusion")
    shot('26_fusion_av_fail_stage')
    chk('fusion_av_fail_stage_rune_grade_color', ff2['phase'] == 'stage' and ff2['rune'] and ff2['rune']['color'] == '#cfd6e2' and ff2['actorKey'] is not None, {k: ff2.get(k) for k in ['phase', 'rune', 'actorKey', 'actorPos']})
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(400)
    ff3 = V("v.fusion")
    chk('fusion_av_fail_skip_ends', ff3['active'] is False and ff3['overlayHidden'] is True, {k: ff3.get(k) for k in ['active', 'overlayHidden']})
    page.evaluate("Math.random = window.__origRandom")
    page.wait_for_timeout(200)

    # 4c) 스킬북 합성 — 고딕 대도서관 v2 (성공: 윗등급 색 룬 번쩍 + 45° 페이지 / 실패: 바람→잔잔 + 기존 등급 색 룬)
    page.evaluate("window.__JIU3D__.openSheet('synth')")
    page.wait_for_timeout(250)
    page.evaluate("document.querySelector('#sheetTabs [data-act=\"synth-tab\"][data-tab=\"book\"]').click()")
    page.wait_for_timeout(400)
    ui1 = page.evaluate("""(()=>{ const sh=document.querySelector('#sheetModal .sheet'); const bef=getComputedStyle(sh,'::before'); return { dataTab: sh.getAttribute('data-tab'), before: bef.backgroundImage.slice(-60) }; })()""")
    shot('30_synth_modal_book_polish')
    chk('synth_modal_book_bg_library', ui1['dataTab'] == 'book' and 'book_library_bg' in ui1['before'], ui1)
    page.evaluate("window.__JIU3D__.debugGiveBooks(null, 4)")
    page.wait_for_timeout(200)
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-fill-bk\"]').click()")
    page.wait_for_timeout(200)
    page.evaluate("Math.random = () => 0.01")
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-do-bk\"]').click()")
    page.wait_for_timeout(400)
    b1 = V("v.fusion")
    chk('fusion_book_success_video_phase', b1['active'] is True and b1['phase'] == 'video' and b1['kind'] == 'book' and b1['success'] is True and b1['videoName'] == 'jiu_book_fusion_3s.mp4' and b1['color'] == '#5fe08a' and b1['gradeColor'] == '#cfd6e2', {k: b1.get(k) for k in ['active', 'phase', 'kind', 'success', 'videoName', 'color', 'gradeColor']})
    shot('31_fusion_book_video_book3s')
    _s1 = V("v.fusion")
    if _s1['active'] is False:
        page.evaluate("window.__JIU3D__.fusionStart('book', true, 'common', 'uncommon', '심층 사격 스킬북'); window.__JIU3D__.fusionSkip()")
    elif _s1['phase'] == 'video':
        page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(420)
    b2 = V("v.fusion")
    shot('32_fusion_book_gust_rune')
    b3 = b2
    for _ in range(30):
        b3 = V("v.fusion")
        if b3.get('book') and b3['book']['flash'] > 0.05 and b3['book']['pagesAlive'] > 0: break
        page.wait_for_timeout(45)
    shot('33_fusion_book_pages_45deg_flash')
    chk('fusion_book_success_stage_library_gust_pages_flash', b2['phase'] == 'stage' and 'stage2d' in b2['cls'] and b2.get('book') and b2['book']['bgLoaded'] is True and b2['book']['maskLoaded'] is True and b2['book']['windK'] > 0.5 and b3['book']['pagesAlive'] > 0 and b3['book']['flash'] > 0.05 and b3['book']['runeColor'] == '#5fe08a' and b2['color'] == '#5fe08a' and b2['gradeColor'] == '#cfd6e2', {'b2': b2.get('book'), 'b3': b3.get('book'), 'color': b2.get('color'), 'gradeColor': b2.get('gradeColor')})
    for _ in range(20):
        page.wait_for_timeout(300)
        b4 = V("v.fusion")
        if b4['active'] is False: break
    chk('fusion_book_success_ends', b4['active'] is False and b4['overlayHidden'] is True, {k: b4.get(k) for k in ['active', 'overlayHidden']})

    # 스킬북 실패
    page.evaluate("window.__JIU3D__.debugGiveBooks(null, 4)")
    page.wait_for_timeout(200)
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-fill-bk\"]').click()")
    page.wait_for_timeout(150)
    page.evaluate("Math.random = () => 0.99")
    page.evaluate("document.querySelector('#sheetBody [data-act=\"synth-do-bk\"]').click()")
    page.wait_for_timeout(400)
    bf = V("v.fusion")
    chk('fusion_book_fail_video_phase', bf['active'] is True and bf['success'] is False and bf['videoName'] == 'jiu_book_fail_3s.mp4' and bf['color'] == '#cfd6e2', {k: bf.get(k) for k in ['active', 'success', 'videoName', 'color', 'gradeColor']})
    _s2 = V("v.fusion")
    if _s2['active'] is False:
        page.evaluate("window.__JIU3D__.fusionStart('book', false, 'common', 'common', '심층 사격 스킬북'); window.__JIU3D__.fusionSkip()")
    elif _s2['phase'] == 'video':
        page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(260)
    bf1 = V("v.fusion")
    shot('34_fusion_book_fail_strong_wind')
    bf2 = bf1
    for _ in range(70):
        bf2 = V("v.fusion")
        _bk = bf2.get('book') or {}
        if _bk.get('windK', 1) < 0.45 and _bk.get('runeAlpha', 0) > 0.1: break
        page.wait_for_timeout(70)
    shot('35_fusion_book_fail_calm_rune')
    chk('fusion_book_fail_wind_settles_grade_color_rune', bf1['book']['windK'] > bf2['book']['windK'] and bf2['book']['windK'] < 0.6 and bf2['book']['pagesTotal'] == 0 and bf2['book']['runeColor'] == '#cfd6e2' and bf2['book']['runeAlpha'] > 0.1 and bf1['book']['windK'] > 0.7, {'bf1': bf1.get('book'), 'bf2': bf2.get('book')})
    page.evaluate("window.__JIU3D__.fusionSkip()")
    page.wait_for_timeout(350)
    page.evaluate("Math.random = window.__origRandom")
    page.evaluate("window.__JIU3D__.closeSheet(); window.__JIU3D__.debugCloseAll();")
    page.wait_for_timeout(300)

    # ── 5. 전몰 사망 3초 시네마틱 ──
    d1 = page.evaluate("window.__JIU3D__.debugDeathCine('검증 전몰')")
    page.wait_for_timeout(600)
    dsrc = page.evaluate("(()=>{ const v=document.getElementById('deathVideo'); const el=document.getElementById('deathCine'); return { hidden: el.hidden, src: v.currentSrc.split('/').pop(), ready: v.readyState, sub: document.getElementById('dcSub').textContent }; })()")
    shot('40_death_cine')
    chk('death_cine_mp4_connected', d1 is True and dsrc['hidden'] is False and dsrc['src'] == 'jiu_death_3s.mp4' and '검증 전몰' in dsrc['sub'], dsrc)
    page.evaluate("window.__JIU3D__.debugDeathCineEnd()")
    page.wait_for_timeout(300)
    d2 = page.evaluate("(()=>{ return { hidden: document.getElementById('deathCine').hidden }; })()")
    chk('death_cine_close', d2['hidden'] is True, d2)
    # 실제 전몰 훅(v56FallCompanion) → jiu_death_3s.mp4 자동 재생
    page.evaluate("(()=>{ const A=window.__JIU3D__; const c=A.debugMakeComp('common', null, '전몰검증'); window.__fallId = c.id; A.debugSetParty([c.id]); })()")
    page.wait_for_timeout(600)
    fd = page.evaluate("(()=>{ const A=window.__JIU3D__; const r=A.debugDownCompanion(); const v=document.getElementById('deathVideo'); return { r, hidden: document.getElementById('deathCine').hidden, src: v.currentSrc.split('/').pop(), active: !!A.fusionInfo && (A.v563().fusion.deathActive) }; })()")
    page.wait_for_timeout(400)
    shot('41_death_cine_real_fallen')
    chk('death_cine_triggered_by_real_fallen', fd['r'] and fd['r'].get('fallen') and len(fd['r']['fallen']) >= 1 and fd['hidden'] is False and fd['src'] == 'jiu_death_3s.mp4', fd)
    page.evaluate("window.__JIU3D__.debugDeathCineEnd()")
    page.wait_for_timeout(300)

    # ── 최종: error 0 · emoji 0 · 키 불변 ──
    page.wait_for_timeout(400)
    vf = V("v")
    real = [e for e in errs if 'WebGL' not in e and 'GPU stall' not in e and 'GL Driver' not in e and 'context' not in e.lower()]
    chk('final_err0_emoji0_keys', len(real) == 0 and vf['errN'] == 0 and vf['emojiBody'] == 0 and set(vf['saveKeys']).issubset({'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}), {'errN': vf['errN'], 'errs': vf['errs'], 'real': real[:6], 'emoji': vf['emojiBody'], 'keys': vf['saveKeys']})
    rep['info']['missing_404'] = sorted(set(missing))
    rep['info']['final_v563'] = {k: vf.get(k) for k in ['version', 'badge', 'title', 'rel', 'models', 'cmd', 'fusion', 'errN', 'emojiBody', 'saveKeys']}
    rep['elapsed'] = round(time.time() - t0, 1)
    b.close()

json.dump(rep, open(f'{OUT}/v5_6_3_verify_a.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
passed = sum(1 for v in rep['checks'].values() if v); total = len(rep['checks'])
print(f'TOTAL {total} · PASS {passed} · FAIL {total - passed}')
