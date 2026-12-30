#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_v5613_report.json + hunt_v5613_report.json → 최종 verify_v5613_report.json (14_ checks 병합)"""
import json
OUT = '/workspace/work/jiu-3d-test-ghpages/shots_v5_6_13'
v = json.load(open(f'{OUT}/verify_v5613_report.json', encoding='utf-8'))
h = json.load(open(f'{OUT}/hunt_v5613_report.json', encoding='utf-8'))
v['checks'].update(h['checks'])
v['data']['autohunt_steer'] = h['data']
fails = [k for k, x in v['checks'].items() if not x['ok']]
v['summary'] = {'total': len(v['checks']), 'pass': len(v['checks']) - len(fails), 'fail': len(fails), 'failed': fails}
json.dump(v, open(f'{OUT}/verify_v5613_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('MERGED SUMMARY', json.dumps(v['summary'], ensure_ascii=False))
