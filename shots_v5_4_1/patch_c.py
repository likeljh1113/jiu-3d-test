#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 패치 C — 실기기 UI 마감(미니 상태창 1줄·접힘 폭·원정/스토리 SVG 아이콘) + 카르툰 투구/견갑 밀착 + 버전 v5.4.1."""
import io

IDX = '/workspace/work/jiu-3d-test-ghpages/index.html'
KB = '/workspace/work/jiu-3d-test-ghpages/assets/island_kitbash_parts.js'
s = io.open(IDX, encoding='utf-8').read()
k = io.open(KB, encoding='utf-8').read()


def rep(old, new, tag=''):
    global s
    n = s.count(old)
    assert n == 1, 'COUNT %d: %s' % (n, tag or old[:70])
    s = s.replace(old, new)
    print('ok', tag or old[:50])


def repk(old, new, tag=''):
    global k
    n = k.count(old)
    assert n == 1, 'KB COUNT %d: %s' % (n, tag or old[:70])
    k = k.replace(old, new)
    print('ok', tag or old[:50])


# ── C1. 미니 상태창: 헤더 1줄 + 접힘 폭 확장 ────────────────────
rep("""#miniStatus .ms-lv{font-size:10px;color:#cbbf9f;font-weight:700;font-family:"JetBrains Mono",ui-monospace,monospace}""",
    """#miniStatus .ms-lv{font-size:10px;color:#cbbf9f;font-weight:700;font-family:"JetBrains Mono",ui-monospace,monospace;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:-.02em}""",
    tag='ms-lv nowrap')

rep("""#miniStatus.folded{width:114px}
#miniStatus.folded .ms-bar,#miniStatus.folded .ms-buffs{display:none}""",
    """#miniStatus.folded{width:182px}
#miniStatus.folded .ms-portrait,#miniStatus.folded .ms-bar,#miniStatus.folded .ms-buffs{display:none}
#miniStatus.folded .ms-por{width:26px;height:26px;font-size:14px;border-radius:8px}
#miniStatus.folded .ms-name{font-size:11.5px;overflow:visible;text-overflow:clip}
#miniStatus.folded .ms-name i{display:none}
#miniStatus.folded .ms-bar,#miniStatus.folded .ms-buffs{display:none}""", tag='folded width')

rep("""@media (max-width:520px){#miniStatus{width:172px;left:7px;top:104px;padding:6px 7px 7px}#miniStatus.folded{width:104px}}""",
    """@media (max-width:520px){#miniStatus{width:172px;left:7px;top:104px;padding:6px 7px 7px}#miniStatus.folded{width:166px;padding:5px 7px 6px}#miniStatus.folded .ms-name{font-size:11px}}""",
    tag='folded width media')

# ── C2. 미니 상태창 헤더 텍스트 1줄 정리 ────────────────────────
rep("""  const lvT = 'Lv.' + c.lv + ' · ' + (MODELS[c.key] ? MODELS[c.key].short : '') + ' · 이속 ' + Math.round((c.moveSpdMul || 1) * greenMul() * 100) + '%';""",
    """  const lvT = 'Lv.' + c.lv + ' · 이속 ' + Math.round((c.moveSpdMul || 1) * greenMul() * 100) + '%';   // v5.4.1: 헤더 1줄 정리 (이름 줄과 중복이던 모델명 제거)""",
    tag='ms-lv text')

