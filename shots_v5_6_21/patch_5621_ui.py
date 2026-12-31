#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 UI/연출 — 정식 아이콘 8종 · 성향 4색 패시브 · 발밑 링 제거 · 미니맵 원형 시야 · 신규 몹 6종 · 버전 · 검증 API"""
import sys, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
orig = s
applied = []

def rep(name, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'FAIL rep {name}: expected {count}, found {n}'); sys.exit(1)
    s = s.replace(old, new)
    applied.append(name); print('ok', name)

def resub(name, pat, repl, count=1, flags=re.S):
    global s
    ms = list(re.finditer(pat, s, flags))
    if len(ms) != count:
        print(f'FAIL resub {name}: expected {count}, found {len(ms)}'); sys.exit(1)
    s = re.sub(pat, repl, s, count=count, flags=flags)
    applied.append(name); print('ok', name, f'(x{len(ms)})')

# ═══════════════════════════════════════════════════════════════
# 1) 정식 아이콘 8종 — HERO_ICON_VER 5621 · HERO_ICONS 확장
# ═══════════════════════════════════════════════════════════════
rep('I1_icon_ver',
    "const HERO_ICON_VER = '5619';   // v5.6.19: ?v=5619 캐시 버스팅\nconst HERO_ICONS = {\n  primordial: 'assets/icons/icon_primordial_passive.webp?v=' + HERO_ICON_VER,",
    """const HERO_ICON_VER = '5621';   // v5.6.21: ?v=5621 캐시 버스팅 — 카리나·검성·화살통·패시브 정식 아이콘 8종
const HERO_ICONS = {
  primordial: 'assets/icons/icon_primordial_passive.webp?v=' + HERO_ICON_VER,
  /* v5.6.21 — art_20261231_karina_sword_quiver_icons 정식 8종 (WebP 무손실 256px) */
  karina_soul_summon: 'assets/icons/skill_karina_soul_summon.webp?v=' + HERO_ICON_VER,
  karina_soul_harvest: 'assets/icons/skill_karina_soul_harvest.webp?v=' + HERO_ICON_VER,
  sword_flash_blade: 'assets/icons/skill_sword_saint_flash_blade.webp?v=' + HERO_ICON_VER,
  sword_immortal_oath: 'assets/icons/skill_sword_saint_immortal_oath.webp?v=' + HERO_ICON_VER,
  quiver_leather: 'assets/icons/equip_quiver_leather.webp?v=' + HERO_ICON_VER,
  passive_shield_def: 'assets/icons/passive_shield_def.webp?v=' + HERO_ICON_VER,
  passive_shield_magic: 'assets/icons/passive_shield_magic.webp?v=' + HERO_ICON_VER,
  passive_trait_aura: 'assets/icons/passive_trait_aura.webp?v=' + HERO_ICON_VER,""")

# ═══════════════════════════════════════════════════════════════
# 2) heroSkillSlots — 카리나 2×2 (영혼 수확·영혼 소환) + 검성 2×2 (섬광 검기·불멸의 서약)
# ═══════════════════════════════════════════════════════════════
rep('I2_hero_skill_slots_head',
    "function heroSkillSlots(c, u) {\n  if (!c) return [];\n  const out = [];\n  if (KS && ksState && KS.isKnightOrSwordsman(c)) {",
    """function heroSkillSlots(c, u) {
  if (!c) return [];
  const out = [];
  /* v5.6.21 — 카리나(영혼 수확·영혼 소환) · 검성(섬광 검기·불멸의 서약) 전용 2×2 정식 아이콘 (빈 회색 네모 0%) */
  if (c.key === 'karina' || c.key === 'sword_saint_v4') {
    const mk0 = motionClassOf(c.key);
    const lockSet0 = MS_LOCKED_ICONS[mk0 === 'mage' ? 'mage' : (mk0 === 'archer' ? 'archer' : 'melee')];
    const cd0 = Math.max(0, (u && u.skillCd) || 0);
    const cdMax0 = Math.max(0.5, 10.0 / ((GRADES[c.grade] || GRADES.common).aspd || 1));
    const mp0 = c.skillCost != null ? c.skillCost : 20;
    if (c.key === 'karina') {
      out.push({ id: 'karina_harvest', name: '영혼 수확', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.karina_soul_harvest, color: '#8b5cf6', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '영혼 수확 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });
      const nAlive0 = (typeof summonAliveCount === 'function') ? summonAliveCount() : 0;
      const sT0 = Math.max(0, (state.summonsRespawnT || 0));
      out.push({ id: 'karina_summon', name: '영혼 소환', kind: nAlive0 > 0 ? 'active' : (sT0 > 0.05 ? 'used' : 'ready'), icon: HERO_ICONS.karina_soul_summon, color: '#7fd4ff', cd: nAlive0 > 0 ? 0 : sT0, cdMax: (typeof KARINA_SUMMON !== 'undefined' ? KARINA_SUMMON.cooldown : 15), ready: true, mp: 0,
        tip: '영혼 소환 — 소환수 ' + (typeof KARINA_SUMMON !== 'undefined' ? KARINA_SUMMON.count : 2) + '기 상시 유지' + (nAlive0 > 0 ? (' · 현재 ' + nAlive0 + '기 활동 중') : (sT0 > 0.05 ? (' · 재소환 ' + Math.ceil(sT0) + '초') : ' · 소환 준비')) });
    } else {
      out.push({ id: 'ss_flash_blade', name: '섬광 검기', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.sword_flash_blade, color: '#4aa2ff', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '섬광 검기 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });
      out.push({ id: 'ss_immortal_oath', name: '불멸의 서약', kind: 'active', icon: HERO_ICONS.sword_immortal_oath, color: '#ffd25a', cd: 0, cdMax: 12 * 3600, ready: true, mp: 0,
        tip: '불멸의 서약 — 치명상 1회 불멸 · 12시간 봉인 · 사후 부활' });
    }
    for (let i = 0; i < 2; i++) out.push({ id: 'book' + (i + 3), name: '스킬북 슬롯', kind: 'locked', lol: lockSet0[i], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 스킬북을 습득하면 개방됩니다' });
    return out;
  }
  if (KS && ksState && KS.isKnightOrSwordsman(c)) {""")

