#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 patch: 전 직업 3타 콤보 pose (melee/saint/lancer/archer/mage/seiren) + lunge 축소 + 손목 기록"""
import re
P = 'index.html'
s = open(P, encoding='utf-8').read()

# ---------------- 1. poseKarina signature & _lp ----------------
old = "function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo) {\n  const runK = clamp(run == null ? 0 : run, 0, 1);\n  const cb = combo | 0;   // 3단 콤보 단계 (0=1타 · 1=2타 · 2=3타 강타)"
assert old in s
new = "function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp) {\n  const runK = clamp(run == null ? 0 : run, 0, 1);\n  const cb = combo | 0;   // 3단 콤보 단계 (0=1타 · 1=2타 · 2=3타 강타)\n  const ap = (pp == null) ? -1 : pp;   // v5.6.4: 공격 진행 0..1 (궁수 2연사·정조준 / 마법사 룬 폭발 타이밍)"
s = s.replace(old, new, 1)

old = "  if (rig) { const _lp = rig._lp || (rig._lp = {}); _lp.spY = +spY.toFixed(3); _lp.spX = +spX.toFixed(3); _lp.sp1Y = +sp1Y.toFixed(3); _lp.hipsRy = +hipsRy.toFixed(3); _lp.hipsY = +hipsY.toFixed(3); _lp.lAx = +lAx.toFixed(3); _lp.rAx = +rAx.toFixed(3); _lp.lFx = +lFx.toFixed(3); _lp.rFx = +rFx.toFixed(3); _lp.lLx = +lLx.toFixed(3); _lp.rLx = +rLx.toFixed(3); _lp.lUx = +lUx.toFixed(3); _lp.w = +w.toFixed(3); _lp.k = +k.toFixed(3); }"
assert old in s
new = "  if (rig) { const _lp = rig._lp || (rig._lp = {}); _lp.spY = +spY.toFixed(3); _lp.spX = +spX.toFixed(3); _lp.spZ = +spZ.toFixed(3); _lp.sp1Y = +sp1Y.toFixed(3); _lp.sp2Y = +sp2Y.toFixed(3); _lp.hipsRy = +hipsRy.toFixed(3); _lp.hipsY = +hipsY.toFixed(3); _lp.lAx = +lAx.toFixed(3); _lp.rAx = +rAx.toFixed(3); _lp.lAz = +lAz.toFixed(3); _lp.rAz = +rAz.toFixed(3); _lp.lFx = +lFx.toFixed(3); _lp.rFx = +rFx.toFixed(3); _lp.lLx = +lLx.toFixed(3); _lp.rLx = +rLx.toFixed(3); _lp.lUx = +lUx.toFixed(3); _lp.rShX = +rShX.toFixed(3); _lp.rShZ = +rShZ.toFixed(3); _lp.lShX = +lShX.toFixed(3); _lp.lShZ = +lShZ.toFixed(3); _lp.rHx = +rHx.toFixed(3); _lp.rHz = +rHz.toFixed(3); _lp.lHx = +lHx.toFixed(3); _lp.lHz = +lHz.toFixed(3); _lp.w = +w.toFixed(3); _lp.k = +k.toFixed(3); }"
s = s.replace(old, new, 1)

# ---------------- 2. style block extraction ----------------
m = [s.index("  if (style === 'melee') {"), s.index("  } else if (style === 'mage') {"), s.index("  } else if (style === 'archer') {"),
     s.index("  } else if (style === 'lancer') {"), s.index("  } else if (style === 'seiren') {"), s.index("  } else if (style === 'saint') {"),
     s.index("  } else if (style === 'beast') {")]
old_blocks = [s[m[i]:m[i + 1]] for i in range(6)]

# keep seiren cb2 block verbatim
os_seiren = old_blocks[4]
i_cb2 = os_seiren.index("      } else {\n        /* 3타 — 전신 회전 돌진 강타")
i_cb2_end = os_seiren.index("      }\n    }\n    spX = clamp(spX,", i_cb2)
seiren_cb2 = os_seiren[i_cb2:i_cb2_end]

