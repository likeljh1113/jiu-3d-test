#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.7 — 29종 전원 실제 3D GLB 통일 초상화 스튜디오 리렌더 (400×400 WebP q88)
  · shots_v5_6_7/portrait_studio.html (three.js 3점 스튜디오 라이트 + Head 실측 자동 피팅)
  · 설정 오버라이드: shots_v5_6_7/portrait_overrides.json (키별 yaw/k/mtop/ox/oy/exp/armz 등)
  · 원본 백업은 shots_v5_6_7/backup_portraits/ 에 이미 있음
사용: python3 make_portraits_v567.py [--keys a,b,c] [--dry]
"""
import functools, http.server, threading, os, json, io, sys, argparse
from PIL import Image
from playwright.sync_api import sync_playwright
_S = '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_S):
    os.environ['LD_LIBRARY_PATH'] = _S + ((':' + os.environ['LD_LIBRARY_PATH']) if os.environ.get('LD_LIBRARY_PATH') else '')
ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_7'
RAW = f'{OUT}/raw'
os.makedirs(RAW, exist_ok=True)
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']

KEYS = ['assassin_common_f', 'assassin_rare_f', 'assassin_uncommon_m', 'bea', 'bella', 'elin', 'garent', 'jade',
        'kaien', 'karina', 'kartoon', 'lancer_common_m', 'lancer_rare_m', 'lancer_uncommon_f', 'magic03_m',
        'magic04_f', 'magic05_m_mage', 'magic06_f_mage', 'morgana', 'normal01_m', 'normal02_f', 'rare01_m_lord',
        'rare02_f_lord', 'rowen', 'seiren', 'serena', 'sword_saint_v4', 'yurian', 'yurina']
GLB_OVERRIDE = {'sword_saint_v4': 'assets/sword_saint_v4_opt.glb'}


def glb_rel(k):
    return GLB_OVERRIDE.get(k) or f'assets/{k}_h35_opt.glb'


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--keys', default='')
    ap.add_argument('--out', default=f'{ROOT}/assets/portraits')
    ap.add_argument('--rawout', default=RAW)
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--mode', default='head')
    args = ap.parse_args()
    keys = [k for k in args.keys.split(',') if k] or KEYS
    ov_path = f'{OUT}/portrait_overrides.json'
    ov = json.load(open(ov_path)) if os.path.exists(ov_path) else {}

    httpd = TS(('127.0.0.1', 8791), functools.partial(Q, directory=ROOT))
    PORT = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    res = {}
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=GL, headless=True)
        for k in keys:
            o = dict(ov.get(k, {}))
            params = {'key': k, 'glb': '/' + glb_rel(k), 'v': 'v567'}
            if args.mode != 'head':
                params['mode'] = args.mode
            for kk, vv in o.items():
                params[kk] = str(vv)
            qs = '&'.join(f'{a}={bq}' for a, bq in params.items())
            ctx = b.new_context(viewport={'width': 400, 'height': 400}, device_scale_factor=2)
            page = ctx.new_page()
            page.set_default_timeout(60000)
            page.on('pageerror', lambda e: errs.append(f'{k}:{str(e)[:200]}'))
            page.goto(f'http://127.0.0.1:{PORT}/shots_v5_6_7/portrait_studio.html?{qs}', wait_until='load', timeout=60000)
            try:
                page.wait_for_function('window.__ready === true || window.__err', timeout=60000)
            except Exception as ex:
                errs.append(f'{k}:timeout'); ctx.close(); continue
            err = page.evaluate('window.__err')
            if err:
                errs.append(f'{k}:{err[:200]}'); print('ERR', k, err[:200]); ctx.close(); continue
            info = page.evaluate('window.__info')
            png = page.locator('#c').screenshot(type='png')
            im = Image.open(io.BytesIO(png)).convert('RGB')
            if im.size != (800, 800):
                im = im.resize((800, 800), Image.LANCZOS)
            im400 = im.resize((400, 400), Image.LANCZOS)
            # 800 원본도 보관(검수용)
            im400.save(f'{args.rawout}/portrait_{k}.png')
            if not args.dry:
                outp = f'{args.out}/{k}.webp'
                im400.save(outp, 'WEBP', quality=88, method=6)
                info['bytes'] = os.path.getsize(outp)
            info['status'] = 'ok'
            res[k] = info
            print('OK', k, json.dumps({x: info.get(x) for x in ('bytes', 'headH', 'viewH', 'topFrac', 'hasHeadTop')}, ensure_ascii=False))
            ctx.close()
        b.close()
    httpd.shutdown()
    if not args.dry:
        sp = f'{OUT}/portrait_render_summary.json'
        prev = json.load(open(sp)) if os.path.exists(sp) else {}
        prev.update(res)
        json.dump(prev, open(sp, 'w'), indent=1, ensure_ascii=False)
    print('ERRN', len(errs), errs[:8])


if __name__ == '__main__':
    main()
