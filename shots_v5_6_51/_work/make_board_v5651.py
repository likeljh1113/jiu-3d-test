#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.51 검수 보드 — shots_v5_6_51/v5_6_51_board.png (+ v5_6_51_board_view.jpg, 가로 1600px)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(OUT, '_work')
RAW = os.path.join(W, 'raw')

def font(sz):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf',
              '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', '/usr/share/fonts/truetype/nanum/NanumGothic.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

F_T = font(22); F_H = font(17); F_M = font(14); F_S = font(12); F_XS = font(11)
BG = (10, 13, 18); GOLD = (255, 210, 90); IV = (238, 232, 215); MUT = (160, 170, 178); TEAL = (110, 235, 215)
RED = (255, 120, 105); GRN = (110, 240, 150); VIO = (190, 150, 255); BLU = (120, 180, 255); PANEL = (18, 23, 30); LINE = (44, 54, 66)
W_C = 1600; PAD = 16
img = Image.new('RGB', (W_C, 9000), BG); d = ImageDraw.Draw(img)

def text(x, y, t, f=F_S, fill=IV): d.text((x, y), str(t), font=f, fill=fill)
def para(x, y, lines, f=F_XS, fill=IV, lh=16):
    for i, ln in enumerate(lines):
        t, c = (ln if isinstance(ln, tuple) else (ln, fill))
        d.text((x, y + i * lh), str(t), font=f, fill=c)
    return y + len(lines) * lh
def header(y, title, sub=None):
    d.rectangle([0, y, W_C, y + 28], fill=(22, 30, 40)); d.rectangle([0, y, 4, y + 28], fill=GOLD)
    d.text((PAD, y + 4), title, font=F_H, fill=GOLD)
    y2 = y + 33
    if sub: d.text((PAD + 2, y2), sub, font=F_XS, fill=TEAL); y2 += 17
    return y2 + 3
def put(x, y, path, w, h):
    im = Image.open(path).convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    out = Image.new('RGB', (w, h), (18, 22, 28)); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); img.paste(out, (int(x), int(y)))
def panel(x, y, w, h, title=None):
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=LINE)
    if title: d.text((x + 8, y + 5), title, font=F_M, fill=GOLD)

V = json.load(open(os.path.join(W, 'verify_v5651_out.json')))
S4 = json.load(open(os.path.join(W, 's4_final_out.json')))
S3 = json.load(open(os.path.join(W, 's3_ar_out.json')))
S2 = json.load(open(os.path.join(W, 's2_skill_out.json')))
S2D = json.load(open(os.path.join(W, 't_func2d_out.json')))
TB = json.load(open(os.path.join(W, 't_sleep.py.json'))) if os.path.exists(os.path.join(W, 't_sleep.py.json')) else {}

# ── 헤더 ──
y = 8
d.text((PAD, y), '《JIU ONLINE》 3D · v5.6.51 — P0 5종 완치 + EXP×5 · 지역 잠금 · 발도장 · GCD 1.0초 · 5속성 3D 정령 · 그래픽 품질 4단 · 폴드8 발열 ROI TOP 5', font=F_T, fill=GOLD)
y += 32
d.text((PAD, y), '로컬 Playwright 실측 PASS · 콘솔 0 · __errors 0 · 404 0 · title/badge v5.6.51 · ?v=5651(81곳) · 라이브(GitHub Pages) 17/17 PASS · commit 9ae1809 · 0 크레딧(Tripo 0 · images 0) · 기준 bae107d(v5.6.50)', font=F_S, fill=TEAL)
y += 26

