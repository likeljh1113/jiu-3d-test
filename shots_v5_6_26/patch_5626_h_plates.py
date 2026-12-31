#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 패치 H — #70386 이름표·HP바 아래 처짐 수정(#tr 표/맵바 회피로 인한 하강 제거) · #70398 중앙 맵 선택 바 제거"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[H:{label}] expected {n}, got {c} :: {old[:120]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ── 1. [#70398] 화면 중앙 가로지르는 맵 선택 바(#mapSwitch) 제거 — 월드맵([지도])으로 100% 유지 ──
rep("""  <div class="map-switch" id="mapSwitch" role="tablist" aria-label="사냥터 전환">""",
    """  <!-- v5.6.26 (#70398): 중앙 맵 선택 바 제거 — 맵 이동·텔레포트는 우상단 미니맵 [지도](worldMap) 로 100% 유지 -->
  <div class="map-switch" id="mapSwitch" role="tablist" aria-label="사냥터 전환" hidden style="display:none!important">""", 1, 'mapswitch-hidden')

# ── 2. [#70386] 이름표 아래 처짐 수정 — HUD 회피는 «위로»만, 앵커(머리 위) 아래로는 절대 내리지 않는다 ──
rep("""    // v4.9: HUD 영역과 겹치면 그 아래로 (항상 화면에 보이도록)
    for (let pass = 0; pass < 3; pass++) {
      let hrHit = null;
      for (const hr of hudRects) {
        if (x + cw > hr.x0 && x - cw < hr.x1 && y > hr.y0 && y - ch < hr.y1) { hrHit = hr; break; }
      }
      if (!hrHit) break;
      y = hrHit.y1 + ch + 4;
    }""",
"""    /* v5.6.26 (#70386): HUD 영역과 겹치면 «위»로(hr.y0 위) — 아래로 밀지 않는다 (구 hudRects 의 #tr 은 중앙 맵 바까지 포함해 이름표를 캐릭터 발밑으로 처지게 했다) */
    for (let pass = 0; pass < 3; pass++) {
      let hrHit = null;
      for (const hr of hudRects) {
        if (x + cw > hr.x0 && x - cw < hr.x1 && y > hr.y0 && y - ch < hr.y1) { hrHit = hr; break; }
      }
      if (!hrHit) break;
      y = hrHit.y0 - 2;
    }""", 1, 'plates-hud-up-1')

rep("""    // v4.9: 겹침 사다리(위로 이동) 뒤에도 HUD 영역과 겹치면 HUD 아래로 밀어내고, 다른 이름표와 겹치면 아래로 더 내림 (항상 HUD·다른 이름표 밖)
    for (let pass = 0; pass < 4; pass++) {
      let hrHit = null;
      for (const hr of hudRects) {
        if (x + cw > hr.x0 && x - cw < hr.x1 && y > hr.y0 && y - ch < hr.y1) { hrHit = hr; break; }
      }
      if (!hrHit) break;
      y = hrHit.y1 + ch + 4;
      for (let k = 0; k < 10; k++) { if (!hitAt(x, y)) break; y += ch + 3; }
    }
    y = Math.min(y, H - 4);""",
"""    /* v5.6.26 (#70386): HUD 회피를 «아래로 밀기» 대신 위로 빼고(nudge up), 마지막에 머리 위 앵커(it.py)보다 아래로는 절대 내려가지 않도록 클램프 —
       타겟 몹·아군 모두 이름표+HP바가 정확히 머리 바로 위에 붙는다 (발밑 처짐 0) */
    for (let pass = 0; pass < 4; pass++) {
      let hrHit = null;
      for (const hr of hudRects) {
        if (x + cw > hr.x0 && x - cw < hr.x1 && y > hr.y0 && y - ch < hr.y1) { hrHit = hr; break; }
      }
      if (!hrHit) break;
      y = hrHit.y0 - 2;
    }
    /* 앵커(머리 위 it.py) 보다 아래로는 절대 내리지 않는다 — 겹침 분리도 위로만 */
    if (y > it.py + 2) y = it.py + 2;
    if (y - ch < 4) y = 4 + ch;
    y = Math.min(y, it.py + 2, H - 4);""", 1, 'plates-hud-up-2')

# hudRects — #tr(우측 미니맵+아이콘) 대신 실제 우상단 패널만 좁게 회피 (맵 바 제거 + 안전)
rep("""    for (const sel of ['#hudChip', '#tr']) {   // v5.6.2: 슬림 상단 칩(#hudChip) 기준 회피 박스""",
    """    for (const sel of ['#hudChip', '#minimapWrap', '.tr-icons']) {   // v5.6.26 (#70386): #tr 컨테이너(폭 넓음) 대신 실제 패널만 — 중앙 전투 화면 침범 0""", 1, 'hudRects-selectors')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
