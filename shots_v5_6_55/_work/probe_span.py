import json, time, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
srv = start_server(8998)
res = {}
with __import__('playwright.sync_api').sync_api.sync_playwright() as pw:
    s = Session(pw, 8998, (1280, 720), 1)
    s.boot('v5655probe')
    ev = s.ev
    ev("()=>window.__JIU3D__.debugNoSpawn(true)")
    ev("()=>window.__JIU3D__.setAuto(false)")
    pg = s.pg
    pg.wait_for_timeout(800)
    res['island_bg'] = ev("()=>{const b=window.__JIU3D__.state.island.bg||{}; return {map:window.__JIU3D__.state.map, kx:b.kx,kz:b.kz,bgW:b.bgW,bgH:b.bgH,anchorV:b.anchorV,xCamMin:b.xCamMin,xCamMax:b.xCamMax,xWalkMin:b.xWalkMin,xWalkMax:b.xWalkMax,zMin:b.zMin,zMax:b.zMax,vWalkMin:b.vWalkMin,vWalkMax:b.vWalkRow0Max, span: window.__JIU3D__.state.island.span, span2: window.__JIU3D__.mapDims?window.__JIU3D__.mapDims().dims.SPAN:null};}")
    res['uv_probe'] = ev("()=>{const A=window.__JIU3D__; const out={}; for (const u of [0,0.05,0.15,0.5,0.85,0.95,1.0]) { const r=A.v5639?null:null; } return out;}")
    # probe world coords for uv via teleportUV
    for u in [0.0, 0.02, 0.1, 0.147, 0.5, 0.85, 0.9, 0.98, 1.0]:
        r = ev("(u)=>{const A=window.__JIU3D__; try{const x=A.debugWorldUV ? null:null;}catch(e){}; const k=A.v5639?A.v5639.teleportUV(u,0.4993):null; return k;}", u)
        res.setdefault('tp',[]).append([u, r])
    print(json.dumps(res, ensure_ascii=False)[:4000])
    s.close()
srv.shutdown()