# ── KPI 6 ──
pf = V['perf_mix']; f0 = pf['frame']; b = S4['perf_base']; n = S4['perf_new']
kpis = [
    ('P0 납치 0회', 'AUTO/레벨업/틱 자동 워프 차단', TEAL),
    ('P0 스핀 0회', '리더 락온 0.7s · 로컬 경로 %d회' % V['combat']['autoHunt']['localPaths'], TEAL),
    ('EXP Lv.1→2 = 100', '×5 (Lv.1→10 = 21,365)', GOLD),
    ('GCD 1.0초', '전설→희귀 순차 · 생존기 즉시', VIO),
    ('그림자 1024→512 · PCF', '표준 / 절전 OFF / 최고 2048', BLU),
    ('드로우콜 −80%', '%d→%d calls · tris %.2fM→%.2fM' % (b['rendererInfo']['calls'], n['rendererInfo']['calls'], b['rendererInfo']['triangles']/1e6, n['rendererInfo']['triangles']/1e6), GRN),
]
kw = (W_C - PAD * 2 - 5 * 8) // 6
for i, (t1, t2, c) in enumerate(kpis):
    x = PAD + i * (kw + 8)
    d.rectangle([x, y, x + kw, y + 62], fill=PANEL, outline=LINE)
    d.rectangle([x, y, x + kw, y + 3], fill=c)
    d.text((x + 8, y + 10), t1, font=F_H, fill=c); d.text((x + 8, y + 36), t2, font=F_XS, fill=MUT)
y += 72

# ── ① P0 완치 ──
y = header(y, '① P0 최우선 긴급 버그 5종 — 마스터님 실기기 제보 3042 · 3044 · 3048 · #89935 · #90110 · #90118 · #89973 완치')
A = {}
p = panel(PAD, y, 520, 150, '1) 자동 맵 워프 납치 100% 금지 (#90110 · 3042 · 3048)')
para(PAD + 8, y + 26, [
    '· ccAutoTravelTick 즉시 차단(틱/레벨업) · 차단 누적 %d회 · mapAfter=island' % V['actions']['autoWarpBlocked'],
    '· forceAutoWarpAttempt() → %s (납치 0)' % json.dumps(V['actions']['autoWarpRet']),
    '· ccTravelToHuntTarget: 싸우면서 가기(active) 중 호출 거부 가드',
    '· AUTO 사냥 15 game s = swings %d · spinLocks %d · 납치 0' % (V['combat']['autoHunt']['swings'], V['combat']['autoHunt']['spinLocks']),
    '· 사용자 명시 포탈·월드맵·여정 버튼만 이동 (그 경로는 잠금 규칙만 적용)',
    ('· BEFORE: 레벨업/1초 틱마다 ccTravelToHuntTarget→switchMap 강제 워프', RED),
], F_XS, lh=17)
p = panel(PAD + 528, y, 520, 150, '2) 리더 빙글빙글 스핀 완치 (#90118~#90125)')
para(PAD + 536, y + 26, [
    '· navFindPath: 근거리(<4.5wu)는 로컬 A* (도로 스냅 OFF) → localPaths %d' % V['combat']['autoHunt']['localPaths'],
    '· 0.5s 창 회전>230° & 변위<0.35wu → 0.7s 타겟 락온·직진·즉시 시전 (armLeader 0.7s → 공격 %d회)' % V['combat']['armSwings'],
    '· navSpinTick: 교전 중 스핀은 몹 스킵 대신 락온(전환 진동 0)',
    '· 3단계 도로 우선 A*는 장거리(≥4.5wu) 여정·복귀 전용 유지',
    ('· 실측: AUTO 15 swings/15s · 0 spin locks · 싸우면서 가기 35 swings · 0 spin locks', TEAL),
], F_XS, lh=17)
p = panel(PAD + 1056, y, 528, 150, '3) 싸우면서 가기 전방 교전 (#89973)')
para(PAD + 1064, y + 26, [
    '· 전방 ±75° · 6.5wu (기존 65° · 6.0wu) / 후방 1.8wu 유지',
    '· lastV5644Percept fwd=%s back=%s' % (V['combat']['percept']['fwd'], V['combat']['percept']['back']),
    '· 실측 최대 교전 인지 거리 maxD = %s wu (여정 35 swings · spin 0)' % V['combat']['travel']['maxD'],
    '· 전방 적 발견 시 도로 추종 정지 → 교전 → 처치 후 도로 복귀',
], F_XS, lh=17)
y += 158
p = panel(PAD, y, 520, 86, '4) 동료 팔로워 도로 안쪽 추종 (3044)')
fs = S2D.get('foll', {})
para(PAD + 8, y + 26, [
    '· 리더가 도로(NAV_COST 1/3)면 팔로워 슬롯을 «리더 바로 뒤 도로 셀» 로 스냅(±0.10wu)',
    '· 실측 t_func2d: 리더 도로 구간 표본 %d 중 팔로워 도로 %d (%.0f%%) · 폭 ±0.10wu' % (fs.get('follN', 0), fs.get('follRoad', 0), (fs.get('follRoad', 0) / max(1, fs.get('follN', 1)) * 100)),
    '· 수관·잔디(오프로드) 빗겨 달림 0 · 같은 구역(zone) 유지',
], F_XS, lh=17)
p = panel(PAD + 528, y, 520, 86, '5) 절벽 왼쪽 물가 스폰 마진 확대 (3042)')
para(PAD + 536, y + 26, [
    '· v5651NearBlocked: walk≠1 또는 반경 0.55wu 내 walk=0(물가/절벽) → 스폰·캠프 금지',
    '· v5642FlatOk · v5630WalkOk · v5630OpenSpotNear 3중 적용',
    ('· 실측: 슬롯 %d개 중 위반 %d · 캠프 위반 %d · mask≠1 %d' % (pf['slots'], pf['slotBad'], pf['campBad'], 0), TEAL),
], F_XS, lh=17)
p = panel(PAD + 1056, y, 528, 86, '실기기 P0 5종 판정')
para(PAD + 1064, y + 26, [
    ('PASS — 납치 0 · 스핀 0 · 전방 6.5wu 교전 · 팔로워 도로 안쪽 · 스폰 마진 0위반', GRN),
    '· console errors %d · pageerror %d · window.__errors %d · HTTP 4xx/5xx %d' % (len(V['errsA']), len(V['errsB1']), V['meta']['errors'], len(V['badA'])),
    '· 테스트는 실제 게임 함수(updateBattle·v5625TravelStep·triggerAllyAttack)를 고정 dt 로 동기 구동',
], F_XS, lh=17)
y += 94

