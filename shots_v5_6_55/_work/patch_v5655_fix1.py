#!/usr/bin/env python3
# -*- coding: utf-8 -*-
ROOT='/workspace/work/jiu-3d-ghp-v5636'
IDX=ROOT+'/index.html'
s=open(IDX,encoding='utf-8').read()
def rep(old,new,cnt=1):
    global s
    c=s.count(old); assert c==cnt,(c,old[:120]); s=s.replace(old,new)
# 1) 첨벙 tick — island 포함
rep("      var mk = state.map; if (mk !== 'cherry_path' && mk !== 'fairy_forest') return;\n      var M = v52SplashMask(mk); if (!M) return;",
    "      var mk = state.map; if (mk !== 'cherry_path' && mk !== 'fairy_forest' && mk !== 'island') return;   /* v5.6.55: ① 새 태초의 섬 v2 얕은 여울 첨벙 */\n      var M = v52SplashMask(mk); if (!M) return;")
# 2) 모듈: 수변 3인방 GLB 지연 로드 (island 진입 후 1회)
rep("  window.v5655Tick = function (dt, t) {\n    try { v55ChatterTick(); } catch (eC) {}\n    try { v55BubbleTick(); } catch (eB) {}\n  };",
    "  window.v5655Tick = function (dt, t) {\n    try { v55ChatterTick(); } catch (eC) {}\n    try { v55BubbleTick(); } catch (eB) {}\n    /* 수변 3인방 GLB — ① 새 태초의 섬 진입 후 1회 지연 로드 (실패 시 8초 뒤 재시도) */\n    try {\n      if (state.ready && state.map === 'island' && !state.v5655CoastalLoaded && !state.v5655CoastalLoading && Date.now() > (state.v5655CoastalRetryAt || 0)) {\n        state.v5655CoastalLoading = true;\n        Promise.all(['crabman', 'merman', 'lamia'].map(function (k) { return loadOne(k).catch(function (e) { state.v5655CoastalErr = String(e && e.message || e); return false; }); })).then(function (r) { state.v5655CoastalLoading = false; state.v5655CoastalLoaded = r.indexOf(false) < 0; if (!state.v5655CoastalLoaded) state.v5655CoastalRetryAt = Date.now() + 8000; state.v5655CoastalLoadAt = Date.now(); });\n      }\n    } catch (eCL) {}\n  };")
open(IDX,'w',encoding='utf-8').write(s)
print('fix1 ok')
