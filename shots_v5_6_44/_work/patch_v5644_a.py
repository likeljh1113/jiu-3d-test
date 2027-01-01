#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.44 패치 A — 버전·마스크(it+동쪽 고딕 석교)·아이콘 3건·스탯 2×2·루멘 ×1.5·보너스 스킬·평타 4종 플립북·V5631 풀 마법 통일·v5628RibbonMat 폐기."""
import io, os, json

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:120]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ── 1) 버전 ────────────────────────────────────────────────────────────────
rep('title', '《JIU ONLINE》 3D · v5.6.43 · 태초의 섬</title>', '《JIU ONLINE》 3D · v5.6.44 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.43</span>', '<span class="hud-badge">3D · v5.6.44</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.43</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.44</div>')
rep('doctitle', "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.43 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.43 · ' + label)",
    "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.44 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.44 · ' + label)")
n_v = s.count('?v=5643'); s = s.replace('?v=5643', '?v=5644'); LOG.append(f'?v=5643->5644 x{n_v}')

# ── 2) MASK island ver 5644 + 도로 비용 그리드 스크립트 ─────────────────────
rep('mask.island', "island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5643', w: 4224, h: 2376 },",
    "island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5644', w: 4224, h: 2376 },   /* v5.6.44 #85506/#85515: 동쪽 고딕 석조 대교 리터칭 + 마스크 ROI 패치 */")
rep('cost.script', '<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5644"></script>',
    '<script src="assets/jiu3d_lumen_dungeon_v5632.js?v=5644"></script>\n<script src="assets/island_road_cost_v5644.js?v=5644"></script>')

# ── 3) 상점 아이콘 결함 3건 (2965 · icon_audit_report.md) ────────────────────
rep('scroll.icon', """function v5629ScrollIconHtml(it) {
  /* v5.6.32 #76093: 📜 망각의 주문서 전용 풀컬러 아이콘 */
  if (it.key === 'oblivion') return '<img src="assets/icons/scroll_oblivion_512.webp?v=5632" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  if (it.key === 'tele') return '<img src="assets/icons/scroll_teleport_256.webp?v=5629" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  if (it.key === 'return' || it.key === 'jewel') return '<img src="assets/icons/scroll_return_256.webp?v=5629" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  return atlasIcon(it.icon);
}""", """function v5629ScrollIconHtml(it) {
  /* v5.6.32 #76093: 📜 망각의 주문서 전용 풀컬러 아이콘 */
  if (it.key === 'oblivion') return '<img src="assets/icons/scroll_oblivion_512.webp?v=5632" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  if (it.key === 'tele') return '<img src="assets/icons/scroll_teleport_256.webp?v=5629" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  /* v5.6.44 #84927 (2965): ① 세공석 빈 칸 수리 ② 장신구 마법 주문서 = 전용 아이콘(귀환 그림 재사용 제거) */
  if (it.key === 'stone') return stoneIcon();
  if (it.key === 'jewel') return '<img src="assets/icons/scroll_jewel_256.webp?v=5644" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  if (it.key === 'return') return '<img src="assets/icons/scroll_return_256.webp?v=5629" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';
  return atlasIcon(it.icon);
}""")

rep('old.shop.tp', """      else if (s.kind === 'tp') ic = scrollIcon('weapon');""",
    """      else if (s.kind === 'tp') ic = '<img src="assets/icons/scroll_teleport_256.webp?v=5629" alt="" draggable="false" style="width:100%;height:100%;object-fit:contain">';   /* v5.6.44 #84927 (2965): 옛 상점 순간이동 주문서 — 무기 주문서 그림 재사용 제거 */""")

# ── 4) 스탯 카드 2×2 정렬 (2965) ────────────────────────────────────────────
old_sum = """'<div class="gw-cp gw-sum4" style="border:0;margin:2px 0 0;padding:5px 0 0;border-top:1px solid rgba(200,155,60,.3)"><span>ATK ' + c.atk + ' · DEF ' + c.def + '</span><span><img class="gw-hitico" src="assets/icons/stat_hit_512.webp?v=5632" alt="" draggable="false">HIT ' + Math.round(c.hit || 0) + ' · HP ' + c.hpMax + '</span></div>';   /* v5.6.32 #76522·#76531: ATK · DEF · HIT · HP */"""
new_sum = """'<div class="gw-cp gw-sum4 gw-sum4x2" style="border:0;margin:2px 0 0;padding:5px 0 0;border-top:1px solid rgba(200,155,60,.3)"><span>ATK ' + c.atk + '</span><span>DEF ' + c.def + '</span><span><img class="gw-hitico" src="assets/icons/stat_hit_512.webp?v=5632" alt="" draggable="false">HIT ' + Math.round(c.hit || 0) + '</span><span>HP ' + c.hpMax + '</span></div>';   /* v5.6.44 #76522·#76531·2965: ATK/DEF/HIT/HP 2×2 정렬 */"""
n_sum = s.count(old_sum)
if n_sum != 2: raise SystemExit(f'sum4 expected 2 got {n_sum}')
s = s.replace(old_sum, new_sum); LOG.append('stat.2x2 x2')