MELEE = """  if (style === 'melee') {
    /* ── 기사·대검(근접) — v5.6.4 전 직업 3타: 1타 우→좌 횡베기 · 2타 좌→우 올려베기 · 3타 정면 대각선 강타 ── */
    if (w > 0 || k > 0) {
      const pw = cb === 2 ? 1.28 : 1.0;
      if (cb === 0) {
        /* 1타 우→좌 횡베기 — 오른팔을 오른쪽 높이로 크게 감았다가 몸을 돌려 왼쪽으로 쓸어냄 */
        spY += (-0.34 * w + 0.62 * k); sp1Y += (-0.13 * w + 0.22 * k); sp2Y += (-0.08 * w + 0.13 * k);
        spX += -0.10 * w + 0.24 * k; spZ += 0.14 * w - 0.22 * k;
        hipsRy += (-0.22 * w + 0.40 * k); hipsRx += -0.03 * w + 0.08 * k; hipsY += -0.016 * w - 0.042 * k; hipsZ += 0.008 * w + 0.056 * k;
        hdY += -0.20 * w + 0.34 * k; hdX += -0.03 * w + 0.06 * k;
        rShX += 0.12 * w - 0.16 * k; rShZ += -0.10 * w + 0.10 * k; lShZ += 0.08 * w - 0.04 * k;
        rAx += 0.46 * w - 1.30 * k * pw; rAz += -0.86 * w + 0.94 * k * pw; rFx += -0.52 * w + 0.58 * k; rHx += -0.34 * w + 0.40 * k; rHz += 0.26 * k;
        lAx += -0.22 * w + 0.34 * k; lAz += 0.26 * w - 0.24 * k; lFx += -0.20 * w + 0.22 * k; lHx += -0.10 * w + 0.18 * k;
        lUx += -0.20 * w - 0.52 * k; rUx += 0.14 * w + 0.30 * k; lLx += 0.22 * w + 0.58 * k; rLx += 0.10 * w + 0.08 * k; lFoot += 0.14 * k; rFoot -= 0.20 * k;
      } else if (cb === 1) {
        /* 2타 좌→우 올려베기 — 무릎을 낮추며 왼쪽 아래로 감았다가 반대로 몸을 풀며 오른쪽 위로 역베기 */
        spY += (0.38 * w - 0.62 * k); sp1Y += (0.14 * w - 0.22 * k); sp2Y += (0.09 * w - 0.13 * k);
        spX += 0.22 * w - 0.04 * k; spZ += -0.14 * w + 0.22 * k;
        hipsRy += (0.24 * w - 0.40 * k); hipsRx += 0.05 * w - 0.02 * k; hipsY += -0.050 * w + 0.012 * k; hipsZ += 0.006 * w + 0.050 * k;
        hdY += 0.20 * w - 0.34 * k; hdX += 0.05 * w - 0.12 * k;
        rShX += 0.10 * w - 0.14 * k; rShZ += 0.08 * w + 0.08 * k; lShZ += -0.06 * w - 0.06 * k;
        rAx += 0.52 * w - 1.72 * k; rAz += 0.46 * w - 0.96 * k * pw; rFx += -0.68 * w + 0.42 * k; rHx += 0.30 * w - 0.36 * k; rHz += -0.24 * k;
        lAx += 0.40 * w - 1.36 * k; lAz += 0.22 * w + 0.20 * k; lFx += -0.52 * w + 0.36 * k; lHx += 0.20 * w - 0.24 * k;
        lUx += -0.18 * w - 0.36 * k; rUx += 0.10 * w + 0.28 * k; lLx += 0.24 * w + 0.38 * k; rLx += 0.10 * w + 0.10 * k; lFoot += 0.10 * k; rFoot -= 0.16 * k;
      } else {
        /* 3타 정면 대각선 강타 — 오른 어깨 위로 검을 높이 치켜들었다가 대각선 아래로 전신 내려찍기 */
        spY += (-0.32 * w + 0.66 * k); sp1Y += (-0.12 * w + 0.26 * k); sp2Y += (-0.08 * w + 0.16 * k);
        spX += -0.26 * w + 0.48 * k; spZ += 0.16 * w - 0.20 * k;
        hipsRy += (-0.20 * w + 0.42 * k); hipsRx += -0.05 * w + 0.12 * k; hipsY += -0.036 * w - 0.072 * k; hipsZ += 0.010 * w + 0.070 * k;
        hdY += -0.18 * w + 0.34 * k; hdX += -0.04 * w + 0.12 * k;
        rShX += 0.16 * w - 0.18 * k; rShZ += -0.08 * w + 0.12 * k; lShZ += 0.10 * w - 0.06 * k;
        rAx += 0.92 * w - 1.92 * k * pw; rAz += -0.58 * w + 0.44 * k; rFx += -0.56 * w + 0.66 * k; rHx += -0.40 * w + 0.46 * k; rHz += 0.30 * k;
        lAx += 0.58 * w - 1.62 * k * pw; lAz += 0.36 * w - 0.22 * k; lFx += -0.44 * w + 0.56 * k; lHx += -0.16 * w + 0.36 * k; lHz += -0.24 * k;
        lUx += -0.22 * w - 0.60 * k; rUx += 0.12 * w + 0.32 * k; lLx += 0.26 * w + 0.64 * k; rLx += 0.12 * w + 0.08 * k; lFoot += 0.16 * k; rFoot -= 0.22 * k;
      }
    }
    // 본 회전 각도 상한 클램핑 (#42868 — 망토/허벅지 관통 0%)
    spY = clamp(spY, -0.62, 0.66); sp1Y = clamp(sp1Y, -0.26, 0.30); sp2Y = clamp(sp2Y, -0.15, 0.18);
    spX = clamp(spX, -0.30, 0.56); spZ = clamp(spZ, -0.32, 0.32);
    rAx = clamp(rAx, -2.05, 0.98); rAz = clamp(rAz, -1.02, 0.82);
    rShZ = clamp(rShZ, -0.24, 0.24); lShZ = clamp(lShZ, -0.20, 0.20);
    lAx = clamp(lAx, -1.88, 0.95); lAz = clamp(lAz, -0.55, 0.95);
    rHx = clamp(rHx, -0.50, 0.55); lHx = clamp(lHx, -0.50, 0.50);
    lUx = clamp(lUx, -0.86, 0.60); rUx = clamp(rUx, -0.50, 0.52); lLx = clamp(lLx, 0, 1.06); rLx = clamp(rLx, 0, 0.85);
"""

MAGE = """  } else if (style === 'mage') {
    /* ── 법사 — v5.6.4 3타: 1타 오른손 휘두르기(탄환) · 2타 반대 돌리기(잔상 탄환) · 3타 지팡이 하늘 치켜들고 바닥 쾅!(룬 폭발 볼트) ── */
    const idleK = moving ? 0.62 : 1;
    lAx += (-0.50 - 0.05 * Math.sin(t * 1.1)) * idleK; rAx += (-0.50 - 0.05 * Math.sin(t * 1.1 + 0.5)) * idleK;
    lAz += -0.46 * idleK; rAz += 0.46 * idleK;
    lFx += -0.95 * idleK; rFx += -0.95 * idleK;
    lHx += -0.15 * idleK; rHx += -0.15 * idleK;
    if (w > 0 || k > 0) {
      if (cb === 0) {
        /* 1타 오른손 휘두르기 — 오른팔을 옆으로 감았다가 몸통을 돌려 앞으로 휘둘러 탄환 발사 */
        spY += (-0.24 * w + 0.48 * k); sp1Y += (-0.10 * w + 0.18 * k); spX += -0.14 * w + 0.26 * k;
        hipsRy += -0.14 * w + 0.28 * k; hipsY += -0.016 * w - 0.026 * k; hipsZ += -0.010 * w + 0.050 * k;
        hdY += -0.16 * w + 0.26 * k; hdX += 0.04 * w - 0.04 * k;
        rShX += 0.12 * w - 0.16 * k; rShZ += -0.08 * w + 0.06 * k;
        rAx += 0.52 * w - 1.44 * k; rAz += -0.62 * w + 0.54 * k; rFx += -0.62 * w + 0.52 * k; rHx += -0.32 * w + 0.40 * k; rHz += 0.24 * k;
        lAx += 0.14 * w - 0.22 * k; lAz += 0.16 * w + 0.10 * k; lFx += 0.22 * w + 0.14 * k;
        lUx += -0.12 * w - 0.36 * k; rUx += 0.10 * w + 0.22 * k; lLx += 0.14 * w + 0.40 * k; rLx += 0.10 * w + 0.08 * k; lFoot += 0.10 * k; rFoot -= 0.16 * k;
      } else if (cb === 1) {
        /* 2타 반대 돌리기 — 팔을 몸 앞 왼쪽으로 감아 반대 방향으로 역회전 휘둘러 잔상 탄환 발사 */
        spY += (0.26 * w - 0.50 * k); sp1Y += 0.10 * w - 0.18 * k; spX += -0.12 * w + 0.24 * k;
        hipsRy += 0.14 * w - 0.28 * k; hipsY += -0.016 * w - 0.024 * k; hipsZ += -0.008 * w + 0.048 * k;
        hdY += 0.16 * w - 0.26 * k; hdX += 0.04 * w - 0.04 * k;
        rShX += 0.10 * w - 0.14 * k; rShZ += 0.08 * w - 0.06 * k;
        rAx += 0.38 * w - 1.36 * k; rAz += 0.30 * w - 0.92 * k; rFx += -0.76 * w + 0.46 * k; rHx += 0.32 * w - 0.36 * k; rHz += -0.24 * k;
        lAx += -0.10 * w - 0.28 * k; lAz += -0.12 * w + 0.26 * k; lFx += -0.10 * w + 0.24 * k;
        lUx += -0.12 * w - 0.32 * k; rUx += 0.10 * w + 0.24 * k; lLx += 0.12 * w + 0.36 * k; rLx += 0.10 * w + 0.08 * k; lFoot += 0.10 * k; rFoot -= 0.16 * k;
      } else {
        /* 3타 룬 폭발 볼트 — 지팡이를 양손으로 하늘 높이 치켜들었다가 바닥을 쾅 내려찍어 룬을 폭발시킴 */
        spX += -0.34 * w + 0.46 * k; sp1X += -0.14 * w + 0.18 * k; sp2X += -0.08 * w + 0.10 * k;
        spY += -0.14 * w + 0.12 * k; hipsRy += -0.08 * w + 0.08 * k; hipsRx += -0.04 * w + 0.12 * k;
        hipsY += 0.020 * w - 0.074 * k; hipsZ += -0.014 * w + 0.060 * k;
        nkX += 0.06 * w - 0.04 * k; hdX += -0.24 * w + 0.34 * k;
        lShX += -0.14 * w - 0.12 * k; rShX += -0.14 * w - 0.12 * k;
        lAx += -1.52 * w + 2.02 * k; rAx += -1.52 * w + 2.02 * k;
        lAz += -0.05 * w - 0.10 * k; rAz += 0.05 * w + 0.10 * k;
        lFx += -0.30 * w + 0.86 * k; rFx += -0.30 * w + 0.86 * k;
        lHx += -0.36 * w + 0.50 * k; rHx += -0.36 * w + 0.50 * k; lHz += 0.16 * k; rHz += -0.16 * k;
        lUx += -0.16 * w - 0.50 * k; rUx += 0.10 * w + 0.30 * k; lLx += 0.20 * w + 0.52 * k; rLx += 0.12 * w + 0.14 * k; lFoot += 0.12 * k; rFoot -= 0.18 * k;
      }
    }
    spX = clamp(spX, -0.40, 0.52); spY = clamp(spY, -0.30, 0.30);
    rAx = clamp(rAx, -2.30, 0.60); lAx = clamp(lAx, -2.30, 0.60);
    rAz = clamp(rAz, -0.50, 0.82); lAz = clamp(lAz, -0.82, 0.50);
    rFx = clamp(rFx, -1.40, 0.50); lFx = clamp(lFx, -1.40, 0.50);
    rHx = clamp(rHx, -0.50, 0.55); lHx = clamp(lHx, -0.50, 0.55);
    lUx = clamp(lUx, -0.72, 0.50); rUx = clamp(rUx, -0.40, 0.45); lLx = clamp(lLx, 0, 0.88); rLx = clamp(rLx, 0, 0.62);
"""

