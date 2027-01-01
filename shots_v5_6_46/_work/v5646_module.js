/* ═════════════ v5.6.46 — 히든 4호 성녀 「세아」 스킬·장판 + 마법사 공용 「은혜의 빛줄기」 · 「정령 소환」 5속성 ═════════════
   · 「성서의 찬가」 (히든 고유 1개 = 패시브 + 액티브):
       패시브 — 상시 이중 동심원 벚꽃 성역 장판 (texture 1024² · PlaneGeometry 한 변 23.49m → 외곽 골드 헤어라인 = 반경 10m, 내부 샴페인 링 = 5m)
                · 0.6°/s 회전 · uOpacity 0.85~1.0 호흡 · 기본 10m → 활성화(지정 부활) 시 5m 로 0.6s 트윈 축소
                · 5m 이내 3초마다 아군 최대 HP 3% / 세아 본인 5% · 5~10m 이내 1.5% / 본인 3% (5m 집중 중엔 5m 이내 전원 3%/5%)
                · 공격 마법 70% · 기본 공격 +15%
       액티브 — 유저 지정 부활 (12시간 실시간 쿨타임 · Date.now 영속 · 즉시 자동 발동 절대 없음 — 오직 유저 지정 시전만)
                · 추후 유저 간 거래/대리 시전 가능 설계 주석·구조 포함 (save.v5646SeaRevive.trade + ledger)
   · 「은혜의 빛줄기」 (마법사 공용 생존기 · 쿨 45초): 세아 100% (방어력 +5 · HP 60~90 회복) / 일반 마법사 50% (방어 +2~3 · HP 30~45)
   · 「정령 소환」 (마법사 공용 · 영웅+ 전용): 습득 시 5속성(화염·번개·서리·신성·어둠) 중 1종 랜덤 영구 각인 (세아는 어둠 제외 4속성)
       · 3D 정령 = blizzard_spirit GLB + window.JIU_ELEMENTAL_TINT (0 크레딧 런타임 리컬러 · shadowBlob OFF · castShadow/receiveShadow OFF · floatBone)
       · 🔥 화염 3초마다 파이볼 1방 (묵직한 한 방) · ⚡ 번개 지속 기본 공격 + 감전 도트 · ❄️ 서리 3초마다 저계수 아이스 미사일 2방 + 둔화
       · ✨ 신성 30초마다 파티 AC(방어) +5 · MR +10 (20초) · 세아 보유 시 번개와 동일 1타 + 0.5× 공속 기본 공격 추가
       · 🌑 어둠 35초마다 적 공격력 -5 (20초)
   · 0 크레딧 · images 0 · Tripo 0 · 새 GLB 0 · 새 텍스처 0 (완료 자산 재사용) ═══════════════════════════════════════════════════════════════ */

/* ── v5.6.46 호이스팅 헬퍼 (updateEnemyBattle · onEnemyStrike · v5626TelegraphTick 가 직접 호출) ── */
function v5646SlowFactor(e) { try { const s = e && e.v5646Slow; return (s && s.until > Date.now()) ? (1 - (s.pct || 0.30)) : 1; } catch (err) { return 1; } }
function v5646AtkDebuffAmt(e) { try { const d = e && e.v5646AtkDebuff; return (d && d.until > Date.now()) ? (d.amt || 5) : 0; } catch (err) { return 0; } }
function v5646EnemyAtk(e) { return Math.max(1, ((e && e.atk != null) ? e.atk : 10) - v5646AtkDebuffAmt(e)); }

