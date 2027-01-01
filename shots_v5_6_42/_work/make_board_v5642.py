#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 보드 — shots_v5_6_42/v5_6_42_board.png"""
from PIL import Image, ImageDraw, ImageFont
import os, json
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
RAW = ROOT + '/shots_v5_6_42/raw'
OUT = ROOT + '/shots_v5_6_42/v5_6_42_board.png'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FB, sz)
BG = (10, 13, 18); GOLD = (242, 206, 110); TXT = (232, 232, 224); DIM = (150, 164, 172); TEAL = (120, 220, 210); RED = (255, 108, 92); LINE = (46, 54, 64)
W = 1600; PAD = 16

SKILLS = [
 ('reverse_slash', '역수 베기', '일반', 'reverse_slash_4x4_sheet.webp', 'icon_reverse.webp'),
 ('venom_fang', '독니 찌르기', '매직', 'venom_fang_4x4_sheet.webp', 'icon_venom.webp'),
 ('backstep_ambush', '배후 습격', '희귀', 'backstep_ambush_4x4_sheet.webp', 'icon_ambush.webp'),
 ('rapid_shot', '속사', '일반', 'rapid_shot_4x4_sheet.webp', 'icon_rapid.webp'),
 ('fire_arrow', '불화살', '매직', 'fire_arrow_4x4_sheet.webp', 'icon_fire_arrow.webp'),
 ('gale_arrow', '강풍 화살', '희귀', 'gale_arrow_4x4_sheet.webp', 'icon_gale.webp'),
 ('arcane_bolt', '비전 탄환', '일반', 'arcane_bolt_4x4_sheet.webp', 'icon_arcane_bolt.webp'),
 ('frost_spike', '얼음 송곳', '매직', 'frost_spike_4x4_sheet.webp', 'icon_frost_spike.webp'),
 ('arcane_burst', '비전 폭발', '희귀', 'arcane_burst_4x4_sheet.webp', 'icon_arcane_burst.webp'),
 ('overhead_cleave', '내려치기', '일반', 'overhead_cleave_4x4_sheet.webp', 'icon_overhead_cleave.webp'),
 ('cross_scratch', '교차 긋기', '일반', 'cross_scratch_4x4_sheet.webp', 'icon_cross_scratch.webp'),
 ('fan_shot', '부채 사격', '일반', 'fan_shot_4x4_sheet.webp', 'icon_fan_shot.webp'),
 ('arcane_pulse', '마력 파장', '일반', 'common_arcane_pulse_sheet_4x4.webp', 'icon_common_arcane_pulse.webp'),
 ('spear_sweep', '수평 휩쓸기', '일반', 'common_spear_sweep_sheet_4x4.webp', 'icon_common_spear_sweep.webp'),
 ('inferno', '인페르노', '전설', 'inferno_4x4_sheet.webp', 'icon_inferno.webp'),
]
GRADE_COL = {'일반': (207, 214, 226), '매직': (111, 208, 255), '희귀': (120, 230, 170), '영웅': (199, 146, 255), '전설': (255, 190, 90)}

def fit(img, w, h):
    img = img.convert('RGB'); r = min(w / img.width, h / img.height)
    return img.resize((max(1, int(img.width * r)), max(1, int(img.height * r))), Image.LANCZOS)

def wrap(d, text, font, maxw):
    out, cur = [], ''
    for ch in text:
        if ch == '\n': out.append(cur); cur = ''; continue
        if d.textlength(cur + ch, font=font) > maxw: out.append(cur); cur = ch
        else: cur += ch
    out.append(cur); return out

# ── 레이아웃 계산 ────────────────────────────────────────────────
headH = 112
secH = 34
# ① 아이콘 5열×3행
cols_i = 5; cw_i = (W - PAD * (cols_i + 1)) // cols_i; ch_i = 104
icoH = 3 * ch_i + 8
# ② 플립북 5열×3행
cols_s = 5; cw_s = (W - PAD * (cols_s + 1)) // cols_s; ch_s = cw_s + 44
flipH = 3 * ch_s + 8
# ③ 인게임 5열×2행
cols_g = 5; cw_g = (W - PAD * (cols_g + 1)) // cols_g; ih_g = int(cw_g * 9 / 16); ch_g = ih_g + 70
gameH = 2 * ch_g + 8
# ④ P0 4열×1행
cols_p = 4; cw_p = (W - PAD * (cols_p + 1)) // cols_p; ih_p = int(cw_p * 9 / 16); ch_p = ih_p + 70
p0H = ch_p + 8