ARCHER = """  } else if (style === 'archer') {
    /* ── 궁수 — v5.6.4 3타: 1타 빠른 1발 · 2타 2연사 · 3타 정조준 강샷 (ap = 공격 진행 0..1) ── */
    const st = moving ? 0.55 : 1;
    lAx += -0.30 * st; lAz += -0.10 * st; lFx += -0.55 * st;
    rAx += -0.30 * st; rAz += 0.34 * st; rFx += -0.80 * st;
    if (w > 0 || k > 0) {
      let draw = 0, rel = 0, aim = 0;
      if (cb === 1 && ap >= 0) {
        /* 2연사 — 짧은 당김·릴리스 2회 (0.00~0.34 / 0.36~0.70) */
        const pk = (a, b) => clamp((ap - a) / (b - a), 0, 1);
        const d1 = Math.min(pk(0.00, 0.20), 1 - pk(0.24, 0.34));
        const r1 = pk(0.24, 0.30) * (1 - pk(0.36, 0.48));
        const d2 = Math.min(pk(0.36, 0.58), 1 - pk(0.62, 0.70));
        const r2 = pk(0.62, 0.68) * (1 - pk(0.74, 0.92));
        draw = 0.78 * (d1 + d2); rel = 0.66 * (r1 + r2);
      } else {
        const pw = cb === 2 ? 1.22 : 0.86;
        draw = w * pw; rel = k * pw;
        if (cb === 2 && ap >= 0) { const pk2 = (a, b) => clamp((ap - a) / (b - a), 0, 1); aim = pk2(0.16, 0.28) * (1 - pk2(0.46, 0.60)); draw += 0.22 * aim; }
      }
      lAx += -1.02 * draw - 1.12 * rel; lAz += 0.10 * draw + 0.06 * rel; lFx += 0.28 * draw + 0.22 * rel; lHx += -0.10 * rel - 0.12 * aim;
      rAx += -0.46 * draw - 0.62 * rel; rAz += 0.28 * draw + 0.72 * rel; rFx += -1.25 * draw + 0.95 * rel; rHx += -0.30 * draw - 0.16 * aim; rHz += 0.18 * rel;
      rShX += -0.12 * draw - 0.16 * rel; rShZ += 0.10 * draw + 0.14 * rel; lShX += -0.08 * draw;
      spY += 0.30 * draw - 0.26 * rel - 0.10 * aim; sp1Y += 0.10 * draw - 0.08 * rel; sp2Y += 0.06 * draw - 0.05 * rel;
      spX += -0.08 * draw + 0.06 * rel - 0.06 * aim; hipsRy += 0.16 * draw - 0.14 * rel - 0.06 * aim; hdY += -0.24 * draw + 0.22 * rel + 0.10 * aim; hdX += 0.04 * draw - 0.03 * rel - 0.05 * aim;
      hipsY += -0.014 * draw - 0.022 * rel - 0.012 * aim; hipsZ += -0.016 * draw + 0.048 * rel;
      lUx += -0.32 * draw - 0.44 * rel - 0.10 * aim; lLx += 0.22 * draw + 0.36 * rel + 0.10 * aim; lFoot += 0.10 * rel;
      rUx += 0.22 * draw + 0.26 * rel + 0.08 * aim; rLx += 0.14 * draw + 0.04 * rel; rFoot -= 0.16 * rel;
    }
    spX = clamp(spX, -0.28, 0.28); spY = clamp(spY, -0.40, 0.44); spZ = clamp(spZ, -0.16, 0.16);
    lAx = clamp(lAx, -1.90, 0.30); rAx = clamp(rAx, -1.65, 0.30);
    lAz = clamp(lAz, -0.50, 0.40); rAz = clamp(rAz, -0.34, 1.30);
    rFx = clamp(rFx, -1.80, 0.60); lFx = clamp(lFx, -1.15, 0.45);
    rHx = clamp(rHx, -0.60, 0.30);
    lUx = clamp(lUx, -0.82, 0.50); rUx = clamp(rUx, -0.30, 0.58); lLx = clamp(lLx, 0, 0.88); rLx = clamp(rLx, 0, 0.64);
"""

