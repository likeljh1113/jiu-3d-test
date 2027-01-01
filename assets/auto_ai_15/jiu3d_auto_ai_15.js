/* ════════════════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 AUTO AI 15종 완전체 — 독립 드롭인 모듈 (v5.6.40 대기 · 0 크레딧 · 무의존성)
   파일: jiu3d_auto_ai_15.js · window.JIU_AUTO_AI / CommonJS module.exports
   ────────────────────────────────────────────────────────────────────────────────────────
   확정 명세 (BIBLE.md · #82421 · #82424 · #82458 · #82485 · #82513 · #82525 · #82530 · #82540):
    1′ 벽 회피 비용장 Clearance Cost Field (벽/적재물 근접 ×3~5배 + 몹/동료 밀집도 가중)
    2′ 직선 다듬기 + 부드러운 코너 라운딩 (String Pulling / LOS Smoothing)
    3′ 도달 불가 타겟 차등 스킵 (일시 막힘 4s / 완전 고립 20s)
    4′ 동료 Soft Separation (이동·문 앞 강하게 / 전투 중 약하게)
    5′ 위협 회피·카이팅 Danger Field (보스 장판 터지기 0.4s 전 회피 · 원거리 산개)
    6′ 스마트 후퇴 & 최단 루팅 (물약 쿨/HP/MP 위기 예측 후퇴 + 드랍 Greedy 최단 동선)
    7′ 자가학습 끼임 히트맵 localStorage (맵 ver 변경 시 자동 초기화 + 자연 감쇠 · #82525)
    8′ 공유 플로우 필드 / 경로 캐시 (300ms 증분 갱신)
    9′ TTK 최적 타겟팅 (체력/거리/보상 + 각자도생 시 파티원 점사 겹침 감점)
   10′ 스마트 스킬 연계·낭비 방지 (3마리+ 밀집 시 광역 · 딸피/무적 직전 궁극기 절약)
   11′ 역할별 자동 포메이션 (탱커 선진입 / 원거리 부채꼴 / 힐러 중앙 · X-ray 가림 없는 사선)
   12′ 동적 대형 전환 + 히스테리시스 1.2s (좁은 길 1열 종대 ↔ 광장 부채꼴)
   13′ 좁은 틈 소프트 페널티 (절대 막지 않음! 비용 ×8배만 · 동료 수 비례 가중)
   14′ 이동 상태 한정 워치독 (moving && !attacking && !casting · 0.6s 틀기 → 1.5s 재계산 → 3.0s 스킵 · 벽 관통 0%)
   15′ 완전 자율 감독관 AI (AI Director · 유저 조작 0% 전제 · 시간당 루멘/경험치/물약/위험도 → 안전/고효율 제안)
   통합 모드: setMode('focus' | 'free')  (🎯 리더 점사 ↔ 🌊 각자도생) · AUTO OFF/수동은 엔진이 소유(불변)
   ────────────────────────────────────────────────────────────────────────────────────────
   사용법 (v5.6.40 드롭인, 자세한 것은 README.md):
     var AI = JIU_AUTO_AI.create();
     AI.attachMap({ mapKey:'catacomb', mapVer:'5638', w:NAV_W, h:NAV_H, open:NAV_OPEN,
                    cellW:0.05844, cellZ:0.05819, storage:localStorage });
     var res = AI.step({ autoOn: save.auto, units: [...], enemies: [...], hazards: [...], loot: [...] }, dt);
     // res.units[id] = { action, wp:{x,z}, targetId, skill, retreating, formation, snap }
   ════════════════════════════════════════════════════════════════════════════════════════ */
