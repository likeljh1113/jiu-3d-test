import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5650 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
W = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(W, 'raw'); os.makedirs(RAW, exist_ok=True)
SHOTS = [
  ('garent_run',     'garent',     'run',      0.375, 50),
  ('garent_attack1', 'garent',     'attack_1', 0.62,  45),
  ('garent_dodge',   'garent',     'dodge',    0.55,  50),
  ('garent_death',   'garent',     'death',    1.40,  50),
  ('karina_run',     'karina',     'run',      0.375, 22),
  ('karina_attack1', 'karina',     'attack_1', 0.55,  60),
  ('sea_attack1',    'sea',        'attack_1', 0.58,  25),
  ('sea_run',        'sea',        'run',      0.40,  25),
  ('normal_run',     'normal01_m', 'run',      0.375, 50),
  ('normal_attack1', 'normal01_m', 'attack_1', 0.55,  50),
  ('goblin_run',     'goblin',     'run',      0.375, 50),
  ('kobalt_run',     'kobalt',     'run',      0.375, 50),
  ('rowen_run',      'rowen',      'run',      0.375, 50),
  ('briar_run', 'briar_golem', 'run', 0.375, 50),
  ('imp_run', 'imp_blacksmith', 'run', 0.375, 50),
  ('lizard_run', 'lizardman_spearman', 'run', 0.375, 50),
  ('minotaur_run', 'minotaur', 'run', 0.375, 50),
  ('ogreking_run', 'abyssal_ogre_king', 'run', 0.375, 50),
  ('sfkobold_run', 'snowfield_kobold', 'run', 0.375, 50),
  ('golem_run', 'frost_crystal_golem', 'run', 0.375, 50),
  ('sftroll_run', 'snowfield_troll', 'run', 0.375, 50),
  ('yeti_run', 'white_yeti', 'run', 0.375, 50),
  ('morgas2_run', 'morgas', 'run', 0.375, 50),
  ('skeleton_run',   'skeleton',   'run',      0.375, 50),
  ('skeleton_atk',   'skeleton',   'attack_1', 0.55,  50),
  ('skelsold_run',   'skeleton_soldier', 'run', 0.375, 50),
  ('morgas_run',     'morgas_boss', 'run',    0.375, 50),
  ('morgas_atk',     'morgas_boss', 'attack_1', 0.55, 50),
  ('vghoul_run',     'venom_ghoul', 'run',    0.375, 50),
  ('tomb_run',       'tomb_warden', 'run',    0.375, 50),
]
only = sys.argv[1:] if len(sys.argv) > 1 else None
srv = start_server(8998)
out = []
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(1280, 720), dsf=1)
    try:
        s.boot('ualcap')
        s.ev("(()=>{const A=window.__JIU3D__; try{A.debugNoSpawn(true);}catch(e){} return 1;})()")
        cur = None
        for sid, key, slot, tsec, yaw in SHOTS:
            if only and sid not in only: continue
            try:
                if cur != key:
                    s.ev("window.__JIU3D__.v5650.unfreezeGallery()")
                    s.pg.evaluate("(k)=>window.__JIU3D__.setGalleryChar(k)", key)
                    cur = key
                    s.pg.wait_for_timeout(1800)
                s.ev("window.__JIU3D__.setZoom(2)")
                try: s.ev("(d)=>window.__JIU3D__.setUnitYaw(d)", yaw)
                except Exception: pass
                s.ev("([sl,t])=>window.__JIU3D__.v5650.freezeGallery(sl,t)", [slot, tsec])
                s.pg.wait_for_timeout(600)
                rep = s.ev("(k)=>window.__JIU3D__.v5650.ual.boneReport(k)", key)
                path = os.path.join(RAW, 'ual_%s.png' % sid)
                s.pg.screenshot(path=path)
                out.append({'id': sid, 'key': key, 'slot': slot, 'time': tsec, 'yaw': yaw, 'shot': path, 'report': rep})
                print(sid, 'slot=', (rep or {}).get('slot'), 'maxDeg=', (rep or {}).get('maxDeg'), (rep or {}).get('maxBone'), 'active=', (rep or {}).get('ualActive'))
            except Exception as e:
                print('ERR', sid, str(e)[:200])
        s.ev("window.__JIU3D__.v5650.unfreezeGallery()")
        print('errs', s.errs[:6], 'bad', s.bad[:6])
        aud = s.ev("(()=>{const a=window.__JIU3D__.v5650.ual.audit(); return {h:a.humanoidN,b:a.boundN,e:a.excludedN,exc:a.excluded};})()")
        print('audit-loaded', json.dumps(aud, ensure_ascii=False)[:700])
        out.append({'audit': aud})
    finally:
        s.close()
json.dump(out, open(os.path.join(W, 'ual_capture_report.json'), 'w'), ensure_ascii=False, indent=1)