rep('stat.css', '.gw-cp{display:flex;align-items:center;justify-content:space-between;padding-bottom:6px;margin-bottom:2px;border-bottom:1px solid rgba(200,155,60,.3);font-size:10px;font-weight:900;color:#aab6bd}',
    '.gw-cp{display:flex;align-items:center;justify-content:space-between;padding-bottom:6px;margin-bottom:2px;border-bottom:1px solid rgba(200,155,60,.3);font-size:10px;font-weight:900;color:#aab6bd}\n/* v5.6.44 2965: 스탯 카드 하단 ATK·DEF·HIT·HP 2×2 깔끔 정렬 (줄바꿈 깨짐 제거) */\n#gearWheel .gw-cp.gw-sum4.gw-sum4x2{display:grid;grid-template-columns:1fr 1fr;gap:3px 6px;align-items:center;justify-items:start;justify-content:stretch;width:100%;box-sizing:border-box;padding-right:2px;line-height:1.25}\n#gearWheel .gw-cp.gw-sum4x2>span{white-space:nowrap;display:inline-flex;align-items:center;gap:1px;font-variant-numeric:tabular-nums}\n#gearWheel .gw-cp.gw-sum4x2>span:nth-child(even){justify-self:end}\n#gearWheel .gw-dock .gw-stats,.gw-dock .gw-stats{padding-right:2px}')

# ── 5) ① 태초의 섬 & 1.4 끝없는 대교 루멘 ×1.5 (#84838) ─────────────────────
rep('lumen.mul', """  const lumenGain = lootMul <= 0 ? 0 : Math.max(1, Math.round(baseLumen * lootMul * (killer && killer.comp ? killer.comp.lumenMul : 1) * _lm5630));
  try { state.lastLumenGain = { at: Date.now(), kind: e.variant || e.kind, lv: e.enemyLvl, baseLumen: baseLumen, lootMul: lootMul, compMul: (killer && killer.comp ? killer.comp.lumenMul : 1), mult: _lm5630, gain: lumenGain, boss: !!(E && (E.boss || E.midBoss || E.contBoss)), elite: !!(E && E.elite) }; } catch (eL) {}""",
    """  const _lm5644 = (state.map === 'island' || state.map === 'bridge') ? 1.5 : 1;   /* v5.6.44 #84838: ① 태초의 섬 · 1.4 끝없는 대교 전 몬스터 루멘 드랍 ×1.5 */
  const lumenGain = lootMul <= 0 ? 0 : Math.max(1, Math.round(baseLumen * lootMul * (killer && killer.comp ? killer.comp.lumenMul : 1) * _lm5630 * _lm5644));
  try { state.lastLumenGain = { at: Date.now(), kind: e.variant || e.kind, lv: e.enemyLvl, baseLumen: baseLumen, lootMul: lootMul, compMul: (killer && killer.comp ? killer.comp.lumenMul : 1), mult: _lm5630, mapMul: _lm5644, gain: lumenGain, boss: !!(E && (E.boss || E.midBoss || E.contBoss)), elite: !!(E && E.elite) }; } catch (eL) {}""")

# ── 6) 영웅 이상 획득 시 보너스 스킬 1개 (#84749) ───────────────────────────
rep('bonus.fn', """/* 소환 실행: 1회 / 10회 연속 · 빈 편성 슬롯 자동 배치 (v4.6: 등급별 소환권 티켓) */
function doSummon(n, tier) {""", """/* v5.6.44 #84749: 영웅(epic) 이상 획득 시 같은 직업 공용 스킬 1개 랜덤 지급·습득 — 매직 65% · 희귀 25% · 영웅 10% */
function v5644BonusSkill(comp, reason) {
  try {
    if (!comp || !save) return null;
    const rank = (GRADES[comp.grade] || {}).rank || 0;
    if (rank < 3) return null;
    const cls = v5631ClassOf(comp);
    const pool = V5631_SKILLS.filter(function (sk) { return sk.tier !== 'legend' && !sk.shadow && v5631CanUseClass(comp, sk); });
    const byTier = { uncommon: pool.filter(function (x) { return x.tier === 'uncommon'; }), rare: pool.filter(function (x) { return x.tier === 'rare'; }), epic: pool.filter(function (x) { return x.tier === 'epic'; }) };
    const roll = Math.random();
    const order = roll < 0.65 ? ['uncommon', 'rare', 'epic'] : (roll < 0.90 ? ['rare', 'uncommon', 'epic'] : ['epic', 'rare', 'uncommon']);
    let pick = null;
    for (let i = 0; i < order.length && !pick; i++) {
      const arr = byTier[order[i]].filter(function (sk) { return !v5631IsLearned(comp, sk); });
      const src = arr.length ? arr : byTier[order[i]];
      if (src.length) pick = src[Math.floor(Math.random() * src.length)];
    }
    if (!pick) return null;
    const m = v5631SkillMap(true);
    if (!m[comp.id]) m[comp.id] = {};
    m[comp.id][pick.id] = true;
    try { if (typeof skillCfgOf === 'function') skillCfgOf(comp); } catch (e1) {}
    try { if (typeof recalcComp === 'function') recalcComp(comp); } catch (e2) {}
    try { saveNow(); updateHud(); } catch (e3) {}
    const rec = { at: Date.now(), cid: comp.id, name: comp.name, grade: comp.grade, cls: cls, skillId: pick.id, skillName: pick.name, tier: pick.tier, reason: reason || 'summon' };
    state.lastBonusSkill = rec; state.v5644BonusN = (state.v5644BonusN || 0) + 1;
    try { toast(comp.name + ' — 보너스 스킬 「' + pick.name + '」 습득!', 'gold'); } catch (e4) {}
    return rec;
  } catch (e) { return null; }
}

/* 소환 실행: 1회 / 10회 연속 · 빈 편성 슬롯 자동 배치 (v4.6: 등급별 소환권 티켓) */
function doSummon(n, tier) {""")

