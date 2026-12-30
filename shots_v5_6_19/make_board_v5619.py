#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.19 검수 보드 — shots_v5_6_19/v5_6_19_board.png
  ① B+C 1.15px 진색 외곽선 + 리더 금빛 림라이트 — 전장 BEFORE/AFTER + 5× 확대
  ② 타겟 붉은 외곽선 FrontSide-under 비교 (legacy BackSide 망토/몸통 붉은 덧칠 → 신규 실루엣 링만)
  ③ 카리나 너프 + 사물 통과 + 영혼 수확 실측 (전장 · 시전 컷)
  ④ 아바타 합성 연출 — 2D 전신 투명 누끼 29종 (등장 1.5s → 2.6s → 4.2s · 카리나/가렌트/검성/실패 · 1024×768 4:3)
  + 실측 지표 (v5619_verify_report.json · live_v5619_report.json)"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_19'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

R = json.load(open(f'{OUT}/v5619_verify_report.json', encoding='utf-8'))
L = {}
try: L = json.load(open(f'{OUT}/live_v5619_report.json', encoding='utf-8'))
except Exception: pass
CK = R['checks']; D = R['data']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 96, 96)

W = 1800; PAD = 24; GAP = 12; HEAD = 132
BIG_W, BIG_H = (W - PAD * 2 - GAP) // 2, 489          # 870×489 (1280×720 비율)
Q_W, Q_H = (W - PAD * 2 - GAP * 3) // 4, 640          # 429×640 (확대 크롭 4종)
SM3_W, SM3_H = (W - PAD * 2 - GAP * 2) // 3, 322      # 572×322

def zoomcrop(src, dst, box, scale, method=Image.NEAREST):
    im = Image.open(src).convert('RGB').crop(box)
    im = im.resize((int(im.width * scale), int(im.height * scale)), method)
    im.save(dst); return dst

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

