#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, json
from PIL import Image, ImageDraw, ImageFont
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = ROOT + '/shots_v5_6_54/_work/'
S = W + 'shots/'
OUT = ROOT + '/shots_v5_6_54/'
F = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
Fb = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf'
if not os.path.exists(Fb): Fb = F
def font(sz, bold=False): return ImageFont.truetype(Fb if bold else F, sz)
BW = 1600
PAD = 28
BG = (14, 18, 22); FG = (232, 226, 210); ACC = (255, 210, 120); DIM = (150, 162, 166); TEAL = (120, 235, 220)
sections = []
def sec(title, items, sub=''): sections.append((title, items, sub))

sec('1) 카리나 「영혼 수확」 AAA 마법진 각인 스윕 + 36룬(0.26~0.30m · ×0.50 / ×1.5=36개) + 영혼 연기 1드로우콜 (#92286 · #92300 · #92313)',
    [(S + 'sweep_island_01_inscribe.jpg', '① 0.47s 각인 스윕 — 12시→시계 360° 펜촉이 글자 쓰듯 (0→360°)', 496),
     (S + 'sweep_island_02_rise.jpg', '② 0.98s 각인 완료(360°) → 36룬 순차 점등·상승 시작', 496),
     (S + 'sweep_island_03_rise_smoke.jpg', '② 1.28s 상승 + 룬 뒤 에메랄드·자수정 영혼 연기 (Normal 1콜)', 496),
     (S + 'sweep_island_04_flutter.jpg', '③ 1.68s 벚꽃처럼 휘날림 (+ 스킬 4×4 플립북)', 496),
     (S + 'sweep_island_05_absorb.jpg', '④ 2.10s 2차 베지어 가속 수렴 → 카리나 흡수', 496),
     (S + 'sweep_island_06_absorb_late.jpg', '④ 2.50s 흡수 마무리 · 마법진 1.85→2.35s 페이드', 496)],
    '로컬 Playwright 실브라우저 · 실제 「영혼 수확」 스킬 발동(v5619HarvestSetup→probeCast) · debugHold 로 프레임 고정 캡처 · 판정 반경 sigilRadiusM = KARINA_HARVEST.radius 1.90m · 구 v5628RuneRing(9개)·karina_rune 중복 재생 0')
sec('1-b) 밝은 대교(br_plaza) vs 어두운 지하묘지 — 같은 모듈 · 같은 1.90m · 음영 언더레이(0.38)+발광(0.17) · 36룬 · 영혼 연기',
    [(S + 'sweep_bright_bridge_01_inscribe.jpg', '밝은 대교 0.47s 각인 스윕', 366),
     (S + 'sweep_bright_bridge_02_rise.jpg', '밝은 대교 0.97s — 36룬 상승', 366),
     (S + 'sweep_bright_bridge_03_rise_smoke.jpg', '밝은 대교 1.27s — 연기·룬 촘촘', 366),
     (S + 'sweep_bright_bridge_05_absorb.jpg', '밝은 대교 2.07s — 흡수', 366),
     (S + 'sweep_dark_catacomb_01_inscribe.jpg', '어두운 지하묘지 0.52s 각인', 366),
     (S + 'sweep_dark_catacomb_02_rise.jpg', '어두운 지하묘지 0.92s 상승', 366),
     (S + 'sweep_dark_catacomb_03_rise_smoke.jpg', '어두운 지하묘지 1.33s — 연기·룬', 366),
     (S + 'sweep_dark_catacomb_04_flutter.jpg', '어두운 지하묘지 1.63s 휘날림', 366)])
sec('2) ① 태초의 섬 재회 대사 40줄 — 베스·톰·보브 · 아린·이린·세아·카리나 (novice 12 / lighthouse 12 / tower_return 16)',
    [(S + 'chatter_novice.jpg', 'novice (Lv.1~10) — 베스 ir_01 · 태초 마을 NPC 말풍선', 760),
     (S + 'chatter_lighthouse.jpg', 'lighthouse (Lv.25 · 봉인 열쇠 · Lv.35 미만) — 베스 ir_13', 760),
     (S + 'chatter_lighthouse_bridge.jpg', 'lighthouse @ br_plaza (대교 C6 광장) — 동료 카리나 ir_23', 760),
     (S + 'chatter_tower_return.jpg', 'tower_return (Lv.35+ · 봉인 열쇠) — 베스 ir_25 「벌써 이렇게 컸나요?」', 760)],
    'band 우선순위 tower_return > lighthouse > novice · locationKey taecho_town / br_plaza / silver_city · 화면 안 화자만(NPC 말풍선이 미니맵·HUD 뒤로 끼지 않게) · pickNoRepeat(같은 화자 직전 대사 회피)·안 본 줄 우선·결정적 순환(Math.random 0) · save.v5654Reunion 영속 · 동료는 파티 말풍선')
