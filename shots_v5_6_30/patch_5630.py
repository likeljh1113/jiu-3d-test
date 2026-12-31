#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.30 통합 패치 — index.html (v5.6.29 md5 f3fa7e7a…) + assets/town_npcs_data.js + assets/jiu3d_pickmeup_core.js."""
import sys, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(HERE, 'v5630_module.js')


def main():
    s = open(SRC, encoding='utf-8').read()
    orig_len = len(s)

    def rep(name, old, new, count=1):
        nonlocal s
        c = s.count(old)
        if c != count:
            raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:100]!r}')
        s = s.replace(old, new)

    if 'v5.6.30 통합 모듈' in s:
        raise SystemExit('already patched')

    # ── 1) 버전 문자열 4곳 ──
    rep('title', '<title>《JIU ONLINE》 3D · v5.6.29 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.30 · 태초의 섬</title>')
    rep('badge', '<span class="hud-badge">3D · v5.6.29</span>', '<span class="hud-badge">3D · v5.6.30</span>')
    rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.29</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.30</div>')
    rep('dyn title', "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.29 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.29 · ' + label);",
        "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.30 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.30 · ' + label);")

    # ── 2) MODELS — 아린(전설 · 대마법사) + 이린(NPC 전용) ──
    rep('MODELS arin/irin', "  sword_saint_v4:  { key: 'sword_saint_v4',  label: '검성',",
        "  arin:            { key: 'arin',            label: '아린',           short: '아린', sex: 'f', grade: 'legend',  cm: 168, base: 1.0500, nativeH: 0.9808, halfW: 0.236, rigged: true, eager: false, url: 'assets/arin_h35_opt.glb',           bytes: 1004376, tris: 19342 },   /* v5.6.30: 🟠 전설 · 대마법사 아린 — 65본 리깅 · 168cm(1.05×) · 3D 보라·금빛 벨벳 롱 케이프(아린만) */\n"
        "  irin:            { key: 'irin',            label: '이린',           short: '이린', sex: 'f', grade: 'legend',  cm: 168, base: 1.0500, nativeH: 0.9808, halfW: 0.236, rigged: true, eager: false, url: 'assets/irin_h35_opt.glb',           bytes: 1002484, tris: 19342 },   /* v5.6.30: 이린(NPC 전용 · 소환/편성 제외) — 65본 청록 쌍둥이 · 망토 없음 */\n"
        "  sword_saint_v4:  { key: 'sword_saint_v4',  label: '검성',")
    rep('MODEL_KEYS', "'amber_queen_ant_boss', 'morgas'];", "'amber_queen_ant_boss', 'morgas', 'arin', 'irin'];")
    rep('NAMED_MODEL_KEYS', "'kartoon', 'selene', 'morgas'];", "'kartoon', 'selene', 'morgas', 'arin'];")
    rep('RIGGED_KEYS', "'dark_elf_archer', 'selene', 'morgas'];", "'dark_elf_archer', 'selene', 'morgas', 'arin', 'irin'];")
    rep('NAMED_DEFS legend arin', "    { key: 'morgas', name: '모르가스', sex: 'm', cm: 205, race: '인간', title: '왕좌를 버린 해골 군주', job: '군주' },   // v5.6.29: 전설 · 군주 — 보스 GLB 재사용(65본) · 「피의」 제거 · 성향 접두사 정상 부여\n  ],\n};",
        "    { key: 'morgas', name: '모르가스', sex: 'm', cm: 205, race: '인간', title: '왕좌를 버린 해골 군주', job: '군주' },   // v5.6.29: 전설 · 군주 — 보스 GLB 재사용(65본) · 「피의」 제거 · 성향 접두사 정상 부여\n"
        "    { key: 'arin', name: '아린', sex: 'f', cm: 168, race: '인간', title: '전설급 쌍둥이 대마법사', job: '대마법사' },   // v5.6.30: 🟠 전설 · 대마법사 — 65본 리깅 · 168cm(1.05×) · 고유 액티브 「차원 균열」 (이린은 NPC 전용)\n  ],\n};")
    rep('BASE_DELAY', "selene: 1.46, morgas: 1.70 };", "selene: 1.46, morgas: 1.70, arin: 1.66, irin: 1.66 };")
    rep('ATTACK_RANGE', "selene: 1.02, morgas: 0.78 };", "selene: 1.02, morgas: 0.78, arin: 2.00, irin: 2.00 };")
    rep('SKILL_NAME', "selene: '잔월 창격', morgas: '핏빛 대지 강타' };",
        "selene: '잔월 창격', morgas: '핏빛 대지 강타', bella: '홍염의 운석 낙하', elin: '월광 화살비', kaien: '뇌룡 투창', arin: '차원 균열', irin: '차원 균열' };")
    rep('MOTION_CLASS', "  werewolf: 'boss', morgas: 'melee',\n};", "  werewolf: 'boss', morgas: 'melee', arin: 'mage', irin: 'mage',\n};")
    rep('JOB_WEAPON', "  morgas: 'sword',   // v5.6.29: 군주 — 65본 해골 군주 본체 + 기존 greatsword_opt.glb RightHand 소켓\n};",
        "  morgas: 'sword',   // v5.6.29: 군주 — 65본 해골 군주 본체 + 기존 greatsword_opt.glb RightHand 소켓\n"
        "  arin: 'staff', irin: 'staff',   // v5.6.30: 아린·이린 — 쌍둥이 대마법사 (기존 staff_opt.glb RightHand 재사용 · Tripo 0)\n};")

    # ── 3) heroSkillSlots — 전설 4인 고유 액티브 1 + 잠금 스킬북 3 ──
    rep('heroSkillSlots v5630', "      }\n    }\n    return out;\n  }\n  /* 그 외 영웅: [0] 전용 스킬 1칸 + 스킬북 슬롯 3칸(잠금) */",
        "      }\n    }\n    if (typeof v5630BookSlots === 'function') { const _bs0 = v5630BookSlots(c); if (_bs0) return out.concat(_bs0); }   // v5.6.30: 전설 4인 고유 액티브 1 + 잠금 스킬북 3\n    return out;\n  }\n  /* 그 외 영웅: [0] 전용 스킬 1칸 + 스킬북 슬롯 3칸(잠금) */")

    # ── 4) dealAllyHit — 주 대상 타격 스케일 훅 + 플립북 스킬 스킵 + 전설 4인 고유 스킬 분기 ──
    rep('dmgBase hook', "  let dmgBase = isSkill ? c.skillPow * (dmgScale || 1) : c.atk;",
        "  let dmgBase = isSkill ? c.skillPow * (dmgScale || 1) : c.atk;\n"
        "  if (isSkill && !dmgScale && u.castHeroSkill && typeof v5630MainHitScale === 'function') { try { dmgBase *= v5630MainHitScale(u.castHeroSkill, c); } catch (e0) {} }   // v5.6.30: 엘린 「월광 화살비」 주 대상 타격 = 첫 미사일 28% (10발 총 280%)")
    rep('flip skill skip', "    const _v5628FlipSkill = !!((_hs && (_hs.kind === 'execution' || _hs.kind === 'slam')) || (!_hs && c.key === 'karina'));   /* v5.6.29: 모르가스 「핏빛 대지 강타」 = 손그림 플립북 + 핏빛 균열 전담 */",
        "    const _v5628FlipSkill = !!((_hs && (_hs.kind === 'execution' || _hs.kind === 'slam')) || (!_hs && c.key === 'karina') || (typeof v5630IsFlipSkill === 'function' && v5630IsFlipSkill(_hs, c)));   /* v5.6.30: 전설 4인 고유 스킬 = 손그림 플립북 + 데칼 전담 */")
    rep('dealAllyHit v5630 branch', "    } else if (c.key === 'sword_saint_v4') {\n      // 섬광 검기(검성 v4): 대상 주변 2.0 초승달 검기 추가 피해 (금빛 AoE 링은 spawnSkillVfx 가 1겹으로 그림)",
        "    } else if (typeof v5630UniqueCast === 'function' && v5630LegendKey(c.key)) {\n"
        "      /* v5.6.30 — 전설 4인 고유 액티브: 엘린 「월광 화살비 v2」 · 벨라 「홍염의 운석 낙하」 · 카이엔 「뇌룡 투창」 2박자 · 아린 「차원 균열 v1.1」 */\n"
        "      try { v5630UniqueCast(u, c, e, dmg, hitY, _hs); } catch (err) { try { window.__errors && window.__errors.push('v5630cast:' + (err && err.message)); } catch (e2) {} }\n"
        "    } else if (c.key === 'sword_saint_v4') {\n      // 섬광 검기(검성 v4): 대상 주변 2.0 초승달 검기 추가 피해 (금빛 AoE 링은 spawnSkillVfx 가 1겹으로 그림)")

    # ── 5) 3D 망토 부착·갱신 + 카이엔 도약 root.y ──
    rep('makeVisualUnit cape', "  if (kind === 'morgas' && rig) { try { attachMorgasCape(rig); } catch (e) {} }\n",
        "  if (kind === 'morgas' && rig) { try { attachMorgasCape(rig); } catch (e) {} }\n"
        "  /* v5.6.30: 엘린 달빛 사선 반망토 · 아린 보라·금빛 벨벳 롱 케이프 (0 크레딧 실시간 펄럭임 · 이린은 망토 없음) */\n"
        "  if ((kind === 'elin' || kind === 'arin') && rig) { try { v5630AttachCape(rig, kind); } catch (e) {} }\n")
    rep('animate cape', "  if (u.rig && u.rig.cape) { try { updateMorgasCape(u.rig.cape, t); } catch (e) {} }   // v5.6.29: 모르가스 왕의 망토 펄럭임 + 안광\n",
        "  if (u.rig && u.rig.cape) { try { if (u.rig.cape.kind) v5630UpdateCape(u.rig.cape, t); else updateMorgasCape(u.rig.cape, t); } catch (e) {} }   // v5.6.30: 모르가스 왕의 망토 + 엘린 반망토 + 아린 벨벳 롱 케이프 펄럭임\n")
    rep('animateUnit jump y', "    u.root.position.set(u.x, _riseY, u.z); u.root.rotation.y = u.yaw;",
        "    u.root.position.set(u.x, _riseY + ((typeof v5630UnitY === 'function') ? v5630UnitY(u) : 0), u.z); u.root.rotation.y = u.yaw;   /* v5.6.30: 카이엔 「뇌룡 투창」 +0.7wu 도약 */")

    # ── 6) setLeaderKey — arin 지원 ──
    rep('setLeaderKey arin', "const tpl = key === 'seiren' ? makeSeirenLeader() : (key === 'sword_saint_v4' ? makeSwordSaintLeader() : (key === 'morgas' ? makeMorgasLeader() : (key === 'karina' ? makeKarina() : null)));",
        "const tpl = key === 'seiren' ? makeSeirenLeader() : (key === 'sword_saint_v4' ? makeSwordSaintLeader() : (key === 'morgas' ? makeMorgasLeader() : (key === 'arin' ? makeArinLeader() : (key === 'karina' ? makeKarina() : null))));")

    # ── 7) FUSION_2D — 아린 전신 누끼 합성 ──
    rep('FUSION_2D_KEYS arin', "const FUSION_2D_KEYS = ['morgas', 'seiren',", "const FUSION_2D_KEYS = ['arin', 'morgas', 'seiren',")
    rep('FUSION_2D_META arin', "  'morgas': { cx: 0.5029, bot: 0.0295, ch: 0.9245, cw: 0.8924 },\n};",
        "  'morgas': { cx: 0.5029, bot: 0.0295, ch: 0.9245, cw: 0.8924 },\n  'arin': { cx: 0.4884, bot: 0.0243, ch: 0.9418, cw: 0.6516 },\n};")

    # ── 8) save 정규화 — 아린 보유 시 EAGER 로드 ──
    rep('normalize arin', "  try { if (Array.isArray(s.owned) && s.owned.some(c => c && c.key === 'morgas') && EAGER_KEYS.indexOf('morgas') < 0) EAGER_KEYS.push('morgas'); } catch (e) {}",
        "  try { if (Array.isArray(s.owned) && s.owned.some(c => c && c.key === 'morgas') && EAGER_KEYS.indexOf('morgas') < 0) EAGER_KEYS.push('morgas'); } catch (e) {}\n"
        "  try { if (Array.isArray(s.owned) && s.owned.some(c => c && c.key === 'arin') && EAGER_KEYS.indexOf('arin') < 0) EAGER_KEYS.push('arin'); } catch (e) {}")

    # ── 9) 메인 루프 updateV5630 + 프리로드 ──
    rep('main loop updateV5630', "  try { updateV5629(dt); } catch (e) {}   // v5.6.29: 모르가스 「핏빛 대지 강타」 4×4 플립북·1:1 핏빛 균열·예고 링\n",
        "  try { updateV5629(dt); } catch (e) {}   // v5.6.29: 모르가스 「핏빛 대지 강타」 4×4 플립북·1:1 핏빛 균열·예고 링\n"
        "  try { updateV5630(dt); } catch (e) {}   // v5.6.30: 전설 4인 고유 스킬 플립북·데칼·유도 미사일·카이엔 도약·NPC 대타 스왑\n")
    rep('preload v5630', "    try { v5629Preload(); } catch (e) {}   // v5.6.29: 모르가스 핏빛 대지 강타 플립북(f3) + 균열 + 예고 링 프리로드",
        "    try { v5629Preload(); } catch (e) {}   // v5.6.29: 모르가스 핏빛 대지 강타 플립북(f3) + 균열 + 예고 링 프리로드\n"
        "    try { v5630Preload(); } catch (e) {}   // v5.6.30: 전설 4인 고유 스킬 시트·데칼·링·유도 미사일·망토 텍스처 프리로드")

    # ── 10) [지인 할인 10%] — 0.9 DC + 문구 ──
    rep('scroll discount 0.9', "  try { const ids = mainPartyIds(); for (const id of ids) { const c = compById(id); if (c && (c.key === 'arin' || c.key === 'irin')) return 0.8; } } catch (e) {}\n  return 1;",
        "  try { const ids = mainPartyIds(); for (const id of ids) { const c = compById(id); if (c && (c.key === 'arin' || c.key === 'irin')) return 0.9; } } catch (e) {}   /* v5.6.30 (#73343·#73354): [지인 할인 10%] 0.8 → 0.9 */\n  return 1;")
    rep('scroll disc text', "' · 쌍둥이 자매 20% DC' : '') + '</small></div>';",
        "(disc < 1 ? ' · [지인 할인 10%] 자동 적용' : '') + '</small></div>';")
    rep('scroll note', "  html += '<div class=\"ns-note\">귀환 40 · 순간이동 100 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘 · 쌍둥이 자매(이린·아린) 동반 시 20% 할인</div></div>';",
        "  html += '<div class=\"ns-note\">귀환 40 · 순간이동 100 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘 · [지인 할인 10%] 쌍둥이 자매(이린·아린) 동반 시 귀환 36 · 순간이동 90 · 젤·세공석 27,000 · 장신구 36,000 · 데이 45,000 루멘' + (disc < 1 ? ' · 지금 아린이 모험 중! 지인 할인 10% 자동 적용!' : '') + '</div></div>';")

    # ── 11) 몬스터 스폰 균등 분산 — 대륙 6맵 캠프 전역 분배 ──
    a = s.find("  if (isContMap(state.map)) {\n    const zd = CONT_ZONE_BY_ID[zone.id]; if (!zd) return { camps: [], slots: [], total: 0 };\n    const rnd = _srand((hashStr(zone.id + '|v5621camp') >>> 0) || 12345);")
    b = s.find("    return { camps: camps, slots: slots, total: total };\n  }\n  /* v5.6.9: 관문길은 nav", a)
    if a < 0 or b < 0:
        raise SystemExit('FAIL cont spawn block anchors %s %s' % (a, b))
    old_block = s[a:b + len("    return { camps: camps, slots: slots, total: total };\n  }\n")]
    new_block = ("  if (isContMap(state.map)) {\n"
                 "    const zd = CONT_ZONE_BY_ID[zone.id]; if (!zd) return { camps: [], slots: [], total: 0 };\n"
                 "    /* v5.6.30 (#73695): 대륙 6맵 캠프를 구역의 «걸어갈 수 있는 전역(nav 셀)» 에 최원점 샘플링으로 균등 배치 — 특정 좌표 몰림 0 */\n"
                 "    const _p5630 = v5630ContZonePlan(zone, zd);\n"
                 "    state.lastSpawnPlan = { zone: zone.id, source: 'v5630-even', fallback: !!_p5630.fallback, cands: _p5630.cands || 0, camps: _p5630.camps.length, slots: _p5630.slots.length };\n"
                 "    return _p5630;\n"
                 "  }\n")
    s = s[:a] + new_block + s[b + len("    return { camps: camps, slots: slots, total: total };\n  }\n"):]

    # ── 12) 리스폰 위치 랜덤화 (slot.x,z 고정 → 구역 내 ±1.8~3.2wu walk=255) ──
    rep('respawn point', "    const e = spawnEnemy(kind, { x: sl.x, z: sl.z, slotIdx: i, campIdx: sl.camp });\n    if (!e) { sl.respawnT = 0.8; continue; }\n    sl.aliveEnemy = e; sl.kind = kind;\n    e.fieldSpawn = true; e.fadeT = 0; e.fadeDur = 0.5;   // v5.6.26: 0.5초 페이드인 + 지면 상승 등장 연출\n    // 안개/먼지 페이드 인 — 흙먼지 버스트 + 옅은 링\n    spawnRing(sl.x, sl.z, 0xd6dccf, 0.16, 0.72, 0.55, 0.02, 0.34);\n    spawnBurst(sl.x, 0.22, sl.z, 0xd9dfd2, 7, 0.5, 0.11, 0.38, 0.45);",
        "    /* v5.6.30 (#73695): 리스폰은 슬롯 고정 좌표가 아닌 해당 구역 내 ±1.8~3.2wu 랜덤 재출현 (walk 마스크 255 확인) */\n"
        "    const _rp5630 = (typeof v5630RespawnPoint === 'function') ? v5630RespawnPoint(sl) : { x: sl.x, z: sl.z, r: 0 };\n"
        "    const _sx5630 = _rp5630.x, _sz5630 = _rp5630.z;\n"
        "    const e = spawnEnemy(kind, { x: _sx5630, z: _sz5630, slotIdx: i, campIdx: sl.camp });\n"
        "    if (!e) { sl.respawnT = 0.8; continue; }\n"
        "    sl.aliveEnemy = e; sl.kind = kind; sl.lastSpawn = { x: _sx5630, z: _sz5630, r: _rp5630.r, at: Date.now() };\n"
        "    e.spawnOffsetWu = _rp5630.r; e.fieldSpawn = true; e.fadeT = 0; e.fadeDur = 0.5;   // v5.6.26: 0.5초 페이드인 + 지면 상승 등장 연출\n"
        "    // 안개/먼지 페이드 인 — 흙먼지 버스트 + 옅은 링\n"
        "    spawnRing(_sx5630, _sz5630, 0xd6dccf, 0.16, 0.72, 0.55, 0.02, 0.34);\n"
        "    spawnBurst(_sx5630, 0.22, _sz5630, 0xd9dfd2, 7, 0.5, 0.11, 0.38, 0.45);")

    # ── 13) 루멘 ×2 — 전 몬스터(일반·정예·준보스·보스) ──
    rep('lumen x2', "  const lumenGain = lootMul <= 0 ? 0 : Math.max(1, Math.round(baseLumen * lootMul * (killer && killer.comp ? killer.comp.lumenMul : 1)));\n  save.lumen += lumenGain;",
        "  const _lm5630 = (typeof V5630 !== 'undefined' && V5630.LUMEN_MULT) ? V5630.LUMEN_MULT : 2;   /* v5.6.30 (#73709·#73715): 전 몬스터 루멘 ×2 */\n"
        "  const lumenGain = lootMul <= 0 ? 0 : Math.max(1, Math.round(baseLumen * lootMul * (killer && killer.comp ? killer.comp.lumenMul : 1) * _lm5630));\n"
        "  try { state.lastLumenGain = { at: Date.now(), kind: e.variant || e.kind, lv: e.enemyLvl, baseLumen: baseLumen, lootMul: lootMul, compMul: (killer && killer.comp ? killer.comp.lumenMul : 1), mult: _lm5630, gain: lumenGain, boss: !!(E && (E.boss || E.midBoss || E.contBoss)), elite: !!(E && E.elite) }; } catch (eL) {}\n"
        "  save.lumen += lumenGain;")

    # ── 14) 모듈 삽입 (boot() 바로 위) ──
    tail = '\nboot();\n})();'
    if s.count(tail) != 1:
        raise SystemExit('FAIL tail anchor %d' % s.count(tail))
    mod = open(MOD, encoding='utf-8').read()
    if '\nboot();' in mod:
        raise SystemExit('module contains boot anchor!')
    s = s.replace(tail, '\n/* ═════════════ v5.6.30 통합 모듈 (0 크레딧) ═════════════ */\n' + mod + '\nboot();\n})();')

    open(SRC, 'w', encoding='utf-8').write(s)
    print('PATCHED index.html', orig_len, '->', len(s), '· md5', hashlib.md5(s.encode('utf-8')).hexdigest())

    # ── 15) assets/town_npcs_data.js — 아린·이린 실 3D GLB 교체 ──
    P2 = os.path.join(ROOT, 'assets/town_npcs_data.js')
    t = open(P2, encoding='utf-8').read()
    def rep2(name, old, new):
        nonlocal t
        c = t.count(old)
        if c != 1:
            raise SystemExit(f'FAIL npc[{name}] count={c}')
        t = t.replace(old, new)
    rep2('ti_scroll model', "      modelKey: 'yurina', glb: 'assets/yurina_h35_opt.glb', glbBytes: 1000000, sex: 'f', heightCm: 168,\n      greeting: '어서 오세요! 귀환 40, 순간이동 100 루멘! 언니 아린은 백은 성채에 있답니다.'",
         "      modelKey: 'irin', glb: 'assets/irin_h35_opt.glb', glbBytes: 1002484, sex: 'f', heightCm: 168,\n      greeting: '아, 저희 언니를 아시나요? 지인 할인 10% 드릴게요! — 어서 오세요! 귀환 40 · 순간이동 100 루멘! 언니 아린은 백은 성채에 있답니다.'   /* v5.6.30: 이린 실 3D GLB (청록 쌍둥이 · 망토 없음) */")
    rep2('sc_scroll model', "      modelKey: 'bella', glb: 'assets/bella_h35_opt.glb', glbBytes: 1000000, sex: 'f', heightCm: 170,\n      greeting: '백은의 주문서는 내가 맡지요. 귀환 40 · 순간이동 100 · 젤과 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘.'",
         "      modelKey: 'arin', glb: 'assets/arin_h35_opt.glb', glbBytes: 1004376, sex: 'f', heightCm: 168,\n      greeting: '백은의 주문서는 내가 맡지요. 귀환 40 · 순간이동 100 · 젤과 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘. 동생 이린은 태초의 섬에 있답니다. 지인 할인 10%는 자매가 함께할 때 드려요.'   /* v5.6.30: 아린 실 3D GLB (보라·금빛 · 3D 벨벳 롱 케이프) */")
    open(P2, 'w', encoding='utf-8').write(t)
    print('PATCHED town_npcs_data.js', len(t))

    # ── 16) assets/jiu3d_pickmeup_core.js — 원정 루멘 ×2 ──
    P3 = os.path.join(ROOT, 'assets/jiu3d_pickmeup_core.js')
    t = open(P3, encoding='utf-8').read()
    c1 = t.count("var baseAden = Math.max(5, Math.round((z.offline ? z.offline.aden : 50) * durH * eff * durMul));")
    if c1 != 2:
        raise SystemExit('FAIL pickmeup baseAden count=%d' % c1)
    t = t.replace("var baseAden = Math.max(5, Math.round((z.offline ? z.offline.aden : 50) * durH * eff * durMul));",
                  "var baseAden = Math.max(5, Math.round((z.offline ? z.offline.aden : 50) * durH * eff * durMul * 2));   /* v5.6.30 (#73715): 원정 루멘 ×2 */")
    old_bonus = "if (team.goal && team.goal.id === 'treasure_hunt') res.adenBonus = Math.round((z.offline ? z.offline.aden : 50) * 0.4);"
    if t.count(old_bonus) != 1:
        raise SystemExit('FAIL adenBonus count=%d' % t.count(old_bonus))
    t = t.replace(old_bonus, "if (team.goal && team.goal.id === 'treasure_hunt') res.adenBonus = Math.round((z.offline ? z.offline.aden : 50) * 0.4 * 2);   /* v5.6.30: 원정 보물 목표 루멘 ×2 */")
    open(P3, 'w', encoding='utf-8').write(t)
    print('PATCHED jiu3d_pickmeup_core.js', len(t))


if __name__ == '__main__':
    main()
