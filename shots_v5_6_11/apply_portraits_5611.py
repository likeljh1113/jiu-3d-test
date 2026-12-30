#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.11 동반 작업 — 3D 헤드샷 초상화 29장 → LoL급 2D 초상화 29장 전원 교체 (0 크레딧)
  · 백업: assets/portraits/*.webp → shots_v5_6_11/backup/portraits_3d/ (원본 보존)
  · 변환: 1024 PNG → 400×400 RGB WebP (quality 89 · method 6)
      파일럿 5종: art_20261230_portraits_2d_pilot_5/pilot_0X_<key>.png
      나머지 24종: art_20261230_portraits_2d_rest_24/p2d_<key>.png
  · 검증: 29/29 전수 일치 (missing 0 · extra 0) · 전부 400×400 RGB WebP · 백업 29장 보존"""
import os, glob, json, shutil, hashlib, time
from PIL import Image

ROOT = '/workspace/work/jiu-3d-test-ghpages'
PORT_DIR = f'{ROOT}/assets/portraits'
BACK = f'{ROOT}/shots_v5_6_11/backup/portraits_3d'
PILOT = '/workspace/work/aden-idle-rpg/art_20261230_portraits_2d_pilot_5'
REST = '/workspace/work/aden-idle-rpg/art_20261230_portraits_2d_rest_24'
OUT_JSON = f'{ROOT}/shots_v5_6_11/portraits_v5611_report.json'
SIZE = 400; Q = 89

os.makedirs(BACK, exist_ok=True)
old_files = sorted(glob.glob(f'{PORT_DIR}/*.webp'))
old_keys = {os.path.splitext(os.path.basename(p))[0] for p in old_files}
rep = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'backup': {}, 'converted': {}, 'checks': {}}

# 1) 백업 (원본이 아직 3D 헤드샷일 때 1회만 — 이미 백업이 있으면 덮지 않는다)
for p in old_files:
    b = os.path.join(BACK, os.path.basename(p))
    if not os.path.exists(b):
        shutil.copy2(p, b)
    rep['backup'][os.path.basename(p)] = {'bytes': os.path.getsize(b), 'sha': hashlib.sha256(open(b, 'rb').read()).hexdigest()[:16]}

# 2) 소스 맵 구성 — 파일럿 5 + 나머지 24
src = {}
for fn in sorted(glob.glob(f'{PILOT}/pilot_*.png')):
    key = os.path.splitext(os.path.basename(fn))[0].split('_', 2)[2]   # pilot_01_seiren → seiren
    src[key] = fn
for fn in sorted(glob.glob(f'{REST}/p2d_*.png')):
    key = os.path.splitext(os.path.basename(fn))[0][4:]                # p2d_<key>
    src[key] = fn

missing = sorted(old_keys - set(src)); extra = sorted(set(src) - old_keys)
rep['checks']['source_keys'] = len(src); rep['checks']['old_keys'] = len(old_keys)
rep['checks']['missing'] = missing; rep['checks']['extra'] = extra

# 3) 변환 & 덮어쓰기
for key, fn in sorted(src.items()):
    if key not in old_keys:
        continue
    im = Image.open(fn).convert('RGB')
    if im.size != (SIZE, SIZE):
        im = im.resize((SIZE, SIZE), Image.LANCZOS)
    out = f'{PORT_DIR}/{key}.webp'
    im.save(out, 'WEBP', quality=Q, method=6)
    rep['converted'][key] = {'src': os.path.relpath(fn, '/workspace/work'), 'bytes': os.path.getsize(out), 'sha': hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16]}

# 4) 검수 — 결과 파일 전부 400×400 RGB WebP 인지
bad = []
for key in sorted(src):
    out = f'{PORT_DIR}/{key}.webp'
    if not os.path.exists(out): bad.append(key + ':missing'); continue
    im = Image.open(out)
    if im.format != 'WEBP' or im.size != (SIZE, SIZE) or im.mode != 'RGB': bad.append('%s:%s/%s/%s' % (key, im.format, im.size, im.mode))
new_keys = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(f'{PORT_DIR}/*.webp')}
rep['checks']['after_keys'] = len(new_keys)
rep['checks']['bad_format'] = bad
rep['checks']['backup_count'] = len(glob.glob(f'{BACK}/*.webp'))
rep['checks']['all_match'] = (not missing and not extra and not bad and len(new_keys) == 29 and rep['checks']['backup_count'] == 29)
rep['checks']['changed_vs_backup'] = sum(1 for k in rep['converted'] if rep['converted'][k]['sha'] != rep['backup'].get(k + '.webp', {}).get('sha'))
json.dump(rep, open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('all_match=%s src=%d old=%d after=%d backup=%d changed=%d missing=%s extra=%s bad=%s' % (
    rep['checks']['all_match'], len(src), len(old_keys), len(new_keys), rep['checks']['backup_count'], rep['checks']['changed_vs_backup'], missing, extra, bad[:4]))
