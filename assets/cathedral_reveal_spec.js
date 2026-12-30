/* ═══════════════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · v5.6.10 — ✨ 10연차 대성당 리메이크 독립 모듈 «실행 스펙»
   window.CATHEDRAL_REVEAL_SPEC   ·   THREE(전역 r128) 만 의존 · index.html 무수정 · 0 크레딧

   제공 API
     · aspectScale(aspect) / slotAt(idx, aspect) / slotX(slot, aspect)
     · makeGroundShadowTexture() · createGroundShadow(opts) · placeGroundShadow(mesh, slotIdx, opts)
     · createFloorRune(opts) → { group, halo, rune, bloom, motes, setGrade, update, dispose }
     · updateFloorRune(rune, t) → 평면 고정(rotation.x=-π/2 · 회전 0 · 위치 고정) + 등급 컬러 밝기 호흡
     · presetForUnit(unit) · applyHeroRevealPose(unit, slotIdx, highestGrade)
     · applySlotTransform(unit, slotIdx, opts) · applySlotShadow(unit, slotIdx, opts)
     · mountReveal(unit, slotIdx, highestGrade, ctx)  ← 한 번에 (위치·스케일·포즈·그림자)
   ═══════════════════════════════════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  var RIG_NAMES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head',
    'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand',
    'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot'];

  function DATA() { return global.CATHEDRAL_REVEAL_V5610; }
  function THREE_() { return global.THREE; }

  /* ── quaternion 재사용 버퍼 ── */
  var _q1 = null, _q2 = null, _q3 = null, _q = null;
  function ensureQ() {
    var T = THREE_(); if (!T) return false;
    if (!_q1) { _q1 = new T.Quaternion(); _q2 = new T.Quaternion(); _q3 = new T.Quaternion(); _q = new T.Quaternion(); }
    return true;
  }

  /* index.html setBone 과 100% 동일한 수식 (부모 레스트 월드 축 · rx→ry→rz 순) */
  function setBone(rig, key, rx, ry, rz) {
    if (!rig || !rig.bones) return;
    var b = rig.bones[key]; if (!b) return;
    var A = rig.axes && rig.axes[key]; if (!A) return;
    if (!ensureQ()) return;
    if (rx) _q1.setFromAxisAngle(A.x, rx); else _q1.identity();
    if (ry) _q2.setFromAxisAngle(A.y, ry); else _q2.identity();
    if (rz) _q3.setFromAxisAngle(A.z, rz); else _q3.identity();
    _q.copy(_q1).multiply(_q2).multiply(_q3);
    b.quaternion.copy(_q).multiply(rig.rest[key]);
  }

  /* ══════════════════ 1. 슬롯 · 화면비 ══════════════════ */
  function aspectScale(aspect) {
    var D = DATA(); return (aspect || D.design.aspect) / D.design.aspect;
  }
  function slotAt(idx, aspect) {
    var D = DATA(); var s = D.slots[idx]; if (!s) return null;
    var k = aspectScale(aspect);
    return { idx: s.idx, role: s.role, label: s.label, u: s.u, v: s.v, x: s.x * k, y: s.y, z: s.z, scale: s.scale, yaw: s.yaw,
             onDais: s.onDais, depth: s.depth, delay: s.delay, headYaw: s.headYaw || 0, pose: s.pose || null };
  }

  /* ══════════════════ 2. 접지 그림자 (CircleGeometry · 방사형 다크 그라디언트) ══════════════════ */
  var _shadowTex = null;
  function makeGroundShadowTexture() {
    var T = THREE_(); if (!T) return null;
    if (_shadowTex) return _shadowTex;
    var S = 128, cv = global.document.createElement('canvas'); cv.width = S; cv.height = S;
    var g = cv.getContext('2d');
    g.clearRect(0, 0, S, S);
    var gr = g.createRadialGradient(S / 2, S / 2, S * 0.06, S / 2, S / 2, S * 0.5);
    gr.addColorStop(0.00, 'rgba(0,0,0,0.96)');
    gr.addColorStop(0.42, 'rgba(0,0,0,0.80)');
    gr.addColorStop(0.72, 'rgba(0,0,0,0.40)');
    gr.addColorStop(0.90, 'rgba(0,0,0,0.12)');
    gr.addColorStop(1.00, 'rgba(0,0,0,0.00)');
    g.fillStyle = gr; g.beginPath(); g.arc(S / 2, S / 2, S / 2, 0, Math.PI * 2); g.fill();
    _shadowTex = new T.CanvasTexture(cv); _shadowTex.needsUpdate = true;
    return _shadowTex;
  }

  /* 발밑 타원 접지 그림자 1개 — CircleGeometry(1) 를 수평(rotation.x=-π/2)으로 눕힌 반투명 다크 메쉬 */
  function createGroundShadow(opts) {
    var T = THREE_(); if (!T) return null;
    opts = opts || {};
    var D = DATA();
    var geo = new T.CircleGeometry(1, 40);
    var mat = new T.MeshBasicMaterial({
      map: makeGroundShadowTexture(), transparent: true, opacity: (opts.opacity != null ? opts.opacity : D.SHADOW.opacity),
      depthWrite: false, color: (opts.color != null ? opts.color : D.SHADOW.color), toneMapped: false
    });
    var mesh = new T.Mesh(geo, mat);
    mesh.rotation.x = -Math.PI / 2; mesh.rotation.y = 0; mesh.rotation.z = 0;
    mesh.renderOrder = 2; mesh.name = 'cathedral_ground_shadow';
    mesh.userData.cathedralShadow = true;
    return mesh;
  }

  /* 그림자 배치 — slot 의 바닥면(y) 바로 위 · 원근 스케일(slot.scale) 비례 · aspect 는 가로만 비례 */
  function placeGroundShadow(mesh, slotIdx, opts) {
    if (!mesh) return null;
    opts = opts || {};
    var D = DATA(); var s = slotAt(slotIdx, opts.aspect); if (!s) return null;
    var k = aspectScale(opts.aspect);
    var sc = s.scale / D.slots[D.centerSlotIndex].scale;      /* 원근 비율 */
    var rx = (opts.radiusX != null ? opts.radiusX : D.SHADOW.radiusX) * sc * k;
    var rz = (opts.radiusZ != null ? opts.radiusZ : D.SHADOW.radiusZ) * sc;
    mesh.position.set(s.x, s.y + D.SHADOW.lift, s.z);
    mesh.rotation.set(-Math.PI / 2, 0, 0);
    mesh.scale.set(rx, rz, 1);
    mesh.userData.slotIdx = slotIdx;
    return mesh;
  }

  /* ══════════════════ 3. 바닥 룬 — 수평 평면 고정 + 최고 등급 컬러 발광 ══════════════════ */
  var _haloTex = null, _moteTex = null;
  function makeHaloTexture(inner) {
    var T = THREE_(); if (!T) return null;
    if (_haloTex && inner == null) return _haloTex;
    var S = 256, cv = global.document.createElement('canvas'); cv.width = S; cv.height = S;
    var g = cv.getContext('2d'); g.clearRect(0, 0, S, S);
    var gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0.00, 'rgba(255,255,255,0.85)');
    gr.addColorStop(0.30, 'rgba(255,255,255,0.42)');
    gr.addColorStop(0.58, 'rgba(255,255,255,0.16)');
    gr.addColorStop(0.82, 'rgba(255,255,255,0.04)');
    gr.addColorStop(1.00, 'rgba(255,255,255,0.00)');
    g.fillStyle = gr; g.fillRect(0, 0, S, S);
    var t = new T.CanvasTexture(cv); t.needsUpdate = true;
    if (inner == null) _haloTex = t;
    return t;
  }
  function makeMoteTexture() {
    var T = THREE_(); if (!T) return null;
    if (_moteTex) return _moteTex;
    var S = 64, cv = global.document.createElement('canvas'); cv.width = S; cv.height = S;
    var g = cv.getContext('2d'); g.clearRect(0, 0, S, S);
    var gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0.0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.75)');
    gr.addColorStop(0.6, 'rgba(255,255,255,0.20)'); gr.addColorStop(1.0, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, S, S);
    _moteTex = new T.CanvasTexture(cv); _moteTex.needsUpdate = true;
    return _moteTex;
  }

  /* 바닥 룬 그룹 생성
     opts = { texture: THREE.Texture (summon_rune_circle_mask_white), grade: 'rare'…, aspect, motes: true|false }
     반환 = { group, halo, rune, bloom, motes, setGrade(g), update(t), dispose() }
     · 모든 면은 rotation.x = -Math.PI/2 (수평 고정) · 회전(rotation.z) 0 · 룬 위치 고정
     · 색 = GRADE_GLOW[최고등급].color · blending Additive · toneMapped false · depthWrite false */
  function createFloorRune(opts) {
    var T = THREE_(); if (!T) return null;
    opts = opts || {};
    var D = DATA(); var R = D.RUNE; var dais = D.dais;
    var k = aspectScale(opts.aspect);
    var gradeKey = opts.grade || 'common';
    var G = D.GRADE_GLOW[gradeKey] || D.GRADE_GLOW.common;
    if (opts.texture) { try { opts.texture.anisotropy = opts.anisotropy || 16; } catch (e) {} }   /* 축소 각도에서도 룬 선명 (16x) */

    var group = new T.Group(); group.name = 'cathedral_floor_rune';
    group.position.set(dais.rune3d.cx * k, dais.rune3d.y, dais.rune3d.cz);

    /* (1) 원형 광휘 halo — 룬 아래에서 은은하게 퍼지는 빛 */
    var halo = new T.Mesh(new T.PlaneGeometry(2, 2), new T.MeshBasicMaterial({
      map: makeHaloTexture(), color: G.hex, transparent: true, opacity: 0, depthWrite: false,
      blending: T.AdditiveBlending, toneMapped: false
    }));
    halo.rotation.x = -Math.PI / 2; halo.scale.set(dais.runePlaneHalf.x * k * R.haloScale, dais.runePlaneHalf.z * R.haloScale, 1);
    halo.position.y = 0.0; halo.renderOrder = 3; group.add(halo);

    /* (2) 룬 본체 — 화이트 마스크 텍스처 × 등급 컬러 */
    var rune = null, bloom = null;
    if (opts.texture) {
      rune = new T.Mesh(new T.PlaneGeometry(2, 2), new T.MeshBasicMaterial({
        map: opts.texture, color: G.hex, transparent: true, opacity: 0, depthWrite: false,
        blending: T.AdditiveBlending, toneMapped: false
      }));
      rune.rotation.x = -Math.PI / 2;
      rune.scale.set(dais.runePlaneHalf.x * k, dais.runePlaneHalf.z, 1);
      rune.position.y = 0.002; rune.renderOrder = 4; group.add(rune);

      /* (3) 번짐 bloom — 같은 룬을 살짝 크게 겹쳐 «룬에서 빛이 나는» 번짐 */
      bloom = new T.Mesh(new T.PlaneGeometry(2, 2), new T.MeshBasicMaterial({
        map: opts.texture, color: G.hex, transparent: true, opacity: 0, depthWrite: false,
        blending: T.AdditiveBlending, toneMapped: false
      }));
      bloom.rotation.x = -Math.PI / 2;
      bloom.scale.set(dais.runePlaneHalf.x * k * R.bloomScale, dais.runePlaneHalf.z * R.bloomScale, 1);
      bloom.position.y = 0.001; bloom.renderOrder = 3; group.add(bloom);
    }

    /* (4) 빛가루 motes — 룬 테두리 위로 아주 느리게 떠오르는 빛점 (등급 이상에서만) */
    var motes = null;
    if (opts.motes !== false && G.motes > 0) {
      var n = G.motes, pos = new Float32Array(n * 3), col = new Float32Array(n * 3), seed = [];
      var c3 = new T.Color(G.hex);
      for (var i = 0; i < n; i++) {
        var a = (i / n) * Math.PI * 2 + (i % 2) * 0.31;
        var rr = 0.55 + 0.42 * ((i * 37 % 100) / 100);
        pos[i * 3] = Math.cos(a) * dais.runePlaneHalf.x * rr * k * 0.92;
        pos[i * 3 + 1] = 0.02 + ((i * 53 % 100) / 100) * R.moteHeight;
        pos[i * 3 + 2] = Math.sin(a) * dais.rune3d.rz * rr * 0.92;
        col[i * 3] = c3.r; col[i * 3 + 1] = c3.g; col[i * 3 + 2] = c3.b;
        seed.push({ a: a, r: rr, ph: (i * 17 % 100) / 100, sp: 0.55 + 0.45 * ((i * 29 % 100) / 100) });
      }
      var bg = new T.BufferGeometry();
      bg.setAttribute('position', new T.BufferAttribute(pos, 3));
      bg.setAttribute('color', new T.BufferAttribute(col, 3));
      var pm = new T.PointsMaterial({ map: makeMoteTexture(), size: R.moteSize * (0.7 + 0.1 * G.rank), vertexColors: true, transparent: true,
        opacity: 0.0, depthWrite: false, blending: T.AdditiveBlending, sizeAttenuation: true });
      motes = new T.Points(bg, pm); motes.renderOrder = 5; motes.name = 'cathedral_rune_motes';
      motes.userData.seed = seed; group.add(motes);
    }

    var runeObj = {
      group: group, halo: halo, rune: rune, bloom: bloom, motes: motes,
      grade: gradeKey, glow: G, _t0: null, _fade: 1, _out: 1, _k: k,
      setGrade: function (g) {
        var G2 = D.GRADE_GLOW[g] || D.GRADE_GLOW.common; this.grade = g; this.glow = G2;
        if (this.halo) this.halo.material.color.setHex(G2.hex);
        if (this.rune) this.rune.material.color.setHex(G2.hex);
        if (this.bloom) this.bloom.material.color.setHex(G2.hex);
        if (this.motes) {
          var cc = new T.Color(G2.hex), ca = this.motes.geometry.attributes.color;
          for (var i = 0; i < ca.count; i++) ca.setXYZ(i, cc.r, cc.g, cc.b);
          ca.needsUpdate = true;
        }
      },
      dispose: function () {
        this.group.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
      }
    };
    return runeObj;
  }

  /* 룬 평면 고정 + 펄스 (매 프레임 t 초) — 회전 0 · 위치 고정 · 밝기만 호흡 */
  function updateFloorRune(rune, t) {
    if (!rune) return;
    var D = DATA(); var R = D.RUNE; var G = rune.glow || D.GRADE_GLOW.common;
    if (rune._t0 == null) rune._t0 = t;
    var tt = t - rune._t0;
    var fadeIn = Math.min(1, tt / R.opacityIn);
    var e = 1 - Math.pow(1 - fadeIn, 3);
    var w = 2 * Math.PI * G.pulseHz;
    var p1 = Math.sin(tt * w), p2 = Math.sin(tt * w * 0.5 + 0.9);
    if (rune.halo) {
      rune.halo.rotation.set(-Math.PI / 2, 0, 0);
      rune.halo.material.opacity = G.haloOpacity * e * (0.86 + 0.28 * p2);
    }
    if (rune.rune) {
      rune.rune.rotation.set(-Math.PI / 2, 0, 0);
      rune.rune.material.opacity = G.runeOpacity * e * (1 + G.pulseDepth * (0.65 * p1 + 0.35 * p2));
    }
    if (rune.bloom) {
      rune.bloom.rotation.set(-Math.PI / 2, 0, 0);
      rune.bloom.material.opacity = G.bloomOpacity * e * (0.80 + 0.40 * Math.sin(tt * w + 0.6));
    }
    if (rune.motes) {
      var sd = rune.motes.userData.seed, pos = rune.motes.geometry.attributes.position, ca = rune.motes.geometry.attributes.color;
      var base = new (THREE_().Color)(G.hex);
      for (var i = 0; i < sd.length; i++) {
        var s = sd[i];
        /* 느린 상승 (moteRise) + 미세 좌우 흔들림 — 왕복 후 반복 */
        var cyc = ((tt * R.moteRise * s.sp / R.moteHeight) + s.ph) % 1;
        pos.setY(i, 0.02 + cyc * R.moteHeight);
        var kk = (rune._k != null ? rune._k : 1);
        pos.setX(i, Math.cos(s.a) * D.dais.runePlaneHalf.x * s.r * kk * 0.92 + Math.cos(s.a) * 0.06 * Math.sin(tt * 0.5 + s.ph * 6.28));
        var fade = Math.sin(Math.PI * cyc) * e;
        ca.setXYZ(i, base.r * fade, base.g * fade, base.b * fade);
      }
      pos.needsUpdate = true; ca.needsUpdate = true;
      rune.motes.material.opacity = Math.min(1, 0.55 * e);
    }
  }

  /* ══════════════════ 4. 히어로 포즈 ══════════════════ */
  function rigInfoOf(unit) {
    if (!unit) return null;
    if (unit.rig && unit.rig.info) return unit.rig.info;
    if (unit.info && unit.info.bones) return unit.info;
    if (unit.bones && unit.axes) return unit;
    return null;
  }

  /* unit(소환 배우) 의 직업 계열·무기로 프리셋 결정 */
  function presetForUnit(unit) {
    var D = DATA();
    if (!unit) return 'greatsword_odachi';
    var key = unit.key || unit.comp && unit.comp.key || '';
    var weapon = unit.weaponKind || (unit.comp && unit.comp.weapon) || null;
    var cls = unit.motionClass || unit.cls || null;
    if (typeof global.motionClassOf === 'function' && key) { try { cls = global.motionClassOf(key); } catch (e) {} }
    if (!cls && key) {
      var MC = global.MOTION_CLASS; if (MC && MC[key]) cls = MC[key];
    }
    if (cls && D.PRESET_BY_CLASS[cls]) return D.PRESET_BY_CLASS[cls];
    if (weapon && D.PRESET_BY_WEAPON[weapon]) return D.PRESET_BY_WEAPON[weapon];
    var JW = global.JOB_WEAPON; if (JW && JW[key] && D.PRESET_BY_WEAPON[JW[key]]) return D.PRESET_BY_WEAPON[JW[key]];
    return 'greatsword_odachi';
  }

  function weaponAssetOf(unit) {
    var key = (unit && (unit.key || (unit.comp && unit.comp.key))) || '';
    var wk = unit && (unit.weaponKind || (unit.comp && unit.comp.weapon));
    if (!wk && global.JOB_WEAPON) wk = global.JOB_WEAPON[key];
    if (!wk) return null;
    var A = global.WEAPON_KIND_ASSET;
    if (A && A[wk]) return A[wk];
    return ({ sword: 'greatsword', odachi: 'odachi', spear: 'spear', dual: 'dagger', bow: 'bow', staff: 'staff' })[wk] || null;
  }

  function resolveBones(presetKey, unit, slot) {
    var D = DATA();
    var P = D.POSES[presetKey] || D.POSES.greatsword_odachi;
    var out = {}, k;
    for (k in P.bones) if (Object.prototype.hasOwnProperty.call(P.bones, k)) out[k] = P.bones[k].slice();
    /* 무기별 손목 tweak (delta) */
    var asset = weaponAssetOf(unit);
    var tw = asset && P.tweaks && P.tweaks[asset];
    if (tw) for (k in tw) if (Object.prototype.hasOwnProperty.call(tw, k)) {
      var b = out[k] ? out[k].slice() : [0, 0, 0];
      out[k] = [b[0] + tw[k][0], b[1] + tw[k][1], b[2] + tw[k][2]];
    }
    /* 슬롯별 고개 방향 미세 분산 */
    var hy = (slot && slot.headYaw) || 0;
    if (hy) { var h = out.Head ? out.Head.slice() : [0, 0, 0]; out.Head = [h[0], h[1] + hy, h[2]]; }
    return { preset: P, bones: out, hips: P.hips || { dy: 0 } };
  }

  /* applyHeroRevealPose(unit, slotIdx, highestGrade)
     · unit = 소환 배우 { root, inner, rig:{root, info}, key } (index.html makeSummonActorVisual 반환 그대로)
     · rig.info = buildRigInfo() 결과 { bones, rest, restPos, axes }
     · slotIdx 0 → center_hero (최고 등급 배우) · 그 외 → 직업/무기별 프리셋 + 슬롯 headYaw 분산
     · highestGrade 는 (등급 컬러 발광 등) 호출측 연출용으로 함께 기록만 한다
     · 반환 { preset, mirrored:false, slotIdx, highestGrade, bones:적용 본 수, headYaw, hipsDy } */
  function applyHeroRevealPose(unit, slotIdx, highestGrade) {
    var D = DATA();
    var info = rigInfoOf(unit); if (!info) return null;
    if (!ensureQ()) return null;
    var idx = slotIdx | 0;
    var slot = D.slots[idx];
    var presetKey = (slot && slot.pose) ? slot.pose : (idx === 0 ? 'center_hero' : presetForUnit(unit));
    var r = resolveBones(presetKey, unit, slot);

    /* 1) 전신 레스트로 초기화 */
    for (var i = 0; i < RIG_NAMES.length; i++) {
      var nm = RIG_NAMES[i], b = info.bones[nm];
      if (b && info.rest && info.rest[nm]) b.quaternion.copy(info.rest[nm]);
    }
    if (info.bones.Hips && info.restPos && info.restPos.Hips) {
      info.bones.Hips.position.copy(info.restPos.Hips);
      info.bones.Hips.position.y += r.hips.dy || 0;
    }
    /* 2) 프리셋 본 각도 */
    var n = 0;
    for (var k in r.bones) if (Object.prototype.hasOwnProperty.call(r.bones, k)) {
      var v = r.bones[k]; setBone(info, k, v[0] || 0, v[1] || 0, v[2] || 0); n++;
    }
    /* 3) 기록 */
    info._heroReveal = { preset: presetKey, slotIdx: idx, highestGrade: highestGrade || null, headYaw: (slot && slot.headYaw) || 0 };
    if (unit && typeof unit === 'object') {
      unit.preset = presetKey; unit.slotIdx = idx;
      try { if (unit.rig && unit.rig.root) unit.rig.root.updateMatrixWorld(true); } catch (e) {}
      try { if (info.root && info.root.updateMatrixWorld) info.root.updateMatrixWorld(true); } catch (e) {}
    }
    return { preset: presetKey, mirrored: false, slotIdx: idx, highestGrade: highestGrade || null, bones: n, headYaw: (slot && slot.headYaw) || 0, hipsDy: r.hips.dy || 0 };
  }

  /* ══════════════════ 5. 슬롯 위치 · 스케일 · 그림자 ══════════════════ */
  /* applySlotTransform(unit, slotIdx, opts) — root 위치·yaw, inner 스케일(원근 배율) 설정
     opts = { aspect, modelBase (MODELS[key].base), unitVisScale (기본 0.61) }
     visScale = modelBase * unitVisScale * slot.scale  (index.html 기존 M.base * UNIT_VIS_SCALE * SUMMON_CINE_SCALE 자리) */
  function applySlotTransform(unit, slotIdx, opts) {
    if (!unit) return null;
    opts = opts || {};
    var D = DATA(); var s = slotAt(slotIdx, opts.aspect); if (!s) return null;
    var root = unit.root || unit; var inner = unit.inner || null;
    root.position.set(s.x, s.y, s.z);
    root.rotation.y = s.yaw;
    var vis = null;
    if (inner) {
      var mb = opts.modelBase;
      if (mb == null) mb = (unit.modelBase != null ? unit.modelBase : (unit.comp && unit.comp.base) || 1.0);
      var uv = (opts.unitVisScale != null ? opts.unitVisScale : D.unitVisScale);
      vis = mb * uv * s.scale;
      inner.scale.setScalar(vis);
    }
    if (unit && typeof unit === 'object') { unit.slotIdx = s.idx; unit._slotScale = vis; }
    return { x: s.x, y: s.y, z: s.z, yaw: s.yaw, visScale: vis, slot: s };
  }

  /* 유닛 발밑에 그림자 메쉬를 붙인다 (unit.shadow 로 보관) */
  function applySlotShadow(unit, slotIdx, opts) {
    if (!unit) return null;
    var root = unit.root || unit;
    var mesh = unit.shadow || null;
    if (!mesh) {
      /* root(월드 좌표)의 자식으로 넣으면 root.yaw 만큼 같이 돌아가므로, 위치는 로컬(0, lift, 0) 으로 */
      mesh = createGroundShadow(opts); if (!mesh) return null;
      root.add(mesh); unit.shadow = mesh;
      mesh.position.set(0, DATA().SHADOW.lift, 0);
      var D = DATA(); var s = slotAt(slotIdx, opts && opts.aspect); if (!s) return null;
      var k = aspectScale(opts && opts.aspect); var sc = s.scale / D.slots[D.centerSlotIndex].scale;
      mesh.rotation.set(-Math.PI / 2, 0, 0);
      mesh.scale.set((opts && opts.radiusX != null ? opts.radiusX : D.SHADOW.radiusX) * sc * k, (opts && opts.radiusZ != null ? opts.radiusZ : D.SHADOW.radiusZ) * sc, 1);
      return mesh;
    }
    return mesh;
  }

  /* 한 번에: 슬롯 변환 + 포즈 + 그림자 */
  function mountReveal(unit, slotIdx, highestGrade, ctx) {
    ctx = ctx || {};
    var t = applySlotTransform(unit, slotIdx, ctx);
    var p = applyHeroRevealPose(unit, slotIdx, highestGrade);
    var sh = ctx.shadow === false ? null : applySlotShadow(unit, slotIdx, ctx);
    return { transform: t, pose: p, shadow: sh };
  }

  var SPEC = {
    version: '5.6.10',
    RIG_NAMES: RIG_NAMES,
    setBone: setBone,
    aspectScale: aspectScale,
    slotAt: slotAt,
    makeGroundShadowTexture: makeGroundShadowTexture,
    createGroundShadow: createGroundShadow,
    placeGroundShadow: placeGroundShadow,
    makeHaloTexture: makeHaloTexture,
    makeMoteTexture: makeMoteTexture,
    createFloorRune: createFloorRune,
    updateFloorRune: updateFloorRune,
    presetForUnit: presetForUnit,
    weaponAssetOf: weaponAssetOf,
    resolveBones: resolveBones,
    applyHeroRevealPose: applyHeroRevealPose,
    applySlotTransform: applySlotTransform,
    applySlotShadow: applySlotShadow,
    mountReveal: mountReveal
  };
  global.CATHEDRAL_REVEAL_SPEC = SPEC;
  if (typeof module !== 'undefined' && module.exports) module.exports = SPEC;
})(typeof window !== 'undefined' ? window : globalThis);
