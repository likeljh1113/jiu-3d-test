#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 — karina_circle_sweep_vfx.js 드롭인 (36룬 × 0.26~0.30m · 영혼 연기 1드로우콜) 생성.

원본: work/aden-idle-rpg/vfx_20270102_karina_circle_sweep/karina_circle_sweep_vfx.js (v1.0.0 · 24룬 0.52~0.60m)
반영:
  · #92300 사용자 최종 조정 — 「반 크기로 줄이고 대신 양을 1.5배로」
      룬 24 → 36개 (×1.5) · 룬 크기 0.52~0.60m → 0.26~0.30m (×0.50)
  · #92286 — 룬 크기 축소 (1차: 0.22~0.28 안 → 92300 으로 0.26~0.30 확정)
  · #92313 — 「룬들이 연기가 났으면 좋겠어」: 룬 뒤 옅은 에메랄드·자수정 영혼 연기
      InstancedMesh 1드로우콜 (NormalBlending · opacity 0.16~0.28 · 위로 살짝 퍼지며 페이드아웃)
출력: shots_v5_6_54/_work/karina_circle_sweep_vfx_v5654.js  (index.html 인라인용)
"""
import os

SRC = '/workspace/work/aden-idle-rpg/vfx_20270102_karina_circle_sweep/karina_circle_sweep_vfx.js'
OUT = '/workspace/work/jiu-3d-ghp-v5636/shots_v5_6_54/_work/karina_circle_sweep_vfx_v5654.js'

s = open(SRC, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (s.count(old), old[:90])
    s = s.replace(old, new)


# ── 1) 헤더 주석: v5.6.54 개정 ──────────────────────────────────────────────
rep("""   《JIU ONLINE》 3D · 0 크레딧 (images 0 · Tripo 0) 드롭인 VFX 모듈 — karina_circle_sweep_vfx.js  v1.0.0""",
    """   《JIU ONLINE》 3D · 0 크레딧 (images 0 · Tripo 0) 드롭인 VFX 모듈 — karina_circle_sweep_vfx.js  v1.0.1 (v5.6.54)
   ── v5.6.54 개정 (#92300 · #92313) ─────────────────────────────────────────────
   · #92300 「반 크기로 줄이고 대신 양을 1.5배로」: 룬 24 → 36개(×1.5) · 룬 크기 0.52~0.60m → 0.26~0.30m(×0.50)
   · #92313 「룬들이 연기가 났으면 좋겠어」: 룬 36개 뒤로 옅은 에메랄드·자수정 영혼 연기(soft radial puff/wisp)
     — InstancedMesh 1드로우콜(NormalBlending) · opacity 0.16~0.28 · 위로 살짝 퍼지며 페이드아웃
   · 드로우콜: 마법진 base 1 + emit 1 + 룬 1 + 성광 1 + 영혼 연기 1 = 5콜""")

# ── 2) PRESET: 36룬 · 0.26~0.30m · 연기 ──────────────────────────────────────
rep("""      count: 24, countMin: 18, countMax: 32,  /* #92240: 큰 발광 고대 기하학 룬 24개 (마법진 링 위 원형 배치) */""",
    """      count: 36, countMin: 18, countMax: 54,  /* v5.6.54 #92300: 24 × 1.5 = 36개 (마법진 링 위 촘촘한 원형 배치 · 원주 간격 0.281m) */""")
rep("""      runeSizeM: [0.52, 0.60],             /* 큰 룬 높이 0.52~0.60m (폭 0.72×) — 24개 원주 간격 0.422m */""",
    """      runeSizeM: [0.26, 0.30],             /* v5.6.54 #92300: 0.52~0.60m × 0.50 = 0.26~0.30m (폭 0.72×) — 36개 원주 간격 0.281m · 아담하고 영롱한 고대 글리프 */""")
rep("""      runeRiseDelay: 0.05,                 /* 띡! 점등 후 그 원주 자리에서 바로 상승 시작 */""",
    """      runeRiseDelay: 0.05,                 /* 띡! 점등 후 그 원주 자리에서 바로 상승 시작 */
      smokePeak: [0.16, 0.28],             /* v5.6.54 #92313: 룬 뒤 영혼 연기 최대 불투명도 (opacity 0.16~0.28) */
      smokeLife: 1.15,                     /* 영혼 연기 수명(s) — 위로 살짝 퍼지며 페이드아웃 */
      smokePerRune: 5,                     /* 룬마다 연기 5모금 (상승 초·중·휘날림 시작·흡수 초·중반) */""")

# ── 3) 연기 아틀라스 텍스처 ───────────────────────────────────────────────────
rep("""  /* uv 렉트: 아틀라스 타일 (col,row) — CanvasTexture flipY=true 기준 */""",
    """  /* 3) 영혼 연기 아틀라스 512² (2×2 · 각 256²) — 흰색 소프트 연기(인스턴스 틴트로 에메랄드·자수정)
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

  /* uv 렉트: 아틀라스 타일 (col,row) — CanvasTexture flipY=true 기준 */""")

rep("""    glowStar: uvRect(0, 1, 2, 2, 0.004), glowOrb: uvRect(1, 1, 2, 2, 0.004)
  };""",
    """    glowStar: uvRect(0, 1, 2, 2, 0.004), glowOrb: uvRect(1, 1, 2, 2, 0.004),
    smoke: [uvRect(0, 0, 2, 2, 0.02), uvRect(1, 0, 2, 2, 0.02), uvRect(0, 1, 2, 2, 0.02), uvRect(1, 1, 2, 2, 0.02)]
  };""")

rep("""      rune: makeTex(512, 512, drawRunes),
      glow: makeTex(512, 512, drawGlow),
      blank: makeTex(2, 2, function (g) { g.clearRect(0, 0, 2, 2); })
    };
    state.texInfo = { rune: [512, 512, '2x2'], glow: [512, 512, '2x2: ring/disc/star/orb'], sigil: [1024, 1024, 'external: karina_soul_circle_rgba.webp'] };""",
    """      rune: makeTex(512, 512, drawRunes),
      glow: makeTex(512, 512, drawGlow),
      smoke: makeTex(512, 512, drawSmoke),
      blank: makeTex(2, 2, function (g) { g.clearRect(0, 0, 2, 2); })
    };
    state.texInfo = { rune: [512, 512, '2x2'], glow: [512, 512, '2x2: ring/disc/star/orb'], smoke: [512, 512, '2x2: wisp puff'], sigil: [1024, 1024, 'external: karina_soul_circle_rgba.webp'] };""")

# ── 4) startEffect: 연기 레이어 + 상태 ───────────────────────────────────────
rep("""    var glows = makeLayer(tex.glow, TRE.AdditiveBlending, 64);
    grp.add(sig.mesh); grp.add(sig.emit); grp.add(runes.mesh); grp.add(glows.mesh);
    state.scene.add(grp);""",
    """    var glows = makeLayer(tex.glow, TRE.AdditiveBlending, 64);
    /* v5.6.54 #92313: 룬 뒤 영혼 연기 — InstancedMesh 1드로우콜(NormalBlending · 룬/성광 뒤 renderOrder 5) */
    var smoke = makeLayer(tex.smoke, TRE.NormalBlending, Math.max(8, Math.min(320, count * P.smokePerRune + 8)));
    smoke.mesh.renderOrder = 5;
    grp.add(sig.mesh); grp.add(sig.emit); grp.add(runes.mesh); grp.add(glows.mesh); grp.add(smoke.mesh);
    state.scene.add(grp);""")

rep("""      runes: runes, glows: glows,
      x: (opts.x || 0), z: (opts.z || 0), y: (opts.y || 0),""",
    """      runes: runes, glows: glows, smoke: smoke,
      smokePuffs: [], smokeEmit: (function () { var a = []; for (var si = 0; si < count; si++) a.push(0); return a; })(), smokeEmitted: 0,
      x: (opts.x || 0), z: (opts.z || 0), y: (opts.y || 0),""")

# ── 5) 룬 루프: 연기 배출 (최종 layerPush 직전) ───────────────────────────────
rep("""      layerPush(S, px, py, pz, rx, ry, rz, sc * WID, sc, sc, UV.rune[runeTile], tint, alpha);
    }

    /* ── 성광 레이어 ── */""",
    """      layerPush(S, px, py, pz, rx, ry, rz, sc * WID, sc, sc, UV.rune[runeTile], tint, alpha);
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

    /* ── 성광 레이어 ── */""")

# ── 6) emitRuneSmoke 함수 (updateKarinaSweep 앞에 추가) ──────────────────────
rep("""  /* ── 프레임 업데이트 — 「영혼 수확」 각인 스윕 + 순차 룬 상승 + 흡수 ──────── */""",
    """  /* v5.6.54 #92313: 룬마다 5모금 — 상승 초·중 / 휘날림 시작 / 흡수 초·중반. 결정적(fr) 발사 시각 */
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

  /* ── 프레임 업데이트 — 「영혼 수확」 각인 스윕 + 순차 룬 상승 + 흡수 ──────── */""")

# ── 7) 연기 정리 (complete/stop) ─────────────────────────────────────────────
rep("""    layerDispose(fx.runes); layerDispose(fx.glows);
  }

  function stopEffect(fx) {""",
    """    layerDispose(fx.runes); layerDispose(fx.glows); layerDispose(fx.smoke); fx.smokePuffs = [];
  }

  function stopEffect(fx) {""")
rep("""    try { fx.sigilGeo.dispose(); fx.sigilMat.dispose(); fx.sigilEmitMat.dispose(); } catch (e3) {}
    layerDispose(fx.runes); layerDispose(fx.glows);
  }

  /* ── 프레임 업데이트 ─────────────────────────────────────────────────── */""",
    """    try { fx.sigilGeo.dispose(); fx.sigilMat.dispose(); fx.sigilEmitMat.dispose(); } catch (e3) {}
    layerDispose(fx.runes); layerDispose(fx.glows); layerDispose(fx.smoke); fx.smokePuffs = [];
  }

  /* ── 프레임 업데이트 ─────────────────────────────────────────────────── */""")

# ── 8) completeEffect payload ────────────────────────────────────────────────
rep("""      mode: 'karina_circle_sweep', id: fx.id, at: Date.now(), elapsed: +t.toFixed(4), count: fx.count,
      absorbed: fx.count, sweepDeg: 360, drawCalls: 4, stageLog: fx.stageLog.slice(),""",
    """      mode: 'karina_circle_sweep', id: fx.id, at: Date.now(), elapsed: +t.toFixed(4), count: fx.count,
      absorbed: fx.count, sweepDeg: 360, drawCalls: 5, stageLog: fx.stageLog.slice(),
      runeSizeM: fx.P.runeSizeM.slice(), ringRadiusM: +(fx.sigilRadiusM * fx.P.penRadiusPx / FADE_PX).toFixed(4),
      smokeEmitted: fx.smokeEmitted, smokePeak: fx.P.smokePeak.slice(),""")

# ── 9) API: debugActive / probeLayout ────────────────────────────────────────
rep("""    /* 결정적 평가(검증용) — t초에 상승을 시작한 룬 수 (해석식) */""",
    """    /* v5.6.54 검증용 — 활성 이펙트의 인스턴스 실측 (룬 높이 m · 링 반경 m · 연기 α) */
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
        out.push(rec);
      }
      return out;
    },
    probeLayout: function () {
      var P = PRESET.karina_circle_sweep, ringR = P.radiusM * P.penRadiusPx / FADE_PX;
      return { count: P.count, runeSizeM: P.runeSizeM.slice(), ringRadiusM: +ringR.toFixed(4), spacingM: +(TAU * ringR / P.count).toFixed(4),
        smokePeak: P.smokePeak.slice(), smokeLife: P.smokeLife, smokePerRune: P.smokePerRune, drawCalls: 5 };
    },
    /* 결정적 평가(검증용) — t초에 상승을 시작한 룬 수 (해석식) */""")

# ── 10) 버전 문자열 ──────────────────────────────────────────────────────────
rep("""  var VERSION = 'v1.0.0';""", """  var VERSION = 'v1.0.1-v5654';""")

# ── 11) 주석 내 24개 표현 정리 (선택) ────────────────────────────────────────
rep("""    /* ── ②③④ 룬 24개 — 마법진 링(반경 penR) 위 원형 배치 ────────────────""",
    """    /* ── ②③④ 룬 36개(v5.6.54 #92300 · 0.26~0.30m) — 마법진 링(반경 penR) 위 원형 배치 ──""")
rep("""      var WID = 0.72;                                           /* 룬 가로/세로 비 — 24개 원주 간격(0.422m) 안에 또렷하게 */""",
    """      var WID = 0.72;                                           /* 룬 가로/세로 비 — 36개 원주 간격(0.281m) 안에 또렷하게 (폭 0.187~0.216m) */""")

open(OUT, 'w', encoding='utf-8').write(s)
print('WROTE', OUT, len(s), 'bytes')