# ═══════════════════════════════════════════════════════════════
# 3) 화살통 전용 아이콘 (atlasIcon 커스텀 · gearIconName · 세이브 마이그레이션)
# ═══════════════════════════════════════════════════════════════
rep('I3_atlas_custom',
    "function atlasIcon(name, extraCls) {\n  const p = ATLAS_COORD[name]; if (!p) return '';",
    """/* v5.6.21 — 아틀라스 밖 전용 정식 아이콘 (낡은 가죽 화살통 equip_quiver_leather.webp) */
const CUSTOM_ATLAS_ICON = { quiver_leather: 'assets/icons/equip_quiver_leather.webp?v=5621' };
function atlasIcon(name, extraCls) {
  if (CUSTOM_ATLAS_ICON[name]) return '<span class="v845-ic custom-ic' + (extraCls ? ' ' + extraCls : '') + '" style="background-image:url(\\'' + CUSTOM_ATLAS_ICON[name] + '\\');background-size:100% 100%;background-position:0 0" aria-hidden="true"></span>';
  const p = ATLAS_COORD[name]; if (!p) return '';""")
rep('I4_gear_icon_quiver',
    "    if (aff === 'quiver') return t ? 'wep_' + t + '_bow' : 'eq_bow';",
    "    if (aff === 'quiver') return 'quiver_leather';   // v5.6.21: '낡은 가죽 화살통' 전용 정식 아이콘 (더 이상 활 아님)")
rep('I5_save_migration_quiver',
    "    if (!it.icon) it.icon = gearIconName(it.slot, it.rarity, it.name);",
    "    if (!it.icon) it.icon = gearIconName(it.slot, it.rarity, it.name);\n    if (it.slot === 'subweapon' && /화살통/.test(it.name || '')) it.icon = 'quiver_leather';   // v5.6.21: 기존 세이브 화살통 아이콘 교정", count=2)

# ═══════════════════════════════════════════════════════════════
# 4) 성향별 패시브 4색 + 패시브 줄 정식 아이콘 (passive_shield_def · passive_shield_magic · passive_trait_aura)
# ═══════════════════════════════════════════════════════════════
rep('I6_trait_aura_cfg',
    "const PASSIVE_COLOR = { awakened: '#ff9d5c', immortal: '#ffd25a', fatelord: '#b78cff', transcendent: '#8fe8ff', goddessenvoy: '#ffe9a8', starborn: '#fff1b8' };",
    """const PASSIVE_COLOR = { awakened: '#ff9d5c', immortal: '#ffd25a', fatelord: '#b78cff', transcendent: '#8fe8ff', goddessenvoy: '#ffe9a8', starborn: '#fff1b8' };
/* v5.6.21 (#68406): 성향별 패시브 ◇ 4색 컬러 차등 — passive_trait_aura.webp 28px 1종 + 성향 결에 따른 테두리·글로우·미세 틴트
   수호=청금·파랑(guard) · 공세=홍금·빨강(assault) · 성장·재물=에메랄드·초록(growth) · 특수·희소=보라·금빛(special) */
const TRAIT_AURA_COLOR = { guard: '#7fd4ff', assault: '#ff6a5a', growth: '#5fe08a', special: '#c07cff' };
function traitAuraCfg(T) {
  if (!T) return { cls: 'growth', col: TRAIT_AURA_COLOR.growth };
  const g = T.grade || 'common';
  if (g === 'legend' || g === 'hidden' || g === 'epic') return { cls: 'special', col: TRAIT_AURA_COLOR.special };
  if (T.axis === 'guard') return { cls: 'guard', col: TRAIT_AURA_COLOR.guard };
  if (T.axis === 'villain') return { cls: 'assault', col: TRAIT_AURA_COLOR.assault };
  return { cls: 'growth', col: TRAIT_AURA_COLOR.growth };
}""")

