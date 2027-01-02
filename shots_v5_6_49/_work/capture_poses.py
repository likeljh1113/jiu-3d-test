import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(W, 'raw'); os.makedirs(RAW, exist_ok=True)
SHOTS = [
  # id, key, act, p, job, yawDeg
  ('cast_knight',   'garent',         'cast', 0.30, 'knight', 50),
  ('cast_mage',     'sea',            'cast', 0.50, 'mage', 18),
  ('cast_archer',   'elin',           'cast', 0.50, 'archer', 62),
  ('cast_assassin', 'seiren',         'cast', 0.55, 'assassin', 50),
  ('cast_lancer',   'kaien',          'cast', 0.50, 'lancer', 65),
  ('hit',           'garent',         'hit', 0.22, None, 45),
  ('knockback',     'goblin',         'knockback', 0.22, None, 55),
  ('stun',          'kobalt',         'stun', 0.50, None, 40),
  ('death',         'goblin',         'death', 0.70, None, 50),
  ('revive',        'garent',         'revive', 0.35, None, 45),
  ('victory',       'garent',         'victory', 0.40, None, 20),
  ('dodge',         'seiren',         'dodge', 0.25, None, 55),
  ('drink_potion',  'karina',         'drink_potion', 0.50, None, 62),
  ('recall',        'sea',            'recall', 0.50, None, 25),
  ('boss_telegraph','morgas',         'boss_telegraph', 0.60, None, 55),
  ('spawn_roar',    'morgas',         'spawn_roar', 0.45, None, 20),
  ('groggy',        'morgas',         'groggy', 0.45, None, 55),
]
only = sys.argv[1:] if len(sys.argv)>1 else None
srv = start_server(8997)
out = []
with sync_playwright() as pw:
    s = Session(pw, port=8997, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5649pose')
        s.ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true);}catch(e){} return 1;})()")
        cur = None
        idle = {}
        for sid, key, act, p, job, yaw in SHOTS:
            if only and sid not in only: continue
            try:
                if cur != key:
                    s.ev("window.__JIU3D__.v5649.unfreeze()")
                    s.pg.evaluate("(k)=>window.__JIU3D__.setGalleryChar(k)", key)
                    cur = key
                    s.pg.wait_for_timeout(1500)
                s.ev("window.__JIU3D__.setZoom(2)")
                s.ev("(d)=>window.__JIU3D__.setUnitYaw(d)", yaw)
                s.ev("window.__JIU3D__.v5649.unfreeze()")
                s.pg.wait_for_timeout(350)
                idle[key] = s.ev("(k)=>window.__JIU3D__.v5649.boneReport(k)", key)
                s.ev("([k,a,p,j])=>window.__JIU3D__.v5649.freeze(k,a,p,j)", [key, act, p, job])
                s.pg.wait_for_timeout(500)
                rep = s.ev("(k)=>window.__JIU3D__.v5649.boneReport(k)", key)
                path = os.path.join(RAW, 'pose_%s.png' % sid)
                s.pg.screenshot(path=path)
                # idle 대비 본 각도 변화(deg) 계산
                ib = (idle.get(key) or {}).get('bones') or {}; ab = (rep or {}).get('bones') or {}
                delta = {}
                for bn, v in ab.items():
                    ddeg = round(v['deg'] - (ib.get(bn, {}).get('deg', 0.0)), 2)
                    if ddeg > 0.05: delta[bn] = {'idleDeg': ib.get(bn, {}).get('deg', 0.0), 'actDeg': v['deg'], 'deltaDeg': ddeg, 'actRad': v['rad']}
                md = max(delta.items(), key=lambda kv: kv[1]['deltaDeg']) if delta else (None, {})
                out.append({'id': sid, 'key': key, 'act': act, 'p': p, 'job': job, 'yawDeg': yaw, 'shot': path,
                            'idle': {'maxDeg': (idle.get(key) or {}).get('maxDeg'), 'maxBone': (idle.get(key) or {}).get('maxBone')},
                            'report': rep, 'delta': delta, 'maxDeltaBone': md[0], 'maxDeltaDeg': md[1].get('deltaDeg') if md[0] else 0})
                print(sid, 'act=', (rep or {}).get('act'), 'maxDeg=', (rep or {}).get('maxDeg'), 'maxBone=', (rep or {}).get('maxBone'), 'maxDelta=', md[1].get('deltaDeg') if md[0] else 0, md[0])
            except Exception as e:
                print('ERR', sid, str(e)[:300])
        s.ev("window.__JIU3D__.v5649.unfreeze()")
        print('errs', s.errs[:6]); print('bad', s.bad[:6])
    finally:
        s.close()
json.dump(out, open(os.path.join(W, 'pose_reports_raw.json'), 'w'), ensure_ascii=False, indent=1)
