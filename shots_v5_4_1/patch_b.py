#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 패치 B — 3단 콤보 평타 리듬 + 3D 슬래시 아크 + 타격감(플래시·반동·히트스톱·흔들림) + 몬스터/캐릭터 타격감 + 세이렌 템포."""
import io

IDX = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(IDX, encoding='utf-8').read()


def rep(old, new, tag=''):
    global s
    n = s.count(old)
    assert n == 1, 'COUNT %d: %s' % (n, tag or old[:70])
    s = s.replace(old, new)
    print('ok', tag or old[:50])


# ── B1. poseKarina 시그니처 + combo 파라미터 ─────────────────────
rep("""function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run) {
  const runK = clamp(run == null ? 0 : run, 0, 1);""",
    """function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo) {
  const runK = clamp(run == null ? 0 : run, 0, 1);
  const cb = combo | 0;   // v5.4.1: 3단 콤보 단계 (0=1타 · 1=2타 · 2=3타 강타)""", tag='poseKarina signature')

# ── B2. melee 3단 콤보 포즈 ─────────────────────────────────────
rep("""  if (style === 'melee') {
    if (w > 0 || k > 0) {
      spY += -0.10 * w + 0.15 * k; sp1Y += -0.04 * w + 0.06 * k; sp2Y += -0.03 * w + 0.04 * k;
      spX += -0.06 * w + 0.14 * k; sp1X += -0.03 * w + 0.05 * k;
      hipsRy += -0.06 * w + 0.07 * k; hipsRx += -0.02 * w + 0.04 * k; hipsY += -0.018 * k;
      rShZ += -0.08 * w + 0.08 * k;
      rAx += 0.48 * w - 0.60 * k; rAz += -0.36 * w + 0.10 * k;
      rFx += -0.30 * w - 0.18 * k; rHx += 0.22 * k - 0.10 * w;
      lAx += -0.18 * w + 0.20 * k; lAz += 0.10 * w + 0.14 * k; lFx += -0.12 * k;
      hdY += 0.14 * w - 0.20 * k; hdX += -0.04 * w + 0.04 * k;
      lUx += -0.10 * k; rUx += 0.07 * k; lLx += 0.16 * k; rLx += 0.12 * k;
    }
    // 본 회전 각도 상한 클램핑 (#42868 — 망토/허벅지 관통 0%)
    spY = clamp(spY, -0.14, 0.22); sp1Y = clamp(sp1Y, -0.07, 0.09); sp2Y = clamp(sp2Y, -0.05, 0.06);
    spX = clamp(spX, -0.10, 0.20); rAx = clamp(rAx, -0.72, 0.60); rAz = clamp(rAz, -0.48, 0.24);
    rShZ = clamp(rShZ, -0.14, 0.14); lAx = clamp(lAx, -0.30, 0.28); lAz = clamp(lAz, -0.16, 0.34);""",
    """  if (style === 'melee') {
    if (w > 0 || k > 0) {
      /* v5.4.1: 3단 콤보 리듬 — 1타 오른 대각 베기 / 2타 왼 역베기(좌우 반전) / 3타 앞으로 파고들며 큰 내려찍기 */
      const mir = cb === 1 ? -1 : 1, pw = cb === 2 ? 1.42 : 1.0;
      spY += (-0.10 * w + 0.15 * k) * mir * pw; sp1Y += (-0.04 * w + 0.06 * k) * mir * pw; sp2Y += (-0.03 * w + 0.04 * k) * mir * pw;
      spX += -0.06 * w * pw + (cb === 2 ? 0.32 : 0.16) * k * pw; sp1X += -0.03 * w + 0.07 * k * pw;
      hipsRy += (-0.06 * w + 0.09 * k) * mir * pw; hipsRx += -0.02 * w + 0.05 * k; hipsY += -0.018 * k * pw;
      rShZ += (-0.08 * w + 0.08 * k) * mir;
      if (cb === 1) {
        lAx += 0.48 * w - 0.74 * k; lAz += 0.36 * w - 0.12 * k; lFx += -0.30 * w - 0.20 * k; lHx += 0.22 * k - 0.10 * w;
        rAx += -0.18 * w + 0.22 * k; rAz += -0.10 * w - 0.14 * k; rFx += -0.12 * k;
      } else {
        rAx += 0.48 * w - 0.68 * k * (cb === 2 ? 1.14 : 1); rAz += -0.36 * w + 0.10 * k;
        rFx += -0.30 * w - 0.20 * k; rHx += 0.24 * k - 0.10 * w;
        lAx += -0.18 * w + 0.22 * k; lAz += 0.10 * w + 0.14 * k; lFx += -0.12 * k;
      }
      hdY += (0.14 * w - 0.22 * k) * mir; hdX += -0.04 * w + 0.05 * k;
      lUx += -0.10 * k - (cb === 2 ? 0.08 * w : 0); rUx += 0.07 * k; lLx += 0.16 * k; rLx += 0.12 * k;
    }
    // 본 회전 각도 상한 클램핑 (#42868 — 망토/허벅지 관통 0%) · v5.4.1 콤보 회전 폭 확대
    spY = clamp(spY, -0.30, 0.34); sp1Y = clamp(sp1Y, -0.14, 0.16); sp2Y = clamp(sp2Y, -0.08, 0.10);
    spX = clamp(spX, -0.14, 0.34); rAx = clamp(rAx, -1.15, 0.75); rAz = clamp(rAz, -0.75, 0.45);
    rShZ = clamp(rShZ, -0.18, 0.18); lAx = clamp(lAx, -1.15, 0.75); lAz = clamp(lAz, -0.45, 0.75);""", tag='melee combo')

