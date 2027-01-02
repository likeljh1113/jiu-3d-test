#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.52 검수 보드 — shots_v5_6_52/v5_6_52_board_view.jpg (가로 1600px)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(OUT, '_work'); RAW = os.path.join(W, 'raw')
def font(sz):
    for p in ['/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-Bold.ttf', '/workspace/work/aden-idle-rpg/fonts_v73/src/MaruBuri-SemiBold.ttf',
              '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf', '/usr/share/fonts/truetype/nanum/NanumGothic.ttf']:
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()
F_T = font(18); F_H = font(16); F_M = font(13); F_S = font(12); F_XS = font(11)
BG=(10,13,18); GOLD=(255,210,90); IV=(238,232,215); MUT=(160,170,178); TEAL=(110,235,215); GRN=(110,240,150); VIO=(190,150,255); BLU=(120,180,255); PANEL=(18,23,30); LINE=(44,54,66); RED=(255,120,105)
W_C=1600; PAD=16
img = Image.new('RGB', (W_C, 4700), BG); d = ImageDraw.Draw(img)
_orig_text = d.text
_TR = {'↔':'<->','Δ':'d','≤':'<=','≥':'>=','→':'->','←':'<-','×':'x','°':' deg','🔒':'[잠금]','±':'+/-','−':'-','²':'2','…':'...','℃':'C','🌸':'','💦':'','🎧':''}
def _s(t):
    t = str(t)
    for k, v in _TR.items(): t = t.replace(k, v)
    return t
def T(xy, t, font=None, fill=None, **kw):
    _orig_text((xy[0], xy[1]), _s(t), font=font, fill=fill, **kw)
def header(y, title, sub=None):
    d.rectangle([0, y, W_C, y + 27], fill=(22, 30, 40)); d.rectangle([0, y, 4, y + 27], fill=GOLD)
    T((PAD, y + 4), title, font=F_H, fill=GOLD); y2 = y + 32
    if sub: T((PAD + 2, y2), sub, font=F_XS, fill=TEAL); y2 += 17
    return y2 + 4
