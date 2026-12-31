#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.23 최종 검수 보드 (v5_6_23_board.png) — 1900px 폭"""
from PIL import Image, ImageDraw, ImageFont
import json, os, math

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_23'
RAW = f'{OUT}/raw'
WORK = f'{OUT}/_work'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
F = {s: ImageFont.truetype(FONT, s) for s in (13, 14, 15, 16, 17, 19, 21, 24, 28, 34, 40, 44, 48)}
FB_ = {s: ImageFont.truetype(FB, s) for s in (15, 16, 17, 19, 21, 24, 28, 34, 40, 44, 48)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255)

W = 1900


def text(d, x, y, s, size=17, fill=TXT, anchor='la', bold=False):
    d.text((x, y), s, font=(FB_ if bold else F)[size], fill=fill, anchor=anchor)


def panel(d, x, y, w, h, title=None, tcol=GOLD, sub=None):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=PANEL, outline=LINE, width=2)
    if title:
        text(d, x + 16, y + 10, title, 24, tcol, bold=True)
    if sub:
        text(d, x + 16, y + 44, sub, 15, DIM)


def fit(im, w, h):
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    out = Image.new('RGB', (w, h), (10, 12, 18))
    out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return out


def img(name, w, h):
    p = name if os.path.isabs(name) else f'{RAW}/{name}'
    return fit(Image.open(p).convert('RGB'), w, h)


