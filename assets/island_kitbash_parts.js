/*!
 * 《JIU ONLINE》 v5.1 — ① 태초의 섬 3D 키트배시 파츠 모듈 (island_kitbash_parts.js)
 * ─────────────────────────────────────────────────────────────────────────────
 * 0 크레딧 · Tripo 호출 0 · images 호출 0 · 순수 Three.js 절차적 지오메트리
 *   (Lathe / Extrude / Cylinder / Cone / Torus / Sphere / Buffer + 캔버스 텍스처)
 *   — goblin_h35_opt.glb / kobalt_h35_opt.glb (65본 리깅본) / slime_h35_opt.glb (정적본)에
 *     정확한 본(Head · LeftHand · RightHand · Shoulder · Spine2 · Hips) 소켓으로 부착한다.
 *
 * 사용법 (v5.1 index.html):
 *   <script src="assets/island_kitbash_parts.js"></script>
 *   const rig = makeRigInstance(goblinTemplate);      // { root, info, mats }
 *   applyEnemyVariantLook(rig, E);
 *   JIUIslandKitbash.attachGoblinParts(rig, 'hobgoblin');   // ★ poseBeastIdle() 적용 전(레스트 포즈)에 호출!
 *   poseKarina(rig.info, ...);                        // 이후 포즈/애니메이션이 파츠를 함께 움직임
 *
 *   슬라임(비리깅):
 *   JIUIslandKitbash.attachSlimeParts(innerGroup, 'hard_slime');   // innerGroup = 슬라임 지오메트리와 같은 공간
 *
 * 반환값: { key, sockets: [THREE.Group ...], dispose() }
 *
 * 좌표 규약
 *   - 파츠 지오메트리/오프셋은 전부 '모델 네이티브 단위'(고블린·코볼트 키 ≈ 0.97, 슬라임 0.614)로 작성.
 *     inner.scale = gameBase(고블린 0.675 · 코볼트 0.700 · 슬라임 0.313) × 배율 이므로 자동으로 같이 스케일된다.
 *   - makeSocket(root, bone): 본에 붙되 '레스트 포즈의 모델 공간 축/단위'를 그대로 쓰는 소켓.
 *     → 본이 회전(포즈·애니메이션)하면 파츠도 강체처럼 따라 돈다.
 *   - 손에 쥔 무기(도끼·창·할버드·곡괭이·포션)는 'beast idle(t=0) 포즈에서의 최종 방향'을 posedDir 로 지정하고
 *     HAND_DELTA 행렬로 레스트 공간 방향으로 되돌려 장착한다(측정값: _probe/probe_out.json).
 */