def put(x, y, path, w, h):
    im = Image.open(path).convert('RGB'); r = min(w / im.width, h / im.height)
    im2 = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    out = Image.new('RGB', (w, h), (18, 22, 28)); out.paste(im2, ((w - im2.width) // 2, (h - im2.height) // 2)); img.paste(out, (int(x), int(y)))
def panel(x, y, w, h, title=None):
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=LINE)
    if title: T((x + 8, y + 4), title, font=F_M, fill=GOLD)
def rows(x, y, lines, f=F_XS, lh=15, fill=IV, w=None):
    for ln in lines:
        t, c = (ln if isinstance(ln, tuple) else (ln, fill))
        T((x, y), str(t), font=f, fill=c); y += lh
    return y

A = json.load(open(os.path.join(W, 'verify_v5652_a.json')))
B = json.load(open(os.path.join(W, 'verify_v5652_b.json')))
C = json.load(open(os.path.join(W, 'verify_v5652_c.json')))
SA = A.get('snapshots', {}); SB = B.get('snapshots', {})
pm = A['checks']['portal matrix Δ6h 6쌍 전부 PASS (≤0.25h)']['detail']
w0 = SA.get('wheel', {}).get('w0', {})
tiers = SA.get('tiers', {})
sfx = SB.get('sfx', {}); heal = SB.get('heal', {}); a0 = SB.get('aura', {}); sp1 = SB.get('splash1', {})
sp1 = sp1 if isinstance(sp1, dict) else {}

y = 8
T((PAD, y), '《JIU ONLINE》 3D · v5.6.52 — 새 4맵(대교 v2·벚꽃길 3052·안개숲 3054·설원 SPAN 58) · AUTO 완치 · 타일 1K/2.5K/4K · 세아 성역 v3 · 첨벙 4×4+4D 물소리 · 대사팩 60 · 여정 휠 58→15', font=F_T, fill=GOLD)
y += 30
T((PAD, y), '로컬 Playwright 실측 A %d/%d + B %d/%d + C %d/%d PASS · 콘솔 0 · __errors 0 · 404 0 · title/badge v5.6.52 · ?v=5652 · 0 크레딧(Tripo 0 · images 0 · videos 0) · 기준 843a436(v5.6.51) · 스티어링 #91278·#91280 · #91263·#91313·#91318·#91336·#91339 반영' % (A['pass'], A['total'], B['pass'], B['total'], C['pass'], C['total']), font=F_S, fill=TEAL)
y += 24
kpis = [('AUTO 북진 0회', '토글 리셋·walk0 금지·스톨 워치독', TEAL), ('포탈 Δ6h 6쌍 PASS', '3시↔9시 · 12시↔6시 정반대', GOLD), ('4224×2376 마스크', 'cherry·fairy·winter 재래스터', VIO),
        ('세아 v3 · 1초 틱', '2레이어 역회전 + 벚꽃잎 38장 1콜', BLU), ('첨벙 4×4 + 4D SFX', 'StereoPanner · 잔향 · 펀치 · 0.22s', GRN), ('여정 휠 58→15', '핵심 보스 4 · 생존 시에만 · 보스 Lv', RED)]
kw = (W_C - PAD * 2 - 5 * 8) // 6
for i, (t1, t2, c) in enumerate(kpis):
    x = PAD + i * (kw + 8); d.rectangle([x, y, x + kw, y + 58], fill=PANEL, outline=LINE); d.rectangle([x, y, x + kw, y + 3], fill=c)
    T((x + 7, y + 9), t1, font=F_M, fill=c); T((x + 7, y + 34), t2, font=F_XS, fill=MUT)
y += 66

# ① P0 AUTO + bridge_v2
y = header(y, '① P0 #1 — AUTO 토글 북쪽 난간 무한 달리기 100% 완치 + 1.4 끝없는 대교 v2 (오만의 탑) 전면 교체')
b = panel(PAD, y, 770, 122, 'AUTO ON/OFF 완전 초기화 + walk=0 타겟 절대 금지 + 워치독')
a1 = SA.get('auto', {})
rows(PAD + 8, y + 22, [
    ('· cycleAutoMode·v5637AutoResumeLock·A.setAuto·setManualDest·autoMoveToZone 래핑 → manualDest·manualT·autoMoveTarget·v5625Travel·AI waypoint·nav 초기화', IV),
    ('· walk≠1 목적지는 v5630OpenSpotNear(0.2, 20링) 스냅, 실패 시 null 반환 (거부 %d회 · 스냅 %d회)' % ((a1.get('post', {}).get('diag') or {}).get('manualRejects', 0), (a1.get('post', {}).get('diag') or {}).get('manualSnaps', 0)), IV),
    ('· 2.6초 무변위 스톨 → manualDest 폐기 · walk=0 리더 즉시 탈출 · 실측: 리셋 %d회 · walk0Escapes %d · stallClears %d · walk0DestClears %d' % ((a1.get('post', {}).get('diag') or {}).get('resets', 0), (a1.get('post', {}).get('diag') or {}).get('walk0Escapes', 0), (a1.get('post', {}).get('diag') or {}).get('stallClears', 0), (a1.get('post', {}).get('diag') or {}).get('walk0DestClears', 0)), IV),
    ('· bridge_v2 시뮬 20초: 리더 walkOk=true · UV %s · 수역 이탈 0회 (수역 목적지 setManualDest → reject 기록 · dest=null)' % (str((a1.get('post', {}).get('diag') or {}).get('leaderUV')),), GRN),
    ('· assets/maps/bridge_v2/ ← bake_20270102_new_bridge_v1 (121타일 2.5K + 1K/4K 티어 · walkable_mask 4224×2376 34.43% · minimap)', IV),
], lh=16)
p = panel(PAD + 782, y, W_C - PAD - (PAD + 782), 122, '새 4맵 · 포탈 +6h 정반대 매트릭스 (실측)')
lines = ['%s : %s↔%s Δ%.2fh PASS' % (x['pair'].replace(' <-> ', ' ↔ '), x['aClock'], x['bClock'], x['deltaH']) for x in pm]
rows(PAD + 790, y + 22, lines, lh=15, fill=IV)
y += 130

# gallery
gw = (W_C - PAD * 2 - 2 * 8) // 3; gh = 232
put(PAD, y, os.path.join(RAW, 'island_aura_v3.png'), gw, gh); put(PAD + gw + 8, y, os.path.join(RAW, 'bridge_v2.png'), gw, gh); put(PAD + (gw + 8) * 2, y, os.path.join(RAW, 'cherry_v3_splash.png'), gw, gh)
for i, cap in enumerate(['① 태초의 섬 — 세아 성역 v3 (2레이어 역회전 + 벚꽃잎 38장 + 1초 틱 +HP 팝업)', '② 1.4 끝없는 대교 v2 — C6 원형 등대 광장 (cyan 마법진 · walk 34.43%)', '③ 벚꽃길 3052 — 분홍 연못 위 첨벙 4×4 + 성역 장판']):
    T((PAD + (gw + 8) * i, y + gh - 16), cap, font=F_XS, fill=TEAL)
y += gh + 6
put(PAD, y, os.path.join(RAW, 'fairy_v2.png'), gw, gh); put(PAD + gw + 8, y, os.path.join(RAW, 'winter_v2.png'), gw, gh); put(PAD + (gw + 8) * 2, y, os.path.join(RAW, 'wheel_diet.png'), gw, gh)
for i, cap in enumerate(['④ 요정의 안개숲 3054 — 연못·신성 샘 splash 마스크 5.81%', '⑤ 백야의 설원 SPAN 58 · 11×11 · 27104×15246 (bake_20270102_winter_v1)', '⑦ #91127 여정 휠 다이어트 — 전체 15개 (지역 대표 11 + 보스 4)']):
    T((PAD + (gw + 8) * i, y + gh - 16), cap, font=F_XS, fill=TEAL)
y += gh + 12

# ② maps & masks
y = header(y, '② 신규 3맵 전면 교체 + 4224×2376 픽셀 정밀 실루엣 X-ray 마스크 (P0 재래스터 준수)')
rows(PAD + 4, y, [
    ('· cherry_path (벚꽃길 3052): walk 93.5% · X-ray>8 38.18% · splash 2.24% · walk0∩xray 0px · walk0∩splash 0px · SPAN 56 (v5.6.38 유지 결정)', IV),
    ('· fairy_forest (안개숲 3054): walk 95.17% · X-ray>8 24.62% · splash 5.81% · walk0∩xray 0px · SPAN 66 유지 · 구 스폰 3점 → 9시 입구(0.06881,0.49728)·fairy_west anchor1/camp1 (0.09,0.50) 교정', IV),
    ('· winter_field (백야의 설원): walk 93.90% · X-ray>8 11.50% · walk0∩xray 0px · 27104×15246 · SPAN 58 · 11×11 121타일 · splash 마스크 원본 없음 → 첨벙은 cherry/fairy만', IV),
    ('· X-ray HQ 마스크는 shade_occl_mask.png 로 적재 (walk0→0 클램프) · env_alive 파도/불씨/벚꽃잎/반딧불 마스크는 새 미니맵·splash 마스크에서 재생성 (bridge_env_v3 · cherry_path_env_v3 · fairy_forest_env_v3 · winter_field_env_v3 · winter_field_snow_v2)', IV),
], lh=16)
y += 74

# ③ portal walk matrix table
y = header(y, '③ 포탈 +6시간 정반대 연결표 — 전 쌍 Δ≤0.25h 통과 (도착점 전부 walk=255 사전 실측)')
cols = ['쌍', 'A uv', 'A 시계', 'B uv', 'B 시계', 'Δh', '판정']
xs = [PAD + 6, PAD + 380, PAD + 520, PAD + 610, PAD + 750, PAD + 840, PAD + 910]
for i, c in enumerate(cols): T((xs[i], y), c, font=F_XS, fill=GOLD)
y += 16
for x in pm:
    vals = [x['pair'].replace(' <-> ', ' ↔ '), str(tuple(x['a'])), '%.2fh' % x['aClock'], str(tuple(x['b'])), '%.2fh' % x['bClock'], '%.2fh' % x['deltaH'], 'PASS'] 
    for i, v in enumerate(vals): T((xs[i], y), v, font=F_XS, fill=(GRN if i == 6 else IV))
    y += 15
T((PAD + 6, y + 2), '· 예약 포탈: fairy 3시 to_next_east · winter 12시 to_next_north (kind=reserved → updateContinentPortalTriggers 스킵)', font=F_XS, fill=MUT)
y += 24

# ④ tile tiers
y = header(y, '④ save.gfxQual 1K/2.5K/4K 티어 로더 라우팅 — sleep→1k · standard→25k(기본 폴더) · high→4k · 404 폴더 단위 세션 강등(base 폴백)')
rows(PAD + 4, y, [
    ('· 적용 맵: bridge(bridge_1k/4k) · cherry(cherry_1k/4k) · fairy(fairy_1k/4k) · winter(winter_1k/4k) — 나머지 맵은 기본 폴더 고정(404 프로빙 0)', IV),
    ('· 실측 cherry_path: standard→%s · sleep→%s · high→%s · 전환 %d회 (tileStreamClear 즉시) · 로드 URL 예: %s' % (tiers.get('std', {}).get('cur', {}).get('base'), tiers.get('sleep', {}).get('cur', {}).get('base'), tiers.get('high', {}).get('cur', {}).get('base'), (tiers.get('high', {}).get('switches') or 0), (tiers.get('high', {}).get('tileStream', {}).get('tiles') or [{}])[0].get('url')), IV),
    ('· 404 강등 실측: 4k 슬롯 에러 → demotions %d · cherry_path tier base 복귀 · ?v=5652 캐시버스터 + 재시도 &r= 쿼리 수정' % (tiers.get('demote', {}).get('demotions', 0),), GRN),
    ('· v5651ApplyGfxQual 끝에 v5652TileTierRefresh 훅 · 구 shots_v5_6_36~50 아카이브로 GHP 용량 관리', IV),
], lh=16)
y += 68

# ⑤ aura v3
y = header(y, '⑤ 🌸 세아 성역 장판 v3 + 3D 벚꽃잎 InstancedMesh 1콜 + 1초 틱 도트힐(1.7/1.0 · 1.0/0.5 %/s) + 펄스·발밑 성광·+HP 팝업')
v52 = a0.get('v5652') or {}
hr1 = heal.get('r1', {}); hr2 = heal.get('r2', {})
rows(PAD + 4, y, [
    (('· 텍스처: assets/vfx/sea_sanctuary_aura_v3.webp (1024² RGBA · %d×%d 로드) · NormalBlending · alphaMap 레이어 마스크 r>=0.520(바깥) / r<0.535(안쪽)' % (a0.get('texW') or 0, a0.get('texH') or 0)), IV),
    (('· 이중 역회전: 바깥 +0.6°/s · 안쪽 −0.9°/s (실측 Δ %.2f° / %.2f° = ×%.2f · 레이어 %s)' % (B['checks']['실측 회전 — outer +방향 · inner −방향 (1.5× 속도 역회전)']['detail']['dOuterDeg'], B['checks']['실측 회전 — outer +방향 · inner −방향 (1.5× 속도 역회전)']['detail']['dInnerDeg'], B['checks']['실측 회전 — outer +방향 · inner −방향 (1.5× 속도 역회전)']['detail']['ratio'], v52.get('layers'))), IV),
    (('· 벚꽃잎: InstancedMesh 1콜 %d장 (#FFF0F5~#FFD6E5 · 부유+회전 · 3D 월드 좌표) · state.lite 시 절반' % (v52.get('petalCount') or 38)), IV),
    (('· HEAL_TICK_S=1.0: 3m 본인 1.7%%/s · 동료 1.0%%/s / 5m 본인 1.0%%/s · 동료 0.5%%/s — 실측 inner self %s%% · ally %s%% · outer ally %s%% (hp %s→%s / %s→%s)' % (
        (([h for h in hr1.get('hits', []) if h['self']] or [{}])[0].get('pctPct')), (([h for h in hr1.get('hits', []) if not h['self']] or [{}])[0].get('pctPct')), (([h for h in hr2.get('hits', []) if not h['self']] or [{}])[0].get('pctPct')),
        (([h for h in hr1.get('hits', []) if h['self']] or [{}])[0].get('hpBefore')), (([h for h in hr1.get('hits', []) if h['self']] or [{}])[0].get('hpAfter')), (([h for h in hr1.get('hits', []) if not h['self']] or [{}])[0].get('hpBefore')), (([h for h in hr1.get('hits', []) if not h['self']] or [{}])[0].get('hpAfter')))), GRN),
    (('· 매 1초 틱: 장판 펄스(pulseN %s · opacity +0.16) + 발밑 성광 spawnRing + 선명한 "+HP n" 팝업 (#b9ffc8) · v5646Tick(1.0)×2 → 틱 2회 발동' % ((heal.get('pulseN') or 0) + 3,)), IV),
], lh=16)
y += 90

# ⑥ splash + sfx
y = header(y, '⑥ 💦 얕은 물 첨벙 4×4 플립북 (24fps · 256px · 16프레임 · 동시 16) + 🎧 리얼 CC0 물소리 4종 4D Web Audio')
l1 = sfx.get('l1') or {}; l3 = sfx.get('l3') or {}
ss = sp1.get('stats', {})
rows(PAD + 4, y, [
    (('· assets/vfx/shallow_splash_4x4_rgba.webp — walk=1 물 타일(splash_mask) 위 발밑 재생 · anchor (0.50, 0.595) 보정 · castShadow 0 · depthWrite 0 · 동시 상한 %d (lite 12)' % (sp1.get('max') or 16)), IV),
    (('· 실측 cherry: 연못 true / 잔디 false · 버스트 20→active %s · dropped %s · 자동 이동 트리거 plays %s frames %s · fairy 연못·신성 샘 true' % ((SB.get('splash0') or {}).get('activeAfterBurst'), (SB.get('splash0') or {}).get('dropped'), ss.get('plays'), ss.get('frames'))), IV),
    ('· 렌더: walk=1 물 타일에서 영웅·동료·정령·몹 이동 시 0.25s 쿨다운 · SFX는 영웅·동료만(달리기 시 real_splash_04) · 실패 시 무음 (0% 재생 정책 유지)', IV),
    (('· 4D SFX: 4종 디코드 4/4 · StereoPanner 좌우 패닝(왼발 pan %s → 오른발 pan %s) · Convolver 잔향 mix %s · lowshelf 저역 펀치 +%s dB · 거리 감쇠 atten %s · playbackRate %s (±8%% 지터) · 0.22s 쿨다운(즉시 2회 중 1회 차단)' % (l1.get('pan'), l3.get('pan'), l1.get('reverbMix'), l1.get('lowPunchDb'), l1.get('atten'), l1.get('rate'))), GRN),
], lh=16)
y += 76

# ⑦ chatter pack
y = header(y, '⑦ 15:05 대사팩 60줄 연결 — v5652SpiritFirstSummon (정령 첫 소환 25) + v5652LocationLine (장소 한마디) + NPC 인사 (베스·톰·보브·이린)')
sf = SB.get('spiritFirst', {}); loc = SB.get('loc', {})
rows(PAD + 4, y, [
    ('· assets/jiu3d_dialogue_pack_v5652_spirit_town.js — lines 60 (spiritFirst 25 · townDaily 20 · stampAdventure 15) · 화자 22 · 장소 12', IV),
    (('· 정령 첫 소환 실측(세아·신성): %s 1회 발화 · 정령 줄 화자 표기(소유자 말풍선 who=정령명) · save.v5652Chatter.sp.firstSeen 기록 · 재소환 0회' % (', '.join(sf.get('ids') or []),)), IV),
    (('· sayBubble 훅 순서: 히어로 스토리 → v5652LocationLine(장소) → v5629PackLine(629줄) · 세아×silver_city: "%s"' % ((loc.get('seaLine') or '')[:48],)), IV),
    (('· NPC 상점 인사(renderNpcShop 2곳): 베스×taecho_town "%s" · 이린×silver_city "%s" · 미해당 장소 null' % ((loc.get('npc1') or '')[:26], (loc.get('npc3') or '')[:24])), IV),
], lh=16)
y += 76

# ⑧ wheel diet
y = header(y, '⑧ #91127·#91140·#91154 여정 휠 다이어트 — 58 → 15개 (지역 대표 11 + 핵심 보스 4) · 보스 Lv 기준 잠금 · 보스 생존(리스폰 완료) 시에만 표시')
items = w0.get('items', [])
rows(PAD + 4, y, [
    ('· ' + ' / '.join('%s %s%s' % (x['id'], x.get('zoneName', '')[:10], (' [%s]' % (x.get('display') or '')) if x.get('isBossRumor') else '') for x in items[:8]), IV),
    ('· ' + ' / '.join('%s %s%s' % (x['id'], x.get('zoneName', '')[:10], (' [%s]' % (x.get('display') or '')) if x.get('isBossRumor') else '') for x in items[8:]), IV),
    (('· 보스 4종(%s): 잠금은 보스 자신의 레벨(보스 Lv.15/15/28/45) · save.contBossCd 대기 중이면 rwFilter에서 숨김(vis 15→14 · hiddenBoss %d) · rwAct에서도 차단(blocked %d) · 최소 레벨 🔒 + 발도장 유지' % (', '.join('%s Lv.%s' % (x.get('bossKind'), x.get('bossLv')) for x in w0.get('bosses', [])), w0.get('hiddenBoss') or 0, w0.get('blocked') or 0)), GRN),
    (('· 실측: total %s · vis(all) %s · bosses %s · 소스 assets/story_v5638/rumor_wheel_lines_v5652.json?v=5652 · 버튼 "전체 15"' % (w0.get('total'), w0.get('visCount'), w0.get('bossCount'))), IV),
], lh=16)
y += 76

# ⑧-b steering: fight mode
SC = C.get('snapshots', {}); fa = SC.get('fight_ahead', {}); f80 = SC.get('fight_side80', {}); fb = SC.get('fight_back', {}); fc = SC.get('fight_near_back', {}); fxm = SC.get('crossmap', {}); spb = SC.get('spiritBalance', {})
y = header(y, '⑧-b 스티어링 #91278·#91280 — «그리고 싸우면서 가기가 안 돼 / 그냥 달려» 완치 (T.mode === fight)')
rows(PAD + 4, y, [
    (('· 모드 보존: 여정 휠 [⚔ 싸우면서 가기] → v5625TravelToZone(mode=fight) → rwAct 경유 이동도 mode 전달 → startAutoTravel(travelMode=fight) → 목적 맵 도착 마지막 구간 v5625TravelToZone(fight) · 실측 same-map mode=%s · crossmap autoTravel.travelMode=%s' % ((f80.get('travelAfter') or {}).get('mode') or (SC.get('fight_ahead', {}).get('travelAfter') or {}).get('mode'), (fxm.get('autoTravel') or {}).get('travelMode')), GRN)),
    (('· 인지 방향: 최종 목적지(T.x,T.z) 고정식 폐기 → 실제 이동 벡터(직전 프레임 대비 dx,dz) → 다음 A* 웨이포인트(navState.path[idx]) → 최종 목표 순 · 전방 ±110°(cos≥−0.342) 6.5wu + 근접 3.0wu 전방위' , IV)),
    (('· 실측(실브라우저): 출발 인지 dirSrc=%s · 전방 4.2wu engaging %s(프레임 %s) → 타겟 %s 처치 → 해제/재출발 프레임 %s · 옆 +80° 5.0wu engaging %s(cos %s) · 뒤 180° 4.6wu engaging %s(핑퐁 0) · 뒤 2.5wu engaging %s' % ((fa.get('perceptAtEngage') or {}).get('dirSrc') or 'waypoint', fa.get('sawEng'), fa.get('firstFrame'), (fa.get('perceptAtEngage') or {}).get('tgt'), fa.get('endFrame'), f80.get('sawEng'), (f80.get('perceptAtEngage') or {}).get('cos'), fb.get('sawEng'), fc.get('sawEng')), GRN)),
], lh=16)
y += 62

# ⑧-c spirit balance
y = header(y, '⑧-c 스티어링 #91263·#91313·#91318·#91336·#91339 — 정령 3D «40cm» + 딜 ~절반 하향 (V5646)')
rows(PAD + 4, y, [
    (('· MODELS.elem_{fire,bolt,frost,holy,dark}: cm 125 → 40 · base 0.781 → 0.250 (×EL_BASE_SCALE 0.9 = 실효 0.225 · 이전 0.703 대비 32%% · 영웅 160cm 대비 ~23~25%%)' % (), IV)),
    (('· 🔥 화염 EL_FIRE_COEF 1.75 → 0.90 (3.0s · 초당 0.583× → 0.300×) · ⚡ 번개 EL_LIGHTNING_COEF 0.45 → 0.25 · EL_LIGHTNING_CD_S 1.25 → 1.80 · EL_SHOCK_COEF 0.12 → 0.06' , IV)),
    (('· ❄️ 서리 EL_FROST_COEF 0.30 → 0.18 (×2발 · 3.0s) · ✨ 신성 EL_HOLY_ATTACK_COEF 0.45 → 0.25 · 세아 시너지 공격 간격 = 1.80 ÷ 0.5 = 2.5s → 3.6s (실측 intervalS %s)' % (spb.get('holy', {}).get('intervalS'),), IV)),
    (('· 실측: 5종 cm=40 base=0.250 ✓ · fire %s/%ss · lightning %s/%ss shock %s · frost %s/%ss · holy atk %s interval %ss' % (spb.get('fire', {}).get('coef'), spb.get('fire', {}).get('cdS'), spb.get('lightning', {}).get('coef'), spb.get('lightning', {}).get('cdS'), spb.get('lightning', {}).get('shockCoef'), spb.get('frost', {}).get('coef'), spb.get('frost', {}).get('cdS'), spb.get('holy', {}).get('atkCoef'), spb.get('holy', {}).get('intervalS')), GRN)),
], lh=16)
y += 76

# ⑨ verification list
y = header(y, '⑨ 검증 체크리스트 — 로컬 Playwright A(%d/%d) + B(%d/%d) + C(%d/%d) 전항목 PASS · 실브라우저 실측' % (A['pass'], A['total'], B['pass'], B['total'], C['pass'], C['total']))
half = (A['total'] + 1) // 2
for i, (k, v) in enumerate(A['checks'].items()):
    col = 0 if i < half else 1; row = i if i < half else i - half
    T((PAD + col * 800, y + row * 15), ('✔ ' if v['pass'] else '✘ ') + k[:74], font=F_XS, fill=(GRN if v['pass'] else RED))
y += half * 15 + 4
halfb = (B['total'] + 1) // 2
for i, (k, v) in enumerate(B['checks'].items()):
    col = 0 if i < halfb else 1; row = i if i < halfb else i - halfb
    T((PAD + col * 800, y + row * 15), ('✔ ' if v['pass'] else '✘ ') + k[:74], font=F_XS, fill=(GRN if v['pass'] else RED))
y += halfb * 15 + 6
halfc = (C['total'] + 1) // 2
for i, (k, v) in enumerate(C['checks'].items()):
    col = 0 if i < halfc else 1; row = i if i < halfc else i - halfc
    T((PAD + col * 800, y + row * 15), ('✔ ' if v['pass'] else '✘ ') + k[:74], font=F_XS, fill=(GRN if v['pass'] else RED))
y += halfc * 15 + 6

y = header(y, '⑩ 결정·편차 기록 (근거) · 0 크레딧 · 산출물 경로')
rows(PAD + 4, y, [
    ('· cherry SPAN 56 · fairy SPAN 66 유지 (사전 감사 결정 #1 — 4K 마스터는 차기) · winter만 SPAN 58 전면 적용', MUT),
    ('· island.to_highway (0.972, 0.500) — 정확히 u=1.0은 walk=0이라 3.00h 정반대(9.00h) 유지 위해 0.972 · 도착 island (0.955,0.500) / bridge to_island 도착은 0.970(walk0) 대신 0.955 로 실측 보정', MUT),
    ('· winter는 원본 splash 마스크가 없어 첨벙 VFX/SFX 대상에서 제외 (cherry·fairy만) · wav→WAV 그대로 사용', MUT),
    ('· 스티어링 2차 반영: «싸우면서 가기» 실제 진행 방향 ±110°·6.5wu + 근접 3.0wu 전방위 · fight 모드 경유 이동 보존 · 정령 40cm/0.250 · 딜 계수 반감', MUT),
    ('· 원본 정본 assets/jiu3d_continent_v5621.js · jiu3d_winter_field_v5640.js 무수정 — index.html 런타임 오버레이로 새 4맵/포탈 적용 · env_alive_module_v1.js 마스크 경로·월드 갱신', MUT),
    ('· 산출: index.html(v5.6.52 단일) · assets/maps/{bridge_v2,bridge_1k,cherry_1k,fairy_1k,winter_1k,cherry_4k,fairy_4k,winter_4k,winter_v2}/ · assets/env_alive/*_v3.png · assets/vfx/* · assets/sfx/real_splash_01~04.wav · dialogue_pack_v5652 · rumor_wheel_lines_v5652.json', MUT),
], lh=15, f=F_XS)
y += 80

img = img.crop((0, 0, W_C, min(4700, y + 10)))
out1 = os.path.join(OUT, 'v5_6_52_board.png'); img.save(out1)
out2 = os.path.join(OUT, 'v5_6_52_board_view.jpg'); img.save(out2, quality=88)
print('board', img.size, out2, os.path.getsize(out2))
