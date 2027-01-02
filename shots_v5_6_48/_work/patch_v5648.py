#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 통합 패치 — 8맵 SPAN · 전 NPC 50% 풀하이트 바스트업 · 개명 · 3대 휠 blur 제거/1탭 통일 ·
   3009/3013 UI · 세아 3m/5m 성역 · 성향 +49 · 세아 안개숲 서사/인연 30줄 · 스킬북 체험 지급 · 포탈 +6h · 버전 5648."""
import io, os, re, shutil

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:220]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ══════════════════════════════════════════════════════════════════════════
# 1) 버전 · 캐시버스트 5647 → 5648
# ══════════════════════════════════════════════════════════════════════════
rep('title', '<title>《JIU ONLINE》 3D · v5.6.47 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.48 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.47</span>', '<span class="hud-badge">3D · v5.6.48</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.47</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.48</div>')
rep('doctitle', "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.47 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.47 · ' + label)",
    "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.48 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.48 · ' + label)")
n_v = s.count('?v=5647'); s = s.replace('?v=5647', '?v=5648'); LOG.append(f'?v=5647->5648 x{n_v}')
n_ver = s.count("version: 'v5.6.47'"); s = s.replace("version: 'v5.6.47'", "version: 'v5.6.48'"); LOG.append(f"version v5.6.47->v5.6.48 x{n_ver}")

# ══════════════════════════════════════════════════════════════════════════
# 2) P0#1 MAP_DIMS SPAN 8맵 축소 (#88471 · cherry_path/fairy_forest 제외 · 캐릭 수정 0px)
# ══════════════════════════════════════════════════════════════════════════
rep('span.island', "  island:        { W: 27104, H: 15246, SPAN: 66, tiles: 121, cols: 11, rows: 11 },",
    "  island:        { W: 27104, H: 15246, SPAN: 44, tiles: 121, cols: 11, rows: 11 },   /* v5.6.48 #88471: 66→44 (1:1 비율 · 우물 지붕 3.92m→2.61m) */")
rep('span.bridge', "  bridge:        { W: 27104, H: 15246, SPAN: 56, tiles: 121, cols: 11, rows: 11 },",
    "  bridge:        { W: 27104, H: 15246, SPAN: 48.5, tiles: 121, cols: 11, rows: 11 },   /* v5.6.48 #88471: 56→48.5 (화로 난간주 2.99m→2.59m) */")
rep('span.gear', "gear_f1:       { W: 14784, H: 8316,  SPAN: 30, tiles: 36,  cols: 6,  rows: 6 }, gear_f2: { W: 14784, H: 8316, SPAN: 30, tiles: 36, cols: 6, rows: 6 }, gear_f3: { W: 14784, H: 8316, SPAN: 30, tiles: 36, cols: 6, rows: 6 }, gear_f4: { W: 14784, H: 8316, SPAN: 30, tiles: 36, cols: 6, rows: 6 }, gear_f5: { W: 14784, H: 8316, SPAN: 30, tiles: 36, cols: 6, rows: 6 },",
    "gear_f1:       { W: 14784, H: 8316,  SPAN: 30, tiles: 36,  cols: 6,  rows: 6 }, gear_f2: { W: 14784, H: 8316, SPAN: 23.5, tiles: 36, cols: 6, rows: 6 }, gear_f3: { W: 14784, H: 8316, SPAN: 24.5, tiles: 36, cols: 6, rows: 6 }, gear_f4: { W: 14784, H: 8316, SPAN: 21, tiles: 36, cols: 6, rows: 6 }, gear_f5: { W: 14784, H: 8316, SPAN: 30, tiles: 36, cols: 6, rows: 6 },   /* v5.6.48 #88471: f2 30→23.5 · f3 30→24.5 · f4 30→21 */")
rep('span.spider', "  spider_b1: { W: 14784, H: 8316, SPAN: 11.5, tiles: 36, cols: 6, rows: 6 }, spider_b2: { W: 14784, H: 8316, SPAN: 11.5, tiles: 36, cols: 6, rows: 6 },",
    "  spider_b1: { W: 14784, H: 8316, SPAN: 9, tiles: 36, cols: 6, rows: 6 }, spider_b2: { W: 14784, H: 8316, SPAN: 9.5, tiles: 36, cols: 6, rows: 6 },   /* v5.6.48 #88471: 11.5→9 / 11.5→9.5 */")
rep('span.winter', "  winter_field: { W: 36960, H: 20790, SPAN: 90, tiles: 225, cols: 15, rows: 15 },",
    "  winter_field: { W: 36960, H: 20790, SPAN: 24, tiles: 225, cols: 15, rows: 15 },   /* v5.6.48 #88471: 90→24 (제단 링 9.55m→2.55m · 밀도 +275%) */")

# ══════════════════════════════════════════════════════════════════════════
# 3) 전 NPC 대화/상점 좌측 50% 풀하이트(100vh) 바스트업 CSS + talking_island 게이트 제거
# ══════════════════════════════════════════════════════════════════════════
rep('ns-css', """.ns-flex{display:flex;min-height:0;flex:1 1 auto;overflow:hidden}
.ns-npc{flex:0 0 clamp(150px,26%,230px);position:relative;overflow:hidden;background:radial-gradient(120% 70% at 50% 100%,rgba(72,54,26,.55),rgba(8,10,13,.96) 72%);border-right:1px solid rgba(200,155,60,.28);display:flex;align-items:flex-end;justify-content:center}
.ns-npc-img{display:block;width:100%;height:100%;max-height:100%;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 6px 14px rgba(0,0,0,.65))}
.ns-main{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;min-height:0}""",
    """/* v5.6.48 #87967~#88205: 전 NPC 대화/상점 = 화면 전체 레이어 · 좌측 50% 풀하이트(100vh) 바스트업 · 우측 50% 상점 패널 */
#npcShopModal{padding:0!important;background:rgba(3,6,9,.80)}
#npcShopModal .ns-box{width:100vw!important;max-width:100vw!important;height:100vh!important;max-height:100vh!important;border:0!important;border-radius:0!important;box-shadow:none!important;background:linear-gradient(90deg,rgba(9,12,16,.95) 0%,rgba(9,12,16,.93) 46%,rgba(7,10,13,.985) 50%,rgba(7,10,13,.99) 100%)!important;overflow:hidden!important;flex-direction:row!important}
.ns-flex{position:absolute;inset:0;display:block;min-height:0;overflow:hidden}
.ns-npc{position:absolute;left:0;top:0;width:50vw;height:100vh;overflow:hidden;display:block;background:radial-gradient(85% 70% at 34% 100%,rgba(72,54,26,.40),rgba(8,10,13,0) 72%);border-right:0;pointer-events:none;z-index:1}
.ns-npc::after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(90deg,rgba(7,10,13,0) 70%,rgba(7,10,13,.86) 100%)}
.ns-npc-img{position:absolute;left:50%;bottom:0;transform:translateX(-50%);display:block;height:104vh;width:auto;max-width:none;max-height:none;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 8px 18px rgba(0,0,0,.65))}
.ns-main{position:absolute;left:50%;top:0;right:0;bottom:0;width:50vw;min-width:0;min-height:0;display:flex;flex-direction:column;z-index:2;padding:clamp(6px,2vh,18px) clamp(8px,2vw,24px);box-sizing:border-box}
#npcShopModal .ns-main>.ns-head,#npcShopModal .ns-main>.ns-body{border:1px solid rgba(200,155,60,.5);background:linear-gradient(180deg,rgba(16,20,24,.93),rgba(8,11,14,.97));box-shadow:0 14px 38px rgba(0,0,0,.55),inset 0 0 0 1px rgba(242,206,110,.10)}
#npcShopModal .ns-main>.ns-head{border-radius:14px 14px 0 0;border-bottom:0;padding:clamp(7px,1.8vh,15px) clamp(11px,1.5vw,20px) 7px}
#npcShopModal .ns-main>.ns-body{border-radius:0 0 14px 14px;border-top:1px solid rgba(200,155,60,.24);flex:1 1 auto;min-height:0}""")
rep('ns-media', "  .ns-npc{flex:0 0 118px}.ns-npc-img{object-position:50% 100%}",
    "  .ns-npc{position:absolute;left:0;top:0;width:50vw;height:100vh}.ns-npc-img{position:absolute;left:50%;bottom:0;height:104vh;width:auto;object-position:50% 100%}.ns-main{padding:4px 7px}")
