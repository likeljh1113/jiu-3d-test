#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 대성당 2D 10인 배치 후보 실측 — 4:3(1024×768)·900×432·16:9(1280×720) 가림/머리 가시율"""
import functools, http.server, threading, os, sys, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

ROOT = '/workspace/work/jiu-3d-test-ghpages'
CUT = f'{ROOT}/assets/fullbody_2d'
PORT = 8869
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()

def slot(i, role, u, v, vh, z, delay):
    return {'idx': i, 'role': role, 'label': role, 'u': u, 'v': v, 'vh': vh, 'z': z, 'delay': delay}

BASE = 0.375
def build_slots(spec):
    out = []
    for i, (role, u, v, sc, z, delay) in enumerate(spec):
        out.append(slot(i, role, u, v, BASE * sc, z, delay))
    return out

# F=1.00 v.896 z60 · M=0.86 v.860 z42 · B=0.74 v.822 z26
CANDS = {
    'A': [('ace',0.500,0.896,1.00,60,0.05),('front_L',0.245,0.892,1.00,58,0.20),('front_R',0.755,0.892,1.00,58,0.20),
          ('mid_OL',0.100,0.860,0.86,42,0.36),('mid_IL',0.365,0.860,0.86,42,0.30),('mid_IR',0.635,0.860,0.86,42,0.30),('mid_OR',0.900,0.860,0.86,42,0.36),
          ('back_OL',0.170,0.820,0.74,26,0.46),('back_OR',0.830,0.820,0.74,26,0.46),('back_X',0.085,0.804,0.74,22,0.50)],
    'B': [('ace',0.500,0.896,1.00,60,0.05),('front_L',0.245,0.892,1.00,58,0.20),('front_R',0.755,0.892,1.00,58,0.20),
          ('mid_OL',0.100,0.860,0.86,42,0.36),('mid_IL',0.365,0.860,0.86,42,0.30),('mid_IR',0.635,0.860,0.86,42,0.30),('mid_OR',0.900,0.860,0.86,42,0.36),
          ('back_OL',0.170,0.820,0.74,26,0.46),('back_OR',0.830,0.820,0.74,26,0.46),('back_X',0.330,0.804,0.74,22,0.50)],
    'C': [('ace',0.500,0.896,1.00,60,0.05),('front_L',0.235,0.892,1.00,58,0.20),('front_R',0.765,0.892,1.00,58,0.20),
          ('mid_OL',0.100,0.860,0.86,42,0.36),('mid_IL',0.380,0.860,0.86,42,0.30),('mid_IR',0.620,0.860,0.86,42,0.30),('mid_OR',0.900,0.860,0.86,42,0.36),
          ('back_OL',0.190,0.820,0.74,26,0.46),('back_OR',0.810,0.820,0.74,26,0.46),('back_X',0.500-0.155,0.804,0.74,22,0.50)],
    'D': [('ace',0.500,0.896,1.00,60,0.05),('front_L',0.250,0.892,1.00,58,0.20),('front_R',0.750,0.892,1.00,58,0.20),
          ('mid_OL',0.100,0.860,0.86,42,0.36),('mid_IL',0.360,0.860,0.86,42,0.30),('mid_IR',0.640,0.860,0.86,42,0.30),('mid_OR',0.900,0.860,0.86,42,0.36),
          ('back_IL',0.250-0.060,0.820,0.74,26,0.46),('back_IR',0.250+0.560,0.820,0.74,26,0.46),('back_X',0.500-0.000,0.800,0.74,22,0.50)],
}
CANDS.pop('D')  # 중앙 뒤 슬롯 금지

