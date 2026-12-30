#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.19 → v5.6.20 UI 선제 패치 (0 크레딧)
  ① 머리 위 이름표: [태초의] 접두어 제거 → 좌상단 HUD 와 동일한 성향 타이틀([성향] 이름 · 예: 수호자 카리나) (#68179)
  ② [장비] 휠 중앙 텍스트: 반투명 다크 백플레이트(backdrop-filter · rgba(8,10,18,.68) · 1px 테두리) + 선명한 text-shadow (2675)
  ③ 좌상단 패시브 줄 아이콘: 4종(태초의·성향·패시브·전투 성향) 모두 같은 28px(작은 화면 26px) 둥근 정사각 프레임 · 같은 다크 배경 · --bfc 강조 테두리/글로우 · 2.1 stroke SVG (#68191)
  ④ 버전 범프 v5.6.19 → v5.6.20 + 검증 API __JIU3D__.v5620
"""
import sys, re

ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/index.html'
s = open(P, encoding='utf-8').read()
orig = s
applied = []

def rep(name, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f'FAIL {name}: expected {count}, found {n}')
        sys.exit(1)
    s = s.replace(old, new)
    applied.append(name)
    print(f'ok {name}')

# ═════════ ④ 버전 범프 ═════════
rep('V1_title', '<title>《JIU ONLINE》 3D · v5.6.19 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.20 · 태초의 섬</title>')
rep('V2_badge', '<span class="hud-badge">3D · v5.6.19</span>', '<span class="hud-badge">3D · v5.6.20</span>')
rep('V3_kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.19</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.20</div>')
rep('V4_docTitle',
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.19 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.19 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.20 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.20 · ' + label);")

# ═════════ ① 머리 위 이름표 성향 타이틀 통일 (#68179) ═════════
rep('N1_plate_css',
    '.plate .pl-tag{color:#ffd25a;font-weight:800;font-size:8.5px}',
    '.plate .pl-tag{color:#ffd25a;font-weight:800;font-size:8.5px}\n'
    '.plate .pl-trait{color:#ffcf7a;font-weight:800;font-size:9px}   /* v5.6.20 (#68179): 머리 위 이름표 성향 타이틀 — 좌상단 HUD .ms-traitname(#ffcf7a) 과 동일 */')

rep('N2_plate_text',
    """  } else {
    const c = u.comp;
    const tag = (c.first ? '<span class="pl-tag">[태초의]</span>' : (c.doppel ? '<span class="pl-tag">[도플갱어]</span>' : ''));
    const col = GRADES[c.grade].color;
    u.plateTop.innerHTML = tag + '<b style="color:' + col + '">' + escHtml(c.name) + '</b><span class="pl-lv">Lv.' + c.lv + '</span>';
  }""",
    """  } else {
    const c = u.comp;
    /* v5.6.20 (#68179): 머리 위 이름표도 좌상단 HUD 와 동일한 성향 타이틀([성향] 이름) — [태초의] 접두어 제거(패시브 줄 전용!) */
    const tr = traitOf(c);
    const dtag = c.doppel ? '<span class="pl-tag">[도플]</span>' : '';
    const col = GRADES[c.grade].color;
    u.plateTop.innerHTML = '<span class="pl-trait">' + escHtml(tr.name || '무성향') + '</span>' + dtag + '<b style="color:' + col + '">' + escHtml(c.name) + '</b><span class="pl-lv">Lv.' + c.lv + '</span>';
  }""")

# ═════════ ② [장비] 휠 중앙 백플레이트 (2675) ═════════
rep('W1_center_css',
    """#gearWheel .gw-center{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:150px;text-align:center;pointer-events:none}