rep('ns-gate', "  /* v5.6.38: 태초 마을 NPC 3인(미나·도현·철수) — 말 걸면 2D 대화 일러스트(좌측 풀하이트 앵커) */\n  const _n2d = (npc.dialog2d && npc.townId === 'talking_island') || (npc.townId === undefined && townId === 'talking_island' && npc.dialog2d) ? npc.dialog2d : null;",
    "  /* v5.6.48 #87967~#88205: talking_island 게이트 제거 — 모든 배치 NPC(태초 3인 + 백은 4인)가 좌측 50% 풀하이트 2D 바스트업을 표시한다 */\n  const _n2d = npc.dialog2d || null;")
rep('ns-imgver', "escHtml(_n2d) + '?v=5638\"", "escHtml(_n2d) + '?v=5648\"")
# scroll shop (v5629) — 같은 풀하이트 래퍼 + dialog2d
rep('scroll-wrap', """function v5629RenderScrollShop(box) {
  if (!box || !npcShopCur || !save || !TOWN_NPC_D) return;
  const npc = npcShopCur.npc, D = TOWN_NPC_D;
  const items = (D.shops && D.shops.scroll && D.shops.scroll.items) || [];
  const disc = v5629ScrollDiscount();
  let html = '<div class="ns-head"><div class="ns-kick">' + escHtml(npc.shopName) + ' · ' + escHtml(npc.title || '') + '</div>' +""",
    """function v5629RenderScrollShop(box) {
  if (!box || !npcShopCur || !save || !TOWN_NPC_D) return;
  const npc = npcShopCur.npc, D = TOWN_NPC_D;
  const items = (D.shops && D.shops.scroll && D.shops.scroll.items) || [];
  const disc = v5629ScrollDiscount();
  /* v5.6.48: 주문서 상점(이린)도 좌측 50% 풀하이트 바스트업 + 우측 패널 (모든 NPC 공통) */
  const _n2d = npc.dialog2d || null;
  const _nsOpen = _n2d ? ('<div class="ns-flex"><div class="ns-npc"><img class="ns-npc-img" src="' + escHtml(_n2d) + '?v=5648" alt="' + escHtml(npc.name) + ' 2D 대화 일러스트" draggable="false"></div><div class="ns-main">') : '';
  let html = _nsOpen + '<div class="ns-head"><div class="ns-kick">' + escHtml(npc.shopName) + ' · ' + escHtml(npc.title || '') + '</div>' +""")
rep('scroll-close', """(disc < 1 ? ' · 지금 아린이 모험 중! 지인 할인 10% 자동 적용!' : '') + '</div></div>';
  box.innerHTML = html;
}""",
    """(disc < 1 ? ' · 지금 아린이 모험 중! 지인 할인 10% 자동 적용!' : '') + '</div></div>' + (_n2d ? '</div></div>' : '');
  box.innerHTML = html;
}""")

# ══════════════════════════════════════════════════════════════════════════
# 4) 미니맵 존 라벨 (백은의 성채 도심 = '서부 초원' 오표시 수정) + 좌측 스탯 줄 잘림 CSS
# ══════════════════════════════════════════════════════════════════════════
rep('zone-label', """  if (state.map === 'silver_citadel') {
    const z = state.zoneDef || currentZoneDef();
    if (z) return short ? (z.idx + ' ' + z.short) : (MAP_DEFS.silver_citadel.idx + ' 백은의 성채 · ' + z.name);
    return short ? MAP_DEFS.silver_citadel.short : (MAP_DEFS.silver_citadel.idx + ' ' + MAP_DEFS.silver_citadel.name);
  }""",
    """  if (state.map === 'silver_citadel') {
    /* v5.6.48 #3009: 성벽 안 도심(silver_city) = '백은의 성채' — 옛 «서부 초원» 오표시 수정 */
    try {
      const _sz = (karinaUnit && typeof safeZoneAtWorld === 'function') ? safeZoneAtWorld(karinaUnit.x, karinaUnit.z) : null;
      if (_sz && _sz.id === 'silver_city') return short ? '백은의 성채' : '③ 백은의 성채 · 백은 마을';
    } catch (eSZ) {}
    const z = state.zoneDef || currentZoneDef();
    if (z) return short ? (z.idx + ' ' + z.short) : (MAP_DEFS.silver_citadel.idx + ' 백은의 성채 · ' + z.name);
    return short ? MAP_DEFS.silver_citadel.short : (MAP_DEFS.silver_citadel.idx + ' ' + MAP_DEFS.silver_citadel.name);
  }""")
rep('zone-key', "  const key = state.map + '|' + (state.zoneDef ? state.zoneDef.id : '');",
    "  const _szK = (state.map === 'silver_citadel' && karinaUnit && typeof safeZoneAtWorld === 'function') ? ((safeZoneAtWorld(karinaUnit.x, karinaUnit.z) || {}).id || '') : '';\n  const key = state.map + '|' + (state.zoneDef ? state.zoneDef.id : '') + '|' + _szK;   /* v5.6.48 #3009: 성채 도심 진입 시 라벨 즉시 갱신 */")

# ══════════════════════════════════════════════════════════════════════════
# 5) 한국어 받침 자동 조사 (josa) + '이(가)'/'을(를)' 교정 (#3013)
# ══════════════════════════════════════════════════════════════════════════
ESC_ANCHOR = "const escHtml = s => String(s).replace(/[&<>\"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '\"': '&quot;', \"'\": '&#39;' }[c]));"
if s.count(ESC_ANCHOR) != 1:
    raise SystemExit('escHtml anchor not found: %d' % s.count(ESC_ANCHOR))
josa_fn = """
/* v5.6.48 #3013: 한국어 받침 자동 조사 — josa('모르가나','이','가') → '가' (모르가나가) */
function josa(word, withBatchim, noBatchim) {
  var w = String(word == null ? '' : word).trim();
  if (!w) return noBatchim;
  var ch = w.charCodeAt(w.length - 1);
  var has = false;
  if (ch >= 0xAC00 && ch <= 0xD7A3) has = ((ch - 0xAC00) % 28) !== 0;
  else if (ch >= 0x30 && ch <= 0x39) has = ('013678'.indexOf(String.fromCharCode(ch)) >= 0);
  else if ((ch >= 65 && ch <= 90) || (ch >= 97 && ch <= 122)) { var up = String.fromCharCode(ch).toUpperCase(); has = ('LMNRKQXFGH'.indexOf(up) >= 0); }
  return has ? withBatchim : noBatchim;
}
"""
s = s.replace(ESC_ANCHOR, ESC_ANCHOR + '\n' + josa_fn)
LOG.append('josa.helper')
rep('josa.codex', "'<div class=\"v5631-head\"><span>스킬 도감 · ' + escHtml(v5631ClassOf(c) || '-') + '</span><small>' + escHtml(c.name) + ' 이 배울 수 있는 스킬 · 밝은 줄 = 습득</small></div>'",
    "'<div class=\"v5631-head\"><span>스킬 도감 · ' + escHtml(v5631ClassOf(c) || '-') + '</span><small>' + escHtml(c.name) + josa(c.name, '이', '가') + ' 배울 수 있는 스킬 · 밝은 줄 = 습득</small></div>'")
