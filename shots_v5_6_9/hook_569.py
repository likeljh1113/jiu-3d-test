#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 검수 훅 (BEFORE v5.6.8 · AFTER v5.6.9 공통 적용 — 실게임 동작 영향 0)
  · animateKarina: closeup 감상 유닛 «이동/공격 포즈 프리즈» (_mf) — BEFORE/AFTER 연속 동작 비교 캡처용
  · poseKarina 시그니처에 isEnemyTeam 추가 + _lp 에 hipsRx/hipsRz 등 계측 필드 추가
  · A.debugMotionFreeze / A.debugMotionUnfreeze / A.debugMoveProbe / A.selectGalleryChar
  사용법: python3 hook_569.py <index.html 경로>
"""
import io, sys

P = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
n = 0


def rep(old, new, cnt=1):
    global s, n
    k = s.count(old)
    if k != cnt:
        raise SystemExit(f'HOOK REPLACE FAIL (count={k}, expected={cnt}): {old[:140]!r}')
    s = s.replace(old, new)
    n += 1


rep("""  const moving = u.moving && state.view === 'battle';
  const isEnemyU = !!u.isEnemy;
  let ws = u.walkSpeed, ph = u.phase, w = 0, k = 0;
  /* v5.4: 실제 지면 이동 속도 ↔ timeScale 1:1 (발 미끄러짐 0) · 0.95wu/s 이상 = 달리기 2단 포즈 */
  const spd = u.curSpd != null ? u.curSpd : ((u.comp && (u.moving ? (isLeaderLike(u) ? MOVE_SPD.leaderAuto : MOVE_SPD.companionChase) : 0)) || 0) * greenMul();
  const ts = clamp(spd / 0.95, 0.55, 1.8);
  const run = smooth01((spd - 0.95) / 0.55);
  u.timeScale = +ts.toFixed(3); u.runAmt = run;
  if (moving) u.phase += dt * (isEnemyU ? 9.2 : 8.2) * ts;""",
"""  let moving = u.moving && state.view === 'battle';
  const isEnemyU = !!u.isEnemy;
  let ws = u.walkSpeed, ph = u.phase, w = 0, k = 0;
  /* v5.6.9 검수용 — 감상(closeup) 이동/공격 포즈 프리즈 (A.debugMotionFreeze 로만 설정 · 실게임 영향 0) */
  const _mf = (state.__motionFreeze && state.view === 'closeup' && u.gallery) ? state.__motionFreeze : null;
  let _mfPp = null, _mfRun = null;
  if (_mf) {
    moving = !!_mf.moving; ph = _mf.phase != null ? Number(_mf.phase) : 0; ws = _mf.ws != null ? Number(_mf.ws) : 1;
    if (_mf.attack) { const p_ = _mf.p != null ? Number(_mf.p) : 0.5; w = envWind(p_); k = envStrike(p_); _mfPp = p_; u.comboStep = _mf.cb | 0; u.swingDir = _mf.dir || 1; }
    _mfRun = _mf.run != null ? Number(_mf.run) : 1;
    if (u.slash) u.slash.visible = false;
  }
  /* v5.4: 실제 지면 이동 속도 ↔ timeScale 1:1 (발 미끄러짐 0) · 0.95wu/s 이상 = 달리기 2단 포즈 */
  const spd = u.curSpd != null ? u.curSpd : ((u.comp && (u.moving ? (isLeaderLike(u) ? MOVE_SPD.leaderAuto : MOVE_SPD.companionChase) : 0)) || 0) * greenMul();
  const ts = clamp(spd / 0.95, 0.55, 1.8);
  let run = smooth01((spd - 0.95) / 0.55);
  if (_mf) run = _mfRun;
  u.timeScale = +ts.toFixed(3); u.runAmt = run;
  if (moving && !_mf) u.phase += dt * (isEnemyU ? 9.2 : 8.2) * ts;""")

rep("""    u.comboStep = cbF;
  } else if (u.attackT >= 0) {""",
    """    u.comboStep = cbF;
  } else if (u.attackT >= 0 && !_mf) {""")

rep("""  let lunge = 0;
  if (u.attackT >= 0 || _frz) {""",
    """  let lunge = 0;
  if (u.attackT >= 0 || _frz || (_mf && _mf.attack)) {""")

rep("""  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, u.phase, ws, w, k, motionKindOf(u), u.swingDir || 1, flinch, run, u.comboStep || 0, (u.attackT >= 0 && u.attackDur > 0) ? clamp(u.attackT / u.attackDur, 0, 1) : (_frz ? _frz.p : -1));   // v5.6.4: 3타 콤보 + 공격 진행률(pp) 전달""",
    """  if (u.rig && u.rig.info) poseKarina(u.rig.info, t, moving, ph, ws, w, k, motionKindOf(u), u.swingDir || 1, flinch, run, u.comboStep || 0, (u.attackT >= 0 && u.attackDur > 0) ? clamp(u.attackT / u.attackDur, 0, 1) : (_frz ? _frz.p : (_mf ? _mfPp : -1)), isEnemyU);   // v5.6.4: 3타 콤보 + 공격 진행률(pp) 전달 · v5.6.9: 아군/몬스터 팀 구분""")

rep("""function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp) {
  const runK = clamp(run == null ? 0 : run, 0, 1);""",
"""function poseKarina(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam) {
  const allyTeam = !isEnemyTeam;   // v5.6.9: 아군(플레이어 5직업) ↔ 몬스터 팀 구분 — 이동 포즈 완전 분리
  const runK = clamp(run == null ? 0 : run, 0, 1);""")

rep("""  if (rig) { const _lp = rig._lp || (rig._lp = {}); _lp.spY = +spY.toFixed(3); _lp.spX = +spX.toFixed(3); _lp.spZ = +spZ.toFixed(3); _lp.sp1Y = +sp1Y.toFixed(3); _lp.sp2Y = +sp2Y.toFixed(3); _lp.hipsRy = +hipsRy.toFixed(3); _lp.hipsY = +hipsY.toFixed(3); _lp.lAx = +lAx.toFixed(3); _lp.rAx = +rAx.toFixed(3); _lp.lAz = +lAz.toFixed(3); _lp.rAz = +rAz.toFixed(3); _lp.lFx = +lFx.toFixed(3); _lp.rFx = +rFx.toFixed(3); _lp.lLx = +lLx.toFixed(3); _lp.rLx = +rLx.toFixed(3); _lp.lUx = +lUx.toFixed(3); _lp.rShX = +rShX.toFixed(3); _lp.rShZ = +rShZ.toFixed(3); _lp.lShX = +lShX.toFixed(3); _lp.lShZ = +lShZ.toFixed(3); _lp.rHx = +rHx.toFixed(3); _lp.rHz = +rHz.toFixed(3); _lp.lHx = +lHx.toFixed(3); _lp.lHz = +lHz.toFixed(3); _lp.w = +w.toFixed(3); _lp.k = +k.toFixed(3); }""",
"""  if (rig) { const _lp = rig._lp || (rig._lp = {}); _lp.spY = +spY.toFixed(3); _lp.spX = +spX.toFixed(3); _lp.spZ = +spZ.toFixed(3); _lp.sp1Y = +sp1Y.toFixed(3); _lp.sp2Y = +sp2Y.toFixed(3); _lp.sp1X = +sp1X.toFixed(3); _lp.sp2X = +sp2X.toFixed(3); _lp.hipsRy = +hipsRy.toFixed(3); _lp.hipsY = +hipsY.toFixed(3); _lp.hipsRx = +hipsRx.toFixed(3); _lp.hipsRz = +hipsRz.toFixed(3); _lp.lAx = +lAx.toFixed(3); _lp.rAx = +rAx.toFixed(3); _lp.lAy = +lAy.toFixed(3); _lp.rAy = +rAy.toFixed(3); _lp.lAz = +lAz.toFixed(3); _lp.rAz = +rAz.toFixed(3); _lp.lFx = +lFx.toFixed(3); _lp.rFx = +rFx.toFixed(3); _lp.lFz = +lFz.toFixed(3); _lp.rFz = +rFz.toFixed(3); _lp.lLx = +lLx.toFixed(3); _lp.rLx = +rLx.toFixed(3); _lp.lUx = +lUx.toFixed(3); _lp.rUx = +rUx.toFixed(3); _lp.lUz = +lUz.toFixed(3); _lp.rUz = +rUz.toFixed(3); _lp.lFoot = +lFoot.toFixed(3); _lp.rFoot = +rFoot.toFixed(3); _lp.rShX = +rShX.toFixed(3); _lp.rShZ = +rShZ.toFixed(3); _lp.lShX = +lShX.toFixed(3); _lp.lShZ = +lShZ.toFixed(3); _lp.rHx = +rHx.toFixed(3); _lp.rHz = +rHz.toFixed(3); _lp.lHx = +lHx.toFixed(3); _lp.lHz = +lHz.toFixed(3); _lp.hdX = +hdX.toFixed(3); _lp.hdY = +hdY.toFixed(3); _lp.nkX = +nkX.toFixed(3); _lp.w = +w.toFixed(3); _lp.k = +k.toFixed(3); }""")

rep("""  A.debugPoseProbe = (kindKey, cb, p, dir) => {""",
    """  A.debugPoseProbe = (kindKey, cb, p, dir, isEnemyTeam) => {""")
rep("""    poseKarina(info, 0, false, 0, 0, w, k, kindKey, dir === -1 ? -1 : 1, 0, 0, cb | 0, pp);""",
    """    poseKarina(info, 0, false, 0, 0, w, k, kindKey, dir === -1 ? -1 : 1, 0, 0, cb | 0, pp, !!isEnemyTeam);""")

rep("""  A.debugPoseFreeze = (p, cb, dir) => { state.__poseFreeze = { p: Number(p) || 0, cb: (cb | 0), dir: dir || 1 }; return state.__poseFreeze; };""",
"""  A.debugPoseFreeze = (p, cb, dir) => { state.__poseFreeze = { p: Number(p) || 0, cb: (cb | 0), dir: dir || 1 }; return state.__poseFreeze; };
  /* v5.6.9 검증 API — 감상(closeup) 유닛 이동/공격 포즈 프리즈 · 이동 포즈 계측 · 갤러리 캐릭터 선택 */
  A.debugMotionFreeze = (spec) => { state.__motionFreeze = spec ? Object.assign({ moving: true, phase: 0, ws: 1, run: 1 }, spec) : null; return state.__motionFreeze; };
  A.debugMotionUnfreeze = () => { state.__motionFreeze = null; return true; };
  A.selectGalleryChar = (k) => { try { selectGalleryChar(k); return state.galleryChar; } catch (e) { return String(e && e.message || e); } };
  A.debugMoveProbe = (kindKey, phase, ws, run, isEnemyTeam) => {
    const T = (kindKey === 'karina' ? null : RIG_TEMPLATES[kindKey]) || RIG_TEMPLATES.seiren; if (!T || !T.info) return null;
    const info = T.info, b = info.bones, r = info.rest;
    poseKarina(info, 0, true, Number(phase) || 0, ws == null ? 1 : Number(ws), 0, 0, kindKey, 1, 0, run == null ? 1 : Number(run), 0, -1, !!isEnemyTeam);
    const res = { kind: kindKey, motion: motionClassOf(kindKey), phase: Number(phase) || 0, lp: info._lp ? Object.assign({}, info._lp) : null,
      hipsY: b.Hips && info.restPos.Hips ? +(b.Hips.position.y - info.restPos.Hips.y).toFixed(4) : null,
      hipsZ: b.Hips && info.restPos.Hips ? +(b.Hips.position.z - info.restPos.Hips.z).toFixed(4) : null };
    for (const nm in b) if (r[nm]) b[nm].quaternion.copy(r[nm]);
    if (b.Hips && info.restPos.Hips) b.Hips.position.copy(info.restPos.Hips);
    res.restored = true;
    return res;
  };
  A.debugMotionInfo = () => { try { const g = getGalleryUnit(); const lp = (g && g.rig && g.rig.info && g.rig.info._lp) ? Object.assign({}, g.rig.info._lp) : null; return { view: state.view, char: state.galleryChar, freeze: state.__motionFreeze || null, lp: lp }; } catch (e) { return { error: String(e && e.message || e) }; } };""")

io.open(P, 'w', encoding='utf-8').write(s)
print('HOOK 569 OK ->', P, '· replacements', n)
