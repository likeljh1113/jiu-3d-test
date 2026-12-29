#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4 steering 긴급 버그 수정: ① 미니 상태창 HP/MP 숫자 겹침·잘림 ② 보스룸 입장 토스트 2.5초 자동 페이드아웃
   ③ 카르툰 kitbash 제거 + 65본 오크 본체 + 대검(RightHand) ④ 보스룸 전몰/비출격 동료 메쉬·링·이름표 완전 격리"""
P = 'index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    assert old in s, ('MISSING: ' + old[:100])
    s = s.replace(old, new, cnt)

# ════════ ① 미니 상태창 HP/MP 숫자 줄 — 트랙 높이·글자·간격 3~4px 확보 ════════
rep(""".mini-status .ms-bar.hp .ms-track{height:6px;border-radius:3px}
.mini-status .ms-bar.mp .ms-track{height:5px;border-radius:2px}
.mini-status .ms-val{font-size:6.5px}
.mini-status .ms-bar.mp .ms-val{font-size:5.5px}
.mini-status .ms-buffs{flex:0 1 auto;min-height:17px;margin-top:1px;gap:2px;overflow:visible;flex-wrap:nowrap}""",
""".mini-status .ms-bar.hp .ms-track{height:11px;border-radius:3px}
.mini-status .ms-bar.mp .ms-track{height:9px;border-radius:2px}
.mini-status .ms-val{font-size:8px;line-height:1.05;padding:0 3px}
.mini-status .ms-bar.mp .ms-val{font-size:7px}
.mini-status .ms-buffs{flex:0 1 auto;min-height:19px;margin-top:4px;gap:2px;overflow:visible;flex-wrap:nowrap}""")
rep("""  .mini-status .ms-bar{margin-top:1px}
  .mini-status .ms-bar.hp .ms-track{height:6px}
  .mini-status .ms-bar.mp .ms-track{height:4px}
  .mini-status .ms-val{font-size:6px}
  .mini-status .ms-bar.mp .ms-val{font-size:5px}
  .mini-status .ms-buffs{min-height:15px;margin-top:2px}""",
"""  .mini-status .ms-bar{margin-top:2px}
  .mini-status .ms-bar.hp .ms-track{height:10px}
  .mini-status .ms-bar.mp .ms-track{height:8px}
  .mini-status .ms-val{font-size:7.5px;line-height:1.05}
  .mini-status .ms-bar.mp .ms-val{font-size:6.5px}
  .mini-status .ms-buffs{min-height:17px;margin-top:3px}""")
# base rules (v5.4) — .ms-val has width:100% text-align:center; ensure vertical clip 없음
rep(""".mini-status .ms-bar.hp .ms-track{height:12px;position:relative;display:flex;align-items:center;border-radius:4px;border:1px solid rgba(0,0,0,.88);""",
""".mini-status .ms-bar.hp .ms-track{height:13px;position:relative;display:flex;align-items:center;border-radius:4px;border:1px solid rgba(0,0,0,.88);""")
rep(""".mini-status .ms-bar.mp .ms-track{height:8px;position:relative;display:flex;align-items:center;border-radius:3px;border:1px solid rgba(0,0,0,.88);""",
""".mini-status .ms-bar.mp .ms-track{height:10px;position:relative;display:flex;align-items:center;border-radius:3px;border:1px solid rgba(0,0,0,.88);""")
rep(""".mini-status .ms-bar.mp .ms-val{font-size:7px}
/* v5.5.1: 버프/패시브 줄 — 앞쪽 ◇ 패시브 · 뒤쪽 ▢ 지속 버프(남은 시간 숫자만) */
.mini-status .ms-buffs{display:flex;align-items:center;gap:3px;margin-top:5px;min-height:21px;flex-wrap:nowrap;overflow:hidden}""",
""".mini-status .ms-bar.mp .ms-val{font-size:8px}
/* v5.5.1: 버프/패시브 줄 — 앞쪽 ◇ 패시브 · 뒤쪽 ▢ 지속 버프(남은 시간 숫자만) · v5.6.4: HP/MP 숫자 줄과 3~4px 간격 확보 */
.mini-status .ms-buffs{display:flex;align-items:center;gap:3px;margin-top:7px;min-height:21px;flex-wrap:nowrap;overflow:hidden}""")

# ════════ ② 보스룸 입장 토스트 — toastNow (2.5초 정확히 표시 후 자동 페이드아웃 · 대기열 비움) ════════
old = "/* ───────────── 19. 유닛 생성 (아군 · 적군 · 갤러리) ───────────── */"
assert old in s
new = """/* v5.6.4: «지금» 2.5초만 표시하고 자동 페이드아웃하는 단발 토스트 — 대기열을 비우고 즉시 교체 (보스룸 입장·보스 안내 전용) */
function toastNow(msg, tone, ms) {
  try { clearTimeout(_bannerTimer); } catch (e) {}
  state.bannerQ.length = 0;
  _bannerTimer = 0;
  try {
    if (window.JIUEmblem) { bannerEl.innerHTML = ''; bannerEl.appendChild(document.createTextNode(msg)); window.JIUEmblem.cleanText(bannerEl); }
    else bannerEl.textContent = msg;
  } catch (e) { bannerEl.textContent = msg; }
  bannerEl.className = 'show ' + (tone || '');
  _bannerTimer = setTimeout(() => {
    bannerEl.classList.remove('show');
    _bannerTimer = setTimeout(() => { _bannerTimer = 0; showNextBanner(); }, 240);
  }, ms || 2500);
}

/* ───────────── 19. 유닛 생성 (아군 · 적군 · 갤러리) ───────────── */"""
rep(old, new, 1)
rep("    else if (changed && key === 'boss_island') toast('①-보스룸 · ' + BOSS_ROOM.name + ' — 카르툰이 기다린다', 'gold');\n    else if (changed && key === 'boss_catacomb') toast('👑 ②-보스룸 · ' + BOSS_ROOM_CATACOMB.name + ' — 해골 군주 모르가스가 기다린다', 'gold');",
    "    else if (changed && key === 'boss_island') toastNow('①-보스룸 · ' + BOSS_ROOM.name + ' — 카르툰이 기다린다', 'gold', 2500);   // v5.6.4: 입장 2.5초 뒤 자동 페이드아웃 (전투 중 잔존 0)\n    else if (changed && key === 'boss_catacomb') toastNow('👑 ②-보스룸 · ' + BOSS_ROOM_CATACOMB.name + ' — 해골 군주 모르가스가 기다린다', 'gold', 2500);")

# ════════ ③ 카르툰 — kitbashKey 제거 + 65본 리깅 오크 본체 + 대검(RightHand) ════════
rep("kitbashKey: 'kartoon', bossHalo: false, drops: MONSTER_DROPS.kartoon },", "bossHalo: false, drops: MONSTER_DROPS.kartoon },   /* v5.6.4: kitbashKey 'kartoon'(분홍 망토·거대 방패/도끼·투구 조립품) 철거 — 65본 리깅 오크 본체 + RightHand 대검 1개 */")
rep("  /* v5.6.4: 신규 창병 3종 = 장창(RightHand) · 쌍단검 3종 = 쌍단검(RightHand/LeftHand) */",
    "  /* v5.6.4: 카르툰 — 65본 리깅 오크 본체 우측 손(RightHand)에 오크 투사 대검 1개 (kitbash 조립품 제거 · 스케일 1.56× · 붉은 보스 림/오라는 ENEMY_DEFS) */\n  kartoon: 'sword',\n  /* v5.6.4: 신규 창병 3종 = 장창(RightHand) · 쌍단검 3종 = 쌍단검(RightHand/LeftHand) */")

# ════════ ④ 보스룸 전몰/비출격 동료 3D 메쉬·링·plateEl 완전 격리 ════════
old = "function exitBossRoom() {"
assert old in s
iso = """/* ═════════════ v5.6.4 «보스룸 로스터 격리» — activeRoster(리더 + 파티원 1 = 최대 2명) + 활성 clone(카리나 소환수·세이렌 그림자 분신) 외
   전몰/비출격 동료의 3D 메쉬 · 발바닥 링(aura) · plateEl 이름표를 보스룸(boss_island · boss_catacomb)에서 완전 비가시화 ═════════════ */
function bossRoomActiveUnitSet() {
  const allow = new Set();
  if (karinaUnit) allow.add(karinaUnit);
  const ids = mainPartyIds();   // 원정 중·부상 24h·전몰 유예·휴식 멤버 제외
  for (let i = 1; i < partyUnits.length; i++) {
    const u = partyUnits[i];
    if (!u || !u.comp) continue;
    if (i <= PARTY_MAX && ids.indexOf(u.comp.id) >= 0 && u.alive !== false) allow.add(u);
  }
  try { if (typeof karinaPassiveActive === 'function' && karinaPassiveActive()) for (const su of (state.summonUnits || [])) if (su && su.alive) allow.add(su); } catch (e) {}
  try { if (typeof shadowState !== 'undefined' && shadowState) { if (shadowState.perm && shadowState.perm.alive) allow.add(shadowState.perm); for (const sh of (shadowState.temp || [])) if (sh && sh.alive) allow.add(sh); } } catch (e) {}
  return allow;
}
function enforceBossRoomRosterIsolation() {
  const inBoss = (state.map === 'boss_island' || state.map === 'boss_catacomb');
  const allow = inBoss ? bossRoomActiveUnitSet() : null;
  let hidden = 0;
  const apply = (u) => {
    if (!u) return;
    const hide = inBoss && !allow.has(u);
    if (u._rosterHidden === hide) { if (hide && u.plateEl && u.plateEl.style.display !== 'none') u.plateEl.style.display = 'none'; return; }
    u._rosterHidden = hide;
    try {
      if (hide) {
        if (u.root && u.root.visible) u.root.visible = false;
        if (u.aura) { u.aura.visible = false; if (u.aura.parent) u.aura.parent.visible = u.aura.parent.visible; }
        if (u.aura2) u.aura2.visible = false;
        if (u.bossHalo) u.bossHalo.visible = false;
        if (u.plateEl) u.plateEl.style.display = 'none';
        hidden++;
      } else {
        if (u.plateEl) u.plateEl.style.display = '';
      }
    } catch (e) {}
  };
  for (let i = 1; i < partyUnits.length; i++) apply(partyUnits[i]);
  for (const su of (state.summonUnits || [])) apply(su);
  try { if (typeof shadowState !== 'undefined' && shadowState) { if (shadowState.perm) apply(shadowState.perm); for (const sh of (shadowState.temp || [])) apply(sh); } } catch (e) {}
  state.bossIsoHidden = hidden;
  return hidden;
}

function exitBossRoom() {"""
rep(old, iso, 1)

# applyMap: call after recallSummons()
rep("  recallSummons();\n  updatePortalPos();\n  state.zoneDef = (key === 'island' || key === 'catacomb') ? currentZoneDef() : null;",
    "  recallSummons();\n  try { enforceBossRoomRosterIsolation(); } catch (e) { v56Err('bossIso', e); }   // v5.6.4: 보스룸 전몰/비출격 동료 메쉬·링·이름표 즉시 격리\n  updatePortalPos();\n  state.zoneDef = (key === 'island' || key === 'catacomb') ? currentZoneDef() : null;")

# animateFrame: after visibility loop
old = "  for (const u of all) {\n    if (!u) continue;\n    const vis = visSet.has(u);\n    if (u.root.visible !== vis) u.root.visible = vis;\n  }\n"
assert old in s
new = old + "  /* v5.6.4: 보스룸에서는 activeRoster(리더+파티원 1) + 활성 clone 외 어떤 동료 메쉬·발바닥 링·이름표도 보이지 않게 매 프레임 격리 */\n  try { if (state.map === 'boss_island' || state.map === 'boss_catacomb') { enforceBossRoomRosterIsolation(); for (const u of all) { if (u && u._rosterHidden) { if (u.root.visible) u.root.visible = false; if (u.aura) u.aura.visible = false; } } } else { const au = all; } } catch (e) { v56Err('bossIsoF', e); }\n"
s = s.replace(old, new, 1)

# updatePlates: hide plates of roster-hidden units
rep("    if (!showBattle || !u.alive) { hide(u.plateEl); continue; }   // v5.6.2: 비출격·전몰 유닛 이름표 즉시 숨김",
    "    if (!showBattle || !u.alive || u._rosterHidden) { hide(u.plateEl); continue; }   // v5.6.2: 비출격·전몰 유닛 이름표 즉시 숨김 · v5.6.4: 보스룸 로스터 격리")

# debug API for verification
old = "  A.aliveProbe = (uvs, tSec) => aliveProbe(uvs, tSec);\n"
assert old in s
new = old + '''  /* v5.6.4 — 스티어링 버그픽스 검증 API (미니 상태창 · 보스룸 토스트 · 카르툰 · 보스룸 로스터 격리) */
  A.bossIsoInfo = () => ({ map: state.map, hidden: state.bossIsoHidden || 0, partyMax: PARTY_MAX,
    units: partyUnits.map((u, i) => ({ i, name: u.comp ? u.comp.name : (u.isSummon ? 'summon' : u.kind), kind: u.kind, alive: u.alive, rootVisible: !!(u.root && u.root.visible), rosterHidden: !!u._rosterHidden, hasAura: !!u.aura, auraVisible: u.aura ? !!u.aura.visible : null, plateDisplay: u.plateEl ? (u.plateEl.style.display || '') : null, plateOpacity: u.plateEl ? (u.plateEl.style.opacity || '') : null })),
    summons: (state.summonUnits || []).map(u => ({ kind: u.kind, alive: u.alive, rootVisible: !!(u.root && u.root.visible), rosterHidden: !!u._rosterHidden })),
    shadow: (() => { try { return { perm: shadowState.perm ? { alive: !!shadowState.perm.alive, rootVisible: !!shadowState.perm.root.visible, rosterHidden: !!shadowState.perm._rosterHidden } : null, temp: (shadowState.temp || []).length }; } catch (e) { return null; } })(),
    enemies: enemies.filter(e => !e.dying).map(e => ({ kind: e.variant || e.kind, rootVisible: !!(e.root && e.root.visible) })) });
  A.kartoonInfo = () => { const E = ENEMY_DEFS.kartoon; const e = enemies.find(x => x && (x.variant === 'kartoon' || x.defKey === 'kartoon'));
    const jw = e && e.rig ? (e.rig.weapons || e.rig.root.userData._jobWeapons || []) : [];
    return { def: { model: E.model, scale: E.scale, kitbashKey: E.kitbashKey || null, boss: !!E.boss, aura: E.aura, aura2: E.aura2, rim: E.rim ? E.rim.top : null, jobWeapon: JOB_WEAPON.kartoon || null },
      spawned: !!e, hasKitbash: !!(e && e.kitbash), kind: e ? e.kind : null, variant: e ? e.variant : null, base: e ? +e.base.toFixed(3) : null,
      rigJoints: e && e.rig && e.rig.info && e.rig.info.bones ? Object.keys(e.rig.info.bones).length : (RIG_TEMPLATES.orc ? Object.keys(RIG_TEMPLATES.orc.info.bones).length : 0),
      weapons: jw.map(w => ({ kind: w.kind, label: w.label, bone: w.bone, hasSocket: !!w.socket, meshChildren: w.mesh && w.mesh.children ? w.mesh.children.length : 0 })),
      aura: e && e.aura ? { visible: !!e.aura.visible } : null, halo: e ? !!e.bossHalo : null, x: e ? +e.x.toFixed(2) : null, z: e ? +e.z.toFixed(2) : null }; };
  A.miniStatusMetrics = () => { const out = {}; for (const pfx of ['ms', 'msc']) { const root = document.getElementById(pfx === 'ms' ? 'miniStatus' : 'miniStatusComp'); if (!root || root.hidden) { out[pfx] = null; continue; }
    const q = (id) => document.getElementById(id);
    const r = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return { top: +b.top.toFixed(1), bottom: +b.bottom.toFixed(1), h: +b.height.toFixed(1), fs: parseFloat(getComputedStyle(el).fontSize), lh: getComputedStyle(el).lineHeight, overflow: getComputedStyle(el).overflow }; };
    const hpN = q(pfx + 'HpN'), mpN = q(pfx + 'MpN'), hpT = hpN ? hpN.parentElement : null, mpT = mpN ? mpN.parentElement : null, bf = q(pfx + 'Buffs'), sk = q(pfx + 'Skills'), tr = q(pfx + 'Trait');
    const o = { root: r(root), hpTrack: r(hpT), hpVal: r(hpN), mpTrack: r(mpT), mpVal: r(mpN), buffs: r(bf), skills: r(sk), trait: r(tr), hpText: hpN ? hpN.textContent : '', mpText: mpN ? mpN.textContent : '' };
    o.hpClip = hpT && hpN ? +(hpN.scrollHeight - hpT.clientHeight).toFixed(1) : null;
    o.mpClip = mpT && mpN ? +(mpN.scrollHeight - mpT.clientHeight).toFixed(1) : null;
    o.overlaps = { hp_buffs: !!(r(hpT) && r(bf) && r(hpT).bottom > r(bf).top + 0.5), mp_buffs: !!(r(mpT) && r(bf) && r(mpT).bottom > r(bf).top + 0.5), hp_skills: !!(r(hpT) && r(sk) && r(hpT).bottom > r(sk).top + 0.5), buffs_skills_x: !!(r(bf) && r(sk) && r(bf).right > r(sk).left + 0.5 && r(bf).bottom > r(sk).top + 0.5 && r(bf).top < r(sk).bottom) };
    out[pfx] = o; } return out; };
'''
rep(old, new, 1)

open(P, 'w', encoding='utf-8').write(s)
print('bugfix patch ok')