LANCER = """  } else if (style === 'lancer') {
    /* ── 창병 — v5.6.4 3타: 1타 전방 찌르기 · 2타 역회전 횡휘두르기 · 3타 강한 전방 찌르기 ── */
    const st = moving ? 0.55 : 1;
    lAx += -0.32 * st; rAx += -0.32 * st; lAz += 0.28 * st; rAz += -0.28 * st; lFx += -0.72 * st; rFx += -0.72 * st;
    if (w > 0 || k > 0) {
      if (cb === 1) {
        /* 2타 역회전 횡휘두르기 — 창을 왼쪽 옆으로 크게 감았다가 몸을 반대로 돌려 오른쪽으로 넓게 쓸어냄 */
        spY += 0.42 * w - 0.66 * k; sp1Y += 0.16 * w - 0.24 * k; sp2Y += 0.10 * w - 0.14 * k;
        spX += 0.08 * w + 0.28 * k; spZ += -0.10 * w + 0.16 * k;
        hipsRy += 0.26 * w - 0.42 * k; hipsRx += 0.03 * w + 0.08 * k; hipsY += -0.030 * w - 0.058 * k; hipsZ += -0.018 * w + 0.062 * k;
        hdY += -0.26 * w + 0.40 * k; hdX += 0.03 * w - 0.05 * k;
        lShX += 0.10 * w - 0.14 * k; rShX += 0.10 * w - 0.14 * k; rShZ += -0.08 * w + 0.10 * k; lShZ += 0.08 * w - 0.06 * k;
        lAx += 0.34 * w - 1.30 * k; lAz += 0.44 * w - 0.78 * k; lFx += -0.54 * w + 0.50 * k; lHx += -0.28 * w + 0.36 * k; lHz += -0.20 * k;
        rAx += 0.34 * w - 1.36 * k; rAz += 0.44 * w - 0.82 * k; rFx += -0.54 * w + 0.54 * k; rHx += -0.28 * w + 0.38 * k; rHz += -0.22 * k;
        lUx += -0.20 * w - 0.44 * k; rUx += 0.14 * w + 0.28 * k; lLx += 0.24 * w + 0.46 * k; rLx += 0.12 * w + 0.10 * k; lFoot += 0.12 * k; rFoot -= 0.18 * k;
      } else if (cb === 2) {
        /* 3타 강한 전방 찌르기 — 창을 뒤로 깊게 당겨 웅크렸다가 전신을 실어 강하게 관통 */
        const pw = 1.24;
        spY += -0.40 * w + 0.52 * k; sp1Y += -0.14 * w + 0.18 * k; sp2Y += -0.10 * w + 0.12 * k;
        spX += 0.12 * w + 0.32 * k; spZ += -0.12 * w + 0.14 * k;
        hipsRy += -0.18 * w + 0.24 * k; hipsRx += 0.05 * w + 0.12 * k; hipsY += -0.034 * w - 0.074 * k; hipsZ += -0.022 * w + 0.088 * k;
        hdY += 0.24 * w - 0.18 * k; hdX += 0.04 * w - 0.08 * k;
        rAx += 0.56 * w - 1.70 * k * pw; rAz += -0.60 * w + 0.10 * k; rFx += -1.18 * w + 1.04 * k; rHx += -0.40 * w + 0.50 * k; rHz += -0.18 * k;
        lAx += 0.34 * w - 1.52 * k * pw; lAz += 0.22 * w + 0.36 * k; lFx += -1.14 * w + 0.98 * k; lHx += -0.34 * w + 0.44 * k; lHz += 0.18 * k;
        rShX += 0.14 * w - 0.18 * k; lShX += 0.12 * w - 0.16 * k;
        lUx += -0.26 * w - 0.72 * k; lLx += 0.32 * w + 0.72 * k; lFoot += 0.20 * k; rUx += 0.18 * w + 0.36 * k; rLx += 0.10 * w + 0.06 * k; rFoot -= 0.26 * k;
      } else {
        /* 1타 전방 찌르기 — 창을 옆구리 뒤로 당겨 웅크렸다가 앞발을 내딛으며 전신 관통 찌르기 */
        spY += -0.34 * w + 0.42 * k; sp1Y += -0.12 * w + 0.14 * k; sp2Y += -0.08 * w + 0.10 * k;
        spX += 0.10 * w + 0.26 * k; spZ += -0.10 * w + 0.12 * k;
        hipsRy += -0.16 * w + 0.20 * k; hipsRx += 0.05 * w + 0.10 * k; hipsY += -0.030 * w - 0.064 * k; hipsZ += -0.020 * w + 0.080 * k;
        hdY += 0.22 * w - 0.16 * k; hdX += 0.04 * w - 0.06 * k;
        rAx += 0.42 * w - 1.42 * k; rAz += -0.52 * w + 0.10 * k; rFx += -1.05 * w + 0.92 * k; rHx += -0.30 * w + 0.36 * k; rHz += -0.12 * k;
        lAx += 0.26 * w - 1.28 * k; lAz += 0.18 * w + 0.30 * k; lFx += -1.02 * w + 0.86 * k; lHx += -0.24 * w + 0.30 * k; lHz += 0.12 * k;
        rShX += 0.12 * w - 0.16 * k; lShX += 0.10 * w - 0.14 * k;
        lUx += -0.24 * w - 0.68 * k; lLx += 0.30 * w + 0.68 * k; lFoot += 0.18 * k;
        rUx += 0.16 * w + 0.34 * k; rLx += 0.10 * w + 0.06 * k; rFoot -= 0.24 * k;
      }
    }
    spX = clamp(spX, -0.24, 0.46); spY = clamp(spY, -0.50, 0.56); spZ = clamp(spZ, -0.20, 0.22);
    rAx = clamp(rAx, -2.05, 0.80); lAx = clamp(lAx, -1.95, 0.75);
    rAz = clamp(rAz, -0.82, 0.55); lAz = clamp(lAz, -0.55, 0.86);
    rFx = clamp(rFx, -1.35, 1.05); lFx = clamp(lFx, -1.35, 1.05);
    rHx = clamp(rHx, -0.50, 0.60); lHx = clamp(lHx, -0.46, 0.55);
    lUx = clamp(lUx, -1.0, 0.55); rUx = clamp(rUx, -0.40, 0.58); lLx = clamp(lLx, 0, 1.08); rLx = clamp(rLx, 0, 0.72);
"""

