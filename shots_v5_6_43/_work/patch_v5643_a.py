#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 패치 A — 버전·마스크버전·SPAN 1:1·물약 무테 누끼·v90 스킬북 숨김·검성↔기사 스킬북 무손실 트랜잭션·검성 고유 액티브 MP58/35초·풀오토 탭이동 OFF·리더 이속."""
import io, os, sys, json

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:90]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ── 1) 버전 ────────────────────────────────────────────────────────────────
rep('title', '《JIU ONLINE》 3D · v5.6.42 · 태초의 섬</title>', '《JIU ONLINE》 3D · v5.6.43 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.42</span>', '<span class="hud-badge">3D · v5.6.43</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.42</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.43</div>')
rep('doctitle', "'《JIU ONLINE》 3D · v5.6.42 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.42 · ' + l",
    "'《JIU ONLINE》 3D · v5.6.43 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.43 · ' + l")
n_v = s.count('?v=5642')
s = s.replace('?v=5642', '?v=5643')
LOG.append(f'assetver ?v=5642->5643 x{n_v}')

# ── 2) MASK_SRC 버전 ──────────────────────────────────────────────────────
rep('mask.island', "island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5638', w: 4224, h: 2376 }",
    "island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5643', w: 4224, h: 2376 }")
rep('mask.bridge', "bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5639', w: 4224, h: 2376 }",
    "bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5643', w: 4224, h: 2376 }")
rep('mask.highway', "highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5634', w: 4224, h: 2376 }",
    "highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5643', w: 4224, h: 2376 }")

# ── 3) MAP SPAN 1:1 (캐릭터 스케일 0px · 큰 맵 SPAN 축소 → 픽셀 밀도 상승) ──
rep('span.bridge', "bridge:        { W: 27104, H: 15246, SPAN: 66, tiles: 121, cols: 11, rows: 11 }",
    "bridge:        { W: 27104, H: 15246, SPAN: 56, tiles: 121, cols: 11, rows: 11 }")
rep('span.cherry', "cherry_path:   { W: 27104, H: 15246, SPAN: 66, tiles: 121, cols: 11, rows: 11 }",
    "cherry_path:   { W: 27104, H: 15246, SPAN: 56, tiles: 121, cols: 11, rows: 11 }")
n36 = s.count('SPAN: 36, tiles: 36')
s = s.replace('SPAN: 36, tiles: 36', 'SPAN: 30, tiles: 36')
LOG.append(f'span.lumen/gear x{n36} 36->30')
n135 = s.count('SPAN: 13.5, tiles: 36')
s = s.replace('SPAN: 13.5, tiles: 36', 'SPAN: 11.5, tiles: 36')
LOG.append(f'span.spider x{n135} 13.5->11.5')

# ── 4) 물약 4종 무테 누끼 아이콘 ────────────────────────────────────────────
rep('potionIcon', """function potionIcon(kind) {
  const d = POTION_DEFS[kind]; if (!d) return '';
  return '<span class="lol-ic' + (d.gpot ? ' gpot' : '') + '" style="--c:' + d.col + ';--r:' + d.row + '" aria-hidden="true"></span>';
}""", """function potionIcon(kind) {
  const d = POTION_DEFS[kind]; if (!d) return '';
  /* v5.6.43 #84816 (2953): 물약 4종 무테 투명 누끼(256 webp) — 사각 아틀라스 배경 제거 */
  return '<img class="pot4-img" src="assets/icons/potion_' + kind + '_256.webp?v=5643" alt="" draggable="false" aria-hidden="true">';
}""")
rep('pot.site3', """'<span class="lol-ic' + (POTION_DEFS[s.pot] && POTION_DEFS[s.pot].gpot ? ' gpot' : '') + '" style="--c:' + POTION_DEFS[s.pot].col + ';--r:' + POTION_DEFS[s.pot].row + '"></span>'""", """potionIcon(s.pot)""")
rep('pot.site5', """const ic = (k === 'green') ? '<span class="lol-ic gpot"></span>' : '<span class="lol-ic" style="--c:' + d.col + ';--r:' + d.row + '"></span>';""", """const ic = potionIcon(k);""")
# v5643: 사이트별 정확 치환 (문자열 리터럴 경계 유지)
rep('pot.site1', """<span class="lol-ic' + (d.gpot ? ' gpot' : '') + '" style="--c:' + d.col + ';--r:' + d.row + '"></span></div>' +""", """' + potionIcon(k) + '</div>' +""", 2)
rep('pot.site4', """<span class="lol-ic' + (d.gpot ? ' gpot' : '') + '" style="--c:' + d.col + ';--r:' + d.row + '"></span></span>' +""", """' + potionIcon(d.key) + '</span>' +""")
rep('pot.site6', """<span class="lol-ic' + (df2.gpot ? ' gpot' : '') + '" style="--c:' + df2.col + ';--r:' + df2.row + '"></span>' + (on2""", """' + potionIcon(df2.key) + ' + (on2""")

