/* ═══════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 전설 5인 망토 v2 — GLSL 바람·이동 휘날림 정점 셰이더 (v5.6.36 후보)
   · THREE r128 MeshStandardMaterial.onBeforeCompile · 0 크레딧 · 게임 미반영(컴펌 후 복붙)
   · doubleSided · 텍스처(baseColor/normal/MR) · 카이엔 진홍 안감(2번째 머티리얼) 전부 그대로
   · 적용:
        var u = JIU_CAPE_WIND.apply(mesh.material);          // 머티리얼마다 1회 (로드 직후)
        JIU_CAPE_WIND.tick(rig.capeV2.inst, timeSec, speed); // 매 프레임 (timeSec=초, speed=0~1)
     인스턴스마다 다른 위상/속도를 주려면 (공유 머티리얼은 같은 종류끼리 동기화되므로):
        JIU_CAPE_WIND.cloneForInstance(rig.capeV2.inst, { phase: Math.random() * 6.28 });
   ═══════════════════════════════════════════════════════════════════════════════ */
(function (G) {
  'use strict';

  var CKEY = 'jiuCapeWind';
  var STATE = new WeakMap();      // material → { uniforms, opts, compiled, shader }  (userData 에는 JSON-safe 표식만)

  /* ── 기본값 (로컬 GLB 좌표계: y 1.0 = 목깃 · y 0.0 = 밑단 · +z = 등 뒤) ── */
  var DEFAULTS = {
    topY: 1.0,        // 목깃 고리 높이 (로컬 y)
    bottomY: 0.0,     // 밑단 높이 (로컬 y)
    pow: 1.7,         // 가중 w = h^1.7  →  h=0(목깃)에서 w=0.000 (변위 정확히 0)
    lean: 0.17,       // [이동] 뒤로 젖힘 (로컬 +z, w 비례)
    lift: 0.045,      // [이동] 젖히며 밑단이 살짝 들림 (w 비례)
    flutterZ: 0.055,  // [이동] 주 펄럭임 파동 진폭 (z)
    flutterZ2: 0.022, // [이동] 2차 고주파 파동 진폭 (z)
    flutterFreq: 8.5, // [이동] 주 파동 각속도 (rad/s)
    flutterX: 0.045,  // [이동] 가로(x) 펄럭임 진폭
    flutterXFreq: 7.5,// [이동] 가로 파동 각속도 (rad/s)
    breezeZ: 0.018,   // [정지] 은은한 바람 (z) 진폭
    breezeX: 0.012,   // [정지] 은은한 바람 (x) 진폭
    breezeFreq: 1.7,  // [정지] 바람 각속도 (rad/s)
    normalFix: 1.0,   // 변위 기울기로 노멀 보정 (0 = 끔 → 정점 연산 약 1/5)
    phase: 0.0,       // 위상 오프셋 (인스턴스별 다르게 줄 때)
    programKey: 'jiu-cape-wind-v1'
  };

  function assign() {
    var t = arguments[0] || {};
    for (var i = 1; i < arguments.length; i++) {
      var s = arguments[i] || {};
      for (var k in s) if (Object.prototype.hasOwnProperty.call(s, k)) t[k] = s[k];
    }
    return t;
  }
  function f(x) {                       // GLSL float 리터럴
    var s = Number(x).toFixed(5).replace(/0+$/, '');
    if (s.charAt(s.length - 1) === '.') s += '0';
    return s;
  }

  /* ── GLSL: 공통 함수 (common 뒤에 삽입) ── */
  function commonGLSL(o) {
    return [
      'uniform float uTime;',
      'uniform float uSpeed;',
      'uniform float uPhase;',
      'vec3 jiuCapeWind(vec3 p) {',
      '  float h = clamp((' + f(o.topY) + ' - p.y) / (' + f(o.topY) + ' - ' + f(o.bottomY) + '), 0.0, 1.0);',
      '  float w = pow(h, ' + f(o.pow) + ');',
      '  float s = clamp(uSpeed, 0.0, 1.0);',
      '  float t = uTime + uPhase;',
      '  float x = p.x;',
      /* 정지: 은은한 바람 살랑임 (zBack 미세 파동 + 가로 x 미세 파동) */
      '  float bz = ' + f(o.breezeZ) + ' * sin(t * ' + f(o.breezeFreq) + ' + h * 2.6 + x * 3.2);',
      '  float bx = ' + f(o.breezeX) + ' * sin(t * ' + f(o.breezeFreq * 0.76) + ' + h * 3.1 + x * 1.9);',
      /* 이동: 뒤로 젖힘(항상 +z 바깥쪽) + 주/2차 펄럭임 + 가로 파동 + 살짝 들림 */
      '  float fl = sin(t * ' + f(o.flutterFreq) + ' - h * 5.0 + x * 6.0);',
      '  float fl2 = sin(t * 13.0 - h * 9.0 + x * 11.0 + 1.3);',
      '  float lt = sin(t * ' + f(o.flutterXFreq) + ' - h * 4.2 + x * 5.0 + 0.6);',
      '  float dz = bz + s * (' + f(o.lean) + ' + ' + f(o.flutterZ) + ' * fl + ' + f(o.flutterZ2) + ' * fl2);',
      '  float dx = bx + s * (' + f(o.flutterX) + ' * lt);',
      '  float dy = s * ' + f(o.lift) + ' * (0.55 + 0.45 * sin(t * ' + f(o.flutterFreq) + ' - h * 5.0 + x * 6.0 + 0.8));',
      '  return vec3(dx, dy, dz) * w;',
      '}',
      ''
    ].join('\n');
  }

  /* ── GLSL: 노멀 보정 (beginnormal_vertex 뒤) — 변위의 z 기울기만큼 노멀을 기울여 굴곡 음영 보정 ── */
  function normalGLSL(o) {
    return [
      '{',
      '  float jiuE = 0.004;',
      '  float jiuDzx = (jiuCapeWind(position + vec3(jiuE, 0.0, 0.0)).z - jiuCapeWind(position - vec3(jiuE, 0.0, 0.0)).z) / (2.0 * jiuE);',
      '  float jiuDzy = (jiuCapeWind(position + vec3(0.0, jiuE, 0.0)).z - jiuCapeWind(position - vec3(0.0, jiuE, 0.0)).z) / (2.0 * jiuE);',
      '  objectNormal = normalize(objectNormal - ' + f(o.normalFix) + ' * objectNormal.z * vec3(jiuDzx, jiuDzy, 0.0));',
      '}',
      ''
    ].join('\n');
  }

  /* ── GLSL: 정점 변위 (begin_vertex 뒤) ── */
  var POSITION_GLSL = 'transformed += jiuCapeWind(position);\n';

  /* ── 머티리얼 1개에 셰이더 부착 ── */
  function apply(material, opts) {
    if (!material) return null;
    var o = assign({}, DEFAULTS, opts || {});
    var u = { uTime: { value: 0 }, uSpeed: { value: 0 }, uPhase: { value: o.phase || 0 } };
    var st = { uniforms: u, opts: o, compiled: false, shader: null };
    STATE.set(material, st);
    material.userData = material.userData || {};
    material.userData[CKEY] = 'v1';       // JSON-safe 표식 (clone() 시 userData 직렬화 안전)
    material.customProgramCacheKey = function () {
      return o.programKey + '|' + [o.topY, o.bottomY, o.pow, o.lean, o.lift, o.flutterZ, o.flutterZ2,
        o.flutterFreq, o.flutterX, o.flutterXFreq, o.breezeZ, o.breezeX, o.breezeFreq, o.normalFix].join(',');
    };
    var ngl = normalGLSL(o), cgl = commonGLSL(o);
    material.onBeforeCompile = function (shader) {
      shader.uniforms.uTime = u.uTime;
      shader.uniforms.uSpeed = u.uSpeed;
      shader.uniforms.uPhase = u.uPhase;
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\n' + cgl)
        .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + ngl)
        .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + POSITION_GLSL);
      st.compiled = true;
      st.shader = shader;
    };
    material.needsUpdate = true;
    return u;
  }

  function state(material) { return material ? (STATE.get(material) || null) : null; }

  function eachMaterial(node, fn) {
    if (!node) return;
    if (Array.isArray(node)) { for (var i = 0; i < node.length; i++) eachMaterial(node[i], fn); return; }
    if (node.isMaterial) { fn(node); return; }
    if (node.traverse) node.traverse(function (ob) {
      if (!ob.isMesh || !ob.material) return;
      if (Array.isArray(ob.material)) { for (var j = 0; j < ob.material.length; j++) fn(ob.material[j]); }
      else fn(ob.material);
    });
  }

  /* ── 노드(메쉬/Object3D/배열) 아래 모든 망토 머티리얼에 일괄 부착 ── */
  function applyNode(node, opts) {
    var list = [];
    eachMaterial(node, function (m) { list.push(apply(m, opts)); });
    return list;
  }

  /* ── 매 프레임: 시간(초) · 속도(0~1) 반영. 반영된 머티리얼 수 반환 ── */
  function tick(node, timeSec, speed01) {
    var n = 0;
    eachMaterial(node, function (m) {
      var st = STATE.get(m);
      if (!st) return;
      st.uniforms.uTime.value = timeSec;
      st.uniforms.uSpeed.value = (speed01 == null) ? 0 : speed01;
      n++;
    });
    return n;
  }

  /* ── 인스턴스별 머티리얼 복제(+자체 유니폼/위상) — 같은 종류 여러 마리가 같은 위상으로 펄럭이는 것 방지 ──
     · 원본 머티리얼이 apply() 된 상태(컴파일 전/후 모두)면 안전 — 옵션을 물려받아 새 유니폼으로 다시 부착 */
  function cloneForInstance(node, opts) {
    if (!node || !node.traverse) return 0;
    var n = 0;
    node.traverse(function (ob) {
      if (!ob.isMesh || !ob.material) return;
      var one = function (m) {
        var st = STATE.get(m);
        var base = st ? st.opts : {};
        var c = m.clone();
        apply(c, assign({}, base, opts || {}));
        return c;
      };
      if (Array.isArray(ob.material)) ob.material = ob.material.map(one);
      else ob.material = one(ob.material);
      n++;
    });
    return n;
  }

  G.JIU_CAPE_WIND = {
    version: 'jiu-cape-wind-v1',
    defaults: DEFAULTS,
    key: CKEY,
    apply: apply,
    applyNode: applyNode,
    tick: tick,
    state: state,
    cloneForInstance: cloneForInstance,
    /* 순수 JS 레퍼런스(검증용) — GLSL jiuCapeWind 와 같은 식 */
    evalDisplacement: function (px, py, pz, t, speed, opts) {
      var o = assign({}, DEFAULTS, opts || {});
      var h = Math.min(1, Math.max(0, (o.topY - py) / (o.topY - o.bottomY)));
      var w = Math.pow(h, o.pow);
      var s = Math.min(1, Math.max(0, speed));
      var x = px;
      var bz = o.breezeZ * Math.sin(t * o.breezeFreq + h * 2.6 + x * 3.2);
      var bx = o.breezeX * Math.sin(t * o.breezeFreq * 0.76 + h * 3.1 + x * 1.9);
      var fl = Math.sin(t * o.flutterFreq - h * 5.0 + x * 6.0);
      var fl2 = Math.sin(t * 13.0 - h * 9.0 + x * 11.0 + 1.3);
      var lt = Math.sin(t * o.flutterXFreq - h * 4.2 + x * 5.0 + 0.6);
      var dz = bz + s * (o.lean + o.flutterZ * fl + o.flutterZ2 * fl2);
      var dx = bx + s * (o.flutterX * lt);
      var dy = s * o.lift * (0.55 + 0.45 * Math.sin(t * o.flutterFreq - h * 5.0 + x * 6.0 + 0.8));
      return [dx * w, dy * w, dz * w];
    }
  };
})(typeof window !== 'undefined' ? window : this);
