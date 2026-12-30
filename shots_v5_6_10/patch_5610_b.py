#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.10 패치 PART B — UI (#5 #6 #7 #8(#icon) #3 #2·#4 대성당)
 B1. 미니 상태창 하단(도크 바로 위) 재배치 + 얇은 황금 EXP 바 (#5 #7)
 B2. 장비 휠 리니지W 밀집 비율 (슬롯 1.3× · 반지름 0.74×) (#6)
 B3. 초록 물약 아이콘 교체 (두루마리 → 초록 물약병) (#8)
 B4. 소환 결과 창 [10회 다시 소환] 원탭 버튼 (#3)
 B5. 10연차 대성당 리메이크 (접지·타원 그림자·평면 룬 최고등급 발광·직업별 히어로 스탠스) (#2 #4)
 B6. 잔여 맵 배선 (restoreLastPosition · planKey · hwMap)
"""
import io, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = io.open(P, encoding='utf-8').read()
n = 0


def rep(old, new, cnt=1):
    global s, n
    k = s.count(old)
    if k != cnt:
        raise SystemExit(f'REPLACE FAIL (count={k}, expected={cnt}): {old[:200]!r}')
    s = s.replace(old, new)
    n += 1


def cut(start, end, new):
    global s, n
    i = s.find(start)
    if i < 0: raise SystemExit('CUT start not found: ' + start[:100])
    j = s.find(end, i)
    if j < 0: raise SystemExit('CUT end not found: ' + end[:100])
    s = s[:i] + new + s[j:]
    n += 1


# ══════════════════ B1. 미니 상태창 — EXP 바 + 하단 재배치 ══════════════════
rep('''      <div class="ms-track mp"><i id="msMpF"></i><b class="ms-val" id="msMpN">0 / 0</b></div>
    </div>
    <div class="ms-buffs" id="msBuffs"></div>''',
    '''      <div class="ms-track mp"><i id="msMpF"></i><b class="ms-val" id="msMpN">0 / 0</b></div>
    </div>
    <div class="ms-bar exp">
      <div class="ms-track exp"><i id="msExpF"></i><b class="ms-val" id="msExpN">0%</b></div>
    </div>
    <div class="ms-buffs" id="msBuffs"></div>''')
rep('''      <div class="ms-track mp"><i id="mscMpF"></i><b class="ms-val" id="mscMpN">0 / 0</b></div>
    </div>
    <div class="ms-buffs" id="mscBuffs"></div>''',
    '''      <div class="ms-track mp"><i id="mscMpF"></i><b class="ms-val" id="mscMpN">0 / 0</b></div>
    </div>
    <div class="ms-bar exp">
      <div class="ms-track exp"><i id="mscExpF"></i><b class="ms-val" id="mscExpN">0%</b></div>
    </div>
    <div class="ms-buffs" id="mscBuffs"></div>''')
rep("    mpN: document.getElementById(pfx + 'MpN'), mpF: document.getElementById(pfx + 'MpF'),",
    "    mpN: document.getElementById(pfx + 'MpN'), mpF: document.getElementById(pfx + 'MpF'),\n    expN: document.getElementById(pfx + 'ExpN'), expF: document.getElementById(pfx + 'ExpF'),")
rep("  if (els.mpF._w !== mw) { els.mpF.style.width = mw; els.mpF._w = mw; }",
    """  if (els.mpF._w !== mw) { els.mpF.style.width = mw; els.mpF._w = mw; }
  /* v5.6.10 (#61580): HP/MP 바 아래 얇은 황금 EXP 진행 바 + % (리더·파티원 동일) */
  if (els.expF || els.expN) {
    const need = expNeed(c.lv);
    const expPct = c.lv >= MAX_LEVEL ? 100 : clamp((c.exp || 0) / Math.max(1, need) * 100, 0, 100);
    const ew = expPct.toFixed(1) + '%';
    if (els.expF && els.expF._w !== ew) { els.expF.style.width = ew; els.expF._w = ew; }
    const et = c.lv >= MAX_LEVEL ? 'MAX' : (expPct.toFixed(1) + '%');
    if (els.expN && els.expN._w !== et) { els.expN.textContent = et; els.expN._w = et; }
  }""")
# layoutMiniCards — 하단 1열 배치(리더=중앙 왼쪽 · 파티원=중앙 오른쪽)는 CSS 가 담당 → JS top/left 조작 중지
rep("""function layoutMiniCards() {
  if (!msEls.root || !mscEls.root || mscEls.root.hidden) return;
  try {""",
    """function layoutMiniCards() {
  if (!msEls.root || !mscEls.root || mscEls.root.hidden) return;
  if (mscEls.root._left != null) { mscEls.root.style.left = ''; mscEls.root._left = null; }
  if (mscEls.root._top != null) { mscEls.root.style.top = ''; mscEls.root._top = null; }
  return;   // v5.6.10: 미니 상태창 하단(도크 바로 위) 가로 1열 — 위치는 CSS(#miniStatus / #miniStatusComp)가 전담
  try {""")

# CSS 추가 (</style> 직전)
CSS_B = r'''
/* ═════════════ v5.6.10 — 미니 상태창 하단(도크 바로 위 · 중앙~좌측 가로 1열) 재배치 + 얇은 황금 EXP 바 (#5 #7 · 2559) ═════════════ */
.mini-status{left:auto;right:calc(50% + 6px);top:auto;bottom:calc(env(safe-area-inset-bottom,0px) + 76px)}
#miniStatusComp{left:calc(50% + 6px);right:auto;top:auto;bottom:calc(env(safe-area-inset-bottom,0px) + 76px)}
.mini-status .ms-bar.exp{margin-top:2px}
.mini-status .ms-track.exp{position:relative;height:7px;display:flex;align-items:center;border-radius:3px;border:1px solid rgba(0,0,0,.88);background:rgba(0,0,0,.72);overflow:hidden;margin-top:0}
.mini-status .ms-track.exp i{position:absolute;left:0;top:0;bottom:0;border-radius:2px;background:linear-gradient(180deg,#ffe9a0,#f2ce6e 55%,#b8892c);transition:width .18s linear;width:0}
.mini-status .ms-track.exp .ms-val{font-size:6.5px;line-height:1;letter-spacing:.01em;color:#1a1206;text-shadow:0 0 2px rgba(255,240,200,.55);font-weight:900}
.mini-status.folded .ms-bar.exp{display:none}
@media (max-height:480px){
  .mini-status{top:auto;left:auto;right:calc(50% + 4px);bottom:calc(env(safe-area-inset-bottom,0px) + 58px);width:min(184px,22vw);padding:3px 5px 3px}
  #miniStatusComp{left:calc(50% + 4px);right:auto;top:auto;bottom:calc(env(safe-area-inset-bottom,0px) + 58px)}
  .mini-status .ms-track.exp{height:6px}
  .mini-status .ms-track.exp .ms-val{font-size:6px}
}
/* ═════════════ v5.6.10 — 초록 물약병 아이콘 (두루마리 → 초록 물약 · 0 크레딧 hue-shift) ═════════════ */
.lol-ic[style*="--c:3;--r:0"]{background-image:url("assets/icons/potion_green.webp");background-size:100% 100%;background-position:0 0}
.jiu-lol.i-green{background-image:url("assets/icons/potion_green.webp");background-size:100% 100%;background-position:0 0}
/* ═════════════ v5.6.10 — 소환 결과 [10회 다시 소환] 원탭 버튼 (#3 · #61444) ═════════════ */
.summon-again10{display:flex;justify-content:center;margin:10px 0 4px}
.summon-again10 .btn{padding:9px 26px;font-size:15px;letter-spacing:.02em}
@media (max-height:480px){.summon-again10{margin:6px 0 2px}.summon-again10 .btn{padding:6px 18px;font-size:12px;min-height:34px}}
'''
rep('\n</style>\n', CSS_B + '\n</style>\n')

# ══════════════════ B2. 장비 휠 — 리니지W 밀집 비율 (#6 · 2549) ══════════════════
rep("#gearWheel .gw-slot{position:absolute;left:50%;top:50%;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;pointer-events:auto;cursor:pointer;",
    "#gearWheel .gw-slot{position:absolute;left:50%;top:50%;width:83px;height:83px;margin:-41.5px 0 0 -41.5px;border-radius:50%;pointer-events:auto;cursor:pointer;")
rep("  if (ring) {\n    const R = 42;", "  if (ring) {\n    const R = 31.2;   // v5.6.10 (#61593): 리니지W 밀집 링 비율 — 슬롯 1.3× (64→83px) + 반지름 0.74× (42→31.2%)")

# ══════════════════ B3. 초록 물약 아이콘 (미니 상태창 i-clear → i-green 3곳) ══════════════════
rep('<i class="jiu-lol i-clear"></i><span class="ms-cd">', '<i class="jiu-lol i-green"></i><span class="ms-cd">', 1)
rep('<i class="jiu-lol i-clear"></i></span>', '<i class="jiu-lol i-green"></i></span>', 1)
rep("""300초"><i class="jiu-lol i-clear"></i><b class="ms-cnt">' + (pots.green || 0) + '</b></span>');""",
    """300초"><i class="jiu-lol i-green"></i><b class="ms-cnt">' + (pots.green || 0) + '</b></span>');""")

# ══════════════════ B4. [10회 다시 소환] 버튼 (#3) ══════════════════
rep("""        if (glowRecent && !glowDone && c.grade === lf.grade) { card = card.replace('class="card pc"', 'class="card pc fx-glow"'); glowDone = true; }
        return card;
      }).join('') + '</div>';
    } else {""",
    """        if (glowRecent && !glowDone && c.grade === lf.grade) { card = card.replace('class="card pc"', 'class="card pc fx-glow"'); glowDone = true; }
        return card;
      }).join('') + '</div>';
      /* v5.6.10 (#61444): 결과 창을 닫지 않고 연속 10연차 — [10회 다시 소환] 원탭 버튼 */
      if (res.length >= 10) {
        const have10 = ticketCount(tier) >= 10;
        html += '<div class="summon-again10"><button class="btn primary" id="btnSummonAgain10" type="button" aria-label="10회 다시 소환 — 소환권 10장"' +
          (have10 ? '' : ' aria-disabled="true" style="opacity:.45"') + '>10회 다시 소환 <b>10장</b></button></div>';
      }
    } else {""")
rep("""sheetBody.addEventListener('click', e => {
  const p1 = e.target.closest('#btnPull1');
  if (p1) { doSummon(1, state.summonTier); return; }
  const p10 = e.target.closest('#btnPull10');
  if (p10) { doSummon(10, state.summonTier); return; }""",
    """sheetBody.addEventListener('click', e => {
  const p1 = e.target.closest('#btnPull1');
  if (p1) { doSummon(1, state.summonTier); return; }
  const p10 = e.target.closest('#btnPull10');
  if (p10) { doSummon(10, state.summonTier); return; }
  const p10again = e.target.closest('#btnSummonAgain10');   // v5.6.10 (#61444): 결과 창 유지 · 연속 10연차
  if (p10again) { doSummon(10, state.summonTier); try { sheetBody.scrollTop = 0; } catch (err) {} return; }""")

# ══════════════════ B5. 10연차 대성당 리메이크 (#2 #4) ══════════════════
rep("const summonCine = { active: false, phase: 'idle', t: 0, best: null, out: null, grade: 'common', rank: 0, color: '#cfd6e2', scene: null, cam: null, group: null, rune: null, rune2: null, pillar: null, aura: null, actor: null, actorKey: null, stageDur: 6.0, endedAt: 0, phaseT: null, rings: [], actors: [], bg: null, bgZ: -7.0, bw: 0, bh: 0, bw0: 0, bh0: 0 };",
    "const summonCine = { active: false, phase: 'idle', t: 0, best: null, out: null, grade: 'common', rank: 0, color: '#cfd6e2', scene: null, cam: null, group: null, rune: null, rune2: null, pillar: null, aura: null, actor: null, actorKey: null, stageDur: 6.0, endedAt: 0, phaseT: null, rings: [], actors: [], bg: null, bgZ: -7.0, bw: 0, bh: 0, bw0: 0, bh0: 0, floorRune: null, floorGrade: null, runeMaskTex: null, actorMeta: {} };   // v5.6.10: 대성당 리메이크(바닥 룬·히어로 스탠스·접지 그림자)")
rep("""  /* 룬 마법진(알파) — 대성당 제단 원형 단상(uv 0.514 · 0.775 · 가로 ≈ 0.50)에 정확히 얹는다 */
  const runeTex = new THREE.TextureLoader().load('assets/summon_rune_circle_alpha.webp');""",
    """  /* v5.6.10: 대성당 바닥 룬용 화이트 마스크 (최고 등급 컬러 발광 — cathedral_reveal_v5610) */
  const runeMaskTex = new THREE.TextureLoader().load('assets/summon_rune_circle_mask_white.webp');
  try { runeMaskTex.colorSpace = THREE.SRGBColorSpace; } catch (e) {}
  runeMaskTex.anisotropy = 4;
  /* 룬 마법진(알파) — 대성당 제단 원형 단상(uv 0.514 · 0.775 · 가로 ≈ 0.50)에 정확히 얹는다 */
  const runeTex = new THREE.TextureLoader().load('assets/summon_rune_circle_alpha.webp');""")
rep("  Object.assign(summonCine, { scene, cam, rune, rune2, pillar, glowDisc, group, rings: [], bg, bgZ, bw0: bgW0, bh0: bgH0, bw: bgW0, bh: bgH0, actors: [] });",
    "  Object.assign(summonCine, { scene, cam, rune, rune2, pillar, glowDisc, group, rings: [], bg, bgZ, bw0: bgW0, bh0: bgH0, bw: bgW0, bh: bgH0, actors: [], runeMaskTex, floorRune: null });")
rep("  root.position.set(slot[0], -2.6, slot[1]);\n  summonCine.group.add(root);\n  return { root, inner, rig, base: visScale, key, slot, delay: slot[3], aura, comp };",
    "  const s0 = slot || [0, 0, -0.3, 0];\n  root.position.set(s0[0], -2.6, s0[1]);\n  summonCine.group.add(root);\n  return { root, inner, rig, base: visScale, key, slot: s0, delay: s0[3], aura, comp };")
rep("""    try { summonCine.group.remove(a.root); } catch (e) {}
    try { if (a.rig && a.rig.cloned) (a.rig.mats || []).forEach(m => m && m.dispose()); } catch (e) {}""",
    """    try { summonCine.group.remove(a.root); } catch (e) {}
    try { if (a.shadow) { a.shadow.geometry.dispose(); a.shadow.material.dispose(); } } catch (e) {}   // v5.6.10: 접지 그림자 메쉬 정리
    try { if (a.rig && a.rig.cloned) (a.rig.mats || []).forEach(m => m && m.dispose()); } catch (e) {}""")

cut("function buildSummonActors(list, colorHex) {", "function buildSummonActor(comp, colorHex)", """function buildSummonActors(list, colorHex) {
  disposeSummonActors();
  const out = [];
  /* v5.6.10 — 10연차 대성당 리메이크 (cathedral_reveal_v5610): 슬롯별 접지 좌표·원근 스케일·yaw · 직업별 히어로 스탠스 · 타원 접지 그림자 */
  const SPC = (typeof window !== 'undefined' && window.CATHEDRAL_REVEAL_SPEC) ? window.CATHEDRAL_REVEAL_SPEC : null;
  const CD = (typeof window !== 'undefined' && window.CATHEDRAL_REVEAL_V5610) ? window.CATHEDRAL_REVEAL_V5610 : null;
  const aspect = innerWidth / Math.max(1, innerHeight);
  const highest = CD ? CD.highestGrade((list || []).filter(Boolean).map(c => c.grade)) : null;
  summonCine.actorMeta = {};
  for (let i = 0; i < Math.min(10, (list || []).length); i++) {
    const comp = list[i]; if (!comp || !MODELS[comp.key]) continue;
    const a = makeSummonActorVisual(comp, colorHex, null);
    if (!a) continue;
    a.slotIdx = i;
    if (SPC && CD) {
      try {
        const ctx = { aspect: aspect, modelBase: MODELS[comp.key].base, unitVisScale: UNIT_VIS_SCALE };
        const mr = SPC.mountReveal(a, i, highest, ctx);
        const sl = SPC.slotAt(i, aspect);
        a.cathedral = true; a.slotY = sl ? sl.y : -0.3; a.yaw = sl ? sl.yaw : 0; a.delay = sl ? (sl.delay || 0) : 0;
        if (mr && mr.transform && mr.transform.visScale) a.base = mr.transform.visScale;
        a.root.position.y = a.slotY - 2.6;
        summonCine.actorMeta[i] = { preset: mr && mr.pose ? mr.pose.preset : null, onDais: sl ? sl.onDais : false, shadow: !!a.shadow };
        delete a.shadow.userData;   // no-op (유지)
      } catch (e) { try { window.__errors.push('cathedralMount:' + (e && e.message)); } catch (e2) {} }
    } else {
      const s0 = SUMMON_STAGE_SLOTS[i] || [0, 0, -0.3, 0];
      a.slotY = s0[2]; a.delay = s0[3];
    }
    out.push(a);
  }
  summonCine.actors = out;
  summonCine.actor = out[0] || null;
  summonCine.aura = out[0] ? out[0].aura : null;
  summonCine.actorKey = out[0] ? out[0].key : null;
  summonCine.highestGrade = highest;
  return summonCine.actors;
}
""")

# startSummonStage — 바닥 룬 생성 + runeOpacity 0
rep("""    const best = summonCine.best;
    const list = [best].concat((summonCine.out || []).filter(c => c && c !== best)).slice(0, 10);
    const readyList = list.map(c => (c && state.loaded[c.key]) ? c : null);""",
    """    const best = summonCine.best;
    const list = [best].concat((summonCine.out || []).filter(c => c && c !== best)).slice(0, 10);
    /* v5.6.10: 대성당 바닥 룬 — 평면 고정(회전 0) · 최고 등급 컬러 은은한 발광 · 빛가루 (cathedral_reveal_v5610) */
    try {
      const SPC0 = window.CATHEDRAL_REVEAL_SPEC, CD0 = window.CATHEDRAL_REVEAL_V5610;
      if (summonCine.floorRune) { try { summonCine.scene.remove(summonCine.floorRune.group); summonCine.floorRune.dispose(); } catch (e0) {} summonCine.floorRune = null; }
      if (SPC0 && CD0) {
        const highest0 = CD0.highestGrade((list || []).filter(Boolean).map(c => c.grade));
        const fr = SPC0.createFloorRune({ texture: summonCine.runeMaskTex || null, grade: highest0, aspect: innerWidth / Math.max(1, innerHeight), motes: true });
        if (fr) { summonCine.scene.add(fr.group); summonCine.floorRune = fr; summonCine.floorGrade = highest0; }
      }
    } catch (e0) { v56Err('cathedralRune', e0); }
    const readyList = list.map(c => (c && state.loaded[c.key]) ? c : null);""")

cut("function updateSummonStage(rawDt, t) {", "\nfunction endSummonCine() {", """function updateSummonStage(rawDt, t) {
  summonCine.t += rawDt;
  const st = summonCine.t, g = summonCine.grade, G = GRADES[g] || GRADES.common;
  const rank = Math.max(1, G.rank || 1);
  const runeOp = Math.min(1, st / 0.55);
  const down = st > summonCine.stageDur - 1.1 ? Math.max(0, (summonCine.stageDur - st) / 1.1) : 1;
  const SPC = (typeof window !== 'undefined' && window.CATHEDRAL_REVEAL_SPEC) ? window.CATHEDRAL_REVEAL_SPEC : null;
  const fr = summonCine.floorRune;
  if (fr && SPC) {
    /* v5.6.10 — 바닥 룬 평면 고정(rotation.x=-π/2 · 회전 0 · 위치 고정) + 최고 등급 컬러 밝기 호흡 (2553) */
    try { SPC.updateFloorRune(fr, st); } catch (e) {}
    if (fr.halo) fr.halo.material.opacity *= down;
    if (fr.rune) fr.rune.material.opacity *= down;
    if (fr.bloom) fr.bloom.material.opacity *= down;
    if (fr.motes) fr.motes.material.opacity *= down;
    if (summonCine.rune) summonCine.rune.material.opacity = 0;
    if (summonCine.rune2) summonCine.rune2.material.opacity = 0;
  } else {
    if (summonCine.rune) {
      summonCine.rune.material.opacity = runeOp * 0.95 * down;
      summonCine.rune.rotation.z = t * 0.22;
      const rs = 0.94 + 0.06 * Math.min(1, st / 0.9) + 0.015 * Math.sin(t * 3.1);
      summonCine.rune.scale.set(rs, rs, 1);
    }
    if (summonCine.rune2) { summonCine.rune2.material.opacity = 0; }
  }
  if (summonCine.pillar) {
    const up = Math.min(1, st / 0.9);
    summonCine.pillar.material.opacity = (0.085 + 0.022 * rank) * up * down * (0.82 + 0.18 * Math.sin(t * 6.2));
    summonCine.pillar.scale.set(0.9 + 0.08 * rank + 0.04 * Math.sin(t * 4.1), 1, 0.9 + 0.08 * rank + 0.04 * Math.cos(t * 3.7));
    if (summonCine.glowDisc) summonCine.glowDisc.material.opacity = (0.20 + 0.05 * rank) * up * down;
  }
  for (const r of (summonCine.rings || [])) {
    r.t += rawDt;
    if (r.t < 0) { r.mesh.material.opacity = 0; continue; }
    const p = (r.t % 1.6) / 1.6;
    const sc = 0.55 + p * 0.95;
    r.mesh.scale.set(r.baseX * sc, r.baseY * sc, 1);
    r.mesh.material.opacity = (1 - p) * 0.5 * runeOp * down;
  }
  for (const a of (summonCine.actors || [])) {
    const rt = st - (a.delay || 0);
    const rise = smooth01(Math.min(1, Math.max(0, rt / 1.0)));
    const sY = (a.slotY != null ? a.slotY : -0.3);
    a.root.position.y = lerp(sY - 2.6, sY, rise);
    const pp = 1 - Math.pow(1 - Math.min(1, Math.max(0, rt / 1.1)), 3);
    a.inner.scale.setScalar(a.base * (0.86 + 0.14 * Math.max(0, pp)));
    if (a.cathedral) {
      /* v5.6.10 — 직업·슬롯별 히어로 스탠스 고정 (매 프레임 idle poseKarina 덮어쓰기 0) · yaw = 슬롯 실측값 · 발바닥 접지(y=slot.y) */
      a.root.rotation.y = a.yaw || 0;
    } else {
      a.root.rotation.y = Math.sin(t * 0.7 + (a.slot[0] || 0)) * 0.16;
      if (a.rig && a.rig.info) { try { v565NatIdle = true; poseKarina(a.rig.info, t, false, 0, 0, 0, 0, motionClassOf(a.key), 1, 0, 0, 0); } catch (e) {} finally { v565NatIdle = false; } }
      if (a.aura) { try { updateGradeAura(a.aura, t, 0, 0); a.aura.scale.setScalar(a.base * 1.25); } catch (e) {} }
    }
  }
  if (st >= summonCine.stageDur) endSummonCine();
}
""")
rep("""  try { if (summonCine.rune) summonCine.rune.material.opacity = 0; } catch (e) {}
  try { if (summonCine.rune2) summonCine.rune2.material.opacity = 0; } catch (e) {}
  try { if (summonCine.pillar) summonCine.pillar.material.opacity = 0; } catch (e) {}""",
    """  try { if (summonCine.rune) summonCine.rune.material.opacity = 0; } catch (e) {}
  try { if (summonCine.rune2) summonCine.rune2.material.opacity = 0; } catch (e) {}
  try { if (summonCine.pillar) summonCine.pillar.material.opacity = 0; } catch (e) {}
  try { if (summonCine.floorRune) { if (summonCine.scene) summonCine.scene.remove(summonCine.floorRune.group); summonCine.floorRune.dispose(); } } catch (e) {}
  summonCine.floorRune = null;""")
rep("  try { if (summonCine.glowDisc) summonCine.glowDisc.material.opacity = 0; } catch (e) {}   // (placeholder)" if False else "  try { if (summonCine.glowDisc) summonCine.glowDisc.material.opacity = 0; } catch (e) {}",
    "  try { if (summonCine.glowDisc) summonCine.glowDisc.material.opacity = 0; } catch (e) {}", 1)

# ══════════════════ B6. 잔여 맵 배선 ══════════════════
rep("  if (lm === 'catacomb' || lm === 'highway' || lm === 'boss_island' || lm === 'boss_catacomb') {",
    "  if (lm === 'catacomb' || lm === 'highway' || lm === 'silver_citadel' || lm === 'boss_island' || lm === 'boss_catacomb') {")
rep("  const planKey = state.map === 'highway' ? 'highway_all' : zone.id;   // v5.6.9: 관문길은 5구역 전역 플랜 유지(구역 경계마다 리셋 0)",
    "  const planKey = state.map === 'highway' ? 'highway_all' : (state.map === 'silver_citadel' ? 'citadel_all' : zone.id);   // v5.6.9: 관문길은 5구역 전역 플랜 유지(구역 경계마다 리셋 0) · v5.6.10: ③ 백은의 성채도 전역 플랜")
rep("  const hwMap = state.map === 'highway';\n  const rrMin = hwMap ? SPAWN_RULES_HW.normalMin : SPAWN_RULES.normalMin, rrMax = hwMap ? SPAWN_RULES_HW.normalMax : SPAWN_RULES.normalMax;",
    "  const hwMap = state.map === 'highway' || state.map === 'silver_citadel';\n  const rrMin = hwMap ? SPAWN_RULES_HW.normalMin : SPAWN_RULES.normalMin, rrMax = hwMap ? SPAWN_RULES_HW.normalMax : SPAWN_RULES.normalMax;")

# ══════════════════ B7. animateFrame 훅 (NPC · 자동 귀환) — PART C 함수 호출(없으면 무시) ══════════════════
rep("  try { updateIslandAlive(t, rawDt); } catch (e) { v56Err('alive', e); }   // v5.6.4: ① 태초의 섬 살아있는 바람/물 라이브 셰이더\n  syncZoneState();",
    "  try { updateIslandAlive(t, rawDt); } catch (e) { v56Err('alive', e); }   // v5.6.4: ① 태초의 섬 살아있는 바람/물 라이브 셰이더\n  syncZoneState();\n  try { if (typeof townNpcTick === 'function') townNpcTick(t, rawDt); } catch (e) { v56Err('npc', e); }   // v5.6.10: 마을 NPC 3종 + 무기 상점\n  try { if (typeof autoReturnTick === 'function') autoReturnTick(rawDt); } catch (e) { v56Err('autoReturn', e); }   // v5.6.10: 자동 귀환 → 물약 보충 → 복귀 루프\n  try { if (typeof autoTravelTick === 'function') autoTravelTick(rawDt); } catch (e) { v56Err('autoTravel', e); }   // v5.6.10: 자동 이동 경로 주행")

io.open(P, 'w', encoding='utf-8').write(s)
print(f'PART B OK — {n} edits')
