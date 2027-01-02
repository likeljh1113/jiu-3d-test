#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.50 패치 — UAL CC0 26본 모캡 · 빙룡/화룡 · 어미거미/여왕개미 리깅 크리처 · 초반 P0 가드 · 상점 NPC 충돌 제거 · 3단계 도로 우선 A*."""
import os, sys, json, shutil

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = os.path.join(ROOT, 'shots_v5_6_50', '_work')
SRC = os.path.join(ROOT, 'index.html')
MOD = os.path.join(W, 'v5650_module.js')
BACKUP = os.path.join(W, 'index_v5649_BEFORE.html')

html = open(SRC, encoding='utf-8').read()
if not os.path.exists(BACKUP):
    shutil.copyfile(SRC, BACKUP)
orig_len = len(html)
log = []


def rep(old, new, n=1, tag=''):
    global html
    c = html.count(old)
    if c != n:
        raise SystemExit('PATCH FAIL [%s]: expected %d got %d :: %r' % (tag, n, c, old[:140]))
    html = html.replace(old, new)
    log.append('%s OK (%d)' % (tag, n))


# ── 1) 버전 문자열 v5.6.49 → v5.6.50 ──
rep('<title>《JIU ONLINE》 3D · v5.6.49 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.50 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.49</span>', '<span class="hud-badge">3D · v5.6.50</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.49</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.50</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.49 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.49 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.50 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.50 · ' + label);", 1, 'title_fn')

# ── 2) 캐시버스트 ?v=5649 → ?v=5650 ──
c49 = html.count('?v=5649')
if c49 < 50:
    raise SystemExit('cachebust count too low: %d' % c49)
html = html.replace('?v=5649', '?v=5650')
log.append('cachebust ?v=5649→5650 OK (%d)' % c49)

# ── 3) 신규 스크립트 (UAL 리타겟 r128 드롭인 · 도로 비용 그리드 3맵) ──
anchor_dragon_js = '<script src="assets/jiu3d_fire_dragon_emissive_v5642.js?v=5650"></script>'
rep(anchor_dragon_js,
    anchor_dragon_js + '\n<!-- v5.6.50: CC0 Quaternius UAL 리타겟 드롭인(r128) + bridge·highway·silver_citadel 도로 비용 그리드 -->\n<script src="assets/anim/retarget_ual_r128.js?v=5650"></script>\n<script src="assets/road_cost_v5650.js?v=5650"></script>', 1, 'script_tags')

# ── 4) 크리처 2종 리깅 GLB 교체 (MODELS) ──
rep("abyssal_broodmother_boss: { key: 'abyssal_broodmother_boss', label: '심연의 어미거미', short: '심연의 어미거미', sex: 'f', grade: 'monster', cm: 270, base: 1.688, nativeH: 0.723, halfW: 0.500, rigged: false, eager: false, url: 'assets/abyssal_broodmother_boss_h35_opt.glb', bytes: 877056, tris: 19406 },",
    "abyssal_broodmother_boss: { key: 'abyssal_broodmother_boss', label: '심연의 어미거미', short: '심연의 어미거미', sex: 'f', grade: 'monster', cm: 270, base: 1.7214, nativeH: 0.7086, halfW: 0.500, rigged: true, eager: false, url: 'assets/abyssal_broodmother_boss_h35_opt.glb?v=5650', bytes: 991720, tris: 19406 },   /* v5.6.50 #89095: Tripo 크리처 리깅 46본 교체(0.95 MB) · 리깅 bbox 0.98× 정규화 보정 world_scale ×1.0198 → base 1.688→1.7214 · nativeH 0.723→0.7086 */", 1, 'model_spider')
rep("amber_queen_ant_boss: { key: 'amber_queen_ant_boss', label: '호박 여왕개미', short: '호박 여왕개미', sex: 'f', grade: 'monster', cm: 260, base: 1.625, nativeH: 1.000, halfW: 0.479, rigged: false, eager: false, url: 'assets/amber_queen_ant_boss_h35_opt.glb', bytes: 808896, tris: 19412 },",
    "amber_queen_ant_boss: { key: 'amber_queen_ant_boss', label: '호박 여왕개미', short: '호박 여왕개미', sex: 'f', grade: 'monster', cm: 260, base: 1.6586, nativeH: 0.9797, halfW: 0.479, rigged: true, eager: false, url: 'assets/amber_queen_ant_boss_h35_opt.glb?v=5650', bytes: 926804, tris: 19412 },   /* v5.6.50 #89095: Tripo 크리처 리깅 52본 교체(0.88 MB) · 리깅 bbox 0.98× 정규화 보정 world_scale ×1.0207 → base 1.625→1.6586 · nativeH 1.000→0.9797 */", 1, 'model_ant')

