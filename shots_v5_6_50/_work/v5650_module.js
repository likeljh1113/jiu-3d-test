/* ═════════════ v5.6.50 — CC0 Quaternius UAL 26본 모캡 리타겟 · 빙룡/화룡 드래곤 본 모션 · 어미거미/여왕개미 리깅 크리처 · 초반 P0 가드 · 3단계 도로 우선 A* ═════════════ */
/* 2027-01-02 #89165 · #89220 (UAL 26본 모캡) · #89125 (빙룡/화룡) · #89095 (어미거미/여왕개미 리깅) · #89299/#89304 (초반 P0) · #89325 (상점 주변) · #89335/#89346/#89363 (도로 우선 3단계) — Tripo 0 · images 0 · 0 크레딧 */
// 이 블록의 주석은 전부 // 만 사용한다 (중첩 블록 주석 금지 규칙 준수).
const V5650_VER = 'v5.6.50';
const V5650_UAL_URL = 'assets/anim/anim_pack_ual.glb?v=5650';
const V5650_UAL_WHITELIST = ['karina', 'sea', 'goblin', 'kobalt', 'skeleton', 'skeleton_soldier', 'morgas_boss', 'venom_ghoul', 'tomb_warden', 'briar_golem', 'morgas', 'imp_blacksmith', 'lizardman_spearman', 'minotaur', 'abyssal_ogre_king', 'snowfield_kobold', 'frost_crystal_golem', 'snowfield_troll', 'white_yeti'];   // 캘리브 스윙 >100° 위험군 중 실런타임 보드 검수 통과 종 (실패 시 자동 폴백)
const V5650_UAL_SWING_MAX_DEG = 100;             // 초과 종은 절차적 포즈 폴백 (rowen 165° · lulu_v5 151°)
const V5650_UAL_FALLBACK_ACTS = { knockback: 1, stun: 1, recall: 1, spawn_roar: 1, boss_telegraph: 1, drink_potion: 1 };
const V5650_CREATURE_KEYS = ['winter_boss_dragon', 'fire_dragon', 'abyssal_broodmother_boss', 'amber_queen_ant_boss'];
const V5650_UAL_EXTRA_BONES = ['LeftToeBase', 'RightToeBase', 'LeftHandThumb1', 'RightHandThumb1', 'LeftHandIndex1', 'RightHandIndex1'];

const V5650 = {
  ualLoaded: false, ualClipsN: 0, ualError: null, ualAt: 0,
  baked: {}, excluded: {}, bakeMs: {},
  driveCount: 0, fallbackCount: 0, creaturePoseCount: 0,
  lastDrive: null, lastCreature: null,
  brokeGuard: null, starter: null,
  roadPaths: 0, roadLast: null,
};

/* ── 0) UAL CC0 팩 로드 (부팅 1회 · 실패해도 게임은 절차 유지) ── */
(function () {
  try {
    if (typeof JiuUal !== 'undefined' && JiuUal && typeof JiuUal.load === 'function') {
      JiuUal.load(V5650_UAL_URL, function (res) {
        try {
          V5650.ualLoaded = !!(res && res.ok); V5650.ualClipsN = (res && res.clips) || 0; V5650.ualError = (res && res.error) || null; V5650.ualAt = Date.now();
        } catch (e) {}
      });
    } else { V5650.ualError = 'JiuUal module missing'; }
  } catch (e) { V5650.ualError = String((e && e.message) || e); }
})();

/* ── 1) 리그 셋업 훅 — setupRig() 끝에서 호출 ── */
function v5650OnRigSetup(key, info, root) {
  try {
    if (!info) return;
    info._rigKey = key;
    const T = (typeof RIG_TEMPLATES !== 'undefined') ? RIG_TEMPLATES[key] : null;
    if (V5650_CREATURE_KEYS.indexOf(key) >= 0) { info._v5650Kind = key; if (T) { T.ualClips = null; T.ualExcluded = true; T.ualExcludeReason = 'creature'; } return; }
    /* UAL 휴머노이드 후보 — 템플릿 root 는 실유닛(카리나)이 공유·포즈되므로 rest 스냅샷 클론을 따로 보관 */
    if (info.bones && info.bones.Hips && info.bones.Spine && info.bones.Head && info.bones.LeftHand && info.bones.RightHand && info.bones.LeftFoot && info.bones.RightFoot && info.root && typeof cloneSkinnedScene === 'function') {
      try {
        const rr = cloneSkinnedScene(info.root); rr.updateMatrixWorld(true);
        if (T) T.ualRestRoot = rr;
        const extra = {};
        rr.traverse(function (o) {
          if (!o.isBone) return;
          const nm = String(o.name || '').replace(/^mixamorig[:_]?/i, '');
          if (V5650_UAL_EXTRA_BONES.indexOf(nm) >= 0) extra[nm] = [o.quaternion.x, o.quaternion.y, o.quaternion.z, o.quaternion.w];
        });
        if (T) T.ualExtraRest = extra;
      } catch (e) {}
    }
  } catch (e) {}
}

/* ── 2) UAL 템플릿 캘리브레이션 + 베이크 (템플릿당 1회 · 캐시) ── */
function v5650UalEnsure(key) {
  try {
    const T = (typeof RIG_TEMPLATES !== 'undefined') ? RIG_TEMPLATES[key] : null;
    if (!T || !T.info) return null;
    if (T.ualClips) return T.ualClips;
    if (T.ualExcluded || T.ualTried) return null;
    if (!V5650.ualLoaded || typeof JiuUal === 'undefined' || !JiuUal.state || !JiuUal.state().ready) return null;
    if (!T.ualRestRoot) return null;
    T.ualTried = true;
    const t0 = performance.now();
    const pseudo = { root: T.ualRestRoot, restPos: T.info.restPos };
    const calib = JiuUal.calibrate(pseudo);
    if (!calib) { T.ualExcluded = true; T.ualExcludeReason = 'calibrate_null'; V5650.excluded[key] = 0; return null; }
    let swing = 0, swingBone = null;
    for (const bn in calib.G) {
      const q = calib.G[bn]; if (!q) continue;
      const deg = 2 * Math.acos(Math.min(1, Math.abs(q.w))) * 180 / Math.PI;
      if (deg > swing) { swing = deg; swingBone = bn; }
    }
    T.ualCalib = calib; T.ualSwingDeg = +swing.toFixed(2); T.ualSwingBone = swingBone;
    if (swing > V5650_UAL_SWING_MAX_DEG && V5650_UAL_WHITELIST.indexOf(key) < 0) {
      T.ualExcluded = true; T.ualExcludeReason = 'arm_swing_' + swing.toFixed(1); V5650.excluded[key] = T.ualSwingDeg; return null;
    }
    const clips = JiuUal.bake(pseudo, calib);
    if (!clips) { T.ualExcluded = true; T.ualExcludeReason = 'bake_null'; V5650.excluded[key] = T.ualSwingDeg; return null; }
    T.ualClips = clips; T.ualBakeMs = +(performance.now() - t0).toFixed(2);
    V5650.baked[key] = Object.keys(clips).length; V5650.bakeMs[key] = T.ualBakeMs;
    return clips;
  } catch (e) { return null; }
}

function v5650UalEligible(info) {
  try {
    if (!info || !info.__ualUnit || info._v5650Proc) return null;
    const key = info._rigKey; if (!key || V5650_CREATURE_KEYS.indexOf(key) >= 0) return null;
    if (!info.bones || !info.bones.Hips || !info.bones.Spine || !info.bones.Head || !info.bones.LeftHand || !info.bones.RightHand || !info.bones.LeftFoot || !info.bones.RightFoot) return null;
    if (info._v5650NoUal) return null;
    const clips = v5650UalEnsure(key);
    if (!clips) { info._v5650NoUal = true; return null; }
    return clips;
  } catch (e) { return null; }
}

function v5650UalStop(info) {
  try {
    if (!info || (!info._ualActive && info._ualSlot == null)) return;
    if (typeof JiuUal !== 'undefined' && JiuUal.stop) JiuUal.stop(info);
    const key = info._rigKey, T = (typeof RIG_TEMPLATES !== 'undefined') ? RIG_TEMPLATES[key] : null;
    if (T && T.ualExtraRest && !info._ualExtraB) {
      info._ualExtraB = [];
      info.root.traverse(function (o) {
        if (!o.isBone) return;
        const nm = String(o.name || '').replace(/^mixamorig[:_]?/i, '');
        const r = T.ualExtraRest[nm]; if (r) info._ualExtraB.push({ b: o, r: r });
      });
    }
    if (info._ualExtraB) for (let i = 0; i < info._ualExtraB.length; i++) { const e = info._ualExtraB[i]; e.b.quaternion.set(e.r[0], e.r[1], e.r[2], e.r[3]); }
    info._ualActive = false; info._ualSlot = null; info._ualProg = null; info._ualActName = null;
  } catch (e) {}
}

