/* ============================================================================
   《JIU ONLINE》 v5.6.13 — «10초 리더 판단 · 거역 · 충신 결투 · 생사결 · 하드코어»
   jiu3d_living_decisions.js  ·  VERSION 5.6.13  ·  의존성 0 · 0 크레딧
   ────────────────────────────────────────────────────────────────────────────
   1) 순차 흐름 검증
        ① 태초의 섬 8구역 → 1.5 관문길 5구역 → ② 잿빛 지하묘지(②-3 → ②-2 → ②-1)
        → ③ 백은 성채 5구역   (+ 거점 보스문: boss_island · catacomb_boss)
      validateZoneSequence(zones) · canEnterZone(zone, visited) · nextRequiredZone(visited)
   2) 10초 카운트다운 의사결정 머신
        · 10초(<= 10000ms) 안 마스터님 응답 → 최우선 수용 (단, 성향에 따라 ~5~10% 거역)
        · 10초 미응답 → 파티 리더가 성향·관계·전투력·HP·물약 잔량을 보고 자율 결정
        · 보스전은 기본값 directConfirmRequired: true (자동 입장 금지 · 옵션으로 위임 가능)
   3) 거역 → 충신 결투 신청 연계
        · 일반 결투: 98.9% 무사(패배자 HP 1) · 1.0% 부상(아지트 요양) · 0.1% 치명상
        · 영구 사망 철칙: 기본 hardcoreMode=false(안전) → 치명상 100% 마스터님 허락 대기
          (무단 사망 0%) / hardcoreMode=true(픽미업 · 하드코어 모드 ON) → 성향 등급 4단계
          자동 진행 확률: 매직·일반 0.5% · 희귀 1.0% · 영웅 2.0% · 전설·최상 위험 3.0%
        · 목숨을 건 결투(생사결): confirmStep 1 → 2 이중 확인 없이는 절대 시작 불가
   4) 대사팩 v1_200 · 스토리 도감 연동
        · rollRumor({ level, originTown }) → originTown 지역 필터(npcZoneScope) →
          targetMob/targetZone 반환 · rumorReaction(성향 받아치기) · rumorFlow(codex 기록)

   사용 예 (1줄 통합):
     Jiu3dLivingDecisions.configure({ dialoguePack: window.JIU_DIALOGUE_V1,
                                      codex: window.Jiu3dStoryCodex });
     var d = Jiu3dLivingDecisions.createDecision({ options:[...], party: [...] });
     Jiu3dLivingDecisions.submitMasterAnswer(d.id, 'advance');
     Jiu3dLivingDecisions.tick();   // 10초 지난 미응답 건을 리더가 판단(또는 보스 대기)
   ============================================================================ */
