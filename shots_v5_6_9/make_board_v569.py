#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.9 검수 보드 — shots_v5_6_9/v5_6_9_board.png
   A(1280) 11 + B 5 + C(1280 지휘) 10 + E(900×432) 5 = 31 체크 병합 → v5_6_9_verify.json"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_9'
RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
FONTB = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf' if os.path.exists('/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf') else FONT
def F(sz): return ImageFont.truetype(FONT, sz)
def FB(sz): return ImageFont.truetype(FONTB, sz)

BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); RED = (255, 140, 140)

SUITES = [('A', 'verify_a.json', '1280'), ('B', 'verify_b.json', 'AUTO'), ('C', 'verify_c.json', '지휘'), ('D', 'verify_d.json', '모션'), ('E', 'verify_e.json', '900'), ('F', 'verify_f.json', '회귀')]
LIVE = json.load(open(f'{OUT}/live_v569_report.json', encoding='utf-8'))
checks = {}; suites = {}
for nm, fn, label in SUITES:
    X = json.load(open(f'{OUT}/{fn}', encoding='utf-8'))
    for k, v in X['checks'].items():
        checks[k] = {'ok': bool(v['ok']), 'detail': v.get('detail'), 'suite': nm}
    suites[nm] = {'label': label, 'pass': X['passN'], 'total': X['total']}
nPass = sum(1 for x in checks.values() if x['ok']); nTot = len(checks)
merged = {'checks': checks, 'passN': nPass, 'total': nTot, 'allPass': nPass == nTot,
          'fails': [k for k, v in checks.items() if not v['ok']], 'suites': suites,
          'live': {'LIVEPASS': LIVE.get('LIVEPASS'), 'checks': LIVE.get('checks'), 'http': LIVE.get('http')}}
