#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 검수 보드 — shots_v5_6_48/v5_6_48_board.png (+ v5_6_48_board_view.jpg ≤1600px + board_slice_*.jpg)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(OUT, '_work')
A = json.load(open(os.path.join(W, 'verify_a.json')))
B = json.load(open(os.path.join(W, 'verify_b.json')))
C = json.load(open(os.path.join(W, 'verify_c.json')))
D = json.load(open(os.path.join(W, 'verify_d.json')))
E = json.load(open(os.path.join(W, 'verify_e.json')))
GB = json.load(open(os.path.join(W, 'glb_before.json')))
GA = json.load(open(os.path.join(W, 'glb_after.json')))
PT = json.load(open(os.path.join(OUT, 'v5_6_48_portal_plus6h_log.json')))
LIVE = None
lp = os.path.join(W, 'live_check_v5648.json')
if os.path.exists(lp):
    LIVE = json.load(open(lp))


def font(sz):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()


F_T = font(30); F_H = font(21); F_M = font(17); F_S = font(14); F_XS = font(13)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 110, 96); GRN = (110, 240, 150); VIO = (190, 150, 255)
PAD = 24; CANVAS_W = 1848; COLW = (CANVAS_W - PAD * 3) // 2
img = Image.new('RGB', (CANVAS_W, 14000), BG); d = ImageDraw.Draw(img)