SEIREN = """  } else if (style === 'seiren') {
    /* ── 세이렌·쌍검/암살 — v5.6.4 3타: 1타 왼손 사선 긋기 · 2타 오른손 반대 긋기 · 3타 양손 교차 내려찍기 ── */
    const wav = Math.sin(t * 1.25 + 0.3), wav2 = Math.sin(t * 1.25 + 1.4);
    const st = moving ? 0.35 : 1;
    /* 기본 쌍검 스탠스 — 두 손에 단검, 팔을 앞·옆으로 열고 몸을 살짝 비틀어 대기 */
    lAx += (-0.46 + 0.05 * wav) * st; rAx += (-0.46 - 0.05 * wav) * st;
    lAz += (0.34 + 0.07 * wav2) * st; rAz += (-0.34 - 0.07 * wav2) * st;
    lFx += (-0.74 - 0.08 * wav) * st; rFx += (-0.74 + 0.08 * wav) * st;
    lHx += -0.08 * st; rHx += -0.08 * st; lHz += 0.10 * st; rHz += -0.10 * st;
    spZ += 0.030 * wav * st; hipsRz += -0.014 * wav * st; spY += 0.03 * wav2 * st; hdZ += -0.022 * wav * st;
    if (w > 0 || k > 0) {
      if (cb === 0) {
        /* 1타 왼손 사선 긋기 — 왼검을 왼쪽 위로 높이 치켜들었다가 오른쪽 아래로 대각선 쓸어내림 */
        spY += 0.34 * w - 0.58 * k; sp1Y += 0.13 * w - 0.22 * k; sp2Y += 0.08 * w - 0.14 * k;
        hipsRy += 0.20 * w - 0.36 * k; hipsRz += -0.05 * w + 0.10 * k; hipsY += -0.016 * w - 0.042 * k; hipsZ += 0.010 * w + 0.062 * k;
        spX += -0.10 * w + 0.24 * k; sp1X += -0.04 * w + 0.09 * k; sp2X += -0.03 * w + 0.06 * k;
        spZ += 0.12 * w - 0.24 * k;
        hdY += 0.22 * w - 0.30 * k; hdZ += -0.08 * w + 0.13 * k; hdX += -0.03 * w + 0.07 * k;
        lShX += 0.12 * w - 0.14 * k; lShZ += 0.10 * w - 0.08 * k; rShZ += -0.06 * w + 0.04 * k;
        lAx += 0.44 * w - 1.66 * k; lAz += 0.82 * w - 0.88 * k; lFx += -0.52 * w + 0.48 * k; lHx += -0.36 * w + 0.42 * k; lHz += 0.26 * k;
        rAx += -0.22 * w - 0.30 * k; rAz += -0.10 * w + 0.22 * k; rFx += -0.30 * w + 0.26 * k; rHx += 0.18 * k;
        lUx += -0.10 * w - 0.30 * k; rUx += 0.08 * w + 0.22 * k; lLx += 0.10 * w + 0.34 * k; rLx += 0.06 * w + 0.10 * k;
      } else if (cb === 1) {
        /* 2타 오른손 반대 긋기 — 오른검을 오른쪽 위로 치켜들었다가 왼쪽 아래로 반대 대각선 긋기 */
        spY += -0.34 * w + 0.58 * k; sp1Y += -0.13 * w + 0.22 * k; sp2Y += -0.08 * w + 0.14 * k;
        hipsRy += -0.20 * w + 0.36 * k; hipsRz += 0.05 * w - 0.10 * k; hipsY += -0.016 * w - 0.042 * k; hipsZ += 0.010 * w + 0.062 * k;
        spX += -0.10 * w + 0.24 * k; sp1X += -0.04 * w + 0.09 * k; sp2X += -0.03 * w + 0.06 * k;
        spZ += -0.12 * w + 0.24 * k;
        hdY += -0.22 * w + 0.30 * k; hdZ += 0.08 * w - 0.13 * k; hdX += -0.03 * w + 0.07 * k;
        rShX += 0.12 * w - 0.14 * k; rShZ += -0.10 * w + 0.08 * k; lShZ += 0.06 * w - 0.04 * k;
        rAx += 0.44 * w - 1.66 * k; rAz += -0.82 * w + 0.88 * k; rFx += -0.52 * w + 0.48 * k; rHx += -0.36 * w + 0.42 * k; rHz += -0.26 * k;
        lAx += -0.22 * w - 0.30 * k; lAz += 0.10 * w - 0.22 * k; lFx += -0.30 * w + 0.26 * k; lHx += 0.18 * k;
        rUx += -0.10 * w - 0.30 * k; lUx += 0.08 * w + 0.22 * k; rLx += 0.10 * w + 0.34 * k; lLx += 0.06 * w + 0.10 * k;
"""
SEIREN_TAIL = """      }
    }
    spX = clamp(spX, -0.34, 0.54); spY = clamp(spY, -0.52, 0.60); spZ = clamp(spZ, -0.36, 0.36);
    sp1Y = clamp(sp1Y, -0.24, 0.26); sp2Y = clamp(sp2Y, -0.14, 0.16);
    hipsRy = clamp(hipsRy, -0.44, 0.46);
    rAx = clamp(rAx, -1.98, 0.80); lAx = clamp(lAx, -1.98, 0.80);
    rAz = clamp(rAz, -1.20, 0.62); lAz = clamp(lAz, -0.62, 1.20);
    rFx = clamp(rFx, -1.35, 0.72); lFx = clamp(lFx, -1.35, 0.72);
    rHx = clamp(rHx, -0.45, 0.55); lHx = clamp(lHx, -0.45, 0.55);
    /* v5.0 세이렌 보정: 고관절/허벅지 회전 각도 완화 — 망토·치마가 위로 붕 뜨지 않게 (돌진 반영해 소폭 확장) */
    lUx = clamp(lUx * 0.58, -0.30, 0.30); rUx = clamp(rUx * 0.58, -0.30, 0.30);
    lLx = clamp(lLx * 0.52, 0, 0.40); rLx = clamp(rLx * 0.52, 0, 0.40);
    lUz = clamp(lUz, -0.02, 0.08); rUz = clamp(rUz, -0.08, 0.02);
    lFoot *= 0.5; rFoot *= 0.5;
"""