rep('I7_passive_row',
    """  const axCol = { guard: '#7fd4ff', neutral: '#ffd25a', villain: '#ff7a7a' }[T.axis || 'neutral'] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="trait" style="--bfc:' + axCol + '" data-tip="성향 — ' + escHtml(T.name) + ': ' + escHtml(T.desc || '') + '"><span class="ms-di" style="color:' + axCol + '">' + emblemOf(T, axCol) + '</span></span>');
  const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star' };
  if (c.passive && PASSIVE_EM[c.passive]) {
    const on = (c.passive === 'awakened') ? isAwakened(u) : true;
    const pc = PASSIVE_COLOR[c.passive] || '#ffd25a';
    bf.push('<span class="ms-bf dm' + (on ? '' : ' dim') + '" data-p="passive" style="--bfc:' + pc + '" data-tip="패시브 — ' + escHtml(T.name) + (c.passive === 'awakened' ? (on ? ' (각성 발동 중)' : ' (HP 30% 이하 각성)') : '') + '"><span class="ms-di" style="color:' + pc + '">' + emblemOf({ emblem: PASSIVE_EM[c.passive] }, pc) + '</span></span>');
  }
  const pcol = PERSONA_COLOR[pers] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="persona" style="--bfc:' + pcol + '" data-tip="전투 성향 — ' + PERSONA_LABEL[pers] + ': ' + PERSONA_DESC[pers] + (u.aiMode ? ' · 현재 ' + u.aiMode : '') + '"><span class="ms-di" style="color:' + pcol + '">' + emblemOf({ emblem: personaEmblem(pers) }, pcol) + '</span></span>');""",
    """  /* v5.6.21: 패시브 줄 정식 아이콘 3종 장착 — passive_trait_aura(성향 4색 차등 · #68406) · passive_shield_def(패시브·방어) · passive_shield_magic(전투 성향·마방) */
  const tAuraCfg = traitAuraCfg(T);
  const axCol = tAuraCfg.col;
  bf.push('<span class="ms-bf dm" data-p="trait" data-aura="' + tAuraCfg.cls + '" style="--bfc:' + axCol + '" data-tip="성향 — ' + escHtml(T.name) + ': ' + escHtml(T.desc || '') + '"><span class="ms-di"><img class="ms-ci" src="' + HERO_ICONS.passive_trait_aura + '" alt="" draggable="false"></span></span>');
  const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star' };
  if (c.passive && PASSIVE_EM[c.passive]) {
    const on = (c.passive === 'awakened') ? isAwakened(u) : true;
    const pc = PASSIVE_COLOR[c.passive] || '#ffd25a';
    bf.push('<span class="ms-bf dm' + (on ? '' : ' dim') + '" data-p="passive" style="--bfc:' + pc + '" data-tip="패시브 — ' + escHtml(T.name) + (c.passive === 'awakened' ? (on ? ' (각성 발동 중)' : ' (HP 30% 이하 각성)') : '') + '"><span class="ms-di"><img class="ms-ci" src="' + HERO_ICONS.passive_shield_def + '" alt="" draggable="false"></span></span>');
  }
  const pcol = PERSONA_COLOR[pers] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="persona" style="--bfc:' + pcol + '" data-tip="전투 성향 — ' + PERSONA_LABEL[pers] + ': ' + PERSONA_DESC[pers] + (u.aiMode ? ' · 현재 ' + u.aiMode : '') + '"><span class="ms-di"><img class="ms-ci" src="' + HERO_ICONS.passive_shield_magic + '" alt="" draggable="false"></span></span>');""")

rep('I8_passive_css',
    ".mini-status .ms-buffs .ms-bf.dm.dim{opacity:.42}\n@media (max-height:480px){",
    """.mini-status .ms-buffs .ms-bf.dm.dim{opacity:.42}
/* v5.6.21 — 패시브 줄 정식 이미지 아이콘(.ms-ci) 공통 프레임 + 성향 4색 aura 차등 (#68406) */
.mini-status .ms-buffs .ms-bf.dm>.ms-di img.ms-ci{width:100%!important;height:100%!important;border-radius:5px!important;object-fit:cover;display:block;filter:saturate(1.08) brightness(1.05) drop-shadow(0 0 4px var(--bfc,#e8b95c))!important}
.mini-status .ms-buffs .ms-bf.dm[data-aura="guard"]{--bfc:#7fd4ff;background:radial-gradient(circle at 50% 26%,#1c3256 0%,#0e1a30 52%,#05080f 100%);box-shadow:0 0 9px -2px #7fd4ff,inset 0 0 0 1px rgba(0,0,0,.72),inset 0 10px 12px -7px rgba(127,212,255,.35)}
.mini-status .ms-buffs .ms-bf.dm[data-aura="assault"]{--bfc:#ff6a5a;background:radial-gradient(circle at 50% 26%,#4a1f1c 0%,#2a0f0d 52%,#0a0404 100%);box-shadow:0 0 9px -2px #ff6a5a,inset 0 0 0 1px rgba(0,0,0,.72),inset 0 10px 12px -7px rgba(255,150,120,.32)}
.mini-status .ms-buffs .ms-bf.dm[data-aura="growth"]{--bfc:#5fe08a;background:radial-gradient(circle at 50% 26%,#163a2a 0%,#0c2218 52%,#040a07 100%);box-shadow:0 0 9px -2px #5fe08a,inset 0 0 0 1px rgba(0,0,0,.72),inset 0 10px 12px -7px rgba(95,224,138,.32)}
.mini-status .ms-buffs .ms-bf.dm[data-aura="special"]{--bfc:#c07cff;background:radial-gradient(circle at 50% 26%,#2e1c4e 0%,#181028 52%,#06040c 100%);box-shadow:0 0 9px -2px #ffd25a,inset 0 0 0 1px rgba(0,0,0,.72),inset 0 10px 12px -7px rgba(192,124,255,.36)}
.mini-status .ms-buffs .ms-bf.dm[data-aura="guard"]>.ms-di img.ms-ci{filter:hue-rotate(0deg) saturate(1.05) brightness(1.06) drop-shadow(0 0 5px rgba(127,212,255,.7))!important}
.mini-status .ms-buffs .ms-bf.dm[data-aura="assault"]>.ms-di img.ms-ci{filter:hue-rotate(-55deg) saturate(1.5) brightness(1.04) drop-shadow(0 0 5px rgba(255,106,90,.7))!important}
.mini-status .ms-buffs .ms-bf.dm[data-aura="growth"]>.ms-di img.ms-ci{filter:hue-rotate(52deg) saturate(1.3) brightness(1.05) drop-shadow(0 0 5px rgba(95,224,138,.7))!important}
.mini-status .ms-buffs .ms-bf.dm[data-aura="special"]>.ms-di img.ms-ci{filter:hue-rotate(150deg) saturate(1.45) brightness(1.06) drop-shadow(0 0 5px rgba(192,124,255,.7))!important}
@media (max-height:480px){""")

