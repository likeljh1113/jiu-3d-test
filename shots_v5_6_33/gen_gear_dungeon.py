#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.33 — 장비·강화석(주문서) 던전 1~5층 (6×6 미궁) 게임 자산 생성 (0 크레딧).
원본(읽기 전용):
  · 원화: work/aden-idle-rpg/map_gear_dungeon_1to5_art_20270101/_work/native_1344x756/floor_N_native_1344x756.png
  · 청사진: work/aden-idle-rpg/map_gear_dungeon_1to5_maze_20270101/gear_maze_spec.py + verify_report.json
출력:
  · work/jiu-3d-test-ghpages/assets/maps/gear_f{1..5}/ (tile 36장 webp · walkable_mask.png · shade_occl_mask.png · minimap.jpg · mask_meta.json)
  · work/jiu-3d-test-ghpages/assets/jiu3d_gear_dungeon_v5633.js
"""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, '..'))
SPEC_DIR = '/workspace/work/aden-idle-rpg/map_gear_dungeon_1to5_maze_20270101'
ART_DIR = '/workspace/work/aden-idle-rpg/map_gear_dungeon_1to5_art_20270101/_work/native_1344x756'
sys.path.insert(0, SPEC_DIR)
import gear_maze_spec as SPEC

K = 4
WM, HM = 1344, 756
W, H = WM * K, HM * K
TW, TH = W // 6, H // 6   # 896 × 504

FLOOR_POOL = {
    'f1': {'dwarf_raider': 420, 'imp_blacksmith': 320, 'silverweb_spinner': 180},
    'f2': {'lizardman_spearman': 420, 'mist_fae': 220, 'imp_blacksmith': 200, 'crystal_sprite': 160},
    'f3': {'abyssal_troll': 420, 'briar_golem': 240, 'crystal_sprite': 200, 'cursed_knight': 40},
    'f4': {'abyssal_troll': 360, 'briar_golem': 280, 'crystal_sprite': 200, 'lizardman_spearman': 160, 'cursed_knight': 40},
    'f5': {'abyssal_troll': 320, 'briar_golem': 260, 'crystal_sprite': 220, 'mist_fae': 180, 'cursed_knight': 40},
}
FLOOR_SHORT = {'f1': '무기고 석실', 'f2': '청금 대장간', 'f3': '핏빛 연단실', 'f4': '흑요석 전당', 'f5': '성광 신기 금고'}
NEXT_LABEL = {'f1': '2층 계단 포탈', 'f2': '3층 계단 포탈', 'f3': '4층 계단 포탈', 'f4': '5층 계단 포탈', 'f5': '성광 대문 포탈 (→ ③ 백은의 성채)'}


def build_shade(mask_arr):
    walk = mask_arr > 127
    dist_floor = ndimage.distance_transform_edt(~walk).astype(np.float32)
    shade = np.clip(1.0 - dist_floor / (8 * K), 0, 1) ** 1.6 * 36.0
    shade[~walk] = 0
    return np.clip(shade, 0, 255).astype(np.uint8)


def compose(art_img, mask_arr, shade_arr, outdir):
    img = art_img.resize((W, H), Image.LANCZOS)
    for r in range(6):
        for c in range(6):
            img.crop((c * TW, r * TH, (c + 1) * TW, (r + 1) * TH)).save(os.path.join(outdir, 'tile_r%d_c%d.webp' % (r, c)), 'WEBP', quality=88, method=4)
    img.resize((512, 288), Image.LANCZOS).save(os.path.join(outdir, 'minimap.jpg'), 'JPEG', quality=88)
    Image.fromarray(mask_arr, 'L').save(os.path.join(outdir, 'walkable_mask.png'), optimize=True)
    sh = shade_arr.copy(); sh[mask_arr <= 127] = 0
    Image.fromarray(sh, 'L').save(os.path.join(outdir, 'shade_occl_mask.png'), optimize=True)


def main():
    floors = SPEC.build_all()
    report_v = json.load(open(os.path.join(SPEC_DIR, 'verify_report.json'), encoding='utf-8'))
    MAPS = {}; keys = []; fog = {}; stats_out = {}
    for i, f in enumerate(floors):
        key = f.key; mkey = 'gear_' + key
        keys.append(mkey); fog[mkey] = 1050
        outdir = os.path.join(GAME, 'assets', 'maps', mkey); os.makedirs(outdir, exist_ok=True)
        vr = report_v[key]

        wm = SPEC.walkable_mask(f)                       # 756×1344 bool
        mask_arr = np.repeat(np.repeat(wm.astype(np.uint8) * 255, K, axis=0), K, axis=1)
        # v5.6.33: 16px 이하 미세 고립 조각(차단 소품 경계 잔여) 제거 → 연결 컴포넌트 1개 보장
        _lab, _n = ndimage.label(mask_arr > 127)
        if _n > 1:
            _sz = ndimage.sum(mask_arr > 127, _lab, range(1, _n + 1))
            for _i, _s in enumerate(_sz):
                if _s < 200:
                    mask_arr[_lab == (_i + 1)] = 0
        shade_arr = build_shade(mask_arr)
        art = Image.open(os.path.join(ART_DIR, 'floor_%d_native_1344x756.png' % f.num)).convert('RGB')
        compose(art, mask_arr, shade_arr, outdir)

        meta = {"map": mkey, "mask_px": [W, H], "grid": {"cols": 6, "rows": 6}, "world_px": [14784, 8316],
                "invariant": "walk=0 & shade>8 == 0 px",
                "source": "map_gear_dungeon_1to5_maze_20270101/gear_maze_spec.py + map_gear_dungeon_1to5_art_20270101 (v5.6.33)"}
        json.dump(meta, open(os.path.join(outdir, 'mask_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)

        walk = mask_arr > 127
        camps = vr['camps']
        camp_list = [{'u': round(c['x'] / WM, 5), 'v': round(c['y'] / HM, 5), 'size': 3 if j % 11 == 0 else 2} for j, c in enumerate(camps)]

        e = f.entry
        room_entry = next((r for r in f.rooms if r['key'] == 'entry'), f.rooms[0])
        rx0, ry0, rx1, ry1 = room_entry['rect']; rcx, rcy = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        spx = e['pt'][0] + (rcx - e['pt'][0]) * 0.30; spy = e['pt'][1] + (rcy - e['pt'][1]) * 0.30
        sx, sy = int(spx * K), int(spy * K)
        if not walk[min(H - 1, sy), min(W - 1, sx)]:
            idx = ndimage.distance_transform_edt(~walk, return_distances=False, return_indices=True)
            sy, sx = idx[0][sy, sx], idx[1][sy, sx]; spx, spy = sx / K, sy / K
        spawn = [round(spx / WM, 5), round(spy / HM, 5)]
        ptx, pty = f.portal_pt; portal_uv = [round(ptx / WM, 5), round(pty / HM, 5)]

        lv_txt = vr['mobs']
        try:
            a, b = lv_txt.replace('Lv.', '').split('~'); lvMin, lvMax = int(a.strip()), int(b.strip())
        except Exception:
            lvMin, lvMax = 28, 36
        lv_req = int(str(vr['level']).replace('Lv.', '').replace('+', '') or 30)
        zone = {'id': mkey, 'code': key.upper(), 'name': f.title, 'short': FLOOR_SHORT[key],
                'lvMin': lvMin, 'lvMax': lvMax, 'lvReq': lv_req,
                'anchors': [spawn, portal_uv] + [[c['u'], c['v']] for c in camp_list[:10]],
                'spawn': spawn, 'pool': FLOOR_POOL[key], 'camps': camp_list}
        tgt = 'gear_' + floors[i + 1].key if i + 1 < len(floors) else 'silver_citadel'
        if i + 1 < len(floors):
            nf = floors[i + 1]; ne = nf.entry; nr = next(r for r in nf.rooms if r['key'] == 'entry'); nx0, ny0, nx1, ny1 = nr['rect']
            ncx, ncy = (nx0 + nx1) / 2, (ny0 + ny1) / 2
            nspx = ne['pt'][0] + (ncx - ne['pt'][0]) * 0.30; nspy = ne['pt'][1] + (ncy - ne['pt'][1]) * 0.30
            arr = {'map': tgt, 'u': round(nspx / WM, 5), 'v': round(nspy / HM, 5)}
        else:
            arr = {'map': 'silver_citadel', 'u': 0.32438, 'v': 0.45455}
        portals = [{'id': 'to_' + tgt, 'kind': 'boundary', 'target': tgt, 'u': portal_uv[0], 'v': portal_uv[1], 'r': 520,
                    'label': '%d층 · %s' % (f.num, NEXT_LABEL[key]), 'arrive': arr}]
        MAPS[mkey] = {'key': mkey, 'jsonKey': mkey, 'idx': '%d층' % f.num, 'name': '장비·강화석 던전 %d층 · %s' % (f.num, f.title), 'short': FLOOR_SHORT[key],
                      'W': 14784, 'H': 8316, 'SPAN': 36.0, 'cols': 6, 'rows': 6,
                      'asset': 'assets/maps/%s/' % mkey, 'mmSrc': 'assets/maps/%s/minimap.jpg' % mkey,
                      'maskW': W, 'maskH': H, 'navDS': 12, 'navClear': 10, 'fog': 1050,
                      'spawn': spawn, 'zones': [zone], 'bosses': [], 'safeZones': [], 'portals': portals,
                      'dungeon': True, 'dungeonKind': 'gear', 'floorNum': f.num, 'floorTitle': f.title,
                      'lvReq': lv_req, 'lvBand': lv_txt, 'theme': vr.get('theme'), 'drops': vr.get('drops'), 'routeDirs': vr.get('route_dirs')}

        lab, ncomp = ndimage.label(walk)
        sizes = ndimage.sum(walk, lab, range(1, ncomp + 1))
        over = int(((mask_arr <= 127) & (shade_arr > 8)).sum())
        stats_out[mkey] = {'walk_pct': round(float(walk.mean()) * 100, 1), 'components': int(ncomp),
                           'largest_share': round(float(max(sizes) / sum(sizes)) * 100, 2),
                           'invariant_overlap_px': over, 'camps': len(camp_list), 'slots': sum(c['size'] for c in camp_list),
                           'spawn': spawn, 'spawn_walk': bool(walk[min(H - 1, int(spawn[1] * H)), min(W - 1, int(spawn[0] * W))]),
                           'portal': portal_uv, 'lvMin': lvMin, 'lvMax': lvMax, 'lvReq': lv_req}
        print(mkey, stats_out[mkey], flush=True)

    js = ('/* 《JIU ONLINE》 3D v5.6.33 — 장비·강화석(주문서) 던전 1~5층 (6×6 미궁 · 실제 원화 5장) 통합 데이터 (0 크레딧 생성)\n'
          '   keys: gear_f1..gear_f5 · 각 층 1존 · 캠프 34/34/34/33/33 · 입구→포탈 동선 그대로 */\n'
          'window.JIU_GEAR = ' + json.dumps({'version': 'v5633', 'keys': keys, 'fog': fog, 'maps': MAPS}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    open(os.path.join(GAME, 'assets', 'jiu3d_gear_dungeon_v5633.js'), 'w', encoding='utf-8').write(js)
    json.dump(stats_out, open(os.path.join(HERE, 'gear_gen_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('js bytes', len(js.encode('utf-8')))


if __name__ == '__main__':
    main()
