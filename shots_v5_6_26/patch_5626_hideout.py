#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.26 — 아지트 무대 UI 수정 (#70097 · 2767 · #70107 · #70119)
  ① 누끼 ~0.72~0.78× 축소 · 실제 15평 바닥 4좌표 · 발 Y z-index · cm 비율 스케일 · 숨쉬기 CSS 키프레임
  ② 무대에는 «대기(휴식)» 동료 최대 4명만 (출격 파티·리더·원정 제외) · 하단 편성 바는 그대로 출격 표시 · 상단 배지 «대기 N · 출격 M»
  ③ 아지트 열림 중 상단 xrTravelHud 숨김
"""
import io

P = '/workspace/work/jiu-3d-test-ghpages/index.html'
H = '/workspace/work/jiu-3d-test-ghpages/assets/jiu3d_hideout_v5617.js'

s = io.open(P, encoding='utf-8').read()
orig = len(s)
log = []


def rep(old, new, n=1, label=''):
    global s
    c = s.count(old)
    assert c == n, f'[index:{label}] expected {n}, got {c} :: {old[:90]!r}'
    s = s.replace(old, new)
    log.append(('index:' + (label or old[:30]), n))


# ── ① hideout 스크립트 ?v=5626 ─────────────────────────────────────────
rep('<script src="assets/jiu3d_hideout_v5617.js?v=5625"></script>',
    '<script src="assets/jiu3d_hideout_v5617.js?v=5626"></script>', 1, 'hideout-script-ver')

# ── ② DOM 주석 갱신 ────────────────────────────────────────────────────
rep('    <!-- v5.6.25: 빈 15평 방 — 진짜 내 동료 2D 전신 누끼 6자리 동적 배치 (출격 2 + 대기 4) -->',
    '    <!-- v5.6.26: 빈 15평 방 — 아지트 «대기(휴식)» 동료 최대 4명 · 바닥 4좌표 · cm 비율 스케일 · 숨쉬기 모션 (출격 파티는 하단 편성 바) -->',
    1, 'actors-dom-comment')

# ── ③ v5626Css — 아지트 무대 v2 (스케일·좌표·z-index·호흡 모션·이동 HUD 숨김) ──
CSS = '''
<!-- v5.6.26: 아지트 무대 v2 (#70097 · 2767 · #70107 · #70119) — 대기 4명 바닥 좌표 · ~0.74× 누끼 · cm 비율 · 발Y z-index · 숨쉬기 모션 · 이동 HUD 숨김 -->
<style id="v5626Css">
/* ── 아지트 무대: 대기(휴식) 동료 최대 4명 · 바닥 좌표 · z-index(발Y) ── */
#agitStage .hr-actors{z-index:2}
#agitStage .hr-actor{width:11.6%;z-index:var(--az,1);will-change:transform}
#agitStage .hr-actor img{width:calc(100% * var(--cs,1));height:auto;transform-origin:50% 100%;
  animation:hrBreath var(--bd,3.8s) ease-in-out var(--ad,0s) infinite;filter:drop-shadow(0 6px 8px rgba(0,0,0,.74))}
#agitStage .hr-actor .hr-actor-tag{margin-top:-2px;padding:1px 7px 2px;position:relative;z-index:2;box-shadow:0 4px 10px rgba(0,0,0,.62);white-space:nowrap}
#agitStage .hr-actor .hr-actor-tag b{font-size:10px}
#agitStage .hr-actor .hr-actor-tag i{font-size:8px;color:#b7c6bd}
@keyframes hrBreath{
  0%,100%{transform:scaleY(1.000) scaleX(1.000) translateY(0) rotate(0deg)}
  35%{transform:scaleY(1.015) scaleX(0.996) translateY(-0.20%) rotate(var(--tilt,0.35deg))}
  70%{transform:scaleY(1.018) scaleX(0.995) translateY(-0.32%) rotate(calc(var(--tilt,0.35deg) * -0.6))}
}
@media (prefers-reduced-motion:reduce){#agitStage .hr-actor img{animation:none}}
/* ── 아지트 열림 중 상단 «잡으면서 가기» 이동 HUD 숨김 (#70097-3) ── */
body.agit-room-on #xrTravelHud{display:none !important}
/* ── 하단 편성 바 «출격 중» 표시 ── */
#agitPartyBar .hr-ps-slot .hr-ps-lead{color:#8ff5d6}
#agitRoomChips .hr-chip-sub{font-style:normal}
/* ── #70146-1: 토스트(#banner)를 하단 컨트롤 바 바로 위 중앙으로 이동 — 좌상단 미니 상태창·우측 미니맵 침범 0% ── */
body #banner{left:50%;top:auto;bottom:calc(env(safe-area-inset-bottom,0px) + 94px);transform:translate(-50%,12px);
  max-width:min(64vw,520px);width:max-content;white-space:normal;overflow:visible;text-overflow:clip;word-break:keep-all;overflow-wrap:anywhere;
  border-radius:14px;line-height:1.34;padding:7px 14px;box-shadow:0 8px 24px rgba(0,0,0,.6)}
body #banner.show{transform:translate(-50%,0)}
@media (max-width:699px){body #banner{left:50%;top:auto;bottom:calc(env(safe-area-inset-bottom,0px) + 92px);max-width:min(82vw,460px);font-size:11.5px;padding:6px 12px}}
@media (max-height:480px){body #banner{bottom:calc(env(safe-area-inset-bottom,0px) + 86px);max-width:min(64vw,500px);font-size:11px;padding:5px 12px}}
/* ── #70146-2: 좌상단 미니 상태창 z-index 보강 — 월드 이름표(#plates z5 · #tags z5 · #floaters z6)보다 확실히 위 ── */
body #miniStatus,body #miniStatusComp{z-index:24}
body #msTip{z-index:25}
</style>
'''

# v5625Css 블록의 닫힘 </style> 뒤에 삽입 — v5626Css 전용 앵커는 없다: </head> 앞에 넣는다.
rep('</head>\n<body>', CSS + '</head>\n<body>', 1, 'v5626Css-insert')

io.open(P, 'w', encoding='utf-8').write(s)
print('index.html', orig, '→', len(s), '| replacements', len(log))

# ══════════════════════════════════════════════════════════════════════
#  PART B — assets/jiu3d_hideout_v5617.js
# ══════════════════════════════════════════════════════════════════════
h = io.open(H, encoding='utf-8').read()
horig = len(h)
hlog = []


def hrep(old, new, n=1, label=''):
    global h
    c = h.count(old)
    assert c == n, f'[hideout:{label}] expected {n}, got {c} :: {old[:90]!r}'
    h = h.replace(old, new)
    hlog.append((label or old[:30], n))


# 1) ACTOR_SLOTS — 실제 15평 바닥 4좌표 (뒤 → 앞 z-index)
hrep('''  var ACTOR_SLOTS = [
    { x: 30.5, y: 59.0 },   /* ① 왼쪽 2층 침대 앞 */
    { x: 36.8, y: 68.2 },   /* ② 식탁 왼쪽 */
    { x: 51.5, y: 52.5 },   /* ③ 벽난로 곁 */
    { x: 60.2, y: 63.8 },   /* ④ 식탁 오른쪽 */
    { x: 64.8, y: 53.2 },   /* ⑤ 오른쪽 침대 앞 · 러그 */
    { x: 71.5, y: 72.5 }    /* ⑥ 아치문 앞 */
  ];
  var MAX_ROSTER = 6, MAX_STANDBY = 4;''',
'''  /* v5.6.26 (#70097 · #70107 · #70119): 실제 15평 바닥 4좌표 — 가구 위/공중 0 · 서로 넉넉한 간격(이름표 겹침 0)
     · z = 발 Y 순서(뒤→앞 · 앞 캐릭터가 위에 그려짐) · 아래 4곳은 대기(휴식) 동료 최대 4명만 세운다 */
  var ACTOR_SLOTS = [
    { x: 55.0, y: 55.6, z: 1 },   /* ① 벽난로 앞 빈 바닥 (뒤) */
    { x: 24.0, y: 66.0, z: 2 },   /* ② 왼쪽 침대 앞 바닥 */
    { x: 70.0, y: 74.0, z: 3 },   /* ③ 아치문 앞 바닥 */
    { x: 39.5, y: 80.5, z: 4 }    /* ④ 식탁 앞(아래) 바닥 (앞) */
  ];
  var MAX_ROSTER = 4, MAX_STANDBY = 4;''', 1, 'actor-slots')

# 2) rosterOf — 무대에는 대기(휴식) 동료만 (리더·출격·원정 제외) / rosterCounts — 배지 수치
hrep('''  function rosterOf(save) {
    var out = [], seen = {};
    if (!save || !Array.isArray(save.owned)) return out;
    var ldr = null;
    for (var i = 0; i < save.owned.length; i++) if (save.owned[i] && save.owned[i].id === 'karina') { ldr = save.owned[i]; break; }
    if (ldr) { out.push({ c: ldr, role: 'leader', tag: '리더' }); var lk = residentKeyOf(ldr); if (lk) seen[lk] = 1; }
    var party = save.party || [];
    for (var p = 0; p < party.length && out.length < 2; p++) {
      var pc = null; for (var q = 0; q < save.owned.length; q++) if (save.owned[q] && save.owned[q].id === party[p]) { pc = save.owned[q]; break; }
      if (!pc || pc.id === 'karina') continue;
      var pk = residentKeyOf(pc); if (pk && seen[pk]) continue; if (pk) seen[pk] = 1;
      out.push({ c: pc, role: 'party', tag: '출격' });
    }
    var res = residentsOf(save), added = 0;
    for (var j = 0; j < res.length && added < MAX_STANDBY && out.length < MAX_ROSTER; j++) {
      var rk = residentKeyOf(res[j]); if (rk && seen[rk]) continue; if (rk) seen[rk] = 1;
      out.push({ c: res[j], role: 'standby', tag: '대기' }); added++;
    }
    return out;
  }
  function rosterCounts(save) {
    var r = rosterOf(save), party = 0, standby = 0;
    for (var i = 0; i < r.length; i++) { if (r[i].role === 'standby') standby++; else party++; }
    var total = (save && Array.isArray(save.owned)) ? save.owned.length : 0;
    return { shown: r.length, party: party, standby: standby, empty: Math.max(0, MAX_ROSTER - r.length), totalOwned: total, restOwned: Math.max(0, total - r.length) };
  }''',
'''  /* v5.6.26 (#70119): 무대에는 «사냥/출격 중인 동료 제외 → 대기(휴식) 동료만» 최대 4명!
     residentsOf(save) 가 이미 리더·출격 파티·원정/부상/전몰/휴식(바쁜 동료)을 제외한다. */
  function rosterOf(save) {
    var out = [], seen = {};
    if (!save || !Array.isArray(save.owned)) return out;
    var res = residentsOf(save), added = 0;
    for (var j = 0; j < res.length && added < MAX_STANDBY && out.length < MAX_ROSTER; j++) {
      var rk = residentKeyOf(res[j]); if (rk && seen[rk]) continue; if (rk) seen[rk] = 1;
      out.push({ c: res[j], role: 'standby', tag: '대기' }); added++;
    }
    return out;
  }
  /* 출격 중인 필드 파티(리더 1 + 편성 동료) 수 — 하단 편성 바 · 상단 배지용 */
  function partyCountOf(save) {
    if (!save) return 0;
    var n = 0;
    var arr = save.owned || [];
    for (var i = 0; i < arr.length; i++) if (arr[i] && arr[i].id === 'karina') { n = 1; break; }
    var party = save.party || [];
    for (var p = 0; p < party.length; p++) {
      for (var q = 0; q < arr.length; q++) if (arr[q] && arr[q].id === party[p] && party[p] !== 'karina') { n++; break; }
    }
    return n;
  }
  function rosterCounts(save) {
    var r = rosterOf(save), standby = r.length;
    var party = partyCountOf(save);
    var total = (save && Array.isArray(save.owned)) ? save.owned.length : 0;
    return { shown: standby, party: party, standby: standby, empty: Math.max(0, MAX_ROSTER - standby), totalOwned: total, restOwned: Math.max(0, total - party - standby) };
  }''', 1, 'rosterOf-standby-only')

# 3) renderActors — cm 비율 스케일 · z-index · 숨쉬기 시차
hrep('''    var list = rosterOf(save), html = '';
    for (var i = 0; i < list.length && i < ACTOR_SLOTS.length; i++) {
      var e = list[i], c = e.c, sl = ACTOR_SLOTS[i];
      var G = (global.GRADES && global.GRADES[c.grade]) || null;
      var gc = (G && G.color) || (e.role === 'leader' ? '#ffd25a' : '#cfd6e2');
      var url = cutoutUrl(c.key);
      html += '<div class="hr-actor ' + e.role + '" data-slot="' + i + '" data-key="' + esc(c.key || '') + '" data-cid="' + esc(c.id || '') + '" data-role="' + e.role + '" style="left:' + sl.x + '%;top:' + sl.y + '%;--gc:' + gc + '">' +
        (url ? '<img src="' + url + '" alt="" draggable="false" loading="lazy" onerror="this.style.display=\\'none\\'">' : '<div class="hr-actor-fb">' + esc(String(c.name || '?').slice(0, 1)) + '</div>') +
        '<span class="hr-actor-tag"><b>' + esc(c.name) + '</b><i>Lv.' + (c.lv || 1) + ' · ' + e.tag + '</i></span></div>';
    }
    layer.innerHTML = html;
    layer.setAttribute('data-count', String(list.length));
    S.actorShown = list.map(function (x, ix) { return { id: x.c.id, key: x.c.key, name: x.c.name, lv: x.c.lv || 1, role: x.role, tag: x.tag, x: ACTOR_SLOTS[ix].x, y: ACTOR_SLOTS[ix].y }; });''',
'''    var list = rosterOf(save), html = '';
    for (var i = 0; i < list.length && i < ACTOR_SLOTS.length; i++) {
      var e = list[i], c = e.c, sl = ACTOR_SLOTS[i];
      var G = (global.GRADES && global.GRADES[c.grade]) || null;
      var gc = (G && G.color) || '#cfd6e2';
      var url = cutoutUrl(c.key);
      /* v5.6.26 (#70107): 방 가구 비율(cm) 기준 스케일 — 기준 170cm = 1.00 · 160~196cm → 0.94~1.15 */
      var cmN = Number(c.cm) || 170;
      var cs = Math.max(0.92, Math.min(1.16, +(cmN / 170).toFixed(3)));
      var bd = (3.4 + ((i * 37) % 11) * 0.09).toFixed(2) + 's';
      var ad = (-(0.2 + i * 0.73)).toFixed(2) + 's';
      var tilt = ((i % 2 ? -1 : 1) * (0.30 + ((i * 13) % 5) * 0.03)).toFixed(2) + 'deg';
      html += '<div class="hr-actor ' + e.role + '" data-slot="' + i + '" data-key="' + esc(c.key || '') + '" data-cid="' + esc(c.id || '') + '" data-role="' + e.role + '" data-cm="' + cmN + '"' +
        ' style="left:' + sl.x + '%;top:' + sl.y + '%;--gc:' + gc + ';--az:' + sl.z + ';--cs:' + cs + ';--bd:' + bd + ';--ad:' + ad + ';--tilt:' + tilt + ';z-index:' + sl.z + '">' +
        (url ? '<img src="' + url + '" alt="" draggable="false" loading="lazy" onerror="this.style.display=\\'none\\'">' : '<div class="hr-actor-fb">' + esc(String(c.name || '?').slice(0, 1)) + '</div>') +
        '<span class="hr-actor-tag"><b>' + esc(c.name) + '</b><i>Lv.' + (c.lv || 1) + ' · ' + e.tag + '</i></span></div>';
    }
    layer.innerHTML = html;
    layer.setAttribute('data-count', String(list.length));
    S.actorShown = list.map(function (x, ix) { return { id: x.c.id, key: x.c.key, name: x.c.name, lv: x.c.lv || 1, role: x.role, tag: x.tag, x: ACTOR_SLOTS[ix].x, y: ACTOR_SLOTS[ix].y, z: ACTOR_SLOTS[ix].z, cm: Number(x.c.cm) || 170 }; });''', 1, 'renderActors-scale-z')

# 4) 상단 배지 — «대기 N명 · 출격 M명» (실제 무대 인원 일치)
hrep("""      '<span class="hr-chip res" id="agitChipResident" title="출격 파티 최대 2명 + 아지트 대기 최대 4명 = 최대 6명 · 나머지는 [상세 목록]"><i>상주</i><b>' + snap.shownResidents + '명</b><em class="hr-chip-sub">출격 ' + snap.partyShown + ' · 대기 ' + snap.standbyShown + '</em></span>' +""",
"""      '<span class="hr-chip res" id="agitChipResident" title="무대에는 아지트 대기(휴식) 동료 최대 4명만 · 출격 파티는 하단 편성 바"><i>상주</i><b>' + snap.standbyShown + '명</b><em class="hr-chip-sub">대기 · 출격 ' + snap.partyShown + '명</em></span>' +""", 1, 'badge')

# 5) 하단 편성 바 — «출격 중» 표시
hrep("""'<div class=\"hr-ps-slot filled\" style=\"--gc:' + cc + '\" data-slot=\"1\"><span class=\"hr-ps-no\">1</span><div class=\"hr-ps-info\"><b>' + esc(C.name) + '</b><span>Lv.' + (C.lv || 1) + ' · ' + esc(C.gradeName || '') + ' · 전투력 ' + ((C.combatPower || 0).toLocaleString('en-US')) + '</span></div></div>'""",
"""'<div class=\"hr-ps-slot filled\" style=\"--gc:' + cc + '\" data-slot=\"1\"><span class=\"hr-ps-no\">1</span><div class=\"hr-ps-info\"><b>' + esc(C.name) + '</b><span><b class=\"hr-ps-lead\">출격 중</b> · Lv.' + (C.lv || 1) + ' · ' + esc(C.gradeName || '') + ' · 전투력 ' + ((C.combatPower || 0).toLocaleString('en-US')) + '</span></div></div>'""", 1, 'partybar-slot1')

hrep("""'<div class=\"hr-ps-slot leader\" style=\"--gc:' + lc + '\" data-slot=\"0\"><span class=\"hr-ps-no\">★</span><div class=\"hr-ps-info\"><b>' + esc(L.name) + '</b><span>리더 (고정) · Lv.' + (L.lv || 1) + ' · ' + esc(L.gradeName || '') + '</span></div></div>'""",
"""'<div class=\"hr-ps-slot leader\" style=\"--gc:' + lc + '\" data-slot=\"0\"><span class=\"hr-ps-no\">★</span><div class=\"hr-ps-info\"><b>' + esc(L.name) + '</b><span>리더 (고정) · <b class=\"hr-ps-lead\">출격 중</b> · Lv.' + (L.lv || 1) + ' · ' + esc(L.gradeName || '') + '</span></div></div>'""", 1, 'partybar-leader')

# 6) info() — actor 노드에 z/cs/애니메이션 기록 (검증용)
hrep("""nodes: Array.from(l.querySelectorAll('.hr-actor')).map(function (a) { return { cid: a.getAttribute('data-cid'), key: a.getAttribute('data-key'), role: a.getAttribute('data-role'), left: a.style.left, top: a.style.top, tag: (a.querySelector('.hr-actor-tag') || {}).innerText || '', img: (function () { var im = a.querySelector('img'); return im ? { src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, ok: im.complete && im.naturalWidth > 0 } : null; })() }; })""",
"""nodes: Array.from(l.querySelectorAll('.hr-actor')).map(function (a) { var im = a.querySelector('img'); var r = a.getBoundingClientRect(); var ir = im ? im.getBoundingClientRect() : null; var cs = im ? global.getComputedStyle(im) : null; return { cid: a.getAttribute('data-cid'), key: a.getAttribute('data-key'), role: a.getAttribute('data-role'), left: a.style.left, top: a.style.top, z: a.style.zIndex, cm: a.getAttribute('data-cm'), cs: a.style.getPropertyValue('--cs'), tag: (a.querySelector('.hr-actor-tag') || {}).innerText || '', rect: { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), bottom: Math.round(r.bottom) }, tagRect: (function () { var t = a.querySelector('.hr-actor-tag'); if (!t) return null; var q = t.getBoundingClientRect(); return { x: Math.round(q.left), y: Math.round(q.top), w: Math.round(q.width), h: Math.round(q.height), right: Math.round(q.right), bottom: Math.round(q.bottom) }; })(), anim: cs ? { name: cs.animationName, dur: cs.animationDuration, delay: cs.animationDelay, origin: cs.transformOrigin } : null, img: im ? { src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, ok: im.complete && im.naturalWidth > 0, rect: ir ? { x: Math.round(ir.left), y: Math.round(ir.top), w: Math.round(ir.width), h: Math.round(ir.height), bottom: Math.round(ir.bottom) } : null } : null }; })""", 1, 'info-actors')

# 7) exports: partyCountOf 추가
hrep("    rosterOf: rosterOf, rosterCounts: rosterCounts, renderActors: renderActors, layoutActorLayer: layoutActorLayer, ACTOR_SLOTS: ACTOR_SLOTS,",
     "    rosterOf: rosterOf, rosterCounts: rosterCounts, partyCountOf: partyCountOf, renderActors: renderActors, layoutActorLayer: layoutActorLayer, ACTOR_SLOTS: ACTOR_SLOTS,", 1, 'exports')

io.open(H, 'w', encoding='utf-8').write(h)
print('hideout.js', horig, '→', len(h), '| replacements', len(hlog))
for x in hlog: print('  ', x)