# ── B3. seiren 3단 콤보 포즈 (전신 회전 + 팔 스윙 + 파고들기) ────
i0 = s.index("  } else if (style === 'seiren') {")
i1 = s.index("  } else if (style === 'saint') {", i0)
old_seiren = s[i0:i1]
new_seiren = """  } else if (style === 'seiren') {
    // 세이렌 — 물·마법 지휘 스탠스 + v5.4.1 쌍검 3단 콤보: 1타 오른 대각 → 2타 왼 역베기 → 3타 회전 내려찍기 (전신이 시원하게 들어간다)
    const wav = Math.sin(t * 1.25 + 0.3), wav2 = Math.sin(t * 1.25 + 1.4);
    const st = moving ? 0.35 : 1;
    lAx += (-0.42 + 0.06 * wav) * st; rAx += (-0.42 - 0.06 * wav) * st;
    lAz += (0.36 + 0.08 * wav2) * st; rAz += (-0.36 - 0.08 * wav2) * st;
    lFx += (-0.62 - 0.08 * wav) * st; rFx += (-0.62 + 0.08 * wav) * st;
    lHx += -0.10 * st; rHx += -0.10 * st; lHz += 0.12 * st; rHz += -0.12 * st;
    spZ += 0.035 * wav * st; hipsRz += -0.016 * wav * st; spY += 0.03 * wav2 * st; hdZ += -0.025 * wav * st;
    if (w > 0 || k > 0) {
      if (cb === 0) {
        /* 1타 — 오른 대각 베기: 오른팔을 오른쪽 위로 크게 감고 몸을 비틀었다가(준비) → 왼쪽 아래로 전신을 쓸어내림 */
        spY += -0.34 * w + 0.50 * k; sp1Y += -0.14 * w + 0.21 * k; sp2Y += -0.08 * w + 0.13 * k;
        hipsRy += -0.20 * w + 0.32 * k; hipsRz += 0.06 * w - 0.10 * k;
        spX += -0.10 * w + 0.24 * k; sp1X += -0.04 * w + 0.09 * k; sp2X += -0.03 * w + 0.06 * k;
        spZ += 0.14 * w - 0.24 * k; hipsY += -0.010 * w - 0.030 * k;
        hdY += -0.20 * w + 0.28 * k; hdZ += 0.06 * w - 0.12 * k; hdX += -0.03 * w + 0.07 * k;
        rAx += 0.30 * w - 1.30 * k; rAz += -0.85 * w + 0.36 * k; rFx += -0.55 * w + 0.55 * k; rHx += 0.25 * k;
        lAx += 0.10 * w - 0.55 * k; lAz += 0.42 * w - 0.10 * k; lFx += -0.35 * w + 0.40 * k;
        lUx += -0.20 * w - 0.28 * k; rUx += 0.14 * w + 0.22 * k; lLx += 0.20 * w + 0.34 * k; rLx += 0.10 * w + 0.16 * k;
      } else if (cb === 1) {
        /* 2타 — 왼쪽 역베기: 왼팔을 왼쪽 뒤로 감았다가 → 오른쪽으로 크게 역회전하며 쓸어냄 */
        spY += 0.34 * w - 0.50 * k; sp1Y += 0.14 * w - 0.21 * k; sp2Y += 0.08 * w - 0.13 * k;
        hipsRy += 0.20 * w - 0.32 * k; hipsRz += -0.06 * w + 0.10 * k;
        spX += -0.10 * w + 0.22 * k; sp1X += -0.04 * w + 0.08 * k; sp2X += -0.03 * w + 0.05 * k;
        spZ += -0.14 * w + 0.24 * k; hipsY += -0.010 * w - 0.028 * k;
        hdY += 0.20 * w - 0.28 * k; hdZ += -0.06 * w + 0.12 * k; hdX += -0.03 * w + 0.07 * k;
        lAx += 0.30 * w - 1.30 * k; lAz += 0.85 * w - 0.36 * k; lFx += -0.55 * w + 0.55 * k; lHx += 0.25 * k;
        rAx += 0.10 * w - 0.55 * k; rAz += -0.42 * w + 0.10 * k; rFx += -0.35 * w + 0.40 * k;
        rUx += -0.20 * w - 0.28 * k; lUx += 0.14 * w + 0.22 * k; rLx += 0.20 * w + 0.34 * k; lLx += 0.10 * w + 0.16 * k;
      } else {
        /* 3타 — 회전 강타: 양팔을 크게 감아 돌리며 몸을 뒤로 젖혔다가 → 앞으로 파고들며 내려찍기 */
        spY += -0.32 * w + 0.58 * k; sp1Y += -0.13 * w + 0.27 * k; sp2Y += -0.07 * w + 0.16 * k;
        hipsRy += -0.18 * w + 0.38 * k; hipsRz += 0.08 * w - 0.12 * k;
        spX += -0.24 * w + 0.48 * k; sp1X += -0.10 * w + 0.19 * k; sp2X += -0.06 * w + 0.12 * k;
        spZ += 0.18 * w - 0.30 * k; hipsY += -0.030 * w - 0.052 * k; hipsRx += -0.05 * w + 0.10 * k;
        hdY += -0.15 * w + 0.30 * k; hdX += 0.10 * w - 0.18 * k;
        lAx += 0.30 * w - 1.58 * k; rAx += 0.30 * w - 1.58 * k;
        lAz += 0.55 * w - 0.30 * k; rAz += -0.55 * w + 0.30 * k;
        lFx += -0.45 * w + 0.50 * k; rFx += -0.45 * w + 0.50 * k;
        lHx += 0.25 * k; rHx += 0.25 * k;
        lUx += -0.18 * w - 0.26 * k; rUx += 0.12 * w + 0.20 * k; lLx += 0.22 * w + 0.38 * k; rLx += 0.12 * w + 0.28 * k;
      }
    }
    spX = clamp(spX, -0.30, 0.44); spY = clamp(spY, -0.46, 0.52); spZ = clamp(spZ, -0.34, 0.34);
    sp1Y = clamp(sp1Y, -0.20, 0.22); sp2Y = clamp(sp2Y, -0.12, 0.14);
    hipsRy = clamp(hipsRy, -0.36, 0.38);
    rAx = clamp(rAx, -1.72, 0.42); lAx = clamp(lAx, -1.72, 0.42);
    rAz = clamp(rAz, -1.12, 0.62); lAz = clamp(lAz, -0.62, 1.12);
    rFx = clamp(rFx, -1.35, 0.40); lFx = clamp(lFx, -1.35, 0.40);
    /* v5.0 세이렌 보정: 고관절/허벅지 회전 각도 완화 — 망토·치마가 위로 붕 뜨지 않게 (콤보 파고들기 반영) */
    lUx = clamp(lUx * 0.50, -0.24, 0.24); rUx = clamp(rUx * 0.50, -0.24, 0.24);
    lLx = clamp(lLx * 0.46, 0, 0.34); rLx = clamp(rLx * 0.46, 0, 0.34);
    lUz = clamp(lUz, -0.02, 0.08); rUz = clamp(rUz, -0.08, 0.02);
    lFoot *= 0.5; rFoot *= 0.5;
"""
s = s[:i0] + new_seiren + s[i1:]
print('ok seiren combo pose (%d -> %d chars)' % (len(old_seiren), len(new_seiren)))