rep('bonus.dosummon', """    comp._placed = false;
    save.owned.push(comp);
    out.push(comp);
  }
  state.lastPull = out;""", """    comp._placed = false;
    save.owned.push(comp);
    out.push(comp);
    /* v5.6.44 #84749: 영웅 이상 신규 획득 → 보너스 스킬 1개 */ try { v5644BonusSkill(comp, 'summon'); } catch (eBS) {}
  }
  state.lastPull = out;""")

rep('bonus.grant', """  comp._placed = false;
  save.owned.push(comp);
  try { recalcComp(comp); } catch (e) {}
  saveNow(); updateHud();
  return comp;
}
function v5615SetupApi(A) {""", """  comp._placed = false;
  save.owned.push(comp);
  try { recalcComp(comp); } catch (e) {}
  /* v5.6.44 #84749: 영웅 이상 스토리 영웅 획득도 보너스 스킬 1개 */ try { v5644BonusSkill(comp, 'grant'); } catch (eBS2) {}
  saveNow(); updateHud();
  return comp;
}
function v5615SetupApi(A) {""")

# ── 7) 평타 4종 4×4 손그림 플립북 등록 + 헬퍼 ───────────────────────────────
rep('ba.art', """  /* v2 월광 화살비 — 4×4 손그림 다발 화살비 커튼 (유도 미사일 위에 겹치는 보조 시트) */
  elin_rain: { url: 'assets/vfx/elin_arrow_rain_v2_sheet.webp',
    anchors: [0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88] },
};""", """  /* v2 월광 화살비 — 4×4 손그림 다발 화살비 커튼 (유도 미사일 위에 겹치는 보조 시트) */
  elin_rain: { url: 'assets/vfx/elin_arrow_rain_v2_sheet.webp',
    anchors: [0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88] },
  /* v5.6.44 #84425/#84985: 평타 4종 4×4 손그림 플립북 — 옛 프로시저럴 spawnSlashArc 선 전면 폐기 */
  ba_basic_slash:  { url: 'assets/vfx/basic_slash_sheet_4x4.webp?v=5644',  anchors: new Array(16).fill(1.0) },
  ba_basic_thrust: { url: 'assets/vfx/basic_thrust_sheet_4x4.webp?v=5644', anchors: new Array(16).fill(1.0) },
  ba_seiren_slash: { url: 'assets/vfx/seiren_slash_sheet_4x4.webp?v=5644', anchors: new Array(16).fill(1.0) },
  ba_saint_slash:  { url: 'assets/vfx/saint_slash_sheet_4x4.webp?v=5644',  anchors: new Array(16).fill(1.0) },
};""")

rep('ba.helper', """function v5630PlaceBillboard(f, anchor) {""", """/* v5.6.44 #84425/#84985 — 평타 4종 4×4 손그림 플립북 재생 (24fps · 셀 실측 wu 기준) */
function v5644BasicFlip(kind, x, z, o) {
  o = o || {};
  try {
    if (typeof v5630Flip !== 'function') return null;
    const base = { basic_slash: 1.04, basic_thrust: 1.16, seiren_slash: 1.31, saint_slash: 1.26 }[kind] || 1.04;
    const dur = { basic_slash: 0.22, basic_thrust: 0.22, seiren_slash: 0.24, saint_slash: 0.24 }[kind] || 0.22;
    const size = base * (o.scale || 1);
    const fx = v5630Flip({ sheet: 'ba_' + kind, x: x, z: z, size: size, delay: o.delay || 0, dur: o.dur || dur, gain: o.gain || 1.08, rotZ: o.rotZ || 0, anchors: o.anchors });
    if (fx) { fx.baKind = kind; state.lastBaFlip = { at: Date.now(), kind: kind, x: +x.toFixed(3), z: +z.toFixed(3), sizeWu: +size.toFixed(3), id: fx.id }; }
    return fx;
  } catch (e) { return null; }
}
function v5644PlaceBillboard(f, anchor) {""")

# v5630Flip의 빌보드 배치 함수 이름 충돌 방지: 원래 이름은 v5630PlaceBillboard 유지 — 위 insert에서 이름을 바꾸지 않도록 되돌림
rep('ba.helper.name', 'function v5644PlaceBillboard(f, anchor) {', 'function v5630PlaceBillboard(f, anchor) {')