/* ── 3) UAL 모캡 드라이브 — poseKarina 맨 위에서 호출. true = 믹서가 본을 소유(절차 덮어쓰기 0) ── */
function v5650UalDrive(info, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam, act) {
  try {
    if (!info || !info.__ualUnit || info._v5650Proc) return false;
    const key = info._rigKey; if (!key || V5650_CREATURE_KEYS.indexOf(key) >= 0) return false;
    const clips = v5650UalEligible(info);
    if (!clips) { if (info._v5650NoUal && info._ualActive) { v5650UalStop(info); return false; } return false; }
    const actName = (act && act.name) ? act.name : null;
    const actP = act ? (act.p == null ? 0 : act.p) : 0;

    /* 검수용 프리즈 (감상 closeup 전용) — info._v5650Force */
    const fz = info._v5650Force;
    if (fz && clips[fz.slot]) {
      if (info._ualSlot !== ('F:' + fz.slot + ':' + fz.time)) {
        const a0 = JiuUal.play(info, clips, fz.slot, { loop: false, fade: 0, time: Math.max(0, Math.min(clips[fz.slot].duration - 0.001, fz.time || 0)) });
        if (!a0) return false;
        info._ualSlot = 'F:' + fz.slot + ':' + fz.time;
        a0.setEffectiveTimeScale(0); info._ualProg = null; info._ualActName = 'frozen';
      }
      info._ualActive = true;
      const lpF = info._lp || (info._lp = {}); lpF.ual = fz.slot; lpF.ualP = +((fz.time || 0)).toFixed(3); lpF.act = 'frozen';
      return true;
    }

    /* UAL 미지원 슬롯(절차 폴백) */
    if (actName && V5650_UAL_FALLBACK_ACTS[actName]) {
      if (info._ualActive) v5650UalStop(info);
      V5650.fallbackCount++;
      return false;
    }

    const style = (typeof motionClassOf === 'function') ? motionClassOf(kind) : 'melee';
    let slot = null, loop = true, ts = 1, prog = 0, progBound = false;
    if (actName === 'hit') { slot = 'hit'; loop = false; progBound = true; prog = actP; }
    else if (actName === 'death') { slot = 'death'; loop = false; progBound = true; prog = actP; }
    else if (actName === 'revive') { slot = 'revive'; loop = false; progBound = true; prog = actP; }
    else if (actName === 'dodge') { slot = 'dodge'; loop = false; progBound = true; prog = actP; }
    else if (actName === 'victory') { slot = 'victory'; loop = true; prog = actP; }
    else if (actName === 'groggy') { slot = 'groggy'; loop = true; prog = actP; }
    else if (actName === 'cast') {
      const job = act.job || ((typeof v5649JobOf === 'function') ? v5649JobOf({ kind: kind }) : null);
      if (job === 'archer') slot = 'cast_archer';
      else if (job === 'mage') slot = 'cast_enter';
      else if (job === 'assassin') slot = 'attack_2';
      else slot = 'attack_1';
      loop = false; progBound = true; prog = actP;
    }
    if (!slot) {
      if (pp != null && pp >= 0) {
        if (style === 'archer') slot = 'cast_archer';
        else if (style === 'mage') slot = 'cast_mage';
        else { const cb = combo | 0; slot = cb === 2 ? 'attack_3' : (cb === 1 ? 'attack_2' : 'attack_1'); }
        loop = false; progBound = true; prog = pp;
      } else if (moving) {
        const rk = run == null ? 0 : clamp(run, 0, 1);
        slot = rk > 0.55 ? 'run' : 'walk'; loop = true;
        ts = slot === 'run' ? (0.85 + 0.45 * rk) : (0.85 + 0.55 * rk);
      } else if (w > 0.01 || k > 0.01) {
        const cb = combo | 0;
        if (style === 'archer') slot = 'cast_archer'; else if (style === 'mage') slot = 'cast_mage';
        else slot = cb === 2 ? 'attack_3' : (cb === 1 ? 'attack_2' : 'attack_1');
        loop = false; progBound = true; prog = 0;
      } else { slot = 'idle'; loop = true; }
    }
    if (!clips[slot]) { slot = 'idle'; loop = true; progBound = false; }
    const clip = clips[slot];
    const prevSlot = info._ualSlot, prevProg = info._ualProg;
    const restart = (slot !== prevSlot) || (progBound && prevProg != null && prog < prevProg - 0.04) || (!progBound && !loop && prevSlot === slot && prevProg != null && prog < prevProg - 0.04);
    if (restart) {
      const opt = { loop: loop, fade: prevSlot ? 0.10 : 0.14, timeScale: ts, time: progBound ? Math.max(0, Math.min(clip.duration - 0.001, prog * clip.duration)) : 0 };
      const actn = (typeof JiuUal.play === 'function') ? JiuUal.play(info, clips, slot, opt) : null;
      if (!actn) return false;
      info._ualSlot = slot;
    } else if (info._ualAction) {
      if (info._ualAction.timeScale !== ts) info._ualAction.setEffectiveTimeScale(ts);
    }
    if (progBound && info._ualAction) {
      const tt = Math.max(0, Math.min(clip.duration - 0.001, prog * clip.duration));
      info._ualAction.time = tt;
    }
    info._ualProg = progBound ? prog : null; info._ualActName = actName; info._ualActive = true;
    info._ualProgBound = progBound; info._ualLoop = loop;
    const lp = info._lp || (info._lp = {});
    lp.ual = slot; lp.ualP = +prog.toFixed(3); lp.ualLoop = loop ? 1 : 0; lp.ualKey = key; lp.act = actName;
    V5650.driveCount++; V5650.lastDrive = { at: Date.now(), key: key, slot: slot, prog: +prog.toFixed(3), loop: loop, act: actName };
    return true;
  } catch (e) { return false; }
}

/* ── 4) 크리처(빙룡·화룡·어미거미·여왕개미) 전용 본 모션 ── */
const V5650_DG = {
  winter_boss_dragon: {
    root: 'tripoRoot', body: ['tripoSpine0'],
    neck: ['tripoSpine1', 'bone3', 'bone4', 'bone5', 'bone6', 'bone7'],
    head: ['tripoHead0', 'tripoHead1', 'tripoHead2', 'tripoHead3', 'tripoHead4', 'tripoHead5', 'tripoHead6'],
    jawFrom: 3,
    tail: ['bone88', 'tripoTail0', 'tripoTail1', 'tripoTail2', 'tripoTail3', 'tripoTail4', 'tripoTail5', 'tripoTail6', 'tripoTail7', 'tripoTail8', 'tripoTail9'],
    wingL: { root: 'bone53', fore: 'bone54', wrist: 'bone55', fingers: [['bone56', 'bone57', 'bone58'], ['bone59', 'bone60', 'bone61'], ['bone62', 'bone63', 'bone64'], ['bone65', 'bone66', 'bone67']] },
    wingR: { root: 'bone39', fore: 'bone40', wrist: 'bone41', fingers: [['bone42', 'bone43'], ['bone44', 'bone45', 'bone46'], ['bone47', 'bone48', 'bone49'], ['bone50', 'bone51', 'bone52']] },
    legs: { frontL: ['bone27', 'bone28', 'bone29', 'bone30'], frontR: ['bone15', 'bone16', 'bone17', 'bone18'], hindL: ['bone78', 'bone79', 'bone80', 'bone81'], hindR: ['bone68', 'bone69', 'bone70', 'bone71'] },
  },
  fire_dragon: {
    root: 'tripoRoot', body: ['tripoSpine0'],
    neck: ['tripoSpine1', 'tripoSpine2'],
    head: ['tripoHead0', 'tripoHead1', 'tripoHead2', 'tripoHead3', 'tripoHead4'],
    jawFrom: 3,
    tail: ['bone47', 'bone48', 'bone49', 'bone50'],
    wingL: { root: 'bone28', fore: 'bone29', wrist: null, fingers: [['bone30', 'bone31', 'bone32'], ['bone33', 'bone34', 'bone35'], ['bone36', 'bone37', 'bone38']] },
    wingR: { root: 'bone17', fore: 'bone18', wrist: null, fingers: [['bone19', 'bone20', 'bone21'], ['bone22', 'bone23', 'bone24'], ['bone25', 'bone26', 'bone27']] },
    legs: { frontL: ['bone13', 'bone14', 'bone15', 'bone16'], frontR: ['tripoSpine3', 'tripoSpine4', 'bone11', 'bone12'], hindL: ['bone43', 'bone44', 'bone45', 'bone46'], hindR: ['bone39', 'bone40', 'bone41', 'bone42'] },
  },
};
const V5650_SP = {
  abyssal_broodmother_boss: {
    crawler: 'spider', type: 'spider', per: 4, frontPairs: 2, pairLag: 0.85, body: 'bone1', head: ['tripoSpine0'], jaw: ['bone31', 'bone32', 'bone35', 'bone36', 'bone37', 'bone38', 'bone39', 'bone40', 'bone41'],
    limbsL: [['tripo0LeftLimb0', 'tripo0LeftLimb1'], ['tripo1LeftLimb0', 'tripo1LeftLimb1', 'tripo1LeftLimb2', 'tripo1LeftLimb3'], ['tripo2LeftLimb0', 'tripo2LeftLimb1', 'tripo2LeftLimb2', 'tripo2LeftLimb3'], ['tripo3LeftLimb0', 'tripo3LeftLimb1', 'tripo3LeftLimb2', 'tripo3LeftLimb3']],
    limbsR: [['tripo0RightLimb0', 'tripo0RightLimb1', 'tripo0RightLimb2'], ['tripo1RightLimb0', 'tripo1RightLimb1', 'tripo1RightLimb2', 'tripo1RightLimb3'], ['tripo2RightLimb0', 'tripo2RightLimb1', 'tripo2RightLimb2', 'tripo2RightLimb3'], ['tripo3RightLimb0', 'tripo3RightLimb1', 'tripo3RightLimb2', 'tripo3RightLimb3']],
  },
  amber_queen_ant_boss: {
    crawler: 'ant', type: 'ant', per: 3, frontPairs: 1, pairLag: 1.05, body: 'tripoSpine1', bodyBase: 'tripoSpine0', abdomen: ['tripoSpine3', 'tripoSpine4'], head: ['tripoHead0', 'tripoHead1', 'tripoHead2', 'tripoHead3'], jaw: ['bone16', 'bone20', 'bone24', 'bone26', 'bone28', 'bone30'],
    limbsL: [['tripo0LeftLimb0', 'tripo0LeftLimb1', 'tripo0LeftLimb2'], ['tripo1LeftLimb0', 'tripo1LeftLimb1', 'tripo1LeftLimb2'], ['tripo2LeftLimb0', 'tripo2LeftLimb1', 'tripo2LeftLimb2', 'tripo2LeftLimb3']],
    limbsR: [['tripo0RightLimb0', 'tripo0RightLimb1', 'tripo0RightLimb2', 'tripo0RightLimb3'], ['tripo1RightLimb0', 'tripo1RightLimb1'], ['tripo2RightLimb0', 'tripo2RightLimb1', 'tripo2RightLimb2', 'tripo2RightLimb3']],
  },
};
const _v5650q1 = new THREE.Quaternion(), _v5650q2 = new THREE.Quaternion(), _v5650q3 = new THREE.Quaternion();