# ── C3. 우상단 «원정» · «스토리» 단색 골드 선형 SVG 아이콘 ───────
rep("""    <button class="icbtn txtbtn" id="btnExped" type="button" aria-label="원정" title="원정 — 원정 전용 채널 (메인 필드·조우 제외)">
      <span class="iclab" aria-hidden="true">원정</span>
      <span class="icbadge" id="dockExped" style="display:none">0</span>
    </button>
    <button class="icbtn txtbtn" id="btnStory" type="button" aria-label="스토리" title="스토리 타임라인 · 관계망 16종">
      <span class="iclab long" aria-hidden="true">스토리</span>
      <span class="icbadge" id="dockStory" style="display:none"></span>
    </button>""",
    """    <button class="icbtn txtbtn" id="btnExped" type="button" aria-label="원정" title="원정 — 원정 전용 채널 (메인 필드·조우 제외)">
      <svg class="txtic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="8.4"/>
        <path d="M15.7 8.3l-2.2 5.2-5.2 2.2 2.2-5.2 5.2-2.2z"/>
        <circle cx="12" cy="12" r="0.9" fill="currentColor" stroke="none"/>
      </svg>
      <span class="iclab" aria-hidden="true">원정</span>
      <span class="icbadge" id="dockExped" style="display:none">0</span>
    </button>
    <button class="icbtn txtbtn" id="btnStory" type="button" aria-label="스토리" title="스토리 타임라인 · 관계망 16종">
      <svg class="txtic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
        <path d="M12 6.6C10.3 5.2 7.7 4.6 4.6 4.8v13.1c3.1-.2 5.7.4 7.4 1.8 1.7-1.4 4.3-2 7.4-1.8V4.8c-3.1-.2-5.7.4-7.4 1.8z"/>
        <path d="M12 6.6v13.1"/>
        <path d="M7.4 9.5c1.2-.05 2.3.15 3.2.6M7.4 12.5c1.2-.05 2.3.15 3.2.6M13.4 10.1c.9-.45 2-.65 3.2-.6M13.4 13.1c.9-.45 2-.65 3.2-.6"/>
      </svg>
      <span class="iclab long" aria-hidden="true">스토리</span>
      <span class="icbadge" id="dockStory" style="display:none"></span>
    </button>""", tag='exped/story svg icons')

rep(""".icbtn.txtbtn{padding:0 2px}
.icbtn.txtbtn .iclab{height:auto;line-height:1;margin:0;font-size:12px;font-weight:900;letter-spacing:-.06em}
.icbtn.txtbtn .iclab.long{font-size:10.5px;letter-spacing:-.1em}
@media (max-width:500px){ .icbtn.txtbtn .iclab{font-size:10px} .icbtn.txtbtn .iclab.long{font-size:8.5px;letter-spacing:-.12em} }""",
    """.icbtn.txtbtn{padding:2px 2px 1px;gap:1px;color:#f2ce6e}
.icbtn.txtbtn svg.txtic{width:auto;height:calc(100% - 13px);max-width:74%;aspect-ratio:1/1;flex:0 0 auto;display:block;pointer-events:none;color:#f2ce6e;filter:drop-shadow(0 1px 2px rgba(0,0,0,.72))}
.icbtn.txtbtn .iclab{height:auto;line-height:1;margin:0;font-size:11px;font-weight:900;letter-spacing:-.04em}
.icbtn.txtbtn .iclab.long{font-size:9.5px;letter-spacing:-.08em}
@media (max-width:500px){ .icbtn.txtbtn svg.txtic{height:calc(100% - 11px)} .icbtn.txtbtn .iclab{font-size:10px} .icbtn.txtbtn .iclab.long{font-size:8.5px;letter-spacing:-.1em} }""",
    tag='txtbtn svg css')

# ── C4. 버전 v5.4.1 ─────────────────────────────────────────────
rep("""<title>《JIU ONLINE》 3D · v5.4 · 태초의 섬</title>""", """<title>《JIU ONLINE》 3D · v5.4.1 · 태초의 섬</title>""", tag='title')
rep("""    <div class="hud-title">《JIU ONLINE》<span>3D · v5.4</span></div>""", """    <div class="hud-title">《JIU ONLINE》<span>3D · v5.4.1</span></div>""", tag='hud badge')
rep("""    <div class="sheet-kicker">《JIU ONLINE》 3D · v5.4</div>""", """    <div class="sheet-kicker">《JIU ONLINE》 3D · v5.4.1</div>""", tag='sheet kicker')
rep("""  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.4 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.4 · ' + label);""",
    """  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.4.1 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.4.1 · ' + label);""", tag='doc title')

