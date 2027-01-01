#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 asset copy (0 크레딧 · images 0 · Tripo 0) — 신규 스킬 15종 시트/아이콘 + 화룡 GLB + 발광 셰이더 스니펫 + 인페르노 아이콘 로컬 합성"""
import os, shutil, hashlib
from PIL import Image, ImageDraw

ADEN = '/workspace/work/aden-idle-rpg'
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
VFX = ROOT + '/assets/vfx'
ICO = ROOT + '/assets/icons'

manifest = []

def cp(src, dst, tag):
    shutil.copyfile(src, dst)
    h = hashlib.sha256(open(dst, 'rb').read()).hexdigest()[:16]
    manifest.append((tag, os.path.relpath(dst, ROOT), os.path.getsize(dst), h))
    print('copied', tag, os.path.relpath(dst, ROOT), os.path.getsize(dst), h)

SHEETS = [
    ('assassin_new_3_skills', 'reverse_slash_4x4_sheet.webp'),
    ('assassin_new_3_skills', 'venom_fang_4x4_sheet.webp'),
    ('assassin_new_3_skills', 'backstep_ambush_4x4_sheet.webp'),
    ('archer_new_3_skills', 'rapid_shot_4x4_sheet.webp'),
    ('archer_new_3_skills', 'fire_arrow_4x4_sheet.webp'),
    ('archer_new_3_skills', 'gale_arrow_4x4_sheet.webp'),
    ('mage_new_3_skills', 'arcane_bolt_4x4_sheet.webp'),
    ('mage_new_3_skills', 'frost_spike_4x4_sheet.webp'),
    ('mage_new_3_skills', 'arcane_burst_4x4_sheet.webp'),
    ('common_extra_batch_a', 'overhead_cleave_4x4_sheet.webp'),
    ('common_extra_batch_a', 'cross_scratch_4x4_sheet.webp'),
    ('common_extra_batch_a', 'fan_shot_4x4_sheet.webp'),
    ('common_extra_batch_b', 'common_arcane_pulse_sheet_4x4.webp'),
    ('common_extra_batch_b', 'common_spear_sweep_sheet_4x4.webp'),
    ('skill_inferno_4x4', 'inferno_4x4_sheet.webp'),
]
for folder, fn in SHEETS:
    cp(f'{ADEN}/art_20270101_{folder}/{fn}', f'{VFX}/{fn}', 'sheet')

ICONS = [
    ('assassin_new_3_skills', 'icon_reverse.webp'),
    ('assassin_new_3_skills', 'icon_venom.webp'),
    ('assassin_new_3_skills', 'icon_ambush.webp'),
    ('archer_new_3_skills', 'icon_rapid.webp'),
    ('archer_new_3_skills', 'icon_fire_arrow.webp'),
    ('archer_new_3_skills', 'icon_gale.webp'),
    ('mage_new_3_skills', 'icon_arcane_bolt.webp'),
    ('mage_new_3_skills', 'icon_frost_spike.webp'),
    ('mage_new_3_skills', 'icon_arcane_burst.webp'),
    ('common_extra_batch_a', 'icon_overhead_cleave.webp'),
    ('common_extra_batch_a', 'icon_cross_scratch.webp'),
    ('common_extra_batch_a', 'icon_fan_shot.webp'),
    ('common_extra_batch_b', 'icon_common_arcane_pulse.webp'),
    ('common_extra_batch_b', 'icon_common_spear_sweep.webp'),
]
for folder, fn in ICONS:
    cp(f'{ADEN}/art_20270101_{folder}/icons/{fn}', f'{ICO}/{fn}', 'icon')

# 인페르노 아이콘 — 정점 프레임 f10 (4×4 시트 row2 col2) 로컬 합성 · 0 크레딧
sheet = Image.open(f'{ADEN}/art_20270101_skill_inferno_4x4/inferno_4x4_sheet.webp').convert('RGBA')
cell = 256
i = 10
cx = (i % 4) * cell; cy = (i // 4) * cell
f10 = sheet.crop((cx, cy, cx + cell, cy + cell))
# 어두운 화산 암반 배경 (블리자드 아이콘과 같은 방식 — 짙은 단색 + 미세 비네트)
bg = Image.new('RGB', (cell, cell), (13, 8, 7))
px = bg.load()
for y in range(cell):
    for x in range(cell):
        dx = (x - 128) / 128.0; dy = (y - 128) / 128.0
        r = min(1.0, (dx * dx + dy * dy) ** 0.5)
        k = 1.0 - 0.55 * r * r
        px[x, y] = (int(26 * k + 6), int(15 * k + 4), int(11 * k + 4))
icon = bg.convert('RGBA')
icon.alpha_composite(f10)
icon = icon.convert('RGB')
out = f'{ICO}/icon_inferno.webp'
icon.save(out, 'WEBP', lossless=True, quality=100)
h = hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16]
manifest.append(('icon_composed', 'assets/icons/icon_inferno.webp', os.path.getsize(out), h))
print('composed icon_inferno.webp', icon.size, os.path.getsize(out), h)

# 화룡 GLB + 발광 셰이더 스니펫
cp(f'{ADEN}/tripo_20270101_fire_dragon_boss/opt/fire_dragon_h35_opt.glb', f'{ROOT}/assets/fire_dragon_h35_opt.glb', 'glb')
cp(f'{ADEN}/preview_20270101_fire_dragon_emissive/fire_dragon_emissive_snippet.js', f'{ROOT}/assets/jiu3d_fire_dragon_emissive_v5642.js', 'emissive_js')

import json
json.dump([{'tag': t, 'path': p, 'bytes': b, 'sha256_16': h} for t, p, b, h in manifest],
          open(os.path.dirname(os.path.abspath(__file__)) + '/assets_manifest_v5642.json', 'w'), ensure_ascii=False, indent=1)
print('files', len(manifest))