sec('3) #92386·#92391 구 ①-보스룸(boss_island · 태초의 거석 제단) 단독 보스룸 폐지 — 고블린 족장은 ① 태초의 섬 오픈 필드 유지 · 라이브 실측',
    [(W + 'v5654_live_sweep_1280.png', 'LIVE v5.6.54 — 카리나 「영혼 수확」 AAA 마법진 + 36룬 (라이브 실측 t≈1.0s)', 760),
     (W + 'v5654_live_chatter_1280.png', 'LIVE v5.6.54 — ① 태초 마을 재회 대사 novice 베스 말풍선', 760)],
    '① 필드 포탈(portalZoneOk island=false)·미니맵 포탈 점·월드맵 sub(보스룸 문구 제거)·zone 텔레포트(null)·보스 결정 입장·보스 쿨 카드/던전 리스폰 줄에서 boss_island 제외 (② boss_catacomb 모르가스의 왕좌 유지) · goblin_chief Lv.10 유지 · ① 태초의 섬 오픈 필드 풀 4곳(orc_forest·mushroom·fairy_falls·north_meadow)')
metrics = [
 '■ 검증 지표 (로컬 Playwright 25/26 PASS · 라이브 GitHub Pages 12/12 PASS)',
 '· 버전/캐시: 타이틀·배지 v5.6.54 · ?v=5654 92곳(정적 90 + 동적 2) · ?v=5653 0 · 콘솔 0 · __errors 0 · 404 0 (짧은 스모크 PASS)',
 '· AAA 마법진: count 36 (24×1.5) · runeSizeM 0.26~0.30m (×0.50) · flutter 실측 0.2609~0.2989m · 링 반경 1.6124m(실측 1.6123~1.6124) · 원주 간격 0.2814m',
 '· 타임라인: sweep 0→0.90s(360°) · rise 0.25~1.45s · flutter 1.45~1.85s · absorb 1.85~2.65s · done 2.65s (실측 elapsed 2.6502/2.6668s) · stageLog 5단계 · absorbed 36',
 '· 영혼 연기(#92313): InstancedMesh 1드로우콜(NormalBlending · renderOrder 5) · opacity 실측 peak 0.278 (0.16~0.28) · 총 180모금(36×5) · 최대 동시 91(라이브)/84(로컬) · 수명 0.95~1.25s · 상승 0.22~0.46m 확산',
 '· 드로우콜: 마법진 base 1 + emit 1 + 룬 1 + 성광 1 + 영혼 연기 1 = 5콜 · 잔여 객체 0(완료 시 그룹 제거·dispose)',
 '· 판정 정합: sigilRadiusM = KARINA_HARVEST.radius 1.90m · 구 v5628RuneRing(9개)·karina_rune 중복 0 (runeRingSuppressed=true · runeId=null · petalActive=0) · petal_revive 유지(play/active/preset OK)',
 '· 재회 대사: 40줄(novice 12/lighthouse 12/tower_return 16) · 3구간 발동 PASS — novice ir_01(베스) / lighthouse ir_13(베스)+ir_23(카리나·br_plaza) / tower_return ir_25(베스 「벌써 이렇게 컸나요」) · pickNoRepeat 연속 3줄 상이',
 '· 재회 대사 연동: band priority tower_return(Lv.35+·열쇠/첨탑) > lighthouse(열쇠·Lv<35) > novice(Lv.1~10) · 위치 taecho_town/br_plaza/silver_city · 화면 안 화자만 · 저장 save.v5654Reunion(seen/lastBy/byBand)',
 '· ①-보스룸 폐지: portalOkIsland=false · 거석 제단 좌표(0.18182,0.29188) 3초 체류 → map=island 유지 · portalTag off · teleportIslandZone(boss_island)=null · bossCdKeys boss_island 0 (boss_catacomb 유지)',
 '· 고블린 족장: ENEMY_DEFS.goblin_chief Lv.10 · 이름 「고블린 족장」 유지 · ① 태초의 섬 오픈 필드 풀 4곳(mushroom·fairy_falls·north_meadow·orc_forest)',
 '· 라이브 12/12 PASS: index sha c75630f484615d43 일치 · 자산 4종 HTTP 200+sha(카리나 마법진 webp 1,734,168B · 재회 대사 JS) · 36룬/0.26~0.30/1.612/연기 0.278/5콜 완료 2.6502s · 콘솔 0·404 0·__errors 0',
 '· 로컬 25/26: 장시간(다맵·스샷 18컷) headless SwiftShader 세션 끝 WebGL 컨텍스트 해제 1건은 환경 아티팩트(짧은 스모크·라이브 0건)',
 '· Tripo 0 · images 0 · 0 크레딧 · 기준 origin/gh-pages 5f80028(v5.6.53) → e12bea3',
]
# ---------- layout ----------
meas = ImageDraw.Draw(Image.new('RGB', (10, 10)))
def wrap(text, fnt, maxw):
    out, cur = [], ''
    for ch in text:
        if ch == '\n':
            out.append(cur); cur = ''; continue
        if meas.textlength(cur + ch, font=fnt) > maxw:
            out.append(cur); cur = ch
        else: cur += ch
    out.append(cur); return out