rep('josa.obliv', "' + escHtml(c.name) + ' 이(가) 습득한 공용 스킬이 없습니다", "' + escHtml(c.name) + josa(c.name, '이', '가') + ' 습득한 공용 스킬이 없습니다")
rep('josa.revive1', "'부활 — ' + c.name + '이(가) 부활 주문서로", "'부활 — ' + c.name + josa(c.name, '이', '가') + ' 부활 주문서로")
rep('josa.revive2', "pushFallenStory('성서의 찬가 — ' + f.name + '이(가) 유저 지정 부활로", "pushFallenStory('성서의 찬가 — ' + f.name + josa(f.name, '이', '가') + ' 유저 지정 부활로")
rep('josa.learn', "' + v5633Esc(e.sk.name) + '」</b>을(를) 영구 습득하고", "' + v5633Esc(e.sk.name) + '」</b>' + josa(e.sk.name, '을', '를') + ' 영구 습득하고")
rep('josa.wear', "(it ? it.name : '') + '] 을(를) 착용할 수 없어요", "(it ? it.name : '') + '] ' + josa(it ? it.name : '', '을', '를') + ' 착용할 수 없어요")
rep('josa.unequip', "slotDefName(slot) + '을(를) 가방으로 되돌렸습니다'", "slotDefName(slot) + josa(slotDefName(slot), '을', '를') + ' 가방으로 되돌렸습니다'")

# ══════════════════════════════════════════════════════════════════════════
# 6) 3026 — 전 휠·모달 backdrop-filter: blur 제거 + GPU 가속 + 물약 휠 1탭 열기 + 관성 드래그
# ══════════════════════════════════════════════════════════════════════════
blur_re = re.compile(r'(?:-webkit-)?backdrop-filter\s*:\s*blur\([^;{}]*\)[^;{}]*;?')
s, n_blur = blur_re.subn('', s)
LOG.append(f'blur.removed x{n_blur}')
assert 'backdrop-filter:blur' not in s.replace(' ', '') and '-webkit-backdrop-filter:blur' not in s.replace(' ', '')
# 물약 휠 1탭 열기 (롱프레스 제거)
rep('pw.bind', """    if (bp && !bp.__v5638bound) {
      bp.__v5638bound = true;
      let downAt = 0, longT = 0, longFired = false;
      bp.addEventListener('pointerdown', function (e) { downAt = (e.timeStamp != null ? e.timeStamp : Date.now()); longFired = false; PW.suppressNextClick = false; clearTimeout(longT); longT = setTimeout(function () { longFired = true; openPotionWheel(); PW.suppressNextClick = true; clearTimeout(PW._supT); PW._supT = setTimeout(function () { PW.suppressNextClick = false; }, 2600); }, (PW.longMs || 260)); }, true);
      bp.addEventListener('pointerup', function (e) { clearTimeout(longT); const dt = (e.timeStamp != null ? e.timeStamp : Date.now()) - downAt; if (longFired) { e.preventDefault(); e.stopImmediatePropagation(); return; } if (dt < (PW.longMs || 260)) { e.preventDefault(); e.stopImmediatePropagation(); if (PW.open) closePotionWheel(); else quickUsePotion(); } }, true);
      bp.addEventListener('pointercancel', function () { clearTimeout(longT); }, true);
      bp.addEventListener('click', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);
      bp.addEventListener('contextmenu', function (e) { e.preventDefault(); openPotionWheel(); }, true);
    }""",
    """    if (bp && !bp.__v5638bound) {
      bp.__v5638bound = true;
      /* v5.6.48 #88419: 롱프레스(꾹 누르기) 제거 — 여정·장비 휠과 똑같이 «1탭 열기 + 가벼운 드래그 회전» 통일 (즉시 복용은 휠 카드 [복용]) */
      bp.addEventListener('click', function (e) { e.preventDefault(); e.stopImmediatePropagation(); try { if (PW.open) closePotionWheel(); else openPotionWheel(); unlockAudio(); } catch (e2) {} }, true);
      bp.addEventListener('contextmenu', function (e) { e.preventDefault(); }, true);
    }""")
rep('pw.hint', "'<div class=\"jw-hint\">짧게 탭 = 즉시 복용 · 길게 누르기 = 회전 휠 열기</div>'", "'<div class=\"jw-hint\">탭 = 열기/닫기 · 가볍게 드래그해 회전 · 카드의 [복용]으로 즉시 마시기</div>'")
# 노드 배치 translate3d
rep('ring.translate3d', "nd.style.transform = 'translate(' + (Math.sin(ang) * rr).toFixed(1) + 'px,' + (-Math.cos(ang) * rr).toFixed(1) + 'px)';",
    "nd.style.transform = 'translate3d(' + (Math.sin(ang) * rr).toFixed(1) + 'px,' + (-Math.cos(ang) * rr).toFixed(1) + 'px,0) rotate(0.001deg)';   /* v5.6.48: GPU 합성 레이어 고정 */")
# 여정 휠 드래그 관성
rep('rw.pointerdown', "    wrap.addEventListener('pointerdown', function (e) { const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; wrap.classList.add('drag'); RW.drag = { x0: e.clientX, rot0: RW.rot, moved: 0, ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });\n    wrap.addEventListener('pointermove', function (e) { if (!RW.drag) return; const dx = e.clientX - RW.drag.x0; RW.drag.moved = Math.abs(dx); RW.rot = RW.drag.rot0 - dx * 0.42; applyRingRot(); });\n    const end = function () { if (!RW.drag) return; wrap.classList.remove('drag'); const moved = RW.drag.moved, tapI = (moved < 10) ? RW.drag.ni : null; RW.drag = null; const n = (RW.vis && RW.vis.length) || RW.items.length || 1; const step = 360 / Math.max(1, n); let i = Math.round(-RW.rot / step); i = ((i % n) + n) % n; if (tapI != null && isFinite(tapI)) { i = ((tapI % n) + n) % n; RW.confirm = false; } /* v5.6.39: setPointerCapture 로 click 이 wrap 으로 재타깃돼도 노드 탭 선택 동작 */ RW.idx = i; RW.rot = -i * step; applyRingRot(); renderRumor(); };",
    "    wrap.addEventListener('pointerdown', function (e) { try { if (RW.raf) cancelAnimationFrame(RW.raf); } catch (e0) {} RW.raf = 0; const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; wrap.classList.add('drag'); RW.drag = { x0: e.clientX, rot0: RW.rot, moved: 0, vx: 0, lx: e.clientX, lt: (performance.now ? performance.now() : Date.now()), ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });\n    wrap.addEventListener('pointermove', function (e) { if (!RW.drag) return; const nowT = (performance.now ? performance.now() : Date.now()); const dt = Math.max(1, nowT - RW.drag.lt); const dx = e.clientX - RW.drag.x0; RW.drag.vx = (e.clientX - RW.drag.lx) / dt * 1000; RW.drag.lx = e.clientX; RW.drag.lt = nowT; RW.drag.moved = Math.max(RW.drag.moved || 0, Math.abs(dx)); RW.rot = RW.drag.rot0 - dx * 0.42; applyRingRot(); });\n    const end = function () { if (!RW.drag) return; wrap.classList.remove('drag'); const d0 = RW.drag; RW.drag = null; const moved = d0.moved || 0, tapI = (moved < 10) ? d0.ni : null; const n = (RW.vis && RW.vis.length) || RW.items.length || 1; const step = 360 / Math.max(1, n); const snap = function () { let i = Math.round(-RW.rot / step); i = ((i % n) + n) % n; RW.idx = i; RW.rot = -i * step; applyRingRot(); renderRumor(); }; if (tapI != null && isFinite(tapI)) { let i = ((tapI % n) + n) % n; RW.confirm = false; RW.idx = i; RW.rot = -i * step; applyRingRot(); renderRumor(); return; } /* v5.6.48: 관성 감쇠 → 가까운 칸 스냅 */ let vel = -(d0.vx || 0) * 0.42 / 1000; if (Math.abs(vel) > 0.012) { let lastT = (performance.now ? performance.now() : Date.now()); const spin = function () { const nowT = (performance.now ? performance.now() : Date.now()); const dt = Math.min(40, nowT - lastT); lastT = nowT; RW.rot += vel * dt; applyRingRot(); vel *= Math.pow(0.92, dt / 16.67); if (Math.abs(vel) > 0.012) { RW.raf = requestAnimationFrame(spin); } else { RW.raf = 0; snap(); } }; RW.raf = requestAnimationFrame(spin); } else snap(); };")
