#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.24 → v5.6.25 통합 패치 (0 크레딧)
  ① 빈 15평 아지트 여관방 + 진짜 내 동료 2D 누끼 동적 배치 (출격 2 + 대기 4 = 최대 6명)
  ② [전투력순]/[등급순] 만석 시 즉시 교체 (리더 고정)
  ③ 10초 리더 판단 — seenZones localStorage 영구화 · 시트/아지트/가방 열림 중 차단(보류) · 일반 소문 비차단 토스트
  ④ 전 6맵 스토리 갈림길 서사 팩 (island+continent UMD) — 비차단 배너 · 10초 성격 자동 선택 · 보스 직접 확인 모달
  ⑤ [잡으면서 가기] vs [그냥 달려가기] 실제 이동 AI (fight/rush)
  ⑥ 45° 직교 Z축 체감 보속 보정 ISO_Z_SPD_MUL = 1.28
  ⑦ 전 캐릭터 목록 정렬 5종 + 등급 필터 칩 (동료 · 편성 상세/대기 선택 · 아지트 대원 · 원정)
"""
import io, sys

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
H = '/workspace/work/jiu-3d-test-ghpages/assets/jiu3d_hideout_v5617.js'

# ══════════════════════════════════════════════════════════════════════
#  PART A — index.html
# ══════════════════════════════════════════════════════════════════════
s = io.open(P, encoding='utf-8').read()
orig_len = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[{label}] expected {n} occurrence(s), got {c} :: {old[:100]!r}'
    s = s.replace(old, new)
    log.append((label or old[:40], n))


# ── 1. 버전 문자열 v5.6.24 → v5.6.25 (UI 4곳) ─────────────────────────
rep('<title>《JIU ONLINE》 3D · v5.6.24 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.25 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.24</span>', '<span class="hud-badge">3D · v5.6.25</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.24</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.25</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.24 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.24 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.25 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.25 · ' + label);", 1, 'doctitle')

# ── 2. 스크립트 적재: 전 6맵 갈림길 모듈 2종 + 아지트 모듈 v=5625 ──────
rep('<script src="assets/jiu3d_hideout_v5617.js?v=5617"></script>',
    '<script src="assets/jiu3d_hideout_v5617.js?v=5625"></script>', 1, 'hideout-script')
rep('<script src="assets/jiu3d_continent_v5621.js?v=5621"></script>\n<script>\n(() => {',
    '<script src="assets/jiu3d_continent_v5621.js?v=5621"></script>\n'
    '<!-- v5.6.25: 전 6맵 스토리 갈림길 서사 팩 — ① 태초의 섬 7단계·14구역 + 나머지 5맵 19단계·39구역 (0 크레딧 · ?v=5625) -->\n'
    '<script src="assets/jiu3d_island_crossroads_v1.js?v=5625"></script>\n'
    '<script src="assets/jiu3d_continent_crossroads_v1.js?v=5625"></script>\n'
    '<script>\n(() => {', 1, 'crossroads-scripts')

# ── 3. 아지트 무대에 동적 누끼 레이어 추가 ─────────────────────────────
rep('    <div class="hr-stage-shade" aria-hidden="true"></div>\n  </div>',
    '    <div class="hr-stage-shade" aria-hidden="true"></div>\n'
    '    <!-- v5.6.25: 빈 15평 방 — 진짜 내 동료 2D 전신 누끼 6자리 동적 배치 (출격 2 + 대기 4) -->\n'
    '    <div class="hr-actors" id="agitActors" aria-hidden="true"></div>\n  </div>', 1, 'hideout-actors-dom')

# ── 4. CSS (v5625Css) — 기존 </style>\n</style> 뒤에 삽입 ───────────────
CSS = r'''
<!-- v5.6.25: 빈 15평 아지트 누끼 배치 · 갈림길 비차단 배너 · 이동 모드 · 목록 정렬/등급 필터 (0 크레딧 · ?v=5625) -->
<style id="v5625Css">
/* ── ① 빈 15평 아지트 — 내 동료 2D 누끼 동적 배치 ── */
#agitStage .hr-actors{position:absolute;z-index:2;pointer-events:none;overflow:visible}
#agitStage .hr-actor{position:absolute;display:flex;flex-direction:column;align-items:center;transform:translate(-50%,-100%);width:15.5%;pointer-events:none}
#agitStage .hr-actor img{width:100%;height:auto;display:block;filter:drop-shadow(0 5px 7px rgba(0,0,0,.68));-webkit-user-drag:none;user-select:none}
#agitStage .hr-actor .hr-actor-fb{display:flex;align-items:center;justify-content:center;width:100%;aspect-ratio:3/4;font-family:Hahmlet,Pretendard,serif;font-size:34px;font-weight:800;color:var(--gc,#cfd6e2);opacity:.82}
#agitStage .hr-actor .hr-actor-tag{margin-top:-3px;display:flex;flex-direction:column;align-items:center;gap:0;line-height:1.08;padding:1px 7px 2px;border-radius:8px;background:linear-gradient(180deg,rgba(8,11,15,.62),rgba(8,11,15,.9));border:1px solid color-mix(in srgb,var(--gc,#cfd6e2) 62%,transparent);box-shadow:0 3px 9px rgba(0,0,0,.55)}
#agitStage .hr-actor .hr-actor-tag b{font-size:10.5px;font-weight:900;color:#f7f1de;white-space:nowrap;text-shadow:0 1px 2px #000}
#agitStage .hr-actor .hr-actor-tag i{font-style:normal;font-size:8.5px;font-weight:800;color:#c7d2c9;white-space:nowrap}
#agitStage .hr-actor.leader .hr-actor-tag{border-color:rgba(255,210,90,.92)}
#agitStage .hr-actor.leader .hr-actor-tag i{color:#ffd98a}
#agitStage .hr-actor.party .hr-actor-tag i{color:#8ff5d6}
#agitRoom .hr-chip em.hr-chip-sub{font-style:normal;font-size:8.5px;font-weight:800;color:#9fb0a6;margin-left:4px;letter-spacing:0}
#agitPartyBar .hr-ps-note.ok{color:#9fe6c4}

/* ── ④ 갈림길 비차단 배너 + 이동 모드 + 보스 직접 확인 모달 ── */
#xrBanner{position:fixed;left:50%;top:50px;transform:translateX(-50%);z-index:64;width:min(700px,calc(100vw - 20px));max-height:calc(100vh - 180px);overflow:auto;
  border-radius:15px;border:1px solid rgba(255,214,120,.55);background:linear-gradient(180deg,rgba(14,17,22,.94),rgba(8,10,14,.92));
  box-shadow:0 14px 34px rgba(0,0,0,.6),0 0 22px -10px rgba(255,206,110,.7);padding:10px 12px 11px;color:#f1ead8;pointer-events:auto;-webkit-overflow-scrolling:touch}
#xrBanner[hidden]{display:none}
#xrBanner .xr-head{display:flex;align-items:center;gap:8px}
#xrBanner .xr-kick{font-size:10px;font-weight:900;letter-spacing:.1em;color:#ffd98a}
#xrBanner .xr-timer{margin-left:auto;font-size:11px;font-weight:900;color:#9fe6c4;border:1px solid rgba(120,220,180,.45);border-radius:8px;padding:1px 7px;background:rgba(8,22,18,.7)}
#xrBanner .xr-timer.over{color:#ffb9a8;border-color:rgba(255,140,120,.6)}
#xrBanner .xr-title{margin:3px 0 2px;font-family:Hahmlet,Pretendard,serif;font-size:17px;font-weight:800;color:#fff6dc;text-shadow:0 2px 6px #000}
#xrBanner .xr-open{font-size:11.5px;font-weight:700;color:#c9d2ca;line-height:1.35}
#xrBanner .xr-cues{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:7px 0 0}
#xrBanner .xr-cue{border-radius:9px;border:1px solid rgba(160,175,165,.25);background:rgba(255,255,255,.03);padding:4px 7px;min-width:0}
#xrBanner .xr-cue i{display:block;font-style:normal;font-size:8.5px;font-weight:900;letter-spacing:.08em;color:#8fd8c0}
#xrBanner .xr-cue span{display:block;font-size:10px;font-weight:700;color:#cfd6ce;line-height:1.3}
#xrBanner .xr-rumor{margin:7px 0 0;padding:6px 8px;border-radius:9px;border-left:3px solid #c8a45c;background:rgba(60,45,18,.35);font-size:11px;font-weight:700;color:#e9dfc2;line-height:1.35}
#xrBanner .xr-rumor i{font-style:normal;font-weight:900;color:#ffd98a;margin-right:5px}
#xrBanner .xr-q{margin:7px 0 0;font-size:12.5px;font-weight:800;color:#f7efd8;line-height:1.35}
#xrBanner .xr-opts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
#xrBanner .xr-opt{flex:1 1 190px;min-width:0;display:flex;flex-direction:column;align-items:flex-start;gap:1px;text-align:left;padding:7px 10px;border-radius:11px;border:1px solid rgba(200,170,90,.5);background:linear-gradient(180deg,rgba(30,34,28,.92),rgba(12,14,12,.92));color:#f4ecd6;font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
#xrBanner .xr-opt:hover{border-color:#ffd98a;background:linear-gradient(180deg,rgba(58,48,22,.95),rgba(22,18,8,.95))}
#xrBanner .xr-opt b{font-size:12px;font-weight:900;color:#fff3cf}
#xrBanner .xr-opt span{font-size:9.5px;font-weight:700;color:#a9b6aa}
#xrBanner .xr-opt.boss{border-color:rgba(255,110,100,.7);background:linear-gradient(180deg,rgba(56,16,16,.92),rgba(20,8,8,.92))}
#xrBanner .xr-opt.boss em{font-style:normal;font-size:8.5px;font-weight:900;color:#ffb9a8;letter-spacing:.06em}
#xrBanner .xr-note{margin-top:7px;font-size:9.5px;font-weight:700;color:#93a096;line-height:1.3}
#xrBanner .xr-modes{display:flex;gap:7px;margin-top:8px}
#xrBanner .xr-mode{flex:1 1 0;display:flex;align-items:center;gap:8px;text-align:left;padding:8px 10px;border-radius:12px;border:1px solid rgba(160,175,165,.35);background:linear-gradient(180deg,rgba(20,24,26,.94),rgba(9,11,13,.94));color:#e9e2cf;font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
#xrBanner .xr-mode.on{border-color:#ffd98a;box-shadow:0 0 18px -8px #ffce6e}
#xrBanner .xr-mode svg{width:22px;height:22px;flex:0 0 auto;color:#ffd98a}
#xrBanner .xr-mode b{display:block;font-size:12px;font-weight:900;color:#fff3cf}
#xrBanner .xr-mode span{display:block;font-size:9.5px;font-weight:700;color:#a9b6aa}
#xrBanner .xr-mode .xr-def{font-style:normal;font-size:8.5px;font-weight:900;color:#8fd8c0;margin-left:auto}
#xrBoss{position:fixed;inset:0;z-index:88;display:flex;align-items:center;justify-content:center;background:rgba(4,6,10,.72);padding:16px}
#xrBoss[hidden]{display:none}
#xrBoss .xb-card{width:min(440px,94vw);border-radius:15px;border:1px solid rgba(255,110,100,.65);background:linear-gradient(180deg,rgba(30,12,12,.97),rgba(10,7,8,.97));padding:14px 15px 13px;color:#f4e9df;box-shadow:0 18px 44px rgba(0,0,0,.7)}
#xrBoss .xb-kick{font-size:10px;font-weight:900;letter-spacing:.1em;color:#ff9c8a}
#xrBoss .xb-title{margin:4px 0 6px;font-family:Hahmlet,Pretendard,serif;font-size:17px;font-weight:800;color:#ffe1d6}
#xrBoss .xb-text{font-size:12px;font-weight:700;color:#e7cfc4;line-height:1.45}
#xrBoss .xb-btns{display:flex;gap:8px;margin-top:12px}
#xrBoss .xb-btn{flex:1;min-height:40px;border-radius:11px;border:1px solid rgba(255,140,120,.5);background:rgba(20,12,12,.9);color:#f7dfd6;font:inherit;font-size:12.5px;font-weight:900;cursor:pointer}
#xrBoss .xb-btn.go{border-color:#ff8a72;background:linear-gradient(180deg,#5a1c16,#2c0d0a);color:#ffe4d9}
#xrTravelHud{position:fixed;left:50%;top:12px;transform:translateX(-50%);z-index:63;display:none;align-items:center;gap:8px;padding:4px 12px;border-radius:999px;border:1px solid rgba(255,210,120,.55);background:linear-gradient(180deg,rgba(14,17,22,.92),rgba(8,10,14,.9));color:#fff3cf;font-size:11px;font-weight:900;box-shadow:0 8px 20px rgba(0,0,0,.5);pointer-events:none}
#xrTravelHud.on{display:flex}
#xrTravelHud svg{width:15px;height:15px;color:#ffd98a}
#xrTravelHud em{font-style:normal;color:#9fe6c4}

/* ── ⑦ 전 캐릭터 목록 정렬 5종 + 등급 필터 칩 ── */
.v5625-listbar{display:flex;flex-direction:column;gap:4px;margin:5px 0 7px;min-width:0}
.v5625-chips{display:flex;flex-wrap:wrap;gap:4px}
.v5625-listbar .rchip.gchip{border-color:color-mix(in srgb,var(--gc,#cfd6e2) 55%,rgba(200,155,60,.32));color:#d8d2c0}
.v5625-listbar .rchip.gchip.on{border-color:var(--gc,#ffd98a);background:linear-gradient(180deg,rgba(58,48,22,.92),rgba(24,19,8,.92));color:#fff3cf}
.v5625-listbar .rchip.gchip.on b{color:var(--gc,#fff3cf)}
.v5625-listbar .rchip.schip.on{border-color:#ffd98a;background:linear-gradient(180deg,rgba(58,48,22,.92),rgba(24,19,8,.92));color:#ffe9a8}
</style>
'''
rep('</style>\n</style>\n\n<!-- v5.6.16: 통합 영웅 프로필 카드 모달', '</style>\n</style>\n' + CSS + '\n<!-- v5.6.16: 통합 영웅 프로필 카드 모달', 1, 'css')

# ── 5. ISO_Z_SPD_MUL 상수 ─────────────────────────────────────────────
rep("const MOVE_SPD = { leaderManual: 1.38, leaderAuto: 1.28, companionChase: 1.31, companionFollow: 1.55 };",
    "const MOVE_SPD = { leaderManual: 1.38, leaderAuto: 1.28, companionChase: 1.31, companionFollow: 1.55 };\n"
    "const ISO_Z_SPD_MUL = 1.28;   // v5.6.25 (#69427·#69449·#69454): 45° 직교 카메라 Z축(위아래)이 화면에선 sin45°≈0.707×로 압축돼 ~29% 느려 보이던 체감 속도 보정 — 정규화 방향의 dz 에만 ×1.28 (moveUnit 충돌·경계 검사는 그대로)", 1, 'iso-const')

# ── 6. updateLeaderBattle: travel 훅 + 수동 이동 dz 보정 ──────────────
rep("  if (state.autoReturnActive) { autoReturnLeaderMove(u, dt); return; }   // v5.6.10: 자동 귀환 주행 (전투·AUTO 사냥 정지)\n  const k = state.keys;",
    "  if (state.autoReturnActive) { autoReturnLeaderMove(u, dt); return; }   // v5.6.10: 자동 귀환 주행 (전투·AUTO 사냥 정지)\n"
    "  /* v5.6.25: 갈림길 이동 모드(잡으면서 가기 / 그냥 달려가기) — 실제 A* 주행 AI가 이 프레임을 소비하면 여기서 끝 */\n"
    "  if (state.v5625Travel && state.v5625Travel.active) { if (v5625TravelStep(u, dt, t, c)) return; }\n"
    "  const k = state.keys;", 1, 'leader-travel-hook')
rep("    else moveUnit(u, dirX * speed * dt, dirZ * speed * dt);   // v4.5: 소품 충돌 슬라이드 이동",
    "    else moveUnit(u, dirX * speed * dt, dirZ * speed * dt * ISO_Z_SPD_MUL);   // v4.5: 소품 충돌 슬라이드 이동 · v5.6.25: 45° 직교 Z축 ×1.28", 1, 'leader-manual-zmul')

# ── 7. navMoveTo: 아군 dz ×1.28 (3개 moveUnit 지점) ───────────────────
rep("function navMoveTo(u, gx, gz, step, dt, r) {\n  r = r || UNIT_COL_R;\n  if (!(step > 0)) return null;\n  const ns = navState(u);",
    "function navMoveTo(u, gx, gz, step, dt, r) {\n  r = r || UNIT_COL_R;\n  if (!(step > 0)) return null;\n"
    "  /* v5.6.25: 45° 직교 시점 체감 속도 — 아군(리더·파티원·소환수)의 정규화 이동 방향 중 dz 에만 ×1.28, 적 이동은 그대로 */\n"
    "  const _zm = (u && !u.isEnemy) ? ISO_Z_SPD_MUL : 1;\n"
    "  const ns = navState(u);", 1, 'nav-zm-decl')
rep("    moveUnit(u, ux * s, uz * s, r);\n    navStuckTick(u, ns, dt, r, gx, gz);\n    return { x: ux, z: uz };\n  }\n  // 목표 자체가 물/밑동/좁은 틈이면",
    "    moveUnit(u, ux * s, uz * s * _zm, r);\n    navStuckTick(u, ns, dt, r, gx, gz);\n    return { x: ux, z: uz };\n  }\n  // 목표 자체가 물/밑동/좁은 틈이면", 1, 'nav-zm-1')
rep("      const s = Math.min(step, d), ux = dx / d, uz = dz / d;\n      moveUnit(u, ux * s, uz * s, r);\n      navStuckTick(u, ns, dt, r, gx, gz);",
    "      const s = Math.min(step, d), ux = dx / d, uz = dz / d;\n      moveUnit(u, ux * s, uz * s * _zm, r);\n      navStuckTick(u, ns, dt, r, gx, gz);", 1, 'nav-zm-2')
rep("  const s = Math.min(step, wd), ux = wdx / wd, uz = wdz / wd;\n  moveUnit(u, ux * s, uz * s, r);\n  navStuckTick(u, ns, dt, r, gx, gz);",
    "  const s = Math.min(step, wd), ux = wdx / wd, uz = wdz / wd;\n  moveUnit(u, ux * s, uz * s * _zm, r);\n  navStuckTick(u, ns, dt, r, gx, gz);", 1, 'nav-zm-3')

# ── 8. updateCompanionBattle: 달려가기 중 동료는 교전 없이 추종 ──────────
rep("  if (u.sealed) { u.moving = false; u.target = null; u.attackT = -1; u.atkT = Math.max(u.atkT, 0.25); return; }   // v5.6.2 불멸의 서약 봉인 — 행동 정지\n  u.atkT -= dt; u.skillCd -= dt;",
    "  if (u.sealed) { u.moving = false; u.target = null; u.attackT = -1; u.atkT = Math.max(u.atkT, 0.25); return; }   // v5.6.2 불멸의 서약 봉인 — 행동 정지\n"
    "  /* v5.6.25: [그냥 달려가기] 중 동료 — 적을 무시하고 리더를 따라 질주만 한다 */\n"
    "  if (state.v5625Travel && state.v5625Travel.active && state.v5625Travel.mode === 'rush' && karinaUnit) {\n"
    "    u.atkT -= dt; u.skillCd -= dt;\n"
    "    if (u.heroCd) for (const _hkR in u.heroCd) if (u.heroCd[_hkR] > 0) u.heroCd[_hkR] = Math.max(0, u.heroCd[_hkR] - dt);\n"
    "    u.aiMode = 'follow'; u.target = null; u.aiRetreat = false; u.moving = false;\n"
    "    const pR = followPointFor(u, karinaUnit, u.slot);\n"
    "    const dxR = pR.x - u.x, dzR = pR.z - u.z, dR = Math.hypot(dxR, dzR);\n"
    "    if (dR > 0.14) {\n"
    "      const spR = Math.min(MOVE_SPD.companionFollow * (c.moveSpdMul || 1) * greenMul() * 1.25, dR * 4.2);\n"
    "      const mR = navMoveTo(u, pR.x, pR.z, spR * dt, dt, UNIT_COL_R);\n"
    "      u.targetYaw = Math.atan2(mR ? mR.x : dxR, mR ? mR.z : dzR);\n"
    "      u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 10);\n"
    "      u.moving = true; u.walkSpeed = clamp(spR / MOVE_SPD.companionFollow, 0.4, 1); u.curSpd = spR;\n"
    "    } else { u.moving = false; u.walkSpeed = 0; u.curSpd = 0; }\n"
    "    return;\n"
    "  }\n"
    "  u.atkT -= dt; u.skillCd -= dt;", 1, 'companion-rush')

# ── 9. v5613 seenZones 영구 저장 + 시트/아지트 열림 중 보류 + 소문 토스트 ──
rep("function v5613OnZoneEntered(z) {\n  if (!z || !state.playing || !V5613.ready) return;\n  state._v5613SeenZones = state._v5613SeenZones || {};\n  const key = state.map + ':' + z.id;\n  if (state._v5613SeenZones[key]) return;\n  state._v5613SeenZones[key] = 1;\n  const cx = V5613.codex, L = V5613.living;",
    "function v5613OnZoneEntered(z) {\n  if (!z || !state.playing || !V5613.ready) return;\n"
    "  const key = state.map + ':' + z.id;\n"
    "  if (v5613SeenZonesHas(key)) return;                                   // v5.6.25: localStorage 영구 1회 (새로고침에도 재등장 0)\n"
    "  if (v5625UiBlocking()) { V5625.pendingZone = true; return; }          // v5.6.25: 시트/아지트/가방 열림 중 — 팝업 절대 차단(보류 · 기록도 보류)\n"
    "  v5613SeenZonesAdd(key);\n"
    "  const cx = V5613.codex, L = V5613.living;", 1, 'seen-zones-head')

rep("  try {\n    const lv = (compById('karina') || {}).lv || 1;\n    const flow = L.rumorFlow({ level: lv, originTown: v5613OriginTownNow(), party: v5613PartyForLD(), codex: cx });\n    if (flow && flow.rumor) {\n      try { if (flow.reaction && flow.reaction.text) toast(flow.reaction.text, 'gold'); } catch (e) {}\n      if (!busy) v5613OpenDecision(flow.proposal, { source: 'rumor' });\n    }\n  } catch (e) {}\n}",
    "  /* v5.6.25: 전 6맵 스토리 갈림길 서사 팩 — 비차단 배너 (블러 모달 폐지) */\n"
    "  try { const xr = v5625CheckCrossroads(); if (xr && xr.action === 'show') return; } catch (e) {}\n"
    "  /* v5.6.25: 일반 구역 소문은 블러 모달 대신 비차단 토스트 1줄 (보스전 직접 확인만 모달 유지) */\n"
    "  try {\n    const lv = (compById('karina') || {}).lv || 1;\n    const flow = L.rumorFlow({ level: lv, originTown: v5613OriginTownNow(), party: v5613PartyForLD(), codex: cx });\n    if (flow && flow.rumor) {\n      try { if (flow.reaction && flow.reaction.text) toast(flow.reaction.text, 'gold'); } catch (e) {}\n      const pr = flow.proposal || {};\n      if (pr.isBoss) { if (!busy) v5613OpenDecision(pr, { source: 'rumor' }); }\n      else { V5625.lastRumorToast = { at: Date.now(), zone: z.id, title: pr.title || '', text: pr.text || '' }; try { toast(((pr.title ? pr.title + ' — ' : '') + (pr.text || '')).trim(), ''); } catch (e) {} }\n    }\n  } catch (e) {}\n}", 1, 'zone-rumor-toast')

rep("  try { if (!V5613.tickTimer) V5613.tickTimer = setInterval(v5613LdTick, 100); } catch (e) {}\n  try { for (const c of ((save && save.owned) || [])) recalcComp(c); } catch (e) {}\n}",
    "  try { if (!V5613.tickTimer) V5613.tickTimer = setInterval(v5613LdTick, 100); } catch (e) {}\n"
    "  try { for (const c of ((save && save.owned) || [])) recalcComp(c); } catch (e) {}\n"
    "  try { v5625Boot(); } catch (e) {}\n"
    "  try { v5613SeenZonesLoad(); } catch (e) {}\n}", 1, 'v5613boot-hook')

rep("    /* 대기 중인 영구 사망 허락 · 생사결 권한이 있으면 자동으로 모달 표시 */\n    const perms = L.listPermissions({ status: 'pending' }) || [];\n    for (const p of perms) {",
    "    /* 대기 중인 영구 사망 허락 · 생사결 권한이 있으면 자동으로 모달 표시 — v5.6.25: 시트/아지트/가방 열림 중이면 차단(보류) */\n    if (v5625UiBlocking()) return;\n    const perms = L.listPermissions({ status: 'pending' }) || [];\n    for (const p of perms) {", 1, 'ldtick-block')

rep("    zonesSeen: () => Object.keys(state._v5613SeenZones || {}),",
    "    zonesSeen: () => v5613SeenZonesList(),", 1, 'zonesSeen-api')

# ── 10. closeSheet / closeHideoutRoom / closeCommandPanel / applyMap / addExp 훅 ──
rep("function closeSheet() {\n  state.sheet = null; state.pickSlot = -1; state.heroStoryOpen = null;   // v5.6.15: 영웅 서사 상세 초기화\n  sheetModal.classList.remove('open');\n  sheetModal.style.display = 'none';\n}",
    "function closeSheet() {\n  state.sheet = null; state.pickSlot = -1; state.heroStoryOpen = null;   // v5.6.15: 영웅 서사 상세 초기화\n  sheetModal.classList.remove('open');\n  sheetModal.style.display = 'none';\n  try { v5625OnUiClosed(); } catch (e) {}   // v5.6.25: 보류해 둔 갈림길·구역 판정 재개\n}", 1, 'closeSheet-hook')

rep("function closeHideoutRoom() {\n  if (HIDEOUT) { try { HIDEOUT.close(); } catch (e) {} }\n  state.agitRoomOpen = false;\n  try { updateHud(); } catch (e) {}\n  return true;\n}",
    "function closeHideoutRoom() {\n  if (HIDEOUT) { try { HIDEOUT.close(); } catch (e) {} }\n  state.agitRoomOpen = false;\n  try { updateHud(); } catch (e) {}\n  try { v5625OnUiClosed(); } catch (e) {}   // v5.6.25: 보류해 둔 갈림길·구역 판정 재개\n  return true;\n}", 1, 'closeHideout-hook')

rep("function closeCommandPanel() { state.ccOpen = false; if (ccModalEl) ccModalEl.hidden = true; }",
    "function closeCommandPanel() { state.ccOpen = false; if (ccModalEl) ccModalEl.hidden = true; try { v5625OnUiClosed(); } catch (e) {} }", 1, 'closeCC-hook')

rep("    refreshPlateText(u);\n    levelUpFx(u);\n    if (u.isLeader) toast('LEVEL UP!  Lv.' + c.lv, 'gold');\n    saveNow();\n  }\n  return gain;\n}",
    "    refreshPlateText(u);\n    levelUpFx(u);\n    if (u.isLeader) toast('LEVEL UP!  Lv.' + c.lv, 'gold');\n    saveNow();\n    if (u.isLeader) { try { v5625CheckCrossroadsSoon(); } catch (e) {} }   // v5.6.25: 레벨업 뒤 갈림길 재판정\n  }\n  return gain;\n}", 1, 'addExp-hook')

rep("function applyMap(key, opts) {\n  opts = opts || {};\n  state.map = key;\n  try { SFX_PACK.setAmbient(key); } catch (e) {}",
    "function applyMap(key, opts) {\n  opts = opts || {};\n  state.map = key;\n"
    "  try { if (state.v5625Travel && state.v5625Travel.active) v5625TravelFinish(false, 'map_change'); if (V5625.view) v5625CloseBanner('map_change'); V5625.pending = null; V5625.pendingZone = false; } catch (e) {}\n"
    "  try { SFX_PACK.setAmbient(key); } catch (e) {}", 1, 'applyMap-hook')

# ── 11. v5616AutoFillParty — 만석 시 즉시 교체 ─────────────────────────
rep("""function v5616AutoFillParty(by) {
  if (!save) return { ok: false, reason: 'no_save' };
  by = by === 'power' ? 'power' : 'grade';
  const need = PARTY_MAX - ((save.party || []).length);
  if (need <= 0) return { ok: false, reason: 'full' };
  const inParty = new Set(['karina'].concat(save.party || []));
  const pool = [];
  for (const c of (save.owned || [])) {
    if (!c || c.id === 'karina' || inParty.has(c.id)) continue;
    const ms = pickMemberState(c.id);
    if (ms.inExp || ms.injured || ms.fallen || ms.resting || isDuelResting(c.id)) continue;
    pool.push(c);
  }
  const top6 = v5616SortPool(pool.slice(), by).slice(0, 6);   /* 가용 상위 6명 후보 */
  const picks = top6.slice(0, need);
  if (picks.length) {
    save.party = save.party || [];
    for (const c of picks) save.party.push(c.id);
    saveNow(); try { rebuildParty(); } catch (e) {} updateHud();
  }
  return { ok: picks.length > 0, by: by, count: picks.length, ids: picks.map(c => c.id), names: picks.map(c => c.name), pool: pool.length, top6: top6.map(c => c.name), emptyBefore: need };
}""",
"""function v5616AutoFillParty(by) {
  /* v5.6.25 (#69198): 만석(2/2)일 때 눌러도 반응 없던 'full' 버그 수정 —
     리더(karina)는 고정하고 나머지 자리를 가용 최고 전투력/최고 등급 동료로 즉시 교체.
     이미 최적 편성이면 reason:'optimal' (토스트: 이미 최고 전투력/등급 편성입니다) */
  if (!save) return { ok: false, reason: 'no_save' };
  by = by === 'power' ? 'power' : 'grade';
  const cur = (save.party || []).slice(0, PARTY_MAX);
  const curSet = new Set(cur);
  const pool = [];
  for (const c of (save.owned || [])) {
    if (!c || c.id === 'karina') continue;
    const ms = pickMemberState(c.id);
    if (ms.inExp || ms.injured || ms.fallen || ms.resting || isDuelResting(c.id)) continue;
    pool.push(c);
  }
  const ranked = v5616SortPool(pool.slice(), by);
  const top6 = ranked.slice(0, 6);
  const need = PARTY_MAX - cur.length;
  if (need > 0) {
    /* 빈 자리 → 가용 최상위로 채움 (기존 동작 유지) */
    const picks = ranked.filter(c => !curSet.has(c.id)).slice(0, need);
    if (picks.length) {
      save.party = cur.slice();
      for (const c of picks) save.party.push(c.id);
      saveNow(); try { rebuildParty(); } catch (e) {} updateHud();
    }
    return { ok: picks.length > 0, by: by, replaced: false, count: picks.length, ids: picks.map(c => c.id), names: picks.map(c => c.name), pool: pool.length, top6: top6.map(c => c.name), emptyBefore: need, partyCount: mainPartyIds().length, partyIds: (save.party || []).slice() };
  }
  /* 만석 — best PARTY_MAX명과 현재 편성을 비교 */
  const best = ranked.slice(0, PARTY_MAX);
  if (!best.length) return { ok: false, reason: 'no_candidate', by: by, partyCount: mainPartyIds().length, partyIds: (save.party || []).slice() };
  const newIds = best.map(c => c.id);
  const same = newIds.length === cur.length && newIds.every((id, i) => cur[i] === id);
  const curComps = cur.map(id => compById(id)).filter(Boolean);
  if (same) {
    return { ok: false, reason: 'optimal', optimal: true, by: by, best: { id: best[0].id, name: best[0].name, combatPower: best[0].combatPower || 0, grade: best[0].grade, lv: best[0].lv }, current: curComps.map(c => c.name), pool: pool.length, top6: top6.map(c => c.name), partyCount: mainPartyIds().length, partyIds: (save.party || []).slice() };
  }
  const prevIds = cur.slice(), prevNames = curComps.map(c => c.name);
  save.party = newIds;
  saveNow(); try { rebuildParty(); } catch (e) {} updateHud();
  return { ok: true, by: by, replaced: true, count: best.length, ids: newIds, names: best.map(c => c.name), prevIds: prevIds, prevNames: prevNames,
    swapped: best.map((c, i) => ({ out: (curComps[i] && curComps[i].name) || null, in: c.name })),
    best: { id: best[0].id, name: best[0].name, combatPower: best[0].combatPower || 0, grade: best[0].grade, lv: best[0].lv },
    pool: pool.length, top6: top6.map(c => c.name), partyCount: mainPartyIds().length, partyIds: (save.party || []).slice() };
}""", 1, 'autofill-party')

rep("""  if (act === 'party-autofill') {
    const by = el.dataset.by === 'power' ? 'power' : 'grade';
    const r = v5616AutoFillParty(by);
    toast(r.ok ? ((by === 'power' ? '전투력순' : '등급순') + ' 자동 편성 — ' + r.names.join(' · ') + ' (' + r.count + '명 · 편성 ' + mainPartyIds().length + '/' + (PARTY_MAX + 1) + ')') : (r.reason === 'full' ? '편성 자리가 이미 가득 찼습니다' : '빈자리에 넣을 수 있는 대기 동료가 없습니다'), r.ok ? 'gold' : '');
    renderSheet(); return;
  }""",
"""  if (act === 'party-autofill') {
    const by = el.dataset.by === 'power' ? 'power' : 'grade';
    const nm = by === 'power' ? '전투력순' : '등급순';
    const r = v5616AutoFillParty(by);
    if (r.ok && r.replaced) toast(nm + ' 교체 — ' + (r.prevNames || []).join(' · ') + ' → ' + r.names.join(' · ') + ' (편성 ' + mainPartyIds().length + '/' + (PARTY_MAX + 1) + ')', 'gold');
    else if (r.ok) toast(nm + ' 자동 편성 — ' + r.names.join(' · ') + ' (' + r.count + '명 · 편성 ' + mainPartyIds().length + '/' + (PARTY_MAX + 1) + ')', 'gold');
    else if (r.reason === 'optimal') toast(by === 'power' ? '이미 최고 전투력 편성입니다' : '이미 최고 등급 편성입니다', '');
    else toast('빈자리에 넣을 수 있는 대기 동료가 없습니다', '');
    renderSheet(); return;
  }""", 1, 'party-autofill-toast')

# ── 12. 목록 정렬·등급 필터 — 핸들러 + 동료 로스터 바 ──────────────────
rep("  if (act === 'roster-filter') { state.rosterFilter = el.dataset.filter || 'all'; renderSheet(); sheetBody.scrollTop = 0; return; }\n  if (act === 'roster-sort') { const ord = ['grade', 'lv', 'name']; const cur = state.rosterSort || 'grade'; state.rosterSort = ord[(ord.indexOf(cur) + 1) % ord.length]; renderSheet(); sheetBody.scrollTop = 0; return; }",
    "  if (act === 'roster-filter') { state.rosterFilter = el.dataset.filter || 'all'; renderSheet(); sheetBody.scrollTop = 0; return; }\n"
    "  if (act === 'roster-sort') { const ord = ['grade', 'power', 'new', 'lv', 'name']; const cur = state.rosterSort || 'grade'; state.rosterSort = ord[(ord.indexOf(cur) + 1) % ord.length]; renderSheet(); sheetBody.scrollTop = 0; return; }\n"
    "  if (act === 'list-sort') { const which = el.dataset.list, v = v5625NormSort(el.dataset.sort); if (which === 'roster') state.rosterSort = v; else if (which === 'pick') state.pickSort = v; else if (which === 'exped') state.expedSort = v; else if (which === 'agit') state.agitSort = v; renderSheet(); sheetBody.scrollTop = 0; return; }\n"
    "  if (act === 'list-grade') { const which = el.dataset.list, v = v5625NormGrade(el.dataset.grade); if (which === 'roster') state.rosterGrade = v; else if (which === 'pick') state.pickGrade = v; else if (which === 'exped') state.expedGrade = v; else if (which === 'agit') state.agitGrade = v; renderSheet(); sheetBody.scrollTop = 0; return; }", 1, 'list-handlers')

rep("""        const RF = state.rosterFilter || 'all';
        const RS = state.rosterSort || 'grade';
        const owned = (save.owned || []).slice();""",
"""        const RF = state.rosterFilter || 'all';
        const RS = v5625NormSort(state.rosterSort);
        const RG = v5625NormGrade(state.rosterGrade);
        const owned = (save.owned || []).slice();""", 1, 'roster-state')

rep("""        const rankOf = c => ((GRADES[c.grade] || {}).rank || 0);
        if (RS === 'lv') list.sort((a, b) => (b.lv - a.lv) || (rankOf(b) - rankOf(a)) || String(a.name).localeCompare(String(b.name), 'ko'));
        else if (RS === 'name') list.sort((a, b) => String(a.name).localeCompare(String(b.name), 'ko'));
        else list.sort((a, b) => (rankOf(b) - rankOf(a)) || (b.lv - a.lv) || String(a.name).localeCompare(String(b.name), 'ko'));
        const sortLabel = { grade: '등급순', lv: '레벨순', name: '이름순' }[RS] || '등급순';
        const chip = (key, label, count) => '<button class="rchip' + (RF === key ? ' on' : '') + '" type="button" data-act="roster-filter" data-filter="' + key + '" aria-pressed="' + (RF === key) + '">' + label + ' <b>' + count + '</b></button>';
        let bar = '<div class="rbar" id="rosterBar" role="toolbar" aria-label="동료 필터 · 정렬">' +
          chip('all', '전체', cnt.all) + chip('party', '출격', cnt.party) + chip('exp', '원정', cnt.exp) + chip('lock', '잠금', cnt.lock) +
          '<button class="rchip rsort" type="button" data-act="roster-sort" title="정렬 변경 (등급 → 레벨 → 이름)">정렬 <b>' + sortLabel + '</b></button>' +
          '</div>';""",
"""        list = v5625SortList(v5625FilterGrade(list, RG), RS);   /* v5.6.25: 등급 필터 + 정렬 5종 (등급·전투력·최신 획득·레벨·이름) */
        const chip = (key, label, count) => '<button class="rchip' + (RF === key ? ' on' : '') + '" type="button" data-act="roster-filter" data-filter="' + key + '" aria-pressed="' + (RF === key) + '">' + label + ' <b>' + count + '</b></button>';
        let bar = '<div class="rbar" id="rosterBar" role="toolbar" aria-label="동료 상태 필터">' +
          chip('all', '전체', cnt.all) + chip('party', '출격', cnt.party) + chip('exp', '원정', cnt.exp) + chip('lock', '잠금', cnt.lock) +
          '</div>' + v5625ListBarHtml('roster', RS, RG, v5625GradeCounts(owned));""", 1, 'roster-bar')

rep("        let grid = '<div class=\"rgrid\" id=\"rosterGrid\" data-filter=\"' + RF + '\" data-sort=\"' + RS + '\">' +",
    "        let grid = '<div class=\"rgrid\" id=\"rosterGrid\" data-filter=\"' + RF + '\" data-sort=\"' + RS + '\" data-grade=\"' + RG + '\">' +", 1, 'roster-grid-attr')
rep("        html += '<div class=\"rcount\" id=\"rosterCount\">표시 ' + list.length + ' / ' + owned.length + '명 · 카드를 탭하면 상세 · ' + (RF === 'all' ? '등급 높은 순' : '필터 적용 중') + '</div>';",
    "        html += '<div class=\"rcount\" id=\"rosterCount\">표시 ' + list.length + ' / ' + owned.length + '명 · 카드를 탭하면 상세 · ' + ((RF === 'all' && RG === 'all') ? v5625SortLabel(RS) : '필터 적용 중') + '</div>';", 1, 'roster-count')

# 편성 → 동료 고르기(대기 선택) 목록
rep("""      if (state.pickSlot >= 0 && state.pickSlot < PARTY_MAX) {
        const taken = new Set(save.party);
        const avail = save.owned.filter(c => c.id !== 'karina' && !taken.has(c.id));
        let html = '<div class="pick-hint">편성 ' + (state.pickSlot + 1) + '번 자리에 넣을 동료를 골라 주세요</div>';
        if (!avail.length) html += '<div class="empty-note">대기 중인 동료가 없어요.<br>🎟 소환에서 새 동료를 불러 보세요.</div>';""",
"""      if (state.pickSlot >= 0 && state.pickSlot < PARTY_MAX) {
        const taken = new Set(save.party);
        const availAll = save.owned.filter(c => c.id !== 'karina' && !taken.has(c.id));
        const _ps = v5625NormSort(state.pickSort), _pg = v5625NormGrade(state.pickGrade);
        const avail = v5625SortList(v5625FilterGrade(availAll, _pg), _ps);   /* v5.6.25: 대기 선택 목록 — 정렬 5종 + 등급 필터 */
        let html = '<div class="pick-hint">편성 ' + (state.pickSlot + 1) + '번 자리에 넣을 동료를 골라 주세요</div>' + v5625ListBarHtml('pick', _ps, _pg, v5625GradeCounts(availAll));
        if (!avail.length) html += '<div class="empty-note">' + (availAll.length ? '조건에 맞는 동료가 없어요.<br>다른 등급 필터를 골라 보세요.' : '대기 중인 동료가 없어요.<br>🎟 소환에서 새 동료를 불러 보세요.') + '</div>';""", 1, 'pick-list')

# 원정 선택 목록
rep("""  let chips = '';
  for (const c of save.owned) {
    if (!c || c.id === 'karina') continue;
    const ms = pickMemberState(c.id);""",
"""  let chips = '';
  const _es = v5625NormSort(state.expedSort), _eg = v5625NormGrade(state.expedGrade);
  const _eownedAll = (save.owned || []).filter(c => c && c.id !== 'karina');
  const _eowned = v5625SortList(v5625FilterGrade(_eownedAll, _eg), _es);   /* v5.6.25: 원정 선택 목록 — 정렬 5종 + 등급 필터 */
  const expedListBar = v5625ListBarHtml('exped', _es, _eg, v5625GradeCounts(_eownedAll));
  for (const c of _eowned) {
    const ms = pickMemberState(c.id);""", 1, 'exped-list')
rep("  html += '<div style=\"margin-bottom:4px\">' + (chips || '<div class=\"pm-empty\">원정 보낼 수 있는 동료가 없습니다.</div>') + '</div>';",
    "  html += expedListBar + '<div style=\"margin-bottom:4px\">' + (chips || '<div class=\"pm-empty\">' + (_eownedAll.length ? '조건에 맞는 동료가 없습니다 — 다른 등급 필터를 골라 보세요.' : '원정 보낼 수 있는 동료가 없습니다.') + '</div>') + '</div>';", 1, 'exped-bar')

# 아지트 대원(대기) 목록
rep("  h += '<div class=\"ag-sec-t\"><span>아지트 대원 · 스태미나</span><small>휴식 중 시간당 ' + snap.stamina.recoverPerHour + ' 회복</small></div><div class=\"ag-stam-list\">' + agitRosterHtml(snap) + '</div>';",
    "  h += '<div class=\"ag-sec-t\"><span>아지트 대원 · 스태미나</span><small>휴식 중 시간당 ' + snap.stamina.recoverPerHour + ' 회복</small></div>' + v5625AgitRosterHtml(snap);", 1, 'agit-roster')

# ── 13. v5.6.25 글루 섹션 (v5614 마커 앞에 삽입) ───────────────────────
GLUE = r"""/* ═════════════ v5.6.25 — 빈 15평 아지트 · [전투력순] 만석 교체 · 전 6맵 갈림길 서사 · 잡으면서/달려가기 이동 AI · Z축 ×1.28 · 목록 정렬/등급 필터 (0 크레딧 · ?v=5625) ═════════════ */
/* ── 0. v5613 seenZones localStorage 영구 저장 + UI 차단 판정 ── */
const V5613_SEEN_ZONES_KEY = 'jiu3d_v5613_seen_zones_v1';
function v5613SeenZonesLoad() {
  if (state._v5613SeenZones && state._v5613SeenZones._loaded) return state._v5613SeenZones;
  let obj = {};
  try { const raw = window.localStorage.getItem(V5613_SEEN_ZONES_KEY); if (raw) { const p = JSON.parse(raw); if (p && typeof p === 'object') obj = p; } } catch (e) {}
  obj._loaded = true; state._v5613SeenZones = obj; return obj;
}
function v5613SeenZonesHas(key) { return !!v5613SeenZonesLoad()[key]; }
function v5613SeenZonesAdd(key) {
  const m = v5613SeenZonesLoad(); m[key] = Date.now();
  try { const out = {}; for (const k in m) if (k !== '_loaded') out[k] = m[k]; window.localStorage.setItem(V5613_SEEN_ZONES_KEY, JSON.stringify(out)); } catch (e) {}
}
function v5613SeenZonesList() { const m = v5613SeenZonesLoad(); return Object.keys(m).filter(k => k !== '_loaded'); }
function v5625UiBlocking() {
  try {
    if (state.sheet || state.agitRoomOpen || state.ccOpen) return true;
    if (typeof HIDEOUT !== 'undefined' && HIDEOUT && HIDEOUT.isOpen && HIDEOUT.isOpen()) return true;
  } catch (e) {}
  return false;
}

/* ── 1. 전 6맵 갈림길 서사 팩 (island 7단계·14구역 / 나머지 5맵 19단계·39구역) ── */
const V5625 = {
  view: null, pending: null, pendingZone: false, loopTimer: 0,
  lastResult: null, lastAuto: null, lastRumorToast: null, lastBossConfirm: null,
  bannerShownAt: 0, bannerCount: 0, autoCount: 0, closeReasons: [], travelLog: [], lastBannerClosed: null
};
const V5625_CONT_MAP = { bridge: 'bridge', highway: 'gateway', silver_citadel: 'silver', cherry_path: 'cherry', fairy_forest: 'fairy' };
const V5625_DEFAULT_MODES = [
  { id: 'fight', label: '잡으면서 가기', desc: '가는 길에 만나는 몬스터와 교전하며 이동', icon: 'sword' },
  { id: 'rush', label: '그냥 달려가기', desc: '교전을 피하고 최단 경로로 빠르게 질주', icon: 'run' }
];
const V5625_SVG_SWORD = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 3.5H20.5V9.5L10.5 19.5H7.5L4.5 16.5V13.5Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M4.5 19.5L8 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
const V5625_SVG_RUN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6.5L9.5 12L4 17.5M10.5 6.5L16 12L10.5 17.5M17.5 6.5L21 12L17.5 17.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function v5625Mod() {
  if (state.map === 'island') return { kind: 'island', map: 'island', mod: (typeof window !== 'undefined' && window.Jiu3dIslandCrossroads) ? window.Jiu3dIslandCrossroads : null };
  const mk = V5625_CONT_MAP[state.map];
  if (mk) return { kind: 'continent', map: mk, mod: (typeof window !== 'undefined' && window.Jiu3dContinentCrossroads) ? window.Jiu3dContinentCrossroads : null };
  return null;
}
function v5625ZoneIdNow() {
  const z = state.zoneDef || (typeof currentZoneDef === 'function' ? currentZoneDef() : null);
  if (!z || !z.id) return null;
  if (state.map === 'highway' && z.id === 'gw_ruins') return 'ruins';   // 관문길 모듈 표기 = ruins (게임 구역 id 는 gw_ruins)
  return z.id;
}
function v5625LeaderTrait() {
  const out = [];
  try { const k = compById('karina'); if (k) out.push(traitNameOf(k)); } catch (e) {}
  try { const cid = (save && save.party || [])[0]; const c = cid ? compById(cid) : null; if (c) out.push(traitNameOf(c)); } catch (e) {}
  return out.length ? out : ['수호자'];
}
function v5625Ctx(extra) {
  const md = v5625Mod(); let lv = 1; try { lv = (compById('karina') || {}).lv || 1; } catch (e) {}
  return Object.assign({ level: lv, map: md ? md.map : state.map, zoneId: v5625ZoneIdNow(), sheetOpen: v5625UiBlocking() }, extra || {});
}
function v5625Persona() {
  const md = v5625Mod(); if (!md || !md.mod) return 'guardian';
  try { return md.mod.resolvePersona(v5625LeaderTrait()); } catch (e) { return 'guardian'; }
}
function v5625PersonaDefaultTravel() { return v5625Persona() === 'guardian' ? 'fight' : 'rush'; }
function v5625PersonaName() {
  const md = v5625Mod(); const p = v5625Persona();
  try { const info = (md && md.mod && md.mod.personaInfo) ? md.mod.personaInfo(p) : null; return (info && info.name) || ({ guardian: '수호자·신중', bold: '공세·호기심·대담', greed: '탐욕·재물' }[p] || '수호자·신중'); } catch (e) { return '수호자·신중'; }
}

/* ── 2. 배너 · 보스 확인 모달 · 이동 HUD DOM ── */
function v5625EnsureDom() {
  if (!document.getElementById('xrBanner')) {
    const d = document.createElement('div'); d.id = 'xrBanner'; d.hidden = true; d.setAttribute('role', 'region'); d.setAttribute('aria-label', '길 위의 갈림길');
    document.body.appendChild(d);
  }
  if (!document.getElementById('xrBoss')) {
    const m = document.createElement('div'); m.id = 'xrBoss'; m.hidden = true; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-label', '보스 직접 확인');
    document.body.appendChild(m);
  }
  if (!document.getElementById('xrTravelHud')) {
    const h = document.createElement('div'); h.id = 'xrTravelHud'; h.setAttribute('aria-hidden', 'true'); document.body.appendChild(h);
  }
  return true;
}
function v5625Boot() {
  try { if (window.Jiu3dIslandCrossroads && Jiu3dIslandCrossroads.configure) Jiu3dIslandCrossroads.configure({ storage: window.localStorage, now: () => Date.now() }); } catch (e) {}
  try { if (window.Jiu3dContinentCrossroads && Jiu3dContinentCrossroads.configure) Jiu3dContinentCrossroads.configure({ storage: window.localStorage, now: () => Date.now() }); } catch (e) {}
  try { v5625EnsureDom(); } catch (e) {}
  if (!V5625.loopTimer) V5625.loopTimer = setInterval(v5625Tick, 100);
  return true;
}
function v5625CheckCrossroadsSoon() { setTimeout(() => { try { if (!V5625.view) v5625CheckCrossroads(); } catch (e) {} }, 0); }

function v5625CheckCrossroads() {
  if (!state.playing) return { action: 'no_play' };
  const md = v5625Mod(); if (!md || !md.mod) return { action: 'no_map' };
  if (V5625.view) return { action: 'busy' };
  if (V5613.view) return { action: 'busy_ld' };            // 다른 판단 창(보스 직접 확인 등)이 떠 있으면 양보
  const ev = md.mod.evaluate(v5625Ctx());
  if (ev.action === 'defer') { V5625.pending = ev.crossroadId; return { action: 'defer', id: ev.crossroadId }; }
  if (ev.action !== 'show') return { action: ev.action || 'none' };
  v5625OpenBanner(ev, md);
  return { action: 'show', id: ev.crossroadId };
}
function v5625OpenBanner(ev, md) {
  const pr = ev.prompt; const autoMs = pr.autoPickMs || 10000;
  V5625.view = { crossroadId: ev.crossroadId, map: md.map, kind: md.kind, prompt: pr, stage: 'options', optId: null, bossOk: false, autoMs: autoMs, deadline: Date.now() + autoMs, pausedAt: 0, shownAt: Date.now() };
  V5625.pending = null; V5625.bannerCount++; V5625.bannerShownAt = Date.now();
  v5625EnsureDom();
  const el = document.getElementById('xrBanner'); if (el) { el.hidden = false; }
  v5625RenderBanner();
}
function v5625RenderBanner() {
  const V = V5625.view; const el = document.getElementById('xrBanner'); if (!el) return;
  if (!V) { el.hidden = true; el.innerHTML = ''; el.classList.remove('on'); return; }
  const pr = V.prompt; const left = Math.max(0, (V.deadline - Date.now()) / 1000).toFixed(1);
  const cues = pr.cues || {};
  let body = '';
  if (V.stage === 'options') {
    const opts = (pr.options || []).map(o => '<button type="button" class="xr-opt' + (o.isBoss ? ' boss' : '') + '" data-xr-opt="' + escHtml(o.id) + '"><b>' + escHtml(o.label) + '</b><span>' + escHtml(o.hint || '') + '</span>' + (o.isBoss ? '<em>보스 · 직접 확인</em>' : '') + '</button>').join('');
    body = '<div class="xr-opts">' + opts + '</div>' +
      '<div class="xr-note">10초 안에 고르지 않으면 리더의 성향(' + escHtml(v5625PersonaName()) + ')대로 길을 고릅니다. 보스 문은 직접 확인 전에는 열리지 않습니다.</div>';
  } else {
    const o = (pr.options || []).find(x => x.id === V.optId) || {};
    const modes = (pr.travelModes && pr.travelModes.length) ? pr.travelModes : V5625_DEFAULT_MODES;
    const def = v5625PersonaDefaultTravel();
    const btns = modes.map(m => {
      const ic = m.id === 'rush' ? V5625_SVG_RUN : V5625_SVG_SWORD;
      return '<button type="button" class="xr-mode' + (m.id === def ? ' on' : '') + '" data-xr-travel="' + escHtml(m.id) + '">' + ic + '<span class="xr-mtxt"><b>' + escHtml(m.label) + '</b><span>' + escHtml(m.desc || '') + '</span></span>' + (m.id === def ? '<em class="xr-def">성향 기본</em>' : '') + '</button>';
    }).join('');
    body = '<div class="xr-q">' + escHtml(o.label || '') + ' — 어떻게 갈까?</div><div class="xr-modes">' + btns + '</div>' +
      '<div class="xr-note">잡으면서 가기 — 가는 길에 만나는 몬스터와 교전하며 이동 · 그냥 달려가기 — 적을 무시하고 목표 구역까지 질주</div>';
  }
  el.innerHTML =
    '<div class="xr-head"><span class="xr-kick">길 위의 갈림길 · ' + escHtml(String(pr.stage || 1)) + '단계</span><span class="xr-timer" id="xrTimer"><b>' + left + '</b>s</span></div>' +
    '<div class="xr-title">' + escHtml(pr.title || '') + '</div>' +
    (pr.openLine ? '<div class="xr-open">' + escHtml(pr.openLine) + '</div>' : '') +
    '<div class="xr-cues"><div class="xr-cue"><i>냄새</i><span>' + escHtml(cues.smell || '') + '</span></div><div class="xr-cue"><i>소리</i><span>' + escHtml(cues.sound || '') + '</span></div><div class="xr-cue"><i>시야</i><span>' + escHtml(cues.sight || '') + '</span></div></div>' +
    (pr.rumor ? '<div class="xr-rumor"><i>' + escHtml(pr.rumor.speaker || '소문') + '</i>' + escHtml(pr.rumor.text || '') + '</div>' : '') +
    (V.stage === 'options' && pr.question ? '<div class="xr-q">' + escHtml(pr.question) + '</div>' : '') +
    body;
  el.hidden = false; el.classList.add('on');
  el.setAttribute('data-stage', V.stage); el.setAttribute('data-crossroad', V.crossroadId);
}
function v5625CloseBanner(reason) {
  const el = document.getElementById('xrBanner'); if (el) { el.hidden = true; el.innerHTML = ''; el.classList.remove('on'); }
  const bc = document.getElementById('xrBoss'); if (bc) { bc.hidden = true; bc.innerHTML = ''; bc.classList.remove('open'); }
  V5625.view = null; V5625.bossConfirmOpt = null;
  V5625.lastBannerClosed = { at: Date.now(), reason: reason || '' };
  V5625.closeReasons.push(V5625.lastBannerClosed); if (V5625.closeReasons.length > 20) V5625.closeReasons.shift();
}
function v5625OnOpt(optId) {
  const V = V5625.view; if (!V || V.stage !== 'options') return;
  const o = (V.prompt.options || []).find(x => x.id === optId); if (!o) return;
  if (o.isBoss) { v5625OpenBossConfirm(o); return; }
  V.stage = 'travel'; V.optId = optId; V.bossOk = false;
  v5625RenderBanner();
}
function v5625OpenBossConfirm(o) {
  V5625.bossConfirmOpt = o;
  const m = document.getElementById('xrBoss'); if (!m) return;
  const hasName = o.bossName ? (' — ' + o.bossName) : '';
  m.innerHTML = '<div class="xb-card"><div class="xb-kick">보스 직접 확인</div><div class="xb-title">' + escHtml((o.label || '') + hasName) + '</div><div class="xb-text">' + escHtml(o.confirmLine || '지금 들어가시겠습니까?') + '</div><div class="xb-btns"><button type="button" class="xb-btn go" data-xr-boss="go">들어간다</button><button type="button" class="xb-btn" data-xr-boss="back">물러난다</button></div></div>';
  m.hidden = false; m.classList.add('open');
  V5625.lastBossConfirm = { at: Date.now(), optionId: o.id, label: o.label, bossName: o.bossName || null, confirmLine: o.confirmLine || '' };
}
function v5625OnBoss(act) {
  const m = document.getElementById('xrBoss');
  if (act === 'go') {
    if (m) { m.hidden = true; m.innerHTML = ''; m.classList.remove('open'); }
    const V = V5625.view; const o = V5625.bossConfirmOpt;
    if (V && o) { V.stage = 'travel'; V.optId = o.id; V.bossOk = true; if (V.deadline < Date.now() + 5000) V.deadline = Date.now() + 5000; v5625RenderBanner(); }
  } else {
    if (m) { m.hidden = true; m.innerHTML = ''; m.classList.remove('open'); }
  }
}
function v5625OnTravel(mode) {
  const V = V5625.view; if (!V || V.stage !== 'travel' || !V.optId) return;
  const md = v5625Mod(); if (!md || !md.mod) return;
  const tm = mode === 'rush' ? 'rush' : 'fight';
  const r = md.mod.resolveChoice(V.crossroadId, V.optId, v5625Ctx({ travelMode: tm, bossConfirmed: !!V.bossOk }));
  if (r.ok) { v5625ApplyResult(r, tm, md); return; }
  if (r.reason === 'boss_confirm_required') { const o = (V.prompt.options || []).find(x => x.id === V.optId); if (o) v5625OpenBossConfirm(o); return; }
  if (r.reason === 'deferred_sheet_open') { V5625.pending = V.crossroadId; return; }
  if (r.reason === 'gate_not_met') { try { toast('아직 그 문은 열리지 않습니다 — 다른 길을 살펴봅니다', ''); } catch (e) {} V.stage = 'options'; V.optId = null; V.bossOk = false; v5625RenderBanner(); return; }
  V5625.lastResult = { ok: false, reason: r.reason, at: Date.now() };
  v5625CloseBanner('fail:' + (r.reason || 'x'));
  if (r.reason === 'already_seen') v5625CheckCrossroadsSoon();
}
function v5625AutoPick() {
  const V = V5625.view; if (!V) return;
  const md = v5625Mod(); if (!md || !md.mod) { v5625CloseBanner('auto_nomod'); return; }
  const extra = { bossConfirmed: false };
  if (V.stage === 'travel' && V.optId) extra.travelMode = v5625PersonaDefaultTravel();
  const r = md.mod.autoPickByPersonality(V.crossroadId, v5625LeaderTrait(), v5625Ctx(extra));
  V5625.autoCount++;
  if (r.ok) {
    const tm = r.travelMode || v5625PersonaDefaultTravel();
    V5625.lastAuto = { at: Date.now(), crossroadId: V.crossroadId, optionId: r.optionId, zoneId: r.zoneId, zoneName: r.zoneName, travelMode: tm, persona: r.persona || v5625Persona(), fallback: !!r.fallback };
    v5625ApplyResult(r, tm, md); return;
  }
  if (r.reason === 'deferred_sheet_open') { V5625.pending = V.crossroadId; return; }
  v5625CloseBanner('auto_fail:' + (r.reason || 'x'));
}
function v5625ApplyResult(r, travelMode, md) {
  if (!r || !r.ok) return;
  const tm = travelMode === 'rush' ? 'rush' : 'fight';
  V5625.lastResult = { ok: true, at: Date.now(), decidedBy: r.decidedBy, auto: r.decidedBy === 'auto_persona', crossroadId: r.crossroadId, optionId: r.optionId, zoneId: r.zoneId, zoneName: r.zoneName, travelMode: tm, reaction: r.reaction || '', arrival: r.arrival || '' };
  v5625CloseBanner('resolved');
  try { toast(r.reaction, 'gold'); } catch (e) {}
  try { toast(r.arrival, ''); } catch (e) {}
  try {
    if (window.Jiu3dStoryCodex && window.Jiu3dStoryCodex.recordRumor && md && md.mod && md.mod.getCrossroad) {
      const cr = md.mod.getCrossroad(r.crossroadId);
      if (cr && cr.rumor) window.Jiu3dStoryCodex.recordRumor({ id: cr.id, zone: r.zoneId, zoneName: r.zoneName, tone: 'rumor', title: cr.title, text: cr.rumor.text });
    }
  } catch (e) {}
  try { v5625TravelToZone(r.zoneId, tm, r.zoneName); } catch (e) {}
}
function v5625Tick() {
  /* 이동 HUD 갱신 */
  try {
    const th = document.getElementById('xrTravelHud'); const T = state.v5625Travel;
    if (th) {
      if (T && T.active && karinaUnit) {
        const d = Math.hypot(T.x - karinaUnit.x, T.z - karinaUnit.z);
        const ic = T.mode === 'rush' ? V5625_SVG_RUN : V5625_SVG_SWORD;
        const html = ic + '<span>' + (T.mode === 'rush' ? '달려가기' : '잡으면서 가기') + ' · ' + escHtml(T.zoneName || T.zoneId) + ' <em>' + d.toFixed(1) + ' 남음' + (T.engaging ? ' · 교전 중' : '') + '</em></span>';
        if (th._h !== html) { th.innerHTML = html; th._h = html; }
        if (!th.classList.contains('on')) th.classList.add('on');
      } else if (th.classList.contains('on')) { th.classList.remove('on'); th.innerHTML = ''; th._h = ''; }
    }
  } catch (e) {}
  const V = V5625.view; const el = document.getElementById('xrBanner'); if (!V || !el) return;
  if (v5625UiBlocking()) {              /* 시트/아지트/가방 열림 중 — 배너 숨김 + 타이머 정지(보류) */
    if (!V.pausedAt) { V.pausedAt = Date.now(); el.hidden = true; }
    return;
  }
  if (V.pausedAt) { V.deadline += Date.now() - V.pausedAt; V.pausedAt = 0; el.hidden = false; }
  const leftMs = V.deadline - Date.now();
  const tb = document.getElementById('xrTimer');
  if (tb) { const b = tb.querySelector('b'); const txt = Math.max(0, leftMs / 1000).toFixed(1); if (b && b.textContent !== txt) b.textContent = txt; tb.classList.toggle('over', leftMs < 3000); }
  if (leftMs <= 0) v5625AutoPick();
}
function v5625OnUiClosed() {
  if (v5625UiBlocking() || !state.playing) return;
  try {
    if (V5625.pendingZone) {
      V5625.pendingZone = false;
      const z = state.zoneDef || (typeof currentZoneDef === 'function' ? currentZoneDef() : null);
      if (z && !v5613SeenZonesHas(state.map + ':' + z.id)) v5613OnZoneEntered(z);
    }
  } catch (e) {}
  try { if (V5625.pending && !V5625.view) { V5625.pending = null; v5625CheckCrossroads(); } } catch (e) {}
  try { if (!V5625.view && !V5625.pending) v5625CheckCrossroads(); } catch (e) {}
}
function v5625OnDocClick(e) {
  const t = e.target && e.target.closest ? e.target : null; if (!t) return;
  const ob = t.closest('[data-xr-opt]'); if (ob) { e.preventDefault(); v5625OnOpt(ob.getAttribute('data-xr-opt')); return; }
  const tb = t.closest('[data-xr-travel]'); if (tb) { e.preventDefault(); v5625OnTravel(tb.getAttribute('data-xr-travel')); return; }
  const bb = t.closest('[data-xr-boss]'); if (bb) { e.preventDefault(); v5625OnBoss(bb.getAttribute('data-xr-boss')); return; }
}
document.addEventListener('click', v5625OnDocClick);

/* ── 3. [잡으면서 가기] vs [그냥 달려가기] — 실제 이동 AI ── */
function v5625ZoneGameId(zoneId) {
  if (state.map === 'highway' && zoneId === 'ruins') return 'gw_ruins';
  return zoneId;
}
function v5625ZoneTarget(zoneId) {
  const gid = v5625ZoneGameId(zoneId);
  const z = (typeof CONT_ZONE_BY_ID !== 'undefined') ? CONT_ZONE_BY_ID[gid] : null;
  if (z) {
    const sp = z.spawn || (z.anchors && z.anchors[0]);
    if (sp) { const x = worldXFromBgU(sp[0]); const zz = zFromBgV(sp[1]); if (zz != null && isFinite(x) && isFinite(zz)) return { x: clamp(x, state.island.xMin + 0.2, state.island.xMax - 0.2), z: clamp(zz, WORLD_Z_MIN + 0.05, WORLD_Z_MAX - 0.05), kind: 'zone', gid: gid, zoneName: z.name }; }
  }
  const D = CONT.maps[state.map] || {};
  const b = (D.bosses || []).find(b2 => b2.zone === zoneId || b2.zone === gid);
  if (b) { const x = worldXFromBgU(b.u); const zz = zFromBgV(b.v); if (zz != null) return { x: clamp(x, state.island.xMin + 0.2, state.island.xMax - 0.2), z: clamp(zz, WORLD_Z_MIN + 0.05, WORLD_Z_MAX - 0.05), kind: 'boss', gid: gid, zoneName: b.name || zoneId }; }
  if (state.map === 'island' && zoneId === 'boss_room') { const x = worldXFromBgU(PORTAL.u); const zz = zFromBgV(PORTAL.v); if (zz != null) return { x: clamp(x, state.island.xMin + 0.2, state.island.xMax - 0.2), z: clamp(zz, WORLD_Z_MIN + 0.05, WORLD_Z_MAX - 0.05), kind: 'portal', gid: zoneId, zoneName: BOSS_ROOM.name }; }
  return null;
}
function v5625TravelToZone(zoneId, travelMode, zoneName) {
  if (!karinaUnit) return { ok: false, reason: 'no_leader' };
  const mode = travelMode === 'rush' ? 'rush' : 'fight';
  const tgt = v5625ZoneTarget(zoneId);
  if (!tgt) { try { toast('그 길로는 아직 이어지지 않았습니다', ''); } catch (e) {} return { ok: false, reason: 'no_target', zoneId: zoneId }; }
  const curId = v5625ZoneIdNow(); const gid = v5625ZoneGameId(zoneId);
  if (curId === zoneId || curId === gid) {
    state.v5625Travel = null;
    try { toast('이미 ' + (zoneName || tgt.zoneName || '이 구역') + ' — 바로 사냥을 시작합니다', 'teal'); } catch (e) {}
    state.lastV5625Travel = { at: Date.now(), zoneId: zoneId, zoneName: zoneName || tgt.zoneName || '', mode: mode, ok: true, already: true, map: state.map };
    V5625.travelLog.push(state.lastV5625Travel); if (V5625.travelLog.length > 12) V5625.travelLog.shift();
    return { ok: true, already: true, zoneId: zoneId };
  }
  const dist0 = Math.hypot(tgt.x - karinaUnit.x, tgt.z - karinaUnit.z);
  const T = { active: true, mode: mode, zoneId: zoneId, gid: gid, zoneName: zoneName || tgt.zoneName || '', kind: tgt.kind, x: tgt.x, z: tgt.z, map: state.map,
    startedAt: Date.now(), gameT0: (state.gameT || 0), dist0: dist0, timeoutGame: Math.max(16, dist0 * 1.9 + 12), fights: 0, engaging: false,
    startX: karinaUnit.x, startZ: karinaUnit.z, travelled: 0, lastX: karinaUnit.x, lastZ: karinaUnit.z, kill0: (save && save.kills) || 0, stopGameT: 0, sprintMul: 1.42 };
  state.v5625Travel = T;
  try { toast((mode === 'rush' ? '달려가기 — ' : '잡으면서 가기 — ') + (T.zoneName || '목표 구역') + ' 쪽으로 출발', 'teal'); } catch (e) {}
  return { ok: true, zoneId: zoneId, mode: mode, x: +tgt.x.toFixed(2), z: +tgt.z.toFixed(2), dist0: +dist0.toFixed(2), kind: tgt.kind };
}
function v5625TravelFinish(ok, reason) {
  const T = state.v5625Travel; if (!T) return;
  T.active = false;
  const dur = (state.gameT || 0) - T.gameT0;
  state.lastV5625Travel = { at: Date.now(), zoneId: T.zoneId, zoneName: T.zoneName, mode: T.mode, ok: !!ok, reason: reason || '', durationGame: +dur.toFixed(2), dist0: +T.dist0.toFixed(2), travelled: +T.travelled.toFixed(2), fights: T.fights, kills: ((save && save.kills) || 0) - T.kill0, stopGameT: +T.stopGameT.toFixed(2), start: [+T.startX.toFixed(2), +T.startZ.toFixed(2)], end: karinaUnit ? [+karinaUnit.x.toFixed(2), +karinaUnit.z.toFixed(2)] : null, map: T.map };
  V5625.travelLog.push(state.lastV5625Travel); if (V5625.travelLog.length > 12) V5625.travelLog.shift();
  state.v5625Travel = null;
  try {
    if (ok) toast('도착 — ' + (T.zoneName || '목표 구역') + ' · ' + (T.mode === 'rush' ? '달려오기 완료, 자동 사냥 재개' : '이동 완료, 자동 사냥 재개'), 'gold');
    else if (reason === 'timeout') toast('이동이 지체되어 자동 사냥으로 전환합니다', '');
  } catch (e) {}
}
function v5625TravelStep(u, dt, t, c) {
  const T = state.v5625Travel;
  if (!T || !T.active) return false;
  if (T.map !== state.map) { v5625TravelFinish(false, 'map_change'); return false; }
  if (!u.alive) { v5625TravelFinish(false, 'down'); return false; }
  const k = state.keys || {};
  if (k.d || k.a || k.s || k.w || (state.joy && state.joy.active && state.joy.moved)) { v5625TravelFinish(false, 'manual'); return false; }
  const curId = v5625ZoneIdNow(); const dist = Math.hypot(T.x - u.x, T.z - u.z);
  const arriveR = T.kind === 'zone' ? 0.95 : 1.55;
  if (curId === T.zoneId || curId === T.gid || dist < arriveR) { v5625TravelFinish(true, 'arrived'); return false; }
  if ((state.gameT || 0) - T.gameT0 > T.timeoutGame) { v5625TravelFinish(false, 'timeout'); return false; }
  const pers = c.moveSpdMul || 1; const g = greenMul();
  if (T.mode === 'fight') {
    /* 잡으면서 가기 — 인식 반경(5.2) 내 적 발견 → 일시 정지해 교전·처치 → 처치 후 다시 목표 구역으로 이동 재개 */
    u.atkT -= dt; u.skillCd -= dt;
    if (u.heroCd) for (const _hk in u.heroCd) if (u.heroCd[_hk] > 0) u.heroCd[_hk] = Math.max(0, u.heroCd[_hk] - dt);
    let tgt = null;
    if (!safeZoneAtWorld(u.x, u.z)) tgt = nearestEnemy(u, 5.2);
    if (tgt) {
      if (!T.engaging) { T.engaging = true; T.fights++; }
      noteCombatStart(u);
      if (u.target !== tgt) { u.target = tgt; u.atkT = Math.min(u.atkT, 0.10); }
      const dd = Math.hypot(tgt.x - u.x, tgt.z - u.z); const rng = c.range * 0.92;
      if (dd > rng) {
        const sp = MOVE_SPD.leaderAuto * pers * g * (c.key === 'seiren' ? 1.08 : 1);
        const step = Math.min(sp * dt, dd - rng + 0.02);
        const dx = tgt.x - u.x, dz = tgt.z - u.z;
        const mdir = navMoveTo(u, tgt.x, tgt.z, step, dt, UNIT_COL_R);
        u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
        u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 11);
        u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;
      } else {
        u.moving = false; u.walkSpeed = 0; u.curSpd = 0;
        faceTarget(u, tgt.x, tgt.z, dt, 12);
        if (u.atkT <= 0 && u.attackT < 0) { u.atkT = allyAtkDelay(u); triggerAllyAttack(u, tgt); }
      }
      T.stopGameT += dt;
      return true;
    }
    if (T.engaging) { T.engaging = false; }
    u.target = null;
    const sp = MOVE_SPD.leaderAuto * pers * g * (c.key === 'seiren' ? 1.08 : 1);
    const step = Math.min(sp * dt, dist + 0.05);
    const dx = T.x - u.x, dz = T.z - u.z;
    const mdir = navMoveTo(u, T.x, T.z, step, dt, UNIT_COL_R);
    u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
    u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 10);
    u.moving = true; u.walkSpeed = 0.9; u.curSpd = sp;
    T.travelled += Math.hypot(u.x - T.lastX, u.z - T.lastZ); T.lastX = u.x; T.lastZ = u.z;
    return true;
  }
  /* 그냥 달려가기 — 적/어그로 무시(타겟 락·자동 공격 정지) · 피격에도 안 멈춤 · 목표까지 직진 질주 → 도착 직후 자동 사냥 재개 */
  u.target = null;
  if (u.attackT >= 0) { u.attackT = -1; if (u.slash) u.slash.visible = false; }
  const sp = MOVE_SPD.leaderAuto * T.sprintMul * pers * g * (c.key === 'seiren' ? 1.08 : 1);
  const step = Math.min(sp * dt, dist + 0.05);
  const dx = T.x - u.x, dz = T.z - u.z;
  const mdir = navMoveTo(u, T.x, T.z, step, dt, UNIT_COL_R);
  u.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
  u.yaw += shortest(u.targetYaw - u.yaw) * Math.min(1, dt * 12);
  u.moving = true; u.walkSpeed = 1; u.curSpd = sp;
  T.travelled += Math.hypot(u.x - T.lastX, u.z - T.lastZ); T.lastX = u.x; T.lastZ = u.z;
  return true;
}

/* ── 4. 전 캐릭터 목록 정렬 5종 · 등급 필터 ── */
const V5625_SORTS = [{ id: 'grade', label: '등급순' }, { id: 'power', label: '전투력순' }, { id: 'new', label: '최신 획득순' }, { id: 'lv', label: '레벨순' }, { id: 'name', label: '이름순' }];
const V5625_GRADE_FILTERS = [{ id: 'all', label: '전체' }, { id: 'hidden', label: '히든' }, { id: 'legend', label: '전설' }, { id: 'epic', label: '영웅' }, { id: 'rare', label: '희귀' }, { id: 'uncommon', label: '매직' }, { id: 'common', label: '일반' }];
function v5625NormSort(s) { return ({ grade: 1, power: 1, 'new': 1, lv: 1, name: 1 })[s] ? s : 'grade'; }
function v5625NormGrade(g) { return V5625_GRADE_FILTERS.some(x => x.id === g) ? g : 'all'; }
function v5625SortLabel(s) { const x = V5625_SORTS.find(x => x.id === s); return x ? x.label : '등급순'; }
function v5625GradeCounts(list) {
  const o = { all: list.length, hidden: 0, legend: 0, epic: 0, rare: 0, uncommon: 0, common: 0 };
  for (const c of list) { if (c && o[c.grade] != null) o[c.grade]++; }
  return o;
}
function v5625FilterGrade(list, g) { g = v5625NormGrade(g); if (g === 'all') return list; return list.filter(c => c && c.grade === g); }
function v5625AcqIndex(c) {
  const arr = (save && save.owned) || [];
  const i = arr.indexOf(c); if (i >= 0) return i;
  const id = c && (c.id || (c._comp && c._comp.id));
  if (!id) return 0;
  const j = arr.findIndex(x => x && x.id === id); return j >= 0 ? j : 0;
}
function v5625SortList(list, sort) {
  sort = v5625NormSort(sort);
  const rankOf = c => ((GRADES[c.grade] || {}).rank || 0);
  const out = list.slice();
  if (sort === 'power') out.sort((a, b) => ((b.combatPower || 0) - (a.combatPower || 0)) || (rankOf(b) - rankOf(a)) || ((b.lv || 1) - (a.lv || 1)) || String(a.name || '').localeCompare(String(b.name || ''), 'ko'));
  else if (sort === 'new') out.sort((a, b) => (v5625AcqIndex(b) - v5625AcqIndex(a)) || (rankOf(b) - rankOf(a)) || ((b.lv || 1) - (a.lv || 1)));
  else if (sort === 'lv') out.sort((a, b) => ((b.lv || 1) - (a.lv || 1)) || (rankOf(b) - rankOf(a)) || String(a.name || '').localeCompare(String(b.name || ''), 'ko'));
  else if (sort === 'name') out.sort((a, b) => String(a.name || '').localeCompare(String(b.name || ''), 'ko'));
  else out.sort((a, b) => (rankOf(b) - rankOf(a)) || ((b.lv || 1) - (a.lv || 1)) || String(a.name || '').localeCompare(String(b.name || ''), 'ko'));
  return out;
}
function v5625ListBarHtml(listKey, sort, grade, gcount) {
  const gchips = V5625_GRADE_FILTERS.map(f => '<button class="rchip gchip' + (grade === f.id ? ' on' : '') + '" type="button" data-act="list-grade" data-list="' + listKey + '" data-grade="' + f.id + '" aria-pressed="' + (grade === f.id) + '" style="--gc:' + ((GRADES[f.id] || {}).color || '#cfd6e2') + '">' + f.label + (gcount ? ' <b>' + (gcount[f.id] || 0) + '</b>' : '') + '</button>').join('');
  const schips = V5625_SORTS.map(s => '<button class="rchip schip' + (sort === s.id ? ' on' : '') + '" type="button" data-act="list-sort" data-list="' + listKey + '" data-sort="' + s.id + '" aria-pressed="' + (sort === s.id) + '">' + s.label + '</button>').join('');
  return '<div class="v5625-listbar" data-list="' + listKey + '" data-sort="' + sort + '" data-grade="' + grade + '">' +
    '<div class="v5625-chips v5625-grades" role="group" aria-label="등급 필터">' + gchips + '</div>' +
    '<div class="v5625-chips v5625-sorts" role="group" aria-label="정렬">' + schips + '</div></div>';
}
function v5625AgitRosterHtml(snap) {
  const _as = v5625NormSort(state.agitSort), _ag = v5625NormGrade(state.agitGrade);
  const all = (snap.roster || []).map(function (p) { const c = compById(p.id) || {}; return Object.assign({}, p, { grade: c.grade || 'common', lv: c.lv || 1, combatPower: c.combatPower || 0 }); });
  const list = v5625SortList(v5625FilterGrade(all, _ag), _as);
  return v5625ListBarHtml('agit', _as, _ag, v5625GradeCounts(all)) + '<div class="ag-stam-list" data-sort="' + _as + '" data-grade="' + _ag + '">' + agitRosterHtml({ roster: list }) + '</div>';
}

/* ═════════════ v5.6.14 — 10연차 대성당 2D 전신 누끼 레이어드 무대 (0 크레딧 · ?v=5614) ═════════════ */"""
rep('/* ═════════════ v5.6.14 — 10연차 대성당 2D 전신 누끼 레이어드 무대 (0 크레딧 · ?v=5614) ═════════════ */', GLUE, 1, 'glue-section')

# ── 13b. 보스 확인 모달 — getPrompt 에 없는 bossName 을 정본 crossroad 옵션에서 보춍 ──
rep("function v5625OpenBossConfirm(o) {\n  V5625.bossConfirmOpt = o;",
    "function v5625OpenBossConfirm(o) {\n  /* v5.6.25: 모듈 getPrompt 는 bossName 을 빼고 주므로 정본 crossroad 옵션에서 보스 이름을 보춍 */\n  try { const md = v5625Mod(); const cr = (md && md.mod && md.mod.getCrossroad && V5625.view) ? md.mod.getCrossroad(V5625.view.crossroadId) : null; const full = cr && (cr.options || []).find(x => x.id === o.id); if (full && full.bossName) o = Object.assign({}, o, { bossName: full.bossName }); } catch (e) {}\n  V5625.bossConfirmOpt = o;", 1, 'boss-confirm-name')

# ── 14. v5625 검증 API ────────────────────────────────────────────────
API = r"""  /* ═══ v5.6.25 검증 API — 빈 15평 아지트 · [전투력순] 만석 교체 · 전 6맵 갈림길 배너 · 잡으면서/달려가기 AI · Z축 ×1.28 · 목록 정렬/등급 필터 ═══ */
  A.v5625 = {
    version: 'v5.6.25',
    info: () => ({ version: 'v5.6.25', title: document.title, map: state.map, errors: (window.__errors || []).length,
      badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
      scripts: Array.from(document.querySelectorAll('script[src*="crossroads"],script[src*="hideout"]')).map(x => x.getAttribute('src')),
      hasIsland: !!window.Jiu3dIslandCrossroads, hasContinent: !!window.Jiu3dContinentCrossroads,
      islandVersion: window.Jiu3dIslandCrossroads ? Jiu3dIslandCrossroads.VERSION : null, contVersion: window.Jiu3dContinentCrossroads ? Jiu3dContinentCrossroads.VERSION : null,
      isoZSpdMul: ISO_Z_SPD_MUL, seenZonesKey: V5613_SEEN_ZONES_KEY,
      mod: (() => { const md = v5625Mod(); return md ? { kind: md.kind, map: md.map, hasMod: !!md.mod } : null; })() }),
    mod: () => { const md = v5625Mod(); return md ? { kind: md.kind, map: md.map, hasMod: !!md.mod } : null; },
    ctx: () => v5625Ctx(),
    persona: () => ({ persona: v5625Persona(), name: v5625PersonaName(), defaultTravel: v5625PersonaDefaultTravel(), traits: v5625LeaderTrait() }),
    evaluate: () => { const md = v5625Mod(); if (!md || !md.mod) return { action: 'no_map' }; const ev = md.mod.evaluate(v5625Ctx()); return { action: ev.action, id: ev.crossroadId, stage: ev.stage, map: ev.map || md.map, reason: ev.reason }; },
    checkNow: () => v5625CheckCrossroads(),
    banner: () => {
      const el = document.getElementById('xrBanner'); const V = V5625.view;
      if (!el) return { exists: false, visible: false };
      const opts = Array.from(el.querySelectorAll('[data-xr-opt]')).map(b => ({ id: b.getAttribute('data-xr-opt'), label: (b.querySelector('b') || {}).textContent || '', hint: (b.querySelector('span') || {}).textContent || '', boss: b.classList.contains('boss') }));
      const modes = Array.from(el.querySelectorAll('[data-xr-travel]')).map(b => ({ id: b.getAttribute('data-xr-travel'), label: (b.querySelector('b') || {}).textContent || '', desc: (b.querySelector('.xr-mtxt span') || {}).textContent || '', on: b.classList.contains('on'), svg: !!b.querySelector('svg') }));
      const txt = el.innerText || '';
      return { exists: true, visible: !el.hidden && el.classList.contains('on'), stage: V ? V.stage : null, crossroadId: V ? V.crossroadId : null, map: V ? V.map : null, kind: V ? V.kind : null,
        title: (el.querySelector('.xr-title') || {}).textContent || '', kicker: (el.querySelector('.xr-kick') || {}).textContent || '',
        timer: (el.querySelector('#xrTimer b') || {}).textContent || '', timerOver: !!el.querySelector('#xrTimer.over'),
        text: txt.replace(/\s+/g, ' ').trim(), options: opts, travelModes: modes,
        optId: V ? V.optId : null, bossOk: V ? !!V.bossOk : false, paused: V ? !!V.pausedAt : false,
        deadlineLeftMs: V ? Math.max(0, V.deadline - Date.now()) : 0, autoMs: V ? V.autoMs : 0,
        bannedHits: ((txt.match(/Lv\.?|레벨|해금|오픈|권장/g) || []).length),
        rect: (() => { const r = el.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; })(),
        overlay: (() => { const r = el.getBoundingClientRect(); return +(r.width * r.height / Math.max(1, innerWidth * innerHeight)).toFixed(3); })() };
    },
    clickOption: (id) => { const b = document.querySelector('#xrBanner [data-xr-opt="' + String(id) + '"]'); if (!b) return { ok: false, reason: 'no_button' }; b.click(); return { ok: true }; },
    clickTravel: (mode) => { const b = document.querySelector('#xrBanner [data-xr-travel="' + String(mode) + '"]'); if (!b) return { ok: false, reason: 'no_button' }; b.click(); return { ok: true }; },
    bossConfirm: () => { const m = document.getElementById('xrBoss'); if (!m) return { exists: false, open: false }; return { exists: true, open: !m.hidden, text: (m.innerText || '').replace(/\s+/g, ' ').trim(), buttons: Array.from(m.querySelectorAll('[data-xr-boss]')).map(b => ({ act: b.getAttribute('data-xr-boss'), label: b.textContent.trim() })), last: V5625.lastBossConfirm || null }; },
    clickBoss: (act) => { const b = document.querySelector('#xrBoss [data-xr-boss="' + String(act) + '"]'); if (!b) return { ok: false }; b.click(); return { ok: true }; },
    forceAutoPick: () => { if (V5625.view) V5625.view.deadline = Date.now() - 1; return true; },
    setDeadline: (ms) => { if (V5625.view) V5625.view.deadline = Date.now() + Math.max(0, Number(ms) || 0); return V5625.view ? V5625.view.deadline - Date.now() : -1; },
    closeBanner: (reason) => { v5625CloseBanner(reason || 'api'); return true; },
    last: () => ({ result: V5625.lastResult, auto: V5625.lastAuto, rumorToast: V5625.lastRumorToast || null, closeReasons: (V5625.closeReasons || []).slice(-6), lastClosed: V5625.lastBannerClosed, bannerCount: V5625.bannerCount, autoCount: V5625.autoCount }),
    seen: () => { const isl = window.Jiu3dIslandCrossroads, cont = window.Jiu3dContinentCrossroads; const keys = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf('_xr_v1:seen:') >= 0) keys.push(k); } } catch (e) {}
      return { island: isl ? isl.exportSeen() : null, continent: cont ? cont.exportSeen() : null, keys: keys }; },
    resetSeen: (what) => { try { if (window.Jiu3dIslandCrossroads && what !== 'continent') Jiu3dIslandCrossroads.resetSeen(); if (window.Jiu3dContinentCrossroads && what !== 'island') Jiu3dContinentCrossroads.resetSeen(); } catch (e) {} return true; },
    seenZones: () => ({ key: V5613_SEEN_ZONES_KEY, list: v5613SeenZonesList(), raw: (() => { try { return window.localStorage.getItem(V5613_SEEN_ZONES_KEY); } catch (e) { return null; } })() }),
    resetSeenZones: () => { try { window.localStorage.removeItem(V5613_SEEN_ZONES_KEY); state._v5613SeenZones = null; } catch (e) {} return true; },
    syncZone: () => { try { syncZoneState(); } catch (e) {} return { zone: state.zoneDef ? state.zoneDef.id : null, pendingZone: !!V5625.pendingZone, pending: V5625.pending || null }; },
    zoneEnter: (id) => { const z = (typeof CONT_ZONE_BY_ID !== 'undefined') ? CONT_ZONE_BY_ID[id] : null; if (!z) return { ok: false, reason: 'no_zone' }; try { v5613OnZoneEntered(z); } catch (e) {} return { ok: true, zone: z.id, pendingZone: !!V5625.pendingZone, seen: v5613SeenZonesHas(state.map + ':' + z.id), banner: !!V5625.view }; },
    blocking: () => ({ blocking: v5625UiBlocking(), sheet: state.sheet || null, agit: !!state.agitRoomOpen, hideoutOpen: !!(typeof HIDEOUT !== 'undefined' && HIDEOUT && HIDEOUT.isOpen && HIDEOUT.isOpen()), cc: !!state.ccOpen, ldOpen: !!(V5613.view) }),
    travel: () => { const T = state.v5625Travel; const u = karinaUnit; return { active: !!(T && T.active), mode: T ? T.mode : null, zoneId: T ? T.zoneId : null, zoneName: T ? T.zoneName : null, kind: T ? T.kind : null, target: T ? { x: +T.x.toFixed(3), z: +T.z.toFixed(3) } : null, engaging: !!(T && T.engaging), fights: T ? T.fights : 0, dist: (T && u) ? +Math.hypot(T.x - u.x, T.z - u.z).toFixed(3) : null,
      leader: u ? { x: +u.x.toFixed(3), z: +u.z.toFixed(3), zone: v5625ZoneIdNow(), moving: !!u.moving, curSpd: +(u.curSpd || 0).toFixed(3), target: u.target ? (u.target.variant || u.target.kind) : null, hp: Math.round(u.hp), attackT: u.attackT, yaw: +u.yaw.toFixed(2) } : null,
      last: state.lastV5625Travel || null, log: (V5625.travelLog || []).slice(-6), timeoutGame: T ? +T.timeoutGame.toFixed(1) : null, gameT: +(state.gameT || 0).toFixed(2), stopGameT: T ? +T.stopGameT.toFixed(2) : 0 }; },
    startTravel: (zoneId, mode) => v5625TravelToZone(zoneId, mode, zoneId),
    stopTravel: () => { if (state.v5625Travel && state.v5625Travel.active) v5625TravelFinish(false, 'api'); return true; },
    zoneTarget: (zoneId) => { const t = v5625ZoneTarget(zoneId); return t ? { x: +t.x.toFixed(3), z: +t.z.toFixed(3), kind: t.kind, gid: t.gid, zoneName: t.zoneName || null } : null; },
    zoneGameId: (zoneId) => v5625ZoneGameId(zoneId),
    travelHud: () => { const el = document.getElementById('xrTravelHud'); return el ? { on: el.classList.contains('on'), text: (el.innerText || '').replace(/\s+/g, ' ').trim() } : null; },
    screen: () => { const u = karinaUnit; if (!u) return null; const s = A.worldToScreen(u.x, 0, u.z); return { sx: +s.x.toFixed(2), sy: +s.y.toFixed(2), x: +u.x.toFixed(4), z: +u.z.toFixed(4) }; },
    listUi: (which) => {
      const act = (b) => b ? b.textContent.trim() : '';
      if (which === 'roster') { const g = document.getElementById('rosterGrid'); const bar = document.querySelector('.v5625-listbar[data-list="roster"]');
        return { bar: !!bar, sort: state.rosterSort || 'grade', grade: state.rosterGrade || 'all', status: state.rosterFilter || 'all',
          ids: g ? Array.from(g.querySelectorAll('.rcard')).map(e => e.getAttribute('data-cid')) : [], names: g ? Array.from(g.querySelectorAll('.rcard')).map(e => e.getAttribute('data-name')) : [], count: g ? g.querySelectorAll('.rcard').length : 0,
          countText: (document.getElementById('rosterCount') || {}).textContent || '',
          gradeChips: bar ? Array.from(bar.querySelectorAll('[data-act="list-grade"]')).map(act) : [], sortChips: bar ? Array.from(bar.querySelectorAll('[data-act="list-sort"]')).map(act) : [],
          activeGrade: bar ? act(bar.querySelector('[data-act="list-grade"].on')) : '', activeSort: bar ? act(bar.querySelector('[data-act="list-sort"].on')) : '' }; }
      if (which === 'pick') { const rows = Array.from(document.querySelectorAll('#sheetBody .pick-row')); const bar = document.querySelector('.v5625-listbar[data-list="pick"]');
        return { bar: !!bar, sort: state.pickSort || 'grade', grade: state.pickGrade || 'all', ids: rows.map(e => e.getAttribute('data-id')), names: rows.map(e => ((e.querySelector('.pick-name b') || {}).textContent || '')), count: rows.length,
          gradeChips: bar ? Array.from(bar.querySelectorAll('[data-act="list-grade"]')).map(act) : [], sortChips: bar ? Array.from(bar.querySelectorAll('[data-act="list-sort"]')).map(act) : [],
          activeGrade: bar ? act(bar.querySelector('[data-act="list-grade"].on')) : '', activeSort: bar ? act(bar.querySelector('[data-act="list-sort"].on')) : '' }; }
      if (which === 'exped') { const chips = Array.from(document.querySelectorAll('#sheetBody .pm-chip[data-act="exped-pick"]')); const bar = document.querySelector('.v5625-listbar[data-list="exped"]');
        return { bar: !!bar, sort: state.expedSort || 'grade', grade: state.expedGrade || 'all', ids: chips.map(e => e.getAttribute('data-id')), names: chips.map(e => ((e.querySelector('.nm') || {}).textContent || '').trim()), count: chips.length,
          activeGrade: bar ? act(bar.querySelector('[data-act="list-grade"].on')) : '', activeSort: bar ? act(bar.querySelector('[data-act="list-sort"].on')) : '' }; }
      if (which === 'agit') { const rows = Array.from(document.querySelectorAll('#sheetBody .ag-stam')); const bar = document.querySelector('.v5625-listbar[data-list="agit"]');
        return { bar: !!bar, sort: state.agitSort || 'grade', grade: state.agitGrade || 'all', ids: rows.map(e => e.getAttribute('data-id')), names: rows.map(e => ((e.querySelector('.ag-stam-nm') || {}).textContent || '')), count: rows.length,
          activeGrade: bar ? act(bar.querySelector('[data-act="list-grade"].on')) : '', activeSort: bar ? act(bar.querySelector('[data-act="list-sort"].on')) : '' }; }
      return null;
    },
    listClick: (which, kind, val) => { const sel = '.v5625-listbar[data-list="' + which + '"] [data-act="list-' + kind + '"][data-' + kind + '="' + val + '"]'; const b = document.querySelector(sel); if (!b) return false; b.click(); return true; },
    autoFill: (by) => v5616AutoFillParty(by),
    autoInfo: () => ({ partyMax: PARTY_MAX, party: (save.party || []).slice(), partyNames: (save.party || []).map(id => (compById(id) || {}).name || id), partyCount: mainPartyIds().length,
      owned: (save.owned || []).map(c => ({ id: c.id, name: c.name, grade: c.grade, lv: c.lv, combatPower: c.combatPower || 0 })) })
  };
  A.v5621PortalGo = (u, v) => { if (!karinaUnit) return null; const w = A.v5621PortalWorld(u, v);"""
rep("  A.v5621PortalGo = (u, v) => { if (!karinaUnit) return null; const w = A.v5621PortalWorld(u, v);", API, 1, 'v5625-api')

io.open(P, 'w', encoding='utf-8').write(s)
print('INDEX PATCH OK  %d -> %d bytes (+%d)' % (orig_len, len(s), len(s) - orig_len))

# ══════════════════════════════════════════════════════════════════════
#  PART B — assets/jiu3d_hideout_v5617.js (아지트 모듈)
# ══════════════════════════════════════════════════════════════════════
h = io.open(H, encoding='utf-8').read()
horig = len(h)
hlog = []


def hrep(old, new, n=1, label=''):
    global h
    c = h.count(old)
    assert c == n, f'[hideout:{label}] expected {n}, got {c} :: {old[:100]!r}'
    h = h.replace(old, new)
    hlog.append((label or old[:40], n))


hrep("  var VERSION = '5.6.17';\n  var ASSET_VER = '5617';", "  var VERSION = '5.6.25';\n  var ASSET_VER = '5625';", 1, 'version')
hrep("  var STAGE_T1 = 'assets/hideout/hideout_15p_stage.webp';",
     "  var STAGE_T1 = 'assets/hideout/hideout_15p_empty.webp';   /* v5.6.25: 빈 15평 오두막 여관방 (사람 0명 · 낯선 NPC 6명 구워진 배경 폐기) — 진짜 내 동료 2D 누끼를 동적 배치 */", 1, 'stage-t1')

# rosterOf + ACTOR_SLOTS + counts (showcaseOf 뒤)
hrep("""    return out;
  }

  /* 상주 EXP 규칙 — 원정 EXP의 tier/10 (1/10 ~ 5/10) · 레벨 캡 = 최고 레벨 - 3 */""",
"""    return out;
  }

  /* ── v5.6.25: 인원 공식 — 출격 파티 최대 2명(리더 1 + 파티원 1) + 아지트 대기 최대 4명 = 총 6명 ──
     나머지 보유 동료는 [상세 목록]에서 본다. 빈 15평 방 무대의 6개 자연 좌표(식탁 주변·벽난로 곁·침대 앞·문 앞)에 세운다. */
  var ACTOR_SLOTS = [
    { x: 30.5, y: 59.0 },   /* ① 왼쪽 2층 침대 앞 */
    { x: 36.8, y: 68.2 },   /* ② 식탁 왼쪽 */
    { x: 51.5, y: 52.5 },   /* ③ 벽난로 곁 */
    { x: 60.2, y: 63.8 },   /* ④ 식탁 오른쪽 */
    { x: 64.8, y: 53.2 },   /* ⑤ 오른쪽 침대 앞 · 러그 */
    { x: 71.5, y: 72.5 }    /* ⑥ 아치문 앞 */
  ];
  var MAX_ROSTER = 6, MAX_STANDBY = 4;
  function rosterOf(save) {
    var out = [], seen = {};
    if (!save || !Array.isArray(save.owned)) return out;
    var ldr = null;
    for (var i = 0; i < save.owned.length; i++) if (save.owned[i] && save.owned[i].id === 'karina') { ldr = save.owned[i]; break; }
    if (ldr) { out.push({ c: ldr, role: 'leader', tag: '리더' }); var lk = residentKeyOf(ldr); if (lk) seen[lk] = 1; }
    var party = save.party || [];
    for (var p = 0; p < party.length && out.length < 2; p++) {
      var pc = null; for (var q = 0; q < save.owned.length; q++) if (save.owned[q] && save.owned[q].id === party[p]) { pc = save.owned[q]; break; }
      if (!pc || pc.id === 'karina') continue;
      var pk = residentKeyOf(pc); if (pk && seen[pk]) continue; if (pk) seen[pk] = 1;
      out.push({ c: pc, role: 'party', tag: '출격' });
    }
    var res = residentsOf(save), added = 0;
    for (var j = 0; j < res.length && added < MAX_STANDBY && out.length < MAX_ROSTER; j++) {
      var rk = residentKeyOf(res[j]); if (rk && seen[rk]) continue; if (rk) seen[rk] = 1;
      out.push({ c: res[j], role: 'standby', tag: '대기' }); added++;
    }
    return out;
  }
  function rosterCounts(save) {
    var r = rosterOf(save), party = 0, standby = 0;
    for (var i = 0; i < r.length; i++) { if (r[i].role === 'standby') standby++; else party++; }
    var total = (save && Array.isArray(save.owned)) ? save.owned.length : 0;
    return { shown: r.length, party: party, standby: standby, empty: Math.max(0, MAX_ROSTER - r.length), totalOwned: total, restOwned: Math.max(0, total - r.length) };
  }

  /* 상주 EXP 규칙 — 원정 EXP의 tier/10 (1/10 ~ 5/10) · 레벨 캡 = 최고 레벨 - 3 */""", 1, 'rosterOf')

hrep("""  var S = {
    open: false, mode: 'home', tier: 1, t0: 0,
    fail: null, lastSnapshot: null, lastPartyResult: null,
    stageLoaded: {}, modelErrors: [], residentShown: []
  };""",
"""  var S = {
    open: false, mode: 'home', tier: 1, t0: 0,
    fail: null, lastSnapshot: null, lastPartyResult: null,
    stageLoaded: {}, modelErrors: [], residentShown: [], actorShown: []
  };""", 1, 'S')

# applyStage: 동적 누끼 레이어 레이아웃 연결
hrep("""    /* 1등급: 오른쪽 어두운 회색 체력단련장 바닥 완전 숨김 (별도 잠금 오버레이 0 — 우상단 소형 칩만) */
    var gl = document.getElementById('agitGymLock'); if (gl) { gl.hidden = true; gl.innerHTML = ''; }
  }""",
"""    /* 1등급: 오른쪽 어두운 회색 체력단련장 바닥 완전 숨김 (별도 잠금 오버레이 0 — 우상단 소형 칩만) */
    var gl = document.getElementById('agitGymLock'); if (gl) { gl.hidden = true; gl.innerHTML = ''; }
    try { layoutActorLayer(); } catch (e) {}
  }

  /* ── v5.6.25: 빈 15평 방 무대 위 동적 2D 누끼 배치 (이미지 object-fit:cover 박스와 1:1 좌표) ── */
  function actorLayerEl() {
    var st = document.getElementById('agitStage'); if (!st) return null;
    var layer = document.getElementById('agitActors');
    if (!layer) { layer = document.createElement('div'); layer.className = 'hr-actors'; layer.id = 'agitActors'; layer.setAttribute('aria-hidden', 'true'); st.appendChild(layer); }
    return layer;
  }
  function layoutActorLayer() {
    var st = document.getElementById('agitStage'), img = document.getElementById('agitStageImg'), layer = actorLayerEl();
    if (!st || !layer) return null;
    var sw = st.clientWidth || 0, sh = st.clientHeight || 0;
    var iw = (img && img.naturalWidth) || 1344, ih = (img && img.naturalHeight) || 756;
    if (!sw || !sh) return null;
    var k = Math.max(sw / iw, sh / ih), dw = iw * k, dh = ih * k;
    var left = (sw - dw) / 2, top = (sh - dh) * 0.52;   /* CSS object-position: 50% 52% 와 동일 */
    var sig = [Math.round(left), Math.round(top), Math.round(dw), Math.round(dh)].join(',');
    if (layer.getAttribute('data-box') !== sig) {
      layer.setAttribute('data-box', sig);
      layer.style.left = left.toFixed(1) + 'px'; layer.style.top = top.toFixed(1) + 'px';
      layer.style.width = dw.toFixed(1) + 'px'; layer.style.height = dh.toFixed(1) + 'px';
    }
    return { left: left, top: top, w: dw, h: dh };
  }
  function renderActors() {
    var layer = actorLayerEl(); if (!layer) return 0;
    var save = callHook('save'); if (!save) { layer.innerHTML = ''; return 0; }
    var show = S.tier < 2;   /* 15평 빈 방(1등급) 무대 좌표 — 2등급+ 체력단련장 레이아웃에선 숨김 */
    layer.style.display = show ? '' : 'none';
    if (!show) { layer.innerHTML = ''; layer.setAttribute('data-count', '0'); S.actorShown = []; return 0; }
    var list = rosterOf(save), html = '';
    for (var i = 0; i < list.length && i < ACTOR_SLOTS.length; i++) {
      var e = list[i], c = e.c, sl = ACTOR_SLOTS[i];
      var G = (global.GRADES && global.GRADES[c.grade]) || null;
      var gc = (G && G.color) || (e.role === 'leader' ? '#ffd25a' : '#cfd6e2');
      var url = cutoutUrl(c.key);
      html += '<div class="hr-actor ' + e.role + '" data-slot="' + i + '" data-key="' + esc(c.key || '') + '" data-cid="' + esc(c.id || '') + '" data-role="' + e.role + '" style="left:' + sl.x + '%;top:' + sl.y + '%;--gc:' + gc + '">' +
        (url ? '<img src="' + url + '" alt="" draggable="false" loading="lazy" onerror="this.style.display=\\'none\\'">' : '<div class="hr-actor-fb">' + esc(String(c.name || '?').slice(0, 1)) + '</div>') +
        '<span class="hr-actor-tag"><b>' + esc(c.name) + '</b><i>Lv.' + (c.lv || 1) + ' · ' + e.tag + '</i></span></div>';
    }
    layer.innerHTML = html;
    layer.setAttribute('data-count', String(list.length));
    S.actorShown = list.map(function (x, ix) { return { id: x.c.id, key: x.c.key, name: x.c.name, lv: x.c.lv || 1, role: x.role, tag: x.tag, x: ACTOR_SLOTS[ix].x, y: ACTOR_SLOTS[ix].y }; });
    layoutActorLayer();
    return list.length;
  }""", 1, 'actors-fns')

# residentCardHtml: 출격 배지
hrep("    var tag = role === 'leader' ? '<em class=\"hr-rc-role lead\">리더</em>' : '';",
     "    var tag = role === 'leader' ? '<em class=\"hr-rc-role lead\">리더</em>' : (role === 'party' ? '<em class=\"hr-rc-role lead\">출격</em>' : '');", 1, 'card-tag')

# renderResidents: rosterOf 사용
hrep("""  function renderResidents() {
    var el = document.getElementById('agitResidents'); if (!el) return 0;
    var save = callHook('save'); if (!save) { el.innerHTML = ''; return 0; }
    var list = showcaseOf(save);
    S.residentShown = list.map(function (x) { return { id: x.c.id, key: x.c.key, name: x.c.name, role: x.role }; });""",
"""  function renderResidents() {
    var el = document.getElementById('agitResidents'); if (!el) return 0;
    var save = callHook('save'); if (!save) { el.innerHTML = ''; return 0; }
    var list = rosterOf(save);   /* v5.6.25: 출격 파티(최대 2) + 아지트 대기(최대 4) = 최대 6명 */
    S.residentShown = list.map(function (x) { return { id: x.c.id, key: x.c.key, name: x.c.name, role: x.role }; });""", 1, 'renderResidents')

# renderPartyBar: 만석 안내 문구 교체
hrep("""    var canAuto = (ps.partyCount || 1) < ((ps.partyMax || 1) + 1);""", """    var canAuto = true;   /* v5.6.25: 만석이어도 [전투력순]/[등급순] = 즉시 교체 */""", 1, 'partybar-canAuto')
hrep("      (canAuto ? '' : '<div class=\"hr-ps-note\">편성 자리가 가득 찼습니다 — 다른 동료로 바꾸려면 [상세 목록]</div>');",
     "      '<div class=\"hr-ps-note ok\">만석이어도 [전투력순] · [등급순] = 리더 고정 · 최고 동료로 즉시 교체 · 나머지 동료는 [상세 목록]</div>';", 1, 'partybar-note')

# onPartyBarClick: 교체/최적 토스트
hrep("""      if (r && r.ok) { try { callHook('toast', '자동 편성 — ' + (r.names || []).join(' · ') + ' (' + (act === 'power' ? '전투력순' : '등급순') + ')', 'gold'); } catch (e) {} }
      else if (r && r.reason === 'full') { try { callHook('toast', '편성 자리가 이미 가득 찼습니다 — [상세 목록]에서 교체', ''); } catch (e) {} }
      else { try { callHook('toast', '자동 편성할 수 있는 대기 동료가 없습니다', ''); } catch (e) {} }""",
"""      var _nm = (act === 'power' ? '전투력순' : '등급순');
      if (r && r.ok && r.replaced) { try { callHook('toast', _nm + ' 교체 — ' + (r.prevNames || []).join(' · ') + ' → ' + (r.names || []).join(' · ') + ' (편성 ' + (r.partyCount || 2) + '/2)', 'gold'); } catch (e) {} }
      else if (r && r.ok) { try { callHook('toast', _nm + ' 자동 편성 — ' + (r.names || []).join(' · ') + ' (편성 ' + (r.partyCount || 2) + '/2)', 'gold'); } catch (e) {} }
      else if (r && r.reason === 'optimal') { try { callHook('toast', act === 'power' ? '이미 최고 전투력 편성입니다' : '이미 최고 등급 편성입니다', ''); } catch (e) {} }
      else { try { callHook('toast', '자동 편성할 수 있는 대기 동료가 없습니다', ''); } catch (e) {} }""", 1, 'partybar-toast')

# snapshot: roster/counts 추가
hrep("""      residents: res.length, residentNames: res.slice(0, 8).map(function (c) { return c.name; }),
      residentsDistinct: res.length,""",
"""      residents: res.length, residentNames: res.slice(0, 8).map(function (c) { return c.name; }),
      residentsDistinct: res.length,
      /* v5.6.25: 화면 표시 인원 = 출격 파티(최대 2) + 아지트 대기(최대 4) = 최대 6명, 나머지는 [상세 목록] */
      roster: rosterOf(save).map(function (x) { return { id: x.c.id, key: x.c.key, name: x.c.name, lv: x.c.lv || 1, grade: x.c.grade, role: x.role, tag: x.tag }; }),
      rosterCounts: rosterCounts(save),
      shownResidents: rosterCounts(save).shown, partyShown: rosterCounts(save).party, standbyShown: rosterCounts(save).standby, emptySlots: rosterCounts(save).empty,""", 1, 'snapshot-roster')

# renderHud: 상주 배지 + actors 렌더
hrep("      '<span class=\"hr-chip res\" id=\"agitChipResident\"><i>상주</i><b>' + snap.residents + '명</b></span>' +",
     "      '<span class=\"hr-chip res\" id=\"agitChipResident\" title=\"출격 파티 최대 2명 + 아지트 대기 최대 4명 = 최대 6명 · 나머지는 [상세 목록]\"><i>상주</i><b>' + snap.shownResidents + '명</b><em class=\"hr-chip-sub\">출격 ' + snap.partyShown + ' · 대기 ' + snap.standbyShown + '</em></span>' +", 1, 'chip-resident')
hrep("""    renderPanel();
    applyStage();
    renderResidents();
    renderPartyBar();
    return snap;""",
"""    renderPanel();
    applyStage();
    try { renderActors(); } catch (e) {}
    renderResidents();
    renderPartyBar();
    return snap;""", 1, 'renderHud-actors')

# frame: 레이아웃 유지
hrep("""    var st = document.getElementById('agitStage');
    if (st && !st._bob) { st._bob = true; }
    return true;""",
"""    var st = document.getElementById('agitStage');
    if (st && !st._bob) { st._bob = true; }
    try { layoutActorLayer(); } catch (e) {}
    return true;""", 1, 'frame-layout')

# info(): actors 정보
hrep("""      residents: S.residentShown.slice(),
      snapshot: snap,""",
"""      residents: S.residentShown.slice(),
      actors: (S.actorShown || []).slice(), actorCount: (S.actorShown || []).length,
      actorLayer: (function () { var l = document.getElementById('agitActors'); return l ? { box: l.getAttribute('data-box'), display: l.style.display, count: l.getAttribute('data-count'), text: (l.innerText || '').replace(/\\s+/g, ' ').trim(), nodes: Array.from(l.querySelectorAll('.hr-actor')).map(function (a) { return { cid: a.getAttribute('data-cid'), key: a.getAttribute('data-key'), role: a.getAttribute('data-role'), left: a.style.left, top: a.style.top, tag: (a.querySelector('.hr-actor-tag') || {}).innerText || '', img: (function () { var im = a.querySelector('img'); return im ? { src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, ok: im.complete && im.naturalWidth > 0 } : null; })() }; }) } : null; })(),
      stageFile: STAGE_T1,
      rosterCounts: save ? rosterCounts(save) : null,
      snapshot: snap,""", 1, 'info-actors')

hrep("""    renderHud: renderHud, renderResidents: renderResidents, renderPartyBar: renderPartyBar, onPartyBarClick: onPartyBarClick,""",
     """    renderHud: renderHud, renderResidents: renderResidents, renderPartyBar: renderPartyBar, onPartyBarClick: onPartyBarClick,
    rosterOf: rosterOf, rosterCounts: rosterCounts, renderActors: renderActors, layoutActorLayer: layoutActorLayer, ACTOR_SLOTS: ACTOR_SLOTS,""", 1, 'export-actors')

io.open(H, 'w', encoding='utf-8').write(h)
print('HIDEOUT PATCH OK  %d -> %d bytes (+%d)' % (horig, len(h), len(h) - horig))
print('--- index.log ---')
for l, n in log:
    print('  %-26s x%d' % (l, n))
print('--- hideout.log ---')
for l, n in hlog:
    print('  %-26s x%d' % (l, n))
