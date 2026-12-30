#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.16 패치 — index.html (0 크레딧 · ?v=5616)
   ① [아지트] → 3D 아지트 룸 전환 + 6종 GLB(가구 3 + 체력단련장 3) + 1~5등급 규칙/분양
   ② ②-1 예배당 등 장애물 우회 A* 길찾기 AI (catacomb 포함 · 0.55초 stuck 재탐색)
   ③ [편성] · [원정] 원탭 자동 편성 [전투력순] · [등급순] 2버튼
   ④ 통합 영웅 프로필 카드 (소환 결과 카드 탭 · [동료] 상세) — 고유 15인 개인 스토리
   ⑤ 5×2 소환 카드 · 로스터 카드 영웅 등급 색 빨강(#ff4d57) 교정 (+전설 #c07cff · 히든 #ffd25a)
   ⑥ [일괄 합성] 종료 시 최고 등급 결과 1회 대표 시네마틱 + TEST 칩 가시성
"""
import sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
orig_len = len(s)
changes = []

def rep(old, new, count=1, label=''):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ═══════════════════════════ 1. 버전 문자열 ═══════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.15 · 태초의 섬</title>',
    '<title>《JIU ONLINE》 3D · v5.6.16 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.15</span>',
    '<span class="hud-badge">3D · v5.6.16</span>', 1, 'hud-badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.15</div>',
    '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.16</div>', 1, 'sheet-kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.15 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.15 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.16 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.16 · ' + label);", 1, 'doc-title')

# ═══════════════════════════ 2. 스크립트 include ═══════════════════════════
rep('<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>',
    '<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>\n'
    '<!-- v5.6.16: 3D 아지트+체력단련장 룸 (6종 GLB · 1~5등급 · 0 크레딧 · ?v=5616) -->\n'
    '<script src="assets/jiu3d_hideout_v5616.js?v=5616"></script>', 1, 'script-include')

# ═══════════════════════════ 3. CSS (v5616) ═══════════════════════════
CSS = r'''<!-- v5.6.16: 3D 아지트 룸 · 통합 영웅 프로필 카드 · 자동 편성 2버튼 · 등급 색 교정 · TEST 칩 가시성 (0 크레딧 · ?v=5616) -->
<style id="v5616Css">
/* ── ① 등급 색 공식 교정 — 영웅 #ff4d57(빨강) · 전설 #c07cff(보라) · 히든 #ffd25a(금) ── */
#pullResult .card.pc{cursor:pointer}
#pullResult .card.pc[data-grade="epic"]{--pc:#ff4d57;box-shadow:0 0 24px -2px #ff4d57,inset 0 0 0 1px rgba(255,130,140,.38)}
#pullResult .card.pc[data-grade="legend"]{--pc:#c07cff;box-shadow:0 0 26px -1px #c07cff,0 0 46px -14px #e2c8ff,inset 0 0 0 1px rgba(205,165,255,.48)}
#pullResult .card.pc[data-grade="hidden"]{--pc:#ffd25a;border-color:#ffd25a;box-shadow:0 0 24px -2px #ffd25a,0 0 40px -8px #ffe9a3,inset 0 0 0 1px rgba(255,235,190,.5)}
#pullResult .card.pc[data-grade="legend"] .pc-badge{background:linear-gradient(180deg,#e6d0ff,#c07cff);color:#170d24}
#pullResult .card.pc[data-grade="hidden"] .pc-badge{background:linear-gradient(180deg,#fff3c4,#ffd25a);color:#2a1f05}
#pullResult .card.pc[data-grade="epic"] .pc-badge{color:#1a0507}
.rcard[data-grade="epic"]{--pc:#ff4d57;box-shadow:0 0 17px -3px #ff4d57,inset 0 0 0 1px rgba(255,130,140,.38)}
.rcard[data-grade="legend"]{--pc:#c07cff;box-shadow:0 0 18px -2px #c07cff,0 0 32px -12px #e2c8ff,inset 0 0 0 1px rgba(205,165,255,.48)}
.rcard[data-grade="hidden"]{--pc:#ffd25a;border-color:#ffd25a;box-shadow:0 0 18px -2px #ffd25a,0 0 30px -8px #ffe9a3,inset 0 0 0 1px rgba(255,232,163,.5)}

/* ── ② 3D 아지트 룸 오버레이 (메인 캔버스에 3D 룸을 렌더 · HUD만 DOM) ── */
body.agit-room-on .hud,body.agit-room-on .tr,body.agit-room-on .dock,body.agit-room-on #plates,body.agit-room-on #floaters,
body.agit-room-on #tags,body.agit-room-on #speechLayer,body.agit-room-on #btnBossExit,body.agit-room-on #portalTag,
body.agit-room-on #appealBar,body.agit-room-on #banner{visibility:hidden !important}
#agitRoom{position:fixed;inset:0;z-index:40;pointer-events:none;display:flex;flex-direction:column;justify-content:space-between}
#agitRoom[hidden]{display:none}
#agitRoomHud{display:flex;flex-direction:column;gap:4px;min-width:0}
.hr-top{pointer-events:auto;display:flex;align-items:center;gap:7px;margin:calc(env(safe-area-inset-top,0px) + 8px) 10px 0 10px;padding:5px 8px;border-radius:12px;
  background:linear-gradient(180deg,rgba(9,13,17,.90),rgba(6,9,12,.78));border:1px solid rgba(200,155,60,.42);box-shadow:0 6px 22px rgba(0,0,0,.5);min-width:0}
.hr-btn{min-height:34px;padding:0 12px;border-radius:9px;border:1px solid rgba(200,155,60,.6);background:rgba(15,20,24,.86);color:#e8dcc0;font:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap;flex:0 0 auto;-webkit-tap-highlight-color:transparent}
.hr-btn:hover{border-color:#f2ce6e;color:#fff3c4}
.hr-btn.gold{border-color:#f2ce6e;background:linear-gradient(180deg,#5a4418,#2f2410);color:#ffe9a8}
.hr-title{display:flex;align-items:center;gap:6px;min-width:0;flex:1 1 auto;overflow:hidden;white-space:nowrap}
.hr-grade{display:inline-flex;align-items:center;padding:2px 7px;border-radius:6px;font-size:10.5px;font-weight:900;letter-spacing:.02em;color:#0b0e13;background:var(--gc,#cfd6e2);box-shadow:0 0 10px -3px var(--gc,#cfd6e2);white-space:nowrap}
.hr-rtitle{font-family:Hahmlet,Pretendard,serif;font-size:14.5px;font-weight:800;color:#fff3c4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-rp{font-size:10.5px;font-weight:800;color:#9fb0a6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-chips{display:flex;align-items:center;gap:5px;flex:0 0 auto;min-width:0;overflow:hidden}
.hr-chip{display:inline-flex;align-items:center;gap:4px;padding:3px 8px;border-radius:999px;border:1px solid rgba(200,155,60,.34);background:rgba(8,12,16,.82);font-size:10px;font-weight:800;color:#d9d2bd;white-space:nowrap}
.hr-chip i{font-style:normal;font-weight:800;color:#8fa39a;font-size:9.5px}
.hr-chip b{color:#ffe9a8;font-weight:900}
.hr-chip.buff b{color:#8ff5d6}
.hr-chip.train.on b{color:#8ff5d6}
.hr-chip.train.off b{color:#ff9a8a}
.hr-gymlock{pointer-events:none;position:absolute;right:7%;top:47%;width:min(29vw,300px);padding:10px 12px;border-radius:12px;
  border:1px dashed rgba(200,155,60,.55);background:rgba(6,9,12,.78);display:flex;flex-direction:column;align-items:center;gap:3px;text-align:center;box-shadow:0 8px 26px rgba(0,0,0,.5)}
.hr-gymlock[hidden]{display:none}
.hr-gymlock b{font-family:Hahmlet,Pretendard,serif;font-size:15px;color:#ffe9a8}
.hr-gymlock span{font-size:11px;font-weight:800;color:#ffb9a8}
.hr-gymlock em{font-style:normal;font-size:10px;color:#9fb0a6}
.hr-panel{pointer-events:auto;position:absolute;left:50%;top:52px;transform:translateX(-50%);width:min(94vw,820px);max-height:calc(100vh - 100px);overflow-y:auto;
  padding:9px 11px;border-radius:14px;border:1px solid rgba(200,155,60,.55);background:linear-gradient(180deg,rgba(10,15,20,.97),rgba(6,9,13,.96));box-shadow:0 14px 40px rgba(0,0,0,.65)}
.hr-panel[hidden]{display:none}
.hr-phead{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}
.hr-pkick{display:block;font-size:9.5px;font-weight:900;letter-spacing:.14em;color:#8ff5d6}
.hr-ptitle{font-family:Hahmlet,Pretendard,serif;font-size:15px;color:#f2ce6e}
.hr-plumen{margin-left:auto;font-size:11px;color:#cbbf9f}
.hr-plumen b{color:#ffe9a8;font-weight:900}
.hr-pclose{min-height:28px;padding:0 10px;border-radius:8px;border:1px solid rgba(200,155,60,.45);background:rgba(15,20,24,.86);color:#e8dcc0;font:inherit;font-size:11px;font-weight:800;cursor:pointer}
.hr-tlist{display:flex;flex-direction:column;gap:4px}
.hr-trow{display:flex;align-items:center;gap:8px;padding:5px 7px;border-radius:9px;border:1px solid rgba(200,155,60,.22);border-left:3px solid var(--gc,#c89b3c);background:rgba(10,15,20,.85)}
.hr-trow.on{background:linear-gradient(90deg,rgba(90,68,24,.5),rgba(10,15,20,.85));border-color:rgba(242,206,110,.55)}
.hr-trow.owned{opacity:.82}
.hr-tno{width:20px;height:20px;flex:0 0 auto;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:10.5px;font-weight:900;color:#0b0e13;background:var(--gc,#c89b3c)}
.hr-tmain{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}
.hr-tname{font-size:11.5px;font-weight:900;color:#f3ead4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-tname i{font-style:normal;color:#8ff5d6;font-weight:800;font-size:10px}
.hr-tbuff{font-size:10px;font-weight:700;color:#bfd3c6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-tdesc{font-size:9.5px;color:#8fa39a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hr-tright{display:flex;align-items:center;gap:5px;flex:0 0 auto}
.hr-tprice{font-size:10px;font-weight:800;color:#ffe9a8;white-space:nowrap}
.hr-st{font-size:9.5px;font-weight:900;padding:2px 6px;border-radius:6px;border:1px solid rgba(200,155,60,.35);white-space:nowrap}
.hr-st.on{color:#12100a;background:linear-gradient(180deg,#ffe9a8,#c8a45c)}
.hr-st.ok{color:#8ff5d6;border-color:rgba(143,245,214,.4)}
.hr-st.next{color:#ffe9a8;border-color:rgba(242,206,110,.6)}
.hr-st.lock{color:#8fa39a}
.hr-buy{min-height:28px;padding:0 9px;border-radius:8px;border:1px solid rgba(200,155,60,.5);background:rgba(15,20,24,.86);color:#e8dcc0;font:inherit;font-size:10px;font-weight:900;cursor:pointer;white-space:nowrap}
.hr-buy.gold{border-color:#f2ce6e;background:linear-gradient(180deg,#5a4418,#2f2410);color:#ffe9a8}
.hr-buy[disabled]{opacity:.45;cursor:default}
.hr-pnote{margin-top:6px;font-size:10px;color:#8fa39a;line-height:1.4}
.hr-foot{pointer-events:none;display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap;margin:0 10px calc(env(safe-area-inset-bottom,0px) + 8px) 10px;padding:4px 12px;border-radius:999px;
  background:rgba(6,9,12,.72);border:1px solid rgba(200,155,60,.28);font-size:10.5px;font-weight:800;color:#b9c2c8}
.hr-foot b{color:#ffe9a8}
@media (max-width:960px),(max-height:520px){
  .hr-top{margin:4px 6px 0 6px;padding:3px 6px;gap:4px}
  .hr-btn{min-height:28px;padding:0 8px;font-size:10px}
  .hr-rtitle{font-size:12px}.hr-rp{display:none}
  .hr-chip{padding:2px 6px;font-size:9px}
  .hr-foot{font-size:9.5px;gap:8px;padding:3px 8px;margin-bottom:4px}
  .hr-gymlock{top:44%;width:min(34vw,230px);padding:7px 8px}
  .hr-gymlock b{font-size:12.5px}.hr-gymlock span{font-size:10px}.hr-gymlock em{display:none}
  .hr-panel{top:38px;max-height:calc(100vh - 66px);padding:6px 8px}
  .hr-trow{padding:4px 5px;gap:5px}
  .hr-tcount{display:none}
  .hr-tbuff{font-size:9px}.hr-tdesc{display:none}
}

/* ── ③ 통합 영웅 프로필 카드 (소환 결과 모달 · [동료] 상세 인라인 공용) ── */
#heroProfileModal{position:fixed;inset:0;z-index:70;display:flex;align-items:center;justify-content:center;padding:10px;background:rgba(2,5,7,.80);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px)}
#heroProfileModal[hidden]{display:none}
.hp-wrap{width:min(96vw,1180px);max-height:94vh;display:flex;min-width:0}
.hp-card{width:100%;display:flex;flex-direction:column;gap:6px;padding:8px 10px;border-radius:16px;min-width:0;min-height:0;
  border:1.5px solid color-mix(in srgb,var(--gc,#ffd25a) 62%,transparent);
  background:linear-gradient(160deg,color-mix(in srgb,var(--gc,#ffd25a) 13%,#0a1118) 0%,#0a1016 46%,#070b10 100%);
  box-shadow:0 16px 46px rgba(0,0,0,.62),inset 0 0 30px -16px var(--gc,#ffd25a)}
#heroProfileModal .hp-card{height:min(92vh,660px)}
.hp-head{display:flex;gap:9px;align-items:center;flex:0 0 auto;min-width:0}
.hp-port{position:relative;width:78px;height:86px;flex:0 0 auto;border-radius:10px;overflow:hidden;border:1px solid color-mix(in srgb,var(--gc,#ffd25a) 55%,transparent);
  background:radial-gradient(90% 70% at 50% 12%,color-mix(in srgb,var(--gc,#ffd25a) 30%,#0b1118),#06090d 78%)}
.hp-port img{width:100%;height:100%;object-fit:cover;object-position:50% 12%;display:block}
.hp-gbadge{position:absolute;left:4px;top:4px;font-size:9px;font-weight:900;letter-spacing:.04em;color:#0b0e13;padding:1px 6px;border-radius:5px;box-shadow:0 0 10px -2px var(--gc,#ffd25a)}
.hp-id{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}
.hp-name{font-family:Hahmlet,Pretendard,serif;font-size:20px;font-weight:800;line-height:1.1;color:#fff3c4;text-shadow:0 0 14px color-mix(in srgb,var(--gc,#ffd25a) 55%,transparent);display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.hp-title{font-size:12px;font-weight:800;color:var(--gc,#ffd25a);text-shadow:none}
.hp-meta{font-size:10.5px;font-weight:700;color:#c9d6cd;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hp-lv{color:#ffe9a8;font-weight:900}
.hp-trait{font-size:11.5px;font-weight:800;color:#e7e0cc;display:flex;align-items:center;gap:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hp-trait b{color:#fff3c4}
.hp-hen{font-size:9.5px;font-weight:900;color:#ffd25a;border:1px solid rgba(255,210,90,.55);border-radius:999px;padding:1px 6px}
.hp-gen{font-size:9.5px;font-weight:800;color:#8fa39a;border:1px solid rgba(140,155,150,.4);border-radius:999px;padding:1px 6px}
.hp-sub{font-size:10px;color:#9fb0a6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hp-actions{display:flex;gap:5px;align-items:center;flex:0 0 auto}
.hp-actions .btn{min-height:32px;padding:0 10px;font-size:11px;border-radius:9px;white-space:nowrap}
.hp-grid{display:grid;grid-template-columns:minmax(212px,.92fr) minmax(232px,1fr) minmax(290px,1.38fr);gap:7px;min-height:0;flex:1 1 auto}
.hp-card.no-story .hp-grid{grid-template-columns:minmax(250px,1fr) minmax(300px,1.1fr)}
.hp-sec{background:rgba(8,13,18,.74);border:1px solid rgba(200,155,60,.26);border-radius:10px;padding:6px 8px;min-width:0;min-height:0;display:flex;flex-direction:column;gap:3px}
.hp-sec h4{margin:0;font-size:10.5px;font-weight:900;letter-spacing:.06em;color:#f2ce6e;display:flex;align-items:center;gap:5px}
.hp-sec h4 span{font-weight:800;color:#8ff5d6;letter-spacing:0}
.hp-cpline{display:flex;align-items:baseline;gap:6px}
.hp-cpline span{font-size:10px;font-weight:800;color:#8fa39a}
.hp-cpline b{font-family:Hahmlet,Pretendard,serif;font-size:19px;color:#fff3c4;line-height:1.1}
.hp-attrs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:3px 5px;font-size:9.5px;font-weight:700;color:#9fb0a6}
.hp-attrs span{white-space:nowrap}
.hp-attrs b{color:#f3ead4;font-weight:900;font-size:10.5px}
.hp-bars{display:flex;flex-direction:column;gap:2px;margin-top:1px}
.hp-stat{display:flex;align-items:center;gap:4px;font-size:9.5px}
.hp-stat b{width:26px;flex:0 0 auto;font-weight:900;color:#cbbf9f}
.hp-stat .bar{flex:1 1 auto;height:6px;border-radius:4px;background:rgba(255,255,255,.08);overflow:hidden}
.hp-stat .bar i{display:block;height:100%;border-radius:4px;background:linear-gradient(90deg,color-mix(in srgb,var(--gc,#ffd25a) 70%,#6f5a20),var(--gc,#ffd25a))}
.hp-stat em{width:22px;flex:0 0 auto;text-align:right;font-style:normal;font-weight:900;color:#e7e0cc}
.hp-gearn{font-size:10px;color:#8ff5d6;margin-left:auto}
.hp-slots{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;align-content:start}
.hp-slot{position:relative;aspect-ratio:1/1.06;border-radius:8px;border:1px solid color-mix(in srgb,var(--rc,#6a7078) 60%,transparent);background:radial-gradient(90% 80% at 50% 20%,color-mix(in srgb,var(--rc,#6a7078) 26%,#0a1016),#06090d 80%);display:flex;align-items:center;justify-content:center;overflow:hidden;min-width:0}
.hp-slot.empty{opacity:.45}
.hp-slot .ic{display:inline-flex;align-items:center;justify-content:center;width:76%;height:76%}
.hp-slot .ic svg,.hp-slot .ic .atlas-ic{width:100%;height:100%}
.hp-slot .enh{position:absolute;right:3px;top:2px;font-size:8.5px;font-weight:900;color:#ffe9a8;text-shadow:0 1px 2px #000}
.hp-slot .sl{position:absolute;left:0;right:0;bottom:1px;text-align:center;font-size:7.5px;font-weight:800;color:#9fb0a6;text-shadow:0 1px 2px #000;white-space:nowrap;overflow:hidden}
.hp-story{overflow-y:auto;-webkit-overflow-scrolling:touch}
.hp-logline{font-size:11px;font-weight:800;color:#ffe9a8;line-height:1.36;padding:4px 6px;border-radius:7px;background:rgba(242,206,110,.08);border:1px solid rgba(242,206,110,.25);word-break:keep-all}
.hp-kv{display:flex;gap:5px;font-size:10px;line-height:1.38;word-break:keep-all}
.hp-kv span{flex:0 0 auto;font-weight:900;color:#8ff5d6;font-size:9.5px;padding-top:1px}
.hp-kv p{margin:0;color:#d3dcd6}
.hp-speech{display:flex;flex-direction:column;gap:2px}
.hp-speech div{display:flex;gap:5px;font-size:10px;line-height:1.34}
.hp-speech span{flex:0 0 auto;font-weight:900;color:#8fa39a;font-size:9px;padding-top:1px;min-width:54px}
.hp-speech q{color:#e7e0cc;quotes:'“' '”'}
.hp-speech .star q{color:#fff3c4}
.hp-cutin{display:flex;gap:5px;font-size:10px;line-height:1.36}
.hp-cutin span{flex:0 0 auto;font-weight:900;color:#ffd25a;font-size:9px;padding-top:1px}
.hp-cutin q{color:#ffe9a8;quotes:'“' '”';font-weight:700}
.hp-rels{display:flex;flex-direction:column;gap:2px;font-size:9.5px;color:#c9d6cd}
.hp-rels>span{font-weight:900;color:#8fa39a}
.hp-rel{line-height:1.32;word-break:keep-all}
.hp-rel b{color:#ffe9a8}
.hp-rel i{font-style:normal;color:#8fa39a;font-size:8.5px;margin-left:2px}
.hp-rel em{font-style:normal;color:#8ff5d6;font-weight:800}
/* [동료] 상세(인라인) */
.hp-rd-actions{display:flex;gap:5px;align-items:center;flex-wrap:wrap;margin-bottom:4px;flex:0 0 auto}
.hp-rd-actions .btn{min-height:30px;padding:0 10px;font-size:11px;border-radius:8px}
.hp-more{margin-top:6px;border-top:1px solid rgba(200,155,60,.22);padding-top:4px;flex:0 0 auto}
.hp-more>summary{cursor:pointer;font-size:10.5px;font-weight:900;color:#cbbf9f;padding:2px 0}
.hp-card.in-sheet{flex:1 1 auto;min-height:0}
@media (max-width:1100px){
  .hp-name{font-size:17px}.hp-port{width:64px;height:72px}
  .hp-grid{grid-template-columns:minmax(180px,.9fr) minmax(200px,1fr) minmax(240px,1.3fr);gap:5px}
  .hp-sec{padding:5px 6px}.hp-attrs{grid-template-columns:repeat(3,minmax(0,1fr))}
  .hp-actions .btn{min-height:28px;padding:0 7px;font-size:10px}
}
@media (max-height:520px){
  #heroProfileModal .hp-card{height:min(96vh,470px);padding:5px 7px;gap:4px}
  .hp-head{gap:6px}.hp-port{width:54px;height:62px}.hp-name{font-size:15px}.hp-title{font-size:10px}
  .hp-meta,.hp-sub{font-size:9px}.hp-trait{font-size:10px}
  .hp-sec{padding:4px 5px;gap:2px}.hp-sec h4{font-size:9.5px}
  .hp-cpline b{font-size:15px}.hp-attrs{font-size:8.5px;gap:1px 4px}.hp-attrs b{font-size:9.5px}
  .hp-stat{font-size:8.5px}.hp-stat .bar{height:5px}
  .hp-logline{font-size:9.5px;padding:3px 4px}.hp-kv,.hp-speech div,.hp-cutin{font-size:9px}
  .hp-rels{font-size:8.5px}.hp-actions .btn{min-height:26px;padding:0 6px;font-size:9.5px}
}

/* ── ④ 원탭 자동 편성 2버튼 [전투력순] · [등급순] (편성 · 원정 상단) ── */
.pauto-bar{display:flex;align-items:center;gap:5px;flex-wrap:wrap;margin:0 0 6px;padding:5px 7px;border-radius:10px;border:1px solid rgba(200,155,60,.4);background:linear-gradient(90deg,rgba(90,68,24,.34),rgba(10,15,20,.6))}
.pauto-bar .pa-lab{font-size:10px;font-weight:900;letter-spacing:.08em;color:#f2ce6e;white-space:nowrap}
.pauto-btn{min-height:32px;padding:0 12px;border-radius:9px;border:1px solid rgba(242,206,110,.7);font:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent;color:#ffe9a8;background:rgba(15,20,24,.86)}
.pauto-btn.pow{border-color:rgba(255,130,140,.75);color:#ffd7da;background:linear-gradient(180deg,rgba(90,22,28,.75),rgba(30,10,12,.86))}
.pauto-btn.grd{border-color:rgba(192,124,255,.75);color:#ead7ff;background:linear-gradient(180deg,rgba(60,32,96,.75),rgba(18,10,30,.86))}
.pauto-btn:hover{filter:brightness(1.16)}
.pauto-btn:active{transform:scale(.96)}
.pauto-bar .pa-hint{font-size:9.5px;font-weight:700;color:#9fb0a6;margin-left:auto}
@media (max-height:520px){.pauto-bar{padding:3px 5px;margin-bottom:4px}.pauto-btn{min-height:27px;padding:0 8px;font-size:10px}.pauto-bar .pa-hint{display:none}}

/* ── ⑤ 합성 시트 상단 TEST 칩 가시성 강화 ── */
.sheet.synth-mode #testGrantRow{position:sticky;top:0;z-index:4;background:linear-gradient(180deg,rgba(28,22,10,.94),rgba(10,14,18,.88));border:1px solid rgba(242,206,110,.72);box-shadow:0 4px 14px rgba(0,0,0,.5);padding:6px 8px;margin-bottom:6px}
.sheet.synth-mode #testGrantRow .tg-lab{font-size:12px;color:#12100a;background:linear-gradient(180deg,#ffe9a8,#d9a93c);border-color:#f2ce6e;padding:2px 7px;letter-spacing:.1em}
.sheet.synth-mode #testGrantRow .v56-btn.tg{min-height:32px;padding:0 12px;font-size:12.5px;font-weight:900;color:#12100a;background:linear-gradient(180deg,#ffe9a8,#d9a93c);border:1px solid #f2ce6e;text-shadow:none}
</style>
'''
rep('</head>\n<body>', CSS + '</head>\n<body>', 1, 'css-block')

# ═══════════════════════════ 4. HTML — 아지트 룸 · 영웅 프로필 모달 ═══════════════════════════
HTML_AGIT = r'''
<!-- v5.6.16: 3D 아지트 + 체력단련장 룸 (실제 3D 씬 · 상단 슬림 HUD · [사냥터 복귀] · [등급/분양]) -->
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
</div>

<!-- v5.6.16: 통합 영웅 프로필 카드 모달 (5×2 소환 결과 카드 탭 → ① 기본·성향 ② 능력치 ③ 장비 10칸 ④ 고유 15인 스토리) -->
<div id="heroProfileModal" hidden role="dialog" aria-modal="true" aria-label="영웅 프로필 카드">
  <div class="hp-wrap" id="heroProfileWrap"></div>
</div>
'''
rep('<div id="boot"><div>', HTML_AGIT + '\n<div id="boot"><div>', 1, 'html-overlay')

# ═══════════════════════════ 5. recalcComp — 아지트 등급 버프 ═══════════════════════════
rep("  c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 ",
    "  /* v5.6.16: 아지트 등급 영구 버프 — 공격력 +1~+5 · AC -0~-4 (1~5등급 · BIBLE 확정) */\n"
    "  if (typeof save !== 'undefined' && save && typeof JIU3D_HIDEOUT !== 'undefined' && JIU3D_HIDEOUT && JIU3D_HIDEOUT.buffOf) {\n"
    "    try {\n"
    "      const _hb = JIU3D_HIDEOUT.buffOf(save);\n"
    "      if (_hb) { c.atk += (_hb.atk || 0); c.def = Math.max(0, c.def + (_hb.ac || 0)); c.hideoutBuff = _hb; }\n"
    "    } catch (e) {}\n"
    "  }\n"
    "  c.combatPower = Math.max(1, Math.round(c.atk * 24 + c.def * 32 ", 1, 'recalc-atk')

rep("  } catch (e) {}\n  return c;\n}\nfunction computeStats(c) { return recalcComp(c); }",
    "  } catch (e) {}\n"
    "  /* v5.6.16: 아지트 등급 영구 버프 — EXP +5%~+25% · 회복 +10%~+60% · 드랍 +0~+8% · 이속 +0~+5% */\n"
    "  if (c.hideoutBuff) {\n"
    "    try {\n"
    "      const _hb2 = c.hideoutBuff;\n"
    "      c.expMul = +((c.expMul || 1) * (1 + (_hb2.expPct || 0) / 100)).toFixed(4);\n"
    "      c.regen = +(((c.regen || 0) * (1 + (_hb2.regenPct || 0) / 100))).toFixed(2);\n"
    "      c.dropMul = +((c.dropMul || 1) * (1 + (_hb2.dropPct || 0) / 100)).toFixed(4);\n"
    "      c.moveSpdMul = +((c.moveSpdMul || 1) * (1 + (_hb2.movePct || 0) / 100)).toFixed(3);\n"
    "    } catch (e) {}\n"
    "  }\n"
    "  return c;\n}\nfunction computeStats(c) { return recalcComp(c); }", 1, 'recalc-mul')

# ═══════════════════════════ 6. animateFrame — 3D 아지트 룸 분기 ═══════════════════════════
rep("  if (view === 'battle') updateBattle(dt, t);\n",
    "  /* v5.6.16: 3D 아지트 룸 — 메인 렌더러로 아지트 전용 씬을 그리고 게임 루프는 잠시 멈춤 (소환·합성 시네마틱과 동일 패턴) */\n"
    "  if (typeof JIU3D_HIDEOUT !== 'undefined' && JIU3D_HIDEOUT && JIU3D_HIDEOUT.isOpen && JIU3D_HIDEOUT.isOpen()) {\n"
    "    try { JIU3D_HIDEOUT.frame(rawDt, t); } catch (e) { v56Err('hideoutLoop', e); }\n"
    "    if (now - state.hudT > 250) { state.hudT = now; try { updateHud(); } catch (e) {} }\n"
    "    return;\n"
    "  }\n"
    "  if (view === 'battle') updateBattle(dt, t);\n", 1, 'animate-hideout')

# ═══════════════════════════ 7. btnAgit → 3D 아지트 룸 전환 ═══════════════════════════
rep("    _btnAgit.addEventListener('click', () => { openSheet('agit'); try { unlockAudio(); } catch (e) {} });",
    "    /* v5.6.16 (#65675 · #65680 · #65685): [아지트] → 옛 v90 분양 HTML 대신 실제 3D 아지트+체력단련장 룸으로 즉시 전환 */\n"
    "    _btnAgit.addEventListener('click', () => { let ok = false; try { ok = openHideoutRoom(); } catch (e) { v56Err('hideoutOpen', e); } if (!ok) { try { openSheet('agit'); } catch (e) {} } try { unlockAudio(); } catch (e) {} });", 1, 'btnAgit-wire')

# 아지트 룸 DOM 버튼 바인딩 (v56 이벤트 블록에 추가)
rep("  const _gw = document.getElementById('gearWheel');\n  if (_gw) {",
    "  /* v5.6.16: 3D 아지트 룸 HUD — [사냥터 복귀] · [등급/분양] · 패널 클릭 · 배경 닫기 */\n"
    "  const _hoRet = document.getElementById('agitReturn');\n"
    "  if (_hoRet) _hoRet.addEventListener('click', () => { try { closeHideoutRoom(); } catch (e) {} });\n"
    "  const _hoTierBtn = document.getElementById('agitTierBtn');\n"
    "  if (_hoTierBtn) _hoTierBtn.addEventListener('click', () => { try { if (HIDEOUT) HIDEOUT.togglePanel(); } catch (e) {} });\n"
    "  const _hoPanel = document.getElementById('agitRoomPanel');\n"
    "  if (_hoPanel) _hoPanel.addEventListener('click', (e) => { try { if (HIDEOUT) HIDEOUT.onPanelClick(e); } catch (err) {} });\n"
    "  const _hpModal = document.getElementById('heroProfileModal');\n"
    "  if (_hpModal) _hpModal.addEventListener('click', (e) => { try { v5616OnProfileClick(e); } catch (err) {} });\n"
    "  const _gw = document.getElementById('gearWheel');\n  if (_gw) {", 1, 'hideout-dom-bind')

# Escape 키 — 아지트 룸 닫기 (기존 keydown 블록 첫 줄)
rep("    if (e.key === 'Escape') {\n      if (summonCine.active) { skipSummonCine(); return; }",
    "    if (e.key === 'Escape') {\n      if (typeof JIU3D_HIDEOUT !== 'undefined' && JIU3D_HIDEOUT && JIU3D_HIDEOUT.isOpen && JIU3D_HIDEOUT.isOpen()) { try { closeHideoutRoom(); } catch (err) {} return; }\n      const _hpm = document.getElementById('heroProfileModal'); if (_hpm && !_hpm.hidden) { v5616CloseHeroProfile(); return; }\n      if (summonCine.active) { skipSummonCine(); return; }", 1, 'escape-close')

# ═══════════════════════════ 8. boot — initHideout ═══════════════════════════
rep("  initCodexSynth(); // v5.6: 도감(정수 153종) · 합성 · 일일 퀘스트 (별도 키 jiu3d_v5_codex_synth)\n",
    "  initCodexSynth(); // v5.6: 도감(정수 153종) · 합성 · 일일 퀘스트 (별도 키 jiu3d_v5_codex_synth)\n"
    "  try { initHideout(); } catch (e) { try { window.__errors && window.__errors.push('initHideout:' + (e && e.message)); } catch (e2) {} }   // v5.6.16: 3D 아지트 룸 (save.agitRoom)\n", 1, 'boot-init-hideout')

# ═══════════════════════════ 9. exped-claim → 상주 EXP ═══════════════════════════
rep("    const r = pickModule() && pickModule().claimResult(save);\n    if (r && r.ok) toast('📦 원정 보상 수령 완료' + (r.needGearChoice ? ' — 장비 가방 보관' : ''), 'teal');",
    "    const r = pickModule() && pickModule().claimResult(save);\n"
    "    /* v5.6.16: 비출격 대기 동료 아지트 상주 EXP — 원정 EXP의 1/10 ~ 5/10 (캡: 최고 레벨 - 3) */\n"
    "    try { const _se = v5616ApplyResidentExp(r && (r.exp || 0)); if (_se && _se.n > 0) toast('아지트 상주 EXP — ' + _se.n + '명 +' + _se.gain + ' (원정 EXP × ' + _se.rate + ')', 'gold'); } catch (e) {}\n"
    "    if (r && r.ok) toast('📦 원정 보상 수령 완료' + (r.needGearChoice ? ' — 장비 가방 보관' : ''), 'teal');", 1, 'exped-claim-resident')

# ═══════════════════════════ 10. 길찾기 AI — catacomb 포함 · 0.55초 stuck ═══════════════════════════
rep("  if (ns.winT < 0.8) return false;\n  const stuck = ns.winD < 0.12;",
    "  if (ns.winT < 0.55) return false;   /* v5.6.16 (#65637 · #65639): 0.8 → 0.55초 stuck 감지 */\n  const stuck = ns.winD < 0.10;", 1, 'nav-stuck-window')
rep("  const useNav = (state.map === 'island' || state.map === 'highway' || state.map === 'silver_citadel') && NAV_READY;",
    "  /* v5.6.16 (#65637 · #65639 · #65646): ② 잿빛 지하묘지(②-1 예배당 난간/기둥)도 A* 그리드 경로로 우회 */\n"
    "  const useNav = (state.map === 'island' || state.map === 'catacomb' || state.map === 'highway' || state.map === 'silver_citadel') && NAV_READY;", 1, 'nav-usenav-catacomb')
rep("  if ((state.map !== 'island' && state.map !== 'highway' && state.map !== 'silver_citadel') || !ISLAND_MASK_ROWS) return;\n  const list = partyUnits.concat(state.summonUnits || []).filter(u => u && u.alive);",
    "  if ((state.map !== 'island' && state.map !== 'catacomb' && state.map !== 'highway' && state.map !== 'silver_citadel') || !ISLAND_MASK_ROWS) return;\n  const list = partyUnits.concat(state.summonUnits || []).filter(u => u && u.alive);", 1, 'sep-catacomb')
# navMoveTo: 경로 추종 중 목표가 막혀 A* 가 실패(null)해도 직선 비비기 대신 스턱 시 사이드스텝(우회) — 기존 navStuckTick 이 처리하지만 재탐색 주기 0.55s 유지
rep("  } else if (ns.t <= 0 || ns.force) {\n    ns.path = navFindPath(u.x, u.z, gx, gz, r); ns.idx = 1; ns.t = 0.6; ns.force = false; ns.stuck = 0;\n  }",
    "  } else if (ns.t <= 0 || ns.force) {\n"
    "    /* v5.6.16: 0.55초 stuck → force 재탐색 주기 0.55s (기존 0.6s) · A* 실패 시 다음 틱에 사이드스텝 탈출 */\n"
    "    ns.path = navFindPath(u.x, u.z, gx, gz, r); ns.idx = 1; ns.t = 0.55; ns.force = false; ns.stuck = 0;\n"
    "  }", 1, 'nav-repath-055')
rep("    if (ns.t <= 0 || ns.force) {\n      ns.path = navFindPath(u.x, u.z, gx, gz, r); ns.idx = 1; ns.t = 0.6; ns.force = false; ns.stuck = 0;\n    }",
    "    if (ns.t <= 0 || ns.force) {\n      ns.path = navFindPath(u.x, u.z, gx, gz, r); ns.idx = 1; ns.t = 0.55; ns.force = false; ns.stuck = 0;\n    }", 1, 'nav-repath-055b')

# ═══════════════════════════ 11. 편성 · 원정 자동 편성 2버튼 ═══════════════════════════
rep("        const kar = compById('karina'); const karT = traitOf(kar);\n        let html = '<div class=\"sheet-user\" id=\"sheetUser\">",
    "        const kar = compById('karina'); const karT = traitOf(kar);\n"
    "        /* v5.6.16 (#65563): [편성] 창 상단 원탭 자동 편성 2버튼 — [전투력순] · [등급순] (전몰·부상·원정·휴식 제외) */\n"
    "        let html = '<div class=\"pauto-bar\" id=\"partyAutoBar\" role=\"toolbar\" aria-label=\"원탭 자동 편성\">' +\n"
    "          '<span class=\"pa-lab\">원탭 자동 편성</span>' +\n"
    "          '<button class=\"pauto-btn pow\" type=\"button\" data-act=\"party-autofill\" data-by=\"power\" aria-label=\"전투력순 자동 편성\">전투력순</button>' +\n"
    "          '<button class=\"pauto-btn grd\" type=\"button\" data-act=\"party-autofill\" data-by=\"grade\" aria-label=\"등급순 자동 편성\">등급순</button>' +\n"
    "          '<span class=\"pa-hint\">전몰·부상·원정·휴식 제외 · 가용 상위 6명 후보</span></div>' +\n"
    "          '<div class=\"sheet-user\" id=\"sheetUser\">", 1, 'party-autobar')
rep("  html += '<div class=\"pm-sec\">🧭 원정 편성 출발 <span class=\"n\">1~3명 · 원정 전용 채널로 이동</span></div>';\n",
    "  html += '<div class=\"pm-sec\">🧭 원정 편성 출발 <span class=\"n\">1~3명 · 원정 전용 채널로 이동</span></div>';\n"
    "  /* v5.6.16 (#65563): [원정] 편성도 원탭 자동 선택 2버튼 — [전투력순] · [등급순] (최대 3명) */\n"
    "  html += '<div class=\"pauto-bar\" id=\"expedAutoBar\" role=\"toolbar\" aria-label=\"원정 원탭 자동 편성\">' +\n"
    "    '<span class=\"pa-lab\">원탭 자동 선택</span>' +\n"
    "    '<button class=\"pauto-btn pow\" type=\"button\" data-act=\"exped-autofill\" data-by=\"power\" aria-label=\"원정 전투력순 자동 선택\">전투력순</button>' +\n"
    "    '<button class=\"pauto-btn grd\" type=\"button\" data-act=\"exped-autofill\" data-by=\"grade\" aria-label=\"원정 등급순 자동 선택\">등급순</button>' +\n"
    "    '<span class=\"pa-hint\">가용 상위 후보로 빈 칸(최대 3명) 채우기</span></div>';\n", 1, 'exped-autobar')

# sheetBody 클릭 디스패처 — 자동 편성 · hp-gear
rep("  if (act === 'roster-gear') {\n    const cid = el.dataset.cid; if (!compById(cid)) return;",
    "  /* v5.6.16: 통합 영웅 프로필 카드 [장비 열기] */\n"
    "  if (act === 'hp-gear') {\n"
    "    const cid = el.dataset.cid; if (!compById(cid)) return;\n"
    "    const inP0 = cid === 'karina' || mainPartyIds().indexOf(cid) >= 0;\n"
    "    if (!inP0) { toast('출격 편성 후 장비·가방에서 착용할 수 있어요', ''); return; }\n"
    "    state.bagWearer = cid; state.bagTab = 'equip'; openSheet('bag'); return;\n"
    "  }\n"
    "  /* v5.6.16 (#65563): 원탭 자동 편성 [전투력순] · [등급순] */\n"
    "  if (act === 'party-autofill') {\n"
    "    const by = el.dataset.by === 'power' ? 'power' : 'grade';\n"
    "    const r = v5616AutoFillParty(by);\n"
    "    toast(r.ok ? ((by === 'power' ? '전투력순' : '등급순') + ' 자동 편성 — ' + r.names.join(' · ') + ' (' + r.count + '명 · 편성 ' + mainPartyIds().length + '/' + (PARTY_MAX + 1) + ')') : (r.reason === 'full' ? '편성 자리가 이미 가득 찼습니다' : '빈자리에 넣을 수 있는 대기 동료가 없습니다'), r.ok ? 'gold' : '');\n"
    "    renderSheet(); return;\n"
    "  }\n"
    "  if (act === 'exped-autofill') {\n"
    "    const by = el.dataset.by === 'power' ? 'power' : 'grade';\n"
    "    const r = v5616AutoFillExped(by);\n"
    "    toast(r.ok ? ('원정 ' + (by === 'power' ? '전투력순' : '등급순') + ' 자동 선택 — ' + r.names.join(' · ') + ' (' + r.count + '명)' + (r.left ? ' · ' + r.left + '자리 남음' : ' · 3/3')) : (r.reason === 'full' ? '원정 편성이 이미 3명 가득 찼습니다' : '선택할 수 있는 대기 동료가 없습니다'), r.ok ? 'gold' : '');\n"
    "    renderSheet(); return;\n"
    "  }\n"
    "  if (act === 'roster-gear') {\n    const cid = el.dataset.cid; if (!compById(cid)) return;", 1, 'sheet-autofill-dispatch')

# ═══════════════════════════ 12. 소환 결과 카드 탭 → 통합 프로필 카드 ═══════════════════════════
rep("  const p10again = e.target.closest('#btnSummonAgain10');",
    "  /* v5.6.16 (#65604 · #65612): 5×2 소환 결과 카드 탭 → 통합 영웅 프로필 카드 즉시 오픈 */\n"
    "  const _hpc = e.target.closest('#pullResult .card.pc');\n"
    "  if (_hpc) { const cid = _hpc.getAttribute('data-cid'); if (cid) { v5616OpenHeroProfile(cid, true); } return; }\n"
    "  const p10again = e.target.closest('#btnSummonAgain10');", 1, 'summon-card-tap')

# ═══════════════════════════ 13. 동료 상세 → 통합 영웅 프로필 카드 인라인 ═══════════════════════════
OLD_ROSTER = '''        let html = '<div class="rd-head" id="rosterDetail" style="--gc:' + G.color + '">' +
          '<div class="rd-portwrap">' + (port ? ('<img class="rd-port" src="' + port + '" alt="" draggable="false">') : '') + '</div>' +
          '<div class="rd-ht"><div class="rd-name">' + escHtml(openC.name) + tag + '</div>' +
          '<div class="rd-meta"><b style="color:' + G.color + '">' + G.name + '</b> · ' + (openC.sex === 'f' ? '여' : '남') + ' · ' + escHtml(openC.race) + ' · Lv.' + openC.lv + ' · ' + openC.cm + 'cm</div>' +
          '<div class="rd-trait">' + emblemOf(T) + ' <b>«' + escHtml(T.name) + '»</b>' + (compLocked(openC.id) ? ' · <span style="color:#ffe08a">잠금 ON</span>' : '') + '</div>' +
          v5615RosterStoryHtml(openC) +   /* v5.6.15: 고유 영웅 15인만 — 이명 + 한 줄 서사 + [서사 보기] (보급 유닛 미노출) */
          '<div class="rd-actions">' +
            '<button class="btn" type="button" data-act="roster-close">목록</button>' +
            '<button class="btn" type="button" data-act="roster-gear" data-cid="' + escHtml(openC.id) + '">장비·가방</button>' +
            (openC.id !== 'karina' ? (inParty
              ? '<button class="btn" type="button" data-act="roster-unassign" data-cid="' + escHtml(openC.id) + '">편성 빼기</button>'
              : '<button class="btn primary" type="button" data-act="roster-assign" data-cid="' + escHtml(openC.id) + '"' + (blocked ? ' disabled aria-disabled="true" style="opacity:.45"' : '') + '>출격 편성</button>')
              : '<span class="rd-lead">리더 (고정)</span>') +
          '</div></div></div>';
        html += '<div class="rd-body">' + detailHtml(openC) + '</div>';
'''
NEW_ROSTER = '''        /* v5.6.16 (#65604 · #65612): [동료] 상세 = 통합 영웅 프로필 카드 한 화면 (① 기본·성향 ② 능력치 ③ 장비 10칸 ④ 고유 15인 스토리) + 기존 스킬·세부는 접기 */
        let html = '<div class="hp-rd-actions" id="rosterDetail" style="--gc:' + G.color + '">' +
            '<button class="btn" type="button" data-act="roster-close">목록</button>' +
            (openC.id !== 'karina' ? (inParty
              ? '<button class="btn" type="button" data-act="roster-unassign" data-cid="' + escHtml(openC.id) + '">편성 빼기</button>'
              : '<button class="btn primary" type="button" data-act="roster-assign" data-cid="' + escHtml(openC.id) + '"' + (blocked ? ' disabled aria-disabled="true" style="opacity:.45"' : '') + '>출격 편성</button>')
              : '<span class="rd-lead">리더 (고정)</span>') +
            '<span class="hp-rd-flag">' + (compLocked(openC.id) ? '잠금 ON · ' : '') + (openC.first ? '[태초의]' : '') + '</span>' +
          '</div>' +
          v5616HeroProfileHtml(openC, { modal: false, inSheet: true }) +
          '<details class="hp-more"><summary>스킬 · 세부 정보 펼치기</summary><div class="rd-body">' + detailHtml(openC) + '</div></details>';
'''
rep(OLD_ROSTER, NEW_ROSTER, 1, 'roster-detail-profile')

# ═══════════════════════════ 14. 합성 일괄 대표 시네마틱 ═══════════════════════════
rep("  if (r && !r.ok) toast('같은 등급 4장이 필요합니다', '');\n  saveNow(); updateHud(); renderSheet(); return r;\n}",
    "  if (r && !r.ok) toast('같은 등급 4장이 필요합니다', '');\n  saveNow(); updateHud(); renderSheet();\n  /* v5.6.16 (#65428 · #65476): [일괄 합성] 종료 → 최고 등급 결과 1회 대표 시네마틱 */\n  try { v5616BatchCine(r); } catch (e) { v56Err('batchCine', e); }\n  return r;\n}", 1, 'batch-cine-av')
rep("if (r && !r.ok) toast('여분 스킬북 3권이 필요합니다', ''); saveNow(); updateHud(); renderSheet(); return true; }",
    "if (r && !r.ok) toast('여분 스킬북 3권이 필요합니다', ''); saveNow(); updateHud(); renderSheet(); try { v5616BatchCine(r); } catch (e) { v56Err('batchCine', e); } return true; }", 1, 'batch-cine-bk')

# ═══════════════════════════ 15. API 등록 ═══════════════════════════
rep("  try { v5615SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5615Api:' + (e && e.message)); } catch (e2) {} }",
    "  try { v5615SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5615Api:' + (e && e.message)); } catch (e2) {} }\n"
    "  try { v5616SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5616Api:' + (e && e.message)); } catch (e2) {} }", 1, 'api-register')

# ═══════════════════════════ 16. v5.6.16 함수 블록 (boot 직전) ═══════════════════════════
JS = r'''
/* ═════════════ v5.6.16 — 3D 아지트 룸 전환 · 장애물 우회 AI · 통합 영웅 프로필 카드 · 자동 편성 2버튼 · 일괄 합성 대표 영상 (0 크레딧 · ?v=5616) ═════════════ */
const HIDEOUT = (typeof JIU3D_HIDEOUT !== 'undefined') ? JIU3D_HIDEOUT : null;

/* ── 1. 3D 아지트 룸 ─────────────────────────────────────────────────── */
function initHideout() {
  if (!HIDEOUT) return;
  HIDEOUT.configure({ hooks: {
    save: function () { return save; },
    saveNow: function () { try { saveNow(); } catch (e) {} },
    updateHud: function () { try { updateHud(); } catch (e) {} },
    toast: function (msg, tone) { try { toast(msg, tone || ''); } catch (e) {} },
    recalcAll: function () { try { v56RecalcAll(); } catch (e) {} },
    recalcComp: function (c) { try { recalcComp(c); } catch (e) {} },
    expNeed: function (lv) { return expNeed(lv); },
    isBusy: function (c) { try { const ms = pickMemberState(c.id); return !!(ms.inExp || ms.injured || ms.fallen || ms.resting) || isDuelResting(c.id); } catch (e) { return false; } },
    pickResidents: function (n) { return hideoutPickResidents(n || 4); },
    makeRig: function (key) { return hideoutMakeRig(key); },
    poseIdle: function (rig, t, key) { try { poseKarina(rig.info, t, false, 0, 0, 0, 0, motionKindOf({ kind: key }), 1, 0, 0, 0); } catch (e) {} }
  } });
  try { HIDEOUT.ensureRoom(save); } catch (e) {}
}
function openHideoutRoom() {
  if (!HIDEOUT || !save) return false;
  try { if (typeof closeGearWheel === 'function') closeGearWheel(); } catch (e) {}
  try { if (typeof togglePotionPop === 'function') togglePotionPop(false); } catch (e) {}
  try { if (state.sheet) closeSheet(); } catch (e) {}
  try { if (state.ccOpen) closeCommandPanel(); } catch (e) {}
  const ok = HIDEOUT.open(renderer, window.THREE);
  state.agitRoomOpen = !!ok;
  return ok;
}
function closeHideoutRoom() {
  if (HIDEOUT) { try { HIDEOUT.close(); } catch (e) {} }
  state.agitRoomOpen = false;
  try { updateHud(); } catch (e) {}
  return true;
}
function hideoutPickResidents(n) {
  /* 비출장 대기 동료 상위 3~4명 — 3D 리깅 모델이 로드된 동료 우선 (미로드 상위 후보는 백그라운드 로드 후 재배치) */
  const res = (HIDEOUT && HIDEOUT.residentsOf) ? HIDEOUT.residentsOf(save) : [];
  const out = []; let prefetch = 0;
  for (const c of res) {
    if (out.length >= (n || 4)) break;
    if (!c || !c.key || !MODELS[c.key]) continue;
    if (RIGGED_KEYS.indexOf(c.key) < 0) continue;
    const M0 = MODELS[c.key];
    const scale = (M0.cm / 100) / (M0.nativeH || 1);
    if (state.loaded[c.key] && RIG_TEMPLATES[c.key]) { out.push({ id: c.id, key: c.key, name: c.name, scale: scale }); }
    else if (state.loaded[c.key] == null && prefetch < 4) {
      prefetch++;
      try { loadOne(c.key).then(() => { try { if (HIDEOUT.isOpen()) HIDEOUT.applyTier(HIDEOUT.tierOf(save)); } catch (e) {} }).catch(() => {}); } catch (e) {}
    }
  }
  return out;
}
function hideoutMakeRig(key) {
  try {
    if (!key || key === 'karina') return null;   /* 리더 공유 리그는 복제하지 않는다 */
    if (!RIG_TEMPLATES[key]) return null;
    return makeRigInstance(key, '__none__');      /* 아지트 안에서는 무기 해제(맨손) idle */
  } catch (e) { return null; }
}
function v5616ApplyResidentExp(expedExp) {
  if (!HIDEOUT || !save) return null;
  try { return HIDEOUT.applyResidentExp(save, expedExp, Date.now()); } catch (e) { return null; }
}

/* ── 2. 원탭 자동 편성 [전투력순] · [등급순] (편성 · 원정 공용) ──────── */
function v5616SortPool(pool, by) {
  const R = c => ((GRADES[c.grade] || {}).rank || 0);
  if (by === 'power') return pool.sort((a, b) => ((b.combatPower || 0) - (a.combatPower || 0)) || (R(b) - R(a)) || ((b.lv || 1) - (a.lv || 1)));
  return pool.sort((a, b) => (R(b) - R(a)) || ((b.lv || 1) - (a.lv || 1)) || ((b.combatPower || 0) - (a.combatPower || 0)));
}
function v5616AutoFillParty(by) {
  if (!save) return { ok: false, reason: 'no_save' };
  by = by === 'power' ? 'power' : 'grade';
  const need = PARTY_MAX - ((save.party || []).length);
  if (need <= 0) return { ok: false, reason: 'full' };
  const inParty = new Set(['karina'].concat(save.party || []));
  const pool = [];
  for (const c of (save.owned || [])) {
    if (!c || c.id === 'karina' || inParty.has(c.id)) continue;
    const ms = pickMemberState(c.id);
    if (ms.inExp || ms.injured || ms.fallen || ms.resting || isDuelResting(c.id)) continue;
    pool.push(c);
  }
  const top6 = v5616SortPool(pool.slice(), by).slice(0, 6);   /* 가용 상위 6명 후보 */
  const picks = top6.slice(0, need);
  if (picks.length) {
    save.party = save.party || [];
    for (const c of picks) save.party.push(c.id);
    saveNow(); try { rebuildParty(); } catch (e) {} updateHud();
  }
  return { ok: picks.length > 0, by: by, count: picks.length, ids: picks.map(c => c.id), names: picks.map(c => c.name), pool: pool.length, top6: top6.map(c => c.name), emptyBefore: need };
}
function v5616AutoFillExped(by) {
  const P = pickModule(); if (!P || !save) return { ok: false, reason: 'no_module' };
  by = by === 'power' ? 'power' : 'grade';
  const cur = (state.expedSel || []).filter(id => id !== 'karina' && compById(id)).slice(0, 3);
  const room = 3 - cur.length;
  if (room <= 0) return { ok: false, reason: 'full', already: cur.length };
  const pool = [];
  for (const c of (save.owned || [])) {
    if (!c || c.id === 'karina' || cur.indexOf(c.id) >= 0) continue;
    const ms = pickMemberState(c.id);
    if (ms.inExp || ms.injured || ms.fallen || ms.resting || isDuelResting(c.id)) continue;
    try { if (P.getStamina(save, c.id) <= 0) continue; } catch (e) {}
    pool.push(c);
  }
  const top6 = v5616SortPool(pool.slice(), by).slice(0, 6);
  const picks = top6.slice(0, room);
  state.expedSel = cur.concat(picks.map(c => c.id)).slice(0, 3);
  return { ok: picks.length > 0, by: by, count: picks.length, ids: picks.map(c => c.id), names: picks.map(c => c.name), pool: pool.length, top6: top6.map(c => c.name), sel: state.expedSel.slice(), left: Math.max(0, 3 - state.expedSel.length), emptyBefore: room };
}

/* ── 3. 통합 영웅 프로필 카드 (① 기본·성향 ② 능력치 ③ 장비 10칸 ④ 고유 15인 개인 스토리) ── */
function v5616HeroProfileStoryHtml(c, hero, opts) {
  if (!hero) return '';
  opts = opts || {};
  const sp = hero.speech || {}, cu = hero.cutin || {};
  const rels = (hero.relations || []).slice();
  const REL_KR = { common: '일반', uncommon: '매직', rare: '희귀', epic: '영웅', legend: '전설', hidden: '히든' };
  const relsHtml = rels.map(r => '<div class="hp-rel"><b>' + escHtml(r.relation || '') + '</b> <i>' + escHtml(REL_KR[r.grade] || '') + '</i> <em>' + escHtml(r.with_name || '') + '</em>' + (r.note ? ' — ' + escHtml(r.note) : '') + '</div>').join('');
  return '<section class="hp-sec hp-story"' + (opts.modal ? '' : ' id="rosterHeroStory"') + ' data-hp-sec="story" data-hero="' + escHtml(hero.id) + '">' +
    '<h4>④ 개인 스토리 <span>«' + escHtml(hero.title || '') + '»</span></h4>' +
    '<div class="hp-logline" data-hp-logline>' + escHtml(hero.logline || '') + '</div>' +
    '<div class="hp-kv" data-hp-past><span>과거사</span><p>' + escHtml(hero.past || '') + '</p></div>' +
    '<div class="hp-kv" data-hp-motive><span>동기</span><p>' + escHtml(hero.motive || '') + '</p></div>' +
    '<div class="hp-speech" data-hp-speech="3"><div><span>평상시</span><q>' + escHtml(sp.casual || '') + '</q></div>' +
      '<div><span>전투 직전</span><q>' + escHtml(sp.pre_battle || '') + '</q></div>' +
      '<div class="star"><span>성좌에게</span><q>' + escHtml(sp.inner_to_master || '') + '</q></div></div>' +
    '<div class="hp-cutin" data-hp-cutin><span>컷인 대사</span><q>' + escHtml(cu.line || '') + '</q></div>' +
    '<div class="hp-rels" data-hp-rels="' + rels.length + '"><span>인연 ' + rels.length + '건</span>' + (relsHtml || '<em>—</em>') + '</div>' +
    '</section>';
}
function v5616HeroProfileHtml(c, opts) {
  opts = opts || {};
  if (!c) return '';
  const G = GRADES[c.grade] || { name: c.grade, color: '#cfd6e2' };
  const T = traitOf(c);
  const HU3 = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  const hero = (HU3 && HU3.ready() && c.key) ? HU3.get(c.key) : null;   /* 고유 영웅 15인만 — 보급 유닛은 null */
  const port = (c.key && MODELS[c.key]) ? ('assets/portraits/' + c.key + '.webp?v=5611') : '';
  const s = c.effStats || c.stats || {};
  const luk = (c.stats && c.stats.luk) || 0;
  const statDefs = [['STR', s.str], ['DEX', s.dex], ['INT', s.int], ['CON', s.con], ['WIS', s.wis], ['CHA', s.cha], ['LUK', luk]];
  const mx = Math.max(20, ...statDefs.map(x => x[1] || 0));
  const bars = statDefs.map(([k, v]) => '<div class="hp-stat"><b>' + k + '</b><div class="bar"><i style="width:' + Math.max(4, Math.round((v || 0) / mx * 100)) + '%"></i></div><em>' + (v != null ? v : '—') + '</em></div>').join('');
  const eq = equipMapOf(c.id) || {};
  const eqN = GEAR_SLOT_KEYS.filter(k => eq[k]).length;
  const slots = GEAR_SLOT_KEYS.map(slot => {
    const it = eq[slot];
    const R = it ? (ITEM_RARITY[it.rarity] || { color: '#c89b3c' }) : null;
    let ic = ''; try { ic = atlasIcon(it ? (it.icon || gearIconName(it.slot, it.rarity, it.name)) : gearIconName(slot, 'common', '')); } catch (e) {}
    return '<div class="hp-slot' + (it ? '' : ' empty') + '" data-slot="' + slot + '"' + (R ? ' style="--rc:' + R.color + '"' : '') + ' title="' + escHtml(it ? (it.name + ' +' + (it.enchant || 0)) : (GEAR_SLOTS[slot].name + ' — 비어 있음')) + '">' +
      '<span class="ic">' + ic + '</span>' + (it ? '<span class="enh">+' + (it.enchant || 0) + '</span>' : '') + '<span class="sl">' + escHtml(GEAR_SLOTS[slot].name) + '</span></div>';
  }).join('');
  const tags = (c.first ? '<span class="card-tag">[태초의]</span>' : '') + (c.doppel ? '<span class="card-tag dop">[성좌의 도플갱어]</span>' : '');
  const hb = c.hideoutBuff || null;
  const hbTxt = hb ? ('아지트 ' + hb.tier + '등급 버프 공 +' + hb.atk + (hb.ac ? ' · AC -' + hb.ac : '')) : '';
  return '<div class="hp-card' + (hero ? '' : ' no-story') + (opts.inSheet ? ' in-sheet' : '') + '" id="heroProfileCard" data-cid="' + escHtml(c.id || '') + '" data-key="' + escHtml(c.key || '') + '" data-grade="' + escHtml(c.grade || '') + '" data-hero="' + escHtml(hero ? hero.id : '') + '" data-story="' + (hero ? '1' : '0') + '" style="--gc:' + G.color + '">' +
    '<div class="hp-head">' +
      '<div class="hp-port">' + (port ? '<img src="' + port + '" alt="" draggable="false">' : '') + '<span class="hp-gbadge" style="background:' + G.color + '">' + escHtml(G.name) + '</span></div>' +
      '<div class="hp-id">' +
        '<div class="hp-name">' + escHtml(c.name) + tags + (hero ? ' <span class="hp-title">«' + escHtml(hero.title || '') + '»</span>' : '') + '</div>' +
        '<div class="hp-meta"><span class="hp-lv">Lv.' + (c.lv || 1) + '</span> · ' + escHtml(c.job || (MODELS[c.key] ? MODELS[c.key].label : '')) + ' · ' + (c.sex === 'f' ? '여' : '남') + ' · ' + (c.cm || 0) + 'cm · ' + escHtml(c.race || '') + (compLocked(c.id) ? ' · <b style="color:#ffe08a">잠금 ON</b>' : '') + '</div>' +
        '<div class="hp-trait">' + emblemOf(T) + ' <b>«' + escHtml(T.name) + '»</b>' + (hero ? ' <span class="hp-hen">고유 영웅 15인 · 개인 서사</span>' : ' <span class="hp-gen">보급 유닛 · 고정 서사 없음</span>') + '</div>' +
        '<div class="hp-sub">' + escHtml(c.keyBonus && c.keyBonus.indexOf('보너스 없음') < 0 ? c.keyBonus : '키 보너스 없음') + (hb ? ' · ' + escHtml(hbTxt) : '') + '</div>' +
      '</div>' +
      '<div class="hp-actions">' +
        (opts.modal ? '<button class="btn hp-close" type="button" data-act="hp-close">닫기</button>' : '') +
        (hero ? '<button class="btn hp-story-btn" type="button" data-act="hero-story" data-hero="' + escHtml(hero.id) + '" data-cid="' + escHtml(c.id || '') + '">서사 보기</button>' : '') +
        '<button class="btn primary hp-gear-btn" type="button" data-act="hp-gear" data-cid="' + escHtml(c.id || '') + '">장비 열기</button>' +
      '</div>' +
    '</div>' +
    '<div class="hp-grid">' +
      '<section class="hp-sec hp-sec-stats" data-hp-sec="stats">' +
        '<h4>② 능력치</h4>' +
        '<div class="hp-cpline"><span>전투력</span><b>' + (c.combatPower || 0).toLocaleString('en-US') + '</b></div>' +
        '<div class="hp-attrs">' +
          '<span>ATK <b>' + c.atk + '</b></span><span>DEF <b>' + c.def + '</b></span><span>마방 <b>' + Math.round(c.mr || 0) + '%</b></span>' +
          '<span>HP <b>' + c.hpMax + '</b></span><span>MP <b>' + c.mpMax + '</b></span><span>치명 <b>' + c.crit + '%</b></span>' +
          '<span>공속 <b>' + c.aspd + '/s</b></span><span>이속 <b>' + Math.round((c.moveSpdMul || 1) * 100) + '%</b></span>' +
        '</div>' +
        '<div class="hp-bars" data-hp-bars="7">' + bars + '</div>' +
      '</section>' +
      '<section class="hp-sec hp-sec-gear" data-hp-sec="gear">' +
        '<h4>③ 장착 장비 <span class="hp-gearn">' + eqN + '/10</span></h4>' +
        '<div class="hp-slots">' + slots + '</div>' +
      '</section>' +
      v5616HeroProfileStoryHtml(c, hero, opts) +
    '</div>' +
  '</div>';
}
function v5616OpenHeroProfile(cid, fromSummon) {
  if (!save) return false;
  let c = compById(cid);
  if (!c && fromSummon && state.lastPull) c = state.lastPull.find(x => x && x.id === cid) || null;
  if (!c) return false;
  const wrap = document.getElementById('heroProfileWrap');
  const modal = document.getElementById('heroProfileModal');
  if (!wrap || !modal) return false;
  state.hpCid = cid; state.hpFrom = fromSummon ? 'summon' : 'roster';
  wrap.innerHTML = v5616HeroProfileHtml(c, { modal: true });
  modal.hidden = false;
  return true;
}
function v5616CloseHeroProfile() {
  const modal = document.getElementById('heroProfileModal');
  if (modal) modal.hidden = true;
  state.hpCid = null;
  return true;
}
function v5616OnProfileClick(e) {
  const modal = document.getElementById('heroProfileModal');
  if (!modal) return;
  if (e.target === modal) { v5616CloseHeroProfile(); return; }
  const el = e.target.closest ? e.target.closest('[data-act]') : null;
  if (!el) return;
  const act = el.dataset.act;
  if (act === 'hp-close') { v5616CloseHeroProfile(); return; }
  if (act === 'hero-story') { const hid = el.dataset.hero || ''; v5616CloseHeroProfile(); v5615OpenHeroStory(hid); return; }
  if (act === 'hp-gear') {
    const cid = el.dataset.cid || state.hpCid; if (!cid || !compById(cid)) return;
    const inP = cid === 'karina' || mainPartyIds().indexOf(cid) >= 0;
    if (!inP) { try { toast('출격 편성 후 장비·가방에서 착용할 수 있어요', ''); } catch (err) {} return; }
    v5616CloseHeroProfile();
    state.bagWearer = cid; state.bagTab = 'equip'; openSheet('bag');
    return;
  }
}

/* ── 4. [일괄 합성] 최고 등급 결과 1회 대표 시네마틱 ──────────────────── */
function v5616BatchCine(r) {
  if (!r || !r.ok || !r.results || !r.results.length) return false;
  const RK = { common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, hidden: 5 };
  let best = null, bs = -1;
  for (const one of r.results) {
    if (!one || one.ok === false) continue;
    const rk = RK[one.rarity != null ? one.rarity : one.grade] || 0;
    const sc = rk * 10 + (one.success ? 5 : 0) + (one.forced ? 1 : 0);
    if (sc > bs) { bs = sc; best = one; }
  }
  if (!best) return false;
  state.lastBatchCine = { at: Date.now(), kind: best.kind, rarity: best.rarity, success: !!best.success, forced: !!best.forced, name: best.name || '', rounds: r.rounds || 0, from: 'batch' };
  return startFusionCine(best);
}

/* ── 5. 검증·디버그 API ── */
function v5616SetupApi(A) {
  A.v5616 = {
    version: 'v5.6.16',
    info: () => ({
      version: 'v5.6.16', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
      scripts: Array.from(document.querySelectorAll('script[src*="hideout"]')).map(x => x.getAttribute('src')),
      hasHideout: !!HIDEOUT, hideout: HIDEOUT ? HIDEOUT.info() : null,
      partyMax: PARTY_MAX, hpCid: state.hpCid || null, lastBatchCine: state.lastBatchCine || null
    }),
    hideout: {
      open: () => openHideoutRoom(), close: () => closeHideoutRoom(), isOpen: () => !!(HIDEOUT && HIDEOUT.isOpen()),
      info: () => (HIDEOUT ? HIDEOUT.info() : null),
      snapshot: () => (HIDEOUT && save ? HIDEOUT.snapshot(save, Date.now()) : null),
      panel: (open) => { if (!HIDEOUT) return false; HIDEOUT.togglePanel(open); return true; },
      setTier: (n) => { if (!HIDEOUT) return null; const t = HIDEOUT.setTier(save, n); try { HIDEOUT.applyTier(t); HIDEOUT.renderHud(); } catch (e) {} saveNow(); return t; },
      giveLumen: (n) => { save.lumen = (save.lumen || 0) + (Number(n) || 0); saveNow(); updateHud(); if (HIDEOUT) HIDEOUT.renderHud(); return save.lumen; },
      upgrade: () => { if (!HIDEOUT) return null; const r = HIDEOUT.upgrade(save); if (r.ok) { saveNow(); updateHud(); HIDEOUT.applyTier(r.tier); HIDEOUT.renderHud(); } return r; },
      buff: () => (HIDEOUT && save ? HIDEOUT.buffOf(save) : null),
      applyResidentExp: (e) => v5616ApplyResidentExp(e),
      residents: () => (HIDEOUT && save ? HIDEOUT.residentsOf(save).map(c => ({ id: c.id, name: c.name, key: c.key, lv: c.lv })) : []),
      tri: () => { const o = {}; for (const k of ['hideout_01_desk_opt', 'hideout_02_chair_opt', 'hideout_03_bed_opt', 'hideout_04_dummy_opt', 'hideout_05_treadmill_opt', 'hideout_06_bench_opt']) o[k] = 'assets/hideout/' + k + '.glb?v=5616'; return o; }
    },
    profile: {
      open: (cid, sum) => v5616OpenHeroProfile(cid, !!sum),
      close: () => v5616CloseHeroProfile(),
      info: () => {
        const m = document.getElementById('heroProfileModal'); const card = document.getElementById('heroProfileCard');
        if (!m || !card) return { open: false };
        const q = sel => Array.from(card.querySelectorAll(sel)).length;
        const txt = sel => { const x = card.querySelector(sel); return x ? x.innerText.replace(/\s+/g, ' ').trim() : ''; };
        return { open: !m.hidden, cid: card.getAttribute('data-cid'), key: card.getAttribute('data-key'), grade: card.getAttribute('data-grade'), hero: card.getAttribute('data-hero') || '', hasStory: card.getAttribute('data-story') === '1',
          sections: q('.hp-sec'), slots: q('.hp-slot'), bars: q('.hp-stat'), attrCells: q('.hp-attrs span'), storyLogline: txt('.hp-logline'), storyPast: txt('[data-hp-past] p'), storyMotive: txt('[data-hp-motive] p'), speechLines: q('[data-hp-speech] q'), cutinLine: txt('[data-hp-cutin] q'), rels: q('.hp-rel'),
          name: txt('.hp-name'), combatPower: txt('.hp-cpline b'), text: card.innerText.replace(/\s+/g, ' ').trim().slice(0, 900),
          cardRect: (() => { const r = card.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight }; })(),
          scroll: (() => { const st = card.querySelector('.hp-story'); return st ? { sh: st.scrollHeight, ch: st.clientHeight } : null; })() };
      }
    },
    autoParty: {
      fill: (by) => v5616AutoFillParty(by), fillExped: (by) => v5616AutoFillExped(by),
      info: () => ({ partyMax: PARTY_MAX, party: (save.party || []).slice(), bar: !!document.getElementById('partyAutoBar'), expedBar: !!document.getElementById('expedAutoBar'), buttons: Array.from(document.querySelectorAll('#partyAutoBar .pauto-btn, #expedAutoBar .pauto-btn')).map(b => b.textContent.trim()) })
    },
    nav: {
      stats: () => ({ astar: navStats.astar, escape: navStats.escape, stuck: navStats.stuck, snaps: navStats.snaps, lastPathLen: navStats.lastPathLen, lastPathMs: navStats.lastPathMs, log: navStats.log.slice(-8), navReady: NAV_READY, navW: NAV_W, navH: NAV_H, clear: NAV_CLEAR }),
      path: (x0, z0, x1, z1) => { const p = navFindPath(x0, z0, x1, z1, UNIT_COL_R); return p ? p.map(q => ({ x: +q.x.toFixed(2), z: +q.z.toFixed(2) })) : null; }
    },
    fusion: {
      lastBatch: () => state.lastBatchCine || null,
      start: (kind, success, grade, rarity, name) => { try { return startFusionCine({ kind: kind || 'av', success: success !== false, grade: grade || 'common', rarity: rarity || 'uncommon', name: name || '테스트', ok: true }); } catch (e) { return false; } }
    }
  };
}
'''
rep("boot();\n})();\n</script>", JS + "\nboot();\n})();\n</script>", 1, 'v5616-js-block')

print('patch_5616.py: OK —', len(changes), 'replacements')
open(P, 'w', encoding='utf-8').write(s)
print('written', P, orig_len, '->', len(s))