# ── B4. makeAllyUnit: 세이렌 슬래시 아크 색 = 연보라 (다크 바이올렛/실버 톤) ──
rep("""  const v = makeVisualUnit(kind, base, x, z, yaw, { slashColor: kind === 'karina' ? 0x7dffe0 : G.hex });""",
    """  const v = makeVisualUnit(kind, base, x, z, yaw, { slashColor: kind === 'karina' ? 0x7dffe0 : (kind === 'seiren' ? 0xb084ff : G.hex) });""", tag='seiren slash color')

# ── B5. spawnSkillVfx seiren 색 ─────────────────────────────────
rep("""  else if (mc === 'seiren') { spawnSlashArc(cx, hitY, cz, 0x59d8ff, 1.75, -0.7, 0.42, 1); spawnSlashArc(cx, hitY + 0.05, cz, 0x9fe8ff, 1.35, 2.1, 0.36, -1); }""",
    """  else if (mc === 'seiren') { spawnSlashArc(cx, hitY, cz, 0x8b5cf6, 2.05, -0.7, 0.42, 1); spawnSlashArc(cx, hitY + 0.05, cz, 0xd9d6f2, 1.60, 2.1, 0.36, -1); }""", tag='spawnSkillVfx seiren violet/silver')

# ── B6. triggerAllyAttack: 3단 콤보 + 애니 길이 축소 ─────────────
rep("""  u.attackT = 0; u.attackDur = u.isLeader ? 0.72 : 0.62;   // v5.0 공격 애니메이션 길이
  u.swingDir = u.isLeader ? 1 : (Math.random() < 0.5 ? 1 : -1);
  u.target = target; u.hitDone = false; u.castFx = false;
  u.slash.visible = true; u.slash.material.opacity = 0;
}""",
    """  /* v5.4.1: 3단 콤보 평타 리듬 — 스킬이 아닌 평타가 이어지면 1타→2타→3타(강타 ×1.25) */
  const isRangedCast = motionClassOf(c.key) === 'mage';
  const cb = (!u.castSkill && !isRangedCast) ? ((u.comboT > 0 && u.comboStep != null) ? ((u.comboStep + 1) % 3) : 0) : 0;
  u.comboStep = cb; u.comboT = u.castSkill ? 0 : 2.6;
  const baseDur = u.isLeader ? 0.54 : 0.52;
  u.attackT = 0; u.attackDur = +(baseDur * (cb === 2 ? 1.22 : 1.0)).toFixed(3);   // v5.4.1 공격 애니메이션 길이(선·후딜 축소)
  u.swingDir = isRangedCast ? (Math.random() < 0.5 ? 1 : -1) : (cb === 1 ? -1 : 1);
  u.target = target; u.hitDone = false; u.castFx = false;
  u.slash.visible = true; u.slash.material.opacity = 0;
  state.allySwings = (state.allySwings || 0) + 1;
  if (!u.castSkill && !isRangedCast) state['combo' + cb] = (state['combo' + cb] || 0) + 1;
}""", tag='triggerAllyAttack combo')

