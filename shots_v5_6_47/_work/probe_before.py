#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.47 BEFORE 실측 — 되돌린 v5.6.46 원본(index_v5646_BEFORE.html)을 같은 하네스로 부팅해 weaponProbe 실측 + 갤러리 컷.
  · before_root/index.html = index_v5646_BEFORE.html (v5.6.46) · before_root/assets -> 실 assets 심볼릭 링크 (읽기 전용)
  · 결과: weapon_probe_BEFORE.json · shot_before_{key}.png
"""
import sys, os, json, functools, http.server, threading, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness5647 import Session
from playwright.sync_api import sync_playwright

ROOT = HERE + '/before_root'
PORT = 8998

JS = """async (k) => {
  const A = window.__JIU3D__; const out = {};
  try { out.sel = A.selectGalleryChar(k); } catch(e) { out.selErr = String(e); }
  try { await A.loadKey(k); } catch(e) { out.loadErr = String(e); }
  for (let i = 0; i < 80 && !A.state.loaded[k]; i++) await new Promise(r => setTimeout(r, 250));
  A.selectGalleryChar(k); await new Promise(r => setTimeout(r, 900));
  try { out.wp = A.weaponProbe(k); } catch(e) { out.wpErr = String(e); }
  return out;
}"""


def main():
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    keys = ['karina', 'rowen', 'serena', 'morgas', 'sword_saint_v4', 'seiren']
    res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'source': 'index_v5646_BEFORE.html (v5.6.46 원본)', 'keys': {}}
    with sync_playwright() as pw:
        s = Session(pw, port=PORT)
        s.boot('beforeprobe')
        res['title'] = s.ev("document.title")
        for k in keys:
            r = s.ev(JS, k); wp = r.get('wp') or {}
            res['keys'][k] = {'count': wp.get('count'), 'kind': wp.get('kind'), 'label': wp.get('label'), 'rigBones': wp.get('rigBones'),
                              'weapons': [{'asset': w.get('asset'), 'bone': w.get('bone'), 'tris': w.get('tris'), 'filled': w.get('filled')} for w in (wp.get('weapons') or [])],
                              'procLeft': wp.get('procLeft') or [], 'rootUD': wp.get('rootUD') or []}
            s.pg.screenshot(path=os.path.join(HERE, 'shot_before_%s.png' % k))
            print('BEFORE', k, json.dumps(res['keys'][k], ensure_ascii=False))
        res['consoleErrors'] = s.errs[:5]; res['bad'] = s.bad[:5]
        print('errs', res['consoleErrors'], 'bad', res['bad'])
        s.close()
    json.dump(res, open(os.path.join(HERE, 'weapon_probe_BEFORE.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
