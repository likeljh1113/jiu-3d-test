#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 패치 E — #70292 · #70300 · #70306 하단 도크 «AUTO · 물약 · 아지트» 3개 순수 아이콘 버튼으로 초슬림화
   · 스피커(#btnBgm) · 절전(#btnLite) · 설정(#btnSettings) 은 기능 삭제 0 — 상단 요약 칩(#hudChip) 끝 미니멀 quick bar 로 이동"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[E:{label}] expected {n}, got {c} :: {old[:120]!r}'
    s = s.replace(old, new)
    log.append((label or old[:30], n))


# ── 1. 하단 도크 — 3개 순수 아이콘 버튼 (AUTO · 물약 · 아지트) ─────────
OLD_DOCK = """<div class="dock" id="dock">
  <div class="dock-inner mini" role="toolbar" aria-label="JIU ONLINE 3D 게임 조작">
    <button class="btn icon" id="btnBgm" type="button" aria-pressed="true" aria-label="BGM 소리 켜기 끄기">🔊</button>
    <button class="btn icon" id="btnLite" type="button" aria-pressed="false" aria-label="절전 모드 (파티클·해상도 경량화)" title="절전 모드 — 파티클·해상도 경량화">🌙</button>
    <button class="btn icon" id="btnSettings" type="button" aria-label="설정 · 데이터 관리" title="설정 · 데이터 관리 (새 게임 초기화)">⚙</button>
    <button class="btn auto-mode" id="btnAuto" type="button" data-mode="leader" aria-pressed="true"
        aria-label="AUTO 3단 순환 — AUTO ON · 리더 점사 (단축키 Space)"
        title="AUTO 3단 순환 — 리더 점사 · 각자 사냥 · OFF (Space)">
  <span class="auto-ic" id="autoIc" aria-hidden="true"></span>
  <b id="autoText">AUTO ON · 리더 점사</b>
  <span class="kbd" aria-hidden="true">Space</span>
</button>
    <!-- v5.6: 하단 중앙 메달리온 3종 — 물약(오토 4종) · 장비(원형 휠) · 아지트(여관방·수련·분양) -->
    <button class="medal-orb" id="btnPot" type="button" aria-label="오토 물약 (빨·주·맑·초록)" title="오토 물약 — 빨·주·맑·초록 AUTO ON/OFF · 지휘 % 연동">
      <span class="mo-ic" id="btnPotIc" aria-hidden="true"></span>
      <b>물약</b>
    </button>
    <!-- v5.6.26 (#70271): 하단 [장비] 버튼 삭제 — 장비 진입은 ① 필드 3D 아군 캐릭터 탭 ② 좌상단 미니 상태창 초상화/이름 탭 -->
    <button class="medal-orb agit-orb" id="btnAgit" type="button" aria-label="아지트 열기" title="아지트 — 여관방 · 훈련장 · 자율 수련 · 분양">
      <span class="agit-orb-ic" id="btnAgitIc" aria-hidden="true"></span>
      <b>아지트</b>
    </button>
  </div>
</div>"""

NEW_DOCK = """<div class="dock" id="dock">
  <!-- v5.6.26 (#70292 · #70300 · #70306): 하단 도크 = AUTO · 물약 · 아지트 딱 3개 순수 아이콘 버튼 (텍스트 라벨 제거 · aria-label/title 유지)
       스피커 · 절전 · 설정은 상단 요약 칩(#hudChip) 끝 quick bar 로 이동 (기능 100% 유지) · 장비 진입은 ① 필드 3D 아군 탭 ② 미니 상태창 초상화/이름 탭 -->
  <div class="dock-inner mini dock3" role="toolbar" aria-label="JIU ONLINE 3D 게임 조작">
    <button class="btn icon auto-mode dk3" id="btnAuto" type="button" data-mode="leader" aria-pressed="true"
        aria-label="AUTO 3단 순환 — AUTO ON · 리더 점사 (단축키 Space)"
        title="AUTO 3단 순환 — 리더 점사 · 각자 사냥 · OFF (Space)">
      <span class="auto-ic" id="autoIc" aria-hidden="true"></span>
      <b id="autoText" class="sr-only">AUTO ON · 리더 점사</b>
    </button>
    <button class="medal-orb dk3" id="btnPot" type="button" aria-label="오토 물약 (빨·주·맑·초록)" title="오토 물약 — 빨·주·맑·초록 AUTO ON/OFF · 지휘 % 연동">
      <span class="mo-ic" id="btnPotIc" aria-hidden="true"></span>
      <b class="sr-only">물약</b>
    </button>
    <button class="medal-orb agit-orb dk3" id="btnAgit" type="button" aria-label="아지트 열기" title="아지트 — 여관방 · 훈련장 · 자율 수련 · 분양">
      <span class="agit-orb-ic" id="btnAgitIc" aria-hidden="true"></span>
      <b class="sr-only">아지트</b>
    </button>
  </div>
</div>"""
rep(OLD_DOCK, NEW_DOCK, 1, 'dock3')

# ── 2. 상단 요약 칩 끝 — quick bar (스피커 · 절전 · 설정 그대로 이동) ──
rep("""    <span class="hc"><i>편성</i><b id="hudParty">1/2</b></span>
  </div>
  <!-- v5.6.18: 2650 최종 확정""",
"""    <span class="hc"><i>편성</i><b id="hudParty">1/2</b></span>
    <!-- v5.6.26 (#70300): 스피커 · 절전 · 설정 — 하단 도크에서 이동 (기능 100% 유지) -->
    <span class="hud-quick" id="hudQuick" role="group" aria-label="소리 · 절전 · 설정">
      <button class="btn icon hq" id="btnBgm" type="button" aria-pressed="true" aria-label="BGM 소리 켜기 끄기" title="BGM 소리 켜기/끄기">🔊</button>
      <button class="btn icon hq" id="btnLite" type="button" aria-pressed="false" aria-label="절전 모드 (파티클·해상도 경량화)" title="절전 모드 — 파티클·해상도 경량화">🌙</button>
      <button class="btn icon hq" id="btnSettings" type="button" aria-label="설정 · 데이터 관리" title="설정 · 데이터 관리 (새 게임 초기화)">⚙</button>
    </span>
  </div>
  <!-- v5.6.18: 2650 최종 확정""", 1, 'hudQuick')

# ── 3. v5626Css 에 dock3 · hud-quick 스타일 추가 ──
CSS_ADD = """/* ── #70292 · #70300 · #70306: 하단 도크 3개 순수 아이콘 (AUTO · 물약 · 아지트) + 상단 quick bar ── */
.sr-only{position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0,0,0,0)!important;white-space:nowrap!important;border:0!important}
#dock .dock-inner.dock3{flex-direction:row;align-items:center;justify-content:center;width:max-content;max-width:calc(100vw - 20px);margin:0 auto;padding:7px 12px;border-radius:999px;gap:14px}
#dock .dock-inner.dock3 .dk3{position:relative;width:54px;height:54px;min-width:54px;min-height:54px;border-radius:50%;padding:0;display:inline-flex;align-items:center;justify-content:center;gap:0;flex:0 0 auto}
#dock .dock-inner.dock3 #btnAuto.dk3{width:64px;border-radius:34px}
#dock .dock-inner.dock3 #btnAuto .auto-ic,#dock .dock-inner.dock3 #btnAuto .auto-ic svg{width:26px;height:26px}
#dock .dock-inner.dock3 .medal-orb .mo-ic,#dock .dock-inner.dock3 .agit-orb .agit-orb-ic,#dock .dock-inner.dock3 .agit-orb-ic{width:28px;height:28px}
#dock .dock-inner.dock3 #btnAuto[data-mode="leader"]{border-color:rgba(242,206,110,.86);box-shadow:0 0 0 1px rgba(242,206,110,.28),0 0 16px -4px rgba(242,206,110,.75)}
#dock .dock-inner.dock3 #btnAuto[data-mode="free"]{border-color:rgba(110,235,215,.86);box-shadow:0 0 0 1px rgba(110,235,215,.28),0 0 16px -4px rgba(110,235,215,.75)}
#dock .dock-inner.dock3 #btnAuto[data-mode="off"]{border-color:rgba(140,152,160,.55);opacity:.72;box-shadow:none}
#dock .dock-inner.dock3 #btnAuto[data-mode="off"] .auto-ic{filter:grayscale(1);opacity:.75}
#dock .dock-inner.dock3 #btnPot.on{border-color:#ffe9a8;box-shadow:0 0 0 1px rgba(255,233,168,.35),0 0 16px -4px rgba(242,206,110,.8)}
#dock .dock-inner.dock3 #btnAgit{border-color:rgba(200,155,60,.5)}
@media (max-height:480px){#dock .dock-inner.dock3{padding:4px 10px;gap:10px}#dock .dock-inner.dock3 .dk3{width:44px;height:44px;min-width:44px;min-height:44px}#dock .dock-inner.dock3 #btnAuto.dk3{width:54px}#dock .dock-inner.dock3 #btnAuto .auto-ic,#dock .dock-inner.dock3 #btnAuto .auto-ic svg{width:21px;height:21px}#dock .dock-inner.dock3 .medal-orb .mo-ic,#dock .dock-inner.dock3 .agit-orb .agit-orb-ic,#dock .dock-inner.dock3 .agit-orb-ic{width:22px;height:22px}}
.hud-quick{display:inline-flex;align-items:center;gap:3px;margin-left:2px;padding-left:5px;border-left:1px solid rgba(200,155,60,.28)}
.hud-quick .btn.icon.hq{width:22px;height:22px;min-width:22px;min-height:22px;padding:0;border-radius:6px;font-size:11px;line-height:1;background:rgba(15,20,22,.72);border-color:rgba(200,155,60,.32)}
.hud-quick .btn.icon.hq[aria-pressed="false"]{opacity:.55}
@media (max-height:480px){.hud-quick .btn.icon.hq{width:19px;height:19px;min-width:19px;min-height:19px;font-size:10px}}
"""
rep("/* ── #70146-2: 좌상단 미니 상태창 z-index 보강", CSS_ADD + "/* ── #70146-2: 좌상단 미니 상태창 z-index 보강", 1, 'dock3-css')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))
for x in log: print('  ', x)
