#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.23 → v5.6.24 패치 (0 크레딧)
  ① ③ 백은의 성채 잔여 2종(늑대인간·다크엘프 궁수 + bow_opt) ② 거미굴 4 + 황금 회당 4 정적 8종(프로시저럴 워킹 · 발광 유충 금색 틴트)
  ③ SFX 6종(assets/sfx/*.ogg) + 'teal' 무음 호출 ×3 수정 ④ v5624 검증 API
"""
import io, sys, re

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig_len = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[{label}] expected {n} occurrence(s), got {c} :: {old[:90]!r}'
    s = s.replace(old, new)
    log.append((label or old[:40], n))


# ════════════ 1. 버전 문자열 v5.6.23 → v5.6.24 (UI 4곳) ════════════
rep('<title>《JIU ONLINE》 3D · v5.6.23 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.24 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.23</span>', '<span class="hud-badge">3D · v5.6.24</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.23</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.24</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.23 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.23 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.24 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.24 · ' + label);", 1, 'doctitle')

# ════════════ 2. 대륙 존 풀 오버레이 (CONT 직후) ════════════
rep("const CONT = window.JIU_CONTINENT;\nconst CONT_KEYS = CONT.keys;",
    """const CONT = window.JIU_CONTINENT;
/* v5.6.24 — 신규 몬스터 10종 맵 연결 (0 크레딧 · canon JIU_CONTINENT 파일 무수정 · 런타임 풀 오버레이)
   · ③ 백은의 성채 「녹주석 거미 회랑」 입구 구역 w_spider(Lv.26~35) ← 거미굴 3종(독거미 새끼·은거미줄 방직꾼·고치 추적자)
   · ③ 남문 「여왕의 금빛 회랑」 입구 구역 s_southroad ← 황금 회당 3종(호박 일개미·병정 개미·발광 유충)
   · 두 던전 보스(심연의 어미거미·호박 여왕개미)는 던전 맵(1-1·5-5) 미개방 → ENEMY_DEFS/MODELS 등록 + 사전 로드만 (필드 풀/필드 보스 슬롯 미투입) */
(function () {
  try {
    const M = (CONT.maps || {}).silver_citadel; if (!M || !M.zones) return;
    const zs = {}; M.zones.forEach(z => { zs[z.id] = z; });
    if (zs.w_spider) zs.w_spider.pool = { venom_spiderling: 220, silverweb_spinner: 180, cocoon_stalker: 140, werewolf: 90, dark_elf_warrior: 110, dark_elf_archer: 100, dark_elf_mage: 80, bugbear: 90, dark_elf_guardian: 12 };
    if (zs.s_southroad) zs.s_southroad.pool = Object.assign({}, zs.s_southroad.pool, { amber_worker_ant: 90, soldier_ant: 70, glow_larva: 80 });
  } catch (e) {}
})();
const CONT_KEYS = CONT.keys;""", 1, 'cont-overlay')

# ════════════ 3. MODELS 10종 추가 ════════════
anchor_models = "  grove_warden:      { key: 'grove_warden',      label: '숲의 수호자',       short: '숲의 수호자',       sex: 'm', grade: 'monster', cm: 285, base: 1.781, nativeH: 0.981, halfW: 0.264, rigged: true, eager: false, url: 'assets/grove_warden_h35_opt.glb',      bytes: 1201108, tris: 19898 },\n};"
assert s.count(anchor_models) == 1
models_new = """  /* v5.6.24 — ③ 백은의 성채 잔여 2종(늑대인간·다크엘프 궁수 · 65본 리깅) + 에메랄드 거미굴 4 · 황금 회당 4 (정적 8종 · rigged:false → setupStaticModel TANGENT 삭제 경로) */
  werewolf:          { key: 'werewolf',          label: '늑대인간',        short: '늑대인간',        sex: 'm', grade: 'monster', cm: 190, base: 1.188, nativeH: 0.981, halfW: 0.331, rigged: true,  eager: false, url: 'assets/werewolf_h35_opt.glb',        bytes: 1307792, tris: 19208 },
  dark_elf_archer:   { key: 'dark_elf_archer',   label: '다크엘프 궁수',   short: '다크엘프 궁수',   sex: 'f', grade: 'monster', cm: 176, base: 1.100, nativeH: 0.980, halfW: 0.286, rigged: true,  eager: false, url: 'assets/dark_elf_archer_h35_opt.glb',   bytes: 999216,  tris: 19342 },
  venom_spiderling:  { key: 'venom_spiderling',  label: '독거미 새끼',     short: '독거미 새끼',     sex: 'm', grade: 'monster', cm: 65,  base: 0.406, nativeH: 0.453, halfW: 0.500, rigged: false, eager: false, url: 'assets/venom_spiderling_h35_opt.glb',  bytes: 820908,  tris: 19844 },
  silverweb_spinner: { key: 'silverweb_spinner', label: '은거미줄 방직꾼', short: '은거미줄 방직꾼', sex: 'm', grade: 'monster', cm: 105, base: 0.656, nativeH: 0.467, halfW: 0.500, rigged: false, eager: false, url: 'assets/silverweb_spinner_h35_opt.glb', bytes: 868420,  tris: 19480 },
  cocoon_stalker:    { key: 'cocoon_stalker',    label: '고치 추적자',     short: '고치 추적자',     sex: 'm', grade: 'monster', cm: 130, base: 0.813, nativeH: 0.552, halfW: 0.500, rigged: false, eager: false, url: 'assets/cocoon_stalker_h35_opt.glb',    bytes: 904284,  tris: 19716 },
  abyssal_broodmother_boss: { key: 'abyssal_broodmother_boss', label: '심연의 어미거미', short: '심연의 어미거미', sex: 'f', grade: 'monster', cm: 270, base: 1.688, nativeH: 0.723, halfW: 0.500, rigged: false, eager: false, url: 'assets/abyssal_broodmother_boss_h35_opt.glb', bytes: 877056, tris: 19406 },
  amber_worker_ant:  { key: 'amber_worker_ant',  label: '호박 일개미',     short: '호박 일개미',     sex: 'm', grade: 'monster', cm: 85,  base: 0.531, nativeH: 0.559, halfW: 0.500, rigged: false, eager: false, url: 'assets/amber_worker_ant_h35_opt.glb',  bytes: 824224,  tris: 19318 },
  soldier_ant:       { key: 'soldier_ant',       label: '병정 개미',       short: '병정 개미',       sex: 'm', grade: 'monster', cm: 115, base: 0.719, nativeH: 0.495, halfW: 0.490, rigged: false, eager: false, url: 'assets/soldier_ant_h35_opt.glb',       bytes: 788264,  tris: 19712 },
  glow_larva:        { key: 'glow_larva',        label: '발광 유충',       short: '발광 유충',       sex: 'm', grade: 'monster', cm: 65,  base: 0.406, nativeH: 0.402, halfW: 0.269, rigged: false, eager: false, url: 'assets/glow_larva_h35_opt.glb',        bytes: 759500,  tris: 19510 },
  amber_queen_ant_boss: { key: 'amber_queen_ant_boss', label: '호박 여왕개미', short: '호박 여왕개미', sex: 'f', grade: 'monster', cm: 260, base: 1.625, nativeH: 1.000, halfW: 0.479, rigged: false, eager: false, url: 'assets/amber_queen_ant_boss_h35_opt.glb', bytes: 808896, tris: 19412 },
};"""
rep(anchor_models, anchor_models[:-2] + models_new, 1, 'models')

# ════════════ 4. MODEL_KEYS ════════════
rep("  'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden'];   // v5.6.23: 신규 전용 3D GLB 7종",
    "  'lighthouse_keeper', 'bugbear_warlord', 'skeleton_lancer', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden',\n  'werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss'];   // v5.6.23: 신규 전용 3D GLB 7종 · v5.6.24: 몬스터 10종(늑대인간·다크엘프 궁수 + 거미 4·개미 4)", 1, 'model_keys')

# ════════════ 5. RIGGED_KEYS (리깅 2종만 — 정적 8종은 setupStaticModel 경로) ════════════
rep("'briar_golem', 'grove_warden'];   // v5.6.4: 신규 창병 3종 + 쌍단검 3종 리깅 추가 · v5.6.5: 카르툰(영웅·보스 공용) · v5.6.23: 신규 전용 7종",
    "'briar_golem', 'grove_warden', 'werewolf', 'dark_elf_archer'];   // v5.6.4: 신규 창병 3종 + 쌍단검 3종 리깅 추가 · v5.6.5: 카르툰(영웅·보스 공용) · v5.6.23: 신규 전용 7종 · v5.6.24: 늑대인간·다크엘프 궁수(65본) — 정적 8종(거미·개미)은 비리깅", 1, 'rigged_keys')

# ════════════ 6. MOTION_CLASS ════════════
rep("  lighthouse_keeper: 'soldier', bugbear_warlord: 'boss', mist_fae: 'seiren', crystal_sprite: 'boss', briar_golem: 'boss', grove_warden: 'boss',\n};",
    "  lighthouse_keeper: 'soldier', bugbear_warlord: 'boss', mist_fae: 'seiren', crystal_sprite: 'boss', briar_golem: 'boss', grove_warden: 'boss',\n  /* v5.6.24 — 늑대인간 = 라이칸 계열 'boss' · 다크엘프 궁수는 기존 'archer' 유지 · 정적 8종(거미·개미)은 animateBeast 프로시저럴 크롤 모션 */\n  werewolf: 'boss',\n};", 1, 'motion_class')

# ════════════ 7. MONSTER_DROPS 10종 ════════════
drops_anchor = '  grove_warden_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 3, "stone": 4}, "extra": {"gearPct": 45, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}}\n};'
assert s.count(drops_anchor) == 1
drops_new = """  grove_warden_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 3, "stone": 4}, "extra": {"gearPct": 45, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}},
  /* v5.6.24 — 늑대인간 + 거미굴 4 + 황금 회당 4 */
  werewolf: {"gearPct": 2.9, "scrollPct": 1.2, "stonePct": 1.0, "redPotionPct": 4.6, "bluePotionPct": 2.5, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  venom_spiderling: {"gearPct": 2.4, "scrollPct": 1.0, "stonePct": 0.8, "redPotionPct": 4.2, "bluePotionPct": 2.2, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  silverweb_spinner: {"gearPct": 2.7, "scrollPct": 1.1, "stonePct": 0.9, "redPotionPct": 4.4, "bluePotionPct": 2.4, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  cocoon_stalker: {"gearPct": 3.0, "scrollPct": 1.25, "stonePct": 1.0, "redPotionPct": 4.6, "bluePotionPct": 2.5, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  abyssal_broodmother_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 3, "stone": 3}, "extra": {"gearPct": 45, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}},
  amber_worker_ant: {"gearPct": 2.0, "scrollPct": 0.8, "stonePct": 0.6, "redPotionPct": 3.8, "bluePotionPct": 2.0, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  soldier_ant: {"gearPct": 2.3, "scrollPct": 0.95, "stonePct": 0.75, "redPotionPct": 4.0, "bluePotionPct": 2.2, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  glow_larva: {"gearPct": 1.9, "scrollPct": 0.75, "stonePct": 0.6, "redPotionPct": 3.6, "bluePotionPct": 2.0, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  amber_queen_ant_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 2, "stone": 3}, "extra": {"gearPct": 40, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}}
};"""
rep(drops_anchor, drops_new, 1, 'drops')

# ════════════ 8. ENEMY_DEFS — dark_elf_archer 전용 모델 교체 + 신규 10종 (werewolf + 거미·개미 8) ════════════
old_archer = "  dark_elf_archer: { name: '다크엘프 궁수', model: 'dark_elf', race: 'dark_elf', lv: 27, levelRule: 'max_zone_min', hp: 691, atk: 15, exp: 150, lumen: 90, speed: 0.80, cd: 1.7, aggro: 5.4, range: 0.70, scale: 0.98, passive: false, dot: '#8fe0ff', dotR: 7.4, tint: [0.94, 0.97, 1.0], emissive: 0x0a1826, emInt: 0.06, normalScale: 1.42, rim: { top: 0x8fd8ff, bottom: 0x1c3a5c, strength: 0.30, power: 2.4 }, aura: 0x5fb0ff, drops: MONSTER_DROPS.dark_elf_archer },"
new_archer = "  dark_elf_archer: { name: '다크엘프 궁수', model: 'dark_elf_archer', race: 'dark_elf', lv: 27, levelRule: 'max_zone_min', hp: 691, atk: 15, exp: 150, lumen: 90, speed: 0.80, cd: 1.7, aggro: 5.4, range: 0.70, scale: 1.0, passive: false, dot: '#8fe0ff', dotR: 7.4, tint: [1.0, 1.0, 1.0], emissive: 0x0a1826, emInt: 0.05, normalScale: 1.42, rim: { top: 0x8fd8ff, bottom: 0x1c3a5c, strength: 0.30, power: 2.4 }, aura: 0x5fb0ff, drops: MONSTER_DROPS.dark_elf_archer },   /* v5.6.24: dark_elf 임시 대체 해제 → 전용 3D GLB(176cm · 1.100× · 65본) + LeftHand bow_opt.glb 부착 · 원본 Tripo 색 보존 */"
rep(old_archer, new_archer, 1, 'enemydef-archer')

morg_end = "aura: 0x9b5cff, aura2: 0xff6ad5, drops: MONSTER_DROPS.morgana_boss },\n};"
assert s.count(morg_end) == 1
enemy_new = """aura: 0x9b5cff, aura2: 0xff6ad5, drops: MONSTER_DROPS.morgana_boss },
  /* v5.6.24 — ③ 백은의 성채 늑대인간(전용 65본 GLB) + 에메랄드 거미굴 4 · 황금 회당 4 (scale:1.0 · 배율은 MODELS.base · 정적 8종은 비리깅) */
  werewolf: { name: '늑대인간', model: 'werewolf', race: 'beast', lv: 29, levelRule: 'max_zone_min', hp: 1010, atk: 17, exp: 190, lumen: 110, speed: 0.86, cd: 1.45, aggro: 5.6, range: 0.62, scale: 1.0, passive: false, dot: '#c9d2ff', dotR: 7.8, tint: [1.0, 0.99, 0.98], emissive: 0x0e0a1a, emInt: 0.05, normalScale: 1.45, rim: { top: 0xd6d0ff, bottom: 0x2a2444, strength: 0.32, power: 2.4 }, aura: 0x8f86e0, drops: MONSTER_DROPS.werewolf },
  venom_spiderling: { name: '독거미 새끼', model: 'venom_spiderling', race: 'spider', lv: 26, levelRule: 'max_zone_min', hp: 620, atk: 13, exp: 120, lumen: 68, speed: 0.92, cd: 1.35, aggro: 5.0, range: 0.52, scale: 1.0, passive: false, dot: '#9dff6a', dotR: 6.4, tint: [1.0, 1.0, 1.0], emissive: 0x06120a, emInt: 0.05, normalScale: 1.40, rim: { top: 0xb6f28a, bottom: 0x1c3a16, strength: 0.28, power: 2.5 }, aura: 0x6fae4a, drops: MONSTER_DROPS.venom_spiderling },   /* v5.6.24: 거미굴 정적 GLB(65cm · 0.406×) · 프로시저럴 크롤 */
  silverweb_spinner: { name: '은거미줄 방직꾼', model: 'silverweb_spinner', race: 'spider', lv: 28, levelRule: 'max_zone_min', hp: 780, atk: 15, exp: 150, lumen: 82, speed: 0.86, cd: 1.45, aggro: 5.2, range: 0.56, scale: 1.0, passive: false, dot: '#cfe4ff', dotR: 7.0, tint: [1.0, 1.0, 1.0], emissive: 0x0a1018, emInt: 0.05, normalScale: 1.42, rim: { top: 0xd6e6ff, bottom: 0x263450, strength: 0.30, power: 2.4 }, aura: 0x9fb8e0, drops: MONSTER_DROPS.silverweb_spinner },
  cocoon_stalker: { name: '고치 추적자', model: 'cocoon_stalker', race: 'spider', lv: 30, levelRule: 'max_zone_min', hp: 980, atk: 17, exp: 180, lumen: 100, speed: 0.90, cd: 1.40, aggro: 5.4, range: 0.58, scale: 1.0, passive: false, dot: '#d8b6ff', dotR: 7.8, tint: [1.0, 1.0, 1.0], emissive: 0x120a1e, emInt: 0.05, normalScale: 1.44, rim: { top: 0xd8c2ff, bottom: 0x2e2050, strength: 0.30, power: 2.4 }, aura: 0xa88ae0, drops: MONSTER_DROPS.cocoon_stalker },
  abyssal_broodmother_boss: { name: '심연의 어미거미', model: 'abyssal_broodmother_boss', race: 'spider', lv: 35, levelRule: 'boss_level', hp: 17000, atk: 36, exp: 2600, lumen: 1300, speed: 0.54, cd: 2.2, aggro: 10.0, range: 0.95, scale: 1.0, boss: true, passive: false, dot: '#7ff0c0', dotR: 11.0, tint: [1.0, 1.0, 1.0], emissive: 0x06161a, emInt: 0.07, normalScale: 1.50, metalness: 0.6, roughness: 0.4, rim: { top: 0xa8ffe0, bottom: 0x16443c, strength: 0.44, power: 2.2 }, aura: 0x5fe0b0, aura2: 0x8a6bff, bossHalo: true, drops: MONSTER_DROPS.abyssal_broodmother_boss },   /* v5.6.24: 거미굴 보스(270cm · 1.688×) — 던전 1-1 미개방 → ENEMY_DEFS/MODELS 등록만 */
  amber_worker_ant: { name: '호박 일개미', model: 'amber_worker_ant', race: 'ant', lv: 17, levelRule: 'max_zone_min', hp: 320, atk: 9, exp: 62, lumen: 36, speed: 0.96, cd: 1.35, aggro: 5.0, range: 0.52, scale: 1.0, passive: false, dot: '#ffc85a', dotR: 6.6, tint: [1.0, 1.0, 1.0], emissive: 0x1a1004, emInt: 0.05, normalScale: 1.40, rim: { top: 0xffd88a, bottom: 0x4a2c0e, strength: 0.28, power: 2.4 }, aura: 0xd99a3c, drops: MONSTER_DROPS.amber_worker_ant },   /* v5.6.24: 황금 회당 정적 GLB(85cm · 0.531×) */
  soldier_ant: { name: '병정 개미', model: 'soldier_ant', race: 'ant', lv: 19, levelRule: 'max_zone_min', hp: 430, atk: 11, exp: 82, lumen: 46, speed: 0.90, cd: 1.50, aggro: 5.2, range: 0.58, scale: 1.0, passive: false, dot: '#ff9a3c', dotR: 7.2, tint: [1.0, 1.0, 1.0], emissive: 0x1c0c02, emInt: 0.05, normalScale: 1.42, rim: { top: 0xffb066, bottom: 0x3a1c08, strength: 0.30, power: 2.4 }, aura: 0xd87a2c, drops: MONSTER_DROPS.soldier_ant },
  glow_larva: { name: '발광 유충', model: 'glow_larva', race: 'ant', lv: 16, levelRule: 'max_zone_min', hp: 280, atk: 8, exp: 52, lumen: 32, speed: 0.66, cd: 1.75, aggro: 4.6, range: 0.50, scale: 1.0, passive: false, dot: '#ffe08a', dotR: 6.6, tint: [1.0, 0.80, 0.42], emissive: 0x4a2a06, emInt: 0.20, normalScale: 1.35, rim: { top: 0xffe6a8, bottom: 0x6a4412, strength: 0.32, power: 2.3 }, aura: 0xffce6a, drops: MONSTER_DROPS.glow_larva },   /* v5.6.24: 원본 baseColor 연한 크림빛 → 따뜻한 금색 틴트 보정 (1.0/0.80/0.42 = #ffcc6b) + 은은한 호박 emissive */
  amber_queen_ant_boss: { name: '호박 여왕개미', model: 'amber_queen_ant_boss', race: 'ant', lv: 26, levelRule: 'boss_level', hp: 12000, atk: 30, exp: 2000, lumen: 900, speed: 0.56, cd: 2.1, aggro: 10.0, range: 0.92, scale: 1.0, boss: true, passive: false, dot: '#ffbe4a', dotR: 11.0, tint: [1.0, 1.0, 1.0], emissive: 0x241202, emInt: 0.07, normalScale: 1.50, metalness: 0.55, roughness: 0.40, rim: { top: 0xffd88a, bottom: 0x5a300c, strength: 0.44, power: 2.2 }, aura: 0xffbe4a, aura2: 0xffe08a, bossHalo: true, drops: MONSTER_DROPS.amber_queen_ant_boss },   /* v5.6.24: 황금 회당 보스(260cm · 1.625×) — 던전 5-5 미개방 → ENEMY_DEFS/MODELS 등록만 */
};"""
rep(morg_end, enemy_new, 1, 'enemydef-new')

# ════════════ 9. MAP_DEFS models 사전 로드 ════════════
rep("    models: ['lycan', 'bugbear', 'ogre', 'dark_elf', 'skeleton_soldier', 'cursed_knight', 'morgana', 'king_bugbear', 'skeleton_lancer'],   // v5.6.23: 해골 창병 전용 GLB",
    "    models: ['lycan', 'bugbear', 'ogre', 'dark_elf', 'skeleton_soldier', 'cursed_knight', 'morgana', 'king_bugbear', 'skeleton_lancer', 'werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss'],   // v5.6.23: 해골 창병 전용 GLB · v5.6.24: 늑대인간·다크엘프 궁수 + 거미굴 4·황금 회당 4", 1, 'map-models-silver')
rep("    models: ['lycan', 'bugbear', 'skeleton_soldier', 'dark_elf', 'ghoul', 'plague_zombie', 'ogre', 'cursed_knight', 'skeleton_lancer'],   // v5.6.23: 해골 창병 전용 GLB",
    "    models: ['lycan', 'bugbear', 'skeleton_soldier', 'dark_elf', 'dark_elf_archer', 'ghoul', 'plague_zombie', 'ogre', 'cursed_knight', 'skeleton_lancer'],   // v5.6.23: 해골 창병 전용 GLB · v5.6.24: 다크엘프 궁수 전용 GLB", 1, 'map-models-cherry')

# ════════════ 10. animateBeast — 정적 몬스터 8종 프로시저럴 크롤 모션 ════════════
rep("  const isSlime = u.kind === 'slime';\n  const isOrc = u.kind === 'orc';   // v5.2: 오크 — 리깅 미완이므로 절차적 idle/walk/attack/hit 모션 (무거운 덩치)\n  if (moving) u.phase += dt * (isSlime ? 8.6 : (isOrc ? 6.4 : 9.2)) * clamp((u.curSpd || 0.9) / 0.95, 0.55, 1.8);",
    """  const isSlime = u.kind === 'slime';
  const isOrc = u.kind === 'orc';   // v5.2: 오크 — 리깅 미완이므로 절차적 idle/walk/attack/hit 모션 (무거운 덩치)
  /* v5.6.24 — 비인간형 정적 몬스터(거미 4 · 개미 4) 프로시저럴 크롤: 바디 보빙 · 피치/롤 스웨이 · 공격 런지 · 피격 흔들림 */
  const sk24 = u.kind;
  const isSpider = (sk24 === 'venom_spiderling' || sk24 === 'silverweb_spinner' || sk24 === 'cocoon_stalker' || sk24 === 'abyssal_broodmother_boss');
  const isAnt = (sk24 === 'amber_worker_ant' || sk24 === 'soldier_ant' || sk24 === 'amber_queen_ant_boss');
  const isLarva = (sk24 === 'glow_larva');
  const isCrawl = isSpider || isAnt || isLarva;
  if (moving) u.phase += dt * (isSlime ? 8.6 : (isOrc ? 6.4 : (isLarva ? 6.0 : (isSpider ? 10.6 : (isAnt ? 12.4 : 9.2))))) * clamp((u.curSpd || 0.9) / 0.95, 0.55, 1.8);""", 1, 'beast-phase')

rep("""    if (isSlime) {
      bob = Math.abs(sp) * 0.045 * ws; squash = Math.abs(sp) * 0.10 * ws - 0.02 * ws;
      lean = 0.10 + 0.05 * u.walkSpeed; roll = sp * 0.05 * ws;
    } else if (isOrc) {""",
    """    if (isSlime) {
      bob = Math.abs(sp) * 0.045 * ws; squash = Math.abs(sp) * 0.10 * ws - 0.02 * ws;
      lean = 0.10 + 0.05 * u.walkSpeed; roll = sp * 0.05 * ws;
    } else if (isSpider) {
      /* 거미 — 8다리 교대 리듬: 낮고 빠른 보빙 + 전후 피치 스웨이 + 큰 좌우 롤 */
      bob = (0.010 + 0.026 * Math.abs(sp)) * ws;
      squash = (0.020 * Math.abs(sp) - 0.006) * ws;
      lean = (0.05 + 0.04 * u.walkSpeed) + Math.sin(u.phase * 2) * 0.045 * ws;
      roll = sp * 0.16 * ws;
      yawTwist = -sp * 0.10 * ws;
      xShift = cs * 0.030 * ws;
    } else if (isAnt) {
      /* 개미 — 6다리 빠른 종종걸음: 잦은 보빙 + 몸통 좌우 실룩임 */
      bob = (0.008 + 0.020 * Math.abs(sp)) * ws;
      squash = (0.024 * Math.abs(sp) - 0.008) * ws;
      lean = (0.06 + 0.04 * u.walkSpeed) + Math.sin(u.phase * 2) * 0.030 * ws;
      roll = sp * 0.10 * ws;
      yawTwist = -sp * 0.14 * ws;
      xShift = cs * 0.026 * ws;
    } else if (isLarva) {
      /* 유충 — 마디 물결: 세로 사인 보빙 + 완만한 피치 물결 (롤 최소) */
      bob = (0.016 + 0.034 * (0.5 + 0.5 * sp)) * ws;
      squash = (0.050 * sp - 0.010) * ws;
      lean = 0.04 + Math.sin(u.phase + 0.6) * 0.09 * ws;
      roll = Math.sin(u.phase * 0.5) * 0.025 * ws;
    } else if (isOrc) {""", 1, 'beast-walk')

rep("""    if (isSlime) {
      bob = 0.004 + br * 0.010; squash = br * 0.05;
      roll = Math.sin(u.phase * 0.5) * 0.014; yawTwist = Math.sin(u.phase * 0.33) * 0.05;
    } else if (isOrc) {""",
    """    if (isSlime) {
      bob = 0.004 + br * 0.010; squash = br * 0.05;
      roll = Math.sin(u.phase * 0.5) * 0.014; yawTwist = Math.sin(u.phase * 0.33) * 0.05;
    } else if (isSpider) {
      /* 거미 대기 — 낮게 웅크린 채 다리 미세 롤 + 복부 들썩임 */
      bob = 0.004 + br * 0.008; squash = br * 0.030;
      roll = Math.sin(u.phase * 0.5) * 0.030; yawTwist = Math.sin(u.phase * 0.33) * 0.05;
      lean = 0.02 + br * 0.012;
    } else if (isAnt) {
      bob = 0.003 + br * 0.006; squash = br * 0.024;
      roll = Math.sin(u.phase * 0.5) * 0.022; yawTwist = Math.sin(u.phase * 0.33) * 0.07;
      lean = 0.015 + br * 0.010;
    } else if (isLarva) {
      /* 유충 대기 — 상하 물결(사인 보빙) */
      bob = 0.004 + br * 0.022; squash = br * 0.045;
      lean = 0.02 + Math.sin(u.phase * 0.8) * 0.035;
      roll = Math.sin(u.phase * 0.5) * 0.018;
    } else if (isOrc) {""", 1, 'beast-idle')

rep("""      if (isSlime) {
        lean += e * 0.26; roll += -dir * e * 0.18; yawTwist += dir * e * 0.55;
        zLunge = e * 0.12; bob += e * 0.03;
      } else if (isOrc) {""",
    """      if (isSlime) {
        lean += e * 0.26; roll += -dir * e * 0.18; yawTwist += dir * e * 0.55;
        zLunge = e * 0.12; bob += e * 0.03;
      } else if (isCrawl) {
        /* 거미·개미·유충 공격 — 낮게 웅크렸다 빠르게 앞으로 런지 (돌진 덮치기) */
        const w = envWind(p), k = envStrike(p);
        const sx = (isSpider || isAnt) ? 1.35 : 1.0;
        lean += (-0.16 * w + 0.42 * k) * sx;
        roll += -dir * (0.06 * w + 0.18 * k);
        yawTwist += dir * (-0.14 * w + 0.34 * k);
        zLunge += (-0.10 * w + 0.40 * k) * (isLarva ? 0.7 : 1.0);
        bob += 0.012 * w + 0.030 * k;
        squash += -0.050 * w + 0.060 * k;
      } else if (isOrc) {""", 1, 'beast-attack')

rep("  zLunge -= 0.115 * punchK;     // v5.4.2 제자리 피격 리코일 강화(월드 넉백 0)\n  if (isOrc) zLunge -= 0.03 * punchK;   // v5.2 오크 피격 리코일 강화",
    "  zLunge -= 0.115 * punchK;     // v5.4.2 제자리 피격 리코일 강화(월드 넉백 0)\n  if (isOrc) zLunge -= 0.03 * punchK;   // v5.2 오크 피격 리코일 강화\n  if (isCrawl && punchK > 0) { roll += Math.sin(t * 46) * 0.12 * punchK; yawTwist += Math.sin(t * 38) * 0.10 * punchK; }   // v5.6.24: 정적 몬스터 피격 흔들림", 1, 'beast-hit')

# ════════════ 11. SFX 팩 6종 + 'teal' 무음 수정 ════════════
# 11-1) switch 케이스 추가 + SFX_PACK 모듈
old_switch_end = "    case 'summon_hidden': [523, 784, 1046, 1568, 2093].forEach((f, i) => sfxTone(f, f, 'sine', 0.42, 0.11, i * 0.09)); sfxTone(131, 65, 'sine', 0.80, 0.10); sfxNoise(0.5, 0.10, 3600); break;\n  }\n  return true;\n}"
assert s.count(old_switch_end) == 1
new_switch_end = """    case 'summon_hidden': [523, 784, 1046, 1568, 2093].forEach((f, i) => sfxTone(f, f, 'sine', 0.42, 0.11, i * 0.09)); sfxTone(131, 65, 'sine', 0.80, 0.10); sfxNoise(0.5, 0.10, 3600); break;
    /* v5.6.24 — 'teal' 무음 호출 버그 수정: 토스트 색 'teal'과 혼동된 3곳을 적절한 효과음('potion'·'teleport')으로 연결 + 폴백 케이스 추가 */
    case 'teal': sfxTone(660, 880, 'sine', 0.10, 0.06); break;
    case 'potion': sfxTone(660, 990, 'sine', 0.12, 0.08); sfxTone(990, 1320, 'sine', 0.16, 0.06, 0.07); break;
    case 'teleport': sfxTone(320, 1240, 'sine', 0.30, 0.10); sfxNoise(0.18, 0.08, 1800); sfxTone(1560, 2080, 'triangle', 0.24, 0.07, 0.12); break;
  }
  return true;
}
/* ═════════════ v5.6.24 — 12시 당직 0 크레딧 SFX 팩 6종 (assets/sfx/*.ogg · 총 434KB) · 기존 sfx.ctx/sfx.master·음소거(state.soundOn) 연동 ═════════════ */
const SFX_PACK = {
  base: 'assets/sfx/',
  files: { boss_horn_lighthouse: 'sfx_boss_horn_lighthouse.ogg', boss_roar_bugbear: 'sfx_boss_roar_bugbear.ogg', boss_chime_grove: 'sfx_boss_chime_grove.ogg',
           bridge_waves_loop: 'sfx_bridge_waves_loop.ogg', seiren_reverse_slash: 'sfx_seiren_reverse_slash.ogg', boss_cooldown_clear: 'sfx_boss_cooldown_clear.ogg' },
  gain: { boss_horn_lighthouse: 0.80, boss_roar_bugbear: 0.85, boss_chime_grove: 0.85, seiren_reverse_slash: 0.55, boss_cooldown_clear: 0.85, bridge_waves_loop: 0.42 },
  buf: {}, lastAt: {}, plays: {}, loopSrc: null, loopGain: null, loopKey: '', loaded: 0, failed: {}, loading: null,
  load() {
    if (!sfx.ctx) return Promise.resolve(false);
    if (this.loading) return this.loading;
    this.loading = Promise.all(Object.keys(this.files).map(k => {
      if (this.buf[k]) return Promise.resolve();
      return fetch(this.base + this.files[k]).then(r => { if (!r.ok) throw new Error('http ' + r.status); return r.arrayBuffer(); })
        .then(ab => sfx.ctx.decodeAudioData(ab)).then(buf => { this.buf[k] = buf; this.loaded = Object.keys(this.buf).length; })
        .catch(e => { this.failed[k] = String(e && e.message || e); });
    })).then(() => { this.loading = null; try { this.setAmbient(state.map); } catch (e) {} return true; });
    return this.loading;
  },
  play(k, minGapMs) {
    if (!sfxRunning() || !this.buf[k]) return false;
    const now = performance.now(); if (minGapMs && now - (this.lastAt[k] || 0) < minGapMs) return false;
    this.lastAt[k] = now; this.plays[k] = (this.plays[k] || 0) + 1;
    try {
      const c = sfx.ctx, s = c.createBufferSource(); s.buffer = this.buf[k];
      const g = c.createGain(); g.gain.value = this.gain[k] || 0.8;
      s.connect(g); g.connect(sfx.master); s.start();
      return true;
    } catch (e) { return false; }
  },
  setAmbient(mapKey) {
    try {
      const c = sfx.ctx; if (!c) return false;
      const want = (mapKey === 'bridge' && state.soundOn && state.playing && state.audioUnlocked) ? 'bridge_waves_loop' : '';
      if (want === this.loopKey) return true;
      if (this.loopSrc) { try { this.loopGain.gain.setTargetAtTime(0, c.currentTime, 0.25); this.loopSrc.stop(c.currentTime + 1.0); } catch (e) {} this.loopSrc = null; this.loopGain = null; }
      this.loopKey = want; if (!want || !this.buf[want]) return true;
      const s = c.createBufferSource(); s.buffer = this.buf[want]; s.loop = true;
      const g = c.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(this.gain[want], c.currentTime, 0.35);
      s.connect(g); g.connect(sfx.master); s.start(); this.loopSrc = s; this.loopGain = g;
      return true;
    } catch (e) { return false; }
  },
};
const SFX_CONT_BOSS = { lighthouse_keeper: 'boss_horn_lighthouse', bugbear_warlord: 'boss_roar_bugbear', grove_warden_boss: 'boss_chime_grove' };"""
rep(old_switch_end, new_switch_end, 1, 'sfx-switch-and-pack')

# 11-2) sfxUnlock → 최초 언락 후 1회 백그라운드 로드
rep("    if (sfx.ctx.state === 'suspended') { const p = sfx.ctx.resume(); if (p && p.catch) p.catch(() => {}); }\n    return true;",
    "    if (sfx.ctx.state === 'suspended') { const p = sfx.ctx.resume(); if (p && p.catch) p.catch(() => {}); }\n    if (sfx['_packKick'] !== true) { sfx['_packKick'] = true; try { SFX_PACK.load(); } catch (e) {} }   // v5.6.24: SFX 팩 6종 최초 언락 후 1회 백그라운드 로드\n    return true;", 1, 'sfxUnlock-load')

# 11-3) unlockAudio · setSound · beginPlay · applyMap → 앰비언트 동기화
rep("function unlockAudio() {\n  state.audioUnlocked = true;\n  try { sfxUnlock(); } catch (e) {}",
    "function unlockAudio() {\n  state.audioUnlocked = true;\n  try { sfxUnlock(); } catch (e) {}\n  try { SFX_PACK.setAmbient(state.map); } catch (e) {}   // v5.6.24: 대교 파도 루프 동기화", 1, 'unlockAudio-ambient')
rep("  if (state.soundOn) { if (state.audioUnlocked && state.playing) bgm.play().catch(() => {}); }\n  else { try { bgm.pause(); } catch (e) {} }\n}",
    "  if (state.soundOn) { if (state.audioUnlocked && state.playing) bgm.play().catch(() => {}); }\n  else { try { bgm.pause(); } catch (e) {} }\n  try { SFX_PACK.setAmbient(state.map); } catch (e) {}   // v5.6.24: 음소거/해제 시 파도 루프 페이드아웃/인\n}", 1, 'setSound-ambient')
rep("  if (state.audioUnlocked && state.soundOn) { try { bgm.currentTime = BGM_LOOP.start; bgm.play().catch(() => {}); } catch (e) {} }\n  saveNow();",
    "  if (state.audioUnlocked && state.soundOn) { try { bgm.currentTime = BGM_LOOP.start; bgm.play().catch(() => {}); } catch (e) {} }\n  try { SFX_PACK.setAmbient(state.map); } catch (e) {}   // v5.6.24: 시작 시 대교 파도 루프 동기화\n  saveNow();", 1, 'beginPlay-ambient')
rep("function applyMap(key, opts) {\n  opts = opts || {};\n  state.map = key;",
    "function applyMap(key, opts) {\n  opts = opts || {};\n  state.map = key;\n  try { SFX_PACK.setAmbient(key); } catch (e) {}   // v5.6.24: 끝없는 대교 진입 → 파도 루프 페이드 인 · 타 맵 이탈 → 페이드 아웃", 1, 'applyMap-ambient')

# 11-4) 대륙 보스 등장음 (2s 가드)
rep("    const e = spawnEnemy(sl.def.kind, { x: x, z: z });\n    if (e) { e.contBoss = true; e.contBossDef = sl.def; sl.e = e; }\n    else sl.respawnT = 2.0;",
    "    const e = spawnEnemy(sl.def.kind, { x: x, z: z });\n    if (e) { e.contBoss = true; e.contBossDef = sl.def; sl.e = e; const _h24 = SFX_CONT_BOSS[sl.def.kind]; if (_h24) { try { SFX_PACK.play(_h24, 2000); } catch (err) {} } }   // v5.6.24: 보스 등장 전용음 (등대지기 뱃고동·버그베어 포효·숲의 수호자 공명 · 2s 가드)\n    else sl.respawnT = 2.0;", 1, 'contboss-spawn-sfx')

# 11-5) 대륙 보스 격파 + 쿨타임 시작 클리어 벨
rep("    toast('🏆 ' + ((E && E.name) || _cdef.name || '필드 보스') + ' 격파! — 다음 출현 ⏳ ' + fmtBossDur(_csec * 1000) + ' 후', 'gold');\n  } else if (E.boss) {",
    "    toast('🏆 ' + ((E && E.name) || _cdef.name || '필드 보스') + ' 격파! — 다음 출현 ⏳ ' + fmtBossDur(_csec * 1000) + ' 후', 'gold');\n    try { SFX_PACK.play('boss_cooldown_clear', 1500); } catch (err) {}   // v5.6.24: 필드 보스 격파 + 쿨타임 시작 클리어 벨\n  } else if (E.boss) {", 1, 'contboss-kill-sfx')

# 11-6) 세이렌 스킬 타격 → 역수 쌍단검 이중 베기 (140ms 가드)
rep("  { const mc = motionClassOf(c.key); sfxPlay(isCrit ? 'crit' : (isSkill ? (mc === 'mage' ? 'skill_mage' : (mc === 'seiren' ? 'skill_seiren' : (mc === 'saint' ? 'skill_saint' : 'skill'))) : 'hit')); }",
    "  { const mc = motionClassOf(c.key);\n    /* v5.6.24 — 세이렌 스킬 타격 = 역수 쌍단검 이중 베기 실사운드(140ms 가드) · 미로드/음소거 시 기존 절차음 폴백 */\n    if (isSkill && mc === 'seiren' && SFX_PACK.play('seiren_reverse_slash', 140)) { sfx.last = 'seiren_reverse_slash'; sfx.lastAt = performance.now(); }\n    else sfxPlay(isCrit ? 'crit' : (isSkill ? (mc === 'mage' ? 'skill_mage' : (mc === 'seiren' ? 'skill_seiren' : (mc === 'saint' ? 'skill_saint' : 'skill'))) : 'hit')); }", 1, 'seiren-slash-sfx')

# 11-7) 'teal' ×3 → 적절한 효과음
rep("  if (u) spawnFloater(u.x, MODELS[u.kind].nativeH * uBase(u) * 0.8, u.z, '가속 +33%', 'heal');\n  sfxPlay('teal');",
    "  if (u) spawnFloater(u.x, MODELS[u.kind].nativeH * uBase(u) * 0.8, u.z, '가속 +33%', 'heal');\n  sfxPlay('potion');   // v5.6.24: 'teal' 무음 버그 수정 (초록 물약)", 1, 'teal-potion')
rep("  try { spawnRing(tx, tz, 0xffe08a, 0.22, 1.3, 0.42, 0.04, 0.9); spawnPillar(tx, tz, 1, 0xffe08a, 0.5, 0.3); spawnBurst(tx, 0.5, tz, 0xffe27a, 12, 0.9, 0.08, 0.5, 0.8); } catch (e) {}\n  try { sfxPlay('teal'); } catch (e) {}\n  toast('순간이동 주문서 1장 사용",
    "  try { spawnRing(tx, tz, 0xffe08a, 0.22, 1.3, 0.42, 0.04, 0.9); spawnPillar(tx, tz, 1, 0xffe08a, 0.5, 0.3); spawnBurst(tx, 0.5, tz, 0xffe27a, 12, 0.9, 0.08, 0.5, 0.8); } catch (e) {}\n  try { sfxPlay('teleport'); } catch (e) {}   // v5.6.24: 'teal' 무음 버그 수정 (순간이동 주문서)\n  toast('순간이동 주문서 1장 사용", 1, 'teal-tele1')
rep("  try { spawnRing(tx, tz, 0xffe08a, 0.22, 1.3, 0.42, 0.04, 0.9); spawnPillar(tx, tz, 1, 0xffe08a, 0.5, 0.3); spawnBurst(tx, 0.5, tz, 0xffe27a, 12, 0.9, 0.08, 0.5, 0.8); } catch (e) {}\n  try { sfxPlay('teal'); } catch (e) {}\n  state._teleWarping = true;\n  state.lastTeleport =",
    "  try { spawnRing(tx, tz, 0xffe08a, 0.22, 1.3, 0.42, 0.04, 0.9); spawnPillar(tx, tz, 1, 0xffe08a, 0.5, 0.3); spawnBurst(tx, 0.5, tz, 0xffe27a, 12, 0.9, 0.08, 0.5, 0.8); } catch (e) {}\n  try { sfxPlay('teleport'); } catch (e) {}   // v5.6.24: 'teal' 무음 버그 수정 (즉시 순간이동)\n  state._teleWarping = true;\n  state.lastTeleport =", 1, 'teal-tele2')

# ════════════ 12. v5624 검증 API ════════════
rep("  A.v5621PortalGo = (u, v) => { if (!karinaUnit) return null; const w = A.v5621PortalWorld(u, v);",
    """  /* ═══ v5.6.24 검증 API — 몬스터 10종 전용 3D(늑대인간·다크엘프 궁수 + 거미 4·개미 4) · SFX 6종 · 'teal' 버그 수정 ═══ */
  A.v5624 = () => {
    const newKeys = ['werewolf', 'dark_elf_archer', 'venom_spiderling', 'silverweb_spinner', 'cocoon_stalker', 'abyssal_broodmother_boss', 'amber_worker_ant', 'soldier_ant', 'glow_larva', 'amber_queen_ant_boss'];
    const silver = CONT.maps.silver_citadel || {}; const zById = {}; (silver.zones || []).forEach(z => { zById[z.id] = z; });
    return {
      version: 'v5.6.24', title: document.title, map: state.map, errors: (window.__errors || []).length,
      badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
      newModels: newKeys.map(k => { const M = MODELS[k]; const RT = RIG_TEMPLATES[k]; const tpl = templates[k];
        return { key: k, label: M ? M.label : null, cm: M ? M.cm : null, base: M ? M.base : null, nativeH: M ? M.nativeH : null, halfW: M ? M.halfW : null, bytes: M ? M.bytes : null, tris: M ? M.tris : null, rigged: M ? M.rigged : null, url: M ? M.url : null,
          inModelKeys: MODEL_KEYS.indexOf(k) >= 0, inRiggedKeys: RIGGED_KEYS.indexOf(k) >= 0, loaded: !!state.loaded[k],
          rigJoints: RT ? Object.keys(RT.info.bones).length : 0, rigTotalBones: RT ? RT.info.totalBones : 0,
          staticTemplate: !!tpl, tangent: !!(tpl && tpl.geometry && tpl.geometry.attributes && tpl.geometry.attributes.tangent),
          motion: MOTION_CLASS[k] || null }; }),
      enemyDefs: newKeys.map(k => { const E = ENEMY_DEFS[k]; const M = E ? MODELS[E.model || k] : null; const mk = E ? (E.model || k) : null; const RT = mk ? RIG_TEMPLATES[mk] : null;
        return { key: k, name: E ? E.name : null, model: mk, scale: E ? E.scale : null, grade: E ? (E.grade || null) : null, tint: E ? E.tint : null, base: M ? M.base : null, totalBase: (M && E) ? +(M.base * (E.scale || 1)).toFixed(3) : null,
          loaded: !!(mk && state.loaded[mk]), rigJoints: RT ? Object.keys(RT.info.bones).length : 0, rigTotalBones: RT ? RT.info.totalBones : 0, motion: MOTION_CLASS[mk] || MOTION_CLASS[k] || null, lv: E ? E.lv : null, hp: E ? E.hp : null, atk: E ? E.atk : null, boss: E ? !!E.boss : null,
          weaponKind: jobWeaponOf(k) || jobWeaponOf(mk) || null }; }),
      mapModels: Object.fromEntries(Object.keys(MAP_DEFS).map(k => [k, (MAP_DEFS[k].models || []).slice()])),
      zonePools: { w_spider: zById.w_spider ? Object.assign({}, zById.w_spider.pool) : null, s_southroad: zById.s_southroad ? Object.assign({}, zById.s_southroad.pool) : null },
      spawnedWeapons: enemies.filter(e => !e.dying).slice(0, 16).map(e => { const ws = (e.rig && (e.rig.weapons || (e.rig.root && e.rig.root.userData && e.rig.root.userData._jobWeapons))) || []; return { variant: e.variant, kind: e.kind, base: +e.base.toFixed(3), weapons: ws.map(w => ({ asset: w.asset || null, bone: w.bone || null, ready: !!w.ready, kind: w.kind || null })) }; }),
      sfx: { soundOn: !!state.soundOn, audioUnlocked: !!state.audioUnlocked, ctxState: sfx.ctx ? sfx.ctx.state : null,
        packLoaded: Object.keys(SFX_PACK.buf), packLoadedCount: Object.keys(SFX_PACK.buf).length, packFailed: Object.assign({}, SFX_PACK.failed), packPlays: Object.assign({}, SFX_PACK.plays), packLastAt: Object.assign({}, SFX_PACK.lastAt),
        loopKey: SFX_PACK.loopKey, loopActive: !!(SFX_PACK.loopSrc), loopGain: SFX_PACK.loopGain ? +SFX_PACK.loopGain.gain.value.toFixed(3) : null, loopSrcLoop: !!(SFX_PACK.loopSrc && SFX_PACK.loopSrc.loop),
        contBossMap: Object.assign({}, SFX_CONT_BOSS), gains: Object.assign({}, SFX_PACK.gain),
        played: Object.assign({}, sfx.played), sfxCount: sfx.count, last: sfx.last, lastAt: sfx.lastAt }
    };
  };
  A.v5621PortalGo = (u, v) => { if (!karinaUnit) return null; const w = A.v5621PortalWorld(u, v);""", 1, 'v5624-api')

io.open(P, 'w', encoding='utf-8').write(s)
print('PATCH OK  %d -> %d bytes (+%d)' % (orig_len, len(s), len(s) - orig_len))
for l, n in log: print('  %-24s x%d' % (l, n))