# v5631_SKILLS 풀에서 속성/역할 매칭 플립북 재사용 (#84593) — 시트 id→크기
rep('skillflip.helper', """/* ── 5) 공용 스킬 시전 (일반·매직·희귀·영웅·전설) ── */
function v5631SkillDef(id) {""", """/* v5.6.44 #84593: V5631_SKILLS 4×4 플립북 풀에서 속성/역할 매칭 재사용 (구식 프로시저럴 마법 VFX 폐기) */
function v5644SkillFlipMatch(id, x, z, o) {
  o = o || {};
  try {
    const sk = V5631_BY_ID[id]; if (!sk || !sk.sheet) return null;
    const t = V5630_TEX['v5631_' + id];
    if (!t || !t.image || !t.image.width) return null;
    const size = (o.size || ((sk.sheetSize || 1.0) * 2.2));
    const fx = v5630Flip({ sheet: 'v5631_' + id, x: x, z: z, size: size, delay: o.delay || 0, dur: o.dur || (16 / 24), gain: o.gain || 1.08, rotZ: o.rotZ || 0 });
    if (fx) { fx.matchId = id; state.lastMagicFlip = { at: Date.now(), id: id, x: +x.toFixed(3), z: +z.toFixed(3), sizeWu: +size.toFixed(3), flipId: fx.id, tag: o.tag || null }; }
    return fx;
  } catch (e) { return null; }
}
/* 몬스터·보스 속성/역할 → V5631_SKILLS 매칭 (동물형 드래곤=전설 원소기, 오크/거인=심판의 낙하, 언데드=망령 폭발/망자의 손아귀) */
function v5644EnemyMagicId(e) {
  const k = String((e && (e.variant || e.kind)) || '').toLowerCase();
  if (/dragon/.test(k) || /winter/.test(k)) return /fire/.test(k) ? 'inferno' : 'blizzard';
  if (/frost|blizzard|snow|ice/.test(k)) return 'blizzard';
  if (/kartoon|orc|ogre|bugbear|giant|minotaur|troll/.test(k)) return 'judgment_drop';
  if (/morgas|morgana|skeleton|zombie|ghoul|lich|death|cursed|balrog/.test(k)) return 'new_wraith_burst';
  if (/spider|ant|queen/.test(k)) return 'cobalt_wave';
  if (/wolf|lycan|fang/.test(k)) return 'gale_lance';
  if (/imp|goblin|kobalt|raider/.test(k)) return 'arcane_burst';
  if (/golem|sprite|fae|fairy|mist/.test(k)) return 'frost_ring_nova';
  return 'cobalt_wave';
}
function v5644EnemyMagicFlip(e, x, z, radius) {
  const id = v5644EnemyMagicId(e);
  const size = Math.max(1.8, (radius || 1.5) * 2 * 1.25);
  const fx = v5644SkillFlipMatch(id, x, z, { size: size, tag: 'enemy_magic' });
  if (fx) { state.lastEnemyMagicFlip = { at: Date.now(), id: id, kind: (e && (e.variant || e.kind)) || null, radius: radius || null, sizeWu: +size.toFixed(3), flipId: fx.id }; }
  return fx;
}

/* ── 5) 공용 스킬 시전 (일반·매직·희귀·영웅·전설) ── */
function v5631SkillDef(id) {""")

# ── 8) 평타 onAllyStrike — spawnSlashArc → 4×4 플립북 ─────────────────────
rep('ba.seiren', """    if (mc === 'seiren') {
      // v5.4.1 세이렌 — 다크 바이올렛/실버 3단 콤보 베기 궤적 (v5.6.11 페인팅 초승달 아크 · 링은 spawnImpactHit 1겹)
      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0x9d6bff : 0x8b5cf6, (combo3 ? 1.55 : 1.15) * _arK * 1.10, (cbH === 1 ? 0.85 : -0.85) * dirH, 0.36, dirH, { grow: 1.18, sweep: 1.15 });
      if (combo3) spawnSlashArc(e.x, hitY + 0.05, e.z, 0xa78bfa, 1.25 * _arK, -1.35 * dirH, 0.30, -dirH);
      spawnSlashArc(e.x, hitY + 0.03, e.z, 0xc4b5fd, (combo3 ? 1.0 : 0.78) * _arK, (cbH === 1 ? 0.85 : -0.85) * dirH + 0.25, 0.24, dirH);
      spawnBurst(e.x, hitY * 0.9, e.z, combo3 ? 0xd9d6f2 : 0xb084ff, combo3 ? 12 : 8, 1.05, 0.07, 0.34, 0.6);
    } else if (mc === 'saint') {
      // v4.6 검성 베기 궤적 — 금빛 잔상 링(공중 0.36) + 금빛 불티 + v5.4.1 콤보 아크 (v5.6.11 페인팅 초승달)
      spawnRing(e.x, e.z, 0xffd76a, 0.26, 0.92 * _arK, 0.30, 0.36, 0.52);
      spawnBurst(e.x, hitY, e.z, 0xffe27a, combo3 ? 10 : 7, 1.0, 0.065, 0.32, 0.55);
      spawnSlashArc(e.x, hitY, e.z, 0xffd76a, (combo3 ? 1.6 : 1.2) * _arK * 1.10, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.34, dirH, { grow: 1.18, sweep: 1.15 });
      spawnSlashArc(e.x, hitY + 0.04, e.z, 0xffe9a0, (combo3 ? 1.15 : 0.86) * _arK, (cbH === 1 ? 0.9 : -0.9) * dirH + 0.3, 0.24, dirH);
    } else if (mc === 'melee') {
      // 근접 콤보 궤적 — 등급색 아크 (1·2타 대각 / 3타 큰 강타) + 옅은 등급색 코어 아크
      spawnSlashArc(e.x, hitY, e.z, combo3 ? _hitK : GRADES[c.grade].hex, (combo3 ? 1.5 : 1.12) * _arK * 1.10, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.34, dirH, { grow: 1.18, sweep: 1.15 });
      spawnSlashArc(e.x, hitY + 0.04, e.z, _coreK, (combo3 ? 1.12 : 0.82) * _arK, (cbH === 1 ? 0.9 : -0.9) * dirH + 0.28, 0.24, dirH);
    } else if (mc === 'lancer') {
      // v5.6.4 창병 3타 궤적 — 1타 직선 찌르기 · 2타 역회전 넓은 횡궤적 · 3타 강한 직선 관통 (옅은 등급색 코어)
      if (cbH === 1) {
        spawnSlashArc(e.x, hitY, e.z, GRADES[c.grade].hex, 1.42 * _arK, 1.35 * dirH, 0.36, dirH);
        spawnSlashArc(e.x, hitY + 0.03, e.z, _coreK, 1.02 * _arK, 1.05 * dirH, 0.26, dirH);
      } else {
        spawnSlashArc(e.x, hitY, e.z, combo3 ? _hitK : GRADES[c.grade].hex, (combo3 ? 1.24 : 1.02) * _arK * 1.18, 0.04, 0.30, 1);
        spawnSlashArc(e.x, hitY + 0.03, e.z, _coreK, (combo3 ? 0.88 : 0.72) * _arK, 0.04, 0.22, 1);
      }
    }""", """    if (mc === 'seiren') {
      /* v5.6.44 #84425/#84985: 세이렌 평타 = seiren_slash 4×4 손그림 플립북 (옛 spawnSlashArc 폐기) */
      v5644BasicFlip('seiren_slash', e.x, e.z, { scale: (combo3 ? 1.22 : 1.0) * _arK, rotZ: cbH === 1 ? 0.14 : -0.10 });
      spawnBurst(e.x, hitY * 0.9, e.z, combo3 ? 0xd9d6f2 : 0xb084ff, combo3 ? 12 : 8, 1.05, 0.07, 0.34, 0.6);
    } else if (mc === 'saint') {
      /* v5.6.44: 검성 평타 = saint_slash 4×4 손그림 황금 검격 플립북 */
      spawnRing(e.x, e.z, 0xffd76a, 0.26, 0.92 * _arK, 0.30, 0.36, 0.52);
      spawnBurst(e.x, hitY, e.z, 0xffe27a, combo3 ? 10 : 7, 1.0, 0.065, 0.32, 0.55);
      v5644BasicFlip('saint_slash', e.x, e.z, { scale: (combo3 ? 1.18 : 1.0) * _arK, gain: 1.12 });
    } else if (mc === 'melee') {
      /* v5.6.44: 근접 공통 평타 = basic_slash 4×4 손그림 플립북 (1·2타 / 3타 대형) */
      v5644BasicFlip('basic_slash', e.x, e.z, { scale: (combo3 ? 1.22 : 1.0) * _arK, rotZ: cbH === 1 ? 0.16 : -0.08 });
    } else if (mc === 'lancer') {
      /* v5.6.44: 창병 평타 = basic_thrust 4×4 손그림 찌르기 플립북 */
      v5644BasicFlip('basic_thrust', e.x, e.z, { scale: (combo3 ? 1.18 : 1.0) * _arK });
    }""")

