/* ══════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · 0 크레딧 (images 0 · Tripo 0) 드롭인 VFX 모듈 — karina_circle_sweep_vfx.js  v1.0.1 (v5.6.54)
   ── v5.6.54 개정 (#92300 · #92313) ─────────────────────────────────────────────
   · #92300 「반 크기로 줄이고 대신 양을 1.5배로」: 룬 24 → 36개(×1.5) · 룬 크기 0.52~0.60m → 0.26~0.30m(×0.50)
   · #92313 「룬들이 연기가 났으면 좋겠어」: 룬 36개 뒤로 옅은 에메랄드·자수정 영혼 연기(soft radial puff/wisp)
     — InstancedMesh 1드로우콜(NormalBlending) · opacity 0.16~0.28 · 위로 살짝 퍼지며 페이드아웃
   · 드로우콜: 마법진 base 1 + emit 1 + 룬 1 + 성광 1 + 영혼 연기 1 = 5콜
   ──────────────────────────────────────────────────────────────────────────────
   · 카리나 「영혼 수확」 AAA 고딕 마법진(1024×1024 RGBA · karina_soul_circle_rgba.webp) 위에
     보이지 않는 펜촉이 12시에서 시계 방향 0° → 360° 로 *한 글자씩 쓰듯이* 각인하는 스윕 셰이더
       ① 0.00–0.90s  각인 스윕 0°→360° (선두 각도 에메랄드/백광 펜촉 스파크 + 잔광 트레일)
       ② 0.25–1.45s  방금 써진 각도(angle ≤ sweepAngle)에서만 에메랄드/자수정 룬 60개가
                     써진 자취를 따라 웨이브처럼 하나씩 순차 수직 상승
       ③ 1.45–1.85s  공중에서 벚꽃처럼 사르르 휘날림
       ④ 1.85–2.65s  2차 베지어 가속 수렴 → 카리나 본체(가슴 y 1.05m) 흡수
   · Three.js r128 · 마법진 텍스처 1장(인자로 주입) 외 외부 에셋 0 · 절차 텍스처 2장(룬 아틀라스·성광 아틀라스)
   · 결정적 해시 fr() 만 사용(난수 0) · InstancedMesh 2콜(룬 1 + 성광 1) + 마법진 셰이더 평면 1콜 = 총 3콜
   · 전 좌표는 게임 월드 단위(wu, 1wu = 2.56m) · 옵션의 m 단위 값은 wuPerM 로 환산
   · 색은 display-space(hex 값 그대로) 출력 · toneMapped 무관 · depthWrite 0
   · 사용 (인게임 인라인 스크립트 어디든 — THREE·scene 전역 존재):
       JIU_KARINA_CIRCLE_SWEEP_VFX.attach({
         scene: scene, wuPerM: WU_PER_M,
         sigilTexture: <THREE.Texture>,          // 또는 sigilUrl: 'assets/vfx/karina_soul_circle.webp'
       });
       // 매 프레임(animate 안): JIU_KARINA_CIRCLE_SWEEP_VFX.tick(dtSeconds);
       // 카리나 「영혼 수확」 발동 순간:
       JIU_KARINA_CIRCLE_SWEEP_VFX.play({
         x: karina.x, z: karina.z, sigilX: aoeX, sigilZ: aoeZ,
         sigilRadiusM: 2.4, targetY: 1.05,
         onStage: function (k, t) {}, onComplete: function (r) {}
       });
   · v5.6.54 배선: window.v5653KarinaRuneVfx 안의 api.play(...) 한 줄을 이 모듈의 play(...) 로 교체
     (README.md §5 체크리스트 · 기존 sea_petal_revive_vfx.js 의 karina_rune 프리셋과 공존 가능).
   ══════════════════════════════════════════════════════════════════════════════ */
