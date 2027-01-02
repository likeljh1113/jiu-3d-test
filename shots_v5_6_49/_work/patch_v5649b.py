#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.49 P0 #88977·#88980 — A* 도로 정중앙 0.15× + 벽 인접 1~2셀 ×2.0 + 벽 끼임 즉시 탈출 가드(1.5초 Δ<0.15wu → 도로 정중앙 스냅)."""
import os
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = os.path.join(ROOT, 'shots_v5_6_49', '_work')
SRC = os.path.join(ROOT, 'index.html')
html = open(SRC, encoding='utf-8').read()
log = []

def rep(old, new, n=1, tag=''):
    global html
    c = html.count(old)
    if c != n: raise SystemExit('FAIL [%s] expected %d got %d :: %r' % (tag, n, c, old[:140]))
    html = html.replace(old, new); log.append(tag + ' OK (' + str(n) + ')')

# 1) 도로 비용 값 — 도로 정중앙 0.15× / 일반 1.0× / 위험 도로 1.35× / 위험 풀밭 3.0× / 보스 999
rep('const NAV_COST_VAL = [0, 0.45, 1.0, 1.35, 3.0, 999];',
    'const NAV_COST_VAL = [0, 0.15, 1.0, 1.35, 3.0, 999];   /* v5.6.49 #88980: 도로 정중앙 0.45× → 0.15× */', 1, 'cost_val')

# 2) 벽 인접 페널티 — 1~2셀 ×2.0 · 3셀 ×1.25 · 벽 4셀+ 길 가운데 0.8×
rep('''  const cl = NAV_CLR ? NAV_CLR[idx] : 9;
  if (cl <= 1) c *= 2.4; else if (cl === 2) c *= 1.7; else if (cl === 3) c *= 1.25;   /* 2~3셀 벽/난간/나무/바위/기둥/물가 여유 페널티 */
  return c;''',
    '''  const cl = NAV_CLR ? NAV_CLR[idx] : 9;
  /* v5.6.49 #88980: 벽(walk=0) 인접 1~2셀 ×2.0 페널티 · 3셀 ×1.25 · 벽에서 4셀 이상 길 가운데 0.8× (전 맵 도로 정중앙 선호) */
  if (cl <= 2) c *= 2.0; else if (cl === 3) c *= 1.25; else c *= 0.8;
  return c;''', 1, 'cell_cost')

# 3) A* 휴리스틱 — 최소 비용 0.15 기준 admissible
rep("  /* v5.6.44 #85062: 휴리스틱 ×0.45 (도로 0.45× 최소 비용 기준 admissible · 가중 A* 로 도로 우선 경로) */\n  const heur = (idx) => { const ci = idx % nw, cj = (idx - ci) / nw; const dx = Math.abs(ci - gi), dy = Math.abs(cj - gj); return ((dx + dy) + (1.41421356 - 2) * Math.min(dx, dy)) * 0.45; };",
    "  /* v5.6.49 #88980: 휴리스틱 ×0.15 (도로 0.15× 최소 비용 기준 admissible · 도로 정중앙 우선 경로) */\n  const heur = (idx) => { const ci = idx % nw, cj = (idx - ci) / nw; const dx = Math.abs(ci - gi), dy = Math.abs(cj - gj); return ((dx + dy) + (1.41421356 - 2) * Math.min(dx, dy)) * 0.15; };", 1, 'heuristic')

# 4) 스트링 풀링 — 도로(0.15×)를 벗어나는 단축 거부 기준 0.95 → 0.60
rep("      if (NAV_COST && j < raw.length - 1 && navSegAvgCost(raw[i].x, raw[i].z, raw[j].x, raw[j].z) > 0.95) { j--; continue; }",
    "      if (NAV_COST && j < raw.length - 1 && navSegAvgCost(raw[i].x, raw[i].z, raw[j].x, raw[j].z) > 0.60) { j--; continue; }   /* v5.6.49 #88980: 도로 이탈 단축 거부 0.95 → 0.60 (길 정중앙 고수) */", 1, 'stringpull')

# 5) 도로 가드 모듈 삽입 (v5.6.48 블록 직전)
road = open(os.path.join(W, 'v5649_road.js'), encoding='utf-8').read()
depth = 0; i = 0
while i < len(road) - 1:
    if road[i:i+2] == '/*':
        if depth > 0: raise SystemExit('nested comment in road module at %d' % i)
        depth += 1; i += 2; continue
    if road[i:i+2] == '*/':
        if depth == 0: raise SystemExit('stray */ in road module')
        depth -= 1; i += 2; continue
    i += 1
if depth != 0: raise SystemExit('unclosed comment in road module')
anchor48 = '/* ═════════════ v5.6.48 — 3009 스탯 줄 잘림 해소 · 3026 휠 GPU 가속 CSS · 성향 201종/세아 서사·인연 검증 · 스킬북 종류별 ×1 체험 지급 ═════════════ */'
rep(anchor48, road + '\n' + anchor48, 1, 'road_module_insert')

# 6) 전투 틱에서 가드 호출 (enforceAllWalkable 바로 뒤)
rep('''  v5613EnemySeparation(dt);   // v5.6.13: 몹끼리 밀어내기(separation) — 한 점 겹침 0
  enforceAllWalkable();
}''',
    '''  v5613EnemySeparation(dt);   // v5.6.13: 몹끼리 밀어내기(separation) — 한 점 겹침 0
  enforceAllWalkable();
  try { v5649RoadGuardTick(dt); } catch (eRG49) {}   /* v5.6.49 P0 #88977: 벽 끼임 즉시 탈출 + 1.5초 정체 시 도로 정중앙 스냅 */
}''', 1, 'guard_call')

open(SRC, 'w', encoding='utf-8').write(html)
open(os.path.join(W, 'patch_v5649b_log.txt'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
print('\n'.join(log))
