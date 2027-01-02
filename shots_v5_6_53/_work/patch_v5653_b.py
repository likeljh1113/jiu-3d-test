#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.53 patch B — wheels (unify radius · potion no-ring · journey 10 slots) · minimap (tap=big map, no viewport rect, clean marker, green party dots)."""
import io
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
s = io.open(P, encoding='utf-8').read()
log = []
def rep(old, new, name=None):
    global s
    n = s.count(old)
    if n == 0:
        log.append('FAIL(0) ' + (name or old[:70])); return
    s = s.replace(old, new); log.append('OK(%d) %s' % (n, name or old[:70]))

# typo fix from patch A
rep('부활 후 2시간 장역 장판 휴식', '부활 후 2시간 성역 장판 휴식', name='typo 잔여')

# ---------- wheels: CSS ----------
old_ringwrap = "#rumorWheel .jw-ringwrap,#potionWheel .jw-ringwrap{position:absolute!important;left:50%!important;top:52%!important;transform:translate(-50%,-50%)!important;width:min(64vh,calc(100vw - (2 * var(--rw-cardw)) - 104px),468px)!important;height:min(64vh,calc(100vw - (2 * var(--rw-cardw)) - 104px),468px)!important;margin:0!important;z-index:3!important}"
new_ringwrap = "#rumorWheel .jw-ringwrap,#potionWheel .jw-ringwrap{position:absolute!important;left:50%!important;top:52%!important;transform:translate(-50%,-50%)!important;width:min(74vh,560px)!important;height:min(74vh,560px)!important;margin:0!important;z-index:3!important}   /* v5.6.53 #91774: 3대 휠 통일 — 장비 휠과 같은 링 박스(min(74vh,560px)) · 반지름 R=31.2% */"
rep(old_ringwrap, new_ringwrap, name='wheel ringwrap = gear box')

old_nodes = "#rumorWheel .jw-node,#potionWheel .jw-node{width:48px;height:48px;margin:-24px 0 0 -24px;border:none!important;background:transparent!important;box-shadow:none!important;border-radius:0;display:"
# find full line to preserve the rest after 'display:...'
i = s.find(old_nodes)
assert i >= 0, 'nodes css not found'
j = s.find('\n', i)
line_old = s[i:j]
line_new = line_old.replace("{width:48px;height:48px;margin:-24px 0 0 -24px;", "{width:64px;height:64px;margin:-32px 0 0 -32px;")
rep(line_old, line_new, name='wheel node 48→64')
rep("#rumorWheel .jw-node .jw-im{width:36px;height:36px;display:block;object-fit:contain;pointer-events:none;user-select:none;-webkit-user-drag:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.85))}",
    "#rumorWheel .jw-node .jw-im{width:48px;height:48px;display:block;object-fit:contain;pointer-events:none;user-select:none;-webkit-user-drag:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.85))}", name='journey icon 36→48')
rep("#rumorWheel .jw-node.top .jw-im{width:46px;height:46px}",
    "#rumorWheel .jw-node.top .jw-im{width:60px;height:60px}", name='journey top icon 46→60')
rep("#rumorWheel .jw-node.top,#potionWheel .jw-node.top{width:56px;height:56px;margin:-28px 0 0 -28px;filter:drop-shadow(0 0 9px var(--rg,rgba(255,255,255,.75))) drop-shadow(0 0 2px #000)}",
    "#rumorWheel .jw-node.top,#potionWheel .jw-node.top{width:80px;height:80px;margin:-40px 0 0 -40px;filter:drop-shadow(0 0 9px var(--rg,rgba(255,255,255,.75))) drop-shadow(0 0 2px #000)}", name='top node 56→80')
rep("#rumorWheel .jw-node.top svg{width:44px;height:44px}", "#rumorWheel .jw-node.top svg{width:60px;height:60px}", name='journey top svg 44→60')
rep("#rumorWheel .jw-node svg{width:40px;height:40px}", "#rumorWheel .jw-node svg{width:48px;height:48px}", name='journey svg 40→48')
rep("#rumorWheel .jw-node.top svg{width:50px;height:50px}", "#rumorWheel .jw-node.top svg{width:60px;height:60px}", name='journey top svg 50→60')
rep("#potionWheel .jw-node .lol-ic{width:40px;height:40px}", "#potionWheel .jw-node .lol-ic{width:64px;height:64px}", name='potion lol-ic 40→64')
rep("#potionWheel .jw-node.top .lol-ic{width:50px;height:50px}", "#potionWheel .jw-node.top .lol-ic{width:80px;height:80px}", name='potion top lol-ic 50→80')

