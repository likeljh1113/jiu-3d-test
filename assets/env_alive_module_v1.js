/* ═══════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D v5.6.27 — 대륙 6맵 실시간 환경 생동감 모듈  `env_alive_module_v1.js`
   ───────────────────────────────────────────────────────────────────────────────
   ① 태초의 섬     : 폭포 물살·포말 흐름 + 해안선 파도 + 세계수 금빛 빛입자
   1.4 끝없는 대교 : 청록 이중 파도 너울 + 교각/밑단 흰 포말 철썩 + 화로 불빛 수면 일렁임 + 미세 물보라
   1.5 관문길      : 시냇물 반짝임 + 화로/모닥불 불씨 + 나뭇잎 낙엽
   ③ 백은의 성채   : 해자 잔물결 + 성벽 횃불 일렁임 + 은빛 빛먼지
   3.5 벚꽃길      : 벚꽃잎 대각선 흩날림 (+ 시냇물 반짝임 · 등불)
   ④ 요정의 안개숲 : 낮은 안개 레이어 흐름 + 민트/에메랄드 반딧불이 (+ 연못 잔물결 · 모닥불)

   · 0 크레딧 · 외부 라이브러리 0 · 단일 JS (WebGL1 + Canvas2D) — THREE.js 없이 DOM 배경 위에 겹침
   · 화면 전체 WebGL 캔버스 1장(가산광: rgb=빛, a=0 → 배경 DOM 타일을 덮지 않고 빛만 더함)
     + 2D 캔버스 1장(입자: 금빛 빛입자·물보라·불씨·낙엽·벚꽃잎·반딧불이·은빛 먼지)
   · 마스크(환경 맵) — `assets/env_alive/{key}_env_v1.png` (RGBA: R 물 · G 포말 띠 · B 불꽃 열원 · A 영역)
     없으면 맵 미니맵에서 자동 분류(폴백) — 단일 JS 만 붙여도 동작.
   · 절전(lite): 입자 50% 감량 + 격자 반짝임 성김 + 2차 노이즈 옥타브/반사 2탭 생략. 'auto' = 프레임 시간 감지.

   ── 붙이는 법 (v5.6.27 index.html) ───────────────────────────────────────────
     <script src="assets/env_alive_module_v1.js"></script>      // (또는 인라인)
     // 초기화(선택): JIU_ENV_ALIVE.configure({ maskBase: 'assets/env_alive/', lite: 'auto' });
     // 매 프레임(전투 화면일 때만 active=true):
     JIU_ENV_ALIVE.frame(tSec, state.island.bg, state.map, state.playing && state.view === 'battle');
     //   state.island.bg = { bx, by, bgW, bgH }  ← 기존 islandAliveDraw(t, bg) 와 같은 아핀!
   ═══════════════════════════════════════════════════════════════════════════════ */
