#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 보드 — shots_v5_6_39/v5_6_39_board.png"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_39'
RAW = f'{OUT}/raw'; RAWL = f'{OUT}/raw_live'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
W = 2400; TW, TH = 760, 428; GAP = 16; COLS = 3
BG = (13, 15, 20); CARD = (20, 23, 30); LINE = (52, 58, 72); GOLD = (240, 206, 122); TEAL = (110, 235, 215); TXT = (226, 232, 240); SUB = (158, 170, 188); VIOLET = (186, 150, 255); RED = (232, 120, 110)
F = lambda s: ImageFont.truetype(FONT, s)

rep = json.load(open(f'{OUT}/verify_v5639_report.json'))
fin = json.load(open(f'{OUT}/final_check_v5639.json'))
whl = json.load(open(f'{OUT}/verify_v5639_wheels.json'))
wht = json.load(open(f'{OUT}/verify_v5639_wheels_touch.json'))
lva = json.load(open(f'{OUT}/live_v5639_a_report.json'))
lvb = json.load(open(f'{OUT}/live_v5639_b_report.json'))

def fit(im, tw, th, mode='cover'):
    im = im.convert('RGB'); w, h = im.size
    if mode == 'cover':
        r = max(tw / w, th / h); nw, nh = int(w * r + .5), int(h * r + .5)
        im2 = im.resize((nw, nh), Image.LANCZOS); x = (nw - tw) // 2; y = (nh - th) // 2
        return im2.crop((x, y, x + tw, y + th))
    r = min(tw / w, th / h); nw, nh = int(w * r + .5), int(h * r + .5)
    out = Image.new('RGB', (tw, th), CARD); out.paste(im.resize((nw, nh), Image.LANCZOS), ((tw - nw) // 2, (th - nh) // 2)); return out

def captioned(path, cap, crop=None, mode='cover', tag=None, tagcol=GOLD):
    im = Image.open(path)
    if crop: im = im.crop(crop)
    tile = fit(im, TW, TH, mode)
    d = ImageDraw.Draw(tile)
    d.rectangle([0, TH - 38, TW, TH], fill=(10, 12, 16))
    d.text((14, TH - 33), cap, font=F(18), fill=TXT)
    if tag:
        tw = d.textlength(tag, font=F(18))
        d.rectangle([TW - tw - 26, TH - 36, TW - 6, TH - 4], fill=tagcol)
        d.text((TW - tw - 16, TH - 33), tag, font=F(18), fill=(20, 16, 8))
    d.rectangle([0, 0, TW - 1, TH - 1], outline=LINE, width=2)
    return tile

def base_tile(title, accent=GOLD):
    im = Image.new('RGB', (TW, TH), CARD); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, TW - 1, TH - 1], outline=LINE, width=2)
    d.text((26, 16), title, font=F(22), fill=accent)
    d.line([26, 52, TW - 26, 52], fill=LINE, width=1)
    return im, d

def wrap_lines(d, lines, maxw, ff, color_fn, y0=62, lh=18, x=26):
    y = y0
    for ln in lines:
        tx = ln; ff2 = ff
        while tx and d.textlength(tx, font=ff2) > maxw: tx = tx[:-1]
        d.text((x, y), tx, font=ff2, fill=color_fn(ln)); y += lh
    return y

def text_tile(title, lines, accent=GOLD, size=13.5, lh=18):
    im, d = base_tile(title, accent)
    wrap_lines(d, lines, TW - 52, F(size), lambda ln: (TXT if not (ln.startswith('·') or ln.startswith(' ')) else SUB), y0=62, lh=lh)
    return im

def table_tile(title, cols, xs, data, notes, accent=GOLD):
    im, d = base_tile(title, accent)
    y = 68
    d.rectangle([18, y - 4, TW - 18, y + 28], fill=(32, 36, 48))
    for i, c in enumerate(cols): d.text((xs[i], y), c, font=F(15), fill=TEAL)
    y += 34
    for r in data:
        for i, v in enumerate(r): d.text((xs[i], y), str(v), font=F(15.5), fill=(TXT if i else GOLD))
        d.line([18, y + 27, TW - 18, y + 27], fill=(38, 42, 54), width=1)
        y += 31
    yy = y + 4
    for ln in notes:
        tx = ln; ff = F(13)
        while tx and d.textlength(tx, font=ff) > TW - 52: tx = tx[:-1]
        d.text((26, yy), tx, font=ff, fill=SUB); yy += 19
    return im

