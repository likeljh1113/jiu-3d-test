import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5649 import start_server, Session
from playwright.sync_api import sync_playwright
OUT = os.path.dirname(os.path.abspath(__file__))
srv = start_server(8997)
with sync_playwright() as pw:
    s = Session(pw, port=8997, viewport=(1280,720), dsf=1)
    try:
        s.boot('v5649probe1')
        print('INFO', json.dumps(s.ev("window.__JIU3D__.v5649.info()"), ensure_ascii=False))
        vt = s.ev("(()=>{const t=window.__JIU3D__.v5649.vfxTable(); return {total:t.total,inBandAfterN:t.inBandAfterN,outBefore:t.outOfBandBeforeN,outAfter:t.outOfBandAfterN,overBefore:t.overRadiusBeforeN,overAfter:t.overRadiusAfterN,maxAfterR:t.maxAfterR,tiers:t.tiers};})()")
        print('VFX', json.dumps(vt, ensure_ascii=False))
        pa = s.ev("(()=>{const a=window.__JIU3D__.v5649.poseAudit(); return {variants:a.variants,finiteOk:a.finiteOk,bad:a.bad,rows:a.results.map(r=>[r.key+(r.job?':'+r.job:''),r.applied,r.maxAbsDeg,r.maxChannel,r.nonzeroChannels])};})()")
        print('POSE', json.dumps(pa, ensure_ascii=False))
        ra = s.ev("window.__JIU3D__.v5649.rigAudit()")
        print('RIG', json.dumps(ra, ensure_ascii=False))
        au = s.ev("window.__JIU3D__.v5646.aura()")
        print('AURA0', json.dumps(au, ensure_ascii=False)[:400])
        print('errs', s.errs[:6]); print('bad', s.bad[:6])
    finally:
        s.close()
