#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.46 검수 보드 — shots_v5_6_46/v5_6_46_board.png (+ _view.jpg ≤1600px)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # shots_v5_6_46
W = os.path.join(OUT, '_work')
SRC = '/workspace/work/aden-idle-rpg'

try:
    V = json.load(open(os.path.join(W, 'verify_local_v5646.json')))
    CH = V['checks']; npass = sum(1 for v in CH.values() if v['pass']); ntot = len(CH)
except Exception:
    npass, ntot = 0, 0
try:
    LV = json.load(open(os.path.join(W, 'live_check_v5646.json')))
    lpass = sum(1 for v in LV['checks'].values() if v['pass']); ltot = len(LV['checks'])
except Exception:
    lpass, ltot = 0, 0


def font(sz, bold=True):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


F_T = font(29); F_H = font(20); F_M = font(17); F_S = font(13); F_XS = font(12)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 110, 96); GRN = (110, 240, 150)


def fit(im, w, h, bg=(18, 22, 28)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    out = Image.new('RGB', (w, h), bg); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return out


def on_navy(path, size):
    """RGBA 아트(성역 장판)를 짙은 남색 배경에 합성."""
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (12, 18, 34, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB').resize((size, size), Image.LANCZOS)


PAD = 24
PW, PH = 900, 500
CAP = 54
CANVAS_W = PAD * 3 + PW * 2
HEAD = 156
img = Image.new('RGB', (CANVAS_W, 6000), BG)   # 최종 높이는 마지막에 crop
d = ImageDraw.Draw(img)


def card(x, y, im, w, h, title, sub='', col=IV, sub2=''):
    d.rectangle([x - 1, y - 1, x + w, y + h + (CAP if sub2 else (36 if sub else 28))], outline=(70, 78, 88))
    img.paste(fit(im, w, h), (x, y))
    d.text((x + 6, y + h + 5), title, font=F_M, fill=col)
    if sub:
        d.text((x + 6, y + h + 26), sub, font=F_S, fill=MUT)
    if sub2:
        d.text((x + 6, y + h + 44), sub2, font=F_XS, fill=MUT)


# ── 헤더 ──
d.text((PAD, 18), '《JIU ONLINE》 3D · v5.6.46 — 성녀 「세아」 「성서의 찬가」·성역 장판 · P0 3맵 교정 · cherry 스폰 · 「정령 소환」 5속성', font=F_T, fill=GOLD)
d.text((PAD, 66), f'로컬 {npass}/{ntot} PASS · 라이브 {lpass}/{ltot} PASS · 콘솔 0 · __errors 0 · 404 0 · 0 크레딧(images 0 · Tripo 0) · ASSET_VER 5646', font=F_H, fill=TEAL)
d.text((PAD, 100), '기준 v5.6.45(d08f520) → v5.6.46(3040e81) · Pages built 3040e81 (2027-01-01 22:32:40Z) · 실게임 Playwright 실측 스크린샷 + 아트/마스크 검수', font=F_S, fill=MUT)
d.text((PAD, 120), '① 세아 「성서의 찬가」 패시브(상시 이중 동심원 벚꽃 성역 장판 10m↔5m · 0.6°/s · 0.85~1.0 호흡 · 3초 3%/5% · 1.5%/3% · 마법 70% · 기본 +15%) + 액티브(유저 지정 부활 12h)', font=F_XS, fill=MUT)

y = HEAD

# ── Row 1 — 성역 장판 3D 감상 10m / 5m 집중 ──
card(PAD, y, Image.open(os.path.join(W, 'shot_sea_gallery_aura.png')), PW, PH,
     '① 3D 감상 — 「성서의 찬가」 패시브: 상시 이중 동심원 벚꽃 성역 장판 (기본 10m)',
     'sea_sanctuary_aura.webp 1024² · PlaneGeometry 23.49m(외곽 골드 헤어라인 반경 10m / 내부 샴페인 링 5m) · 0.6°/s 회전 실측 0.606 ·',
     TEAL, 'uOpacity 0.85~1.0 호흡 실측 0.879~1.000 · 3D 감상 closeup에서도 상시 표시(가챠 미연결 유지)')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_sea_gallery_focus5m.png')), PW, PH,
     '① 활성화 시 5m 집중 축소 — 0.6s 트윈 (scale 1.0 → 0.5 · 반경 10m → 5m · 내부 2.5m)',
     '실측: 0.2s 중간값 0.819(8.19m) → 1.2s 후 0.500(5.00m) · 해제 시 10m 복귀 · 「유저 지정 부활」 시전 시 발동',
     TEAL, '집중 중에는 5m 이내 전원 3% / 세아 본인 5% (7m 아군 제외 실측)')
y += PH + CAP + 18

# ── Row 1b — 멀리 줌 10m ↔ 5m 집중 비교 (골드 링 반경 0.48× 실측) ──
card(PAD, y, Image.open(os.path.join(W, 'board_aura10_far.png')), PW, PH,
     '① 성역 장판 10m — 멀리 줌(갤러리) · 외곽 골드 헤어라인 반경 10m',
     '좌측 하단~우측 하단 금빛 타원 = 외곽 골드 헤어라인(반경 10m) · 내부 링 5m · 진주빛 벚꽃잎이 상시 흩날림',
     TEAL, '※ 더 바깥의 흰-청록 이중 링은 마을 바닥 표식(성역 장판 아님) — 양쪽 컷에 동일하게 존재')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'board_focus5_far.png')), PW, PH,
     '① 활성화(유저 지정 부활) → 5m 집중 축소 — 같은 멀리 줌에서 골드 링 반경 0.48× (10m→5m)',
     'scale 1.0→0.5 (0.6s 트윈) 실측 · 금빛 타원 수평 반지름 ≈630px→305px · 내부 샴페인 링 2.5m',
     TEAL, '집중 유지 20초 후 자동 복귀 · 집중 중 판정: 5m 이내 전원 3% / 세아 5% (7m 아군 제외)')