#gearWheel .gw-center .nm{font-size:14px;font-weight:900;color:#ffe9a8;text-shadow:0 1px 4px #000}
#gearWheel .gw-center .lv{font-size:10px;font-weight:700;color:#cbbf9f;text-shadow:0 1px 3px #000}
#gearWheel .gw-center .gear{font-size:10px;font-weight:800;color:#8ff5d6;text-shadow:0 1px 3px #000}""",
    """/* v5.6.20 (2675): [장비] 휠 중앙 텍스트 가독성 — 얇고 세련된 반투명 다크 백플레이트(rgba(8,10,18,.68) + 1px 테두리 + backdrop-filter) + 선명한 text-shadow */
#gearWheel .gw-center{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:auto;min-width:156px;max-width:230px;text-align:center;pointer-events:none;
  padding:7px 14px 8px;border-radius:10px;border:1px solid rgba(242,206,110,.38);
  background:linear-gradient(180deg,rgba(16,18,30,.72),rgba(8,10,18,.68));
  -webkit-backdrop-filter:blur(5px) saturate(1.15);backdrop-filter:blur(5px) saturate(1.15);
  box-shadow:0 6px 18px rgba(0,0,0,.58),0 0 0 1px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.07)}
#gearWheel .gw-center .nm{font-size:15px;font-weight:900;color:#fff1c4;letter-spacing:.01em;line-height:1.2;white-space:nowrap;
  text-shadow:0 1px 0 #000,0 2px 4px rgba(0,0,0,.98),0 0 10px rgba(0,0,0,.9)}
#gearWheel .gw-center .lv{font-size:11px;font-weight:800;color:#e6dab8;line-height:1.35;white-space:nowrap;text-shadow:0 1px 0 #000,0 2px 4px rgba(0,0,0,.98),0 0 8px rgba(0,0,0,.85)}
#gearWheel .gw-center .gear{font-size:11px;font-weight:900;color:#9ffbe0;line-height:1.35;white-space:nowrap;text-shadow:0 1px 0 #000,0 2px 4px rgba(0,0,0,.98),0 0 8px rgba(0,0,0,.85)}
@media (max-height:480px){
  #gearWheel .gw-center{min-width:138px;padding:5px 10px 6px;border-radius:9px}
  #gearWheel .gw-center .nm{font-size:13.5px}
  #gearWheel .gw-center .lv,#gearWheel .gw-center .gear{font-size:10px}
}""")

# ═════════ ③ 패시브 아이콘 규격 통일 (#68191) — JS ═════════
rep('P1_buff_js',
    """  if (c.first) bf.push('<span class="ms-bf dm pri" data-p="primordial" data-tip="[태초의] — 첫 운명의 동료 · 모든 스탯 +1 · 재소환 불가"><span class="ms-di"><img class="ms-pi" src="' + HERO_ICONS.primordial + '" alt="" draggable="false"></span></span>');
  const axCol = { guard: '#7fd4ff', neutral: '#ffd25a', villain: '#ff7a7a' }[T.axis || 'neutral'] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="trait" style="border-color:' + axCol + ';box-shadow:0 0 8px -2px ' + axCol + ',inset 0 0 0 1px rgba(0,0,0,.6)" data-tip="성향 — ' + escHtml(T.name) + ': ' + escHtml(T.desc || '') + '"><span class="ms-di" style="color:' + axCol + '">' + emblemOf(T) + '</span></span>');
  const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star' };
  if (c.passive && PASSIVE_EM[c.passive]) {
    const on = (c.passive === 'awakened') ? isAwakened(u) : true;
    const pc = PASSIVE_COLOR[c.passive] || '#ffd25a';
    bf.push('<span class="ms-bf dm' + (on ? '' : ' dim') + '" data-p="passive" style="border-color:' + pc + ';box-shadow:0 0 8px -2px ' + pc + ',inset 0 0 0 1px rgba(0,0,0,.6)" data-tip="패시브 — ' + escHtml(T.name) + (c.passive === 'awakened' ? (on ? ' (각성 발동 중)' : ' (HP 30% 이하 각성)') : '') + '"><span class="ms-di" style="color:' + pc + '">' + emblemOf({ emblem: PASSIVE_EM[c.passive] }) + '</span></span>');
  }
  const pcol = PERSONA_COLOR[pers] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="persona" style="border-color:' + pcol + ';box-shadow:0 0 8px -2px ' + pcol + ',inset 0 0 0 1px rgba(0,0,0,.6)" data-tip="전투 성향 — ' + PERSONA_LABEL[pers] + ': ' + PERSONA_DESC[pers] + (u.aiMode ? ' · 현재 ' + u.aiMode : '') + '"><span class="ms-di" style="color:' + pcol + '">' + emblemOf({ emblem: personaEmblem(pers) }) + '</span></span>');""",
    """  /* v5.6.20 (#68191): 패시브 줄 아이콘 전면 통일 — 4종(태초의·성향·패시브·전투 성향) 모두 같은 28px(작은 화면 26px) 둥근 정사각 프레임 · 같은 다크 네이비 배경 · --bfc 강조 테두리/글로우 · 2.1 stroke SVG · 툴팁 유지 */
  if (c.first) bf.push('<span class="ms-bf dm pri" data-p="primordial" style="--bfc:#f2ce6e" data-tip="[태초의] — 첫 운명의 동료 · 모든 스탯 +1 · 재소환 불가"><span class="ms-di"><img class="ms-pi" src="' + HERO_ICONS.primordial + '" alt="" draggable="false"></span></span>');
  const axCol = { guard: '#7fd4ff', neutral: '#ffd25a', villain: '#ff7a7a' }[T.axis || 'neutral'] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="trait" style="--bfc:' + axCol + '" data-tip="성향 — ' + escHtml(T.name) + ': ' + escHtml(T.desc || '') + '"><span class="ms-di" style="color:' + axCol + '">' + emblemOf(T, axCol) + '</span></span>');
  const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star' };
  if (c.passive && PASSIVE_EM[c.passive]) {
    const on = (c.passive === 'awakened') ? isAwakened(u) : true;
    const pc = PASSIVE_COLOR[c.passive] || '#ffd25a';
    bf.push('<span class="ms-bf dm' + (on ? '' : ' dim') + '" data-p="passive" style="--bfc:' + pc + '" data-tip="패시브 — ' + escHtml(T.name) + (c.passive === 'awakened' ? (on ? ' (각성 발동 중)' : ' (HP 30% 이하 각성)') : '') + '"><span class="ms-di" style="color:' + pc + '">' + emblemOf({ emblem: PASSIVE_EM[c.passive] }, pc) + '</span></span>');
  }
  const pcol = PERSONA_COLOR[pers] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="persona" style="--bfc:' + pcol + '" data-tip="전투 성향 — ' + PERSONA_LABEL[pers] + ': ' + PERSONA_DESC[pers] + (u.aiMode ? ' · 현재 ' + u.aiMode : '') + '"><span class="ms-di" style="color:' + pcol + '">' + emblemOf({ emblem: personaEmblem(pers) }, pcol) + '</span></span>');""")

