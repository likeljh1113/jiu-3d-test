#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.21 — continent 정본(continent_portals_v1.json · continent_spawns_v1.json) → assets/jiu3d_continent_v5621.js (0 크레딧)"""
import json, re, os

SRC = '/workspace/work/aden-idle-rpg'
ROOT = '/workspace/work/jiu-3d-test-ghpages'
portals_doc = json.load(open(f'{SRC}/continent_prep_a_20261231/continent_portals_v1.json', encoding='utf-8'))
spawns_doc = json.load(open(f'{SRC}/continent_spawns_v1/continent_spawns_v1.json', encoding='utf-8'))
idx_html = open(f'{ROOT}/index.html', encoding='utf-8').read()
old_defs = set(re.findall(r'^  ([a-z_0-9]+): \{ name: ', idx_html, re.M))
print('existing ENEMY_DEFS:', len(old_defs))

# engine key ↔ spawn json key
MAPS = [
    ('island',         'island',  '①',   '태초의 섬',      '태초 섬',   'assets/maps/island_v2/',   'assets/maps/island_v2/minimap.jpg',   4224, 2376, 12, 4,  [0.5, 0.87236]),
    ('bridge',         'bridge',  '1.4', '끝없는 대교',    '끝없는 대교', 'assets/maps/bridge_v1/',   'assets/maps/bridge_v1/minimap.jpg',   4224, 216,  6,  4,  [0.03, 0.5463]),
    ('highway',        'gateway', '1.5', '관문길',         '관문길',    'assets/maps/gateway_v4/',  'assets/maps/gateway_v4/minimap.jpg',  4224, 2376, 12, 4,  [0.02583, 0.8371]),
    ('silver_citadel', 'silver',  '③',   '백은의 성채',    '백은 성채',  'assets/maps/silver_v4/',   'assets/maps/silver_v4/minimap.jpg',   4224, 2376, 12, 4,  [0.32438, 0.45455]),
    ('cherry_path',    'cherry',  '3.5', '벚꽃길',         '벚꽃길',    'assets/maps/cherry_v3/',   'assets/maps/cherry_v3/minimap.jpg',   1792, 5040, 8,  10, [0.5022, 0.9841]),
    ('fairy_forest',   'fairy',   '④',   '요정의 안개숲',  '안개숲',   'assets/maps/fairy_v2/',    'assets/maps/fairy_v2/minimap.jpg',    5376, 3024, 12, 10, [0.5082, 0.8598]),
]

def clean_name(n):
    n = n.split(' (')[0]
    n = n.split(' — ')[0]
    return n.strip()

out_maps = {}
all_kinds = set()
for ekey, jkey, idx, name, short, adir, mm, mw, mh, navds, navclr, spawn in MAPS:
    jm = spawns_doc['maps'][jkey]
    W, H = jm['world_px']
    cols = jm['grid']['cols']; rows = jm['grid']['rows']
    fog = jm['fogOfWar']['visionRadiusWorldPx']
    zones = []
    for z in jm['zones']:
        if z.get('kind') != 'hunt':
            continue
        zid = z['id']
        if ekey == 'highway' and zid == 'ruins':
            zid = 'gw_ruins'
        nm = clean_name(z['name'])
        sh = nm if len(nm) <= 12 else nm.split(' · ')[0]
        pool = {}
        for p in z['pool']:
            pool[p['kind']] = p['weight']
            all_kinds.add(p['kind'])
        camps = [{'u': round(c['uv'][0], 5), 'v': round(c['uv'][1], 5), 'size': c['size']} for c in z['camps']]
        anchors = [[c['u'], c['v']] for c in camps]
        if not anchors:
            anchors = [[round(c['world_px'][0] / W, 5), round(c['world_px'][1] / H, 5)] for c in z['camps']]
        zones.append({'id': zid, 'code': z['code'], 'name': nm, 'short': sh,
                      'lvMin': z['level']['min'], 'lvMax': z['level']['max'],
                      'anchors': anchors, 'spawn': anchors[0], 'pool': pool, 'camps': camps})
    bosses = []
    for b in jm.get('bosses', []):
        kind = b['monster']
        all_kinds.add(kind)
        bx, by = b['world_px']
        if ekey == 'island' and kind == 'kartoon':
            continue   # 보스룸(별도 맵 boss_island) 유지 — 필드 보스는 goblin_warchief
        bosses.append({'kind': kind, 'name': b['name'], 'role': b['role'], 'zone': b.get('zone'),
                       'u': round(bx / W, 5), 'v': round(by / H, 5)})
    safes = []
    for s in jm.get('safeZones', []):
        poly = [[round(p[0] / W, 5), round(p[1] / H, 5)] for p in s['poly']]
        rp = s.get('respawnPoint')
        safes.append({'id': s['id'], 'name': s['name'], 'poly': poly,
                      'respawn': [round(rp[0] / W, 5), round(rp[1] / H, 5)] if rp else None})
    out_maps[ekey] = {'key': ekey, 'jsonKey': jkey, 'idx': idx, 'name': name, 'short': short,
                      'W': W, 'H': H, 'SPAN': round(W / 410.667, 2), 'cols': cols, 'rows': rows,
                      'asset': adir, 'mmSrc': mm, 'maskW': mw, 'maskH': mh, 'navDS': navds, 'navClear': navclr,
                      'fog': fog, 'spawn': spawn, 'zones': zones, 'bosses': bosses, 'safeZones': safes}

