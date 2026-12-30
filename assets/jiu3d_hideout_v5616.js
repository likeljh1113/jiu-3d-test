/* ============================================================================
   《JIU ONLINE》 3D · v5.6.16 — 3D 아지트 + 체력단련장 룸 (0 크레딧)
   jiu3d_hideout_v5616.js · window.JIU3D_HIDEOUT · ?v=5616
   ────────────────────────────────────────────────────────────────────────────
   · [아지트] 버튼 → 실제 3D 아지트 룸 (45° 쿼터뷰 직교 카메라 · 메인 렌더러 공유)
   · 완성 3D GLB 6종 배치: 중세 가구 3종(원목 책상·가죽 안락의자·여관 원목 침대)
                           + 체력단련장 3종(목인장·원목 톱니 런닝머신·무쇠 벤치프레스) — 2등급(매직)+ 해금
   · 아지트 1~5등급 공식 규칙: 공격력 +1~+5 · EXP +5%~+25% · 회복 +10%~+60% · AC -0~-4 · 드랍 +0~+8% · 이속 +0~+5%
     · 평수 15 / 30 / 45 / 60 / 75평 (tier * 15) · 방 스케일 sqrt(평/15)
     · 비출격 대기 동료 상주 EXP = 원정 EXP의 1/10 ~ 5/10 (레벨 캡 = 최고 레벨 - 3)
   · 저장: save.agitRoom 서브 객체 하나만 (새 localStorage 키 0 · 실사용 세이브 jiu3d_v5_save 보존)
   · 유니코드 이모지 0 · 단색 선형 SVG 만
   ============================================================================ */