(function (global) {
  'use strict';
  var THREE = global.THREE;
  if (!THREE) throw new Error('JIUIslandKitbash: THREE 가 먼저 로드되어야 합니다');

  var VERSION = '5.1-kitbash.1';
  var DEG = Math.PI / 180;

  /* ────────────────────────────────────────────────────────────────────────────
     [1] 레스트 포즈 실측 기준점 (모델 네이티브 단위, _probe/probe_out.json)
     ──────────────────────────────────────────────────────────────────────────── */
  var BONE = {
    goblin: {
      Head: [0.090, 0.825, 0.078], HeadTop_End: [0.126, 0.897, 0.214], Neck: [0.074, 0.794, 0.021],
      Spine2: [0.040, 0.669, -0.036], Spine1: [0.025, 0.558, -0.044], Hips: [0.021, 0.432, -0.070],
      LeftShoulder: [0.112, 0.741, 0.032], LeftArm: [0.177, 0.726, -0.032], LeftForeArm: [0.246, 0.573, -0.067], LeftHand: [0.299, 0.450, 0.033],
      RightShoulder: [0.010, 0.756, 0.040], RightArm: [-0.086, 0.756, -0.002], RightForeArm: [-0.200, 0.623, -0.044], RightHand: [-0.263, 0.480, 0.025]
    },
    kobalt: {
      Head: [0.032, 0.796, 0.275], HeadTop_End: [0.096, 0.905, 0.457], Neck: [0.006, 0.750, 0.199],
      Spine2: [-0.021, 0.663, 0.161], Spine1: [-0.032, 0.598, 0.139], Hips: [-0.036, 0.473, 0.082],
      LeftShoulder: [0.017, 0.693, 0.180], LeftArm: [0.093, 0.701, 0.142], LeftForeArm: [0.150, 0.579, 0.074], LeftHand: [0.213, 0.487, 0.121],
      RightShoulder: [-0.036, 0.701, 0.184], RightArm: [-0.123, 0.720, 0.161], RightForeArm: [-0.222, 0.633, 0.093], RightHand: [-0.296, 0.529, 0.124]
    }
  };

  /* poseBeastIdle(t=0) 가 본에 가하는 회전 델타 (rest → posed): 열 = rest X·Y·Z 의 posed 방향 (goblin·kobalt 공통) */
  var HAND_DELTA = {
    LeftHand:  [[0.98, -0.11, -0.18], [0.22, 0.49, 0.84], [-0.01, -0.86, 0.50]],
    RightHand: [[0.98, 0.09, 0.19], [-0.21, 0.48, 0.85], [-0.02, -0.87, 0.49]]
  };

  /* posed(베스트 idle)에서 원하는 방향 → 레스트 공간 방향 (D^T · v) */
  function poseDir(hand, v) {
    var D = HAND_DELTA[hand]; if (!D) return [v[0], v[1], v[2]];
    return [
      D[0][0] * v[0] + D[1][0] * v[1] + D[2][0] * v[2],
      D[0][1] * v[0] + D[1][1] * v[1] + D[2][1] * v[2],
      D[0][2] * v[0] + D[1][2] * v[1] + D[2][2] * v[2]
    ];
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [2] 캔버스 텍스처 · 재질 라이브러리 (1회 지연 생성)
     ──────────────────────────────────────────────────────────────────────────── */
  var _L = null;
  function _cvs(size) { var c = document.createElement('canvas'); c.width = c.height = size || 128; return c; }

  function _metalTex() {
    var c = _cvs(256), g = c.getContext('2d');
    g.fillStyle = '#808080'; g.fillRect(0, 0, 256, 256);
    var i, x, y;
    for (i = 0; i < 260; i++) {           // 스크래치
      x = Math.random() * 256; y = Math.random() * 256;
      var a = Math.random() * Math.PI, l = 8 + Math.random() * 46;
      g.strokeStyle = Math.random() < 0.5 ? 'rgba(235,235,235,0.42)' : 'rgba(30,30,30,0.32)';
      g.lineWidth = 0.6 + Math.random() * 1.1;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
    }
    for (i = 0; i < 1600; i++) {          // 망치질 점 부식
      g.fillStyle = 'rgba(' + (Math.random() < 0.5 ? '0,0,0' : '255,255,255') + ',' + (0.05 + Math.random() * 0.14) + ')';
      g.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 2, 1 + Math.random() * 2);
    }
    var t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t;
  }
  function _leatherTex() {
    var c = _cvs(128), g = c.getContext('2d');
    g.fillStyle = '#808080'; g.fillRect(0, 0, 128, 128);
    var i;
    for (i = 0; i < 1400; i++) {          // 가죽 결
      g.fillStyle = 'rgba(' + (Math.random() < 0.5 ? '0,0,0' : '255,255,255') + ',' + (0.04 + Math.random() * 0.12) + ')';
      g.beginPath(); g.arc(Math.random() * 128, Math.random() * 128, 0.5 + Math.random() * 1.6, 0, 6.283); g.fill();
    }
    for (i = 0; i < 40; i++) {
      g.strokeStyle = 'rgba(20,20,20,0.14)'; g.lineWidth = 1;
      g.beginPath(); var sx = Math.random() * 128, sy = Math.random() * 128; g.moveTo(sx, sy);
      g.quadraticCurveTo(sx + (Math.random() - 0.5) * 30, sy + Math.random() * 26, sx + (Math.random() - 0.5) * 44, sy + 30); g.stroke();
    }
    var t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
  }
  function _woodTex() {
    var c = _cvs(128), g = c.getContext('2d');
    g.fillStyle = '#808080'; g.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 90; i++) {
      g.strokeStyle = 'rgba(' + (Math.random() < 0.5 ? '0,0,0' : '255,255,255') + ',' + (0.08 + Math.random() * 0.16) + ')';
      g.lineWidth = 0.6 + Math.random() * 1.8;
      var x = Math.random() * 128; g.beginPath(); g.moveTo(x, 0);
      g.bezierCurveTo(x + (Math.random() - 0.5) * 8, 40, x + (Math.random() - 0.5) * 8, 90, x + (Math.random() - 0.5) * 6, 128); g.stroke();
    }
    var t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
  }
  function _softGlowTex() {
    var c = _cvs(128), g = c.getContext('2d');
    var gr = g.createRadialGradient(64, 64, 1, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,0.98)'); gr.addColorStop(0.28, 'rgba(255,255,255,0.62)');
    gr.addColorStop(0.62, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    var t = new THREE.CanvasTexture(c); t.needsUpdate = true; return t;
  }
  /* 망토 캔버스 텍스처 — 천 결 + 금테(선택) */
  function _clothTex(baseHex, shadeHex, trimHex, trimOn) {
    var c = _cvs(256), g = c.getContext('2d');
    g.fillStyle = '#' + ('000000' + baseHex.toString(16)).slice(-6); g.fillRect(0, 0, 256, 256);
    var i;
    for (i = 0; i < 256; i += 2) {        // 세로 주름
      var a = 0.05 + 0.08 * Math.abs(Math.sin(i * 0.11)) + Math.random() * 0.04;
      g.fillStyle = 'rgba(0,0,0,' + a + ')'; g.fillRect(i, 0, 1.6, 256);
      g.fillStyle = 'rgba(255,255,255,' + (a * 0.30) + ')'; g.fillRect(i + 1, 0, 1, 256);
    }
    for (i = 0; i < 1200; i++) {
      g.fillStyle = 'rgba(' + (Math.random() < 0.5 ? '0,0,0' : '255,255,255') + ',' + (0.03 + Math.random() * 0.07) + ')';
      g.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 3, 1 + Math.random() * 2);
    }
    if (trimOn) {                           // 금테 — 아래·좌우 가장자리
      var gold = '#' + ('000000' + trimHex.toString(16)).slice(-6);
      g.strokeStyle = gold; g.lineWidth = 9; g.strokeRect(8, 8, 240, 240);
      g.strokeStyle = 'rgba(60,36,6,0.55)'; g.lineWidth = 2; g.strokeRect(15, 15, 226, 226);
      g.strokeStyle = 'rgba(255,236,170,0.8)'; g.lineWidth = 2.4; g.setLineDash([10, 7]); g.strokeRect(24, 24, 208, 208); g.setLineDash([]);
      for (i = 0; i < 8; i++) {             // 금 장식 못
        var px = 34 + i * 26.8, py = 232;
        g.fillStyle = gold; g.beginPath(); g.arc(px, py, 5, 0, 6.283); g.fill();
      }
    }
    var t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.needsUpdate = true; return t;
  }

  function _lib() {
    if (_L) return _L;
    var L = {};
    var tMetal = _metalTex(), tLeather = _leatherTex(), tWood = _woodTex(), tGlow = _softGlowTex();
    L.texGlow = tGlow;

    function std(o) { return new THREE.MeshStandardMaterial(o); }

    L.iron = std({ color: 0x15171b, metalness: 0.30, roughness: 0.58, bumpMap: tMetal, bumpScale: 0.0025 });
    L.darkIron = std({ color: 0x0a0c0f, metalness: 0.30, roughness: 0.62, bumpMap: tMetal, bumpScale: 0.003 });
    L.steel = std({ color: 0x8c96a2, metalness: 0.42, roughness: 0.40, bumpMap: tMetal, bumpScale: 0.0025 });
    L.rust = std({ color: 0x2a1c12, metalness: 0.35, roughness: 0.78, bumpMap: tMetal, bumpScale: 0.005 });
    L.gold = std({ color: 0x9a6c20, metalness: 0.72, roughness: 0.40, emissive: 0x201402, emissiveIntensity: 0.22, bumpMap: tMetal, bumpScale: 0.003 });
    L.goldDark = std({ color: 0x4a3310, metalness: 0.70, roughness: 0.48, emissive: 0x120c02, emissiveIntensity: 0.16, bumpMap: tMetal, bumpScale: 0.004 });
    L.brass = std({ color: 0x3d2f12, metalness: 0.55, roughness: 0.46, bumpMap: tMetal, bumpScale: 0.004 });
    L.leather = std({ color: 0x1a1008, metalness: 0.0, roughness: 0.90, bumpMap: tLeather, bumpScale: 0.008 });
    L.leatherDark = std({ color: 0x0e0905, metalness: 0.0, roughness: 0.92, bumpMap: tLeather, bumpScale: 0.008 });
    L.wood = std({ color: 0x1e1409, metalness: 0.0, roughness: 0.84, bumpMap: tWood, bumpScale: 0.008 });
    L.woodDark = std({ color: 0x150d06, metalness: 0.0, roughness: 0.86, bumpMap: tWood, bumpScale: 0.008 });
    L.horn = std({ color: 0x5e5645, metalness: 0.0, roughness: 0.62, bumpMap: tLeather, bumpScale: 0.005 });
    L.bone = std({ color: 0x655d4c, metalness: 0.0, roughness: 0.60, bumpMap: tLeather, bumpScale: 0.005 });
    L.cork = std({ color: 0x4a341c, metalness: 0.0, roughness: 0.92, bumpMap: tLeather, bumpScale: 0.010 });
    L.rope = std({ color: 0x221b10, metalness: 0.0, roughness: 0.90, bumpMap: tLeather, bumpScale: 0.008 });

    // 유리 · 포션 · 발광
    L.glass = new THREE.MeshPhysicalMaterial({ color: 0x7fb894, transparent: true, opacity: 0.14, roughness: 0.06, metalness: 0.0, clearcoat: 1.0, clearcoatRoughness: 0.06, depthWrite: false, side: THREE.DoubleSide });
    L.potionGreen = std({ color: 0x0a4014, emissive: 0x17a32c, emissiveIntensity: 0.62, roughness: 0.30, metalness: 0.0 });
    L.potionBubble = std({ color: 0x49b448, emissive: 0x36c03a, emissiveIntensity: 0.75, roughness: 0.2, metalness: 0.0 });
    L.lampLens = std({ color: 0xd9b24a, emissive: 0xd99a1e, emissiveIntensity: 1.5, roughness: 0.25, metalness: 0.0 });

    // 크리스탈 · 산성 거품
    L.ice = new THREE.MeshPhysicalMaterial({ color: 0x9fe4f0, transparent: true, opacity: 0.82, roughness: 0.08, metalness: 0.05, clearcoat: 1.0, clearcoatRoughness: 0.08, emissive: 0x1b6a86, emissiveIntensity: 0.42, flatShading: true, side: THREE.DoubleSide });
    L.iceCore = std({ color: 0xd6fbff, emissive: 0x58d8ff, emissiveIntensity: 0.9, roughness: 0.2, metalness: 0.0, flatShading: true });
    L.acidBubble = new THREE.MeshPhysicalMaterial({ color: 0x6ee0b8, transparent: true, opacity: 0.60, roughness: 0.05, metalness: 0.0, clearcoat: 1.0, clearcoatRoughness: 0.05, emissive: 0x1e9a78, emissiveIntensity: 0.85, depthWrite: false });

    // 보석 (금 슬라임)
    L.gemRed = new THREE.MeshPhysicalMaterial({ color: 0xd42a3c, roughness: 0.05, metalness: 0.1, clearcoat: 1.0, emissive: 0x6a0a12, emissiveIntensity: 0.8, flatShading: true });
    L.gemBlue = new THREE.MeshPhysicalMaterial({ color: 0x2f62e0, roughness: 0.05, metalness: 0.1, clearcoat: 1.0, emissive: 0x0c1e66, emissiveIntensity: 0.8, flatShading: true });
    L.gemGreen = new THREE.MeshPhysicalMaterial({ color: 0x2fd47a, roughness: 0.05, metalness: 0.1, clearcoat: 1.0, emissive: 0x0a5a2c, emissiveIntensity: 0.8, flatShading: true });
    L.gemPurple = new THREE.MeshPhysicalMaterial({ color: 0x9a44e0, roughness: 0.05, metalness: 0.1, clearcoat: 1.0, emissive: 0x32105a, emissiveIntensity: 0.8, flatShading: true });

    // 천 (망토)
    L.clothChief = std({ color: 0xffffff, map: _clothTex(0x24110c, 0x150908, 0x3a3020, false), roughness: 0.9, metalness: 0.0, side: THREE.DoubleSide });
    L.clothBoss = std({ color: 0xffffff, map: _clothTex(0x3a0b07, 0x1f0605, 0x8f6a22, true), roughness: 0.86, metalness: 0.0, side: THREE.DoubleSide });
    L.plume = std({ color: 0x4a1010, roughness: 0.86, metalness: 0.0 });

    // 발광 스프라이트 재질 (파츠별 별도 인스턴스)
    L.glowSprite = function (hex, opacity) {
      return new THREE.SpriteMaterial({ map: tGlow, color: hex, transparent: true, opacity: opacity != null ? opacity : 0.5, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending });
    };
    _L = L;
    return L;
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [3] 지오메트리 헬퍼
     ──────────────────────────────────────────────────────────────────────────── */
  function mesh(geo, mat, x, y, z, rx, ry, rz, sx, sy, sz) {
    var m = new THREE.Mesh(geo, mat);
    m.position.set(x || 0, y || 0, z || 0);
    if (rx || ry || rz) m.rotation.set(rx || 0, ry || 0, rz || 0);
    if (sx != null) m.scale.set(sx, sy != null ? sy : sx, sz != null ? sz : sx);
    m.castShadow = true; m.receiveShadow = true;
    return m;
  }
  function lathe(profile, seg) {
    var pts = profile.map(function (p) { return new THREE.Vector2(Math.max(0.00001, p[0]), p[1]); });
    return new THREE.LatheGeometry(pts, seg || 20);
  }
  function addGlowSprite(parent, hex, opacity, x, y, z, scale) {
    var L = _lib();
    var sp = new THREE.Sprite(L.glowSprite(hex, opacity));
    sp.position.set(x || 0, y || 0, z || 0); sp.scale.set(scale, scale, 1);
    sp.renderOrder = 6; sp.userData.kitbashGlow = true;
    parent.add(sp); return sp;
  }
  /* 베지어 곡선을 따라 휘어진 뿔 (로컬 +Y 에서 +X 로 bend) */
  function curvedHorn(r0, len, bend, mat, tipMat) {
    var g = new THREE.Group();
    var n = 5, i;
    function P(t) { return new THREE.Vector3(Math.sin(bend * t) * len * 0.62, len * t * (1 - 0.18 * t), 0); }
    // 단순 아크: 원호 (반지름 R = len / bend)
    var R = len / Math.max(0.05, bend);
    function arc(t) { var a = bend * t; return new THREE.Vector3(R * (1 - Math.cos(a)), R * Math.sin(a) * 0.92, 0); }
    for (i = 0; i < n; i++) {
      var a0 = bend * (i / n), a1 = bend * ((i + 1) / n);
      var p0 = arc(i / n), p1 = arc((i + 1) / n);
      var r0i = r0 * (1 - 0.80 * (i / n)), r1i = r0 * (1 - 0.80 * ((i + 1) / n));
      var seg = new THREE.CylinderGeometry(Math.max(0.001, r1i), r0i, p0.distanceTo(p1) * 1.06, 8);
      var dir = new THREE.Vector3().subVectors(p1, p0).normalize();
      var m = new THREE.Mesh(seg, mat);
      m.position.copy(p0).add(p1).multiplyScalar(0.5);
      m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
      m.castShadow = true; m.receiveShadow = true; g.add(m);
    }
    var tip = new THREE.Mesh(new THREE.ConeGeometry(Math.max(0.004, r0 * 0.20), r0 * 0.9, 8), tipMat || mat);
    var tp = arc(1.0), td = new THREE.Vector3(Math.sin(bend), Math.cos(bend), 0).normalize();
    tip.position.copy(tp).addScaledVector(td, r0 * 0.4);
    tip.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), td);
    tip.castShadow = true; g.add(tip);
    return g;
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [4] 소켓 · 마운트
     ──────────────────────────────────────────────────────────────────────────── */
  function _refs(rig) {
    if (!rig) return null;
    var root = rig.root || (rig.info && rig.info.root) || null;
    var bones = (rig.info && rig.info.bones) || rig.bones || null;
    if (!root || !bones) return null;
    return { root: root, bones: bones, info: rig.info || rig };
  }
  /* 본에 붙는 '레스트 모델 공간' 소켓 — 자식 좌표는 본 위치를 원점으로 한 모델 공간 좌표/단위 */
  function makeSocket(root, bone) {
    root.updateMatrixWorld(true);
    var rootInv = new THREE.Matrix4().copy(root.matrixWorld).invert();
    var bp = new THREE.Vector3().setFromMatrixPosition(bone.matrixWorld).applyMatrix4(rootInv);
    var desiredWorld = new THREE.Matrix4().multiplyMatrices(root.matrixWorld, new THREE.Matrix4().makeTranslation(bp.x, bp.y, bp.z));
    var local = new THREE.Matrix4().multiplyMatrices(new THREE.Matrix4().copy(bone.matrixWorld).invert(), desiredWorld);
    var socket = new THREE.Group(); socket.name = 'kitbashSocket:' + bone.name;
    local.decompose(socket.position, socket.quaternion, socket.scale);
    socket.userData.kitbashSocket = true;
    bone.add(socket);
    socket.updateMatrixWorld(true);
    return socket;
  }
  /* 손 소켓에 파츠를 장착: grip = 소켓 원점(본) 기준 파지점, posedDir/posedNormal = beast idle 포즈에서의 최종 축 */
  function mountHand(socket, hand, obj, o) {
    o = o || {};
    var grip = o.grip || [0, 0, 0];
    var yDir = new THREE.Vector3().fromArray(poseDir(hand, o.posedDir || [0, 1, 0])).normalize();
    var pivot = new THREE.Group(); pivot.name = 'kitbashMount:' + hand;
    pivot.position.set(grip[0], grip[1], grip[2]);
    if (o.posedNormal) {
      var zN = new THREE.Vector3().fromArray(poseDir(hand, o.posedNormal));
      zN.addScaledVector(yDir, -zN.dot(yDir));
      if (zN.lengthSq() < 1e-6) zN.set(0, 0, 1); zN.normalize();
      var xN = new THREE.Vector3().crossVectors(yDir, zN).normalize();
      var m = new THREE.Matrix4().makeBasis(xN, yDir, zN);
      pivot.quaternion.setFromRotationMatrix(m);
    } else {
      pivot.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), yDir);
    }
    if (o.roll) pivot.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), o.roll));
    if (o.extraEuler) pivot.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(o.extraEuler[0], o.extraEuler[1], o.extraEuler[2])));
    pivot.add(obj);
    socket.add(pivot);
    return pivot;
  }
  function addAt(socket, obj, rel) { obj.position.set(rel[0], rel[1], rel[2]); socket.add(obj); return obj; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }

  /* ────────────────────────────────────────────────────────────────────────────
     [5] 파츠 빌더 — 포션 · 주머니
     ──────────────────────────────────────────────────────────────────────────── */
  function buildPotionBottle(o) {
    o = o || {}; var s = o.scale || 1.0; var L = _lib();
    var g = new THREE.Group(); g.name = 'part_potion_bottle';
    // 유리 병 몸통 (원점 = 배 중심)
    var prof = [[0.000, -0.078], [0.030, -0.078], [0.048, -0.064], [0.056, -0.040], [0.053, -0.010], [0.037, 0.026], [0.025, 0.046], [0.021, 0.070], [0.024, 0.081], [0.028, 0.086], [0.021, 0.089], [0.018, 0.082]];
    var glass = mesh(lathe(prof, 22), L.glass, 0, 0, 0);
    glass.renderOrder = 8; glass.castShadow = false; g.add(glass);
    // 발광 액체 (수면 y = 0.014)
    var lq = [[0.000, -0.071], [0.027, -0.071], [0.044, -0.058], [0.051, -0.038], [0.048, -0.012], [0.034, 0.020], [0.000, 0.020]];
    g.add(mesh(lathe(lq, 20), L.potionGreen, 0, 0, 0));
    // 액체 속 기포
    [[0.022, -0.032, 0.014, 0.009], [-0.020, -0.020, 0.024, 0.007], [0.004, -0.052, 0.026, 0.008], [-0.014, -0.050, -0.022, 0.006], [0.026, -0.008, -0.020, 0.006]]
      .forEach(function (b) { g.add(mesh(new THREE.SphereGeometry(b[3], 8, 6), L.potionBubble, b[0], b[1], b[2])); });
    // 수면 하이라이트
    g.add(mesh(new THREE.CircleGeometry(0.030, 16), L.potionBubble, 0, 0.021, 0, -Math.PI / 2));
    // 코르크 마개 + 밧줄
    g.add(mesh(new THREE.CylinderGeometry(0.020, 0.023, 0.040, 12), L.cork, 0, 0.100, 0));
    g.add(mesh(new THREE.TorusGeometry(0.023, 0.005, 6, 14), L.rope, 0, 0.080, 0, Math.PI / 2));
    // 초록 발광 스프라이트
    addGlowSprite(g, 0x37d44c, 0.30, 0, -0.022, 0.0, 0.24);
    addGlowSprite(g, 0x2aa63e, 0.16, 0, -0.020, 0.0, 0.36);
    g.scale.setScalar(s);
    return g;
  }

  function buildMiniFlask(scale, withGlow) {
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_mini_flask';
    var s = scale || 0.62;
    var prof = [[0.000, -0.078], [0.030, -0.078], [0.048, -0.064], [0.056, -0.040], [0.053, -0.010], [0.037, 0.026], [0.025, 0.046], [0.021, 0.070], [0.024, 0.081], [0.028, 0.086], [0.021, 0.089], [0.018, 0.082]];
    var glass = mesh(lathe(prof, 16), L.glass, 0, 0, 0); glass.renderOrder = 7; glass.castShadow = false; g.add(glass);
    var lq = [[0.000, -0.071], [0.027, -0.071], [0.044, -0.058], [0.051, -0.038], [0.048, -0.012], [0.034, 0.010], [0.000, 0.010]];
    g.add(mesh(lathe(lq, 14), L.potionGreen, 0, 0, 0));
    g.add(mesh(new THREE.CylinderGeometry(0.020, 0.023, 0.040, 10), L.cork, 0, 0.100, 0));
    g.add(mesh(new THREE.TorusGeometry(0.023, 0.005, 6, 12), L.rope, 0, 0.080, 0, Math.PI / 2));
    if (withGlow) addGlowSprite(g, 0x5cff72, 0.42, 0, -0.02, 0, 0.26);
    g.scale.setScalar(s);
    return g;
  }

  function buildPouch() {
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_pouch';
    // 가죽 주머니 본체
    var body = mesh(new THREE.SphereGeometry(0.046, 12, 10), L.leather, 0, 0, 0, 0, 0, 0, 1.0, 1.12, 0.72);
    g.add(body);
    // 상단 조임목 + 끈
    g.add(mesh(new THREE.CylinderGeometry(0.024, 0.034, 0.022, 10), L.leatherDark, 0, 0.048, 0));
    g.add(mesh(new THREE.TorusGeometry(0.026, 0.006, 6, 12), L.rope, 0, 0.052, 0, Math.PI / 2));
    // 덮개 (플랩)
    g.add(mesh(new THREE.SphereGeometry(0.049, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.42), L.leatherDark, 0, 0.022, 0.004, 0.25, 0, 0, 1.0, 0.95, 0.76));
    // 금속 버클
    g.add(mesh(new THREE.TorusGeometry(0.011, 0.004, 6, 10), L.brass, 0, 0.012, 0.040, 0.1));
    return g;
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [6] 파츠 빌더 — 방어구 (견갑 · 투구 · 왕관 · 망토)
     ──────────────────────────────────────────────────────────────────────────── */
  function buildPauldron(side, o) {
    // side: +1 = 캐릭터 왼쪽(+X, 화면 오른쪽), -1 = 오른쪽(-X). 원점 = 어깨 돔 바닥 중심
    o = o || {}; var s = o.scale || 1.0; var L = _lib();
    var g = new THREE.Group(); g.name = 'part_pauldron';
    var plateMat = o.gold ? L.goldDark : L.iron;
    var lameMat = o.gold ? L.gold : L.darkIron;
    var trimMat = o.gold ? L.gold : L.brass;
    // 메인 견갑 판 (위 반구 껍질 — 납작하게)
    g.add(mesh(new THREE.SphereGeometry(1, 18, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), plateMat, 0, 0, 0, 0, 0, 0, 0.094 * s, 0.048 * s, 0.104 * s));
    // 아래 겹판 (lame)
    g.add(mesh(new THREE.SphereGeometry(1, 18, 8, 0, Math.PI * 2, Math.PI * 0.34, Math.PI * 0.26), lameMat, 0, -0.010 * s, 0, 0, 0, 0, 0.102 * s, 0.062 * s, 0.112 * s));
    // 테두리 링
    g.add(mesh(new THREE.TorusGeometry(0.096 * s, 0.011 * s, 8, 26), lameMat, 0, -0.006 * s, 0, Math.PI / 2, 0, 0, 1.0, 1.0, 1.10));
    // 어깨 위 겹쳐진 작은 판 + 테두리 금장
    g.add(mesh(new THREE.SphereGeometry(1, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), o.gold ? L.gold : L.darkIron, 0.006 * side * s, 0.014 * s, 0, 0, 0, 0, 0.062 * s, 0.036 * s, 0.072 * s));
    g.add(mesh(new THREE.TorusGeometry(0.060 * s, 0.006 * s, 6, 20), trimMat, 0.006 * side * s, 0.014 * s, 0, Math.PI / 2, 0, 0, 1.0, 1.0, 1.16));
    // 견갑 가시 2개 (어깨 바깥쪽 위로)
    var spikeMat = o.gold ? L.gold : L.steel;
    g.add(mesh(new THREE.ConeGeometry(0.015 * s, 0.056 * s, 7), spikeMat, 0.050 * side * s, 0.040 * s, 0.004 * s, 0.08, 0, -0.92 * side));
    g.add(mesh(new THREE.ConeGeometry(0.012 * s, 0.040 * s, 7), spikeMat, 0.054 * side * s, 0.030 * s, -0.034 * s, -0.42, 0, -0.96 * side));
    // 장식 못 (앞쪽 테두리)
    for (var i = 0; i < 4; i++) {
      var a = -0.72 + i * 0.48;
      g.add(mesh(new THREE.SphereGeometry(0.008 * s, 6, 5), trimMat, Math.sin(a) * 0.088 * s * side, 0.010 * s, Math.cos(a) * 0.098 * s));
    }
    // 바깥쪽으로 기울어 어깨에 얹힘
    g.rotation.set(0.24, 0, -0.64 * side);
    return g;
  }

  function buildCrown(o) {
    // 원점 = 머리띠 밑면 중심, +Y 위
    o = o || {}; var r = o.radius || 0.086, bh = o.bandH || 0.072, n = o.spikes || 7, sh = o.spikeH || 0.115;
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_crown';
    // 머리띠 (열린 원통 2겹)
    g.add(mesh(new THREE.CylinderGeometry(r * 1.03, r * 0.93, bh, 24, 1, true), L.gold, 0, bh / 2, 0));
    g.add(mesh(new THREE.CylinderGeometry(r * 0.93, r * 0.88, bh * 0.94, 24, 1, true), L.goldDark, 0, bh / 2, 0));
    // 윗·아래 테두리 링
    g.add(mesh(new THREE.TorusGeometry(r * 1.02, r * 0.085, 8, 24), L.gold, 0, bh, 0, Math.PI / 2));
    g.add(mesh(new THREE.TorusGeometry(r * 0.95, r * 0.075, 8, 24), L.goldDark, 0, 0.004, 0, Math.PI / 2));
    // 띠 중앙 장식
    g.add(mesh(new THREE.TorusGeometry(r * 1.0, r * 0.05, 6, 24), L.goldDark, 0, bh * 0.5, 0, Math.PI / 2));
    // 가시들 (앞면(+Z) 중앙에 큰 가시)
    for (var i = 0; i < n; i++) {
      var a = (i / n) * Math.PI * 2 + Math.PI / 2;       // i=0 → +Z(정면)
      var front = Math.abs(i === 0 ? 1 : (i === n ? 1 : 0));
      var h = sh * (i === 0 ? 1.32 : 0.86 + 0.18 * Math.cos(a - Math.PI / 2));
      var x = Math.cos(a) * r * 0.98, z = Math.sin(a) * r * 0.98;
      g.add(mesh(new THREE.ConeGeometry(r * 0.26, h, 6), L.gold, x, bh - 0.006 + h * 0.5, z, 0, -a + Math.PI / 2, 0));
      g.add(mesh(new THREE.SphereGeometry(r * 0.13, 7, 5), L.gold, x, bh - 0.006 + h, z));
    }
    // 앞면 보석
    g.add(mesh(new THREE.OctahedronGeometry(r * 0.30, 0), L.gemRed, 0, bh * 0.52, r * 1.04, 0, 0, 0, 0.8, 1.15, 0.6));
    g.add(mesh(new THREE.TorusGeometry(r * 0.36, r * 0.07, 6, 12), L.goldDark, 0, bh * 0.52, r * 1.00));
    return g;
  }

  function buildGoblinChiefHelmet() {
    // 고블린 족장 — 뿔 달린 철제 투구/가죽 모자 (원점 = Head 본 (0.090, 0.825, 0.078))
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_helmet_chief_goblin';
    var cx = 0.002, cy = 0.075, cz = 0.037;             // 돔 중심 (소켓 로컬)
    // 철제 돔
    g.add(mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.52), L.iron, cx, cy, cz, 0, 0, 0, 0.098, 0.084, 0.108));
    // 가죽 상단 덮개
    g.add(mesh(new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.30), L.leatherDark, cx, cy + 0.050, cz, 0, 0, 0, 0.072, 0.048, 0.080));
    // 챙 (테두리 링) + 이마 철띠
    g.add(mesh(new THREE.TorusGeometry(0.100, 0.014, 8, 28), L.darkIron, cx, cy + 0.003, cz, Math.PI / 2, 0, 0, 1.0, 1.0, 1.09));
    g.add(mesh(new THREE.CylinderGeometry(0.097, 0.100, 0.030, 24, 1, true), L.darkIron, cx, cy + 0.016, cz, 0, 0, 0, 1.0, 1.0, 1.08));
    // 코 가리개 (내진)
    g.add(mesh(new THREE.BoxGeometry(0.024, 0.082, 0.014), L.darkIron, cx, cy - 0.030, cz + 0.106, 0.14, 0, 0));
    // 좌우 뿔 (투구 위쪽 → 바깥 위로 굽음)
    var hR = curvedHorn(0.026, 0.185, 1.05, L.horn); hR.position.set(cx + 0.052, cy + 0.070, cz + 0.004); hR.rotation.set(0.06, 0, -0.30);
    var hL = curvedHorn(0.026, 0.185, 1.05, L.horn); hL.scale.x = -1; hL.position.set(cx - 0.052, cy + 0.070, cz + 0.004); hL.rotation.set(0.06, 0, 0.30);
    g.add(hR); g.add(hL);
    // 뿔 뿌리 철제 소켓
    g.add(mesh(new THREE.TorusGeometry(0.028, 0.008, 6, 12), L.darkIron, cx + 0.054, cy + 0.074, cz + 0.004, Math.PI / 2, 0, -0.5));
    g.add(mesh(new THREE.TorusGeometry(0.028, 0.008, 6, 12), L.darkIron, cx - 0.054, cy + 0.074, cz + 0.004, Math.PI / 2, 0, 0.5));
    // 이마·챙 장식 못
    for (var i = 0; i < 7; i++) {
      var a = -0.85 + i * 0.283;
      g.add(mesh(new THREE.SphereGeometry(0.0085, 6, 5), L.steel, cx + Math.sin(a) * 0.099, cy + 0.004, cz + Math.cos(a) * 0.107));
    }
    return g;
  }

  function buildMiningHelmet() {
    // 광산 코볼트 — 가죽/철 광산 안전모 + 이마 랜턴 (원점 = Head 본 (0.032, 0.796, 0.275))
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_helmet_mine_kobalt';
    var cx = -0.006, cy = 0.059, cz = 0.030;
    // 돔 (철제) + 가죽 밴드
    g.add(mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.52), L.iron, cx, cy, cz, 0, 0, 0, 0.092, 0.074, 0.098));
    g.add(mesh(new THREE.CylinderGeometry(0.092, 0.094, 0.030, 24, 1, true), L.leather, cx, cy + 0.006, cz, 0, 0, 0, 1.0, 1.0, 1.06));
    g.add(mesh(new THREE.TorusGeometry(0.092, 0.012, 8, 24), L.darkIron, cx, cy - 0.008, cz, Math.PI / 2, 0, 0, 1.0, 1.0, 1.06));
    // 앞 챙 (부분 원판)
    g.add(mesh(new THREE.CylinderGeometry(0.098, 0.106, 0.013, 20, 1, false, -0.95, 1.9), L.leatherDark, cx, cy - 0.014, cz + 0.010, 0.06, 0, 0, 1.0, 1.0, 1.10));
    // 이마 랜턴 하우징
    g.add(mesh(new THREE.CylinderGeometry(0.027, 0.031, 0.040, 14), L.darkIron, cx, cy + 0.012, cz + 0.098, Math.PI / 2, 0, 0));
    g.add(mesh(new THREE.TorusGeometry(0.030, 0.006, 6, 14), L.brass, cx, cy + 0.012, cz + 0.118));
    // 랜탄 렌즈 (따뜻한 노란 불빛)
    g.add(mesh(new THREE.SphereGeometry(0.026, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), L.lampLens, cx, cy + 0.012, cz + 0.116, Math.PI / 2, 0, 0, 1.0, 0.62, 1.0));
    // 렌즈 보호 철창 (상자)
    g.add(mesh(new THREE.BoxGeometry(0.006, 0.052, 0.007), L.darkIron, cx, cy + 0.012, cz + 0.140));
    g.add(mesh(new THREE.BoxGeometry(0.052, 0.006, 0.007), L.darkIron, cx, cy + 0.012, cz + 0.140));
    // 브래킷 (돔-랜턴 연결)
    g.add(mesh(new THREE.BoxGeometry(0.030, 0.018, 0.040), L.darkIron, cx, cy + 0.040, cz + 0.064));
    // 따뜻한 노란 발광 스프라이트 (이마 한정 — 눈을 가리지 않게 작게)
    addGlowSprite(g, 0xffb838, 0.42, cx, cy + 0.012, cz + 0.150, 0.18);
    addGlowSprite(g, 0xff9a18, 0.16, cx, cy + 0.012, cz + 0.150, 0.26);
    // 리벳
    for (var i = 0; i < 5; i++) {
      var a = -0.7 + i * 0.35;
      g.add(mesh(new THREE.SphereGeometry(0.0075, 6, 5), L.brass, cx + Math.sin(a) * 0.089, cy + 0.002, cz + Math.cos(a) * 0.098));
    }
    return g;
  }

  function buildEliteHelmet() {
    // 정예 코볼트 — 철제 투구 + 깃(plume) (원점 = Head 본 (0.032, 0.796, 0.275))
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_helmet_elite_kobalt';
    var cx = -0.006, cy = 0.059, cz = 0.030;
    g.add(mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.52), L.iron, cx, cy, cz, 0, 0, 0, 0.096, 0.082, 0.102));
    g.add(mesh(new THREE.CylinderGeometry(0.096, 0.099, 0.034, 24, 1, true), L.darkIron, cx, cy + 0.010, cz, 0, 0, 0, 1.0, 1.0, 1.06));
    g.add(mesh(new THREE.TorusGeometry(0.095, 0.012, 8, 24), L.darkIron, cx, cy - 0.006, cz, Math.PI / 2, 0, 0, 1.0, 1.0, 1.06));
    g.add(mesh(new THREE.TorusGeometry(0.094, 0.009, 8, 24), L.goldDark, cx, cy + 0.028, cz, Math.PI / 2, 0, 0, 1.0, 1.0, 1.06));
    // 내진 (코 가리개)
    g.add(mesh(new THREE.BoxGeometry(0.022, 0.088, 0.014), L.darkIron, cx, cy - 0.034, cz + 0.100, 0.16, 0, 0));
    // 볼 가리개 (좌우)
    g.add(mesh(new THREE.BoxGeometry(0.014, 0.072, 0.070), L.darkIron, cx + 0.088, cy - 0.028, cz + 0.040, 0.1, 0, 0.10));
    g.add(mesh(new THREE.BoxGeometry(0.014, 0.072, 0.070), L.darkIron, cx - 0.088, cy - 0.028, cz + 0.040, 0.1, 0, -0.10));
    // 정수리 철제 벼슬 (앞뒤 아크)
    g.add(mesh(new THREE.TorusGeometry(0.092, 0.011, 6, 20, Math.PI), L.steel, cx, cy + 0.042, cz, 0, Math.PI / 2, 0, 1.0, 1.0, 1.0));
    // 붉은 깃 (벼슬 위 — 뒤로 넘어가는 깃털 다발)
    var up = cy + 0.042, n = 6;
    for (var i = 0; i < n; i++) {
      var t = i / (n - 1);                         // 0 = 앞 → 1 = 뒤
      var ang = -0.55 + t * 1.35;                  // 아크 각
      var px = cx, py = up + Math.cos(ang) * 0.094, pz = cz + Math.sin(ang) * 0.094;
      var fh = 0.060 + 0.045 * Math.sin(t * Math.PI);
      g.add(mesh(new THREE.ConeGeometry(0.022, fh, 7), L.plume, px, py + 0.016, pz + 0.004, 0.32 + t * 0.55, 0, 0));
    }
    // 옆 뿔 (짧은 강철 뿔) — 투구 양옆에서 위로
    var hr = curvedHorn(0.019, 0.105, 0.95, L.steel, L.steel); hr.position.set(cx + 0.074, cy + 0.046, cz - 0.014); hr.rotation.set(0, 0, -0.42);
    var hl = curvedHorn(0.019, 0.105, 0.95, L.steel, L.steel); hl.scale.x = -1; hl.position.set(cx - 0.074, cy + 0.046, cz - 0.014); hl.rotation.set(0, 0, 0.42);
    g.add(hr); g.add(hl);
    return g;
  }

  /* 망토 — 위(어깨)에서 아래로 늘어지고 뒤로 휘는 그리드 (원점 = 어깨 목덜미 상단 중앙) */
  function buildCape(o) {
    o = o || {}; var L = _lib();
    var wTop = o.widthTop || 0.42, wBot = o.widthBot || 0.50, H = o.height || 0.45;
    var nx = 14, ny = 18, pos = [], uv = [], idx = [];
    for (var j = 0; j <= ny; j++) {
      var v = j / ny;
      for (var i = 0; i <= nx; i++) {
        var u = i / nx, uc = u - 0.5;
        var w = wTop + (wBot - wTop) * Math.pow(v, 0.85);
        var x = uc * w;
        var y = -v * H;
        // 밑단 너덜너덜 (노치)
        var notch = (o.notch || 0.07) * (0.35 + 0.65 * Math.abs(Math.sin(i * 1.7 + 0.6))) * Math.pow(v, 5);
        y += notch;
        // 뒤로 휘는 곡선 + 아래로 갈수록 더 젖혀짐
        var z = -(o.curve != null ? o.curve : 0.07) * Math.sin(v * Math.PI * 0.62) - (o.flareZ || 0.10) * v * v;
        // 옆쪽 말림 (어깨를 감싸듯 살짝 앞으로)
        z += 0.05 * uc * uc * (1 - v * 0.6);
        pos.push(x, y, z); uv.push(u, 1 - v);
      }
    }
    for (j = 0; j < ny; j++) for (i = 0; i < nx; i++) {
      var a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
    var geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx); geo.computeVertexNormals();
    var m = new THREE.Mesh(geo, o.material || L.clothChief);
    m.name = 'part_cape'; m.castShadow = true; m.receiveShadow = true;
    var g = new THREE.Group(); g.name = 'part_cape_group'; g.add(m);
    return g;
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [7] 파츠 빌더 — 무기류
     ──────────────────────────────────────────────────────────────────────────── */
  function buildCleaver(o) {
    // 홉고블린용 대형 철제 도끼/클리버. 원점 = 파지점(손), 손잡이는 +Y, 날은 +X.
    o = o || {}; var L = _lib(); var g = new THREE.Group(); g.name = 'part_cleaver';
    var len = o.handleLen || 0.62, top = len * 0.52, bot = -len * 0.48;
    // 자루
    g.add(mesh(new THREE.CylinderGeometry(0.016, 0.020, len, 10), L.woodDark, 0, (top + bot) / 2, 0));
    // 손잡이 감개 (가죽)
    [-0.05, 0.0, 0.05].forEach(function (y) { g.add(mesh(new THREE.TorusGeometry(0.021, 0.008, 6, 12), L.leather, 0, y, 0, Math.PI / 2)); });
    // 자루 끝 장식
    g.add(mesh(new THREE.SphereGeometry(0.026, 10, 8), L.darkIron, 0, bot - 0.006, 0));
    g.add(mesh(new THREE.ConeGeometry(0.019, 0.042, 8), L.steel, 0, bot - 0.048, 0, Math.PI));
    // 철제 칼라 (도끼머리 결속)
    var by = top - 0.165;
    g.add(mesh(new THREE.CylinderGeometry(0.028, 0.024, 0.105, 10), L.darkIron, 0, by, 0));
    g.add(mesh(new THREE.TorusGeometry(0.029, 0.006, 6, 12), L.steel, 0, by + 0.048, 0, Math.PI / 2));
    g.add(mesh(new THREE.TorusGeometry(0.029, 0.006, 6, 12), L.steel, 0, by - 0.048, 0, Math.PI / 2));
    // 클리버 날 (Extrude, XY 평면 · 두께 Z) — 곡선 절삭날 + 수염형 뒷날
    var sh = new THREE.Shape();
    sh.moveTo(-0.016, 0.100); sh.lineTo(0.040, 0.124); sh.quadraticCurveTo(0.100, 0.126, 0.140, 0.094);
    sh.quadraticCurveTo(0.158, 0.020, 0.142, -0.060); sh.quadraticCurveTo(0.112, -0.126, 0.052, -0.118);
    sh.quadraticCurveTo(0.016, -0.090, -0.016, -0.078); sh.closePath();
    var bg = new THREE.ExtrudeGeometry(sh, { depth: 0.028, bevelEnabled: true, bevelThickness: 0.007, bevelSize: 0.007, bevelSegments: 1, steps: 1 });
    bg.translate(0, 0, -0.014);
    g.add(mesh(bg, L.iron, 0, by, 0));
    // 밝은 절삭날 띠
    g.add(mesh(new THREE.BoxGeometry(0.020, 0.182, 0.034), L.steel, 0.148, by + 0.004, 0));
    // 뒤쪽 스파이크
    g.add(mesh(new THREE.ConeGeometry(0.020, 0.072, 7), L.steel, -0.048, by + 0.030, 0, 0, 0, Math.PI / 2 + 0.22));
    // 날 리벳
    [0.038, 0.078].forEach(function (x) { g.add(mesh(new THREE.SphereGeometry(0.009, 6, 5), L.steel, x, by + 0.078, 0.018)); g.add(mesh(new THREE.SphereGeometry(0.009, 6, 5), L.steel, x, by + 0.078, -0.018)); });
    // 가죽 끈 (자루 → 칼라)
    g.add(mesh(new THREE.TorusGeometry(0.032, 0.007, 6, 12), L.leatherDark, 0, by - 0.075, 0, Math.PI / 2));
    if (o.hook) g.add(mesh(new THREE.ConeGeometry(0.016, 0.060, 6), L.steel, -0.048, by - 0.062, 0, 0, 0, Math.PI / 2 - 0.45));
    return g;
  }

  function buildBattleAxe(o) {
    // 고블린 대족장용 대형 장식 전투도끼 (양날 + 금장). 원점 = 파지점.
    o = o || {}; var L = _lib(); var g = new THREE.Group(); g.name = 'part_battle_axe';
    var len = o.handleLen || 0.74, top = len * 0.52, bot = -len * 0.48;
    g.add(mesh(new THREE.CylinderGeometry(0.019, 0.025, len, 12), L.woodDark, 0, (top + bot) / 2, 0));
    [-0.07, -0.02, 0.03, 0.08].forEach(function (y) { g.add(mesh(new THREE.TorusGeometry(0.026, 0.008, 6, 12), L.leather, 0, y, 0, Math.PI / 2)); });
    g.add(mesh(new THREE.SphereGeometry(0.032, 10, 8), L.goldDark, 0, bot - 0.010, 0));
    g.add(mesh(new THREE.ConeGeometry(0.022, 0.052, 8), L.gold, 0, bot - 0.058, 0, Math.PI));
    // 금장 칼라
    var by = top - 0.195;
    g.add(mesh(new THREE.CylinderGeometry(0.034, 0.029, 0.120, 12), L.goldDark, 0, by, 0));
    g.add(mesh(new THREE.TorusGeometry(0.035, 0.008, 6, 14), L.gold, 0, by + 0.055, 0, Math.PI / 2));
    g.add(mesh(new THREE.TorusGeometry(0.035, 0.008, 6, 14), L.gold, 0, by - 0.055, 0, Math.PI / 2));
    // 양날 도끼날 (좌우 대칭 · 한쪽 날 반폭 0.262 native → head 그룹 x 0.84 스케일로 0.22)
    var head = new THREE.Group(); head.name = 'axe_head';
    var sh = new THREE.Shape();
    sh.moveTo(-0.026, 0.105);
    sh.lineTo(0.085, 0.140); sh.quadraticCurveTo(0.185, 0.132, 0.232, 0.076);
    sh.quadraticCurveTo(0.262, 0.0, 0.232, -0.076); sh.quadraticCurveTo(0.185, -0.132, 0.085, -0.140);
    sh.lineTo(0.026, -0.105);
    sh.lineTo(-0.026, -0.105);
    sh.lineTo(-0.085, -0.140); sh.quadraticCurveTo(-0.185, -0.132, -0.232, -0.076);
    sh.quadraticCurveTo(-0.262, 0.0, -0.232, 0.076); sh.quadraticCurveTo(-0.185, 0.132, -0.085, 0.140);
    sh.lineTo(-0.026, 0.105); sh.closePath();
    var bg = new THREE.ExtrudeGeometry(sh, { depth: 0.032, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 1, steps: 1 });
    bg.translate(0, 0, -0.016);
    head.add(mesh(bg, L.iron, 0, by, 0));
    // 금장 중앙 띠 + 보스
    head.add(mesh(new THREE.BoxGeometry(0.40, 0.044, 0.042), L.goldDark, 0, by, 0));
    head.add(mesh(new THREE.CylinderGeometry(0.056, 0.056, 0.050, 16), L.gold, 0, by, 0, Math.PI / 2));
    head.add(mesh(new THREE.TorusGeometry(0.056, 0.010, 6, 18), L.goldDark, 0, by, 0.026));
    // 밝은 절삭날 (양쪽)
    head.add(mesh(new THREE.BoxGeometry(0.020, 0.215, 0.038), L.steel, 0.246, by, 0));
    head.add(mesh(new THREE.BoxGeometry(0.020, 0.215, 0.038), L.steel, -0.246, by, 0));
    // 보석 장식 (앞뒤 중앙 · 날 상단)
    head.add(mesh(new THREE.OctahedronGeometry(0.026, 0), L.gemRed, 0, by, 0.046, 0, 0, 0, 0.85, 1.1, 0.5));
    head.add(mesh(new THREE.OctahedronGeometry(0.026, 0), L.gemRed, 0, by, -0.046, 0, 0, 0, 0.85, 1.1, 0.5));
    head.add(mesh(new THREE.OctahedronGeometry(0.018, 0), L.gemRed, 0.155, by + 0.082, 0.028));
    head.add(mesh(new THREE.OctahedronGeometry(0.018, 0), L.gemRed, -0.155, by + 0.082, 0.028));
    // 장식 못
    [0.115, 0.175].forEach(function (x) {
      head.add(mesh(new THREE.SphereGeometry(0.009, 6, 5), L.gold, x, by + 0.098, 0.026)); head.add(mesh(new THREE.SphereGeometry(0.009, 6, 5), L.gold, x, by - 0.098, 0.026));
      head.add(mesh(new THREE.SphereGeometry(0.009, 6, 5), L.gold, -x, by + 0.098, 0.026)); head.add(mesh(new THREE.SphereGeometry(0.009, 6, 5), L.gold, -x, by - 0.098, 0.026));
    });
    // 정수리 가시
    head.add(mesh(new THREE.ConeGeometry(0.027, 0.110, 7), L.steel, 0, top + 0.028, 0));
    head.add(mesh(new THREE.SphereGeometry(0.022, 8, 6), L.gold, 0, top - 0.020, 0));
    head.scale.x = 0.78;
    g.add(head);
    return g;
  }

  function buildSpear(o) {
    // 족장 장창. 원점 = 파지점, +Y 끝에 잎사귀 창날.
    o = o || {}; var L = _lib(); var g = new THREE.Group(); g.name = 'part_spear';
    var len = o.length || 0.98, top = len * 0.60, bot = -len * 0.40;
    var r = o.radius || 0.016;
    g.add(mesh(new THREE.CylinderGeometry(r * 0.9, r * 1.05, len, 10), L.wood, 0, (top + bot) / 2, 0));
    g.add(mesh(new THREE.TorusGeometry(r * 1.5, 0.008, 6, 12), L.leatherDark, 0, 0.0, 0, Math.PI / 2));
    g.add(mesh(new THREE.TorusGeometry(r * 1.5, 0.008, 6, 12), L.leatherDark, 0, 0.06, 0, Math.PI / 2));
    g.add(mesh(new THREE.TorusGeometry(r * 1.5, 0.008, 6, 12), L.leatherDark, 0, -0.06, 0, Math.PI / 2));
    // 자루 끝 철제 페룰
    g.add(mesh(new THREE.ConeGeometry(r * 1.1, 0.07, 8), L.darkIron, 0, bot - 0.035, 0, Math.PI));
    g.add(mesh(new THREE.CylinderGeometry(r * 1.25, r * 1.15, 0.06, 8), L.darkIron, 0, bot + 0.02, 0));
    // 창날 소켓 (칼라)
    g.add(mesh(new THREE.CylinderGeometry(r * 1.35, r * 1.1, 0.09, 10), L.steel, 0, top - 0.02, 0));
    g.add(mesh(new THREE.TorusGeometry(r * 1.4, 0.008, 6, 12), L.goldDark, 0, top + 0.03, 0, Math.PI / 2));
    // 잎사귀 창날 — 4면 다이아 단면 (Z 로 납작)
    var bladeLen = o.bladeLen || 0.20;
    var tip = mesh(new THREE.ConeGeometry(0.042, bladeLen, 4, 1), L.steel, 0, top + 0.045 + bladeLen * 0.5, 0, 0, Math.PI / 4, 0, 1.0, 1.0, 0.34);
    g.add(tip);
    g.add(mesh(new THREE.ConeGeometry(0.024, bladeLen * 0.72, 4, 1), L.steel, 0, top + 0.045 - bladeLen * 0.36, 0, Math.PI, Math.PI / 4, 0, 1.0, 1.0, 0.34));
    if (o.tassel) {                            // 붉은 술 (창날 아래)
      for (var i = 0; i < 5; i++) {
        var a = i / 5 * Math.PI * 2;
        g.add(mesh(new THREE.ConeGeometry(0.016, 0.11, 5), L.plume, Math.cos(a) * 0.024, top + 0.005, Math.sin(a) * 0.024, 0.35 * Math.sin(a), 0, -0.35 * Math.cos(a)));
      }
      g.add(mesh(new THREE.TorusGeometry(0.022, 0.007, 6, 12), L.gold, 0, top + 0.045, 0, Math.PI / 2));
    }
    return g;
  }

  function buildHalberd(o) {
    // 정예 코볼트 — 할버드/장창. 원점 = 파지점, +Y 위.
    o = o || {}; var L = _lib(); var g = new THREE.Group(); g.name = 'part_halberd';
    var len = o.length || 1.08, top = len * 0.62, bot = -len * 0.38;
    g.add(mesh(new THREE.CylinderGeometry(0.014, 0.017, len, 10), L.woodDark, 0, (top + bot) / 2, 0));
    g.add(mesh(new THREE.ConeGeometry(0.020, 0.08, 8), L.steel, 0, bot - 0.040, 0, Math.PI));
    g.add(mesh(new THREE.CylinderGeometry(0.022, 0.019, 0.09, 8), L.darkIron, 0, bot + 0.03, 0));
    [-0.05, 0.0, 0.05].forEach(function (y) { g.add(mesh(new THREE.TorusGeometry(0.020, 0.007, 6, 12), L.leather, 0, y, 0, Math.PI / 2)); });
    // 창날
    g.add(mesh(new THREE.CylinderGeometry(0.024, 0.018, 0.14, 10), L.darkIron, 0, top - 0.04, 0));
    g.add(mesh(new THREE.ConeGeometry(0.043, 0.26, 4, 1), L.steel, 0, top + 0.03 + 0.13, 0, 0, Math.PI / 4, 0, 1.0, 1.0, 0.32));
    g.add(mesh(new THREE.ConeGeometry(0.043, 0.10, 4, 1), L.steel, 0, top + 0.03 - 0.05, 0, Math.PI, Math.PI / 4, 0, 1.0, 1.0, 0.32));
    // 도끼날 (한쪽 +X)
    var sh = new THREE.Shape();
    sh.moveTo(0.0, 0.085); sh.lineTo(0.130, 0.115); sh.lineTo(0.150, 0.020); sh.lineTo(0.140, -0.085); sh.lineTo(0.060, -0.070); sh.lineTo(0.0, -0.060); sh.closePath();
    var bg = new THREE.ExtrudeGeometry(sh, { depth: 0.024, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 1, steps: 1 });
    bg.translate(0, 0, -0.012);
    g.add(mesh(bg, L.iron, 0, top - 0.165, 0));
    g.add(mesh(new THREE.BoxGeometry(0.018, 0.190, 0.030), L.steel, 0.152, top - 0.160, 0));
    // 뒤쪽 갈고리
    g.add(mesh(new THREE.ConeGeometry(0.018, 0.080, 6), L.steel, -0.060, top - 0.150, 0, 0, 0, Math.PI / 2 + 0.55));
    g.add(mesh(new THREE.SphereGeometry(0.016, 8, 6), L.goldDark, 0, top - 0.165, 0.022));
    return g;
  }

  function buildPickaxe(o) {
    // 광산 코볼트 — 광산 곡괭이. 원점 = 파지점, +Y 위.
    o = o || {}; var L = _lib(); var g = new THREE.Group(); g.name = 'part_pickaxe';
    var len = o.length || 0.52, top = len * 0.50, bot = -len * 0.50;
    g.add(mesh(new THREE.CylinderGeometry(0.014, 0.018, len, 10), L.wood, 0, (top + bot) / 2, 0));
    [-0.04, 0.0, 0.04].forEach(function (y) { g.add(mesh(new THREE.TorusGeometry(0.019, 0.007, 6, 12), L.leatherDark, 0, y, 0, Math.PI / 2)); });
    // 자루 상단 칼라 (곡괭이 머리 결속)
    g.add(mesh(new THREE.CylinderGeometry(0.024, 0.020, 0.080, 10), L.darkIron, 0, top + 0.010, 0));
    g.add(mesh(new THREE.TorusGeometry(0.024, 0.006, 6, 12), L.steel, 0, top + 0.046, 0, Math.PI / 2));
    g.add(mesh(new THREE.TorusGeometry(0.024, 0.006, 6, 12), L.steel, 0, top - 0.026, 0, Math.PI / 2));
    // 곡괭이 머리 — 위(+Y) 기준 좌우 대칭 원호 (양 끝이 뾰족하게 아래로)
    var R = 0.125, arc = 2.0;
    var cy = top + 0.012 - R * Math.cos(arc / 2);
    var tg = new THREE.TorusGeometry(R, 0.019, 6, 18, arc);
    g.add(mesh(tg, L.steel, 0, cy, 0, 0, 0, Math.PI / 2 - arc / 2, 1.0, 1.0, 0.62));
    // 양쪽 끝 뾰족 콘 (원호 접선 방향)
    [1, -1].forEach(function (sgn) {
      var a = Math.PI / 2 + sgn * arc / 2;
      var px = Math.cos(a) * R, py = cy + Math.sin(a) * R;
      var tx = -Math.sin(a) * sgn, ty = Math.cos(a) * sgn;     // 원호 끝의 접선 방향 (바깥쪽)
      var dir = new THREE.Vector3(tx, ty, 0).normalize();
      var tip = mesh(new THREE.ConeGeometry(0.018, 0.070, 7), L.steel, px + dir.x * 0.028, py + dir.y * 0.028, 0);
      tip.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
      g.add(tip);
    });
    // 중앙 볼트 장식
    g.add(mesh(new THREE.SphereGeometry(0.016, 8, 6), L.goldDark, 0, top + 0.030, 0.022));
    g.add(mesh(new THREE.SphereGeometry(0.016, 8, 6), L.goldDark, 0, top + 0.030, -0.022));
    return g;
  }

  function buildRoundShield(o) {
    // 족장 원형 방패 (나무 면 + 철테 + 보스). 원점 = 방패 중심, 앞면 법선 +Z, XY 평면.
    o = o || {}; var L = _lib(); var g = new THREE.Group(); g.name = 'part_round_shield';
    var R = o.radius || 0.165;
    // 나무 면
    g.add(mesh(new THREE.CylinderGeometry(R, R * 0.94, 0.030, 26), L.wood, 0, 0, 0, Math.PI / 2));
    // 철제 테두리
    g.add(mesh(new THREE.TorusGeometry(R * 1.0, R * 0.10, 8, 30), L.darkIron, 0, 0, 0.002));
    g.add(mesh(new THREE.TorusGeometry(R * 0.90, R * 0.035, 6, 30), L.brass, 0, 0, 0.016));
    // 중앙 철 보스 (돔)
    g.add(mesh(new THREE.SphereGeometry(R * 0.34, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), L.iron, 0, 0, 0.012, Math.PI / 2, 0, 0, 1.0, 0.85, 1.0));
    g.add(mesh(new THREE.TorusGeometry(R * 0.34, R * 0.05, 6, 18), L.darkIron, 0, 0, 0.016));
    g.add(mesh(new THREE.SphereGeometry(R * 0.10, 8, 6), L.steel, 0, 0, R * 0.30));
    // 테두리 못 8개
    for (var i = 0; i < 8; i++) {
      var a = i / 8 * Math.PI * 2 + 0.39;
      g.add(mesh(new THREE.SphereGeometry(R * 0.065, 6, 5), L.steel, Math.cos(a) * R * 0.78, Math.sin(a) * R * 0.78, 0.016));
    }
    // 나무 판 이음선 2줄
    g.add(mesh(new THREE.BoxGeometry(R * 1.80, 0.010, 0.006), L.woodDark, 0, R * 0.28, 0.016));
    g.add(mesh(new THREE.BoxGeometry(R * 1.80, 0.010, 0.006), L.woodDark, 0, -R * 0.28, 0.016));
    // 뒤쪽 손잡이 끈 (안 보임 여분)
    g.add(mesh(new THREE.BoxGeometry(0.030, 0.13, 0.024), L.leather, 0, 0, -0.026));
    return g;
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [8] 파츠 빌더 — 슬라임 (정적)
     ──────────────────────────────────────────────────────────────────────────── */
  function buildSlimeSpikes() {
    // 단단/산성 슬라임 — 등 위 뾰족한 크리스탈/얼음 가시 8개 (원점 = 슬라임 지오메트리 원점)
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_slime_spikes';
    // 표면 근사 타원체: x = 0.44 sinθ cosφ, z = 0.33 sinθ sinφ, y = 0.60 cosθ (정면 = +Z)
    var spikes = [
      // θ(위→아래), φ(도; -90=정후면, 0=+X), 높이, 밑반지름
      [0.32, -90, 0.30, 0.058],
      [0.68, -128, 0.25, 0.052],
      [0.68, -52, 0.25, 0.052],
      [0.82, -172, 0.21, 0.046],
      [0.82, -8, 0.21, 0.046],
      [0.55, 132, 0.18, 0.040],
      [0.55, 48, 0.17, 0.040],
      [1.05, -90, 0.16, 0.038]
    ];
    spikes.forEach(function (s, i) {
      var th = s[0], ph = s[1] * DEG, h = s[2], br = s[3];
      var sx = 0.44 * Math.sin(th) * Math.cos(ph);
      var sz = 0.33 * Math.sin(th) * Math.sin(ph);
      var sy = 0.60 * Math.cos(th);
      // 타원체 법선
      var nx = sx / (0.44 * 0.44), ny = sy / (0.60 * 0.60), nz = sz / (0.33 * 0.33);
      var n = new THREE.Vector3(nx, ny, nz).normalize();
      // 살짝 위쪽(+Y)으로 세워 더 '솟은' 느낌
      n.lerp(new THREE.Vector3(0, 1, 0), 0.22).normalize();
      var cg = new THREE.ConeGeometry(br, h, 5, 1);
      var cone = mesh(cg, L.ice, 0, 0, 0, 0, 0, 0);
      cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n);
      cone.position.set(sx, sy, sz).addScaledVector(n, h * 0.5 - 0.045);
      cone.rotation.y = 0;  // (쿼터니언 유지)
      cone.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), i * 0.7));
      g.add(cone);
      // 안쪽 발광 심 (작은 가시)
      var inner = mesh(new THREE.ConeGeometry(br * 0.42, h * 0.62, 5, 1), L.iceCore, 0, 0, 0);
      inner.quaternion.copy(cone.quaternion);
      inner.position.set(sx, sy, sz).addScaledVector(n, h * 0.32 - 0.02);
      inner.castShadow = false;
      g.add(inner);
      // 뿌리 받침 (둥근 크리스탈 군집)
      g.add(mesh(new THREE.SphereGeometry(br * 1.25, 8, 6), L.ice, sx, sy - 0.010, sz, 0, 0, 0, 1.0, 0.55, 1.0));
    });
    return g;
  }

  function buildAcidBubbles() {
    // 단단/산성 슬라임 — 부글거리는 작은 독 거품 구체들 (원점 = 슬라임 지오메트리 원점)
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_slime_bubbles';
    var bubbles = [
      // [x, z, r, 떠 있음(y오프셋)]
      [0.27, 0.20, 0.050, 0.0],
      [0.37, 0.02, 0.040, 0.0],
      [-0.30, 0.17, 0.046, 0.0],
      [-0.37, -0.03, 0.050, 0.0],
      [0.17, 0.27, 0.036, 0.0],
      [-0.09, 0.30, 0.030, 0.0],
      [0.05, 0.34, 0.028, 0.02],
      [0.43, 0.16, 0.024, 0.10],
      [-0.42, 0.13, 0.022, 0.09],
      [0.30, -0.22, 0.032, 0.0]
    ];
    bubbles.forEach(function (b, i) {
      var x = b[0], z = b[1], r = b[2];
      var q = 1 - (x / 0.46) * (x / 0.46) - (z / 0.335) * (z / 0.335);
      var ys = q > 0 ? 0.60 * Math.sqrt(q) : 0.0;
      var cy = ys + r * 0.30 + b[3];
      g.add(mesh(new THREE.SphereGeometry(r, 12, 10), L.acidBubble, x, cy, z));
      // 작은 광택점 (안쪽 밝은 구)
      g.add(mesh(new THREE.SphereGeometry(r * 0.35, 8, 6), L.potionBubble, x - r * 0.3, cy + r * 0.35, z + r * 0.55));
    });
    return g;
  }

  function buildSlimeCrown() {
    // 황금 슬라임 — 머리 위 미니 황금 왕관 (원점 = 왕관 머리띠 밑면 중심)
    var c = buildCrown({ radius: 0.118, bandH: 0.058, spikes: 6, spikeH: 0.078 });
    c.name = 'part_gold_slime_crown';
    c.scale.setScalar(1.22);
    return c;
  }

  function buildSlimeTreasure() {
    // 황금 슬라임 — 몸 안팎으로 비치는 금화 · 보석 조각들 (원점 = 슬라임 지오메트리 원점)
    var L = _lib(); var g = new THREE.Group(); g.name = 'part_slime_treasure';
    function surfY(x, z) { var q = 1 - (x / 0.455) * (x / 0.455) - (z / 0.335) * (z / 0.335); return q > 0 ? 0.60 * Math.sqrt(q) : 0.05; }
    // 금화 (납작한 원판, 표면에 비스듬히 박힘)
    var coins = [
      [-0.27, 0.19, 0.30, 0.5], [0.24, 0.22, 0.42, -0.4], [0.39, 0.03, 0.55, 0.8], [-0.37, -0.02, 0.62, -0.6],
      [-0.10, 0.27, 0.25, 0.2], [0.14, 0.08, 0.1, 1.0], [-0.20, -0.20, 0.35, -0.3], [0.30, -0.14, 0.48, 0.4],
      [0.02, -0.28, 0.42, 0.2], [-0.44, 0.10, 0.5, 1.1], [0.45, 0.10, 0.55, 0.9]
    ];
    coins.forEach(function (c, i) {
      var x = c[0], z = c[1], tilt = c[2], spin = c[3];
      var y = surfY(x, z);
      var n = new THREE.Vector3(x / (0.455 * 0.455), Math.max(0.15, y) / (0.60 * 0.60), z / (0.335 * 0.335)).normalize();
      var coin = mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.010, 14), L.gold, x, y + 0.006, z);
      coin.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n.lerp(new THREE.Vector3(0, 1, 0), 1 - tilt).normalize());
      coin.rotateY(spin);
      g.add(coin);
      // 금화 테두리 링 (반짝임)
      var ring = mesh(new THREE.TorusGeometry(0.030, 0.004, 5, 14), L.goldDark, 0, 0.006, 0);
      coin.add(ring);
      if (i < 3) {   // 앞쪽 3개는 살짝 떠 보이는 금화 (번쩍임)
        var coin2 = mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.009, 12), L.gold, x + 0.04, y + 0.07, z + 0.06);
        coin2.rotation.set(0.7, 0.4 + i, 0.5); g.add(coin2);
      }
    });
    // 보석 (팔면체) — 붉은 · 푸른 · 초록 · 보라
    var gems = [
      [-0.16, 0.24, 0.046, 'gemRed'], [0.20, 0.28, 0.040, 'gemBlue'], [0.33, 0.10, 0.050, 'gemGreen'],
      [-0.33, 0.08, 0.044, 'gemPurple'], [0.08, -0.05, 0.055, 'gemRed'], [-0.06, 0.33, 0.036, 'gemBlue'], [0.10, 0.20, 0.034, 'gemGreen']
    ];
    gems.forEach(function (gm, i) {
      var x = gm[0], z = gm[1], r = gm[2], mat = L[gm[3]];
      var y = surfY(x, z);
      var n = new THREE.Vector3(x / (0.455 * 0.455), Math.max(0.15, y) / (0.60 * 0.60), z / (0.335 * 0.335)).normalize();
      var gem = mesh(new THREE.OctahedronGeometry(r, 0), mat, x, y + r * 0.25, z, i * 0.6, i * 0.9, 0.3);
      gem.quaternion.premultiply(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), n.lerp(new THREE.Vector3(0, 1, 0), 0.5).normalize()));
      g.add(gem);
    });
    return g;
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [9] 부착 함수 — 고블린 패밀리
     ──────────────────────────────────────────────────────────────────────────── */
  var GOBLIN_GRIP = {
    LeftHand: { grip: [0.016, -0.044, 0.074] },        // 왼손 빈 손바닥 (rest 기준)
    RightHand: { grip: [-0.008, -0.044, 0.074] }       // 오른손 (단검 쥔 손)
  };

  function attachGoblinParts(rig, key, opts) {
    opts = opts || {};
    var R = _refs(rig); if (!R) return null;
    var L = _lib(); var sockets = [], B = BONE.goblin;
    var k = String(key || '').toLowerCase();

    if (k === 'poison_goblin' || k === 'poison') {
      /* 02 독 고블린 — 독 포션 병(왼손) + 허리/등 독 주머니(플라스크 2 · 가죽 주머니) */
      var sL = makeSocket(R.root, R.bones.LeftHand); sockets.push(sL);
      var bottle = buildPotionBottle({ scale: 1.12 });
      mountHand(sL, 'LeftHand', bottle, { grip: [0.006, -0.044, 0.070], posedDir: [0.20, 1.0, 0.06], posedNormal: [0.0, 0.05, 1.0], roll: 0.1 });
      // 벨트 키트 (Hips 소켓, rest 절대좌표 → Hips 본 기준 상대좌표) — 오른쪽 허리(화면 왼쪽)로
      var sH = makeSocket(R.root, R.bones.Hips); sockets.push(sH);
      var belt = new THREE.Group(); belt.name = 'part_belt_kit';
      var hp = B.Hips;
      // 허리 가죽 띠 (타원형)
      belt.add(mesh(new THREE.TorusGeometry(0.106, 0.014, 8, 28), L.leatherDark, 0.032 - hp[0], 0.088, -0.070 - hp[2], Math.PI / 2, 0, 0, 0.94, 1.0, 1.06));
      // 가죽 주머니 (오른쪽 앞허리)
      var pouch = buildPouch(); pouch.position.set(-0.092 - hp[0], 0.496 - hp[1], 0.020 - hp[2]); pouch.rotation.set(0.1, 0.85, 0.10); pouch.scale.setScalar(0.86);
      belt.add(pouch);
      belt.add(mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.050, 6), L.rope, -0.082 - hp[0], 0.534 - hp[1], 0.018 - hp[2], 0, 0, 0.35));
      // 미니 플라스크 A (오른쪽 옆허리 바깥 — 실루엣에 보이게)
      var fa = buildMiniFlask(0.66, true); fa.position.set(-0.126 - hp[0], 0.444 - hp[1], -0.016 - hp[2]); fa.rotation.set(0.05, -0.2, 0.36);
      belt.add(fa);
      belt.add(mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.060, 6), L.rope, -0.118 - hp[0], 0.518 - hp[1], -0.020 - hp[2], 0, 0, -0.42));
      // 미니 플라스크 B (뒤 허리 오른쪽)
      var fb = buildMiniFlask(0.62, false); fb.position.set(-0.070 - hp[0], 0.440 - hp[1], -0.196 - hp[2]); fb.rotation.set(-0.18, -0.5, 0.28);
      belt.add(fb);
      belt.add(mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.060, 6), L.rope, -0.066 - hp[0], 0.514 - hp[1], -0.190 - hp[2], -0.25, 0, 0));
      sH.add(belt);
      return _res(k, sockets);
    }

    if (k === 'hobgoblin') {
      /* 03 홉고블린 — 대형 철제 도끼/클리버(왼손) + 가죽/철제 견갑 한 쌍 */
      var sL2 = makeSocket(R.root, R.bones.LeftHand); sockets.push(sL2);
      var cleaver = buildCleaver({ handleLen: 0.64, hook: true });
      mountHand(sL2, 'LeftHand', cleaver, { grip: GOBLIN_GRIP.LeftHand.grip, posedDir: [0.22, 1.0, 0.02], posedNormal: [0.0, 0.0, 1.0], roll: 0.0 });
      // 견갑 한 쌍 (왼쪽 · 오른쪽 어깨)
      var sSL = makeSocket(R.root, R.bones.LeftShoulder); sockets.push(sSL);
      var pL = buildPauldron(+1, { scale: 0.92 });
      addAt(sSL, pL, sub([0.192, 0.742, -0.018], B.LeftShoulder));
      var sSR = makeSocket(R.root, R.bones.RightShoulder); sockets.push(sSR);
      var pR = buildPauldron(-1, { scale: 0.92 });
      addAt(sSR, pR, sub([-0.094, 0.756, 0.006], B.RightShoulder));
      return _res(k, sockets);
    }

    if (k === 'goblin_chief' || k === 'chief') {
      /* 04 고블린 족장 — 뿔 투구 + 장창(왼손) + 원형 방패(오른손) + 짧은 망토 */
      var sHd = makeSocket(R.root, R.bones.Head); sockets.push(sHd);
      addAt(sHd, buildGoblinChiefHelmet(), [0, 0, 0]);
      // 장창 (왼손)
      var sL3 = makeSocket(R.root, R.bones.LeftHand); sockets.push(sL3);
      var spear = buildSpear({ length: 0.98, radius: 0.017, bladeLen: 0.19, tassel: true });
      mountHand(sL3, 'LeftHand', spear, { grip: GOBLIN_GRIP.LeftHand.grip, posedDir: [0.11, 1.0, 0.0], posedNormal: [0.0, 0.0, 1.0], roll: 0.0 });
      // 원형 방패 (오른손 — 단검 쥔 주먹 앞에 버클러처럼)
      var sR3 = makeSocket(R.root, R.bones.RightHand); sockets.push(sR3);
      var shield = buildRoundShield({ radius: 0.168 });
      mountHand(sR3, 'RightHand', shield, { grip: [-0.004, -0.040, 0.090], posedDir: [0.22, 1.0, 0.0], posedNormal: [0.16, 0.10, 1.0], roll: 0.0 });
      // 짧은 어깨 망토 (Spine2)
      var sSp = makeSocket(R.root, R.bones.Spine2); sockets.push(sSp);
      var cape = buildCape({ widthTop: 0.40, widthBot: 0.50, height: 0.40, curve: 0.06, flareZ: 0.09, notch: 0.075, material: L.clothChief });
      addAt(sSp, cape, sub([0.044, 0.812, -0.128], B.Spine2));
      return _res(k, sockets);
    }

    if (k === 'goblin_chieftain' || k === 'chieftain') {
      /* 05 고블린 대족장 — 황금 가시 왕관 + 대형 전투도끼(왼손) + 대형 견갑 + 붉은/금테 망토 */
      var sHd2 = makeSocket(R.root, R.bones.Head); sockets.push(sHd2);
      var crown = buildCrown({ radius: 0.094, bandH: 0.082, spikes: 7, spikeH: 0.150 });
      addAt(sHd2, crown, sub([0.094, 0.938, 0.108], B.Head));
      crown.rotation.set(0.10, 0, 0.03);
      // 대형 전투도끼 (왼손)
      var sL4 = makeSocket(R.root, R.bones.LeftHand); sockets.push(sL4);
      var baxe = buildBattleAxe({ handleLen: 0.76 });
      mountHand(sL4, 'LeftHand', baxe, { grip: GOBLIN_GRIP.LeftHand.grip, posedDir: [0.16, 1.0, 0.02], posedNormal: [0.0, 0.0, 1.0], roll: 0.0 });
      // 대형 견갑 한 쌍 (금장)
      var sSL2 = makeSocket(R.root, R.bones.LeftShoulder); sockets.push(sSL2);
      addAt(sSL2, buildPauldron(+1, { scale: 1.02, gold: true }), sub([0.192, 0.740, -0.018], B.LeftShoulder));
      var sSR2 = makeSocket(R.root, R.bones.RightShoulder); sockets.push(sSR2);
      addAt(sSR2, buildPauldron(-1, { scale: 1.02, gold: true }), sub([-0.094, 0.754, 0.004], B.RightShoulder));
      // 붉은/금테 대족장 망토
      var sSp2 = makeSocket(R.root, R.bones.Spine2); sockets.push(sSp2);
      var cape2 = buildCape({ widthTop: 0.46, widthBot: 0.72, height: 0.62, curve: 0.09, flareZ: 0.18, notch: 0.06, material: L.clothBoss });
      addAt(sSp2, cape2, sub([0.046, 0.822, -0.126], B.Spine2));
      return _res(k, sockets);
    }

    return _res(key, sockets, 'no-parts-for-key');
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [10] 부착 함수 — 코볼트 패밀리
     ──────────────────────────────────────────────────────────────────────────── */
  var KOBALT_GRIP = {
    RightHand: { grip: [-0.016, -0.040, 0.022] }       // 코볼트 오른손(빈손) — rest 기준
  };

  /* ────────────────────────────────────────────────────────────────────────────
     [10-b] 오크 보스 키트배시 — 카르툰 (0 크레딧 · 망토/양날 도끼/투구)
     비리깅 오크(inner 그룹에 직접 부착 · 개체 네이티브 공간)
     ──────────────────────────────────────────────────────────────────────────── */
  function attachOrcParts(inner, key, opts) {
    opts = opts || {};
    if (!inner) return null;
    var L = _lib(); var sockets = [];
    var k = String(key || '').toLowerCase();
    if (k !== 'kartoon' && k !== 'orc_boss') return _res(key, sockets, 'no-parts-for-key');
    var rig = opts.rig || null;
    var rigRoot = (rig && rig.root) ? rig.root : null;

    /* 몸통 실제 크기 기준 비례 배치 (v5.6.1: 65본 리깅 오크 — 스킨드 메시 지오메트리 높이 0.98 사용)
       · inner 전체 Box3(소드 아크·아웃라인 오버레이 클론 포함 → 1.28×) 대신 «몸통 메시 지오메트리»의 실제 높이를 쓴다 */
    try { inner.updateWorldMatrix(true, true); } catch (e) {}
    var bm = null;
    function considerOrcBody(c0) {
      if (!c0 || !c0.isMesh || (c0.name && (c0.name.indexOf('part_') === 0 || c0.name === 'jiu_slash'))) return;
      if (!c0.geometry || !c0.geometry.attributes || !c0.geometry.attributes.position) return;
      if (!c0.geometry.boundingBox) c0.geometry.computeBoundingBox();
      var bb0 = c0.geometry.boundingBox, hh0 = bb0.max.y - bb0.min.y;
      if (!bm || hh0 > bm.h) bm = { mesh: c0, h: hh0, bb: bb0 };
    }
    inner.traverse(function (o) { if (o && o.isSkinnedMesh) considerOrcBody(o); });
    if (!bm) for (var ci = 0; ci < inner.children.length; ci++) considerOrcBody(inner.children[ci]);
    var box = bm ? bm.bb : new THREE.Box3().setFromObject(inner);
    var H = Math.max(0.4, bm ? bm.h : (box.max.y - box.min.y));
    var footY = box.min.y;
    var ws = new THREE.Vector3(); inner.getWorldScale(ws);
    try { global.__ORC_DIMS = { H: H, footY: footY, Wd: (box.max.x - box.min.x), raw: [box.min.y, box.max.y], ws: [ws.x, ws.y, ws.z], bodyMesh: !!bm, rigged: !!rigRoot }; } catch (e) {}

    /* v5.6.1: 리깅 오크 — 레스트 모델 공간의 원하는 위치(pos)를 본 소켓(inv(W_bone)·T)에 부착해 포즈·스윙을 따라간다 */
    function orcSock(boneName, px, py, pz) {
      if (!rigRoot || !rig || !rig.info || !rig.info.bones || !rig.info.bones[boneName]) return null;
      try {
        rigRoot.updateMatrixWorld(true);
        var b = rig.info.bones[boneName];
        var Wb = new THREE.Matrix4().copy(rigRoot.matrixWorld).invert().multiply(b.matrixWorld);
        var T = new THREE.Matrix4().makeTranslation(px, py, pz);
        var S = new THREE.Group(); S.name = 'orcRigSock:' + boneName;
        S.matrixAutoUpdate = false;
        S.matrix.copy(new THREE.Matrix4().copy(Wb).invert().multiply(T));
        S.matrixWorldNeedsUpdate = true;
        b.add(S);
        return S;
      } catch (e) { return null; }
    }
    function mountOrc(part, boneName, px, py, pz) {
      var s = orcSock(boneName, px, py, pz);
      if (s) { part.position.set(0, 0, 0); s.add(part); sockets.push(s); }
      else { part.position.set(px, py, pz); inner.add(part); sockets.push(part); }
      return part;
    }

    /* ① 등 뒤 대형 망토 (붉은/금테) — 어깨에서 종아리까지 */
    var cape = buildCape({ widthTop: H * 0.22, widthBot: H * 0.38, height: H * 0.40,
      curve: 0.05, flareZ: 0.07, notch: 0.05, material: L.clothBoss });
    cape.name = 'part_orc_cape';
    mountOrc(cape, 'Spine2', 0, footY + H * 0.72, -H * 0.09);

    /* ② 투구 — 두개골(0.86H~1.00H · 반폭 0.065H · 얼굴 앞 z 0.10H)에 밀착되는 가시 철모 (v5.4.1 Box3 실측 보정) */
    var helm = new THREE.Group(); helm.name = 'part_orc_helm';
    var hr = H * 0.078;
    helm.add(mesh(new THREE.CylinderGeometry(hr * 0.90, hr, H * 0.070, 16, 1, true), L.iron, 0, 0, 0));
    for (var i = 0; i < 6; i++) {
      var a = i / 6 * Math.PI * 2;
      var spike = mesh(new THREE.ConeGeometry(hr * 0.24, H * 0.050, 6), L.iron, Math.cos(a) * hr * 0.80, H * 0.062, Math.sin(a) * hr * 0.80);
      spike.rotation.set(Math.sin(a) * 0.30, 0, -Math.cos(a) * 0.30);
      helm.add(spike);
    }
    helm.add(mesh(new THREE.TorusGeometry(hr * 0.88, hr * 0.095, 6, 20), L.gold, 0, -H * 0.034, 0, Math.PI / 2, 0, 0));
    var helmY = footY + H * 0.962, helmZ = H * 0.032;
    mountOrc(helm, 'Head', 0, helmY, helmZ);
    try { global.__ORC_FIT = { helmY: helmY, helmZ: helmZ, hr: hr, H: H, rigged: !!rigRoot }; } catch (e) {}

    /* ③ 왼손 양날 대도끼 — 옆으로 비스듬히 */
    var axe = buildBattleAxe({ handleLen: H * 0.45 });
    axe.name = 'part_orc_axe';
    axe.rotation.set(0.16, 0.24, -0.32);
    axe.scale.setScalar(1.0);
    mountOrc(axe, 'LeftHand', H * 0.26, footY + H * 0.40, H * 0.10);

    /* ④ 어깨 금장 견갑 한 쌍 — 삼각근 윗면(±0.150H · 0.785H)에 얹혀 밀착 (v5.4.1 Box3 실측 보정) */
    var pL = buildPauldron(+1, { scale: H * 0.50, gold: true });
    pL.name = 'part_pauldron'; pL.rotation.set(0.20, 0, -0.50);
    mountOrc(pL, 'Spine2', H * 0.150, footY + H * 0.785, H * 0.004);
    var pR = buildPauldron(-1, { scale: H * 0.50, gold: true });
    pR.name = 'part_pauldron'; pR.rotation.set(0.20, 0, 0.50);
    mountOrc(pR, 'Spine2', -H * 0.150, footY + H * 0.785, H * 0.004);

    /* ⑤ 붉은 눈 발광 — 얼굴 앞 양 눈 (v5.4.1 얼굴 표면 z 0.10H 밀착) */
    var eyeL = orcSock('Head', H * 0.028, footY + H * 0.912, H * 0.101);
    var eyeR = orcSock('Head', -H * 0.028, footY + H * 0.912, H * 0.101);
    if (eyeL) { addGlowSprite(eyeL, 0xff3b2a, 0.9, 0, 0, 0, H * 0.038); sockets.push(eyeL); }
    else addGlowSprite(inner, 0xff3b2a, 0.9, H * 0.028, footY + H * 0.912, H * 0.101, H * 0.038);
    if (eyeR) { addGlowSprite(eyeR, 0xff3b2a, 0.9, 0, 0, 0, H * 0.038); sockets.push(eyeR); }
    else addGlowSprite(inner, 0xff3b2a, 0.9, -H * 0.028, footY + H * 0.912, H * 0.101, H * 0.038);

    return _res(k, sockets);
  }

  function attachKobaltParts(rig, key, opts) {
    opts = opts || {};
    var R = _refs(rig); if (!R) return null;
    var L = _lib(); var sockets = [], B = BONE.kobalt;
    var k = String(key || '').toLowerCase();

    if (k === 'mine_kobalt' || k === 'mine') {
      /* 02 광산 코볼트 — 광산 안전모 + 이마 랜턴 + 곡괭이(오른손) */
      var sHd = makeSocket(R.root, R.bones.Head); sockets.push(sHd);
      addAt(sHd, buildMiningHelmet(), [0, 0, 0]);
      var sR = makeSocket(R.root, R.bones.RightHand); sockets.push(sR);
      var pick = buildPickaxe({ length: 0.58 });
      mountHand(sR, 'RightHand', pick, { grip: KOBALT_GRIP.RightHand.grip, posedDir: [-0.18, 1.0, 0.02], posedNormal: [0.0, 0.0, 1.0], roll: Math.PI * 0.5 });
      return _res(k, sockets);
    }

    if (k === 'elite_kobalt' || k === 'elite') {
      /* 03 정예 코볼트/두목 — 철제 뿔·깃 투구 + 대형 견갑 한 쌍 + 할버드(오른손) */
      var sHd2 = makeSocket(R.root, R.bones.Head); sockets.push(sHd2);
      addAt(sHd2, buildEliteHelmet(), [0, 0, 0]);
      // 대형 견갑 (강철 · 어깨에 납작하게 얹힘)
      var sSL = makeSocket(R.root, R.bones.LeftShoulder); sockets.push(sSL);
      addAt(sSL, buildPauldron(+1, { scale: 0.80, gold: false }), sub([0.112, 0.728, 0.142], B.LeftShoulder));
      var sSR = makeSocket(R.root, R.bones.RightShoulder); sockets.push(sSR);
      addAt(sSR, buildPauldron(-1, { scale: 0.80, gold: false }), sub([-0.142, 0.748, 0.156], B.RightShoulder));
      // 할버드 (오른손)
      var sR2 = makeSocket(R.root, R.bones.RightHand); sockets.push(sR2);
      var hal = buildHalberd({ length: 1.26 });
      mountHand(sR2, 'RightHand', hal, { grip: KOBALT_GRIP.RightHand.grip, posedDir: [-0.14, 1.0, 0.02], posedNormal: [0.0, 0.0, 1.0], roll: 0.0 });
      return _res(k, sockets);
    }

    return _res(key, sockets, 'no-parts-for-key');
  }

  /* ────────────────────────────────────────────────────────────────────────────
     [11] 부착 함수 — 슬라임 (정적 · innerGroup = 슬라임 지오메트리 공간)
     ──────────────────────────────────────────────────────────────────────────── */
  function attachSlimeParts(group, key, opts) {
    opts = opts || {};
    if (!group) return null;
    var sockets = [];
    var k = String(key || '').toLowerCase();

    if (k === 'hard_slime' || k === 'acid_slime' || k === 'hard') {
      /* 05 단단/산성 슬라임 — 크리스탈/얼음 가시 8개 + 부글거리는 산성 거품 10개 */
      var g1 = new THREE.Group(); g1.name = 'kitbash_slime_hard';
      g1.add(buildSlimeSpikes()); g1.add(buildAcidBubbles());
      group.add(g1); sockets.push(g1);
      return _res(k, sockets);
    }

    if (k === 'gold_slime' || k === 'gold') {
      /* 06 황금 슬라임 — 미니 황금 왕관 + 금화 11 · 보석 7 */
      var g2 = new THREE.Group(); g2.name = 'kitbash_slime_gold';
      g2.add(buildSlimeTreasure());
      var cr = buildSlimeCrown();
      cr.position.set(0.004, 0.556, 0.010); cr.rotation.set(0.10, 0, 0.0);
      g2.add(cr);
      group.add(g2); sockets.push(g2);
      return _res(k, sockets);
    }

    return _res(key, sockets, 'no-parts-for-key');
  }

  function _res(key, sockets, note) {
    return {
      key: key,
      sockets: sockets,
      note: note || null,
      dispose: function () { sockets.forEach(disposeTree); }
    };
  }

  /* 지오메트리/재질 정리 — 재질은 공용 라이브러리라 남기고 지오메트리만 해제 */
  function disposeTree(obj) {
    obj.traverse(function (o) {
      if (o.geometry && o.geometry.dispose) o.geometry.dispose();
      if (o.userData && o.userData.kitbashGlow && o.material && o.material.dispose) o.material.dispose();
    });
    if (obj.parent) obj.parent.remove(obj);
  }

  global.JIUIslandKitbash = {
    VERSION: VERSION,
    attachGoblinParts: attachGoblinParts,
    attachKobaltParts: attachKobaltParts,
    attachOrcParts: attachOrcParts,
    attachSlimeParts: attachSlimeParts,
    dispose: disposeTree,
    poseDir: poseDir,
    _lib: _lib,
    _builders: {
      buildPotionBottle: buildPotionBottle, buildMiniFlask: buildMiniFlask, buildPouch: buildPouch,
      buildPauldron: buildPauldron, buildCrown: buildCrown, buildGoblinChiefHelmet: buildGoblinChiefHelmet,
      buildMiningHelmet: buildMiningHelmet, buildEliteHelmet: buildEliteHelmet, buildCape: buildCape,
      buildCleaver: buildCleaver, buildBattleAxe: buildBattleAxe, buildSpear: buildSpear, buildHalberd: buildHalberd,
      buildPickaxe: buildPickaxe, buildRoundShield: buildRoundShield,
      buildSlimeSpikes: buildSlimeSpikes, buildAcidBubbles: buildAcidBubbles, buildSlimeCrown: buildSlimeCrown, buildSlimeTreasure: buildSlimeTreasure
    },
    CONST: { BONE: BONE, HAND_DELTA: HAND_DELTA, GOBLIN_GRIP: GOBLIN_GRIP, KOBALT_GRIP: KOBALT_GRIP }
  };
})(typeof window !== 'undefined' ? window : this);