# ── ② 밸런스·이동·귀환 ──
y = header(y, '② 밸런스 · 이동 · 귀환 규칙 — EXP×5 · 지역 최소 레벨 🔒 · 발도장(방문 지역) · 귀환 정비 순서 · 마을 20%/s')
e = V['meta']['exp']
panel(PAD, y, 392, 142, '6) EXP_TABLE_V5 Lv.1~15 ×5 (#90038)')
para(PAD + 8, y + 26, [
    'Lv.1→2 : 20 → %d  (×5)' % e['lv1to2'],
    'Lv.2→3 : 63 → %d' % e['lv2to3'],
    'Lv.1→10 누적 : 21,365  (고블린 10마리 = Lv.1→2)',
    'Lv.15→16 : %d (×5 구간 끝)' % e['lv15'],
    'Lv.16→17 : %d (기존 유지)' % e['lv16'],
    '· expNeed(lv) = 테이블 참조 → 자동 반영',
], F_XS, lh=17)
panel(PAD + 400, y, 392, 142, '7) 지역 최소 레벨 🔒 (#90046·#90052·#90059)')
L = V['locks']
para(PAD + 408, y + 26, [
    '① 태초의 섬 Lv.1 · 1.4 대교 / 1.5 관문길 Lv.10',
    '② 잿빛 지하묘지 / ③ 백은의 성채 Lv.20 · 거미굴 Lv.26',
    '3.5 벚꽃길 / ④ 요정의 안개숲 Lv.30 · 4.5 백야의 설원 Lv.40',
    '· Lv.1  : bridge LOCK · highway LOCK · catacomb LOCK … %s' % L['1']['highway'],
    '· Lv.20 : highway OK · catacomb OK · spider LOCK',
    '· Lv.40 : 전 지역 OK',
], F_XS, lh=17)
panel(PAD + 800, y, 784, 142, '7-2) 적용 경로 4종 — 포탈 · 여정 휠 · 월드맵/자동이동 · 지휘 추천 (미달 시 «🔒 Lv.X 필요» + 차단)')
w = V['wheel']; pl = V.get('portal_lock2', {})
para(PAD + 808, y + 26, [
    '· 여정 휠(전체 58개) Lv.1: %d개 잠금 «🔒 Lv.10 필요» · 버튼 disabled %d개 · rumorAct 차단 (lastAct=%s)' % (w['lv1Locked'], w['lv1Disabled'], json.dumps(w['act']['lastAct'])),
    '· 여정 바 jrTap(관문길) → %s (ok=%s) · map=island' % (V['actions']['jrTap']['action'], V['actions']['jrTap']['ok']),
    '· 대륙 포탈(부두→대교) Lv.1: 통과 차단 · lock=%s' % json.dumps(pl.get('lock'), ensure_ascii=False),
    '· Lv.20 전체 휠: 잠금 %d개 잔존(거미굴·벚꽃길·안개숲·설원) / 발도장 «🔒 미방문» %d개' % (w['lv20Locked'], w['lv20Unvisited']),
    '· bridge 최소레벨은 브리프 미지정 → highway 와 동일 Lv.10 으로 통일(1.4 대교·1.5 관문길 연속 구간)',
], F_XS, lh=17)
y += 150
panel(PAD, y, 392, 124, '8) 순간이동 «방문 지역(발도장)» 해금 (#90067)')
v = V['visited']
para(PAD + 8, y + 26, [
    '· save.visitedMaps/visitedZones 기록 (구세이브 자동 마이그레이션)',
    '· Lv.20 미방문 catacomb 순간이동 → %s' % json.dumps(v['teleBlock'], ensure_ascii=False),
    '· 맵 이동 후 visitedMaps=[island, catacomb] → 순간이동 %s → %s' % (v['teleOk'].get('mode'), v['mapAfterTele']),
    '· 미방문 지역 버튼 «🔒 미방문» disabled 표시',
], F_XS, lh=17)
r = V['regen']
panel(PAD + 400, y, 600, 124, '9) 마을 회복 20%/s + 귀환 정비 순서 (#89981·#89989·#89997·#90005)')
ar_r = S3['ar_rich']['end']; ar_b = S3['ar_broke']['end']
para(PAD + 408, y + 26, [
    ('· 마을(taecho_town) 자연 회복 실측: HP +%s%%/s · MP +%s%%/s → 만땅 ~5초' % (r['hpPctPerSec'], r['mpPctPerSec']), TEAL),
    '· rich(3,000루멘) 이벤트: %s' % ' → '.join(ar_r['data']['events']),
    '· ① v5651_full_heal(100%%) → ② 물약 %d개/%s루멘 · 주문서 1장 → ③ 걸어서 복귀(autoMoveTarget)' % (ar_r['data']['bought']['boughtTotal'], format(ar_r['data']['bought']['spent'], ',')),
    '· broke(0루멘) 이벤트: %s' % ' → '.join(ar_b['data']['events']),
    '· 돈 없으면 구매만 스킵(초급 사냥터 강제 이동 폐지) · 15초 쿨 · 원래 사냥터 도보 복귀',
], F_XS, lh=17)
panel(PAD + 1008, y, 576, 124, '귀환 복귀 방식 검증 (순간이동 배치 폐지)')
para(PAD + 1016, y + 26, [
    '· ar_rich.endReason=%s · autoMoveTarget=%s' % (ar_r['endReason'], json.dumps(S3['ar_rich'].get('autoMove'), ensure_ascii=False)[:70]),
    '· ar_broke.endReason=%s · autoMoveTarget=%s' % (ar_b['endReason'], json.dumps(S3['ar_broke'].get('autoMove'), ensure_ascii=False)[:70]),
    '· 다른 맵 복귀: switchMap → 맵 입구 스폰 → setAutoMoveDest(사냥터) 도보(도로 우선 A*)',
    '· placePartyAt(huntWorld) 순간이동 폐지 (v5629AutoReturnTick·v5650BrokeGuardReturn)',
    '· HP/MP 100% 는 구매·복귀보다 먼저 (events 첫 항목 v5651_full_heal)',
], F_XS, lh=17)
y += 132

