#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.9 — 모션 교정 (#61285 · #61305 · #61331 · #61336 · #61365)
  A. 아군 5직업 «상용 국룰 무기 휴대 런» — ALLY_CARRY 고정 휴대 + 미세 호흡(≤0.07 rad) · 무릎 0.92→0.58 · hipsY 바운스 40%↓
  B. 아군 공격 «오뚜기» 제거 — spX ≤0.21 rad · spZ ≤0.12 rad · hipsRx/hipsRz ≤0.05 rad · 파워 부스트 중복 가산 정리 · spY(허리 회전)+어깨→팔→손목 스냅 강화
  C. 몬스터 이동 4종 리듬 분리 (boss/soldier/undead/beast) — 공통 moving 블록 분리 · orc·lycan·bugbear → boss 체급
"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
n = 0


def rep(old, new, cnt=1):
    global s, n
    k = s.count(old)
    if k != cnt:
        raise SystemExit(f'MOTION REPLACE FAIL (count={k}, expected={cnt}): {old[:150]!r}')
    s = s.replace(old, new)
    n += 1


# ══════ C-0. MOTION_CLASS — 오크·라이칸·버그베어 = boss 체급 (느리고 큰 보폭 + 무거운 착지) ══════
rep("  orc: 'soldier', kartoon: 'melee', kartoon_boss: 'boss', venom_ghoul: 'beast', tomb_warden: 'soldier', plague_zombie: 'undead', cursed_knight: 'soldier', treasure_warden: 'boss', death_knight: 'boss', balrog: 'boss',",
    "  orc: 'boss', kartoon: 'melee', kartoon_boss: 'boss', venom_ghoul: 'beast', tomb_warden: 'soldier', plague_zombie: 'undead', cursed_knight: 'soldier', treasure_warden: 'boss', death_knight: 'boss', balrog: 'boss',")
rep("  lycan: 'beast', bugbear: 'soldier', ogre: 'boss', dark_elf: 'seiren', dark_elf_warrior: 'melee', dark_elf_archer: 'archer', dark_elf_mage: 'mage', dark_elf_guardian: 'lancer',",
    "  lycan: 'boss', bugbear: 'boss', ogre: 'boss', dark_elf: 'seiren', dark_elf_warrior: 'melee', dark_elf_archer: 'archer', dark_elf_mage: 'mage', dark_elf_guardian: 'lancer',")

# ══════ A. 공통 moving 블록을 아군 «휴대 런» / 몬스터 4종 리듬으로 분리 ══════
rep("""  const style = motionClassOf(kind);
  const sd = dir === -1 ? -1 : 1;""",
"""  const style = motionClassOf(kind);
  /* v5.6.9: 이동 리듬 계열 — 아군(5직업)은 «휴대 런» · 몬스터는 boss/soldier/undead/beast 4종 리듬 (아군 스타일을 쓰는 적 다크엘프·해골 창병은 각진 행군) */
  const isAllyStyle = (style === 'melee' || style === 'saint' || style === 'lancer' || style === 'seiren' || style === 'archer' || style === 'mage');
  const moveRhythm = (allyTeam && isAllyStyle) ? 'ally' : ((style === 'boss' || style === 'soldier' || style === 'undead' || style === 'beast') ? style : 'soldier');
  const sd = dir === -1 ? -1 : 1;""")