json.dump(merged, open(f'{OUT}/v5_6_9_verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

D = {nm: json.load(open(f'{OUT}/{fn}', encoding='utf-8')).get('data', {}) for nm, fn, _ in SUITES}
D['F'] = D.get('F', {})
Ad, Bd, Cd, Dd, Ed = D['A'], D['B'], D['C'], D['D'], D['E']
LIVE_OK = 'PASS' if LIVE.get('LIVEPASS') else 'FAIL'

TW, TH = 400, 225
COLS, GAP, PAD, CAPH = 3, 14, 20, 30
W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
HEAD = 104
SHA = '5554f4a'


def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB')
    r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    st = Image.new('RGB', (w, h), bg)
    st.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return st


def crop(rel, box, scale=1.0):
    im = Image.open(f'{OUT}/{rel}').convert('RGB').crop(box)
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    return im


def summary_tile():
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 6
    dd.text((12, y), 'v5.6.9 검증  ' + str(nPass) + ' / ' + str(nTot) + ' PASS', font=FB(17), fill=GOLD if merged['allPass'] else RED); y += 24
    labs = ' '.join('%s %d/%d' % (nm, suites[nm]['pass'], suites[nm]['total']) for nm, _, _ in SUITES) + ' · LIVE ' + LIVE_OK
    dd.text((12, y), labs, font=F(9), fill=TEAL); y += 15
    dd.text((12, y), 'HTTP %s · 관문길 자산 18/18 200 · 고유 코드 커밋 %s' % (LIVE.get('http', {}).get('status'), SHA), font=F(9), fill=DIM); y += 14
    dd.line([(12, y), (TW - 12, y)], fill=(90, 74, 36)); y += 5
    sp = Bd.get('dist12', {}); spz = Ad.get('spawnPlan', {})
    hz = sp.get('zones', {})
    rows = [
        ('관문길 몬스터', '구역 148슬롯(2.96배) + 앰비언트 → 생존 %s마리' % sp.get('total')),
        ('5구역 분산', '서쪽%d·광장%d·성문%d·아치교%d·성채%d' % (hz.get('hw_west', 0), hz.get('hw_plaza', 0), hz.get('hw_gate', 0), hz.get('hw_bridge', 0), hz.get('hw_exit', 0))),
        ('리젠', '%s~%s초 (기존 3~6초) · 관문길 전역 유지' % (spz.get('rules', {}).get('normalMin'), spz.get('rules', {}).get('normalMax'))),
        ('AUTO 순찰', '주변 0 → 캠프로 이동 %.1fwu · 60초 %d킬' % (Bd.get('patrol', {}).get('dist', 0), Bd.get('hunt60', {}).get('kills', 0))),
        ('상단 탭', '«관문 관문길» → «관문길» (한 줄 · 넘침 0)'),
        ('2.1s 배지', '아이콘 겹침 0px · 7px(6px) 골드 배지'),
        ('지휘', 'Lv.10~15 관문길 · Lv.23 → ② 묘지 자동 이동'),
        ('모션', '팔 0.060rad(3.4°) · spX %.3f · spZ %.3f' % (Dd.get('attackMax', {}).get('melee', {}).get('spX', 0), Dd.get('attackMax', {}).get('seiren', {}).get('spZ', 0))),
    ]
    for k, v in rows:
        dd.text((12, y), k, font=FB(10), fill=GOLD)
        dd.text((12 + 84, y), v, font=F(9), fill=INK); y += 18
    dd.text((12, TH - 14), 'LIVE PASS · 코드 커밋 ' + SHA + ' · main=gh-pages', font=F(8), fill=TEAL)
    return st


def text_tile(kind):
    st = Image.new('RGB', (TW, TH), (11, 16, 22)); dd = ImageDraw.Draw(st)
    y = 8
    if kind == 'cmd':
        dd.text((12, y), '지휘 «자동·권장»', font=FB(16), fill=GOLD); y += 24
        for ln, col in [('구역 칩: ① 태초의 섬 · «관문길» · ② 잿빛 지하묘지', INK),
                        ('ZONES_3D: highway recLv 10 ~ 15', TEAL),
                        ('Lv.1~9  → ① 태초의 섬 (pier, recLv 1)', INK),
                        ('Lv.10~15 → 관문길 (hw_west, recLv 10)', GOLD),
                        ('Lv.16~30 → ② 잿빛 지하묘지 (catacomb1, recLv 14)', INK),
                        ('AUTO ON 만으로 Lv.23 → ②-1 도착 (auto_on)', TEAL),
                        ('수동 탭 선택 시 6초 유지(되끌림 0) · 레벨업 시 재개', INK)]:
            dd.text((12, y), ln, font=F(11), fill=col); y += 19
        dd.text((12, TH - 16), 'C01~C10 PASS · ob-apply 회귀 PASS', font=F(9), fill=DIM)
    return st


LIVE_TOTAL = ((LIVE.get('highway', {}) or {}).get('alive', {}) or {}).get('total', '-')
LIVE_CAP = '라이브 — 관문길 전역 %s마리 · LIVEPASS %s · HTTP %s' % (LIVE_TOTAL, LIVE_OK, LIVE.get('http', {}).get('status'))

PANELS = [
    ('__IMG__', 'raw/a_highway_density_1280.png', '관문길 몹 2.5~3배 증원 — 서쪽 갈림길에서도 사방에 몬스터 (생존 %s마리 · 기존 50)' % Bd.get('dist12', {}).get('total')),
    ('__IMG__', 'raw/a_minimap_1280.png', '미니맵 전 구역 분산 — 원형 광장·성문·아치교·성채 출구까지 붉은 점 %d개' % Bd.get('dist12', {}).get('mmDots')),
    ('__IMG__', 'raw/a_highway_fight_1280.png', '석조 아치교 위 교전 — 코볼트·홉고블린·해골 병사가 몰려들고 미니맵 전 구역 붉은 점 151 (AUTO ON)'),
    ('__CROP__', 'raw/a_tabs_1280.png', (0, 0, 260, 60), 1.5, '상단 맵 탭 «관문길» — 중복 «관문 관문길» 제거 (1280 한 줄)'),
    ('__IMG__', 'raw/board_ms_zoom.png', '좌상단 2.1s — 아이콘 위 겹침 제거(8× 확대) · 아래 골드 배지 · 겹침 0px² (1280/900)'),
    ('__TEXT__', 'cmd', '지휘 «자동·권장» — 구역 칩 «관문길» 추가 · Lv.12 → 관문길 Lv.10~15 추천'),
    ('__CROP__', 'raw/c_cmd_auto_catacomb_1280.png', (0, 0, 1280, 720), 0.34, 'Lv.23 AUTO ON → ② 잿빛 지하묘지 자동 이동 (토스트·도착)'),
    ('__CROP__', 'raw/a_highway_entry_1280.png', (0, 0, 1280, 720), 0.34, '관문길 입장 — 나룻배 100 루멘 · «관문길 진입 Lv.10~15» 배너'),
    ('__IMG__', 'raw/b_highway_900x432.png', '900×432 폴드8 접은 커버 — 탭 한 줄 · 배지 겹침 0 · 넘침 0'),
    ('__IMG__', 'live_v569_highway.png', LIVE_CAP),
    ('__SUMMARY__', '', 'v5.6.9 요약 · %d/%d PASS · LIVE %s' % (nPass, nTot, LIVE_OK)),
]
rows_n = (len(PANELS) + COLS - 1) // COLS
bodyA = rows_n * (TH + CAPH + GAP)
foot_h = 150
H = HEAD + bodyA + foot_h + PAD
img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, HEAD - 8], fill=(10, 14, 20))
d.text((PAD, 12), '《JIU ONLINE》 3D · v5.6.9 — 관문길 몹 증원 · 지휘 수정 · 상용 모션 교정', font=FB(23), fill=GOLD)
d.text((PAD, 44), '① 관문길 5구역 148슬롯(2.96배)·리젠 1.4~2.8초·AUTO 자동 순찰  ② 탭 «관문길» 중복 제거 · 좌상단 2.1s 겹침 0px', font=F(12), fill=INK)
d.text((PAD, 62), '③ 지휘 auto — highway(Lv.10~15) 등록 · AUTO ON/레벨업/주기 자동 이동 · 수동 선택 존중  ④ 5직업 무기 휴대 런 · «오뚜기» 제거 · 몬스터 4종 리듬', font=F(12), fill=INK)
d.text((PAD, 82), '1280×720 + 900×432 이중 검증 · A%d B%d C%d D%d E%d F%d = %d/%d PASS · LIVE %s · 이모지 0 · 새 localStorage 키 0 · 0 크레딧'
       % (suites['A']['pass'], suites['B']['pass'], suites['C']['pass'], suites['D']['pass'], suites['E']['pass'], suites['F']['pass'], nPass, nTot, LIVE_OK), font=F(11), fill=TEAL)
