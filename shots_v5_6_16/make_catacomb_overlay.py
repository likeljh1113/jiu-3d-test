#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""②-1 예배당 난간 우회 실주행 궤적 오버레이 — raw/v5616_catacomb_follow_1280.png + catacomb_traj.json → raw/v5616_catacomb_path_1280.png"""
import json, math
from PIL import Image, ImageDraw, ImageFont
OUT='/workspace/work/jiu-3d-test-ghpages/shots_v5_6_16'; RAW=f'{OUT}/raw'
FONT='/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
def F(sz): return ImageFont.truetype(FONT, sz)
d=json.load(open(f'{OUT}/catacomb_traj.json',encoding='utf-8'))
R=json.load(open(f'{OUT}/verify_v5616_report.json',encoding='utf-8'))
fo=R['data']['follow']
sc=d['screen']; lead=d['leadScreen']; end=d['endScreen']
im=Image.open(f'{RAW}/v5616_catacomb_follow_1280.png').convert('RGBA')
ov=Image.new('RGBA', im.size, (0,0,0,0)); dr=ImageDraw.Draw(ov)
pts=[(p['sx'], p['sy']) for p in sc]
# 직선(벽/난간 가로지름) — 빨강 점선
def dashed(dr, a, b, fill, w=4, dash=12, gap=9):
    x0,y0=a; x1,y1=b; L=math.hypot(x1-x0, y1-y0)
    n=int(L/(dash+gap))+1
    for i in range(n):
        t0=i*(dash+gap)/L; t1=min(1.0, t0+dash/L)
        if t0>=1: break
        dr.line([(x0+(x1-x0)*t0, y0+(y1-y0)*t0), (x0+(x1-x0)*t1, y0+(y1-y0)*t1)], fill=fill, width=w)
dashed(dr, pts[0], (lead['x'], lead['y']), (255, 90, 100, 235), 4)
# A* 실제 궤적 — 흰 테두리 + 청록 실선
if len(pts) > 1:
    dr.line(pts, fill=(6, 10, 14, 235), width=11, joint='curve')
    dr.line(pts, fill=(120, 250, 220, 255), width=6, joint='curve')
# started / arrived
sx, sy = pts[0]; ex, ey = pts[-1]
dr.ellipse([sx-11, sy-11, sx+11, sy+11], fill=(120, 250, 220, 255), outline=(6, 10, 14, 255), width=3)
dr.ellipse([lead['x']-16, lead['y']-16, lead['x']+16, lead['y']+16], outline=(242, 206, 110, 255), width=4)
dr.ellipse([end['x']-8, end['y']-8, end['x']+8, end['y']+8], fill=(242, 206, 110, 255), outline=(6, 10, 14, 255), width=2)
# legend
L=[f"②-1 예배당 석조 난간 — 직선(빨강 점선)은 난간에 막힘",
   f"공식 A* 경로(청록 실선): 동료 {fo['seconds']}초 실주행 · 이동 {fo['travel']}m / 직선 {fo['straight']}m",
   f"A* {fo['statsAfter']['astar']}회 · stuck {fo['statsAfter']['stuck']} · escape {fo['statsAfter']['escape']} · 최종 거리 {fo['finalDist']}m 합류",
   "리더 수동 이동도 9.0초 우회 도착 (이동 7.94m · stuck 0)"]
pad=10; lh=22; bw=max(int(dr.textlength(t, font=F(16))) for t in L)+pad*2; bh=len(L)*lh+pad*2
x0, y0 = 14, 720-14-bh
dr.rounded_rectangle([x0, y0, x0+bw, y0+bh], radius=10, fill=(6, 10, 14, 232), outline=(120, 250, 220, 220), width=2)
for i, t in enumerate(L):
    dr.text((x0+pad, y0+pad+i*lh), t, font=F(16), fill=(232, 240, 236, 255) if i else (143, 245, 214, 255))
out=Image.alpha_composite(im, ov).convert('RGB')
out.save(f'{RAW}/v5616_catacomb_path_1280.png')
print('overlay saved', out.size, 'bw', bw)
