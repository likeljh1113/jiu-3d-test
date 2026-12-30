/* ═════════════ v5.6.13 — 통합 패치 (0 크레딧) ═════════════
   1) 관문길 몹 밀도 황금 밸런스 (68슬롯 + 리더 주변 앰비언트 = 생존 ~75마리) · 몹끼리 밀어내기(separation) · 동시 어그로 제한(5)
   2) 사망 → 가장 가까운 마을(① 태초 마을 / ③ 백은 마을) 안전구역 귀환 리스폰 (필드 제자리 부활 폐기 · HP 즉시 풀피 · "가장 가까운 마을로 귀환했습니다.")
   3) 좌상단 스탯 줄 어두운 필 바 + 쿨타임 배지 간격 (CSS)
   4) 대사팩 v1_200 + NPC_RELATIONS_20_SLOTS (관계망 200 → 220) 통합
   5) 스토리 도감(이야기 수첩) · 10초 리더 판단 · 거역/충신 결투 · 보스전 직접 확인 · [픽미업 · 하드코어 모드] 토글 */
const V5613 = {
  codex: (typeof window.Jiu3dStoryCodex !== 'undefined') ? window.Jiu3dStoryCodex : null,
  living: (typeof window.Jiu3dLivingDecisions !== 'undefined') ? window.Jiu3dLivingDecisions : null,
  pack: (typeof window.JIU_DIALOGUE_V1 !== 'undefined') ? window.JIU_DIALOGUE_V1 : null,
  npcRel: (typeof window.JIU_NPC_RELATIONS_20 !== 'undefined') ? window.JIU_NPC_RELATIONS_20 : null,
  ready: false, bootErr: null, tickTimer: 0,
  view: null, renderKey: null, closeTimer: 0, autoShownPerm: {},
  lastDecision: null, lastResult: null
};
/* v5.6.13 (steering #64415 · #64418): 한 점 다굴 즉사 차단 — 아군 1명당 동시 어그로 최대 3 · 초반 3지역 몹 ATK -42% */
const V5613_MAX_AGGRO_PER_ALLY = 3;
const V5613_ENEMY_ATK_SCALE = 0.58;
function v5613EnemyAtkScaleForMap(m) { return (m === 'island' || m === 'highway' || m === 'catacomb') ? V5613_ENEMY_ATK_SCALE : 1; }
function v5613EnemyAtkScale(E) { if (E && E.boss) return 1; return v5613EnemyAtkScaleForMap(state.map); }
const V5613_TOWN_RETURN = {
  island:         { zoneId: 'taecho_town', map: 'island',         name: '① 태초 마을', u: 0.4700, v: 0.7560 },   // 우물 광장 (실측 walk=1 · 안전 · 비충돌)
  silver_citadel: { zoneId: 'silver_town', map: 'silver_citadel', name: '③ 백은 마을', u: 0.2500, v: 0.4000 }    // 광장 남서 (실측 walk=1 · 안전 · 비충돌)
};

/* ── 0. 관계망 220 확장 — 기존 200종(110 + 히든 90) 위에 NPC 상인 전용 20슬롯 병합 ── */
function v5613MergeRelationsExtension(base, npcDoc) {
  const entries = (base && typeof base.all === 'function') ? base.all().map(e => Object.assign({}, e)) : [];
  const slots = (npcDoc && Array.isArray(npcDoc.slots)) ? npcDoc.slots : [];
  const exists = {}; entries.forEach(e => { if (e && e.kind) exists[e.kind] = true; });
  let added = 0;
  for (const s of slots) {
    const kind = s && s.relation_name ? String(s.relation_name) : '';
    if (!kind || exists[kind]) continue;
    exists[kind] = true; added++;
    const mods = (s.bonus && typeof s.bonus === 'object') ? Object.assign({}, s.bonus) : {};
    entries.push({
      kind: kind, grade: s.grade || 'common', mods: mods, hidden: true,
      desc: s.bonus_text || (Object.keys(mods).length ? '' : '개별 스탯 0 · 관계 10개 누적마다 HP +1'),
      secret_trigger: { cond: '???' },
      meta: { slotId: s.id, no: s.no, npcId: s.npc_id, npcName: s.npc_name, townId: s.townId }
    });
  }
  return {
    all: () => entries,
    SECRET_TRIGGERS: (base && base.SECRET_TRIGGERS) ? base.SECRET_TRIGGERS : {},
    get: k => entries.find(e => e.kind === k) || null,
    npcRelAdded: added,
    summary: () => ({ total: 110 + entries.length, npcSlots: slots.length, npcRelAdded: added })
  };
}

/* ── 1. 스토리 도감 · 10초 리더 판단 연결 (boot 에서 1회) ── */
function v5613Boot() {
  try {
    if (V5613.codex) {
      V5613.codex.configure({ storage: window.localStorage, now: () => Date.now(), hooks: { onDiscover: v5613OnCodexDiscover, onMilestone: v5613OnCodexMilestone } });
      V5613.codex.load();
    }
    if (V5613.living) {
      V5613.living.configure({
        now: () => Date.now(), storage: window.localStorage, autoSave: true,
        dialoguePack: window.JIU_DIALOGUE_V1, codex: window.Jiu3dStoryCodex,
        hooks: { onDecision: v5613OnDecisionResult, onDuel: v5613OnDuelEvent, onBossAwait: v5613OnBossAwait }
      });
      V5613.living.load();
    }
    V5613.ready = true;
  } catch (e) { V5613.bootErr = String(e && e.message || e); }
  try { if (!V5613.tickTimer) V5613.tickTimer = setInterval(v5613LdTick, 100); } catch (e) {}
  try { for (const c of ((save && save.owned) || [])) recalcComp(c); } catch (e) {}
}

function v5613StoryCodexTooltip() { return '이야기 수첩 — 지금 우리들의 이야기'; }
function v5613OnCodexDiscover(out) {
  try {
    if (!out || !out.added) return;
    if (out.delta && (out.delta.hpAdd || out.delta.atkAdd || out.delta.defAdd)) v5613ApplyCodexBonus(out.delta);
  } catch (e) {}
}
function v5613ApplyCodexBonus(delta) {
  if (typeof save === 'undefined' || !save || !V5613.codex) return;
  try {
    for (const c of (save.owned || [])) { try { recalcComp(c); } catch (e) {} }
    for (const u of (partyUnits || [])) {
      if (!u || !u.comp) continue;
      if (delta && delta.hpAdd) u.hp = Math.min(u.comp.hpMax, Math.max(1, (u.hp || 0) + delta.hpAdd));
      if (u.alive && u.hp > u.comp.hpMax) u.hp = u.comp.hpMax;
    }
    updateHud(); updateMiniStatus(); saveNow();
  } catch (e) {}
}
function v5613OnCodexMilestone(payload) {
  try {
    const ms = (payload && payload.milestones) || [];
    if (ms.length) {
      const last = ms[ms.length - 1];
      toast('이야기 수첩 ' + Number(last.threshold).toLocaleString('en-US') + '건 달성 — ' + last.label, 'gold');
    }
  } catch (e) {}
}

