#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
W = ROOT + '/shots_v5_6_53/_work/'
ATT = '/workspace/attachments/2027-01-02/'
OUT = ROOT + '/shots_v5_6_53/'
F = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
Fb = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf'
if not os.path.exists(Fb): Fb = F
def font(sz, bold=False): return ImageFont.truetype(Fb if bold else F, sz)
BW = 1600
PAD = 28
BG = (14, 18, 22); FG = (232, 226, 210); ACC = (255, 210, 120); DIM = (150, 162, 166); TEAL=(120,235,220)
sections = []   # list of (title, subtitle, [(imgpath, caption, width)])
def sec(title, items, sub=''): sections.append((title, items, sub))

sec('1) P0 #1 — 1.4 새 끝없는 대교: 모자이크(깍두기)·과확대·바다 보행 완치 (#91785 · #91796 · #91887 · #91890)',
    [(ATT + '3071-20bc618c2a57484ea6355113cd5317cc.jpg', 'BEFORE · 실기기 3071 (v5.6.52, 2048×1546) — 거대 화로·석판 · 우하단 흰/시안 깍두기(env_alive v3 물 오분류)', 760),
     (W + 'v5653_phone_plaza.jpg', 'AFTER · 실기기 동일 줌 (2048×1546) — SPAN 48.5→22(÷2.2) 1:1 · env v4 · 깍두기 0', 760)],
    '원인: ① 흰/시안 깍두기 = env_alive bridge_env_v3.png(1024×576) 색 휴리스틱이 상판·광장을 물로 오분류 → v4(walk 실루엣 기반)로 교체 ② SPAN 48.5 → 22 (원화 네이티브 1344×756, 영웅 대비 2.2× 과대) ③ 마스크 미로드 폴백 + 0.2초 가드 스윕')
sec('1-b) 대교 상판 1:1 체감 + AUTO 사냥 실전 (바다 위 몹/세아 0%)',
    [(W + 'v5653_phone_deck.jpg', 'AFTER 상판 (2048×1546) — 석판 ≈ 영웅 1/3 · 가로등 2.5m · 화로 1.2m', 760),
     (W + 'v5653_bridge_auto_1280.png', 'AUTO 45초 실전 (1280×720) — 누적 유닛 49 · walk=0 위반 0 · 바다 스폰 슬롯 0/50', 760)])
sec('1-c) env_alive v4 마스크 + X-ray HQ 정밀 실루엣 (#91796)',
    [(W + 'env_v4_preview.jpg', 'env v4 미리보기 — 물(청)은 상판 밖 근해만 · 난간 포말(흰) · 호박 화로 6기(불)', 760),
     (W + 'bridge_xray_overlay.jpg', 'X-ray HQ 실루엣 — 광장 난간 아치 2호(N/S) + 화로 12기 · walk=0∩>8 = 0px', 760)])
sec('2) 등대지기 Lv.25 문지기 (북쪽 발코니 앞 0.5000,0.3620) — Lv.25 미만 ???·비선공·무적 / 심연의 첨탑 1F Lv.35+ 봉인',
    [(W + 'v5653_boss_sealed_near_1280.png', 'Lv.20 접근 — 이름표 ??? · 보스바 ??? · 피해 0 (blocked 1)', 760),
     (W + 'v5653_boss_open_near_1280.png', 'Lv.25 — 이름표 Lv.25 등대지기 · 피해 정상 (HP 8200→7838)', 760)])
sec('3) 3대 휠 통일 (#91774) — 장비·물약·여정 같은 링 박스(min(74vh,560px)) · 반지름 31.2% · 물약 무테 · 여정 10칸',
    [(W + 'v5653_wheel_gear_1280.png', '장비 휠 — 박스 533 · R=166 (기준)', 496),
     (W + 'v5653_wheel_potion_1280.png', '물약 휠 — 박스 533 · R=166 · 원 테두리 제거(8px 금점만)', 496),
     (W + 'v5653_wheel_rumor_1280.png', '여정 휠 — 박스 533 · R=166 · 10노드 · 전체 15 유지', 496)])
sec('4) 마을 UX (#92151 · #92172 · #92198) — 수동 귀환 시 AUTO 일시정지 · 즉시 만피만엠 · 마을 NPC 칩(우하단, 마을에서만)',
    [(W + 'v5653_town_panel_1280.png', '태초 마을 — 우하단 "마을 안내" 칩 3개(베스·톰·보브) · 사냥터에선 숨김', 496),
     (W + 'v5653_npc_shop_open_1280.png', '칩 탭 → 도로 우선 도보 → 도착 시 상점 자동 오픈', 496),
     (W + 'v5653_worldmap_open_1280.png', '미니맵 탭 = 큰 지도(월드맵) 오픈 (#91921)', 496)])
sec('5) 성서의 꽃잎(개명) · 부활 꽃잎 소용돌이 VFX · 카리나 룬 · 세아 장판 v5 · 2시간 장판 휴식 (#91507) · 대교 CC0 앰비언스',
    [(W + 'v5653_petal_revive_mid_1280.png', 'sea_petal_revive_vfx — 부활 꽃잎 소용돌이 진행', 496),
     (W + 'v5653_karina_rune_mid_1280.png', '카리나 「영혼 수확」 룬 상승 프리셋', 496),
     (W + 'v5653_key_drop_1280.png', '등대지기 첫 처치 → 심연의 봉인 열쇠 획득', 496)])