function v5650S01(x) { x = x < 0 ? 0 : (x > 1 ? 1 : x); return x * x * (3 - 2 * x); }
function v5650Bell(p, a, b, c, e) { return v5650S01((p - a) / Math.max(1e-6, b - a)) * (1 - v5650S01((p - c) / Math.max(1e-6, e - c))); }

function v5650CreatureInit(info, key) {
  try {
    if (info._v5650Cmap) return info._v5650Cmap;
    const root = info.root; if (!root) return null;
    const map = { key: key, bones: {}, ax: {}, restQ: {}, restP: {}, pModel: {}, cfg: null };
    const norm = function (n) { return String(n || '').replace(/[^A-Za-z0-9]/g, ''); };
    (function walk(o, qPar, pPar) {
      const q = qPar.clone().multiply(o.quaternion);
      const p = o.position.clone().applyQuaternion(qPar).add(pPar);
      if (o.isBone) {
        const nm = norm(o.name);
        map.bones[nm] = o; map.pModel[nm] = p; map.restQ[nm] = o.quaternion.clone(); map.restP[nm] = o.position.clone();
        const qi = qPar.clone().invert();
        map.ax[nm] = { x: new THREE.Vector3(1, 0, 0).applyQuaternion(qi), y: new THREE.Vector3(0, 1, 0).applyQuaternion(qi), z: new THREE.Vector3(0, 0, 1).applyQuaternion(qi), up: new THREE.Vector3(0, 1, 0).applyQuaternion(qi) };
      }
      for (let i = 0; i < o.children.length; i++) walk(o.children[i], q, p);
    })(root, new THREE.Quaternion(), new THREE.Vector3());
    map.cfg = (V5650_DG[key] || V5650_SP[key] || null);
    map.isDragon = !!V5650_DG[key];
    info._v5650Cmap = map;
    return map;
  } catch (e) { return null; }
}

function v5650CSet(map, nm, rx, ry, rz) {
  const b = map.bones[nm]; if (!b) return;
  const A = map.ax[nm]; if (!A) return;
  _v5650q1.setFromAxisAngle(A.x, rx || 0); _v5650q2.setFromAxisAngle(A.y, ry || 0); _v5650q3.setFromAxisAngle(A.z, rz || 0);
  b.quaternion.copy(_v5650q1).multiply(_v5650q2).multiply(_v5650q3).multiply(map.restQ[nm]);
}
function v5650CLift(map, nm, up) {
  const b = map.bones[nm]; if (!b) return;
  const A = map.ax[nm]; if (!A) return;
  b.position.copy(map.restP[nm]).addScaledVector(A.up, up || 0);
}

function v5650CreaturePose(info, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam, act) {
  try {
    const key = info._v5650Kind || info._rigKey;
    if (V5650_CREATURE_KEYS.indexOf(key) < 0) return;
    const map = v5650CreatureInit(info, key); if (!map || !map.cfg) return;
    const S = { t: t || 0, moving: !!moving, ph: ph || 0, ws: ws || 0, w: w || 0, k: k || 0, pp: (pp == null ? -1 : pp), flinch: flinch || 0, run: run || 0,
      actName: (act && act.name) || null, actP: act ? (act.p == null ? 0 : act.p) : 0 };
    if (map.isDragon) v5650DragonPose(map, map.cfg, S); else v5650CrawlerPose(map, map.cfg, S);
    V5650.creaturePoseCount++; V5650.lastCreature = { at: Date.now(), key: key, act: S.actName, pp: S.pp, moving: S.moving };
    const lp = info._lp || (info._lp = {}); lp.creature = key; lp.act = S.actName; lp.actP = +S.actP.toFixed(3);
  } catch (e) {}
}

function v5650DragonPose(map, cfg, S) {
  const t = S.t, p = S.actP;
  const swayA = Math.sin(t * 0.53), swayB = Math.sin(t * 0.81 + 0.7), br = Math.sin(t * 1.25);
  let bodyPitch = br * 0.018, bodyRoll = swayA * 0.020, bodyYaw = swayB * 0.030;
  let neckPitch = Math.sin(t * 1.05) * 0.050, neckYaw = swayA * 0.10;
  let headPitch = Math.sin(t * 1.35 + 0.5) * 0.055, headYaw = swayB * 0.14, headRoll = Math.sin(t * 0.9) * 0.030;
  let wingLift = 0.10 + Math.sin(t * 1.55) * 0.12, wingFore = 0.06 + Math.sin(t * 1.55 - 0.75) * 0.14, wingFinger = 0.04 + Math.sin(t * 1.55 - 1.3) * 0.07;
  let wingSweep = Math.sin(t * 0.62) * 0.05;
  let tailAmp = 0.085, tailSpeed = 1.35, tailPitch = 0.03;
  let lift = 0, jaw = 0.03 + 0.02 * Math.sin(t * 1.6);
  let legFL = 0, legFR = 0, legHL = 0, legHR = 0;
  if (S.moving) {
    const ph = S.ph;
    bodyPitch += Math.sin(ph * 2) * 0.035; bodyRoll += Math.sin(ph) * 0.06; bodyYaw += Math.sin(ph) * 0.05;
    neckPitch += Math.sin(ph * 2 + 0.5) * 0.05; headPitch -= Math.sin(ph * 2 + 0.5) * 0.05;
    wingLift += 0.07 + Math.sin(ph) * 0.10; wingFore += Math.sin(ph - 0.6) * 0.12;
    tailAmp = 0.10; tailSpeed = 2.0;
    const sw = Math.sin(ph);
    legFL = -sw * 0.22; legFR = sw * 0.22; legHL = sw * 0.18; legHR = -sw * 0.18;
  }
  if (S.flinch > 0) { headPitch -= 0.12 * S.flinch; neckPitch -= 0.08 * S.flinch; }
  if (S.pp != null && S.pp >= 0) {
    const ww = S.w, kk = S.k;
    bodyPitch += -0.20 * ww + 0.26 * kk; neckPitch += -0.26 * ww + 0.30 * kk; headPitch += -0.18 * ww + 0.20 * kk;
    jaw += 0.45 * kk; wingLift += 0.34 * ww + 0.12 * kk; wingFore += 0.10 * ww; tailAmp += 0.08 * kk; lift += -0.03 * ww;
  }
  const act = S.actName;
  if (act === 'spawn_roar') {
    const r = v5650Bell(p, 0, 0.22, 0.70, 1.0);
    bodyPitch -= 0.30 * r; neckPitch -= 0.42 * r; headPitch -= 0.36 * r; jaw += 0.55 * r;
    wingLift += 0.55 * r + 0.10 * r * Math.sin(t * 9.0); wingFore += 0.20 * r; wingFinger += 0.12 * r;
    tailAmp += 0.14 * r; tailSpeed += 3.0 * r; lift += -0.02 * r;
  } else if (act === 'boss_telegraph') {
    const w2 = v5650S01(p / 0.55), k2 = v5650Bell(p, 0.55, 0.74, 0.82, 1.0);
    bodyPitch += -0.30 * w2 + 0.34 * k2; neckPitch += -0.34 * w2 + 0.38 * k2; headPitch += -0.26 * w2 + 0.24 * k2;
    jaw += 0.40 * w2 + 0.55 * k2; wingLift += 0.45 * w2 - 0.15 * k2; wingFore += 0.15 * w2; tailAmp += 0.10 * w2;
  } else if (act === 'groggy') {
    const g = v5650Bell(p, 0, 0.2, 0.75, 1.0);
    bodyPitch += 0.26 * g; neckPitch += 0.42 * g; headPitch += 0.30 * g; jaw += 0.18 * g;
    wingLift -= 0.16 * g; wingFore -= 0.10 * g; lift += -0.05 * g; tailAmp *= (1 - 0.7 * g); tailPitch += 0.10 * g;
  } else if (act === 'death') {
    const d = v5650S01(p / 0.9);
    bodyPitch += 0.34 * d; neckPitch += 0.46 * d; headPitch += 0.36 * d; jaw += 0.2 * d;
    wingLift -= 0.30 * d; wingFore -= 0.16 * d; wingSweep += 0.12 * d;
    lift -= 0.11 * d; tailPitch += 0.16 * d; tailAmp *= (1 - 0.8 * d);
  } else if (act === 'hit') {
    const e = v5650Bell(p, 0, 0.25, 0.55, 1.0);
    headPitch -= 0.18 * e; neckPitch -= 0.12 * e; bodyPitch -= 0.08 * e; wingLift += 0.12 * e;
  } else if (act === 'stun') {
    bodyRoll += Math.sin(t * 3.1) * 0.06; headYaw += Math.sin(t * 2.4) * 0.18; neckYaw += Math.sin(t * 1.9) * 0.10; headPitch += 0.14;
  }
  /* 몸통 */
  const bl = cfg.body.length;
  for (let i = 0; i < bl; i++) v5650CSet(map, cfg.body[i], bodyPitch / bl, bodyYaw / bl, bodyRoll / bl);
  /* 목 */
  const nl = cfg.neck.length;
  for (let i = 0; i < nl; i++) { const wgt = 0.7 + 0.5 * (i / Math.max(1, nl - 1)); v5650CSet(map, cfg.neck[i], neckPitch * wgt / nl, neckYaw * wgt / nl, 0); }
  /* 머리 */
  const hl = cfg.head.length;
  for (let i = 0; i < hl; i++) {
    const f = i < 3 ? (1.0 / 3) : (0.30 / Math.max(1, hl - 3));
    const jw = (i >= cfg.jawFrom) ? jaw * 0.45 : 0;
    v5650CSet(map, cfg.head[i], (headPitch + jw) * f, headYaw * f, headRoll * f);
  }
  /* 날개 좌우 */
  for (const side of ['L', 'R']) {
    const wg = cfg['wing' + side]; if (!wg) continue;
    const rn = map.bones[wg.root]; if (!rn) continue;
    const sign = (map.pModel[wg.root].x >= 0) ? 1 : -1;
    v5650CSet(map, wg.root, 0, -sign * wingSweep, sign * wingLift);
    if (wg.fore) v5650CSet(map, wg.fore, 0, 0, sign * wingFore);
    if (wg.wrist) v5650CSet(map, wg.wrist, 0, 0, sign * wingFore * 0.5);
    for (let fi = 0; fi < wg.fingers.length; fi++) {
      const ch = wg.fingers[fi];
      for (let bi = 0; bi < ch.length; bi++) v5650CSet(map, ch[bi], 0, 0, sign * wingFinger * (bi === 0 ? 0.8 : (bi === 1 ? 0.55 : 0.3)));
    }
  }
  /* 꼬리 위상차 파동 */
  const tl = cfg.tail.length;
  for (let i = 0; i < tl; i++) {
    const amp = tailAmp * (0.45 + 0.55 * (i / Math.max(1, tl - 1)));
    const wy = Math.sin(t * tailSpeed - i * 0.55) * amp;
    const wx = tailPitch + Math.sin(t * tailSpeed * 0.8 - i * 0.5) * amp * 0.45;
    v5650CSet(map, cfg.tail[i], wx, wy, 0);
  }
  /* 다리 4개 */
  if (cfg.legs) {
    const L = cfg.legs;
    for (let i = 0; i < L.frontL.length; i++) v5650CSet(map, L.frontL[i], i === 0 ? -legFL : -legFL * 0.35, 0, 0);
    for (let i = 0; i < L.frontR.length; i++) v5650CSet(map, L.frontR[i], i === 0 ? -legFR : -legFR * 0.35, 0, 0);
    for (let i = 0; i < L.hindL.length; i++) v5650CSet(map, L.hindL[i], i === 0 ? -legHL : -legHL * 0.35, 0, 0);
    for (let i = 0; i < L.hindR.length; i++) v5650CSet(map, L.hindR[i], i === 0 ? -legHR : -legHR * 0.35, 0, 0);
  }
  if (cfg.root) v5650CLift(map, cfg.root, lift);
}

