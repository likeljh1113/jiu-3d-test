#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 — 도감 정수 드롭율 (일반 1.5%(원정 0.8) · 변종 1.0%(0.5) · 정예 2.5%(1.2) · 준보스 10%(5) · 보스 40%(20))"""
import io, re

CORE = '/workspace/work/jiu-3d-test-ghpages/assets/jiu3d_codex_synth_core.js'
UI = '/workspace/work/jiu-3d-test-ghpages/assets/codex_ui_core.js'

c = io.open(CORE, encoding='utf-8').read()
c0 = len(c)
assert c.count("elite:   { key: 'elite',   name: '정예',     target: 50, dropPct: 0.8,  bonus: { STR: 1, HP: 2 } },") == 1
c = c.replace("elite:   { key: 'elite',   name: '정예',     target: 50, dropPct: 0.8,  bonus: { STR: 1, HP: 2 } },",
              "elite:   { key: 'elite',   name: '정예',     target: 50, dropPct: 2.5,  expedPct: 1.2, bonus: { STR: 1, HP: 2 } },")
assert c.count("midboss: { key: 'midboss', name: '중간보스', target: 50, dropPct: 5.0,  bonus: { STR: 1, ATK: 1, HP: 3 } },") == 1
c = c.replace("midboss: { key: 'midboss', name: '중간보스', target: 50, dropPct: 5.0,  bonus: { STR: 1, ATK: 1, HP: 3 } },",
              "midboss: { key: 'midboss', name: '중간보스', target: 50, dropPct: 10.0, expedPct: 5.0, bonus: { STR: 1, ATK: 1, HP: 3 } },")
assert c.count("boss:    { key: 'boss',    name: '보스',     target: 50, dropPct: 15.0, bonus: null }") == 1
c = c.replace("boss:    { key: 'boss',    name: '보스',     target: 50, dropPct: 15.0, bonus: null }",
              "boss:    { key: 'boss',    name: '보스',     target: 50, dropPct: 40.0, expedPct: 20.0, bonus: null }")
assert c.count("common:  { key: 'common',  name: '일반',     target: 50, dropPct: 1.5,  bonus: { HP: 1 } },") == 1
c = c.replace("common:  { key: 'common',  name: '일반',     target: 50, dropPct: 1.5,  bonus: { HP: 1 } },",
              "common:  { key: 'common',  name: '일반',     target: 50, dropPct: 1.5,  expedPct: 0.8, bonus: { HP: 1 } },")
assert c.count("variant: { key: 'variant', name: '변종',     target: 50, dropPct: 1.0,  bonus: { ATK: 1 } },") == 1
c = c.replace("variant: { key: 'variant', name: '변종',     target: 50, dropPct: 1.0,  bonus: { ATK: 1 } },",
              "variant: { key: 'variant', name: '변종',     target: 50, dropPct: 1.0,  expedPct: 0.5, bonus: { ATK: 1 } },")

# tokenDefOf — expedDropPct 노출
old = "grade: grade, gradeName: gi.name, target: TOKEN_MILESTONES[TOKEN_MILESTONES.length - 1], dropPct: gi.dropPct,"
assert c.count(old) == 1
c = c.replace(old, "grade: grade, gradeName: gi.name, target: TOKEN_MILESTONES[TOKEN_MILESTONES.length - 1], dropPct: gi.dropPct, expedDropPct: gi.expedPct,")
old = "monsterId: id, tokenName: def.tokenName, grade: def.grade, gradeName: def.gradeName, target: def.target, dropPct: def.dropPct,"
assert c.count(old) == 1
c = c.replace(old, "monsterId: id, tokenName: def.tokenName, grade: def.grade, gradeName: def.gradeName, target: def.target, dropPct: def.dropPct, expedDropPct: def.expedDropPct,")

