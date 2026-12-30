/* ============================================================================
   《JIU ONLINE》 v5.6.13 — «스토리 도감» (지금 우리들의 이야기 수첩)
   jiu3d_story_codex.js  ·  VERSION 5.6.13  ·  의존성 0 · 0 크레딧
   ────────────────────────────────────────────────────────────────────────────
   · 고유 발견 ID 중복 없이 기록 — 분류 5종:
       rumor(소문) · event(사건) · duel(결투) · memorial(추모비) · npc_rel(인연)
   · 확정 보상 공식 (#63851 · #63871~#63912):
       - 반복 보상: 100개당 최대 HP +1  (피만 반복 · Math.floor(count / 100))
       - 1회 달성 보상 (×10 확장 계단 · 1회씩):
           1,000   → AC -1
           5,000   → 공격력 +1
           10,000  → AC -1
           50,000  → 공격력 +1
           100,000 → AC -1  · 500,000 → 공격력 +1 · 1,000,000 → AC -1 ...
         (generateMilestones(maxThreshold) 로 끝없이 자동 확장)
   · 사용 예 (1줄 통합):
       Jiu3dStoryCodex.configure({ storage: localStorage, hooks: { onDiscover: fn } });
       Jiu3dStoryCodex.load();
       var r  = Jiu3dStoryCodex.discover({ id: 'rumor:rumor_001', category: 'rumor', ... });
       var bw = Jiu3dStoryCodex.getBonus();  // { hpAdd, atkAdd, defAdd, acBonus, ... }
   · 저장: STORAGE_KEY = 'jiu3d_v5613_story_codex' (기존 세이브 키 무수정)
   · 브라우저 전역: window.Jiu3dStoryCodex · CommonJS: module.exports
   ============================================================================ */
