/* ══════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · 0 크레딧 절차 env_alive 프리셋 — island_v2_env_alive.js  v1.0.0
   ──────────────────────────────────────────────────────────────────────────────
   ① 새 태초의 섬 v2 — 다크 반딧불 + 백사장 파도 포말 프리셋 (2027-01-02 #92409 · #92439)
   · 반딧불 36개 (금빛 #FFD98A 18 : 민트 #9FF5D0 18 = 50:50) — 수면 위 0.10~0.45wu
       · 완만한 8자(lemniscate) 부유:  x=A·sin θ, z=B·½·sin 2θ, y=±Ay·sin(1.7θ+φ)  (θ = ωt + φ, 주기 8~15s)
       · 각자 다른 위상의 sin breathe 깜박임 (주기 0.6~1.6s · 알파 0.35~0.85)
       · 앵커(아트 README §7-2): 북쪽 옥빛 샘 · 북쪽 개울 · 남동 얕은 여울 6점(0.56~0.84)
         + 다크 연못 제안 자리 (0.605,0.665) + 심해 가장자리 2점 (제안)
   · 백사장 포말 반짝임 16개 — 남동 얕은 여울 백사장 스와시 포말선(uv 0.50~0.88 · v 0.72~0.88) 위
       · 가로로 긴 흰 글로인트(타원 스프라이트) · 2.2~4.8s 잔잔한 트윙클 · y 0.015wu
   · Three.js r128 · 외부 텍스처 0장(셰이더 절차 스프라이트) · 단일 THREE.Points = **1 드로우콜**
   · 부유·깜박임·반짝임을 전부 정점/프래그먼트 셰이더가 계산
       → tick(dt) 은 uTime 누적만 (CPU 입자 갱신 0 · 버퍼 업로드 0 · 폴드8 60fps 발열 친화)
   · 좌표 규약(아트 uv → 월드):  x = (u − 0.5)·spanW,  z = (v − 0.5)·spanH,  y = 수면 위 높이(wu)
       (PlaneGeometry(spanW, spanH) + rotation.x = −π/2 텍스처와 동일: v=0 북쪽 = −Z, u=1 동쪽 = +X)
   · 색은 display-space(hex 값 그대로) 가산 발광 · depthWrite 0 · AdditiveBlending · toneMapped 무관
   · 사용 (v5.6.55 3줄 드롭인 — THREE·scene 전역 존재):
       JIU_ISLAND_V2_ENV_ALIVE.attach(scene, spanW, spanH);   // ① 장면에 붙임 (1 드로우콜)
       JIU_ISLAND_V2_ENV_ALIVE.tick(dtSeconds);               // ② 매 프레임 (dt 초)
       JIU_ISLAND_V2_ENV_ALIVE.dispose();                     // ③ 맵 이탈/해제 (잔여 객체 0)
   ══════════════════════════════════════════════════════════════════════════════ */