(function (G) {
  'use strict';
  var VERSION = 'env_alive_v1.0';

  /* ── 맵별 연출 파라미터 ─────────────────────────────────────────────────────
     wave  : [너울 진폭, k1(λ1), 속도1, k2(λ2), 속도2]   ← q = world px × 0.01 단위
     dirs  : [d1x,d1y, d2x,d2y] 두 파도 진행 방향(단위)
     sparkle/foam/flow/fog/fire/areaTw/refl/sheen : 각 연출 세기
     sparkGrid : 반짝임 격자 크기(q) — 0.42 = 42 world px
     colW/colF/colA/colG : 파도빛 / 불빛 / 영역 빛가루 / 안개 색
     particles : [종류, 개수]  gold·spray·leaf·ember·dust·petal·firefly */
  var DEF = {
    island: {
      /* v5.6.55: ① 새 태초의 섬 v2 (SPAN 22 · 4224×2376 최소 마스크) 전용 env 마스크 재빌드 — 남동 바다·얕은 여울·북쪽 샘·개울 18.33% (구 island_env_v1/island_flow_v1 = 옛 섬 물가 좌표 → 폐기) */
      name: '① 태초의 섬 v2', world: [27104, 15246], mask: 'island_v2_env_v1.png?v=5655', flow: null,
      mini: 'assets/maps/island_v2/minimap.jpg',
      water: { br: 10, gr: 2, bgAbs: 50, vmin: 45, smin: 30 },
      wave: [0.22, 1.60, 1.35, 2.60, 1.75], dirs: [-0.42, 0.91, 0.86, 0.51],
      sparkle: 0.42, foam: 0.72, flowAmp: 0.0, fog: 0.0, fire: 0.45, areaTw: 0.0, refl: 0.35, sheen: 0.06, sparkGrid: 0.42,
      colW: [0.55, 0.92, 0.95], colF: [1.0, 0.62, 0.26], colA: [1.0, 0.80, 0.34], colG: [0.75, 0.95, 0.95],
      particles: [['gold', 84]]
    },
    bridge: {
      name: '1.4 끝없는 대교', world: [27104, 15246], mask: 'bridge_env_v4.png?v=5653', flow: null,
      mini: 'assets/maps/bridge_v2/minimap.jpg',
      water: { br: 12, gr: 4, bgAbs: 45, vmin: 45, smin: 30 },
      wave: [0.40, 1.75, 1.30, 1.30, 0.92], dirs: [-0.50, 0.87, 0.87, 0.50],
      sparkle: 0.42, foam: 0.82, flowAmp: 0.0, fog: 0.0, fire: 0.46, areaTw: 0.0, refl: 0.55, sheen: 0.04, sparkGrid: 0.42,
      colW: [0.32, 0.86, 0.86], colF: [1.0, 0.60, 0.24], colA: [0, 0, 0], colG: [0.75, 0.95, 0.95],
      particles: [['spray', 220], ['ember', 120]]
    },
    highway: {
      name: '1.5 관문길', world: [27104, 15246], mask: 'highway_env_v1.png', flow: null,
      mini: 'assets/maps/gateway_v4/minimap.jpg',
      water: { br: 12, gr: 4, bgAbs: 40, vmin: 45, smin: 28 },
      wave: [0.18, 1.80, 2.10, 2.90, 2.60], dirs: [-0.92, 0.39, -0.39, -0.92],
      sparkle: 0.85, foam: 0.60, flowAmp: 0.0, fog: 0.0, fire: 0.75, areaTw: 0.0, refl: 0.40, sheen: 0.08, sparkGrid: 0.42,
      colW: [0.62, 0.95, 0.92], colF: [1.0, 0.62, 0.26], colA: [0, 0, 0], colG: [0.75, 0.95, 0.95],
      particles: [['leaf', 1300], ['ember', 320]]
    },
    silver_citadel: {
      name: '③ 백은의 성채', world: [27104, 15246], mask: 'silver_citadel_env_v1.png', flow: null,
      mini: 'assets/maps/silver_v4/minimap.jpg',
      water: { br: 22, gr: 10, bgAbs: 30, vmin: 60, smin: 55 },
      wave: [0.18, 2.00, 1.70, 3.00, 2.30], dirs: [0.45, 0.89, -0.89, 0.45],
      sparkle: 0.45, foam: 0.55, flowAmp: 0.0, fog: 0.0, fire: 0.80, areaTw: 0.50, refl: 0.40, sheen: 0.07, sparkGrid: 0.42,
      colW: [0.72, 0.92, 1.0], colF: [1.0, 0.64, 0.28], colA: [0.85, 0.92, 1.0], colG: [0.75, 0.95, 0.95],
      particles: [['dust', 1300]]
    },
    cherry_path: {
      /* v5.6.40 #83292(2919): 구 2×10 «3.5 벚꽃길»(world 1792×5040) 마스크 → 11×11 «벚꽃 초원»(27104×15246) 으로 재빌드.
         구 설정에서는 k=bgW/1792=5.87 이라 벚꽃잎이 60~106px 반지름의 거대 분홍 타원으로 잘못 그려졌다(2919 화면 타원 2개의 원인). */
      name: '3.5 벚꽃길 (벚꽃 초원 11×11)', world: [27104, 15246], mask: 'cherry_path_env_v3.png', flow: null,
      mini: 'assets/maps/cherry_v3/minimap.jpg',
      water: { br: 12, gr: 4, bgAbs: 40, vmin: 45, smin: 30 },
      wave: [0.16, 5.20, 3.40, 8.00, 4.20], dirs: [-0.95, 0.30, -0.30, -0.95],
      sparkle: 0.75, foam: 0.65, flowAmp: 0.0, fog: 0.0, fire: 0.70, areaTw: 0.35, refl: 0.35, sheen: 0.09, sparkGrid: 0.30,
      colW: [0.65, 0.95, 0.97], colF: [1.0, 0.64, 0.28], colA: [1.0, 0.75, 0.86], colG: [0.75, 0.95, 0.95],
      particles: [['petal', 150]]
    },
    fairy_forest: {
      name: '④ 요정의 안개숲', world: [27104, 15246], mask: 'fairy_forest_env_v3.png', flow: null,
      mini: 'assets/maps/fairy_v2/minimap.jpg',
      water: { br: 34, gr: 22, bgAbs: 40, vmin: 80, smin: 55 },
      wave: [0.13, 4.50, 2.10, 7.00, 2.80], dirs: [0.60, 0.80, -0.80, 0.60],
      sparkle: 0.60, foam: 0.55, flowAmp: 0.0, fog: 0.0, fire: 0.56, areaTw: 0.55, refl: 0.45, sheen: 0.10, sparkGrid: 0.55,
      colW: [0.52, 0.95, 0.88], colF: [1.0, 0.62, 0.28], colA: [0.55, 1.0, 0.78], colG: [0.72, 0.96, 0.92],
      particles: [['firefly', 160]]
    },
    /* v5.6.39: 🕸 거미굴 B1 · B2 (6×6) — 미세 빛먼지 + 거미줄 포자 (전투 방해 0 · area 풀만 사용) */
    spider_b1: {
      name: '🕸 거미굴 B1', world: [14784, 8316], mask: 'spider_b1_env_v1.png', flow: null,
      mini: 'assets/maps/spider_b1/minimap.jpg',
      water: { br: 40, gr: 30, bgAbs: 30, vmin: 120, smin: 80 },
      wave: [0.10, 4.5, 1.4, 7.0, 1.8], dirs: [0.6, 0.8, -0.8, 0.6],
      sparkle: 0.0, foam: 0.0, flowAmp: 0.0, fog: 0.0, fire: 0.0, areaTw: 0.16, refl: 0.0, sheen: 0.0, sparkGrid: 0.60,
      colW: [0.32, 0.86, 0.86], colF: [0.45, 0.75, 0.75], colA: [0.42, 0.82, 0.92], colG: [0.62, 0.90, 0.96],
      particles: [['dust', 64], ['firefly', 16]]
    },
    spider_b2: {
      name: '🕸 거미굴 B2', world: [14784, 8316], mask: 'spider_b2_env_v1.png', flow: null,
      mini: 'assets/maps/spider_b2/minimap.jpg',
      water: { br: 40, gr: 30, bgAbs: 30, vmin: 120, smin: 80 },
      wave: [0.10, 4.5, 1.4, 7.0, 1.8], dirs: [0.6, 0.8, -0.8, 0.6],
      sparkle: 0.0, foam: 0.0, flowAmp: 0.0, fog: 0.0, fire: 0.0, areaTw: 0.22, refl: 0.0, sheen: 0.0, sparkGrid: 0.60,
      colW: [0.32, 0.86, 0.86], colF: [0.55, 0.45, 0.85], colA: [0.66, 0.52, 0.96], colG: [0.70, 0.60, 0.98],
      particles: [['dust', 72], ['firefly', 22]]
    },
    /* v5.6.40: 🌨️ 백야의 설원 15×15 신규 필드 — 2겹 대각선 눈빨 · 입김 · 화로 6기 불씨/연기 · 얼음 반짝임 · 눈 발자국 데칼 풀(alive_mask.R) */
    winter_field: {
      name: '🌨️ 백야의 설원', world: [27104, 15246], mask: 'winter_field_env_v3.png', flow: null,
      snow: 'winter_field_snow_v2.png', winter: true,
      mini: 'assets/maps/winter_v2/minimap.jpg',
      water: { br: 12, gr: 4, bgAbs: 40, vmin: 45, smin: 30 },
      wave: [0.10, 2.40, 0.85, 4.10, 1.30], dirs: [-0.42, 0.91, 0.86, 0.51],
      sparkle: 0.62, foam: 0.0, flowAmp: 0.0, fog: 0.10, fire: 0.86, areaTw: 0.30, refl: 0.32, sheen: 0.10, sparkGrid: 0.26,
      colW: [0.62, 0.86, 1.0], colF: [1.0, 0.64, 0.26], colA: [0.72, 0.90, 1.0], colG: [0.78, 0.88, 1.0],
      particles: [['ember', 72], ['snowdust', 60], ['smoke', 20]]
    }
  };
  /* ── v5.6.40 🌨️ 설원 레이어 상태 (발자국 데칼 풀 · 2겹 눈빨 · 입김 · 바람 눈가루) ── */
  var WINTER = { key: null, prints: [], tracked: {}, breaths: [], spr: null, lastT: 0, stats: { stamps: 0, denied: 0, snowflakes: 0, breaths: 0, printsDrawn: 0 } };
  var WINTER_STEP_PX = 120, WINTER_FOOT_PX = 25, WINTER_POOL_MAX = 128, WINTER_POOL_LITE = 64;

  /* ── 상태 ── */
  var cfg = { maskBase: 'assets/env_alive/', masks: {}, lite: 'auto', dprCap: 1.0, zIndex: 1, parent: null, forceFallback: false };
  var S = {
    inited: false, gl: null, glc: null, fx: null, ctx: null, prog: null, buf: null, loc: null, zeroTex: null,
    w: 0, h: 0, dpr: 1, cur: null, sets: {}, order: [], lite: false, liteManual: null,
    frames: 0, drawnAt: 0, drawMs: 0, ema: 16, slow: 0, fast: 0, err: null, lastT0: null, shown: false,
    stats: { maskLoadMs: 0, buildMs: 0 }
  };

  /* ── WebGL 셰이더 ─────────────────────────────────────────────────────────── */
  var VS = 'attribute vec2 aPos; varying vec2 vScr; void main(){ vScr = vec2(aPos.x*0.5+0.5, 0.5-aPos.y*0.5); gl_Position = vec4(aPos,0.0,1.0); }';
  var FS = [
    '#ifdef GL_FRAGMENT_PRECISION_HIGH', 'precision highp float;', '#else', 'precision mediump float;', '#endif',
    'varying vec2 vScr;',
    'uniform sampler2D uMask, uMask2;',
    'uniform vec2 uRes, uOff, uBg, uWorld;',
    'uniform float uTime, uPx;',
    'uniform vec4 uP0, uP1, uP2, uP3, uDir;',
    'uniform vec3 uColW, uColF, uColA, uColG;',
    'float h21(vec2 p){ p = fract(p*vec2(127.1,311.7)); p += dot(p, p+34.56); return fract(p.x*p.y); }',
    'float vnoise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.0-15.0)+10.0);',   /* v5.6.43 #85345/#85495: 3차(quintic) 보간 — 격자 경계 미분 0 → 회전 사각 격자선 0% */
    '  float a=h21(i), b=h21(i+vec2(1.0,0.0)), c=h21(i+vec2(0.0,1.0)), d=h21(i+vec2(1.0,1.0));',
    '  return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }',
    'void main(){',
    '  vec2 css = (vScr * uRes) / uPx;',
    '  vec2 uv = (css - uOff) / uBg;',
    '  if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) discard;',
    '  vec4 M = texture2D(uMask, uv);',
    '  float water = M.r, shore = M.g, fire = M.b, area = M.a;',
    '  float fall = texture2D(uMask2, uv).r;',
    '  if (water + shore + fire + area + fall < 0.004) discard;',
    '  vec2 wp = uv * uWorld;',
    '  vec2 q = wp * 0.01;',
    '  float t = uTime;',
    '  bool lite = uP3.w > 0.5;',
    '  vec3 glow = vec3(0.0);',
    '  float nA = vnoise(q * 0.9 + vec2(t * 0.10, 0.0));',
    '  float nB = vnoise(q * 2.1 + vec2(0.0, -t * 0.16) + 3.7);',
    /* ① 수면 파도 너울 + 잔물결 + 반짝임 */
    '  if (water > 0.002) {',
    '    vec2 perp = vec2(-uDir.y, uDir.x);',
    '    vec2 perp2 = vec2(-uDir.w, uDir.z);',
    '    float wA = vnoise(vec2(dot(q, uDir.xy) * 0.34 - t * 0.14, dot(q, perp) * 0.85) + 4.0);',
    '    float wB = vnoise(vec2(dot(q, uDir.zw) * 0.30 - t * 0.10, dot(q, perp2) * 0.80) + 9.3);',
    '    float ph1 = dot(q, uDir.xy) * uP0.y - t * uP0.z + wA * 1.5;',
    '    float ph2 = dot(q, uDir.zw) * uP0.w - t * uP1.x + wB * 1.6;',
    '    float s1 = clamp(sin(ph1) * 0.5 + 0.5, 0.0, 1.0);',
    '    float s2 = clamp(sin(ph2) * 0.5 + 0.5, 0.0, 1.0);',
    '    float br1 = smoothstep(0.36, 0.80, vnoise(vec2(dot(q, uDir.xy) * 2.4 - t * 0.55, dot(q, perp) * 1.7) + 5.0));',
    '    float br2 = smoothstep(0.38, 0.82, vnoise(vec2(dot(q, uDir.zw) * 2.2 - t * 0.45, dot(q, perp2) * 1.6) + 12.0));',
    '    float cg1 = vnoise(vec2(dot(q, uDir.xy) * 7.0 - t * 1.2, dot(q, perp) * 6.0) + 2.0);',
    '    float cg2 = vnoise(vec2(dot(q, uDir.zw) * 7.5 - t * 1.0, dot(q, perp2) * 6.5) + 8.0);',
    '    float l1 = pow(s1, 170.0) * (0.25 + 0.75 * br1);',
    '    float l2 = pow(s2, 190.0) * (0.25 + 0.75 * br2);',
    '    float f1 = smoothstep(0.42, 0.78, cg1) * pow(s1, 22.0);',
    '    float f2 = smoothstep(0.44, 0.80, cg2) * pow(s2, 26.0);',
    '    float sw = pow(s1, 5.0) * 0.55 + pow(s2, 6.0) * 0.45;',
    '    float crest = (l1 + l2) * 0.95 + (f1 + f2) * 0.62;',
    '    glow += vec3(0.80, 0.975, 0.995) * crest * water * uP0.x;',
    '    glow += uColW * sw * water * uP0.x * 0.24;',
    '    float breathe = 0.5 + 0.5 * sin(t * 1.3 + nA * 6.283 + q.x * 1.7 + q.y * 1.1);',
    '    glow += uColW * water * uP3.x * (0.40 + 0.60 * breathe);',
    '    vec2 sg = q / uP3.y + vec2(t * 0.06, t * 0.045) + vec2(nA * 0.6, 0.0);',
    '    vec2 gi = floor(sg), gf = fract(sg);',
    '    float hs = h21(gi);',
    '    float tw = pow(clamp(sin(t * (1.6 + hs * 3.4) + hs * 43.0), 0.0, 1.0), 22.0) * step(0.55, hs);',
    '    vec2 cp = vec2(h21(gi + 1.3), h21(gi + 5.1)) * 0.6 + 0.2;',
    '    float dd = length(gf - cp - vec2(nA, nB) * 0.08);',
    '    float sp = tw * smoothstep(0.20, 0.02, dd);',
    '    if (!lite) {',
    '      vec2 sg2 = q / (uP3.y * 0.55) + vec2(-t * 0.05, t * 0.03) + 17.3;',
    '      vec2 gi2 = floor(sg2), gf2 = fract(sg2);',
    '      float hs2 = h21(gi2 + 9.1);',
    '      float tw2 = pow(clamp(sin(t * (1.2 + hs2 * 2.8) + hs2 * 31.0 + 2.0), 0.0, 1.0), 26.0) * step(0.62, hs2);',
    '      vec2 cp2 = vec2(h21(gi2 + 4.7), h21(gi2 + 6.3)) * 0.6 + 0.2;',
    '      sp += tw2 * smoothstep(0.16, 0.02, length(gf2 - cp2)) * 0.7;',
    '    }',
    '    glow += vec3(1.0, 0.98, 0.90) * sp * water * (0.30 + 0.70 * clamp(crest, 0.0, 1.0)) * uP1.y;',
    '  }',
    /* ② 해안·교각 포말 (물 가장자리 띠에서 철썩) */
    '  if (shore > 0.002) {',
    '    float lap = 0.5 + 0.5 * sin(t * 1.85 + nA * 8.0 + dot(q, uDir.xy) * 2.2);',
    '    float fn = vnoise(q * 5.5 + vec2(t * 0.35, -t * 0.22)) * 0.62;',
    '    if (!lite) fn += vnoise(q * 11.0 - vec2(t * 0.5, t * 0.1)) * 0.38; else fn += 0.19;',
    '    float foam = smoothstep(0.30, 0.92, shore * (0.50 + 0.50 * lap)) * (0.50 + 0.50 * fn);',
    '    glow += vec3(0.92, 0.985, 1.0) * foam * (0.55 + 0.45 * lap) * uP1.z;',
    '    float rim = smoothstep(0.25, 0.75, shore) * smoothstep(0.16, 0.0, abs(shore - 0.55));',
    '    glow += vec3(0.85, 0.96, 1.0) * rim * (0.35 + 0.65 * lap) * uP1.z * 0.5;',
    '  }',
    /* ③ 폭포·여울 물살 (island flow) */
    '  if (fall > 0.004) {',
    '    float lines = 0.5 + 0.5 * sin(wp.x * 0.55 + vnoise(vec2(wp.x * 0.045, wp.y * 0.018 + t * 0.9)) * 9.0);',
    '    float fy = fract(wp.y * (1.0 / 260.0) - t * 1.55 + vnoise(vec2(wp.x * 0.03, 0.0)) * 1.4);',
    '    float streak = pow(clamp(1.0 - fy, 0.0, 1.0), 4.0);',
    '    float surge = 0.52 + 0.48 * streak * (0.55 + 0.45 * lines);',
    '    glow += vec3(0.50, 0.88, 1.0) * fall * surge * uP1.w;',
    '    float boil = pow(vnoise(q * 9.0 + vec2(t * 0.8, -t * 1.4)), 3.0);',
    '    glow += vec3(0.85, 0.97, 1.0) * fall * boil * uP1.w * 0.40;',
    '  }',
    /* ④ 화로·횃불 일렁임 + 수면 반사 */
    '  if (fire > 0.003 && uP2.y > 0.001) {',
    '    float fl = 0.72 + 0.28 * sin(t * 11.0 + fire * 9.0) * sin(t * 6.3 + fire * 23.0 + 1.0);',
    '    glow += uColF * fire * fl * uP2.y;',
    '  }',
    '  if (water > 0.002 && uP2.w > 0.001) {',
    '    vec2 o1 = (vec2(sin(t * 2.3 + wp.y * 0.06) * 10.0, -30.0)) / uWorld;',
    '    float rf = texture2D(uMask, uv + o1).b * 0.62;',
    '    if (!lite) {',
    '      vec2 o2 = (vec2(sin(t * 1.6 + wp.y * 0.05 + 1.7) * 15.0, -62.0)) / uWorld;',
    '      rf += texture2D(uMask, uv + o2).b * 0.45;',
    '    }',
    '    float shimmer = 0.45 + 0.55 * (0.5 + 0.5 * sin(t * 3.1 + wp.y * 0.11 + nA * 4.0));',
    '    glow += uColF * rf * water * shimmer * uP2.w;',
    '  }',
    /* ⑤ 영역 빛가루 트윙클 (세계수 황금 · 은빛 도시 · 벚꽃 · 숲) */
    '  if (area > 0.01 && uP2.z > 0.001) {',
    '    vec2 ag = q / 0.55 + vec2(t * 0.02, -t * 0.05);',
    '    vec2 ai = floor(ag), af = fract(ag);',
    '    float ah = h21(ai + 11.0);',
    '    float atw = pow(clamp(sin(t * (1.1 + ah * 2.6) + ah * 37.0), 0.0, 1.0), 10.0);',
    '    vec2 ac = vec2(h21(ai + 2.7), h21(ai + 8.3)) * 0.7 + 0.15;',
    '    float ad = length(af - ac - vec2(nA, nB) * 0.1);',
    '    glow += uColA * atw * smoothstep(0.24, 0.0, ad) * area * uP2.z;',
    '  }',
    /* ⑥ 낮은 안개 레이어 (요정의 안개숲) */
    '  if (uP2.x > 0.001) {',
    '    float fog1 = vnoise(vec2(q.x * 1.15 - t * 0.055, q.y * 1.35 + t * 0.018) + 2.0);',
    '    float fog2 = lite ? 0.5 : vnoise(vec2(q.x * 2.6 - t * 0.09 + 3.7, q.y * 0.9 + t * 0.03));',
    '    float fg = smoothstep(0.40, 0.86, fog1 * 0.74 + fog2 * 0.36);',
    '    fg *= (0.62 + 0.38 * clamp(area, 0.0, 1.0)) * (1.0 - 0.45 * clamp(water, 0.0, 1.0));',
    '    glow += uColG * fg * uP2.x;',
    '  }',
    '  gl_FragColor = vec4(glow, 0.0);',
    '}'
  ].join('\n');

  /* ── 유틸 ─────────────────────────────────────────────────────────────────── */
  function hashStr(s) { var h = 2166136261 >>> 0; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h >>> 0; }
  function rng(seed) { var s = seed >>> 0; return function () { s = (s + 0x6D2B79F5) >>> 0; var t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }

  function ensure() {
    if (S.inited) return S.inited;
    S.inited = true;
    try {
      var glc = document.createElement('canvas'); glc.id = 'envAlive';
      var fx = document.createElement('canvas'); fx.id = 'envFx';
      var st = 'position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;display:none;';
      glc.style.cssText = st + 'z-index:' + (cfg.zIndex | 0) + ';';
      fx.style.cssText = st + 'z-index:' + ((cfg.zIndex | 0) + 1) + ';';
      (cfg.parent || document.body).appendChild(glc); (cfg.parent || document.body).appendChild(fx);
      var opts = { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'low-power' };
      var gl = glc.getContext('webgl', opts) || glc.getContext('experimental-webgl', opts);
      if (!gl) { S.err = 'no_webgl'; S.inited = 'failed'; return false; }
      var mk = function (type, src) { var sh = gl.createShader(type); gl.shaderSource(sh, src); gl.compileShader(sh); return sh; };
      var vs = mk(gl.VERTEX_SHADER, VS), fs = mk(gl.FRAGMENT_SHADER, FS);
      var prog = gl.createProgram(); gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { S.err = 'link:' + (gl.getProgramInfoLog(prog) || '').slice(0, 200); S.inited = 'failed'; return false; }
      S.gl = gl; S.glc = glc; S.fx = fx; S.prog = prog; S.ctx = fx.getContext('2d');
      var L = function (n) { return gl.getUniformLocation(prog, n); };
      S.loc = { aPos: gl.getAttribLocation(prog, 'aPos'), uMask: L('uMask'), uMask2: L('uMask2'), uRes: L('uRes'), uOff: L('uOff'), uBg: L('uBg'), uWorld: L('uWorld'), uTime: L('uTime'), uPx: L('uPx'),
        uP0: L('uP0'), uP1: L('uP1'), uP2: L('uP2'), uP3: L('uP3'), uDir: L('uDir'), uColW: L('uColW'), uColF: L('uColF'), uColA: L('uColA'), uColG: L('uColG') };
      S.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, S.buf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      S.zeroTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, S.zeroTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 0]));
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      S.sprites = makeSprites();
      if (S.liteManual === null) S.lite = (cfg.lite === true);
      return true;
    } catch (e) { S.err = String(e && e.message || e); S.inited = 'failed'; return false; }
  }

  /* ── 입자 스프라이트 (글로우) ── */
  function glowSprite(rgb, size) {
    var c = document.createElement('canvas'); c.width = c.height = size;
    var g = c.getContext('2d'); var h = size / 2;
    var gr = g.createRadialGradient(h, h, 0, h, h, h);
    gr.addColorStop(0.0, 'rgba(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ',1)');
    gr.addColorStop(0.25, 'rgba(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ',0.78)');
    gr.addColorStop(0.55, 'rgba(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ',0.22)');
    gr.addColorStop(1.0, 'rgba(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ',0)');
    g.fillStyle = gr; g.fillRect(0, 0, size, size); return c;
  }
  function makeSprites() {
    return {
      gold: glowSprite([255, 214, 120], 48), white: glowSprite([228, 246, 255], 48), ember: glowSprite([255, 150, 60], 48),
      mint: glowSprite([150, 255, 205], 48), emerald: glowSprite([90, 240, 150], 48), silver: glowSprite([225, 235, 255], 48)
    };
  }

  /* ── 마스크 텍스처 업로드 + 스폰 풀 샘플링 ── */
  function uploadTex(gl, img) {
    var tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return { tex: tex, w: img.naturalWidth || img.width, h: img.naturalHeight || img.height };
  }

  /* 텍스처 → 스폰 풀 (FBO readPixels — 2D 캔버스와 달리 알파 0 이어도 RGB 채널이 그대로 보존됨) */
  function readbackPool(gl, tex, tw, th) {
    var pool = { water: [], fire: [], area: [], gw: 512, gh: 1 };
    var fb = gl.createFramebuffer();
    try {
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); return pool; }
      var buf = new Uint8Array(tw * th * 4);
      gl.readPixels(0, 0, tw, th, gl.RGBA, gl.UNSIGNED_BYTE, buf);
      var step = Math.max(1, Math.round(tw / 512));
      var cap = 30000, cntW = 0, cntF = 0, cntA = 0, x, y, i;
      for (y = 0; y < th; y += step) for (x = 0; x < tw; x += step) {
        i = (y * tw + x) * 4;
        if (buf[i] > 120) cntW++; if (buf[i + 2] > 70) cntF++; if (buf[i + 3] > 110) cntA++;
      }
      var stW = Math.max(1, Math.ceil(cntW / cap)), stF = Math.max(1, Math.ceil(cntF / cap)), stA = Math.max(1, Math.ceil(cntA / cap));
      var kW = 0, kF = 0, kA = 0;
      pool.gw = Math.ceil(tw / step) * stW; pool.gh = Math.ceil(th / step) * stF;
      pool.gw = Math.max(pool.gw, Math.ceil(tw / step) * stA); pool.gh = Math.max(pool.gh, Math.ceil(th / step) * stA);
      for (y = 0; y < th; y += step) for (x = 0; x < tw; x += step) {
        i = (y * tw + x) * 4;
        var u = (x + 0.5) / tw, v = (y + 0.5) / th;
        if (buf[i] > 120 && (kW++ % stW) === 0) pool.water.push(u, v);
        if (buf[i + 2] > 70 && (kF++ % stF) === 0) pool.fire.push(u, v);
        if (buf[i + 3] > 110 && (kA++ % stA) === 0) pool.area.push(u, v);
      }
      pool.gw *= 2; pool.gh *= 2;   // 지터 폭은 격자/2 이하로 유지
    } catch (e) { /* ignore */ }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb);
    return pool;
  }

  /* 마스크 PNG 에서 입자 스폰 후보 추출 (512px 격자로 읽기 — 불꽃 열원처럼 좁은 곳도 정확히) */
  var POOL_W = 512;
  function samplePoolFromImage(img) {
    var pool = { water: [], fire: [], area: [] };
    try {
      var W = Math.min(POOL_W, img.naturalWidth || img.width), H = Math.max(1, Math.round((img.naturalHeight || img.height) * W / (img.naturalWidth || img.width)));
      var c = document.createElement('canvas'); c.width = W; c.height = H;
      var g = c.getContext('2d'); g.drawImage(img, 0, 0, W, H);
      var d = g.getImageData(0, 0, W, H).data;
      var cap = 36000;
      for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
        var i = (y * W + x) * 4, u = (x + 0.5) / W, v = (y + 0.5) / H;
        if (d[i] > 120 && pool.water.length < cap * 2) pool.water.push(u, v);
        if (d[i + 2] > 70 && pool.fire.length < cap * 2) pool.fire.push(u, v);
        if (d[i + 3] > 110 && pool.area.length < cap * 2) pool.area.push(u, v);
      }
      pool.gw = W; pool.gh = H;
    } catch (e) { /* 오염된 캔버스 — 풀 없이 진행 */ }
    return pool;
  }
  function samplePoolFromArrays(water, fire, area, W, H) {
    var pool = { water: [], fire: [], area: [], gw: W, gh: H };
    for (var y = 0; y < H; y += 2) for (var x = 0; x < W; x += 2) {
      var i = y * W + x, u = (x + 0.5) / W, v = (y + 0.5) / H;
      if (water[i] > 120) pool.water.push(u, v);
      if (fire && fire[i] > 0.30) pool.fire.push(u, v);
      if (area && area[i] > 110) pool.area.push(u, v);
    }
    return pool;
  }

  /* v5.6.40: 눈밭 마스크(R=alive_mask.R) → CPU 그리드(발자국 허용 판정) + snowdust 스폰 풀 */
  function sampleSnowFromImage(img) {
    var W = 512, H = Math.max(1, Math.round((img.naturalHeight || img.height) * W / (img.naturalWidth || img.width)));
    var c = document.createElement('canvas'); c.width = W; c.height = H;
    var g = c.getContext('2d'); g.drawImage(img, 0, 0, W, H);
    var d = g.getImageData(0, 0, W, H).data;
    var grid = new Uint8Array(W * H), pool = [], cap = 24000;
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
      var i = (y * W + x) * 4;
      if (d[i] > 127) { grid[y * W + x] = 1; if (pool.length < cap * 2) pool.push((x + 0.5) / W, (y + 0.5) / H); }
    }
    return { grid: grid, w: W, h: H, pool: pool };
  }
  function snowAtUV(grid, u, v) {
    if (!grid) return true;
    var arr = grid.grid || grid.g; if (!arr) return true;
    var x = Math.max(0, Math.min(grid.w - 1, Math.floor(u * grid.w))), y = Math.max(0, Math.min(grid.h - 1, Math.floor(v * grid.h)));
    return arr[y * grid.w + x] === 1;
  }

  /* ── 미니맵 폴백 분류 (마스크 PNG 가 없을 때 — 단일 JS 만으로 동작) ── */
  function classifyMini(cfgd, img) {
    var W = Math.min(1024, img.naturalWidth || img.width), H = Math.max(1, Math.round((img.naturalHeight || img.height) * W / (img.naturalWidth || img.width)));
    var c = document.createElement('canvas'); c.width = W; c.height = H;
    var g = c.getContext('2d'); g.drawImage(img, 0, 0, W, H);
    var idata = g.getImageData(0, 0, W, H), d = idata.data;
    var N = W * H, water = new Uint8Array(N), fire = new Uint8Array(N), area = new Uint8Array(N);
    var p = cfgd.water, key = cfgd._key;
    var yy, xx;
    for (var i = 0; i < N; i++) {
      var r = d[i * 4], gg = d[i * 4 + 1], b = d[i * 4 + 2];
      var mx = r > gg ? (r > b ? r : b) : (gg > b ? gg : b), mn = r < gg ? (r < b ? r : b) : (gg < b ? gg : b);
      var s = mx > 0 ? (mx - mn) / mx * 255 : 0;
      var w = (b - r >= p.br) && (gg - r >= p.gr) && (Math.abs(b - gg) <= p.bgAbs) && (mx >= p.vmin) && (s >= p.smin);
      if (w) {
        xx = (i % W) / W; yy = ((i / W) | 0) / H;
        if (key === 'silver_citadel' && xx > 0.271 && xx < 0.727 && yy < 0.882) w = false;
        if (key === 'cherry_path' && !(((yy > 0.405 && yy < 0.525) || (yy > 0.875 && yy < 0.995)) && !(xx > 0.36 && xx < 0.64 && yy > 0.925))) w = false;
        if (key === 'fairy_forest' && xx > 0.80 && yy < 0.30) w = false;
      }
      if (w) water[i] = 255;
      if (r >= 205 && gg >= 120 && (r - b) >= 95 && (gg - b) >= 45 && (r - gg) >= 15) fire[i] = 255;
      if (key === 'cherry_path' && r >= 135 && (r - gg) >= 22 && r >= b + 3 && (b - gg) >= 0 && r <= 235) area[i] = 200;
      if (key === 'fairy_forest' && (gg - r) >= 6 && (gg - b) >= 18 && gg >= 55 && r < 160) area[i] = 200;
    }
    // shore: 물 가장자리 띠 (침식 3회 근사) + fire heat: 박스 블러 2회
    var ero = new Uint8Array(N), tmp = new Uint8Array(N), shore = new Uint8Array(N), heat = new Float32Array(N), heat2 = new Float32Array(N);
    for (i = 0; i < N; i++) ero[i] = water[i];
    for (var it = 0; it < 3; it++) {
      for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) {
        var k = y * W + x, m = 255;
        if (x > 0) m = Math.min(m, ero[k - 1]); if (x < W - 1) m = Math.min(m, ero[k + 1]);
        if (y > 0) m = Math.min(m, ero[k - W]); if (y < H - 1) m = Math.min(m, ero[k + W]);
        tmp[k] = m;
      }
      ero.set(tmp);
    }
    for (i = 0; i < N; i++) { shore[i] = water[i] ? (water[i] - ero[i]) : 0; heat[i] = fire[i] > 0 ? 1 : 0; }
    // heat blur (반경 2px, 2회)
    for (var pass = 0; pass < 2; pass++) {
      for (y = 0; y < H; y++) for (x = 0; x < W; x++) {
        var acc = 0, cnt = 0; for (var dy = -2; dy <= 2; dy++) { var y2 = y + dy; if (y2 < 0 || y2 >= H) continue; for (var dx = -2; dx <= 2; dx++) { var x2 = x + dx; if (x2 < 0 || x2 >= W) continue; acc += heat[y2 * W + x2]; cnt++; } }
        heat2[y * W + x] = Math.min(1, acc / cnt * 5.5);
      }
      heat.set(heat2);
    }
    for (i = 0; i < N; i++) {
      d[i * 4] = water[i]; d[i * 4 + 1] = shore[i]; d[i * 4 + 2] = Math.round(heat[i] * 255); d[i * 4 + 3] = area[i];
    }
    g.putImageData(idata, 0, 0);
    return { canvas: c, W: W, H: H, water: water, fire: heat, area: area };
  }

  /* ── 맵 세트 로드 ── */
  function getSet(key) {
    if (S.sets[key]) return S.sets[key];
    var st = { key: key, state: 'idle', tex: null, tex2: null, pool: null, particles: null, err: null, srcKind: null };
    S.sets[key] = st; return st;
  }
  function loadImage(url, cb) {
    var img = new Image();
    img.onload = function () { cb(null, img); };
    img.onerror = function () { cb(new Error('img ' + url)); };
    try { img.crossOrigin = 'anonymous'; } catch (e) { }
    img.src = url;
  }
  function startLoad(key) {
    var st = getSet(key), D = DEF[key];
    if (st.state === 'loading' || st.state === 'ready') return;
    st.state = 'loading'; st.t0 = (G.performance && performance.now) ? performance.now() : Date.now();
    var maskUrl = cfg.masks[key] || (cfg.maskBase + D.mask);
    var flowUrl = D.flow ? (cfg.masks[key + '_flow'] || (cfg.maskBase + D.flow)) : null;
    var snowUrl = D.snow ? (cfg.maskBase + D.snow) : null;
    /* v5.6.40: 설원 — 눈밭 CPU 그리드(발자국 판정) + snowdust 풀 로드 후 finish */
    function loadSnow(then) {
      if (!snowUrl) { then(); return; }
      loadImage(snowUrl, function (e, img) {
        if (!e && img) { try { var sr = sampleSnowFromImage(img); st.snowGrid = sr; st.snowPool = sr.pool; st.snowReady = true; } catch (e2) { st.snowReady = false; } }
        then();
      });
    }
    function fallback(e) {
      if (cfg.forceFallback) return fail(e);
      var miniUrl = cfg.mini && cfg.mini[key] || D.mini;
      loadImage(miniUrl, function (e2, img) {
        if (e2) return fail(e2);
        try {
          var res = classifyMini(Object.assign({ _key: key }, D), img);
          st.tex = uploadTex(S.gl, res.canvas); st.tex2 = null;
          st.pool = samplePoolFromArrays(res.water, res.fire, res.area, res.W, res.H);
          st.srcKind = 'minimap-fallback';
          loadSnow(function () { finish(key); });
        } catch (e3) { fail(e3); }
      });
    }
    function fail(e) { st.state = 'error'; st.err = String(e && e.message || e); S.err = st.err; }
    loadImage(maskUrl, function (e1, img) {
      if (e1 || !img) return fallback(e1);
      try {
        st.tex = uploadTex(S.gl, img);
        st.pool = readbackPool(S.gl, st.tex.tex, st.tex.w, st.tex.h);
        st.srcKind = 'mask';
        if (!flowUrl) { loadSnow(function () { finish(key); }); return; }
        loadImage(flowUrl, function (e2, img2) {
          if (!e2 && img2) { try { st.tex2 = uploadTex(S.gl, img2); } catch (e3) { st.tex2 = null; } }
          loadSnow(function () { finish(key); });
        });
      } catch (e) { fallback(e); }
    });
    function finish(k) {
      var stx = getSet(k);
      stx.state = 'ready';
      if (stx.snowPool && stx.snowPool.length) { stx.pool.snow = stx.snowPool; stx.pool.gw = 512; stx.pool.gh = 288; }
      stx.particles = buildParticles(k, DEF[k], stx.pool);
      stx.loadMs = Math.round(((G.performance && performance.now) ? performance.now() : Date.now()) - stx.t0);
      // LRU: 3세트 초과 시 가장 오래된 것 텍스처 해제
      S.order = S.order.filter(function (q) { return q !== k; }); S.order.push(k);
      while (S.order.length > 3) {
        var old = S.order.shift(), os = S.sets[old];
        if (os && old !== k && old !== S.cur) { try { if (os.tex) S.gl.deleteTexture(os.tex.tex); if (os.tex2) S.gl.deleteTexture(os.tex2.tex); } catch (e) { } delete S.sets[old]; }
      }
    }
  }

  /* ── 입자 정의 (결정적 — t의 함수) ── */
  function pickPool(pool, kind, rnd, fallbackU, fallbackV) {
    var arr = pool && pool[kind];
    if (!arr || arr.length < 2) return [fallbackU !== undefined ? fallbackU : rnd(), fallbackV !== undefined ? fallbackV : rnd()];
    var n = arr.length / 2, i = Math.floor(rnd() * n) * 2;
    var j = pool.gw ? 1 / pool.gw : 0.002, jy = pool.gh ? 1 / pool.gh : 0.002;
    return [arr[i] + (rnd() - 0.5) * j, arr[i + 1] + (rnd() - 0.5) * jy];
  }
  function buildParticles(key, D, pool) {
    var rnd = rng(hashStr(key + '|env_alive_v1')), out = [];
    var list = D.particles || [];
    for (var li = 0; li < list.length; li++) {
      var kind = list[li][0], n = list[li][1];
      for (var i = 0; i < n; i++) {
        var p = { k: kind, i: i, ph: rnd(), ph2: rnd() * 6.283, sw: 0.6 + rnd() * 1.6 };
        if (kind === 'gold') {                 // 세계수 금빛 빛입자 — 수관(area)에서 피어오름
          var q = pickPool(pool, 'area', rnd);
          p.u = q[0]; p.v = q[1]; p.life = 3.6 + rnd() * 4.2; p.rise = 70 + rnd() * 190; p.sway = 26 + rnd() * 54; p.r = 3.4 + rnd() * 5.0; p.a = 0.55 + rnd() * 0.4;
        } else if (kind === 'spray') {         // 대교 미세 물보라 — 물(water)에서 솟음
          var q2 = pickPool(pool, 'water', rnd);
          p.u = q2[0]; p.v = q2[1]; p.life = 1.2 + rnd() * 1.6; p.rise = 26 + rnd() * 78; p.drift = 12 + rnd() * 52; p.r = 3.2 + rnd() * 4.2; p.a = 0.30 + rnd() * 0.34;
        } else if (kind === 'leaf') {          // 관문길 낙엽 — 바람에 대각선 낙하
          p.u = rnd(); p.v = rnd() * 1.1 - 0.05; p.life = 4.4 + rnd() * 3.4; p.dxw = -(240 + rnd() * 300); p.dyw = 460 + rnd() * 460; p.sway = 34 + rnd() * 56; p.w = 19 + rnd() * 15; p.rot = rnd() * 6.283; p.rotV = (rnd() - 0.5) * 3.0; p.col = [[226, 186, 78], [214, 150, 58], [196, 116, 52], [170, 158, 72], [236, 204, 96], [150, 168, 70]][Math.floor(rnd() * 6)]; p.a = 0.78 + rnd() * 0.2;
        } else if (kind === 'ember') {         // 화로·모닥불 불씨 — 불꽃(fire)에서 상승
          var q3 = pickPool(pool, 'fire', rnd);
          p.u = q3[0]; p.v = q3[1]; p.life = 1.0 + rnd() * 1.6; p.rise = 84 + rnd() * 190; p.drift = (rnd() - 0.35) * 64; p.r = 3.6 + rnd() * 4.6; p.a = 0.6 + rnd() * 0.4;
        } else if (kind === 'dust') {          // 백은 성채 은빛 빛먼지 — 도시(area) 위를 천천히
          var q4 = pickPool(pool, 'area', rnd);
          p.u = q4[0]; p.v = q4[1]; p.life = 5.0 + rnd() * 5.5; p.dxw = (rnd() - 0.5) * 130; p.dyw = -(16 + rnd() * 70); p.sway = 22 + rnd() * 42; p.r = 3.2 + rnd() * 4.2; p.a = 0.40 + rnd() * 0.45;
        } else if (kind === 'petal') {         // 벚꽃잎 대각선 흩날림 — 수관(area) + 바람
          var q5 = pickPool(pool, 'area', rnd, rnd(), rnd() * 0.8);
          if (rnd() < 0.4) { q5 = [rnd(), rnd() * 0.7]; }
          p.u = q5[0]; p.v = q5[1] - 0.08; p.life = 3.8 + rnd() * 3.4; p.dxw = -(190 + rnd() * 220); p.dyw = 380 + rnd() * 380; p.sway = 26 + rnd() * 40; p.w = 10 + rnd() * 8; p.rot = rnd() * 6.283; p.rotV = (rnd() - 0.5) * 2.6; p.flut = 3.0 + rnd() * 4.0; p.col = [[255, 186, 208], [255, 208, 224], [246, 160, 190], [255, 222, 234], [236, 148, 182]][Math.floor(rnd() * 5)]; p.a = 0.74 + rnd() * 0.22;
        } else if (kind === 'snowdust') {   /* v5.6.40 설원: 눈밭 위 낮게 흐르는 바람 눈가루 (spindrift) — alive_mask.R 풀 */
          var qsd = pickPool(pool, 'snow', rnd, rnd(), rnd());
          p.u = qsd[0]; p.v = qsd[1]; p.life = 1.0 + rnd() * 1.3; p.dxw = -(70 + rnd() * 130); p.dyw = -(2 + rnd() * 22); p.rise = 0; p.sway = 12 + rnd() * 22; p.r = 2.4 + rnd() * 2.4; p.a = 0.34 + rnd() * 0.34;
        } else if (kind === 'smoke') {      /* v5.6.40 설원: 화로 6기 얇은 연기 (불꽃 풀에서 상승) */
          var qsm = pickPool(pool, 'fire', rnd);
          p.u = qsm[0]; p.v = qsm[1]; p.life = 1.7 + rnd() * 1.5; p.rise = 120 + rnd() * 180; p.drift = (rnd() - 0.55) * 70; p.r = 5.0 + rnd() * 5.0; p.a = 0.08 + rnd() * 0.09;
        } else if (kind === 'firefly') {       // 안개숲 민트/에메랄드 반딧불이
          var q6 = pickPool(pool, 'area', rnd, rnd(), rnd());
          if (rnd() < 0.3) q6 = [rnd(), rnd()];
          p.u = q6[0]; p.v = q6[1]; p.life = 8.0 + rnd() * 7.0; p.f1 = 0.35 + rnd() * 0.5; p.f2 = 0.7 + rnd() * 0.9; p.f3 = 0.3 + rnd() * 0.5; p.amp = 40 + rnd() * 70; p.amp2 = 16 + rnd() * 34; p.pf = 1.1 + rnd() * 1.5; p.r = 4.2 + rnd() * 4.4; p.a = 0.65 + rnd() * 0.35; p.mint = rnd() < 0.55;
        }
        out.push(p);
      }
    }
    return out;
  }

  /* ── 2D 입자 렌더 (모든 운동은 world px 기준 → 화면 px = world × k) ── */
  function drawParticles(set, D, t, bg) {
    var g = S.ctx, W = S.w, H = S.h, dpr = S.dpr;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    var bx = bg.bx, by = bg.by, bw = bg.bgW, bh = bg.bgH;
    var worldW = D.world[0], worldH = D.world[1];
    var k = bw / worldW;                 // 화면 css px / world px
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : bw), vh = (typeof innerHeight !== 'undefined' ? innerHeight : bh);
    var sprites = S.sprites, lite = S.lite;
    var parts = set.particles; if (!parts) return 0;
    var count = 0;
    for (var i = 0; i < parts.length; i++) {
      if (lite && (i & 1)) continue;      // lite: 50% 감량
      var p = parts[i];
      var age = ((t / p.life + p.ph) % 1 + 1) % 1;
      var sx, sy, a, r, spr = null;
      if (p.k === 'gold' || p.k === 'spray' || p.k === 'ember' || p.k === 'dust' || p.k === 'snowdust' || p.k === 'smoke') {
        var cu = p.u, cv = p.v;
        // 화면 밖이면 먼저 거른다 (10×10 맵에서 1,300개 중 대부분이 여기서 탈락)
        var bx0 = bx + cu * bw, by0 = by + cv * bh;
        if (bx0 < -60 || by0 < -60 || bx0 > vw + 60 || by0 > vh + 60) continue;
        if (p.k === 'gold') {
          sx = bx0 + (Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway + age * 26) * k;
          sy = by0 - age * p.rise * k;
          a = Math.sin(Math.PI * age); a = a * a * (0.55 + 0.45 * Math.sin(t * 5.2 + p.ph2 * 3.0)) * p.a; r = p.r * k; spr = sprites.gold;
        } else if (p.k === 'spray') {
          sx = bx0 + (age * p.drift + Math.sin(age * 9 + p.ph2) * 4) * k;
          sy = by0 - age * p.rise * k;
          a = Math.sin(Math.PI * age) * p.a * 0.8; r = p.r * k; spr = sprites.white;
        } else if (p.k === 'ember') {
          sx = bx0 + (Math.sin(age * 7.5 + p.ph2 * 2.0) * 12 + age * p.drift) * k;
          sy = by0 - age * p.rise * k;
          a = Math.sin(Math.PI * Math.pow(age, 0.75)) * (0.55 + 0.45 * Math.sin(t * 17 + p.ph2 * 5.0)) * p.a; r = p.r * k; spr = sprites.ember;
        } else if (p.k === 'snowdust') {   /* v5.6.40 설원 바람 눈가루 — 낮게 흐르며 사라짐 */
          sx = bx0 + (age * p.dxw + Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway * k / Math.max(0.001, k)) * k;
          sy = by0 + (age * p.dyw + Math.cos(age * 6.283 * p.sw + p.ph2) * p.sway * 0.35) * k;
          a = Math.sin(Math.PI * Math.pow(age, 0.8)) * p.a * 0.9; r = p.r * k; spr = sprites.white;
        } else if (p.k === 'smoke') {       /* v5.6.40 설원 화로 얇은 연기 */
          sx = bx0 + (Math.sin(age * 4.2 + p.ph2 * 2.0) * 16 + age * p.drift) * k;
          sy = by0 - age * p.rise * k;
          a = Math.sin(Math.PI * Math.pow(age, 0.85)) * p.a; r = p.r * (0.5 + age * 1.3) * k; spr = sprites.silver;
        } else {
          sx = bx0 + (age * p.dxw + Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway) * k;
          sy = by0 + (age * p.dyw + Math.cos(age * 6.283 * p.sw + p.ph2) * p.sway * 0.5) * k;
          a = Math.sin(Math.PI * age) * (0.5 + 0.5 * Math.pow(Math.sin(t * 2.4 + p.ph2 * 4.0) * 0.5 + 0.5, 2.0)) * p.a; r = p.r * k; spr = sprites.silver;
        }
      } else if (p.k === 'firefly') {
        var tt = t + p.ph * 40;
        sx = bx + p.u * bw + (Math.sin(tt * p.f1 + p.ph2) * p.amp + Math.sin(tt * p.f2 + p.ph2 * 2.0) * p.amp2) * k;
        sy = by + p.v * bh + (Math.cos(tt * p.f3 + p.ph2 * 1.3) * p.amp * 0.7 + Math.sin(tt * p.f2 * 0.7 + p.ph2) * p.amp2 * 0.6) * k;
        if (sx < -30 || sy < -30 || sx > vw + 30 || sy > vh + 30) continue;
        var env = Math.sin(Math.PI * age);
        var pulse = Math.pow(0.5 + 0.5 * Math.sin(tt * p.pf * 2.0 + p.ph2 * 3.0), 3.0);
        a = env * (0.12 + 0.88 * pulse) * p.a; r = p.r * k * (0.8 + 0.3 * pulse); spr = p.mint ? sprites.mint : sprites.emerald;
      } else {                            // leaf / petal — 대각선 낙하 (맵 경계 넘어가면 반대편에서)
        var uu = p.u + (age * p.dxw) / worldW, vv = p.v + (age * p.dyw) / worldH;
        uu = ((uu % 1) + 1) % 1; vv = ((vv % 1) + 1) % 1;
        sx = bx + uu * bw + Math.sin(age * 6.283 * p.sw + p.ph2) * p.sway * k; sy = by + vv * bh;
        if (sx < -24 || sy < -24 || sx > vw + 24 || sy > vh + 24) continue;
        a = Math.min(1, Math.sin(Math.PI * age) * 2.4) * p.a;
        var size = Math.max(1.8, p.w * k);
        var rot = p.rot + age * p.life * p.rotV;
        var col = p.col;
        g.setTransform(dpr, 0, 0, dpr, 0, 0);
        g.globalCompositeOperation = 'source-over';
        g.globalAlpha = a; g.save(); g.translate(sx, sy); g.rotate(rot);
        if (p.k === 'petal') {
          var sq = 0.38 + 0.62 * Math.abs(Math.cos(age * p.life * p.flut + p.ph2));
          g.fillStyle = 'rgb(' + col[0] + ',' + col[1] + ',' + col[2] + ')';
          g.beginPath(); g.ellipse(0, 0, size, size * sq * 0.62, 0, 0, 6.2832); g.fill();
        } else {
          g.fillStyle = 'rgb(' + col[0] + ',' + col[1] + ',' + col[2] + ')';
          g.beginPath(); g.moveTo(-size, 0); g.quadraticCurveTo(0, -size * 0.72, size, 0); g.quadraticCurveTo(0, size * 0.72, -size, 0); g.fill();
        }
        g.restore(); count++;
        continue;
      }
      if (a <= 0.004) continue;
      if (sx < -30 || sy < -30 || sx > vw + 30 || sy > vh + 30) continue;
      var rad = Math.max(0.8, r * 2.2);
      g.globalCompositeOperation = 'lighter';
      g.globalAlpha = Math.min(1, a);
      g.drawImage(spr, sx - rad, sy - rad, rad * 2, rad * 2);
      count++;
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    return count;
  }

  /* ══════════ v5.6.40 🌨️ 설원 레이어 (0 크레딧 · 전부 절차 생성) ══════════ */
  function makeFootSprites() {
    function mk(side) {
      var c = document.createElement('canvas'); c.width = c.height = 64; var g = c.getContext('2d');
      if (!g) return c;
      var gr = g.createRadialGradient(32, 35, 2, 32, 35, 27);
      gr.addColorStop(0.0, 'rgba(22,40,70,0.60)'); gr.addColorStop(0.56, 'rgba(28,50,84,0.46)'); gr.addColorStop(1.0, 'rgba(30,52,84,0)');
      g.fillStyle = gr; g.beginPath(); g.ellipse(32, 35, 13.5, 26.5, 0, 0, 6.2832); g.fill();
      g.beginPath(); g.ellipse(32 + (side ? 2 : -2), 17, 9.5, 8.5, 0, 0, 6.2832); g.fill();
      g.lineWidth = 2.2; g.strokeStyle = 'rgba(228,244,255,0.40)';
      g.beginPath(); g.ellipse(32, 35, 14, 27, 0, 0, 6.2832); g.stroke();
      g.fillStyle = 'rgba(244,252,255,0.55)';
      g.beginPath(); g.arc(27 + (side ? 2 : -2), 19, 1.7, 0, 6.2832); g.fill();
      g.beginPath(); g.arc(37 - (side ? 1 : -1), 46, 1.4, 0, 6.2832); g.fill();
      return c;
    }
    return { L: mk(0), R: mk(1) };
  }
  function winterReset(key) {
    WINTER.key = key; WINTER.prints.length = 0; WINTER.breaths.length = 0; WINTER.tracked = {};
    WINTER.stats = { stamps: 0, denied: 0, snowflakes: 0, breaths: 0, printsDrawn: 0 };
  }
  /* 발자국 — 캐릭터·동료·몹·NPC 가 world px 120 이동할 때마다 좌/우 번갈아 · 눈밭(alive_mask.R>127)에서만 */
  function winterFootprints(st, D, t, actors) {
    if (!actors || !actors.length) return;
    var W = D.world[0], H = D.world[1], grid = st.snowGrid;
    var maxP = S.lite ? WINTER_POOL_LITE : WINTER_POOL_MAX;
    if (!WINTER.spr) WINTER.spr = makeFootSprites();
    for (var ai = 0; ai < actors.length; ai++) {
      var a = actors[ai]; if (!a || a.u == null || a.v == null) continue;
      var tr = WINTER.tracked[a.id];
      if (!tr) { WINTER.tracked[a.id] = { u: a.u, v: a.v, acc: 0, foot: 0, nextB: t + 1.2 + ((a.id.length * 37) % 30) / 10 }; continue; }
      var du = a.u - tr.u, dv = a.v - tr.v;
      if (Math.abs(du) > 0.25 || Math.abs(dv) > 0.25) { tr.u = a.u; tr.v = a.v; tr.acc = 0; continue; }   // 순간이동/맵 전환 가드
      var dxw = du * W, dyw = dv * H, dist = Math.sqrt(dxw * dxw + dyw * dyw);
      tr.u = a.u; tr.v = a.v;
      if (dist <= 0.0001) continue;
      tr.acc += dist;
      if (tr.acc < WINTER_STEP_PX) continue;
      tr.acc = 0;
      if (!snowAtUV(grid, a.u, a.v)) { WINTER.stats.denied++; continue; }   // 설원(상단 10행 눈밭·광장 밖)에서만
      var nx = dxw / dist, ny = dyw / dist;
      var side = (tr.foot++ & 1) ? 1 : -1;
      var off = WINTER_FOOT_PX * side * (0.85 + ((tr.foot * 13) % 7) * 0.05);
      var pu = a.u + (-ny * off) / W, pv = a.v + (nx * off) / H;
      var life = 4.0 + ((tr.foot * 17) % 21) / 10;   // 4.0 ~ 6.0s
      if (WINTER.prints.length >= maxP) WINTER.prints.shift();
      WINTER.prints.push({ u: pu, v: pv, rot: Math.atan2(ny * H, nx * W) - Math.PI / 2 + (((tr.foot * 7) % 9) - 4) * 0.035, side: side, age: 0, life: life, sc: 0.92 + ((tr.foot * 11) % 5) * 0.04, stamp: !!(tr.foot & 1) });
      WINTER.stats.stamps++;
    }
  }
  function winterDrawPrints(t, bg, D, dt) {
    var g = S.ctx; if (!g || !WINTER.spr) return 0;
    var W = D.world[0], H = D.world[1], k = bg.bgW / W;
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : bg.bgW), vh = (typeof innerHeight !== 'undefined' ? innerHeight : bg.bgH);
    var n = 0;
    for (var i = WINTER.prints.length - 1; i >= 0; i--) {
      var p = WINTER.prints[i]; p.age += dt;
      if (p.age >= p.life) { WINTER.prints.splice(i, 1); continue; }
      var sx = bg.bx + p.u * bg.bgW, sy = bg.by + p.v * bg.bgH;
      if (sx < -80 || sy < -80 || sx > vw + 80 || sy > vh + 80) continue;
      var tail = p.life - p.age;
      var fade = tail < 1.5 ? (tail / 1.5) : 1;
      var grow = 1 + 0.06 * (p.age / p.life);
      var size = 128 * k * p.sc * grow;          // ~0.31 wu 발자국
      var spr = p.side < 0 ? WINTER.spr.L : WINTER.spr.R;
      g.save(); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 0.95 * fade;
      g.translate(sx, sy); g.rotate(p.rot);
      g.drawImage(spr, -size / 2, -size / 2, size, size);
      g.restore(); n++;
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    WINTER.stats.printsDrawn = n;
    return n;
  }
  /* 2겹 대각선 눈빨 — 원경(느린 흐린 큰 눈송이) + 근경(빠른 얇은 눈발) · 하단 5행 40% → 위로 100% · lite 근경 생략 */
  function winterSnowfall(t, bg, D, W, H, dpr, lite) {
    var g = S.ctx; if (!g) return 0;
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : W), vh = (typeof innerHeight !== 'undefined' ? innerHeight : H);
    var NF = 120, NN = lite ? 0 : 120, cnt = 0;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.globalCompositeOperation = 'source-over';
    function h31(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
    function dens(vy) { return vy <= 0.6667 ? 1.0 : (0.40 + 0.60 * (0.6667 / Math.max(0.0001, vy) - 0.6667) / 0.3333); }
    function layer(n, near) {
      var spdY = near ? 560 : 300, wind = near ? -250 : -128, len = near ? 9.5 : 0, rad = near ? 1.5 : 1.7;
      for (var i = 0; i < n; i++) {
        var a1 = h31(i * 3.1 + (near ? 50 : 0)), a2 = h31(i * 7.3 + (near ? 91 : 0)), a3 = h31(i * 5.7 + 13.0), a4 = h31(i * 9.1 + 3.0);
        var x = ((a1 * vw + t * wind * (0.85 + a4 * 0.4) + Math.sin(t * 0.9 + a3 * 6.283) * 28) % vw + vw) % vw;
        var y = ((a2 * vh + t * spdY * (0.8 + a3 * 0.45)) % (vh + 60) + (vh + 60)) % (vh + 60) - 30;
        var uvx = (x - bg.bx) / bg.bgW, uvy = (y - bg.by) / bg.bgH;
        if (uvx < 0.01 || uvx > 0.99 || uvy < 0.01 || uvy > 0.99) continue;      // 마스크(맵) 밖 = 0%
        if (a4 > dens(uvy)) continue;                                            // 하단 5행 40% → 위로 100%
        var al = near ? (0.34 + a3 * 0.34) : (0.20 + a3 * 0.26);
        g.globalAlpha = al;
        if (near) {
          g.strokeStyle = 'rgba(236,246,255,0.95)'; g.lineWidth = 1.15 + a3 * 0.5; g.lineCap = 'round';
          g.beginPath(); g.moveTo(x, y); g.lineTo(x + (wind / spdY) * len, y + len); g.stroke();
        } else {
          g.fillStyle = 'rgba(226,240,255,0.92)';
          g.beginPath(); g.arc(x, y, rad * (0.7 + a3 * 0.6), 0, 6.2832); g.fill();
        }
        cnt++;
      }
    }
    layer(NF, false); if (!lite) layer(NN, true);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    WINTER.stats.snowflakes = cnt;
    return cnt;
  }
  /* 입김(숨결) — 3~5초마다 머리 위로 4점 흰 김 1줄기 (0.7초 상승·확산·소멸) */
  function winterBreath(t, bg, D, actors) {
    var g = S.ctx; if (!g || !actors) return 0;
    var W = D.world[0], H = D.world[1], k = bg.bgW / W;
    var vw = (typeof innerWidth !== 'undefined' ? innerWidth : bg.bgW), vh = (typeof innerHeight !== 'undefined' ? innerHeight : bg.bgH);
    for (var ai = 0; ai < actors.length; ai++) {
      var a = actors[ai]; if (!a || a.u == null) continue;
      var tr = WINTER.tracked[a.id]; if (!tr) continue;
      if (t >= tr.nextB) {
        tr.nextB = t + 3.0 + (tr.foot * 29 % 20) / 10;   // 3~5초
        if (tr.nextB > t + 5) tr.nextB = t + 3.4;
        WINTER.breaths.push({ u: a.u, v: a.v, t0: t, seed: (tr.foot * 13) % 7 });
        WINTER.stats.breaths++;
        if (WINTER.breaths.length > 24) WINTER.breaths.shift();
      }
    }
    var n = 0;
    for (var i = WINTER.breaths.length - 1; i >= 0; i--) {
      var b = WINTER.breaths[i], age = t - b.t0;
      if (age < 0 || age > 0.7) { if (age > 0.7) WINTER.breaths.splice(i, 1); continue; }
      var sx = bg.bx + b.u * bg.bgW, sy = bg.by + b.v * bg.bgH - 232 * k;   // 머리 부근
      var fade = 1 - age / 0.7;
      g.globalCompositeOperation = 'lighter';
      for (var j = 0; j < 4; j++) {
        var ph = j * 0.16 + b.seed * 0.03;
        var yy = sy - age * (26 + j * 9), xx = sx + Math.sin(age * 8 + j * 1.7 + b.seed) * (4 + j * 2.4) + (age * 16 * (b.seed % 2 ? 1 : -1));
        var rr = (2.2 + j * 1.5) + age * 9;
        if (xx < -30 || yy < -30 || xx > vw + 30 || yy > vh + 30) continue;
        g.globalAlpha = Math.min(1, fade * fade * 0.42);
        g.fillStyle = 'rgba(232,244,255,1)';
        g.beginPath(); g.arc(xx, yy, rr, 0, 6.2832); g.fill(); n++;
      }
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    return n;
  }

  /* ── 프레임 ── */
  function frame(t, bg, mapKey, active, extra) {
    if (active === undefined) active = true;
    var ok = ensure();
    if (!ok) return false;
    if (!active || !bg || !(bg.bgW > 0) || !(bg.bgH > 0) || !DEF[mapKey]) { hide(); return false; }
    var D = DEF[mapKey], st = getSet(mapKey);
    if (st.state === 'idle') startLoad(mapKey);
    if (st.state !== 'ready') { hide(); return false; }
    S.cur = mapKey;
    var gl = S.gl;
    var dprCap = cfg.dprCap || 1.0;   /* v5.6.51 ROI③: 1.25→1.0 (폴드8 발열 최적화) */
    var dpr = Math.min(Math.max(G.devicePixelRatio || 1, 1), S.lite ? Math.min(dprCap, 1.0) : dprCap);
    var w = Math.max(1, Math.round(G.innerWidth * dpr)), h = Math.max(1, Math.round(G.innerHeight * dpr));
    if (S.glc.width !== w || S.glc.height !== h) { S.glc.width = w; S.glc.height = h; S.fx.width = w; S.fx.height = h; }
    if (!S.shown) { S.glc.style.display = 'block'; S.fx.style.display = 'block'; S.shown = true; }
    S.w = w; S.h = h; S.dpr = dpr;
    var t0 = (G.performance && performance.now) ? performance.now() : Date.now();
    // 시간 래핑 (고수 초에서도 정밀도 유지)
    var tw = t % 3600; if (tw < 0) tw += 3600;
    var lite = S.lite ? 1 : 0;
    gl.useProgram(S.prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, S.buf);
    gl.enableVertexAttribArray(S.loc.aPos);
    gl.vertexAttribPointer(S.loc.aPos, 2, gl.FLOAT, false, 0, 0);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, st.tex.tex); gl.uniform1i(S.loc.uMask, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, st.tex2 ? st.tex2.tex : S.zeroTex); gl.uniform1i(S.loc.uMask2, 1);
    gl.uniform2f(S.loc.uRes, w, h); gl.uniform2f(S.loc.uOff, bg.bx, bg.by); gl.uniform2f(S.loc.uBg, bg.bgW, bg.bgH);
    gl.uniform2f(S.loc.uWorld, D.world[0], D.world[1]);
    gl.uniform1f(S.loc.uPx, dpr); gl.uniform1f(S.loc.uTime, tw);
    gl.uniform4f(S.loc.uP0, D.wave[0], D.wave[1], D.wave[2], D.wave[3]);
    gl.uniform4f(S.loc.uP1, D.wave[4], D.sparkle * (lite ? 0.85 : 1), D.foam, D.flowAmp);
    gl.uniform4f(S.loc.uP2, D.fog, D.fire, D.areaTw, D.refl);
    gl.uniform4f(S.loc.uP3, D.sheen, D.sparkGrid * (lite ? 1.9 : 1), 0, lite);
    gl.uniform4f(S.loc.uDir, D.dirs[0], D.dirs[1], D.dirs[2], D.dirs[3]);
    gl.uniform3f(S.loc.uColW, D.colW[0], D.colW[1], D.colW[2]);
    gl.uniform3f(S.loc.uColF, D.colF[0], D.colF[1], D.colF[2]);
    gl.uniform3f(S.loc.uColA, D.colA[0], D.colA[1], D.colA[2]);
    gl.uniform3f(S.loc.uColG, D.colG[0], D.colG[1], D.colG[2]);
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    var pcount = drawParticles(st, D, t, bg);
    if (D.winter) {
      try {
        if (WINTER.key !== mapKey) winterReset(mapKey);
        var dtW = Math.min(0.1, Math.max(0, t - (WINTER.lastT || t))); WINTER.lastT = t;
        var actorsW = (extra && extra.actors) || null;
        winterFootprints(st, D, t, actorsW);
        var nfp = winterDrawPrints(t, bg, D, dtW);
        var nsf = winterSnowfall(t, bg, D, w, h, dpr, S.lite);
        var nbr = winterBreath(t, bg, D, actorsW);
        pcount += (nfp ? 0 : 0);
        S.winterDrawn = { prints: nfp, snowflakes: nsf, breath: nbr };
      } catch (eW) { S.winErr = String(eW && eW.message || eW); }
    }
    S.frames++; S.drawnAt = Date.now(); S.pcount = pcount;
    S.drawMs = (G.performance && performance.now) ? +(performance.now() - t0).toFixed(2) : 0;
    // auto lite 판정 (프레임 간 실제 간격)
    if (cfg.lite === 'auto') {
      var now = (G.performance && performance.now) ? performance.now() : Date.now();
      if (S._prev) { var dt = now - S._prev; S.ema = S.ema * 0.92 + Math.min(dt, 80) * 0.08; }
      S._prev = now;
      if (!S.lite) { if (S.ema > 22) { S.slow++; if (S.slow > 40) { S.lite = true; S.slow = 0; S.fast = 0; } } else S.slow = 0; }
      else { if (S.ema < 13.5) { S.fast++; if (S.fast > 150) { S.lite = false; S.fast = 0; S.slow = 0; } } else S.fast = 0; }
    }
    return true;
  }
  function hide() { if (S.shown) { S.glc.style.display = 'none'; S.fx.style.display = 'none'; S.shown = false; } }

  /* ── 공개 API ── */
  function configure(o) {
    if (!o) return; for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) cfg[k] = o[k];
    if (o.lite === true) { S.lite = true; S.liteManual = true; } else if (o.lite === false) { S.lite = false; S.liteManual = true; } else if (o.lite === 'auto') S.liteManual = null;
  }
  function setLite(v) { if (v === true) { S.lite = true; S.liteManual = true; } else if (v === false) { S.lite = false; S.liteManual = true; } else { S.liteManual = null; } }
  function ready(mapKey) { if (mapKey) { var st = S.sets[mapKey]; return !!(st && st.state === 'ready'); } return !!(S.cur && S.sets[S.cur] && S.sets[S.cur].state === 'ready'); }
  function preload(keys) { ensure(); (keys || Object.keys(DEF)).forEach(function (k) { if (DEF[k]) startLoad(k); }); }
  function info() {
    var st = S.cur ? S.sets[S.cur] : null;
    return {
      version: VERSION, inited: S.inited, err: S.err, cur: S.cur, ready: ready(), lite: S.lite, liteManual: S.liteManual, ema: +S.ema.toFixed(1),
      frames: S.frames, drawMs: S.drawMs, particles: S.pcount || 0, shown: S.shown, dpr: S.dpr, canvas: [S.w, S.h],
      map: st ? { key: st.key, state: st.state, src: st.srcKind, err: st.err, loadMs: st.loadMs, tex: st.tex ? [st.tex.w, st.tex.h] : null, tex2: st.tex2 ? [st.tex2.w, st.tex2.h] : null, parts: st.particles ? st.particles.length : 0, pool: st.pool ? { water: st.pool.water.length >> 1, fire: st.pool.fire.length >> 1, area: st.pool.area.length >> 1, gw: st.pool.gw, gh: st.pool.gh } : null } : null,
      loaded: Object.keys(S.sets).filter(function (k) { return S.sets[k].state === 'ready'; })
    };
  }
  function dispose() { try { if (S.glc) S.glc.parentNode && S.glc.parentNode.removeChild(S.glc); if (S.fx) S.fx.parentNode && S.fx.parentNode.removeChild(S.fx); } catch (e) { } S.inited = false; S.sets = {}; S.cur = null; S.shown = false; }

  G.JIU_ENV_ALIVE = G.ENV_ALIVE = {
    version: VERSION, DEF: DEF,
    configure: configure, setLite: setLite, preload: preload, frame: frame, info: info, ready: ready, dispose: dispose,
    winterInfo: function () { var st = S.cur ? S.sets[S.cur] : null; return { key: WINTER.key, prints: WINTER.prints.length, tracked: Object.keys(WINTER.tracked).length, snowReady: !!(st && st.snowReady), grid: st && st.snowGrid ? [st.snowGrid.w, st.snowGrid.h] : null, drawn: S.winterDrawn || null, stats: WINTER.stats, err: S.winErr || null }; }
  };
})(typeof window !== 'undefined' ? window : this);