def occlusion(si, scale=0.3):
    dr = si['rect']; out = {}
    gw = int(round(dr['w'] * scale)) + 2; gh = int(round(dr['h'] * scale)) + 2
    covered = np.zeros((gh, gw), dtype=bool)
    order = sorted(si['chars'], key=lambda c: c['z'], reverse=True)
    for c in order:
        lr = c['layoutRect']
        tw = max(1, int(round(lr['w'] * scale))); th = max(1, int(round(lr['h'] * scale)))
        a = np.array(Image.open(f"{CUT}/fb_{c['key']}_cutout.webp").convert('RGBA').split()[3].resize((tw, th), Image.BILINEAR)) > 48
        x0 = int(round((lr['x'] - dr['x']) * scale)); y0 = int(round((lr['y'] - dr['y']) * scale))
        x0 = max(0, min(gw - 1, x0)); y0 = max(0, min(gh - 1, y0))
        tw2 = min(tw, gw - x0); th2 = min(th, gh - y0)
        if tw2 <= 0 or th2 <= 0: continue
        a = a[:th2, :tw2]
        reg = covered[y0:y0 + th2, x0:x0 + tw2]
        rows = np.where(a.any(axis=1))[0]; hb = int(rows[-1] * 0.22) + 1 if len(rows) else 0
        total = int(a.sum()); hid = int((a & reg).sum())
        ha = a[:hb]; hreg = reg[:hb]; htot = int(ha.sum()); hhid = int((ha & hreg).sum())
        out[c['idx']] = {'key': c['key'], 'role': c['role'], 'z': c['z'], 'vh': c['vh'], 'occPct': round(100.0 * hid / max(1, total), 1), 'headVis': round(100.0 * (1.0 - hhid / max(1, htot)), 1)}
        reg |= a
    return out

spec_keys = [['hidden','seiren'],['epic','garent'],['legacy','bella'],['uncommon','magic03_m'],['common','normal01_m'],['rare','lancer_rare_m'],['epic','jade'],['common','normal02_f'],['uncommon','magic05_m_mage'],['rare','assassin_rare_f']]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=GL)
    for cname, spec in CANDS.items():
        slots = build_slots(spec)
        for (w, h) in ((1024, 768), (900, 432), (1280, 720)):
            ctx = b.new_context(viewport={'width': w, 'height': h})
            pg = ctx.new_page(); pg.set_default_timeout(120000)
            pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='domcontentloaded')
            pg.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
            pg.evaluate("window.__JIU3D__.enterGame('cand')"); pg.wait_for_timeout(400)
            if pg.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
                pg.click('#btnNameStart')
            pg.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
            pg.wait_for_timeout(800)
            try: pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
            except Exception: pass
            for _ in range(30):
                st = pg.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, playing:!!A.state.playing};})()")
                if st.get('open'): pg.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()"); pg.wait_for_timeout(200); continue
                if st.get('playing'): break
                pg.wait_for_timeout(150)
            pg.evaluate("(()=>{const A=window.__JIU3D__; A.closeSheet&&A.closeSheet(); A.setAuto(false); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
            pg.evaluate("(slots)=>{const S=window.CATHEDRAL_2D_V5614.SLOTS; S.length=0; for(const s of slots) S.push(s); return S.length;}", slots)
            pg.evaluate("(()=>{const A=window.__JIU3D__; A.openSheet('summon'); return 1;})()"); pg.wait_for_timeout(300)
            pg.evaluate("(spec)=>window.__JIU3D__.debugSummonCineList(spec)", spec_keys)
            pg.wait_for_timeout(200); pg.evaluate("window.__JIU3D__.debugSummonStage()")
            pg.wait_for_function("(()=>{const S=window.__JIU3D__.v5614.stageInfo(); return S && S.t>=2.1;})()", timeout=20000)
            si = pg.evaluate("window.__JIU3D__.v5614.stageInfo()")
            occ = occlusion(si)
            pg.screenshot(path=f'{ROOT}/shots_v5_6_15/raw/cand_{cname}_{w}x{h}.png')
            vh = [c['vh'] for c in si['chars']]
            maxocc = max(v['occPct'] for v in occ.values()); avg = round(sum(v['occPct'] for v in occ.values()) / len(occ), 1)
            headmin = min(v['headVis'] for v in occ.values())
            inb = all(c['vis']['x0'] >= -1 and c['vis']['x1'] <= w + 1 and c['vis']['y0'] >= -1 and c['vis']['y1'] <= h + 1 for c in si['chars'])
            # 중앙 뒤 점검: ace(idx0) 보다 뒤(z 낮음)이면서 |u_x - ace_x| < 0.09*w 인 유닛?
            ax = (si['chars'][0]['vis']['x0'] + si['chars'][0]['vis']['x1']) / 2
            center_back = [c['role'] for c in si['chars'][1:] if c['z'] < si['chars'][0]['z'] and abs((c['vis']['x0'] + c['vis']['x1']) / 2 - ax) < 0.075 * w]
            print(cname, f'{w}x{h}', 'maxocc', maxocc, 'avg', avg, 'headmin', headmin, 'inb', inb, 'centerBack', center_back,
                  'occ', {v['role']: v['occPct'] for v in occ.values()}, 'head', {v['role']: v['headVis'] for v in occ.values()}, flush=True)
            ctx.close()
    b.close()