rep("""  if (moving) {
    const sw = Math.sin(ph);
    /* v5.4 2단 포즈 — 걷기(상체 꼿꼿·잔걸음) ↔ 달리기(상체 전경·큰 보폭·팔 스윙) */
    const A = (0.34 + 0.30 * runK) * ws;
    lUx = -sw * A; rUx = sw * A;
    lLx += (0.09 + 0.92 * Math.max(0, -Math.cos(ph))) * ws * (0.92 + 0.26 * runK);
    rLx += (0.09 + 0.92 * Math.max(0, Math.cos(ph))) * ws * (0.92 + 0.26 * runK);
    lFoot = -(lUx + lLx) * (0.5 + 0.16 * runK); rFoot = -(rUx + rLx) * (0.5 + 0.16 * runK);
    hipsY += Math.abs(Math.cos(ph)) * (0.018 + 0.014 * runK) * ws - 0.012 * ws;
    hipsRy += sw * (0.09 + 0.05 * runK) * ws; hipsRx = (0.02 + 0.10 * runK) * ws;
    spY += -sw * (0.07 + 0.06 * runK) * ws; spX += (0.05 + 0.16 * runK) * ws; sp1X += (0.02 + 0.04 * runK) * ws;
    nkX += -0.10 * runK * ws; hdX += (0.02 - 0.10 * runK) * ws;
    lAx += sw * (0.24 + 0.22 * runK) * ws; lFx += -0.18 * ws - (0.12 + 0.34 * runK) * ws * (0.5 + 0.5 * sw);
    rAx += -sw * (0.10 + 0.30 * runK) * ws; rFx += -(0.10 + 0.30 * runK) * ws;
  }""",
"""  if (moving) {
    const sw = Math.sin(ph);
    if (moveRhythm === 'ally') {
      /* ═══ v5.6.9: 아군 «상용 국룰 무기 휴대 런» — 팔 스윙 제거 · 무릎 굽힘 0.92→0.58 · 골반 상하 바운스 40%↓ → 날렵한 러닝 폼 ═══
         (팔·무기는 아래 ALLY_CARRY 고정 휴대 + 미세 호흡 ≤0.07 rad 만 — 빈손처럼 흔들리지 않는다) */
      const A = (0.40 + 0.32 * runK) * ws;
      lUx = -sw * A; rUx = sw * A;
      lLx += (0.07 + 0.58 * Math.max(0, -Math.cos(ph))) * ws * (0.92 + 0.20 * runK);
      rLx += (0.07 + 0.58 * Math.max(0, Math.cos(ph))) * ws * (0.92 + 0.20 * runK);
      lFoot = -(lUx + lLx) * (0.50 + 0.14 * runK); rFoot = -(rUx + rLx) * (0.50 + 0.14 * runK);
      hipsY += Math.abs(Math.cos(ph)) * (0.0108 + 0.0084 * runK) * ws - 0.0072 * ws;
      hipsRy += sw * (0.07 + 0.04 * runK) * ws; hipsRx = (0.025 + 0.075 * runK) * ws;
      spY += -sw * (0.04 + 0.03 * runK) * ws; spX += (0.04 + 0.09 * runK) * ws; sp1X += (0.02 + 0.03 * runK) * ws;
      nkX += -0.07 * runK * ws; hdX += (0.02 - 0.07 * runK) * ws;
    } else if (moveRhythm === 'boss') {
      /* ═══ v5.6.9: 몬스터 boss(카르툰·모르가스·킹 버그베어 · 오크·라이칸·버그베어 체급) — 느리고 큰 보폭 + 무거운 착지 (잔걸음 0 · hipsY 낮고 묵직) ═══ */
      const pb = ph * 0.62, sb = Math.sin(pb);
      const A = (0.50 + 0.10 * runK) * ws;
      lUx = -sb * A; rUx = sb * A;
      lLx += (0.08 + 0.44 * Math.max(0, -Math.cos(pb))) * ws;
      rLx += (0.08 + 0.44 * Math.max(0, Math.cos(pb))) * ws;
      lFoot = -(lUx + lLx) * 0.46; rFoot = -(rUx + rLx) * 0.46;
      hipsY += Math.abs(Math.cos(pb)) * 0.007 * ws - 0.034 * ws;
      hipsRy += sb * 0.11 * ws; hipsRx = 0.07 + 0.02 * runK;
      spY += -sb * 0.06 * ws; spX += 0.06; sp1X += 0.03; hdX += -0.04; nkX += -0.03;
      lAx += 0.09 * sb * ws - 0.04; rAx += -0.09 * sb * ws - 0.04;
    } else if (moveRhythm === 'soldier') {
      /* ═══ v5.6.9: 몬스터 soldier(해골 병사·다크엘프 계열) — 무릎·바운스 낮춘 각진 군인 행군 ═══ */
      const ss = Math.sin(ph);
      const A = (0.28 + 0.12 * runK) * ws;
      lUx = -ss * A; rUx = ss * A;
      lLx += (0.05 + 0.34 * Math.max(0, -Math.cos(ph))) * ws;
      rLx += (0.05 + 0.34 * Math.max(0, Math.cos(ph))) * ws;
      lFoot = -(lUx + lLx) * 0.52; rFoot = -(rUx + rLx) * 0.52;
      hipsY += Math.abs(Math.cos(ph)) * 0.003 * ws - 0.004 * ws;
      hipsRy += ss * 0.05 * ws; hipsRx = 0.03;
      spY += -ss * 0.03 * ws; spX += 0.03; sp1X += 0.02;
      lAx += ss * 0.05 * ws - 0.02; rAx += -ss * 0.05 * ws - 0.02;
    } else if (moveRhythm === 'undead') {
      /* ═══ v5.6.9: 몬스터 undead(좀비·스켈레톤) — 비대칭 절뚝거림 유지 (왼다리 끌기 · 상체 흔들) ═══ */
      const su = Math.sin(ph);
      const A = (0.26 + 0.10 * runK) * ws;
      lUx = -su * A * 0.62; rUx = su * A;
      lLx += (0.05 + 0.34 * Math.max(0, -Math.cos(ph))) * ws;
      rLx += (0.05 + 0.46 * Math.max(0, Math.cos(ph))) * ws;
      lFoot = -(lUx + lLx) * 0.40; rFoot = -(rUx + rLx) * 0.46;
      hipsY += Math.abs(Math.cos(ph)) * 0.006 * ws - 0.012 * ws;
      hipsRy += su * 0.04 * ws; hipsRz += su * 0.07 * ws; hipsRx = 0.05;
      spY += -su * 0.04 * ws; spZ += -su * 0.06 * ws; spX += 0.09;
      lAx += su * 0.07 * ws; rAx += -su * 0.07 * ws;
    } else {
      /* ═══ v5.6.9: 몬스터 beast(고블린·코볼트·구울) — 낮게 웅크린 빠른 질주 (잔발 · 상체 푹 숙임 · 팔 뒤로 낮게) ═══ */
      const sf = Math.sin(ph);
      const A = (0.42 + 0.24 * runK) * ws;
      lUx = -sf * A; rUx = sf * A;
      lLx += (0.08 + 0.54 * Math.max(0, -Math.cos(ph))) * ws;
      rLx += (0.08 + 0.54 * Math.max(0, Math.cos(ph))) * ws;
      lFoot = -(lUx + lLx) * 0.5; rFoot = -(rUx + rLx) * 0.5;
      hipsY += Math.abs(Math.cos(ph)) * 0.010 * ws - 0.034 * ws;
      hipsRy += sf * 0.07 * ws; hipsRx = 0.11;
      spY += -sf * 0.05 * ws; spX += 0.20 + 0.04 * runK; sp1X += 0.08; nkX += -0.10; hdX += -0.10;
      lAx += sf * 0.10 * ws + 0.18; rAx += -sf * 0.10 * ws + 0.18;
    }
  }""")