# CSS
rep('pot.css', '#islandAlive,#islandLeaves{', '.pot4-img{width:100%;height:100%;max-width:100%;max-height:100%;object-fit:contain;display:block;pointer-events:none;filter:drop-shadow(0 0 4px rgba(255,214,140,.38))}\n#islandAlive,#islandLeaves{')

# ── 5) v90 합성 재료 스킬북 22종 숨김 (가방·[내 아이템]) ──────────────────────
rep('v90.bag', """    for (var ai = 0; ai < all.length; ai++) { var b = all[ai]; if (!b || V5631_BOOK_SKILL[b.id]) continue; var bc = v5631BookCount(b.id); if (bc > 0) legacy.push({ name: b.name, grade: b.grade, count: bc }); }""",
    """    for (var ai = 0; ai < all.length; ai++) { var b = all[ai]; if (true) continue; var bc = v5631BookCount(b.id); if (bc > 0) legacy.push({ name: b.name, grade: b.grade, count: bc }); }   /* v5.6.43 #84917: v90 합성 재료 스킬북 숨김 */""")
rep('v90.entries', """      if (!b || V5631_BOOK_SKILL[b.id]) continue;
      const cnt = v5631BookCount(b.id); if (cnt <= 0) continue;""", """      if (true) continue;   /* v5.6.43 #84917: v90 합성 재료 스킬북 가방 목록에서 숨김 */
      const cnt = v5631BookCount(b.id); if (cnt <= 0) continue;""")

# ── 6) 검성 ↔ 기사·검사 스킬북 통일 + 무손실 트랜잭션 (#85415) ───────────────
rep('cls.saint', """function v5631ClassOf(c) {
  if (!c) return null;
  var k = c.key;
  if (k === 'karina') return '마법사';   /* v5.6.41 #83552: 네크로맨서 → 마법사 통합 (5대 직업) */""",
    """function v5631ClassOf(c) {
  if (!c) return null;
  var k = c.key;
  if (k === 'karina') return '마법사';   /* v5.6.41 #83552: 네크로맨서 → 마법사 통합 (5대 직업) */
  if (k === 'sword_saint_v4') return '기사·검사';   /* v5.6.43 #85415: 검성 = 기사·검사 계열 통일 (스킬북 100% 습득·장착·발동) */""")

rep('ks.already', """    var rr = null; try { rr = KS.learnFromBook(ksState, c.id, bookId, c); } catch (e3) { rr = { ok: false, reason: 'err' }; }
    if (rr && rr.ok) {
      try { CS.synth.removeBook(bookId, 1); } catch (e4) {}""",
    """    var rr = null; try { rr = KS.learnFromBook(ksState, c.id, bookId, c); } catch (e3) { rr = { ok: false, reason: 'err' }; }
    /* v5.6.43 #85415: 이미 습득(already)이면 스킬북을 절대 차감하지 않는다 */
    if (rr && rr.ok && rr.already) {
      try { toast('이미 습득한 스킬입니다 — 스킬북 유지', ''); } catch (e3a) {}
      return { ok: false, reason: 'already_learned', skillId: rr.skillId, bookId: bookId };
    }
    if (rr && rr.ok) {
      var _had = false; try { _had = (CS.synth.bookCount(bookId) >= 1); } catch (e3b) { _had = false; }
      if (!_had) { try { toast('스킬북이 없습니다', ''); } catch (e3c) {} return { ok: false, reason: 'no_book' }; }
      if (!(KS.hasSkill && KS.hasSkill(ksState, c.id, rr.skillId))) { try { toast('습득 실패 — 스킬북 반환', ''); } catch (e3d) {} return { ok: false, reason: 'learn_verify_failed' }; }
      try { CS.synth.removeBook(bookId, 1); } catch (e4) {}""")