# ── B7. allyAtkDelay: 세이렌 리더 템포 0.86× ─────────────────────
rep("""function allyAtkDelay(u) {
  const c = u.comp; const d = c.delay;
  const aw = isAwakened(u) ? 1.15 : 1;
  /* v5.4: 초록물약 공속 +33% — 하한 0.45초 */
  return +Math.max(0.45, d / aw / greenMul()).toFixed(3);
}""",
    """function allyAtkDelay(u) {
  const c = u.comp; const d = c.delay;
  const aw = isAwakened(u) ? 1.15 : 1;
  /* v5.4.1: 세이렌 리더 평타 템포 — 공백 축소(0.86×) */
  const lmul = (u.isLeader && c.key === 'seiren') ? 0.86 : 1;
  /* v5.4: 초록물약 공속 +33% — 하한 0.45초 */
  return +Math.max(0.45, d * lmul / aw / greenMul()).toFixed(3);
}""", tag='allyAtkDelay seiren tempo')

# ── B8. dealAllyHit: 3타 ×1.25 + 타격감 3종 + 슬래시 아크 ────────
rep("""  let dmgBase = isSkill ? c.skillPow * (dmgScale || 1) : c.atk;
  if (aw) dmgBase *= 1.2;""",
    """  let dmgBase = isSkill ? c.skillPow * (dmgScale || 1) : c.atk;
  if (aw) dmgBase *= 1.2;
  if (!isSkill && u.comboStep === 2) dmgBase *= 1.25;   // v5.4.1 3타 강타 ×1.25""", tag='combo3 dmg')

rep("""  // v4.5 필드 손맛: 타격 순간 짧은 넉백·경직 + 크리티컬 카메라 미세 흔들림
  {
    const kbdx = e.x - u.x, kbdz = e.z - u.z, kbd = Math.hypot(kbdx, kbdz) || 1;
    const isBoss = !!(e.enemyDef && e.enemyDef.boss);
    const kbsp = isBoss ? 0.5 : (isSkill ? 3.0 : 1.9);
    e.kbvx = kbdx / kbd * kbsp; e.kbvz = kbdz / kbd * kbsp;
    e.kbT = isBoss ? 0.04 : (isSkill ? 0.11 : 0.09);
    if (isCrit) { state.shakeT = Math.max(state.shakeT || 0, 0.14); state.shakeAmp = Math.min(0.045, (state.shakeAmp || 0.018) + 0.012); }
  }
  const hitY = MODELS[e.kind].nativeH * uBase(e) * 0.62;""",
    """  // v5.4.1 타격감 3종 세트: 짧은 피격 플래시 + 넉백/반동 + 크리티컬·3타 히트스톱(~35ms)·미세 화면 떨림
  const combo3 = !isSkill && u.comboStep === 2;
  {
    const kbdx = e.x - u.x, kbdz = e.z - u.z, kbd = Math.hypot(kbdx, kbdz) || 1;
    const isBoss = !!(e.enemyDef && e.enemyDef.boss);
    const kbsp = isBoss ? 0.5 : (isSkill ? 3.0 : (combo3 ? 2.8 : 2.1));
    e.kbvx = kbdx / kbd * kbsp; e.kbvz = kbdz / kbd * kbsp;
    e.kbT = isBoss ? 0.04 : (isSkill ? 0.11 : (combo3 ? 0.11 : 0.085));
    if (isCrit || combo3) {
      state.hitstopT = Math.max(state.hitstopT || 0, 0.035);
      state.hitstopN = (state.hitstopN || 0) + 1;
      state.shakeT = Math.max(state.shakeT || 0, 0.12);
      state.shakeAmp = Math.min(0.045, (state.shakeAmp || 0.018) + 0.012);
    } else {
      state.shakeT = Math.max(state.shakeT || 0, 0.045);
      state.shakeAmp = Math.max(state.shakeAmp || 0, isSkill ? 0.018 : 0.009);
    }
  }
  const hitY = MODELS[e.kind].nativeH * uBase(e) * 0.62;""", tag='hit feel block')