# ══════ A-2. ALLY_CARRY — 5직업 국룰 무기 휴대 폼 (이동 중 팔·무기 고정 + 미세 호흡) ══════
rep("""/* v4.6: 전투 필드(battle) 시각 스케일 — 감상(closeup)·비교(compare)는 기존 1.0× 그대로 */""",
"""/* ═══ v5.6.9 (#61285 · #61331 · #61336 · #61341): 아군 5직업 «상용 국룰 무기 휴대 폼» (0 크레딧 · 절차적 본 회전) ═══
   · melee/saint(대검·태도): 오른손 칼자루 + 칼끝 등 뒤 아래 대각선 «축 끌듯» 고정 (클라우드/가렌 런)
   · lancer(장창): 우측 옆구리~대각선 위 밀착 휴대
   · seiren(쌍단검/암살): 양손 낮게 뒤로 젖힌 역수 닌자 런 + 상체 살짝 전경
   · archer(장궁): 왼손 가슴 앞~측면 고정 · 오른팔 균형
   · mage(지팡이): 오른손 중간 파지 · 앞 대각선 위 안정 휴대
   공통: 무기 든 팔은 흔들지 않는다 — 고정 각도 + 미세 호흡(±0.03 rad ≤ 0.07 rad) 만 */
const ALLY_CARRY = {
  melee:  { rShX: 0.06, rShZ: -0.02, rAx: 0.62, rAy: 0, rAz: 0.12, rFx: -0.30, rFz: 0, rHx: 0.35, rHz: 0.10,
            lShX: 0.0, lShZ: 0.02, lAx: 0.10, lAy: 0, lAz: -0.58, lFx: -0.40, lFz: 0, lHx: -0.05, lHz: 0,
            spX: 0.03, spY: -0.05 },
  saint:  { rShX: 0.06, rShZ: -0.02, rAx: 0.66, rAy: 0, rAz: 0.10, rFx: -0.26, rFz: 0, rHx: 0.38, rHz: 0.10,
            lShX: 0.0, lShZ: 0.02, lAx: 0.12, lAy: 0, lAz: -0.56, lFx: -0.42, lFz: 0, lHx: -0.05, lHz: 0,
            spX: 0.03, spY: -0.05 },
  lancer: { rShX: 0.02, rShZ: -0.02, rAx: 0.30, rAy: 0, rAz: 0.45, rFx: -1.00, rFz: 0, rHx: 0.30, rHz: 0,
            lShX: 0.0, lShZ: 0.02, lAx: 0.06, lAy: 0, lAz: -0.62, lFx: -0.36, lFz: 0, lHx: -0.04, lHz: 0,
            spX: 0.025, spY: -0.03 },
  seiren: { rShX: 0.04, rShZ: -0.03, rAx: 0.52, rAy: 0, rAz: 0.20, rFx: -0.34, rFz: 0, rHx: 0.18, rHz: -0.25,
            lShX: 0.04, lShZ: 0.03, lAx: 0.52, lAy: 0, lAz: -0.20, lFx: -0.34, lFz: 0, lHx: 0.18, lHz: 0.25,
            spX: 0.10, spY: 0.03 },
  archer: { lShX: 0.02, lShZ: 0.03, lAx: -0.34, lAy: 0, lAz: 0.16, lFx: -1.15, lFz: 0, lHx: -0.10, lHz: 0.15,
            rShX: 0.0, rShZ: -0.02, rAx: 0.16, rAy: 0, rAz: 0.60, rFx: -0.42, rFz: 0, rHx: 0.05, rHz: 0,
            spX: 0.02, spY: 0.04 },
  mage:   { rShX: 0.02, rShZ: -0.02, rAx: -0.42, rAy: 0, rAz: 0.44, rFx: -0.82, rFz: 0, rHx: -0.18, rHz: 0.05,
            lShX: 0.0, lShZ: 0.02, lAx: 0.06, lAy: 0, lAz: -0.60, lFx: -0.42, lFz: 0, lHx: -0.04, lHz: 0,
            spX: 0.02, spY: 0.02 },
};
const ARM_SWING_MAX_RAD = 0.07;   // v5.6.9: 이동 중 팔 흔들림 상한 ≤ 4° (미세 호흡만)
/* v4.6: 전투 필드(battle) 시각 스케일 — 감상(closeup)·비교(compare)는 기존 1.0× 그대로 */""")