# ═══════════════════════════════════════════════════════════════
# 5) 발밑 동그라미 제거 (#68561) — 등급 오라 링·글로우 / 검성 링 제거 (접촉 그림자 ao 유지)
# ═══════════════════════════════════════════════════════════════
rep('R1_grade_aura_remove',
    "  grp.add(glow); grp.add(ring); grp.add(pts);\n  grp.userData = { glow, ring, pts, pos, seeds, kind: 'grade' };",
    "  /* v5.6.21 (#68561): 발밑 원형 링·원형 글로우 제거 — 자연스러운 접촉 그림자(ao)만 유지, 불티(pts)만 남김 */\n  grp.add(pts);\n  grp.userData = { glow: null, ring: null, pts, pos, seeds, kind: 'grade' };")
rep('R2_grade_aura_update',
    """  ud.glow.material.opacity = (0.24 + 0.10 * Math.sin(t * 1.8 + idx)) * ok;
  ud.ring.material.opacity = (0.52 + 0.22 * Math.sin(t * 2.2 + idx * 1.3)) * ok;
  ud.pts.material.opacity = 0.85 * ok;
  ud.ring.visible = ok > 0.14; ud.glow.visible = !lite && ok > 0.10; ud.pts.visible = !lite;
  ud.ring.rotation.z = t * 0.5 * (idx % 2 ? 1 : -1);
  if (lite) return;""",
    """  if (ud.pts) { ud.pts.material.opacity = 0.85 * ok; ud.pts.visible = !lite && ok > 0.10; }
  if (lite) return;""")
rep('R3_sword_aura_remove',
    "  grp.add(glow); grp.add(ring); grp.add(pts);\n  grp.userData = { glow, ring, pts, pos, seeds, arcs, kind: 'swordSaint' };",
    "  /* v5.6.21 (#68561): 검성 발밑 원형 링 제거 (글로우·불티·검기 아크는 유지) */\n  grp.add(glow); grp.add(pts);\n  grp.userData = { glow, ring: null, pts, pos, seeds, arcs, kind: 'swordSaint' };")
rep('R4_sword_aura_update',
    "  ud.ring.material.opacity = 0.38 + 0.16 * Math.sin(t * 2.0 + 0.5);\n  ud.ring.rotation.z = t * 0.28;",
    "  if (ud.ring) { ud.ring.material.opacity = 0.38 + 0.16 * Math.sin(t * 2.0 + 0.5); ud.ring.rotation.z = t * 0.28; }")

# ═══════════════════════════════════════════════════════════════
# 6) 미니맵 — 대륙 6맵 배경 · 균일 격자 · 포탈 · 원형 시야(#68497)
# ═══════════════════════════════════════════════════════════════
rep('M1_mm_bg_cont',
    "  if (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') {\n    /* v5.3: ① 태초의 섬 4×4 오픈 월드 미니맵 — 880×495 전용 이미지 1장 · v5.6.8 관문길 2×5 도 동일 */",
    "  if (isContMap(state.map)) {\n    /* v5.6.21: 대륙 6맵 전용 미니맵 1장 */")
resub('M2_mm_grid_generic',
    r"  if \(state\.map === 'highway'\) \{\n    ctx\.strokeStyle = 'rgba\(255,225,150,\.12\)'; ctx\.setLineDash\(\[3, 6\]\); ctx\.lineWidth = 1;.*?  // 로 변경 없음\n",
    "", count=0, flags=0) if False else None
# 격자·랜드마크 3블록을 한 번에 통째로 교체 (앵커: highway 블록 시작 ~ silver 블록 끝, 다음 줄이 catacomb 블록 주석)
resub('M2_mm_grid_blocks',
    r"  if \(state\.map === 'highway'\) \{\n    ctx\.strokeStyle = 'rgba\(255,225,150,\.12\)'.*?\n  \}\n  if \(state\.map === 'island'\) \{.*?\n  \}\n  if \(state\.map === 'silver_citadel'\) \{.*?\n  \}\n  /\* v4\.8: ② 구역 경계선",
    """  /* v5.6.21: 대륙 6맵 — 균일 격자(cols×rows) 옅은 점선 + canon 포탈 점 */
  if (isContMap(state.map)) {
    const DD = MAP_DIMS[state.map] || MAP_DIMS.island;
    ctx.strokeStyle = 'rgba(255,225,150,.12)'; ctx.setLineDash([3, 6]); ctx.lineWidth = 1;
    for (let i = 1; i < DD.cols; i++) { ctx.beginPath(); ctx.moveTo(W * i / DD.cols, 0); ctx.lineTo(W * i / DD.cols, H); ctx.stroke(); }
    for (let i = 1; i < DD.rows; i++) { ctx.beginPath(); ctx.moveTo(0, H * i / DD.rows); ctx.lineTo(W, H * i / DD.rows); ctx.stroke(); }
    ctx.setLineDash([]);
  }
  /* v4.8: ② 구역 경계선""")