/* ── 2. 사망 → 가장 가까운 마을 안전구역 귀환 리스폰 (#64052 · #64060) ── */
function v5613NearestTownReturn(mapKey, u) {
  if (mapKey === 'silver_citadel') return V5613_TOWN_RETURN.silver_citadel;
  if (mapKey === 'highway') return (u == null ? 0 : u) < 0.5 ? V5613_TOWN_RETURN.island : V5613_TOWN_RETURN.silver_citadel;
  if (mapKey === 'catacomb' || mapKey === 'boss_catacomb') return V5613_TOWN_RETURN.island;   // ② 입구는 관문길 성문(hw_gate u 0.4948) — 서쪽 ① 태초 마을이 가까움
  return V5613_TOWN_RETURN.island;   // island · boss_island · duel_arena
}
function v5613TownWorld(t) {
  let z0 = zFromBgV(t.v); let x = worldXFromBgU(t.u); let z = z0 == null ? 0 : z0;
  if (ISLAND_MASK_ROWS && (islandMaskValueAt(x, z) !== 1 || islandMaskBlocked(x, z, UNIT_COL_R) || collidesAt(x, z, UNIT_COL_R))) {
    const nw = nearestWalkableWorld(x, z); x = nw.x; z = nw.z;
  }
  return { x: x, z: z };
}
function v5613PlacePartyAtTown(t) {
  if (!karinaUnit || state.map !== t.map) return null;
  const w = v5613TownWorld(t);
  karinaUnit.x = w.x; karinaUnit.z = w.z; karinaUnit.yaw = 0; karinaUnit.targetYaw = 0;
  karinaUnit.target = null; karinaUnit.attackT = -1; if (karinaUnit.slash) karinaUnit.slash.visible = false; karinaUnit.moving = false;
  for (let i = 1; i < partyUnits.length; i++) {
    const u = partyUnits[i]; if (!u || !u.comp) continue;
    const p = formationPos(karinaUnit, u.slot); const fp = freePoint(p.x, p.z); u.x = fp.x; u.z = fp.z; u.target = null; u.moving = false;
  }
  state.camX = karinaUnit.x; state.camZ = karinaUnit.z;
  snapCamToLeader(); updateCamera(0.25, 0.25);
  state.zoneDef = currentZoneDef(); updateZoneUi(true);
  return { x: +karinaUnit.x.toFixed(2), z: +karinaUnit.z.toFixed(2), zone: (safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null };
}
function v5613HealPartyFull() {
  for (const u of partyUnits) {
    if (!u || !u.comp) continue;
    u.alive = true; u.downT = 0; u.sealed = false;
    u.hp = u.comp.hpMax; u.mp = u.comp.mpMax;
    u.invulnT = Math.max(u.invulnT || 0, 1.6); u.outOfCombatT = 9;
    u.target = null; u.attackT = -1; u.moving = false; if (u.slash) u.slash.visible = false;
    if (u.plateEl) u.plateEl.classList.remove('down');
  }
}
function v5613TownReturnRespawn(u) {
  if (!u || !u.isLeader || !u.comp) return false;
  if (typeof duelState !== 'undefined' && duelState && duelState.active) return false;
  const mapKey = state.map;
  let uu = null;
  try { const v = bgVFromZ(u.z); if (v != null && state.island.bg && state.island.bg.kx) uu = worldToBgU(u.x); } catch (e) {}
  const t = v5613NearestTownReturn(mapKey, uu);
  const from = { map: mapKey, zone: state.zoneDef ? state.zoneDef.id : null, x: +u.x.toFixed(2), z: +u.z.toFixed(2) };
  /* 마스터의 축복 — 경험치 -10% (v90 규칙 유지 · 3초 제자리 부활 폐기) */
  try { v56LeaderBlessing(u); } catch (e) {}
  /* AUTO OFF 기본 안전 (지휘 v90 규칙 유지) */
  if (CMD && save) {
    try {
      const Lc = u.comp, ids = mainPartyIds();
      const r = CMD.onLeaderDown({ wasInField: true, leaderLv: Lc ? Lc.lv : 1, compLv: ids[1] ? (compById(ids[1]) || {}).lv : null, risk: 'balanced', traitKey: Lc ? Lc.trait : '' });
      if (r && r.autoOff) { save.auto = false; CMD.syncHostAuto(false); }
    } catch (e) {}
  }
  v5613HealPartyFull();
  const rec = { at: Date.now(), from: from, town: t.zoneId, townName: t.name, toMap: t.map, sameMap: state.map === t.map, count: (state._v5613TownReturns || 0) + 1, placed: null, toast: '가장 가까운 마을로 귀환했습니다.' };
  state._v5613TownReturns = rec.count; state._lastTownReturn = rec;
  const finish = () => {
    rec.placed = v5613PlacePartyAtTown(t);
    try { state.lastDownToast = rec.toast; toast(rec.toast, 'teal'); } catch (e) {}
    try { saveNow(); } catch (e) {}
    try { updateHud(); updateMiniStatus(); } catch (e) {}
    try { if (state.sheet) renderSheet(); } catch (e) {}
  };
  if (state.map === t.map) { finish(); return true; }
  /* 다른 맵 — 0.4초 페이드 후 switchMap(force) → applyMap 의 townReturn 이 마을 좌표로 배치 */
  try {
    const p = switchMap(t.map, { force: true, townReturn: t });
    Promise.resolve(p).then(() => { finish(); }).catch(() => { finish(); });
  } catch (e) { try { finish(); } catch (e2) {} }
  return true;
}

/* ── 3. 몹끼리 밀어내기(separation) + 동시 어그로 제한 ── */
function v5613EnemySpotOk(x, z) {
  if (islandMaskBlocked(x, z, 0.16)) return false;
  if (collidesAt(x, z, 0.16)) return false;
  if (safeZoneAtWorld(x, z)) return false;
  if (x < state.island.xMin || x > state.island.xMax) return false;
  return true;
}
function v5613EnemySeparation(dt) {
  if (state.map !== 'island' && state.map !== 'highway' && state.map !== 'silver_citadel' && state.map !== 'catacomb') return;
  if (!ISLAND_MASK_ROWS || maskMapKey !== state.map) return;
  const list = [];
  for (const e of enemies) if (e && !e.dying && e.hp > 0 && !(e.enemyDef && e.enemyDef.boss)) list.push(e);
  const n = list.length; if (n < 2) return;
  const SEP = 0.46, k = Math.min(1, dt * 6.0);
  let moved = 0;
  for (let i = 0; i < n; i++) {
    const a = list[i];
    for (let j = i + 1; j < n; j++) {
      const b = list[j];
      let dx = b.x - a.x, dz = b.z - a.z; let d = Math.hypot(dx, dz);
      if (d >= SEP) continue;
      if (d < 1e-4) { const ang = ((i * 1.7 + j * 2.3) % 6.283); dx = Math.cos(ang); dz = Math.sin(ang) * 0.6; d = 1; }
      const push = (SEP - d) * 0.5 * k, ux = dx / d, uz = dz / d;
      const ax = a.x - ux * push, az = a.z - uz * push;
      const bx = b.x + ux * push, bz = b.z + uz * push;
      if (v5613EnemySpotOk(ax, az)) { a.x = ax; a.z = az; moved++; }
      if (v5613EnemySpotOk(bx, bz)) { b.x = bx; b.z = bz; moved++; }
    }
  }
  state._v5613SepMoves = (state._v5613SepMoves || 0) + moved;
}
function v5613AggroCapped(u, e) {
  if (!u || !e) return false;
  let n = 0;
  for (const o of enemies) {
    if (!o || o === e || o.dying || o.hp <= 0) continue;
    if (o.target === u) { n++; if (n >= V5613_MAX_AGGRO_PER_ALLY) return true; }
  }
  return false;
}

/* ── 4. 스토리 도감 UI (스토리 시트 상단) ── */
function v5613StoryCodexHtml() {
  const cx = V5613.codex; if (!cx) return '';
  let sum = { total: 0, byCategory: {}, bonus: null }, list = [];
  try { sum = cx.summary(); list = cx.list({ limit: 30 }); } catch (e) {}
  const b = sum.bonus || {};
  const n = Number(sum.total) || 0;
  const earned = {}; (b.milestones || []).forEach(m => { earned[m.threshold] = m.label; });
  const next = b.nextMilestone;
  const cats = { rumor: '소문', event: '사건', duel: '결투', memorial: '추모비', npc_rel: '인연' };
  const bc = sum.byCategory || {};
  let h = '<div class="pm-sec" style="margin-top:2px">이야기 수첩 <span class="n">' + n + '건 발견 · 최대 HP +' + (Number(b.hpAdd) || 0) +
    (b.atkAdd ? ' · 공격력 +' + b.atkAdd : '') + (b.defAdd ? ' · AC -' + b.defAdd : '') + '</span></div>';
  h += '<div class="pm-line" style="font-size:10.5px;color:#9fb0a6;line-height:1.5">100개마다 최대 HP +1 (반복 · 피만) · 다음 HP +1까지 <b style="color:#ffe9a8">' + (b.hpToNext != null ? b.hpToNext : 100) + '</b>건' +
    (next ? (' · 다음 계단 <b style="color:#ffe9a8">' + Number(next.threshold).toLocaleString('en-US') + '</b>개 → ' + next.label + ' (남은 ' + Number(next.remaining).toLocaleString('en-US') + ')') : '') + '</div>';
  const ladder = [1000, 5000, 10000, 50000];
  h += '<div class="pm-relgrid" style="margin-top:4px">' + ladder.map((th, i) => {
    const done = !!earned[th]; const label = done ? earned[th] : (i % 2 === 0 ? 'AC -1' : '공격력 +1');
    return '<div class="pm-relitem' + (done ? ' has' : '') + '" style="' + (done ? 'border-color:#ffe08a;color:#ffe9a8' : 'border-color:rgba(120,130,140,.35);color:#8fa39a') + '"><span>' + (done ? 'O' : '·') + '</span><span>' + Number(th).toLocaleString('en-US') + ' · ' + label + '</span><span class="c">' + (done ? '달성' : '') + '</span></div>';
  }).join('') + '</div>';
  h += '<div class="pm-line" style="font-size:10px;color:#8fa39a;margin-top:3px">' + Object.keys(cats).map(k => cats[k] + ' ' + (Number(bc[k]) || 0)).join(' · ') + '</div>';
  if (list.length) {
    h += '<div style="margin-top:4px">' + list.slice().reverse().slice(0, 6).map(r => '<div class="pm-story"><div class="sh"><b>' + escHtml(cats[r.category] || r.category) + '</b><span>' + escHtml(r.title || '') + '</span></div><div class="st">' + escHtml(r.text || '') + '</div></div>').join('') + '</div>';
  } else {
    h += '<div class="pm-empty">아직 발견한 이야기가 없습니다 — 구역을 밟고 소문을 들으면 여기에 쌓입니다.</div>';
  }
  return h;
}

/* ── 5. 설정 시트 — [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전) ── */
function v5613HardcoreOn() {
  try { return !!(V5613.living && V5613.living.getSettings().hardcoreMode); } catch (e) { return false; }
}
function v5613SettingsHtml() {
  const on = v5613HardcoreOn();
  return '<div class="inv-meta" style="margin-top:8px"><span>픽미업 모드</span><span>영구 사망 · 결투</span></div>' +
    '<div class="v5613-hc-row" id="v5613HardcoreRow"><div style="min-width:0"><div style="font-weight:900;color:#ffe9a8;font-size:12.5px">픽미업 · 하드코어 모드</div>' +
    '<div style="font-size:10px;color:#8fa39a;line-height:1.45">' + (on ? 'ON — 결투 치명상 시 성향 등급별 0.5~3% 자동 영구 사망 (실패 시에도 마스터님 허락 대기)' : 'OFF (안전 · 기본값) — 치명상 시 마스터님 직접 허락 없이 죽지 않습니다') + '</div></div>' +
    '<button class="chip sm' + (on ? ' on gold' : '') + '" type="button" data-act="v5613-hardcore" aria-pressed="' + (on ? 'true' : 'false') + '">' + (on ? 'ON' : 'OFF') + '</button></div>';
}
function v5613ToggleHardcore() {
  const L = V5613.living; if (!L) return null;
  const on = !v5613HardcoreOn();
  const st = L.setHardcoreMode(on);
  try { toast('픽미업 · 하드코어 모드 ' + (on ? 'ON — 영구 사망 자동 진행이 켜졌습니다' : 'OFF (안전) — 치명상은 마스터님 허락 대기'), on ? '' : 'teal'); } catch (e) {}
  try { if (state.sheet === 'settings') renderSheet(); } catch (e) {}
  return st;
}

/* ── 6. 10초 리더 판단 · 보스전 직접 확인 · 영구 사망 허락 UI ── */
function v5613PartyForLD() {
  const out = [];
  const push = (u, isLeader) => {
    if (!u || !u.comp) return;
    const c = u.comp; const T = (typeof TRAIT_BY !== 'undefined' && TRAIT_BY[c.trait]) ? TRAIT_BY[c.trait] : null;
    const pots = save && save.pots ? Object.keys(save.pots).reduce((a, k) => a + (Number(save.pots[k]) || 0), 0) : 0;
    out.push({
      id: c.id, name: c.name, trait: T ? T.name : (c.trait || ''), traitGrade: (T && T.grade) || c.traitGrade || 'common',
      isLeader: !!isLeader, hp: Math.max(0, Math.round(u.hp || 0)), maxHp: c.hpMax || 1,
      hpRatio: c.hpMax ? Math.max(0, Math.min(1, (u.hp || 0) / c.hpMax)) : 1,
      potions: pots, power: c.combatPower || 1
    });
  };
  push(karinaUnit, true);
  for (let i = 1; i < partyUnits.length; i++) push(partyUnits[i], false);
  return out;
}
function v5613OriginTownNow() {
  if (state.map === 'silver_citadel') return 'silver_citadel';
  if (state.map === 'highway') {
    let u = 0.5; try { const v = bgVFromZ(karinaUnit ? karinaUnit.z : 0); if (v != null) u = worldToBgU(karinaUnit ? karinaUnit.x : 0); } catch (e) {}
    return u < 0.5 ? 'talking_island' : 'silver_citadel';
  }
  return 'talking_island';
}
function v5613OpenDecision(proposal, opts) {
  const L = V5613.living; if (!L) return null;
  opts = opts || {};
  const p = Object.assign({}, proposal || {});
  if (!p.party) p.party = v5613PartyForLD();
  if (!p.kind) p.kind = p.isBoss ? 'boss' : 'travel';
  if (p.partyPower == null) p.partyPower = p.party.reduce((a, m) => a + (Number(m.power) || 0), 0);
  if (opts.roomKey) p.meta = Object.assign({}, p.meta || {}, { roomKey: opts.roomKey });
  const d = L.createDecision(p, Date.now());
  V5613.lastDecision = { id: d.id, at: Date.now(), isBoss: !!d.isBoss, kind: d.kind, title: d.title, options: d.options.map(o => o.key), directConfirmRequired: !!d.directConfirmRequired, deadline: d.deadline };
  state._v5613DecisionCount = (state._v5613DecisionCount || 0) + 1;
  try { clearTimeout(V5613.closeTimer); } catch (e) {}
  V5613.closeTimer = 0;
  V5613.view = { type: 'decision', id: d.id }; V5613.renderKey = null;
  v5613RenderLd();
  return d;
}
function v5613DecisionResultText(res) {
  if (!res) return '';
  const out = [];
  if (res.decidedBy === 'master') out.push('마스터님 선택 — ' + (res.optionLabel || res.optionKey) + ' (' + ((res.elapsed || 0) / 1000).toFixed(1) + '초)');
  else if (res.decidedBy === 'boss_master_late') out.push('마스터님 확인 — ' + (res.optionLabel || res.optionKey));
  else if (res.decidedBy === 'leader') out.push('리더 자율 판단 — ' + (res.optionLabel || res.optionKey) + (res.reason ? ' (' + res.reason + ')' : ''));
  if (res.reaction && res.reaction.text) out.push(((res.reaction.name || '동료') + ': ') + res.reaction.text);
  if (res.defiance) {
    const d = res.defiance;
    out.push('거역 — ' + (d.memberName || '동료') + ': ' + (d.text || ''));
    if (d.loyalist) out.push('충신의 결투 — ' + (d.loyalist.name || '동료') + ': ' + (d.loyalist.text || ''));
    if (d.duel) {
      out.push('결투 결과 — ' + ({ safe: '무사 종료', injury: '부상 (아지트 요양)', fatal: '치명상' }[d.duel.outcome] || d.duel.outcome));
      if (d.duel.permanentDeath) out.push('영구 소멸 — ' + (d.duel.victimName || d.defenderName || '동료'));
      else if (d.duel.permissionId) out.push('영구 사망 허락 대기 — 마스터님 확인이 필요합니다.');
    }
  }
  return out.join('\n');
}
function v5613RenderLd() {
  const L = V5613.living, m = document.getElementById('ldModal');
  if (!L || !m || !V5613.view) return;
  const now = Date.now();
  const kick = document.getElementById('ldKick'), timer = document.getElementById('ldTimer'), title = document.getElementById('ldTitle');
  const text = document.getElementById('ldText'), opts = document.getElementById('ldOpts'), note = document.getElementById('ldNote'), res = document.getElementById('ldRes');
  let key = '', html = '', canAnswer = false;
  if (V5613.view.type === 'decision') {
    const d = L.getDecision(V5613.view.id); if (!d) { v5613CloseLd(); return; }
    key = 'd:' + d.id + ':' + d.status;
    kick.textContent = d.isBoss ? (d.directConfirmRequired ? '보스전 직접 확인' : '10초 리더 판단 · 보스전') : '10초 리더 판단';
    title.textContent = (d.isBoss ? '보스룸 — ' : '') + (d.title || '길 위의 선택');
    text.textContent = (d.text || '') + (d.targetMob && d.targetMob.name ? (' · 목표: ' + d.targetMob.name) : '');
    res.textContent = '';
    timer.classList.remove('over');
    if (d.status === 'pending_master') {
      canAnswer = true;
      const left = Math.max(0, (d.deadline - now) / 1000);
      timer.textContent = left.toFixed(1) + 's'; if (left < 3) timer.classList.add('over');
      html = d.options.map((o, i) => '<button type="button" data-ld-opt="' + escHtml(o.key) + '"' + (i === 0 ? ' class="ld-key"' : '') + '>' + escHtml(o.label) + '</button>').join('');
      note.textContent = d.isBoss ? '마스터님 확인 없이 자동 입장하지 않습니다.' : '10초 안에 고르면 마스터님 결정이 우선합니다. 지나면 리더가 판단합니다.';
    } else if (d.status === 'awaiting_boss_confirm') {
      canAnswer = true;
      timer.textContent = '확인 대기'; timer.classList.add('over');
      html = d.options.map(o => '<button type="button" data-ld-opt="' + escHtml(o.key) + '">' + escHtml(o.label) + '</button>').join('');
      note.textContent = '10초가 지났습니다 — 보스전은 마스터님 직접 확인 전까지 자동 입장하지 않습니다.';
    } else if (d.status === 'decided') {
      timer.textContent = '완료';
      res.textContent = v5613DecisionResultText(d.result || {});
      note.textContent = d.isBoss ? '마스터님 확인이 완료되었습니다.' : '';
    }
  } else if (V5613.view.type === 'permission') {
    const p = L.getPermission(V5613.view.id); if (!p) { v5613CloseLd(); return; }
    key = 'p:' + p.id + ':' + p.status + ':' + (p.confirmStep || 0);
    kick.textContent = p.type === 'life_duel' ? '목숨을 건 결투 (생사결)' : '영구 사망 확인';
    timer.classList.remove('over');
    res.textContent = '';
    if (p.type === 'life_duel') {
      title.textContent = ((p.challenger && p.challenger.name) || '도전자') + ' vs ' + ((p.defender && p.defender.name) || '상대') + ' — 생사결';
      text.textContent = (p.declareLine && p.declareLine.text) || p.reason || '';
    } else {
      title.textContent = ((p.victim && p.victim.name) || '동료') + ' — 영구 사망 허락';
      text.textContent = '치명상입니다. 안전 모드에서는 마스터님 허락 없이 죽지 않습니다.';
    }
    note.textContent = p.type === 'life_duel' ? '2중 확인을 모두 통과해야 결투가 시작됩니다.' : '허락(permit) 시에만 추모비가 세워집니다.';
    if (p.status === 'pending') {
      canAnswer = true;
      timer.textContent = p.type === 'life_duel' ? ('확인 단계 ' + ((p.confirmStep || 0) + 1) + '/2') : '마스터님 확인';
      html = (p.options || []).map(o => '<button type="button" data-ld-opt="' + escHtml(o.key) + '">' + escHtml(o.label) + '</button>').join('');
    } else {
      timer.textContent = '완료';
      if (p.type === 'life_duel') res.textContent = (p.outcome && p.outcome.mediated) ? (p.outcome.text || '중재로 결투가 무산되었습니다.') : ('결투 결과 — ' + ((p.outcome && p.outcome.loserName) ? (p.outcome.loserName + ' 쓰러짐') : '완료'));
      else res.textContent = (p.outcome && p.outcome.intervened) ? (p.outcome.text || '긴급 치료·중재 — 사망 없음') : ((p.outcome && p.outcome.memorial) ? ('추모비가 세워졌습니다 — ' + p.outcome.memorial.victimName) : '완료');
    }
  }
  if (V5613.renderKey !== key) {
    V5613.renderKey = key;
    opts.innerHTML = html;
    opts.style.display = canAnswer ? 'flex' : 'none';
  }
  m.hidden = false; m.classList.add('open');
}
function v5613ScheduleClose(ms) {
  try { clearTimeout(V5613.closeTimer); } catch (e) {}
  const vid = V5613.view ? (V5613.view.type + ':' + V5613.view.id) : null;
  V5613.closeTimer = setTimeout(() => {
    V5613.closeTimer = 0;
    const cur = V5613.view ? (V5613.view.type + ':' + V5613.view.id) : null;
    if (cur && cur === vid) v5613CloseLd();
  }, ms);
}
function v5613CloseLd() {
  try { clearTimeout(V5613.closeTimer); } catch (e) {}
  V5613.view = null; V5613.renderKey = null; V5613.closeTimer = 0;
  const m = document.getElementById('ldModal'); if (m) { m.hidden = true; m.classList.remove('open'); }
}
function v5613LdTick() {
  const L = V5613.living; if (!L) return;
  const m = document.getElementById('ldModal'); if (!m) return;
  const now = Date.now();
  try {
    /* 대기 중인 영구 사망 허락 · 생사결 권한이 있으면 자동으로 모달 표시 */
    const perms = L.listPermissions({ status: 'pending' }) || [];
    for (const p of perms) {
      if (V5613.autoShownPerm[p.id]) continue;
      V5613.autoShownPerm[p.id] = 1;
      V5613.view = { type: 'permission', id: p.id }; V5613.renderKey = null;
      v5613RenderLd();
      return;
    }
  } catch (e) {}
  if (!V5613.view) { if (!m.hidden) v5613CloseLd(); return; }
  if (V5613.view.type === 'decision') {
    let d = L.getDecision(V5613.view.id);
    if (!d) { v5613CloseLd(); return; }
    if (d.status === 'pending_master') { try { L.tick(now); } catch (e) {} d = L.getDecision(V5613.view.id); }
    if (d && d.status === 'pending_master') {
      const left = Math.max(0, (d.deadline - now) / 1000);
      const tm = document.getElementById('ldTimer'); if (tm) { tm.textContent = left.toFixed(1) + 's'; tm.classList.toggle('over', left < 3); }
    } else if (d && d.status === 'awaiting_boss_confirm') {
      if (V5613.renderKey !== ('d:' + d.id + ':awaiting_boss_confirm')) v5613RenderLd();
      const tm = document.getElementById('ldTimer'); if (tm && tm.textContent !== '확인 대기') { tm.textContent = '확인 대기'; tm.classList.add('over'); }
      const nt = document.getElementById('ldNote'); if (nt) nt.textContent = '10초가 지났습니다 — 보스전은 마스터님 직접 확인 전까지 자동 입장하지 않습니다.';
    } else if (d && d.status === 'decided') {
      if (!V5613.renderKey || V5613.renderKey !== ('d:' + d.id + ':decided')) v5613RenderLd();
      if (!V5613.closeTimer) v5613ScheduleClose(3600);
    }
  } else if (V5613.view.type === 'permission') {
    const p = L.getPermission(V5613.view.id);
    if (!p) { v5613CloseLd(); return; }
    const want = 'p:' + p.id + ':' + p.status + ':' + (p.confirmStep || 0);
    if (V5613.renderKey !== want) v5613RenderLd();
    if (p.status !== 'pending' && !V5613.closeTimer) v5613ScheduleClose(3000);
  }
}
function v5613OnLdClick(e) {
  const b = e.target && e.target.closest ? e.target.closest('[data-ld-opt]') : null;
  if (!b || !V5613.view || !V5613.living) return;
  const key = b.getAttribute('data-ld-opt');
  const L = V5613.living;
  if (V5613.view.type === 'decision') {
    const d = L.getDecision(V5613.view.id); if (!d) return;
    const r = L.submitMasterAnswer(d.id, key, Date.now());
    if (r.ok) {
      V5613.lastResult = r.result;
      v5613HandleDecisionResult(d, r.result);
      V5613.renderKey = null; v5613RenderLd();
      v5613ScheduleClose(3600);
    } else if (r.reason === 'timeout') {
      try { L.tick(Date.now()); } catch (er) {}
    }
    return;
  }
  if (V5613.view.type === 'permission') {
    const r = L.answerPermission(V5613.view.id, key, Date.now());
    if (r.ok) {
      const p = L.getPermission(V5613.view.id);
      V5613.renderKey = null; v5613RenderLd();
      if (p && p.status !== 'pending') {
        v5613ScheduleClose(3000);
      }
    }
    return;
  }
}
function v5613HandleDecisionResult(d, res) {
  try {
    if (d && d.isBoss && res && res.optionKey === 'enter') {
      const room = (d.meta && d.meta.roomKey) || null;
      if ((room === 'boss_island' || room === 'boss_catacomb') && state.map !== room && !mapSwitching) {
        toast(room === 'boss_island' ? ('🌀 ①-보스룸 · ' + BOSS_ROOM.name + '으로 입장!') : ('🌀 ②-보스룸 · ' + BOSS_ROOM_CATACOMB.name + '으로 입장!'), 'gold');
        switchMap(room, { force: true, fromPortal: true });
      }
    }
  } catch (e) {}
  /* 거역/충신 결투 결과 → 스토리 도감 기록 */
  try {
    if (res && res.defiance && V5613.codex) {
      const df = res.defiance;
      if (df.duel && df.loyalist) {
        V5613.codex.recordDuel({ id: 'defiance_' + Date.now() + '_' + (d ? d.id : 'x'), title: (df.loyalist.name || '충신') + ' vs ' + (df.memberName || '거역자'), text: (df.text || '') + ' / ' + (df.loyalist.text || ''), outcome: df.duel.outcome });
      }
    }
  } catch (e) {}
}
function v5613OnDecisionResult(result) { try { V5613.lastResult = result || V5613.lastResult; if (V5613.view && V5613.view.type === 'decision' && result && result.id === V5613.view.id) { V5613.renderKey = null; v5613RenderLd(); } } catch (e) {} }
function v5613OnBossAwait(ev) {}
function v5613OnDuelEvent(out) {
  try {
    if (!out || !V5613.codex) return;
    if (out.outcome && out.challengerName) {
      V5613.codex.recordDuel({ id: 'duel_' + (out.at || Date.now()) + '_' + (out.outcome || 'x'), title: (out.challengerName || '도전자') + ' vs ' + (out.defenderName || '상대'), text: ('결투 결과 — ' + ({ safe: '무사 종료', injury: '부상', fatal: '치명상' }[out.outcome] || out.outcome)), outcome: out.outcome });
    }
  } catch (e) {}
}

/* ── 7. 보스룸 포탈 → 보스전 직접 확인 (10초 · 자동 입장 금지) ── */
function v5613BossConfirmGate(roomKey) {
  const L = V5613.living; if (!L) return false;
  if (roomKey !== 'boss_island' && roomKey !== 'boss_catacomb') return false;
  const now = Date.now();
  const g = state._v5613BossGate = state._v5613BossGate || {};
  if (g.pendingId) {
    const d = L.getDecision(g.pendingId);
    if (d && (d.status === 'pending_master' || d.status === 'awaiting_boss_confirm')) return true;   // 이미 마스터님 확인 대기 중
    if (d && d.status === 'decided') {
      if (d.result && d.result.optionKey === 'enter') { g.pendingId = null; return false; }         // 입장 진행
      if (now < (g.holdUntil || 0)) return true;                                                   // 보류 — 잠시 재트리거 방지
      g.pendingId = null;
    }
  }
  const isI = roomKey === 'boss_island';
  const BR = isI ? BOSS_ROOM : BOSS_ROOM_CATACOMB;
  const boss = (typeof ENEMY_DEFS !== 'undefined' && ENEMY_DEFS[BR.boss]) ? ENEMY_DEFS[BR.boss] : null;
  const prop = {
    kind: 'boss', isBoss: true,
    title: (isI ? '①-보스룸 ' : '②-보스룸 ') + BR.name,
    text: BR.toast || (BR.name + ' — 보스가 기다립니다.'),
    zone: state.zoneDef ? state.zoneDef.id : null, targetZone: roomKey,
    threat: boss && boss.hp ? Math.round((boss.hp || 1)) : null,
    options: [
      { key: 'enter', label: '입장한다', tag: 'boss', risk: 'high' },
      { key: 'wait', label: '지금은 보류', tag: 'return', risk: 'low' }
    ]
  };
  const d = v5613OpenDecision(prop, { roomKey: roomKey });
  if (!d) return false;
  g.roomKey = roomKey; g.pendingId = d.id; g.lastAt = now; g.opened = (g.opened || 0) + 1;
  if (d.status === 'decided' && d.result && d.result.optionKey === 'wait') g.holdUntil = now + 30000;
  const holdWatch = () => {
    if (g.pendingId !== d.id) return;
    const cur = L.getDecision(d.id);
    if (cur && cur.status === 'decided' && cur.result && cur.result.optionKey === 'wait') g.holdUntil = Date.now() + 30000;
    else if (cur && cur.status === 'decided') g.pendingId = null;
  };
  const iv = setInterval(() => { holdWatch(); const cur = L.getDecision(d.id); if (!cur || cur.status !== 'pending_master') clearInterval(iv); }, 250);
  return true;
}

/* ── 8. 구역 첫 진입 → 이야기 수첩(사건 · 소문) + 10초 리더 판단 ── */
function v5613OnZoneEntered(z) {
  if (!z || !state.playing || !V5613.ready) return;
  state._v5613SeenZones = state._v5613SeenZones || {};
  const key = state.map + ':' + z.id;
  if (state._v5613SeenZones[key]) return;
  state._v5613SeenZones[key] = 1;
  const cx = V5613.codex, L = V5613.living;
  try {
    if (cx) cx.recordEvent({ id: 'zone_' + key, title: (z.idx ? z.idx + ' ' : '') + z.name, text: (z.name || '') + ' 구역 첫 발걸음 — Lv.' + (z.lvMin != null ? z.lvMin + '~' + z.lvMax : '-') + ' 길이 열렸다.', zone: z.id, zoneName: z.name, outcome: 'discover' });
  } catch (e) {}
  if (!L) return;
  let inTown = false; try { inTown = !!(karinaUnit && safeZoneAtWorld(karinaUnit.x, karinaUnit.z)); } catch (e) {}
  if (inTown) return;                                                              // 마을 안전구역에서는 소문·판단 없음 (평화)
  if (state._lastTownReturn && Date.now() - state._lastTownReturn.at < 12000) return;   // 귀환 직후 소문 연출 억제
  let busy = false;
  try {
    if (V5613.view && V5613.view.type === 'decision') { const c0 = L.getDecision(V5613.view.id); busy = !!(c0 && (c0.status === 'pending_master' || c0.status === 'awaiting_boss_confirm')); }
  } catch (e) {}
  try {
    const lv = (compById('karina') || {}).lv || 1;
    const flow = L.rumorFlow({ level: lv, originTown: v5613OriginTownNow(), party: v5613PartyForLD(), codex: cx });
    if (flow && flow.rumor) {
      try { if (flow.reaction && flow.reaction.text) toast(flow.reaction.text, 'gold'); } catch (e) {}
      if (!busy) v5613OpenDecision(flow.proposal, { source: 'rumor' });
    }
  } catch (e) {}
}

/* ── 9. 마을 NPC 첫 대화(상점 열기) → 관계망 20슬롯(인연) 기록 ── */
function v5613OnNpcShopOpen(actor) {
  try {
    const id = actor && actor.def && actor.def.id; if (!id || !V5613.codex || !V5613.npcRel) return;
    const slots = (V5613.npcRel.slots || []).filter(s => s && s.npc_id === id);
    for (const s of slots) {
      const r = V5613.codex.recordNpcRelation(s);
      if (r && r.added) { try { toast('이야기 수첩 — 인연 「' + (s.relation_name || s.npc_name) + '」 기록', 'teal'); } catch (e) {} }
    }
  } catch (e) {}
}

/* ── 10. 시트 동작 핸들러 (설정 · 스토리) ── */
function v5613SheetAct(act, el) {
  if (!act) return false;
  if (act === 'v5613-hardcore') { v5613ToggleHardcore(); return true; }
  return false;
}

/* ── 11. 검증 API ── */
function v5613SetupApi(A) {
  A.v5613 = {
    version: 'v5.6.13',
    info: () => {
      const cx = V5613.codex, L = V5613.living;
      let codex = null, living = null, rel = null, rel220 = null;
      try { if (cx) { const s = cx.summary(); codex = { total: s.total, byCategory: s.byCategory, bonus: s.bonus }; } } catch (e) {}
      try { if (L) living = { hardcore: L.getSettings().hardcoreMode, bossMode: L.getSettings().bossConfirmMode, stats: L.getStats(), pendingDecisions: L.listPending().length, pendingPermissions: L.listPermissions({ status: 'pending' }).length }; } catch (e) {}
      try { if (RELG) { const s = RELG.summary(); rel = { total: s.total, hidden: s.hidden, byGrade: s.byGrade, ext: relExtInfo, npc: relExt220 }; } } catch (e) {}
      const pack = V5613.pack || {};
      const packCount = ['destination_banter', 'town_npc_banter', 'defiance_duel', 'fatal_memorial', 'camp_life', 'level_rumors_100'].reduce((a, k) => a + ((pack[k] && pack[k].length) || 0), 0);
      return { ready: V5613.ready, bootErr: V5613.bootErr, hasCodex: !!cx, hasLiving: !!L, hasPack: !!V5613.pack, packLines: packCount, rumorLines: (pack.level_rumors_100 || []).length,
        npcSlots: V5613.npcRel && V5613.npcRel.slots ? V5613.npcRel.slots.length : 0, codex: codex, living: living, rel: rel,
        highwayPlan: (() => { const o = {}; let t = 0; for (const k in HIGHWAY_SPAWN_PLANS) { const s = HIGHWAY_SPAWN_PLANS[k].reduce((a, b) => a + b, 0); o[k] = s; t += s; } return { zones: o, total: t }; })(),
        maxAggro: V5613_MAX_AGGRO_PER_ALLY, atkScale: V5613_ENEMY_ATK_SCALE };
    },
    balance: () => ({ atkScale: V5613_ENEMY_ATK_SCALE, atkScaleByMap: { island: v5613EnemyAtkScaleForMap('island'), highway: v5613EnemyAtkScaleForMap('highway'), catacomb: v5613EnemyAtkScaleForMap('catacomb'), silver_citadel: v5613EnemyAtkScaleForMap('silver_citadel'), boss_island: v5613EnemyAtkScaleForMap('boss_island'), boss_catacomb: v5613EnemyAtkScaleForMap('boss_catacomb') }, aggroCap: V5613_MAX_AGGRO_PER_ALLY, map: state.map }),
    enemySample: () => enemies.filter(e => e && !e.dying && e.hp > 0).map(e => { const raw = e.enemyDef ? Math.round(e.enemyDef.atk * Math.pow(1.085, (e.enemyLvl || 1) - (e.baseLv != null ? e.baseLv : (e.enemyLv || 1)))) : null; return { variant: e.variant || e.kind, lv: e.enemyLvl, atk: e.atk, rawAtk: raw, ratio: raw ? +(e.atk / raw).toFixed(3) : null, hp: Math.round(e.hp), hpMax: e.hpMax, boss: !!(e.enemyDef && e.enemyDef.boss), elite: !!(e.enemyDef && e.enemyDef.elite), passive: !!e.passive }; }),
    huntSnapshot: () => ({ gameT: +(state.gameT || 0).toFixed(2), map: state.map, leader: karinaUnit ? { alive: !!karinaUnit.alive, hp: Math.round(karinaUnit.hp || 0), hpMax: karinaUnit.comp ? karinaUnit.comp.hpMax : null, lv: karinaUnit.comp ? karinaUnit.comp.lv : null, def: karinaUnit.comp ? karinaUnit.comp.def : null, atk: karinaUnit.comp ? karinaUnit.comp.atk : null } : null, auto: !!(save && save.auto), kills: (save && save.kills) || 0, pots: save ? Object.assign({}, save.pots) : null, townReturns: state._v5613TownReturns || 0, enemies: enemies.filter(e => e && !e.dying && e.hp > 0).length }),
    codexState: () => { const cx = V5613.codex; if (!cx) return null; const s = cx.summary(); return { total: s.total, byCategory: s.byCategory, bonus: s.bonus, list: cx.list({ limit: 200 }) }; },
    codexSeed: (n, cat) => { const cx = V5613.codex; if (!cx) return null; const out = []; const k = cat || 'event'; const base = 'seed_' + k + '_' + Date.now() + '_'; for (let i = 0; i < n; i++) out.push(cx.discover({ id: base + i, category: k, title: '시험 기록 ' + i, text: '시험용 발견 기록' })); return out.length ? out[out.length - 1] : null; },
    openDecision: (proposal, opts) => { const d = v5613OpenDecision(proposal, opts || {}); return d ? { id: d.id, title: d.title, isBoss: d.isBoss, directConfirmRequired: d.directConfirmRequired, options: d.options, deadline: d.deadline, status: d.status } : null; },
    modalInfo: () => {
      const m = document.getElementById('ldModal'); if (!m) return null;
      const tm = document.getElementById('ldTimer'), kk = document.getElementById('ldKick'), ti = document.getElementById('ldTitle'), tx = document.getElementById('ldText'), nt = document.getElementById('ldNote'), rs = document.getElementById('ldRes');
      return { hidden: m.hidden, open: !m.hidden && m.classList.contains('open'), kick: kk ? kk.textContent : '', timer: tm ? tm.textContent : '', title: ti ? ti.textContent : '', text: tx ? tx.textContent : '', note: nt ? nt.textContent : '', res: rs ? rs.textContent : '',
        options: Array.from(document.querySelectorAll('#ldOpts [data-ld-opt]')).map(b => ({ key: b.getAttribute('data-ld-opt'), label: b.textContent, visible: b.getBoundingClientRect().width > 0 })),
        view: V5613.view ? Object.assign({}, V5613.view) : null };
    },
    clickOption: (key) => { const b = document.querySelector('#ldOpts [data-ld-opt="' + String(key) + '"]'); if (!b) return { ok: false, reason: 'no_button' }; b.click(); return { ok: true, modal: A.v5613.modalInfo(), decision: V5613.view && V5613.view.type === 'decision' ? V5613.living.getDecision(V5613.view.id) : null }; },
    tickNow: () => { v5613LdTick(); return A.v5613.modalInfo(); },
    closeModal: () => { v5613CloseLd(); return A.v5613.modalInfo(); },
    bossGate: (roomKey) => v5613BossConfirmGate(roomKey),
    setHardcore: (on) => { const L = V5613.living; if (!L) return null; return L.setHardcoreMode(!!on); },
    toggleHardcore: () => v5613ToggleHardcore(),
    hardcoreOn: () => v5613HardcoreOn(),
    setBossConfirmMode: (mode) => { const L = V5613.living; if (!L) return null; return L.setBossConfirmMode(mode); },
    requestLifeDuel: (opts) => { const L = V5613.living; if (!L) return null; const pt = v5613PartyForLD(); opts = opts || {}; return L.requestLifeDuel({ challenger: opts.challenger || pt[0], defender: opts.defender || pt[1] || pt[0], reason: opts.reason || '시험 생사결' }); },
    answerPermission: (id, key) => { const L = V5613.living; if (!L) return null; return L.answerPermission(id, key, Date.now()); },
    listPermissions: (f) => { const L = V5613.living; return L ? L.listPermissions(f || {}) : []; },
    resolveDuel: (opts) => { const L = V5613.living; if (!L) return null; const pt = v5613PartyForLD(); opts = opts || {}; return L.resolveStandardDuel({ challenger: opts.challenger || pt[0], defender: opts.defender || pt[1] || pt[0], context: 'test', rng: opts.rng }); },
    townReturn: () => ({ last: state._lastTownReturn || null, count: state._v5613TownReturns || 0, toast: state.lastDownToast || null, downToast: state.lastDownToast || null, reviveToast: state.lastReviveToast || null }),
    nearestTown: (mapKey, u) => { const t = v5613NearestTownReturn(mapKey, u); return { zoneId: t.zoneId, map: t.map, name: t.name, u: t.u, v: t.v }; },
    aggroInfo: () => {
      const counts = new Map(); let maxOn = 0, maxName = null, targeting = 0;
      for (const e of enemies) { if (!e || e.dying || e.hp <= 0) continue; if (e.target) { targeting++; const k = e.target; counts.set(k, (counts.get(k) || 0) + 1); } }
      for (const [k, n] of counts) { if (n > maxOn) { maxOn = n; maxName = k && k.comp ? k.comp.name : (k && k.kind) || 'x'; } }
      return { maxOnOne: maxOn, maxName: maxName, targeting: targeting, allyCount: counts.size, cap: V5613_MAX_AGGRO_PER_ALLY };
    },
    sepInfo: () => {
      const list = enemies.filter(e => e && !e.dying && e.hp > 0 && !(e.enemyDef && e.enemyDef.boss));
      let minD = 999, under = 0, closeOnes = 0; const near = [];
      for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
        const d = Math.hypot(list[i].x - list[j].x, list[i].z - list[j].z);
        if (d < minD) minD = d;
        if (d < 0.25) under++;
        if (d < 0.46) closeOnes++;
        if (d < 0.25 && near.length < 5) near.push({ a: list[i].variant || list[i].kind, b: list[j].variant || list[j].kind, d: +d.toFixed(3) });
      }
      return { n: list.length, minPairDist: +minD.toFixed(3), under025: under, under046: closeOnes, moves: state._v5613SepMoves || 0, near: near };
    },
    leader: () => karinaUnit ? { hp: Math.round(karinaUnit.hp), hpMax: karinaUnit.comp ? karinaUnit.comp.hpMax : null, alive: !!karinaUnit.alive, map: state.map, uv: (() => { const v = bgVFromZ(karinaUnit.z); return v == null ? null : [+worldToBgU(karinaUnit.x).toFixed(3), +v.toFixed(3)]; })(), safe: (safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || null } : null,
    zonesSeen: () => Object.keys(state._v5613SeenZones || {}),
    lastDecision: () => V5613.lastDecision, lastResult: () => V5613.lastResult
  };
}

/* v5.6.13 UI 클릭 위임 — 모달 옵션 버튼 */
try {
  const _ldOpts = document.getElementById('ldOpts');
  if (_ldOpts) _ldOpts.addEventListener('click', v5613OnLdClick);
} catch (e) {}