# 검성 5타 패시브 「황금 검기 파동」 → saint_slash ×1.8~2.2 대형 전방 관통
rep('golden.wave', """  spawnSlashArc(cx, hitY, cz, 0xffd25a, 2.4, -0.9, 0.26, 1);
  spawnSlashArc(cx, hitY + 0.04, cz, 0xffe27a, 2.0, 0.0, 0.24, 1);
  spawnRing(cx, cz, 0xffd25a, 0.2, 0.6, 0.26, 0.04, 0.85);
  spawnBurst(cx, hitY, cz, 0xffe27a, 12, 1.2, 0.08, 0.34, 0.5);""", """  /* v5.6.44 #84985: 「황금 검기 파동」 = saint_slash 4×4 손그림 ×1.8~2.2 대형 전방 관통 (옛 spawnSlashArc 폐기) */
  const _gwScale = 1.8 + Math.max(0, Math.min(1, ((wv && wv.hits) ? wv.hits.length : 1) / 3)) * 0.4;
  v5644BasicFlip('saint_slash', cx, cz, { scale: _gwScale, gain: 1.22, dur: 0.30 });
  v5644BasicFlip('saint_slash', cx + Math.sin(yaw) * 0.55, cz + Math.cos(yaw) * 0.55, { scale: _gwScale * 1.08, gain: 1.10, delay: 0.045, dur: 0.30 });
  spawnRing(cx, cz, 0xffd25a, 0.2, 0.6, 0.26, 0.04, 0.85);
  spawnBurst(cx, hitY, cz, 0xffe27a, 12, 1.2, 0.08, 0.34, 0.5);
  state.lastGoldenWave.flip = 'ba_saint_slash'; state.lastGoldenWave.scale = +_gwScale.toFixed(2);""")

# 세이렌 분신 평타 → seiren_slash 플립북
rep('shadow.atk', """  // 얇은 보라/블랙 베기 VFX (분신 미니 아크 + 딥 바이올렛 불티)
  spawnSlashArc(e.x, hitY, e.z, 0x8b5cf6, isC3 ? 1.35 : 0.98, -0.9 + (sh.swingDir || 1) * (0.5 + sh.comboStep * 0.45), 0.26, sh.swingDir || 1);
  spawnSlashArc(e.x, hitY + 0.04, e.z, 0x1b1030, isC3 ? 1.05 : 0.80, 1.4 - (sh.swingDir || 1) * 0.4, 0.22, -(sh.swingDir || 1));
  spawnSpark(e.x, hitY, e.z, 0xb084ff, 0.22, 0.16);""", """  // v5.6.44: 분신 평타 = seiren_slash 4×4 손그림 플립북 (옛 spawnSlashArc 폐기)
  v5644BasicFlip('seiren_slash', e.x, e.z, { scale: isC3 ? 1.35 : 1.0, gain: 1.05 });
  spawnSpark(e.x, hitY, e.z, 0xb084ff, 0.22, 0.16);""")

# 그림자 처형 텔레포트 잔상 아크 → seiren_slash 미니 플립북
rep('exec.arc1', "      spawnSlashArc(fromX, 0.45, fromZ, 0x8b5cf6, 0.9, 0.5, 0.22, 1);", "      v5644BasicFlip('seiren_slash', fromX, fromZ, { scale: 0.80 });")
rep('exec.arc2', "    try { spawnSlashArc((fromX + to.x) * 0.5, 0.5, (fromZ + to.z) * 0.5, 0x6d3bd6, 1.1, Math.atan2(e.x - unit.x, e.z - unit.z), 0.2, 1); } catch (err) {}", "    try { v5644BasicFlip('seiren_slash', (fromX + to.x) * 0.5, (fromZ + to.z) * 0.5, { scale: 0.95, gain: 0.95 }); } catch (err) {}")

