#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 journey wheel diet — 58 → 15 representative regions + ≤4 bosses (boss level lock · alive-only)."""
import json, os, time
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
src = json.load(open(os.path.join(ROOT, 'assets/story_v5638/rumor_wheel_lines.json'), encoding='utf-8'))
by = {x['id']: x for x in src['rumors']}
PICK = [
    ('rw_01', None), ('rw_04', None),
    ('rw_05', ('goblin_warchief', 15, 'island')),
    ('rw_07', None),
    ('rw_09', ('lighthouse_keeper', 15, 'bridge')),
    ('rw_13', None), ('rw_14', None),
    ('rw_17', ('morgana_boss', 28, 'silver_citadel')),
    ('rw_19', None), ('rw_20', None),
    ('rw_30', None), ('rw_23', None), ('rw_27', None), ('rw_31', None),
    ('jw_13', ('winter_boss_dragon', 45, 'winter_field')),
]
out = []
for i, (rid, boss) in enumerate(PICK):
    it = json.loads(json.dumps(by[rid]))
    it['dietIndex'] = i + 1
    if boss:
        it['bossKind'], it['bossLv'], it['bossMapKey'] = boss
        it['bossLvLabel'] = '보스 Lv.%d' % boss[1]
        it['recommendedLvMeta'] = dict(it.get('recommendedLvMeta') or {})
        it['recommendedLvMeta']['bossLv'] = boss[1]
        it['recommendedLvMeta']['display'] = '보스 Lv.%d' % boss[1]
    out.append(it)
new = dict(src)
new['version'] = 'v5652'
new['generated'] = time.strftime('%Y-%m-%d')
new['title'] = '여정 휠 다이어트 v5.6.52 — 지역 대표 사냥터 + 핵심 보스 4 (58 → 15)'
new['rumors'] = out
new['counts'] = {'total': len(out), 'bossRumorCount': sum(1 for x in out if x.get('isBossRumor')), 'originalTotal': 58,
                 'byCategory': {}, 'byMap': {}}
for x in out:
    new['counts']['byCategory'][x.get('category', '')] = new['counts']['byCategory'].get(x.get('category', ''), 0) + 1
    new['counts']['byMap'][x.get('mapKey', '')] = new['counts']['byMap'].get(x.get('mapKey', ''), 0) + 1
new['diet'] = {'rule': '#91127 · #91140 · #91154 — 지역 대표 사냥터/보스 12~16개 · 보스는 지역별 0~1(전체 4 이하) · 보스 Lv.XX 기준 잠금 · 보스 생존(리스폰 완료) 시에만 표시'}
p = os.path.join(ROOT, 'assets/story_v5638/rumor_wheel_lines_v5652.json')
json.dump(new, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wheel diet:', len(out), 'items · bosses', new['counts']['bossRumorCount'], '· maps', new['counts']['byMap'])
print('bytes', os.path.getsize(p))