# 물약 휠 드래그 관성
rep('pw.pointerdown', "    wrap.addEventListener('pointerdown', function (e) { const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; wrap.classList.add('drag'); PW.drag = { x0: e.clientX, rot0: PW.rot, moved: 0, ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });\n    wrap.addEventListener('pointermove', function (e) { if (!PW.drag) return; const dx = e.clientX - PW.drag.x0; PW.drag.moved = Math.max(PW.drag.moved || 0, Math.abs(dx)); PW.rot = PW.drag.rot0 - dx * 0.5; applyPwRot(); });\n    const end = function () { if (!PW.drag) return; wrap.classList.remove('drag'); const moved = PW.drag.moved || 0, tapI = (moved < 10) ? PW.drag.ni : null; PW.drag = null; const step = 90; let i = Math.round(-PW.rot / step); i = ((i % 4) + 4) % 4; if (tapI != null && isFinite(tapI)) i = ((tapI % 4) + 4) % 4; /* v5.6.39: 노드 탭 선택 */ PW.idx = i; PW.rot = -i * step; applyPwRot(); renderPotionWheel(); };",
    "    wrap.addEventListener('pointerdown', function (e) { try { if (PW.raf) cancelAnimationFrame(PW.raf); } catch (e0) {} PW.raf = 0; const _nd = (e.target && e.target.closest) ? e.target.closest('.jw-node') : null; wrap.classList.add('drag'); PW.drag = { x0: e.clientX, rot0: PW.rot, moved: 0, vx: 0, lx: e.clientX, lt: (performance.now ? performance.now() : Date.now()), ni: (_nd && _nd.dataset && _nd.dataset.i != null) ? Number(_nd.dataset.i) : null }; try { wrap.setPointerCapture(e.pointerId); } catch (e2) {} });\n    wrap.addEventListener('pointermove', function (e) { if (!PW.drag) return; const nowT = (performance.now ? performance.now() : Date.now()); const dt = Math.max(1, nowT - PW.drag.lt); const dx = e.clientX - PW.drag.x0; PW.drag.vx = (e.clientX - PW.drag.lx) / dt * 1000; PW.drag.lx = e.clientX; PW.drag.lt = nowT; PW.drag.moved = Math.max(PW.drag.moved || 0, Math.abs(dx)); PW.rot = PW.drag.rot0 - dx * 0.5; applyPwRot(); });\n    const end = function () { if (!PW.drag) return; wrap.classList.remove('drag'); const d0 = PW.drag; PW.drag = null; const moved = d0.moved || 0, tapI = (moved < 10) ? d0.ni : null; const step = 90; const snap = function () { let i = Math.round(-PW.rot / step); i = ((i % 4) + 4) % 4; PW.idx = i; PW.rot = -i * step; applyPwRot(); renderPotionWheel(); }; if (tapI != null && isFinite(tapI)) { PW.idx = ((tapI % 4) + 4) % 4; PW.rot = -PW.idx * step; applyPwRot(); renderPotionWheel(); return; } /* v5.6.48: 관성 감쇠 → 90° 칸 스냅 */ let vel = -(d0.vx || 0) * 0.5 / 1000; if (Math.abs(vel) > 0.012) { let lastT = (performance.now ? performance.now() : Date.now()); const spin = function () { const nowT = (performance.now ? performance.now() : Date.now()); const dt = Math.min(40, nowT - lastT); lastT = nowT; PW.rot += vel * dt; applyPwRot(); vel *= Math.pow(0.90, dt / 16.67); if (Math.abs(vel) > 0.012) { PW.raf = requestAnimationFrame(spin); } else { PW.raf = 0; snap(); } }; PW.raf = requestAnimationFrame(spin); } else snap(); };")

# ══════════════════════════════════════════════════════════════════════════
# 7) 세아 「성서의 찬가」 성역 장판 — 판정·시각 모두 3m(활성화 집중) / 5m(평소 상시) (#88522·#88533)
# ══════════════════════════════════════════════════════════════════════════
rep('aura.cfg', "    /* wu ↔ m — 보드·README 관례 1wu ≈ 2.56m (1024px = 23.49m → 외곽 골드 헤어라인 436.0px = 반경 10.0m · 내부 샴페인 링 218.15px = 5.0m, aura README §4 실측) */\n    WU_PER_M: 1 / 2.56,\n    AURA_PLANE_SIDE_M: 23.49,\n    AURA_RADIUS_M: 10.0, AURA_INNER_M: 5.0,\n    AURA_ROT_DEG_S: 0.6, AURA_ROT_RAD_S: 0.6 * Math.PI / 180,\n    AURA_OP_MIN: 0.85, AURA_OP_MAX: 1.0, AURA_BREATH_PERIOD_S: 4.5,\n    AURA_FOCUS_SCALE: 0.5, AURA_FOCUS_TWEEN_S: 0.6, AURA_FOCUS_SEC: 20,",
    "    /* v5.6.48 #88522·#88533 마스터 확정: 판정·시각 반경 모두 3m(활성화 집중) / 5m(평소 상시) — 구 5m/10m → 축소 (0 크레딧 텍스처 방사형 리맵: 내부 링 0.6R = 3m · 외곽 1.0R = 5m) */\n    WU_PER_M: 1 / 2.56,\n    AURA_PLANE_SIDE_M: 11.745,\n    AURA_RADIUS_M: 5.0, AURA_INNER_M: 3.0,\n    AURA_ROT_DEG_S: 0.6, AURA_ROT_RAD_S: 0.6 * Math.PI / 180,\n    AURA_OP_MIN: 0.66, AURA_OP_MAX: 0.84, AURA_BREATH_PERIOD_S: 4.5,\n    AURA_FOCUS_SCALE: 0.6, AURA_FOCUS_TWEEN_S: 0.6, AURA_FOCUS_SEC: 20,")
rep('aura.art', "    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura.webp?v=5648',", "    EL_AURA_ART: 'assets/vfx/sea_sanctuary_aura_v5648.webp?v=5648',")
rep('aura.mat', "const mat = new THREE.MeshBasicMaterial({ map: AURA.tex || null, color: 0xffffff, transparent: true, opacity: 0.92, depthWrite: false",
    "const mat = new THREE.MeshBasicMaterial({ map: AURA.tex || null, color: 0xffffff, transparent: true, opacity: 0.74, depthWrite: false")