# ── C5. 카르툰 투구·견갑·눈 밀착 (assets/island_kitbash_parts.js) ──
repk("""    /* ② 투구 — 머리 위 가시 철모 */
    var helm = new THREE.Group(); helm.name = 'part_orc_helm';
    var hr = H * 0.085;
    helm.add(mesh(new THREE.CylinderGeometry(hr * 0.94, hr, H * 0.060, 16, 1, true), L.iron, 0, 0, 0));
    for (var i = 0; i < 6; i++) {
      var a = i / 6 * Math.PI * 2;
      var spike = mesh(new THREE.ConeGeometry(hr * 0.24, H * 0.050, 6), L.iron, Math.cos(a) * hr * 0.86, H * 0.060, Math.sin(a) * hr * 0.86);
      spike.rotation.set(Math.sin(a) * 0.30, 0, -Math.cos(a) * 0.30);
      helm.add(spike);
    }
    helm.add(mesh(new THREE.TorusGeometry(hr * 0.92, hr * 0.10, 6, 20), L.gold, 0, -H * 0.012, 0, Math.PI / 2, 0, 0));
    helm.position.set(0, footY + H * 0.815, H * 0.02);
    inner.add(helm); sockets.push({ name: 'helm', obj: helm });""",
    """    /* ② 투구 — 두개골(0.86H~1.00H · 반폭 0.065H · 얼굴 앞 z 0.10H)에 밀착되는 가시 철모 (v5.4.1 Box3 실측 보정) */
    var helm = new THREE.Group(); helm.name = 'part_orc_helm';
    var hr = H * 0.078;
    helm.add(mesh(new THREE.CylinderGeometry(hr * 0.90, hr, H * 0.070, 16, 1, true), L.iron, 0, 0, 0));
    for (var i = 0; i < 6; i++) {
      var a = i / 6 * Math.PI * 2;
      var spike = mesh(new THREE.ConeGeometry(hr * 0.24, H * 0.050, 6), L.iron, Math.cos(a) * hr * 0.80, H * 0.062, Math.sin(a) * hr * 0.80);
      spike.rotation.set(Math.sin(a) * 0.30, 0, -Math.cos(a) * 0.30);
      helm.add(spike);
    }
    helm.add(mesh(new THREE.TorusGeometry(hr * 0.88, hr * 0.095, 6, 20), L.gold, 0, -H * 0.034, 0, Math.PI / 2, 0, 0));
    helm.position.set(0, footY + H * 0.962, H * 0.032);
    inner.add(helm); sockets.push({ name: 'helm', obj: helm });
    try { global.__ORC_FIT = { helmY: helm.position.y, helmZ: helm.position.z, hr: hr, H: H }; } catch (e) {}""",
    tag='kartoon helm fit')

repk("""    /* ④ 어깨 금장 견갑 한 쌍 */
    var pL = buildPauldron(+1, { scale: H * 0.55, gold: true });
    pL.position.set(H * 0.20, footY + H * 0.70, 0.0);
    inner.add(pL); sockets.push({ name: 'pauldron_L', obj: pL });
    var pR = buildPauldron(-1, { scale: H * 0.55, gold: true });
    pR.position.set(-H * 0.20, footY + H * 0.70, 0.0);
    inner.add(pR); sockets.push({ name: 'pauldron_R', obj: pR });

    /* ⑤ 붉은 눈 발광 — 얼굴 앞 양 눈 */
    addGlowSprite(inner, 0xff3b2a, 0.9, H * 0.035, footY + H * 0.78, H * 0.19, H * 0.045);
    addGlowSprite(inner, 0xff3b2a, 0.9, -H * 0.035, footY + H * 0.78, H * 0.19, H * 0.045);""",
    """    /* ④ 어깨 금장 견갑 한 쌍 — 삼각근 윗면(±0.150H · 0.785H)에 얹혀 밀착 (v5.4.1 Box3 실측 보정) */
    var pL = buildPauldron(+1, { scale: H * 0.50, gold: true });
    pL.position.set(H * 0.150, footY + H * 0.785, H * 0.004);
    pL.rotation.set(0.20, 0, -0.50);
    inner.add(pL); sockets.push({ name: 'pauldron_L', obj: pL });
    var pR = buildPauldron(-1, { scale: H * 0.50, gold: true });
    pR.position.set(-H * 0.150, footY + H * 0.785, H * 0.004);
    pR.rotation.set(0.20, 0, 0.50);
    inner.add(pR); sockets.push({ name: 'pauldron_R', obj: pR });

    /* ⑤ 붉은 눈 발광 — 얼굴 앞 양 눈 (v5.4.1 얼굴 표면 z 0.10H 밀착) */
    addGlowSprite(inner, 0xff3b2a, 0.9, H * 0.028, footY + H * 0.912, H * 0.101, H * 0.038);
    addGlowSprite(inner, 0xff3b2a, 0.9, -H * 0.028, footY + H * 0.912, H * 0.101, H * 0.038);""",
    tag='kartoon pauldron + eyes fit')

io.open(IDX, 'w', encoding='utf-8').write(s)
io.open(KB, 'w', encoding='utf-8').write(k)
print('WROTE patch_c')