blocks = []; y = 0
blocks.append(('head', None, 118)); y += 118
for title, items, sub in sections:
    tf = font(22, True); sf = font(15)
    tl = wrap('▶ ' + title, tf, BW - 2 * PAD)
    sl = wrap(sub, sf, BW - 2 * PAD) if sub else []
    h = 16 + len(tl) * 30 + (len(sl) * 21 + 6 if sl else 0) + 10
    lines, cur, cw = [], [], 0
    for it in items:
        w = it[2]
        add = w + (16 if cur else 0)
        if cur and cw + add > (BW - 2 * PAD): lines.append(cur); cur, cw = [], 0; add = w
        cur.append(it); cw += add
    if cur: lines.append(cur)
    for ln in lines:
        tot = sum(i[2] for i in ln) + 16 * (len(ln) - 1)
        sc = min(1.0, (BW - 2 * PAD) / tot)
        imax = 0
        for (p, cap, w) in ln:
            im = Image.open(p).convert('RGB'); ww = int(w * sc); hh = int(round(im.height * ww / im.width)); imax = max(imax, hh)
        h += imax + 8 + 44 + 12
    h += 22
    blocks.append(('sec', (title, items, sub, lines), h)); y += h
mf = font(16); ml = []
for m in metrics: ml += wrap(m, mf, BW - 2 * PAD)
blocks.append(('metrics', ml, 18 + len(ml) * 26 + 18)); y += blocks[-1][2]
canvas = Image.new('RGB', (BW, y + 8), BG); d = ImageDraw.Draw(canvas); yy = 0
for kind, payload, h in blocks:
    if kind == 'head':
        d.rectangle([0, 0, BW, 112], fill=(22, 28, 34))
        d.text((PAD, 18), '《JIU ONLINE》 3D · v5.6.54 검수 보드', font=font(34, True), fill=ACC)
        d.text((PAD, 66), '카리나 「영혼 수확」 AAA 마법진 각인 스윕 + 36룬(0.26~0.30m)·영혼 연기 1콜 · ① 태초의 섬 재회 대사 40줄 · 구 ①-보스룸 폐지 · 0 크레딧', font=font(15), fill=DIM)
        yy += h; continue
    if kind == 'sec':
        title, items, sub, lines = payload
        tf = font(22, True); sf = font(15); cf = font(14)
        cy = yy + 14
        for t in wrap('▶ ' + title, tf, BW - 2 * PAD): d.text((PAD, cy), t, font=tf, fill=ACC); cy += 30
        if sub:
            for t in wrap(sub, sf, BW - 2 * PAD): d.text((PAD, cy), t, font=sf, fill=TEAL); cy += 21
            cy += 6
        cy += 10
        for ln in lines:
            tot = sum(i[2] for i in ln) + 16 * (len(ln) - 1); sc = min(1.0, (BW - 2 * PAD) / tot)
            ims = []
            for (p, cap, w) in ln:
                im = Image.open(p).convert('RGB'); ww = int(w * sc); hh = int(round(im.height * ww / im.width)); ims.append((im.resize((ww, hh), Image.LANCZOS), cap, ww))
            imax = max(i[0].height for i in ims); xx = PAD
            for im, cap, ww in ims:
                canvas.paste(im, (xx, cy)); d.rectangle([xx, cy, xx + ww - 1, cy + im.height - 1], outline=(70, 80, 88))
                cly = cy + imax + 6
                for t in wrap(cap, cf, ww)[:2]: d.text((xx, cly), t, font=cf, fill=FG); cly += 20
                xx += ww + 16
            cy += imax + 8 + 44 + 12
        yy += h; continue
    if kind == 'metrics':
        d.rectangle([0, yy, BW, yy + h], fill=(20, 26, 30))
        cy = yy + 12
        for t in payload:
            d.text((PAD, cy), t, font=mf, fill=(FG if t.startswith('■') else (200, 206, 204))); cy += 24
        yy += h; continue
canvas.save(OUT + 'v5_6_54_board_view.jpg', quality=86, optimize=True)
print('board', canvas.size, os.path.getsize(OUT + 'v5_6_54_board_view.jpg'))
n = 4; ph = canvas.height // n
for i in range(n):
    c = canvas.crop((0, i * ph, BW, min(canvas.height, (i + 1) * ph + 60)))
    c.save(W + 'board_part%d.jpg' % (i + 1), quality=84)
    print('part', i + 1, c.size)