SAINT = """  } else if (style === 'saint') {
    /* ── 검성 — 양손 검: v5.6.4 3타 (1타 우→좌 횡베기 · 2타 좌→우 올려베기 · 3타 정면 대각선 강타) ── */
    const st = moving ? 0.55 : 1;
    lAx += -0.42 * st; rAx += -0.42 * st;
    lAz += -0.44 * st; rAz += 0.44 * st;
    lFx += -1.05 * st; rFx += -1.05 * st;
    lHx += -0.20 * st; rHx += -0.20 * st;
    lUz += 0.05 * st; rUz += -0.05 * st;
    if (w > 0 || k > 0) {
      if (cb === 0) {
        /* 1타 우→좌 횡베기 — 양손 검을 오른쪽 높이로 감았다가 몸을 돌려 왼쪽으로 쓸어냄 */
        const tw = -0.36 * w + 0.62 * k;
        spY += tw; sp1Y += 0.46 * tw; sp2Y += 0.26 * tw; hipsRy += 0.68 * tw; hdY += -0.40 * tw;
        spZ += 0.10 * w - 0.14 * k; spX += -0.10 * w + 0.28 * k; sp1X += -0.04 * w + 0.10 * k; sp2X += -0.03 * w + 0.06 * k;
        hipsRx += -0.03 * w + 0.08 * k; hipsY += -0.030 * w - 0.056 * k; hipsZ += 0.010 * w + 0.060 * k;
        hdZ += 0.05 * w - 0.08 * k; hdX += -0.03 * w + 0.08 * k;
        rShX += 0.14 * w - 0.16 * k; rShZ += -0.10 * w + 0.10 * k; lShZ += 0.08 * w - 0.04 * k;
        rAx += 0.52 * w - 1.42 * k; lAx += 0.46 * w - 1.32 * k;
        rAz += -0.56 * w + 0.50 * k; lAz += -0.20 * w + 0.94 * k;
        rFx += -0.48 * w + 0.60 * k; lFx += -0.42 * w + 0.54 * k;
        rHx += -0.32 * w + 0.42 * k; lHx += -0.26 * w + 0.34 * k; rHz += 0.22 * k; lHz += 0.18 * k;
        lUx += -0.20 * w - 0.54 * k; rUx += 0.12 * w + 0.30 * k; lLx += 0.26 * w + 0.60 * k; rLx += 0.12 * w + 0.08 * k; lFoot += 0.14 * k; rFoot -= 0.20 * k;
      } else if (cb === 1) {
        /* 2타 좌→우 올려베기 — 무릎을 낮추며 왼쪽 아래로 감았다가 몸을 풀며 오른쪽 위로 역베기 */
        const tw = 0.38 * w - 0.60 * k;
        spY += tw; sp1Y += 0.46 * tw; sp2Y += 0.26 * tw; hipsRy += 0.68 * tw; hdY += -0.40 * tw;
        spZ += -0.10 * w + 0.14 * k; spX += 0.22 * w - 0.04 * k; sp1X += 0.08 * w - 0.02 * k; sp2X += 0.05 * w - 0.01 * k;
        hipsRx += 0.05 * w - 0.02 * k; hipsY += -0.058 * w + 0.012 * k; hipsZ += 0.008 * w + 0.052 * k;
        hdZ += -0.05 * w + 0.08 * k; hdX += 0.05 * w - 0.12 * k;
        rShX += 0.10 * w - 0.14 * k; rShZ += 0.08 * w + 0.08 * k; lShZ += -0.06 * w - 0.06 * k;
        rAx += 0.46 * w - 1.74 * k; lAx += 0.44 * w - 1.66 * k;
        rAz += 0.30 * w - 0.92 * k; lAz += 0.56 * w - 0.52 * k;
        rFx += -0.62 * w + 0.42 * k; lFx += -0.58 * w + 0.40 * k;
        rHx += 0.28 * w - 0.34 * k; lHx += 0.24 * w - 0.30 * k; rHz += -0.22 * k; lHz += -0.16 * k;
        lUx += -0.16 * w - 0.36 * k; rUx += 0.10 * w + 0.26 * k; lLx += 0.22 * w + 0.36 * k; rLx += 0.10 * w + 0.10 * k; lFoot += 0.10 * k; rFoot -= 0.16 * k;
      } else {
        /* 3타 정면 대각선 강타 — 오른 어깨 위로 검을 높이 치켜들었다가 대각선 아래로 전신 내려찍기 */
        const tw = -0.32 * w + 0.66 * k;
        spY += tw; sp1Y += 0.46 * tw; sp2Y += 0.26 * tw; hipsRy += 0.68 * tw; hdY += -0.40 * tw;
        spZ += 0.08 * w - 0.12 * k; spX += -0.28 * w + 0.50 * k; sp1X += -0.12 * w + 0.20 * k; sp2X += -0.07 * w + 0.12 * k;
        hipsRx += -0.05 * w + 0.12 * k; hipsY += -0.036 * w - 0.070 * k; hipsZ += 0.012 * w + 0.070 * k;
        hdZ += -0.05 * w + 0.08 * k; hdX += -0.04 * w + 0.10 * k;
        rShX += 0.16 * w - 0.18 * k; lShX += 0.16 * w - 0.18 * k; rShZ += -0.06 * w + 0.10 * k; lShZ += 0.06 * w - 0.06 * k;
        rAx += 0.88 * w - 1.95 * k; lAx += 0.88 * w - 1.95 * k;
        rAz += -0.46 * w + 0.36 * k; lAz += -0.06 * w + 0.42 * k;
        rFx += -0.50 * w + 0.66 * k; lFx += -0.50 * w + 0.62 * k;
        rHx += -0.36 * w + 0.44 * k; lHx += -0.32 * w + 0.40 * k; rHz += 0.20 * k; lHz += 0.18 * k;
        lUx += -0.22 * w - 0.58 * k; rUx += 0.12 * w + 0.34 * k; lLx += 0.26 * w + 0.64 * k; rLx += 0.12 * w + 0.08 * k; lFoot += 0.14 * k; rFoot -= 0.20 * k;
      }
    }
    spX = clamp(spX, -0.32, 0.58); spY = clamp(spY, -0.62, 0.66); sp1Y = clamp(sp1Y, -0.28, 0.30); sp2Y = clamp(sp2Y, -0.16, 0.18);
    rAx = clamp(rAx, -2.25, 0.98); lAx = clamp(lAx, -2.25, 0.98);
    rAz = clamp(rAz, -1.0, 0.90); lAz = clamp(lAz, -0.62, 0.60);
    rFx = clamp(rFx, -1.45, 0.68); lFx = clamp(lFx, -1.45, 0.68);
    rHx = clamp(rHx, -0.50, 0.55); lHx = clamp(lHx, -0.50, 0.55);
    lUx = clamp(lUx, -0.90, 0.56); rUx = clamp(rUx, -0.45, 0.54); lLx = clamp(lLx, 0, 1.04); rLx = clamp(rLx, 0, 0.72);
"""

new_blocks = [MELEE, MAGE, ARCHER, LANCER, SEIREN + seiren_cb2 + SEIREN_TAIL, SAINT]
for i in range(6):
    s = s.replace(old_blocks[i], new_blocks[i], 1)

# ---------------- 3. pow boost wrist/shoulder snap ----------------
old = "    /* ③ 어깨 감기 + 양팔 뒤로 확 젖혔다가 후려침 (오버슈트 포함) */\n    rShX += 0.10 * W + 0.06 * over; lShX += 0.08 * W + 0.04 * over;\n    rFx += -0.30 * W + 0.24 * K; lFx += -0.26 * W + 0.20 * K;\n    rHx += 0.14 * W + 0.10 * K; lHx += 0.12 * W + 0.08 * K;"
assert old in s
new = "    /* ③ 어깨 감기 + 어깨→팔→손목 무기 궤적 강화 (오버슈트 포함 · v5.6.4 손목 스냅 추가) */\n    rShX += 0.10 * W + 0.06 * over; lShX += 0.08 * W + 0.04 * over;\n    rShZ += -0.05 * W + 0.07 * K; lShZ += 0.05 * W - 0.05 * K;\n    rFx += -0.30 * W + 0.24 * K; lFx += -0.26 * W + 0.20 * K;\n    rHx += 0.14 * W + 0.10 * K; lHx += 0.12 * W + 0.08 * K;\n    rHz += 0.12 * K; lHz += -0.10 * K;"
s = s.replace(old, new, 1)
old = "    if (style === 'seiren') { lUx = clamp(lUx, -0.36, 0.34); rUx = clamp(rUx, -0.34, 0.36); lLx = clamp(lLx, 0, 0.54); rLx = clamp(rLx, 0, 0.54); }"
assert old in s
new = "    rShZ = clamp(rShZ, -0.24, 0.24); lShZ = clamp(lShZ, -0.22, 0.22);\n    rHx = clamp(rHx, -0.52, 0.60); lHx = clamp(lHx, -0.52, 0.58); rHz = clamp(rHz, -0.34, 0.34); lHz = clamp(lHz, -0.34, 0.34);\n    if (style === 'seiren') { lUx = clamp(lUx, -0.36, 0.34); rUx = clamp(rUx, -0.34, 0.36); lLx = clamp(lLx, 0, 0.54); rLx = clamp(rLx, 0, 0.54); }"
s = s.replace(old, new, 1)

# ---------------- 4. lunge 축소 (0.622u → 0.12~0.18u) ----------------
old = """  /* v5.5 몸 전체 파고들기(lunge) + 앞발 한 걸음 — 직업별 빅 스윙(기사·검성·쌍검·궁수·법사·창병)
     v5.6: 체중 실림 — 짧은 전방 쏠림 확대(발 미끄러짐 없음: inner 로컬 오프셋만) + 예비 뒤로 젖힘 강화 */
  let lunge = 0;
  if (u.attackT >= 0 || _frz) {
    const mclsL = motionClassOf(u.kind);
    let fwd;
    if (isEnemyU) fwd = (u.enemyDef && u.enemyDef.boss) ? 0.42 : 0.30;
    else if (mclsL === 'mage') fwd = 0.06;
    else if (mclsL === 'archer') fwd = 0.05;
    else if (mclsL === 'lancer') fwd = 0.64;
    else if (mclsL === 'seiren') fwd = 0.58;
    else if (mclsL === 'saint') fwd = 0.56;
    else fwd = 0.48;
    lunge = fwd * k - 0.13 * w;
    if (mclsL === 'archer') lunge += -0.06 * Math.max(0, k - 0.7) * 3.3;   // 궁수 — 활시위 놓는 순간 짧은 반동
  }"""