rep("""  } else {
    const mc = motionClassOf(c.key);
    if (mc === 'seiren') {
      // v4.6 세이렌 물결 — 푸른 파도 링이 퍼지며 물보라
      spawnRing(e.x, e.z, 0x59d8ff, 0.16, 0.78, 0.34, 0.035, 0.55);
      spawnBurst(e.x, hitY * 0.9, e.z, 0x9fe8ff, 5, 0.7, 0.06, 0.32, 0.55);
    } else if (mc === 'saint') {
      // v4.6 검성 베기 궤적 — 금빛 잔상 링 + 금빛 불티
      spawnRing(e.x, e.z, 0xffd76a, 0.26, 0.74, 0.26, 0.36, 0.55);
      spawnBurst(e.x, hitY, e.z, 0xffe27a, 5, 0.8, 0.06, 0.30, 0.5);
    }
    spawnSpark(e.x, hitY, e.z, 0xfff3c4, 0.20, 0.16);
  }""",
    """  } else {
    const mc = motionClassOf(c.key);
    const cbH = u.comboStep | 0, dirH = u.swingDir || 1;
    if (mc === 'seiren') {
      // v5.4.1 세이렌 — 다크 바이올렛/실버 3단 콤보 베기 궤적
      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0x9d6bff : 0x8b5cf6, combo3 ? 1.55 : 1.15, (cbH === 1 ? 0.85 : -0.85) * dirH, 0.30, dirH);
      if (combo3) spawnSlashArc(e.x, hitY + 0.05, e.z, 0xd9d6f2, 1.25, -1.35 * dirH, 0.26, -dirH);
      spawnRing(e.x, e.z, combo3 ? 0x8b5cf6 : 0x7c6bd8, 0.14, combo3 ? 1.05 : 0.78, 0.32, 0.035, 0.6);
      spawnBurst(e.x, hitY * 0.9, e.z, combo3 ? 0xd9d6f2 : 0xb084ff, combo3 ? 8 : 5, 0.8, 0.065, 0.32, 0.55);
    } else if (mc === 'saint') {
      // v4.6 검성 베기 궤적 — 금빛 잔상 링 + 금빛 불티 + v5.4.1 콤보 아크
      spawnRing(e.x, e.z, 0xffd76a, 0.26, 0.74, 0.26, 0.36, 0.55);
      spawnBurst(e.x, hitY, e.z, 0xffe27a, 5, 0.8, 0.06, 0.30, 0.5);
      spawnSlashArc(e.x, hitY, e.z, 0xffd76a, combo3 ? 1.6 : 1.2, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.28, dirH);
    } else if (mc === 'melee') {
      // 근접 콤보 궤적 — 등급색 아크 (1·2타 대각 / 3타 큰 강타)
      spawnSlashArc(e.x, hitY, e.z, combo3 ? 0xffffff : GRADES[c.grade].hex, combo3 ? 1.5 : 1.12, (cbH === 1 ? 0.9 : -0.9) * dirH, 0.28, dirH);
    }
    spawnSpark(e.x, hitY, e.z, combo3 ? 0xfff6e0 : 0xfff3c4, combo3 ? 0.30 : 0.20, 0.16);
    spawnBurst(e.x, hitY, e.z, combo3 ? 0xffe8c8 : 0xffd8b0, combo3 ? 6 : 3, 0.9, 0.055, 0.24, 0.5);   // v5.4.1 타격 파편 스파크
  }""", tag='dealAllyHit non-skill VFX combo')

# ── B9. applyFlash: 짧고 선명한 백색/적색 피격 플래시 ────────────
rep("""  const f = clamp(u.flashT / 0.14, 0, 1);
  const isBoss = !!(u.enemyDef && u.enemyDef.boss);
  // #43924""",
    """  const f = clamp(u.flashT / 0.085, 0, 1);   // v5.4.1: 짧고 선명한 피격 플래시
  const isBoss = !!(u.enemyDef && u.enemyDef.boss);
  // #43924""", tag='applyFlash f')

rep("""    const fcol = (u.enemyDef && u.enemyDef.rim && isBoss) ? u.enemyDef.rim.top : 0xffe2b8;
    if (f > 0.02) { m.emissive.setHex(fcol); m.emissiveIntensity = (isBoss ? 0.16 : 0.14) * f; }""",
    """    const fcol = (u.enemyDef && u.enemyDef.rim && isBoss) ? u.enemyDef.rim.top : (u.isEnemy ? 0xffffff : 0xffc4b0);
    if (f > 0.02) { m.emissive.setHex(fcol); m.emissiveIntensity = (isBoss ? 0.42 : (u.isEnemy ? 0.75 : 0.55)) * f; }""", tag='applyFlash color/intensity')