(function (global) {
  'use strict';

  var VERSION = '5.6.16';
  var ASSET_VER = '5616';
  var ROOM_W0 = 7.5, ROOM_D0 = 6.5;   // 15평 (~50㎡) 기준 방 크기 (m)

  /* 1~5등급 — 공식 등급 색(일반·매직·희귀·영웅·전설) + BIBLE 확정 버프 */
  var TIERS = [
    { tier: 1, grade: 'common',   gradeName: '일반', name: '오두막 여관방',   pyeong: 15, price: 0,
      color: '#cfd6e2', atk: 1, expPct: 5,  regenPct: 10, ac: 0, dropPct: 0, movePct: 0,
      desc: '작은 여관방 — 원목 침대 · 책상 · 안락의자 3종' },
    { tier: 2, grade: 'uncommon', gradeName: '매직', name: '모험가의 숙소', pyeong: 30, price: 3000,
      color: '#5fe08a', atk: 2, expPct: 10, regenPct: 20, ac: 1, dropPct: 0, movePct: 0,
      desc: '체력단련장 개방 — 목인장 · 런닝머신 · 벤치프레스 3종' },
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

  var CFG = { hooks: {} };
  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.hooks) { Object.keys(cfg.hooks).forEach(function (k) { CFG.hooks[k] = cfg.hooks[k]; }); }
    return CFG;
  }
  function hook(name) { return CFG.hooks[name] || null; }
  function callHook(name, a, b, c) { var f = hook(name); if (!f) return null; try { return f(a, b, c); } catch (e) { return null; } }

  function tierDef(t) { return TIERS[Math.max(1, Math.min(5, Math.floor(t || 1))) - 1]; }

  /* ── 저장 서브 객체 (save.agitRoom) ─────────────────────────────────── */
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
  function roomScale(t) { return Math.sqrt(tierDef(t).pyeong / 15); }   // 15평 기준 √(평/15)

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

  /* ── 비출격 대기 동료 (상주) ─────────────────────────────────────────── */
  function residentsOf(save) {
    if (!save || !Array.isArray(save.owned)) return [];
    var RK = { common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, hidden: 5 };
    var list = [];
    for (var i = 0; i < save.owned.length; i++) {
      var c = save.owned[i]; if (!c || c.id === 'karina') continue;
      if ((save.party || []).indexOf(c.id) >= 0) continue;
      var busy = false;
      try { var f = hook('isBusy'); if (f) busy = !!f(c); } catch (e) {}
      if (busy) continue;
      list.push(c);
    }
    list.sort(function (a, b2) {
      return ((RK[b2.grade] || 0) - (RK[a.grade] || 0)) || ((b2.lv || 1) - (a.lv || 1)) || String(a.name || '').localeCompare(String(b2.name || ''), 'ko');
    });
    return list;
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
    var next = TIERS[ar.tier];   // 다음 등급 카드 (tier 2~5)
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
      trainUnlocked: def.tier >= 2, trainNeedTier: 2,
      residentRate: def.tier / 10, residentRateText: def.tier + '/10', capLv: capLevelOf(save),
      roomScale: roomScale(def.tier), roomW: +(ROOM_W0 * roomScale(def.tier)).toFixed(2), roomD: +(ROOM_D0 * roomScale(def.tier)).toFixed(2),
      stayExpGranted: (ar && ar.stayExpGranted) || 0, stayLog: (ar && ar.stayLog) || [], upgradedAt: (ar && ar.upgradedAt) || 0
    };
  }

  /* ══════════════════════════════════════════════════════════════════════
     3D 룸 씬 (Three.js · 45° 쿼터뷰 직교 카메라 · 메인 렌더러 공유)
     ══════════════════════════════════════════════════════════════════════ */
  var S = {
    open: false, ready: false, loading: null, tier: 1, scale: 1,
    THREE: null, renderer: null, scene: null, cam: null, root: null, shell: null,
    furn: {}, lights: {}, residents: [], motes: null,
    fail: null, t0: 0, modelErrors: [], lastSnapshot: null,
    modelList: []
  };

  var FURNITURE = [
    /* 왼쪽 = 휴식·전술 (중세 가구 3종) */
    { id: 'desk',  label: '중세 여관 원목 책상',     file: 'assets/hideout/hideout_01_desk_opt.glb',      x: -1.62, z: 1.70, ry: 0.46,  side: 'rest',  foot: [1.15, 0.68] },
    { id: 'chair', label: '원목·가죽 안락의자',      file: 'assets/hideout/hideout_02_chair_opt.glb',     x: -0.86, z: 1.32, ry: 1.18,  side: 'rest',  foot: [0.78, 0.78] },
    { id: 'bed',   label: '중세 여관 원목 침대',     file: 'assets/hideout/hideout_03_bed_opt.glb',       x: -2.78, z: -2.02, ry: -0.08, side: 'rest',  foot: [1.30, 1.05] },
    /* 오른쪽 = 체력단련장 (2등급+ 해금 · 3종) */
    { id: 'treadmill', label: '원목·톱니 런닝머신',  file: 'assets/hideout/hideout_05_treadmill_opt.glb', x: 1.42, z: -2.02, ry: 0.10,  side: 'gym', foot: [1.30, 0.85] },
    { id: 'bench',     label: '무쇠 벤치프레스',     file: 'assets/hideout/hideout_06_bench_opt.glb',     x: 2.68, z: -0.18, ry: -0.22, side: 'gym', foot: [1.25, 1.10] },
    { id: 'dummy',     label: '중세 훈련용 목인장',  file: 'assets/hideout/hideout_04_dummy_opt.glb',     x: 1.36, z: 1.72, ry: 0.18,  side: 'gym', foot: [1.05, 0.80] }
  ];

  /* ── 절차적 캔버스 텍스처 (0 크레딧) ─────────────────────────────────── */
  function makeCanvasTex(THREE, draw, w, h, rx, ry) {
    var c = document.createElement('canvas'); c.width = w || 512; c.height = h || 512;
    var g = c.getContext('2d'); draw(g, c.width, c.height);
    var tx = new THREE.CanvasTexture(c);
    tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(rx || 1, ry || 1);
    try { tx.encoding = THREE.sRGBEncoding; } catch (e) {}
    tx.anisotropy = 4;
    return tx;
  }
  function rngOf(seed) { var s = seed >>> 0 || 7; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

  function woodFloorTex(THREE) {
    return makeCanvasTex(THREE, function (g, w, h) {
      var r = rngOf(31);
      g.fillStyle = '#4b3220'; g.fillRect(0, 0, w, h);
      var rows = 8, rh = h / rows;
      for (var i = 0; i < rows; i++) {
        var v = 0.82 + r() * 0.34;
        g.fillStyle = 'rgb(' + Math.round(92 * v) + ',' + Math.round(60 * v) + ',' + Math.round(36 * v) + ')';
        g.fillRect(0, i * rh, w, rh);
        /* plank seams (staggered) */
        var off = (i % 2) * w * 0.5;
        for (var k = -1; k < 3; k++) {
          var x = off + k * w * 0.5;
          g.fillStyle = 'rgba(20,12,6,0.65)'; g.fillRect(x, i * rh, 2.5, rh);
        }
        /* grain lines */
        for (var n = 0; n < 16; n++) {
          g.strokeStyle = 'rgba(30,18,9,' + (0.10 + r() * 0.16) + ')'; g.lineWidth = 1;
          var y = i * rh + r() * rh;
          g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (r() - 0.5) * 5, w * 0.7, y + (r() - 0.5) * 5, w, y + (r() - 0.5) * 3); g.stroke();
        }
        g.fillStyle = 'rgba(15,9,4,0.8)'; g.fillRect(0, i * rh, w, 2.5);   // row seam
        /* nail dots */
        g.fillStyle = 'rgba(20,14,10,0.8)';
        for (var nx = 0; nx < 4; nx++) { g.beginPath(); g.arc(20 + nx * w / 4 + r() * 12, i * rh + 8, 2.2, 0, 6.283); g.fill(); }
      }
    }, 512, 512, 3, 3);
  }
  function stoneFloorTex(THREE) {
    return makeCanvasTex(THREE, function (g, w, h) {
      var r = rngOf(77);
      g.fillStyle = '#3d4046'; g.fillRect(0, 0, w, h);
      var rows = 6, cols = 4, th = h / rows, tw = w / cols;
      for (var j = 0; j < rows; j++) {
        for (var i = -1; i < cols + 1; i++) {
          var ox = (j % 2) * tw * 0.5;
          var x = i * tw + ox, y = j * th;
          var v = 0.82 + r() * 0.36;
          g.fillStyle = 'rgb(' + Math.round(88 * v) + ',' + Math.round(92 * v) + ',' + Math.round(98 * v) + ')';
          g.fillRect(x + 3, y + 3, tw - 6, th - 6);
          g.strokeStyle = 'rgba(18,19,22,0.9)'; g.lineWidth = 4; g.strokeRect(x + 2, y + 2, tw - 4, th - 4);
          g.strokeStyle = 'rgba(160,168,178,0.16)'; g.lineWidth = 1.5; g.strokeRect(x + 6, y + 6, tw - 14, th - 14);
          for (var s = 0; s < 14; s++) {
            g.fillStyle = 'rgba(0,0,0,' + (0.05 + r() * 0.10) + ')';
            g.fillRect(x + 6 + r() * (tw - 16), y + 6 + r() * (th - 16), 2 + r() * 4, 2 + r() * 3);
          }
        }
      }
    }, 512, 512, 3, 3);
  }
  function stoneWallTex(THREE) {
    return makeCanvasTex(THREE, function (g, w, h) {
      var r = rngOf(191);
      g.fillStyle = '#2d3036'; g.fillRect(0, 0, w, h);
      var rows = 4, cols = 3, rh = h / rows, cw = w / cols;
      for (var j = 0; j < rows; j++) {
        for (var i = -1; i < cols + 1; i++) {
          var ox = (j % 2) * cw * 0.5;
          var x = i * cw + ox, y = j * rh;
          var v = 0.80 + r() * 0.32;
          g.fillStyle = 'rgb(' + Math.round(74 * v) + ',' + Math.round(78 * v) + ',' + Math.round(84 * v) + ')';
          g.fillRect(x + 3, y + 3, cw - 6, rh - 6);
          g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x + 3, y + 3, cw - 6, 5);
          g.fillStyle = 'rgba(0,0,0,0.32)'; g.fillRect(x + 3, y + rh - 9, cw - 6, 5);
          g.strokeStyle = 'rgba(12,13,16,0.92)'; g.lineWidth = 4; g.strokeRect(x + 2, y + 2, cw - 4, rh - 4);
          for (var s = 0; s < 12; s++) {
            g.fillStyle = 'rgba(0,0,0,' + (0.04 + r() * 0.10) + ')';
            g.fillRect(x + 5 + r() * (cw - 14), y + 5 + r() * (rh - 14), 3 + r() * 6, 2 + r() * 4);
          }
        }
      }
    }, 512, 512, 2, 1.2);
  }
  function blobTex(THREE) {
    if (S._blobTex) return S._blobTex;
    var c = document.createElement('canvas'); c.width = c.height = 128;
    var g = c.getContext('2d'); var gr = g.createRadialGradient(64, 64, 4, 64, 64, 64);
    gr.addColorStop(0, 'rgba(0,0,0,0.82)'); gr.addColorStop(0.55, 'rgba(0,0,0,0.42)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    var tx = new THREE.CanvasTexture(c); S._blobTex = tx; return tx;
  }
  function glowTex(THREE) {
    if (S._glowTex) return S._glowTex;
    var c = document.createElement('canvas'); c.width = c.height = 128;
    var g = c.getContext('2d'); var gr = g.createRadialGradient(64, 64, 2, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,220,170,0.55)'); gr.addColorStop(1, 'rgba(255,180,90,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    var tx = new THREE.CanvasTexture(c); S._glowTex = tx; return tx;
  }

  /* ── 룸 셸 (바닥 · 벽 · 커튼월 · 기둥 · 벽난로 · 창) ─────────────────── */
  function rebuildShell() {
    var THREE = S.THREE; if (!THREE || !S.root) return;
    if (S.shell) { try { S.root.remove(S.shell); } catch (e) {} S.shell = null; }
    var k = S.scale, W = ROOM_W0 * k, D = ROOM_D0 * k, HW = W / 2, HD = D / 2, WH = 2.55;
    var sh = new THREE.Group(); sh.name = 'hideout_shell';
    var wood = woodFloorTex(THREE), stoneF = stoneFloorTex(THREE), stoneW = stoneWallTex(THREE);
    wood.repeat.set(Math.max(1, Math.round(W * 0.42)), Math.max(1, Math.round(D * 0.42)));
    stoneF.repeat.set(Math.max(1, Math.round(W * 0.42)), Math.max(1, Math.round(D * 0.42)));
    stoneW.repeat.set(Math.max(1, Math.round(W * 0.26)), 1.1);

    /* 바닥: 왼쪽(휴식·전술) 원목 / 오른쪽(체력단련장) 석재 */
    var floorMatL = new THREE.MeshStandardMaterial({ map: wood, roughness: 0.86, metalness: 0.02 });
    var floorMatR = new THREE.MeshStandardMaterial({ map: stoneF, roughness: 0.92, metalness: 0.02 });
    var fl = new THREE.Mesh(new THREE.PlaneGeometry(HW, D), floorMatL);
    fl.rotation.x = -Math.PI / 2; fl.position.set(-HW / 2, 0, 0); fl.receiveShadow = true; sh.add(fl);
    var fr = new THREE.Mesh(new THREE.PlaneGeometry(HW, D), floorMatR);
    fr.rotation.x = -Math.PI / 2; fr.position.set(HW / 2, 0, 0); fr.receiveShadow = true; sh.add(fr);
    /* 1등급: 체력단련장(오른쪽 반) 잠김 — 어둡게 덮고 [2등급(매직)부터 해금] 안내 배지 */
    if (S.tier < 2) {
      var lockMat = new THREE.MeshBasicMaterial({ color: 0x04060a, transparent: true, opacity: 0.52, depthWrite: false });
      var lockP = new THREE.Mesh(new THREE.PlaneGeometry(HW - 0.06, D - 0.06), lockMat);
      lockP.rotation.x = -Math.PI / 2; lockP.position.set(HW / 2, 0.03, 0); sh.add(lockP);
    }

    /* 좌우 경계 띠 (나무 → 석재 전환) */
    var divMat = new THREE.MeshStandardMaterial({ color: 0x3a3d42, roughness: 0.9 });
    var div = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.05, D), divMat); div.position.set(0, 0.025, 0); div.receiveShadow = true; sh.add(div);

    /* 외곽 석조 커브 (앞쪽 두 변: 남쪽 z=+HD, 동쪽 x=+HW) */
    var curbMat = new THREE.MeshStandardMaterial({ color: 0x565a61, roughness: 0.9 });
    var curbS = new THREE.Mesh(new THREE.BoxGeometry(W + 0.36, 0.16, 0.22), curbMat); curbS.position.set(0, 0.08, HD + 0.11); curbS.castShadow = true; curbS.receiveShadow = true; sh.add(curbS);
    var curbE = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.16, D + 0.36), curbMat); curbE.position.set(HW + 0.11, 0.08, 0); curbE.castShadow = true; curbE.receiveShadow = true; sh.add(curbE);

    /* 뒷벽 2면 (서쪽 x=-HW, 북쪽 z=-HD) — 석조 벽 + 상단 캡 + 원목 걸레받이 */
    var wallMat = new THREE.MeshStandardMaterial({ map: stoneW, roughness: 0.94, metalness: 0.0 });
    var capMat = new THREE.MeshStandardMaterial({ color: 0x676c74, roughness: 0.86 });
    var baseMat = new THREE.MeshStandardMaterial({ color: 0x4b3524, roughness: 0.8 });
    var tW = 0.26;
    var wWall = new THREE.Mesh(new THREE.BoxGeometry(tW, WH, D + tW * 2), wallMat);
    wWall.position.set(-HW - tW / 2, WH / 2, 0); wWall.castShadow = true; wWall.receiveShadow = true; sh.add(wWall);
    var nWall = new THREE.Mesh(new THREE.BoxGeometry(W + tW * 2, WH, tW), wallMat);
    nWall.position.set(0, WH / 2, -HD - tW / 2); nWall.castShadow = true; nWall.receiveShadow = true; sh.add(nWall);
    var wCap = new THREE.Mesh(new THREE.BoxGeometry(tW + 0.14, 0.10, D + tW * 2 + 0.12), capMat); wCap.position.set(-HW - tW / 2, WH + 0.05, 0); wCap.castShadow = true; sh.add(wCap);
    var nCap = new THREE.Mesh(new THREE.BoxGeometry(W + tW * 2 + 0.12, 0.10, tW + 0.14), capMat); nCap.position.set(0, WH + 0.05, -HD - tW / 2); nCap.castShadow = true; sh.add(nCap);
    var wBase = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.20, D), baseMat); wBase.position.set(-HW + 0.05, 0.10, 0); sh.add(wBase);
    var nBase = new THREE.Mesh(new THREE.BoxGeometry(W, 0.20, 0.10), baseMat); nBase.position.set(0, 0.10, -HD + 0.05); sh.add(nBase);

    /* 모서리·중앙 기둥 (석조) */
    var pilMat = new THREE.MeshStandardMaterial({ color: 0x646972, roughness: 0.88 });
    function pillar(x, z, r, h) {
      var m = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.08, h, 10), pilMat);
      m.position.set(x, h / 2, z); m.castShadow = true; m.receiveShadow = true; sh.add(m);
      var cap = new THREE.Mesh(new THREE.BoxGeometry(r * 2.5, 0.16, r * 2.5), capMat); cap.position.set(x, h + 0.08, z); cap.castShadow = true; sh.add(cap);
      var cap2 = new THREE.Mesh(new THREE.BoxGeometry(r * 2.5, 0.16, r * 2.5), capMat); cap2.position.set(x, 0.08, z); sh.add(cap2);
    }
    pillar(-HW + 0.02, -HD + 0.02, 0.22, WH);
    pillar(HW - 0.02, -HD + 0.02, 0.22, WH);
    pillar(0, -HD + 0.02, 0.20, WH);

    /* 벽난로 (북벽 왼쪽 · 따뜻한 불빛) */
    var fp = new THREE.Group(); fp.position.set(-2.35 * k, 0, -HD + 0.02);
    var fpMat = new THREE.MeshStandardMaterial({ color: 0x6a6e75, roughness: 0.92 });
    var fpTop = new THREE.Mesh(new THREE.BoxGeometry(1.15, 1.45, 0.36), fpMat); fpTop.position.set(0, 0.725, 0); fpTop.castShadow = true; fpTop.receiveShadow = true; fp.add(fpTop);
    var firebox = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.62, 0.12), new THREE.MeshBasicMaterial({ color: 0x1a0d06 })); firebox.position.set(0, 0.40, 0.16); fp.add(firebox);
    var flame = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.50), new THREE.MeshBasicMaterial({ map: glowTex(THREE), color: 0xffa64a, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false }));
    flame.position.set(0, 0.40, 0.225); fp.add(flame);
    var embers = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.16), new THREE.MeshBasicMaterial({ color: 0xff6a1f, transparent: true, opacity: 0.85 })); embers.position.set(0, 0.11, 0.215); fp.add(embers);
    var mant = new THREE.Mesh(new THREE.BoxGeometry(1.32, 0.09, 0.46), baseMat); mant.position.set(0, 1.46, 0.03); mant.castShadow = true; fp.add(mant);
    var fHeat = new THREE.PointLight(0xff9a3c, 1.25, 6.2 * k, 2); fHeat.position.set(-2.35 * k, 0.55, -HD + 0.55); sh.add(fHeat);
    sh.add(fp);
    var fGlow = new THREE.PointLight(0xff7a2a, 0.55, 3.2 * k, 2); fGlow.position.set(-2.35 * k, 0.35, -HD + 0.34); sh.add(fGlow);

    /* 아치 창 (북벽 오른쪽 · 차가운 달빛) */
    var win = new THREE.Group(); win.position.set(2.1 * k, 1.55, -HD + (tW / 2 - 0.055));
    var winGlass = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.98), new THREE.MeshBasicMaterial({ color: 0x9fd0ff }));
    win.add(winGlass);
    var frameMat = new THREE.MeshStandardMaterial({ color: 0x2b2723, roughness: 0.8 });
    var mullV = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.98, 0.06), frameMat); win.add(mullV);
    var mullH = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.05, 0.06), frameMat); win.add(mullH);
    var wTop = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.08, 0.10), frameMat); wTop.position.set(0, 0.52, 0); win.add(wTop);
    var wBot = new THREE.Mesh(new THREE.BoxGeometry(0.84, 0.08, 0.10), frameMat); wBot.position.set(0, -0.52, 0); win.add(wBot);
    var wL = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.04, 0.10), frameMat); wL.position.set(-0.39, 0, 0); win.add(wL);
    var wR = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.04, 0.10), frameMat); wR.position.set(0.39, 0, 0); win.add(wR);
    sh.add(win);
    var wLight = new THREE.PointLight(0x9fd0ff, 0.65, 5.4 * k, 2); wLight.position.set(2.1 * k, 1.55, -HD + 0.8); sh.add(wLight);

    /* 벽 촛대 (가구 위 작은 촛불) */
    var cL = new THREE.PointLight(0xffc070, 0.45, 3.0 * k, 2); cL.position.set(-1.4 * k, 1.15, 2.0 * k); sh.add(cL);
    var cR = new THREE.PointLight(0xffc070, 0.35, 3.0 * k, 2); cR.position.set(1.45 * k, 1.15, 1.6 * k); sh.add(cR);

    S.shell = sh; S.root.add(sh);
    S.lights.fire = fHeat; S.lights.fireGlow = fGlow; S.lights.window = wLight; S.lights.candleL = cL; S.lights.candleR = cR;
  }

  /* ── 가구 배치 (평수 스케일 k 로 위치·방 확장) ───────────────────────── */
  function placeFurniture() {
    var k = S.scale;
    for (var i = 0; i < FURNITURE.length; i++) {
      var f = FURNITURE[i], mesh = S.furn[f.id];
      if (!mesh) continue;
      var show = (f.side !== 'gym') || S.tier >= 2;
      mesh.visible = show;
      mesh.position.set(f.x * k, 0, f.z * k);
      mesh.rotation.y = f.ry;
      mesh.scale.setScalar(Math.min(1.95, 0.92 * Math.pow(k, 0.6) + 0.08));   // 방이 커지면 가구도 함께 여유 있게
      if (mesh.userData && mesh.userData.blob) {
        mesh.userData.blob.position.set(f.x * k, 0.012, f.z * k);
        var bs = (f.foot[0] + f.foot[1]) * 0.58 * mesh.scale.x;
        mesh.userData.blob.scale.set(bs, bs, 1);
        mesh.userData.blob.visible = show;
      }
    }
  }

  /* ── 상주 동료 (비출격 대기 상위 3~4명 · idle 호흡) ──────────────────── */
  var RESIDENT_SPOTS = [
    { x: -2.72, z: -1.02, ry: 0.62, side: 'rest' },   // 침대 곁
    { x: -1.42, z: 0.72, ry: 2.72, side: 'rest' },    // 책상 앞
    { x: -0.42, z: 2.30, ry: 2.38, side: 'rest' },    // 라운지
    { x: 1.42, z: 0.42, ry: 0.18, side: 'gym' },      // 체력단련장 곁
    { x: 2.55, z: 1.86, ry: 2.62, side: 'gym' }
  ];
  function clearResidents() {
    for (var i = 0; i < S.residents.length; i++) {
      var r = S.residents[i];
      try { if (r.root && r.root.parent) r.root.parent.remove(r.root); } catch (e) {}
      try { if (r.blob && r.blob.parent) r.blob.parent.remove(r.blob); } catch (e) {}
    }
    S.residents = [];
  }
  function buildResidents() {
    clearResidents();
    var list = callHook('pickResidents', 4) || [];
    var k = S.scale, used = 0;
    for (var i = 0; i < list.length && used < RESIDENT_SPOTS.length; i++) {
      var rc = list[i]; if (!rc || !rc.key) continue;
      var rig = callHook('makeRig', rc.key); if (!rig || !rig.root) continue;
      var spot = null;
      for (var si = 0; si < RESIDENT_SPOTS.length; si++) {
        var sp = RESIDENT_SPOTS[si];
        if (sp.side === 'gym' && S.tier < 2) continue;
        if (!sp._taken) { spot = sp; break; }
      }
      if (!spot) break;
      spot._taken = true;
      var grp = new S.THREE.Group();
      grp.add(rig.root);
      var sc = Number(rc.scale) || 1.0;
      rig.root.scale.setScalar(sc);
      grp.position.set(spot.x * k, 0, spot.z * k);
      grp.rotation.y = spot.ry;
      S.root.add(grp);
      var blob = new S.THREE.Mesh(new S.THREE.PlaneGeometry(0.95, 0.95), new S.THREE.MeshBasicMaterial({ map: blobTex(S.THREE), transparent: true, opacity: 0.6, depthWrite: false }));
      blob.rotation.x = -Math.PI / 2; blob.position.set(spot.x * k, 0.014, spot.z * k); S.root.add(blob);
      S.residents.push({ root: grp, rig: rig, key: rc.key, name: rc.name, id: rc.id, blob: blob, spot: spot });
      used++;
    }
    for (var sj = 0; sj < RESIDENT_SPOTS.length; sj++) RESIDENT_SPOTS[sj]._taken = false;
    return used;
  }

  function disposeResidents() {
    for (var i = 0; i < S.residents.length; i++) {
      var r = S.residents[i];
      try { if (r.root && r.root.parent) r.root.parent.remove(r.root); if (r.blob && r.blob.parent) r.blob.parent.remove(r.blob); } catch (e) {}
    }
    S.residents = [];
  }

  /* ── 씬 초기화 & GLB 로드 ────────────────────────────────────────────── */
  function ensureScene(renderer, THREE) {
    if (S.scene) return S.scene;
    S.renderer = renderer; S.THREE = THREE || global.THREE;
    var T = S.THREE; if (!T) throw new Error('THREE 없음');
    S.scene = new T.Scene();
    S.scene.background = new T.Color(0x07080b);
    S.scene.fog = new T.Fog(0x07080b, 16, 34);
    S.cam = new T.OrthographicCamera(-6, 6, 4.4, -4.4, 0.1, 60);
    S.root = new T.Group(); S.scene.add(S.root);

    var hemi = new T.HemisphereLight(0xffe6c8, 0x2a2018, 0.62); S.scene.add(hemi);
    var sun = new T.DirectionalLight(0xffe4bc, 1.35);
    sun.position.set(5.5, 9.5, 7.0); sun.target.position.set(0, 0.6, 0);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    sun.shadow.camera.left = -6.0; sun.shadow.camera.right = 6.0; sun.shadow.camera.top = 6.0; sun.shadow.camera.bottom = -6.0;
    sun.shadow.camera.near = 1; sun.shadow.camera.far = 30; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.02;
    S.scene.add(sun); S.scene.add(sun.target);
    S.lights.sun = sun;
    var rim = new T.DirectionalLight(0x6f9fd8, 0.42); rim.position.set(-6, 4.5, -4); S.scene.add(rim);
    S.lights.hemi = hemi;

    /* 부유 먼지 (은은한 아지트 공기) */
    try {
      var N = 70, pos = new Float32Array(N * 3);
      var rnd = rngOf(555);
      for (var i = 0; i < N; i++) { pos[i * 3] = (rnd() - 0.5) * 8; pos[i * 3 + 1] = 0.15 + rnd() * 2.2; pos[i * 3 + 2] = (rnd() - 0.5) * 7; }
      var g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3));
      var pm = new T.PointsMaterial({ color: 0xffe2b0, size: 0.035, map: blobTex(T), transparent: true, opacity: 0.45, depthWrite: false, blending: T.AdditiveBlending });
      S.motes = new T.Points(g, pm); S.motes.renderOrder = 5; S.scene.add(S.motes);
    } catch (e) {}

    rebuildShell();
    fitCamera();
    return S.scene;
  }

  function fitCamera() {
    if (!S.cam) return;
    var aspect = (S.renderer && S.renderer.domElement && S.renderer.domElement.height) ? (S.renderer.domElement.width / S.renderer.domElement.height) : (global.innerWidth / Math.max(1, global.innerHeight));
    var k = S.scale;
    var needH = 4.35 * k, needW = 5.45 * k;
    var halfH = Math.max(needH, needW / Math.max(0.5, aspect));
    var halfW = halfH * aspect;
    S.cam.left = -halfW; S.cam.right = halfW; S.cam.top = halfH; S.cam.bottom = -halfH;
    S.cam.updateProjectionMatrix();
    var yaw = Math.PI / 4, pitch = 0.62, D = 16;
    var tx = 0, ty = 0.75, tz = -0.05;
    S.cam.position.set(tx + D * Math.cos(pitch) * Math.sin(yaw), ty + D * Math.sin(pitch), tz + D * Math.cos(pitch) * Math.cos(yaw));
    S.cam.lookAt(tx, ty, tz);
  }

  function loadGLB(THREE, url) {
    return new Promise(function (res, rej) {
      try {
        var loader = new THREE.GLTFLoader();
        loader.load(url, function (gltf) { res(gltf); }, undefined, function (e) { rej(e || new Error('load ' + url)); });
      } catch (e) { rej(e); }
    });
  }

  function prepareModel(gltf) {
    var grp = new S.THREE.Group();
    var inner = gltf.scene || (gltf.scenes && gltf.scenes[0]);
    if (!inner) return grp;
    inner.traverse(function (o) {
      if (!o.isMesh) return;
      o.castShadow = true; o.receiveShadow = true;
      try { if (o.geometry && o.geometry.attributes && o.geometry.attributes.tangent) o.geometry.deleteAttribute('tangent'); } catch (e) {}
      var mats = Array.isArray(o.material) ? o.material : [o.material];
      mats.forEach(function (m) {
        if (!m) return;
        if (m.map) { try { m.map.encoding = S.THREE.sRGBEncoding; m.map.anisotropy = 4; } catch (e) {} }
        if ('vertexTangents' in m) m.vertexTangents = false;
        m.envMapIntensity = 0.5; m.needsUpdate = true;
      });
    });
    grp.add(inner);
    return grp;
  }

  function loadAllModels() {
    if (S.loading) return S.loading;
    var T = S.THREE;
    S.modelErrors = [];
    S.loading = Promise.all(FURNITURE.map(function (f) {
      return loadGLB(T, f.file + '?v=' + ASSET_VER).then(function (gltf) {
        var grp = prepareModel(gltf);
        S.root.add(grp);
        var blob = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: blobTex(T), transparent: true, opacity: 0.62, depthWrite: false }));
        blob.rotation.x = -Math.PI / 2; blob.position.y = 0.012; S.root.add(blob);
        grp.userData.blob = blob;
        S.furn[f.id] = grp;
        S.modelList.push({ id: f.id, label: f.label, loaded: true, file: f.file });
      }).catch(function (err) {
        S.modelErrors.push(f.id + ':' + ((err && err.message) || err));
        S.modelList.push({ id: f.id, label: f.label, loaded: false, file: f.file });
      });
    })).then(function () {
      S.ready = true;
      placeFurniture();
      buildResidents();
      fitCamera();
      return S.ready;
    });
    return S.loading;
  }

  /* ── HUD (상단 슬림 바 + [등급/분양] 패널) ───────────────────────────── */
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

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
      '<span class="hr-chip res" id="agitChipResident"><i>상주</i><b>' + snap.residents + '명</b></span>' +
      '<span class="hr-chip buff" id="agitChipBuff"><i>버프</i><b>' + esc(snap.buffText) + '</b></span>' +
      '<span class="hr-chip train' + (snap.trainUnlocked ? ' on' : ' off') + '" id="agitChipTrain"><i>체력단련장</i><b>' + (snap.trainUnlocked ? '개방' : '2등급 해금') + '</b></span>';
    var gl = document.getElementById('agitGymLock');
    if (gl) {
      gl.hidden = snap.trainUnlocked;
      if (!snap.trainUnlocked) gl.innerHTML = '<b>체력단련장</b><span>2등급(매직) 아지트부터 해금</span><em>— 목인장 · 런닝머신 · 벤치프레스</em>';
    }
    var fEl = document.getElementById('agitRoomFoot');
    if (fEl) fEl.innerHTML = '<span>아지트 ' + d.tier + '등급 · ' + d.pyeong + '평</span><span>상주 EXP <b>원정 EXP × ' + snap.residentRateText + '</b> (캡 Lv.' + snap.capLv + ')</span><span>누적 상주 EXP <b>' + (snap.stayExpGranted || 0).toLocaleString('en-US') + '</b></span>';
    renderPanel();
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

  /* ── 등급 적용 (스케일 · 가구 · 상주 재배치) ─────────────────────────── */
  function applyTier(t) {
    S.tier = Math.max(1, Math.min(5, Math.floor(Number(t) || 1)));
    S.scale = roomScale(S.tier);
    if (S.scene) {
      rebuildShell();
      placeFurniture();
      buildResidents();
      fitCamera();
    }
  }

  /* ── 열기 / 닫기 / 프레임 ────────────────────────────────────────────── */
  function open(renderer, THREE) {
    var save = callHook('save'); if (!save) return false;
    var T = THREE || global.THREE;
    try {
      ensureScene(renderer, T);
    } catch (e) { S.fail = String((e && e.message) || e); return false; }
    S.open = true; S.t0 = 0;
    var ov = document.getElementById('agitRoom'); if (ov) ov.hidden = false;
    document.body.classList.add('agit-room-on');
    var ar = ensureRoom(save);
    applyTier(ar.tier);
    renderHud();
    togglePanel(false);
    if (!S.ready) loadAllModels();
    return true;
  }
  function close() {
    S.open = false;
    var ov = document.getElementById('agitRoom'); if (ov) ov.hidden = true;
    var pn = document.getElementById('agitRoomPanel'); if (pn) pn.hidden = true;
    document.body.classList.remove('agit-room-on');
    try { if (S.renderer) S.renderer.render(S.scene, S.cam); } catch (e) {}
    return true;
  }
  function isOpen() { return !!S.open; }

  function frame(rawDt, t) {
    if (!S.open || !S.scene) return false;
    if (rawDt > 0) S.t0 += rawDt; else S.t0 = t || 0;
    var tt = S.t0;
    /* 촛불·벽난로 미세 흔들림 */
    try {
      if (S.lights.fire) S.lights.fire.intensity = 1.18 + Math.sin(tt * 7.3) * 0.07 + Math.sin(tt * 13.1 + 1.2) * 0.045;
      if (S.lights.fireGlow) S.lights.fireGlow.intensity = 0.5 + Math.sin(tt * 9.1 + 0.4) * 0.06;
    } catch (e) {}
    /* 상주 동료 idle 호흡 */
    for (var i = 0; i < S.residents.length; i++) {
      var r = S.residents[i];
      if (r && r.rig) { try { callHook('poseIdle', r.rig, tt + i * 1.7, r.key); } catch (e) {} }
      if (r && r.root) r.root.position.y = Math.sin(tt * 0.9 + i * 1.3) * 0.004;
    }
    if (S.motes && S.motes.material) S.motes.material.opacity = 0.36 + Math.sin(tt * 0.7) * 0.08;
    try { S.renderer.render(S.scene, S.cam); } catch (e) { S.fail = String((e && e.message) || e); }
    return true;
  }

  function info() {
    var save = callHook('save');
    var snap = save ? snapshot(save, Date.now()) : null;
    return {
      version: VERSION, open: S.open, ready: S.ready, tier: S.tier, scale: +S.scale.toFixed(3),
      models: S.modelList.slice(), modelErrors: S.modelErrors.slice(), fail: S.fail,
      residents: S.residents.map(function (r) { return { key: r.key, name: r.name }; }),
      snapshot: snap,
      domOpen: (function () { var el = document.getElementById('agitRoom'); return el ? !el.hidden : false; })(),
      hudText: (function () { var el = document.getElementById('agitRoomHud'); return el ? el.innerText.replace(/\s+/g, ' ').trim() : ''; })(),
      canvas: (function () { var c = document.getElementById('stage'); return c ? { w: c.width, h: c.height } : null; })()
    };
  }

  global.JIU3D_HIDEOUT = {
    VERSION: VERSION, ASSET_VER: ASSET_VER, TIERS: TIERS, FURNITURE: FURNITURE,
    configure: configure,
    ensureRoom: ensureRoom, tierOf: tierOf, tierDef: tierDef, roomScale: roomScale,
    buffOf: buffOf, buffSummaryText: buffSummaryText,
    residentsOf: residentsOf, residentRateOf: residentRateOf, capLevelOf: capLevelOf, applyResidentExp: applyResidentExp,
    upgrade: upgrade, setTier: setTier, snapshot: snapshot,
    open: open, close: close, isOpen: isOpen, frame: frame, info: info,
    renderHud: renderHud, togglePanel: togglePanel, onPanelClick: onPanelClick, applyTier: applyTier, fitCamera: fitCamera
  };
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this));
