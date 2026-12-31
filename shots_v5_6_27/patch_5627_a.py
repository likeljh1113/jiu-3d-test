#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JIU ONLINE 3D v5.6.27 패치 A — 버전·도크 5종 엠블럼·AUTO 1.3×·0.8초 토스트·HUD 6px 여백·환경 생동감·스킬 아이콘 17종·xrBanner 컴팩트 카드."""
from pathlib import Path
import sys

P = Path('/workspace/work/jiu-3d-test-ghpages/index.html')
s = P.read_text(encoding='utf-8')
orig_len = len(s)
E = []


def rep(old, new, tag, count=1):
    global s
    c = s.count(old)
    if c != count:
        print(f'FAIL [{tag}] expected {count} got {c}: {old[:90]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    E.append(tag)
    print('ok', tag)


def ins_after(anchor, add, tag, count=1):
    global s
    c = s.count(anchor)
    if c != count:
        print(f'FAIL [{tag}] anchor count {c}: {anchor[:90]!r}')
        sys.exit(1)
    s = s.replace(anchor, anchor + add)
    E.append(tag)
    print('ok', tag)


# ────────────────────────────────────────────────────────────
# 1. 버전 문자열 4곳
# ────────────────────────────────────────────────────────────
rep('<title>《JIU ONLINE》 3D · v5.6.26 · 태초의 섬</title>',
    '<title>《JIU ONLINE》 3D · v5.6.27 · 태초의 섬</title>', 'title')
rep('<span class="hud-badge">3D · v5.6.26</span>',
    '<span class="hud-badge">3D · v5.6.27</span>', 'hud-badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.26</div>',
    '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.27</div>', 'sheet-kicker')

# ────────────────────────────────────────────────────────────
# 2. v5.6.27 CSS (head 끝) — 도크 5종 엠블럼 · AUTO 1.3× · autoToast · HUD 6px · xrBanner
# ────────────────────────────────────────────────────────────
V5627_CSS = r'''
<style id="v5627Css">
/* ═════════════ v5.6.27 — 도크 5종 풀컬러 엠블럼 (#71104·#71261·#71283) · AUTO 1.3× · 상단 0.8초 토스트 · HUD 6px 여백 · 갈림길 컴팩트 카드 (#71486·#71504) ═════════════ */
/* ① 도크 — 물약 · 아지트 = 54px 풀컬러 엠블럼 원형 버튼 (테두리·배경 제거, 엠블럼 금동 림이 곧 테두리) */
#dock .dock-inner.dock3{gap:16px;padding:6px 14px;background:rgba(8,11,13,.58);border-color:rgba(200,155,60,.26)}
#dock .dock-inner.dock3 .dk3{width:54px;height:54px;min-width:54px;min-height:54px;border-radius:50%;padding:0;border:0;background:transparent;box-shadow:none;overflow:visible}
#dock .dock-inner.dock3 #btnPot.medal-orb,#dock .dock-inner.dock3 #btnAgit.agit-orb{min-height:54px;background:transparent;border:0;padding:0;box-shadow:none}
#dock .dock-inner.dock3 .medal-orb .mo-ic,#dock .dock-inner.dock3 .agit-orb .agit-orb-ic{width:54px;height:54px;border:0;border-radius:50%;background:none;box-shadow:none;overflow:visible;padding:0}
#dock .dock-inner.dock3 .medal-orb .mo-ic img.dock-ic,#dock .dock-inner.dock3 .agit-orb .agit-orb-ic img.dock-ic{width:54px;height:54px;display:block;border-radius:50%;object-fit:cover;filter:drop-shadow(0 2px 4px rgba(0,0,0,.6));transition:transform .12s ease,filter .12s ease}
#dock .dock-inner.dock3 #btnPot:active .mo-ic img.dock-ic,#dock .dock-inner.dock3 #btnAgit:active .agit-orb-ic img.dock-ic{transform:scale(.94)}
#dock .dock-inner.dock3 #btnPot.on .mo-ic img.dock-ic{filter:drop-shadow(0 0 7px rgba(255,205,95,.95)) drop-shadow(0 2px 4px rgba(0,0,0,.6))}
#dock .dock-inner.dock3 #btnPot::after{right:-4px;bottom:-4px;z-index:2}
/* ② AUTO 3단 슬라이드 — 풀컬러 엠블럼 3종 (한글 라벨 0%) · 지름 70px = 물약·아지트 54px × 1.30 */
#dock .dock-inner.dock3 #btnAuto.dk3{width:214px;height:74px;min-height:74px;border-radius:40px}
#dock .dock-inner.dock3 #btnAuto.auto-sw{width:214px;height:74px;min-height:74px;padding:2px;border-radius:40px;gap:0;
  border:1px solid rgba(200,155,60,.40);background:rgba(10,14,17,.82);box-shadow:inset 0 2px 8px rgba(0,0,0,.5)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-knob{top:2px;left:2px;width:70px;height:70px;border-radius:50%;background:transparent;box-shadow:none;transform:translateX(0);transition:transform .2s cubic-bezier(.3,1.4,.5,1),box-shadow .18s}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="leader"] .as-knob{transform:translateX(0);background:radial-gradient(circle,rgba(255,224,130,.34) 0%,rgba(255,224,130,.10) 58%,rgba(255,224,130,0) 72%);box-shadow:0 0 18px -2px rgba(255,210,90,.85),inset 0 0 0 2px rgba(255,224,130,.9)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-knob{transform:translateX(70px);background:radial-gradient(circle,rgba(170,185,200,.28) 0%,rgba(170,185,200,.08) 58%,rgba(170,185,200,0) 72%);box-shadow:0 0 14px -3px rgba(150,170,190,.7),inset 0 0 0 2px rgba(190,205,220,.75)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-knob{transform:translateX(140px);background:radial-gradient(circle,rgba(130,246,220,.30) 0%,rgba(130,246,220,.08) 58%,rgba(130,246,220,0) 72%);box-shadow:0 0 18px -2px rgba(110,235,215,.85),inset 0 0 0 2px rgba(160,250,230,.9)}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg{width:70px;height:70px;flex:0 0 70px;display:flex;align-items:center;justify-content:center;padding:0;border:0;background:transparent;pointer-events:none}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-emblem{width:66px;height:66px;display:block;border-radius:50%;object-fit:cover;
  opacity:.42;filter:saturate(.35) brightness(.72);transition:opacity .16s ease,filter .16s ease,transform .16s ease}
#dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg.on .as-emblem{opacity:1;filter:drop-shadow(0 0 7px rgba(255,210,90,.5)) drop-shadow(0 1px 2px rgba(0,0,0,.7));transform:scale(1.06)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-seg[data-auto="off"].on .as-emblem{filter:drop-shadow(0 0 6px rgba(170,190,210,.55)) saturate(.85) brightness(1.02)}
#dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-seg[data-auto="free"].on .as-emblem{filter:drop-shadow(0 0 7px rgba(110,235,215,.6))}
#dock .dock-inner.dock3 #btnAuto.auto-sw.dragging .as-knob{transition:none;opacity:.92}
@media (max-height:480px){
  #dock .dock-inner.dock3{padding:4px 10px;gap:12px}
  #dock .dock-inner.dock3 .dk3{width:44px;height:44px;min-width:44px;min-height:44px}
  #dock .dock-inner.dock3 #btnPot.medal-orb,#dock .dock-inner.dock3 #btnAgit.agit-orb{min-height:44px}
  #dock .dock-inner.dock3 .medal-orb .mo-ic,#dock .dock-inner.dock3 .agit-orb .agit-orb-ic{width:44px;height:44px}
  #dock .dock-inner.dock3 .medal-orb .mo-ic img.dock-ic,#dock .dock-inner.dock3 .agit-orb .agit-orb-ic img.dock-ic{width:44px;height:44px}
  #dock .dock-inner.dock3 #btnAuto.dk3,#dock .dock-inner.dock3 #btnAuto.auto-sw{width:176px;height:60px;min-height:60px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-knob{width:56px;height:56px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg{width:56px;height:56px;flex:0 0 56px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw .as-seg .as-emblem{width:53px;height:53px}
  #dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="off"] .as-knob{transform:translateX(56px)}
  #dock .dock-inner.dock3 #btnAuto.auto-sw[data-mode="free"] .as-knob{transform:translateX(112px)}
}
/* ③ AUTO 모드 전환 전용 — 위쪽 0.8초 토스트 */
#autoToast{position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 12px);transform:translate(-50%,-8px);z-index:70;pointer-events:none;
  padding:5px 16px;border-radius:999px;border:1px solid rgba(242,206,110,.72);background:rgba(8,11,14,.9);color:#ffe9a8;
  font-size:13px;font-weight:900;letter-spacing:.05em;opacity:0;transition:opacity .12s ease,transform .12s ease;white-space:nowrap;box-shadow:0 6px 20px rgba(0,0,0,.55)}
#autoToast.show{opacity:1;transform:translate(-50%,0)}
#autoToast.teal{border-color:rgba(110,235,215,.8);color:#c9fff4}
#autoToast.mute{border-color:rgba(150,165,175,.7);color:#dbe5ea}
/* ④ 좌상단 「3D · v5.6.27」 바 ↔ 수호자 카드 머리 6px 여백 — 상단 quick 버튼(btnBgm 포함) 22px 통일로 바를 슬림화 */
#hudQuick #btnBgm{width:22px;height:22px;min-width:22px;min-height:22px;border-radius:6px;font-size:11px}
@media (max-height:480px){#hudQuick #btnBgm{width:19px;height:19px;min-width:19px;min-height:19px;font-size:10px}}
/* ⑤ 갈림길 배너 #71486 · #71504 — 3요소 컴팩트 미니 카드 460px · [자세히] · 25초 */
#xrBanner{top:calc(env(safe-area-inset-top,0px) + 46px);width:min(460px,calc(100vw - 24px));padding:7px 11px 8px;border-radius:13px;
  border:1px solid rgba(255,214,120,.42);background:linear-gradient(180deg,rgba(10,13,17,.88),rgba(6,8,11,.92));
  box-shadow:0 10px 24px rgba(0,0,0,.55),0 0 16px -12px rgba(255,206,110,.55);max-height:calc(100vh - 140px)}
#xrBanner .xr-head{gap:6px}
#xrBanner .xr-leader{font-size:11px;font-weight:900;color:#ffd98a;white-space:nowrap;flex:0 0 auto}
#xrBanner .xr-leader::after{content:"\00b7";margin-left:6px;color:#8d7a4a}
#xrBanner .xr-title{margin:0;min-width:0;flex:0 1 auto;font-family:Hahmlet,Pretendard,serif;font-size:15px;font-weight:800;color:#fff6dc;text-shadow:0 1px 4px #000;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#xrBanner .xr-timer{margin-left:auto;flex:0 0 auto;font-size:11px;font-weight:900;color:#9fe6c4;border:1px solid rgba(120,220,180,.45);border-radius:8px;padding:1px 7px;background:rgba(8,22,18,.7);white-space:nowrap}
#xrBanner .xr-more{flex:0 0 auto;min-height:22px;padding:0 8px;border-radius:7px;border:1px solid rgba(200,170,90,.45);background:rgba(20,24,26,.85);color:#d9cfae;font:inherit;font-size:10px;font-weight:900;cursor:pointer;white-space:nowrap}
#xrBanner .xr-more[aria-expanded="true"]{border-color:#ffd98a;color:#ffe9a8}
#xrBanner .xr-q{margin:5px 0 0;font-size:11.5px;font-weight:800;color:#f7efd8;line-height:1.36}
#xrBanner .xr-opts{display:flex;flex-wrap:nowrap;gap:6px;margin-top:7px}
#xrBanner .xr-opt{flex:1 1 0;min-width:0;padding:6px 9px;border-radius:10px}
#xrBanner .xr-opt b{font-size:12.5px;font-weight:900;color:#fff3cf;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#xrBanner .xr-opt span{font-size:9px;font-weight:700;color:#a9b6aa;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#xrBanner .xr-opt.boss em{font-style:normal;font-size:8px;font-weight:900;color:#ffb9a8;letter-spacing:.04em}
#xrBanner .xr-modes{display:flex;gap:6px;margin-top:7px}
#xrBanner .xr-mode{padding:6px 8px;border-radius:10px;gap:6px}
#xrBanner .xr-mode svg{width:18px;height:18px}
#xrBanner .xr-mode b{font-size:11.5px}
#xrBanner .xr-mode span{font-size:8.5px}
#xrBanner .xr-detail{margin-top:7px;padding-top:6px;border-top:1px dashed rgba(200,170,90,.32)}
#xrBanner .xr-detail[hidden]{display:none}
#xrBanner .xr-detail .xr-kick{font-size:9px;letter-spacing:.08em}
#xrBanner .xr-detail .xr-open{font-size:11px;margin-top:2px}
#xrBanner .xr-detail .xr-cues{margin:6px 0 0;gap:4px}
#xrBanner .xr-detail .xr-cue span{font-size:9.5px}
#xrBanner .xr-detail .xr-rumor{font-size:10.5px;margin:6px 0 0;padding:5px 7px}
#xrBanner .xr-detail .xr-note{margin-top:5px;font-size:9px}
</style>
</head>'''
rep('</head>', V5627_CSS, 'css-head')

# ────────────────────────────────────────────────────────────
# 3. autoToast DOM (도크 바로 아래)
# ────────────────────────────────────────────────────────────
rep('<!-- v5.6: 오토 물약 팝업 (빨/주/맑/초록 · AUTO ON/OFF · 지휘 % 기준 연동) -->',
    '<!-- v5.6.27 (#71283): AUTO 슬라이드 모드 전환 전용 — 위쪽 0.8초 토스트 -->\n<div id="autoToast" role="status" aria-live="polite"></div>\n\n<!-- v5.6: 오토 물약 팝업 (빨/주/맑/초록 · AUTO ON/OFF · 지휘 % 기준 연동) -->', 'autoToast-dom')

# ────────────────────────────────────────────────────────────
# 4. 스크립트 — env_alive_module 추가
# ────────────────────────────────────────────────────────────
ins_after('<script src="assets/jiu3d_continent_crossroads_v1.js?v=5625"></script>',
          '\n<!-- v5.6.27 — 전 6맵 실시간 환경 생동감 (파도·폭포·빛먼지·불씨·벚꽃잎·반딧불이 · 가산광 전용) -->\n<script src="assets/env_alive_module_v1.js?v=5627"></script>',
          'script-envalive')

# ────────────────────────────────────────────────────────────
# 5. 섬 마스크 vers (폭포 여울 교정본 캐시 버스팅)
# ────────────────────────────────────────────────────────────
rep("  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5623', w: 4224, h: 2376 },",
    "  island:     { dir: 'assets/maps/island_v2/', meta: 'mask_meta.json', ver: '5627', w: 4224, h: 2376 },   // v5.6.27: 폭포 여울 walk=0 교정본 반영",
    'mask-ver-island')

# ────────────────────────────────────────────────────────────
# 6. 스킬 아이콘 — HERO_ICON_VER / HERO_ICONS + DOCK_ICONS + 매핑
# ────────────────────────────────────────────────────────────
rep("const HERO_ICON_VER = '5621';   // v5.6.21: ?v=5621 캐시 버스팅 — 카리나·검성·화살통·패시브 정식 아이콘 8종",
    "const HERO_ICON_VER = '5627';   // v5.6.27: ?v=5627 캐시 버스팅 — 정식 스킬 아이콘 3배치 17종 + 도크 엠블럼 5종",
    'hero-icon-ver')

rep("  seiren_clone: 'assets/icons/icon_seiren_02_clone.webp?v=' + HERO_ICON_VER,",
    "  seiren_clone: 'assets/icons/seiren_shadow_execution.webp?v=' + HERO_ICON_VER,   // v5.6.27: 「그림자 처형」 전용 아이콘 교체",
    'seiren-clone-icon')

rep("  seiren_ultimate: 'assets/icons/icon_seiren_04_ultimate.webp?v=' + HERO_ICON_VER,\n};",
    """  seiren_ultimate: 'assets/icons/icon_seiren_04_ultimate.webp?v=' + HERO_ICON_VER,
  /* v5.6.27 — 정식 스킬 아이콘 3배치 17종 (엘린·세이렌 처형 4 / 카리나·검성 마감 8 / 일반 공용 5) */
  seiren_shadow_exec: 'assets/icons/seiren_shadow_execution.webp?v=' + HERO_ICON_VER,
  elin_bow_1: 'assets/icons/elin_bow_skill_1.webp?v=' + HERO_ICON_VER,
  elin_bow_2: 'assets/icons/elin_bow_skill_2.webp?v=' + HERO_ICON_VER,
  elin_moonlight: 'assets/icons/bonus_elin_moonlight_arrow.webp?v=' + HERO_ICON_VER,
  blade_steel_whirl: 'assets/icons/blade_steel_whirl.webp?v=' + HERO_ICON_VER,
  blade_holy_slash: 'assets/icons/blade_holy_slash.webp?v=' + HERO_ICON_VER,
  blade_judgment_drop: 'assets/icons/blade_judgment_drop.webp?v=' + HERO_ICON_VER,
  blade_fate_cleave: 'assets/icons/blade_fate_cleave.webp?v=' + HERO_ICON_VER,
  necro_grasp_of_dead: 'assets/icons/necro_grasp_of_dead.webp?v=' + HERO_ICON_VER,
  necro_wraith_burst: 'assets/icons/necro_wraith_burst.webp?v=' + HERO_ICON_VER,
  necro_soul_monarch: 'assets/icons/necro_soul_monarch.webp?v=' + HERO_ICON_VER,
  necro_grave_bind: 'assets/icons/bonus_necro_grave_bind.webp?v=' + HERO_ICON_VER,
  common_smash: 'assets/icons/common_smash.webp?v=' + HERO_ICON_VER,
  common_shadow_dagger: 'assets/icons/common_shadow_dagger.webp?v=' + HERO_ICON_VER,
  common_piercing_arrow: 'assets/icons/common_piercing_arrow.webp?v=' + HERO_ICON_VER,
  common_fireball: 'assets/icons/common_fireball.webp?v=' + HERO_ICON_VER,
  common_piercing_thrust: 'assets/icons/common_piercing_thrust.webp?v=' + HERO_ICON_VER,
};
/* v5.6.27 (#71104 · #71261) — 하단 도크 풀컬러 엠블럼 5종 (256px · 원형 알파) */
const DOCK_ICON_VER = '5627';
const DOCK_ICONS = {
  potion: 'assets/icons/dock_potion_red.webp?v=' + DOCK_ICON_VER,
  hideout: 'assets/icons/dock_hideout_inn.webp?v=' + DOCK_ICON_VER,
  leader: 'assets/icons/dock_auto_leader.webp?v=' + DOCK_ICON_VER,
  off: 'assets/icons/dock_auto_off.webp?v=' + DOCK_ICON_VER,
  free: 'assets/icons/dock_auto_free.webp?v=' + DOCK_ICON_VER,
};
/* v5.6.27 — 주(主) 공격 스킬 전용 아이콘 (일반 등급 공용 5종 + 엘린 활 스킬) */
const MS_SKILL_ICON_IMG = {
  normal01_m: HERO_ICONS.common_smash, normal02_f: HERO_ICONS.common_smash,
  assassin_common_f: HERO_ICONS.common_shadow_dagger,
  magic03_m: HERO_ICONS.common_piercing_arrow, magic04_f: HERO_ICONS.common_piercing_arrow,
  magic05_m_mage: HERO_ICONS.common_fireball, magic06_f_mage: HERO_ICONS.common_fireball,
  lancer_common_m: HERO_ICONS.common_piercing_thrust,
  elin: HERO_ICONS.elin_bow_1,
};
/* v5.6.27 — 기사·검사 공용 KS 스킬 4종 아이콘 (KS.iconSvg → 정식 WebP) */
const KS_ICON_IMG = {
  ks_ic_steel_vortex: HERO_ICONS.blade_steel_whirl,
  ks_ic_sacred_slash: HERO_ICONS.blade_holy_slash,
  ks_ic_judgment_drop: HERO_ICONS.blade_judgment_drop,
  ks_ic_fate_cut: HERO_ICONS.blade_fate_cleave,
};""", 'hero-icons-new')

# ────────────────────────────────────────────────────────────
# 7. heroSkillSlots — 카리나/검성 2×2 · KS 이미지 · 엘린 · 일반 main 이미지
# ────────────────────────────────────────────────────────────
rep("""    if (c.key === 'karina') {
      out.push({ id: 'karina_harvest', name: '영혼 수확', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.karina_soul_harvest, color: '#8b5cf6', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '영혼 수확 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });
      const nAlive0 = (typeof summonAliveCount === 'function') ? summonAliveCount() : 0;
      const sT0 = Math.max(0, (state.summonsRespawnT || 0));
      out.push({ id: 'karina_summon', name: '영혼 소환', kind: nAlive0 > 0 ? 'active' : (sT0 > 0.05 ? 'used' : 'ready'), icon: HERO_ICONS.karina_soul_summon, color: '#7fd4ff', cd: nAlive0 > 0 ? 0 : sT0, cdMax: (typeof KARINA_SUMMON !== 'undefined' ? KARINA_SUMMON.cooldown : 15), ready: true, mp: 0,
        tip: '영혼 소환 — 소환수 ' + (typeof KARINA_SUMMON !== 'undefined' ? KARINA_SUMMON.count : 2) + '기 상시 유지' + (nAlive0 > 0 ? (' · 현재 ' + nAlive0 + '기 활동 중') : (sT0 > 0.05 ? (' · 재소환 ' + Math.ceil(sT0) + '초') : ' · 소환 준비')) });
    } else {
      out.push({ id: 'ss_flash_blade', name: '섬광 검기', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.sword_flash_blade, color: '#4aa2ff', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '섬광 검기 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });
      out.push({ id: 'ss_immortal_oath', name: '불멸의 서약', kind: 'active', icon: HERO_ICONS.sword_immortal_oath, color: '#ffd25a', cd: 0, cdMax: 12 * 3600, ready: true, mp: 0,
        tip: '불멸의 서약 — 치명상 1회 불멸 · 12시간 봉인 · 사후 부활' });
    }
    for (let i = 0; i < 2; i++) out.push({ id: 'book' + (i + 3), name: '스킬북 슬롯', kind: 'locked', lol: lockSet0[i], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 스킬북을 습득하면 개방됩니다' });
    return out;
  }""",
    """    if (c.key === 'karina') {
      out.push({ id: 'karina_harvest', name: '영혼 수확', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.karina_soul_harvest, color: '#8b5cf6', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '영혼 수확 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });
      /* v5.6.27 — 카리나 2×2: 잠금 2칸 → 망자의 손아귀 · 망령 폭발 · 혼백의 군주 (정식 아이콘 3종 · 영혼 소환은 패시브 줄로 이동) */
      out.push({ id: 'necro_grasp_of_dead', name: '망자의 손아귀', kind: 'locked', icon: HERO_ICONS.necro_grasp_of_dead, color: '#5fe08a', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '미습득 스킬 — 「망자의 손아귀」 (희귀 · 3초 25% 둔화)' });
      out.push({ id: 'necro_wraith_burst', name: '망령 폭발', kind: 'locked', icon: HERO_ICONS.necro_wraith_burst, color: '#4aa2ff', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '미습득 스킬 — 「망령 폭발」 (영웅 · 0.8초 기절)' });
      out.push({ id: 'necro_soul_monarch', name: '혼백의 군주', kind: 'locked', icon: HERO_ICONS.necro_soul_monarch, color: '#c07cff', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '미습득 스킬 — 「혼백의 군주」 (전설 · 8초 소환)' });
    } else {
      out.push({ id: 'ss_flash_blade', name: '성광 베기', kind: cd0 > 0.05 ? 'used' : 'ready', icon: HERO_ICONS.blade_holy_slash, color: '#4aa2ff', cd: cd0, cdMax: cdMax0, ready: cd0 <= 0.05, mp: mp0,
        tip: '성광 베기 — MP ' + mp0 + (cd0 > 0.05 ? ' · 쿨타임 ' + cd0.toFixed(1) + '초' : ' · 준비 완료') });
      out.push({ id: 'ss_immortal_oath', name: '불멸의 서약', kind: 'active', icon: HERO_ICONS.sword_immortal_oath, color: '#ffd25a', cd: 0, cdMax: 12 * 3600, ready: true, mp: 0,
        tip: '불멸의 서약 — 치명상 1회 불멸 · 12시간 봉인 · 사후 부활' });
      /* v5.6.27 — 검성 2×2 잠금 2칸 → 심판의 낙하 · 운명 절단 (기사·검사 공용 KS 스킬북으로 개방) */
      for (const _ksid of ['judgment_drop', 'fate_cut']) {
        const _kd = (KS && KS.getSkill) ? KS.getSkill(_ksid) : null;
        const _knm = (_kd && _kd.name) || (_ksid === 'judgment_drop' ? '심판의 낙하' : '운명 절단');
        const _kim = _ksid === 'judgment_drop' ? HERO_ICONS.blade_judgment_drop : HERO_ICONS.blade_fate_cleave;
        const _klearned = !!(KS && ksState && c.id != null && KS.hasSkill(ksState, c.id, _ksid));
        if (_klearned) {
          const _krem = (KS && KS.cooldownRemainMs) ? (KS.cooldownRemainMs(ksState, c.id, _ksid, Date.now()) / 1000) : 0;
          out.push({ id: 'ss_' + _ksid, name: _knm, kind: _krem > 0.05 ? 'used' : 'ready', icon: _kim, color: (_kd && _kd.color) || '#ff4d57', cd: _krem, cdMax: (_kd && _kd.cdSec) || 12, ready: _krem <= 0.05, mp: (_kd && _kd.mp) || 0, tip: _knm + ' — 스킬북 습득 완료 · MP ' + ((_kd && _kd.mp) || 0) });
        } else {
          out.push({ id: 'ss_' + _ksid, name: _knm, kind: 'locked', icon: _kim, color: (_kd && _kd.color) || '#ff4d57', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '미습득 스킬북 — ' + (_kd ? ((_kd.gradeName || '') + ' ') : '') + '「' + _knm + '」 · 스킬북 습득 시 개방' });
        }
      }
      return out;
    }
    return out;
  }""", 'heroSkillSlots-karina-saint')

rep("""    for (const a of all.slice(0, 4)) out.push({ id: a.id, name: a.name, kind: a.learned ? (a.ready ? 'ready' : 'used') : 'locked', svg: KS.iconSvg(a.iconId), color: a.color,
      cd: a.learned ? (a.cooldownRemainMs / 1000) : 0, cdMax: a.cdSec, ready: !!a.ready, mp: a.mp,
      tip: a.learned ? (a.name + ' — MP ' + a.mp + ' · 쿨타임 ' + a.cdSec + '초' + (a.cooldownRemainMs > 0 ? ' · 남은 ' + Math.ceil(a.cooldownRemainMs / 1000) + '초' : ' · 준비 완료')) : ('미습득 스킬북 — ' + (a.gradeName || '') + ' 「' + a.name + '」') });
    return out;""",
    """    for (const a of all.slice(0, 4)) {
      const _im = KS_ICON_IMG[a.iconId] || null;   /* v5.6.27 — KS 4종 정식 WebP 아이콘 */
      out.push({ id: a.id, name: a.name, kind: a.learned ? (a.ready ? 'ready' : 'used') : 'locked', icon: _im || undefined, svg: _im ? undefined : KS.iconSvg(a.iconId), color: a.color,
        cd: a.learned ? (a.cooldownRemainMs / 1000) : 0, cdMax: a.cdSec, ready: !!a.ready, mp: a.mp,
        tip: a.learned ? (a.name + ' — MP ' + a.mp + ' · 쿨타임 ' + a.cdSec + '초' + (a.cooldownRemainMs > 0 ? ' · 남은 ' + Math.ceil(a.cooldownRemainMs / 1000) + '초' : ' · 준비 완료')) : ('미습득 스킬북 — ' + (a.gradeName || '') + ' 「' + a.name + '」') });
    }
    return out;""", 'heroSkillSlots-ks-img')

rep("""  const skIcon = MS_SKILL_ICON[c.key] || 'strike';
  const skName = (SKILL_NAME && SKILL_NAME[c.key]) || '기본 스킬';
  const cd = Math.max(0, (u && u.skillCd) || 0);
  const cdMax = Math.max(0.5, (((u && u.isLeader) ? 10.0 : 9.0) / ((GRADES[c.grade] || GRADES.common).aspd || 1)));
  const mp = c.skillCost != null ? c.skillCost : 20;
  out.push({ id: 'main', name: skName, kind: cd > 0.05 ? 'used' : 'ready', lol: skIcon, color: (GRADES[c.grade] || {}).color || '#c89b3c', cd: cd, cdMax: cdMax, ready: cd <= 0.05, mp: mp,
    tip: skName + ' — MP ' + mp + (cd > 0.05 ? ' · 쿨타임 ' + cd.toFixed(1) + '초' : ' · 준비 완료') });
  const mk = motionClassOf(c.key);
  const lockSet = MS_LOCKED_ICONS[mk === 'mage' ? 'mage' : (mk === 'archer' ? 'archer' : 'melee')];
  for (let i = 0; i < 3; i++) out.push({ id: 'book' + (i + 1), name: '스킬북 슬롯', kind: 'locked', lol: lockSet[i], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 스킬북을 습득하면 개방됩니다' });
  return out;
}""",
    """  const skIcon = MS_SKILL_ICON[c.key] || 'strike';
  const skImg = MS_SKILL_ICON_IMG[c.key] || null;   /* v5.6.27 — 일반 공용 5종 · 엘린 활 스킬 정식 아이콘 */
  const skName = (SKILL_NAME && SKILL_NAME[c.key]) || '기본 스킬';
  const cd = Math.max(0, (u && u.skillCd) || 0);
  const cdMax = Math.max(0.5, (((u && u.isLeader) ? 10.0 : 9.0) / ((GRADES[c.grade] || GRADES.common).aspd || 1)));
  const mp = c.skillCost != null ? c.skillCost : 20;
  out.push({ id: 'main', name: skName, kind: cd > 0.05 ? 'used' : 'ready', icon: skImg || undefined, lol: skImg ? undefined : skIcon, color: (GRADES[c.grade] || {}).color || '#c89b3c', cd: cd, cdMax: cdMax, ready: cd <= 0.05, mp: mp,
    tip: skName + ' — MP ' + mp + (cd > 0.05 ? ' · 쿨타임 ' + cd.toFixed(1) + '초' : ' · 준비 완료') });
  const mk = motionClassOf(c.key);
  const lockSet = MS_LOCKED_ICONS[mk === 'mage' ? 'mage' : (mk === 'archer' ? 'archer' : 'melee')];
  /* v5.6.27 — 엘린 2×2: [정밀 사격] · [화살 비] · [달빛 화살] + 마지막 1칸 공용 잠금 */
  if (c.key === 'elin') {
    out.push({ id: 'elin_skill_2', name: '화살 비', kind: 'locked', icon: HERO_ICONS.elin_bow_2, color: '#4aa2ff', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '미습득 스킬 — 「화살 비」(연사) · 스킬북 습득 시 개방' });
    out.push({ id: 'elin_skill_3', name: '달빛 화살', kind: 'locked', icon: HERO_ICONS.elin_moonlight, color: '#c07cff', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '미습득 스킬 — 「달빛 화살」 · 스킬북 습득 시 개방' });
    out.push({ id: 'book3', name: '스킬북 슬롯', kind: 'locked', lol: lockSet[2], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 스킬북을 습득하면 개방됩니다' });
    return out;
  }
  for (let i = 0; i < 3; i++) out.push({ id: 'book' + (i + 1), name: '스킬북 슬롯', kind: 'locked', lol: lockSet[i], color: '#9a8f76', cd: 0, cdMax: 0, ready: false, mp: 0, tip: '스킬북 슬롯 — 스킬북을 습득하면 개방됩니다' });
  return out;
}""", 'heroSkillSlots-generic')

# SKILL_NAME: 엘린 정밀 사격 / 검성 성광 베기 계승
rep("const SKILL_NAME = { karina: '영혼 수확', seiren: '그림자 난무', normal01_m: '강타', normal02_f: '강타', magic03_m: '관통 화살', magic04_f: '관통 화살', sword_saint_v4: '섬광 검기',",
    "const SKILL_NAME = { karina: '영혼 수확', seiren: '그림자 난무', normal01_m: '강타', normal02_f: '강타', magic03_m: '관통 화살', magic04_f: '관통 화살', sword_saint_v4: '성광 베기',   // v5.6.27: 구 「섬광 검기」 → 「성광 베기」 계승",
    'skill-name-saint')
rep("yurina: '청명의 별빛', bea: '강철의 맹세', yurian: '바람의 관통', jade: '심연의 쌍격', bella: '홍염 폭발', elin: '달빛 화살', kaien: '폭풍의 창',",
    "yurina: '청명의 별빛', bea: '강철의 맹세', yurian: '바람의 관통', jade: '심연의 쌍격', bella: '홍염 폭발', elin: '정밀 사격', kaien: '폭풍의 창',   // v5.6.27: 엘린 활 스킬 = 정밀 사격 (달빛 화살은 2×2 3칸)",
    'skill-name-elin')

# skillIconHtml — KS_ICON_IMG · MS_SKILL_ICON_IMG
rep("""function skillIconHtml(c, d) {
  const _hs = (d && HERO_ACTIVE_SKILLS[d.id]) || null;
  if (_hs) return '<img class="hero-sk-ic" src="' + _hs.icon + '" alt="" draggable="false">';
  const s = ksSkillOf(d);
  if (s) return '<span class="ks-ic" style="color:' + s.color + '">' + KS.iconSvg(s.iconId) + '</span>';
  return '<i class="jiu-lol i-' + skillIconKeyOf(c, d) + '"></i>';
}""",
    """function skillIconHtml(c, d) {
  const _hs = (d && HERO_ACTIVE_SKILLS[d.id]) || null;
  if (_hs) return '<img class="hero-sk-ic" src="' + _hs.icon + '" alt="" draggable="false">';
  const s = ksSkillOf(d);
  if (s) {
    const _kim = (typeof KS_ICON_IMG !== 'undefined') ? KS_ICON_IMG[s.iconId] : null;   /* v5.6.27 — 정식 아이콘 4종 */
    if (_kim) return '<img class="hero-sk-ic" src="' + _kim + '" alt="" draggable="false">';
    return '<span class="ks-ic" style="color:' + s.color + '">' + KS.iconSvg(s.iconId) + '</span>';
  }
  if (d && d.id === 'main' && typeof MS_SKILL_ICON_IMG !== 'undefined' && MS_SKILL_ICON_IMG[c.key]) return '<img class="hero-sk-ic" src="' + MS_SKILL_ICON_IMG[c.key] + '" alt="" draggable="false">';
  return '<i class="jiu-lol i-' + skillIconKeyOf(c, d) + '"></i>';
}""", 'skillIconHtml')

# msBuffs — 카리나 영혼 소환 패시브 (2×2 → 패시브 줄)
rep("  const pcol = PERSONA_COLOR[pers] || '#ffd25a';\n  bf.push('<span class=\"ms-bf dm\" data-p=\"persona\"",
    """  /* v5.6.27 — 카리나 «영혼 소환» 고유 패시브: 2×2 잠금 3칸 개방에 따라 패시브 줄로 이동 (아이콘 유지) */
  if (c.key === 'karina') {
    const _nK = (typeof summonAliveCount === 'function') ? summonAliveCount() : 0;
    bf.push('<span class="ms-bf dm" data-p="summon" style="--bfc:#7fd4ff" data-tip="영혼 소환 — 소환수 ' + (typeof KARINA_SUMMON !== 'undefined' ? KARINA_SUMMON.count : 2) + '기 상시 유지' + (_nK > 0 ? (' · 현재 ' + _nK + '기 활동 중') : (Math.max(0, (state.summonsRespawnT || 0)) > 0.05 ? (' · 재소환 ' + Math.ceil(state.summonsRespawnT) + '초') : '')) + '"><span class="ms-di"><img class="ms-ci" src="' + HERO_ICONS.karina_soul_summon + '" alt="" draggable="false"></span></span>');
  }
  const pcol = PERSONA_COLOR[pers] || '#ffd25a';
  bf.push('<span class="ms-bf dm" data-p="persona\"""", 'msBuffs-karina-summon')

# ────────────────────────────────────────────────────────────
# 8. 도크 아이콘 (물약 · 아지트) → 풀컬러 엠블럼 img
# ────────────────────────────────────────────────────────────
rep("""    if (ic) ic.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 3h5M10 3v4.2L6.2 15a3 3 0 0 0 2.7 4.4h6.2a3 3 0 0 0 2.7-4.4L14 7.2V3"/><path d="M7.6 14h8.8"/></svg>';""",
    """    if (ic) ic.innerHTML = '<img class="dock-ic" src="' + DOCK_ICONS.potion + '" alt="" draggable="false">';   /* v5.6.27 (#71104): 풀컬러 루비 물약 엠블럼 */""",
    'dock-pot-icon')
rep("    if (ic && AGIT) ic.innerHTML = AGIT.svgIcon('home');",
    """    if (ic) ic.innerHTML = '<img class="dock-ic" src="' + DOCK_ICONS.hideout + '" alt="" draggable="false">';   /* v5.6.27 (#71104): 풀컬러 여관 엠블럼 */""",
    'dock-agit-icon')

# ────────────────────────────────────────────────────────────
# 9. AUTO 3단 스위치 — 엠블럼 3종 · 라벨 0% · 전환 토스트
# ────────────────────────────────────────────────────────────
rep("""/* ═════════════ v5.6.26 (#70364): AUTO 3단 슬라이드 스위치 — 좌 «리더 점사» · 중 «OFF» · 우 «각자 사냥» ═════════════ */
function v5626AutoSwitchHtml(mode) {
  const seg = (m, label, ic) => '<button class="as-seg' + (mode === m ? ' on' : '') + '" type="button" data-auto="' + m + '" aria-pressed="' + (mode === m) + '" tabindex="-1">' +
    ic + '<b>' + label + '</b></button>';
  return '<span class="as-knob" aria-hidden="true"></span>' +
    seg('leader', '리더', '<span class="as-ic" aria-hidden="true">' + autoIconHtml('leader') + '</span>') +
    seg('off', 'OFF', '<span class="as-ic as-offdot" aria-hidden="true"></span>') +
    seg('free', '각자', '<span class="as-ic" aria-hidden="true">' + autoIconHtml('free') + '</span>') +
    '<span class="sr-only" id="autoText"></span>';
}""",
    """/* ═════════════ v5.6.27 (#71104 · #71261 · #71283): AUTO 3단 = 풀컬러 엠블럼 3종 (한글 라벨 0%!) — 지름 70px = 물약·아지트 54px × 1.30 ═════════════ */
function v5626AutoSwitchHtml(mode) {
  const seg = (m, label, src) => '<button class="as-seg' + (mode === m ? ' on' : '') + '" type="button" data-auto="' + m + '" aria-label="' + label + '" aria-pressed="' + (mode === m) + '" tabindex="-1">' +
    '<img class="as-emblem" src="' + src + '" alt="" draggable="false"></button>';
  return '<span class="as-knob" aria-hidden="true"></span>' +
    seg('leader', '리더 점사', DOCK_ICONS.leader) +
    seg('off', '자동 OFF', DOCK_ICONS.off) +
    seg('free', '각자 도생', DOCK_ICONS.free) +
    '<span class="sr-only" id="autoText"></span>';
}
/* v5.6.27 (#71283): AUTO 슬라이드 모드 전환 전용 — 위쪽 0.8초 토스트 (리더 점사 / 자동 OFF / 각자 도생) */
let _v5627AutoToastT = 0;
function v5627AutoToast(mode) {
  const el = document.getElementById('autoToast'); if (!el) return null;
  const txt = mode === 'leader' ? '리더 점사' : (mode === 'off' ? '자동 OFF' : '각자 도생');
  const tone = mode === 'leader' ? '' : (mode === 'off' ? 'mute' : 'teal');
  el.textContent = txt; el.className = 'show ' + tone; el.setAttribute('data-mode', mode);
  state.lastAutoToast = { mode: mode, text: txt, ms: 800, at: Date.now() };
  try { clearTimeout(_v5627AutoToastT); } catch (e) {}
  _v5627AutoToastT = setTimeout(() => { el.classList.remove('show'); }, 800);
  return state.lastAutoToast;
}""", 'autoSwitch-html')

rep("""  if (el._swBuilt !== true) { el.innerHTML = v5626AutoSwitchHtml(mode); el._swBuilt = true; el.classList.add('auto-sw'); }
  if (el.getAttribute('data-mode') !== mode) el.setAttribute('data-mode', mode);""",
    """  const _prevMode = el.getAttribute('data-mode');
  if (el._swBuilt !== true) { el.innerHTML = v5626AutoSwitchHtml(mode); el._swBuilt = true; el.classList.add('auto-sw'); }
  if (el.getAttribute('data-mode') !== mode) el.setAttribute('data-mode', mode);
  /* v5.6.27 (#71283): 모드가 «실제로 바뀐» 순간에만 위쪽 0.8초 토스트 */
  if (el._swBuilt === true && _prevMode && _prevMode !== mode) { try { v5627AutoToast(mode); } catch (e) {} }""",
    'autoSwitch-toast-hook')

# 도크 AUTO 전환 시 하단 2.5초 토스트 제거 (위쪽 0.8초 토스트로 단일화)
rep("""  toast(save.auto ? ('AUTO ' + r.label) : 'AUTO OFF · 직접 이동', r.mode === 'free' ? 'teal' : (r.mode === 'leader' ? 'gold' : ''));
  for (const u of partyUnits) { try { sayBubble(u, 'command', true); } catch (e) {} }   // v5.5.1: 지휘 변경 → 각 성향 톤 말풍선""",
    """  /* v5.6.27 (#71283): AUTO 모드 전환 피드백 = 위쪽 0.8초 토스트(v5627AutoToast)만 — 하단 장문 토스트 제거 */
  for (const u of partyUnits) { try { sayBubble(u, 'command', true); } catch (e) {} }   // v5.5.1: 지휘 변경 → 각 성향 톤 말풍선""",
    'cycleAuto-toast-removed')

rep("""    toast(save.auto ? ('AUTO · ' + (target === 'free' ? '각자 사냥' : '리더 점사')) : 'AUTO OFF · 직접 이동', target === 'free' ? 'teal' : (target === 'leader' ? 'gold' : ''));
    state.lastAutoSet = { mode: curMode(), target: target, at: Date.now() };""",
    """    /* v5.6.27 (#71283): 하단 토스트 제거 — 위쪽 0.8초 토스트 (updateHud → v5626RenderAutoSwitch 전환 감지) */
    state.lastAutoSet = { mode: curMode(), target: target, at: Date.now() };""",
    'setAutoMode-toast-removed')

# ────────────────────────────────────────────────────────────
# 10. HUD 6px 여백 — v5627SyncHudGap (beginPlay + resize)
# ────────────────────────────────────────────────────────────
rep("function updateHud() {\n  if (!save) return;",
    """/* v5.6.27 (#71283): 좌상단 「3D · v5.6.27」 바(하단) ↔ 수호자 카드(#miniStatus 머리) 사이 6px 여백 — 실측 chip.bottom + 6 */
function v5627SyncHudGap() {
  try {
    const chip = document.getElementById('hudChip'), ms = document.getElementById('miniStatus');
    if (!chip || !ms) return null;
    const r = chip.getBoundingClientRect();
    if (!(r.height > 0)) return null;
    const top = Math.round(r.bottom + 6);
    if (ms._v5627Top !== top) { ms.style.top = top + 'px'; ms._v5627Top = top; }
    return { chipBottom: Math.round(r.bottom), miniTop: Math.round(ms.getBoundingClientRect().top), gap: Math.round(ms.getBoundingClientRect().top - r.bottom) };
  } catch (e) { return null; }
}
function updateHud() {
  if (!save) return;""", 'syncHudGap-fn')

rep("  if (state.audioUnlocked && state.soundOn) { try { bgm.currentTime = BGM_LOOP.start; bgm.play().catch(() => {}); } catch (e) {} }\n  try { SFX_PACK.setAmbient(state.map); } catch (e) {}   // v5.6.24: 시작 시 대교 파도 루프 동기화",
    "  if (state.audioUnlocked && state.soundOn) { try { bgm.currentTime = BGM_LOOP.start; bgm.play().catch(() => {}); } catch (e) {} }\n  try { SFX_PACK.setAmbient(state.map); } catch (e) {}   // v5.6.24: 시작 시 대교 파도 루프 동기화\n  try { v5627SyncHudGap(); setTimeout(v5627SyncHudGap, 120); } catch (e) {}   // v5.6.27: 상단 바 ↔ 수호자 카드 6px 여백",
    'syncHudGap-beginPlay')

rep("window.addEventListener('resize', () => { try { updateOrientation(); } catch (e) {} });",
    "window.addEventListener('resize', () => { try { updateOrientation(); } catch (e) {} try { v5627SyncHudGap(); } catch (e) {} });   // v5.6.27: HUD 6px 여백 재동기화",
    'syncHudGap-resize')

# ────────────────────────────────────────────────────────────
# 11. 전 6맵 환경 생동감 — rAF 1줄
# ────────────────────────────────────────────────────────────
rep("  try { updateIslandAlive(t, rawDt); } catch (e) { v56Err('alive', e); }   // v5.6.4: ① 태초의 섬 살아있는 바람/물 라이브 셰이더",
    """  try { updateIslandAlive(t, rawDt); } catch (e) { v56Err('alive', e); }   // v5.6.4: ① 태초의 섬 살아있는 바람/물 라이브 셰이더
  /* v5.6.27 — 전 6맵 실시간 환경 생동감 (파도·폭포·빛먼지·불씨·벚꽃잎·반딧불이 · 가산광 전용 · 상판 위 가산광 0%) */
  try { if (typeof JIU_ENV_ALIVE !== 'undefined') JIU_ENV_ALIVE.frame(t, state.island && state.island.bg, state.map, state.playing && state.view === 'battle'); } catch (e) { v56Err('envAlive', e); }""",
    'envalive-frame')

# ────────────────────────────────────────────────────────────
# 12. xrBanner 컴팩트 카드 (#71486 · #71504)
# ────────────────────────────────────────────────────────────
rep("""  const ev = md.mod.evaluate(v5625Ctx());
  if (ev.action === 'defer') { V5625.pending = ev.crossroadId; return { action: 'defer', id: ev.crossroadId }; }
  if (ev.action !== 'show') return { action: ev.action || 'none' };
  v5625OpenBanner(ev, md);""",
    """  const ev = md.mod.evaluate(v5625Ctx());
  if (ev.action === 'defer') { V5625.pending = ev.crossroadId; return { action: 'defer', id: ev.crossroadId }; }
  if (ev.action !== 'show') return { action: ev.action || 'none' };
  v5625OpenBanner(ev, md);""", 'xr-anchor-noop')

rep("""function v5625OpenBanner(ev, md) {
  const pr = ev.prompt; const autoMs = pr.autoPickMs || 10000;
  V5625.view = { crossroadId: ev.crossroadId, map: md.map, kind: md.kind, prompt: pr, stage: 'options', optId: null, bossOk: false, autoMs: autoMs, deadline: Date.now() + autoMs, pausedAt: 0, shownAt: Date.now() };""",
    """function v5625OpenBanner(ev, md) {
  const pr = ev.prompt; const autoMs = Math.max(25000, Number(pr.autoPickMs) || 25000);   /* v5.6.27 (#71504): 자동 선택 10초 → 25초 */
  V5625.view = { crossroadId: ev.crossroadId, map: md.map, kind: md.kind, prompt: pr, stage: 'options', optId: null, bossOk: false, autoMs: autoMs, deadline: Date.now() + autoMs, pausedAt: 0, shownAt: Date.now(), detailOpen: false, detailToggles: 0 };""",
    'xr-open-25s')

rep("""function v5625RenderBanner() {
  const V = V5625.view; const el = document.getElementById('xrBanner'); if (!el) return;
  if (!V) { el.hidden = true; el.innerHTML = ''; el.classList.remove('on'); return; }
  const pr = V.prompt; const left = Math.max(0, (V.deadline - Date.now()) / 1000).toFixed(1);
  const cues = pr.cues || {};
  let body = '';
  if (V.stage === 'options') {
    const opts = (pr.options || []).map(o => '<button type="button" class="xr-opt' + (o.isBoss ? ' boss' : '') + '" data-xr-opt="' + escHtml(o.id) + '"><b>' + escHtml(o.label) + '</b><span>' + escHtml(o.hint || '') + '</span>' + (o.isBoss ? '<em>보스 · 직접 확인</em>' : '') + '</button>').join('');
    body = '<div class="xr-opts">' + opts + '</div>' +
      '<div class="xr-note">10초 안에 고르지 않으면 리더의 성향(' + escHtml(v5625PersonaName()) + ')대로 길을 고릅니다. 보스 문은 직접 확인 전에는 열리지 않습니다.</div>';
  } else {
    const o = (pr.options || []).find(x => x.id === V.optId) || {};
    const modes = (pr.travelModes && pr.travelModes.length) ? pr.travelModes : V5625_DEFAULT_MODES;
    const def = v5625PersonaDefaultTravel();
    const btns = modes.map(m => {
      const ic = m.id === 'rush' ? V5625_SVG_RUN : V5625_SVG_SWORD;
      return '<button type="button" class="xr-mode' + (m.id === def ? ' on' : '') + '" data-xr-travel="' + escHtml(m.id) + '">' + ic + '<span class="xr-mtxt"><b>' + escHtml(m.label) + '</b><span>' + escHtml(m.desc || '') + '</span></span>' + (m.id === def ? '<em class="xr-def">성향 기본</em>' : '') + '</button>';
    }).join('');
    body = '<div class="xr-q">' + escHtml(o.label || '') + ' — 어떻게 갈까?</div><div class="xr-modes">' + btns + '</div>' +
      '<div class="xr-note">잡으면서 가기 — 가는 길에 만나는 몬스터와 교전하며 이동 · 그냥 달려가기 — 적을 무시하고 목표 구역까지 질주</div>';
  }
  el.innerHTML =
    '<div class="xr-head"><span class="xr-kick">길 위의 갈림길 · ' + escHtml(String(pr.stage || 1)) + '단계</span><span class="xr-timer" id="xrTimer"><b>' + left + '</b>s</span></div>' +
    '<div class="xr-title">' + escHtml(pr.title || '') + '</div>' +
    (pr.openLine ? '<div class="xr-open">' + escHtml(pr.openLine) + '</div>' : '') +
    '<div class="xr-cues"><div class="xr-cue"><i>냄새</i><span>' + escHtml(cues.smell || '') + '</span></div><div class="xr-cue"><i>소리</i><span>' + escHtml(cues.sound || '') + '</span></div><div class="xr-cue"><i>시야</i><span>' + escHtml(cues.sight || '') + '</span></div></div>' +
    (pr.rumor ? '<div class="xr-rumor"><i>' + escHtml(pr.rumor.speaker || '소문') + '</i>' + escHtml(pr.rumor.text || '') + '</div>' : '') +
    (V.stage === 'options' && pr.question ? '<div class="xr-q">' + escHtml(pr.question) + '</div>' : '') +
    body;
  el.hidden = false; el.classList.add('on');
  el.setAttribute('data-stage', V.stage); el.setAttribute('data-crossroad', V.crossroadId);
}""",
    """/* v5.6.27 (#71486 · #71504) — 갈림길 배너 = 게임사급 컴팩트 미니 카드
   기본 노출 3요소: ① 헤더(리더 이름 + 짧은 제목 + 25초 타이머 + [자세히]) ② 한 줄 대사 ③ 목적지 선택(장소명 + 특징 1줄) → 이동 모드 2개
   [자세히] 펼치면 기존 xr-kick · xr-open · xr-cues 3칸 · xr-rumor · xr-note 전체 서사 (스토리 데이터 손실 0% · 펼친 동안 타이머 일시정지) */
function v5627XrShortTitle(t) { const s = String(t || ''); const a = s.split(' — ')[0].split(' - ')[0].trim(); return a || s; }
function v5625RenderBanner() {
  const V = V5625.view; const el = document.getElementById('xrBanner'); if (!el) return;
  if (!V) { el.hidden = true; el.innerHTML = ''; el.classList.remove('on'); return; }
  const pr = V.prompt; const cues = pr.cues || {};
  const left = Math.max(0, (V.deadline - (V.pausedAt || Date.now())) / 1000).toFixed(1);
  const lc = (typeof compById === 'function') ? compById('karina') : null;
  const leaderName = (lc && lc.name) || '리더';
  let line = ''; let body = '';
  if (V.stage === 'options') {
    line = pr.question || (pr.rumor && pr.rumor.text) || pr.openLine || '';
    const opts = (pr.options || []).map(o => '<button type="button" class="xr-opt' + (o.isBoss ? ' boss' : '') + '" data-xr-opt="' + escHtml(o.id) + '" title="' + escHtml(o.label || '') + '"><b>' + escHtml(o.zoneName || o.label || '') + '</b><span>' + escHtml(o.hint || '') + '</span>' + (o.isBoss ? '<em>보스 · 직접 확인</em>' : '') + '</button>').join('');
    body = '<div class="xr-opts">' + opts + '</div>';
  } else {
    const o = (pr.options || []).find(x => x.id === V.optId) || {};
    const modes = (pr.travelModes && pr.travelModes.length) ? pr.travelModes : V5625_DEFAULT_MODES;
    const def = v5625PersonaDefaultTravel();
    const btns = modes.map(m => {
      const ic = m.id === 'rush' ? V5625_SVG_RUN : V5625_SVG_SWORD;
      return '<button type="button" class="xr-mode' + (m.id === def ? ' on' : '') + '" data-xr-travel="' + escHtml(m.id) + '">' + ic + '<span class="xr-mtxt"><b>' + escHtml(m.label) + '</b><span>' + escHtml(m.desc || '') + '</span></span>' + (m.id === def ? '<em class="xr-def">성향 기본</em>' : '') + '</button>';
    }).join('');
    line = (o.zoneName ? (o.zoneName + ' — 어떻게 갈까?') : ((o.label || '') + ' — 어떻게 갈까?'));
    body = '<div class="xr-modes">' + btns + '</div>';
  }
  const detail = '<div class="xr-detail"' + (V.detailOpen ? '' : ' hidden') + '>' +
    '<span class="xr-kick">길 위의 갈림길 · ' + escHtml(String(pr.stage || 1)) + '단계</span>' +
    (pr.openLine ? '<div class="xr-open">' + escHtml(pr.openLine) + '</div>' : '') +
    '<div class="xr-cues"><div class="xr-cue"><i>냄새</i><span>' + escHtml(cues.smell || '') + '</span></div><div class="xr-cue"><i>소리</i><span>' + escHtml(cues.sound || '') + '</span></div><div class="xr-cue"><i>시야</i><span>' + escHtml(cues.sight || '') + '</span></div></div>' +
    (pr.rumor ? '<div class="xr-rumor"><i>' + escHtml(pr.rumor.speaker || '소문') + '</i>' + escHtml(pr.rumor.text || '') + '</div>' : '') +
    '<div class="xr-note">25초 안에 고르지 않으면 리더의 성향(' + escHtml(v5625PersonaName()) + ')대로 길을 고릅니다. 보스 문은 직접 확인 전에는 열리지 않습니다. · 잡으면서 가기 — 가는 길에 만나는 몬스터와 교전하며 이동 · 그냥 달려가기 — 적을 무시하고 목표 구역까지 질주</div>' +
    '</div>';
  el.innerHTML =
    '<div class="xr-head"><span class="xr-leader">' + escHtml(leaderName) + '</span><span class="xr-title">' + escHtml(v5627XrShortTitle(pr.title || '')) + '</span><span class="xr-timer" id="xrTimer"><b>' + left + '</b>s</span><button type="button" class="xr-more" data-xr-more="1" aria-expanded="' + (V.detailOpen ? 'true' : 'false') + '">' + (V.detailOpen ? '접기' : '자세히') + '</button></div>' +
    '<div class="xr-q">' + escHtml(line) + '</div>' +
    body + detail;
  el.hidden = false; el.classList.add('on');
  el.setAttribute('data-stage', V.stage); el.setAttribute('data-crossroad', V.crossroadId); el.setAttribute('data-detail', V.detailOpen ? '1' : '0');
}
function v5625ToggleDetail(force) {
  const V = V5625.view; if (!V) return null;
  V.detailOpen = (force === true || force === false) ? force : !V.detailOpen;
  if (V.detailOpen) { if (!V.pausedAt) V.pausedAt = Date.now(); }
  V.detailToggles = (V.detailToggles || 0) + 1;
  V5625.detailToggles = (V5625.detailToggles || 0) + 1;
  V5625.lastDetail = { open: !!V.detailOpen, at: Date.now(), paused: !!V.pausedAt };
  v5625RenderBanner();
  return { open: !!V.detailOpen, paused: !!V.pausedAt, deadlineLeftMs: Math.max(0, V.deadline - (V.pausedAt || Date.now())) };
}""", 'xrRender-compact')

# v5625Tick — [자세히] 펼친 동안 타이머 정지
rep("""  const V = V5625.view; const el = document.getElementById('xrBanner'); if (!V || !el) return;
  if (v5625UiBlocking()) {              /* 시트/아지트/가방 열림 중 — 배너 숨김 + 타이머 정지(보류) */
    if (!V.pausedAt) { V.pausedAt = Date.now(); el.hidden = true; }
    return;
  }
  if (V.pausedAt) { V.deadline += Date.now() - V.pausedAt; V.pausedAt = 0; el.hidden = false; }""",
    """  const V = V5625.view; const el = document.getElementById('xrBanner'); if (!V || !el) return;
  if (v5625UiBlocking()) {              /* 시트/아지트/가방 열림 중 — 배너 숨김 + 타이머 정지(보류) */
    if (!V.pausedAt) { V.pausedAt = Date.now(); el.hidden = true; }
    return;
  }
  /* v5.6.27 (#71504): [자세히] 펼쳐 읽는 동안은 타이머 일시정지 (닫으면 경과만큼 마감 연장) */
  if (V.detailOpen) { if (!V.pausedAt) V.pausedAt = Date.now(); if (el.hidden) el.hidden = false; return; }
  if (V.pausedAt) { V.deadline += Date.now() - V.pausedAt; V.pausedAt = 0; el.hidden = false; }""", 'xrTick-detail-pause')

# 자세히 토글 클릭
rep("""  const tb = t.closest('[data-xr-travel]'); if (tb) { e.preventDefault(); v5625OnTravel(tb.getAttribute('data-xr-travel')); return; }""",
    """  const tb = t.closest('[data-xr-travel]'); if (tb) { e.preventDefault(); v5625OnTravel(tb.getAttribute('data-xr-travel')); return; }
  const mb = t.closest('[data-xr-more]'); if (mb) { e.preventDefault(); v5625ToggleDetail(); return; }   // v5.6.27 (#71486): [자세히] 토글""",
    'xrMore-click')

P.write_text(s, encoding='utf-8')
print(f'WROTE {P} {orig_len} -> {len(s)} bytes · edits {len(E)}')
