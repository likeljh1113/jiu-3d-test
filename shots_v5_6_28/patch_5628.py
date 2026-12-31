#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.28 patch — 히든 3인방 4×4 손그림 플립북 24fps · 잉크 외곽 · 지면 균열 · 카리나 룬/피흡 · 검성 검의 잔상 반구
   index.html 에 정확히 1회씩만 매칭되는 문자열 치환. 실행: python3 patch_5628.py [--check]"""
import sys, json, hashlib

ROOT = '/workspace/work/jiu-3d-test-ghpages'
IDX = f'{ROOT}/index.html'
MOD = f'{ROOT}/shots_v5_6_28/_work/v5628_module.js'
src = open(IDX, encoding='utf-8').read()
orig = src
log = []


def rep(name, old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        raise SystemExit(f'[patch fail] {name}: expected {count} match, got {n} :: {old[:90]!r}')
    src = src.replace(old, new, count)
    log.append({'name': name, 'bytes_old': len(old), 'bytes_new': len(new)})


# ── 1. 모듈 삽입 (전투 FX 섹션 끝 · updateFx 뒤) ─────────────────────────
module = open(MOD, encoding='utf-8').read()
anchor14 = '/* ───────────── 14. 데미지 플로팅 숫자 (DOM · v4.5 겹침 완화) ───────────── */'
rep('insert_v5628_module', anchor14, module + '\n' + anchor14)

# ── 2. 버전 ─────────────────────────────────────────────────────────────
rep('title_tag', '<title>《JIU ONLINE》 3D · v5.6.27 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.28 · 태초의 섬</title>')
rep('hud_badge', '<span class="hud-badge">3D · v5.6.27</span>', '<span class="hud-badge">3D · v5.6.28</span>')
rep('sheet_kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.27</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.28</div>')
rep('dyn_title', "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.27 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.27 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.28 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.28 · ' + label);")

# ── 3. state 기본값 ─────────────────────────────────────────────────────
rep('state_flags', "summonTier: 'normal', oddsOpen: false, lastPullTier: 'normal', summonFx: null, spawnLog: [], fxPaused: false, enemyFrozen: false,",
    "summonTier: 'normal', oddsOpen: false, lastPullTier: 'normal', summonFx: null, spawnLog: [], fxPaused: false, enemyFrozen: false,\n  /* v5.6.28: 검증용 월드 프리즈(기본 false — 실게임 영향 0) · 세이렌 줌 펀치(기본 1.00) */\n  v5628Freeze: false, v5628Paused: false, zoomPunch: 1, zoomPunchT: 0, lastSeirenFx: null, lastHarvest: null, lastVowRevive: null,")

# ── 4. 직교 프러스텀 — 줌 펀치 1.00→1.12 ───────────────────────────────
rep('ortho_zoom_punch',
    "function setupOrthoFrustum() {\n  if (!orthoCam) return;\n  const fh = Math.max(0.5, 2 * TAN_H * state.camDist);",
    "function setupOrthoFrustum() {\n  if (!orthoCam) return;\n  /* v5.6.28 — 세이렌 «그림자 처형» 줌 펀치 1.00→1.12 (state.zoomPunch, 0.28s 펄스 · 기본 1.00 = 무영향) */\n  const _zpk = (state.zoomPunch && state.zoomPunch > 1) ? state.zoomPunch : 1;\n  const fh = Math.max(0.5, 2 * TAN_H * state.camDist) / _zpk;")

# ── 5. updateCamera — 줌 펀치 펄스 계산 (실시간 rdt · 히트스톱 중에도 진행) ──
rep('zoom_punch_update',
    "function updateCamera(dt, rdt) {\n  const tgt = viewTargets();",
    "function updateCamera(dt, rdt) {\n  /* v5.6.28 — 줌 펀치 펄스: 1.00 → 1.12 (약 0.08s 에 정점) → 탄성 복귀 (총 0.28s) */\n  if (state.zoomPunchT > 0) {\n    state.zoomPunchT = Math.max(0, state.zoomPunchT - Math.max(0.001, rdt == null ? dt : rdt));\n    const _pu = 1 - state.zoomPunchT / Math.max(0.01, state.zoomPunchDur || 0.28);\n    const _atk = Math.min(1, _pu / 0.28), _rel = _pu <= 0.28 ? 0 : (_pu - 0.28) / 0.72;\n    state.zoomPunch = 1 + (state.zoomPunchAmp || 0.12) * _atk * (1 - Math.pow(_rel, 2.0));\n    state.zoomPunchPeak = Math.max(state.zoomPunchPeak || 1, state.zoomPunch);\n    if (state.zoomPunchT <= 0) state.zoomPunch = 1;\n  } else if (state.zoomPunch && state.zoomPunch !== 1) state.zoomPunch = 1;\n  const tgt = viewTargets();")

# ── 6. 메인 루프 — v5628Freeze 훅 + updateV5628 호출 ────────────────────
rep('dt_freeze_hook',
    "  const dt = clamp(rawDt, 0.001, 0.05) * (state.timeMul || 1) * (hitstopOn ? 0.06 : 1);   // v5.1: timeMul=검증용 배속 훅(기본 1 — 실게임 영향 0)",
    "  const dt = clamp(rawDt, 0.001, 0.05) * (state.timeMul || 1) * (hitstopOn ? 0.06 : 1) * (state.v5628Freeze ? 0 : 1);   // v5.1: timeMul=검증용 배속 훅(기본 1 — 실게임 영향 0) · v5.6.28: v5628Freeze=검증용 월드 프리즈(기본 false)")
rep('update_v5628_call', "  updateFx(dt);\n  updateCamera(dt, Math.min(rawDt, 0.5));",
    "  updateV5628(dt);   // v5.6.28: 히든 3인방 손그림 플립북·균열·룬·검의 잔상 반구 (24fps · 게임 dt 기준 · 히트스톱 중 정지)\n  updateFx(dt);\n  updateCamera(dt, Math.min(rawDt, 0.5));")

# ── 7. 부팅 프리로드 ────────────────────────────────────────────────────
rep('preload',
    "    try { getTeleVfxTexture(); getRuneAlphaTexture(); } catch (e) {}   // v5.6.2: 텔레포트 하이브리드 VFX 텍스처 부팅 프리로드",
    "    try { getTeleVfxTexture(); getRuneAlphaTexture(); } catch (e) {}   // v5.6.2: 텔레포트 하이브리드 VFX 텍스처 부팅 프리로드\n    try { v5628Preload(); } catch (e) {}   // v5.6.28: 히든 3인방 손그림 플립북 3종 + 잉크 외곽 3종 + 지면 균열 3종 + 룬 글리프 프리로드")

# ── 8. 세이렌 그림자 처형 — 프로시저럴 X자 아크/링 → 손그림 플립북 + 균열 ──
rep('seiren_exec_vfx',
    """  /* 역수 쌍단검 X자 교차 섬광 — 보라(0x9d6bff) + 흑(0x1b1030) 4겹 + 바닥 룬 파동 */
  try {
    spawnSlashArc(e.x, cy, e.z, 0x9d6bff, 1.75, 0.85, 0.36, 1);
    spawnSlashArc(e.x, cy, e.z, 0x9d6bff, 1.75, -0.85, 0.36, -1);
    spawnSlashArc(e.x, cy + 0.03, e.z, 0x1b1030, 1.5, 0.42, 0.32, 1);
    spawnSlashArc(e.x, cy + 0.03, e.z, 0x1b1030, 1.5, -0.42, 0.32, -1);
    spawnRing(e.x, e.z, 0x8b5cf6, 0.18, 1.55, 0.42, 0.04, 0.9);
    spawnRing(e.x, e.z, 0x1b1030, 0.10, 1.05, 0.34, 0.04, 0.85);
    spawnBurst(e.x, cy, e.z, 0x7c3aed, 18, 1.25, 0.09, 0.55, 0.8);
    spawnSpark(e.x, cy, e.z, 0xd8b4fe, 0.32, 0.2);
  } catch (err) {}""",
    """  /* v5.6.28 (#71543·#71586·#71754): 프로시저럴 X자 아크/링 폐기 → 손그림 4×4 플립북 24fps(1.70wu) + 블랙보라 지면 균열(0.125s 등장→0.45~0.85s 페이드) + 잉크 외곽 1겹 + 0.09s 히트스톱 + 줌 펀치 1.00→1.12 */
  try { v5628SeirenExecFx(e, { cy: cy }); } catch (err) {}""")

# ── 9. 결투장 그림자 처형도 같은 플립북 ─────────────────────────────────
rep('duel_exec_vfx',
    """  try {
    spawnSlashArc(other.x, cy, other.z, 0x9d6bff, 1.75, 0.85, 0.36, 1);
    spawnSlashArc(other.x, cy, other.z, 0x9d6bff, 1.75, -0.85, 0.36, -1);
    spawnSlashArc(other.x, cy + 0.03, other.z, 0x1b1030, 1.5, 0.42, 0.32, 1);
    spawnSlashArc(other.x, cy + 0.03, other.z, 0x1b1030, 1.5, -0.42, 0.32, -1);
    spawnRing(other.x, other.z, 0x8b5cf6, 0.18, 1.55, 0.42, 0.04, 0.9);
    spawnBurst(other.x, cy, other.z, 0x7c3aed, 18, 1.25, 0.09, 0.55, 0.8);
  } catch (e) {}""",
    """  try { v5628SeirenExecFx(other, { cy: cy }); } catch (e) {}   // v5.6.28: 결투장도 같은 손그림 4×4 플립북 + 블랙보라 균열""")