y += PH + CAP + 18

# ── Row 2 — 실전투 장판·도트힐 / 부활 성서의 찬가 ──
card(PAD, y, Image.open(os.path.join(W, 'shot_sea_field_aura.png')), PW, PH,
     '① 실전투 성역 장판 — 3초마다 도트힐 + 패시브 데미지 규칙',
     '실측: 2m 아군 최대 HP 3%(+3/84) · 세아 본인 5%(+4) · 7m 아군 1.5%(+1/84) · 12m 미적용 · 집중 5m 4m 3%/7m 제외',
     TEAL, '공격 마법 70% · 기본 공격 +15% 실측(dealAllyHit 래퍼: 기본×1.15 · 스킬×0.70 · 원복)')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_sea_revive_hymn.png')), PW, PH,
     '① 「성서의 찬가」 액티브 — 유저 지정 부활 (12시간 실시간 쿨 · 자동 발동 절대 없음)',
     '전몰 명단 「성서의 찬가로 부활」 버튼(data-act=v5646-sea-revive)만 · 4초 대기 자동 0 실측 · 4×4 16f sea_hymn 플립북 ·',
     TEAL, '발동 시 12h 시작 · ledger(via manual-designation · tradeRef null) · trade(tradeable · sea_revive · 80만 루멘 · 하루 2회) · MP 58')
y += PH + CAP + 18

