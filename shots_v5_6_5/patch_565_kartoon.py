#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.5 — 신규 카르툰(195cm 영웅 + ①-보스룸 진 보스 ×1.35) 이중 실장 + 조우 이스터에그
   + ①-보스룸 호위 하수인 오크 2~3마리 (#60272) + v5.6.5 API/디버그 헬퍼."""
import re, os

ROOT = '/workspace/work/jiu-3d-test-ghpages'
IDX = os.path.join(ROOT, 'index.html')

class P:
    def __init__(self, path):
        self.path = path; self.s = open(path, encoding='utf-8').read(); self.log = []
    def rep(self, old, new, count=1, label=''):
        c = self.s.count(old)
        assert c == count, f'{label or old[:60]!r} expected {count} got {c}'
        self.s = self.s.replace(old, new); self.log.append((label or old[:36], count))
    def save(self): open(self.path, 'w', encoding='utf-8').write(self.s)

p = P(IDX)

# ── 1) 버전 라벨
p.rep("<title>《JIU ONLINE》 3D · v5.6.4 · 태초의 섬</title>", "<title>《JIU ONLINE》 3D · v5.6.5 · 태초의 섬</title>", 1, 'title')
p.rep('<span class="hud-badge">3D · v5.6.4</span>', '<span class="hud-badge">3D · v5.6.5</span>', 1, 'badge')
p.rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.4</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.5</div>', 1, 'kicker')

# ── 2) 갤러리 칩
p.rep('aria-label="캐릭터 갤러리 31종 선택"', 'aria-label="캐릭터 갤러리 44종 선택"', 1, 'gallery aria')
p.rep('        <button type="button" class="chip" data-char="morgana">모르가나</button>\n',
      '        <button type="button" class="chip" data-char="morgana">모르가나</button>\n        <button type="button" class="chip" data-char="kartoon">카르툰</button>\n', 1, 'gallery chip kartoon')

# ── 3) MODELS
p.rep("  morgana:         { key: 'morgana',         label: '모르가나',     short: '모르가나',   sex: 'f', grade: 'epic',    cm: 172, base: 1.0750, nativeH: 0.980, halfW: 0.239, rigged: true, eager: false, url: 'assets/morgana_h35_opt.glb',       bytes: 1030160, tris: 19208 },\n",
      "  morgana:         { key: 'morgana',         label: '모르가나',     short: '모르가나',   sex: 'f', grade: 'epic',    cm: 172, base: 1.0750, nativeH: 0.980, halfW: 0.239, rigged: true, eager: false, url: 'assets/morgana_h35_opt.glb',       bytes: 1030160, tris: 19208 },\n"
      "  /* v5.6.5 — 신규 영웅 «카르툰» (195cm · 1.21875× · 65본 리깅 · RightHand 대검) + ①-보스룸 진 보스(×1.35 ≈ 270cm대) 이중 등록 */\n"
      "  kartoon:         { key: 'kartoon',         label: '카르툰',       short: '카르툰',     sex: 'm', grade: 'epic',    cm: 195, base: 1.21875, nativeH: 0.981, halfW: 0.315, rigged: true, eager: false, url: 'assets/kartoon_h35_opt.glb',     bytes: 1268456, tris: 19358 },\n", 1, 'MODELS kartoon')

p.rep("  'lycan', 'bugbear', 'ogre', 'dark_elf', 'king_bugbear', 'morgana',\n  'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'];",
      "  'lycan', 'bugbear', 'ogre', 'dark_elf', 'king_bugbear', 'morgana', 'kartoon',\n  'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'];", 1, 'MODEL_KEYS')
p.rep("const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana'];",
      "const NAMED_MODEL_KEYS = ['yurina', 'bea', 'yurian', 'jade', 'bella', 'elin', 'kaien', 'garent', 'morgana', 'kartoon'];", 1, 'NAMED_MODEL_KEYS')
p.rep("'king_bugbear', 'morgana', 'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'];   // v5.6.4: 신규 창병 3종 + 쌍단검 3종 리깅 추가",
      "'king_bugbear', 'morgana', 'kartoon', 'lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'];   // v5.6.4: 신규 창병 3종 + 쌍단검 3종 리깅 추가 · v5.6.5: 카르툰(영웅·보스 공용)", 1, 'RIGGED_KEYS')

p.rep("yurina: 1.74, bea: 1.43, yurian: 1.66, jade: 1.25, bella: 1.63, elin: 1.50, kaien: 1.47, garent: 1.58, morgana: 1.70,\n  lancer_common_m: 1.56,",
      "yurina: 1.74, bea: 1.43, yurian: 1.66, jade: 1.25, bella: 1.63, elin: 1.50, kaien: 1.47, garent: 1.58, morgana: 1.70, kartoon: 1.60,\n  lancer_common_m: 1.56,", 1, 'BASE_DELAY')
p.rep("yurina: 2.00, bea: 0.72, yurian: 2.15, jade: 0.56, bella: 2.00, elin: 2.12, kaien: 1.05, garent: 0.76, morgana: 0.76,\n  lancer_common_m: 0.95,",
      "yurina: 2.00, bea: 0.72, yurian: 2.15, jade: 0.56, bella: 2.00, elin: 2.12, kaien: 1.05, garent: 0.76, morgana: 0.76, kartoon: 0.76,\n  lancer_common_m: 0.95,", 1, 'ATTACK_RANGE')
p.rep("yurina: '청명의 별빛', bea: '강철의 맹세', yurian: '바람의 관통', jade: '심연의 쌍격', bella: '홍염 폭발', elin: '달빛 화살', kaien: '폭풍의 창', garent: '붉은 맹세', morgana: '잔월의 심판',\n  lancer_common_m:",
      "yurina: '청명의 별빛', bea: '강철의 맹세', yurian: '바람의 관통', jade: '심연의 쌍격', bella: '홍염 폭발', elin: '달빛 화살', kaien: '폭풍의 창', garent: '붉은 맹세', morgana: '잔월의 심판', kartoon: '왕좌의 일격',\n  lancer_common_m:", 1, 'SKILL_NAME')
p.rep("    { key: 'morgana', name: '모르가나', sex: 'f', cm: 172, race: '인간', title: '잔월의 심판관', job: '기사' },   // v5.6.3: 소환 풀 영웅 + 5-1 중간보스 이중 등록 (172cm · 65본 · 대검)\n",
      "    { key: 'morgana', name: '모르가나', sex: 'f', cm: 172, race: '인간', title: '잔월의 심판관', job: '기사' },   // v5.6.3: 소환 풀 영웅 + 5-1 중간보스 이중 등록 (172cm · 65본 · 대검)\n"
      "    { key: 'kartoon', name: '카르툰', sex: 'm', cm: 195, race: '오크', title: '태초의 거석 제왕', job: '기사' },   // v5.6.5: 소환 풀 영웅 + ①-보스룸 진 보스 이중 등록 (195cm · 1.21875× · 65본 · RightHand 대검)\n", 1, 'NAMED_DEFS epic')

# ── 4) MOTION_CLASS · motionKindOf
p.rep("orc: 'soldier', kartoon: 'soldier', venom_ghoul: 'beast',", "orc: 'soldier', kartoon: 'melee', kartoon_boss: 'boss', venom_ghoul: 'beast',", 1, 'MOTION_CLASS kartoon')
p.rep("function motionKindOf(u) {\n  if (!u) return 'karina';\n  if (u.variant && MOTION_CLASS[u.variant]) return u.variant;   // 몬스터 변종(예: skeleton_lancer → lancer)",
      "function motionKindOf(u) {\n  if (!u) return 'karina';\n  if (u.isEnemy && u.variant === 'kartoon') return 'kartoon_boss';   // v5.6.5: 영웅 카르툰은 melee · 진 보스 카르툰은 boss 계열 포즈\n  if (u.variant && MOTION_CLASS[u.variant]) return u.variant;   // 몬스터 변종(예: skeleton_lancer → lancer)", 1, 'motionKindOf')

# ── 5) 스킬 아이콘 · 소환 확률 안내 문구
p.rep("yurina: 'fireball', bea: 'ironWall', yurian: 'strike', jade: 'strike', bella: 'meteor', elin: 'strike', kaien: 'strike', serena: 'blessing', rowen: 'blessing', garent: 'shieldBash',\n  lancer_common_m: 'strike',",
      "yurina: 'fireball', bea: 'ironWall', yurian: 'strike', jade: 'strike', bella: 'meteor', elin: 'strike', kaien: 'strike', serena: 'blessing', rowen: 'blessing', garent: 'shieldBash', kartoon: 'shieldBash',\n  lancer_common_m: 'strike',", 1, 'MS_SKILL_ICON kartoon')
p.rep("유리나·베아·유리안·제이드</b> (4인 고정)", "유리나·베아·유리안·제이드·가렌트·모르가나·카르툰</b> (7인 고정)", 1, 'summon odds text')

# ── 6) ENEMY_DEFS.kartoon — 신규 전용 GLB + ×1.35
old_k = re.search(r"  kartoon: \{ name: '카르툰', model: 'orc',[^\n]*\n", p.s)
assert old_k, 'ENEMY_DEFS.kartoon not found'
new_k = ("  kartoon: { name: '카르툰', model: 'kartoon', race: 'orc', lv: 20, levelRule: 'boss_level', hp: 4968, atk: 21, exp: 720, lumen: 420, speed: 0.62, cd: 2.25, aggro: 10.5, range: 1.1, scale: 1.35, boss: true, roomBoss: true, passive: false, dot: '#ff5a4d', dotR: 11.5, tint: [1.0, 0.95, 0.92], emissive: 0x2a0804, emInt: 0.10, normalScale: 1.55, rim: { top: 0xff6a3c, bottom: 0x3a0a06, strength: 0.44, power: 2.1 }, aura: 0xff5a3a, aura2: 0xffb347, bossHalo: false, drops: MONSTER_DROPS.kartoon },   /* v5.6.5: 신규 카르툰 전용 65본 GLB (195cm × 1.35 ≈ 270cm대) · 붉은 보스 림/아우라 · RightHand 대검 · 원본 Tripo 색 보존 */\n")
p.s = p.s[:old_k.start()] + new_k + p.s[old_k.end():]
p.log.append(('ENEMY_DEFS.kartoon new model', 1))

# ── 7) BOSS_ROOM escorts · MAP_DEFS.boss_island models
p.rep("const BOSS_ROOM = { map: 'boss_island', idx: '①-보스룸', name: '태초의 거석 제단', short: '거석 제단', boss: 'kartoon', respawn: 300, toast: '카르툰이 붉은 눈을 번뜩였다!' };",
      "const BOSS_ROOM = { map: 'boss_island', idx: '①-보스룸', name: '태초의 거석 제단', short: '거석 제단', boss: 'kartoon', respawn: 300, toast: '카르툰이 붉은 눈을 번뜩였다!', escorts: { kind: 'orc', min: 2, max: 3, scaleMin: 0.95, scaleMax: 1.05 } };   // v5.6.5 (#60272): 보스 등장 시 호위 오크 2~3마리 동반", 1, 'BOSS_ROOM escorts')
p.rep("    tiles: ['assets/boss_room_01_talking_island.webp'],\n    models: [],\n    mmFilter: 'sepia(0.22) saturate(0.86) brightness(0.90) contrast(1.06)',",
      "    tiles: ['assets/boss_room_01_talking_island.webp'],\n    models: ['kartoon', 'orc'],   // v5.6.5: 진 보스 카르툰 전용 GLB + 호위 오크 사전 로드\n    mmFilter: 'sepia(0.22) saturate(0.86) brightness(0.90) contrast(1.06)',", 1, 'MAP_DEFS boss_island models')
p.rep("  boss_island: { tiles: false, models: true, promise: null },", "  boss_island: { tiles: false, models: false, promise: null },   // v5.6.5: 입장 시 카르툰·호위 오크 로드", 1, 'mapAssetState boss_island')

# ── 8) spawnEnemy — scaleMul 옵션 + 카르툰 조우 이스터에그
p.rep("  const base = MODELS[modelKey].base * (E.scale || 1);", "  const base = MODELS[modelKey].base * (E.scale || 1) * (opts.scaleMul || 1);   // v5.6.5: 호위 오크 개체 스케일 변주", 1, 'spawnEnemy scaleMul')
p.rep("  if (kind === 'morgana_boss') { try { triggerMorganaEgg(e); } catch (err) {} }   // v5.6.3: 영웅 모르가나 ↔ 보스 모르가나 조우 이스터에그\n  return e;\n}",
      "  if (kind === 'morgana_boss') { try { triggerMorganaEgg(e); } catch (err) {} }   // v5.6.3: 영웅 모르가나 ↔ 보스 모르가나 조우 이스터에그\n  if (kind === 'kartoon') { try { triggerKartoonEgg(e); } catch (err) {} }   // v5.6.5: 영웅 카르툰 ↔ 보스 카르툰 조우 이스터에그\n  return e;\n}\n"
      "/* v5.6.5 (#60272) — ①-보스룸 진 보스 호위 하수인: 보스 등장 시 기존 65본 리깅 오크 2~3마리 (0.95~1.05× · 보스 Lv.20 보다 낮은 Lv.16) */\n"
      "function spawnBossEscorts(BR) {\n"
      "  const esp = BR && BR.escorts; if (!esp || !state.ready) return [];\n"
      "  const lo = esp.min != null ? esp.min : 2, hi = esp.max != null ? esp.max : 3;\n"
      "  const n = lo + Math.floor(Math.random() * (hi - lo + 1));\n"
      "  const out = [];\n"
      "  for (let i = 0; i < n; i++) {\n"
      "    const side = (i % 2 === 0) ? -1 : 1;\n"
      "    const off = 1.55 + Math.floor(i / 2) * 1.05;\n"
      "    const z = -5.10 + (i >= 2 ? 0.85 : 0);\n"
      "    const sMin = esp.scaleMin != null ? esp.scaleMin : 0.95, sMax = esp.scaleMax != null ? esp.scaleMax : 1.05;\n"
      "    const e = spawnEnemy(esp.kind, { x: side * off, z: z, scaleMul: sMin + Math.random() * (sMax - sMin) });\n"
      "    if (e) { e.escort = true; e.escortOf = BR.boss; out.push(e); }\n"
      "  }\n"
      "  return out;\n"
      "}\n", 1, 'spawnEnemy egg + spawnBossEscorts')

# ── 9) 보스룸 스폰 블록 — 호위 동반
p.rep("      const b = spawnEnemy(BR.boss, { x: 0, z: -5.2 });\n      if (b) { toast(state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.toast : (BR.toast || '카르툰이 깨어났다!'), 'gold'); try { if (save.bossCdUntil) { save.bossCdUntil[state.map] = 0; saveNow(); } } catch (e) {} }",
      "      const b = spawnEnemy(BR.boss, { x: 0, z: -5.2 });\n      if (b) { toast(state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.toast : (BR.toast || '카르툰이 깨어났다!'), 'gold'); try { if (save.bossCdUntil) { save.bossCdUntil[state.map] = 0; saveNow(); } } catch (e) {} try { if (BR.escorts) spawnBossEscorts(BR); } catch (err) {} }", 1, 'boss room spawn escorts')

# ── 10) triggerKartoonEgg (triggerMorganaEgg 뒤에 삽입)
egg = r'''
/* v5.6.5: 영웅 카르툰 ↔ ①-보스룸 보스 카르툰 조우 — '오크의 왕좌' 호적수 관계 + 특수 이스터에그 대사 */
function triggerKartoonEgg(enemy) {
  if (!save || !enemy) return null;
  const hero = (save.owned || []).find(c => c && c.key === 'kartoon');
  if (!hero) return null;
  let reg = null;
  try { reg = (typeof RELG !== 'undefined' && RELG) ? RELG.registerRelation(save, hero.id, 'boss_kartoon', '호적수', { now: Date.now() }) : null; } catch (e) {}
  try { relSyncFromPick(save); } catch (e) {}
  const lines = [{ who: hero.name, text: '오크의 왕좌는 하나뿐이다!' }, { who: '태초의 거석 제단 · 카르툰', text: '네놈이 내 자리를 탐하느냐!' }];
  const nowP = performance.now();
  try {
    const hu = partyUnits.find(u => u.comp && u.comp.id === hero.id);
    if (hu) hu._bubble = { text: lines[0].text, pers: traitPersona(hero), key: 'kartoon-egg', until: nowP + 4400, who: lines[0].who };
    enemy._bubble = { text: lines[1].text, until: nowP + 6600, who: lines[1].who };
    if (!state.bubbleLog) state.bubbleLog = [];
    state.bubbleLog.push({ who: lines[0].who, pers: hu ? traitPersona(hero) : 'free', key: 'kartoon-egg', text: lines[0].text, at: Date.now() });
    state.bubbleLog.push({ who: lines[1].who, pers: 'aggressive', key: 'kartoon-egg', text: lines[1].text, at: Date.now() });
    state.lastBubble = state.bubbleLog[state.bubbleLog.length - 1];
  } catch (e) {}
  try { toast('오크의 왕좌는 하나뿐이다 — ' + hero.name + ' 「' + lines[0].text + '」 ↔ 「' + lines[1].text + '」 (호적수 관계 · 명중 +1)', 'gold'); } catch (e) {}
  try { const P = pickModule(); if (P && P.pushStory) P.pushStory(save, 'rel', '오크의 왕좌는 하나뿐이다 — ' + hero.name + ' ↔ 태초의 거석 제단 카르툰 · 「' + lines[0].text + '」 ↔ 「' + lines[1].text + '」', [{ name: hero.name, rarity: hero.grade }, { name: '카르툰', rarity: 'rare' }], { now: Date.now() }); } catch (e) {}
  try { recalcComp(hero); saveNow(); } catch (e) {}
  state.kartoonEgg = { at: Date.now(), heroId: hero.id, heroName: hero.name, relation: reg ? { entryKey: reg.entryKey || null, ok: reg.ok !== false } : null, lines: lines.map(l => l.who + ': ' + l.text), seen: (state.kartoonEgg ? ((state.kartoonEgg.seen || 0) + 1) : 1) };
  return state.kartoonEgg;
}
'''
p.rep("\n/* ── 9. v5.6 이벤트 바인딩 (DOMContentLoaded 전에 스크립트가 실행되므로 요소 존재 보장) ── */", egg + "\n/* ── 9. v5.6 이벤트 바인딩 (DOMContentLoaded 전에 스크립트가 실행되므로 요소 존재 보장) ── */", 1, 'insert triggerKartoonEgg')

# ── 11) v5.6.5 API · 디버그 헬퍼 (A.v564 정의 바로 뒤에)
api = r'''
  /* ═══ v5.6.5 검증 API — 리니지1 스케일 압축 · 카르툰 영웅/보스 · 보스룸 호위 · 소환 신전 Idle/무기/룬 ═══ */
  A.debugUnlockKartoon = () => {
    try {
      let c = (save.owned || []).find(x => x.key === 'kartoon');
      let created = false;
      if (!c) { c = buildCompanion({ grade: 'epic', key: 'kartoon' }); c._placed = false; save.owned.push(c); recalcComp(c); saveNow(); created = true; }
      return { created, id: c.id, name: c.name, key: c.key, grade: c.grade, cm: c.cm, base: c.base, lv: c.lv, hp: c.hpMax, atk: c.atk, mp: c.mpMax, def: c.def, trait: c.trait, title: c.title, job: c.job, ownedN: save.owned.length };
    } catch (e) { return { error: String(e && e.message || e) }; }
  };
  A.debugKartoonEgg = (x, z) => { try { const e = spawnEnemy('kartoon', { x: x != null ? x : (karinaUnit ? karinaUnit.x : 0), z: z != null ? z : -5.2 }); return e ? { id: e.id, variant: e.variant, kind: e.kind, scale: +e.base.toFixed(4), egg: state.kartoonEgg || null } : null; } catch (err) { return { error: String(err && err.message || err) }; } };
  A.kartoonV565 = () => {
    const E = ENEMY_DEFS.kartoon, M = MODELS.kartoon;
    const bossE = enemies.find(x => x && !x.dying && (x.variant === 'kartoon' || x.defKey === 'kartoon'));
    const escorts = enemies.filter(x => x && !x.dying && x.escort).map(x => ({ id: x.id, kind: x.kind, lv: x.enemyLvl, hpMax: Math.round(x.hpMax), atk: x.atk, scale: +x.base.toFixed(4), x: +x.x.toFixed(2), z: +x.z.toFixed(2), escortOf: x.escortOf || null, hasRig: !!(x.rig && x.rig.info), rigJoints: x.rig && x.rig.info ? Object.keys(x.rig.info.bones).length : 0 }));
    return {
      model: M ? { key: M.key, cm: M.cm, base: M.base, nativeH: M.nativeH, grade: M.grade, url: M.url, bytes: M.bytes, tris: M.tris, rigged: M.rigged, inModelKeys: MODEL_KEYS.indexOf('kartoon') >= 0, inRiggedKeys: RIGGED_KEYS.indexOf('kartoon') >= 0, inNamedKeys: NAMED_MODEL_KEYS.indexOf('kartoon') >= 0 } : null,
      named: NAMED_BY_KEY.kartoon || null, motion: MOTION_CLASS.kartoon || null, bossMotion: MOTION_CLASS.kartoon_boss || null,
      weapon: jobWeaponOf('kartoon'), range: ATTACK_RANGE.kartoon || null, delay: BASE_DELAY.kartoon || null, skill: SKILL_NAME.kartoon || null, icon: MS_SKILL_ICON.kartoon || null,
      inEpicPool: (NAMED_DEFS.epic || []).some(d => d.key === 'kartoon'), epicPool: (NAMED_DEFS.epic || []).map(d => d.key),
      galleryChip: !!document.querySelector('#galleryChips .chip[data-char="kartoon"]'), chipN: document.querySelectorAll('#galleryChips .chip').length,
      portraitUrl: 'assets/portraits/kartoon.webp', hdEligible: (typeof hdEligible === 'function') ? hdEligible('kartoon') : null,
      enemyDef: { model: E.model, scale: E.scale, lv: E.lv, hp: E.hp, atk: E.atk, boss: !!E.boss, roomBoss: !!E.roomBoss, rim: E.rim ? E.rim.top : null, aura: E.aura, aura2: E.aura2, grade: E.grade || null, drops: !!E.drops, escorts: BOSS_ROOM.escorts || null },
      bossRoom: { boss: BOSS_ROOM.boss, models: (MAP_DEFS.boss_island.models || []).slice(), mapModelsFlag: mapAssetState.boss_island.models },
      bossSpawn: bossE ? { id: bossE.id, kind: bossE.kind, base: +bossE.base.toFixed(4), hpMax: Math.round(bossE.hpMax), atk: bossE.atk, lv: bossE.enemyLvl, rigJoints: bossE.rig && bossE.rig.info ? Object.keys(bossE.rig.info.bones).length : 0, weapons: bossE.rig && bossE.rig.weapons ? bossE.rig.weapons.map(w => w.kind + ':' + w.bone) : [], effectiveCm: Math.round(bossE.base * 0.981 * 160) } : null,
      escorts, escortN: escorts.length,
      egg: state.kartoonEgg || null, bubbleLogTail: (state.bubbleLog || []).slice(-4),
      heroOwned: (save.owned || []).filter(c => c.key === 'kartoon').length
    };
  };
  A.v565 = () => ({
    version: 'v5.6.5', title: document.title, badge: (document.querySelector('.hud-chip .hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
    vw: innerWidth, vh: innerHeight, map: state.map, view: state.view,
    errN: (window.__errors || []).length, errs: (window.__errors || []).slice(-8),
    saveKeys: (() => { try { return Object.keys(localStorage); } catch (e) { return []; } })(),
    emojiBody: ((document.body.innerText || '').match(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}]/gu) || []).length,
    statScale: save ? save.statScale : null,
    grades: Object.fromEntries(GRADE_KEYS.map(k => [k, { hp: GRADES[k].hp, atk: GRADES[k].atk, mp: GRADES[k].mp, def: GRADES[k].def, crit: GRADES[k].crit, aspd: GRADES[k].aspd }])),
    potions: Object.fromEntries(POTION_KEYS.map(k => [k, { pct: POTION_DEFS[k].pct, min: POTION_DEFS[k].min }])),
    optPools: JSON.parse(JSON.stringify(OPT_POOLS)),
    skillCost: (compById('karina') || {}).skillCost,
    kartoon: A.kartoonV565 ? A.kartoonV565() : null
  });
'''
p.rep("  /* v5.6.4 — 스티어링 버그픽스 검증 API (미니 상태창 · 보스룸 토스트 · 카르툰 · 보스룸 로스터 격리) */",
      api + "  /* v5.6.4 — 스티어링 버그픽스 검증 API (미니 상태창 · 보스룸 토스트 · 카르툰 · 보스룸 로스터 격리) */", 1, 'insert v565 API')

p.save()
print('kartoon patch OK:', p.log)
