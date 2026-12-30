/* ═══════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D v5.6.10 — 마을 NPC 상점 로직  `window.TOWN_NPCS_LOGIC`
   · rollWeaponShelf(townId, seedOrRng)       무기 상인 랜덤 진열 6칸 (티어별 5등급 확률)
   · getRefreshState / getShelf / tryRefreshShelf   일일 3회 새로고침 (Asia/Seoul 자정 초기화)
   · resolveNearestTown(origin)               가장 가까운 마을 (물약 상인 앞 기준)
   · createAutoReturnFSM(opts)                HUNTING → RETURNING → RESTOCKING → WALKING_BACK → HUNTING
   · planPotionPurchase / restockPotions      예산 안에서 AUTO ON 물약 목표치 구매 (팩 최저가 DP)
   · town_npcs_data.js (window.TOWN_NPCS_V5610) 를 먼저 로드해야 한다.
   ═══════════════════════════════════════════════════════════════════════════ */
(function (root) {
  'use strict';

  var MAX_REFRESH_PER_DAY = 3;
  var SHELF_SIZE = 6;
  var DAY_MS = 86400000;
  var KST_OFFSET_MS = 9 * 3600000;

  function getData() {
    var D = (root && root.TOWN_NPCS_V5610) || (typeof window !== 'undefined' ? window.TOWN_NPCS_V5610 : null);
    if (!D) throw new Error('TOWN_NPCS_V5610 data not loaded — load town_npcs_data.js first');
    return D;
  }

  /* ─────────── 결정적 난수 (FNV-1a 해시 + mulberry32) ─────────── */
  function hashStr(str) {
    var s = String(str), h = 2166136261 >>> 0;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function mulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function normalizeRng(seedOrRng) {
    if (typeof seedOrRng === 'function') return { rng: seedOrRng, seed: null, seedKind: 'fn' };
    if (typeof seedOrRng === 'number' && isFinite(seedOrRng)) {
      var n = (Math.floor(seedOrRng) >>> 0);
      return { rng: mulberry32(n), seed: n, seedKind: 'number' };
    }
    if (typeof seedOrRng === 'string') {
      var h = hashStr(seedOrRng);
      return { rng: mulberry32(h), seed: h, seedKind: 'string' };
    }
    if (seedOrRng && typeof seedOrRng.next === 'function') {
      return { rng: function () { return seedOrRng.next(); }, seed: null, seedKind: 'object' };
    }
    var auto = ((Date.now() >>> 0) ^ Math.floor(Math.random() * 4294967296)) >>> 0;
    return { rng: mulberry32(auto), seed: auto, seedKind: 'auto' };
  }

  /* ─────────── 티어별 등급 확률 ─────────── */
  function tierOfTown(townId) {
    var D = getData();
    if (typeof townId === 'number') return D.tierRarity[townId] ? townId : null;
    var t = D.towns && D.towns[townId];
    return t ? t.tier : null;
  }
  function rollGrade(table, rng, grades) {
    var r = rng() * 100, acc = 0;
    for (var i = 0; i < grades.length; i++) {
      var k = grades[i];
      acc += table[k] || 0;
      if (r < acc) return k;
    }
    return grades[0];
  }
  function tableSumPct(tier) {
    var D = getData(), t = D.tierRarity[tier];
    if (!t) return null;
    var s = 0;
    for (var i = 0; i < D.grades.length; i++) s += t[D.grades[i]] || 0;
    return Math.round(s * 1e6) / 1e6;
  }

  /* ─────────── 무기 상인 랜덤 진열 (6칸) ─────────── */
  function rollWeaponShelf(townId, seedOrRng) {
    var D = getData();
    var tier = tierOfTown(townId);
    if (!tier) throw new Error('unknown townId: ' + townId);
    var townKey = (typeof townId === 'string') ? townId : (function () {
      for (var id in D.towns) if (D.towns[id].tier === tier) return id;
      return 'tier' + tier;
    })();
    var nr = normalizeRng(seedOrRng);
    var rng = nr.rng;
    var table = D.tierRarity[tier];
    var grades = D.grades;
    var used = {};
    var counts = {};
    grades.forEach(function (g) { counts[g] = 0; });
    var slots = [];
    for (var i = 0; i < SHELF_SIZE; i++) {
      var grade = rollGrade(table, rng, grades);
      var pool = D.weaponsByRarity[grade] || [];
      if (!pool.length) { for (var gi = grades.length - 1; gi >= 0 && !pool.length; gi--) pool = D.weaponsByRarity[grades[gi]]; }
      /* 같은 등급 안 중복 진열 방지 (등급 확률표에는 영향 없음) */
      var u = used[grade] || (used[grade] = {});
      var choices = [];
      for (var j = 0; j < pool.length; j++) if (!u[pool[j].id]) choices.push(pool[j]);
      if (!choices.length) choices = pool;
      var pickIdx = Math.floor(rng() * choices.length);
      if (pickIdx >= choices.length) pickIdx = choices.length - 1;
      var w = choices[pickIdx];
      u[w.id] = true;
      counts[grade]++;
      slots.push({
        slot: i, id: 'shelf_' + townKey + '_' + i, weaponId: w.id, name: w.name,
        rarity: w.rarity, gradeName: w.gradeName, color: w.color, rank: w.rank,
        aff: w.aff, atk: w.atk, stats: w.stats, icon: w.icon, ilvl: w.ilvl, price: w.price, desc: w.desc
      });
    }
    var totalValue = 0;
    for (var s = 0; s < slots.length; s++) totalValue += slots[s].price;
    return {
      townId: townKey, tier: tier, seed: nr.seed, seedKind: nr.seedKind, size: SHELF_SIZE,
      slots: slots, countsByRarity: counts, totalValue: totalValue
    };
  }

  /* 진열 칸 → index.html 가방/장비 아이템 형식 (makeGear 결과와 동일 스키마) */
  function shelfSlotToItem(slot, idPrefix) {
    if (!slot) return null;
    return {
      id: (idPrefix || 'sh') + '_' + slot.weaponId, slot: 'weapon', rarity: slot.rarity, name: slot.name,
      ilvl: slot.ilvl, enchant: 0, stats: JSON.parse(JSON.stringify(slot.stats)), icon: slot.icon, opts: [],
      atk: slot.atk, price: slot.price, fromShop: 'weapon'
    };
  }

  /* ─────────── 일일 3회 새로고침 (Asia/Seoul YYYY-MM-DD 자정 초기화) ─────────── */
  function kstDateKey(nowMs) {
    var t = (nowMs == null) ? Date.now() : Number(nowMs);
    return new Date(t + KST_OFFSET_MS).toISOString().slice(0, 10);
  }
  function newState() { return { version: 1, towns: {} }; }
  function ensureTown(state, townId) {
    if (!state || typeof state !== 'object') state = newState();
    if (!state.towns || typeof state.towns !== 'object') state.towns = {};
    var t = state.towns[townId];
    if (!t || typeof t !== 'object') { t = state.towns[townId] = { date: null, used: 0, rolls: 0, shelf: null }; }
    return t;
  }
  function ensureDay(state, townId, nowMs) {
    var t = ensureTown(state, townId);
    var today = kstDateKey(nowMs);
    if (t.date !== today) {
      t.date = today; t.used = 0; t.rolls = 0; t.shelf = null;   // 자정(KST) 지나면 3/3 자동 초기화 + 진열 재롤
    }
    if (typeof t.used !== 'number' || !isFinite(t.used)) t.used = 0;
    return t;
  }
  function getRefreshState(state, townId, nowMs) {
    var D = getData();
    var t = ensureDay(state, townId, nowMs);
    var used = Math.max(0, Math.min(MAX_REFRESH_PER_DAY, Math.floor(t.used)));
    var tier = tierOfTown(townId);
    return {
      townId: townId, tier: tier, date: t.date, max: MAX_REFRESH_PER_DAY, used: used,
      left: MAX_REFRESH_PER_DAY - used, canRefresh: used < MAX_REFRESH_PER_DAY,
      shelf: t.shelf || null, rolls: t.rolls || 0, resetAt: '00:00 Asia/Seoul'
    };
  }
  function getShelf(state, townId, nowMs, seedOrRng) {
    var t = ensureDay(state, townId, nowMs);
    if (t.shelf && seedOrRng === undefined) return t.shelf;
    var seed = (seedOrRng !== undefined) ? seedOrRng : hashStr('town_npcs|' + townId + '|' + t.date + '|0|daily');
    t.shelf = rollWeaponShelf(townId, seed);
    return t.shelf;
  }
  function tryRefreshShelf(state, townId, nowMs, seedOrRng) {
    var t = ensureDay(state, townId, nowMs);
    if (t.used >= MAX_REFRESH_PER_DAY) {
      return {
        ok: false, reason: 'daily_limit', townId: townId, date: t.date,
        used: MAX_REFRESH_PER_DAY, left: 0, max: MAX_REFRESH_PER_DAY, shelf: t.shelf || null, state: state
      };
    }
    t.used += 1;
    t.rolls = (t.rolls || 0) + 1;
    var seed = (seedOrRng !== undefined) ? seedOrRng : hashStr('town_npcs|' + townId + '|' + t.date + '|' + t.rolls + '|refresh');
    t.shelf = rollWeaponShelf(townId, seed);
    return {
      ok: true, townId: townId, date: t.date, used: t.used, left: MAX_REFRESH_PER_DAY - t.used,
      max: MAX_REFRESH_PER_DAY, shelf: t.shelf, state: state
    };
  }

  /* ─────────── 물약 구매 계획 (팩 최저가 DP) ─────────── */
  function planPotionPurchase(pack, need, budget) {
    need = Math.max(0, Math.floor(Number(need) || 0));
    budget = Math.max(0, Number(budget) || 0);
    if (need === 0) return { count: 0, cost: 0, need: 0, budget: budget };
    var sizes = Object.keys(pack).map(Number).filter(function (n) { return n > 0; }).sort(function (a, b) { return a - b; });
    var dp = [0];
    for (var c = 1; c <= need; c++) {
      var best = Infinity;
      for (var i = 0; i < sizes.length; i++) {
        var s = sizes[i];
        if (s <= c && dp[c - s] + pack[String(s)] < best) best = dp[c - s] + pack[String(s)];
      }
      dp[c] = best;
    }
    var count = 0, cost = 0;
    for (var k = need; k >= 1; k--) {
      if (dp[k] <= budget) { count = k; cost = dp[k]; break; }
    }
    return { count: count, cost: cost, need: need, budget: budget };
  }
  function restockPotions(potions, wallet, target, budget, pack) {
    potions = Math.max(0, Math.floor(Number(potions) || 0));
    wallet = Math.max(0, Number(wallet) || 0);
    target = Math.max(0, Math.floor(Number(target) || 0));
    var budgetLimit = Math.max(0, Math.min(wallet, (budget == null || !isFinite(budget)) ? wallet : Number(budget)));
    var need = Math.max(0, target - potions);
    var plan = planPotionPurchase(pack, need, budgetLimit);
    return {
      before: potions, after: potions + plan.count, target: target, need: need,
      bought: plan.count, spent: plan.cost, walletBefore: wallet, walletAfter: wallet - plan.cost,
      budget: budgetLimit, reachedTarget: (potions + plan.count) >= target
    };
  }

  /* ─────────── 가장 가까운 마을 (물약 상인 앞 = returnAnchor) ─────────── */
  function resolveNearestTown(origin, towns, opts) {
    var D = getData();
    opts = opts || {};
    towns = towns || D.townList;
    var penalty = (opts.crossMapPenalty != null) ? opts.crossMapPenalty : D.autoReturn.crossMapPenalty;
    var includePlaceholders = !!opts.includePlaceholders;
    var best = null;
    if (!origin || typeof origin !== 'object') return null;
    for (var i = 0; i < towns.length; i++) {
      var t = towns[i];
      if (!t || !t.returnAnchor) continue;
      if (t.available === false && !includePlaceholders) continue;
      var a = t.returnAnchor;
      var sameMap = (origin.map === t.mapKey) || (origin.map === t.id);
      var dx = (Number(origin.x) || 0) - a.x, dy = (Number(origin.y) || 0) - a.y;
      var euclid = Math.sqrt(dx * dx + dy * dy);
      var dist = euclid;
      if (!sameMap) {
        var ov = opts.crossMapDist && opts.crossMapDist[origin.map] && opts.crossMapDist[origin.map][t.id];
        dist = (typeof ov === 'number') ? ov : (penalty + euclid);
      }
      if (!best || dist < best.distance) {
        best = {
          townId: t.id, name: t.name, tier: t.tier, map: t.mapKey,
          distance: dist, euclid: euclid, sameMap: sameMap,
          anchor: { x: a.x, y: a.y }, town: t
        };
      }
    }
    return best;
  }

  /* ─────────── 자동 귀환 FSM ───────────
     HUNTING → (requestReturn) → RETURNING → (도착) → RESTOCKING → (물약 구매) → WALKING_BACK → (도착) → HUNTING */
  function clonePos(p) { return p ? { map: p.map, x: p.x, y: p.y, zoneId: p.zoneId || null } : null; }
  function r3(v) { return Math.round(v * 1000) / 1000; }

  function createAutoReturnFSM(opts) {
    opts = opts || {};
    var D = getData();
    var AR = D.autoReturn;
    var potionKey = opts.potionKey || AR.defaultPotion;
    var cfg = {
      towns: opts.towns || D.townList,
      potionKey: potionKey,
      pack: opts.potionPack || D.shops.potion.packs[potionKey],
      speed: (opts.speed > 0) ? opts.speed : AR.travelSpeedPxPerSec,
      crossMapPenalty: (opts.crossMapPenalty != null) ? opts.crossMapPenalty : AR.crossMapPenalty,
      crossMapDist: opts.crossMapDist || null,
      maxConsecutive: (opts.maxConsecutive != null) ? opts.maxConsecutive : AR.maxConsecutive,
      lumenBudget: (opts.lumenBudget != null) ? opts.lumenBudget : Infinity,
      autoPotionTarget: (opts.autoPotionTarget != null) ? opts.autoPotionTarget : AR.defaultTargetPotions,
      restockDelay: (opts.restockDelay != null) ? opts.restockDelay : 1.5
    };

    var fsm = {
      state: 'HUNTING',
      town: null, townId: null, townTier: null,
      origin: null, huntingSpot: null, pos: null, huntingZoneId: null,
      wallet: Math.max(0, Number(opts.wallet) || 0),
      potions: Math.max(0, Number(opts.potions) || 0),
      autoOn: false, reason: null,
      consecutive: Math.max(0, Math.floor(Number(opts.consecutive) || 0)),
      guardTripped: false,
      target: cfg.autoPotionTarget,
      lumenBudget: cfg.lumenBudget,
      travelTotal: 0, travelDone: 0, timer: 0, elapsed: 0,
      restock: null, cycleCount: 0,
      transitions: [],
      events: []
    };

    function logEvent(type, extra) {
      var ev = { type: type, state: fsm.state, elapsed: r3(fsm.elapsed) };
      if (extra) for (var k in extra) ev[k] = extra[k];
      fsm.events.push(ev);
    }
    function go(next, extra) {
      var prev = fsm.state;
      fsm.state = next;
      fsm.transitions.push(next);
      logEvent('transition', Object.assign({ from: prev, to: next }, extra || {}));
    }
    function distToTown(town, p) {
      var a = town.returnAnchor;
      var dx = p.x - a.x, dy = p.y - a.y;
      var e = Math.sqrt(dx * dx + dy * dy);
      if (p.map === town.mapKey || p.map === town.id) return e;
      var ov = cfg.crossMapDist && cfg.crossMapDist[p.map] && cfg.crossMapDist[p.map][town.id];
      return (typeof ov === 'number') ? ov : (cfg.crossMapPenalty + e);
    }

    var api = {
      cfg: cfg,
      /* 자동 귀환 시작 (HUNTING 에서만) */
      requestReturn: function (input) {
        input = input || {};
        if (fsm.state !== 'HUNTING') return { ok: false, reason: 'busy', state: fsm.state };
        if (input.autoOn !== true) return { ok: false, reason: 'auto_off', state: fsm.state };
        if (fsm.guardTripped) return { ok: false, reason: 'guard_tripped', state: fsm.state };
        if (!input.from || typeof input.from.x !== 'number' || typeof input.from.y !== 'number') return { ok: false, reason: 'no_origin', state: fsm.state };
        var res = resolveNearestTown(input.from, cfg.towns, { crossMapPenalty: cfg.crossMapPenalty, crossMapDist: cfg.crossMapDist });
        if (!res) return { ok: false, reason: 'no_town', state: fsm.state };
        fsm.town = res.town; fsm.townId = res.townId; fsm.townTier = res.tier;
        fsm.origin = clonePos(input.from);
        fsm.huntingSpot = input.huntingSpot ? clonePos(input.huntingSpot) : clonePos(input.from);
        fsm.huntingZoneId = fsm.huntingSpot.zoneId || null;
        fsm.pos = clonePos(input.from);
        fsm.autoOn = true;
        fsm.reason = input.reason || 'potion_empty';
        if (input.target != null) fsm.target = Math.max(0, Math.floor(Number(input.target)));
        if (input.lumenBudget != null) fsm.lumenBudget = Number(input.lumenBudget);
        var dist = distToTown(res.town, fsm.origin);
        fsm.travelTotal = Math.max(0.05, dist / cfg.speed);
        fsm.travelDone = 0; fsm.timer = 0; fsm.restock = null;
        go('RETURNING', { reason: fsm.reason, townId: fsm.townId, distance: r3(dist), travelSec: r3(fsm.travelTotal) });
        return { ok: true, state: 'RETURNING', townId: fsm.townId, townName: res.name, tier: res.tier, distance: dist, travelSec: fsm.travelTotal };
      },
      /* 시간 진행 (초) */
      tick: function (dt) {
        dt = Number(dt) || 0;
        if (dt <= 0) return fsm.state;
        fsm.elapsed += dt;
        if (fsm.state === 'RETURNING') {
          fsm.travelDone += dt;
          if (fsm.travelDone >= fsm.travelTotal) {
            var a = fsm.town.returnAnchor;
            fsm.pos = { map: fsm.town.mapKey, x: a.x, y: a.y, zoneId: null };
            fsm.timer = 0;
            go('RESTOCKING', { townId: fsm.townId, at: 'potion_merchant' });
          }
        } else if (fsm.state === 'RESTOCKING') {
          fsm.timer += dt;
          if (fsm.timer >= cfg.restockDelay) {
            var budget = Math.min(fsm.wallet, isFinite(fsm.lumenBudget) ? fsm.lumenBudget : fsm.wallet);
            var r = restockPotions(fsm.potions, fsm.wallet, fsm.target, budget, cfg.pack);
            fsm.potions = r.after; fsm.wallet = r.walletAfter;
            fsm.restock = r;
            logEvent('restock', { bought: r.bought, spent: r.spent, potions: fsm.potions, wallet: fsm.wallet, target: r.target });
            var spot = fsm.huntingSpot;
            var d = distToTown(fsm.town, spot);
            fsm.travelTotal = Math.max(0.05, d / cfg.speed);
            fsm.travelDone = 0; fsm.timer = 0;
            go('WALKING_BACK', { spot: spot.zoneId || null, travelSec: r3(fsm.travelTotal) });
          }
        } else if (fsm.state === 'WALKING_BACK') {
          fsm.travelDone += dt;
          if (fsm.travelDone >= fsm.travelTotal) {
            fsm.pos = clonePos(fsm.huntingSpot);
            fsm.consecutive += 1; fsm.cycleCount += 1; fsm.timer = 0;
            go('HUNTING', { restored: true, spot: fsm.huntingZoneId, consecutive: fsm.consecutive });
            if (fsm.consecutive >= cfg.maxConsecutive && !fsm.guardTripped) {
              fsm.guardTripped = true;
              logEvent('guard_tripped', { consecutive: fsm.consecutive, maxConsecutive: cfg.maxConsecutive });
            }
          }
        }
        return fsm.state;
      },
      /* 연속 귀환 카운터 초기화 (수동 사냥터 이동·AUTO 재시작) */
      resetConsecutive: function () { fsm.consecutive = 0; fsm.guardTripped = false; return api.snapshot(); },
      snapshot: function () {
        return {
          state: fsm.state, townId: fsm.townId, townTier: fsm.townTier,
          townName: fsm.town ? fsm.town.name : null,
          origin: fsm.origin, huntingSpot: fsm.huntingSpot, huntingZoneId: fsm.huntingZoneId, pos: fsm.pos,
          wallet: fsm.wallet, potions: fsm.potions, target: fsm.target,
          lumenBudget: isFinite(fsm.lumenBudget) ? fsm.lumenBudget : null,
          autoOn: fsm.autoOn, reason: fsm.reason,
          consecutive: fsm.consecutive, guardTripped: fsm.guardTripped,
          cycleCount: fsm.cycleCount, restock: fsm.restock,
          travelTotal: r3(fsm.travelTotal), travelDone: r3(fsm.travelDone), elapsed: r3(fsm.elapsed),
          transitions: fsm.transitions.slice(), events: fsm.events.slice()
        };
      }
    };
    return api;
  }

  var LOGIC = {
    version: '5.6.10',
    MAX_REFRESH_PER_DAY: MAX_REFRESH_PER_DAY,
    SHELF_SIZE: SHELF_SIZE,
    hashStr: hashStr,
    mulberry32: mulberry32,
    makeRng: function (seedOrRng) { return normalizeRng(seedOrRng); },
    tierOfTown: tierOfTown,
    tableSumPct: tableSumPct,
    rollWeaponShelf: rollWeaponShelf,
    shelfSlotToItem: shelfSlotToItem,
    kstDateKey: kstDateKey,
    newState: newState,
    getRefreshState: getRefreshState,
    getShelf: getShelf,
    tryRefreshShelf: tryRefreshShelf,
    planPotionPurchase: planPotionPurchase,
    restockPotions: restockPotions,
    resolveNearestTown: resolveNearestTown,
    createAutoReturnFSM: createAutoReturnFSM,
    AutoReturnFSM: { create: createAutoReturnFSM }
  };

  if (root) root.TOWN_NPCS_LOGIC = LOGIC;
  if (typeof module !== 'undefined' && module.exports) module.exports = LOGIC;
})(typeof window !== 'undefined' ? window : (typeof globalThis !== 'undefined' ? globalThis : this));