function v5650CrawlerPose(map, cfg, S) {
  const t = S.t;
  const br = Math.sin(t * 1.7), sway = Math.sin(t * 0.9 + 0.3);
  let bodyPitch = br * 0.020, bodyRoll = sway * 0.025, bodyYaw = Math.sin(t * 0.65) * 0.030;
  let lift = Math.sin(t * 1.7 + 0.5) * 0.008;
  let frontRaise = 0, bite = 0, attackK = 0, windK = 0, teleg = 0, grog = 0, dead = 0, actP = S.actP;
  let bodyDrop = 0;
  if (S.pp != null && S.pp >= 0) { windK = S.w; attackK = S.k; }
  const act = S.actName;
  if (act === 'boss_telegraph') { teleg = v5650S01(actP / 0.55) * (1 - v5650S01((actP - 0.62) / 0.1)); }
  if (act === 'spawn_roar') frontRaise += v5650Bell(actP, 0, 0.2, 0.7, 1.0) * 0.55;
  if (act === 'groggy') grog = v5650Bell(actP, 0, 0.2, 0.72, 1.0);
  if (act === 'stun') { grog = 0.8; bodyRoll += Math.sin(t * 3.4) * 0.07; }
  if (act === 'death') dead = v5650S01(actP / 0.85);
  if (act === 'hit') { const e = v5650Bell(actP, 0, 0.25, 0.5, 1.0); bodyPitch -= 0.10 * e; bodyRoll += Math.sin(t * 40) * 0.05 * e; }
  if (act === 'knockback') { const e = v5650Bell(actP, 0, 0.2, 0.45, 1.0); bodyPitch -= 0.16 * e; frontRaise += 0.25 * e; }
  if (S.flinch > 0) bodyPitch -= 0.06 * S.flinch;
  if (S.pp != null && S.pp >= 0) {
    bodyPitch += -0.16 * windK + 0.22 * attackK; frontRaise += 0.60 * windK - 0.22 * attackK; bite += 0.75 * attackK; lift += 0.018 * windK;
  }
  if (teleg) { bodyPitch -= 0.24 * teleg; frontRaise += 0.60 * teleg; lift += 0.02 * teleg; bite += 0.3 * teleg; }
  if (act === 'spawn_roar') bite += frontRaise * 0.8;
  if (grog) { bodyPitch += 0.22 * grog; lift -= 0.045 * grog; frontRaise -= 0.12 * grog; }
  if (dead) { bodyPitch += 0.26 * dead; lift -= 0.12 * dead; bodyDrop += 0.02 * dead; frontRaise -= 0.15 * dead; }
  if (S.moving) {
    const ph = S.ph, ws = 0.55 + 0.45 * (S.ws || 1);
    bodyPitch += Math.sin(ph * 2) * 0.022 * ws;
    bodyRoll += Math.sin(ph) * 0.055 * ws;
    bodyYaw += Math.sin(ph) * 0.045 * ws;
    lift += (Math.abs(Math.sin(ph * 2)) * 0.010 - 0.004) * ws;
  }
  /* 몸통 */
  if (cfg.bodyBase) v5650CSet(map, cfg.bodyBase, bodyPitch, bodyYaw * 0.4, bodyRoll * 0.4);
  if (cfg.body) v5650CSet(map, cfg.body, bodyPitch * 0.4, bodyYaw * 0.6, bodyRoll * 0.6);
  if (cfg.abdomen) for (let i = 0; i < cfg.abdomen.length; i++) v5650CSet(map, cfg.abdomen[i], br * 0.02 - bodyPitch * 0.25 - dead * 0.1, Math.sin(t * 1.15 - i * 0.5) * 0.06 + bodyYaw * 0.5, bodyRoll * 0.3);
  /* 머리 */
  if (cfg.head) for (let i = 0; i < cfg.head.length; i++) {
    const f = cfg.type === 'ant' ? [0.55, 0.9, 0.7, 0.5][i] || 0.4 : 0.8;
    v5650CSet(map, cfg.head[i], (Math.sin(t * 1.25 + 0.4) * 0.045 - bodyPitch * 0.5 - bite * 0.25 - dead * 0.2) * f, (Math.sin(t * 0.7) * 0.07 + bodyYaw * 0.4) * f, 0);
  }
  /* 턱·부속 본 미세 */
  if (cfg.jaw) for (let i = 0; i < cfg.jaw.length; i++) {
    const s = (i % 2) ? -1 : 1, jj = 0.04 + 0.03 * Math.sin(t * 1.9 + i * 0.7) + bite * 0.22 * s + dead * 0.1;
    v5650CSet(map, cfg.jaw[i], jj * 0.5, jj * s, 0);
  }
  /* 다리 — 좌우 교대 · 쌍별 위상차 · 앞다리 들기(공격/예고) */
  const moving = !!S.moving, ph = S.ph;
  for (let pi = 0; pi < cfg.per; pi++) {
    for (let si = 0; si < 2; si++) {
      const side = si === 0 ? 'L' : 'R';
      const chain = (side === 'L' ? cfg.limbsL : cfg.limbsR)[pi]; if (!chain) continue;
      const sign = side === 'L' ? 1 : -1;
      const off = (side === 'L' ? 0 : Math.PI) + pi * (cfg.pairLag || 0.8);
      const step = moving ? Math.sin(ph + off) : Math.sin(t * 1.6 + off * 0.55) * 0.30;
      const lf = moving ? Math.max(0, Math.cos(ph + off)) : (0.5 + 0.5 * Math.sin(t * 1.6 + off * 0.55)) * 0.35;
      const swAmp = moving ? 0.20 : 0.045;
      let liftAmp = moving ? 0.26 : 0.055;
      const isFront = pi < (cfg.frontPairs || 1);
      const raise = isFront ? frontRaise : (pi === 1 ? frontRaise * 0.45 : 0);
      const swing = step * swAmp * (0.55 + 0.45 * (S.ws || 1));
      const liftZ = sign * (lf * liftAmp + raise) - sign * grog * 0.10 + sign * dead * 0.12;
      for (let bi = 0; bi < chain.length; bi++) {
        if (bi === 0) v5650CSet(map, chain[bi], 0, swing, liftZ);
        else if (bi === 1) v5650CSet(map, chain[bi], 0, swing * 0.45, -liftZ * 0.55 + sign * (moving ? lf * 0.16 : 0.03));
        else v5650CSet(map, chain[bi], 0, swing * 0.25, -liftZ * 0.25);
      }
    }
  }
  if (cfg.root) v5650CLift(map, cfg.root, lift - bodyDrop);
}