notes = [
 '▶ v5.6.42 필수 반영: ①신규 스킬 15종(직업별 9 + 일반 추가 5 + 전설 인페르노) 4×4 손그림 플립북·아이콘·V5631_SKILLS/V5630_ART 등록 ②5등급 스킬북 리니지W 사냥 드랍 계단 실배선(killEnemy) + 시뮬 10,000×8시나리오·실킬 13프로브 PASS ③여정 휠 40줄(여정 25 + 아지트 반응 15 → 58선·45줄) 스포일러 잠금 유지 ④화룡 GLB + B안(×2.2) 마그마 자체 발광 셰이더 등록 ⑤ASSET_VER 5642 · 제목/배지 v5.6.42.',
 '▶ 추가 지시 반영: #84288 미니맵·[지도] NPC 좌표 마커(물약 레드/핑크 · 스킬북 스카이블루 · 주문서·무기 골드 · 탭 툴팁 · [지도] 이름 라벨 핀 겹침 0) · #84320·#84334 원정 모달 상단 출격 바(원탭 자동 선택 + 미니 칩 + [원정 보내기 (N/3)] + 88명 명단 기본 접힘 [명단 보기 (88명) ▾]) · #84354 여정 휠 카테고리 무테 엠블럼 webp 4종.',
 '▶ P0 핫픽스: #84521 여정 "싸우면서 가기" — 도착지가 마을 안전구역 모서리(몹 0 · AUTO 정지)였던 원인 실측 → 도착 목표를 구역 안 캠프 슬롯 2.6wu 앞(안전구역 밖)으로, 도착 시 AUTO ON 복귀 + 주변 슬롯 즉시 리스폰 보장(forced 4) + 주기 재보장. 부두 초원·서부 해안가 실측: 도착 → 조우 → 타겟 → 공격 → 처치 2킬 PASS(콘솔 0 · 404 0).',
 '▶ #84538 캠프 스폰 평지화: walk=255 · shade=0 · 충돌 0 · 안전구역/포탈/덱 제외 nav 셀에서만 최원점 샘플링 → 섬 전 12구역 캠프·슬롯 100% 평지 · 구역별 최소 5~8슬롯(서부 해안가 3→8 · z 98~162 분산) · 리스폰·스폰 좌표 평지 클램핑(비평지 소환 → 0.2wu 보정 실측).',
 '▶ 검증(Playwright 로컬): verify_local 51/51 PASS · NPC/원정 16/16 PASS · P0 audit 6/6 · pier 6/6 · west 8/8 PASS · 콘솔 오류 0 · 404 0. 화룡 로드 OK · B안 발광 재질 1 · 라이브 https://likeljh1113.github.io/jiu-3d-test/ 재실측.',
]
_d = ImageDraw.Draw(Image.new('RGB', (W, 10)))
noteLines = []
for t in notes: noteLines += wrap(_d, t, F(15), W - 2 * PAD)
noteH = len(noteLines) * 23 + 20
totalH = headH + secH + icoH + secH + flipH + secH + gameH + secH + p0H + noteH + PAD + 4
im = Image.new('RGB', (W, totalH), BG); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 6], fill=GOLD)
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.42 — 스킬 15종 · 5등급 스킬북 드랍 · 여정 40줄 · 화룡 · NPC 마커 · 원정 간소화 · P0 핫픽스', font=F(27), fill=GOLD)
d.text((PAD, 52), '0 크레딧 · images 0 · Tripo 0 · 기준 6dfb8b1(v5.6.41) → origin/gh-pages · 1280×720 Playwright 실측 · 이모지 신규 0 · 단색/골드 SVG · 세이브 키 파괴 0', font=F(15), fill=TXT)
d.text((PAD, 76), '검증 API: window.__JIU3D__.v5642 (dropTable · simulate · probeKill · skills · castSkill · journey · fireDragon · npcs · exped · arrival · zoneAudit)', font=F(14), fill=DIM)

