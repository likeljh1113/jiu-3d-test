#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 데이터 이식 — hero_stories_15.json (읽기 전용) → assets/jiu3d_hero_stories_15.js
   window.JIU3D_HERO_STORIES_15 · 0 크레딧 · 원본 JSON 문장 무수정 (필드 그대로) · ?v=5615
"""
import json, os, hashlib, time

ROOT = '/workspace/work/jiu-3d-test-ghpages'
SRC = '/workspace/work/aden-idle-rpg/hero_stories_v1_15/hero_stories_15.json'
OUT = f'{ROOT}/assets/jiu3d_hero_stories_15.js'

d = json.load(open(SRC, encoding='utf-8'))
assert d.get('schema') == 'jiu_hero_stories_v1_15', d.get('schema')
assert len(d['heroes']) == 15, len(d['heroes'])
assert d['counts'] == {'total': 15, '히든': 3, '전설': 5, '영웅': 7}, d['counts']

payload = {
    '$schema': d.get('schema'),
    'schema': d.get('schema'),
    'version': d.get('version'),
    'title': d.get('title'),
    'date': d.get('date'),
    'credit': 0,
    'source': 'work/aden-idle-rpg/hero_stories_v1_15/hero_stories_15.json',
    'source_sha256': hashlib.sha256(open(SRC, 'rb').read()).hexdigest(),
    'grade_colors': d.get('grade_colors'),
    'counts': d.get('counts'),
    'heroes': d['heroes'],
}
body = json.dumps(payload, ensure_ascii=False, indent=1)
body = body.replace('</', '<\\/')   # 스크립트 안전 (원문에 해당 시퀀스 없음 — 확인용)
header = '''/* ============================================================================
   《JIU ONLINE》 3D · v5.6.15 — 고유 영웅 15인 「영웅 서사」 데이터 (히든 3 · 전설 5 · 영웅 7)
   jiu3d_hero_stories_15.js · window.JIU3D_HERO_STORIES_15 · 0 크레딧 · ?v=5615
   ────────────────────────────────────────────────────────────────────────────
   · 정본: work/aden-idle-rpg/hero_stories_v1_15/hero_stories_15.json (15/15 PASS · 읽기 전용)
   · 원본 문장 100% 그대로 이식 (산문·말투·인연·컷인 대사 무수정)
   · 제4의 벽 보호: 금지 메타 용어 0건 · 성좌 호칭 사용 · 유니코드 이모지 0
   · 적용 대상: 고유 영웅 15인 ONLY — 일반·매직·희귀 보급 유닛(무작위 생성)에는 절대 미적용
   ============================================================================ */
(function (global) {
  'use strict';
  var JIU3D_HERO_STORIES_15 = '''
footer = ''';
  global.JIU3D_HERO_STORIES_15 = JIU3D_HERO_STORIES_15;
  if (typeof module !== 'undefined' && module.exports) module.exports = JIU3D_HERO_STORIES_15;
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this));
'''
open(OUT, 'w', encoding='utf-8').write(header + body + footer)
print('wrote', OUT, os.path.getsize(OUT), 'bytes · sha256', hashlib.sha256(open(OUT, 'rb').read()).hexdigest()[:16])
# 원문 문장 보존 확인
js = open(OUT, encoding='utf-8').read()
bad = 0
for h in d['heroes']:
    for k in ('logline', 'past', 'motive', 'personality', 'trauma', 'obsession'):
        if json.dumps(h[k], ensure_ascii=False)[1:-1] not in js:
            bad += 1; print('MISSING', h['id'], k)
    for k in ('casual', 'pre_battle', 'inner_to_master'):
        if json.dumps(h['speech'][k], ensure_ascii=False)[1:-1] not in js:
            bad += 1; print('MISSING speech', h['id'], k)
    if json.dumps(h['cutin']['line'], ensure_ascii=False)[1:-1] not in js:
        bad += 1; print('MISSING cutin', h['id'])
print('verbatim_missing', bad)