rep('aura.healzones', "        if (focused) { if (d <= rOuterW + 1e-6) { zone = 'focus5m'; pct = isSelf ? 0.05 : 0.03; } }\n        else if (d <= rInnerW + 1e-6) { zone = 'inner5m'; pct = isSelf ? 0.05 : 0.03; }\n        else if (d <= rOuterW + 1e-6) { zone = 'outer10m'; pct = isSelf ? 0.03 : 0.015; }",
    "        if (focused) { if (d <= rOuterW + 1e-6) { zone = 'focus3m'; pct = isSelf ? 0.05 : 0.03; } }\n        else if (d <= rInnerW + 1e-6) { zone = 'inner3m'; pct = isSelf ? 0.05 : 0.03; }\n        else if (d <= rOuterW + 1e-6) { zone = 'outer5m'; pct = isSelf ? 0.03 : 0.015; }")
rep('aura.op', "      /* uOpacity 0.85~1.0 호흡 */\n      const op = 0.925 + 0.075 * Math.sin((t || 0) * (2 * Math.PI / V5646.AURA_BREATH_PERIOD_S));",
    "      /* v5.6.48 #88522: uOpacity 은은하게(0.66~0.84) 호흡 — 3m/5m 축소와 함께 과하지 않게 */\n      const op = 0.75 + 0.085 * Math.sin((t || 0) * (2 * Math.PI / V5646.AURA_BREATH_PERIOD_S));")
rep('aura.focustext', "/* 활성화(지정 부활) 시 5m 집중 축소 트윈 (0.6s) */", "/* 활성화(지정 부활) 시 3m 집중 축소 트윈 (0.6s) */")
rep('aura.passiveinfo', "focusNote: '활성화(유저 지정 부활) 시 10m→5m 집중 축소 · 5m 이내 전원 3%/본인 5%' },",
    "focusNote: 'v5.6.48: 평소 3m(아군 3%/본인 5%) + 3~5m(아군 1.5%/본인 3%) · 활성화(유저 지정 부활) 시 3m 집중(전원 3%/본인 5%)' },")
rep('aura.skilldesc', "desc: '패시브 — 상시 이중 동심원 벚꽃 성역 장판 (진주 화이트 + 옅은 샴페인 골드 · 0.6°/s 회전 · 호흡) : 5m 이내 3초마다 아군 최대 HP 3% / 세아 본인 5% · 5~10m 이내 1.5% / 본인 3% · 활성화 시 5m 집중 축소 + 공격 마법 70% · 기본 공격 +15% · 액티브 — 유저 지정 부활 (12시간 실시간 쿨타임 · 즉시 자동 불가 · 추후 유저 간 거래 가능) · MP 58 · 4×4 16f 플립북' },",
    "desc: '패시브 — 상시 이중 동심원 벚꽃 성역 장판 (진주 화이트 + 옅은 샴페인 골드 · 0.6°/s 회전 · 호흡) : 3m 이내 3초마다 아군 최대 HP 3% / 세아 본인 5% · 3~5m 이내 1.5% / 본인 3% · 활성화 시 3m 집중 축소 + 공격 마법 70% · 기본 공격 +15% · 액티브 — 유저 지정 부활 (12시간 실시간 쿨타임 · 즉시 자동 불가 · 추후 유저 간 거래 가능) · MP 58 · 4×4 16f 플립북' },")
rep('aura.falltext', "'<div class=\"s\">유저 지정 부활 — 「성서의 찬가」 패시브 성역 5m 집중 축소 · 12시간 쿨타임</div>'", "'<div class=\"s\">유저 지정 부활 — 「성서의 찬가」 패시브 성역 3m 집중 축소 · 12시간 쿨타임</div>'")
rep('aura.slottip', "tip: '성서의 찬가 — 히든 고유(패시브+액티브 1개) · MP 58 · 패시브: 상시 이중 동심원 성역 장판(5m 이내 3초마다 아군 3%/본인 5% · 10m 이내 1.5%/본인 3% · 활성화 시 5m 집중) + 공격 마법 70% · 기본 공격 +15% · 액티브: 유저 지정 부활(12시간 실시간 쿨타임 · 자동 발동 없음 · 추후 거래 가능)'",
    "tip: '성서의 찬가 — 히든 고유(패시브+액티브 1개) · MP 58 · 패시브: 상시 이중 동심원 성역 장판(3m 이내 3초마다 아군 3%/본인 5% · 3~5m 이내 1.5%/본인 3% · 활성화 시 3m 집중) + 공격 마법 70% · 기본 공격 +15% · 액티브: 유저 지정 부활(12시간 실시간 쿨타임 · 자동 발동 없음 · 추후 거래 가능)'")
rep('aura.comment', "패시브 — 상시 이중 동심원 벚꽃 성역 장판 (texture 1024² · PlaneGeometry 한 변 23.49m → 외곽 골드 헤어라인 = 반경 10m, 내부 샴페인 링 = 5m)",
    "패시브 — 상시 이중 동심원 벚꽃 성역 장판 (texture 1024² · PlaneGeometry 한 변 11.745m → 외곽 골드 헤어라인 = 반경 5m, 내부 샴페인 링 = 3m · v5.6.48 #88533 3m/5m)")
rep('aura.comment2', "· 기본 10m → 활성화(지정 부활) 시 5m 로 0.6s 트윈 축소\n                · 5m 이내 3초마다 아군 최대 HP 3% / 세아 본인 5% · 5~10m 이내 1.5% / 본인 3% (5m 집중 중엔 5m 이내 전원 3%/5%)",
    "· 기본 5m → 활성화(지정 부활) 시 3m 로 0.6s 트윈 축소 (v5.6.48 #88533)\n                · 3m 이내 3초마다 아군 최대 HP 3% / 세아 본인 5% · 3~5m 이내 1.5% / 본인 3% (3m 집중 중엔 3m 이내 전원 3%/5%)")

# ══════════════════════════════════════════════════════════════════════════
# 8) 성향 +49종 실연결 (151→200 · 라이브 152→201종) + 히든 패시브 표시
# ══════════════════════════════════════════════════════════════════════════
rep('traits.script', '<script src="assets/jiu_v54_data.js"></script>', '<script src="assets/jiu_v54_data.js"></script>\n<script src="assets/traits_200_added_49.js?v=5648"></script>')
rep('traits.merge', """const TRAIT_BY = {};
TRAITS.forEach(t => { TRAIT_BY[t.id] = t; });""",
    """/* v5.6.48 — 성향 +49종 확장팩 실연결 (151→200 · 라이브 152→201종 · 0 크레딧 · emblem SVG 키 · 이모지 0) */
(function mergeTraitsV5648() {
  const D = (typeof window !== 'undefined' && window.JIU_TRAITS_200) ? window.JIU_TRAITS_200 : null;
  if (!D || !Array.isArray(D.added_49)) return;
  const KEYMAP = { magicHitAdd: 'hitAdd', critPtsAdd: 'critAdd', hpStealAdd: 'leechAdd', critDmgAdd: 'critDmgPct', aspdPtsAdd: 'aspdPts', evadeAdd: 'evadeAdd' };
  const have = new Set(TRAITS.map(t => t.id));
  for (const t of D.added_49) {
    if (have.has(t.id)) continue;
    const mods = {};
    for (const k in (t.mods || {})) mods[KEYMAP[k] || k] = t.mods[k];
    const tr = { id: t.id, name: t.name, emblem: t.emblem_id || t.emblem || t.id, axis: t.axis, grade: t.grade, archetype: t.archetype, theme: t.theme, desc: t.desc, mods };
    if (t.passive) { tr.passive = t.passive; tr.passiveDesc = t.passive_desc || null; }
    TRAITS.push(tr); have.add(t.id);
  }
})();
const TRAIT_BY = {};
TRAITS.forEach(t => { TRAIT_BY[t.id] = t; });""")
rep('traits.pcol', "const PASSIVE_COLOR = { awakened: '#ff9d5c', immortal: '#ffd25a', fatelord: '#b78cff', transcendent: '#8fe8ff', goddessenvoy: '#ffe9a8', starborn: '#fff1b8' };",
    "const PASSIVE_COLOR = { awakened: '#ff9d5c', immortal: '#ffd25a', fatelord: '#b78cff', transcendent: '#8fe8ff', goddessenvoy: '#ffe9a8', starborn: '#fff1b8', sacredspring: '#bfe6ff', eternalspirit: '#c8b6ff' };")