/* 크리처·UAL 대체 소유 여부 (사망·부활 전신 기울기 게이트용) */
function v5650AltOwner(info) {
  try {
    if (!info || !info.__ualUnit) return false;
    const key = info._rigKey;
    if (key && V5650_CREATURE_KEYS.indexOf(key) >= 0) return true;
    return !!v5650UalEligible(info);
  } catch (e) { return false; }
}

/* ── 5) 초반 P0 #89299 · #89304 — 무자본 물약 구매 실패 가드 ── */
function v5650BeginnerSpot() {
  try {
    const Z = (typeof ISLAND_ZONE_BY_ID !== 'undefined' && ISLAND_ZONE_BY_ID) ? ISLAND_ZONE_BY_ID : null;
    const zd = Z ? (Z.pier_meadow || Z.west_coast) : null;
    if (zd) {
      const sp = zd.spawn || (zd.anchors && zd.anchors[0]) || [0.163, 0.78136];
      let x = null, z = null;
      try { x = worldXFromBgU(sp[0]); z = zFromBgV(sp[1]); } catch (e) {}
      if (x != null && z != null && isFinite(x) && isFinite(z)) return { x: +x.toFixed(3), z: +z.toFixed(3), map: 'island', zoneId: zd.id, label: zd.name || '부두 초원', lvMin: zd.lvMin || 1, lvMax: zd.lvMax || 3 };
    }
  } catch (e) {}
  return { x: null, z: null, map: 'island', zoneId: 'pier_meadow', label: '부두 초원', lvMin: 1, lvMax: 3, pending: true };
}

/* potPause 보충 직후 호출 — 물약 살 루멘 부족으로 0개 구매 시 가드 발동 */
function v5650BrokeGuardPot(r, ar, D) {
  try {
    if (!save || !D) return null;
    const boughtRed = (r && r.bought && (r.bought.red || 0)) || 0;
    const boughtHi = (r && r.bought && (r.bought.hi || 0)) || 0;
    const potTotal = (save.pots.red || 0) + (save.pots.hi || 0);
    const price = (typeof POTION_PRICE !== 'undefined' && POTION_PRICE.red) || 30;
    if (boughtRed > 0 || boughtHi > 0) return null;
    if (potTotal > 0) return null;
    if ((save.lumen || 0) >= price) return null;
    /* ① 마을에서 즉시 HP 100% 자연 회복 */
    let healedN = 0;
    try { if (typeof v5613HealPartyFull === 'function') v5613HealPartyFull(); } catch (e1) {}
    try { for (const u of partyUnits) { if (u && u.comp && u.alive) { u.hp = u.comp.hpMax; healedN++; } } } catch (e2) {}
    try { saveNow(); updateHud(); } catch (e3) {}
    /* ② Lv.1~3 안전 초급 사냥터로 우선 복귀 */
    const b = v5650BeginnerSpot();
    D.v5650Broke = { at: Date.now(), lumen: save.lumen || 0, potTotal: potTotal, healed: healedN, cd: 15, zoneId: b.zoneId, label: b.label, lvMin: b.lvMin, lvMax: b.lvMax, fromMap: (D.huntWorld && D.huntWorld.map) || null, fromZone: (D.huntWorld && D.huntWorld.zoneId) || null };
    if (b.x != null) { D.huntWorld = { x: b.x, z: b.z, map: 'island', zoneId: b.zoneId }; }
    else { D.huntWorld = { x: null, z: null, map: 'island', zoneId: b.zoneId }; }
    D.spotLabel = b.label + ' (Lv.' + b.lvMin + '~' + b.lvMax + ')';
    const prevN = (state.v5650BrokeGuard && state.v5650BrokeGuard.count) || 0;
    state.v5650BrokeGuard = { at: Date.now(), lumen: save.lumen || 0, potTotal: potTotal, healed: healedN, cooldownSec: 15, zoneId: b.zoneId, label: b.label, lvMin: b.lvMin, lvMax: b.lvMax, count: prevN + 1 };
    V5650.brokeGuard = state.v5650BrokeGuard;
    ar.data.events.push({ t: +((ar.timer || 0)).toFixed(2), type: 'broke_guard', lumen: save.lumen || 0, healed: healedN, cd: 15, toZone: b.zoneId, lv: [b.lvMin, b.lvMax] });
    try { toast('루멘이 부족해 물약을 못 샀어요 — 마을에서 HP 100% 회복 · 15초 뒤 재시도 · ' + b.label + ' (Lv.' + b.lvMin + '~' + b.lvMax + ')로 이동', 'gold'); } catch (e4) {}
    return { guard: true, cd: 15, zoneId: b.zoneId, healed: healedN };
  } catch (e) { return null; }
}

/* scrollPause 완료 시점 — 가드 발동 상태면 초급 사냥터 복귀 + 15초 쿨타임 */
function v5650BrokeGuardReturn(ar, D) {
  try {
    const brk = D && D.v5650Broke; if (!brk) return false;
    const finish = function () {
      try { v5629AutoReturnEnd('broke_beginner'); } catch (e0) {}
      state.autoReturnCd = brk.cd || 15;
      try { if (state.v5650BrokeGuard) state.v5650BrokeGuard.endedAt = Date.now(); } catch (e1) {}
    };
    const goIsland = function () {
      const p = v5650BeginnerSpot();
      if (karinaUnit && p.x != null) { try { placePartyAt(p.x, p.z); } catch (e2) {} }
      try { D.huntWorld = { x: p.x, z: p.z, map: 'island', zoneId: p.zoneId }; } catch (e3) {}
      return p;
    };
    if (state.map !== 'island') {
      ar.phase = 'backMap'; ar.timer = 0;
      try {
        fadeZoneSwitch(function () { return switchMap('island', { force: true }).then(function (ok) { if (ok && karinaUnit) goIsland(); ar.data.events.push({ t: 0, type: 'return_map', map: 'island' }); finish(); try { toast('초급 사냥터 복귀 완료 — ' + (D.spotLabel || '부두 초원'), 'teal'); } catch (e4) {} return ok; }); }, { to: 'island', reason: 'broke_guard_back' });
      } catch (e5) { try { Promise.resolve(switchMap('island', { force: true })).then(function (ok) { if (ok && karinaUnit) goIsland(); finish(); return ok; }); } catch (e6) { finish(); } }
      return true;
    }
    const p = v5650BeginnerSpot();
    let far = true;
    if (p.x != null && karinaUnit) far = Math.hypot(karinaUnit.x - p.x, karinaUnit.z - p.z) > 0.9;
    finish();
    if (p.x != null) {
      try { D.huntWorld = { x: p.x, z: p.z, map: 'island', zoneId: p.zoneId }; } catch (e7) {}
      if (far) { try { setAutoMoveDest({ x: p.x, z: p.z }, D.spotLabel || '초급 사냥터'); } catch (e8) {} try { toast('초급 사냥터로 자동 이동 — ' + (D.spotLabel || '부두 초원'), 'teal'); } catch (e9) {} }
    }
    return true;
  } catch (e) { return false; }
}

/* ── 6) 3단계 도로 우선 A* (#89335 · #89346 · #89363) ──
   ① 숲/오프로드 → 장애물만 피해 최단 거리로 최인접 road=1 합류
   ② 도로 → 도로 0.15× vs offroad 4.0× (26×) · 지름길 컷팅 금지
   ③ 도로 → 최종 목적지 (숲/캠프) 최단 진입 */
function v5650WireRoadCost(mapKey, nw, nh, open) {
  try {
    const RC = window.V5650_ROAD_COST; if (!RC) return null;
    const g = RC[mapKey]; if (!g || g.cols !== nw || g.rows !== nh || typeof g.data !== 'string' || g.data.length !== nw * nh) return null;
    const cost = new Uint8Array(nw * nh);
    for (let k = 0; k < nw * nh; k++) cost[k] = (g.data.charCodeAt(k) === 49) ? 1 : 2;
    NAV_COST = cost; NAV_HARD = null;
    state._navRoadCostV5650 = { wired: true, map: mapKey, cols: nw, rows: nh, source: 'minimap-heuristic-v5650', roadPct: g.roadPct };
    return cost;
  } catch (e) { return null; }
}