# ── 5) RIGGED_KEYS + MOTION_CLASS ──
rep("'winter_boss_dragon', 'fire_dragon'];   // v5.6.42: 화룡(51본 · 8.594×)",
    "'winter_boss_dragon', 'fire_dragon', 'abyssal_broodmother_boss', 'amber_queen_ant_boss'];   // v5.6.50 #89095: 어미거미(46본 · 1.7214×) · 여왕개미(52본 · 1.6586×) · v5.6.42: 화룡(51본 · 8.594×)", 1, 'rigged_keys')
rep("winter_boss_dragon: 'boss', fire_dragon: 'boss',   /* v5.6.42: 화룡 */",
    "winter_boss_dragon: 'boss', fire_dragon: 'boss', abyssal_broodmother_boss: 'boss', amber_queen_ant_boss: 'boss',   /* v5.6.50 #89095: 어미거미·여왕개미 리깅 크리처 */   /* v5.6.42: 화룡 */", 1, 'motion_class')

# ── 6) setupRig 훅 + _rigKey ──
rep("function setupRig(key, gltf) {\n  const root = gltf.scene;\n  const info = buildRigInfo(root);\n  RIG_TEMPLATES[key] = { root, info };\n",
    "function setupRig(key, gltf) {\n  const root = gltf.scene;\n  const info = buildRigInfo(root);\n  RIG_TEMPLATES[key] = { root, info };\n  info._rigKey = key;   /* v5.6.50: 템플릿 키 기록 (UAL 모캡 · 크리처 본 모션 라우팅) */\n  try { if (typeof v5650OnRigSetup === 'function') v5650OnRigSetup(key, info, root); } catch (eV50s) {}\n", 1, 'setupRig_hook')

# ── 7) makeRigInstance — 인스턴스 info 에 _rigKey ──
rep("  const info = buildRigInfo(root);\n  const rig = { kind: key, root, info, mats, cloned: true };",
    "  const info = buildRigInfo(root); info._rigKey = key;   /* v5.6.50: UAL/크리처 라우팅 키 */\n  const rig = { kind: key, root, info, mats, cloned: true };", 1, 'makeRigInstance_rigkey')

# ── 8) makeVisualUnit — 메인 씬 유닛에만 UAL/크리처 표식 ──
rep("  const slashMat = new THREE.MeshBasicMaterial({ color: opts.slashColor != null ? opts.slashColor : 0x5ff0e0, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });\n  const slash = new THREE.Mesh(opts.enemy ? slashGeoEnemy : slashGeo, slashMat);\n  if (kind === 'karina') slash.position.set(0, 0.66, 0.28);",
    "  /* v5.6.50: 메인 씬 유닛 표식 — UAL 모캡 믹서 / 크리처 전용 본 포즈 대상 (아지트·소환 연출·합성 연출 클론은 제외) */\n  try { if (rig && rig.info) { rig.info.__ualUnit = true; if (rig.info._rigKey && typeof V5650_CREATURE_KEYS !== 'undefined' && V5650_CREATURE_KEYS.indexOf(rig.info._rigKey) >= 0) rig.info._v5650Kind = rig.info._rigKey; } } catch (eV50f) {}\n  const slashMat = new THREE.MeshBasicMaterial({ color: opts.slashColor != null ? opts.slashColor : 0x5ff0e0, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });\n  const slash = new THREE.Mesh(opts.enemy ? slashGeoEnemy : slashGeo, slashMat);\n  if (kind === 'karina') slash.position.set(0, 0.66, 0.28);", 1, 'makeVisualUnit_flag')

