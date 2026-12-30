
/* ═══════════════════════════════════════════════════════════════════════════════════════════
   v5.6.10 — 마을 NPC 3종(물약·스킬북·무기 상인) + 무기 랜덤 진열 상점 (#9 · town_npcs_v5610)
              자동 귀환 → 가까운 마을 → 물약 상인 자동 보충 → 직전 사냥터 복귀 (#8 · AutoReturnFSM)
              사냥터 선택 [자동 이동] / [순간이동] 2버튼 분기 (#11 · 500 루멘)
   · 새 localStorage 키 0 (save.townNpcShops 서브 객체 1개) · 유니코드 이모지 0 · 0 크레딧
   ═══════════════════════════════════════════════════════════════════════════════════════════ */
const TOWN_NPC_D = (typeof TOWN_NPCS_V5610 !== 'undefined') ? TOWN_NPCS_V5610 : null;
const TOWN_NPC_L = (typeof TOWN_NPCS_LOGIC !== 'undefined') ? TOWN_NPCS_LOGIC : null;
let townNpcs = [];
let townNpcsBuiltFor = null, townNpcBuildPending = false;
let npcShopCur = null;

function townIdOfMap(mapKey) { return mapKey === 'island' ? 'talking_island' : (mapKey === 'silver_citadel' ? 'silver_citadel' : null); }
function townMapOfId(townId) { return townId === 'talking_island' ? 'island' : (townId === 'silver_citadel' ? 'silver_citadel' : null); }
function townNpcDayKey(nowMs) {
  if (TOWN_NPC_L && TOWN_NPC_L.kstDateKey) return TOWN_NPC_L.kstDateKey(nowMs == null ? Date.now() : nowMs);
  return new Date((nowMs == null ? Date.now() : nowMs) + 9 * 3600000).toISOString().slice(0, 10);
}
function townNpcState() {
  if (!save) return null;
  if (!save.townNpcShops || typeof save.townNpcShops !== 'object') save.townNpcShops = TOWN_NPC_L ? TOWN_NPC_L.newState() : { version: 1, towns: {} };
  const st = save.townNpcShops;
  if (!st.towns || typeof st.towns !== 'object') st.towns = {};
  if (!st.skillbook || typeof st.skillbook !== 'object') st.skillbook = { date: null, used: {} };
  if (st.skillbook.date !== townNpcDayKey(Date.now())) { st.skillbook.date = townNpcDayKey(Date.now()); st.skillbook.used = {}; }
  return st;
}
function townNpcList() {
  const id = townIdOfMap(state.map);
  if (!id || !TOWN_NPC_D) return null;
  const t = TOWN_NPC_D.towns[id];
  if (!t || t.available === false || !t.npcs) return null;
  return t;
}
function townWorldOfMaster(mx, my) {
  const x = worldXFromBgU(mx / 1344);
  let z = zFromBgV(my / 756);
  if (z == null) z = 0;
  return { x: x, z: z };
}
function townNpcsClear() {
  for (const a of townNpcs) {
    try { scene.remove(a.root); } catch (e) {}
    try { if (a.plateEl) a.plateEl.remove(); } catch (e) {}
    try { if (a.rig && a.rig.cloned && a.rig.mats) a.rig.mats.forEach(m => m && m.dispose()); } catch (e) {}
    try { const i = COLLIDERS.indexOf(a.col); if (i >= 0) COLLIDERS.splice(i, 1); } catch (e) {}
  }
  townNpcs = []; townNpcsBuiltFor = null;
}
function townNpcEnsure() {   // 현재 맵 마을 NPC 3명 — GLB 로드 후 생성 (기존 65본 재활용 · 0 크레딧)
  const town = townNpcList();
  if (!town) { if (townNpcs.length) townNpcsClear(); townNpcsBuiltFor = null; return; }
  if (townNpcsBuiltFor === state.map || townNpcBuildPending) return;
  if (!state.island.bg || !state.island.bg.kx) return;
  const needKeys = town.npcs.map(n => n.modelKey).filter(k => MODELS[k] && !state.loaded[k]);
  if (needKeys.length) {
    townNpcBuildPending = true;
    Promise.all(needKeys.map(k => loadOne(k).catch(() => false))).then(() => { townNpcBuildPending = false; }).catch(() => { townNpcBuildPending = false; });
    return;
  }
  townNpcsClear();
  if (!state.island.bg || !state.island.bg.kx) return;
  const span = ISLAND_SPAN / 1344;   // master 1px → 월드 wu
  for (const def of town.npcs) {
    const M = MODELS[def.modelKey]; if (!M) continue;
    const w = townWorldOfMaster(def.master.x, def.master.y);
    const x = w.x, z = w.z;
    const v = makeVisualUnit(def.modelKey, M.base, x, z, 0, {});
    try { if (v.slash) { v.slash.visible = false; v.slash.material.opacity = 0; } } catch (e) {}
    try { if (v.rig && v.rig.root && v.rig.root.traverse) v.rig.root.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); } catch (e) {}
    const hitR = Math.max(0.07, (def.hitRadiusMaster || 9) * span);
    const col = { type: 'circle', x: x, z: z, r: hitR };
    COLLIDERS.push(col);
    const el = document.createElement('div');
    el.className = 'plate npc';
    el.dataset.uid = 'npc_' + def.id;
    el.innerHTML = '<div class="pl-top"><b>' + escHtml(def.nameplate || def.name) + '</b></div><div class="pl-role">' + escHtml(def.title || '') + '</div>';
    platesEl.appendChild(el);
    const a = {
      def: def, root: v.root, inner: v.inner, body: v.body, rig: v.rig, ao: v.ao, slash: v.slash,
      x: x, z: z, yaw: 0, townId: def.townId, kind: def.modelKey, base: M.base, col: col,
      interR: Math.max(0.30, (def.interactRadiusMaster || 34) * span),
      plateEl: el, plateTop: el.querySelector('.pl-top'), plateW: 62, topY: (M.nativeH || 1) * M.base * UNIT_VIS_SCALE + 0.08, moving: false, walkSpeed: 0, phase: rand(0, 6.28),
    };
    try { a.inner.scale.setScalar(M.base * UNIT_VIS_SCALE); a.ao.scale.set(M.base * UNIT_VIS_SCALE * 1.02, M.base * UNIT_VIS_SCALE * 0.86, 1); } catch (e) {}
    townNpcs.push(a);
  }
  townNpcsBuiltFor = state.map;
  state.townNpcCount = townNpcs.length;
  state.townNpcTown = town.id;
}
function townNpcTick(t, dt) {
  if (!state.playing) return;
  townNpcEnsure();
  const vis = state.view === 'battle';
  for (const a of townNpcs) {
    if (!a.root) continue;
    a.root.visible = vis;
    if (!vis) continue;
    a.root.position.set(a.x, 0, a.z);
    a.root.rotation.y = a.yaw;
    try {
      v565NatIdle = true;
      poseKarina(a.rig.info, t + a.phase, false, 0, 0, 0, 0, motionClassOf(a.kind), 1, 0, 0, 0);
    } catch (e) {} finally { v565NatIdle = false; }
  }
}
function npcScreenRect(a) {
  const M = MODELS[a.kind];
  const s = uBase({ base: a.base });
  const h = (M.nativeH || 1) * s, hw = (M.halfW || 0.3) * s;
  tmpV.set(a.x, 0, a.z).project(camera);
  const fx = (tmpV.x * 0.5 + 0.5) * innerWidth, fy = (-tmpV.y * 0.5 + 0.5) * innerHeight;
  tmpV.set(a.x, h, a.z).project(camera);
  const hy = (-tmpV.y * 0.5 + 0.5) * innerHeight;
  tmpV.set(a.x + hw, 0, a.z).project(camera);
  const rx = Math.abs((tmpV.x * 0.5 + 0.5) * innerWidth - fx);
  const halfW = Math.max(30, rx * 1.45);
  return { x0: fx - halfW, x1: fx + halfW, y0: Math.min(fy, hy) - 14, y1: Math.max(fy, hy) + 10 };
}
function findTownNpcAtScreen(cx, cy) {
  let best = null, bd = 1e9;
  for (const a of townNpcs) {
    if (!a.root || !a.root.visible) continue;
    const r = npcScreenRect(a);
    if (cx >= r.x0 && cx <= r.x1 && cy >= r.y0 && cy <= r.y1) {
      const d = Math.hypot(cx - (r.x0 + r.x1) / 2, cy - (r.y0 + r.y1) / 2);
      if (d < bd) { bd = d; best = a; }
    }
  }
  return best;
}