# ── B10. animateKarina: 콤보 슬래시 아크 각도 + 전신 lunge + 피격 반동 ─
rep("""  if (u.attackT >= 0) {
    u.attackT += dt;
    const p = u.attackT / u.attackDur;
    if (p >= 1) { u.attackT = -1; u.slash.visible = false; }
    else {
      w = envWind(p); k = envStrike(p);
      const mcls = motionClassOf(u.kind);
      if (mcls === 'mage' || mcls === 'seiren') {
        // v4.5: 원거리 캐스팅·물결 지휘 — 근접 칼 아크 대신 손끝 발광(방출 순간 스파크)로 표현
        u.slash.visible = false;
        if (!u.castFx && p >= 0.5) {
          u.castFx = true;
          const mh = MODELS[u.kind].nativeH * s;
          const col = u.comp ? GRADES[u.comp.grade].hex : 0x9fe8ff;
          const fx0 = u.x + Math.sin(u.yaw) * 0.26, fz0 = u.z + Math.cos(u.yaw) * 0.26;
          spawnSpark(fx0, mh * 0.62, fz0, col, 0.32, 0.24);
          spawnSpark(fx0, mh * 0.54, fz0, 0xfff3c4, 0.20, 0.18);
        }
      } else {
        u.slash.visible = true;
        const e = Math.sin(Math.min(1, p) * Math.PI);
        u.slash.material.opacity = Math.pow(Math.max(k, 0.22 * w), 1.05) * (isEnemyU ? 0.5 : 0.62);
        u.slash.rotation.z = (-1.15 + p * 2.35) * u.swingDir;
        u.slash.scale.setScalar(0.86 + e * 0.20);
      }
      if (!u.hitDone && p >= 0.40) {
        u.hitDone = true;
        if (state.playing && state.view === 'battle') {
          if (isEnemyU) { if (!u.dying) onEnemyStrike(u); }
          else if (u.isSummon) onSummonStrike(u);
          else if (u.comp) onAllyStrike(u);
        }
      }
    }
  } else if (u.slash.visible) u.slash.visible = false;
  u.inner.position.set(0, 0, 0);
  u.inner.rotation.set(0, 0, 0);
  u.inner.scale.setScalar(s * (u.isSummon && u.fadeT < 1 ? 0.55 + 0.45 * (1 - Math.pow(1 - u.fadeT, 2)) : 1));
  const flinch = (u.punchT > 0) ? clamp(u.punchT / 0.12, 0, 1) * 0.85 : 0;
  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, u.phase, ws, w, k, u.kind, u.swingDir || 1, flinch, run);   // v5.4: 걷기↔달리기 2단 포즈""",
    """  if (u.attackT >= 0) {
    u.attackT += dt;
    const p = u.attackT / u.attackDur;
    if (p >= 1) { u.attackT = -1; u.slash.visible = false; }
    else {
      w = envWind(p); k = envStrike(p);
      const mcls = motionClassOf(u.kind);
      const cb = u.comboStep | 0;
      if (mcls === 'mage') {
        // v4.5: 원거리 캐스팅 — 근접 칼 아크 대신 손끝 발광(방출 순간 스파크)로 표현
        u.slash.visible = false;
        if (!u.castFx && p >= 0.42) {
          u.castFx = true;
          const mh = MODELS[u.kind].nativeH * s;
          const col = u.comp ? GRADES[u.comp.grade].hex : 0x9fe8ff;
          const fx0 = u.x + Math.sin(u.yaw) * 0.26, fz0 = u.z + Math.cos(u.yaw) * 0.26;
          spawnSpark(fx0, mh * 0.62, fz0, col, 0.32, 0.24);
          spawnSpark(fx0, mh * 0.54, fz0, 0xfff3c4, 0.20, 0.18);
        }
      } else {
        u.slash.visible = true;
        const e = Math.sin(Math.min(1, p) * Math.PI);
        /* v5.4.1: 콤보별 선명한 3D 슬래시 아크 — 1타 오른 대각 / 2타 왼 역베기 / 3타 큰 회전 강타 */
        const dirS = u.swingDir || 1;
        const a0 = isEnemyU ? -1.15 : (cb === 1 ? 0.95 : (cb === 2 ? -1.75 : -1.30));
        const sweep = isEnemyU ? 2.35 : (cb === 2 ? 3.5 : 2.45);
        u.slash.material.opacity = Math.pow(Math.max(k, 0.22 * w), 1.05) * (isEnemyU ? 0.62 : 0.80);
        u.slash.rotation.z = (a0 + p * sweep) * (cb === 1 ? -1 : 1) * dirS;
        u.slash.scale.setScalar((!isEnemyU && cb === 2 ? 1.22 : 1.02) * (0.88 + e * 0.26));
      }
      if (!u.hitDone && p >= (mcls === 'mage' ? 0.42 : 0.38)) {
        u.hitDone = true;
        if (state.playing && state.view === 'battle') {
          if (isEnemyU) { if (!u.dying) onEnemyStrike(u); }
          else if (u.isSummon) onSummonStrike(u);
          else if (u.comp) onAllyStrike(u);
        }
      }
    }
  } else if (u.slash.visible) u.slash.visible = false;
  /* v5.4.1 몸 전체 파고들기(lunge) + 피격 반동 — 1·2타 짧게, 3타·보스 강하게 타겟 쪽(+z)으로 */
  let lunge = 0;
  if (u.attackT >= 0) {
    const cb2 = u.comboStep | 0;
    const isCaster = motionClassOf(u.kind) === 'mage';
    const fwd = isEnemyU ? ((u.enemyDef && u.enemyDef.boss) ? 0.34 : 0.24) : (isCaster ? 0.0 : (u.isLeader ? (cb2 === 2 ? 0.30 : 0.20) : 0.16));
    lunge = fwd * k - 0.06 * w;
  }
  if (u.punchT > 0) lunge -= 0.085 * clamp(u.punchT / 0.12, 0, 1);
  if (u.comboT > 0) u.comboT -= dt;
  u.inner.position.set(0, 0, lunge);
  u.inner.rotation.set(0, 0, 0);
  u.inner.scale.setScalar(s * (u.isSummon && u.fadeT < 1 ? 0.55 + 0.45 * (1 - Math.pow(1 - u.fadeT, 2)) : 1));
  const flinch = (u.punchT > 0) ? clamp(u.punchT / 0.12, 0, 1) * 0.85 : 0;
  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, u.phase, ws, w, k, u.kind, u.swingDir || 1, flinch, run, u.comboStep || 0);   // v5.4.1: 3단 콤보 포즈""", tag='animateKarina combo arcs + lunge')

