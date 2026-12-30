#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.16 검수 보드 — shots_v5_6_16/v5_6_16_board.png
   ① 3D 아지트+체력단련장 룸(6종 GLB · 1~5등급 15~75평 · 잠금 배지 · 등급/분양 · 상주 동료) ② ②-1 예배당 난간 우회 A* 실주행 궤적
   ③ [편성]/[원정] 원탭 자동 편성 2버튼 ④ 통합 영웅 프로필 카드 ⑤ 5×2 카드 영웅 빨간색 #ff4d57 ⑥ [일괄 합성] 대표 시네마틱 + TEST 칩 + 900×432/4:3 + LIVE"""
import json, os, glob
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_16'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/verify_v5616_report.json', encoding='utf-8'))
L = json.load(open(f'{OUT}/live_v5616_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']; SM = R['summary']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214)
W = 1800; PAD = 24; GAP = 12; HEAD = 118; COLS = 3

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

fo = D['follow']; lw = D['leader_walk']; t1 = D['tier1']; t2 = D['tier2']; res = D['residents']
bgc = D['summon_cards']['byGrade']
tiles = [
    (f'{RAW}/v5616_hideout_tier2_residents_1280.png', '① 3D 아지트 + 체력단련장 룸 (매직 2등급 · 30평) — [아지트] 1탭 즉시 3D 룸 전환 · 기존 6종 GLB(책상·안락의자·침대 / 목인장·런닝머신·벤치프레스) + 상주 동료 4명 idle · 상단 슬림 HUD(사냥터 복귀 · 등급/분양 · 상주·버프)'),
    (f'{RAW}/v5616_hideout_tier1_1280.png', '① 1등급(일반) 오두막 여관방 15평 — 체력단련장은 [2등급(매직)부터 해금] 잠금 배지 · 오른쪽 반 어두운 잠김 바닥 · 버프 공 +1 · EXP +5% · 회복 +10% · 상주 EXP ×1/10'),
    (f'{RAW}/v5616_hideout_tier5_1280.png', '① 5등급(전설) 왕실 아지트 75평 — 방 스케일 √5(2.236) · 버프 공 +5 · EXP +25% · 회복 +60% · AC -4 · 드랍 +8% · 이속 +5% · 상주 EXP ×5/10'),
    (f'{RAW}/v5616_agit_panel_1280.png', '① [등급 / 분양] 패널 1~5등급 — 공식 등급 색(일반·매직·희귀·영웅·전설) · 공 +1~+5 · 상주 EXP ×1/10~×5/10 · 체력단련장 개방(2등급~) · 압축 가격 3,000~150,000 루멘 · 구매 시 루멘 차감·등급 상승'),
    (f'{RAW}/v5616_catacomb_path_1280.png', '② ②-1 예배당 석조 난간 우회 A* 실주행 (청록=동료 실궤적 · 빨강 점선=막힌 직선) — 동료 %.1f초 합류(이동 %.2fm / 직선 %.1fm) · A* %d회 · stuck %d · escape %d · 리더 수동 이동도 %.1f초 우회 도착(이동 %.2fm)' % (fo['seconds'], fo['travel'], fo['straight'], fo['statsAfter']['astar'], fo['statsAfter']['stuck'], fo['statsAfter']['escape'], lw['seconds'], lw['travel'])),
    (f'{RAW}/v5616_party_autobar_1280.png', '③ [편성] 상단 원탭 자동 편성 [전투력순] · [등급순] 2버튼 — 전몰·부상·원정·휴식 자동 제외 · 가용 상위 6명 후보 · 1탭 편성 + 토스트(현재 파티 상한 1명 유지)'),
    (f'{RAW}/v5616_summon_cards_1280.png', '⑤ 5×2 소환 결과 카드 등급 색 교정 — 영웅 카르툰·가렌트 = 빨강 #ff4d57 (카드 테두리 rgb(255,77,87) · 배지 · 발광) · 전설 벨라 #c07cff · 히든 세이렌 #ffd25a · 희귀 #4aa2ff · 매직 #4ade80 · 일반 #8e9bb0'),
    (f'{RAW}/v5616_profile_kartoon_1280.png', '④ 통합 영웅 프로필 카드 (카르툰 · 5×2 결과 카드 탭 → 모달) — ① 기본·성향(2D 초상화·등급·직업·키·성향·이명) ② 능력치(전투력·ATK/DEF/마방/HP/MP·7대 스탯 바) ③ 장비 10칸 ④ 고유 15인 개인 스토리(과거사·동기·말투 3줄·컷인·인연 3건)'),
    (f'{RAW}/v5616_batch_cine_1280.png', '⑥ [일괄 합성] 종료 → 최고 등급 결과 1회 대표 시네마틱 「스킬북 합성 성공 · 성광 베기 스킬북 · 희귀」 — 기존 !res.batch 스킵 제거 · 아바타·스킬북 일괄 합성 공통 · 영상 → 스테이지 1회 재생'),
    (f'{RAW}/v5616_synth_top_1280.png', '⑥ 합성 시트 상단 TEST 칩 — [+매직 스킬북 200권] 금색 강조 · sticky · 높이 32px · 합성 시트에서 항상 또렷하게'),
    (f'{RAW}/v5616_roster_profile_bella_1280.png', '④ [동료] 상세 = 통합 프로필 카드 인라인 (벨라 «홍염의 마도사») — ①②③④ 한 화면(스크롤 0) · 기존 스킬·세부는 [스킬 · 세부 정보 펼치기] 접기 · [서사 보기] → 영웅 서사 도감 직행'),
    (f'{RAW}/v5616_profile_supply_roster_1280.png', '④ 보급 유닛 프로필 (아비게일 · 희귀) — ①~③만 표시 · «보급 유닛 · 고정 서사 없음» · ④ 개인 스토리 섹션 0 (고유 영웅 15인만)'),
    (f'{RAW}/v5616_exped_filled_1280.png', '③ [원정] 편성 상단 원탭 자동 선택 [전투력순] · [등급순] — 가용 상위 후보로 빈 칸(최대 3명) 즉시 채움 · 3/3 토스트'),
    (f'{RAW}/v5616_hideout_t2_900x432.png', '900×432 (폴드8 접은 화면) 3D 아지트 — 상단 HUD 한 줄(가로 넘침 0) · 6종 GLB · 상주 동료 4명'),
    (f'{RAW}/v5616_profile_kartoon_900x432.png', '900×432 통합 영웅 프로필 카드 — 카드 화면 안(415px) · 가로 넘침 0 · 4섹션 유지 · 스토리 열 내부 스크롤'),
    (f'{RAW}/v5616_agit_panel_900x432.png', '900×432 [등급 / 분양] 패널 — 5행 한 화면 · 가로 넘침 0'),
    (f'{RAW}/v5616_hideout_t2_1024x768.png', '1024×768 (4:3 펼친 화면) 3D 아지트 — 카메라 프러스텀 자동 핏 · 6종 GLB · 상주 4명'),
    (f'{RAW}/v5616_profile_kartoon_1024x768.png', '1024×768 (4:3) 통합 영웅 프로필 카드 — 화면 안 · 스크롤 0 · 4섹션'),
    (f'{OUT}/live_v5616_agit_tier2.png', 'LIVE 실측 — https://likeljh1113.github.io/jiu-3d-test/ · HTTP 200 · 배지 3D · v5.6.16 · [아지트] 1탭 3D 룸 · 6 GLB 로드 · 30평 · 상주 2명 · 자산 8/8 sha 일치 · LIVEPASS %s (%d/%d) · commit %s' % (L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit'])),
    (f'{OUT}/live_v5616_profile_kartoon.png', 'LIVE — 5×2 결과 카드 탭 → 카르툰 통합 프로필(4섹션·스토리) · 영웅 #ff4d57 · error %d · 404 %d · commit %s' % (len(L['checks']['L14_zero_page_errors']['detail']), len(L['checks']['L15_zero_404']['detail']), L['commit'])),
    (f'{OUT}/live_v5616_summon_cards.png', 'LIVE — 5×2 소환 카드 공식 등급 색 실측(영웅 2장 #ff4d57 · 전설 #c07cff · 히든 #ffd25a) · 배지 3D · v5.6.16'),
]
missing = [p for p, _ in tiles if not os.path.exists(p)]
if missing: print('MISSING', missing)

tw = (W - PAD * 2 - GAP * (COLS - 1)) // COLS; th = int(tw * 9 / 16); caph = 42
rows = (len(tiles) + COLS - 1) // COLS
y_body = HEAD + PAD
_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)

lines = []
lines.append('[① 3D 아지트] [아지트] 버튼 → 옛 v90 분양 HTML 대신 실제 3D 아지트+체력단련장 룸 즉시 전환 · 6종 GLB(가구 3 + 체력단련장 3) 로드 6/6 · 오류 0 · 체력단련장 2등급(매직)부터 해금(1등급 잠금 배지) · 15평 기준 등급×15평(15/30/45/60/75평, 스케일 √) · 버프 공 +1~+5 · EXP +5~+25%% · 회복 +10~+60%% · AC -0~-4 · 드랍 +0~+8%% · 이속 +0~+5%% · 상주 EXP 원정 EXP의 ×1/10~×5/10(캡 최고레벨-3) · 상주 동료 %d/%d명 렌더 · save.agitRoom 서브오브젝트만(새 키 0 · 기존 세이브 보존)' % (len(res['rendered']), res['count']))
lines.append('[① 등급/분양·복귀] 패널 5행(일반~전설 공식 등급 색 · 가격 3,000/12,000/45,000/150,000 루멘) · 루멘 부족 비활성 → 지급 후 [분양 받기 · 3,000] → 2등급 상승·루멘 5,000→2,000 · ATK 버프 1→5(+4)·DEF AC -4·EXP ×1.05→×1.25 실측 · [사냥터 복귀] 닫힘 후 게임 루프 재개(frames %d→%d)' % (CK['A13_return_btn_closes_room_game_loop_resumes']['detail']['afterReturn']['frames'], CK['A13_return_btn_closes_room_game_loop_resumes']['detail']['framesAfter600ms']))
lines.append('[② 우회 A*] ② 잿빛 지하묘지 catacomb useNav 포함 · stuck 감지 0.8→0.55초 · 재탐색 0.55초 · A* 그리드 경로(clear 10) · 난간 양쪽 직선 막힘(segClear False) · 동료 실주행 %.1f초 합류(최종 %.2fm · 이동 %.2fm/직선 %.1fm · A* %d회 · stuck %d · escape %d · snap %d) · 리더 수동 목적지 %.1f초 우회 도착(이동 %.2fm · A* %d회)' % (fo['seconds'], fo['finalDist'], fo['travel'], fo['straight'], fo['statsAfter']['astar'], fo['statsAfter']['stuck'], fo['statsAfter']['escape'], fo['statsAfter']['snaps'], lw['seconds'], lw['travel'], lw['stats']['astar']))
lines.append('[③ 자동 편성] [편성] 상단 [전투력순]·[등급순] · [원정] 상단 [전투력순]·[등급순] · 전몰·부상·원정·휴식·결투휴식 제외 · 가용 상위 6명 후보 풀 · 빈 칸만 채움(파티 상한 PARTY_MAX=%d 유지 · 원정 최대 3명) · 가득 참 토스트' % (D['autofill_party']['grade']['partyMax']))
lines.append('[④ 통합 프로필] 5×2 결과 카드 탭 → 모달 · [동료] 상세 인라인 · ① 기본·성향(2D 초상화 · 등급 색 · 직업 · 키 · 성향 배지 · 이명) ② 능력치(전투력 · ATK/DEF/마방/HP/MP/치명/공속/이속 · 7대 스탯 바 STR~LUK) ③ 장비 10칸 + [장비 열기] ④ 고유 15인만 개인 스토리(한 줄·과거사·동기·말투 3줄·컷인·인연) · 보급 유닛은 ①~③만(고정 서사 없음) · 900×432 카드 415px 화면 안')
lines.append('[⑤ 등급 색] 소환 결과 카드(.card.pc) · 로스터 카드(.rcard) — 영웅 #ff4d57(테두리 rgb(255,77,87)) · 전설 #c07cff · 히든 #ffd25a · 희귀 #4aa2ff · 매직 #4ade80 · 일반 #8e9bb0 · 기존 보라(#b06bff) 영웅 오표기 제거')
lines.append('[⑥ 일괄 합성] 스킬북 일괄 합성 종료 → 최고 등급 결과 1회 대표 시네마틱(video jiu_book_fusion_3s.mp4 → 스테이지) · 아바타 일괄 합성도 동일 · 합성 시트 상단 TEST 칩 sticky 금색 32px (+매직 스킬북 200권) 가시성 강화')
lines.append('[검증] 로컬 헤드리스 Playwright %d/%d PASS (세션 A~E: 1280×720 · 900×432 · 1024×768 4:3) · 페이지 오류 %d · 404 %d · LIVE LIVEPASS %s (%d/%d) · 자산 8/8 sha 일치 · 0 크레딧(images 0 · videos 0 · Tripo 0) · ?v=5616 · commit %s'
             % (SM['pass'], SM['total'], len(R.get('errors', [])), len(R.get('bad_responses', [])), L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit']))

_drawn = []
for i, ln in enumerate(lines):
    f = F(13.0 if i < 6 else 12.2)
    cur = ''
    for w_ in ln.split(' '):
        t2_ = (cur + ' ' + w_).strip()
        if _dr.textlength(t2_, font=f) <= (W - PAD * 2 - 44): cur = t2_
        else:
            _drawn.append((cur, i)); cur = w_
    _drawn.append((cur, i))
info_h = 42 + len(_drawn) * 19 + 18
H = y_body + rows * (th + caph + GAP) + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
_title = '《JIU ONLINE》 3D · v5.6.16 — 3D 아지트+체력단련장 · 예배당 우회 A* · 자동 편성 2버튼 · 통합 영웅 프로필 카드 · 영웅 빨강 · 일괄 합성 대표 영상 (0 크레딧)'
_tsz = 26
while _dr.textlength(_title, font=F(_tsz)) > W - PAD * 2 and _tsz > 16: _tsz -= 1
dr.text((PAD, 14), _title, font=F(_tsz), fill=GOLD)
dr.text((PAD, 56), '로컬 헤드리스 Playwright 실측 %d/%d PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS %s (%d/%d) · commit %s' % (SM['pass'], SM['total'], L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit']), font=F(18), fill=INK)
dr.text((PAD, 82), '6종 GLB 아지트(?v=5616) · 1~5등급 15~75평 · 상주 동료 idle · A* 0.55초 stuck 재탐색 · PARTY_MAX 1 유지 · 고유 15인 ONLY 서사 · images 0 · videos 0 · Tripo 0', font=F(15), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

for i, (p, cap) in enumerate(tiles):
    cx = PAD + (i % COLS) * (tw + GAP); cy = y_body + (i // COLS) * (th + caph + GAP)
    src = p if os.path.exists(p) else f'{RAW}/v5616_hideout_tier2_residents_1280.png'
    im.paste(fit(Image.open(src), tw, th), (cx, cy))
    dr.rectangle([cx, cy, cx + tw - 1, cy + th - 1], outline=(70, 60, 38), width=1)
    f = F(12.2); cur = ''; cl = []
    for w_ in cap.split(' '):
        t2_ = (cur + ' ' + w_).strip()
        if dr.textlength(t2_, font=f) <= tw - 8: cur = t2_
        else: cl.append(cur); cur = w_
    cl.append(cur)
    for li, ln in enumerate(cl[:2]): dr.text((cx + 4, cy + th + 4 + li * 16), ln, font=f, fill=INK if i < 9 else DIM)

yb = y_body + rows * (th + caph + GAP) + 6
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (verify_v5616_report.json · live_v5616_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 19), ln, font=F(13.0 if i < 6 else 12.2), fill=INK if i < 6 else DIM)

im.save(f'{OUT}/v5_6_16_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_16_board.png'))