# ── 10a. 스킬 VFX 스위치 — 세이렌 처형 · 카리나 영혼 수확은 프로시저럴 스킵 ──
rep('skip_procedural_skill_vfx',
    """    if (_hs) spawnHeroSkillVfx(u, e, c, hitY, _hs);   // v5.6.18 (2645 · #66373): 고대비 스킬별 VFX (어두운 외곽 실루엣 + 고채도 코어 + 바닥 룬 파동 + 스파크)
    else spawnSkillVfx(u, e, c, hitY);   // v5.6.11: 스킬 AoE 링·아크·코어·불티를 한 곳에서 1겹으로 통일 (중복 링·버스트 제거)""",
    """    /* v5.6.28 (#71408): 세이렌 「그림자 처형」(_hs.kind==='execution') 과 카리나 「영혼 수확」 은 프로시저럴 도형 VFX 폐기 → 손그림 4×4 플립북 + 지면 균열이 전담 */
    const _v5628FlipSkill = !!((_hs && _hs.kind === 'execution') || (!_hs && c.key === 'karina'));
    if (!_v5628FlipSkill) {
      if (_hs) spawnHeroSkillVfx(u, e, c, hitY, _hs);   // v5.6.18 (2645 · #66373): 고대비 스킬별 VFX (어두운 외곽 실루엣 + 고채도 코어 + 바닥 룬 파동 + 스파크)
      else spawnSkillVfx(u, e, c, hitY);   // v5.6.11: 스킬 AoE 링·아크·코어·불티를 한 곳에서 1겹으로 통일 (중복 링·버스트 제거)
    }""")