# potion no ring: pw-on → tiny gold AUTO dot (no circular border/background around potion)
old_cnt_css = "#potionWheel .jw-potbig .cnt{font-size:10.5px}"
extra_css = old_cnt_css + """
/* ── v5.6.53 #91774: 물약 휠 — 포션 감싸는 둥근 원 테두리/배경 제거 (투명 누끼 병만 깔끔) · AUTO ON = 작은 금점 + 은은한 글로우 ── */
#potionWheel .jw-node{background:transparent!important;border:none!important;box-shadow:none!important}
#potionWheel .jw-node .pw-ic{background:transparent!important;border:none!important;border-radius:0!important}
#potionWheel .jw-node .pw-on{left:50%!important;top:-3px!important;right:auto!important;bottom:auto!important;transform:translateX(-50%)!important;width:8px!important;height:8px!important;border-radius:50%!important;border:1px solid rgba(255,222,140,.95)!important;background:#ffd25a!important;box-shadow:0 0 8px rgba(255,210,120,.95)!important;inset:none!important}
#potionWheel .jw-node .pw-ic img{filter:drop-shadow(0 0 5px rgba(255,214,140,.30))}
#potionWheel .jw-node.top .pw-ic img{filter:drop-shadow(0 0 9px rgba(255,230,160,.70)) drop-shadow(0 2px 3px rgba(0,0,0,.75))}
#potionWheel .jw-node .pw-x{background:rgba(6,9,12,.9)!important;border:1px solid rgba(200,155,60,.45)}
@media (max-width:900px) and (max-height:620px){#rumorWheel .jw-ringwrap,#potionWheel .jw-ringwrap{width:min(66vh,560px)!important;height:66vh!important} #rumorWheel .jw-node,#potionWheel .jw-node{width:54px;height:54px;margin:-27px 0 0 -27px} #rumorWheel .jw-node.top,#potionWheel .jw-node.top{width:66px;height:66px;margin:-33px 0 0 -33px}}"""
rep(old_cnt_css, extra_css, name='potion ring CSS 제거 + 반응형')

# ---------- wheels: JS ----------
rep("    const step = 360 / Math.max(1, n), R = v5641RumorR(n);\n    const wrap = document.getElementById('rwRingWrap'); if (wrap) { wrap.dataset.vr = R; wrap.dataset.step = step; }",
    "    const step = 360 / Math.max(1, n);\n    const wrap = document.getElementById('rwRingWrap');\n    const _wb = (wrap && wrap.clientWidth) ? wrap.clientWidth : 0;\n    const R = _wb ? Math.round(_wb * 0.312) : v5641RumorR(n);   /* v5.6.53 #91774: 장비 휠 R(31.2% of min(74vh,560px))와 통일 */\n    if (wrap) { wrap.dataset.vr = R; wrap.dataset.step = step; }", name='journey R = gear R')
rep("    const box = (wrap && wrap.clientWidth) ? wrap.clientWidth : 380;\n    const R = Math.max(88, Math.min(146, box * 0.30));\n    v5641PlaceRing(ring, PW.rot, R, 90);",
    "    const box = (wrap && wrap.clientWidth) ? wrap.clientWidth : 380;\n    const R = Math.round(box * 0.312);   /* v5.6.53 #91774: 장비 휠 R(31.2%)와 통일 */\n    if (wrap) { wrap.dataset.vr = R; }\n    v5641PlaceRing(ring, PW.rot, R, 90);", name='potion R = gear R')

# journey wheel 10 visible slots (keep Lv filter priority + fill nearest up to 10; showAll=all 15)
old_filter = """    if (RW.showAll) return all;
    let out = all.filter(function (x) { return x.lvMin <= myLv + 5 && x.lvMax >= myLv - 5; });
    if (!out.length) {
      const dist = function (x) { return x.lvMin > myLv + 5 ? (x.lvMin - (myLv + 5)) : ((myLv - 5) - x.lvMax); };
      out = all.slice().sort(function (a, b) { return dist(a) - dist(b); }).slice(0, 3).sort(function (a, b) { return a.i - b.i; });
    }
    return out;"""
new_filter = """    if (RW.showAll) return all;
    const dist = function (x) { return x.lvMin > myLv + 5 ? (x.lvMin - (myLv + 5)) : ((myLv - 5) - x.lvMax); };
    let out = all.filter(function (x) { return x.lvMin <= myLv + 5 && x.lvMax >= myLv - 5; });
    /* v5.6.53 #91774: 한 바퀴 4개 → 10개 슬롯 (내 레벨 ±5 우선 + 가까운 레벨 순으로 최대 10개 채움 · 전체 15 유지) */
    const WANT = 10;
    if (out.length < WANT && all.length > out.length) {
      const have = {}; out.forEach(function (x) { have[x.i] = 1; });
      const fill = all.filter(function (x) { return !have[x.i]; }).sort(function (a, b) { return dist(a) - dist(b) || a.i - b.i; });
      out = out.concat(fill.slice(0, WANT - out.length));
    }
    out.sort(function (a, b) { return a.i - b.i; });
    if (!out.length) out = all.slice().sort(function (a, b) { return dist(a) - dist(b); }).slice(0, 3).sort(function (a, b) { return a.i - b.i; });
    return out;"""
