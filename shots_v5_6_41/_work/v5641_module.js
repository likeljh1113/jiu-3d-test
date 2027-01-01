/* ═════════════ v5.6.41 통합 모듈 (0 크레딧 · images 0 · Tripo 0) ═════════════
   · 🌨️ 백야의 설원: 전용 3D 몹 6종 + 백야의 빙룡(8.630×) + 루루 v5(청빙 오브 VFX) · 처치 시 〈얼음 구슬을 굴리는 아이〉 해금(markSlain) + 전설 「블리자드」 스킬북 드랍
   · 👻 카리나 소환수 = 리치 + B안 영혼 정령(딥 제이드/민트 네온 · shadowBlob OFF · castShadow/receiveShadow OFF · BoneRoot 부유)
   · ⚔️ 「철갑 분쇄」 3초 방어력 -20% (피해 +20%) 실효과 · 「블리자드」/기사 3종 플립북 배선은 V5631_SKILLS 자동 경로
   · 🎒 장비 휠 [해제] · 이름 옆 [교체](파티원 교체)
   · ⏱️ 오프라인 던전 시간 실시간 차감(Date.now 기반 until) + 만료 시 lastFieldMapId 자동 복귀
   · 🧭 AUTO 4방향 스와이프 (↑정지 · ↓귀환 · ←점사 · →각자) + 방향 가이드
   ═══════════════════════════════════════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';
  if (window.__JIU_V5641__) return;
  window.__JIU_V5641__ = { ver: 'v5.6.41', at: Date.now() };
  const V5641 = { VER: 'v5.6.41', DRAGON: 'winter_boss_dragon', SPIRIT: 'blizzard_spirit', LICH: 'lich', BLIZZARD_BOOK: 'book_s_blizzard', BREAK_PCT: 0.20, BREAK_SEC: 3.0 };

  function toastSafe(msg, tone) { try { toast(msg, tone || ''); } catch (e) {} }

  /* ───────────────────────── 1) 백야의 빙룡 처치 → 반전 스토리 해금 + 「블리자드」 드랍 ───────────────────────── */
  function v5641GrantBook(bookId, n) {
    try { if (CS && CS.synth && CS.synth.addBook) { CS.synth.addBook(bookId, n || 1); return true; } } catch (e) {}
    return false;
  }
  function v5641OnWinterDragonKilled(e, killer) {
    try {
      const WS = window.JIU3D_WINTER_STORY;
      let first = false;
      if (WS && WS.markSlain) first = WS.markSlain(save, 'white_night_ice_dragon');
      try { if (!save.winterSlain || typeof save.winterSlain !== 'object') save.winterSlain = {}; save.winterSlain['white_night_ice_dragon'] = true; } catch (e0) {}
      try { if (!save.contBossKills || typeof save.contBossKills !== 'object') save.contBossKills = {}; save.contBossKills['white_night_ice_dragon'] = (save.contBossKills['white_night_ice_dragon'] || 0) + 1; } catch (e1) {}
      /* 전설 「블리자드」 스킬북 — 첫 토벌 확정 드랍 · 이후 35% */
      const roll = first || Math.random() < 0.35;
      let gotBook = 0;
      if (roll) { if (v5641GrantBook(V5641.BLIZZARD_BOOK, 1)) gotBook = 1; }
      if (first) {
        toastSafe('❄️ 백야의 빙룡 토벌 — 「……흥, 들켜버렸네?」 〈얼음 구슬을 굴리는 아이〉 진실 해금!', 'gold');
      }
      if (gotBook) toastSafe('📖 전설 스킬북 「블리자드」 획득! (가방 → 스킬북 · 마법사 전용)', 'gold');
      try { state.lastV5641DragonKill = { at: Date.now(), first: first, gotBook: gotBook, unlocked: WS && WS.isUnlocked ? WS.isUnlocked(save) : null, bookCount: v5631BookCount ? v5631BookCount(V5641.BLIZZARD_BOOK) : null }; } catch (e2) {}
      try { saveNow(); } catch (e3) {}
    } catch (e) {}
  }
  const _v5641OrigKillEnemy = killEnemy;
  killEnemy = function (e, killer) {
    const wasDragon = !!(e && !e.dying && e.kind === V5641.DRAGON && (e.variant || e.kind) === V5641.DRAGON);
    const r = _v5641OrigKillEnemy.apply(this, arguments);
    if (wasDragon) { try { v5641OnWinterDragonKilled(e, killer); } catch (err) { try { window.__errors.push('v5641Dragon:' + (err && err.message)); } catch (e2) {} } }
    return r;
  };

  /* ───────────────────────── 2) 「철갑 분쇄」 방어력 -20% (3초) — 받는 피해 +20% ───────────────────────── */
  function v5641IsBroken(e) { return !!(e && e.v5641BreakUntil && e.v5641BreakUntil > Date.now()); }
  const _v5641OrigSharedCast = v5631SharedCast;
  v5631SharedCast = function (u, c, e, dmg, hitY, hs) {
    const rec = _v5641OrigSharedCast.apply(this, arguments);
    try {
      const sk = V5631_BY_ID[hs && hs.id];
      if (sk && sk.armorBreak > 0 && e) {
        const until = Date.now() + sk.armorBreak * 1000; const hit = [];
        for (let i = 0; i < enemies.length; i++) {
          const o = enemies[i]; if (!o || o.dying || o.hp <= 0) continue;
          if (o !== e && Math.hypot(o.x - e.x, o.z - e.z) > (sk.radius || 1.2) + 1e-6) continue;
          o.v5641BreakUntil = until; hit.push(o.id);
        }
        if (rec) { rec.armorBreak = { sec: sk.armorBreak, pct: V5641.BREAK_PCT, targets: hit.length }; }
        try { spawnFloater(e.x, (MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) * 0.72 : 0.5), e.z, '철갑 분쇄 — 방어 -20%', 'skillname', '#4aa2ff', 2600 + (e.id || 0)); } catch (eF) {}
      }
    } catch (err0) {}
    return rec;
  };
  const _v5641OrigApplyDmg = v5630ApplyDamage;
  v5630ApplyDamage = function (u, e, dmg, color, hex, opt) {
    try { if (v5641IsBroken(e) && dmg > 0) dmg = Math.max(1, Math.round(dmg * (1 + V5641.BREAK_PCT))); } catch (e0) {}
    return _v5641OrigApplyDmg.call(this, u, e, dmg, color, hex, opt);
  };
  const _v5641OrigDealAllyHit = dealAllyHit;
  dealAllyHit = function (u, e, isSkill, dmgScale) {
    if (u && u.comp && v5641IsBroken(e)) {
      const c = u.comp, a0 = c.atk, s0 = c.skillPow;
      c.atk = a0 * (1 + V5641.BREAK_PCT); c.skillPow = s0 * (1 + V5641.BREAK_PCT);
      try { return _v5641OrigDealAllyHit.apply(this, arguments); } finally { c.atk = a0; c.skillPow = s0; }
    }
    return _v5641OrigDealAllyHit.apply(this, arguments);
  };

  /* ───────────────────────── 3) 카리나 소환수 — 리치 + B안 영혼 정령 ───────────────────────── */
  /* 0 크레딧 런타임 틴트(GLSL onBeforeCompile · preview_20270101_karina_spirit_tint B안) */
  const SPIRIT_B = {
    mode: 'ramp', rampShadow: '#052E29', rampHighlight: '#4FFFD0', rampCore: '#F2FFFC', rampLo: 0.02, rampHi: 0.95, rampGamma: 1.5, coreMix: 0.85,
    emissive: '#0A5A4A', emissiveIntensity: 0.30, metalness: 0.30, roughness: 0.48, opacity: 0.93,
    rimTop: '#7DFFE8', rimBot: '#0B4A3A', rimStrength: 1.45, rimPower: 1.45, glowColor: '#4FFFD0', glowStrength: 1.5, glowLo: 0.68, glowHi: 0.98
  };
  function v5641HexLin(hex) { return new THREE.Color(hex).convertSRGBToLinear(); }
  function v5641ApplySpiritTintB(mat) {
    if (!mat) return mat;
    const cfg = SPIRIT_B;
    const tint = {
      uRampOn: { value: 1.0 }, uRampShadow: { value: v5641HexLin(cfg.rampShadow) }, uRampHighlight: { value: v5641HexLin(cfg.rampHighlight) }, uRampCore: { value: v5641HexLin(cfg.rampCore) },
      uRampLo: { value: cfg.rampLo }, uRampHi: { value: cfg.rampHi }, uRampGamma: { value: cfg.rampGamma }, uCoreMix: { value: cfg.coreMix },
      uGlowColor: { value: v5641HexLin(cfg.glowColor) }, uGlowStrength: { value: cfg.glowStrength }, uGlowLo: { value: cfg.glowLo }, uGlowHi: { value: cfg.glowHi },
      uRimTop: { value: v5641HexLin(cfg.rimTop) }, uRimBot: { value: v5641HexLin(cfg.rimBot) }, uRimStrength: { value: cfg.rimStrength }, uRimPower: { value: cfg.rimPower }
    };
    if (mat.emissive) { mat.emissive.copy(v5641HexLin(cfg.emissive)); mat.emissiveIntensity = cfg.emissiveIntensity; }
    if ('metalness' in mat) mat.metalness = cfg.metalness;
    if ('roughness' in mat) mat.roughness = cfg.roughness;
    mat.transparent = true; mat.opacity = cfg.opacity; mat.depthWrite = true;
    mat.onBeforeCompile = function (shader) {
      Object.assign(shader.uniforms, tint);
      shader.fragmentShader = (
        'uniform float uRampOn; uniform vec3 uRampShadow; uniform vec3 uRampHighlight; uniform vec3 uRampCore;\n' +
        'uniform float uRampLo; uniform float uRampHi; uniform float uRampGamma; uniform float uCoreMix;\n' +
        'uniform vec3 uGlowColor; uniform float uGlowStrength; uniform float uGlowLo; uniform float uGlowHi;\n' +
        'uniform vec3 uRimTop; uniform vec3 uRimBot; uniform float uRimStrength; uniform float uRimPower;\n' +
        'float jiuLum;\n' + shader.fragmentShader
      );
      shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>', [
        '#ifdef USE_MAP',
        '  vec4 texelColor = texture2D( map, vUv );',
        '  texelColor = mapTexelToLinear( texelColor );',
        '  vec3 jiuBase = texelColor.rgb;',
        '  jiuLum = dot( jiuBase, vec3( 0.2126, 0.7152, 0.0722 ) );',
        '  if ( uRampOn > 0.5 ) {',
        '    float jt = pow( smoothstep( uRampLo, uRampHi, jiuLum ), uRampGamma );',
        '    vec3 rc = mix( uRampShadow, uRampHighlight, jt );',
        '    float hotCore = smoothstep( 0.60, 0.92, jiuLum ) * smoothstep( 0.06, 0.30, jiuBase.b - jiuBase.r );',
        '    rc = mix( rc, uRampCore, hotCore * uCoreMix );',
        '    diffuseColor.rgb *= rc;',
        '  } else {',
        '    diffuseColor *= texelColor;',
        '  }',
        '#else',
        '  jiuLum = 0.5;',
        '#endif'
      ].join('\n'));
      shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', [
        '#include <emissivemap_fragment>',
        '{',
        '  vec3 jv = normalize( vViewPosition );',
        '  float jndv = clamp( dot( normalize( normal ), jv ), 0.0, 1.0 );',
        '  float jrim = pow( 1.0 - jndv, uRimPower );',
        '  vec3 jrc = mix( uRimBot, uRimTop, clamp( normal.y * 1.35 + 0.5, 0.0, 1.0 ) );',
        '  totalEmissiveRadiance += jrc * jrim * uRimStrength;',
        '  totalEmissiveRadiance += uGlowColor * uGlowStrength * smoothstep( uGlowLo, uGlowHi, jiuLum );',
        '}'
      ].join('\n'));
    };
    mat.customProgramCacheKey = function () { return 'jiuKarinaSpiritTintB_v5641'; };
    mat.needsUpdate = true;
    return mat;
  }
  /* 부유 모션 — BoneRoot 프리멀티플라이 (X ±6° · Y ±20° · y ±0.025m) */
  const _v5641Q0 = {}, _v5641DQ = new THREE.Quaternion(), _v5641E = new THREE.Euler();
  function v5641FloatBoneRoot(unit, t) {
    try {
      const rig = unit && unit.rig; const bones = (rig && rig.info && rig.info.bones) ? rig.info.bones : null;
      if (!bones) return;
      const br = bones['BoneRoot'] || bones['boneroot'] || null; if (!br) return;
      const key = rig.info.totalBones + ':' + (unit.id || 0);
      if (!_v5641Q0[key]) _v5641Q0[key] = br.quaternion.clone();
      const w = 2 * Math.PI / 3.0;
      _v5641E.set(Math.sin(t * w) * (6 * Math.PI / 180), Math.sin(t * w * 0.5) * (20 * Math.PI / 180), 0, 'YXZ');
      _v5641DQ.setFromEuler(_v5641E);
      br.quaternion.copy(_v5641Q0[key]).premultiply(_v5641DQ);
      unit.root.position.y = Math.sin(t * w * 0.5 + 1.1) * 0.025;
    } catch (e) {}
  }

  const _v5641OrigAnimateUnit = animateUnit;
  animateUnit = function (u, dt, t) {
    const r = _v5641OrigAnimateUnit.apply(this, arguments);
    try {
      if (u && u.kind === V5641.SPIRIT) {
        v5641FloatBoneRoot(u, t);
        try { u.spiritFloat = { bone: 'BoneRoot', tiltDeg: 6, yawDeg: 20, bobM: 0.025, periodS: 3.0 }; } catch (eS) {}
      } else if (u && u.kind === 'frost_fang_wolf') {
        const s = uBase(u);
        const bob = (u.moving ? Math.sin((u.phase || 0) * 2.0) * 0.016 : Math.sin(t * 2.1 + (u.phase || 0)) * 0.008) * s;
        u.inner.position.y += bob;
        if (u.attackT >= 0) { const p = Math.min(1, u.attackT / Math.max(0.01, u.attackDur || 0.58)); u.inner.rotation.x = Math.sin(p * Math.PI) * 0.24; }
      }
    } catch (e) {}
    return r;
  };

  /* 소환수 생성 — slot 0 = 리치, slot 1 = B안 영혼 정령 */
  function v5641SummonModelOf(slot) { const arr = KARINA_SUMMON.models || ['lich', 'blizzard_spirit']; return arr[((slot | 0) % arr.length + arr.length) % arr.length]; }
  function v5641StyleSummon(u) {
    if (u.kind === V5641.SPIRIT) {
      const ms = unitBodyMats(u);
      ms.forEach(function (m) { try { v5641ApplySpiritTintB(m); } catch (e) {} });
    } else { try { styleSummonLook(u); } catch (e2) {} }
    try { collectFlashMats(u); } catch (e3) {}
  }
  spawnKarinaSummon = function (x, z, slot) {
    const mk = v5641SummonModelOf(slot);
    const M = MODELS[mk]; if (!M || !RIG_TEMPLATES[mk]) return null;
    const base = M.base * KARINA_SUMMON.baseScale;
    const v = makeVisualUnit(mk, base, x, z, 0, { slashColor: 0x5ff0c0 });
    const hpMax = karinaSummonHp();
    const u = Object.assign(v, {
      id: ++uidSeq, isEnemy: false, isSummon: true, isLeader: false, comp: null, kind: mk, base, slot: (slot | 0) % 2, ghostPass: !!KARINA_SUMMON.ghostPass,
      x, z, yaw: 0, targetYaw: 0, moving: false, walkSpeed: 0, phase: rand(0, 6.28),
      alive: true, hp: hpMax, hpMax, atk: karinaSummonAtk(), attackT: -1, attackDur: 0.62, swingDir: 1,
      atkT: rand(0.2, 0.7), skillCd: 99, castSkill: false, hitDone: false, target: null,
      outOfCombatT: 9, flashT: 0, dieT: 0, downT: 0, invulnT: 0, punchT: 0, kbT: 0, kbvx: 0, kbvz: 0, fadeT: 0, fadeDur: 0.7,
      aura: null, seirenAura: null, swordAura: null, flashMats: [], plateEl: null, gallery: false, fx: null, occlK: 0, shadeK: 0,
    });
    /* v5.6.41: 카리나 영혼 소환수 = 그림자/영혼체 — 접지 그림자(ao/shadowBlob) OFF · castShadow/receiveShadow OFF */
    try { if (u.ao) { u.ao.visible = false; u.ao.scale.set(0.0001, 0.0001, 1); } } catch (eAo) {}
    try { u.root.traverse(function (o) { if (o && (o.isMesh || o.isSkinnedMesh)) { o.castShadow = false; o.receiveShadow = false; } }); } catch (eKS) {}
    v5641StyleSummon(u);
    u.aura = makeGradeAura(mk === V5641.SPIRIT ? 0x4fffd0 : 0x4ff0c8); u.aura.scale.setScalar(base); u.root.add(u.aura);
    attachSpawnFx(u);
    state.summonUnits.push(u);
    spawnRing(x, z, mk === V5641.SPIRIT ? 0x4fffd0 : 0x4ff0c8, 0.2, 1.1, 0.55, 0.03, 0.7);
    return u;
  };
  spawnKarinaSummons = function () {
    if (!karinaUnit || !state.ready || !karinaPassiveActive()) return 0;
    const need = KARINA_SUMMON.count - summonAliveCount();
    if (need <= 0) return 0;
    const miss = (KARINA_SUMMON.models || []).filter(function (k) { return !state.loaded[k] || !RIG_TEMPLATES[k]; });
    if (miss.length) {
      if (!state.summonModelLoading) {
        state.summonModelLoading = true;
        Promise.all(miss.map(function (k) { return loadOne(k).catch(function () { return null; }); })).then(function () { state.summonModelLoading = false; if (summonAliveCount() < KARINA_SUMMON.count) spawnKarinaSummons(); }).catch(function () { state.summonModelLoading = false; });
      }
      return 0;
    }
    let made = 0;
    for (let i = 0; i < need; i++) {
      const slot = (state.summonUnits.length + i) % (KARINA_SUMMON.models || ['lich', 'blizzard_spirit']).length;
      const side = (slot === 0 ? -1 : 1) * (0.55 + 0.15 * i);
      const fp = freePoint(karinaUnit.x + side, karinaUnit.z - 0.45 - 0.2 * i);
      const u = spawnKarinaSummon(fp.x, fp.z, slot);
      if (u) made++;
    }
    state.summonsRespawnT = 0;
    if (made) toast('💚 카리나의 패시브 — 영혼 소환수 ' + made + '기 소환! (리치 + 영혼 정령)', 'teal');
    updateHud();
    return made;
  };

  /* ───────────────────────── 4) 루루 v5 + 청빙 오브 VFX (백야의 설원 원형 제단 광장) ───────────────────────── */
  const LULU = { unit: null, orb: null, glow: null, ring: null, ring2: null, loading: false, failed: 0, x: 0, z: 0 };
  function v5641RemoveLulu() {
    if (LULU.unit) { try { scene.remove(LULU.unit.root); } catch (e) {} }
    LULU.unit = null; LULU.orb = null; LULU.glow = null; LULU.ring = null; LULU.ring2 = null;
  }
  function v5641SpawnLulu() {
    if (LULU.unit) return LULU.unit;
    if (!state.loaded['lulu_v5'] || !RIG_TEMPLATES['lulu_v5']) {
      if (!LULU.loading) { LULU.loading = true; loadOne('lulu_v5').then(function () { LULU.loading = false; }).catch(function () { LULU.loading = false; LULU.failed++; }); }
      return null;
    }
    let x = worldXFromBgU(0.615), z = zFromBgV(0.372); if (z == null) z = 0;
    try { const isb = (typeof islandMaskBlocked === 'function') && ISLAND_MASK_ROWS; if (isb && islandMaskBlocked(x, z, 0.2)) { const fp = freePoint(x, z, 0.2); x = fp.x; z = fp.z; } } catch (e1) {}
    const M = MODELS.lulu_v5;
    const v = makeVisualUnit('lulu_v5', M.base, x, z, 0.15, { slashColor: 0x9fe8ff });
    const u = Object.assign(v, {
      id: ++uidSeq, isEnemy: false, isLeader: false, isSummon: false, isLuluNpc: true, comp: null, kind: 'lulu_v5', base: M.base, x, z, yaw: 0.15, targetYaw: 0.15,
      moving: false, walkSpeed: 0, phase: 0.4, alive: true, attackT: -1, atkT: 99, skillCd: 99, target: null, flashT: 0, punchT: 0,
      flashMats: [], fx: null, aura: null, gallery: true, occlK: 0, shadeK: 0, outOfCombatT: 99,
    });
    try { collectFlashMats(u); } catch (e2) {}
    try { if (u.slash) u.slash.visible = false; } catch (e3) {}
    /* 청빙 오브 (0 크레딧 — 빛나는 구체 + 가산 글로우 + 회전 룬 고리 2겹) */
    const orbMat = new THREE.MeshBasicMaterial({ color: 0xdff6ff, transparent: true, opacity: 0.96 });
    const orb = new THREE.Mesh(new THREE.SphereGeometry(0.042, 18, 14), orbMat);
    orb.position.set(0.17, 0.40, 0.10);
    const glowMat = new THREE.MeshBasicMaterial({ color: 0x6fdcff, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false });
    const glow = new THREE.Mesh(new THREE.SphereGeometry(0.088, 16, 12), glowMat); orb.add(glow);
    const ringMat = new THREE.MeshBasicMaterial({ color: 0x9fe8ff, transparent: true, opacity: 0.72, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false });
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.058, 0.070, 26), ringMat); ring.position.copy(orb.position); ring.rotation.x = 1.1;
    const ring2 = new THREE.Mesh(new THREE.RingGeometry(0.040, 0.047, 22), ringMat.clone()); ring2.position.copy(orb.position); ring2.rotation.x = 0.2; ring2.rotation.y = 0.5;
    u.root.add(orb); u.root.add(ring); u.root.add(ring2);
    try { const pm = new THREE.PointLight(0x7fe4ff, 0.9, 3.2); pm.position.copy(orb.position); u.root.add(pm); u.orbLight = pm; } catch (eL) {}
    LULU.unit = u; LULU.orb = orb; LULU.glow = glow; LULU.ring = ring; LULU.ring2 = ring2;
    state.v5641Lulu = { at: Date.now(), x: +x.toFixed(2), z: +z.toFixed(2), model: 'lulu_v5', base: M.base };
    return u;
  }
  function v5641LuluTick(dt, t) {
    try {
      if (state.map !== 'winter_field' || !state.playing || state.view !== 'battle') { if (LULU.unit) v5641RemoveLulu(); return; }
      if (!LULU.unit) { v5641SpawnLulu(); if (!LULU.unit) return; }
      const u = LULU.unit;
      try { animateUnit(u, dt, t); } catch (e1) {}
      const orb = LULU.orb, glow = LULU.glow, ring = LULU.ring, ring2 = LULU.ring2;
      if (orb) {
        orb.position.y = 0.40 + Math.sin(t * 1.9) * 0.022;
        orb.position.x = 0.17 + Math.sin(t * 1.1) * 0.012;
        orb.rotation.y += dt * 1.4;
        if (glow) { const p = 0.94 + Math.sin(t * 3.1) * 0.10; glow.scale.setScalar(p); }
      }
      if (ring) { ring.rotation.z += dt * 1.1; ring.rotation.y += dt * 0.5; }
      if (ring2) { ring2.rotation.z -= dt * 1.6; ring2.rotation.x += dt * 0.4; }
      if (u.orbLight) u.orbLight.intensity = 0.75 + Math.sin(t * 2.7) * 0.22;
    } catch (e) {}
  }

  /* ───────────────────────── 5) ⏱️ 오프라인 던전 시간 실시간 차감 + 만료 시 lastFieldMapId 자동 복귀 ───────────────────────── */
  const DUN = { checking: false, lastCheck: 0, lastReturn: null, toastDone: {} };
  function v5641DunKindOfMap(mk) { return (mk && mk.indexOf('lumen_') === 0) ? 'lumen' : ((mk && mk.indexOf('gear_') === 0) ? 'gear' : null); }
  function v5641SyncDun(D) {
    if (!D || D.until == null) return D;
    const now = Date.now();
    const today = v5632KstDate();
    if (D.untilDay && D.untilDay !== today) { D.until = null; D.untilDay = null; return D; }   /* 날짜 변경 → 00:00 KST 3600초 충전(until 폐기) */
    D.leftSec = Math.max(0, (D.until - now) / 1000);
    if (D.leftSec <= 0) { D.leftSec = 0; }
    return D;
  }
  function v5641DunTickProbe() {
    try {
      const inL = typeof v5633InLumenDungeon === 'function' && v5633InLumenDungeon();
      const inG = typeof v5633InGearDungeon === 'function' && v5633InGearDungeon();
      if (!inL && !inG) return null;
      const kind = inG ? 'gear' : 'lumen';
      const D = inG ? v5633GearDungeonState() : v5632DungeonState();
      return { kind: kind, D: D };
    } catch (e) { return null; }
  }
  function v5641DungeonTickAll(dt) {
    try {
      if (!save || !state.playing || !V5632.ready) return;
      const pr = v5641DunTickProbe();
      if (!pr) return;
      if (state.view !== 'battle') return;
      const D = pr.D; const kind = pr.kind;
      /* 1회차: until 미기록(구 세이브) → 지금 남은 시간으로 until 확정 */
      if (D.until == null) { D.until = Date.now() + Math.max(0, D.leftSec || 0) * 1000; D.untilDay = v5632KstDate(); }
      v5641SyncDun(D);
      state.dungeonTickAt = Date.now();
      if (D.leftSec <= 0) { v5641DungeonExpire(kind, D); return; }
      if (!state.dungeonSaveT || Date.now() - state.dungeonSaveT > 3000) { state.dungeonSaveT = Date.now(); try { saveNow(); } catch (e) {} }
      const fmt = v5633DungeonFmt(D.leftSec);
      try { const el = document.getElementById(kind === 'gear' ? 'dungeonLeftGear' : 'dungeonLeft'); if (el) el.textContent = fmt; } catch (e2) {}
      try { const el2 = document.getElementById('dockDungeon'); if (el2) el2.textContent = fmt; } catch (e3) {}
      try { if (typeof v5636DungeonLabel === 'function') v5636DungeonLabel(); } catch (e4) {}
    } catch (e) {}
  }
  function v5641DungeonExpire(kind, D) {
    if (DUN.checking) return;
    DUN.checking = true;
    try {
      if (!state.dungeonReturn) {
        const lm = D.lastFieldMapId || (save.dungeonReturn && save.dungeonReturn.map) || (save.lastFieldMapId && save.lastFieldMapId !== undefined ? save.lastFieldMapId : null) || 'silver_citadel';
        if (!MAP_DEFS[lm] || v5641DunKindOfMap(lm)) { /* fallback */ }
        const rp = D.returnPos || (save.dungeonReturn && save.dungeonReturn.map === lm ? save.dungeonReturn : null);
        state.dungeonReturn = { map: (MAP_DEFS[lm] ? lm : 'silver_citadel'), x: rp ? rp.x : null, z: rp ? rp.z : null };
      }
      try { save.dungeonReturn = state.dungeonReturn; } catch (e0) {}
      const p = v5632DungeonLeave('timeout');
      Promise.resolve(p).then(function (r) {
        DUN.checking = false;
        DUN.lastReturn = { at: Date.now(), kind: kind, reason: 'timeout', map: r && r.map, from: state.lastV5641DunFrom || null, mapNow: state.map };
        try { state.lastV5641DunExpire = { at: Date.now(), kind: kind, to: r && r.map, leftSec: 0, lastFieldMapId: state.dungeonReturn ? state.dungeonReturn.map : null }; } catch (e1) {}
        try { D.until = null; D.lastFieldMapId = (r && r.map) || D.lastFieldMapId || null; } catch (e2) {}
        try { save.dungeonReturn = null; } catch (e3) {}
        try { saveNow(); } catch (e4) {}
      }).catch(function () { DUN.checking = false; });
    } catch (e) { DUN.checking = false; }
  }
  const _v5641OrigDunTick = v5632DungeonTick;
  v5632DungeonTick = function (dt) {
    try {
      if (save && state.playing) {
        const pr = v5641DunTickProbe();
        if (pr) { v5641DungeonTickAll(dt); return; }
        /* 던전 밖에서도 1초마다: 오프라인 경과 반영 + 만료된 던전 복귀 */
        const now = Date.now();
        if (now - DUN.lastCheck > 1000) { DUN.lastCheck = now; v5641OfflineDunAudit(); }
      }
    } catch (e) {}
  };
  function v5641OfflineDunAudit() {
    try {
      if (!save) return;
      const today = v5632KstDate();
      let expiredAny = null;
      ['dungeon', 'gearDungeon'].forEach(function (key) {
        const D = save[key]; if (!D || typeof D !== 'object' || D.until == null) return;
        if (D.untilDay && D.untilDay !== today) { D.until = null; D.untilDay = null; return; }
        const left = Math.max(0, (D.until - Date.now()) / 1000);
        D.leftSec = left;
        if (left <= 0) expiredAny = { key: key, D: D };
      });
      if (expiredAny) { try { saveNow(); } catch (e0) {} }
    } catch (e) {}
  }
  /* 던전 입장 래퍼 — 입장 직전 일반 사냥터 맵(lastFieldMapId) + 만료 시각(until) 영속 */
  const _v5641OrigDunEnter = v5632DungeonEnter;
  v5632DungeonEnter = function (floorNum, kind) {
    const kd = (kind === 'gear') ? 'gear' : (kind === 'spider' ? 'spider' : 'lumen');
    const prevMap = state.map;
    const prevX = karinaUnit ? +karinaUnit.x.toFixed(3) : null, prevZ = karinaUnit ? +karinaUnit.z.toFixed(3) : null;
    return Promise.resolve(_v5641OrigDunEnter.apply(this, arguments)).then(function (r) {
      try {
        if (r && r.ok && kd !== 'spider') {
          const D = v5633DungeonStateOf(kd);
          const lastField = (!v5641DunKindOfMap(prevMap) && prevMap !== 'duel_arena' && MAP_DEFS[prevMap]) ? prevMap : (save.lastFieldMapId || 'silver_citadel');
          D.lastFieldMapId = lastField;
          D.returnPos = { x: prevX, z: prevZ };
          D.until = Date.now() + Math.max(0, (r.leftSec != null ? r.leftSec : D.leftSec)) * 1000;
          D.untilDay = v5632KstDate();
          try { save.lastFieldMapId = lastField; save.lastFieldPos = D.returnPos; } catch (eLf) {}
          try { save.dungeonReturn = { map: lastField, x: prevX, z: prevZ }; } catch (eDr) {}
          try { state.dungeonReturn = { map: lastField, x: prevX, z: prevZ }; } catch (eSt) {}
          try { saveNow(); } catch (eS) {}
          try { state.lastV5641DunEnter = { at: Date.now(), kind: kd, map: r.map, floor: r.floor, lastFieldMapId: lastField, until: D.until, leftSec: Math.round(D.leftSec) }; } catch (eT) {}
        }
      } catch (e) {}
      return r;
    });
  };
  /* 수동 나가기 — until 폐기(남은 시간은 leftSec 에 확정 저장) */
  const _v5641OrigDunLeave = v5632DungeonLeave;
  v5632DungeonLeave = function (reason) {
    try {
      const pr = v5641DunTickProbe();
      if (pr && pr.D) { v5641SyncDun(pr.D); if (reason !== 'timeout') { pr.D.until = null; pr.D.untilDay = null; } }
      if (pr && pr.D && reason === 'timeout') { pr.D.until = null; pr.D.untilDay = null; pr.D.leftSec = 0; }
    } catch (e) {}
    return _v5641OrigDunLeave.apply(this, arguments);
  };

  /* ───────────────────────── 6) 🎒 장비 휠 [해제] · 이름 옆 [교체] (파티원 교체) ───────────────────────── */
  try {
    const st = document.createElement('style'); st.id = 'v5641Css';
    st.textContent = [
      '#gearWheel .gw-center .nm{display:flex;align-items:center;justify-content:center;gap:5px}',
      '#gearWheel .gw-center .gw-swap{flex:0 0 auto;min-height:22px;padding:0 6px;border-radius:6px;border:1px solid rgba(242,206,110,.72);background:linear-gradient(180deg,#4a3a16,#2a2110);color:#ffe9a8;font:inherit;font-size:9.5px;font-weight:900;cursor:pointer;pointer-events:auto;-webkit-tap-highlight-color:transparent}',
      '#gearWheel .gw-center .gw-swap:active{transform:scale(.95)}',
      '#gearWheel .gw-act[data-gw="unequip"]{color:#ffd0c4}',
      '#v5641Swap{position:fixed;inset:0;z-index:97;display:flex;align-items:center;justify-content:center;background:rgba(3,6,10,.62);backdrop-filter:blur(3px)}',
      '#v5641Swap[hidden]{display:none!important}',
      '#v5641Swap .sw-panel{width:min(420px,calc(100vw - 28px));max-height:min(72vh,470px);display:flex;flex-direction:column;border-radius:14px;border:1px solid rgba(242,206,110,.55);background:linear-gradient(180deg,rgba(22,20,16,.97),rgba(8,10,14,.98));box-shadow:0 18px 44px rgba(0,0,0,.7);padding:10px 12px 12px}',
      '#v5641Swap .sw-hd{display:flex;align-items:center;gap:8px;margin-bottom:7px}',
      '#v5641Swap .sw-tt{font-size:13px;font-weight:900;color:#ffe9a8;letter-spacing:.04em}',
      '#v5641Swap .sw-sub{font-size:10px;font-weight:800;color:#9aa7ae}',
      '#v5641Swap .sw-x{margin-left:auto;min-height:28px;padding:0 10px;border-radius:8px;border:1px solid rgba(200,155,60,.5);background:rgba(10,14,18,.9);color:#f0e2bb;font:inherit;font-size:11px;font-weight:900;cursor:pointer}',
      '#v5641Swap .sw-list{overflow-y:auto;display:flex;flex-direction:column;gap:4px;padding-right:2px}',
      '#v5641Swap .sw-row{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:8px;border:1px solid rgba(200,155,60,.28);background:rgba(8,12,16,.82);color:#f2ead8;font:inherit;font-size:11.5px;font-weight:800;cursor:pointer;text-align:left}',
      '#v5641Swap .sw-row:hover,#v5641Swap .sw-row:focus-visible{border-color:#ffe9a8;background:rgba(38,29,12,.9)}',
      '#v5641Swap .sw-row.on{border-color:#9fe6c4;color:#d8ffe9}',
      '#v5641Swap .sw-row b{color:#ffe9a8;font-weight:900}',
      '#v5641Swap .sw-row .sw-lv{margin-left:auto;font-family:"JetBrains Mono",ui-monospace,monospace;font-size:10px;color:#9fe6c4}',
      '#v5641Swap .sw-row .sw-gr{font-size:9.5px;font-weight:900;padding:1px 5px;border-radius:4px;border:1px solid currentColor}',
      '#v5641Swap .sw-none{font-size:11px;color:#9aa7ae;padding:10px 2px}',
      /* AUTO 4방향 가이드 */
      '#v5641AutoGuide{position:fixed;z-index:95;display:grid;grid-template-columns:auto auto auto;grid-template-rows:auto auto auto;gap:5px;pointer-events:none;opacity:0;transition:opacity .12s}',
      '#v5641AutoGuide.on{opacity:1}',
      '#v5641AutoGuide .ag{padding:4px 8px;border-radius:9px;border:1px solid rgba(242,206,110,.5);background:rgba(8,11,15,.92);color:#e8d9b0;font-size:10.5px;font-weight:900;white-space:nowrap;box-shadow:0 4px 12px rgba(0,0,0,.55)}',
      '#v5641AutoGuide .ag.on{border-color:#ffe9a8;background:linear-gradient(180deg,#ffe7a0,#d9a93c);color:#1a1206;box-shadow:0 0 14px rgba(255,210,120,.8)}',
      '#v5641AutoGuide .ag-up{grid-column:2;grid-row:1}',
      '#v5641AutoGuide .ag-left{grid-column:1;grid-row:2}',
      '#v5641AutoGuide .ag-mid{grid-column:2;grid-row:2;border-style:dashed;color:#8d9aa3}',
      '#v5641AutoGuide .ag-right{grid-column:3;grid-row:2}',
      '#v5641AutoGuide .ag-down{grid-column:2;grid-row:3}',
    ].join('\n');
    (document.body || document.documentElement).appendChild(st);
  } catch (e) {}

  function v5641GearDetailWithButtons(html) {
    try {
      if (!html || html.indexOf('data-gw="unequip"') >= 0) return html;
      return html.replace('<button class="gw-act" type="button" data-gw="enhance"', '<button class="gw-act" type="button" data-gw="unequip" data-slot="" title="해제 (가방으로)" style="color:#ffd0c4"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7l8 5 8-5M5 7h14v10H5z"/><path d="M12 12v5"/></svg><span>해제</span></button><button class="gw-act" type="button" data-gw="enhance"');
    } catch (e) { return html; }
  }
  const _v5641OrigRenderGearWheel = renderGearWheel;
  renderGearWheel = function () {
    const r = _v5641OrigRenderGearWheel.apply(this, arguments);
    try {
      const c = wheelWearer(); const ce = document.getElementById('gwCenter');
      if (ce && c) { const nm = ce.querySelector('.nm'); if (nm && !nm.querySelector('.gw-swap')) nm.insertAdjacentHTML('beforeend', '<button class="gw-swap" type="button" data-gw="swap" title="파티원 교체">교체</button>'); }
    } catch (e) {}
    return r;
  };
  const _v5641OrigRenderGearDetail = renderGearWheelDetail;
  renderGearWheelDetail = function () {
    const r = _v5641OrigRenderGearDetail.apply(this, arguments);
    try {
      const det = document.getElementById('gwDetail');
      if (det) {
        const b = det.querySelector('[data-gw="enhance"]');
        if (b && !det.querySelector('[data-gw="unequip"]')) {
          const c = wheelWearer(); const slot = GW_SEL ? GW_SEL.slot : null;
          if (slot) b.insertAdjacentHTML('beforebegin', '<button class="gw-act" type="button" data-gw="unequip" data-slot="' + slot + '" title="해제 (가방으로)" style="color:#ffd0c4"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7l8 5 8-5M5 7h14v10H5z"/><path d="M12 12v5"/></svg><span>해제</span></button>');
        }
      }
    } catch (e) {}
    return r;
  };
  /* 파티원 교체 팝업 */
  function ensureSwapDom() {
    let d = document.getElementById('v5641Swap');
    if (d) return d;
    d = document.createElement('div'); d.id = 'v5641Swap'; d.hidden = true;
    d.innerHTML = '<div class="sw-panel"><div class="sw-hd"><span class="sw-tt">파티원 교체</span><span class="sw-sub" id="swSub"></span><button class="sw-x" type="button" data-gw="swap-close">닫기</button></div><div class="sw-list" id="swList"></div></div>';
    d.addEventListener('click', function (e) {
      const t = e.target && e.target.closest ? e.target.closest('[data-gw]') : null;
      if (t) { onGearWheelAct(t.getAttribute('data-gw'), t); return; }
      if (e.target === d) { d.hidden = true; }
    });
    document.body.appendChild(d);
    return d;
  }
  function v5641OpenSwapPicker() {
    const cur = wheelWearer(); if (!cur) return null;
    const d = ensureSwapDom(); const list = d.querySelector('#swList'), sub = d.querySelector('#swSub');
    const inParty = new Set(['karina'].concat(save.party || []));
    const owned = (save.owned || []).filter(function (c) { return c && c.id !== 'karina' && c.id !== cur.id; });
    owned.sort(function (a, b) { const pa = (inParty.has(a.id) ? 1 : 0), pb = (inParty.has(b.id) ? 1 : 0); if (pa !== pb) return pb - pa; return (b.combatPower || 0) - (a.combatPower || 0); });
    if (sub) sub.textContent = cur.name + ' → 교체할 동료 선택 (' + owned.length + '명)';
    list.innerHTML = owned.length ? owned.map(function (c) {
      const G = GRADES[c.grade] || { name: c.grade, color: '#f2ce6e' };
      return '<button class="sw-row' + (inParty.has(c.id) ? ' on' : '') + '" type="button" data-gw="swap-pick" data-cid="' + escHtml(c.id) + '"><b>' + escHtml(c.name) + '</b><span class="sw-gr" style="color:' + G.color + '">' + escHtml(G.name) + '</span><span class="sw-lv">Lv.' + c.lv + ' · CP ' + (c.combatPower || 0) + '</span></button>';
    }).join('') : '<div class="sw-none">교체할 수 있는 보유 동료가 없습니다.</div>';
    d.hidden = false;
    try { state.v5641SwapPicker = { at: Date.now(), wearer: cur.id, n: owned.length }; } catch (e) {}
    return owned.length;
  }
  function v5641DoSwap(newId) {
    const cur = wheelWearer(); if (!cur || !newId) return null;
    const nc = compById(newId); if (!nc) return null;
    const arr = save.party || (save.party = []);
    let idx = arr.indexOf(cur.id);
    if (cur.id === 'karina') idx = 0;
    if (idx >= 0 && arr.length > 0) changeParty(idx, newId, 'swap');
    else changeParty(0, newId, 'add');
    const d = document.getElementById('v5641Swap'); if (d) d.hidden = true;
    state.bagWearer = newId; GW_SEL = null; v5641ClearSkillSel();
    try { renderGearWheel(); } catch (e2) {}
    try { state.lastV5641Swap = { at: Date.now(), from: cur.id, to: newId, toName: nc.name, party: (save.party || []).slice() }; } catch (e3) {}
    try { saveNow(); updateHud(); } catch (e4) {}
    toastSafe('🔄 파티원 교체 — ' + cur.name + ' → ' + nc.name, 'teal');
    return { ok: true, from: cur.id, to: newId, name: nc.name };
  }
  function v5641ClearSkillSel() { try { if (typeof _v5641OrigGearAct === 'function') _v5641OrigGearAct('skill', { dataset: { idx: '-1' } }); } catch (e) {} }
  const _v5641OrigGearAct = onGearWheelAct;
  onGearWheelAct = function (gw, el) {
    try {
      if (gw === 'unequip') {
        const c = wheelWearer(); if (!c) return null;
        const slot = (el && el.dataset && el.dataset.slot) || (GW_SEL && GW_SEL.slot);
        if (!slot) return null;
        const r = unequipItem(c.id, slot);
        GW_SEL = null; v5641ClearSkillSel();
        try { renderGearWheel(); } catch (e2) {}
        try { state.lastV5641Unequip = { at: Date.now(), cid: c.id, slot: slot, ok: !!(r && r.ok), reason: r && r.reason || null }; } catch (e3) {}
        try { toast(r && r.ok ? '🎒 해제 — ' + slotDefName(slot) + '을(를) 가방으로 되돌렸습니다' : '해제할 장비가 없습니다', r && r.ok ? 'teal' : ''); } catch (e4) {}
        return r;
      }
      if (gw === 'swap') { v5641OpenSwapPicker(); return true; }
      if (gw === 'swap-close') { const d = document.getElementById('v5641Swap'); if (d) d.hidden = true; return true; }
      if (gw === 'swap-pick') { return v5641DoSwap(el.dataset.cid); }
    } catch (e) {}
    return _v5641OrigGearAct.apply(this, arguments);
  };
  function slotDefName(slot) { try { return (GEAR_SLOTS[slot] || {}).name || slot; } catch (e) { return slot; } }

  /* ───────────────────────── 7) 🧭 AUTO 4방향 스와이프 (↑정지 · ↓귀환 · ←점사 · →각자) ───────────────────────── */
  const AG = { el: null, sx: 0, sy: 0, pid: null, down: false, dir: null, downAt: 0 };
  function ensureAutoGuide() {
    if (AG.el) return AG.el;
    const d = document.createElement('div'); d.id = 'v5641AutoGuide'; d.setAttribute('aria-hidden', 'true');
    d.innerHTML = '<span class="ag ag-up" data-dir="up">↑ AUTO 정지</span>' +
      '<span class="ag ag-left" data-dir="left">← 리더 점사</span>' +
      '<span class="ag ag-mid">AUTO</span>' +
      '<span class="ag ag-right" data-dir="right">각자도생 →</span>' +
      '<span class="ag ag-down" data-dir="down">↓ 귀환</span>';
    document.body.appendChild(d); AG.el = d; return d;
  }
  function v5641GuideShow(x, y, dir) {
    const g = ensureAutoGuide();
    const w = 218, h = 108;
    let lx = x - w / 2, ly = y - h - 26;
    lx = Math.max(6, Math.min(window.innerWidth - w - 6, lx)); ly = Math.max(6, Math.min(window.innerHeight - h - 6, ly));
    g.style.left = Math.round(lx) + 'px'; g.style.top = Math.round(ly) + 'px';
    g.classList.add('on');
    g.querySelectorAll('.ag[data-dir]').forEach(function (n) { n.classList.toggle('on', n.getAttribute('data-dir') === dir); });
  }
  function v5641GuideHide() { if (AG.el) AG.el.classList.remove('on'); }
  function v5641AutoDir(dx, dy) {
    const adx = Math.abs(dx), ady = Math.abs(dy);
    if (Math.max(adx, ady) < 24) return null;
    if (ady >= adx) return dy < 0 ? 'up' : 'down';
    return dx < 0 ? 'left' : 'right';
  }
  function v5641RunAutoDir(dir) {
    const ts = Date.now(); let res = null;
    try {
      if (dir === 'up') { v5635PauseToggle(); res = { mode: 'off', autoOff: !!(save && !save.auto) }; }
      else if (dir === 'down') { const ok = v5613TownReturnRespawn(karinaUnit); res = { town: true, ok: !!ok }; }
      else if (dir === 'left') { v5626SetAutoMode('leader'); res = { mode: 'leader' }; }
      else if (dir === 'right') { v5626SetAutoMode('free'); res = { mode: 'free' }; }
    } catch (e) { res = { error: String(e && e.message || e) }; }
    state.lastAutoSwipe = Object.assign({ at: ts, dir: dir, kind: 'v5641_4way' }, res || {});
    state.v5641AutoLast = Object.assign({ at: ts, dir: dir, auto: !!(save && save.auto), mode: (typeof CMD !== 'undefined' && CMD && CMD.autoMode) ? CMD.autoMode(save.auto) : null, map: state.map }, res || {});
    return state.v5641AutoLast;
  }
  (function bindAuto4() {
    const el = document.getElementById('btnAuto'); if (!el) return;
    el.addEventListener('pointerdown', function (e) {
      try { if (e.target && e.target.closest && e.target.closest('.as-seg')) return; /* 세그먼트 직접 탭은 기존 동작 */ } catch (e0) {}
      AG.sx = e.clientX; AG.sy = e.clientY; AG.pid = e.pointerId; AG.down = true; AG.dir = null; AG.downAt = Date.now();
    }, true);
    el.addEventListener('pointermove', function (e) {
      if (!AG.down || (AG.pid != null && e.pointerId !== AG.pid)) return;
      const dx = e.clientX - AG.sx, dy = e.clientY - AG.sy;
      if (Math.max(Math.abs(dx), Math.abs(dy)) < 12) return;
      AG.dir = v5641AutoDir(dx, dy) || AG.dir;
      const r = el.getBoundingClientRect();
      v5641GuideShow(r.left + r.width / 2, r.top, AG.dir);
    }, true);
    const end = function (e) {
      if (!AG.down) return; if (AG.pid != null && e && e.pointerId !== AG.pid) return;
      const dx = (e && e.clientX != null ? e.clientX : AG.sx) - AG.sx, dy = (e && e.clientY != null ? e.clientY : AG.sy) - AG.sy;
      const dir = v5641AutoDir(dx, dy) || AG.dir; AG.down = false; AG.pid = null; AG.dir = null; v5641GuideHide();
      if (dir) { try { if (e) { e.preventDefault(); e.stopImmediatePropagation(); } } catch (e1) {} v5641RunAutoDir(dir); }
    };
    el.addEventListener('pointerup', end, true);
    el.addEventListener('pointercancel', end, true);
  })();

  /* ───────────────────────── 8) 메인 루프 훅 ───────────────────────── */
  let _v5641LoopBound = false;
  function v5641LoopTick(dt, t) {
    try { v5641LuluTick(dt, t); } catch (e) {}
  }
  /* animateUnit 은 메인 루프가 직접 호출 → 루루는 프레임 콜백(FX)에 얹는다 */
  try {
    const s0 = window.__JIU_V5641_STATE__ = { lulu: null, ticks: 0 };
    FX.push({ kind: 'v5641Lulu', _v5641: true, update: function (dt) { s0.ticks++; try { const t = state.clockT != null ? state.clockT : (performance.now() / 1000); v5641LoopTick(dt, t); } catch (e) {} return false; } });
  } catch (e) {}

  /* ───────────────────────── 9) 검증 API ───────────────────────── */
  function v5641AttachApi() {
    const A = window.__JIU3D__; if (!A) return;
    A.v5641 = {
      version: V5641.VER,
      winter: function () {
        const zs = (CONT_ZONES.winter_field || []).map(function (z) { return { id: z.id, lvMin: z.lvMin, lvMax: z.lvMax, pool: Object.keys(z.pool || {}) }; });
        const C = CONT.maps.winter_field || {};
        return { zones: zs, bosses: (C.bosses || []).map(function (b) { return { kind: b.kind, name: b.name, role: b.role, zone: b.zone, u: b.u, v: b.v }; }), models: (MAP_DEFS.winter_field || {}).models || [], pool: (MAP_DEFS.winter_field || {}).pool || {} };
      },
      snowModels: function () {
        return ['frost_fang_wolf', 'snowfield_kobold', 'frost_crystal_golem', 'snowfield_troll', 'blizzard_spirit', 'white_yeti', 'lulu_v5', 'winter_boss_dragon'].map(function (k) { const M = MODELS[k] || {}; return { key: k, inModels: !!MODELS[k], inModelKeys: MODEL_KEYS.indexOf(k) >= 0, inRigged: RIGGED_KEYS.indexOf(k) >= 0, loaded: !!state.loaded[k], rig: !!RIG_TEMPLATES[k], rigJoints: RIG_TEMPLATES[k] ? Object.keys(RIG_TEMPLATES[k].info.bones).length : 0, base: M.base, cm: M.cm, url: M.url, tris: M.tris, bytes: M.bytes }; });
      },
      enemyDefs: function (kind) {
        const E = ENEMY_DEFS[kind]; if (!E) return null;
        return { kind: kind, name: E.name, model: E.model || kind, lv: E.lv, hp: E.hp, atk: E.atk, exp: E.exp, lumen: E.lumen, boss: !!E.boss, drops: !!E.drops, race: E.race, levelRule: E.levelRule };
      },
      bossInfo: function () {
        const list = enemies.filter(function (e) { return e && !e.dying && (e.kind === V5641.DRAGON || e.variant === V5641.DRAGON); }).map(function (e) { return { kind: e.kind, variant: e.variant, lv: e.enemyLvl, hp: Math.round(e.hp), hpMax: Math.round(e.hpMax), base: +e.base.toFixed(3), x: +e.x.toFixed(2), z: +e.z.toFixed(2), contBoss: !!e.contBoss, innerScale: e.inner ? +e.inner.scale.x.toFixed(3) : null, visible: !!(e.root && e.root.visible && e.root.parent) }; });
        return { alive: list, stats: state.lastV5641DragonKill || null, story: window.JIU3D_WINTER_STORY ? { unlocked: window.JIU3D_WINTER_STORY.isUnlocked(save), visible: window.JIU3D_WINTER_STORY.visible(save).name } : null, cd: (save && save.contBossCd) ? { winter: save.contBossCd['winter_field:' + V5641.DRAGON] || 0 } : null };
      },
      killDragon: function () { const e = enemies.find(function (x) { return x && !x.dying && x.kind === V5641.DRAGON; }); if (!e) return { error: 'no_dragon' }; const before = v5631BookCount ? v5631BookCount(V5641.BLIZZARD_BOOK) : 0; killEnemy(e, karinaUnit); return { killed: true, kill: state.lastV5641DragonKill || null, bookBefore: before, bookAfter: v5631BookCount ? v5631BookCount(V5641.BLIZZARD_BOOK) : null, story: window.JIU3D_WINTER_STORY ? { unlocked: window.JIU3D_WINTER_STORY.isUnlocked(save), name: window.JIU3D_WINTER_STORY.visible(save).name, line: window.JIU3D_WINTER_STORY.visible(save).line } : null }; },
      lulu: function () { const u = LULU.unit; return { spawned: !!u, state: state.v5641Lulu || null, modelLoaded: !!state.loaded['lulu_v5'], orb: !!u && !!LULU.orb, orbPos: (u && LULU.orb) ? [+LULU.orb.position.x.toFixed(3), +LULU.orb.position.y.toFixed(3), +LULU.orb.position.z.toFixed(3)] : null, map: state.map, visible: !!(u && u.root && u.root.visible && u.root.parent) }; },
      summon: function () {
        const S = window.JIU_KARINA_SPIRIT_TINT || null;
        return { modelCfg: { models: KARINA_SUMMON.models || [], count: KARINA_SUMMON.count, baseScale: KARINA_SUMMON.baseScale }, units: (state.summonUnits || []).map(function (u) { return { kind: u.kind, slot: u.slot, alive: !!u.alive, aoVisible: !!(u.ao && u.ao.visible), aoScaleX: u.ao ? +u.ao.scale.x.toFixed(4) : null, castShadow: (function () { let n = 0; u.root.traverse(function (o) { if (o && (o.isMesh || o.isSkinnedMesh) && (o.castShadow || o.receiveShadow)) n++; }); return n; })(), hasFloat: !!u.spiritFloat, float: u.spiritFloat || null, h: +u.root.position.y.toFixed(4), tintB: !!(u.kind === V5641.SPIRIT), base: +u.base.toFixed(3) }; }) };
      },
      skills: function () { return ['cleave', 'dash_slash', 'armor_crush', 'blizzard'].map(function (id) { const sk = V5631_BY_ID[id]; const t = V5630_TEX['v5631_' + id]; return sk ? { id: id, name: sk.name, tier: sk.tier, jobs: sk.jobs, jobText: sk.jobText, mp: sk.mp, cdSec: sk.cdSec, mult: sk.mult, radius: sk.radius, sheet: sk.sheet, sheetSize: sk.sheetSize, icon: sk.icon, bookId: sk.bookId, inArt: !!V5630_ART['v5631_' + id], texLoaded: !!(t && t.image && t.image.width), texW: t && t.image ? t.image.width : 0, bookInCatalog: !!(CS && CS.synth && CS.synth.books && (CS.synth.books() || []).some(function (b) { return b.id === sk.bookId; })) } : { id: id, missing: true }; }); },
      jobs: function () { const out = {}; try { (save.owned || []).forEach(function (c) { out[c.name] = v5631ClassOf(c); }); } catch (e) {} return { classes: out, classValues: Array.from(new Set(Object.values(out))), karina: v5631ClassOf(compById('karina')), weaponGroupKarina: v5632WeaponGroupOf(compById('karina')), mageAllow: (V5632_WEAPON_ALLOW.mage || {}).allow || [], necroInSkills: V5631_SKILLS.concat(V5631_UNIQUES).filter(function (s) { return (s.jobs || []).indexOf('네크로맨서') >= 0 || s.jobText === '네크로맨서'; }).map(function (s) { return s.id; }) }; },
      castSkill: function (cid, id) { try { const c = compById(cid || 'karina'); const u = partyUnits.find(function (x) { return x.comp === c; }) || karinaUnit; const e = enemies.find(function (x) { return x && !x.dying; }) || spawnEnemy('slime', { x: u.x + 1.1, z: u.z }); const hs = { id: id }; const rec = v5631SharedCast(u, c, e, Math.round((c.skillPow || 10) * 1.0), 0.5, hs); return { rec: rec, flip: rec && rec.flip || null }; } catch (e) { return { error: String(e && e.message || e) }; } },
      armorBreak: function (kind) { const e = enemies.find(function (x) { return x && !x.dying && x.kind === (kind || 'slime'); }); return e ? { kind: e.kind, broken: v5641IsBroken(e), until: e.v5641BreakUntil || null, leftMs: e.v5641BreakUntil ? Math.max(0, e.v5641BreakUntil - Date.now()) : 0 } : null; },
      reforge: function () { return { tierW: JSON.parse(JSON.stringify(OPT_TIER_W)), gearOptsAtBirth: (function () { try { const g = makeGear('weapon', 'rare', 20); return (g.opts || []).length; } catch (e) { return -1; } })(), lines: OPT_LINES }; },
      dungeon: function () {
        const dd = save.dungeon || {}, gd = save.gearDungeon || {};
        return { map: state.map, kindIn: v5641DunKindOfMap(state.map), lumen: { leftSec: dd.leftSec != null ? +Number(dd.leftSec).toFixed(1) : null, until: dd.until || null, untilLeftSec: dd.until ? +((dd.until - Date.now()) / 1000).toFixed(1) : null, lastFieldMapId: dd.lastFieldMapId || null, returnPos: dd.returnPos || null, date: dd.date || null }, gear: { leftSec: gd.leftSec != null ? +Number(gd.leftSec).toFixed(1) : null, until: gd.until || null, lastFieldMapId: gd.lastFieldMapId || null }, dungeonReturn: state.dungeonReturn || null, saveDungeonReturn: save.dungeonReturn || null, lastEnter: state.lastV5641DunEnter || null, lastExpire: state.lastV5641DunExpire || null, lastFieldMapIdSave: save.lastFieldMapId || null };
      },
      setDungeonUntil: function (kind, untilMs) { const D = kind === 'gear' ? v5633GearDungeonState() : v5632DungeonState(); D.until = Number(untilMs); D.untilDay = v5632KstDate(); D.leftSec = Math.max(0, (D.until - Date.now()) / 1000); saveNow(); return { until: D.until, leftSec: +D.leftSec.toFixed(1) }; },
      setDungeonLeft: function (kind, sec) { const D = kind === 'gear' ? v5633GearDungeonState() : v5632DungeonState(); D.leftSec = Number(sec); D.until = Date.now() + Number(sec) * 1000; D.untilDay = v5632KstDate(); saveNow(); return { until: D.until, leftSec: D.leftSec }; },
      gearUI: function () { const d = document.getElementById('gwDetail'); const c = document.getElementById('gwCenter'); return { hasUnequip: !!(d && d.querySelector('[data-gw="unequip"]')), hasSwap: !!(c && c.querySelector('.gw-swap')), actions: d ? Array.from(d.querySelectorAll('.gw-act')).map(function (b) { return (b.getAttribute('data-gw') || '') + ':' + (b.textContent || '').trim(); }) : [], swapOpen: !!(document.getElementById('v5641Swap') && !document.getElementById('v5641Swap').hidden), swapRows: document.querySelectorAll('#v5641Swap .sw-row').length, wearer: (function () { try { return wheelWearer().id; } catch (e) { return null; } })(), party: (save.party || []).slice() }; },
      swapPick: function (cid) { return v5641DoSwap(cid); },
      unequip: function (slot) { const c = wheelWearer(); const r = unequipItem(c.id, slot || (GW_SEL && GW_SEL.slot)); renderGearWheel(); return r; },
      autoSwipe: function () { return { last: state.v5641AutoLast || null, guide: !!(AG.el && AG.el.classList.contains('on')), mode: (typeof CMD !== 'undefined' && CMD && CMD.autoMode) ? CMD.autoMode(save.auto) : (save.auto ? 'leader' : 'off') }; },
      runAutoDir: function (dir) { return v5641RunAutoDir(dir); },
      errors: function () { return (window.__errors || []).slice(-10); },
    };
  }
  setTimeout(v5641AttachApi, 0); setTimeout(v5641AttachApi, 2600);

  /* 부팅 직후 1회: 오프라인 던전 만료 점검(재접속 복귀) */
  setTimeout(function () { try { v5641OfflineDunAudit(); } catch (e) {} }, 1200);
})();