# ALLY_CARRY 적용 — 스타일 분기 끝(자연 Idle 블록 앞)에 삽입
rep("""  /* v5.6.5 (2518) — «자연 Idle»: A-pose·전투 대기 오프셋 대신 팔을 몸 옆에 내리고 미세 호흡 (공격 중 미적용)""",
"""  /* ═══ v5.6.9: 아군 이동 중 «무기 휴대 고정» — 팔 각도 고정 + 미세 호흡(±0.03 rad) 만 ═══ */
  if (moving && moveRhythm === 'ally' && !(w > 0 || k > 0)) {
    const C = ALLY_CARRY[style] || ALLY_CARRY.melee;
    const brA = Math.sin(t * 1.45) * 0.030, brB = Math.sin(t * 1.45 + 0.8) * 0.022;
    lShX = C.lShX || 0; lShZ = C.lShZ || 0; rShX = C.rShX || 0; rShZ = C.rShZ || 0;
    lAx = C.lAx + brA; lAy = C.lAy || 0; lAz = C.lAz; lFx = C.lFx + brB; lFz = C.lFz || 0; lHx = C.lHx || 0; lHz = C.lHz || 0;
    rAx = C.rAx - brA; rAy = C.rAy || 0; rAz = C.rAz; rFx = C.rFx - brB; rFz = C.rFz || 0; rHx = C.rHx || 0; rHz = C.rHz || 0;
    if (C.spX != null) spX += C.spX; if (C.spY != null) spY += C.spY;
  }

  /* v5.6.5 (2518) — «자연 Idle»: A-pose·전투 대기 오프셋 대신 팔을 몸 옆에 내리고 미세 호흡 (공격 중 미적용)""")

# ══════ B. 아군 공격 «오뚜기» 제거 — spX/spZ/hipsRx 축소 ══════
# melee
rep("        spX += -0.10 * w + 0.24 * k; spZ += 0.14 * w - 0.22 * k;\n        hipsRy += (-0.22 * w + 0.40 * k); hipsRx += -0.03 * w + 0.08 * k;",
    "        spX += -0.045 * w + 0.11 * k; spZ += 0.05 * w - 0.085 * k;\n        hipsRy += (-0.22 * w + 0.40 * k); hipsRx += -0.012 * w + 0.03 * k;")
rep("        spX += 0.22 * w - 0.04 * k; spZ += -0.14 * w + 0.22 * k;\n        hipsRy += (0.24 * w - 0.40 * k); hipsRx += 0.05 * w - 0.02 * k;",
    "        spX += 0.10 * w - 0.02 * k; spZ += -0.05 * w + 0.085 * k;\n        hipsRy += (0.24 * w - 0.40 * k); hipsRx += 0.018 * w - 0.008 * k;")
rep("        spX += -0.26 * w + 0.48 * k; spZ += 0.16 * w - 0.20 * k;\n        hipsRy += (-0.20 * w + 0.42 * k); hipsRx += -0.05 * w + 0.12 * k;",
    "        spX += -0.105 * w + 0.185 * k; spZ += 0.06 * w - 0.08 * k;\n        hipsRy += (-0.20 * w + 0.42 * k); hipsRx += -0.018 * w + 0.035 * k;")
rep("    spX = clamp(spX, -0.30, 0.56); spZ = clamp(spZ, -0.32, 0.32);",
    "    spX = clamp(spX, -0.21, 0.21); spZ = clamp(spZ, -0.12, 0.12);")
# mage
rep("        spY += (-0.24 * w + 0.48 * k); sp1Y += (-0.10 * w + 0.18 * k); spX += -0.14 * w + 0.26 * k;",
    "        spY += (-0.24 * w + 0.48 * k); sp1Y += (-0.10 * w + 0.18 * k); spX += -0.055 * w + 0.10 * k;")
rep("        spY += (0.26 * w - 0.50 * k); sp1Y += 0.10 * w - 0.18 * k; spX += -0.12 * w + 0.24 * k;",
    "        spY += (0.26 * w - 0.50 * k); sp1Y += 0.10 * w - 0.18 * k; spX += -0.05 * w + 0.095 * k;")