rep(old_filter, new_filter, name='journey wheel 10 slots filter')
rep("    const hint = d.querySelector('#rwHint');\n    if (hint) hint.textContent = RW.showAll ? ('전체 ' + RW.items.length + '개 여정 · 드래그/좌우로 밀어 회전') : ('한 바퀴 ' + n + '개 추천 여정 (Lv.' + RW.lastLv + ' 맞춤) · 드래그/좌우로 밀어 회전');",
    "    const hint = d.querySelector('#rwHint');\n    if (hint) hint.textContent = RW.showAll ? ('전체 ' + RW.items.length + '개 여정 · 드래그/좌우로 밀어 회전') : ('한 바퀴 ' + n + '개 추천 여정 (Lv.' + RW.lastLv + ' 맞춤) · 드래그/좌우로 밀어 회전');", name='hint unchanged')

# ---------- minimap: tap = open big map ----------
old_tap = """function minimapTapAt(clientX, clientY) {
  if (!state.playing || state.view !== 'battle' || !mmCanvas) return null;
  const r = mmCanvas.getBoundingClientRect();
  if (!r.width || !r.height) return null;
  const fx = clamp((clientX - r.left) / r.width, 0, 1);
  const fz = clamp((clientY - r.top) / r.height, 0, 1);
  const x = worldXFromBgU(fx);
  let z = zFromBgV(fz);
  if (z == null) z = WORLD_Z_MIN + fz * (WORLD_Z_MAX - WORLD_Z_MIN);
  const dest = setManualDest(x, z);
  toast('📍 미니맵 이동 지정 (x ' + dest.x.toFixed(1) + ' · z ' + dest.z.toFixed(1) + ')', 'teal');
  unlockAudio();
  return dest;
}"""
new_tap = """function minimapTapAt(clientX, clientY) {
  /* v5.6.53 #91921: 미니맵 클릭/탭 = 즉시 이동 폐지 → 큰 지도([지도] 모달) 열기 (기존 [지도] 버튼 오픈 함수 재사용) */
  if (!state.playing || state.view !== 'battle' || !mmCanvas) return null;
  try { if (typeof openWorldMap === 'function') openWorldMap(); } catch (eWm53) {}
  try { state.v5653MinimapTapOpen = { at: Date.now(), via: 'minimap' }; } catch (eU53) {}
  try { unlockAudio(); } catch (eA53) {}
  return { openedWorldMap: true };
}"""
rep(old_tap, new_tap, name='minimap tap → openWorldMap')
rep('<div class="mm" id="minimapWrap" role="button" tabindex="0" aria-label="태초의 섬 미니맵 (누르면 그 위치로 이동)" title="미니맵을 누르면 그 위치로 이동">',
    '<div class="mm" id="minimapWrap" role="button" tabindex="0" aria-label="태초의 섬 미니맵 (누르면 큰 지도 열기)" title="미니맵을 누르면 큰 지도를 엽니다">', name='minimap aria')
rep("if (minimapWrap) minimapWrap.setAttribute('aria-label', label + ' 미니맵 (누르면 그 위치로 이동)');",
    "if (minimapWrap) minimapWrap.setAttribute('aria-label', label + ' 미니맵 (누르면 큰 지도 열기)');", name='minimap aria dynamic')

# ---------- minimap: remove viewport rect, clean marker, green party dots ----------
old_rect = """  // 현재 카메라 시야 사각형
  const halfW = Math.tan(FOV * Math.PI / 360) * state.camDist * state.aspect;
  const halfH = Math.tan(FOV * Math.PI / 360) * state.camDist;
  const vx0 = clamp(mx(state.camX - halfW * 0.75), 0, W), vx1 = clamp(mx(state.camX + halfW * 0.75), 0, W);
  const vz0 = clamp(mz(state.camZ - halfH), 0, H), vz1 = clamp(mz(state.camZ + halfH), 0, H);
  ctx.strokeStyle = 'rgba(255,240,200,.55)'; ctx.lineWidth = 2.0;
  ctx.strokeRect(vx0 + 1.1, vz0 + 1.1, Math.max(3, vx1 - vx0 - 2.2), Math.max(3, vz1 - vz0 - 2.2));
"""
new_rect = """  /* v5.6.53 #91934: 긴 흰 뷰포트 사각형 폐지 → 리니지W식 작은 내 위치 마커(황금/화이트 점 + 방향 화살촉 + 미세 링) · 파티원 초록 점 */
"""
rep(old_rect, new_rect, name='remove minimap viewport rect')

