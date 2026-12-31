#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JIU ONLINE 3D v5.6.27 패치 B — 성향 밸런스 상향 9종 · 불멸자→불멸의 서약 순서 보장 · 저주받은 기사 대검 GLB · v5627 검증 API."""
from pathlib import Path
import sys

P = Path('/workspace/work/jiu-3d-test-ghpages/index.html')
s = P.read_text(encoding='utf-8')
orig_len = len(s)


def rep(old, new, tag, count=1):
    global s
    c = s.count(old)
    if c != count:
        print(f'FAIL [{tag}] expected {count} got {c}: {old[:110]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    print('ok', tag)


# ────────────────────────────────────────────────────────────
# 1. 성향 밸런스 상향 — 전설 6종 · 히든 3종 (영웅 너프 0%)
# ────────────────────────────────────────────────────────────
rep("  { id: 'devout', name: '광신', icon: '🙏', axis: 'neutral', grade: 'legend', desc: 'DEF +1 · HP +2 · 경험치 +1.5%', mods: { defAdd: 1, hpAdd: 2, expMul: 1.015 } },",
    "  { id: 'devout', name: '광신', icon: '🙏', axis: 'neutral', grade: 'legend', desc: 'DEF +2 · HP +20 · 경험치 +3%', mods: { defAdd: 2, hpAdd: 20, expMul: 1.03 } },   /* v5.6.27 (#71177·#71194·#71211): 성향 밸런스 상향 */",
    'trait-devout')
rep("  { id: 'traitor', name: '배신자', icon: '🗡️', axis: 'villain', grade: 'legend', desc: 'ATK +1 · 치명타 +1.5% · DEF -1', mods: { atkAdd: 1, critAdd: 1.5, defAdd: -1 } },",
    "  { id: 'traitor', name: '배신자', icon: '🗡️', axis: 'villain', grade: 'legend', desc: 'ATK +2 · 치명타 +2.5% · 공속 +2% · DEF -1', mods: { atkAdd: 2, critAdd: 2.5, delayMul: 0.98, defAdd: -1 } },   /* v5.6.27 상향 */",
    'trait-traitor')
rep("  { id: 'guardian', name: '수호자', icon: '⚜️', axis: 'guard', grade: 'legend', desc: 'DEF +1 · HP +9 · ATK +1', mods: { defAdd: 1, hpAdd: 9, atkAdd: 1 } },",
    "  { id: 'guardian', name: '수호자', icon: '⚜️', axis: 'guard', grade: 'legend', desc: 'DEF +2 · HP +20 · ATK +2 · 피해 감소 +1', mods: { defAdd: 2, hpAdd: 20, atkAdd: 2, drAdd: 1 } },   /* v5.6.27 상향 */",
    'trait-guardian')
rep("  { id: 'sage', name: '현자', icon: '📜', axis: 'neutral', grade: 'legend', desc: '스킬 +3% · 경험치 +3% · 치명타 +1%', mods: { skillMul: 1.03, expMul: 1.03, critAdd: 1 } },",
    "  { id: 'sage', name: '현자', icon: '📜', axis: 'neutral', grade: 'legend', desc: '스킬 +5% · 경험치 +5% · 치명타 +3%', mods: { skillMul: 1.05, expMul: 1.05, critAdd: 3 } },   /* v5.6.27 상향 */",
    'trait-sage')
rep("  { id: 'sageking', name: '성군', icon: '👑', axis: 'guard', grade: 'legend', desc: 'HP +6 · DEF +1 · ATK +1', mods: { hpAdd: 6, defAdd: 1, atkAdd: 1 } },",
    "  { id: 'sageking', name: '성군', icon: '👑', axis: 'guard', grade: 'legend', desc: 'HP +12 · DEF +1 · ATK +2 · 공속 +2%', mods: { hpAdd: 12, defAdd: 1, atkAdd: 2, delayMul: 0.98 } },   /* v5.6.27 상향 */",
    'trait-sageking')
rep("  { id: 'destroyer', name: '파멸자', icon: '💥', axis: 'villain', grade: 'legend', desc: 'ATK +2 · 치명타 +2% · DEF -1', mods: { atkAdd: 2, critAdd: 2, defAdd: -1 } },",
    "  { id: 'destroyer', name: '파멸자', icon: '💥', axis: 'villain', grade: 'legend', desc: 'ATK +3 · 치명타 +3% · DEF -1', mods: { atkAdd: 3, critAdd: 3, defAdd: -1 } },   /* v5.6.27 상향 */",
    'trait-destroyer')
rep("  { id: 'awakened', name: '각성자', icon: '⚡', axis: 'neutral', grade: 'hidden', desc: 'ATK +2 · 치명타 +4% · 공속 +5% (HP 30%↓ 각성: ATK +2%·치명타 +10%·공속 +15%)', mods: { atkAdd: 2, critAdd: 4, delayMul: 0.95 }, passive: 'awakened' },",
    "  { id: 'awakened', name: '각성자', icon: '⚡', axis: 'neutral', grade: 'hidden', desc: 'ATK +3 · 치명타 +4% · 공속 +5% (HP 30%↓ 각성: ATK +2%·치명타 +10%·공속 +15%)', mods: { atkAdd: 3, critAdd: 4, delayMul: 0.95 }, passive: 'awakened' },   /* v5.6.27 상향 */",
    'trait-awakened')
rep("  { id: 'immortal', name: '불멸자', icon: '♾️', axis: 'neutral', grade: 'hidden', desc: 'HP +12 · DEF +1 · 전투당 1회 치명상에서 HP 1로 버팀 + 3초 무적', mods: { hpAdd: 12, defAdd: 1 }, passive: 'immortal' },",
    "  { id: 'immortal', name: '불멸자', icon: '♾️', axis: 'neutral', grade: 'hidden', desc: 'HP +25 · DEF +2 · 피해 감소 +1 · 전투당 1회 치명상에서 HP 1로 버팀 + 3초 무적', mods: { hpAdd: 25, defAdd: 2, drAdd: 1 }, passive: 'immortal' },   /* v5.6.27 상향 */",
    'trait-immortal')
rep("  { id: 'fatelord', name: '운명의 주인', icon: '🧵', axis: 'neutral', grade: 'hidden', desc: 'ATK +1 · HP +5 · 치명타 +2.5% · 루멘 +7.5% · 치명타 피해 +25%', mods: { atkAdd: 1, hpAdd: 5, critAdd: 2.5, lumenMul: 1.075, critDmgMul: 1.25 }, passive: 'fatelord' },",
    "  { id: 'fatelord', name: '운명의 주인', icon: '🧵', axis: 'neutral', grade: 'hidden', desc: 'ATK +2 · HP +12 · 치명타 +4% · 루멘 +7.5% · 치명타 피해 +25%', mods: { atkAdd: 2, hpAdd: 12, critAdd: 4, lumenMul: 1.075, critDmgMul: 1.25 }, passive: 'fatelord' },   /* v5.6.27 상향 */",
    'trait-fatelord')

# ────────────────────────────────────────────────────────────
# 2. 불멸자 성향 패시브 → 검성 불멸의 서약 발동 순서 보장 (#71147)
# ────────────────────────────────────────────────────────────
OLD_ORDER = """  /* v5.6.2: HP 0 가로채기 — 봉인 3.0초 (12h 쿨 중이면 intercepted:false -> 기존 전몰 24h/리더 축복 진행) */
  if (KS && ksState && u.hp - dmg <= 0) {
    const itc = KS.interceptLethal(ksState, { cid: c.id, comp: c, hpAfter: u.hp - dmg, maxHp: c.hpMax, now: Date.now() });
    if (itc.intercepted) {
      u.hp = 0; u.sealed = true; u.outOfCombatT = 0; u.attackT = -1; u.moving = false; u.target = null;
      if (u.slash) u.slash.visible = false;
      try { spawnVowSealVfx(u, itc); } catch (e) {}
      try { sfxPlay('skill_saint'); } catch (e) {}
      toast(c.name + ' — 불멸의 서약! 3초 황금 봉인 (무적 · 강제 어그로)', 'gold');
      saveNow(); updateHud();
      return;                                        // downAlly 호출 금지 (전몰 24h 진입 차단)
    }
  }
  /* v4.7 불멸자 — 전투당 1회 치명상에서 HP 1로 버팀 + 3초 무적 */
  if (c.passive === 'immortal' && u.hp - dmg <= 0 && !u.immortalUsed) {
    u.immortalUsed = true; u.hp = 1; u.invulnT = 3.0;
    spawnRing(u.x, u.z, 0xffd25a, 0.3, 1.8, 0.7, 0.03, 0.95);
    spawnPillar(u.x, u.z, uBase(u), 0xffe08a, 0.7, 0.3);
    spawnFloater(u.x, MODELS[u.kind].nativeH * uBase(u) + 0.1, u.z, '불멸!', 'lvup');
    return;
  }"""
NEW_ORDER = """  /* ═══ v5.6.27 (#71147): 치명상 처리 순서 확정 — ① «불멸자» 성향 패시브 (HP 1 버팀 + 3초 무적 · 전투당 1회) → ② «검성 불멸의 서약» ═══
     불멸자가 먼저 소진돼야 그 다음 치명상에서 검성의 불멸의 서약(3초 봉인 → 부활)이 발동한다. */
  /* ① 불멸자 성향 패시브 — 전투당 1회 치명상에서 HP 1로 버팀 + 3초 무적 */
  if (c.passive === 'immortal' && u.hp - dmg <= 0 && !u.immortalUsed) {
    u.immortalUsed = true; u.hp = 1; u.invulnT = 3.0;
    state.lethalOrder = state.lethalOrder || []; state.lethalOrder.push({ kind: 'immortal', cid: c.id, at: Date.now() });
    if (state.lethalOrder.length > 40) state.lethalOrder.shift();
    state.lastLethalOrder = { first: 'immortal', cid: c.id, at: Date.now() };
    spawnRing(u.x, u.z, 0xffd25a, 0.3, 1.8, 0.7, 0.03, 0.95);
    spawnPillar(u.x, u.z, uBase(u), 0xffe08a, 0.7, 0.3);
    spawnFloater(u.x, MODELS[u.kind].nativeH * uBase(u) + 0.1, u.z, '불멸!', 'lvup');
    return;
  }
  /* ② 검성 «불멸의 서약» — HP 0 가로채기 · 봉인 3.0초 (12h 쿨 중이면 intercepted:false -> 기존 전몰 24h/리더 축복 진행) */
  if (KS && ksState && u.hp - dmg <= 0) {
    const itc = KS.interceptLethal(ksState, { cid: c.id, comp: c, hpAfter: u.hp - dmg, maxHp: c.hpMax, now: Date.now() });
    if (itc.intercepted) {
      u.hp = 0; u.sealed = true; u.outOfCombatT = 0; u.attackT = -1; u.moving = false; u.target = null;
      if (u.slash) u.slash.visible = false;
      state.lethalOrder = state.lethalOrder || []; state.lethalOrder.push({ kind: 'oath', cid: c.id, at: Date.now() });
      if (state.lethalOrder.length > 40) state.lethalOrder.shift();
      state.lastLethalOrder = { first: 'oath', cid: c.id, at: Date.now(), immortalUsed: !!u.immortalUsed };
      try { spawnVowSealVfx(u, itc); } catch (e) {}
      try { sfxPlay('skill_saint'); } catch (e) {}
      toast(c.name + ' — 불멸의 서약! 3초 황금 봉인 (무적 · 강제 어그로)', 'gold');
      saveNow(); updateHud();
      return;                                        // downAlly 호출 금지 (전몰 24h 진입 차단)
    }
  }"""
rep(OLD_ORDER, NEW_ORDER, 'immortal-oath-order')

# ────────────────────────────────────────────────────────────
# 3. 저주받은 기사(cursed_knight) 오른손 대검 GLB 부착
# ────────────────────────────────────────────────────────────
rep("  seiren: 'dual', skeleton_lancer: 'spear',\n};",
    "  seiren: 'dual', skeleton_lancer: 'spear',\n  /* v5.6.27 — 저주받은 기사(cursed_knight): 기존 보유 greatsword_opt.glb 를 오른손 본(RightHand) 소켓에 부착 */\n  cursed_knight: 'sword',\n};",
    'cursed_knight-weapon')

# ────────────────────────────────────────────────────────────
# 4. v5.6.27 검증 API (boot 직전)
# ────────────────────────────────────────────────────────────
V5627_API = r'''
  /* ═════════════ v5.6.27 검증 API (읽기 전용 스냅샷 + 테스트 보조) ═════════════ */
  {
  const A = window.__JIU3D__;
  const _v5627Gap = () => { const chip = document.getElementById('hudChip'), ms = document.getElementById('miniStatus'); if (!chip || !ms) return null; const a = chip.getBoundingClientRect(), b = ms.getBoundingClientRect(); return { chipBottom: Math.round(a.bottom), miniTop: Math.round(b.top), gap: Math.round(b.top - a.bottom), chipH: Math.round(a.height) }; };
  A.v5627 = {
    info: () => ({ version: 'v5.6.27', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
      envScript: Array.from(document.querySelectorAll('script[src*="env_alive"]')).map(x => x.getAttribute('src')),
      islandMaskVer: MASK_SRC.island.ver,
      dock: { segs: Array.from(document.querySelectorAll('#btnAuto .as-seg')).map(e => { const im = e.querySelector('img.as-emblem'); return { auto: e.dataset.auto, text: (e.innerText || '').trim(), img: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0, w: Math.round(e.getBoundingClientRect().width) }; }),
        potionImg: (document.querySelector('#btnPotIc img.dock-ic') || { getAttribute: () => null }).getAttribute('src'),
        agitImg: (document.querySelector('#btnAgitIc img.dock-ic') || { getAttribute: () => null }).getAttribute('src'),
        icons: Object.assign({}, DOCK_ICONS) },
      icons: Object.assign({}, HERO_ICONS), iconVer: HERO_ICON_VER,
      msSkillIconImg: Object.assign({}, MS_SKILL_ICON_IMG), ksIconImg: Object.assign({}, KS_ICON_IMG),
      traits: ['guardian', 'sageking', 'destroyer', 'traitor', 'sage', 'devout', 'immortal', 'awakened', 'fatelord', 'transcendent', 'goddessenvoy'].reduce((a, id) => { const t = TRAIT_BY[id]; a[id] = t ? { name: t.name, desc: t.desc, mods: Object.assign({}, t.mods), passive: t.passive || null } : null; return a; }, {}),
      cursedKnight: { jobWeapon: JOB_WEAPON.cursed_knight || null, asset: WEAPON_KIND_ASSET[JOB_WEAPON.cursed_knight] || null, hasGreatsword: !!WEAPON_GLB.greatsword },
      gap: _v5627Gap(), autoToast: state.lastAutoToast || null,
      xr: { autoMs: V5625.view ? V5625.view.autoMs : null, detailOpen: V5625.view ? !!V5625.view.detailOpen : null, detailToggles: V5625.detailToggles || 0, lastDetail: V5625.lastDetail || null },
      lethalOrder: (state.lethalOrder || []).slice(), lastLethalOrder: state.lastLethalOrder || null }),
    gap: _v5627Gap, syncGap: () => v5627SyncHudGap(),
    autoToast: () => state.lastAutoToast || null,
    toastNow: () => { const el = document.getElementById('autoToast'); if (!el) return null; const cs = getComputedStyle(el); return { text: el.textContent, show: el.classList.contains('show'), cls: el.className, opacity: cs.opacity, top: Math.round(el.getBoundingClientRect().top), mode: el.getAttribute('data-mode') }; },
    dockMeasure: () => {
      const rc = id => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; };
      const em = document.querySelector('#btnAuto .as-seg.on img.as-emblem'); const er = em ? em.getBoundingClientRect() : null;
      const pi = document.querySelector('#btnPotIc img.dock-ic'); const pr = pi ? pi.getBoundingClientRect() : null;
      const ai = document.querySelector('#btnAgitIc img.dock-ic'); const ar = ai ? ai.getBoundingClientRect() : null;
      return { autoBtn: rc('btnAuto'), potBtn: rc('btnPot'), agitBtn: rc('btnAgit'), autoEmblem: er ? { w: Math.round(er.width), h: Math.round(er.height), nw: em.naturalWidth } : null,
        potEmblem: pr ? { w: Math.round(pr.width), h: Math.round(pr.height), nw: pi.naturalWidth } : null, agitEmblem: ar ? { w: Math.round(ar.width), h: Math.round(ar.height), nw: ai.naturalWidth } : null,
        ratio: (er && pr && pr.width) ? +(er.width / pr.width).toFixed(3) : null, segTexts: Array.from(document.querySelectorAll('#btnAuto .as-seg')).map(e => (e.innerText || '').trim()) };
    },
    slots: (key, grade) => {
      try {
        if (key === 'karina' || key === 'sword_saint_v4' || key === 'seiren' || key === 'elin') { const c = compById(key); if (!c) return null; const u = partyUnits.find(x => x.comp && x.comp.id === c.id) || null; return heroSkillSlots(c, u).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, lol: s.lol || null, svg: !!s.svg, tip: s.tip || '' })); }
        const tmp = { id: '__p_' + key, key: key, grade: grade || 'common', lv: 1, name: 'probe', cm: 170, trait: 'guardian', stats: {} };
        recalcComp(tmp);
        return heroSkillSlots(tmp, { comp: tmp, skillCd: 0 }).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, lol: s.lol || null, svg: !!s.svg, tip: s.tip || '' }));
      } catch (e) { return { error: String(e && e.message || e) }; }
    },
    liveSlots: () => Array.from(document.querySelectorAll('#msSkillGrid .ms-q')).map(e => { const im = e.querySelector('img.ms-qic'); return { q: e.getAttribute('data-q'), kind: e.getAttribute('data-kind'), img: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0, lol: !!e.querySelector('.jiu-lol'), cls: e.className }; }),
    liveBuffs: () => Array.from(document.querySelectorAll('#msBuffs .ms-bf')).map(e => { const im = e.querySelector('img.ms-ci'); return { p: e.getAttribute('data-p'), tip: e.getAttribute('data-tip') || '', img: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0 }; }),
    enemyWeapons: () => enemies.filter(e => e && !e.dying).map(e => ({ kind: e.variant || e.kind, rig: !!e.rig, weapons: (e.rig && e.rig.weapons) ? e.rig.weapons.map(w => ({ asset: w.asset, kind: w.kind, bone: w.bone, ready: !!w.ready, filled: !!(w.mesh && w.mesh.userData && w.mesh.userData.filled), kids: w.mesh ? w.mesh.children.length : 0 })) : [] })).slice(0, 12),
    rigWeaponsOf: (kind) => { try { const g = galleryUnits && galleryUnits[kind]; if (!g) return null; const out = []; if (g.rig && g.rig.weapons) g.rig.weapons.forEach(w => out.push({ asset: w.asset, bone: w.bone, ready: !!w.ready, filled: !!(w.mesh && w.mesh.userData && w.mesh.userData.filled) })); let sock = 0; try { g.root.traverse(o => { if (o.name && o.name.indexOf('weapon_socket_') === 0) sock++; }); } catch (e) {} return { weapons: out, sockets: sock, hasRoot: !!g.root }; } catch (e) { return { error: String(e && e.message || e) }; } },
    traitStats: (id) => A.debugTraitStats ? A.debugTraitStats(id) : null,
    testImmortalOath: () => {
      /* (#71147) 불멸자 성향(검성) ① 치명상 → 불멸자 HP1+3초 무적 → ② 3초 무적 중 피해 0 → ③ 무적 종료 후 치명상 → 불멸의 서약 봉인 */
      try {
        const c = compById('karina'), u = karinaUnit; if (!c || !u) return { ok: false, reason: 'no_leader' };
        const prevTpl = { key: c.key, trait: c.trait };
        if (c.key !== 'sword_saint_v4') { const tpl = makeSwordSaintLeader(); for (const k of Object.keys(tpl)) { if (k === 'id' || k === 'first' || k === 'seed') continue; c[k] = tpl[k]; } }
        c.trait = 'immortal'; recalcComp(c);
        if (!ksState) { try { ksState = (KS && KS.init) ? KS.init(save, Date.now()) : null; } catch (e) {} }
        if (ksState && ksState.swordSaint) { delete ksState.swordSaint[c.id]; }
        if (ksState && ksState.stats) { ksState.stats.vowTriggers = 0; }
        u.alive = true; u.comp = c; u.hp = Math.round(c.hpMax * 0.5); u.mp = c.mpMax; u.invulnT = 0; u.shieldT = 0; u.immortalUsed = false; u.sealed = false; u.outOfCombatT = 0;
        state.lethalOrder = []; state.lastLethalOrder = null;
        const D = 999999;
        /* ① 첫 치명상 → 불멸자 */
        damageAlly(u, D);
        const s1 = { hp: Math.round(u.hp), alive: !!u.alive, invulnT: +(u.invulnT || 0).toFixed(2), immortalUsed: !!u.immortalUsed, sealed: !!u.sealed, order: (state.lethalOrder || []).map(x => x.kind), first: state.lastLethalOrder ? state.lastLethalOrder.first : null, vowTriggers: (ksState && ksState.stats) ? (ksState.stats.vowTriggers || 0) : null };
        /* ② 3초 무적 중 두 번째 치명상 → 피해 0 (불멸의 서약 아직 미발동) */
        const hp2 = u.hp; damageAlly(u, D);
        const s2 = { hp: Math.round(u.hp), absorbed: u.hp === hp2, sealed: !!u.sealed, order: (state.lethalOrder || []).map(x => x.kind), vowTriggers: (ksState && ksState.stats) ? (ksState.stats.vowTriggers || 0) : null };
        /* ③ 무적 종료 → 세 번째 치명상 → 검성 불멸의 서약 */
        u.invulnT = 0;
        damageAlly(u, D);
        const s3 = { hp: Math.round(u.hp), alive: !!u.alive, sealed: !!u.sealed, order: (state.lethalOrder || []).map(x => x.kind), last: state.lastLethalOrder ? state.lastLethalOrder.first : null, vowTriggers: (ksState && ksState.stats) ? (ksState.stats.vowTriggers || 0) : null, sealedRemainMs: (KS && ksState && KS.vowStatus) ? (KS.vowStatus(ksState, c.id, Date.now()).sealedRemainMs || 0) : null };
        /* 원복 */
        if (ksState && ksState.swordSaint) delete ksState.swordSaint[c.id];
        if (ksState && ksState.stats) ksState.stats.vowTriggers = 0;
        if (prevTpl.key !== c.key) { const tpl2 = prevTpl.key === 'seiren' ? makeSeirenLeader() : (prevTpl.key === 'karina' ? makeKarina() : makeSwordSaintLeader()); for (const k of Object.keys(tpl2)) { if (k === 'id' || k === 'first' || k === 'seed') continue; c[k] = tpl2[k]; } }
        c.trait = prevTpl.trait; recalcComp(c);
        u.alive = true; u.hp = c.hpMax; u.mp = c.mpMax; u.invulnT = 0; u.shieldT = 0; u.immortalUsed = false; u.sealed = false; u.outOfCombatT = 9; u.attackT = -1; u.target = null;
        state.lethalOrder = []; state.lastLethalOrder = null;
        try { saveNow(); updateHud(); } catch (e) {}
        const ok = (s1.order.join(',') === 'immortal') && s1.hp === 1 && s1.immortalUsed && s1.sealed === false && s2.absorbed && s2.sealed === false && (s3.order.join(',') === 'immortal,oath') && s3.sealed === true && s3.last === 'oath';
        return { ok: ok, step1: s1, step2: s2, step3: s3, restored: { key: c.key, trait: c.trait, hp: Math.round(u.hp), hpMax: c.hpMax } };
      } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
    },
    xrMore: (onOff) => v5625ToggleDetail(onOff),
  };
  }
boot();'''
rep('\nboot();', '\n' + V5627_API, 'v5627-api')

P.write_text(s, encoding='utf-8')
print(f'WROTE {P} {orig_len} -> {len(s)} chars')