# ═════════ ③ 패시브 아이콘 규격 통일 — CSS (스타일 블록 맨 끝) ═════════
rep('P2_buff_css',
    """@media (max-width:520px){
  .mini-status{width:212px!important}
  .mini-status .ms-sq4{grid-template-columns:repeat(2,27px);grid-template-rows:repeat(2,27px)}
  .ms-q{width:27px;height:27px}
}
</style>""",
    """@media (max-width:520px){
  .mini-status{width:212px!important}
  .mini-status .ms-sq4{grid-template-columns:repeat(2,27px);grid-template-rows:repeat(2,27px)}
  .ms-q{width:27px;height:27px}
}
/* ═══════════ v5.6.20 (#68191) — 좌상단 패시브 줄 아이콘 통일: 4종(태초의·성향·패시브·전투 성향) 모두 같은 28px(작은 화면 26px) 둥근 정사각 프레임 · 같은 다크 배경 · 같은 선명도 · --bfc 강조 테두리/글로우 ═══════════ */
.mini-status .ms-buffs{gap:7px;min-height:30px;align-items:center}
.mini-status .ms-buffs .ms-bf.dm{width:28px;height:28px;margin:0;transform:none!important;border-radius:7px;border:1.5px solid var(--bfc,#e8b95c);border-width:1.5px;
  background:radial-gradient(circle at 50% 26%,#27365e 0%,#10172c 52%,#060912 100%);
  box-shadow:0 0 9px -2px var(--bfc,#e8b95c),inset 0 0 0 1px rgba(0,0,0,.72),inset 0 10px 12px -7px rgba(140,170,255,.28);
  overflow:hidden;transition:transform .12s ease,box-shadow .12s ease}
.mini-status .ms-buffs .ms-bf.dm>.ms-di{transform:none!important;width:100%!important;height:100%!important;display:flex;align-items:center;justify-content:center;color:var(--bfc,#ffe9a8);overflow:hidden}
.mini-status .ms-buffs .ms-bf.dm>.ms-di svg{width:19px!important;height:19px!important;display:block;stroke-width:2.1!important;filter:drop-shadow(0 1px 2px rgba(0,0,0,.98)) drop-shadow(0 0 3px currentColor)}
.mini-status .ms-buffs .ms-bf.dm.pri>.ms-di img.ms-pi{width:100%!important;height:100%!important;border-radius:5px!important;object-fit:cover;filter:saturate(1.12) brightness(1.06) drop-shadow(0 0 5px rgba(242,206,110,.55))!important}
.mini-status .ms-buffs .ms-bf.dm:active{transform:scale(1.1)!important;box-shadow:0 0 14px 0 var(--bfc,#f6d879)}
.mini-status .ms-buffs .ms-bf.dm.dim{opacity:.42}
@media (max-height:480px){
  .mini-status .ms-buffs{gap:5px;min-height:26px;padding:0 2px}
  .mini-status .ms-buffs .ms-bf.dm{width:26px;height:26px;border-width:1.4px}
  .mini-status .ms-buffs .ms-bf.dm>.ms-di svg{width:18px!important;height:18px!important}
}
</style>""")