# 기사·검사 KS 스킬 VFX — 프로시저럴 아크 폐기 → V5631_SKILLS 매칭 플립북
rep('ks.steel', """  if (sid === 'steel_vortex') {
    spawnRing(u.x, u.z, 0x5fe08a, 0.25, 1.9, 0.40, 0.05, 0.9);   // v5.6.11: 같은 반경 2겹 → 1겹
    spawnSlashArc(u.x, hitY, u.z, 0x5fe08a, 2.2, -0.9, 0.30, 1);
    spawnSlashArc(u.x, hitY + 0.03, u.z, 0x9dffc0, 2.2, 2.2, 0.30, 1);
    spawnBurst(u.x, hitY, u.z, 0x5fe08a, 10, 1.1, 0.08, 0.32, 0.5);
  } else if (sid === 'sacred_slash') {
    const cx = u.x + Math.sin(yaw) * 2.1, cz = u.z + Math.cos(yaw) * 2.1;
    spawnSlashArc(cx, hitY, cz, 0x4aa2ff, 2.6, 0.04, 0.30, 1);
    spawnSlashArc(cx, hitY + 0.03, cz, 0xe8f4ff, 1.8, 0.04, 0.20, 1);
    spawnRing(cx, cz, 0x4aa2ff, 0.25, 1.6, 0.36, 0.05, 0.9);
    spawnBurst(cx, hitY, cz, 0x4aa2ff, 10, 1.15, 0.08, 0.34, 0.5);
  } else if (sid === 'judgment_drop') {
    spawnRing(u.x, u.z, 0xff4d57, 0.3, 1.4, 0.3, 0.04, 0.8);
  } else if (sid === 'fate_cut') {
    const ex = (kc.end && kc.end.x != null) ? kc.end.x : (u.x + Math.sin(yaw) * 3.2);
    const ez = (kc.end && kc.end.z != null) ? kc.end.z : (u.z + Math.cos(yaw) * 3.2);
    spawnSlashArc((u.x + ex) / 2, hitY, (u.z + ez) / 2, 0xffd25a, 2.8, 0.04, 0.22, 1);
    spawnBurst(ex, hitY, ez, 0xffd25a, 8, 1.1, 0.08, 0.30, 0.5);
    spawnRing(ex, ez, 0xffd25a, 0.2, 1.2, 0.26, 0.035, 0.9);
  }""", """  if (sid === 'steel_vortex') {
    spawnRing(u.x, u.z, 0x5fe08a, 0.25, 1.9, 0.40, 0.05, 0.9);   // v5.6.11: 같은 반경 2겹 → 1겹
    v5644SkillFlipMatch('steel_vortex', u.x, u.z, { size: 3.2 });   /* v5.6.44 #84593: 프로시저럴 아크 폐기 → V5631_SKILLS 플립북 풀 재사용 */
    spawnBurst(u.x, hitY, u.z, 0x5fe08a, 10, 1.1, 0.08, 0.32, 0.5);
  } else if (sid === 'sacred_slash') {
    const cx = u.x + Math.sin(yaw) * 2.1, cz = u.z + Math.cos(yaw) * 2.1;
    v5644SkillFlipMatch('sacred_slash', cx, cz, { size: 3.4 });
    spawnRing(cx, cz, 0x4aa2ff, 0.25, 1.6, 0.36, 0.05, 0.9);
    spawnBurst(cx, hitY, cz, 0x4aa2ff, 10, 1.15, 0.08, 0.34, 0.5);
  } else if (sid === 'judgment_drop') {
    spawnRing(u.x, u.z, 0xff4d57, 0.3, 1.4, 0.3, 0.04, 0.8);
    v5644SkillFlipMatch('judgment_drop', u.x, u.z, { size: 3.6 });
  } else if (sid === 'fate_cut') {
    const ex = (kc.end && kc.end.x != null) ? kc.end.x : (u.x + Math.sin(yaw) * 3.2);
    const ez = (kc.end && kc.end.z != null) ? kc.end.z : (u.z + Math.cos(yaw) * 3.2);
    v5644SkillFlipMatch('fate_cut', (u.x + ex) / 2, (u.z + ez) / 2, { size: 3.4 });
    spawnBurst(ex, hitY, ez, 0xffd25a, 8, 1.1, 0.08, 0.30, 0.5);
    spawnRing(ex, ez, 0xffd25a, 0.2, 1.2, 0.26, 0.035, 0.9);
  }""")

# fate_cut 폭발 VFX
rep('fate.expl', """  spawnSlashArc(x, 0.35, z, 0xffd25a, 2.6, 0.8, 0.30, 1);
  spawnSlashArc(x, 0.35, z, 0xc07cff, 2.6, -0.8, 0.30, 1);
  spawnRing(x, z, 0xc07cff, 0.25, 2.2, 0.40, 0.05, 0.95);   // v5.6.11: 보라 2.2 + 금빛 얇은 1.0 2겹 → 1겹""", """  v5644SkillFlipMatch('fate_cut', x, z, { size: 3.6 });
  v5644SkillFlipMatch('cobalt_wave', x, z, { size: 3.2, delay: 0.04 });
  spawnRing(x, z, 0xc07cff, 0.25, 2.2, 0.40, 0.05, 0.95);   // v5.6.11: 보라 2.2 + 금빛 얇은 1.0 2겹 → 1겹""")

# 듀얼 아레나 소환수 타격
rep('duel.summon', "          try { spawnSlashArc(tgt.x, hitY, tgt.z, colHex, 1.05, -0.8 + (a.swingDir || 1) * 0.5, 0.26, a.swingDir || 1); } catch (e) {}",
    "          try { v5644BasicFlip(a.kind === 'shadow' ? 'seiren_slash' : 'basic_slash', tgt.x, tgt.z, { scale: 1.05 }); } catch (e) {}")