rep('M3_mm_kk',
    "  const kk = Math.max(0.62, H / ((state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') ? 372 : 124));   // v5.3: 4×4 미니맵 캔버스 높이(248)에 맞춰 마커 크기 유지",
    "  const kk = Math.max(0.62, H / (isContMap(state.map) ? 372 : 124));   // v5.3: 4×4 미니맵 캔버스 높이(248)에 맞춰 마커 크기 유지")

resub('M4_mm_portal_markers',
    r"  /\* v5\.6\.8: 관문길 3대 포탈 마커.*?\n  // 동료 점 \(리더 제외\)",
    """  /* v5.6.21: 대륙 6맵 canon 포탈 마커 (경계 포탈 = 청록 · 지하묘지 성문 = 주황) */
  if (isContMap(state.map)) {
    const DDp = CONT.maps[state.map];
    for (const pp of ((DDp && DDp.portals) || [])) {
      ctx.beginPath(); ctx.arc(clamp(pp.u, 0, 1) * W, clamp(pp.v, 0, 1) * H, 5.6 * kk + 1.2, 0, Math.PI * 2);
      ctx.fillStyle = (pp.kind === 'catacomb') ? '#ffb347' : '#6dffd0'; ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(20,12,4,.95)'; ctx.stroke();
    }
  }
  // 동료 점 (리더 제외)""")

rep('M5_mm_enemy_vision',
    """  // 몬스터 점 (지역별 색 · 보스는 큰 점 + 금테)
  for (const e of enemies) {
    if (e.dying) continue;
    const ED = e.enemyDef || {};
    ctx.beginPath(); ctx.arc(mx(e.x), mz(e.z), Math.max(4.8, (ED.dotR || 5.8) * kk), 0, Math.PI * 2);
    ctx.fillStyle = ED.dot || '#ff5a5a'; ctx.fill();
    ctx.lineWidth = ED.boss ? 2.6 : 2; ctx.strokeStyle = ED.boss ? 'rgba(255,210,90,.95)' : 'rgba(12,4,4,.9)'; ctx.stroke();
  }""",
    """  /* v5.6.21 (#68497): 대륙 6맵 — 리더 중심 원형 시야(visionRadiusWorldPx) 안의 몬스터·보스만 실시간 점 표시 (전역 표기 금지) */
  const _vr = (typeof CONT !== 'undefined' && isContMap(state.map)) ? contFogRadius(state.map) : 0;
  const _MD = (typeof CONT !== 'undefined' && isContMap(state.map)) ? CONT.maps[state.map] : null;
  let _visN = 0, _hidN = 0, _leadU = null, _leadV = null;
  if (karinaUnit) { _leadU = worldToBgU(karinaUnit.x); _leadV = bgVFromZ(karinaUnit.z); }
  if (_vr && _MD && karinaUnit && _leadU != null && _leadV != null) {
    const lpx = mx(karinaUnit.x), lpy = mz(karinaUnit.z);
    const rW = _vr / _MD.W * W, rH = _vr / _MD.H * H, rr = Math.max(rW, rH);
    ctx.save();
    ctx.beginPath(); ctx.arc(lpx, lpy, rr, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(143,245,214,.055)'; ctx.fill();
    ctx.strokeStyle = 'rgba(143,245,214,.62)'; ctx.lineWidth = 1.7; ctx.setLineDash([5, 4]); ctx.stroke();
    ctx.setLineDash([]); ctx.restore();
  }
  // 몬스터 점 (지역별 색 · 보스는 큰 점 + 금테) — 시야 안만
  for (const e of enemies) {
    if (e.dying || e._removed) continue;
    if (_vr && _MD && _leadU != null && _leadV != null) {
      const eu = worldToBgU(e.x), ev = bgVFromZ(e.z);
      if (eu == null || ev == null) { _hidN++; continue; }
      const dPx = Math.hypot((eu - _leadU) * _MD.W, (ev - _leadV) * _MD.H);
      if (dPx > _vr) { _hidN++; continue; }
    }
    _visN++;
    const ED = e.enemyDef || {};
    ctx.beginPath(); ctx.arc(mx(e.x), mz(e.z), Math.max(4.8, (ED.dotR || 5.8) * kk), 0, Math.PI * 2);
    ctx.fillStyle = ED.dot || '#ff5a5a'; ctx.fill();
    ctx.lineWidth = ED.boss ? 2.6 : 2; ctx.strokeStyle = ED.boss ? 'rgba(255,210,90,.95)' : 'rgba(12,4,4,.9)'; ctx.stroke();
  }
  state.mmVision = _vr ? { r: _vr, vis: _visN, hid: _hidN, leaderU: _leadU != null ? +_leadU.toFixed(4) : null, leaderV: _leadV != null ? +_leadV.toFixed(4) : null } : null;""")

rep('M6_mm_dots',
    "  state.mmDots = 1 + Math.max(0, partyUnits.length - 1) + enemies.filter(e => !e.dying).length;",
    "  state.mmDots = 1 + Math.max(0, partyUnits.length - 1) + _visN;   // v5.6.21: 시야 안 몬스터만")