rep("        spX += -0.34 * w + 0.46 * k; sp1X += -0.14 * w + 0.18 * k; sp2X += -0.08 * w + 0.10 * k;\n        spY += -0.14 * w + 0.12 * k; hipsRy += -0.08 * w + 0.08 * k; hipsRx += -0.04 * w + 0.12 * k;",
    "        spX += -0.13 * w + 0.18 * k; sp1X += -0.05 * w + 0.07 * k; sp2X += -0.03 * w + 0.04 * k;\n        spY += -0.14 * w + 0.12 * k; hipsRy += -0.08 * w + 0.08 * k; hipsRx += -0.016 * w + 0.035 * k;")
rep("    spX = clamp(spX, -0.40, 0.52); spY = clamp(spY, -0.30, 0.30);",
    "    spX = clamp(spX, -0.21, 0.21); spZ = clamp(spZ, -0.12, 0.12); spY = clamp(spY, -0.30, 0.30);")
# archer
rep("      spX += -0.08 * draw + 0.06 * rel - 0.06 * aim; hipsRy += 0.16 * draw - 0.14 * rel - 0.06 * aim;",
    "      spX += -0.03 * draw + 0.025 * rel - 0.025 * aim; hipsRy += 0.16 * draw - 0.14 * rel - 0.06 * aim;")
rep("    spX = clamp(spX, -0.28, 0.28); spY = clamp(spY, -0.40, 0.44); spZ = clamp(spZ, -0.16, 0.16);",
    "    spX = clamp(spX, -0.21, 0.21); spY = clamp(spY, -0.40, 0.44); spZ = clamp(spZ, -0.12, 0.12);")
# lancer
rep("        spX += 0.08 * w + 0.28 * k; spZ += -0.10 * w + 0.16 * k;\n        hipsRy += 0.26 * w - 0.42 * k; hipsRx += 0.03 * w + 0.08 * k;",
    "        spX += 0.035 * w + 0.11 * k; spZ += -0.04 * w + 0.06 * k;\n        hipsRy += 0.26 * w - 0.42 * k; hipsRx += 0.012 * w + 0.03 * k;")
rep("        spX += 0.12 * w + 0.32 * k; spZ += -0.12 * w + 0.14 * k;\n        hipsRy += -0.18 * w + 0.24 * k; hipsRx += 0.05 * w + 0.12 * k;",
    "        spX += 0.05 * w + 0.125 * k; spZ += -0.045 * w + 0.055 * k;\n        hipsRy += -0.18 * w + 0.24 * k; hipsRx += 0.016 * w + 0.035 * k;")
rep("        spX += 0.10 * w + 0.26 * k; spZ += -0.10 * w + 0.12 * k;\n        hipsRy += -0.16 * w + 0.20 * k; hipsRx += 0.05 * w + 0.10 * k;",
    "        spX += 0.04 * w + 0.10 * k; spZ += -0.04 * w + 0.045 * k;\n        hipsRy += -0.16 * w + 0.20 * k; hipsRx += 0.016 * w + 0.03 * k;")
rep("    spX = clamp(spX, -0.24, 0.46); spY = clamp(spY, -0.50, 0.56); spZ = clamp(spZ, -0.20, 0.22);",
    "    spX = clamp(spX, -0.21, 0.21); spY = clamp(spY, -0.50, 0.56); spZ = clamp(spZ, -0.12, 0.12);")
# seiren
rep("        spX += -0.10 * w + 0.24 * k; sp1X += -0.04 * w + 0.09 * k; sp2X += -0.03 * w + 0.06 * k;\n        spZ += 0.12 * w - 0.24 * k;",
    "        spX += -0.04 * w + 0.095 * k; sp1X += -0.015 * w + 0.035 * k; sp2X += -0.01 * w + 0.022 * k;\n        spZ += 0.045 * w - 0.085 * k;")
rep("hipsRy += 0.20 * w - 0.36 * k; hipsRz += -0.05 * w + 0.10 * k;",
    "hipsRy += 0.20 * w - 0.36 * k; hipsRz += -0.02 * w + 0.03 * k;")
rep("        spX += -0.10 * w + 0.24 * k; sp1X += -0.04 * w + 0.09 * k; sp2X += -0.03 * w + 0.06 * k;\n        spZ += -0.12 * w + 0.24 * k;",
    "        spX += -0.04 * w + 0.095 * k; sp1X += -0.015 * w + 0.035 * k; sp2X += -0.01 * w + 0.022 * k;\n        spZ += -0.045 * w + 0.085 * k;")
rep("hipsRy += -0.20 * w + 0.36 * k; hipsRz += 0.05 * w - 0.10 * k;",
    "hipsRy += -0.20 * w + 0.36 * k; hipsRz += 0.02 * w - 0.03 * k;")