y = headH
def sec(label):
    global y
    d.rectangle([PAD, y + 6, W - PAD, y + 7], fill=LINE)
    d.text((PAD, y + 10), label, font=F(18), fill=TEAL)
    y += secH

# ① 아이콘
sec('① 신규 스킬 15종 — 아이콘 256×256 webp (직업별 9종 + 일반 추가 5종 + 전설 「인페르노」)')
for i, (sid, nm, gr, sheet, ic) in enumerate(SKILLS):
    r, k = divmod(i, cols_i)
    x = PAD + k * (cw_i + PAD); yy = y + r * ch_i
    d.rectangle([x, yy, x + cw_i, yy + ch_i - 6], outline=LINE)
    p = ROOT + '/assets/icons/' + ic
    if os.path.exists(p):
        ic_img = Image.open(p).convert('RGBA').resize((78, 78), Image.LANCZOS)
        im.paste(ic_img, (x + 8, yy + 9), ic_img)
    d.text((x + 94, yy + 16), nm, font=F(19), fill=TXT)
    d.text((x + 94, yy + 44), gr + ' · ' + sid, font=F(13), fill=GRADE_COL.get(gr, TXT))
    d.text((x + 94, yy + 66), 'bookId book_s_' + sid, font=F(11), fill=DIM)
y += icoH

# ② 플립북 시트
sec('② 4×4 손그림 플립북 15종 (1024×1024 webp · 16프레임 · castSkill flip 로드 15/15 PASS)')
for i, (sid, nm, gr, sheet, ic) in enumerate(SKILLS):
    r, k = divmod(i, cols_s)
    x = PAD + k * (cw_s + PAD); yy = y + r * ch_s
    d.rectangle([x, yy, x + cw_s, yy + ch_s - 6], outline=LINE)
    p = ROOT + '/assets/vfx/' + sheet
    if os.path.exists(p):
        sh = Image.open(p).convert('RGB').resize((cw_s, cw_s), Image.LANCZOS)
        im.paste(sh, (x, yy))
    d.text((x + 6, yy + cw_s + 6), nm + ' — ' + gr, font=F(15), fill=GRADE_COL.get(gr, TXT))
    d.text((x + 6, yy + cw_s + 26), sheet, font=F(10), fill=DIM)
y += flipH

# ③ 인게임
sec('③ 인게임 실측 (1280×720) — 화룡 + B안 발광 · 인페르노 · 독니 찌르기 · 스킬북 드랍 토스트 · 여정 휠 webp 아이콘 / NPC · 원정')
G1 = [
 ('s_dragon.png', '[화룡] Lv.60 · h35_opt GLB · B안(×2.2) 마그마 자체 발광', 'MODELS/MODEL_KEYS/RIGGED_KEYS 등록 · 차기 화산 맵 대기'),
 ('inf_probe.png', '[전설] 인페르노 — 4×4 플립북 f10 정점 (2.60wu)', '전설 풀 10권 · book_s_inferno · 상점 카탈로그 노출'),
 ('fx_probe.png', '[매직] 독니 찌르기 — 4×4 플립북 실시전', 'V5631_SKILLS · V5630_ART · 아이콘 200 OK'),
 ('s_drop_boss.png', '[드랍] 보스 확정 3등급 스킬북 토스트 (forceRnd 0)', '매직 「강철 소용돌이」 · 영웅 「심판의 낙하」 · 전설 「운명 절단」'),
 ('s_rumor_wheel.png', '[여정 휠] 카테고리 무테 엠블럼 webp 4종 (#84354)', 'hunt · boss · dungeon · npc 256×256 RGBA · 글로우 유지'),
 ('s_npc_minimap_tip.png', '[NPC] 미니맵 NPC 점 4명(태초 마을) + 탭 툴팁 (#84288)', '물약 레드/핑크 · 스킬북 스카이블루 · 주문서/무기 골드'),
 ('s_npc_worldmap.png', '[지도] 현재 맵 NPC 패널 — 이름 라벨 핀 겹침 0', '캔버스 평면도 + 핀 4 · 핀 클릭 툴팁 · 디오라마 유지'),
 ('s_exped_collapsed.png', '[원정] 상단 출격 바 · 88명 명단 기본 접힘 (#84320·#84334)', '원정 보내기 (0/3) 비활성 · 명단 보기 (88명) ▾'),
 ('s_exped_selected.png', '[원정] 원탭 자동 선택 → 미니 칩 3명 · 원정 보내기 (3/3)', '스크롤 0px · 전투력순/등급순 · 칩 클릭 해제'),
 ('s_exped_expanded.png', '[원정] 명단 펼침 — 88명 칩 · 명단 접기 ▴', '접으면 즉시 숨김(선택 유지) · 상단 [원정 보내기] 즉시 출발'),
]
def put_label(x, yy_base, w, l1, l2, f1=13, f2=11, lh1=17, lh2=15):
    lines = wrap(d, l1, F(f1), w - 6)[:2]
    t = yy_base
    for ln in lines:
        d.text((x + 4, t), ln, font=F(f1), fill=TXT); t += lh1
    lines2 = wrap(d, l2, F(f2), w - 6)[:2]
    for ln in lines2:
        d.text((x + 4, t), ln, font=F(f2), fill=DIM); t += lh2