# 원정 귀환 — 등급별 원정 확률 (일반 0.8% · 변종 0.5% · 정예 1.2% · 준보스 5% · 보스 20%) · opts.mult 명시 시만 기존 배수
old = "      var exp = k * (def.dropPct / 100) * mult;"
assert c.count(old) == 1
c = c.replace(old, "      var exp = k * ((opts.mult != null && isFinite(Number(opts.mult))) ? (def.dropPct / 100) * mult : ((def.expedDropPct != null ? def.expedDropPct : def.dropPct * 0.5) / 100));")
old = "     · 드랍률: 일반 1.5% · 변종 1% · 정예 0.8% · 중간보스 5% · 보스 15% (구 15/10/8/25/100% 교체)"
assert c.count(old) == 1
c = c.replace(old, "     · 드랍률 (v5.6.26): 일반 1.5%(원정 0.8) · 변종 1.0%(0.5) · 정예 2.5%(1.2) · 중간보스 10%(5) · 보스 40%(20)")
io.open(CORE, 'w', encoding='utf-8').write(c)
print('codex core', c0, '→', len(c))

# ── codex_ui_core.js ─────────────────────────────────────────────
u = io.open(UI, encoding='utf-8').read()
u0 = len(u)
# 데모/폴백 확률표
pairs = [('"dropPct":15,"expedDropPct":8', '"dropPct":1.5,"expedDropPct":0.8'),
         ('"dropPct":10,"expedDropPct":5', '"dropPct":1.0,"expedDropPct":0.5'),
         ('"dropPct":8,"expedDropPct":4', '"dropPct":2.5,"expedDropPct":1.2'),
         ('"dropPct":25,"expedDropPct":12', '"dropPct":10,"expedDropPct":5'),
         ('"dropPct":100,"expedDropPct":50', '"dropPct":40,"expedDropPct":20')]
for a, b in pairs:
    n = u.count(a)
    u = u.replace(a, b)
    print('demo', a[:26], '→', n)

# 원정 확률 계산 헬퍼
helper = ("  /* v5.6.26: 등급별 원정 정수 확률 — 일반 0.8 · 변종 0.5 · 정예 1.2 · 준보스 5 · 보스 20 */\n"
          "  function expedDropOf(dp, rank) {\n"
          "    var R = { normal: 0.8, variant: 0.5, elite: 1.2, semi_boss: 5, boss: 20 };\n"
          "    if (rank && R[rank] != null) return R[rank];\n"
          "    var d = Number(dp) || 0; if (d === 1.5) return 0.8; if (d === 2.5) return 1.2; if (d === 10) return 5; if (d === 40) return 20;\n"
          "    return Math.round(d * 5) / 10;\n"
          "  }\n")
anchor = "  function normalizeMonster(m) {"
assert u.count(anchor) == 1
u = u.replace(anchor, helper + anchor)
a1 = "    var expd = (expRaw != null && isFinite(Number(expRaw))) ? Math.max(0, Number(expRaw)) : Math.round(dropPct * 5) / 10;"
assert u.count(a1) == 1
u = u.replace(a1, "    var expd = (expRaw != null && isFinite(Number(expRaw))) ? Math.max(0, Number(expRaw)) : expedDropOf(dropPct, rank);")
a2 = "          dropPct: dp, expedDropPct: Math.round(dp * 5) / 10,"
assert u.count(a2) == 1
u = u.replace(a2, "          dropPct: dp, expedDropPct: (tdef && tdef.expedDropPct != null) ? Number(tdef.expedDropPct) : expedDropOf(dp, rank),")
a3 = "          dropPct: Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)), expedDropPct: Math.round(Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)) * 5) / 10,"
assert u.count(a3) == 1
u = u.replace(a3, "          dropPct: Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)), expedDropPct: (t.expedDropPct != null) ? Number(t.expedDropPct) : expedDropOf(Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)), rankOf(t.grade, ex)),")
io.open(UI, 'w', encoding='utf-8').write(u)
print('codex ui', u0, '→', len(u))
