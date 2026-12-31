#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.31 통합 패치 — index.html (v5.6.30) + assets/town_npcs_data.js + 2D cutout 캐시버스팅 JS 3종."""
import sys, os, hashlib, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(HERE, 'v5631_module.js')
BACKUP = os.path.join(HERE, 'backup')


def main():
    os.makedirs(BACKUP, exist_ok=True)
    s = open(SRC, encoding='utf-8').read()
    orig_len = len(s)
    if 'v5.6.31 통합 모듈' in s:
        raise SystemExit('already patched')
    if not os.path.exists(os.path.join(BACKUP, 'index_before_v5631.html')):
        shutil.copyfile(SRC, os.path.join(BACKUP, 'index_before_v5631.html'))

    def rep(name, old, new, count=1):
        nonlocal s
        c = s.count(old)
        if c != count:
            raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:120]!r}')
        s = s.replace(old, new)

    # ── 1) 버전 문자열 4곳 ──
    rep('title', '<title>《JIU ONLINE》 3D · v5.6.30 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.31 · 태초의 섬</title>')
    rep('badge', '<span class="hud-badge">3D · v5.6.30</span>', '<span class="hud-badge">3D · v5.6.31</span>')
    rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.30</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.31</div>')
    rep('dyn title', "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.30 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.30 · ' + label);",
        "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.31 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.31 · ' + label);")

    # ── 2) HERO_ICON_VER 5631 + 전 등급 아이콘 24종 등록 ──
    rep('HERO_ICON_VER', "const HERO_ICON_VER = '5627';   // v5.6.27: ?v=5627 캐시 버스팅 — 정식 스킬 아이콘 3배치 17종 + 도크 엠블럼 5종",
        "const HERO_ICON_VER = '5631';   // v5.6.31: ?v=5631 캐시 버스팅 — 전 등급 풀컬러 스킬 아이콘 24종 (매직5·희귀5·영웅5·전설8·그림자 소환1) 연결")
    rep('HERO_ICONS new 24', "  morgas_blood_slam: 'assets/icons/morgas_blood_slam.webp?v=5629',   // v5.6.29: 모르가스 「핏빛 대지 강타」 전용 아이콘 (플립북 f5 로컬 크롭 · 0 크레딧)\n};",
        "  morgas_blood_slam: 'assets/icons/morgas_blood_slam.webp?v=5629',   // v5.6.29: 모르가스 「핏빛 대지 강타」 전용 아이콘 (플립북 f5 로컬 크롭 · 0 크레딧)\n"
        "  /* v5.6.31 — 전 등급 풀컬러 스킬 아이콘 24종 (art_20270101_*_icons · 256px 무손실 WebP) */\n"
        "  magic_steel_vortex: 'assets/icons/magic_steel_vortex.webp?v=' + HERO_ICON_VER,\n"
        "  magic_yeonhwan_dagger: 'assets/icons/magic_yeonhwan_dagger.webp?v=' + HERO_ICON_VER,\n"
        "  magic_precision_shot: 'assets/icons/magic_precision_shot.webp?v=' + HERO_ICON_VER,\n"
        "  magic_scorch: 'assets/icons/magic_scorch.webp?v=' + HERO_ICON_VER,\n"
        "  magic_whirl_spear: 'assets/icons/magic_whirl_spear.webp?v=' + HERO_ICON_VER,\n"
        "  rare_holy_slash: 'assets/icons/rare_holy_slash.webp?v=' + HERO_ICON_VER,\n"
        "  rare_ice_arrow: 'assets/icons/rare_ice_arrow.webp?v=' + HERO_ICON_VER,\n"
        "  rare_chain_lightning: 'assets/icons/rare_chain_lightning.webp?v=' + HERO_ICON_VER,\n"
        "  rare_sky_thrust: 'assets/icons/rare_sky_thrust.webp?v=' + HERO_ICON_VER,\n"
        "  rare_dead_grasp: 'assets/icons/rare_dead_grasp.webp?v=' + HERO_ICON_VER,\n"
        "  epic_judgment_drop: 'assets/icons/epic_judgment_drop.webp?v=' + HERO_ICON_VER,\n"
        "  epic_binding_arrow: 'assets/icons/epic_binding_arrow.webp?v=' + HERO_ICON_VER,\n"
        "  epic_frost_chain: 'assets/icons/epic_frost_chain.webp?v=' + HERO_ICON_VER,\n"
        "  epic_dragon_shock: 'assets/icons/epic_dragon_shock.webp?v=' + HERO_ICON_VER,\n"
        "  epic_wraith_burst: 'assets/icons/epic_wraith_burst.webp?v=' + HERO_ICON_VER,\n"
        "  leg_fate_cut: 'assets/icons/leg_fate_cut.webp?v=' + HERO_ICON_VER,\n"
        "  leg_meteor: 'assets/icons/leg_meteor.webp?v=' + HERO_ICON_VER,\n"
        "  leg_storm_barrage: 'assets/icons/leg_storm_barrage.webp?v=' + HERO_ICON_VER,\n"
        "  leg_true_shot: 'assets/icons/leg_true_shot.webp?v=' + HERO_ICON_VER,\n"
        "  leg_judgment_bolt: 'assets/icons/leg_judgment_bolt.webp?v=' + HERO_ICON_VER,\n"
        "  leg_crescendo: 'assets/icons/leg_crescendo.webp?v=' + HERO_ICON_VER,\n"
        "  leg_sky_piercer: 'assets/icons/leg_sky_piercer.webp?v=' + HERO_ICON_VER,\n"
        "  leg_soul_lord: 'assets/icons/leg_soul_lord.webp?v=' + HERO_ICON_VER,\n"
        "  leg_shadow_summon: 'assets/icons/leg_shadow_summon.webp?v=' + HERO_ICON_VER,\n"
        "};")
    # 네크로 3종 아이콘 → 전 등급 신규 풀컬러로 통일
    rep('blade icons', "  blade_steel_whirl: 'assets/icons/blade_steel_whirl.webp?v=' + HERO_ICON_VER,\n  blade_holy_slash: 'assets/icons/blade_holy_slash.webp?v=' + HERO_ICON_VER,\n  blade_judgment_drop: 'assets/icons/blade_judgment_drop.webp?v=' + HERO_ICON_VER,\n  blade_fate_cleave: 'assets/icons/blade_fate_cleave.webp?v=' + HERO_ICON_VER,",
        "  blade_steel_whirl: 'assets/icons/magic_steel_vortex.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 매직 풀컬러 통일 */\n  blade_holy_slash: 'assets/icons/rare_holy_slash.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 희귀 풀컬러 통일 */\n  blade_judgment_drop: 'assets/icons/epic_judgment_drop.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 영웅 풀컬러 통일 */\n  blade_fate_cleave: 'assets/icons/leg_fate_cut.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 전설 풀컬러 통일 */")
    rep('necro grasp icon', "  necro_grasp_of_dead: 'assets/icons/necro_grasp_of_dead.webp?v=' + HERO_ICON_VER,",
        "  necro_grasp_of_dead: 'assets/icons/rare_dead_grasp.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 희귀 풀컬러 통일 */")
    rep('necro wraith icon', "  necro_wraith_burst: 'assets/icons/necro_wraith_burst.webp?v=' + HERO_ICON_VER,",
        "  necro_wraith_burst: 'assets/icons/epic_wraith_burst.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 영웅 풀컬러 통일 */")
    rep('necro soul icon', "  necro_soul_monarch: 'assets/icons/necro_soul_monarch.webp?v=' + HERO_ICON_VER,",
        "  necro_soul_monarch: 'assets/icons/leg_soul_lord.webp?v=' + HERO_ICON_VER,   /* v5.6.31: 전설 풀컬러 통일 */")
    # MS_SKILL_ICON_IMG — 엘린 정밀 사격 + 매직/희귀 신규 아이콘
    rep('MS_SKILL_ICON_IMG', "  lancer_common_m: HERO_ICONS.common_piercing_thrust,\n  elin: HERO_ICONS.elin_bow_1,\n};",
        "  lancer_common_m: HERO_ICONS.common_piercing_thrust,\n"
        "  elin: HERO_ICONS.magic_precision_shot,   /* v5.6.31: 매직 · 정밀 사격 풀컬러 아이콘 통일 */\n"
        "  assassin_uncommon_m: HERO_ICONS.magic_yeonhwan_dagger,   /* v5.6.31: 매직 · 연환 단검 */\n"
        "  lancer_uncommon_f: HERO_ICONS.magic_whirl_spear,   /* v5.6.31: 매직 · 회오리 창 */\n"
        "  lancer_rare_m: HERO_ICONS.rare_sky_thrust,   /* v5.6.31: 희귀 · 파천 창격 */\n"
        "};")
    # KS_ICON_IMG — KS 4종 → 전 등급 풀컬러 아이콘
    rep('KS_ICON_IMG', "const KS_ICON_IMG = {\n  ks_ic_steel_vortex: HERO_ICONS.blade_steel_whirl,\n  ks_ic_sacred_slash: HERO_ICONS.blade_holy_slash,\n  ks_ic_judgment_drop: HERO_ICONS.blade_judgment_drop,\n  ks_ic_fate_cut: HERO_ICONS.blade_fate_cleave,\n};",
        "const KS_ICON_IMG = {   /* v5.6.31: KS 4종도 전 등급 풀컬러 아이콘으로 통일 (매직·희귀·영웅·전설) */\n  ks_ic_steel_vortex: HERO_ICONS.magic_steel_vortex,\n  ks_ic_sacred_slash: HERO_ICONS.rare_holy_slash,\n  ks_ic_judgment_drop: HERO_ICONS.epic_judgment_drop,\n  ks_ic_fate_cut: HERO_ICONS.leg_fate_cut,\n};")

    # ── 3) 세이렌 「그림자 비기」 → 전설 「그림자 소환 (일어나라)」 정식 액티브 등록 ──
    old_seiren_ult = ("  seiren_ultimate: { id: 'seiren_ultimate', key: 'seiren', slot: 3, bookId: 'book_shadow_raise', bookName: '그림자 소환 스킬북', name: '그림자 비기', icon: HERO_ICONS.seiren_ultimate, mp: 14, cdMs: 18000, color: '#c07cff', kind: 'ultimate', mult: 2.8,\n"
                      "    desc: '그림자 군주 강림 — 광역 폭발' },")
    new_shadow = ("  leg_shadow_summon: { id: 'leg_shadow_summon', key: 'seiren', slot: 3, bookId: 'book_shadow_raise', bookName: '그림자 소환 스킬북', name: '그림자 소환', icon: HERO_ICONS.leg_shadow_summon, mp: 16, cdMs: 20000, color: '#c07cff', kind: 'shadow_summon', mult: 1.1,\n"
                  "    desc: '전설 「그림자 소환 (일어나라)」 — 최근 2시간 내 처치한 일반 몬스터(보스·정예 제외) 중 가장 강한 1마리의 그림자를 60초간 원본 110%의 하수인으로 소환한다 · 레벨 차 보정: 시전자보다 낮은 레벨 +2%/Lv(상한 +30%) · 높은 레벨 -4%/Lv(하한 40%) · 전설 스킬북(book_shadow_raise)' },")
    rep('seiren_ultimate → leg_shadow_summon', old_seiren_ult, new_shadow)
    rep('HERO_SKILL_ORDER seiren', "const HERO_SKILL_ORDER = { seiren: ['seiren_clone', 'seiren_flurry', 'seiren_assassinate', 'seiren_ultimate'] };",
        "const HERO_SKILL_ORDER = { seiren: ['seiren_clone', 'seiren_flurry', 'seiren_assassinate', 'leg_shadow_summon'] };   /* v5.6.31: 3번째 스킬북 슬롯 = 전설 「그림자 소환 (일어나라)」 */")

    # ── 4) triggerAllyAttack — 공용 학습 스킬(v5631SkillDef) 시전 분기 ──
    rep('triggerAllyAttack v5631 branch',
        "        u.heroCd[d.id] = (hs.cdMs / 1000) * (1 - (c.cdReduce || 0));   // v5.6.29: 참모/군사 오라 쿨 -2%/-5%\n        u.mp -= hs.mp;\n        sk = d; heroActive = hs; break;\n      }\n    }\n  }",
        "        u.heroCd[d.id] = (hs.cdMs / 1000) * (1 - (c.cdReduce || 0));   // v5.6.29: 참모/군사 오라 쿨 -2%/-5%\n        u.mp -= hs.mp;\n        sk = d; heroActive = hs; break;\n"
        "      } else if (typeof v5631SkillDef === 'function' && v5631SkillDef(d.id)) {\n"
        "        /* v5.6.31: 스킬북으로 습득한 공용 스킬 (일반·매직·희귀·영웅·전설) */\n"
        "        const hs1 = v5631SkillDef(d.id);\n"
        "        if (!u.heroCd) u.heroCd = {};\n"
        "        if ((u.heroCd[d.id] || 0) > 0) continue;\n"
        "        if (u.mp < hs1.mp) continue;\n"
        "        u.heroCd[d.id] = (hs1.cdMs / 1000) * (1 - (c.cdReduce || 0));\n"
        "        u.mp -= hs1.mp;\n"
        "        sk = d; heroActive = hs1; break;\n"
        "      }\n    }\n  }")

    # ── 5) dealAllyHit — _hs 조회 + 공용 스킬 시전 분기 ──
    rep('dealAllyHit _hs', "    const _hs = (u.castHeroSkill && HERO_ACTIVE_SKILLS[u.castHeroSkill]) || null;",
        "    const _hs = (u.castHeroSkill && HERO_ACTIVE_SKILLS[u.castHeroSkill]) || ((typeof v5631SkillDef === 'function') ? v5631SkillDef(u.castHeroSkill) : null);   /* v5.6.31: 공용 학습 스킬 포함 */")
    rep('dealAllyHit shared branch', "    if (_hs && _hs.kind === 'summon') seirenCloneCastSummon();\n    if (c.key === 'karina') {",
        "    if (_hs && _hs.kind === 'summon') seirenCloneCastSummon();\n"
        "    if (typeof v5631ShouldSharedCast === 'function' && v5631ShouldSharedCast(c, _hs)) {\n"
        "      /* v5.6.31 — 공용 스킬(일반·매직·희귀·영웅·전설) · 전설 「그림자 소환」 시전 */\n"
        "      try { v5631SharedCast(u, c, e, dmg, hitY, _hs); } catch (err) { try { window.__errors && window.__errors.push('v5631cast:' + (err && err.message)); } catch (e2) {} }\n"
        "    } else if (c.key === 'karina') {")

    # ── 6) killEnemy — 그림자 소환 기억 (최근 처치 일반 몬스터 최강 1마리) ──
    rep('killEnemy shadow record', "  save.kills++;\n  try { v56OnKill(e); } catch (err) { v56Err('onKill', err); }",
        "  save.kills++;\n  try { if (typeof v5631RecordKill === 'function') v5631RecordKill(e, killer); } catch (errSR) {}   /* v5.6.31: 그림자 소환 기억 */\n  try { v56OnKill(e); } catch (err) { v56Err('onKill', err); }")

    # ── 6-B) v5.6.31 P0 (#75836·#75841·#75850·#75861·#75877·#75880·#75909): 마스크 캐시 버스팅 ──
    rep('mask island ver', "island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5627', w: 4224, h: 2376 },",
        "island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5631', w: 4224, h: 2376 },   /* v5.6.31: 고블린 동굴 입구→보스 포탈 투명 walk=0 제거·3.0wu 통로 개방 */")
    rep('mask silver ver', "silver_citadel: { dir: 'assets/maps/silver_v4/', meta: 'mask_meta.json', ver: '5623', w: 4224, h: 2376 },",
        "silver_citadel: { dir: 'assets/maps/silver_v4/', meta: 'mask_meta.json', ver: '5631', w: 4224, h: 2376 },   /* v5.6.31: to_boss_gate·to_spider_corridor 주변 투명 walk=0 제거 */")
    # ── 6-C) v5.6.31 #75899: 세이렌 그림자 분신이 나무 울타리·건물 그림자 위에 겹쳐 뜨지 않도록 shade 스냅 강화 ──
    rep('shadow cand shade', "const ok = !islandMaskBlocked(cp2.x, cp2.z, UNIT_COL_R) && !collidesAt(cp2.x, cp2.z, UNIT_COL_R);",
        "const ok = !islandMaskBlocked(cp2.x, cp2.z, UNIT_COL_R) && !collidesAt(cp2.x, cp2.z, UNIT_COL_R) && (!(ISLAND_MASK_ROWS && maskMapKey === state.map) || ((typeof islandShadeAt === 'function' ? islandShadeAt(cp2.x, cp2.z) : 0) <= 0.45));   /* v5.6.31 #75899: 나무 울타리·그늘 위치 회피 */")
    rep('shadow fallback', "if (picked) { tx = picked.x; tz = picked.z; found = true; } else { tx = L.x - 0.55; tz = L.z + 0.15; }",
        "if (picked) { tx = picked.x; tz = picked.z; found = true; } else { let _bestS = 9e9, _bp = null; for (let _ci = 0; _ci < CAND.length; _ci++) { const _pt = candPoint(CAND[_ci]); const _sh = (ISLAND_MASK_ROWS && maskMapKey === state.map && typeof islandShadeAt === 'function') ? islandShadeAt(_pt.x, _pt.z) : 0; const _sc = (_pt.ok ? 0 : 10) + _sh; if (_sc < _bestS) { _bestS = _sc; _bp = _pt; } } if (_bp) { tx = _bp.x; tz = _bp.z; } else { tx = L.x - 0.55; tz = L.z + 0.15; } }   /* v5.6.31 #75899: 최후 후보도 그늘(울타리) 최소 자리 */")
    rep('shadow spawn shade', "_shd > 0.55) {", "_shd > 0.35) {   /* v5.6.31 #75899: 스폰 스냅 그늘 허용치 강화 */")

    # ── 7) initCodexSynth — 합성 카탈로그에 공용 스킬북 23종 합류 + 메테오 전설 승격 ──
    rep('initCodexSynth books',
        "  try { if (KS && CS && CS.synth) CS.configure({ books: KS.buildSynthCatalog(CS.synth.books()) }); } catch (e) {}",
        "  try { if (CS && CS.synth) CS.configure({ books: (typeof v5631BuildBooks === 'function') ? v5631BuildBooks(KS ? KS.buildSynthCatalog(CS.synth.books()) : CS.synth.books()) : KS.buildSynthCatalog(CS.synth.books()) }); } catch (e) {}   /* v5.6.31: 공용 스킬북 23종 합류 + 메테오 전설 승격 */")

    # ── 8) boot — v5631BootInit (전 등급 공용 스킬북 1권씩 지급) ──
    rep('boot v5631BootInit', "  initCodexSynth(); // v5.6: 도감(정수 153종) · 합성 · 일일 퀘스트 (별도 키 jiu3d_v5_codex_synth)\n",
        "  initCodexSynth(); // v5.6: 도감(정수 153종) · 합성 · 일일 퀘스트 (별도 키 jiu3d_v5_codex_synth)\n"
        "  try { v5631BootInit(); } catch (e) {}   // v5.6.31: [내 아이템] 전 등급 공용 스킬북 1권씩 지급\n")

    # ── 9) 메인 루프 + 프리로드 ──
    rep('main loop updateV5631', "  try { updateV5630(dt); } catch (e) {}   // v5.6.30: 전설 4인 고유 스킬 플립북·데칼·유도 미사일·카이엔 도약·NPC 대타 스왑\n",
        "  try { updateV5630(dt); } catch (e) {}   // v5.6.30: 전설 4인 고유 스킬 플립북·데칼·유도 미사일·카이엔 도약·NPC 대타 스왑\n"
        "  try { updateV5631(dt); } catch (e) {}   // v5.6.31: 그림자 소환수 추적·공격·만료\n")
    rep('preload v5631', "    try { v5630Preload(); } catch (e) {}   // v5.6.30: 전설 4인 고유 스킬 시트·데칼·링·유도 미사일·망토 텍스처 프리로드\n",
        "    try { v5630Preload(); } catch (e) {}   // v5.6.30: 전설 4인 고유 스킬 시트·데칼·링·유도 미사일·망토 텍스처 프리로드\n"
        "    try { v5631Preload(); } catch (e) {}   // v5.6.31: 일반 5/5 · 매직 5/5 플립북 10장 프리로드\n")

    # ── 10) 전설 3인 2D 로열 망토 전신 누끼 교체 — FUSION_2D_META + 캐시 버스팅 ──
    rep('FUSION_2D_META bella', "  'bella': { cx: 0.5260, bot: 0.0208, ch: 0.9167, cw: 0.6701 },",
        "  'bella': { cx: 0.5087, bot: 0.0208, ch: 0.9167, cw: 0.9086 },   /* v5.6.31: 2D 로열 망토 전신 누끼 교체 */")
    rep('FUSION_2D_META kaien', "  'kaien': { cx: 0.5116, bot: 0.0234, ch: 0.9253, cw: 0.8912 },",
        "  'kaien': { cx: 0.5127, bot: 0.0234, ch: 0.9236, cw: 0.8889 },   /* v5.6.31: 2D 로열 망토 전신 누끼 교체 */")
    rep('FUSION_2D_META arin', "  'arin': { cx: 0.4884, bot: 0.0243, ch: 0.9418, cw: 0.6516 },",
        "  'arin': { cx: 0.5110, bot: 0.0243, ch: 0.9462, cw: 0.8646 },   /* v5.6.31: 2D 로열 망토 전신 누끼 교체 */")
    rep('fusionCutoutUrl ver', "  return 'assets/fullbody_2d/fb_' + key + '_cutout.webp?v=5619';",
        "  return 'assets/fullbody_2d/fb_' + key + '_cutout.webp?v=5631';   /* v5.6.31: ?v=5631 캐시 버스팅 */")
    rep('cathedral script ver', '<script src="assets/cathedral_2d_v5614.js?v=5615"></script>', '<script src="assets/cathedral_2d_v5614.js?v=5631"></script>')

    # ── 11) 모듈 삽입 (boot() 바로 위) ──
    tail = '\nboot();\n})();'
    if s.count(tail) != 1:
        raise SystemExit('FAIL tail anchor %d' % s.count(tail))
    mod = open(MOD, encoding='utf-8').read()
    if '\nboot();' in mod:
        raise SystemExit('module contains boot anchor!')
    s = s.replace(tail, '\n/* ═════════════ v5.6.31 통합 모듈 (0 크레딧) ═════════════ */\n' + mod + '\nboot();\n})();')

    open(SRC, 'w', encoding='utf-8').write(s)
    print('PATCHED index.html', orig_len, '->', len(s), '· md5', hashlib.md5(s.encode('utf-8')).hexdigest())

    # ── 12) assets/town_npcs_data.js — 마을 NPC 고유 이름 (#74952 · #74954) ──
    P2 = os.path.join(ROOT, 'assets/town_npcs_data.js')
    t = open(P2, encoding='utf-8').read()
    if not os.path.exists(os.path.join(BACKUP, 'town_npcs_data_before_v5631.js')):
        shutil.copyfile(P2, os.path.join(BACKUP, 'town_npcs_data_before_v5631.js'))

    def rep2(name, old, new):
        nonlocal t
        c = t.count(old)
        if c != 1:
            raise SystemExit(f'FAIL npc[{name}] count={c}')
        t = t.replace(old, new)
    rep2('ti_potion 미나', "      name: '물약 상인', nameplate: '물약 상인', title: '잡화 상점 주인', place: '잡화 상점 앞',",
         "      name: '미나', nameplate: '물약 상인 미나', title: '잡화 상점 주인 미나', place: '잡화 상점 앞',   /* v5.6.31: ① 태초의 섬 NPC 고유 이름 */")
    rep2('ti_skillbook 도현', "      name: '스킬북 상인', nameplate: '스킬북 상인', title: '우물가 이야기꾼', place: '우물 광장',",
         "      name: '도현', nameplate: '스킬북 상인 도현', title: '우물가 이야기꾼 도현', place: '우물 광장',   /* v5.6.31 */")
    rep2('ti_weapon 철수', "      name: '무기 상인', nameplate: '무기 상인', title: '대장장이', place: '대장장이 앞',",
         "      name: '철수', nameplate: '무기 상인 철수', title: '마을 대장장이 철수', place: '대장장이 앞',   /* v5.6.31 */")
    rep2('sc_potion 엘레나', "      name: '물약 상인', nameplate: '물약 상인', title: '시장 상점가 약재상', place: '분수 광장 북동 · 시장 상점가 앞',",
         "      name: '엘레나', nameplate: '물약 상인 엘레나', title: '시장 상점가 약재상 엘레나', place: '분수 광장 북동 · 시장 상점가 앞',   /* v5.6.31: ③ 백은의 성채 NPC 고유 이름 */")
    rep2('sc_skillbook 비비안', "      name: '스킬북 상인', nameplate: '스킬북 상인', title: '백은 서기관', place: '분수 광장 북측',",
         "      name: '비비안', nameplate: '스킬북 상인 비비안', title: '백은 서기관 비비안', place: '분수 광장 북측',   /* v5.6.31 */")
    rep2('sc_weapon 마르쿠스', "      name: '무기 상인', nameplate: '무기 상인', title: '백은 성채 무기 명장', place: '대장장이 앞',",
         "      name: '마르쿠스', nameplate: '무기 상인 마르쿠스', title: '백은 성채 무기 명장 마르쿠스', place: '대장장이 앞',   /* v5.6.31 */")
    open(P2, 'w', encoding='utf-8').write(t)
    print('PATCHED town_npcs_data.js', len(t))

    # ── 13) 2D 누끼 캐시 버스팅 — 참조 스크립트 ASSET_VER 5631 ──
    for rel, old, new in [
        ('assets/cathedral_2d_v5614.js', "  var ASSET_VER = '5617';", "  var ASSET_VER = '5631';"),
        ('assets/jiu3d_hero_stories_ui.js', "  var ASSET_VER = '5615';", "  var ASSET_VER = '5631';"),
        ('assets/jiu3d_hideout_v5617.js', "  var ASSET_VER = '5625';", "  var ASSET_VER = '5631';"),
    ]:
        p = os.path.join(ROOT, rel)
        x = open(p, encoding='utf-8').read()
        if x.count(old) != 1:
            raise SystemExit(f'FAIL assetver[{rel}] count={x.count(old)}')
        x = x.replace(old, new)
        open(p, 'w', encoding='utf-8').write(x)
        print('PATCHED', rel)


if __name__ == '__main__':
    main()