rep("        spX += -0.26 * w + 0.50 * k; sp1X += -0.11 * w + 0.20 * k; sp2X += -0.07 * w + 0.13 * k;\n        spZ += 0.20 * w - 0.32 * k; hipsRx += -0.06 * w + 0.12 * k;",
    "        spX += -0.10 * w + 0.185 * k; sp1X += -0.04 * w + 0.07 * k; sp2X += -0.025 * w + 0.045 * k;\n        spZ += 0.06 * w - 0.09 * k; hipsRx += -0.02 * w + 0.035 * k;")
rep("hipsRy += -0.26 * w + 0.46 * k; hipsRz += 0.10 * w - 0.14 * k;",
    "hipsRy += -0.26 * w + 0.46 * k; hipsRz += 0.02 * w - 0.03 * k;")
rep("    spX = clamp(spX, -0.34, 0.54); spY = clamp(spY, -0.52, 0.60); spZ = clamp(spZ, -0.36, 0.36);\n    sp1Y = clamp(sp1Y, -0.24, 0.26); sp2Y = clamp(sp2Y, -0.14, 0.16);\n    hipsRy = clamp(hipsRy, -0.44, 0.46);",
    "    spX = clamp(spX, -0.21, 0.21); spY = clamp(spY, -0.52, 0.60); spZ = clamp(spZ, -0.12, 0.12);\n    sp1Y = clamp(sp1Y, -0.24, 0.26); sp2Y = clamp(sp2Y, -0.14, 0.16);\n    hipsRy = clamp(hipsRy, -0.44, 0.46); hipsRz = clamp(hipsRz, -0.05, 0.05);")
# saint
rep("        spZ += 0.10 * w - 0.14 * k; spX += -0.10 * w + 0.28 * k; sp1X += -0.04 * w + 0.10 * k; sp2X += -0.03 * w + 0.06 * k;\n        hipsRx += -0.03 * w + 0.08 * k;",
    "        spZ += 0.04 * w - 0.05 * k; spX += -0.04 * w + 0.10 * k; sp1X += -0.015 * w + 0.035 * k; sp2X += -0.01 * w + 0.022 * k;\n        hipsRx += -0.012 * w + 0.025 * k;")
rep("        spZ += -0.10 * w + 0.14 * k; spX += 0.22 * w - 0.04 * k; sp1X += 0.08 * w - 0.02 * k; sp2X += 0.05 * w - 0.01 * k;\n        hipsRx += 0.05 * w - 0.02 * k;",
    "        spZ += -0.04 * w + 0.05 * k; spX += 0.09 * w - 0.02 * k; sp1X += 0.03 * w - 0.008 * k; sp2X += 0.02 * w - 0.005 * k;\n        hipsRx += 0.015 * w - 0.008 * k;")
rep("        spZ += 0.08 * w - 0.12 * k; spX += -0.28 * w + 0.50 * k; sp1X += -0.12 * w + 0.20 * k; sp2X += -0.07 * w + 0.12 * k;\n        hipsRx += -0.05 * w + 0.12 * k;",
    "        spZ += 0.03 * w - 0.04 * k; spX += -0.105 * w + 0.185 * k; sp1X += -0.04 * w + 0.065 * k; sp2X += -0.025 * w + 0.04 * k;\n        hipsRx += -0.018 * w + 0.035 * k;")
rep("    spX = clamp(spX, -0.32, 0.58); spY = clamp(spY, -0.62, 0.66); sp1Y = clamp(sp1Y, -0.28, 0.30); sp2Y = clamp(sp2Y, -0.16, 0.18);",
    "    spX = clamp(spX, -0.21, 0.21); spY = clamp(spY, -0.62, 0.66); spZ = clamp(spZ, -0.12, 0.12); sp1Y = clamp(sp1Y, -0.28, 0.30); sp2Y = clamp(sp2Y, -0.16, 0.18);")