/* ── (2) NPC 상점 모달 — 물약 / 스킬북 / 무기 랜덤 진열 ── */
function openTownNpcShop(actor) {
  if (!actor || !actor.def || !TOWN_NPC_D) return false;
  if (!save) return false;
  npcShopCur = { npc: actor.def, townId: actor.townId };
  renderNpcShop();
  const m = document.getElementById('npcShopModal'); if (!m) return false;
  m.hidden = false; m.classList.add('open');
  unlockAudio();
  try { toast(actor.def.name + ' — ' + actor.def.shopName, 'gold'); } catch (e) {}
  return true;
}
function closeTownNpcShop() {
  const m = document.getElementById('npcShopModal');
  if (m) { m.hidden = true; m.classList.remove('open'); }
  npcShopCur = null;
}
function npcShopWeaponShelf() {
  const st = townNpcState(); if (!st || !npcShopCur || !TOWN_NPC_L) return null;
  const townId = npcShopCur.townId, now = Date.now();
  const shelf = TOWN_NPC_L.getShelf(st, townId, now);
  const rf = TOWN_NPC_L.getRefreshState(st, townId, now);
  const t = st.towns[townId];
  if (t && !t.sold) t.sold = {};
  return { shelf: shelf, refresh: rf, sold: (t && t.sold) || {} };
}
function npcShopRarityOf(r) { return ITEM_RARITY[r] || { name: r, color: '#c89b3c' }; }
function renderNpcShop() {
  const box = document.getElementById('npcShopBox'); if (!box || !npcShopCur || !save || !TOWN_NPC_D) return;
  const npc = npcShopCur.npc, townId = npcShopCur.townId, D = TOWN_NPC_D;
  const G = D.gradeMeta || {};
  let html = '<div class="ns-head">' +
    '<div class="ns-kick">' + escHtml(npc.shopName) + ' · ' + escHtml(npc.title || '') + '</div>' +
    '<h2 class="ns-title">' + escHtml(npc.name) + '</h2>' +
    '<div class="ns-greet">' + escHtml(npc.greeting || '') + '</div>' +
    '<div class="ns-lumen">보유 루멘 <b>' + save.lumen.toLocaleString('en-US') + '</b></div>' +
    '<button class="ns-close" id="npcShopClose" type="button" aria-label="상점 닫기">✕</button></div><div class="ns-body">';
  if (npc.shopType === 'potion') {
    html += '<div class="ns-sec">회복 · 가속 물약 <small>1 · 5 · 20팩 · 탭하면 즉시 구매</small></div>';
    for (const k of POTION_KEYS) {
      const d = POTION_DEFS[k];
      const ic = (k === 'green') ? '<span class="lol-ic gpot"></span>' : '<span class="lol-ic" style="--c:' + d.col + ';--r:' + d.row + '"></span>';
      html += '<div class="ns-row"><div class="it-frame r-common ns-ic">' + ic + '</div><div class="ns-info"><div class="ns-nm">' + escHtml(d.name) +
        ' <span class="enh">×' + (save.pots[k] || 0) + '</span></div><div class="ns-desc">' + escHtml(d.desc) + '</div></div><div class="ns-btns">';
      for (const n of [1, 5, 20]) {
        const price = POTION_PACK[k][n];
        const can = save.lumen >= price;
        html += '<button class="btn ns-buy' + (can ? ' primary' : '') + '" type="button" data-ns="pot" data-pot="' + k + '" data-n="' + n + '"' + (can ? '' : ' disabled style="opacity:.45"') + '>+' + n + '<i>' + price.toLocaleString('en-US') + '</i></button>';
      }
      html += '</div></div>';
    }
  } else if (npc.shopType === 'skillbook') {
    const st = townNpcState();
    const used = (st.skillbook && st.skillbook.used) || {};
    html += '<div class="ns-sec">스킬북 <small>등급별 하루 1회 · 00:00 KST 초기화 · 희귀 이상은 보스 드랍 전용</small></div>';
    for (const it of D.shops.skillbook.items) {
      const done = used[it.id] >= (it.dailyLimit || 1);
      const can = !done && save.lumen >= it.price;
      const R = npcShopRarityOf(it.grade);
      html += '<div class="ns-row"><div class="it-frame ns-ic" style="--rc:' + R.color + ';border-color:' + R.color + '">' + atlasIcon(it.icon) + '</div>' +
        '<div class="ns-info"><div class="ns-nm" style="color:' + R.color + '">' + escHtml(it.name) + ' <span class="enh">×' + (CS ? (function () { try { const bid = CS.synth.bookIdOfGrade(it.gradeIdx); return CS.synth.bookCount ? CS.synth.bookCount(bid) : (save.skillBooks || 0); } catch (e) { return save.skillBooks || 0; } })() : (save.skillBooks || 0)) + '</span></div>' +
        '<div class="ns-desc">' + escHtml(it.desc) + ' · <b>' + it.price.toLocaleString('en-US') + ' 루멘</b></div></div>' +
        '<div class="ns-btns"><button class="btn ns-buy' + (can ? ' primary' : '') + '" type="button" data-ns="book" data-id="' + escHtml(it.id) + '"' + (can ? '' : ' disabled style="opacity:.45"') + '>' + (done ? '오늘 완료' : '구매') + '</button></div></div>';
    }
    html += '<div class="ns-note">일반 스킬북 = 3D 스킬북 카운터 · 매직 스킬북 = 합성 보관함에 등급별로 들어갑니다.</div>';
  } else if (npc.shopType === 'weapon') {
    const ws = npcShopWeaponShelf();
    if (!ws) { html += '<div class="ns-note">무기 진열을 불러오지 못했습니다.</div>'; }
    else {
      const rf = ws.refresh, shelf = ws.shelf;
      const tierMeta = D.tierMeta[shelf.tier] || {};
      html += '<div class="ns-whead"><div class="ns-sec">무기 진열 <small>' + escHtml(tierMeta.label || '') + ' · 5등급 확률 진열</small></div>' +
        '<button class="btn ns-refresh" type="button" data-ns="refresh" id="npcShopRefresh" aria-label="무기 진열 새로고침 — 하루 3회"' + (rf.canRefresh ? '' : ' disabled style="opacity:.45"') + '>새로고침 <b>' + rf.left + '/' + rf.max + '</b></button></div>' +
        '<div class="ns-shelf">';
      (shelf.slots || []).forEach((slot, i) => {
        const R = npcShopRarityOf(slot.rarity);
        const sold = !!ws.sold[i];
        const can = !sold && save.lumen >= slot.price;
        html += '<div class="ns-card' + (sold ? ' sold' : '') + '" data-rarity="' + slot.rarity + '" style="--rc:' + R.color + '">' +
          '<div class="ns-card-top"><span class="ns-rar">' + escHtml(R.name) + '</span><span class="ns-atk">ATK +' + slot.atk + '</span></div>' +
          '<div class="ns-card-ic">' + atlasIcon(slot.icon) + '</div>' +
          '<div class="ns-card-nm">' + escHtml(slot.name) + '</div>' +
          '<div class="ns-card-st">' + escHtml(gearStatLine(slot.stats) || '') + '</div>' +
          '<div class="ns-card-pr">' + slot.price.toLocaleString('en-US') + ' 루멘</div>' +
          '<button class="btn ns-buy' + (can ? ' primary' : '') + '" type="button" data-ns="weapon" data-slot="' + i + '"' + (can ? '' : ' disabled style="opacity:.45"') + '>' + (sold ? '판매 완료' : '구매') + '</button></div>';
      });
      html += '</div><div class="ns-note">새로고침은 하루 3회 · 매일 자정(00:00 KST) 초기화 · 마을 티어가 높을수록 고등급 확률이 올라갑니다.</div>';
    }
  }
  html += '</div>';
  box.innerHTML = html;
}
function npcShopBuyPotion(pot, n) {
  if (!POTION_DEFS[pot]) return null;
  const r = shopBuy('pot_' + pot + '_' + n);
  if (r && r.ok) { saveNow(); renderNpcShop(); }
  return r;
}
function npcShopBuyBook(id) {
  const st = townNpcState(); if (!st) return null;
  const it = TOWN_NPC_D.shops.skillbook.items.find(x => x.id === id); if (!it) return null;
  if (st.skillbook.date !== townNpcDayKey(Date.now())) { st.skillbook.date = townNpcDayKey(Date.now()); st.skillbook.used = {}; }
  const used = st.skillbook.used[id] || 0;
  if (used >= (it.dailyLimit || 1)) { toast('오늘은 이미 구매했습니다 — 00:00 KST 초기화', ''); return { ok: false, reason: 'daily_limit' }; }
  if (save.lumen < it.price) { toast('루멘이 부족해요 — ' + it.price.toLocaleString('en-US') + ' 필요'); return { ok: false, reason: 'no_lumen' }; }
  save.lumen -= it.price;
  st.skillbook.used[id] = used + 1;
  if (it.gradeIdx === 0) {
    save.skillBooks = (save.skillBooks || 0) + 1;
    try { if (CS && CS.synth && CS.synth.addBook) { const bid = CS.synth.bookIdOfGrade(0); if (bid) CS.synth.addBook(bid, 1); } } catch (e) {}
  } else {
    try { if (CS && CS.synth && CS.synth.addBook) { const bid = CS.synth.bookIdOfGrade(it.gradeIdx); if (bid) CS.synth.addBook(bid, 1); } else save.skillBooks = (save.skillBooks || 0) + 1; } catch (e) { save.skillBooks = (save.skillBooks || 0) + 1; }
  }
  saveNow(); updateHud();
  toast('스킬북 구매 — ' + it.name + ' (−' + it.price.toLocaleString('en-US') + ' 루멘)', 'teal');
  renderNpcShop();
  return { ok: true, cost: it.price };
}
function npcShopBuyWeapon(idx) {
  const ws = npcShopWeaponShelf(); if (!ws) return null;
  const slot = ws.shelf.slots[idx]; if (!slot) return null;
  if (ws.sold[idx]) { toast('이미 판매된 진열입니다', ''); return { ok: false, reason: 'sold' }; }
  if (save.lumen < slot.price) { toast('루멘 부족 — ' + slot.price.toLocaleString('en-US') + ' 필요'); return { ok: false, reason: 'no_lumen' }; }
  const it = TOWN_NPC_L.shelfSlotToItem(slot, 'npc');
  it.id = allocGearId();
  save.lumen -= slot.price;
  const okBag = addToBag(it);
  ws.sold[idx] = true;
  saveNow(); updateHud();
  toast('무기 구매 — [' + it.name + '] +' + it.atk + ' ATK (−' + slot.price.toLocaleString('en-US') + ' 루멘)', 'gold');
  renderNpcShop();
  return { ok: true, price: slot.price, item: { id: it.id, name: it.name, rarity: it.rarity, atk: it.atk } };
}
function npcShopRefresh() {
  const st = townNpcState(); if (!st || !npcShopCur || !TOWN_NPC_L) return null;
  const townId = npcShopCur.townId, now = Date.now();
  const r = TOWN_NPC_L.tryRefreshShelf(st, townId, now);
  if (!r.ok) { toast('오늘 새로고침 3회를 모두 사용했습니다 — 자정(00:00 KST)에 초기화됩니다', ''); return r; }
  const t = st.towns[townId]; if (t) t.sold = {};
  saveNow();
  toast('무기 진열 새로고침 — 남은 ' + r.left + '/' + r.max, 'teal');
  renderNpcShop();
  return r;
}

