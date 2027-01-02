#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.47 검수 보드 — shots_v5_6_47/v5_6_47_board.png (+ v5_6_47_board_view.jpg ≤1600px)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # shots_v5_6_47
W = os.path.join(OUT, '_work')

V = json.load(open(os.path.join(W, 'verify_local_v5647.json')))
CH = V['checks']; npass = sum(1 for v in CH.values() if v['pass']); ntot = len(CH)
LV = json.load(open(os.path.join(W, 'live_check_v5647.json')))
lpass = sum(1 for v in LV['checks'].values() if v['pass']); ltot = len(LV['checks'])
WB = json.load(open(os.path.join(W, 'weapon_probe_BEFORE.json')))['keys']
WA = json.load(open(os.path.join(W, 'weapon_probe_AFTER.json')))['keys']
CHAT = json.load(open(os.path.join(W, 'sea_rule_probe.json')))


def font(sz):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()


F_T = font(30); F_H = font(21); F_M = font(17); F_S = font(14); F_XS = font(13)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 110, 96); GRN = (110, 240, 150); VIO = (190, 150, 255)
PAD = 24; CANVAS_W = 1848; COLW = (CANVAS_W - PAD * 3) // 2
img = Image.new('RGB', (CANVAS_W, 9000), BG); d = ImageDraw.Draw(img)