(function () {
  'use strict';
  if (window.__JIU_V5646__) return;
  window.__JIU_V5646__ = { ver: 'v5.6.46', at: Date.now() };

  const V5646 = {
    VER: 'v5.6.46',
    /* wu ↔ m — 보드·README 관례 1wu ≈ 2.56m (1024px = 23.49m → 외곽 골드 헤어라인 436.0px = 반경 10.0m · 내부 샴페인 링 218.15px = 5.0m, aura README §4 실측) */
    WU_PER_M: 1 / 2.56,
    AURA_PLANE_SIDE_M: 23.49,
    AURA_RADIUS_M: 10.0, AURA_INNER_M: 5.0,
    AURA_ROT_DEG_S: 0.6, AURA_ROT_RAD_S: 0.6 * Math.PI / 180,
    AURA_OP_MIN: 0.85, AURA_OP_MAX: 1.0, AURA_BREATH_PERIOD_S: 4.5,
    AURA_FOCUS_SCALE: 0.5, AURA_FOCUS_TWEEN_S: 0.6, AURA_FOCUS_SEC: 20,
    HEAL_TICK_S: 3.0,
    SEA_MAGIC_MUL: 0.70, SEA_BASIC_MUL: 1.15,
    SEA_REVIVE_CD_MS: 12 * 3600 * 1000,
    GRACE_CD_S: 45, GRACE_DEF_SEC: 10,
    ELEMENTS: ['fire', 'lightning', 'frost', 'holy', 'dark'],
    EL_KO: { fire: '화염', lightning: '번개', frost: '서리', holy: '신성', dark: '어둠', karina_jade: '카리나 딥 제이드' },
    EL_HEX: { fire: 0xff6b1a, lightning: 0x8a7dff, frost: 0x4da6ff, holy: 0xf5f7ff, dark: 0x9d4edd, karina_jade: 0x4fffd0 },
    EL_SLOW_PCT: 0.30, EL_SLOW_SEC: 2.0,
    EL_DARK_ATK_AMT: 5, EL_DARK_SEC: 20, EL_DARK_CD_S: 35,
    EL_HOLY_CD_S: 30, EL_HOLY_DEF: 5, EL_HOLY_MR: 10, EL_HOLY_SEC: 20,
    EL_FIRE_CD_S: 3.0, EL_FIRE_COEF: 1.60,
    EL_LIGHTNING_CD_S: 1.25, EL_LIGHTNING_COEF: 0.45, EL_SHOCK_SEC: 3.0, EL_SHOCK_TICK_S: 1.0, EL_SHOCK_COEF: 0.12,
    EL_FROST_CD_S: 3.0, EL_FROST_COEF: 0.30, EL_FROST_MISSILES: 2,
    EL_HOLY_ATTACK_COEF: 0.45, EL_HOLY_ATTACK_SPEED_MUL: 0.5,
    EL_MODEL: 'blizzard_spirit', EL_BASE_SCALE: 0.9, EL_RESPAWN_S: 15, EL_RANGE: 0.62, EL_MOVE_SPD: 1.31,
    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura.webp?v=5646',
    ART_HYMN: 'v5646_sea_hymn', ART_GRACE: 'v5631_sea_grace_ray',
    SKILL_HYMN: 'sea_hymn_of_scripture', SKILL_GRACE: 'sea_grace_ray', SKILL_SPIRIT: 'spirit_summon',
  };
  window.JIU_V5646_CONFIG = V5646;

  function toastSafe(msg, tone) { try { toast(msg, tone || ''); } catch (e) {} }
  function nowMs() { return Date.now(); }

  /* ───────────────────────── 1) 세아 「성서의 찬가」 패시브 — 상시 이중 동심원 벚꽃 성역 장판 ───────────────────────── */
  const AURA = { group: null, mesh: null, mat: null, tex: null, texErr: null, scale: 1, rot: 0, focusT: 0, focusUntil: 0, healT: 0, ticks: 0, lastHeal: null, lastFocusAt: 0, gallery: false, ownerCid: null, startedAt: 0 };

  function v5646SeaPartyUnit() {
    try { if (typeof partyUnits !== 'undefined' && partyUnits) { for (let i = 0; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && u.alive && u.comp && u.comp.key === 'sea') return u; } } } catch (e) {}
    return null;
  }
  function v5646SeaGalleryUnit() {
    try { if (typeof galleryUnits !== 'undefined' && galleryUnits && galleryUnits.sea && state.view === 'closeup' && state.galleryChar === 'sea') return galleryUnits.sea; } catch (e) {}
    return null;
  }
  function v5646SeaPresenter() {
    if (state.view === 'closeup') { const g = v5646SeaGalleryUnit(); if (g) return { u: g, gallery: true }; }
    const p = v5646SeaPartyUnit(); if (p) return { u: p, gallery: false };
    const g2 = v5646SeaGalleryUnit(); if (g2) return { u: g2, gallery: true };
    return null;
  }

  function v5646EnsureAura() {
    if (AURA.group) return AURA.group;
    try {
      if (!AURA.tex && !AURA.texErr) {
        const ld = new THREE.TextureLoader();
        AURA.tex = ld.load(V5646.EL_AURA_ART, function (t) { try { t.encoding = THREE.sRGBEncoding; t.needsUpdate = true; } catch (e0) {} }, undefined, function () { AURA.texErr = 'load_failed'; });
        AURA.tex.wrapS = AURA.tex.wrapT = THREE.ClampToEdgeWrapping;
        AURA.tex.minFilter = THREE.LinearFilter; AURA.tex.magFilter = THREE.LinearFilter; AURA.tex.generateMipmaps = false;
        AURA.tex.encoding = THREE.sRGBEncoding;
      }
      const mat = new THREE.MeshBasicMaterial({ map: AURA.tex || null, color: 0xffffff, transparent: true, opacity: 0.92, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NormalBlending, toneMapped: false });
      const geo = new THREE.PlaneGeometry(1, 1);
      const mesh = new THREE.Mesh(geo, mat);
      mesh.rotation.x = -Math.PI / 2;
      mesh.renderOrder = 2;
      mesh.frustumCulled = false;
      mesh.name = 'v5646_sea_sanctuary_aura_plane';
      const grp = new THREE.Group();
      grp.name = 'v5646_sea_sanctuary_aura_group';
      grp.add(mesh);
      const sideWu = V5646.AURA_PLANE_SIDE_M * V5646.WU_PER_M;
      grp.scale.setScalar(sideWu * AURA.scale);
      scene.add(grp);
      AURA.group = grp; AURA.mesh = mesh; AURA.mat = mat; AURA.startedAt = nowMs();
      return grp;
    } catch (e) { try { window.__errors && window.__errors.push('v5646aura:' + (e && e.message)); } catch (e2) {} return null; }
  }

  function v5646SetFocus(sec) {
    const s = (sec == null) ? V5646.AURA_FOCUS_SEC : Math.max(0, Number(sec) || 0);
    if (s <= 0) { AURA.focusT = 0; AURA.focusUntil = 0; return { focused: false }; }
    AURA.focusT = Math.max(AURA.focusT, s);
    AURA.focusUntil = nowMs() + AURA.focusT * 1000;
    AURA.lastFocusAt = nowMs();
    state.v5646AuraFocus = { sec: AURA.focusT, until: AURA.focusUntil, at: AURA.lastFocusAt };
    return { focused: true, sec: AURA.focusT, until: AURA.focusUntil };
  }

  function v5646AuraHeal(seaU) {
    try {
      const focused = AURA.focusT > 0;
      const sc = AURA.scale;
      /* 실제 판정 반경 = 링 텍스처 기준(10m × scale) · 외곽/내부 반경(wu) */
      const rOuterM = V5646.AURA_RADIUS_M * sc, rInnerM = V5646.AURA_INNER_M * sc;
      const rOuterW = rOuterM * V5646.WU_PER_M, rInnerW = rInnerM * V5646.WU_PER_M;
      const hits = []; let healedAny = 0;
      const list = (typeof partyUnits !== 'undefined' && partyUnits) ? partyUnits : [];
      for (let i = 0; i < list.length; i++) {
        const u = list[i]; if (!u || !u.alive || !u.comp) continue;
        const c = u.comp; const d = Math.hypot((u.x || 0) - (seaU.x || 0), (u.z || 0) - (seaU.z || 0)); const dM = d / V5646.WU_PER_M;
        const isSelf = c.key === 'sea';
        let zone = null, pct = 0;
        if (focused) { if (d <= rOuterW + 1e-6) { zone = 'focus5m'; pct = isSelf ? 0.05 : 0.03; } }
        else if (d <= rInnerW + 1e-6) { zone = 'inner5m'; pct = isSelf ? 0.05 : 0.03; }
        else if (d <= rOuterW + 1e-6) { zone = 'outer10m'; pct = isSelf ? 0.03 : 0.015; }
        if (!zone) continue;
        const amt = Math.max(1, Math.round((c.hpMax || 1) * pct));
        const before = u.hp; u.hp = Math.min(c.hpMax, u.hp + amt); const healed = Math.max(0, Math.round(u.hp - before));
        if (healed > 0) {
          healedAny += healed;
          try { const hh = (typeof MODELS !== 'undefined' && MODELS[u.kind] ? MODELS[u.kind].nativeH * uBase(u) : 0.9) * 0.78; spawnFloater(u.x + rand(-0.05, 0.05), hh, u.z, '+' + healed, 'heal', '#ffe7a0', u.id); } catch (eF) {}
          try { v5626AddThreatFromHeal(u, healed); } catch (eT) {}
        }
        hits.push({ cid: c.id, name: c.name, key: c.key, self: isSelf, zone: zone, pctPct: +(pct * 100).toFixed(1), distM: +dM.toFixed(2), hpBefore: Math.round(before), hpAfter: Math.round(u.hp), hpMax: Math.round(c.hpMax), healed: healed });
      }
      AURA.ticks++;
      AURA.lastHeal = { at: nowMs(), focused: focused, scale: +sc.toFixed(3), rOuterM: +rOuterM.toFixed(2), rInnerM: +rInnerM.toFixed(2), healedAny: healedAny, hits: hits, tick: AURA.ticks };
      state.lastV5646AuraHeal = AURA.lastHeal;
      /* 장판 발동 감성 연출 — 진주빛 미세 링 (과하지 않게) */
      if (healedAny > 0) { try { spawnRing(seaU.x, seaU.z, 0xfff4d6, 0.10, rOuterW * 0.55, 0.35, 0.03, 0.42, true); } catch (eR) {} }
      return AURA.lastHeal;
    } catch (e) { return null; }
  }

  function v5646AuraTick(dt, t) {
    try {
      const tg = v5646SeaPresenter();
      if (!tg) { if (AURA.group) AURA.group.visible = false; return; }
      if (!AURA.group) v5646EnsureAura();
      if (!AURA.group) return;
      const u = tg.u;
      AURA.gallery = tg.gallery; AURA.ownerCid = (u.comp && u.comp.id) || 'gallery';
      AURA.group.visible = true;
      AURA.group.position.set(u.x || 0, 0.022, u.z || 0);
      AURA.rot += V5646.AURA_ROT_RAD_S * dt; if (AURA.rot > Math.PI * 2) AURA.rot -= Math.PI * 2;
      AURA.group.rotation.y = AURA.rot;
      /* uOpacity 0.85~1.0 호흡 */
      const op = 0.925 + 0.075 * Math.sin((t || 0) * (2 * Math.PI / V5646.AURA_BREATH_PERIOD_S));
      AURA.mat.opacity = Math.max(V5646.AURA_OP_MIN, Math.min(V5646.AURA_OP_MAX, op));
      /* 활성화(지정 부활) 시 5m 집중 축소 트윈 (0.6s) */
      if (AURA.focusT > 0) AURA.focusT = Math.max(0, AURA.focusT - dt);
      const target = (AURA.focusT > 0) ? V5646.AURA_FOCUS_SCALE : 1.0;
      const rate = (1.0 - V5646.AURA_FOCUS_SCALE) / V5646.AURA_FOCUS_TWEEN_S;
      const diff = target - AURA.scale;
      if (Math.abs(diff) > 1e-4) AURA.scale += Math.max(-rate * dt, Math.min(rate * dt, diff)); else AURA.scale = target;
      const sideWu = V5646.AURA_PLANE_SIDE_M * V5646.WU_PER_M;
      AURA.group.scale.setScalar(sideWu * AURA.scale);
      /* 도트힐 3초마다 — 실전투(배틀 뷰 · playing) · 세아 본체가 파티에 있을 때만. 갤러리 감상 중힐 0 */
      if (!tg.gallery && state.playing && state.view === 'battle') {
        AURA.healT += dt;
        if (AURA.healT >= V5646.HEAL_TICK_S) { AURA.healT -= V5646.HEAL_TICK_S; v5646AuraHeal(u); }
      } else { AURA.healT = 0; }
    } catch (e) { try { v56Err('v5646auraTick', e); } catch (e2) {} }
  }

  function v5646AuraInfo() {
    const tg = v5646SeaPresenter();
    const sc = AURA.scale;
    const tex = AURA.tex; const img = tex && tex.image;
    return {
      ver: V5646.VER, active: !!tg, gallery: AURA.gallery, ownerCid: AURA.ownerCid,
      visible: !!(AURA.group && AURA.group.visible), mesh: !!AURA.mesh,
      planeSideM: V5646.AURA_PLANE_SIDE_M, planeSideWu: +(V5646.AURA_PLANE_SIDE_M * V5646.WU_PER_M).toFixed(4),
      scale: +sc.toFixed(4), radiusM: +(V5646.AURA_RADIUS_M * sc).toFixed(3), innerM: +(V5646.AURA_INNER_M * sc).toFixed(3), radiusWu: +(V5646.AURA_RADIUS_M * sc * V5646.WU_PER_M).toFixed(4),
      focused: AURA.focusT > 0, focusRemainSec: +AURA.focusT.toFixed(2), focusUntil: AURA.focusUntil || null, focusCount: (state.v5646AuraFocusCount || 0),
      rotationDeg: +((AURA.rot * 180 / Math.PI) % 360).toFixed(3), rotDegPerSec: V5646.AURA_ROT_DEG_S,
      opacity: AURA.mat ? +AURA.mat.opacity.toFixed(4) : null, opMin: V5646.AURA_OP_MIN, opMax: V5646.AURA_OP_MAX,
      textureLoaded: !!(img && img.width), texW: img ? img.width : 0, texH: img ? img.height : 0, texSrc: (img && img.src) ? String(img.src).split('/').slice(-1)[0] : null, texErr: AURA.texErr,
      worldPos: AURA.group ? [+AURA.group.position.x.toFixed(3), +AURA.group.position.y.toFixed(3), +AURA.group.position.z.toFixed(3)] : null,
      healTickS: V5646.HEAL_TICK_S, ticks: AURA.ticks, lastHeal: AURA.lastHeal ? { at: AURA.lastHeal.at, focused: AURA.lastHeal.focused, rOuterM: AURA.lastHeal.rOuterM, rInnerM: AURA.lastHeal.rInnerM, healedAny: AURA.lastHeal.healedAny, hits: AURA.lastHeal.hits } : null,
      passive: { magicMul: V5646.SEA_MAGIC_MUL, basicMul: V5646.SEA_BASIC_MUL, innerPct: { ally: 3, self: 5 }, outerPct: { ally: 1.5, self: 3 }, focusNote: '활성화(유저 지정 부활) 시 10m→5m 집중 축소 · 5m 이내 전원 3%/본인 5%' },
    };
  }

  /* ───────────────────────── 2) 세아 패시브 데미지 규칙 — 공격 마법 70% · 기본 공격 +15% ───────────────────────── */
  const _v5646OrigDealAllyHit = dealAllyHit;
  dealAllyHit = function (u, e, isSkill, dmgScale) {
    try {
      if (u && u.comp && u.comp.key === 'sea') {
        const c = u.comp, a0 = c.atk, s0 = c.skillPow;
        if (isSkill) c.skillPow = s0 * V5646.SEA_MAGIC_MUL; else c.atk = a0 * V5646.SEA_BASIC_MUL;
        try {
          const r = _v5646OrigDealAllyHit.apply(this, arguments);
          state.lastV5646SeaDmg = { at: nowMs(), cid: c.id, isSkill: !!isSkill, magicMul: isSkill ? V5646.SEA_MAGIC_MUL : null, basicMul: isSkill ? null : V5646.SEA_BASIC_MUL, baseAtk: a0, baseSkillPow: s0 };
          return r;
        } finally { c.atk = a0; c.skillPow = s0; }
      }
    } catch (err) {}
    return _v5646OrigDealAllyHit.apply(this, arguments);
  };

  /* ───────────────────────── 3) 버프(방어 +N · MR +N) + damageAlly 래퍼 — 은혜의 빛줄기 / 신성 정령 ───────────────────────── */
  const BUFFS = [];   /* { cid, kind, def, mr, until, at } */
  function v5646AddBuff(cid, kind, defAdd, mrAdd, sec) {
    if (!cid) return null;
    try { for (let i = BUFFS.length - 1; i >= 0; i--) if (BUFFS[i] && BUFFS[i].cid === cid && BUFFS[i].kind === kind) BUFFS.splice(i, 1); } catch (e) {}
    const b = { cid: cid, kind: kind || 'grace', def: Math.max(0, defAdd || 0), mr: Math.max(0, mrAdd || 0), sec: sec || 10, at: nowMs(), until: nowMs() + (sec || 10) * 1000 };
    BUFFS.push(b);
    state.lastV5646Buff = { at: b.at, cid: b.cid, kind: b.kind, def: b.def, mr: b.mr, sec: b.sec, until: b.until };
    return b;
  }
  function v5646BuffTotals(c) {
    const out = { def: 0, mr: 0, kinds: [] }; const now = nowMs(); const cid = c && c.id;
    for (let i = BUFFS.length - 1; i >= 0; i--) {
      const b = BUFFS[i]; if (!b) continue;
      if (b.until <= now) { BUFFS.splice(i, 1); continue; }
      if (cid && b.cid === cid) { out.def += b.def || 0; out.mr += b.mr || 0; out.kinds.push(b.kind); }
    }
    return out;
  }
  const _v5646OrigDamageAlly = damageAlly;
  damageAlly = function (u, raw, atkLv) {
    try {
      if (u && u.comp) {
        const b = v5646BuffTotals(u.comp);
        if (b.def || b.mr) {
          const c = u.comp, d0 = c.def, m0 = c.mr;
          c.def = d0 + b.def; c.mr = Math.min(70, m0 + b.mr);
          try { return _v5646OrigDamageAlly.apply(this, arguments); } finally { c.def = d0; c.mr = m0; }
        }
      }
    } catch (err) {}
    return _v5646OrigDamageAlly.apply(this, arguments);
  };
  function v5646BuffsInfo() {
    const now = nowMs(); const out = [];
    for (let i = BUFFS.length - 1; i >= 0; i--) { const b = BUFFS[i]; if (!b || b.until <= now) { BUFFS.splice(i, 1); continue; } out.push({ cid: b.cid, kind: b.kind, def: b.def, mr: b.mr, remainSec: +((b.until - now) / 1000).toFixed(2) }); }
    return out;
  }

  /* ───────────────────────── 4) 「은혜의 빛줄기」 (마법사 공용 생존기 · 쿨 45초) ───────────────────────── */
  function v5646GraceCast(u, c) {
    if (!u || !c) return null;
    const isSea = c.key === 'sea';
    const factor = isSea ? 1.0 : 0.5;
    const defAdd = isSea ? 5 : (2 + Math.round(Math.random()));          /* 일반 마법사 50% → 방어 +2~3 */
    const healLo = isSea ? 60 : 30, healHi = isSea ? 90 : 45;            /* 일반 마법사 50% → HP 30~45 */
    const roll = Math.max(healLo, Math.min(healHi, Math.round((typeof rand === 'function' ? rand(healLo, healHi) : (healLo + healHi) / 2))));
    const before = u.hp; u.hp = Math.min(c.hpMax, u.hp + roll); const healed = Math.max(0, Math.round(u.hp - before));
    const buff = v5646AddBuff(c.id, 'grace', defAdd, 0, V5646.GRACE_DEF_SEC);
    try { const hh = (MODELS[u.kind] ? MODELS[u.kind].nativeH * uBase(u) : 0.9) * 0.8; spawnFloater(u.x, hh, u.z, '+' + healed + ' · 방어 +' + defAdd, 'heal', isSea ? '#fff4d6' : '#bfe6c8', u.id); } catch (eF) {}
    try { spawnRing(u.x, u.z, 0xfff4d6, 0.16, 1.15, 0.5, 0.03, 0.85); spawnPillar(u.x, u.z, uBase(u), 0xfff6e2, 0.65, 0.26); } catch (eR) {}
    const rec = { at: nowMs(), cid: c.id, name: c.name, key: c.key, isSea: isSea, factor: factor, defAdd: defAdd, mrAdd: 0, healRoll: roll, healed: healed, hpBefore: Math.round(before), hpAfter: Math.round(u.hp), hpMax: Math.round(c.hpMax), buffSec: V5646.GRACE_DEF_SEC, buffUntil: buff ? buff.until : null, cdSec: V5646.GRACE_CD_S };
    state.lastV5646Grace = rec;
    return rec;
  }
  const _v5646OrigSharedCast = v5631SharedCast;
  v5631SharedCast = function (u, c, e, dmg, hitY, hs) {
    const rec = _v5646OrigSharedCast.apply(this, arguments);
    try {
      const sk = V5631_BY_ID[hs && hs.id];
      if (sk && sk.id === V5646.SKILL_GRACE && u && c) {
        const gr = v5646GraceCast(u, c);
        if (rec && gr) rec.graceRay = gr;
      }
      if (sk && sk.id === V5646.SKILL_SPIRIT && c) {
        const sp = v5646EnsureSpirit(c, true);
        if (rec) rec.spiritSummon = sp ? { el: sp.el, elKo: V5646.EL_KO[sp.el], ownerCid: c.id, respawned: true, unitId: sp.unit ? sp.unit.id : null } : { error: 'spawn_pending' };
      }
    } catch (err) { try { window.__errors && window.__errors.push('v5646shared:' + (err && err.message)); } catch (e2) {} }
    return rec;
  };

  /* ───────────────────────── 5) 「정령 소환」 — 습득 시 5속성 각인 (세아는 어둠 제외) ───────────────────────── */
  const _v5646OrigCanUseClass = v5631CanUseClass;
  v5631CanUseClass = function (c, sk) {
    if (!_v5646OrigCanUseClass(c, sk)) return false;
    if (sk && sk.epicPlusOnly) { const rank = (GRADES[c.grade] || {}).rank || 0; if (rank < 3) return false; }   /* 영웅 이상 등급의 마법사만 */
    return true;
  };
  function v5646ElementMap(ensure) {
    if (!save) return {};
    if (!save.v5646Elemental || typeof save.v5646Elemental !== 'object' || Array.isArray(save.v5646Elemental)) { if (!ensure) return {}; save.v5646Elemental = {}; }
    return save.v5646Elemental;
  }
  function v5646HasSpiritSkill(c) {
    try { if (!c) return false; const m = v5631SkillMap(false); return !!(m && m[c.id] && m[c.id][V5646.SKILL_SPIRIT]); } catch (e) { return false; }
  }
  function v5646ImprintElement(c) {
    if (!c) return null;
    const S = v5646ElementMap(true);
    if (S[c.id] && S[c.id].el && V5646.ELEMENTS.indexOf(S[c.id].el) >= 0) return S[c.id];
    let pool = V5646.ELEMENTS.slice();
    /* 성녀 예외 규칙 (#86998) — "성녀가 뽑으면 어둠은 패스" → 세아는 어둠 제외 4속성 중 랜덤 각인 */
    if (c.key === 'sea') pool = pool.filter(function (el) { return el !== 'dark'; });
    const el = pool[Math.floor(Math.random() * pool.length)];
    const rec = { el: el, at: nowMs(), locked: true, pool: pool.slice(), seaExcludesDark: c.key === 'sea' };
    S[c.id] = rec;
    return rec;
  }
  function v5646ElementOf(c) {
    if (!c || !v5646HasSpiritSkill(c)) return null;
    const r = v5646ImprintElement(c);
    return r ? r.el : null;
  }
  const _v5646OrigLearn = v5631Learn;
  v5631Learn = function (c, bookId) {
    const r = _v5646OrigLearn.apply(this, arguments);
    try {
      if (r && r.ok && r.skillId === V5646.SKILL_SPIRIT && c) {
        const rec = v5646ImprintElement(c);
        if (rec) { r.element = rec.el; r.elementKo = V5646.EL_KO[rec.el]; r.elementPool = rec.pool.slice(); }
      }
    } catch (e) {}
    return r;
  };

  /* ───────────────────────── 6) 정령 3D — JIU_ELEMENTAL_TINT 적용 (shadowBlob OFF · castShadow/receiveShadow OFF · floatBone) ───────────────────────── */
  if (!V5630_ART[V5646.ART_HYMN]) {
    V5630_ART[V5646.ART_HYMN] = { url: 'assets/vfx/sea_hymn_4x4_sheet.webp?v=5646', anchors: new Array(16).fill(0.80) };
  }
  function v5646TintLib() { return window.JIU_ELEMENTAL_TINT || null; }
  function v5646StyleSpirit(su, el) {
    try {
      const T = v5646TintLib(); const cfg = T && T.params ? T.params[el] : null;
      if (!cfg) return { applied: 0, el: el, error: 'no_tint_params' };
      const ms = unitBodyMats(su);
      let n = 0;
      ms.forEach(function (m) { try { T.apply(m, cfg); n++; } catch (e) {} });
      try { collectFlashMats(su); } catch (e2) {}
      su._v5646Tint = { el: el, applied: n, key: (ms[0] && ms[0].customProgramCacheKey) ? String(ms[0].customProgramCacheKey()) : null };
      return su._v5646Tint;
    } catch (e) { return { applied: 0, el: el, error: String(e && e.message || e) }; }
  }

  /* 정령 유닛 목록 — state.v5646Spirits (카리나 소환수 state.summonUnits 와 분리: 리더 교체·카리나 패시브 정리와 충돌 0) */
  function v5646SpiritList() { if (!state.v5646Spirits) state.v5646Spirits = []; return state.v5646Spirits; }
  function v5646OwnerUnit(cid) {
    try { if (typeof partyUnits !== 'undefined' && partyUnits) { for (let i = 0; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && u.comp && u.comp.id === cid && u.alive) return u; } } } catch (e) {}
    return null;
  }
  function v5646SpiritsOf(cid) { return v5646SpiritList().filter(function (s) { return s && s.ownerCid === cid; }); }
  function v5646RemoveSpirit(sp, quiet) {
    if (!sp) return;
    const arr = v5646SpiritList(); const i = arr.indexOf(sp); if (i >= 0) arr.splice(i, 1);
    try {
      if (sp.unit) {
        const su = sp.unit;
        if (su.aura) { su.aura.visible = false; try { su.aura.traverse(function (o) { if (o.geometry && o.geometry !== aoGeo) o.geometry.dispose(); if (o.material && o.material !== aoMat) o.material.dispose(); }); } catch (eA2) {} }
        scene.remove(su.root);
        /* GL 자원 정리 (유닛별 클론 재질 · 슬래시 · 스폰 fx) — 반복 소환 시 소프트웨어 GL 메모리 누수 0 */
        try { if (su.slash && su.slash.material) su.slash.material.dispose(); } catch (eS2) {}
        try { if (su.rig && su.rig.cloned && su.rig.mats) su.rig.mats.forEach(function (m) { if (m) { try { m.dispose(); } catch (eM) {} } }); } catch (eR2) {}
        try { if (su.fx) { su.root.remove(su.fx.group); su.fx.m1.dispose(); su.fx.m2.dispose(); su.fx = null; } } catch (eF2) {}
      }
    } catch (e) {}
    sp.alive = false;
  }
  function v5646SpawnSpiritUnit(c, el, ownerU) {
    const mk = V5646.EL_MODEL; const M = MODELS[mk]; if (!M || !RIG_TEMPLATES[mk] || !state.loaded[mk]) return null;
    const base = M.base * V5646.EL_BASE_SCALE;
    const side = (Math.random() < 0.5 ? -1 : 1) * 0.62;
    let fp = null; try { fp = (typeof freePoint === 'function') ? freePoint((ownerU.x || 0) + side, (ownerU.z || 0) - 0.42) : null; } catch (e1) { fp = null; }
    if (!fp) fp = { x: (ownerU.x || 0) + side, z: (ownerU.z || 0) - 0.42 };
    const hex = V5646.EL_HEX[el] || 0xbfe8ff;
    const v = makeVisualUnit(mk, base, fp.x, fp.z, 0, { slashColor: hex });
    const su = Object.assign(v, {
      id: ++uidSeq, isEnemy: false, isSummon: false, isV5646Spirit: true, isLeader: false, comp: null, kind: mk, base: base, slot: 0, ghostPass: true,
      x: fp.x, z: fp.z, yaw: 0, targetYaw: 0, moving: false, walkSpeed: 0, phase: rand(0, 6.28),
      alive: true, hp: 100, hpMax: 100, atk: 10, attackT: -1, attackDur: 0.62, swingDir: 1, atkT: rand(0.2, 0.7), skillCd: 99, castSkill: false, hitDone: false, target: null,
      outOfCombatT: 99, flashT: 0, dieT: 0, downT: 0, invulnT: 0, punchT: 0, kbT: 0, kbvx: 0, kbvz: 0, fadeT: 0, fadeDur: 0.7,
      aura: null, seirenAura: null, swordAura: null, flashMats: [], plateEl: null, gallery: false, fx: null, occlK: 0, shadeK: 0,
    });
    /* shadowBlob OFF (부유형 그림자 0%) · castShadow/receiveShadow OFF */
    try { if (su.ao) { su.ao.visible = false; su.ao.scale.set(0.0001, 0.0001, 1); } } catch (eAo) {}
    try { su.root.traverse(function (o) { if (o && (o.isMesh || o.isSkinnedMesh)) { o.castShadow = false; o.receiveShadow = false; } }); } catch (eKS) {}
    const tint = v5646StyleSpirit(su, el);
    try { su.aura = makeGradeAura(hex); su.aura.scale.setScalar(base); su.root.add(su.aura); } catch (eA) {}
    try { attachSpawnFx(su); } catch (eS) {}
    try { spawnRing(fp.x, fp.z, hex, 0.2, 1.1, 0.55, 0.03, 0.72); spawnBurst(fp.x, 0.4, fp.z, hex, 10, 0.8, 0.08, 0.5, 0.8); } catch (eB) {}
    return { su: su, tint: tint };
  }
  function v5646EnsureSpirit(c, force) {
    try {
      if (!c || !save) return null;
      if (!v5646HasSpiritSkill(c)) return null;
      const el = v5646ElementOf(c);
      if (!el) return null;
      const ownerU = v5646OwnerUnit(c.id);
      if (!ownerU) return null;
      if (!state.loaded[V5646.EL_MODEL] || !RIG_TEMPLATES[V5646.EL_MODEL]) {
        if (!state.v5646SpiritLoading) { state.v5646SpiritLoading = true; try { loadOne(V5646.EL_MODEL).then(function () { state.v5646SpiritLoading = false; }).catch(function () { state.v5646SpiritLoading = false; }); } catch (e0) { state.v5646SpiritLoading = false; } }
        return null;
      }
      let sp = v5646SpiritsOf(c.id)[0] || null;
      if (sp && sp.alive && sp.unit && sp.el === el && !force) return sp;
      if (sp) v5646RemoveSpirit(sp, true);   /* 속성 변경/강제 재소환 */
      const made = v5646SpawnSpiritUnit(c, el, ownerU);
      if (!made) return null;
      const now = nowMs();
      sp = {
        ownerCid: c.id, ownerKey: c.key, ownerName: c.name, el: el, elKo: V5646.EL_KO[el], hex: V5646.EL_HEX[el] || 0xbfe8ff,
        unit: made.su, tint: made.tint, alive: true, spawnedAt: now, respawnT: 0,
        tFire: 0, tLight: 0, tFrost: 0, tHoly: 0, tDark: 0, tHolyAtk: 0,
        counters: { fire: 0, lightning: 0, shockTicks: 0, frost: 0, frostMissiles: 0, holyBuff: 0, holyAtk: 0, darkDebuff: 0 },
        last: { fire: null, lightning: null, shock: null, frost: null, holyBuff: null, holyAtk: null, darkDebuff: null },
      };
      v5646SpiritList().push(sp);
      state.lastV5646SpiritSpawn = { at: now, ownerCid: c.id, ownerName: c.name, el: el, elKo: V5646.EL_KO[el], unitId: made.su.id, tint: made.tint };
      try { spawnFloater(ownerU.x, (MODELS[ownerU.kind] ? MODELS[ownerU.kind].nativeH * uBase(ownerU) : 0.9) + 0.32, ownerU.z, '정령 소환 — ' + V5646.EL_KO[el] + ' 정령!', 'skillname', '#' + hex.toString(16).padStart(6, '0'), 6000 + (ownerU.id || 0)); } catch (eF) {}
      return sp;
    } catch (e) { try { window.__errors && window.__errors.push('v5646spawn:' + (e && e.message)); } catch (e2) {} return null; }
  }
  function v5646SpiritHit(ownerU, sp, e, dmg, tag) {
    try {
      if (!e || e.dying || e.hp <= 0) return 0;
      const col = '#' + (sp.hex || 0xffffff).toString(16).padStart(6, '0');
      const applied = v5630ApplyDamage(ownerU, e, Math.max(1, Math.round(dmg * rand(0.92, 1.08))), col, sp.hex, { power: tag === 'fire' ? 1.8 : 1.2 });
      return applied;
    } catch (e1) { return 0; }
  }
  function v5646SpiritTick(dt, t) {
    try {
      const list = v5646SpiritList();
      /* 각인 정령 유지 — 정령 소환을 습득한 마법사가 파티에 있으면 상시 소환(사망·분리 시 15초 재소환) */
      if (state.playing && state.view === 'battle' && typeof partyUnits !== 'undefined' && partyUnits) {
        for (let i = 0; i < partyUnits.length; i++) {
          const u = partyUnits[i]; if (!u || !u.comp || !u.alive) continue;
          if (!v5646HasSpiritSkill(u.comp)) continue;
          const has = list.some(function (s) { return s && s.ownerCid === u.comp.id && s.alive; });
          if (has) continue;
          const st = state.v5646SpiritRespawnT = state.v5646SpiritRespawnT || {};
          if (st[u.comp.id] > 0) { st[u.comp.id] -= dt; continue; }
          if (st[u.comp.id] == null) st[u.comp.id] = 0.35;   /* 첫 소환 0.35초 뒤 */
          else { st[u.comp.id] = 0; v5646EnsureSpirit(u.comp); }
        }
      }
      /* 감전(번개 정령 도트딜) — enemies 의 v5646Shock */
      if (typeof enemies !== 'undefined' && enemies) {
        const now = nowMs();
        for (let i = 0; i < enemies.length; i++) {
          const e = enemies[i]; if (!e || e.dying || e.hp <= 0) continue;
          const sh = e.v5646Shock; if (!sh || sh.until <= now) { if (sh) delete e.v5646Shock; continue; }
          sh.acc = (sh.acc || 0) + dt;
          if (sh.acc >= V5646.EL_SHOCK_TICK_S) {
            sh.acc -= V5646.EL_SHOCK_TICK_S;
            const ou = v5646OwnerUnit(sh.ownerCid) || karinaUnit || null;
            try { const ap = v5630ApplyDamage(ou, e, Math.max(1, Math.round(sh.perTick || 1)), '#8a7dff', 0x8a7dff, { power: 1.0 }); state.lastV5646Shock = { at: now, enemy: e.variant || e.kind, dmg: ap, ownerCid: sh.ownerCid }; if (sh.sp) { sh.sp.counters.shockTicks++; sh.sp.last.shock = state.lastV5646Shock; } } catch (eS) {}
          }
        }
      }
      for (let si = list.length - 1; si >= 0; si--) {
        const sp = list[si]; if (!sp) continue;
        const ownerU = v5646OwnerUnit(sp.ownerCid);
        if (!ownerU || !sp.alive || !sp.unit) { v5646RemoveSpirit(sp, true); if (ownerU) { const st = state.v5646SpiritRespawnT = state.v5646SpiritRespawnT || {}; if (!(st[sp.ownerCid] > 0)) st[sp.ownerCid] = V5646.EL_RESPAWN_S; } continue; }
        const su = sp.unit; sp.t = (sp.t == null ? 0 : sp.t);
        /* 부유 모션 — JIU_ELEMENTAL_TINT.floatBone (BoneRoot X±6° · Y±20° · bob 0.03m · 3.0s) */
        try {
          if (!sp.bones) { sp.bones = []; if (su.rig && su.rig.info && su.rig.info.bones) { for (const k in su.rig.info.bones) sp.bones.push(su.rig.info.bones[k]); } }
          const T = v5646TintLib(); if (T && T.floatBone && sp.bones && sp.bones.length) { T.floatBone(sp.bones, t || 0, { root: su.root, baseY: 0, bobM: 0.03, tiltDeg: 6, yawDeg: 20, periodS: 3.0 }); sp.floatTick = (sp.floatTick || 0) + 1; }
        } catch (eFl) {}
        if (!state.playing || state.view !== 'battle') { su.moving = false; su.walkSpeed = 0; try { animateUnit(su, dt, t); } catch (eAn) {} continue; }
        /* 타겟 — 주인 반경 6.5wu 내 가장 가까운 적 (안전구역 제외) */
        let tgt = (su.target && !su.target.dying && su.target.hp > 0 && Math.hypot(su.target.x - ownerU.x, su.target.z - ownerU.z) < 7.0) ? su.target : null;
        if (!tgt) {
          let bd = 6.5 * 6.5;
          for (let k = 0; k < enemies.length; k++) {
            const e = enemies[k]; if (!e || e.dying || e.hp <= 0) continue;
            if (safeZoneAtWorld(e.x, e.z) || safeZoneAtWorld(ownerU.x, ownerU.z)) continue;
            const dOwn = Math.hypot(e.x - ownerU.x, e.z - ownerU.z); if (dOwn > 6.5) continue;
            const d2 = (e.x - su.x) * (e.x - su.x) + (e.z - su.z) * (e.z - su.z);
            if (d2 < bd) { bd = d2; tgt = e; }
          }
        }
        su.target = tgt;
        if (tgt) {
          const d = Math.hypot(tgt.x - su.x, tgt.z - su.z), rng = V5646.EL_RANGE * 1.15;
          if (d > rng) {
            const step = Math.min(V5646.EL_MOVE_SPD * dt, d - rng + 0.02);
            if (step > 0) {
              const dx = tgt.x - su.x, dz = tgt.z - su.z;
              let mdir = null; try { mdir = (typeof ghostMoveTo === 'function') ? ghostMoveTo(su, tgt.x, tgt.z, step) : null; } catch (eG) {}
              if (!mdir) { su.x += dx / (d || 1) * step; su.z += dz / (d || 1) * step; }
              su.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz); su.yaw += shortest(su.targetYaw - su.yaw) * Math.min(1, dt * 10);
              su.moving = true; su.walkSpeed = 0.9;
            }
          } else {
            su.moving = false; su.walkSpeed = 0;
            try { faceTarget(su, tgt.x, tgt.z, dt, 12); } catch (eFt) {}
          }
          /* 속성별 행동 */
          const pow = Math.max(1, ownerU.comp ? ownerU.comp.skillPow : 20);
          sp.tFire += dt; sp.tLight += dt; sp.tFrost += dt; sp.tHoly += dt; sp.tDark += dt; sp.tHolyAtk += dt;
          const hexStr = '#' + (sp.hex || 0xffffff).toString(16).padStart(6, '0');
          if (sp.el === 'fire') {
            if (sp.tFire >= V5646.EL_FIRE_CD_S) {
              sp.tFire = 0;
              const dmg = pow * V5646.EL_FIRE_COEF;
              const ap = v5646SpiritHit(ownerU, sp, tgt, dmg, 'fire');
              sp.counters.fire++; sp.last.fire = { at: nowMs(), target: tgt.variant || tgt.kind, targetId: tgt.id, dmg: ap, coef: V5646.EL_FIRE_COEF, cdSec: V5646.EL_FIRE_CD_S };
              state.lastV5646Fire = sp.last.fire;
              try { v5644SkillFlipMatch('fireball', tgt.x, tgt.z, { size: 1.5, tag: 'spirit_fire' }); spawnSpark(tgt.x, 0.5, tgt.z, sp.hex, 0.34, 0.18); } catch (eFx) {}
              try { su.attackT = 0; su.attackDur = 0.5; su.hitDone = true; su.swingDir = Math.random() < 0.5 ? 1 : -1; } catch (eAt) {}
            }
          } else if (sp.el === 'lightning') {
            if (sp.tLight >= V5646.EL_LIGHTNING_CD_S) {
              sp.tLight = 0;
              const dmg = pow * V5646.EL_LIGHTNING_COEF;
              const ap = v5646SpiritHit(ownerU, sp, tgt, dmg, 'lightning');
              tgt.v5646Shock = { until: nowMs() + V5646.EL_SHOCK_SEC * 1000, perTick: Math.max(1, Math.round(pow * V5646.EL_SHOCK_COEF)), acc: 0, ownerCid: sp.ownerCid, sp: sp };
              sp.counters.lightning++; sp.last.lightning = { at: nowMs(), target: tgt.variant || tgt.kind, targetId: tgt.id, dmg: ap, coef: V5646.EL_LIGHTNING_COEF, cdSec: V5646.EL_LIGHTNING_CD_S, shockPerTick: tgt.v5646Shock.perTick };
              state.lastV5646Lightning = sp.last.lightning;
              try { v5644SkillFlipMatch('magic_lightning_bolt', tgt.x, tgt.z, { size: 1.4, tag: 'spirit_lightning' }); spawnSpark(tgt.x, 0.5, tgt.z, sp.hex, 0.3, 0.16); } catch (eFx) {}
              try { su.attackT = 0; su.attackDur = 0.42; su.hitDone = true; } catch (eAt) {}
            }
          } else if (sp.el === 'frost') {
            if (sp.tFrost >= V5646.EL_FROST_CD_S) {
              sp.tFrost = 0;
              const dmg1 = pow * V5646.EL_FROST_COEF; const hits = [];
              for (let mi = 0; mi < V5646.EL_FROST_MISSILES; mi++) {
                const ap = v5646SpiritHit(ownerU, sp, tgt, dmg1, 'frost');
                hits.push(ap); sp.counters.frostMissiles++;
                try { v5644SkillFlipMatch('frost_spike', tgt.x + (mi ? 0.25 : -0.25), tgt.z + (mi ? -0.2 : 0.2), { size: 1.25, delay: mi * 0.14, tag: 'spirit_frost' }); } catch (eFx) {}
              }
              tgt.v5646Slow = { pct: V5646.EL_SLOW_PCT, until: nowMs() + V5646.EL_SLOW_SEC * 1000, ownerCid: sp.ownerCid };
              sp.counters.frost++; sp.last.frost = { at: nowMs(), target: tgt.variant || tgt.kind, targetId: tgt.id, hits: hits, missiles: V5646.EL_FROST_MISSILES, coef: V5646.EL_FROST_COEF, slowPct: V5646.EL_SLOW_PCT, slowSec: V5646.EL_SLOW_SEC, cdSec: V5646.EL_FROST_CD_S };
              state.lastV5646Frost = sp.last.frost;
              try { spawnSpark(tgt.x, 0.5, tgt.z, sp.hex, 0.28, 0.16); } catch (eSp) {}
              try { su.attackT = 0; su.attackDur = 0.5; su.hitDone = true; } catch (eAt) {}
            }
          } else if (sp.el === 'holy') {
            if (sp.tHoly >= V5646.EL_HOLY_CD_S) {
              sp.tHoly = 0;
              const targets = [];
              const plist = (typeof partyUnits !== 'undefined' && partyUnits) ? partyUnits : [];
              for (let pi = 0; pi < plist.length; pi++) {
                const pu = plist[pi]; if (!pu || !pu.alive || !pu.comp) continue;
                v5646AddBuff(pu.comp.id, 'holy_spirit', V5646.EL_HOLY_DEF, V5646.EL_HOLY_MR, V5646.EL_HOLY_SEC);
                targets.push({ cid: pu.comp.id, name: pu.comp.name, key: pu.comp.key });
                try { const hh = (MODELS[pu.kind] ? MODELS[pu.kind].nativeH * uBase(pu) : 0.9) * 0.82; spawnFloater(pu.x, hh, pu.z, '방어 +5 · MR +10', 'heal', '#fff4d6', pu.id); } catch (eFl2) {}
                try { spawnRing(pu.x, pu.z, 0xfff4d6, 0.12, 0.9, 0.4, 0.03, 0.7, true); } catch (eRg) {}
              }
              sp.counters.holyBuff++; sp.last.holyBuff = { at: nowMs(), targets: targets, def: V5646.EL_HOLY_DEF, mr: V5646.EL_HOLY_MR, sec: V5646.EL_HOLY_SEC, cdSec: V5646.EL_HOLY_CD_S };
              state.lastV5646HolyBuff = sp.last.holyBuff;
              try { v5644SkillFlipMatch('sacred_slash', su.x, su.z, { size: 1.8, tag: 'spirit_holy_buff' }); } catch (eFx) {}
            }
            /* 세아 × 신성 정령 전용 시너지 — 번개 정령과 동일 1타 데미지 · 0.5× 공격 속도 기본 공격 추가 */
            if (ownerU.comp && ownerU.comp.key === 'sea') {
              const interval = V5646.EL_LIGHTNING_CD_S / V5646.EL_HOLY_ATTACK_SPEED_MUL;   /* 1.25s ÷ 0.5 = 2.5s 간격 = 0.5× 공격 속도 */
              if (sp.tHolyAtk >= interval) {
                sp.tHolyAtk = 0;
                const dmg = pow * V5646.EL_HOLY_ATTACK_COEF;   /* 번개 정령 1타와 동일 계수 0.45 */
                const ap = v5646SpiritHit(ownerU, sp, tgt, dmg, 'holy');
                sp.counters.holyAtk++; sp.last.holyAtk = { at: nowMs(), target: tgt.variant || tgt.kind, targetId: tgt.id, dmg: ap, coef: V5646.EL_HOLY_ATTACK_COEF, intervalSec: +interval.toFixed(3), speedMul: V5646.EL_HOLY_ATTACK_SPEED_MUL };
                state.lastV5646HolyAtk = sp.last.holyAtk;
                try { v5644SkillFlipMatch('arcane_bolt', tgt.x, tgt.z, { size: 1.2, tag: 'spirit_holy_atk' }); spawnSpark(tgt.x, 0.5, tgt.z, 0xfff4d6, 0.24, 0.14); } catch (eFx) {}
                try { su.attackT = 0; su.attackDur = 0.42; su.hitDone = true; } catch (eAt) {}
              }
            }
          } else if (sp.el === 'dark') {
            if (sp.tDark >= V5646.EL_DARK_CD_S) {
              sp.tDark = 0;
              const hitList = []; const hitIds = [];
              for (let ei = 0; ei < enemies.length; ei++) {
                const en = enemies[ei]; if (!en || en.dying || en.hp <= 0) continue;
                if (Math.hypot(en.x - su.x, en.z - su.z) > 6.5) continue;
                en.v5646AtkDebuff = { amt: V5646.EL_DARK_ATK_AMT, until: nowMs() + V5646.EL_DARK_SEC * 1000, ownerCid: sp.ownerCid };
                hitList.push(en.variant || en.kind); hitIds.push(en.id);
                try { const eh = MODELS[en.kind] ? MODELS[en.kind].nativeH * uBase(en) * 0.7 : 0.5; spawnFloater(en.x, eh, en.z, '공격력 -5', 'skillname', '#c77dff', 5200 + (en.id || 0)); } catch (eF2) {}
              }
              sp.counters.darkDebuff++; sp.last.darkDebuff = { at: nowMs(), targets: hitList.length, targetIds: hitIds, amt: V5646.EL_DARK_ATK_AMT, sec: V5646.EL_DARK_SEC, cdSec: V5646.EL_DARK_CD_S };
              state.lastV5646DarkDebuff = sp.last.darkDebuff;
              try { v5644SkillFlipMatch('new_grasp_dead', su.x, su.z, { size: 1.8, tag: 'spirit_dark_debuff' }); } catch (eFx) {}
            }
          }
          /* 공격 모션 진행(고유 규칙 없음 — 시각용) */
          if (su.attackT >= 0) { su.attackT += dt; if (su.attackT >= su.attackDur) su.attackT = -1; }
        } else {
          /* 추종 — 주인 곁 */
          const off = (su.id % 2 ? 0.62 : -0.62);
          const fx2 = ownerU.x + off, fz2 = ownerU.z - 0.42;
          const ddx = fx2 - su.x, ddz = fz2 - su.z, dd = Math.hypot(ddx, ddz);
          if (dd > 5.0) { su.x = fx2; su.z = fz2; su.targetYaw = ownerU.yaw || 0; }
          else if (dd > 0.3) {
            const st2 = Math.min(1.55 * dt, dd - 0.25);
            let mdir2 = null; try { mdir2 = (typeof ghostMoveTo === 'function') ? ghostMoveTo(su, fx2, fz2, st2) : null; } catch (eG2) {}
            if (!mdir2) { su.x += ddx / (dd || 1) * st2; su.z += ddz / (dd || 1) * st2; }
            su.targetYaw = Math.atan2(mdir2 ? mdir2.x : ddx, mdir2 ? mdir2.z : ddz); su.yaw += shortest(su.targetYaw - su.yaw) * Math.min(1, dt * 9);
            su.moving = true; su.walkSpeed = 0.7;
          } else { su.moving = false; su.walkSpeed = 0; }
        }
        try { animateUnit(su, dt, t); } catch (eAn2) {}
      }
    } catch (e) { try { window.__errors && window.__errors.push('v5646spirittick:' + (e && e.message)); } catch (e2) {} }
  }
  function v5646SpiritsInfo() {
    const list = v5646SpiritList();
    return list.map(function (sp) {
      const su = sp.unit; const ownerU = v5646OwnerUnit(sp.ownerCid);
      let castShadowN = 0;
      try { su.root.traverse(function (o) { if (o && (o.isMesh || o.isSkinnedMesh) && (o.castShadow || o.receiveShadow)) castShadowN++; }); } catch (e) {}
      const mats = su ? unitBodyMats(su) : [];
      const m0 = mats[0] || null;
      return {
        ownerCid: sp.ownerCid, ownerName: sp.ownerName, ownerKey: sp.ownerKey, el: sp.el, elKo: sp.elKo, hex: '#' + (sp.hex || 0).toString(16).padStart(6, '0'),
        alive: !!sp.alive, unitId: su ? su.id : null, kind: su ? su.kind : null, base: su ? +su.base.toFixed(4) : null,
        x: su ? +su.x.toFixed(3) : null, z: su ? +su.z.toFixed(3) : null, distOwnerWu: (su && ownerU) ? +Math.hypot(su.x - ownerU.x, su.z - ownerU.z).toFixed(3) : null,
        aoVisible: !!(su && su.ao && su.ao.visible), castShadowN: castShadowN,
        tint: sp.tint || null, matCacheKey: m0 ? String(m0.customProgramCacheKey ? m0.customProgramCacheKey() : '') : null, matCount: mats.length,
        floatTicks: sp.floatTick || 0, target: su && su.target ? (su.target.variant || su.target.kind) : null,
        counters: Object.assign({}, sp.counters), last: JSON.parse(JSON.stringify(sp.last || {})),
      };
    });
  }

  /* ───────────────────────── 7) 「성서의 찬가」 액티브 — 유저 지정 부활 (12시간 실시간 쿨 · 자동 발동 절대 없음) ───────────────────────── */
  /*  설계 주석 (추후 유저 간 거래/대리 시전 확장 — #86600 "왜냐면 부활도 나중에 사고팔수잇거듬"):
      · 이 부활은 «절대 자동 발동하지 않는다». tick · AI · 소환 · 자동사냥 어디에서도 이 함수를 호출하지 않으며
        오직 유저의 직접 지정(전몰 명단의 「🕊️ 성서의 찬가로 부활」 버튼 = data-act="v5646-sea-revive" 또는 명시 API)만 실행한다.
      · save.v5646SeaRevive = { until, cdMs, ownerCid, ownerName, last:{fallenId,name,grade,lv}, trade:{...}, ledger:[...] }
        trade = { tradeable:true, serviceKey:'sea_revive', minPriceHint:800000, maxPerDay:2, open:true, note }
        ledger 각 항목 = { at, kind:'cast', via:'manual-designation', targetId, targetName, byCid, byName, tradeRef:null, lumen:0 }
        → 훗날 유저 간 거래/대리 시전을 붙일 때는 tradeRef 에 거래 ID 를 채우고, 이 ledger 가 정산 근거가 된다 (구조만 미리 잡아 둠 · 현 거래 기능은 없음).
      · 쿨타임은 Date.now() 기준 12시간 실시간 — 오프라인·재접속 중에도 흐른다. */
  function v5646SeaReviveState() { return (save && save.v5646SeaRevive && typeof save.v5646SeaRevive === 'object') ? save.v5646SeaRevive : null; }
  function v5646SeaReviveRemainMs() { const st = v5646SeaReviveState(); return (st && st.until) ? Math.max(0, st.until - Date.now()) : 0; }
  function v5646FindSeaComp() { try { return (save.owned || []).find(function (c) { return c && c.key === 'sea'; }) || null; } catch (e) { return null; } }
  function v5646SeaReviveInfo() {
    const st = v5646SeaReviveState(); const rem = v5646SeaReviveRemainMs();
    return {
      seaOwned: !!v5646FindSeaComp(), cdMs: V5646.SEA_REVIVE_CD_MS, remainMs: rem, remainSec: Math.ceil(rem / 1000), ready: rem <= 0,
      until: st ? st.until : null, ledger: st && Array.isArray(st.ledger) ? st.ledger.slice(-10) : [], trade: st ? st.trade : { tradeable: true, serviceKey: 'sea_revive', minPriceHint: 800000, maxPerDay: 2, open: true },
      autoCast: false, autoNote: '유저 지정 부활 — tick·AI·자동사냥 자동 발동 절대 없음', mpCost: 58,
      designNote: '유저 지정 부활(12h 실시간 쿨 · Date.now 영속) · 추후 유저 간 거래 가능 설계 주석·구조(trade + ledger) 포함',
    };
  }
  function v5646SeaRevive(fallenId) {
    try {
      if (!save) return { ok: false, reason: 'no_save' };
      const sea = v5646FindSeaComp();
      if (!sea) return { ok: false, reason: 'no_sea' };
      const f = (save.fallen || []).find(function (x) { return x && x.id === fallenId; });
      if (!f) return { ok: false, reason: 'not_found', fallenId: fallenId };
      if (Date.now() >= (f.expireAt || 0)) { try { expireFallenById(f.id); } catch (eEx) {} return { ok: false, reason: 'expired' }; }
      const cd = v5646SeaReviveRemainMs();
      if (cd > 0) { toastSafe('성서의 찬가 — 12시간 쿨타임 (' + fmtHMSms(cd) + ' 남음)', ''); return { ok: false, reason: 'cooldown', cdMs: cd, cdText: fmtHMSms(cd) }; }
      /* 세아가 필드에 있으면 MP 58 소모 (없으면 벤치 시전 — MP 무관) */
      const seaU = v5646SeaPartyUnit();
      if (seaU && (seaU.mp || 0) < 58) { toastSafe('성서의 찬가 — MP가 부족합니다 (필요 58)', ''); return { ok: false, reason: 'mp', mp: Math.round(seaU.mp || 0), need: 58 }; }
      if (seaU) seaU.mp = Math.max(0, seaU.mp - 58);
      const c = JSON.parse(JSON.stringify(f.data)); delete c.hp; delete c.mp;
      recalcComp(c);
      save.owned.push(c);
      save.fallen = save.fallen.filter(function (x) { return x.id !== f.id; });
      try { const mm = save.pickmeup && save.pickmeup.members && save.pickmeup.members[f.id]; if (mm) { mm.fallenUntil = 0; mm.fallenAt = 0; mm.fallenExpired = false; mm.autoRest = true; } } catch (ePm) {}
      let restored = 0;
      const lc = compById('karina');
      if (lc && save.saintLostExp > 0) { restored = Math.floor(save.saintLostExp); lc.exp = Math.floor(lc.exp || 0) + restored; save.saintLostExp = 0; }
      const prev = v5646SeaReviveState();
      const now = nowMs();
      const trade = { tradeable: true, serviceKey: 'sea_revive', minPriceHint: 800000, maxPerDay: 2, open: true, ownerCid: sea.id, ownerName: sea.name, note: '추후 유저 간 거래/대리 시전 확장용 구조 (현재 거래 기능 없음 — tradeRef 만 채우면 정산 ledger 로 사용)' };
      const ledger = (prev && Array.isArray(prev.ledger) ? prev.ledger.slice(-29) : []).concat([{ at: now, kind: 'cast', via: 'manual-designation', targetId: f.id, targetName: f.name, targetGrade: f.grade || null, targetLv: f.lv || 1, byCid: sea.id, byName: sea.name, tradeRef: null, lumen: 0 }]);
      save.v5646SeaRevive = { until: now + V5646.SEA_REVIVE_CD_MS, cdMs: V5646.SEA_REVIVE_CD_MS, ownerCid: sea.id, ownerName: sea.name, at: now, last: { fallenId: f.id, name: f.name, grade: f.grade || null, lv: f.lv || 1 }, trade: trade, ledger: ledger };
      try { pushFallenStory('성서의 찬가 — ' + f.name + '이(가) 유저 지정 부활로 돌아왔습니다 (12시간 쿨타임 시작' + (restored ? ' · 손실 경험치 +' + restored + ' 복구' : '') + ')', c); } catch (eSt) {}
      toastSafe('🕊️ 성서의 찬가 — ' + c.name + ' 부활! (유저 지정 · 12시간 쿨타임 시작 · MP 58)', 'gold');
      /* VFX — 성서의 찬가 4×4 플립북 + 진주빛 성광 + 장판 5m 집중 축소 */
      let fxId = null;
      try {
        const vx = seaU ? seaU.x : (karinaUnit ? karinaUnit.x : 0), vz = seaU ? seaU.z : (karinaUnit ? karinaUnit.z : 0);
        const fx = v5630Flip({ sheet: V5646.ART_HYMN, x: vx, z: vz, size: 3.4, gain: 1.08 });
        if (fx) fxId = fx.id;
        spawnRing(vx, vz, 0xfff4d6, 0.22, 1.7, 0.6, 0.03, 0.95);
        spawnPillar(vx, vz, seaU ? uBase(seaU) : 1, 0xfff6e2, 0.8, 0.32);
      } catch (eFx) {}
      state.v5646AuraFocusCount = (state.v5646AuraFocusCount || 0) + 1;
      v5646SetFocus(V5646.AURA_FOCUS_SEC);
      state.lastV5646SeaRevive = { at: now, fallenId: f.id, name: c.name, cid: c.id, until: save.v5646SeaRevive.until, cdMs: V5646.SEA_REVIVE_CD_MS, restored: restored, flipId: fxId, focusSec: V5646.AURA_FOCUS_SEC, ledgerLen: ledger.length };
      try { saveNow(); updateHud(); if (state.sheet === 'roster' || state.sheet === 'party' || state.sheet === 'shop') renderSheet(); } catch (eUi) {}
      return { ok: true, cid: c.id, name: c.name, until: save.v5646SeaRevive.until, remainMs: V5646.SEA_REVIVE_CD_MS, restored: restored, flipId: fxId, focusSec: V5646.AURA_FOCUS_SEC, trade: trade, ledgerLen: ledger.length };
    } catch (e) { return { ok: false, reason: 'error', error: String(e && e.message || e) }; }
  }
  window.v5646SeaRevive = v5646SeaRevive;

  /* 전몰 명단에 「성서의 찬가」 유저 지정 부활 섹션 (세아 보유 시) */
  const _v5646OrigFallenHtml = v56FallenHtml;
  v56FallenHtml = function () {
    let h = _v5646OrigFallenHtml.apply(this, arguments);
    try {
      if (save && v5646FindSeaComp()) {
        const list = (save && Array.isArray(save.fallen)) ? save.fallen : [];
        const cd = v5646SeaReviveRemainMs();
        h += '<div class="v56-sec" id="v5646SeaSec"><span>🕊️ 성서의 찬가 — 성녀 세아 · 유저 지정 부활</span><small>12시간 실시간 쿨타임 · 자동 발동 없음 · ' + (cd > 0 ? ('남은 <b data-v5646-sea-cd="1">' + fmtHMSms(cd) + '</b>') : '지정 부활 가능') + '</small></div>';
        if (!list.length) h += '<div class="v56-note">성서의 찬가로 되살릴 전몰 동료가 없습니다.</div>';
        else h += list.map(function (f) {
          const can = cd <= 0;
          return '<div class="v56-fallen" data-v5646-sea-row="' + escHtml(f.id) + '"><div class="t">' + escHtml(f.name) + ' · ' + escHtml((GRADES[f.grade] || {}).name || f.grade || '') + ' Lv.' + (f.lv || 1) + '</div>' +
            '<div class="s">유저 지정 부활 — 「성서의 찬가」 패시브 성역 5m 집중 축소 · 12시간 쿨타임</div>' +
            '<div style="margin-top:5px"><button class="v56-btn' + (can ? ' gold' : '') + '" type="button" data-act="v5646-sea-revive" data-id="' + escHtml(f.id) + '"' + (can ? '' : ' disabled') + '>' + (can ? '🕊️ 성서의 찬가로 부활' : ('쿨타임 ' + fmtHMSms(cd))) + '</button></div></div>';
        }).join('');
      }
    } catch (e) {}
    return h;
  };

  /* 세아 스킬 슬롯 1번 = 「성서의 찬가」 히든 고유(패시브+액티브 1개) · 자동 시전 없음(유저 지정 부활 전용) */
  const _v5646OrigSkillDefs = skillDefsOf;
  skillDefsOf = function (c) {
    let out = _v5646OrigSkillDefs.apply(this, arguments) || [];
    if (c && c.key === 'sea') out = out.filter(function (d) { return d && d.id !== 'main'; });
    return out;
  };
  const _v5646OrigHeroSkillSlots = heroSkillSlots;
  heroSkillSlots = function (c, u) {
    let out = _v5646OrigHeroSkillSlots.apply(this, arguments) || [];
    try {
      if (c && c.key === 'sea' && out.length) {
        const cdMs = v5646SeaReviveRemainMs(); const cd = cdMs / 1000, ready = cdMs <= 0;
        out[0] = { id: V5646.SKILL_HYMN, name: '성서의 찬가', kind: ready ? 'ready' : 'used', icon: 'assets/icons/icon_sea_hymn.webp?v=5646', color: '#ffe7a0', cd: cd, cdMax: 43200, ready: ready, mp: 58, passive: true,
          tip: '성서의 찬가 — 히든 고유(패시브+액티브 1개) · MP 58 · 패시브: 상시 이중 동심원 성역 장판(5m 이내 3초마다 아군 3%/본인 5% · 10m 이내 1.5%/본인 3% · 활성화 시 5m 집중) + 공격 마법 70% · 기본 공격 +15% · 액티브: 유저 지정 부활(12시간 실시간 쿨타임 · 자동 발동 없음 · 추후 거래 가능)' + (cdMs > 0 ? (' · 남은 ' + Math.ceil(cd) + '초') : ' · 지정 부활 가능') };
      }
    } catch (e) {}
    return out;
  };

  /* ───────────────────────── 8) 메인 루프 tick ───────────────────────── */
  window.v5646Tick = function (dt, t) {
    try { v5646AuraTick(Number(dt) || 0, t); } catch (e1) { try { v56Err('v5646aura', e1); } catch (e2) {} }
    try { v5646SpiritTick(Number(dt) || 0, t); } catch (e3) { try { v56Err('v5646spirit', e3); } catch (e4) {} }
    try { if (BUFFS.length) v5646BuffTotals(null); } catch (e5) {}
  };

  /* ───────────────────────── 9) 검증 API — window.__JIU3D__.v5646 ───────────────────────── */
  function v5646AttachApi() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5646 = {
        version: V5646.VER,
        cfg: function () { return JSON.parse(JSON.stringify(V5646)); },
        tint: function () { const T = v5646TintLib(); if (!T) return null; const out = {}; for (const k in T.params) out[k] = { rampShadow: T.params[k].rampShadow, rampHighlight: T.params[k].rampHighlight, rampCore: T.params[k].rampCore, rimTop: T.params[k].rimTop, glowColor: T.params[k].glowColor, rimStrength: T.params[k].rimStrength, rimPower: T.params[k].rimPower, opacity: T.params[k].opacity }; return { order: T.order.slice(), params: out }; },
        info: function () {
          const skG = V5631_BY_ID[V5646.SKILL_GRACE], skS = V5631_BY_ID[V5646.SKILL_SPIRIT];
          const uq = V5631_UNIQUES.find(function (x) { return x.id === V5646.SKILL_HYMN; });
          const sea = (save.owned || []).find(function (c) { return c && c.key === 'sea'; }) || null;
          return {
            title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
            errors: (window.__errors || []).length,
            maskVer: { bridge: MASK_SRC.bridge.ver, silver_citadel: MASK_SRC.silver_citadel.ver, highway: MASK_SRC.highway.ver, cherry_path: MASK_SRC.cherry_path.ver },
            seaUnique: uq ? { id: uq.id, name: uq.name, owner: uq.owner, tier: uq.tier, mp: uq.mp, cdSec: uq.cdSec, icon: uq.icon, ownerName: uq.ownerName } : null,
            grace: skG ? { id: skG.id, name: skG.name, tier: skG.tier, jobs: skG.jobs, mp: skG.mp, cdSec: skG.cdSec, sheet: skG.sheet, sheetSize: skG.sheetSize, icon: skG.icon, bookId: skG.bookId, inArt: !!V5630_ART['v5631_' + skG.id], artUrl: (V5630_ART['v5631_' + skG.id] || {}).url || null } : null,
            spirit: skS ? { id: skS.id, name: skS.name, tier: skS.tier, jobs: skS.jobs, mp: skS.mp, cdSec: skS.cdSec, icon: skS.icon, bookId: skS.bookId, epicPlusOnly: !!skS.epicPlusOnly } : null,
            hymnArt: V5630_ART[V5646.ART_HYMN] ? V5630_ART[V5646.ART_HYMN].url : null,
            seaOwned: !!sea, seaCid: sea ? sea.id : null,
            seaSlots: sea ? heroSkillSlots(sea, v5646PartyUnitOf(sea.id)).map(function (s) { return { id: s.id, name: s.name, kind: s.kind, cd: s.cd, cdMax: s.cdMax, icon: s.icon || null }; }) : null,
            seaDefs: sea ? skillDefsOf(sea).map(function (d) { return d.id; }) : null,
            seaRevive: v5646SeaReviveInfo(), buffs: v5646BuffsInfo(), graceLast: state.lastV5646Grace || null,
            aura: v5646AuraInfo(), spirits: v5646SpiritsInfo(),
          };
        },
        aura: v5646AuraInfo,
        setFocus: function (sec) { state.v5646AuraFocusCount = (state.v5646AuraFocusCount || 0) + 1; return v5646SetFocus(sec); },
        auraHealNow: function () { const p = v5646SeaPartyUnit(); if (!p) return null; return v5646AuraHeal(p); },
        partyHp: function () { try { const sea = v5646SeaPartyUnit(); return (typeof partyUnits !== 'undefined' ? partyUnits : []).map(function (u) { return { cid: u.comp ? u.comp.id : null, name: u.comp ? u.comp.name : u.kind, key: u.comp ? u.comp.key : null, alive: !!u.alive, x: +(u.x || 0).toFixed(3), z: +(u.z || 0).toFixed(3), hp: Math.round(u.hp || 0), hpMax: u.comp ? Math.round(u.comp.hpMax) : 0, mp: Math.round(u.mp || 0), mpMax: u.comp ? Math.round(u.comp.mpMax) : 0, def: u.comp ? Math.round(u.comp.def) : null, mr: u.comp ? u.comp.mr : null, distSeaM: (sea && u !== sea) ? +(Math.hypot((u.x || 0) - sea.x, (u.z || 0) - sea.z) / V5646.WU_PER_M).toFixed(2) : (u === sea ? 0 : null) }; }); } catch (e) { return { error: String(e && e.message || e) }; } },
        setPartyHp: function (cid, frac) { try { const u = v5646PartyUnitOf(cid); if (!u || !u.comp) return { error: 'no_unit' }; u.hp = Math.max(1, Math.round(u.comp.hpMax * Math.max(0.01, Math.min(1, Number(frac) || 0.5)))); return { cid: cid, hp: Math.round(u.hp), hpMax: Math.round(u.comp.hpMax) }; } catch (e) { return { error: String(e && e.message || e) }; } },
        setPartyPos: function (cid, dxWu, dzWu) { try { const u = v5646PartyUnitOf(cid); const sea = v5646SeaPartyUnit(); if (!u) return { error: 'no_unit' }; const bx = sea ? sea.x : (karinaUnit ? karinaUnit.x : 0), bz = sea ? sea.z : (karinaUnit ? karinaUnit.z : 0); u.x = bx + (Number(dxWu) || 0); u.z = bz + (Number(dzWu) || 0); u._v5644Mov = null; if (u.target) u.target = null; return { cid: cid, x: +u.x.toFixed(3), z: +u.z.toFixed(3), distSeaM: sea ? +(Math.hypot(u.x - sea.x, u.z - sea.z) / V5646.WU_PER_M).toFixed(2) : null }; } catch (e) { return { error: String(e && e.message || e) }; } },
        seaRevive: v5646SeaRevive,
        seaReviveInfo: v5646SeaReviveInfo,
        fallHtml: function () { try { return v56FallenHtml(); } catch (e) { return ''; } },
        setCompLv: function (cid, lv) { try { const c = compById(cid); if (!c) return { error: 'no_comp' }; c.lv = Math.max(1, Math.min(60, Number(lv) || 1)); c.exp = 0; recalcComp(c); const u = v5646PartyUnitOf(cid); if (u) { u.hp = c.hpMax; u.mp = c.mpMax; } saveNow(); updateHud(); return { cid: c.id, lv: c.lv, hpMax: c.hpMax, mpMax: c.mpMax }; } catch (e) { return { error: String(e && e.message || e) }; } },
        damageProbe: function (cid, raw) { try { const u = v5646PartyUnitOf(cid); if (!u || !u.comp) return { error: 'no_unit' }; u.hp = u.comp.hpMax; u.invulnT = 0; u.shieldT = 0; damageAlly(u, Number(raw) || 100, null); const d = u.comp.hpMax - Math.round(u.hp); return { dmg: d, hp: Math.round(u.hp), hpMax: u.comp.hpMax, def: u.comp.def, mr: u.comp.mr, buffs: v5646BuffsInfo() }; } catch (e) { return { error: String(e && e.message || e) }; } },
        rollElementsTest: function (key, n) { try { const out = {}, poolSeen = {}; n = Math.max(1, Math.min(500, Number(n) || 80)); const S = save.v5646Elemental = save.v5646Elemental || {}; for (let i = 0; i < n; i++) { const fid = '__v5646tmp_' + key + '_' + i; const fake = { id: fid, key: key, grade: key === 'sea' ? 'hidden' : 'legend' }; const r = v5646ImprintElement(fake); out[r.el] = (out[r.el] || 0) + 1; poolSeen[r.pool.join(',')] = (poolSeen[r.pool.join(',')] || 0) + 1; delete S[fid]; } return { key: key, n: n, dist: out, poolKeys: Object.keys(poolSeen) }; } catch (e) { return { error: String(e && e.message || e) }; } },
        primeSpirit: function (cid, patch) { try { const sp = v5646SpiritsOf(cid)[0]; if (!sp) return { error: 'no_spirit' }; Object.assign(sp, patch || {}); return { ok: true, el: sp.el, tFire: sp.tFire, tLight: sp.tLight, tFrost: sp.tFrost, tHoly: sp.tHoly, tDark: sp.tDark, tHolyAtk: sp.tHolyAtk }; } catch (e) { return { error: String(e && e.message || e) }; } },
        /* 검증용 — 전몰 항목을 직접 만들지 않고 실제 전몰 규칙(v56FallCompanion)을 쓰도록 testFall을 제공 */
        testFall: function (cid) {
          try {
            const c = compById(cid || 'karina'); if (!c) return { error: 'no_comp' };
            const u = (typeof partyUnits !== 'undefined' ? partyUnits.find(function (x) { return x.comp === c; }) : null);
            if (!u) return { error: 'no_unit' };
            const r = v56FallCompanion(u); return { ok: !!r, fallen: (save.fallen || []).map(function (f) { return { id: f.id, name: f.name, expireAt: f.expireAt }; }) };
          } catch (e) { return { error: String(e && e.message || e) }; }
        },
        grantBook: function (bookId, n) { try { CS.synth.addBook(bookId, n || 1); saveNow(); return { ok: true, count: CS.synth.bookCount(bookId) }; } catch (e) { return { error: String(e && e.message || e) }; } },
        learn: function (cid, bookId) { try { const c = compById(cid); if (!c) return { error: 'no_comp' }; return v5631Learn(c, bookId); } catch (e) { return { error: String(e && e.message || e) }; } },
        elementOf: function (cid) { try { const c = compById(cid); return c ? v5646ElementOf(c) : null; } catch (e) { return null; } },
        elementMap: function () { return JSON.parse(JSON.stringify(save.v5646Elemental || {})); },
        setElement: function (cid, el) { try { const c = compById(cid); if (!c) return { error: 'no_comp' }; if (V5646.ELEMENTS.indexOf(el) < 0) return { error: 'bad_el' }; const S = v5646ElementMap(true); S[c.id] = { el: el, at: Date.now(), locked: true, debugSet: true }; const sp = v5646SpiritsOf(c.id)[0]; if (sp) v5646RemoveSpirit(sp, true); state.v5646SpiritRespawnT = state.v5646SpiritRespawnT || {}; state.v5646SpiritRespawnT[c.id] = 0; return { ok: true, el: el }; } catch (e) { return { error: String(e && e.message || e) }; } },
        forceSpirit: function (cid) { try { const c = compById(cid); if (!c) return { error: 'no_comp' }; const sp = v5646EnsureSpirit(c, true); return sp ? { ok: true, el: sp.el, unitId: sp.unit ? sp.unit.id : null, kind: sp.unit ? sp.unit.kind : null } : { ok: false, loading: !!state.v5646SpiritLoading, hasSkill: v5646HasSpiritSkill(c), el: v5646ElementOf(c), modelLoaded: !!state.loaded[V5646.EL_MODEL], rig: !!RIG_TEMPLATES[V5646.EL_MODEL] }; } catch (e) { return { error: String(e && e.message || e) }; } },
        spirits: v5646SpiritsInfo,
        loadSpiritModel: function () { try { if (state.loaded[V5646.EL_MODEL] && RIG_TEMPLATES[V5646.EL_MODEL]) return Promise.resolve({ loaded: true }); return loadOne(V5646.EL_MODEL).then(function () { return { loaded: true, rig: !!RIG_TEMPLATES[V5646.EL_MODEL] }; }); } catch (e) { return Promise.resolve({ error: String(e && e.message || e) }); } },
        graceCast: function (cid) { try { const c = compById(cid); if (!c) return { error: 'no_comp' }; const u = v5646PartyUnitOf(c.id) || karinaUnit; const e = enemies.find(function (x) { return x && !x.dying; }) || spawnEnemy('slime', { x: u.x + 1.1, z: u.z }); const rec = v5631SharedCast(u, c, e, Math.round((c.skillPow || 10) * 1.0), 0.5, { id: V5646.SKILL_GRACE }); return { rec: rec, grace: rec && rec.graceRay || null, flip: rec && rec.flip || null }; } catch (e) { return { error: String(e && e.message || e) }; } },
        damageRules: function () { return { magicMul: V5646.SEA_MAGIC_MUL, basicMul: V5646.SEA_BASIC_MUL, last: state.lastV5646SeaDmg || null }; },
        /* 직접 dealAllyHit 를 호출해 실제 적용 피해 실측 (적 hp 감소분) */
        probeSeaHit: function (cid, isSkill, n) {
          try {
            const c = compById(cid); if (!c) return { error: 'no_comp' }; const u = v5646PartyUnitOf(c.id) || karinaUnit;
            const e = enemies.find(function (x) { return x && !x.dying && x.hp > 0 && !(x.enemyDef && x.enemyDef.boss); });
            if (!e) return { error: 'no_enemy' };
            n = Math.max(1, Math.min(200, n || 30));
            let tot = 0, applied = 0;
            for (let i = 0; i < n; i++) { e.dying = false; e.hp = Math.max(e.hpMax || 1e9, 1e9); const b = e.hp; dealAllyHit(u, e, !!isSkill, 1); const d = b - e.hp; tot += d; applied++; }
            e.hp = e.hpMax; e.dying = false; e.provoked = false;
            return { ok: true, isSkill: !!isSkill, n: applied, meanDmg: +(tot / applied).toFixed(2), atk: c.atk, skillPow: c.skillPow, atkAfter: c.atk, skillPowAfter: c.skillPow, expectedBase: isSkill ? Math.round(c.skillPow * V5646.SEA_MAGIC_MUL) : Math.round(c.atk * V5646.SEA_BASIC_MUL), last: state.lastV5646SeaDmg || null };
          } catch (e) { return { error: String(e && e.message || e) }; }
        },
        /* 적 상태 실측 — 둔화 · 공격력 디버프 */
        enemyState: function (kind) { try { const e = (typeof kind === 'number') ? enemies.find(function (x) { return x && x.id === kind; }) : (kind === 'nearest' || kind == null) ? enemies.filter(function (x) { return x && !x.dying && x.hp > 0; }).sort(function (a, b) { return Math.hypot(a.x - karinaUnit.x, a.z - karinaUnit.z) - Math.hypot(b.x - karinaUnit.x, b.z - karinaUnit.z); })[0] : (enemies.find(function (x) { return x && !x.dying && (x.variant === kind || x.kind === kind); }) || enemies.find(function (x) { return x && !x.dying; })); if (!e) return null; return { kind: e.variant || e.kind, atk: e.atk, atkDebuff: v5646AtkDebuffAmt(e), effAtk: v5646EnemyAtk(e), slowFactor: v5646SlowFactor(e), slow: e.v5646Slow || null, atkDebuffRec: e.v5646AtkDebuff || null, shock: e.v5646Shock ? { perTick: e.v5646Shock.perTick, until: e.v5646Shock.until } : null, hp: Math.round(e.hp), hpMax: Math.round(e.hpMax) }; } catch (err) { return null; } },
        setEnemyAtk: function (kind, atk) { try { const e = (typeof kind === 'number') ? enemies.find(function (x) { return x && x.id === kind; }) : (kind === 'nearest' || kind == null) ? enemies.filter(function (x) { return x && !x.dying && x.hp > 0; }).sort(function (a, b) { return Math.hypot(a.x - karinaUnit.x, a.z - karinaUnit.z) - Math.hypot(b.x - karinaUnit.x, b.z - karinaUnit.z); })[0] : (enemies.find(function (x) { return x && !x.dying && (x.variant === kind || x.kind === kind); }) || enemies.find(function (x) { return x && !x.dying; })); if (!e) return { error: 'no_enemy' }; e.atk = Number(atk) || e.atk; return this.enemyState(e.variant || e.kind); } catch (err) { return { error: String(err && err.message || err) }; } },
        clearSpirits: function () { try { v5646SpiritList().slice().forEach(function (sp) { v5646RemoveSpirit(sp, true); }); state.v5646SpiritRespawnT = {}; return { ok: true, n: v5646SpiritList().length }; } catch (e) { return { error: String(e && e.message || e) }; } },
        last: function () { return { auraHeal: state.lastV5646AuraHeal || null, spiritSpawn: state.lastV5646SpiritSpawn || null, fire: state.lastV5646Fire || null, lightning: state.lastV5646Lightning || null, shock: state.lastV5646Shock || null, frost: state.lastV5646Frost || null, holyBuff: state.lastV5646HolyBuff || null, holyAtk: state.lastV5646HolyAtk || null, darkDebuff: state.lastV5646DarkDebuff || null, grace: state.lastV5646Grace || null, seaRevive: state.lastV5646SeaRevive || null, buff: state.lastV5646Buff || null }; },
      };
    } catch (e) { try { window.__errors && window.__errors.push('v5646api:' + (e && e.message)); } catch (e2) {} }
  }
  function v5646PartyUnitOf(cid) { try { return partyUnits.find(function (x) { return x && x.comp && x.comp.id === cid; }) || null; } catch (e) { return null; } }
  setTimeout(v5646AttachApi, 0);
  setTimeout(v5646AttachApi, 1200);
  setTimeout(v5646AttachApi, 2800);
})();