# ══════ B-2. 파워 부스트 블록 정리 (5045) — spX/spZ/hipsRx 중복 가산 제거 + spY·팔·손목 스냅 강화 ══════
rep("""  /* ═══ v5.6 (#56073 · #56076) «온 힘을 다해 휘두르는» 스윙 부스트 — 근접 4계열(기사·세이렌·검성·창병) ═══
     · 깊은 예비(w): 상체를 뒤로 과감히 젖히고 어깨를 감아 무릎 굽힘(웅크림·Hips dip)으로 에너지 응축
     · 폭발적 후려침(k): Spine 비틀림 ±35~45°(0.61~0.79rad) · 상체를 앞으로 실어 후려침 · 오버슈트(k>1) 포함
     · 체중 실림: Hips dip + 앞으로 쏠림(hipsZ) — 발 미끄러짐 없는 짧은 전방 lunge 는 animateKarina 담당 */
  const _powStyle = (style === 'melee' || style === 'seiren' || style === 'saint' || style === 'lancer');
  if (_powStyle && (w > 0.001 || k > 0.001)) {
    const W = clamp(w, 0, 1.15), K = clamp(k, 0, 1.15);
    const over = Math.max(0, K - 1) * 10;   // 오버슈트 구간(0→1) — 후려침 끝 가속 여운
    /* ① 상체 비틀림(Spine Y) 진폭 확대 → ±35~45° */
    spY = clamp(spY * (1 + 0.42 * W + 0.20 * over), -0.66, 0.68);
    sp1Y = clamp(sp1Y * (1 + 0.36 * W + 0.16 * over), -0.30, 0.32);
    sp2Y = clamp(sp2Y * (1 + 0.30 * W + 0.14 * over), -0.18, 0.20);
    hipsRy = clamp(hipsRy * 1.32, -0.58, 0.60);
    hdY = clamp(hdY * 1.16, -0.52, 0.52);
    /* ② 상체 젖힘(예비) → 앞으로 실어 후려침(타격) + 옆 기울기 확대(방향 유지) */
    spX += -0.11 * W + 0.13 * K; sp1X += -0.05 * W + 0.06 * K; sp2X += -0.03 * W + 0.04 * K;
    spZ += (spZ >= 0 ? 1 : -1) * (0.10 * W + 0.08 * K);
    /* ③ 어깨 감기 + 어깨→팔→손목 무기 궤적 강화 (오버슈트 포함 · v5.6.4 손목 스냅 추가) */
    rShX += 0.10 * W + 0.06 * over; lShX += 0.08 * W + 0.04 * over;
    rShZ += -0.05 * W + 0.07 * K; lShZ += 0.05 * W - 0.05 * K;
    rFx += -0.30 * W + 0.24 * K; lFx += -0.26 * W + 0.20 * K;
    rHx += 0.14 * W + 0.10 * K; lHx += 0.12 * W + 0.08 * K;
    rHz += 0.12 * K; lHz += -0.10 * K;
    /* ④ 무릎 굽힘 웅크림(예비) + 착지 받침 — Hips dip 으로 체중 실림, 발목 역보정으로 발 붙임 */
    const crouch = 0.62 * W + 0.35 * over;
    lUx -= 0.30 * crouch; lLx += 0.56 * crouch; lFoot -= 0.26 * crouch;
    rUx += 0.08 * crouch; rLx += 0.34 * crouch; rFoot -= 0.40 * crouch;
    hipsY -= 0.052 * crouch;
    hipsZ += 0.030 * K;
    /* ⑤ 최종 안전 클램프 — 망토/치마 관통 0 유지 (세이렌 허벅지 완화 한도 유지) */
    spX = clamp(spX, -0.36, 0.62); spY = clamp(spY, -0.66, 0.68); spZ = clamp(spZ, -0.38, 0.38);
    sp1Y = clamp(sp1Y, -0.30, 0.32); sp2Y = clamp(sp2Y, -0.18, 0.20);
    hipsRy = clamp(hipsRy, -0.58, 0.60); hipsRx = clamp(hipsRx, -0.20, 0.26); hipsY = Math.max(-0.17, hipsY);
    rAx = clamp(rAx, -2.20, 0.98); lAx = clamp(lAx, -2.20, 0.98);
    rAz = clamp(rAz, -1.24, 0.72); lAz = clamp(lAz, -0.72, 1.24);
    rFx = clamp(rFx, -1.50, 0.82); lFx = clamp(lFx, -1.50, 0.82);
    rShZ = clamp(rShZ, -0.24, 0.24); lShZ = clamp(lShZ, -0.22, 0.22);
    rHx = clamp(rHx, -0.52, 0.60); lHx = clamp(lHx, -0.52, 0.58); rHz = clamp(rHz, -0.34, 0.34); lHz = clamp(lHz, -0.34, 0.34);
    if (style === 'seiren') { lUx = clamp(lUx, -0.36, 0.34); rUx = clamp(rUx, -0.34, 0.36); lLx = clamp(lLx, 0, 0.54); rLx = clamp(rLx, 0, 0.54); }
    else { lUx = clamp(lUx, -0.98, 0.62); rUx = clamp(rUx, -0.54, 0.60); lLx = clamp(lLx, 0, 1.08); rLx = clamp(rLx, 0, 0.92); }
  }""",
"""  /* ═══ v5.6.9 «오뚜기» 제거 — 근접 4계열(기사·세이렌·검성·창병) 스윙 부스트 정리 ═══
     · (구) 상체 앞뒤 젖힘 spX · 좌우 기울임 spZ · 골반 hipsRx 중복 가산은 폐지 (오뚜기 원인)
     · (신) 하체 접지 + 허리 수평 회전(spY) 확대 + 어깨→팔→손목 스냅 강화 + 예비→폭발 완급(envWind/envStrike) */
  const _powStyle = (style === 'melee' || style === 'seiren' || style === 'saint' || style === 'lancer');
  if (_powStyle && (w > 0.001 || k > 0.001)) {
    const W = clamp(w, 0, 1.15), K = clamp(k, 0, 1.15);
    const over = Math.max(0, K - 1) * 10;   // 오버슈트 구간(0→1) — 후려침 끝 가속 여운
    /* ① 허리 수평 회전(Spine Y) — 콤보 실루엣의 주역: ±42~45° + 오버슈트 여운 */
    spY = clamp(spY * (1 + 0.52 * W + 0.24 * over), -0.74, 0.76);
    sp1Y = clamp(sp1Y * (1 + 0.44 * W + 0.20 * over), -0.34, 0.36);
    sp2Y = clamp(sp2Y * (1 + 0.36 * W + 0.16 * over), -0.20, 0.22);
    hipsRy = clamp(hipsRy * 1.36, -0.62, 0.64);
    hdY = clamp(hdY * 1.20, -0.54, 0.54);
    /* ② 어깨 감기 + 어깨→팔→손목 스냅 강화 (오버슈트 포함) — 무기 궤적은 여기서 만든다 */
    rShX += 0.12 * W + 0.08 * over; lShX += 0.10 * W + 0.05 * over;
    rShZ += -0.06 * W + 0.08 * K; lShZ += 0.06 * W - 0.06 * K;
    rFx += -0.34 * W + 0.30 * K; lFx += -0.30 * W + 0.25 * K;
    rHx += 0.18 * W + 0.14 * K; lHx += 0.15 * W + 0.11 * K;
    rHz += 0.20 * K; lHz += -0.18 * K;
    /* ③ 하체 접지 — 예비(웅크림) → 타격(다리로 땅을 박고 버팀): Hips dip 축소 + 발목 역보정으로 발 붙임 */
    const crouch = 0.48 * W + 0.28 * over;
    lUx -= 0.24 * crouch; lLx += 0.46 * crouch; lFoot -= 0.22 * crouch;
    rUx += 0.06 * crouch; rLx += 0.28 * crouch; rFoot -= 0.34 * crouch;
    hipsY -= 0.036 * crouch;
    hipsZ += 0.024 * K;
    /* ④ 최종 안전 클램프 — 상체 숙임/기울임 ≤0.21/0.12 rad · 골반 기울임 ≤0.05 rad · 망토/치마 관통 0 유지 */
    spX = clamp(spX, -0.21, 0.21); spY = clamp(spY, -0.74, 0.76); spZ = clamp(spZ, -0.12, 0.12);
    sp1X = clamp(sp1X, -0.14, 0.14); sp2X = clamp(sp2X, -0.10, 0.10);
    sp1Y = clamp(sp1Y, -0.34, 0.36); sp2Y = clamp(sp2Y, -0.20, 0.22);
    hipsRy = clamp(hipsRy, -0.62, 0.64); hipsRx = clamp(hipsRx, -0.05, 0.05); hipsRz = clamp(hipsRz, -0.05, 0.05); hipsY = Math.max(-0.17, hipsY);
    rAx = clamp(rAx, -2.20, 0.98); lAx = clamp(lAx, -2.20, 0.98);
    rAz = clamp(rAz, -1.24, 0.72); lAz = clamp(lAz, -0.72, 1.24);
    rFx = clamp(rFx, -1.50, 0.82); lFx = clamp(lFx, -1.50, 0.82);
    rShZ = clamp(rShZ, -0.24, 0.24); lShZ = clamp(lShZ, -0.28, 0.28);
    rHx = clamp(rHx, -0.52, 0.60); lHx = clamp(lHx, -0.52, 0.58); rHz = clamp(rHz, -0.38, 0.38); lHz = clamp(lHz, -0.38, 0.38);
    if (style === 'seiren') { lUx = clamp(lUx, -0.36, 0.34); rUx = clamp(rUx, -0.34, 0.36); lLx = clamp(lLx, 0, 0.54); rLx = clamp(rLx, 0, 0.54); }
    else { lUx = clamp(lUx, -0.98, 0.62); rUx = clamp(rUx, -0.54, 0.60); lLx = clamp(lLx, 0, 1.08); rLx = clamp(rLx, 0, 0.92); }
  }
  /* ═══ v5.6.9 «오뚜기» 제거 최종 보증 — 아군 공격 중 상체 앞뒤 숙임 ≤0.21 rad(12°) · 좌우 기울임 ≤0.12 rad(7°) · 골반 Rx/Rz ≤0.05 rad ═══ */
  if (allyTeam && isAllyStyle && (w > 0.001 || k > 0.001)) {
    spX = clamp(spX, -0.21, 0.21); spZ = clamp(spZ, -0.12, 0.12);
    sp1X = clamp(sp1X, -0.14, 0.14); sp2X = clamp(sp2X, -0.10, 0.10);
    hipsRx = clamp(hipsRx, -0.05, 0.05); hipsRz = clamp(hipsRz, -0.05, 0.05);
  }""")

io.open(P, 'w', encoding='utf-8').write(s)
print('MOTION PATCH 569 OK · replacements', n)