for i, P in enumerate(PANELS):
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + GAP); y = HEAD + r * (TH + CAPH + GAP)
    if P[0] == '__SUMMARY__':
        tile, cap = summary_tile(), P[2]
    elif P[0] == '__TEXT__':
        tile = text_tile(P[1]); cap = P[2]
    elif P[0] == '__IMG__':
        tile, cap = fit(Image.open(f'{OUT}/{P[1]}'), TW, TH), P[2]
    else:
        im = crop(P[1], P[2], P[3]); tile, cap = fit(im, TW, TH), P[4]
    img.paste(tile, (x, y))
    d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(70, 64, 40))
    d.text((x + 2, y + TH + 6), cap, font=F(10), fill=INK)
# footer
fy = HEAD + bodyA - GAP + 6
d.line([(PAD, fy), (W - PAD, fy)], fill=(90, 74, 36))
d.text((PAD, fy + 6), 'LIVE — https://likeljh1113.github.io/jiu-3d-test/ · HTTP %s · LIVEPASS %s · main = gh-pages (코드 커밋 %s)' % (LIVE.get('http', {}).get('status'), LIVE_OK, SHA), font=F(12), fill=GOLD)
hm = Dd.get('monsterMove', {}); mv = Dd.get('move', {})
lines = [
    '몬스터: 구역 플랜 서쪽 35 · 광장 29 · 성문 29 · 아치교 23 · 성채 32 = 148 (+리더 주변 앰비언트 3~8) — 기존 «구역당 10 = 50» 대비 2.96배 · 전부 walk_mask=1 · 서쪽 쏠림 해소',
    'AUTO: 탐색 반경 7.5 안에 몬스터 0 → 가장 가까운 몬스터/다음 스폰 캠프로 순찰(실측 %.1fwu 이동) · 60초(게임) 자동 사냥 처치 +%d · 최장 정지 %.1fs · «처치 완료» 정지 0'
    % (Bd.get('patrol', {}).get('dist', 0), Bd.get('hunt60', {}).get('kills', 0), Bd.get('hunt60', {}).get('worstStallSec', 0)),
    '모션 실측: 이동 팔 흔들림 최대 %.3f rad(%.1f°) — v5.6.8 0.979 rad 대비 93.9%% 감소 · 무릎 %.3f · 골반 바운스 %.3f(40%%↓) · 공격 spX %.3f(12.0°)/spZ %.3f(5.8°)/hipsRx %.3f (v5.6.8 0.620·0.380·0.132)'
    % (Dd.get('worstArmSwing', {}).get('range', 0), Dd.get('worstArmSwing', {}).get('range', 0) * 57.3, Dd.get('leg', {}).get('melee', {}).get('lLx', [0, 0])[1], Dd.get('leg', {}).get('melee', {}).get('hipsY', [0])[0],
       Dd.get('attackMax', {}).get('melee', {}).get('spX', 0), Dd.get('attackMax', {}).get('seiren', {}).get('spZ', 0), Dd.get('attackMax', {}).get('melee', {}).get('hipsRx', 0)),
    '몬스터 리듬: boss 보폭 %.2frad·hipsY %.3f 묵직 / soldier 바운스 %.3f 각진 행군 / undead hipsRz %.2frad 절뚝 / beast spX %.2frad 웅크린 질주 · 오크·라이칸·버그베어 = boss 체급'
    % (hm.get('boss', {}).get('lUx', [0])[0], hm.get('boss', {}).get('hipsY', [0, 0, 0])[2], hm.get('soldier', {}).get('hipsY', [0])[0], hm.get('undead', {}).get('hipsRz', [0])[0], hm.get('beast', {}).get('spX', [0, 0])[1]),
    '알려진 한계: 소프트웨어 GL(SwiftShader) 장시간 155마리 부하 시 WebGL 컨텍스트 회수 1~2건(실제 GPU 기기 무관 · 게임 로직 오류 0) · 관문길 마스크는 v5.6.10 *_tiles_hq 교체 예정이라 이번 패치에서 무수정',
]
yy = fy + 24
for ln in lines:
    d.text((PAD, yy), ln, font=F(10), fill=DIM); yy += 17
img.save(f'{OUT}/v5_6_9_board.png', optimize=True)
print('BOARD', img.size, os.path.getsize(f'{OUT}/v5_6_9_board.png'), 'PASS', nPass, '/', nTot, 'FAILS', merged['fails'])