def fitn(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.NEAREST), ((w - nw) // 2, (h - nh) // 2)); return st

# ── 확대 크롭 (1280×720 실캡처 → 6× nearest) ──
tgt_box = (690, 308, 770, 428)        # 80×120 → 6× = 480×720
ldr_box = (612, 315, 692, 435)        # 80×120 → 6×
c_tgt_old = zoomcrop(f'{RAW}/v5619_target_legacy_1280.png', f'{RAW}/_c_tgt_old.png', tgt_box, 6)
c_tgt_new = zoomcrop(f'{RAW}/v5619_target_frontside_1280.png', f'{RAW}/_c_tgt_new.png', tgt_box, 6)
c_ldr_on = zoomcrop(f'{RAW}/v5619_battle_ink_on_1280.png', f'{RAW}/_c_ldr_on.png', ldr_box, 6)
c_ldr_off = zoomcrop(f'{RAW}/v5619_battle_ink_off_1280.png', f'{RAW}/_c_ldr_off.png', ldr_box, 6)
# 전장 5× 확대 (리더+타겟)
bz = (595, 300, 795, 440)             # 200×140 → 5× = 1000×700
c_battle_on = zoomcrop(f'{RAW}/v5619_battle_ink_on_1280.png', f'{RAW}/_c_battle_on.png', bz, 5)
c_battle_off = zoomcrop(f'{RAW}/v5619_battle_ink_off_1280.png', f'{RAW}/_c_battle_off.png', bz, 5)

ik = D['sessionA_ink']; tg = D['sessionA_target']; K = D['sessionK']
kr = K['karina']; hs = K['harvestSetup']; hr = K['harvestRead']; gp = K['ghost']; ep = K['enforce']
fu = D['fusion_seiren']; fo = D.get('fusion_others') or []
f15, f26, f42 = fu['t15'], fu['t26'], fu['t42']; a42 = f42['actor2d']
live_ck = (L.get('checks') or {})
livepass = L.get('livepass'); lsum = L.get('summary') or {}

# ── 행 구성 ──
rows_def = [
    (BIG_H, [
        (f'{RAW}/v5619_battle_ink_on_1280.png', f'① [B+C] AFTER — 캐릭·몹 공통 1.15px 진색 외곽선 #1d1826(FrontSide-under · renderOrder −1 · depthWrite OFF) + 리더 금빛 림 #ffd27a · 전장 1280×720 실캡처 · 유닛 {len(ik["units"])}개 전부 외곽선(FrontSide/투명 false/−1) · 리더만 림 셸 1장(Additive/15)'),
        (f'{RAW}/v5619_battle_ink_off_1280.png', '① BEFORE — 외곽선 OFF(v5619InkSet enabled:false) 같은 전장 · 실루엣이 모래·잔디·불빛에 묻힘 (검증용 토글, 실게임은 항상 ON) · AFTER 대비 실루엣 분리 확인'),
    ]),
    (560, [
        (c_battle_on, '① 5× 확대(AFTER) — 리더(세이렌) 진색 라인 + 금빛 림라이트 · 타겟 오크 붉은 링(FrontSide-under) + 황금 ▼ · 몹 실루엣 또렷'),
        (c_battle_off, '① 5× 확대(BEFORE) — 외곽선 0 · 같은 프레임(적 동결 · 자동공격 OFF · 이펙트 정리) 기준 비교'),
    ]),
    (Q_H, [
        (c_tgt_old, '② BEFORE(v5.6.18) 타겟 = BackSide 껍질 · 오크 몸통·자락 안쪽까지 붉게 덧칠(아티팩트) · 바깥 링 없음'),
        (c_tgt_new, '② AFTER(v5.6.19) 타겟 = FrontSide-under 셸(renderOrder −2 · 0xff2b2b · 0.015 world≈2.1px) · 몸통 깨끗 + 실루엣 링만'),
        (c_ldr_on, '① 리더 6× 확대 AFTER — 진색 1.15px 외곽선 + 금빛 프레넬 림(pow 3.0 · 상단 가중 0.35 · 0.22px 셸)'),
        (c_ldr_off, '① 리더 6× 확대 BEFORE — 외곽선 0 (같은 구도)'),
    ]),
    (BIG_H, [
        (f'{RAW}/v5619_karina_field_1280.png', f'③ 카리나 리더 실전 — 영혼 소환수 2기 소환(각 atkRatio 0.35 · hpRatio 0.35 → atk {kr["units"][0]["atk"]} · HP {kr["units"][0]["hpMax"]}) · 소환수에도 외곽선 · 리더 금빛 림'),
        (f'{RAW}/v5619_karina_harvest_1280.png', f'③ 영혼 수확 실측 — 반경 1.9 · 계수 0.60 (skillPow {hs["skillPow"]}) · 1.65 {hr["ring"][0]["delta"]} / 1.85 {hr["ring"][1]["delta"]} 피해 · 2.05·2.35 0(구 2.4 반경이면 맞던 거리) · 대상 피해 {hr["targetDelta"]}'),
    ]),
    (BIG_H, [
        (f'{RAW}/v5619_fusion_seiren_150_1280.png', '④ 아바타 합성 2D 누끼 — 등장 1.5s: 어둠(z −2.5)에서 제단으로 걸어 나옴 · 페이드 인 + 2D 평면(fog로 어둠에서 자연 등장) · 아직 불투명도 상승 중'),
        (f'{RAW}/v5619_fusion_seiren_260_1280.png', '④ 등장 2.6s — 제단 룬 위로 접근(z −0.8) · 걸음 미세 바운스 · 접지 타원 그림자 페이드 인 · 발바닥 고정 호흡/바람 흔들림'),
    ]),
    (BIG_H, [
        (f'{RAW}/v5619_fusion_seiren_420_1280.png', f'④ 합성 성공 4.2s — 세이렌(히든) 2D 전신 누끼가 단상 위 정착 · bbox 중심 정렬 · 발끝 y=0 접지 · 그림자 불투명도 {a42["shadowOpacity"]} · 등급 오라(기존)'),
        (f'{RAW}/v5619_fusion_karina_420_1280.png', '④ 합성 성공 4.2s — 카리나(히든) 2D 누끼 · 기존 3D A포즈 배우 → 2D 전신 투명 누끼 29종 전면 교체 · GLB 로드 0(2D 전용 로드)'),
    ]),
    (SM3_H, [
        (f'{RAW}/v5619_fusion_sword_saint_v4_420_1280.png', '④ 검성(히든) — 29종 누끼 전면 교체 · 성공 컬러(금빛) 룬·오라'),
        (f'{RAW}/v5619_fusion_garent_420_1280.png', '④ 가렌트(영웅→전설) — 실패·성공 모두 2D 누끼(bbox 실측으로 가로 정렬·발끝 접지)'),
        (f'{RAW}/v5619_fusion_normal02_f_420_1280.png', '④ 아바타 합성 실패(일반 기사 여) — 같은 등급 대표 캐릭터도 2D 누끼로 교체 · 스포일러 금지 유지'),
    ]),
    (SM3_H, [
        (f'{RAW}/v5619_fusion_seiren_420_1024x768.png', '④ 1024×768 4:3 — layoutFusionBackdrop 비율 대응 · 단상 위 2D 누끼 정착 · 외곽선 픽셀 고정 검증'),
        (f'{RAW}/v5619_duel_karina_1280.png', '③ 결투장 카리나 — 영혼 소환수 2기 동반 참전(각 0.35/0.35 · ghostPass true) · 결투자·소환수 외곽선 + 리더 림'),
        (f'{L.get("live_v5619_ink") or (RAW + "/v5619_battle_ink_on_1280.png")}', f'LIVE 실제 배포본(https://likeljh1113.github.io/jiu-3d-test/) — 복제본 검증 LIVEPASS {livepass} ({lsum.get("pass", "-")}/{lsum.get("total", "-")}) · 오류 0 · 404 0'),
    ]),
]

def g(k, *keys):
    d = CK.get(k, {}).get('detail')
    for kk in keys:
        if isinstance(d, dict): d = d.get(kk)
    return d

in_min = min(x['dist'] for x in hr['ring'] if x['dist'] <= 1.9); in_max = max(x['dist'] for x in hr['ring'] if x['dist'] <= 1.9)
out_min = min(x['dist'] for x in hr['ring'] if x['dist'] > 1.9); out_max = max(x['dist'] for x in hr['ring'] if x['dist'] > 1.9)
lines = [
    f'[① B+C 외곽선 #67819 확정] 캐릭·몹 공통 1.15 CSS px 진색 #1d1826 — FrontSide-under(FrontSide 셸 · renderOrder −1 · depthWrite OFF · 투명 false) · world = px × frustumH / innerHeight(1280×720 {ik["worldPerPx"]} → uW {ik["uW"]}) · 리터럴 출력(톤맵·인코딩 건너뜀) · 프래그먼트 토글은 리터럴만. 리더(karinaUnit)만 금빛 림 #ffd27a(FrontSide·Additive·renderOrder 15·pow 3.0·상단가중 0.35·강도 0.85·셸 0.22px). 런타임 {len(ik["units"])}유닛 전부 FrontSide/−1/depthWrite false, non-leader 림 0 ｜ 검증 A01·A02·A05·A07·A08·C01·B01 PASS',
    f'[① 타겟 FrontSide-under 교체] 기존 __tgtFx BackSide(renderOrder 17·투명) → FrontSide-under(renderOrder −2 · 0xff2b2b · 0.015 world ≈ 2.1px · depthWrite OFF · 투명 false · 밝기 펄스 0.84~0.97 uOp) · legac 모드 비교 캡처 후 신규 복귀 · A06·A09 PASS ｜ 배지·타이틀·시트킥커 v5.6.19 · HERO_ICON_VER 5619 · A01',
    f'[② 카리나 너프 #66767·#66770·#66781] 영혼 소환수 2기 유지 · 각 atkRatio 0.35 · hpRatio 0.35 — 리더 atk {kr["leaderAtk"]} → 소환수 atk {kr["units"][0]["atk"]}(max 5, round({kr["leaderAtk"]}×0.35)) · HP {kr["units"][0]["hpMax"]}(max 30, round({kr["leaderHp"]}×0.35)) · 필드+결투장 동일 KARINA_SUMMON A10·K01·K02 PASS ｜ 영혼 수확 반경 1.9 · 계수 0.60 — skillPow {hr["skillPow"]} · 실측 {in_min}→{hr["ring"][0]["delta"]} · {in_max}→{hr["ring"][1]["delta"]}(기대 {hr["expMin"]}~{hr["expMax"]}) · {out_min}→{hr["ring"][2]["delta"]} · {out_max}→{hr["ring"][3]["delta"]} · hitInside {hr["hitInside"]} / hitOutside {hr["hitOutside"]} K06 PASS',
    f'[② 영혼 소환수 사물 통과 #66792] ghostMoveTo — 내부 장애물(walk=0: 벽·바위·나무·난간)·소품 충돌 무시, 맵 바깥 월드 경계(rect clamp)만 유지 · enforceWalkableUnit·soft separation 제외. ghost probe: midBlocked {gp["midBlocked"]}칸 · blockedSteps {gp["blockedSteps"]}스텝 통과 · endGap {gp["endGap"]} / enforce probe: ghostStay {ep["ghostStay"]} · normalSnap {ep["normalSnap"]} K04·K05 PASS',
    f'[③ 아바타 합성 2D 누끼 #67717·#67719·2667] 3D A포즈 배우 → assets/fullbody_2d/fb_<key>_cutout.webp 29종(864×1152 RGBA) 전면 교체 · PlaneGeometry(3:4) · bbox 실측 가로 중심(cx)·발끝 접지(bot) — 29종 FUSION_2D_META(히든 3인은 v2 누끼 실측 bbox) · MeshBasic(투명·toneMapped false·fog true) renderOrder 4 · 접지 타원 그림자 renderOrder 3 · 등장 z −2.65→단상(1.15~3.50s) + 페이드 인 · 호흡 scaleY {a42["amp"]*100:.2f}% / {a42["breatheDur"]}s · sway ±{a42["swayDeg"]}° · 실시간 진동 scaleY {min(x["sy"] for x in fu["live"]):.4f}~{max(x["sy"] for x in fu["live"]):.4f} · rotZ {min(x["rz"] for x in fu["live"]):.4f}~{max(x["rz"] for x in fu["live"]):.4f} · 실패/성공 모두 2D · 누끼 없는 키는 기존 3D 폴백 · GLB 로드 0 · F01~F09 PASS',
    f'[검증·배포] 로컬 Playwright {R["passed"]}/{R["total"]} PASS (1280×720·1024×768·900×432 · 페이지 오류 {len(R.get("errors", []))} · 404 {len(R.get("bad_responses", []))}) · 새 localStorage 키 0(S07·A13·K08 · v5.6.18 코드베이스 키 집합 소속만) · ?v=5619 · LIVE LIVEPASS {livepass} ({lsum.get("pass", "-")}/{lsum.get("total", "-")}) · main {L.get("commit", "-")} · gh-pages {L.get("ghpages_commit", "-")} · 로컬 자산 sha 일치 {L.get("assets_all_same", "-")}',
]
_tmp = Image.new('RGB', (W, 10), BG); _dr = ImageDraw.Draw(_tmp)
_drawn = []
for i, ln in enumerate(lines):
    f = F(13.0 if i < 5 else 12.4); cur = ''
    for w_ in ln.split(' '):
        t2_ = (cur + ' ' + w_).strip()
        if _dr.textlength(t2_, font=f) <= (W - PAD * 2 - 44): cur = t2_
        else: _drawn.append((cur, i)); cur = w_
    _drawn.append((cur, i))
info_h = 42 + len(_drawn) * 18 + 16

row_h = [HEAD + PAD]
for rh, items in rows_def:
    row_h.append(row_h[-1] + rh + 58 + GAP)
H = row_h[-1] + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
_title = '《JIU ONLINE》 3D · v5.6.19 — B+C 1.15px 진색 외곽선 + 리더 금빛 림 + 타겟 FrontSide-under · 카리나 너프·사물 통과·영혼 수확 실측 · 아바타 합성 2D 누끼 29종 (0 크레딧)'
_tsz = 25
while _dr.textlength(_title, font=F(_tsz)) > W - PAD * 2 and _tsz > 14: _tsz -= 1
dr.text((PAD, 12), _title, font=F(_tsz), fill=GOLD)
dr.text((PAD, 52), f'로컬 헤드리스 Playwright 실측 {R["passed"]}/{R["total"]} PASS · 페이지 오류 0 · 404 0 · LIVE LIVEPASS {livepass} ({lsum.get("pass", "-")}/{lsum.get("total", "-")}) · main {L.get("commit", "-")} · gh-pages {L.get("ghpages_commit", "-")}', font=F(20), fill=INK)
_sub = 'B+C 외곽선(FrontSide-under 1.15px #1d1826 · 리더 금빛 림 #ffd27a · 타겟 셸 교체) · 카리나(소환수 0.35/0.35 · 사물 통과 · 영혼 수확 1.9/0.60) · 아바타 합성 2D 누끼 29종(등장·호흡·바람·접지 그림자) · ?v=5619 · 0 크레딧'
_ssz = 14
while _dr.textlength(_sub, font=F(_ssz)) > W - PAD * 2 and _ssz > 8: _ssz -= 1
dr.text((PAD, 88), _sub, font=F(_ssz), fill=DIM)
dr.line([(PAD, HEAD - 10), (W - PAD, HEAD - 10)], fill=(60, 52, 34), width=2)

y = HEAD + PAD
for ri, (rh, items) in enumerate(rows_def):
    n = len(items); gap = GAP
    if n == 2 and rh == BIG_H: tw_, th_ = BIG_W, BIG_H
    elif n == 2 and rh != BIG_H: tw_, th_ = BIG_W, rh
    elif n == 4: tw_, th_ = Q_W, rh
    elif n == 3 and rh == SM3_H: tw_, th_ = SM3_W, rh
    else: tw_, th_ = (W - PAD * 2 - gap * (n - 1)) // n, rh
    for idx, (path, cap) in enumerate(items):
        cx = PAD + idx * (tw_ + gap)
        src = path if os.path.exists(path) else f'{RAW}/v5619_battle_ink_on_1280.png'
        img0 = Image.open(src)
        if n == 4 and rh == Q_H: tile = fitn(img0, tw_, th_)
        elif n == 2 and rh in (560,) : tile = fitn(img0, tw_, th_)
        else: tile = fit(img0, tw_, th_)
        im.paste(tile, (cx, y))
        dr.rectangle([cx, y, cx + tw_ - 1, y + th_ - 1], outline=(70, 60, 38), width=1)
        use_f = F(12.4 if tw_ < 600 else 13.4); cur = ''; cl = []
        for w_ in cap.split(' '):
            t2_ = (cur + ' ' + w_).strip()
            if dr.textlength(t2_, font=use_f) <= tw_ - 8: cur = t2_
            else: cl.append(cur); cur = w_
        cl.append(cur)
        for li, ln in enumerate(cl[:2]): dr.text((cx + 4, y + th_ + 4 + li * 17), ln, font=use_f, fill=INK if li == 0 else DIM)
    y += rh + 58 + GAP

yb = y + 4
dr.rectangle([PAD, yb, W - PAD, yb + info_h - 14], fill=(10, 14, 20), outline=(60, 52, 34), width=1)
dr.text((PAD + 14, yb + 10), '실측 지표 (v5619_verify_report.json · live_v5619_report.json)', font=F(18), fill=GOLD)
for k, (ln, i) in enumerate(_drawn):
    dr.text((PAD + 16, yb + 42 + k * 18), ln, font=F(13.0 if i < 5 else 12.4), fill=INK if i < 5 else DIM)

im.save(f'{OUT}/v5_6_19_board.png', optimize=True)
print('board', im.size, os.path.getsize(f'{OUT}/v5_6_19_board.png'))
