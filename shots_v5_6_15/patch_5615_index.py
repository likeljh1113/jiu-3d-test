#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 패치 — index.html
   · 버전 배지/타이틀 3D · v5.6.15 · 새 자산 ?v=5615 로드 (jiu3d_hero_stories_15.js · jiu3d_hero_stories_ui.js)
   · ① 스토리 도감 [영웅 서사] 탭 신설 (고유 영웅 15인 목록 + 상세 카드)
   · ② [동료] 상세에 이명 + 한 줄 서사 + [서사 보기] (고유 영웅 15인만 · 보급 유닛 미노출)
   · ③ 소환 컷인/결과 자막에 cutin.line (고유 영웅 15인만) + 말풍선 speech.pre_battle / casual 합류
   · 기존 v5.6.14 기능은 그대로 (폴백·2D 대성당·v5.6.13 스모크) — 변경 최소 침습
"""
import re, sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
p = f'{ROOT}/index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)
changes = []

def rep(old, new, count=1, label=''):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count} occurrence(s), found {n}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ── 1. 버전 문자열 (사용자 표시 4곳) ──
rep('<title>《JIU ONLINE》 3D · v5.6.14 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.15 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.14</span>', '<span class="hud-badge">3D · v5.6.15</span>', 1, 'hud-badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.14</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.15</div>', 1, 'sheet-kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.14 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.14 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.15 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.15 · ' + label);", 1, 'doc-title')

# ── 2. 스크립트 include (cathedral_2d_v5614.js 뒤 · ?v=5615) ──
rep('<script src="assets/cathedral_2d_v5614.js?v=5614"></script>',
    '<script src="assets/cathedral_2d_v5614.js?v=5614"></script>\n'
    '<!-- v5.6.15: 고유 영웅 15인 「영웅 서사」 데이터 + 도감 UI · 말투/컷인 대사 직결 (0 크레딧 · ?v=5615) -->\n'
    '<script src="assets/jiu3d_hero_stories_15.js?v=5615"></script>\n'
    '<script src="assets/jiu3d_hero_stories_ui.js?v=5615"></script>', 1, 'script-include')

# ── 3. CSS (head 끝 직전) ──
CSS = r'''<!-- v5.6.15: 영웅 서사 도감(고유 영웅 15인) · 동료 상세 직결 · 소환 컷인 대사 · 말풍선 말투 (0 크레딧 · ?v=5615) -->
<style id="v5615Css">
/* ═════════════ v5.6.15 — 영웅 서사 도감 · 소환 컷인 자막 · 동료 상세 직결 (0 크레딧) ═════════════ */
.sheet.hs-hero-mode{max-width:1120px;width:min(96vw,1120px);height:88vh;max-height:88vh;padding:8px 10px calc(env(safe-area-inset-bottom,0px) + 8px)}
.sheet.hs-hero-mode .sheet-head{margin-bottom:4px}
.sheet.hs-hero-mode .sheet-body{flex:1;min-height:0;padding-bottom:2px}
.hs-tabs{display:inline-flex;gap:4px;margin-left:auto;margin-right:2px;flex:0 0 auto}
.hs-tab{min-height:34px;padding:0 11px;border-radius:10px;border:1px solid rgba(200,155,60,.36);background:rgba(15,20,22,.85);color:#cbbf9f;font:inherit;font-size:12px;font-weight:800;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:4px;-webkit-tap-highlight-color:transparent}
.hs-tab.on{background:linear-gradient(180deg,#5a4418,#2f2410);color:#ffe9a8;border-color:#f2ce6e;box-shadow:0 0 12px -4px rgba(242,206,110,.7)}
.hs-tab b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:10px;color:#8ff5d6}
.hs-heroes{display:flex;flex-direction:column;gap:6px;min-width:0}
.hs-hhead{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:0 2px}
.hs-ht{display:flex;flex-direction:column;gap:0;min-width:0}
.hs-hkick{font-size:9.5px;font-weight:800;letter-spacing:.14em;color:#8ff5d6}
.hs-htitle{font-family:Hahmlet,Pretendard,serif;font-size:17px;font-weight:800;color:#f2ce6e;line-height:1.15}
.hs-chips{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}
.hs-chip{min-height:28px;padding:0 9px;border-radius:999px;border:1px solid rgba(200,155,60,.34);background:rgba(13,19,21,.8);color:#cbbf9f;font:inherit;font-size:10.5px;font-weight:800;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}
.hs-chip b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:9.5px;color:#8ff5d6;margin-left:3px}
.hs-chip.on{border-color:var(--hsc,#f2ce6e);color:#0e1216;background:linear-gradient(180deg,#ffe9a8,#c8a45c);box-shadow:0 0 12px -5px var(--hsc,#f2ce6e)}
.hs-chip.on b{color:#4a3410}
.hs-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;padding:2px 0 6px}
@media (max-width:1000px){.hs-grid{grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}}
@media (max-width:640px){.hs-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
.hs-card{position:relative;display:flex;flex-direction:column;justify-content:flex-end;aspect-ratio:3/3.8;min-width:0;width:100%;padding:0;border-radius:10px;overflow:hidden;cursor:pointer;font:inherit;text-align:left;color:#e9e3d3;-webkit-tap-highlight-color:transparent;
  border:1px solid color-mix(in srgb,var(--hsc,#ffd25a) 48%,transparent);
  background:radial-gradient(120% 80% at 50% 0%,color-mix(in srgb,var(--hsc,#ffd25a) 22%,#0a1016) 0%,#070b11 62%,#05080c 100%);
  box-shadow:0 4px 16px rgba(0,0,0,.45),inset 0 0 22px -12px var(--hsc,#ffd25a)}
.hs-card:hover{border-color:var(--hsc,#ffd25a);transform:translateY(-1px)}
.hs-card:active{transform:none}
.hs-card:focus-visible{outline:2px solid var(--hsc,#ffd25a);outline-offset:1px}
.hs-card-art{position:absolute;inset:0;display:block;overflow:hidden}
.hs-card-art img{width:100%;height:100%;object-fit:cover;object-position:50% 16%;display:block;filter:drop-shadow(0 6px 10px rgba(0,0,0,.5));transition:transform .25s}
.hs-card:hover .hs-card-art img{transform:scale(1.035)}
.hs-card.is-preview .hs-card-art img{filter:grayscale(.32) brightness(.74) saturate(.82) drop-shadow(0 6px 10px rgba(0,0,0,.5))}
.hs-card-shade{position:absolute;inset:0;display:block;pointer-events:none;background:linear-gradient(180deg,rgba(4,7,11,.04) 0%,rgba(4,7,11,0) 36%,rgba(4,7,11,.80) 66%,rgba(4,7,11,.97) 100%)}
.hs-card-top{position:absolute;left:5px;right:5px;top:5px;display:flex;align-items:center;justify-content:space-between;gap:3px;z-index:2;pointer-events:none}
.hs-grade{display:inline-flex;align-items:center;font-size:8.5px;font-weight:900;letter-spacing:.1em;line-height:1;padding:3px 6px;border-radius:5px;color:#0c1014;background:var(--hsc,#ffd25a);box-shadow:0 0 10px -2px var(--hsc,#ffd25a);white-space:nowrap}
.hs-own{display:inline-flex;align-items:center;font-size:8.5px;font-weight:800;letter-spacing:.02em;line-height:1;padding:3px 5px;border-radius:5px;border:1px solid rgba(255,255,255,.22);color:#cfd6e2;background:rgba(6,10,14,.74);white-space:nowrap}
.hs-own.is-owned{border-color:rgba(242,206,110,.78);color:#ffe9a8;background:rgba(40,30,10,.78)}
.hs-card-info{position:relative;z-index:2;display:flex;flex-direction:column;gap:1px;padding:0 7px 7px;min-width:0;pointer-events:none}
.hs-card-name{font-family:Hahmlet,Pretendard,serif;font-size:14px;font-weight:800;color:#fff3c4;text-shadow:0 1px 4px #000;line-height:1.14;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hs-card-title{font-size:9.5px;font-weight:800;color:var(--hsc,#ffd25a);letter-spacing:-.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 1px 2px #000}
.hs-card-log{font-size:9px;line-height:1.34;color:#d3dcd6;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}
.hs-note{font-size:10px;color:#8fa39a;line-height:1.45;padding:0 2px}
/* ── 상세 카드 ── */
.hs-detail{display:flex;flex-direction:column;gap:8px;min-width:0}
.hs-dhead{display:flex;gap:10px;align-items:stretch;padding:8px;border-radius:12px;
  border:1px solid color-mix(in srgb,var(--hsc,#ffd25a) 55%,transparent);
  background:linear-gradient(100deg,color-mix(in srgb,var(--hsc,#ffd25a) 16%,#0a1118) 0%,#0a1016 46%,#080c11 100%);
  box-shadow:inset 0 0 24px -14px var(--hsc,#ffd25a)}
.hs-dart{flex:0 0 118px;width:118px;height:156px;border-radius:10px;overflow:hidden;position:relative;border:1px solid rgba(255,255,255,.08);
  background:radial-gradient(90% 70% at 50% 12%,color-mix(in srgb,var(--hsc,#ffd25a) 28%,#0b1118),#06090d 78%)}
.hs-dart img{width:100%;height:100%;object-fit:cover;object-position:50% 14%;display:block}
.hs-dinfo{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:3px}
.hs-dtop{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.hs-back{min-height:30px;padding:0 10px;font-size:10.5px;border-radius:8px}
.hs-dname{font-family:Hahmlet,Pretendard,serif;font-size:25px;font-weight:800;line-height:1.05;color:#fff3c4;text-shadow:0 0 16px color-mix(in srgb,var(--hsc,#ffd25a) 55%,transparent)}
.hs-dtitle{font-size:13px;font-weight:800;color:var(--hsc,#ffd25a);letter-spacing:-.01em}
.hs-dsub{font-size:10.5px;color:#9fb0a6;line-height:1.45;word-break:keep-all}
.hs-dlog{font-size:12px;line-height:1.5;color:#eaf2ec;font-weight:700;word-break:keep-all}
.hs-dnote{font-size:10px;color:#8fa39a;margin-top:auto;line-height:1.4}
.hs-dgrid{display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,.88fr);gap:8px;align-items:start}
.hs-col{display:flex;flex-direction:column;gap:8px;min-width:0}
.hs-sec{border:1px solid rgba(200,155,60,.24);border-radius:11px;background:rgba(13,19,21,.78);padding:8px 10px 9px;min-width:0}
.hs-sec h4{margin:0 0 4px;font-size:10.5px;font-weight:900;letter-spacing:.1em;color:#f2ce6e;display:flex;align-items:center;gap:5px}
.hs-sec h4::before{content:"";width:5px;height:5px;border-radius:50%;background:var(--hsc,#ffd25a);box-shadow:0 0 8px var(--hsc,#ffd25a);flex:0 0 auto}
.hs-sec p{margin:0;font-size:12px;line-height:1.62;color:#dfe9e4;word-break:keep-all;overflow-wrap:anywhere}
.hs-kv{display:flex;gap:6px;margin-top:4px;min-width:0}
.hs-kv>span{flex:0 0 54px;font-size:10px;font-weight:800;color:#8ff5d6;padding-top:2px;line-height:1.4}
.hs-kv>p{flex:1 1 auto;font-size:11px;line-height:1.52;color:#cfd8d2;margin:0}
.hs-speech{display:flex;gap:6px;padding:5px 0;border-top:1px dashed rgba(200,155,60,.16);min-width:0}
.hs-speech:first-of-type{border-top:0;padding-top:1px}
.hs-speech>span{flex:0 0 74px;font-size:9.5px;font-weight:800;color:#8ff5d6;padding-top:2px;letter-spacing:-.02em;line-height:1.35}
.hs-speech q{flex:1 1 auto;font-size:11.5px;line-height:1.55;color:#edf4ef;quotes:"「" "」";word-break:keep-all;overflow-wrap:anywhere}
.hs-speech.star q{color:#fff3c4;font-weight:800}
.hs-rel{padding:5px 0;border-top:1px dashed rgba(200,155,60,.16);min-width:0}
.hs-rel:first-of-type{border-top:0;padding-top:1px}
.hs-rel-h{display:flex;align-items:center;gap:5px;flex-wrap:wrap;font-size:10px}
.hs-rel-h b{font-size:11.5px;font-weight:800;color:var(--rc,#ffd25a)}
.hs-rel-h em{font-style:normal;color:#cfd8d2;font-weight:700}
.hs-rel-h i{font-style:normal;font-size:8.5px;font-weight:900;color:#0b0f13;background:var(--rc,#cfd6e2);border-radius:4px;padding:1px 5px;line-height:1.4}
.hs-rel-jump{font:inherit;font-size:10.5px;font-weight:800;color:#8ff5d6;background:rgba(20,62,56,.5);border:1px solid rgba(110,235,215,.4);border-radius:6px;padding:1px 6px;cursor:pointer}
.hs-rel p{margin:2px 0 0;font-size:10.5px;line-height:1.5;color:#b9c6bd;word-break:keep-all;overflow-wrap:anywhere}
.hs-cutin-quote{margin:2px 0 5px;font-family:Hahmlet,Pretendard,serif;font-size:17px;font-weight:800;line-height:1.35;color:#fff6dc;text-shadow:0 0 14px color-mix(in srgb,var(--hsc,#ffd25a) 50%,transparent);word-break:keep-all}
.hs-cutin-quote::before{content:"「";color:var(--hsc,#ffd25a)}
.hs-cutin-quote::after{content:"」";color:var(--hsc,#ffd25a)}
.hs-cmeta{font-size:10px;line-height:1.5;color:#9fb0a6;margin-top:2px;word-break:keep-all}
.hs-cmeta b{color:#cfd8d2;font-weight:800}
/* ── ② [동료] 상세 — 이명 + 한 줄 서사 + [서사 보기] (고유 영웅 15인만) ── */
.rd-story{display:flex;align-items:center;gap:7px;margin-top:2px;padding:5px 7px;border-radius:9px;min-width:0;
  border:1px solid color-mix(in srgb,var(--hsc,#ffd25a) 52%,transparent);
  background:linear-gradient(90deg,color-mix(in srgb,var(--hsc,#ffd25a) 10%,#0a1016),rgba(10,16,22,.72))}
.rd-story-l{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}
.rd-story-title{font-family:Hahmlet,Pretendard,serif;font-size:12.5px;font-weight:800;color:var(--hsc,#ffd25a);line-height:1.25}
.rd-story-log{font-size:10px;line-height:1.4;color:#cfd8d2;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:keep-all}
.hs-story-btn{flex:0 0 auto;min-height:32px;padding:0 10px;font-size:11px;border-color:var(--hsc,#ffd25a)!important;color:#fff3c4;font-weight:800}
/* ── ③ 소환 컷인/결과 자막 (고유 영웅 15인) ── */
#summonCine .sc-cutin{display:none!important;position:absolute;left:50%;bottom:6%;transform:translateX(-50%);z-index:6;width:min(90%,980px);text-align:center;pointer-events:none;padding:10px 24px 12px;border-radius:14px;--hsc:#ffd25a;
  background:linear-gradient(180deg,rgba(3,5,9,0) 0%,rgba(3,5,9,.66) 30%,rgba(3,5,9,.86) 100%)}
#summonCine.stage .sc-cutin:not([hidden]){display:block!important;animation:scCutinIn .7s cubic-bezier(.2,.8,.25,1) both}
#summonCine .sc-cutin b{display:block;font-size:15px;font-weight:900;letter-spacing:.12em;color:var(--hsc);text-shadow:0 0 14px var(--hsc),0 2px 4px #000;line-height:1.25}
#summonCine .sc-cutin span{display:block;font-size:11px;font-weight:800;letter-spacing:.14em;color:#e8dfc8;text-shadow:0 1px 3px #000;margin-top:1px}
#summonCine .sc-cutin-line{margin-top:6px;font-family:Hahmlet,Pretendard,serif;font-size:clamp(18px,2.4vw,28px);font-weight:800;line-height:1.28;color:#fff6dc;text-shadow:0 0 18px var(--hsc),0 2px 5px #000;word-break:keep-all}
#summonCine .sc-cutin-line::before{content:"「";color:var(--hsc);margin-right:2px}
#summonCine .sc-cutin-line::after{content:"」";color:var(--hsc);margin-left:2px}
@keyframes scCutinIn{0%{opacity:0;transform:translateX(-50%) translateY(14px) scale(.96)}100%{opacity:1;transform:translateX(-50%) translateY(0) scale(1)}}
.hs-summonline{display:flex;align-items:center;gap:7px;flex-wrap:wrap;padding:5px 10px 6px;border-radius:10px;border:1px solid var(--hsc,#ffd25a);background:linear-gradient(90deg,rgba(10,14,20,.94),rgba(10,14,20,.72));box-shadow:inset 0 0 18px -8px var(--hsc,#ffd25a);font-size:11.5px;line-height:1.35}
.hs-summonline .hs-sl-g{font-size:9.5px;font-weight:900;letter-spacing:.08em;color:#0c1014;background:var(--hsc,#ffd25a);border-radius:5px;padding:1px 5px;line-height:1.4}
.hs-summonline .hs-sl-name{font-family:Hahmlet,Pretendard,serif;font-size:14px;font-weight:800;color:#fff3c4}
.hs-summonline .hs-sl-title{font-size:11px;font-weight:800;color:var(--hsc,#ffd25a)}
.hs-summonline .hs-sl-q{margin-left:auto;font-family:Hahmlet,Pretendard,serif;font-size:13px;font-weight:800;color:#fff6dc;text-shadow:0 0 10px rgba(255,220,140,.45);word-break:keep-all}
.hs-summonline .hs-sl-q::before{content:"「";color:var(--hsc,#ffd25a)}
.hs-summonline .hs-sl-q::after{content:"」";color:var(--hsc,#ffd25a)}
@media (max-width:720px){.hs-dgrid{grid-template-columns:1fr}.hs-dart{flex-basis:96px;width:96px;height:128px}.hs-dname{font-size:21px}}
@media (max-height:560px){.sheet.hs-hero-mode{height:94vh;max-height:94vh}.hs-dart{flex-basis:92px;width:92px;height:122px}.hs-dname{font-size:21px}.hs-dlog{font-size:11px}.hs-dgrid{gap:6px}.hs-sec{padding:6px 8px 7px}}
</style>
'''
rep('</head>', CSS + '</head>', 1, 'css-block')

# ── 4. #summonCine 컷인 자막 DOM ──
rep('  <div class="sc-grade" id="scGrade"><b id="scGradeName"></b><span id="scGradeSub"></span></div>',
    '  <div class="sc-grade" id="scGrade"><b id="scGradeName"></b><span id="scGradeSub"></span></div>\n'
    '  <!-- v5.6.15: 고유 영웅 15인 소환 컷인 대사 (cutin.line) -->\n'
    '  <div class="sc-cutin" id="scCutin" hidden aria-live="polite"><b id="scCutinName"></b><span id="scCutinTitle"></span><div class="sc-cutin-line" id="scCutinLine"></div></div>',
    1, 'sc-cutin-dom')

# ── 5. renderSheet — hs-hero-mode 클래스 토글 ──
rep("  if (sheetEl) sheetEl.classList.toggle('roster-mode', sh === 'roster');   // v5.6.7: 동료 로스터 컴팩트 카드 그리드 (5~6열)",
    "  if (sheetEl) sheetEl.classList.toggle('roster-mode', sh === 'roster');   // v5.6.7: 동료 로스터 컴팩트 카드 그리드 (5~6열)\n"
    "  if (sheetEl) sheetEl.classList.toggle('hs-hero-mode', sh === 'story' && state.storyTab === 'heroes');   // v5.6.15: 영웅 서사 도감 넓은 시트",
    1, 'sheet-hs-class')

# ── 6. renderSheet — 소환 결과 자막 라인 ──
rep("    const res = state.lastPull || [];\n    if (res.length) {\n      const lf = state.summonFx;",
    "    const res = state.lastPull || [];\n"
    "    if (res.length) { try { html += v5615SummonResultCutinHtml(res); } catch (e) {} }   // v5.6.15: 고유 영웅 15인 소환 결과 자막 (cutin.line)\n"
    "    if (res.length) {\n      const lf = state.summonFx;",
    1, 'summon-result-line')

# ── 7. renderSheet — [동료] 상세 직결 (이명 + 한 줄 서사 + [서사 보기]) ──
rep("          '<div class=\"rd-trait\">' + emblemOf(T) + ' <b>«' + escHtml(T.name) + '»</b>' + (compLocked(openC.id) ? ' · <span style=\"color:#ffe08a\">잠금 ON</span>' : '') + '</div>' +\n"
    "          '<div class=\"rd-actions\">' +",
    "          '<div class=\"rd-trait\">' + emblemOf(T) + ' <b>«' + escHtml(T.name) + '»</b>' + (compLocked(openC.id) ? ' · <span style=\"color:#ffe08a\">잠금 ON</span>' : '') + '</div>' +\n"
    "          v5615RosterStoryHtml(openC) +   /* v5.6.15: 고유 영웅 15인만 — 이명 + 한 줄 서사 + [서사 보기] (보급 유닛 미노출) */\n"
    "          '<div class=\"rd-actions\">' +",
    1, 'roster-story')

# ── 8. renderStorySheet — [이야기 수첩] / [영웅 서사] 탭 + 영웅 서사 분기 ──
rep("  sheetTabs.innerHTML = '<h2 class=\"sheet-title big\" style=\"margin:0;font-size:20px\">📖 스토리</h2><span class=\"hud-sub\" style=\"margin-left:6px\">대화 · 관계 · 사건 타임라인</span>';\n"
    "  if (!P || !m) { sheetBody.innerHTML = '<div class=\"pm-empty\">스토리 모듈을 불러오지 못했어요.</div>'; sheetFoot.innerHTML = '<button class=\"btn primary\" type=\"button\" data-act=\"close\">닫기</button>'; return; }",
    "  /* v5.6.15 — 스토리 도감 탭: [이야기 수첩] (기존 그대로) / [영웅 서사] (고유 영웅 15인 신설) */\n"
    "  const hsTab = (state.storyTab === 'heroes') ? 'heroes' : 'codex';\n"
    "  const _hsN = (window.JIU3D_HERO_STORY_UI && window.JIU3D_HERO_STORY_UI.ready()) ? window.JIU3D_HERO_STORY_UI.all().length : 15;\n"
    "  sheetTabs.innerHTML = '<h2 class=\"sheet-title big\" style=\"margin:0;font-size:20px\">📖 스토리</h2><span class=\"hud-sub\" style=\"margin-left:6px\">대화 · 관계 · 사건 타임라인</span>' +\n"
    "    '<span class=\"hs-tabs\" role=\"tablist\" aria-label=\"스토리 도감 탭\">' +\n"
    "      '<button class=\"hs-tab' + (hsTab === 'codex' ? ' on' : '') + '\" type=\"button\" role=\"tab\" aria-selected=\"' + (hsTab === 'codex') + '\" data-act=\"story-tab\" data-tab=\"codex\">이야기 수첩</button>' +\n"
    "      '<button class=\"hs-tab' + (hsTab === 'heroes' ? ' on' : '') + '\" type=\"button\" role=\"tab\" aria-selected=\"' + (hsTab === 'heroes') + '\" data-act=\"story-tab\" data-tab=\"heroes\">영웅 서사 <b>' + _hsN + '</b></button>' +\n"
    "    '</span>';\n"
    "  if (hsTab === 'heroes') {\n"
    "    const HU = window.JIU3D_HERO_STORY_UI;\n"
    "    if (!HU || !HU.ready()) { sheetBody.innerHTML = '<div class=\"pm-empty\">영웅 서사 모듈을 불러오지 못했어요.</div>'; sheetFoot.innerHTML = '<button class=\"btn primary\" type=\"button\" data-act=\"close\">닫기</button>'; return; }\n"
    "    const owned = v5615OwnedHeroKeys();\n"
    "    const openId = (state.heroStoryOpen && HU.get(state.heroStoryOpen)) ? state.heroStoryOpen : null;\n"
    "    sheetBody.innerHTML = HU.sheetHtml({ owned: owned, filter: state.heroStoryFilter || 'all', openId: openId });\n"
    "    try { sheetBody.scrollTop = 0; } catch (e) {}\n"
    "    if (openId) {\n"
    "      const _h = HU.get(openId);\n"
    "      sheetFoot.innerHTML = '<span class=\"hud-sub\">' + escHtml(_h.name) + ' · «' + escHtml(_h.title) + '» · 영웅 서사 ' + (owned.indexOf(openId) >= 0 ? '보유' : '미리보기') + '</span><button class=\"btn\" type=\"button\" data-act=\"hs-back\">← 영웅 목록</button><button class=\"btn primary\" type=\"button\" data-act=\"close\">닫기</button>';\n"
    "    } else {\n"
    "      sheetFoot.innerHTML = '<span class=\"hud-sub\">고유 영웅 15인 · 히든 3 · 전설 5 · 영웅 7 · 보급 유닛 제외</span><button class=\"btn primary\" type=\"button\" data-act=\"close\">닫기</button>';\n"
    "    }\n"
    "    return;\n"
    "  }\n"
    "  if (!P || !m) { sheetBody.innerHTML = '<div class=\"pm-empty\">스토리 모듈을 불러오지 못했어요.</div>'; sheetFoot.innerHTML = '<button class=\"btn primary\" type=\"button\" data-act=\"close\">닫기</button>'; return; }",
    1, 'renderStorySheet-tabs')

# ── 9. sheetBody 클릭 — 영웅 서사 동작 ──
rep("  const el = e.target.closest('[data-act]');\n  if (!el) return;\n  const act = el.dataset.act;\n  /* v5.6.7 — 동료 로스터 카드 그리드 동작 */",
    "  const el = e.target.closest('[data-act]');\n  if (!el) return;\n  const act = el.dataset.act;\n"
    "  /* v5.6.15 — 영웅 서사(고유 영웅 15인) 상세 · 목록 · 필터 · 동료 상세 [서사 보기] 직결 */\n"
    "  if (act === 'hs-open') { v5615OpenHeroStory(el.dataset.hero || ''); return; }\n"
    "  if (act === 'hs-back') { state.heroStoryOpen = null; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return; }\n"
    "  if (act === 'hs-filter') { state.heroStoryFilter = el.dataset.grade || 'all'; state.heroStoryOpen = null; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return; }\n"
    "  if (act === 'hero-story') { v5615OpenHeroStory(el.dataset.hero || ''); return; }\n"
    "  /* v5.6.7 — 동료 로스터 카드 그리드 동작 */",
    1, 'sheetBody-acts')

# ── 10. v56SheetAct — 상단 시트 탭(story-tab) ──
rep("function v56SheetAct(act, el) {\n  if (!act) return false;",
    "function v56SheetAct(act, el) {\n  if (!act) return false;\n"
    "  if (act === 'story-tab') { state.storyTab = (el.dataset.tab === 'heroes') ? 'heroes' : 'codex'; state.heroStoryOpen = null; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return true; }   // v5.6.15: 스토리 도감 [이야기 수첩] ↔ [영웅 서사]",
    1, 'v56SheetAct-story-tab')

# ── 11. closeSheet — 상세 닫기 초기화 ──
rep("function closeSheet() {\n  state.sheet = null; state.pickSlot = -1;",
    "function closeSheet() {\n  state.sheet = null; state.pickSlot = -1; state.heroStoryOpen = null;   // v5.6.15: 영웅 서사 상세 초기화",
    1, 'closeSheet')

# ── 12. sayBubble — 고유 영웅 15인 말투 합류 ──
rep("  let pool = SPEECH_LINES[pers] && SPEECH_LINES[pers][key];\n"
    "  if (!pool || !pool.length) return false;\n"
    "  /* v5.6.2 (#56868 · 2497): 리더 본인이 자기에게 «리더님 뒤를 지킨다» 고 말하는 모순 제거 — 리더는 «리더» 호칭 멘트 제외 */\n"
    "  if (u.isLeader) { pool = pool.filter(l => l.indexOf('리더님') < 0 && l.indexOf('리더') < 0); if (!pool.length) return false; }\n"
    "  const line = pool[Math.floor(Math.random() * pool.length)];",
    "  /* v5.6.15 — 고유 영웅 15인 말투 합류: 전투 직전(start)=pre_battle · 평상시(casual)=casual (보급 유닛은 기존 그대로) */\n"
    "  let heroLine = null;\n"
    "  try { const HU = window.JIU3D_HERO_STORY_UI; if (HU) heroLine = HU.bubbleLine(u.comp, key); } catch (e) {}\n"
    "  let pool = SPEECH_LINES[pers] && SPEECH_LINES[pers][key];\n"
    "  if (!heroLine) {\n"
    "    if (!pool || !pool.length) return false;\n"
    "    /* v5.6.2 (#56868 · 2497): 리더 본인이 자기에게 «리더님 뒤를 지킨다» 고 말하는 모순 제거 — 리더는 «리더» 호칭 멘트 제외 */\n"
    "    if (u.isLeader) { pool = pool.filter(l => l.indexOf('리더님') < 0 && l.indexOf('리더') < 0); if (!pool.length) return false; }\n"
    "  }\n"
    "  const line = heroLine || pool[Math.floor(Math.random() * pool.length)];",
    1, 'sayBubble')

# ── 13. updateBubbles — 안전구역 평상시 말풍선 틱 ──
rep("function updateBubbles(now) {\n  const layer = document.getElementById('speechLayer'); if (!layer) return;",
    "function updateBubbles(now) {\n  try { v5615CasualBubbleTick(now); } catch (e) {}   // v5.6.15: 고유 영웅 15인 안전구역 평상시 말풍선 (casual)\n  const layer = document.getElementById('speechLayer'); if (!layer) return;",
    1, 'updateBubbles-tick')

# ── 14. startSummonCine — 컷인 대사 자막 세팅 ──
rep("  document.getElementById('scGradeName').textContent = G.name;\n  document.getElementById('scGradeSub').textContent = best.name + (best.doppel ? ' · 성좌의 도플갱어' : '');",
    "  document.getElementById('scGradeName').textContent = G.name;\n  document.getElementById('scGradeSub').textContent = best.name + (best.doppel ? ' · 성좌의 도플갱어' : '');\n"
    "  try { v5615ApplySummonCutin(best, out); } catch (e) {}   // v5.6.15: 고유 영웅 15인 소환 컷인 대사 (cutin.line)",
    1, 'startSummonCine-cutin')

# ── 15. API 노출 (v5614SetupApi 뒤) ──
rep("  try { v5614SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5614Api:' + (e && e.message)); } catch (e2) {} }",
    "  try { v5614SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5614Api:' + (e && e.message)); } catch (e2) {} }\n"
    "  try { v5615SetupApi(A); } catch (e) { try { window.__errors && window.__errors.push('v5615Api:' + (e && e.message)); } catch (e2) {} }",
    1, 'v5615-api-call')

# ── 16. v5.6.15 JS 블록 (boot 직전) ──
V5615_JS = r'''
/* ═════════════ v5.6.15 — 고유 영웅 15인 「영웅 서사」 도감 · 동료 상세 직결 · 소환 컷인 대사 · 말풍선 말투 (0 크레딧 · ?v=5615) ═════════════ */
function v5615OwnedHeroKeys() {
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.ready()) return [];
  const out = [], seen = {};
  for (const c of ((typeof save !== 'undefined' && save && save.owned) || [])) {
    if (!c || !c.key || seen[c.key]) continue;
    if (HU.hasKey(c.key)) { seen[c.key] = true; out.push(c.key); }
  }
  return out;
}
function v5615OpenHeroStory(id) {
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.get(id)) return false;
  state.storyTab = 'heroes'; state.heroStoryOpen = id; state.heroStoryFilter = 'all';
  if (state.sheet !== 'story') openSheet('story'); else { renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} }
  return true;
}
function v5615RosterStoryHtml(c) {
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.ready() || !c) return '';
  return HU.rosterStoryHtml(c);
}
function v5615BestHeroComp(list) {
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.ready()) return null;
  let best = null, br = -1;
  const RK = { hidden: 5, legend: 4, epic: 3 };
  for (const c of (list || [])) {
    if (!c || !c.key) continue;
    const h = HU.get(c.key); if (!h) continue;
    const r = RK[h.grade_key] || 0;
    if (r > br) { br = r; best = { comp: c, hero: h }; }
  }
  return best;
}
function v5615ApplySummonCutin(best, out) {
  const el = document.getElementById('scCutin');
  const nmEl = document.getElementById('scCutinName'), ttEl = document.getElementById('scCutinTitle'), lnEl = document.getElementById('scCutinLine');
  const list = [best].concat((out || []).filter(c => c && c !== best));
  const hit = v5615BestHeroComp(list);
  if (!el) return null;
  if (!hit) {
    el.hidden = true; el.removeAttribute('data-hero');
    if (nmEl) nmEl.textContent = ''; if (ttEl) ttEl.textContent = ''; if (lnEl) lnEl.textContent = '';
    state.v5615Cutin = null;
    return null;
  }
  const h = hit.hero, HU = window.JIU3D_HERO_STORY_UI;
  el.hidden = false; el.setAttribute('data-hero', h.id); el.style.setProperty('--hsc', h.grade_color || '#ffd25a');
  if (nmEl) nmEl.textContent = h.name + ' · ' + HU.gradeKr(h);
  if (ttEl) ttEl.textContent = '«' + h.title + '»';
  if (lnEl) lnEl.textContent = h.cutin.line;   /* 히든 3인 공식 문구 문자 단위 일치 (원문 그대로) */
  state.v5615Cutin = { hero: h.id, name: h.name, title: h.title, grade: h.grade_key, color: h.grade_color || '#ffd25a', line: h.cutin.line, from: 'summon-cine' };
  return state.v5615Cutin;
}
function v5615SummonResultCutinHtml(res) {
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.ready() || !res || !res.length) return '';
  const hit = v5615BestHeroComp(res); if (!hit) return '';
  const h = hit.hero;
  return '<div class="hs-summonline" id="summonHeroLine" data-hero="' + escHtml(h.id) + '" style="--hsc:' + (h.grade_color || '#ffd25a') + '">' +
    '<span class="hs-sl-g">' + escHtml(HU.gradeKr(h)) + '</span>' +
    '<b class="hs-sl-name">' + escHtml(h.name) + '</b>' +
    '<span class="hs-sl-title">«' + escHtml(h.title) + '»</span>' +
    '<span class="hs-sl-q" id="summonHeroQuote">' + escHtml(h.cutin.line) + '</span></div>';
}
let _v5615CasualAt = 0;
function v5615CasualBubbleTick(now) {
  if (!state.playing || state.view !== 'battle') return false;
  if (now - _v5615CasualAt < 8000) return false;
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.ready()) return false;
  for (const u of partyUnits) {
    if (!u || !u.comp || !u.alive) continue;
    const line = HU.bubbleLine(u.comp, 'casual'); if (!line) continue;
    if (!safeZoneAtWorld(u.x, u.z)) continue;
    if (u._bubble && now <= u._bubble.until) continue;
    if (u.target) continue;
    _v5615CasualAt = now;
    const pers = traitPersona(u.comp);
    u._bubble = { text: line, pers, key: 'casual', until: now + 3600, who: u.comp.name };
    u._bubbleAt = now; _speechLastAny = now;
    state.aiStats.bubbles = (state.aiStats.bubbles || 0) + 1;
    state.lastBubble = { who: u.comp.name, pers, key: 'casual', text: line, at: Date.now() };
    if (!state.bubbleLog) state.bubbleLog = [];
    state.bubbleLog.push(state.lastBubble); if (state.bubbleLog.length > 30) state.bubbleLog.shift();
    return true;
  }
  return false;
}
function v5615GrantHero(id) {
  const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
  if (!HU || !HU.ready()) return null;
  const h = HU.get(id); if (!h) return null;
  const have = (save.owned || []).find(c => c && c.key === h.id);
  if (have) return have;
  let comp = null;
  try { comp = buildCompanion({ grade: h.grade_key, key: h.id, name: h.name }); } catch (e) {}
  if (!comp) return null;
  comp.key = h.id; comp.name = h.name; comp.grade = h.grade_key; comp.sex = (h.sex === '여' ? 'f' : 'm');
  comp.named = true; comp.title = h.title; comp.job = h.job;
  if (MODELS[h.id] && MODELS[h.id].cm) comp.cm = MODELS[h.id].cm;
  comp._placed = false;
  save.owned.push(comp);
  try { recalcComp(comp); } catch (e) {}
  saveNow(); updateHud();
  return comp;
}
function v5615SetupApi(A) {
  A.v5615 = {
    version: 'v5.6.15',
    info: () => {
      const HU = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORY_UI : null;
      const D = (typeof window !== 'undefined') ? window.JIU3D_HERO_STORIES_15 : null;
      return { version: 'v5.6.15', hasData: !!D, hasUI: !!(HU && HU.ready()), dataVersion: D ? D.version : null,
        heroes: (HU && HU.ready()) ? HU.all().length : 0, counts: (HU && HU.ready()) ? HU.counts() : null, gradeColors: (HU && HU.ready()) ? HU.gradeColors() : null,
        scripts: Array.from(document.querySelectorAll('script[src*="hero_stories"]')).map(x => x.getAttribute('src')),
        badge: (document.querySelector('.hud-badge') || {}).textContent || null, title: document.title,
        storyTab: state.storyTab || 'codex', heroStoryOpen: state.heroStoryOpen || null, heroStoryFilter: state.heroStoryFilter || 'all',
        ownedHeroes: v5615OwnedHeroKeys(), cutin: state.v5615Cutin || null };
    },
    heroes: () => { const HU = window.JIU3D_HERO_STORY_UI; return (HU && HU.ready()) ? HU.all() : []; },
    ids: () => { const HU = window.JIU3D_HERO_STORY_UI; return (HU && HU.ready()) ? HU.all().map(h => h.id) : []; },
    hero: (id) => { const HU = window.JIU3D_HERO_STORY_UI; return (HU && HU.ready()) ? HU.get(id) : null; },
    ownedKeys: () => v5615OwnedHeroKeys(),
    grantHero: (id) => { const c = v5615GrantHero(id); return c ? { id: c.id, key: c.key, name: c.name, grade: c.grade, title: c.title || null } : null; },
    openHeroStory: (id) => v5615OpenHeroStory(id),
    openStoryTab: (tab) => { state.storyTab = (tab === 'heroes') ? 'heroes' : 'codex'; state.heroStoryOpen = null; if (state.sheet !== 'story') openSheet('story'); else renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return state.storyTab; },
    rosterStoryHtml: (cid) => { const c = compById(cid); return c ? v5615RosterStoryHtml(c) : ''; },
    bubbleLine: (keyOrCid, k) => {
      const HU = window.JIU3D_HERO_STORY_UI; if (!HU || !HU.ready()) return null;
      const kk = k || 'start';
      if (HU.get(keyOrCid)) return HU.bubbleLine({ key: keyOrCid }, kk);   /* 고유 영웅 15인 id 직접 조회 (리더 id 'karina' ↔ 카리나 key 'karina' 혼동 방지) */
      const c = (save.owned || []).find(x => x && x.key === keyOrCid) || compById(keyOrCid) || null;
      return c ? HU.bubbleLine(c, kk) : null;
    },
    debugCasualTick: (force) => { if (force) _v5615CasualAt = 0; return v5615CasualBubbleTick(performance.now()); },
    debugSummonHero: (id) => {
      const c = v5615GrantHero(id); if (!c) return null;
      state.lastPull = [c]; state.lastPullTier = state.summonTier || 'normal'; saveNow();
      if (state.sheet === 'summon') renderSheet();
      startSummonCine(c, [c]);
      return { id: c.id, key: c.key, name: c.name, grade: c.grade, cutin: state.v5615Cutin || null };
    },
    summonCutin: () => {
      const el = document.getElementById('scCutin');
      const ln = document.getElementById('scCutinLine');
      const res = document.getElementById('summonHeroLine');
      const q = document.getElementById('summonHeroQuote');
      return {
        state: state.v5615Cutin || null,
        cine: el ? { hidden: !!el.hidden, display: getComputedStyle(el).display, hero: el.getAttribute('data-hero'),
          name: (document.getElementById('scCutinName') || {}).textContent || '', title: (document.getElementById('scCutinTitle') || {}).textContent || '',
          line: ln ? ln.textContent : '', color: el.style.getPropertyValue('--hsc') || '' } : null,
        result: res ? { hero: res.getAttribute('data-hero'), line: q ? q.textContent : '', text: res.innerText.replace(/\s+/g, ' ').trim() } : null
      };
    },
    storyDom: () => {
      const b = document.getElementById('sheetBody'); if (!b) return null;
      const roots = b.querySelectorAll('[data-hs-root]');
      return { root: roots.length ? roots[0].getAttribute('data-hs-root') : null,
        detailHero: (b.querySelector('.hs-detail') || { getAttribute: () => null }).getAttribute('data-hero'),
        cards: b.querySelectorAll('.hs-card').length,
        text: b.innerText.replace(/\s+/g, ' ').trim().slice(0, 600), scrollW: b.scrollWidth, clientW: b.clientWidth };
    }
  };
}
'''
rep("\nboot();\n})();\n</script>", V5615_JS + "\nboot();\n})();\n</script>", 1, 'v5615-js-block')

open(p, 'w', encoding='utf-8').write(s)
print('patched index.html', orig_len, '→', len(s), 'bytes')
print('changes:', ', '.join(changes))