old_party = """    ctx.save(); ctx.shadowColor = 'rgba(120,255,220,.8)'; ctx.shadowBlur = 3 * _rk;
    ctx.beginPath(); ctx.arc(mx(u.x), mz(u.z), 3.1 * _rk, 0, Math.PI * 2);
    ctx.fillStyle = '#7dffd8'; ctx.fill();
    ctx.shadowBlur = 0; ctx.lineWidth = 1.0 * _rk; ctx.strokeStyle = 'rgba(4,14,12,.92)'; ctx.stroke(); ctx.restore();"""
new_party = """    ctx.save(); ctx.shadowColor = 'rgba(120,255,150,.8)'; ctx.shadowBlur = 3 * _rk;
    ctx.beginPath(); ctx.arc(mx(u.x), mz(u.z), 2.7 * _rk, 0, Math.PI * 2);
    ctx.fillStyle = '#7dff8a'; ctx.fill();
    ctx.shadowBlur = 0; ctx.lineWidth = 1.0 * _rk; ctx.strokeStyle = 'rgba(4,16,8,.92)'; ctx.stroke(); ctx.restore();"""
rep(old_party, new_party, name='party dots green')

old_leader = """  // 플레이어(리더) — 선명한 시안 방향 화살표 (▲) + 옅은 시야 반경 테두리
  if (karinaUnit) {
    const px = mx(karinaUnit.x), py = mz(karinaUnit.z);
    const dx = Math.sin(karinaUnit.yaw), dz = Math.cos(karinaUnit.yaw);
    const nx = dz, nz = -dx;
    const ar = 9.4 * _rk, aw = 5.6 * _rk;
    ctx.save(); ctx.shadowColor = 'rgba(109,255,255,.8)'; ctx.shadowBlur = 6 * _rk;
    ctx.beginPath();
    ctx.moveTo(px + dx * ar, py + dz * ar);
    ctx.lineTo(px - dx * 5.4 * _rk + nx * aw, py - dz * 5.4 * _rk + nz * aw);
    ctx.lineTo(px - dx * 5.4 * _rk - nx * aw, py - dz * 5.4 * _rk - nz * aw);
    ctx.closePath();
    ctx.fillStyle = '#5ff0ff'; ctx.fill();
    ctx.shadowBlur = 0; ctx.lineWidth = 1.5 * _rk; ctx.strokeStyle = 'rgba(2,16,22,.95)'; ctx.stroke();
    ctx.restore();
  }"""
new_leader = """  // 플레이어(리더) — v5.6.53 #91934: 작은 황금/화이트 위치 점 + 방향 화살촉 + 미세 링 (리니지W식 깔끔 마커)
  if (karinaUnit) {
    const px = mx(karinaUnit.x), py = mz(karinaUnit.z);
    const dx = Math.sin(karinaUnit.yaw), dz = Math.cos(karinaUnit.yaw);
    const nx = dz, nz = -dx;
    const dr = 3.0 * _rk, ar = 8.6 * _rk, aw = 4.0 * _rk, b0 = dr + 1.4 * _rk;
    ctx.save();
    ctx.beginPath(); ctx.arc(px, py, dr + 3.0 * _rk, 0, Math.PI * 2); ctx.strokeStyle = 'rgba(255,242,205,.42)'; ctx.lineWidth = 1.0 * _rk; ctx.stroke();
    ctx.shadowColor = 'rgba(255,225,150,.9)'; ctx.shadowBlur = 5 * _rk;
    ctx.beginPath();
    ctx.moveTo(px + dx * ar, py + dz * ar);
    ctx.lineTo(px + dx * b0 + nx * aw, py + dz * b0 + nz * aw);
    ctx.lineTo(px + dx * b0 - nx * aw, py + dz * b0 - nz * aw);
    ctx.closePath(); ctx.fillStyle = '#ffe9a8'; ctx.fill();
    ctx.shadowBlur = 0; ctx.lineWidth = 1.0 * _rk; ctx.strokeStyle = 'rgba(30,18,4,.92)'; ctx.stroke();
    ctx.beginPath(); ctx.arc(px, py, dr, 0, Math.PI * 2); ctx.fillStyle = '#fff8e6'; ctx.fill();
    ctx.lineWidth = 1.1 * _rk; ctx.strokeStyle = 'rgba(70,38,8,.95)'; ctx.stroke();
    ctx.restore();
  }"""
rep(old_leader, new_leader, name='minimap leader marker gold dot+arrow')

io.open(P, 'w', encoding='utf-8').write(s)
print('\n'.join(log))