const V5650_NAV_MAX = 160000;
let _v5650G = null, _v5650Came = null, _v5650Seen = null, _v5650Closed = null, _v5650Heap = null, _v5650HeapF = null, _v5650Stamp = 0;
function v5650NavAlloc() {
  if (_v5650G && _v5650G.length >= V5650_NAV_MAX) return true;
  _v5650G = new Float32Array(V5650_NAV_MAX); _v5650Came = new Int32Array(V5650_NAV_MAX); _v5650Seen = new Uint32Array(V5650_NAV_MAX); _v5650Closed = new Uint32Array(V5650_NAV_MAX);
  _v5650Heap = new Int32Array(V5650_NAV_MAX * 6); _v5650HeapF = new Float32Array(V5650_NAV_MAX * 6);
  return true;
}
function v5650AStar(sIdx, gIdx, useCost, guardMax, roadOnly, hf) {
  const nw = NAV_W, nh = NAV_H, open = NAV_OPEN;
  if (!NAV_READY || !open || !open[sIdx] || !open[gIdx]) return null;
  if (sIdx === gIdx) return [sIdx];
  v5650NavAlloc();
  const G = _v5650G, Came = _v5650Came, Seen = _v5650Seen, Closed = _v5650Closed, Heap = _v5650Heap, HeapF = _v5650HeapF;
  const hard = NAV_HARD, COST = NAV_COST;
  const stamp = ++_v5650Stamp;
  let heapN = 0;
  const push = function (node, fv) { let i = heapN++; if (i >= Heap.length) return; Heap[i] = node; HeapF[i] = fv; while (i > 0) { const p = (i - 1) >> 1; if (HeapF[p] <= HeapF[i]) break; const tn = Heap[p], tf = HeapF[p]; Heap[p] = Heap[i]; HeapF[p] = HeapF[i]; Heap[i] = tn; HeapF[i] = tf; i = p; } };
  const pop = function () { const top = Heap[0]; heapN--; if (heapN > 0) { Heap[0] = Heap[heapN]; HeapF[0] = HeapF[heapN]; let i = 0; for (;;) { const l = i * 2 + 1, r2 = l + 1; let m = i; if (l < heapN && HeapF[l] < HeapF[m]) m = l; if (r2 < heapN && HeapF[r2] < HeapF[m]) m = r2; if (m === i) break; const tn = Heap[m], tf = HeapF[m]; Heap[m] = Heap[i]; HeapF[m] = HeapF[i]; Heap[i] = tn; HeapF[i] = tf; i = m; } } return top; };
  const gi = gIdx % nw, gj = (gIdx - gi) / nw;
  const HF = (hf != null) ? hf : (useCost ? 0.115 : 0.999);
  const heur = function (idx) { const ci = idx % nw, cj = (idx - ci) / nw; const dx = Math.abs(ci - gi), dy = Math.abs(cj - gj); return ((dx + dy) + (1.41421356 - 2) * Math.min(dx, dy)) * HF; };
  const cellC = useCost ? navCellCost : function (k) { return (hard && hard[k]) ? 999 : 1; };
  G[sIdx] = 0; Came[sIdx] = -1; Seen[sIdx] = stamp; Closed[sIdx] = 0;
  push(sIdx, heur(sIdx));
  let found = false, guard = 0; const GMAX = guardMax || 90000;
  while (heapN > 0 && guard++ < GMAX) {
    const cur = pop();
    if (Closed[cur] === stamp) continue;
    Closed[cur] = stamp;
    if (cur === gIdx) { found = true; break; }
    const ci = cur % nw, cj = (cur - ci) / nw;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      if (!dx && !dy) continue;
      const ni = ci + dx, nj = cj + dy; if (ni < 0 || ni >= nw || nj < 0 || nj >= nh) continue;
      const nk = nj * nw + ni;
      if (!open[nk] || Closed[nk] === stamp) continue;
      if (dx && dy && (!open[cj * nw + ni] || !open[nj * nw + ci])) continue;
      if (hard && hard[nk] && nk !== gIdx) continue;
      if (roadOnly && nk !== gIdx && !(COST && (COST[nk] === 1 || COST[nk] === 3))) continue;
      const stepC = ((dx && dy) ? 1.41421356 : 1) * Math.max(0.01, (cellC(cur) + cellC(nk)) * 0.5);
      const ng = G[cur] + stepC;
      if (Seen[nk] !== stamp || ng < G[nk]) { Seen[nk] = stamp; G[nk] = ng; Came[nk] = cur; push(nk, ng + heur(nk)); }
    }
  }
  if (!found) return null;
  const cells = [];
  for (let c = gIdx; c !== -1; c = Came[c]) { cells.push(c); if (c === sIdx) break; if (cells.length > 4000) break; }
  cells.reverse();
  return cells;
}
function v5650SegStaysRoad(x0, z0, x1, z1) {
  const d = Math.hypot(x1 - x0, z1 - z0);
  if (d < 1e-4) return true;
  const steps = Math.max(2, Math.ceil(d / 0.45));
  let n = 0, off = 0, sumC = 0;
  for (let k = 0; k <= steps; k++) {
    const tt = k / steps, c = navCellOf(x0 + (x1 - x0) * tt, z0 + (z1 - z0) * tt); if (!c) continue;
    const idx = c.j * NAV_W + c.i, v = NAV_COST ? NAV_COST[idx] : -1;
    n++; sumC += navCellCost(idx);
    if (!(v === 1 || v === 3)) off++;
  }
  if (!n) return false;
  return (off / n) <= 0.02 && (sumC / n) <= 0.40;
}
/* O(n) 스트링 풀링 — 윈도 48셀 내에서만 단축 시도 + 도로 이탈(roadMode) 거부 (v5.6.50: 장거리 경로 742ms → 수 ms) */
function v5650PullFast(pts, rr, roadMode, win) {
  if (!pts || pts.length <= 2) return pts ? pts.slice() : [];
  const n = pts.length, W = win || 24;
  const out = [pts[0]]; let i = 0; let guard = 0;
  while (i < n - 1 && guard++ < 4000) {
    let j = Math.min(n - 1, i + W);
    while (j > i + 1) {
      if (!navSegClear(pts[i].x, pts[i].z, pts[j].x, pts[j].z, rr)) { j--; continue; }
      if (roadMode && !v5650SegStaysRoad(pts[i].x, pts[i].z, pts[j].x, pts[j].z)) { j--; continue; }
      break;
    }
    out.push(pts[j]); i = j;
  }
  return out;
}
function v5650NavFindPath(x0, z0, x1, z1, r) {
  try {
    V5650._t0 = performance.now();
    if (!NAV_READY || !NAV_COST || !NAV_OPEN) return null;
    const s0 = navCellOf(x0, z0), g0 = navCellOf(x1, z1); if (!s0 || !g0) return null;
    const nw = NAV_W, nh = NAV_H, open = NAV_OPEN, rr = r || UNIT_COL_R;
    const s = open[s0.j * nw + s0.i] ? s0 : (navNearestOpen(s0.i, s0.j, 12) || s0);
    const g = open[g0.j * nw + g0.i] ? g0 : (navNearestOpen(g0.i, g0.j, 12) || g0);
    const sIdx = s.j * nw + s.i, gIdx = g.j * nw + g.i;
    if (!open[sIdx] || !open[gIdx]) return null;
    const isRoad = function (k) { return !!(NAV_COST[k] === 1 || NAV_COST[k] === 3) && open[k] && !(NAV_HARD && NAV_HARD[k]); };
    const nearestRoad = function (ci, cj, px, pz) {
      /* v5.6.50 최적화: 반경 링 스캔으로 가까운 도로 후보 ≤12개만 모은 뒤, 그중 LOS(직선 보행) 열린 최근접 후보를 채택 */
      const cand = []; let farD = 1e18;
      for (let ring = 1; ring <= 64; ring++) {
        for (let dy = -ring; dy <= ring; dy++) for (let dx = -ring; dx <= ring; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== ring) continue;
          const ni = ci + dx, nj = cj + dy; if (ni < 0 || ni >= nw || nj < 0 || nj >= nh) continue;
          const k = nj * nw + ni; if (!isRoad(k)) continue;
          const d2 = dx * dx + dy * dy;
          if (cand.length < 12 || d2 < farD) {
            cand.push({ k: k, d2: d2 }); cand.sort(function (a, b) { return a.d2 - b.d2; });
            if (cand.length > 12) cand.length = 12;
            if (cand.length === 12) farD = cand[11].d2;
          }
        }
        if (cand.length >= 12 && ring * ring > farD + 4) break;
        if (cand.length >= 1 && ring >= 4 && ring * ring > cand[0].d2 + 16) break;
      }
      if (!cand.length) return -1;
      for (let i = 0; i < cand.length; i++) { const k = cand[i].k, ni = k % nw, nj = (k - ni) / nw, w = navWorldOf(ni, nj); if (navSegClear(px, pz, w.x, w.z, rr)) return k; }
      return cand[0].k;
    };
    const wpt = function (k) { const ci = k % nw, cj = (k - ci) / nw; const w = navWorldOf(ci, cj); return { x: w.x, z: w.z }; };
    const out = [{ x: x0, z: z0 }];
    const rec = { map: state.map, stage1: false, stage2: false, stage3: false, startOnRoad: false, startRoad: null, goalOnRoad: false, roadCells: 0, offCells: 0, grid: 'road-graph' };
    const append = function (pts) {
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i], lastP = out[out.length - 1];
        if (lastP && Math.hypot(lastP.x - p.x, lastP.z - p.z) < 0.04) continue;
        out.push(p);
      }
    };
    const startOnRoad = isRoad(sIdx), goalOnRoad = isRoad(gIdx);
    rec.startOnRoad = startOnRoad; rec.goalOnRoad = goalOnRoad;
    const startRoad = startOnRoad ? sIdx : nearestRoad(s.i, s.j, x0, z0);
    const goalRoad = goalOnRoad ? gIdx : nearestRoad(g.i, g.j, x1, z1);
    let base = sIdx;
    /* 1단계 — 숲/오프로드 → 최인접 도로 (장애물만 피해 최단) */
    if (!startOnRoad && startRoad != null) {
      const w = wpt(startRoad);
      let pts1 = null;
      if (navSegClear(x0, z0, w.x, w.z, rr)) pts1 = [{ x: x0, z: z0 }, w];
      else { const p1 = v5650AStar(sIdx, startRoad, false); if (p1) { pts1 = p1.map(wpt); pts1[0] = { x: x0, z: z0 }; } }
      if (pts1) { append(v5650PullFast(pts1, rr, false)); base = startRoad; rec.stage1 = true; rec.startRoad = [+w.x.toFixed(2), +w.z.toFixed(2)]; rec.stage1Cells = pts1.length - 1; }
    }
    /* 2단계 — 도로 그래프 A* (도로 셀만 탐색 · 0.15× vs offroad 4.0× · 지름길 컷팅 금지) */
    let roadEnd = -1;
    if (goalRoad != null && base === goalRoad) { roadEnd = goalRoad; }
    else if (goalRoad != null) {
      const p2 = v5650AStar(base, goalRoad, true, 60000, true, 0.35);   /* 도로 셀 전용 A* — 가중 휴리스틱 0.35 (도로 이탈 0 · 탐색 폭 10배 축소) */
      if (p2 && p2.length) { append(v5650PullFast(p2.map(wpt), rr, true, 10)); roadEnd = goalRoad; rec.stage2 = true; }
    }
    if (roadEnd < 0) {
      /* 도로 그래프 경로 없음 → 일반 비용 A* 폴백(도로 0.15× · 오프로드 4.0×), 마지막 도로 셀 이후만 진입 */
      const p2 = v5650AStar(base, gIdx, true);
      if (!p2 || !p2.length) return null;
      let split = -1;
      for (let i = p2.length - 1; i >= 0; i--) { if (isRoad(p2[i])) { split = i; break; } }
      if (split >= 0) {
        append(v5650PullFast(p2.slice(0, split + 1).map(wpt), rr, true, 10)); rec.stage2 = true;
        const b = p2.slice(split).map(wpt); b[b.length - 1] = { x: x1, z: z1 };
        append(v5650PullFast(b, rr, false)); rec.stage3 = true;
      } else { append(v5650PullFast(p2.map(wpt), rr, false)); }
    } else {
      /* 3단계 — 도로 → 최종 목적지 최단 진입 */
      if (roadEnd !== gIdx) {
        const w = wpt(roadEnd);
        if (navSegClear(w.x, w.z, x1, z1, rr)) append([{ x: x1, z: z1 }]);
        else { const p3 = v5650AStar(roadEnd, gIdx, false); if (p3 && p3.length) append(v5650PullFast(p3.map(wpt), rr, false)); }
        rec.stage3 = true;
      }
    }
    const last = out[out.length - 1];
    if (!last || Math.hypot(last.x - x1, last.z - z1) > 0.02) out.push({ x: x1, z: z1 });
    /* 측정: 도로 비중 */
    let rn = 0, tn = 0;
    for (let i = 0; i < out.length - 1; i++) {
      const ax = out[i].x, az = out[i].z, bx = out[i + 1].x, bz = out[i + 1].z, d = Math.hypot(bx - ax, bz - az), steps = Math.max(1, Math.ceil(d / 0.45));
      for (let k = 0; k <= steps; k++) { const c2 = navCellOf(ax + (bx - ax) * (k / steps), az + (bz - az) * (k / steps)); if (!c2) continue; tn++; if (isRoad(c2.j * nw + c2.i)) rn++; }
    }
    rec.roadCells = rn; rec.offCells = tn - rn; rec.roadPct = tn ? +(rn / tn * 100).toFixed(1) : 0; rec.waypoints = out.length; rec.used = true; rec.ver = 'v5.6.50-3stage'; rec.ms = +(performance.now() - (V5650._t0 || performance.now())).toFixed(1);
    V5650.roadPaths++; V5650.roadLast = rec; state.v5650RoadLast = rec; state.v5650RoadCount = V5650.roadPaths;
    try { navStats.lastPathLen = out.length; } catch (eNS) {}
    return out;
  } catch (e) { return null; }
}

