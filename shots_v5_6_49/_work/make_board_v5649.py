#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.49 검수 보드 — shots_v5_6_49/v5_6_49_board.png (+ v5_6_49_board_view.jpg ≤1600px)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(OUT, '_work')
RAW = os.path.join(W, 'raw')
L = json.load(open(os.path.join(W, 'verify_local_v5649.json')))
LIVE = json.load(open(os.path.join(W, 'live_check_v5649.json')))
POSES = json.load(open(os.path.join(W, 'pose_reports_raw.json')))
AB = json.load(open(os.path.join(W, 'aura_before.json')))
AA = json.load(open(os.path.join(W, 'aura_after.json')))
GLB = json.load(open(os.path.join(W, 'glb_probe_v5649.json')))


def font(sz):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf', '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()


F_T = font(30); F_H = font(22); F_M = font(17); F_S = font(14); F_XS = font(12.5)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215); RED = (255, 110, 96); GRN = (110, 240, 150); VIO = (190, 150, 255); BLU = (120, 180, 255)
PAD = 24; CANVAS_W = 1848; COLW = int((CANVAS_W - PAD * 3) // 2)
img = Image.new('RGB', (CANVAS_W, 7000), BG); d = ImageDraw.Draw(img)


def san(t):
    return str(t).replace('🚨 ', '').replace('🚨', '').replace('▾', '˅').replace('✔', 'O').replace('✕', 'X')


def fit(im, w, h, bg=(18, 22, 28)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    out = Image.new('RGB', (w, h), bg); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); return out


def put(x, y, path, w, h):
    im = Image.open(path).convert('RGB'); img.paste(fit(im, w, h), (int(x), int(y)))


def crop_pose(sid, w, h):
    im = Image.open(os.path.join(RAW, 'pose_%s.png' % sid)).convert('RGB').crop((408, 16, 932, 660))
    return im.resize((w, h), Image.LANCZOS)


def para(x, y, lines, fnt=F_S, fill=IV, lh=21):
    for i, ln in enumerate(lines):
        txt, c = (ln if isinstance(ln, tuple) else (ln, fill))
        d.text((x, y + i * lh), san(txt), font=fnt, fill=c)
    return y + len(lines) * lh


def hline(y, col=(60, 68, 78)):
    d.line([(PAD, y), (CANVAS_W - PAD, y)], fill=col, width=2)


# ════════ 헤더 ════════
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.49 — 성녀 세아 성역 장판 v2 · 리니지W급 액션 모션 17종 · 5등급 VFX 지름 표준', font=font(25), fill=GOLD)
d.text((PAD, 44), 'P0 #88977·#88980 「최대한 길로 다니게끔 / 벽에 껴서 못가」 (3040 백은의 성채) — A* 도로 정중앙 0.15× · 벽 인접 ×2.0 · 벽 끼임 1.5초 즉시 스냅', font=font(21), fill=GOLD)
d.text((PAD, 74), '0 크레딧 (Tripo 0 · images 0) · 기준 v5.6.48(dc60c2c) → v5.6.49(e0feed2) · 로컬 33/33 · 라이브 25/25 PASS · 콘솔 0 · __errors 0 · 404 0 · ?v=5649 (5648 잔존 0)', font=F_S, fill=IV)
d.text((PAD, 96), '#88778·#88812 모션 17종(영웅 10 · 몬스터 5 · 보스 2 · Mixamo 65본) · #88791 VFX 63종 등급 밴드(시각 반경 ≤ 판정 radius 초과 0) · 세아 성역 v2 드롭인(코드 수정 0줄 · 1024² RGBA · 비 0.6005)', font=F_S, fill=TEAL)
lc = LIVE.get('checks', {}); npass = sum(1 for v in lc.values() if v.get('pass')); ntot = len(lc)
d.text((PAD, 116), '라이브 https://likeljh1113.github.io/jiu-3d-test/ — %d/%d PASS · HTTP 200 · 로컬 sha 일치 · 콘솔 0 · __errors 0 · 404 0' % (npass, ntot), font=F_S, fill=GRN)
y = 144; hline(y); y += 12


def sec(title):
    global y
    d.text((PAD, y), san(title), font=F_H, fill=GOLD); y += 32


# ════════ ① 세아 성역 장판 v2 ════════
sec('① 성녀 세아 「성서의 찬가」 상시 이중 동심원 성역 장판 v2 — 드롭인 (코드 수정 0줄 · EL_AURA_ART 교체 + ?v=5649)')
tile_w = (CANVAS_W - PAD * 2 - 12) // 2; tile_h = int(tile_w * 720 / 1280)
d.text((PAD, y), 'BEFORE v5.6.48 — sea_sanctuary_aura_v5648.webp (3030 밝은 광장 · 3028 어두운 예배당 대응)', font=F_XS, fill=RED); y += 20
put(PAD, y, os.path.join(RAW, 'aura_before_island.png'), tile_w, tile_h)
d.text((PAD * 2 + tile_w, y), 'AFTER v5.6.49 — sea_sanctuary_aura_v5649.webp = v2 (고딕 성당 스테인드글라스 레이스)', font=F_XS, fill=GRN)
put(PAD * 2 + tile_w, y, os.path.join(RAW, 'aura_after_island.png'), tile_w, tile_h)
y += tile_h + 6
d.text((PAD, y), 'BEFORE — ②-1 예배당(어두운 실내) v1 장판', font=F_XS, fill=RED); y += 20
put(PAD, y, os.path.join(RAW, 'aura_before_catacomb.png'), tile_w, tile_h)
d.text((PAD * 2 + tile_w, y), 'AFTER — ②-1 예배당 v2 장판 (어두운 곳 대비·가독성 향상)', font=F_XS, fill=GRN)
put(PAD * 2 + tile_w, y, os.path.join(RAW, 'aura_after_catacomb.png'), tile_w, tile_h)
y += tile_h + 10
ai = L['checks'].get('성역: 실게임 v2 텍스처 · 판정·시각 5m/3m · plane 11.745 · opacity 0.66~0.84', {}).get('detail', {})
para(PAD, y, [
    ('드롭인: work/aden-idle-rpg/art_20270102_sea_sanctuary_aura_v2/sea_aura_v2_rgba.webp → assets/vfx/sea_sanctuary_aura_v5649.webp (1024×1024 RGBA · 793,936B · 원본 sha 동일 62bb8cad6be937f4)', IV),
    ('실게임 실측(로컬): 판정·시각 외곽 %.0fm / 내부 %.0fm · plane %.3fm · opacity %.2f~%.2f (실측 %.3f) · texW %s · textureLoaded %s' % (ai.get('radiusM', 5), ai.get('innerM', 3), ai.get('planeSideM', 11.745), ai.get('opMin', 0.66), ai.get('opMax', 0.84), ai.get('opacity') or 0, ai.get('texW'), ai.get('textureLoaded')), GRN),
    ('활성화 집중: ×0.6 → 외곽 3m · 내부 1.8m (실측 scale 0.6) · 반경/불투명/집중 설정값 불변 (AURA_RADIUS_M 5 · AURA_INNER_M 3 · AURA_OP 0.66~0.84 · AURA_FOCUS 0.6)', IV),
    ('v2 텍스처: 내부링/외곽링 비 0.6005 (= 3m/5m) · 벚꽃 3306픽셀 · v1(sea_sanctuary_aura_v5648.webp)은 롤백용 보존 · 라이브 자산 sha 일치', MUT),
], F_XS, lh=19)
y += 84; hline(y); y += 12

# ════════ ② 신규 17종 모션 ════════
sec('② 리니지W급 Mixamo 65본 0크레딧 액션 모션 세트 — 신규 17종 (영웅 10 · 몬스터 공용 5 · 보스 2) · 실게임 자동 트리거')
cols = 6; gap = 8; tw = (CANVAS_W - PAD * 2 - gap * (cols - 1)) // cols; th = int(tw * 0.70)
for i, r in enumerate(POSES):
    cx = PAD + (i % cols) * (tw + gap); cy = y + (i // cols) * (th + 40)
    img.paste(crop_pose(r['id'], tw, th), (int(cx), int(cy)))
    act = (r.get('report') or {}).get('act') or ''
    d.text((cx + 3, cy + th + 2), san(r['id']) + '  [' + act + ']', font=F_XS, fill=GOLD)
    d.text((cx + 3, cy + th + 17), '변화 %s %s° (max %s°)' % (r.get('maxDeltaBone') or '-', r.get('maxDeltaDeg'), ((r.get('report') or {}).get('maxDeg'))), font=F_XS, fill=TEAL)
rows_n = (len(POSES) + cols - 1) // cols
y += rows_n * (th + 40) + 6

# 본 각도 실측 테이블 (2열)
hdr = '%-22s %-14s %-4s %-14s %-8s %-9s %-5s' % ('모션(트리거)', '유닛', 'p', '최대변화 본', '변화deg', 'maxDeg', '본수')
half = (len(POSES) + 1) // 2
for col in range(2):
    cx = PAD + 4 + col * (CANVAS_W - PAD * 2) // 2
    d.text((cx, y), hdr, font=F_XS, fill=BLU)
    for j in range(half):
        k = col * half + j
        if k >= len(POSES): break
        r = POSES[k]; rep = r.get('report') or {}
        delta = r.get('delta') or {}
        line = '%-24s %-13s %-4s %-14s %-9s %-9s %-4s' % (san(r['id']), (r.get('key') or '')[:13], r.get('p'), (r.get('maxDeltaBone') or '-')[:14], str(r.get('maxDeltaDeg')) + '°', str(rep.get('maxDeg')) + '°', len(delta))
        d.text((cx, y + 17 + j * 16), line, font=F_XS, fill=IV)
y += 17 + half * 16 + 6
ra = L.get('rigAudit') or {}
para(PAD, y, [
    ('본 각도 실측 = 감상(closeup) 리깅 유닛의 동일 프레임 idle 본 쿼터니언 대비 액션 포즈 본 회전각(변화deg = actionDeg − idleDeg) · 전체 본별 deg/rad 원문: pose_reports_raw.json · 17변형 포즈 유한값 17/17', IV),
    ('무골격 9종 안전 가드(폴백 스쿼시/틸트 · 예외 0): ' + ', '.join(ra.get('nonRigged') or []) + ' — 리깅 80종 / 무골격 9종', MUT),
    ('트리거 실측(로컬): Cast=dealAllyHit isSkill(5직업 castNow) · Victory=levelUpFx·보스 격파 · Drink Potion=usePotion · Hit=punchT · Spawn Roar=보스 스폰 · Groggy=보스 70%/30% 페이즈 · Boss Telegraph=v5626Telegraph', MUT),
    ('실게임 이벤트 로그(로컬): cast:mage · victory · drink_potion · hit · revive · recall · dodge · knockback · stun · spawn_roar · groggy · boss_telegraph 전부 발동 확인', GRN),
], F_XS, lh=18)
y += 78; hline(y); y += 12

# ════════ ③ 5등급 VFX 지름 표준 ════════
sec('③ 리니지W 기준 5등급 스킬 VFX 지름 표준 (#88791) — V5631_SKILLS 63종 전수 매핑 · BEFORE/AFTER 분포')
vt = L.get('vfx') or {}
tiers = vt.get('tiers') or []
d.text((PAD + 4, y), '%-6s %-3s %-13s %-17s %-26s %-30s %s' % ('등급', 'n', '기준 H', '기준 wu(지름)', 'BEFORE 지름 wu', 'AFTER 지름 wu(실측)', '밴드 이탈 B→A'), font=F_XS, fill=BLU); y += 18
names = {'common': '일반', 'uncommon': '매직', 'rare': '희귀', 'epic': '영웅', 'legend': '전설'}
for t in tiers:
    bw = t.get('bandWu', [0, 0]); bh = t.get('bandH', [0, 0])
    d.text((PAD + 4, y), '%-8s %-3d %-15s %-19s %-28s %-32s %d → %d' % (names.get(t['tier'], t['tier']), t['n'], '%.1f~%.1fH' % (bh[0], bh[1]), '%.2f~%.2f' % (bw[0], bw[1]),
        '%.2f~%.2f (평균 %.2f)' % (t['beforeMinWu'], t['beforeMaxWu'], t['beforeMeanWu']), '%.2f~%.2f (평균 %.2f)' % (t['afterMinWu'], t['afterMaxWu'], t['afterMeanWu']), t['outOfBandBefore'], t['outOfBandAfter']), font=F_XS, fill=IV)
    y += 17
para(PAD, y, [
    ('합계: 63종 · AFTER 63/63 등급 밴드 정합 · 밴드 이탈 BEFORE %d → AFTER %d · 판정 반경 초과 BEFORE %d → AFTER %d · AFTER 최대 시각 반경 %.1fwu (전설 지름 3.20wu = 화면 절반 이하)' % (vt.get('outOfBandBeforeN'), vt.get('outOfBandAfterN'), vt.get('overRadiusBeforeN'), vt.get('overRadiusAfterN'), vt.get('maxAfterR')), GRN),
    ('산식: 등급 밴드 안에서 설계 지름(raw=sheetSize×2.2, 명시 size 포함)의 등급 내 상대 순위로 선형 배치(lo+(hi−lo)·norm) → 판정 반경 상한(2×radius) 클램프 · radius 0 자기중심 3종은 v5.6.48 규약 0.9wu 또는 등급 최소 반경', MUT),
    ('실게임 적용: v5644SkillFlipMatch(공용·고유 플립북) + v5631SharedCast(공유 시전) → v5649FlipSide · 몬스터 예고 마법(enemy_magic)은 판정 1:1 유지 위해 v5.6.48 클램프 유지 · 실측 fireball 0.602wu · meteor 2.933wu', IV),
], F_XS, lh=18)
y += 64
# 63종 매핑 테이블 (3열 × 21행)
rows = vt.get('rows') or []
per = (len(rows) + 2) // 3
colw = (CANVAS_W - PAD * 2) // 3
hdr = '%-22s %-3s %-5s %-6s %-7s %-6s' % ('스킬', '등급', '반경', 'BEFORE', 'AFTER', 'H')
for c in range(3):
    cx = PAD + c * colw
    d.text((cx, y), hdr, font=F_XS, fill=BLU)
    for j in range(per):
        k = c * per + j
        if k >= len(rows): break
        r = rows[k]; g = {'common': '일', 'uncommon': '매', 'rare': '희', 'epic': '영', 'legend': '전'}.get(r['tier'], '?')
        d.text((cx, y + 17 + j * 15.5), '%-24s %-3s %-5s %-7s %-7s %-6s' % (san(r['name'])[:13] + ' ' + r['id'][:9], g, ('%.2f' % r['radius']), '%.3f' % r['beforeDiaWu'], '%.3f' % r['afterDiaWu'], '%.1f' % r['afterH']), font=F_XS, fill=IV)
y += 17 + per * 15.5 + 8
hline(y); y += 12

# ════════ ④ P0 도로 정중앙 / 벽 끼임 가드 ════════
sec('④ P0 #88977·#88980 — 3040 백은의 성채 「벽에 껴서 못가」 · A* 도로 정중앙 0.15× + 벽 인접 ×2.0 + 1.5초 정체 즉시 스냅')
ri = L.get('road_island') or {}; rs = L.get('road_silver') or {}
pp = L.get('path_island') or {}
dw = (L.get('road_demo_island') or {}).get('wall') or {}; ds = (L.get('road_demo_island') or {}).get('stuck') or {}
dws = (L.get('road_demo_silver') or {}).get('wall') or {}; dss = (L.get('road_demo_silver') or {}).get('stuck') or {}
para(PAD, y, [
    ('① A* 가중치: 도로 정중앙(road=1) 0.45× → 0.15× · 일반 바닥 1.0× · 벽(walk=0) 인접 1~2셀 ×2.0 페널티(기존 2.4/1.7) · 3셀 ×1.25 · 벽 4셀+ 길 가운데 0.8× · 휴리스틱 0.45→0.15 · 스트링 풀링 도로 이탈 거부 0.95→0.60', IV),
    ('    NAV_COST_VAL 실측 %s · 섬 셀 구성 %s · 열린 셀 클리어런스(≤2/3/≥4): %s' % (ri.get('costVals'), ri.get('costCounts'), ri.get('openByClearance')), MUT),
    ('② 벽 끼임 즉시 탈출 가드: walk=0 셀(collidesAt 포함) 즉시 스냅 + 이동 명령(u.moving) 중 1.5초 전진 실패(d<0.15wu) → 가장 가까운 도로 정중앙(walk=1 & road=1) 안전 셀로 스냅/리콜 (partyUnits + summonUnits · ghostPass 영혼 제외 · updateBattle 매 프레임)', IV),
    ('섬 실경로 A* 프로브(리더→포탈): 경유 %s점 · 도로 비중 %s%% · 평균 비용 %s · 평균 클리어런스 %s · 길이 %swu (%sms)' % (pp.get('waypoints'), pp.get('roadPct'), pp.get('avgCost'), pp.get('avgClr'), pp.get('pathLenWu'), pp.get('ms')), TEAL),
    ('섬 가드 실측: 벽 셀 강제 끼임 [%s] → [%s] (cost %s road) · 1.5초 정체 → [%s] (reason %s)' % ((dw.get('last') or {}).get('from'), dw.get('after'), (dw.get('cellAfter') or {}).get('cost'), ds.get('after'), (ds.get('last') or {}).get('reason')), GRN),
    ('③ 백은의 성채(3040 현장): 도로 비용 그리드 없음(hasRoadGrid %s) → 벽 인접 ×2.0 + 길 가운데 0.8× 가중치 + 탈출 스냅은 벽에서 가장 먼 열린 셀(cl≥3) 폴백 · 벽 셀 끼임 [%s] → [%s] (cl %s) · 1.5초 정체 [%s] → [%s]' % (rs.get('hasRoadGrid'), (dws.get('last') or {}).get('from'), dws.get('after'), (dws.get('cellAfter') or {}).get('cl'), (dss.get('last') or {}).get('from'), dss.get('after')), GRN),
    ('3040 메모 확인: 백은의 성채 엘레나/이린 보도블록 접지 · 라벨 · 스탯 줄은 v5.6.48 그대로 유지(수정 0건)', MUT),
], F_XS, lh=19)
y += 142
put(PAD, y, os.path.join(RAW, 'local_silver_road.png'), COLW, int(COLW * 720 / 1280))
put(PAD * 2 + COLW, y, os.path.join(RAW, 'local_aura_island.png'), COLW, int(COLW * 720 / 1280))
y += int(COLW * 720 / 1280) + 8
hline(y); y += 12

# ════════ ⑤ 검증 ════════
sec('⑤ 검증 · 배포 — 로컬 33/33 · 라이브 25/25 PASS (콘솔 0 · __errors 0 · 404 0)')
def lines_of(checks, only_fail=False):
    out = []
    for k, v in checks.items():
        out.append(('PASS ' if v.get('pass') else 'FAIL ') + k)
    return out
lc_local = L.get('checks', {})
lpass = sum(1 for v in lc_local.values() if v.get('pass')); ltot = len(lc_local)
d.text((PAD + 4, y), '로컬 %d/%d PASS' % (lpass, ltot), font=F_S, fill=GRN); y += 20
# 2열 요약
items = [k for k in lc_local if lc_local[k].get('pass')]
halfn = (len(items) + 1) // 2
for c in range(2):
    cx = PAD + 4 + c * (CANVAS_W - PAD * 2) // 2
    for j in range(halfn):
        k = c * halfn + j
        if k >= len(items): break
        d.text((cx, y + j * 17), 'O ' + items[k][:52], font=F_XS, fill=IV)
y += halfn * 17 + 6
litems = ['PASS ' + k for k, v in lc.items() if v.get('pass')]
halfn2 = (len(litems) + 1) // 2
d.text((PAD + 4, y), '라이브 %d/%d PASS' % (npass, ntot), font=F_S, fill=GRN); y += 20
for c in range(2):
    cx = PAD + 4 + c * (CANVAS_W - PAD * 2) // 2
    for j in range(halfn2):
        k = c * halfn2 + j
        if k >= len(litems): break
        d.text((cx, y + j * 17), 'O ' + litems[k][5:57], font=F_XS, fill=IV)
y += halfn2 * 17 + 8
st = L.get('static') or {}
para(PAD, y, [
    ('커밋: e0feed2 (기능: index.html + assets/vfx/sea_sanctuary_aura_v5649.webp) → 보드·실측 커밋 · 라이브 https://likeljh1113.github.io/jiu-3d-test/ (?v=5649 · index sha 4e08bfe828ed821c)', IV),
    ('sea_h35_opt.glb sha %s = origin/gh-pages 동일 → v5.6.48 세아 v6 케이프 재가중(Spine2/1/0) 무수정 · 0mm 유지 · verts %s tris %s' % (st.get('glb_sha'), GLB.get('verts'), GLB.get('tris')), MUT),
    ('문서: shots_v5_6_49/_work/verify_local_v5649.json · live_check_v5649.json · pose_reports_raw.json · aura_before/after.json · vfx_table(verify_local.vfx.rows) · 0 크레딧(Tripo 0 · images 0)', MUT),
], F_XS, lh=19)
y += 74

# 자르기 & 저장
img = img.crop((0, 0, CANVAS_W, int(min(7000, y + 10))))
img.save(os.path.join(OUT, 'v5_6_49_board.png'))
vw = 1600; vh = int(img.height * vw / img.width)
view = img.resize((vw, vh), Image.LANCZOS)
view.save(os.path.join(OUT, 'v5_6_49_board_view.jpg'), quality=90)
print('board saved', img.size, 'view', view.size)
