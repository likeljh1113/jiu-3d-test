/* retarget_ual_r128.js — CC0 Quaternius UAL `anim_pack_ual.glb` → 《JIU ONLINE》3D 65본 리그 리타겟 (Three.js r128 · 의존성 0)
 *
 *  사용 (v5.6.50 드롭인):
 *    1) 부팅 1회:  JiuUal.load('assets/anim_pack_ual.glb', ok => {...});    // 실패해도 게임은 기존 절차적 애니메이션으로 정상 동작
 *    2) setupRig(key, gltf) 끝:   RIG_TEMPLATES[key].ualCalib = JiuUal.calibrate(info);      // 템플릿당 1회 (<0.1ms)
 *                                 RIG_TEMPLATES[key].ualClips = JiuUal.bake(info, RIG_TEMPLATES[key].ualCalib);  // 템플릿당 1회 (수 ms)
 *    3) 유닛:  const act = JiuUal.play(rig, clips, 'run', {loop:true, fade:0.12, timeScale:1});   // rig = {root, ...}
 *              프레임 끝: JiuUal.update(dt);   (내부 믹서 일괄 갱신)
 *    · 믹서가 활성인 유닛은 poseKarina/v5649PoseApply 가 bone.quaternion·Hips.position 을 덮어쓰지 않게 분기할 것(Hips.position 7621행 주의).
 *    · 팩 로드 실패·calib 없음이면 calibrate/bake/play 는 null → 호출부는 절차적 폴백 유지.
 *
 *  수식: G[b]=T-포즈 캘리브레이션(계층 스윙) · delta[b](t)=Wsrc(t)·Wsrc_rest⁻¹
 *        Wtgt[b](t)=delta[b]·G[b]·Wtgt_rest[b] · q_local=conj(Wtgt[parent])·Wtgt[b]
 *        Hips = restPos + conj(armQ)·(hips_src(t)−hips_src_rest)·hipScale   (팩이 이미 In-Place · 수평 0)
 *  본 26개: 코어 20 + Left/RightToeBase + Left/RightHandThumb1 + Left/RightHandIndex1.
 */
