#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48e — #88696·#88716·#88727: 모든 V5631_SKILLS 플립북 VFX 시각 반경 ≤ 실제 판정 radius 클램핑 (초과 0%)."""
import io, os

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:200]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


HELPER = r"""/* ═══ v5.6.48 #88696·#88716·#88727 (마스터 확정 «범위를 초과하지 않게 줄이고 나서») — V5631_SKILLS 플립북 VFX 시각 반경 ≤ 실제 판정 radius 클램핑 ═══
   · 플립북 메시는 정사각 평면(mesh.scale = side) → 시각 반경 = side / 2.
   · 기본 매칭(v5644SkillFlipMatch) side = (sheetSize||1.0) × 2.2 → 시각 반경 = sheetSize × 1.1 (판정 radius 대비 +10% ~ +57% 초과분).
   · 공용 시전(v5631SharedCast) side = sheetSize → 시각 반경 = sheetSize / 2 (판정 이하).
   · 클램프: side ≤ 2 × (radius>0 ? radius : 0.9). 반경 0 자기중심 스킬(「은혜의 빛줄기」)만 최소 0.9wu 허용. */
function v5648FlipCapRadius(sk) { const r = Number(sk && sk.radius) || 0; return r > 0 ? r : 0.9; }
function v5648ClampFlipSide(id, sideWu, from) {
  try {
    const sk = (typeof V5631_BY_ID !== 'undefined') ? V5631_BY_ID[id] : null;
    if (!sk) return sideWu;
    const capSide = v5648FlipCapRadius(sk) * 2, raw = Number(sideWu) || 0;
    const out = Math.min(raw, capSide);
    if (raw > capSide + 1e-6 && typeof state !== 'undefined' && state) {
      const L = state.v5648FlipClamps = state.v5648FlipClamps || { n: 0, byId: {} };
      L.n++;
      const b = L.byId[id] || (L.byId[id] = { id: id, name: sk.name, radius: sk.radius || 0, rawVisualR: +(raw / 2).toFixed(3), clampedVisualR: +(out / 2).toFixed(3), n: 0, from: from || null, sheet: sk.sheet || null });
      b.n++; if (raw / 2 > b.rawVisualR) { b.rawVisualR = +(raw / 2).toFixed(3); b.clampedVisualR = +(out / 2).toFixed(3); }
    }
    return out;
  } catch (e) { return sideWu; }
}
function v5648FlipClampTable() {
  try {
    const rows = [];
    const explicit = { steel_vortex: [3.2], sacred_slash: [3.4], judgment_drop: [3.6], fate_cut: [3.4, 3.6], cobalt_wave: [3.2], phantom_tri_slash: [3.6], shadow_step: [3.4, 3.2], twin_comet_volley: [3.8] };
    for (const sk of V5631_SKILLS) {
      const capR = v5648FlipCapRadius(sk), capSide = capR * 2;
      const sideDefault = (sk.sheetSize || 1.0) * 2.2;              /* v5644SkillFlipMatch 기본 */
      const sideShared = (sk.sheetSize || 0.9);                      /* v5631SharedCast */
      let rawR = Math.max(sideDefault / 2, sideShared / 2);
      (explicit[sk.id] || []).forEach(function (sz) { if (sz / 2 > rawR) rawR = sz / 2; });
      const newR = Math.min(rawR, capR);
      rows.push({ id: sk.id, name: sk.name, tier: sk.tier, sheet: sk.sheet || null, radius: Number(sk.radius) || 0, capR: capR, visualRBefore: +rawR.toFixed(3), visualRAfter: +newR.toFixed(3), ratioBefore: +((rawR) / Math.max(0.001, capR)).toFixed(2), ratioAfter: +(newR / Math.max(0.001, capR)).toFixed(2), overBefore: rawR > capR + 1e-6 });
    }
    const over = rows.filter(function (r) { return r.overBefore; });
    return { total: rows.length, overBeforeN: over.length, overAfterN: rows.filter(function (r) { return r.visualRAfter > r.capR + 1e-6; }).length,
      maxRatioBefore: Math.max.apply(null, rows.map(function (r) { return r.ratioBefore; })), maxRatioAfter: Math.max.apply(null, rows.map(function (r) { return r.ratioAfter; })),
      worst: over.slice().sort(function (a, b) { return b.ratioBefore - a.ratioBefore; }).slice(0, 8).map(function (r) { return r.id + ' ' + r.radius + 'u→' + r.visualRBefore + 'u(' + r.ratioBefore + '×) → ' + r.visualRAfter + 'u'; }),
      rows: rows };
  } catch (e) { return { error: String(e && e.message || e) }; }
}
"""
rep('flip.helper', "function v5644SkillFlipMatch(id, x, z, o) {", HELPER + "function v5644SkillFlipMatch(id, x, z, o) {")
rep('flip.match.size', "    const size = (o.size || ((sk.sheetSize || 1.0) * 2.2));",
    "    const _rawSize = (o.size || ((sk.sheetSize || 1.0) * 2.2));\n    const size = v5648ClampFlipSide(id, _rawSize, 'v5644SkillFlipMatch');   /* v5.6.48 #88727: 시각 반경 ≤ 판정 radius 클램핑 */")
rep('flip.sharedcast.size', "      var fx = v5630Flip({ sheet: 'v5631_' + sk.id, x: e.x, z: e.z, size: sk.sheetSize || 0.9, delay: 0, dur: 16 / 24, gain: 1.05 });",
    "      var fx = v5630Flip({ sheet: 'v5631_' + sk.id, x: e.x, z: e.z, size: v5648ClampFlipSide(sk.id, sk.sheetSize || 0.9, 'sharedCast'), delay: 0, dur: 16 / 24, gain: 1.05 });   /* v5.6.48 #88727: 시각 반경 ≤ 판정 radius */")
rep('flip.api', "    summonSim: v5648SummonSim,",
    "    summonSim: v5648SummonSim,\n    flipClampTable: function () { try { return (typeof v5648FlipClampTable === 'function') ? v5648FlipClampTable() : null; } catch (e) { return null; } },\n    flipClampRec: function () { try { return (typeof state !== 'undefined' && state && state.v5648FlipClamps) || null; } catch (e) { return null; } },")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(HERE + '/patch_v5648e_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + f'\nlen {len(s)}\n')
print('OK', len(LOG), 'edits · bytes', len(s))
for t in LOG:
    print('  -', t)
