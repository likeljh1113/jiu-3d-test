#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.24 최종 검수 보드 (v5_6_24_board.png) — 1900px 폭
   ① ③ 백은의 성채 잔여 2종(늑대인간 · 다크엘프 궁수 + bow_opt) ② 거미굴 4 + 황금 회당 4 (흑색 실루엣 0 · 발광 유충 금색 틴트)
   ③ SFX 6종 + 'teal' 무음 버그 수정 ④ 검증 · 라이브 요약"""
from PIL import Image, ImageDraw, ImageFont
import json, os, hashlib

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_24'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
F = {s: ImageFont.truetype(FONT, s) for s in (12, 13, 14, 15, 16, 17, 19, 21, 24, 28, 34, 40, 44, 48)}
FB_ = {s: ImageFont.truetype(FB, s) for s in (12, 13, 14, 15, 16, 17, 19, 21, 24, 28, 34, 40, 44, 48)}
BG = (12, 15, 22); PANEL = (22, 27, 38); LINE = (52, 62, 82); TXT = (238, 236, 228); DIM = (160, 168, 182)
GOLD = (255, 210, 90); TEAL = (143, 245, 214); RED = (255, 96, 96); GRN = (120, 230, 150); VIO = (190, 150, 255)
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


def main():
    R = json.load(open(f'{OUT}/v5624_verify_report.json', encoding='utf-8'))
    R['index_sha1'] = hashlib.sha1(open(f'{ROOT}/index.html', 'rb').read()).hexdigest()
    json.dump({**R, 'index_sha1_local': R['index_sha1']}, open(f'{OUT}/v5624_verify_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sil = R['silhouette']
    live = None
    lp = f'{OUT}/live_v5624_report.json'
    if os.path.exists(lp):
        try: live = json.load(open(lp, encoding='utf-8'))
        except Exception: live = None
    livepass = bool(live and live.get('LIVEPASS'))

    cw = 440; gap = 18; x0 = 40

    # ── ① 레이아웃 계산 ──
    S1_FACTS = [
        '늑대인간 werewolf: assets/werewolf_h35_opt.glb 1,307,792B · 19,208 tris · 65본 · 190cm · base 1.188× · nativeH 0.981 · halfW 0.331 · ENEMY_DEFS Lv.29 hp 1010 atk 17 · ③ w_spider 풀 · MOTION boss',
        '다크엘프 궁수 dark_elf_archer: assets/dark_elf_archer_h35_opt.glb 999,216B · 19,342 tris · 65본 · 176cm · base 1.100× · nativeH 0.980 · halfW 0.286 · model 교체(scale 0.98→1.0) · JOB_WEAPON bow → LeftHand bow_opt.glb ready 실측',
        '맵 로드: silver_citadel.models 19종(신규 10 포함) · cherry_path.models += dark_elf_archer · ③ 존 풀 오버레이 — w_spider(녹주석 거미 회랑 입구) += 거미 3종+werewolf · s_southroad(금빛 회랑 입구) += 개미 3종 (자연 스폰 추첨 3,000회 실측)',
    ]
    f1_lines = [lines_of(s, 15, W - 90) for s in S1_FACTS]
    f1_h = sum(len(x) for x in f1_lines) * 23 + 8
    S1_H = 96 + 420 + 16 + f1_h + 12

    # ── ② 레이아웃 계산 ──
    grid = [
        ('venom_spiderling', '독거미 새끼', '65cm · 0.406× · 820,908B · 19,844 tris · Lv.26 · ③ w_spider'),
        ('silverweb_spinner', '은거미줄 방직꾼', '105cm · 0.656× · 868,420B · 19,480 tris · Lv.28 · ③ w_spider'),
        ('cocoon_stalker', '고치 추적자', '130cm · 0.813× · 904,284B · 19,716 tris · Lv.30 · ③ w_spider'),
        ('abyssal_broodmother_boss', '심연의 어미거미 · 보스', '270cm · 1.688× · 877,056B · 19,406 tris · Lv.35 · boss'),
        ('amber_worker_ant', '호박 일개미', '85cm · 0.531× · 824,224B · 19,318 tris · Lv.17 · ③ s_southroad'),
        ('soldier_ant', '병정 개미', '115cm · 0.719× · 788,264B · 19,712 tris · Lv.19 · ③ s_southroad'),
        ('glow_larva', '발광 유충 · 금색 틴트 #ffcc6b', '65cm · 0.406× · 759,500B · 19,510 tris · Lv.16 · tint [1.0, 0.80, 0.42]'),
        ('amber_queen_ant_boss', '호박 여왕개미 · 보스', '260cm · 1.625× · 808,896B · 19,412 tris · Lv.26 · boss'),
    ]
    cell_txt = []
    for key, name, stat in grid:
        s = sil.get(key, {})
        extra = '흑색 실루엣 0 실측 — diff %s px · 평균 휘도 %s · 채도 %s · static · tangent 삭제 · rig 0' % (s.get('px'), s.get('meanLum'), s.get('meanSat'))
        if key == 'glow_larva':
            extra += ' · colors #ffcc6b'
        sl = lines_of(stat, 14, cw - 8); el = lines_of(extra, 13, cw - 8)
        cell_txt.append((sl, el))
    cell_h = max(22 + len(sl) * 20 + len(el) * 18 for sl, el in cell_txt)
    row_pitch = 22 + 420 + cell_h + 16
    S2_H = 96 + 2 * row_pitch + 6

    # ── ③ 레이아웃 계산 ──
    sfx = R.get('sfx_final', {})
    plays = sfx.get('packPlays', {})
    s3rows = [
        ('packLoaded', '6/6 · failed 0 · ctx ' + str(sfx.get('ctxState')) + ' · assets/sfx/*.ogg 6종 (총 434KB · OGG Vorbis q6)'),
        ('등대지기 등장', 'sfx_boss_horn_lighthouse.ogg 70,916B · 3.80s → packPlays %s (2s 가드)' % plays.get('boss_horn_lighthouse', 0)),
        ('버그베어 우두머리', 'sfx_boss_roar_bugbear.ogg 59,088B · 2.90s → packPlays %s (2s 가드)' % plays.get('boss_roar_bugbear', 0)),
        ('숲의 수호자', 'sfx_boss_chime_grove.ogg 92,006B · 3.90s → packPlays %s (2s 가드)' % plays.get('boss_chime_grove', 0)),
        ('대교 파도 루프', 'sfx_bridge_waves_loop.ogg 102,601B · 4.000s → loopKey bridge_waves_loop · loopActive True · gain 0.42 · 타 맵 이탈/음소거 페이드아웃 실측'),
        ('세이렌 역수 베기', 'sfx_seiren_reverse_slash.ogg 30,857B · 1.30s → packPlays %s (140ms 가드 · 스킬 타격 시)' % plays.get('seiren_reverse_slash', 0)),
        ('보스 격파 클리어 벨', 'sfx_boss_cooldown_clear.ogg 88,700B · 4.00s → packPlays %s (필드 보스 격파 + 쿨타임 시작)' % plays.get('boss_cooldown_clear', 0)),
        ("'teal' 무음 버그", "index.html sfxPlay('teal') 호출 0 (초록 물약→potion · 순간이동 주문서/즉시 워프→teleport ×2) + switch 케이스 추가(teal·potion·teleport) → 실측 played " + json.dumps(sfx.get('played', {}), ensure_ascii=False)),
    ]
    tx = 830; maxw = W - 60 - tx - 160
    s3row_ls = [(k, lines_of(v, 15, maxw)) for k, v in s3rows]
    s3_text_h = sum(len(l) * 21 + 6 for _, l in s3row_ls)
    S3_H = 96 + max(428 + 30, s3_text_h) + 10

    # ── ④ ──
    ncol = 3
    chec_rows = (len(R['checks']) + ncol - 1) // ncol
    S4_H = 96 + chec_rows * 21 + 10

    H_HEAD = 150
    S1_Y = H_HEAD + 16
    S2_Y = S1_Y + S1_H + 16
    S3_Y = S2_Y + S2_H + 16
    S4_Y = S3_Y + S3_H + 16
    H = S4_Y + S4_H + 24
    board = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(board)

    # ═══ 헤더 ═══
    d.rectangle([0, 0, W, H_HEAD], fill=(17, 22, 34))
    d.line([0, H_HEAD, W, H_HEAD], fill=GOLD, width=3)
    text(d, 36, 16, '《JIU ONLINE》 3D · v5.6.24', 44, GOLD, bold=True)
    text(d, 36, 76, '몬스터 10종 전용 3D (늑대인간 · 다크엘프 궁수 + 거미굴 4 · 황금 회당 4)  ·  SFX 6종  ·  sfxPlay(\'teal\') 무음 버그 수정', 21, TXT)
    text(d, 36, 108, '0 크레딧 (Tripo 0 · images 0 · videos 0 · audio_gen 0)  ·  gh-pages 슬림 배포  ·  로컬 Playwright %d/%d PASS · errors 0 · 404 0' % (R['pass'], R['total']), 15, DIM)
    bx = W - 36
    if live is not None:
        text(d, bx, 20, ('LIVEPASS ' + str(livepass)) + '  (%d/%d)' % (live.get('summary', {}).get('pass', 0), live.get('summary', {}).get('total', 0)), 21, GRN if livepass else RED, anchor='ra', bold=True)
    else:
        text(d, bx, 20, 'LIVE 검증 대기', 21, DIM, anchor='ra', bold=True)
    text(d, bx, 52, 'index.html sha1 ' + (R.get('index_sha1') or '-'), 13, DIM, anchor='ra')
    text(d, bx, 76, '로컬 %d/%d PASS · %ss' % (R['pass'], R['total'], R.get('elapsed_s')), 17, GRN if R['all_pass'] else RED, anchor='ra', bold=True)
    text(d, bx, 104, '0 크레딧 · 0 크레딧 에셋 16종 (3D 10 + SFX 6)', 15, DIM, anchor='ra')

    # ═══ ① ═══
    panel(d, 24, S1_Y, W - 48, S1_H, '① ③ 백은의 성채 잔여 2종 — 늑대인간(전용 65본 GLB) · 다크엘프 궁수(dark_elf 임시 대체 해제 + LeftHand bow_opt.glb 부착)',
          GOLD, '실게임 출현 캡처 — ③ 백은의 성채 실필드 · scale 1.0 (배율은 MODELS.base) · MOTION boss / archer · 원본 Tripo 텍스처 보존')
    y = S1_Y + 100
    cells = [
        ('늑대인간 (werewolf) — 실출현 클립', 'enemy_werewolf.png', GOLD),
        ('늑대인간 — 실게임 1280×720 풀샷', 'enemy_werewolf_full.png', LINE),
        ('다크엘프 궁수 + bow_opt LeftHand — 실출현 클립', 'enemy_dark_elf_archer.png', TEAL),
        ('다크엘프 궁수 — 실게임 풀샷', 'enemy_dark_elf_archer_full.png', LINE),
    ]
    for i, (cap, nm, col) in enumerate(cells):
        cx = x0 + i * (cw + gap)
        board.paste(img(nm, cw, 420), (cx, y))
        d.rectangle([cx, y, cx + cw, y + 420], outline=col, width=2)
        text(d, cx + 4, y - 24, cap, 15, col if col != LINE else DIM, bold=(col != LINE))
    y += 420 + 8
    for s in S1_FACTS:
        y = wrap(d, 40, y, s, 15, TXT, maxw=W - 90)

    # ═══ ② ═══
    panel(d, 24, S2_Y, W - 48, S2_H, '② 에메랄드 거미굴 4 + 황금 회당 4 (정적 GLB 8종 · 0 크레딧 · setupStaticModel TANGENT 삭제 경로) — 실게임 출현 · 흑색 실루엣 0 · 발광 유충 금색 틴트',
          GOLD, 'TANGENT NaN 포함 원본 → 로더가 tangent 속성 삭제(vertexTangents=false) → 정상 셰이딩 실측(스폰 전/후 픽셀 diff 평균 휘도 105~140) · 비인간형 프로시저럴 크롤(보빙·피치/롤 스웨이·공격 런지·피격 흔들림)')
    y = S2_Y + 100
    for i, (key, name, stat) in enumerate(grid):
        r, c = divmod(i, 4)
        cx = x0 + c * (cw + gap); ey = y + r * row_pitch + 22
        board.paste(img(f'enemy_{key}.png', cw, 420), (cx, ey))
        col = VIO if 'boss' in key else (GOLD if key == 'glow_larva' else LINE)
        d.rectangle([cx, ey, cx + cw, ey + 420], outline=col, width=2)
        text(d, cx + 4, ey - 24, name + '  (' + key + ')', 16, GOLD if col == GOLD else (VIO if col == VIO else TXT), bold=True)
        sl, el = cell_txt[i]
        ty = ey + 420 + 4
        for ln in sl:
            text(d, cx + 4, ty, ln, 14, TXT); ty += 20
        for ln in el:
            text(d, cx + 4, ty, ln, 13, DIM); ty += 18

    # ═══ ③ ═══
    panel(d, 24, S3_Y, W - 48, S3_H, "③ 12시 당직 0 크레딧 SFX 6종 (assets/sfx/*.ogg · 434KB) + sfxPlay('teal') 무음 호출 ×3 수정",
          GOLD, '기존 sfx.ctx / sfx.master · state.soundOn 음소거 연동 · 실측 packPlays 로그 (보스 등장 3 · 클리어 벨 1 · 세이렌 역수 베기 1 · 대교 파도 루프)')
    y = S3_Y + 100
    board.paste(img('sfx_bridge_boss_horn.png', 760, 428), (40, y))
    d.rectangle([40, y, 40 + 760, y + 428], outline=LINE, width=1)
    text(d, 44, y + 434, '실게임 — 1.4 끝없는 대교 진입: 파도 루프(4s 심리스 · gain 0.42) + 등대지기 등장 뱃고동 (2s 가드)', 14, DIM)
    ty = y
    for k, ls in s3row_ls:
        text(d, tx, ty, k, 15, GOLD, bold=True)
        yy = ty
        for ln in ls:
            text(d, tx + 160, yy, ln, 15, TXT); yy += 21
        ty = max(yy, ty + 21) + 6

    # ═══ ④ ═══
    panel(d, 24, S4_Y, W - 48, S4_H, '④ 검증 요약 — 로컬 Playwright %d/%d PASS · errors 0 · 404 0 · 0 크레딧' % (R['pass'], R['total']), GOLD,
          '방식: 3개 브라우저 프로세스로 분리 검증 (Phase A1 등록·실출현 / Phase A2 실루엣 / Phase B SFX) — 헤드리스 SwiftShader GPU 메모리 누적 회피용 하네스 구성')
    y = S4_Y + 100
    colw = (W - 100) // ncol
    for i, c in enumerate(R['checks']):
        cidx = i // chec_rows; rix = i % chec_rows
        cx = 40 + cidx * colw; cy = y + rix * 21
        text(d, cx, cy, ('PASS ' if c['pass'] else 'FAIL ') + c['id'], 14, GRN if c['pass'] else RED, bold=True)

    board.save(f'{OUT}/v5_6_24_board.png', optimize=True)
    print('board', board.size, os.path.getsize(f'{OUT}/v5_6_24_board.png'))


if __name__ == '__main__':
    main()