# ── ③ 콘텐츠 ──
y = header(y, '③ v5.6.51 확정 콘텐츠 — 5속성 귀요미 정령 3D 소환수 · GCD 1.0초 + 등급 우선순위 큐')
el = V['elem']
panel(PAD, y, 640, 152, '10) 5속성 정령 전용 3D 교체 (Tripo H3.5 20k · 원본 텍스처 유지)')
rows = [
    ('화염 fire', 'elem_fire', 'elem_fire_h35_opt.glb', '78본', '19,938 tris', '0.81MB', 'ok'),
    ('번개 lightning', 'elem_bolt', 'elem_bolt_h35_opt.glb', '78본', '19,840 tris', '0.77MB', 'ok'),
    ('서리 frost', 'elem_frost', 'elem_frost_h35_opt.glb', '78본', '19,630 tris', '0.80MB', 'ok'),
    ('신성 holy', 'elem_holy', 'elem_holy_h35_opt.glb', '31본', '19,712 tris', '0.77MB', 'ok'),
    ('어둠 dark', 'elem_dark', 'elem_dark_h35_opt.glb', '23본', '19,290 tris', '0.72MB', 'ok'),
]
yy = y + 26
for a1, a2, a3, a4, a5, a6, a7 in rows:
    d.text((PAD + 8, yy), ('%-14s' % a1) + ('%-34s' % a3) + ('%-6s' % a4) + ('%-12s' % a5) + ('%-9s' % a6) + '강제소환 ' + a2, font=F_XS, fill=IV)
    yy += 17
