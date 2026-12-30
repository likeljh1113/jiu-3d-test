#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.17 패치 — index.html (0 크레딧 · ?v=5617)
   ① 아지트 전면 리메이크 (고퀄 15평 이미지 무대 · 6인 상주 · 체력단련장 칩/날개)
   ② [편성] → 아지트 직결 (하단 슬림 편성 바 · [전투력순]/[등급순]/[상세 목록])
   ③ 결투 3종(리더·파티원·아이템) 개별 쿨타임 · 24h 실패 잠금 · Lv.5+/×1.5 하극상 차단 (배너 단계 포함)
   ④ 합성 시네마틱 스포일러 금지 + [재료 일괄 넣기] + [✓] 관계 형성 제외 (기본 ON)
   ⑤ 세이렌 3D 쌍단검 역수(reverse-grip) 그립
"""
import sys, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
changes = []

def rep(old, new, label='', count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n} :: {old[:140]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ═══════════════════════════ 0. 버전 문자열 ═══════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.16 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.17 · 태초의 섬</title>', 'title')
rep('<span class="hud-badge">3D · v5.6.16</span>', '<span class="hud-badge">3D · v5.6.17</span>', 'hud-badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.16</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.17</div>', 'sheet-kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.16 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.16 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.17 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.17 · ' + label);", 'doc-title')

# ═══════════════════════════ 1. 스크립트 include ═══════════════════════════
rep('<!-- v5.6.16: 3D 아지트+체력단련장 룸 (6종 GLB · 1~5등급 · 0 크레딧 · ?v=5616) -->\n<script src="assets/jiu3d_hideout_v5616.js?v=5616"></script>',
    '<!-- v5.6.17: 아지트 15평 고퀄 무대 이미지 + 6인 상주 + [편성] 직결 (0 크레딧 · ?v=5617) -->\n<script src="assets/jiu3d_hideout_v5617.js?v=5617"></script>', 'script-include')

# ═══════════════════════════ 2. CSS (v5617) ═══════════════════════════
CSS = r'''<!-- v5.6.17: 아지트 15평 고퀄 무대 · [편성]→아지트 슬림 바 · 결투 차단 배지 · 합성 스포일러 금지/관계 제외 (0 크레딧 · ?v=5617) -->
<style id="v5617Css">
/* ── ① 아지트 이미지 무대 + 6인 상주 도크 ── */
#agitRoom{background:#07080b;overflow:hidden}
.hr-stage{position:absolute;inset:0;z-index:0;overflow:hidden;background:#07080b}
.hr-stage-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 52%;display:block;user-select:none;-webkit-user-drag:none;transition:opacity .25s ease}
.hr-stage-shade{position:absolute;inset:0;pointer-events:none;background:
  linear-gradient(180deg,rgba(5,7,10,.78) 0%,rgba(5,7,10,0) 17%,rgba(5,7,10,0) 62%,rgba(5,7,10,.86) 100%),
  radial-gradient(120% 90% at 50% 46%,rgba(0,0,0,0) 55%,rgba(0,0,0,.5) 100%)}
.hr-wing{pointer-events:none;position:absolute;right:10px;top:56px;z-index:3;display:flex;flex-direction:column;align-items:flex-end;gap:1px;
  padding:6px 10px;border-radius:11px;border:1px solid rgba(95,224,138,.6);background:linear-gradient(180deg,rgba(6,20,14,.9),rgba(5,10,8,.82));
  box-shadow:0 8px 22px rgba(0,0,0,.5),0 0 18px -6px #5fe08a}
.hr-wing[hidden]{display:none}
.hr-wing i{font-style:normal;font-size:9.5px;font-weight:900;letter-spacing:.08em;color:#5fe08a}
.hr-wing b{font-family:Hahmlet,Pretendard,serif;font-size:13px;font-weight:800;color:#eaffe9}
.hr-wing span{font-size:9px;font-weight:700;color:#9fb0a6}
#agitRoomHud{position:relative;z-index:4}
.hr-bottom{position:relative;z-index:4;display:flex;flex-direction:column;gap:4px;min-width:0}
.hr-residents{display:flex;justify-content:center;align-items:flex-end;gap:6px;padding:0 10px;min-width:0;flex-wrap:nowrap;overflow:hidden}
#agitRoom[data-mode="party"] .hr-residents{display:none}
.hr-rcard{position:relative;display:flex;flex-direction:column;align-items:center;gap:1px;width:78px;flex:0 0 auto;pointer-events:auto;cursor:pointer;
  border-radius:10px;border:1px solid color-mix(in srgb,var(--gc,#cfd6e2) 55%,transparent);
  background:linear-gradient(180deg,rgba(8,12,16,.28) 0%,rgba(8,12,16,.82) 72%);box-shadow:0 6px 16px rgba(0,0,0,.42);overflow:hidden;
  -webkit-tap-highlight-color:transparent;transition:transform .14s ease,border-color .14s ease}
.hr-rcard:hover{transform:translateY(-2px);border-color:var(--gc,#ffe9a8)}
.hr-rc-img{position:relative;width:100%;height:84px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden;
  background:radial-gradient(80% 70% at 50% 88%,color-mix(in srgb,var(--gc,#cfd6e2) 26%,transparent),transparent 78%)}
.hr-rc-img img{height:100%;width:auto;max-width:100%;object-fit:contain;object-position:50% 100%;display:block;filter:drop-shadow(0 3px 6px rgba(0,0,0,.6))}
.hr-rc-fb{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Hahmlet,Pretendard,serif;font-size:26px;font-weight:800;color:var(--gc,#cfd6e2);opacity:.85}
.hr-rc-img img + .hr-rc-fb{z-index:-1}
.hr-rc-info{width:100%;padding:2px 4px 4px;display:flex;flex-direction:column;align-items:center;gap:0;text-align:center;line-height:1.12}
.hr-rc-info b{font-size:10px;font-weight:900;color:#f4eedb;max-width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-rc-info span{font-size:8.5px;font-weight:700;color:#a7b5ad;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.hr-rc-role{position:absolute;left:3px;top:3px;z-index:2;font-style:normal;font-size:8px;font-weight:900;color:#1a1405;background:linear-gradient(180deg,#ffe9a8,#c8a45c);border-radius:5px;padding:0 4px;line-height:1.5}
.hr-rcard.leader{border-color:rgba(255,210,90,.85)}

/* ── ② [편성] → 아지트 하단 슬림 편성 바 ── */
.hr-partybar{pointer-events:auto;margin:0 10px;padding:6px 8px;border-radius:13px;border:1px solid rgba(200,155,60,.55);
  background:linear-gradient(180deg,rgba(11,16,21,.94),rgba(6,9,13,.92));box-shadow:0 10px 26px rgba(0,0,0,.55);display:flex;flex-direction:column;gap:5px}
.hr-partybar[hidden]{display:none}
.hr-ps-head{display:flex;align-items:baseline;gap:8px;min-width:0}
.hr-ps-kick{font-size:10px;font-weight:900;letter-spacing:.08em;color:#8ff5d6;white-space:nowrap}
.hr-ps-hint{font-size:9.5px;font-weight:700;color:#9fb0a6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-ps-slots{display:flex;gap:6px;min-width:0}
.hr-ps-slot{flex:1 1 0;display:flex;align-items:center;gap:6px;min-width:0;padding:4px 7px;border-radius:9px;border:1px solid rgba(200,155,60,.3);border-left:3px solid var(--gc,#c89b3c);background:rgba(9,13,18,.85)}
.hr-ps-slot.empty{border-left-color:#55606a;opacity:.86}
.hr-ps-no{width:19px;height:19px;flex:0 0 auto;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:900;color:#0b0e13;background:var(--gc,#c89b3c)}
.hr-ps-info{display:flex;flex-direction:column;min-width:0;line-height:1.15}
.hr-ps-info b{font-size:11.5px;font-weight:900;color:#fff3c4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-ps-info span{font-size:9.5px;font-weight:700;color:#a7b5ad;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-ps-btns{display:flex;gap:5px;flex-wrap:wrap}
.hr-ps-btn{min-height:30px;padding:0 11px;border-radius:9px;border:1px solid rgba(200,155,60,.55);background:rgba(15,20,24,.9);color:#e8dcc0;font:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}
.hr-ps-btn:hover{border-color:#f2ce6e;color:#fff3c4}
.hr-ps-btn.gold{border-color:#f2ce6e;background:linear-gradient(180deg,#5a4418,#2f2410);color:#ffe9a8}
.hr-ps-note{font-size:9.5px;font-weight:700;color:#ffb9a8}

/* ── ③ 결투 하극상 차단 사유 배지 ── */
.dv-block{margin:6px 0 2px;padding:5px 9px;border-radius:9px;border:1px solid rgba(255,120,110,.62);background:linear-gradient(180deg,rgba(60,12,14,.85),rgba(24,8,10,.85));
  color:#ffb9a8;font-size:11px;font-weight:900;text-align:center;letter-spacing:.01em;box-shadow:0 0 16px -6px #ff5a4d}
.dv-rules{margin:5px 0 0;font-size:10px;font-weight:700;color:#9fb0a6;text-align:center}
.duel-btn[disabled]{opacity:.42;cursor:default;filter:grayscale(.4)}
.ap-block{margin-top:3px;padding:2px 7px;border-radius:7px;border:1px solid rgba(255,120,110,.55);background:rgba(40,10,12,.8);color:#ffb9a8;font-size:10px;font-weight:900;line-height:1.25}
.ap-block[hidden]{display:none}
.ap-btn.duel[disabled]{opacity:.45;cursor:default;filter:grayscale(.5)}

/* ── ④ 합성 스포일러 금지 + 재료 일괄 넣기 + 관계 형성 제외 체크 ── */
#fusionCine.fc-spoiler .fc-head b{color:#e8dcc0 !important;letter-spacing:.34em;text-shadow:0 2px 6px #000,0 0 12px rgba(232,220,192,.35);animation:fcSpoilPulse 1.1s ease-in-out infinite}
#fusionCine.fc-spoiler .fc-head span{display:none !important}
#fusionCine.fc-spoiler .fc-head::after{content:'';display:block;width:64px;height:2px;margin:5px auto 0;border-radius:2px;background:linear-gradient(90deg,transparent,rgba(232,220,192,.75),transparent);animation:fcSpoilBar 1.2s ease-in-out infinite}
@keyframes fcSpoilPulse{0%,100%{opacity:.62}50%{opacity:1}}
@keyframes fcSpoilBar{0%,100%{transform:scaleX(.35);opacity:.4}50%{transform:scaleX(1);opacity:.95}}
.v56-btn.relchk.on{border-color:#8ff5d6;background:linear-gradient(180deg,rgba(20,60,48,.9),rgba(8,22,18,.9));color:#bffbe6}
.v56-btn.relchk{white-space:nowrap}
#synthRelConfirm{position:fixed;inset:0;z-index:88;display:flex;align-items:center;justify-content:center;background:rgba(4,6,10,.78);padding:14px}
#synthRelConfirm[hidden]{display:none}

/* ── ⑤ 모바일 축소 (900×432 폴드8 접은 화면 등) ── */
@media (max-width:960px),(max-height:520px){
  .hr-wing{top:42px;right:6px;padding:4px 7px}
  .hr-wing b{font-size:11px}.hr-wing span{display:none}
  .hr-bottom{gap:2px}
  .hr-residents{gap:4px;padding:0 6px}
  .hr-rcard{width:58px}
  .hr-rc-img{height:56px}
  .hr-rc-info b{font-size:8.5px}.hr-rc-info span{font-size:7.5px}
  .hr-partybar{margin:0 6px;padding:4px 6px;gap:3px}
  .hr-ps-hint{display:none}
  .hr-ps-info b{font-size:10px}.hr-ps-info span{font-size:8px}
  .hr-ps-btn{min-height:26px;padding:0 8px;font-size:10px}
}
</style>
'''
rep('<!-- v5.6.16: 통합 영웅 프로필 카드 모달', CSS + '\n<!-- v5.6.16: 통합 영웅 프로필 카드 모달', 'css-insert')

# ═══════════════════════════ 3. 아지트 HTML ═══════════════════════════
OLD_AGIT = '''<!-- v5.6.16: 3D 아지트 + 체력단련장 룸 (실제 3D 씬 · 상단 슬림 HUD · [사냥터 복귀] · [등급/분양]) -->
<div id="agitRoom" hidden role="dialog" aria-modal="true" aria-label="3D 아지트">
  <div id="agitRoomHud">
    <div class="hr-top">
      <button id="agitReturn" class="hr-btn gold" type="button" aria-label="사냥터로 복귀">← 사냥터 복귀</button>
      <div class="hr-title" id="agitRoomTitle"></div>
      <div class="hr-chips" id="agitRoomChips"></div>
      <button id="agitTierBtn" class="hr-btn" type="button" aria-label="아지트 등급 · 분양">등급 / 분양</button>
    </div>
  </div>
  <div class="hr-gymlock" id="agitGymLock" hidden></div>
  <div class="hr-panel" id="agitRoomPanel" hidden></div>
  <div class="hr-foot" id="agitRoomFoot"></div>
</div>'''
NEW_AGIT = '''<!-- v5.6.17: 아지트 15평 고퀄 무대 (합격 컨셉 hideout_15p_stage.webp) + 6인 상주 도크 + [편성] 직결 슬림 바 -->
<div id="agitRoom" hidden role="dialog" aria-modal="true" aria-label="아지트" data-mode="home">
  <div class="hr-stage" id="agitStage" data-tier="1">
    <img class="hr-stage-img" id="agitStageImg" alt="" draggable="false" src="assets/hideout/hideout_15p_stage.webp?v=5617">
    <div class="hr-stage-shade" aria-hidden="true"></div>
  </div>
  <div id="agitRoomHud">
    <div class="hr-top">
      <button id="agitReturn" class="hr-btn gold" type="button" aria-label="사냥터로 복귀">← 사냥터 복귀</button>
      <div class="hr-title" id="agitRoomTitle"></div>
      <div class="hr-chips" id="agitRoomChips"></div>
      <button id="agitTierBtn" class="hr-btn" type="button" aria-label="아지트 등급 · 분양">등급 / 분양</button>
    </div>
  </div>
  <div class="hr-wing" id="agitWingBadge" hidden></div>
  <div class="hr-panel" id="agitRoomPanel" hidden></div>
  <div class="hr-bottom">
    <div class="hr-residents" id="agitResidents"></div>
    <div class="hr-partybar" id="agitPartyBar" hidden></div>
    <div class="hr-foot" id="agitRoomFoot"></div>
  </div>
  <div class="hr-gymlock" id="agitGymLock" hidden style="display:none"></div>
</div>'''
rep(OLD_AGIT, NEW_AGIT, 'agit-html')

# ═══════════════════════════ 4. 어필 바 차단 배지 + 합성 관계 확인 모달 HTML ═══════════════════════════
rep('''  <div class="ap-mid"><div class="ap-head" id="apHead"></div><div class="ap-line" id="apLine"></div></div>
  <div class="ap-btns"><button class="ap-btn duel" id="apDuel" type="button" hidden></button><button class="ap-btn yes" id="apYes" type="button"></button><button class="ap-btn" id="apNo" type="button"></button></div>''',
    '''  <div class="ap-mid"><div class="ap-head" id="apHead"></div><div class="ap-line" id="apLine"></div><div class="ap-block" id="apBlock" hidden></div></div>
  <div class="ap-btns"><button class="ap-btn duel" id="apDuel" type="button" hidden></button><button class="ap-btn yes" id="apYes" type="button"></button><button class="ap-btn" id="apNo" type="button"></button></div>''', 'appeal-html')

rep('''<script src="assets/three.min.js"></script>''',
    '''<!-- v5.6.17: [재료 일괄 넣기] 관계 형성 영웅 포함 확인 팝업 (체크 해제 시 1회) -->
<div id="synthRelConfirm" hidden role="dialog" aria-modal="true" aria-label="관계 형성 영웅 포함 확인">
  <div class="sw-box">
    <div class="sw-kick">재료 일괄 넣기 확인</div>
    <div class="sw-text" id="synthRelConfirmText"></div>
    <div class="sw-btns">
      <button id="btnSynthRelOk" class="v56-btn gold" type="button">포함해서 넣기</button>
      <button id="btnSynthRelCancel" class="v56-btn" type="button">취소</button>
    </div>
  </div>
</div>
<script src="assets/three.min.js"></script>''', 'rel-confirm-html')

# ═══════════════════════════ 5. save 기본값 (결투 개별 쿨타임 · 실패 잠금) ═══════════════════════════
rep('''  /* v5.6.2 (#57362): 결투 이벤트 쿨타임 · 패배자 휴식 절대시각 (구세이브 자동 기본값) */
  if (!Number.isFinite(s.duelNextEventAt)) s.duelNextEventAt = 0;
  if (!s.duelRest || typeof s.duelRest !== 'object' || Array.isArray(s.duelRest)) s.duelRest = {};''',
    '''  /* v5.6.2 (#57362): 결투 이벤트 쿨타임 · 패배자 휴식 절대시각 (구세이브 자동 기본값) */
  if (!Number.isFinite(s.duelNextEventAt)) s.duelNextEventAt = 0;
  if (!s.duelRest || typeof s.duelRest !== 'object' || Array.isArray(s.duelRest)) s.duelRest = {};
  /* v5.6.17 (#58000 · #66240 · #66368): 결투 3종 개별 쿨타임 · 리더/파티원 실패 24h 잠금 (새 localStorage 키 0 · 구세이브 자동 기본값) */
  if (!s.duelKindCd || typeof s.duelKindCd !== 'object' || Array.isArray(s.duelKindCd)) s.duelKindCd = {};
  for (const _dk of ['leader', 'party', 'item']) if (!Number.isFinite(s.duelKindCd[_dk])) s.duelKindCd[_dk] = 0;
  if (!s.duelFailLock || typeof s.duelFailLock !== 'object' || Array.isArray(s.duelFailLock)) s.duelFailLock = {};
  for (const _dk2 of ['leader', 'party']) if (!s.duelFailLock[_dk2] || typeof s.duelFailLock[_dk2] !== 'object' || Array.isArray(s.duelFailLock[_dk2])) s.duelFailLock[_dk2] = {};''', 'duel-save-defaults')

open(P, 'w', encoding='utf-8').write(s)
print('OK part1 changes:', len(changes), changes)
