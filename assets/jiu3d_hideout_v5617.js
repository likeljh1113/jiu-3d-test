/* ============================================================================
   《JIU ONLINE》 3D · v5.6.17 — 아지트 전면 리메이크 (고퀄 15평 무대 이미지 + 6인 상주 + [편성] 직결)
   jiu3d_hideout_v5617.js · window.JIU3D_HIDEOUT · ?v=5617 · 0 크레딧
   ────────────────────────────────────────────────────────────────────────────
   · v5.6.16 단색 회색 Three.js 박스 벽/미니어처 가구 룸 전면 폐기
     → 마스터님 합격 공식 컨셉 «hideout_15p_6heroes_45q.png» 를 1344×756 WebP 로 압축한
       assets/hideout/hideout_15p_stage.webp 를 1등급(일반) · 15평 메인 무대로 사용
   · 1등급: 체력단련장(오른쪽 회색 바닥) 완전 숨김 — 깔끔한 단일 15평 화면 + 우상단 소형
            «2등급(매직) 체력단련장 해금» 칩만 표시
   · 2등급+(매직) · 30~75평: hideout_layout_30p_stage.webp (기존 hideout_layout_concept_45q)
            로 체력단련장 날개 해금 표시 · 6종 GLB 는 추후 고퀄 배경 매칭용으로 안전 보존
   · 상주: 서로 다른 보유 영웅 최대 6명 (2D 전신 누끼 + 이름/Lv · 중복 key 제거 — «세이렌 2명» 오표시 0)
   · 상주 EXP(원정 EXP × 1/10~5/10 · 캡 Lv.최고-3) · 등급 버프 공 +1~+5 · [등급/분양] 100% 유지
   · [편성] → 아지트 직결: 하단 슬림 편성 바 (리더 + 동료 1명 · [전투력순] · [등급순] · [상세 목록])
   · 저장: save.agitRoom 서브 객체 하나만 (새 localStorage 키 0 · 실사용 세이브 jiu3d_v5_save 보존)
   · 유니코드 이모지 0 · 단색 선형 SVG 만
   ============================================================================ */