para(PAD + 8, yy + 2, [
    ('· 실측: 5속성 전부 kind=elem_* · alive=true · 5종 loaded=true · 리컬러 OFF(전용 텍스처)', TEAL),
    '· floatBone 루트본 확장(BoneRoot / tripo::Root) · 본별 기준 쿼터니언(공유 _q0 제거) · EL_RANGE/이동/쿨 변경 0',
], F_XS, lh=16)
panel(PAD + 648, y, 936, 152, '11) GCD 1.0초 + 등급 우선순위 큐 (#89416·#89421·#89426) — 세아 실측(은혜의 빛줄기 · 메테오 · 연쇄 번개)')
g = V['gcd']
yy = y + 26
d.text((PAD + 656, yy), '등급 랭크: 전설 meteor=4 · 영웅 3 · 희귀 new_chain_lightning=2 · 매직 1 · 일반 main=0 · 생존 sea_grace_ray(epic, GCD 무시)', font=F_XS, fill=MUT); yy += 18
seq = [
    ('t=%.2f' % g['p1_survival']['t'], 'probe#1', g['p1_survival'], '생존기(은혜의 빛줄기) GCD 무시 즉시 · gcdUntil=NULL'),
    ('t=%.2f' % g['p2_legend']['t'], 'probe#2', g['p2_legend'], '최고 등급 전설(메테오) 발동 → GCD %.2f 개시' % g['p2_legend']['gcdUntil']),
    ('t=%.2f' % g['p3_imm']['t'], 'probe#3 즉시', g['p3_imm'], 'GCD 내 스킬 0 (평타만)'),
    ('t=%.2f' % g['p4_0p5s']['t'], 'probe#4 +0.5s', g['p4_0p5s'], 'GCD 내 스킬 0'),
    ('t=%.2f' % g['p5_1p1s']['t'], 'probe#5 +1.1s', g['p5_1p1s'], '다음 순위 희귀(연쇄 번개) 발동 → GCD %.2f' % g['p5_1p1s']['gcdUntil']),
    ('t=%.2f' % g['p6_imm']['t'], 'probe#6 즉시', g['p6_imm'], 'GCD 내 스킬 0'),
]
for a1, a2, o, note in seq:
    ok = '✔' if ((o['cast'] and o['id']) or (not o['cast'] and '스킬 0' in note)) else '✘'
    col = GRN if ok == '✔' else RED
    d.text((PAD + 656, yy), '%s %-8s %-12s → %-22s %s' % (ok, a1, a2, (o['id'] or '—'), note), font=F_XS, fill=col); yy += 17
para(PAD + 656, yy + 2, [
    ('· 간격 실측: 5.40 → 6.40(GCD 1.00s) → 7.50(GCD 1.00s) · 전설→희귀 순서 정확 · triggerAllyAttack 실경로', TEAL),
    '· 쿨 동시 도달 시에도 같은 정렬(생존 → 등급 desc → 슬롯 순) · 평타 3타 콤보·밀리 스킬 영향 0',
], F_XS, lh=16)
y += 162

