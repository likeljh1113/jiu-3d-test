
/* ═════════════ v5.6.42 통합 모듈 (0 크레딧 · images 0 · Tripo 0) ═════════════ */
/* ═════════════ v5.6.42 통합 모듈 (0 크레딧 · images 0 · Tripo 0) ═════════════
   · 📖 5등급 스킬북 리니지W 사냥 드랍 계단 실배선 (BIBLE.md v5.6.42 정본 · #84052·#84064·#84085·#84106·#84127)
       일반 Lv.10+ 0.02% · 매직 Lv.20~29 0.02% / 30~44 0.035% / 45+ 0.05% / 정예·변종 0.10% / 준보스 2.5% / 보스 10.0%
       희귀 Lv.30+ 0.002% · 영웅 Lv.40+ 일반 0.0005% / 준보스 0.1% / 보스 0.5% · 전설 준보스 0.05% / 보스 0.1%
     → killEnemy 훅에서 실제 굴림·지급(CS.synth.addBook) · __JIU3D__.v5642.dropTable() / simulate(n) / probeKill()
   · 🔥 화룡(fire_dragon) 3D GLB + B안(×2.2) 마그마 자체 발광 셰이더 등록 (MODELS/MODEL_KEYS/RIGGED_KEYS/MOTION_CLASS)
     — 차기 용의 계곡(화산) 맵 배치 대기 · loadOne 후 템플릿 재질 + makeRigInstance 클론 재질에 B안 적용
   · 🧭 여정 휠 40줄(여정 25 + 아지트 반응 15) 병합본 검증 API (스포일러 잠금 유지 — 빙룡 토벌 전 루루 진실 비노출)
   ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';
  if (window.__JIU_V5642__) return;
  window.__JIU_V5642__ = { ver: 'v5.6.42', at: Date.now() };

  const V5642 = {
    VER: 'v5.6.42',
    DRAGON_MODEL: 'fire_dragon',
    DRAGON_URL: 'assets/fire_dragon_h35_opt.glb',
    DRAGON_EMISSIVE_PRESET: 'B',
    JOURNEY_PACK: 'story_pack_20270101_journey_winter',
    JOURNEY_NEW: 25, REACTION_NEW: 15,
    RUMOR_URL: 'assets/story_v5638/rumor_wheel_lines.json?v=5642',
    CHATTER_URL: 'assets/story_v5638/companion_chatter_30.json?v=5642',
  };

  function toastSafe(msg, tone) { try { toast(msg, tone || ''); } catch (e) {} }

  /* ────────────────────────────────────────────────────────────────────────
     1) 5등급 스킬북 사냥 드랍 계단 — BIBLE.md 정본 (2027-01-01 · v5.6.42)
        cat: normal(일반) · elite(정예/변종) · midBoss(준보스 4h 쿨) · boss(보스)
     ──────────────────────────────────────────────────────────────────────── */
  const TIERS = ['common', 'magic', 'rare', 'hero', 'legend'];
  const TIER_LABEL = { common: '일반', magic: '매직', rare: '희귀', hero: '영웅', legend: '전설' };
  const TIER_COLOR = { common: '#cfd6e2', magic: '#5fe08a', rare: '#4aa2ff', hero: '#ff4d57', legend: '#c07cff' };
  const DROP_TABLE = {
    common: [
      { cat: 'normal', lvMin: 10, lvMax: 999, pct: 0.02 },
    ],
    magic: [
      { cat: 'normal', lvMin: 20, lvMax: 29, pct: 0.02 },
      { cat: 'normal', lvMin: 30, lvMax: 44, pct: 0.035 },
      { cat: 'normal', lvMin: 45, lvMax: 999, pct: 0.05 },
      { cat: 'elite', lvMin: 20, lvMax: 999, pct: 0.10 },
      { cat: 'midBoss', lvMin: 20, lvMax: 999, pct: 2.5 },
      { cat: 'boss', lvMin: 20, lvMax: 999, pct: 10.0 },
    ],
    rare: [
      { cat: 'normal', lvMin: 30, lvMax: 999, pct: 0.002 },
    ],
    hero: [
      { cat: 'normal', lvMin: 40, lvMax: 999, pct: 0.0005 },
      { cat: 'midBoss', lvMin: 40, lvMax: 999, pct: 0.1 },
      { cat: 'boss', lvMin: 40, lvMax: 999, pct: 0.5 },
    ],
    legend: [
      { cat: 'midBoss', lvMin: 1, lvMax: 999, pct: 0.05 },
      { cat: 'boss', lvMin: 1, lvMax: 999, pct: 0.1 },
    ],
  };
  /* 독립 기대표 — 실배선(dropRates)과 분리된 정본 값으로 대조하기 위한 스펙 행렬 */
  const DROP_SPEC = [
    ['common', 9, 'normal', 0], ['common', 10, 'normal', 0.02], ['common', 45, 'normal', 0.02], ['common', 45, 'elite', 0], ['common', 45, 'boss', 0],
    ['magic', 19, 'normal', 0], ['magic', 20, 'normal', 0.02], ['magic', 29, 'normal', 0.02], ['magic', 30, 'normal', 0.035], ['magic', 44, 'normal', 0.035], ['magic', 45, 'normal', 0.05], ['magic', 60, 'normal', 0.05],
    ['magic', 19, 'elite', 0], ['magic', 20, 'elite', 0.10], ['magic', 40, 'elite', 0.10], ['magic', 19, 'midBoss', 0], ['magic', 20, 'midBoss', 2.5], ['magic', 45, 'midBoss', 2.5],
    ['magic', 19, 'boss', 0], ['magic', 20, 'boss', 10.0], ['magic', 45, 'boss', 10.0],
    ['rare', 29, 'normal', 0], ['rare', 30, 'normal', 0.002], ['rare', 60, 'normal', 0.002], ['rare', 60, 'elite', 0], ['rare', 60, 'boss', 0],
    ['hero', 39, 'normal', 0], ['hero', 40, 'normal', 0.0005], ['hero', 39, 'midBoss', 0], ['hero', 40, 'midBoss', 0.1], ['hero', 45, 'midBoss', 0.1], ['hero', 39, 'boss', 0], ['hero', 40, 'boss', 0.5], ['hero', 60, 'boss', 0.5],
    ['legend', 10, 'normal', 0], ['legend', 45, 'normal', 0], ['legend', 30, 'elite', 0], ['legend', 10, 'midBoss', 0.05], ['legend', 30, 'midBoss', 0.05], ['legend', 10, 'boss', 0.1], ['legend', 45, 'boss', 0.1],
  ];

  function v5642Rate(tier, lv, cat) {
    const rows = DROP_TABLE[tier]; if (!rows) return 0;
    const L = Math.max(1, Math.round(Number(lv) || 1));
    let out = 0;
    for (let i = 0; i < rows.length; i++) {
      const r = rows[i];
      if (r.cat !== cat) continue;
      if (L < r.lvMin || L > r.lvMax) continue;
      if (r.pct > out) out = r.pct;
    }
    return out;
  }
  function v5642RatesFor(info) {
    const o = {};
    for (let i = 0; i < TIERS.length; i++) o[TIERS[i]] = v5642Rate(TIERS[i], info.lv, info.cat);
    return o;
  }

  /* 드랍 풀 — 해당 등급 공용 스킬북(V5631_SKILLS) · 세이렌 전용 그림자 소환은 제외
     ※ V5631_SKILLS.tier 체계(common/uncommon/rare/epic/legend) ↔ 드랍 5등급(common/magic/rare/hero/legend) 매핑 */
  const SKILLTIER_TO_TIER = { common: 'common', uncommon: 'magic', rare: 'rare', epic: 'hero', legend: 'legend' };
  let _v5642Pools = null;
  function v5642Pools() {
    if (_v5642Pools) return _v5642Pools;
    const p = { common: [], magic: [], rare: [], hero: [], legend: [] };
    try {
      for (let i = 0; i < V5631_SKILLS.length; i++) {
        const s = V5631_SKILLS[i];
        if (s.seirenOnlyJob) continue;
        const dt = SKILLTIER_TO_TIER[s.tier];
        if (!dt || !p[dt]) continue;
        p[dt].push(s.bookId);
      }
    } catch (e) {}
    _v5642Pools = p; return p;
  }
  function v5642GrantBook(bookId, n) {
    try { if (CS && CS.synth && CS.synth.addBook) { CS.synth.addBook(bookId, n || 1); return true; } } catch (e) {}
    return false;
  }

  /* 몬스터 분류 — general(일반) · elite(정예/변종) · midBoss(준보스) · boss(보스) */
  function v5642MonsterInfo(e) {
    const E = (e && e.enemyDef) || {};
    const cd = (e && e.contBossDef) || null;
    const role = cd ? String(cd.role || '') : '';
    let cat = 'normal';
    if (E.boss || role === 'region_boss') cat = 'boss';
    else if (E.midBoss || role === 'mid_boss' || role === 'mini_boss') cat = 'midBoss';
    else if (E.elite || (e && e.enhanced) || E.enhanced) cat = 'elite';
    const lvRaw = (e && e.enemyLvl != null) ? e.enemyLvl : (E.lv != null ? E.lv : 1);
    const lv = Math.max(1, Math.round(Number(lvRaw) || 1));
    return {
      kind: (e && (e.variant || e.kind)) || '', model: (e && e.kind) || '',
      name: E.name || (e && (e.variant || e.kind)) || '', lv: lv, cat: cat,
      role: role || null, isContBoss: !!(e && e.contBoss),
    };
  }

  /* 한 번의 처치 굴림 — 등급별 독립 롤. rnd 주입으로 결정적 검증 가능 */
  function v5642RollBooks(info, rnd) {
    const r = (typeof rnd === 'function') ? rnd : Math.random;
    const out = [];
    const pools = v5642Pools();
    for (let i = 0; i < TIERS.length; i++) {
      const t = TIERS[i];
      const pct = v5642Rate(t, info.lv, info.cat);
      if (!(pct > 0)) continue;
      if (r() * 100 < pct) {
        const pool = pools[t]; if (!pool || !pool.length) continue;
        const idx = Math.floor(r() * pool.length) % pool.length;
        const bookId = pool[idx];
        const sk = (typeof V5631_BOOK_SKILL !== 'undefined' && V5631_BOOK_SKILL[bookId]) ||
                   (typeof V5631_BY_ID !== 'undefined' && V5631_BY_ID[bookId]) || null;
        out.push({ tier: t, tierName: TIER_LABEL[t], bookId: bookId, skillId: sk ? sk.id : null, name: sk ? sk.name : bookId, pct: pct });
      }
    }
    return out;
  }
  /* u(0..1) 로 등급별 발동 여부만 판정 — 경계값 정확 대조용 */
  function v5642RollFor(lv, cat, u) {
    const info = { lv: lv, cat: cat };
    const out = [];
    for (let i = 0; i < TIERS.length; i++) {
      const pct = v5642Rate(TIERS[i], lv, cat);
      if (pct > 0 && (Number(u) * 100) < pct) out.push(TIERS[i]);
    }
    return out;
  }

  function v5642OnKillDrop(e, info, killer) {
    const got = v5642RollBooks(info);
    if (!got.length) return null;
    let x = 0, z = 0, py = 0.5;
    try { x = e.x; z = e.z; py = Math.min(0.8, MODELS[e.kind].nativeH * uBase(e) * 0.6); } catch (e0) {}
    for (let i = 0; i < got.length; i++) {
      const g = got[i];
      v5642GrantBook(g.bookId, 1);
      try {
        const tone = (g.tier === 'hero' || g.tier === 'legend') ? 'gold' : 'teal';
        toastSafe('📖 [' + g.tierName + ' 스킬북] 「' + g.name + '」 획득! (가방 → 스킬북)', tone);
        spawnPickup(x, py, z, parseInt(TIER_COLOR[g.tier].slice(1), 16), '+' + g.tierName + ' 스킬북', 'lumen');
      } catch (e1) {}
    }
    state.lastV5642Drop = { at: Date.now(), monster: info.name, kind: info.kind, lv: info.lv, cat: info.cat, got: got, map: state.map };
    try { saveNow(); } catch (e2) {}
    return got;
  }

  const _v5642OrigKillEnemy = killEnemy;
  killEnemy = function (e, killer) {
    let info = null;
    try { if (e && !e.dying && e.enemyDef) info = v5642MonsterInfo(e); } catch (e0) {}
    const r = _v5642OrigKillEnemy.apply(this, arguments);
    if (info) {
      try { v5642OnKillDrop(e, info, killer); } catch (err) { try { window.__errors.push('v5642Drop:' + (err && err.message)); } catch (e1) {} }
    }
    return r;
  };

  /* 시뮬레이션 — 실제 굴림 함수와 동일한 확률(rand)로 n회 독립 시행 */
  function v5642Simulate(n, lv, cat, rnd) {
    n = Math.max(0, Math.floor(Number(n) || 0));
    const r = (typeof rnd === 'function') ? rnd : Math.random;
    const hits = { common: 0, magic: 0, rare: 0, hero: 0, legend: 0 };
    for (let i = 0; i < n; i++) {
      const got = v5642RollFor(lv, cat, r());
      for (let k = 0; k < got.length; k++) hits[got[k]]++;
    }
    const exp = {}, obs = {}, sigma = {};
    for (let i = 0; i < TIERS.length; i++) {
      const t = TIERS[i], p = v5642Rate(t, lv, cat) / 100;
      exp[t] = +(p * 100).toFixed(6);
      obs[t] = n ? +(hits[t] / n * 100).toFixed(6) : 0;
      sigma[t] = +Math.sqrt(n * p * (1 - p)).toFixed(3);
    }
    return { n: n, lv: lv, cat: cat, hits: hits, expectedPct: exp, observedPct: obs, sigmaHits: sigma };
  }

  /* ────────────────────────────────────────────────────────────────────────
     2) 🔥 화룡 3D 등록 — B안(×2.2 시네마틱 용암 코어) 마그마 자체 발광
        (assets/jiu3d_fire_dragon_emissive_v5642.js → window.JIU_FIRE_DRAGON_EMISSIVE)
     ──────────────────────────────────────────────────────────────────────── */
  function v5642EmissiveLib() { return (typeof window.JIU_FIRE_DRAGON_EMISSIVE !== 'undefined') ? window.JIU_FIRE_DRAGON_EMISSIVE : null; }
  function v5642ApplyEmissiveToMats(mats, preset) {
    const lib = v5642EmissiveLib(); if (!lib) return 0;
    let n = 0;
    (mats || []).forEach(function (m) { if (!m) return; try { lib.apply(m, preset || V5642.DRAGON_EMISSIVE_PRESET); n++; } catch (e) {} });
    return n;
  }
  function v5642ApplyEmissiveToScene(scene, preset) {
    const lib = v5642EmissiveLib(); if (!lib || !scene) return 0;
    try { return lib.applyToObject(scene, preset || V5642.DRAGON_EMISSIVE_PRESET); } catch (e) { return 0; }
  }

  /* loadOne 훅 — fire_dragon 로드 직후 템플릿 씬 재질에 B안 발광 적용 */
  const _v5642OrigLoadOne = loadOne;
  loadOne = function (key) {
    let p = _v5642OrigLoadOne.apply(this, arguments);
    if (key === V5642.DRAGON_MODEL && p && p.then) {
      p = p.then(function (ok) {
        try { if (RIG_TEMPLATES[key] && RIG_TEMPLATES[key].root) v5642ApplyEmissiveToScene(RIG_TEMPLATES[key].root, V5642.DRAGON_EMISSIVE_PRESET); } catch (e) {}
        return ok;
      });
    }
    return p;
  };
  /* makeRigInstance 훅 — 클론 재질은 onBeforeCompile 이 복사되지 않으므로 인스턴스 생성 시 재적용 */
  const _v5642OrigMakeRig = makeRigInstance;
  makeRigInstance = function (key, weaponKey) {
    const rig = _v5642OrigMakeRig.apply(this, arguments);
    try {
      if (key === V5642.DRAGON_MODEL && rig && rig.mats) v5642ApplyEmissiveToMats(rig.mats, V5642.DRAGON_EMISSIVE_PRESET);
    } catch (e) {}
    return rig;
  };

  function v5642FireDragonInfo() {
    const M = (typeof MODELS !== 'undefined' && MODELS[V5642.DRAGON_MODEL]) || null;
    const T = (typeof RIG_TEMPLATES !== 'undefined' && RIG_TEMPLATES[V5642.DRAGON_MODEL]) || null;
    let mats = 0, active = 0, preset = null;
    try {
      if (T && T.root) T.root.traverse(function (o) {
        if (!o.isMesh || !o.material) return;
        const arr = Array.isArray(o.material) ? o.material : [o.material];
        arr.forEach(function (m) { mats++; const st = m && m._jiuFireDragonEmissive; if (st && st.active) { active++; preset = st.preset; } });
      });
    } catch (e) {}
    const lib = v5642EmissiveLib();
    return {
      key: V5642.DRAGON_MODEL, label: M ? M.label : null, url: M ? M.url : null, bytes: M ? M.bytes : null, tris: M ? M.tris : null,
      cm: M ? M.cm : null, base: M ? M.base : null, nativeH: M ? M.nativeH : null, halfW: M ? M.halfW : null,
      inModels: !!M, inModelKeys: MODEL_KEYS.indexOf(V5642.DRAGON_MODEL) >= 0, inRigged: RIGGED_KEYS.indexOf(V5642.DRAGON_MODEL) >= 0,
      motionClass: (typeof motionClassOf === 'function') ? motionClassOf(V5642.DRAGON_MODEL) : null,
      loaded: !!(state && state.loaded && state.loaded[V5642.DRAGON_MODEL]), rigReady: !!T,
      rigJoints: T && T.info && T.info.bones ? Object.keys(T.info.bones).length : 0,
      mats: mats, emissiveActive: active, emissivePreset: preset,
      emissiveLib: lib ? { version: lib.version, presets: Object.keys(lib.PRESETS || {}) } : null,
      presetB: lib && lib.PRESETS ? { label: lib.PRESETS.B.label, intensity: lib.PRESETS.B.intensity } : null,
      placedInMap: false, pendingMap: 'dragon_valley (용의 계곡 · 화산)',
      buildInfo: (function () { try { const g = (T && T.info && T.info.meshes) ? T.info.meshes.length : 0; return { meshes: g }; } catch (e) { return null; } })(),
    };
  }
  function v5642LoadFireDragon() {
    if (!MODELS[V5642.DRAGON_MODEL]) return Promise.resolve({ error: 'not_registered' });
    return loadOne(V5642.DRAGON_MODEL).then(function () { return v5642FireDragonInfo(); }).catch(function (e) { return { error: String(e && e.message || e) }; });
  }

  /* ────────────────────────────────────────────────────────────────────────
     3) 🧭 여정 휠 40줄 스토리 팩 병합 검증 (여정 25 + 아지트 반응 15)
     ──────────────────────────────────────────────────────────────────────── */
  function v5642JourneyCheck() {
    const jp = fetch(V5642.RUMOR_URL).then(function (r) { return r.json(); });
    const cp = fetch(V5642.CHATTER_URL).then(function (r) { return r.json(); });
    return Promise.all([jp, cp]).then(function (arr) {
      const rj = arr[0] || {}, cj = arr[1] || {};
      const rumors = rj.rumors || [], lines = cj.lines || [];
      const jwIds = []; for (let i = 1; i <= V5642.JOURNEY_NEW; i++) jwIds.push('jw_' + ('0' + i).slice(-2));
      const hrIds = []; for (let i = 1; i <= V5642.REACTION_NEW; i++) hrIds.push('hr_' + ('0' + i).slice(-2));
      const rById = {}; rumors.forEach(function (x) { rById[x.id] = x; });
      const lById = {}; lines.forEach(function (x) { lById[x.id] = x; });
      const jwFound = jwIds.filter(function (id) { return !!rById[id]; });
      const hrFound = hrIds.filter(function (id) { return !!lById[id]; });
      const jwLines = jwIds.map(function (id) { return rById[id]; }).filter(Boolean);
      /* 스포일러 잠금: 병합 문구가 루루 = 백야의 빙룡 진실을 노출하지 않는다 */
      const spoilerWords = ['화신', '정체는', '정체가', '들켜버렸', '진실은'];
      const spoilerHits = [];
      jwLines.forEach(function (x) {
        const s = String(x.title || '') + ' ' + String(x.line || '');
        spoilerWords.forEach(function (w) { if (s.indexOf(w) >= 0) spoilerHits.push({ id: x.id, word: w }); });
      });
      /* 빙룡 토벌 전 가시 스토리 잠금 확인 */
      let story = null;
      try {
        const WS = window.JIU3D_WINTER_STORY;
        if (WS) story = { unlocked: !!WS.isUnlocked(save), visibleName: WS.visible(save).name, spoilerActsLocked: (WS.visible(save).acts || []).filter(function (a) { return a.locked; }).length };
      } catch (e) { story = { error: String(e && e.message || e) }; }
      const cats = {}; rumors.forEach(function (x) { cats[x.category || '?'] = (cats[x.category || '?'] || 0) + 1; });
      return {
        rumorsTotal: rumors.length, rumorsCounts: rj.counts || null,
        jwFound: jwFound.length, jwExpected: V5642.JOURNEY_NEW, jwMissing: jwIds.filter(function (id) { return !rById[id]; }),
        reactionsTotal: lines.length, hrFound: hrFound.length, hrExpected: V5642.REACTION_NEW, hrMissing: hrIds.filter(function (id) { return !lById[id]; }),
        newLines: jwLines.length + hrFound.length, spoilerHits: spoilerHits, story: story,
        categories: cats, chatterCounts: cj.counts || null,
        pass: jwFound.length === V5642.JOURNEY_NEW && hrFound.length === V5642.REACTION_NEW && spoilerHits.length === 0,
      };
    });
  }

  /* ────────────────────────────────────────────────────────────────────────
     4) 검증 API — window.__JIU3D__.v5642
     ──────────────────────────────────────────────────────────────────────── */
  function v5642DropTableInfo() {
    const table = [];
    TIERS.forEach(function (t) { DROP_TABLE[t].forEach(function (r) { table.push({ tier: t, tierName: TIER_LABEL[t], cat: r.cat, lvMin: r.lvMin, lvMax: r.lvMax, pct: r.pct }); }); });
    const mismatches = [];
    DROP_SPEC.forEach(function (s) {
      const got = v5642Rate(s[0], s[1], s[2]);
      if (Math.abs(got - s[3]) > 1e-9) mismatches.push({ tier: s[0], lv: s[1], cat: s[2], expect: s[3], got: got });
    });
    const pools = v5642Pools();
    const poolOut = {}; TIERS.forEach(function (t) { poolOut[t] = { n: pools[t].length, books: pools[t].slice() }; });
    return {
      version: V5642.VER,
      source: 'BIBLE.md v5.6.42 정본 계단 (#84052 매직 · #84064 일반 · #84085 희귀 · #84106 영웅 · #84127 전설)',
      table: table, specRows: DROP_SPEC.length, specPass: DROP_SPEC.length - mismatches.length, specAllPass: mismatches.length === 0, mismatches: mismatches,
      pools: poolOut,
      rates: function (lv, cat) { return v5642RatesFor({ lv: lv, cat: cat }); },
      wired: true,
    };
  }

  /* 실제 처치 훅 실배선 증명 — spawnEnemy → enemyDef/레벨 조정 → killEnemy(실경로) */
  function v5642ProbeKill(opts) {
    opts = opts || {};
    const kind = opts.kind || 'slime';
    const cat = opts.cat || 'normal';
    const lv = Math.max(1, Math.round(Number(opts.lv) || 10));
    const forceRnd = (opts.forceRnd != null) ? Number(opts.forceRnd) : 0;
    const u = (typeof karinaUnit !== 'undefined' && karinaUnit) ? karinaUnit : null;
    if (!u) return { error: 'no_leader' };
    let e = null;
    /* 안전구역(마을) 안에서는 spawnEnemy 가 거부되므로 리더 주변을 점점 넓게 훑어 안전구역 밖 스폰 지점을 찾는다 */
    const radii = [1.1, 1.6, 2.2, 3, 4, 6, 8, 12, 16, 20, 26, 32, 40];
    try {
      for (let k = 0; k < radii.length && !e; k++) {
        for (let a = 0; a < 8 && !e; a++) {
          const ang = a * Math.PI / 4;
          e = spawnEnemy(kind, { x: u.x + Math.cos(ang) * radii[k], z: u.z + Math.sin(ang) * radii[k] });
        }
      }
    } catch (err) { return { error: 'spawn:' + String(err && err.message || err) }; }
    if (!e) { try { e = enemies.find(function (x) { return x && !x.dying && x.hp > 0; }) || null; } catch (eF) {} }
    if (!e) {
      /* 모델이 아직 로드되지 않았으면 해당 GLB 를 로드한 뒤 재시도 (검증 API 전용) */
      const mk = (ENEMY_DEFS[kind] && (ENEMY_DEFS[kind].model || kind)) || kind;
      const isReady = (RIGGED_KEYS.indexOf(mk) >= 0) ? !!RIG_TEMPLATES[mk] : !!(typeof templates !== 'undefined' && templates[mk]);
      if (!isReady && MODELS[mk] && typeof loadOne === 'function') {
        return loadOne(mk).then(function () { return v5642ProbeKill(opts); }).catch(function () { return { error: 'spawn_failed', kind: kind }; });
      }
      try { e = spawnEnemy(kind); } catch (err1) { return { error: 'spawn:' + String(err1 && err1.message || err1) }; }
    }
    if (!e) return { error: 'spawn_failed', kind: kind, leader: [u.x, u.z], map: state.map, modelReady: (RIGGED_KEYS.indexOf((ENEMY_DEFS[kind] || {}).model || kind) >= 0) ? !!RIG_TEMPLATES[(ENEMY_DEFS[kind] || {}).model || kind] : !!(typeof templates !== 'undefined' && templates[(ENEMY_DEFS[kind] || {}).model || kind]) };
    /* 분류·레벨 오버라이드 (enemyDef 는 공유 객체이므로 사본으로 교체) */
    e.enemyLvl = lv;
    if (cat !== 'normal') {
      const E0 = Object.assign({}, e.enemyDef);
      E0.boss = (cat === 'boss'); E0.midBoss = (cat === 'midBoss'); E0.elite = (cat === 'elite'); E0.roomBoss = false;
      e.enemyDef = E0;
    }
    const info = v5642MonsterInfo(e);
    const pools = v5642Pools();
    const before = {};
    TIERS.forEach(function (t) { before[t] = {}; pools[t].forEach(function (b) { before[t][b] = (typeof CS !== 'undefined' && CS.synth && CS.synth.bookCount) ? CS.synth.bookCount(b) : 0; }); });
    const origRnd = Math.random;
    let r = null;
    Math.random = function () { return forceRnd; };
    try {
      killEnemy(e, u);
      r = state.lastV5642Drop || null;
    } catch (err2) {
      return { error: 'kill:' + String(err2 && err2.message || err2) };
    } finally {
      Math.random = origRnd;
    }
    const gained = [];
    TIERS.forEach(function (t) { pools[t].forEach(function (b) { const now = (typeof CS !== 'undefined' && CS.synth && CS.synth.bookCount) ? CS.synth.bookCount(b) : 0; const d = now - before[t][b]; if (d > 0) gained.push({ tier: t, bookId: b, delta: d }); }); });
    return { kind: kind, lv: info.lv, cat: info.cat, forceRnd: forceRnd, rates: v5642RatesFor(info), expectedTiers: v5642RollFor(info.lv, info.cat, forceRnd), recorded: r, gained: gained, pass: JSON.stringify(gained.map(function (g) { return g.tier; }).sort()) === JSON.stringify(v5642RollFor(info.lv, info.cat, forceRnd).sort()) };
  }

  function v5642SkillsInfo() {
    const ids = ['reverse_slash', 'venom_fang', 'backstep_ambush', 'rapid_shot', 'fire_arrow', 'gale_arrow', 'arcane_bolt', 'frost_spike', 'arcane_burst', 'overhead_cleave', 'cross_scratch', 'fan_shot', 'arcane_pulse', 'spear_sweep', 'inferno'];
    const books = (typeof CS !== 'undefined' && CS.synth && CS.synth.books && CS.synth.books()) || [];
    return ids.map(function (id) {
      const sk = V5631_BY_ID[id];
      if (!sk) return { id: id, missing: true };
      const t = V5630_TEX['v5631_' + id];
      const img = t && t.image ? t.image : null;
      return {
        id: id, name: sk.name, tier: sk.tier, jobs: sk.jobs, jobText: sk.jobText, mp: sk.mp, cdSec: sk.cdSec, mult: sk.mult, radius: sk.radius, splash: sk.splash,
        stun: sk.stun || 0, kb: sk.kb || 0, sheet: sk.sheet, sheetSize: sk.sheetSize, icon: sk.icon, bookId: sk.bookId,
        inArt: !!V5630_ART['v5631_' + id], texLoaded: !!(img && img.width), texW: img ? img.width : 0, texH: img ? img.height : 0,
        bookInCatalog: books.some(function (b) { return b.id === sk.bookId; }),
        iconOk: null,
      };
    });
  }
  function v5642CheckIcons() {
    const arr = ['icon_reverse', 'icon_venom', 'icon_ambush', 'icon_rapid', 'icon_fire_arrow', 'icon_gale', 'icon_arcane_bolt', 'icon_frost_spike', 'icon_arcane_burst', 'icon_overhead_cleave', 'icon_cross_scratch', 'icon_fan_shot', 'icon_common_arcane_pulse', 'icon_common_spear_sweep', 'icon_inferno'];
    return Promise.all(arr.map(function (n) {
      return fetch('assets/icons/' + n + '.webp?v=5642').then(function (r) { return { icon: n, status: r.status, ok: r.ok, bytes: (r.headers.get('content-length') || null) }; }).catch(function (e) { return { icon: n, ok: false, error: String(e && e.message || e) }; });
    }));
  }
  /* 스킬 시전 + flip 로드 — v5641.castSkill 과 같은 경로를 쓰되 flip 텍스처 로드 여부를 함께 반환 */
  function v5642CastSkill(cid, id) {
    try {
      const c = compById(cid || 'karina');
      const u = partyUnits.find(function (x) { return x.comp === c; }) || karinaUnit;
      const e = enemies.find(function (x) { return x && !x.dying && x.hp > 0; }) || spawnEnemy('slime', { x: u.x + 1.1, z: u.z });
      if (!e) return { id: id, error: 'no_target' };
      const hs = { id: id };
      const dmg = Math.max(1, Math.round((c.skillPow || 10) * 1.0));
      const rec = v5631SharedCast(u, c, e, dmg, 0.5, hs);
      const t = V5630_TEX['v5631_' + id];
      const flip = rec && rec.flip || null;
      const texW = t && t.image ? t.image.width : 0;
      return { id: id, name: rec && rec.name || null, tier: rec && rec.tier || null, flip: flip, flipId: flip ? flip.id : null, sheet: flip ? flip.sheet : null, sizeWu: flip ? flip.sizeWu : null, texW: texW, texLoaded: texW > 0, ok: !!(rec && flip && texW > 0) };
    } catch (err) { return { id: id, error: String(err && err.message || err) }; }
  }
  function v5642SkillsFlipReady() {
    const out = {}; let all = true;
    const ids = ['reverse_slash', 'venom_fang', 'backstep_ambush', 'rapid_shot', 'fire_arrow', 'gale_arrow', 'arcane_bolt', 'frost_spike', 'arcane_burst', 'overhead_cleave', 'cross_scratch', 'fan_shot', 'arcane_pulse', 'spear_sweep', 'inferno'];
    ids.forEach(function (id) { const t = V5630_TEX['v5631_' + id]; const ok = !!(t && t.image && t.image.width); out[id] = { loaded: ok, w: ok ? t.image.width : 0, h: ok ? t.image.height : 0 }; if (!ok) all = false; });
    return { all: all, count: ids.length, loaded: ids.filter(function (id) { return out[id].loaded; }).length, detail: out };
  }


  /* 검증·보드용 — 화룡을 현재 필드에 임시 소환 (ENEMY_DEFS 임시 등록 후 소환 즉시 제거 · 실게임 배치 아님) */
  function v5642SpawnFireDragon(x, z) {
    try {
      if (!state.loaded[V5642.DRAGON_MODEL] || !RIG_TEMPLATES[V5642.DRAGON_MODEL]) return { error: 'not_loaded' };
      const u = karinaUnit; if (!u) return { error: 'no_leader' };
      const had = !!ENEMY_DEFS[V5642.DRAGON_MODEL];
      if (!had) ENEMY_DEFS[V5642.DRAGON_MODEL] = { name: '화룡', model: 'fire_dragon', race: 'dragon', lv: 60, levelRule: 'boss_level', hp: 52000, atk: 140, exp: 7000, lumen: 3600, speed: 0.50, cd: 2.5, aggro: 11.5, range: 1.30, scale: 1.0, boss: true, legend: true, passive: false, dot: '#ff7a2a', dotR: 12.0, tint: [1.0, 1.0, 1.0], emissive: 0x2a0c04, emInt: 0.12, normalScale: 1.55, metalness: 0.35, roughness: 0.45, rim: { top: 0xffd27a, bottom: 0x7a1a08, strength: 0.50, power: 2.1 }, aura: 0xff7a2a };
      let e = null;
      try { e = spawnEnemy(V5642.DRAGON_MODEL, { x: (x != null ? x : u.x + 2.4), z: (z != null ? z : u.z - 0.6) }); }
      finally { if (!had) { try { delete ENEMY_DEFS[V5642.DRAGON_MODEL]; } catch (eD) {} } }
      if (!e) return { error: 'spawn_failed' };
      const ms = unitBodyMats(e) || [];
      const em = ms.filter(function (m) { return m && m._jiuFireDragonEmissive && m._jiuFireDragonEmissive.active; }).length;
      state.v5642DragonSpawn = { at: Date.now(), id: e.id, lv: e.enemyLvl, hp: Math.round(e.hp), hpMax: Math.round(e.hpMax), mats: ms.length, emissive: em };
      return state.v5642DragonSpawn;
    } catch (err) { return { error: String(err && err.message || err) }; }
  }


  /* ───────────────────────── 5) 🗺 미니맵 · [지도] NPC 위치 마커 (v5.6.42 #84288) ─────────────────────────
     · TOWN_NPCS_V5610 등록 마을(① 태초 마을 미나·도현·이린·철수 / ③ 백은 마을 엘레나·비비안·아린·마르쿠스)의
       실제 좌표(uv)를 현재 맵 기준으로 자동 연동 — 미니맵 소형 점(6~8px · #050208 얇은 외곽) + [지도] 라벨 핀
     · 물약 상인 = 레드/핑크 · 스킬북 상인 = 스카이블루 · 주문서·무기·기타 = 골드/앰버
     · 미니맵 점 탭 → 이동 대신 NPC 이름·역할 툴팁 · [지도] 핀 클릭 → 같은 툴팁 + 이름 라벨 병기 */
  const V5642_NPC_ROLE = {
    potion:    { label: '물약 상인',    color: '#ff5a8a', glow: 'rgba(255,90,138,.9)',  cls: 'pot' },
    skillbook: { label: '스킬북 상인',  color: '#6fd0ff', glow: 'rgba(111,208,255,.9)', cls: 'skb' },
    scroll:    { label: '주문서 상인',  color: '#ffc24d', glow: 'rgba(255,194,77,.9)',  cls: 'etc' },
    weapon:    { label: '무기 상인',    color: '#ffc24d', glow: 'rgba(255,194,77,.9)',  cls: 'etc' },
  };
  function v5642NpcRole(role) { return V5642_NPC_ROLE[role] || { label: '상인 · NPC', color: '#ffc24d', glow: 'rgba(255,194,77,.9)', cls: 'etc' }; }
  function v5642NpcMarkers() {
    let t = null;
    try { t = (typeof townNpcList === 'function') ? townNpcList() : null; } catch (e) {}
    if (!t || !Array.isArray(t.npcs)) return [];
    return t.npcs.map(function (n) {
      const m = v5642NpcRole(n.role);
      return { id: n.id, name: n.name || '상인', role: n.role, roleLabel: m.label, color: m.color, glow: m.glow, cls: m.cls,
        tag: m.label.replace(' 상인', ''), nameplate: n.nameplate || n.name || '', title: n.title || '', shopName: n.shopName || '',
        map: state.map, townId: t.id, u: (n.uv && n.uv.u != null) ? n.uv.u : 0.5, v: (n.uv && n.uv.v != null) ? n.uv.v : 0.5 };
    });
  }
  function v5642InjectCss() {
    try {
      if (document.getElementById('v5642Css')) return;
      const st = document.createElement('style'); st.id = 'v5642Css';
      st.textContent = [
        /* NPC 툴팁 (미니맵·[지도] 공용) */
        '#v5642NpcTip{position:fixed;z-index:120;display:none;max-width:220px;padding:7px 10px 7px;border-radius:9px;border:1px solid rgba(242,206,110,.72);background:rgba(8,13,20,.96);box-shadow:0 8px 22px -8px rgba(0,0,0,.9);color:#f2ead8;font-family:Pretendard,sans-serif;pointer-events:none}',
        '#v5642NpcTip.on{display:block}',
        '#v5642NpcTip .nt-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;border:1px solid #050208;vertical-align:0}',
        '#v5642NpcTip b{font-size:12.5px;font-weight:900;color:#ffe9a8}',
        '#v5642NpcTip i{font-style:normal;font-size:10px;font-weight:800;color:#8ff5d6;margin-left:6px}',
        '#v5642NpcTip p{margin:3px 0 0;font-size:10.5px;line-height:1.35;color:#e8e2d2}',
        '#v5642NpcTip small{display:block;margin-top:2px;font-size:9px;color:#93a3ad}',
        /* [지도] 월드맵 모달 — 현재 맵 NPC 패널 */
        '#wmNpcPanel{flex:0 0 auto;margin:2px 0 4px;border:1px solid rgba(242,206,110,.42);border-radius:10px;background:rgba(8,13,20,.72);padding:5px 8px 6px;text-align:center}',
        '#wmNpcPanel .wm-npc-head{display:flex;align-items:center;gap:7px;flex-wrap:wrap;font-size:11px;color:#e8e2d2;margin-bottom:3px;text-align:left}',
        '#wmNpcPanel .wm-npc-k{font-weight:900;color:#f2ce6e;letter-spacing:.03em}',
        '#wmNpcPanel #wmNpcTitle{font-weight:800;color:#ffe9a8}',
        '#wmNpcPanel .wm-npc-legend{margin-left:auto;display:flex;align-items:center;gap:4px;font-size:9.5px;color:#a9b6bd;white-space:nowrap}',
        '#wmNpcPanel .wm-npc-legend i{display:inline-block;width:8px;height:8px;border-radius:50%;border:1px solid #050208;margin-left:5px}',
        '#wmNpcPanel .wm-npc-legend i.lg.pot{background:#ff5a8a}#wmNpcPanel .wm-npc-legend i.lg.skb{background:#6fd0ff}#wmNpcPanel .wm-npc-legend i.lg.etc{background:#ffc24d}',
        '#wmNpcMap{position:relative;display:inline-block;line-height:0;max-width:100%;border-radius:7px;overflow:hidden;background:#0a0f16;border:1px solid rgba(160,180,200,.22)}',
        '#wmNpcMap canvas{display:block;height:150px;width:auto;max-width:100%;opacity:.94}',
        '#wmNpcPins{position:absolute;inset:0}',
        '#wmNpcPins .wm-npc-pin{position:absolute;width:22px;height:22px;margin:-11px 0 0 -11px;padding:0;border:none;background:transparent;cursor:pointer;-webkit-tap-highlight-color:transparent}',
        '#wmNpcPins .wm-npc-pin .pin-dot{position:absolute;left:50%;top:50%;width:9px;height:9px;margin:-4.5px 0 0 -4.5px;border-radius:50%;border:1.4px solid #050208;box-shadow:0 0 7px 1px currentColor}',
        '#wmNpcPins .wm-npc-pin .pin-label{position:absolute;white-space:nowrap;font-size:10px;font-weight:900;line-height:1;padding:2px 5px;border-radius:4px;border:1px solid rgba(5,2,8,.92);background:rgba(7,11,17,.92);color:#f2ead8;box-shadow:0 2px 8px -4px #000;pointer-events:none}',
        '#wmNpcPins .wm-npc-pin .pin-label b{font-weight:900;color:#ffe9a8;margin-right:3px}',
        '#wmNpcPins .wm-npc-pin:active{transform:scale(.92)}',
        /* 원정 모달 상단 출격 바 (v5.6.42 #84320 · #84334) */
        '#sheetBody .exped-topbar{position:sticky;top:0;z-index:6;margin:0 0 7px;padding:7px 8px 6px;border:1px solid rgba(242,206,110,.6);border-radius:10px;background:linear-gradient(180deg,rgba(20,26,34,.98),rgba(10,15,22,.97));box-shadow:0 6px 16px -10px #000}',
        '#sheetBody .exped-topbar .etb-row1{display:flex;align-items:center;gap:5px;flex-wrap:wrap}',
        '#sheetBody .exped-topbar .etb-lab{font-size:11.5px;font-weight:900;color:#ffe9a8;letter-spacing:.02em;margin-right:2px}',
        '#sheetBody .exped-topbar .etb-lab b{color:#8ff5d6;font-weight:900}',
        '#sheetBody .exped-topbar .etb-go{margin-left:auto;min-height:32px;padding:0 11px;font-size:12px;font-weight:900;border-radius:8px;white-space:nowrap}',
        '#sheetBody .exped-topbar .etb-go.primary{background:linear-gradient(180deg,#2f8f6b,#175640);border-color:#7fffd0;color:#f2fff9;box-shadow:0 0 12px -4px #4fe0b0}',
        '#sheetBody .exped-topbar .etb-go.primary:active{transform:scale(.96)}',
        '#sheetBody .exped-topbar .etb-go[disabled]{opacity:.42;filter:grayscale(.4)}',
        '#sheetBody .exped-topbar .etb-row2{display:flex;align-items:center;gap:4px;flex-wrap:wrap;margin-top:5px;min-height:22px}',
        '#sheetBody .exped-topbar .etb-chip{display:inline-flex;align-items:center;gap:4px;padding:2px 6px 2px 7px;border-radius:11px;border:1px solid rgba(127,255,208,.62);background:rgba(18,52,42,.9);color:#eafff7;font:inherit;font-size:10px;font-weight:800;cursor:pointer}',
        '#sheetBody .exped-topbar .etb-chip i{font-style:normal;color:#8ff5d6;font-weight:900}',
        '#sheetBody .exped-topbar .etb-empty{font-size:10px;color:#9fb0a6}',
        '#sheetBody .exped-topbar .etb-row3{display:flex;align-items:center;gap:4px;margin-top:4px}',
        '#sheetBody .exped-topbar .etb-zlab{flex:0 0 auto;font-size:9.5px;font-weight:900;color:#f2ce6e;min-width:24px}',
        '#sheetBody .exped-topbar .etb-chips{display:flex;gap:3px;flex-wrap:wrap;min-width:0}',
        '#sheetBody .exped-topbar .etb-chips .chip{padding:1px 5px;font-size:9px;border-radius:5px}',
        '#sheetBody .exped-topbar .etb-row4{display:flex;align-items:center;gap:6px;margin-top:5px}',
        '#sheetBody .exped-topbar .etb-toggle{min-height:26px;padding:0 9px;border-radius:7px;border:1px solid rgba(242,206,110,.62);background:rgba(26,32,40,.95);color:#ffe9a8;font:inherit;font-size:10.5px;font-weight:900;cursor:pointer}',
        '#sheetBody .exped-topbar .etb-toggle:active{transform:scale(.96)}',
        '#sheetBody .exped-topbar .etb-hint{font-size:9.5px;color:#93a3ad}',
      ].join('\n');
      document.head.appendChild(st);
    } catch (e) {}
  }

  /* 미니맵 점 그리기 (mmDraw 뒤에 오버레이) */
  function v5642MmNpcOverlay() {
    if (!mmCanvas || !mmCtx) return;
    const W = mmCanvas.width || 440, H = mmCanvas.height || 124, ctx = mmCtx;
    const list = v5642NpcMarkers();
    const r0 = Math.max(3.4, Math.min(4.4, H / 60));   /* 지름 6.8~8.8px · 6~8px 점 규격 */
    state.v5642MmNpcs = list.map(function (m) {
      const px = clamp(m.u, 0, 1) * W, py = clamp(m.v, 0, 1) * H;
      ctx.save();
      ctx.shadowColor = m.glow; ctx.shadowBlur = 4.5;
      ctx.beginPath(); ctx.arc(px, py, r0, 0, Math.PI * 2);
      ctx.fillStyle = m.color; ctx.fill();
      ctx.shadowBlur = 0;
      ctx.lineWidth = 1.25; ctx.strokeStyle = '#050208'; ctx.stroke();
      ctx.beginPath(); ctx.arc(px - r0 * 0.28, py - r0 * 0.30, r0 * 0.34, 0, Math.PI * 2); ctx.fillStyle = 'rgba(255,255,255,.62)'; ctx.fill();
      ctx.restore();
      return { id: m.id, name: m.name, role: m.role, roleLabel: m.roleLabel, color: m.color, u: +m.u.toFixed(4), v: +m.v.toFixed(4), px: +px.toFixed(1), py: +py.toFixed(1), r: +r0.toFixed(2) };
    });
  }
  function v5642MmNpcAt(clientX, clientY) {
    if (!mmCanvas) return null;
    const r = mmCanvas.getBoundingClientRect(); if (!r.width || !r.height) return null;
    const W = mmCanvas.width || 440, H = mmCanvas.height || 124;
    const px = clamp((clientX - r.left) / r.width, 0, 1) * W, py = clamp((clientY - r.top) / r.height, 0, 1) * H;
    let best = null, bd = 15;
    v5642NpcMarkers().forEach(function (m) {
      const d = Math.hypot(m.u * W - px, m.v * H - py);
      if (d <= bd) { bd = d; best = m; }
    });
    return best;
  }
  let v5642NpcTipT = 0;
  function v5642HideNpcTip() { const el = document.getElementById('v5642NpcTip'); if (el) el.classList.remove('on'); state.v5642NpcTip = null; }
  function v5642ShowNpcTip(m, clientX, clientY) {
    if (!m) return;
    let el = document.getElementById('v5642NpcTip');
    if (!el) { el = document.createElement('div'); el.id = 'v5642NpcTip'; el.setAttribute('role', 'tooltip'); document.body.appendChild(el); }
    el.innerHTML = '<span class="nt-dot" style="background:' + m.color + '"></span><b>' + escHtml(m.name) + '</b><i>' + escHtml(m.roleLabel) + '</i>' +
      '<p>' + escHtml(m.title || m.shopName || '') + '</p><small>' + escHtml(m.nameplate || '') + (m.shopName ? (' · ' + escHtml(m.shopName)) : '') + '</small>';
    el.classList.add('on');
    const vw = window.innerWidth || 1280, vh = window.innerHeight || 720;
    const bw = el.offsetWidth || 200, bh = el.offsetHeight || 70;
    let x = (clientX != null ? clientX : vw / 2) + 12, y = (clientY != null ? clientY : vh / 2) + 12;
    if (x + bw > vw - 6) x = Math.max(6, (clientX != null ? clientX : vw / 2) - bw - 12);
    if (y + bh > vh - 6) y = Math.max(6, (clientY != null ? clientY : vh / 2) - bh - 12);
    el.style.left = Math.round(x) + 'px'; el.style.top = Math.round(y) + 'px';
    state.v5642NpcTip = { id: m.id, name: m.name, role: m.role, roleLabel: m.roleLabel, at: Date.now() };
    clearTimeout(v5642NpcTipT); v5642NpcTipT = setTimeout(v5642HideNpcTip, 3400);
  }
  const _v5642OrigMmDraw = mmDraw;
  mmDraw = function () { const r = _v5642OrigMmDraw.apply(this, arguments); try { v5642MmNpcOverlay(); } catch (e) {} return r; };
  const _v5642OrigMinimapTap = minimapTapAt;
  minimapTapAt = function (clientX, clientY) {
    try {
      const hit = v5642MmNpcAt(clientX, clientY);
      if (hit) { v5642ShowNpcTip(hit, clientX, clientY); return { npc: hit.id, name: hit.name }; }
      v5642HideNpcTip();
    } catch (e) {}
    return _v5642OrigMinimapTap.apply(this, arguments);
  };

  /* [지도] 월드맵 모달 — 현재 맵 NPC 패널 (이름 라벨 핀 + 툴팁) */
  function v5642DrawOverview(cv, mapKey) {
    const M = MAP_DEFS[mapKey] || MAP_DEFS.island, imgs = MM_IMGS[mapKey];
    if (!imgs) return false;
    try { ensureMmImages(mapKey); } catch (e) {}
    const ctx = cv.getContext('2d'); if (!ctx) return false;
    const W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);
    const tiles = imgs.tiles || [], n = Math.max(tiles.length, 1);
    let pending = 0;
    const draw = function () {
      ctx.clearRect(0, 0, W, H);
      if (isContMap(mapKey) || M.mmSrc || mapKey === 'catacomb' || tiles.length <= 1) {
        const im = tiles[0]; if (im && im.complete && im.naturalWidth) ctx.drawImage(im, 0, 0, W, H);
      } else {
        for (let i = 0; i < tiles.length; i++) { const im = tiles[i]; if (im && im.complete && im.naturalWidth) ctx.drawImage(im, i * W / n, 0, W / n + 1.5, H); }
      }
      ctx.fillStyle = 'rgba(4,8,10,.16)'; ctx.fillRect(0, 0, W, H);
    };
    for (let i = 0; i < tiles.length && i < 64; i++) {
      const im = tiles[i];
      if (im && !im.complete) { pending++; im.addEventListener('load', function () { draw(); }, { once: true }); }
    }
    draw();
    return true;
  }
  function v5642WmNpcPins(list, W, H, pinsEl) {
    if (!pinsEl) return;
    pinsEl.innerHTML = list.map(function (m) {
      return '<button class="wm-npc-pin" type="button" data-npc="' + escHtml(m.id) + '" aria-label="' + escHtml(m.name + ' · ' + m.roleLabel) + '" style="left:' + (clamp(m.u, 0, 1) * 100).toFixed(2) + '%;top:' + (clamp(m.v, 0, 1) * 100).toFixed(2) + '%;color:' + m.color + '">' +
        '<i class="pin-dot" style="background:' + m.color + '"></i>' +
        '<span class="pin-label"><b>' + escHtml(m.name) + '</b></span></button>';
    }).join('');
    const els = Array.prototype.slice.call(pinsEl.querySelectorAll('.wm-npc-pin'));
    const placed = [];
    els.forEach(function (p, i) {
      const m = list[i]; const dotX = clamp(m.u, 0, 1) * W, dotY = clamp(m.v, 0, 1) * H;
      const lab = p.querySelector('.pin-label');
      const lw = (lab && lab.offsetWidth) || 64, lh = (lab && lab.offsetHeight) || 16;
      const cands = [
        [dotX - lw / 2, dotY - lh - 10], [dotX - lw / 2, dotY + 10],
        [dotX + 11, dotY - lh / 2], [dotX - lw - 11, dotY - lh / 2],
        [dotX - lw / 2 + Math.round(lw * 0.85), dotY - lh - 10], [dotX - lw / 2 - Math.round(lw * 0.85), dotY - lh - 10],
        [dotX - lw / 2 + Math.round(lw * 0.85), dotY + 10], [dotX - lw / 2 - Math.round(lw * 0.85), dotY + 10],
        [dotX - lw / 2, dotY - lh * 2 - 16], [dotX - lw / 2, dotY + lh + 16],
        [dotX - lw / 2 + Math.round(lw * 1.1), dotY + lh + 16], [dotX - lw / 2 - Math.round(lw * 1.1), dotY - lh * 2 - 16],
      ];
      let pick = null;
      for (let k = 0; k < cands.length; k++) {
        const x0 = Math.max(2, Math.min(W - lw - 2, cands[k][0])), y0 = Math.max(2, Math.min(H - lh - 2, cands[k][1]));
        const rc = { x0: x0, y0: y0, x1: x0 + lw, y1: y0 + lh };
        let hit = false;
        for (let q = 0; q < placed.length; q++) { const o = placed[q]; if (rc.x0 < o.x1 && rc.x1 > o.x0 && rc.y0 < o.y1 && rc.y1 > o.y0) { hit = true; break; } }
        if (!hit) { pick = rc; break; }
      }
      if (!pick) { const x0 = Math.max(2, Math.min(W - lw - 2, dotX - lw / 2)), y0 = Math.max(2, Math.min(H - lh - 2, dotY + 10)); pick = { x0: x0, y0: y0, x1: x0 + lw, y1: y0 + lh }; }
      placed.push(pick);
      if (lab) { lab.style.left = Math.round(pick.x0 - dotX) + 'px'; lab.style.top = Math.round(pick.y0 - dotY) + 'px'; }
    });
  }
  function v5642WmNpcRender() {
    v5642InjectCss();
    let panel = document.getElementById('wmNpcPanel');
    if (!panel) {
      panel = document.createElement('div'); panel.id = 'wmNpcPanel'; panel.className = 'wm-npc-panel';
      panel.innerHTML = '<div class="wm-npc-head"><span class="wm-npc-k">현재 맵 NPC</span><b id="wmNpcTitle"></b>' +
        '<span class="wm-npc-legend"><i class="lg pot"></i>물약<i class="lg skb"></i>스킬북<i class="lg etc"></i>주문서·대장·기타</span></div>' +
        '<div class="wm-npc-map" id="wmNpcMap"><canvas id="wmNpcCanvas" width="600" height="200"></canvas><div class="wm-npc-pins" id="wmNpcPins"></div></div>';
      const box = document.querySelector('#worldMapModal .wm-box'), stage = document.getElementById('wmStage');
      if (box && stage && stage.parentNode === box) box.insertBefore(panel, stage.nextSibling); else if (box) box.appendChild(panel);
    }
    const list = v5642NpcMarkers();
    const mapKey = state.map, nm = (MAP_DEFS[mapKey] || {}).name || mapKey;
    const title = document.getElementById('wmNpcTitle');
    if (title) title.textContent = nm + ' · ' + list.length + '명' + (list.length ? '' : ' — 이 맵에는 NPC가 없습니다');
    panel.style.display = list.length ? '' : 'none';
    state.v5642WmNpc = { open: !!state.wmOpen, map: mapKey, count: list.length, shown: !!list.length };
    if (!list.length) return;
    const cv = document.getElementById('wmNpcCanvas'), mapEl = document.getElementById('wmNpcMap'), pinsEl = document.getElementById('wmNpcPins');
    const D = MAP_DIMS[mapKey] || MAP_DIMS.island;
    const layout = function () {
      const h = 150, w = Math.max(220, Math.round(h * D.W / D.H));
      cv.width = w; cv.height = h; cv.style.height = h + 'px'; cv.style.width = 'auto';
      v5642DrawOverview(cv, mapKey);
      v5642WmNpcPins(list, w, h, pinsEl);
      state.v5642WmNpc.size = [w, h];
      state.v5642WmNpc.pins = Array.prototype.slice.call(pinsEl.querySelectorAll('.wm-npc-pin')).map(function (p, i) {
        const r = p.getBoundingClientRect(), lr = p.querySelector('.pin-label').getBoundingClientRect();
        return { id: list[i].id, name: list[i].name, role: list[i].role, x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2), label: p.querySelector('.pin-label').textContent, lw: Math.round(lr.width), lh: Math.round(lr.height) };
      });
    };
    layout();
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(layout);
  }
  const _v5642OrigOpenWorldMap = openWorldMap;
  openWorldMap = function () { const r = _v5642OrigOpenWorldMap.apply(this, arguments); try { if (r) v5642WmNpcRender(); } catch (e) {} return r; };
  /* 월드맵 핀 클릭 → 같은 NPC 툴팁 */
  document.addEventListener('click', function (e) {
    try {
      const p = e.target && e.target.closest ? e.target.closest('#wmNpcPins .wm-npc-pin') : null; if (!p) return;
      const id = p.getAttribute('data-npc');
      const m = v5642NpcMarkers().find(function (x) { return x.id === id; });
      if (m) v5642ShowNpcTip(m, e.clientX, e.clientY);
    } catch (e1) {}
  }, true);
  try { v5642InjectCss(); } catch (eCss) {}
  function v5642NpcInfo() {
    const list = v5642NpcMarkers();
    return { map: state.map, townId: (townNpcList() || {}).id || null, count: list.length,
      markers: list.map(function (m) { return { id: m.id, name: m.name, role: m.role, roleLabel: m.roleLabel, color: m.color, u: +m.u.toFixed(4), v: +m.v.toFixed(4), title: m.title }; }),
      minimap: state.v5642MmNpcs || [], tip: state.v5642NpcTip || null, wm: state.v5642WmNpc || null };
  }

  /* 검증·보드용 — 리더 주변(안전구역 밖부터) 소형 몬스터 1마리 소환 */
  function v5642ProbeSpawn(kind) {
    try {
      const u = karinaUnit; if (!u) return null;
      const radii = [1.1, 1.6, 2.2, 3, 4, 6, 8, 10];
      for (let k = 0; k < radii.length; k++) {
        for (let a = 0; a < 8; a++) {
          const ang = a * Math.PI / 4;
          const e = spawnEnemy(kind || 'slime', { x: u.x + Math.cos(ang) * radii[k], z: u.z + Math.sin(ang) * radii[k] });
          if (e) return { id: e.id, x: +e.x.toFixed(2), z: +e.z.toFixed(2) };
        }
      }
    } catch (err) {}
    return null;
  }

  /* 검증·감사용 — 구역별 «걸을 수 있는 평지(walk=255 · shade=0 · 충돌 0)» nav 셀 수·캠프 유효성 실측 */
  function v5642FlatOk(x, z) {
    try {
      if (ISLAND_MASK_ROWS && maskMapKey === state.map && islandMaskValueAt(x, z) !== 1) return false;
      if (ISLAND_MASK_ROWS && islandMaskBlocked(x, z, 0.16)) return false;
      if (safeZoneAtWorld(x, z)) return false;
      if (collidesAt(x, z, 0.20)) return false;
      if (typeof islandShadeAt === 'function' && islandShadeAt(x, z) > 0.02) return false;
      if (portalPos && Math.hypot(x - portalPos.x, z - portalPos.z) < 1.8) return false;
      return true;
    } catch (e) { return false; }
  }
  function v5642ZoneAudit(mapKey) {
    mapKey = mapKey || state.map;
    const Z = (CONT.maps[mapKey] || {}).zones || [];
    const out = {};
    Z.forEach(function (z) { out[z.id] = { id: z.id, name: z.name, walkCells: 0, flatCells: 0, bbox: [1e9, 1e9, -1e9, -1e9], canon: [], plan: null }; });
    try {
      for (let j = 0; j < NAV_H; j++) for (let i = 0; i < NAV_W; i++) {
        const w = navWorldOf(i, j);
        const u = worldToBgU(w.x), v = bgVFromZ(w.z); if (v == null) continue;
        const zd = contZoneAtUV(mapKey, u, v); if (!zd || !out[zd.id]) continue;
        const o = out[zd.id]; o.walkCells++;
        if (v5642FlatOk(w.x, w.z)) { o.flatCells++; const b = o.bbox; if (w.x < b[0]) b[0] = w.x; if (w.z < b[1]) b[1] = w.z; if (w.x > b[2]) b[2] = w.x; if (w.z > b[3]) b[3] = w.z; }
      }
    } catch (e) {}
    Z.forEach(function (z) {
      const o = out[z.id]; if (!o) return;
      o.bbox = o.bbox[0] > 1e8 ? null : o.bbox.map(function (n) { return +n.toFixed(1); });
      o.canon = (z.camps || []).map(function (c) {
        const x = worldXFromBgU(c.u), zz = zFromBgV(c.v);
        const zid = (contZoneAtUV(mapKey, worldToBgU(x), bgVFromZ(zz)) || {}).id || null;
        return { u: c.u, v: c.v, size: c.size, x: +x.toFixed(2), z: +zz.toFixed(2), zone: zid, walk: islandMaskValueAt(x, zz), shade: +islandShadeAt(x, zz).toFixed(3), flat: v5642FlatOk(x, zz) };
      });
      try {
        const p = v5630ContZonePlan(z, z);
        o.plan = { camps: p.camps.map(function (c) { return { x: c.x, z: c.z, size: c.size, flat: v5642FlatOk(c.x, c.z), walk: islandMaskValueAt(c.x, c.z), shade: +islandShadeAt(c.x, c.z).toFixed(3), zone: (contZoneAtUV(mapKey, worldToBgU(c.x), bgVFromZ(c.z)) || {}).id || null }; }),
          slots: p.slots.map(function (s) { return { x: s.x, z: s.z, flat: v5642FlatOk(s.x, s.z), walk: islandMaskValueAt(s.x, s.z), shade: +islandShadeAt(s.x, s.z).toFixed(3) }; }),
          total: p.total, cands: p.cands != null ? p.cands : null, fallback: !!p.fallback };
      } catch (e) { o.plan = { error: String(e && e.message) }; }
    });
    return out;
  }

  /* 검증용 — 전 슬롯 즉시 리스폰 예약 + 스태거 초기화 */
  function v5642ForceSpawnAll(zoneOnly) {
    let n = 0;
    try {
      const st = state.v5635Stagger || (state.v5635Stagger = { camp: {} });
      const zid = zoneOnly || null;
      for (let i = 0; i < spawner.slots.length; i++) {
        const sl = spawner.slots[i]; if (!sl) continue;
        if (zid && sl.zone !== zid) continue;
        sl.respawnT = 0.02 + (i % 12) * 0.04; sl.waitN = -999;
        const ck = (spawner.zoneId || state.map) + ':' + sl.camp;
        st.camp[ck] = { nextAt: 0, batchLeft: 0, lastAt: 0, _pending: 0 };
        n++;
      }
    } catch (e) {}
    return n;
  }


  /* ═════════════════════ 6) P0 #84521 · #84538 — 싸우면서 가기 도착 보장 + 캠프 평지 스폰 (v5.6.42) ═════════════════════
     · #84521: 여정 '싸우면서 가기'가 구역 경계(마을 안전구역 모서리)에서 끝나 몹 0 · AUTO 정지 → 도착 목표를
       «구역 안 캠프 슬롯 2.6wu 앞(안전구역 밖)»으로 바꾸고, 도착 시 AUTO ON 복귀 + 주변 슬롯 즉시 리스폰 보장 + 주기적 재보장
     · #84538: 대륙/섬 캠프를 walk=255 · shade=0 · 충돌 0 평지 nav 셀에서만 최원점 샘플링(구역별 최소 5~8슬롯 보장)
       + 리스폰·스폰 좌표 평지 검증 클램핑 (물/절벽/바위 위 X-ray 스폰 0) */
  function v5642ArrivalPointForZone(gid, refX, refZ) {
    try {
      if (!gid) return null;
      let best = null, bd = 1e18;
      for (let i = 0; i < spawner.slots.length; i++) {
        const sl = spawner.slots[i]; if (!sl) continue;
        if (!(sl.zone === gid || sl.zone === gid)) continue;
        if (safeZoneAtWorld(sl.x, sl.z)) continue;
        const d = (refX != null) ? Math.hypot(sl.x - refX, sl.z - refZ) : 0;
        if (d < bd) { bd = d; best = sl; }
      }
      if (!best) return null;
      const idx = spawner.slots.indexOf(best);
      const u0 = karinaUnit;
      let dx = (refX != null ? refX : (u0 ? u0.x : best.x + 1)) - best.x, dz = (refZ != null ? refZ : (u0 ? u0.z : best.z + 1)) - best.z;
      let dl = Math.hypot(dx, dz);
      if (!(dl > 0.01)) { dx = 0; dz = 1; dl = 1; }
      dx /= dl; dz /= dl;
      const tries = [2.6, 2.3, 2.9, 3.3, 3.8, 4.4];
      for (let k = 0; k < tries.length; k++) {
        const px = best.x + dx * tries[k], pz = best.z + dz * tries[k];
        if (!v5642FlatOk(px, pz)) continue;
        if (contZoneAtUV(state.map, worldToBgU(px), bgVFromZ(pz)) !== null) { const zq = contZoneAtUV(state.map, worldToBgU(px), bgVFromZ(pz)); if (!zq || zq.id !== gid) continue; }
        return { x: +px.toFixed(3), z: +pz.toFixed(3), slotIdx: idx, slotX: best.x, slotZ: best.z };
      }
      return { x: best.x, z: best.z, slotIdx: idx, slotX: best.x, slotZ: best.z };
    } catch (e) { return null; }
  }
  function v5642ForceRespawnNear(zoneId, maxN) {
    try {
      const u = karinaUnit; if (!u) return 0;
      const st = state.v5635Stagger || (state.v5635Stagger = { camp: {} });
      const cands = [];
      for (let i = 0; i < spawner.slots.length; i++) {
        const sl = spawner.slots[i]; if (!sl) continue;
        if (zoneId && sl.zone && sl.zone !== zoneId) continue;
        const d = Math.hypot(sl.x - u.x, sl.z - u.z);
        if (d < 2.05) continue;
        cands.push({ sl: sl, d: d, i: i });
      }
      cands.sort(function (a, b) { return a.d - b.d; });
      const n = Math.min(maxN || 4, cands.length); let forced = 0;
      for (let k = 0; k < n; k++) {
        const sl = cands[k].sl;
        if (sl.aliveEnemy && !sl.aliveEnemy.dying && sl.aliveEnemy.hp > 0) continue;
        sl.respawnT = 0.05 + k * 0.22; sl.waitN = -999;
        const ck = (spawner.zoneId || state.map) + ':' + sl.camp;
        st.camp[ck] = { nextAt: 0, batchLeft: 0, lastAt: 0, _pending: 0 };
        forced++;
      }
      return forced;
    } catch (e) { return 0; }
  }
  function v5642ArrivalAssure(zoneId) {
    try {
      const u = karinaUnit; if (!u) return null;
      let nearN = 0, nearD = 1e9;
      for (let i = 0; i < enemies.length; i++) {
        const e = enemies[i]; if (!e || e.dying || !(e.hp > 0)) continue;
        if (e.enemyDef && e.enemyDef.boss) continue;
        const d = Math.hypot(e.x - u.x, e.z - u.z);
        if (d < 10) nearN++;
        if (d < nearD) nearD = d;
      }
      let forced = 0;
      if (nearN === 0) forced = v5642ForceRespawnNear(zoneId || null, 4);
      state.lastV5642ArriveAssure = { at: Date.now(), zoneId: zoneId || null, nearN: nearN, nearD: +nearD.toFixed(2), forced: forced };
      return state.lastV5642ArriveAssure;
    } catch (e) { return null; }
  }
  function v5642OnArrived(snap) {
    try {
      state.manualDest = null; state.manualT = 0;
      if (save && !save.auto) {
        save.auto = true;
        try { saveNow(); updateHud(); if (typeof CMD !== 'undefined' && CMD && CMD.syncHostAuto) CMD.syncHostAuto(true); } catch (e1) {}
        try { toast('자동 사냥 재개 — AUTO ON', 'teal'); } catch (e2) {}
      }
      v5642ArrivalAssure((snap && snap.zoneId) || null);
      try { state.lastV5642Arrived = { at: Date.now(), zoneId: snap && snap.zoneId || null, mode: snap && snap.mode || null, x: karinaUnit ? +karinaUnit.x.toFixed(2) : null, z: karinaUnit ? +karinaUnit.z.toFixed(2) : null, safe: karinaUnit ? !!safeZoneAtWorld(karinaUnit.x, karinaUnit.z) : null }; } catch (e3) {}
    } catch (e) {}
  }
  let v5642HuntAcc = 0;
  function v5642HuntTick(dt) {
    try {
      if (!save || !save.auto || !karinaUnit || !karinaUnit.alive) return;
      if (state.v5625Travel && state.v5625Travel.active) return;
      if (state.autoReturnActive) return;
      if (!state.playing || state.view !== 'battle') return;
      v5642HuntAcc += (Number(dt) || 0);
      if (v5642HuntAcc < 0.7) return;
      v5642HuntAcc = 0;
      const u = karinaUnit;
      let anyZone = 0, anyAll = 0;
      let zid = null; try { zid = (contZoneAtUV(state.map, worldToBgU(u.x), bgVFromZ(u.z)) || {}).id || null; } catch (e0) {}
      let zoneSlots = 0;
      for (let i = 0; i < spawner.slots.length; i++) { const sl = spawner.slots[i]; if (sl && (!zid || !sl.zone || sl.zone === zid)) zoneSlots++; }
      for (let i = 0; i < enemies.length; i++) {
        const e = enemies[i]; if (!e || e.dying || !(e.hp > 0)) continue;
        if (e.enemyDef && e.enemyDef.boss) continue;
        anyAll++;
        let ez = null; try { ez = (contZoneAtUV(state.map, worldToBgU(e.x), bgVFromZ(e.z)) || {}).id || null; } catch (e1) {}
        if (!zid || ez === zid) anyZone++;
      }
      if (anyZone === 0) {
        const forced = v5642ForceRespawnNear(zid, 4);
        state.lastV5642ForceRespawn = { at: Date.now(), zoneId: zid, anyZone: anyZone, anyAll: anyAll, zoneSlots: zoneSlots, forced: forced };
      }
    } catch (e) {}
  }

  /* 캠프 후보 — 구역별 «걸을 수 있는 평지(walk=255 · shade≤0.02 · 충돌 0 · 안전구역/포탈/덱 제외)» nav 셀 전체 */
  let _v5642CandCache = { sig: null, map: null, byZone: null };
  function v5642FlatCands() {
    const _bg0 = state.island && state.island.bg ? (state.island.bg.kz + '|' + state.island.bg.anchorV + '|' + state.island.bg.bgH + '|' + state.island.bg.kx) : '';
    const sig = state.map + '|' + NAV_W + 'x' + NAV_H + '|' + NAV_DS + '|' + (ISLAND_MASK_ROWS ? ISLAND_MASK_ROWS.length : 0) + '|' + maskMapKey + '|' + _bg0 + '|' + (typeof innerWidth !== 'undefined' ? innerWidth : 0);
    if (_v5642CandCache.sig === sig && _v5642CandCache.map === state.map) return _v5642CandCache.byZone;
    const byZone = {};
    try {
      if (NAV_READY && isContMap(state.map)) {
        const isl = state.island, mapKey = state.map;
        for (let j = 0; j < NAV_H; j++) for (let i = 0; i < NAV_W; i++) {
          const w = navWorldOf(i, j);
          if (w.x < isl.xMin + 0.2 || w.x > isl.xMax - 0.2) continue;
          if (w.z < WORLD_Z_MIN + 0.5 || w.z > WORLD_Z_MAX - 0.5) continue;
          const cu = worldToBgU(w.x), cv = bgVFromZ(w.z); if (cv == null) continue;
          const zd = contZoneAtUV(mapKey, cu, cv); if (!zd) continue;
          if (!v5642FlatOk(w.x, w.z)) continue;
          const cp = clampPosAt(w.x, w.z);
          if (Math.hypot(cp.x - w.x, cp.z - w.z) > 0.36) continue;
          if (islandInDeckPoly(worldToBgU(cp.x), bgVFromZ(cp.z) || 0)) continue;
          (byZone[zd.id] || (byZone[zd.id] = [])).push({ x: w.x, z: w.z });
        }
      }
    } catch (e) {}
    _v5642CandCache = { sig: sig, map: state.map, byZone: byZone };
    return byZone;
  }
  function v5642SnapFlat(x, z, clear) {
    try {
      if (v5642FlatOk(x, z)) return { x: x, z: z, off: 0 };
      const sp = v5630OpenSpotNear(x, z, clear != null ? clear : 0.18, 16, 0.02);
      if (sp && sp.ok && v5642FlatOk(sp.x, sp.z)) return { x: sp.x, z: sp.z, off: sp.off };
    } catch (e) {}
    return null;
  }
  function v5642ZonePlan(zone, zd) {
    const baseSizes = ((zd && zd.camps) || []).map(function (c) { return c.size || 1; });
    const total0 = baseSizes.reduce(function (a, b) { return a + b; }, 0);
    if (!total0) return null;
    if (!NAV_READY && islandMaskState !== 'error') return { camps: [], slots: [], total: 0 };
    const byZone = v5642FlatCands();
    /* 캐시된 후보라도 플랜 시점의 평지·shade 0 을 다시 검증 (마스크·bg 매핑 변화 대비) */
    const cands = (byZone[zone.id] || []).filter(function (c) { return v5642FlatOk(c.x, c.z); });
    if (!cands.length) return null;
    const flatCount = cands.length;
    /* 구역 면적에 맞춘 최소 슬롯 수 보장 (작은 구역도 몰림 없이 5~8마리) */
    const minSlots = flatCount < 120 ? 5 : (flatCount < 400 ? 7 : 8);
    let sizes = baseSizes.slice();
    let sum = total0, pi = 0;
    const pat = [2, 1, 2, 1, 1];
    while (sum < minSlots && sizes.length < 12) { const a = pat[pi++ % pat.length]; sizes.push(a); sum += a; }
    const maxCamps = Math.max(1, Math.min(sizes.length, Math.floor(flatCount / 12)));
    if (sizes.length > maxCamps) sizes = sizes.slice(0, Math.max(1, maxCamps));
    const WZ = 1.8;
    let cx = 0, cz = 0; for (let i = 0; i < cands.length; i++) { cx += cands[i].x; cz += cands[i].z; } cx /= cands.length; cz /= cands.length;
    let first = cands[0], fd = 1e18;
    for (let i = 0; i < cands.length; i++) {
      const c = cands[i], d = (c.x - cx) * (c.x - cx) + (c.z - cz) * (c.z - cz) * WZ * WZ;
      if (d < fd) { fd = d; first = c; }
    }
    const _f0 = v5642SnapFlat(first.x, first.z, 0.18) || first;
    const _fx0 = +_f0.x.toFixed(3), _fz0 = +_f0.z.toFixed(3);
    const camps = [{ x: v5642FlatOk(_fx0, _fz0) ? _fx0 : _f0.x, z: v5642FlatOk(_fx0, _fz0) ? _fz0 : _f0.z, size: sizes[0] }];
    const pick = function (minGap) {
      while (camps.length < sizes.length) {
        let best = null, bd = -1;
        for (let i = 0; i < cands.length; i++) {
          const c = cands[i]; let mn = 1e18;
          for (let k = 0; k < camps.length; k++) { const q = camps[k], d = (c.x - q.x) * (c.x - q.x) + (c.z - q.z) * (c.z - q.z) * WZ * WZ; if (d < mn) mn = d; }
          if (mn > bd) { bd = mn; best = c; }
        }
        if (!best) break;
        const gap = Math.sqrt(bd) / WZ;
        if (gap < minGap) break;
        const _fx = v5642SnapFlat(best.x, best.z, 0.18) || best;
        const _fxr = +_fx.x.toFixed(3), _fzr = +_fx.z.toFixed(3);
        camps.push({ x: v5642FlatOk(_fxr, _fzr) ? _fxr : _fx.x, z: v5642FlatOk(_fxr, _fzr) ? _fzr : _fx.z, size: sizes[camps.length] || 1 });
      }
    };
    const gaps = [1.15, 0.85, 0.6, 0.42, 0.3, 0.2];
    for (let gi = 0; gi < gaps.length; gi++) { if (camps.length >= sizes.length) break; pick(gaps[gi]); }
    if (!camps.length) return null;
    const rnd = _srand((hashStr(zone.id + '|v5642camp') >>> 0) || 12345);
    const slots = [];
    camps.forEach(function (c, ci) {
      for (let k = 0; k < c.size; k++) {
        let px = c.x, pz = c.z;
        if (!v5642FlatOk(px, pz)) { const _sg = v5642SnapFlat(px, pz, 0.16); if (_sg) { px = _sg.x; pz = _sg.z; } }
        if (k > 0) {
          let ok = false;
          for (let t = 0; t < 14 && !ok; t++) {
            const a = rnd() * Math.PI * 2, r = 0.16 + rnd() * 0.30;
            const qx = c.x + Math.cos(a) * r, qz = c.z + Math.sin(a) * r * 0.72;
            if (!v5642FlatOk(qx, qz)) continue;
            const zq = contZoneAtUV(state.map, worldToBgU(qx), bgVFromZ(qz));
            if (!zq || zq.id !== zone.id) continue;
            px = qx; pz = qz; ok = true;
          }
        }
        const _sx = +px.toFixed(3), _sz = +pz.toFixed(3);
        slots.push({ camp: ci, x: v5642FlatOk(_sx, _sz) ? _sx : px, z: v5642FlatOk(_sx, _sz) ? _sz : pz });
      }
    });
    const totalOut = camps.reduce(function (a, c) { return a + (c.size || 0); }, 0);
    return { camps: camps, slots: slots, total: totalOut, cands: flatCount, fallback: false };
  }
  const _v5642OrigContPlan = v5630ContZonePlan;
  v5630ContZonePlan = function (zone, zd) {
    try {
      const p = v5642ZonePlan(zone, zd);
      if (p && p.camps && p.camps.length) {
        try { state.lastV5642Plan = { zone: zone.id, camps: p.camps.length, slots: p.slots.length, total: p.total, cands: p.cands }; } catch (e0) {}
        return p;
      }
    } catch (e) {}
    return _v5642OrigContPlan.apply(this, arguments);
  };
  const _v5642OrigRespawnPoint = v5630RespawnPoint;
  v5630RespawnPoint = function (sl) {
    const r = _v5642OrigRespawnPoint.apply(this, arguments);
    try {
      if (r && !r.fallback && v5642FlatOk(r.x, r.z)) return r;
      const u = karinaUnit;
      for (let k = 0; k < 28; k++) {
        const a = Math.random() * Math.PI * 2, rr = 0.4 + Math.random() * 2.4;
        const x = sl.x + Math.cos(a) * rr, z = sl.z + Math.sin(a) * rr * 0.8;
        if (u && Math.hypot(x - u.x, z - u.z) < 2.05) continue;
        if (!v5642FlatOk(x, z)) continue;
        if (sl.zone) { const zq = contZoneAtUV(state.map, worldToBgU(x), bgVFromZ(z)); if (!zq || zq.id !== sl.zone) continue; }
        return { x: +x.toFixed(3), z: +z.toFixed(3), r: +Math.hypot(x - sl.x, z - sl.z).toFixed(3), zoneOk: true, flat: true };
      }
      return { x: sl.x, z: sl.z, r: 0, zoneOk: true, flat: true, fallbackSlot: true };
    } catch (e) { return r || { x: sl.x, z: sl.z, r: 0 }; }
  };
  const _v5642OrigSpawnEnemy = spawnEnemy;
  spawnEnemy = function (kind, opts) {
    try {
      if (opts && typeof opts.x === 'number' && typeof opts.z === 'number' && isContMap(state.map) && ISLAND_MASK_ROWS && maskMapKey === state.map && NAV_READY) {
        const def = (typeof ENEMY_DEFS !== 'undefined') ? ENEMY_DEFS[kind] : null;
        const isBoss = !!(def && (def.boss || def.elite || def.role === 'region_boss' || def.role === 'mid_boss' || def.role === 'mini_boss' || def.enhanced));
        if (!isBoss && !(opts.slotIdx != null && opts.slotIdx >= 0) && !v5642FlatOk(opts.x, opts.z)) {
          const sp = v5630OpenSpotNear(opts.x, opts.z, 0.18, 16, 0.02);
          if (sp && sp.ok && v5642FlatOk(sp.x, sp.z)) {
            state.v5642SpawnClamp = (state.v5642SpawnClamp || 0) + 1;
            state.lastV5642SpawnClamp = { kind: kind, from: [+opts.x.toFixed(2), +opts.z.toFixed(2)], to: [+sp.x.toFixed(2), +sp.z.toFixed(2)], off: +sp.off.toFixed(2) };
            opts = Object.assign({}, opts, { x: sp.x, z: sp.z });
          }
        }
      }
    } catch (e) {}
    return _v5642OrigSpawnEnemy.call(this, kind, opts);
  };
  const _v5642OrigZoneTarget = v5625ZoneTarget;
  v5625ZoneTarget = function (zoneId) {
    const t = _v5642OrigZoneTarget.apply(this, arguments);
    try {
      if (t && t.kind === 'zone' && t.gid) {
        const arr = v5642ArrivalPointForZone(t.gid, t.x, t.z);
        if (arr) { t.origX = t.x; t.origZ = t.z; t.x = arr.x; t.z = arr.z; t.slotIdx = arr.slotIdx; t.campArrival = true; }
      }
    } catch (e) {}
    return t;
  };
  const _v5642OrigTravelFinish = v5625TravelFinish;
  v5625TravelFinish = function (ok, reason) {
    let snap = null;
    try { const T = state.v5625Travel; if (T) snap = { mode: T.mode, zoneId: T.zoneId, kind: T.kind }; } catch (e0) {}
    const r = _v5642OrigTravelFinish.apply(this, arguments);
    try { if (ok && snap && (snap.mode === 'fight' || snap.mode === 'rush')) v5642OnArrived(snap); } catch (e) {}
    return r;
  };
  const _v5642OrigAutoAiStep = v5640AutoAiStep;
  v5640AutoAiStep = function (dt, t) {
    const r = _v5642OrigAutoAiStep.apply(this, arguments);
    try { v5642HuntTick(dt); } catch (e) {}
    return r;
  };

  function v5642AttachApi() {
    const A = window.__JIU3D__; if (!A) return;
    A.v5642 = {
      version: V5642.VER,
      dropTable: function () { return v5642DropTableInfo(); },
      dropRates: function (lv, cat) { return v5642RatesFor({ lv: lv, cat: cat || 'normal' }); },
      simulate: function (n, lv, cat, rnd) { return v5642Simulate(n, lv, cat, rnd); },
      rollFor: function (lv, cat, u) { return v5642RollFor(lv, cat, u); },
      probeKill: function (opts) { return v5642ProbeKill(opts); },
      lastDrop: function () { return state.lastV5642Drop || null; },
      fireDragon: function () { return v5642FireDragonInfo(); },
      loadFireDragon: function () { return v5642LoadFireDragon(); },
      spawnFireDragon: function (x, z) { return v5642SpawnFireDragon(x, z); },
      npcs: function () { return v5642NpcInfo(); },
      prog: function () { return { kills: (save && save.kills) || 0, auto: !!(save && save.auto), lumen: save ? save.lumen : 0, pots: (save && save.pots) ? Object.assign({}, save.pots) : null, lv: (compById('karina') || {}).lv || 1, autoReturnActive: !!state.autoReturnActive }; },
      arrival: function () { return { last: state.lastV5642Arrived || null, assure: state.lastV5642ArriveAssure || null, force: state.lastV5642ForceRespawn || null, clamp: state.lastV5642SpawnClamp || null, clampN: state.v5642SpawnClamp || 0, plan: state.lastV5642Plan || null }; },
      zoneTarget: function (zoneId) { return v5625ZoneTarget(zoneId); },
      travelTo: function (zoneId, mode) { return v5625TravelToZone(zoneId, mode || 'fight', null); },
      slots: function (zoneId) { return (spawner.slots || []).filter(function (s) { return s && (!zoneId || s.zone === zoneId); }).map(function (s) { return { x: s.x, z: s.z, zone: s.zone || null, camp: s.camp, alive: !!(s.aliveEnemy && !s.aliveEnemy.dying) }; }); },
      zoneAudit: function (mapKey) { return v5642ZoneAudit(mapKey); },
      forceSpawnAll: function (zoneOnly) { return v5642ForceSpawnAll(zoneOnly); },
      flatOk: function (x, z) { return v5642FlatOk(x, z); },
      nearEnemies: function (r) { const u = karinaUnit; if (!u) return []; const lim = (r != null ? Number(r) : 8); return enemies.filter(function (e) { return e && !e.dying && e.hp > 0; }).map(function (e) { return { kind: e.variant || e.kind, x: +e.x.toFixed(2), z: +e.z.toFixed(2), d: +Math.hypot(e.x - u.x, e.z - u.z).toFixed(2), slot: e.slotIdx, passive: !!e.passive, hp: Math.round(e.hp), hpMax: Math.round(e.hpMax) }; }).filter(function (o) { return o.d <= lim; }).sort(function (a, b) { return a.d - b.d; }).slice(0, 12); },
      travel: function () { const u = karinaUnit; const T = state.v5625Travel; let safe = null; try { safe = u ? safeZoneAtWorld(u.x, u.z) : null; } catch (e) {} let ai = null; try { ai = v5640AiInst ? !!v5640AiInst() : null; } catch (e1) {} return { active: !!(T && T.active), T: T ? { mode: T.mode, zoneId: T.zoneId, x: +T.x.toFixed(2), z: +T.z.toFixed(2), fights: T.fights, engaging: !!T.engaging, travelled: +(T.travelled || 0).toFixed(2), timeoutGame: T.timeoutGame, gameT: +(state.gameT || 0).toFixed(1), gameT0: T.gameT0 } : null, last: state.lastV5625Travel || null, safeZone: safe, autoAiInst: ai, lastAutoAi: state.lastAutoAi || null, lastAutoSwipe: state.lastAutoSwipe || null }; },
      hero: function () { const u = karinaUnit; if (!u) return null; let zid = null; try { zid = (typeof curZoneId === 'function') ? curZoneId() : null; } catch (e) {} return { x: +u.x.toFixed(2), z: +u.z.toFixed(2), map: state.map, zone: zid || (state.zoneDef && state.zoneDef.id) || null, auto: !!(save && save.auto), hp: Math.round(u.hp), target: u.target ? (u.target.variant || u.target.kind) : null, targetHp: u.target ? Math.round(u.target.hp) : null, targetHpMax: u.target ? Math.round(u.target.hpMax || 0) : null, moving: !!u.moving, attackT: +(u.attackT || 0).toFixed(2) }; },
      probeSpawn: function (kind) { return v5642ProbeSpawn(kind); },
      exped: function () { const m = save && save.pickmeup; const teams = ((m && m.expeds && m.expeds.teams) || []).filter(Boolean).length; const go = document.getElementById('expedGoBtn'); const tg = document.getElementById('expedRosterToggle'); return { sheet: state.sheet || null, teams: teams, sel: (state.expedSel || []).slice(), rosterOpen: !!state.expedRosterOpen, topBar: !!document.getElementById('expedTopBar'), goText: go ? go.textContent : null, goDisabled: go ? !!go.disabled : null, toggle: tg ? tg.textContent : null, rosterBox: !!document.getElementById('expedRosterBox'), rosterChips: document.querySelectorAll('#expedRosterBox .pm-chip').length, selChips: document.querySelectorAll('#expedSelChips .etb-chip').length }; },
      classCheck: function () { const m = {}; try { (save.owned || []).forEach(function (c) { const cl = (typeof v5631ClassOf === 'function') ? v5631ClassOf(c) : null; if (cl) { (m[cl] = m[cl] || []).push({ id: c.id, name: c.name, key: c.key }); } }); } catch (e) {} return m; },
      journey: function () { return v5642JourneyCheck(); },
      skills: function () { return v5642SkillsInfo(); },
      checkIcons: function () { return v5642CheckIcons(); },
      flipReady: function () { return v5642SkillsFlipReady(); },
      castSkill: function (cid, id) { return v5642CastSkill(cid, id); },
      errors: function () { return (window.__errors || []).slice(-10); },
    };
  }
  setTimeout(v5642AttachApi, 0); setTimeout(v5642AttachApi, 2600);
})();