(function (global) {
  'use strict';

  var VERSION = '5.6.13';
  var SCHEMA = 'jiu3d_story_codex_v5613';
  var STORAGE_KEY = 'jiu3d_v5613_story_codex';

  /* 분류 5종 — 발견 ID 는 분류와 무관하게 고유하며, 중복 ID 는 재기록되지 않는다 */
  var CATEGORIES = {
    rumor:    { key: 'rumor',    label: '소문',   order: 1 },
    event:    { key: 'event',    label: '사건',   order: 2 },
    duel:     { key: 'duel',     label: '결투',   order: 3 },
    memorial: { key: 'memorial', label: '추모비', order: 4 },
    npc_rel:  { key: 'npc_rel',  label: '인연',   order: 5 }
  };
  var CATEGORY_KEYS = ['rumor', 'event', 'duel', 'memorial', 'npc_rel'];

  /* 확정 보상 상수 */
  var HP_PER_STEP = 100;        /* 반복: 100개당 최대 HP +1 (피만) */
  var LADDER_START = 1000;      /* 1회 달성 계단 시작 */
  var LADDER_FACTOR = 10;       /* ×10 확장 */
  var LADDER_MID = 5;           /* 1,000 → 5,000 → 10,000 → 50,000 ... */
  var MAX_LADDER_EXP = 15;      /* 10^15 까지 (JS 안전 정수 범위) */

  /* ─────────────────────────────────────────────────────────────────────────
     작은 유틸리티
     ───────────────────────────────────────────────────────────────────────── */
  function hasOwn(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }
  function clone(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function num(v, d) { var n = Number(v); return isFinite(n) ? n : (d == null ? 0 : d); }
  function str(v, max) {
    var s = (v == null ? '' : String(v)).replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '');
    return max ? s.slice(0, max) : s;
  }
  function normalizeCount(c) {
    var n = Math.floor(num(c, 0));
    return n < 0 ? 0 : n;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 · 저장소 (호스트가 configure 로 주입)
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,      /* function(){ return ms } */
    storage: null,  /* { getItem(k), setItem(k,v), removeItem(k) } */
    hooks: {},      /* onDiscover · onMilestone · onReward */
    autoSave: true
  };
  var MEM_STORE = {};
  var S = null;

  function nowOf(opt) {
    if (typeof opt === 'number' && isFinite(opt)) return opt;
    if (opt && typeof opt === 'object' && typeof opt.now === 'number') return opt.now;
    return CONFIG.now ? num(CONFIG.now(), 0) : Date.now();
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
  function storageRemove(k) {
    if (CONFIG.storage && typeof CONFIG.storage.removeItem === 'function') {
      try { CONFIG.storage.removeItem(k); return true; } catch (e) { return false; }
    }
    delete MEM_STORE[k]; return true;
  }
  function fire(name, payload) {
    var h = CONFIG.hooks && CONFIG.hooks[name];
    if (typeof h === 'function') { try { h(payload); } catch (e) { /* 호스트 훅 오류는 모듈을 막지 않는다 */ } }
  }

  function defaultState(now) {
    return { v: 1, schema: SCHEMA, discovered: {}, order: [], updatedAt: num(now, 0) };
  }
  function ensureState() {
    if (!S) S = defaultState(nowOf());
    return S;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     1. 보상 공식 (순수 함수 · count 만 알면 언제든 같은 답)
     ───────────────────────────────────────────────────────────────────────── */

  /* ×10 확장 계단: 1000(def) · 5000(atk) · 10000(def) · 50000(atk) · 100000(def) ... */
  function generateMilestones(maxThreshold) {
    var limit = (typeof maxThreshold === 'number' && isFinite(maxThreshold))
      ? maxThreshold : 9007199254740991;
    var out = [];
    for (var k = 3; k <= MAX_LADDER_EXP; k++) {
      var p = Math.pow(LADDER_FACTOR, k);          /* 10^k */
      if (p > limit) break;
      out.push({ threshold: p, stat: 'def', amount: 1, label: 'AC -1' });
      var five = p * LADDER_MID;                   /* 5 × 10^k */
      if (five <= limit) out.push({ threshold: five, stat: 'atk', amount: 1, label: '공격력 +1' });
    }
    return out;
  }

  function milestonesUpTo(count) {
    return generateMilestones(normalizeCount(count));
  }

  function nextMilestone(count) {
    var c = normalizeCount(count);
    for (var k = 3; k <= MAX_LADDER_EXP; k++) {
      var p = Math.pow(LADDER_FACTOR, k);
      var five = p * LADDER_MID;
      if (c < p) return { threshold: p, stat: 'def', label: 'AC -1', remaining: p - c };
      if (c < five) return { threshold: five, stat: 'atk', label: '공격력 +1', remaining: five - c };
    }
    return null;
  }

  /* computeBonus(count) → { count, hpAdd, atkAdd, defAdd, acBonus, milestones, nextMilestone, nextHpAt, hpToNext } */
  function computeBonus(count) {
    var c = normalizeCount(count);
    var earned = milestonesUpTo(c);
    var atkAdd = 0, defAdd = 0;
    for (var i = 0; i < earned.length; i++) {
      if (earned[i].stat === 'atk') atkAdd += earned[i].amount;
      else if (earned[i].stat === 'def') defAdd += earned[i].amount;
    }
    var hpAdd = Math.floor(c / HP_PER_STEP);
    return {
      count: c,
      hpAdd: hpAdd,             /* 최대 HP +hpAdd (반복 · 피만) */
      atkAdd: atkAdd,           /* 공격력 +atkAdd (1회 달성 계단 합) */
      defAdd: defAdd,           /* AC -defAdd (방어 · defAdd +1 = AC -1) */
      acBonus: -defAdd,         /* 표기용: AC 보정 */
      milestones: earned,       /* 이미 달성한 1회 계단 목록 */
      nextMilestone: nextMilestone(c),
      nextHpAt: (hpAdd + 1) * HP_PER_STEP,
      hpToNext: (hpAdd + 1) * HP_PER_STEP - c
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     2. 기록 (discover) — 고유 ID 중복 없음 · 보상 델타 반환
     ───────────────────────────────────────────────────────────────────────── */
  function sanitizeRecord(entry, category, id, at) {
    var rec = {
      id: id,
      category: category,
      title: str(entry.title, 80),
      text: str(entry.text, 400),
      at: at
    };
    if (entry.zone != null) rec.zone = str(entry.zone, 40);
    if (entry.zoneName != null) rec.zoneName = str(entry.zoneName, 60);
    if (entry.tone != null) rec.tone = str(entry.tone, 20);
    if (entry.originTown != null) rec.originTown = str(entry.originTown, 40);
    if (entry.npcId != null) rec.npcId = str(entry.npcId, 40);
    if (entry.npcName != null) rec.npcName = str(entry.npcName, 40);
    if (entry.townId != null) rec.townId = str(entry.townId, 40);
    if (entry.grade != null) rec.grade = str(entry.grade, 20);
    if (entry.outcome != null) rec.outcome = str(entry.outcome, 30);
    if (entry.targetMob && typeof entry.targetMob === 'object') {
      rec.targetMob = {
        key: str(entry.targetMob.key, 40),
        name: str(entry.targetMob.name, 40),
        planned: !!entry.targetMob.planned
      };
    }
    if (entry.glow && typeof entry.glow === 'object') {
      rec.glow = { color: str(entry.glow.color, 20), grade: str(entry.glow.grade, 20), hex: str(entry.glow.hex, 12) };
    }
    return rec;
  }

  function fail(reason) {
    return { added: false, duplicate: false, error: reason, total: count(), bonus: computeBonus(count()), delta: zeroDelta(), newMilestones: [] };
  }
  function zeroDelta() { return { hpAdd: 0, atkAdd: 0, defAdd: 0, acBonus: 0 }; }

  /* discover(entry, nowMs) — entry: { id, category, title?, text?, zone?, ... } */
  function discover(entry, nowMs) {
    ensureState();
    if (!entry || typeof entry !== 'object') return fail('invalid_entry');
    var id = entry.id == null ? '' : String(entry.id);
    if (!id) return fail('invalid_id');
    var category = entry.category == null ? '' : String(entry.category);
    if (!hasOwn(CATEGORIES, category)) return fail('invalid_category');

    var total = S.order.length;
    if (hasOwn(S.discovered, id)) {
      /* 중복 발견 ID — 기록도 보상도 늘지 않는다 */
      return {
        added: false, duplicate: true, total: total,
        bonus: computeBonus(total), delta: zeroDelta(), newMilestones: []
      };
    }

    var before = computeBonus(total);
    var at = nowOf(nowMs);
    var rec = sanitizeRecord(entry, category, id, at);
    S.discovered[id] = rec;
    S.order.push(id);
    S.updatedAt = at;

    var after = computeBonus(S.order.length);
    var delta = {
      hpAdd: after.hpAdd - before.hpAdd,
      atkAdd: after.atkAdd - before.atkAdd,
      defAdd: after.defAdd - before.defAdd,
      acBonus: after.acBonus - before.acBonus
    };
    var newMilestones = after.milestones.slice(before.milestones.length);

    if (CONFIG.autoSave) save();
    var out = {
      added: true, duplicate: false, total: after.count,
      bonus: after, delta: delta, newMilestones: newMilestones, record: clone(rec)
    };
    fire('onDiscover', out);
    if (newMilestones.length) fire('onMilestone', { milestones: clone(newMilestones), bonus: after });
    if (delta.hpAdd || delta.atkAdd || delta.defAdd) fire('onReward', { delta: delta, bonus: after });
    return out;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     3. 분류별 편의 기록기 (ID 에 '분류:' 접두어 자동 부여 — 전역 고유)
     ───────────────────────────────────────────────────────────────────────── */
  function withPrefix(category, rawId) {
    var s = rawId == null ? '' : String(rawId);
    if (!s) return '';
    return s.indexOf(category + ':') === 0 ? s : category + ':' + s;
  }

  function recordRumor(rumor, nowMs) {
    if (!rumor || typeof rumor !== 'object') return fail('invalid_entry');
    var mob = rumor.targetMob && typeof rumor.targetMob === 'object' ? rumor.targetMob : null;
    var title = (rumor.zoneName || rumor.zone || '소문') + (mob && mob.name ? ' · ' + mob.name : '');
    return discover({
      id: withPrefix('rumor', rumor.id),
      category: 'rumor',
      title: rumor.title || title,
      text: rumor.text,
      zone: rumor.zone,
      zoneName: rumor.zoneName,
      tone: rumor.tone,
      originTown: rumor.originTown,
      targetMob: mob,
      glow: rumor.glow
    }, nowMs);
  }

  function recordEvent(ev, nowMs) {
    ev = ev || {};
    return discover({
      id: withPrefix('event', ev.id),
      category: 'event',
      title: ev.title || '길 위의 사건',
      text: ev.text,
      zone: ev.zone, zoneName: ev.zoneName, outcome: ev.outcome
    }, nowMs);
  }

  function recordDuel(duel, nowMs) {
    duel = duel || {};
    var title = duel.title;
    if (!title && (duel.challengerName || duel.defenderName)) {
      title = str(duel.challengerName, 30) + ' vs ' + str(duel.defenderName, 30);
    }
    return discover({
      id: withPrefix('duel', duel.id),
      category: 'duel',
      title: title || '충신의 결투',
      text: duel.text,
      zone: duel.zone, zoneName: duel.zoneName, outcome: duel.outcome
    }, nowMs);
  }

  function recordMemorial(memorial, nowMs) {
    memorial = memorial || {};
    var title = memorial.title || ((memorial.victimName || '동료') + '의 추모비');
    var text = memorial.text || memorial.memorialText || '';
    return discover({
      id: withPrefix('memorial', memorial.id),
      category: 'memorial',
      title: title,
      text: text,
      zone: memorial.zone, zoneName: memorial.zoneName
    }, nowMs);
  }

  function recordNpcRelation(slot, nowMs) {
    if (!slot || typeof slot !== 'object') return fail('invalid_entry');
    return discover({
      id: withPrefix('npc_rel', slot.id),
      category: 'npc_rel',
      title: slot.relation_name || slot.relationName || slot.npc_name || '인연',
      text: slot.synergy || slot.bonus_text || '',
      npcId: slot.npc_id || slot.npcId,
      npcName: slot.npc_name || slot.npcName,
      townId: slot.townId,
      grade: slot.grade
    }, nowMs);
  }

  /* ─────────────────────────────────────────────────────────────────────────
     4. 조회 · 집계
     ───────────────────────────────────────────────────────────────────────── */
  function has(id) { ensureState(); return hasOwn(S.discovered, String(id)); }
  function get(id) { ensureState(); return hasOwn(S.discovered, String(id)) ? clone(S.discovered[String(id)]) : null; }

  function list(filter) {
    ensureState();
    filter = filter || {};
    var out = [];
    for (var i = 0; i < S.order.length; i++) {
      var rec = S.discovered[S.order[i]];
      if (!rec) continue;
      if (filter.category && rec.category !== filter.category) continue;
      if (filter.zone && rec.zone !== filter.zone) continue;
      if (filter.npcId && rec.npcId !== filter.npcId) continue;
      out.push(clone(rec));
    }
    if (typeof filter.limit === 'number' && filter.limit >= 0) out = out.slice(0, filter.limit);
    return out;
  }

  function count(category) {
    ensureState();
    if (!category) return S.order.length;
    var n = 0;
    for (var i = 0; i < S.order.length; i++) {
      var rec = S.discovered[S.order[i]];
      if (rec && rec.category === category) n++;
    }
    return n;
  }

  function countByCategory() {
    ensureState();
    var out = {};
    for (var k = 0; k < CATEGORY_KEYS.length; k++) out[CATEGORY_KEYS[k]] = 0;
    for (var i = 0; i < S.order.length; i++) {
      var rec = S.discovered[S.order[i]];
      if (rec && hasOwn(out, rec.category)) out[rec.category]++;
    }
    return out;
  }

  function getBonus() { ensureState(); return computeBonus(S.order.length); }

  /* 호스트 스탯 반영용 간단 보너스 */
  function getStatBonus() {
    var b = getBonus();
    return { hpAdd: b.hpAdd, atkAdd: b.atkAdd, defAdd: b.defAdd, acBonus: b.acBonus };
  }

  function summary() {
    ensureState();
    return {
      total: S.order.length,
      byCategory: countByCategory(),
      bonus: getBonus()
    };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     5. 저장 · 복원 (별도 키 1개 · 손상 JSON 안전 복구)
     ───────────────────────────────────────────────────────────────────────── */
  function exportState() { ensureState(); return clone(S); }

  function importState(obj) {
    var src = obj;
    if (typeof src === 'string') {
      try { src = JSON.parse(src); } catch (e) { return false; }
    }
    if (!src || typeof src !== 'object') return false;
    var st = defaultState(nowOf());
    var discovered = {};
    var order = [];
    var raw = (src.discovered && typeof src.discovered === 'object') ? src.discovered : {};
    var rawOrder = Array.isArray(src.order) ? src.order : Object.keys(raw);
    for (var i = 0; i < rawOrder.length; i++) {
      var id = String(rawOrder[i]);
      var rec = raw[id];
      if (!rec || typeof rec !== 'object') continue;
      if (hasOwn(discovered, id)) continue;
      var cat = rec.category == null ? '' : String(rec.category);
      if (!hasOwn(CATEGORIES, cat)) continue;
      discovered[id] = sanitizeRecord(rec, cat, id, num(rec.at, num(src.updatedAt, 0)));
      order.push(id);
    }
    /* 순서 배열에 빠진 레코드도 구제 */
    var keys = Object.keys(raw);
    for (var j = 0; j < keys.length; j++) {
      var kid = String(keys[j]);
      if (hasOwn(discovered, kid)) continue;
      var krec = raw[kid];
      if (!krec || typeof krec !== 'object') continue;
      var kcat = krec.category == null ? '' : String(krec.category);
      if (!hasOwn(CATEGORIES, kcat)) continue;
      discovered[kid] = sanitizeRecord(krec, kcat, kid, num(krec.at, num(src.updatedAt, 0)));
      order.push(kid);
    }
    st.discovered = discovered;
    st.order = order;
    st.updatedAt = num(src.updatedAt, nowOf());
    S = st;
    return true;
  }

  function save() {
    ensureState();
    return storageSet(STORAGE_KEY, JSON.stringify(S));
  }
  function load() {
    var raw = storageGet(STORAGE_KEY);
    if (!raw) { S = defaultState(nowOf()); return false; }
    var ok = importState(raw);
    if (!ok) S = defaultState(nowOf());
    return ok;
  }
  function reset() { S = defaultState(nowOf()); return S; }

  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = (typeof cfg.now === 'function') ? cfg.now : null;
    if (cfg.storage !== undefined) CONFIG.storage = cfg.storage || null;
    if (cfg.autoSave !== undefined) CONFIG.autoSave = !!cfg.autoSave;
    if (cfg.hooks && typeof cfg.hooks === 'object') {
      for (var k in cfg.hooks) if (hasOwn(cfg.hooks, k)) CONFIG.hooks[k] = cfg.hooks[k];
    }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.storage = null; CONFIG.hooks = {}; CONFIG.autoSave = true;
    MEM_STORE = {}; S = null;
  }
  function state() { return ensureState(); }

  /* ─────────────────────────────────────────────────────────────────────────
     6. 공개 API
     ───────────────────────────────────────────────────────────────────────── */
  var api = {
    VERSION: VERSION,
    SCHEMA: SCHEMA,
    STORAGE_KEY: STORAGE_KEY,
    CATEGORIES: CATEGORIES,
    CATEGORY_KEYS: CATEGORY_KEYS,
    HP_PER_STEP: HP_PER_STEP,
    LADDER_START: LADDER_START,

    /* 순수 보상 공식 */
    generateMilestones: generateMilestones,
    milestonesUpTo: milestonesUpTo,
    nextMilestone: nextMilestone,
    computeBonus: computeBonus,

    /* 기록 */
    discover: discover,
    recordRumor: recordRumor,
    recordEvent: recordEvent,
    recordDuel: recordDuel,
    recordMemorial: recordMemorial,
    recordNpcRelation: recordNpcRelation,

    /* 조회 */
    has: has,
    get: get,
    list: list,
    entries: list,
    count: count,
    countByCategory: countByCategory,
    getBonus: getBonus,
    getStatBonus: getStatBonus,
    summary: summary,

    /* 저장 · 설정 */
    configure: configure,
    resetConfig: resetConfig,
    save: save,
    load: load,
    reset: reset,
    exportState: exportState,
    importState: importState,
    state: state
  };

  global.Jiu3dStoryCodex = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this));
