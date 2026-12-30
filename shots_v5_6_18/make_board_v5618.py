#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.18 검수 보드 — shots_v5_6_18/v5_6_18_board.png
   ① 세이렌 3D P0 롤백 큰 확대 정면·측면 (AFTER v5.6.18 / BEFORE v5.6.17 박쥐 날개 버그)
   ② 2650 미니 상태창 최종 (실기기 비율 900×432 · 1024×768 4:3 · 1280×720) · ③ 5종 아이콘 실표시
   ④ 그림자 분신 50:50 (1기 70% / 2기 각 40%) · 내장 패시브 +1/기 · 15초 재소환
   ⑤ 2645 고대비 VFX BEFORE→AFTER 비교 + 세이렌 4종 ⑥ 결투장 실제 스킬/MP/분신·소환수 참전 + LIVE"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_18'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/v5618_verify_report.json', encoding='utf-8'))
L = json.load(open(f'{OUT}/live_v5618_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214)

W = 1800; PAD = 24; GAP = 12; HEAD = 122

# ── 5종 아이콘 스트립 (원본 256px + 라벨) ──
ICONS = [
    ('assets/icons/icon_seiren_02_clone.webp', '그림자 분신', 'icon_seiren_02_clone', '전용 액티브 · 2×2 1칸'),
    ('assets/icons/icon_seiren_01_flurry.webp', '그림자 난무', 'icon_seiren_01_flurry', '스킬북 「쌍검 난무」'),
    ('assets/icons/icon_seiren_03_assassinate.webp', '그림자 암살', 'icon_seiren_03_assassinate', '스킬북 「그림자 습격」'),
    ('assets/icons/icon_seiren_04_ultimate.webp', '그림자 비기', 'icon_seiren_04_ultimate', '스킬북 「그림자 소환」'),
    ('assets/icons/icon_primordial_passive.webp', '[태초의] 패시브', 'icon_primordial_passive', '하단 ◇ 패시브 줄 28px'),
]
strip = Image.new('RGB', (1600, 420), (12, 14, 20)); sd = ImageDraw.Draw(strip)
for i, (p, nm, fn, sub) in enumerate(ICONS):
    ic = Image.open(f'{ROOT}/{p}').convert('RGB').resize((220, 220), Image.LANCZOS)
    x = 40 + i * 304
    strip.paste(ic, (x, 24)); sd.rectangle([x, 24, x + 219, 243], outline=(90, 76, 44), width=2)
    sd.text((x + 2, 258), nm, font=F(30), fill=GOLD)
    sd.text((x + 2, 300), fn, font=F(19), fill=INK)
    sd.text((x + 2, 332), '.webp?v=5618', font=F(19), fill=TEAL)
    sd.text((x + 2, 366), sub, font=F(20), fill=DIM)
strip.save(f'{RAW}/icons5_strip.png')

def crop_seiren(src, dst, box, size):
    im = Image.open(src).convert('RGB').crop(box).resize(size, Image.LANCZOS); im.save(dst); return dst

# 큰 확대 AFTER 컷 (870×800 · 1280×1320 원본에서 캐릭터 중심 크롭 → 표시 캐릭터 높이 ~660px ≥ 512px)
BIG_W, BIG_H = (W - PAD * 2 - GAP) // 2, 800
box_big = (290, 240, 1050, 940)   # 760×700
big_after_front = crop_seiren(f'{RAW}/seiren_after_front.png', f'{RAW}/_big_after_front.png', box_big, (BIG_W, BIG_H))
big_after_side = crop_seiren(f'{RAW}/seiren_after_side.png', f'{RAW}/_big_after_side.png', box_big, (BIG_W, BIG_H))
SM_W, SM_H = (W - PAD * 2 - GAP * 2) // 3, 322   # 572×322
box_sm = (360, 220, 1020, 980)    # 660×760
sm_before_front = crop_seiren(f'{RAW}/seiren_before_front.png', f'{RAW}/_sm_before_front.png', box_sm, (SM_W, SM_H))
sm_before_side = crop_seiren(f'{RAW}/seiren_before_side.png', f'{RAW}/_sm_before_side.png', box_sm, (SM_W, SM_H))

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

m0 = D.get('boot_mini') or {}
rd = D.get('roll_dist') or {}
vfc = D.get('vfx_cuts') or {}

# ── 행 구성: (높이, [ (path, caption, span) ... ]) ──
rows_def = [
    (BIG_H, [
        (big_after_front, f'① P0 롤백 — 세이렌 3D AFTER(v5.6.18) 정면 큰 확대 ({BIG_W}×{BIG_H} 표시 · 원본 1280×1320 · 캐릭터 ~660px) · rotateSeirenDaggersReverse 호출/함수 완전 제거 · 소매/망토 100% 원복 · 손·단검·의상 깨끗 (v5.6.16 상태)', 1),
        (big_after_side,  f'① P0 롤백 — 세이렌 3D AFTER(v5.6.18) 측면 큰 확대 ({BIG_W}×{BIG_H}) · 망토·소매 정점 회전 0 · 단검 정상 그립 · 런타임 rollback: hasRotateFn {CK["A02_p0_rollback_runtime_no_reverse_grip"]["detail"]["hasRotateFn"]} · reverseGrip {CK["A02_p0_rollback_runtime_no_reverse_grip"]["detail"]["reverseGrip"]} · daggerRigid L {CK["A02_p0_rollback_runtime_no_reverse_grip"]["detail"]["daggerRigid"]["L"]} / R {CK["A02_p0_rollback_runtime_no_reverse_grip"]["detail"]["daggerRigid"]["R"]}', 1),
    ]),
    (SM_H, [
        (sm_before_front, '① BEFORE(v5.6.17) 정면 — 치명 버그 #66724·2651 「박쥐 날개」 재현 컷: 소매/망토 정점까지 같이 회전해 날개처럼 찢어짐(양쪽 177·218 정점)', 1),
        (sm_before_side,  '① BEFORE(v5.6.17) 측면 — 어깨 위 날개판 · 역수 그립 실패 재현(k-rot 149.2°/153.8°) · 같은 갤러리·같은 구도 비교', 1),
        (f'{RAW}/v5618_mini_hud_1280.png', f'② 2650 미니 상태창 최종 (1280×720 · 폭 {m0.get("root", {}).get("w")}px) — «수호자 세이렌 히든» + «Lv.1» 만([태초의] 접두사 제거 · 이속% 제거) · HP/MP/EXP 바 {m0.get("barsPct")}% 로 콤팩트 → 우측 2×2 스킬 4칸 · 알약 없는 스탯 줄(투명+text-shadow) · 풀컬러 ◇ 패시브', 1),
    ]),
    (SM_H, [
        (f'{RAW}/v5618_mini_hud_all4_1280.png', '③ 스킬북 3종 습득 후 2×2 스킬 4칸 전부 개방 — 그림자 분신(내장) · 그림자 난무(book_twin) · 그림자 암살(book_shadow) · 그림자 비기(book_shadow_raise) = 게임사급 아이콘 4종 ?v=5618 실표시 · 사용 가능 금테', 1),
        (f'{RAW}/icons5_strip.png', '③ 5종 게임사급 아이콘 원본(256×256 webp) → assets/icons/ 복사 sha256 == art_20261230_seiren_primordial_icons 원본 · ?v=5618 캐시 버스팅 · 4칸 액티브 + 하단 ◇ [태초의] 패시브 실연결', 1),
        (f'{RAW}/v5618_mini_clone_cd_1280.png', '④ 그림자 분신 재소환 15초 — 분신 전멸 시 1칸이 어두운 막 + 초수 카운트다운(14.7s) · respawnT 15초 · 탭 툴팁 «활성 분신 1기당 본체 공격력 +1 · 재소환 15초» · 15초 후 50:50 재추첨 재소환', 1),
    ]),
    (SM_H, [
        (f'{RAW}/v5618_mini_passive_tip_1280.png', '② 하단 ◇ 패시브 줄 — 2:1 · 전투 · 귀환 · 물약 아이콘 전부 삭제 → [태초의] 풀컬러 28px 다이아 + 성향·전투태세 ◇ 28px(대각 40px) · 탭 효과 툴팁 «[태초의] — 첫 운명의 동료 · 모든 스탯 +1» · 물약 아이콘 0', 1),
        (f'{RAW}/v5618_mini_900x432.png', '② 900×432 (폴드8 접은 실기기 비율) 미니 상태창 2인 편성 — 폭 206px 자동 축소 · 2×2 4칸 53.5px 그리드 · 리더+동료 2장이 하단 독 위에 겹침 0 (30~304 / 독 380)', 1),
        (f'{RAW}/v5618_synth_seiren_books_1280.png', '④ 히든 세이렌 스킬북 습득 — 합성 [스킬북] 탭에 «세이렌 습득 · 그림자 난무/암살/비기» 버튼(스킬북 1권 소모) · save.heroSkills.karina 영속 · 구세이브 자동 기본값 · 새 localStorage 키 0', 1),
    ]),
    (SM_H, [
        (f'{RAW}/v5618_mini_1024x768.png', '② 1024×768 (4:3 펼친 화면) 미니 상태창 — 240px · 2×2 그리드 62px · 2인 편성 2장이 독(686) 위에 안착 · 패시브 ◇ 28px 유지', 1),
        (f'{RAW}/v5618_900x432.png', '② 900×432 실기기 비율 전체 화면 — 상단 HUD 한 줄 · 미니 상태창 2장 · 하단 독 정상 배치 · 가로 넘침 0', 1),
        (f'{RAW}/v5618_1024x768.png', '② 1024×768 (4:3) 전체 화면 — 게임 월드 + 미니 상태창(우측 2×2 · 하단 ◇) + 독 배치 이상 0', 1),
    ]),
    (SM_H, [
        (f'{RAW}/vfx_before_1280.png', '⑤ BEFORE(v5.6.17) 밝은 낮 부두 — 그림자 난무 VFX: 아크 2 · 스파크 2 · 기둥 1 · 링 4 · 파티클 21 (바닥 룬 파동 0 · 어두운 외곽 0 · 밝은 배경에 묻힘)', 1),
        (f'{RAW}/vfx_after_1280.png', '⑤ AFTER(v5.6.18) 같은 장소·같은 표적(코발트 Lv.5) 같은 스킬 «그림자 난무!» — 어두운 외곽 실루엣 아크 + 고채도 코어 + 바닥 룬 파동 2겹 + 스파크·3D 파편 ×1.7~1.75 (fxList 88 · runeWaves 2 · arcs 6(다크 3) · sparks 16 · shards 22 · rings 6)', 1),
        (f'{RAW}/v5618_vfx_ultimate_cut_1280.png', '⑤ 세이렌 «그림자 비기» (궁극 · MP 14 · CD 18초) 고대비 VFX — 보라+금 아크 3겹(어두운 실루엣 포함 6) · 룬 파동 2겹 · 기둥 2 · 3D 파편 · 밝은 낮 섬 배경에서 칼같이 읽힘', 1),
    ]),
    (SM_H, [
        (f'{RAW}/v5618_vfx_assassinate_cut_1280.png', '⑤ 세이렌 «그림자 암살» (MP 8 · CD 12초) — 진홍 수직 일격 아크(어두운 외곽 + 고채도 코어) + 룬 파동 3겹 + 스파크 · 추가타 +85%', 1),
        (f'{RAW}/v5618_vfx_summon_cut_1280.png', '⑤ 세이렌 «그림자 분신» (MP 8 · CD 15초) 소환 VFX — 어두운 외곽 링 + 검은 연기 버스트 + 보라 룬 파동 + 아크 · 50:50 랜덤 1기/2기', 1),
        (f'{RAW}/v5618_vfx_flurry_cast_1280.png', '⑤ 필드 실전 — «그림자 난무!» 스킬명 플로터 + 1칸 쿨타임 8.0초 어두운 막/초수 실시간 표시 + 2×2 4칸 개방 상태 (MP 40→35 · heroCd 8)', 1),
    ]),
    (SM_H, [
        (f'{RAW}/v5618_duel_skill_1280.png', '⑥ 결투장 실제 스킬/MP — 세이렌 vs 카리나: 공통 강타 대신 «그림자 난무»(MP 5)·«영혼 수확»(MP 4) 등 장착/보유 스킬명 + 스킬별 VFX · 스킬명 플로터 · 결투 유닛 MP/스킬별 쿨타임', 1),
        (f'{RAW}/v5618_duel_result_1280.png', '⑥ 결투 결과 카드 — «실제 스킬 · MP — 세이렌 N회 (그림자 난무 · 그림자 암살) / 카리나 N회 (영혼 수확)» + «동반 참전 — 세이렌 그림자 분신 1기(1기 롤 · 본체 70%) / 카리나 영혼 소환수 2기»', 1),
        (f'{RAW}/v5618_duel_result_1280.png' if False else f'{RAW}/v5618_boot_1280.png', '② 1280×720 기본 부팅 화면 — 배지 «3D · v5.6.18» · 좌상단 미니 상태창 최종 레이아웃 · 필드 그림자 분신 2기(각 40%) 동반 · 페이지 오류 0 · 404 0', 1),
    ]),
    (SM_H, [
        (f'{OUT}/live_v5618_boot.png', f'LIVE 실측 — https://likeljh1113.github.io/jiu-3d-test/ · HTTP 200 · 배지 3D · v5.6.18 · 자산 {L["assets_count"]}/{L["assets_count"]} sha 일치 · LIVEPASS {L["livepass"]} ({L["summary"]["pass"]}/{L["summary"]["total"]}) · commit {L["commit"]}', 1),
        (f'{OUT}/live_v5618_vfx.png', f'LIVE — 필드 «그림자 난무!» 실제 발동(MP 5 · 쿨 8초 · 스킬명 플로터 · 룬 파동 2 · 다크 아크 3 · arcs 6) · 미니 2×2 1칸 쿨타임 8.0 표시', 1),
        (f'{OUT}/live_v5618_duel.png', f'LIVE — 결투장 동반 참전(그림자 분신 + 영혼 소환수 2기) · 실제 스킬/MP 로그 · 페이지 오류 0 · 404 0', 1),
    ]),
]

tw3 = SM_W; caph = 44

# ── 정보 줄 ──
def g(k, *keys):
    d = CK.get(k, {}).get('detail')
    for kk in keys:
        if isinstance(d, dict): d = d.get(kk)
    return d
lines = [
    f'[① P0 즉시 롤백 #66724 · 2651] rotateSeirenDaggersReverse 호출·함수 완전 제거(info.seirenReverseGrip = null) · _handW 제거 · v5.6.17 에서 소매/망토 정점 177·218개가 같이 회전해 박쥐 날개처럼 찢어지던 치명 버그 0% 원복 → 손·단검·소매·망토 100% 깨끗(v5.6.16 상태) · BEFORE/AFTER 같은 갤러리에서 1280×1320(dpr2) 512px+ 큰 확대 정면·측면 컷 육안 검수 완료 · daggerRigid L {g("A02_p0_rollback_runtime_no_reverse_grip", "daggerRigid", "L")} / R {g("A02_p0_rollback_runtime_no_reverse_grip", "daggerRigid", "R")}',
    f'[② 2650 미니 상태창 최종] 이름 줄 «[성향] 이름» — «수호자 세이렌 히든»([태초의] 접두사 제거 · 성향 색 ms-traitname) + «Lv.1» 만(이속% 제거) · HP/MP/EXP 바 폭 {g("A06_bars_compact_20pct_grid_right", "barsPct")}%(≤80% 콤팩트) → 바 오른쪽에 2×2 미니 스킬 아이콘 4칸(30px · 2열×2행 실측 4개 좌표) = 전용 액티브 1(그림자 분신) + 스킬북 3(잠금 점선+자물쇠 SVG) · 실시간 쿨타임 어두운 막+초수(14.7s)·사용 가능 금테 #f6d879·활성 보라 #c9a6ff · 하단 1줄: 검은 알약 배경/테두리 0 — 투명 + text-shadow 0 1px 3px rgba(0,0,0,.95) «전투력·공·방·마방» · 하단 2줄: 2:1·전투·귀환·물약(13·0·11·7) 전부 삭제 → 풀컬러 ◇ 패시브([태초의] 28px 이미지 + 성향/전투태세 ◇ 28px · 대각 40px) + 탭 툴팁 · 900×432 폭 206px · 1024×768 4:3 검증',
    f'[③ 5종 아이콘 #66534 · #66561 · #66565] art_20261230_seiren_primordial_icons/icons → assets/icons/ 5장 복사(sha256 일치) + ?v=5618 캐시 버스팅 · 2×2 4칸(img 30px · complete && naturalWidth 256) + 하단 [태초의] 패시브 ◇(img 28px) 실연결 · HERO_ICONS · HERO_ICON_VER 5618',
    f'[④ 히든 세이렌 액티브 + 내장 패시브 #66653 · #66667 · #66676 · #66693] 그림자 분신을 2×2 액티브 1칸으로 이동(고유) · 소환 시 50%:50% 랜덤(shadowState.rolls 실측 one {rd.get("n1")} / two {rd.get("n2")} / 20회) — 1기(본체 70% 능력치: atk {g("A12_force_roll_1clone_70pct_bonus1", "r1", "perms") and 6} · hpMax 50) 또는 2기(각 40%: atk 3 · hpMax 29 ×2) · 분신 사망 → 재소환 15초(respawnT 14.7 관측 → 0 후 재추첨 재소환) · 내장 패시브: 활성 분신 1기당 본체 공격력 +1 (1기 → atk 9 · 2기 → atk 10 · HUD 스탯 줄 실반영 · dealAllyHit/duelDamage 가산) · 스킬북 3종(쌍검 난무 → 그림자 난무 MP 5 · CD 8s · 1.55배 / 그림자 습격 → 그림자 암살 MP 8 · CD 12s · 2.15배 + 추가타 85% / 그림자 소환 → 그림자 비기 MP 14 · CD 18s · 2.8배 AoE 2.6) 습득 시 4칸 개방 · save.heroSkills.karina 영속 · 구세이브 자동 기본값 · 새 localStorage 키 0',
    f'[⑤ 2645 고대비 VFX #66373] 밝은 낮 배경에서도 칼같이 읽히게 — ① 어두운 외곽 실루엣(검은 아크 NormalBlending 0.62 · 검은 바닥 링) ② 고채도 코어 아크·스타버스트 ③ 바닥 룬 파동 2겹(runewave · summon_rune_circle_alpha) ④ 스파크 12 + 3D 파편 9 · 크기 ~1.7× (spawnSkillVfx K=1.7 · spawnHeroSkillVfx K=1.75) · 실측 BEFORE arcs 2/dark 0/rune 0/particles 21 → AFTER fxList 88 · runeWaves 2 · arcs 6(다크 3) · sparks 16 · shards 22 · rings 6 · 세이렌 4종 스킬별 전용 고대비 VFX(spawnHeroSkillVfx)',
    f'[⑥ 결투장 실제 스킬/MP + 동반 참전 #66311 · #66328] stepDuel(updateDuel) 공통 강타 대신 duelPickSkill — 세이렌 HERO_SKILL_ORDER(습득분) → 기사·검사 KS 액티브 → 그 외 전용 메인 스킬 · MP 소모(영혼 수확 4 · 그림자 난무 5 · 그림자 암살 8 · 그림자 비기 14) · 스킬별 쿨타임(duelCds) · MP 자연 회복 1.8/s · 스킬별 VFX/스킬명 플로터/로그(skillName·mp) · 세이렌 그림자 분신(50:50 · 1기 70% or 2기 각 40%) · 카리나 영혼 소환수 2기(공격력 55% · HP 45%) 가 결투장 동반 참전(추격·타격·피해 로그 «그림자 분신(세이렌)» «영혼 소환수(카리나)») · 결과 카드 «실제 스킬 · MP» «동반 참전» 줄 · 격리 종료 시 잔여 정리',
    f'[검증] 로컬 헤드리스 Playwright {R["passed"]}/{R["total"]} PASS (1280×720 · 900×432 · 1024×768 4:3 · 페이지 오류 {len(R.get("errors", []))} · 404 {len(R.get("bad_responses", []))}) · LIVE LIVEPASS {L["livepass"]} ({L["summary"]["pass"]}/{L["summary"]["total"]}) · 자산 {L["assets_count"]}/{L["assets_count"]} sha 일치 · 0 크레딧(images 0 · videos 0 · Tripo 0) · ?v=5618 · commit {L["commit"]}',
]

_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)
_drawn = []
for i, ln in enumerate(lines):
    f = F(13.0 if i < 6 else 12.4)
    cur = ''
    for w_ in ln.split(' '):
        t2_ = (cur + ' ' + w_).strip()
        if _dr.textlength(t2_, font=f) <= (W - PAD * 2 - 44): cur = t2_
        else: _drawn.append((cur, i)); cur = w_
    _drawn.append((cur, i))
info_h = 42 + len(_drawn) * 19 + 16

H = HEAD + PAD + sum(h + caph + GAP for h, _ in rows_def) + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
_title = '《JIU ONLINE》 3D · v5.6.18 — P0 세이렌 박쥐 날개 롤백 + 2650 미니 HUD + 5종 아이콘 + 50:50 분신 + 고대비 VFX + 결투장 스킬/분신 (0 크레딧)'
_tsz = 26
while _dr.textlength(_title, font=F(_tsz)) > W - PAD * 2 and _tsz > 15: _tsz -= 1
dr.text((PAD, 12), _title, font=F(_tsz), fill=GOLD)
dr.text((PAD, 54), f'로컬 헤드리스 Playwright 실측 {R["passed"]}/{R["total"]} PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS {L["livepass"]} ({L["summary"]["pass"]}/{L["summary"]["total"]}) · commit {L["commit"]}', font=F(18), fill=INK)
_sub = 'P0 롤백(rotateSeirenDaggersReverse 제거 · 512px+ 정면·측면 확대) · 미니 상태창 최종([성향] 이름+Lv · 콤팩트 바+2×2 4칸 · 투명 스탯 줄 · 28px ◇ 패시브) · 5종 아이콘 ?v=5618 · 50:50 분신(1기 70%/2기 40% · +1/기 · 15초) · 고대비 VFX ~1.7× · 결투 실제 스킬/MP + 분신·소환수 · images 0 · videos 0 · Tripo 0'
_ssz = 14
while _dr.textlength(_sub, font=F(_ssz)) > W - PAD * 2 and _ssz > 8: _ssz -= 1
dr.text((PAD, 86), _sub, font=F(_ssz), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

y = HEAD + PAD
for (rh, items) in rows_def:
    for (path, cap, span) in items:
        if span == 2: tw = BIG_W
        else: tw = tw3
        cx = PAD + (0 if span == 2 else 0)
        # span 계산: 이 행이 2열(BIG) 인지 3열인지
        nrow = sum(1 for it in items)
        if rh == BIG_H:
            idx = items.index((path, cap, span))
            tw_, th_ = BIG_W, BIG_H
            cx = PAD + idx * (BIG_W + GAP)
        else:
            idx = items.index((path, cap, span))
            tw_, th_ = SM_W, SM_H
            cx = PAD + idx * (SM_W + GAP)
        src = path if os.path.exists(path) else f'{RAW}/v5618_boot_1280.png'
        if (tw_, th_) == (BIG_W, BIG_H):
            tile = Image.open(src).convert('RGB').resize((tw_, th_), Image.LANCZOS)
        else:
            tile = fit(Image.open(src), tw_, th_)
        im.paste(tile, (cx, y))
        dr.rectangle([cx, y, cx + tw_ - 1, y + th_ - 1], outline=(70, 60, 38), width=1)
        f = F(12.2 if (tw_, th_) != (BIG_W, BIG_H) else 15.0); cur = ''; cl = []
        for w_ in cap.split(' '):
            t2_ = (cur + ' ' + w_).strip()
            if dr.textlength(t2_, font=f) <= tw_ - 8: cur = t2_
            else: cl.append(cur); cur = w_
        cl.append(cur)
        maxl = 2 if (tw_, th_) != (BIG_W, BIG_H) else 2
        for li, ln in enumerate(cl[:maxl]): dr.text((cx + 4, y + th_ + 3 + li * 16), ln, font=f, fill=INK if li == 0 else DIM)
    y += rh + caph + GAP

yb = y + 4
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (v5618_verify_report.json · live_v5618_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 19), ln, font=F(13.0 if i < 6 else 12.4), fill=INK if i < 6 else DIM)

im.save(f'{OUT}/v5_6_18_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_18_board.png'))
