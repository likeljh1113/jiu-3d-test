#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.50 검수 보드 — shots_v5_6_50/v5_6_50_board.png (+ v5_6_50_board_view.jpg, 가로 1600px)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(OUT, '_work')
RAW = os.path.join(W, 'raw')

def font(sz):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

F_T = font(20); F_H = font(17); F_M = font(14); F_S = font(12); F_XS = font(11)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 120, 105); GRN = (110, 240, 150); VIO = (190, 150, 255); BLU = (120, 180, 255)
W_C = 1600; PAD = 16; IW = (W_C - PAD * 4) // 3   # 3 images per row
IH = int(IW * 0.68)
img = Image.new('RGB', (W_C, 12000), BG); d = ImageDraw.Draw(img)

def san(t): return str(t)
def fit(im, w, h, bg=(18, 22, 28)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    out = Image.new('RGB', (w, h), bg); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return out
def put(x, y, im, w, h):
    if isinstance(im, str): im = Image.open(im)
    img.paste(fit(im, w, h), (int(x), int(y)))
def crop(path, box):
    im = Image.open(path).convert('RGB')
    return im.crop(box)
def para(x, y, lines, fnt=F_S, fill=IV, lh=18):
    for i, ln in enumerate(lines):
        txt, c = (ln if isinstance(ln, tuple) else (ln, fill))
        d.text((x, y + i * lh), san(txt), font=fnt, fill=c)
    return y + len(lines) * lh
def header(y, title, sub=None):
    d.rectangle([0, y, W_C, y + 28], fill=(22, 30, 40))
    d.text((PAD, y + 5), title[:118], font=F_H, fill=GOLD)
    y2 = y + 32
    if sub:
        d.text((PAD + 2, y2), sub[:190], font=F_XS, fill=TEAL); y2 += 17
    return y2 + 2

y = 8
d.text((PAD, y), '《JIU ONLINE》 3D · v5.6.50 — CC0 Quaternius UAL 26본 모캡(74종) · 빙룡/화룡 드래곤 본 모션 · 어미거미/여왕개미 리깅 · 초반 P0 가드 · 3단계 도로 우선 A* · 0 크레딧', font=F_T, fill=GOLD)
y += 36
d.text((PAD, y), '로컬 검증 PASS · 라이브(GitHub Pages) 19/19 PASS · 콘솔 0 · __errors 0 · 404 0 · title/badge v5.6.50 · ?v=5650 · commit 549abb7 · Tripo 0 · images 0', font=F_S, fill=MUT)
y += 24

# ── 1) CC0 UAL 모캡 ──
y = header(y, '① CC0 Quaternius UAL 33클립 — 휴머노이드 76키 중 74종 바인딩(각 33클립) · 예외 2종(rowen 162.1°·lulu_v5 149.2°) 절차 폴백', 'AnimationMixer 공유 · T-포즈 캘리브레이션 · 월드델타 리타겟 · UAL 없는 슬롯(knockback/stun/recall/spawn_roar/boss_telegraph/drink_potion) 절차 폴백')
y = para(PAD, y, [
    ('[실게임 감상 프리즈 실측] garent run 76.3°(RightUpLeg) · attack_1 152.4°(RightForeArm) · dodge 155.0°(Hips) · death 127.5°(LeftForeArm) | karina run 74.5° · attack_1 154.0°', TEAL),
    ('sea attack_1 156.9°(RightForeArm) · run 64.5° | normal01_m run 82.2°(RightUpLeg) · attack_1 153.8° | goblin 72.5° · kobalt 76.3° · skeleton 90.7° · skeleton_soldier 94.2°', TEAL),
    ('morgas_boss 73.6°/153.7° · venom_ghoul 83.8° · tomb_warden 75.5° · briar_golem 71.5° · imp_blacksmith 73.9° · lizardman_spearman 68.6° · minotaur 65.0° · abyssal_ogre_king 69.0° · frost_crystal_golem 60.9° · snowfield_troll 61.9° · white_yeti 65.3° (검수 통과)', TEAL),
    ('BEFORE v5.6.49: 전신 절차 포즈(v5649 17종)만 — UAL 모캡 클립 0종', MUT),
], F_XS, lh=16)
y += 4
row = [('ual_garent_run.png', (430, 130, 850, 420)), ('ual_karina_run.png', (430, 120, 850, 420)), ('ual_sea_attack1.png', (430, 120, 850, 420)),
       ('ual_garent_attack1.png', (430, 110, 850, 420)), ('ual_garent_dodge.png', (430, 200, 850, 480)), ('ual_garent_death.png', (400, 210, 880, 500)),
       ('ual_normal_run.png', (430, 120, 850, 420)), ('ual_karina_attack1.png', (430, 110, 850, 430)), ('ual_normal_attack1.png', (430, 110, 850, 430))]
for i, (fn, box) in enumerate(row):
    cx = PAD + (i % 3) * (IW + PAD); cy = y + (i // 3) * (IH + 22)
    put(cx, cy, crop(os.path.join(RAW, fn), box), IW, IH)
    lab = fn.replace('ual_', '').replace('.png', '')
    d.text((cx + 4, cy + IH + 3), lab, font=F_XS, fill=MUT)
y += 3 * (IH + 22) + 2
# shoulder zoom 눈검수 (카리나 · 세아)
zs = [('zoom_ual_karina_run.jpg', 'karina run — 어깨 twist 정상(찢김 0)'), ('zoom_ual_sea_attack1.jpg', 'sea attack_1 — 어깨·케이프 0mm 깨짐 0'), ('ual_goblin_run.png', 'goblin run (스윙 125° 화이트리스트)')]
zpath = [os.path.join(RAW, zs[0][0]), os.path.join(RAW, zs[1][0]), None]
zw = 250
for i in range(3):
    cx = PAD + i * (zw + PAD)
    if i < 2:
        put(cx, y, zpath[i], zw, zw)
    else:
        put(cx, y, crop(os.path.join(RAW, 'ual_goblin_run.png'), (500, 160, 800, 460)), zw, zw)
    d.text((cx + 2, y + zw + 2), zs[i][1], font=F_XS, fill=TEAL)
para(PAD + 3 * (zw + PAD) + 8, y + 6, [
    '어깨 twist 눈검수 (게임사급 기준):',
    '· karina(스윙 110.9°) · sea(176.1°) 둘 다 UAL run/attack_1에서',
    '  어깨·겨드랑이 메시 찢김·뒤틀림 0 — 화이트리스트 유지',
    '· 세아 v6 케이프 재가중(Spine2/1/0) 0mm 유지',
    '· rowen(162.1°) · lulu_v5(149.2°)는 자동 제외 → 절차 폴백',
    '· 스윙 100° 초과 19종은 개별 실게임 캡처 검수 후 화이트리스트',
], F_XS, IV, lh=17)
y += zw + 22

# ── 2) 빙룡 · 화룡 ──
y = header(y, '② 빙룡(101본) · 화룡(51본) 전용 드래곤 본 모션 (#89125) — BEFORE 0.0°(정지) → AFTER 실측', '날갯짓(Wing 좌우 박동) · 목/머리 스웨이 · 꼬리 위상차 파동 · spawn_roar/boss_telegraph 턱·목 젖히기 · 그로기 숙임')
y = para(PAD, y, [
    ('BEFORE(v5.6.49): poseKarina가 Hips 조기 반환 → 드래곤 본 각도 변화 0.0° (101본·51본 모두 정지, "그림이 움직이던데")', RED),
    ('AFTER 빙룡 spawn_roar p=0.53: bone39/bone53(날개 좌우) 37.47° · tripoSpine0 17.67° · tripoTail9 13.41° · tripoTail8 9.81° · tripoTail4 9.34° — 가동 본 54개 (전신 70본)', TEAL),
    ('AFTER 빙룡 boss_telegraph p=0.83: bone39/bone53 35.86° · tripoSpine0 18.76° · bone40/bone54(전완) 10.72° · bone15(앞다리) 10.51°', TEAL),
    ('AFTER 화룡 spawn_roar p=0.62: bone17/bone28(날개) 36.19° · tripoSpine0 16.52° · tripoSpine2 14.55° · bone49(꼬리) 8.69° · tripoSpine1 8.49° — 가동 본 34개 (전신 51본)', TEAL),
    ('AFTER 화룡 boss_telegraph p=0.94: bone17/bone28 22.29° · bone18/bone29 14.37° · tripoSpine0 8.84° · bone50 7.78° | ※ 빙룡·화룡 모두 턱 전용 본 없음 → Head_3~6 스내웃 굽힘으로 입 벌림 표현', TEAL),
], F_XS, lh=16)
y += 4
dr = [('cr_winter_boss_dragon_idle.png', (600, 30, 1240, 520), '빙룡 spawn_roar — 날개 37.47°'),
      ('cr_winter_boss_dragon_windup.png', (600, 30, 1240, 520), '빙룡 boss_telegraph — 35.86°'),
      ('cr_fire_dragon_idle.png', (600, 20, 1240, 520), '화룡 spawn_roar — 날개 36.19°'),
      ('cr_fire_dragon_windup.png', (600, 20, 1240, 520), '화룡 boss_telegraph — 22.29°')]
for i, (fn, box, lab) in enumerate(dr):
    cx = PAD + (i % 3) * (IW + PAD); cy = y + (i // 3) * (IH + 22)
    put(cx, cy, crop(os.path.join(RAW, fn), box), IW, IH)
    d.text((cx + 4, cy + IH + 3), lab, font=F_XS, fill=MUT)
y += 2 * (IH + 22) + 2

# ── 3) 어미거미 · 여왕개미 ──
y = header(y, '③ 어미거미(46본 · 0.95MB) · 여왕개미(52본 · 0.88MB) 리깅 GLB 교체 투입 (#89095)', 'world_scale ×1.0198/×1.0207 보정(base 1.688→1.7214 / 1.625→1.6586 · nativeH 0.723→0.7086 / 1.000→0.9797) · RIGGED_KEYS 82키')
y = para(PAD, y, [
    ('AFTER 어미거미 spawn_roar p=0.73: tripo1LeftLimb0 31.69° · tripo0LeftLimb0 31.63° · tripo0RightLimb0 31.31° · tripo1RightLimb0 31.06° · 경절(tibia) 15.7° — 다리 8개 중 8개 가동(40본) · attack windup tripo0LeftLimb0 34.37° (앞다리 들기)', TEAL),
    ('AFTER 여왕개미 spawn_roar p=0.74: tripo0RightLimb0 30.75° · tripo0LeftLimb0 29.92° · 경절 15.2° · tripo1RightLimb0 14.49° — 다리 6개 가동(34본) · attack windup tripo0RightLimb0 27.76° · tripo1RightLimb0 23.89° · 복부 tripoSpine4 가동', TEAL),
    ('BEFORE(v5.6.49): 정적 비리깅 GLB(19406/19412 tris · 절차적 스쿼시·크롤만) → 본 모션 0.0°', RED),
], F_XS, lh=16)
y += 4
sp = [('cr_abyssal_broodmother_boss_idle.png', (790, 270, 1060, 500), '어미거미 — 다리 8개 31.7°'),
      ('cr_abyssal_broodmother_boss_windup.png', (790, 270, 1060, 500), '어미거미 attack — 앞다리 34.4°'),
      ('cr_amber_queen_ant_boss_idle.png', (790, 270, 1060, 500), '여왕개미 — 다리 30.8°'),
      ('cr_amber_queen_ant_boss_windup.png', (790, 270, 1060, 500), '여왕개미 attack — 27.8°')]
for i, (fn, box, lab) in enumerate(sp):
    cx = PAD + (i % 3) * (IW + PAD); cy = y + (i // 3) * (IH + 22)
    put(cx, cy, crop(os.path.join(RAW, fn), box), IW, IH)
    d.text((cx + 4, cy + IH + 3), lab, font=F_XS, fill=MUT)
y += 2 * (IH + 22) + 2

# ── 4) 초반 P0 + 상점 개방 + 도트힐 ──
y = header(y, '④ 초반 P0(#89299/#89304) · 상점 개방(#89325) · 성녀 세아 도트힐(#89389/#89391) 실측', '스타터 지급 · 무자본 가드 · NPC 충돌 0 · 상점 반경 개방')
tx = [
    ('【초반 스타터 — 새 게임 전용】', GOLD),
    ('defaultSaveV5: 루멘 0→500 · 빨간 물약 15→50 · 귀환 주문서 0→5', IV),
    ('실측 v5650.p0.starter(): lumen 500 · red 50 · clear 10 · green 5 · returnScrolls 5', TEAL),
    ('', IV),
    ('【무자본 물약 구매 실패 가드 — 실게임 FSM 실측】', GOLD),
    ('0.3s trigger(hp_low) → 9.5s arrive_potion(0.64) → 10.4s restock_potions bought 0', IV),
    ('→ broke_guard: healed 1 · cd 15초 · zone pier_meadow(부두 초원 Lv.1~3)', IV),
    ('→ 12.6s idle · autoReturnCd 12.9(15초 쿨) · 자동 이동 부두 초원(3단계 도로 79.8% · 23 wp)', TEAL),
    ('이동 시간 63s→9.2s (3단계 A* 성능 최적화 742ms→60ms)', TEAL),
    ('', IV),
    ('【상점 주변 개방 #89325】', GOLD),
    ('· townNpcEnsure COLLIDERS.push 제거 → colAt(상점 NPC)=col:false', IV),
    ('  리더가 NPC 정좌표(3.8,95.16)에 그대로 서기 가능(실측)', IV),
    ('· island walkable_mask 상점 3곳 반경 2.34wu 소형 접지선 6426px → walk=255', IV),
    ('  (물약 베스 · 스킬북 톰 · 무기 보브) · MASK ver 5644→5650', IV),
    ('· 상점 NPC 이름표 박스 테두리 제거(.plate.npc .pl-top border transparent)', IV),
    ('· 건물 본체·바다 등 대형 구조물 walk=0 유지', MUT),
]
py = para(PAD, y, tx, F_XS, IV, lh=16.5)
put(PAD + 640, y, crop(os.path.join(RAW, 'npc_stand_on.png'), (360, 180, 920, 540)), 420, 250)
d.text((PAD + 644, y + 252), '리더가 물약 상인 베스 정좌표에 겹쳐 섬 (col:false)', font=F_XS, fill=TEAL)
put(PAD + 1072, y, crop(os.path.join(RAW, 'p0_broke_guard.png'), (360, 150, 920, 520)), 420, 250)
d.text((PAD + 1076, y + 252), 'broke_guard 발동 순간 — 회복 토스트·이동', font=F_XS, fill=TEAL)
y = max(py, y + 280) + 4

# ── 5) 도트힐 ──
y = header(y, '⑤ 성녀 세아 「성서의 찬가」 3초 도트힐 — 실게임 자동 틱 실측 (#89389/#89391): 정상 작동 확인', 'AURA_RADIUS_M 5 / AURA_INNER_M 3 (focus 시 ×0.6 = 3m) · 본인 5%/3% · 아군 3%/1.5% · HEAL_TICK_S 3')
y = para(PAD, y, [
    ('실측 (리더=세아, debugHpAll 30% → 자동 틱 폴링): TICK1 34→38 (+4, 3.0s) · TICK2 52→56 (+4) · TICK3 60→64 (+4) — 틱 간격 3020ms/2994ms = 3.0초 주기', TEAL),
    ('회복 플로터 실측: floaters [{"text":"+4","cls":"floater heal"}] · zone inner3m · pctPct 5 · hpMax 72 · healed 4  |  focus(3m) healNow: hpBefore 25→29 (+4) rOuterM 3.0 focused true', TEAL),
    ('결론: 축소·조건 버그 0 — 기존 로직(v5646AuraHeal) 정상. 부가로 낡은 debug API A.auraInfo()는 null.material 예외(게임 로직 무관, 미수정 기록)', MUT),
], F_XS, lh=16)
y += 2
put(PAD, y, crop(os.path.join(RAW, 'aura_heal_tick.png'), (360, 140, 920, 520)), 420, 250)
put(PAD + 440, y, crop(os.path.join(RAW, 'aura_heal_now.png'), (360, 140, 920, 520)), 420, 250)
y += 258

# ── 6) 3단계 도로 우선 A* ──
y = header(y, '⑥ 3단계 도로 우선 A* (#89335 · #89346 · #89363) — island · bridge · highway · silver_citadel 전 주력 맵 도로 그리드', '① 숲→최인접 도로(장애물만 회피) ② 도로 0.15× vs 오프로드 4.0× (26.7배) · 지름길 컷팅 0 ③ 도로→목적지 최단')
y = para(PAD, y, [
    ('NAV_COST_VAL [0, 0.15, 1.0, 1.35, 3.0, 999] → [0, 0.15, 4.0, 0.45, 12.0, 999] · roado only A*(휴리스틱 0.35) · string pull 윈도 10셀 + SegStaysRoad(off ≤2% & avg ≤0.40)', IV),
    ('BEFORE(v5.6.49) → AFTER(v5.6.50) 실제 장거리 경로 프로브 (v5649.pathProbe 동일 측정):', GOLD),
    ('  · island 타운(0,102)→포탈(-16.91,29.75):  50.9% → 84.8~84.9%  (3wp·77.5wu 절단 → 59wp·129.2wu · ms 26.6)', TEAL),
    ('  · island 부두초원→유적지:  54.9% → 85.8%  (stage1+2+3 전부 발동 · 76wp·185.9wu)', TEAL),
    ('  · silver_citadel to_highway→to_cherry_path:  0%(그리드 없음) → 89.9%  (37wp·117.3wu · 그리드 40.7% 도로)', TEAL),
    ('  · bridge to_island→to_gateway:  0% → 100.0%  (12wp · 그리드 22.0% 도로)', TEAL),
    ('  · highway to_island→to_citadel:  0% → 100.0%  (17wp · 그리드 17.8% 도로)', TEAL),
    ('여정/퀘스트 자동 이동 실측(#89346): v5642.travelTo(\'ruins\',\'auto\') → v5650 3단계 경로 60wp · 도로 88.2% · stage1/2/3 전부 true (leader→ruins 60.47wu)', GRN),
    ('  · 자동 귀환/가드 복귀(setAutoMoveDest→navState→navFindPath)도 동일 함수 경유: 부두초원 복귀 23wp · 도로 79.8% 실측', GRN),
    ('  · 신규 그리드: assets/road_cost_v5650.js (bridge·highway·silver_citadel · 미니맵 도로 색/보도블록 픽셀 휴리스틱 352×198) · buildNavGrid에서 즉시 NAV_COST 로드', MUT),
], F_XS, lh=16)
y += 4
put(PAD, y, os.path.join(W, 'road', 'ov_silver_citadel.jpg'), 380, 216); d.text((PAD + 4, y + 218), 'silver_citadel 도로 그리드(빨강) 40.7%', font=F_XS, fill=MUT)
put(PAD + 396, y, os.path.join(W, 'road', 'ov_highway.jpg'), 380, 216); d.text((PAD + 400, y + 218), 'highway 도로 그리드 17.8%', font=F_XS, fill=MUT)
put(PAD + 792, y, os.path.join(W, 'road', 'ov_bridge.jpg'), 380, 216); d.text((PAD + 796, y + 218), 'bridge 도로 그리드 22.0%', font=F_XS, fill=MUT)
put(PAD + 1188, y, crop(os.path.join(RAW, 'final_island_5650.png'), (300, 120, 980, 600)), 380, 216); d.text((PAD + 1192, y + 218), 'v5.6.50 태초의 섬 실게임', font=F_XS, fill=MUT)
y += 250

img = img.crop((0, 0, W_C, y + 8))
img.save(os.path.join(OUT, 'v5_6_50_board.png'))
img.convert('RGB').save(os.path.join(OUT, 'v5_6_50_board_view.jpg'), quality=88)
print('board saved', img.size)
# split views for eyeball (max 1200px wide slices)
n = 3; sh = (img.height + n - 1) // n
for i in range(n):
    img.crop((0, i * sh, W_C, min(img.height, (i + 1) * sh))).save(os.path.join(W, 'board_slice_%d.jpg' % (i + 1)), quality=86)
print('slices', n, sh)
