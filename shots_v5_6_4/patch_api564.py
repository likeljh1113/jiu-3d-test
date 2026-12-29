#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.4: debugPoseProbe lp 포함 · lungeInfo · v564 스냅샷 API"""
P = 'index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    assert old in s, ('MISSING: ' + old[:100])
    s = s.replace(old, new, cnt)

rep("""    // rest 복원
    for (const nm in b) if (r[nm]) b[nm].quaternion.copy(r[nm]);
    if (b.Hips && info.restPos.Hips) b.Hips.position.copy(info.restPos.Hips);
    res.restored = true;
    return res;
  };""",
"""    res.lp = info._lp ? Object.assign({}, info._lp) : null;   // v5.6.4: 부호 포함 관절 각도 기록 (spY/rAz/lAz/rHx/lHx 등)
    // rest 복원
    for (const nm in b) if (r[nm]) b[nm].quaternion.copy(r[nm]);
    if (b.Hips && info.restPos.Hips) b.Hips.position.copy(info.restPos.Hips);
    res.restored = true;
    return res;
  };""")

anchor = "  A.aliveProbe = (uvs, tSec) => aliveProbe(uvs, tSec);\n"
assert anchor in s
extra = anchor + '''  /* v5.6.4 — 종합 스냅샷 API */
  A.lungeInfo = () => ({ lunge: +(karinaUnit && karinaUnit.inner ? karinaUnit.inner.position.z : 0).toFixed(3), attackT: karinaUnit ? +(+karinaUnit.attackT).toFixed(3) : null, attackDur: karinaUnit ? karinaUnit.attackDur : null, comboStep: karinaUnit ? (karinaUnit.comboStep | 0) : null, comboCounts: { c0: state.combo0 || 0, c1: state.combo1 || 0, c2: state.combo2 || 0 }, swings: state.allySwings || 0 });
  A.v564 = () => ({ version: 'v5.6.4', title: document.title, badge: (document.querySelector('.hud-chip .hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
    vw: innerWidth, vh: innerHeight, map: state.map, view: state.view, errN: (window.__errors || []).length, errs: (window.__errors || []).slice(-8), saveKeys: (() => { try { return Object.keys(localStorage); } catch (e) { return []; } })(),
    emojiBody: ((document.body.innerText || '').match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu) || []).length,
    alive: (() => { try { const i = A.aliveInfo(); return { on: i.on, ready: i.ready, active: i.active, error: i.error, dpr: i.dpr, leaves: i.leaves, frames: i.frames, lastMs: i.lastMs, canvas: i.canvas, tex: i.tex }; } catch (e) { return null; } })(),
    newChars: ['lancer_common_m', 'lancer_uncommon_f', 'lancer_rare_m', 'assassin_common_f', 'assassin_uncommon_m', 'assassin_rare_f'].map(k => ({ key: k, inModels: !!MODELS[k], label: MODELS[k] ? MODELS[k].label : null, grade: MODELS[k] ? MODELS[k].grade : null, weapon: jobWeaponOf(k), motion: motionClassOf(k), range: ATTACK_RANGE[k] || null, delay: BASE_DELAY[k] || null, skill: SKILL_NAME[k] || null, url: MODELS[k] ? MODELS[k].url : null, bytes: MODELS[k] ? MODELS[k].bytes : null, tris: MODELS[k] ? MODELS[k].tris : null, loaded: !!state.loaded[k], rigTpl: !!RIG_TEMPLATES[k] })),
    chips: Array.from(document.querySelectorAll('#charChips .chip')).map(c => c.dataset.char).filter(k => /lancer|assassin/.test(k || '')),
    pools: (() => { try { const out = {}; for (const g of ['common', 'uncommon', 'rare']) { const keys = {}; for (let i = 0; i < 120; i++) { const c = buildCompanion({ grade: g, name: '' }); keys[c.key] = (keys[c.key] || 0) + 1; } out[g] = keys; } return out; } catch (e) { return { err: String(e && e.message || e) }; } })(),
    safety: (() => { try { return A.synthSafetyInfo(); } catch (e) { return { err: String(e && e.message || e) }; } })(),
    kartoon: A.kartoonInfo(), bossIso: A.bossIsoInfo(), mini: A.miniStatusMetrics(), toast: A.toastInfo(), lunge: A.lungeInfo(),
    lockOp: 7 });
'''
rep(anchor, extra, 1)

open(P, 'w', encoding='utf-8').write(s)
print('api564 patch ok')