/* ── (3) 자동 귀환 → 가까운 마을 → 물약 상인 자동 보충 → 직전 사냥터 복귀 (#8 · AutoReturnFSM) ── */
function autoReturnPotions() { return ((save.pots.red || 0) + (save.pots.hi || 0)); }
function autoReturnApplyRestock(r) {
  if (!r || !r.ok && r.bought == null) return null;
  const bought = Math.max(0, r.bought || 0), spent = Math.max(0, r.spent || 0);
  if (bought > 0) save.pots.red = (save.pots.red || 0) + bought;
  if (spent > 0) save.lumen = Math.max(0, save.lumen - spent);
  saveNow(); updateHud();
  return { bought: bought, spent: spent, potions: save.pots.red, lumen: save.lumen };
}
function autoReturnLeaderMove(u, dt) {
  const ar = state.autoReturn; const tgt = ar && ar.walkTarget;
  if (!tgt) { u.moving = false; u.walkSpeed = 0; return; }
  const dx = tgt.x - u.x, dz = tgt.z - u.z, d = Math.hypot(dx, dz);
  if (d < 0.55) { u.moving = false; u.walkSpeed = 0; u.curSpd = 0; return; }
  const sp = MOVE_SPD.leaderAuto * ((u.comp && u.comp.moveSpdMul) || 1) * greenMul() * 1.12;
  const step = Math.min(sp * dt, d);
  const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);
  u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
  u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 12);
  u.moving = true; u.walkSpeed = clamp(sp / MOVE_SPD.leaderManual, 0.5, 1); u.curSpd = sp;
}
function autoReturnEndCycle(reason) {
  const ar = state.autoReturn;
  if (ar && ar.fsm) { try { ar.last = ar.fsm.snapshot(); } catch (e) {} }
  if (ar) ar.fsm = null;
  state.autoReturnActive = false;
  state.autoReturnCd = 22;
  if (state.autoReturn) state.autoReturn.walkTarget = null;
  if (reason) state.autoReturnEndReason = reason;
}
function autoReturnTick(dt) {
  if (!save || !state.playing || state.view !== 'battle' || !karinaUnit || !karinaUnit.comp) return;
  if (state.fadeActive || mapSwitching) return;
  if (state.map === 'duel_arena' || state.map === 'boss_island' || state.map === 'boss_catacomb') return;
  if (state.autoReturnCd > 0) state.autoReturnCd = Math.max(0, state.autoReturnCd - dt);
  const ar = state.autoReturn || (state.autoReturn = { fsm: null, last: null, walkTarget: null, events: [] });
  if (!ar.fsm) {
    if (!save.auto || state.autoReturnCd > 0 || !karinaUnit.alive) return;
    if (state.autoTravel || !TOWN_NPC_L || !TOWN_NPC_D) return;
    ar.checkT = (ar.checkT || 0) - dt; if (ar.checkT > 0) return; ar.checkT = 0.35;
    const c = karinaUnit.comp;
    const hpPct = karinaUnit.hp / Math.max(1, c.hpMax);
    const potTotal = autoReturnPotions();
    let reason = null;
    /* v5.6.10 (#61660 · #61666): AUTO ON + (HP 위험 or 물약 0개) → 가까운 마을 자동 귀환 */
    if (potTotal <= 0) reason = (hpPct <= 0.35) ? 'hp_low' : 'potion_empty';
    else if (hpPct <= 0.22) reason = 'hp_low';
    if (CMD && CMD.evaluateReturn) {
      try {
        const pol = CMD.policy ? CMD.policy() : null;
        const ob = CMD.state().onboard || {};
        const dec = CMD.evaluateReturn({ hpPct: hpPct, potTotal: potTotal, now: Date.now(), lastPotAt: state.lastPotUseAt || 0, risk: ob.risk || 'balanced', traitKey: c.trait || '', policy: pol || undefined });
        if (dec && dec.return) reason = reason || dec.reason || 'return';
      } catch (e) {}
    }
    if (!reason) return;
    const tid = townIdOfMap(state.map);
    const fromMapForFsm = tid || state.map;
    const u0 = worldToBgU(karinaUnit.x), v0 = bgVFromZ(karinaUnit.z);
    const fromFsm = { map: fromMapForFsm, x: Math.round((u0 == null ? 0.5 : u0) * 1344), y: Math.round((v0 == null ? 0.5 : v0) * 756) };
    const zid = (state.zoneDef && state.zoneDef.id) || null;
    const huntingSpot = { map: fromMapForFsm, x: fromFsm.x, y: fromFsm.y, zoneId: zid };
    const cap = (CMD && CMD.valueOf) ? Number(CMD.valueOf('potionBuyCap')) || 30 : 30;
    const fsm = TOWN_NPC_L.createAutoReturnFSM({ wallet: save.lumen, potions: save.pots.red || 0, autoPotionTarget: cap, lumenBudget: save.lumen, potionKey: 'red', maxConsecutive: 5 });
    const res = fsm.requestReturn({ autoOn: true, reason: reason, from: fromFsm, huntingSpot: huntingSpot, target: cap });
    if (!res || !res.ok) { ar.lastReq = res || null; return; }
    ar.fsm = fsm;
    ar.prevState = fsm.state;
    ar.townId = res.townId;
    ar.townMap = townMapOfId(res.townId);
    ar.townName = res.townName;
    ar.reason = reason;
    ar.huntWorld = { x: karinaUnit.x, z: karinaUnit.z, map: state.map, zoneId: zid };
    ar.huntFsm = huntingSpot;
    ar.startedAt = Date.now();
    ar.awaitingFade = false;
    state.autoReturnActive = true;
    state.autoReturnCd = 0;
    state.lastAutoReturn = { at: Date.now(), reason: reason, townId: res.townId, townName: res.townName, travelSec: res.travelSec, distance: res.distance, from: fromFsm, huntingSpot: huntingSpot };
    toast('자동 귀환 — ' + res.townName + ' 물약 상인에게 이동 (' + (reason === 'hp_low' ? 'HP 위험' : '물약 0개') + ')', 'gold');
    return;
  }
  /* FSM 진행 */
  const fsm = ar.fsm;
  const town = TOWN_NPC_D.towns[ar.townId];
  const anchorW = town ? townWorldOfMaster(town.returnAnchor.x, town.returnAnchor.y) : null;
  const prev = fsm.state;
  try { fsm.tick(Math.min(0.25, Math.max(0, dt))); } catch (e) {}
  const nowSt = fsm.state;
  if (nowSt === 'RETURNING') {
    if (state.map === ar.townMap && anchorW) ar.walkTarget = anchorW;
    else ar.walkTarget = null;
  } else if (nowSt === 'RESTOCKING') {
    if (prev !== 'RESTOCKING') {
      /* 물약 상인 앞 도착 → 다른 맵이면 0.4초 페이드로 마을 이동 */
      if (state.map !== ar.townMap) {
        ar.awaitingFade = true;
        fadeZoneSwitch(() => switchMap(ar.townMap, { force: true }).then(ok => {
          if (ok && anchorW && karinaUnit) placePartyAt(anchorW.x + 0.75, anchorW.z + 0.35);
          ar.awaitingFade = false; return ok;
        }), { to: ar.townMap, reason: 'auto_return' });
      } else if (anchorW && karinaUnit) {
        placePartyAt(anchorW.x + 0.75, anchorW.z + 0.35);
      }
      ar.walkTarget = null;
      toast(ar.townName + ' 물약 상인 앞 도착 — 물약 보충 중', 'teal');
    }
  } else if (nowSt === 'WALKING_BACK') {
    if (prev !== 'WALKING_BACK') {
      /* RESTOCKING → WALKING_BACK 전이 순간 상점 구매 결과를 save 에 반영 */
      const snap = fsm.snapshot();
      const r = snap.restock || {};
      const applied = autoReturnApplyRestock({ ok: true, bought: r.bought || 0, spent: r.spent || 0 });
      ar.restock = applied;
      state.lastAutoReturnRestock = applied;
      if (applied && applied.bought > 0) toast('물약 자동 보충 — 빨간 물약 +' + applied.bought + ' (−' + applied.spent.toLocaleString('en-US') + ' 루멘)', 'teal');
      else toast('물약 자동 보충 — 루멘이 부족해 구매하지 못했습니다', '');
    }
    if (state.map === ar.huntWorld.map && ar.huntWorld) ar.walkTarget = { x: ar.huntWorld.x, z: ar.huntWorld.z };
    else ar.walkTarget = null;
  } else if (nowSt === 'HUNTING') {
    /* 복귀 완료 — 다른 맵이었다면 0.4초 페이드로 원래 사냥터 맵 · 좌표로 복귀 */
    if (state.map !== ar.huntWorld.map && !ar.awaitingFade) {
      ar.awaitingFade = true;
      const hw = ar.huntWorld;
      fadeZoneSwitch(() => switchMap(hw.map, { force: true }).then(ok => {
        if (ok && karinaUnit && hw) placePartyAt(hw.x, hw.z);
        ar.awaitingFade = false;
        autoReturnEndCycle('returned');
        try { toast('직전 사냥터 복귀 완료 — ' + (zoneDisplayName(false) || hw.map), 'teal'); } catch (e) {}
        return ok;
      }), { to: hw.map, reason: 'auto_return_back' });
      ar.ret = { fsm: fsm, at: Date.now() };
    } else {
      autoReturnEndCycle('returned');
      try { toast('직전 사냥터 복귀 완료', 'teal'); } catch (e) {}
    }
    if (ar.ret) { ar.last = ar.ret.fsm.snapshot(); }
    return;
  }
  if (fsm.guardTripped && !ar.guardNoted) {
    ar.guardNoted = true;
    toast('자동 귀환 연속 5회 — 안전 정지 (자동 사냥을 다시 켜면 재개됩니다)', '');
  }
  if (!save.auto) autoReturnEndCycle('auto_off');
}