rep('traits.pem', "const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star' };",
    "const PASSIVE_EM = { awakened: 'bolt', immortal: 'heart', fatelord: 'knot', transcendent: 'eye', goddessenvoy: 'wing', starborn: 'star', sacredspring: 'wing', eternalspirit: 'star' };")

# ══════════════════════════════════════════════════════════════════════════
# 9) 3013 장비·스킬 휠 스킬 목록 정렬 (내 직업만 → ① 내 고유/습득 → ② 보유 스킬북 ×1+ → ③ 미습득 내 직업 공용)
# ══════════════════════════════════════════════════════════════════════════
rep('codex.sort', """function v5631CodexRowsHtml(c, tierFilter) {
  var html = '';
  var mineOnly = (tierFilter === 'mine');
  var tiers = (tierFilter === 'all' || mineOnly) ? V5631_TIER_ORDER : [tierFilter];""",
    """function v5631CodexRowsHtml(c, tierFilter) {
  var html = '';
  var mineOnly = (tierFilter === 'mine');
  /* v5.6.48 #3013: 기본 «내 직업» 목록 = 다른 직업 숨김 → ① 내 고유/습득 → ② 보유 중인 스킬북(×1+) → ③ 미습득 내 직업 공용 */
  if (mineOnly) {
    var mine = [];
    for (var ui = 0; ui < V5631_UNIQUES.length; ui++) { var uq = V5631_UNIQUES[ui]; if (uq.owner === (c && c.key)) mine.push(uq); }
    for (var si = 0; si < V5631_SKILLS.length; si++) { var skm = V5631_SKILLS[si]; if (v5631CanUseClass(c, skm)) mine.push(skm); }
    var g1 = [], g2 = [], g3 = [];
    for (var mi = 0; mi < mine.length; mi++) {
      var sm = mine[mi]; var lrn = v5631IsLearned(c, sm);
      if (lrn) g1.push(sm);
      else if (sm.tier !== 'unique' && v5631BookCount(sm.bookId) > 0) g2.push(sm);
      else g3.push(sm);
    }
    var trank = {}; V5631_TIER_ORDER.forEach(function (t, i) { trank[t] = i; });
    var cmp = function (a, b) { return ((trank[a.tier] || 0) - (trank[b.tier] || 0)) || String(a.name).localeCompare(String(b.name), 'ko'); };
    g1.sort(cmp); g2.sort(cmp); g3.sort(cmp);
    var secs = [
      { key: 1, label: '① 내 고유 · 습득', list: g1, color: '#f2ce6e' },
      { key: 2, label: '② 보유 중인 스킬북', list: g2, color: '#8ff5d6' },
      { key: 3, label: '③ 배울 수 있는 내 직업 스킬', list: g3, color: '#cfd6e2' }
    ];
    for (var gi = 0; gi < secs.length; gi++) {
      var sc = secs[gi]; if (!sc.list.length) continue;
      html += '<div class="v5631-tierhd v5648-group" data-v5648-group="' + sc.key + '" style="color:' + sc.color + '">' + sc.label + ' <span style="opacity:.75;font-weight:700">' + sc.list.length + '</span><i></i></div>';
      for (var li = 0; li < sc.list.length; li++) {
        var sk2 = sc.list[li]; var tm2 = V5631_TIER[sk2.tier]; var lr2 = v5631IsLearned(c, sk2); var bc2 = (sk2.tier === 'unique') ? 0 : v5631BookCount(sk2.bookId);
        var cls2 = 'v5631-row ' + (lr2 ? 'learned' : 'unlearned') + (V5631_UI.sel === sk2.id ? ' sel' : '');
        var badge2 = sk2.tier === 'unique' ? '<span class="v5631-badge unq">고유</span>' : (lr2 ? '<span class="v5631-badge on">습득</span>' : (bc2 > 0 ? '<span class="v5631-badge" style="color:#8ff5d6;background:rgba(14,42,34,.92);border:1px solid rgba(127,235,190,.6)">스킬북 ×' + bc2 + '</span>' : '<span class="v5631-badge off">미습득</span>'));
        html += '<div class="' + cls2 + '" data-v5631-skill="' + sk2.id + '" data-v5648-g="' + sc.key + '" style="--vc:' + tm2.color + '" role="button" tabindex="0">' +
          '<span class="v5631-ric"><img src="' + sk2.icon + '" alt="" draggable="false"></span>' +
          '<div class="v5631-rtx"><div class="v5631-rn">' + escHtml(sk2.name) + badge2 + '</div>' +
          '<div class="v5631-rb">' + escHtml(sk2.jobText + (sk2.tier === 'unique' ? ' · ' + sk2.ownerName : '') + ' · ' + tm2.name + ' · ' + sk2.desc) + '</div></div>' +
          '<span class="v5631-rg" style="color:' + tm2.color + '">' + tm2.name + '</span></div>';
      }
    }
    return html;
  }
  var tiers = (tierFilter === 'all') ? V5631_TIER_ORDER : [tierFilter];""")

# ══════════════════════════════════════════════════════════════════════════
# 10) 설정 ⚙ — [스킬북 종류별 ×1 지급 (체험)] 버튼 (#88552)
# ══════════════════════════════════════════════════════════════════════════
rep('grant.button', "    '<button class=\"btn\" id=\"btnSeaLeader\" type=\"button\" data-act=\"v5647-sea-leader\" style=\"border-color:rgba(246,206,224,.7);color:#ffe9f2\">🕊️ [세아를 리더로 — 현재 세이브 체험]</button>' +",
    "    '<button class=\"btn\" id=\"btnSeaLeader\" type=\"button\" data-act=\"v5647-sea-leader\" style=\"border-color:rgba(246,206,224,.7);color:#ffe9f2\">🕊️ [세아를 리더로 — 현재 세이브 체험]</button>' +\n    '<button class=\"btn\" id=\"btnV5648BookGrant\" type=\"button\" data-act=\"v5648-book-grant\" style=\"border-color:rgba(127,235,190,.85);color:#b9f5df\">[스킬북 종류별 ×1 지급 (체험)]</button>' +")
