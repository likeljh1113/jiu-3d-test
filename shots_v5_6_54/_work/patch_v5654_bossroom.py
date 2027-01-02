#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.54 — #92386/#92391: 구 ① `boss_island` 단독 보스룸(태초의 거석 제단) 진입·노출 정리.
· 고블린 족장(goblin_chief) 몹/네임드는 절대 제거하지 않는다 — ① 태초의 섬 오픈 필드 풀(orca_forest·mushroom·fairy_falls·north_meadow) 그대로 유지.
· ① 필드 포탈(portalZoneOk island) 폐지 · 미니맵 포탈 마커 제외 · 월드맵 문구 정리 · zone 텔레포트 폐지 ·
  보스 결정 '입장' 경로 제외 · 보스 쿨타임 카드/던전 시트 보스 줄에서 boss_island 제외. (② boss_catacomb 모르가스의 왕좌는 유지)
"""
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
IDX = ROOT + '/index.html'
s = open(IDX, encoding='utf-8').read()


def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    assert c == cnt, ('count', c, 'expected', cnt, '::', old[:110])
    s = s.replace(old, new)


# 1) ① 필드 포탈 폐지 — portalZoneOk(island) false → 포탈 3D·태그·진입 트리거 모두 차단
rep("  if (state.map === 'island') return true;   // v5.6.21: ① 11×11 — 보스룸 입구(to_boss_gate · canon uv 0.18182,0.29188) 는 맵 어디서든 이 좌표로 접근",
    "  if (state.map === 'island') return false;   /* v5.6.54 #92386·#92391: 구 ①-보스룸(단독 보스룸) 진입 폐지 — 고블린 족장은 ① 태초의 섬 오픈 필드에서 자연스럽게 */")

# 2) 미니맵 보스룸 포탈 점 — ② 지하묘지만
rep("  if ((state.map === 'island' || state.map === 'catacomb') && portalPos) {\n    ctx.beginPath(); ctx.arc(mx(portalPos.x), mz(portalPos.z), 6.4 * kk + 1.4, 0, Math.PI * 2);",
    "  if (state.map === 'catacomb' && portalPos) {   /* v5.6.54 #92386: ①-보스룸 폐지 → ② 지하묘지 보스룸 포탈만 표시 */\n    ctx.beginPath(); ctx.arc(mx(portalPos.x), mz(portalPos.z), 6.4 * kk + 1.4, 0, Math.PI * 2);")

# 3) 월드맵 문구 — 보스룸 언급 제거
rep("  { n: 1, key: 'island', name: '태초의 섬', short: '태초의 섬', x: 0.186, y: 0.778, pos: 'south', open: true, sub: 'Lv.1~13 · 거점 8곳 + 보스룸' },",
    "  { n: 1, key: 'island', name: '태초의 섬', short: '태초의 섬', x: 0.186, y: 0.778, pos: 'south', open: true, sub: 'Lv.1~10 · 외곽 14~20 · 오픈 필드' },   /* v5.6.54 #92386: ①-보스룸 폐지 */")
rep("<div class=\"wm-foot\" id=\"wmFoot\">지역 핀을 눌러 이동하세요 · ① 태초의 섬은 구역·보스룸 선택</div>",
    "<div class=\"wm-foot\" id=\"wmFoot\">지역 핀을 눌러 이동하세요 · ① 태초의 섬은 구역 선택</div>")

# 4) zone 텔레포트 폐지
rep("  if (zoneId === 'boss_island') return switchMap('boss_island', { force: true });",
    "  if (zoneId === 'boss_island') return null;   /* v5.6.54 #92386: 구 ①-보스룸 폐지 — zone 선택·자동 이동 무시 */")

# 5) 보스 결정 '입장' 경로 — ② 보스룸만
rep("      if ((room === 'boss_island' || room === 'boss_catacomb') && state.map !== room && !mapSwitching) {",
    "      if (room === 'boss_catacomb' && state.map !== room && !mapSwitching) {   /* v5.6.54 #92386: ①-보스룸 폐지 → ② 모르가스의 왕좌만 */")

# 6) 보스 쿨타임 카드 — ①-보스룸 줄 제거
rep("    const rooms = [['boss_island', '🪓 대족장 카르툰', '① 태초의 섬 · 보스룸'], ['boss_catacomb', '👑 해골 군주 모르가스', '② 잿빛 지하묘지 · 왕좌']];",
    "    const rooms = [['boss_catacomb', '👑 해골 군주 모르가스', '② 잿빛 지하묘지 · 왕좌']];   /* v5.6.54 #92386: 구 ①-보스룸 폐지 */")

# 7) 던전 시트 보스 리스폰 줄 — ② 지하묘지만
rep("    for (const k of ['boss_catacomb', 'boss_island']) { const t = Number(ra[k]) || 0; const M = MAP_DEFS[k] || {}; if (t > now) out.push((k === 'boss_catacomb' ? '👑 모르가스' : '🪓 카르툰') + ' <b>' + v5632DungeonFmt((t - now) / 1000) + '</b>'",
    "    for (const k of ['boss_catacomb']) { const t = Number(ra[k]) || 0; const M = MAP_DEFS[k] || {}; if (t > now) out.push((k === 'boss_catacomb' ? '👑 모르가스' : '🪓 카르툰') + ' <b>' + v5632DungeonFmt((t - now) / 1000) + '</b>'")

open(IDX, 'w', encoding='utf-8').write(s)
print('BOSSROOM PATCH OK', len(s), 'bytes')