(function (global) {
  'use strict';

  var VERSION = '5.6.13';
  var SCHEMA = 'jiu3d_living_decisions_v5613';
  var STORAGE_KEY = 'jiu3d_v5613_living';
  var TIMER_MS = 10000;
  var MAX_HISTORY = 300;
  var MAX_DECISIONS = 300;

  /* ── 거역 / 충신 결투 ─────────────────────────────────────────────────── */
  var DEFIANCE_RATES = {
    '오만': 0.08,
    '고집쟁이': 0.07,
    '호전적': 0.10,
    '호전': 0.10,     /* '호전적'의 별칭(소문 반응 6성향 표기) */
    '겁쟁이': 0.06
  };
  var DEFIANT_TRAITS = ['오만', '고집쟁이', '호전적', '겁쟁이'];
  var LOYALIST_TRAITS = ['충성', '의리파', '기사도'];
  var TRAIT_ALIASES = { '호전': '호전적', '호전적': '호전' };

  /* 일반 결투 확률 (합 = 1.000) */
  var DUEL_SAFE = 0.989;     /* 무사 종료 — 패배자 HP 1 */
  var DUEL_INJURY = 0.010;   /* 부상 — 아지트 요양 */
  var DUEL_FATAL = 0.001;    /* 치명상 — 영구 사망 처리 절차 */

  /* 픽미업 · 하드코어 모드 ON — 성향 등급 4단계 자동 진행 확률 (#63619~#63637) */
  var HARDCORE_TIERS = {
    common: 0.005,   /* 매직 · 일반 성향 */
    rare:   0.010,   /* 희귀 성향 (오만 · 고집쟁이 · 호전적) */
    hero:   0.020,   /* 영웅 성향 (광신 · 비극적 기사도) */
    legend: 0.030    /* 전설 · 최상 위험 성향 (살인자 · 시체수집가 · 광기) */
  };
  var HARDCORE_TIER_LABELS = {
    common: '매직·일반 성향', rare: '희귀 성향', hero: '영웅 성향', legend: '전설·최상 위험 성향'
  };
  var TRAIT_TIER_TABLE = {
    '살인자': 'legend', '시체수집가': 'legend', '광기': 'legend',
    '광신': 'hero', '비극적 기사도': 'hero',
    '오만': 'rare', '고집쟁이': 'rare', '호전적': 'rare'
  };
  var GRADE_TIER_ALIAS = {
    common: 'common', uncommon: 'common', magic: 'common', '일반': 'common', '매직': 'common',
    rare: 'rare', '희귀': 'rare',
    epic: 'hero', hero: 'hero', '영웅': 'hero',
    legend: 'legend', hidden: 'legend', '전설': 'legend', '히든': 'legend'
  };

  /* ── 파티 성향 · 리더 판단 ─────────────────────────────────────────────── */
  var TRAIT_APPETITE = {           /* 위험 감수 성향치 (-0.5 ~ 1.0) */
    '호전적': 0.9, '호전': 0.9, '살인자': 1.0, '광기': 1.0, '광신': 0.7, '오만': 0.75,
    '탐욕': 0.6, '기사도': 0.6, '비극적 기사도': 0.6, '고집쟁이': 0.5,
    '의리파': 0.45, '충성': 0.45, '학자': 0.4, '냉정': 0.2, '신중': 0.15, '겁쟁이': -0.5
  };
  var RISK_SCORE = { low: 0, mid: 1, high: 2 };

  var DEFAULT_OPTIONS = [
    { key: 'advance', label: '가자!', tag: 'advance', risk: 'mid', reward: 0 },
    { key: 'hunt', label: '여기 더 사냥', tag: 'hunt', risk: 'low', reward: 0 },
    { key: 'return', label: '마을 들렀다 가자', tag: 'return', risk: 'low', reward: 0 }
  ];

  /* 리더 자율 결정 대사 (제4의 벽 보호: 게임 메타 용어 0%) */
  var LEADER_FALLBACK_LINES = {
    supply_low: '성좌께서 답이 없으니 내가 정한다. 물약이 넉넉지 않으니 가까운 마을에 들렀다 오자.',
    advance: '성좌께서 답이 없으니 내가 정한다. 대열을 추스르고 앞 구역으로 가자.',
    hunt: '성좌께서 답이 없으니 내가 정한다. 조금 더 이곳을 살펴본 뒤에 움직이자.',
    return: '성좌께서 답이 없으니 내가 정한다. 가까운 마을에 들렀다 오자.',
    rest: '성좌께서 답이 없으니 내가 정한다. 먼저 숨을 돌리며 쉬어 가자.',
    boss: '성좌께서 답이 없으니 내가 정한다. 대열을 갖춰 저 자리로 들어가자.',
    cautious: '성좌께서 답이 없으니 내가 정한다. 지금은 무리하지 않고 힘을 아끼는 편이 낫겠다.'
  };

  /* ── 순차 흐름: ① 태초의 섬 → 1.5 관문길 → ② 잿빛 지하묘지 → ③ 백은 성채 ── */
  var ZONE_NAMES = {
    pier: '부두 초원', bridge: '대교 초원', waterfall: '폭포 여울', plaza: '세계수 광장',
    ruins: '고대 유적', mushroom: '버섯 숲', north_gate: '북부 성문', orc_camp: '오크 야영지',
    boss_island: '태초의 거석 제단',
    hw_west: '관문길 · 서쪽 갈림길', hw_plaza: '관문길 · 원형 광장', hw_gate: '관문길 · 지하묘지 성문',
    hw_bridge: '관문길 · 석조 아치교', hw_exit: '관문길 · 성채 출구 길',
    catacomb3: '잿빛 지하묘지 · 6시 계단 묘역', catacomb2: '잿빛 지하묘지 · 석교 대광장',
    catacomb1: '잿빛 지하묘지 · 상층 예배당 회랑', catacomb_boss: '잿빛 지하묘지 · 모르가스의 왕좌',
    cit_gate: '백은의 성채 · 부러진 옛 성문', cit_square: '백은의 성채 · 분수 광장',
    cit_market: '백은의 성채 · 시장 상점가', cit_bridge: '백은의 성채 · 북동 관문 돌다리',
    cit_bossroad: '백은의 성채 · 대성문',
    elf_gate: '요정의 안개숲 · 입구', elf_petal: '요정의 안개숲 · 벚꽃길',
    elf_shrine: '요정의 안개숲 · 고대 정령석 제단', elf_deep: '요정의 안개숲 · 깊은 숲',
    elf_boss: '요정의 안개숲 · 신목 제단'
  };

  var STAGE_SEQUENCE = [
    {
      id: 'island', order: 1, label: '① 태초의 섬',
      zones: ['pier', 'bridge', 'waterfall', 'plaza', 'ruins', 'mushroom', 'north_gate', 'orc_camp'],
      bossZone: 'boss_island', bossLabel: '태초의 거석 제단'
    },
    {
      id: 'highway', order: 1.5, label: '1.5 관문길',
      zones: ['hw_west', 'hw_plaza', 'hw_gate', 'hw_bridge', 'hw_exit'],
      bossZone: null, bossLabel: null
    },
    {
      id: 'catacomb', order: 2, label: '② 잿빛 지하묘지',
      zones: ['catacomb3', 'catacomb2', 'catacomb1'],
      bossZone: 'catacomb_boss', bossLabel: '모르가스의 왕좌'
    },
    {
      id: 'citadel', order: 3, label: '③ 백은 성채',
      zones: ['cit_gate', 'cit_square', 'cit_market', 'cit_bridge', 'cit_bossroad'],
      bossZone: null, bossLabel: null
    }
  ];

  var ZONE_INFO = {};
  var REQUIRED_ORDER = [];
  (function buildZoneIndex() {
    for (var s = 0; s < STAGE_SEQUENCE.length; s++) {
      var st = STAGE_SEQUENCE[s];
      for (var i = 0; i < st.zones.length; i++) {
        var z = st.zones[i];
        REQUIRED_ORDER.push(z);
        ZONE_INFO[z] = {
          zone: z, name: ZONE_NAMES[z] || z,
          stageId: st.id, stageLabel: st.label, stageIndex: s, stageOrder: st.order,
          index: i, requiredIndex: REQUIRED_ORDER.length - 1, isBoss: false
        };
      }
      if (st.bossZone) {
        ZONE_INFO[st.bossZone] = {
          zone: st.bossZone, name: ZONE_NAMES[st.bossZone] || st.bossLabel || st.bossZone,
          stageId: st.id, stageLabel: st.label, stageIndex: s, stageOrder: st.order,
          index: -1, requiredIndex: -1, isBoss: true
        };
      }
    }
  })();

  /* ─────────────────────────────────────────────────────────────────────────
     작은 유틸리티
     ───────────────────────────────────────────────────────────────────────── */
  function hasOwn(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function clone(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function num(v, d) { var n = Number(v); return isFinite(n) ? n : (d == null ? 0 : d); }
  function str(v) { return v == null ? '' : String(v); }
  function clamp01(x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
  function idOf(m) { return m && m.id != null ? String(m.id) : (m && m.name ? String(m.name) : ''); }

  function mulberry32(seed) {
    var a = (seed >>> 0) || 1;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 · 상태
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,
    rng: null,
    storage: null,
    dialoguePack: null,
    codex: null,
    hooks: {},        /* onDecision · onDuel · onDeath · onBossAwait */
    autoSave: false
  };
  var MEM_STORE = {};
  var S = null;

  function defaultStats() {
    return {
      decisions: 0, masterAccepted: 0, leaderDecided: 0, bossWaits: 0,
      defiances: 0, duels: 0, duelSafe: 0, duelInjury: 0, duelFatal: 0,
      deaths: 0, masterPermittedDeaths: 0, hardcoreAutoDeaths: 0,
      interventions: 0, lifeDuels: 0, lifeDuelMediated: 0, unattendedDeaths: 0
    };
  }
  function defaultState() {
    return {
      v: 1, schema: SCHEMA,
      seq: 0, permSeq: 0, duelSeq: 0, memSeq: 0,
      settings: { hardcoreMode: false, bossConfirmMode: 'master' },
      decisions: {}, permissions: {}, history: [],
      stats: defaultStats()
    };
  }
  function ensureState() { if (!S) S = defaultState(); return S; }

  function nowOf(opt) {
    if (typeof opt === 'number' && isFinite(opt)) return opt;
    if (opt && typeof opt === 'object' && typeof opt.now === 'number') return opt.now;
    return CONFIG.now ? num(CONFIG.now(), 0) : Date.now();
  }
  function rngOf(rng) {
    if (typeof rng === 'function') return rng;
    return CONFIG.rng || Math.random;
  }
  function rand(rng) {
    var r = Number(rngOf(rng)());
    if (!(r >= 0)) return 0;
    if (r >= 1) return 0.999999999;
    return r;
  }
  function storageGet(k) {
    if (CONFIG.storage && typeof CONFIG.storage.getItem === 'function') {
      try { return CONFIG.storage.getItem(k); } catch (e) { return null; }
    }
    return hasOwn(MEM_STORE, k) ? MEM_STORE[k] : null;
  }
  function storageSet(k, v) {
    if (CONFIG.storage && typeof CONFIG.storage.setItem === 'function') {
      try { CONFIG.storage.setItem(k, v); return true; } catch (e) { return false; }
    }
    MEM_STORE[k] = v; return true;
  }
  function fire(name, payload) {
    var h = CONFIG.hooks && CONFIG.hooks[name];
    if (typeof h === 'function') { try { h(payload); } catch (e) { /* 호스트 훅 오류 무시 */ } }
  }
  function pushHistory(rec) {
    ensureState();
    S.history.push(rec);
    if (S.history.length > MAX_HISTORY) S.history.splice(0, S.history.length - MAX_HISTORY);
  }
  function pruneDecisions() {
    var ids = Object.keys(S.decisions);
    if (ids.length <= MAX_DECISIONS) return;
    for (var i = 0; i < ids.length && Object.keys(S.decisions).length > MAX_DECISIONS; i++) {
      var d = S.decisions[ids[i]];
      if (d && d.status !== 'pending_master' && d.status !== 'awaiting_boss_confirm') delete S.decisions[ids[i]];
    }
  }

  /* ─────────────────────────────────────────────────────────────────────────
     1. 순차 흐름 검증
     ───────────────────────────────────────────────────────────────────────── */
  function getZoneInfo(zone) {
    return hasOwn(ZONE_INFO, zone) ? clone(ZONE_INFO[zone]) : null;
  }
  function toVisitedSet(visited) {
    var v = {};
    if (Array.isArray(visited)) {
      for (var i = 0; i < visited.length; i++) v[String(visited[i])] = true;
    } else if (visited && typeof visited === 'object') {
      for (var k in visited) if (hasOwn(visited, k) && visited[k]) v[k] = true;
    } else if (typeof visited === 'string' && visited) {
      v[visited] = true;
    }
    return v;
  }
  function firstUnvisitedRequired(visitedSet) {
    for (var i = 0; i < REQUIRED_ORDER.length; i++) {
      if (!visitedSet[REQUIRED_ORDER[i]]) return REQUIRED_ORDER[i];
    }
    return null;
  }
  function stageCleared(stage, visitedSet) {
    for (var i = 0; i < stage.zones.length; i++) if (!visitedSet[stage.zones[i]]) return false;
    return true;
  }
  function stageMissing(stage, visitedSet) {
    var out = [];
    for (var i = 0; i < stage.zones.length; i++) if (!visitedSet[stage.zones[i]]) out.push(stage.zones[i]);
    return out;
  }

  function nextRequiredZone(visited) {
    return firstUnvisitedRequired(toVisitedSet(visited));
  }

  /* canEnterZone(zone, visited) → { ok, reason, zone, expected? } */
  function canEnterZone(zone, visited) {
    var z = str(zone);
    var v = toVisitedSet(visited);
    var info = ZONE_INFO[z];
    if (!info) return { ok: false, reason: 'unknown_zone', zone: z };
    if (info.isBoss) {
      var st = STAGE_SEQUENCE[info.stageIndex];
      if (stageCleared(st, v)) return { ok: true, reason: 'boss_open', zone: z };
      return { ok: false, reason: 'boss_before_stage_cleared', zone: z, missing: stageMissing(st, v) };
    }
    if (v[z]) return { ok: true, reason: 'revisit', zone: z };
    var expected = firstUnvisitedRequired(v);
    if (expected === z) return { ok: true, reason: 'next', zone: z };
    if (expected === null) return { ok: false, reason: 'chain_complete', zone: z };
    var expInfo = ZONE_INFO[expected];
    if (info.stageIndex > expInfo.stageIndex) {
      return { ok: false, reason: 'stage_out_of_order', zone: z, expected: expected };
    }
    return { ok: false, reason: 'zone_skipped', zone: z, expected: expected };
  }

  /* validateZoneSequence(zones[]) — 방문 순서 전체 검증 (되돌아가기 허용 · 건너뛰기/역행 불가) */
  function validateZoneSequence(zones) {
    var list = Array.isArray(zones) ? zones : [];
    var visited = {};
    var violations = [];
    for (var i = 0; i < list.length; i++) {
      var z = str(list[i]);
      var info = ZONE_INFO[z];
      if (!info) { violations.push({ index: i, zone: z, reason: 'unknown_zone' }); continue; }
      if (visited[z]) continue;                 /* 이미 지나온 곳 재방문 OK */
      if (info.isBoss) {
        var st = STAGE_SEQUENCE[info.stageIndex];
        if (!stageCleared(st, visited)) {
          violations.push({ index: i, zone: z, reason: 'boss_before_stage_cleared', missing: stageMissing(st, visited) });
          continue;
        }
        visited[z] = true; continue;
      }
      var expected = firstUnvisitedRequired(visited);
      if (expected === z) { visited[z] = true; continue; }
      var reason = 'zone_skipped';
      if (expected && ZONE_INFO[expected] && info.stageIndex > ZONE_INFO[expected].stageIndex) reason = 'stage_out_of_order';
      violations.push({ index: i, zone: z, reason: reason, expected: expected });
      visited[z] = true;
    }
    var next = firstUnvisitedRequired(visited);
    return { ok: violations.length === 0, violations: violations, visited: Object.keys(visited), nextRequired: next };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     2. 대사팩 · 스토리 도감 연동 (소문 → 지역 필터 → targetMob → 성향 반응 → 도감)
     ───────────────────────────────────────────────────────────────────────── */
  function getPack() {
    if (CONFIG.dialoguePack) return CONFIG.dialoguePack;
    if (global.JIU_DIALOGUE_V1) return global.JIU_DIALOGUE_V1;
    return null;
  }
  function packLines(category) {
    var p = getPack();
    return (p && Array.isArray(p[category])) ? p[category] : [];
  }
  function findLine(category, event, trait) {
    var lines = packLines(category);
    var t = trait == null ? '' : String(trait);
    var a = TRAIT_ALIASES[t] || t;
    var i, l;
    for (i = 0; i < lines.length; i++) {
      l = lines[i];
      if (l.event === event && (l.trait === t || l.trait === a)) return l;
    }
    for (i = 0; i < lines.length; i++) {
      l = lines[i];
      if (l.event === event) return l;
    }
    return null;
  }
  function getMemorialLines() {
    return {
      duel_injury: findLine('fatal_memorial', 'duel_injury'),
      injury_apology: findLine('fatal_memorial', 'injury_apology'),
      recovery: findLine('fatal_memorial', 'recovery'),
      life_declare: findLine('fatal_memorial', 'life_duel_declare'),
      life_permission: findLine('fatal_memorial', 'life_duel_permission'),
      life_mediation: findLine('fatal_memorial', 'life_duel_mediation'),
      memorial: findLine('fatal_memorial', 'memorial'),
      keepsake: findLine('fatal_memorial', 'keepsake_inherit'),
      comrade: findLine('fatal_memorial', 'memorial_comrade'),
      corpse_collector: findLine('fatal_memorial', 'corpse_collector')
    };
  }
  function getZoneScope(pack, originTown) {
    if (!pack || !pack.meta || !pack.meta.npcZoneScope || !originTown) return null;
    return pack.meta.npcZoneScope[originTown] || null;
  }
  function isChatterboxNpc(npcId) {
    var pack = getPack();
    if (!pack || !pack.meta || !pack.meta.chatterboxRule || !npcId) return false;
    var ids = pack.meta.chatterboxRule.chatterboxNpcIds || [];
    return ids.indexOf(String(npcId)) >= 0;
  }

  /* rumorCandidates — originTown 지역(npcZoneScope.allowedZones) + 레벨 밴드 필터 */
  function rumorCandidates(opts) {
    opts = opts || {};
    var pack = opts.pack || getPack();
    if (!pack || !Array.isArray(pack.level_rumors_100)) return [];
    var level = num(opts.level, 1);
    var originTown = opts.originTown || null;
    var scope = getZoneScope(pack, originTown);
    var allowed = (scope && Array.isArray(scope.allowedZones)) ? scope.allowedZones : null;
    var exclude = {};
    if (opts.excludeIds) {
      if (Array.isArray(opts.excludeIds)) {
        for (var e = 0; e < opts.excludeIds.length; e++) exclude[String(opts.excludeIds[e])] = true;
      } else {
        for (var k in opts.excludeIds) if (hasOwn(opts.excludeIds, k) && opts.excludeIds[k]) exclude[k] = true;
      }
    }
    var out = [];
    for (var i = 0; i < pack.level_rumors_100.length; i++) {
      var r = pack.level_rumors_100[i];
      if (!r || typeof r !== 'object') continue;
      if (originTown && r.originTown !== originTown) continue;
      if (level < num(r.minLv, 0) || level > num(r.maxLv, 999)) continue;
      if (allowed && allowed.indexOf(r.zone) < 0) continue;
      if (r.targetZone && allowed && allowed.indexOf(r.targetZone) < 0) continue;
      if (exclude[r.id]) continue;
      if (!r.targetMob || !r.targetMob.key) continue;
      out.push(r);
    }
    return out;
  }

  /* rollRumor({ level, originTown, rng, excludeIds, index }) → rumor | null */
  function rollRumor(opts) {
    var list = rumorCandidates(opts);
    if (!list.length) return null;
    var idx;
    if (opts && opts.index != null) idx = Math.abs(Math.floor(num(opts.index, 0))) % list.length;
    else idx = Math.floor(rand(opts && opts.rng) * list.length) % list.length;
    return clone(list[idx]);
  }

  function findBanterFor(zone, trait) {
    var lines = packLines('destination_banter');
    var t = trait == null ? '' : String(trait);
    var a = TRAIT_ALIASES[t] || t;
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i];
      if (l.trigger === 'zone_rumor' && l.zone === zone && (l.trait === t || l.trait === a)) return l;
    }
    return null;
  }

  /* rumorReaction(rumor, party) — 성향별 받아치기 (meta.rumorReactionBranch.byTrait) */
  function rumorReaction(rumor, party) {
    if (!rumor) return null;
    var pack = getPack();
    var byTrait = (pack && pack.meta && pack.meta.rumorReactionBranch)
      ? pack.meta.rumorReactionBranch.byTrait : null;
    if (!byTrait) return null;
    party = party || [];
    var best = null, bestScore = -1;
    for (var i = 0; i < party.length; i++) {
      var m = party[i] || {};
      var t = m.trait == null ? '' : String(m.trait);
      var a = TRAIT_ALIASES[t] || t;
      var branch = byTrait[t] || byTrait[a];
      if (!branch) continue;
      var score = 1;
      if (branch.favor && branch.favor.indexOf(rumor.tone) >= 0) score += 2;
      if (m.isLeader) score += 0.5;
      if (score > bestScore) {
        bestScore = score;
        var banter = findBanterFor(rumor.zone, t);
        best = {
          memberId: idOf(m), name: m.name || '', trait: t, key: branch.key,
          text: branch.sample, favor: clone(branch.favor || []), tone: rumor.tone,
          banter: banter ? { id: banter.id, text: banter.text } : null
        };
      }
    }
    return best;
  }

  function buildRumorCodexEntry(rumor) {
    var mob = rumor && rumor.targetMob ? rumor.targetMob : null;
    var title = ((rumor && (rumor.zoneName || rumor.zone)) || '소문') + (mob && mob.name ? ' · ' + mob.name : '');
    return {
      id: 'rumor:' + (rumor && rumor.id != null ? rumor.id : ''),
      category: 'rumor',
      title: title,
      text: rumor ? rumor.text : '',
      zone: rumor ? rumor.zone : null,
      zoneName: rumor ? rumor.zoneName : null,
      tone: rumor ? rumor.tone : null,
      originTown: rumor ? rumor.originTown : null,
      targetMob: mob ? clone(mob) : null,
      glow: rumor && rumor.glow ? clone(rumor.glow) : null
    };
  }

  /* proposalFromRumor — 소문을 10초 결정 제안서로 (보스 입장 여부는 호스트가 isBoss 로 지정) */
  function proposalFromRumor(rumor) {
    var bossHint = false;
    if (rumor) {
      if (rumor.targetZone === 'catacomb_boss' || rumor.targetZone === 'boss_island') bossHint = true;
      if (rumor.targetMob && /boss/i.test(String(rumor.targetMob.key || ''))) bossHint = true;
    }
    return {
      kind: 'travel',
      isBoss: false,
      bossZoneHint: bossHint,
      title: (rumor && (rumor.zoneName || rumor.zone)) || '길 위의 소문',
      text: rumor ? rumor.text : '',
      zone: rumor ? rumor.zone : null,
      targetZone: rumor ? (rumor.targetZone || rumor.zone) : null,
      targetMob: rumor ? clone(rumor.targetMob || null) : null,
      options: [
        { key: 'advance', label: '그 길로 가 보자', tag: 'advance', risk: 'mid', reward: 0 },
        { key: 'hunt', label: '여기 더 둘러보자', tag: 'hunt', risk: 'low', reward: 0 },
        { key: 'return', label: '마을 들렀다 가자', tag: 'return', risk: 'low', reward: 0 }
      ]
    };
  }

  /* rumorFlow — 소문 발동 → 지역 필터 → targetMob → 성향 반응 → 도감 기록 */
  function rumorFlow(opts) {
    opts = opts || {};
    var rumor = opts.rumor ? clone(opts.rumor) : rollRumor(opts);
    if (!rumor) return null;
    var reaction = (opts.reaction !== undefined) ? opts.reaction : rumorReaction(rumor, opts.party || []);
    var chatter = isChatterboxNpc(opts.npcId);
    var codex = opts.codex || CONFIG.codex || null;
    var codexResult = null;
    if (codex) {
      if (typeof codex.recordRumor === 'function') codexResult = codex.recordRumor(rumor);
      else if (typeof codex.discover === 'function') codexResult = codex.discover(buildRumorCodexEntry(rumor));
    }
    return {
      rumor: rumor,
      targetMob: clone(rumor.targetMob || null),
      targetZone: rumor.targetZone || rumor.zone || null,
      targetZoneName: rumor.targetZoneName || rumor.zoneName || '',
      reaction: reaction,
      chatterbox: chatter,
      hintMultiplier: chatter ? 2 : 1,
      codexEntry: buildRumorCodexEntry(rumor),
      codexResult: codexResult,
      proposal: proposalFromRumor(rumor)
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     3. 성향 등급 · 하드코어 자동 진행 · 일반 결투 확률 (순수 함수)
     ───────────────────────────────────────────────────────────────────────── */
  function traitTierOf(member) {
    if (member && typeof member === 'object') {
      var t = member.trait == null ? '' : String(member.trait);
      var a = TRAIT_ALIASES[t] || t;
      if (TRAIT_TIER_TABLE[t]) return TRAIT_TIER_TABLE[t];
      if (TRAIT_TIER_TABLE[a]) return TRAIT_TIER_TABLE[a];
      if (member.traitGrade != null) {
        var g = GRADE_TIER_ALIAS[String(member.traitGrade)];
        if (g) return g;
      }
      if (typeof member.traitTier === 'number' && isFinite(member.traitTier)) {
        if (member.traitTier >= 3) return 'legend';
        if (member.traitTier === 2) return 'hero';
        if (member.traitTier === 1) return 'rare';
        return 'common';
      }
    }
    return 'common';
  }
  function hardcoreDeathRateFor(member) {
    return HARDCORE_TIERS[traitTierOf(member)];
  }
  function rollHardcoreAutoDeath(member, rng) {
    return rand(rng) < hardcoreDeathRateFor(member);
  }

  function defianceRateFor(member) {
    if (!member || member.trait == null) return 0;
    var t = String(member.trait);
    var a = TRAIT_ALIASES[t] || t;
    var r = hasOwn(DEFIANCE_RATES, t) ? DEFIANCE_RATES[t] : DEFIANCE_RATES[a];
    return r || 0;
  }
  function rollDefiance(member, rng) {
    var rate = defianceRateFor(member);
    if (!rate) return false;
    if (member && typeof member.hp === 'number' && member.hp <= 0) return false;
    return rand(rng) < rate;
  }

  function pickLoyalist(party, defier) {
    party = party || [];
    for (var i = 0; i < party.length; i++) {
      var m = party[i];
      if (!m) continue;
      if (defier && idOf(m) === idOf(defier)) continue;
      if (typeof m.hp === 'number' && m.hp <= 0) continue;
      var t = str(m.trait);
      var a = TRAIT_ALIASES[t] || t;
      if (LOYALIST_TRAITS.indexOf(t) >= 0 || LOYALIST_TRAITS.indexOf(a) >= 0) return m;
    }
    return null;
  }

  /* resolveDuelOutcome(opts) — 상태를 건드리지 않는 순수 판정
     opts: { challenger, defender, hardcoreMode?, rng? } */
  function resolveDuelOutcome(opts) {
    opts = opts || {};
    var challenger = opts.challenger || {};
    var defender = opts.defender || {};
    var hardcore = (opts.hardcoreMode !== undefined) ? !!opts.hardcoreMode : !!(ensureState().settings.hardcoreMode);
    var roll = rand(opts.rng);
    var outcome = roll < DUEL_SAFE ? 'safe' : (roll < DUEL_SAFE + DUEL_INJURY ? 'injury' : 'fatal');
    var res = {
      outcome: outcome,
      roll: roll,
      hardcoreMode: hardcore,
      challengerId: idOf(challenger), challengerName: str(challenger.name),
      defenderId: idOf(defender), defenderName: str(defender.name),
      permanentDeath: false, auto: false, injuredId: null, injuredName: '',
      finalHp: null, pendingPermission: null
    };
    if (outcome === 'safe') {
      /* 무사 종료 — 패배자(도전받은 자) HP 1 */
      res.finalHp = {};
      res.finalHp[res.defenderId] = 1;
      res.finalHp[res.challengerId] = Math.max(1, num(challenger.hp, 1));
    } else if (outcome === 'injury') {
      res.injuredId = res.defenderId;
      res.injuredName = res.defenderName;
      res.rest = '아지트 요양';
    } else {
      /* 치명상 */
      if (!hardcore) {
        /* 기본(안전): 영구 사망 건은 100% 마스터님 직접 허락 대기 — 여기서 죽는 사람 0 */
        res.pendingPermission = { type: 'death_permission', hardcoreMode: false };
      } else {
        var rate = hardcoreDeathRateFor(defender);
        var autoRoll = rand(opts.rng);
        res.hardcoreRate = rate;
        res.hardcoreTier = traitTierOf(defender);
        res.hardcoreRoll = autoRoll;
        if (autoRoll < rate) {
          res.permanentDeath = true;
          res.auto = true;
          res.hardcoreAuto = true;
        } else {
          /* 자동 진행 확률에 들지 못하면 곧바로 죽지 않고 마스터님 허락 대기로 넘어간다 */
          res.pendingPermission = { type: 'death_permission', hardcoreMode: true, autoFailed: true };
        }
      }
    }
    return res;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     4. 권한/확인 대기열 (영구 사망 허락 · 생사결 2중 확인)
     ───────────────────────────────────────────────────────────────────────── */
  function lifeDuelOptions(step) {
    if (step === 0) {
      return [
        { key: 'permit', label: '결투 허락 (패배 시 영구 사망)' },
        { key: 'mediate', label: '중재한다' }
      ];
    }
    return [
      { key: 'confirm', label: '정말 허락 — 목숨을 건 결투를 시작한다' },
      { key: 'mediate', label: '중재한다' }
    ];
  }

  function createPermission(type, data, now) {
    ensureState();
    data = data || {};
    var id = 'perm_' + (++S.permSeq);
    var p = {
      id: id, type: type, status: 'pending', createdAt: now, confirmStep: 0,
      options: [], outcome: null
    };
    if (type === 'death_permission') {
      p.victim = clone(data.victim || {});
      p.challenger = clone(data.challenger || {});
      p.source = data.source || 'duel';
      p.options = [
        { key: 'permit', label: '영구 사망 감수 / 결투 허락' },
        { key: 'intervene', label: '긴급 치료·중재' }
      ];
    } else if (type === 'life_duel') {
      p.challenger = clone(data.challenger || {});
      p.defender = clone(data.defender || {});
      p.reason = data.reason || '';
      p.declareLine = data.declareLine ? clone(data.declareLine) : null;
      p.options = lifeDuelOptions(0);
    }
    S.permissions[id] = p;
    return p;
  }

  function recordCodexMemorial(memorial, at) {
    if (!CONFIG.codex) return null;
    try {
      if (typeof CONFIG.codex.recordMemorial === 'function') return CONFIG.codex.recordMemorial(memorial, at);
    } catch (e) { /* ignore */ }
    return null;
  }

  function executePermanentDeath(victim, info) {
    ensureState();
    info = info || {};
    var now = num(info.at, nowOf());
    var lines = getMemorialLines();
    var memId = 'mem_' + (++S.memSeq);
    var victimName = (victim && victim.name) ? String(victim.name) : '이름 없는 동료';
    var memorial = {
      id: memId,
      victimId: victim && victim.id != null ? String(victim.id) : null,
      victimName: victimName,
      cause: info.cause || 'duel',
      at: now,
      title: victimName + '의 추모비',
      memorialText: lines.memorial ? lines.memorial.text : '',
      keepsakeText: lines.keepsake ? lines.keepsake.text : '',
      comradeText: lines.comrade ? lines.comrade.text : ''
    };
    var res = {
      permanentDeath: true,
      masterPermitted: !!info.masterPermitted,
      auto: !!info.auto,
      hardcoreAuto: !!info.auto,
      victimId: memorial.victimId,
      victimName: victimName,
      memorial: memorial,
      at: now
    };
    recordCodexMemorial(memorial, now);
    fire('onDeath', res);
    return res;
  }

  /* resolveStandardDuel(opts) — 거역 직후 충신 결투 등 일반 1:1 결투 (상태 반영) */
  function resolveStandardDuel(opts) {
    ensureState();
    opts = opts || {};
    var now = nowOf(opts.now);
    var challenger = opts.challenger || {};
    var defender = opts.defender || {};
    var out = resolveDuelOutcome({
      challenger: challenger, defender: defender,
      hardcoreMode: opts.hardcoreMode, rng: opts.rng
    });
    out.at = now;
    if (opts.record === false) return out;

    S.stats.duels++;
    if (out.outcome === 'safe') S.stats.duelSafe++;
    else if (out.outcome === 'injury') S.stats.duelInjury++;
    else S.stats.duelFatal++;

    var lines = getMemorialLines();
    if (out.outcome === 'injury') {
      out.lines = [];
      if (lines.duel_injury) out.lines.push(clone(lines.duel_injury));
      if (lines.injury_apology) out.lines.push(clone(lines.injury_apology));
    }
    if (out.outcome === 'fatal') {
      if (out.permanentDeath) {
        /* 하드코어 모드 ON + 성향 등급 자동 진행 확률 통과 → 즉시 영구 사망 */
        var death = executePermanentDeath(defender, {
          cause: 'duel_hardcore_auto', at: now, masterPermitted: false, auto: true
        });
        out.memorial = death.memorial;
        out.lines = [];
        if (lines.memorial) out.lines.push(clone(lines.memorial));
        if (lines.keepsake) out.lines.push(clone(lines.keepsake));
        S.stats.deaths++;
        S.stats.hardcoreAutoDeaths++;
      } else if (out.pendingPermission) {
        /* 영구 사망 허락 대기 — 마스터님이 [허락] 또는 [긴급 치료·중재] 를 고를 때까지 죽지 않는다 */
        var perm = createPermission('death_permission', {
          victim: defender, challenger: challenger, source: opts.context || 'duel'
        }, now);
        out.permissionId = perm.id;
        out.pendingPermission = clone(perm);
      }
    }

    pushHistory({
      type: 'duel', id: 'duel_' + (++S.duelSeq), at: now, outcome: out.outcome,
      challengerId: out.challengerId, defenderId: out.defenderId,
      permanentDeath: out.permanentDeath, auto: out.auto,
      permissionId: out.permissionId || null
    });
    fire('onDuel', out);
    return out;
  }

  /* requestLifeDuel({ challenger, defender, reason }) — 목숨을 건 결투(생사결) 청원 (confirmStep 0) */
  function requestLifeDuel(opts, nowMs) {
    ensureState();
    opts = opts || {};
    var now = nowOf(nowMs);
    var decl = findLine('fatal_memorial', 'life_duel_declare');
    var perm = createPermission('life_duel', {
      challenger: opts.challenger || {},
      defender: opts.defender || {},
      reason: opts.reason || '',
      declareLine: decl ? clone(decl) : null
    }, now);
    return clone(perm);
  }

  /* startLifeDuel(permId) — confirmStep === 2 (2중 확인 완료) 일 때만 시작 가능 */
  function startLifeDuel(permId, opts) {
    ensureState();
    opts = opts || {};
    var p = S.permissions[permId];
    if (!p) return { ok: false, reason: 'not_found' };
    if (p.type !== 'life_duel') return { ok: false, reason: 'not_life_duel' };
    if (p.status !== 'pending') return { ok: false, reason: 'already_resolved', status: p.status };
    if (p.confirmStep < 2) {
      return { ok: false, reason: 'double_confirm_required', confirmStep: p.confirmStep };
    }
    var now = nowOf(opts.now);
    var c = p.challenger || {}, d = p.defender || {};
    var pc = Math.max(0.0001, num(c.power, 1));
    var pd = Math.max(0.0001, num(d.power, 1));
    var challengerWins = rand(opts.rng) < (pc / (pc + pd));
    var winner = challengerWins ? c : d;
    var loser = challengerWins ? d : c;
    var death = executePermanentDeath(loser, {
      cause: 'life_duel', at: now, masterPermitted: true, auto: false
    });
    S.stats.lifeDuels++;
    S.stats.deaths++;
    S.stats.masterPermittedDeaths++;
    var lines = getMemorialLines();
    var res = {
      ok: true, lifeDuel: true, permId: p.id,
      winnerId: idOf(winner), winnerName: str(winner.name),
      loserId: idOf(loser), loserName: str(loser.name), loserHp: 0,
      permanentDeath: true, masterPermitted: true, auto: false,
      memorial: death.memorial, at: now, lines: []
    };
    if (lines.life_declare) res.lines.push(clone(lines.life_declare));
    if (lines.life_permission) res.lines.push(clone(lines.life_permission));
    if (lines.memorial) res.lines.push(clone(lines.memorial));
    if (lines.keepsake) res.lines.push(clone(lines.keepsake));

    p.status = 'resolved';
    p.outcome = clone(res);
    pushHistory({
      type: 'life_duel', id: p.id, at: now, winnerId: res.winnerId,
      loserId: res.loserId, permanentDeath: true
    });
    fire('onDuel', res);
    return res;
  }

  /* answerPermission(permId, key, nowMs, opts) — 영구 사망 허락 / 생사결 이중 확인 응답 */
  function answerPermission(permId, key, nowMs, opts) {
    ensureState();
    opts = opts || {};
    var p = S.permissions[permId];
    if (!p) return { ok: false, reason: 'not_found' };
    if (p.status !== 'pending') return { ok: false, reason: 'not_pending', status: p.status, outcome: clone(p.outcome) };
    var now = nowOf(nowMs);
    var k = str(key);
    var opt = null;
    for (var i = 0; i < p.options.length; i++) if (p.options[i].key === k) opt = p.options[i];
    if (!opt) return { ok: false, reason: 'invalid_option', options: clone(p.options) };

    if (p.type === 'death_permission') {
      if (k === 'permit') {
        var death = executePermanentDeath(p.victim, {
          cause: opts.cause || 'duel_verdict', at: now, masterPermitted: true, auto: false
        });
        var lines = getMemorialLines();
        death.lines = [];
        if (lines.memorial) death.lines.push(clone(lines.memorial));
        if (lines.keepsake) death.lines.push(clone(lines.keepsake));
        p.status = 'granted';
        p.outcome = clone(death);
        S.stats.deaths++;
        S.stats.masterPermittedDeaths++;
        pushHistory({ type: 'death_permission', id: p.id, at: now, granted: true, victimId: death.victimId });
        return { ok: true, permission: clone(p), outcome: death };
      }
      if (k === 'intervene') {
        var lines2 = getMemorialLines();
        var out = {
          permanentDeath: false, intervened: true, injured: true,
          victimId: p.victim && p.victim.id != null ? String(p.victim.id) : null,
          victimName: p.victim && p.victim.name ? String(p.victim.name) : '',
          text: lines2.recovery ? lines2.recovery.text : '',
          at: now
        };
        p.status = 'intervened';
        p.outcome = clone(out);
        S.stats.interventions++;
        pushHistory({ type: 'death_permission', id: p.id, at: now, granted: false, intervened: true });
        return { ok: true, permission: clone(p), outcome: out };
      }
    }

    if (p.type === 'life_duel') {
      if (k === 'mediate') {
        var lines3 = getMemorialLines();
        var out2 = {
          lifeDuel: true, mediated: true, permanentDeath: false,
          text: lines3.life_mediation ? lines3.life_mediation.text : '', at: now
        };
        p.status = 'mediated';
        p.outcome = clone(out2);
        S.stats.lifeDuelMediated++;
        pushHistory({ type: 'life_duel', id: p.id, at: now, mediated: true });
        return { ok: true, permission: clone(p), outcome: out2 };
      }
      if (p.confirmStep === 0 && k === 'permit') {
        /* 1차 확인 통과 → 2차 확인 단계로 (아직 시작 불가) */
        p.confirmStep = 1;
        p.options = lifeDuelOptions(1);
        return {
          ok: true, permission: clone(p), confirmStep: 1,
          needsSecondConfirm: true, options: clone(p.options)
        };
      }
      if (p.confirmStep === 1 && k === 'confirm') {
        /* 2차 확인 통과 (confirmStep = 2) → 비로소 시작 */
        p.confirmStep = 2;
        return startLifeDuel(p.id, opts);
      }
    }
    return { ok: false, reason: 'invalid_option', options: clone(p.options) };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     5. 10초 의사결정 머신
     ───────────────────────────────────────────────────────────────────────── */
  function normalizeOptions(options) {
    if (!Array.isArray(options) || !options.length) return clone(DEFAULT_OPTIONS);
    var out = [];
    var seen = {};
    for (var i = 0; i < options.length; i++) {
      var o = options[i] || {};
      var key = o.key != null ? String(o.key) : ('opt' + (i + 1));
      if (seen[key]) continue;
      seen[key] = true;
      var tag = o.tag != null ? String(o.tag) : '';
      var risk = (o.risk === 'low' || o.risk === 'mid' || o.risk === 'high') ? o.risk : riskFromTag(tag);
      out.push({
        key: key,
        label: o.label != null ? String(o.label) : key,
        tag: tag,
        risk: risk,
        reward: typeof o.reward === 'number' ? o.reward : 0
      });
    }
    return out.length ? out : clone(DEFAULT_OPTIONS);
  }
  function riskFromTag(tag) {
    if (tag === 'boss') return 'high';
    if (tag === 'advance') return 'mid';
    return 'low';
  }
  function findOption(d, key) {
    for (var i = 0; i < d.options.length; i++) if (d.options[i].key === String(key)) return d.options[i];
    return null;
  }

  /* createDecision(proposal, nowMs)
     proposal: { id?, kind?, title?, text?, isBoss?, delegateToLeader?, options?,
                 party?, leaderId?, zone?, targetZone?, targetMob?, threat?, partyPower?, meta? } */
  function createDecision(proposal, nowMs) {
    ensureState();
    proposal = proposal || {};
    var now = nowOf(nowMs);
    var id = proposal.id != null ? String(proposal.id) : ('dec_' + (++S.seq));
    var isBoss = !!proposal.isBoss || proposal.kind === 'boss';
    var direct = isBoss && S.settings.bossConfirmMode !== 'leader' && !proposal.delegateToLeader;
    var d = {
      id: id,
      kind: proposal.kind || (isBoss ? 'boss' : 'travel'),
      title: proposal.title || '',
      text: proposal.text || '',
      isBoss: isBoss,
      directConfirmRequired: direct,
      delegateToLeader: !!proposal.delegateToLeader,
      options: normalizeOptions(proposal.options),
      zone: proposal.zone || null,
      targetZone: proposal.targetZone || null,
      targetMob: proposal.targetMob || null,
      threat: typeof proposal.threat === 'number' ? proposal.threat : null,
      partyPower: typeof proposal.partyPower === 'number' ? proposal.partyPower : null,
      party: clone(proposal.party || []),
      leaderId: proposal.leaderId != null ? String(proposal.leaderId) : null,
      meta: proposal.meta ? clone(proposal.meta) : null,
      createdAt: now,
      deadline: now + TIMER_MS,
      timedOutAt: null,
      status: 'pending_master',
      result: null
    };
    S.decisions[id] = d;
    S.stats.decisions++;
    pruneDecisions();
    if (CONFIG.autoSave) save();
    return d;
  }

  function getDecision(id) {
    ensureState();
    return hasOwn(S.decisions, String(id)) ? clone(S.decisions[String(id)]) : null;
  }
  function listPending() {
    ensureState();
    var out = [];
    var ids = Object.keys(S.decisions);
    for (var i = 0; i < ids.length; i++) {
      var d = S.decisions[ids[i]];
      if (d && (d.status === 'pending_master' || d.status === 'awaiting_boss_confirm')) out.push(clone(d));
    }
    return out;
  }
  function listPermissions(filter) {
    ensureState();
    var out = [];
    var ids = Object.keys(S.permissions);
    for (var i = 0; i < ids.length; i++) {
      var p = S.permissions[ids[i]];
      if (!p) continue;
      if (filter && filter.status && p.status !== filter.status) continue;
      if (filter && filter.type && p.type !== filter.type) continue;
      out.push(clone(p));
    }
    return out;
  }
  function getPermission(id) {
    ensureState();
    return hasOwn(S.permissions, String(id)) ? clone(S.permissions[String(id)]) : null;
  }

  function pickAcceptReaction(party) {
    var lines = [];
    var all = packLines('destination_banter');
    for (var i = 0; i < all.length; i++) if (all[i].trigger === 'master_accept_10s') lines.push(all[i]);
    if (!lines.length) return null;
    party = party || [];
    for (var m = 0; m < party.length; m++) {
      var mem = party[m] || {};
      var t = str(mem.trait);
      var a = TRAIT_ALIASES[t] || t;
      for (var j = 0; j < lines.length; j++) {
        if (lines[j].trait === t || lines[j].trait === a) {
          return { memberId: idOf(mem), name: str(mem.name), trait: t, text: lines[j].text, lineId: lines[j].id };
        }
      }
    }
    return { memberId: null, name: '', trait: lines[0].trait || '', text: lines[0].text, lineId: lines[0].id };
  }

  /* 거역 굴림 — 파티원 순서대로 성향 확률(5~10%) 판정, 첫 거역자 발생 시 충신 결투 연계 */
  function rollPartyDefiance(party, now) {
    party = party || [];
    for (var i = 0; i < party.length; i++) {
      var m = party[i];
      if (!m) continue;
      if (!rollDefiance(m)) continue;
      var line = findLine('defiance_duel', 'defiance', m.trait);
      var out = {
        memberId: idOf(m), memberName: str(m.name), trait: str(m.trait),
        rate: defianceRateFor(m),
        text: line ? line.text : '', lineId: line ? line.id : null,
        loyalist: null, duel: null
      };
      S.stats.defiances++;
      var loyalist = pickLoyalist(party, m);
      if (loyalist) {
        var chLine = findLine('defiance_duel', 'duel_challenge', loyalist.trait);
        out.loyalist = {
          id: idOf(loyalist), name: str(loyalist.name), trait: str(loyalist.trait),
          text: chLine ? chLine.text : '', lineId: chLine ? chLine.id : null
        };
        var duel = resolveStandardDuel({
          challenger: loyalist, defender: m, context: 'defiance', now: now
        });
        if (duel.outcome === 'safe') {
          var v = findLine('defiance_duel', 'duel_victory_lecture', loyalist.trait);
          var r = findLine('defiance_duel', 'duel_defeat_reflect', m.trait);
          duel.victoryLine = v ? { id: v.id, text: v.text, trait: v.trait } : null;
          duel.reflectLine = r ? { id: r.id, text: r.text, trait: r.trait } : null;
        }
        out.duel = duel;
      }
      return out;
    }
    return null;
  }

  function summarizeResult(result) {
    var rec = {
      type: 'decision', id: result.id, at: result.at, decidedBy: result.decidedBy,
      optionKey: result.optionKey, elapsed: result.elapsed
    };
    if (result.reason) rec.reason = result.reason;
    if (result.defiance) {
      rec.defiance = { memberId: result.defiance.memberId, trait: result.defiance.trait };
      if (result.defiance.duel) {
        rec.defiance.duelOutcome = result.defiance.duel.outcome;
        rec.defiance.permissionId = result.defiance.duel.permissionId || null;
        rec.defiance.permanentDeath = !!result.defiance.duel.permanentDeath;
      }
    }
    return rec;
  }

  function finalizeMasterDecision(d, opt, now, elapsed, decidedBy) {
    var party = d.party || [];
    var reaction = pickAcceptReaction(party);
    var defiance = rollPartyDefiance(party, now);
    var result = {
      id: d.id, decidedBy: decidedBy, optionKey: opt.key, optionLabel: opt.label,
      elapsed: elapsed, reaction: reaction, defiance: defiance,
      status: 'decided', at: now
    };
    d.status = 'decided';
    d.elapsedAt = now;
    d.result = result;
    S.stats.masterAccepted++;
    pushHistory(summarizeResult(result));
    fire('onDecision', result);
    if (CONFIG.autoSave) save();
    return { ok: true, result: result, decision: d };
  }

  /* submitMasterAnswer(id, optionKey, nowMs) — 10초 이내 응답이면 최우선 수용 */
  function submitMasterAnswer(id, optionKey, nowMs) {
    ensureState();
    var d = S.decisions[String(id)];
    if (!d) return { ok: false, reason: 'not_found' };
    if (d.status === 'decided') return { ok: false, reason: 'already_decided', status: d.status, result: clone(d.result) };
    if (d.status !== 'pending_master' && d.status !== 'awaiting_boss_confirm') {
      return { ok: false, reason: 'not_pending', status: d.status };
    }
    var opt = findOption(d, optionKey);
    if (!opt) return { ok: false, reason: 'invalid_option' };
    var now = nowOf(nowMs);
    var elapsed = now - d.createdAt;
    if (d.status === 'pending_master' && elapsed > TIMER_MS) {
      /* 10초가 지났다 — 마스터님 응답은 늦었다(리더 판단 tick 대상) */
      return { ok: false, reason: 'timeout', elapsed: elapsed, deadline: d.deadline };
    }
    var decidedBy = (d.status === 'awaiting_boss_confirm') ? 'boss_master_late' : 'master';
    return finalizeMasterDecision(d, opt, now, elapsed, decidedBy);
  }

  /* ── 리더 자율 판단 ─────────────────────────────────────────────────────── */
  function findLeader(party, leaderId) {
    party = party || [];
    var i;
    if (leaderId != null) {
      for (i = 0; i < party.length; i++) if (party[i] && idOf(party[i]) === String(leaderId)) return party[i];
    }
    for (i = 0; i < party.length; i++) if (party[i] && party[i].isLeader) return party[i];
    return party.length ? party[0] : null;   /* 맨 위 첫 줄이 리더 */
  }

  function partyMetrics(party, d) {
    var n = party.length;
    var sum = 0, min = 1, potionTotal = 0, potionKnown = false, bondSum = 0, bondN = 0, alive = 0;
    for (var i = 0; i < n; i++) {
      var m = party[i] || {};
      var ratio = 1;
      if (typeof m.hp === 'number' && typeof m.maxHp === 'number' && m.maxHp > 0) ratio = clamp01(m.hp / m.maxHp);
      else if (typeof m.hpRatio === 'number') ratio = clamp01(m.hpRatio);
      sum += ratio;
      if (ratio < min) min = ratio;
      if (typeof m.hp !== 'number' || m.hp > 0) alive++;
      if (typeof m.potions === 'number') { potionKnown = true; potionTotal += Math.max(0, m.potions); }
      if (typeof m.relation === 'number') { bondSum += clamp01(m.relation); bondN++; }
      else if (typeof m.loyalty === 'number') { bondSum += clamp01(m.loyalty); bondN++; }
      else if (typeof m.affinity === 'number') { bondSum += clamp01(m.affinity); bondN++; }
    }
    var avgHp = n ? sum / n : 1;
    var avgBond = bondN ? bondSum / bondN : 0.5;
    var powerRatio = null;
    if (typeof d.partyPower === 'number' && typeof d.threat === 'number' && d.threat > 0) {
      powerRatio = d.partyPower / d.threat;
    }
    return {
      count: n, alive: alive, avgHp: avgHp, minHp: min,
      potionTotal: potionTotal, potionKnown: potionKnown,
      potionsPerMember: n ? potionTotal / n : 0,
      avgBond: avgBond, powerRatio: powerRatio, supplyLow: false
    };
  }

  function pickByTags(options, tags) {
    for (var t = 0; t < tags.length; t++) {
      for (var i = 0; i < options.length; i++) {
        if (options[i].tag === tags[t]) return options[i];
      }
    }
    return null;
  }
  function pickLowestRisk(options) {
    var best = options[0], bestScore = 9;
    for (var i = 0; i < options.length; i++) {
      var r = RISK_SCORE[options[i].risk];
      if (r == null) r = 1;
      if (r < bestScore) { bestScore = r; best = options[i]; }
    }
    return best;
  }

  /* leaderDecide(d, party) — 성향 · 관계 · 전투력 · HP · 물약 잔량 기반 자율 결정 */
  function leaderDecide(d, party) {
    party = party || [];
    var m = partyMetrics(party, d);
    var leader = findLeader(party, d.leaderId);
    var trait = leader ? str(leader.trait) : '';
    m.supplyLow = (m.avgHp < 0.55) || (m.minHp < 0.30) ||
                  (m.potionKnown && m.potionsPerMember < 1) ||
                  (m.avgBond >= 0.6 && m.minHp < 0.35);

    if (m.supplyLow) {
      var safeOpt = pickByTags(d.options, ['return', 'rest', 'retreat']) || pickLowestRisk(d.options);
      return {
        optionKey: safeOpt.key, option: safeOpt, code: 'supply_low',
        metrics: m, scores: null, appetite: null, leader: leader
      };
    }

    var appetite = hasOwn(TRAIT_APPETITE, trait) ? TRAIT_APPETITE[trait] : 0.4;
    var scores = [];
    var best = -Infinity, bestIdx = 0;
    for (var i = 0; i < d.options.length; i++) {
      var o = d.options[i];
      var risk = hasOwn(RISK_SCORE, o.risk) ? RISK_SCORE[o.risk] : 1;
      var s = appetite * risk * 1.5;
      s += (typeof o.reward === 'number' ? o.reward : 0) * (trait === '탐욕' ? 1.2 : 0.35);
      if (m.powerRatio != null) {
        if (m.powerRatio < 0.75) s -= risk * 1.2 * (0.6 + Math.max(0, appetite) * 0.4);
        else if (m.powerRatio > 1.25) s += risk * 0.4 * Math.max(0.2, appetite);
      }
      if (o.tag === 'advance') s += 0.2 * Math.max(0, appetite) + (trait === '기사도' ? 0.3 : 0);
      if (o.tag === 'hunt') s += 0.1 * (trait === '탐욕' ? 1 : 0.3);
      if (o.tag === 'boss') {
        s += (trait === '호전적' || trait === '호전' || trait === '기사도' || trait === '광신' ||
              trait === '살인자' || trait === '광기') ? 0.4 : -0.1;
      }
      scores.push(Math.round(s * 1000) / 1000);
      if (s > best) { best = s; bestIdx = i; }
    }
    var opt = d.options[bestIdx];
    var code = (m.powerRatio != null && m.powerRatio < 0.75 && (opt.tag === 'hunt' || opt.tag === 'return'))
      ? 'cautious' : (opt.tag || 'advance');
    return {
      optionKey: opt.key, option: opt, code: code,
      metrics: m, scores: scores, appetite: appetite, leader: leader
    };
  }

  function chooseLeaderLine(dec, leader) {
    var all = packLines('destination_banter');
    var lines = [];
    for (var i = 0; i < all.length; i++) if (all[i].trigger === 'leader_decide_10s') lines.push(all[i]);
    var trait = leader ? str(leader.trait) : '';
    var traitA = TRAIT_ALIASES[trait] || trait;

    function lineByTrait(t) {
      for (var j = 0; j < lines.length; j++) if (lines[j].trait === t) return lines[j];
      return null;
    }
    var pick = null;
    if (dec.code === 'supply_low') {
      pick = lineByTrait('냉정');                       /* d38: 물약이 절반 아래 → 마을 귀환 */
    } else if (dec.code === 'advance' || dec.code === 'boss') {
      if (trait === '냉정') pick = null;                /* d38 은 귀환 대사라 advance 에 쓰지 않는다 */
      else pick = lineByTrait(trait) || lineByTrait(traitA);
    }
    if (pick) return { text: pick.text, lineId: pick.id, trait: pick.trait };

    var key = (dec.code === 'cautious') ? 'cautious' : (dec.option && dec.option.tag ? dec.option.tag : 'advance');
    if (!hasOwn(LEADER_FALLBACK_LINES, key)) key = 'advance';
    return { text: LEADER_FALLBACK_LINES[key], lineId: null, trait: trait || null };
  }

  function leaderFinalize(d, now) {
    var party = d.party || [];
    var dec = leaderDecide(d, party);
    var opt = dec.option;
    var leader = dec.leader;
    var line = chooseLeaderLine(dec, leader);
    var result = {
      id: d.id, decidedBy: 'leader', optionKey: opt.key, optionLabel: opt.label,
      elapsed: now - d.createdAt, reason: dec.code,
      metrics: clone(dec.metrics), scores: clone(dec.scores),
      leader: leader ? { id: idOf(leader), name: str(leader.name), trait: str(leader.trait) } : null,
      reaction: line,
      defiance: null,
      status: 'decided', at: now
    };
    d.status = 'decided';
    d.elapsedAt = now;
    d.result = result;
    S.stats.leaderDecided++;
    pushHistory(summarizeResult(result));
    fire('onDecision', result);
    return result;
  }

  /* tick(nowMs) — 10초 지난 미응답 건 처리 (보스 직접 확인은 대기 유지, 옵션 위임은 리더 판단) */
  function tick(nowMs) {
    ensureState();
    var now = nowOf(nowMs);
    var results = [], waiting = [];
    var ids = Object.keys(S.decisions);
    for (var i = 0; i < ids.length; i++) {
      var d = S.decisions[ids[i]];
      if (!d || d.status !== 'pending_master') continue;
      if (now < d.deadline) continue;
      if (d.isBoss && d.directConfirmRequired && !d.delegateToLeader) {
        d.status = 'awaiting_boss_confirm';
        d.timedOutAt = now;
        S.stats.bossWaits++;
        waiting.push(d.id);
        fire('onBossAwait', { id: d.id, at: now });
        continue;
      }
      results.push(leaderFinalize(d, now));
    }
    if (CONFIG.autoSave && (results.length || waiting.length)) save();
    return {
      now: now,
      timedOut: results.map(function (r) { return r.id; }),
      results: results,
      waiting: waiting
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     6. 설정 · 저장 · 복원
     ───────────────────────────────────────────────────────────────────────── */
  function setHardcoreMode(on) {
    ensureState();
    S.settings.hardcoreMode = !!on;
    if (CONFIG.autoSave) save();
    return clone(S.settings);
  }
  function setBossConfirmMode(mode) {
    ensureState();
    S.settings.bossConfirmMode = (mode === 'leader') ? 'leader' : 'master';
    if (CONFIG.autoSave) save();
    return clone(S.settings);
  }
  function getSettings() { ensureState(); return clone(S.settings); }
  function getStats() { ensureState(); return clone(S.stats); }
  function getHistory() { ensureState(); return clone(S.history); }

  function exportState() { ensureState(); return clone(S); }
  function importState(obj) {
    var src = obj;
    if (typeof src === 'string') {
      try { src = JSON.parse(src); } catch (e) { return false; }
    }
    if (!src || typeof src !== 'object') return false;
    var st = defaultState();
    st.seq = num(src.seq, 0); st.permSeq = num(src.permSeq, 0);
    st.duelSeq = num(src.duelSeq, 0); st.memSeq = num(src.memSeq, 0);
    if (src.settings && typeof src.settings === 'object') {
      st.settings.hardcoreMode = !!src.settings.hardcoreMode;
      st.settings.bossConfirmMode = src.settings.bossConfirmMode === 'leader' ? 'leader' : 'master';
    }
    if (src.stats && typeof src.stats === 'object') {
      var def = defaultStats();
      for (var k in def) if (hasOwn(def, k)) st.stats[k] = num(src.stats[k], 0);
    }
    if (src.decisions && typeof src.decisions === 'object') st.decisions = clone(src.decisions);
    if (src.permissions && typeof src.permissions === 'object') st.permissions = clone(src.permissions);
    if (Array.isArray(src.history)) st.history = clone(src.history).slice(-MAX_HISTORY);
    S = st;
    return true;
  }
  function save() { ensureState(); return storageSet(STORAGE_KEY, JSON.stringify(S)); }
  function load() {
    var raw = storageGet(STORAGE_KEY);
    if (!raw) { S = defaultState(); return false; }
    var ok = importState(raw);
    if (!ok) S = defaultState();
    return ok;
  }
  function reset() {
    S = defaultState();
    return S;
  }

  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = (typeof cfg.now === 'function') ? cfg.now : null;
    if (cfg.rng !== undefined) CONFIG.rng = (typeof cfg.rng === 'function') ? cfg.rng : null;
    if (cfg.storage !== undefined) CONFIG.storage = cfg.storage || null;
    if (cfg.dialoguePack !== undefined) CONFIG.dialoguePack = cfg.dialoguePack || null;
    if (cfg.codex !== undefined) CONFIG.codex = cfg.codex || null;
    if (cfg.autoSave !== undefined) CONFIG.autoSave = !!cfg.autoSave;
    if (cfg.hooks && typeof cfg.hooks === 'object') {
      for (var k in cfg.hooks) if (hasOwn(cfg.hooks, k)) CONFIG.hooks[k] = cfg.hooks[k];
    }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.rng = null; CONFIG.storage = null;
    CONFIG.dialoguePack = null; CONFIG.codex = null; CONFIG.hooks = {}; CONFIG.autoSave = false;
    MEM_STORE = {}; S = null;
  }
  function state() { return ensureState(); }

  /* ─────────────────────────────────────────────────────────────────────────
     7. 공개 API
     ───────────────────────────────────────────────────────────────────────── */
  var api = {
    VERSION: VERSION,
    SCHEMA: SCHEMA,
    STORAGE_KEY: STORAGE_KEY,
    TIMER_MS: TIMER_MS,

    /* 상수 */
    DEFIANCE_RATES: DEFIANCE_RATES,
    DEFIANT_TRAITS: DEFIANT_TRAITS,
    LOYALIST_TRAITS: LOYALIST_TRAITS,
    DUEL_SAFE: DUEL_SAFE,
    DUEL_INJURY: DUEL_INJURY,
    DUEL_FATAL: DUEL_FATAL,
    HARDCORE_TIERS: HARDCORE_TIERS,
    HARDCORE_TIER_LABELS: HARDCORE_TIER_LABELS,
    STAGE_SEQUENCE: STAGE_SEQUENCE,
    REQUIRED_ORDER: REQUIRED_ORDER,
    ZONE_NAMES: ZONE_NAMES,
    DEFAULT_OPTIONS: DEFAULT_OPTIONS,

    /* 순차 흐름 */
    getZoneInfo: getZoneInfo,
    nextRequiredZone: nextRequiredZone,
    canEnterZone: canEnterZone,
    validateZoneSequence: validateZoneSequence,

    /* 소문 · 대사팩 · 도감 연동 */
    getDialoguePack: getPack,
    rumorCandidates: rumorCandidates,
    rollRumor: rollRumor,
    rumorReaction: rumorReaction,
    rumorFlow: rumorFlow,
    proposalFromRumor: proposalFromRumor,
    isChatterboxNpc: isChatterboxNpc,

    /* 성향 등급 · 확률 (순수) */
    traitTierOf: traitTierOf,
    hardcoreDeathRateFor: hardcoreDeathRateFor,
    rollHardcoreAutoDeath: rollHardcoreAutoDeath,
    defianceRateFor: defianceRateFor,
    rollDefiance: rollDefiance,
    resolveDuelOutcome: resolveDuelOutcome,
    resolveStandardDuel: resolveStandardDuel,

    /* 10초 의사결정 */
    createDecision: createDecision,
    getDecision: getDecision,
    listPending: listPending,
    submitMasterAnswer: submitMasterAnswer,
    tick: tick,
    leaderDecide: leaderDecide,

    /* 권한 · 생사결 */
    requestLifeDuel: requestLifeDuel,
    startLifeDuel: startLifeDuel,
    answerPermission: answerPermission,
    listPermissions: listPermissions,
    getPermission: getPermission,

    /* 설정 · 상태 */
    setHardcoreMode: setHardcoreMode,
    setBossConfirmMode: setBossConfirmMode,
    getSettings: getSettings,
    getStats: getStats,
    getHistory: getHistory,
    configure: configure,
    resetConfig: resetConfig,
    save: save,
    load: load,
    reset: reset,
    exportState: exportState,
    importState: importState,
    state: state,

    /* 유틸 */
    util: { mulberry32: mulberry32, clone: clone }
  };

  global.Jiu3dLivingDecisions = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this));