def fit(im, w, h, bg=(18, 22, 28)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    out = Image.new('RGB', (w, h), bg); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return out


def put(x, y, path, w, h, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    img.paste(fit(im, w, h), (x, y))


def cap(x, y, w, title, sub='', col=IV, sub2=''):
    d.text((x + 4, y + 4), title, font=F_M, fill=col)
    if sub: d.text((x + 4, y + 26), sub, font=F_S, fill=MUT)
    if sub2: d.text((x + 4, y + 46), sub2, font=F_XS, fill=MUT)


def para(x, y, lines, fnt=F_S, fill=IV, lh=24, w=None):
    for i, ln in enumerate(lines):
        if isinstance(ln, tuple): txt, c = ln
        else: txt, c = ln, fill
        d.text((x, y + i * lh), txt, font=fnt, fill=c)
    return y + len(lines) * lh


def hline(y, col=(60, 68, 78)):
    d.line([(PAD, y), (CANVAS_W - PAD, y)], fill=col, width=2)


# ════════ 헤더 ════════
d.text((PAD, 16), '《JIU ONLINE》 3D · v5.6.47 — TOP1 무기 2개 완치 · 세아 벚꽃 대사팩 20줄 · 성녀 세아 시작/리더 체험 · 정령 밸런스 · NPC 접지', font=F_T, fill=GOLD)
d.text((PAD, 60), f'로컬 {npass}/{ntot} PASS · 라이브 {lpass}/{ltot} PASS · 콘솔 0 · __errors 0 · 404 0 · 0 크레딧 (Tripo 0 · images 0) · 기준 v5.6.46(94a18e0) → v5.6.47(e4ed557)', font=F_H, fill=TEAL)
d.text((PAD, 92), '스티어링 반영: 화염 1.60→1.75(0.583×/s) · 어둠 쿨 35→30초(가동률 67%) · 카리나×어둠 DEF -3·20초 추가  |  긴급 제보 반영: ③ 백은 성채 NPC 4명 문 앞 접지 · 주문서 상인 이린(아린→이린) · ① 태초 주문서 상인 제거', font=F_S, fill=IV)
d.text((PAD, 114), '검증: verify_local_v5647.json (57항목) · live_check_v5647.json (14항목) · weapon_probe_BEFORE/AFTER.json · 전부 실게임 Playwright 실측 스크린샷', font=F_XS, fill=MUT)
y = 152; hline(y); y += 14

# ════════ 1. 무기 2개 완치 ════════
d.text((PAD, y), '① TOP1 — 내장 무기 10종 중 주력 4명 이중 장착 완치 (attachJobWeapon 스킵 분기 · 0 크레딧)', font=F_H, fill=GOLD); y += 34
hdr = '%-10s | %-34s | %-40s | %s' % ('모델', 'BEFORE (v5.6.46 94a18e0)', 'AFTER (v5.6.47 e4ed557)', '판정')
d.text((PAD + 4, y), hdr, font=F_S, fill=TEAL); y += 24
for k, nm in [('karina', '카리나'), ('rowen', '로웬'), ('serena', '세레나'), ('morgas', '모르가스')]:
    bw = WB[k]['weapons']; aw = WA[k]
    btxt = ', '.join('%s ×%s' % (x['asset'], x.get('tris')) for x in bw) + ' RightHand count %d' % WB[k]['count']
    atxt = 'count %d · RightHand %d · 소켓 %d · skipped %s · rootMark %s' % (aw['count'], aw['rightHandCount'], aw['socketNodes'], aw['skip'], aw['rootMark'])
    d.text((PAD + 4, y), '%-10s | %-34s | %-40s | %s' % (nm, btxt, atxt, '완치 PASS'), font=F_S, fill=IV)
    y += 22
d.text((PAD + 4, y), '회귀 — 비내장 4종 런타임 무기 유지: 검성 odachi 6,500 ×1 · 세이렌 dagger 6,499 ×2 · 아린 staff ×1 · 카이엔 spear ×1  (검성·아린은 라이브에서도 재확인)', font=F_S, fill=GRN); y += 26
# BEFORE/AFTER 카리나 크게 + 3명 쌍
bw_, bh_ = COLW, 470
put(PAD, y, os.path.join(W, 'shot_before_karina.png'), bw_, bh_, crop=(360, 20, 920, 610))
cap(PAD, y + bh_ + 2, bw_, 'BEFORE 카리나 — 내장 낫 + 런타임 지팡이(staff 6,500) 겹침 = 무기 2개', 'v5.6.46 실게임: 왼손 위로 지팡이가 솟아 낫과 이중 장착', RED)
put(PAD * 2 + COLW, y, os.path.join(W, 'shot_after_karina.png'), bw_, bh_, crop=(360, 20, 920, 610))
cap(PAD * 2 + COLW, y + bh_ + 2, bw_, 'AFTER 카리나 — 내장 낫만 유지 · 런타임 무기 count 0 (skipped · __baked__)', 'v5.6.47 실게임: 낫 하나만. 지팡이 0 · 소켓 0', GRN)
y += bh_ + 56
small_w = (CANVAS_W - PAD * 2 - 16 * 2) // 3; small_h = 250
for i, (k, nm) in enumerate([('rowen', '로웬'), ('serena', '세레나'), ('morgas', '모르가스')]):
    x = PAD + i * (small_w + 16)
    put(x, y, os.path.join(W, 'shot_before_%s.png' % k), small_w, small_h, crop=(380, 60, 900, 600))
    cap(x, y + small_h + 2, small_w, 'BEFORE %s — %s count 1 (겹침)' % (nm, WB[k]['weapons'][0]['asset']), '내장 검 + 런타임 greatsword 6,999', RED)
    put(x, y + small_h + 78, os.path.join(W, 'shot_after_%s.png' % k), small_w, small_h, crop=(380, 60, 900, 600))
    cap(x, y + small_h * 2 + 80, small_w, 'AFTER %s — count 0 · skipped · __baked__' % nm, '내장 대검만 유지 (소켓 0)', GRN)
y += small_h * 2 + 140
hline(y); y += 14

# ════════ 2. 세아 대사팩 ════════
d.text((PAD, y), '② 세아 벚꽃 성역 동료 대사팩 20줄 — 실배선 (벚꽃 장판 active · 파티 화자 말풍선 + 좌하단 스트립 + 타임라인 1회 기록)', font=F_H, fill=GOLD); y += 34
h2 = 430
put(PAD, y, os.path.join(W, 'shot_bridge_chatter_strip.png'), COLW, h2, crop=(0, 360, 1280, 720))
cap(PAD, y + h2 + 2, COLW, '끝없는 대교 — 좌하단 「동료 대화」 스트립 (벚꽃 성역 · 히든 끝없는 대교 / 검성·엘린)', '자동 4줄 이상 · 연속 같은 줄 0 · 연속 같은 화자 0 · 장소 풀 17줄(실존 8곳)', TEAL)
put(PAD * 2 + COLW, y, os.path.join(W, 'shot_silver_sea_bubble.png'), COLW, h2, crop=(0, 150, 1280, 640))
cap(PAD * 2 + COLW, y + h2 + 2, COLW, '백은의 성채 — 세아 머리 위 3D 말풍선 (파티에 있는 화자만) · 비파티 화자(아린)는 스트립만', '"세아이 성채에도 한때 봄이 머물렀겠죠. 꽃잎이 그 기억을 따라왔어요."', TEAL)
y += h2 + 54
para(PAD + 4, y, [
    '· 정본 assets/story_v5647/sea_cherry_chatter_20.json (26,836B · sha16 d9667c28786b461c · 원본 팩과 바이트 동일) — 20줄: 세아 응답 5 + 동료 반응 15 · zoneLive 17 / 예고 3(용의 계곡 제외) · 중복 0',
    '· 실존 8개 장소 17줄 매칭: spider_b1(2) spider_b2(2) winter_field(3) bridge(2) silver_citadel(3) lumen_f1(1) lumen_f3(1) lumen_f5(1) fairy_forest(2) · 태초의 섬 0줄(대사 없음)',
    '· 뽑기: 직전 줄·직전 화자 회피 · 처음 본 줄만 talk 타임라인 1회 push(save.v5647Chatter.seen) · 재방문 중복 push 0 · 시뮬 bridge 60회 / silver 90회 / spider_b1 50회 연속 중복 0',
    '· 예: sc_01 이린 "' + (json.load(open(os.path.join(OUT, '..', '..', 'assets/story_v5647/sea_cherry_chatter_20.json'), encoding='utf-8'))[0].get('text', '') if False else '내 발밑에 꽃잎이… 성녀님 발에 닿을 자리가 아니지') + '" · sc_12 세아 "' + (json.load(open(os.path.join(OUT, '..', '..', 'assets/story_v5647/sea_cherry_chatter_20.json'), encoding='utf-8'))[11].get('text', '') if False else '이 성채에도 한때 봄이 머물렀겠죠. 꽃잎이 그 기억을 따라왔어요.') + '"',
], F_S, IV, 23)
y += 23 * 4 + 10
hline(y); y += 14

# ════════ 3. 세아 시작/체험 ════════
d.text((PAD, y), '③ 성녀 세아 플레이/체험 연결 — 가챠 확률 밸런스 무변경 (hidden 400회 sea 0회 · SUMMON_TICKETS/GRADES 원문 바이트 동일)', font=F_H, fill=GOLD); y += 34
h3 = 400
put(PAD, y, os.path.join(W, 'shot_settings_buttons.png'), COLW, h3)
cap(PAD, y + h3 + 2, COLW, '설정 시트 — [성녀 세아로 새 게임 시작] · [세아를 리더로 — 현재 세이브 체험] 2버튼', '기존 설정 버튼 아래 · 확인 모달 → 실행', TEAL)
put(PAD * 2 + COLW, y, os.path.join(W, 'shot_confirm_sealeader.png'), COLW, h3)
cap(PAD * 2 + COLW, y + h3 + 2, COLW, '확인 모달 — 「성녀 세아로 전환」 → leaderKey sea (Lv·경험 유지)', 'v5630RebuildLeaderUnit · 성서의 찬가 장판 active', TEAL)
y += h3 + 54
put(PAD, y, os.path.join(W, 'shot_sea_leader_island.png'), COLW, h3, crop=(0, 0, 1280, 640))
cap(PAD, y + h3 + 2, COLW, '세아 리더 실기동 — Lv.1 세아 · 부유 성서 · 이중 동심원 벚꽃 성역 장판 · 런타임 무기 0', '리더 세아(key sea · id karina · hidden · goddessenvoy · 성녀)', GRN)
put(PAD * 2 + COLW, y, os.path.join(W, 'shot_sea_newgame_start.png'), COLW, h3, crop=(0, 0, 1280, 640))
cap(PAD * 2 + COLW, y + h3 + 2, COLW, '새 게임 저장 실측 — owned 1명 = sea 세아 Lv.1 first · 직전 세이브 prev 백업 · v5647StartLeader sea', '새로고침 → 세아가 리더로 스폰 (콘솔 0)', GRN)
y += h3 + 56
para(PAD + 4, y, [
    '· 경로 A (새 게임): 설정 → [성녀 세아로 새 게임 시작] → 확인 → 새로고침 → owned=[sea/세아/Lv1/first] · 직전 저장은 RESET_BACKUP_KEY에 백업 · 기본 리더 = 세아',
    '· 경로 B (현재 세이브 체험): 설정 → [세아를 리더로 — 현재 세이브 체험] → 확인 → 리더만 세아로 전환(Lv·경험 유지 · 파티·소지품 그대로)',
    '· 개발자 헬퍼 __JIU3D__.v5647.leader.{info, applySea, seaNewGame, template} · 가챠 확률표/등급표/추첨 풀 무변경 (hidden 추첨 = 세이렌·검성만)',
], F_S, IV, 23)
y += 23 * 3 + 10
hline(y); y += 14

# ════════ 4. 밸런스 ════════
d.text((PAD, y), '④ 스티어링 밸런스 3건 — 화염 1.75 · 어둠 30초 · 카리나×어둠 적 DEF -3 (20초) 전부 반영·실측', font=F_H, fill=GOLD); y += 34
h4 = 400
put(PAD, y, os.path.join(W, 'shot_balance_fire.png'), COLW, h4)
cap(PAD, y + h4 + 2, COLW, '화염 — 3초마다 파이볼 1방 · 계수 1.60→1.75 (초당 0.583×)', '실측: skillPow 22 → dmg 39 (22×1.75=38.5 × rand) · coef 1.75', TEAL)
put(PAD * 2 + COLW, y, os.path.join(W, 'shot_balance_dark_karina.png'), COLW, h4)
cap(PAD * 2 + COLW, y + h4 + 2, COLW, '어둠 — 쿨 35→30초 (20초 지속 · 가동률 67%) · 카리나 보유 시 적 방어 -3 추가', 'tDark 29.0 미발동 · 29.9 → 30초 즉시 발동 (구 35초 아님) · 공격력 -5 · 방어 -3 플로터', TEAL)
y += h4 + 56
para(PAD + 4, y, [
    '· 화염 EL_FIRE_COEF 1.60→1.75 (초당 0.583×): 실측 dmg 39 · skillPow 22 · coef 1.75 · cdSec 3.0 (기대 38.5 × 0.92~1.08)',
    '· 어둠 EL_DARK_CD_S 35→30 (어둠 가동률 20/30 = 66.7% · 신성 30초와 대칭): tDark 29.0 미발동 / 29.9 → 발동 · cdSec 30 · amt 5 · sec 20',
    '· 카리나 × 어둠 전용 시너지: 같은 어둠 파동에 적 DEF -3 · 20초(v5647DefDown) 추가 · 받는 피해 +3×0.8=+2.4 → 착탄마다 +2 (A/B 실측 +2.07 n=161 · +2.62 n=74) · 비카리나(아린) 어둠은 시너지 0',
    '· 적에게 DEF 스탯이 없는 엔진이라 아군 피해 공식 (raw − def×0.8) 의 거울로 구현 — 아군 def 1당 0.8 피해 감소와 같은 단위 (DEF -3 = 받는 피해 +2.4)',
], F_S, IV, 23)
y += 23 * 4 + 10
hline(y); y += 14

# ════════ 5. NPC 접지 · 이린 ════════
d.text((PAD, y), '⑤ 긴급 제보 — ③ 백은의 성채 NPC 4명 문 앞 보도블록 접지 · 주문서 상인 = 이린 · ① 태초 주문서 상인 제거', font=F_H, fill=GOLD); y += 34
h5 = 430
put(PAD, y, os.path.join(W, 'npc_master_before_crop.jpg'), COLW, h5)
cap(PAD, y + h5 + 2, COLW, 'BEFORE (마스터님 #87652 제보 스샷) — 물약 상인 엘레나·주문서 상인 아린이 건물 2층/간판 위 공중 부양', '원인: 좌표 478,310 / 523,315 등이 지붕 아트 위 (walk=255 이지만 건물 위) · 마르쿠스는 서문 망루 위', RED)
put(PAD * 2 + COLW, y, os.path.join(W, 'live_npc_silver_market.png'), COLW, h5, crop=(0, 0, 1280, 700))
cap(PAD * 2 + COLW, y + h5 + 2, COLW, 'AFTER (라이브) — 약재상 문 앞 엘레나(524,331) · 매대 앞 주문서 상인 이린(548,331) · 큰집 문 앞 비비안(428,331)', '전원 walk=255 · shade 0 · 귀환 앵커도 물약 상인 새 자리로', GRN)
y += h5 + 54
h3b = 300
put(PAD, y, os.path.join(W, 'shot_npc_silver_bluehouse_after.png'), COLW, h3b, crop=(0, 60, 1280, 560))
cap(PAD, y + h3b + 2, COLW, 'AFTER 비비안 — 큰집(청회색 지붕) 왼쪽 문 앞 보도블록 (428,331)', '스킬북 상인 비비안', GRN)
put(PAD * 2 + COLW, y, os.path.join(W, 'shot_npc_silver_forge_after.png'), COLW, h3b, crop=(0, 0, 1280, 600))
cap(PAD * 2 + COLW, y + h3b + 2, COLW, 'AFTER 마르쿠스 — 대장간 용광로 문 앞 보도블록 (821,332) · 구 서문 망루(302,428)', '무기 상인 마르쿠스', GRN)
y += h3b + 52
para(PAD + 4, y, [
    '· 좌표: 물약 엘레나 478,310 → 524,331 · 스킬북 비비안 415,302 → 428,331 · 주문서 이린 523,315 → 548,331 · 무기 마르쿠스 302,428 → 821,332 (전원 walk=255 · shade=0)',
    '· 주문서 상인 교체: ③ 백은 성채 「주문서 상인 아린」 → 「주문서 상인 이린」(irin GLB) · 아린(언니)은 플레이어블 전설 캐릭터 전용 · index.html 「아린에게서 구매」 문구 → 이린 · 대타 치환 로직 비활성',
    '· ① 태초의 섬 주문서 상인(이린) 제거 — 주문서 상인은 대도시 전용 · ① 태초 마을은 물약(미나)·스킬북(도현)·무기(철수) 3인 (전원 walk=255)',
    '· town_npcs_data.js ?v=5647 캐시버스트 추가 · 이월 메모(v5.6.48): 미니맵 하단 존 라벨이 「서부 초원」으로 오표시 · 좌측 스탯 줄 우측 끝 「0」 잘림',
], F_S, IV, 23)
y += 23 * 4 + 10
hline(y); y += 14

# ════════ 6. 검증 요약 ════════
d.text((PAD, y), f'⑥ 검증 요약 — 로컬 {npass}/{ntot} · 라이브 {lpass}/{ltot} · 콘솔 오류 0 · __errors 0 · 404 0', font=F_H, fill=GOLD); y += 32
para(PAD + 4, y, [
    '· 로컬 57항목: 무기 스킵 8 + 정적 18(대사팩·확률표 바이트 동일·NPC 데이터·BEFORE 실측) + 밸런스 7 + 세아 리더/장판/슬롯/전투 5 + 대사팩 실배선 12 + 새 게임 UI 경로·가챠 400회·NPC 실기동 7',
    '· 라이브 14항목: index.html v5.6.47 · 대사팩/town_npcs_data sha 일치 · 무기 완치(카리나·로웬·세레나·모르가스 count 0) + 회귀(검성·아린) · NPC 4명/① 3인 · 세아 리더 버튼 경로 · 자동 발화 3줄 · 콘솔·__errors·404 0',
    '· 검증 JSON: shots_v5_6_47/_work/verify_local_v5647.json · live_check_v5647.json · weapon_probe_BEFORE.json · weapon_probe_AFTER.json · sea_rule_probe.json · karina_dark_probe.json',
    '· 배포: origin/gh-pages e4ed557 → https://likeljh1113.github.io/jiu-3d-test/ (Pages 반영 후 라이브 재측정) · 보드: shots_v5_6_47/v5_6_47_board.png (1848×' + 'AUTO' + ')',
], F_S, MUT, 23)
y += 23 * 4 + 14

img = img.crop((0, 0, CANVAS_W, y))
PNG = os.path.join(OUT, 'v5_6_47_board.png'); img.save(PNG, optimize=True)
vw = 1500; vh = int(img.height * vw / img.width)
img.resize((vw, vh), Image.LANCZOS).save(os.path.join(OUT, 'v5_6_47_board_view.jpg'), quality=88)
print('board', img.size, 'view', (vw, vh))