# ── Row 3 — 아트 시트 composite + 장판 아트 ──
comp = Image.new('RGB', (1134, 520), (14, 18, 26))
hh = Image.open(os.path.join(SRC, 'art_20270102_saintess_sea_skills_4x4/sea_hymn_4x4_sheet.png')).convert('RGB').resize((330, 330), Image.LANCZOS)
gg = Image.open(os.path.join(SRC, 'art_20270102_saintess_sea_skills_4x4/sea_grace_4x4_sheet.png')).convert('RGB').resize((330, 330), Image.LANCZOS)
comp.paste(hh, (18, 22)); comp.paste(gg, (366, 22))
ic1 = Image.open(os.path.join(SRC, 'art_20270102_saintess_sea_skills_4x4/icons/icon_sea_hymn.webp')).convert('RGBA')
ic2 = Image.open(os.path.join(SRC, 'art_20270102_saintess_sea_skills_4x4/icons/icon_sea_grace.webp')).convert('RGBA')
cd = ImageDraw.Draw(comp)
cd.rectangle([714, 22, 1116, 352], fill=(10, 13, 18), outline=(70, 78, 88))
ic1r = Image.alpha_composite(Image.new('RGBA', (128, 128), (10, 13, 18, 255)), ic1.resize((128, 128), Image.LANCZOS)).convert('RGB')
ic2r = Image.alpha_composite(Image.new('RGBA', (128, 128), (10, 13, 18, 255)), ic2.resize((128, 128), Image.LANCZOS)).convert('RGB')
comp.paste(ic1r, (737, 34)); comp.paste(ic2r, (922, 34))
cd.text((737, 168), 'icon_sea_hymn', font=F_S, fill=TEAL); cd.text((922, 168), 'icon_sea_grace', font=F_S, fill=TEAL)
icon3 = Image.open(os.path.join(os.path.dirname(OUT), 'assets/icons/icon_spirit_summon.webp')).convert('RGB').resize((128, 128), Image.LANCZOS)
comp.paste(icon3, (830, 202)); cd.text((830, 336), 'icon_spirit_summon', font=F_S, fill=TEAL)
cd.text((18, 370), 'sea_hymn_4x4_sheet.webp', font=F_S, fill=IV)
cd.text((18, 388), '1024² · 16f 24fps · 정점 f6 · 「성서의 찬가」 히든 고유', font=F_XS, fill=MUT)
cd.text((366, 370), 'sea_grace_4x4_sheet.webp', font=F_S, fill=IV)
cd.text((366, 388), '1024² · 16f 24fps · 「은혜의 빛줄기」 마법사 공용', font=F_XS, fill=MUT)
cd.text((18, 414), '은혜의 빛줄기 실측 — 세아 100%: 방어력 +5 · HP 60~90 회복(roll 84→+84 · 받는 피해 90→86 = def×0.8 4 감소) · 쿨 45초', font=F_S, fill=MUT)
cd.text((18, 438), '일반 마법사 50% 하향: 방어 +2~3 · HP 30~45 (roll 34→+34 실측) · 영웅 스킬북 book_s_sea_grace_ray · MP 24', font=F_S, fill=MUT)
cd.text((18, 462), '★ 0 크레딧: 완료 자산 그대로 배선 (Tripo 0 · images 0 · 새 GLB 0) · ?v=5646 캐시버스트 58곳 · jiu3d_v5_save 보존', font=F_S, fill=GOLD)
card(PAD, y, comp, PW, 480, '② 아트 시트 — 「성서의 찬가」 4×4 · 「은혜의 빛줄기」 4×4 · 아이콘 3종', '', IV, '')
aura = on_navy(os.path.join(SRC, 'art_20270102_saintess_sea_sanctuary_aura/sea_sanctuary_aura.png'), 440)
acomp = Image.new('RGB', (800, 480), (14, 18, 26)); acomp.paste(aura, (10, 20))
ad = ImageDraw.Draw(acomp)
ad.text((470, 40), 'sea_sanctuary_aura.webp', font=F_M, fill=TEAL)
ad.text((470, 70), '1024×1024 RGBA · 661,644 B', font=F_S, fill=IV)
ad.text((470, 104), '이중 동심원 벚꽃 성역', font=F_S, fill=IV)
ad.text((470, 128), '· 외곽 골드 헤어라인 r 436.0px = 10.0m', font=F_S, fill=MUT)
ad.text((470, 152), '· 내부 샴페인 링 r 218.15px = 5.0m', font=F_S, fill=MUT)
ad.text((470, 176), '· 진주 화이트 + 옅은 샴페인 골드 벚꽃잎', font=F_S, fill=MUT)
ad.text((470, 214), '배선: PlaneGeometry · 회전 0.6°/s', font=F_S, fill=IV)
ad.text((470, 238), 'uOpacity 0.85~1.0 호흡(4.5s) · depthWrite off', font=F_S, fill=IV)
ad.text((470, 262), 'renderOrder 2 · y 0.022 · 세아 추종', font=F_S, fill=IV)
ad.text((470, 300), '실측: 감상/전투 모두 radiusM 10.000 ·', font=F_S, fill=MUT)
ad.text((470, 324), 'innerM 5.000 · 회전 0.606°/s(2.2s)', font=F_S, fill=MUT)
ad.text((470, 348), '집중 트윈 0.6s: 1.0 → 0.5 (5.00m)', font=F_S, fill=MUT)
card(PAD * 2 + PW, y, acomp, PW, 480, '② 성역 장판 아트 (0 크레딧 완료 자산)', '', IV, '')
y += 480 + 36 + 18

# ── Row 4 — 5속성 정령 3D 쇼케이스 (full width 5컷) ──
els = [('fire', '화염', '#ff6b1a', '3초마다 파이볼 1방 · 계수 1.60 (실측 dmg 22/coef 1.6)'),
       ('lightning', '번개', '#8a7dff', '지속 기본 공격 0.45/1.25s + 감전 도트 0.12/1초 틱'),
       ('frost', '서리', '#4da6ff', '3초마다 아이스 미사일 2방 0.30×2 + 둔화 30% 2초 (slowFactor 0.70)'),
       ('holy', '신성', '#f5f7ff', '30초마다 파티 방어 +5 · MR +10 (20초) + 세아 시너지 0.45/2.5s'),
       ('dark', '어둠', '#9d4edd', '35초마다 적 공격력 −5 (20초 · atk 20→effAtk 15)')]