rep('shared.atomic', """  var m = v5631SkillMap(true);
  if (!m[c.id]) m[c.id] = {};
  m[c.id][sk.id] = true;
  try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e18) {}
  try { if (typeof recalcComp === 'function') recalcComp(c); } catch (e19) {}""",
    """  var m = v5631SkillMap(true);
  if (!m[c.id]) m[c.id] = {};
  m[c.id][sk.id] = true;
  try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e18) {}
  /* v5.6.43 #85415: 무손실 트랜잭션 — 습득 결과(맵·시전 목록)가 실제로 확인되기 전에는 스킬북을 차감하지 않는다 */
  var _learnedOk = false, _defsOk = false;
  try { _learnedOk = v5631LearnedSharedList(c).some(function (x) { return x.id === sk.id; }); } catch (e18a) {}
  try { _defsOk = (skillDefsOf(c) || []).some(function (x) { return x.id === sk.id; }); } catch (e18b) {}
  if (!_learnedOk || !_defsOk) {
    try { delete m[c.id][sk.id]; } catch (e18c) {}
    try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e18d) {}
    try { toast('습득 실패 — 스킬북 반환 (' + c.name + ' · ' + sk.name + ')', ''); } catch (e18e) {}
    return { ok: false, reason: 'learn_verify_failed', skillId: sk.id, bookId: bookId };
  }
  var _rm = null; try { _rm = CS.synth.removeBook(bookId, 1); } catch (e17) { _rm = null; }
  if (_rm === false || _rm === 0 || _rm === null) {
    try { delete m[c.id][sk.id]; } catch (e17a) {}
    try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e17b) {}
    try { toast('스킬북 차감 실패 — 습득 취소', ''); } catch (e17c) {}
    return { ok: false, reason: 'no_book', bookId: bookId };
  }
  try { if (typeof recalcComp === 'function') recalcComp(c); } catch (e19) {}""")
rep('shared.oldremove', """  try { CS.synth.removeBook(bookId, 1); } catch (e17) { return { ok: false, reason: 'no_book' }; }
""", "", 0) if False else None

# heroLearnBookSkill: 차감 → 기록 순서 교체 (기록 성공 후 차감)
rep('hero.atomic', """  try { CS.synth.removeBook(bookId, 1); } catch (e) {}
  if (!save.heroSkills || typeof save.heroSkills !== 'object') save.heroSkills = {};
  if (!save.heroSkills[c.id]) save.heroSkills[c.id] = {};
  save.heroSkills[c.id][d.id] = true;
  try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e) {}""",
    """  if (!save.heroSkills || typeof save.heroSkills !== 'object') save.heroSkills = {};
  if (!save.heroSkills[c.id]) save.heroSkills[c.id] = {};
  save.heroSkills[c.id][d.id] = true;
  if (!heroLearnedSkill(c, d.id)) { try { toast('습득 실패 — 스킬북 반환', ''); } catch (e0a) {} return { ok: false, reason: 'learn_verify_failed' }; }
  var _rmh = null; try { _rmh = CS.synth.removeBook(bookId, 1); } catch (e) { _rmh = null; }
  if (_rmh === false || _rmh === 0 || _rmh === null) { try { delete save.heroSkills[c.id][d.id]; } catch (e0b) {} return { ok: false, reason: 'no_book' }; }
  try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e) {}""")

# gskLearn → 단일 진입점 v5631Learn
old_gsk_start = "  function gskLearn(c, bookId, slotIdx) {\n    if (!c || !bookId) return { ok: false, reason: 'bad' };"
i0 = s.find(old_gsk_start)
i1 = s.find("  /* ───────────────────────────── 6) 기존 휠 함수 덮어쓰기", i0)
if i0 < 0 or i1 < 0: raise SystemExit('gskLearn block not found')
s = s[:i0] + """  function gskLearn(c, bookId, slotIdx) {
    if (!c || !bookId) return { ok: false, reason: 'bad' };
    /* v5.6.43 #85415: 장비·스킬 휠 [배우기] 도 v5631Learn 단일 진입점 — 검성=기사·검사 통일 + 무손실 트랜잭션 */
    var r = null; try { r = v5631Learn(c, bookId); } catch (e) { r = { ok: false, reason: 'err' }; }
    if (r && r.ok) { try { recalcComp(c); } catch (e1) {} try { saveNow(); updateHud(); updateMiniStatus(); } catch (e2) {} }
    return r || { ok: false };
  }

""" + s[i1:]
LOG.append('gskLearn unified')