assert old in s
new = """  /* v5.6.4 «박치기» 완화 — 몸 전체 lunge 0.622u → 0.12~0.18u 대폭 축소 (하체 발바닥 접지! 무기 궤적은 Spine/Chest 비틀림 + 어깨→팔→손목 스윙으로)
     · 적(enemy)은 기존 연출 유지 · 아군 플레이어만 최대 0.18u */
  let lunge = 0;
  if (u.attackT >= 0 || _frz) {
    const mclsL = motionClassOf(u.kind);
    let fwd, back;
    if (isEnemyU) { fwd = (u.enemyDef && u.enemyDef.boss) ? 0.42 : 0.30; back = 0.13; }
    else if (mclsL === 'mage') { fwd = 0.04; back = 0.03; }
    else if (mclsL === 'archer') { fwd = 0.05; back = 0.035; }
    else if (mclsL === 'lancer') { fwd = 0.18; back = 0.045; }
    else if (mclsL === 'seiren') { fwd = 0.14; back = 0.040; }
    else if (mclsL === 'saint') { fwd = 0.16; back = 0.045; }
    else { fwd = 0.15; back = 0.042; }
    lunge = fwd * k - back * w;
    if (mclsL === 'archer') lunge += -0.03 * Math.max(0, k - 0.7) * 3.3;   // 궁수 — 활시위 놓는 순간 짧은 반동
  }"""
s = s.replace(old, new, 1)

# ---------------- 5. poseKarina callers: pass attack progress pp ----------------
old = "  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, u.phase, ws, w, k, motionKindOf(u), u.swingDir || 1, flinch, run, u.comboStep || 0);   // v5.5: 직업별 전신 빅 스윙 포즈"
assert old in s
new = "  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, u.phase, ws, w, k, motionKindOf(u), u.swingDir || 1, flinch, run, u.comboStep || 0, (u.attackT >= 0 && u.attackDur > 0) ? clamp(u.attackT / u.attackDur, 0, 1) : (_frz ? _frz.p : -1));   // v5.6.4: 3타 콤보 + 공격 진행률(pp) 전달"
s = s.replace(old, new, 1)

old = "poseKarina(sh.rig.info, t, sh.moving, sh.phase, sh.moving ? clamp(sh.walkSpeed || 0.95, 0.12, 1) : 0, w, k, 'seiren', sh.swingDir || 1, fl, sh.temp ? 1 : 0, sh.comboStep || 0);"
assert old in s
new = "poseKarina(sh.rig.info, t, sh.moving, sh.phase, sh.moving ? clamp(sh.walkSpeed || 0.95, 0.12, 1) : 0, w, k, 'seiren', sh.swingDir || 1, fl, sh.temp ? 1 : 0, sh.comboStep || 0, (sh.attackT >= 0 && sh.attackDur > 0) ? clamp(sh.attackT / sh.attackDur, 0, 1) : -1);"
s = s.replace(old, new, 1)

old = "    poseKarina(info, 0, false, 0, 0, w, k, kindKey, dir === -1 ? -1 : 1, 0, 0, cb | 0);"
assert old in s
new = "    poseKarina(info, 0, false, 0, 0, w, k, kindKey, dir === -1 ? -1 : 1, 0, 0, cb | 0, pp);"
s = s.replace(old, new, 1)

# ---------------- 6. triggerAllyAttack: 전 직업 3타 순환 (원거리 포함) ----------------
old = """  /* v5.4.1: 3단 콤보 평타 리듬 — 스킬이 아닌 평타가 이어지면 1타→2타→3타(강타 ×1.25) */
  const isRangedCast = (motionClassOf(c.key) === 'mage' || motionClassOf(c.key) === 'archer');
  const cb = (!u.castSkill && !isRangedCast) ? ((u.comboT > 0 && u.comboStep != null) ? ((u.comboStep + 1) % 3) : 0) : 0;
  u.comboStep = cb; u.comboT = u.castSkill ? 0 : 2.6;
  const baseDur = u.isLeader ? 0.54 : 0.52;
  u.attackT = 0; u.attackDur = +(baseDur * (cb === 2 ? 1.22 : 1.0)).toFixed(3);   // v5.4.1 공격 애니메이션 길이(선·후딜 축소)
  u.swingDir = isRangedCast ? (Math.random() < 0.5 ? 1 : -1) : (cb === 1 ? -1 : 1);
  u.target = target; u.hitDone = false; u.castFx = false;
  u.slash.visible = true; u.slash.material.opacity = 0;
  state.allySwings = (state.allySwings || 0) + 1;
  if (!u.castSkill && !isRangedCast) state['combo' + cb] = (state['combo' + cb] || 0) + 1;"""
assert old in s
new = """  /* v5.6.4: 전 직업 3타 순환 기본공격 — 궁수(빠른 1발→2연사→정조준 강샷) · 마법사(휘두르기→반대 돌리기→룬 폭발 볼트) 포함 */
  const isRangedCast = (motionClassOf(c.key) === 'mage' || motionClassOf(c.key) === 'archer');
  const cb = !u.castSkill ? ((u.comboT > 0 && u.comboStep != null) ? ((u.comboStep + 1) % 3) : 0) : 0;
  u.comboStep = cb; u.comboT = u.castSkill ? 0 : 2.6;
  const baseDur = u.isLeader ? 0.54 : 0.52;
  u.attackT = 0; u.attackDur = +(baseDur * (cb === 2 ? 1.22 : (isRangedCast && cb === 1 ? 1.16 : 1.0))).toFixed(3);   // v5.6.4: 3타 강타 · 궁수/법사 2타는 2회 동작 길이
  u.swingDir = cb === 1 ? -1 : 1;
  u.target = target; u.hitDone = false; u.castFx = false;
  u.slash.visible = true; u.slash.material.opacity = 0;
  state.allySwings = (state.allySwings || 0) + 1;
  if (!u.castSkill) state['combo' + cb] = (state['combo' + cb] || 0) + 1;"""
s = s.replace(old, new, 1)