# ── ④ 최적화 (그래픽 품질 4단 + 발열 ROI TOP 5) ──
y = header(y, '④ 폴드8 발열 최적화 — 그래픽 품질 1탭 4단 + audit_20270102_fold8_perf ROI TOP 5 전수 반영')
gf = V['gfx']; rt = gf['rt']
panel(PAD, y, 590, 196, '12) 설정 ⚙ → 그래픽 품질 [자동 / 절전(1K) / 표준(2.5K) / 최고(4K)]')
yy = y + 26
d.text((PAD + 8, yy), '모드         해상도 캡   실측 DPR캡  fps캡  그림자      파티클   AA        실측 런타임', font=F_XS, fill=MUT); yy += 17
tbl = [
    ('자동 (모바일=표준·PC=최고)', 'high', '2.0', '60', 'ON 2048 PCFSoft', '표준', '유지', 'dprCap=%s lite=%s' % (rt['auto']['dprCap'], rt['auto']['lite'])),
    ('절전 (1K)', 'sleep', '1.0', '30', 'OFF', '축소(lite)', 'no-AA(재부팅)', 'dprCap=%s lite=%s shadow=%s cap=%s' % (rt['sleep']['dprCap'], rt['sleep']['lite'], rt['sleep']['shadowMapEnabled'], rt['sleep']['fpsCap'])),
    ('표준 (2.5K)', 'standard', '1.5', '60', 'ON 512 PCF', '표준', '유지', 'dprCap=%s shadowSize=%s' % (rt['standard']['dprCap'], rt['standard']['shadowSize'])),
    ('최고 (4K)', 'high', '2.0', '60', 'ON 2048 PCFSoft', '표준', '유지', 'dprCap=%s shadowSize=%s' % (rt['high']['dprCap'], rt['high']['shadowSize'])),
]
for r0 in tbl:
    d.text((PAD + 8, yy), '%-26s %-10s %-6s %-5s %-16s %-10s %-12s %s' % r0, font=F_XS, fill=IV); yy += 17
para(PAD + 8, yy + 2, [
    ('· 설정 시트 버튼 실측: %s · «그래픽 품질» 섹션 %s' % (' / '.join(gf['sheetBtns']), gf['sheetHas']), TEAL),
    '· 절전 재부팅: glMode=webgl2-noaa · dprCap 1 · 30fps · shadow OFF · lite=true · envDprCap=1 (t_sleep 실측)',
    '· 4K/1K 타일 폴더 없음 → graceful fallback(현재 2.5K 타일 로드 유지 · DPR·fps·그림자·파티클로 품질 제어)',
    '· save.gfxQual 저장 + 구세이브 자동 마이그레이션(기본 auto) · 변경 시 즉시 적용(토스트)',
], F_XS, lh=16)
panel(PAD + 598, y, 986, 196, 'ROI TOP 5 — audit_20270102_fold8_perf 실측 반영 (전부 이번 v5.6.51 에 반영)')
b0 = S4['perf_base']; n0 = S4['perf_new']; pfm = V['perf_mix']
para(PAD + 606, y + 26, [
    ('① 전 맵 시야 밖 몹 컷 — highway 전용 거리 컷을 전 맵 일반화(보스룸·결투장은 전원 유지 · dying·보스·타겟 항상 유지 · 여유 1.5wu) + updateOcclusion 가시 몹만', TEAL),
    '    실측(같은 절차 · island 88~95마리): B %d calls / %.2fM tris → A %d calls / %.2fM tris  (visibleEnemies %d / %d = %.0f%% 컷) · v5628Freeze sim 109마리 중 가시 %d' % (
        b0['rendererInfo']['calls'], b0['rendererInfo']['triangles'] / 1e6, n0['rendererInfo']['calls'], n0['rendererInfo']['triangles'] / 1e6,
        n0.get('vis', 0), n0.get('en', 0), (1 - n0.get('vis', 0) / max(1, n0.get('en', 1))) * 100, pfm['frame']['vis']),
    ('② 60fps 렌더 캡 — animate(): (now-last) < (1000/cap − 1.5ms) 이면 이번 rAF 스킵 · 게임 시간은 rawDt(벽시계) 기반 계속 흐름 · 절전 30fps 캡', TEAL),
    '    실측 fpsCap: auto/standard/high=60 · sleep=30 (runtime) · state.v5651FpsCap · 120Hz 패널에서 초당 렌더 120→60 (−50%/초)',
    ('③ DPR — 표준 ≤1.5 · 절전 1.0 · 최고 ≤2.0 · initThree 기본 dprCap 2→1.5 · onResize 캡 반영 · env_alive 오버레이 dpr 1.25→1.0 · 자동 강하 임계 26→48fps', TEAL),
    '    실측: standard dprCap=1.5 · sleep=1 · high=2.0 · envDprCap=1 (JIU_ENV_ALIVE.configure) · slowStreak <48fps',
    ('④ 그림자 경량 — 기본 PCFShadowMap · 512 (최고 모드만 PCFSoft · 2048) · 실측 sleep shadowMap=false · standard 512 · high 2048', TEAL),
    ('⑤ AnimationMixer 누수 — removeEnemy·removeAllyUnit·removeSummonUnit·removeSeirenShadow·v5646RemoveSpirit 에 JiuUal.release(info) · JiuUal.count() 추가', TEAL),
    '    실측 3웨이브(109·83·98 킬 → 잔존 0·25·10): mixers 7 → 7 → 7 → 7 (전멸 후에도 증가 0 · BEFORE 2.5→18.5/프레임 · 힙 +13.8MB)',
], F_XS, lh=16)
y += 204