rep('grant.note', "· <b>[세아를 리더로 — 현재 세이브 체험]</b> — 진행(레벨·경험치·장비·동료·루멘)은 그대로 두고 리더 슬롯만 성녀 세아로 바꿉니다.</div>';",
    "· <b>[세아를 리더로 — 현재 세이브 체험]</b> — 진행(레벨·경험치·장비·동료·루멘)은 그대로 두고 리더 슬롯만 성녀 세아로 바꿉니다.<br>· <b>[스킬북 종류별 ×1 지급 (체험)]</b> — 현재 정식 아이콘 스킬북(일반~전설 등급 스킬북 + 은혜의 빛줄기 · 정령 소환 등 공용 스킬북 전 종류)을 가방에 <b>×1씩</b> 즉시 지급합니다. (가챠 확률·드랍표 무변경 · v90 숨김 찌꺼기 제외)</div>';")
rep('grant.settingsApi', "settingsButtons: Array.from(document.querySelectorAll('#sheetBody [data-act=\"v5647-sea-newgame\"], #sheetBody [data-act=\"v5647-sea-leader\"], #sheetTabs [data-act=\"v5647-sea-newgame\"]",
    "settingsButtons: Array.from(document.querySelectorAll('#sheetBody [data-act=\"v5647-sea-newgame\"], #sheetBody [data-act=\"v5647-sea-leader\"], #sheetBody [data-act=\"v5648-book-grant\"], #sheetTabs [data-act=\"v5647-sea-newgame\"]")

# ══════════════════════════════════════════════════════════════════════════
# 11) 세아 × 요정의 안개숲 서사·인연 대사팩 (5막 + 30줄) 실연결
# ══════════════════════════════════════════════════════════════════════════
rep('lore.script', '<script src="assets/jiu3d_winter_story_v5640.js?v=5648"></script>', '<script src="assets/jiu3d_winter_story_v5640.js?v=5648"></script>\n<script src="assets/jiu3d_sea_lore_v5648.js?v=5648"></script>')
rep('lore.codex', "  try { const WS = window.JIU3D_WINTER_STORY; if (WS && WS.html) h += WS.html(save); } catch (eWS) {}\n  return h;",
    "  try { const WS = window.JIU3D_WINTER_STORY; if (WS && WS.html) h += WS.html(save); } catch (eWS) {}\n  try { const SL = window.JIU3D_SEA_LORE; if (SL && SL.html) h += SL.html(save); } catch (eSL) {}   /* v5.6.48: 성녀 세아 — 안개숲이 키운 아이 5막 */\n  return h;")
rep('chatter.load', """      const ls = (j && Array.isArray(j.lines)) ? j.lines.filter(function (l) { return l && l.text && l.id; }) : [];
      CH.lines = ls; CH.byMap = {}; CH.byZone = {};
      for (let i = 0; i < ls.length; i++) {
        const l = ls[i];
        if (l.mapKey) (CH.byMap[l.mapKey] = CH.byMap[l.mapKey] || []).push(l);
        if (l.zoneId) (CH.byZone[l.zoneId] = CH.byZone[l.zoneId] || []).push(l);
      }
      CH.loaded = true; CH.err = null; CH.loading = null; CH.source = 'assets/story_v5647/sea_cherry_chatter_20.json';
      return CH.lines;
    }).catch(function (e) { CH.err = String(e && e.message || e); CH.loading = null; CH.errors++; return CH.lines; });""",
    """      const ls = (j && Array.isArray(j.lines)) ? j.lines.filter(function (l) { return l && l.text && l.id; }) : [];
      /* v5.6.48: 세아 × 요정의 안개숲 교차 인연 대사 30줄(15교차) 합류 — 상대 1줄 → 세아 1줄 순서쌍 */
      return fetch('assets/story_v5648/sea_cross_dialogues_30.json?v=5648').then(function (r2) { return r2 && r2.ok ? r2.json() : null; }).catch(function () { return null; }).then(function (j2) {
        const ex = (j2 && Array.isArray(j2.lines)) ? j2.lines : [];
        for (let e = 0; e < ex.length; e++) {
          const l = ex[e]; if (!l || !l.text || !l.id) continue;
          const c = Object.assign({}, l);
          if (!c.mapKey) c.mapKey = (c.exchangeNo === 9) ? 'catacomb' : 'silver_citadel';   /* 무대 고정 교차: 백은 도서관·분수 대광장 → silver_citadel · 지하묘지 → catacomb */
          c.zoneLive = true;
          if (!c.locationKey) c.locationKey = c.zoneId || c.mapKey;
          if (!c.location) c.location = c.place || c.zoneName || '';
          ls.push(c);
        }
        CH.lines = ls; CH.byMap = {}; CH.byZone = {};
        for (let i = 0; i < ls.length; i++) {
          const l = ls[i];
          if (l.mapKey) (CH.byMap[l.mapKey] = CH.byMap[l.mapKey] || []).push(l);
          if (l.zoneId) (CH.byZone[l.zoneId] = CH.byZone[l.zoneId] || []).push(l);
        }
        CH.loaded = true; CH.err = null; CH.loading = null; CH.source = 'assets/story_v5647/sea_cherry_chatter_20.json + assets/story_v5648/sea_cross_dialogues_30.json';
        return CH.lines;
      });
    }).catch(function (e) { CH.err = String(e && e.message || e); CH.loading = null; CH.errors++; return CH.lines; });""")
rep('chatter.pair', """  function v5647PickLive(pool, zoneId) {
    const ctx = { lastId: CH.lastId, lastSpeaker: CH.lastSpeaker, seen: (save && save.v5647Chatter && save.v5647Chatter.seen) || {} };
    return v5647PickFrom(pool, zoneId, ctx);
  }""",
    """  function v5647PickLive(pool, zoneId) {
    const seen = (save && save.v5647Chatter && save.v5647Chatter.seen) || {};
    /* v5.6.48: 교차 인연 30줄 — 상대 줄(xd_짝수 아닌 홀수) 바로 다음엔 짝이 되는 세아 줄을 이어서 띄운다 */
    try {
      if (CH.lastId && /^xd_/.test(CH.lastId)) {
        const prev = (CH.lines || []).find(function (l) { return l && l.id === CH.lastId; });
        if (prev && prev.exchangeId && prev.speakerType !== 'sea') {
          const pair = pool.find(function (l) { return l && l.exchangeId === prev.exchangeId && l.speakerType === 'sea'; });
          if (pair && !seen[pair.id]) return pair;
        }
      }
    } catch (eP) {}
    const ctx = { lastId: CH.lastId, lastSpeaker: CH.lastSpeaker, seen: seen };
    return v5647PickFrom(pool, zoneId, ctx);
  }""")