# ── 10b. 카리나 영혼 수확 블록 — 총 피해 합산 + v5628HarvestCast ──────────
rep('karina_harvest_block',
    """    if (c.key === 'karina') {
      // v5.6.19 (#66781): 영혼 수확 광역 — 반경 2.4→1.9 · 계수 0.80→0.60
      for (const o of enemies) {
        if (o === e || o.dying || o.hp <= 0) continue;
        if (Math.hypot(o.x - e.x, o.z - e.z) <= KARINA_HARVEST.radius) {
          const extra = Math.max(1, Math.round(c.skillPow * KARINA_HARVEST.coef * rand(0.9, 1.1)));
          ccContribAdd(o, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, o.hp))); o.hp -= extra; o.flashT = 0.06; o.punchT = 0.12;
          spawnFloater(o.x, MODELS[o.kind].nativeH * uBase(o) * 0.62, o.z, String(extra), 'skill', gradeColor, o.id);
          if (o.hp <= 0) killEnemy(o, u);
        }
      }
    } else if (c.key === 'seiren') {""",
    """    if (c.key === 'karina') {
      // v5.6.19 (#66781): 영혼 수확 광역 — 반경 2.4→1.9 · 계수 0.80→0.60
      const _v5628Hits = [{ x: e.x, z: e.z, id: e.id, dmg: dmg, main: true, e: e }];   // v5.6.28: 총 피해 합산(피흡 12%) · 에너지 흡수 줄기 발원
      for (const o of enemies) {
        if (o === e || o.dying || o.hp <= 0) continue;
        if (Math.hypot(o.x - e.x, o.z - e.z) <= KARINA_HARVEST.radius) {
          const extra = Math.max(1, Math.round(c.skillPow * KARINA_HARVEST.coef * rand(0.9, 1.1)));
          ccContribAdd(o, u.isLeader ? 'hero' : 'comp', Math.min(extra, Math.max(0, o.hp))); o.hp -= extra; o.flashT = 0.06; o.punchT = 0.12;
          spawnFloater(o.x, MODELS[o.kind].nativeH * uBase(o) * 0.62, o.z, String(extra), 'skill', gradeColor, o.id);
          _v5628Hits.push({ x: o.x, z: o.z, id: o.id, dmg: extra, main: false, e: o });
          if (o.hp <= 0) killEnemy(o, u);
        }
      }
      /* v5.6.28 (#71766·#71778·#71795): 손그림 4×4 플립북(3.80wu) + 에메랄드 균열 + 바닥 룬 9개(순차 점등→흡수→회수) + 피흡 12%(최대 HP 10% 상한) */
      try { v5628HarvestCast(u, c, e, _v5628Hits, _v5628Hits.reduce(function (s2, h) { return s2 + h.dmg; }, 0), hitY); } catch (errH) {}
    } else if (c.key === 'seiren') {""")