(function (global) {
  'use strict';

  var VERSION = '5.6.25';
  var ASSET_VER = '5631';
  var ROOM_W0 = 7.5, ROOM_D0 = 6.5;   // 15평 (~50㎡) 기준 방 크기 (m)

  var STAGE_T1 = 'assets/hideout/hideout_15p_empty.webp';   /* v5.6.25: 빈 15평 오두막 여관방 (사람 0명 · 낯선 NPC 6명 구워진 배경 폐기) — 진짜 내 동료 2D 누끼를 동적 배치 */
  var STAGE_T2 = 'assets/hideout/hideout_layout_30p_stage.webp';
  var GLB_PRESERVED = ['hideout_01_desk_opt.glb', 'hideout_02_chair_opt.glb', 'hideout_03_bed_opt.glb',
    'hideout_04_dummy_opt.glb', 'hideout_05_treadmill_opt.glb', 'hideout_06_bench_opt.glb'];

  /* 1~5등급 — 공식 등급 색(일반·매직·희귀·영웅·전설) + BIBLE 확정 버프 (v5.6.16 규칙 그대로) */
  var TIERS = [
    { tier: 1, grade: 'common',   gradeName: '일반', name: '오두막 여관방',   pyeong: 15, price: 0,
      color: '#cfd6e2', atk: 1, expPct: 5,  regenPct: 10, ac: 0, dropPct: 0, movePct: 0,
      desc: '15평 단일 무대 — 2층 침대 3조(6자리) · 벽난로 · 작전 식탁 · 무기 거치대' },
    { tier: 2, grade: 'uncommon', gradeName: '매직', name: '모험가의 숙소', pyeong: 30, price: 3000,
      color: '#5fe08a', atk: 2, expPct: 10, regenPct: 20, ac: 1, dropPct: 0, movePct: 0,
      desc: '체력단련장 날개 개방 — 목인장 · 런닝머신 · 벤치프레스' },
    { tier: 3, grade: 'rare',     gradeName: '희귀', name: '기사단 회관',   pyeong: 45, price: 12000,
      color: '#4aa2ff', atk: 3, expPct: 15, regenPct: 30, ac: 2, dropPct: 3, movePct: 0,
      desc: '기사단이 쓰던 회관 — 넓어진 방과 드랍 +3%' },
    { tier: 4, grade: 'epic',     gradeName: '영웅', name: '영주의 성채 별관', pyeong: 60, price: 45000,
      color: '#ff4d57', atk: 4, expPct: 20, regenPct: 45, ac: 3, dropPct: 5, movePct: 0,
      desc: '영주의 성채 별관 — 드랍 +5% · AC -3' },
    { tier: 5, grade: 'legend',   gradeName: '전설', name: '왕실 아지트',   pyeong: 75, price: 150000,
      color: '#c07cff', atk: 5, expPct: 25, regenPct: 60, ac: 4, dropPct: 8, movePct: 5,
      desc: '왕실 아지트 — 이속 +5% · 드랍 +8% · 최고 등급' }
  ];
  var MAX_LEVEL_CAP = 60;
  var MAX_RESIDENT_CARDS = 6;

  var CFG = { hooks: {} };
  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.hooks) { Object.keys(cfg.hooks).forEach(function (k) { CFG.hooks[k] = cfg.hooks[k]; }); }
    return CFG;
  }
  function hook(name) { return CFG.hooks[name] || null; }
  function callHook(name, a, b, c) { var f = hook(name); if (!f) return null; try { return f(a, b, c); } catch (e) { return null; } }

  function tierDef(t) { return TIERS[Math.max(1, Math.min(5, Math.floor(t || 1))) - 1]; }

  /* ── 저장 서브 객체 (save.agitRoom — v5.6.16 100% 호환 · 새 localStorage 키 0) ── */
  function ensureRoom(save) {
    if (!save) return null;
    if (!save.agitRoom || typeof save.agitRoom !== 'object') {
      save.agitRoom = { v: 1, tier: 1, joinedAt: Date.now(), upgradedAt: 0, stayExpGranted: 0, stayExpAt: 0, stayLog: [] };
    }
    var ar = save.agitRoom;
    var t = Math.floor(Number(ar.tier) || 1); if (t < 1) t = 1; if (t > 5) t = 5;
    ar.tier = t; ar.v = 1;
    return ar;
  }
  function tierOf(save) { var ar = ensureRoom(save); return ar ? ar.tier : 1; }
  function roomScale(t) { return Math.sqrt(tierDef(t).pyeong / 15); }

  /* ── 등급별 영구 버프 (공격력 +1~+5 · EXP +5%~+25% · 회복 · AC · 드랍 · 이속) ── */
  function buffOf(save) {
    var d = tierDef(tierOf(save));
    return { tier: d.tier, atk: d.atk, expPct: d.expPct, regenPct: d.regenPct, ac: d.ac, dropPct: d.dropPct, movePct: d.movePct,
      color: d.color, grade: d.grade, gradeName: d.gradeName, name: d.name, pyeong: d.pyeong };
  }
  function buffSummaryText(b) {
    b = b || { atk: 1, expPct: 5, regenPct: 10, ac: 0, dropPct: 0, movePct: 0 };
    var out = ['공 +' + b.atk, 'EXP +' + b.expPct + '%', '회복 +' + b.regenPct + '%'];
    if (b.ac > 0) out.push('AC -' + b.ac);
    if (b.dropPct > 0) out.push('드랍 +' + b.dropPct + '%');
    if (b.movePct > 0) out.push('이속 +' + b.movePct + '%');
    return out.join(' · ');
  }

  /* ── 비출격 대기 동료 (상주) — 서로 다른 보유 영웅 중복 제거 ─────────── */
  function residentKeyOf(c) { return String((c && (c.key || c.name)) || ''); }
  function residentsOf(save) {
    if (!save || !Array.isArray(save.owned)) return [];
    var RK = { common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, hidden: 5 };
    var list = [], seen = {};
    for (var i = 0; i < save.owned.length; i++) {
      var c = save.owned[i]; if (!c || c.id === 'karina') continue;
      if ((save.party || []).indexOf(c.id) >= 0) continue;
      var busy = false;
      try { var f = hook('isBusy'); if (f) busy = !!f(c); } catch (e) {}
      if (busy) continue;
      /* v5.6.17: 같은 영웅(key) 중복 상주 오표시 제거 — 상위 등급·높은 레벨 1명만 */
      var rk = residentKeyOf(c);
      if (rk && seen[rk]) continue;
      if (rk) seen[rk] = 1;
      list.push(c);
    }
    list.sort(function (a, b2) {
      return ((RK[b2.grade] || 0) - (RK[a.grade] || 0)) || ((b2.lv || 1) - (a.lv || 1)) || String(a.name || '').localeCompare(String(b2.name || ''), 'ko');
    });
    /* 정렬 뒤 혹시라도 같은 key 가 섞이지 않게 한 번 더 거른다 (같은 key 중 최상위만) */
    var out = [], seen2 = {};
    for (var j = 0; j < list.length; j++) {
      var c2 = list[j], k2 = residentKeyOf(c2);
      if (k2 && seen2[k2]) continue;
      if (k2) seen2[k2] = 1;
      out.push(c2);
    }
    return out;
  }
  /* 상주 표시용 — 중복 없는 서로 다른 보유 영웅 최대 6명 (리더 포함) */
  function showcaseOf(save) {
    var res = residentsOf(save);
    var out = [], seen = {};
    var ldr = null;
    if (save && Array.isArray(save.owned)) { for (var i = 0; i < save.owned.length; i++) if (save.owned[i] && save.owned[i].id === 'karina') { ldr = save.owned[i]; break; } }
    if (ldr) { out.push({ c: ldr, role: 'leader' }); var lk = residentKeyOf(ldr); if (lk) seen[lk] = 1; }
    for (var j = 0; j < res.length && out.length < MAX_RESIDENT_CARDS; j++) {
      var k = residentKeyOf(res[j]); if (k && seen[k]) continue; if (k) seen[k] = 1;
      out.push({ c: res[j], role: 'resident' });
    }
    return out;
  }

  /* ── v5.6.25: 인원 공식 — 출격 파티 최대 2명(리더 1 + 파티원 1) + 아지트 대기 최대 4명 = 총 6명 ──
     나머지 보유 동료는 [상세 목록]에서 본다. 빈 15평 방 무대의 6개 자연 좌표(식탁 주변·벽난로 곁·침대 앞·문 앞)에 세운다. */
  /* v5.6.26 (#70097 · #70107 · #70119): 실제 15평 바닥 4좌표 — 가구 위/공중 0 · 서로 넉넉한 간격(이름표 겹침 0)
     · z = 발 Y 순서(뒤→앞 · 앞 캐릭터가 위에 그려짐) · 아래 4곳은 대기(휴식) 동료 최대 4명만 세운다 */
  var ACTOR_SLOTS = [
    { x: 55.0, y: 55.6, z: 1 },   /* ① 벽난로 앞 빈 바닥 (뒤) */
    { x: 24.0, y: 66.0, z: 2 },   /* ② 왼쪽 침대 앞 바닥 */
    { x: 70.0, y: 74.0, z: 3 },   /* ③ 아치문 앞 바닥 */
    { x: 39.5, y: 80.5, z: 4 }    /* ④ 식탁 앞(아래) 바닥 (앞) */
  ];
  var MAX_ROSTER = 4, MAX_STANDBY = 4;
  /* v5.6.26 (#70119): 무대에는 «사냥/출격 중인 동료 제외 → 대기(휴식) 동료만» 최대 4명!
     residentsOf(save) 가 이미 리더·출격 파티·원정/부상/전몰/휴식(바쁜 동료)을 제외한다. */
  function rosterOf(save) {
    var out = [], seen = {};
    if (!save || !Array.isArray(save.owned)) return out;
    var res = residentsOf(save), added = 0;
    for (var j = 0; j < res.length && added < MAX_STANDBY && out.length < MAX_ROSTER; j++) {
      var rk = residentKeyOf(res[j]); if (rk && seen[rk]) continue; if (rk) seen[rk] = 1;
      out.push({ c: res[j], role: 'standby', tag: '대기' }); added++;
    }
    return out;
  }
  /* 출격 중인 필드 파티(리더 1 + 편성 동료) 수 — 하단 편성 바 · 상단 배지용 */
  function partyCountOf(save) {
    if (!save) return 0;
    var n = 0;
    var arr = save.owned || [];
    for (var i = 0; i < arr.length; i++) if (arr[i] && arr[i].id === 'karina') { n = 1; break; }
    var party = save.party || [];
    for (var p = 0; p < party.length; p++) {
      for (var q = 0; q < arr.length; q++) if (arr[q] && arr[q].id === party[p] && party[p] !== 'karina') { n++; break; }
    }
    return n;
  }
  function rosterCounts(save) {
    var r = rosterOf(save), standby = r.length;
    var party = partyCountOf(save);
    var total = (save && Array.isArray(save.owned)) ? save.owned.length : 0;
    return { shown: standby, party: party, standby: standby, empty: Math.max(0, MAX_ROSTER - standby), totalOwned: total, restOwned: Math.max(0, total - party - standby) };
  }

  /* 상주 EXP 규칙 — 원정 EXP의 tier/10 (1/10 ~ 5/10) · 레벨 캡 = 최고 레벨 - 3 */
  function residentRateOf(save) { return tierOf(save) / 10; }
  function capLevelOf(save) {
    var mx = 1; var arr = (save && save.owned) || [];
    for (var i = 0; i < arr.length; i++) { var lv = Number(arr[i] && arr[i].lv) || 1; if (lv > mx) mx = lv; }
    return Math.max(1, mx - 3);
  }
  function applyResidentExp(save, expedExp, now) {
    var ar = ensureRoom(save); if (!ar) return null;
    var base = Math.max(0, Math.round(Number(expedExp) || 0));
    var rate = ar.tier / 10, capLv = capLevelOf(save);
    var res = residentsOf(save), gain = Math.round(base * rate);
    var applied = [], skipped = 0;
    if (gain > 0 && res.length) {
      var expNeedF = hook('expNeed'), recalcF = hook('recalcComp');
      for (var i = 0; i < res.length; i++) {
        var c = res[i]; if (!c) continue;
        if ((c.lv || 1) >= capLv || (c.lv || 1) >= MAX_LEVEL_CAP) { skipped++; continue; }
        c.exp = Math.max(0, Math.floor(c.exp || 0)) + gain;
        var leveled = false, need = 0;
        for (var guard = 0; guard < 60 && (c.lv || 1) < capLv && (c.lv || 1) < MAX_LEVEL_CAP; guard++) {
          need = expNeedF ? expNeedF(c.lv) : 100;
          if (!(need > 0) || c.exp < need) break;
          c.exp -= need; c.lv = (c.lv || 1) + 1; leveled = true;
        }
        if ((c.lv || 1) >= capLv) c.exp = Math.min(c.exp, Math.max(0, (expNeedF ? expNeedF(c.lv) : 100) - 1));
        if (leveled && recalcF) { try { recalcF(c); } catch (e) {} }
        applied.push({ id: c.id, name: c.name, lv: c.lv, gain: gain, leveled: leveled });
      }
    }
    ar.stayExpGranted = (ar.stayExpGranted || 0) + gain * applied.length;
    ar.stayExpAt = now || Date.now();
    ar.stayLog = Array.isArray(ar.stayLog) ? ar.stayLog : [];
    ar.stayLog.push({ at: ar.stayExpAt, base: base, rate: rate, gain: gain, n: applied.length, skipped: skipped });
    if (ar.stayLog.length > 12) ar.stayLog = ar.stayLog.slice(-12);
    return { base: base, rate: rate, gain: gain, n: applied.length, skipped: skipped, capLv: capLv, applied: applied, names: applied.map(function (x) { return x.name; }) };
  }

  /* ── 등급 업그레이드 (분양) ──────────────────────────────────────────── */
  function upgrade(save, opts) {
    opts = opts || {};
    var ar = ensureRoom(save); if (!ar) return { ok: false, reason: 'no-save' };
    if (ar.tier >= 5) return { ok: false, reason: 'max', tier: ar.tier };
    var next = TIERS[ar.tier];
    var have = Number(save.lumen) || 0;
    if (have < next.price) return { ok: false, reason: 'lumen', need: next.price, have: have, next: next.tier };
    save.lumen = have - next.price;
    ar.tier = next.tier; ar.upgradedAt = Date.now();
    try { var rc = hook('recalcAll'); if (rc) rc(); } catch (e) {}
    return { ok: true, tier: next.tier, spent: next.price, def: next, from: next.tier - 1 };
  }
  function setTier(save, n) {   // 검증 전용 (UI 미노출)
    var ar = ensureRoom(save); if (!ar) return null;
    ar.tier = Math.max(1, Math.min(5, Math.floor(Number(n) || 1)));
    try { var rc = hook('recalcAll'); if (rc) rc(); } catch (e) {}
    return ar.tier;
  }

  function snapshot(save, now) {
    var ar = ensureRoom(save); var def = tierDef(ar ? ar.tier : 1);
    var next = def.tier < 5 ? TIERS[def.tier] : null;
    var res = residentsOf(save);
    var lumen = save ? (Number(save.lumen) || 0) : 0;
    return {
      tier: def.tier, def: def, next: next, lumen: lumen,
      canBuy: !!(next && lumen >= next.price),
      buff: buffOf(save), buffText: buffSummaryText(buffOf(save)),
      residents: res.length, residentNames: res.slice(0, 8).map(function (c) { return c.name; }),
      residentsDistinct: res.length,
      /* v5.6.25: 화면 표시 인원 = 출격 파티(최대 2) + 아지트 대기(최대 4) = 최대 6명, 나머지는 [상세 목록] */
      roster: rosterOf(save).map(function (x) { return { id: x.c.id, key: x.c.key, name: x.c.name, lv: x.c.lv || 1, grade: x.c.grade, role: x.role, tag: x.tag }; }),
      rosterCounts: rosterCounts(save),
      shownResidents: rosterCounts(save).shown, partyShown: rosterCounts(save).party, standbyShown: rosterCounts(save).standby, emptySlots: rosterCounts(save).empty,
      trainUnlocked: def.tier >= 2, trainNeedTier: 2,
      residentRate: def.tier / 10, residentRateText: def.tier + '/10', capLv: capLevelOf(save),
      roomScale: roomScale(def.tier), roomW: +(ROOM_W0 * roomScale(def.tier)).toFixed(2), roomD: +(ROOM_D0 * roomScale(def.tier)).toFixed(2),
      stayExpGranted: (ar && ar.stayExpGranted) || 0, stayLog: (ar && ar.stayLog) || [], upgradedAt: (ar && ar.upgradedAt) || 0,
      stage: def.tier >= 2 ? STAGE_T2 : STAGE_T1, mode: S.mode
    };
  }

  /* ══════════════════════════════════════════════════════════════════════
     아지트 무대 (이미지 스테이지 + DOM 오버레이 · WebGL 박스 룸 폐기)
     ══════════════════════════════════════════════════════════════════════ */
  var S = {
    open: false, mode: 'home', tier: 1, t0: 0,
    fail: null, lastSnapshot: null, lastPartyResult: null,
    stageLoaded: {}, modelErrors: [], residentShown: [], actorShown: []
  };

  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function cutoutUrl(key) { return key ? ('assets/fullbody_2d/fb_' + String(key) + '_cutout.webp?v=' + ASSET_VER) : ''; }

  /* ── 무대 이미지 (1등급 15평 / 2등급+ 체력단련장 날개) ───────────────── */
  function applyStage() {
    var img = document.getElementById('agitStageImg'); if (!img) return;
    var url = (S.tier >= 2 ? STAGE_T2 : STAGE_T1) + '?v=' + ASSET_VER;
    if (img.getAttribute('data-src') !== url) { img.setAttribute('data-src', url); img.src = url; }
    img.setAttribute('data-tier', String(S.tier));
    img.setAttribute('data-stage', S.tier >= 2 ? 'layout_30p_gym' : 'hideout_15p');
    var st = document.getElementById('agitStage'); if (st) st.setAttribute('data-tier', String(S.tier));
    var wb = document.getElementById('agitWingBadge');
    if (wb) {
      if (S.tier >= 2) {
        var d = tierDef(S.tier);
        wb.hidden = false;
        wb.innerHTML = '<i>체력단련장 개방</i><b>' + d.pyeong + '평 · ' + esc(d.gradeName) + ' ' + d.tier + '등급</b>' +
          '<span>목인장 · 런닝머신 · 벤치프레스 · 6종 GLB 보존</span>';
      } else { wb.hidden = true; wb.innerHTML = ''; }
    }
    /* 1등급: 오른쪽 어두운 회색 체력단련장 바닥 완전 숨김 (별도 잠금 오버레이 0 — 우상단 소형 칩만) */
    var gl = document.getElementById('agitGymLock'); if (gl) { gl.hidden = true; gl.innerHTML = ''; }
    try { layoutActorLayer(); } catch (e) {}
  }

  /* ── v5.6.25: 빈 15평 방 무대 위 동적 2D 누끼 배치 (이미지 object-fit:cover 박스와 1:1 좌표) ── */
  function actorLayerEl() {
    var st = document.getElementById('agitStage'); if (!st) return null;
    var layer = document.getElementById('agitActors');
    if (!layer) { layer = document.createElement('div'); layer.className = 'hr-actors'; layer.id = 'agitActors'; layer.setAttribute('aria-hidden', 'true'); st.appendChild(layer); }
    return layer;
  }
  function layoutActorLayer() {
    var st = document.getElementById('agitStage'), img = document.getElementById('agitStageImg'), layer = actorLayerEl();
    if (!st || !layer) return null;
    var sw = st.clientWidth || 0, sh = st.clientHeight || 0;
    var iw = (img && img.naturalWidth) || 1344, ih = (img && img.naturalHeight) || 756;
    if (!sw || !sh) return null;
    var k = Math.max(sw / iw, sh / ih), dw = iw * k, dh = ih * k;
    var left = (sw - dw) / 2, top = (sh - dh) * 0.52;   /* CSS object-position: 50% 52% 와 동일 */
    var sig = [Math.round(left), Math.round(top), Math.round(dw), Math.round(dh)].join(',');
    if (layer.getAttribute('data-box') !== sig) {
      layer.setAttribute('data-box', sig);
      layer.style.left = left.toFixed(1) + 'px'; layer.style.top = top.toFixed(1) + 'px';
      layer.style.width = dw.toFixed(1) + 'px'; layer.style.height = dh.toFixed(1) + 'px';
    }
    return { left: left, top: top, w: dw, h: dh };
  }
  function renderActors() {
    var layer = actorLayerEl(); if (!layer) return 0;
    var save = callHook('save'); if (!save) { layer.innerHTML = ''; return 0; }
    var show = S.tier < 2;   /* 15평 빈 방(1등급) 무대 좌표 — 2등급+ 체력단련장 레이아웃에선 숨김 */
    layer.style.display = show ? '' : 'none';
    if (!show) { layer.innerHTML = ''; layer.setAttribute('data-count', '0'); S.actorShown = []; return 0; }
    var list = rosterOf(save), html = '';
    for (var i = 0; i < list.length && i < ACTOR_SLOTS.length; i++) {
      var e = list[i], c = e.c, sl = ACTOR_SLOTS[i];
      var G = (global.GRADES && global.GRADES[c.grade]) || null;
      var gc = (G && G.color) || '#cfd6e2';
      var url = cutoutUrl(c.key);
      /* v5.6.26 (#70107): 방 가구 비율(cm) 기준 스케일 — 기준 170cm = 1.00 · 160~196cm → 0.94~1.15 */
      var cmN = Number(c.cm) || 170;
      var cs = Math.max(0.92, Math.min(1.16, +(cmN / 170).toFixed(3)));
      var bd = (3.4 + ((i * 37) % 11) * 0.09).toFixed(2) + 's';
      var ad = (-(0.2 + i * 0.73)).toFixed(2) + 's';
      var tilt = ((i % 2 ? -1 : 1) * (0.30 + ((i * 13) % 5) * 0.03)).toFixed(2) + 'deg';
      html += '<div class="hr-actor ' + e.role + '" data-slot="' + i + '" data-key="' + esc(c.key || '') + '" data-cid="' + esc(c.id || '') + '" data-role="' + e.role + '" data-cm="' + cmN + '"' +
        ' style="left:' + sl.x + '%;top:' + sl.y + '%;--gc:' + gc + ';--az:' + sl.z + ';--cs:' + cs + ';--bd:' + bd + ';--ad:' + ad + ';--tilt:' + tilt + ';z-index:' + sl.z + '">' +
        (url ? '<img src="' + url + '" alt="" draggable="false" loading="lazy" onerror="this.style.display=\'none\'">' : '<div class="hr-actor-fb">' + esc(String(c.name || '?').slice(0, 1)) + '</div>') +
        '<span class="hr-actor-tag"><b>' + esc(c.name) + '</b><i>Lv.' + (c.lv || 1) + ' · ' + e.tag + '</i></span></div>';
    }
    layer.innerHTML = html;
    layer.setAttribute('data-count', String(list.length));
    S.actorShown = list.map(function (x, ix) { return { id: x.c.id, key: x.c.key, name: x.c.name, lv: x.c.lv || 1, role: x.role, tag: x.tag, x: ACTOR_SLOTS[ix].x, y: ACTOR_SLOTS[ix].y, z: ACTOR_SLOTS[ix].z, cm: Number(x.c.cm) || 170 }; });
    layoutActorLayer();
    return list.length;
  }

  /* ── 상주 6인 도크 (서로 다른 보유 영웅 최대 6명) ───────────────────── */
  function residentCardHtml(entry, idx) {
    var c = entry.c, role = entry.role;
    var G = (global.GRADES && global.GRADES[c.grade]) || null;
    var gc = (G && G.color) || (role === 'leader' ? '#ffd25a' : '#cfd6e2');
    var GKR = { common: '일반', uncommon: '매직', rare: '희귀', epic: '영웅', legend: '전설', hidden: '히든' };
    var gn = GKR[c.grade] || (G && G.name) || (c.grade || '');
    var url = cutoutUrl(c.key);
    var tag = role === 'leader' ? '<em class="hr-rc-role lead">리더</em>' : (role === 'party' ? '<em class="hr-rc-role lead">출격</em>' : '');
    return '<div class="hr-rcard' + (role === 'leader' ? ' leader' : '') + '" data-res-idx="' + idx + '" data-key="' + esc(c.key || '') + '" data-cid="' + esc(c.id || '') + '" style="--gc:' + gc + '" title="' + esc(c.name) + '">' +
      '<div class="hr-rc-img">' + (url ? '<img src="' + url + '" alt="" draggable="false" loading="lazy" onerror="this.style.display=\'none\'">' : '') + '<span class="hr-rc-fb">' + esc(String(c.name || '?').slice(0, 1)) + '</span></div>' +
      '<div class="hr-rc-info"><b>' + esc(c.name) + '</b>' + tag + '<span>Lv.' + (c.lv || 1) + ' · ' + esc(gn) + '</span></div>' +
      '</div>';
  }
  function renderResidents() {
    var el = document.getElementById('agitResidents'); if (!el) return 0;
    var save = callHook('save'); if (!save) { el.innerHTML = ''; return 0; }
    var list = rosterOf(save);   /* v5.6.25: 출격 파티(최대 2) + 아지트 대기(최대 4) = 최대 6명 */
    S.residentShown = list.map(function (x) { return { id: x.c.id, key: x.c.key, name: x.c.name, role: x.role }; });
    el.innerHTML = list.map(function (x, i) { return residentCardHtml(x, i); }).join('');
    el.setAttribute('data-count', String(list.length));
    el.setAttribute('data-distinct-keys', String(list.reduce(function (a, x) { var k = residentKeyOf(x.c); if (a.indexOf(k) < 0) a.push(k); return a; }, []).length));
    return list.length;
  }

  /* ── 하단 슬림 편성 바 ([편성] → 아지트 직결 · PARTY_MAX=1 유지) ─────── */
  function partyState() {
    var ps = callHook('partyState');
    if (ps) return ps;
    return { leader: null, companion: null, partyMax: 1, partyCount: 1 };
  }
  function renderPartyBar() {
    var el = document.getElementById('agitPartyBar'); if (!el) return;
    /* v5.6.26 (#70119): 하단 편성 바는 두 모드 모두 표시 — 출격 중인 리더·동료를 «출격 중»으로 표시(교체/관리 유지) */
    el.hidden = false;
    var ps = partyState() || {};
    var L = ps.leader, C = ps.companion;
    var lc = (L && L.gradeColor) || '#ffd25a';
    var cc = (C && C.gradeColor) || '#8fa39a';
    var slot1 = C
      ? '<div class="hr-ps-slot filled" style="--gc:' + cc + '" data-slot="1"><span class="hr-ps-no">1</span><div class="hr-ps-info"><b>' + esc(C.name) + '</b><span><b class="hr-ps-lead">출격 중</b> · Lv.' + (C.lv || 1) + ' · ' + esc(C.gradeName || '') + ' · 전투력 ' + ((C.combatPower || 0).toLocaleString('en-US')) + '</span></div></div>'
      : '<div class="hr-ps-slot empty" data-slot="1"><span class="hr-ps-no">1</span><div class="hr-ps-info"><b>비어 있음</b><span>동료를 편성하면 함께 자동사냥합니다</span></div></div>';
    var leaderTxt = L ? ('<div class="hr-ps-slot leader" style="--gc:' + lc + '" data-slot="0"><span class="hr-ps-no">★</span><div class="hr-ps-info"><b>' + esc(L.name) + '</b><span>리더 (고정) · <b class="hr-ps-lead">출격 중</b> · Lv.' + (L.lv || 1) + ' · ' + esc(L.gradeName || '') + '</span></div></div>') : '';
    var canAuto = true;   /* v5.6.25: 만석이어도 [전투력순]/[등급순] = 즉시 교체 */
    el.innerHTML =
      '<div class="hr-ps-head"><span class="hr-ps-kick">편성 · 파티 ' + (ps.partyCount || 1) + '/' + ((ps.partyMax || 1) + 1) + '</span>' +
        '<span class="hr-ps-hint">리더 + 동료 1명 (PARTY_MAX=1)</span></div>' +
      '<div class="hr-ps-slots">' + leaderTxt + slot1 + '</div>' +
      '<div class="hr-ps-btns">' +
        '<button class="hr-ps-btn pow" type="button" data-agit-party="power" aria-label="전투력순 자동 편성">전투력순</button>' +
        '<button class="hr-ps-btn grd" type="button" data-agit-party="grade" aria-label="등급순 자동 편성">등급순</button>' +
        '<button class="hr-ps-btn gold" type="button" data-agit-party="detail" aria-label="상세 목록 열기">상세 목록</button>' +
      '</div>' +
      '<div class="hr-ps-note ok">만석이어도 [전투력순] · [등급순] = 리더 고정 · 최고 동료로 즉시 교체 · 나머지 동료는 [상세 목록]</div>';
    el.setAttribute('data-mode', 'party');
  }
  function onPartyBarClick(ev) {
    var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-agit-party]') : null;
    if (!b) return;
    var act = b.getAttribute('data-agit-party');
    if (S.mode !== 'party') { S.mode = 'party'; }
    if (act === 'detail') {
      callHook('openPartySheet');
      return;
    }
    if (act === 'power' || act === 'grade') {
      var r = callHook('autoFillParty', act);
      S.lastPartyResult = r || { ok: false, reason: 'no_hook' };
      renderPartyBar(); renderHud();
      var _nm = (act === 'power' ? '전투력순' : '등급순');
      if (r && r.ok && r.replaced) { try { callHook('toast', _nm + ' 교체 — ' + (r.prevNames || []).join(' · ') + ' → ' + (r.names || []).join(' · ') + ' (편성 ' + (r.partyCount || 2) + '/2)', 'gold'); } catch (e) {} }
      else if (r && r.ok) { try { callHook('toast', _nm + ' 자동 편성 — ' + (r.names || []).join(' · ') + ' (편성 ' + (r.partyCount || 2) + '/2)', 'gold'); } catch (e) {} }
      else if (r && r.reason === 'optimal') { try { callHook('toast', act === 'power' ? '이미 최고 전투력 편성입니다' : '이미 최고 등급 편성입니다', ''); } catch (e) {} }
      else { try { callHook('toast', '자동 편성할 수 있는 대기 동료가 없습니다', ''); } catch (e) {} }
    }
  }

  /* ── HUD (상단 슬림 바 + [등급/분양] 패널) ───────────────────────────── */
  function renderHud() {
    var save = callHook('save');
    if (!save) return null;
    var snap = snapshot(save, Date.now()); S.lastSnapshot = snap;
    var d = snap.def;
    var tEl = document.getElementById('agitRoomTitle');
    if (tEl) tEl.innerHTML = '<span class="hr-grade" style="--gc:' + d.color + '">' + esc(d.gradeName) + ' ' + d.tier + '등급</span>' +
      '<b class="hr-rtitle">' + esc(d.name) + '</b><span class="hr-rp">' + d.pyeong + '평 · ' + snap.roomW.toFixed(1) + 'm × ' + snap.roomD.toFixed(1) + 'm</span>';
    var cEl = document.getElementById('agitRoomChips');
    if (cEl) cEl.innerHTML =
      '<span class="hr-chip res" id="agitChipResident" title="무대에는 아지트 대기(휴식) 동료 최대 4명만 · 출격 파티는 하단 편성 바"><i>상주</i><b>' + snap.standbyShown + '명</b><em class="hr-chip-sub">대기 · 출격 ' + snap.partyShown + '명</em></span>' +
      '<span class="hr-chip buff" id="agitChipBuff"><i>버프</i><b>' + esc(snap.buffText) + '</b></span>' +
      '<span class="hr-chip train' + (snap.trainUnlocked ? ' on' : ' off') + '" id="agitChipTrain"><i>체력단련장</i><b>' + (snap.trainUnlocked ? '개방' : '2등급(매직) 해금') + '</b></span>';
    var fEl = document.getElementById('agitRoomFoot');
    if (fEl) fEl.innerHTML = '<span>아지트 ' + d.tier + '등급 · ' + d.pyeong + '평</span><span>상주 EXP <b>원정 EXP × ' + snap.residentRateText + '</b> (캡 Lv.' + snap.capLv + ')</span><span>누적 상주 EXP <b>' + (snap.stayExpGranted || 0).toLocaleString('en-US') + '</b></span>';
    var rt = document.getElementById('agitReturn');
    if (rt) rt.textContent = S.mode === 'party' ? '← 아지트 닫기' : '← 사냥터 복귀';
    renderPanel();
    applyStage();
    try { renderActors(); } catch (e) {}
    renderResidents();
    renderPartyBar();
    return snap;
  }

  function renderPanel() {
    var el = document.getElementById('agitRoomPanel'); if (!el) return;
    var save = callHook('save'); if (!save) return;
    var snap = snapshot(save, Date.now());
    var cur = snap.tier, lumen = snap.lumen;
    var rows = TIERS.map(function (t) {
      var isCur = t.tier === cur, owned = t.tier <= cur;
      var b = t;
      var state, btn = '';
      if (isCur) state = '<span class="hr-st on">현재 등급</span>';
      else if (owned) state = '<span class="hr-st ok">완료</span>';
      else if (t.tier === cur + 1) {
        var can = lumen >= t.price;
        state = '<span class="hr-st next">다음 등급</span>';
        btn = '<button class="hr-buy' + (can ? ' gold' : '') + '" type="button" data-agit-act="buy" data-tier="' + t.tier + '"' + (can ? '' : ' disabled') + '>' +
          esc(can ? '분양 받기' : '루멘 부족') + ' · ' + t.price.toLocaleString('en-US') + '</button>';
      } else state = '<span class="hr-st lock">잠김</span>';
      return '<div class="hr-trow' + (isCur ? ' on' : '') + (owned ? ' owned' : '') + '" data-agit-tier="' + t.tier + '" style="--gc:' + t.color + '">' +
        '<span class="hr-tno">' + t.tier + '</span>' +
        '<div class="hr-tmain"><div class="hr-tname"><b style="color:' + t.color + '">' + esc(t.gradeName) + ' ' + t.tier + '등급</b> · ' + esc(t.name) + ' <i>' + t.pyeong + '평</i></div>' +
        '<div class="hr-tbuff">' + esc(buffSummaryText(t)) + ' · 상주 EXP ×' + (t.tier) + '/10' + (t.tier >= 2 ? ' · 체력단련장 개방' : '') + '</div>' +
        '<div class="hr-tdesc">' + esc(t.desc) + '</div></div>' +
        '<div class="hr-tright"><span class="hr-tprice">' + (t.price ? (t.price.toLocaleString('en-US') + ' 루멘') : '기본 제공') + '</span>' + state + btn + '</div></div>';
    }).join('');
    el.innerHTML = '<div class="hr-phead"><div><span class="hr-pkick">아지트 등급 · 분양</span><b class="hr-ptitle">1~5등급 — 체력단련장은 2등급(매직)부터</b></div>' +
      '<span class="hr-plumen">보유 루멘 <b>' + lumen.toLocaleString('en-US') + '</b></span>' +
      '<button class="hr-pclose" type="button" data-agit-act="panel-close">닫기</button></div>' +
      '<div class="hr-tlist">' + rows + '</div>' +
      '<div class="hr-pnote">등급이 오르면 공격력 +1~+5 · EXP +5%~+25% · 상주 EXP 1/10~5/10 (레벨 캡 = 최고 레벨 - 3) · 평수 15→75평(등급 × 15평)이 함께 올라갑니다.</div>';
  }

  function onPanelClick(ev) {
    var el = ev.target && ev.target.closest ? ev.target.closest('[data-agit-act]') : null;
    if (!el) return;
    var act = el.getAttribute('data-agit-act');
    if (act === 'panel-close') { togglePanel(false); return; }
    if (act === 'buy') {
      var save = callHook('save'); if (!save) return;
      var r = upgrade(save);
      if (r.ok) {
        callHook('saveNow'); callHook('updateHud');
        callHook('toast', '아지트 분양 완료 — ' + r.def.gradeName + ' ' + r.tier + '등급 «' + r.def.name + '» (' + r.def.pyeong + '평 · -' + r.spent.toLocaleString('en-US') + ' 루멘)', 'gold');
        applyTier(r.tier);
      } else if (r.reason === 'lumen') {
        callHook('toast', '루멘이 부족합니다 — 필요 ' + r.need.toLocaleString('en-US') + ' · 보유 ' + r.have.toLocaleString('en-US'), '');
      } else if (r.reason === 'max') callHook('toast', '이미 최고 등급(5등급 · 왕실 아지트)입니다', '');
      renderHud();
    }
  }

  function togglePanel(force) {
    var el = document.getElementById('agitRoomPanel'); if (!el) return;
    var want = (force == null) ? el.hidden : !!force;
    el.hidden = !want;
    if (want) renderPanel();
  }

  /* ── 등급 적용 (무대 이미지 교체 + 상주/편성 바 갱신) ─────────────────── */
  function applyTier(t) {
    S.tier = Math.max(1, Math.min(5, Math.floor(Number(t) || 1)));
    if (S.open) { applyStage(); renderResidents(); }
  }

  /* ── 열기 / 닫기 / 프레임 ────────────────────────────────────────────── */
  function open(renderer, THREE, opts) {
    var save = callHook('save'); if (!save) return false;
    opts = opts || {};
    S.mode = (opts.mode === 'party') ? 'party' : 'home';
    S.open = true; S.t0 = 0;
    var ov = document.getElementById('agitRoom'); if (ov) { ov.hidden = false; ov.setAttribute('data-mode', S.mode); }
    document.body.classList.add('agit-room-on');
    var ar = ensureRoom(save);
    S.tier = ar.tier;
    applyTier(S.tier);
    renderHud();
    togglePanel(false);
    return true;
  }
  function setMode(mode) {
    S.mode = (mode === 'party') ? 'party' : 'home';
    var ov = document.getElementById('agitRoom'); if (ov) ov.setAttribute('data-mode', S.mode);
    if (S.open) renderHud();
    return S.mode;
  }
  function close() {
    S.open = false;
    var ov = document.getElementById('agitRoom'); if (ov) ov.hidden = true;
    var pn = document.getElementById('agitRoomPanel'); if (pn) pn.hidden = true;
    document.body.classList.remove('agit-room-on');
    return true;
  }
  function isOpen() { return !!S.open; }
  function frame(rawDt, t) {
    if (!S.open) return false;
    if (rawDt > 0) S.t0 += rawDt; else S.t0 = t || 0;
    /* 은은한 무대 호흡만 DOM 으로 (WebGL 룸 폐기 · 박스 벽/가구 렌더 0) */
    var st = document.getElementById('agitStage');
    if (st && !st._bob) { st._bob = true; }
    try { layoutActorLayer(); } catch (e) {}
    return true;
  }

  function info() {
    var save = callHook('save');
    var snap = save ? snapshot(save, Date.now()) : null;
    var img = document.getElementById('agitStageImg');
    var rd = document.getElementById('agitResidents');
    return {
      version: VERSION, open: S.open, mode: S.mode, ready: true, tier: S.tier,
      models: GLB_PRESERVED.map(function (f) { return { id: f, file: 'assets/hideout/' + f, preserved: true, loaded: true }; }),
      modelErrors: S.modelErrors.slice(), fail: S.fail,
      residents: S.residentShown.slice(),
      actors: (S.actorShown || []).slice(), actorCount: (S.actorShown || []).length,
      actorLayer: (function () { var l = document.getElementById('agitActors'); return l ? { box: l.getAttribute('data-box'), display: l.style.display, count: l.getAttribute('data-count'), text: (l.innerText || '').replace(/\s+/g, ' ').trim(), nodes: Array.from(l.querySelectorAll('.hr-actor')).map(function (a) { var im = a.querySelector('img'); var r = a.getBoundingClientRect(); var ir = im ? im.getBoundingClientRect() : null; var cs = im ? global.getComputedStyle(im) : null; return { cid: a.getAttribute('data-cid'), key: a.getAttribute('data-key'), role: a.getAttribute('data-role'), left: a.style.left, top: a.style.top, z: a.style.zIndex, cm: a.getAttribute('data-cm'), cs: a.style.getPropertyValue('--cs'), tag: (a.querySelector('.hr-actor-tag') || {}).innerText || '', rect: { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom) }, tagRect: (function () { var t = a.querySelector('.hr-actor-tag'); if (!t) return null; var q = t.getBoundingClientRect(); return { x: Math.round(q.left), y: Math.round(q.top), w: Math.round(q.width), h: Math.round(q.height), right: Math.round(q.right), bottom: Math.round(q.bottom) }; })(), anim: cs ? { name: cs.animationName, dur: cs.animationDuration, delay: cs.animationDelay, origin: cs.transformOrigin } : null, img: im ? { src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, ok: im.complete && im.naturalWidth > 0, rect: ir ? { x: Math.round(ir.left), y: Math.round(ir.top), w: Math.round(ir.width), h: Math.round(ir.height), bottom: Math.round(ir.bottom) } : null } : null }; }) } : null; })(),
      stageFile: STAGE_T1,
      rosterCounts: save ? rosterCounts(save) : null,
      snapshot: snap,
      stage: img ? { src: img.getAttribute('src') || '', dataSrc: img.getAttribute('data-src') || '', dataTier: img.getAttribute('data-tier') || '', dataStage: img.getAttribute('data-stage') || '', nw: img.naturalWidth || 0, nh: img.naturalHeight || 0 } : null,
      gymLockHidden: (function () { var g = document.getElementById('agitGymLock'); return g ? !!g.hidden : true; })(),
      wingBadge: (function () { var w = document.getElementById('agitWingBadge'); return w ? { hidden: !!w.hidden, text: w.innerText.replace(/\s+/g, ' ').trim() } : null; })(),
      residentDock: rd ? { count: Node_list_count(rd), distinct: rd.getAttribute('data-distinct-keys') || '0', keys: S.residentShown.map(function (x) { return x.key; }), cards: Array.from(rd.querySelectorAll('.hr-rcard')).map(function (e) { return { key: e.getAttribute('data-key'), text: e.innerText.replace(/\s+/g, ' ').trim() }; }) } : null,
      partyBar: (function () { var p = document.getElementById('agitPartyBar'); return p ? { hidden: !!p.hidden, text: p.innerText.replace(/\s+/g, ' ').trim(), buttons: Array.from(p.querySelectorAll('[data-agit-party]')).map(function (b) { return { act: b.getAttribute('data-agit-party'), text: b.textContent.trim() }; }) } : null; })(),
      lastPartyResult: S.lastPartyResult,
      domOpen: (function () { var el = document.getElementById('agitRoom'); return el ? !el.hidden : false; })(),
      hudText: (function () { var el = document.getElementById('agitRoomHud'); return el ? el.innerText.replace(/\s+/g, ' ').trim() : ''; })(),
      canvas: (function () { var c = document.getElementById('stage'); return c ? { w: c.width, h: c.height } : null; })()
    };
  }
  function Node_list_count(rd) { return rd ? rd.querySelectorAll('.hr-rcard').length : 0; }

  global.JIU3D_HIDEOUT = {
    VERSION: VERSION, ASSET_VER: ASSET_VER, TIERS: TIERS, GLB_PRESERVED: GLB_PRESERVED,
    STAGE_T1: STAGE_T1, STAGE_T2: STAGE_T2,
    configure: configure,
    ensureRoom: ensureRoom, tierOf: tierOf, tierDef: tierDef, roomScale: roomScale,
    buffOf: buffOf, buffSummaryText: buffSummaryText,
    residentsOf: residentsOf, showcaseOf: showcaseOf, residentRateOf: residentRateOf, capLevelOf: capLevelOf, applyResidentExp: applyResidentExp,
    upgrade: upgrade, setTier: setTier, snapshot: snapshot,
    open: open, close: close, isOpen: isOpen, frame: frame, info: info, setMode: setMode,
    renderHud: renderHud, renderResidents: renderResidents, renderPartyBar: renderPartyBar, onPartyBarClick: onPartyBarClick,
    rosterOf: rosterOf, rosterCounts: rosterCounts, partyCountOf: partyCountOf, renderActors: renderActors, layoutActorLayer: layoutActorLayer, ACTOR_SLOTS: ACTOR_SLOTS,
    togglePanel: togglePanel, onPanelClick: onPanelClick, applyTier: applyTier, applyStage: applyStage, fitCamera: function () {}
  };
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this));