# ── 9) poseKarina — 크리처 분기 + UAL 믹서 소유 분기 ──
rep("  if (!rig || !rig.bones || !rig.bones.Hips) return;\n  const style = motionClassOf(kind);",
    "  /* v5.6.50 #89125/#89095 — 크리처(빙룡·화룡·어미거미·여왕개미) 전용 절차 본 모션 (mixamorig Hips 없음) */\n  if (rig && rig._v5650Kind && typeof v5650CreaturePose === 'function') { try { v5650CreaturePose(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, combo, pp, isEnemyTeam, act); } catch (eCr50) {} return; }\n  if (!rig || !rig.bones || !rig.bones.Hips) return;\n  /* v5.6.50 #89165/#89220 — CC0 UAL 26본 모캡 믹서 소유 분기: 활성이면 절차·v5649 포즈가 bone.quaternion·Hips.position 을 덮어쓰지 않는다 */\n  if (rig && rig.__ualUnit && typeof v5650UalDrive === 'function') { try { if (v5650UalDrive(rig, t, moving, ph, ws, w, k, kind, dir, flinch, run, cb, ap, allyTeam, act)) return; } catch (eUal50) {} }\n  const style = motionClassOf(kind);", 1, 'poseKarina_split')

# ── 10) animateKarina — 사망·부활 전신 기울기 게이트(UAL·크리처는 클립/본 포즈가 담당) + 봉인 절차 강제 ──
rep("""    const _p49d = clamp((u.dieT || 0) / 1.0, 0, 1), _tip49 = smooth01(clamp((_p49d - 0.26) / 0.60, 0, 1));
    u.inner.position.set(0, 0.05 - 0.08 * _p49d, 0);
    u.inner.rotation.set(-1.38 * _tip49, 0, 0);
    u.inner.scale.setScalar(s * (1 - 0.08 * _p49d));""",
    """    const _p49d = clamp((u.dieT || 0) / 1.0, 0, 1), _tip49 = smooth01(clamp((_p49d - 0.26) / 0.60, 0, 1));
    const _alt50d = (typeof v5650AltOwner === 'function') && v5650AltOwner(u.rig && u.rig.info);
    if (_alt50d) { u.inner.position.set(0, 0, 0); u.inner.rotation.set(0, 0, 0); }
    else { u.inner.position.set(0, 0.05 - 0.08 * _p49d, 0); u.inner.rotation.set(-1.38 * _tip49, 0, 0); }
    u.inner.scale.setScalar(s * (1 - 0.08 * _p49d));""", 1, 'anim_death_enemy_gate')
rep("""    const _p49a = clamp((u.v5649DeadT || 0) / 0.9, 0, 1), _tip49a = smooth01(clamp((_p49a - 0.25) / 0.65, 0, 1));
    u.inner.position.set(0, 0.05 - 0.06 * _p49a, 0);
    u.inner.rotation.set(-1.38 * _tip49a, 0, 0);
    u.inner.scale.setScalar(s);""",
    """    const _p49a = clamp((u.v5649DeadT || 0) / 0.9, 0, 1), _tip49a = smooth01(clamp((_p49a - 0.25) / 0.65, 0, 1));
    const _alt50a = (typeof v5650AltOwner === 'function') && v5650AltOwner(u.rig && u.rig.info);
    if (_alt50a) { u.inner.position.set(0, 0, 0); u.inner.rotation.set(0, 0, 0); }
    else { u.inner.position.set(0, 0.05 - 0.06 * _p49a, 0); u.inner.rotation.set(-1.38 * _tip49a, 0, 0); }
    u.inner.scale.setScalar(s);""", 1, 'anim_death_ally_gate')
rep("    if (u.rig && u.rig.info) { try { poseKarina(u.rig.info, t, false, 0, 0, 0, 0, motionKindOf(u), 1, 0, 0, 0); } catch (e) {} }\n    return;\n  }\n  let moving = u.moving && state.view === 'battle';",
    "    if (u.rig && u.rig.info) { try { u.rig.info._v5650Proc = true; poseKarina(u.rig.info, t, false, 0, 0, 0, 0, motionKindOf(u), 1, 0, 0, 0); } catch (e) {} finally { try { u.rig.info._v5650Proc = false; } catch (e50p2) {} } }   /* v5.6.50: 봉인 포즈는 절차 강제 */\n    return;\n  }\n  let moving = u.moving && state.view === 'battle';", 1, 'anim_sealed_proc')
rep("  if (_v49act) {\n    try {\n      const _an49 = _v49act.name, _ap49 = _v49act.p == null ? 0 : _v49act.p;",
    "  if (_v49act && !((typeof v5650AltOwner === 'function') && v5650AltOwner(u.rig && u.rig.info))) {   /* v5.6.50: UAL·크리처는 death/revive 클립·본 포즈가 담당 */\n    try {\n      const _an49 = _v49act.name, _ap49 = _v49act.p == null ? 0 : _v49act.p;", 1, 'anim_v49act_gate')