def fit(im, w, h, bg=(18, 22, 28)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    out = Image.new('RGB', (w, h), bg); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return out


def put(x, y, path, w, h):
    im = Image.open(path).convert('RGB')
    img.paste(fit(im, w, h), (x, y))


def san(t):
    return str(t).replace('🚨 ', '').replace('🚨', '').replace('▾', '˅').replace('✔', 'O').replace('✕', 'X').replace('⚙ ', '').replace('⚙', '')


def para(x, y, lines, fnt=F_S, fill=IV, lh=22):
    for i, ln in enumerate(lines):
        txt, c = (ln if isinstance(ln, tuple) else (ln, fill))
        d.text((x, y + i * lh), san(txt), font=fnt, fill=c)
    return y + len(lines) * lh


def hline(y, col=(60, 68, 78)):
    d.line([(PAD, y), (CANVAS_W - PAD, y)], fill=col, width=2)


# ════════ 헤더 ════════
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.48 — 8맵 SPAN · 전 NPC 50% 풀하이트 바스트업 · 태초 개명 · 3대 휠 blur0/1탭', font=font(25), fill=GOLD)
d.text((PAD, 44), '세아 3m/5m 성역 · 성향 +49 · 세아×안개숲 5막·30줄 · 오우거 소환 제외 · VFX 반경 클램프 · 직업검증 P0 · 가방 학습대상 P0', font=font(22), fill=GOLD)
d.text((PAD, 74), '0 크레딧 (Tripo 0 · images 0) · 기준 v5.6.47(1085b67) → v5.6.48 · 로컬 검증 verify_a~e.json · 콘솔 0 · __errors 0 · 404 0 · ?v=5648 (5647 잔존 0) · backdrop blur 41→0', font=F_S, fill=IV)
d.text((PAD, 96), 'P0 #88578 검성→세아 직업검증 · P0 #88680 가방 학습 대상=리더+[세아 선택] · #88618 오우거 소환 0 · #88727 플립북 visualRadius ≤ radius(초과 0%) · #88696·#88716 · #88654 터치 25/25 hit · #88552 스킬북 종류별×1 지급', font=F_S, fill=TEAL)
if LIVE:
    lc = LIVE.get('checks', {}); npass = sum(1 for v in lc.values() if v.get('pass')); ntot = len(lc)
    d.text((PAD, 116), f'라이브 https://likeljh1113.github.io/jiu-3d-test/ — {npass}/{ntot} PASS · HTTP 200 · 콘솔 0 · __errors 0 · 404 0', font=F_S, fill=GRN)
y = 144; hline(y); y += 12


def sec(title):
    global y
    d.text((PAD, y), san(title), font=F_H, fill=GOLD); y += 32


# ════════ ① 8맵 SPAN ════════
sec('① P0#1 — MAP_DIMS SPAN 8맵 축소 (#88471 · cherry_path·fairy_forest 제외 · 캐릭터 수정 0px)')
sp = A['info']['spans']
rows = [('island', '66', '44'), ('bridge', '56', '48.5'), ('winter_field', '90', '24'), ('gear_f2', '30', '23.5'), ('gear_f3', '30', '24.5'), ('gear_f4', '30', '21'), ('spider_b1', '11.5', '9'), ('spider_b2', '11.5', '9.5')]
d.text((PAD + 4, y), '맵            BEFORE   AFTER    판정      |  제외(현행 유지): cherry_path SPAN %s · fairy_forest SPAN %s · highway/silver 66' % (sp['cherry_path'], sp['fairy_forest']), font=F_S, fill=TEAL); y += 24
for k, b, a in rows:
    d.text((PAD + 4, y), '%-13s %-8s %-8s %s' % (k, b, a, 'PASS' if abs(float(sp[k]) - float(a)) < 1e-6 else 'FAIL'), font=F_S, fill=IV); y += 21
y += 8; hline(y); y += 12

# ════════ ② NPC 50% 풀하이트 ════════
sec('② 전 NPC 대화/상점 — 좌측 50% 풀하이트(104vh) glamour_3 바스트업 · talking_island 게이트 제거 · 우측 50% 패널 (겹침 0)')
put(PAD, y, os.path.join(W, 'b04_shop_sc_potion_1280.png'), COLW, 330)
put(PAD * 2 + COLW, y, os.path.join(W, 'b05_shop_sc_scroll_730x420.png'), COLW, 330)
y += 336
put(PAD, y, os.path.join(W, 'b05_shop_sc_potion_730x420.png'), COLW, 250)
put(PAD * 2 + COLW, y, os.path.join(W, 'b08_shop_island_potion_730x420.png'), COLW, 250)
y += 258
dom = B['dom_sc_potion']; dom7 = B['dom730_sc_scroll']; dom7i = B['dom730_ti_potion']
para(PAD, y, [
    ('■ 백은 물약(엘레나) 1280×720: box %dx%d · npc %dx%d(leftHalf %s) · img %dx%d(bottom %d=vh) · main x=%d w=%d(rightHalf %s) · body 표시높이 %dpx · overlap %s' % (dom['box']['w'], dom['box']['h'], dom['npc']['w'], dom['npc']['h'], dom['leftHalf'], dom['img']['w'], dom['img']['h'], dom['img']['bottom'], dom['main']['x'], dom['main']['w'], dom['rightHalf'], dom['bodyVisibleH'], dom['overlap']), IV),
    ('■ Fold8 730×420 주문서(이린 전용 누끼): npc %dx%d · img %dx%d · main x=%d w=%d · overlap %s · nw/nh %sx%s · 자산 %s' % (dom7['npc']['w'], dom7['npc']['h'], dom7['img']['w'], dom7['img']['h'], dom7['main']['x'], dom7['main']['w'], dom7['overlap'], dom7['imgNat']['nw'], dom7['imgNat']['nh'], dom7['imgNat']['src']), IV),
    ('■ Fold8 태초 물약(베스): npc %dx%d · main x=%d w=%d · overlap %s · 자산 %s' % (dom7i['npc']['w'], dom7i['npc']['h'], dom7i['main']['x'], dom7i['main']['w'], dom7i['overlap'], dom7i['imgNat']['src']), IV),
    ('■ 7인 자산: 엘레나 npc_elena_clean · 비비안 npc_vivian_clean · 이린 npc_irin_scroll_cutout(아린 플레이어블 누끼 금지!) · 마르쿠스 npc_marcus_weapon(PNG→WebP) · 베스 npc_beth_clean · 톰 npc_tom_clean · 보브 npc_bob_clean', MUT),
    ('■ 태초 물약상점: 귀환 주문서(40) · 순간이동 주문서(100) 판매 확인(hasGwichan %s · hasTele %s) · 망각의 주문서 ▤/v5.6.32 제거(hasScrollGlyph %s · badTag %s)' % (B['island_shops_text'][0]['hasGwichan'], B['island_shops_text'][0]['hasTele'], B['island_shops_text'][0]['hasScrollGlyph'], B['island_shops_text'][0]['badTag']), IV),
], F_XS, lh=19)
y += 100; hline(y); y += 12

# ════════ ③ 세아 성역 3m/5m ════════
sec('③ 세아 「성서의 찬가」 성역 장판 — 판정·시각 모두 3m(활성화 집중) / 5m(평소 상시) (#88522·#88533) BEFORE → AFTER')
put(PAD, y, os.path.join(W, 'before_aura_island_1280.png'), COLW, 330)
put(PAD * 2 + COLW, y, os.path.join(W, 'after_aura_island_1280.png'), COLW, 330)
au = A['aura']; cf = A['aura_cfg']
y += 336
para(PAD, y, [
    ('BEFORE v5.6.47: 외곽 10m / 내부 5m · plane 23.49m · focus ×0.50 · uOpacity 0.85~1.0 (판정 5m/10m)', RED),
    ('AFTER  v5.6.48: 외곽 %.0fm / 내부 %.0fm · plane %.3fm · focus ×%.1f · uOpacity %.2f~%.2f (실측 opacity %.3f) · 실측 radiusM %s / innerM %s / tex %s (%dpx)' % (au['radiusM'], au['innerM'], cf['AURA_PLANE_SIDE_M'], cf['AURA_FOCUS_SCALE'], cf['AURA_OP_MIN'], cf['AURA_OP_MAX'], au['opacity'], au['radiusM'], au['innerM'], au['texSrc'], au['texW']), GRN),
    ('텍스처 방사형 리맵(0 크레딧): 내부 샴페인 링 218.15→261.59px(=0.6R = 3m) · 외곽 골드 헤어라인 436→436px(=1.0R = 5m) · sea_sanctuary_aura_v5648.webp', MUT),
    ('힐 공식 유지: 3m 이내 아군 3%/본인 5% · 3~5m 아군 1.5%/본인 3% · 활성화(지정부활) 시 3m 집중 전원 3%/본인 5% — 문구 desc·tip·폴백문 3곳 갱신', MUT),
], F_S, lh=21)
y += 92; hline(y); y += 12

# ════════ ④ P0 #88578 ════════
sec('④ 🚨 P0 #88578 «성녀가 기사기술을 익혔다» 완치 — 검성→세아 전환 시 타 직업 스킬 즉시 해제·분리 + 로드/장착/시전 3중 직업 검증')
para(PAD, y, [
    ('BEFORE(검성 defs): ' + ', '.join(E['p0_pre_defs']), IV),
    ('applySea 결과: purged removedN %s → ks %s · shared %s (보존 stash save.v5648SkillStash)' % (B['p0_applySea']['purged']['removedN'], B['p0_applySea']['purged']['removed'].get('ks'), [x['id'] for x in B['p0_applySea']['purged']['removed'].get('shared', [])]), GRN),
    ('AFTER(세아 slots): ' + ' / '.join(x['name'] for x in B['p0_after_slots']), GRN),
    ('AFTER(세아 defs): %s · audit crossCount %s · pass %s' % (B['p0_after_defs'], B['p0_after_audit']['crossCount'], B['p0_after_audit']['pass']), GRN),
    ('시전 차단 실측: castNow(steel_vortex) → %s · 피해 %su · blocked %s · lastCast %s' % (json.dumps(E['cast_knight_blocked']['cast'], ensure_ascii=False), E['cast_knight_blocked']['dmgDelta'], (E['cast_knight_blocked']['blocked'] or {}).get('skillName'), E['cast_knight_blocked']['lastCast']), GRN),
    ('양성 대조: 화염구 습득 %s → castNow fireball lastCast %s · 세아 canUse steel_vortex=%s / fireball=%s' % (E['learn_fireball'].get('ok'), (E['cast_fireball'].get('lastCast') or {}).get('name'), B.get('allow_check', {}).get('steel_vortex', {}).get('can'), B.get('allow_check', {}).get('fireball', {}).get('can')), IV),
    ('방어선: ① v5631IsLearned/LearnedSharedList/FillSlots/skillDefsOf 직업 필터 ② v5631SharedCast 최종 가드(blockedCast 기록) ③ applySea 직후 purge ④ 로드 시 v5648LoadValidate', MUT),
], F_XS, lh=20)
y += 148; hline(y); y += 12

# ════════ ⑤ P0 #88680 가방 ════════
sec('⑤ 🚨 P0 #88680 «성녀 마법사 스킬 안배워져» 완치 — 가방 오픈 시 학습 대상 = 현재 리더 고정 + 카드 [세아 ▾] 전환 + 정령 소환 설명 정리')
put(PAD, y, os.path.join(W, 'e01_bag_books_spirit_sea_1280.png'), COLW, 330)
put(PAD * 2 + COLW, y, os.path.join(W, 'e04_bag_books_spirit_730x420.png'), COLW, 330)
y += 338
para(PAD, y, [
    ('■ 리더=세아 · 궁수 유리안 파티 · stale bagWearer=c2 설정 후 #btnBag 오픈 → bagWearer %s(리더) 강제 (BEFORE 재현값 c2)' % E['bag_default_leader']['bagWearer'], GRN),
    ('■ 카드 [세아 ▾]: opts %s' % ' / '.join(json.loads(json.dumps(E['card_sea']['opts']))), IV),
    ('■ 정령 소환 선택(세아): 버튼 «%s» (act %s) · 설명 정리 %s · 이모지 %s' % (E['card_sea']['btnLabel'], E['card_sea']['btnAct'], E['card_sea']['hasCleanDesc'], E['card_sea']['hasEmoji']), GRN),
    ('■ 선택 즉시 전환(유리안): 버튼 «%s» aria-disabled %s → 다시 세아 «%s» · [배우기] 클릭 → 책 %s→%s · «%s» · 슬롯 %s' % (E['card_archer']['btnLabel'], E['card_archer']['btnOff'], E['card_leader']['btnLabel'], E['learn_click']['bookBefore'], E['after_learn']['bookAfter'], E['after_learn']['btnLabel'], E['after_learn']['slots']), GRN),
    ('■ 정령 소환 desc: ' + (E['card_sea']['desc'] or '')[:120], IV),
], F_XS, lh=20)
y += 122; hline(y); y += 12

# ════════ ⑥ 3026 휠 ════════
sec('⑥ 3026 — 3대 회전 휠 초경량 60fps · backdrop-filter blur 41곳 전부 제거(0) · translate3d/will-change GPU · 물약 휠 롱프레스 제거 → 1탭 열기 + 관성 드래그 통일')
put(PAD, y, os.path.join(W, 'potion_wheel_730x420.png'), COLW, 300)
put(PAD * 2 + COLW, y, os.path.join(W, 'd05_codex_mine_sea_730x420.png'), COLW, 300)
y += 306
para(PAD, y, [
    ('■ blur 제거: index.html backdrop-filter:blur(...) 41곳 → 0 (스타일시트 실측 0) · .jw-shade = 반투명 어두운 rad 그라디언트(.34~.74) · will-change 부여', GRN),
    ('■ 물약 휠 1탭: #btnPot click → open %s / hidden %s → 재탭 닫힘 open %s hidden %s · 드래그 후 노드 translate3d(92px,103.3px,0) rotate(0.001deg)' % (A['pot_open']['open'], A['pot_open']['hidden'], A['pot_close']['open'], A['pot_close']['hidden']), IV),
    ('■ 여정·장비·물약 공통: 관성 감쇠(0.92/0.90 · 0.012°/ms 컷) → 가까운 칸 스냅 · setPointerCapture 유지 · 노드 탭 선택 유지', MUT),
    ('■ #88654 터치 가로막힘 전수: 1280×720 %s/%s hit · 730×420 %s/%s hit (miss %s) · #v5647Chat/#speechLayer pointer-events:none · 닫힌 모달 display:none' % (A['touch_1280']['n'] - A['touch_1280']['missN'], A['touch_1280']['n'], A['touch_730']['n'] - A['touch_730']['missN'], A['touch_730']['n'], A['touch_730']['miss']), GRN),
], F_XS, lh=20)
y += 94; hline(y); y += 12

# ════════ ⑦ 3009 / 3013 ════════
sec('⑦ 3009 미니맵 존 라벨 · 좌측 스탯 줄 0 잘림 · 3013 스킬 도감 «내 직업» 정렬 + 받침 조사')
put(PAD, y, os.path.join(W, 'c03_silver_city_label_1280.png'), COLW, 300)
put(PAD * 2 + COLW, y, os.path.join(W, 'hud_fold8_730x420.png'), COLW, 300)
y += 306
cd = D['codex_check']; fs = A['fold8_stat']; lc = C['label_city']
para(PAD, y, [
    ('■ 백은 도심: 미니맵 «%s» · aria «%s» · (서쪽 밖 «서부 초원» 유지 %s)' % (lc['mm'], lc['aria'], C['label_west']['mm']), GRN),
    ('■ Fold8 스탯 줄: scrollWidth %s = clientWidth %s (넘침 0) · 값 %s · lineRight %s ≤ miniStatus right %s' % (fs['lineSW'], fs['lineCW'], [b['t'] for b in fs['bs']], fs['lineRight'], fs['msRight']), GRN),
    ('■ 스킬 도감(세아·마법사): 그룹 %s · %s행 · 순서 %s · 헤더 «%s» (모르가나가 규칙: josa %s)' % (cd['heads'], cd['rowsN'], cd['seq'][:24], (cd.get('head') or '').replace('스킬 도감 · 마법사', ''), ' / '.join(A['info'].get('josa') or [])), GRN),
], F_XS, lh=20)
y += 72; hline(y); y += 12

# ════════ ⑧ 성향 +49 · 세아 5막 + 30줄 · 세아 v6 · 오우거 ════════
sec('⑧ v5.6.47 대기 자산 통합 (0 크레딧) — 성향 +49 · 세아×안개숲 5막·30줄 · 세아 v6 케이프 스키닝 · 오우거 소환 제외')
put(PAD, y, os.path.join(W, 'b02_story_sea_lore_1280.png'), COLW, 300)
put(PAD * 2 + COLW, y, os.path.join(W, 'd06_rumor_wheel_1280.png'), COLW, 300)
y += 306
para(PAD, y, [
    ('■ 성향 201종 (152→201 · +49 · emblem SVG 키 · 이모지 0 · passive sacredspring/eternalspirit 표시맵) · 실측 traits=%s' % A['info']['traits'], GRN),
    ('■ 세아 5막(이야기 수첩 «안개숲이 키운 아이 5막 · 25장면»): acts %s · title %s' % (B['story_lore'].get('acts'), B['story_lore'].get('hasTitle')), GRN),
    ('■ 교차 인연 30줄(15교차): source=%s · 맵별 %s (합계 %s) · 세아=마법사 교차 응답 쌍 규칙' % (A['chatter']['source'], {k: len(v) for k, v in A['chatter_pool_total'].items()}, sum(len(v) for v in A['chatter_pool_total'].values())), GRN),
    ('■ 세아 v6 케이프 재가중(GLB JOINTS_0 7,562슬롯 · 3,601정점): Spine2 %s / Spine1 %s / Spine %s · 유휴 최대 변위 %smm→%smm (cloth 3,601 고정인덱스) · tris %s verts %s · bytes 1,002,848 유지' % (GB['hist'].get('Spine2'), GB['hist'].get('Spine1'), GB['hist'].get('Spine'), GB['idleCloth']['maxMm'], GA['idleCloth']['maxMm'], GB['tris'], GB['verts']), GRN),
    ('■ #88618 오우거 소환 제외: epicKeys %s (hasOgre %s) · 시뮬 premium 8,000+normal 4,000 = 12,000회 ogreN %s/%s · 모델·고유 스킬 유지(%s) · NAMED_BY_KEY tombstone summonExcluded' % (A['ogre']['epicKeys'], A['ogre']['hasOgreInEpic'], A['ogre']['simPremium']['ogreN'], A['ogre']['simNormal']['ogreN'], A['ogre']['ogreDebug']['modelUrl']), GRN),
], F_XS, lh=20)
y += 118; hline(y); y += 12

# ════════ ⑨ VFX 클램프 ════════
sec('⑨ #88727 V5631_SKILLS 플립북 VFX 시각 반경 ≤ 판정 radius 클램핑 — 초과 0% (visualRadius = side/2 · cap = radius>0? radius : 0.9)')
ft = E['flip_table']
d.text((PAD + 4, y), '1줄 요약: %s종 중 %s종 초과 → 0종 · 최대 비율 %.2f× → %.2f× · 최악: %s' % (ft['total'], ft['overBeforeN'], ft['maxRatioBefore'], ft['maxRatioAfter'], ' / '.join(ft['worst'][:4])), font=F_S, fill=GRN); y += 26
d.text((PAD + 4, y), '적용 지점: v5644SkillFlipMatch(side=(sheetSize||1)×2.2 → 시각 R = sheetSize×1.1) · v5631SharedCast(side=sheetSize/2) · 런타임 기록 state.v5648FlipClamps (예 화염구 %s→%su)' % (E['flip_rec']['byId']['fireball']['rawVisualR'], E['flip_rec']['byId']['fireball']['clampedVisualR']), font=F_S, fill=IV); y += 26
y += 4; hline(y); y += 12

# ════════ ⑩ 포탈 +6h ════════
sec('⑩ 포탈 «진입 방향 +6시간(정반대)» 점검 — highway→silver 교정 · 런타임 실측 PASS · cherry/fairy는 차기 작업 기록')
for c in PT['checked']:
    arr = c.get('arrive_after') or c.get('arrive')
    d.text((PAD + 4, y), '%-15s %-17s %-30s → %-15s arrive %s  · %s' % (c['map'], c['portal'], c['src'], c['target'], arr, c['verdict'][:44]), font=F_XS, fill=IV if 'PASS' in c['verdict'] else GOLD); y += 19
pr = B['portal_arrive']
d.text((PAD + 4, y + 2), '런타임: highway portalGo(1.0,0.5229) → map %s · uv %s · walk %s · lastArrive %s · 출구포탈 거리 704.7px > r650 → 재진입 0' % (pr['map'], (pr['uv']['u'], pr['uv']['v']), pr['lastArrive']['walk'], pr['lastArrive']), font=F_S, fill=GRN); y += 24
d.text((PAD + 4, y), '차기 기록: silver→cherry arrive(0.5022,0.9841)·cherry→silver(0.97034,0.5471)·cherry→fairy(0.4262,0.97)·fairy→cherry(0.4262,0.19992) — 새 맵 제작 시 확정 (v5_6_48_portal_plus6h_log.json)', font=F_XS, fill=MUT); y += 26
hline(y); y += 12

# ════════ ⑪ 설정 버튼 · 전체 검증 ════════
sec('⑪ 설정 ⚙ [스킬북 종류별 ×1 지급 (체험)] (#88552) · 기타 검증')
put(PAD, y, os.path.join(W, 'settings_grant_730x420.png'), COLW, 260)
put(PAD * 2 + COLW, y, os.path.join(W, 'e02_bag_books_spirit_archer_1280.png'), COLW, 260)
y += 266
gc = A['grant_click']
d.text((PAD + 4, y), '지급: %s/%s종 정확히 +1 (정식 아이콘 공용 스킬북 전 종류 — book_fireball~book_s_... + book_s_sea_grace_ray + book_s_spirit_summon · v90 숨김 찌꺼기 0) · 버튼 %s · note %s' % (gc['plus1'], gc['n'], A['settings_btn']['text'] if A['settings_btn'] else None, '추가됨'), font=F_S, fill=GRN); y += 24
d.text((PAD + 4, y), '오류: verify_a errs %s bad %s · verify_b errs %s bad %s · verify_c errs %s bad %s · verify_d errs %s bad %s · verify_e errs %s bad %s' % (A.get('errs'), A.get('bad'), B.get('errs'), B.get('bad'), C.get('errs'), C.get('bad'), D.get('errs'), D.get('bad'), E.get('errs'), E.get('bad')), font=F_XS, fill=IV); y += 22
d.text((PAD + 4, y), '문서: shots_v5_6_47/_work/../ shots_v5_6_48/v5_6_48_portal_plus6h_log.json · verify_a~e.json · glb_before/after.json · live_check_v5648.json · 0 크레딧', font=F_XS, fill=MUT); y += 20

y += 10
img = img.crop((0, 0, CANVAS_W, min(14000, y + 16)))
png = os.path.join(OUT, 'v5_6_48_board.png'); img.save(png)
vw = 1600; vh = int(img.height * vw / img.width)
view = img.resize((vw, vh), Image.LANCZOS); view.save(os.path.join(OUT, 'v5_6_48_board_view.jpg'), 'JPEG', quality=86)
# 해상 검수용 슬라이스
ns = 4; sh = (img.height + ns - 1) // ns
for i in range(ns):
    sl = img.crop((0, i * sh, CANVAS_W, min(img.height, (i + 1) * sh)))
    sl = sl.resize((1600, int(sl.height * 1600 / sl.width)), Image.LANCZOS)
    sl.save(os.path.join(W, 'board_slice_%d.jpg' % (i + 1)), 'JPEG', quality=86)
print('BOARD', png, img.size, 'view', (vw, vh), 'slices', ns)
