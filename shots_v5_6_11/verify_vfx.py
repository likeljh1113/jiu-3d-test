#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.11 — 타격·스킬 VFX BEFORE(v5.6.10) / AFTER(v5.6.11) 캡처·실측
실행: python3 shots_v5_6_11/verify_vfx.py before   → verify_before.json + raw/before_*.png
      python3 shots_v5_6_11/verify_vfx.py after    → verify_after.json  + raw/after_*.png
  · 1280×720: 기본 타격·스킬 실시간(프레임 단위) 캡처 + (after) 정지 시간대 t=0.05/0.14/0.28 + 직업별 스킬 아크
  · 900×432 : 기본 타격·스킬 캡처 + 게임시간 페이스 VFX 부하 fps/프레임/드로우콜 실측
  · 오류 0 · 404 0 · 새 localStorage 키 0 · 이모지 0 · fxList 상한/자연 소멸 · 링 확대/회전/감쇠 실측
  · 0 크레딧 (외부 과금 호출 0 · 프로시저럴 텍스처만)"""
import functools, http.server, threading, os, sys, json, time, shutil
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

ROOT = '/workspace/work/jiu-3d-test-ghpages'
OUT = f'{ROOT}/shots_v5_6_11'; RAW = f'{OUT}/raw'; os.makedirs(RAW, exist_ok=True)
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'after').lower()
assert MODE in ('before', 'after')
PORT = 8851 if MODE == 'after' else 8852
GL = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
      '--autoplay-policy=no-user-gesture-required', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--no-sandbox']
T0 = time.time()
VERSION = 'v5.6.10' if MODE == 'before' else 'v5.6.11'
R = {'mode': MODE, 'checks': {}, 'data': {}, 'meta': {'version': VERSION, 'at': time.strftime('%Y-%m-%d %H:%M:%S')}}

BEFORE_COPY = f'{ROOT}/_before_v5610.html'
if MODE == 'before':
    shutil.copy(f'{OUT}/backup/index_v5610.html', BEFORE_COPY)
    URL_PATH = '/_before_v5610.html'
else:
    URL_PATH = '/index.html'


def ok(name, cond, detail=None):
    R['checks'][name] = {'ok': bool(cond), 'detail': detail}
    print(('PASS ' if cond else 'FAIL ') + '[t=%3ds] ' % (time.time() - T0) + name + ('' if detail is None else (' | ' + str(detail)[:260])), flush=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class TS(http.server.ThreadingHTTPServer):
    allow_reuse_address = True; daemon_threads = True
httpd = TS(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
errs = []; bad = []

# fx 목록 스냅샷 — after 는 A.vfxInfo, before 는 A.fxInfo(legacy). page 안에서 식으로 그대로 inlining 된다.
SNAP_EXPR = r"""(() => { const A = window.__JIU3D__;
  if (A.vfxInfo) { const v = A.vfxInfo(); return { n: v.count, kinds: v.byKind, rings: v.rings, arcs: v.arcs, sparks: v.sparks, parts: v.particles, textures: v.textures }; }
  const f = A.fxInfo() || []; const k = {}; f.forEach(x => { k[x.kind] = (k[x.kind] || 0) + 1; });
  return { n: f.length, kinds: k,
    rings: f.filter(x => x.kind === 'ring').map(x => ({ thin: x.ringGeo === 'thin', t: x.t, dur: x.dur, r0: x.r0, r1: x.r1, op: x.op, color: x.color, tex: 'legacy' })),
    arcs: f.filter(x => x.kind === 'arc').map(x => ({ t: x.t, dur: x.dur, tex: 'legacy' })),
    sparks: f.filter(x => x.kind === 'spark').map(x => ({ t: x.t, dur: x.dur, tex: 'legacy' })), parts: [], textures: null }; })()"""


def snap(page):
    try: return page.evaluate(SNAP_EXPR)
    except Exception as e: return {'__err': str(e)[:200], 'n': -1, 'kinds': {}, 'rings': [], 'arcs': [], 'sparks': [], 'parts': []}


def compact(s, maxr=6):
    return {'n': s.get('n'), 'kinds': s.get('kinds'), 'nRings': len(s.get('rings') or []), 'nArcs': len(s.get('arcs') or []), 'nSparks': len(s.get('sparks') or []),
            'rings': (s.get('rings') or [])[:maxr], 'arcs': (s.get('arcs') or [])[:4], 'sparks': (s.get('sparks') or [])[:4],
            'texSample': [x.get('tex') for x in (s.get('rings') or [])[:3]] + [x.get('tex') for x in (s.get('sparks') or [])[:2]] + [x.get('tex') for x in (s.get('arcs') or [])[:2]]}


def wait_frames(page, n=1, max_ms=5000):
    f0 = page.evaluate("window.__JIU3D__.state.frames")
    t0 = time.time()
    while (time.time() - t0) * 1000 < max_ms:
        page.wait_for_timeout(60)
        f1 = page.evaluate("window.__JIU3D__.state.frames")
        if f1 - f0 >= n: return f1 - f0
    return 0


def ensure_trailer_done(page):
    """예고편 모달을 확실히 닫는다 (열려 있으면 debugTrailerSkip · openingDone 확인)."""
    for _ in range(80):
        st = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open, openingDone:!!A.state.openingDone, playing:!!A.state.playing};})()")
        if st.get('open'):
            page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
            page.wait_for_timeout(250)
            continue
        if st.get('openingDone') and st.get('playing'):
            wait_frames(page, 2, 3000)
            st2 = page.evaluate("(()=>{const A=window.__JIU3D__; const t=(A.trailerInfo&&A.trailerInfo())||{}; return {open:!!t.open};})()")
            if not st2.get('open'): return True
        page.wait_for_timeout(150)
    return False


def setup(page):
    page.wait_for_function('window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true', timeout=150000)
    page.evaluate("window.__JIU3D__.enterGame('vfx%s')" % MODE)
    page.wait_for_timeout(400)
    if page.evaluate("document.getElementById('nameModal') && document.getElementById('nameModal').classList.contains('open')"):
        page.click('#btnNameStart')
    page.wait_for_function('window.__JIU3D__.state.playing === true', timeout=60000)
    page.wait_for_timeout(900)
    try: page.evaluate("window.__JIU3D__.debugTrailerSkip && window.__JIU3D__.debugTrailerSkip()")
    except Exception: pass
    ensure_trailer_done(page)
    page.wait_for_timeout(400)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.setAuto(false); A.debugNoSpawn(true); A.debugCloseAll&&A.debugCloseAll(); A.debugTimeMul(1); return 1;})()")
    page.wait_for_timeout(500)
    page.evaluate("(()=>{const A=window.__JIU3D__; if (A.v53TeleportUV) A.v53TeleportUV(0.50, 0.815); return 1;})()")
    page.wait_for_timeout(1300)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return 1;})()")
    wait_frames(page, 2)   # noSpawnClear 소비(더미 스폰 전에 프레임 2회 경과)
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugClearAllEnemies&&A.debugClearAllEnemies(); A.debugCloseAll&&A.debugCloseAll(); return 1;})()")
    page.wait_for_timeout(200)


def spawn_dummies(page, tag, store=True):
    d = page.evaluate("""(() => { const A = window.__JIU3D__; A.debugClearAllEnemies && A.debugClearAllEnemies(); const z = A.zInfo(); const lx = z.leader.x, lz = z.leader.z;
      const offs = [[1.18, -0.06], [1.58, -0.86], [1.38, 0.84]]; const out = [];
      for (const o of offs) { const r = A.debugDummy(lx + o[0], lz + o[1], 9000000); if (r) { const s = A.worldToScreen(r.x, 0.10, r.z); const sL = A.worldToScreen(lx, 0.55, lz); out.push({ x: r.x, z: r.z, sx: +s.x.toFixed(1), sy: +s.y.toFixed(1), leaderSx: +sL.x.toFixed(1), leaderSy: +sL.y.toFixed(1) }); } }
      return { leader: { x: lx, z: lz }, dummies: out, vw: innerWidth, vh: innerHeight }; })()""")
    if store: R['data'].setdefault('dummies', {})[tag] = d
    wait_frames(page, 1)
    return d


def clear_fx(page, has_clear):
    page.evaluate("(()=>{const A=window.__JIU3D__; A.state.fxPaused=false; if (A.debugFxClear) A.debugFxClear(); A.debugClearFloaters&&A.debugClearFloaters(); A.debugClearFlash&&A.debugClearFlash(); return 1;})()")
    if not has_clear:
        for _ in range(40):
            if (snap(page).get('n') or 0) == 0: break
            wait_frames(page, 1, 2500)


def white_metrics(png, cx, cy, r=170):
    try:
        im = np.asarray(Image.open(png).convert('RGB')).astype(np.int32)
        H, W = im.shape[:2]
        x0, x1 = max(0, int(cx - r)), min(W, int(cx + r)); y0, y1 = max(0, int(cy - r)), min(H, int(cy + r))
        cr = im[y0:y1, x0:x1]; mn = cr.min(axis=2); mx = cr.max(axis=2); npx = cr.shape[0] * cr.shape[1]
        white = int((mn >= 232).sum()); hot = int(((mx >= 205) & (mx - mn <= 24)).sum()); colr = int(((mx >= 110) & ((mx - mn) >= 55)).sum())
        return {'white_pct': round(100.0 * white / npx, 4), 'hot_white_pct': round(100.0 * hot / npx, 4), 'colored_pct': round(100.0 * colr / npx, 4), 'meanLum': round(float(cr.mean()), 2)}
    except Exception as e:
        return {'err': str(e)[:120]}


def target_rings(snapobj, d, tol=0.4):
    """대상(더미0) 위에 겹쳐 쌓인 링 수 (x,z 가 vfxInfo 에 있을 때만)"""
    if not d.get('dummies'): return None
    tx, tz = d['dummies'][0]['x'], d['dummies'][0]['z']
    rs = [r for r in (snapobj.get('rings') or []) if r.get('x') is not None and abs(r['x'] - tx) < tol and abs(r['z'] - tz) < tol]
    return len(rs) if (snapobj.get('rings') and snapobj['rings'][0].get('x') is not None) else None


def capture_event(page, tag, is_skill, has_clear, frame_waits=(1, 2)):
    """실시간 캡처 — 더미 새로 스폰 → 트리거와 동시에 즉시 스냅 → 프레임 단위 대기 후 스냅·스크린샷·스냅"""
    d = spawn_dummies(page, tag + '_' + time.strftime('%H%M%S'))
    clear_fx(page, has_clear)
    page.wait_for_timeout(80)
    res = page.evaluate("""(() => { const A = window.__JIU3D__; A.state.fxPaused = false; const r = A.debugSimulateHit(0, %s); const s = %s;
      return { hit: r, snap: s }; })()""" % ('true' if is_skill else 'false', SNAP_EXPR))
    rec = {'dummies': d, 'hit': res.get('hit'), 'immediate': compact(res.get('snap') or {}), 'frames': {}}
    rec['immediate']['targetRings'] = target_rings(res.get('snap') or {}, d)
    cx, cy = (d['dummies'][0]['sx'], d['dummies'][0]['sy']) if d.get('dummies') else (640, 360)
    for idx, wf in enumerate(frame_waits):
        suf = 'ab'[idx] if idx < 2 else str(idx)
        wait_frames(page, wf)
        a = snap(page)
        png = f'{RAW}/{MODE}_{tag}_{suf}.png'
        page.screenshot(path=png)
        b = snap(page)
        ra = (a.get('rings') or []); rb = (b.get('rings') or [])
        ta = [x.get('t') for x in ra if x.get('t') is not None]; tb = [x.get('t') for x in rb if x.get('t') is not None]
        avg_t = round((sum(ta) / len(ta) + sum(tb) / len(tb)) / 2, 3) if (ta and tb) else (round(sum(ta) / len(ta), 3) if ta else (round(sum(tb) / len(tb), 3) if tb else None))
        rec['frames'][suf] = {'frames': wf, 'tAvg': avg_t, 'pre': compact(a), 'post': compact(b), 'png': os.path.basename(png), 'white': white_metrics(png, cx, cy), 'targetRings': target_rings(a, d)}
    return rec


def capture_frozen(page, tag, is_skill, times, dummy):
    """(after 전용) fxPaused 로 시간을 고정하고 debugFxSetT 로 정확한 t 시점을 캡처 (프레임 1회 렌더 후 스냅)"""
    rec = {}
    clear_fx(page, True); page.wait_for_timeout(80)
    res = page.evaluate("(() => { const A = window.__JIU3D__; A.state.fxPaused = true; const r = A.debugSimulateHit(0, %s); A.state.fxPaused = true; const s = %s; return { hit: r, snap: s }; })()" % ('true' if is_skill else 'false', SNAP_EXPR))
    rec['immediate'] = compact(res.get('snap') or {}); rec['hit'] = res.get('hit')
    cx, cy = (dummy['dummies'][0]['sx'], dummy['dummies'][0]['sy']) if dummy.get('dummies') else (640, 360)
    for T in times:
        page.evaluate("window.__JIU3D__.debugFxSetT(%f)" % T)
        wait_frames(page, 1)   # updateFx 가 새 t 를 반영하는 프레임 1회
        s = snap(page)
        png = f'{RAW}/{MODE}_{tag}_t{int(round(T * 1000)):03d}.png'
        page.screenshot(path=png)
        rec['t%.2f' % T] = {'t': T, 'snap': compact(s), 'targetRings': target_rings(s, dummy), 'png': os.path.basename(png), 'white': white_metrics(png, cx, cy)}
    page.evaluate("(()=>{const A=window.__JIU3D__; A.state.fxPaused=false; A.debugFxClear&&A.debugFxClear(); return 1;})()")
    return rec


def leak_run(page, has_clear, is_skill=True):
    """실시간 소멸 타임라인 — 프레임마다 fxList 개수/링 상태 샘플링 → 0 확인"""
    d = spawn_dummies(page, 'leak_' + time.strftime('%H%M%S'), store=False)
    clear_fx(page, has_clear)
    page.wait_for_timeout(80)
    res = page.evaluate("""(() => { const A = window.__JIU3D__; A.state.fxPaused = false; const r = A.debugSimulateHit(0, %s); const s = %s; return { hit: r, snap: s }; })()""" % ('true' if is_skill else 'false', SNAP_EXPR))
    imm = res.get('snap') or {}
    peak = imm.get('n') or 0
    first_target = target_rings(imm, d)
    samples = [{'f': 0, 'n': imm.get('n'), 'nRings': len(imm.get('rings') or []), 'rings': [{'t': r.get('t'), 'op': r.get('op'), 'scale': r.get('scale'), 'rot': r.get('rot')} for r in (imm.get('rings') or [])[:4]]}]
    fmax = page.evaluate("window.__JIU3D__.state.frames") + 45
    while True:
        wait_frames(page, 1, 3000)
        s = snap(page)
        f = page.evaluate("window.__JIU3D__.state.frames")
        rings = s.get('rings') or []
        samples.append({'f': len(samples), 'n': s.get('n'), 'nRings': len(rings), 'rings': [{'t': r.get('t'), 'op': r.get('op'), 'scale': r.get('scale'), 'rot': r.get('rot')} for r in rings[:4]]})
        peak = max(peak, s.get('n') or 0)
        if (s.get('n') or 0) == 0 or f >= fmax: break
    wait_frames(page, 2, 2000)
    fin = snap(page)
    return {'peak': peak, 'finalN': fin.get('n'), 'frames': len(samples) - 1, 'targetRingsAtSpawn': first_target, 'hit': res.get('hit'), 'samples': samples}


def perf_block(page, has_clear, label):
    """VFX 부하 fps/프레임/드로우콜 (900×432) — 게임 시간 0.42초마다 타격 1회 (실전투와 같은 겹침 밀도). 깨끗한 페이지에서 호출."""
    page.evaluate("(()=>{const A=window.__JIU3D__; A.debugFxClear&&A.debugFxClear(); A.state.fxPaused=false; return 1;})()")
    wait_frames(page, 8)
    b0 = page.evaluate("(()=>{const A=window.__JIU3D__; return {frames:A.state.frames, t:performance.now()};})()")
    wait_frames(page, 10)
    b1 = page.evaluate("(()=>{const A=window.__JIU3D__; const st=A.getStats(); return {frames:A.state.frames, t:performance.now(), calls: st.rendererInfo?st.rendererInfo.calls:null, tris: st.rendererInfo?st.rendererInfo.triangles:null};})()")
    base_fps = round((b1['frames'] - b0['frames']) / max(0.001, (b1['t'] - b0['t']) / 1000.0), 2)
    page.evaluate("""(()=>{ const A=window.__JIU3D__; window.__vfxLoad={n:0, peak:0, peakCalls:0, last:(A.state.gameT||0)};
      window.__vfxLoadT = setInterval(()=>{ try{ const A=window.__JIU3D__; if (A.state.fxPaused) return; const gt=A.state.gameT||0;
        if (gt - window.__vfxLoad.last >= 0.42) { window.__vfxLoad.last = gt; window.__vfxLoad.n++; A.debugSimulateHit(0, Math.random() < 0.30);
          const f=A.fxInfo?A.fxInfo():[]; if (f.length > window.__vfxLoad.peak) { window.__vfxLoad.peak=f.length; const st=A.getStats(); window.__vfxLoad.peakCalls = st.rendererInfo?st.rendererInfo.calls:0; } } }catch(e){} }, 30); return 1; })()""")
    l0 = page.evaluate("(()=>{const A=window.__JIU3D__; return {frames:A.state.frames, t:performance.now(), n:window.__vfxLoad.n};})()")
    t0 = time.time()
    while time.time() - t0 < 60:
        page.wait_for_timeout(300)
        st = page.evaluate("(()=>({n:window.__vfxLoad.n, frames:window.__JIU3D__.state.frames}))()")
        if st['n'] >= 6: break
    l1 = page.evaluate("""(()=>{const A=window.__JIU3D__; const st=A.getStats(); return {frames:A.state.frames, t:performance.now(), n:window.__vfxLoad.n, peak:window.__vfxLoad.peak, peakCalls:window.__vfxLoad.peakCalls, calls: st.rendererInfo?st.rendererInfo.calls:null, tris: st.rendererInfo?st.rendererInfo.triangles:null};})()""")
    page.evaluate("(()=>{ clearInterval(window.__vfxLoadT); const A=window.__JIU3D__; A.debugFxClear&&A.debugFxClear(); A.debugClearFloaters&&A.debugClearFloaters(); return 1;})()")
    sec = (l1['t'] - l0['t']) / 1000.0
    load_fps = round((l1['frames'] - l0['frames']) / max(0.001, sec), 2)
    out = {'label': label, 'base_fps': base_fps, 'load_fps': load_fps, 'load_frames': l1['frames'] - l0['frames'], 'load_sec': round(sec, 2),
           'hits': l1['n'] - l0['n'], 'peak_fx': l1['peak'], 'peak_calls': l1['peakCalls'], 'calls_idle': b1.get('calls'), 'tris_idle': b1.get('tris'), 'tris_load': l1.get('tris')}
    R['data'].setdefault('perf', {})[label] = out
    return out


def emoji_and_keys(page):
    return page.evaluate("""(()=>{const A=window.__JIU3D__; const body=document.body.innerText||''; const emoji=(body.match(/[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{2B00}-\\u{2BFF}]/gu)||[]).length;
      return {emoji, keys:Object.keys(localStorage).sort(), errN:(window.__errors||[]).length, errs:(window.__errors||[]).slice(-6), loopErr:A.state.loopErrN||0, title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent};})()""")


try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=GL, headless=True)

        # ═══════════════════ A. 1280×720 ═══════════════════
        ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(90000)
        page.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
        page.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        page.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        page.goto(f'http://127.0.0.1:{PORT}{URL_PATH}', wait_until='domcontentloaded', timeout=120000)
        setup(page)
        HAS_CLEAR = page.evaluate("!!window.__JIU3D__.debugFxClear")
        meta = page.evaluate("""(()=>{const A=window.__JIU3D__; return {title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, kicker:Array.from(document.querySelectorAll('.sheet-kicker')).map(e=>e.textContent).join(' | '), hasVfxInfo:!!A.vfxInfo, hasSetT:!!A.debugFxSetT, hasClear:!!A.debugFxClear, apiVersion: A.version};})()""")
        R['data']['meta1280'] = meta
        ok('META %s — title/badge/kicker «3D · %s» · 검증 API(debugFxClear/debugFxSetT/vfxInfo) = %s' % (MODE, VERSION, HAS_CLEAR),
           ('v5.6.11' in meta['title'] and meta['badge'].strip() == '3D · v5.6.11' and 'v5.6.11' in (meta['kicker'] or '') and HAS_CLEAR) if MODE == 'after' else
           ('v5.6.10' in meta['title'] and meta['badge'].strip() == '3D · v5.6.10' and not meta['hasVfxInfo']), meta)

        # 기본 타격 (리더 세이렌 · 근접 기본공격)
        R['data']['hit_1280'] = capture_event(page, 'hit_1280', False, HAS_CLEAR)
        # 스킬 «그림자 난무» 계열 (리더 세이렌 실스킬 경로)
        R['data']['skill_1280'] = capture_event(page, 'skill_1280', True, HAS_CLEAR)

        imm_hit = R['data']['hit_1280']['immediate']; imm_sk = R['data']['skill_1280']['immediate']
        hit_ok = imm_hit['nRings'] <= 2 and (imm_sk.get('targetRings') is not None and imm_sk['targetRings'] <= 2)
        ok('RING-COUNT 기본 타격 링 %d개 (BEFORE 3 → 목표 ≤2) · 스킬 대상 위 겹친 링 %s개 (BEFORE 대상 5 · 전체 7 → 대상 ≤2)' % (imm_hit['nRings'], imm_sk.get('targetRings')),
           hit_ok, {'hitRings': imm_hit['nRings'], 'hitKinds': imm_hit['kinds'], 'skillRings': imm_sk['nRings'], 'skillTargetRings': imm_sk.get('targetRings'), 'skillKinds': imm_sk['kinds'], 'hit': R['data']['hit_1280'].get('hit'), 'skillHit': R['data']['skill_1280'].get('hit')})

        # 실시간 소멸 타임라인
        R['data']['leak_hit'] = leak_run(page, HAS_CLEAR, False)
        R['data']['leak_skill'] = leak_run(page, HAS_CLEAR, True)
        lh = R['data']['leak_hit']; ls = R['data']['leak_skill']
        ok('FADE/LEAK — 타격·스킬 fxList 상한 %d/%d · 자연 소멸 후 0 (타격 %d프레임 · 스킬 %d프레임)' % (lh['peak'], ls['peak'], lh['frames'], ls['frames']),
           lh['finalN'] == 0 and ls['finalN'] == 0 and lh['peak'] <= 140 and ls['peak'] <= 220,
           {'leak_hit': {'peak': lh['peak'], 'finalN': lh['finalN'], 'frames': lh['frames']}, 'leak_skill': {'peak': ls['peak'], 'finalN': ls['finalN'], 'frames': ls['frames']}})

        if MODE == 'after':
            dum = spawn_dummies(page, '1280f')
            R['data']['hit_frozen'] = capture_frozen(page, 'hit_1280_frozen', False, [0.05, 0.14, 0.28], dum)
            R['data']['skill_frozen'] = capture_frozen(page, 'skill_1280_frozen', True, [0.05, 0.14, 0.28], dum)
            hf = R['data']['hit_frozen']
            r005 = (hf['t0.05']['snap']['rings'] or [{}])[0]; r014 = (hf['t0.14']['snap']['rings'] or [{}])[0]; r028 = (hf['t0.28']['snap']['rings'] or [{}])[0]
            fade_ok = (r005.get('scale', 0) < r014.get('scale', 0) < r028.get('scale', 0)) and (r005.get('op', 0) > r014.get('op', 0) > r028.get('op', 0)) and r028.get('op', 1) < 0.4 and r005.get('op', 0) > 0.5
            ok('FADE — 링 비선형 확대·감쇠 (t0.05 scale %.2f op %.2f → t0.14 scale %.2f op %.2f → t0.28 scale %.2f op %.2f)' % (
                r005.get('scale', 0), r005.get('op', 0), r014.get('scale', 0), r014.get('op', 0), r028.get('scale', 0), r028.get('op', 0)), fade_ok,
               {'t005': r005, 't014': r014, 't028': r028})
            sk0 = R['data']['skill_1280']['immediate']; sk14 = (R['data']['skill_frozen']['t0.14']['snap']['rings'] or [{}])[0]
            ri0 = (hf['immediate']['rings'] or [{}])[0]
            rot_seq = [r005.get('rot', 0), r014.get('rot', 0), r028.get('rot', 0)]
            rot_mono = (rot_seq[0] < rot_seq[1] < rot_seq[2]) or (rot_seq[0] > rot_seq[1] > rot_seq[2])
            arcs14 = R['data']['skill_frozen']['t0.14']['snap']['arcs'] or []
            asym_ok = any(abs((a.get('sx') or 1) - (a.get('sy') or 1)) > 0.02 for a in arcs14)
            rot_ok = rot_mono and abs(r014.get('rot', 0) - ri0.get('rot', 0)) > 0.05 and abs(r014.get('spin', 0)) > 0.05 and asym_ok
            ok('ROTATION — 링 회전 실측 (rot %.3f → %.3f → %.3f→ %.3f · spin %.2f rad/s 감속) · 아크 비대칭 sx≠sy %s' % (
                ri0.get('rot', 0), r005.get('rot', 0), r014.get('rot', 0), r028.get('rot', 0), r014.get('spin', 0), [(a.get('sx'), a.get('sy')) for a in arcs14]),
               rot_ok, {'ringRotSeq': [ri0.get('rot'), r005.get('rot'), r014.get('rot'), r028.get('rot')], 'spin': r014.get('spin'), 'arcs': arcs14})
            # 직업별 스킬 아크 — 검성(금빛)·세이렌(보랏빛)·벨라(법사)·카이엔(창병) 정지 t=0.16
            cls = {}
            dum = spawn_dummies(page, '1280c')
            cx, cy = dum['dummies'][0]['sx'], dum['dummies'][0]['sy']
            for key, grade in (('sword_saint_v4', 'hidden'), ('seiren', 'hidden'), ('bella', 'legend'), ('kaien', 'legend')):
                clear_fx(page, True); page.wait_for_timeout(80)
                info = page.evaluate("(()=>{const A=window.__JIU3D__; A.state.fxPaused=true; const r=A.debugSkillVfx(%r, %r, %f, %f); A.debugFxSetT(0.16); return r;})()" % (key, grade, dum['dummies'][0]['x'], dum['dummies'][0]['z']))
                wait_frames(page, 1)
                s = snap(page)
                png = f'{RAW}/{MODE}_class_{key}.png'
                page.screenshot(path=png)
                cls[key] = {'info': info, 'snap': compact(s), 'png': os.path.basename(png), 'white': white_metrics(png, cx, cy)}
                page.evaluate("(()=>{const A=window.__JIU3D__; A.state.fxPaused=false; A.debugFxClear&&A.debugFxClear(); return 1;})()")
            R['data']['class_arcs'] = cls
            ok('CLASS-ARC 검성·세이렌·벨라·카이엔 스킬 — 링 1겹 + 아크(arcR/arcL) + 스타버스트(star)',
               all(len((cls[k]['snap'].get('arcs') or [])) >= 1 and cls[k]['snap']['nRings'] == 1 and any(t in ('arcR', 'arcL') for t in [a.get('tex') for a in cls[k]['snap'].get('arcs') or []]) for k in cls),
               {k: {'rings': cls[k]['snap']['nRings'], 'arcs': [(a.get('tex'), a.get('color')) for a in cls[k]['snap'].get('arcs') or []], 'sparks': [(a.get('tex')) for a in cls[k]['snap'].get('sparks') or []]} for k in cls})
            tx = page.evaluate("window.__JIU3D__.vfxInfo().textures")
            R['data']['textures'] = tx
            ok('TEXTURE — 프로시저럴 CanvasTexture 6종 1회 생성 공유 (외부 이미지 0 · 0 크레딧) %s' % tx,
               bool(tx) and len(tx) == 6 and all(t['w'] >= 64 for t in tx), tx)
        else:
            R['data']['white_rings_legacy'] = {'hit': imm_hit, 'skill': imm_sk}

        fin1280 = emoji_and_keys(page)
        R['data']['final1280'] = fin1280
        ctx.close()

        # ═══════════════════ B. 900×432 (폴드8 접은 가로) ═══════════════════
        ctx2 = b.new_context(viewport={'width': 900, 'height': 432}, device_scale_factor=1)
        p2 = ctx2.new_page(); p2.set_default_timeout(90000)
        p2.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
        p2.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        p2.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        p2.goto(f'http://127.0.0.1:{PORT}{URL_PATH}', wait_until='domcontentloaded', timeout=120000)
        setup(p2)
        R['data']['hit_900'] = capture_event(p2, 'hit_900', False, HAS_CLEAR, frame_waits=(1, 2))
        R['data']['skill_900'] = capture_event(p2, 'skill_900', True, HAS_CLEAR, frame_waits=(1, 2))
        fin900 = emoji_and_keys(p2)
        R['data']['final900'] = fin900
        ctx2.close()

        # perf 는 깨끗한 새 페이지에서 (그림자 분신 등 잔여 연출 0 상태)
        ctx3 = b.new_context(viewport={'width': 900, 'height': 432}, device_scale_factor=1)
        p3 = ctx3.new_page(); p3.set_default_timeout(90000)
        p3.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)[:300]))
        p3.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' and 'WebGL' not in m.text and 'GPU stall' not in m.text else None)
        p3.on('response', lambda r: bad.append(f'{r.status} {r.url.split("/")[-1]}') if r.status >= 400 else None)
        p3.goto(f'http://127.0.0.1:{PORT}{URL_PATH}', wait_until='domcontentloaded', timeout=120000)
        setup(p3)
        spawn_dummies(p3, '900perf')
        R['data']['perf_page_meta'] = p3.evaluate("(()=>{const A=window.__JIU3D__; return {title:document.title, openingDone:!!A.state.openingDone, map:A.state.map};})()")
        perf = perf_block(p3, HAS_CLEAR, '900x432')
        ctx3.close()
        b.close()
finally:
    try: httpd.shutdown()
    except Exception: pass
    if MODE == 'before' and os.path.exists(BEFORE_COPY): os.remove(BEFORE_COPY)

# ═══════════════════ 공통 체크 ═══════════════════
ALLOWED_KEYS = {'jiu3d_v5_save', 'jiu3d_v5_command', 'jiu3d_v5_codex_synth'}
new_keys = sorted(set(fin1280['keys']) - ALLOWED_KEYS)
ok('ERRORS — pageerror/console error 0 · 404 0 (errs=%d bad=%d · window.__errors=%d loopErr=%d)' % (len(errs), len(bad), fin1280['errN'], fin1280['loopErr']),
   len(errs) == 0 and len(bad) == 0 and fin1280['errN'] == 0 and fin1280['loopErr'] == 0, {'errs': errs[:4], 'bad': bad[:4]})
ok('STORAGE — 새 localStorage 키 0 (키: %s)' % ','.join(fin1280['keys']), len(new_keys) == 0, {'keys': fin1280['keys'], 'new': new_keys})
ok('EMOJI — 인게임 유니코드 이모지 0 (1280=%d · 900=%d)' % (fin1280['emoji'], fin900['emoji']), fin1280['emoji'] == 0 and fin900['emoji'] == 0)

npass = sum(1 for v in R['checks'].values() if v['ok']); nfail = len(R['checks']) - npass
R['meta']['pass'] = npass; R['meta']['fail'] = nfail
json.dump(R, open(f'{OUT}/verify_{MODE}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n== %s %s : %d PASS / %d FAIL ==' % (MODE, VERSION, npass, nfail), flush=True)
if nfail: sys.exit(2)