# ── 11) animateFrame — 공유 AnimationMixer 일괄 갱신 ──
rep("  // 3D 오라\n  if (karinaSoulAura) {",
    "  /* v5.6.50: 공유 AnimationMixer 일괄 갱신 — 방금 animateUnit 이 재생·전환한 UAL 모캡 클립을 본에 반영 */\n  try { if (typeof JiuUal !== 'undefined' && JiuUal && typeof JiuUal.update === 'function') JiuUal.update(dt); } catch (eUalUp50) {}\n  // 3D 오라\n  if (karinaSoulAura) {", 1, 'animateFrame_ual_update')

# ── 12) 도로 비용 — island 외 주력 맵 즉시 로드 + 오프로드 4.0× ──
rep("  } catch (eC2) { NAV_COST = null; NAV_HARD = null; }\n  const comp = new Int32Array(nw * nh);",
    "  } catch (eC2) { NAV_COST = null; NAV_HARD = null; }\n  /* v5.6.50 #89335: island 외 주력 맵(bridge · highway · silver_citadel) — 도로 색/보도블록 픽셀 휴리스틱 도로 비용 그리드를 nav 빌드 즉시 로드 */\n  if (!NAV_COST) { try { if (typeof v5650WireRoadCost === 'function') v5650WireRoadCost(maskMapKey, nw, nh, open); } catch (eRC50) {} }\n  const comp = new Int32Array(nw * nh);", 1, 'nav_road_wire')
rep("const NAV_COST_VAL = [0, 0.15, 1.0, 1.35, 3.0, 999];   /* v5.6.49 #88980: 도로 정중앙 0.45× → 0.15× */",
    "const NAV_COST_VAL = [0, 0.15, 4.0, 0.45, 12.0, 999];   /* v5.6.50 #89335: 도로 0.15× vs 오프로드 4.0× (26.7배) · 도로×위험 0.45 · 풀밭×위험 12.0 · 보스 999 */", 1, 'nav_cost_val')
rep("function navFindPath(x0, z0, x1, z1, r) {\n  if (!NAV_READY || !navMapOn()) return null;",
    "function navFindPath(x0, z0, x1, z1, r) {\n  /* v5.6.50 #89335/#89346/#89363: 3단계 도로 우선 A* — ① 숲/오프로드→최인접 도로 ② 도로 0.15× vs offroad 4.0× (지름길 컷팅 0) ③ 도로→최종 목적지 */\n  if (NAV_COST && NAV_READY && typeof v5650NavFindPath === 'function') { try { const _p50 = v5650NavFindPath(x0, z0, x1, z1, r); if (_p50 && _p50.length >= 2) return _p50; } catch (e50n) {} }\n  if (!NAV_READY || !navMapOn()) return null;", 1, 'navFindPath_3stage')

# ── 13) P0 #89299/#89304 ① 초반 스타터 지급 상향 ──
rep("    lumen: 0, kills: 0,", "    lumen: 500, kills: 0,   /* v5.6.50 #89299/#89304: 초반 무자본 방지 스타터 루멘 0→500 */", 1, 'starter_lumen')
rep("    pots: { red: 15, hi: 0, clear: 10, green: 5 }, scrolls: { weapon: 2, armor: 2, jewel: 0 }, stones: 2, returnScrolls: 0, teleportScrolls: 0, clearUntil: 0, restockCfg: { red: 50, hi: 15, green: 5, clear: 5, tele: 3, ret: 3 },",
    "    pots: { red: 50, hi: 0, clear: 10, green: 5 }, scrolls: { weapon: 2, armor: 2, jewel: 0 }, stones: 2, returnScrolls: 5, teleportScrolls: 0, clearUntil: 0, restockCfg: { red: 50, hi: 15, green: 5, clear: 5, tele: 3, ret: 3 },   /* v5.6.50 #89299/#89304: 빨간 물약 15→50 · 귀환 주문서 0→5 */", 1, 'starter_pots')