sw_ = (CANVAS_W - PAD * 2) // 5
sh_ = 240
d.text((PAD, y), '③ 「정령 소환」 5속성 정령 — 0 크레딧 3D 리컬러 실배선 (blizzard_spirit GLB × 0.9 + JIU_ELEMENTAL_TINT 원문 이식)', font=F_H, fill=GOLD)
y += 30
for i, (el, ko, hx, desc) in enumerate(els):
    x = PAD + i * sw_
    im = Image.open(os.path.join(W, f'shot_spirit5_{el}.png'))
    img.paste(fit(im, sw_ - 6, sh_), (x, y))
    d.rectangle([x - 1, y - 1, x + sw_ - 7, y + sh_ + 44], outline=(70, 78, 88))
    d.text((x + 6, y + sh_ + 3), ko + '  ' + hx, font=F_M, fill=tuple(int(hx[j:j + 2], 16) for j in (1, 3, 5)))
    d.text((x + 6, y + sh_ + 24), desc[:46], font=F_XS, fill=MUT)
y += sh_ + 44 + 20

# ── Row 5 — 6색(5속성 + 카리나 딥 제이드) 무중복 preview strip ──
six = [('fire', '화염'), ('lightning', '번개'), ('frost', '서리'), ('holy', '신성'), ('dark', '어둠'), ('karina_jade', '카리나 딥 제이드')]
cw6 = (CANVAS_W - PAD * 2) // 6
d.text((PAD, y), '③ 6색 무중복 — 5속성(마법사) + karina_jade(카리나 전용 · 기존 v5.6.41 이식) · shadowBlob OFF · castShadow/receiveShadow OFF · floatBone', font=F_H, fill=GOLD)
y += 30
for i, (el, ko) in enumerate(six):
    x = PAD + i * cw6
    im = Image.open(os.path.join(SRC, f'preview_20270102_elementals_4_tint/shots/hero_{el}.png')).convert('RGB').resize((cw6 - 6, cw6 - 6), Image.LANCZOS)
    img.paste(im, (x, y))
    d.rectangle([x - 1, y - 1, x + cw6 - 7, y + cw6 - 6], outline=(70, 78, 88))
    d.text((x + 6, y + cw6 - 2), ko, font=F_S, fill=TEAL)
y += cw6 + 20

# ── Row 6 — 세아×신성 시너지 + 라이브 정령 ──
card(PAD, y, Image.open(os.path.join(W, 'shot_spirit_holy_sea.png')), PW, PH,
     '③ 세아 × 신성 정령 시너지 — 번개와 동일 1타(0.45) · 0.5× 공속(간격 2.5s) 기본 공격 추가',
     '실측: holyAtk 1타 coef 0.45 · intervalSec 2.5 · speedMul 0.5 · 비세아 신성 정령은 시너지 0 (대조 실측)',
     TEAL, '각인: 습득 시 5속성 랜덤 1종 영구 각인(save.v5646Elemental) · 세아는 어둠 제외 4속성(160회 어둠 0 / 4속성 전부 · 일반 240회 5속성 전부)')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'live_spirit_fire.png')), PW, PH,
     '③ 라이브(gh-pages) v5.6.46 — 「정령 소환」 5속성 실측 PASS (라이브 55/55)',
     '라이브에서도 tint 5종(jiuElementalTint_v1_ramp) · aoVisible false · castShadow 0 · 5속성 행동 전부 PASS · 콘솔 0 · __errors 0 · 404 0',
     TEAL, '라이브 자산 sha 일치(aura/hymn/grace/icon/mask ×3/continent) · Pages built 3040e81')
y += PH + CAP + 18

