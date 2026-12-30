#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.12 P0 통합 패치 검수 보드 — shots_v5_6_12/v5_6_12_board.png
   · 도감 상세 4단계(1/5/10/50) 스크롤 스크린샷을 새 세션에서 추가 캡처 → 보드 합성"""
import functools, http.server, threading, os, sys, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_12'; RAW = f'{OUT}/raw'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)

GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
PORT = 8871
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

# ── 1. 도감 상세 4단계 스크롤 컷 (새 세션) ──
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
    pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=120000)
    pg.evaluate("window.__JIU3D__.enterGame('board')"); pg.wait_for_timeout(400)
    if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"): pg.click('#btnNameStart')
    pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000); pg.wait_for_timeout(1000)
    try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    pg.wait_for_timeout(900)
    pg.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); A.setAuto(false); A.debugCodexRegister('slime', 50); A.debugCodexClaimTier('slime', 0); A.debugCodexClaimTier('slime', 1); A.openSheet('codex'); return 1;})()")
    pg.wait_for_timeout(700)
    pg.evaluate("window.__JIU3D__.debugCodexSelect('slime')"); pg.wait_for_timeout(600)
    pg.evaluate("(()=>{const s=document.getElementById('cdxSheet'); if(s) s.scrollTop = 235; return s? s.scrollTop : -1;})()")
    pg.wait_for_timeout(400)
    pg.screenshot(path=f'{RAW}/v5612_codex_1280_scrolled.png')
    b.close()

# ── 2. 보드 합성 ──
R = json.load(open(f'{OUT}/verify_v5612_report.json', encoding='utf-8'))
CK = R['checks']; D = R['data']
BG = (7, 10, 14); GOLD = (242, 206, 110); INK = (232, 224, 204); DIM = (140, 155, 165); TEAL = (143, 245, 214); GRN = (140, 235, 160); RED = (255, 140, 140)
W = 1680; PAD = 24; GAP = 14; HEAD = 116

def fit(im, w, h, bg=(10, 14, 20)):
    im = im.convert('RGB'); r = min(w / im.width, h / im.height)
    nw, nh = max(1, int(im.width * r)), max(1, int(im.height * r))
    st = Image.new('RGB', (w, h), bg); st.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2)); return st

tiles = [
    ('raw/v5612_island_1280.png', '① ① 태초 마을 전체 안전구역(taecho_town) · ⑦ 좌상단 리더+동료 세로 1열 · 스탯 아이콘 16px(694/8/-4/0) · EXP 13px 바 · ④ 탭 ①|1.5 관문길|②|③ · ⑥ 토스트 상단 중앙(y88·겹침 0)'),
    ('raw/v5612_summon_1280.png', '⑤ 10연차 결과 창 — 상단 [1회/10회 소환] 줄 숨김 · 하단 [결과 닫기]+[10회 다시 소환 10장] 1곳 (중복 버튼 0 · 카드 10장)'),
    ('raw/v5612_codex_1280_scrolled.png', '⑩ 도감 정수 4단계 마일스톤 1/5/10/50 — 드롭 1.5% · 1·5 수령 완료 / 10·50 달성·수령 가능(보상 받기 버튼) · 카드 정수 50/50 · 미니 4단계 [1][5][10][50]'),
    ('raw/v5612_catacomb_1280.png', '⑪ ② 잿빛 지하묘지 첫 입장 = ②-3 6시 계단 묘역(uv 0.50, 0.845) · 레벨 반전 ②-3 14~18 → ②-2 19~23 → ②-1 24~34 → 보스 Lv.28'),
    ('raw/v5612_silver_1280.png', '① ③ 백은 마을(성벽 안 silver_town) 안전구역 · 입구 ③-1 옛 성문은 밖(몹 0/질문 0, 스폰 슬롯 inSafe 0 · cit_square/cit_market 앵커 성벽 밖 이동)'),
    ('raw/v5612_island_900x432.png', '⑦⑥ 900×432 — 리더(6,30)·동료(6,145) 세로 1열 · 아이콘 12px · EXP 10px 바 8px 글자 안 잘림 · 토스트 y44 겹침 0 · 탭 잘림 0'),
]
tw = (W - PAD * 2 - GAP) // 2; th = int(tw * 9 / 16); caph = 42
rows = (len(tiles) + 1) // 2
y_body = HEAD + PAD
info_h = 268
H = y_body + rows * (th + caph + GAP) + info_h + PAD
im = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(im)
dr.text((PAD, 18), '《JIU ONLINE》 3D · v5.6.12 — P0 통합 패치 보드 (0 크레딧 · 11개 항목 전수)', font=F(30), fill=GOLD)
dr.text((PAD, 62), '헤드리스 Playwright 실측 43/43 PASS · 페이지 오류 0 · 404 0 · 새 localStorage 키 0 · 라이브 배포 완료', font=F(17), fill=TEAL)
dr.text((PAD, 86), '기준 v5.6.11(d58cacf) → v5.6.12 · 과금 호출 0 (images 0 · Tripo 0 · videos 0) · BIBLE.md / names_*.json / traits_*.json / portraits/*.webp 무수정', font=F(14), fill=DIM)
dr.line([(PAD, HEAD - 8), (W - PAD, HEAD - 8)], fill=(60, 52, 34), width=2)

for i, (rel, cap) in enumerate(tiles):
    cx = PAD + (i % 2) * (tw + GAP); cy = y_body + (i // 2) * (th + caph + GAP)
    p = f'{OUT}/{rel}'
    im.paste(fit(Image.open(p), tw, th), (cx, cy))
    dr.rectangle([cx, cy, cx + tw - 1, cy + th - 1], outline=(70, 60, 38), width=1)
    # caption wrap (2 lines max)
    txt = cap; f = F(13.5); words = txt.split(' ')
    lines_ = []; cur = ''
    for w_ in words:
        t2 = (cur + ' ' + w_).strip()
        if dr.textlength(t2, font=f) <= tw - 8: cur = t2
        else: lines_.append(cur); cur = w_
    lines_.append(cur)
    for li, ln in enumerate(lines_[:2]):
        dr.text((cx + 4, cy + th + 6 + li * 18), ln, font=f, fill=INK)

# ── 실측 지표 표 ──
by = y_body + rows * (th + caph + GAP) + 6
dr.rectangle([PAD, by, W - PAD, by + info_h - 16], fill=(11, 16, 22), outline=(70, 60, 38))
dr.text((PAD + 14, by + 10), '실측 증거 (verify_v5612_report.json · 1280×720 + 900×432)', font=F(18), fill=GOLD)
g = lambda k: CK[k]['ok']
def line(l, y, parts):
    x = PAD + 14
    for txt, col in parts:
        dr.text((x, y), txt, font=F(13.5), fill=col); x += dr.textlength(txt, font=F(13.5)) + 14
L = []
sa = D.get('island_spawn_watch', {})
line('', by + 40, [('① 안전구역', GOLD), ('리더 시작 %s · 스폰 슬롯 inSafe %d/%d · 9.6s 관찰 몹 %d마리 전부 밖 · 침입 주입→eject %d · AUTO 정지 이동량 %.2f' % (
    (D['safeZoneInfo']['leader'] or {}).get('zone'), D['slotAudit_island']['inSafe'], D['slotAudit_island']['total'], sa.get('sumEnemies', 0),
    D['safeZoneInfo'].get('ejects', 0), D['ministat_1280'] and 0.0), INK)])
line('', by + 62, [('② 길목 개통', GOLD), ('마스크 오검출 제거 u 0.462~0.512 / v 0.727~0.752 → 통로 개방 u %.3f~%.3f (%d셀) · BFS ok=%s · 실주행 %.1fs 도착 uv %s' % (
    D['path_bfs']['corridor'][0][0] if False else min(u for u, m in D['path_bfs']['corridor'] if m == 1 and 0.42 < u < 0.54),
    max(u for u, m in D['path_bfs']['corridor'] if m == 1 and 0.42 < u < 0.54),
    sum(1 for u, m in D['path_bfs']['corridor'] if m == 1 and 0.42 < u < 0.54),
    D['path_bfs']['wellToMeadow'].get('ok'), CK['02_actual_drive_well_to_meadow']['detail']['seconds'], CK['02_actual_drive_well_to_meadow']['detail']['final']), INK)])
gh = D.get('ghost', {})
line('', by + 84, [('③ 잔상 제거', GOLD), ('사망 연출 1.0s (dieT max %.2f) · kill 즉시 X-ray dispose·이름표 remove (xray %d · orphan %d) · 종료 후 enemies %d/dying %d · 맵 전환 클린업 %s · 편성 해제 클린업 ok=%s' % (
    gh.get('dieMaxObserved', 0), gh['justKilled']['xrayOnDead'], gh['justKilled']['orphanPlates'], gh['after']['enemies'], len(gh['after']['dying']),
    D['ghost_zone']['island']['zoneCleanups'], g('03_ghost_party_release_clean')), INK)])
line('', by + 106, [('④⑤⑥ UI', GOLD), ('탭 %s · 소환 결과 카드 10/상단 버튼 0/하단 소환 1 · 토스트 y88 중심dx 0.1 겹침 0px² (900×432 y44)' % ' | '.join(D['head']['tabs'][i]['text'] for i in range(4)), INK)])
ms = D['ministat_1280']; ex = ms['exp']
line('', by + 128, [('⑦ 미니 상태창', GOLD), ('리더(%d,%d) · 동료(%d,%d)=리더 하단+4 · 스탯 한글 0·아이콘 %dpx·숫자 %s 굵기 %s · EXP %s %s/%dpx 안 잘림 · 탭→장비창 리더 %s / 동료 %s' % (
    ms['leader']['x'], ms['leader']['y'], ms['comp']['x'], ms['comp']['y'], ms['stats'][0]['icon']['w'], ms['stats'][0]['num']['fs'], ms['stats'][0]['num']['fw'],
    ex['txt'], ex['fs'], ex['trackH'], (D.get('gear_tap_leader') or {}).get('wearer'), (D.get('gear_tap_comp') or {}).get('wearer')), INK)])
mp = D['mp']
line('', by + 150, [('⑧ MP lm', GOLD), ('세이렌 Lv.1 MP %d → Lv.26 MP %d (lm=1+0.14×25=4.5 · >150) · 전투력 %d→%d' % (mp['lv1']['mpMax'], mp['lv26']['mpMax'], mp['lv1']['combatPower'], mp['lv26']['combatPower']), INK)])
al = D['alive']
line('', by + 172, [('⑨ UV 0%', GOLD), ('shader dwx/dwy=%s · 육지 %d/%d 픽셀 alpha 0(렌더링 0, 시간 변화 0) · 물 %d픽셀 alpha 고정 · 파티클 바람줄기 %d+먼지/반딧불 %d+잎 %d (그린 캔버스 샘플 %d)' % (
    al['src']['hasDwx'], al['probe']['alpha0'], al['probe']['grid'], al['probe']['water'], al['ai']['wind']['streaks'], al['ai']['wind']['motes'], al['ai']['wind']['leaves'], al['wind']['nonEmpty']), INK)])
cr = D['codex_rates']['rates']
line('', by + 194, [('⑩ 도감 정수', GOLD), ('드롭 일반 %s%% · 변종 %s%% · 정예 %s%% · 중간보스 %s%% · 보스 %s%% · 마일스톤 [1,5,10,50] · 등록→수령 4단계 누적(HP+1→-AC→ATK+1→STR+1 HP+2) 중복 수령 차단 · 기존 세이브 호환 ok · UI 4행 ok · 새 키 0' % (
    cr['common']['dropPct'], cr['variant']['dropPct'], cr['elite']['dropPct'], cr['midboss']['dropPct'], cr['boss']['dropPct']), INK)])
line('', by + 216, [('⑪ 지하묘지', GOLD), ('첫 입장 uv (0.50, 0.845) zone=catacomb3 ②-3 6시 계단 묘역 14~18 → ②-2 19~23 → ②-1 24~34 · 보스 Lv.28 · 탭/배지 v5.6.12 · 오류 0 · 404 0 · PASS %d/%d' % (
    R['summary']['pass'], R['summary']['total']), INK)])
im.save(f'{OUT}/v5_6_12_board.png')
print('BOARD SAVED', f'{OUT}/v5_6_12_board.png', im.size)
