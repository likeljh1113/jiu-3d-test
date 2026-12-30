#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.18 패치 B — 2650 미니 HUD 렌더 · 2×2 스킬 4칸 · 5종 아이콘 실연결 · 세이렌 분신 50:50 · 내장 패시브 (0 크레딧)"""
import sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
changes = []

def rep(old, new, label='', count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n} :: {old[:160]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ═══════════════════════════ 1. 영웅 액티브 스킬 레지스트리 (SKILL_NAME 뒤) ═══════════════════════════
ANCHOR_SKILLNAME = "  lancer_common_m: '관통 찌르기', lancer_uncommon_f: '회오리 창', lancer_rare_m: '파천 창격', assassin_common_f: '그림자 비수', assassin_uncommon_m: '연환 단검', assassin_rare_f: '그림자 검무' };"
REGISTRY = ANCHOR_SKILLNAME + r'''
/* ═════════════ v5.6.18 (#66534 · #66561 · #66565 · #66629 · #66653 · #66693) — 영웅 액티브 4칸 = 전용(고유) 1 + 스킬북 3 · 게임사급 아이콘 5종 (?v=5618) ═════════════
   · 5종 아이콘(art_20261230_seiren_primordial_icons/icons → assets/icons/) 실연결 + ?v=5618 캐시 버스팅
   · 세이렌: [0] 그림자 분신(전용 액티브) + [1~3] 스킬북(난무·암살·비기 ← book_twin · book_shadow · book_shadow_raise)
   · 그림자 분신 = 50:50 랜덤 1기(본체 70% 능력치) vs 2기(각 40% 능력치) · 재소환 15초 · 내장 패시브: 활성 분신 1기당 본체 공격력 +1 */
const HERO_ICON_VER = '5618';
const HERO_ICONS = {
  primordial: 'assets/icons/icon_primordial_passive.webp?v=' + HERO_ICON_VER,
  seiren_flurry: 'assets/icons/icon_seiren_01_flurry.webp?v=' + HERO_ICON_VER,
  seiren_clone: 'assets/icons/icon_seiren_02_clone.webp?v=' + HERO_ICON_VER,
  seiren_assassinate: 'assets/icons/icon_seiren_03_assassinate.webp?v=' + HERO_ICON_VER,
  seiren_ultimate: 'assets/icons/icon_seiren_04_ultimate.webp?v=' + HERO_ICON_VER,
};
const HERO_ACTIVE_SKILLS = {
  seiren_clone: { id: 'seiren_clone', key: 'seiren', slot: 0, unique: true, name: '그림자 분신', icon: HERO_ICONS.seiren_clone, mp: 8, cdMs: 15000, color: '#8b5cf6', kind: 'summon', mult: 1.0,
    desc: '50% : 50% 랜덤 소환 — 1기(본체 70% 능력치) 또는 2기(각 40% 능력치) · 재소환 15초 · 내장 패시브: 활성 분신 1기당 본체 공격력 +1' },
  seiren_flurry: { id: 'seiren_flurry', key: 'seiren', slot: 1, bookId: 'book_twin', bookName: '쌍검 난무 스킬북', name: '그림자 난무', icon: HERO_ICONS.seiren_flurry, mp: 5, cdMs: 8000, color: '#4aa2ff', kind: 'flurry', mult: 1.55,
    desc: '분신 2기 돌진 + 추가 2연격' },
  seiren_assassinate: { id: 'seiren_assassinate', key: 'seiren', slot: 2, bookId: 'book_shadow', bookName: '그림자 습격 스킬북', name: '그림자 암살', icon: HERO_ICONS.seiren_assassinate, mp: 8, cdMs: 12000, color: '#ff4d57', kind: 'assassinate', mult: 2.15,
    desc: '그림자 비수 관통 — 정면 강타' },
  seiren_ultimate: { id: 'seiren_ultimate', key: 'seiren', slot: 3, bookId: 'book_shadow_raise', bookName: '그림자 소환 스킬북', name: '그림자 비기', icon: HERO_ICONS.seiren_ultimate, mp: 14, cdMs: 18000, color: '#c07cff', kind: 'ultimate', mult: 2.8,
    desc: '그림자 군주 강림 — 광역 폭발' },
};
const HERO_SKILL_ORDER = { seiren: ['seiren_clone', 'seiren_flurry', 'seiren_assassinate', 'seiren_ultimate'] };
function heroActiveOf(c, id) { const d = HERO_ACTIVE_SKILLS[id] || null; return (d && c && c.key === d.key) ? d : null; }
function heroBookSkillOf(c, bookId) {
  if (!c) return null;
  for (const id in HERO_ACTIVE_SKILLS) { const d = HERO_ACTIVE_SKILLS[id]; if (d.key === c.key && d.bookId === bookId) return d; }
  return null;
}
function heroLearnedSkill(c, id) {
  const d = HERO_ACTIVE_SKILLS[id]; if (!d || !c || c.key !== d.key) return false;
  if (d.unique) return true;
  const m = save && save.heroSkills ? save.heroSkills[c.id] : null;
  return !!(m && m[id]);
}
function heroLearnBookSkill(c, bookId) {
  if (!c || !save) return { ok: false, reason: 'no_comp' };
  const d = heroBookSkillOf(c, bookId); if (!d) return { ok: false, reason: 'not_hero_book' };
  if (heroLearnedSkill(c, d.id)) return { ok: false, reason: 'already_learned' };
  let have = 0;
  try { have = (typeof CS !== 'undefined' && CS && CS.synth) ? CS.synth.bookCount(bookId) : 0; } catch (e) { have = 0; }
  if (have < 1) return { ok: false, reason: 'no_book' };
  try { CS.synth.removeBook(bookId, 1); } catch (e) {}
  if (!save.heroSkills || typeof save.heroSkills !== 'object') save.heroSkills = {};
  if (!save.heroSkills[c.id]) save.heroSkills[c.id] = {};
  save.heroSkills[c.id][d.id] = true;
  try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e) {}
  saveNow(); updateHud();
  return { ok: true, id: d.id, name: d.name, cid: c.id, bookId: bookId, left: Math.max(0, have - 1) };
}
function seirenCloneAliveCount() { return (typeof shadowState !== 'undefined' && shadowState && shadowState.perms) ? shadowState.perms.filter(x => x && x.alive).length : 0; }
function seirenCloneAtkBonus() { return (typeof karinaUnit !== 'undefined' && karinaUnit && karinaUnit.comp && karinaUnit.comp.key === 'seiren') ? seirenCloneAliveCount() : 0; }
/* 2×2 미니 스킬 4칸 데이터 — [0] 전용 1 + [1~3] 스킬북 3 (미습득 잠금 · 실시간 쿨타임) */
function heroSkillSlots(c, u) {
  if (!c) return [];
  const out = [];
  if (KS && ksState && KS.isKnightOrSwordsman(c)) {
    const all = KS.allActivesFor(c, ksState, c.id, Date.now()) || [];
    for (const a of all.slice(0, 4)) out.push({ id: a.id, name: a.name, kind: a.learned ? (a.ready ? 'ready' : 'used') : 'locked', svg: KS.iconSvg(a.iconId), color: a.color,
      cd: a.learned ? (a.cooldownRemainMs / 1000) : 0, cdMax: a.cdSec, ready: !!a.ready, mp: a.mp,
      tip: a.learned ? (a.name + ' — MP ' + a.mp + ' · 쿨타임 ' + a.cdSec + '초' + (a.cooldownRemainMs > 0 ? ' · 남은 ' + Math.ceil(a.cooldownRemainMs / 1000) + '초' : ' · 준비 완료')) : ('미습득 스킬북 — ' + (a.gradeName || '') + ' 「' + a.name + '」') });
    return out;
  }
  const ids = HERO_SKILL_ORDER[c.key];
  if (ids && ids.length) {
    for (const id of ids) {
      const d = HERO_ACTIVE_SKILLS[id];
      const learned = heroLearnedSkill(c, id);
      if (learned) {
        let cd = 0, active = false;
        if (id === 'seiren_clone') { cd = shadowState.respawnT > 0 ? shadowState.respawnT : 0; active = seirenCloneAliveCount() > 0; }
        else { cd = (u && u.heroCd && u.heroCd[id]) || 0; }
        const cdMax = d.cdMs / 1000;
        const ready = cd <= 0.05;
        let tip;
        if (id === 'seiren_clone') {
          const n = seirenCloneAliveCount();
          tip = d.name + ' — ' + d.desc + (n > 0 ? ' · 현재 ' + n + '기 활동 중' : (cd > 0 ? ' · 재소환 ' + Math.ceil(cd) + '초' : ' · 소환 준비'));
        } else tip = d.name + ' — MP ' + d.mp + ' · 쿨타임 ' + cdMax + '초' + (cd > 0.05 ? ' · 남은 ' + Math.ceil(cd) + '초' : ' · 준비 완료');
        out.push({ id: d.id, name: d.name, kind: active ? 'active' : (ready ? 'ready' : 'used'), icon: d.icon, color: d.color, cd: (id === 'seiren_clone' ? cd : cd), cdMax: cdMax, ready: ready, mp: d.mp, tip: tip });
      } else {
        out.push({ id: d.id, name: d.name, kind: 'locked', icon: d.icon, color: d.color, cd: 0, cdMax: d.cdMs / 1000, ready: false, mp: d.mp,
          tip: '스킬북 슬롯 — 「' + d.bookName + '」 습득 시 개방 (' + d.name + ')' });
      }
    }
    return out;
  }
  /* 그 외 영웅: [0] 전용 스킬 1칸 + 스킬북 슬롯 3칸(잠금) */
  const skIcon = MS_SKILL_ICON[c.key] || 'strike';
  const skName = (SKILL_NAME && SKILL_NAME[c.key]) || '기본 스킬';
  const cd = Math.max(0, (u && u.skillCd) || 0);
  const cdMax = Math.max(0.5, (((u && u.isLeader) ? 10.0 : 9.0) / ((GRADES[c.grade] || GRADES.common).aspd || 1)));
  const mp = c.skillCost != null ? c.skillCost : 20;
  out.push({ id: 'main', name: skName, kind: cd > 0.05 ? 'used' : 'ready', lol: skIcon, color: (GRADES[c.grade] || {}).color || '#c89b3c', cd: cd, cdMax: cdMax, ready: cd <= 0.05, mp: mp,
    tip: skName + ' — MP ' + mp + (cd > 0.05 ? ' · 쿨타임 ' + cd.toFixed(1) + '초' : ' · 준비 완료') });
  const mk = motionClassOf(c.key);
  const lockSet = MS_LOCKED_ICONS[mk === 'mage' ? 'mage' : (mk === 'archer' ? 'archer' : 'melee')];
  for (let i = 0; i < 3; i++) out.push({ id: 'book' + (i + 1), name: '스킬북 슬롯', kind: 'locked', lol: lockSet[i], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 스킬북을 습득하면 개방됩니다' });
  return out;
}'''
rep(ANCHOR_SKILLNAME, REGISTRY, 'hero-registry')

# ═══════════════════════════ 2. save.heroSkills 초기화 (새 localStorage 키 0) ═══════════════════════════
rep("  s.skillBooks = Number.isFinite(s.skillBooks) ? Math.max(0, Math.floor(s.skillBooks)) : 0;",
    "  s.skillBooks = Number.isFinite(s.skillBooks) ? Math.max(0, Math.floor(s.skillBooks)) : 0;\n  /* v5.6.18 (#66629 · #66653): 영웅 스킬북 학습 기록 (서브 객체 1개 · 새 localStorage 키 0) */\n  if (!s.heroSkills || typeof s.heroSkills !== 'object' || Array.isArray(s.heroSkills)) s.heroSkills = {};",
    'save-heroSkills')

# ═══════════════════════════ 3. skillDefsOf — 세이렌 4칸 (전용 + 학습된 스킬북) ═══════════════════════════
rep("""  if (KS && ksState && KS.isKnightOrSwordsman(c)) {
    const act = KS.learnedActivesFor(c, ksState, c.id, Date.now());
    if (act.length) return act.map(d => ({ id: d.id, name: d.name, mp: d.mp }));
  }
  const base = [{ id: 'main', name: SKILL_NAME[c.key] || '기본 스킬', mp: c.skillCost != null ? c.skillCost : 20 }];""",
"""  if (KS && ksState && KS.isKnightOrSwordsman(c)) {
    const act = KS.learnedActivesFor(c, ksState, c.id, Date.now());
    if (act.length) return act.map(d => ({ id: d.id, name: d.name, mp: d.mp }));
  }
  /* v5.6.18 (#66629 · #66693): 전용 액티브 1 + 스킬북으로 배우는 슬롯 3 = 총 4칸 (세이렌) */
  { const hids = HERO_SKILL_ORDER[c.key];
    if (hids && hids.length) {
      const out = [];
      for (const id of hids) { const d = HERO_ACTIVE_SKILLS[id]; if (d && heroLearnedSkill(c, id)) out.push({ id: d.id, name: d.name, mp: d.mp }); }
      return out;
    } }
  const base = [{ id: 'main', name: SKILL_NAME[c.key] || '기본 스킬', mp: c.skillCost != null ? c.skillCost : 20 }];""", 'skillDefsOf')

# ═══════════════════════════ 4. triggerAllyAttack — 영웅 액티브 발동 (MP · 쿨타임) ═══════════════════════════
rep("""  let sk = null, knightCast = null;
  if (target) {
    const cfg = skillCfgOf(c);
    for (const d of skillOrderedDefs(c)) {
      if (!cfg.on[d.id]) continue;
      if (d.id === 'main') {
        if (u.skillCd <= 0 && u.mp >= c.skillCost) { sk = d; break; }
      } else if (KS && ksState && KS.getSkill(d.id)) {
        const _now = Date.now();
        const _yaw = Math.atan2(target.x - u.x, target.z - u.z);
        const _cr = KS.cast(ksState, { cid: c.id, comp: c, skillId: d.id, mp: u.mp, x: u.x, z: u.z, yaw: _yaw, target: { x: target.x, z: target.z }, enemies: enemies, now: _now });
        if (_cr.ok) { knightCast = _cr; sk = d; u.mp = _cr.mpAfter; u.skillCd = 0.15; break; }
      }
    }
  }
  u.knightCast = knightCast;
  if (knightCast) {
    u.castSkill = true; u.castSkillId = knightCast.skillId; u.skillName = knightCast.name; u.skillLabelPending = true;
  } else if (sk && u.skillCd <= 0 && u.mp >= c.skillCost) {""",
"""  let sk = null, knightCast = null, heroActive = null;
  u.castHeroSkill = null;
  if (target) {
    const cfg = skillCfgOf(c);
    for (const d of skillOrderedDefs(c)) {
      if (!cfg.on[d.id]) continue;
      if (d.id === 'main') {
        if (u.skillCd <= 0 && u.mp >= c.skillCost) { sk = d; break; }
      } else if (KS && ksState && KS.getSkill(d.id)) {
        const _now = Date.now();
        const _yaw = Math.atan2(target.x - u.x, target.z - u.z);
        const _cr = KS.cast(ksState, { cid: c.id, comp: c, skillId: d.id, mp: u.mp, x: u.x, z: u.z, yaw: _yaw, target: { x: target.x, z: target.z }, enemies: enemies, now: _now });
        if (_cr.ok) { knightCast = _cr; sk = d; u.mp = _cr.mpAfter; u.skillCd = 0.15; break; }
      } else if (HERO_ACTIVE_SKILLS[d.id]) {
        /* v5.6.18: 세이렌 전용 액티브 — 스킬별 쿨타임(heroCd) · MP 소모 · 전용 VFX */
        const hs = HERO_ACTIVE_SKILLS[d.id];
        if (!u.heroCd) u.heroCd = {};
        if ((u.heroCd[d.id] || 0) > 0) continue;
        if (d.id === 'seiren_clone') { if (seirenCloneAliveCount() > 0 || shadowState.respawnT > 0) continue; }
        if (u.mp < hs.mp) continue;
        u.heroCd[d.id] = hs.cdMs / 1000;
        u.mp -= hs.mp;
        sk = d; heroActive = hs; break;
      }
    }
  }
  u.knightCast = knightCast;
  if (knightCast) {
    u.castSkill = true; u.castSkillId = knightCast.skillId; u.skillName = knightCast.name; u.skillLabelPending = true;
  } else if (sk && heroActive) {
    u.castSkill = true; u.castSkillId = heroActive.id; u.skillName = heroActive.name; u.skillLabelPending = true; u.castHeroSkill = heroActive.id;
  } else if (sk && u.skillCd <= 0 && u.mp >= c.skillCost) {""", 'triggerAllyAttack')

# ═══════════════════════════ 5. heroCd 틱 (2곳) ═══════════════════════════
rep("  u.atkT -= dt; u.skillCd -= dt;",
    "  u.atkT -= dt; u.skillCd -= dt;\n  if (u.heroCd) for (const _hk in u.heroCd) if (u.heroCd[_hk] > 0) u.heroCd[_hk] = Math.max(0, u.heroCd[_hk] - dt);",
    'heroCd-tick', count=2)

# ═══════════════════════════ 6. dealAllyHit — 분신 패시브 +1 · 스킬별 분기 ═══════════════════════════
rep("""  let dmgBase = isSkill ? c.skillPow * (dmgScale || 1) : c.atk;
  if (aw) dmgBase *= 1.2;""",
"""  let dmgBase = isSkill ? c.skillPow * (dmgScale || 1) : c.atk;
  if (c.key === 'seiren' && u === karinaUnit) dmgBase += seirenCloneAtkBonus();   // v5.6.18 (#66693): 내장 패시브 — 활성 분신 1기당 본체 공격력 +1 (1기 +1 / 2기 +2)
  if (aw) dmgBase *= 1.2;""", 'dealAllyHit-dmgBase')

rep("""    if (u.skillLabelPending) {
      u.skillLabelPending = false;
      const nm = u.skillName || (skillFirstUsable(c) || {}).name || SKILL_NAME[c.key] || '스킬';
      const uh = MODELS[u.kind].nativeH * uBase(u);
      spawnFloater(u.x, uh + 0.30, u.z, nm + '!', 'skillname', GRADES[c.grade].color, 6000 + (u.id || 0));
    }
    spawnSkillVfx(u, e, c, hitY);   // v5.6.11: 스킬 AoE 링·아크·코어·불티를 한 곳에서 1겹으로 통일 (중복 링·버스트 제거)
    if (c.key === 'karina') {""",
"""    const _hs = (u.castHeroSkill && HERO_ACTIVE_SKILLS[u.castHeroSkill]) || null;
    if (u.skillLabelPending) {
      u.skillLabelPending = false;
      const nm = u.skillName || (skillFirstUsable(c) || {}).name || SKILL_NAME[c.key] || '스킬';
      const uh = MODELS[u.kind].nativeH * uBase(u);
      spawnFloater(u.x, uh + 0.30, u.z, nm + '!', 'skillname', _hs ? _hs.color : GRADES[c.grade].color, 6000 + (u.id || 0));
    }
    if (_hs) spawnHeroSkillVfx(u, e, c, hitY, _hs);   // v5.6.18 (2645 · #66373): 고대비 스킬별 VFX (어두운 외곽 실루엣 + 고채도 코어 + 바닥 룬 파동 + 스파크)
    else spawnSkillVfx(u, e, c, hitY);   // v5.6.11: 스킬 AoE 링·아크·코어·불티를 한 곳에서 1겹으로 통일 (중복 링·버스트 제거)
    if (_hs && _hs.kind === 'summon') seirenCloneCastSummon();
    if (c.key === 'karina') {""", 'dealAllyHit-vfx')

rep("""    } else if (c.key === 'seiren') {
      /* v5.4: 그림자 난무 — 분신 2기 돌진·잔상 소멸 연출 + 추가 2회 타격 */
      seirenShadowRush(e);
      for (let i = 0; i < 2; i++) {
        if (e.dying || e.hp <= 0) break;
        const extra = Math.max(1, Math.round(c.skillPow * 0.45 * rand(0.9, 1.1)));
        ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, e.hp)));
        e.hp -= extra;
        spawnFloater(e.x + rand(-0.1, 0.1), hitY + 0.08 * (i + 1), e.z, String(extra), 'skill', gradeColor, e.id);
      }
    } else if (c.key === 'sword_saint_v4') {""",
"""    } else if (c.key === 'seiren') {
      /* v5.6.18: 세이렌 4종 액티브 — 그림자 분신(소환) · 난무 · 암살 · 비기 (스킬별 실제 이름 + MP + 전용 효과) */
      if (_hs) {
        if (_hs.kind === 'flurry') {
          seirenShadowRush(e);
          for (let i = 0; i < 2; i++) {
            if (e.dying || e.hp <= 0) break;
            const extra = Math.max(1, Math.round(c.skillPow * 0.45 * rand(0.9, 1.1)));
            ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, e.hp)));
            e.hp -= extra;
            spawnFloater(e.x + rand(-0.1, 0.1), hitY + 0.08 * (i + 1), e.z, String(extra), 'skill', _hs.color, e.id);
            if (e.hp <= 0) { killEnemy(e, u); break; }
          }
        } else if (_hs.kind === 'assassinate') {
          if (!e.dying && e.hp > 0) {
            const extra = Math.max(1, Math.round(c.skillPow * 0.85 * rand(0.9, 1.1)));
            ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, e.hp)));
            e.hp -= extra;
            spawnFloater(e.x + rand(-0.08, 0.08), hitY + 0.10, e.z, String(extra), 'skill', _hs.color, e.id);
            if (e.hp <= 0) killEnemy(e, u);
          }
        } else if (_hs.kind === 'ultimate') {
          for (const o of enemies) {
            if (o === e || o.dying || o.hp <= 0) continue;
            if (Math.hypot(o.x - e.x, o.z - e.z) <= 2.6) {
              const extra = Math.max(1, Math.round(c.skillPow * 0.85 * rand(0.9, 1.1)));
              ccContribAdd(o, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, o.hp)));
              o.hp -= extra; o.flashT = 0.06; o.punchT = 0.12;
              spawnFloater(o.x, MODELS[o.kind].nativeH * uBase(o) * 0.62, o.z, String(extra), 'skill', _hs.color, o.id);
              if (o.hp <= 0) killEnemy(o, u);
            }
          }
        }
      } else {
        /* (레거시 폴백) 그림자 난무 — 분신 2기 돌진·잔상 소멸 연출 + 추가 2회 타격 */
        seirenShadowRush(e);
        for (let i = 0; i < 2; i++) {
          if (e.dying || e.hp <= 0) break;
          const extra = Math.max(1, Math.round(c.skillPow * 0.45 * rand(0.9, 1.1)));
          ccContribAdd(e, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, e.hp)));
          e.hp -= extra;
          spawnFloater(e.x + rand(-0.1, 0.1), hitY + 0.08 * (i + 1), e.z, String(extra), 'skill', gradeColor, e.id);
        }
      }
    } else if (c.key === 'sword_saint_v4') {""", 'dealAllyHit-seiren')

rep("""        spawnFloater(e.x + rand(-0.1, 0.1), hitY + 0.08 * (i + 1), e.z, String(extra), 'skill', gradeColor, e.id);
      }
    }
    }
  } else {
    const mc = motionClassOf(c.key);
    const cbH = u.comboStep | 0, dirH = u.swingDir || 1;""",
"""        spawnFloater(e.x + rand(-0.1, 0.1), hitY + 0.08 * (i + 1), e.z, String(extra), 'skill', gradeColor, e.id);
      }
    }
    }
    u.castHeroSkill = null;
  } else {
    const mc = motionClassOf(c.key);
    const cbH = u.comboStep | 0, dirH = u.swingDir || 1;""", 'dealAllyHit-reset')

# ═══════════════════════════ 7. 세이렌 그림자 분신 — 50:50 랜덤 1기(70%) vs 2기(각 40%) + 복수 분신 ═══════════════════════════
rep("""/* v5.5 — 그림자 분신 진짜 소환수화 (#53662·#53671·#53695·#53718): cloneCount 1 · 본체 능력치 70% · 몬스터 어그로(nearestAlly) 포함 · 실제 HP/피격/사망 → 15초 재소환 · 발밑 그림자(castShadow/AO) 완전 제거 */
const SEIREN_SHADOW = { cloneCount: 1, abilityPct: 0.70, respawnSec: 15 };""",
"""/* v5.5 — 그림자 분신 진짜 소환수화 (#53662·#53671·#53695·#53718) · v5.6.18 (#66653 · #66667 · #66676 · #66693): 50% : 50% 랜덤 배정
   — 1기 (본체 70% 능력치) vs 2기 (각 40% 능력치 · 총합 80% + 어그로 분산) · 실제 HP/피격/사망 → 15초 재소환 · 발밑 그림자 완전 제거 */
const SEIREN_SHADOW = { cloneCount: 1, abilityPct: 0.70, abilityPctTwo: 0.40, chanceOne: 0.5, respawnSec: 15 };""", 'SEIREN_SHADOW')

rep("const shadowState = { perm: null, temp: [], respawnT: 0, deaths: 0, respawns: 0 };   // v5.5: 15초 재소환 카운트다운 포함",
    "const shadowState = { perms: [], perm: null, temp: [], respawnT: 0, deaths: 0, respawns: 0, roll: 0, rolls: { one: 0, two: 0 } };   // v5.6.18: perm=perms[0] 별칭 · roll 1기/2기 랜덤 배정\nfunction shadowSyncPermAlias() { shadowState.perm = (shadowState.perms && shadowState.perms[0]) || null; }",
    'shadowState')

rep("""function syncShadowStats(sh, c, full) {
  if (!sh) return;
  const pct = SEIREN_SHADOW.abilityPct;""",
"""function syncShadowStats(sh, c, full) {
  if (!sh) return;
  const pct = sh.pct || SEIREN_SHADOW.abilityPct;   // v5.6.18: 1기 70% · 2기 각 40%""", 'syncShadowStats')

rep("""  state.shadowDeaths = (state.shadowDeaths || 0) + 1;
  if (sh.temp) { removeSeirenShadow(sh); return; }
  removeSeirenShadow(sh);
  if (shadowState.perm === sh) shadowState.perm = null;
  shadowState.respawnT = SEIREN_SHADOW.respawnSec;
  toast('그림자 분신이 쓰러졌습니다 — ' + SEIREN_SHADOW.respawnSec + '초 후 자동 재소환', '');
}""",
"""  state.shadowDeaths = (state.shadowDeaths || 0) + 1;
  if (sh.temp) { removeSeirenShadow(sh); return; }
  removeSeirenShadow(sh);
  const _pi = shadowState.perms.indexOf(sh); if (_pi >= 0) shadowState.perms.splice(_pi, 1);
  shadowSyncPermAlias();
  shadowState.respawnT = SEIREN_SHADOW.respawnSec;
  toast('그림자 분신이 쓰러졌습니다 — ' + SEIREN_SHADOW.respawnSec + '초 후 자동 재소환', '');
}""", 'shadowDown')

rep("""function ensureSeirenShadow() {
  const c = seirenLeaderComp();
  if (!c) { if (shadowState.perm) { removeSeirenShadow(shadowState.perm); shadowState.perm = null; } shadowState.respawnT = 0; return; }
  if (shadowState.respawnT > 0) return;                 // 15초 재소환 대기
  if (shadowState.perm || !state.loaded.seiren) return;
  const sh = makeSeirenShadow('seiren');
  if (!sh) return;
  sh.x = karinaUnit.x - 0.55; sh.z = karinaUnit.z + 0.35;
  sh.homeX = sh.x; sh.homeZ = sh.z;
  syncShadowStats(sh, c, true);
  shadowState.perm = sh;
  shadowState.respawns = (shadowState.respawns || 0) + 1;
  spawnRing(sh.x, sh.z, SHADOW_LOOK.ring, 0.15, 1.05, 0.55, 0.03, 0.75);
  spawnBurst(sh.x, 0.4, sh.z, SHADOW_LOOK.ring, 6, 0.7, 0.07, 0.4, 0.5);
}""",
"""function ensureSeirenShadow() {
  const c = seirenLeaderComp();
  if (!c) { for (const sh0 of (shadowState.perms || []).slice()) removeSeirenShadow(sh0); shadowState.perms.length = 0; shadowSyncPermAlias(); shadowState.respawnT = 0; return; }
  if (shadowState.respawnT > 0) return;                 // 15초 재소환 대기
  if (!state.loaded.seiren) return;
  const alive = (shadowState.perms || []).filter(x => x && x.alive);
  if (shadowState.roll > 0 && alive.length >= shadowState.roll) return;   // 이미 목표 기수만큼 활동 중
  if (alive.length === 0) {
    /* 50% : 50% 랜덤 배정 — 1기(본체 70%) vs 2기(각 40%) */
    shadowState.roll = (Math.random() < SEIREN_SHADOW.chanceOne) ? 1 : 2;
    shadowState.rolls[shadowState.roll === 1 ? 'one' : 'two'] = (shadowState.rolls[shadowState.roll === 1 ? 'one' : 'two'] || 0) + 1;
  }
  const need = Math.max(1, shadowState.roll) - alive.length;
  const pct = shadowState.roll === 1 ? SEIREN_SHADOW.abilityPct : SEIREN_SHADOW.abilityPctTwo;
  let made = 0;
  for (let i = 0; i < need; i++) {
    const sh = makeSeirenShadow('seiren');
    if (!sh) break;
    sh.pct = pct; sh.rollCount = shadowState.roll;
    const offA = (i === 0 ? -0.55 : 0.55), offB = (i === 0 ? 0.35 : -0.30);
    const home = clampPosAt(karinaUnit.x + offA, karinaUnit.z + offB);
    sh.x = home.x; sh.z = home.z;
    sh.homeX = sh.x; sh.homeZ = sh.z;
    syncShadowStats(sh, c, true);
    shadowState.perms.push(sh);
    made++;
    spawnRing(sh.x, sh.z, SHADOW_LOOK.ring, 0.15, 1.05, 0.55, 0.03, 0.75);
    spawnBurst(sh.x, 0.4, sh.z, SHADOW_LOOK.ring, 6, 0.7, 0.07, 0.4, 0.5);
  }
  if (made) { shadowState.respawns = (shadowState.respawns || 0) + 1; shadowSyncPermAlias(); }
}
/* v5.6.18: 그림자 분신 액티브 발동 — 분신이 없으면 50:50 랜덤 소환 (1기 70% vs 2기 각 40%) */
function seirenCloneCastSummon() {
  const c = seirenLeaderComp(); if (!c || !state.loaded.seiren) return 0;
  if (seirenCloneAliveCount() > 0) return 0;
  shadowState.respawnT = 0;
  const before = (shadowState.perms || []).length;
  ensureSeirenShadow();
  shadowState.perms.forEach(sh => { if (sh && sh.alive) { sh.x = karinaUnit.x + rand(-0.4, 0.4); sh.z = karinaUnit.z + rand(0.1, 0.5); } });
  return (shadowState.perms || []).length - before;
}""", 'ensureSeirenShadow')

rep("""  if (shadowState.perm && !upd(shadowState.perm)) shadowState.perm = null;
  for (let i = shadowState.temp.length - 1; i >= 0; i--) { const sh = shadowState.temp[i]; if (!upd(sh)) shadowState.temp.splice(i, 1); }
}""",
"""  for (const sh of (shadowState.perms || []).slice()) { if (!upd(sh)) { const _i = shadowState.perms.indexOf(sh); if (_i >= 0) shadowState.perms.splice(_i, 1); } }
  shadowSyncPermAlias();
  for (let i = shadowState.temp.length - 1; i >= 0; i--) { const sh = shadowState.temp[i]; if (!upd(sh)) shadowState.temp.splice(i, 1); }
}""", 'updateSeirenShadow-tail')

# ── 예전 단일 perm 참조 → 전체 perms 순회 ──
rep("function ksAllies() { const a = partyUnits.concat(state.summonUnits || []); if (typeof shadowState !== 'undefined' && shadowState.perm && shadowState.perm.alive) a.push(shadowState.perm); return a; }",
    "function ksAllies() { const a = partyUnits.concat(state.summonUnits || []); if (typeof shadowState !== 'undefined' && shadowState && shadowState.perms) for (const sh of shadowState.perms) if (sh && sh.alive) a.push(sh); return a; }", 'ksAllies')
rep("  if (typeof shadowState !== 'undefined' && shadowState.perm && shadowState.perm.alive) _al.push(shadowState.perm);",
    "  if (typeof shadowState !== 'undefined' && shadowState && shadowState.perms) for (const _sh0 of shadowState.perms) if (_sh0 && _sh0.alive) _al.push(_sh0);", 'nearestAlly')
rep("  try { if (typeof shadowState !== 'undefined' && shadowState) { if (shadowState.perm) { removeSeirenShadow(shadowState.perm); shadowState.perm = null; } for (const sh of (shadowState.temp || []).slice()) removeSeirenShadow(sh); shadowState.temp.length = 0; shadowState.respawnT = 0; } } catch (e) {}",
    "  try { if (typeof shadowState !== 'undefined' && shadowState) { for (const sh of (shadowState.perms || []).slice()) removeSeirenShadow(sh); shadowState.perms.length = 0; shadowSyncPermAlias(); for (const sh of (shadowState.temp || []).slice()) removeSeirenShadow(sh); shadowState.temp.length = 0; shadowState.respawnT = 0; shadowState.roll = 0; } } catch (e) {}", 'switchMap-cleanup')
rep("  try { if (typeof shadowState !== 'undefined' && shadowState) { if (shadowState.perm && shadowState.perm.alive) allow.add(shadowState.perm); for (const sh of (shadowState.temp || [])) if (sh && sh.alive) allow.add(sh); } } catch (e) {}",
    "  try { if (typeof shadowState !== 'undefined' && shadowState) { for (const sh of (shadowState.perms || [])) if (sh && sh.alive) allow.add(sh); for (const sh of (shadowState.temp || [])) if (sh && sh.alive) allow.add(sh); } } catch (e) {}", 'roster-allow')
rep("  try { if (typeof shadowState !== 'undefined' && shadowState) { if (shadowState.perm) apply(shadowState.perm); for (const sh of (shadowState.temp || [])) apply(sh); } } catch (e) {}",
    "  try { if (typeof shadowState !== 'undefined' && shadowState) { for (const sh of (shadowState.perms || [])) apply(sh); for (const sh of (shadowState.temp || [])) apply(sh); } } catch (e) {}", 'roster-apply')

# ═══════════════════════════ 8. 미니 상태창 렌더 — 2650 최종 레이아웃 ═══════════════════════════
rep("    buffs: document.getElementById(pfx + 'Buffs'), skills: document.getElementById(pfx + 'Skills'), stat: document.getElementById(pfx + 'StatLine'), fold: document.getElementById(pfx + 'Fold'),",
    "    buffs: document.getElementById(pfx + 'Buffs'), grid: document.getElementById(pfx + 'SkillGrid'), skills: document.getElementById(pfx + 'Skills'), stat: document.getElementById(pfx + 'StatLine'), fold: document.getElementById(pfx + 'Fold'),", 'makeMsEls')

i0 = s.find('function renderMiniCard(els, u, isLeader) {')
j0 = s.find('\nfunction updateMiniStatus() {', i0)
if i0 < 0 or j0 < 0:
    print('[FAIL] renderMiniCard block not found'); sys.exit(1)

NEW_RENDER = r'''const MS_LOCK_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>';
const PERSONA_COLOR = { aggressive: '#ff7a5a', guardian: '#7fd4ff', coward: '#c4a0ff', free: '#8ff5d6' };
const PASSIVE_COLOR = { awakened: '#ff9d5c', immortal: '#ffd25a', fatelord: '#b78cff', transcendent: '#8fe8ff', goddessenvoy: '#ffe9a8', starborn: '#fff1b8' };
/* v5.6.18 (#66534 · #66561 · #66565): 2×2 미니 스킬 4칸 — 전용 액티브 1 + 스킬북 3 (실시간 쿨타임 어두운 막 + 초수 · 사용 가능 금테 · 미습득 잠금) */
function msSkillGridHtml(c, u) {
  const slots = heroSkillSlots(c, u);
  if (!slots.length) return '';
  return slots.slice(0, 4).map(sp => {
    const k = sp.kind;
    const cls = 'ms-q ' + (k === 'locked' ? 'locked' : (k === 'active' ? 'active' : (k === 'ready' ? 'ready' : (k === 'empty' ? 'empty' : 'used'))));
    let inner = '';
    if (sp.icon) inner += '<img class="ms-qic" src="' + sp.icon + '" alt="" draggable="false">';
    if (sp.svg) inner += '<span class="ks-ic" style="color:' + (sp.color || '#ffe9a8') + '">' + sp.svg + '</span>';
    if (sp.lol) inner += '<i class="jiu-lol i-' + sp.lol + '"></i>';
    let sweep = '', badge = '';
    if (k === 'locked') badge = '<span class="ms-qs">' + MS_LOCK_SVG + '</span>';
    else if (sp.cd > 0.05) {
      const frac = clamp(sp.cd / Math.max(0.1, sp.cdMax || 1), 0, 1);
      const deg = Math.round(frac * 360);
      sweep = '<i class="ms-qsw" style="background:conic-gradient(rgba(2,4,9,.86) ' + deg + 'deg, rgba(2,4,9,0) ' + deg + 'deg)"></i>';
      badge = '<span class="ms-qs">' + (sp.cd >= 10 ? String(Math.ceil(sp.cd)) : sp.cd.toFixed(1)) + '</span>';
    }
    return '<span class="' + cls + '" data-q="' + escHtml(sp.id) + '" data-kind="' + k + '" data-cd="' + (sp.cd || 0).toFixed(2) + '" data-tip="' + escHtml(sp.tip || sp.name) + '">' + inner + sweep + badge + '</span>';
  }).join('');
}
function renderMiniCard(els, u, isLeader) {
  if (!els.root || !u || !u.comp) return;
  const c = u.comp, T = traitOf(c), G = GRADES[c.grade] || GRADES.common;
  if (els.root._gc !== G.color) { els.root._gc = G.color; els.root.style.setProperty('--ms-gc', G.color); }
  /* ── 원형 초상화: 고화질 얼굴 이미지(object-fit:cover · top center) · 실패 시 성향 엠블럼 폴백 ── */
  const faceUrl = msFaceUrl(c);
  if (els.por && !els.por.querySelector('.ms-emf')) {
    const sp = document.createElement('span'); sp.className = 'ms-emf'; els.por.appendChild(sp);
  }
  const emf = els.por ? els.por.querySelector('.ms-emf') : null;
  if (emf) { const eh = emblemOf(T); if (emf._h !== eh) { emf.innerHTML = eh; emf._h = eh; } }
  if (els.face) {
    if (els.face._src !== faceUrl) {
      els.face._src = faceUrl;
      els.face.onerror = () => { els.por.classList.add('noface'); };
      els.face.onload = () => { els.por.classList.remove('noface'); };
      els.face.src = faceUrl; els.face.alt = (c.name || '') + ' 얼굴 초상화';
    }
    if (els.face.complete && els.face.naturalWidth > 0) els.por.classList.remove('noface');
  }
  /* ── 이름 줄: [성향] 이름 (예: 수호자 세이렌) + 등급 칩 — [태초의] 접두사 제거(하단 패시브 줄로 이동 #66496) ── */
  const nameHtml = '<span class="ms-traitname">' + escHtml(T.name || '무성향') + '</span><span class="ms-nm">' + escHtml(c.name) + '</span>' +
    (c.doppel ? '<i class="ms-tag">[도플]</i>' : '') + '<i class="ms-grade" style="color:' + G.color + '">' + G.name + '</i>';
  if (els.name._h !== nameHtml) { els.name.innerHTML = nameHtml; els.name._h = nameHtml; }
  /* v5.6.17 (#66418) · v5.6.18: «Lv.N» 만 (이속 % 제거) */
  const lvOut = '<span class="lv">Lv.' + c.lv + '</span>';
  if (els.lv._h !== lvOut) { els.lv.innerHTML = lvOut; els.lv._h = lvOut; }
  /* ── HP / MP / EXP 바 (약 20% 콤팩트) ── */
  const hpPct = clamp(u.hp / c.hpMax * 100, 0, 100);
  const mpPct = clamp(u.mp / c.mpMax * 100, 0, 100);
  const hpTxt = Math.max(0, Math.round(u.hp)) + ' / ' + c.hpMax;
  const mpTxt = Math.max(0, Math.round(u.mp)) + ' / ' + c.mpMax;
  if (els.hpN.textContent !== hpTxt) els.hpN.textContent = hpTxt;
  if (els.mpN.textContent !== mpTxt) els.mpN.textContent = mpTxt;
  const hw = hpPct.toFixed(1) + '%', mw = mpPct.toFixed(1) + '%';
  if (els.hpF._w !== hw) { els.hpF.style.width = hw; els.hpF._w = hw; }
  if (els.mpF._w !== mw) { els.mpF.style.width = mw; els.mpF._w = mw; }
  /* v5.6.10 (#61580): HP/MP 바 아래 얇은 황금 EXP 진행 바 + % (리더·파티원 동일) */
  if (els.expF || els.expN) {
    const need = expNeed(c.lv);
    const expPct = c.lv >= MAX_LEVEL ? 100 : clamp((c.exp || 0) / Math.max(1, need) * 100, 0, 100);
    const ew = expPct.toFixed(1) + '%';
    if (els.expF && els.expF._w !== ew) { els.expF.style.width = ew; els.expF._w = ew; }
    const et = c.lv >= MAX_LEVEL ? 'MAX' : (expPct.toFixed(1) + '%');
    if (els.expN && els.expN._w !== et) { els.expN.textContent = et; els.expN._w = et; }
  }
  /* ── 2×2 미니 스킬 4칸 (전용 액티브 1 + 스킬북 3 · 실시간 쿨타임) ── */
  if (els.grid) { const gh = msSkillGridHtml(c, u); if (els.grid._h !== gh) { els.grid.innerHTML = gh; els.grid._h = gh; } }
  /* ── 하단 1줄: 검은 알약 배경/테두리 없는 전투력 · 공 · 방 · 마방 (text-shadow 만) ── */
  if (els.stat) {
    const ac = c.def != null ? -Math.round(c.def) : 0;
    const mrV = Math.round(c.mr || 0);
    const atkPlus = (c.key === 'seiren' && karinaUnit && u === karinaUnit) ? seirenCloneAtkBonus() : 0;
    const stHtml = '<span class="st" data-tip="전투력 — 종합 전투력"><i class="jiu-si" style="--i:6"></i><b>' + (c.combatPower || 0).toLocaleString('en-US') + '</b></span>' +
      '<span class="st" data-tip="공격력 (칼)' + (atkPlus ? ' — 그림자 분신 내장 패시브 +' + atkPlus : '') + '"><i class="jiu-si" style="--i:7"></i><b>' + ((c.atk || 0) + atkPlus) + '</b></span>' +
      '<span class="st" data-tip="방어력 / -AC (투구)"><i class="jiu-si" style="--i:8"></i><b>' + ac + '</b></span>' +
      '<span class="st" data-tip="마법방어 MR (마법사 모자)"><i class="jiu-si" style="--i:10"></i><b>' + mrV + '</b></span>';
    if (els.stat._h !== stHtml) { els.stat.innerHTML = stHtml; els.stat._h = stHtml; }
  }
  /* ── 하단 2줄: 풀컬러 26~28px ◇ 패시브 아이콘 ([태초의] 포함!) + 탭 효과 툴팁 ── */
  const pers = traitPersona(c);
  u.aiPersona = pers;
  const bf = [];
  if (c.first) bf.push('<span class="ms-bf dm pri" data-p="primordial" data-tip="[태초의] — 첫 운명의 동료 · 모든 스탯 +1 · 재소환 불가"><span class="ms-di"><img class="ms-pi" src="' + HERO_ICONS.primordial + '" alt="" draggable="false"></span></span>');
  const axCol = { guard: '#7fd4ff', neutral: '#ffd25a', villain: '#ff7a7a' }[T.axis || 'neutral'] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="trait" style="border-color:' + axCol + ';box-shadow:0 0 8px -2px ' + axCol + ',inset 0 0 0 1px rgba(0,0,0,.6)" data-tip="성향 — ' + escHtml(T.name) + ': ' + escHtml(T.desc || '') + '"><span class="ms-di" style="color:' + axCol + '">' + emblemOf(T) + '</span></span>');
  const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star' };
  if (c.passive && PASSIVE_EM[c.passive]) {
    const on = (c.passive === 'awakened') ? isAwakened(u) : true;
    const pc = PASSIVE_COLOR[c.passive] || '#ffd25a';
    bf.push('<span class="ms-bf dm' + (on ? '' : ' dim') + '" data-p="passive" style="border-color:' + pc + ';box-shadow:0 0 8px -2px ' + pc + ',inset 0 0 0 1px rgba(0,0,0,.6)" data-tip="패시브 — ' + escHtml(T.name) + (c.passive === 'awakened' ? (on ? ' (각성 발동 중)' : ' (HP 30% 이하 각성)') : '') + '"><span class="ms-di" style="color:' + pc + '">' + emblemOf({ emblem: PASSIVE_EM[c.passive] }) + '</span></span>');
  }
  const pcol = PERSONA_COLOR[pers] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="persona" style="border-color:' + pcol + ';box-shadow:0 0 8px -2px ' + pcol + ',inset 0 0 0 1px rgba(0,0,0,.6)" data-tip="전투 성향 — ' + PERSONA_LABEL[pers] + ': ' + PERSONA_DESC[pers] + (u.aiMode ? ' · 현재 ' + u.aiMode : '') + '"><span class="ms-di" style="color:' + pcol + '">' + emblemOf({ emblem: personaEmblem(pers) }) + '</span></span>');
  const bfHtml = bf.join('');
  if (els.buffs && els.buffs._h !== bfHtml) { els.buffs.innerHTML = bfHtml; els.buffs._h = bfHtml; }
}'''
s = s[:i0] + NEW_RENDER + s[j0:]
changes.append('renderMiniCard')

# ═══════════════════════════ 9. v5618 CSS 보강 — 잠금 SVG · 스킬아이콘 ═══════════════════════════
rep('<style id="v5618Css">\n', '<style id="v5618Css">\n.ms-q .ms-qs svg{width:12px;height:12px;display:block}\n.ms-q .ks-ic{line-height:0}\n.hero-sk-ic{width:100%;height:100%;object-fit:cover;border-radius:3px;display:block}\n', 'css-lock-svg')

# ═══════════════════════════ 10. 스킬 상세 시트 — 세이렌 4칸 아이콘/잠금 표시 ═══════════════════════════
rep("""function skillIconKeyOf(c, d) {
  if (d && d.id && d.id !== 'main') return 'strike';
  return MS_SKILL_ICON[c.key] || 'strike';
}
function ksSkillOf(d) { return (KS && d && d.id && d.id !== 'main') ? KS.getSkill(d.id) : null; }
function skillIconHtml(c, d) {
  const s = ksSkillOf(d);
  if (s) return '<span class="ks-ic" style="color:' + s.color + '">' + KS.iconSvg(s.iconId) + '</span>';
  return '<i class="jiu-lol i-' + skillIconKeyOf(c, d) + '"></i>';
}""",
"""function skillIconKeyOf(c, d) {
  if (d && d.id && d.id !== 'main') return 'strike';
  return MS_SKILL_ICON[c.key] || 'strike';
}
function ksSkillOf(d) { return (KS && d && d.id && d.id !== 'main') ? KS.getSkill(d.id) : null; }
function skillIconHtml(c, d) {
  const _hs = (d && HERO_ACTIVE_SKILLS[d.id]) || null;
  if (_hs) return '<img class="hero-sk-ic" src="' + _hs.icon + '" alt="" draggable="false">';
  const s = ksSkillOf(d);
  if (s) return '<span class="ks-ic" style="color:' + s.color + '">' + KS.iconSvg(s.iconId) + '</span>';
  return '<i class="jiu-lol i-' + skillIconKeyOf(c, d) + '"></i>';
}
function heroSkillSlotIconHtml(sp) {
  if (sp.icon) return '<img class="hero-sk-ic" src="' + sp.icon + '" alt="" draggable="false">';
  if (sp.svg) return '<span class="ks-ic" style="color:' + (sp.color || '#ffe9a8') + '">' + sp.svg + '</span>';
  if (sp.lol) return '<i class="jiu-lol i-' + sp.lol + '"></i>';
  return '';
}""", 'skillIconHtml')

rep("""  const bar = '<div class=\"skbar\" aria-label=\"액티브 스킬 4칸\">' +
    ordered.slice(0, 4).map(d => '<span class=\"skf' + (cfg.on[d.id] ? ' on' : ' off') + '\" title=\"' + escHtml(d.name) + (cfg.on[d.id] ? ' — AUTO ON' : ' — AUTO OFF') + '\">' + skillIconHtml(c, d) + '</span>').join('') +
    lockSet.slice(0, Math.max(0, 4 - Math.min(4, ordered.length))).map(k => '<span class=\"skf locked\" title=\"미개방 스킬 — 추후 상위 성향에서 해금\"><i class=\"jiu-lol i-' + k + '\"></i></span>').join('') +
    '</div>';""",
"""  let bar;
  if (HERO_SKILL_ORDER[c.key]) {
    /* v5.6.18 (#66629): 세이렌 4칸 바 — 전용 1(그림자 분신) + 스킬북 3(난무·암살·비기: 미습득 잠금) · 5종 게임사급 아이콘 */
    const _sl = heroSkillSlots(c, null);
    bar = '<div class=\"skbar\" aria-label=\"액티브 스킬 4칸\">' + _sl.slice(0, 4).map(sp => {
      const _d = HERO_ACTIVE_SKILLS[sp.id] || {};
      const _on = (sp.kind !== 'locked') && (cfg.on[sp.id] !== false);
      const _cls = sp.kind === 'locked' ? ' locked' : (_on ? ' on' : ' off');
      return '<span class=\"skf' + _cls + '\" data-hslot=\"' + escHtml(sp.id) + '\" title=\"' + escHtml(sp.tip || sp.name) + '\">' + heroSkillSlotIconHtml(sp) + '</span>';
    }).join('') + '</div>';
  } else {
    bar = '<div class=\"skbar\" aria-label=\"액티브 스킬 4칸\">' +
      ordered.slice(0, 4).map(d => '<span class=\"skf' + (cfg.on[d.id] ? ' on' : ' off') + '\" title=\"' + escHtml(d.name) + (cfg.on[d.id] ? ' — AUTO ON' : ' — AUTO OFF') + '\">' + skillIconHtml(c, d) + '</span>').join('') +
      lockSet.slice(0, Math.max(0, 4 - Math.min(4, ordered.length))).map(k => '<span class=\"skf locked\" title=\"미개방 스킬 — 추후 상위 성향에서 해금\"><i class=\"jiu-lol i-' + k + '\"></i></span>').join('') +
      '</div>';
  }""", 'skillPanelHtml-bar')

# ═══════════════════════════ 11. 합성 스킬북 탭 — 세이렌 스킬북 [습득] 버튼 + 핸들러 ═══════════════════════════
rep("""        '<button class="v56-btn gold" type="button" data-act="learn-knight-book" data-book="' + escHtml(r.id) + '" data-cid="' + escHtml(c.id) + '">' + escHtml(c.name) + ' 습득</button>').join('')) : '';
""", """        '<button class="v56-btn gold" type="button" data-act="learn-knight-book" data-book="' + escHtml(r.id) + '" data-cid="' + escHtml(c.id) + '">' + escHtml(c.name) + ' 습득</button>').join('')) : '';
      /* v5.6.18 (#66629): 단검·암살 계열 스킬북(쌍검 난무·그림자 습격·그림자 소환) → 세이렌 [습득] */
      const _seir = compById('karina');
      const _hsb = (_seir && _seir.key === 'seiren') ? heroBookSkillOf(_seir, r.id) : null;
      const _hlearn = _hsb ? (heroLearnedSkill(_seir, _hsb.id) ? '<span style="color:#8ff5d6;font-size:9px;font-weight:800">세이렌 습득 완료 · ' + escHtml(_hsb.name) + '</span>' :
        '<button class="v56-btn gold" type="button" data-act="learn-hero-book" data-book="' + escHtml(r.id) + '" data-cid="karina">세이렌 습득 · ' + escHtml(_hsb.name) + '</button>') : '';
""", 'synth-book-row-1')
rep("""기사·검사 전용</span>' : '') + '</div><div class="s">' + gi.name + ' · 여분 ' + r.spare + '권</div></div>' +""",
"""기사·검사 전용</span>' : '') + (_hsb ? ' <span style="color:#b78cff;font-size:9px;font-weight:800">단검·암살 스킬북</span>' : '') + '</div><div class="s">' + gi.name + ' · 여분 ' + r.spare + '권</div></div>' +""", 'synth-book-row-2')
rep("""        _learn + '<button class="v56-btn" type="button" data-act="synth-pick-book""",
"""        _learn + _hlearn + '<button class="v56-btn" type="button" data-act="synth-pick-book""", 'synth-book-row-3')

rep("""  if (act === 'learn-knight-book') {""",
"""  if (act === 'learn-hero-book') {
    /* v5.6.18 (#66629): 단검·암살 스킬북 습득 — 세이렌 스킬북 1권 소모 · 영구 학습 (save.heroSkills) */
    const bookId = el.dataset.book, cid = el.dataset.cid || 'karina', comp = compById(cid);
    const r = comp ? heroLearnBookSkill(comp, bookId) : { ok: false, reason: 'no_comp' };
    if (r.ok) {
      toast(comp.name + ' — 「' + r.name + '」 습득! (스킬북 1권 소모)', 'gold');
      try { recalcComp(comp); } catch (e) {}
      saveNow(); updateHud(); renderSheet();
    } else {
      toast(r.reason === 'no_book' ? '스킬북이 없습니다' : (r.reason === 'already_learned' ? '이미 습득한 스킬입니다' : '습득할 수 없습니다'), '');
    }
    return true;
  }
  if (act === 'learn-knight-book') {""", 'synth-learn-act')

open(P, 'w', encoding='utf-8').write(s)
print('OK patch_5618b —', len(changes), 'changes:', changes)