(function (root) {
  'use strict';
  var VERSION = 'v1.0.1-v5654';
  var TAU = Math.PI * 2;
  var WU_PER_M = 1 / 2.56;               /* 게임 정본 WU_PER_M */

  /* ── 마법진 텍스처 기하 (art_20270102_karina_soul_circle_aaa 실측) ─────────
     1024px 원본 · 중심 (511.4, 511.4) · 외곽 고딕 아치 밴드 끝 r = 432px · 외곽 페이드 소멸 r = 502px
     → **보이는 마법진 외곽(페이드 끝 502px) = 판정 반경 sigilRadiusM(기본 1.90m = KARINA_HARVEST.radius)**
       · 고딕 아치 밴드 끝 432px = 1.635m · 평면 한 변 = 2×1.90×512/502 = 3.8765m
     → #92213 "범위가 저리 넓어?" → 실게임 판정 반경 1.90m 에 딱 맞춘 아담한 크기 */
  var FADE_PX = 502;                      /* 원본 알파가 0 이 되는 외곽 반경(px) — 이 반경 = sigilRadiusM */
  var RING_PX = 432;                      /* 외곽 고딕 아치 밴드 끝(px) */

  /* ── 프리셋 (초 단위 타임라인 · m 단위) ─────────────────────────────── */
  var PRESET = {
    karina_circle_sweep: {
      name: 'karina_circle_sweep', label: '카리나 「영혼 수확」 AAA 마법진 각인 스윕 + 룬 상승',
      count: 36, countMin: 18, countMax: 54,  /* v5.6.54 #92300: 24 × 1.5 = 36개 (마법진 링 위 촘촘한 원형 배치 · 원주 간격 0.281m) */
      radiusM: 1.9,                        /* ★ 판정 반경 = KARINA_HARVEST.radius 1.90m · 마법진 외곽(502px 페이드 끝) */
      ringPx: RING_PX, fadePx: FADE_PX,
      planeSideM: 2 * 1.9 * 512 / 502,     /* 3.8765m (외곽 페이드 끝 반경 1.90m) */
      shadowOpacity: 0.38,                 /* 흑요석·딥 제이드 음영 언더레이 (0.28~0.38 · #92213) */
      emitOpacity: 0.17,                   /* 에메랄드·자수정 발광 Additive 저농도 패스 */
      penRadiusPx: 426,                    /* 펜촉 궤도 = 룬 링 반경 — 외곽 고딕 아치 밴드(330~436px) 바깥 림 → 1.612m */
      runeSizeM: [0.26, 0.30],             /* v5.6.54 #92300: 0.52~0.60m × 0.50 = 0.26~0.30m (폭 0.72×) — 36개 원주 간격 0.281m · 아담하고 영롱한 고대 글리프 */
      runeRiseDelay: 0.05,                 /* 띡! 점등 후 그 원주 자리에서 바로 상승 시작 */
      smokePeak: [0.16, 0.28],             /* v5.6.54 #92313: 룬 뒤 영혼 연기 최대 불투명도 (opacity 0.16~0.28) */
      smokeLife: 1.15,                     /* 영혼 연기 수명(s) — 위로 살짝 퍼지며 페이드아웃 */
      smokePerRune: 5,                     /* 룬마다 연기 5모금 (상승 초·중·휘날림 시작·흡수 초·중반) */
      riseTopM: 2.25,
      tSweepEnd: 0.90,                     /* 0° → 360° 각인 완료 */
      tRiseStart: 0.25, tRiseEnd: 1.45,    /* 룬 순차 상승 (펜이 스친 각도 순서대로) */
      riseDur: 0.50,
      tFlutterEnd: 1.85, tAbsorbStart: 1.85,
      tSigilFadeStart: 1.85, tSigilFadeEnd: 2.35,
      tEnd: 2.65,
      sweepStartDeg: 0, sweepDirDeg: 360,  /* 12시 → 시계 방향 */
      stages: [
        { key: 'sweep',   t0: 0.00, t1: 0.90, ko: '① 마법진 각인 스윕 0° → 360°', sub: '시계 방향 · 펜촉이 스치는 룬마다 띡! 점등 · 0.25s부터 그 자리에서 상승 시작' },
        { key: 'rise',    t0: 0.90, t1: 1.45, ko: '② 불 들어온 룬 24개가 그 원주 자리에서 상승', sub: 'angle ≤ sweepAngle · 웨이브처럼 하나씩 수직 상승' },
        { key: 'flutter', t0: 1.45, t1: 1.85, ko: '③ 벚꽃처럼 사르르 휘날림', sub: '공중 부유 · tumble 회전' },
        { key: 'absorb',  t0: 1.85, t1: 2.65, ko: '④ 곡선 가속 수렴 → 카리나 흡수', sub: '2차 베지어 · 가슴 y 1.05m' },
        { key: 'done',    t0: 2.65, t1: 9.99, ko: '완료 — 영혼 룬 흡수', sub: 'absorbed' }
      ]
    }
  };

  var state = {
    scene: null, wuPerM: WU_PER_M, camAz: 0,
    tex: null, texInfo: null,
    sigilTex: null, sigilUrl: null, sigilLoading: false, sigilError: null,
    active: [], seq: 0, hold: false
  };

  /* ── 수학 헬퍼 ────────────────────────────────────────────────────────── */
  function fr(i, k) { var x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453123; return x - Math.floor(x); }
  function clamp01(x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
  function ss(a, b, x) { var t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function easeOutCubic(t) { var u = 1 - clamp01(t); return 1 - u * u * u; }
  function hexRgb(h) { return [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255]; }
  function mix3(a, b, t) { return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)]; }

  /* 색 팔레트 (게임 정본 연계 · AAA 마법진 팔레트 #3CFFC4~#8B5CF6) */
  var COL = {
    emerald: hexRgb(0x3CFFC4), jade: hexRgb(0x10B981), amethyst: hexRgb(0x8B5CF6),
    violetGlow: hexRgb(0x9B6BFF), white: hexRgb(0xFFFFFF), mintWhite: hexRgb(0xE6FFF4)
  };

  /* ── 절차 텍스처 2장 (CanvasTexture · 외부 에셋 0) ─────────────────────── */
  function makeTex(w, h, draw) {
    var TRE = root.THREE;
    var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    var g = cv.getContext('2d'); draw(g, w, h);
    var t = new TRE.CanvasTexture(cv);
    t.minFilter = TRE.LinearFilter; t.magFilter = TRE.LinearFilter; t.generateMipmaps = false;
    t.wrapS = TRE.ClampToEdgeWrapping; t.wrapT = TRE.ClampToEdgeWrapping;
    t.needsUpdate = true;
    return t;
  }

  /* 1) 영혼 룬 아틀라스 512² (2×2 · 각 256²) — 흰색 글리프(인스턴스 틴트로 에메랄드~자수정)
        #92240: 마법진 링 위에 크게 보이는 룬(화면 48px+) → 256² 타일로 또렷하게 */
  function drawRuneTile(g, ox, oy, idx) {
    var S = 128;
    g.save(); g.translate(ox, oy); g.scale(2, 2);
    var halo = g.createRadialGradient(64, 64, 3, 64, 64, 62);
    halo.addColorStop(0, 'rgba(255,255,255,0.50)'); halo.addColorStop(0.42, 'rgba(255,255,255,0.22)'); halo.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = halo; g.fillRect(0, 0, S, S);
    function path(fn) {
      g.save(); g.lineCap = 'butt'; g.lineJoin = 'miter'; g.miterLimit = 4;
      g.shadowColor = 'rgba(255,255,255,0.95)'; g.shadowBlur = 11;
      g.strokeStyle = 'rgba(255,255,255,0.98)'; g.lineWidth = 10.5; g.beginPath(); fn(); g.stroke();
      g.shadowBlur = 4; g.strokeStyle = 'rgba(255,255,255,1)'; g.lineWidth = 4.2; g.beginPath(); fn(); g.stroke();
      g.restore();
    }
    if (idx === 0) {            /* 각진 마름모 + 수직 척추 */
      path(function () {
        g.moveTo(64, 20); g.lineTo(100, 64); g.lineTo(64, 108); g.lineTo(28, 64); g.closePath();
        g.moveTo(64, 34); g.lineTo(64, 94);
        g.moveTo(46, 64); g.lineTo(82, 64);
      });
    } else if (idx === 1) {     /* 룬 F 갈래 — 수직 + 두 사선 */
      path(function () {
        g.moveTo(44, 20); g.lineTo(44, 108);
        g.moveTo(44, 62); g.lineTo(92, 24);
        g.moveTo(44, 62); g.lineTo(92, 102);
        g.moveTo(30, 84); g.lineTo(44, 108); g.lineTo(60, 92);
      });
    } else if (idx === 2) {     /* 갈매기 왕관 + 화살촉 */
      path(function () {
        g.moveTo(26, 38); g.lineTo(64, 20); g.lineTo(102, 38);
        g.moveTo(64, 20); g.lineTo(64, 108);
        g.moveTo(36, 74); g.lineTo(64, 102); g.lineTo(92, 74);
        g.moveTo(48, 52); g.lineTo(80, 52);
      });
    } else {                    /* 날개 마름모 — 긴 침 + 좌우 기둥 */
      path(function () {
        g.moveTo(64, 16); g.lineTo(84, 64); g.lineTo(64, 112); g.lineTo(44, 64); g.closePath();
        g.moveTo(24, 42); g.lineTo(24, 86);
        g.moveTo(104, 42); g.lineTo(104, 86);
        g.moveTo(24, 64); g.lineTo(44, 64);
        g.moveTo(84, 64); g.lineTo(104, 64);
      });
    }
    g.restore();
  }
  function drawRunes(g) { for (var k = 0; k < 4; k++) drawRuneTile(g, (k % 2) * 256, Math.floor(k / 2) * 256, k); }

  /* 2) 성광 아틀라스 512² (2×2 · 각 256²) — 모두 흰색(인스턴스 틴트) : ① 링 ② 디스크 ③ 별(스파크) ④ 오브 */
  function tileRing(g, ox, oy) {
    var c = 128;
    g.save(); g.translate(ox, oy);
    var gr = g.createRadialGradient(c, c, 0, c, c, 124);
    gr.addColorStop(0.00, 'rgba(255,255,255,0)'); gr.addColorStop(0.58, 'rgba(255,255,255,0)');
    gr.addColorStop(0.68, 'rgba(255,255,255,0.22)'); gr.addColorStop(0.76, 'rgba(255,255,255,0.92)');
    gr.addColorStop(0.82, 'rgba(255,255,255,0.55)'); gr.addColorStop(0.90, 'rgba(255,255,255,0.16)');
    gr.addColorStop(1.00, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(c, c, 124, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.95)'; g.lineWidth = 2.6; g.beginPath(); g.arc(c, c, 103, 0, TAU); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 1.6; g.beginPath(); g.arc(c, c, 86, 0, TAU); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,0.75)'; g.lineWidth = 2;
    for (var i = 0; i < 24; i++) { var a = i / 24 * TAU; g.beginPath(); g.moveTo(c + Math.cos(a) * 98, c + Math.sin(a) * 98); g.lineTo(c + Math.cos(a) * 110, c + Math.sin(a) * 110); g.stroke(); }
    g.restore();
  }
  function tileDisc(g, ox, oy) {
    var c = 128;
    g.save(); g.translate(ox, oy);
    var gr = g.createRadialGradient(c, c, 0, c, c, 126);
    gr.addColorStop(0.00, 'rgba(255,255,255,1.0)'); gr.addColorStop(0.16, 'rgba(255,255,255,0.86)');
    gr.addColorStop(0.34, 'rgba(255,255,255,0.46)'); gr.addColorStop(0.56, 'rgba(255,255,255,0.16)');
    gr.addColorStop(0.80, 'rgba(255,255,255,0.035)'); gr.addColorStop(1.00, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    g.restore();
  }
  function tileStar(g, ox, oy) {
    var S = 256;
    var img = g.createImageData(S, S), d = img.data;
    for (var y = 0; y < S; y++) {
      var yn = (y + 0.5) / S * 2 - 1;
      for (var x = 0; x < S; x++) {
        var xn = (x + 0.5) / S * 2 - 1;
        var r = Math.sqrt(xn * xn + yn * yn);
        if (r >= 1) continue;
        var core = Math.exp(-(xn * xn + yn * yn) / (2 * 0.085 * 0.085));
        var hx = Math.exp(-(yn * yn) / (2 * 0.024 * 0.024)) * Math.exp(-(xn * xn) / (2 * 0.40 * 0.40));
        var vy = Math.exp(-(xn * xn) / (2 * 0.024 * 0.024)) * Math.exp(-(yn * yn) / (2 * 0.40 * 0.40));
        var u1 = (xn + yn) * 0.70710678, v1 = (xn - yn) * 0.70710678;
        var dg = Math.exp(-(u1 * u1) / (2 * 0.018 * 0.018)) * Math.exp(-(v1 * v1) / (2 * 0.17 * 0.17))
               + Math.exp(-(v1 * v1) / (2 * 0.018 * 0.018)) * Math.exp(-(u1 * u1) / (2 * 0.17 * 0.17));
        var a = clamp01(core * 0.95 + (hx + vy) * 0.92 + dg * 0.42) * ss(1.0, 0.78, r);
        var k = (y * S + x) * 4; d[k] = 255; d[k + 1] = 255; d[k + 2] = 255; d[k + 3] = Math.round(a * 255);
      }
    }
    g.putImageData(img, ox, oy);
  }
  function tileOrb(g, ox, oy) {
    var S = 256, c = 128;
    g.save(); g.translate(ox, oy);
    var gr = g.createRadialGradient(c, c, 0, c, c, 126);
    gr.addColorStop(0.00, 'rgba(255,255,255,1.0)'); gr.addColorStop(0.10, 'rgba(255,255,255,0.92)');
    gr.addColorStop(0.24, 'rgba(255,255,255,0.48)'); gr.addColorStop(0.48, 'rgba(255,255,255,0.13)');
    gr.addColorStop(0.78, 'rgba(255,255,255,0.02)'); gr.addColorStop(1.00, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, S, S);
    g.restore();
  }
  function drawGlow(g) { tileRing(g, 0, 0); tileDisc(g, 256, 0); tileStar(g, 0, 256); tileOrb(g, 256, 256); }

  /* 3) 영혼 연기 아틀라스 512² (2×2 · 각 256²) — 흰색 소프트 연기(인스턴스 틴트로 에메랄드·자수정)
        v5.6.54 #92313: 룬 뒤로 스르륵 남는 몽환적 연기 — 타일마다 다른 결정적 구름(wisp blob 4겹) */
  var SMOKE_SEEDS = [
    [[0.00, 0.02, 0.33, 0.82], [-0.10, -0.07, 0.22, 0.55], [0.10, 0.07, 0.21, 0.50], [0.02, -0.12, 0.17, 0.42]],
    [[0.02, -0.01, 0.32, 0.80], [0.11, 0.05, 0.22, 0.55], [-0.09, 0.08, 0.20, 0.48], [-0.07, -0.11, 0.16, 0.40]],
    [[-0.01, 0.01, 0.32, 0.80], [-0.09, 0.09, 0.23, 0.56], [0.10, -0.06, 0.20, 0.48], [0.03, 0.12, 0.17, 0.42]],
    [[0.01, 0.00, 0.31, 0.78], [0.09, -0.08, 0.22, 0.55], [-0.10, -0.04, 0.21, 0.50], [0.04, 0.11, 0.16, 0.40]]
  ];
  function drawSmokeTile(g, ox, oy, idx) {
    var S = 256, c = 128;
    g.save(); g.translate(ox, oy);
    var seeds = SMOKE_SEEDS[idx % 4];
    for (var b = 0; b < seeds.length; b++) {
      var sd = seeds[b];
      var cx = c + sd[0] * S, cy = c + sd[1] * S, rad = sd[2] * S, al = sd[3];
      var gr = g.createRadialGradient(cx, cy, 0, cx, cy, rad);
      gr.addColorStop(0.00, 'rgba(255,255,255,' + al + ')');
      gr.addColorStop(0.34, 'rgba(255,255,255,' + (al * 0.62).toFixed(3) + ')');
      gr.addColorStop(0.68, 'rgba(255,255,255,' + (al * 0.22).toFixed(3) + ')');
      gr.addColorStop(1.00, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, rad, 0, TAU); g.fill();
    }
    g.restore();
  }
  function drawSmoke(g) { for (var k = 0; k < 4; k++) drawSmokeTile(g, (k % 2) * 256, Math.floor(k / 2) * 256, k); }

  /* uv 렉트: 아틀라스 타일 (col,row) — CanvasTexture flipY=true 기준 */
  function uvRect(col, row, nx, ny, inset) {
    var w = 1 / nx, h = 1 / ny, ins = inset || 0.006;
    return [col * w + ins * w, 1 - (row + 1) * h + ins * h, w * (1 - 2 * ins), h * (1 - 2 * ins)];
  }
  var UV = {
    rune: [uvRect(0, 0, 2, 2, 0.02), uvRect(1, 0, 2, 2, 0.02), uvRect(0, 1, 2, 2, 0.02), uvRect(1, 1, 2, 2, 0.02)],
    glowRing: uvRect(0, 0, 2, 2, 0.004), glowDisc: uvRect(1, 0, 2, 2, 0.004),
    glowStar: uvRect(0, 1, 2, 2, 0.004), glowOrb: uvRect(1, 1, 2, 2, 0.004),
    smoke: [uvRect(0, 0, 2, 2, 0.02), uvRect(1, 0, 2, 2, 0.02), uvRect(0, 1, 2, 2, 0.02), uvRect(1, 1, 2, 2, 0.02)]
  };

  function ensureTex() {
    if (state.tex) return state.tex;
    state.tex = {
      rune: makeTex(512, 512, drawRunes),
      glow: makeTex(512, 512, drawGlow),
      smoke: makeTex(512, 512, drawSmoke),
      blank: makeTex(2, 2, function (g) { g.clearRect(0, 0, 2, 2); })
    };
    state.texInfo = { rune: [512, 512, '2x2'], glow: [512, 512, '2x2: ring/disc/star/orb'], smoke: [512, 512, '2x2: wisp puff'], sigil: [1024, 1024, 'external: karina_soul_circle_rgba.webp'] };
    return state.tex;
  }

  /* ── 마법진 텍스처 로더 ─────────────────────────────────────────────── */
  function setSigilTexture(t) {
    if (!t) return;
    try {
      var TRE = root.THREE;
      if (TRE.LinearFilter) { t.minFilter = TRE.LinearMipmapLinearFilter || TRE.LinearFilter; t.magFilter = TRE.LinearFilter; }
      t.wrapS = TRE.ClampToEdgeWrapping; t.wrapT = TRE.ClampToEdgeWrapping;
      t.anisotropy = 4; t.needsUpdate = true;
    } catch (e) {}
    state.sigilTex = t; state.sigilError = null;
  }
  function loadSigilUrl(url) {
    if (!url) return;
    if (state.sigilTex && state.sigilUrl === url) return;
    state.sigilUrl = url; state.sigilLoading = true; state.sigilError = null;
    try {
      var TRE = root.THREE;
      var ld = new TRE.TextureLoader();
      ld.load(url, function (t) { state.sigilLoading = false; setSigilTexture(t); },
        undefined, function () { state.sigilLoading = false; state.sigilError = 'load_failed:' + url; });
    } catch (e) { state.sigilLoading = false; state.sigilError = String(e && e.message || e); }
  }

  /* ── 인스턴스 셰이더 (InstancedMesh 1콜 · 아틀라스 UV 렉트 · tint · alpha) ── */
  var VERT = [
    'attribute vec4 aUvRect;',
    'attribute vec3 aTint;',
    'attribute float aAlpha;',
    'varying vec2 vUv; varying vec3 vTint; varying float vAlpha;',
    'void main() {',
    '  vUv = uv * aUvRect.zw + aUvRect.xy;',
    '  vTint = aTint; vAlpha = aAlpha;',
    '  #ifdef USE_INSTANCING',
    '    vec4 wp = instanceMatrix * vec4(position, 1.0);',
    '  #else',
    '    vec4 wp = vec4(position, 1.0);',
    '  #endif',
    '  gl_Position = projectionMatrix * modelViewMatrix * wp;',
    '}'
  ].join('\n');
  var FRAG = [
    'uniform sampler2D map;',
    'varying vec2 vUv; varying vec3 vTint; varying float vAlpha;',
    'void main() {',
    '  vec4 t = texture2D(map, vUv);',
    '  float a = t.a * vAlpha;',
    '  if (a < 0.0035) discard;',
    '  gl_FragColor = vec4(t.rgb * vTint, a);',
    '}'
  ].join('\n');

  function makeLayer(tex, blending, capacity) {
    var TRE = root.THREE;
    var geo = new TRE.PlaneGeometry(1, 1);
    var mat = new TRE.ShaderMaterial({
      uniforms: { map: { value: tex } },
      vertexShader: VERT, fragmentShader: FRAG,
      transparent: true, depthWrite: false, depthTest: true,
      blending: blending, side: TRE.DoubleSide, toneMapped: false
    });
    var mesh = new TRE.InstancedMesh(geo, mat, capacity);
    mesh.instanceMatrix.setUsage(TRE.DynamicDrawUsage);
    mesh.frustumCulled = false; mesh.renderOrder = 6; mesh.count = 0;
    var uvArr = new Float32Array(capacity * 4), tintArr = new Float32Array(capacity * 3), alphaArr = new Float32Array(capacity);
    var aUv = new TRE.InstancedBufferAttribute(uvArr, 4); aUv.setUsage(TRE.DynamicDrawUsage);
    var aTi = new TRE.InstancedBufferAttribute(tintArr, 3); aTi.setUsage(TRE.DynamicDrawUsage);
    var aAl = new TRE.InstancedBufferAttribute(alphaArr, 1); aAl.setUsage(TRE.DynamicDrawUsage);
    geo.setAttribute('aUvRect', aUv); geo.setAttribute('aTint', aTi); geo.setAttribute('aAlpha', aAl);
    return { mesh: mesh, uv: uvArr, tint: tintArr, alpha: alphaArr, aUv: aUv, aTi: aTi, aAl: aAl, cap: capacity, used: 0, dummy: new TRE.Object3D() };
  }
  function layerReset(L) { L.used = 0; }
  function layerPush(L, px, py, pz, rx, ry, rz, sx, sy, sz, uvr, col, a) {
    if (L.used >= L.cap) return;
    var i = L.used++, d = L.dummy;
    d.position.set(px, py, pz); d.rotation.set(rx, ry, rz); d.scale.set(sx, sy, sz); d.updateMatrix();
    L.mesh.setMatrixAt(i, d.matrix);
    var k4 = i * 4; L.uv[k4] = uvr[0]; L.uv[k4 + 1] = uvr[1]; L.uv[k4 + 2] = uvr[2]; L.uv[k4 + 3] = uvr[3];
    var k3 = i * 3; L.tint[k3] = col[0]; L.tint[k3 + 1] = col[1]; L.tint[k3 + 2] = col[2];
    L.alpha[i] = a;
  }
  function layerFlush(L) {
    L.mesh.count = L.used;
    L.mesh.instanceMatrix.needsUpdate = true;
    L.aUv.needsUpdate = true; L.aTi.needsUpdate = true; L.aAl.needsUpdate = true;
  }
  function layerDispose(L) {
    if (!L) return;
    try { L.mesh.geometry.dispose(); L.mesh.material.dispose(); } catch (e) {}
    if (L.mesh.parent) L.mesh.parent.remove(L.mesh);
  }

  /* ── 마법진 각인 스윕 셰이더 ──────────────────────────────────────────────
     uv 중심 기준 시계 방향 각도 a = atan2(dx, dy) (12시 = 0, 3시 = 90°, 6시 = 180°)
     · 패스 1 (base · NormalBlending) : 흑요석/딥 제이드 흡수 음영 언더레이(halo) + 마법진 원화(art) over 합성
       → 밝은 바닥(대교 사암 등)에서도 바닥 밝기가 꺾여 에메랄드·자수정이 보석처럼 살아남 (#92213)
     · 패스 2 (emit · AdditiveBlending · 저농도) : 에메랄드·자수정 발광 + 펜촉 백록 글로우
     두 패스 모두 uSweep 라디안까지 글자가 불이 들어오고(uHot), 선두(since≈0)에 펜촉 발광이 붙는다 */
  var ANGLE_GLSL = [
    '  vec2 p = vUv - 0.5;',
    '  float rr = dot(p, p);',
    '  float ang = (rr < 1e-9) ? 0.0 : atan(p.x, p.y);',
    '  if (ang < 0.0) ang += 6.28318530718;',
    '  float soft = 0.055;',
    '  float rev = (uSweep >= 6.2830) ? 1.0 : (1.0 - smoothstep(uSweep - soft, uSweep, ang));',
    '  float since = max(uSweep - ang, 0.0);',
    '  float trail = exp(-since / 0.40) * uHot;',
    '  float head  = exp(-since / 0.060) * uHot;'
  ].join('\n');

  var SIGIL_VERT = [
    'varying vec2 vUv;',
    'void main() {',
    '  vUv = uv;',
    '  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);',
    '}'
  ].join('\n');

  /* 패스 1 — 흡수 음영 언더레이 + 원화 over 합성 (NormalBlending) */
  var SIGIL_BASE_FRAG = [
    'precision highp float;',
    'uniform sampler2D uMap;',
    'uniform float uSweep; uniform float uHot; uniform float uAlpha; uniform float uBright; uniform float uShadow;',
    'varying vec2 vUv;',
    'void main() {',
    '  vec4 t = texture2D(uMap, vUv);',
    '  float halo = t.a;',
    '  for (int k = 0; k < 8; k++) {',
    '    float aa = float(k) * 0.78539816339;',
    '    vec2 d = vec2(cos(aa), sin(aa));',
    '    halo = max(halo, texture2D(uMap, vUv + d * (2.5 / 1024.0)).a * 0.86);',
    '    halo = max(halo, texture2D(uMap, vUv + d * (5.5 / 1024.0)).a * 0.62);',
    '  }',
    '  halo = clamp(halo, 0.0, 1.0);',
    ANGLE_GLSL,
    '  float aArt = min(1.0, t.a * 1.20) * rev * uAlpha;',
    '  float ruv = length(p) * 2.0;',
    '  float bed = 1.0 - smoothstep(0.80, 0.995, ruv);',
    '  float aSh = max(halo * 0.92, bed * 0.90) * rev * uShadow;',
    '  if (aArt < 0.002 && aSh < 0.002) discard;',
    '  float lum = dot(t.rgb, vec3(0.299, 0.587, 0.114));',
    '  float satB = max(t.r, max(t.g, t.b)) - min(t.r, min(t.g, t.b));',
    '  vec3 col = mix(vec3(lum), t.rgb, 1.48);',
    '  col = pow(max(col, vec3(0.0)), vec3(1.12)) * 1.10;',
    '  col *= mix(0.72, 1.16, clamp(satB * 1.45, 0.0, 1.0));',  /* 금속 리브는 차분하게 · 보석(채도 높은 픽셀)은 더 쨍하게 (#92213) */
    '  col *= (0.90 + 0.55 * trail);',
    '  col += vec3(0.50, 1.00, 0.80) * head * 0.95;',
    '  col = mix(col, vec3(0.90, 1.00, 0.96), min(1.0, head * 0.80));',
    '  col *= uBright;',
    '  vec3 shCol = mix(vec3(0.012, 0.016, 0.026), vec3(0.016, 0.080, 0.062), 0.25 + 0.50 * trail);',
    '  float aOut = aArt + aSh * (1.0 - aArt);',
    '  if (aOut < 0.003) discard;',
    '  vec3 cOut = (col * aArt + shCol * aSh * (1.0 - aArt)) / max(aOut, 1e-4);',
    '  gl_FragColor = vec4(cOut, aOut);',
    '}'
  ].join('\n');

  /* 패스 2 — 에메랄드·자수정 발광 (AdditiveBlending · 저농도 uEm)
     #92226 ②③: 각인 완료 후 안→밖으로 퍼지는 호흡 펄스(uPulseR/uPulseA) + 문양 미세 발광(uBreath · 채도 가중) */
  var SIGIL_EMIT_FRAG = [
    'precision highp float;',
    'uniform sampler2D uMap;',
    'uniform float uSweep; uniform float uHot; uniform float uEm; uniform float uFlash;',
    'uniform float uPulseR; uniform float uPulseA; uniform float uBreath;',
    'varying vec2 vUv;',
    'void main() {',
    '  vec4 t = texture2D(uMap, vUv);',
    '  if (t.a < 0.002) discard;',
    ANGLE_GLSL,
    '  float rad01 = length(p) * 2.0;',
    '  float band = exp(-pow((rad01 - uPulseR) / 0.075, 2.0)) * uPulseA;',
    '  float lum = dot(t.rgb, vec3(0.299, 0.587, 0.114));',
    '  vec3 satc = mix(vec3(lum), t.rgb, 1.45);',
    '  float sat = max(t.r, max(t.g, t.b)) - min(t.r, min(t.g, t.b));',
    '  vec3 em = satc * (0.34 + 0.50 * sat) * (0.60 + 0.50 * trail + 0.55 * head);',
    '  em += vec3(0.45, 1.00, 0.80) * head * 0.85;',
    '  em *= (1.0 + 0.18 * uBreath);',
    '  em *= (1.0 + 0.35 * uFlash + 1.90 * band);',
    '  float a = smoothstep(0.12, 0.50, t.a) * rev * uEm;',
    '  if (a < 0.004) discard;',
    '  gl_FragColor = vec4(em, a);',
    '}'
  ].join('\n');

  function makeSigilPlane(wpm, rad, shadowOpacity, emitOpacity) {
    var TRE = root.THREE;
    var tex = ensureTex();
    var uMapRef = { value: state.sigilTex || tex.blank };
    var uSweep = { value: 0 }, uHot = { value: 1 };
    var uBase = {
      uMap: uMapRef, uSweep: uSweep, uHot: uHot,
      uAlpha: { value: 0.95 }, uBright: { value: 1 }, uShadow: { value: shadowOpacity }
    };
    var uEm = {
      uMap: uMapRef, uSweep: uSweep, uHot: uHot,
      uEm: { value: emitOpacity }, uFlash: { value: 0 },
      uPulseR: { value: 0 }, uPulseA: { value: 0 }, uBreath: { value: 0 }
    };
    var matBase = new TRE.ShaderMaterial({
      uniforms: uBase, vertexShader: SIGIL_VERT, fragmentShader: SIGIL_BASE_FRAG,
      transparent: true, depthWrite: false, depthTest: true,
      blending: TRE.NormalBlending, side: TRE.DoubleSide, toneMapped: false
    });
    var matEmit = new TRE.ShaderMaterial({
      uniforms: uEm, vertexShader: SIGIL_VERT, fragmentShader: SIGIL_EMIT_FRAG,
      transparent: true, depthWrite: false, depthTest: true,
      blending: TRE.AdditiveBlending, side: TRE.DoubleSide, toneMapped: false
    });
    var geo = new TRE.PlaneGeometry(1, 1);
    var mesh = new TRE.Mesh(geo, matBase);
    var meshE = new TRE.Mesh(geo, matEmit);
    var sideM = 2 * rad * 512 / FADE_PX;          /* 502px 페이드 끝 = rad m → 평면 한 변 */
    var sideWU = sideM * wpm;
    mesh.scale.set(sideWU, sideWU, 1); mesh.rotation.x = -Math.PI / 2;
    mesh.frustumCulled = false; mesh.renderOrder = 3;
    meshE.scale.set(sideWU, sideWU, 1); meshE.rotation.x = -Math.PI / 2;
    meshE.frustumCulled = false; meshE.renderOrder = 4;
    return { mesh: mesh, mat: matBase, u: uBase, emit: meshE, emitMat: matEmit, uEm: uEm, geo: geo, sideWU: sideWU, sideM: sideM };
  }

  /* ── 이펙트 생성 ─────────────────────────────────────────────────────── */
  function startEffect(opts) {
    var TRE = root.THREE;
    if (!TRE || !state.scene) return null;
    opts = opts || {};
    var P = PRESET.karina_circle_sweep;
    var tex = ensureTex();
    var wpm = (opts.wuPerM != null) ? opts.wuPerM : state.wuPerM;
    var count = Math.max(P.countMin, Math.min(P.countMax, Math.round(opts.count != null ? opts.count : P.count)));
    var grp = new TRE.Group(); grp.name = 'jiuKarinaCircleSweepFx_' + (state.seq + 1);
    var sigilX = (opts.sigilX != null ? opts.sigilX : (opts.x || 0));
    var sigilZ = (opts.sigilZ != null ? opts.sigilZ : (opts.z || 0));
    var sigilRadiusM = (opts.sigilRadiusM != null ? opts.sigilRadiusM : P.radiusM);
    var shadowOp = (opts.shadowOpacity != null) ? opts.shadowOpacity : P.shadowOpacity;
    var emitOp = (opts.emitOpacity != null) ? opts.emitOpacity : P.emitOpacity;
    var sig = makeSigilPlane(wpm, sigilRadiusM, shadowOp, emitOp);
    sig.mesh.position.set(sigilX, (opts.y || 0) + 0.010, sigilZ);
    sig.emit.position.set(sigilX, (opts.y || 0) + 0.012, sigilZ);
    var runes = makeLayer(tex.rune, TRE.NormalBlending, count);   /* #92213: NormalBlending — 밝은 바닥에서도 에메랄드·자수정 색이 날아가지 않고 보석처럼 */
    var glows = makeLayer(tex.glow, TRE.AdditiveBlending, 64);
    /* v5.6.54 #92313: 룬 뒤 영혼 연기 — InstancedMesh 1드로우콜(NormalBlending · 룬/성광 뒤 renderOrder 5) */
    var smoke = makeLayer(tex.smoke, TRE.NormalBlending, Math.max(8, Math.min(320, count * P.smokePerRune + 8)));
    smoke.mesh.renderOrder = 5;
    grp.add(sig.mesh); grp.add(sig.emit); grp.add(runes.mesh); grp.add(glows.mesh); grp.add(smoke.mesh);
    state.scene.add(grp);

    var fx = {
      id: 'kcsw' + (++state.seq), mode: 'karina_circle_sweep', P: P, t: 0, wpm: wpm, count: count,
      group: grp, sigil: sig.mesh, sigilMat: sig.mat, sigilEmit: sig.emit, sigilEmitMat: sig.emitMat,
      sigilGeo: sig.geo, u: sig.u, uEm: sig.uEm, planeSideM: sig.sideM, planeSideWU: sig.sideWU,
      shadowOpacity: shadowOp, emitOpacity: emitOp,
      runes: runes, glows: glows, smoke: smoke,
      smokePuffs: [], smokeEmit: (function () { var a = []; for (var si = 0; si < count; si++) a.push(0); return a; })(), smokeEmitted: 0,
      x: (opts.x || 0), z: (opts.z || 0), y: (opts.y || 0),
      sigilX: sigilX, sigilZ: sigilZ, sigilRadiusM: sigilRadiusM,
      targetY: (opts.targetY != null ? opts.targetY : 1.05),
      camAz: (opts.camAz != null) ? opts.camAz : state.camAz,
      done: false, dead: false, stage: null, stageLog: [], completed: null,
      onStage: typeof opts.onStage === 'function' ? opts.onStage : null,
      onComplete: typeof opts.onComplete === 'function' ? opts.onComplete : null
    };
    state.active.push(fx);
    fx.stop = function () { stopEffect(fx); state.active = state.active.filter(function (f) { return !f.dead; }); };
    updateEffect(fx, 0);
    return fx;
  }

  /* v5.6.54 #92313: 룬마다 5모금 — 상승 초·중 / 휘날림 시작 / 흡수 초·중반. 결정적(fr) 발사 시각 */
  function smokeEmitTime(k, P, ts, dur) {
    if (k === 0) return ts + dur * 0.12;
    if (k === 1) return ts + dur * 0.62;
    if (k === 2) return ts + dur + 0.14;
    if (k === 3) return P.tAbsorbStart + 0.20;
    return P.tAbsorbStart + 0.52;
  }
  function emitRuneSmoke(fx, i, t, ts, dur, px, py, pz, baseCol) {
    var P = fx.P, nMax = P.smokePerRune, k = fx.smokeEmit[i];
    while (k < nMax && t >= smokeEmitTime(k, P, ts, dur)) {
      var life = 0.95 + 0.30 * fr(i, 41 + k);                                   /* 0.95~1.25s */
      var peak = P.smokePeak[0] + fr(i, 47 + k) * (P.smokePeak[1] - P.smokePeak[0]);   /* opacity 0.16~0.28 */
      var size0 = 0.34 + 0.14 * fr(i, 53 + k);
      var size1 = size0 * (1.9 + 0.6 * fr(i, 59 + k));
      var rise = 0.22 + 0.24 * fr(i, 61 + k);
      var ang = fr(i, 67 + k) * TAU;
      var drift = 0.05 + 0.10 * fr(i, 71 + k);
      fx.smokePuffs.push({
        x: px, y: py, z: pz, t0: t, life: life, peak: peak, size0: size0, size1: size1, rise: rise,
        dx: Math.cos(ang) * drift, dz: Math.sin(ang) * drift,
        spin: (fr(i, 83 + k) - 0.5) * 1.2, tile: UV.smoke[(i + k) % 4],
        col: mix3(baseCol, COL.jade, 0.22)
      });
      fx.smokeEmitted++; k++;
    }
    fx.smokeEmit[i] = k;
  }

  /* ── 프레임 업데이트 — 「영혼 수확」 각인 스윕 + 순차 룬 상승 + 흡수 ──────── */
  function updateKarinaSweep(fx, t) {
    var P = fx.P, wpm = fx.wpm, M = wpm;
    var S = fx.runes, G = fx.glows; layerReset(S); layerReset(G);
    var sx = fx.sigilX, sz = fx.sigilZ, sy = fx.y;
    var txc = fx.x, tzc = fx.z, tyc = fx.y + fx.targetY * M;      /* 카리나 가슴(wu) */
    var rad = fx.sigilRadiusM, camAz = fx.camAz;

    /* ── ① 마법진 각인 스윕 유니폼 ── */
    var sweepRad = TAU * clamp01(t / P.tSweepEnd);
    var hot = (t <= P.tSweepEnd) ? 1.0 : (1.0 - 0.85 * ss(0.0, 0.40, t - P.tSweepEnd));
    var flash = (t >= P.tSweepEnd) ? Math.exp(-(t - P.tSweepEnd) / 0.16) : 0.0;
    var fade = 1.0 - ss(P.tSigilFadeStart, P.tSigilFadeEnd, t);
    fx.u.uSweep.value = sweepRad;
    fx.u.uHot.value = hot;
    fx.u.uAlpha.value = 0.95 * fade;
    fx.u.uBright.value = 1.0 + 0.30 * flash;
    fx.uEm.uSweep.value = sweepRad;
    fx.uEm.uHot.value = hot;
    fx.uEm.uFlash.value = flash;
    /* #92226 ② 호흡 펄스 — 각인 완료(0.90s) 직후부터 안→밖으로 퍼지는 빛 물결(주기 0.95s · 첫 물결 강하게) */
    var pulseR = 0, pulseA = 0, breath = 0;
    if (t >= P.tSweepEnd) {
      var pt = t - P.tSweepEnd;
      var cyc = 0.95, phw = (pt % cyc) / cyc;
      pulseR = phw * 1.04;
      var fadeP = 1.0 - ss(P.tSigilFadeStart - 0.10, P.tSigilFadeEnd, t);
      pulseA = (0.85 * Math.exp(-pt / 0.85) + 0.32) * fadeP * (1.0 - ss(0.78, 1.0, phw));
      breath = (0.5 + 0.5 * Math.sin(pt * 3.30 - 1.57)) * fadeP;
    }
    fx.uEm.uPulseR.value = pulseR;
    fx.uEm.uPulseA.value = pulseA;
    fx.uEm.uBreath.value = breath;
    if (state.sigilTex && fx.u.uMap.value !== state.sigilTex) fx.u.uMap.value = state.sigilTex;
    fx.sigil.visible = fade > 0.002;
    fx.sigilEmit.visible = fade > 0.002;

    /* ── ②③④ 룬 36개(v5.6.54 #92300 · 0.26~0.30m) — 마법진 링(반경 penR) 위 원형 배치 ──
       펜이 스치면 띡! 점등(0~0.90s) → 그 원주 자리에서 바로 수직 상승(0.25~1.45s)
       → 공중 휘날림(1.45~1.85s) → 곡선 가속 카리나 가슴 흡수(1.85~2.65s) */
    var penR = rad * P.penRadiusPx / FADE_PX;                  /* 펜촉 궤도 = 룬 링 반경(m) — 392px → rad 1.90m 에서 1.484m */
    var ringR = penR;
    for (var i = 0; i < fx.count; i++) {
      var a0 = ((i + 0.5) / fx.count) * TAU;                    /* 12시 → 시계 방향 · 정확히 원형 배치 */
      var bx = sx + Math.sin(a0) * ringR * M, bz = sz - Math.cos(a0) * ringR * M;
      var tHit = (a0 / TAU) * P.tSweepEnd;                      /* 펜이 이 룬을 스치는 시각 */
      var ageHit = t - tHit;
      var ts = Math.max(P.tRiseStart, tHit + P.runeRiseDelay);  /* 띡! 직후 그 원주 자리에서 상승 */
      var dur = Math.min(P.riseDur, Math.max(0.24, P.tRiseEnd - ts));
      var h1 = 1.10 + fr(i, 4) * 1.20;
      var sizeM = P.runeSizeM[0] + fr(i, 5) * (P.runeSizeM[1] - P.runeSizeM[0]);
      var WID = 0.72;                                           /* 룬 가로/세로 비 — 36개 원주 간격(0.281m) 안에 또렷하게 (폭 0.187~0.216m) */
      var ph = fr(i, 6) * TAU;
      var mixHue = clamp01(fr(i, 7) * 0.78 + 0.10);
      var runeTile = (i * 7 + 3) % 4;
      var baseCol = mix3(COL.emerald, COL.amethyst, mixHue);
      var driftYaw = fr(i, 8) * TAU;
      var driftLen = 0.30 + fr(i, 9) * 0.42;
      var swayAmp = 0.16 + 0.10 * fr(i, 11);
      var spiralSign = fr(i, 10) > 0.5 ? 1 : -1;
      var flash = ageHit >= 0 ? Math.exp(-ageHit / 0.11) : 0;
      var flatZ = -a0;                                          /* 바닥 누운 자세 — 룬 머리가 원주 바깥을 향함 */

      var px, py, pz, rx, ry, rz, sc, alpha, tint;
      if (t < tHit) {
        /* 점등 전 — 어두운 딥 제이드 새김으로 옅게 (펜이 스칠 때 띡!) */
        px = bx; py = sy + 0.011; pz = bz;
        rx = -Math.PI / 2; ry = 0; rz = flatZ;
        sc = sizeM * 0.92 * M;
        alpha = 0.22;
        tint = mix3(COL.jade, COL.emerald, 0.45);
        layerPush(S, px, py, pz, rx, ry, rz, sc * WID, sc, sc, UV.rune[runeTile], tint, alpha);
        continue;
      }
      if (t < ts) {
        /* ① 펜이 스친 직후 — 그 자리에서 띡! 밝게 점등 (상승 전 잠깐) */
        px = bx; py = sy + 0.013; pz = bz;
        rx = -Math.PI / 2; ry = 0; rz = flatZ;
        sc = sizeM * (0.92 + 0.24 * flash) * M;
        alpha = 0.95;
        tint = mix3(baseCol, COL.white, 0.18 + 0.66 * flash);
        layerPush(S, px, py, pz, rx, ry, rz, sc * WID, sc, sc, UV.rune[runeTile], tint, alpha);
        continue;
      }
      if (t < ts + dur) {
        /* ② 그 원주 자리에서 수직 상승 — 바닥에 누웠다가 세워지며 회전 */
        var pr = clamp01((t - ts) / dur);
        var ep = pr * pr * (3 - 2 * pr);
        var yR = 0.035 + (h1 - 0.035) * ep;
        var spiral = 0.030 * Math.sin(pr * Math.PI) * spiralSign;
        px = bx + Math.cos(a0 + 1.57) * spiral * M; pz = bz + Math.sin(a0 + 1.57) * spiral * M;
        py = sy + yR * M;
        var up = ss(0.0, 0.26, pr);
        rx = lerp(-Math.PI / 2, 0.10 * Math.sin(t * 1.4 + ph), up);
        ry = (t * (0.85 + fr(i, 12) * 0.5) + ph) * up;
        rz = lerp(flatZ, Math.sin(t * 1.1 + ph) * 0.35, up);
        sc = sizeM * (0.92 + 0.08 * up + 0.26 * flash) * M;
        alpha = ss(0.0, 0.08, pr) * 0.98;
        tint = mix3(baseCol, COL.white, 0.05 * Math.sin(pr * Math.PI) + 0.05 + 0.58 * flash);
      } else if (t < P.tAbsorbStart) {
        /* ③ 공중에서 벚꽃처럼 잠깐 사르르 휘날림 */
        var d = t - (ts + dur);
        var dd = clamp01(d / Math.max(0.05, P.tAbsorbStart - (ts + dur)));
        var sway = Math.sin(d * 2.3 + ph) * swayAmp;
        var sway2 = Math.cos(d * 1.7 + ph * 1.3) * 0.10;
        px = bx + (Math.cos(driftYaw) * driftLen * dd + Math.cos(a0 + 1.57) * sway) * M;
        pz = bz + (Math.sin(driftYaw) * driftLen * dd + Math.sin(a0 + 1.57) * sway) * M;
        py = sy + (h1 + 0.16 * Math.sin(d * 1.6 + ph) - 0.26 * dd + 0.05 * sway2) * M;
        rx = Math.sin(t * 1.5 + ph) * 0.75;
        ry = t * 1.55 + ph;
        rz = Math.cos(t * 1.15 + ph) * 0.85 + sway * 1.2;
        sc = sizeM * M;
        alpha = 0.98;
        tint = mix3(baseCol, COL.white, 0.03 + 0.05 * Math.sin(t * 3.0 + ph));
      } else if (t < P.tEnd) {
        /* ④ 곡선 가속 수렴 → 카리나 본체 흡수 (2차 베지어 · pow(u,1.95) 가속) */
        var tAbs = P.tAbsorbStart;
        var dA = tAbs - (ts + dur);
        var swayA = Math.sin(dA * 2.3 + ph) * swayAmp;
        var p0x = bx + (Math.cos(driftYaw) * driftLen + Math.cos(a0 + 1.57) * swayA) * M;
        var p0z = bz + (Math.sin(driftYaw) * driftLen + Math.sin(a0 + 1.57) * swayA) * M;
        var p0y = sy + (h1 + 0.16 * Math.sin(dA * 1.6 + ph) - 0.26) * M;
        var u2 = clamp01((t - tAbs) / (P.tEnd - tAbs - 0.04));
        var s2 = Math.pow(u2, 1.95);
        var mdx = (p0x + txc) * 0.5, mdz = (p0z + tzc) * 0.5, mdy = (p0y + tyc) * 0.5;
        var hx = txc - p0x, hz = tzc - p0z, hl = Math.max(1e-4, Math.hypot(hx, hz));
        var sideSign = (i % 2 === 0) ? 1 : -1;
        var bulge = (0.35 + 0.45 * fr(i, 14)) * sideSign;
        var ctrlX = mdx + (-hz / hl) * (bulge * hl) * 0.9;
        var ctrlZ = mdz + (hx / hl) * (bulge * hl) * 0.9;
        var ctrlY = mdy + (0.30 + 0.30 * fr(i, 15)) * M;
        var iu = 1 - s2;
        px = iu * iu * p0x + 2 * iu * s2 * ctrlX + s2 * s2 * txc;
        py = iu * iu * p0y + 2 * iu * s2 * ctrlY + s2 * s2 * tyc;
        pz = iu * iu * p0z + 2 * iu * s2 * ctrlZ + s2 * s2 * tzc;
        rx = Math.sin(t * (1.5 + 5.0 * s2) + ph) * (0.75 - 0.4 * s2);
        ry = t * (1.55 + 7.0 * s2) + ph;
        rz = Math.cos(t * (1.15 + 4.0 * s2) + ph) * (0.85 - 0.45 * s2);
        sc = sizeM * (1.0 - 0.42 * ss(0.55, 1.0, u2)) * M;
        alpha = (1 - ss(0.80, 1.0, u2)) * 0.98;
        tint = mix3(baseCol, COL.violetGlow, ss(0.15, 0.7, u2) * 0.55);
        tint = mix3(tint, COL.white, ss(0.78, 1.0, u2) * 0.45);
      } else { continue; }
      layerPush(S, px, py, pz, rx, ry, rz, sc * WID, sc, sc, UV.rune[runeTile], tint, alpha);
      /* v5.6.54 #92313: 룬이 떠오르고 휘날리며 흡수되는 동안 — 그 룬 뒤에 영혼 연기 한 모금씩 남긴다 */
      emitRuneSmoke(fx, i, t, ts, dur, px, py, pz, baseCol);
    }

    /* v5.6.54 #92313: 영혼 연기 렌더 — 룬 뒤에서 스르륵 피어올라 위로 살짝 퍼지며 사그라듦 (NormalBlending · 1콜) */
    var SM = fx.smoke; layerReset(SM);
    if (fx.smokePuffs.length) {
      var keep = [];
      for (var sp2 = 0; sp2 < fx.smokePuffs.length; sp2++) {
        var pf2 = fx.smokePuffs[sp2];
        var agS = t - pf2.t0;
        if (agS < 0) { keep.push(pf2); continue; }
        if (agS >= pf2.life) continue;
        keep.push(pf2);
        var us = agS / pf2.life;
        var riseY = pf2.rise * easeOutCubic(us);
        var grow = 1.0 + (pf2.size1 / pf2.size0 - 1.0) * easeOutCubic(us);
        var szM = pf2.size0 * grow;
        var aS = pf2.peak * ss(0.0, 0.18, agS) * (1.0 - ss(0.40, 1.0, us));
        if (aS <= 0.003) continue;
        var driftW = easeOutCubic(us);
        layerPush(SM, pf2.x + pf2.dx * M * driftW, pf2.y + riseY * M, pf2.z + pf2.dz * M * driftW,
          0, camAz, pf2.spin * agS, szM * M, szM * M, 1, pf2.tile, pf2.col, aS);
      }
      fx.smokePuffs = keep.length > SM.cap ? keep.slice(keep.length - SM.cap) : keep;
    }
    layerFlush(SM);

    /* ── 성광 레이어 ── */
    function gGround(tile, px, py, pz, sizeM, spin, col, a) { layerPush(G, px, py, pz, -Math.PI / 2, 0, spin, sizeM * M, sizeM * M, 1, tile, col, a); }
    function gBill(tile, px, py, pz, sizeM, col, a, spin) { layerPush(G, px, py, pz, 0, camAz, spin || 0, sizeM * M, sizeM * M, 1, tile, col, a); }

    /* ① 펜촉 스파크 — 선두 각도(penA) 위치 · 에메랄드/백광 */
    var penA = sweepRad;
    var penX = sx + Math.sin(penA) * penR * M, penZ = sz - Math.cos(penA) * penR * M;
    var penY = sy + 0.050;
    if (t <= P.tSweepEnd + 0.14) {
      var sp = (t <= P.tSweepEnd) ? (1.0 + 0.14 * Math.sin(t * 46.0)) : (1.0 - ss(P.tSweepEnd, P.tSweepEnd + 0.14, t));
      if (sp > 0.01) {
        var colPen = mix3(COL.emerald, COL.white, 0.45 + 0.20 * Math.sin(t * 31.0));
        gBill(UV.glowStar, penX, penY, penZ, 0.62 + 0.10 * Math.sin(t * 33.0), colPen, 0.95 * sp, t * 2.2);
        gBill(UV.glowDisc, penX, penY, penZ, 1.18, COL.emerald, 0.50 * sp, 0);
        gBill(UV.glowOrb, penX, penY, penZ, 0.25, COL.white, 0.95 * sp, 0);
        gGround(UV.glowRing, penX, sy + 0.020, penZ, 0.62 + 0.06 * Math.sin(t * 24.0), t * 3.0, COL.emerald, 0.60 * sp);
      }
    }
    /* ① 띡! 룬 점등 플래시 — 펜이 룬을 스친 직후 0.34s 동안 별 스파크 + 작은 바닥 링 */
    for (var i2 = 0; i2 < fx.count; i2++) {
      var a2 = ((i2 + 0.5) / fx.count) * TAU;
      var tHit2 = (a2 / TAU) * P.tSweepEnd;
      var ag = t - tHit2;
      if (ag < 0 || ag > 0.26) continue;
      var rx2 = sx + Math.sin(a2) * penR * M, rz2 = sz - Math.cos(a2) * penR * M;
      var fl = Math.exp(-ag / 0.085);
      var baseC = mix3(COL.emerald, COL.amethyst, clamp01(fr(i2, 7) * 0.78 + 0.10));
      var wg = ag / 0.26;
      gBill(UV.glowStar, rx2, sy + 0.07, rz2, 0.44 + 0.20 * (1 - wg), mix3(baseC, COL.white, 0.55), fl * 0.95, ag * 5.0);
      gGround(UV.glowRing, rx2, sy + 0.020, rz2, 0.20 + 0.46 * easeOutCubic(wg), 0, mix3(baseC, COL.white, 0.30), Math.pow(1 - wg, 1.6) * 0.62);
    }
    /* ① 잔광 불씨 16 — 펜이 지나간 자리에서 잠깐 떠오르며 사그라듦 */
    for (var e = 0; e < 16; e++) {
      var aE = (e + 0.5) / 16 * TAU;
      var tE = (aE / TAU) * P.tSweepEnd;
      var age = t - tE;
      if (age < 0 || age > 0.60) continue;
      var rE = penR + (fr(e, 21) - 0.5) * 0.35;
      var ex = sx + Math.sin(aE) * rE * M, ez = sz - Math.cos(aE) * rE * M;
      var pf = age / 0.60;
      var ey = sy + (0.06 + (0.35 + 0.45 * fr(e, 22)) * easeOutCubic(pf) + 0.03 * Math.sin(age * 9 + e)) * M;
      var es = (0.10 + 0.15 * fr(e, 23)) * (0.7 + 0.6 * pf);
      var ea = ss(0.0, 0.05, age) * Math.pow(1 - pf, 1.5) * 0.9;
      var ec = mix3(COL.emerald, COL.white, 0.35 + 0.45 * fr(e, 24));
      gBill((e % 2) ? UV.glowOrb : UV.glowStar, ex, ey, ez, es, ec, ea, age * (2 + 4 * fr(e, 25)));
    }
    /* ① 각인 시작 펄스 (12시 · 0~0.55s) */
    if (t <= 0.55) {
      var wr = clamp01(t / 0.55);
      gGround(UV.glowRing, sx, sy + 0.020, sz - penR * M, 0.5 + 1.4 * easeOutCubic(wr), 0, COL.emerald, Math.pow(1 - wr, 1.6) * 0.85);
    }
    /* #92226 ② 각인 완료 호흡 펄스 — 안(중심)에서 밖(외곽)으로 부드럽게 퍼지는 빛 물결 2겹 + 은은한 숨쉬는 바닥 글로우 */
    if (t >= P.tSweepEnd && t <= P.tSigilFadeEnd + 0.10) {
      var bA = (0.085 + 0.045 * Math.sin((t - P.tSweepEnd) * 4.2)) * fade;
      if (bA > 0.004) gGround(UV.glowDisc, sx, sy + 0.018, sz, rad * 2 * 1.02, 0, mix3(COL.emerald, COL.amethyst, 0.35), bA);
      for (var q = 0; q < 2; q++) {
        var wq = (t - P.tSweepEnd - q * 0.15) / 0.62;
        if (wq > 0 && wq < 1) {
          var rq = rad * 2 * (0.12 + 0.94 * easeOutCubic(wq));
          gGround(UV.glowRing, sx, sy + 0.024, sz, rq, q * 1.2, mix3(COL.emerald, COL.amethyst, 0.35 + 0.35 * wq), Math.pow(1 - wq, 1.5) * (0.90 - q * 0.30));
        }
      }
      var wc = (t - P.tSweepEnd) / 0.50;
      if (wc < 1) gGround(UV.glowDisc, sx, sy + 0.022, sz, rad * 2 * 0.98, 0, mix3(COL.emerald, COL.white, 0.5), Math.pow(1 - wc, 2.2) * 0.30);
    }
    /* ④ 흡수 — 카리나 가슴 코어 글로우 + 수축 링 + 발밑 잔광 */
    if (t >= P.tAbsorbStart) {
      var wA = clamp01((t - P.tAbsorbStart) / (P.tEnd - P.tAbsorbStart));
      var gA = ss(0.0, 0.62, wA) * (1 - ss(0.82, 1.0, wA));
      var acc = ss(0.40, 0.92, wA);
      var colA = mix3(COL.emerald, COL.amethyst, ss(0.1, 0.6, wA) * 0.8);
      colA = mix3(colA, COL.white, acc * 0.75);
      gBill(UV.glowDisc, txc, tyc, tzc, 0.55 + 1.75 * acc, colA, gA * 0.95, 0);
      var vr = clamp01((t - (P.tAbsorbStart + 0.30)) / 0.60);
      if (vr > 0 && vr < 1) gBill(UV.glowRing, txc, tyc, tzc, 1.95 - 1.72 * easeOutCubic(vr), mix3(COL.violetGlow, COL.emerald, vr), Math.sin(vr * Math.PI) * 0.85, 0);
      var vf = clamp01((t - (P.tEnd - 0.45)) / 0.45);
      if (vf > 0 && vf < 1) gGround(UV.glowRing, txc, sy + 0.03, tzc, 0.5 + 1.4 * easeOutCubic(vf), vf * 2.0, COL.amethyst, Math.pow(1 - vf, 1.7) * 0.6);
    }

    layerFlush(S); layerFlush(G);
    stageOf(fx, t);
    if (t >= P.tEnd && !fx.done) completeEffect(fx, t);
  }

  function stageOf(fx, t) {
    var st = fx.P.stages, key = null;
    for (var i = st.length - 1; i >= 0; i--) { if (t >= st[i].t0) { key = st[i].key; break; } }
    if (key && key !== fx.stage) {
      fx.stage = key;
      fx.stageLog.push({ stage: key, at: +t.toFixed(4) });
      if (fx.onStage) { try { fx.onStage(key, t); } catch (e) {} }
    }
  }

  function completeEffect(fx, t) {
    fx.done = true;
    var res = {
      mode: 'karina_circle_sweep', id: fx.id, at: Date.now(), elapsed: +t.toFixed(4), count: fx.count,
      absorbed: fx.count, sweepDeg: 360, drawCalls: 5, stageLog: fx.stageLog.slice(),
      runeSizeM: fx.P.runeSizeM.slice(), ringRadiusM: +(fx.sigilRadiusM * fx.P.penRadiusPx / FADE_PX).toFixed(4),
      smokeEmitted: fx.smokeEmitted, smokePeak: fx.P.smokePeak.slice(),
      shadowOpacity: fx.shadowOpacity, emitOpacity: fx.emitOpacity,
      sigilRadiusM: fx.sigilRadiusM,
      target: { x: fx.x, z: fx.z, y: fx.targetY }
    };
    fx.completed = res;
    if (fx.onComplete) { try { fx.onComplete(res); } catch (e1) {} }
    /* 잔여 객체 0 — 그룹 제거 + 지오메트리/재질 dispose (공유 마법진 텍스처는 유지) */
    try { if (fx.group.parent) fx.group.parent.remove(fx.group); } catch (e2) {}
    try { fx.sigilGeo.dispose(); fx.sigilMat.dispose(); fx.sigilEmitMat.dispose(); } catch (e3) {}
    layerDispose(fx.runes); layerDispose(fx.glows); layerDispose(fx.smoke); fx.smokePuffs = [];
  }

  function stopEffect(fx) {
    if (!fx || fx.done) return;
    fx.done = true; fx.dead = true;
    try { if (fx.group.parent) fx.group.parent.remove(fx.group); } catch (e2) {}
    try { fx.sigilGeo.dispose(); fx.sigilMat.dispose(); fx.sigilEmitMat.dispose(); } catch (e3) {}
    layerDispose(fx.runes); layerDispose(fx.glows); layerDispose(fx.smoke); fx.smokePuffs = [];
  }

  /* ── 프레임 업데이트 ─────────────────────────────────────────────────── */
  function updateEffect(fx, dt) {
    fx.t += dt;
    updateKarinaSweep(fx, fx.t);
  }
  function tick(dt, nowMs) {
    if (state.hold) return state.active.length;   /* v5.6.54 검증용 프레임 홀드 (기본 false · 실게임 영향 0) */
    var d = (typeof dt === 'number' && isFinite(dt)) ? Math.max(0, Math.min(0.1, dt)) : 0;
    var list = state.active.slice();
    for (var i = 0; i < list.length; i++) {
      var fx = list[i];
      if (!fx || fx.dead || fx.done) continue;
      updateEffect(fx, d);
      if (fx.done) fx.dead = true;
    }
    if (state.active.length) state.active = state.active.filter(function (f) { return !f.dead; });
    return state.active.length;
  }

  /* ── 공개 API ────────────────────────────────────────────────────────── */
  var api = {
    VERSION: VERSION,
    PRESET: PRESET,
    DEFAULTS: { wuPerM: WU_PER_M, camAz: 0, sigilRadiusM: 1.9, targetY: 1.05, shadowOpacity: 0.38, emitOpacity: 0.17 },
    attach: function (o) {
      o = o || {};
      if (o.scene) state.scene = o.scene;
      if (typeof o.wuPerM === 'number' && o.wuPerM > 0) state.wuPerM = o.wuPerM;
      if (typeof o.camAz === 'number') state.camAz = o.camAz;
      if (o.sigilTexture) { state.sigilTex = o.sigilTexture; state.sigilError = null; }
      if (o.sigilUrl) loadSigilUrl(o.sigilUrl);
      return api;
    },
    detach: function () { api.abortAll(); state.scene = null; return api; },
    setCameraAzimuth: function (rad) { state.camAz = rad || 0; },
    setSigilTexture: setSigilTexture,
    loadSigilTexture: loadSigilUrl,
    sigilReady: function () { return !!state.sigilTex; },
    sigilTexture: function () { return state.sigilTex; },
    sigilStatus: function () { return { ready: !!state.sigilTex, loading: state.sigilLoading, error: state.sigilError, url: state.sigilUrl }; },
    play: function (opts) { return startEffect(opts); },
    debugHold: function (on) { state.hold = !!on; return state.hold; },   /* v5.6.54 검증용 — tick 정지(프레임 캡처) */
    tick: tick,
    activeCount: function () { return state.active.length; },
    activeIds: function () { return state.active.map(function (f) { return f.id; }); },
    abortAll: function () {
      var list = state.active.slice();
      for (var i = 0; i < list.length; i++) stopEffect(list[i]);
      state.active = [];
    },
    textures: function () { ensureTex(); return state.tex; },
    textureInfo: function () { ensureTex(); return state.texInfo; },
    /* 결정적 평가(검증·HUD용) — t초에서의 각인 각도(도) */
    probeSweepDeg: function (t) {
      var P = PRESET.karina_circle_sweep;
      return 360 * clamp01(t / P.tSweepEnd);
    },
    /* v5.6.54 검증용 — 활성 이펙트의 인스턴스 실측 (룬 높이 m · 링 반경 m · 연기 α) */
    debugActive: function () {
      var out = [];
      for (var i = 0; i < state.active.length; i++) {
        var fx = state.active[i]; if (!fx || fx.dead || fx.done) continue;
        var rec = { id: fx.id, t: +fx.t.toFixed(4), count: fx.count, stage: fx.stage, sigilRadiusM: fx.sigilRadiusM, wuPerM: fx.wpm,
          planRuneSizeM: fx.P.runeSizeM.slice(), smoke: fx.smokePuffs.length, smokeEmitted: fx.smokeEmitted, drawCalls: 5 };
        try {
          var arr = fx.runes.mesh.instanceMatrix.array, n = fx.runes.mesh.count, M = fx.wpm, hs = [], rr = [], sa = [], ys = [];
          for (var k = 0; k < n; k++) {
            var o = k * 16;
            var sY = Math.sqrt(arr[o + 4] * arr[o + 4] + arr[o + 5] * arr[o + 5] + arr[o + 6] * arr[o + 6]);
            var px = arr[o + 12], py = arr[o + 13], pz = arr[o + 14];
            hs.push(+(sY / M).toFixed(4));
            rr.push(+(Math.hypot(px - fx.sigilX, pz - fx.sigilZ) / M).toFixed(4));
            ys.push(+(py / M).toFixed(4));
            sa.push(+fx.runes.alpha[k].toFixed(3));
          }
          rec.runeCount = n; rec.runeHeightsM = hs; rec.runeRadiiM = rr; rec.runeYalmsM = ys; rec.runeAlpha = sa;
          rec.runeHeightMinM = hs.length ? Math.min.apply(null, hs) : null;
          rec.runeHeightMaxM = hs.length ? Math.max.apply(null, hs) : null;
        } catch (e0) {}
        try {
          var sm = fx.smoke, am = 0; for (var q = 0; q < sm.mesh.count; q++) { if (sm.alpha[q] > am) am = sm.alpha[q]; }
          rec.smokeInstances = sm.mesh.count; rec.smokeAlphaMax = +am.toFixed(3);
        } catch (e1) {}
        rec.sigil = { visible: fx.sigil.visible, emitVisible: fx.sigilEmit.visible, uAlpha: +fx.u.uAlpha.value.toFixed(3), uSweep: +fx.u.uSweep.value.toFixed(4), uHot: +fx.u.uHot.value.toFixed(3), uBright: +fx.u.uBright.value.toFixed(3),
          y: +fx.sigil.position.y.toFixed(4), scaleX: +fx.sigil.scale.x.toFixed(4), hasParent: !!fx.sigil.parent, groupVisible: !!fx.group.visible, groupParent: !!fx.group.parent,
          mapKey: (fx.u.uMap && fx.u.uMap.value) ? (fx.u.uMap.value.image ? (fx.u.uMap.value.image.width + 'x' + fx.u.uMap.value.image.height) : 'noimg') : 'null',
          texSame: !!(fx.u.uMap && fx.u.uMap.value === state.sigilTex), emitMapKey: (fx.uEm.uMap && fx.uEm.uMap.value) ? (fx.uEm.uMap.value.image ? (fx.uEm.uMap.value.image.width + 'x' + fx.uEm.uMap.value.image.height) : 'noimg') : 'null' };

        out.push(rec);
      }
      return out;
    },
    probeLayout: function () {
      var P = PRESET.karina_circle_sweep, ringR = P.radiusM * P.penRadiusPx / FADE_PX;
      return { count: P.count, runeSizeM: P.runeSizeM.slice(), ringRadiusM: +ringR.toFixed(4), spacingM: +(TAU * ringR / P.count).toFixed(4),
        smokePeak: P.smokePeak.slice(), smokeLife: P.smokeLife, smokePerRune: P.smokePerRune, drawCalls: 5 };
    },
    /* 결정적 평가(검증용) — t초에 상승을 시작한 룬 수 (해석식) */
    probeRisenCount: function (t, count) {
      var P = PRESET.karina_circle_sweep;
      var n = count || P.count, c = 0;
      for (var i = 0; i < n; i++) {
        var a0 = ((i + 0.5) / n) * TAU;
        var ts = Math.max(P.tRiseStart, (a0 / TAU) * P.tSweepEnd + P.runeRiseDelay);
        if (t >= ts) c++;
      }
      return c;
    }
  };
  root.JIU_KARINA_CIRCLE_SWEEP_VFX = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