# ── B11. animateBeast(오크·슬라임): 공격 파고들기/피격 반동 강화 ──
rep("""      } else if (isOrc) {
        // v5.2 오크 공격 — 내려찍기: 크게 뒤로 젖혔다가 무겁게 앞으로 쏟아지는 몸
        const w = envWind(p), k = envStrike(p);
        lean += -0.18 * w + 0.38 * k;
        roll += -dir * (0.10 * w + 0.24 * k);
        yawTwist += dir * (-0.26 * w + 0.70 * k);
        zLunge += -0.07 * w + 0.26 * k;""",
    """      } else if (isOrc) {
        // v5.2 오크 공격 — 내려찍기: 크게 뒤로 젖혔다가 무겁게 앞으로 쏟아지는 몸 · v5.4.1 훅 달려들기(lunge) 강화
        const w = envWind(p), k = envStrike(p);
        lean += -0.20 * w + 0.44 * k;
        roll += -dir * (0.10 * w + 0.26 * k);
        yawTwist += dir * (-0.26 * w + 0.76 * k);
        zLunge += -0.08 * w + 0.34 * k;""", tag='orc attack lunge')

rep("""        lean += -0.12 * w + 0.27 * k;
        roll += -dir * (0.07 * w + 0.20 * k);
        yawTwist += dir * (-0.20 * w + 0.58 * k);
        zLunge += -0.055 * w + 0.20 * k;""",
    """        lean += -0.13 * w + 0.30 * k;
        roll += -dir * (0.07 * w + 0.22 * k);
        yawTwist += dir * (-0.20 * w + 0.62 * k);
        zLunge += -0.06 * w + 0.26 * k;""", tag='beast attack lunge')

rep("""  const punchK = (u.punchT > 0) ? (u.punchT / 0.12) : 0;
  const punch = 1 + 0.075 * punchK;
  zLunge -= 0.04 * punchK;      // 피격 리코일
  if (isOrc) zLunge -= 0.035 * punchK;   // v5.2 오크 피격 리코일 강화""",
    """  const punchK = (u.punchT > 0) ? (u.punchT / 0.12) : 0;
  const punch = 1 + 0.075 * punchK;
  zLunge -= 0.085 * punchK;     // v5.4.1 피격 리코일 강화
  if (isOrc) zLunge -= 0.03 * punchK;   // v5.2 오크 피격 리코일 강화""", tag='beast recoil')

# ── B12. 히트스톱 (메인 루프) ───────────────────────────────────
rep("""  const dt = clamp(rawDt, 0.001, 0.05) * (state.timeMul || 1);   // v5.1: timeMul=검증용 배속 훅(기본 1 — 실게임 영향 0)""",
    """  /* v5.4.1: 3타·크리티컬 짧은 히트스톱(~35ms) — 게임 시간만 잠깐 늦춰 타격이 박히는 느낌 */
  let hitstopOn = false;
  if (state.hitstopT > 0) { hitstopOn = true; state.hitstopT = Math.max(0, state.hitstopT - rawDt); state.hitstopFrames = (state.hitstopFrames || 0) + 1; }
  const dt = clamp(rawDt, 0.001, 0.05) * (state.timeMul || 1) * (hitstopOn ? 0.06 : 1);   // v5.1: timeMul=검증용 배속 훅(기본 1 — 실게임 영향 0)""", tag='hitstop in animateFrame')