# ═══════════════════════════════════════════════════════════════
# 7) 신규 보스/몹 6종 — ENEMY_DEFS + MONSTER_DROPS
# ═══════════════════════════════════════════════════════════════
rep('E1_drops_new6',
    "  morgana_boss: {\"gearPct\": 0, \"scrollPct\": 0, \"stonePct\": 0, \"redPotionPct\": 0, \"bluePotionPct\": 0, \"guaranteed\": {\"gear\": 2, \"scroll\": 2, \"stone\": 2}, \"extra\": {\"gearPct\": 40, \"scrollPct\": 0}, \"rarityTable\": \"elite\", \"fixedPotions\": {\"red\": 3, \"blue\": 2}}\n};",
    """  morgana_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 2, "scroll": 2, "stone": 2}, "extra": {"gearPct": 40, "scrollPct": 0}, "rarityTable": "elite", "fixedPotions": {"red": 3, "blue": 2}},
  /* v5.6.21 — 대륙 canon 신규 몬스터·보스 6종 (기존 GLB 재사용 + 컬러 틴트/림 구분) */
  lighthouse_keeper: {"gearPct": 0, "scrollPct": 0, "stonePct": 35, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 1, "scroll": 2, "stone": 0}, "extra": {"gearPct": 30, "scrollPct": 0}, "rarityTable": "elite", "fixedPotions": {"red": 2, "blue": 1}},
  bugbear_warlord: {"gearPct": 0, "scrollPct": 0, "stonePct": 35, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 1, "scroll": 2, "stone": 0}, "extra": {"gearPct": 30, "scrollPct": 0}, "rarityTable": "elite", "fixedPotions": {"red": 2, "blue": 1}},
  mist_fae: {"gearPct": 3.2, "scrollPct": 1.4, "stonePct": 1.1, "redPotionPct": 4.8, "bluePotionPct": 2.6, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  crystal_sprite: {"gearPct": 3.0, "scrollPct": 1.3, "stonePct": 1.3, "redPotionPct": 4.8, "bluePotionPct": 2.8, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  briar_golem: {"gearPct": 3.6, "scrollPct": 1.5, "stonePct": 1.3, "redPotionPct": 5.2, "bluePotionPct": 2.8, "guaranteed": {"gear": 0, "scroll": 0, "stone": 0}, "extra": {"gearPct": 0, "scrollPct": 0}, "rarityTable": "fieldLate"},
  grove_warden_boss: {"gearPct": 0, "scrollPct": 0, "stonePct": 0, "redPotionPct": 0, "bluePotionPct": 0, "guaranteed": {"gear": 3, "scroll": 3, "stone": 4}, "extra": {"gearPct": 45, "scrollPct": 0}, "rarityTable": "boss", "fixedPotions": {"red": 4, "blue": 3}}
};""")

rep('E2_enemy_defs_new6',
    "  morgana_boss: { name: '잔월의 심판관 모르가나', model: 'morgana',",
    """  /* v5.6.21 — 대륙 canon 신규 몬스터·보스 6종 (continent_spawns_v1.json newMonsters · 기존 적합 GLB 재사용 + 틴트/림 구분 — 정직 기록) */
  lighthouse_keeper: { name: '등대지기', model: 'cursed_knight', race: 'undead', lv: 13, levelRule: 'boss_level', hp: 2900, atk: 16, exp: 480, lumen: 240, speed: 0.60, cd: 2.15, aggro: 9.5, range: 0.78, scale: 1.18, midBoss: true, passive: false, dot: '#7fd8ff', dotR: 9.6, tint: [0.90, 0.98, 1.0], emissive: 0x0a1a2a, emInt: 0.11, grade: 'cursed_knight', normalScale: 1.50, rim: { top: 0x8fd8ff, bottom: 0x1c3a6c, strength: 0.44, power: 2.2 }, aura: 0x6fb8ff, aura2: 0xffd25a, drops: MONSTER_DROPS.lighthouse_keeper },
  bugbear_warlord: { name: '버그베어 우두머리', model: 'bugbear', race: 'giant', lv: 22, levelRule: 'boss_level', hp: 2400, atk: 19, exp: 460, lumen: 230, speed: 0.68, cd: 2.05, aggro: 9.0, range: 0.86, scale: 1.35, midBoss: true, passive: false, dot: '#ff7a3c', dotR: 9.6, tint: [1.0, 0.93, 0.86], emissive: 0x2a0c04, emInt: 0.09, normalScale: 1.50, metalness: 0.55, roughness: 0.42, rim: { top: 0xffb066, bottom: 0xff3b1a, strength: 0.44, power: 2.2 }, aura: 0xff6a3c, aura2: 0xffd25a, drops: MONSTER_DROPS.bugbear_warlord },
  mist_fae: { name: '안개 요정', model: 'dark_elf', race: 'fairy', lv: 36, levelRule: 'max_zone_min', hp: 1180, atk: 15, exp: 205, lumen: 118, speed: 0.86, cd: 1.6, aggro: 5.2, range: 0.70, scale: 0.80, passive: false, dot: '#9ff5e0', dotR: 7.4, tint: [0.86, 1.0, 0.96], emissive: 0x0a2620, emInt: 0.09, normalScale: 1.42, rim: { top: 0x9ff5e0, bottom: 0x1c5a4a, strength: 0.36, power: 2.4 }, aura: 0x6fe8d0, drops: MONSTER_DROPS.mist_fae },
  crystal_sprite: { name: '수정 정령', model: 'slime', race: 'spirit', lv: 38, levelRule: 'max_zone_min', hp: 1450, atk: 16, exp: 228, lumen: 130, speed: 0.50, cd: 1.8, aggro: 4.8, range: 0.62, scale: 2.0, passive: true, dot: '#8fd8ff', dotR: 7.4, tint: [0.78, 0.93, 1.0], emissive: 0x0a1c30, emInt: 0.12, grade: 'hard_slime', normalScale: 1.40, metalness: 0.45, roughness: 0.30, rim: { top: 0xc8f4ff, bottom: 0x1c4a8c, strength: 0.40, power: 2.2 }, aura: 0x8fd8ff, drops: MONSTER_DROPS.crystal_sprite },
  briar_golem: { name: '가시 덩굴 골렘', model: 'bugbear', race: 'plant', lv: 41, levelRule: 'max_zone_min', hp: 2450, atk: 20, exp: 300, lumen: 165, speed: 0.55, cd: 2.2, aggro: 5.4, range: 0.90, scale: 0.95, passive: false, dot: '#7de08a', dotR: 9.2, tint: [0.84, 1.0, 0.84], emissive: 0x0c220a, emInt: 0.08, normalScale: 1.48, rim: { top: 0x9ff08a, bottom: 0x1c4a18, strength: 0.38, power: 2.3 }, aura: 0x6fd07a, drops: MONSTER_DROPS.briar_golem },
  grove_warden_boss: { name: '숲의 수호자', model: 'treasure_warden', race: 'spirit', lv: 46, levelRule: 'boss_level', hp: 26000, atk: 48, exp: 3600, lumen: 1750, speed: 0.50, cd: 2.4, aggro: 10.5, range: 1.05, scale: 1.30, boss: true, passive: false, dot: '#8ff5c8', dotR: 11.8, tint: [0.84, 1.0, 0.90], emissive: 0x0a2418, emInt: 0.13, normalScale: 1.55, metalness: 0.50, roughness: 0.40, rim: { top: 0xa8ffd0, bottom: 0x1c6a4a, strength: 0.48, power: 2.1 }, aura: 0x6fffb0, aura2: 0xffe08a, drops: MONSTER_DROPS.grove_warden_boss },
  morgana_boss: { name: '잔월의 심판관 모르가나', model: 'morgana',""")