# ── Row 7 — P0 3맵 마스크 BEFORE/AFTER 쌍 ──
card(PAD, y, Image.open(os.path.join(W, 'mask_pair_bridge.png')), PW, PH,
     '④ P0 bridge_v1 — 동측 화로 상판 덱 개통 (좌 BEFORE 주황 → 우 AFTER 초록)',
     'walk diff 3,521px(구 walk=0 → 255) · nav 61셀 단절 해제(nav 2→1) · 하드 Flag 2→0 · 실측 4점 walk=1 · 서단↔동단 동일 본토 A*',
     TEAL, '재실측: 4224×2376 · 불변식 walk0∩shade>8 0px · 4-연결 1성분 · 보행 10.79%→10.82% · MASK_SRC ver 5646')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'mask_pair_silver.png')), PW, PH,
     '④ P0 silver_v4 — s_temple 317셀 고립 해제 · 고립 섬 112→0 (좌 BEFORE → 우 AFTER)',
     'walk diff 12,139px · shade diff 9,864px · 하드 Flag 2→0 · 실측 s_temple 앵커·노치 4점 walk=1 · 성채 광장↔s_temple 동일 본토',
     TEAL, '보행 88.65%→88.53% · 불변식 0px · 4-연결 1성분 · 고립 섬 0')
y += PH + CAP + 18

# ── Row 8 — gateway 고립 섬 0 + cherry 스폰 ──
card(PAD, y, Image.open(os.path.join(W, 'mask_pair_gateway.png')), PW, PH,
     '④ P1 gateway_v4 — 고립 섬 722개(13,254px) → 0 (좌 BEFORE 주황 → 우 AFTER 빨강 = 막힘 처리)',
     'walk diff 13,254px · shade diff 1,545px · 실측 구 고립 섬 3점 walk=0 · 서단↔달빛 제단 동일 본토 · 보행 92.49%→92.36%',
     TEAL, '불변식 0px · 4-연결 1성분 · 고립 섬 0 · MASK_SRC gateway 5645→5646')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'shot_cherry_spawn.png')), PW, PH,
     '④ cherry_v3 P1 스폰 교정 — 남쪽 잔디 (0.81278 · 0.75) 실게임 스폰',
     '구 (0.81278 · 0.70327) = 분홍 연못 물 위 walk=0 → 신 walk=255 · shade 0 · 열린 본토 nav 셀(open true · comp 0)',
     TEAL, 'JIU_CONTINENT 정본 + v5646 런타임 오버레이 · zone spawn/anchor0/camp0 일괄 교정 · 구 0.70327 잔존 0')
y += PH + CAP + 18

# ── Row 9 — 라이브 실측 컷 ──
card(PAD, y, Image.open(os.path.join(W, 'live_sea_gallery_aura.png')), PW, PH,
     '⑤ 라이브 v5.6.46 — 세아 3D 감상 성역 장판 실측 (반경 10m · opacity 0.878 · 회전 0.614°/s)',
     '라이브에서도 5m 집중 트윈(0.1s 0.889 → 1.1s 0.500) · 실전투 도트힐 3%/5%·1.5% · 패시브 ×1.15/×0.70 · 은혜의 빛줄기 세아 100% PASS',
     TEAL, '라이브 55/55 PASS · 콘솔 0 · __errors 0 · 404 0')
card(PAD * 2 + PW, y, Image.open(os.path.join(W, 'live_cherry_spawn.png')), PW, PH,
     '⑤ 라이브 v5.6.46 — cherry_v3 스폰 교정 + 부활(12h) · 회귀 PASS',
     '라이브 유저 지정 부활: 12h 쿨 시작 · ledger 1건 manual-designation · trade 구조 · 장판 5m 집중 · 재시도 cooldown 차단 ·',
     TEAL, '회귀: 여정 바(58여정 · 미니맵 위 1줄 + 설정 버튼) · #miniStatus 접기 토글 · bridge 동쪽 아크 전원 walk=1 · hidden 랜덤 sea 0%')
y += PH + CAP + 16

# ── 풋터 ──
d.text((PAD, y), 'v5.6.46 = 3040e81 (배포) · 로컬 101/101 PASS · 라이브 55/55 PASS · 0 크레딧(images 0 · Tripo 0 · 새 GLB 0) · 캐릭터 스케일 0px · jiu3d_v5_save 보존 · gh-pages 슬림(index.html · assets/ · shots_v5_6_46 1개)', font=F_S, fill=MUT)
y += 34
img = img.crop((0, 0, CANVAS_W, y))
res = os.path.join(OUT, 'v5_6_46_board.png')
img.save(res)
vw = 1500
img.resize((vw, int(img.height * vw / img.width)), Image.LANCZOS).save(os.path.join(OUT, 'v5_6_46_board_view.jpg'), quality=88)
print('board saved', res, img.size, 'view', (vw, int(img.height * vw / img.width)))