(function (root) {
  'use strict';

  var VERSION = 'v1.0.0';
  var TAU = Math.PI * 2;

  /* ── 색 (아트 README §7-2 지정 hex · display-space) ─────────────────────── */
  var COL_GOLD = [1.0, 0.85098, 0.541176];        /* #FFD98A 금빛 */
  var COL_MINT = [0.623529, 0.960784, 0.815686];  /* #9FF5D0 민트 */
  var COL_FOAM = [0.94, 1.0, 0.97];               /* 백사장 포말 흰 글로인트 */

  /* ── 프리셋 (전부 결정적 · 난수 0) ───────────────────────────────────────── */
  var PRESET = {
    name: 'island_v2_env_alive',
    label: '① 새 태초의 섬 v2 — 다크 반딧불 + 백사장 포말',
    version: VERSION,
    spanWuDefault: [22.0, 12.375],          /* SPAN 22wu × 756/1344 (아트 1344×756) */

    fireflies: {
      total: 36, min: 25, max: 40,
      goldCount: 18, mintCount: 18,          /* 50:50 */
      gold: COL_GOLD, mint: COL_MINT,
      heightWu: [0.10, 0.45],                /* 수면 위 부유 높이 */
      driftPeriodSec: [8.0, 15.0],           /* 8자 한 바퀴 주기 — 완만 */
      bobWu: [0.035, 0.075],                 /* 상하 미세 부유 */
      flickerPeriodSec: [0.6, 1.6],          /* sin breathe 주기 */
      alphaRange: [0.35, 0.85],
      sizeWu: [0.30, 0.46]                   /* 스프라이트 지름(wu) */
    },
    foam: {
      total: 16, min: 12, max: 18,
      color: COL_FOAM,
      heightWu: 0.015,                       /* 수면 바로 위 */
      driftPeriodSec: [6.0, 11.0],
      driftXWu: [0.10, 0.22], driftZWu: [0.04, 0.09],
      twinklePeriodSec: [2.2, 4.8],
      alphaMax: 0.80,
      sizeWu: [0.50, 0.86],                  /* 가로로 긴 타원 — 글린트 가로 지름(wu), 세로 = 가로 / 3.4 */
      stretch: 3.4
    },

    /* 반딧불 앵커 — uv(v=0 북쪽) · [u,v] · 타원 반경 ru/rv(uv) · count · gold/mint 배분 */
    sites: [
      { id: 'north_spring', label: '북쪽 옥빛 샘',
        pts: [[0.395, 0.186]], ru: 0.045, rv: 0.048,
        count: 6, gold: 4, mint: 2, yRange: [0.15, 0.35], drift: [0.14, 0.30], proposal: false },
      { id: 'north_stream', label: '북쪽 개울',
        pts: [[0.512, 0.022], [0.494, 0.052], [0.489, 0.078], [0.455, 0.104]], ru: 0.006, rv: 0.009,
        count: 4, gold: 2, mint: 2, yRange: [0.10, 0.25], drift: [0.06, 0.14], proposal: false },
      { id: 'se_shore_w1', label: '남동 얕은 여울 서쪽 물가 ①',
        pts: [[0.56, 0.93]], ru: 0.030, rv: 0.020,
        count: 3, gold: 2, mint: 1, yRange: [0.10, 0.25], drift: [0.12, 0.26], proposal: false },
      { id: 'se_shore_w2', label: '남동 얕은 여울 서쪽 물가 ②',
        pts: [[0.62, 0.93]], ru: 0.030, rv: 0.020,
        count: 3, gold: 2, mint: 1, yRange: [0.10, 0.25], drift: [0.12, 0.26], proposal: false },
      { id: 'se_shore_w3', label: '남동 얕은 여울 서쪽 물가 ③',
        pts: [[0.68, 0.93]], ru: 0.030, rv: 0.020,
        count: 3, gold: 1, mint: 2, yRange: [0.10, 0.25], drift: [0.12, 0.26], proposal: false },
      { id: 'se_shore_e1', label: '남동 얕은 여울 동쪽 ① (깊어짐)',
        pts: [[0.74, 0.90]], ru: 0.030, rv: 0.022,
        count: 3, gold: 1, mint: 2, yRange: [0.12, 0.30], drift: [0.14, 0.28], proposal: false },
      { id: 'se_shore_e2', label: '남동 얕은 여울 동쪽 ② (깊어짐)',
        pts: [[0.80, 0.85]], ru: 0.030, rv: 0.022,
        count: 3, gold: 2, mint: 1, yRange: [0.12, 0.30], drift: [0.14, 0.28], proposal: false },
      { id: 'se_shore_e3', label: '남동 얕은 여울 동쪽 ③ (깊어짐)',
        pts: [[0.84, 0.84]], ru: 0.026, rv: 0.022,
        count: 3, gold: 1, mint: 2, yRange: [0.12, 0.30], drift: [0.14, 0.28], proposal: false },
      { id: 'dark_pond', label: '다크 연못 (차기 소품 제안 자리)',
        pts: [[0.605, 0.665]], ru: 0.034, rv: 0.028,
        count: 6, gold: 3, mint: 3, yRange: [0.20, 0.45], drift: [0.18, 0.36], proposal: true },
      { id: 'deep_edge_n', label: '심해 가장자리 · 대교 북 (제안)',
        pts: [[0.925, 0.33]], ru: 0.012, rv: 0.014,
        count: 1, gold: 0, mint: 1, yRange: [0.20, 0.40], drift: [0.10, 0.18], proposal: true },
      { id: 'deep_edge_s', label: '심해 가장자리 · 대교 남 (제안)',
        pts: [[0.89, 0.67]], ru: 0.012, rv: 0.014,
        count: 1, gold: 0, mint: 1, yRange: [0.20, 0.40], drift: [0.10, 0.18], proposal: true }
    ],

    /* 백사장 포말 반짝임 앵커 — 마스터 원화의 흰 스와시 포말선(스냬 위치) 바로 물쪽(남쪽) 16점
       스냬: 흰 포말만 검출(lum>200 & B≥R−14 & G≥R−6 · 노란 모래 제외) → 물가(+0.004~0.006v)에 앉힘 */
    foamAnchors: [
      [0.484, 0.908], [0.499, 0.883], [0.511, 0.858], [0.526, 0.847],
      [0.547, 0.847], [0.573, 0.838], [0.597, 0.818], [0.620, 0.821],
      [0.652, 0.834], [0.680, 0.842], [0.698, 0.843], [0.717, 0.808],
      [0.738, 0.797], [0.775, 0.767], [0.788, 0.739], [0.831, 0.720]
    ]
  };

  /* ── 결정적 정수 해시 (난수 호출 0) ──────────────────────────────────────── */
  function hash(i, s) {
    var x = (Math.imul((i + 1) | 0, 374761393) + Math.imul((s + 1) | 0, 668265263)) | 0;
    x = Math.imul(x ^ (x >>> 13), 1274126177);
    x = x ^ (x >>> 16);
    return (x >>> 0) / 4294967296;
  }
  function lerp(a, b, t) { return a + (b - a) * t; }

  /* ── 입자 목록 생성 (결정적 · 기본 36 + 16 = 52) ─────────────────────────── */
  function buildParticles(opts) {
    opts = opts || {};
    var includeDarkPond = opts.includeDarkPond !== false;
    var includeDeepEdge = opts.includeDeepEdge !== false;
    var list = [];
    var F = PRESET.fireflies;
    var idx = 0, si;
    for (si = 0; si < PRESET.sites.length; si++) {
      var s = PRESET.sites[si];
      if (s.id === 'dark_pond' && !includeDarkPond) continue;
      if ((s.id === 'deep_edge_n' || s.id === 'deep_edge_s') && !includeDeepEdge) continue;
      var n = s.count, k;
      var anchors = s.pts;
      for (k = 0; k < n; k++) {
        var i = idx++;
        var isGold = k < s.gold;
        var pt = anchors[k % anchors.length];
        /* 타원 디스크 저불일치(golden angle) 배치 — 사이트 반경 안 */
        var ang = k * 2.399963229728653 + si * 0.7137;
        var rr = Math.sqrt((k + 0.5) / n) * (0.72 + 0.28 * hash(i, 3));
        var u = pt[0] + Math.cos(ang) * rr * s.ru;
        var v = pt[1] + Math.sin(ang) * rr * s.rv;
        u = Math.min(1, Math.max(0, u));
        v = Math.min(1, Math.max(0, v));

        var yLo = Math.max(F.heightWu[0], s.yRange[0]);
        var yHi = Math.min(F.heightWu[1], s.yRange[1]);
        /* 상하 부유(±bob)까지 0.10~0.45wu 창 안에 들도록 기준 높이를 창 안쪽에 배치 */
        var bob = lerp(F.bobWu[0], F.bobWu[1], hash(i, 11));
        var yA = yLo + bob, yB = yHi - bob;
        if (yA > yB) { var yMid = (yLo + yHi) * 0.5; yA = yB = yMid; bob = Math.max(0, Math.min(bob, (yHi - yLo) * 0.5)); }
        var y = lerp(yA, yB, hash(i, 7));

        var Td = lerp(F.driftPeriodSec[0], F.driftPeriodSec[1], hash(i, 8));
        var Tf = lerp(F.flickerPeriodSec[0], F.flickerPeriodSec[1], hash(i, 12));

        list.push({
          kind: 0,                           /* 0 = firefly */
          site: s.id, proposal: !!s.proposal,
          color: isGold ? 'gold' : 'mint',
          u: u, v: v,
          y: y,
          ax: lerp(s.drift[0], s.drift[1], hash(i, 9)),
          ay: bob,
          az: lerp(s.drift[0], s.drift[1], hash(i, 10)),
          omega: TAU / Td,
          p1: TAU * hash(i, 13),
          p2: TAU * hash(i, 14),
          pf: TAU * hash(i, 15),
          wf: TAU / Tf,
          size: lerp(F.sizeWu[0], F.sizeWu[1], hash(i, 16))
        });
      }
    }

    /* 백사장 포말 반짝임 16 */
    var FO = PRESET.foam;
    var fi;
    for (fi = 0; fi < PRESET.foamAnchors.length; fi++) {
      var a = PRESET.foamAnchors[fi];
      var j = list.length;
      var Td2 = lerp(FO.driftPeriodSec[0], FO.driftPeriodSec[1], hash(j, 21));
      var Tf2 = lerp(FO.twinklePeriodSec[0], FO.twinklePeriodSec[1], hash(j, 22));
      list.push({
        kind: 1,                             /* 1 = foam glint */
        site: 'foam_' + (fi + 1), proposal: false,
        color: 'foam',
        u: a[0] + (hash(j, 23) - 0.5) * 0.006,
        v: a[1] + (hash(j, 24) - 0.5) * 0.005,
        y: FO.heightWu,
        ax: lerp(FO.driftXWu[0], FO.driftXWu[1], hash(j, 25)),
        ay: 0,
        az: lerp(FO.driftZWu[0], FO.driftZWu[1], hash(j, 26)),
        omega: TAU / Td2,
        p1: TAU * hash(j, 27),
        p2: TAU * hash(j, 28),
        pf: TAU * hash(j, 29),
        wf: TAU / Tf2,
        size: lerp(FO.sizeWu[0], FO.sizeWu[1], hash(j, 30))
      });
    }
    return list;
  }

  /* ── uv → 월드 오프셋 (scene 원점 = 맵 중심 · 평면 rotation.x=-π/2 규약) ───── */
  function uvToLocal(u, v, spanW, spanH) {
    return [(u - 0.5) * spanW, (v - 0.5) * spanH];
  }

  /* ── 셰이더와 1:1 동일한 해석 모델 (검증·문서용 · 렌더에는 미사용) ───────── */
  function sampleParticle(p, t, spanW, spanH) {
    var x = (p.u - 0.5) * spanW;
    var z = (p.v - 0.5) * spanH;
    var y = p.y;
    var alpha, sizeMul;
    if (p.kind === 0) {
      var th = p.omega * t + p.p1;
      x += p.ax * Math.sin(th);
      z += p.az * Math.sin(2 * th) * 0.5;
      y += p.ay * Math.sin(th * 1.7 + p.p2);
      var b1 = 0.5 + 0.5 * Math.sin(p.wf * t + p.pf);
      var b2 = 0.5 + 0.5 * Math.sin(p.wf * 2.17 * t + p.pf * 1.9 + 1.3);
      var br = 0.86 * b1 + 0.14 * b2;
      alpha = 0.35 + 0.50 * br;
      sizeMul = 0.92 + 0.10 * br;
    } else {
      var th2 = p.omega * t + p.p1;
      x += p.ax * Math.sin(th2);
      z += p.az * Math.sin(th2 * 0.7 + p.p2);
      var tw = 0.5 + 0.5 * Math.sin(p.wf * t + p.pf);
      var g = Math.pow(tw, 2.2);
      alpha = 0.80 * g;
      sizeMul = 0.78 + 0.42 * g;
    }
    return { x: x, y: y, z: z, alpha: alpha, sizeMul: sizeMul };
  }

  /* ── 상태 ─────────────────────────────────────────────────────────────────── */
  var state = {
    scene: null, points: null, geo: null, mat: null,
    attached: false, time: 0, spanW: 22.0, spanH: 12.375,
    viewportH: 720, viewportOverride: 0,
    gain: 1.0, foamGain: 1.0,
    list: [], fireflyCount: 0, foamCount: 0, goldCount: 0, mintCount: 0,
    opts: null
  };

  var VERT = [
    'attribute vec3 aColor;',
    'attribute float aSize;',
    'attribute vec4 aMotion;',   /* x: ax  y: ay  z: az  w: omega */
    'attribute vec4 aPhase;',    /* x: p1  y: p2  z: pf  w: wf */
    'attribute float aKind;',    /* 0 = firefly, 1 = foam */
    'uniform float uTime;',
    'uniform float uViewportH;',
    'uniform float uGain;',
    'uniform float uFoamGain;',
    'varying vec3 vColor;',
    'varying float vAlpha;',
    'varying float vKind;',
    '',
    'void main() {',
    '  vec3 p = position;',
    '  float alpha;',
    '  float sizeMul;',
    '  if (aKind < 0.5) {',
    '    /* 반딧불: 8자(lemniscate) 완만 부유 + 상하 미세 부유 + sin breathe */',
    '    float th = aMotion.w * uTime + aPhase.x;',
    '    p.x += aMotion.x * sin(th);',
    '    p.z += aMotion.z * sin(2.0 * th) * 0.5;',
    '    p.y += aMotion.y * sin(th * 1.7 + aPhase.y);',
    '    float b1 = 0.5 + 0.5 * sin(aPhase.w * uTime + aPhase.z);',
    '    float b2 = 0.5 + 0.5 * sin(aPhase.w * 2.17 * uTime + aPhase.z * 1.9 + 1.3);',
    '    float br = 0.86 * b1 + 0.14 * b2;',
    '    alpha = 0.35 + 0.50 * br;',
    '    sizeMul = 0.92 + 0.10 * br;',
    '    vColor = aColor * uGain;',
    '  } else {',
    '    /* 포말 글로인트: 잔잔한 표류 + pow-트윙클 */',
    '    float th2 = aMotion.w * uTime + aPhase.x;',
    '    p.x += aMotion.x * sin(th2);',
    '    p.z += aMotion.z * sin(th2 * 0.7 + aPhase.y);',
    '    float tw = 0.5 + 0.5 * sin(aPhase.w * uTime + aPhase.z);',
    '    float g = pow(tw, 2.2);',
    '    alpha = 0.80 * g;',
    '    sizeMul = 0.78 + 0.42 * g;',
    '    vColor = aColor * uFoamGain;',
    '  }',
    '  vAlpha = alpha;',
    '  vKind = aKind;',
    '  vec4 mv = modelViewMatrix * vec4(p, 1.0);',
    '  gl_Position = projectionMatrix * mv;',
    '  /* 직교(ortho)·원근(perspective) 공용 세계 크기 → 픽셀 크기 */',
    '  float ortho = step(0.5, projectionMatrix[3][3]);',
    '  float pxPerWu = abs(projectionMatrix[1][1]) * uViewportH * 0.5;',
    '  float perspAtten = 1.0 / max(0.05, -mv.z);',
    '  float atten = mix(perspAtten, 1.0, ortho);',
    '  gl_PointSize = clamp(aSize * sizeMul * pxPerWu * atten, 1.0, 128.0);',
    '}'
  ].join('\n');

  var FRAG = [
    'uniform float uFoamStretch;',
    'varying vec3 vColor;',
    'varying float vAlpha;',
    'varying float vKind;',
    '',
    'void main() {',
    '  vec2 q = (gl_PointCoord - vec2(0.5)) * 2.0;   /* -1..1 */',
    '  float r;',
    '  float a;',
    '  vec3 rgb;',
    '  if (vKind < 0.5) {',
    '    /* 반딧불: 백열 코어 + 색 글로우 헤일로 (가산 발광) */',
    '    r = length(q);',
    '    if (r > 1.0) discard;',
    '    float r2 = r * r;',
    '    float core = exp(-r2 * 18.0);',
    '    float mid  = exp(-r2 * 5.5);',
    '    float halo = exp(-r2 * 2.2) * (1.0 - smoothstep(0.70, 1.0, r));',
    '    float glow = core + 0.40 * mid + 0.20 * halo;',
    '    vec3 col = mix(vColor, vec3(1.0, 0.98, 0.94), clamp(core * 0.48, 0.0, 1.0));',
    '    rgb = col * glow;',
    '    a = vAlpha;',
    '  } else {',
    '    /* 포말 글로인트: 가로로 긴 렌즈형 타원 — 부드럽게 0으로 떨어지는 가산 섬광 */',
    '    /* 점 스프라이트는 정사각형: 가로 = aSize, 세로 = aSize/stretch 로 압축해 타원 */',
    '    vec2 f = vec2(q.x, q.y * uFoamStretch);',
    '    r = length(f);',
    '    if (r > 1.0) discard;',
    '    float base = max(0.0, 1.0 - r);',
    '    float g = pow(base, 2.2) * 0.80 + exp(-r * r * 30.0) * 0.65;',
    '    rgb = vColor * (g * 1.10);',
    '    a = vAlpha;',
    '  }',
    '  a = clamp(a, 0.0, 1.0);',
    '  if (a * max(rgb.r, max(rgb.g, rgb.b)) < 0.002) discard;',
    '  /* CustomBlending(One, One) + 프리멀티플라이 가산 — 투명 캔버스(DOM 배경)에서도 배경을 깎지 않음 */',
    '  gl_FragColor = vec4(rgb * a, 0.0);',
    '}'
  ].join('\n');

  /* ── attach(scene, spanW, spanH, opts?) ──────────────────────────────────── */
  function attach(scene, spanW, spanH, opts) {
    if (!scene || typeof scene.add !== 'function') return false;
    if (typeof THREE === 'undefined') return false;
    opts = opts || {};
    if (state.attached) dispose();

    var sw = +spanW, sh = +spanH;
    if (!isFinite(sw) || sw <= 0) sw = PRESET.spanWuDefault[0];
    if (!isFinite(sh) || sh <= 0) sh = PRESET.spanWuDefault[1];

    var list = buildParticles(opts);
    var n = list.length;
    var pos = new Float32Array(n * 3);
    var col = new Float32Array(n * 3);
    var size = new Float32Array(n);
    var mot = new Float32Array(n * 4);
    var pha = new Float32Array(n * 4);
    var knd = new Float32Array(n);

    var gold = 0, mint = 0, ff = 0, fo = 0;
    for (var i = 0; i < n; i++) {
      var p = list[i];
      var xz = uvToLocal(p.u, p.v, sw, sh);
      pos[i * 3] = xz[0]; pos[i * 3 + 1] = p.y; pos[i * 3 + 2] = xz[1];
      var c = p.color === 'gold' ? COL_GOLD : (p.color === 'mint' ? COL_MINT : COL_FOAM);
      col[i * 3] = c[0]; col[i * 3 + 1] = c[1]; col[i * 3 + 2] = c[2];
      size[i] = p.size;
      mot[i * 4] = p.ax; mot[i * 4 + 1] = p.ay; mot[i * 4 + 2] = p.az; mot[i * 4 + 3] = p.omega;
      pha[i * 4] = p.p1; pha[i * 4 + 1] = p.p2; pha[i * 4 + 2] = p.pf; pha[i * 4 + 3] = p.wf;
      knd[i] = p.kind;
      if (p.kind === 0) { ff++; if (p.color === 'gold') gold++; else mint++; } else fo++;
    }

    var geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('aColor', new THREE.BufferAttribute(col, 3));
    geo.setAttribute('aSize', new THREE.BufferAttribute(size, 1));
    geo.setAttribute('aMotion', new THREE.BufferAttribute(mot, 4));
    geo.setAttribute('aPhase', new THREE.BufferAttribute(pha, 4));
    geo.setAttribute('aKind', new THREE.BufferAttribute(knd, 1));

    state.gain = (opts.gain != null && isFinite(opts.gain)) ? +opts.gain : 1.0;
    state.foamGain = (opts.foamGain != null && isFinite(opts.foamGain)) ? +opts.foamGain : 1.0;
    state.viewportOverride = (opts.viewportH > 0) ? +opts.viewportH : 0;
    state.viewportH = opts.viewportH > 0 ? +opts.viewportH : state.viewportH;

    var uniforms = {
      uTime: { value: 0 },
      uViewportH: { value: opts.viewportH > 0 ? +opts.viewportH : 720 },
      uGain: { value: state.gain },
      uFoamGain: { value: state.foamGain },
      uFoamStretch: { value: PRESET.foam.stretch }
    };
    var mat = new THREE.ShaderMaterial({
      uniforms: uniforms,
      vertexShader: VERT,
      fragmentShader: FRAG,
      transparent: true,
      depthTest: true,
      depthWrite: false,
      /* 가산: 프리멀티플라이 rgb 를 One/One 으로 더하고 알파 채널은 0 유지
         → 불투명 캔버스(게임 3D)든 투명 캔버스(DOM 배경 합성)든 순수 가산 발광 */
      blending: THREE.CustomBlending,
      blendEquation: THREE.AddEquation,
      blendSrc: THREE.OneFactor,
      blendDst: THREE.OneFactor,
      blendEquationAlpha: THREE.AddEquation,
      blendSrcAlpha: THREE.ZeroFactor,
      blendDstAlpha: THREE.OneFactor,
      vertexColors: false
    });
    mat.toneMapped = false;

    var points = new THREE.Points(geo, mat);
    points.name = 'JIU_ISLAND_V2_ENV_ALIVE_POINTS';
    points.frustumCulled = false;
    points.renderOrder = 8;
    points.matrixAutoUpdate = false;
    scene.add(points);

    state.scene = scene; state.points = points; state.geo = geo; state.mat = mat;
    state.list = list; state.attached = true;
    state.spanW = sw; state.spanH = sh;
    state.time = 0;
    state.fireflyCount = ff; state.foamCount = fo;
    state.goldCount = gold; state.mintCount = mint;
    state.opts = opts;
    state.uniforms = uniforms;
    return true;
  }

  /* ── tick(dt) — uTime 누적만 (입자 버퍼 갱신 0) ──────────────────────────── */
  function tick(dt) {
    if (!state.attached) return 0;
    var d = +dt;
    if (!isFinite(d) || d < 0) d = 0;
    if (d > 0.25) d = 0.25;
    state.time += d;
    if (state.time > 3600) state.time -= 3600;     /* sin 정밀도 보호 (1시간 주기 래핑) */
    state.uniforms.uTime.value = state.time;

    /* 뷰포트 높이(드로잉 버퍼 px) 자동 추적 — DPR 변화에도 점 크기 정합 */
    var vh = state.viewportOverride;
    if (!vh) {
      var h = (typeof root.innerHeight === 'number' && root.innerHeight > 0) ? root.innerHeight : 720;
      var dpr = (typeof root.devicePixelRatio === 'number' && root.devicePixelRatio > 0) ? Math.min(root.devicePixelRatio, 2) : 1;
      vh = h * dpr;
    }
    if (vh !== state.viewportH) {
      state.viewportH = vh;
      state.uniforms.uViewportH.value = vh;
    }
    return state.time;
  }

  /* ── dispose() — 장면에서 제거 + GPU 자원 반납 (잔여 객체 0) ─────────────── */
  function dispose() {
    if (state.points) {
      if (state.scene && typeof state.scene.remove === 'function') state.scene.remove(state.points);
      if (state.geo && typeof state.geo.dispose === 'function') state.geo.dispose();
      if (state.mat && typeof state.mat.dispose === 'function') state.mat.dispose();
    }
    state.scene = null; state.points = null; state.geo = null; state.mat = null;
    state.uniforms = null;
    state.attached = false; state.time = 0;
    state.list = []; state.fireflyCount = 0; state.foamCount = 0;
    state.goldCount = 0; state.mintCount = 0;
    state.opts = null;
    return true;
  }

  /* ── 검증·디버그 헬퍼 ───────────────────────────────────────────────────── */
  function setTime(sec) {
    if (!state.attached) return 0;
    var t = +sec; if (!isFinite(t)) return state.time;
    state.time = t;
    state.uniforms.uTime.value = t;
    return t;
  }
  function setViewport(hPx) {
    var v = +hPx; if (!isFinite(v) || v <= 0) return state.viewportH;
    state.viewportOverride = v;
    state.viewportH = v;
    if (state.uniforms) state.uniforms.uViewportH.value = v;
    return v;
  }
  function setGain(g, fg) {
    if (isFinite(g)) { state.gain = +g; if (state.uniforms) state.uniforms.uGain.value = state.gain; }
    if (isFinite(fg)) { state.foamGain = +fg; if (state.uniforms) state.uniforms.uFoamGain.value = state.foamGain; }
    return { gain: state.gain, foamGain: state.foamGain };
  }
  function stats() {
    var foamAnchors = [], sites = [];
    if (state.list.length) {
      var seen = {};
      for (var i = 0; i < state.list.length; i++) {
        var p = state.list[i];
        if (!seen[p.site]) {
          seen[p.site] = 1;
          if (p.kind === 0) sites.push(p.site);
          else foamAnchors.push([+p.u.toFixed(4), +p.v.toFixed(4)]);
        }
      }
    }
    return {
      version: VERSION, attached: state.attached,
      drawCalls: state.attached ? 1 : 0,
      particles: state.list.length,
      fireflies: state.fireflyCount, foam: state.foamCount,
      gold: state.goldCount, mint: state.mintCount,
      spanW: state.spanW, spanH: state.spanH,
      time: +state.time.toFixed(4),
      viewportH: state.viewportH,
      gain: state.gain, foamGain: state.foamGain,
      hasPoints: !!state.points, inScene: !!(state.scene && state.points && state.points.parent === state.scene),
      sites: sites
    };
  }
  function particles() {
    var out = [], i;
    for (i = 0; i < state.list.length; i++) {
      var p = state.list[i], o = {};
      for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k)) o[k] = p[k];
      var xz = uvToLocal(p.u, p.v, state.spanW, state.spanH);
      o.x = xz[0]; o.z = xz[1];
      out.push(o);
    }
    return out;
  }
  function sample(t) {
    var out = [], tt = (t == null) ? state.time : +t;
    for (var i = 0; i < state.list.length; i++) {
      var p = state.list[i];
      var s = sampleParticle(p, tt, state.spanW, state.spanH);
      s.kind = p.kind; s.site = p.site; s.color = p.color; s.u = p.u; s.v = p.v; s.size = p.size * s.sizeMul;
      out.push(s);
    }
    return out;
  }

  var api = {
    VERSION: VERSION,
    PRESET: PRESET,
    attach: attach,
    tick: tick,
    dispose: dispose,
    setTime: setTime,
    setViewport: setViewport,
    setGain: setGain,
    stats: stats,
    particles: particles,
    sample: sample,
    sampleParticle: sampleParticle,
    uvToLocal: uvToLocal,
    attached: function () { return state.attached; },
    time: function () { return state.time; },
    object: function () { return state.points; }
  };

  root.JIU_ISLAND_V2_ENV_ALIVE = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