# 검성 잠금 슬롯(ss_judgment_drop/ss_fate_cut) 도 공용 기사·검사 스킬이 채운다
rep('fillslots', """    if (s.id.indexOf('book') === 0) return true;
    if (c.key === 'karina' && (s.id === 'necro_grasp_of_dead' || s.id === 'necro_wraith_burst' || s.id === 'necro_soul_monarch')) return true;""",
    """    if (s.id.indexOf('book') === 0) return true;
    if (c.key === 'sword_saint_v4' && (s.id === 'ss_judgment_drop' || s.id === 'ss_fate_cut')) return true;   /* v5.6.43 #85415: 검성도 공용 기사·검사 스킬을 슬롯에 장착 */
    if (c.key === 'karina' && (s.id === 'necro_grasp_of_dead' || s.id === 'necro_wraith_burst' || s.id === 'necro_soul_monarch')) return true;""")

# ── 7) 검성 고유 액티브 「십검 일제 파열」 MP 58 · 쿨 35초 (#84769·#84802·#85329) ──
rep('unique.saint', """  { id: 'bella_meteor', name: '홍염의 운석 낙하', tier: 'unique', owner: 'bella',""",
    """  /* v5.6.43 #84769/#84802/#85329: 검성 고유 액티브 정식 등록 — MP 58 · 쿨 35초 (소환 없음 보정) · 4.60× / 스플래시 3.45× */
  { id: 'sword_ten_rupture', name: '십검 일제 파열', tier: 'unique', owner: 'sword_saint_v4', ownerName: '검성 · 히든', jobText: '기사·검사', icon: HERO_ICONS.blade_holy_slash, mp: 58, cdSec: 35, passive: false, mult: 4.60, splash: 3.45,
    desc: '검상 1→10줄 가속 후 정적 → 10줄 동시 백열 파열 + 황금빛 재 (2.60wu · 4.60× / 스플래시 3.45×) · MP 58 · 쿨타임 35초' },
  { id: 'bella_meteor', name: '홍염의 운석 낙하', tier: 'unique', owner: 'bella',""")
rep('slot.saint', """      out.push({ id: 'ss_flash_blade', name: '성광 베기', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.blade_holy_slash, color: '#4aa2ff', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '성광 베기 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });""",
    """      out.push({ id: 'ss_flash_blade', name: '십검 일제 파열', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.blade_holy_slash, color: '#ffd25a', cd: cd0, cdMax: 35, ready: cd0 <= 0.05, mp: 58,
        tip: '십검 일제 파열 — 고유 액티브 · MP 58 · 쿨타임 35초' + (cd0 > 0.05 ? ' · 남은 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });""")
rep('cast.1', """      if (d.id === 'main') {
        if (u.skillCd <= 0 && u.mp >= c.skillCost) { sk = d; break; }
      } else if (KS && ksState && KS.getSkill(d.id)) {""",
    """      if (d.id === 'main') {
        const _mmp = (c.key === 'sword_saint_v4') ? 58 : c.skillCost;   /* v5.6.43: 검성 고유 액티브 MP 58 */
        if (u.skillCd <= 0 && u.mp >= _mmp) { sk = d; break; }
      } else if (KS && ksState && KS.getSkill(d.id)) {""")
rep('cast.2', """  } else if (sk && u.skillCd <= 0 && u.mp >= c.skillCost) {
    u.castSkill = true; u.castSkillId = sk.id; u.skillName = sk.name; u.skillLabelPending = true;
    u.mp -= c.skillCost;
    u.skillCd = ((u.isLeader ? 10.0 : 9.0) / GRADES[c.grade].aspd) * (1 - (c.cdReduce || 0));   // v5.0 정식 스킬 쿨타임 (카리나 히든 8.00초) · v5.6.29 참모/군사 오라""",
    """  } else if (sk && u.skillCd <= 0 && u.mp >= ((c.key === 'sword_saint_v4') ? 58 : c.skillCost)) {
    u.castSkill = true; u.castSkillId = sk.id; u.skillName = (c.key === 'sword_saint_v4') ? '십검 일제 파열' : sk.name; u.skillLabelPending = true;
    u.mp -= ((c.key === 'sword_saint_v4') ? 58 : c.skillCost);
    u.skillCd = (c.key === 'sword_saint_v4') ? (35 * (1 - (c.cdReduce || 0))) : (((u.isLeader ? 10.0 : 9.0) / GRADES[c.grade].aspd) * (1 - (c.cdReduce || 0)));   // v5.6.43: 검성 고유 액티브 쿨 35초 · 그 외 v5.0 공식""")
