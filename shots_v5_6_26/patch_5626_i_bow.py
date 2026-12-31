#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 패치 I — 궁수 5종(elin·yurian·magic03_m·magic04_f·dark_elf_archer) 정석 활쏘기 (art_20261231_elin_bow_fix_preview 앵커 적용)"""
import io

SRC = '/workspace/work/aden-idle-rpg/art_20261231_elin_bow_fix_preview/patch/'
P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)

t01 = io.open(SRC + '01_V5626A_table.js', encoding='utf-8').read().rstrip('\n')
t02 = io.open(SRC + '02_archer_pose_block.js', encoding='utf-8').read().rstrip('\n')
t03 = io.open(SRC + '03_bow_wrist_comp.js', encoding='utf-8').read().rstrip('\n')
t04 = io.open(SRC + '04_ALLY_CARRY_archer.txt', encoding='utf-8').read().rstrip('\n')
t05 = io.open(SRC + '05_leftHand_lHy_3lines.txt', encoding='utf-8').read()

# ── 1. V5626A 테이블 삽입 (poseKarina 정의 바로 위) ─────────────────────
anchor = "function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam) {"
assert s.count(anchor) == 1
assert 'const V5626A = {' not in s
s = s.replace(anchor, t01 + '\n' + anchor)

# ── 2. archer 포즈 블록 교체 (} else if (style === 'archer') { ~ } else if (style === 'lancer') { 앞) ──
i0 = s.find("  } else if (style === 'archer') {")
assert i0 > 0
i1 = s.find("  } else if (style === 'lancer') {", i0)
assert i1 > i0
print('archer block chars', i1 - i0)
s = s[:i0] + t02 + '\n' + s[i1:]

# ── 3. 활 수직 손목 보정 블록 — 플린치 뒤 · _lp 기록 앞 ─────────────────
anchor3 = "  /* v5.6 검수용 — 마지막 포즈 각도 기록 (rig.info._lp) */"
assert s.count(anchor3) == 1
assert '활 수직 유지' not in s
s = s.replace(anchor3, t03 + '\n' + anchor3)

# ── 4. ALLY_CARRY archer 3줄 교체 ───────────────────────────────────────
old4 = "  archer: { lShX: 0.04, lShZ: 0.04, lAx: -0.55, lAy: 0, lAz: -0.22, lFx: -0.72, lFz: 0, lHx: 0.80, lHz: -0.18,"
assert s.count(old4) == 1
# t04 은 'archer: {...},' 한 블록 → 기존 2줄(archer 블록) 전체를 교체
j0 = s.find("  archer: { lShX: 0.04, lShZ: 0.04,")
j1 = s.find("            spX: 0.02, spY: 0.04 },\n", j0)
assert j0 > 0 and j1 > j0
s = s[:j0] + t04 + '\n' + s[j1 + len("            spX: 0.02, spY: 0.04 },\n"):]

# ── 5. lHy 3줄 ──────────────────────────────────────────────────────────
old5a = "  let lFx = Math.sin(t * 1.2 + 1.0) * 0.04, lFz = 0, lHx = Math.sin(t * 1.3) * 0.05, lHz = Math.sin(t * 1.05 + 0.3) * 0.045;"
assert s.count(old5a) == 1
s = s.replace(old5a, "  let lFx = Math.sin(t * 1.2 + 1.0) * 0.04, lFz = 0, lHx = Math.sin(t * 1.3) * 0.05, lHy = 0, lHz = Math.sin(t * 1.05 + 0.3) * 0.045;")
old5b = "setBone(rig, 'LeftHand', lHx, 0, lHz);"
assert s.count(old5b) == 1
s = s.replace(old5b, "setBone(rig, 'LeftHand', lHx, lHy, lHz);")
old5c = "_lp.lHx = +lHx.toFixed(3); _lp.lHz = +lHz.toFixed(3);"
assert s.count(old5c) == 1
s = s.replace(old5c, "_lp.lHx = +lHx.toFixed(3); _lp.lHy = +lHy.toFixed(3); _lp.lHz = +lHz.toFixed(3);")

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| archer bow fix applied')