# ── header ──
hdr = Image.new('RGB', (W, 150), (16, 18, 26)); d = ImageDraw.Draw(hdr)
d.text((36, 22), '《JIU ONLINE》 3D · v5.6.39 — [끝없는 대교 11×11] 교체 · [거미굴 B1·B2] 던전 통합 · P0 휠 수리', font=F(40), fill=GOLD)
d.text((38, 84), '끝없는 대교 11×11 121타일(27,104×15,246 · 등대 광장 · 등대 X-ray) · 거미굴 B1(준보스)/B2(심연의 어미거미 Lv.35) 6×6 · [던전] 3번째 탭 · #82379 물약/소문/아지트 실제 클릭·터치 수리', font=F(19), fill=TXT)
d.text((38, 118), f'0 크레딧 (Tripo 0 · images 0) · ASSET_VER 5639 · LOCALPASS {rep["passed"]}/{rep["total"]} (+최종 {fin["passed"]}/{fin["total"]}) · WHEEL {whl["passed"]}/{whl["total"]} · TOUCH {wht["passed"]}/{wht["total"]} · LIVEPASS {lva["passed"] + lvb["passed"]}/{lva["total"] + lvb["total"]}', font=F(19), fill=TEAL)
d.line([0, 148, W, 148], fill=LINE, width=2)