rep('defs.saint', """  if (KS && ksState && KS.isKnightOrSwordsman(c)) {
    const act = KS.learnedActivesFor(c, ksState, c.id, Date.now());
    if (act.length) return act.map(d => ({ id: d.id, name: d.name, mp: d.mp }));
  }""",
    """  if (KS && ksState && KS.isKnightOrSwordsman(c)) {
    const act = KS.learnedActivesFor(c, ksState, c.id, Date.now());
    if (act.length) {
      const _lst = act.map(d => ({ id: d.id, name: d.name, mp: d.mp }));
      if (c.key === 'sword_saint_v4') _lst.unshift({ id: 'main', name: '십검 일제 파열', mp: 58 });   /* v5.6.43: 검성 고유 액티브는 KS 스킬 학습 뒤에도 유지 */
      return _lst;
    }
  }""")
# 장비·스킬 휠: 선택 영웅 본인 고유 스킬 최상단 고정
rep('codex.mine', """    var list = tr === 'unique' ? V5631_UNIQUES : V5631_SKILLS.filter(function (s) { return s.tier === tr && (!mineOnly || v5631CanUseClass(c, s)); });""",
    """    var list = tr === 'unique' ? V5631_UNIQUES.slice().sort(function (a, b) { return ((b.owner === (c && c.key)) ? 1 : 0) - ((a.owner === (c && c.key)) ? 1 : 0); }) : V5631_SKILLS.filter(function (s) { return s.tier === tr && (!mineOnly || v5631CanUseClass(c, s)); });   /* v5.6.43 #85329: 선택 영웅 본인 고유 스킬 최상단 고정 */""")

# ── 8) 리더 우선 이속 + 완전 풀오토(탭 수동이동 OFF) ─────────────────────────
rep('move.leader', "const MOVE_SPD = { leaderManual: 1.38, leaderAuto: 1.28, companionChase: 1.31, companionFollow: 1.55 };",
    "const MOVE_SPD = { leaderManual: 1.38, leaderAuto: 1.42, companionChase: 1.31, companionFollow: 1.55 };   /* v5.6.43 #85241: leaderAuto 1.28→1.42 (리더 우선 · 동료 추월 금지) */")
rep('tap.off', """    // v4.4a: 몬스터 직접 지정이 먼저 — 아니면 탭 지점으로 걸어감 (AUTO는 도착까지 가로채지 않음)
    const pe = findEnemyAtScreen(e.clientX, e.clientY);
    if (pe && karinaUnit && karinaUnit.alive) {
      karinaUnit.target = pe;
      state.manualDest = null; state.manualT = 0;
      toast('🎯 ' + (pe.enemyDef ? pe.enemyDef.name : pe.kind) + ' 지정', 'gold');
      unlockAudio();
      return;
    }
    const g = raycastGround(e.clientX, e.clientY);
    if (g) setManualDest(g.x, g.z);
  }""",
    """    /* v5.6.43 #85070/#85079: 완전 풀오토 잠금 — 화면 탭 수동 이동(tap-to-move)·몹 직접 지정 OFF.
       플레이어 개입은 ① 위험 시 귀환(↓ 스와이프 · [귀환]) ② 여정 목적지 선택 ③ AUTO 4방향 스와이프뿐. */
    unlockAudio();
  }""")

# ── 9) NS: 검성 고유 슬롯 표기 (v5631 슬롯 팁) ─────────────────────────────
io.open(P, 'w', encoding='utf-8').write(s)
print('OK', len(LOG), LOG)
json.dump(LOG, open(os.path.dirname(os.path.abspath(__file__)) + '/patch_v5643_a.json', 'w'), ensure_ascii=False, indent=1)