# ---------------- 7. onAllyStrike ranged: 2연사 · 잔상 탄환 · 정조준 강샷/룬 폭발 볼트 ----------------
old = """  if (c.range > 1.5) {
    // 매직 궁수·법사 — 원거리 발사체 (v4.6: 직업별 색 — 법사 青藍 오브 / 궁수 淡白光 화살 + 손끝 발광)
    const sy = MODELS[u.kind].nativeH * uBase(u) * 0.62;
    const ty = MODELS[tgt.kind].nativeH * uBase(tgt) * 0.55;
    const mc = motionClassOf(u.kind);
    const colorHex = isSkill ? GRADES[c.grade].hex : (mc === 'mage' ? 0x7fd8ff : 0xd6f1ff);
    const targetRef = tgt;
    const sx0 = u.x + Math.sin(u.yaw) * 0.24, sz0 = u.z + Math.cos(u.yaw) * 0.24;
    spawnSpark(sx0, sy, sz0, colorHex, mc === 'mage' ? 0.30 : 0.22, 0.20);
    spawnProjectile(sx0, sz0, sy, targetRef.x, targetRef.z, ty, colorHex, 0.16, () => {
      if (targetRef.dying || targetRef.hp <= 0) return;
      dealAllyHit(u, targetRef, isSkill);
    });
    if (isSkill) {
      const other = enemies.find(e => e !== targetRef && !e.dying && e.hp > 0 && Math.hypot(e.x - targetRef.x, e.z - targetRef.z) < 1.6);
      if (other) {
        const oRef = other;
        spawnProjectile(u.x, u.z, sy, oRef.x, oRef.z, ty, colorHex, 0.22, () => {
          if (!oRef.dying && oRef.hp > 0) dealAllyHit(u, oRef, true, 0.7);
        });
      }
    }
  } else {"""
assert old in s
new = """  if (c.range > 1.5) {
    // 매직 궁수·법사 — 원거리 발사체 (v4.6: 직업별 색 — 법사 青藍 오브 / 궁수 淡白光 화살 + 손끝 발광)
    const sy = MODELS[u.kind].nativeH * uBase(u) * 0.62;
    const ty = MODELS[tgt.kind].nativeH * uBase(tgt) * 0.55;
    const mc = motionClassOf(u.kind);
    const cbS = u.comboStep | 0;
    const colorHex = isSkill ? GRADES[c.grade].hex : (mc === 'mage' ? 0x7fd8ff : 0xd6f1ff);
    const targetRef = tgt;
    const sx0 = u.x + Math.sin(u.yaw) * 0.24, sz0 = u.z + Math.cos(u.yaw) * 0.24;
    spawnSpark(sx0, sy, sz0, colorHex, mc === 'mage' ? 0.30 : 0.22, 0.20);
    /* v5.6.4 3타 원거리 콤보 — 궁수: 1타 빠른 1발 · 2타 2연사 · 3타 정조준 강샷 / 법사: 1타 휘두르기 · 2타 잔상 탄환(2발 분할) · 3타 룬 폭발 볼트 */
    const _hitFx = (tx, tz) => { try {
      if (mc === 'mage') { spawnRing(tx, tz, 0x8fe8ff, 0.18, 1.55, 0.42, 0.04, 0.92); spawnRing(tx, tz, 0xd9f6ff, 0.1, 0.95, 0.34, 0.03, 0.8, true); spawnBurst(tx, ty, tz, 0xbfefff, 12, 1.15, 0.08, 0.40, 0.6); }
      else { spawnRing(tx, tz, 0xd6f1ff, 0.14, 1.2, 0.3, 0.04, 0.85); spawnBurst(tx, ty, tz, 0xffffff, 8, 1.05, 0.07, 0.32, 0.6); }
    } catch (e) {} };
    if (!isSkill && mc === 'archer' && cbS === 1) {
      /* 2연사 — 두 발 연속 (각 0.62×) */
      spawnProjectile(sx0, sz0, sy, targetRef.x, targetRef.z, ty, colorHex, 0.13, () => { if (!targetRef.dying && targetRef.hp > 0) dealAllyHit(u, targetRef, false, 0.62); });
      spawnProjectile(sx0, sz0, sy + 0.02, targetRef.x, targetRef.z, ty, 0xeaf8ff, 0.20, () => { if (!targetRef.dying && targetRef.hp > 0) dealAllyHit(u, targetRef, false, 0.62); });
    } else if (!isSkill && mc === 'mage' && cbS === 1) {
      /* 반대 돌리기 — 잔상 탄환: 본탄 0.62× + 반대 잔상 0.62× (지연) */
      spawnProjectile(sx0, sz0, sy, targetRef.x, targetRef.z, ty, colorHex, 0.16, () => { if (!targetRef.dying && targetRef.hp > 0) dealAllyHit(u, targetRef, false, 0.62); });
      spawnProjectile(sx0, sz0, sy, targetRef.x, targetRef.z, ty, 0xbfefff, 0.24, () => { if (!targetRef.dying && targetRef.hp > 0) dealAllyHit(u, targetRef, false, 0.62); });
    } else {
      const strong = !isSkill && cbS === 2;
      if (strong) spawnSpark(sx0, sy, sz0, mc === 'mage' ? 0xbfefff : 0xffffff, 0.42, 0.26);
      spawnProjectile(sx0, sz0, sy, targetRef.x, targetRef.z, ty, colorHex, strong ? 0.20 : 0.16, () => {
        if (targetRef.dying || targetRef.hp <= 0) return;
        dealAllyHit(u, targetRef, isSkill);
        if (strong) _hitFx(targetRef.x, targetRef.z);
      });
    }
    if (isSkill) {
      const other = enemies.find(e => e !== targetRef && !e.dying && e.hp > 0 && Math.hypot(e.x - targetRef.x, e.z - targetRef.z) < 1.6);
      if (other) {
        const oRef = other;
        spawnProjectile(u.x, u.z, sy, oRef.x, oRef.z, ty, colorHex, 0.22, () => {
          if (!oRef.dying && oRef.hp > 0) dealAllyHit(u, oRef, true, 0.7);
        });
      }
    }
  } else {"""
s = s.replace(old, new, 1)

# ---------------- 8. dealAllyHit 근접 콤보별 아크/링 (전 직업 3타 시각 구분) ----------------
old = "    } else if (mc === 'lancer') {\n      // v5.5 창병 — 전신 찌르기 직선 창끝 궤적 (v5.6 확대)\n      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0xffffff : GRADES[c.grade].hex, 1.02 * _arK * 1.18, 0.04, 0.28, 1);\n      spawnSlashArc(e.x, hitY + 0.03, e.z, 0xfff8e8, 0.72 * _arK, 0.04, 0.20, 1);\n      spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.12, 0.85 * _arK, 0.26, 0.04, 0.72);\n    }"
assert old in s
new = "    } else if (mc === 'lancer') {\n      // v5.6.4 창병 3타 궤적 — 1타 직선 찌르기 · 2타 역회전 넓은 횡궤적 · 3타 강한 직선 관통 (백열 코어)\n      if (cbH === 1) {\n        spawnSlashArc(e.x, hitY, e.z, GRADES[c.grade].hex, 1.42 * _arK, 1.35 * dirH, 0.34, dirH);\n        spawnSlashArc(e.x, hitY + 0.03, e.z, 0xfff8e8, 1.02 * _arK, 1.05 * dirH, 0.24, dirH);\n      } else {\n        spawnSlashArc(e.x, hitY, e.z, combo3 ? 0xffffff : GRADES[c.grade].hex, (combo3 ? 1.24 : 1.02) * _arK * 1.18, 0.04, 0.28, 1);\n        spawnSlashArc(e.x, hitY + 0.03, e.z, 0xfff8e8, (combo3 ? 0.88 : 0.72) * _arK, 0.04, 0.20, 1);\n      }\n      spawnRing(e.x, e.z, GRADES[c.grade].hex, 0.12, 0.85 * _arK, 0.26, 0.04, 0.72);\n    }"
s = s.replace(old, new, 1)

open(P, 'w', encoding='utf-8').write(s)
print('pose patch ok')