# ═════════ ④ 검증 API v5620 ═════════
rep('A1_api',
    """  A.v5619FusionHold = (t) => { if (t == null) { if (fusionCine._holdT != null) fusionCine.tPhase = fusionCine._holdT; fusionCine._holdT = null; return null; } fusionCine._holdT = Math.max(0, Number(t)); return fusionCine._holdT; };
  A.v5619FusionEnd = () => { try { return endFusionCine(); } catch (e) { return false; } };
""",
    """  A.v5619FusionHold = (t) => { if (t == null) { if (fusionCine._holdT != null) fusionCine.tPhase = fusionCine._holdT; fusionCine._holdT = null; return null; } fusionCine._holdT = Math.max(0, Number(t)); return fusionCine._holdT; };
  A.v5619FusionEnd = () => { try { return endFusionCine(); } catch (e) { return false; } };
  /* ═════════════ v5.6.20 검증 API — 머리 위 이름표 성향 타이틀 통일 · [장비] 휠 중앙 백플레이트 · 패시브 아이콘 규격 통일 ═════════════ */
  A.v5620 = () => {
    const cs = el => { if (!el) return null; const c = getComputedStyle(el); const r = el.getBoundingClientRect(); return { w: +r.width.toFixed(1), h: +r.height.toFixed(1), x: +r.left.toFixed(1), y: +r.top.toFixed(1), radius: c.borderRadius, transform: c.transform, border: c.borderTopWidth + ' ' + c.borderTopStyle + ' ' + c.borderTopColor, bg: c.backgroundColor, bgImage: c.backgroundImage, backdrop: (c.backdropFilter || c.webkitBackdropFilter || ''), shadow: c.boxShadow, overflow: c.overflow, textShadow: c.textShadow, fontSize: c.fontSize, color: c.color, display: c.display, visibility: c.visibility, opacity: c.opacity }; };
    const plates = Array.from(document.querySelectorAll('#plates .plate.ally')).map(p => { const top = p.querySelector('.pl-top'); const tr = p.querySelector('.pl-trait'); const tg = p.querySelector('.pl-tag'); return { text: (top && top.textContent) || '', html: (top && top.innerHTML) || '', trait: tr ? tr.textContent : null, traitColor: tr ? getComputedStyle(tr).color : null, tag: tg ? tg.textContent : null, styleOp: p.style.opacity, comp: p.style.transform, box: cs(top), visible: getComputedStyle(p).opacity !== '0' && getComputedStyle(p).display !== 'none' }; });
    const buffs = Array.from(document.querySelectorAll('#msBuffs .ms-bf')).map(e => { const r = e.getBoundingClientRect(); const di = e.querySelector('.ms-di'); const sv = e.querySelector('.ms-di svg'); const im = e.querySelector('img.ms-pi'); return { p: e.getAttribute('data-p'), cls: e.className, tip: e.getAttribute('data-tip') || '', w: +r.width.toFixed(1), h: +r.height.toFixed(1), frame: cs(e), di: cs(di), svg: sv ? { w: +sv.getBoundingClientRect().width.toFixed(1), h: +sv.getBoundingClientRect().height.toFixed(1), stroke: getComputedStyle(sv).stroke, strokeWidth: getComputedStyle(sv).strokeWidth } : null, img: im ? { w: +im.getBoundingClientRect().width.toFixed(1), h: +im.getBoundingClientRect().height.toFixed(1), src: im.getAttribute('src') } : null }; });
    const gwc = document.getElementById('gwCenter'); const ge = document.getElementById('gearWheel');
    const wc = gwc ? { text: gwc.textContent, open: !!(ge && !ge.hidden), box: cs(gwc), nm: cs(gwc.querySelector('.nm')), lv: cs(gwc.querySelector('.lv')), gear: cs(gwc.querySelector('.gear')) } : null;
    const kc = compById('karina');
    return { version: 'v5.6.20', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null, vw: innerWidth, vh: innerHeight,
      leader: karinaUnit && karinaUnit.comp ? { id: karinaUnit.comp.id, key: karinaUnit.comp.key, name: karinaUnit.comp.name, lv: karinaUnit.comp.lv, trait: karinaUnit.comp.trait, traitName: traitNameOf(karinaUnit.comp), persona: traitPersona(karinaUnit.comp) } : null,
      karinaTrait: kc ? { id: kc.trait, name: traitNameOf(kc) } : null,
      plates, buffs, wheelCenter: wc, errors: (window.__errors || []).length, loopErrN: state.loopErrN || 0 };
  };
""")

if s == orig:
    print('no change'); sys.exit(1)
open(P, 'w', encoding='utf-8').write(s)
print('PATCHED', len(applied), 'edits; bytes', len(orig), '->', len(s))