# ── 14) P0 #89299/#89304 ② 무자본 물약 구매 실패 가드 (자동 귀환 FSM) ──
rep("      const r = v5629RestockPotions(); ar.data.potBought = r; ar.data.spent += r.spent || 0;\n      ar.data.events.push({ t: +ar.timer.toFixed(2), type: 'restock_potions', bought: r.bought, spent: r.spent, boughtTotal: r.boughtTotal });",
    "      const r = v5629RestockPotions(); ar.data.potBought = r; ar.data.spent += r.spent || 0;\n      ar.data.events.push({ t: +ar.timer.toFixed(2), type: 'restock_potions', bought: r.bought, spent: r.spent, boughtTotal: r.boughtTotal });\n      /* v5.6.50 #89299/#89304: 루멘 부족으로 물약 0개 구매 → 마을 HP 100% 회복 + 15초 쿨 + Lv.1~3 초급 사냥터 우선 복귀 */\n      const _brk50 = (typeof v5650BrokeGuardPot === 'function') ? v5650BrokeGuardPot(r, ar, D) : null;\n      if (_brk50 && _brk50.guard) { ar.phase = 'scrollPause'; ar.timer = V5629.AR_PAUSE_SEC; state.autoReturn.walkTarget = null; return true; }", 1, 'broke_guard_pot')
rep("  if (ar.phase === 'scrollPause') {\n    state.autoReturn.walkTarget = null; karinaUnit.moving = false; karinaUnit.walkSpeed = 0; karinaUnit.curSpd = 0;\n    if (ar.timer === 0) { const s = v5629TownMerchantWorld(D.townId, 'scroll'); if (s) karinaUnit.targetYaw = Math.atan2(s.x - karinaUnit.x, s.z - karinaUnit.z); }\n    ar.timer += dt;\n    if (ar.timer >= V5629.AR_PAUSE_SEC) {\n      const r = v5629RestockScrolls();",
    "  if (ar.phase === 'scrollPause') {\n    state.autoReturn.walkTarget = null; karinaUnit.moving = false; karinaUnit.walkSpeed = 0; karinaUnit.curSpd = 0;\n    if (ar.timer === 0) { const s = v5629TownMerchantWorld(D.townId, 'scroll'); if (s) karinaUnit.targetYaw = Math.atan2(s.x - karinaUnit.x, s.z - karinaUnit.z); }\n    ar.timer += dt;\n    if (ar.timer >= V5629.AR_PAUSE_SEC) {\n      /* v5.6.50 #89299/#89304: 무자본 가드 발동 프레임 — 주문서 상인 생략, 초급 사냥터 복귀 + 15초 쿨타임 */\n      if (D.v5650Broke) { try { if (typeof v5650BrokeGuardReturn === 'function' && v5650BrokeGuardReturn(ar, D)) return true; } catch (eBR50) {} }\n      const r = v5629RestockScrolls();", 1, 'broke_guard_return')

# ── 15) #89325 상점 NPC 주변 이동불가 충돌 반경 제거 (건물 벽 walk=0 은 마스크 유지) ──
rep("    const hitR = Math.max(0.07, (def.hitRadiusMaster || 9) * span);\n    const col = { type: 'circle', x: x, z: z, r: hitR };\n    COLLIDERS.push(col);",
    "    /* v5.6.50 #89325: NPC 주변 이동불가 충돌 반경 제거 — 상점 앞을 자유롭게 통과·접근·구매 (실제 건물 본체 벽은 마스크 walk=0 그대로) */\n    const hitR = Math.max(0.07, (def.hitRadiusMaster || 9) * span);\n    const col = { type: 'circle', x: x, z: z, r: hitR, npcNonBlocking: true };", 1, 'npc_collider_off')

# ── 16) v5650 모듈 삽입 (v5.6.49 블록 직전 · 상위 스코프 함수 선언) ──
mod = open(MOD, encoding='utf-8').read()
depth = 0; i = 0
while i < len(mod) - 1:
    if mod[i:i + 2] == '/*':
        if depth > 0:
            raise SystemExit('NESTED BLOCK COMMENT in module at %d' % i)
        depth += 1; i += 2; continue
    if mod[i:i + 2] == '*/':
        if depth == 0:
            raise SystemExit('STRAY */ in module at %d' % i)
        depth -= 1; i += 2; continue
    i += 1
if depth != 0:
    raise SystemExit('UNCLOSED BLOCK COMMENT in module')
anchor49 = '/* ═════════════ v5.6.49 — 리니지W급 Mixamo 65본 0크레딧 액션 모션 세트 (신규 17종) + 5등급 스킬 VFX 지름 표준 ═════════════ */'
rep(anchor49, mod + '\n' + anchor49, 1, 'module_insert')

open(SRC, 'w', encoding='utf-8').write(html)
log.append('written %s (%d → %d chars)' % (SRC, orig_len, len(html)))
with open(os.path.join(W, 'patch_v5650_log.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(log) + '\n')
print('\n'.join(log))