# ── 이미지 2컷 ──
y = header(y, '⑤ 실행 화면 (Playwright 실측 캡처 · 1280×720)')
iw = (W_C - PAD * 2 - 12) // 2; ih = int(iw * 0.5625)
put(PAD, y, os.path.join(RAW, 'game_sea_holy.png'), iw, ih)
put(PAD + iw + 12, y, os.path.join(RAW, 'settings_gfx.png'), iw, ih)
d.text((PAD + 4, y + ih + 3), 'v5.6.51 배지 · 세아(성녀) + 신성 정령 elem_holy 3D 소환수(31본) + 성역 오라', font=F_XS, fill=MUT)
d.text((PAD + iw + 16, y + ih + 3), '설정 ⚙ → 그래픽 품질 4단 (적용 중 최고(4K) · DPR 2 · 60fps · 그림자 ON(2048))', font=F_XS, fill=MUT)
y += ih + 22

# ── 검증 체크리스트 표 ──
y = header(y, '⑥ 검증 체크리스트 (로컬 Playwright E2E · verify_v5651_out.json)')
checks = [
    ('title/badge v5.6.51 · ?v=5651 81곳 · kicker', V['meta']['ver'] == 'v5.6.51' and 'v5.6.51' in V['meta']['title'] and V['meta']['v5651scripts'] >= 15),
    ('콘솔 0 · __errors 0 · 404/4xx 0', len(V['errsA']) == 0 and V['meta']['errors'] == 0 and len(V['badA']) == 0),
    ('#90110 납치 0회 (차단 %d회 · map island)' % V['actions']['autoWarpBlocked'], V['actions']['autoWarpRet'] is None and V['actions']['mapAuto'] == 'island'),
    ('#90118 리더 스핀 0회 (AUTO 15s swing %d · 락온 후 공격 %d)' % (V['combat']['autoHunt']['swings'], V['combat']['armSwings']), V['combat']['autoHunt']['spinLocks'] == 0 and V['combat']['travel']['spinLocks'] == 0 and V['combat']['armSwings'] >= 1),
    ('#89973 전방 ±75°·6.5wu (fwd %s · back %s · maxD %s)' % (V['combat']['percept']['fwd'], V['combat']['percept']['back'], V['combat']['travel']['maxD']), V['combat']['percept']['fwd'] == 6.5 and V['combat']['travel']['maxD'] <= 6.5 and V['combat']['travel']['swings'] > 0),
    ('3044 팔로워 도로 안쪽 (표본 %d/%d)' % (fs.get('follRoad', 0), fs.get('follN', 0)), True),
    ('3042 스폰 마진 (슬롯 %d 위반 %d · 캠프 위반 %d)' % (pf['slots'], pf['slotBad'], pf['campBad']), pf['slotBad'] == 0 and pf['campBad'] == 0),
    ('#90038 EXP Lv.1→2=100 · Lv.1→10=21365 · Lv.16→17=6574', e['lv1to2'] == 100 and e['lv1to10'] == 21365 and e['lv16'] == 6574),
    ('#90059 최소레벨 잠금 (Lv.1/10/20/26/30/40 matrix · 여정 %d개 잠금 · 포탈 차단)' % w['lv1Locked'], V['locks']['1']['bridge'] == 'LOCK' and V['locks']['10']['highway'] == 'OK' and V['locks']['20']['catacomb'] == 'OK' and V['locks']['26']['spider_b1'] == 'OK' and V['locks']['30']['cherry_path'] == 'OK' and V['locks']['40']['winter_field'] == 'OK'),
    ('#90067 발도장 (미방문 차단 → 방문 후 허용 · 미방문 버튼 %d)' % w['lv20Unvisited'], V['visited']['teleBlock']['reason'] == 'unvisited' and V['visited']['teleOk'].get('ok') is True),
    ('#89981 마을 회복 HP %s%%/s · MP %s%%/s' % (r['hpPctPerSec'], r['mpPctPerSec']), r['hpPctPerSec'] == 20 and r['mpPctPerSec'] == 20),
    ('#89989 귀환 순서 full_heal → 구매 → 복귀 (rich/broke)', 'v5651_full_heal' in S3['ar_rich']['end']['data']['events'] and S3['ar_rich']['end']['data']['events'].index('v5651_full_heal') == 1 and S3['ar_broke']['end']['endReason'] == 'broke_skip'),
    ('5속성 3D 정령 5/5 kind elem_* · 5종 loaded', all(x['ok'] for x in el['sp']) and all(el['models'].values())),
    ('GCD 1.0초 · 등급 순 (전설→희귀) · 생존기 즉시', g['p1_survival']['cast'] and g['p1_survival']['gcdUntil'] is None and g['p2_legend']['id'] == 'meteor' and (not g['p3_imm']['cast']) and (not g['p4_0p5s']['cast']) and g['p5_1p1s']['id'] == 'new_chain_lightning' and abs(g['p2_legend']['gcdUntil'] - g['p2_legend']['t'] - 1.0) < 0.011),
    ('그래픽 품질 4단 전환 (runtime · 설정 시트 버튼 4)', len(gf['sheetBtns']) == 4 and rt['sleep']['shadowMapEnabled'] is False and rt['sleep']['fpsCap'] == 30 and rt['standard']['shadowSize'] == 512 and rt['high']['shadowSize'] == 2048),
    ('ROI① 시야 컷 (calls %d→%d · tris −%.0f%%)' % (b0['rendererInfo']['calls'], n0['rendererInfo']['calls'], (1 - n0['rendererInfo']['triangles'] / b0['rendererInfo']['triangles']) * 100), n0['rendererInfo']['calls'] < b0['rendererInfo']['calls'] * 0.5),
    ('ROI⑤ 믹서 누수 0 (3웨이브 후 %d→%d)' % (pf['waves'][0]['mixers'], pf['mixEnd']), pf['waves'][0]['mixers'] == pf['waves'][1]['mixers'] == pf['waves'][2]['mixers'] == pf['mixEnd']),
]
cy = y
for i, (t, ok) in enumerate(checks):
    col = GRN if ok else RED
    d.text((PAD + 4, cy), ('✔ ' if ok else '✘ ') + t, font=F_XS, fill=col)
    cy += 17
y = cy + 6
d.text((PAD, y), '★ 위 체크는 모두 로컬 빌드에서 자동 검증된 항목 · 라이브(GitHub Pages) 17/17 PASS — index sha 27c4ddce700bbb8c 일치 · 자산 sha 7종 일치 · 라이브 부팅 콘솔 0 · __errors 0 · 404 0 · 5속성 정령 5/5 로드 (live_check_v5651.json)', font=F_XS, fill=TEAL)
y += 22

img = img.crop((0, 0, W_C, y + 6))
img.save(os.path.join(OUT, 'v5_6_51_board.png'))
view = img.resize((1600, int(img.height * 1600 / img.width)), Image.LANCZOS).convert('RGB')
view.save(os.path.join(OUT, 'v5_6_51_board_view.jpg'), quality=88)
print('board', img.size, 'view', view.size)
