#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 패치 D — 검증 API v541 + 강제 훅(분신 공격·콤보 단계)."""
import io

IDX = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(IDX, encoding='utf-8').read()

old = """  A.shadowRush = () => { const e = enemies.find(x => !x.dying && !x.enemyDef.boss); return e ? seirenShadowRush(e) : 0; };
"""
new = """  A.shadowRush = () => { const e = enemies.find(x => !x.dying && !x.enemyDef.boss); return e ? seirenShadowRush(e) : 0; };
  /* ── v5.4.1 검증 API — 분신 연보라블랙/눈매/AI · 3단 콤보/타격감 · UI 마감 · 카르툰 밀착 ── */
  A.v541 = () => {
    const mats = shadowState.perm ? (shadowState.perm.rig.mats || []) : [];
    const sample = mats[0] || null;
    const eyeMeshes = shadowState.perm && shadowState.perm.eyes ? shadowState.perm.eyes.grp.children.filter(o => o.name === 'shadow_eye').length : 0;
    const msLv = document.getElementById('msLv'), msName = document.getElementById('msName'), msRoot = document.getElementById('miniStatus');
    const msLvRect = msLv ? msLv.getBoundingClientRect() : null;
    const btnExp = document.getElementById('btnExped'), btnSto = document.getElementById('btnStory');
    const svgInfo = b => b ? (() => { const sv = b.querySelector('svg'); const r = sv ? sv.getBoundingClientRect() : null; return { hasSvg: !!sv, w: r ? +r.width.toFixed(1) : 0, h: r ? +r.height.toFixed(1) : 0, stroke: sv ? sv.getAttribute('stroke') : null, color: sv ? getComputedStyle(sv).color : null, nodes: sv ? sv.querySelectorAll('path,circle').length : 0 }; })() : null;
    return {
      version: 'v5.4.1', badge: (document.querySelector('.hud-title span') || {}).textContent || null, title: document.title,
      shadowLook: sample ? {
        color: sample.color ? [sample.color.r, sample.color.g, sample.color.b].map(x => +x.toFixed(3)) : null,
        emissive: sample.emissive ? '#' + sample.emissive.getHexString() : null, emInt: sample.emissiveIntensity,
        opacity: sample.opacity, metalness: sample.metalness, roughness: sample.roughness,
        rim: sample.userData && sample.userData.rim ? sample.userData.rim : null, mats: mats.length,
      } : null,
      shadowEyes: shadowState.perm ? { slits: eyeMeshes, total: shadowState.perm.eyes ? shadowState.perm.eyes.grp.children.length : 0, parentName: shadowState.perm.eyes && shadowState.perm.eyes.grp.parent ? shadowState.perm.eyes.grp.parent.name : null, attached: !!(shadowState.perm.eyes && shadowState.perm.eyes.grp.parent) } : null,
      shadowAi: shadowState.perm ? { target: shadowState.perm.target ? (shadowState.perm.target.variant || shadowState.perm.target.kind) : null, attacking: shadowState.perm.attackT >= 0, attackP: shadowState.perm.attackT >= 0 ? +(shadowState.perm.attackT / shadowState.perm.attackDur).toFixed(2) : -1, comboStep: shadowState.perm.comboStep, atkT: +shadowState.perm.atkT.toFixed(2), curSpd: +(shadowState.perm.curSpd || 0).toFixed(2), dLeader: karinaUnit ? +Math.hypot(shadowState.perm.x - karinaUnit.x, shadowState.perm.z - karinaUnit.z).toFixed(2) : null, dTarget: shadowState.perm.target ? +Math.hypot(shadowState.perm.target.x - shadowState.perm.x, shadowState.perm.target.z - shadowState.perm.z).toFixed(2) : null } : null,
      shadowStats: { swings: state.shadowSwings || 0, strikes: state.shadowStrikes || 0, dmg: state.shadowDmgTotal || 0 },
      tempo: { combos: [state.combo0 || 0, state.combo1 || 0, state.combo2 || 0], allySwings: state.allySwings || 0, hitstopN: state.hitstopN || 0, hitstopFrames: state.hitstopFrames || 0, enemyStrikes: state.enemyStrikes || 0, leaderDelay: karinaUnit ? allyAtkDelay(karinaUnit) : null, leaderKey: karinaUnit && karinaUnit.comp ? karinaUnit.comp.key : null,
        leaderMoveSpd: karinaUnit && karinaUnit.comp ? +(MOVE_SPD.leaderAuto * (karinaUnit.comp.moveSpdMul || 1) * greenMul() * (karinaUnit.comp.key === 'seiren' ? 1.08 : 1)).toFixed(3) : null,
        shadowMoveSpd: karinaUnit && karinaUnit.comp ? +(MOVE_SPD.leaderAuto * SEIREN_SHADOW_AI.chaseMul * (karinaUnit.comp.moveSpdMul || 1) * greenMul()).toFixed(3) : null,
        shadowDelay: [SEIREN_SHADOW_AI.delayMin, SEIREN_SHADOW_AI.delayMax], combo3Mul: 1.25, hitstopMs: 35 },
      ui: {
        miniLvText: msLv ? msLv.textContent : null, miniLvOneLine: msLv ? (msLv.getClientRects().length === 1 && msLv.scrollHeight <= msLv.clientHeight + 1) : null,
        miniLvW: msLvRect ? +msLvRect.width.toFixed(1) : 0, miniLvH: msLvRect ? +msLvRect.height.toFixed(1) : 0, miniLvScrollW: msLv ? msLv.scrollWidth : 0, miniLvClientW: msLv ? msLv.clientWidth : 0, miniLvClip: msLv ? msLv.scrollWidth > msLv.clientWidth + 1 : null,
        folded: msRoot ? msRoot.classList.contains('folded') : null, miniW: msRoot ? +msRoot.getBoundingClientRect().width.toFixed(1) : 0,
        nameText: msName ? msName.textContent : null, nameClip: msName ? msName.scrollWidth > msName.clientWidth + 1 : null, nameScrollW: msName ? msName.scrollWidth : 0, nameClientW: msName ? msName.clientWidth : 0,
        iconExped: svgInfo(btnExp), iconStory: svgInfo(btnSto),
        emojiCount: (() => { try { const t = document.body.innerText || ''; const m = t.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu); return m ? m.length : 0; } catch (e) { return -1; } })(),
      },
      kartoonFit: (() => {
        const b = enemies.find(x => !x.dying && x.enemyDef && x.enemyDef.boss);
        if (!b) return null;
        const box = new THREE.Box3().setFromObject(b.inner);
        const y0 = box.min.y, y1 = box.max.y, Hw = y1 - y0;
        const list = [];
        b.inner.traverse(o => { if (o.name && o.name.indexOf('part_') === 0 && (o.name.indexOf('helm') >= 0 || o.name.indexOf('pauldron') >= 0)) { const pb = new THREE.Box3().setFromObject(o); list.push({ n: o.name, x: [+pb.min.x.toFixed(2), +pb.max.x.toFixed(2)], y: [+pb.min.y.toFixed(2), +pb.max.y.toFixed(2)], z: [+pb.min.z.toFixed(2), +pb.max.z.toFixed(2)] }); } });
        const helm = list.find(p => p.n === 'part_orc_helm'), paL = list.find(p => p.n === 'part_pauldron' && (p.x[0] + p.x[1]) > 0), paR = list.find(p => p.n === 'part_pauldron' && (p.x[0] + p.x[1]) < 0);
        return { bodyY: [+y0.toFixed(2), +y1.toFixed(2)], H: +Hw.toFixed(2), bodyW: +(box.max.x - box.min.x).toFixed(2), bodyX: [+box.min.x.toFixed(2), +box.max.x.toFixed(2)], helm, pauldronL: paL, pauldronR: paR,
          helmTopOver: helm ? +(helm.y[1] - y1).toFixed(3) : null, helmBottomFrac: helm ? +((helm.y[0] - y0) / Hw).toFixed(3) : null, helmCenterX: helm ? +((helm.x[0] + helm.x[1]) / 2 - (box.min.x + box.max.x) / 2).toFixed(3) : null,
          pauldronFrac: paL ? +(((paL.y[0] + paL.y[1]) / 2 - y0) / Hw).toFixed(3) : null, pauldronOuterX: paL ? +paL.x[1].toFixed(3) : null, orcFit: window.__ORC_FIT || null };
      })(),
    };
  };
  /* v5.4.1 검증용 강제 훅 — 분신 공격/콤보 단계 강제 */
  A.debugShadowPoke = (cb) => { const sh = shadowState.perm; if (!sh) return null; const e = enemies.find(x => !x.dying && !x.enemyDef.boss) || null; if (!e) return { ok: false }; sh.target = e; sh.attackT = 0; sh.comboStep = cb == null ? 2 : ((cb | 0) % 3); sh.attackDur = SEIREN_SHADOW_AI.attackDur * (sh.comboStep === 2 ? 1.2 : 1.0); sh.swingDir = sh.comboStep === 1 ? -1 : 1; sh.hitDone = false; sh.atkT = 0; sh.x = e.x - 0.5; sh.z = e.z + 0.1; sh.yaw = Math.atan2(e.x - sh.x, e.z - sh.z); return { ok: true, target: e.variant || e.kind, combo: sh.comboStep }; };
  A.debugLeaderPoke = (cb) => { const u = karinaUnit; const e = enemies.find(x => !x.dying && !x.enemyDef.boss) || enemies.find(x => !x.dying); if (!u || !e) return null; const want = cb == null ? 0 : ((cb | 0) % 3); u.comboStep = (want + 2) % 3; u.comboT = 2.6; u.atkT = 0; u.skillCd = 99; u.attackT = -1; triggerAllyAttack(u, e); u.comboStep = want; u.swingDir = want === 1 ? -1 : 1; return { combo: want, attackDur: u.attackDur, swingDir: u.swingDir, target: e.variant || e.kind }; };
  A.debugComboReset = () => { state.allySwings = 0; state.combo0 = 0; state.combo1 = 0; state.combo2 = 0; state.hitstopN = 0; state.hitstopFrames = 0; state.enemyStrikes = 0; state.shadowSwings = 0; state.shadowStrikes = 0; state.shadowDmgTotal = 0; return true; };
"""
n = s.count(old)
assert n == 1, 'COUNT %d' % n
s = s.replace(old, new)
io.open(IDX, 'w', encoding='utf-8').write(s)
print('ok v541 API')
print('WROTE patch_d')
