#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.18 패치 A — 버전 · P0 세이렌 역수 롤백 · 2650 미니 상태창 HTML/CSS (0 크레딧)"""
import sys, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
changes = []

def rep(old, new, label='', count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n} :: {old[:160]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# ═══════════════════════════ 0. 버전 문자열 ═══════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.17 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.18 · 태초의 섬</title>', 'title')
rep('<span class="hud-badge">3D · v5.6.17</span>', '<span class="hud-badge">3D · v5.6.18</span>', 'hud-badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.17</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.18</div>', 'sheet-kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.17 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.17 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.18 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.18 · ' + label);", 'doc-title')

# ═══════════════════════════ 1. P0 세이렌 역수 롤백 (#66724 · 2651) ═══════════════════════════
rep("""    /* v5.6.17: 위 강체 고정에서 100% Hand 본으로 고정된 손·단검 정점은 천 보정이 덮어쓰지 않도록 보존 (기존엔 y<0.58 손·단검이 Hips 로 재배정됐다) */
    { let _handW = 0; for (let k = 0; k < 4; k++) { const bi = _attrGet(jAttr, i, k); if (isHandBone(bi)) _handW += _attrGet(wAttr, i, k); } if (_handW >= 0.5) continue; }
""", "", 'rollback-handw')
rep("""  info.daggerRigid = { L: rigidL, R: rigidR, total: rigidL + rigidR };
  /* v5.6.17 (#65959 · #66291): 세이렌 쌍단검 역수(reverse-grip) 그립 — 손 본에 100% 고정된 단검 정점만 손바닥 중심 기준으로 회전 */
  try { const rg = rotateSeirenDaggersReverse(info); info.seirenReverseGrip = rg; info.daggerRigid.reverseGrip = rg; } catch (e) { info.seirenReverseGrip = { error: String((e && e.message) || e) }; }
  return fixed;
}""", """  info.daggerRigid = { L: rigidL, R: rigidR, total: rigidL + rigidR };
  /* v5.6.18 P0 (#66724 · 2651): rotateSeirenDaggersReverse 를 완전 제거 — 소매·망토 정점까지 돌아가 박쥐 날개처럼 찢어지던 치명 버그.
     역수 그립은 메쉬 정점 회전 금지 · 추후 독립 단검 오브젝트 손 본 장착으로만 진행. 원본 v5.6.16 손/단검/소매/망토 상태 100% 복구. */
  info.seirenReverseGrip = null;
  return fixed;
}""", 'rollback-call')
m = re.search(r'/\* ───────────── v5\.6\.17 세이렌 쌍단검 역수\(reverse-grip\).*?\nfunction rotateSeirenDaggersReverse\(info\) \{.*?\n\}\n\nfunction setupRig\(key, gltf\) \{', s, re.S)
if not m:
    print('[FAIL] rotateSeirenDaggersReverse function block not found')
    sys.exit(1)
s = s[:m.start()] + '/* v5.6.18 P0 (#66724): rotateSeirenDaggersReverse 함수 제거됨 — 메쉬 정점 회전 방식 폐기 (박쥐 날개 버그 2651) */\n\nfunction setupRig(key, gltf) {' + s[m.end():]
changes.append('rollback-function')

# ═══════════════════════════ 2. 미니 상태창 HTML (2650 최종 확정) ═══════════════════════════
old_leader = """  <!-- v5.4: 리니지W 스타일 캐릭터 미니 상태창 (이름·Lv·HP/MP·초록물약 버프·접기) — v5.5.1: 성향명 행 추가 -->
  <div id="miniStatus" class="mini-status" role="group" aria-label="리더 상태창">
    <div class="ms-top">
      <div class="ms-por" id="msPortrait"><img class="ms-face" id="msFace" alt="" decoding="async"></div>
      <div class="ms-id">
        <div class="ms-name" id="msName">—</div>
        <div class="ms-lv" id="msLv">Lv.1</div>
      </div>
      <button class="ms-fold" id="msFold" type="button" aria-label="상태창 접기/펼치기">−</button>
    </div>
    <div class="ms-trait" id="msTrait"></div>
    <div class="ms-bar hp">
      <div class="ms-track hp"><i id="msHpF"></i><b class="ms-val" id="msHpN">0 / 0</b></div>
    </div>
    <div class="ms-bar mp">
      <div class="ms-track mp"><i id="msMpF"></i><b class="ms-val" id="msMpN">0 / 0</b></div>
    </div>
    <div class="ms-bar exp">
      <div class="ms-track exp"><i id="msExpF"></i><b class="ms-val" id="msExpN">0%</b></div>
    </div>
    <div class="ms-buffs" id="msBuffs"></div>
    <div class="ms-skills" id="msSkills"></div>
    <div class="ms-statline" id="msStatLine"></div>
  </div>"""
new_leader = """  <!-- v5.6.18: 2650 최종 확정 — [성향] 이름 + Lv · HP/MP/EXP 콤팩트 바 + 2×2 스킬 4칸(전용 1 + 스킬북 3) · 투명 스탯 줄 · 풀컬러 ◇ 패시브 줄 -->
  <div id="miniStatus" class="mini-status" role="group" aria-label="리더 상태창">
    <div class="ms-top">
      <div class="ms-por" id="msPortrait"><img class="ms-face" id="msFace" alt="" decoding="async"></div>
      <div class="ms-id">
        <div class="ms-name" id="msName">—</div>
        <div class="ms-lv" id="msLv">Lv.1</div>
      </div>
      <button class="ms-fold" id="msFold" type="button" aria-label="상태창 접기/펼치기">−</button>
    </div>
    <div class="ms-core">
      <div class="ms-bars">
        <div class="ms-bar hp"><div class="ms-track hp"><i id="msHpF"></i><b class="ms-val" id="msHpN">0 / 0</b></div></div>
        <div class="ms-bar mp"><div class="ms-track mp"><i id="msMpF"></i><b class="ms-val" id="msMpN">0 / 0</b></div></div>
        <div class="ms-bar exp"><div class="ms-track exp"><i id="msExpF"></i><b class="ms-val" id="msExpN">0%</b></div></div>
      </div>
      <div class="ms-sq4" id="msSkillGrid" aria-label="액티브 스킬 4칸 (전용 1 + 스킬북 3)"></div>
    </div>
    <div class="ms-statline" id="msStatLine"></div>
    <div class="ms-buffs" id="msBuffs" aria-label="패시브"></div>
  </div>"""
rep(old_leader, new_leader, 'mini-html-leader')

old_comp = """  <!-- v5.5.1: 2인 편성 — 편성된 파티원(1명) 미니 상태창 (리더와 동일 스펙 · 성향명 포함) -->
  <div id="miniStatusComp" class="mini-status" role="group" aria-label="파티원 상태창" hidden>
    <div class="ms-top">
      <div class="ms-por" id="mscPortrait"><img class="ms-face" id="mscFace" alt="" decoding="async"></div>
      <div class="ms-id">
        <div class="ms-name" id="mscName">—</div>
        <div class="ms-lv" id="mscLv">Lv.1</div>
      </div>
      <button class="ms-fold" id="mscFold" type="button" aria-label="파티원 상태창 접기/펼치기">−</button>
    </div>
    <div class="ms-trait" id="mscTrait"></div>
    <div class="ms-bar hp">
      <div class="ms-track hp"><i id="mscHpF"></i><b class="ms-val" id="mscHpN">0 / 0</b></div>
    </div>
    <div class="ms-bar mp">
      <div class="ms-track mp"><i id="mscMpF"></i><b class="ms-val" id="mscMpN">0 / 0</b></div>
    </div>
    <div class="ms-bar exp">
      <div class="ms-track exp"><i id="mscExpF"></i><b class="ms-val" id="mscExpN">0%</b></div>
    </div>
    <div class="ms-buffs" id="mscBuffs"></div>
    <div class="ms-skills" id="mscSkills"></div>
    <div class="ms-statline" id="mscStatLine"></div>
  </div>"""
new_comp = """  <!-- v5.5.1: 2인 편성 — 편성된 파티원(1명) 미니 상태창 (v5.6.18 리더와 동일 2650 최종 레이아웃) -->
  <div id="miniStatusComp" class="mini-status" role="group" aria-label="파티원 상태창" hidden>
    <div class="ms-top">
      <div class="ms-por" id="mscPortrait"><img class="ms-face" id="mscFace" alt="" decoding="async"></div>
      <div class="ms-id">
        <div class="ms-name" id="mscName">—</div>
        <div class="ms-lv" id="mscLv">Lv.1</div>
      </div>
      <button class="ms-fold" id="mscFold" type="button" aria-label="파티원 상태창 접기/펼치기">−</button>
    </div>
    <div class="ms-core">
      <div class="ms-bars">
        <div class="ms-bar hp"><div class="ms-track hp"><i id="mscHpF"></i><b class="ms-val" id="mscHpN">0 / 0</b></div></div>
        <div class="ms-bar mp"><div class="ms-track mp"><i id="mscMpF"></i><b class="ms-val" id="mscMpN">0 / 0</b></div></div>
        <div class="ms-bar exp"><div class="ms-track exp"><i id="mscExpF"></i><b class="ms-val" id="mscExpN">0%</b></div></div>
      </div>
      <div class="ms-sq4" id="mscSkillGrid" aria-label="파티원 액티브 스킬 4칸"></div>
    </div>
    <div class="ms-statline" id="mscStatLine"></div>
    <div class="ms-buffs" id="mscBuffs" aria-label="파티원 패시브"></div>
  </div>"""
rep(old_comp, new_comp, 'mini-html-comp')

# ═══════════════════════════ 3. v5618 CSS — </style> 직전 ═══════════════════════════
CSS = r'''
<!-- ═════════════ v5.6.18 (0 크레딧 · ?v=5618) — 2650 미니 상태창 최종 확정 · 2×2 스킬 4칸 · 풀컬러 ◇ 패시브 26~28px · 고대비 스킬 VFX ═════════════ -->
<style id="v5618Css">
.mini-status{width:240px!important;padding:4px 6px 5px!important;top:calc(env(safe-area-inset-top,0px) + 34px)}
.mini-status .ms-top{flex:0 0 100%;gap:6px;align-items:center}
.mini-status .ms-id{display:flex;flex-direction:column;justify-content:center;gap:1px;min-width:0;flex:1 1 auto}
.mini-status .ms-name{font-size:12.5px;line-height:1.18;gap:3px;display:flex;align-items:center;min-width:0}
.mini-status .ms-name .ms-nm{font-weight:900;color:#ffe9a8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.mini-status .ms-name .ms-traitname{color:#ffcf7a;font-weight:800}
.mini-status .ms-name .ms-grade{flex:0 0 auto}
.mini-status .ms-lv{font-size:9px;color:#d8c8a5;line-height:1.1;display:flex;align-items:center;gap:3px}
.mini-status .ms-lv .lv{color:#ffe9a8;font-weight:900}
.mini-status .ms-fold{margin-left:auto;align-self:flex-start}
/* 중단: HP/MP/EXP 바(약 20% 콤팩트) + 오른편 2×2 미니 스킬 4칸 */
.mini-status .ms-core{flex:0 0 100%;display:flex;align-items:stretch;gap:5px;margin-top:3px}
.mini-status .ms-bars{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:2px}
.mini-status .ms-bars .ms-bar{flex:0 0 auto;margin-top:0}
.mini-status .ms-bars .ms-bar.hp .ms-track{height:13px}
.mini-status .ms-bars .ms-bar.mp .ms-track{height:10px}
.mini-status .ms-bars .ms-track.exp{height:11px;margin-top:0}
.mini-status .ms-bars .ms-val{font-size:8px}
.mini-status .ms-bars .ms-bar.mp .ms-val{font-size:7.5px}
.mini-status .ms-bars .ms-track.exp .ms-val{font-size:8px}
.mini-status .ms-sq4{flex:0 0 auto;display:grid;grid-template-columns:repeat(2,30px);grid-template-rows:repeat(2,30px);gap:2px;align-content:center}
.ms-q{position:relative;width:30px;height:30px;border-radius:6px;overflow:hidden;box-sizing:border-box;cursor:pointer;
  border:1.5px solid rgba(120,108,78,.9);background:radial-gradient(circle at 50% 30%,#1a2238,#06090f 82%);
  box-shadow:0 1px 4px rgba(0,0,0,.7),inset 0 0 0 1px rgba(0,0,0,.65);transition:border-color .12s ease,box-shadow .12s ease}
.ms-q img.ms-qic{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;pointer-events:none}
.ms-q .jiu-lol{position:absolute;inset:0;width:100%;height:100%;z-index:0}
.ms-q .ks-ic{position:absolute;inset:0;z-index:0;display:flex;align-items:center;justify-content:center;padding:3px;box-sizing:border-box}
.ms-q .ks-ic svg{width:100%;height:100%;display:block}
.ms-q .ms-qsw{position:absolute;inset:0;z-index:1;pointer-events:none}
.ms-q .ms-qs{position:absolute;inset:0;z-index:2;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:900;color:#fff;
  text-shadow:0 1px 2px #000,0 0 4px #000;font-family:"JetBrains Mono",ui-monospace,monospace;pointer-events:none}
.ms-q.ready{border-color:#f6d879;box-shadow:0 0 7px -1px rgba(246,216,121,.9),0 1px 4px rgba(0,0,0,.7)}
.ms-q.active{border-color:#c9a6ff;box-shadow:0 0 9px -1px rgba(160,110,255,.95),0 1px 4px rgba(0,0,0,.7)}
.ms-q.used{border-color:rgba(120,108,78,.75)}
.ms-q.locked{border-style:dashed;border-color:rgba(150,136,100,.45);background:rgba(6,10,16,.72)}
.ms-q.locked img.ms-qic{filter:grayscale(1) brightness(.42);opacity:.55}
.ms-q.locked .ms-qs{font-size:8px;color:#9a8f76;letter-spacing:-.02em}
.ms-q.empty{border-style:dashed;border-color:rgba(150,136,100,.32);background:rgba(6,10,16,.5)}
.ms-q.empty .ms-qs{font-size:9px;color:#7d7767}
.ms-q .ms-ql{position:absolute;left:0;right:0;bottom:0;z-index:2;text-align:center;font-size:6.5px;font-weight:900;line-height:1.3;color:#1a1206;
  background:linear-gradient(180deg,#ffe9a0,#e0b245);pointer-events:none;letter-spacing:-.02em}
.ms-q:active{transform:scale(1.06)}
.mini-status .ms-skills,.mini-status .ms-trait{display:none!important}
/* 하단 1줄: 검은 알약/테두리 없는 투명 스탯 줄 (text-shadow 만) */
.mini-status .ms-statline{flex:0 0 100%;width:100%;margin-top:3px;padding:2px 1px!important;gap:5px;font-size:10px;justify-content:flex-start;overflow:visible;letter-spacing:0;
  background:transparent!important;border:0!important;box-shadow:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.mini-status .ms-statline .st{gap:2px}
.mini-status .ms-statline .jiu-si{width:14px;height:14px;background-size:159.99px 174.0px;background-position:calc(var(--i,0) * -14px) -159.99px}
.mini-status .ms-statline b{font-size:11px;font-weight:900;color:#fff3d0}
/* 하단 2줄: 풀컬러 26~28px ◇ 패시브 아이콘 (태초의 포함) + 탭 툴팁 */
.mini-status .ms-buffs{flex:0 0 100%;display:flex;align-items:center;gap:8px;margin-top:4px;min-height:28px;padding:0 3px;flex-wrap:nowrap;overflow:visible}
.ms-bf.dm{width:20px;height:20px;margin:0 3px;transform:rotate(45deg);border-radius:5px;
  border:1.5px solid #e8b95c;background:linear-gradient(135deg,#3b2b12 0%,#1b140a 45%,#241a3a 100%);
  box-shadow:0 0 8px -2px rgba(242,206,110,.85),inset 0 0 0 1px rgba(0,0,0,.6);transition:transform .12s ease,box-shadow .12s ease}
.ms-bf.dm>.ms-di{transform:rotate(-45deg);display:flex;align-items:center;justify-content:center;width:100%;height:100%;color:#ffe9a8;overflow:visible}
.ms-bf.dm>.ms-di svg{width:15px;height:15px;display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.95))}
.ms-bf.dm:active{transform:rotate(45deg) scale(1.18);box-shadow:0 0 14px 0 rgba(246,216,121,.95)}
.ms-bf.dm.pri{width:28px;height:28px;margin:0 1px;transform:none;border:0;border-radius:5px;background:none;box-shadow:none;overflow:visible}
.ms-bf.dm.pri>.ms-di{transform:none;width:28px;height:28px}
.ms-bf.dm.pri>.ms-di img.ms-pi{width:28px;height:28px;display:block;border-radius:4px;object-fit:cover;filter:drop-shadow(0 0 7px rgba(242,206,110,.8))}
.ms-bf.dm.pri:active{transform:scale(1.14);box-shadow:none}
.mini-status.folded .ms-core,.mini-status.folded .ms-buffs{display:none}
.mini-status.folded .ms-top{flex-wrap:nowrap}
/* 고대비 스킬명 플로터 */
.floater.skillname{font-weight:900;letter-spacing:.01em;text-shadow:0 0 6px #000,0 1px 3px #000,0 0 12px rgba(0,0,0,.9)}
@media (max-height:480px){
  .mini-status{width:206px!important;top:calc(env(safe-area-inset-top,0px) + 30px);padding:3px 5px 4px!important}
  .mini-status .ms-por{width:26px;height:26px}
  .mini-status .ms-name{font-size:10.5px}
  .mini-status .ms-lv{font-size:8px}
  .mini-status .ms-sq4{grid-template-columns:repeat(2,26px);grid-template-rows:repeat(2,26px);gap:1.5px}
  .ms-q{width:26px;height:26px;border-radius:5px}
  .ms-q .ms-qs{font-size:9.5px}
  .ms-q.locked .ms-qs{font-size:7px}
  .ms-q .ms-ql{font-size:6px}
  .mini-status .ms-bars .ms-bar.hp .ms-track{height:12px}
  .mini-status .ms-bars .ms-bar.mp .ms-track{height:9px}
  .mini-status .ms-bars .ms-track.exp{height:9px}
  .mini-status .ms-statline{gap:4px;font-size:9px;margin-top:2px}
  .mini-status .ms-statline .jiu-si{width:12px;height:12px;background-size:137.14px 149.14px;background-position:calc(var(--i,0) * -12px) -137.14px}
  .mini-status .ms-statline b{font-size:10px}
  .mini-status .ms-buffs{min-height:24px;gap:6px;margin-top:3px;padding:0 2px}
  .ms-bf.dm{width:17px;height:17px;margin:0 2px;border-width:1.2px}
  .ms-bf.dm>.ms-di svg{width:13px;height:13px}
  .ms-bf.dm.pri{width:24px;height:24px;margin:0}
  .ms-bf.dm.pri>.ms-di{width:24px;height:24px}
  .ms-bf.dm.pri>.ms-di img.ms-pi{width:24px;height:24px}
}
@media (max-width:520px){
  .mini-status{width:212px!important}
  .mini-status .ms-sq4{grid-template-columns:repeat(2,27px);grid-template-rows:repeat(2,27px)}
  .ms-q{width:27px;height:27px}
}
</style>
'''
rep('</style>\n', CSS + '</style>\n', 'v5618-css-append', count=1) if s.count('</style>\n') == 1 else None
# </style> 가 여러 개면 마지막(head 안 v5617Css 뒤)을 찾는다
if s.count('</style>\n') != 1:
    idx = s.find('<style id="v5617Css">')
    j = s.find('</style>', idx)
    if j < 0: print('[FAIL] v5617Css end not found'); sys.exit(1)
    s = s[:j] + CSS + s[j:]
    changes.append('v5618-css-append-alt')

open(P, 'w', encoding='utf-8').write(s)
print('OK patch_5618a —', len(changes), 'changes:', changes)