/* ── (4) 사냥터 선택 [자동 이동] / [순간이동] 2버튼 분기 (#11 · 61793 · 61804) ── */
const TRAVEL_ZONE_MAP = {};   // zoneId → mapKey
(function () {
  for (const z of ISLAND_ZONES) TRAVEL_ZONE_MAP[z.id] = 'island';
  TRAVEL_ZONE_MAP['boss_island'] = 'island';
  for (const z of CATACOMB_ZONES) TRAVEL_ZONE_MAP[z.id] = 'catacomb';
  TRAVEL_ZONE_MAP['boss_catacomb'] = 'catacomb';
  for (const z of HIGHWAY_ZONES) TRAVEL_ZONE_MAP[z.id] = 'highway';
  for (const z of CITADEL_ZONES) TRAVEL_ZONE_MAP[z.id] = 'silver_citadel';
})();
function zoneMapOf(zoneId) { return TRAVEL_ZONE_MAP[zoneId] || null; }
function zoneLabelOf(zoneId) {
  for (const z of ISLAND_ZONES) if (z.id === zoneId) return z.name;
  for (const z of CATACOMB_ZONES) if (z.id === zoneId) return z.idx + ' ' + z.name;
  for (const z of HIGHWAY_ZONES) if (z.id === zoneId) return '관문길 · ' + z.name;
  for (const z of CITADEL_ZONES) if (z.id === zoneId) return z.idx + ' ' + z.name;
  return zoneId;
}
function zoneSpawnUV(zoneId) {
  if (ISLAND_ZONE_BY_ID[zoneId]) { const z = ISLAND_ZONE_BY_ID[zoneId]; return z.spawn || z.anchors[0]; }
  if (HIGHWAY_ZONE_BY_ID[zoneId]) { const z = HIGHWAY_ZONE_BY_ID[zoneId]; return z.spawn || z.anchors[0]; }
  if (CITADEL_ZONE_BY_ID[zoneId]) { const z = CITADEL_ZONE_BY_ID[zoneId]; return z.spawn || z.anchors[0]; }
  if (zoneId === 'catacomb1' || zoneId === 'catacomb2' || zoneId === 'catacomb3') { const sp = CATACOMB_ZONE_SPAWN[zoneId] || CATACOMB_ZONE_SPAWN.catacomb1; return [sp.u, sp.v != null ? sp.v : 0.5]; }
  return null;
}
function mapEntranceUV(mapKey) {
  if (mapKey === 'island') return ISLAND_SPAWN_PIER_UV;
  if (mapKey === 'highway') return [0.0871, 0.8624];
  if (mapKey === 'silver_citadel') return CITADEL_ARRIVAL_UV;
  if (mapKey === 'catacomb') { const sp = CATACOMB_ZONE_SPAWN.catacomb1; return [sp.u, sp.v != null ? sp.v : 0.5]; }
  return [0.5, 0.5];
}
function mapNameOf(mapKey) { return (MAP_DEFS[mapKey] && (MAP_DEFS[mapKey].idx ? MAP_DEFS[mapKey].idx + ' ' : '') + MAP_DEFS[mapKey].name) || mapKey; }
/* 자동 이동 경로 — 물리 포탈/나룻배만 (무료). 지하묘지 → 바깥은 물리 출구가 없어 경로 없음 */
function autoTravelRoute(fromMap, toMap) {
  if (fromMap === toMap) return [toMap];
  if (fromMap === 'catacomb' || fromMap === 'duel_arena' || fromMap === 'boss_island' || fromMap === 'boss_catacomb') return null;
  const G2 = { island: ['highway'], highway: ['island', 'catacomb', 'silver_citadel'], silver_citadel: ['highway'] };
  const prev = {}, q = [fromMap]; prev[fromMap] = null;
  while (q.length) {
    const cur = q.shift();
    if (cur === toMap) break;
    for (const nx of (G2[cur] || [])) if (!(nx in prev)) { prev[nx] = cur; q.push(nx); }
  }
  if (!(toMap in prev)) return null;
  const path = []; let c = toMap;
  while (c && c !== fromMap) { path.unshift(c); c = prev[c]; }
  return path;
}
function autoTravelPortalFor(nextMap) {   // 현재 맵에서 nextMap 으로 넘어가는 물리 포탈의 월드 좌표
  if (state.map === 'island' && nextMap === 'highway') { const bp = islandBoatPortal(); return bp ? { x: bp.x, z: bp.z, r: bp.r, label: '나룻배 부두' } : null; }
  if (state.map === 'highway') {
    const id = nextMap === 'island' ? 'to_island' : (nextMap === 'catacomb' ? 'to_catacomb' : (nextMap === 'silver_citadel' ? 'to_citadel' : null));
    if (!id) return null;
    const p = highwayPortalWorld(id); return p ? { x: p.x, z: p.z, r: p.r, label: (HIGHWAY_PORTAL_DEFS.find(d => d.id === id) || {}).label || id } : null;
  }
  if (state.map === 'silver_citadel' && nextMap === 'highway') { const p = citadelPortalWorld('to_highway'); return p ? { x: p.x, z: p.z, r: p.r, label: '서쪽 관문길 입구' } : null; }
  return null;
}
let travelChoiceTarget = null;
function openTravelChoice(target) {
  if (!target || !state.playing) return false;
  if (state.fadeActive || mapSwitching) return false;
  const tgtMap = target.mapKey || zoneMapOf(target.zoneId);
  if (!tgtMap || !MAP_DEFS[tgtMap]) return false;
  travelChoiceTarget = { zoneId: target.zoneId || null, label: target.label || (target.zoneId ? zoneLabelOf(target.zoneId) : mapNameOf(tgtMap)), mapKey: tgtMap };
  renderTravelChoice();
  const m = document.getElementById('travelChoice');
  if (m) { m.hidden = false; m.classList.add('open'); }
  unlockAudio();
  return true;
}
function closeTravelChoice() {
  const m = document.getElementById('travelChoice');
  if (m) { m.hidden = true; m.classList.remove('open'); }
  travelChoiceTarget = null;
}
function renderTravelChoice() {
  const box = document.getElementById('travelChoiceBox'); if (!box || !travelChoiceTarget || !save) return;
  const t = travelChoiceTarget;
  const same = state.map === t.mapKey;
  const route = same ? [t.mapKey] : autoTravelRoute(state.map, t.mapKey);
  const canAuto = same || !!route;
  const teleCost = TELEPORT_SCROLL_PRICE;
  const canTele = save.lumen >= teleCost;
  const BOOT_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3.5h3.6l1.1 7.1h3.6c2.2 0 3.7 1.3 3.7 3.4 0 2.4-1.5 4.5-3.4 4.5H7.4c-1.6 0-2.9-1-3.2-2.5L3.2 12l1.5-1.1v7.6"/><path d="M4.2 18.5h13.9"/></svg>';
  const SCROLL_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.5 4.5h11a2 2 0 0 1 2 2v10a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3v-10a2 2 0 0 1 2-2z"/><path d="M8.5 2.8h7"/><path d="M8.5 9h7M8.5 12.5h7M8.5 16h4.5"/><circle cx="15.6" cy="16" r="1.4"/></svg>';
  let html = '<div class="tc-head"><div class="tc-kick">이동 방법</div><h3 class="tc-title">' + escHtml(t.label) + '</h3>' +
    '<div class="tc-sub">' + escHtml(mapNameOf(state.map)) + ' → ' + escHtml(mapNameOf(t.mapKey)) + '</div>' +
    '<button class="ns-close" id="tcClose" type="button" aria-label="닫기">✕</button></div>' +
    '<div class="tc-btns">' +
    '<button class="tc-btn auto" id="tcAuto" type="button" aria-label="자동 이동 — 무료"' + (canAuto ? '' : ' disabled style="opacity:.4"') + '>' +
      '<span class="tc-ic">' + BOOT_SVG + '</span><b>자동 이동</b><i>' + (canAuto ? (same ? '무료 · 직접 달려갑니다' : '무료 · 경로/포탈/나룻배 주행') : '이곳에서 나가는 자동 경로 없음 — 순간이동만 가능') + '</i></button>' +
    '<button class="tc-btn tele" id="tcTele" type="button" aria-label="순간이동 — 500 루멘"' + (canTele ? '' : ' disabled style="opacity:.4"') + '>' +
      '<span class="tc-ic">' + SCROLL_SVG + '</span><b>순간이동</b><i>' + teleCost.toLocaleString('en-US') + ' 루멘 · 즉시 워프</i></button>' +
    '</div>' +
    '<div class="tc-foot">보유 루멘 <b>' + save.lumen.toLocaleString('en-US') + '</b>' + (canTele ? '' : ' · 순간이동 루멘 부족') + '</div>';
  box.innerHTML = html;
}
function startAutoTravel(target) {
  if (!target || !karinaUnit) return { ok: false };
  const tgtMap = target.mapKey || zoneMapOf(target.zoneId);
  if (state.map === tgtMap) return autoMoveToZone(target.zoneId || mapEntranceZone(tgtMap), target.label || zoneLabelOf(target.zoneId || mapEntranceZone(tgtMap)));
  const route = autoTravelRoute(state.map, tgtMap);
  if (!route) { toast('이곳에서 나가는 자동 경로가 없습니다 — 순간이동(500 루멘)을 이용하세요', ''); return { ok: false, reason: 'no_route' }; }
  const first = autoTravelPortalFor(route[0]);
  if (!first) { toast('포탈 경로를 찾지 못했습니다', ''); return { ok: false, reason: 'no_portal' }; }
  state.autoTravel = { zoneId: target.zoneId || null, label: target.label || (target.zoneId ? zoneLabelOf(target.zoneId) : mapNameOf(tgtMap)), targetMap: tgtMap, route: route.slice(), startedAt: Date.now(), portal: first };
  setManualDest(first.x, first.z);
  state.manualT = 240;
  state.autoMoveTarget = { label: target.label || '', x: +first.x.toFixed(2), z: +first.z.toFixed(2), at: Date.now(), mode: 'auto' };
  toast('자동 이동 — ' + route.map(m => mapNameOf(m)).join(' → ') + ' (' + first.label + ' 경유)', 'teal');
  return { ok: true, mode: 'auto', route: route.slice() };
}
function mapEntranceZone(mapKey) {
  if (mapKey === 'island') return 'pier';
  if (mapKey === 'catacomb') return 'catacomb1';
  if (mapKey === 'highway') return 'hw_west';
  if (mapKey === 'silver_citadel') return 'cit_gate';
  return null;
}
function autoTravelTick(dt) {
  const at = state.autoTravel; if (!at || !karinaUnit || !state.playing) return;
  if (state.fadeActive || mapSwitching) return;
  if (state.map === at.targetMap) {
    state.autoTravel = null;
    const zid = at.zoneId || mapEntranceZone(at.targetMap);
    try { if (zid) autoMoveToZone(zid, at.label); } catch (e) {}
    return;
  }
  const next = at.route[0];
  const portal = autoTravelPortalFor(next);
  if (!portal) { state.autoTravel = null; return; }
  at.portal = portal;
  /* 포탈/나룻배에 아직 안 닿았으면 그쪽으로 계속 주행 */
  const d = Math.hypot(karinaUnit.x - portal.x, karinaUnit.z - portal.z);
  if (d > Math.max(0.25, portal.r * 0.55)) {
    if (!state.manualDest || Math.hypot(state.manualDest.x - portal.x, state.manualDest.z - portal.z) > 0.6) { setManualDest(portal.x, portal.z); }
    state.manualT = Math.max(state.manualT || 0, 3.0);
  }
  if (Date.now() - at.startedAt > 240000) { state.autoTravel = null; toast('자동 이동 시간 초과 — 경로를 취소했습니다', ''); }
}
function instantTeleportToZone(target) {
  if (!target || !save || !karinaUnit) return { ok: false };
  const tgtMap = target.mapKey || zoneMapOf(target.zoneId);
  if (!tgtMap || !MAP_DEFS[tgtMap]) return { ok: false, reason: 'bad_map' };
  const cost = TELEPORT_SCROLL_PRICE;
  if (save.lumen < cost) { toast('루멘이 부족합니다 — 순간이동 ' + cost.toLocaleString('en-US') + ' 루멘 필요', ''); return { ok: false, reason: 'no_lumen', cost: cost }; }
  save.lumen -= cost;
  saveNow(); updateHud();
  const L = karinaUnit, tx = L.x, tz = L.z;
  try { spawnTeleportVfx(tx, tz, { frameStart: 0, frameEnd: 18, dur: 0.85, scale: 1.05, runeColor: 0xffe08a }); } catch (e) {}
  try { spawnRing(tx, tz, 0xffe08a, 0.22, 1.3, 0.42, 0.04, 0.9); spawnPillar(tx, tz, 1, 0xffe08a, 0.5, 0.3); spawnBurst(tx, 0.5, tz, 0xffe27a, 12, 0.9, 0.08, 0.5, 0.8); } catch (e) {}
  try { sfxPlay('teal'); } catch (e) {}
  state._teleWarping = true;
  state.lastTeleport = { at: Date.now(), cost: cost, zoneId: target.zoneId || null, mapKey: tgtMap, label: target.label || '', lumenAfter: save.lumen };
  toast('순간이동 — ' + cost.toLocaleString('en-US') + ' 루멘 · ' + (target.label || mapNameOf(tgtMap)) + '로 즉시 워프', 'gold');
  const arrive = () => {
    try {
      let uv = target.zoneId ? zoneSpawnUV(target.zoneId) : null;
      if (!uv) uv = mapEntranceUV(tgtMap);
      let x = worldXFromBgU(uv[0]); let z = zFromBgV(uv[1]); if (z == null) z = 0;
      placePartyAt(x, z);
      try { spawnTeleportVfx(x, z, { frameStart: 12, frameEnd: 30, dur: 1.25, scale: 1.15, runeColor: 0xffe08a }); } catch (e) {}
      try { spawnRing(x, z, 0xffe08a, 0.25, 1.7, 0.55, 0.04, 0.95); spawnRing(x, z, 0xfff3c4, 0.18, 0.9, 0.4, 0.05, 0.8, true); spawnBurst(x, 0.45, z, 0xffe27a, 14, 1.0, 0.085, 0.6, 0.9); } catch (e) {}
      state.autoMoveTarget = { label: target.label || '', x: +x.toFixed(2), z: +z.toFixed(2), at: Date.now(), mode: 'warp' };
      state.zoneDef = currentZoneDef(); updateZoneUi(true);
      state._teleWarping = false;
      toast('도착 — ' + (target.label || mapNameOf(tgtMap)), 'teal');
    } catch (e) { state._teleWarping = false; }
  };
  setTimeout(() => {
    try {
      if (state.map === tgtMap) arrive();
      else {
        const pr = switchMap(tgtMap, { force: true });
        if (pr && pr.then) pr.then(ok => { if (ok) arrive(); else state._teleWarping = false; }); else arrive();
      }
    } catch (e) { state._teleWarping = false; }
  }, 380);
  return { ok: true, mode: 'warp', cost: cost, lumenAfter: save.lumen, targetMap: tgtMap };
}
/* 월드맵/사냥터 탭 → 2버튼 분기 (즉시 워프 금지) */
function worldMapGoZoneChoice(zoneId) {
  const tgtMap = zoneMapOf(zoneId);
  if (!tgtMap) return false;
  closeWorldMap();
  ccMarkManualMap('worldmap');
  return openTravelChoice({ zoneId: zoneId, label: zoneLabelOf(zoneId), mapKey: tgtMap });
}
function v5610ExtendApi(A) {
  try {
    A.v5610 = {
      version: '5.6.10',
      townNpcs: () => ({ built: townNpcsBuiltFor, map: state.map, town: state.townNpcTown || null, count: townNpcs.length,
        list: townNpcs.map(a => ({ id: a.def.id, role: a.def.role, name: a.def.name, modelKey: a.kind, x: +a.x.toFixed(2), z: +a.z.toFixed(2), plate: a.plateEl ? a.plateEl.textContent : null, plateShown: !!(a.plateEl && a.plateEl._op !== '0') })) }),
      npcScreen: () => townNpcs.map(a => { const r = npcScreenRect(a); return { id: a.def.id, role: a.def.role, x0: Math.round(r.x0), x1: Math.round(r.x1), y0: Math.round(r.y0), y1: Math.round(r.y1) }; }),
      openShop: (id) => { const a = townNpcs.find(x => x.def.id === id || x.def.role === id); return a ? openTownNpcShop(a) : false; },
      shopState: () => ({ open: !!(document.getElementById('npcShopModal') && !document.getElementById('npcShopModal').hidden), type: npcShopCur ? npcShopCur.npc.shopType : null, townId: npcShopCur ? npcShopCur.townId : null,
        text: (document.getElementById('npcShopBox') || {}).innerText ? String(document.getElementById('npcShopBox').innerText).slice(0, 600) : '' }),
      buy: (kind, a1, a2) => kind === 'pot' ? npcShopBuyPotion(a1, a2) : (kind === 'book' ? npcShopBuyBook(a1) : (kind === 'weapon' ? npcShopBuyWeapon(Number(a1)) : null)),
      refresh: () => npcShopRefresh(),
      weaponState: () => { const ws = npcShopWeaponShelf(); if (!ws) return null; return { tier: ws.shelf ? ws.shelf.tier : null, refresh: ws.refresh, shelf: (ws.shelf.slots || []).map(s => ({ id: s.id, name: s.name, rarity: s.rarity, atk: s.atk, price: s.price, icon: s.icon, stats: s.stats })), sold: ws.sold }; },
      closeShop: () => closeTownNpcShop(),
      autoReturn: () => ({ active: !!state.autoReturnActive, cd: +(state.autoReturnCd || 0).toFixed(1), fsm: state.autoReturn && state.autoReturn.fsm ? state.autoReturn.fsm.snapshot() : null, last: (state.autoReturn && state.autoReturn.last) || null, lastReq: (state.autoReturn && state.autoReturn.lastReq) || null, restock: state.lastAutoReturnRestock || null, start: state.lastAutoReturn || null, endReason: state.autoReturnEndReason || null }),
      travel: () => ({ open: !!(document.getElementById('travelChoice') && !document.getElementById('travelChoice').hidden), target: travelChoiceTarget, autoTravel: state.autoTravel ? { route: state.autoTravel.route.slice(), targetMap: state.autoTravel.targetMap, zoneId: state.autoTravel.zoneId } : null, lastTeleport: state.lastTeleport || null }),
      chooseTravel: (mode) => { const t = travelChoiceTarget; if (!t) return null; closeTravelChoice(); if (mode === 'tele') return instantTeleportToZone(t); return startAutoTravel(t); },
      openTravelChoice: (zoneId, label) => openTravelChoice({ zoneId: zoneId, label: label || zoneLabelOf(zoneId), mapKey: zoneMapOf(zoneId) }),
      closeTravel: () => closeTravelChoice(),
    };
  } catch (e) {}
}