(function (global) {
  'use strict';
  var T = global.THREE;
  var CORE = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head',
    'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftHandThumb1', 'LeftHandIndex1',
    'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand', 'RightHandThumb1', 'RightHandIndex1',
    'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'];
  var PARENT = { Hips: null, Spine: 'Hips', Spine1: 'Spine', Spine2: 'Spine1', Neck: 'Spine2', Head: 'Neck',
    LeftShoulder: 'Spine2', LeftArm: 'LeftShoulder', LeftForeArm: 'LeftArm', LeftHand: 'LeftForeArm',
    LeftHandThumb1: 'LeftHand', LeftHandIndex1: 'LeftHand',
    RightShoulder: 'Spine2', RightArm: 'RightShoulder', RightForeArm: 'RightArm', RightHand: 'RightForeArm',
    RightHandThumb1: 'RightHand', RightHandIndex1: 'RightHand',
    LeftUpLeg: 'Hips', LeftLeg: 'LeftUpLeg', LeftFoot: 'LeftLeg', LeftToeBase: 'LeftFoot',
    RightUpLeg: 'Hips', RightLeg: 'RightUpLeg', RightFoot: 'RightLeg', RightToeBase: 'RightFoot' };
  var DIRCHILD = { Hips: 'Spine', Spine: 'Spine1', Spine1: 'Spine2', Spine2: 'Neck', Neck: 'Head',
    LeftShoulder: 'LeftArm', LeftArm: 'LeftForeArm', LeftForeArm: 'LeftHand', LeftHand: 'LeftHandMiddle1',
    LeftHandThumb1: 'LeftHandThumb2', LeftHandIndex1: 'LeftHandIndex2',
    RightShoulder: 'RightArm', RightArm: 'RightForeArm', RightForeArm: 'RightHand', RightHand: 'RightHandMiddle1',
    RightHandThumb1: 'RightHandThumb2', RightHandIndex1: 'RightHandIndex2',
    LeftUpLeg: 'LeftLeg', LeftLeg: 'LeftFoot', LeftFoot: 'LeftToeBase', RightUpLeg: 'RightLeg', RightLeg: 'RightFoot', RightFoot: 'RightToeBase' };
  var AUX = ['LeftHandMiddle1', 'RightHandMiddle1', 'LeftHandThumb2', 'RightHandThumb2', 'LeftHandIndex2', 'RightHandIndex2'];
  var STATE = { ready: false, scene: null, clips: [], rest: null, armQ: null, error: null };
  var MIXERS = [];
  var _q = new T.Quaternion(), _q2 = new T.Quaternion(), _q3 = new T.Quaternion(), _v = new T.Vector3();

  function bare(n) { return String(n || '').replace(/^mixamorig[:_]?/i, ''); }
  function readRest(root) {                                           // 씬에서 26본 + 방향 보조 6본의 rest 월드 회전/위치
    root.updateMatrixWorld(true);
    var bones = {}, q = {}, p = {};
    root.traverse(function (o) { var b = bare(o.name); if (CORE.indexOf(b) >= 0 || AUX.indexOf(b) >= 0) bones[b] = o; });
    for (var k in bones) { q[k] = bones[k].getWorldQuaternion(new T.Quaternion()); p[k] = bones[k].getWorldPosition(new T.Vector3()); }
    return { bones: bones, q: q, p: p, armQ: bones.Hips ? bones.Hips.parent.getWorldQuaternion(new T.Quaternion()) : new T.Quaternion() };
  }
  function dirOf(rest, nm) {                                          // 본 → 방향 기준 자식 단위벡터
    var c = DIRCHILD[nm];
    if (!c || !rest.p[c] || !rest.p[nm]) return null;
    _v.subVectors(rest.p[c], rest.p[nm]);
    return _v.lengthSq() > 1e-12 ? _v.clone().normalize() : null;
  }
  function legLen(rest) { return rest.p.LeftLeg.distanceTo(rest.p.LeftUpLeg) + rest.p.LeftFoot.distanceTo(rest.p.LeftLeg); }

  /* 1) 팩 로드 — 부팅 1회. 실패해도 예외 없이 {ok:false} */
  function load(url, onDone) {
    function fail(e) { STATE.error = String((e && e.message) || e); if (onDone) onDone({ ok: false, error: STATE.error }); }
    try {
      new T.GLTFLoader().load(url, function (gltf) {
        try {
          STATE.scene = gltf.scene; STATE.clips = gltf.animations || [];
          STATE.rest = readRest(STATE.scene); STATE.armQ = STATE.rest.armQ.clone(); STATE.ready = STATE.clips.length > 0; STATE.error = null;
          if (onDone) onDone({ ok: STATE.ready, clips: STATE.clips.length, names: STATE.clips.map(function (c) { return c.name; }) });
        } catch (e) { fail(e); }
      }, undefined, fail);
    } catch (e) { fail(e); }
  }

  /* 2) T-포즈 캘리브레이션 — 템플릿당 1회 */
  function calibrate(info) {
    try {
      if (!STATE.ready || !info || !info.root) return null;
      var tgt = readRest(info.root), G = {}, I = new T.Quaternion();
      for (var i = 0; i < CORE.length; i++) {
        var nm = CORE[i], gp = (PARENT[nm] && G[PARENT[nm]]) || I, dt = dirOf(tgt, nm), ds = dirOf(STATE.rest, nm);
        if (!dt || !ds) { G[nm] = gp.clone(); continue; }                               // 기준 자식 없음(Head·Toe) → 부모 회전 상속
        _v.copy(dt).applyQuaternion(gp).normalize();                                        // 부모 회전을 실은 뒤 소스 T-포즈 방향으로 최소 스윙
        G[nm] = new T.Quaternion().setFromUnitVectors(_v, ds).multiply(gp).normalize();
      }
      return { G: G, hipScale: legLen(tgt) / legLen(STATE.rest), rest: tgt, armQ: tgt.armQ.clone(),
        hipsRestLocal: (info.restPos && info.restPos.Hips) ? info.restPos.Hips.clone() : tgt.bones.Hips.position.clone() };
    } catch (e) { STATE.lastError = 'calibrate: ' + (e && e.stack || e); return null; }
  }

  /* 3) 템플릿용 리타겟 클립 베이크 — 템플릿당 1회. 반환 {slot: THREE.AnimationClip} */
  function bake(info, calib) {
    if (!STATE.ready || !calib || !info || !info.root) return null;
    try {
      var out = {}, tgtBones = calib.rest.bones, srcRest = STATE.rest, packArmQ = STATE.armQ, tgtArmInv = calib.armQ.clone().invert();
      for (var ci = 0; ci < STATE.clips.length; ci++) {
        var clip = STATE.clips[ci], times = clip.tracks[0].times, n = times.length, dur = times[n - 1], ip = {};
        clip.tracks.forEach(function (tr) {                                             // 본별 샘플러(Interpolant)
          var dot = tr.name.lastIndexOf('.'), nm = bare(tr.name.slice(0, dot)), prop = tr.name.slice(dot + 1);
          (ip[nm] || (ip[nm] = {}))[prop] = tr.createInterpolant();
        });
        var qOut = {}, pOut = new Float32Array(n * 3), prev = {}, Ws = {}, Wt = {};
        for (var b = 0; b < CORE.length; b++) qOut[CORE[b]] = new Float32Array(n * 4);
        for (var f = 0; f < n; f++) {
          var t = times[f];
          for (b = 0; b < CORE.length; b++) {
            var nm = CORE[b], s = ip[nm] && ip[nm].quaternion, lq = s ? s.evaluate(t) : null;   // q_local(소스, 팩)
            _q.set(lq ? lq[0] : 0, lq ? lq[1] : 0, lq ? lq[2] : 0, lq ? lq[3] : 1).normalize();
            Ws[nm] = PARENT[nm] ? _q2.copy(Ws[PARENT[nm]]).multiply(_q).clone() : _q2.copy(packArmQ).multiply(_q).clone();
            var w = _q2.copy(Ws[nm]).multiply(_q3.copy(srcRest.q[nm]).invert()).multiply(calib.G[nm]).multiply(calib.rest.q[nm]).normalize().clone();
            var wl = w.clone();                                                         // q_local(타깃) = conj(W_parent)·Wtgt
            if (PARENT[nm]) wl.premultiply(_q3.copy(Wt[PARENT[nm]]).invert()); else wl.premultiply(tgtArmInv);
            wl.normalize();
            if (prev[nm] && prev[nm].dot(wl) < 0) wl.set(-wl.x, -wl.y, -wl.z, -wl.w);  // 부호 연속화
            prev[nm] = wl; Wt[nm] = w;
            qOut[nm][f * 4] = wl.x; qOut[nm][f * 4 + 1] = wl.y; qOut[nm][f * 4 + 2] = wl.z; qOut[nm][f * 4 + 3] = wl.w;
          }
          var hp = ip.Hips && ip.Hips.position ? ip.Hips.position.evaluate(t) : null;    // Hips 위치(팩 In-Place)
          _v.set(hp ? hp[0] : 0, hp ? hp[1] : 0, hp ? hp[2] : 0).applyQuaternion(packArmQ).sub(srcRest.p.Hips)
            .multiplyScalar(calib.hipScale).applyQuaternion(tgtArmInv);
          pOut[f * 3] = calib.hipsRestLocal.x + _v.x; pOut[f * 3 + 1] = calib.hipsRestLocal.y + _v.y; pOut[f * 3 + 2] = calib.hipsRestLocal.z + _v.z;
        }
        var tracks = [];
        for (b = 0; b < CORE.length; b++) tracks.push(new T.QuaternionKeyframeTrack(tgtBones[CORE[b]].name + '.quaternion', times, qOut[CORE[b]]));
        tracks.push(new T.VectorKeyframeTrack(tgtBones.Hips.name + '.position', times, pOut));
        var c = new T.AnimationClip(clip.name, dur, tracks); c.userData = { source: 'ual-cc0', loop: !!(clip.userData && clip.userData.loop) };
        out[clip.name] = c;
      }
      return out;
    } catch (e) { STATE.lastError = 'bake: ' + (e && e.stack || e); return null; }
  }

  /* 4) 유닛별 재생 — rig.root 에 믹서 부착, 크로스페이드 기본 0.12s */
  function play(rig, clips, slot, opt) {
    try {
      if (!clips || !clips[slot] || !rig || !rig.root) return null;
      opt = opt || {};
      if (!rig._ualMixer) { rig._ualMixer = new T.AnimationMixer(rig.root); MIXERS.push(rig._ualMixer); }
      var prev = rig._ualAction, act = rig._ualMixer.clipAction(clips[slot]), fade = opt.fade == null ? 0.12 : opt.fade;
      act.reset(); act.setEffectiveTimeScale(opt.timeScale || 1); act.setEffectiveWeight(1);
      if (opt.loop === false) { act.setLoop(T.LoopOnce, 1); act.clampWhenFinished = true; } else { act.setLoop(T.LoopRepeat, Infinity); act.clampWhenFinished = false; }
      if (fade > 0) act.fadeIn(fade); else act.setEffectiveWeight(1);
      act.play();
      if (prev && prev !== act) { if (fade > 0) prev.fadeOut(fade); else prev.stop(); }
      if (opt.time != null) act.time = opt.time;                                        // 특정 시점 고정(프리뷰/검증)
      rig._ualAction = act; rig._ualIsUal = true;
      return act;
    } catch (e) { return null; }
  }
  function stop(rig) { try { if (rig && rig._ualAction) { rig._ualAction.stop(); rig._ualAction = null; rig._ualIsUal = false; } } catch (e) {} }
  function update(dt) { for (var i = 0; i < MIXERS.length; i++) { try { MIXERS[i].update(dt); } catch (e) {} } }
  function release(rig) {
    try {
      if (rig && rig._ualMixer) { var k = MIXERS.indexOf(rig._ualMixer); if (k >= 0) MIXERS.splice(k, 1); rig._ualMixer.stopAllAction(); rig._ualMixer = null; rig._ualAction = null; rig._ualIsUal = false; }
    } catch (e) {}
  }

  global.JiuUal = { CORE: CORE, load: load, calibrate: calibrate, bake: bake, play: play, stop: stop, update: update, release: release,
    count: function () { return MIXERS.length; },   /* v5.6.51 ROI⑤: 활성 AnimationMixer 수(누수 검증) — release 후 감소 확인 */
    state: function () { return { ready: STATE.ready, clips: STATE.clips.length, error: STATE.error, lastError: STATE.lastError }; } };
})(typeof window !== 'undefined' ? window : this);