# ── B13. 몬스터 공격/캐릭터 피격 타격감 ─────────────────────────
rep("""function triggerEnemyAttack(e, target) {
  if (e.attackT >= 0 || e.dying) return;
  e.attackT = 0; e.attackDur = 0.58; e.swingDir = Math.random() < 0.5 ? 1 : -1;
  e.target = target; e.hitDone = false; e.slash.visible = true; e.slash.material.opacity = 0;
}
function onEnemyStrike(e) {
  const t = e.target;
  if (!t || !t.alive) return;
  const d = Math.hypot(t.x - e.x, t.z - e.z);
  if (d > e.enemyDef.range + 0.65) return;
  damageAlly(t, e.atk * rand(0.9, 1.1));
}""",
    """function triggerEnemyAttack(e, target) {
  if (e.attackT >= 0 || e.dying) return;
  const isBoss = !!(e.enemyDef && e.enemyDef.boss);
  e.attackT = 0; e.attackDur = isBoss ? 0.72 : 0.56; e.swingDir = Math.random() < 0.5 ? 1 : -1;
  e.target = target; e.hitDone = false; e.slash.visible = true; e.slash.material.opacity = 0;
}
function onEnemyStrike(e) {
  const t = e.target;
  if (!t || !t.alive) return;
  const d = Math.hypot(t.x - e.x, t.z - e.z);
  if (d > e.enemyDef.range + 0.65) return;
  /* v5.4.1 몬스터 타격감 — 훅 달려들어 들이받는 순간 타격 스파크 + 충격 링 */
  const th = MODELS[t.kind] ? MODELS[t.kind].nativeH * uBase(t) : 0.6;
  const ex = e.enemyDef || {};
  const col = ex.aura != null ? ex.aura : 0xff7a4a;
  spawnSpark(t.x, th * 0.58, t.z, 0xffd2a8, 0.26, 0.16);
  spawnRing(t.x, t.z, col, 0.12, 0.78, 0.28, 0.03, 0.75);
  spawnBurst(t.x, th * 0.56, t.z, col, 5, 0.9, 0.06, 0.28, 0.55);
  state.enemyStrikes = (state.enemyStrikes || 0) + 1;
  damageAlly(t, e.atk * rand(0.9, 1.1));
}""", tag='enemy attack feel')

rep("""  u.hp -= dmg; u.outOfCombatT = 0; u.flashT = 0.06; u.punchT = 0.1;
  sfxPlay('hurt');""",
    """  u.hp -= dmg; u.outOfCombatT = 0; u.flashT = 0.06; u.punchT = 0.12;
  spawnSpark(u.x, MODELS[u.kind].nativeH * uBase(u) * 0.58, u.z, 0xffb08a, 0.22, 0.15);   // v5.4.1 캐릭터 피격 스파크
  if (u.isLeader) { state.shakeT = Math.max(state.shakeT || 0, 0.05); state.shakeAmp = Math.max(state.shakeAmp || 0, 0.012); }
  sfxPlay('hurt');""", tag='damageAlly hit spark')

# ── B14. updateLeaderBattle: 타겟 전환 즉시 반응 + 세이렌 추격 1.08× ─
rep("""  u.atkT -= dt; u.skillCd -= dt;
  const tgt = (u.target && !u.target.dying && u.target.hp > 0) ? u.target : nearestEnemy(u, 7.5);
  u.target = tgt;
  if (!tgt) { u.moving = false; u.walkSpeed = 0; return; }
  const d = Math.hypot(tgt.x - u.x, tgt.z - u.z);
  const rng = c.range * 0.92;
  if (d > rng) {
    const sp = MOVE_SPD.leaderAuto * (c.moveSpdMul || 1) * greenMul();""",
    """  u.atkT -= dt; u.skillCd -= dt;
  const prevTgt = u.target;
  const tgt = (u.target && !u.target.dying && u.target.hp > 0) ? u.target : nearestEnemy(u, 7.5);
  u.target = tgt;
  if (!tgt) { u.moving = false; u.walkSpeed = 0; return; }
  if (tgt !== prevTgt) u.atkT = Math.min(u.atkT, 0.10);   // v5.4.1 타겟 전환 즉시 반응(공백 축소)
  const d = Math.hypot(tgt.x - u.x, tgt.z - u.z);
  const rng = c.range * 0.92;
  if (d > rng) {
    const sp = MOVE_SPD.leaderAuto * (c.moveSpdMul || 1) * greenMul() * (c.key === 'seiren' ? 1.08 : 1);""", tag='leader target switch + chase')

io.open(IDX, 'w', encoding='utf-8').write(s)
print('WROTE patch_b')