# ── 11. 불멸의 서약 부활 이벤트 — 반경 1.05wu AoE + 넉백 ─────────────────
rep('vow_revive_aoe',
    """      u.invulnT = Math.max(u.invulnT || 0, (ev.invulnRemainMs || 0) / 1000);   // 부활 후 1.0초 무적
      try { spawnVowReviveVfx(u, ev); } catch (e) {}""",
    """      u.invulnT = Math.max(u.invulnT || 0, (ev.invulnRemainMs || 0) / 1000);   // 부활 후 1.0초 무적
      /* v5.6.28 (#71809): 부활 순간 반경 1.05wu 안 적 전원 1.0× 난무 참격 피해 + 넉백 → 무사시 «검의 잔상 반구» */
      try { v5628VowReviveAoE(u, ev); } catch (e) {}
      try { spawnVowReviveVfx(u, ev); } catch (e) {}""")

# ── 12. 불멸의 서약 부활 VFX — 링·기둥·버스트 폐기 → 반구 절대 영역 ──────
rep('vow_revive_vfx',
    """function spawnVowReviveVfx(u, ev) {
  if (!u) return;
  const h = MODELS[u.kind].nativeH * uBase(u);
  spawnRing(u.x, u.z, 0xffd25a, 0.4, 3.2, 0.45, 0.05, 0.95);
  spawnBurst(u.x, h * 0.55, u.z, 0xffe9a8, 18, 1.25, 0.10, 0.42, 0.6);
  spawnPillar(u.x, u.z, uBase(u), 0xffe08a, 0.7, 0.34);
  spawnRing(u.x, u.z, 0xffd25a, 0.55, 1.0, 1.0, 0.03, 0.5, true);
  spawnFloater(u.x, h + 0.34, u.z, '불멸의 서약!', 'lvup');
  state.hitstopT = Math.max(state.hitstopT || 0, 0.06);
}""",
    """function spawnVowReviveVfx(u, ev) {
  if (!u) return;
  const h = MODELS[u.kind].nativeH * uBase(u);
  /* v5.6.28 (#71663·#71809·#71824): 구 프로시저럴 링·기둥·버스트(3.2wu) 폐기 — 위에서 떨어지는 수직 빛기둥(f3) 0%
     → 순수 무사시 «반구 절대 영역»: 바닥 황금/먹빛 원(반경 1.05wu) → 검의 잔상 반구 상승 → 다방향 난무 참격 잔상 + 황금 지면 균열 + 얇은 순흑 잉크 외곽 */
  try { v5628VowReviveCast(u, ev); } catch (err) {}
  spawnFloater(u.x, h + 0.34, u.z, '불멸의 서약!', 'lvup');
}""")

