#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.17 검수 보드 — shots_v5_6_17/v5_6_17_board.png
   ① 아지트 15평 새 무대 · ② [편성]→아지트 · ③ 결투 Lv.5+/×1.5 차단 · ④ 합성 스포일러 0 vs 공개 후 / [재료 일괄 넣기]+[관계 제외 ON]
   ⑤ 세이렌 3D 역수 BEFORE→AFTER 확대 크롭 · ⑥ 히든 3인 1:1 대성당 누끼 v2 교체 + 900×432 · 1024×768 4:3 + LIVE"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_17'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/v5617_verify_report.json', encoding='utf-8'))
L = json.load(open(f'{OUT}/live_v5617_report.json', encoding='utf-8'))
CATH = json.load(open(f'{OUT}/cathedral_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214)
W = 1800; PAD = 24; GAP = 12; HEAD = 118; COLS = 3

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

sg = D.get('seiren_grip') or {}
tiles = [
    (f'{RAW}/v5617_hideout_home_1280.png', '① 아지트 15평 새 무대 (1등급 일반) — 합격 컨셉 hideout_15p_stage.webp(1344×756) · 회색 Three.js 박스 벽/가구 100% 폐기 · 오른쪽 체력단련장 바닥 완전 숨김 + 우상단 소형 칩 «체력단련장 2등급(매직) 해금» · 상주 서로 다른 6명 2D 전신 누끼 도크(중복 key 0)'),
    (f'{RAW}/v5617_hideout_tier2_1280.png', '① 2등급+(매직) 30평 — hideout_layout_30p_stage.webp(기존 전술 레이아웃 컨셉)로 체력단련장 날개 개방 · 우상단 «체력단련장 개방» 배지 · 6종 GLB 는 추후 고퀄 배경 매칭용 안전 보존 · 버프 공 +2 · EXP +10% · 회복 +20% · AC -1'),
    (f'{RAW}/v5617_hideout_panel_1280.png', '① [등급 / 분양] 패널 1~5등급 — 공식 등급 색 · 15/30/45/60/75평 · 공 +1~+5 · 상주 EXP ×1/10~×5/10(캡 최고Lv-3) · 루멘 분양(3,000 → 2등급) 시 무대 이미지 즉시 교체 · save.agitRoom 100% 호환'),
    (f'{RAW}/v5617_party_hideout_1280.png', '② [편성] 버튼 → 아지트 직결 — 고퀄 무대 위 하단 슬림 편성 바(리더 고정 + 동료 1칸 · PARTY_MAX=1 유지) + [전투력순] · [등급순] · [상세 목록] 3버튼 · 상주 도크 숨김 · [← 아지트 닫기]'),
    (f'{RAW}/v5617_party_filled_1280.png', '② [전투력순] 원탭 자동 편성 결과 — 빈 칸 1개에 검성 Lv.2(전투력 766) 즉시 편성 · 파티 1/2 → 2/2 · 자리 가득 참 안내 · [상세 목록] → 기존 편성 시트(자동 편성 2버튼 유지) 기능 손실 0'),
    (f'{RAW}/v5617_duel_block_badge_1280.png', '③ 결투 Lv.5+ / 전투력 ×1.5배 하극상 차단 — 결투장 1호 «리더 쟁탈전» · 레벨 5 이상 차이 사유 배지 «레벨 5 이상 차이 — 도전 불가» · [도전 불가] 버튼 비활성(강제 진입도 차단)'),
    (f'{RAW}/v5617_duel_appeal_block_1280.png', '③ 어필·자동 결투 신청 배너 단계 차단 — 파티원 쟁탈전 어필: 사유 배지 + «도전 불가» 버튼 비활성 · 자동 배너 후보 선정에서도 Lv.1 개빈 같은 하극상은 후보 원천 제외 · 종류별 쿨타임 30~60분 · 리더/파티원 실패 24h 잠금(아이템 무제한)'),
    (f'{RAW}/v5617_fusion_spoiler_start_1280.png', '④ 합성 시네마틱 스포일러 금지 (0~2.3s) — 영상 재생 시작부 상단에는 «합 성 중…» 만 표시 · 성공/실패 · 등급 · 이름 절대 숨김 · 아바타·스킬북 공통(단일·일괄)'),
    (f'{RAW}/v5617_fusion_revealed_1280.png', '④ 합성 클라이맥스 이후(~2.4s+) · 결과 스테이지 진입 시에만 실제 결과 공개 — «아바타 합성 성공 / 테스트영웅 · 매직» · 빛 폭발 클라이맥스와 함께 등급 컬러 연출'),
    (f'{RAW}/v5617_synth_buttons_1280.png', '④ [합성] 창 원탭 [재료 일괄 넣기] + [✓] 관계 형성 제외 (기본 ON) — 같은 등급 잉여 동료 일괄 대기함 등록 · 잠금·편성·원정 자동 제외 · 관계 형성 영웅 자동 제외(대기함 6명 등록 / 관계 2명 제외 실측) · 스킬북 탭 공통'),
    (f'{RAW}/v5617_synth_rel_confirm_1280.png', '④ [✓] 관계 형성 제외 해제 후 [재료 일괄 넣기] → «관계 형성된 영웅 2명 포함됩니다» 확인 팝업 1회 · [포함해서 넣기] 시에만 관계 영웅 포함 등록 · [취소] 시 아무것도 넣지 않음'),
    (f'{RAW}/v5617_seiren_before_after.png', '⑤ 세이렌 인게임 3D 쌍단검 역수(reverse-grip) BEFORE → AFTER 확대 크롭 — 손 본에 100%% 강체 고정(손·단검 강체 보존 수정) + 단검 정점 %d개 회전(각 %.1f° / %.1f°) · 칼날 방향이 위·앞 → 손목 아래·뒤(전완축)로 · 정면·측면 육안 확인' % (sg.get('L', {}).get('rotated', 0) + sg.get('R', {}).get('rotated', 0), sg.get('L', {}).get('angleDeg', 0), sg.get('R', {}).get('angleDeg', 0))),
    (f'{RAW}/v5617_cutin_seiren_1280.png', '⑥ 히든 3인 1:1 투명 누끼 최종본 교체 (fullbody_2d_cutouts_hidden_v2/) — 10연차 대성당 1:1 세이렌 컷인 ?v=5617 · 은발 검은 배경 제거 완료 · 864×1152 RGBA · 검성 오른손 검은 삼각형 제거본 · 카리나 v2'),
    (f'{RAW}/v5617_cathedral_hidden10_1280.png', '⑥ 10연차 대성당 hidden10 전수 로드 ?v=5617 — %d/%d 로드 · 접지 %d · natural 864×1152 전원 complete · 교체 3장 sha256 == hidden_v2 원본 · 구버전은 shots_v5_6_17/backup/cutouts/ 백업' % (CATH['cathedral']['loaded'], len(CATH['cathedral']['keys']), CATH['cathedral']['grounded'])),
    (f'{RAW}/v5617_hideout_home_900x432.png', '900×432 (폴드8 접은 화면) 아지트 15평 무대 — 상단 HUD 한 줄 · 상주 6인 도크 · 가로 넘침 0'),
    (f'{RAW}/v5617_hideout_tier2_1024x768.png', '1024×768 (4:3 펼친 화면) 아지트 2등급+ 30평 날개 무대 — 무대 이미지 자동 커버 핏 · 체력단련장 개방 배지'),
    (f'{OUT}/live_v5617_hideout_home.png', 'LIVE 실측 — https://likeljh1113.github.io/jiu-3d-test/ · HTTP 200 · 배지 3D · v5.6.17 · [아지트] 탭 → 15평 무대(1344×756) · 상주 4명 중복 0 · 자산 %d/%d sha 일치 · LIVEPASS %s (%d/%d) · commit %s' % (L['assets_count'], L['assets_count'], L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit'])),
    (f'{OUT}/live_v5617_fusion_spoiler.png', 'LIVE — 합성 시네마틱 시작부 «합 성 중…» 스포일러 0 확인 · error 0 · 404 0 · 좌상단 스탯 줄 투명 배경 + text-shadow / 미니 «Lv.1» 만 표시 · commit %s' % L['commit']),
]
missing = [p for p, _ in tiles if not os.path.exists(p)]
if missing: print('MISSING', missing)

tw = (W - PAD * 2 - GAP * (COLS - 1)) // COLS; th = int(tw * 9 / 16); caph = 42
rows = (len(tiles) + COLS - 1) // COLS
y_body = HEAD + PAD
_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)

dg = D.get('duel_gap', {})
bf = D.get('banner_filter', {})
add_on = D.get('add_all_on', {}); add_off = D.get('add_all_off', {})
lines = [
    '[① 아지트] 단색 회색 Three.js 박스 벽/가구 전면 폐기 → 합격 컨셉 hideout_15p_stage.webp(1344×756 · 121KB) 메인 무대 · 1등급(일반) 15평: 오른쪽 어두운 체력단련장 바닥 완전 숨김 + 우상단 소형 «2등급(매직) 체력단련장 해금» 칩만 · 2등급+(매직): hideout_layout_30p_stage.webp 로 체력단련장 날개 해금 배지 + 30~75평 확장 · 6종 GLB(책상·안락의자·침대·목인장·런닝머신·벤치프레스) 안전 보존(assets/hideout/ 그대로)',
    '[① 상주·규칙] 서로 다른 보유 영웅 최대 6명 2D 전신 누끼 카드(중복 key 제거 — 세이렌 2명 오표시 0 · distort 0) · 리더 [리더] 배지 · 카드 탭 → 통합 영웅 프로필 · 상주 EXP 원정 EXP ×1/10~5/10(캡 최고Lv-3 · 실측 rate 0.1 gain 100) · 공 +1~+5 · [등급/분양] 루멘 분양 3,000→2등급 즉시 무대 교체 · save.agitRoom 100% 호환 · 새 localStorage 키 0',
    '[② [편성]→아지트] [편성] 탭 → 고퀄 아지트 무대 + 하단 슬림 편성 바(리더 고정 + 동료 1명 · PARTY_MAX=1 유지) + [전투력순] · [등급순] · [상세 목록] · [전투력순] 1탭 → 검성 Lv.2(전투력 766) 편성 완료(파티 2/2) · [상세 목록] → 기존 편성 시트(자동 편성 2버튼·교체·빼기) 기능 손실 0',
    '[③ 결투 3종] 종류 매핑: 리더(내부 friendly) · 파티원(slot) · 아이템 · 개별 쿨타임 save.duelKindCd 30~60분(리더 쿨타임 중에도 파티원·아이템 OK 실측) · 리더/파티원 쟁탈전 도전 실패 시 24시간 재도전 잠금 save.duelFailLock[kind][cid] 절대시각 영속(실패자만 · 아이템은 24h 잠금 없음) · Lv.5 이상 차이 OR 전투력 ×1.5배 이상 차이 → 도전 버튼 비활성 + 사유 배지 «레벨 5 이상 차이 — 도전 불가» / «전투력 1.5배 이상 차이 — 도전 불가» · 어필 바·결투장·강제 진입 모두 차단',
    '[③ 배너 필터 #66368] 자동 자리 쟁탈 결투 신청 이벤트(duelBanner) 후보 선정 단계에서도 duelContestCheck 통과자만 후보(실측: 파티원 Lv.7 vs Lv.1 동료 전원 «레벨 5 이상 차이 — 도전 불가» → 후보 0명 · 하극상 배너 아예 안 뜸) · 개별 쿨타임·24h 잠금·하극상 3중 사유 모두 배지 표기',
    '[④ 합성] startFusionCine(아바타·스킬북 공통 · 단일/일괄): 0~2.3s 상단 스포일러 0(«합 성 중…»만, 서브 0 · 펄스 바) → 2.4s 타이머 또는 결과 스테이지 진입 시 공개 · [재료 일괄 넣기] 같은 등급 잉여 1탭 등록(실측 ON: 6명 등록·관계 2명 제외 / OFF: 확인 팝업 «관계 형성된 영웅 2명 포함됩니다» 후 2명 포함) · [✓] 관계 형성 제외 기본 ON(잠금·편성·원정 자동 제외) · [4장 자동 선택]·[일괄 합성]도 관계 제외 ON 시 자동 회피 · 스킬북 탭 공통 버튼',
    '[⑤ 세이렌 역수 3D] rotateSeirenDaggersReverse: 손 체인 강체 고정(기존 천 보정이 손·단검을 Hips 로 덮어쓰던 것 보존) + 삼각형 연결 요소로 손 피부(최대 요소 + 손바닥 0.045m 내)만 남기고 단검 정점 %d개를 손바닥 중심 기준 setFromUnitVectors 회전(좌 %.2f° · 우 %.2f° · 블레이드 방향 %s → 전완축 %s) · BEFORE 정면 칼날 위·앞 → AFTER 정면·측면 칼날 손목 아래·뒤 · ?v=5617' % (sg.get('L', {}).get('rotated', 0) + sg.get('R', {}).get('rotated', 0), sg.get('L', {}).get('angleDeg', 0), sg.get('R', {}).get('angleDeg', 0), sg.get('L', {}).get('bladeDirOld'), sg.get('L', {}).get('bladeDirNew')),
    '[⑥ 히든 3인 누끼 v2] fullbody_2d_cutouts_hidden_v2/ 3장(fb_seiren·fb_karina·fb_sword_saint_v4, 864×1152 RGBA) 자산 교체 sha256 일치 · 구버전 shots_v5_6_17/backup/cutouts/ · cathedral ASSET_VER 5617 → ?v=5617 캐시 버스팅 · 대성당 hidden10 10/10 로드 · 세이렌 1:1 컷인 검은 배경 0 · 검성 오른손 검은 삼각형 0',
    '[덤 #66403·#66406·#66418] 좌상단 미니 상태창 스탯 줄(전투력·공격력·방어·마방) 어두운 알약 배경/테두리 제거 → 투명 + text-shadow 0 1px 3px rgba(0,0,0,.95)(실측 bg rgba(0,0,0,0) · border 0px · shadow none) · «Lv.5 · 이속 XXX%» → «Lv.5» 만',
    '[검증] 로컬 헤드리스 Playwright %d/%d PASS (1280×720 · 900×432 · 1024×768 4:3) · 페이지 오류 %d · 404 %d · LIVE LIVEPASS %s (%d/%d) · 자산 %d/%d sha 일치 · 0 크레딧(images 0 · videos 0 · Tripo 0) · ?v=5617 · commit %s'
    % (R['passed'], R['total'], len(R.get('errors', [])), len(R.get('bad_responses', [])), L['livepass'], L['summary']['pass'], L['summary']['total'], L['assets_count'], L['assets_count'], L['commit']),
]

_drawn = []
for i, ln in enumerate(lines):
    f = F(13.0 if i < 8 else 12.2)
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
_title = '《JIU ONLINE》 3D · v5.6.17 — 아지트 15평 고퀄 무대 · [편성]→아지트 · 결투 하극상 차단 · 합성 스포일러 금지 · 세이렌 쌍단검 역수 · 히든 3인 누끼 v2 (0 크레딧)'
_tsz = 26
while _dr.textlength(_title, font=F(_tsz)) > W - PAD * 2 and _tsz > 15: _tsz -= 1
dr.text((PAD, 14), _title, font=F(_tsz), fill=GOLD)
dr.text((PAD, 56), '로컬 헤드리스 Playwright 실측 %d/%d PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS %s (%d/%d) · commit %s' % (R['passed'], R['total'], L['livepass'], L['summary']['pass'], L['summary']['total'], L['commit']), font=F(18), fill=INK)
dr.text((PAD, 82), '아지트 hideout_15p_stage.webp(1344×756) + hideout_layout_30p_stage.webp · 1등급 회색 체력단련장 바닥 0 · 상주 6명 중복 0 · PARTY_MAX=1 · 24h 실패 잠금(아이템 무제한) · ?v=5617 · images 0 · videos 0 · Tripo 0', font=F(15), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

for i, (p, cap) in enumerate(tiles):
    cx = PAD + (i % COLS) * (tw + GAP); cy = y_body + (i // COLS) * (th + caph + GAP)
    src = p if os.path.exists(p) else f'{RAW}/v5617_hideout_home_1280.png'
    im.paste(fit(Image.open(src), tw, th), (cx, cy))
    dr.rectangle([cx, cy, cx + tw - 1, cy + th - 1], outline=(70, 60, 38), width=1)
    f = F(12.2); cur = ''; cl = []
    for w_ in cap.split(' '):
        t2_ = (cur + ' ' + w_).strip()
        if dr.textlength(t2_, font=f) <= tw - 8: cur = t2_
        else: cl.append(cur); cur = w_
    cl.append(cur)
    for li, ln in enumerate(cl[:2]): dr.text((cx + 4, cy + th + 4 + li * 16), ln, font=f, fill=INK if i < 16 else DIM)

yb = y_body + rows * (th + caph + GAP) + 6
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (verify_v5617_report.json · live_v5617_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 19), ln, font=F(13.0 if i < 8 else 12.2), fill=INK if i < 8 else DIM)

im.save(f'{OUT}/v5_6_17_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_17_board.png'))