for i, (fn, l1, l2) in enumerate(G1):
    r, k = divmod(i, cols_g)
    x = PAD + k * (cw_g + PAD); yy = y + r * ch_g
    d.rectangle([x, yy, x + cw_g, yy + ih_g], outline=LINE)
    p = RAW + '/' + fn
    if os.path.exists(p):
        f = fit(Image.open(p), cw_g, ih_g)
        im.paste(f, (x + (cw_g - f.width) // 2, yy + (ih_g - f.height) // 2))
    else:
        d.text((x + 10, yy + 10), 'MISSING ' + fn, font=F(15), fill=RED)
    put_label(x, yy + ih_g + 4, cw_g, l1, l2)
y += gameH

# ④ P0
sec('④ P0 핫픽스 (#84521 · #84538) — 여정 "싸우면서 가기" 도착 = 캠프 2.6wu 앞(안전구역 밖) → AUTO ON · 즉시 조우 · 공격 · 처치 / 캠프 평지 스폰')
P0 = [
 ('p0_pier_arrive.png', '[#84521] 부두 초원 도착 직후 — 안전구역 밖 · AUTO ON', 'arrival assure forced 4 · nearN 0 → 즉시 리스폰'),
 ('p0_pier_fight.png', '[#84521] 부두 초원 — 조우 · 타겟 · 공격 · 처치 2킬 PASS', '도착 (-22.98,127.89) · safeZone false · 콘솔 0'),
 ('p0_west_arrive.png', '[#84521·#84538] 서부 해안가 도착 직후 — 캠프 2.6wu 앞', '서부 해안가 캠프 5곳 · 슬롯 8 (3→8) · z 98~162 분산'),
 ('p0_west_fight.png', '[#84521·#84538] 서부 해안가 — 도착 후 조우·타겟·공격 PASS', '전 구역 캠프·슬롯 100% 평지 · 비평지 소환 0.2wu 클램핑'),
]
for i, (fn, l1, l2) in enumerate(P0):
    x = PAD + i * (cw_p + PAD); yy = y
    d.rectangle([x, yy, x + cw_p, yy + ih_p], outline=LINE)
    p = RAW + '/' + fn
    if os.path.exists(p):
        f = fit(Image.open(p), cw_p, ih_p)
        im.paste(f, (x + (cw_p - f.width) // 2, yy + (ih_p - f.height) // 2))
    else:
        d.text((x + 10, yy + 10), 'MISSING ' + fn, font=F(15), fill=RED)
    put_label(x, yy + ih_p + 4, cw_p, l1, l2, 14, 12)
y += p0H

for ln in noteLines:
    d.text((PAD, y), ln, font=F(15), fill=DIM); y += 23

im.save(OUT); print('saved', OUT, im.size)
