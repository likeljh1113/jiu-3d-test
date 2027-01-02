#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48c — #88618·#88628: 심연 오우거 약탈왕(abyssal_ogre_king) 소환/가챠 풀에서 즉시 제외 (루멘 4~5층 던전 몬스터로는 유지) + 소환 추첨 시뮬레이션 검증 API"""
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


# ① NAMED_DEFS.epic 에서 제거 (소환 추첨 후보 0)
rep('ogre.pool', "  { key: 'abyssal_ogre_king', name: '심연 오우거 약탈왕', sex: 'm', cm: 260, race: '오거', title: '심연의 약탈왕', job: '약탈왕' },   // v5.6.36: ❤️ 영웅 Epic — 루멘 5층 정예 네임드에서 플레이어블 정식 편입 (260cm · 1.625× · 65본 맨손 · 고유 「심연의 분쇄격」)\n  ],",
    "    /* v5.6.48 #88618·#88628 마스터 확정 «빼야지»: 심연 오우거 약탈왕 — 소환/가챠 추첨 풀에서 즉시 제외 (루멘 4~5층 던전 몬스터로만 유지 · 260cm 모델·고유 「심연의 분쇄격」·기존 보유분은 그대로) */\n  ],")
# ② NAMED_BY_KEY 호환 tombstone (기존 보유 세이브 툴팁·디버그 표시용 · 소환 추첨에는 미사용)
rep('ogre.bykey', "for (const g in NAMED_DEFS) for (const d of NAMED_DEFS[g]) NAMED_BY_KEY[d.key] = Object.assign({ grade: g }, d);",
    "for (const g in NAMED_DEFS) for (const d of NAMED_DEFS[g]) NAMED_BY_KEY[d.key] = Object.assign({ grade: g }, d);\n/* v5.6.48 #88618·#88628: 심연 오우거 약탈왕 — NAMED_DEFS.epic(소환 풀)에서 제외. 기존 보유 세이브 표시·툴팁용으로만 NAMED_BY_KEY 에 남긴다 (summonExcluded) */\nNAMED_BY_KEY.abyssal_ogre_king = { grade: 'epic', key: 'abyssal_ogre_king', name: '심연 오우거 약탈왕', sex: 'm', cm: 260, race: '오거', title: '심연의 약탈왕', job: '약탈왕', summonExcluded: true };")
# ③ 소환 추첨 시뮬레이션 (buildCompanion 을 save 에 넣지 않고 n회 추첨 — 풀 실측용)
SIM = r"""
  function v5648SummonSim(n, tier) {
    try {
      if (typeof buildCompanion !== 'function') return { error: 'no_buildCompanion' };
      const N = Math.max(1, Math.min(30000, Math.floor(Number(n) || 1000)));
      const keys = {}, grades = {}, epicKeys = {};
      let ogreN = 0;
      for (let i = 0; i < N; i++) {
        const c = buildCompanion({ tier: tier || 'premium' });
        if (!c) continue;
        keys[c.key] = (keys[c.key] || 0) + 1;
        grades[c.grade] = (grades[c.grade] || 0) + 1;
        if (c.grade === 'epic' || c.grade === 'legend') epicKeys[c.key] = (epicKeys[c.key] || 0) + 1;
        if (c.key === 'abyssal_ogre_king') ogreN++;
      }
      return { n: N, tier: tier || 'premium', ogreN: ogreN, epicKeys: epicKeys, grades: grades,
        namedEpic: (typeof NAMED_DEFS !== 'undefined' ? (NAMED_DEFS.epic || []) : []).map(function (d) { return d.key; }) };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  window.v5648SummonSim = v5648SummonSim;
"""
rep('ogre.sim', "  window.__JIU_V5648__ = {\n    ver: 'v5.6.48',\n    grantAllSkillbooks: v5648GrantAllSkillbooks,\n    officialBookIds: v5648OfficialBookIds,\n    purgeCrossJob: v5648PurgeCrossJobSkills,\n    skillAudit: v5648SkillAudit,\n    loadValidate: v5648LoadValidate,",
    SIM + "\n  window.__JIU_V5648__ = {\n    ver: 'v5.6.48',\n    grantAllSkillbooks: v5648GrantAllSkillbooks,\n    officialBookIds: v5648OfficialBookIds,\n    purgeCrossJob: v5648PurgeCrossJobSkills,\n    skillAudit: v5648SkillAudit,\n    loadValidate: v5648LoadValidate,\n    summonSim: v5648SummonSim,")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(HERE + '/patch_v5648c_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + f'\nlen {len(s)}\n')
print('OK', len(LOG), 'edits · bytes', len(s))
for t in LOG:
    print('  -', t)