# ═══════════════════════════════════════════════════════════════
# 8) 버전 범프 v5.6.20 → v5.6.21
# ═══════════════════════════════════════════════════════════════
rep('V1_title', "<title>《JIU ONLINE》 3D · v5.6.20 · 태초의 섬</title>", "<title>《JIU ONLINE》 3D · v5.6.21 · 태초의 섬</title>")
rep('V2_badge', '<span class="hud-badge">3D · v5.6.20</span>', '<span class="hud-badge">3D · v5.6.21</span>')
rep('V3_kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.20</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.21</div>')

# ═══════════════════════════════════════════════════════════════
# 9) v5.6.21 검증 API
# ═══════════════════════════════════════════════════════════════
rep('A1_v5621_api',
    "  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)",
    """  /* ═════════════ v5.6.21 검증 API — 대륙 6맵 · 정식 아이콘 8종 · 성향 4색 패시브 · 원형 시야 · 발밑 링 제거 ═════════════ */
  A.v5621Rings = () => {
    let n = 0, glow = 0, pts = 0, auraU = 0;
    const scan = u => { if (!u || !u.auraGrp || !u.auraGrp.userData) return; const ud = u.auraGrp.userData; auraU++; if (ud.ring && ud.ring.visible && ud.ring.parent) n++; if (ud.glow && ud.glow.visible && ud.glow.parent) glow++; if (ud.pts && ud.pts.visible) pts++; };
    for (const u of partyUnits) scan(u);
    for (const u of (state.summonUnits || [])) scan(u);
    for (const e of enemies) if (!e.dying) scan(e);
    return { visibleRingMeshes: n, visibleGlowMeshes: glow, visibleSparkPoints: pts, auraUnits: auraU };
  };
  A.v5621 = () => {
    const D = CONT.maps[state.map] || null;
    const list = enemies.filter(e => !e.dying && !e._removed);
    const fieldBoss = list.filter(e => e.enemyDef && (e.enemyDef.boss || e.enemyDef.midBoss)).map(e => ({ kind: e.variant || e.kind, name: e.enemyDef.name, lv: e.enemyLvl, x: +e.x.toFixed(2), z: +e.z.toFixed(2), hp: Math.round(e.hp), hpMax: e.hpMax }));
    let navCells = null; try { navCells = (typeof NAV_W !== 'undefined' && typeof NAV_H !== 'undefined') ? (NAV_W * NAV_H) : null; } catch (e) {}
    return { version: 'v5.6.21', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
      map: state.map, mapKeys: CONT_KEYS.slice(),
      maps: CONT_KEYS.map(k => ({ key: k, name: CONT.maps[k].name, idx: CONT.maps[k].idx, cols: CONT.maps[k].cols, rows: CONT.maps[k].rows, zones: CONT.maps[k].zones.length,
        camps: CONT.maps[k].zones.reduce((a, z) => a + z.camps.length, 0), slots: CONT.maps[k].zones.reduce((a, z) => a + z.camps.reduce((b, c) => b + c.size, 0), 0),
        bosses: (CONT.maps[k].bosses || []).map(b => b.kind), safeZones: (CONT.maps[k].safeZones || []).map(s => s.id), fog: contFogRadius(k) })),
      tabs: Array.from(document.querySelectorAll('#mapSwitch .map-tab')).map(b => ({ map: b.dataset.map, text: b.innerText.replace(/\\s+/g, ' ').trim(), on: b.classList.contains('on') })),
      zone: state.zoneDef ? { id: state.zoneDef.id, name: state.zoneDef.name, lvMin: state.zoneDef.lvMin, lvMax: state.zoneDef.lvMax } : null,
      leader: A.debugLeaderUV(),
      dims: MAP_DIMS[state.map], mask: { w: MASK_W, h: MASK_H, rows: !!ISLAND_MASK_ROWS, navDS: NAV_DS, navClear: NAV_CLEAR, navReady: !!NAV_READY, navCells: navCells },
      spawner: { planKey: spawner.zoneId, camps: (spawner.camps || []).length, slots: (spawner.slots || []).length, total: spawner.total != null ? spawner.total : (spawner.slots || []).length, zoneCount: spawner.zoneCount || null },
      enemies: list.length, fieldBoss,
      safe: (TOWN_SAFE_ZONES[state.map] || []).map(s => s.id), safeNow: karinaUnit ? ((safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null) : null,
      portals: D ? (D.portals || []).map(p => ({ id: p.id, kind: p.kind || 'boundary', target: p.target || null, u: p.u, v: p.v, r: p.r })) : [],
      lastContPortal: state.lastContPortal || null, lastContArrive: state.lastContArrive || null, lastFade: state.lastFade || null,
      portalCd: +(state.contPortalCd || 0).toFixed(2), portalArmed: !!state.contPortalArmed,
      fog: contFogRadius(state.map), minimap: { vision: state.mmVision || null, dots: state.mmDots || 0 },
      iconVer: HERO_ICON_VER,
      icons: { soulSummon: HERO_ICONS.karina_soul_summon, soulHarvest: HERO_ICONS.karina_soul_harvest, flashBlade: HERO_ICONS.sword_flash_blade, immortalOath: HERO_ICONS.sword_immortal_oath, quiver: HERO_ICONS.quiver_leather, shieldDef: HERO_ICONS.passive_shield_def, shieldMagic: HERO_ICONS.passive_shield_magic, traitAura: HERO_ICONS.passive_trait_aura },
      rings: A.v5621Rings(),
      defsNew6: ['lighthouse_keeper', 'bugbear_warlord', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden_boss'].map(k => { const E = ENEMY_DEFS[k]; return E ? { key: k, name: E.name, model: E.model || k, lv: E.lv, hp: E.hp, atk: E.atk, boss: !!E.boss, midBoss: !!E.midBoss, tint: E.tint || null, grade: E.grade || null } : null; }),
      errors: (window.__errors || []).length, loopErrN: state.loopErrN || 0 };
  };
  A.v5621TeleportUV = (u, v) => {
    if (!karinaUnit) return null;
    let x = worldXFromBgU(Number(u)); let z = zFromBgV(Number(v)); if (z == null) z = 0;
    const cp = clampPosAt(x, z);
    placePartyAt(cp.x, cp.z);
    state.camX = karinaUnit.x; state.camZ = karinaUnit.z; snapCamToLeader(); updateCamera(0.25, 0.25);
    state.manualDest = null; state.contPortalArmed = false; state.contPortalCd = 0.6;
    state.zoneDef = currentZoneDef(); updateZoneUi(true);
    return { map: state.map, u: +worldToBgU(karinaUnit.x).toFixed(4), v: +(bgVFromZ(karinaUnit.z) || 0).toFixed(4), walk: ISLAND_MASK_ROWS ? islandMaskValueAt(karinaUnit.x, karinaUnit.z) : null, zone: state.zoneDef ? state.zoneDef.id : null, safe: (safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null, x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2) };
  };
  A.v5621TraitAura = (traitId, cid) => {
    if (traitId && TRAIT_BY[traitId]) { const c = compById(cid || 'karina'); if (c) { c.trait = traitId; recalcComp(c); saveNow(); updateHud(); } }
    const T = traitOf(karinaUnit ? karinaUnit.comp : null); const cfg = traitAuraCfg(T);
    return { trait: T && T.id, axis: T && T.axis, grade: T && T.grade, cls: cfg.cls, col: cfg.col };
  };
  A.v5621IconProbe = (cid) => {
    const c = compById(cid || 'karina'); if (!c) return null;
    const u = partyUnits.find(x => x.comp === c) || (state.summonUnits || []).find(x => x.comp === c) || null;
    const slots = heroSkillSlots(c, u).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, svg: !!s.svg, lol: s.lol || null, tip: s.tip }));
    let dom = [];
    try { dom = Array.from(document.querySelectorAll('#msSkillGrid .ms-q')).map(e => { const im = e.querySelector('img.ms-qic'); return { q: e.getAttribute('data-q'), kind: e.getAttribute('data-kind'), img: im ? im.getAttribute('src') : null, loaded: im ? (im.complete && im.naturalWidth > 0) : null, hasSvg: !!e.querySelector('.ks-ic'), hasLol: !!e.querySelector('.jiu-lol') }; }); } catch (e) {}
    return { cid: c.id, key: c.key, name: c.name, slots: slots, dom: dom, quiverIcon: gearIconName('subweapon', c.rarity, '낡은 가죽 화살통'), atlasQuiver: atlasIcon('quiver_leather') };
  };
  try { v56ExtendApi(A); } catch (e) { v56Err('v56api', e); }   // v5.6 확장 API (__JIU3D__.v56 등)""")

open(P, 'w', encoding='utf-8').write(s)
print('PATCHED', len(applied), 'edits; bytes', len(orig), '->', len(s))