# ── 9) spawnSkillVfx / spawnHeroSkillVfx 프로시저럴 아크 폐기 → V5631 매칭 플립북 ──
rep('skillvfx.arcs', """  /* ④ 직업별 스킬 아크 ×K — 어두운 외곽 실루엣 아크 + 고채도 코어 아크 */
  if (mc === 'saint') {
    spawnArcPlusDark(cx, hitY, cz, 0xffd25a, 1.98 * K, -0.9, 0.46, 1, { grow: 1.22, sweep: 1.18 });
    spawnArcPlusDark(cx, hitY + 0.08, cz, 0xffe9a8, 1.56 * K, 0.9, 0.40, -1, { grow: 1.18, sweep: 1.12 });
  } else if (mc === 'seiren') {
    spawnArcPlusDark(cx, hitY, cz, 0x8b5cf6, 2.06 * K, -0.7, 0.46, 1, { grow: 1.22, sweep: 1.20 });
    spawnArcPlusDark(cx, hitY + 0.05, cz, 0xa78bfa, 1.62 * K, 2.1, 0.40, -1, { grow: 1.18, sweep: 1.14 });
  } else if (mc === 'mage') {
    spawnArcPlusDark(cx, hitY, cz, fxHex, 1.94 * K, 0.0, 0.46, 1, { grow: 1.20, sweep: 1.15 });
    spawnBurst(cx, hitY, cz, lightenHex(fxHex, 0.35), state.lite ? 5 : 9, 1.15, 0.09, 0.38, 0.7);
  } else {
    spawnArcPlusDark(cx, hitY, cz, fxHex, 1.84 * K, -0.55, 0.44, 1, { grow: 1.20, sweep: 1.15 });
    if (c.key === 'karina' || c.key === 'kaien' || c.key === 'bea' || c.key === 'jade') spawnArcPlusDark(cx, hitY + 0.06, cz, lightenHex(fxHex, 0.5), 1.36 * K, 1.75, 0.36, -1, { grow: 1.14, sweep: 1.10 });
  }""", """  /* ④ v5.6.44 #84593: 프로시저럴 아크 폐기 → V5631_SKILLS 4×4 플립북 풀에서 직업/속성 매칭 재사용 */
  const _v5644Pick = mc === 'saint' ? 'sacred_slash' : (mc === 'seiren' ? 'shadow_step' : (mc === 'mage' ? 'arcane_burst' : (c.key === 'karina' || c.key === 'kaien' ? 'spear_sweep' : 'cleave')));
  v5644SkillFlipMatch(_v5644Pick, cx, cz, { size: 3.3, tag: 'hero_skill' });
  if (mc === 'mage') spawnBurst(cx, hitY, cz, lightenHex(fxHex, 0.35), state.lite ? 5 : 9, 1.15, 0.09, 0.38, 0.7);""")

rep('herovfx.arcs', """  /* ④ 스킬별 아크 (어두운 외곽 실루엣 + 고채도 코어) */
  if (kind === 'flurry') {
    spawnArcPlusDark(cx, hitY, cz, hex, 2.5 * K * 0.66, -0.7, 0.46, 1, { grow: 1.22, sweep: 1.20 });
    spawnArcPlusDark(cx, hitY + 0.05, cz, lightenHex(hex, 0.25), 2.0 * K * 0.66, 2.1, 0.40, -1, { grow: 1.18, sweep: 1.14 });
    spawnArcPlusDark(cx, hitY + 0.02, cz, hex, 1.7 * K * 0.66, 1.2, 0.38, 1, { grow: 1.16, sweep: 1.10 });
  } else if (kind === 'assassinate') {
    spawnArcPlusDark(cx, hitY, cz, hex, 2.2 * K * 0.66, 0.0, 0.34, 1, { grow: 1.30, sweep: 0.50 });
    spawnArcPlusDark(cx, hitY + 0.04, cz, 0xffd0d4, 1.5 * K * 0.66, Math.PI, 0.30, -1, { grow: 1.28, sweep: 0.50 });
    spawnPillar(cx, cz, 0.95, hex, 0.30, 0.30);
  } else if (kind === 'ultimate') {
    spawnArcPlusDark(cx, hitY, cz, hex, 2.8 * K * 0.66, -0.9, 0.50, 1, { grow: 1.26, sweep: 1.22 });
    spawnArcPlusDark(cx, hitY + 0.08, cz, 0xffd25a, 2.3 * K * 0.66, 0.9, 0.46, -1, { grow: 1.22, sweep: 1.16 });
    spawnArcPlusDark(cx, hitY + 0.04, cz, 0xf2ce6e, 1.8 * K * 0.66, 2.4, 0.40, 1, { grow: 1.18, sweep: 1.10 });
    spawnPillar(cx, cz, 1.2, hex, 0.42, 0.32);
    spawnPillar(cx, cz, 1.0, 0xffd25a, 0.36, 0.24);
  } else {   /* summon — 그림자 분신 */
    spawnBurst(cx, hitY, cz, 0x1b1030, state.lite ? 7 : 14, 1.3, 0.11, 0.55, 0.9);
    spawnBurst(cx, hitY, cz, hex, state.lite ? 7 : 14, 1.35, 0.10, 0.55, 0.85);
    spawnArcPlusDark(cx, hitY, cz, hex, 2.0 * K * 0.66, -0.5, 0.42, 1, { grow: 1.20, sweep: 1.10 });
  }""", """  /* ④ v5.6.44 #84593: 프로시저럴 아크 폐기 → V5631_SKILLS 4×4 플립북 풀 매칭 재사용 */
  if (kind === 'flurry') {
    v5644SkillFlipMatch('phantom_tri_slash', cx, cz, { size: 3.6, tag: 'hero_skill' });
  } else if (kind === 'assassinate') {
    v5644SkillFlipMatch('shadow_step', cx, cz, { size: 3.4, tag: 'hero_skill' });
    spawnPillar(cx, cz, 0.95, hex, 0.30, 0.30);
  } else if (kind === 'ultimate') {
    v5644SkillFlipMatch('twin_comet_volley', cx, cz, { size: 3.8, tag: 'hero_skill' });
    spawnPillar(cx, cz, 1.2, hex, 0.42, 0.32);
    spawnPillar(cx, cz, 1.0, 0xffd25a, 0.36, 0.24);
  } else {   /* summon — 그림자 분신 */
    spawnBurst(cx, hitY, cz, 0x1b1030, state.lite ? 7 : 14, 1.3, 0.11, 0.55, 0.9);
    spawnBurst(cx, hitY, cz, hex, state.lite ? 7 : 14, 1.35, 0.10, 0.55, 0.85);
    v5644SkillFlipMatch('shadow_step', cx, cz, { size: 3.2, tag: 'hero_skill' });
  }""")