metrics = [
 '■ 검증 지표 (로컬 Playwright · 실브라우저)',
 '· 버전/캐시: 타이틀·배지·시트킥커 v5.6.53 · ?v=5653 90곳 · 콘솔 0 · __errors 0 · 404 0',
 '· 대교: SPAN 22 (bgW 4359@1280 · scaleX 0.1608) · 마스크 loaded 4224×2376 walk 34.35% · NAV clear 13 · 가드 스윕 193회 3,728체크 bad 0/fixed 0',
 '· AUTO 45초 실전: 최대 동시 유닛 49 · walk=0 0건 · 스폰 슬롯 mask=0 0/50 · 강제 바다 텔레포트 → 가드 1회 스냅 복귀',
 '· env_alive v4: water 19.64% (근해만) · shore 2.65% · fire 0.13% (호박 6기) · X-ray HQ>8 3.38% · walk=0∩>8 = 0px',
 '· 등대지기: Lv.25 · HP 8,200 · ATK 40 · passive(비선공) · Lv.20 봉인(??? 표기·무적 blocked) / Lv.25 개방(피해 정상) / 첫 처치 키 드랍 save.v5653Tower.key=true',
 '· 3대 휠: 1280×720 링 533/R166 (장비=물약=여정) · 폰 1280×966 560/R175 (동일) · 여정 10노드 · 물약 투명 무테(pw-on 8px 금점)',
 '· 레벨 계단: 섬 1~10(슬라임1·고블린3·코볼트5·오크8·족장10) + 외곽 14~20(고대유적 14~17·북부성문 18~20) · 대교 15~20(입장15) · 지하묘지 15~25(입장15)',
 '· 부활 2시간: setAuraOff(7,200,000) → v5646.aura().resting=true · setFocus→aura_rest · auraHealNow 차단 · 잔여 HH:MM:SS · clear 후 복귀',
 '· 각인 정령 아이콘: setElement fire→frost → V5631_BY_ID.spirit_summon.icon = icon_spirit_fire→frost.webp?v=5653 (스킬 휠·도감 동기)',
 '· yLift: t=1.3s 0.168wu(0.43m) · 1.7s 0.336wu(0.86m) · 2.2s 0.191wu · 2.8s 0 (smoothstep) · 부활 성공 시 save.seaReviveAuraOffUntil=now+7,200,000',
 '· 마을: 도착 즉시 hp==hpMax·mp==mpMax (instantHeal) · 수동 귀환 후 AUTO 일시정지(wait.active) · NPC 칩 3개 도보 0.66wu 도착 → 상점 open',
 '· 앰비언스: bridge_ocean_loop.wav 10s + bridge_chains_accent.wav 8s 로드 성공 · mapOn=true · setNear 난간 근접도 연동 · 구 ogg 루프 중복 0',
 '· 라이브(GitHub Pages) 실측 11/11 PASS: index sha 9252502a3607f299 일치 · 자산 15종 200+sha · SPAN 22 · 등대지기 Lv.25 · 휠 533/166 · 콘솔 0·404 0·__errors 0',
 '· Tripo 0 · images 0 · 0 크레딧',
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
# first pass compute heights
blocks = []   # (kind, payload, height)
y = 0
blocks.append(('head', None, 118)); y += 118
for title, items, sub in sections:
    tf = font(22, True); sf = font(15); cf = font(14)
    tl = wrap('▶ ' + title, tf, BW - 2 * PAD)
    sl = wrap(sub, sf, BW - 2 * PAD) if sub else []
    h = 16 + len(tl) * 30 + (len(sl) * 21 + 6 if sl else 0) + 10
    rowims = []
    # rows of up to 2 or 3 images per line with widths already given
    lines, cur, cw = [], [], 0
    for it in items:
        w = it[2]
        add = w + (16 if cur else 0)
        if cur and cw + add > (BW - 2 * PAD): lines.append(cur); cur, cw = [], 0; add = w
        cur.append(it); cw += add
    if cur: lines.append(cur)
    for ln in lines:
        # scale line to fit BW-2PAD
        tot = sum(i[2] for i in ln) + 16 * (len(ln) - 1)
        sc = min(1.0, (BW - 2 * PAD) / tot)
        imax = 0
        for (p, cap, w) in ln:
            im = Image.open(p).convert('RGB'); ww = int(w * sc); hh = int(round(im.height * ww / im.width)); imax = max(imax, hh)
        h += imax + 8 + 44 + 12
    h += 22
    blocks.append(('sec', (title, items, sub, lines), h)); y += h
mf = font(16)
ml = []
for m in metrics:
    ml += wrap(m, mf, BW - 2 * PAD)
blocks.append(('metrics', ml, 18 + len(ml) * 26 + 18)); y += blocks[-1][2]
# render
canvas = Image.new('RGB', (BW, y + 8), BG); d = ImageDraw.Draw(canvas)
yy = 0
for kind, payload, h in blocks:
    if kind == 'head':
        d.rectangle([0, 0, BW, 112], fill=(22, 28, 34))
        d.text((PAD, 18), '《JIU ONLINE》 3D · v5.6.53 검수 보드', font=font(34, True), fill=ACC)
        d.text((PAD, 66), 'P0 대교 완치(모자이크·1:1 스케일·바다 보행 0%) · 3대 휠 통일 · 성서의 꽃잎 · 부활 꽃잎 VFX · 2시간 장판 휴식 · CC0 앰비언스 · 등대지기 Lv.25 · 마을 UX · 레벨 계단 · 0 크레딧', font=font(15), fill=DIM)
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
canvas.save(OUT + 'v5_6_53_board_view.jpg', quality=86, optimize=True)
print('board', canvas.size, os.path.getsize(OUT + 'v5_6_53_board_view.jpg'))
# split into parts for eyes-on review
n = 4; ph = canvas.height // n
for i in range(n):
    c = canvas.crop((0, i * ph, BW, min(canvas.height, (i + 1) * ph + 40)))
    c.save(W + 'board_part%d.jpg' % (i + 1), quality=84)
    print('part', i + 1, c.size)
