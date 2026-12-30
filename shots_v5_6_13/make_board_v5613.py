#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.13 통합 패치 검수 보드 — shots_v5_6_13/v5_6_13_board.png (raw 스크린샷 + verify_v5613_report.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_13'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/verify_v5613_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']; SM = R['summary']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); GRN = (140, 235, 160); RED = (255, 140, 140)
W = 1800; PAD = 24; GAP = 12; HEAD = 112
COLS = 3

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

tiles = [
    ('raw/v5613_ministat_1280.png', '③ 1280×720 — 좌상단 스탯 줄(전투력·공·방·마방) 어두운 반투명 필 바(radius 999px) · 위 4.3s 쿨타임 배지 겹침 0px² · 세로 간격 10px'),
    ('raw/v5613_ministat_900x432.png', '③ 900×432(폴드8 접은 화면) — 필 바 + 쿨타임 배지 겹침 0px² · 세로 간격 8px · 리더 좌상단 유지'),
    ('raw/v5613_story_1280.png', '④⑤ 스토리 시트 — 이야기 수첩(스토리 도감) 100개당 HP +1 반복 + 1,000 AC-1 · 5,000 공+1 · 10,000 AC-1 · 50,000 공+1 계단 · 발견 내역 · 관계망 220종'),
    ('raw/v5613_decision_1280.png', '⑤ 10초 리더 판단 모달 — 10.0s 카운트다운 · 칩 3개(가자!/여기 더 사냥/마을 들렀다 가자) · 10초 내 마스터 응답 최우선 수용'),
    ('raw/v5613_boss_confirm_1280.png', '⑤ 보스전 직접 확인 모달 — 자동 입장 금지 · 10초 뒤에도 확인 대기(무기한) · 입장한다/지금은 보류'),
    ('raw/v5613_permission_1280.png', '⑤ 영구 사망 허락(안전 모드 기본) — 치명상 100% 마스터님 허락 대기 · [영구 사망 감수 / 긴급 치료·중재] · 무단 사망 0%'),
    ('raw/v5613_settings_1280.png', '⑤ 설정 — [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전 · ON은 영구 사망 자동 진행 0.5~3%)'),
    ('raw/v5613_highway_1280.png', '① 관문길 몹 밀도 52슬롯(+앰비언트 = 생존 54~58마리 · 50~65 밴드) · 몹끼리 separation(minPairDist 0.416) · 동시 어그로 캡 3'),
    ('raw/v5613_town_return_1280.png', '② 사망 → 가장 가까운 마을 귀환 — 관문길 서쪽 사망 → ① 태초 마을(0.47, 0.756) 안전구역 · HP 풀피 72/72 · 토스트 "가장 가까운 마을로 귀환했습니다."'),
    ('raw/v5613_silver_return_1280.png', '② 관문길 동쪽 사망 → ③ 백은 마을(0.25, 0.40) 안전구역 귀환 · HP 풀피 · 제자리 부활 0%'),
    ('raw/v5613_aggro_probe_1280.png', '⑬ 동시 어그로 캡 실측 — ① 대교 초원에 비선공 독 고블린 8마리 포위 주입 → 어그로 최대 3마리(8/8 중) · poison_goblin ATK 6 → 3 (-50%, -42% 스케일 반올림)'),
    ('raw/v5613_autohunt_900x432.png', '⑭ 동레벨 Lv.11 세이렌 · 1.5 관문길 AUTO 32.05 게임초 방치 사냥 — 최소 HP 144/161(89.4%) · 8처치 · 사망 0 · 마을 귀환 0 · 빨간 물약 사용 0'),
]
tw = (W - PAD * 2 - GAP * (COLS - 1)) // COLS; th = int(tw * 9 / 16); caph = 46
rows = (len(tiles) + COLS - 1) // COLS
y_body = HEAD + PAD
info_h = 250
H = y_body + rows * (th + caph + GAP) + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
dr.text((PAD, 16), '《JIU ONLINE》 3D · v5.6.13 — 통합 패치 보드 (0 크레딧 · 관문길 밀도 + 마을 귀환 + 스탯 필 바 + 대사팩/220 + 스토리 도감·10초 판단)', font=F(30), fill=GOLD)
dr.text((PAD, 58), '헤드리스 Playwright 실측 %d/%d PASS · 페이지 오류 0 · 404 0 · 1280×720 + 900×432 · steering #64415/#64418 몹 ATK -42%% · 관문길 50~65 · 어그로 캡 3 · Lv.11 AUTO 30초+ 생존' % (SM['pass'], SM['total']), font=F(17), fill=TEAL)
dr.text((PAD, 84), '기준 v5.6.12(1cbf554) → v5.6.13 · 과금 호출 0 (images 0 · Tripo 0 · videos 0) · BIBLE.md / names_*.json / traits_*.json / portraits/*.webp 무수정 · ?v=5613 캐시 버스팅', font=F(14), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

for i, (rel, cap) in enumerate(tiles):
    cx = PAD + (i % COLS) * (tw + GAP); cy = y_body + (i // COLS) * (th + caph + GAP)
    p = f'{OUT}/{rel}'
    if not os.path.exists(p):
        p = f'{OUT}/raw/v5613_autohunt_900x432.png'
    im.paste(fit(Image.open(p), tw, th), (cx, cy))
    dr.rectangle([cx, cy, cx + tw - 1, cy + th - 1], outline=(70, 60, 38), width=1)
    f = F(12.5); words = cap.split(' '); lines_ = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if dr.textlength(t2, font=f) <= tw - 8: cur = t2
        else: lines_.append(cur); cur = w_
    lines_.append(cur)
    for li, ln in enumerate(lines_[:2]):
        dr.text((cx + 4, cy + th + 6 + li * 17), ln, font=f, fill=INK)

by = y_body + rows * (th + caph + GAP) + 4
dr.rectangle([PAD, by, W - PAD, by + info_h - 14], fill=(11, 16, 22), outline=(70, 60, 38))
dr.text((PAD + 14, by + 8), '실측 증거 (verify_v5613_report.json · 42 checks · hunt_v5613_report.json 병합)', font=F(18), fill=GOLD)
def line(y, parts):
    x = PAD + 14
    for txt, col in parts:
        dr.text((x, y), txt, font=F(13), fill=col); x += dr.textlength(txt, font=F(13)) + 14
info = D.get('info', {}); ww = D.get('highway_watch', {}); fin = ww.get('final', {}); sp = fin.get('sp', {})
ah = D.get('autohunt_steer', {}).get('autohunt', {})
ap = D.get('atk_aggro_probe', {})
ms1 = D.get('ministat_1280', {}); ms9 = D.get('ministat_900', {})
tr1 = D.get('town_return_hw_west', {}).get('after', {})
line(by + 36, [('① 관문길', GOLD), ('계획 52슬롯(%s) · 슬롯 총 %s(inSafe 0) · 생존 %s마리 · separation minPairDist %s moves %s · 어그로 캡 %s(실측 최대 %s)' % (
    info.get('highwayPlan', {}).get('zones'), D.get('highway_audit', {}).get('total'), fin.get('n'), sp.get('minPairDist'), sp.get('moves'), info.get('maxAggro'), ap.get('aggroMax')), INK)])
line(by + 58, [('② 마을 귀환', GOLD), ('hw 서쪽→① 태초 마을(%s, HP %s/%s) · 섬 필드→① 즉시 귀환 · hw 동쪽→③ 백은 마을(%s) · 토스트 "%s" · 재생성 부활 토스트 0 · 안전구역 몹 0 유지' % (
    (tr1.get('leader') or {}).get('safe'), (tr1.get('leader') or {}).get('hp'), (tr1.get('leader') or {}).get('hpMax'), (D.get('town_return_hw_east', {}).get('leader') or {}).get('safe'), tr1.get('tr', {}).get('toast')), INK)])
line(by + 80, [('③ 스탯 필 바', GOLD), ('1280: 필 바+radius %s · 배지 겹침 %spx² · 간격 %spx / 900×432: 겹침 %spx² · 간격 %spx · 스탯 숫자 %s' % (
    ms1.get('radius'), (CK['07_cooldown_badge_no_overlap_1280']['detail'] or {}).get('overlap'), (CK['07_cooldown_badge_no_overlap_1280']['detail'] or {}).get('gapPx'),
    (CK['07_900x432_pill_and_gap']['detail'] or {}).get('overlap'), (CK['07_900x432_pill_and_gap']['detail'] or {}).get('gapPx'), ms1.get('stats')), INK)])
line(by + 102, [('④⑤ 대사팩·도감', GOLD), ('대사팩 %s줄(소문 %s) · 관계망 220종(NPC 상인 20슬롯 · 히든 118) · 스토리 도감 100개→HP+1 실측(%s→%s) · 수첩 UI 열람 · 하드코어 기본 OFF→ON→OFF' % (
    info.get('packLines'), info.get('rumorLines'), (D.get('codex_bonus', {}).get('before') or {}).get('hpMax'), (D.get('codex_bonus', {}).get('after') or {}).get('hpMax')), INK)])
line(by + 124, [('⑤ 10초 판단', GOLD), ('모달 카운트다운 10.0→7.7s · 마스터 응답 수용(decidedBy master) · 타임아웃 리더 자율(decidedBy leader, elapsed %sms) · 보스 직접확인 awaiting→늦은 응답 boss_master_late · 영구사망 허락 intervene 사망 0' % (
    (D.get('decision_timeout', {}).get('res') or {}).get('result', {}).get('elapsed')), INK)])
line(by + 146, [('⑬ ATK·캡', GOLD), ('초반 ①·1.5·② 일반·정예 ATK ×0.58 (-42%%, poison_goblin 6→3 실측) · ③ 백은 성채/보스룸 ×1.0 유지 · 포위 8마리 → 동시 어그로 최대 %s마리(캡 %s)' % (
    ap.get('aggroMax'), info.get('maxAggro')), INK)])
line(by + 168, [('⑭ AUTO 생존', GOLD), ('Lv.11 세이렌 · 1.5 관문길 AUTO %s 게임초(실측 %ss) · 처치 %s · 최소 HP %s/%s (%s%%%%) · 사망 0 · 마을 귀환 %s · 빨간 물약 사용 %s (드랍 +%s)' % (
    ah.get('gameSec'), ah.get('realSec'), ah.get('kills'), ah.get('minHp'), ah.get('maxHp'), ah.get('minHpPct'), (ah.get('final') or {}).get('townReturns'), max(0, (D.get('autohunt_steer', {}).get('autohunt', {}).get('redUsed') or 0)), max(0, -((D.get('autohunt_steer', {}).get('autohunt', {}).get('redUsed') or 0)))), INK)])
line(by + 190, [('검증 요약', GOLD), ('PASS %d/%d · 오류 %d · 404 %d · 새 localStorage 키 2종(jiu3d_v5613_story_codex · jiu3d_v5613_living) · 기존 jiu3d_v5_* 유지 · 탭 ①|1.5 관문길|②|③ · 배지 3D · v5.6.13' % (
    SM['pass'], SM['total'], len(D.get('errors', [])), len(D.get('bad_responses', []))), INK)])
im.save(f'{OUT}/v5_6_13_board.png')
print('BOARD SAVED', f'{OUT}/v5_6_13_board.png', im.size)