# ── 10) 몬스터·보스 마법 VFX — 예고 폭발도 V5631 매칭 플립북으로 통일 (#84593) ──
rep('boss.magic', """        } else {
          spawnRing(T.x, T.z, 0xff3b30, 0.2, T.radius * 1.6, 0.45, 0.04, 0.9);
          spawnBurst(T.x, 0.35, T.z, 0xff5a3c, 12, 1.1, 0.08, 0.5, 0.7);
        }""", """        } else {
          /* v5.6.44 #84593: 몬스터·보스 마법 — 구식 프로시저럴 링·버스트 → V5631_SKILLS 4×4 플립북 풀에서 속성/역할 매칭 재사용 */
          v5644EnemyMagicFlip(T.e, T.x, T.z, T.radius);
          spawnRing(T.x, T.z, 0xff3b30, 0.2, T.radius * 1.6, 0.45, 0.04, 0.9);
        }""")

# ── 11) v5628RibbonMat 전면 폐기 (검성 반구 잔상 리본/난무 리본 제거) ──────────
rep('ribbon.dome', """  const arcMat = v5628RibbonMat(0.22);
  const rnd = vfxRng(o.seed || 0x5628);
  const NPL = o.planes || 10, PER = o.arcsPerPlane || 3;""", """  /* v5.6.44: v5628RibbonMat(리본 셰이더) 전면 폐기 — 반구 셸·림만 유지하고 잔상 리본 0줄 */
  const arcMat = { uniforms: { uAlpha: { value: 0 }, uTime: { value: 0 } }, dispose: function () {} };
  const rnd = vfxRng(o.seed || 0x5628);
  const NPL = 0, PER = 0;""")
rep('ribbon.flurry', """function v5628Flurry(x, z, R, o) {
  o = o || {};
  const out = [];""", """function v5628Flurry(x, z, R, o) {
  o = o || {};
  const out = [];
  /* v5.6.44: v5628RibbonMat(리본 셰이더) 전면 폐기 — 난무 리본 잔상 0줄 */ if (true) return out;""")
# v5628RibbonMat 함수 본체 제거(참조 0 확인 후 삭제)
i0 = s.find('function v5628RibbonMat(shim) {')
if i0 < 0: raise SystemExit('v5628RibbonMat not found')
i1 = s.find('\n}', i0) + 2
s = s[:i0] + '/* v5.6.44: v5628RibbonMat — 프로시저럴 리본 셰이더 전면 폐기 (함수 제거) */\n' + s[i1:]
LOG.append('ribbon.fn removed')

# spawnArcPlusDark / spawnSlashArc 함수 본체 제거 (프로시저럴 아크 선 전면 폐기)
i0 = s.find('function spawnSlashArc(x, y, z, colorHex, scale, rot, dur, dir, o) {')
if i0 < 0: raise SystemExit('spawnSlashArc def not found')
i1 = s.find('\n}', i0) + 2
s = s[:i0] + '/* v5.6.44 #84425/#84985: spawnSlashArc — 프로시저럴 평타 선 전면 폐기 (4×4 손그림 플립북 v5644BasicFlip 로 대체) */\n' + s[i1:]
LOG.append('spawnSlashArc.removed')
i0 = s.find('function spawnArcPlusDark(x, y, z, colorHex, scale, rot, dur, dir, o) {')
if i0 < 0: raise SystemExit('spawnArcPlusDark def not found')
i1 = s.find('\n}', i0) + 2
s = s[:i0] + '/* v5.6.44 #84593: spawnArcPlusDark — 프로시저럴 마법 아크 폐기 (V5631_SKILLS 플립북 v5644SkillFlipMatch 로 대체) */\n' + s[i1:]
LOG.append('spawnArcPlusDark.removed')
rem_arc = s.count('spawnSlashArc(')
rem_dark = s.count('spawnArcPlusDark(')
if rem_arc or rem_dark:
    raise SystemExit(f'spawnSlashArc/spawnArcPlusDark still used: {rem_arc}/{rem_dark}')

io.open(P, 'w', encoding='utf-8').write(s)
print('OK', len(LOG), LOG)
json.dump(LOG, open(os.path.dirname(os.path.abspath(__file__)) + '/patch_v5644_a.json', 'w'), ensure_ascii=False, indent=1)