/* ── 7) 검증 API ── */
function v5650UalSpecies() {
  const out = [];
  try {
    const keys = (typeof RIGGED_KEYS !== 'undefined') ? RIGGED_KEYS : [];
    for (const k of keys) {
      if (V5650_CREATURE_KEYS.indexOf(k) >= 0) continue;
      const T = RIG_TEMPLATES[k]; if (!T || !T.info) continue;
      const humanoid = !!(T.info.bones && T.info.bones.Hips && T.info.bones.Spine && T.info.bones.Head && T.info.bones.LeftHand && T.info.bones.RightFoot);
      if (!humanoid) { out.push({ key: k, humanoid: false, clips: 0, excluded: true, reason: 'non_humanoid' }); continue; }
      if (!T.ualClips && !T.ualExcluded && !T.ualTried) { if (V5650.ualLoaded) v5650UalEnsure(k); }
      out.push({ key: k, humanoid: true, clips: T.ualClips ? Object.keys(T.ualClips).length : 0, excluded: !!T.ualExcluded, reason: T.ualExcludeReason || null, swingDeg: T.ualSwingDeg == null ? null : T.ualSwingDeg, swingBone: T.ualSwingBone || null, bakeMs: T.ualBakeMs == null ? null : T.ualBakeMs });
    }
  } catch (e) {}
  return out;
}
function v5650UalAudit() {
  try {
    const sp = v5650UalSpecies();
    const hun = sp.filter(s => s.humanoid);
    const bound = hun.filter(s => s.clips > 0), exc = hun.filter(s => s.excluded);
    return { ver: V5650_VER, packLoaded: V5650.ualLoaded, packClips: V5650.ualClipsN, packError: V5650.ualError,
      juulState: (typeof JiuUal !== 'undefined' && JiuUal.state) ? JiuUal.state() : null,
      humanoidN: hun.length, boundN: bound.length, excludedN: exc.length, excluded: exc.map(s => ({ key: s.key, swingDeg: s.swingDeg, reason: s.reason })),
      bound: bound.map(s => ({ key: s.key, clips: s.clips, swingDeg: s.swingDeg, bakeMs: s.bakeMs })),
      nonHumanoid: sp.filter(s => !s.humanoid).map(s => s.key), driveCount: V5650.driveCount, fallbackCount: V5650.fallbackCount, lastDrive: V5650.lastDrive };
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650UalBoneReport(key) {
  try {
    const gu = galleryUnits[key]; if (!gu || !gu.rig || !gu.rig.info) return null;
    const info = gu.rig.info, out = {}; let maxDeg = 0, maxBone = null;
    const q = new THREE.Quaternion();
    for (let i = 0; i < RIG_NAMES.length; i++) {
      const nm = RIG_NAMES[i], b = info.bones[nm], rest = info.rest[nm]; if (!b || !rest) continue;
      q.copy(b.quaternion);
      const dot = Math.abs(q.x * rest.x + q.y * rest.y + q.z * rest.z + q.w * rest.w);
      const deg = 2 * Math.acos(Math.min(1, dot)) * 180 / Math.PI;
      if (deg > 0.05) out[nm] = +deg.toFixed(2);
      if (deg > maxDeg) { maxDeg = deg; maxBone = nm; }
    }
    const lp = info._lp || {};
    return { key: key, slot: lp.ual || null, ualP: lp.ualP, maxBone: maxBone, maxDeg: +maxDeg.toFixed(2), bones: out, ualActive: !!info._ualActive };
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650CreatureBoneReport(key) {
  try {
    const gu = galleryUnits[key]; if (!gu || !gu.rig || !gu.rig.info) return null;
    const info = gu.rig.info, map = info._v5650Cmap || v5650CreatureInit(info, key); if (!map) return null;
    const out = {}; let maxDeg = 0, maxBone = null;
    for (const nm in map.bones) {
      const b = map.bones[nm], rest = map.restQ[nm]; if (!b || !rest) continue;
      const dot = Math.abs(b.quaternion.x * rest.x + b.quaternion.y * rest.y + b.quaternion.z * rest.z + b.quaternion.w * rest.w);
      const deg = 2 * Math.acos(Math.min(1, dot)) * 180 / Math.PI;
      if (deg > 0.05) out[nm] = +deg.toFixed(2);
      if (deg > maxDeg) { maxDeg = deg; maxBone = nm; }
    }
    return { key: key, maxBone: maxBone, maxDeg: +maxDeg.toFixed(2), bones: out, act: (info._lp && info._lp.act) || null };
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650RoadAudit() {
  try {
    const out = { map: state.map, navReady: !!NAV_READY, hasRoadGrid: !!NAV_COST, costVals: (typeof NAV_COST_VAL !== 'undefined') ? NAV_COST_VAL.slice() : null,
      wired: state._navRoadCostV5650 || state._navIslandCost || null, pathsV5650: V5650.roadPaths, last: V5650.roadLast, navStats: { astar: navStats.astar, lastPathMs: navStats.lastPathMs, lastPathLen: navStats.lastPathLen } };
    if (NAV_COST) {
      const cnt = [0, 0, 0, 0, 0, 0];
      for (let k = 0; k < NAV_COST.length; k++) cnt[NAV_COST[k]]++;
      out.costCounts = { blocked: cnt[0], road: cnt[1], floor: cnt[2], roadDanger: cnt[3], floorDanger: cnt[4], boss: cnt[5] };
    }
    return out;
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650RoadSeg(x0, z0, x1, z1, mapKeyLabel) {
  /* 경로 샘플링: 3단계 규칙 (① 오프로드→도로 ② 도로 ③ 도로→목적지) 비중 실측 */
  try {
    const p = navFindPath(Number(x0), Number(z0), Number(x1), Number(z1), UNIT_COL_R);
    if (!p || p.length < 2) return { ok: false, error: 'no_path' };
    let roadN = 0, n = 0, totLen = 0, offLen = 0; const cells = [];
    for (let i = 0; i < p.length - 1; i++) {
      const ax = p[i].x, az = p[i].z, bx = p[i + 1].x, bz = p[i + 1].z, d = Math.hypot(bx - ax, bz - az), steps = Math.max(1, Math.ceil(d / 0.45));
      for (let k = 0; k <= steps; k++) {
        const c = navCellOf(ax + (bx - ax) * (k / steps), az + (bz - az) * (k / steps)); if (!c) continue;
        const v = NAV_COST ? NAV_COST[c.j * NAV_W + c.i] : -1;
        n++; totLen += d / steps; const isRd = (v === 1 || v === 3); if (isRd) roadN++; else offLen += d / steps;
        if (cells.length < 900) cells.push({ x: +ax.toFixed(2), z: +az.toFixed(2), road: isRd });
      }
    }
    return { ok: true, map: state.map, waypoints: p.length, samples: n, roadPct: n ? +(roadN / n * 100).toFixed(1) : 0, offPct: n ? +((n - roadN) / n * 100).toFixed(1) : 0, pathLenWu: +totLen.toFixed(2), offLenWu: +offLen.toFixed(2), hasRoadGrid: !!NAV_COST, path: p.map(q => ({ x: +q.x.toFixed(2), z: +q.z.toFixed(2) })), last: V5650.roadLast, stage: V5650.roadLast };
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650UnitByKind(kind) {
  try {
    if (typeof enemies !== 'undefined') for (let i = 0; i < enemies.length; i++) { const e = enemies[i]; if (e && (e.kind === kind || e.variant === kind)) return e; }
    if (typeof galleryUnits !== 'undefined' && galleryUnits[kind]) return galleryUnits[kind];
    if (typeof partyUnits !== 'undefined') for (let i = 0; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && (u.kind === kind || (u.comp && u.comp.key === kind))) return u; }
  } catch (e) {}
  return null;
}
function v5650CreatureUnitReport(kind) {
  try {
    const u = v5650UnitByKind(kind); if (!u || !u.rig || !u.rig.info) return null;
    const info = u.rig.info, key = info._v5650Kind || kind;
    const map = info._v5650Cmap || v5650CreatureInit(info, key); if (!map) return null;
    const out = {}; let maxDeg = 0, maxBone = null;
    for (const nm in map.bones) {
      const b = map.bones[nm], rest = map.restQ[nm]; if (!b || !rest) continue;
      const dot = Math.abs(b.quaternion.x * rest.x + b.quaternion.y * rest.y + b.quaternion.z * rest.z + b.quaternion.w * rest.w);
      const deg = 2 * Math.acos(Math.min(1, dot)) * 180 / Math.PI;
      if (deg > 0.05) out[nm] = +deg.toFixed(2);
      if (deg > maxDeg) { maxDeg = deg; maxBone = nm; }
    }
    return { key: key, where: u.isEnemy ? 'enemy' : (u.gallery ? 'gallery' : 'party'), x: u.x == null ? null : +u.x.toFixed(2), z: u.z == null ? null : +u.z.toFixed(2), maxBone: maxBone, maxDeg: +maxDeg.toFixed(2), bones: out, act: (info._lp && info._lp.act) || null, actP: (info._lp && info._lp.actP) || null };
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650UalUnitReport(kind) {
  try {
    const u = v5650UnitByKind(kind); if (!u || !u.rig || !u.rig.info) return null;
    const info = u.rig.info, out = {}; let maxDeg = 0, maxBone = null;
    for (let i = 0; i < RIG_NAMES.length; i++) {
      const nm = RIG_NAMES[i], b = info.bones[nm], rest = info.rest[nm]; if (!b || !rest) continue;
      const dot = Math.abs(b.quaternion.x * rest.x + b.quaternion.y * rest.y + b.quaternion.z * rest.z + b.quaternion.w * rest.w);
      const deg = 2 * Math.acos(Math.min(1, dot)) * 180 / Math.PI;
      if (deg > 0.05) out[nm] = +deg.toFixed(2);
      if (deg > maxDeg) { maxDeg = deg; maxBone = nm; }
    }
    const lp = info._lp || {};
    return { key: kind, where: u.isEnemy ? 'enemy' : (u.gallery ? 'gallery' : 'party'), slot: lp.ual || null, ualP: lp.ualP, ualLoop: lp.ualLoop, maxBone: maxBone, maxDeg: +maxDeg.toFixed(2), bones: out, ualActive: !!info._ualActive };
  } catch (e) { return { error: String((e && e.message) || e) }; }
}
function v5650FreezeGallery(slot, time, loop) {
  try {
    const k = state.galleryChar, gu = galleryUnits[k]; if (!gu || !gu.rig || !gu.rig.info) return null;
    gu.rig.info._v5650Force = { slot: slot, time: time == null ? 0 : Number(time), loop: !!loop };
    return gu.rig.info._v5650Force;
  } catch (e) { return null; }
}
function v5650UnfreezeGallery() {
  try { for (const k in galleryUnits) { const g = galleryUnits[k]; if (g && g.rig && g.rig.info) g.rig.info._v5650Force = null; } } catch (e) {}
  return true;
}
window.__JIU_V5650__ = {
  ver: V5650_VER,
  info: function () {
    try {
      return { ver: V5650_VER, title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
        kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
        ual: { loaded: V5650.ualLoaded, clips: V5650.ualClipsN, error: V5650.ualError, baked: Object.keys(V5650.baked).length, excluded: Object.keys(V5650.excluded) },
        creatures: V5650_CREATURE_KEYS.slice(), roadPaths: V5650.roadPaths, brokeGuard: state.v5650BrokeGuard || null,
        errors: (window.__errors || []).length };
    } catch (e) { return { error: String((e && e.message) || e) }; }
  },
  ual: { audit: v5650UalAudit, species: v5650UalSpecies, boneReport: v5650UalBoneReport, unitReport: v5650UalUnitReport, state: function () { return (typeof JiuUal !== 'undefined' && JiuUal.state) ? JiuUal.state() : null; }, ensure: function (k) { const c = v5650UalEnsure(k); return c ? Object.keys(c).length : 0; } },
  creature: { boneReport: v5650CreatureBoneReport, unitReport: v5650CreatureUnitReport, keys: V5650_CREATURE_KEYS.slice(), init: function (k) { const T = RIG_TEMPLATES[k]; if (!T || !T.info) return null; const m = v5650CreatureInit(T.info, k); return m ? { key: k, bones: Object.keys(m.bones).length } : null; }, last: function () { return V5650.lastCreature; } },
  road: { audit: v5650RoadAudit, seg: v5650RoadSeg, path: function (x0, z0, x1, z1) { const p = navFindPath(Number(x0), Number(z0), Number(x1), Number(z1), UNIT_COL_R); return p ? p.map(q => ({ x: +q.x.toFixed(2), z: +q.z.toFixed(2) })) : null; } },
  freezeGallery: v5650FreezeGallery, unfreezeGallery: v5650UnfreezeGallery,
  p0: { brokeGuard: function () { return state.v5650BrokeGuard || null; }, beginnerSpot: function () { return v5650BeginnerSpot(); }, starter: function () { try { const s = defaultSaveV5(Date.now()); return { lumen: s.lumen, potsRed: s.pots && s.pots.red, potsClear: s.pots && s.pots.clear, green: s.pots && s.pots.green, returnScrolls: s.returnScrolls }; } catch (e) { return { error: String((e && e.message) || e) }; } } },
  altOwner: function (u) { return v5650AltOwner(u && u.rig && u.rig.info); },
  refresh: function () { try { window.__JIU_V5650__.ual.audit(); } catch (e) {} return true; }
};
function v5650AttachApi() { try { if (window.__JIU3D__) window.__JIU3D__.v5650 = window.__JIU_V5650__; } catch (e) {} }
v5650AttachApi(); setTimeout(v5650AttachApi, 0); setTimeout(v5650AttachApi, 600); setTimeout(v5650AttachApi, 2200);