(function (root, factory) {
  if (typeof module === 'object' && module && module.exports) module.exports = factory(root);
  else root.JIU_AUTO_AI = factory(root);
})(typeof globalThis !== 'undefined' ? globalThis : this, function (root) {
  'use strict';

  var AI = {
    VERSION: '1.0.0',
    TARGET: 'v5.6.40',
    NAME: 'JIU AUTO AI 15종 완전체',
    MODES: { FOCUS: 'focus', FREE: 'free' },
    FEATURES: [
      { no: 1, key: 'clearance', name: '벽 회피 비용장 Clearance Cost Field' },
      { no: 2, key: 'smooth', name: '직선 다듬기 + 부드러운 코너 라운딩' },
      { no: 3, key: 'skip', name: '도달 불가 타겟 차등 스킵 (4s / 20s)' },
      { no: 4, key: 'separation', name: '동료 Soft Separation' },
      { no: 5, key: 'danger', name: '위협 회피·카이팅 Danger Field' },
      { no: 6, key: 'retreat_loot', name: '스마트 후퇴 & 최단 루팅' },
      { no: 7, key: 'heatmap', name: '자가학습 끼임 히트맵 (localStorage · ver 초기화 · 감쇠)' },
      { no: 8, key: 'flowcache', name: '공유 플로우 필드 / 경로 캐시 (300ms 증분)' },
      { no: 9, key: 'targeting', name: 'TTK 최적 타겟팅 (+ 각자도생 겹침 감점)' },
      { no: 10, key: 'skill', name: '스마트 스킬 연계·낭비 방지' },
      { no: 11, key: 'formation', name: '역할별 자동 포메이션 (X-ray 가림 사선)' },
      { no: 12, key: 'dynamic', name: '동적 대형 전환 + 히스테리시스 1.2s' },
      { no: 13, key: 'narrow', name: '좁은 틈 소프트 페널티 ×8 (절대 막지 않음)' },
      { no: 14, key: 'watchdog', name: '이동 상태 한정 워치독 (0.6 / 1.5 / 3.0s · 벽 관통 0%)' },
      { no: 15, key: 'director', name: '완전 자율 감독관 AI (AI Director)' }
    ]
  };

  /* ───────────────────────────── 기본 설정 (DEFAULTS) ───────────────────────────── */
  var DEFAULTS = {
    /* 1′ */
    clearBand1Wu: 0.28, clearMul1: 5.0,
    clearBand2Wu: 0.47, clearMul2: 4.0,
    clearBand3Wu: 0.66, clearMul3: 3.0,
    densityWeight: 0.35, densityRadiusCells: 3,
    dangerWeight: 1.6,
    /* 2′ */
    cornerRadiusWu: 0.34, cornerMinTurnDeg: 9, cornerSamples: 4,
    losThresholdsWu: [0.66, 0.47, 0.28, 0.14],
    directMinClearWu: 0.47,
    /* 3′ */
    skipTransientSec: 4.0, skipIsolatedSec: 20.0,
    /* 4′ */
    sepRadiusWu: 0.9, sepMove: 1.5, sepDoor: 2.3, sepCombat: 0.4, sepMaxOffsetWu: 0.55,
    /* 5′ */
    aoeReactFuse: 1.4, aoeImminentFuse: 0.4, aoeDangerRadiusPadWu: 0.31,
    kiteStartRanged: 2.0, kiteStartHealer: 2.2, kiteKeepRanged: 2.7, kiteKeepHealer: 3.0,
    dangerMoveThresh: 0.55, dangerEnemyRadiusWu: 1.8,
    /* 6′ */
    retreatHpFrac: 0.35, retreatPotlessHpFrac: 0.50, retreatPredictHpFrac: 0.45, retreatPredictSec: 2.5,
    returnHpFrac: 0.65, healMpMinFrac: 0.15,
    retreatSafeRadiusWu: 9.0, retreatMinEnemyDistWu: 2.6, potionUseHpFrac: 0.5,
    lootRadiusWu: 5.0, lootPickupWu: 0.4,
    /* 7′ */
    heatGain: 2.2, heatMax: 8.0, heatDecayPerMin: 0.94, heatDecayIntervalSec: 60, heatFloor: 0.08,
    heatKey: 'jiu_auto_ai_heat_v1', heatMaxCells: 4000, heatAvoid: 0.6, heatPatchWu: 0.65,
    /* 8′ */
    cacheTtlMs: 300, flowStaleMs: 1500, flowMaxEntries: 4,
    /* 9′ */
    finishHpFrac: 0.35, finishBonus: 0.4, focusAssistBonus: 2.2,
    freeOverlapPenalty: 0.75, freeNearestExtra: 0.3,
    ttkConst: 0.8, rewardLumenW: 1.0, rewardExpW: 0.5, dangerRolePenalty: 0.35,
    /* 10′ */
    aoeMinTargets: 3, aoeRadiusWu: 2.2, ultSaveHpFrac: 0.25, ultMinHpAbsFrac: 0.35,
    /* 11′ */
    tankLeadWu: 0.52, meleeFlankWu: 0.62, meleeFlankDeg: 38,
    rangedArcRadiusWu: 2.4, rangedArcDeg: [-32, 32, 0, -52, 52],
    healerBackWu: 2.5, healerCenterWu: 0.9, slotSpacingWu: 0.55,
    shadeLineMax: 0.30, shadeRotStepDeg: 24, shadeRotTries: 4,
    /* 12′ */
    narrowWidthWu: 1.5, formationHysteresisSec: 1.2,
    /* 13′ */
    narrowClearWu: 0.20, narrowMul: 8.0, narrowCompStep: 0.4, narrowCompMax: 4,
    /* 14′ */
    watchWindowSec: 0.6, watchMinMoveWu: 0.10, watchRecalcSec: 1.5, watchSkipSec: 3.0, watchSteerDeg: 55,
    /* 15′ */
    directorWindowSec: 60, directorPotionPerMin: 6, directorPushScore: 20, directorRiskMax: 0.5
  };

  function nowDefault() {
    if (root && root.performance && root.performance.now) return root.performance.now();
    return Date.now();
  }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function dist2(dx, dz) { return Math.sqrt(dx * dx + dz * dz); }
  function cloneCfg(o) { var c = {}, k; for (k in DEFAULTS) c[k] = DEFAULTS[k]; if (o) for (k in o) c[k] = o[k]; return c; }
  function memStorage() {
    var m = {};
    return { getItem: function (k) { return Object.prototype.hasOwnProperty.call(m, k) ? m[k] : null; },
             setItem: function (k, v) { m[k] = String(v); }, removeItem: function (k) { delete m[k]; } };
  }
  function getStorage(s) {
    if (s) return s;
    try { if (root && root.localStorage) { root.localStorage.setItem('__aa_t', '1'); root.localStorage.removeItem('__aa_t'); return root.localStorage; } } catch (e) {}
    return memStorage();
  }

  /* ───────────────────────────── 인스턴스 생성 ───────────────────────────── */
  function Instance(opts) {
    opts = opts || {};
    this.cfg = cloneCfg(opts.config);
    this.mode = (opts.mode === 'free') ? 'free' : 'focus';
    this.autoOn = true;
    this.clock = 0;          /* 시뮬레이션 시간(초) */
    this.nowMs = 0;          /* 밀리초 (캐시 TTL용) */
    this.map = null;
    this.heat = null;
    this.storage = getStorage(opts.storage);
    this.storageKey = opts.storageKey || this.cfg.heatKey;
    this.memHeat = null;     /* storage 없을 때 인메모리 백업 */
    this.units = {};         /* 유닛별 상태 */
    this.focusTargetId = null;
    this.partyNarrowComp = 0;
    this._seenEnemies = {};  /* director: 살아있던 적 기록 */
    this._credited = {};
    this._lastHp = {};
    this._lastPotions = {};
    this._lastFieldMs = -1e9;
    this._hazardSig = '';
    this._ctx = null;
    this.stats = {
      pathCalls: 0, pathCacheHits: 0, flowBuilds: 0, flowContinued: 0, flowHits: 0,
      flowMs: 0, simplifyMs: 0, flowCells: 0,
      watchdogSteers: 0, watchdogRecalcs: 0, watchdogSkips: 0, watchdogEpisodes: 0,
      blacklistTransient: 0, blacklistIsolated: 0, blacklistSkips: 0,
      heatEvents: 0, heatDecays: 0, heatResets: 0, narrowPasses: 0,
      formationSwitches: 0, hazardsAvoided: 0, kites: 0, retreats: 0, lootPicked: 0,
      targetPicks: 0, skillAoe: 0, skillUlt: 0, skillSaves: 0
    };
    this.director = {
      windowSec: this.cfg.directorWindowSec,
      buckets: {}, elapsed: 0, totalLumen: 0, totalExp: 0, totalDeaths: 0, totalPotions: 0,
      lastAction: 'hold', lastReport: null, callbacks: (opts.onDirector ? [opts.onDirector] : [])
    };
    this._resetFormation();
  }

  Instance.prototype._resetFormation = function () {
    this.fstate = { type: 'fan', pending: null, pendingSince: -1e9, lastSwitchAt: -1e9, switches: 0 };
  };

  /* ═════════════════════ 1) 지도 부착 · 거리장 · 컴포넌트 · 히트맵 ═════════════════════ */
  Instance.prototype.attachMap = function (spec) {
    if (!spec || !spec.w || !spec.h) throw new Error('attachMap: spec {w,h,open} 필요');
    var w = spec.w | 0, h = spec.h | 0, N = w * h, i, j;
    var open = new Uint8Array(N);
    var src = spec.open;
    if (typeof src === 'string') {
      for (i = 0; i < N; i++) open[i] = src.charCodeAt(i) === 49 ? 1 : 0;
    } else if (src && src.length >= N) {
      for (i = 0; i < N; i++) open[i] = src[i] ? 1 : 0;
    } else throw new Error('attachMap: open 배열/문자열 필요');
    var shade = null;
    if (spec.shade) {
      shade = new Uint8Array(N);
      var sh = spec.shade;
      if (typeof sh === 'string') for (i = 0; i < N; i++) shade[i] = clamp(sh.charCodeAt(i) - 48, 0, 9);
      else for (i = 0; i < N; i++) shade[i] = clamp(sh[i] | 0, 0, 9);
    }
    var cellW = +(spec.cellW || 1), cellZ = +(spec.cellZ || cellW);
    var cellMin = Math.min(cellW, cellZ);
    var originX = +(spec.originX || 0), originZ = +(spec.originZ || 0);

    /* 1′ 클리어런스: blocked=0, open=체스보드 거리(셀) — 2-pass */
    var clr = new Uint8Array(N);
    for (i = 0; i < N; i++) clr[i] = open[i] ? 60 : 0;
    for (j = 0; j < h; j++) {
      for (i = 0; i < w; i++) {
        var k = j * w + i;
        if (!open[k]) continue;
        var v = clr[k];
        if (i > 0 && clr[k - 1] + 1 < v) v = clr[k - 1] + 1;
        if (j > 0) {
          if (clr[k - w] + 1 < v) v = clr[k - w] + 1;
          if (i > 0 && clr[k - w - 1] + 1 < v) v = clr[k - w - 1] + 1;
          if (i < w - 1 && clr[k - w + 1] + 1 < v) v = clr[k - w + 1] + 1;
        }
        clr[k] = v > 255 ? 255 : v;
      }
    }
    for (j = h - 1; j >= 0; j--) {
      for (i = w - 1; i >= 0; i--) {
        var k2 = j * w + i;
        if (!open[k2]) continue;
        var v2 = clr[k2];
        if (i < w - 1 && clr[k2 + 1] + 1 < v2) v2 = clr[k2 + 1] + 1;
        if (j < h - 1) {
          if (clr[k2 + w] + 1 < v2) v2 = clr[k2 + w] + 1;
          if (i < w - 1 && clr[k2 + w + 1] + 1 < v2) v2 = clr[k2 + w + 1] + 1;
          if (i > 0 && clr[k2 + w - 1] + 1 < v2) v2 = clr[k2 + w - 1] + 1;
        }
        clr[k2] = v2 > 255 ? 255 : v2;
      }
    }
    /* 정적 비용: 벽 근접 밴드 ×5/×4/×3 + 좁은 틈 flag (13′) */
    var base = new Float32Array(N), narrow = new Uint8Array(N);
    var cfg = this.cfg;
    var narrowCells = 0;
    for (i = 0; i < N; i++) {
      if (!open[i]) { base[i] = 0; continue; }
      var cw = clr[i] * cellMin;
      if (cw <= cfg.narrowClearWu) { narrow[i] = 1; narrowCells++; base[i] = cfg.clearMul1; }
      else if (cw <= cfg.clearBand1Wu) base[i] = cfg.clearMul1;
      else if (cw <= cfg.clearBand2Wu) base[i] = cfg.clearMul2;
      else if (cw <= cfg.clearBand3Wu) base[i] = cfg.clearMul3;
      else base[i] = 1.0;
    }
    /* 컴포넌트 (8-연결 · 모서리 대각 컷 금지 — 엔진 buildNavGrid 동일) */
    var comp = new Int32Array(N);
    for (i = 0; i < N; i++) comp[i] = -1;
    var stack = new Int32Array(N), cid = 0, cnt = [];
    for (i = 0; i < N; i++) {
      if (!open[i] || comp[i] >= 0) continue;
      var sp = 0; stack[sp++] = i; comp[i] = cid; var cc = 0;
      while (sp > 0) {
        var cur = stack[--sp]; cc++;
        var ci = cur % w, cj = (cur - ci) / w;
        for (var dj = -1; dj <= 1; dj++) {
          var nj = cj + dj; if (nj < 0 || nj >= h) continue;
          for (var di = -1; di <= 1; di++) {
            if (!di && !dj) continue;
            var ni = ci + di; if (ni < 0 || ni >= w) continue;
            var nk = nj * w + ni;
            if (!open[nk] || comp[nk] >= 0) continue;
            if (di && dj && (!open[cj * w + ni] || !open[nj * w + ci])) continue;
            comp[nk] = cid; stack[sp++] = nk;
          }
        }
      }
      cnt.push(cc); cid++;
    }
    var mainCid = 0;
    for (i = 1; i < cnt.length; i++) if (cnt[i] > cnt[mainCid]) mainCid = i;

    this.map = {
      mapKey: spec.mapKey || 'map', mapVer: String(spec.mapVer != null ? spec.mapVer : '1'),
      w: w, h: h, n: N, open: open, shade: shade, clr: clr, comp: comp, mainCid: mainCid,
      components: cid, base: base, narrow: narrow, narrowCells: narrowCells,
      cellW: cellW, cellZ: cellZ, cellMin: cellMin, originX: originX, originZ: originZ,
      spanX: cellW * w, spanZ: cellZ * h,
      cellOfF: spec.cellOf || null, worldOfF: spec.worldOf || null,
      density: new Float32Array(N), danger: new Float32Array(N)
    };
    this.flow = {}; this._flowOrder = []; this.pathCache = {}; this.blacklist = {};
    this._blackSeq = 1;
    this.heat = new Float32Array(N);
    var heatInfo = this._loadHeat();
    this._resetFormation();
    this.units = {};
    this._lastFieldMs = -1e9;
    this._hazardSig = '';
    this.heatInfo = heatInfo;
    return {
      ok: true, mapKey: this.map.mapKey, mapVer: this.map.mapVer, w: w, h: h,
      openCells: (function () { var c = 0; for (var q = 0; q < N; q++) if (open[q]) c++; return c; })(),
      components: cid, mainCid: mainCid, narrowCells: narrowCells,
      heatLoaded: heatInfo.loaded, heatReset: heatInfo.reset, heatReason: heatInfo.reason, heatCells: heatInfo.cells
    };
  };

  Instance.prototype.cellOf = function (x, z) {
    var m = this.map;
    if (m.cellOfF) { var c0 = m.cellOfF(x, z); return { i: clamp(c0.i | 0, 0, m.w - 1), j: clamp(c0.j | 0, 0, m.h - 1) }; }
    var i = Math.floor((x - m.originX) / m.cellW), j = Math.floor((z - m.originZ) / m.cellZ);
    if (i < 0) i = 0; else if (i >= m.w) i = m.w - 1;
    if (j < 0) j = 0; else if (j >= m.h) j = m.h - 1;
    return { i: i, j: j };
  };
  Instance.prototype.worldOf = function (i, j) {
    var m = this.map;
    if (m.worldOfF) return m.worldOfF(i, j);
    return { x: m.originX + (i + 0.5) * m.cellW, z: m.originZ + (j + 0.5) * m.cellZ };
  };
  Instance.prototype.clrWuAtCell = function (i, j) {
    var m = this.map;
    if (i < 0 || j < 0 || i >= m.w || j >= m.h) return 0;
    var k = j * m.w + i;
    return m.open[k] ? m.clr[k] * m.cellMin : 0;
  };
  Instance.prototype.clrWuAt = function (x, z) { var c = this.cellOf(x, z); return this.clrWuAtCell(c.i, c.j); };
  Instance.prototype.isOpenAt = function (x, z) { var m = this.map, c = this.cellOf(x, z); return !!m.open[c.j * m.w + c.i]; };
  Instance.prototype.heatAtCell = function (i, j) { var m = this.map; if (i < 0 || j < 0 || i >= m.w || j >= m.h) return 0; return this.heat[j * m.w + i]; };
  Instance.prototype.heatAt = function (x, z) { var c = this.cellOf(x, z); return this.heatAtCell(c.i, c.j); };

  Instance.prototype.nearestOpenCell = function (i, j, maxRing) {
    var m = this.map;
    if (i < 0 || j < 0 || i >= m.w || j >= m.h) return null;
    if (m.open[j * m.w + i]) return { i: i, j: j };
    var mr = maxRing == null ? 10 : maxRing;
    for (var r = 1; r <= mr; r++) {
      var best = null, bd = 1e9;
      for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        var ni = i + dx, nj = j + dy;
        if (ni < 0 || nj < 0 || ni >= m.w || nj >= m.h) continue;
        if (!m.open[nj * m.w + ni]) continue;
        var d = dx * dx + dy * dy * 1.8;
        if (d < bd) { bd = d; best = { i: ni, j: nj }; }
      }
      if (best) return best;
    }
    return null;
  };
  /* 같은 컴포넌트(벽 너머 금지) 안전 스냅 — 14′ 3차 스킵 전용 */
  Instance.prototype.nearestOpenSameComp = function (x, z, maxRing) {
    var m = this.map, c = this.cellOf(x, z), startIdx = c.j * m.w + c.i;
    if (m.open[startIdx]) return { x: x, z: z, cellI: c.i, cellJ: c.j, alreadyOpen: true };
    var cid = m.comp[startIdx], mr = maxRing == null ? 8 : maxRing;
    for (var r = 1; r <= mr; r++) {
      var best = null, bd = 1e9;
      for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        var ni = c.i + dx, nj = c.j + dy;
        if (ni < 0 || nj < 0 || ni >= m.w || nj >= m.h) continue;
        var nk = nj * m.w + ni;
        if (!m.open[nk]) continue;
        if (cid >= 0 && m.comp[nk] !== cid) continue;   /* 벽 너머 다른 구역 금지 */
        var d = dx * dx + dy * dy * 1.8;
        if (d < bd) { bd = d; best = { i: ni, j: nj }; }
      }
      if (best) { var wpt = this.worldOf(best.i, best.j); return { x: wpt.x, z: wpt.z, cellI: best.i, cellJ: best.j, alreadyOpen: false }; }
    }
    return null;
  };
  Instance.prototype.nearestOpenWorld = function (x, z) {
    var c = this.cellOf(x, z), n = this.nearestOpenCell(c.i, c.j, 14);
    if (!n) return { x: x, z: z };
    var wpt = this.worldOf(n.i, n.j); return { x: wpt.x, z: wpt.z };
  };

  /* ───────────────────────────── 7′ 히트맵 저장/감쇠 ───────────────────────────── */
  Instance.prototype._loadHeat = function () {
    var res = { loaded: false, reset: false, reason: null, cells: 0 };
    var m = this.map, raw = null;
    try { raw = this.storage.getItem(this.storageKey); } catch (e) { raw = null; }
    if (!raw) { this._saveHeat(true); return res; }
    var data = null;
    try { data = JSON.parse(raw); } catch (e) { data = null; }
    if (!data || data.ver == null) { res.reset = true; res.reason = 'corrupt'; this.stats.heatResets++; this._saveHeat(true); return res; }
    if (String(data.ver) !== m.mapVer || (data.mapKey && data.mapKey !== m.mapKey)) {
      /* #82525: 맵 ver 변경 → 자동 초기화 */
      res.reset = true; res.reason = 'mapVer(' + data.ver + '→' + m.mapVer + ')';
      this.stats.heatResets++;
      this._saveHeat(true);
      return res;
    }
    var cells = 0;
    if (data.cells && data.cells.length) {
      for (var k = 0; k < data.cells.length; k++) {
        var c = data.cells[k]; var idx = c[1] * m.w + c[0];
        if (idx >= 0 && idx < m.n && c[2] > 0) { this.heat[idx] = Math.min(this.cfg.heatMax, +c[2]); cells++; }
      }
    }
    res.loaded = true; res.cells = cells;
    return res;
  };
  Instance.prototype._saveHeat = function (force) {
    var m = this.map; if (!m) return;
    var arr = [], i, n = m.n, h = this.heat, max = this.cfg.heatMax;
    /* 상위 heat 만 유지 (heatMaxCells) */
    var entries = [];
    for (i = 0; i < n; i++) if (h[i] >= this.cfg.heatFloor) entries.push([h[i], i]);
    if (entries.length > this.cfg.heatMaxCells) {
      entries.sort(function (a, b) { return b[0] - a[0]; });
      entries.length = this.cfg.heatMaxCells;
      for (var q = 0; q < entries.length; q++) arr.push([entries[q][1] % m.w, (entries[q][1] - (entries[q][1] % m.w)) / m.w, +entries[q][0].toFixed(3)]);
    } else {
      for (i = 0; i < n; i++) if (h[i] >= this.cfg.heatFloor) arr.push([i % m.w, (i - (i % m.w)) / m.w, +h[i].toFixed(3)]);
    }
    try {
      this.storage.setItem(this.storageKey, JSON.stringify({ v: 1, mapKey: m.mapKey, ver: m.mapVer, at: Math.round(this.nowMs), cells: arr }));
    } catch (e) {}
  };
  Instance.prototype.addHeat = function (x, z, amount, silent) {
    if (!this.map) return 0;
    var m = this.map, c = this.cellOf(x, z), idx = c.j * m.w + c.i;
    if (!m.open[idx]) return 0;
    var cfg = this.cfg;
    var before = this.heat[idx];
    this.heat[idx] = Math.min(cfg.heatMax, before + amount);
    if (!silent) {
      this.stats.heatEvents++;
      if ((this.stats.heatEvents & 3) === 0) this._saveHeat();
    }
    return this.heat[idx];
  };
  Instance.prototype.decayHeat = function (dt) {
    var cfg = this.cfg, m = this.map;
    this._decayAcc = (this._decayAcc || 0) + dt;
    if (this._decayAcc < cfg.heatDecayIntervalSec) return;
    var steps = Math.floor(this._decayAcc / cfg.heatDecayIntervalSec);
    this._decayAcc -= steps * cfg.heatDecayIntervalSec;
    var mul = Math.pow(cfg.heatDecayPerMin, steps), h = this.heat, n = m.n, any = false;
    for (var i = 0; i < n; i++) {
      if (h[i] > 0) { h[i] *= mul; if (h[i] < cfg.heatFloor) h[i] = 0; any = true; }
    }
    if (any) { this.stats.heatDecays += steps; this._saveHeat(); }
  };
  Instance.prototype.resetHeat = function (save) {
    if (this.heat) this.heat.fill(0);
    this.stats.heatResets++;
    if (save !== false) this._saveHeat(true);
  };
  Instance.prototype.getHeatmap = function (minHeat) {
    var m = this.map, out = [], th = minHeat == null ? 0.2 : minHeat;
    for (var i = 0; i < m.n; i++) {
      if (this.heat[i] >= th) {
        var ii = i % m.w, jj = (i - ii) / m.w, pt = this.worldOf(ii, jj);
        out.push({ i: ii, j: jj, heat: +this.heat[i].toFixed(3), x: +pt.x.toFixed(3), z: +pt.z.toFixed(3) });
      }
    }
    out.sort(function (a, b) { return b.heat - a.heat; });
    return { mapKey: m.mapKey, mapVer: m.mapVer, count: out.length, entries: out };
  };

  /* ═════════════════════ 1′+5′+13′ 비용장 · 밀집도 · 위험장 ═════════════════════ */
  Instance.prototype.costAt = function (idx, narrowComp) {
    var m = this.map, cfg = this.cfg;
    if (!m.open[idx]) return Infinity;
    var c = m.base[idx];
    if (m.narrow[idx]) {
      var ncomp = Math.min((narrowComp != null ? narrowComp : this.partyNarrowComp) | 0, cfg.narrowCompMax);
      c = cfg.narrowMul * (1 + cfg.narrowCompStep * ncomp);          /* 13′ ×8 · 동료 수 비례 */
    }
    var h = this.heat ? this.heat[idx] : 0;
    if (h > 0) c *= (1 + Math.min(h, cfg.heatMax) * cfg.heatGain);      /* 7′ 자가학습 */
    c += m.density[idx] * cfg.densityWeight;                            /* 1′ 밀집도 */
    c += m.danger[idx] * cfg.dangerWeight;                              /* 5′ 위험장 */
    return c;
  };
  Instance.prototype.costAtWorld = function (x, z) {
    var c = this.cellOf(x, z); return this.costAt(c.j * this.map.w + c.i);
  };
  Instance.prototype._addDisk = function (arr, x, z, rWu, weight) {
    var m = this.map, r = Math.ceil(rWu / m.cellMin) + 1;
    var c = this.cellOf(x, z), r2 = rWu * rWu;
    for (var dj = -r; dj <= r; dj++) {
      var nj = c.j + dj; if (nj < 0 || nj >= m.h) continue;
      for (var di = -r; di <= r; di++) {
        var ni = c.i + di; if (ni < 0 || ni >= m.w) continue;
        var p = this.worldOf(ni, nj);
        var dx = p.x - x, dz = p.z - z, d2 = dx * dx + dz * dz;
        if (d2 > r2) continue;
        var k = nj * m.w + ni;
        if (!m.open[k]) continue;
        arr[k] += weight * (1 - 0.5 * Math.sqrt(d2) / rWu);
      }
    }
  };
  Instance.prototype.rebuildFields = function (ctx) {
    var m = this.map, cfg = this.cfg;
    m.density.fill(0); m.danger.fill(0);
    var en = ctx.enemies || [], i;
    for (i = 0; i < en.length; i++) {
      var e = en[i]; if (e.dying || e.hp <= 0) continue;
      this._addDisk(m.density, e.x, e.z, cfg.densityRadiusCells * m.cellMin, e.boss ? 2.2 : (e.elite ? 1.5 : 1.0));
      if (e.boss || e.elite || e.dangerR) this._addDisk(m.danger, e.x, e.z, e.dangerR || cfg.dangerEnemyRadiusWu, e.boss ? 0.9 : 0.55);
    }
    var us = ctx.units || [];
    for (i = 0; i < us.length; i++) {
      var u = us[i]; if (u.hp <= 0) continue;
      this._addDisk(m.density, u.x, u.z, cfg.densityRadiusCells * m.cellMin, 0.5);
    }
    var hz = ctx.hazards || [];
    for (i = 0; i < hz.length; i++) {
      var h = hz[i]; if (h.fuse == null || h.fuse < 0) continue;
      var w = h.fuse <= cfg.aoeImminentFuse ? 3.2 : (h.fuse <= cfg.aoeReactFuse ? 1.6 : 0.5);
      this._addDisk(m.danger, h.x, h.z, h.r + 0.12, w);
    }
  };
  Instance.prototype.dangerAt = function (x, z) {
    if (!this.map) return 0;
    var m = this.map, c = this.cellOf(x, z);
    return m.danger[c.j * m.w + c.i];
  };
  /* 현재 파티가 좁은 틈에 얼마나 몰려 있는지 (13′ 동료 수 비례) */
  Instance.prototype._updatePartyNarrow = function (ctx) {
    var cfg = this.cfg, us = ctx.units || [], cnt = 0, i;
    for (i = 0; i < us.length; i++) {
      if (us[i].hp <= 0) continue;
      if (this.clrWuAt(us[i].x, us[i].z) <= cfg.narrowClearWu * 2.0) cnt++;
    }
    this.partyNarrowComp = Math.max(0, cnt - 1);
  };

  /* ═════════════════════ 5′ 위험장 — 폭발 예측 / 카이팅 위치 ═════════════════════ */
  Instance.prototype.hazardAt = function (x, z, ctx, fuseMax) {
    var hz = (ctx && ctx.hazards) || [], cfg = this.cfg;
    var fm = fuseMax == null ? cfg.aoeReactFuse : fuseMax;
    for (var i = 0; i < hz.length; i++) {
      var h = hz[i];
      if (h.fuse == null || h.fuse > fm) continue;
      var dx = x - h.x, dz = z - h.z;
      var rr = h.r + cfg.aoeDangerRadiusPadWu;
      if (dx * dx + dz * dz <= rr * rr) return h;
    }
    return null;
  };
  Instance.prototype.scorePoint = function (x, z, ctx, opts) {
    opts = opts || {};
    var m = this.map, c = this.cellOf(x, z), idx = c.j * m.w + c.i;
    if (!m.open[idx]) return -1e9;
    var s = 0, clrW = m.clr[idx] * m.cellMin;
    s += Math.min(clrW, 1.2) * (opts.clearW != null ? opts.clearW : 0.8);
    s -= this.dangerAt(x, z) * (opts.dangerW != null ? opts.dangerW : 3.0);
    var h = this.hazards_in(ctx, x, z);
    if (h) s -= 6.0;
    if (opts.enemies) {
      var md = 1e9, en = ctx.enemies || [];
      for (var i = 0; i < en.length; i++) {
        if (en[i].dying || en[i].hp <= 0) continue;
        var d = dist2(x - en[i].x, z - en[i].z); if (d < md) md = d;
      }
      s += Math.min(md, opts.enemyCap || 6) * (opts.enemyW != null ? opts.enemyW : 1.0);
    }
    if (opts.goalX != null) s -= dist2(x - opts.goalX, z - opts.goalZ) * (opts.goalW != null ? opts.goalW : 0.12);
    if (opts.fromX != null) s -= dist2(x - opts.fromX, z - opts.fromZ) * (opts.fromW != null ? opts.fromW : 0.05);
    return s;
  };
  Instance.prototype.hazards_in = function (ctx, x, z) {
    if (!ctx || !ctx.hazards) return null;
    for (var i = 0; i < ctx.hazards.length; i++) {
      var h = ctx.hazards[i];
      if (h.fuse == null || h.fuse < 0) continue;
      var dx = x - h.x, dz = z - h.z, r = h.r + this.cfg.aoeDangerRadiusPadWu;
      if (dx * dx + dz * dz <= r * r) return h;
    }
    return null;
  };
  Instance.prototype.escapePoint = function (x, z, ctx, opts) {
    opts = opts || {};
    var cfg = this.cfg, best = null, bs = -1e18;
    var rings = opts.rings || [0.7, 1.2, 1.8, 2.6];
    var N = 16;
    for (var r = 0; r < rings.length; r++) {
      for (var a = 0; a < N; a++) {
        var ang = a * Math.PI * 2 / N;
        var px = x + Math.cos(ang) * rings[r], pz = z + Math.sin(ang) * rings[r];
        var mw = this.map;
        if (px < mw.originX || pz < mw.originZ || px >= mw.originX + mw.spanX || pz >= mw.originZ + mw.spanZ) continue;
        var c = this.cellOf(px, pz), idx = c.j * mw.w + c.i;
        if (!mw.open[idx]) continue;
        var sc = this.scorePoint(px, pz, ctx, {
          dangerW: 4.5, clearW: 0.3, enemies: true, enemyW: 0.7, enemyCap: 6,
          fromX: x, fromZ: z, fromW: 0.15, goalX: opts.goalX, goalZ: opts.goalZ, goalW: opts.goalW
        });
        /* 가장 가까운 링 우선(적은 이동) */
        sc -= rings[r] * 0.35;
        if (opts.avoidTarget && opts.avoidTarget.x != null) {
          var dT = dist2(px - opts.avoidTarget.x, pz - opts.avoidTarget.z);
          sc -= Math.max(0, (opts.keepMin || 1.6) - dT) * 2.2;
        }
        if (sc > bs) { bs = sc; best = { x: px, z: pz, score: sc }; }
      }
    }
    return best;
  };

  /* ═════════════════════ 2′+8′+13′ 경로: 공유 플로우 필드 + 스트링 풀링 + 라운딩 ═════════════════════ */
  Instance.prototype._flowKey = function (gIdx) { return 'g' + gIdx; };
  Instance.prototype._evictFlows = function () {
    var keys = Object.keys(this.flow);
    if (keys.length <= this.cfg.flowMaxEntries) return;
    keys.sort(function (a, b) { return this.flow[a].lastUse - this.flow[b].lastUse; }.bind(this));
    while (keys.length > this.cfg.flowMaxEntries) { var k = keys.shift(); delete this.flow[k]; }
  };
  Instance.prototype._ensureFlow = function (gIdx) {
    var key = this._flowKey(gIdx), e = this.flow[key], cfg = this.cfg, m = this.map, now = this.nowMs;
    if (e && (now - e.born > cfg.cacheTtlMs || now < e.born)) { e = null; }   /* 8′ 300ms 증분 갱신 */
    if (!e) {
      var N = m.n;
      e = {
        gIdx: gIdx, born: now, lastUse: now,
        dist: new Float32Array(N), next: new Int32Array(N), pos: new Int32Array(N),
        heap: new Int32Array(N), heapF: new Float32Array(N), heapN: 0, done: false, pages: 0
      };
      for (var i = 0; i < N; i++) { e.dist[i] = Infinity; e.next[i] = -1; e.pos[i] = -1; }
      e.dist[gIdx] = 0;
      this._flowSet(e, gIdx, 0);
      this.flow[key] = e;
      this._flowOrder.push(key);
      this.stats.flowBuilds++;
      this._evictFlows();
    }
    e.lastUse = now;
    return e;
  };
  /* decrease-key 이진 힙 — pos: -1=미발견, -2=확정(closed), ≥0=힙 위치 (힙 크기 ≤ N) */
  Instance.prototype._flowSet = function (e, node, f) {
    var heap = e.heap, hf = e.heapF, pos = e.pos, i = pos[node];
    if (i === -2) return;
    if (i === -1) { i = e.heapN++; heap[i] = node; }
    hf[i] = f;
    while (i > 0) {
      var p = (i - 1) >> 1;
      if (hf[p] <= hf[i]) break;
      var tn = heap[p], tf = hf[p]; heap[p] = heap[i]; hf[p] = hf[i]; heap[i] = tn; hf[i] = tf;
      pos[tn] = i; pos[heap[i]] = i; i = p;
    }
    pos[node] = i;
  };
  Instance.prototype._flowPop = function (e) {
    var heap = e.heap, hf = e.heapF, pos = e.pos, top = heap[0];
    e.heapN--;
    pos[top] = -2;
    if (e.heapN > 0) {
      heap[0] = heap[e.heapN]; hf[0] = hf[e.heapN]; pos[heap[0]] = 0;
      var i = 0, n = e.heapN;
      for (;;) {
        var l = i * 2 + 1, r = l + 1, mn = i;
        if (l < n && hf[l] < hf[mn]) mn = l;
        if (r < n && hf[r] < hf[mn]) mn = r;
        if (mn === i) break;
        var tn = heap[mn], tf = hf[mn]; heap[mn] = heap[i]; hf[mn] = hf[i]; heap[i] = tn; hf[i] = tf;
        pos[heap[mn]] = mn; pos[heap[i]] = i; i = mn;
      }
    }
    return top;
  };
  /* 목표 셀까지 비용장 Dijkstra — targets(시작 셀들)가 모두 확정될 때까지만 증분 실행 (8′ 공유) */
  Instance.prototype._runFlow = function (e, targets, narrowComp) {
    var m = this.map, w = m.w, h = m.h, open = m.open, pos = e.pos;
    var need = {}, remaining = 0, k;
    for (k = 0; k < targets.length; k++) { if (!need[targets[k]] && pos[targets[k]] !== -2) { need[targets[k]] = 1; remaining++; } }
    if (!remaining) return true;
    var t0 = nowDefault(), guard = 0;
    while (e.heapN > 0 && remaining > 0 && guard++ < 400000) {
      var cur = this._flowPop(e);
      e.pages++;
      if (need[cur]) { remaining--; delete need[cur]; if (!remaining) break; }
      var ci = cur % w, cj = (cur - ci) / w;
      for (var dj = -1; dj <= 1; dj++) {
        var nj = cj + dj; if (nj < 0 || nj >= h) continue;
        for (var di = -1; di <= 1; di++) {
          if (!di && !dj) continue;
          var ni = ci + di; if (ni < 0 || ni >= w) continue;
          var nk = nj * w + ni;
          if (!open[nk] || pos[nk] === -2) continue;
          if (di && dj && (!open[cj * w + ni] || !open[nj * w + ci])) continue;
          var stepLen = (di && dj) ? 1.41421356 : 1.0;
          var cost = this.costAt(nk, narrowComp);
          if (!isFinite(cost)) continue;
          var nd = e.dist[cur] + stepLen * Math.min(cost, 64);
          if (nd < e.dist[nk]) { e.dist[nk] = nd; e.next[nk] = cur; this._flowSet(e, nk, nd); }
        }
      }
    }
    if (e.heapN === 0) e.done = true;
    this.stats.flowMs = +(this.stats.flowMs + (nowDefault() - t0)).toFixed(3);
    this.stats.flowCells += e.pages;
    return remaining === 0;
  };

  /* 직선 시야 검사 — 셀 open + 최소 여유 + (선택) 히트맵 회피 (2′ 스트링 풀링 공용) */
  Instance.prototype.segClear = function (ax, az, bx, bz, minClrWu, avoidHeat) {
    var m = this.map, dx = bx - ax, dz = bz - az, len = dist2(dx, dz);
    if (len < 1e-6) return true;
    var step = Math.max(m.cellMin * 0.45, len / 160);
    var n = Math.max(2, Math.ceil(len / step));
    var th = avoidHeat == null ? this.cfg.heatAvoid : avoidHeat;
    for (var k = 1; k <= n; k++) {
      var t = k / n, px = ax + dx * t, pz = az + dz * t;
      if (px < m.originX || pz < m.originZ || px >= m.originX + m.spanX || pz >= m.originZ + m.spanZ) return false;
      var c = this.cellOf(px, pz), idx = c.j * m.w + c.i;
      if (!m.open[idx]) return false;
      if (minClrWu > 0 && m.clr[idx] * m.cellMin < minClrWu - 1e-9) return false;
      if (th > 0 && this.heat[idx] >= th) return false;
      if (th > 0) {
        /* 3×3 이웃 열기도 확인 — 학습된 막힘 띠의 틈새로 직선이 새지 않게 */
        var ci = c.i, cj = c.j;
        for (var hdj = -1; hdj <= 1; hdj++) {
          var hj = cj + hdj; if (hj < 0 || hj >= m.h) continue;
          for (var hdi = -1; hdi <= 1; hdi++) {
            var hi = ci + hdi; if (hi < 0 || hi >= m.w) continue;
            if (this.heat[hj * m.w + hi] >= th) return false;
          }
        }
      }
    }
    return true;
  };

  Instance.prototype._simplify = function (raw) {
    var cfg = this.cfg, ths = cfg.losThresholdsWu, out = [raw[0]], i = 0, n = raw.length;
    while (i < n - 1) {
      var picked = -1;
      if (this.segClear(raw[i].x, raw[i].z, raw[n - 1].x, raw[n - 1].z, cfg.directMinClearWu, cfg.heatAvoid)) {
        out.push(raw[n - 1]); break;
      }
      for (var ti = 0; ti < ths.length && picked < 0; ti++) {
        var th = ths[ti];
        for (var j = n - 1; j > i + 1; j--) {
          if (this.segClear(raw[i].x, raw[i].z, raw[j].x, raw[j].z, th, cfg.heatAvoid)) { picked = j; break; }
        }
      }
      if (picked < 0) picked = Math.min(n - 1, i + 1);
      out.push(raw[picked]); i = picked;
    }
    return out;
  };
  /* 2′ 코너 라운딩: 2차 베지어 필렛 (열린 셀·안전 여유 검증, 실패 시 반지름 축소) */
  Instance.prototype._roundCorners = function (pts) {
    var cfg = this.cfg, m = this.map;
    if (pts.length < 3) return pts.slice();
    var res = [pts[0]];
    var minTurn = Math.cos(cfg.cornerMinTurnDeg * Math.PI / 180);
    for (var i = 1; i < pts.length - 1; i++) {
      var prev = pts[i - 1], cur = pts[i], next = pts[i + 1];
      var v1x = cur.x - prev.x, v1z = cur.z - prev.z, d1 = dist2(v1x, v1z);
      var v2x = next.x - cur.x, v2z = next.z - cur.z, d2 = dist2(v2x, v2z);
      if (d1 < 1e-4 || d2 < 1e-4) { res.push(cur); continue; }
      var cosA = (v1x * v2x + v1z * v2z) / (d1 * d2);
      if (cosA > minTurn) { res.push(cur); continue; }   /* 거의 직선 */
      var u1x = v1x / d1, u1z = v1z / d1, u2x = v2x / d2, u2z = v2z / d2;
      var r = Math.min(cfg.cornerRadiusWu, d1 * 0.45, d2 * 0.45);
      var ok = false;
      for (var att = 0; att < 3 && !ok; att++, r *= 0.5) {
        var p0x = cur.x - u1x * r, p0z = cur.z - u1z * r;
        var p2x = cur.x + u2x * r, p2z = cur.z + u2z * r;
        var samples = []; var valid = true;
        var K = Math.max(3, cfg.cornerSamples);
        for (var s = 1; s < K; s++) {
          var t = s / K, mt = 1 - t;
          var bx = mt * mt * p0x + 2 * mt * t * cur.x + t * t * p2x;
          var bz = mt * mt * p0z + 2 * mt * t * cur.z + t * t * p2z;
          var c = this.cellOf(bx, bz), idx = c.j * m.w + c.i;
          if (!m.open[idx] || m.clr[idx] * m.cellMin < 0.12 || this.heat[idx] >= cfg.heatAvoid * 1.5) { valid = false; break; }
          samples.push({ x: bx, z: bz });
        }
        if (valid) {
          var c1 = this.cellOf(p0x, p0z), ok0 = m.open[c1.j * m.w + c1.i];
          var c2 = this.cellOf(p2x, p2z), ok2 = m.open[c2.j * m.w + c2.i];
          if (ok0 && ok2) {
            res.push({ x: p0x, z: p0z });
            for (var q = 0; q < samples.length; q++) res.push(samples[q]);
            res.push({ x: p2x, z: p2z });
            ok = true;
          }
        }
      }
      if (!ok) res.push(cur);
    }
    res.push(pts[pts.length - 1]);
    /* 중복점 제거 */
    var out = [res[0]];
    for (var k = 1; k < res.length; k++) {
      if (dist2(res[k].x - out[out.length - 1].x, res[k].z - out[out.length - 1].z) > 1e-4) out.push(res[k]);
    }
    return out;
  };

  Instance.prototype.findPath = function (x0, z0, x1, z1, opts) {
    opts = opts || {};
    var m = this.map, cfg = this.cfg;
    if (!m) return { ok: false, reason: 'nomap', pts: null };
    this.stats.pathCalls++;
    var c0 = this.cellOf(x0, z0), c1 = this.cellOf(x1, z1);
    var s = this.nearestOpenCell(c0.i, c0.j, 8), g = this.nearestOpenCell(c1.i, c1.j, 8);
    if (!s || !g) return { ok: false, reason: 'blocked', pts: null };
    var sIdx = s.j * m.w + s.i, gIdx = g.j * m.w + g.i;
    if (m.comp[sIdx] !== m.comp[gIdx]) {
      return { ok: false, reason: 'isolated', isolated: true, pts: null, startCell: s, goalCell: g };
    }
    if (sIdx === gIdx) {
      return { ok: true, direct: true, pts: [{ x: x0, z: z0 }, { x: x1, z: z1 }], len: dist2(x1 - x0, z1 - z0), nRaw: 2, nOut: 2 };
    }
    var now = this.nowMs, key = sIdx + '>' + gIdx;
    var cached = this.pathCache[key];
    if (cached && !opts.bypassCache && now - cached.t <= cfg.cacheTtlMs && now >= cached.t &&
        (opts.narrowComp == null || opts.narrowComp === cached.nc)) {
      this.stats.pathCacheHits++;
      return cached.res;
    }
    var res;
    /* 2′ 즉시 직선(LOS) — 넓은 길이면 플로우 없이 바로 */
    if (!opts.forceFlow && this.segClear(x0, z0, x1, z1, cfg.directMinClearWu, cfg.heatAvoid)) {
      var ptsD = this._roundCorners([{ x: x0, z: z0 }, { x: x1, z: z1 }]);
      res = { ok: true, direct: true, pts: ptsD, len: dist2(x1 - x0, z1 - z0), nRaw: 2, nOut: ptsD.length, goalCell: gIdx };
    } else {
      /* 8′ 공유 플로우 필드 (증분 Dijkstra · 300ms TTL) */
      var entry = this._ensureFlow(gIdx);
      var fresh = (entry.pages === 0);
      var settledBefore = entry.pos[sIdx] === -2;
      var okFlow = this._runFlow(entry, [sIdx], opts.narrowComp != null ? opts.narrowComp : this.partyNarrowComp);
      if (!okFlow || entry.next[sIdx] === -1 && sIdx !== gIdx) {
        if (entry.next[sIdx] === -1 && sIdx !== gIdx) { res = { ok: false, reason: 'nopath', pts: null, goalCell: gIdx }; }
      }
      if (settledBefore) this.stats.flowHits++; else if (!fresh) this.stats.flowContinued++;
      if (!res) {
        var cells = [sIdx], cur = sIdx, guard = 0, okPath = true;
        while (cur !== gIdx && guard++ < m.n) {
          var nx = entry.next[cur];
          if (nx < 0) { okPath = false; break; }
          cells.push(nx); cur = nx;
          if (cells.length > 20000) { okPath = false; break; }
        }
        if (!okPath) res = { ok: false, reason: 'nopath', pts: null, goalCell: gIdx };
        else {
          var raw = [{ x: x0, z: z0 }];
          for (var k = 1; k < cells.length - 1; k++) {
            var ci = cells[k] % m.w, cj = (cells[k] - ci) / m.w;
            raw.push(this.worldOf(ci, cj));
          }
          raw.push({ x: x1, z: z1 });
          var tS = nowDefault();
          var pts = this._simplify(raw);
          pts = this._roundCorners(pts);
          this.stats.simplifyMs = +(this.stats.simplifyMs + (nowDefault() - tS)).toFixed(3);
          /* 경로 비용·좁은 틈 통과 횟수 기록 (13′ 검증용) */
          var costSum = 0, narrowHits = 0;
          for (var q2 = 1; q2 < cells.length; q2++) {
            costSum += this.costAt(cells[q2], opts.narrowComp != null ? opts.narrowComp : this.partyNarrowComp);
            if (m.narrow[cells[q2]]) narrowHits++;
          }
          res = { ok: true, direct: false, pts: pts, len: this._pathLen(pts), nRaw: raw.length, nOut: pts.length,
                  cells: cells.length, narrowCellsPassed: narrowHits, costSum: +costSum.toFixed(2), goalCell: gIdx };
        }
      }
    }
    this.pathCache[key] = { t: now, res: res, nc: opts.narrowComp != null ? opts.narrowComp : this.partyNarrowComp };
    if (res.ok && res.narrowCellsPassed > 0 && this.stats) this.stats.narrowPasses += res.narrowCellsPassed;
    return res;
  };
  Instance.prototype._pathLen = function (pts) {
    var L = 0; for (var i = 1; i < pts.length; i++) L += dist2(pts[i].x - pts[i - 1].x, pts[i].z - pts[i - 1].z);
    return +L.toFixed(3);
  };

  /* ═════════════════════ 3′ 도달 불가 타겟 차등 스킵 (4s / 20s) ═════════════════════ */
  Instance.prototype.isBlacklisted = function (id) {
    var b = this.blacklist[id];
    return !!(b && b.until > this.clock);
  };
  Instance.prototype.blacklistTarget = function (id, isolated, reason) {
    var cfg = this.cfg;
    var dur = isolated ? cfg.skipIsolatedSec : cfg.skipTransientSec;
    this.blacklist[id] = { until: this.clock + dur, dur: dur, isolated: !!isolated, reason: reason || (isolated ? 'isolated' : 'transient'), seq: this._blackSeq++ };
    if (isolated) this.stats.blacklistIsolated++; else this.stats.blacklistTransient++;
    return this.blacklist[id];
  };
  Instance.prototype.isReachable = function (x0, z0, x1, z1) {
    var m = this.map, c0 = this.cellOf(x0, z0), c1 = this.cellOf(x1, z1);
    var s = this.nearestOpenCell(c0.i, c0.j, 8), g = this.nearestOpenCell(c1.i, c1.j, 8);
    if (!s || !g) return false;
    return m.comp[s.j * m.w + s.i] === m.comp[g.j * m.w + g.i];
  };

  /* ═════════════════════ 9′ TTK 최적 타겟팅 ═════════════════════ */
  Instance.prototype.pickTarget = function (unit, ctx, assignedCounts, excludeIds) {
    var cfg = this.cfg, en = ctx.enemies || [], best = null, mode = this.mode;
    var ux = unit.x, uz = unit.z, spd = Math.max(0.2, unit.speed || 1.28), dps = Math.max(0.2, unit.dps || 10);
    var wSum = 0;
    for (var i = 0; i < en.length; i++) {
      var e = en[i];
      if (e.dying || e.hp <= 0) continue;
      if (excludeIds && excludeIds[e.id]) continue;
      if (this.isBlacklisted(e.id)) continue;
      if (!this.isReachable(ux, uz, e.x, e.z)) {
        /* 완전 고립 → 20s 블랙리스트 (3′) */
        this.blacklistTarget(e.id, true, 'isolated');
        continue;
      }
      var dx = e.x - ux, dz = e.z - uz, d = dist2(dx, dz);
      var hpFrac = e.hpMax > 0 ? clamp(e.hp / e.hpMax, 0, 1) : 1;
      var ttk = e.hp / dps + d / spd;
      var reward = (e.rewardLumen || 0) * cfg.rewardLumenW + (e.rewardExp || 0) * cfg.rewardExpW + 1;
      var score = reward / (ttk + cfg.ttkConst);
      if (hpFrac <= cfg.finishHpFrac) score *= (1 + cfg.finishBonus);              /* 막타 가치 */
      if (e.invulnerable) score *= 0.35;
      if (e.boss || e.elite) {
        /* 위험도 낮은 고효율 우선 — 원거리/힐러는 보스 근접 시 감점 */
        if ((unit.role === 'ranged' || unit.role === 'healer') && d < 2.2) score *= (1 - cfg.dangerRolePenalty);
        if (unit.role === 'tank') score *= 1.25;
      }
      var overlapPen = 0;
      if (mode === 'free') {
        var ac = assignedCounts ? (assignedCounts[e.id] || 0) : 0;
        if (ac > 0) { overlapPen = Math.min(0.9, cfg.freeOverlapPenalty * ac); score *= (1 - overlapPen); }
        if (unit.targetId && unit.targetId === e.id) score *= 1.25;   /* 타겟 고착(히스테리시스) — 목적지 깜빡임 방지 */
        /* 내가 다른 동료보다 더 멀면 살짝 양보 */
        var others = (ctx.units || []);
        for (var q = 0; q < others.length; q++) {
          var o = others[q];
          if (o.id === unit.id || o.hp <= 0) continue;
          if (o.targetId === e.id) {
            var od = dist2(o.x - e.x, o.z - e.z);
            if (od + 0.15 < d) score *= (1 - cfg.freeNearestExtra);
          }
        }
      }
      var cand = { enemyId: e.id, score: +score.toFixed(4), ttk: +ttk.toFixed(3), d: +d.toFixed(3), hpFrac: +hpFrac.toFixed(3),
                   reward: +reward.toFixed(2), overlapPen: +overlapPen.toFixed(3), enemy: e };
      if (!best || cand.score > best.score) best = cand;
    }
    if (best) this.stats.targetPicks++;
    return best;
  };

  /* ═════════════════════ 10′ 스마트 스킬 연계·낭비 방지 ═════════════════════ */
  Instance.prototype.decideSkill = function (unit, ctx, target) {
    var cfg = this.cfg, res = { type: 'basic', targetId: target ? target.id : null, center: null, reason: 'basic' };
    if (!target) return res;
    var en = ctx.enemies || [], i;
    var sk = unit.skill || {};
    var canAoe = sk.aoeReady !== false && sk.aoe !== false;
    var canUlt = sk.ultReady !== false && sk.ult !== false;
    if (!canAoe && !canUlt) { res.reason = 'cooldown'; return res; }
    var hpFrac = target.hpMax > 0 ? target.hp / target.hpMax : 0;
    /* 광역 우선: 3마리+ 밀집 시에만 — 최적 중심 탐색 */
    var aoeSavedReason = null;
    if (canAoe) {
      var bestC = null, bestN = 0, r = cfg.aoeRadiusWu;
      for (i = 0; i < en.length; i++) {
        var e = en[i]; if (e.dying || e.hp <= 0) continue;
        var cnt = 0;
        for (var j = 0; j < en.length; j++) {
          var o = en[j]; if (o.dying || o.hp <= 0) continue;
          if (dist2(o.x - e.x, o.z - e.z) <= r) cnt++;
        }
        if (cnt > bestN) { bestN = cnt; bestC = { x: e.x, z: e.z }; }
      }
      if (bestN >= cfg.aoeMinTargets) {
        this.stats.skillAoe++;
        return { type: 'aoe', targetId: target.id, center: bestC, count: bestN, reason: 'cluster_' + bestN };
      }
      aoeSavedReason = 'aoe_saved(' + bestN + '<' + cfg.aoeMinTargets + ')';
    }
    /* 궁극기 낭비 방지: 무적/죽기 직전/딸피(오버킬) → 절약 */
    if (canUlt) {
      var ultWaste = target.invulnerable || target.dying || (target.hp <= 0) || hpFrac <= cfg.ultSaveHpFrac;
      var ultWorth = target.boss || target.elite || hpFrac >= cfg.ultMinHpAbsFrac ||
                      ((ctx.enemies || []).length >= 2) || unit.role === 'ranged';
      if (!ultWaste && ultWorth) {
        this.stats.skillUlt++;
        return { type: 'ult', targetId: target.id, center: null, reason: target.boss ? 'boss_burst' : (hpFrac < 0.5 ? 'finish_burst' : 'burst') };
      }
      if (ultWaste) { this.stats.skillSaves++; res.reason = target.invulnerable ? 'ult_saved_invulnerable' : 'ult_saved_lowhp'; }
      else if (aoeSavedReason) res.reason = aoeSavedReason;
    } else if (aoeSavedReason) { res.reason = aoeSavedReason; }
    return res;
  };

  /* ═════════════════════ 11′+12′ 역할별 자동 포메이션 · 동적 대형 ═════════════════════ */
  Instance.prototype._slotIndex = function (unit, ctx) {
    /* 같은 역할 순번 (ranged 2명이면 0,1) */
    var us = ctx.units || [], k = 0;
    for (var i = 0; i < us.length; i++) {
      if (us[i].id === unit.id) return k;
      if (us[i].role === unit.role && us[i].hp > 0) k++;
    }
    return 0;
  };
  Instance.prototype._lineShade = function (ax, az, bx, bz) {
    var m = this.map; if (!m.shade) return 0;
    var dx = bx - ax, dz = bz - az, len = dist2(dx, dz);
    if (len < 1e-4) return 0;
    var n = Math.max(3, Math.min(16, Math.ceil(len / (m.cellMin * 1.2))));
    var sum = 0, cnt = 0;
    for (var k = 1; k <= n; k++) {
      var t = k / n, x = ax + dx * t, z = az + dz * t;
      var c = this.cellOf(x, z), idx = c.j * m.w + c.i;
      sum += m.shade[idx]; cnt++;
    }
    return cnt ? (sum / cnt) / 9 : 0;
  };
  Instance.prototype._updateFormationType = function (ctx) {
    var cfg = this.cfg, us = (ctx.units || []), cx = 0, cz = 0, n = 0, i, widthAcc = 0;
    var leader = null;
    for (i = 0; i < us.length; i++) {
      if (us[i].hp <= 0) continue;
      cx += us[i].x; cz += us[i].z; n++;
      if (us[i].isLeader) leader = us[i];
    }
    if (!n) return this.fstate.type;
    cx /= n; cz /= n;
    /* 파티 주변 자유 폭 = 2 × min(센트로이드 여유, 리더 여유) — 다리·계단 입구처럼 리더가 좁은 구간에 들어서면 즉시 포착 */
    var wC = this.clrWuAt(cx, cz), wL = leader ? this.clrWuAt(leader.x, leader.z) : wC;
    var width = 2 * Math.min(wC, wL);
    var want = width < cfg.narrowWidthWu ? 'column' : 'fan';
    var fs = this.fstate;
    if (want === fs.type) { fs.pending = null; return fs.type; }
    if (fs.pending !== want) { fs.pending = want; fs.pendingSince = this.clock; return fs.type; }
    if (this.clock - fs.pendingSince >= cfg.formationHysteresisSec - 1e-9) {
      fs.type = want; fs.lastSwitchAt = this.clock; fs.switches++; fs.pending = null;
      this.stats.formationSwitches++;
    }
    return fs.type;
  };
  /* 11′ 역할별 슬롯 계산 (탱커 선진입 / 원거리 부채꼴 / 힐러 중앙 · X-ray 가림 사선) */
  Instance.prototype.desiredPosition = function (unit, ctx, target, formationType) {
    var cfg = this.cfg, m = this.map;
    var us = ctx.units || [], i;
    var cx = 0, cz = 0, n = 0, leader = null;
    for (i = 0; i < us.length; i++) {
      if (us[i].hp <= 0) continue;
      cx += us[i].x; cz += us[i].z; n++;
      if (us[i].isLeader) leader = us[i];
    }
    if (!n) { cx = unit.x; cz = unit.z; n = 1; }
    cx /= n; cz /= n;
    var tx = target.x, tz = target.z;
    var fx = tx - cx, fz = tz - cz, fl = dist2(fx, fz);
    if (fl < 1e-4) { fx = tx - unit.x; fz = tz - unit.z; fl = dist2(fx, fz) || 1; }
    fx /= fl; fz /= fl;
    var rx = -fz, rz = fx;   /* 오른쪽 수직 */
    var role = unit.role || 'melee';
    var idx = this._slotIndex(unit, ctx);
    var ft = formationType || this.fstate.type;
    var px, pz, slotName;

    if (ft === 'column') {
      /* 12′ 좁은 길: 1열 종대 — 탱커/리더 선두, 뒤로 slotSpacing */
      var order = { tank: 0, leader: 0, melee: 1, ranged: 2, healer: 3 };
      var rank = order[role] != null ? order[role] : 1;
      if (role === 'ranged') rank = 2 + idx;
      if (role === 'melee') rank = 1 + idx * 0.5;
      var stop = Math.max(0.45, unit.range ? Math.min(unit.range, 0.65) : 0.55);
      var back = stop + rank * cfg.slotSpacingWu;
      px = tx - fx * back; pz = tz - fz * back; slotName = 'column_' + role + rank;
    } else if (role === 'tank') {
      px = tx - fx * cfg.tankLeadWu; pz = tz - fz * cfg.tankLeadWu; slotName = 'tank_front';
    } else if (role === 'melee') {
      var ang = (idx % 2 === 0 ? 1 : -1) * cfg.meleeFlankDeg * Math.PI / 180;
      var ca = Math.cos(ang), sa = Math.sin(ang);
      var vx = -fx * ca + rx * sa, vz = -fz * ca + rz * sa;
      px = tx + vx * cfg.meleeFlankWu; pz = tz + vz * cfg.meleeFlankWu; slotName = 'melee_flank';
    } else if (role === 'ranged') {
      var angs = cfg.rangedArcDeg, deg = angs[idx % angs.length], ra = deg * Math.PI / 180, rr = cfg.rangedArcRadiusWu;
      var cv = Math.cos(ra), sv = Math.sin(ra);
      px = tx + (-fx * cv + rx * sv) * rr; pz = tz + (-fz * cv + rz * sv) * rr; slotName = 'ranged_arc' + deg;
    } else if (role === 'healer') {
      /* 힐러 중앙: 파티 센트로이드 뒤쪽 + 사거리 유지 */
      var hd = Math.min(cfg.healerBackWu, Math.max(cfg.healerCenterWu, unit.range ? unit.range * 0.8 : 2.4));
      px = tx - fx * hd; pz = tz - fz * hd;
      /* 너무 멀면 센트로이드 쪽으로 */
      var dxs = px - cx, dzs = pz - cz, ds = dist2(dxs, dzs);
      if (ds > cfg.healerCenterWu + 1.6) { var k2 = (cfg.healerCenterWu + 1.6) / ds; px = cx + dxs * k2; pz = cz + dzs * k2; }
      slotName = 'healer_center';
    } else {
      px = tx - fx * 0.6; pz = tz - fz * 0.6; slotName = 'melee';
    }

    /* 후보 검증: 열린 셀 + 위험장 회피 + X-ray 가림 사선 최소화
       · 기본 슬롯 라인이 shadeLineMax 이하이면 각도 유지(부채꼴 산개 보존)
       · 가려지면 ±shadeRotStepDeg 씩 회전해 가장 덜 가린 사선 선택 */
    var baseAng = Math.atan2(pz - tz, px - tx), rad = dist2(px - tx, pz - tz);
    var best = null, bs = -1e18;
    var baseShade = this._lineShade(px, pz, tx, tz);
    var tries = baseShade > cfg.shadeLineMax ? cfg.shadeRotTries : 0;
    for (var t = 0; t <= tries; t++) {
      var offs = (t === 0) ? [0] : [t * cfg.shadeRotStepDeg * Math.PI / 180, -t * cfg.shadeRotStepDeg * Math.PI / 180];
      for (var q = 0; q < offs.length; q++) {
        var a2 = baseAng + offs[q];
        var cx2 = tx + Math.cos(a2) * rad, cz2 = tz + Math.sin(a2) * rad;
        var c = this.cellOf(cx2, cz2), idxc = c.j * m.w + c.i;
        if (!m.open[idxc]) continue;
        var sc = 0;
        sc -= this.dangerAt(cx2, cz2) * 3.0;
        if (this.hazards_in(ctx, cx2, cz2)) sc -= 8;
        sc += Math.min(m.clr[idxc] * m.cellMin, 1.0) * 0.5;
        sc -= this._lineShade(cx2, cz2, tx, tz) * 2.5;   /* X-ray 가림 없는 사선 */
        sc -= t * 0.20;                                   /* 원래 슬롯 각도 선호 */
        if (sc > bs) { bs = sc; best = { x: cx2, z: cz2, shade: this._lineShade(cx2, cz2, tx, tz), rotT: t }; }
      }
    }
    if (!best) {
      var nw = this.nearestOpenWorld(px, pz);
      best = { x: nw.x, z: nw.z, shade: 0, rotT: -1, fallback: true };
    }
    /* 4′ Soft Separation 적용 (전투 중 약하게) */
    best.x = clamp(best.x, m.originX + m.cellW * 0.5, m.originX + m.spanX - m.cellW * 0.5);
    best.z = clamp(best.z, m.originZ + m.cellZ * 0.5, m.originZ + m.spanZ - m.cellZ * 0.5);
    best.slot = slotName; best.formation = ft;
    return best;
  };

  /* ═════════════════════ 4′ Soft Separation ═════════════════════ */
  Instance.prototype.separationVector = function (unit, ctx, moving, inNarrow) {
    var cfg = this.cfg, us = ctx.units || [], sx = 0, sz = 0;
    var strength = moving ? (inNarrow ? cfg.sepDoor : cfg.sepMove) : cfg.sepCombat;
    if (unit.attacking && !moving) strength = cfg.sepCombat;
    var R = cfg.sepRadiusWu;
    for (var i = 0; i < us.length; i++) {
      var o = us[i]; if (o.id === unit.id || o.hp <= 0) continue;
      var dx = unit.x - o.x, dz = unit.z - o.z, d = dist2(dx, dz);
      if (d >= R) continue;
      if (d < 1e-4) { dx = (i % 2 ? 1 : -1) * 0.01; dz = 0.01; d = 0.014; }
      var w = (1 - d / R) * strength;
      sx += (dx / d) * w; sz += (dz / d) * w;
    }
    var mag = dist2(sx, sz);
    if (mag > cfg.sepMaxOffsetWu) { sx = sx / mag * cfg.sepMaxOffsetWu; sz = sz / mag * cfg.sepMaxOffsetWu; mag = cfg.sepMaxOffsetWu; }
    return { x: sx, z: sz, mag: mag, strength: strength };
  };

  /* ═════════════════════ 6′ 스마트 후퇴 · Greedy 루팅 ═════════════════════ */
  Instance.prototype.isCrisis = function (unit, ctx) {
    var cfg = this.cfg;
    var hpF = unit.hpMax > 0 ? unit.hp / unit.hpMax : 1;
    if (hpF <= cfg.retreatHpFrac) return 'low_hp';
    if (unit.potionReady === false && unit.potions === 0 && hpF <= cfg.retreatPotlessHpFrac) return 'no_potion';
    if (unit.role === 'healer' && unit.mpMax > 0 && unit.mp / unit.mpMax < cfg.healMpMinFrac) return 'healer_mp';
    /* 위기 예측: 들어오는 dps 추정 → 사망까지 남은 시간 < 2.5s */
    var en = ctx.enemies || [], inDps = 0;
    for (var i = 0; i < en.length; i++) {
      var e = en[i]; if (e.dying || e.hp <= 0) continue;
      var d = dist2(e.x - unit.x, e.z - unit.z);
      if (d <= (e.attackRange || 1.2) + 0.5) inDps += (e.dps || 6) * (e.boss ? 1.6 : 1);
    }
    if (inDps > 0) {
      var ttd = unit.hp / inDps;
      if (ttd < cfg.retreatPredictSec && (unit.potions === 0 || unit.potionReady === false) && hpF <= cfg.retreatPredictHpFrac) return 'predict_die';
    }
    return null;
  };
  Instance.prototype.chooseSafePoint = function (unit, ctx, fromX, fromZ, urgent) {
    var best = null, bs = -1e18, cfg = this.cfg;
    var cx = 0, cz = 0, n = 0, us = ctx.units || [];
    for (var i = 0; i < us.length; i++) { if (us[i].hp > 0) { cx += us[i].x; cz += us[i].z; n++; } }
    if (!n) { cx = fromX; cz = fromZ; } else { cx /= n; cz /= n; }
    var startR = urgent ? 3.6 : 2.0;
    for (var rr = startR; rr <= cfg.retreatSafeRadiusWu + 0.01; rr += 1.5) {
      for (var k = 0; k < 20; k++) {
        var a = k * Math.PI * 2 / 20;
        var px = fromX + Math.cos(a) * rr, pz = fromZ + Math.sin(a) * rr;
        if (!this.isOpenAt(px, pz)) continue;
        var sc = this.scorePoint(px, pz, ctx, { dangerW: 4, clearW: 0.7, enemies: true, enemyW: urgent ? 1.5 : 1.3, enemyCap: urgent ? 10 : 9,
                                               fromX: fromX, fromZ: fromZ, fromW: urgent ? 0.07 : 0.25 });
        sc -= dist2(px - cx, pz - cz) * (urgent ? 0.03 : 0.08);   /* 파티에서 너무 멀리 도망치지 않음 */
        if (sc > bs) { bs = sc; best = { x: px, z: pz, score: +sc.toFixed(2) }; }
      }
    }
    if (!best) { var nw = this.nearestOpenWorld(fromX, fromZ); best = { x: nw.x, z: nw.z, score: 0, fallback: true }; }
    return best;
  };
  Instance.prototype.pickLoot = function (unit, ctx) {
    var cfg = this.cfg, lt = ctx.loot || [], best = null, bd = 1e9;
    for (var i = 0; i < lt.length; i++) {
      var l = lt[i];
      if (l.taken) continue;
      if (this.isBlacklisted('loot:' + l.id)) continue;
      var d = dist2(l.x - unit.x, l.z - unit.z);
      if (d > cfg.lootRadiusWu) continue;
      if (!this.isReachable(unit.x, unit.z, l.x, l.z)) { this.blacklistTarget('loot:' + l.id, true, 'loot_isolated'); continue; }
      /* Greedy: 가장 가까운 드랍부터 */
      if (d < bd) { bd = d; best = { loot: l, d: d }; }
    }
    return best;
  };

  /* ═════════════════════ 15′ AI Director ═════════════════════ */
  Instance.prototype._dirBucket = function (sec) {
    var d = this.director, b = d.buckets[sec];
    if (!b) { b = { sec: sec, lumen: 0, exp: 0, potions: 0, damage: 0, dangerT: 0, deaths: 0, samples: 0 }; d.buckets[sec] = b; }
    return b;
  };
  Instance.prototype._directorUpdate = function (ctx, dt, decisions) {
    var d = this.director, sec = Math.floor(this.clock), b = this._dirBucket(sec);
    d.elapsed += dt;
    /* 킬/획득: 이전에 살아있던 적이 사라지거나 dying → 1회 크레딧 */
    var en = ctx.enemies || [], i, seenNow = {};
    for (i = 0; i < en.length; i++) {
      var e = en[i];
      if (!this._seenEnemies[e.id]) this._seenEnemies[e.id] = { rewardLumen: e.rewardLumen || 0, rewardExp: e.rewardExp || 0 };
      if (!e.dying && e.hp > 0) seenNow[e.id] = 1;
      else if (!this._credited[e.id]) {
        this._credited[e.id] = 1;
        var rl = e.rewardLumen || 0, rx = e.rewardExp || 0;
        b.lumen += rl; b.exp += rx; d.totalLumen += rl; d.totalExp += rx;
      }
    }
    for (var id in this._seenEnemies) {
      if (!this._credited[id] && !seenNow[id] && this._seenEnemies[id]) {
        this._credited[id] = 1;
        var rl2 = this._seenEnemies[id].rewardLumen, rx2 = this._seenEnemies[id].rewardExp;
        b.lumen += rl2; b.exp += rx2; d.totalLumen += rl2; d.totalExp += rx2;
      }
    }
    /* 피해·사망·물약·위험 노출 */
    var us = ctx.units || [];
    for (i = 0; i < us.length; i++) {
      var u = us[i], lh = this._lastHp[u.id];
      if (lh != null) {
        if (lh > u.hp && u.hp > 0) b.damage += (lh - u.hp);
        if (lh > 0 && u.hp <= 0) { b.deaths++; d.totalDeaths++; }
      }
      this._lastHp[u.id] = u.hp;
      if (u.hp > 0) b.dangerT += this.dangerAt(u.x, u.z) * dt;
      b.samples++;
    }
    if (decisions) {
      for (var k in decisions) {
        if (decisions[k] && decisions[k].usePotion) { b.potions++; d.totalPotions++; }
      }
    }
  };
  Instance.prototype.directorReport = function (ctx) {
    var cfg = this.cfg, d = this.director;
    var span = Math.max(1, Math.min(d.elapsed, d.windowSec));
    var secNow = Math.floor(this.clock), from = secNow - Math.ceil(span) + 1;
    var sum = { lumen: 0, exp: 0, potions: 0, damage: 0, dangerT: 0, deaths: 0, samples: 0 };
    for (var s = from; s <= secNow; s++) {
      var b = d.buckets[s]; if (!b) continue;
      for (var k in sum) sum[k] += (b[k] || 0);
    }
    var perMin = 60 / span;
    var lumenPerMin = sum.lumen * perMin, expPerMin = sum.exp * perMin;
    var potionsPerMin = sum.potions * perMin;
    var dangerAvg = sum.samples ? sum.dangerT / sum.samples : 0;
    var us = (ctx && ctx.units) || [], hpMin = 1, i;
    for (i = 0; i < us.length; i++) { if (us[i].hpMax > 0) hpMin = Math.min(hpMin, us[i].hp / us[i].hpMax); }
    var risk = clamp(dangerAvg * 0.9 + sum.deaths * 3 + potionsPerMin / 12 + (hpMin < cfg.retreatHpFrac ? 0.4 : 0) + sum.damage / Math.max(1, span) / 60, 0, 2);
    var efficiency = (lumenPerMin * 0.5 + expPerMin * 0.5);   /* 분당 가중 획득 점수 */
    var action = 'hold', reason = 'stable';
    var hpCrisis = hpMin < cfg.retreatHpFrac;
    if (risk >= cfg.directorRiskMax && (sum.deaths > 0 || potionsPerMin >= cfg.directorPotionPerMin || hpCrisis || dangerAvg > 0.6)) {
      action = 'retreat_to_safe';
      reason = sum.deaths > 0 ? 'deaths_' + sum.deaths : (hpCrisis ? 'hp_crisis' : (potionsPerMin >= cfg.directorPotionPerMin ? 'potion_drain' : 'danger_high'));
    } else if (efficiency >= cfg.directorPushScore && risk < cfg.directorRiskMax * 0.8) {
      action = 'push'; reason = 'high_efficiency';
    }
    var sug = null;
    if (ctx && ctx.zones && ctx.zones.length) {
      var bestZone = null, bs = -1e18;
      for (i = 0; i < ctx.zones.length; i++) {
        var z = ctx.zones[i];
        var zl = z.lumenPerHour != null ? z.lumenPerHour : (lumenPerMin * 60 * (z.lumenMul || 1));
        var ze = z.expPerHour != null ? z.expPerHour : (expPerMin * 60 * (z.expMul || 1));
        var zr = (z.risk || 0) + (z.safe ? 0 : risk * 0.2);
        var sc = (zl * 0.5 + ze * 0.5) / (1 + zr * 5);
        if (action === 'retreat_to_safe' && z.safe) sc += 1e6;
        if (sc > bs) { bs = sc; bestZone = z; }
      }
      if (bestZone && (action !== 'hold' || bestZone.id !== ctx.zoneId)) {
        sug = { toZone: bestZone.id, toName: bestZone.name || bestZone.id, x: bestZone.x, z: bestZone.z, reason: action, score: +bs.toFixed(2) };
      }
    } else if (action === 'retreat_to_safe') {
      sug = { toZone: 'safe', toName: '안전 구역', reason: 'retreat' };
    }
    var rep = {
      elapsedSec: +d.elapsed.toFixed(1), windowSec: span,
      lumenPerMin: +lumenPerMin.toFixed(1), expPerMin: +expPerMin.toFixed(1),
      lumenPerHour: +(lumenPerMin * 60).toFixed(0), expPerHour: +(expPerMin * 60).toFixed(0),
      potionsPerMin: +potionsPerMin.toFixed(2), potionsPerHour: +(potionsPerMin * 60).toFixed(1),
      damagePerMin: +(sum.damage * perMin).toFixed(1), deaths: sum.deaths, dangerAvg: +dangerAvg.toFixed(3),
      risk: +risk.toFixed(3), efficiency: +efficiency.toFixed(3), hpMin: +hpMin.toFixed(2),
      action: action, reason: reason, suggestion: sug
    };
    d.lastReport = rep;
    if (d.lastAction !== action) {
      d.lastAction = action;
      for (var c = 0; c < d.callbacks.length; c++) { try { d.callbacks[c](rep); } catch (e) {} }
    }
    return rep;
  };
  Instance.prototype.directorReset = function () {
    var d = this.director;
    d.buckets = {}; d.elapsed = 0; d.totalLumen = 0; d.totalExp = 0; d.totalDeaths = 0; d.totalPotions = 0;
    d.lastAction = 'hold'; d.lastReport = null;
    this._seenEnemies = {}; this._credited = {}; this._lastHp = {}; this._lastPotions = {};
  };

  /* ═════════════════════ 모드 ═════════════════════ */
  Instance.prototype.setMode = function (mode) {
    if (mode !== 'focus' && mode !== 'free') return false;
    this.mode = mode;
    return true;
  };
  Instance.prototype.getMode = function () { return this.mode; };
  Instance.prototype.setAutoOn = function (on) { this.autoOn = !!on; return this.autoOn; };

  /* ═════════════════════ 유닛 상태 헬퍼 ═════════════════════ */
  Instance.prototype._ust = function (id) {
    var u = this.units[id];
    if (!u) {
      u = this.units[id] = {
        id: id, path: null, idx: 0, goalX: null, goalZ: null, goalKey: null, forcePath: false,
        targetId: null, retreating: false, retreatReason: null, safePt: null, safeT: -1e9, retreatSince: 0,
        lootId: null, attackT: 0, lastX: null, lastZ: null, lastAction: null,
        wd: { hist: [], stuckT: 0, stage: 0, episodes: 0, steerSide: 1 }, stuckEvents: 0,
        reachedGoalT: 0, lastTargetChange: 0
      };
    }
    return u;
  };
  Instance.prototype._goTo = function (st, unit, destX, destZ, goalKey, ctx, opts) {
    /* 경로 유지/재계산 + 웨이포인트 반환. 8′ 캐시·플로우 공유 */
    var cfg = this.cfg, m = this.map;
    var need = false;
    if (!st.path || st.goalKey !== goalKey) need = true;
    else if (st.goalX != null && dist2(st.goalX - destX, st.goalZ - destZ) > 0.5) need = true;
    else if (st.forcePath) need = true;
    else {
      /* 현재 경로에서 크게 벗어났으면 재계산 */
      var wpt = st.path[Math.min(st.idx, st.path.length - 1)];
      if (dist2(wpt.x - unit.x, wpt.z - unit.z) > 3.0) need = true;
    }
    if (need) {
      var r = this.findPath(unit.x, unit.z, destX, destZ, { forceFlow: !!(opts && opts.forceFlow), bypassCache: !!(st.forcePath || (opts && opts.bypassCache)) });
      if (r.ok) {
        st.path = r.pts; st.idx = 1; st.goalX = destX; st.goalZ = destZ; st.goalKey = goalKey;
        if (r.pts.length < 2) st.idx = 0;
      } else {
        /* 경로 없음 — 직선 폴백(엔진 clamp 가 벽을 막음), 고립이면 호출부에서 스킵 */
        st.path = [{ x: unit.x, z: unit.z }, { x: destX, z: destZ }]; st.idx = 1;
        st.goalX = destX; st.goalZ = destZ; st.goalKey = goalKey;
      }
      st.forcePath = false;
    }
    /* 웨이포인트 도착 판정 */
    var arriveR = Math.max(0.05, (unit.speed || 1.28) * (opts && opts.dt || 0.033) * 1.5 + 0.03);
    while (st.idx < st.path.length && dist2(st.path[st.idx].x - unit.x, st.path[st.idx].z - unit.z) <= arriveR) st.idx++;
    if (st.idx >= st.path.length) return { x: st.path[st.path.length - 1].x, z: st.path[st.path.length - 1].z, arrived: true, path: st.path };
    return { x: st.path[st.idx].x, z: st.path[st.idx].z, arrived: false, path: st.path };
  };

  /* ═════════════════════ 메인 틱 ═════════════════════ */
  Instance.prototype.step = function (ctx, dt) {
    var cfg = this.cfg, m = this.map, i, k;
    if (!m) return { ok: false, error: 'nomap', units: {} };
    ctx = ctx || {}; dt = (dt > 0 && dt < 1) ? dt : (1 / 30);
    var nowMs = (ctx.nowMs != null) ? ctx.nowMs : (this.nowMs + dt * 1000);
    if (nowMs < this.nowMs) nowMs = this.nowMs + dt * 1000;
    this.nowMs = nowMs;
    this.clock += dt;
    this._ctx = ctx;
    var res = { ok: true, mode: this.mode, autoOn: ctx.autoOn !== false && this.autoOn, units: {}, director: null, clock: +this.clock.toFixed(3) };
    if (ctx.autoOn === false || this.autoOn === false) {
      /* AUTO OFF/수동 — AI 완전 휴면 (엔진이 소유하는 상태를 절대 바꾸지 않음) */
      for (k in this.units) { this.units[k].wd.hist.length = 0; this.units[k].wd.stuckT = 0; this.units[k].wd.stage = 0; }
      res.idle = true;
      res.director = this.directorReport(ctx);
      return res;
    }
    var units = ctx.units || [], enemies = ctx.enemies || [];
    var hazards = ctx.hazards || [];

    /* 300ms 필드 증분 갱신 (밀집도·위험장) + 위험장 시그니처 변화 시 즉시 */
    var hsig = '';
    for (i = 0; i < hazards.length; i++) hsig += (hazards[i].id || 'h') + ':' + Math.round(hazards[i].x * 10) + ',' + Math.round(hazards[i].z * 10) + ',' + Math.round((hazards[i].fuse || 0) * 5) + ';';
    if (nowMs - this._lastFieldMs >= cfg.cacheTtlMs || hsig !== this._hazardSig || this._lastFieldMs < 0) {
      this.rebuildFields(ctx);
      this._lastFieldMs = nowMs;
      this._hazardSig = hsig;
      this._fieldVer = (this._fieldVer || 0) + 1;
    }
    this._updatePartyNarrow(ctx);
    this.decayHeat(dt);

    /* 유닛 컨텍스트 맵 & 리더 */
    var uMap = {}, leader = null;
    for (i = 0; i < units.length; i++) {
      uMap[units[i].id] = units[i];
      if (units[i].isLeader && units[i].hp > 0) leader = units[i];
    }
    if (!leader) for (i = 0; i < units.length; i++) if (units[i].hp > 0) { leader = units[i]; break; }
    /* 파티 센트로이드 (카이팅·후퇴 기준점) */
    var pcx = 0, pcz = 0, pcn = 0;
    for (i = 0; i < units.length; i++) if (units[i].hp > 0) { pcx += units[i].x; pcz += units[i].z; pcn++; }
    this._partyC = pcn ? { x: pcx / pcn, z: pcz / pcn } : { x: 0, z: 0 };

    /* ── 1단계: 위기 판정 & 후퇴 상태 갱신 (6′) ── */
    for (i = 0; i < units.length; i++) {
      var u = units[i], st = this._ust(u.id);
      if (u.hp <= 0) { st.retreating = false; continue; }
      if (st.retreating) {
        var hpF = u.hpMax > 0 ? u.hp / u.hpMax : 1;
        var stillCrisis = this.isCrisis(u, ctx);
        if (hpF >= cfg.returnHpFrac) { st.retreating = false; st.retreatReason = null; st.safePt = null; }
        else if (!stillCrisis && hpF >= cfg.retreatHpFrac + 0.05 && (this.clock - st.retreatSince) > 1.0) {
          /* 위기 해소 + 여유 회복되면 복귀 */
          if (hpF >= cfg.returnHpFrac - 0.1) { st.retreating = false; st.retreatReason = null; st.safePt = null; }
        }
      } else {
        var cr = this.isCrisis(u, ctx);
        if (cr) {
          st.retreating = true; st.retreatReason = cr; st.retreatSince = this.clock; st.safePt = null; st.safeT = -1e9;
          this.stats.retreats++;
        }
      }
    }

    /* ── 2단계: 타겟 배정 (9′ · focus=리더 점사 / free=겹침 감점 분산) ── */
    var decisions = {}, assigned = {}, targetOf = {};
    var anyEnemy = false;
    for (i = 0; i < enemies.length; i++) if (!enemies[i].dying && enemies[i].hp > 0) { anyEnemy = true; break; }
    var focusT = null;
    if (anyEnemy) {
      if (this.mode === 'focus') {
        if (ctx.partyFocusTargetId != null) focusT = ctx.partyFocusTargetId;
        else if (leader) {
          var lr = this.nearestEnemyRecord(enemies, leader);
          var lp = this.pickTarget(leader, ctx, null, null);
          focusT = lp ? lp.enemyId : (lr ? lr.id : null);
        }
        this.focusTargetId = focusT;
      }
      var order = units.slice().sort(function (a, b) {
        if (a.isLeader !== b.isLeader) return a.isLeader ? -1 : 1;
        return 0;
      });
      for (i = 0; i < order.length; i++) {
        var un = order[i];
        if (un.hp <= 0 || this._ust(un.id).retreating) continue;
        if (this.mode === 'focus' && focusT != null) {
          /* 점사: 리더 타겟이 유효(블랙리스트 아님·생존)하면 전원 동일 타겟 */
          var ft = null, fdead = true;
          for (var e2 = 0; e2 < enemies.length; e2++) if (enemies[e2].id === focusT) { ft = enemies[e2]; fdead = ft.dying || ft.hp <= 0; break; }
          if (ft && !fdead && !this.isBlacklisted(focusT)) { targetOf[un.id] = focusT; assigned[focusT] = (assigned[focusT] || 0) + 1; continue; }
          var pk0 = this.pickTarget(un, ctx, null, null);
          if (pk0) { targetOf[un.id] = pk0.enemyId; assigned[pk0.enemyId] = (assigned[pk0.enemyId] || 0) + 1; }
        } else {
          var pk = this.pickTarget(un, ctx, assigned, null);
          if (pk) { targetOf[un.id] = pk.enemyId; assigned[pk.enemyId] = (assigned[pk.enemyId] || 0) + 1; }
        }
      }
    }

    /* ── 3단계: 포메이션 대형 (12′) ── */
    var formationType = this._updateFormationType(ctx);

    /* ── 4단계: 유닛별 결정 ── */
    for (var ui = 0; ui < units.length; ui++) {
      var u2 = units[ui], st2 = this._ust(u2.id);
      var prevX = st2.lastX, prevZ = st2.lastZ;
      var out = { id: u2.id, action: 'hold', wp: null, targetId: null, skill: null, retreating: st2.retreating,
                  formation: formationType, snap: null, usePotion: false, danger: 0, stuckStage: st2.wd.stage };
      if (u2.hp <= 0) { out.action = 'dead'; res.units[u2.id] = out; st2.wd.hist.length = 0; st2.wd.stuckT = 0; st2.wd.stage = 0; st2.wd.inEpisode = false; st2.lastX = u2.x; st2.lastZ = u2.z; continue; }
      out.danger = +this.dangerAt(u2.x, u2.z).toFixed(2);
      var sepMoving = false, inNarrow = this.clrWuAt(u2.x, u2.z) <= cfg.narrowClearWu * 1.5;

      /* (a) 후퇴 중 (6′) */
      if (st2.retreating) {
        if (st2.retreatReason === 'low_hp' || st2.retreatReason === 'predict_die' || st2.retreatReason === 'no_potion') {
          if (u2.potionReady !== false && u2.potions !== 0 && (u2.hp / u2.hpMax) <= cfg.potionUseHpFrac) out.usePotion = true;
        }
        /* 최근접 적 */
        var nearE0 = null, neD = 1e9;
        for (var qe0 = 0; qe0 < enemies.length; qe0++) {
          var en0 = enemies[qe0]; if (en0.dying || en0.hp <= 0) continue;
          var dq0 = dist2(en0.x - u2.x, en0.z - u2.z); if (dq0 < neD) { neD = dq0; nearE0 = en0; }
        }
        if (neD < cfg.retreatMinEnemyDistWu && nearE0) {
          /* 적이 아직 가깝다 → 적 반대 방향으로 계속 도망 (0.35s 캐시 · 파티 쪽으로 살짝 붙어 도망) */
          var escR = st2.esc;
          if (!(escR && escR.kind === 'retreat' && (this.clock - escR.t) < 0.35 && !this.hazards_in(ctx, escR.x, escR.z))) {
            var ee = this.escapePoint(u2.x, u2.z, ctx, { avoidTarget: nearE0, keepMin: cfg.retreatMinEnemyDistWu, goalX: this._partyC.x, goalZ: this._partyC.z, goalW: 0.18, rings: [2.0, 2.8, 3.6] });
            if (ee) { st2.esc = { x: ee.x, z: ee.z, kind: 'retreat', t: this.clock }; escR = st2.esc; }
          }
          if (escR) {
            var dEscR = dist2(escR.x - u2.x, escR.z - u2.z);
            if (dEscR <= 0.16) out.action = 'hold';
            else if (this.segClear(u2.x, u2.z, escR.x, escR.z, 0.11, 0)) { out.wp = { x: escR.x, z: escR.z }; out.action = 'retreat'; }
            else {
              var cEr = this.cellOf(escR.x, escR.z);
              var gtr = this._goTo(st2, u2, escR.x, escR.z, 'retreat:' + (cEr.j * this.map.w + cEr.i), ctx, { dt: dt });
              out.wp = { x: gtr.x, z: gtr.z }; out.action = 'retreat';
            }
          } else out.action = 'hold';
        } else {
          /* 적이 멀다 → 편한 안전 지점 확보 후 대기 */
          var needSafe = !st2.safePt || this.hazards_in(ctx, st2.safePt.x, st2.safePt.z);
          if (needSafe && this.clock - st2.safeT > 0.25) {
            st2.safePt = this.chooseSafePoint(u2, ctx, u2.x, u2.z, false); st2.safeT = this.clock;
          }
          var sp = st2.safePt || { x: u2.x, z: u2.z };
          var dSafe = dist2(sp.x - u2.x, sp.z - u2.z);
          if (dSafe > 0.45) {
            var gt = this._goTo(st2, u2, sp.x, sp.z, 'retreat', ctx, { dt: dt });
            out.wp = { x: gt.x, z: gt.z }; out.action = 'retreat';
          } else out.action = 'hold';
        }
        out.targetId = null;
        out.retreating = true;
        this._watchdog(st2, u2, out, ctx, dt, prevX, prevZ);
        this._finishUnit(st2, u2, out, prevX, prevZ);
        decisions[u2.id] = out; res.units[u2.id] = out;
        continue;
      }

      /* (b) 타겟이 있으면 전투 자세, 없으면 루팅/대기 (6′) */
      var tid = targetOf[u2.id] != null ? targetOf[u2.id] : null;
      var tgt = null;
      if (tid != null) { for (var te = 0; te < enemies.length; te++) if (enemies[te].id === tid) { tgt = enemies[te]; break; } }
      if (tgt && (tgt.dying || tgt.hp <= 0)) tgt = null;

      if (!tgt) {
        /* 루팅: 가장 가까운 드랍 Greedy */
        var lk = this.pickLoot(u2, ctx);
        if (lk) {
          var lt = lk.loot;
          st2.lootId = lt.id;
          var dL = dist2(lt.x - u2.x, lt.z - u2.z);
          if (dL <= cfg.lootPickupWu) { out.action = 'loot'; out.wp = null; this.stats.lootPicked++; }
          else {
            var gtl = this._goTo(st2, u2, lt.x, lt.z, 'loot:' + lt.id, ctx, { dt: dt });
            out.wp = { x: gtl.x, z: gtl.z }; out.action = 'loot';
            st2.lootId = lt.id;
          }
        } else {
          out.action = 'hold';
          st2.path = null; st2.goalKey = null;
        }
        out.targetId = null;
        this._watchdog(st2, u2, out, ctx, dt, prevX, prevZ);
        this._finishUnit(st2, u2, out, prevX, prevZ);
        decisions[u2.id] = out; res.units[u2.id] = out;
        continue;
      }

      /* 타겟 있음 */
      st2.targetId = tgt.id;
      out.targetId = tgt.id;
      var dT = dist2(tgt.x - u2.x, tgt.z - u2.z);
      var range = u2.range != null ? u2.range : 1.0;

      /* (c) 5′ 위험장 회피 (보스 장판 fuse ≤ 1.0s → 0.4s 전 완료) + 카이팅 */
      var haz = this.hazardAt(u2.x, u2.z, ctx, cfg.aoeReactFuse);
      var dng = this.dangerAt(u2.x, u2.z);
      var forcedMove = null, forcedKind = null;
      var esc0 = st2.esc;
      var escAlive = !!(esc0 && (this.clock - esc0.t) < 0.45 && !this.hazards_in(ctx, esc0.x, esc0.z));
      if (haz) {
        if (escAlive && esc0.kind === 'hazard') { forcedMove = esc0; forcedKind = 'hazard'; }
        else {
          var esc = this.escapePoint(u2.x, u2.z, ctx, { goalX: tgt.x, goalZ: tgt.z, goalW: 0.05 });
          if (esc) {
            st2.esc = { x: esc.x, z: esc.z, kind: 'hazard', t: this.clock, hazKey: (haz.id || 'h') + Math.round(haz.x * 10) + ',' + Math.round(haz.z * 10) };
            forcedMove = st2.esc; forcedKind = 'hazard';
            if (st2.lastHazKey !== st2.esc.hazKey) { st2.lastHazKey = st2.esc.hazKey; this.stats.hazardsAvoided++; }
          }
        }
      } else if (dng >= cfg.dangerMoveThresh && u2.role !== 'tank') {
        if (escAlive && esc0.kind === 'danger') { forcedMove = esc0; forcedKind = 'danger'; }
        else {
          var esc2 = this.escapePoint(u2.x, u2.z, ctx, { goalX: tgt.x, goalZ: tgt.z, goalW: 0.04 });
          if (esc2) { st2.esc = { x: esc2.x, z: esc2.z, kind: 'danger', t: this.clock }; forcedMove = st2.esc; forcedKind = 'danger'; }
        }
      }
      if (!forcedMove && (u2.role === 'ranged' || u2.role === 'healer')) {
        /* 카이팅: 적이 kiteStart 안으로 들어오면 거리 유지 (0.35s 마다 재계산) */
        var nearE = null, nd = 1e9;
        for (var q = 0; q < enemies.length; q++) {
          var qe = enemies[q]; if (qe.dying || qe.hp <= 0) continue;
          var qd = dist2(qe.x - u2.x, qe.z - u2.z);
          if (qd < nd) { nd = qd; nearE = qe; }
        }
        var kStart = u2.role === 'healer' ? cfg.kiteStartHealer : cfg.kiteStartRanged;
        if (nearE && nd < kStart) {
          var keep = u2.role === 'healer' ? cfg.kiteKeepHealer : cfg.kiteKeepRanged;
          if (escAlive && esc0.kind === 'kite' && esc0.enemyId === nearE.id) { forcedMove = esc0; forcedKind = 'kite'; }
          else {
            var kp = this.escapePoint(u2.x, u2.z, ctx, { avoidTarget: nearE, keepMin: keep, goalX: this._partyC.x, goalZ: this._partyC.z, goalW: 0.35, rings: [0.8, 1.3, 1.9] });
            if (kp) {
              st2.esc = { x: kp.x, z: kp.z, kind: 'kite', t: this.clock, enemyId: nearE.id };
              forcedMove = st2.esc; forcedKind = 'kite';
              if (st2.lastKiteEnemy !== nearE.id || this.clock - (st2.lastKiteAt || -9) > 1.2) { st2.lastKiteEnemy = nearE.id; st2.lastKiteAt = this.clock; this.stats.kites++; }
            }
          }
        }
      }
      if (forcedMove) {
        var dEsc = dist2(forcedMove.x - u2.x, forcedMove.z - u2.z);
        if (dEsc <= 0.16) { out.wp = null; out.action = 'hold'; }
        else if (this.segClear(u2.x, u2.z, forcedMove.x, forcedMove.z, 0.11, 0)) {
          out.wp = { x: forcedMove.x, z: forcedMove.z };
          out.action = forcedKind === 'kite' ? 'kite' : 'move';
        } else {
          var cEsc = this.cellOf(forcedMove.x, forcedMove.z);
          var gtf = this._goTo(st2, u2, forcedMove.x, forcedMove.z, forcedKind + ':' + (cEsc.j * this.map.w + cEsc.i), ctx, { dt: dt });
          out.wp = { x: gtf.x, z: gtf.z };
          out.action = forcedKind === 'kite' ? 'kite' : 'move';
        }
        out.forced = forcedKind;
        out.skill = (dT <= range) ? this.decideSkill(u2, ctx, tgt) : { type: 'hold', targetId: tgt.id, reason: 'moving' };
        this._watchdog(st2, u2, out, ctx, dt, prevX, prevZ);
        this._finishUnit(st2, u2, out, prevX, prevZ);
        decisions[u2.id] = out; res.units[u2.id] = out;
        continue;
      }

      /* (d) 11′ 포메이션 목표점 계산 (탱 선진입 / 원거리 부채꼴 / 힐러 중앙 · X-ray 사선) */
      var slot = this.desiredPosition(u2, ctx, tgt, formationType);
      var inRange = dT <= range + 0.04;
      /* 이동이 필요하면 슬롯으로, 이미 사거리 안이고 슬롯이 가까우면 정지 후 공격 */
      var dSlot = dist2(slot.x - u2.x, slot.z - u2.z);
      var wantMove = inRange ? (dSlot > 0.28 && !(u2.role !== 'ranged' && dSlot < 0.6)) : true;
      if (wantMove) {
        var gt2 = this._goTo(st2, u2, slot.x, slot.z, 'slot:' + tgt.id, ctx, { dt: dt });
        var wpx = gt2.x, wpz = gt2.z;
        /* 4′ Soft Separation 적용 — 웨이포인트 거리의 45% 이하로만 밀어 도착을 막지 않음 */
        var sep = this.separationVector(u2, ctx, true, inNarrow);
        var dW = dist2(wpx - u2.x, wpz - u2.z);
        if (sep.mag > 0.02 && dW > 0.04) {
          var sscale = Math.min(1, dW / 0.5) * 0.45;
          var nx = wpx + sep.x * sscale, nz = wpz + sep.z * sscale;
          if (this.isOpenAt(nx, nz) && this.segClear(u2.x, u2.z, nx, nz, 0.09, 0)) { wpx = nx; wpz = nz; }
          else if (this.isOpenAt(nx, nz) && dist2(nx - u2.x, nz - u2.z) < dW) { wpx = nx; wpz = nz; }
        }
        out.wp = { x: wpx, z: wpz };
        out.action = inRange ? 'kite' : 'move';
      } else {
        out.wp = null; out.action = 'attack';
        st2.path = null; st2.goalKey = null;
      }
      /* (e) 10′ 스킬 판단 */
      out.skill = inRange ? this.decideSkill(u2, ctx, tgt) : { type: 'hold', targetId: tgt.id, reason: 'out_of_range' };
      /* 근접이 사거리 안에서 어그로 분산(4′ 전투 중 약한 separation은 엔진 이동에 반영 가능하도록 값 제공) */
      if (out.wp && !inRange) sepMoving = true;
      this._watchdog(st2, u2, out, ctx, dt, prevX, prevZ);
      this._finishUnit(st2, u2, out, prevX, prevZ);
      decisions[u2.id] = out; res.units[u2.id] = out;
    }

    /* ── 15′ Director ── */
    this._directorUpdate(ctx, dt, decisions);
    res.director = this.directorReport(ctx);
    return res;
  };
  Instance.prototype.nearestEnemyRecord = function (enemies, unit) {
    var best = null, bd = 1e9;
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i]; if (e.dying || e.hp <= 0) continue;
      var d = dist2(e.x - unit.x, e.z - unit.z);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  };

  /* 14′ 이동 상태 한정 워치독 (moving && !attacking && !casting && !stunned)
     · 0.6s 창 변위 < 0.10wu → 막힘 에피소드 시작
     · 누적 0.6s → 1차 방향 틀기 / 1.5s → 2차 경로 재계산 / 3.0s → 3차 타겟 스킵 + 같은 컴포넌트 스냅
     · 벽 너머 스냅 금지 (nearestOpenSameComp) → 벽 관통 0% */
  Instance.prototype._watchdog = function (st, unit, out, ctx, dt, prevX, prevZ) {
    var cfg = this.cfg, wd = st.wd;
    var cond = !!(unit.moving && !unit.attacking && !unit.casting && !unit.stunned) && !!out.wp &&
               (out.action === 'move' || out.action === 'kite' || out.action === 'retreat' || out.action === 'loot');
    if (!cond) {
      /* 이동 상태 아님 → 계측 완전 제외 (평타·시전·기절 중 끼임 오탐 0) */
      wd.hist.length = 0; wd.stuckT = 0; wd.stage = 0; wd.inEpisode = false;
      return;
    }
    var cx = unit.x, cz = unit.z;
    wd.hist.push({ t: this.clock, x: cx, z: cz });
    while (wd.hist.length > 1 && wd.hist[1].t <= this.clock - cfg.watchWindowSec + 1e-9) wd.hist.shift();
    if (this.clock - wd.hist[0].t < cfg.watchWindowSec - 1e-9) return;   /* 아직 0.6초 창 미충족 */
    var moved = dist2(cx - wd.hist[0].x, cz - wd.hist[0].z);
    if (moved >= cfg.watchMinMoveWu) {
      /* 정상 진행 → 리셋 */
      wd.stuckT = 0; wd.stage = 0; wd.inEpisode = false;
      return;
    }
    if (!wd.inEpisode) {
      wd.inEpisode = true; wd.episodes++; st.stuckEvents++; this.stats.watchdogEpisodes++;
      wd.stuckT = this.clock - wd.hist[0].t;   /* 이미 0.6s 창만큼 정체 — 누적에 포함 */
      st.stuckLog = st.stuckLog || []; st.stuckLog.push({ t: +this.clock.toFixed(2), x: +cx.toFixed(2), z: +cz.toFixed(2), targetId: out.targetId });
    } else {
      wd.stuckT += dt;
    }

    /* 1차: 0.6s 방향 틀기 (벽 반대쪽 여유가 큰 쪽으로 ±55°, 열린 셀만) */
    if (wd.stage === 0 && wd.stuckT >= cfg.watchWindowSec - 1e-9) {
      var dx = out.wp.x - cx, dz = out.wp.z - cz, L = dist2(dx, dz);
      if (L > 1e-4) {
        var baseAng = Math.atan2(dz, dx), deg = cfg.watchSteerDeg * Math.PI / 180;
        var bestWp = null, bestClr = -1;
        for (var s = 0; s < 2; s++) {
          var ang = baseAng + (s === 0 ? 1 : -1) * deg;
          for (var ring = 0; ring < 2; ring++) {
            var rr = Math.min(Math.max(L, 0.35), 0.55 + ring * 0.45);
            var px = cx + Math.cos(ang) * rr, pz = cz + Math.sin(ang) * rr;
            if (!this.isOpenAt(px, pz)) continue;
            var cl = this.clrWuAt(px, pz);
            if (cl > bestClr) { bestClr = cl; bestWp = { x: px, z: pz }; }
            break;
          }
        }
        if (bestWp) { out.wp = bestWp; out.steered = true; }
      }
      this.addHeat(cx, cz, 0.5);
      this.stats.watchdogSteers++;
      wd.stage = 1;
    }
    /* 2차: 1.5s 경로 재계산 + 히트맵 기록 */
    if (wd.stage <= 1 && wd.stuckT >= cfg.watchRecalcSec - 1e-9) {
      st.forcePath = true; st.path = null;
      this._invalidatePathsTo(out.targetId);
      this.addHeat(cx, cz, 1.5);
      if (out.wp) this._heatBlockCell(cx, cz, out.wp, 2.0);
      this.stats.watchdogRecalcs++;
      wd.stage = 2;
    }
    /* 3차: 3.0s 타겟 스킵 + 같은 컴포넌트 안전 스냅 (벽 관통 0%) + 히트맵 */
    if (wd.stage <= 2 && wd.stuckT >= cfg.watchSkipSec - 1e-9) {
      this.addHeat(cx, cz, 2.5);
      if (out.wp) this._heatBlockCell(cx, cz, out.wp, 2.5);
      if (out.targetId != null) { this.blacklistTarget(out.targetId, false, 'stuck_watchdog'); }
      if (st.lootId != null) { this.blacklistTarget('loot:' + st.lootId, false, 'stuck_watchdog'); st.lootId = null; }
      if (out.action === 'retreat') { st.safePt = null; st.safeT = -1e9; }
      var snap = this.nearestOpenSameComp(cx, cz, 8);
      if (snap && !snap.alreadyOpen) out.snap = { x: snap.x, z: snap.z };
      st.path = null; st.goalKey = null; st.forcePath = true;
      this.stats.watchdogSkips++;
      wd.stage = 0; wd.stuckT = 0; wd.hist.length = 0; wd.inEpisode = false;
      out.skipped = true;
    }
  };
  Instance.prototype._invalidatePathsTo = function (targetId) {
    /* 목표별 캐시는 start>goal 키라 직접 못 찾음 → 전체 경로 캐시 만료(다음 요청 시 300ms TTL 로 자연 재계산) */
    if (targetId != null) { this.pathCache = {}; }
  };
  /* 막힘 방향의 바로 앞 셀(셀 중심 기준 1칸 전진) — 히트맵 학습 지점 */
  Instance.prototype._towardCellPoint = function (cx, cz, wp) {
    var c = this.cellOf(cx, cz), cen = this.worldOf(c.i, c.j);
    var vx = wp.x - cx, vz = wp.z - cz, vl = dist2(vx, vz);
    if (vl < 1e-5) return { x: cx, z: cz };
    return { x: cen.x + vx / vl * this.map.cellMin, z: cen.z + vz / vl * this.map.cellMin };
  };
  /* 막힘 학습: 진행 방향 직선 3칸 × 좌우 ±1칸 띠(진행 방향 기준) — '막힌 벽면'만 정밀하게 학습해 우회로가 이기게 함 */
  Instance.prototype._heatBlockCell = function (cx, cz, wp, amount) {
    var m = this.map, p = this._towardCellPoint(cx, cz, wp);
    var vx = wp.x - cx, vz = wp.z - cz, vl = dist2(vx, vz);
    if (vl < 1e-5) { this.addHeat(p.x, p.z, amount, true); this.stats.heatEvents++; this._saveHeat(); return; }
    var dx = vx / vl, dz = vz / vl, px = -dz, pz = dx;   /* 진행 방향 · 수직 */
    var c = this.cellOf(p.x, p.z), cen = this.worldOf(c.i, c.j);
    var ks = [1.0, 1.9, 2.8], ws = [1.0, 0.9, 0.7];
    for (var k = 0; k < ks.length; k++) {
      var bx = cen.x + dx * m.cellMin * ks[k], bz = cen.z + dz * m.cellMin * ks[k];
      this.addHeat(bx, bz, amount * ws[k], true);
      for (var s = -1; s <= 1; s += 2) {
        this.addHeat(bx + px * m.cellMin * s, bz + pz * m.cellMin * s, amount * ws[k] * 0.55, true);
      }
    }
    /* 보조: 벽점 주변 작은 원형(반경 0.30wu) — 큰 셀 맵(①)에서 발자국 사이 틈을 줄임 */
    var r2 = 0.30, rc = Math.ceil(r2 / m.cellMin);
    for (var dj = -rc; dj <= rc; dj++) {
      var nj = c.j + dj; if (nj < 0 || nj >= m.h) continue;
      for (var di = -rc; di <= rc; di++) {
        var ni = c.i + di; if (ni < 0 || ni >= m.w || (di === 0 && dj === 0)) continue;
        if (!m.open[nj * m.w + ni]) continue;
        var wpt = this.worldOf(ni, nj), dd = dist2(wpt.x - p.x, wpt.z - p.z);
        if (dd > r2) continue;
        this.addHeat(wpt.x, wpt.z, amount * 0.45 * (1 - 0.4 * dd / r2), true);
      }
    }
    this.stats.heatEvents++;
    this._saveHeat();
  };
  Instance.prototype._finishUnit = function (st, unit, out, prevX, prevZ) {
    st.lastX = unit.x; st.lastZ = unit.z; st.lastAction = out.action;
  };

  /* ═════════════════════ 단독 편의 API (개별 기능 검증·튜닝용) ═════════════════════ */
  Instance.prototype.escapeForTest = function (x, z, ctx, opts) { return this.escapePoint(x, z, ctx, opts || {}); };

  /* ═════════════════════ 전역 편의 (기본 인스턴스) ═════════════════════ */
  var _def = null;
  function def() { if (!_def) _def = new Instance(); return _def; }
  AI.create = function (opts) { return new Instance(opts); };
  AI.default = function () { return def(); };
  AI.attachMap = function (spec) { return def().attachMap(spec); };
  AI.setMode = function (m) { return def().setMode(m); };
  AI.getMode = function () { return def().getMode(); };
  AI.setAutoOn = function (on) { return def().setAutoOn(on); };
  AI.step = function (ctx, dt) { return def().step(ctx, dt); };
  AI.findPath = function (x0, z0, x1, z1, o) { return def().findPath(x0, z0, x1, z1, o); };
  AI.pickTarget = function (unit, ctx, ac) { return def().pickTarget(unit, ctx, ac, null); };
  AI.decideSkill = function (unit, ctx, tgt) { return def().decideSkill(unit, ctx, tgt); };
  AI.desiredPosition = function (unit, ctx, tgt, ft) { return def().desiredPosition(unit, ctx, tgt, ft); };
  AI.getHeatmap = function (min) { return def().getHeatmap(min); };
  AI.resetHeat = function () { return def().resetHeat(); };
  AI.directorReport = function (ctx) { return def().directorReport(ctx); };
  AI.DEFAULTS = DEFAULTS;

  return AI;
});
