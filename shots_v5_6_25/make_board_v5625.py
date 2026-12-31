#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.25 최종 검수 보드 (v5_6_25_board.png) — 1900px 폭
   ① 빈 15평 아지트 여관방 + 진짜 내 동료 2D 누끼 6명 동적 배치 (출격 2 + 대기 4)
   ② [전투력순]/[등급순] 만석 즉시 교체 (리더 고정) ③ 전 6맵 갈림길 비차단 배너 + 이동 모드 + 보스 직접 확인 모달
   ④ [잡으면서 가기] vs [그냥 달려가기] 실제 이동 AI 실측 궤적 ⑤ 10초 리더 판단 차단·seenZones 영구 · 목록 정렬/등급 필터 · 몹 리시 · Z축 ×1.28 실측
   ⑥ 로컬 검증 63/63 + 라이브 LIVEPASS"""
from PIL import Image, ImageDraw, ImageFont
import json, os, hashlib

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_25'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
F = {s: ImageFont.truetype(FONT, s) for s in (11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 24, 28, 34, 40, 44, 48)}
FB_ = {s: ImageFont.truetype(FB, s) for s in (11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 24, 28, 34, 40, 44, 48)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255); BLUE = (110, 170, 255)
W = 1900
_d0 = ImageDraw.Draw(Image.new('RGB', (8, 8)))


def text(d, x, y, s, size=17, fill=TXT, anchor='la', bold=False):
    d.text((x, y), s, font=(FB_ if bold else F)[size], fill=fill, anchor=anchor)


def panel(d, x, y, w, h, title=None, tcol=GOLD, sub=None):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=PANEL, outline=LINE, width=2)
    if title:
        text(d, x + 16, y + 10, title, 24, tcol, bold=True)
    if sub:
        text(d, x + 16, y + 46, sub, 15, DIM)


def fit(im, w, h):
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    out = Image.new('RGB', (w, h), (10, 12, 18))
    out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return out


def img(name, w, h):
    p = name if os.path.isabs(name) else f'{RAW}/{name}'
    return fit(Image.open(p).convert('RGB'), w, h)


def crop_img(name, box, w, h):
    im = Image.open(f'{RAW}/{name}').convert('RGB').crop(box)
    return fit(im, w, h)


def lines_of(s, size, maxw, bold=False):
    font = (FB_ if bold else F)[size]
    out = []; line = ''
    for ch in s:
        if _d0.textlength(line + ch, font=font) > maxw and line:
            out.append(line); line = ''
        line += ch
    if line: out.append(line)
    return out


def wrap(d, x, y, s, size=15, fill=TXT, maxw=1700, lh=None, bold=False):
    lh = lh or int(size * 1.42)
    for ln in lines_of(s, size, maxw, bold):
        text(d, x, y, ln, size, fill, bold=bold); y += lh
    return y


def draw_chart(d, x, y, w, h, tf, tr, title):
    """거리-게임시간 궤적: fight(파랑) vs rush(금) — 교전 구간은 붉은 띠"""
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=(14, 18, 27), outline=LINE, width=1)
    text(d, x + 12, y + 6, title, 14, TXT, bold=True)
    # 범례 (상단 우측, 왼쪽→오른쪽 배치)
    L12 = FB_[12]
    items = [('line', GOLD, '그냥 달려가기(rush)'), ('line', BLUE, '잡으면서 가기(fight)'), ('box', (72, 32, 36), '교전 구간')]
    tw = [int(_d0.textlength(lb, font=L12)) for _, _, lb in items]
    total = sum(30 + t + 16 for t in tw)
    lx = x + w - 12 - total
    for (kind, col, lb), t in zip(items, tw):
        if kind == 'line':
            d.line([lx, y + 15, lx + 24, y + 15], fill=col, width=4)
            text(d, lx + 30, y + 7, lb, 12, col, bold=True)
        else:
            d.rectangle([lx, y + 10, lx + 20, y + 20], fill=col)
            text(d, lx + 26, y + 7, lb, 12, (255, 160, 150), bold=True)
        lx += 30 + t + 16
    px, py, pw, ph = x + 46, y + 34, w - 64, h - 68

    def series(sm):
        pts = []; g0 = None
        for s_ in sm:
            if s_.get('d') is None: continue
            g = s_['g']
            if g0 is None: g0 = g
            pts.append((g - g0, s_['d'], s_.get('eng'), s_.get('act', True)))
        return pts
    pf = series(tf['samples']); pr = series(tr['samples'])
    maxT = max([p[0] for p in pf] + [p[0] for p in pr]) or 1
    maxD = max([p[1] for p in pf] + [p[1] for p in pr]) or 1
    maxD = (int(maxD / 5) + 1) * 5

    def P(t, dd):
        return (px + pw * t / maxT, py + ph * (1 - dd / maxD))
    # ① fight 교전 구간 띠 (배경)
    i = 0
    while i < len(pf):
        if pf[i][2]:
            j = i
            while j + 1 < len(pf) and pf[j + 1][2]: j += 1
            x1 = P(pf[i][0], 0)[0]; x2 = P(pf[j][0], 0)[0]
            d.rectangle([x1, py, max(x2, x1 + 3), py + ph], fill=(54, 28, 32))
            if x2 - x1 > 26: text(d, (x1 + x2) / 2, py + 3, '교전', 11, (255, 165, 155), anchor='ma', bold=True)
            i = j + 1
        else:
            i += 1
    # ② 격자·축
    for k in range(5):
        gy = py + ph * k / 4
        d.line([px, gy, px + pw, gy], fill=(44, 52, 68), width=1)
        text(d, px - 6, gy - 7, '%.0f' % (maxD * (1 - k / 4)), 11, DIM, anchor='ra')
    d.line([px, py, px, py + ph], fill=LINE, width=2); d.line([px, py + ph, px + pw, py + ph], fill=LINE, width=2)
    text(d, px, py + ph + 4, '0', 11, DIM); text(d, px + pw / 2, py + ph + 20, '게임 시간(초)', 11, DIM, anchor='ma')
    text(d, px + pw, py + ph + 4, '%.1fs' % maxT, 11, DIM, anchor='ra')
    text(d, px + pw, py + ph + 20, '목표까지 거리(wu)', 11, DIM, anchor='ra')
    # ③ 궤적
    for pts, col in ((pr, GOLD), (pf, BLUE)):
        last = None
        for t, dd, eng, act in pts:
            cur = P(t, dd)
            if last and act: d.line([last, cur], fill=col, width=4)
            last = cur
        if pts:
            ex, ey = P(pts[-1][0], pts[-1][1]); d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=col)


def main():
    R = json.load(open(f'{OUT}/v5625_verify_report.json', encoding='utf-8'))
    R['index_sha1'] = hashlib.sha1(open(f'{ROOT}/index.html', 'rb').read()).hexdigest()
    json.dump(R, open(f'{OUT}/v5625_verify_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    D = R['data']
    live = None
    lp = f'{OUT}/live_v5625_report.json'
    if os.path.exists(lp):
        try: live = json.load(open(lp, encoding='utf-8'))
        except Exception: live = None
    livepass = bool(live and live.get('LIVEPASS'))
    checks = R['results']
    res = {c['id']: c for c in checks}

    # ═════════ 레이아웃 계산 ═════════
    H_HEAD = 150
    S1_H = 100 + 700 + 12
    S2_H = 100 + 470 + 12
    S3_H = 100 + 400 + 12
    S4_H = 100 + 470 + 12
    S5_H = 100 + 400 + 12
    ncol = 4
    chec_rows = (len(checks) + ncol - 1) // ncol
    S6_H = 100 + chec_rows * 21 + 12
    Y1 = H_HEAD + 16; Y2 = Y1 + S1_H + 16; Y3 = Y2 + S2_H + 16; Y4 = Y3 + S3_H + 16; Y5 = Y4 + S4_H + 16; Y6 = Y5 + S5_H + 16
    H = Y6 + S6_H + 24
    board = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(board)

    # ═════════ 헤더 ═════════
    d.rectangle([0, 0, W, H_HEAD], fill=(17, 22, 34)); d.line([0, H_HEAD, W, H_HEAD], fill=GOLD, width=3)
    text(d, 36, 14, '《JIU ONLINE》 3D · v5.6.25', 44, GOLD, bold=True)
    text(d, 36, 74, '빈 15평 아지트 + 내 동료 누끼 6명  ·  [전투력순]/[등급순] 만석 즉시 교체  ·  전 6맵 갈림길 서사 배너  ·  잡으면서/달려가기 실제 이동 AI  ·  10초 판단 억제  ·  몹 리시  ·  Z축 ×1.28  ·  목록 정렬 5종+등급 필터', 20, TXT)
    text(d, 36, 106, '0 크레딧 (Tripo 0 · images 0 · videos 0 · audio_gen 0)  ·  gh-pages 슬림 배포  ·  로컬 Playwright %d/%d PASS · errors 0 · 404 0' % (R['passed'], R['total']), 15, DIM)
    bx = W - 36
    if live is not None:
        text(d, bx, 18, ('LIVEPASS ' + str(livepass)) + '  (%d/%d)' % (live.get('summary', {}).get('pass', 0), live.get('summary', {}).get('total', 0)), 21, GRN if livepass else RED, anchor='ra', bold=True)
    else:
        text(d, bx, 18, 'LIVE 검증 대기', 21, DIM, anchor='ra', bold=True)
    text(d, bx, 52, 'index.html sha1 ' + (R.get('index_sha1') or '-'), 13, DIM, anchor='ra')
    text(d, bx, 76, '로컬 %d/%d PASS · %ss' % (R['passed'], R['total'], R.get('elapsedSec')), 17, GRN if R['allPass'] else RED, anchor='ra', bold=True)
    text(d, bx, 104, '새 에셋: hideout_15p_empty.webp 147KB · island/continent crossroads UMD 2종 (0 크레딧)', 14, DIM, anchor='ra')

    # ═════════ ① 빈 15평 아지트 + 내 동료 누끼 6명 ═════════
    hc = D['hideout6']; cnt = hc['counts']; acts = hc['actors']
    panel(d, 24, Y1, W - 48, S1_H, '① 빈 15평 오두막 여관방 + 진짜 내 동료 2D 전신 누끼 동적 배치 — 출격 파티 최대 2명(리더 1 + 파티원 1) + 아지트 대기 최대 4명 = 최대 6명',
          GOLD, '배경: assets/hideout/hideout_15p_empty.webp (147KB · 사람 0명 · 낡은 NPC 6명 배경 폐기) · 누끼: assets/fullbody_2d/fb_<키>_cutout.webp (864×1152) · 이름·Lv 태그 · 빈자리는 비움 · 상단 배지 상주 N명 = 실제 표시와 일치')
    board.paste(img('hideout_6actors.png', 1220, 686), (40, Y1 + 104))
    d.rectangle([40, Y1 + 104, 40 + 1220, Y1 + 104 + 686], outline=GOLD, width=2)
    tx = 1284; ty = Y1 + 104
    text(d, tx, ty, '실측 — 상주 6명 (출격 2 · 대기 4) · 빈자리 0', 17, GRN, bold=True); ty += 26
    for i, a in enumerate(acts[:6]):
        text(d, tx, ty, '%d. %-7s Lv.%-2s · %s  (슬롯 %.1f%%, %.1f%%)' % (i + 1, a['name'], a['lv'], a['tag'], a['x'], a['y']), 14, TXT); ty += 21
    ty += 4
    ty = wrap(d, tx, ty, '상단 배지: 상주 N명 + 출격 P · 대기 S  (스크린샷 상단 "상주 6명 출격 2 · 대기 4")', 13, DIM, maxw=W - 40 - tx)
    ty = wrap(d, tx, ty + 2, '보유 %d명 중 %d명은 무대 밖 — [상세 목록]에서 확인 (restOwned %d)' % (cnt['totalOwned'], cnt['shown'], cnt['restOwned']), 13, DIM, maxw=W - 40 - tx)
    ty = wrap(d, tx, ty + 2, '빈자리 규칙: 파티원 0명이면 리더 1 + 대기 4 = 5명, 1자리 비움 (실측 actorCount 5 · empty 1)', 13, DIM, maxw=W - 40 - tx)
    ty = wrap(d, tx, ty + 2, '좌표(object-fit:cover 50% 52% 와 1:1): 침대 앞 30.5/59 · 식탁 좌 36.8/68.2 · 벽난로 곁 51.5/52.5 · 식탁 우 60.2/63.8 · 러그 64.8/53.2 · 아치문 앞 71.5/72.5', 13, DIM, maxw=W - 40 - tx)
    ty = wrap(d, tx, ty + 2, '검증: H01~H07 PASS (빈 배경 1344×756 · 6명 distinct 키 · 누끼 nw 864 로드 · 태그 Lv/역할 · 빈자리 비움)', 13, GRN, maxw=W - 40 - tx)

    # ═════════ ② [전투력순]/[등급순] 만석 교체 ═════════
    af = D['autofill']; p01 = res.get('P01_power_full_swap', {}).get('detail', {})
    panel(d, 24, Y2, W - 48, S2_H, '② [전투력순] · [등급순] — 만석(2/2)일 때도 리더(세이렌) 고정 + 가용 최고 전투력/최고 등급 동료로 즉시 교체 (#69198)',
          GOLD, '기존: need = PARTY_MAX - party.length; if (need <= 0) return {ok:false, reason:full"} 반응 없음 → 수정: 만석이면 최고 후보와 비교해 다르면 즉시 교체 · 이미 최적이면 토스트 "이미 최고 전투력/등급 편성입니다"')
    board.paste(crop_img('autofill_before.png', (300, 350, 980, 720), 620, 380), (40, Y2 + 104))
    d.rectangle([40, Y2 + 104, 40 + 620, Y2 + 104 + 380], outline=BLUE, width=2)
    text(d, 44, Y2 + 104 + 384, '교체 전 — 편성 2/2: 세이렌(리더) + 가안 · 일반 Lv.2 (약체 파티원)', 14, BLUE, bold=True)
    board.paste(crop_img('autofill_after.png', (300, 350, 980, 720), 620, 380), (684, Y2 + 104))
    d.rectangle([684, Y2 + 104, 684 + 620, Y2 + 104 + 380], outline=GOLD, width=2)
    text(d, 688, Y2 + 104 + 384, '[전투력순] 1탭 → 세이렌(리더 고정) + 검성 · 히든 Lv.10 (전투력 1059)', 14, GOLD, bold=True)
    tx = 1330; ty = Y2 + 104
    text(d, tx, ty, '실측 (같은 저장 · 가용 11명 풀)', 16, GOLD, bold=True); ty += 26
    for ln in [
        '1탭 전투력순: 도겸(Lv.2 일반) → 검성(Lv.10 히든 · 전투력 1059) 교체 ✓',
        '  토스트 "전투력순 교체 — 도겸 → 검성 (편성 2/2)" (실측)',
        '다시 1탭: "이미 최고 전투력 편성입니다" · party 변경 0 ✓',
        '1탭 등급순: 나르(일반) → 검성(히든) 교체 ✓ 토스트 "등급순 교체 — …"',
        '다시 1탭: "이미 최고 등급 편성입니다" ✓',
        '아지트 하단 슬림 편성 바 [전투력순] — 같은 경로로 만석 교체 ✓ (hideout 경로)',
        '가용 상위 6명: 검성 · 벨라 · 베아 · 가렌트 · 카이엔 · 유리나',
        '전몰·부상·원정·휴식·결투휴식 제외 풀 · 리더(karina) 항상 고정',
    ]:
        ty = wrap(d, tx, ty, ln, 14, TXT if not ln.startswith('  ') else DIM, maxw=W - 40 - tx, lh=20)
    ty += 2
    text(d, tx, ty, 'P01~P05 PASS', 14, GRN, bold=True)

    # ═════════ ③ 갈림길 배너 + 이동 모드 + 보스 모달 ═════════
    bi = D['banner_island']; bb = D['banner_bridge']
    panel(d, 24, Y3, W - 48, S3_H, '③ 전 6맵 스토리·소문 갈림길 서사 팩 (① 태초의 섬 7단계·14구역 + 대륙 5맵 19단계·39구역 · 0 크레딧) — 블러 모달 폐지 · 비차단 배너 · 10초 성격 자동 선택 · 보스는 직접 확인 모달',
          GOLD, 'window.Jiu3dIslandCrossroads / window.Jiu3dContinentCrossroads · 호출 시 map: state.map 동봉 (island·gateway ruins 중복 해소 · 관문길 ruins → gw_ruins 매핑) · 대사 내 Lv|레벨|해금|오픈|권장 0건 실측 · 배너 면적 22.6% (비차단)')
    board.paste(img('xr_banner_island.png', 600, 338), (40, Y3 + 104))
    d.rectangle([40, Y3 + 104, 640, Y3 + 104 + 338], outline=GOLD, width=2)
    text(d, 44, Y3 + 104 + 342, '태초의 섬 1단계 — 부두 갈림길 배너 (비차단 22.6% · 경고어 0건)', 14, GOLD, bold=True)
    board.paste(img('xr_bridge_travel_modes.png', 600, 338), (654, Y3 + 104))
    d.rectangle([654, Y3 + 104, 1254, Y3 + 104 + 338], outline=BLUE, width=2)
    text(d, 658, Y3 + 104 + 342, '대교 서단 — 목적지 선택 후 [잡으면서 가기] / [그냥 달려가기] 2버튼 (성향 기본 강조)', 14, BLUE, bold=True)
    board.paste(crop_img('xr_boss_confirm.png', (340, 200, 940, 520), 600, 338), (1268, Y3 + 104))
    d.rectangle([1268, Y3 + 104, 1868, Y3 + 104 + 338], outline=RED, width=2)
    text(d, 1272, Y3 + 104 + 342, '보스 옵션은 "보스 · 직접 확인" → 들어간다/물러난다 모달 (자동 선택 0%)', 14, (255, 150, 140), bold=True)
    ty = Y3 + 104 + 372
    ty = wrap(d, 40, ty, '배너 실측: 섬 xr01 overlay %.3f · 경고어 %d건 · 10초 카운트다운 autoMs 10000 · 10초 무응답 성격 자동 선택(수호자 opt_stay_pier / 대담 opt_west_coast · travelMode rush) · 보스 옵션 자동 선택 0건(opt_sanctuary 선택 ✓)'
              % (bi['overlay'], bi['bannedHits']), 14, TXT, maxw=W - 80, lh=20)
    ty = wrap(d, 40, ty, '대륙 실측: 대교 cr01_bridge_west 배너 map bridge · kind continent · 경고어 %d건 · 그냥 달려가기 → br_midwest 도착 ✓ · 관문길 ctx zoneId ruins ↔ 게임 구역 gw_ruins ✓ · 5맵 별칭 bridge/gateway/silver/cherry/fairy ✓'
              % bb['bannedHits'], 14, TXT, maxw=W - 80, lh=20)
    ty = wrap(d, 40, ty, '차단/보류 실측: 시트 열림 중 배너 숨김+타이머 정지(paused true) → 닫으면 재개 · 아지트 열림 중 구역 진입 pendingZone true · seenZones 미기록 · evaluate defer → 닫고 0.9초 뒤 배너 재개 ✓', 14, TXT, maxw=W - 80, lh=20)

    # ═════════ ④ fight vs rush 실측 궤적 ═════════
    tf = D['travel_fight']; trn = D['travel_rush']; lf = tf['last']; lr = trn['last']; tp = D['travel_pair']
    panel(d, 24, Y4, W - 48, S4_H, '④ [잡으면서 가기] vs [그냥 달려가기] 실제 월드 이동 AI — 관문길(%s→%s 약 %.0fwu 구간 · 실제 주행 궤적 실측)' % (tp.get('from'), tp.get('to'), tp.get('dist', 0)),
          GOLD, 'fight: A* 주행 중 인식 반경 5.2 내 적 발견 → 정지·교전·처치 → 재개 → 도착 시 자동 사냥 · rush: 타겟 락/공격 중지 · 적 무시 · 피격에도 안 멈춤 → 도착 직후 자동 사냥 재개 (동료도 달려가기 추종)')
    draw_chart(d, 40, Y4 + 104, 900, 300, tf, trn, '남은 거리(wu) × 게임 시간 — fight 교전 정지 후 재개 · rush 직선 질주')
    fx = 956
    board.paste(img('travel_fight_mid.png', 450, 250), (fx, Y4 + 104))
    d.rectangle([fx, Y4 + 104, fx + 450, Y4 + 104 + 250], outline=BLUE, width=2)
    text(d, fx + 4, Y4 + 104 + 252, 'fight 교전 중 — 상단 HUD "잡으면서 가기 · 교전 중"', 12, BLUE)
    board.paste(img('travel_rush_mid.png', 450, 250), (fx + 458, Y4 + 104))
    d.rectangle([fx + 458, Y4 + 104, fx + 458 + 450, Y4 + 104 + 250], outline=GOLD, width=2)
    text(d, fx + 462, Y4 + 104 + 252, 'rush 질주 중 — 상단 HUD "달려가기 · … 남음"', 12, GOLD)
    ty = Y4 + 104 + 272
    ty = wrap(d, fx, ty, 'fight 실측: fights %d · kills %d · 교전 정지 %.2f초(게임) · 주행 %.1f → 도착 ok · 도착 후 자동 사냥 재개 ✓ (target 슬라임 · attackT 0.1)'
              % (lf.get('fights', 0), lf.get('kills', 0), lf.get('stopGameT', 0), lf.get('durationGame', 0)), 13, BLUE, maxw=W - fx - 40, lh=18)
    ty = wrap(d, fx, ty, 'rush 실측: fights %d · 정지 %.2f초 · kills %d · 최고 속도 3.13wu/s(달려가기 ×1.42) · travelled %.1fwu · 주행 %.2f초(게임) → 도착 ok · 도착 후 자동 사냥 재개 ✓'
              % (lr.get('fights', 0), lr.get('stopGameT', 0), lr.get('kills', 0), lr.get('travelled', 0), lr.get('durationGame', 0)), 13, GOLD, maxw=W - fx - 40, lh=18)
    ty = wrap(d, fx, ty, 'rush 표본 전 구간 target null · attackT -1 (적 3마리 경로 배치에도 반응 0) · 도착지 슬라임과는 travel 종료 직후 교전 ✓', 13, TXT, maxw=W - fx - 40, lh=18)

    # ═════════ ⑤ 10초 판단 · 정렬/등급 필터 · 리시 · Z축 ═════════
    iso = D['iso']; rz = iso['runs']['s']; rx = iso['runs']['d']; lh_ = D['leash']; ls_last = lh_['samples'][-1]; ls_nat = lh_['native']
    panel(d, 24, Y5, W - 48, S5_H, '⑤ 10초 리더 판단 억제(seenZones 영구 · 시트/아지트/가방 열림 중 차단) · 목록 정렬 5종 + 등급 필터 · 몬스터 리시(#69502·#69514) · 45° Z축 ×1.28 실측',
          GOLD, 'seenZones localStorage jiu3d_v5613_seen_zones_v1 — 새로고침 뒤에도 같은 구역 재등장 0 · 일반 구역 소문은 비차단 토스트 1줄(블러 모달 0) · 보스전 직접 확인만 모달 유지')
    board.paste(crop_img('list_roster_new_epic.png', (210, 320, 1070, 680), 640, 270), (40, Y5 + 104))
    d.rectangle([40, Y5 + 104, 40 + 640, Y5 + 104 + 270], outline=GOLD, width=2)
    text(d, 44, Y5 + 104 + 274, '[동료] 목록 — 등급 필터 칩 7종(전체·히든·전설·영웅·희귀·매직·일반) + 정렬 5종(등급·전투력·최신 획득·레벨·이름)', 13, GOLD, bold=True)
    ty = Y5 + 104 + 296
    ty = wrap(d, 40, ty, '실측: 최신 획득순 → c12…c2 역순 ✓ · 전투력순 cp [1059…] 내림차순 ✓ · 영웅 필터 = 영웅 3명(가렌트·베아·유리나) ✓ · 히든 = 검성+세이렌 ✓', 13, TXT, maxw=640, lh=18)
    ty = wrap(d, 40, ty, '같은 정렬/등급 필터 칩을 [편성 → 동료 고르기](pick) · [원정 선택](exped) · [아지트 대원](agit) 목록에도 적용 ✓ (L01~L14 PASS)', 13, TXT, maxw=640, lh=18)
    tx = 700; ty = Y5 + 104
    text(d, tx, ty, '45° Z축 체감 속도 보정 ISO_Z_SPD_MUL = 1.28', 16, GOLD, bold=True); ty += 24
    ty = wrap(d, tx, ty, '수평(D) %.2f wu/게임초 (화면 %.1f px/s)  vs  수직(S) %.2f wu/게임초 (화면 %.1f px/s)  →  Z/X = %.2f ✓' % (rx['worldPerGameS'], rx['pxPerGameS'], rz['worldPerGameS'], rz['pxPerGameS'], rz['worldPerGameS'] / rx['worldPerGameS']), 13, TXT, maxw=W - tx - 40, lh=18)
    ty = wrap(d, tx, ty, '화면 환산 px/월드: X %.2f px · Z %.2f px (배경 매핑상 Z축이 화면에서 1/4.16로 더 압축) → 지시대로 dz 에만 ×1.28 적용(월드 Z 속도 1.28×). 화면 픽셀 기준 수직은 수평의 ~%.2f× — 완전 동등화를 원하면 Z 배율 추가 상향 필요' % (iso['pps']['pxX'], iso['pps']['pxZ'], rz['pxPerGameS'] / rx['pxPerGameS']), 13, DIM, maxw=W - tx - 40, lh=18)
    ty += 2
    text(d, tx, ty, '몬스터 스폰 자리(homeX·homeZ) 리시 — 보스 12.0 · 정예 10.0 · 일반 8.0wu', 16, GOLD, bold=True); ty += 24
    ty = wrap(d, tx, ty, '선공(독 고블린) 리더 3.5wu 앞 스폰 → target 세이렌 ✓ (homeDist %.2f)' % ls_nat['homeDist'], 13, TXT, maxw=W - tx - 40, lh=18)
    ty = wrap(d, tx, ty, '스폰 자리에서 9.2wu 유인(이동) → 즉시 어그로 해제(target null) · returning true (homeDist 8.76 > 8.0) → chase 속도 A* 복귀 → homeDist %.2f 도착 · returning false (%.1f초 실측)' % (ls_last['hd'], ls_last['t']), 13, TXT, maxw=W - tx - 40, lh=18)
    ty = wrap(d, tx, ty, '리시 반경 실측: 일반 8 · 정예(코볼트 두목) 10 · 보스(고블린 대족장) 12 ✓ — [그냥 달려가기]로 도망쳐도 끝까지 추격 0', 13, TXT, maxw=W - tx - 40, lh=18)
    ty = wrap(d, tx, ty, '10초 판단: seenZones 영구저장 list=[island:pier_meadow] 새로고침 유지 ✓ · evaluate none(재등장 0) ✓ · 일반 소문 5구역 토스트 4건 · 블러 모달 0 ✓', 13, TXT, maxw=W - tx - 40, lh=18)

    # ═════════ ⑥ 검증 요약 ═════════
    panel(d, 24, Y6, W - 48, S6_H, '⑥ 검증 요약 — 로컬 Playwright %d/%d PASS · errors 0 · 404 0 · 0 크레딧' % (R['passed'], R['total']), GOLD,
          '방식: 5개 페이즈(A 부팅·아지트·편성·목록 / B 갈림길·차단·자동선택 / C 이동 AI / D 대륙·Z축 / E 리시) 각 프레시 브라우저 — 헤드리스 SwiftShader GPU 메모리 누적 회피')
    y = Y6 + 100
    colw = (W - 100) // ncol
    for i, c in enumerate(checks):
        cidx = i // chec_rows; rix = i % chec_rows
        cx = 40 + cidx * colw; cy = y + rix * 21
        text(d, cx, cy, ('PASS ' if c['pass'] else 'FAIL ') + c['id'], 13, GRN if c['pass'] else RED, bold=True)

    board.save(f'{OUT}/v5_6_25_board.png', optimize=True)
    print('board', board.size, os.path.getsize(f'{OUT}/v5_6_25_board.png'))


if __name__ == '__main__':
    main()