# ══════════════════════════════════════════════════════════════════════════
# 12) v5.6.48 모듈 — 공용 CSS(스탯 줄 잘림 · 휠 GPU/블러0) + 스킬북 체험 지급 + 검증 API
# ══════════════════════════════════════════════════════════════════════════
MOD = r"""
/* ═════════════ v5.6.48 — 3009 스탯 줄 잘림 해소 · 3026 휠 GPU 가속 CSS · 성향 201종/세아 서사·인연 검증 · 스킬북 종류별 ×1 체험 지급 ═════════════ */
(function () {
  'use strict';
  try {
    const st = document.createElement('style'); st.id = 'v5648Css';
    st.textContent = [
      /* 3009: 좌측 미니 상태창 스탯 줄 우측 끝 «0» 잘림 해소 — 11px 아이콘 + 10px 숫자 + 좁은 간격으로 5항목이 카드 폭 안에 들어온다 */
      '.mini-status .ms-statline{gap:3px!important;font-size:9px!important;letter-spacing:-.04em!important;overflow:visible!important;flex-wrap:nowrap!important;white-space:nowrap!important;max-width:100%!important;padding:2px 0!important}',
      '.mini-status .ms-statline .st{gap:1.5px!important;flex:0 0 auto;min-width:0}',
      '.mini-status .ms-statline .jiu-si{width:11px!important;height:11px!important;background-size:125.72px 136.72px!important;background-position:calc(var(--i,0) * -11px) -125.72px!important;flex:0 0 auto}',
      '.mini-status .ms-statline .st-hit .st-hitico{width:11px!important;height:11px!important}',
      '.mini-status .ms-statline b{font-size:10px!important;letter-spacing:-.03em!important}',
      '@media (max-height:480px){.mini-status .ms-statline{gap:2px!important;font-size:8px!important}.mini-status .ms-statline .st{gap:1px!important}.mini-status .ms-statline b{font-size:8.5px!important}.mini-status .ms-statline .jiu-si{width:9px!important;height:9px!important;background-size:102.86px 111.86px!important;background-position:calc(var(--i,0) * -9px) -102.86px!important}.mini-status .ms-statline .st-hit .st-hitico{width:9px!important;height:9px!important}}',
      /* 3026: 3대 회전 휠 — blur 0 · GPU 합성 레이어(translate3d/will-change) · 반투명 어두운 배경 */
      '#rumorWheel.jiu-wheel,#potionWheel.jiu-wheel{contain:layout paint;transform:translate3d(0,0,0)}',
      '.jiu-wheel .jw-shade{background:radial-gradient(60% 68% at 50% 52%,rgba(4,7,10,.34) 0%,rgba(4,7,10,.74) 100%)!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;will-change:opacity}',
      '.jiu-wheel .jw-ringwrap{touch-action:none;will-change:transform;transform:translate3d(0,0,0)}',
      '.jiu-wheel .jw-ring{will-change:transform;backface-visibility:hidden}',
      '.jiu-wheel .jw-node{will-change:transform;backface-visibility:hidden}',
      '.jiu-wheel .jw-node .jw-ni,.jiu-wheel .jw-node .pw-ic{will-change:transform}',
      '#gearWheel .gw-ring{will-change:transform}',
      '#gearWheel .gw-slot{will-change:transform,filter}',
      '#gearWheel{contain:layout paint}',
      '.v5648-group{margin-top:6px!important}',
      '#v5648BookGrant{white-space:normal}'
    ].join('\n');
    (document.body || document.documentElement).appendChild(st);
  } catch (e) {}

  function v5648OfficialBookIds() {
    const ids = [], seen = {};
    try {
      if (window.CS && CS.synth) {
        for (let g = 0; g < 5; g++) { const gid = CS.synth.bookIdOfGrade(g); if (gid && !seen[gid]) { seen[gid] = 1; ids.push(gid); } }
      }
    } catch (e) {}
    try {
      if (typeof V5631_BOOK_SKILL !== 'undefined' && V5631_BOOK_SKILL) {
        for (const k in V5631_BOOK_SKILL) { if (Object.prototype.hasOwnProperty.call(V5631_BOOK_SKILL, k) && !seen[k]) { seen[k] = 1; ids.push(k); } }
      }
    } catch (e2) {}
    return ids;
  }
  function v5648GrantAllSkillbooks() {
    try {
      if (!window.CS || !CS.synth || !CS.synth.addBook) return { ok: false, reason: 'no_cs' };
      const ids = v5648OfficialBookIds();
      const granted = [], skipped = [];
      for (let i = 0; i < ids.length; i++) {
        const id = ids[i];
        const before = (CS.synth.bookCount ? CS.synth.bookCount(id) : 0);
        const after = CS.synth.addBook(id, 1);
        if (after != null) granted.push({ id: id, count: after, before: before }); else skipped.push(id);
      }
      try { saveNow(); updateHud(); } catch (e1) {}
      try { if (typeof toast === 'function') toast('스킬북 종류별 ×1 지급 — ' + granted.length + '종 (정식 아이콘 스킬북 · 체험)', 'teal'); } catch (e2) {}
      try { if (state.sheet === 'settings' && typeof renderSheet === 'function') renderSheet(); } catch (e3) {}
      const rec = { at: Date.now(), granted: granted.length, skipped: skipped, ids: granted.map(function (x) { return x.id; }) };
      window.__v5648BookGrant = rec;
      return { ok: true, granted: granted.length, skipped: skipped, ids: rec.ids, total: ids.length };
    } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
  }
  window.v5648GrantAllSkillbooks = v5648GrantAllSkillbooks;

  document.addEventListener('click', function (ev) {
    try {
      const tg = ev.target; if (!tg || !tg.closest) return;
      const b = tg.closest('[data-act="v5648-book-grant"]'); if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      try { v5648GrantAllSkillbooks(); } catch (e) {}
    } catch (e) {}
  }, true);

  window.__JIU_V5648__ = {
    ver: 'v5.6.48',
    grantAllSkillbooks: v5648GrantAllSkillbooks,
    officialBookIds: v5648OfficialBookIds,
    info: function () {
      try {
        const ids = v5648OfficialBookIds();
        return {
          ver: 'v5.6.48', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null,
          spans: (typeof MAP_DIMS !== 'undefined') ? { island: MAP_DIMS.island.SPAN, bridge: MAP_DIMS.bridge.SPAN, highway: MAP_DIMS.highway.SPAN, silver_citadel: MAP_DIMS.silver_citadel.SPAN, cherry_path: MAP_DIMS.cherry_path.SPAN, fairy_forest: MAP_DIMS.fairy_forest.SPAN, winter_field: MAP_DIMS.winter_field.SPAN, gear_f2: MAP_DIMS.gear_f2.SPAN, gear_f3: MAP_DIMS.gear_f3.SPAN, gear_f4: MAP_DIMS.gear_f4.SPAN, spider_b1: MAP_DIMS.spider_b1.SPAN, spider_b2: MAP_DIMS.spider_b2.SPAN } : null,
          traits: (typeof TRAITS !== 'undefined') ? TRAITS.length : null,
          traitIds: (typeof TRAITS !== 'undefined') ? TRAITS.map(function (t) { return t.id; }) : null,
          books: { official: ids.length, ids: ids },
          blurLeft: (function () { try { let n = 0; const all = document.querySelectorAll('style'); for (let i = 0; i < all.length; i++) { const tx = all[i].textContent || ''; if (/backdrop-filter\s*:\s*blur\(/.test(tx)) n++; } return n; } catch (e) { return -1; } })(),
          seaLore: (window.JIU3D_SEA_LORE && window.JIU3D_SEA_LORE.summary) ? window.JIU3D_SEA_LORE.summary(save) : null,
          josa: (typeof josa === 'function') ? ['모르가나', '카리나', '세아', '엘린'].map(function (w) { return w + josa(w, '이', '가') + '/' + w + josa(w, '을', '를'); }) : null,
          errors: (window.__errors || []).length
        };
      } catch (e) { return { error: String(e && e.message || e) }; }
    }
  };
  try { if (window.__JIU3D__) window.__JIU3D__.v5648 = window.__JIU_V5648__; } catch (e0) {}
  setTimeout(function () { try { if (window.__JIU3D__) window.__JIU3D__.v5648 = window.__JIU_V5648__; } catch (e1) {} }, 600);
  setTimeout(function () { try { if (window.__JIU3D__) window.__JIU3D__.v5648 = window.__JIU_V5648__; } catch (e2) {} }, 2200);
})();
"""
rep('module.v5648', "\n\nboot();\n})();\n</script>", MOD + "\nboot();\n})();\n</script>")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(HERE + '/patch_v5648_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + f'\nlen {len(s)}\n')
print('OK', len(LOG), 'edits · bytes', len(s), '· blur removed', n_blur)
for t in LOG:
    print('  -', t)