# ── 13. 검증 API A.v5628 ────────────────────────────────────────────────
api = r'''
  /* ═════════════ v5.6.28 검증 API — 히든 3인방 손그림 4×4 플립북 · 잉크 외곽 · 지면 균열 · 카리나 룬/피흡 · 검성 검의 잔상 반구 ═════════════ */
  {
  const A = window.__JIU3D__;
  const _snapFlip = (f) => ({ id: f.id, type: f.type, kind: f.kind, t: +(f.t - f.delay).toFixed(3), delay: f.delay, frame: f.frame, tick: f.tick, frames: f.sched.length, fps: f.fps, dur: +f.dur.toFixed(3), schedule: f.sched.slice(), sizeWu: f.sizeWu, x: f.x, y: f.y, z: f.z,
    opacity: +f.flipMat.uniforms.uOpacity.value.toFixed(3), inkOpacity: +f.inkMat.uniforms.uOpacity.value.toFixed(3), inkLayer: !!f.inkMat,
    rect: [+f.flipMat.uniforms.uRect.value.x.toFixed(3), +f.flipMat.uniforms.uRect.value.y.toFixed(3), +f.flipMat.uniforms.uRect.value.z.toFixed(3), +f.flipMat.uniforms.uRect.value.w.toFixed(3)],
    texW: f.flipMat.uniforms.uMap.value.image ? f.flipMat.uniforms.uMap.value.image.width : 0, inkW: f.inkMat.uniforms.uMap.value.image ? f.inkMat.uniforms.uMap.value.image.width : 0,
    screenHalfWu: f.sizeWu / 2, visible: f.flipMesh.visible && f.flipMat.uniforms.uOpacity.value > 0.01 });
  A.v5628 = {
    info: () => ({ version: 'v5.6.28', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
      consts: { seirenDiameter: V5628.SEIREN_DIAMETER, seirenJudgeRadius: V5628.SEIREN_JUDGE_RADIUS, karinaDiameter: V5628.KARINA_DIAMETER, karinaRadius: KARINA_HARVEST.radius, runeCount: V5628.KARINA_RUNES, runeRadius: V5628.KARINA_RUNE_RADIUS,
        leechPct: V5628.HARVEST_LEECH_PCT, leechCapPct: V5628.HARVEST_LEECH_CAP_PCT, swordDiameter: V5628.SWORD_DIAMETER, swordDomeRadius: V5628.SWORD_DOME_RADIUS, swordMult: V5628.SWORD_AOE_MULT, fps: V5628.FPS, hitstop: V5628.HITSTOP, zoomPunchAmp: V5628.ZOOM_PUNCH_AMP, zoomPunchDur: V5628.ZOOM_PUNCH_DUR },
      assets: Object.keys(V5628_TEX).reduce((a, k) => { const t = V5628_TEX[k]; a[k] = { w: t.image ? t.image.width : 0, h: t.image ? t.image.height : 0, loaded: !!(t.image && t.image.width) }; return a; }, {}),
      schedules: { seiren: V5628_ART.seiren.schedule.slice(), karina: V5628_ART.karina.schedule.slice(), sword_saint: V5628_ART.sword_saint.schedule.slice() },
      swordF3Used: V5628_ART.sword_saint.schedule.indexOf(3) >= 0,
      lastSeirenFx: state.lastSeirenFx || null, lastHarvest: state.lastHarvest || null, lastVowRevive: state.lastVowRevive || null,
      zoom: { punch: +(state.zoomPunch || 1).toFixed(4), peak: +(state.zoomPunchPeak || 1).toFixed(4), t: +(state.zoomPunchT || 0).toFixed(3) },
      freeze: !!state.v5628Freeze, paused: !!state.v5628Paused, listN: V5628_LIST.length, hitstopT: +(state.hitstopT || 0).toFixed(4), hitstopN: state.hitstopN || 0 }),
    list: () => V5628_LIST.map(f => {
      if (f.type === 'flip') return _snapFlip(f);
      if (f.type === 'decal') return { id: f.id, type: 'decal', kind: f.kind, t: +(f.t - f.delay).toFixed(3), delay: f.delay, opacity: +f.curOpacity.toFixed(3), sizeWu: +f.mesh.scale.x.toFixed(3), x: f.x, z: f.z, visible: f.mesh.visible, fadeStart: f.fadeStart, fadeEnd: f.fadeEnd, texW: f.mat.uniforms.uMap.value.image ? f.mat.uniforms.uMap.value.image.width : 0 };
      if (f.type === 'circle') return { id: f.id, type: 'circle', kind: f.kind, t: +(f.t - f.delay).toFixed(3), opacity: +f.curOpacity.toFixed(3), sizeWu: +f.mesh.scale.x.toFixed(3), x: f.x, z: f.z, visible: f.mesh.visible };
      if (f.type === 'dome') return { id: f.id, type: 'dome', kind: f.kind, t: +(f.t - f.delay).toFixed(3), delay: f.delay, radiusWu: f.R, rise: +(f.group.scale.y || 0).toFixed(3), alpha: +(f.arcMat.uniforms.uAlpha.value || 0).toFixed(3), shellAlpha: +(f.shellMat.uniforms.uAlpha.value || 0).toFixed(3), rimOpacity: +(f.rimMat.opacity || 0).toFixed(3), inkRimOpacity: +(f.inkRimMat.opacity || 0).toFixed(3),
        planes: f.planes.length, ribbons: f.arcs.length, arcRot: f.arcs.slice(0, 5).map(a => +a.obj.rotation.y.toFixed(3)), planeSpeed: f.planes.slice(0, 4).map(p => +p.speed.toFixed(2)), arcSpin: f.arcs.slice(0, 5).map(a => +a.spin.toFixed(2)), visible: f.group.visible, shellType: f.shellGeo.type };
      if (f.type === 'slash') return { id: f.id, type: 'slash', kind: f.kind, t: +(f.t - f.delay).toFixed(3), delay: +f.delay.toFixed(3), dur: +f.dur.toFixed(3), active: f.mesh.visible, alpha: +f.curAlpha.toFixed(3), lenWu: f.lenWu, widthWu: f.widthWu };
      if (f.type === 'runes') return { id: f.id, type: 'runes', kind: f.kind, t: +f.t.toFixed(3), n: f.n, radiusWu: f.radiusWu, visible: f.mesh.visible, reveal: Array.from({ length: f.n }, (_, i) => +f.revealAt(i).toFixed(3)), charge: Array.from({ length: f.n }, (_, i) => +f.chargeAt(i).toFixed(3)), recall: Array.from({ length: f.n }, (_, i) => +f.recallAt(i).toFixed(3)), fadeEnd: f.fadeEnd };
      if (f.type === 'beam') return { id: f.id, type: 'beam', kind: f.kind, t: +(f.t - f.delay).toFixed(3), delay: +f.delay.toFixed(3), dur: f.dur, prog: +f.curProg.toFixed(3), alpha: +f.curAlpha.toFixed(3), visible: f.mesh.visible, lenWu: f.lenWu };
      return { id: f.id, type: f.type };
    }),
    freeze: (on) => { state.v5628Freeze = !!on; return state.v5628Freeze; },
    pauseVfx: (on) => { state.v5628Paused = !!on; return state.v5628Paused; },
    setClock: (t) => { const T = Number(t) || 0; V5628_LIST.forEach(f => { f.t = T; }); updateV5628(0); return A.v5628.list(); },
    step: (dt, n) => { for (let i = 0; i < (n || 1); i++) updateV5628(Number(dt) || 0); return A.v5628.list(); },
    clear: () => { for (let i = V5628_LIST.length - 1; i >= 0; i--) { try { V5628_LIST[i].dispose(); } catch (e) {} } V5628_LIST.length = 0; return true; },
    _raw: () => V5628_LIST,
    leechCalc: (hpMax, total) => v5628LeechCalc(hpMax, total),
    nearestEnemyTo: (u) => { if (!u) return null; return enemies.filter(x => x && !x.dying && x.hp > 0).sort((a, b) => Math.hypot(a.x - u.x, a.z - u.z) - Math.hypot(b.x - u.x, b.z - u.z))[0] || null; },
    /* 세이렌 그림자 처형 — 실게임 함수 seirenExecutionStrike 를 그대로 호출 (데미지·순간이동·플립북 전부 실제 경로) */
    seirenExec: () => { const u = karinaUnit; if (!u || !u.comp) return { error: 'no_leader' }; const e = A.v5628.nearestEnemyTo(u); if (!e) return { error: 'no_enemy' }; const eh = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) * 0.62 : 0.5; const r = seirenExecutionStrike(u, e, u.comp, HERO_ACTIVE_SKILLS.seiren_clone, eh); return { exec: r, fx: state.lastSeirenFx, target: { id: e.id, kind: e.variant || e.kind, x: +e.x.toFixed(3), z: +e.z.toFixed(3) } }; },
    /* 카리나 영혼 수확 — 실게임 dealAllyHit(u, e, true) 경로 그대로 (광역 피해 + 피흡 + 플립북·룬·줄기) */
    harvestCast: () => { const u = karinaUnit; if (!u || !u.comp) return { error: 'no_leader' }; const e = A.v5628.nearestEnemyTo(u); if (!e) return { error: 'no_enemy' }; const pc = u.castSkill, ph = u.castHeroSkill, ps = u.skillName; u.castSkill = true; u.castHeroSkill = null; u.skillName = '영혼 수확'; try { dealAllyHit(u, e, true); } finally { u.castSkill = pc; u.castHeroSkill = ph; u.skillName = ps; } return { lastHarvest: state.lastHarvest, target: { id: e.id, kind: e.variant || e.kind, x: +e.x.toFixed(3), z: +e.z.toFixed(3) } }; },
    /* 검성 불멸의 서약 — 봉인(interceptLethal) 후 시계를 밀어 vow_revive 이벤트를 실게임 KS.tick 으로 발동시킨다 */
    vowSealNow: (cid) => A.debugKnightHPZero ? A.debugKnightHPZero(cid) : null,
    vowFire: (ms) => { try { A.debugShiftKnightClock(ms == null ? 3200 : ms); } catch (e) {} return { lastVowRevive: state.lastVowRevive || null, fx: A.v5628.list() }; },
    /* #71931·#71945·#71959 하단 도크 계측 — [물약]—[AUTO 1.3× 정가운데]—[아지트] · 평소 1개 · 탭 시 위로 3개 팝업 */
    dock: () => { const rc = id => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); return { cx: Math.round(r.left + r.width / 2), cy: Math.round(r.top + r.height / 2), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) }; };
      const el = document.getElementById('btnAuto'); const solo = el ? el.querySelector('.as-solo img.as-emblem') : null; const sr = solo ? solo.getBoundingClientRect() : null;
      const pot = document.querySelector('#btnPot img.dock-ic'); const pr = pot ? pot.getBoundingClientRect() : null; const agit = document.querySelector('#btnAgit img.dock-ic'); const ar = agit ? agit.getBoundingClientRect() : null;
      const pop = el ? el.querySelector('.as-pop') : null; const po = pop ? getComputedStyle(pop) : null; const prc = pop ? pop.getBoundingClientRect() : null;
      const A2 = rc('btnAuto'), P2 = rc('btnPot'), G2 = rc('btnAgit');
      return { order: Array.from(document.querySelectorAll('#dock .dock-inner > *')).map(e => e.id), mode: el ? el.getAttribute('data-mode') : null, open: el ? el.getAttribute('data-open') === '1' : false, expanded: el ? el.getAttribute('aria-expanded') : null,
        auto: A2, pot: P2, agit: G2, solo: sr ? { w: Math.round(sr.width), h: Math.round(sr.height), src: solo.getAttribute('src'), nw: solo.naturalWidth } : null, potEmblem: pr ? { w: Math.round(pr.width), h: Math.round(pr.height), nw: pot.naturalWidth } : null, agitEmblem: ar ? { w: Math.round(ar.width), h: Math.round(ar.height), nw: agit.naturalWidth } : null,
        ratio: (sr && pr) ? +(sr.width / pr.width).toFixed(3) : null, centerDelta: (A2 && P2 && G2) ? Math.abs((A2.cx - P2.cx) - (G2.cx - A2.cx)) : null,
        pop: pop ? { opacity: +po.opacity, visibility: po.visibility, pointerEvents: po.pointerEvents, rect: { x: Math.round(prc.left), y: Math.round(prc.top), w: Math.round(prc.width), h: Math.round(prc.height) }, segs: Array.from(pop.querySelectorAll('.as-seg')).map(s => ({ auto: s.dataset.auto, on: s.classList.contains('on'), x: Math.round(s.getBoundingClientRect().left), y: Math.round(s.getBoundingClientRect().top), w: Math.round(s.getBoundingClientRect().width) })) } : null,
        autoSel: state.v5628AutoSel || null, autoState: state.v5628Auto || null }; },
    /* #71907·#71975: 좌상단 미니 상태창 스킬 4×1 한 줄 + 3D 필드 탭 장비 오픈 측정 */
    skillGrid: () => { const out = {}; [['leader', '#msSkillGrid'], ['comp', '#mscSkillGrid']].forEach(pr => { const g = document.querySelector(pr[1]); if (!g) return; const gr = g.getBoundingClientRect(); const cs = getComputedStyle(g);
      const q = Array.from(g.querySelectorAll('.ms-q')).map(e => { const r = e.getBoundingClientRect(); const im = e.querySelector('img.ms-qic'); return { q: e.getAttribute('data-q'), kind: e.getAttribute('data-kind'), cls: e.className, w: Math.round(r.width), h: Math.round(r.height), left: Math.round(r.left), top: Math.round(r.top), img: im ? im.getAttribute('src') : null, nw: im ? im.naturalWidth : 0 }; });
      out[pr[0]] = { display: cs.display, dir: cs.flexDirection, w: Math.round(gr.width), h: Math.round(gr.height), rows: new Set(q.map(x => x.top)).size, cols: new Set(q.map(x => x.left)).size, n: q.length, items: q }; }); return out; },
    /* 3D 필드 아군 탭 → 장비 휠 (#71975·#71984) */
    allyRect: (idx) => { const u = partyUnits[idx | 0]; if (!u) return null; const r = allyScreenRect(u); const M = MODELS[u.kind]; return r ? { idx: idx | 0, cid: u.comp ? u.comp.id : null, key: u.comp ? u.comp.key : null, x: Math.round((r.x0 + r.x1) / 2), y: Math.round((r.y0 + r.y1) / 2), r: { x0: Math.round(r.x0), y0: Math.round(r.y0), x1: Math.round(r.x1), y1: Math.round(r.y1) }, h: M ? +(M.nativeH * uBase(u)).toFixed(2) : null } : null; },
    gearState: () => ({ open: !!document.getElementById('gearWheel') && !document.getElementById('gearWheel').hidden, wearer: state.bagWearer || null, last: state.lastGearOpen || null, via: state.lastGearOpenVia || null }),
    zoomPeak: () => ({ punch: +(state.zoomPunch || 1).toFixed(4), peak: +(state.zoomPunchPeak || 1).toFixed(4), t: +(state.zoomPunchT || 0).toFixed(3), frustumH: +(state.frustumH || 0).toFixed(4), baseFrustumH: +(2 * TAN_H * state.camDist).toFixed(4) }),
    leader: () => karinaUnit && karinaUnit.comp ? ({ key: karinaUnit.comp.key, name: karinaUnit.comp.name, id: karinaUnit.comp.id, hp: +karinaUnit.hp.toFixed(2), hpMax: karinaUnit.comp.hpMax, skillPow: karinaUnit.comp.skillPow, x: +karinaUnit.x.toFixed(3), z: +karinaUnit.z.toFixed(3), alive: !!karinaUnit.alive, sealed: !!karinaUnit.sealed, mp: Math.round(karinaUnit.mp), pr: +((karinaUnit.x - state.camX) * (innerWidth / Math.max(0.001, 2 * TAN_H * state.camDist * (innerWidth / innerHeight)))).toFixed(1) }) : null,
    setLeaderHp: (hp) => { if (!karinaUnit || !karinaUnit.comp) return null; karinaUnit.hp = Math.max(1, Math.min(karinaUnit.comp.hpMax, Number(hp) || 1)); return +karinaUnit.hp.toFixed(2); },
    enemies: () => enemies.filter(e => e && !e.dying && e.hp > 0).map(e => ({ id: e.id, kind: e.variant || e.kind, x: +e.x.toFixed(3), z: +e.z.toFixed(3), hp: Math.round(e.hp), hpMax: Math.round(e.hpMax), kbT: +(e.kbT || 0).toFixed(3), kbDrift: +(e.kbDrift || 0).toFixed(3), kbv: [+(e.kbvx || 0).toFixed(2), +(e.kbvz || 0).toFixed(2)] })),
    fxKinds: () => { const b = {}; fxList.forEach(f => { b[f.kind] = (b[f.kind] || 0) + 1; }); return b; },
    hitstopNow: () => +(state.hitstopT || 0).toFixed(4),
    /* 실게임 경로 확인용 — isSkill 블록(스킬 VFX 스위치)을 그대로 타고 dealAllyHit 실행 */
    fakeCast: (heroSkillId) => { const u = karinaUnit; if (!u || !u.comp) return { error: 'no_leader' }; const e = A.v5628.nearestEnemyTo(u); if (!e) return { error: 'no_enemy' }; const pc = u.castSkill, ph = u.castHeroSkill, ps = u.skillName; u.castSkill = true; u.castHeroSkill = heroSkillId || null; try { dealAllyHit(u, e, true); } finally { u.castSkill = pc; u.castHeroSkill = ph; u.skillName = ps; } return { ok: true, fx: A.v5628.fxKinds(), lastSeirenFx: state.lastSeirenFx || null, lastHarvest: state.lastHarvest || null }; },
    /* 줌 펀치 곡선 실측 — 실게임 updateCamera 를 1/60s 고정 스텝으로 구동(헤드리스 SwiftShader 프레임이 0.28s 펄스보다 느려서) */
    zoomSim: () => { state.zoomPunchT = V5628.ZOOM_PUNCH_DUR; state.zoomPunchDur = V5628.ZOOM_PUNCH_DUR; state.zoomPunchAmp = V5628.ZOOM_PUNCH_AMP; state.zoomPunchPeak = 1; const out = []; const base = 2 * TAN_H * state.camDist; for (let i = 0; i <= 20; i++) { updateCamera(0, 1 / 60); out.push({ t: +((i + 1) / 60).toFixed(3), punch: +(state.zoomPunch || 1).toFixed(4), frustumH: +(state.frustumH || 0).toFixed(4), zoomRatio: +((state.frustumH || base) ? base / state.frustumH : 1).toFixed(4) }); if (state.zoomPunchT <= 0) break; } return { base: +base.toFixed(4), peak: +(state.zoomPunchPeak || 1).toFixed(4), curve: out, after: +(state.zoomPunch || 1).toFixed(4) }; },
  };
  }
'''
rep('api_v5628', "\nboot();\n})();\n</script>", api + "\nboot();\n})();\n</script>")

if '--check' in sys.argv:
    print('CHECK ONLY — would apply', len(log), 'patches')
    sys.exit(0)

open(IDX, 'w', encoding='utf-8').write(src)
out = {'at': __import__('time').strftime('%Y-%m-%d %H:%M:%S'), 'patches': log, 'before_sha1': hashlib.sha1(orig.encode('utf-8')).hexdigest(), 'after_sha1': hashlib.sha1(src.encode('utf-8')).hexdigest(), 'bytes': len(src.encode('utf-8'))}
json.dump(out, open(f'{ROOT}/shots_v5_6_28/_work/patch_5628_log.json', 'w'), ensure_ascii=False, indent=1)
print('PATCHED', len(log), 'patches ·', len(src.encode('utf-8')), 'bytes · sha1', out['after_sha1'])