def grid(tiles, cols=3):
    rows = (len(tiles) + cols - 1) // cols
    gw = cols * TW + (cols - 1) * GAP; gh = rows * TH + (rows - 1) * GAP
    g = Image.new('RGB', (gw, gh), BG)
    for i, t in enumerate(tiles):
        g.paste(t, ((i % cols) * (TW + GAP), (i // cols) * (TH + GAP)))
    return g

r1 = grid([
    captioned(f'{RAW}/v5639_bridge_west.png', '[대교] 끝없는 대교 11×11 전면 교체 — C1 서단 스폰 (0.03, 0.86239) · 상판 폭 ×1.8', tag='11×11', tagcol=TEAL),
    captioned(f'{RAW}/v5639_bridge_plaza.png', 'C6 원형 등대 광장 — 화로 23기 · 바다 수면 반짝임(env_alive 0크레딧)', tag='PLAZA', tagcol=GOLD),
    captioned(f'{RAW}/v5639_bridge_xray.png', '등대 X-ray — 등대 뒤 캐릭터 실루엣 (shade 0.889 → occlK 0.87 · xrayGate ON)', tag='X-RAY', tagcol=VIOLET),
])
r2 = grid([
    captioned(f'{RAW}/v5639_spider_b1_mobs.png', '[B1] 거미굴 B1 6×6 — 독거미 새끼 · 은거미줄 방직꾼 · 고치 추적자 (기존 Tripo 3D 4종)', tag='B1', tagcol=GOLD),
    captioned(f'{RAW}/v5639_spider_b1_boss.png', 'B1 준보스 «고치 추적자» — 준보스의 제단 (0.65476, 0.45767)', tag='B1 준보스', tagcol=RED),
    captioned(f'{RAW}/v5639_spider_b2_boss.png', 'B2 «심연의 어미거미 Lv.35» — 보스 바 + 아레나 (0.50, 0.48677)', tag='B2 보스', tagcol=RED),
])
r3 = grid([
    captioned(f'{RAW}/v5639_spider_b2_mobs.png', '거미굴 B2 입구 계단 — B1→B2 하강 포탈 도착 (0.23214, 0.80159)', tag='B2', tagcol=GOLD),
    captioned(f'{RAW}/v5639_spider_b1_xray.png', '거미굴 B1 X-ray — 제단 암벽·거미줄 앞 실루엣 (shade 0.667 → occlK 0.667)', tag='X-RAY', tagcol=VIOLET),
    captioned(f'{RAW}/v5639_dungeon_spider_sheet.png', '[던전] 3번째 탭 [거미굴] — B1 준보스 · B2 심연의 어미거미 (루멘·장비 유지)', tag='UI', tagcol=TEAL),
])
r4 = grid([
    captioned(f'{RAW}/v5639_wheel_rumor_open.png', '[소문] 실제 클릭 → 회전 휠 (30줄 · 권장 Lv · 보스 직접 확인 · 게임 계속 흐름)', tag='WHEEL', tagcol=GOLD),
    captioned(f'{RAW}/v5639_wheel_potion_open.png', '[물약] 실제 롱프레스 → 회전 휠 (복용 1개 · AUTO · HP/MP % 설정)', tag='WHEEL', tagcol=GOLD),
    captioned(f'{RAW}/v5639_touch_rumor_wheel.png', '터치(폴드급 841×673) — 소문 탭 → 휠 → 스와이프 회전 · 노드 탭 → 실제 이동 실행', tag='TOUCH', tagcol=TEAL),
])
r5 = grid([
    captioned(f'{RAW}/v5639_touch_potion_wheel.png', '터치 물약 휠 — 짧게 탭 즉시 복용 / 길게 눌러 휠 (롱프레스 합성 click 즉시닫힘 수리)', tag='TOUCH', tagcol=TEAL),
    captioned(f'{RAWL}/live_potion_wheel.png', 'LIVE 실서비스 페이지 — 물약 휠 실제 클릭 (배포 후 28/28 LIVEPASS)', tag='LIVE', tagcol=TEAL),
    captioned(f'{RAWL}/live_spider_b2_boss.png', 'LIVE — 거미굴 B2 «Lv.35 심연의 어미거미» + 몹 2종 (실서비스)', tag='LIVE', tagcol=TEAL),
])

spec_tbl = table_tile('통합 명세 — [대교] 끝없는 대교 11×11 · [거미굴] B1·B2 6×6', ['항목', '값', '비고'], [24, 210, 520], [
    ['대교 타일', '121장 (11×11)', 'r0_c0 … r10_c10'],
    ['대교 월드', '27,104×15,246', 'SPAN 66 · W/H 동일'],
    ['대교 마스크', '4224×2376 · ver 5639', '보행 19.827% · shade 2.64%'],
    ['대교 존/캠프', '5존 · 캠프 16', '서4·중서5·광장9·중동4·동4 슬롯'],
    ['등대지기', '(0.50, 0.565)', 'mid_boss · 2h 리스폰'],
    ['포탈', '↔섬 (0.0,0.86239)', '↔관문길 (1.0,0.8424)'],
    ['거미굴 B1·B2', '14784×8316 · 6×6', '각 36타일 · 마스크 5376×3024'],
    ['B1 스폰→포탈', '(0.13988,0.76984)', '→B2 (0.89658,0.19577)'],
    ['B1 준보스', '고치 추적자 Lv.30', '캠프 6 · 슬롯 12'],
    ['B2 보스', '심연의 어미거미 Lv.35', '캠프 5 · 슬롯 10 · 보스 바'],
    ['NAV / Lv', 'NAV_DS 12 · B1 26+ / B2 30+', '거미굴 상시(시간 제한 없음)'],
], [
    '· MASK_SRC: bridge/spider_b1/spider_b2 ver 5639 (기존 5638/5637/5633 유지)',
    '· env_alive 0크레딧: 대교=바다 반짝임(spray 220·ember 120) · 거미굴=빛먼지+포자/firefly',
    '· updateOcclusion X-ray 게이트: bridge · spider_b1 · spider_b2 포함',
], accent=GOLD)

fix_tile = text_tile('P0 #82379 — 실기기 «물약휠·소문 작동안함» 수리 내역', [
    '① [소문] 버튼 완전 먹통',
    '   - 정적 HTML에 #btnRumor가 이미 있어 ensureDockButton()이 조기 return',
    '   - → 클릭 핸들러 미바인딩. bindRumorButton()으로 기존 버튼에도 바인딩 수리',
    '② 물약 짧은 탭에 옛 팝업(potionPop)이 열림',
    '   - 레거시 click(먼저 등록)이 v5.6.38 capture click보다 먼저 실행',
    '   - → __v5638bound 가드로 레거시 togglePotionPop 차단',
    '③ 롱프레스로 휠이 열리자마자 닫힘 (실기기 핵심 원인)',
    '   - 손을 떼며 발생한 합성 click이 배경 .jw-shade(닫기)에 낙하',
    '   - → suppressNextClick 캡처 가드 + openedAt 650ms 가드',
    '④ 휠 노드(작은 점) 탭 선택 무반응',
    '   - setPointerCapture가 click 타깃을 wrap으로 재타깃',
    '   - → pointerdown에서 누른 노드 인덱스 기억 → pointerup에서 선택',
    '⑤ [아지트] 2D 방+3D 오버레이 동시 오픈',
    '   - 레거시 _btnAgit 클릭 가드(__v5638bound)로 3D만 열림',
    '⑥ 긴 탭/느린 기기 오분류',
    '   - pointerup dt를 e.timeStamp 기준으로 계산',
], accent=RED, size=13, lh=17.5)

notes_tile = text_tile('검증 요약 · v5.6.39 (LOCAL + TOUCH + LIVE)', [
    f'· 코어 LOCAL {rep["passed"]}/{rep["total"]} ALL {rep["all_pass"]} (콘솔 0 · 404 0)',
    '  · S01–06 정적 · V01–16 대교 · V17–20 포탈 4방향',
    '  · V21–31 던전탭·B1 입장·준보스·X-ray · V32–44 B2·나가기·루멘 회귀',
    f'· 최종 빌드 스팟체크 {fin["passed"]}/{fin["total"]} (휠 수리 반영 후)',
    f'· 휠 데스크톱 실제 마우스 {whl["passed"]}/{whl["total"]}',
    '  · 소문: 클릭 열림·드래그·휠이벤트·노드클릭·3모드 이동',
    '  · 물약: 짧은탭 복용·롱프레스 휠·1개복용·%·AUTO·닫기',
    '  · 아지트: 클릭→3D만(2D 방 0) · 닫기',
    f'· 휠 모바일 터치 {wht["passed"]}/{wht["total"]} (841×673 · CDP 실제 터치)',
    '  · 탭 열기·스와이프 회전·노드 탭·액션 이동·롱프레스',
    f'· LIVEPASS {lva["passed"] + lvb["passed"]}/{lva["total"] + lvb["total"]} (실서비스 gh-pages)',
    '  · LA01–14 휠 실클릭 + 대교 로드/X-ray/보스',
    '  · LB01–14 거미굴 탭·B1 클릭 입장·B1→B2·Lv.35·체류·나가기·루멘',
    '· 포탈 실이동: 섬↔대교 · 대교↔관문길 arrive 좌표 전부 일치',
    '· 기존 유지: 3대 휠·3D 아지트·로딩 지연·최소 마스크·Stuck 0.4s/16방향',
    '· NPC 2D(미나·도현·철수) 무수정 · Tripo 0 · images 0',
], accent=TEAL, size=13.5, lh=18)

r6 = grid([spec_tbl, fix_tile, notes_tile])

def stack(parts, pads=(0, 24, 24, 24)):
    h = sum(p.height for p in parts) + sum(pads[i] for i in range(len(parts) - 1)) + 48
    out = Image.new('RGB', (W, h), BG); y = 18
    for i, p in enumerate(parts):
        out.paste(p, ((W - p.width) // 2, y)); y += p.height + (pads[i] if i < len(pads) else 24)
    return out

board = stack([hdr, r1, r2, r3, r4, r5, r6], pads=(0, 22, 22, 22, 22, 22, 24))
board.save(f'{OUT}/v5_6_39_board.png', optimize=True)
print('board', board.size, os.path.getsize(f'{OUT}/v5_6_39_board.png'))
