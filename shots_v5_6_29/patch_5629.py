#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.29 통합 패치 — index.html (v5.6.28 md5 0dd804fe…) → v5.6.29 (모듈 삽입 전)."""
import sys, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(HERE, 'v5629_module.js')

def main():
    s = open(SRC, encoding='utf-8').read()
    orig_len = len(s)
    def rep(name, old, new, count=1):
        nonlocal s
        c = s.count(old)
        if c != count:
            raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:90]!r}')
        s = s.replace(old, new)

    # ── 1) 버전 문자열 4곳 ──
    rep('title', '<title>《JIU ONLINE》 3D · v5.6.28 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.29 · 태초의 섬</title>')
    rep('badge', '<span class="hud-badge">3D · v5.6.28</span>', '<span class="hud-badge">3D · v5.6.29</span>')
    rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.28</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.29</div>')
    rep('dyn title', "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.28 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.28 · ' + label);",
        "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.29 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.29 · ' + label);")

    # ── 2) 629줄 대사팩 스크립트 태그 ──
    rep('dialogue scripts', '<script src="assets/jiu3d_hero_stories_selene.js?v=5626"></script>\n<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>',
        '<script src="assets/jiu3d_hero_stories_selene.js?v=5626"></script>\n<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>\n'
        '<!-- v5.6.29 — 629줄 대사팩 (리더 237 + 파티 392) · pickNoRepeat 연속 중복 방지 (0 크레딧) · 남성/여성 대사 포함 -->\n'
        '<script src="assets/jiu3d_dialogue_pack_v5629_leader.js?v=5629"></script>\n<script src="assets/jiu3d_dialogue_pack_v5629_party.js?v=5629"></script>')

    # ── 3) 말풍선 CSS — 18~26자 잘림 방지 ──
    rep('bubble maxw', '.bubble{position:absolute;left:0;top:0;max-width:210px;padding:4px 9px 5px;border-radius:10px;',
        '.bubble{position:absolute;left:0;top:0;max-width:280px;padding:4px 9px 5px;border-radius:10px;')
    rep('bubble wrap', 'color:#ffe9a8;font-size:10.5px;font-weight:800;line-height:1.3;letter-spacing:-.02em;white-space:nowrap;',
        'color:#ffe9a8;font-size:10.5px;font-weight:800;line-height:1.3;letter-spacing:-.02em;white-space:normal;word-break:keep-all;overflow-wrap:anywhere;text-align:center;')
    rep('bubble media', '.bubble{max-width:180px;font-size:9.5px;padding:3px 7px 4px}', '.bubble{max-width:240px;font-size:9.5px;padding:3px 7px 4px}')

    # ── 4) 몬스터 과다 몰림 P0 (#72348 · #72353) ──
    rep('social R', 'const V5626_SOCIAL_R = 3.2, V5626_AGGRO_CAP = 5, V5626_THREAT_RANGE = 9.5;',
        'const V5626_SOCIAL_R = 1.8, V5626_AGGRO_CAP = 3, V5626_THREAT_RANGE = 9.5;   /* v5.6.29 (#72348): 사회적 어그로 반경 3.2→1.8 · 아군 1명당 상한 5→3 */')
    rep('separation', 'const SEP = 0.46, k = Math.min(1, dt * 6.0);', 'const SEP = 0.65, k = Math.min(1, dt * 6.0);   /* v5.6.29 (#72348): 몬스터 간 최소 간격 0.46→0.65wu */')
    rep('portal z', '#portalTag{position:fixed;z-index:6;left:0;top:0;display:none;', '#portalTag{position:fixed;z-index:4;left:0;top:0;display:none;')
    rep('party aggro cap',
        "    else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4 && !v5613AggroCapped(e.target, e)) ? e.target : nearestAlly(e, E.aggro);   // v5.6.13: 동시 어그로 제한(5) · 한 점 다굴 0\n",
        "    else tgt = (e.target && e.target.alive && Math.hypot(e.target.x - e.x, e.target.z - e.z) < 5.4 && !v5613AggroCapped(e.target, e)) ? e.target : nearestAlly(e, E.aggro);   // v5.6.13: 동시 어그로 제한(5) · 한 점 다굴 0\n"
        "    /* v5.6.29 (#72348·#72353): 파티 합산 어그로 상한 4~5기 — 비보스 적이 이미 5기 이상 아군을 타겟 중이면 새로 붙지 않음 */\n"
        "    if (tgt && !E.boss && !E.midBoss && !E.contBoss) {\n"
        "      const _agCur = (typeof v5629PartyAggroCount === 'function') ? v5629PartyAggroCount(e) : 0;\n"
        "      if (_agCur >= 5 && !(e.target === tgt && e.provoked)) tgt = null;\n"
        "    }\n")

    # ── 5) 인간형 보스 공속 상향 (#72552) ──
    rep('morgana_boss stat', "morgana_boss: { name: '잔월의 심판관 모르가나', model: 'morgana', race: 'undead', lv: 25, levelRule: 'max_zone_min', hp: 6048, atk: 21, exp: 720, lumen: 420, speed: 0.66, cd: 2.0,",
        "morgana_boss: { name: '잔월의 심판관 모르가나', model: 'morgana', race: 'undead', lv: 25, levelRule: 'max_zone_min', hp: 6048, atk: 18, exp: 720, lumen: 420, speed: 0.66, cd: 1.45,")
    rep('morgas_boss stat', "morgas_boss: { name: '피의 모르가스', race: 'undead', lv: 28, levelRule: 'boss_level', hp: 18360, atk: 37, exp: 2304, lumen: 1200, speed: 0.46, cd: 2.6,",
        "morgas_boss: { name: '피의 모르가스', race: 'undead', lv: 28, levelRule: 'boss_level', hp: 18360, atk: 30, exp: 2304, lumen: 1200, speed: 0.46, cd: 1.65,")
    rep('death_knight stat', "death_knight: { name: '데스나이트', race: 'undead', lv: 60, levelRule: 'boss_level', hp: 45360, atk: 64, exp: 5200, lumen: 2600, speed: 0.50, cd: 2.4,",
        "death_knight: { name: '데스나이트', race: 'undead', lv: 60, levelRule: 'boss_level', hp: 45360, atk: 52, exp: 5200, lumen: 2600, speed: 0.50, cd: 1.55,")
    rep('lighthouse_keeper stat', "lighthouse_keeper: { name: '등대지기', model: 'lighthouse_keeper', race: 'undead', lv: 13, levelRule: 'boss_level', hp: 2900, atk: 16, exp: 480, lumen: 240, speed: 0.60, cd: 2.15,",
        "lighthouse_keeper: { name: '등대지기', model: 'lighthouse_keeper', race: 'undead', lv: 13, levelRule: 'boss_level', hp: 2900, atk: 14, exp: 480, lumen: 240, speed: 0.60, cd: 1.65,")

    # ── 6) 보스 +3/+5 레벨 공식 (#72569 · #72572 · #72579) ── spawnEnemy ──
    rep('boss level lv',
        "  let lv;\n  if (E.levelRule === 'boss_level') lv = E.lv;\n  else if (E.levelRule === 'zone_random_band' && zLv) lv = randInt(zLv.lvMin, zLv.lvMax);",
        "  let lv;\n  const _blV5629 = (E.levelRule === 'boss_level') ? v5629BossLevel(E, kind, zone, zLv) : null;\n  if (E.levelRule === 'boss_level') { lv = _blV5629.lv; try { state.lastBossLevel = Object.assign({ kind: kind, at: Date.now() }, _blV5629); } catch (e) {} }\n  else if (E.levelRule === 'zone_random_band' && zLv) lv = randInt(zLv.lvMin, zLv.lvMax);")
    rep('boss level atk',
        "  const dLv = lv - (E.lv != null ? E.lv : lv);\n  const hpMax = Math.round(E.hp * Math.pow(1.10, dLv));\n  const atkRaw = Math.round(E.atk * Math.pow(1.085, dLv));",
        "  const dLv = lv - (E.lv != null ? E.lv : lv);\n  const hpMax = Math.round(E.hp * Math.pow(1.10, dLv));\n  const atkRaw = _blV5629 ? E.atk : Math.round(E.atk * Math.pow(1.085, dLv));   /* v5.6.29: 보스 레벨 공식(+3/+5) — HP·경험치·루멘 비례 상향 · 평타 공격력은 인간형 보스 보정값 유지 */")

    # ── 7) 모르가스 — MODELS · 키 배열 · NAMED_DEFS ──
    rep('MODELS morgas',
        "  morgas_boss:     { key: 'morgas_boss',     label: '해골 군주 모르가스', short: '모르가스', sex: 'm', grade: 'monster', cm: 280, base: 1.750, nativeH: 1.000, halfW: 0.281, rigged: true,  eager: false, url: 'assets/morgas_boss_h35_opt.glb',      bytes: 1047944, tris: 19246 },\n",
        "  morgas_boss:     { key: 'morgas_boss',     label: '해골 군주 모르가스', short: '모르가스', sex: 'm', grade: 'monster', cm: 280, base: 1.750, nativeH: 1.000, halfW: 0.281, rigged: true,  eager: false, url: 'assets/morgas_boss_h35_opt.glb',      bytes: 1047944, tris: 19246 },\n"
        "  morgas:          { key: 'morgas',          label: '모르가스',           short: '모르가스', sex: 'm', grade: 'legend',  cm: 205, base: 1.28125, nativeH: 1.000, halfW: 0.281, rigged: true,  eager: false, url: 'assets/morgas_boss_h35_opt.glb',      bytes: 1047944, tris: 19246 },   /* v5.6.29: 전설 · 군주 영웅 모르가스 — 보스 GLB 재사용(65본 · Tripo 0) · 205cm(1.28125×) · 3D 전용 왕의 망토 attachMorgasCape */\n")
    rep('MODEL_KEYS morgas', "  'werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss'];", "  'werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss', 'morgas'];")
    rep('NAMED_MODEL_KEYS morgas', "const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon', 'selene'];",
        "const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon', 'selene', 'morgas'];")
    rep('RIGGED_KEYS morgas', "'werewolf', 'dark_elf_archer', 'selene'];", "'werewolf', 'dark_elf_archer', 'selene', 'morgas'];")
    rep('NAMED_DEFS legend morgas',
        "    { key: 'kaien', name: '카이엔', sex: 'm', cm: 186, race: '인간', title: '폭풍의 용기사', job: '용기사' },\n  ],\n};\nconst NAMED_BY_KEY = {};",
        "    { key: 'kaien', name: '카이엔', sex: 'm', cm: 186, race: '인간', title: '폭풍의 용기사', job: '용기사' },\n"
        "    { key: 'morgas', name: '모르가스', sex: 'm', cm: 205, race: '인간', title: '왕좌를 버린 해골 군주', job: '군주' },   // v5.6.29: 전설 · 군주 — 보스 GLB 재사용(65본) · 「피의」 제거 · 성향 접두사 정상 부여\n  ],\n};\nconst NAMED_BY_KEY = {};")
    rep('BASE_DELAY morgas', "assassin_common_f: 1.30, assassin_uncommon_m: 1.28, assassin_rare_f: 1.25, selene: 1.46 };",
        "assassin_common_f: 1.30, assassin_uncommon_m: 1.28, assassin_rare_f: 1.25, selene: 1.46, morgas: 1.70 };")
    rep('ATTACK_RANGE morgas', "assassin_common_f: 0.56, assassin_uncommon_m: 0.57, assassin_rare_f: 0.58, selene: 1.02 };",
        "assassin_common_f: 0.56, assassin_uncommon_m: 0.57, assassin_rare_f: 0.58, selene: 1.02, morgas: 0.78 };")
    rep('SKILL_NAME morgas', "assassin_common_f: '그림자 비수', assassin_uncommon_m: '연환 단검', assassin_rare_f: '그림자 검무', selene: '잔월 창격' };",
        "assassin_common_f: '그림자 비수', assassin_uncommon_m: '연환 단검', assassin_rare_f: '그림자 검무', selene: '잔월 창격', morgas: '핏빛 대지 강타' };")
    rep('MOTION_CLASS morgas', "  werewolf: 'boss',\n};", "  werewolf: 'boss', morgas: 'melee',\n};")
    rep('JOB_WEAPON morgas', "  cursed_knight: 'sword',\n};", "  cursed_knight: 'sword',\n  morgas: 'sword',   // v5.6.29: 군주 — 65본 해골 군주 본체 + 기존 greatsword_opt.glb RightHand 소켓\n};")

    # ── 8) 모르가스 아이콘 · HERO_ACTIVE_SKILLS ──
    rep('HERO_ICONS morgas', "  common_piercing_thrust: 'assets/icons/common_piercing_thrust.webp?v=' + HERO_ICON_VER,\n};",
        "  common_piercing_thrust: 'assets/icons/common_piercing_thrust.webp?v=' + HERO_ICON_VER,\n  morgas_blood_slam: 'assets/icons/morgas_blood_slam.webp?v=5629',   // v5.6.29: 모르가스 「핏빛 대지 강타」 전용 아이콘 (플립북 f5 로컬 크롭 · 0 크레딧)\n};")
    rep('HERO_ACTIVE_SKILLS morgas',
        "    desc: '그림자 군주 강림 — 광역 폭발' },\n};",
        "    desc: '그림자 군주 강림 — 광역 폭발' },\n"
        "  morgas_slam: { id: 'morgas_slam', key: 'morgas', slot: 0, unique: true, name: '핏빛 대지 강타', icon: HERO_ICONS.morgas_blood_slam, mp: 16, cdMs: 10000, color: '#ff4d57', kind: 'slam', mult: 1.0,\n"
        "    desc: '대검을 내리쳐 반경 1.7wu(지름 3.4) 핏빛 균열 — 강한 넉백 + 0.6초 경직 · 전설 고유 액티브 1개(패시브 없음)' },\n};")

    # ── 9) heroSkillSlots · skillDefsOf · skillPanelHtml ──
    rep('heroSkillSlots morgas',
        "function heroSkillSlots(c, u) {\n  if (!c) return [];\n  const out = [];\n",
        "function heroSkillSlots(c, u) {\n  if (!c) return [];\n  const out = [];\n"
        "  /* v5.6.29 — 전설 · 군주 모르가스: 고유 액티브 1개(핏빛 대지 강타) + 잠금 스킬북 3칸 (패시브 없음) */\n"
        "  if (c.key === 'morgas') {\n"
        "    const _dm = HERO_ACTIVE_SKILLS.morgas_slam;\n"
        "    const _cdM = Math.max(0, (u && u.heroCd && u.heroCd.morgas_slam) || 0), _cdMaxM = _dm.cdMs / 1000, _readyM = _cdM <= 0.05;\n"
        "    out.push({ id: _dm.id, name: _dm.name, kind: _readyM ? 'ready' : 'used', icon: _dm.icon, color: _dm.color, cd: _cdM, cdMax: _cdMaxM, ready: _readyM, mp: _dm.mp,\n"
        "      tip: _dm.name + ' — MP ' + _dm.mp + ' · 쿨타임 ' + _cdMaxM + '초 · 반경 1.7wu 핏빛 균열 · 강한 넉백 + 0.6초 경직' + (_cdM > 0.05 ? ' · 남은 ' + Math.ceil(_cdM) + '초' : ' · 준비 완료') });\n"
        "    const _mkM = motionClassOf(c.key);\n"
        "    const _lockSetM = MS_LOCKED_ICONS[_mkM === 'mage' ? 'mage' : (_mkM === 'archer' ? 'archer' : 'melee')];\n"
        "    for (let _i = 0; _i < 3; _i++) out.push({ id: 'book' + (_i + 1), name: '스킬북 슬롯', kind: 'locked', lol: _lockSetM[_i], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 모르가스는 고유 액티브 1개 전용 (전설 규칙 · 패시브 없음)' });\n"
        "    return out;\n"
        "  }\n")
    rep('skillDefsOf morgas',
        "function skillDefsOf(c) {\n  if (!c) return [];\n",
        "function skillDefsOf(c) {\n  if (!c) return [];\n  /* v5.6.29 — 모르가스: 고유 액티브 1개만 (전설 규칙 · 패시브 없음) */\n  if (c.key === 'morgas') return [{ id: 'morgas_slam', name: HERO_ACTIVE_SKILLS.morgas_slam.name, mp: HERO_ACTIVE_SKILLS.morgas_slam.mp }];\n")
    rep('skillPanelHtml morgas', "  if (HERO_SKILL_ORDER[c.key] || c.key === 'karina' || c.key === 'sword_saint_v4') {",
        "  if (HERO_SKILL_ORDER[c.key] || c.key === 'karina' || c.key === 'sword_saint_v4' || c.key === 'morgas') {")

    # ── 10) dealAllyHit — 모르가스 「핏빛 대지 강타」 분기 + 프로시저럴 VFX 스킵 ──
    rep('flip skill skip', "    const _v5628FlipSkill = !!((_hs && _hs.kind === 'execution') || (!_hs && c.key === 'karina'));",
        "    const _v5628FlipSkill = !!((_hs && (_hs.kind === 'execution' || _hs.kind === 'slam')) || (!_hs && c.key === 'karina'));   /* v5.6.29: 모르가스 「핏빛 대지 강타」 = 손그림 플립북 + 핏빛 균열 전담 */")
    rep('dealAllyHit morgas branch',
        "    } else if (c.key === 'sword_saint_v4') {\n      // 섬광 검기(검성 v4): 대상 주변 2.0 초승달 검기 추가 피해 (금빛 AoE 링은 spawnSkillVfx 가 1겹으로 그림)",
        "    } else if (c.key === 'morgas') {\n"
        "      /* v5.6.29 — 모르가스 고유 액티브 「핏빛 대지 강타」: 반경 1.7wu(지름 3.4) 핏빛 균열 · 강한 넉백 + 0.6초 경직 · 4×4 플립북 24fps + 1:1 탑뷰 균열 */\n"
        "      try { v5629MorgasSlam(u, c, e, dmg, hitY); } catch (err) { try { window.__errors && window.__errors.push('morgasSlam:' + (err && err.message)); } catch (e2) {} }\n"
        "    } else if (c.key === 'sword_saint_v4') {\n      // 섬광 검기(검성 v4): 대상 주변 2.0 초승달 검기 추가 피해 (금빛 AoE 링은 spawnSkillVfx 가 1겹으로 그림)")

    # ── 11) triggerAllyAttack — 리더 스킬 쿨타임 감소(참모/군사 오라) ──
    rep('heroCd reduce', "        u.heroCd[d.id] = hs.cdMs / 1000;", "        u.heroCd[d.id] = (hs.cdMs / 1000) * (1 - (c.cdReduce || 0));   // v5.6.29: 참모/군사 오라 쿨 -2%/-5%")
    rep('skillCd reduce', "    u.skillCd = (u.isLeader ? 10.0 : 9.0) / GRADES[c.grade].aspd;   // v5.0 정식 스킬 쿨타임 (카리나 히든 8.00초)",
        "    u.skillCd = ((u.isLeader ? 10.0 : 9.0) / GRADES[c.grade].aspd) * (1 - (c.cdReduce || 0));   // v5.0 정식 스킬 쿨타임 (카리나 히든 8.00초) · v5.6.29 참모/군사 오라")

    # ── 12) recalcComp — 서포트 성향 aura ──
    rep('recalcComp aura',
        "  c.skillCost = 4;   // v5.6.5: 리니지1 스케일 — MP 압축(×0.2)에 맞춰 20 → 4",
        "  try { v5629ApplySupportAura(c); } catch (e) {}   // v5.6.29 (#72414·#72420·#72433·#72450): 참모/군사 성향 — 파티원 편성 시 리더에게 ATK/DEF/치명/쿨 오라\n  c.skillCost = 4;   // v5.6.5: 리니지1 스케일 — MP 압축(×0.2)에 맞춰 20 → 4")

    # ── 13) 모르가스 3D 망토·안광 (makeVisualUnit) + 펄럭임 (animateAlly) ──
    rep('makeVisualUnit cape', "  if (kind === 'treasure_warden' && rig) { try { attachTreasureFlag(rig); } catch (e) {} }",
        "  if (kind === 'treasure_warden' && rig) { try { attachTreasureFlag(rig); } catch (e) {} }\n"
        "  /* v5.6.29: 모르가스 — THREE.js 실시간 펄럭이는 찢어진 흑적색 왕의 망토 + 좌푸른/우붉은 안광 글린트 (0 크레딧) */\n"
        "  if (kind === 'morgas' && rig) { try { attachMorgasCape(rig); } catch (e) {} }")
    rep('animate cape', "  if (u.rig && u.rig.flag) { try { updateTreasureFlag(u.rig.flag, t); } catch (e) {} }   // v5.6.1: 보물지기 황금 깃발 펄럭임",
        "  if (u.rig && u.rig.flag) { try { updateTreasureFlag(u.rig.flag, t); } catch (e) {} }   // v5.6.1: 보물지기 황금 깃발 펄럭임\n"
        "  if (u.rig && u.rig.cape) { try { updateMorgasCape(u.rig.cape, t); } catch (e) {} }   // v5.6.29: 모르가스 왕의 망토 펄럭임 + 안광")

    # ── 14) setLeaderKey — morgas 지원 ──
    old_set = "const tpl = key === 'seiren' ? makeSeirenLeader() : (key === 'sword_saint_v4' ? makeSwordSaintLeader() : (key === 'karina' ? makeKarina() : null));"
    if s.count(old_set) < 1:
        raise SystemExit('FAIL setLeaderKey anchor')
    s = s.replace(old_set, "const tpl = key === 'seiren' ? makeSeirenLeader() : (key === 'sword_saint_v4' ? makeSwordSaintLeader() : (key === 'morgas' ? makeMorgasLeader() : (key === 'karina' ? makeKarina() : null)));")

    # ── 15) FUSION_2D — 전신 누끼 합성 목록에 모르가스 추가 ──
    rep('FUSION_2D_KEYS morgas', "const FUSION_2D_KEYS = ['seiren',", "const FUSION_2D_KEYS = ['morgas', 'seiren',")
    rep('FUSION_2D_META morgas',
        "  'lancer_common_m': { cx: 0.4826, bot: 0.0243, ch: 0.9184, cw: 0.7731 },\n};",
        "  'lancer_common_m': { cx: 0.4826, bot: 0.0243, ch: 0.9184, cw: 0.7731 },\n  'morgas': { cx: 0.5029, bot: 0.0295, ch: 0.9245, cw: 0.8924 },\n};")

    # ── 16) 세이브 기본값 · 정규화 ──
    rep('defaultSave pots', "    pots: { red: 15, hi: 0, clear: 10, green: 5 }, scrolls: { weapon: 2, armor: 2 }, stones: 2,\n",
        "    pots: { red: 15, hi: 0, clear: 10, green: 5 }, scrolls: { weapon: 2, armor: 2, jewel: 0 }, stones: 2, returnScrolls: 0, teleportScrolls: 0, clearUntil: 0, restockCfg: { red: 50, hi: 15, green: 5, clear: 5, tele: 3, ret: 3 },\n")
    rep('normalize v5629',
        "  if (!Number.isFinite(s.teleportScrolls)) s.teleportScrolls = 0;\n",
        "  if (!Number.isFinite(s.teleportScrolls)) s.teleportScrolls = 0;\n"
        "  /* v5.6.29: 새 저장 키 (귀환 주문서 · 맑은 물약 버프 · 장신구 주문서 · 자동 보충 목표 수량) — 구세이브 자동 기본값 */\n"
        "  if (!Number.isFinite(s.returnScrolls)) s.returnScrolls = 0;\n"
        "  if (!Number.isFinite(s.clearUntil)) s.clearUntil = 0;\n"
        "  if (!s.scrolls || typeof s.scrolls !== 'object') s.scrolls = { weapon: 0, armor: 0, jewel: 0 };\n"
        "  if (!Number.isFinite(s.scrolls.jewel)) s.scrolls.jewel = 0;\n"
        "  if (!s.restockCfg || typeof s.restockCfg !== 'object' || Array.isArray(s.restockCfg)) s.restockCfg = { red: 50, hi: 15, green: 5, clear: 5, tele: 3, ret: 3 };\n"
        "  for (const _rk of ['red', 'hi', 'green', 'clear', 'tele', 'ret']) if (!Number.isFinite(s.restockCfg[_rk])) s.restockCfg[_rk] = { red: 50, hi: 15, green: 5, clear: 5, tele: 3, ret: 3 }[_rk];\n"
        "  try { if (Array.isArray(s.owned) && s.owned.some(c => c && c.key === 'morgas') && EAGER_KEYS.indexOf('morgas') < 0) EAGER_KEYS.push('morgas'); } catch (e) {}\n")

    # ── 17) 구 자동 물약 블록 비활성 + 메인 루프 호출 ──
    rep('old auto potion guard', "  if (save && save.potCfg && save.potCfg.auto && state.playing && u.hp > 0) {",
        "  if (save && save.potCfg && save.potCfg.auto && state.playing && u.hp > 0 && !state.v5629PotAutoOn) {   // v5.6.29: 4대 물약 리니지W 개편 자동 복용은 v5629PotionTick 전담")
    rep('main loop updateV5629', "  updateV5628(dt);   // v5.6.28: 히든 3인방 손그림 플립북·균열·룬·검의 잔상 반구 (24fps · 게임 dt 기준 · 히트스톱 중 정지)\n",
        "  updateV5628(dt);   // v5.6.28: 히든 3인방 손그림 플립북·균열·룬·검의 잔상 반구 (24fps · 게임 dt 기준 · 히트스톱 중 정지)\n"
        "  try { updateV5629(dt); } catch (e) {}   // v5.6.29: 모르가스 「핏빛 대지 강타」 4×4 플립북·1:1 핏빛 균열·예고 링\n")
    rep('main loop potion tick', "  try { if (typeof autoReturnTick === 'function') autoReturnTick(rawDt); } catch (e) { v56Err('autoReturn', e); }   // v5.6.10: 자동 귀환 → 물약 보충 → 복귀 루프\n",
        "  try { if (typeof autoReturnTick === 'function') autoReturnTick(rawDt); } catch (e) { v56Err('autoReturn', e); }   // v5.6.10: 자동 귀환 → 물약 보충 → 복귀 루프 (v5.6.29: 물약 상인 → 주문서 상인 v2)\n"
        "  try { if (typeof v5629PotionTick === 'function') v5629PotionTick(rawDt); } catch (e) {}   // v5.6.29: 4대 물약 리니지W 자동 복용 + 맑은 물약 16초 MP 틱\n")

    # ── 18) 프리로드 ──
    rep('preload v5629', "    try { v5628Preload(); } catch (e) {}   // v5.6.28: 히든 3인방 손그림 플립북 3종 + 잉크 외곽 3종 + 지면 균열 3종 + 룬 글리프 프리로드",
        "    try { v5628Preload(); } catch (e) {}   // v5.6.28: 히든 3인방 손그림 플립북 3종 + 잉크 외곽 3종 + 지면 균열 3종 + 룬 글리프 프리로드\n"
        "    try { v5629Preload(); } catch (e) {}   // v5.6.29: 모르가스 핏빛 대지 강타 플립북(f3) + 균열 + 예고 링 프리로드")

    # ── 19) 첫 출발 세팅 — 엔진 기본 자동 적용 · UI/자동 오픈 제거 ──
    rep('initCommand default onboard',
        "  CMD.syncFromHost({ auto: save.auto, hp: save.potCfg.hp, mp: save.potCfg.mp });  // 반응·통계 없이 조용히 흡수\n",
        "  CMD.syncFromHost({ auto: save.auto, hp: save.potCfg.hp, mp: save.potCfg.mp });  // 반응·통계 없이 조용히 흡수\n"
        "  /* v5.6.29 (#72866 · #72871): 중복 「첫 출발 세팅」 UI 제거 — 기본 세팅(자동 재사냥 ON · 균형 · 자동 구역 · AUTO ON)은 엔진이 자동 적용 */\n"
        "  try { if (CMD && CMD.needsOnboard && CMD.needsOnboard()) { CMD.applyOnboard({ rehunt: true, zone: 'auto', risk: 'balanced', autoOn: true }); save.auto = true; try { CMD.syncHostAuto && CMD.syncHostAuto(true); } catch (e) {} if (typeof saveNow === 'function') saveNow(); } } catch (e) {}\n")
    rep('remove onboard html', "  if (CMD.needsOnboard()) h += ccOnboardHtml();\n", "")
    rep('remove onboard autopen',
        "  /* v5.5: 첫 출발 세팅 — 새 게임 1회 지휘 창 자동 오픈 (v90 #32069) */\n  if (CMD && CMD.needsOnboard()) setTimeout(function () { if (state.playing && CMD && CMD.needsOnboard() && !state.ccOpen && !state.sheet && !state.offlineOpen && !state.trailerOpen) openCommandPanel(); }, 900);\n",
        "  /* v5.6.29 (#72866 · #72871): 「첫 출발 세팅」 중복 UI 블록·자동 오픈 제거 — 기본 세팅은 initCommand 에서 엔진 자동 적용 */\n")

    # ── 20) autoReturnTick v2 위임 ──
    rep('autoReturnTick hook',
        "function autoReturnTick(dt) {\n  if (!save || !state.playing || state.view !== 'battle' || !karinaUnit || !karinaUnit.comp) return;",
        "function autoReturnTick(dt) {\n  /* v5.6.29 — 자동 귀환 v2: 마을 물약 상인 → 주문서 상인 실제 A* 보행 · 각 0.8s 멈춤 · 4대 물약 + 주문서 2종 자동 보충 */\n  if (typeof v5629AutoReturnTick === 'function') return v5629AutoReturnTick(dt);\n  if (!save || !state.playing || state.view !== 'battle' || !karinaUnit || !karinaUnit.comp) return;")

    # ── 21) setupRig — 카리나 천 웨이트 수정 호출 (#73459) ──
    rep('setupRig karina weights',
        "  if (key === 'karina' || !RIG) {\n    RIG = info; rigRoot = root; rigMat = info.mats[0] || null;",
        "  if (key === 'karina') { try { state.karinaClothFixed = fixKarinaClothWeights(info); } catch (e) {} }   // v5.6.29 (#73459): 초록 천 리깅 웨이트 버그 수정 (RightForeArm·RightHandIndex1 등 팔 웨이트 → 척추·골반)\n"
        "  if (key === 'karina' || !RIG) {\n    RIG = info; rigRoot = root; rigMat = info.mats[0] || null;")

    # ── 22) 적 경직(stunT) — updateEnemyBattle ──
    rep('enemy stun',
        "  // v4.5 필드 손맛: 타격 넉백·경직 (v5.4.2: 평타 0 · 3타/스킬만 0.45/0.55 · kbT 0.045s 미세 반동 · 보스 0)\n  if (e.kbT > 0) {\n    e.kbT -= dt;\n    { const kx0 = e.x, kz0 = e.z; moveUnit(e, e.kbvx * dt, e.kbvz * dt, 0.16); const kd = Math.hypot(e.x - kx0, e.z - kz0); e.kbDrift = (e.kbDrift || 0) + kd; state.kbDrift = (state.kbDrift || 0) + kd; }\n    e.moving = false; e.walkSpeed = 0;\n    if (e.atkT < 0.10) e.atkT = 0.10;\n    return;\n  }\n",
        "  /* v5.6.29 — 경직(stunT): 모르가스 「핏빛 대지 강타」 0.6초 (넉백 중에도 시간 경과 · 넉백 끝난 뒤 잔여 시간 정지) */\n  if (e.stunT > 0) e.stunT = Math.max(0, e.stunT - dt);\n"
        "  // v4.5 필드 손맛: 타격 넉백·경직 (v5.4.2: 평타 0 · 3타/스킬만 0.45/0.55 · kbT 0.045s 미세 반동 · 보스 0)\n  if (e.kbT > 0) {\n    e.kbT -= dt;\n    { const kx0 = e.x, kz0 = e.z; moveUnit(e, e.kbvx * dt, e.kbvz * dt, 0.16); const kd = Math.hypot(e.x - kx0, e.z - kz0); e.kbDrift = (e.kbDrift || 0) + kd; state.kbDrift = (state.kbDrift || 0) + kd; }\n    e.moving = false; e.walkSpeed = 0;\n    if (e.atkT < 0.10) e.atkT = 0.10;\n    return;\n  }\n"
        "  if (e.stunT > 0) { e.moving = false; e.walkSpeed = 0; e.curSpd = 0; e.runAmt = 0; if (e.atkT < 0.10) e.atkT = 0.10; return; }\n")

    # ── 22b) 자동 귀환 v2 보행/보충 중 지휘 «자동·권장» 맵 강제 이동 정지 ──
    old = "function ccAutoTravelTick(force, reason) {\n  if (!CMD || !save || !state.playing || !save.auto) return null;"
    new = "function ccAutoTravelTick(force, reason) {\n  if (state.autoReturnActive) return null;   /* v5.6.29: 자동 귀환 v2 진행 중 지휘 자동 이동 정지 */\n  if (!CMD || !save || !state.playing || !save.auto) return null;"
    assert s.count(old) == 1, ('ccAutoTravelTick', s.count(old)); s = s.replace(old, new)

    # ── 23) 모듈 삽입 (boot() 바로 위 · '\nboot();' 카운트 1 유지) ──
    if s.count('\nboot();') != 1:
        raise SystemExit(f"FAIL boot anchor count={s.count(chr(10)+'boot();')}")
    if 'window.__JIU_GEAR_SKILL_WHEEL_D__' in s:
        raise SystemExit('D patch already applied')
    mod = open(MOD, encoding='utf-8').read()
    if '\nboot();' in mod:
        raise SystemExit('module contains boot anchor!')
    tail = '\nboot();\n})();'
    if s.count(tail) != 1:
        raise SystemExit('FAIL tail anchor')
    s = s.replace(tail, '\n/* ═════════════ v5.6.29 통합 모듈 (0 크레딧) ═════════════ */\n' + mod + '\nboot();\n})();')

    open(SRC, 'w', encoding='utf-8').write(s)
    print('PATCHED index.html', orig_len, '->', len(s), '· md5', hashlib.md5(s.encode('utf-8')).hexdigest())

if __name__ == '__main__':
    main()