# death respawn point (canon global.safeZone.deathRespawn)
dr = spawns_doc['global']['safeZone']['deathRespawn']
death = {}
for p in dr.get('enabledPoints', []) + dr.get('optionalPoints', []):
    jkey = p['map']; ekey = {'island': 'island', 'silver': 'silver_citadel', 'fairy': 'fairy_forest'}[jkey]
    m = out_maps[ekey]
    death[ekey] = {'zone': p['zone'], 'u': round(p['world_px'][0] / m['W'], 5), 'v': round(p['world_px'][1] / m['H'], 5), 'name': p['name']}

# 10 boundary portals (continent_portals_v1.json)
J2E = {'island': 'island', 'bridge': 'bridge', 'gateway': 'highway', 'silver': 'silver_citadel', 'cherry': 'cherry_path', 'fairy': 'fairy_forest'}
fl = []
for q in portals_doc['portals']:
    ekey = J2E[q['map']]; tkey = J2E[q['target']]
    m = out_maps[ekey]
    a = q['arrival']; ajkey = J2E[a['map']]
    fl.append({'map': ekey, 'id': q['id'], 'target': tkey, 'boundary': q['boundary'],
               'u': round(q['uv'][0], 5), 'v': round(q['uv'][1], 5), 'r': 650,
               'label': q['name'], 'arrive': {'map': ajkey, 'u': round(a['uv'][0], 5), 'v': round(a['uv'][1], 5)}})
    out_maps[ekey].setdefault('portals', []).append({'id': q['id'], 'kind': 'boundary', 'target': tkey,
        'u': round(q['uv'][0], 5), 'v': round(q['uv'][1], 5), 'r': 650, 'label': q['name'],
        'arrive': {'map': ajkey, 'u': round(a['uv'][0], 5), 'v': round(a['uv'][1], 5)}})

# island 특수 포탈 (② 지하묘지 성문 · ① 보스룸 성문) — canon ports
out_maps['island']['portals'].append({'id': 'to_catacomb', 'kind': 'catacomb', 'target': 'catacomb', 'u': 0.34091, 'v': 0.07215, 'r': 420,
                                      'label': '② 잿빛 지하묘지 석조 성문'})
# ① 보스룸 입구(to_boss_gate uv 0.18182,0.29188)는 기존 portalPos·portalGroup 발광 포탈 시스템이 담당 (PORTAL 상수 교체)
for mk in out_maps:
    out_maps[mk].setdefault('portals', [])

# fog table
fog = {'default': 1650}
for ekey, jkey, *_ in MAPS:
    fog[ekey] = out_maps[ekey]['fog']

doc = {'version': 'v5621', 'keys': [m[0] for m in MAPS], 'fog': fog, 'deathRespawn': death,
       'aggroCapPerAlly': 3, 'maps': out_maps, 'portals': fl,
       'source': 'continent_portals_v1.json + continent_spawns_v1.json (2026-12-31)'}

# verify all pool/boss kinds exist in ENEMY_DEFS or are in the new-6 list
new6 = {'lighthouse_keeper', 'bugbear_warlord', 'mist_fae', 'crystal_sprite', 'briar_golem', 'grove_warden_boss'}
missing = sorted(k for k in all_kinds if k not in old_defs and k not in new6)
print('kinds total', len(all_kinds), 'missing from ENEMY_DEFS (not in new6):', missing)
assert not missing, missing

js = '/* 《JIU ONLINE》 3D v5.6.21 — 대륙 6맵 통합 데이터 (0 크레딧 · 자동 생성)\n   source: continent_portals_v1.json + continent_spawns_v1.json · map keys: ' + ', '.join(doc['keys']) + ' */\n'
js += 'window.JIU_CONTINENT = ' + json.dumps(doc, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(f'{ROOT}/assets/jiu3d_continent_v5621.js', 'w', encoding='utf-8').write(js)
print('wrote assets/jiu3d_continent_v5621.js', len(js), 'bytes')
print('maps:', {k: (len(v['zones']), sum(len(z['camps']) for z in v['zones']), sum(sum(c['size'] for c in z['camps']) for z in v['zones']), len(v['portals'])) for k, v in out_maps.items()})
print('total camps', sum(len(z['camps']) for v in out_maps.values() for z in v['zones']), 'slots', sum(sum(c['size'] for c in z['camps']) for v in out_maps.values() for z in v['zones']))
print('deathRespawn', death)
print('portals', [(p['map'], p['id'], p['target'], p['arrive']['map']) for p in fl])