def main():
    R = json.load(open(f'{OUT}/v5623_verify_report.json', encoding='utf-8'))
    G = json.load(open(f'{OUT}/gateway_xray_v5623_report.json', encoding='utf-8'))
    sm = R['summary']
    se = R['seiren_state']
    live = None
    lp = f'{OUT}/live_v5623_report.json'
    if os.path.exists(lp):
        try: live = json.load(open(lp, encoding='utf-8'))
        except Exception: live = None
    livepass = bool(live and live.get('LIVEPASS'))
    lvsm = (live or {}).get('summary', {})

    # 세로 배치 계획 먼저 계산
    H_HEAD = 150
    s1_y = H_HEAD + 16
    S1_H = 44 + 30 + 405 + 26 + 250 + 26 + 300 + 26 + 360 + 40   # 타이틀 + 4행 + 여백
    s2_y = s1_y + S1_H + 16
    S2_H = 44 + 16 + 300 + 52
    s3_y = s2_y + S2_H + 16
    S3_H = 44 + 310 + 70 + 30
    s4_y = s3_y + S3_H + 16
    S4_H = 560
    H = s4_y + S4_H + 24
    board = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(board)

    # ═══ 헤더 ═══
    d.rectangle([0, 0, W, H_HEAD], fill=(17, 22, 34))
    d.line([0, H_HEAD, W, H_HEAD], fill=GOLD, width=3)
    text(d, 36, 18, '《JIU ONLINE》 3D · v5.6.23', 44, GOLD, bold=True)
    text(d, 36, 78, '세이렌 맨손 신규 GLB + 독립 쌍단검 2자루 역수(reverse-grip)  ·  신규 전용 3D GLB 7종 인게임 전면 교체  ·  1.5 서단 대교 X-ray 확장 (#68977 · 2688)', 21, TXT)
    text(d, 36, 110, '0 크레딧 (Tripo 0 · images 0 · videos 0)  ·  gh-pages 슬림 배포  ·  mask ver 5623', 15, DIM)
    # 우측 배지
    bx = W - 36
    if live is not None:
        text(d, bx, 22, ('LIVEPASS ' + str(livepass)) + '  (%d/%d)' % (lvsm.get('pass', 0), lvsm.get('total', 0)), 21, GRN if livepass else RED, anchor='ra', bold=True)
    else:
        text(d, bx, 22, 'LIVE 검증 대기', 21, DIM, anchor='ra', bold=True)
    text(d, bx, 54, '로컬 Playwright %d/%d PASS' % (sm['pass'], sm['total']), 19, GRN if sm['fail'] == 0 else RED, anchor='ra', bold=True)
    text(d, bx, 86, 'index.html · v5.6.23 · mask 5623 · errors 0', 15, DIM, anchor='ra')
    text(d, bx, 110, '0 크레딧 · 3D GLB 8종 교체 (세이렌 + 전용 7종)', 15, DIM, anchor='ra')

    # ═══ ① 세이렌 ═══
    panel(d, 24, s1_y, W - 48, S1_H, '① 세이렌 — 맨손 A포즈 신규 GLB(1.10MB · 65본 · 19,080 tris · halfW 0.359→0.258 실측) + 기존 dagger_opt.glb 2자루를 RightHand/LeftHand 본 소켓에 역수(reverse-grip) 부착',
          GOLD, '정면·측면·후면·양손 초근접 확대 + 이동/공격 포즈 프리즈 · 망토(숄더 케이프)·스커트 웨이트 보정 6,029정점 · 소매/망토 찢어짐 0% (정점 회전 없음 · 독립 오브젝트 소켓)')
    x0 = 40; y = s1_y + 74
    cw = 440; ch = 405; gap = 18
    cells = [
        ('BEFORE · v5.6.22 (내장 쌍단검 · 전진 그립)', f'{ROOT}/shots_v5_6_18/raw/_big_after_front.png', RED),
        ('AFTER · v5.6.23 정면 (독립 쌍단검 2자루 역수)', 'seiren_after_full_front.png', GRN),
        ('BEFORE · v5.6.22 측면', f'{ROOT}/shots_v5_6_18/raw/_big_after_side.png', RED),
        ('AFTER · v5.6.23 측면 (우측)', 'seiren_after_full_sideR.png', GRN),
    ]
    for i, (cap, p, col) in enumerate(cells):
        cx = x0 + i * (cw + gap)
        board.paste(img(p, cw, ch), (cx, y + 22))
        d.rectangle([cx, y + 22, cx + cw, y + 22 + ch], outline=col, width=2)
        text(d, cx + 4, y, cap, 15, col, bold=True)
    y += 22 + ch + 26
    # 확대 4방향 (2560x1440)
    zw = 440
    zshots = [('확대 · 정면', 'seiren_after_zoom_front.png'), ('확대 · 우측', 'seiren_after_zoom_sideR.png'), ('확대 · 후면', 'seiren_after_zoom_back.png'), ('확대 · 좌측', 'seiren_after_zoom_sideL.png')]
    for i, (cap, nm) in enumerate(zshots):
        cx = x0 + i * (zw + gap)
        board.paste(img(nm, zw, 250), (cx, y + 22))
        d.rectangle([cx, y + 22, cx + zw, y + 22 + 250], outline=LINE, width=1)
        text(d, cx + 4, y, cap + ' (galZoom 0.60 · HD 2048)', 15, DIM)
    y += 22 + 250 + 26
    # 양손 초근접
    hshots = [('우손(RightHand) 정면', 'seiren_after_handR_front.png'), ('좌손(LeftHand) 정면', 'seiren_after_handL_front.png'), ('우손 후면', 'seiren_after_handR_back.png'), ('좌손 좌측면', 'seiren_after_handL_sideL.png')]
    hw = 300
    for i, (cap, nm) in enumerate(hshots):
        cx = x0 + i * (hw + gap)
        board.paste(img(nm, hw, 300), (cx, y + 22))
        d.rectangle([cx, y + 22, cx + hw, y + 22 + 300], outline=TEAL, width=2)
        text(d, cx + 4, y, cap, 15, TEAL, bold=True)
    # 우측 설명 박스
    tx = x0 + 4 * (hw + gap) + 8; tw = W - 40 - tx
    d.rounded_rectangle([tx, y + 22, tx + tw, y + 22 + 300], radius=10, fill=(18, 22, 32), outline=LINE, width=1)
    lines = [
        ('역수(reverse-grip) 소켓', GOLD, 19, True),
        ('· 자산: assets/weapons/dagger_opt.glb (기존) · scale 0.32 · 길이 0.32', TXT, 15, False),
        ('· 부착: mixamorig:RightHand / LeftHand 본 소켓 (bone-socket)', TXT, 15, False),
        ('· dir R [-0.34,-0.78,-0.52] · L [+0.34,-0.78,-0.52]  (칼끝 = 아래·바깥·뒤)', TXT, 15, False),
        ('· flat R [-0.55,0.20,0.81] · L [+0.55,0.20,0.81]  (칼날 면 = 바깥·앞)', TXT, 15, False),
        ('· off  R [-0.012,-0.034,0.008] · L [0.010,-0.034,0.008]  (손바닥 중심)', TXT, 15, False),
        ('· API A.v5623().seiren.weapons: 2자루 · grip reverse · ready ✓ · handDist 0.037', TXT, 15, False),
        ('', TXT, 15, False),
        ('웨이트 보정 (fixSeirenClothWeights · 0 크레딧 · 정점 회전 0)', GOLD, 19, True),
        ('· 진짜 손 407정점(L191·R216) → Hand 본 100% 강체 (손 뼈 축 0.06 이내)', TXT, 15, False),
        ('· 숄더 케이프 5,029정점 → Spine2↔Spine1↔Spine↔Hips+UpLeg 높이 그라디언트', TXT, 15, False),
        ('· 허리·스커트 815 + 코트패널 312 → Hips/UpLeg/Spine · 다리 팔 블리드 154 제거', TXT, 15, False),
        ('· 결과: 회전·공격 자세에서도 망토·스커트가 팔을 따라 들리지 않음 (찢어짐 0)', GRN, 15, False),
    ]
    ly = y + 34
    for s, col, sz, bd in lines:
        text(d, tx + 14, ly, s, sz, col, bold=bd); ly += 21 if sz == 15 else 25
    y += 22 + 300 + 26
    # 포즈 프리즈
    pshots = [('이동 프리즈 · 정면', 'seiren_after_move_front.png'), ('1타 준비 · 정면', 'seiren_after_atk0_front.png'), ('3타 회전 베기 · 정면', 'seiren_after_atk2_front.png'), ('3타 · 우측', 'seiren_after_atk2_sideR.png'), ('이동 · 우측', 'seiren_after_move_sideR.png')]
    pw = 352
    for i, (cap, nm) in enumerate(pshots):
        cx = x0 + i * (pw + gap)
        board.paste(img(nm, pw, 320), (cx, y + 22))
        d.rectangle([cx, y + 22, cx + pw, y + 22 + 320], outline=LINE, width=1)
        text(d, cx + 4, y, cap, 15, DIM)
    y += 22 + 320

    # ═══ ② 신규 전용 7종 ═══
    panel(d, 24, s2_y, W - 48, S2_H, '② 신규 전용 3D GLB 7종 — 재활용 해제 · 인게임 실출현 캡처 (실제 전투 화면 · 저장 데이터 시드)',
          GOLD, '각 엔진 ENEMY_DEFS.model = 자기 키 · scale 1.0 (1.55×~1.78× 실측 배율은 MODELS.base) · grade 제거(Tripo 원본 텍스처) · MOTION_CLASS 계열 유지 · skeleton_lancer = RightHand 장창(spear_opt)')
    en = [
        ('lighthouse_keeper', '등대지기', '248cm · 1.550× · 66본 · soldier', 'enemy_lighthouse_keeper.png', '1.4 끝없는 대교'),
        ('bugbear_warlord', '버그베어 우두머리', '280cm · 1.750× · 65본 · boss', 'enemy_bugbear_warlord.png', '1.5 관문길'),
        ('skeleton_lancer', '해골 창병', '190cm · 1.188× · 65본 · lancer + 창', 'enemy_skeleton_lancer.png', '1.5 관문길 · ② 성채'),
        ('mist_fae', '안개 요정', '135cm · 0.844× · 65본 · seiren', 'enemy_mist_fae.png', '④ 요정의 안개숲'),
        ('crystal_sprite', '수정 정령', '110cm · 0.688× · 65본 · boss', 'enemy_crystal_sprite.png', '④ 요정의 안개숲'),
        ('briar_golem', '가시 덩굴 골렘', '215cm · 1.344× · 65본 · boss', 'enemy_briar_golem.png', '④ 요정의 안개숲'),
        ('grove_warden_boss', '숲의 수호자 (BOSS)', '285cm · 1.781× · 65본 · boss', 'enemy_grove_warden.png', '④ 요정의 안개숲'),
    ]
    ew = 256; eh = 300; eg = 12; ex0 = 36; ey = s2_y + 76
    for i, (k, nm, stat, f, mp) in enumerate(en):
        cx = ex0 + i * (ew + eg)
        board.paste(img(f, ew, eh), (cx, ey + 24))
        d.rectangle([cx, ey + 24, cx + ew, ey + 24 + eh], outline=LINE, width=1)
        text(d, cx + 2, ey, nm, 16, GOLD if i != 6 else VIO, bold=True)
        text(d, cx + 2, ey + 24 + eh + 4, stat, 14, TXT)
        text(d, cx + 2, ey + 24 + eh + 24, mp + ' · ' + k, 13, DIM)

    # ═══ ③ 1.5 서단 대교 X-ray ═══
    panel(d, 24, s3_y, W - 48, S3_H, '③ 1.5 서단 대교 (gateway_v4 · #68977 · 2688) — 앞 난간 띠 + 그 위로 솟은 화로 기둥 윗부분 · 사각 기둥 윗부분까지 노란 X-ray 확장',
          GOLD, '노란색 = walk 255 + shade_occl 170 (X-ray 통과) · 빨간색 = walk 0 + shade_occl 0 (막힘) · BEFORE/AFTER 동일 좌표 크롭')
    gb = Image.open(f'{RAW}/gw_west_bridge_xray_before.png').convert('RGB')
    ga = Image.open(f'{RAW}/gw_west_bridge_xray_after.png').convert('RGB')
    gw_w = 900; gw_h = int(gw_w * gb.height / gb.width)
    gy = s3_y + 78
    board.paste(fit(gb, gw_w, gw_h), (40, gy + 22)); d.rectangle([40, gy + 22, 40 + gw_w, gy + 22 + gw_h], outline=RED, width=2)
    text(d, 44, gy, 'BEFORE · v5.6.22 — 기둥 윗부분 2곳이 빨간색(walk 0)으로 막힘', 15, RED, bold=True)
    ax = 40 + gw_w + 20
    board.paste(fit(ga, gw_w, gw_h), (ax, gy + 22)); d.rectangle([ax, gy + 22, ax + gw_w, gy + 22 + gw_h], outline=GRN, width=2)
    text(d, ax + 4, gy, 'AFTER · v5.6.23 — 화로 기둥 상단 + 사각 기둥 상단 노란 X-ray 확장', 15, GRN, bold=True)
    # AFTER 에 변경 박스 강조 (crop 좌표 → 이미지 좌표 변환)
    # gw_west_bridge_xray_*.png 는 _work/gw_west_bridge_hi_*.png 와 같은 크롭? 좌표는 report 의 bbox 사용 — 크롭 범위는 _work/gw_west_bridge_before_grid.png 로 확인
    info = ('변경 픽셀 %d px = 화로 기둥 상단 895 px [cols 95–137 · rows 1994–2018] + 사각 기둥 상단 432 px [cols 288–323 · rows 2007–2018]\n'
            '난간 띠(rows 2019–2056 × cols 0–359) 13,680 px 유지 · 난간 아래 앞벽/아치/물속 기둥 113,097 px 변경 0 · rows 1993 위 변경 0 · 상판 row 2000 전 구간 walk 255\n'
            '노란 픽셀 258,075 → 259,402 (+1,327) · 불변식 walk=0 ∩ shade_occl>8 = 0 px (8개 맵 전부 0) · after sha16 walk facf68ae7c427a15 / shade 1e9fda3fdce1848c') % G['changed_px']
    text(d, 40, gy + 22 + gw_h + 8, info, 14, TXT)
    # in-game shot
    gs = Image.open(f'{RAW}/gw_v5623_west_bridge_game_full.png').convert('RGB')
    sheet_w = 420
    # 우측 하단은 info 가 차지하므로 in-game 은 S3 위 우측에 작게? 공간 부족 시 생략 대신 S4 로 이동

    # ═══ ④ 라이브 요약 ═══
    panel(d, 24, s4_y, W - 48, S4_H, '④ 검증 · 라이브 요약', GOLD)
    # 좌측: 실게임 화면
    board.paste(fit(gs, 760, 428), (40, s4_y + 66))
    d.rectangle([40, s4_y + 66, 40 + 760, s4_y + 66 + 428], outline=LINE, width=1)
    text(d, 44, s4_y + 44, 'v5.6.23 실게임 — 1.5 관문길 서단 대교 (확장 X-ray 위를 캐릭터가 통과 · 하단 배지 3D · v5.6.23)', 14, DIM)
    # 우측: 수치
    tx = 830; ty = s4_y + 64
    checks = [
        ('로컬 Playwright', '%d/%d PASS (elapsed %ss)' % (sm['pass'], sm['total'], R.get('elapsed_s')), GRN if sm['fail'] == 0 else RED),
        ('LIVE (gh-pages)', ((('LIVEPASS True (%d/%d)' % (lvsm.get('pass', 0), lvsm.get('total', 0))) if livepass else (('LIVEPASS False (%d/%d)' % (lvsm.get('pass', 0), lvsm.get('total', 0))) if live else '라이브 검증 대기'))) + (' · waited %ss' % lvsm.get('elapsed_s') if live else ''),
         GRN if livepass else (RED if live else DIM)),
    ]
    for a, b, col in checks:
        text(d, tx, ty, a, 17, DIM); text(d, tx + 170, ty, b, 17, col, bold=True); ty += 28
    ty += 6
    rows = [
        ('버전', 'v5.6.23 · badge 3D · v5.6.23 · title 《JIU ONLINE》 3D · v5.6.23 · 태초의 섬'),
        ('MASK_SRC ver', 'island/highway/bridge/silver_citadel/cherry_path/fairy_forest = 5623'),
        ('세이렌 MODELS', '1103384B · 19080 tris · nativeH 0.981 · halfW 0.258 · base 1.069 · cm 171 · 65본'),
        ('세이렌 쌍단검', 'JOB_WEAPON.seiren = dual → 독립 dagger_opt 2자루 역수 소켓 (R/L) · handDist 0.037'),
        ('세이렌 웨이트', '진짜 손 rigid L191·R216 (총 407) · 케이프 5,029 · 스커트 815 + 312 · 블리드 154'),
        ('신규 전용 7종', 'lighthouse_keeper 1.55× · bugbear_warlord 1.75× · skeleton_lancer 1.188× + 창 · mist_fae 0.844× · crystal_sprite 0.688× · briar_golem 1.344× · grove_warden 1.781×'),
        ('맵 사전 로드', 'bridge += lighthouse_keeper · highway += skeleton_lancer, bugbear_warlord · catacomb/silver_citadel/cherry_path += skeleton_lancer · fairy_forest = 신규 4종'),
        ('엔진 defs', 'ENEMY_DEFS 7종 model=자기 키 · scale 1.0 · grade 제거(원본 텍스처) · MOTION_CLASS soldier/boss/lancer/seiren 유지'),
        ('자산', 'assets/*_h35_opt.glb 7종 추가 + seiren_h35_opt.glb 교체 + hd/seiren_basecolor_hd.webp 2048 교체'),
        ('마스크', 'gateway_v4 walk/shade 갱신 · 변경 1,327px · 불변식 0px (8맵) · 서단 대교 X-ray 확장'),
    ]
    for k, v in rows:
        text(d, tx, ty, k, 15, GOLD)
        # 값이 길면 줄바꿈
        line = ''
        for ch in v:
            if d.textlength(line + ch, font=F[15]) > (W - 60 - tx - 130):
                text(d, tx + 130, ty, line, 15, TXT); ty += 21; line = ''
            line += ch
        if line: text(d, tx + 130, ty, line, 15, TXT); ty += 21
        ty += 7
    # LIVE 세부
    if live:
        ty += 6
        text(d, tx, ty, 'LIVE 체크', 15, GOLD); ty += 21
        chk = (live.get('checks') or {})
        for k in sorted(chk.keys()):
            c = chk[k]
            text(d, tx + 8, ty, ('✓ ' if c.get('ok') else '✗ ') + k, 13, GRN if c.get('ok') else RED); ty += 18

    board.save(f'{OUT}/v5_6_23_board.png', optimize=True)
    print('board', board.size, os.path.getsize(f'{OUT}/v5_6_23_board.png'))


if __name__ == '__main__':
    main()
